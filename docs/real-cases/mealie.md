# Mealie (`mealie`)

Written by `python tests/references/case_pages.py` from the references in `examples/mealie/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/mealie-recipes/mealie |
| commit | 04ba6b722075d9d5428c8310027cded2d42969ae |
| licence | AGPL-3.0 |
| why | FastAPI and SQLAlchemy back end with a Nuxt and Vuetify front end, both named mealie; services in two compose files, an e2e compose and pydantic settings |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 206 |
| flows | 126 |
| flow steps | 462 |
| modules | 3 |
| entry points | 451 |
| routes joined to callers | 259 |
| external calls | 31 |
| stores | 48 |
| declared commands | 65 |
| proposed commands | 1 |
| environment variables | 164 |
| of which secret | 20 |
| logins | 11 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode | routes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Mealie | altro |  |  |  | Self-hosted recipe manager with meal plans, shopping lists and a public recipe area: one API process that also serves the web app. | . | `[{"at": "pyproject.toml:2", "has": "name = \"mealie\""}, {"at": "mealie/app.py:107", "has": "title=\"Mealie\""}]` |  |  |  |  |  |  |
| Household member | attore | external |  |  | A signed-in user who cooks, plans and shops in a household of a group. |  | `[{"at": "frontend/app/middleware/auth.ts:4", "has": "loggedIn"}]` | frontend/app/middleware/auth.ts:4 |  |  |  |  |  |
| Household manager | attore | external |  |  | A member with the permission to manage the household or the group: notifiers, webhooks, preferences, organizers. |  | `[{"at": "mealie/routes/households/controller_webhooks.py:56", "has": "Perm.HOUSEHOLD_MANAGE"}]` | mealie/routes/households/controller_webhooks.py:56, frontend/app/middleware/can-manage-household-only.ts |  |  |  |  |  |
| Administrator | attore | external |  |  | A user with the admin flag, who runs the site: users, groups, backups, maintenance. |  | `[{"at": "mealie/core/dependencies/dependencies.py:154", "has": "current_user.admin"}]` | mealie/core/dependencies/dependencies.py:153, frontend/app/middleware/admin-only.ts:4 |  |  |  |  |  |
| Visitor | attore | external |  |  | A person without a session: browses public recipes, opens a shared link, registers or resets a password. |  | `[{"at": "mealie/routes/explore/__init__.py:11", "has": "/explore/groups/{group_slug}"}]` | mealie/routes/explore/__init__.py:11, mealie/routes/users/registration.py:20 |  |  |  |  |  |
| Operator | attore | external |  |  | Who runs the server: starts the container and the command-line scripts. |  | `[{"at": "mealie/scripts/change_password.py:12", "has": "input("}]` | mealie/scripts/change_password.py:11, docker/docker-compose.yml:2 |  |  |  |  |  |
| Developer | attore | external |  |  | Who changes the code, opens pull requests and runs the generators. |  | `[{"at": "mise.toml:58", "has": "dev:generate"}]` | CONTRIBUTING.md:16, mise.toml:58 |  |  |  |  |  |
| Maintainer | attore | external |  |  | Who publishes a release. |  | `[{"at": ".github/workflows/release.yml:5", "has": "published"}]` | .github/workflows/release.yml:4 |  |  |  |  |  |
| Browser | dispositivo | external |  |  | The browser, or the installed progressive web app, in which the web app runs. |  | `[{"at": "mealie/routes/spa/manifest.py:19", "has": "standalone"}]` | frontend/nuxt.config.ts:88, mealie/routes/spa/manifest.py:19 |  |  |  |  |  |
| Postgres | database | external |  |  | The PostgreSQL server used when DB_ENGINE is postgres. |  | `[{"at": "mealie/core/settings/db_providers.py:67", "has": "postgresql+psycopg2"}]` | mealie/core/settings/db_providers.py:36, docker/docker-compose.dev.yml:14 | postgresql | provider | optional database server in place of SQLite | SQL through SQLAlchemy and psycopg2 |  |
| Openai | servizio o API | external |  |  | OpenAI or any server that speaks its API: chat completions and audio transcription. |  | `[{"at": "mealie/services/openai/openai.py:173", "has": "base_url=provider.base_url"}]` | mealie/services/openai/openai.py:172, pyproject.toml:42 | openai | provider | AI that reads, builds, translates and enriches recipes and parses ingredients | API calls of the openai client, to any compatible base address stored per group |  |
| SMTP server | servizio o API | external |  |  | The mail server that sends invitations, password resets and the test e-mail. |  | `[{"at": "mealie/services/email/email_senders.py:111", "has": "UTF8AuthSMTP("}]` | mealie/services/email/email_senders.py:111, mealie/core/settings/settings.py:337 |  | provider | outgoing e-mail | mail protocol |  |
| Mailpit | servizio o API | external |  |  | The development stand-in for the mail server. |  | `[{"at": "docker/docker-compose.dev.yml:3", "has": "axllent/mailpit"}]` | docker/docker-compose.dev.yml:3 | mailpit | provider | catcher of outgoing e-mail in development | mail protocol on port 1025, web page on 8025 |  |
| LDAP server | autenticazione | external |  |  | The optional directory against which a password is checked. |  | `[{"at": "mealie/core/security/providers/ldap_provider.py:126", "has": "ldap.initialize"}]` | mealie/core/security/providers/ldap_provider.py:126, mealie/core/settings/settings.py:394 |  | provider | directory that verifies passwords | LDAP protocol, search and bind |  |
| OpenID Connect provider | autenticazione | external |  |  | The identity provider configured by its discovery address. |  | `[{"at": "mealie/routes/auth/auth.py:302", "has": "authorize_redirect"}]` | mealie/routes/auth/auth.py:302, mealie/core/settings/settings.py:437 |  | provider | single sign-on | OpenID Connect authorization code flow through authlib |  |
| Reverse proxy | gateway | external |  |  | The proxy in front of the server that authenticates users and forwards their name. |  | `[{"at": "mealie/routes/auth/auth.py:435", "has": "REVERSE_PROXY_AUTH_HEADER"}]` | mealie/routes/auth/auth.py:435 |  | provider | trusted proxy that signs users in | request header with the user name |  |
| Recipe websites | servizio o API | external |  |  | Any web page with a recipe whose address a user pastes. |  | `[{"at": "mealie/pkgs/safehttp/fetch.py:186", "has": "client.stream"}]` | mealie/pkgs/safehttp/fetch.py:186, mealie/services/scraper/recipe_scraper.py:77 |  | piattaforma di integrazione | source of imported recipes and their images | one-off import from the page, with browser impersonation |  |
| Video platforms | servizio o API | external |  |  | The sites yt-dlp can read, whose videos are turned into recipes. |  | `[{"at": "mealie/services/openai/transcription.py:90", "has": "extract_info"}]` | mealie/services/openai/transcription.py:89 |  | piattaforma di integrazione | source of recipe videos, subtitles and audio | one-off download with yt-dlp |  |
| FlareSolverr | servizio o API | external |  |  | An optional self-hosted service that opens a page in a real browser. |  | `[{"at": "mealie/pkgs/safehttp/flaresolverr.py:36", "has": "/v1"}]` | mealie/pkgs/safehttp/flaresolverr.py:45, mealie/core/settings/settings.py:546 |  | provider | solver of bot challenges | API call with the address to render |  |
| Scraper proxy | gateway | external |  |  | An optional proxy through which pages and images are fetched. |  | `[{"at": "mealie/pkgs/safehttp/fetch.py:119", "has": "proxy"}]` | mealie/pkgs/safehttp/fetch.py:330, mealie/core/settings/settings.py:536 |  | provider | outbound proxy of the scraper | HTTP proxy |  |
| Notification services | servizio o API | external |  |  | Gotify, Discord, Home Assistant, Matrix, MQTT and whatever else Apprise can reach. |  | `[{"at": "mealie/services/event_bus_service/publisher.py:48", "has": "apprise.notify"}]` | mealie/services/event_bus_service/publisher.py:48 |  | piattaforma di integrazione | receivers of event notifications | Apprise addresses saved by the household |  |
| Webhook receivers | servizio o API | external |  |  | Addresses saved by a household that receive its meal plan. |  | `[{"at": "mealie/services/event_bus_service/publisher.py:62", "has": "safehttp.post"}]` | mealie/services/event_bus_service/publisher.py:62 |  | piattaforma di integrazione | receivers of the meal plan of the day | HTTP POST at the time the household chose |  |
| Recipe action targets | servizio o API | external |  |  | Addresses a household saved as actions on a recipe. |  | `[{"at": "mealie/routes/households/controller_group_recipe_actions.py:118", "has": "recipe_action.url"}]` | mealie/routes/households/controller_group_recipe_actions.py:81 |  | piattaforma di integrazione | receivers of a recipe a user sends | HTTP POST of the recipe, or a link opened in the browser |  |
| Calendar client | servizio o API | external |  |  | A calendar program that subscribes to the household's meal plan. |  | `[{"at": "mealie/routes/households/controller_mealplan_ical.py:70", "has": "text/calendar"}]` | mealie/routes/households/controller_mealplan_ical.py:51 |  | piattaforma di integrazione | reader of the meal plan calendar | iCal feed with a secret token in the address |  |
| Native client | applicazione | external |  |  | A third-party app that exchanges an authorization code for a session. |  | `[{"at": "mealie/routes/auth/auth.py:361", "has": "/oauth/native/token"}]` | mealie/routes/auth/auth.py:361, tests/e2e/oidc-native.spec.ts:12 |  | piattaforma di integrazione | mobile or desktop app of others that signs in with OpenID Connect | API calls with its own authorization code |  |
| API client | servizio o API | external |  |  | A script or integration of a user, such as Home Assistant or n8n. |  | `[{"at": "mealie/core/dependencies/dependencies.py:112", "has": "validate_long_live_token"}]` | mealie/core/dependencies/dependencies.py:159 |  | piattaforma di integrazione | automation that uses the API with a long-lived token | API calls with a bearer token |  |
| GitHub | servizio o API | external |  |  | The release page of the project, read to say whether the server is up to date. |  | `[{"at": "mealie/core/release_checker.py:18", "has": "api.github.com"}]` | mealie/core/release_checker.py:18, docker/setup_nltk_data.sh:17 | github | provider | source of the latest release number | API call |  |
| Github Actions | servizio o API | external |  |  | The service that runs the workflows. |  | `[{"at": ".github/workflows/pull-requests.yml:1", "has": "PR CI"}]` | .github/workflows/pull-requests.yml:3 | github.actions | provider | runner of the checks and releases | workflows in the repository |  |
| Github Pages | servizio o API | external |  |  | Where the documentation is published. |  | `[{"at": ".github/workflows/docs.yml:57", "has": "actions/deploy-pages"}]` | .github/workflows/docs.yml:57 | github.pages | provider | host of the documentation site | deployment from a workflow |  |
| Docker Hub | servizio o API | external |  |  | Holds the image hkotel/mealie. |  | `[{"at": ".github/workflows/publish.yml:74", "has": "hkotel/mealie"}]` | .github/workflows/publish.yml:74 | docker-hub | provider | registry of the published images | image push |  |
| GitHub Container Registry | servizio o API | external |  |  | Holds the image ghcr.io/mealie-recipes/mealie. |  | `[{"at": ".github/workflows/publish.yml:75", "has": "ghcr.io"}]` | .github/workflows/publish.yml:75 |  | provider | registry of the published images | image push |  |
| Depot.dev | servizio o API | external |  |  | The remote builder of the release images. |  | `[{"at": ".github/workflows/publish.yml:64", "has": "depot/build-push-action"}]` | .github/workflows/publish.yml:64 | depotdev | provider | builder of the multi-platform images | build action in the workflow |  |
| Crowdin | servizio o API | external |  |  | The translation platform of the project. |  | `[{"at": "dev/code-generation/gen_ts_locales.py:80", "has": "api.crowdin.com"}]` | crowdin.yml:6, dev/code-generation/gen_ts_locales.py:80 | crowdin | piattaforma di integrazione | translation of the interface and of the seed data | API calls and pull requests of translated files |  |
| Discord | servizio o API | external |  |  | The channel told of a nightly build or a release. |  | `[{"at": ".github/workflows/nightly.yml:94", "has": "action-discord"}]` | .github/workflows/nightly.yml:94 | discord | piattaforma di integrazione | announcement of new builds | webhook from the workflow |  |
| GitHub CodeQL | servizio o API | external |  |  | Scans the Python and TypeScript code. |  | `[{"at": ".github/workflows/codeql.yml:78", "has": "codeql-action/analyze"}]` | .github/workflows/codeql.yml:78 | github.codeql | provider | code scanning | action in the workflow |  |
| mock-oauth2-server | autenticazione | external |  |  | The mock identity provider started for the browser tests. |  | `[{"at": "tests/e2e/docker/docker-compose.yml:4", "has": "mock-oauth2-server"}]` | tests/e2e/docker/docker-compose.yml:4 | mock-oauth2-server | provider | stand-in identity provider of the end-to-end tests | OpenID Connect on port 8080 |  |
| OpenLDAP | autenticazione | external |  |  | The test directory with the planetexpress users. |  | `[{"at": "tests/e2e/docker/docker-compose.yml:11", "has": "test-openldap"}]` | tests/e2e/docker/docker-compose.yml:11, .github/workflows/test-backend.yml:39 | openldap | provider | stand-in directory of the tests | LDAP on port 10389 |  |
| Web app | applicazione |  | Mealie | Browser | The Nuxt and Vuetify single-page app, generated to static files and served by the API. | frontend | `[{"at": "frontend/nuxt.config.ts:17", "has": "ssr: false"}, {"at": "frontend/package.json:9", "has": "generate"}]` |  |  |  |  |  |  |
| API | servizio o API |  | Mealie |  | The FastAPI server: REST routes, services, schedules and the static web app. | mealie/app.py, mealie/main.py, mealie/routes, mealie/core, mealie/middleware, mealie/pkgs, mealie/services, mealie/repos, mealie/schema, mealie/lang, mealie/assets | `[{"at": "mealie/app.py:106", "has": "FastAPI("}]` |  |  |  |  |  |  |
| Database | database |  | Mealie | Postgres | The SQLAlchemy models and Alembic migrations, on SQLite by default or on PostgreSQL. | mealie/db, mealie/alembic | `[{"at": "mealie/db/db_setup.py:60", "has": "sql_global_init"}]` |  |  |  |  |  |  |
| Command-line scripts | funzionalità |  | Mealie |  | Scripts run inside the container to reset a password, make an administrator, unlock users or reprocess images. | mealie/scripts | `[{"at": "mealie/scripts/make_admin.py:8", "has": "def main"}]` |  |  |  |  |  |  |
| Documentation site | applicazione |  | Mealie | Browser, Github Pages | The project's documentation, built with Zensical from the mkdocs configuration. | docs | `[{"at": "docs/mkdocs.yml:2", "has": "docs.mealie.io"}]` |  |  |  |  |  |  |
| Container image | altro |  | Mealie |  | The image that holds the packaged API and web app, its entry script and health check. | docker/Dockerfile, docker/entry.sh, docker/healthcheck.sh, docker/setup_nltk_data.sh, docker/docker-compose.yml, .dockerignore | `[{"at": "docker/Dockerfile:172", "has": "ENTRYPOINT"}]` |  |  |  |  |  |  |
| CI workflows | altro |  | Mealie | Github Actions | The workflows that check, package, publish and maintain the project. | .github | `[{"at": ".github/workflows/pull-requests.yml:16", "has": "jobs"}]` |  |  |  |  |  |  |
| Code generators | altro |  | Mealie |  | Generators of the TypeScript types, schema exports, locale lists and test helpers. | dev/code-generation | `[{"at": "dev/code-generation/main.py:25", "has": "all_generators = {"}]` |  |  |  |  |  |  |
| End-to-end tests | altro |  | Mealie |  | Playwright tests of the packaged server with a mock identity provider and a test directory. | tests/e2e | `[{"at": "tests/e2e/playwright.config.ts:13", "has": "testDir"}]` |  |  |  |  |  |  |
| Backend tests | altro |  | Mealie |  | The pytest suites of the API. | tests/conftest.py, tests/unit_tests, tests/integration_tests, tests/multitenant_tests, tests/fixtures, tests/utils, tests/data | `[{"at": "pyproject.toml:107", "has": "testpaths"}]` |  |  |  |  |  |  |
| Development environment | altro |  | Mealie |  | The tasks, dev container and development services (Postgres and Mailpit). | docker/docker-compose.dev.yml, mise.toml, .devcontainer, .vscode, dev/data, dev/scripts | `[{"at": "docker/docker-compose.dev.yml:12", "has": "postgres"}]` |  |  |  |  |  |  |
| Login | schermata |  | Web app | Browser | The sign-in page: password form, OpenID Connect button, reverse proxy sign-in. | frontend/app/pages/login.vue, frontend/app/composables/use-auth-backend.ts, frontend/app/composables/use-mealie-auth.ts | `[{"at": "frontend/app/pages/login.vue:67", "has": "authenticate"}]` |  |  |  |  |  |  |
| Register | schermata |  | Web app | Browser | Registration in a new group or with an invitation. | frontend/app/pages/register | `[{"at": "frontend/app/pages/register/index.vue:500", "has": "register.register"}]` |  |  |  |  |  |  |
| Forgot Password | schermata |  | Web app | Browser | Request of a reset link by e-mail. | frontend/app/pages/forgot-password.vue | `[{"at": "frontend/app/pages/forgot-password.vue:103", "has": "sendForgotPassword"}]` |  |  |  |  |  |  |
| Reset Password | schermata |  | Web app | Browser | Choice of a new password from a reset link. | frontend/app/pages/reset-password.vue | `[{"at": "frontend/app/pages/reset-password.vue:140", "has": "resetPassword"}]` |  |  |  |  |  |  |
| Recipes | schermata |  | Web app | Browser | The recipe explorer of a group, with search and filters; public for public groups. | frontend/app/pages/g/[groupSlug]/index.vue, frontend/app/components/Domain/Recipe/RecipeExplorerPage, frontend/app/composables/recipes/use-recipes.ts | `[{"at": "frontend/app/components/Layout/DefaultLayout.vue:230", "has": "general.recipes"}]` |  |  |  |  |  |  |
| Recipe page | schermata |  | Web app | Browser | One recipe: reading, editing, cook mode, comments, rating, sharing, actions. | frontend/app/pages/g/[groupSlug]/r/[slug], frontend/app/components/Domain/Recipe/RecipePage, frontend/app/components/Domain/Recipe/RecipeContextMenu, frontend/app/components/Domain/Recipe/RecipeLastMade.vue, frontend/app/components/Domain/Recipe/RecipeRating.vue, frontend/app/components/Domain/Recipe/RecipeFavoriteBadge.vue, frontend/app/components/Domain/Recipe/RecipeDialogShare.vue, frontend/app/components/Domain/Recipe/RecipeDialogAddToShoppingList.vue, frontend/app/components/Domain/Recipe/RecipeAssets.vue, frontend/app/components/Domain/Recipe/RecipeImageUploadBtn.vue, frontend/app/composables/recipes/use-recipe.ts, frontend/app/composables/recipes/use-parse-ingredients-dialog.ts, frontend/app/composables/use-users/user-ratings.ts, frontend/app/composables/use-group-recipe-actions.ts | `[{"at": "frontend/app/pages/g/[groupSlug]/r/[slug]/index.vue:3", "has": "RecipePage"}]` |  |  |  |  |  |  |
| Create recipe | schermata |  | Web app | Browser | The page with the ways to create or import a recipe. | frontend/app/pages/g/[groupSlug]/r/create.vue, frontend/app/pages/g/[groupSlug]/r/create | `[{"at": "frontend/app/pages/g/[groupSlug]/r/create.vue:60", "has": "general.create"}]` |  |  |  |  |  |  |
| Import with URL | schermata |  | Create recipe | Browser | Import of one recipe from a web address; also the target of the web app's share action. | frontend/app/pages/g/[groupSlug]/r/create/url.vue | `[{"at": "frontend/app/pages/g/[groupSlug]/r/create/url.vue:284", "has": "createOneByUrl"}]` |  |  |  |  |  |  |
| Bulk URL Import | schermata |  | Create recipe | Browser | Import of a list of addresses in the background, with its reports. | frontend/app/pages/g/[groupSlug]/r/create/bulk.vue | `[{"at": "frontend/app/pages/g/[groupSlug]/r/create/bulk.vue:189", "has": "createManyByUrl"}]` |  |  |  |  |  |  |
| Import from HTML or JSON | schermata |  | Create recipe | Browser | Import of pasted page source or recipe data. | frontend/app/pages/g/[groupSlug]/r/create/html.vue | `[{"at": "frontend/app/pages/g/[groupSlug]/r/create/html.vue:264", "has": "createOneByHtmlOrJson"}]` |  |  |  |  |  |  |
| Import with AI | schermata |  | Create recipe | Browser | Import from text, images or an address with AI; the old image importer redirects here. | frontend/app/pages/g/[groupSlug]/r/create/ai.vue, frontend/app/pages/g/[groupSlug]/r/create/image.vue | `[{"at": "frontend/app/pages/g/[groupSlug]/r/create/ai.vue:267", "has": "createOneWithAI"}]` |  |  |  |  |  |  |
| Create Recipe by name | schermata |  | Create recipe | Browser | Creation of an empty recipe from its name. | frontend/app/pages/g/[groupSlug]/r/create/new.vue | `[{"at": "frontend/app/pages/g/[groupSlug]/r/create/new.vue:77", "has": "recipes.createOne"}]` |  |  |  |  |  |  |
| Import with .zip | schermata |  | Create recipe | Browser | Import of a recipe archive exported by the product. | frontend/app/pages/g/[groupSlug]/r/create/zip.vue | `[{"at": "frontend/app/pages/g/[groupSlug]/r/create/zip.vue:65", "has": "create/zip"}]` |  |  |  |  |  |  |
| Debug Scraper | schermata |  | Create recipe | Browser | Shows what the scraper reads from an address. | frontend/app/pages/g/[groupSlug]/r/create/debug.vue | `[{"at": "frontend/app/pages/g/[groupSlug]/r/create/debug.vue:109", "has": "testCreateOneUrl"}]` |  |  |  |  |  |  |
| Recipe Finder | schermata |  | Web app | Browser | Suggests recipes from the foods and tools at hand. | frontend/app/pages/g/[groupSlug]/recipes/finder | `[{"at": "frontend/app/pages/g/[groupSlug]/recipes/finder/index.vue:441", "has": "recipe-finder.recipe-finder"}]` |  |  |  |  |  |  |
| Timeline | schermata |  | Web app | Browser | Events of the household's recipes. | frontend/app/pages/g/[groupSlug]/recipes/timeline.vue, frontend/app/components/Domain/Recipe/RecipeTimeline.vue | `[{"at": "frontend/app/pages/g/[groupSlug]/recipes/timeline.vue:46", "has": "recipe.timeline"}]` |  |  |  |  |  |  |
| Organizer pages | schermata |  | Web app | Browser | The pages Categories, Tags and Tools. | frontend/app/pages/g/[groupSlug]/recipes/categories, frontend/app/pages/g/[groupSlug]/recipes/tags, frontend/app/pages/g/[groupSlug]/recipes/tools, frontend/app/components/Domain/Recipe/RecipeOrganizerPage.vue | `[{"at": "frontend/app/pages/g/[groupSlug]/recipes/categories/index.vue:30", "has": "category.categories"}]` |  |  |  |  |  |  |
| Cookbooks | schermata |  | Web app | Browser | The household's cookbooks and the page of one cookbook. | frontend/app/pages/g/[groupSlug]/cookbooks, frontend/app/components/Domain/Cookbook, frontend/app/composables/use-group-cookbooks.ts, frontend/app/composables/store/use-cookbook-store.ts | `[{"at": "frontend/app/pages/g/[groupSlug]/cookbooks/index.vue:161", "has": "cookbook.cookbooks"}]` |  |  |  |  |  |  |
| Shared recipe | schermata |  | Web app | Browser | A recipe opened from a share link, without a session. | frontend/app/pages/g/[groupSlug]/shared | `[{"at": "frontend/app/pages/g/[groupSlug]/shared/r/[id].vue:34", "has": "getShared"}]` |  |  |  |  |  |  |
| Meal Planner | schermata |  | Web app | Browser | The meal plan of the household, in view and edit mode. | frontend/app/pages/household/mealplan/planner.vue, frontend/app/pages/household/mealplan/planner, frontend/app/components/Domain/Mealplan, frontend/app/components/Domain/Household/GroupMealPlanEntryDialog.vue, frontend/app/components/Domain/Household/GroupMealPlanCalendarDialog.vue, frontend/app/composables/use-group-mealplan.ts | `[{"at": "frontend/app/components/Layout/DefaultLayout.vue:241", "has": "meal-plan.meal-planner"}]` |  |  |  |  |  |  |
| Meal Plan Settings | schermata |  | Web app | Browser | Rules for random meals. | frontend/app/pages/household/mealplan/settings.vue, frontend/app/composables/use-mealplan-rules.ts | `[{"at": "frontend/app/pages/household/mealplan/settings.vue:119", "has": "meal-plan-settings"}]` |  |  |  |  |  |  |
| Shopping Lists | schermata |  | Web app | Browser | The household's shopping lists. | frontend/app/pages/shopping-lists/index.vue | `[{"at": "frontend/app/pages/shopping-lists/index.vue:150", "has": "shopping-list.shopping-list"}]` |  |  |  |  |  |  |
| Shopping List | schermata |  | Web app | Browser | One shopping list with its items, usable while offline. | frontend/app/pages/shopping-lists/[id].vue, frontend/app/composables/shopping-list-page, frontend/app/components/Domain/ShoppingList | `[{"at": "frontend/app/pages/shopping-lists/[id].vue:404", "has": "shopping-list.shopping-list"}]` |  |  |  |  |  |  |
| Offline shopping queue | coda |  | Web app | Browser | Pending changes of shopping list items, kept in the browser's local storage until they are sent. | frontend/app/composables/shopping-list-page/sub-composables/use-shopping-list-item-actions.ts, store:localStorage/shopping-list-queue | `[{"at": "frontend/app/composables/shopping-list-page/sub-composables/use-shopping-list-item-actions.ts:6", "has": "shopping-list-queue"}]` |  |  |  |  |  |  |
| Household | schermata |  | Web app | Browser | Preferences of the household. | frontend/app/pages/household/index.vue, frontend/app/composables/use-households.ts | `[{"at": "frontend/app/pages/household/index.vue:49", "has": "household.household"}]` |  |  |  |  |  |  |
| Members | schermata |  | Web app | Browser | Members of the household and their permissions. | frontend/app/pages/household/members.vue | `[{"at": "frontend/app/pages/household/members.vue:178", "has": "profile.members"}]` |  |  |  |  |  |  |
| Notifiers | schermata |  | Web app | Browser | Event notifiers of the household. | frontend/app/pages/household/notifiers.vue | `[{"at": "frontend/app/pages/household/notifiers.vue:210", "has": "profile.notifiers"}]` |  |  |  |  |  |  |
| Webhooks | schermata |  | Web app | Browser | Meal plan webhooks of the household. | frontend/app/pages/household/webhooks.vue, frontend/app/composables/use-group-webhooks.ts | `[{"at": "frontend/app/pages/household/webhooks.vue:84", "has": "webhooks.webhooks"}]` |  |  |  |  |  |  |
| Group | schermata |  | Web app | Browser | Preferences of the group, its AI providers and prompts. | frontend/app/pages/group/index.vue, frontend/app/composables/use-groups.ts, frontend/app/composables/use-ai-providers.ts | `[{"at": "frontend/app/pages/group/index.vue:85", "has": "group.group"}]` |  |  |  |  |  |  |
| Data Management | schermata |  | Web app | Browser | Tables of the group's recipes, foods, units, labels, categories, tags, tools and recipe actions. | frontend/app/pages/group/data.vue, frontend/app/pages/group/data | `[{"at": "frontend/app/pages/group/data.vue:118", "has": "data-management"}]` |  |  |  |  |  |  |
| Recipe Data | schermata |  | Data Management | Browser | Bulk actions on recipes and the group's exports. | frontend/app/pages/group/data/recipes.vue, frontend/app/components/Domain/Group/GroupExportData.vue | `[{"at": "frontend/app/pages/group/data/recipes.vue:274", "has": "recipe-data"}]` |  |  |  |  |  |  |
| Foods | schermata |  | Data Management | Browser | Table of the ingredient foods. | frontend/app/pages/group/data/foods.vue, frontend/app/composables/store/use-food-store.ts | `[{"at": "frontend/app/pages/group/data/foods.vue:603", "has": "foods.merge"}]` |  |  |  |  |  |  |
| Units | schermata |  | Data Management | Browser | Table of the ingredient units. | frontend/app/pages/group/data/units.vue, frontend/app/composables/store/use-unit-store.ts | `[{"at": "frontend/app/pages/group/data/units.vue:421", "has": "units.merge"}]` |  |  |  |  |  |  |
| Labels | schermata |  | Data Management | Browser | Table of the labels. | frontend/app/pages/group/data/labels.vue, frontend/app/composables/store/use-label-store.ts | `[{"at": "frontend/app/pages/group/data/labels.vue:224", "has": "multiPurposeLabels.merge"}]` |  |  |  |  |  |  |
| Organizer data | schermata |  | Data Management | Browser | Tables of the categories, tags and tools. | frontend/app/pages/group/data/categories.vue, frontend/app/pages/group/data/tags.vue, frontend/app/pages/group/data/tools.vue | `[{"at": "frontend/app/pages/group/data/categories.vue:216", "has": "categories.merge"}]` |  |  |  |  |  |  |
| Recipe Actions | schermata |  | Data Management | Browser | Table of the household's recipe actions. | frontend/app/pages/group/data/recipe-actions.vue | `[{"at": "frontend/app/pages/group/data/recipe-actions.vue:1", "has": "<template>"}]` |  |  |  |  |  |  |
| Migrations | schermata |  | Web app | Browser | Import of an archive from another recipe manager. | frontend/app/pages/group/migrations.vue | `[{"at": "frontend/app/pages/group/migrations.vue:138", "has": "settings.migrations"}]` |  |  |  |  |  |  |
| Report page | schermata |  | Web app | Browser | Entries of one import or migration report. | frontend/app/pages/group/reports | `[{"at": "frontend/app/pages/group/reports/[id].vue:73", "has": "groupReports.getOne"}]` |  |  |  |  |  |  |
| Profile | schermata |  | Web app | Browser | The user's page with household statistics and the invitation dialog. | frontend/app/pages/user/profile/index.vue, frontend/app/components/Domain/User/UserInviteDialog.vue | `[{"at": "frontend/app/pages/user/profile/index.vue:300", "has": "settings.profile"}]` |  |  |  |  |  |  |
| Edit profile | schermata |  | Web app | Browser | The user's data, picture, password and preferences. | frontend/app/pages/user/profile/edit.vue | `[{"at": "frontend/app/pages/user/profile/edit.vue:298", "has": "users.updateOne"}]` |  |  |  |  |  |  |
| API Tokens | schermata |  | Web app | Browser | Long-lived tokens of the user. | frontend/app/pages/user/profile/api-tokens.vue | `[{"at": "frontend/app/pages/user/profile/api-tokens.vue:124", "has": "api-tokens"}]` |  |  |  |  |  |  |
| Favorites | schermata |  | Web app | Browser | Favourite recipes of a user. | frontend/app/pages/user/[id]/favorites.vue | `[{"at": "frontend/app/pages/user/[id]/favorites.vue:31", "has": "general.favorites"}]` |  |  |  |  |  |  |
| Admin panel | schermata |  | Web app | Browser | The pages of the administrator. | frontend/app/pages/admin.vue, frontend/app/pages/admin, frontend/app/layouts/admin.vue | `[{"at": "frontend/app/pages/admin.vue:7", "has": "admin-only"}]` |  |  |  |  |  |  |
| First Time Setup | schermata |  | Admin panel | Browser | The wizard of the first sign-in. | frontend/app/pages/admin/setup.vue | `[{"at": "frontend/app/pages/admin/setup.vue:375", "has": "first-time-setup"}]` |  |  |  |  |  |  |
| Site Settings | schermata |  | Admin panel | Browser | Configuration check, version and test e-mail. | frontend/app/pages/admin/site-settings.vue | `[{"at": "frontend/app/pages/admin/site-settings.vue:304", "has": "site-settings"}]` |  |  |  |  |  |  |
| Manage Users | schermata |  | Admin panel | Browser | List, creation and editing of users. | frontend/app/pages/admin/manage/users, frontend/app/composables/use-user.ts | `[{"at": "frontend/app/pages/admin/manage/users/index.vue:111", "has": "manage-users"}]` |  |  |  |  |  |  |
| Manage Households | schermata |  | Admin panel | Browser | List and editing of households. | frontend/app/pages/admin/manage/households | `[{"at": "frontend/app/pages/admin/manage/households/index.vue:132", "has": "manage-households"}]` |  |  |  |  |  |  |
| Manage Groups | schermata |  | Admin panel | Browser | List and editing of groups. | frontend/app/pages/admin/manage/groups | `[{"at": "frontend/app/pages/admin/manage/groups/index.vue:111", "has": "manage-groups"}]` |  |  |  |  |  |  |
| Backups | schermata |  | Admin panel | Browser | Creation, upload, download, restore and deletion of backups. | frontend/app/pages/admin/backups.vue | `[{"at": "frontend/app/pages/admin/backups.vue:251", "has": "sidebar.backups"}]` |  |  |  |  |  |  |
| Site Maintenance | schermata |  | Admin panel | Browser | Storage summary and cleaning actions. | frontend/app/pages/admin/maintenance | `[{"at": "frontend/app/pages/admin/maintenance/index.vue:120", "has": "maintenance.page-title"}]` |  |  |  |  |  |  |
| Debug AI Providers | schermata |  | Admin panel | Browser | Test message to an AI provider. | frontend/app/pages/admin/debug/ai-providers.vue | `[{"at": "frontend/app/pages/admin/debug/ai-providers.vue:132", "has": "debug-ai-providers"}]` |  |  |  |  |  |  |
| Parser | schermata |  | Admin panel | Browser | Test of the ingredient parsers. | frontend/app/pages/admin/debug/parser.vue | `[{"at": "frontend/app/pages/admin/debug/parser.vue:139", "has": "admin.parser"}]` |  |  |  |  |  |  |
| Development proxy | gateway |  | Web app |  | The Nitro routes of the dev server that forward /api, /docs and /openapi.json to the API. | frontend/server | `[{"at": "frontend/server/api/[...].ts:11", "has": "proxyRequest"}]` |  |  |  |  |  | GET /docs, GET /openapi.json |
| Authentication API | autenticazione |  | API |  | Sign-in by password, LDAP, OpenID Connect or proxy header, session refresh and logout, and the check of every token. | mealie/routes/auth, mealie/core/security, mealie/core/dependencies | `[{"at": "mealie/routes/auth/auth.py:246", "has": "/token"}]` |  |  |  |  |  | POST /api/auth/token, GET /api/auth/oauth, GET /api/auth/oauth/callback, GET /api/auth/oauth/native/config, POST /api/auth/oauth/native/token, GET /api/auth/reverse-proxy, POST /api/auth/refresh, POST /api/auth/logout |
| Session | entità |  | Authentication API |  | The signed session token, kept in a cookie of the browser. | mealie/routes/auth/auth.py::set_session_cookie, store:cookies/mealie.access_token | `[{"at": "mealie/routes/auth/auth.py:116", "has": "mealie.access_token"}]` |  |  |  |  |  |  |
| Application info API | servizio o API |  | API |  | Public facts of the server: version, sign-in options, theme, logo. | mealie/routes/app | `[{"at": "mealie/routes/app/app_about.py:15", "has": "/about"}]` |  |  |  |  |  | GET /api/app/about, GET /api/app/about/startup-info, GET /api/app/about/theme, GET /api/app/about/branding-logo |
| Users API | servizio o API |  | API |  | The user's own data, registration, password reset, API tokens, picture, ratings and favourites. | mealie/routes/users, mealie/services/user_services | `[{"at": "mealie/routes/users/__init__.py:11", "has": "crud.user_router"}]` |  |  |  |  |  | POST /api/users/register, GET /api/users/self, GET /api/users/self/ratings, GET /api/users/self/ratings/{recipe_id}, GET /api/users/self/favorites, PUT /api/users/password, PUT /api/users/{item_id}, POST /api/users/forgot-password, POST /api/users/reset-password, POST /api/users/{id}/image, POST /api/users/api-tokens, DELETE /api/users/api-tokens/{token_id}, GET /api/users/{id}/ratings, GET /api/users/{id}/favorites, POST /api/users/{id}/ratings/{slug}, POST /api/users/{id}/favorites/{slug}, DELETE /api/users/{id}/favorites/{slug} |
| Households API | servizio o API |  | API |  | Routes of the household: plans, lists, cookbooks, notifiers, webhooks, actions, invitations, preferences. | mealie/routes/households | `[{"at": "mealie/routes/households/__init__.py:16", "has": "APIRouter()"}]` |  |  |  |  |  |  |
| Meal plans API | servizio o API |  | Households API |  | Entries of the meal plan, random meals and their rules. | mealie/routes/households/controller_mealplan.py, mealie/routes/households/controller_mealplan_rules.py | `[{"at": "mealie/routes/households/controller_mealplan.py:28", "has": "/households/mealplans"}]` |  |  |  |  |  | GET /api/households/mealplans, POST /api/households/mealplans, GET /api/households/mealplans/today, POST /api/households/mealplans/random, GET /api/households/mealplans/{item_id}, PUT /api/households/mealplans/{item_id}, DELETE /api/households/mealplans/{item_id}, GET /api/households/mealplans/rules, POST /api/households/mealplans/rules, GET /api/households/mealplans/rules/{item_id}, PUT /api/households/mealplans/rules/{item_id}, DELETE /api/households/mealplans/rules/{item_id} |
| Meal plan calendar API | servizio o API |  | Households API |  | Token of the calendar feed and the public feed itself. | mealie/routes/households/controller_mealplan_ical.py, mealie/services/household_services/mealplan_ical_service.py | `[{"at": "mealie/routes/households/controller_mealplan_ical.py:51", "has": "/{token}"}]` |  |  |  |  |  | GET /api/households/mealplans/ical, POST /api/households/mealplans/ical, DELETE /api/households/mealplans/ical, GET /api/households/mealplans/ical/{token} |
| Shopping lists API | servizio o API |  | Households API |  | Shopping lists, their items and the recipes added to them. | mealie/routes/households/controller_shopping_lists.py, mealie/services/household_services/shopping_lists.py | `[{"at": "mealie/routes/households/controller_shopping_lists.py:156", "has": "/households/shopping/lists"}]` |  |  |  |  |  | GET /api/households/shopping/items, POST /api/households/shopping/items/create-bulk, POST /api/households/shopping/items, GET /api/households/shopping/items/{item_id}, PUT /api/households/shopping/items, PUT /api/households/shopping/items/{item_id}, DELETE /api/households/shopping/items, DELETE /api/households/shopping/items/{item_id}, GET /api/households/shopping/lists, POST /api/households/shopping/lists, GET /api/households/shopping/lists/{item_id}, PUT /api/households/shopping/lists/{item_id}, DELETE /api/households/shopping/lists/{item_id}, PUT /api/households/shopping/lists/{item_id}/label-settings, POST /api/households/shopping/lists/{item_id}/recipe, POST /api/households/shopping/lists/{item_id}/recipe/{recipe_id}, POST /api/households/shopping/lists/{item_id}/recipe/{recipe_id}/delete |
| Cookbooks API | servizio o API |  | Households API |  | Cookbooks and their PDF. | mealie/routes/households/controller_cookbooks.py | `[{"at": "mealie/routes/households/controller_cookbooks.py:28", "has": "/households/cookbooks"}]` |  |  |  |  |  | GET /api/households/cookbooks, POST /api/households/cookbooks, PUT /api/households/cookbooks, GET /api/households/cookbooks/{item_id}, GET /api/households/cookbooks/{item_id}/pdf, PUT /api/households/cookbooks/{item_id}, DELETE /api/households/cookbooks/{item_id} |
| Recipe actions API | servizio o API |  | Households API |  | Recipe actions and their trigger. | mealie/routes/households/controller_group_recipe_actions.py | `[{"at": "mealie/routes/households/controller_group_recipe_actions.py:26", "has": "/households/recipe-actions"}]` |  |  |  |  |  | GET /api/households/recipe-actions, POST /api/households/recipe-actions, GET /api/households/recipe-actions/{item_id}, PUT /api/households/recipe-actions/{item_id}, DELETE /api/households/recipe-actions/{item_id}, POST /api/households/recipe-actions/{item_id}/trigger/{recipe_slug} |
| Notifiers API | servizio o API |  | Households API |  | Event notifiers and their test. | mealie/routes/households/controller_group_notifications.py | `[{"at": "mealie/routes/households/controller_group_notifications.py:35", "has": "/households/events/notifications"}]` |  |  |  |  |  | GET /api/households/events/notifications, POST /api/households/events/notifications, GET /api/households/events/notifications/{item_id}, PUT /api/households/events/notifications/{item_id}, DELETE /api/households/events/notifications/{item_id}, POST /api/households/events/notifications/{item_id}/test |
| Webhooks API | servizio o API |  | Households API |  | Meal plan webhooks, their test and rerun. | mealie/routes/households/controller_webhooks.py | `[{"at": "mealie/routes/households/controller_webhooks.py:16", "has": "/households/webhooks"}]` |  |  |  |  |  | GET /api/households/webhooks, POST /api/households/webhooks, POST /api/households/webhooks/rerun, GET /api/households/webhooks/{item_id}, POST /api/households/webhooks/{item_id}/test, PUT /api/households/webhooks/{item_id}, DELETE /api/households/webhooks/{item_id} |
| Invitations API | servizio o API |  | Households API |  | Invitation tokens and their e-mail. | mealie/routes/households/controller_invitations.py | `[{"at": "mealie/routes/households/controller_invitations.py:19", "has": "/households/invitations"}]` |  |  |  |  |  | GET /api/households/invitations, POST /api/households/invitations, POST /api/households/invitations/email |
| Household settings API | servizio o API |  | Households API |  | The user's household: members, permissions, preferences, statistics. | mealie/routes/households/controller_household_self_service.py, mealie/services/household_services/household_service.py | `[{"at": "mealie/routes/households/controller_household_self_service.py:18", "has": "/households"}]` |  |  |  |  |  | GET /api/households/self, GET /api/households/self/recipes/{recipe_slug}, GET /api/households/members, GET /api/households/preferences, PUT /api/households/preferences, PUT /api/households/permissions, GET /api/households/statistics |
| Groups API | servizio o API |  | API |  | Routes of the group: settings, AI providers, labels, reports, migrations, seeders. | mealie/routes/groups | `[{"at": "mealie/routes/groups/__init__.py:13", "has": "APIRouter()"}]` |  |  |  |  |  |  |
| Group settings API | servizio o API |  | Groups API |  | The user's group: members, preferences, storage and households. | mealie/routes/groups/controller_group_self_service.py, mealie/routes/groups/controller_group_households.py, mealie/services/group_services/group_service.py | `[{"at": "mealie/routes/groups/controller_group_self_service.py:17", "has": "/groups"}]` |  |  |  |  |  | GET /api/groups/self, GET /api/groups/members, GET /api/groups/members/{username_or_id}, GET /api/groups/preferences, PUT /api/groups/preferences, GET /api/groups/storage, GET /api/groups/households, GET /api/groups/households/{household_slug} |
| AI providers API | servizio o API |  | Groups API |  | AI providers, their settings, tests and prompt overrides of the group. | mealie/routes/groups/controller_group_ai_providers.py | `[{"at": "mealie/routes/groups/controller_group_ai_providers.py:25", "has": "/groups/ai-providers/providers"}]` |  |  |  |  |  | GET /api/groups/ai-providers/settings, PUT /api/groups/ai-providers/settings, POST /api/groups/ai-providers/providers, POST /api/groups/ai-providers/providers/test, POST /api/groups/ai-providers/providers/{provider_id}/test, GET /api/groups/ai-providers/providers/{provider_id}, PUT /api/groups/ai-providers/providers/{provider_id}, DELETE /api/groups/ai-providers/providers/{provider_id}, GET /api/groups/ai-providers/prompts, PUT /api/groups/ai-providers/prompts/{prompt_name}, DELETE /api/groups/ai-providers/prompts/{prompt_name} |
| Labels API | servizio o API |  | Groups API |  | Labels of foods and shopping items. | mealie/routes/groups/controller_labels.py, mealie/services/group_services/labels_service.py | `[{"at": "mealie/routes/groups/controller_labels.py:22", "has": "/groups/labels"}]` |  |  |  |  |  | GET /api/groups/labels, POST /api/groups/labels, GET /api/groups/labels/empty, POST /api/groups/labels/merge, GET /api/groups/labels/{item_id}, PUT /api/groups/labels/{item_id}, DELETE /api/groups/labels/{item_id} |
| Reports API | servizio o API |  | Groups API |  | Reports of imports and migrations. | mealie/routes/groups/controller_group_reports.py | `[{"at": "mealie/routes/groups/controller_group_reports.py:13", "has": "/groups/reports"}]` |  |  |  |  |  | GET /api/groups/reports, GET /api/groups/reports/{item_id}, DELETE /api/groups/reports/{item_id} |
| Migrations API | servizio o API |  | Groups API |  | Import of archives of ten other recipe managers. | mealie/routes/groups/controller_migrations.py, mealie/services/migrations | `[{"at": "mealie/routes/groups/controller_migrations.py:53", "has": "SupportedMigrations"}]` |  |  |  |  |  | POST /api/groups/migrations |
| Seeders API | servizio o API |  | Groups API |  | Seeding of foods and units in a language. | mealie/routes/groups/controller_seeder.py, mealie/services/seeder, mealie/repos/seed | `[{"at": "mealie/routes/groups/controller_seeder.py:12", "has": "/groups/seeders"}]` |  |  |  |  |  | POST /api/groups/seeders/foods, POST /api/groups/seeders/units |
| Recipes API | servizio o API |  | API |  | Routes and services of recipes. | mealie/routes/recipe, mealie/routes/shared, mealie/routes/comments, mealie/routes/parser, mealie/services/recipe | `[{"at": "mealie/routes/recipe/__init__.py:7", "has": "APIRouter()"}]` |  |  |  |  |  |  |
| Recipe import API | servizio o API |  | Recipes API |  | Creation of recipes from an address, pasted source, AI material or an archive; progress is streamed as server-sent events. | mealie/routes/recipe/recipe_crud_routes.py::parse_recipe_url, mealie/routes/recipe/recipe_crud_routes.py::create_recipe_from_html_or_json, mealie/routes/recipe/recipe_crud_routes.py::create_recipe_with_ai, mealie/routes/recipe/recipe_crud_routes.py::parse_recipe_url_bulk, mealie/routes/recipe/recipe_crud_routes.py::create_recipe_from_zip, mealie/routes/recipe/recipe_crud_routes.py::create_recipe_from_image, mealie/routes/recipe/recipe_crud_routes.py::test_parse_recipe_url, mealie/services/scraper/recipe_bulk_scraper.py, mealie/services/recipe/ai_recipe_service.py | `[{"at": "mealie/routes/recipe/recipe_crud_routes.py:259", "has": "/create/url/stream"}]` |  |  |  |  |  | POST /api/recipes/test-scrape-url, POST /api/recipes/create/html-or-json, POST /api/recipes/create/html-or-json/stream, POST /api/recipes/create/url, POST /api/recipes/create/url/stream, POST /api/recipes/create/ai, POST /api/recipes/create/ai/stream, POST /api/recipes/create/url/bulk, POST /api/recipes/create/zip, POST /api/recipes/create/image |
| Recipe editing API | servizio o API |  | Recipes API |  | Reading, searching, creating, changing and deleting recipes, their images and assets. | mealie/routes/recipe/recipe_crud_routes.py::RecipeController, mealie/services/recipe/recipe_service.py, mealie/services/recipe/recipe_data_service.py | `[{"at": "mealie/routes/recipe/recipe_crud_routes.py:138", "has": "class RecipeController"}]` |  |  |  |  |  | GET /api/recipes, GET /api/recipes/suggestions, GET /api/recipes/{slug}, POST /api/recipes, POST /api/recipes/{slug}/duplicate, PUT /api/recipes/{slug}, PUT /api/recipes, PATCH /api/recipes/{slug}, PATCH /api/recipes, PATCH /api/recipes/{slug}/last-made, DELETE /api/recipes/{slug}, POST /api/recipes/{slug}/image, PUT /api/recipes/{slug}/image, DELETE /api/recipes/{slug}/image, POST /api/recipes/{slug}/assets, POST /api/recipes/{slug}/assets/url |
| Recipe bulk actions API | servizio o API |  | Recipes API |  | Tagging, categorizing, settings, deletion and export of many recipes. | mealie/routes/recipe/bulk_actions.py, mealie/services/recipe/recipe_bulk_service.py, mealie/services/exporter | `[{"at": "mealie/routes/recipe/bulk_actions.py:26", "has": "/bulk-actions"}]` |  |  |  |  |  | POST /api/recipes/bulk-actions/tag, POST /api/recipes/bulk-actions/settings, POST /api/recipes/bulk-actions/categorize, POST /api/recipes/bulk-actions/delete, POST /api/recipes/bulk-actions/export, GET /api/recipes/bulk-actions/export/{export_id}/download, GET /api/recipes/bulk-actions/export, DELETE /api/recipes/bulk-actions/export/purge |
| Recipe exports API | servizio o API |  | Recipes API |  | Export of one recipe by template or as PDF. | mealie/routes/recipe/exports.py, mealie/services/recipe/recipe_pdf_service.py, mealie/services/recipe/template_service.py | `[{"at": "mealie/routes/recipe/exports.py:41", "has": "/exports/pdf"}]` |  |  |  |  |  | GET /api/recipes/exports, GET /api/recipes/{slug}/exports, GET /api/recipes/{slug}/exports/pdf |
| Recipe sharing API | servizio o API |  | Recipes API |  | Share links and the public reading of a shared recipe. | mealie/routes/shared, mealie/routes/recipe/shared_routes.py | `[{"at": "mealie/routes/shared/__init__.py:13", "has": "/shared/recipes"}]` |  |  |  |  |  | GET /api/shared/recipes, POST /api/shared/recipes, GET /api/shared/recipes/{item_id}, DELETE /api/shared/recipes/{item_id}, GET /api/recipes/shared/{token_id}, GET /api/recipes/shared/{token_id}/zip |
| Recipe comments API | servizio o API |  | Recipes API |  | Comments on recipes. | mealie/routes/comments, mealie/routes/recipe/comments.py | `[{"at": "mealie/routes/comments/__init__.py:21", "has": "/comments"}]` |  |  |  |  |  | GET /api/comments, POST /api/comments, GET /api/comments/{item_id}, PUT /api/comments/{item_id}, DELETE /api/comments/{item_id}, GET /api/recipes/{slug}/comments |
| Recipe timeline API | servizio o API |  | Recipes API |  | Timeline events of recipes and their pictures. | mealie/routes/recipe/timeline_events.py | `[{"at": "mealie/routes/recipe/timeline_events.py:28", "has": "/timeline/events"}]` |  |  |  |  |  | GET /api/recipes/timeline/events, POST /api/recipes/timeline/events, GET /api/recipes/timeline/events/{item_id}, PUT /api/recipes/timeline/events/{item_id}, DELETE /api/recipes/timeline/events/{item_id}, PUT /api/recipes/timeline/events/{item_id}/image |
| Ingredient parser API | servizio o API |  | Recipes API |  | Splits an ingredient text into quantity, unit, food and note with one of three parsers. | mealie/routes/parser, mealie/services/parser_services | `[{"at": "mealie/routes/parser/ingredient_parser.py:13", "has": "/ingredient"}]` |  |  |  |  |  | POST /api/parser/ingredient, POST /api/parser/ingredients |
| Organizers API | servizio o API |  | API |  | Categories, tags and tools of the group. | mealie/routes/organizers | `[{"at": "mealie/routes/organizers/__init__.py:5", "has": "/organizers"}]` |  |  |  |  |  | GET /api/organizers/categories, POST /api/organizers/categories, GET /api/organizers/categories/empty, POST /api/organizers/categories/merge, GET /api/organizers/categories/{item_id}, PUT /api/organizers/categories/{item_id}, DELETE /api/organizers/categories/{item_id}, GET /api/organizers/categories/slug/{category_slug}, GET /api/organizers/tags, POST /api/organizers/tags, GET /api/organizers/tags/empty, POST /api/organizers/tags/merge, GET /api/organizers/tags/{item_id}, PUT /api/organizers/tags/{item_id}, DELETE /api/organizers/tags/{item_id}, GET /api/organizers/tags/slug/{tag_slug}, GET /api/organizers/tools, POST /api/organizers/tools, GET /api/organizers/tools/empty, POST /api/organizers/tools/merge, GET /api/organizers/tools/{item_id}, PUT /api/organizers/tools/{item_id}, DELETE /api/organizers/tools/{item_id}, GET /api/organizers/tools/slug/{tool_slug} |
| Foods and units API | servizio o API |  | API |  | Ingredient foods and units of the group. | mealie/routes/unit_and_foods | `[{"at": "mealie/routes/unit_and_foods/foods.py:22", "has": "/foods"}]` |  |  |  |  |  | GET /api/foods, POST /api/foods, GET /api/foods/empty, PUT /api/foods/merge, GET /api/foods/{item_id}, PUT /api/foods/{item_id}, DELETE /api/foods/{item_id}, GET /api/units, POST /api/units, PUT /api/units/merge, GET /api/units/{item_id}, PUT /api/units/{item_id}, DELETE /api/units/{item_id} |
| Public explore API | servizio o API |  | API |  | Reading of the public content of a group without a session. | mealie/routes/explore, mealie/repos/public_visibility.py | `[{"at": "mealie/routes/explore/__init__.py:11", "has": "/explore/groups"}]` |  |  |  |  |  | GET /api/explore/groups/{group_slug}/foods, GET /api/explore/groups/{group_slug}/foods/{item_id}, GET /api/explore/groups/{group_slug}/households, GET /api/explore/groups/{group_slug}/households/{household_slug}, GET /api/explore/groups/{group_slug}/organizers/categories, GET /api/explore/groups/{group_slug}/organizers/categories/{item_id}, GET /api/explore/groups/{group_slug}/organizers/tags, GET /api/explore/groups/{group_slug}/organizers/tags/{item_id}, GET /api/explore/groups/{group_slug}/organizers/tools, GET /api/explore/groups/{group_slug}/organizers/tools/{item_id}, GET /api/explore/groups/{group_slug}/cookbooks, GET /api/explore/groups/{group_slug}/cookbooks/{item_id}, GET /api/explore/groups/{group_slug}/recipes, GET /api/explore/groups/{group_slug}/recipes/suggestions, GET /api/explore/groups/{group_slug}/recipes/{recipe_slug} |
| Admin API | servizio o API |  | API |  | Routes that only an administrator may call. | mealie/routes/admin | `[{"at": "mealie/routes/admin/__init__.py:15", "has": "/admin"}]` |  |  |  |  |  |  |
| Admin management API | servizio o API |  | Admin API |  | Users, households, groups and their AI providers. | mealie/routes/admin/admin_management_users.py, mealie/routes/admin/admin_management_households.py, mealie/routes/admin/admin_management_groups.py, mealie/routes/admin/admin_management_ai_providers.py | `[{"at": "mealie/routes/admin/admin_management_users.py:18", "has": "/users"}]` |  |  |  |  |  | GET /api/admin/users, POST /api/admin/users, POST /api/admin/users/unlock, GET /api/admin/users/{item_id}, PUT /api/admin/users/{item_id}, DELETE /api/admin/users/{item_id}, POST /api/admin/users/password-reset-token, GET /api/admin/households, POST /api/admin/households, GET /api/admin/households/{item_id}, PUT /api/admin/households/{item_id}, DELETE /api/admin/households/{item_id}, GET /api/admin/groups, POST /api/admin/groups, GET /api/admin/groups/{item_id}, PUT /api/admin/groups/{item_id}, DELETE /api/admin/groups/{item_id}, POST /api/admin/groups/{group_id}/ai-providers/providers, GET /api/admin/groups/{group_id}/ai-providers/providers/{provider_id}, PUT /api/admin/groups/{group_id}/ai-providers/providers/{provider_id}, DELETE /api/admin/groups/{group_id}/ai-providers/providers/{provider_id}, GET /api/admin/groups/{group_id}/ai-providers/prompts, PUT /api/admin/groups/{group_id}/ai-providers/prompts/{prompt_name}, DELETE /api/admin/groups/{group_id}/ai-providers/prompts/{prompt_name} |
| Backups API | servizio o API |  | Admin API |  | Backups of the database and the data directory. | mealie/routes/admin/admin_backups.py, mealie/services/backups_v2 | `[{"at": "mealie/routes/admin/admin_backups.py:17", "has": "/backups"}]` |  |  |  |  |  | GET /api/admin/backups, POST /api/admin/backups, GET /api/admin/backups/{file_name}, DELETE /api/admin/backups/{file_name}, POST /api/admin/backups/upload, POST /api/admin/backups/{file_name}/restore |
| Maintenance API | servizio o API |  | Admin API |  | Storage summary and cleaning of the data directory. | mealie/routes/admin/admin_maintenance.py | `[{"at": "mealie/routes/admin/admin_maintenance.py:13", "has": "/maintenance"}]` |  |  |  |  |  | GET /api/admin/maintenance, GET /api/admin/maintenance/storage, POST /api/admin/maintenance/clean/images, POST /api/admin/maintenance/clean/temp, POST /api/admin/maintenance/clean/recipe-folders |
| Site settings API | servizio o API |  | Admin API |  | Server facts and checks, test e-mail and test of an AI provider. | mealie/routes/admin/admin_about.py, mealie/routes/admin/admin_email.py, mealie/routes/admin/admin_debug.py, mealie/core/release_checker.py | `[{"at": "mealie/routes/admin/admin_about.py:8", "has": "/about"}]` |  |  |  |  |  | GET /api/admin/about, GET /api/admin/about/statistics, GET /api/admin/about/check, GET /api/admin/email, POST /api/admin/email, POST /api/admin/debug/openai/{provider_id} |
| Validators API | servizio o API |  | API |  | Whether a name is already taken. | mealie/routes/validators | `[{"at": "mealie/routes/validators/validators.py:16", "has": "/user/name"}]` |  |  |  |  |  | GET /api/validators/user/name, GET /api/validators/user/email, GET /api/validators/group, GET /api/validators/household, GET /api/validators/recipe |
| Media API | servizio o API |  | API |  | Pictures and assets of recipes and users, and the download of a file with a short-lived token. | mealie/routes/media, mealie/routes/utility_routes.py | `[{"at": "mealie/routes/media/__init__.py:8", "has": "/api/media"}]` |  |  |  |  |  | GET /api/media/recipes/{recipe_id}/images/{file_name}, GET /api/media/recipes/{recipe_id}/images/timeline/{timeline_event_id}/{file_name}, GET /api/media/recipes/{recipe_id}/assets/{file_name}, GET /api/media/users/{user_id}/{file_name}, GET /api/media/docker/validate.txt, GET /api/utils/download |
| Page server | servizio o API |  | API |  | Serves the generated web app in production, with recipe metadata and the web app manifest. | mealie/routes/spa | `[{"at": "mealie/routes/spa/__init__.py:284", "has": "app.mount"}]` |  |  |  |  |  | GET /g/{group_slug}/r/{recipe_slug}, GET /g/{group_slug}/shared/r/{token_id}, GET /manifest.webmanifest |
| Recipe scraper | funzionalità |  | API |  | Fetches a page safely and turns it into a recipe with an ordered list of strategies. | mealie/services/scraper, mealie/pkgs/safehttp | `[{"at": "mealie/services/scraper/recipe_scraper.py:35", "has": "class RecipeScraper"}]` |  |  |  |  |  |  |
| AI import workflow | funzionalità |  | API |  | Steps that compile a source, build a recipe, translate, enrich and organize it with AI. | mealie/services/recipe/import_workflow, mealie/services/openai | `[{"at": "mealie/services/recipe/import_workflow/workflow.py:13", "has": "DEFAULT_WORKFLOW_STEPS"}]` |  |  |  |  |  |  |
| Event bus | funzionalità |  | API |  | Publishes the events of a household to its notifiers and webhooks. | mealie/services/event_bus_service | `[{"at": "mealie/services/event_bus_service/event_bus_service.py:43", "has": "class EventBusService"}]` |  |  |  |  |  |  |
| E-mail service | funzionalità |  | API |  | Renders and sends the e-mails. | mealie/services/email | `[{"at": "mealie/services/email/email_service.py:69", "has": "send_test_email"}]` |  |  |  |  |  |  |
| Scheduled tasks | funzionalità |  | API |  | The scheduler started with the server and its jobs. | mealie/services/scheduler | `[{"at": "mealie/services/scheduler/scheduler_service.py:20", "has": "class SchedulerService"}]` |  |  |  |  |  |  |
| Expired share links purge | lavoro a orario |  | Scheduled tasks |  | Daily: deletes share links past their date. | mealie/services/scheduler/tasks/purge_expired_share_tokens.py | `[{"at": "mealie/app.py:136", "has": "purge_expired_tokens"}]` |  |  |  |  |  |  |
| Invitations purge | lavoro a orario |  | Scheduled tasks |  | Daily: deletes old invitation tokens. | mealie/services/scheduler/tasks/purge_registration.py | `[{"at": "mealie/app.py:137", "has": "purge_group_registration"}]` |  |  |  |  |  |  |
| Password resets purge | lavoro a orario |  | Scheduled tasks |  | Daily: deletes expired password reset tokens. | mealie/services/scheduler/tasks/purge_password_reset.py | `[{"at": "mealie/app.py:138", "has": "purge_password_reset_tokens"}]` |  |  |  |  |  |  |
| Data exports purge | lavoro a orario |  | Scheduled tasks |  | Daily: deletes expired exports and their files. | mealie/services/scheduler/tasks/purge_group_exports.py | `[{"at": "mealie/app.py:139", "has": "purge_group_data_exports"}]` |  |  |  |  |  |  |
| Meal plan timeline events | lavoro a orario |  | Scheduled tasks |  | Daily: records the recipes planned for today as made. | mealie/services/scheduler/tasks/create_timeline_events.py | `[{"at": "mealie/app.py:140", "has": "create_mealplan_timeline_events"}]` |  |  |  |  |  |  |
| Checked items cleanup | lavoro a orario |  | Scheduled tasks |  | Daily: trims the checked items of every shopping list. | mealie/services/scheduler/tasks/delete_old_checked_shopping_list_items.py | `[{"at": "mealie/app.py:141", "has": "delete_old_checked_list_items"}]` |  |  |  |  |  |  |
| Webhook posting | lavoro a orario |  | Scheduled tasks |  | Every five minutes: posts the webhooks whose time has come. | mealie/services/scheduler/tasks/post_webhooks.py | `[{"at": "mealie/app.py:145", "has": "post_group_webhooks"}]` |  |  |  |  |  |  |
| Locked users reset | lavoro a orario |  | Scheduled tasks |  | Every hour: unlocks users whose lockout has ended. | mealie/services/scheduler/tasks/reset_locked_users.py | `[{"at": "mealie/app.py:149", "has": "locked_user_reset"}]` |  |  |  |  |  |  |
| Recipe files | filesystem |  | API |  | Folder of each recipe with its images, assets and timeline pictures. | mealie/core/settings/directories.py::RECIPE_DATA_DIR, mealie/services/recipe/recipe_data_service.py | `[{"at": "mealie/core/settings/directories.py:9", "has": "recipes"}]` |  |  |  |  |  |  |
| User images | filesystem |  | API |  | Profile pictures. | mealie/core/settings/directories.py::USER_DIR, mealie/routes/users/images.py | `[{"at": "mealie/core/settings/directories.py:8", "has": "users"}]` |  |  |  |  |  |  |
| Backup files | filesystem |  | API |  | The zip files of the backups. | mealie/core/settings/directories.py::BACKUP_DIR | `[{"at": "mealie/core/settings/directories.py:7", "has": "backups"}]` |  |  |  |  |  |  |
| Group export files | filesystem |  | API |  | The zip files of the data exports, per group. | mealie/core/settings/directories.py::GROUPS_DIR | `[{"at": "mealie/core/settings/directories.py:12", "has": "groups"}]` |  |  |  |  |  |  |
| Export templates | filesystem |  | API |  | The operator's templates for exporting a recipe. | mealie/core/settings/directories.py::TEMPLATE_DIR | `[{"at": "mealie/core/settings/directories.py:10", "has": "templates"}]` |  |  |  |  |  |  |
| Log file | filesystem |  | API |  | The production log in the data directory. | mealie/core/logger/logconf.prod.json | `[{"at": "mealie/core/logger/logconf.prod.json:42", "has": "mealie.log"}]` |  |  |  |  |  |  |
| SQLite file | filesystem |  | Database |  | The default database, one file in the data directory. | mealie/core/settings/db_providers.py::SQLiteProvider | `[{"at": "mealie/core/settings/db_providers.py:25", "has": "mealie.db"}]` |  |  |  |  |  |  |
| Recipe | entità |  | Database | Database | A recipe with its ingredients, steps, notes, nutrition, settings and assets. | mealie/db/models/recipe/recipe.py::RecipeModel, store:database/recipes | `[{"at": "mealie/db/models/recipe/recipe.py:42", "has": "\"recipes\""}]` |  |  |  |  |  |  |
| Food | entità |  | Database | Database | An ingredient food with its aliases and substitutions. | mealie/db/models/recipe/ingredient.py::IngredientFoodModel, store:database/ingredient_foods | `[{"at": "mealie/db/models/recipe/ingredient.py:212", "has": "ingredient_foods"}]` |  |  |  |  |  |  |
| Unit | entità |  | Database | Database | A unit of measure. | mealie/db/models/recipe/ingredient.py::IngredientUnitModel, store:database/ingredient_units | `[{"at": "mealie/db/models/recipe/ingredient.py:91", "has": "ingredient_units"}]` |  |  |  |  |  |  |
| Category | entità |  | Database | Database | A category of recipes. | mealie/db/models/recipe/category.py::Category, store:database/categories | `[{"at": "mealie/db/models/recipe/category.py:54", "has": "categories"}]` |  |  |  |  |  |  |
| Tag | entità |  | Database | Database | A tag of recipes. | mealie/db/models/recipe/tag.py::Tag, store:database/tags | `[{"at": "mealie/db/models/recipe/tag.py:46", "has": "tags"}]` |  |  |  |  |  |  |
| Tool | entità |  | Database | Database | A kitchen tool. | mealie/db/models/recipe/tool.py::Tool, store:database/tools | `[{"at": "mealie/db/models/recipe/tool.py:42", "has": "tools"}]` |  |  |  |  |  |  |
| Label | entità |  | Database | Database | A label of foods and shopping items. | mealie/db/models/recipe/labels.py::MultiPurposeLabel, store:database/multi_purpose_labels | `[{"at": "mealie/db/models/recipe/labels.py:18", "has": "multi_purpose_labels"}]` |  |  |  |  |  |  |
| Comment | entità |  | Database | Database | A comment on a recipe. | mealie/db/models/recipe/comment.py::RecipeComment, store:database/recipe_comments | `[{"at": "mealie/db/models/recipe/comment.py:17", "has": "recipe_comments"}]` |  |  |  |  |  |  |
| Timeline event | entità |  | Database | Database | An event in the life of a recipe. | mealie/db/models/recipe/recipe_timeline.py::RecipeTimelineEvent, store:database/recipe_timeline_events | `[{"at": "mealie/db/models/recipe/recipe_timeline.py:20", "has": "recipe_timeline_events"}]` |  |  |  |  |  |  |
| Share link | entità |  | Database | Database | A token that opens one recipe until a date. | mealie/db/models/recipe/shared.py::RecipeShareTokenModel, store:database/recipe_share_tokens | `[{"at": "mealie/db/models/recipe/shared.py:22", "has": "recipe_share_tokens"}]` |  |  |  |  |  |  |
| Recipe rating | entità |  | Database | Database | A user's rating and favourite mark of a recipe. | mealie/db/models/users/user_to_recipe.py::UserToRecipe, store:database/users_to_recipes | `[{"at": "mealie/db/models/users/user_to_recipe.py:18", "has": "users_to_recipes"}]` |  |  |  |  |  |  |
| Last made date | entità |  | Database | Database | When a household last made a recipe. | mealie/db/models/household/household_to_recipe.py::HouseholdToRecipe, store:database/households_to_recipes | `[{"at": "mealie/db/models/household/household_to_recipe.py:20", "has": "households_to_recipes"}]` |  |  |  |  |  |  |
| User | entità |  | Database | Database | An account. | mealie/db/models/users/users.py::User, store:database/users | `[{"at": "mealie/db/models/users/users.py:52", "has": "users"}]` |  |  |  |  |  |  |
| API token | entità |  | Database | Database | A long-lived token of a user. | mealie/db/models/users/users.py::LongLiveToken, store:database/long_live_tokens | `[{"at": "mealie/db/models/users/users.py:28", "has": "long_live_tokens"}]` |  |  |  |  |  |  |
| Password reset | entità |  | Database | Database | A token to choose a new password. | mealie/db/models/users/password_reset.py::PasswordResetModel, store:database/password_reset_tokens | `[{"at": "mealie/db/models/users/password_reset.py:14", "has": "password_reset_tokens"}]` |  |  |  |  |  |  |
| Group record | entità |  | Database | Database | A group and its preferences: the tenant of the data. | mealie/db/models/group/group.py::Group, mealie/db/models/group/preferences.py::GroupPreferencesModel, store:database/groups, store:database/group_preferences | `[{"at": "mealie/db/models/group/group.py:33", "has": "groups"}]` |  |  |  |  |  |  |
| Household record | entità |  | Database | Database | A household and its preferences, with the calendar token. | mealie/db/models/household/household.py::Household, mealie/db/models/household/preferences.py::HouseholdPreferencesModel, store:database/households, store:database/household_preferences | `[{"at": "mealie/db/models/household/household.py:29", "has": "households"}]` |  |  |  |  |  |  |
| Invitation | entità |  | Database | Database | A token to join a household. | mealie/db/models/household/invite_tokens.py::GroupInviteToken, store:database/invite_tokens | `[{"at": "mealie/db/models/household/invite_tokens.py:16", "has": "invite_tokens"}]` |  |  |  |  |  |  |
| Meal plan entry | entità |  | Database | Database | A meal of a day or of a range of days. | mealie/db/models/household/mealplan.py::GroupMealPlan, store:database/group_meal_plans | `[{"at": "mealie/db/models/household/mealplan.py:56", "has": "group_meal_plans"}]` |  |  |  |  |  |  |
| Meal plan rule | entità |  | Database | Database | A filter on the recipes a random meal may take. | mealie/db/models/household/mealplan.py::GroupMealPlanRules, store:database/group_meal_plan_rules | `[{"at": "mealie/db/models/household/mealplan.py:31", "has": "group_meal_plan_rules"}]` |  |  |  |  |  |  |
| Shopping list record | entità |  | Database | Database | A shopping list with its recipe references and label order. | mealie/db/models/household/shopping_list.py::ShoppingList, store:database/shopping_lists | `[{"at": "mealie/db/models/household/shopping_list.py:149", "has": "shopping_lists"}]` |  |  |  |  |  |  |
| Shopping list item | entità |  | Database | Database | An item of a shopping list. | mealie/db/models/household/shopping_list.py::ShoppingListItem, store:database/shopping_list_items | `[{"at": "mealie/db/models/household/shopping_list.py:51", "has": "shopping_list_items"}]` |  |  |  |  |  |  |
| Cookbook | entità |  | Database | Database | A saved filter of recipes. | mealie/db/models/household/cookbook.py::CookBook, store:database/cookbooks | `[{"at": "mealie/db/models/household/cookbook.py:19", "has": "cookbooks"}]` |  |  |  |  |  |  |
| Recipe action | entità |  | Database | Database | An address to which a recipe is sent or that opens with it. | mealie/db/models/household/recipe_action.py::GroupRecipeAction, store:database/recipe_actions | `[{"at": "mealie/db/models/household/recipe_action.py:16", "has": "recipe_actions"}]` |  |  |  |  |  |  |
| Notifier | entità |  | Database | Database | An Apprise address and the events it wants. | mealie/db/models/household/events.py::GroupEventNotifierModel, store:database/group_events_notifiers | `[{"at": "mealie/db/models/household/events.py:61", "has": "group_events_notifiers"}]` |  |  |  |  |  |  |
| Webhook | entità |  | Database | Database | An address that receives the meal plan at a time of day. | mealie/db/models/household/webhooks.py::GroupWebhooksModel, store:database/webhook_urls | `[{"at": "mealie/db/models/household/webhooks.py:17", "has": "webhook_urls"}]` |  |  |  |  |  |  |
| Report | entità |  | Database | Database | The outcome of an import or migration. | mealie/db/models/group/report.py::ReportModel, store:database/group_reports, store:database/report_entries | `[{"at": "mealie/db/models/group/report.py:36", "has": "group_reports"}]` |  |  |  |  |  |  |
| Data export | entità |  | Database | Database | An export file and its expiry. | mealie/db/models/group/exports.py::GroupDataExportsModel, store:database/group_data_exports | `[{"at": "mealie/db/models/group/exports.py:15", "has": "group_data_exports"}]` |  |  |  |  |  |  |
| AI provider | entità |  | Database | Database | The AI providers of a group, which one does what, and its changed prompts. | mealie/db/models/group/ai_providers.py::AIProvider, mealie/db/models/group/ai_providers.py::AIProviderSettings, mealie/db/models/group/ai_providers.py::AIPromptOverride, store:database/ai_providers, store:database/ai_provider_settings, store:database/ai_prompt_overrides | `[{"at": "mealie/db/models/group/ai_providers.py:65", "has": "ai_providers"}]` |  |  |  |  |  |  |
| Pull request checks | altro |  | CI workflows | Github Actions | Runs the checks of a pull request and lints its title. | .github/workflows/pull-requests.yml, .github/workflows/pull-request-lint.yml | `[{"at": ".github/workflows/pull-requests.yml:4", "has": "pull_request"}]` |  |  |  |  |  |  |
| Backend checks | altro |  | CI workflows | Github Actions | Lints, type checks and tests the API on SQLite and PostgreSQL. | .github/workflows/test-backend.yml | `[{"at": ".github/workflows/test-backend.yml:130", "has": "py:test"}]` |  |  |  |  |  |  |
| Frontend checks | altro |  | CI workflows | Github Actions | Lints and tests the web app. | .github/workflows/test-frontend.yml | `[{"at": ".github/workflows/test-frontend.yml:39", "has": "test:ci"}]` |  |  |  |  |  |  |
| End-to-end checks | altro |  | CI workflows | Github Actions | Builds the image, starts the test environment and runs Playwright. | .github/workflows/e2e.yml | `[{"at": ".github/workflows/e2e.yml:72", "has": "playwright test"}]` |  |  |  |  |  |  |
| Package build | altro |  | CI workflows | Github Actions | Generates the web app and builds the Python wheel that holds it. | .github/workflows/build-package.yml | `[{"at": ".github/workflows/build-package.yml:51", "has": "py:package"}]` |  |  |  |  |  |  |
| Image publishing | altro |  | CI workflows | Github Actions | Builds and pushes the multi-platform image. | .github/workflows/publish.yml | `[{"at": ".github/workflows/publish.yml:63", "has": "Build and push"}]` |  |  |  |  |  |  |
| Nightly build | altro |  | CI workflows | Github Actions | Publishes the nightly image on every push to the main branch. | .github/workflows/nightly.yml | `[{"at": ".github/workflows/nightly.yml:79", "has": "nightly"}]` |  |  |  |  |  |  |
| Release | altro |  | CI workflows | Github Actions | Bumps the version, checks, publishes and announces a release, or rolls it back. | .github/workflows/release.yml, .github/workflows/release-drafter.yml, cliff.toml | `[{"at": ".github/workflows/release.yml:8", "has": "commit-version-bump"}]` |  |  |  |  |  |  |
| Documentation deployment | altro |  | CI workflows | Github Actions | Builds and publishes the documentation. | .github/workflows/docs.yml | `[{"at": ".github/workflows/docs.yml:40", "has": "zensical build"}]` |  |  |  |  |  |  |
| Locale sync | lavoro a orario |  | CI workflows | Github Actions | Every Sunday: removes Crowdin approvals, regenerates the locale lists and opens a pull request. | .github/workflows/locale-sync.yml | `[{"at": ".github/workflows/locale-sync.yml:6", "has": "cron"}]` |  |  |  |  |  |  |
| Pre-commit update | lavoro a orario |  | CI workflows | Github Actions | Every Monday: updates the pre-commit hooks with a pull request. | .github/workflows/scheduled-checks.yml | `[{"at": ".github/workflows/scheduled-checks.yml:6", "has": "cron"}]` |  |  |  |  |  |  |
| Stale sweep | lavoro a orario |  | CI workflows | Github Actions | Every day: marks issues and pull requests without activity. | .github/workflows/stale.yml | `[{"at": ".github/workflows/stale.yml:5", "has": "cron"}]` |  |  |  |  |  |  |
| Code scan | lavoro a orario |  | CI workflows | Github Actions | Every Wednesday, on push and on pull requests: CodeQL analysis. | .github/workflows/codeql.yml | `[{"at": ".github/workflows/codeql.yml:18", "has": "cron"}]` |  |  |  |  |  |  |
| Container scan | altro |  | CI workflows | Github Actions | Builds the image and scans it with Trivy. | .github/workflows/partial-trivy-container-scanning.yml | `[{"at": ".github/workflows/partial-trivy-container-scanning.yml:29", "has": "trivy-action"}]` |  |  |  |  |  |  |
| Auto-merge | altro |  | CI workflows | Github Actions | Approves and merges the dependency and translation pull requests of known bots. | .github/workflows/auto-merge-dependencies.yml, .github/workflows/auto-merge-l10n.yml | `[{"at": ".github/workflows/auto-merge-l10n.yml:97", "has": "Auto-approved"}]` |  |  |  |  |  |  |

## 4. Flows

### Password sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Household member, Login, Authentication API, User, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login | the sign-in form |

**Effects**

| node | what |
| --- | --- |
| Session | the session cookie is set |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household member | Login | user name and password | attiva | frontend/app/pages/login.vue:67 | authenticate |
| 2 | Login | Authentication API | credentials | chiama | frontend/app/composables/use-auth-backend.ts:142 | /api/auth/token |
| 3 | User | Authentication API | account and failed attempts | legge | mealie/core/security/providers/auth_provider.py:40 | users.get_one |
| 4 | Authentication API | Session | session token | scrive | mealie/routes/auth/auth.py:275 | set_session_cookie |

### LDAP sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Household member, Login, Authentication API, LDAP server, User, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login | the sign-in form |

**Effects**

| node | what |
| --- | --- |
| Session | the session cookie is set |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household member | Login | user name and password | attiva | frontend/app/pages/login.vue:67 | authenticate |
| 2 | Login | Authentication API | credentials | chiama | frontend/app/composables/use-auth-backend.ts:142 | /api/auth/token |
| 3 | Authentication API | LDAP server | search and bind with the user's password | chiama | mealie/core/security/providers/ldap_provider.py:152 | simple_bind_s |
| 4 | Authentication API | User | account created on first sign-in | scrive | mealie/core/security/providers/ldap_provider.py:179 | users.create |
| 5 | Authentication API | Session | session token | scrive | mealie/routes/auth/auth.py:275 | set_session_cookie |

### OpenID Connect sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Household member, Login, Authentication API, OpenID Connect provider, User, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login | the button of the provider, or the automatic redirect |

**Effects**

| node | what |
| --- | --- |
| Session | the session cookie is set |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household member | Login | choice of the provider | attiva | frontend/app/pages/login.vue:149 | oidcAuthenticate |
| 2 | Login | Authentication API | start of the sign-in, then the callback parameters | chiama | frontend/app/composables/use-mealie-auth.ts:42 | /api/auth/oauth/callback |
| 3 | Authentication API | OpenID Connect provider | authorization redirect and code exchange | chiama | mealie/routes/auth/auth.py:315 | authorize_access_token |
| 4 | OpenID Connect provider | Login | authorization code in the redirect | trasferisce | frontend/app/pages/login.vue:345 | params.has("code") |
| 5 | Authentication API | User | account and groups from the claims | scrive | mealie/core/security/providers/openid_provider.py:122 | users.create |
| 6 | Authentication API | Session | session token | scrive | mealie/routes/auth/auth.py:337 | set_session_cookie |

### Native client sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Native client, Authentication API, OpenID Connect provider, User, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Authentication API | POST /api/auth/oauth/native/token |

**Effects**

| node | what |
| --- | --- |
| Native client | a session token |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Native client | Authentication API | authorization code and verifier | chiama | mealie/routes/auth/auth.py:361 | /oauth/native/token |
| 2 | Authentication API | OpenID Connect provider | code exchange | chiama | mealie/routes/auth/auth.py:384 | fetch_access_token |
| 3 | Authentication API | User | account from the claims | scrive | mealie/core/security/providers/openid_provider.py:147 | users.update |
| 4 | Authentication API | Session | session token | scrive | mealie/routes/auth/auth.py:414 | set_session_cookie |
| 5 | Session | Native client | session token | trasferisce | mealie/routes/auth/auth.py:415 | MealieAuthToken.respond |

### Reverse proxy sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Login, Reverse proxy, Authentication API, User, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Login | the login page opens |
| rotta | Reverse proxy | the forwarded request |

**Effects**

| node | what |
| --- | --- |
| Session | the session cookie is set |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Login | Authentication API | sign-in request through the proxy | chiama | frontend/app/composables/use-mealie-auth.ts:52 | /api/auth/reverse-proxy |
| 2 | Reverse proxy | Authentication API | user name in a header | trasferisce | mealie/routes/auth/auth.py:435 | REVERSE_PROXY_AUTH_HEADER |
| 3 | Authentication API | User | account created on first sign-in | scrive | mealie/core/security/providers/reverse_proxy_provider.py:35 | users.create |
| 4 | Authentication API | Session | session token | scrive | mealie/routes/auth/auth.py:445 | set_session_cookie |

### Session refresh

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | Web app, Authentication API, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Web app | the refresh timer, or a 401 answer |

**Effects**

| node | what |
| --- | --- |
| Session | the session is renewed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Web app | Authentication API | current token | chiama | frontend/app/composables/use-auth-backend.ts:210 | /api/auth/refresh |
| 2 | Authentication API | Session | new token | scrive | mealie/routes/auth/auth.py:476 | set_session_cookie |

### Sign-out

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Household member, Web app, Authentication API, OpenID Connect provider, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Web app | the logout button |

**Effects**

| node | what |
| --- | --- |
| Session | the session ends |
| OpenID Connect provider | its session ends too, when configured |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household member | Web app | logout | attiva | frontend/app/components/Layout/LayoutParts/AppHeader.vue:76 | logout() |
| 2 | Web app | Authentication API | logout | chiama | frontend/app/composables/use-auth-backend.ts:161 | /api/auth/logout |
| 3 | Authentication API | Session | cleared cookies | scrive | mealie/routes/auth/auth.py:492 | set_cookie |
| 4 | Authentication API | OpenID Connect provider | address that ends the provider's session | usa | mealie/routes/auth/auth.py:223 | create_logout_url |

### User registration

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Register, Validators API, Users API, Invitation, Group record, User, Event bus |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Register | the registration wizard |

**Effects**

| node | what |
| --- | --- |
| User | a new account |
| Event bus | the sign-up event |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Register | account, group or invitation | attiva | frontend/app/pages/register/index.vue:223 | accountDetailsNext |
| 2 | Register | Validators API | names to check | chiama | frontend/app/pages/register/index.vue:392 | validators.group |
| 3 | Group record | Validators API | existing name | legge | mealie/routes/validators/validators.py:50 | groups.get_by_name |
| 4 | Register | Users API | registration | chiama | frontend/app/pages/register/index.vue:500 | register.register |
| 5 | Users API | Invitation | invitation and its remaining uses | scrive | mealie/services/user_services/registration_service.py:128 | group_invite_tokens.update |
| 6 | Users API | Group record | new group | scrive | mealie/services/user_services/registration_service.py:57 | create_group |
| 7 | Users API | User | new account | scrive | mealie/services/user_services/registration_service.py:47 | users.create |
| 8 | Users API | Event bus | sign-up event | chiama | mealie/routes/users/registration.py:35 | event_bus.dispatch |

### Household invitation

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Household manager, Profile, Invitations API, Invitation, E-mail service, SMTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Profile | the invitation dialog |

**Effects**

| node | what |
| --- | --- |
| Invitation | a token that joins the household |
| SMTP server | the invitation e-mail |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household manager | Profile | e-mail of the guest | attiva | frontend/app/components/Domain/User/UserInviteDialog.vue:67 | sendInvite |
| 2 | Profile | Invitations API | invitation | chiama | frontend/app/components/Domain/User/UserInviteDialog.vue:113 | createInvitation |
| 3 | Invitations API | Invitation | token and uses | scrive | mealie/routes/households/controller_invitations.py:60 | group_invite_tokens.create |
| 4 | Invitations API | E-mail service | invitation address | chiama | mealie/routes/households/controller_invitations.py:81 | send_invitation |
| 5 | E-mail service | SMTP server | invitation e-mail | chiama | mealie/services/email/email_senders.py:116 | send_message |

### Password reset request

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Forgot Password, Users API, Password reset, E-mail service, SMTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Forgot Password | the e-mail form |

**Effects**

| node | what |
| --- | --- |
| Password reset | a reset token |
| SMTP server | the reset e-mail |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Forgot Password | e-mail | attiva | frontend/app/pages/forgot-password.vue:17 | requestLink |
| 2 | Forgot Password | Users API | e-mail | chiama | frontend/app/pages/forgot-password.vue:103 | sendForgotPassword |
| 3 | Users API | Password reset | reset token | scrive | mealie/services/user_services/password_reset_service.py:40 | tokens_pw_reset.create |
| 4 | Users API | E-mail service | reset link | chiama | mealie/services/user_services/password_reset_service.py:66 | send_forgot_password |
| 5 | E-mail service | SMTP server | reset e-mail | chiama | mealie/services/email/email_senders.py:116 | send_message |

### Password reset

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Reset Password, Users API, Password reset, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Reset Password | the new password form |

**Effects**

| node | what |
| --- | --- |
| User | the password is changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Reset Password | new password | attiva | frontend/app/pages/reset-password.vue:17 | requestLink |
| 2 | Reset Password | Users API | token and new password | chiama | frontend/app/pages/reset-password.vue:140 | resetPassword |
| 3 | Users API | Password reset | token checked, then deleted | scrive | mealie/services/user_services/password_reset_service.py:88 | _delete_user_tokens |
| 4 | Users API | User | new password hash | scrive | mealie/services/user_services/password_reset_service.py:82 | update_password |

### API token creation

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Household member, API Tokens, Users API, API token |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | API Tokens | the create button |

**Effects**

| node | what |
| --- | --- |
| API token | a five-year token |
| API Tokens | the token is shown once |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household member | API Tokens | name of the token | attiva | frontend/app/pages/user/profile/api-tokens.vue:73 | createToken |
| 2 | API Tokens | Users API | name of the token | chiama | frontend/app/pages/user/profile/api-tokens.vue:158 | createAPIToken |
| 3 | Users API | API token | signed token | scrive | mealie/routes/users/api_tokens.py:45 | api_tokens.create |
| 4 | API token | API Tokens | the token to copy | trasferisce | frontend/app/pages/user/profile/api-tokens.vue:158 | createAPIToken |

### API access with a token

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | API client, Authentication API, API token, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Authentication API | any route that requires a user |

**Effects**

| node | what |
| --- | --- |
| User | the request runs as the token's owner |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | Authentication API | bearer token of a request | chiama | mealie/core/dependencies/dependencies.py:112 | validate_long_live_token |
| 2 | API token | Authentication API | stored token | legge | mealie/core/dependencies/dependencies.py:162 | api_tokens.multi_query |
| 3 | User | API token | owner of the token | legge | mealie/core/dependencies/dependencies.py:165 | token[0].user |

### First-time setup

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, First Time Setup, Users API, User, Admin management API, Group record, Household record, Seeders API, Food, Unit |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | First Time Setup | the wizard's last button |

**Effects**

| node | what |
| --- | --- |
| User | the default account is replaced |
| Group record | preferences of the group |
| Household record | preferences of the household |
| Food | seeded foods |
| Unit | seeded units |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | First Time Setup | answers of the wizard | attiva | frontend/app/pages/admin/setup.vue:292 | onFinish |
| 2 | First Time Setup | Users API | account and password | chiama | frontend/app/pages/admin/setup.vue:450 | users.updateOne |
| 3 | Users API | User | account | scrive | mealie/routes/users/crud.py:68 | users.update |
| 4 | First Time Setup | Admin management API | group and household preferences | chiama | frontend/app/pages/admin/setup.vue:521 | groups.updateOne |
| 5 | Admin management API | Group record | group preferences | scrive | mealie/routes/admin/admin_management_groups.py:64 | group_preferences.update |
| 6 | Admin management API | Household record | household preferences | scrive | mealie/routes/admin/admin_management_households.py:70 | household_preferences.update |
| 7 | First Time Setup | Seeders API | language of the seed data | chiama | frontend/app/pages/admin/setup.vue:554 | seeders.foods |
| 8 | Seeders API | Food | seeded foods | scrive | mealie/repos/seed/seeders.py:143 | ingredient_foods.create_many |
| 9 | Seeders API | Unit | seeded units | scrive | mealie/repos/seed/seeders.py:63 | ingredient_units.create |

### Profile update

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Household member, Edit profile, Users API, User, User images |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Edit profile | the save button or the picture upload |

**Effects**

| node | what |
| --- | --- |
| User | the profile is saved |
| User images | the picture is saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household member | Edit profile | profile | attiva | frontend/app/pages/user/profile/edit.vue:102 | updateUser |
| 2 | Edit profile | Users API | profile, password or picture | chiama | frontend/app/pages/user/profile/edit.vue:298 | users.updateOne |
| 3 | Users API | User | profile | scrive | mealie/routes/users/crud.py:68 | users.update |
| 4 | Users API | User images | profile picture | scrive | mealie/routes/users/images.py:39 | copyfile |

### Recipe import from a web address

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Household member, Import with URL, Recipe import API, Recipe scraper, Recipe websites, FlareSolverr, Scraper proxy, Recipe files, Recipe, Event bus |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Import with URL | the import form |

**Effects**

| node | what |
| --- | --- |
| Recipe | the imported recipe |
| Recipe files | its image |
| Event bus | the created event |
| Recipe websites | pages read |
| FlareSolverr | a rendered page |
| Scraper proxy | the request leaves through it |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household member | Import with URL | address of a recipe | attiva | frontend/app/pages/g/[groupSlug]/r/create/url.vue:5 | createByUrl |
| 2 | Import with URL | Recipe import API | address, over a stream of progress events | chiama | frontend/app/pages/g/[groupSlug]/r/create/url.vue:284 | createOneByUrl |
| 3 | Recipe import API | Recipe scraper | address | chiama | mealie/routes/recipe/recipe_crud_routes.py:368 | create_from_html |
| 4 | Recipe scraper | Recipe websites | request of the page and its image | chiama | mealie/pkgs/safehttp/fetch.py:186 | client.stream |
| 5 | Recipe scraper | Scraper proxy | the same request, when a proxy is set | usa | mealie/pkgs/safehttp/fetch.py:330 | SCRAPER_PROXY_URL |
| 6 | Recipe scraper | FlareSolverr | blocked address to render | chiama | mealie/pkgs/safehttp/flaresolverr.py:45 | client.post |
| 7 | Recipe scraper | Recipe files | recipe image | scrive | mealie/services/scraper/scraper.py:96 | scrape_image |
| 8 | Recipe import API | Recipe | new recipe | scrive | mealie/routes/recipe/recipe_crud_routes.py:417 | service.create_one |
| 9 | Recipe import API | Event bus | recipe created | chiama | mealie/routes/recipe/recipe_crud_routes.py:425 | publish_event |

### Recipe import with the AI fallback

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Recipe import API, Recipe scraper, AI provider, AI import workflow, Openai, Recipe |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Recipe import API | POST /api/recipes/create/url/stream |

**Effects**

| node | what |
| --- | --- |
| Recipe | the imported recipe |
| Openai | a completion |
| AI provider | settings read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Recipe import API | Recipe scraper | page without structured data | chiama | mealie/routes/recipe/recipe_crud_routes.py:368 | create_from_html |
| 2 | AI provider | Recipe scraper | whether AI is enabled | legge | mealie/services/scraper/scraper_strategies.py:389 | group_ai_provider_settings |
| 3 | Recipe scraper | AI import workflow | page source | chiama | mealie/services/scraper/scraper_strategies.py:416 | RecipeImportWorkflow |
| 4 | AI import workflow | Openai | prompt and page text | chiama | mealie/services/openai/openai.py:500 | chat.completions |
| 5 | Recipe import API | Recipe | new recipe | scrive | mealie/routes/recipe/recipe_crud_routes.py:417 | service.create_one |

### Recipe import from HTML or JSON

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Household member, Import from HTML or JSON, Recipe import API, Recipe scraper, Recipe |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Import from HTML or JSON | the import form |

**Effects**

| node | what |
| --- | --- |
| Recipe | the imported recipe |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household member | Import from HTML or JSON | pasted source | attiva | frontend/app/pages/g/[groupSlug]/r/create/html.vue:4 | createFromHtmlOrJson |
| 2 | Import from HTML or JSON | Recipe import API | pasted source | chiama | frontend/app/pages/g/[groupSlug]/r/create/html.vue:264 | createOneByHtmlOrJson |
| 3 | Recipe import API | Recipe scraper | source of the page | chiama | mealie/routes/recipe/recipe_crud_routes.py:394 | _create_recipe_from_web |
| 4 | Recipe scraper | Recipe import API | recipe draft | trasferisce | mealie/services/scraper/scraper.py:67 | return new_recipe, extras |
| 5 | Recipe import API | Recipe | scraped recipe | scrive | mealie/routes/recipe/recipe_crud_routes.py:417 | service.create_one |
| 6 | Recipe import API | Recipe | recipe of the product's own export, kept whole | scrive | mealie/routes/recipe/recipe_crud_routes.py:400 | create_from_mealie_export |

### Bulk import of addresses

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Household member, Bulk URL Import, Recipe import API, Report, Recipe scraper, Recipe websites, Recipe |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Bulk URL Import | the import button |

**Effects**

| node | what |
| --- | --- |
| Recipe | imported recipes |
| Report | what went well and wrong |
| Recipe websites | pages read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household member | Bulk URL Import | list of addresses | attiva | frontend/app/pages/g/[groupSlug]/r/create/bulk.vue:137 | bulkCreate |
| 2 | Bulk URL Import | Recipe import API | addresses, tags and categories | chiama | frontend/app/pages/g/[groupSlug]/r/create/bulk.vue:189 | createManyByUrl |
| 3 | Recipe import API | Report | report of the import | scrive | mealie/services/scraper/recipe_bulk_scraper.py:41 | group_reports.create |
| 4 | Recipe import API | Recipe scraper | each address, in the background | chiama | mealie/services/scraper/recipe_bulk_scraper.py:86 | create_from_html |
| 5 | Recipe scraper | Recipe websites | request of each page | chiama | mealie/pkgs/safehttp/fetch.py:186 | client.stream |
| 6 | Recipe import API | Recipe | new recipes | scrive | mealie/services/scraper/recipe_bulk_scraper.py:109 | service.create_one |

### Recipe import with AI

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Household member, Import with AI, Recipe import API, AI import workflow, Recipe websites, Video platforms, Openai, Recipe, Recipe files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Import with AI | the import form |

**Effects**

| node | what |
| --- | --- |
| Recipe | the new recipe |
| Recipe files | its cover |
| Openai | completions |
| Video platforms | a downloaded video |
| Recipe websites | a page read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household member | Import with AI | text, images or address | attiva | frontend/app/pages/g/[groupSlug]/r/create/ai.vue:2 | createRecipe |
| 2 | Import with AI | Recipe import API | material and language | chiama | frontend/app/pages/g/[groupSlug]/r/create/ai.vue:267 | createOneWithAI |
| 3 | Recipe import API | AI import workflow | material | chiama | mealie/services/recipe/ai_recipe_service.py:106 | RecipeImportWorkflow |
| 4 | AI import workflow | Video platforms | video, subtitles and audio | chiama | mealie/services/openai/transcription.py:90 | extract_info |
| 5 | AI import workflow | Recipe websites | request of the page | chiama | mealie/services/recipe/import_workflow/steps/compile_source.py:101 | resilient_fetch |
| 6 | AI import workflow | Openai | prompts, source and audio | chiama | mealie/services/openai/openai.py:500 | chat.completions |
| 7 | Recipe import API | Recipe | new recipe | scrive | mealie/services/recipe/ai_recipe_service.py:60 | create_one |
| 8 | Recipe import API | Recipe files | cover image | scrive | mealie/services/recipe/ai_recipe_service.py:63 | write_image |

### Recipe import from an archive

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Household member, Import with .zip, Recipe import API, Recipe, Recipe files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Import with .zip | the create button |

**Effects**

| node | what |
| --- | --- |
| Recipe | the imported recipe |
| Recipe files | its image |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household member | Import with .zip | zip file | attiva | frontend/app/pages/g/[groupSlug]/r/create/zip.vue:31 | createByZip |
| 2 | Import with .zip | Recipe import API | zip file | chiama | frontend/app/pages/g/[groupSlug]/r/create/zip.vue:65 | /api/recipes/create/zip |
| 3 | Recipe import API | Recipe | recipe of the archive | scrive | mealie/routes/recipe/recipe_crud_routes.py:535 | create_from_zip |
| 4 | Recipe import API | Recipe files | image of the archive | scrive | mealie/services/recipe/recipe_service.py:548 | write_image |

### Scraper test

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | Household member, Debug Scraper, Recipe import API, Recipe scraper, Recipe websites |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Debug Scraper | the debug form |

**Effects**

| node | what |
| --- | --- |
| Debug Scraper | the scraped data is shown |
| Recipe websites | a page read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household member | Debug Scraper | address | attiva | frontend/app/pages/g/[groupSlug]/r/create/debug.vue:5 | debugUrl |
| 2 | Debug Scraper | Recipe import API | address | chiama | frontend/app/pages/g/[groupSlug]/r/create/debug.vue:109 | testCreateOneUrl |
| 3 | Recipe import API | Recipe scraper | address | chiama | mealie/routes/recipe/recipe_crud_routes.py:205 | scrape_url |
| 4 | Recipe scraper | Recipe websites | request of the page | chiama | mealie/pkgs/safehttp/fetch.py:186 | client.stream |
| 5 | Recipe scraper | Debug Scraper | scraped data | trasferisce | mealie/routes/recipe/recipe_crud_routes.py:206 | scraped_data.schema.data |

### Recipe creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Household member, Create Recipe by name, Recipe editing API, Recipe, Timeline event, Event bus |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Create Recipe by name | the create button |

**Effects**

| node | what |
| --- | --- |
| Recipe | a new recipe |
| Timeline event | its first event |
| Event bus | the created event |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household member | Create Recipe by name | name | attiva | frontend/app/pages/g/[groupSlug]/r/create/new.vue:37 | createByName |
| 2 | Create Recipe by name | Recipe editing API | name | chiama | frontend/app/pages/g/[groupSlug]/r/create/new.vue:77 | recipes.createOne |
| 3 | Recipe editing API | Recipe | new recipe | scrive | mealie/services/recipe/recipe_service.py:225 | recipes.create |
| 4 | Recipe editing API | Timeline event | creation event | scrive | mealie/services/recipe/recipe_service.py:247 | recipe_timeline_events.create |
| 5 | Recipe editing API | Event bus | recipe created | chiama | mealie/routes/recipe/recipe_crud_routes.py:670 | publish_event |

### Recipe editing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Household member, Recipe page, Recipe editing API, Recipe, Event bus |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Recipe page | the save button |

**Effects**

| node | what |
| --- | --- |
| Recipe | the recipe is saved |
| Event bus | the updated event |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household member | Recipe page | changed recipe | attiva | frontend/app/components/Domain/Recipe/RecipePage/RecipePage.vue:31 | saveRecipe |
| 2 | Recipe page | Recipe editing API | whole recipe | chiama | frontend/app/components/Domain/Recipe/RecipePage/RecipePage.vue:475 | recipes.updateOne |
| 3 | Recipe editing API | Recipe | changed recipe | scrive | mealie/services/recipe/recipe_service.py:739 | group_recipes.update |
| 4 | Recipe editing API | Event bus | recipe updated | chiama | mealie/routes/recipe/recipe_crud_routes.py:715 | publish_event |

### Recipe deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Household member, Recipe page, Recipe editing API, Recipe, Event bus |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Recipe page | the delete action |

**Effects**

| node | what |
| --- | --- |
| Recipe | the recipe is gone |
| Event bus | the deleted event |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household member | Recipe page | confirmation | attiva | frontend/app/components/Domain/Recipe/RecipeContextMenu/RecipeContextMenuContent.vue:11 | deleteRecipe |
| 2 | Recipe page | Recipe editing API | recipe to delete | chiama | frontend/app/components/Domain/Recipe/RecipeContextMenu/RecipeContextMenuContent.vue:372 | recipes.deleteOne |
| 3 | Recipe editing API | Recipe | deleted recipe | scrive | mealie/services/recipe/recipe_service.py:783 | delete_many |
| 4 | Recipe editing API | Event bus | recipe deleted | chiama | mealie/routes/recipe/recipe_crud_routes.py:835 | publish_event |

### Recipe duplication

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Household member, Recipe page, Recipe editing API, Recipe, Recipe files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Recipe page | the duplicate action |

**Effects**

| node | what |
| --- | --- |
| Recipe | a second recipe |
| Recipe files | its files |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household member | Recipe page | new name | attiva | frontend/app/components/Domain/Recipe/RecipeContextMenu/RecipeContextMenuContent.vue:29 | duplicateRecipe |
| 2 | Recipe page | Recipe editing API | recipe and new name | chiama | frontend/app/components/Domain/Recipe/RecipeContextMenu/RecipeContextMenuContent.vue:404 | recipes.duplicateOne |
| 3 | Recipe editing API | Recipe | copy of the recipe | scrive | mealie/services/recipe/recipe_service.py:580 | recipes.create |
| 4 | Recipe editing API | Recipe files | copied images and assets | scrive | mealie/services/recipe/recipe_service.py:589 | copytree |

### Recipe reading

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Recipe page, Recipe editing API, Recipe |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Recipe page | a recipe is opened |

**Effects**

| node | what |
| --- | --- |
| Recipe page | the recipe is shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Recipe page | Recipe editing API | recipe asked for | chiama | frontend/app/composables/recipes/use-recipe.ts:12 | recipes.getOne |
| 2 | Recipe | Recipe editing API | recipe | legge | mealie/routes/recipe/recipe_crud_routes.py:653 | service.get_one |
| 3 | Recipe | Recipe page | recipe shown | trasferisce | frontend/app/pages/g/[groupSlug]/r/[slug]/index.vue:29 | recipe.value = value |

### Public recipe reading

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Recipe page, Public explore API, Recipe |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Recipe page | a public recipe is opened |

**Effects**

| node | what |
| --- | --- |
| Recipe page | the recipe is shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Recipe page | opened recipe | attiva | frontend/app/pages/g/[groupSlug]/r/[slug]/index.vue:55 | loadPublicRecipe |
| 2 | Recipe page | Public explore API | recipe asked for | chiama | frontend/app/pages/g/[groupSlug]/r/[slug]/index.vue:40 | explore.recipes.getOne |
| 3 | Recipe | Public explore API | recipe, when it is public | legge | mealie/routes/explore/controller_public_recipes.py:111 | cross_household_recipes.get_one |
| 4 | Recipe | Recipe page | recipe shown | trasferisce | frontend/app/pages/g/[groupSlug]/r/[slug]/index.vue:48 | recipe.value = data.value |

### Recipe search

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Household member, Recipes, Recipe editing API, Recipe |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Recipes | the search field and filters |

**Effects**

| node | what |
| --- | --- |
| Recipes | the matching recipes |
| Recipe | recipes read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household member | Recipes | words and filters | attiva | frontend/app/components/Domain/Recipe/RecipeExplorerPage/RecipeExplorerPageParts/RecipeExplorerPageSearch.vue:5 | search |
| 2 | Recipes | Recipe editing API | query | chiama | frontend/app/composables/recipes/use-recipes.ts:63 | recipes.getAll |
| 3 | Recipe | Recipe editing API | matching recipes | legge | mealie/routes/recipe/recipe_crud_routes.py:604 | page_all |
| 4 | Recipe editing API | Recipes | page of recipes | trasferisce | mealie/routes/recipe/recipe_crud_routes.py:629 | JSONBytes |

### Public recipe browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Recipes, Public explore API, Recipe |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Recipes | the search field and filters |

**Effects**

| node | what |
| --- | --- |
| Recipes | the public recipes |
| Recipe | recipes read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Recipes | words and filters | attiva | frontend/app/components/Domain/Recipe/RecipeExplorerPage/RecipeExplorerPageParts/RecipeExplorerPageSearch.vue:5 | search |
| 2 | Recipes | Public explore API | query | chiama | frontend/app/composables/recipes/use-recipes.ts:63 | recipes.getAll |
| 3 | Recipe | Public explore API | public recipes | legge | mealie/routes/explore/controller_public_recipes.py:64 | page_all |
| 4 | Public explore API | Recipes | page of recipes | trasferisce | mealie/routes/explore/controller_public_recipes.py:90 | JSONBytes |

### Recipe suggestions

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Recipe Finder, Recipe editing API, Recipe |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Recipe Finder | a food or tool is chosen |

**Effects**

| node | what |
| --- | --- |
| Recipe Finder | the suggested recipes |
| Recipe | recipes read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Recipe Finder | Recipe editing API | foods and tools at hand | chiama | frontend/app/pages/g/[groupSlug]/recipes/finder/index.vue:638 | getSuggestions |
| 2 | Recipe | Recipe editing API | recipes with few missing foods | legge | mealie/routes/recipe/recipe_crud_routes.py:642 | find_suggested_recipes |
| 3 | Recipe editing API | Recipe Finder | suggestions | trasferisce | mealie/routes/recipe/recipe_crud_routes.py:647 | JSONBytes |

### Recipe rating

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Household member, Recipe page, Users API, Recipe rating |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Recipe page | the stars |

**Effects**

| node | what |
| --- | --- |
| Recipe rating | the rating is saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household member | Recipe page | stars | attiva | frontend/app/components/Domain/Recipe/RecipeRating.vue:14 | updateRating |
| 2 | Recipe page | Users API | rating | chiama | frontend/app/composables/use-users/user-ratings.ts:37 | users.setRating |
| 3 | Users API | Recipe rating | rating | scrive | mealie/routes/users/ratings.py:60 | user_ratings.create |

### Favorite marking

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Household member, Recipe page, Users API, Recipe rating |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Recipe page | the favourite badge |

**Effects**

| node | what |
| --- | --- |
| Recipe rating | the mark is saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household member | Recipe page | favourite | attiva | frontend/app/components/Domain/Recipe/RecipeFavoriteBadge.vue:17 | toggleFavorite |
| 2 | Recipe page | Users API | favourite | chiama | frontend/app/components/Domain/Recipe/RecipeFavoriteBadge.vue:59 | addFavorite |
| 3 | Users API | Recipe rating | favourite mark | scrive | mealie/routes/users/ratings.py:79 | set_rating |

### Recipe comment

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Household member, Recipe page, Recipe comments API, Comment |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Recipe page | the comment button |

**Effects**

| node | what |
| --- | --- |
| Comment | a new comment |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household member | Recipe page | comment | attiva | frontend/app/components/Domain/Recipe/RecipePage/RecipePageParts/RecipePageComments.vue:39 | submitComment |
| 2 | Recipe page | Recipe comments API | comment | chiama | frontend/app/components/Domain/Recipe/RecipePage/RecipePageParts/RecipePageComments.vue:102 | comments.createOne |
| 3 | Recipe comments API | Comment | comment | scrive | mealie/routes/comments/__init__.py:60 | mixins.create_one |

### Record of a cooked recipe

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Household member, Recipe page, Recipe timeline API, Timeline event, Recipe files, Recipe editing API, Last made date |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Recipe page | the dialog "I made this" |

**Effects**

| node | what |
| --- | --- |
| Timeline event | a new event |
| Recipe files | its picture |
| Last made date | the new date |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household member | Recipe page | date, note and picture | attiva | frontend/app/components/Domain/Recipe/RecipeLastMade.vue:13 | createTimelineEvent |
| 2 | Recipe page | Recipe timeline API | event and picture | chiama | frontend/app/components/Domain/Recipe/RecipeLastMade.vue:266 | createTimelineEvent |
| 3 | Recipe timeline API | Timeline event | event | scrive | mealie/routes/recipe/timeline_events.py:97 | mixins.create_one |
| 4 | Recipe timeline API | Recipe files | picture of the event | scrive | mealie/routes/recipe/timeline_events.py:181 | write_image |
| 5 | Recipe page | Recipe editing API | date | chiama | frontend/app/components/Domain/Recipe/RecipeLastMade.vue:283 | updateLastMade |
| 6 | Recipe editing API | Last made date | date | scrive | mealie/services/recipe/recipe_service.py:777 | set_household_recipe |

### Timeline browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Timeline, Recipe timeline API, Timeline event |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Timeline | the page is opened or scrolled |

**Effects**

| node | what |
| --- | --- |
| Timeline | the events |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Timeline | Recipe timeline API | query | chiama | frontend/app/components/Domain/Recipe/RecipeTimeline.vue:262 | getAllTimelineEvents |
| 2 | Timeline event | Recipe timeline API | events | legge | mealie/routes/recipe/timeline_events.py:77 | page_all |
| 3 | Timeline event | Timeline | events shown | trasferisce | frontend/app/components/Domain/Recipe/RecipeTimeline.vue:262 | getAllTimelineEvents |

### Recipe image upload

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Recipe page, Recipe editing API, Recipe files, Recipe |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Recipe page | the image upload |

**Effects**

| node | what |
| --- | --- |
| Recipe files | the stored image |
| Recipe | the image key |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Recipe page | Recipe editing API | image | chiama | frontend/app/components/Domain/Recipe/RecipePage/RecipePageParts/RecipePageEditorToolbar.vue:75 | updateImage |
| 2 | Recipe editing API | Recipe files | image in three sizes | scrive | mealie/services/recipe/recipe_service.py:749 | write_image |
| 3 | Recipe editing API | Recipe | version of the image | scrive | mealie/services/recipe/recipe_service.py:751 | update_image |

### Recipe image from an address

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Recipe page, Recipe editing API, Recipe websites, Recipe files, Recipe |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Recipe page | the address of the image |

**Effects**

| node | what |
| --- | --- |
| Recipe files | the stored image |
| Recipe | the image key |
| Recipe websites | an image read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Recipe page | Recipe editing API | address of an image | chiama | frontend/app/components/Domain/Recipe/RecipeImageUploadBtn.vue:126 | updateImagebyURL |
| 2 | Recipe editing API | Recipe websites | request of the image | chiama | mealie/services/recipe/recipe_data_service.py:133 | resilient_fetch |
| 3 | Recipe editing API | Recipe files | image | scrive | mealie/services/recipe/recipe_data_service.py:196 | write_image |
| 4 | Recipe editing API | Recipe | version of the image | scrive | mealie/routes/recipe/recipe_crud_routes.py:876 | update_one |

### Recipe asset upload

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Recipe page, Recipe editing API, Recipe files, Recipe |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Recipe page | the asset upload |

**Effects**

| node | what |
| --- | --- |
| Recipe files | the stored file |
| Recipe | the recipe lists it |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Recipe page | Recipe editing API | file | chiama | frontend/app/components/Domain/Recipe/RecipeAssets.vue:307 | createAsset |
| 2 | Recipe editing API | Recipe files | file | scrive | mealie/routes/recipe/recipe_crud_routes.py:955 | dest.open |
| 3 | Recipe editing API | Recipe | asset of the recipe | scrive | mealie/routes/recipe/recipe_crud_routes.py:962 | update_one |

### Recipe sharing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Household member, Recipe page, Recipe sharing API, Share link |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Recipe page | the share dialog |

**Effects**

| node | what |
| --- | --- |
| Share link | a link to the recipe |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household member | Recipe page | expiry date | attiva | frontend/app/components/Domain/Recipe/RecipeDialogShare.vue:68 | createNewToken |
| 2 | Recipe page | Recipe sharing API | recipe and expiry | chiama | frontend/app/components/Domain/Recipe/RecipeDialogShare.vue:184 | share.createOne |
| 3 | Recipe sharing API | Share link | token | scrive | mealie/routes/shared/__init__.py:42 | mixins.create_one |

### Shared recipe reading

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Shared recipe, Recipe sharing API, Share link, Recipe |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Shared recipe | the link is opened |

**Effects**

| node | what |
| --- | --- |
| Shared recipe | the recipe is shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Shared recipe | opened link | attiva | frontend/app/pages/g/[groupSlug]/shared/r/[id].vue:17 | layout |
| 2 | Shared recipe | Recipe sharing API | token | chiama | frontend/app/pages/g/[groupSlug]/shared/r/[id].vue:34 | getShared |
| 3 | Share link | Recipe sharing API | token and expiry | legge | mealie/routes/recipe/shared_routes.py:26 | recipe_share_tokens.get_one |
| 4 | Recipe | Share link | recipe of the token | legge | mealie/routes/recipe/shared_routes.py:39 | token_summary.recipe |
| 5 | Recipe | Shared recipe | recipe shown | trasferisce | frontend/app/pages/g/[groupSlug]/shared/r/[id].vue:34 | getShared |

### Ingredient parsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Household member, Recipe page, Ingredient parser API, Food, Unit, Openai |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Recipe page | the parse dialog |

**Effects**

| node | what |
| --- | --- |
| Recipe page | the parsed ingredients to review |
| Food | foods read |
| Unit | units read |
| Openai | a completion |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household member | Recipe page | ingredient texts | attiva | frontend/app/components/Domain/Recipe/RecipePage/RecipePageParts/RecipeParseDialog/ParseDialogChangeParser.vue:6 | parse |
| 2 | Recipe page | Ingredient parser API | ingredient texts and parser | chiama | frontend/app/composables/recipes/use-parse-ingredients-dialog.ts:232 | parseIngredients |
| 3 | Food | Ingredient parser API | foods to match | legge | mealie/services/parser_services/_base.py:42 | ingredient_foods |
| 4 | Unit | Ingredient parser API | units to match | legge | mealie/services/parser_services/_base.py:52 | ingredient_units |
| 5 | Ingredient parser API | Openai | texts, with the AI parser | chiama | mealie/services/parser_services/openai/parser.py:163 | get_response |
| 6 | Ingredient parser API | Recipe page | parsed ingredients | trasferisce | mealie/routes/parser/ingredient_parser.py:22 | parser.parse |

### Meal planning

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Household member, Meal Planner, Meal plans API, Meal plan entry, Event bus |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Meal Planner | the meal dialog |

**Effects**

| node | what |
| --- | --- |
| Meal plan entry | a planned meal |
| Event bus | the planned event |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household member | Meal Planner | meal | attiva | frontend/app/components/Domain/Household/GroupMealPlanEntryDialog.vue:12 | submit |
| 2 | Meal Planner | Meal plans API | meal | chiama | frontend/app/composables/use-group-mealplan.ts:178 | mealplans.createOne |
| 3 | Meal plans API | Meal plan entry | meal | scrive | mealie/routes/households/controller_mealplan.py:137 | mixins.create_one |
| 4 | Meal plans API | Event bus | meal planned | chiama | mealie/routes/households/controller_mealplan.py:139 | publish_event |

### Random meal

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Household member, Meal Planner, Meal plans API, Meal plan rule, Recipe, Meal plan entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Meal Planner | the random button |

**Effects**

| node | what |
| --- | --- |
| Meal plan entry | a planned meal |
| Meal plan rule | rules read |
| Recipe | a recipe chosen |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household member | Meal Planner | day and meal type | attiva | frontend/app/pages/household/mealplan/planner/edit.vue:108 | randomizeMeal |
| 2 | Meal Planner | Meal plans API | day and meal type | chiama | frontend/app/pages/household/mealplan/planner/edit.vue:207 | mealplans.setRandom |
| 3 | Meal plan rule | Meal plans API | rules of the day | legge | mealie/routes/households/controller_mealplan.py:92 | get_rules |
| 4 | Recipe | Meal plans API | a random recipe that fits | legge | mealie/routes/households/controller_mealplan.py:98 | page_all |
| 5 | Meal plans API | Meal plan entry | meal | scrive | mealie/routes/households/controller_mealplan.py:177 | mixins.create_one |

### Meal plan rule definition

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Household member, Meal Plan Settings, Meal plans API, Meal plan rule |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Meal Plan Settings | the create button |

**Effects**

| node | what |
| --- | --- |
| Meal plan rule | a new rule |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household member | Meal Plan Settings | rule | attiva | frontend/app/pages/household/mealplan/settings.vue:38 | createRule |
| 2 | Meal Plan Settings | Meal plans API | rule | chiama | frontend/app/pages/household/mealplan/settings.vue:155 | mealplanRules.createOne |
| 3 | Meal plans API | Meal plan rule | rule | scrive | mealie/routes/households/controller_mealplan_rules.py:40 | mixins.create_one |

### Calendar feed activation

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Household manager, Meal Planner, Meal plan calendar API, Household record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Meal Planner | the calendar dialog |

**Effects**

| node | what |
| --- | --- |
| Household record | a token that opens the feed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household manager | Meal Planner | request of an address | attiva | frontend/app/components/Domain/Household/GroupMealPlanCalendarDialog.vue:138 | createToken |
| 2 | Meal Planner | Meal plan calendar API | request of a token | chiama | frontend/app/components/Domain/Household/GroupMealPlanCalendarDialog.vue:229 | createICalToken |
| 3 | Meal plan calendar API | Household record | calendar token | scrive | mealie/routes/households/controller_mealplan_ical.py:32 | household_preferences.update |

### Calendar feed reading

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Calendar client, Meal plan calendar API, Household record, Meal plan entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Meal plan calendar API | GET /api/households/mealplans/ical/{token} |

**Effects**

| node | what |
| --- | --- |
| Calendar client | the meals of the household |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Calendar client | Meal plan calendar API | token | chiama | mealie/routes/households/controller_mealplan_ical.py:51 | /{token} |
| 2 | Household record | Meal plan calendar API | household of the token | legge | mealie/services/household_services/mealplan_ical_service.py:130 | household_preferences.get_one |
| 3 | Meal plan entry | Household record | meals of the household | legge | mealie/services/household_services/mealplan_ical_service.py:153 | meals.page_all |
| 4 | Meal plan entry | Calendar client | calendar | trasferisce | mealie/routes/households/controller_mealplan_ical.py:68 | Response( |

### Shopping list creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Household member, Shopping Lists, Shopping lists API, Shopping list record, Event bus |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Shopping Lists | the create dialog |

**Effects**

| node | what |
| --- | --- |
| Shopping list record | a new list |
| Event bus | the created event |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household member | Shopping Lists | name | attiva | frontend/app/pages/shopping-lists/index.vue:13 | createOne |
| 2 | Shopping Lists | Shopping lists API | name | chiama | frontend/app/pages/shopping-lists/index.vue:218 | lists.createOne |
| 3 | Shopping lists API | Shopping list record | new list | scrive | mealie/services/household_services/shopping_lists.py:668 | shopping_lists.create |
| 4 | Shopping lists API | Event bus | list created | chiama | mealie/routes/households/controller_shopping_lists.py:190 | publish_event |

### Shopping list items sync

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Household member, Shopping List, Offline shopping queue, Shopping lists API, Shopping list item, Event bus |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Shopping List | an item is added, changed, checked or deleted |

**Effects**

| node | what |
| --- | --- |
| Shopping list item | the items are saved |
| Event bus | the updated event |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household member | Shopping List | new, changed or deleted item | attiva | frontend/app/pages/shopping-lists/[id].vue:192 | createListItem |
| 2 | Shopping List | Offline shopping queue | item change | scrive | frontend/app/composables/shopping-list-page/sub-composables/use-shopping-list-item-actions.ts:134 | queue.create.push |
| 3 | Offline shopping queue | Shopping lists API | pending changes | chiama | frontend/app/composables/shopping-list-page/sub-composables/use-shopping-list-item-actions.ts:282 | items.createMany |
| 4 | Shopping lists API | Shopping list item | items | scrive | mealie/services/household_services/shopping_lists.py:313 | list_items.create_many |
| 5 | Shopping lists API | Event bus | list updated | chiama | mealie/routes/households/controller_shopping_lists.py:124 | publish_list_item_events |

### Recipe ingredients to a shopping list

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Household member, Recipe page, Shopping lists API, Recipe, Shopping list item, Shopping list record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Recipe page | the add to shopping list dialog |

**Effects**

| node | what |
| --- | --- |
| Shopping list item | the ingredients are on the list |
| Shopping list record | the list names the recipe |
| Recipe | recipe read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household member | Recipe page | chosen ingredients | attiva | frontend/app/components/Domain/Recipe/RecipeDialogAddToShoppingList.vue:105 | addRecipesToList |
| 2 | Recipe page | Shopping lists API | recipes and ingredients | chiama | frontend/app/components/Domain/Recipe/RecipeDialogAddToShoppingList.vue:528 | lists.addRecipes |
| 3 | Recipe | Shopping lists API | recipe of the group | legge | mealie/services/household_services/shopping_lists.py:551 | group_recipes_repo.get_one |
| 4 | Shopping lists API | Shopping list item | merged items | scrive | mealie/services/household_services/shopping_lists.py:561 | bulk_create_items |
| 5 | Shopping lists API | Shopping list record | reference to the recipe | scrive | mealie/services/household_services/shopping_lists.py:574 | shopping_lists.update |

### Cookbook definition

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Household member, Cookbooks, Cookbooks API, Cookbook, Event bus |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Cookbooks | the create button |

**Effects**

| node | what |
| --- | --- |
| Cookbook | a new cookbook |
| Event bus | the created event |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household member | Cookbooks | name and filter | attiva | frontend/app/pages/g/[groupSlug]/cookbooks/index.vue:70 | createCookbook |
| 2 | Cookbooks | Cookbooks API | cookbook | chiama | frontend/app/composables/store/use-cookbook-store.ts:22 | api.cookbooks |
| 3 | Cookbooks API | Cookbook | cookbook | scrive | mealie/routes/households/controller_cookbooks.py:69 | mixins.create_one |
| 4 | Cookbooks API | Event bus | cookbook created | chiama | mealie/routes/households/controller_cookbooks.py:72 | publish_event |

### Cookbook PDF

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Household member, Cookbooks, Cookbooks API, Cookbook, Recipe |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Cookbooks | the download action |

**Effects**

| node | what |
| --- | --- |
| Cookbooks | the file is saved by the browser |
| Cookbook | cookbook read |
| Recipe | recipes read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household member | Cookbooks | download | attiva | frontend/app/components/Domain/Cookbook/CookbookPage.vue:46 | downloadPdf |
| 2 | Cookbooks | Cookbooks API | cookbook asked for | chiama | frontend/app/components/Domain/Cookbook/CookbookPage.vue:130 | getPdfUrl |
| 3 | Cookbook | Cookbooks API | cookbook | legge | mealie/routes/households/controller_cookbooks.py:130 | group_cookbooks.get_one |
| 4 | Recipe | Cookbooks API | recipes of the cookbook | legge | mealie/routes/households/controller_cookbooks.py:117 | render_cookbook_pdf |
| 5 | Cookbooks API | Cookbooks | PDF file | trasferisce | mealie/routes/households/controller_cookbooks.py:117 | pdf_file_response |

### Recipe PDF

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Household member, Recipe page, Recipe exports API, Recipe |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Recipe page | the download action |

**Effects**

| node | what |
| --- | --- |
| Recipe page | the file is saved by the browser |
| Recipe | recipe read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household member | Recipe page | download | attiva | frontend/app/components/Domain/Recipe/RecipeContextMenu/RecipeContextMenuContent.vue:50 | contextMenuEventHandler |
| 2 | Recipe page | Recipe exports API | recipe asked for | chiama | frontend/app/components/Domain/Recipe/RecipeContextMenu/RecipeContextMenuContent.vue:396 | getPdfUrl |
| 3 | Recipe | Recipe exports API | recipe | legge | mealie/routes/recipe/exports.py:43 | mixins.get_one |
| 4 | Recipe exports API | Recipe page | PDF file | trasferisce | mealie/routes/recipe/exports.py:45 | pdf_file_response |

### Recipe template export

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Recipe exports API, Export templates, Recipe |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Recipe exports API | GET /api/recipes/{slug}/exports |

**Effects**

| node | what |
| --- | --- |
| Export templates | a rendered file |
| Recipe | recipe read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Export templates | Recipe exports API | template by name | legge | mealie/routes/recipe/exports.py:38 | render_template |
| 2 | Recipe | Recipe exports API | recipe | legge | mealie/routes/recipe/exports.py:37 | mixins.get_one |

### Organizer editing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Household manager, Organizer data, Organizers API, Category, Tag, Tool |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Organizer data | the actions of the tables |

**Effects**

| node | what |
| --- | --- |
| Category | categories changed |
| Tag | tags changed |
| Tool | tools changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household manager | Organizer data | merge or deletion of unused ones | attiva | frontend/app/pages/group/data/categories.vue:10 | mergeCategories |
| 2 | Organizer data | Organizers API | two organizers to merge | chiama | frontend/app/pages/group/data/categories.vue:216 | categories.merge |
| 3 | Organizers API | Category | merged category | scrive | mealie/routes/organizers/controller_categories.py:86 | categories.merge |
| 4 | Organizers API | Tag | merged tag | scrive | mealie/routes/organizers/controller_tags.py:57 | repo.merge |
| 5 | Organizers API | Tool | merged tool | scrive | mealie/routes/organizers/controller_tools.py:60 | repo.merge |

### Foods editing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Household manager, Foods, Foods and units API, Food |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Foods | the actions of the table |

**Effects**

| node | what |
| --- | --- |
| Food | foods changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household manager | Foods | merge | attiva | frontend/app/pages/group/data/foods.vue:10 | mergeFoods |
| 2 | Foods | Foods and units API | two foods | chiama | frontend/app/pages/group/data/foods.vue:603 | foods.merge |
| 3 | Foods and units API | Food | merged food | scrive | mealie/routes/unit_and_foods/foods.py:63 | repo.merge |

### Units editing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Units, Foods and units API, Unit |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Units | the actions of the table |

**Effects**

| node | what |
| --- | --- |
| Unit | units changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Units | Foods and units API | two units | chiama | frontend/app/pages/group/data/units.vue:421 | units.merge |
| 2 | Foods and units API | Unit | merged unit | scrive | mealie/routes/unit_and_foods/units.py:58 | repo.merge |

### Food seeding

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Household manager, Foods, Seeders API, Food, Label |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Foods | the seed dialog |

**Effects**

| node | what |
| --- | --- |
| Food | foods in a language |
| Label | their labels |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household manager | Foods | language | attiva | frontend/app/pages/group/data/foods.vue:71 | seedDatabase |
| 2 | Foods | Seeders API | language | chiama | frontend/app/pages/group/data/foods.vue:658 | seeders.foods |
| 3 | Seeders API | Food | seeded foods | scrive | mealie/repos/seed/seeders.py:143 | create_many |
| 4 | Seeders API | Label | labels of the foods | scrive | mealie/repos/seed/seeders.py:96 | label_service.create_one |

### Label editing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Labels, Labels API, Label, Shopping list record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Labels | the actions of the table |

**Effects**

| node | what |
| --- | --- |
| Label | labels changed |
| Shopping list record | label settings of the lists |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Labels | Labels API | label | chiama | frontend/app/composables/store/use-label-store.ts:27 | multiPurposeLabels |
| 2 | Labels API | Label | new label | scrive | mealie/services/group_services/labels_service.py:38 | labels.create |
| 3 | Labels API | Shopping list record | order of the label in every list | scrive | mealie/services/group_services/labels_service.py:21 | shopping_list_multi_purpose_labels |

### Bulk change of recipes

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Household manager, Recipe Data, Recipe bulk actions API, Recipe |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Recipe Data | a bulk action |

**Effects**

| node | what |
| --- | --- |
| Recipe | the recipes are changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household manager | Recipe Data | chosen recipes and action | attiva | frontend/app/pages/group/data/recipes.vue:28 | dialog.callback |
| 2 | Recipe Data | Recipe bulk actions API | recipes and tags | chiama | frontend/app/pages/group/data/recipes.vue:399 | bulkTag |
| 3 | Recipe bulk actions API | Recipe | tags, categories or settings | scrive | mealie/services/recipe/recipe_bulk_service.py:98 | recipes.update |

### Recipe data export

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Recipe Data, Recipe bulk actions API, Recipe, Group export files, Data export |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Recipe Data | the export action |

**Effects**

| node | what |
| --- | --- |
| Group export files | an archive for a day |
| Data export | the export is listed |
| Recipe | recipes read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Recipe Data | Recipe bulk actions API | recipes to export | chiama | frontend/app/pages/group/data/recipes.vue:380 | bulkExport |
| 2 | Recipe | Recipe bulk actions API | recipes | legge | mealie/services/exporter/exporter.py:31 | exporter.export |
| 3 | Recipe bulk actions API | Group export files | zip file | scrive | mealie/services/exporter/exporter.py:37 | shutil.copy |
| 4 | Recipe bulk actions API | Data export | file and expiry | scrive | mealie/services/exporter/exporter.py:49 | group_exports.create |

### Export download

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Recipe Data, Recipe bulk actions API, Data export, Media API, Group export files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Recipe Data | the download button |

**Effects**

| node | what |
| --- | --- |
| Group export files | the file is downloaded |
| Data export | export read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Recipe Data | Recipe bulk actions API | export asked for | chiama | frontend/app/components/Domain/Group/GroupExportData.vue:17 | /api/recipes/bulk-actions/export/ |
| 2 | Data export | Recipe bulk actions API | path of the file | legge | mealie/routes/recipe/bulk_actions.py:88 | get_export |
| 3 | Recipe Data | Media API | short-lived file token | chiama | frontend/app/lib/api/user/utils.ts:16 | /utils/download?token= |
| 4 | Group export files | Media API | zip file | legge | mealie/routes/utility_routes.py:31 | FileResponse |

### Migration from another recipe manager

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Household member, Migrations, Migrations API, Report, Recipe, Recipe files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Migrations | the submit button |

**Effects**

| node | what |
| --- | --- |
| Recipe | migrated recipes |
| Recipe files | their images |
| Report | the report |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household member | Migrations | archive and its source | attiva | frontend/app/pages/group/migrations.vue:81 | startMigration |
| 2 | Migrations | Migrations API | archive | chiama | frontend/app/pages/group/migrations.vue:468 | groupMigration.startMigration |
| 3 | Migrations API | Recipe | migrated recipes | scrive | mealie/services/migrations/_migration_base.py:229 | recipe_service.create_one |
| 4 | Migrations API | Recipe files | images of the archive | scrive | mealie/services/migrations/utils/migration_helpers.py:182 | write_image |
| 5 | Migrations API | Report | outcome of each recipe | scrive | mealie/services/migrations/_migration_base.py:119 | group_reports.create |

### Report reading

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Report page, Reports API, Report |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Report page | a report is opened |

**Effects**

| node | what |
| --- | --- |
| Report page | the entries of the report |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Report page | Reports API | report asked for | chiama | frontend/app/pages/group/reports/[id].vue:73 | groupReports.getOne |
| 2 | Report | Reports API | report | legge | mealie/routes/groups/controller_group_reports.py:41 | mixins.get_one |
| 3 | Report | Report page | entries shown | trasferisce | frontend/app/pages/group/reports/[id].vue:73 | groupReports.getOne |

### Enrichment of imported recipes

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Recipe scraper, AI provider, AI import workflow, Openai |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Recipe scraper | a page was scraped without AI |

**Effects**

| node | what |
| --- | --- |
| Openai | completions that refine the recipe |
| AI provider | settings read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | AI provider | Recipe scraper | whether the group wants it | legge | mealie/services/scraper/recipe_scraper.py:173 | group_ai_provider_settings |
| 2 | Recipe scraper | AI import workflow | recipe scraped without AI | chiama | mealie/services/scraper/recipe_scraper.py:204 | ENRICHMENT_WORKFLOW_STEPS |
| 3 | AI import workflow | Openai | recipe to translate, enrich and organize | chiama | mealie/services/openai/openai.py:500 | chat.completions |

### Recipe action trigger

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Household member, Recipe page, Recipe actions API, Recipe action, Recipe, Recipe action targets |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Recipe page | a recipe action |

**Effects**

| node | what |
| --- | --- |
| Recipe action targets | the recipe is posted |
| Recipe action | action read |
| Recipe | recipe read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household member | Recipe page | chosen action | attiva | frontend/app/components/Domain/Recipe/RecipeContextMenu/RecipeContextMenuContent.vue:63 | executeRecipeAction |
| 2 | Recipe page | Recipe actions API | action, recipe and scale | chiama | frontend/app/composables/use-group-recipe-actions.ts:138 | triggerAction |
| 3 | Recipe action | Recipe actions API | address of the action | legge | mealie/routes/households/controller_group_recipe_actions.py:76 | group_recipe_actions.get_one |
| 4 | Recipe | Recipe actions API | recipe | legge | mealie/routes/households/controller_group_recipe_actions.py:90 | recipe_service.get_one |
| 5 | Recipe actions API | Recipe action targets | recipe, in the background | chiama | mealie/routes/households/controller_group_recipe_actions.py:116 | bg_tasks.add_task |

### Recipe action definition

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Recipe Actions, Recipe actions API, Recipe action |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Recipe Actions | the actions of the table |

**Effects**

| node | what |
| --- | --- |
| Recipe action | actions changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Recipe Actions | Recipe actions API | action | chiama | frontend/app/pages/group/data/recipe-actions.vue:101 | actionStore.actions.createOne |
| 2 | Recipe actions API | Recipe action | action | scrive | mealie/routes/households/controller_group_recipe_actions.py:55 | mixins.create_one |

### Notifier configuration

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Household manager, Notifiers, Notifiers API, Notifier |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Notifiers | the create dialog |

**Effects**

| node | what |
| --- | --- |
| Notifier | a new notifier |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household manager | Notifiers | address and events | attiva | frontend/app/pages/household/notifiers.vue:21 | createNewNotifier |
| 2 | Notifiers | Notifiers API | notifier | chiama | frontend/app/pages/household/notifiers.vue:236 | groupEventNotifier.createOne |
| 3 | Notifiers API | Notifier | notifier | scrive | mealie/routes/households/controller_group_notifications.py:86 | mixins.create_one |

### Notifier test

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Notifiers, Notifiers API, Notifier, Event bus, Notification services |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Notifiers | the test button |

**Effects**

| node | what |
| --- | --- |
| Notification services | a test message |
| Notifier | notifier read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Notifiers | Notifiers API | notifier to test | chiama | frontend/app/pages/household/notifiers.vue:257 | groupEventNotifier.test |
| 2 | Notifier | Notifiers API | address | legge | mealie/routes/households/controller_group_notifications.py:114 | repo.get_one |
| 3 | Notifiers API | Event bus | test event | chiama | mealie/routes/households/controller_group_notifications.py:131 | publish_to_subscribers |
| 4 | Event bus | Notification services | test message | chiama | mealie/services/event_bus_service/publisher.py:48 | apprise.notify |

### Event notification

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Event bus, Notifier, Notification services |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Event bus | an event dispatched by a route or a job |

**Effects**

| node | what |
| --- | --- |
| Notification services | the notification |
| Notifier | notifiers read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Notifier | Event bus | enabled notifiers that want the event | legge | mealie/services/event_bus_service/event_bus_listeners.py:82 | group_event_notifier.multi_query |
| 2 | Event bus | Notification services | title and body of the event | chiama | mealie/services/event_bus_service/publisher.py:48 | apprise.notify |

### Webhook configuration

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Household manager, Webhooks, Webhooks API, Webhook |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Webhooks | the create button |

**Effects**

| node | what |
| --- | --- |
| Webhook | a new webhook |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household manager | Webhooks | address and time | attiva | frontend/app/pages/household/webhooks.vue:22 | actions.createOne |
| 2 | Webhooks | Webhooks API | webhook | chiama | frontend/app/composables/use-group-webhooks.ts:47 | groupWebhooks.createOne |
| 3 | Webhooks API | Webhook | webhook | scrive | mealie/routes/households/controller_webhooks.py:42 | mixins.create_one |

### Webhook delivery

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Webhook posting, Event bus, Webhook, Meal plan entry, Webhook receivers |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Webhook posting | every five minutes |

**Effects**

| node | what |
| --- | --- |
| Webhook receivers | the meal plan is posted |
| Webhook | webhooks read |
| Meal plan entry | meals read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Webhook posting | Event bus | webhook event per household | chiama | mealie/services/scheduler/tasks/post_webhooks.py:73 | event_bus.dispatch |
| 2 | Webhook | Event bus | webhooks of the time window | legge | mealie/services/event_bus_service/event_bus_listeners.py:193 | select(GroupWebhooksModel) |
| 3 | Meal plan entry | Event bus | meals of the day | legge | mealie/services/event_bus_service/event_bus_listeners.py:159 | get_meals_by_date_range |
| 4 | Event bus | Webhook receivers | meals | chiama | mealie/services/event_bus_service/publisher.py:62 | safehttp.post |

### Webhook test

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Webhooks, Webhooks API, Webhook posting, Event bus, Webhook receivers |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Webhooks | the test button |

**Effects**

| node | what |
| --- | --- |
| Webhook receivers | a test message |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Webhooks | Webhooks API | webhook to test | chiama | frontend/app/composables/use-group-webhooks.ts:92 | groupWebhooks.testOne |
| 2 | Webhooks API | Webhook posting | test, in the background | chiama | mealie/routes/households/controller_webhooks.py:59 | post_test_webhook |
| 3 | Webhook posting | Event bus | test event | chiama | mealie/services/scheduler/tasks/post_webhooks.py:100 | publish_to_subscribers |
| 4 | Event bus | Webhook receivers | test message | chiama | mealie/services/event_bus_service/publisher.py:62 | safehttp.post |

### AI provider configuration

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Household manager, Group, AI providers API, AI provider, Openai |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Group | the provider dialog |

**Effects**

| node | what |
| --- | --- |
| AI provider | a saved provider |
| Openai | a test answer |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household manager | Group | provider | attiva | frontend/app/pages/group/index.vue:43 | handleCreateProvider |
| 2 | Group | AI providers API | provider, or a test of it | chiama | frontend/app/composables/use-ai-providers.ts:22 | aiProviders.createOne |
| 3 | AI providers API | AI provider | provider | scrive | mealie/routes/groups/controller_group_ai_providers.py:48 | mixins.create_one |
| 4 | AI providers API | Openai | test message and test image | chiama | mealie/routes/groups/controller_group_ai_providers.py:64 | test_connection |

### Group preferences

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Household manager, Group, Group settings API, Group record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Group | the preferences form |

**Effects**

| node | what |
| --- | --- |
| Group record | preferences saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household manager | Group | preferences | attiva | frontend/app/pages/group/index.vue:22 | handlePrefsSubmit |
| 2 | Group | Group settings API | preferences | chiama | frontend/app/composables/use-groups.ts:42 | groups.setPreferences |
| 3 | Group settings API | Group record | preferences | scrive | mealie/routes/groups/controller_group_self_service.py:60 | group_preferences.update |

### Household preferences

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Household manager, Household, Household settings API, Household record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Household | the preferences form |

**Effects**

| node | what |
| --- | --- |
| Household record | preferences saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Household manager | Household | preferences | attiva | frontend/app/pages/household/index.vue:20 | handleSubmit |
| 2 | Household | Household settings API | preferences | chiama | frontend/app/composables/use-households.ts:43 | households.setPreferences |
| 3 | Household settings API | Household record | preferences | scrive | mealie/routes/households/controller_household_self_service.py:57 | household_preferences.update |

### Member permissions

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Members, Household settings API, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Members | a permission switch |

**Effects**

| node | what |
| --- | --- |
| User | permissions changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Members | Household settings API | permissions of a member | chiama | frontend/app/pages/household/members.vue:210 | setMemberPermissions |
| 2 | Household settings API | User | permissions | scrive | mealie/routes/households/controller_household_self_service.py:80 | users.update |

### User administration

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Manage Users, Admin management API, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Manage Users | the user form |

**Effects**

| node | what |
| --- | --- |
| User | accounts changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Manage Users | account | attiva | frontend/app/pages/admin/manage/users/create.vue:19 | handleSubmit |
| 2 | Manage Users | Admin management API | account | chiama | frontend/app/pages/admin/manage/users/create.vue:143 | users.createOne |
| 3 | Admin management API | User | account | scrive | mealie/routes/admin/admin_management_users.py:52 | mixins.create_one |

### Account unlocking

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Manage Users, Admin management API, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Manage Users | the unlock action |

**Effects**

| node | what |
| --- | --- |
| User | accounts unlocked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Manage Users | unlock all | attiva | frontend/app/pages/admin/manage/users/index.vue:53 | unlockAllUsers |
| 2 | Manage Users | Admin management API | unlock all | chiama | frontend/app/pages/admin/manage/users/index.vue:180 | unlockAllUsers |
| 3 | Admin management API | User | cleared lockout | scrive | mealie/services/user_services/user_service.py:39 | users.update |

### Group administration

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Manage Groups, Admin management API, Group record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Manage Groups | the create dialog |

**Effects**

| node | what |
| --- | --- |
| Group record | groups changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Manage Groups | name | attiva | frontend/app/pages/admin/manage/groups/index.vue:9 | createGroup |
| 2 | Manage Groups | Admin management API | group | chiama | frontend/app/composables/use-groups.ts:109 | groups.createOne |
| 3 | Admin management API | Group record | group | scrive | mealie/routes/admin/admin_management_groups.py:51 | create_group |

### Household administration

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Manage Households, Admin management API, Household record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Manage Households | the create dialog |

**Effects**

| node | what |
| --- | --- |
| Household record | households changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Manage Households | name and group | attiva | frontend/app/pages/admin/manage/households/index.vue:32 | handleCreateSubmit |
| 2 | Manage Households | Admin management API | household | chiama | frontend/app/composables/use-households.ts:94 | households.createOne |
| 3 | Admin management API | Household record | household | scrive | mealie/routes/admin/admin_management_households.py:57 | create_household |

### Backup creation

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Backups, Backups API, Database, Recipe files, Backup files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Backups | the create button |

**Effects**

| node | what |
| --- | --- |
| Backup files | a new backup |
| Database | tables read |
| Recipe files | files read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Backups | create | attiva | frontend/app/pages/admin/backups.vue:87 | createBackup |
| 2 | Backups | Backups API | create | chiama | frontend/app/pages/admin/backups.vue:184 | backups.create |
| 3 | Database | Backups API | every table | legge | mealie/services/backups_v2/backup_v2.py:58 | db_exporter.dump |
| 4 | Recipe files | Backups API | data directory | legge | mealie/services/backups_v2/backup_v2.py:63 | DATA_DIR.glob |
| 5 | Backups API | Backup files | zip file | scrive | mealie/services/backups_v2/backup_v2.py:60 | ZipFile |

### Backup download

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Backups, Backups API, Media API, Backup files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Backups | the download button |

**Effects**

| node | what |
| --- | --- |
| Backup files | the file is downloaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Backups | Backups API | backup asked for | chiama | frontend/app/lib/api/user/utils.ts:8 | requests.get |
| 2 | Backups API | Media API | file token | trasferisce | mealie/routes/admin/admin_backups.py:66 | create_file_token |
| 3 | Backup files | Media API | zip file | legge | mealie/routes/utility_routes.py:31 | FileResponse |

### Backup upload

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Backups, Backups API, Backup files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Backups | the upload button |

**Effects**

| node | what |
| --- | --- |
| Backup files | an uploaded backup |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Backups | Backups API | zip file | chiama | frontend/app/pages/admin/backups.vue:93 | /api/admin/backups/upload |
| 2 | Backups API | Backup files | zip file | scrive | mealie/routes/admin/admin_backups.py:98 | dest.open |

### Backup restore

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Backups, Backups API, Backup files, Database, Recipe files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Backups | the restore dialog |

**Effects**

| node | what |
| --- | --- |
| Database | the data of the backup |
| Recipe files | the files of the backup |
| Backup files | backup read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Backups | confirmed backup | attiva | frontend/app/pages/admin/backups.vue:56 | restoreBackup |
| 2 | Backups | Backups API | file name | chiama | frontend/app/pages/admin/backups.vue:198 | backups.restore |
| 3 | Backup files | Backups API | tables and files | legge | mealie/services/backups_v2/backup_v2.py:114 | read_tables |
| 4 | Backups API | Database | tables dropped, then restored | scrive | mealie/services/backups_v2/backup_v2.py:126 | db_exporter.restore |
| 5 | Backups API | Recipe files | data directory | scrive | mealie/services/backups_v2/backup_v2.py:131 | _copy_data |

### Data directory cleaning

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Site Maintenance, Maintenance API, Recipe files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Site Maintenance | a cleaning button |

**Effects**

| node | what |
| --- | --- |
| Recipe files | useless files removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Site Maintenance | cleaning action | attiva | frontend/app/pages/admin/maintenance/index.vue:85 | action.handler |
| 2 | Site Maintenance | Maintenance API | cleaning action | chiama | frontend/app/pages/admin/maintenance/index.vue:203 | cleanImages |
| 3 | Maintenance API | Recipe files | images and folders removed | scrive | mealie/routes/admin/admin_maintenance.py:95 | clean_images |

### Version check

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Site Settings, Site settings API, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Site Settings | the page is opened |

**Effects**

| node | what |
| --- | --- |
| Site Settings | whether the server is up to date |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Site Settings | Site settings API | facts asked for | chiama | frontend/app/pages/admin/site-settings.vue:530 | about.about |
| 2 | Site settings API | GitHub | latest release | chiama | mealie/core/release_checker.py:23 | requests.get |
| 3 | GitHub | Site Settings | latest version | trasferisce | frontend/app/pages/admin/site-settings.vue:533 | versionLatest |

### Test e-mail

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Administrator, Site Settings, Site settings API, E-mail service, SMTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Site Settings | the test button |

**Effects**

| node | what |
| --- | --- |
| SMTP server | a test e-mail |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Site Settings | address | attiva | frontend/app/pages/admin/site-settings.vue:141 | testEmail |
| 2 | Site Settings | Site settings API | address | chiama | frontend/app/pages/admin/site-settings.vue:498 | email.test |
| 3 | Site settings API | E-mail service | address | chiama | mealie/routes/admin/admin_email.py:30 | send_test_email |
| 4 | E-mail service | SMTP server | test e-mail | chiama | mealie/services/email/email_senders.py:116 | send_message |

### AI provider test by the administrator

| field | value |
| --- | --- |
| area | amministrazione |
| types | tecnico |
| nodes | Administrator, Debug AI Providers, Site settings API, AI provider, Openai |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Debug AI Providers | the test form |

**Effects**

| node | what |
| --- | --- |
| Openai | an answer |
| AI provider | provider read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Debug AI Providers | provider and image | attiva | frontend/app/pages/admin/debug/ai-providers.vue:15 | testOpenAI |
| 2 | Debug AI Providers | Site settings API | provider and image | chiama | frontend/app/pages/admin/debug/ai-providers.vue:177 | debugOpenAI |
| 3 | AI provider | Site settings API | provider | legge | mealie/routes/admin/admin_debug.py:19 | group_ai_providers.get_one |
| 4 | Site settings API | Openai | test message | chiama | mealie/routes/admin/admin_debug.py:44 | openai_service.ping |

### Parser test

| field | value |
| --- | --- |
| area | amministrazione |
| types | tecnico |
| nodes | Administrator, Parser, Ingredient parser API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Parser | the parse button |

**Effects**

| node | what |
| --- | --- |
| Parser | the parsed ingredient |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Parser | ingredient text | attiva | frontend/app/pages/admin/debug/parser.vue:48 | processIngredient |
| 2 | Parser | Ingredient parser API | ingredient text | chiama | frontend/app/pages/admin/debug/parser.vue:194 | parseIngredient |
| 3 | Ingredient parser API | Parser | parsed ingredient | trasferisce | mealie/routes/parser/ingredient_parser.py:16 | parser.parse |

### Password change from the command line

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Operator, Command-line scripts, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Command-line scripts | change_password.py |

**Effects**

| node | what |
| --- | --- |
| User | the password is changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Command-line scripts | e-mail and new password | attiva | mealie/scripts/change_password.py:12 | input( |
| 2 | Command-line scripts | User | new password hash | scrive | mealie/scripts/change_password.py:41 | update_password |

### Administrator promotion from the command line

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Operator, Command-line scripts, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Command-line scripts | make_admin.py |

**Effects**

| node | what |
| --- | --- |
| User | the account is an administrator |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Command-line scripts | e-mail of the account | attiva | mealie/scripts/make_admin.py:9 | input( |
| 2 | Command-line scripts | User | admin flag | scrive | mealie/scripts/make_admin.py:22 | users.update |

### Account unlocking from the command line

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Operator, Command-line scripts, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Command-line scripts | reset_locked_users.py |

**Effects**

| node | what |
| --- | --- |
| User | accounts unlocked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Command-line scripts | confirmation | attiva | mealie/scripts/reset_locked_users.py:8 | input( |
| 2 | Command-line scripts | User | cleared lockout | scrive | mealie/scripts/reset_locked_users.py:27 | unlock_user |

### Image reprocessing

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Operator, Command-line scripts, Recipe, Recipe files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Command-line scripts | reprocess_images |

**Effects**

| node | what |
| --- | --- |
| Recipe files | smaller images |
| Recipe | ids read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Command-line scripts | confirmation | attiva | mealie/scripts/reprocess_images.py:176 | input( |
| 2 | Recipe | Command-line scripts | recipe ids | legge | mealie/scripts/reprocess_images.py:63 | SELECT id |
| 3 | Command-line scripts | Recipe files | images written again | scrive | mealie/scripts/reprocess_images.py:88 | minify |

### Server start

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Container image, API, Database, User, Scheduled tasks, Log file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Container image | the container starts |

**Effects**

| node | what |
| --- | --- |
| Database | schema up to date |
| User | the first account |
| Scheduled tasks | the jobs run |
| Log file | the start is logged |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Container image | API | start of the server | attiva | docker/entry.sh:95 | exec mealie |
| 2 | API | Database | migrations to the head revision | scrive | mealie/db/init_db.py:119 | command.upgrade |
| 3 | API | User | default administrator on an empty database | scrive | mealie/repos/seed/init_users.py:63 | users.create |
| 4 | API | Scheduled tasks | registered jobs | attiva | mealie/app.py:71 | start_scheduler |
| 5 | API | Log file | settings and features | scrive | mealie/app.py:73 | logger.info |

### Expired share links purging

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Expired share links purge, Share link |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Expired share links purge | daily at DAILY_SCHEDULE_TIME |

**Effects**

| node | what |
| --- | --- |
| Share link | expired links are gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Expired share links purge | Share link | expired links deleted | scrive | mealie/services/scheduler/tasks/purge_expired_share_tokens.py:13 | delete(RecipeShareTokenModel) |

### Invitations purging

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Invitations purge, Invitation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Invitations purge | daily at DAILY_SCHEDULE_TIME |

**Effects**

| node | what |
| --- | --- |
| Invitation | old invitations are gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Invitations purge | Invitation | old invitations deleted | scrive | mealie/services/scheduler/tasks/purge_registration.py:20 | delete(GroupInviteToken) |

### Password resets purging

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Password resets purge, Password reset |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Password resets purge | daily at DAILY_SCHEDULE_TIME |

**Effects**

| node | what |
| --- | --- |
| Password reset | expired tokens are gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Password resets purge | Password reset | expired tokens deleted | scrive | mealie/services/scheduler/tasks/purge_password_reset.py:19 | delete(PasswordResetModel) |

### Data exports purging

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Data exports purge, Data export, Group export files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Data exports purge | daily at DAILY_SCHEDULE_TIME |

**Effects**

| node | what |
| --- | --- |
| Data export | expired exports are gone |
| Group export files | their files are gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Data exports purge | Data export | expired exports deleted | scrive | mealie/services/scheduler/tasks/purge_group_exports.py:28 | session.delete |
| 2 | Data exports purge | Group export files | files deleted | scrive | mealie/services/scheduler/tasks/purge_group_exports.py:29 | unlink |

### Record of planned meals

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Meal plan timeline events, Meal plan entry, Timeline event, Last made date, Event bus |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Meal plan timeline events | daily at DAILY_SCHEDULE_TIME |

**Effects**

| node | what |
| --- | --- |
| Timeline event | events of the day |
| Last made date | dates updated |
| Event bus | updated events |
| Meal plan entry | meals read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Meal plan entry | Meal plan timeline events | meals of today | legge | mealie/services/scheduler/tasks/create_timeline_events.py:37 | meals.get_today |
| 2 | Meal plan timeline events | Timeline event | event per recipe | scrive | mealie/services/scheduler/tasks/create_timeline_events.py:93 | recipe_timeline_events.create |
| 3 | Meal plan timeline events | Last made date | date | scrive | mealie/services/scheduler/tasks/create_timeline_events.py:107 | set_household_recipe |
| 4 | Meal plan timeline events | Event bus | recipe updated | chiama | mealie/services/scheduler/tasks/create_timeline_events.py:94 | event_bus_service.dispatch |

### Checked items trimming

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Checked items cleanup, Shopping list item, Event bus |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Checked items cleanup | daily at DAILY_SCHEDULE_TIME |

**Effects**

| node | what |
| --- | --- |
| Shopping list item | old checked items are gone |
| Event bus | updated events |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Checked items cleanup | Shopping list item | old checked items deleted | scrive | mealie/services/scheduler/tasks/delete_old_checked_shopping_list_items.py:50 | bulk_delete_items |
| 2 | Checked items cleanup | Event bus | list updated | chiama | mealie/services/scheduler/tasks/delete_old_checked_shopping_list_items.py:25 | event_bus_service.dispatch |

### Lockout expiry

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Locked users reset, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Locked users reset | every hour |

**Effects**

| node | what |
| --- | --- |
| User | accounts unlocked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Locked users reset | User | cleared lockout | scrive | mealie/services/scheduler/tasks/reset_locked_users.py:15 | reset_locked_users |

### Recipe page with metadata

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Browser, Page server, Recipe, Web app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Page server | GET /g/{group_slug}/r/{recipe_slug} |

**Effects**

| node | what |
| --- | --- |
| Web app | the page opens |
| Recipe | recipe read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Page server | address of a recipe | chiama | mealie/routes/spa/__init__.py:281 | /g/{group_slug}/r/{recipe_slug} |
| 2 | Recipe | Page server | recipe | legge | mealie/routes/spa/__init__.py:251 | recipes.get_one |
| 3 | Page server | Web app | page with schema.org data and meta tags | trasferisce | mealie/routes/spa/__init__.py:256 | content_with_meta |

### Recipe image serving

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Web app, Media API, Recipe files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Web app | a recipe is shown |

**Effects**

| node | what |
| --- | --- |
| Web app | the image is shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Web app | Media API | recipe and size | chiama | frontend/app/composables/api/static-routes.ts:11 | /media/recipes/ |
| 2 | Recipe files | Media API | image | legge | mealie/routes/media/media_recipe.py:26 | recipe_image |
| 3 | Recipe files | Web app | image | trasferisce | mealie/routes/media/media_recipe.py:29 | FileResponse |

### Shared link from another app

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Browser, Page server, Import with URL |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Browser | an address is shared to the installed app |

**Effects**

| node | what |
| --- | --- |
| Import with URL | the import form is filled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Page server | Browser | manifest with the share target | legge | mealie/routes/spa/__init__.py:283 | manifest.webmanifest |
| 2 | Page server | Import with URL | shared address | attiva | mealie/routes/spa/manifest.py:31 | /r/create/url |

### Health check

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Container image, Application info API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Container image | the container's health check |

**Effects**

| node | what |
| --- | --- |
| Application info API | the container is healthy |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Container image | Application info API | probe | chiama | docker/healthcheck.sh:12 | /api/app/about |

### App start

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Browser, Web app, Application info API, Group record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Browser | the app opens |

**Effects**

| node | what |
| --- | --- |
| Web app | the app knows the server's options |
| Group record | group read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Web app | page load | attiva | frontend/app/plugins/app-info.client.ts:6 | axios.get |
| 2 | Web app | Application info API | facts and theme asked for | chiama | frontend/app/plugins/app-info.client.ts:6 | /api/app/about |
| 3 | Group record | Application info API | default group, when public | legge | mealie/routes/app/app_about.py:28 | groups.get_by_name |
| 4 | Application info API | Web app | sign-in options and branding | trasferisce | mealie/routes/app/app_about.py:38 | AppInfo( |

### Development proxying

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Web app, Development proxy, API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Web app | any /api request on the dev server |

**Effects**

| node | what |
| --- | --- |
| API | the request is answered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Web app | Development proxy | API request | chiama | frontend/server/api/[...].ts:3 | defineEventHandler |
| 2 | Development proxy | API | the same request | chiama | frontend/server/api/[...].ts:11 | proxyRequest |

### Theme colours

| field | value |
| --- | --- |
| area | esercizio |
| types | dati |
| nodes | API, Web app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | API | the defaults in mealie/core/settings/themes.py |

**Effects**

| node | what |
| --- | --- |
| Web app | the same defaults in nuxt.config.ts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API | Web app | default colours of the theme | stessa informazione | frontend/nuxt.config.ts:90 | #E58325 |

### Unit names

| field | value |
| --- | --- |
| area | esercizio |
| types | dati |
| nodes | Seeders API, Web app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Seeders API | the seed files of the units |

**Effects**

| node | what |
| --- | --- |
| Web app | unit names in its messages |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Seeders API | Web app | names of the seeded units in each language | stessa informazione | frontend/app/lang/locales/en-US.ts:6 | units/locales/en-US.json |

### Session token copies

| field | value |
| --- | --- |
| area | accesso e identità |
| types | dati |
| nodes | Session, Web app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Session | a new session cookie |

**Effects**

| node | what |
| --- | --- |
| Web app | the token in memory |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Session | Web app | session token in cookie and in memory | stessa informazione | frontend/app/composables/use-auth-backend.ts:103 | accessToken.value = token |

### Pull request check

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Pull request checks, Backend checks, Frontend checks, Package build, End-to-end checks, Container scan, Code scan |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Pull request checks | a pull request or merge group |

**Effects**

| node | what |
| --- | --- |
| Backend checks | result |
| Frontend checks | result |
| End-to-end checks | result |
| Container scan | result |
| Code scan | result |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Pull request checks | pull request | attiva | .github/workflows/pull-requests.yml:4 | pull_request |
| 2 | Pull request checks | Backend checks | commit | chiama | .github/workflows/pull-requests.yml:26 | test-backend.yml |
| 3 | Pull request checks | Frontend checks | commit | chiama | .github/workflows/pull-requests.yml:30 | test-frontend.yml |
| 4 | Pull request checks | Package build | commit | chiama | .github/workflows/pull-requests.yml:48 | build-package.yml |
| 5 | Package build | End-to-end checks | wheel | trasferisce | .github/workflows/pull-requests.yml:55 | e2e.yml |
| 6 | Package build | Container scan | wheel | trasferisce | .github/workflows/pull-requests.yml:36 | partial-trivy |
| 7 | Pull request checks | Code scan | commit | chiama | .github/workflows/pull-requests.yml:40 | codeql.yml |

### Pull request image

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Pull request checks, Image publishing, GitHub Container Registry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Pull request checks | a labelled pull request |

**Effects**

| node | what |
| --- | --- |
| GitHub Container Registry | an image of the pull request |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Pull request checks | label build-image | attiva | .github/workflows/pull-requests.yml:61 | build-image |
| 2 | Pull request checks | Image publishing | tag of the pull request | chiama | .github/workflows/pull-requests.yml:72 | publish.yml |
| 3 | Image publishing | GitHub Container Registry | image | trasferisce | .github/workflows/publish.yml:75 | ghcr.io |

### Backend testing

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Backend checks, Backend tests, Postgres, OpenLDAP |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Backend checks | called by the other workflows |

**Effects**

| node | what |
| --- | --- |
| Postgres | test data |
| OpenLDAP | test sign-ins |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Backend checks | Backend tests | test run on two databases | attiva | .github/workflows/test-backend.yml:130 | py:test |
| 2 | Backend tests | Postgres | test database | usa | .github/workflows/test-backend.yml:30 | postgres |
| 3 | Backend tests | OpenLDAP | test directory | usa | .github/workflows/test-backend.yml:39 | test-openldap |

### End-to-end testing

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | End-to-end checks, Container image, End-to-end tests, Login, mock-oauth2-server, OpenLDAP |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | End-to-end checks | called by the pull request checks |

**Effects**

| node | what |
| --- | --- |
| Login | the page is tested |
| mock-oauth2-server | test sign-ins |
| OpenLDAP | test sign-ins |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | End-to-end checks | Container image | built and started image | attiva | .github/workflows/e2e.yml:52 | docker compose up |
| 2 | Container image | mock-oauth2-server | sign-in of the tests | usa | tests/e2e/docker/docker-compose.yml:48 | openid-configuration |
| 3 | Container image | OpenLDAP | sign-in of the tests | usa | tests/e2e/docker/docker-compose.yml:53 | ldap://localhost:10389 |
| 4 | End-to-end checks | End-to-end tests | test run | attiva | .github/workflows/e2e.yml:72 | playwright test |
| 5 | End-to-end tests | Login | sign-in in three browsers | attiva | tests/e2e/login.spec.ts:8 | /login |

### Nightly publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Nightly build, Backend checks, Frontend checks, Package build, Image publishing, Depot.dev, Docker Hub, GitHub Container Registry, Discord |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Nightly build | push to mealie-next |

**Effects**

| node | what |
| --- | --- |
| Docker Hub | the nightly image |
| GitHub Container Registry | the nightly image |
| Discord | the announcement |
| Backend checks | result |
| Frontend checks | result |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Nightly build | push to the main branch | attiva | .github/workflows/nightly.yml:4 | push |
| 2 | Nightly build | Backend checks | commit | chiama | .github/workflows/nightly.yml:21 | test-backend.yml |
| 3 | Nightly build | Frontend checks | commit | chiama | .github/workflows/nightly.yml:25 | test-frontend.yml |
| 4 | Nightly build | Package build | commit | chiama | .github/workflows/nightly.yml:29 | build-package.yml |
| 5 | Package build | Image publishing | wheel | trasferisce | .github/workflows/publish.yml:60 | backend-dist |
| 6 | Image publishing | Depot.dev | build context | chiama | .github/workflows/publish.yml:64 | depot/build-push-action |
| 7 | Depot.dev | Docker Hub | image | trasferisce | .github/workflows/publish.yml:74 | hkotel/mealie |
| 8 | Depot.dev | GitHub Container Registry | image | trasferisce | .github/workflows/publish.yml:75 | ghcr.io |
| 9 | Nightly build | Discord | announcement | chiama | .github/workflows/nightly.yml:94 | action-discord |

### Version release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Release, Backend checks, Frontend checks, Package build, Image publishing, Docker Hub, GitHub Container Registry, Discord |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Release | a release is published |

**Effects**

| node | what |
| --- | --- |
| Docker Hub | the released image |
| GitHub Container Registry | the released image |
| Discord | the announcement |
| Backend checks | result |
| Frontend checks | result |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Release | published release | attiva | .github/workflows/release.yml:5 | published |
| 2 | Release | Backend checks | commit with the new version | chiama | .github/workflows/release.yml:60 | test-backend.yml |
| 3 | Release | Frontend checks | commit with the new version | chiama | .github/workflows/release.yml:68 | test-frontend.yml |
| 4 | Release | Package build | version | chiama | .github/workflows/release.yml:76 | build-package.yml |
| 5 | Package build | Image publishing | wheel | trasferisce | .github/workflows/publish.yml:60 | backend-dist |
| 6 | Image publishing | Docker Hub | versioned and latest image | trasferisce | .github/workflows/publish.yml:74 | hkotel/mealie |
| 7 | Image publishing | GitHub Container Registry | versioned and latest image | trasferisce | .github/workflows/publish.yml:75 | ghcr.io |
| 8 | Release | Discord | announcement | chiama | .github/workflows/release.yml:156 | action-discord |

### Documentation publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Documentation deployment, Documentation site, Github Pages |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Documentation deployment | push of docs to mealie-next |

**Effects**

| node | what |
| --- | --- |
| Github Pages | the site is published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Documentation deployment | change of the docs | attiva | .github/workflows/docs.yml:7 | docs/** |
| 2 | Documentation site | Documentation deployment | built pages | legge | .github/workflows/docs.yml:40 | zensical build |
| 3 | Documentation site | Github Pages | site | trasferisce | .github/workflows/docs.yml:57 | deploy-pages |

### Locale synchronisation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Locale sync, Code generators, Crowdin, Web app, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Locale sync | every Sunday at 02:00 |

**Effects**

| node | what |
| --- | --- |
| GitHub | a pull request of locales |
| Web app | its list of locales |
| Crowdin | approvals removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Locale sync | Code generators | locale generators | attiva | .github/workflows/locale-sync.yml:65 | crowdin-approvals locales |
| 2 | Code generators | Crowdin | progress and approvals | chiama | dev/code-generation/gen_ts_locales.py:89 | requests.request |
| 3 | Code generators | Web app | list of locales | scrive | frontend/nuxt.config.ts:170 | CODE_GEN_ID |
| 4 | Locale sync | GitHub | pull request | chiama | .github/workflows/locale-sync.yml:105 | gh pr create |

### Type generation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Code generators, API, Web app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Code generators | mise run dev:generate |

**Effects**

| node | what |
| --- | --- |
| Web app | its types match the API |
| API | schemas read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Code generators | command | attiva | mise.toml:60 | dev/code-generation/main.py |
| 2 | API | Code generators | schemas of the API | legge | dev/code-generation/main.py:27 | gen_ts_types.main |
| 3 | Code generators | Web app | TypeScript types | scrive | dev/code-generation/gen_ts_types.py:76 | write_text |

### Package and image build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Development environment, Web app, API, Container image |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Development environment | mise run docker:build-from-package |

**Effects**

| node | what |
| --- | --- |
| Container image | the image mealie:dev |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Development environment | task | attiva | mise.toml:205 | docker:build-from-package |
| 2 | Development environment | Web app | static generation | attiva | mise.toml:189 | pnpm generate |
| 3 | Web app | API | generated files copied into the package | trasferisce | mise.toml:173 | cp -a frontend/dist mealie/frontend |
| 4 | API | Container image | wheel | trasferisce | mise.toml:208 | packages=dist |

### Development services start

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Development environment, Postgres, Mailpit |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Development environment | mise run dev:services |

**Effects**

| node | what |
| --- | --- |
| Postgres | runs on port 5432 |
| Mailpit | runs on ports 1025 and 8025 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Development environment | task | attiva | mise.toml:63 | dev:services |
| 2 | Development environment | Postgres | development database | attiva | docker/docker-compose.dev.yml:14 | postgres:15 |
| 3 | Development environment | Mailpit | mail catcher | attiva | docker/docker-compose.dev.yml:3 | axllent/mailpit |

### Scheduled code scan

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Code scan, GitHub CodeQL |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Code scan | every Wednesday |

**Effects**

| node | what |
| --- | --- |
| GitHub CodeQL | security results |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Code scan | GitHub CodeQL | code | chiama | .github/workflows/codeql.yml:78 | codeql-action/analyze |

### Hooks update

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Pre-commit update, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Pre-commit update | every Monday |

**Effects**

| node | what |
| --- | --- |
| GitHub | a pull request |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Pre-commit update | GitHub | pull request of new hooks | chiama | .github/workflows/scheduled-checks.yml:52 | create-pull-request |

### Stale issues marking

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Stale sweep, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Stale sweep | every day |

**Effects**

| node | what |
| --- | --- |
| GitHub | labelled issues and pull requests |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Stale sweep | GitHub | stale labels | chiama | .github/workflows/stale.yml:15 | actions/stale |

### Bot pull requests merging

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Auto-merge, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Auto-merge | a pull request of a known bot |

**Effects**

| node | what |
| --- | --- |
| GitHub | merged pull requests |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Auto-merge | GitHub | approval and merge | chiama | .github/workflows/auto-merge-l10n.yml:97 | Auto-approved |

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
| npm-package | frontend | frontend/package.json |
| npm-package | tests/e2e | tests/e2e/package.json |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | declared_name | lockfile | languages | toolchains | technologies | start | test | lint | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | module | service |  | yes | . | uv | pyproject.toml | mealie | uv.lock | python, shell, toml, jinja | `[{"tool": "python", "version": ">=3.14,<3.15", "declared_in": "pyproject.toml"}, {"tool": "python", "version": "3.14.10", "declared_in": "mise.toml"}, {"tool": "python", "version": "3.14-slim", "declared_in": "docker/Dockerfile"}, {"tool": "uv", "version": "0.13.7", "declared_in": "mise.toml"}, {"tool": "uv", "version": "0.13.7", "declared_in": "docker/Dockerfile"}, {"tool": "setuptools", "version": "84.2.1", "declared_in": "pyproject.toml"}]` | fastapi, starlette, uvicorn, sqlalchemy, alembic, pydantic, pydantic-settings, jinja, httpx, curl-cffi, requests, authlib, pyjwt, bcrypt, python-ldap, openai, apprise, paho-mqtt, yt-dlp, recipe-scrapers, extruct, beautifulsoup, lxml, html2text, ingredient-parser-nlp, pint, rapidfuzz, pillow, pillow-heif, fpdf2, orjson, psycopg2, python-dotenv, setuptools, uv, mise, docker, docker-compose, pytest, pytest-asyncio, pytest-xdist, freezegun, coverage, ruff, mypy, pylint, pre-commit, semgrep, zensical, pydantic-to-typescript2 | `{"command": "uv run python mealie/app.py", "declared_in": "mise.toml", "port": 9000}` | `{"command": "uv run pytest -n auto --dist loadfile", "declared_in": "mise.toml"}` | `{"command": "uv run ruff check .", "declared_in": "mise.toml"}` | The Mealie back end: a FastAPI and SQLAlchemy API for recipes, meal plans and shopping lists, which also serves the built front end when packaged. |
|  | module | app | web | yes | frontend | pnpm | frontend/package.json | mealie | frontend/pnpm-lock.yaml | vue, typescript, javascript, css, scss | `[{"tool": "pnpm", "version": "12.20.0", "declared_in": "frontend/package.json"}, {"tool": "pnpm", "version": "12.20.0", "declared_in": "mise.toml"}, {"tool": "node", "version": "26", "declared_in": "mise.toml"}, {"tool": "node", "version": "26", "declared_in": "docker/Dockerfile"}]` | nuxtjs, vue, vuetify, vite, typescript, axios, vueuse, vue-i18n, nuxt-i18n, nuxt-fonts, vite-pwa, workbox, marked, dompurify, fuse.js, sse.js, date-fns, json-editor-vue, vue-draggable-plus, vue-advanced-cropper, mdi, sass, pnpm, vitest, vue-test-utils, jsdom, eslint, prettier, lint-staged | `{"command": "nuxt dev", "declared_in": "frontend/package.json", "port": 3000}` | `{"command": "vitest", "declared_in": "frontend/package.json"}` | `{"command": "pnpm lint:security && pnpm lint:js", "declared_in": "frontend/package.json"}` | The Mealie web app, a Nuxt and Vuetify front end for the API. |
| e2e | support | test |  | no | tests/e2e | pnpm | tests/e2e/package.json |  | tests/e2e/pnpm-lock.yaml | typescript | `[{"tool": "pnpm", "version": "11", "declared_in": "tests/e2e/package.json"}, {"tool": "pnpm", "version": "12.20.0", "declared_in": "mise.toml"}, {"tool": "node", "version": "26", "declared_in": "mise.toml"}]` | playwright, typescript, pnpm, docker-compose |  | `{"command": "pnpm playwright test", "declared_in": "mise.toml"}` |  | End-to-end Playwright tests that drive the web app of a Mealie container started with Docker Compose. |

## 7. Edges between modules

| kind | from | to | declared_in | at | via |
| --- | --- | --- | --- | --- | --- |
| http | frontend | . | frontend/server/api/[...].ts:11 | frontend/nuxt.config.ts:80 | API_URL=http://localhost:9000, through the Nitro proxy of the dev server; in production the same origin |
| assets | . | frontend | docker/Dockerfile:70, mise.toml:173 | mealie/routes/spa/__init__.py:284 | STATIC_FILES, the generated site copied into the package |
| dependency | frontend | . | frontend/nuxt.config.ts:142 | frontend/app/lang/locales/en-US.ts:6 | unit names of the seed files, for every locale |
| codegen | . | frontend | mise.toml:60 | dev/code-generation/gen_ts_types.py:55 | TypeScript types and locale lists written into the front end |
| tests | e2e | . | tests/e2e/docker/docker-compose.yml:20 | tests/e2e/playwright.config.ts:28 | E2E_BASE_URL, http://localhost:9000 |

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
|  | database | pyproject.toml, docker/docker-compose.dev.yml, mealie/core/settings/db_providers.py | postgresql | mealie/core/settings/db_providers.py::PostgresProvider, mealie/db/db_setup.py::sql_global_init |
|  | database | mealie/core/settings/db_providers.py, docker/docker-compose.yml | sqlite | mealie/core/settings/db_providers.py::SQLiteProvider, mealie/db/db_setup.py::set_sqlite_pragma_journal_wal |
|  | servizio o API | pyproject.toml | openai | mealie/services/openai/openai.py::OpenAIService.get_client |
|  | servizio o API | docker/docker-compose.dev.yml | mailpit |  |
| SMTP server | servizio o API | mealie/core/settings/settings.py |  | mealie/services/email/email_senders.py::DefaultEmailSender |
| LDAP server | autenticazione | mealie/core/settings/settings.py |  | mealie/core/security/providers/ldap_provider.py::LDAPProvider |
| OpenID Connect provider | autenticazione | mealie/core/settings/settings.py |  | mealie/routes/auth/auth.py::oauth_login, mealie/routes/auth/auth.py::oauth_callback, mealie/routes/auth/auth.py::oauth_native_token, mealie/core/security/providers/openid_provider.py::OpenIDProvider |
|  | autenticazione | tests/e2e/docker/docker-compose.yml, .github/workflows/test-backend.yml | openldap |  |
|  | autenticazione | tests/e2e/docker/docker-compose.yml | mock-oauth2-server |  |
| Recipe websites | servizio o API | mealie/pkgs/safehttp/fetch.py |  | mealie/pkgs/safehttp/fetch.py::resilient_fetch |
| Video platforms | servizio o API | pyproject.toml |  | mealie/services/openai/transcription.py::download_video |
| FlareSolverr | servizio o API | mealie/core/settings/settings.py |  | mealie/pkgs/safehttp/flaresolverr.py::solve |
| Scraper proxy | gateway | mealie/core/settings/settings.py |  | mealie/pkgs/safehttp/fetch.py::resilient_fetch |
| Reverse proxy | gateway | mealie/core/settings/settings.py |  | mealie/routes/auth/auth.py::reverse_proxy_login |
| Notification services | servizio o API | pyproject.toml |  | mealie/services/event_bus_service/publisher.py::ApprisePublisher |
| Webhook receivers | servizio o API | mealie/db/models/household/webhooks.py |  | mealie/services/event_bus_service/publisher.py::WebhookPublisher |
| Recipe action targets | servizio o API | mealie/db/models/household/recipe_action.py |  | mealie/routes/households/controller_group_recipe_actions.py::GroupRecipeActionController.trigger_action |
|  | servizio o API | mealie/core/release_checker.py, docker/setup_nltk_data.sh | github | mealie/core/release_checker.py::get_latest_github_release |
|  | servizio o API | .github/workflows | github.actions |  |
|  | servizio o API | .github/workflows/docs.yml | github.pages |  |
|  | servizio o API | .github/workflows/codeql.yml | github.codeql |  |
|  | altro | .github/workflows/partial-trivy-container-scanning.yml | trivy |  |
|  | servizio o API | .github/workflows/publish.yml | docker-hub |  |
| GitHub Container Registry | servizio o API | .github/workflows/publish.yml |  |  |
|  | servizio o API | .github/workflows/publish.yml | depotdev |  |
|  | servizio o API | crowdin.yml, .github/workflows/locale-sync.yml | crowdin | dev/code-generation/gen_ts_locales.py:80 |
|  | servizio o API | .github/workflows/nightly.yml, .github/workflows/release.yml | discord |  |
|  | altro | renovate.json | renovate |  |

## 9. Entry points

### route

| kind | module | method | path | handler | at | literal | condition |
| --- | --- | --- | --- | --- | --- | --- | --- |
|  | . | GET | /api/app/about | mealie/routes/app/app_about.py::get_app_info | mealie/routes/app/app_about.py:18 | get("" |  |
|  | . | GET | /api/app/about/startup-info | mealie/routes/app/app_about.py::get_startup_info | mealie/routes/app/app_about.py:57 | /startup-info |  |
|  | . | GET | /api/app/about/theme | mealie/routes/app/app_about.py::get_app_theme | mealie/routes/app/app_about.py:73 | /theme |  |
|  | . | GET | /api/app/about/branding-logo | mealie/routes/app/app_about.py::get_app_branding_logo | mealie/routes/app/app_about.py:82 | /branding-logo |  |
|  | . | POST | /api/auth/token | mealie/routes/auth/auth.py::get_token | mealie/routes/auth/auth.py:246 | /token |  |
|  | . | GET | /api/auth/oauth | mealie/routes/auth/auth.py::oauth_login | mealie/routes/auth/auth.py:294 | /oauth |  |
|  | . | GET | /api/auth/oauth/callback | mealie/routes/auth/auth.py::oauth_callback | mealie/routes/auth/auth.py:306 | /oauth/callback |  |
|  | . | GET | /api/auth/oauth/native/config | mealie/routes/auth/auth.py::oauth_native_config | mealie/routes/auth/auth.py:343 | /oauth/native/config |  |
|  | . | POST | /api/auth/oauth/native/token | mealie/routes/auth/auth.py::oauth_native_token | mealie/routes/auth/auth.py:361 | /oauth/native/token |  |
|  | . | GET | /api/auth/reverse-proxy | mealie/routes/auth/auth.py::reverse_proxy_login | mealie/routes/auth/auth.py:418 | /reverse-proxy |  |
|  | . | POST | /api/auth/refresh | mealie/routes/auth/auth.py::refresh_token | mealie/routes/auth/auth.py:449 | /refresh |  |
|  | . | POST | /api/auth/logout | mealie/routes/auth/auth.py::logout | mealie/routes/auth/auth.py:482 | /logout |  |
|  | . | POST | /api/users/register | mealie/routes/users/registration.py::RegistrationController.register_new_user | mealie/routes/users/registration.py:20 | post("" |  |
|  | . | GET | /api/users/self | mealie/routes/users/crud.py::UserController.get_logged_in_user | mealie/routes/users/crud.py:20 | /self |  |
|  | . | GET | /api/users/self/ratings | mealie/routes/users/crud.py::UserController.get_logged_in_user_ratings | mealie/routes/users/crud.py:24 | /self/ratings |  |
|  | . | GET | /api/users/self/ratings/{recipe_id} | mealie/routes/users/crud.py::UserController.get_logged_in_user_rating_for_recipe | mealie/routes/users/crud.py:28 | /self/ratings/{recipe_id} |  |
|  | . | GET | /api/users/self/favorites | mealie/routes/users/crud.py::UserController.get_logged_in_user_favorites | mealie/routes/users/crud.py:36 | /self/favorites |  |
|  | . | PUT | /api/users/password | mealie/routes/users/crud.py::UserController.update_password | mealie/routes/users/crud.py:40 | /password |  |
|  | . | PUT | /api/users/{item_id} | mealie/routes/users/crud.py::UserController.update_user | mealie/routes/users/crud.py:63 | /{item_id} |  |
|  | . | POST | /api/users/forgot-password | mealie/routes/users/forgot_password.py::forgot_password | mealie/routes/users/forgot_password.py:19 | /forgot-password |  |
|  | . | POST | /api/users/reset-password | mealie/routes/users/forgot_password.py::reset_password | mealie/routes/users/forgot_password.py:31 | /reset-password |  |
|  | . | POST | /api/users/{id}/image | mealie/routes/users/images.py::UserImageController.update_user_image | mealie/routes/users/images.py:19 | /{id}/image |  |
|  | . | POST | /api/users/api-tokens | mealie/routes/users/api_tokens.py::UserApiTokensController.create_api_token | mealie/routes/users/api_tokens.py:22 | /api-tokens |  |
|  | . | DELETE | /api/users/api-tokens/{token_id} | mealie/routes/users/api_tokens.py::UserApiTokensController.delete_api_token | mealie/routes/users/api_tokens.py:50 | /api-tokens/{token_id} |  |
|  | . | GET | /api/users/{id}/ratings | mealie/routes/users/ratings.py::UserRatingsController.get_ratings | mealie/routes/users/ratings.py:40 | /{id}/ratings |  |
|  | . | GET | /api/users/{id}/favorites | mealie/routes/users/ratings.py::UserRatingsController.get_favorites | mealie/routes/users/ratings.py:46 | /{id}/favorites |  |
|  | . | POST | /api/users/{id}/ratings/{slug} | mealie/routes/users/ratings.py::UserRatingsController.set_rating | mealie/routes/users/ratings.py:52 | /{id}/ratings/{slug} |  |
|  | . | POST | /api/users/{id}/favorites/{slug} | mealie/routes/users/ratings.py::UserRatingsController.add_favorite | mealie/routes/users/ratings.py:76 | /{id}/favorites/{slug} |  |
|  | . | DELETE | /api/users/{id}/favorites/{slug} | mealie/routes/users/ratings.py::UserRatingsController.remove_favorite | mealie/routes/users/ratings.py:81 | /{id}/favorites/{slug} |  |
|  | . | GET | /api/households/cookbooks | mealie/routes/households/controller_cookbooks.py::GroupCookbookController.get_all | mealie/routes/households/controller_cookbooks.py:55 | get("" |  |
|  | . | POST | /api/households/cookbooks | mealie/routes/households/controller_cookbooks.py::GroupCookbookController.create_one | mealie/routes/households/controller_cookbooks.py:66 | post("" |  |
|  | . | PUT | /api/households/cookbooks | mealie/routes/households/controller_cookbooks.py::GroupCookbookController.update_many | mealie/routes/households/controller_cookbooks.py:82 | put("" |  |
|  | . | GET | /api/households/cookbooks/{item_id} | mealie/routes/households/controller_cookbooks.py::GroupCookbookController.get_one | mealie/routes/households/controller_cookbooks.py:108 | /{item_id} |  |
|  | . | GET | /api/households/cookbooks/{item_id}/pdf | mealie/routes/households/controller_cookbooks.py::GroupCookbookController.get_one_as_pdf | mealie/routes/households/controller_cookbooks.py:112 | /{item_id}/pdf |  |
|  | . | PUT | /api/households/cookbooks/{item_id} | mealie/routes/households/controller_cookbooks.py::GroupCookbookController.update_one | mealie/routes/households/controller_cookbooks.py:136 | /{item_id} |  |
|  | . | DELETE | /api/households/cookbooks/{item_id} | mealie/routes/households/controller_cookbooks.py::GroupCookbookController.delete_one | mealie/routes/households/controller_cookbooks.py:150 | /{item_id} |  |
|  | . | GET | /api/households/events/notifications | mealie/routes/households/controller_group_notifications.py::GroupEventsNotifierController.get_all | mealie/routes/households/controller_group_notifications.py:70 | get("" |  |
|  | . | POST | /api/households/events/notifications | mealie/routes/households/controller_group_notifications.py::GroupEventsNotifierController.create_one | mealie/routes/households/controller_group_notifications.py:80 | router.post( |  |
|  | . | GET | /api/households/events/notifications/{item_id} | mealie/routes/households/controller_group_notifications.py::GroupEventsNotifierController.get_one | mealie/routes/households/controller_group_notifications.py:88 | /{item_id} |  |
|  | . | PUT | /api/households/events/notifications/{item_id} | mealie/routes/households/controller_group_notifications.py::GroupEventsNotifierController.update_one | mealie/routes/households/controller_group_notifications.py:92 | /{item_id} |  |
|  | . | DELETE | /api/households/events/notifications/{item_id} | mealie/routes/households/controller_group_notifications.py::GroupEventsNotifierController.delete_one | mealie/routes/households/controller_group_notifications.py:104 | /{item_id} |  |
|  | . | POST | /api/households/events/notifications/{item_id}/test | mealie/routes/households/controller_group_notifications.py::GroupEventsNotifierController.test_notification | mealie/routes/households/controller_group_notifications.py:112 | /{item_id}/test |  |
|  | . | GET | /api/households/recipe-actions | mealie/routes/households/controller_group_recipe_actions.py::GroupRecipeActionController.get_all | mealie/routes/households/controller_group_recipe_actions.py:42 | get("" |  |
|  | . | POST | /api/households/recipe-actions | mealie/routes/households/controller_group_recipe_actions.py::GroupRecipeActionController.create_one | mealie/routes/households/controller_group_recipe_actions.py:52 | post("" |  |
|  | . | GET | /api/households/recipe-actions/{item_id} | mealie/routes/households/controller_group_recipe_actions.py::GroupRecipeActionController.get_one | mealie/routes/households/controller_group_recipe_actions.py:57 | /{item_id} |  |
|  | . | PUT | /api/households/recipe-actions/{item_id} | mealie/routes/households/controller_group_recipe_actions.py::GroupRecipeActionController.update_one | mealie/routes/households/controller_group_recipe_actions.py:61 | /{item_id} |  |
|  | . | DELETE | /api/households/recipe-actions/{item_id} | mealie/routes/households/controller_group_recipe_actions.py::GroupRecipeActionController.delete_one | mealie/routes/households/controller_group_recipe_actions.py:65 | /{item_id} |  |
|  | . | POST | /api/households/recipe-actions/{item_id}/trigger/{recipe_slug} | mealie/routes/households/controller_group_recipe_actions.py::GroupRecipeActionController.trigger_action | mealie/routes/households/controller_group_recipe_actions.py:72 | /{item_id}/trigger/{recipe_slug} |  |
|  | . | GET | /api/households/self | mealie/routes/households/controller_household_self_service.py::HouseholdSelfServiceController.get_logged_in_user_household | mealie/routes/households/controller_household_self_service.py:27 | /self |  |
|  | . | GET | /api/households/self/recipes/{recipe_slug} | mealie/routes/households/controller_household_self_service.py::HouseholdSelfServiceController.get_household_recipe | mealie/routes/households/controller_household_self_service.py:32 | /self/recipes/{recipe_slug} |  |
|  | . | GET | /api/households/members | mealie/routes/households/controller_household_self_service.py::HouseholdSelfServiceController.get_household_members | mealie/routes/households/controller_household_self_service.py:41 | /members |  |
|  | . | GET | /api/households/preferences | mealie/routes/households/controller_household_self_service.py::HouseholdSelfServiceController.get_household_preferences | mealie/routes/households/controller_household_self_service.py:51 | /preferences |  |
|  | . | PUT | /api/households/preferences | mealie/routes/households/controller_household_self_service.py::HouseholdSelfServiceController.update_household_preferences | mealie/routes/households/controller_household_self_service.py:55 | /preferences |  |
|  | . | PUT | /api/households/permissions | mealie/routes/households/controller_household_self_service.py::HouseholdSelfServiceController.set_member_permissions | mealie/routes/households/controller_household_self_service.py:59 | /permissions |  |
|  | . | GET | /api/households/statistics | mealie/routes/households/controller_household_self_service.py::HouseholdSelfServiceController.get_statistics | mealie/routes/households/controller_household_self_service.py:82 | /statistics |  |
|  | . | GET | /api/households/invitations | mealie/routes/households/controller_invitations.py::GroupInvitationsController.get_invite_tokens | mealie/routes/households/controller_invitations.py:24 | get("" |  |
|  | . | POST | /api/households/invitations | mealie/routes/households/controller_invitations.py::GroupInvitationsController.create_invite_token | mealie/routes/households/controller_invitations.py:34 | router.post( |  |
|  | . | POST | /api/households/invitations/email | mealie/routes/households/controller_invitations.py::GroupInvitationsController.email_invitation | mealie/routes/households/controller_invitations.py:62 | /email |  |
|  | . | GET | /api/households/shopping/lists | mealie/routes/households/controller_shopping_lists.py::ShoppingListController.get_all | mealie/routes/households/controller_shopping_lists.py:176 | get("" |  |
|  | . | POST | /api/households/shopping/lists | mealie/routes/households/controller_shopping_lists.py::ShoppingListController.create_one | mealie/routes/households/controller_shopping_lists.py:186 | post("" |  |
|  | . | GET | /api/households/shopping/lists/{item_id} | mealie/routes/households/controller_shopping_lists.py::ShoppingListController.get_one | mealie/routes/households/controller_shopping_lists.py:200 | /{item_id} |  |
|  | . | PUT | /api/households/shopping/lists/{item_id} | mealie/routes/households/controller_shopping_lists.py::ShoppingListController.update_one | mealie/routes/households/controller_shopping_lists.py:204 | /{item_id} |  |
|  | . | DELETE | /api/households/shopping/lists/{item_id} | mealie/routes/households/controller_shopping_lists.py::ShoppingListController.delete_one | mealie/routes/households/controller_shopping_lists.py:225 | /{item_id} |  |
|  | . | PUT | /api/households/shopping/lists/{item_id}/label-settings | mealie/routes/households/controller_shopping_lists.py::ShoppingListController.update_label_settings | mealie/routes/households/controller_shopping_lists.py:242 | /{item_id}/label-settings |  |
|  | . | POST | /api/households/shopping/lists/{item_id}/recipe | mealie/routes/households/controller_shopping_lists.py::ShoppingListController.add_recipe_ingredients_to_list | mealie/routes/households/controller_shopping_lists.py:264 | /{item_id}/recipe |  |
|  | . | POST | /api/households/shopping/lists/{item_id}/recipe/{recipe_id} | mealie/routes/households/controller_shopping_lists.py::ShoppingListController.add_single_recipe_ingredients_to_list | mealie/routes/households/controller_shopping_lists.py:271 | /{item_id}/recipe/{recipe_id} |  |
|  | . | POST | /api/households/shopping/lists/{item_id}/recipe/{recipe_id}/delete | mealie/routes/households/controller_shopping_lists.py::ShoppingListController.remove_recipe_ingredients_from_list | mealie/routes/households/controller_shopping_lists.py:282 | /{item_id}/recipe/{recipe_id}/delete |  |
|  | . | GET | /api/households/shopping/items | mealie/routes/households/controller_shopping_lists.py::ShoppingListItemController.get_all | mealie/routes/households/controller_shopping_lists.py:115 | get("" |  |
|  | . | POST | /api/households/shopping/items/create-bulk | mealie/routes/households/controller_shopping_lists.py::ShoppingListItemController.create_many | mealie/routes/households/controller_shopping_lists.py:121 | /create-bulk |  |
|  | . | POST | /api/households/shopping/items | mealie/routes/households/controller_shopping_lists.py::ShoppingListItemController.create_one | mealie/routes/households/controller_shopping_lists.py:127 | post("" |  |
|  | . | GET | /api/households/shopping/items/{item_id} | mealie/routes/households/controller_shopping_lists.py::ShoppingListItemController.get_one | mealie/routes/households/controller_shopping_lists.py:131 | /{item_id} |  |
|  | . | PUT | /api/households/shopping/items | mealie/routes/households/controller_shopping_lists.py::ShoppingListItemController.update_many | mealie/routes/households/controller_shopping_lists.py:135 | put("" |  |
|  | . | PUT | /api/households/shopping/items/{item_id} | mealie/routes/households/controller_shopping_lists.py::ShoppingListItemController.update_one | mealie/routes/households/controller_shopping_lists.py:141 | /{item_id} |  |
|  | . | DELETE | /api/households/shopping/items | mealie/routes/households/controller_shopping_lists.py::ShoppingListItemController.delete_many | mealie/routes/households/controller_shopping_lists.py:145 | delete("" |  |
|  | . | DELETE | /api/households/shopping/items/{item_id} | mealie/routes/households/controller_shopping_lists.py::ShoppingListItemController.delete_one | mealie/routes/households/controller_shopping_lists.py:151 | /{item_id} |  |
|  | . | GET | /api/households/webhooks | mealie/routes/households/controller_webhooks.py::ReadWebhookController.get_all | mealie/routes/households/controller_webhooks.py:29 | get("" |  |
|  | . | POST | /api/households/webhooks | mealie/routes/households/controller_webhooks.py::ReadWebhookController.create_one | mealie/routes/households/controller_webhooks.py:39 | post("" |  |
|  | . | POST | /api/households/webhooks/rerun | mealie/routes/households/controller_webhooks.py::ReadWebhookController.rerun_webhooks | mealie/routes/households/controller_webhooks.py:44 | /rerun |  |
|  | . | GET | /api/households/webhooks/{item_id} | mealie/routes/households/controller_webhooks.py::ReadWebhookController.get_one | mealie/routes/households/controller_webhooks.py:52 | /{item_id} |  |
|  | . | POST | /api/households/webhooks/{item_id}/test | mealie/routes/households/controller_webhooks.py::ReadWebhookController.test_one | mealie/routes/households/controller_webhooks.py:56 | /{item_id}/test |  |
|  | . | PUT | /api/households/webhooks/{item_id} | mealie/routes/households/controller_webhooks.py::ReadWebhookController.update_one | mealie/routes/households/controller_webhooks.py:61 | /{item_id} |  |
|  | . | DELETE | /api/households/webhooks/{item_id} | mealie/routes/households/controller_webhooks.py::ReadWebhookController.delete_one | mealie/routes/households/controller_webhooks.py:65 | /{item_id} |  |
|  | . | GET | /api/households/mealplans/rules | mealie/routes/households/controller_mealplan_rules.py::GroupMealplanConfigController.get_all | mealie/routes/households/controller_mealplan_rules.py:27 | get("" |  |
|  | . | POST | /api/households/mealplans/rules | mealie/routes/households/controller_mealplan_rules.py::GroupMealplanConfigController.create_one | mealie/routes/households/controller_mealplan_rules.py:37 | post("" |  |
|  | . | GET | /api/households/mealplans/rules/{item_id} | mealie/routes/households/controller_mealplan_rules.py::GroupMealplanConfigController.get_one | mealie/routes/households/controller_mealplan_rules.py:42 | /{item_id} |  |
|  | . | PUT | /api/households/mealplans/rules/{item_id} | mealie/routes/households/controller_mealplan_rules.py::GroupMealplanConfigController.update_one | mealie/routes/households/controller_mealplan_rules.py:46 | /{item_id} |  |
|  | . | DELETE | /api/households/mealplans/rules/{item_id} | mealie/routes/households/controller_mealplan_rules.py::GroupMealplanConfigController.delete_one | mealie/routes/households/controller_mealplan_rules.py:50 | /{item_id} |  |
|  | . | GET | /api/households/mealplans/ical | mealie/routes/households/controller_mealplan_ical.py::MealplanICalController.get_ical_token | mealie/routes/households/controller_mealplan_ical.py:35 | get("" |  |
|  | . | POST | /api/households/mealplans/ical | mealie/routes/households/controller_mealplan_ical.py::MealplanICalController.create_ical_token | mealie/routes/households/controller_mealplan_ical.py:40 | post("" |  |
|  | . | DELETE | /api/households/mealplans/ical | mealie/routes/households/controller_mealplan_ical.py::MealplanICalController.delete_ical_token | mealie/routes/households/controller_mealplan_ical.py:45 | delete("" |  |
|  | . | GET | /api/households/mealplans/ical/{token} | mealie/routes/households/controller_mealplan_ical.py::get_mealplan_ical_feed | mealie/routes/households/controller_mealplan_ical.py:51 | /{token} |  |
|  | . | GET | /api/households/mealplans | mealie/routes/households/controller_mealplan.py::GroupMealplanController.get_all | mealie/routes/households/controller_mealplan.py:109 | get("" |  |
|  | . | POST | /api/households/mealplans | mealie/routes/households/controller_mealplan.py::GroupMealplanController.create_one | mealie/routes/households/controller_mealplan.py:133 | post("" |  |
|  | . | GET | /api/households/mealplans/today | mealie/routes/households/controller_mealplan.py::GroupMealplanController.get_todays_meals | mealie/routes/households/controller_mealplan.py:157 | /today |  |
|  | . | POST | /api/households/mealplans/random | mealie/routes/households/controller_mealplan.py::GroupMealplanController.create_random_meal | mealie/routes/households/controller_mealplan.py:162 | /random |  |
|  | . | GET | /api/households/mealplans/{item_id} | mealie/routes/households/controller_mealplan.py::GroupMealplanController.get_one | mealie/routes/households/controller_mealplan.py:206 | /{item_id} |  |
|  | . | PUT | /api/households/mealplans/{item_id} | mealie/routes/households/controller_mealplan.py::GroupMealplanController.update_one | mealie/routes/households/controller_mealplan.py:210 | /{item_id} |  |
|  | . | DELETE | /api/households/mealplans/{item_id} | mealie/routes/households/controller_mealplan.py::GroupMealplanController.delete_one | mealie/routes/households/controller_mealplan.py:233 | /{item_id} |  |
|  | . | POST | /api/groups/ai-providers/providers | mealie/routes/groups/controller_group_ai_providers.py::GroupAIProviderController.create_ai_provider | mealie/routes/groups/controller_group_ai_providers.py:46 | post("" |  |
|  | . | POST | /api/groups/ai-providers/providers/test | mealie/routes/groups/controller_group_ai_providers.py::GroupAIProviderController.test_ai_provider | mealie/routes/groups/controller_group_ai_providers.py:50 | /test |  |
|  | . | POST | /api/groups/ai-providers/providers/{provider_id}/test | mealie/routes/groups/controller_group_ai_providers.py::GroupAIProviderController.test_saved_ai_provider | mealie/routes/groups/controller_group_ai_providers.py:67 | /{provider_id}/test |  |
|  | . | GET | /api/groups/ai-providers/providers/{provider_id} | mealie/routes/groups/controller_group_ai_providers.py::GroupAIProviderController.get_ai_provider | mealie/routes/groups/controller_group_ai_providers.py:89 | /{provider_id} |  |
|  | . | PUT | /api/groups/ai-providers/providers/{provider_id} | mealie/routes/groups/controller_group_ai_providers.py::GroupAIProviderController.update_ai_provider | mealie/routes/groups/controller_group_ai_providers.py:93 | /{provider_id} |  |
|  | . | DELETE | /api/groups/ai-providers/providers/{provider_id} | mealie/routes/groups/controller_group_ai_providers.py::GroupAIProviderController.delete_ai_provider | mealie/routes/groups/controller_group_ai_providers.py:97 | /{provider_id} |  |
|  | . | GET | /api/groups/ai-providers/settings | mealie/routes/groups/controller_group_ai_providers.py::GroupAIProviderSettingsController.get_ai_provider_settings | mealie/routes/groups/controller_group_ai_providers.py:31 | get("" |  |
|  | . | PUT | /api/groups/ai-providers/settings | mealie/routes/groups/controller_group_ai_providers.py::GroupAIProviderSettingsController.update_ai_provider_settings | mealie/routes/groups/controller_group_ai_providers.py:35 | put("" |  |
|  | . | GET | /api/groups/ai-providers/prompts | mealie/routes/groups/controller_group_ai_providers.py::GroupAIPromptController.get_ai_prompts | mealie/routes/groups/controller_group_ai_providers.py:108 | get("" |  |
|  | . | PUT | /api/groups/ai-providers/prompts/{prompt_name} | mealie/routes/groups/controller_group_ai_providers.py::GroupAIPromptController.update_ai_prompt | mealie/routes/groups/controller_group_ai_providers.py:112 | /{prompt_name} |  |
|  | . | DELETE | /api/groups/ai-providers/prompts/{prompt_name} | mealie/routes/groups/controller_group_ai_providers.py::GroupAIPromptController.delete_ai_prompt | mealie/routes/groups/controller_group_ai_providers.py:117 | /{prompt_name} |  |
|  | . | GET | /api/groups/households | mealie/routes/groups/controller_group_households.py::GroupHouseholdsController.get_all_households | mealie/routes/groups/controller_group_households.py:14 | get("" |  |
|  | . | GET | /api/groups/households/{household_slug} | mealie/routes/groups/controller_group_households.py::GroupHouseholdsController.get_one_household | mealie/routes/groups/controller_group_households.py:21 | /{household_slug} |  |
|  | . | GET | /api/groups/self | mealie/routes/groups/controller_group_self_service.py::GroupSelfServiceController.get_logged_in_user_group | mealie/routes/groups/controller_group_self_service.py:26 | /self |  |
|  | . | GET | /api/groups/members | mealie/routes/groups/controller_group_self_service.py::GroupSelfServiceController.get_group_members | mealie/routes/groups/controller_group_self_service.py:31 | /members |  |
|  | . | GET | /api/groups/members/{username_or_id} | mealie/routes/groups/controller_group_self_service.py::GroupSelfServiceController.get_group_member | mealie/routes/groups/controller_group_self_service.py:38 | /members/{username_or_id} |  |
|  | . | GET | /api/groups/preferences | mealie/routes/groups/controller_group_self_service.py::GroupSelfServiceController.get_group_preferences | mealie/routes/groups/controller_group_self_service.py:54 | /preferences |  |
|  | . | PUT | /api/groups/preferences | mealie/routes/groups/controller_group_self_service.py::GroupSelfServiceController.update_group_preferences | mealie/routes/groups/controller_group_self_service.py:58 | /preferences |  |
|  | . | GET | /api/groups/storage | mealie/routes/groups/controller_group_self_service.py::GroupSelfServiceController.get_storage | mealie/routes/groups/controller_group_self_service.py:62 | /storage |  |
|  | . | POST | /api/groups/migrations | mealie/routes/groups/controller_migrations.py::GroupMigrationController.start_data_migration | mealie/routes/groups/controller_migrations.py:30 | post("" |  |
|  | . | GET | /api/groups/reports | mealie/routes/groups/controller_group_reports.py::GroupReportsController.get_all | mealie/routes/groups/controller_group_reports.py:35 | get("" |  |
|  | . | GET | /api/groups/reports/{item_id} | mealie/routes/groups/controller_group_reports.py::GroupReportsController.get_one | mealie/routes/groups/controller_group_reports.py:39 | /{item_id} |  |
|  | . | DELETE | /api/groups/reports/{item_id} | mealie/routes/groups/controller_group_reports.py::GroupReportsController.delete_one | mealie/routes/groups/controller_group_reports.py:43 | /{item_id} |  |
|  | . | GET | /api/groups/labels | mealie/routes/groups/controller_labels.py::MultiPurposeLabelsController.get_all | mealie/routes/groups/controller_labels.py:45 | get("" |  |
|  | . | POST | /api/groups/labels | mealie/routes/groups/controller_labels.py::MultiPurposeLabelsController.create_one | mealie/routes/groups/controller_labels.py:56 | post("" |  |
|  | . | GET | /api/groups/labels/empty | mealie/routes/groups/controller_labels.py::MultiPurposeLabelsController.get_all_empty | mealie/routes/groups/controller_labels.py:72 | /empty |  |
|  | . | POST | /api/groups/labels/merge | mealie/routes/groups/controller_labels.py::MultiPurposeLabelsController.merge_labels | mealie/routes/groups/controller_labels.py:77 | /merge |  |
|  | . | GET | /api/groups/labels/{item_id} | mealie/routes/groups/controller_labels.py::MultiPurposeLabelsController.get_one | mealie/routes/groups/controller_labels.py:90 | /{item_id} |  |
|  | . | PUT | /api/groups/labels/{item_id} | mealie/routes/groups/controller_labels.py::MultiPurposeLabelsController.update_one | mealie/routes/groups/controller_labels.py:94 | /{item_id} |  |
|  | . | DELETE | /api/groups/labels/{item_id} | mealie/routes/groups/controller_labels.py::MultiPurposeLabelsController.delete_one | mealie/routes/groups/controller_labels.py:106 | /{item_id} |  |
|  | . | POST | /api/groups/seeders/foods | mealie/routes/groups/controller_seeder.py::DataSeederController.seed_foods | mealie/routes/groups/controller_seeder.py:29 | /foods |  |
|  | . | POST | /api/groups/seeders/units | mealie/routes/groups/controller_seeder.py::DataSeederController.seed_units | mealie/routes/groups/controller_seeder.py:33 | /units |  |
|  | . | GET | /api/recipes/exports | mealie/routes/recipe/exports.py::RecipeExportController.get_recipe_formats_and_templates | mealie/routes/recipe/exports.py:23 | /exports |  |
|  | . | GET | /api/recipes/{slug}/exports | mealie/routes/recipe/exports.py::RecipeExportController.get_recipe_as_format | mealie/routes/recipe/exports.py:27 | /{slug}/exports |  |
|  | . | GET | /api/recipes/{slug}/exports/pdf | mealie/routes/recipe/exports.py::RecipeExportController.get_recipe_as_pdf | mealie/routes/recipe/exports.py:41 | /{slug}/exports/pdf |  |
|  | . | POST | /api/recipes/test-scrape-url | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.test_parse_recipe_url | mealie/routes/recipe/recipe_crud_routes.py:188 | /test-scrape-url |  |
|  | . | POST | /api/recipes/create/html-or-json | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.create_recipe_from_html_or_json | mealie/routes/recipe/recipe_crud_routes.py:214 | /create/html-or-json |  |
|  | . | POST | /api/recipes/create/html-or-json/stream | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.create_recipe_from_html_or_json_stream | mealie/routes/recipe/recipe_crud_routes.py:232 | /create/html-or-json/stream |  |
|  | . | POST | /api/recipes/create/url | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.parse_recipe_url | mealie/routes/recipe/recipe_crud_routes.py:246 | /create/url |  |
|  | . | POST | /api/recipes/create/url/stream | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.parse_recipe_url_stream | mealie/routes/recipe/recipe_crud_routes.py:259 | /create/url/stream |  |
|  | . | POST | /api/recipes/create/ai | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.create_recipe_with_ai | mealie/routes/recipe/recipe_crud_routes.py:440 | /create/ai |  |
|  | . | POST | /api/recipes/create/ai/stream | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.create_recipe_with_ai_stream | mealie/routes/recipe/recipe_crud_routes.py:469 | /create/ai/stream |  |
|  | . | POST | /api/recipes/create/url/bulk | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.parse_recipe_url_bulk | mealie/routes/recipe/recipe_crud_routes.py:511 | /create/url/bulk |  |
|  | . | POST | /api/recipes/create/zip | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.create_recipe_from_zip | mealie/routes/recipe/recipe_crud_routes.py:530 | /create/zip |  |
|  | . | POST | /api/recipes/create/image | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.create_recipe_from_image | mealie/routes/recipe/recipe_crud_routes.py:550 | /create/image |  |
|  | . | GET | /api/recipes | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.get_all | mealie/routes/recipe/recipe_crud_routes.py:574 | get("" |  |
|  | . | GET | /api/recipes/suggestions | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.suggest_recipes | mealie/routes/recipe/recipe_crud_routes.py:631 | /suggestions |  |
|  | . | GET | /api/recipes/{slug} | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.get_one | mealie/routes/recipe/recipe_crud_routes.py:649 | /{slug} |  |
|  | . | POST | /api/recipes | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.create_one | mealie/routes/recipe/recipe_crud_routes.py:660 | post("" |  |
|  | . | POST | /api/recipes/{slug}/duplicate | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.duplicate_one | mealie/routes/recipe/recipe_crud_routes.py:684 | /{slug}/duplicate |  |
|  | . | PUT | /api/recipes/{slug} | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.update_one | mealie/routes/recipe/recipe_crud_routes.py:706 | /{slug} |  |
|  | . | PUT | /api/recipes | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.update_many | mealie/routes/recipe/recipe_crud_routes.py:729 | put("" |  |
|  | . | PATCH | /api/recipes/{slug} | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.patch_one | mealie/routes/recipe/recipe_crud_routes.py:754 | /{slug} |  |
|  | . | PATCH | /api/recipes | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.patch_many | mealie/routes/recipe/recipe_crud_routes.py:777 | patch("" |  |
|  | . | PATCH | /api/recipes/{slug}/last-made | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.update_last_made | mealie/routes/recipe/recipe_crud_routes.py:802 | /{slug}/last-made |  |
|  | . | DELETE | /api/recipes/{slug} | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.delete_one | mealie/routes/recipe/recipe_crud_routes.py:826 | /{slug} |  |
|  | . | POST | /api/recipes/{slug}/image | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.scrape_image_url | mealie/routes/recipe/recipe_crud_routes.py:848 | /{slug}/image |  |
|  | . | PUT | /api/recipes/{slug}/image | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.update_recipe_image | mealie/routes/recipe/recipe_crud_routes.py:879 | /{slug}/image |  |
|  | . | DELETE | /api/recipes/{slug}/image | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.delete_recipe_image | mealie/routes/recipe/recipe_crud_routes.py:904 | /{slug}/image |  |
|  | . | POST | /api/recipes/{slug}/assets | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.upload_recipe_asset | mealie/routes/recipe/recipe_crud_routes.py:966 | /{slug}/assets |  |
|  | . | POST | /api/recipes/{slug}/assets/url | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.create_recipe_asset_from_url | mealie/routes/recipe/recipe_crud_routes.py:978 | /{slug}/assets/url |  |
|  | . | GET | /api/recipes/{slug}/comments | mealie/routes/recipe/comments.py::RecipeCommentsController.get_recipe_comments | mealie/routes/recipe/comments.py:10 | /{slug}/comments |  |
|  | . | POST | /api/recipes/bulk-actions/tag | mealie/routes/recipe/bulk_actions.py::RecipeBulkActionsController.bulk_tag_recipes | mealie/routes/recipe/bulk_actions.py:52 | /tag |  |
|  | . | POST | /api/recipes/bulk-actions/settings | mealie/routes/recipe/bulk_actions.py::RecipeBulkActionsController.bulk_settings_recipes | mealie/routes/recipe/bulk_actions.py:58 | /settings |  |
|  | . | POST | /api/recipes/bulk-actions/categorize | mealie/routes/recipe/bulk_actions.py::RecipeBulkActionsController.bulk_categorize_recipes | mealie/routes/recipe/bulk_actions.py:64 | /categorize |  |
|  | . | POST | /api/recipes/bulk-actions/delete | mealie/routes/recipe/bulk_actions.py::RecipeBulkActionsController.bulk_delete_recipes | mealie/routes/recipe/bulk_actions.py:70 | /delete |  |
|  | . | POST | /api/recipes/bulk-actions/export | mealie/routes/recipe/bulk_actions.py::RecipeBulkActionsController.bulk_export_recipes | mealie/routes/recipe/bulk_actions.py:79 | /export |  |
|  | . | GET | /api/recipes/bulk-actions/export/{export_id}/download | mealie/routes/recipe/bulk_actions.py::RecipeBulkActionsController.get_exported_data_token | mealie/routes/recipe/bulk_actions.py:84 | /export/{export_id}/download |  |
|  | . | GET | /api/recipes/bulk-actions/export | mealie/routes/recipe/bulk_actions.py::RecipeBulkActionsController.get_exported_data | mealie/routes/recipe/bulk_actions.py:95 | /export |  |
|  | . | DELETE | /api/recipes/bulk-actions/export/purge | mealie/routes/recipe/bulk_actions.py::RecipeBulkActionsController.purge_export_data | mealie/routes/recipe/bulk_actions.py:99 | /export/purge |  |
|  | . | GET | /api/recipes/shared/{token_id} | mealie/routes/recipe/shared_routes.py::get_shared_recipe | mealie/routes/recipe/shared_routes.py:22 | /shared/{token_id} |  |
|  | . | GET | /api/recipes/shared/{token_id}/zip | mealie/routes/recipe/shared_routes.py::get_shared_recipe_as_zip | mealie/routes/recipe/shared_routes.py:42 | /shared/{token_id}/zip |  |
|  | . | GET | /api/recipes/timeline/events | mealie/routes/recipe/timeline_events.py::RecipeTimelineEventsController.get_all | mealie/routes/recipe/timeline_events.py:75 | get("" |  |
|  | . | POST | /api/recipes/timeline/events | mealie/routes/recipe/timeline_events.py::RecipeTimelineEventsController.create_one | mealie/routes/recipe/timeline_events.py:88 | post("" |  |
|  | . | GET | /api/recipes/timeline/events/{item_id} | mealie/routes/recipe/timeline_events.py::RecipeTimelineEventsController.get_one | mealie/routes/recipe/timeline_events.py:115 | /{item_id} |  |
|  | . | PUT | /api/recipes/timeline/events/{item_id} | mealie/routes/recipe/timeline_events.py::RecipeTimelineEventsController.update_one | mealie/routes/recipe/timeline_events.py:121 | /{item_id} |  |
|  | . | DELETE | /api/recipes/timeline/events/{item_id} | mealie/routes/recipe/timeline_events.py::RecipeTimelineEventsController.delete_one | mealie/routes/recipe/timeline_events.py:146 | /{item_id} |  |
|  | . | PUT | /api/recipes/timeline/events/{item_id}/image | mealie/routes/recipe/timeline_events.py::RecipeTimelineEventsController.update_event_image | mealie/routes/recipe/timeline_events.py:177 | /{item_id}/image |  |
|  | . | GET | /api/organizers/categories | mealie/routes/organizers/controller_categories.py::RecipeCategoryController.get_all | mealie/routes/organizers/controller_categories.py:38 | get("" |  |
|  | . | POST | /api/organizers/categories | mealie/routes/organizers/controller_categories.py::RecipeCategoryController.create_one | mealie/routes/organizers/controller_categories.py:50 | post("" |  |
|  | . | GET | /api/organizers/categories/empty | mealie/routes/organizers/controller_categories.py::RecipeCategoryController.get_all_empty | mealie/routes/organizers/controller_categories.py:70 | /empty |  |
|  | . | POST | /api/organizers/categories/merge | mealie/routes/organizers/controller_categories.py::RecipeCategoryController.merge_categories | mealie/routes/organizers/controller_categories.py:75 | /merge |  |
|  | . | GET | /api/organizers/categories/{item_id} | mealie/routes/organizers/controller_categories.py::RecipeCategoryController.get_one | mealie/routes/organizers/controller_categories.py:88 | /{item_id} |  |
|  | . | PUT | /api/organizers/categories/{item_id} | mealie/routes/organizers/controller_categories.py::RecipeCategoryController.update_one | mealie/routes/organizers/controller_categories.py:92 | /{item_id} |  |
|  | . | DELETE | /api/organizers/categories/{item_id} | mealie/routes/organizers/controller_categories.py::RecipeCategoryController.delete_one | mealie/routes/organizers/controller_categories.py:113 | /{item_id} |  |
|  | . | GET | /api/organizers/categories/slug/{category_slug} | mealie/routes/organizers/controller_categories.py::RecipeCategoryController.get_one_by_slug | mealie/routes/organizers/controller_categories.py:132 | /slug/{category_slug} |  |
|  | . | GET | /api/organizers/tags | mealie/routes/organizers/controller_tags.py::TagController.get_all | mealie/routes/organizers/controller_tags.py:29 | get("" |  |
|  | . | GET | /api/organizers/tags/empty | mealie/routes/organizers/controller_tags.py::TagController.get_empty_tags | mealie/routes/organizers/controller_tags.py:41 | /empty |  |
|  | . | POST | /api/organizers/tags/merge | mealie/routes/organizers/controller_tags.py::TagController.merge_tags | mealie/routes/organizers/controller_tags.py:46 | /merge |  |
|  | . | GET | /api/organizers/tags/{item_id} | mealie/routes/organizers/controller_tags.py::TagController.get_one | mealie/routes/organizers/controller_tags.py:59 | /{item_id} |  |
|  | . | POST | /api/organizers/tags | mealie/routes/organizers/controller_tags.py::TagController.create_one | mealie/routes/organizers/controller_tags.py:64 | post("" |  |
|  | . | PUT | /api/organizers/tags/{item_id} | mealie/routes/organizers/controller_tags.py::TagController.update_one | mealie/routes/organizers/controller_tags.py:85 | /{item_id} |  |
|  | . | DELETE | /api/organizers/tags/{item_id} | mealie/routes/organizers/controller_tags.py::TagController.delete_recipe_tag | mealie/routes/organizers/controller_tags.py:106 | /{item_id} |  |
|  | . | GET | /api/organizers/tags/slug/{tag_slug} | mealie/routes/organizers/controller_tags.py::TagController.get_one_by_slug | mealie/routes/organizers/controller_tags.py:127 | /slug/{tag_slug} |  |
|  | . | GET | /api/organizers/tools | mealie/routes/organizers/controller_tools.py::RecipeToolController.get_all | mealie/routes/organizers/controller_tools.py:28 | get("" |  |
|  | . | POST | /api/organizers/tools | mealie/routes/organizers/controller_tools.py::RecipeToolController.create_one | mealie/routes/organizers/controller_tools.py:39 | post("" |  |
|  | . | GET | /api/organizers/tools/empty | mealie/routes/organizers/controller_tools.py::RecipeToolController.get_all_empty | mealie/routes/organizers/controller_tools.py:44 | /empty |  |
|  | . | POST | /api/organizers/tools/merge | mealie/routes/organizers/controller_tools.py::RecipeToolController.merge_tools | mealie/routes/organizers/controller_tools.py:49 | /merge |  |
|  | . | GET | /api/organizers/tools/{item_id} | mealie/routes/organizers/controller_tools.py::RecipeToolController.get_one | mealie/routes/organizers/controller_tools.py:62 | /{item_id} |  |
|  | . | PUT | /api/organizers/tools/{item_id} | mealie/routes/organizers/controller_tools.py::RecipeToolController.update_one | mealie/routes/organizers/controller_tools.py:66 | /{item_id} |  |
|  | . | DELETE | /api/organizers/tools/{item_id} | mealie/routes/organizers/controller_tools.py::RecipeToolController.delete_one | mealie/routes/organizers/controller_tools.py:71 | /{item_id} |  |
|  | . | GET | /api/organizers/tools/slug/{tool_slug} | mealie/routes/organizers/controller_tools.py::RecipeToolController.get_one_by_slug | mealie/routes/organizers/controller_tools.py:75 | /slug/{tool_slug} |  |
|  | . | GET | /api/shared/recipes | mealie/routes/shared/__init__.py::RecipeSharedController.get_all | mealie/routes/shared/__init__.py:26 | get("" |  |
|  | . | POST | /api/shared/recipes | mealie/routes/shared/__init__.py::RecipeSharedController.create_one | mealie/routes/shared/__init__.py:33 | post("" |  |
|  | . | GET | /api/shared/recipes/{item_id} | mealie/routes/shared/__init__.py::RecipeSharedController.get_one | mealie/routes/shared/__init__.py:44 | /{item_id} |  |
|  | . | DELETE | /api/shared/recipes/{item_id} | mealie/routes/shared/__init__.py::RecipeSharedController.delete_one | mealie/routes/shared/__init__.py:48 | /{item_id} |  |
|  | . | GET | /api/comments | mealie/routes/comments/__init__.py::RecipeCommentRoutes.get_all | mealie/routes/comments/__init__.py:42 | get("" |  |
|  | . | POST | /api/comments | mealie/routes/comments/__init__.py::RecipeCommentRoutes.create_one | mealie/routes/comments/__init__.py:52 | post("" |  |
|  | . | GET | /api/comments/{item_id} | mealie/routes/comments/__init__.py::RecipeCommentRoutes.get_one | mealie/routes/comments/__init__.py:62 | /{item_id} |  |
|  | . | PUT | /api/comments/{item_id} | mealie/routes/comments/__init__.py::RecipeCommentRoutes.update_one | mealie/routes/comments/__init__.py:66 | /{item_id} |  |
|  | . | DELETE | /api/comments/{item_id} | mealie/routes/comments/__init__.py::RecipeCommentRoutes.delete_one | mealie/routes/comments/__init__.py:71 | /{item_id} |  |
|  | . | POST | /api/parser/ingredient | mealie/routes/parser/ingredient_parser.py::IngredientParserController.parse_ingredient | mealie/routes/parser/ingredient_parser.py:13 | /ingredient |  |
|  | . | POST | /api/parser/ingredients | mealie/routes/parser/ingredient_parser.py::IngredientParserController.parse_ingredients | mealie/routes/parser/ingredient_parser.py:19 | /ingredients |  |
|  | . | GET | /api/foods | mealie/routes/unit_and_foods/foods.py::IngredientFoodsController.get_all | mealie/routes/unit_and_foods/foods.py:39 | get("" |  |
|  | . | POST | /api/foods | mealie/routes/unit_and_foods/foods.py::IngredientFoodsController.create_one | mealie/routes/unit_and_foods/foods.py:50 | post("" |  |
|  | . | GET | /api/foods/empty | mealie/routes/unit_and_foods/foods.py::IngredientFoodsController.get_all_empty | mealie/routes/unit_and_foods/foods.py:55 | /empty |  |
|  | . | PUT | /api/foods/merge | mealie/routes/unit_and_foods/foods.py::IngredientFoodsController.merge_one | mealie/routes/unit_and_foods/foods.py:60 | /merge |  |
|  | . | GET | /api/foods/{item_id} | mealie/routes/unit_and_foods/foods.py::IngredientFoodsController.get_one | mealie/routes/unit_and_foods/foods.py:69 | /{item_id} |  |
|  | . | PUT | /api/foods/{item_id} | mealie/routes/unit_and_foods/foods.py::IngredientFoodsController.update_one | mealie/routes/unit_and_foods/foods.py:73 | /{item_id} |  |
|  | . | DELETE | /api/foods/{item_id} | mealie/routes/unit_and_foods/foods.py::IngredientFoodsController.delete_one | mealie/routes/unit_and_foods/foods.py:78 | /{item_id} |  |
|  | . | GET | /api/units | mealie/routes/unit_and_foods/units.py::IngredientUnitsController.get_all | mealie/routes/unit_and_foods/units.py:39 | get("" |  |
|  | . | POST | /api/units | mealie/routes/unit_and_foods/units.py::IngredientUnitsController.create_one | mealie/routes/unit_and_foods/units.py:50 | post("" |  |
|  | . | PUT | /api/units/merge | mealie/routes/unit_and_foods/units.py::IngredientUnitsController.merge_one | mealie/routes/unit_and_foods/units.py:55 | /merge |  |
|  | . | GET | /api/units/{item_id} | mealie/routes/unit_and_foods/units.py::IngredientUnitsController.get_one | mealie/routes/unit_and_foods/units.py:64 | /{item_id} |  |
|  | . | PUT | /api/units/{item_id} | mealie/routes/unit_and_foods/units.py::IngredientUnitsController.update_one | mealie/routes/unit_and_foods/units.py:68 | /{item_id} |  |
|  | . | DELETE | /api/units/{item_id} | mealie/routes/unit_and_foods/units.py::IngredientUnitsController.delete_one | mealie/routes/unit_and_foods/units.py:72 | /{item_id} |  |
|  | . | GET | /api/admin/about | mealie/routes/admin/admin_about.py::AdminAboutController.get_app_info | mealie/routes/admin/admin_about.py:13 | get("" |  |
|  | . | GET | /api/admin/about/statistics | mealie/routes/admin/admin_about.py::AdminAboutController.get_app_statistics | mealie/routes/admin/admin_about.py:42 | /statistics |  |
|  | . | GET | /api/admin/about/check | mealie/routes/admin/admin_about.py::AdminAboutController.check_app_config | mealie/routes/admin/admin_about.py:53 | /check |  |
|  | . | GET | /api/admin/users | mealie/routes/admin/admin_management_users.py::AdminUserManagementRoutes.get_all | mealie/routes/admin/admin_management_users.py:34 | get("" |  |
|  | . | POST | /api/admin/users | mealie/routes/admin/admin_management_users.py::AdminUserManagementRoutes.create_one | mealie/routes/admin/admin_management_users.py:44 | post("" |  |
|  | . | POST | /api/admin/users/unlock | mealie/routes/admin/admin_management_users.py::AdminUserManagementRoutes.unlock_users | mealie/routes/admin/admin_management_users.py:54 | /unlock |  |
|  | . | GET | /api/admin/users/{item_id} | mealie/routes/admin/admin_management_users.py::AdminUserManagementRoutes.get_one | mealie/routes/admin/admin_management_users.py:61 | /{item_id} |  |
|  | . | PUT | /api/admin/users/{item_id} | mealie/routes/admin/admin_management_users.py::AdminUserManagementRoutes.update_one | mealie/routes/admin/admin_management_users.py:65 | /{item_id} |  |
|  | . | DELETE | /api/admin/users/{item_id} | mealie/routes/admin/admin_management_users.py::AdminUserManagementRoutes.delete_one | mealie/routes/admin/admin_management_users.py:73 | /{item_id} |  |
|  | . | POST | /api/admin/users/password-reset-token | mealie/routes/admin/admin_management_users.py::AdminUserManagementRoutes.generate_token | mealie/routes/admin/admin_management_users.py:77 | /password-reset-token |  |
|  | . | GET | /api/admin/households | mealie/routes/admin/admin_management_households.py::AdminHouseholdManagementRoutes.get_all | mealie/routes/admin/admin_management_households.py:45 | get("" |  |
|  | . | POST | /api/admin/households | mealie/routes/admin/admin_management_households.py::AdminHouseholdManagementRoutes.create_one | mealie/routes/admin/admin_management_households.py:55 | post("" |  |
|  | . | GET | /api/admin/households/{item_id} | mealie/routes/admin/admin_management_households.py::AdminHouseholdManagementRoutes.get_one | mealie/routes/admin/admin_management_households.py:59 | /{item_id} |  |
|  | . | PUT | /api/admin/households/{item_id} | mealie/routes/admin/admin_management_households.py::AdminHouseholdManagementRoutes.update_one | mealie/routes/admin/admin_management_households.py:63 | /{item_id} |  |
|  | . | DELETE | /api/admin/households/{item_id} | mealie/routes/admin/admin_management_households.py::AdminHouseholdManagementRoutes.delete_one | mealie/routes/admin/admin_management_households.py:79 | /{item_id} |  |
|  | . | GET | /api/admin/groups | mealie/routes/admin/admin_management_groups.py::AdminGroupManagementRoutes.get_all | mealie/routes/admin/admin_management_groups.py:39 | get("" |  |
|  | . | POST | /api/admin/groups | mealie/routes/admin/admin_management_groups.py::AdminGroupManagementRoutes.create_one | mealie/routes/admin/admin_management_groups.py:49 | post("" |  |
|  | . | GET | /api/admin/groups/{item_id} | mealie/routes/admin/admin_management_groups.py::AdminGroupManagementRoutes.get_one | mealie/routes/admin/admin_management_groups.py:53 | /{item_id} |  |
|  | . | PUT | /api/admin/groups/{item_id} | mealie/routes/admin/admin_management_groups.py::AdminGroupManagementRoutes.update_one | mealie/routes/admin/admin_management_groups.py:57 | /{item_id} |  |
|  | . | DELETE | /api/admin/groups/{item_id} | mealie/routes/admin/admin_management_groups.py::AdminGroupManagementRoutes.delete_one | mealie/routes/admin/admin_management_groups.py:78 | /{item_id} |  |
|  | . | POST | /api/admin/groups/{group_id}/ai-providers/providers | mealie/routes/admin/admin_management_ai_providers.py::AdminGroupAIProviderController.create_ai_provider | mealie/routes/admin/admin_management_ai_providers.py:33 | /providers |  |
|  | . | GET | /api/admin/groups/{group_id}/ai-providers/providers/{provider_id} | mealie/routes/admin/admin_management_ai_providers.py::AdminGroupAIProviderController.get_ai_provider | mealie/routes/admin/admin_management_ai_providers.py:37 | /providers/{provider_id} |  |
|  | . | PUT | /api/admin/groups/{group_id}/ai-providers/providers/{provider_id} | mealie/routes/admin/admin_management_ai_providers.py::AdminGroupAIProviderController.update_ai_provider | mealie/routes/admin/admin_management_ai_providers.py:41 | /providers/{provider_id} |  |
|  | . | DELETE | /api/admin/groups/{group_id}/ai-providers/providers/{provider_id} | mealie/routes/admin/admin_management_ai_providers.py::AdminGroupAIProviderController.delete_ai_provider | mealie/routes/admin/admin_management_ai_providers.py:45 | /providers/{provider_id} |  |
|  | . | GET | /api/admin/groups/{group_id}/ai-providers/prompts | mealie/routes/admin/admin_management_ai_providers.py::AdminGroupAIProviderController.get_ai_prompts | mealie/routes/admin/admin_management_ai_providers.py:52 | /prompts |  |
|  | . | PUT | /api/admin/groups/{group_id}/ai-providers/prompts/{prompt_name} | mealie/routes/admin/admin_management_ai_providers.py::AdminGroupAIProviderController.update_ai_prompt | mealie/routes/admin/admin_management_ai_providers.py:56 | /prompts/{prompt_name} |  |
|  | . | DELETE | /api/admin/groups/{group_id}/ai-providers/prompts/{prompt_name} | mealie/routes/admin/admin_management_ai_providers.py::AdminGroupAIProviderController.delete_ai_prompt | mealie/routes/admin/admin_management_ai_providers.py:61 | /prompts/{prompt_name} |  |
|  | . | GET | /api/admin/email | mealie/routes/admin/admin_email.py::AdminEmailController.check_email_config | mealie/routes/admin/admin_email.py:14 | get("" |  |
|  | . | POST | /api/admin/email | mealie/routes/admin/admin_email.py::AdminEmailController.send_test_email | mealie/routes/admin/admin_email.py:19 | post("" |  |
|  | . | GET | /api/admin/backups | mealie/routes/admin/admin_backups.py::AdminBackupController.get_all | mealie/routes/admin/admin_backups.py:29 | get("" |  |
|  | . | POST | /api/admin/backups | mealie/routes/admin/admin_backups.py::AdminBackupController.create_one | mealie/routes/admin/admin_backups.py:44 | post("" |  |
|  | . | GET | /api/admin/backups/{file_name} | mealie/routes/admin/admin_backups.py::AdminBackupController.get_one | mealie/routes/admin/admin_backups.py:58 | /{file_name} |  |
|  | . | DELETE | /api/admin/backups/{file_name} | mealie/routes/admin/admin_backups.py::AdminBackupController.delete_one | mealie/routes/admin/admin_backups.py:68 | /{file_name} |  |
|  | . | POST | /api/admin/backups/upload | mealie/routes/admin/admin_backups.py::AdminBackupController.upload_one | mealie/routes/admin/admin_backups.py:81 | /upload |  |
|  | . | POST | /api/admin/backups/{file_name}/restore | mealie/routes/admin/admin_backups.py::AdminBackupController.import_one | mealie/routes/admin/admin_backups.py:105 | /{file_name}/restore |  |
|  | . | GET | /api/admin/maintenance | mealie/routes/admin/admin_maintenance.py::AdminMaintenanceController.get_maintenance_summary | mealie/routes/admin/admin_maintenance.py:67 | get("" |  |
|  | . | GET | /api/admin/maintenance/storage | mealie/routes/admin/admin_maintenance.py::AdminMaintenanceController.get_storage_details | mealie/routes/admin/admin_maintenance.py:79 | /storage |  |
|  | . | POST | /api/admin/maintenance/clean/images | mealie/routes/admin/admin_maintenance.py::AdminMaintenanceController.clean_images | mealie/routes/admin/admin_maintenance.py:89 | /clean/images |  |
|  | . | POST | /api/admin/maintenance/clean/temp | mealie/routes/admin/admin_maintenance.py::AdminMaintenanceController.clean_temp | mealie/routes/admin/admin_maintenance.py:100 | /clean/temp |  |
|  | . | POST | /api/admin/maintenance/clean/recipe-folders | mealie/routes/admin/admin_maintenance.py::AdminMaintenanceController.clean_recipe_folders | mealie/routes/admin/admin_maintenance.py:112 | /clean/recipe-folders |  |
|  | . | POST | /api/admin/debug/openai/{provider_id} | mealie/routes/admin/admin_debug.py::AdminDebugController.debug_openai | mealie/routes/admin/admin_debug.py:17 | /openai/{provider_id} |  |
|  | . | GET | /api/validators/user/name | mealie/routes/validators/validators.py::validate_user | mealie/routes/validators/validators.py:16 | /user/name |  |
|  | . | GET | /api/validators/user/email | mealie/routes/validators/validators.py::validate_user_email | mealie/routes/validators/validators.py:28 | /user/email |  |
|  | . | GET | /api/validators/group | mealie/routes/validators/validators.py::validate_group | mealie/routes/validators/validators.py:46 | /group |  |
|  | . | GET | /api/validators/household | mealie/routes/validators/validators.py::validate_household | mealie/routes/validators/validators.py:54 | /household |  |
|  | . | GET | /api/validators/recipe | mealie/routes/validators/validators.py::validate_recipe | mealie/routes/validators/validators.py:62 | /recipe |  |
|  | . | GET | /api/explore/groups/{group_slug}/foods | mealie/routes/explore/controller_public_foods.py::PublicFoodsController.get_all | mealie/routes/explore/controller_public_foods.py:19 | get("" |  |
|  | . | GET | /api/explore/groups/{group_slug}/foods/{item_id} | mealie/routes/explore/controller_public_foods.py::PublicFoodsController.get_one | mealie/routes/explore/controller_public_foods.py:34 | /{item_id} |  |
|  | . | GET | /api/explore/groups/{group_slug}/households | mealie/routes/explore/controller_public_households.py::PublicHouseholdsController.get_all | mealie/routes/explore/controller_public_households.py:19 | get("" |  |
|  | . | GET | /api/explore/groups/{group_slug}/households/{household_slug} | mealie/routes/explore/controller_public_households.py::PublicHouseholdsController.get_household | mealie/routes/explore/controller_public_households.py:29 | /{household_slug} |  |
|  | . | GET | /api/explore/groups/{group_slug}/organizers/categories | mealie/routes/explore/controller_public_organizers.py::PublicCategoriesController.get_all | mealie/routes/explore/controller_public_organizers.py:22 | get("" |  |
|  | . | GET | /api/explore/groups/{group_slug}/organizers/categories/{item_id} | mealie/routes/explore/controller_public_organizers.py::PublicCategoriesController.get_one | mealie/routes/explore/controller_public_organizers.py:37 | /{item_id} |  |
|  | . | GET | /api/explore/groups/{group_slug}/organizers/tags | mealie/routes/explore/controller_public_organizers.py::PublicTagsController.get_all | mealie/routes/explore/controller_public_organizers.py:52 | get("" |  |
|  | . | GET | /api/explore/groups/{group_slug}/organizers/tags/{item_id} | mealie/routes/explore/controller_public_organizers.py::PublicTagsController.get_one | mealie/routes/explore/controller_public_organizers.py:67 | /{item_id} |  |
|  | . | GET | /api/explore/groups/{group_slug}/organizers/tools | mealie/routes/explore/controller_public_organizers.py::PublicToolsController.get_all | mealie/routes/explore/controller_public_organizers.py:82 | get("" |  |
|  | . | GET | /api/explore/groups/{group_slug}/organizers/tools/{item_id} | mealie/routes/explore/controller_public_organizers.py::PublicToolsController.get_one | mealie/routes/explore/controller_public_organizers.py:97 | /{item_id} |  |
|  | . | GET | /api/explore/groups/{group_slug}/cookbooks | mealie/routes/explore/controller_public_cookbooks.py::PublicCookbooksController.get_all | mealie/routes/explore/controller_public_cookbooks.py:22 | get("" |  |
|  | . | GET | /api/explore/groups/{group_slug}/cookbooks/{item_id} | mealie/routes/explore/controller_public_cookbooks.py::PublicCookbooksController.get_one | mealie/routes/explore/controller_public_cookbooks.py:38 | /{item_id} |  |
|  | . | GET | /api/explore/groups/{group_slug}/recipes | mealie/routes/explore/controller_public_recipes.py::PublicRecipesController.get_all | mealie/routes/explore/controller_public_recipes.py:35 | get("" |  |
|  | . | GET | /api/explore/groups/{group_slug}/recipes/suggestions | mealie/routes/explore/controller_public_recipes.py::PublicRecipesController.suggest_recipes | mealie/routes/explore/controller_public_recipes.py:92 | /suggestions |  |
|  | . | GET | /api/explore/groups/{group_slug}/recipes/{recipe_slug} | mealie/routes/explore/controller_public_recipes.py::PublicRecipesController.get_recipe | mealie/routes/explore/controller_public_recipes.py:108 | /{recipe_slug} |  |
|  | . | GET | /api/media/recipes/{recipe_id}/images/{file_name} | mealie/routes/media/media_recipe.py::get_recipe_img | mealie/routes/media/media_recipe.py:20 | /{recipe_id}/images/{file_name} |  |
|  | . | GET | /api/media/recipes/{recipe_id}/images/timeline/{timeline_event_id}/{file_name} | mealie/routes/media/media_recipe.py::get_recipe_timeline_event_img | mealie/routes/media/media_recipe.py:34 | /{recipe_id}/images/timeline/{timeline_event_id}/{file_name} |  |
|  | . | GET | /api/media/recipes/{recipe_id}/assets/{file_name} | mealie/routes/media/media_recipe.py::get_recipe_asset | mealie/routes/media/media_recipe.py:52 | /{recipe_id}/assets/{file_name} |  |
|  | . | GET | /api/media/users/{user_id}/{file_name} | mealie/routes/media/media_user.py::get_user_image | mealie/routes/media/media_user.py:11 | /{user_id}/{file_name} |  |
|  | . | GET | /api/media/docker/validate.txt | mealie/routes/media/__init__.py::get_validation_text | mealie/routes/media/__init__.py:14 | /docker/validate.txt |  |
|  | . | GET | /api/utils/download | mealie/routes/utility_routes.py::download_file | mealie/routes/utility_routes.py:12 | /download |  |
|  | . | GET | /g/{group_slug}/r/{recipe_slug} | mealie/routes/spa/__init__.py::serve_recipe_with_meta | mealie/routes/spa/__init__.py:281 |  | PRODUCTION and not TESTING |
|  | . | GET | /g/{group_slug}/shared/r/{token_id} | mealie/routes/spa/__init__.py::serve_shared_recipe_with_meta | mealie/routes/spa/__init__.py:282 |  | PRODUCTION and not TESTING |
|  | . | GET | /manifest.webmanifest | mealie/routes/spa/manifest.py::serve_manifest | mealie/routes/spa/__init__.py:283 |  | PRODUCTION and not TESTING |
| static mount | . | GET | /* | mealie/routes/spa/__init__.py::SPAStaticFiles | mealie/routes/spa/__init__.py:284 |  | PRODUCTION and not TESTING |
| generated by the framework | . | GET | /docs | mealie/core/settings/settings.py::DOCS_URL | mealie/core/settings/settings.py:302 |  | API_DOCS |
| dev proxy | frontend | * | /api/** | frontend/server/api/[...].ts | frontend/server/api/[...].ts:3 | defineEventHandler |  |
| dev proxy | frontend | * | /docs | frontend/server/routes/docs.ts | frontend/server/routes/docs.ts:3 | defineEventHandler |  |
| dev proxy | frontend | * | /openapi.json | frontend/server/routes/openapi.json.ts | frontend/server/routes/openapi.json.ts:3 | defineEventHandler |  |

### page

| kind | module | path | template | middleware |
| --- | --- | --- | --- | --- |
|  | frontend | / | frontend/app/pages/index.vue |  |
|  | frontend | /login | frontend/app/pages/login.vue |  |
|  | frontend | /register | frontend/app/pages/register/index.vue |  |
|  | frontend | /forgot-password | frontend/app/pages/forgot-password.vue |  |
|  | frontend | /reset-password | frontend/app/pages/reset-password.vue |  |
| parent | frontend | /admin | frontend/app/pages/admin.vue | frontend/app/middleware/auth.ts, frontend/app/middleware/admin-only.ts |
|  | frontend | /admin/backups | frontend/app/pages/admin/backups.vue |  |
|  | frontend | /admin/debug/ai-providers | frontend/app/pages/admin/debug/ai-providers.vue |  |
|  | frontend | /admin/debug/parser | frontend/app/pages/admin/debug/parser.vue |  |
|  | frontend | /admin/maintenance | frontend/app/pages/admin/maintenance/index.vue |  |
|  | frontend | /admin/manage/groups | frontend/app/pages/admin/manage/groups/index.vue |  |
|  | frontend | /admin/manage/groups/:id | frontend/app/pages/admin/manage/groups/[id].vue |  |
|  | frontend | /admin/manage/households | frontend/app/pages/admin/manage/households/index.vue |  |
|  | frontend | /admin/manage/households/:id | frontend/app/pages/admin/manage/households/[id].vue |  |
|  | frontend | /admin/manage/users | frontend/app/pages/admin/manage/users/index.vue |  |
|  | frontend | /admin/manage/users/create | frontend/app/pages/admin/manage/users/create.vue |  |
|  | frontend | /admin/manage/users/:id | frontend/app/pages/admin/manage/users/[id].vue |  |
|  | frontend | /admin/setup | frontend/app/pages/admin/setup.vue | frontend/app/middleware/admin-only.ts |
|  | frontend | /admin/site-settings | frontend/app/pages/admin/site-settings.vue |  |
|  | frontend | /g/:groupSlug | frontend/app/pages/g/[groupSlug]/index.vue |  |
|  | frontend | /g/:groupSlug/cookbooks | frontend/app/pages/g/[groupSlug]/cookbooks/index.vue | frontend/app/middleware/auth.ts, frontend/app/middleware/group-only.ts |
|  | frontend | /g/:groupSlug/cookbooks/:slug | frontend/app/pages/g/[groupSlug]/cookbooks/[slug].vue |  |
|  | frontend | /g/:groupSlug/r/:slug | frontend/app/pages/g/[groupSlug]/r/[slug]/index.vue |  |
| parent | frontend | /g/:groupSlug/r/create | frontend/app/pages/g/[groupSlug]/r/create.vue | frontend/app/middleware/auth.ts, frontend/app/middleware/group-only.ts |
| index of the parent | frontend | /g/:groupSlug/r/create | frontend/app/pages/g/[groupSlug]/r/create/index.vue |  |
|  | frontend | /g/:groupSlug/r/create/ai | frontend/app/pages/g/[groupSlug]/r/create/ai.vue |  |
|  | frontend | /g/:groupSlug/r/create/bulk | frontend/app/pages/g/[groupSlug]/r/create/bulk.vue |  |
|  | frontend | /g/:groupSlug/r/create/debug | frontend/app/pages/g/[groupSlug]/r/create/debug.vue |  |
|  | frontend | /g/:groupSlug/r/create/html | frontend/app/pages/g/[groupSlug]/r/create/html.vue |  |
| redirect to the AI importer | frontend | /g/:groupSlug/r/create/image | frontend/app/pages/g/[groupSlug]/r/create/image.vue |  |
|  | frontend | /g/:groupSlug/r/create/new | frontend/app/pages/g/[groupSlug]/r/create/new.vue |  |
|  | frontend | /g/:groupSlug/r/create/url | frontend/app/pages/g/[groupSlug]/r/create/url.vue |  |
|  | frontend | /g/:groupSlug/r/create/zip | frontend/app/pages/g/[groupSlug]/r/create/zip.vue |  |
|  | frontend | /g/:groupSlug/recipes/categories | frontend/app/pages/g/[groupSlug]/recipes/categories/index.vue | frontend/app/middleware/auth.ts, frontend/app/middleware/group-only.ts |
|  | frontend | /g/:groupSlug/recipes/finder | frontend/app/pages/g/[groupSlug]/recipes/finder/index.vue |  |
|  | frontend | /g/:groupSlug/recipes/tags | frontend/app/pages/g/[groupSlug]/recipes/tags/index.vue | frontend/app/middleware/auth.ts, frontend/app/middleware/group-only.ts |
|  | frontend | /g/:groupSlug/recipes/timeline | frontend/app/pages/g/[groupSlug]/recipes/timeline.vue | frontend/app/middleware/auth.ts, frontend/app/middleware/group-only.ts |
|  | frontend | /g/:groupSlug/recipes/tools | frontend/app/pages/g/[groupSlug]/recipes/tools/index.vue | frontend/app/middleware/auth.ts, frontend/app/middleware/group-only.ts |
|  | frontend | /g/:groupSlug/shared/r/:id | frontend/app/pages/g/[groupSlug]/shared/r/[id].vue |  |
|  | frontend | /group | frontend/app/pages/group/index.vue | frontend/app/middleware/auth.ts, frontend/app/middleware/can-manage-only.ts |
| parent | frontend | /group/data | frontend/app/pages/group/data.vue | frontend/app/middleware/auth.ts, frontend/app/middleware/can-organize-only.ts |
| index of the parent | frontend | /group/data | frontend/app/pages/group/data/index.vue |  |
|  | frontend | /group/data/categories | frontend/app/pages/group/data/categories.vue |  |
|  | frontend | /group/data/foods | frontend/app/pages/group/data/foods.vue |  |
|  | frontend | /group/data/labels | frontend/app/pages/group/data/labels.vue |  |
|  | frontend | /group/data/recipe-actions | frontend/app/pages/group/data/recipe-actions.vue |  |
|  | frontend | /group/data/recipes | frontend/app/pages/group/data/recipes.vue |  |
|  | frontend | /group/data/tags | frontend/app/pages/group/data/tags.vue |  |
|  | frontend | /group/data/tools | frontend/app/pages/group/data/tools.vue |  |
|  | frontend | /group/data/units | frontend/app/pages/group/data/units.vue |  |
|  | frontend | /group/migrations | frontend/app/pages/group/migrations.vue | frontend/app/middleware/auth.ts, frontend/app/middleware/advanced-only.ts |
|  | frontend | /group/reports/:id | frontend/app/pages/group/reports/[id].vue | frontend/app/middleware/auth.ts |
|  | frontend | /household | frontend/app/pages/household/index.vue | frontend/app/middleware/auth.ts, frontend/app/middleware/can-manage-household-only.ts |
| parent | frontend | /household/mealplan/planner | frontend/app/pages/household/mealplan/planner.vue | frontend/app/middleware/auth.ts |
|  | frontend | /household/mealplan/planner/edit | frontend/app/pages/household/mealplan/planner/edit.vue |  |
|  | frontend | /household/mealplan/planner/view | frontend/app/pages/household/mealplan/planner/view.vue |  |
|  | frontend | /household/mealplan/settings | frontend/app/pages/household/mealplan/settings.vue | frontend/app/middleware/auth.ts |
|  | frontend | /household/members | frontend/app/pages/household/members.vue | frontend/app/middleware/auth.ts |
|  | frontend | /household/notifiers | frontend/app/pages/household/notifiers.vue | frontend/app/middleware/auth.ts, frontend/app/middleware/advanced-only.ts, frontend/app/middleware/can-manage-household-only.ts |
|  | frontend | /household/webhooks | frontend/app/pages/household/webhooks.vue | frontend/app/middleware/auth.ts, frontend/app/middleware/advanced-only.ts, frontend/app/middleware/can-manage-household-only.ts |
|  | frontend | /shopping-lists | frontend/app/pages/shopping-lists/index.vue | frontend/app/middleware/auth.ts |
|  | frontend | /shopping-lists/:id | frontend/app/pages/shopping-lists/[id].vue | frontend/app/middleware/auth.ts |
|  | frontend | /user/:id/favorites | frontend/app/pages/user/[id]/favorites.vue | frontend/app/middleware/auth.ts |
|  | frontend | /user/profile | frontend/app/pages/user/profile/index.vue | frontend/app/middleware/auth.ts |
|  | frontend | /user/profile/api-tokens | frontend/app/pages/user/profile/api-tokens.vue | frontend/app/middleware/auth.ts, frontend/app/middleware/advanced-only.ts |
|  | frontend | /user/profile/edit | frontend/app/pages/user/profile/edit.vue | frontend/app/middleware/auth.ts |

### action

None.

### hook

| kind | module | handler | at |
| --- | --- | --- | --- |
| lifespan | . | mealie/app.py::lifespan_fn | mealie/app.py:111 |
| middleware | . | mealie/middleware/body_size_limit.py::BodySizeLimitMiddleware | mealie/app.py:118 |
| middleware | . | mealie/middleware/locale_context.py::LocaleContextMiddleware | mealie/app.py:117 |
| middleware of the framework (sessions) | . |  | mealie/app.py:116 |
| middleware of the framework (gzip) | . |  | mealie/app.py:115 |
| middleware of the framework (CORS, not in production) | . |  | mealie/app.py:124 |
| exception handler | . | mealie/routes/handlers.py::register_debug_handler | mealie/app.py:131 |
| global route middleware | frontend | frontend/app/middleware/pwa-share-target-redirect.global.ts | frontend/app/middleware/pwa-share-target-redirect.global.ts:1 |
| named route middleware | frontend | frontend/app/middleware/auth.ts | frontend/app/middleware/auth.ts:1 |
| named route middleware | frontend | frontend/app/middleware/admin-only.ts | frontend/app/middleware/admin-only.ts:1 |
| named route middleware | frontend | frontend/app/middleware/advanced-only.ts | frontend/app/middleware/advanced-only.ts:1 |
| named route middleware | frontend | frontend/app/middleware/can-manage-household-only.ts | frontend/app/middleware/can-manage-household-only.ts:1 |
| named route middleware | frontend | frontend/app/middleware/can-manage-only.ts | frontend/app/middleware/can-manage-only.ts:1 |
| named route middleware | frontend | frontend/app/middleware/can-organize-only.ts | frontend/app/middleware/can-organize-only.ts:1 |
| named route middleware | frontend | frontend/app/middleware/group-only.ts | frontend/app/middleware/group-only.ts:1 |
| plugin | frontend | frontend/app/plugins/app-info.client.ts | frontend/app/plugins/app-info.client.ts:4 |
| plugin | frontend | frontend/app/plugins/axios.ts | frontend/app/plugins/axios.ts:70 |
| plugin | frontend | frontend/app/plugins/dark-mode.client.ts | frontend/app/plugins/dark-mode.client.ts:3 |
| plugin | frontend | frontend/app/plugins/globals.ts | frontend/app/plugins/globals.ts:3 |
| plugin | frontend | frontend/app/plugins/init-auth.client.ts | frontend/app/plugins/init-auth.client.ts:1 |
| plugin | frontend | frontend/app/plugins/no-autofill.client.ts | frontend/app/plugins/no-autofill.client.ts:63 |
| plugin | frontend | frontend/app/plugins/theme.ts | frontend/app/plugins/theme.ts:33 |

### main

| module | declared_in | what | handler | at |
| --- | --- | --- | --- | --- |
| . | pyproject.toml | console script mealie, the production server | mealie/main.py::main | mealie/main.py:55 |
| . |  | development server with reload | mealie/app.py::main | mealie/app.py:175 |
| . |  | migrations and first data, also called by the lifespan | mealie/db/init_db.py::main | mealie/db/init_db.py:89 |
| . |  |  | mealie/scripts/change_password.py::main | mealie/scripts/change_password.py:11 |
| . |  |  | mealie/scripts/make_admin.py::main | mealie/scripts/make_admin.py:8 |
| . |  |  | mealie/scripts/reset_locked_users.py::main | mealie/scripts/reset_locked_users.py:7 |
| . |  |  | mealie/scripts/reprocess_images.py::main | mealie/scripts/reprocess_images.py:159 |
| . |  |  | dev/code-generation/main.py::main | dev/code-generation/main.py:16 |
| . |  | entry point of the image | docker/entry.sh | docker/entry.sh:95 |
| . |  | Alembic environment, 60 and more revisions in mealie/alembic/versions | mealie/alembic/env.py::run_migrations_online | mealie/alembic/env.py:93 |

### scheduled

| module | schedule | handler | at |
| --- | --- | --- | --- |
| . | daily at DAILY_SCHEDULE_TIME | mealie/services/scheduler/tasks/purge_expired_share_tokens.py::purge_expired_tokens | mealie/app.py:136 |
| . | daily at DAILY_SCHEDULE_TIME | mealie/services/scheduler/tasks/purge_registration.py::purge_group_registration | mealie/app.py:137 |
| . | daily at DAILY_SCHEDULE_TIME | mealie/services/scheduler/tasks/purge_password_reset.py::purge_password_reset_tokens | mealie/app.py:138 |
| . | daily at DAILY_SCHEDULE_TIME | mealie/services/scheduler/tasks/purge_group_exports.py::purge_group_data_exports | mealie/app.py:139 |
| . | daily at DAILY_SCHEDULE_TIME | mealie/services/scheduler/tasks/create_timeline_events.py::create_mealplan_timeline_events | mealie/app.py:140 |
| . | daily at DAILY_SCHEDULE_TIME | mealie/services/scheduler/tasks/delete_old_checked_shopping_list_items.py::delete_old_checked_list_items | mealie/app.py:141 |
| . | every 5 minutes | mealie/services/scheduler/tasks/post_webhooks.py::post_group_webhooks | mealie/app.py:145 |
| . | every hour | mealie/services/scheduler/tasks/reset_locked_users.py::locked_user_reset | mealie/app.py:149 |
|  | 0 2 * * 0 | .github/workflows/locale-sync.yml | .github/workflows/locale-sync.yml:6 |
|  | 0 7 * * 1 | .github/workflows/scheduled-checks.yml | .github/workflows/scheduled-checks.yml:6 |
|  | 36 9 * * 3 | .github/workflows/codeql.yml | .github/workflows/codeql.yml:18 |
|  | 30 1 * * * | .github/workflows/stale.yml | .github/workflows/stale.yml:5 |

### event

| kind | module | event | handler | at |
| --- | --- | --- | --- | --- |
| event bus listener | . | any event of a household | mealie/services/event_bus_service/event_bus_listeners.py::AppriseEventListener | mealie/services/event_bus_service/event_bus_service.py:59 |
| event bus listener | . | webhook_task | mealie/services/event_bus_service/event_bus_listeners.py::WebhookEventListener | mealie/services/event_bus_service/event_bus_service.py:60 |
| SQLAlchemy event | . | Engine connect | mealie/db/db_setup.py::set_sqlite_pragma_journal_wal | mealie/db/db_setup.py:15 |
| SQLAlchemy event | . | Engine connect | mealie/db/db_setup.py::set_sqlite_pragma_testing | mealie/db/db_setup.py:33 |
| SQLAlchemy event | . | ShoppingListItem after_insert |  | mealie/db/models/household/shopping_list.py:205 |
| SQLAlchemy event | . | ShoppingListItem after_update |  | mealie/db/models/household/shopping_list.py:206 |
| SQLAlchemy event | . | ShoppingListItem after_delete |  | mealie/db/models/household/shopping_list.py:207 |
| SQLAlchemy event | . | Session after_flush |  | mealie/db/models/household/shopping_list.py:215 |
| SQLAlchemy event | . | UserToRecipe after_insert |  | mealie/db/models/users/user_to_recipe.py:46 |
| SQLAlchemy event | . | UserToRecipe after_update |  | mealie/db/models/users/user_to_recipe.py:47 |
| SQLAlchemy event | . | UserToRecipe after_delete |  | mealie/db/models/users/user_to_recipe.py:48 |
| SQLAlchemy event | . | RecipeModel.name set |  | mealie/db/models/recipe/recipe.py:280 |
| SQLAlchemy event | . | RecipeModel.description set |  | mealie/db/models/recipe/recipe.py:285 |
| SQLAlchemy event | . | RecipeModel before_update |  | mealie/db/models/recipe/recipe.py:293 |
| SQLAlchemy event | . | IngredientUnitModel.name set |  | mealie/db/models/recipe/ingredient.py:669 |
| SQLAlchemy event | . | IngredientUnitModel.plural_name set |  | mealie/db/models/recipe/ingredient.py:677 |
| SQLAlchemy event | . | IngredientUnitModel.abbreviation set |  | mealie/db/models/recipe/ingredient.py:685 |
| SQLAlchemy event | . | IngredientUnitModel.plural_abbreviation set |  | mealie/db/models/recipe/ingredient.py:693 |
| SQLAlchemy event | . | IngredientFoodModel.name set |  | mealie/db/models/recipe/ingredient.py:701 |
| SQLAlchemy event | . | IngredientFoodModel.plural_name set |  | mealie/db/models/recipe/ingredient.py:709 |
| SQLAlchemy event | . | IngredientUnitAliasModel.name set |  | mealie/db/models/recipe/ingredient.py:717 |
| SQLAlchemy event | . | IngredientFoodAliasModel.name set |  | mealie/db/models/recipe/ingredient.py:722 |
| SQLAlchemy event | . | RecipeIngredientModel.note set |  | mealie/db/models/recipe/ingredient.py:727 |
| SQLAlchemy event | . | RecipeIngredientModel.original_text set |  | mealie/db/models/recipe/ingredient.py:735 |
| background task | . | after POST /api/users/forgot-password | mealie/routes/users/forgot_password.py::_send_reset_email | mealie/routes/users/forgot_password.py:28 |
| background task | . | after POST /api/recipes/create/url/bulk | mealie/services/scraper/recipe_bulk_scraper.py::RecipeBulkScraperService.scrape | mealie/routes/recipe/recipe_crud_routes.py:516 |
| background task | . | after POST /api/households/recipe-actions/{item_id}/trigger/{recipe_slug} | mealie/pkgs/safehttp/transport.py::post | mealie/routes/households/controller_group_recipe_actions.py:116 |
| background task | . | after POST /api/households/webhooks/{item_id}/test | mealie/services/scheduler/tasks/post_webhooks.py::post_test_webhook | mealie/routes/households/controller_webhooks.py:59 |
| background task | . | every event dispatched by a route | mealie/services/event_bus_service/event_bus_service.py::EventBusService._publish_event | mealie/services/event_bus_service/event_bus_service.py:97 |
| repository event |  | pull_request, merge_group |  | .github/workflows/pull-requests.yml:4 |
| repository event |  | push to mealie-next |  | .github/workflows/nightly.yml:4 |
| repository event |  | release published |  | .github/workflows/release.yml:4 |
| repository event |  | push of docs |  | .github/workflows/docs.yml:4 |
| repository event |  | push and pull_request_target |  | .github/workflows/release-drafter.yml:5 |

### test

| module | runner | at | files |
| --- | --- | --- | --- |
| . | pytest | tests/unit_tests | 96 |
| . | pytest | tests/integration_tests | 81 |
| . | pytest | tests/multitenant_tests | 1 |
| frontend | vitest | frontend/app | 67 |
| frontend | vitest | frontend/eslint-rules/security-rules.test.ts | 1 |
| e2e | playwright | tests/e2e/login.spec.ts | 1 |
| e2e | playwright | tests/e2e/oidc-native.spec.ts | 1 |
| e2e | playwright | tests/e2e/recipe-card.spec.ts | 1 |

## 10. Routes and their callers

| kind | module | method | path | from | caller | handler | used_by | sent_at |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | . | GET | /api/app/about | frontend | frontend/app/plugins/app-info.client.ts:6 | mealie/routes/app/app_about.py::get_app_info | frontend/app/pages/index.vue:23 |  |
|  | . | GET | /api/app/about | . | docker/healthcheck.sh:12 | mealie/routes/app/app_about.py::get_app_info |  |  |
|  | . | GET | /api/app/about/startup-info | frontend | frontend/app/pages/login.vue:267 | mealie/routes/app/app_about.py::get_startup_info | frontend/app/pages/index.vue:34 |  |
|  | . | GET | /api/app/about/theme | frontend | frontend/app/plugins/theme.ts:24 | mealie/routes/app/app_about.py::get_app_theme |  |  |
|  | . | POST | /api/auth/token | frontend | frontend/app/composables/use-auth-backend.ts:142 | mealie/routes/auth/auth.py::get_token | frontend/app/pages/login.vue:390 |  |
|  | . | GET | /api/auth/oauth | frontend | frontend/app/pages/login.vue:373 | mealie/routes/auth/auth.py::oauth_login |  |  |
|  | . | GET | /api/auth/oauth/callback | frontend | frontend/app/composables/use-mealie-auth.ts:42 | mealie/routes/auth/auth.py::oauth_callback | frontend/app/pages/login.vue:357 |  |
|  | . | GET | /api/auth/reverse-proxy | frontend | frontend/app/composables/use-mealie-auth.ts:52 | mealie/routes/auth/auth.py::reverse_proxy_login | frontend/app/pages/login.vue:334 |  |
|  | . | POST | /api/auth/refresh | frontend | frontend/app/composables/use-auth-backend.ts:210 | mealie/routes/auth/auth.py::refresh_token | frontend/app/plugins/axios.ts:128 |  |
|  | . | POST | /api/auth/logout | frontend | frontend/app/composables/use-auth-backend.ts:161 | mealie/routes/auth/auth.py::logout | frontend/app/components/Layout/LayoutParts/AppHeader.vue:139 |  |
|  | . | GET | /api/users/self | frontend | frontend/app/composables/use-auth-backend.ts:127 | mealie/routes/users/crud.py::UserController.get_logged_in_user |  |  |
|  | . | POST | /api/users/register | frontend | frontend/app/lib/api/user/user-registration.ts:12 | mealie/routes/users/registration.py::RegistrationController.register_new_user | frontend/app/pages/register/index.vue:500 |  |
|  | . | GET | /api/users/self/ratings | frontend | frontend/app/lib/api/user/users.ts:63 | mealie/routes/users/crud.py::UserController.get_logged_in_user_ratings |  |  |
|  | . | GET | /api/users/self/ratings | frontend | frontend/app/lib/api/user/users.ts:75 | mealie/routes/users/crud.py::UserController.get_logged_in_user_ratings | frontend/app/composables/use-users/user-ratings.ts:25 |  |
|  | . | PUT | /api/users/password | frontend | frontend/app/lib/api/user/users.ts:79 | mealie/routes/users/crud.py::UserController.update_password | frontend/app/pages/user/profile/edit.vue:308, frontend/app/pages/admin/setup.vue:472 |  |
|  | . | PUT | /api/users/{item_id} | frontend | frontend/app/lib/api/user/users.ts:48 | mealie/routes/users/crud.py::UserController.update_user | frontend/app/pages/user/profile/edit.vue:298, frontend/app/pages/admin/setup.vue:450, frontend/app/composables/use-announcements.ts:84 | frontend/app/lib/api/base/base-clients.ts:72 |
|  | . | POST | /api/users/forgot-password | frontend | frontend/app/lib/api/user/email.ts:23 | mealie/routes/users/forgot_password.py::forgot_password | frontend/app/pages/forgot-password.vue:103, frontend/app/pages/admin/manage/users/[id].vue:253 |  |
|  | . | POST | /api/users/reset-password | frontend | frontend/app/lib/api/user/users.ts:96 | mealie/routes/users/forgot_password.py::reset_password | frontend/app/pages/reset-password.vue:140 |  |
|  | . | POST | /api/users/{id}/image | frontend | frontend/app/pages/user/profile/edit.vue:15 | mealie/routes/users/images.py::UserImageController.update_user_image | frontend/app/components/global/AppButtonUpload.vue:119 | frontend/app/lib/api/user/upload.ts:6 |
|  | . | POST | /api/users/api-tokens | frontend | frontend/app/lib/api/user/users.ts:83 | mealie/routes/users/api_tokens.py::UserApiTokensController.create_api_token | frontend/app/pages/user/profile/api-tokens.vue:158 |  |
|  | . | DELETE | /api/users/api-tokens/{token_id} | frontend | frontend/app/lib/api/user/users.ts:87 | mealie/routes/users/api_tokens.py::UserApiTokensController.delete_api_token | frontend/app/pages/user/profile/api-tokens.vue:166 |  |
|  | . | GET | /api/users/{id}/ratings | frontend | frontend/app/lib/api/user/users.ts:67 | mealie/routes/users/ratings.py::UserRatingsController.get_ratings |  |  |
|  | . | GET | /api/users/{id}/favorites | frontend | frontend/app/lib/api/user/users.ts:59 | mealie/routes/users/ratings.py::UserRatingsController.get_favorites |  |  |
|  | . | POST | /api/users/{id}/ratings/{slug} | frontend | frontend/app/lib/api/user/users.ts:71 | mealie/routes/users/ratings.py::UserRatingsController.set_rating | frontend/app/composables/use-users/user-ratings.ts:37 |  |
|  | . | POST | /api/users/{id}/favorites/{slug} | frontend | frontend/app/lib/api/user/users.ts:51 | mealie/routes/users/ratings.py::UserRatingsController.add_favorite | frontend/app/components/Domain/Recipe/RecipeFavoriteBadge.vue:59 |  |
|  | . | DELETE | /api/users/{id}/favorites/{slug} | frontend | frontend/app/lib/api/user/users.ts:55 | mealie/routes/users/ratings.py::UserRatingsController.remove_favorite | frontend/app/components/Domain/Recipe/RecipeFavoriteBadge.vue:62 |  |
|  | . | GET | /api/households/cookbooks | frontend | frontend/app/lib/api/user/group-cookbooks.ts:13 | mealie/routes/households/controller_cookbooks.py::GroupCookbookController.get_all | frontend/app/composables/store/use-cookbook-store.ts:22 | frontend/app/lib/api/base/base-clients.ts:50 |
|  | . | POST | /api/households/cookbooks | frontend | frontend/app/lib/api/user/group-cookbooks.ts:13 | mealie/routes/households/controller_cookbooks.py::GroupCookbookController.create_one | frontend/app/composables/store/use-cookbook-store.ts:22 | frontend/app/lib/api/base/base-clients.ts:68 |
|  | . | PUT | /api/households/cookbooks | frontend | frontend/app/lib/api/user/group-cookbooks.ts:21 | mealie/routes/households/controller_cookbooks.py::GroupCookbookController.update_many | frontend/app/composables/store/use-cookbook-store.ts:29 |  |
|  | . | GET | /api/households/cookbooks/{item_id} | frontend | frontend/app/lib/api/user/group-cookbooks.ts:14 | mealie/routes/households/controller_cookbooks.py::GroupCookbookController.get_one | frontend/app/composables/use-group-cookbooks.ts:11 | frontend/app/lib/api/base/base-clients.ts:54 |
|  | . | GET | /api/households/cookbooks/{item_id}/pdf | frontend | frontend/app/lib/api/user/group-cookbooks.ts:9 | mealie/routes/households/controller_cookbooks.py::GroupCookbookController.get_one_as_pdf | frontend/app/components/Domain/Cookbook/CookbookPage.vue:130 | frontend/app/composables/api/use-downloader.ts:9 |
|  | . | PUT | /api/households/cookbooks/{item_id} | frontend | frontend/app/lib/api/user/group-cookbooks.ts:14 | mealie/routes/households/controller_cookbooks.py::GroupCookbookController.update_one | frontend/app/composables/store/use-cookbook-store.ts:22 | frontend/app/lib/api/base/base-clients.ts:72 |
|  | . | DELETE | /api/households/cookbooks/{item_id} | frontend | frontend/app/lib/api/user/group-cookbooks.ts:14 | mealie/routes/households/controller_cookbooks.py::GroupCookbookController.delete_one | frontend/app/composables/store/use-cookbook-store.ts:22 | frontend/app/lib/api/base/base-clients.ts:80 |
|  | . | GET | /api/households/events/notifications | frontend | frontend/app/lib/api/user/group-event-notifier.ts:16 | mealie/routes/households/controller_group_notifications.py::GroupEventsNotifierController.get_all | frontend/app/pages/household/notifiers.vue:220 | frontend/app/lib/api/base/base-clients.ts:50 |
|  | . | POST | /api/households/events/notifications | frontend | frontend/app/lib/api/user/group-event-notifier.ts:16 | mealie/routes/households/controller_group_notifications.py::GroupEventsNotifierController.create_one | frontend/app/pages/household/notifiers.vue:236 | frontend/app/lib/api/base/base-clients.ts:68 |
|  | . | PUT | /api/households/events/notifications/{item_id} | frontend | frontend/app/lib/api/user/group-event-notifier.ts:17 | mealie/routes/households/controller_group_notifications.py::GroupEventsNotifierController.update_one | frontend/app/pages/household/notifiers.vue:252 | frontend/app/lib/api/base/base-clients.ts:72 |
|  | . | DELETE | /api/households/events/notifications/{item_id} | frontend | frontend/app/lib/api/user/group-event-notifier.ts:17 | mealie/routes/households/controller_group_notifications.py::GroupEventsNotifierController.delete_one | frontend/app/pages/household/notifiers.vue:246 | frontend/app/lib/api/base/base-clients.ts:80 |
|  | . | POST | /api/households/events/notifications/{item_id}/test | frontend | frontend/app/lib/api/user/group-event-notifier.ts:20 | mealie/routes/households/controller_group_notifications.py::GroupEventsNotifierController.test_notification | frontend/app/pages/household/notifiers.vue:257 |  |
|  | . | GET | /api/households/recipe-actions | frontend | frontend/app/lib/api/user/group-recipe-actions.ts:13 | mealie/routes/households/controller_group_recipe_actions.py::GroupRecipeActionController.get_all | frontend/app/composables/use-group-recipe-actions.ts:62 | frontend/app/lib/api/base/base-clients.ts:50 |
|  | . | POST | /api/households/recipe-actions | frontend | frontend/app/lib/api/user/group-recipe-actions.ts:13 | mealie/routes/households/controller_group_recipe_actions.py::GroupRecipeActionController.create_one | frontend/app/pages/group/data/recipe-actions.vue:101 | frontend/app/lib/api/base/base-clients.ts:68 |
|  | . | PUT | /api/households/recipe-actions/{item_id} | frontend | frontend/app/lib/api/user/group-recipe-actions.ts:14 | mealie/routes/households/controller_group_recipe_actions.py::GroupRecipeActionController.update_one | frontend/app/pages/group/data/recipe-actions.vue:114 | frontend/app/lib/api/base/base-clients.ts:72 |
|  | . | DELETE | /api/households/recipe-actions/{item_id} | frontend | frontend/app/lib/api/user/group-recipe-actions.ts:14 | mealie/routes/households/controller_group_recipe_actions.py::GroupRecipeActionController.delete_one | frontend/app/pages/group/data/recipe-actions.vue:17 | frontend/app/lib/api/base/base-clients.ts:80 |
|  | . | POST | /api/households/recipe-actions/{item_id}/trigger/{recipe_slug} | frontend | frontend/app/lib/api/user/group-recipe-actions.ts:17 | mealie/routes/households/controller_group_recipe_actions.py::GroupRecipeActionController.trigger_action | frontend/app/composables/use-group-recipe-actions.ts:138 |  |
|  | . | GET | /api/households/self | frontend | frontend/app/lib/api/user/households.ts:39 | mealie/routes/households/controller_household_self_service.py::HouseholdSelfServiceController.get_logged_in_user_household | frontend/app/composables/use-households.ts:22, frontend/app/pages/g/[groupSlug]/recipes/timeline.vue:52 |  |
|  | . | GET | /api/households/self/recipes/{recipe_slug} | frontend | frontend/app/lib/api/user/households.ts:43 | mealie/routes/households/controller_household_self_service.py::HouseholdSelfServiceController.get_household_recipe | frontend/app/components/Domain/Recipe/RecipeLastMade.vue:185 |  |
|  | . | GET | /api/households/members | frontend | frontend/app/lib/api/user/households.ts:56 | mealie/routes/households/controller_household_self_service.py::HouseholdSelfServiceController.get_household_members | frontend/app/pages/household/members.vue:195, frontend/app/pages/shopping-lists/index.vue:240 |  |
|  | . | PUT | /api/households/preferences | frontend | frontend/app/lib/api/user/households.ts:48 | mealie/routes/households/controller_household_self_service.py::HouseholdSelfServiceController.update_household_preferences | frontend/app/composables/use-households.ts:43 |  |
|  | . | PUT | /api/households/permissions | frontend | frontend/app/lib/api/user/households.ts:61 | mealie/routes/households/controller_household_self_service.py::HouseholdSelfServiceController.set_member_permissions | frontend/app/pages/household/members.vue:210 |  |
|  | . | GET | /api/households/statistics | frontend | frontend/app/lib/api/user/households.ts:65 | mealie/routes/households/controller_household_self_service.py::HouseholdSelfServiceController.get_statistics | frontend/app/pages/user/profile/index.vue:320 |  |
|  | . | POST | /api/households/invitations | frontend | frontend/app/lib/api/user/households.ts:52 | mealie/routes/households/controller_invitations.py::GroupInvitationsController.create_invite_token | frontend/app/components/Domain/User/UserInviteDialog.vue:113 |  |
|  | . | POST | /api/households/invitations/email | frontend | frontend/app/lib/api/user/email.ts:19 | mealie/routes/households/controller_invitations.py::GroupInvitationsController.email_invitation | frontend/app/components/Domain/User/UserInviteDialog.vue:142 |  |
|  | . | GET | /api/households/shopping/lists | frontend | frontend/app/lib/api/user/group-shopping-lists.ts:29 | mealie/routes/households/controller_shopping_lists.py::ShoppingListController.get_all | frontend/app/pages/shopping-lists/index.vue:203, frontend/app/composables/shopping-list-page/use-add-to-shopping-list-dialog.ts:12 | frontend/app/lib/api/base/base-clients.ts:50 |
|  | . | POST | /api/households/shopping/lists | frontend | frontend/app/lib/api/user/group-shopping-lists.ts:29 | mealie/routes/households/controller_shopping_lists.py::ShoppingListController.create_one | frontend/app/pages/shopping-lists/index.vue:218, frontend/app/composables/shopping-list-page/use-add-to-shopping-list-dialog.ts:67 | frontend/app/lib/api/base/base-clients.ts:68 |
|  | . | GET | /api/households/shopping/lists/{item_id} | frontend | frontend/app/lib/api/user/group-shopping-lists.ts:30 | mealie/routes/households/controller_shopping_lists.py::ShoppingListController.get_one | frontend/app/pages/shopping-lists/index.vue:259, frontend/app/composables/shopping-list-page/sub-composables/use-shopping-list-item-actions.ts:114 | frontend/app/lib/api/base/base-clients.ts:54 |
|  | . | PUT | /api/households/shopping/lists/{item_id} | frontend | frontend/app/lib/api/user/group-shopping-lists.ts:30 | mealie/routes/households/controller_shopping_lists.py::ShoppingListController.update_one | frontend/app/pages/shopping-lists/index.vue:263 | frontend/app/lib/api/base/base-clients.ts:72 |
|  | . | DELETE | /api/households/shopping/lists/{item_id} | frontend | frontend/app/lib/api/user/group-shopping-lists.ts:30 | mealie/routes/households/controller_shopping_lists.py::ShoppingListController.delete_one | frontend/app/pages/shopping-lists/index.vue:279 | frontend/app/lib/api/base/base-clients.ts:80 |
|  | . | PUT | /api/households/shopping/lists/{item_id}/label-settings | frontend | frontend/app/lib/api/user/group-shopping-lists.ts:41 | mealie/routes/households/controller_shopping_lists.py::ShoppingListController.update_label_settings | frontend/app/composables/shopping-list-page/sub-composables/use-shopping-list-crud.ts:228 |  |
|  | . | POST | /api/households/shopping/lists/{item_id}/recipe | frontend | frontend/app/lib/api/user/group-shopping-lists.ts:33 | mealie/routes/households/controller_shopping_lists.py::ShoppingListController.add_recipe_ingredients_to_list | frontend/app/components/Domain/Recipe/RecipeDialogAddToShoppingList.vue:528, frontend/app/composables/shopping-list-page/sub-composables/use-shopping-list-recipes.ts:22 |  |
|  | . | POST | /api/households/shopping/lists/{item_id}/recipe/{recipe_id}/delete | frontend | frontend/app/lib/api/user/group-shopping-lists.ts:37 | mealie/routes/households/controller_shopping_lists.py::ShoppingListController.remove_recipe_ingredients_from_list | frontend/app/composables/shopping-list-page/sub-composables/use-shopping-list-recipes.ts:38 |  |
|  | . | POST | /api/households/shopping/items/create-bulk | frontend | frontend/app/lib/api/user/group-shopping-lists.ts:54 | mealie/routes/households/controller_shopping_lists.py::ShoppingListItemController.create_many | frontend/app/composables/shopping-list-page/sub-composables/use-shopping-list-item-actions.ts:282 |  |
|  | . | PUT | /api/households/shopping/items | frontend | frontend/app/lib/api/user/group-shopping-lists.ts:58 | mealie/routes/households/controller_shopping_lists.py::ShoppingListItemController.update_many | frontend/app/composables/shopping-list-page/sub-composables/use-shopping-list-item-actions.ts:281 |  |
|  | . | DELETE | /api/households/shopping/items | frontend | frontend/app/lib/api/user/group-shopping-lists.ts:68 | mealie/routes/households/controller_shopping_lists.py::ShoppingListItemController.delete_many | frontend/app/composables/shopping-list-page/sub-composables/use-shopping-list-item-actions.ts:280 |  |
|  | . | GET | /api/households/webhooks | frontend | frontend/app/lib/api/user/group-webhooks.ts:13 | mealie/routes/households/controller_webhooks.py::ReadWebhookController.get_all | frontend/app/composables/use-group-webhooks.ts:14 | frontend/app/lib/api/base/base-clients.ts:50 |
|  | . | POST | /api/households/webhooks | frontend | frontend/app/lib/api/user/group-webhooks.ts:13 | mealie/routes/households/controller_webhooks.py::ReadWebhookController.create_one | frontend/app/composables/use-group-webhooks.ts:47 | frontend/app/lib/api/base/base-clients.ts:68 |
|  | . | PUT | /api/households/webhooks/{item_id} | frontend | frontend/app/lib/api/user/group-webhooks.ts:14 | mealie/routes/households/controller_webhooks.py::ReadWebhookController.update_one | frontend/app/composables/use-group-webhooks.ts:74 | frontend/app/lib/api/base/base-clients.ts:72 |
|  | . | DELETE | /api/households/webhooks/{item_id} | frontend | frontend/app/lib/api/user/group-webhooks.ts:14 | mealie/routes/households/controller_webhooks.py::ReadWebhookController.delete_one | frontend/app/composables/use-group-webhooks.ts:83 | frontend/app/lib/api/base/base-clients.ts:80 |
|  | . | POST | /api/households/webhooks/{item_id}/test | frontend | frontend/app/lib/api/user/group-webhooks.ts:18 | mealie/routes/households/controller_webhooks.py::ReadWebhookController.test_one | frontend/app/composables/use-group-webhooks.ts:92 |  |
|  | . | GET | /api/households/mealplans/rules | frontend | frontend/app/lib/api/user/group-mealplan-rules.ts:12 | mealie/routes/households/controller_mealplan_rules.py::GroupMealplanConfigController.get_all | frontend/app/pages/household/mealplan/settings.vue:133, frontend/app/composables/use-mealplan-rules.ts:71 | frontend/app/lib/api/base/base-clients.ts:50 |
|  | . | POST | /api/households/mealplans/rules | frontend | frontend/app/lib/api/user/group-mealplan-rules.ts:12 | mealie/routes/households/controller_mealplan_rules.py::GroupMealplanConfigController.create_one | frontend/app/pages/household/mealplan/settings.vue:155 | frontend/app/lib/api/base/base-clients.ts:68 |
|  | . | PUT | /api/households/mealplans/rules/{item_id} | frontend | frontend/app/lib/api/user/group-mealplan-rules.ts:13 | mealie/routes/households/controller_mealplan_rules.py::GroupMealplanConfigController.update_one | frontend/app/pages/household/mealplan/settings.vue:175 | frontend/app/lib/api/base/base-clients.ts:72 |
|  | . | DELETE | /api/households/mealplans/rules/{item_id} | frontend | frontend/app/lib/api/user/group-mealplan-rules.ts:13 | mealie/routes/households/controller_mealplan_rules.py::GroupMealplanConfigController.delete_one | frontend/app/pages/household/mealplan/settings.vue:168 | frontend/app/lib/api/base/base-clients.ts:80 |
|  | . | GET | /api/households/mealplans/ical | frontend | frontend/app/lib/api/user/group-mealplan.ts:22 | mealie/routes/households/controller_mealplan_ical.py::MealplanICalController.get_ical_token | frontend/app/components/Domain/Household/GroupMealPlanCalendarDialog.vue:223 |  |
|  | . | POST | /api/households/mealplans/ical | frontend | frontend/app/lib/api/user/group-mealplan.ts:26 | mealie/routes/households/controller_mealplan_ical.py::MealplanICalController.create_ical_token | frontend/app/components/Domain/Household/GroupMealPlanCalendarDialog.vue:229 |  |
|  | . | DELETE | /api/households/mealplans/ical | frontend | frontend/app/lib/api/user/group-mealplan.ts:30 | mealie/routes/households/controller_mealplan_ical.py::MealplanICalController.delete_ical_token | frontend/app/components/Domain/Household/GroupMealPlanCalendarDialog.vue:236 |  |
| link | . | GET | /api/households/mealplans/ical/{token} | frontend | frontend/app/components/Domain/Household/GroupMealPlanCalendarDialog.vue:218 | mealie/routes/households/controller_mealplan_ical.py::get_mealplan_ical_feed |  |  |
|  | . | GET | /api/households/mealplans | frontend | frontend/app/lib/api/user/group-mealplan.ts:14 | mealie/routes/households/controller_mealplan.py::GroupMealplanController.get_all | frontend/app/composables/use-group-mealplan.ts:140, frontend/app/composables/use-group-mealplan.ts:163 | frontend/app/lib/api/base/base-clients.ts:50 |
|  | . | POST | /api/households/mealplans | frontend | frontend/app/lib/api/user/group-mealplan.ts:14 | mealie/routes/households/controller_mealplan.py::GroupMealplanController.create_one | frontend/app/composables/use-group-mealplan.ts:178, frontend/app/components/Domain/Mealplan/MealPlanAddRecipeDialog.vue:70 | frontend/app/lib/api/base/base-clients.ts:68 |
|  | . | POST | /api/households/mealplans/random | frontend | frontend/app/lib/api/user/group-mealplan.ts:18 | mealie/routes/households/controller_mealplan.py::GroupMealplanController.create_random_meal | frontend/app/pages/household/mealplan/planner/edit.vue:207, frontend/app/components/Domain/Mealplan/MealPlanDay.vue:138 |  |
|  | . | PUT | /api/households/mealplans/{item_id} | frontend | frontend/app/lib/api/user/group-mealplan.ts:15 | mealie/routes/households/controller_mealplan.py::GroupMealplanController.update_one | frontend/app/composables/use-group-mealplan.ts:191 | frontend/app/lib/api/base/base-clients.ts:72 |
|  | . | DELETE | /api/households/mealplans/{item_id} | frontend | frontend/app/lib/api/user/group-mealplan.ts:15 | mealie/routes/households/controller_mealplan.py::GroupMealplanController.delete_one | frontend/app/composables/use-group-mealplan.ts:200, frontend/app/pages/household/mealplan/planner/edit.vue:214 | frontend/app/lib/api/base/base-clients.ts:80 |
|  | . | POST | /api/groups/ai-providers/providers | frontend | frontend/app/lib/api/user/group-ai-providers.ts:28 | mealie/routes/groups/controller_group_ai_providers.py::GroupAIProviderController.create_ai_provider | frontend/app/composables/use-ai-providers.ts:22 |  |
|  | . | POST | /api/groups/ai-providers/providers/test | frontend | frontend/app/lib/api/user/group-ai-providers.ts:40 | mealie/routes/groups/controller_group_ai_providers.py::GroupAIProviderController.test_ai_provider | frontend/app/composables/use-ai-providers.ts:50 |  |
|  | . | POST | /api/groups/ai-providers/providers/{provider_id}/test | frontend | frontend/app/lib/api/user/group-ai-providers.ts:44 | mealie/routes/groups/controller_group_ai_providers.py::GroupAIProviderController.test_saved_ai_provider | frontend/app/composables/use-ai-providers.ts:54 |  |
|  | . | GET | /api/groups/ai-providers/providers/{provider_id} | frontend | frontend/app/lib/api/user/group-ai-providers.ts:24 | mealie/routes/groups/controller_group_ai_providers.py::GroupAIProviderController.get_ai_provider | frontend/app/composables/use-ai-providers.ts:12 |  |
|  | . | PUT | /api/groups/ai-providers/providers/{provider_id} | frontend | frontend/app/lib/api/user/group-ai-providers.ts:32 | mealie/routes/groups/controller_group_ai_providers.py::GroupAIProviderController.update_ai_provider | frontend/app/composables/use-ai-providers.ts:32 |  |
|  | . | DELETE | /api/groups/ai-providers/providers/{provider_id} | frontend | frontend/app/lib/api/user/group-ai-providers.ts:36 | mealie/routes/groups/controller_group_ai_providers.py::GroupAIProviderController.delete_ai_provider | frontend/app/composables/use-ai-providers.ts:42 |  |
|  | . | PUT | /api/groups/ai-providers/settings | frontend | frontend/app/lib/api/user/groups.ts:41 | mealie/routes/groups/controller_group_ai_providers.py::GroupAIProviderSettingsController.update_ai_provider_settings | frontend/app/composables/use-groups.ts:58 |  |
|  | . | GET | /api/groups/ai-providers/prompts | frontend | frontend/app/lib/api/user/group-ai-providers.ts:48 | mealie/routes/groups/controller_group_ai_providers.py::GroupAIPromptController.get_ai_prompts | frontend/app/composables/use-ai-providers.ts:109 |  |
|  | . | PUT | /api/groups/ai-providers/prompts/{prompt_name} | frontend | frontend/app/lib/api/user/group-ai-providers.ts:52 | mealie/routes/groups/controller_group_ai_providers.py::GroupAIPromptController.update_ai_prompt | frontend/app/composables/use-ai-providers.ts:116 |  |
|  | . | DELETE | /api/groups/ai-providers/prompts/{prompt_name} | frontend | frontend/app/lib/api/user/group-ai-providers.ts:56 | mealie/routes/groups/controller_group_ai_providers.py::GroupAIPromptController.delete_ai_prompt | frontend/app/composables/use-ai-providers.ts:123 |  |
|  | . | GET | /api/groups/households | frontend | frontend/app/lib/api/user/households.ts:34 | mealie/routes/groups/controller_group_households.py::GroupHouseholdsController.get_all_households | frontend/app/composables/store/use-household-store.ts:22 | frontend/app/lib/api/base/base-clients.ts:50 |
|  | . | GET | /api/groups/households/{household_slug} | frontend | frontend/app/lib/api/user/households.ts:35 | mealie/routes/groups/controller_group_households.py::GroupHouseholdsController.get_one_household | frontend/app/components/Domain/Recipe/RecipeContextMenu/RecipeContextMenuContent.vue:313, frontend/app/components/Domain/Recipe/RecipePage/RecipePageParts/RecipePageHeader.vue:59, frontend/app/components/Domain/Recipe/RecipePage/RecipePageParts/RecipePageInfoCardImage.vue:47 | frontend/app/lib/api/base/base-clients.ts:54 |
|  | . | GET | /api/groups/self | frontend | frontend/app/lib/api/user/groups.ts:32 | mealie/routes/groups/controller_group_self_service.py::GroupSelfServiceController.get_logged_in_user_group | frontend/app/composables/use-groups.ts:21 |  |
|  | . | GET | /api/groups/members | frontend | frontend/app/lib/api/user/groups.ts:45 | mealie/routes/groups/controller_group_self_service.py::GroupSelfServiceController.get_group_members | frontend/app/components/Domain/Recipe/RecipeDataTable.vue:164 |  |
|  | . | GET | /api/groups/members | frontend | frontend/app/composables/store/use-user-store.ts:18 | mealie/routes/groups/controller_group_self_service.py::GroupSelfServiceController.get_group_members |  | frontend/app/lib/api/base/base-clients.ts:50 |
|  | . | PUT | /api/groups/preferences | frontend | frontend/app/lib/api/user/groups.ts:37 | mealie/routes/groups/controller_group_self_service.py::GroupSelfServiceController.update_group_preferences | frontend/app/composables/use-groups.ts:42 |  |
|  | . | GET | /api/groups/storage | frontend | frontend/app/lib/api/user/groups.ts:49 | mealie/routes/groups/controller_group_self_service.py::GroupSelfServiceController.get_storage |  |  |
|  | . | POST | /api/groups/migrations | frontend | frontend/app/lib/api/user/group-migrations.ts:25 | mealie/routes/groups/controller_migrations.py::GroupMigrationController.start_data_migration | frontend/app/pages/group/migrations.vue:468 |  |
|  | . | GET | /api/groups/reports | frontend | frontend/app/lib/api/user/group-reports.ts:14 | mealie/routes/groups/controller_group_reports.py::GroupReportsController.get_all | frontend/app/pages/group/migrations.vue:478, frontend/app/pages/g/[groupSlug]/r/create/bulk.vue:208 |  |
|  | . | GET | /api/groups/reports/{item_id} | frontend | frontend/app/lib/api/user/group-reports.ts:18 | mealie/routes/groups/controller_group_reports.py::GroupReportsController.get_one | frontend/app/pages/group/reports/[id].vue:73 |  |
|  | . | DELETE | /api/groups/reports/{item_id} | frontend | frontend/app/lib/api/user/group-reports.ts:22 | mealie/routes/groups/controller_group_reports.py::GroupReportsController.delete_one | frontend/app/pages/group/migrations.vue:486, frontend/app/pages/g/[groupSlug]/r/create/bulk.vue:214 |  |
|  | . | GET | /api/groups/labels | frontend | frontend/app/lib/api/user/group-multiple-purpose-labels.ts:18 | mealie/routes/groups/controller_labels.py::MultiPurposeLabelsController.get_all | frontend/app/composables/store/use-label-store.ts:27 | frontend/app/lib/api/base/base-clients.ts:50 |
|  | . | POST | /api/groups/labels | frontend | frontend/app/lib/api/user/group-multiple-purpose-labels.ts:18 | mealie/routes/groups/controller_labels.py::MultiPurposeLabelsController.create_one | frontend/app/composables/store/use-label-store.ts:27 | frontend/app/lib/api/base/base-clients.ts:68 |
|  | . | GET | /api/groups/labels/empty | frontend | frontend/app/lib/api/user/group-multiple-purpose-labels.ts:22 | mealie/routes/groups/controller_labels.py::MultiPurposeLabelsController.get_all_empty | frontend/app/pages/group/data/labels.vue:246 |  |
|  | . | POST | /api/groups/labels/merge | frontend | frontend/app/lib/api/user/group-multiple-purpose-labels.ts:26 | mealie/routes/groups/controller_labels.py::MultiPurposeLabelsController.merge_labels | frontend/app/pages/group/data/labels.vue:224 |  |
|  | . | PUT | /api/groups/labels/{item_id} | frontend | frontend/app/lib/api/user/group-multiple-purpose-labels.ts:19 | mealie/routes/groups/controller_labels.py::MultiPurposeLabelsController.update_one | frontend/app/composables/store/use-label-store.ts:27 | frontend/app/lib/api/base/base-clients.ts:72 |
|  | . | DELETE | /api/groups/labels/{item_id} | frontend | frontend/app/lib/api/user/group-multiple-purpose-labels.ts:19 | mealie/routes/groups/controller_labels.py::MultiPurposeLabelsController.delete_one | frontend/app/composables/store/use-label-store.ts:27 | frontend/app/lib/api/base/base-clients.ts:80 |
|  | . | POST | /api/groups/seeders/foods | frontend | frontend/app/lib/api/user/group-seeder.ts:15 | mealie/routes/groups/controller_seeder.py::DataSeederController.seed_foods | frontend/app/pages/group/data/foods.vue:658, frontend/app/pages/admin/setup.vue:554 |  |
|  | . | POST | /api/groups/seeders/units | frontend | frontend/app/lib/api/user/group-seeder.ts:19 | mealie/routes/groups/controller_seeder.py::DataSeederController.seed_units | frontend/app/pages/group/data/units.vue:445, frontend/app/pages/admin/setup.vue:561 |  |
|  | . | GET | /api/recipes/{slug}/exports/pdf | frontend | frontend/app/lib/api/user/recipes/recipe.ts:56 | mealie/routes/recipe/exports.py::RecipeExportController.get_recipe_as_pdf | frontend/app/components/Domain/Recipe/RecipeContextMenu/RecipeContextMenuContent.vue:396 | frontend/app/composables/api/use-downloader.ts:9 |
|  | . | POST | /api/recipes/test-scrape-url | frontend | frontend/app/lib/api/user/recipes/recipe.ts:158 | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.test_parse_recipe_url | frontend/app/pages/g/[groupSlug]/r/create/debug.vue:109 |  |
| server-sent events | . | POST | /api/recipes/create/html-or-json/stream | frontend | frontend/app/lib/api/user/recipes/recipe.ts:232 | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.create_recipe_from_html_or_json_stream | frontend/app/pages/g/[groupSlug]/r/create/html.vue:264 | frontend/app/lib/api/user/recipes/recipe.ts:167 |
| server-sent events | . | POST | /api/recipes/create/url/stream | frontend | frontend/app/lib/api/user/recipes/recipe.ts:241 | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.parse_recipe_url_stream | frontend/app/pages/g/[groupSlug]/r/create/url.vue:284 | frontend/app/lib/api/user/recipes/recipe.ts:167 |
| server-sent events | . | POST | /api/recipes/create/ai/stream | frontend | frontend/app/lib/api/user/recipes/recipe.ts:278 | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.create_recipe_with_ai_stream | frontend/app/pages/g/[groupSlug]/r/create/ai.vue:267 | frontend/app/lib/api/user/recipes/recipe.ts:167 |
|  | . | POST | /api/recipes/create/url/bulk | frontend | frontend/app/lib/api/user/recipes/recipe.ts:245 | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.parse_recipe_url_bulk | frontend/app/pages/g/[groupSlug]/r/create/bulk.vue:189 |  |
|  | . | POST | /api/recipes/create/zip | frontend | frontend/app/pages/g/[groupSlug]/r/create/zip.vue:65 | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.create_recipe_from_zip |  | frontend/app/lib/api/user/upload.ts:6 |
|  | . | GET | /api/recipes | frontend | frontend/app/lib/api/user/recipes/recipe.ts:98 | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.get_all | frontend/app/composables/recipes/use-recipes.ts:63, frontend/app/composables/recipes/use-recipes.ts:103, frontend/app/composables/recipes/use-recipes.ts:148, frontend/app/components/Domain/Recipe/RecipeTimeline.vue:232 | frontend/app/lib/api/base/base-clients.ts:50 |
|  | . | GET | /api/recipes | frontend | frontend/app/lib/api/user/recipes/recipe.ts:116 | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.get_all | frontend/app/composables/recipes/use-recipe-search.ts:28, frontend/app/pages/group/data/foods.vue:572 |  |
|  | . | GET | /api/recipes/suggestions | frontend | frontend/app/lib/api/user/recipes/recipe.ts:120 | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.suggest_recipes | frontend/app/pages/g/[groupSlug]/recipes/finder/index.vue:638 |  |
|  | . | GET | /api/recipes/{slug} | frontend | frontend/app/lib/api/user/recipes/recipe.ts:99 | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.get_one | frontend/app/composables/recipes/use-recipe.ts:12, frontend/app/components/Domain/Recipe/RecipeDialogAddToShoppingList.vue:410, frontend/app/components/Domain/Recipe/RecipeContextMenu/RecipeContextMenuContent.vue:348 | frontend/app/lib/api/base/base-clients.ts:54 |
|  | . | POST | /api/recipes | frontend | frontend/app/lib/api/user/recipes/recipe.ts:98 | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.create_one | frontend/app/pages/g/[groupSlug]/r/create/new.vue:77 | frontend/app/lib/api/base/base-clients.ts:68 |
|  | . | POST | /api/recipes/{slug}/duplicate | frontend | frontend/app/lib/api/base/base-clients.ts:84 | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.duplicate_one | frontend/app/components/Domain/Recipe/RecipeContextMenu/RecipeContextMenuContent.vue:404 |  |
|  | . | PUT | /api/recipes/{slug} | frontend | frontend/app/lib/api/user/recipes/recipe.ts:99 | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.update_one | frontend/app/components/Domain/Recipe/RecipePage/RecipePage.vue:475, frontend/app/composables/recipes/use-recipe.ts:28 | frontend/app/lib/api/base/base-clients.ts:72 |
|  | . | PUT | /api/recipes | frontend | frontend/app/lib/api/user/recipes/recipe.ts:292 | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.update_many |  |  |
|  | . | PATCH | /api/recipes | frontend | frontend/app/lib/api/user/recipes/recipe.ts:296 | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.patch_many | frontend/app/pages/group/data/recipes.vue:456 |  |
|  | . | PATCH | /api/recipes/{slug}/last-made | frontend | frontend/app/lib/api/user/recipes/recipe.ts:300 | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.update_last_made | frontend/app/components/Domain/Recipe/RecipeLastMade.vue:283, frontend/app/components/Domain/Recipe/RecipeLastMade.vue:313 |  |
|  | . | DELETE | /api/recipes/{slug} | frontend | frontend/app/lib/api/user/recipes/recipe.ts:99 | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.delete_one | frontend/app/components/Domain/Recipe/RecipeContextMenu/RecipeContextMenuContent.vue:372, frontend/app/components/Domain/Recipe/RecipePage/RecipePage.vue:502, frontend/app/composables/recipes/use-recipe.ts:21 | frontend/app/lib/api/base/base-clients.ts:80 |
|  | . | POST | /api/recipes/{slug}/image | frontend | frontend/app/lib/api/user/recipes/recipe.ts:150 | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.scrape_image_url | frontend/app/components/Domain/Recipe/RecipeImageUploadBtn.vue:126 |  |
|  | . | PUT | /api/recipes/{slug}/image | frontend | frontend/app/lib/api/user/recipes/recipe.ts:146 | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.update_recipe_image | frontend/app/components/Domain/Recipe/RecipePage/RecipePageParts/RecipePageEditorToolbar.vue:75 |  |
|  | . | DELETE | /api/recipes/{slug}/image | frontend | frontend/app/lib/api/user/recipes/recipe.ts:154 | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.delete_recipe_image | frontend/app/components/Domain/Recipe/RecipeImageUploadBtn.vue:113 |  |
|  | . | POST | /api/recipes/{slug}/assets | frontend | frontend/app/lib/api/user/recipes/recipe.ts:132 | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.upload_recipe_asset | frontend/app/components/Domain/Recipe/RecipeAssets.vue:307, frontend/app/components/Domain/Recipe/RecipePage/RecipePageParts/RecipePageInstructions.vue:972 |  |
|  | . | POST | /api/recipes/{slug}/assets/url | frontend | frontend/app/lib/api/user/recipes/recipe.ts:138 | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.create_recipe_asset_from_url | frontend/app/components/Domain/Recipe/RecipePage/RecipePageParts/RecipePageInstructions.vue:995 |  |
|  | . | GET | /api/recipes/{slug}/comments | frontend | frontend/app/lib/api/user/recipes/recipe-comments.ts:17 | mealie/routes/recipe/comments.py::RecipeCommentsController.get_recipe_comments |  |  |
|  | . | POST | /api/recipes/bulk-actions/tag | frontend | frontend/app/lib/api/user/recipe-bulk-actions.ts:34 | mealie/routes/recipe/bulk_actions.py::RecipeBulkActionsController.bulk_tag_recipes | frontend/app/pages/group/data/recipes.vue:399 |  |
|  | . | POST | /api/recipes/bulk-actions/settings | frontend | frontend/app/lib/api/user/recipe-bulk-actions.ts:30 | mealie/routes/recipe/bulk_actions.py::RecipeBulkActionsController.bulk_settings_recipes | frontend/app/pages/group/data/recipes.vue:440 |  |
|  | . | POST | /api/recipes/bulk-actions/categorize | frontend | frontend/app/lib/api/user/recipe-bulk-actions.ts:26 | mealie/routes/recipe/bulk_actions.py::RecipeBulkActionsController.bulk_categorize_recipes | frontend/app/pages/group/data/recipes.vue:410 |  |
|  | . | POST | /api/recipes/bulk-actions/delete | frontend | frontend/app/lib/api/user/recipe-bulk-actions.ts:38 | mealie/routes/recipe/bulk_actions.py::RecipeBulkActionsController.bulk_delete_recipes | frontend/app/pages/group/data/recipes.vue:420 |  |
|  | . | POST | /api/recipes/bulk-actions/export | frontend | frontend/app/lib/api/user/recipe-bulk-actions.ts:22 | mealie/routes/recipe/bulk_actions.py::RecipeBulkActionsController.bulk_export_recipes | frontend/app/pages/group/data/recipes.vue:380 |  |
|  | . | GET | /api/recipes/bulk-actions/export/{export_id}/download | frontend | frontend/app/components/Domain/Group/GroupExportData.vue:17 | mealie/routes/recipe/bulk_actions.py::RecipeBulkActionsController.get_exported_data_token | frontend/app/components/global/BaseButton.vue:197 | frontend/app/lib/api/user/utils.ts:8 |
|  | . | GET | /api/recipes/bulk-actions/export | frontend | frontend/app/lib/api/user/recipe-bulk-actions.ts:42 | mealie/routes/recipe/bulk_actions.py::RecipeBulkActionsController.get_exported_data | frontend/app/pages/group/data/recipes.vue:361 |  |
|  | . | DELETE | /api/recipes/bulk-actions/export/purge | frontend | frontend/app/lib/api/user/recipe-bulk-actions.ts:46 | mealie/routes/recipe/bulk_actions.py::RecipeBulkActionsController.purge_export_data | frontend/app/pages/group/data/recipes.vue:354 |  |
|  | . | GET | /api/recipes/shared/{token_id} | frontend | frontend/app/lib/api/public/shared.ts:12 | mealie/routes/recipe/shared_routes.py::get_shared_recipe | frontend/app/pages/g/[groupSlug]/shared/r/[id].vue:34 |  |
| link | . | GET | /api/recipes/shared/{token_id}/zip | frontend | frontend/app/lib/api/user/recipes/recipe-share.ts:9 | mealie/routes/recipe/shared_routes.py::get_shared_recipe_as_zip | frontend/app/components/Domain/Recipe/RecipeContextMenu/RecipeContextMenuContent.vue:389 |  |
|  | . | GET | /api/recipes/timeline/events | frontend | frontend/app/lib/api/user/recipes/recipe.ts:319 | mealie/routes/recipe/timeline_events.py::RecipeTimelineEventsController.get_all | frontend/app/components/Domain/Recipe/RecipeTimeline.vue:262 |  |
|  | . | POST | /api/recipes/timeline/events | frontend | frontend/app/lib/api/user/recipes/recipe.ts:304 | mealie/routes/recipe/timeline_events.py::RecipeTimelineEventsController.create_one | frontend/app/components/Domain/Recipe/RecipeLastMade.vue:266, frontend/app/components/Domain/Recipe/RecipeLastMade.vue:303 |  |
|  | . | PUT | /api/recipes/timeline/events/{item_id} | frontend | frontend/app/lib/api/user/recipes/recipe.ts:308 | mealie/routes/recipe/timeline_events.py::RecipeTimelineEventsController.update_one | frontend/app/components/Domain/Recipe/RecipeTimeline.vue:186 |  |
|  | . | DELETE | /api/recipes/timeline/events/{item_id} | frontend | frontend/app/lib/api/user/recipes/recipe.ts:315 | mealie/routes/recipe/timeline_events.py::RecipeTimelineEventsController.delete_one | frontend/app/components/Domain/Recipe/RecipeTimeline.vue:216 |  |
|  | . | PUT | /api/recipes/timeline/events/{item_id}/image | frontend | frontend/app/lib/api/user/recipes/recipe.ts:329 | mealie/routes/recipe/timeline_events.py::RecipeTimelineEventsController.update_event_image | frontend/app/components/Domain/Recipe/RecipeLastMade.vue:326, frontend/app/components/Domain/Recipe/RecipeTimeline.vue:195 |  |
|  | . | GET | /api/organizers/categories | frontend | frontend/app/lib/api/user/organizer-categories.ts:16 | mealie/routes/organizers/controller_categories.py::RecipeCategoryController.get_all | frontend/app/composables/store/use-category-store.ts:32 | frontend/app/lib/api/base/base-clients.ts:50 |
|  | . | POST | /api/organizers/categories | frontend | frontend/app/lib/api/user/organizer-categories.ts:16 | mealie/routes/organizers/controller_categories.py::RecipeCategoryController.create_one | frontend/app/composables/store/use-category-store.ts:32 | frontend/app/lib/api/base/base-clients.ts:68 |
|  | . | GET | /api/organizers/categories/empty | frontend | frontend/app/lib/api/user/organizer-categories.ts:24 | mealie/routes/organizers/controller_categories.py::RecipeCategoryController.get_all_empty | frontend/app/pages/group/data/categories.vue:242 |  |
|  | . | POST | /api/organizers/categories/merge | frontend | frontend/app/lib/api/user/organizer-categories.ts:28 | mealie/routes/organizers/controller_categories.py::RecipeCategoryController.merge_categories | frontend/app/pages/group/data/categories.vue:216 |  |
|  | . | PUT | /api/organizers/categories/{item_id} | frontend | frontend/app/lib/api/user/organizer-categories.ts:17 | mealie/routes/organizers/controller_categories.py::RecipeCategoryController.update_one | frontend/app/composables/store/use-category-store.ts:32 | frontend/app/lib/api/base/base-clients.ts:72 |
|  | . | DELETE | /api/organizers/categories/{item_id} | frontend | frontend/app/lib/api/user/organizer-categories.ts:17 | mealie/routes/organizers/controller_categories.py::RecipeCategoryController.delete_one | frontend/app/composables/store/use-category-store.ts:32 | frontend/app/lib/api/base/base-clients.ts:80 |
|  | . | GET | /api/organizers/categories/slug/{category_slug} | frontend | frontend/app/lib/api/user/organizer-categories.ts:20 | mealie/routes/organizers/controller_categories.py::RecipeCategoryController.get_one_by_slug |  |  |
|  | . | GET | /api/organizers/tags | frontend | frontend/app/lib/api/user/organizer-tags.ts:17 | mealie/routes/organizers/controller_tags.py::TagController.get_all | frontend/app/composables/store/use-tag-store.ts:32 | frontend/app/lib/api/base/base-clients.ts:50 |
|  | . | GET | /api/organizers/tags/empty | frontend | frontend/app/lib/api/user/organizer-tags.ts:25 | mealie/routes/organizers/controller_tags.py::TagController.get_empty_tags | frontend/app/pages/group/data/tags.vue:238 |  |
|  | . | POST | /api/organizers/tags/merge | frontend | frontend/app/lib/api/user/organizer-tags.ts:29 | mealie/routes/organizers/controller_tags.py::TagController.merge_tags | frontend/app/pages/group/data/tags.vue:216 |  |
|  | . | POST | /api/organizers/tags | frontend | frontend/app/lib/api/user/organizer-tags.ts:17 | mealie/routes/organizers/controller_tags.py::TagController.create_one | frontend/app/composables/store/use-tag-store.ts:32 | frontend/app/lib/api/base/base-clients.ts:68 |
|  | . | PUT | /api/organizers/tags/{item_id} | frontend | frontend/app/lib/api/user/organizer-tags.ts:18 | mealie/routes/organizers/controller_tags.py::TagController.update_one | frontend/app/composables/store/use-tag-store.ts:32 | frontend/app/lib/api/base/base-clients.ts:72 |
|  | . | DELETE | /api/organizers/tags/{item_id} | frontend | frontend/app/lib/api/user/organizer-tags.ts:18 | mealie/routes/organizers/controller_tags.py::TagController.delete_recipe_tag | frontend/app/composables/store/use-tag-store.ts:32 | frontend/app/lib/api/base/base-clients.ts:80 |
|  | . | GET | /api/organizers/tags/slug/{tag_slug} | frontend | frontend/app/lib/api/user/organizer-tags.ts:21 | mealie/routes/organizers/controller_tags.py::TagController.get_one_by_slug |  |  |
|  | . | GET | /api/organizers/tools | frontend | frontend/app/lib/api/user/organizer-tools.ts:16 | mealie/routes/organizers/controller_tools.py::RecipeToolController.get_all | frontend/app/composables/store/use-tool-store.ts:39, frontend/app/composables/recipes/use-recipe-tools.ts:24 | frontend/app/lib/api/base/base-clients.ts:50 |
|  | . | POST | /api/organizers/tools | frontend | frontend/app/lib/api/user/organizer-tools.ts:16 | mealie/routes/organizers/controller_tools.py::RecipeToolController.create_one | frontend/app/composables/store/use-tool-store.ts:39, frontend/app/composables/recipes/use-recipe-tools.ts:56 | frontend/app/lib/api/base/base-clients.ts:68 |
|  | . | GET | /api/organizers/tools/empty | frontend | frontend/app/lib/api/user/organizer-tools.ts:24 | mealie/routes/organizers/controller_tools.py::RecipeToolController.get_all_empty | frontend/app/pages/group/data/tools.vue:274 |  |
|  | . | POST | /api/organizers/tools/merge | frontend | frontend/app/lib/api/user/organizer-tools.ts:28 | mealie/routes/organizers/controller_tools.py::RecipeToolController.merge_tools | frontend/app/pages/group/data/tools.vue:252 |  |
|  | . | PUT | /api/organizers/tools/{item_id} | frontend | frontend/app/lib/api/user/organizer-tools.ts:17 | mealie/routes/organizers/controller_tools.py::RecipeToolController.update_one | frontend/app/composables/store/use-tool-store.ts:39, frontend/app/composables/recipes/use-recipe-tools.ts:68 | frontend/app/lib/api/base/base-clients.ts:72 |
|  | . | DELETE | /api/organizers/tools/{item_id} | frontend | frontend/app/lib/api/user/organizer-tools.ts:17 | mealie/routes/organizers/controller_tools.py::RecipeToolController.delete_one | frontend/app/composables/store/use-tool-store.ts:39, frontend/app/composables/recipes/use-recipe-tools.ts:77 | frontend/app/lib/api/base/base-clients.ts:80 |
|  | . | GET | /api/organizers/tools/slug/{tool_slug} | frontend | frontend/app/lib/api/user/organizer-tools.ts:20 | mealie/routes/organizers/controller_tools.py::RecipeToolController.get_one_by_slug |  |  |
|  | . | GET | /api/shared/recipes | frontend | frontend/app/lib/api/user/recipes/recipe-share.ts:13 | mealie/routes/shared/__init__.py::RecipeSharedController.get_all | frontend/app/components/Domain/Recipe/RecipeDialogShare.vue:200 | frontend/app/lib/api/base/base-clients.ts:50 |
|  | . | POST | /api/shared/recipes | frontend | frontend/app/lib/api/user/recipes/recipe-share.ts:13 | mealie/routes/shared/__init__.py::RecipeSharedController.create_one | frontend/app/components/Domain/Recipe/RecipeDialogShare.vue:184, frontend/app/components/Domain/Recipe/RecipeContextMenu/RecipeContextMenuContent.vue:382, frontend/app/composables/use-group-recipe-actions.ts:72 | frontend/app/lib/api/base/base-clients.ts:68 |
|  | . | DELETE | /api/shared/recipes/{item_id} | frontend | frontend/app/lib/api/user/recipes/recipe-share.ts:14 | mealie/routes/shared/__init__.py::RecipeSharedController.delete_one | frontend/app/components/Domain/Recipe/RecipeDialogShare.vue:195 | frontend/app/lib/api/base/base-clients.ts:80 |
|  | . | POST | /api/comments | frontend | frontend/app/lib/api/user/recipes/recipe-comments.ts:13 | mealie/routes/comments/__init__.py::RecipeCommentRoutes.create_one | frontend/app/components/Domain/Recipe/RecipePage/RecipePageParts/RecipePageComments.vue:102 | frontend/app/lib/api/base/base-clients.ts:68 |
|  | . | DELETE | /api/comments/{item_id} | frontend | frontend/app/lib/api/user/recipes/recipe-comments.ts:14 | mealie/routes/comments/__init__.py::RecipeCommentRoutes.delete_one | frontend/app/components/Domain/Recipe/RecipePage/RecipePageParts/RecipePageComments.vue:115 | frontend/app/lib/api/base/base-clients.ts:80 |
|  | . | POST | /api/parser/ingredient | frontend | frontend/app/lib/api/user/recipes/recipe.ts:288 | mealie/routes/parser/ingredient_parser.py::IngredientParserController.parse_ingredient | frontend/app/pages/admin/debug/parser.vue:194 |  |
|  | . | POST | /api/parser/ingredients | frontend | frontend/app/lib/api/user/recipes/recipe.ts:283 | mealie/routes/parser/ingredient_parser.py::IngredientParserController.parse_ingredients | frontend/app/composables/recipes/use-parse-ingredients-dialog.ts:232 |  |
|  | . | GET | /api/foods | frontend | frontend/app/lib/api/user/recipe-foods.ts:14 | mealie/routes/unit_and_foods/foods.py::IngredientFoodsController.get_all | frontend/app/composables/store/use-food-store.ts:40 | frontend/app/lib/api/base/base-clients.ts:50 |
|  | . | POST | /api/foods | frontend | frontend/app/lib/api/user/recipe-foods.ts:14 | mealie/routes/unit_and_foods/foods.py::IngredientFoodsController.create_one | frontend/app/composables/store/use-food-store.ts:40 | frontend/app/lib/api/base/base-clients.ts:68 |
|  | . | GET | /api/foods/empty | frontend | frontend/app/lib/api/user/recipe-foods.ts:18 | mealie/routes/unit_and_foods/foods.py::IngredientFoodsController.get_all_empty | frontend/app/pages/group/data/foods.vue:623 |  |
|  | . | PUT | /api/foods/merge | frontend | frontend/app/lib/api/user/recipe-foods.ts:22 | mealie/routes/unit_and_foods/foods.py::IngredientFoodsController.merge_one | frontend/app/pages/group/data/foods.vue:603 |  |
|  | . | PUT | /api/foods/{item_id} | frontend | frontend/app/lib/api/user/recipe-foods.ts:15 | mealie/routes/unit_and_foods/foods.py::IngredientFoodsController.update_one | frontend/app/composables/store/use-food-store.ts:40, frontend/app/pages/group/data/foods.vue:553 | frontend/app/lib/api/base/base-clients.ts:72 |
|  | . | DELETE | /api/foods/{item_id} | frontend | frontend/app/lib/api/user/recipe-foods.ts:15 | mealie/routes/unit_and_foods/foods.py::IngredientFoodsController.delete_one | frontend/app/composables/store/use-food-store.ts:40 | frontend/app/lib/api/base/base-clients.ts:80 |
|  | . | GET | /api/units | frontend | frontend/app/lib/api/user/recipe-units.ts:13 | mealie/routes/unit_and_foods/units.py::IngredientUnitsController.get_all | frontend/app/composables/store/use-unit-store.ts:37 | frontend/app/lib/api/base/base-clients.ts:50 |
|  | . | POST | /api/units | frontend | frontend/app/lib/api/user/recipe-units.ts:13 | mealie/routes/unit_and_foods/units.py::IngredientUnitsController.create_one | frontend/app/composables/store/use-unit-store.ts:37 | frontend/app/lib/api/base/base-clients.ts:68 |
|  | . | PUT | /api/units/merge | frontend | frontend/app/lib/api/user/recipe-units.ts:17 | mealie/routes/unit_and_foods/units.py::IngredientUnitsController.merge_one | frontend/app/pages/group/data/units.vue:421 |  |
|  | . | PUT | /api/units/{item_id} | frontend | frontend/app/lib/api/user/recipe-units.ts:14 | mealie/routes/unit_and_foods/units.py::IngredientUnitsController.update_one | frontend/app/composables/store/use-unit-store.ts:37 | frontend/app/lib/api/base/base-clients.ts:72 |
|  | . | DELETE | /api/units/{item_id} | frontend | frontend/app/lib/api/user/recipe-units.ts:14 | mealie/routes/unit_and_foods/units.py::IngredientUnitsController.delete_one | frontend/app/composables/store/use-unit-store.ts:37 | frontend/app/lib/api/base/base-clients.ts:80 |
|  | . | GET | /api/admin/about | frontend | frontend/app/lib/api/admin/admin-about.ts:16 | mealie/routes/admin/admin_about.py::AdminAboutController.get_app_info | frontend/app/pages/admin/site-settings.vue:530 |  |
|  | . | GET | /api/admin/about/statistics | frontend | frontend/app/lib/api/admin/admin-about.ts:20 | mealie/routes/admin/admin_about.py::AdminAboutController.get_app_statistics | frontend/app/pages/admin/site-settings.vue:377 |  |
|  | . | GET | /api/admin/about/check | frontend | frontend/app/lib/api/admin/admin-about.ts:24 | mealie/routes/admin/admin_about.py::AdminAboutController.check_app_config | frontend/app/pages/admin/site-settings.vue:372 |  |
|  | . | GET | /api/admin/users | frontend | frontend/app/lib/api/admin/admin-users.ts:14 | mealie/routes/admin/admin_management_users.py::AdminUserManagementRoutes.get_all | frontend/app/composables/use-user.ts:14 | frontend/app/lib/api/base/base-clients.ts:50 |
|  | . | POST | /api/admin/users | frontend | frontend/app/lib/api/admin/admin-users.ts:14 | mealie/routes/admin/admin_management_users.py::AdminUserManagementRoutes.create_one | frontend/app/pages/admin/manage/users/create.vue:143, frontend/app/composables/use-user.ts:43 | frontend/app/lib/api/base/base-clients.ts:68 |
|  | . | POST | /api/admin/users/unlock | frontend | frontend/app/lib/api/admin/admin-users.ts:18 | mealie/routes/admin/admin_management_users.py::AdminUserManagementRoutes.unlock_users | frontend/app/pages/admin/manage/users/index.vue:180 |  |
|  | . | GET | /api/admin/users/{item_id} | frontend | frontend/app/lib/api/admin/admin-users.ts:15 | mealie/routes/admin/admin_management_users.py::AdminUserManagementRoutes.get_one | frontend/app/pages/admin/manage/users/[id].vue:214 | frontend/app/lib/api/base/base-clients.ts:54 |
|  | . | PUT | /api/admin/users/{item_id} | frontend | frontend/app/lib/api/admin/admin-users.ts:15 | mealie/routes/admin/admin_management_users.py::AdminUserManagementRoutes.update_one | frontend/app/pages/admin/manage/users/[id].vue:229 | frontend/app/lib/api/base/base-clients.ts:72 |
|  | . | DELETE | /api/admin/users/{item_id} | frontend | frontend/app/lib/api/admin/admin-users.ts:15 | mealie/routes/admin/admin_management_users.py::AdminUserManagementRoutes.delete_one | frontend/app/composables/use-user.ts:57 | frontend/app/lib/api/base/base-clients.ts:80 |
|  | . | POST | /api/admin/users/password-reset-token | frontend | frontend/app/lib/api/admin/admin-users.ts:22 | mealie/routes/admin/admin_management_users.py::AdminUserManagementRoutes.generate_token | frontend/app/pages/admin/manage/users/[id].vue:240 |  |
|  | . | GET | /api/admin/households | frontend | frontend/app/lib/api/admin/admin-households.ts:12 | mealie/routes/admin/admin_management_households.py::AdminHouseholdManagementRoutes.get_all | frontend/app/composables/use-households.ts:68 | frontend/app/lib/api/base/base-clients.ts:50 |
|  | . | POST | /api/admin/households | frontend | frontend/app/lib/api/admin/admin-households.ts:12 | mealie/routes/admin/admin_management_households.py::AdminHouseholdManagementRoutes.create_one | frontend/app/composables/use-households.ts:94 | frontend/app/lib/api/base/base-clients.ts:68 |
|  | . | GET | /api/admin/households/{item_id} | frontend | frontend/app/lib/api/admin/admin-households.ts:13 | mealie/routes/admin/admin_management_households.py::AdminHouseholdManagementRoutes.get_one | frontend/app/pages/admin/manage/households/[id].vue:100, frontend/app/pages/admin/setup.vue:529 | frontend/app/lib/api/base/base-clients.ts:54 |
|  | . | PUT | /api/admin/households/{item_id} | frontend | frontend/app/lib/api/admin/admin-households.ts:13 | mealie/routes/admin/admin_management_households.py::AdminHouseholdManagementRoutes.update_one | frontend/app/pages/admin/manage/households/[id].vue:114, frontend/app/pages/admin/setup.vue:547 | frontend/app/lib/api/base/base-clients.ts:72 |
|  | . | DELETE | /api/admin/households/{item_id} | frontend | frontend/app/lib/api/admin/admin-households.ts:13 | mealie/routes/admin/admin_management_households.py::AdminHouseholdManagementRoutes.delete_one | frontend/app/composables/use-households.ts:86 | frontend/app/lib/api/base/base-clients.ts:80 |
|  | . | GET | /api/admin/groups | frontend | frontend/app/lib/api/user/groups.ts:27 | mealie/routes/admin/admin_management_groups.py::AdminGroupManagementRoutes.get_all | frontend/app/composables/use-groups.ts:83 | frontend/app/lib/api/base/base-clients.ts:50 |
|  | . | POST | /api/admin/groups | frontend | frontend/app/lib/api/user/groups.ts:27 | mealie/routes/admin/admin_management_groups.py::AdminGroupManagementRoutes.create_one | frontend/app/composables/use-groups.ts:109 | frontend/app/lib/api/base/base-clients.ts:68 |
|  | . | GET | /api/admin/groups/{item_id} | frontend | frontend/app/lib/api/user/groups.ts:28 | mealie/routes/admin/admin_management_groups.py::AdminGroupManagementRoutes.get_one | frontend/app/pages/admin/setup.vue:504 | frontend/app/lib/api/base/base-clients.ts:54 |
|  | . | GET | /api/admin/groups/{item_id} | frontend | frontend/app/lib/api/admin/admin-groups.ts:14 | mealie/routes/admin/admin_management_groups.py::AdminGroupManagementRoutes.get_one | frontend/app/pages/admin/manage/groups/[id].vue:94 | frontend/app/lib/api/base/base-clients.ts:54 |
|  | . | PUT | /api/admin/groups/{item_id} | frontend | frontend/app/lib/api/admin/admin-groups.ts:14 | mealie/routes/admin/admin_management_groups.py::AdminGroupManagementRoutes.update_one | frontend/app/pages/admin/manage/groups/[id].vue:108 | frontend/app/lib/api/base/base-clients.ts:72 |
|  | . | PUT | /api/admin/groups/{item_id} | frontend | frontend/app/lib/api/user/groups.ts:28 | mealie/routes/admin/admin_management_groups.py::AdminGroupManagementRoutes.update_one | frontend/app/pages/admin/setup.vue:521 | frontend/app/lib/api/base/base-clients.ts:72 |
|  | . | DELETE | /api/admin/groups/{item_id} | frontend | frontend/app/lib/api/user/groups.ts:28 | mealie/routes/admin/admin_management_groups.py::AdminGroupManagementRoutes.delete_one | frontend/app/composables/use-groups.ts:101 | frontend/app/lib/api/base/base-clients.ts:80 |
|  | . | POST | /api/admin/groups/{group_id}/ai-providers/providers | frontend | frontend/app/lib/api/admin/admin-ai-providers.ts:21 | mealie/routes/admin/admin_management_ai_providers.py::AdminGroupAIProviderController.create_ai_provider | frontend/app/pages/admin/manage/groups/[id].vue:124 |  |
|  | . | GET | /api/admin/groups/{group_id}/ai-providers/providers/{provider_id} | frontend | frontend/app/lib/api/admin/admin-ai-providers.ts:25 | mealie/routes/admin/admin_management_ai_providers.py::AdminGroupAIProviderController.get_ai_provider |  |  |
|  | . | PUT | /api/admin/groups/{group_id}/ai-providers/providers/{provider_id} | frontend | frontend/app/lib/api/admin/admin-ai-providers.ts:29 | mealie/routes/admin/admin_management_ai_providers.py::AdminGroupAIProviderController.update_ai_provider | frontend/app/pages/admin/manage/groups/[id].vue:136 |  |
|  | . | DELETE | /api/admin/groups/{group_id}/ai-providers/providers/{provider_id} | frontend | frontend/app/lib/api/admin/admin-ai-providers.ts:33 | mealie/routes/admin/admin_management_ai_providers.py::AdminGroupAIProviderController.delete_ai_provider | frontend/app/pages/admin/manage/groups/[id].vue:148 |  |
|  | . | GET | /api/admin/groups/{group_id}/ai-providers/prompts | frontend | frontend/app/lib/api/admin/admin-ai-providers.ts:37 | mealie/routes/admin/admin_management_ai_providers.py::AdminGroupAIProviderController.get_ai_prompts | frontend/app/composables/use-ai-providers.ts:110 |  |
|  | . | PUT | /api/admin/groups/{group_id}/ai-providers/prompts/{prompt_name} | frontend | frontend/app/lib/api/admin/admin-ai-providers.ts:41 | mealie/routes/admin/admin_management_ai_providers.py::AdminGroupAIProviderController.update_ai_prompt | frontend/app/composables/use-ai-providers.ts:117 |  |
|  | . | DELETE | /api/admin/groups/{group_id}/ai-providers/prompts/{prompt_name} | frontend | frontend/app/lib/api/admin/admin-ai-providers.ts:45 | mealie/routes/admin/admin_management_ai_providers.py::AdminGroupAIProviderController.delete_ai_prompt | frontend/app/composables/use-ai-providers.ts:124 |  |
|  | . | POST | /api/admin/email | frontend | frontend/app/lib/api/user/email.ts:15 | mealie/routes/admin/admin_email.py::AdminEmailController.send_test_email | frontend/app/pages/admin/site-settings.vue:498 |  |
|  | . | GET | /api/admin/backups | frontend | frontend/app/lib/api/admin/admin-backups.ts:15 | mealie/routes/admin/admin_backups.py::AdminBackupController.get_all | frontend/app/pages/admin/backups.vue:176 |  |
|  | . | POST | /api/admin/backups | frontend | frontend/app/lib/api/admin/admin-backups.ts:19 | mealie/routes/admin/admin_backups.py::AdminBackupController.create_one | frontend/app/pages/admin/backups.vue:184 |  |
|  | . | GET | /api/admin/backups/{file_name} | frontend | frontend/app/lib/api/admin/admin-backups.ts:23 | mealie/routes/admin/admin_backups.py::AdminBackupController.get_one |  |  |
|  | . | GET | /api/admin/backups/{file_name} | frontend | frontend/app/pages/admin/backups.vue:129 | mealie/routes/admin/admin_backups.py::AdminBackupController.get_one |  | frontend/app/lib/api/user/utils.ts:8 |
|  | . | DELETE | /api/admin/backups/{file_name} | frontend | frontend/app/lib/api/admin/admin-backups.ts:27 | mealie/routes/admin/admin_backups.py::AdminBackupController.delete_one | frontend/app/pages/admin/backups.vue:217 |  |
|  | . | POST | /api/admin/backups/upload | frontend | frontend/app/pages/admin/backups.vue:93 | mealie/routes/admin/admin_backups.py::AdminBackupController.upload_one | frontend/app/components/global/AppButtonUpload.vue:119 | frontend/app/lib/api/user/upload.ts:6 |
|  | . | POST | /api/admin/backups/{file_name}/restore | frontend | frontend/app/lib/api/admin/admin-backups.ts:31 | mealie/routes/admin/admin_backups.py::AdminBackupController.import_one | frontend/app/pages/admin/backups.vue:198 |  |
|  | . | GET | /api/admin/maintenance | frontend | frontend/app/lib/api/admin/admin-maintenance.ts:17 | mealie/routes/admin/admin_maintenance.py::AdminMaintenanceController.get_maintenance_summary | frontend/app/pages/admin/maintenance/index.vue:134 |  |
|  | . | GET | /api/admin/maintenance/storage | frontend | frontend/app/lib/api/admin/admin-maintenance.ts:21 | mealie/routes/admin/admin_maintenance.py::AdminMaintenanceController.get_storage_details | frontend/app/pages/admin/maintenance/index.vue:183 |  |
|  | . | POST | /api/admin/maintenance/clean/images | frontend | frontend/app/lib/api/admin/admin-maintenance.ts:29 | mealie/routes/admin/admin_maintenance.py::AdminMaintenanceController.clean_images | frontend/app/pages/admin/maintenance/index.vue:203 |  |
|  | . | POST | /api/admin/maintenance/clean/temp | frontend | frontend/app/lib/api/admin/admin-maintenance.ts:25 | mealie/routes/admin/admin_maintenance.py::AdminMaintenanceController.clean_temp | frontend/app/pages/admin/maintenance/index.vue:209 |  |
|  | . | POST | /api/admin/maintenance/clean/recipe-folders | frontend | frontend/app/lib/api/admin/admin-maintenance.ts:33 | mealie/routes/admin/admin_maintenance.py::AdminMaintenanceController.clean_recipe_folders | frontend/app/pages/admin/maintenance/index.vue:197 |  |
|  | . | POST | /api/admin/debug/openai/{provider_id} | frontend | frontend/app/lib/api/admin/admin-debug.ts:19 | mealie/routes/admin/admin_debug.py::AdminDebugController.debug_openai | frontend/app/pages/admin/debug/ai-providers.vue:177 |  |
|  | . | GET | /api/media/docker/validate.txt | frontend | frontend/app/lib/api/admin/admin-about.ts:28 | mealie/routes/media/__init__.py::get_validation_text |  |  |
|  | . | GET | /api/validators/group | frontend | frontend/app/lib/api/public/validators.ts:15 | mealie/routes/validators/validators.py::validate_group | frontend/app/pages/register/index.vue:392 |  |
|  | . | GET | /api/validators/user/name | frontend | frontend/app/lib/api/public/validators.ts:19 | mealie/routes/validators/validators.py::validate_user | frontend/app/composables/use-users/user-registration-form.ts:43 |  |
|  | . | GET | /api/validators/user/email | frontend | frontend/app/lib/api/public/validators.ts:23 | mealie/routes/validators/validators.py::validate_user_email | frontend/app/composables/use-users/user-registration-form.ts:50 |  |
|  | . | GET | /api/explore/groups/{group_slug}/foods | frontend | frontend/app/lib/api/public/explore/foods.ts:17 | mealie/routes/explore/controller_public_foods.py::PublicFoodsController.get_all | frontend/app/composables/store/use-food-store.ts:45 | frontend/app/lib/api/base/base-clients.ts:50 |
|  | . | GET | /api/explore/groups/{group_slug}/households | frontend | frontend/app/lib/api/public/explore/households.ts:17 | mealie/routes/explore/controller_public_households.py::PublicHouseholdsController.get_all | frontend/app/composables/store/use-household-store.ts:27 | frontend/app/lib/api/base/base-clients.ts:50 |
|  | . | GET | /api/explore/groups/{group_slug}/organizers/categories | frontend | frontend/app/lib/api/public/explore/organizers.ts:21 | mealie/routes/explore/controller_public_organizers.py::PublicCategoriesController.get_all | frontend/app/composables/store/use-category-store.ts:37 | frontend/app/lib/api/base/base-clients.ts:50 |
|  | . | GET | /api/explore/groups/{group_slug}/organizers/tags | frontend | frontend/app/lib/api/public/explore/organizers.ts:31 | mealie/routes/explore/controller_public_organizers.py::PublicTagsController.get_all | frontend/app/composables/store/use-tag-store.ts:37 | frontend/app/lib/api/base/base-clients.ts:50 |
|  | . | GET | /api/explore/groups/{group_slug}/organizers/tools | frontend | frontend/app/lib/api/public/explore/organizers.ts:41 | mealie/routes/explore/controller_public_organizers.py::PublicToolsController.get_all | frontend/app/composables/store/use-tool-store.ts:44 | frontend/app/lib/api/base/base-clients.ts:50 |
|  | . | GET | /api/explore/groups/{group_slug}/cookbooks | frontend | frontend/app/lib/api/public/explore/cookbooks.ts:17 | mealie/routes/explore/controller_public_cookbooks.py::PublicCookbooksController.get_all | frontend/app/composables/store/use-cookbook-store.ts:38 | frontend/app/lib/api/base/base-clients.ts:50 |
|  | . | GET | /api/explore/groups/{group_slug}/cookbooks/{item_id} | frontend | frontend/app/lib/api/public/explore/cookbooks.ts:18 | mealie/routes/explore/controller_public_cookbooks.py::PublicCookbooksController.get_one | frontend/app/composables/use-group-cookbooks.ts:11 | frontend/app/lib/api/base/base-clients.ts:54 |
|  | . | GET | /api/explore/groups/{group_slug}/recipes | frontend | frontend/app/lib/api/public/explore/recipes.ts:19 | mealie/routes/explore/controller_public_recipes.py::PublicRecipesController.get_all | frontend/app/composables/recipes/use-recipes.ts:63 | frontend/app/lib/api/base/base-clients.ts:50 |
|  | . | GET | /api/explore/groups/{group_slug}/recipes | frontend | frontend/app/lib/api/public/explore/recipes.ts:25 | mealie/routes/explore/controller_public_recipes.py::PublicRecipesController.get_all | frontend/app/composables/recipes/use-recipe-search.ts:28 |  |
|  | . | GET | /api/explore/groups/{group_slug}/recipes/suggestions | frontend | frontend/app/lib/api/public/explore/recipes.ts:30 | mealie/routes/explore/controller_public_recipes.py::PublicRecipesController.suggest_recipes | frontend/app/pages/g/[groupSlug]/recipes/finder/index.vue:638 |  |
|  | . | GET | /api/explore/groups/{group_slug}/recipes/{recipe_slug} | frontend | frontend/app/lib/api/public/explore/recipes.ts:20 | mealie/routes/explore/controller_public_recipes.py::PublicRecipesController.get_recipe | frontend/app/pages/g/[groupSlug]/r/[slug]/index.vue:40 | frontend/app/lib/api/base/base-clients.ts:54 |
| image address | . | GET | /api/media/recipes/{recipe_id}/images/{file_name} | frontend | frontend/app/composables/api/static-routes.ts:11 | mealie/routes/media/media_recipe.py::get_recipe_img |  |  |
| image address | . | GET | /api/media/recipes/{recipe_id}/images/{file_name} | frontend | frontend/app/composables/api/static-routes.ts:15 | mealie/routes/media/media_recipe.py::get_recipe_img |  |  |
| image address | . | GET | /api/media/recipes/{recipe_id}/images/{file_name} | frontend | frontend/app/composables/api/static-routes.ts:21 | mealie/routes/media/media_recipe.py::get_recipe_img |  |  |
| address in page metadata | . | GET | /api/media/recipes/{recipe_id}/images/{file_name} | . | mealie/routes/spa/__init__.py:148 | mealie/routes/media/media_recipe.py::get_recipe_img |  |  |
| image address | . | GET | /api/media/recipes/{recipe_id}/images/timeline/{timeline_event_id}/{file_name} | frontend | frontend/app/composables/api/static-routes.ts:27 | mealie/routes/media/media_recipe.py::get_recipe_timeline_event_img |  |  |
| image address | . | GET | /api/media/recipes/{recipe_id}/images/timeline/{timeline_event_id}/{file_name} | frontend | frontend/app/composables/api/static-routes.ts:31 | mealie/routes/media/media_recipe.py::get_recipe_timeline_event_img |  |  |
| image address | . | GET | /api/media/recipes/{recipe_id}/images/timeline/{timeline_event_id}/{file_name} | frontend | frontend/app/composables/api/static-routes.ts:35 | mealie/routes/media/media_recipe.py::get_recipe_timeline_event_img |  |  |
| link | . | GET | /api/media/recipes/{recipe_id}/assets/{file_name} | frontend | frontend/app/composables/api/static-routes.ts:39 | mealie/routes/media/media_recipe.py::get_recipe_asset |  |  |
| image address | . | GET | /api/media/users/{user_id}/{file_name} | frontend | frontend/app/components/Domain/User/UserAvatar.vue:75 | mealie/routes/media/media_user.py::get_user_image |  |  |
| new window | . | GET | /api/utils/download | frontend | frontend/app/lib/api/user/utils.ts:16 | mealie/routes/utility_routes.py::download_file | frontend/app/components/global/BaseButton.vue:197 |  |
| address given to the client | . | GET | /api/app/about/branding-logo | . | mealie/routes/app/app_about.py:53 | mealie/routes/app/app_about.py::get_app_branding_logo |  |  |
| link | . | GET | /g/{group_slug}/shared/r/{token_id} | frontend | frontend/app/components/Domain/Recipe/RecipeDialogShare.vue:212 | mealie/routes/spa/__init__.py::serve_shared_recipe_with_meta |  |  |
| proxy | . | * | /api/** | frontend | frontend/server/api/[...].ts:11 | mealie/routes/__init__.py |  |  |
| proxy | . | * | /docs | frontend | frontend/server/routes/docs.ts:8 | mealie/app.py |  |  |

## 11. Calls to external services

| to | what | caller | used_by |
| --- | --- | --- | --- |
| Recipe websites | request of a page or image, with browser impersonation, redirects followed and private addresses refused | mealie/pkgs/safehttp/fetch.py:186 | mealie/services/scraper/recipe_scraper.py:77, mealie/services/scraper/fetch.py:18, mealie/services/recipe/recipe_data_service.py:34, mealie/services/recipe/recipe_data_service.py:133, mealie/services/recipe/import_workflow/steps/compile_source.py:101 |
| Scraper proxy | the same request through SCRAPER_PROXY_URL | mealie/pkgs/safehttp/fetch.py:119 |  |
| FlareSolverr | POST {SCRAPER_FLARESOLVERR_URL}/v1 with the address to render | mealie/pkgs/safehttp/flaresolverr.py:45 |  |
| Video platforms | video information, subtitles and audio with yt-dlp | mealie/services/openai/transcription.py:90 |  |
| openai | chat completion with a response schema, text and images | mealie/services/openai/openai.py:500 |  |
| openai | audio transcription | mealie/services/openai/openai.py:564 |  |
| openai | transcription of a silent file, to test a provider | mealie/services/openai/openai.py:270 |  |
| SMTP server | connection with SSL | mealie/services/email/email_senders.py:105 |  |
| SMTP server | connection, with STARTTLS when configured | mealie/services/email/email_senders.py:111 |  |
| LDAP server | connection | mealie/core/security/providers/ldap_provider.py:126 |  |
| LDAP server | bind of the query user | mealie/core/security/providers/ldap_provider.py:138 |  |
| LDAP server | search of the user | mealie/core/security/providers/ldap_provider.py:72 |  |
| LDAP server | bind with the user's password | mealie/core/security/providers/ldap_provider.py:152 |  |
| LDAP server | search with the admin filter | mealie/core/security/providers/ldap_provider.py:194 |  |
| OpenID Connect provider | authorization redirect | mealie/routes/auth/auth.py:302 |  |
| OpenID Connect provider | exchange of the authorization code | mealie/routes/auth/auth.py:315 |  |
| OpenID Connect provider | user info | mealie/routes/auth/auth.py:326 |  |
| OpenID Connect provider | discovery document | mealie/routes/auth/auth.py:353 |  |
| OpenID Connect provider | exchange of a native client's code | mealie/routes/auth/auth.py:384 |  |
| OpenID Connect provider | user info of a native client | mealie/routes/auth/auth.py:403 |  |
| OpenID Connect provider | discovery document at logout | mealie/routes/auth/auth.py:209 |  |
| OpenID Connect provider | profile picture named by a claim | mealie/core/security/providers/openid_provider.py:244 |  |
| Notification services | Apprise notification | mealie/services/event_bus_service/publisher.py:48 |  |
| Webhook receivers | POST of the event with the meal plan | mealie/services/event_bus_service/publisher.py:62 |  |
| Recipe action targets | POST of the recipe in the background | mealie/routes/households/controller_group_recipe_actions.py:116 |  |
| github | GET the latest release of the project | mealie/core/release_checker.py:23 |  |
| github | index and archive of the NLTK data at image build | docker/setup_nltk_data.sh:22 |  |
| crowdin | GET the projects | dev/code-generation/gen_ts_locales.py:68 |  |
| crowdin | GET the project | dev/code-generation/gen_ts_locales.py:71 |  |
| crowdin | GET the progress of the languages | dev/code-generation/gen_ts_locales.py:79 |  |
| crowdin | requests that list and remove approvals | dev/code-generation/gen_ts_locales.py:89 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | holds |
| --- | --- | --- | --- | --- | --- | --- |
| database/recipes | SQLAlchemy table, with recipes_ingredients, recipe_instructions, notes, recipe_nutrition, recipe_settings, recipe_assets and api_extras | mealie/db/models/recipe/recipe.py:42 | entità | mealie/services/recipe/recipe_service.py::RecipeService.create_one, mealie/services/recipe/recipe_service.py::RecipeService.update_one, mealie/services/recipe/recipe_service.py::RecipeService.patch_one, mealie/services/recipe/recipe_service.py::RecipeService.delete_many, mealie/services/recipe/recipe_service.py::RecipeService.duplicate_one, mealie/services/recipe/recipe_bulk_service.py::assign_tags, mealie/services/recipe/recipe_bulk_service.py::assign_categories, mealie/services/recipe/recipe_bulk_service.py::set_settings | mealie/routes/recipe/recipe_crud_routes.py::RecipeController.get_all, mealie/routes/recipe/recipe_crud_routes.py::RecipeController.suggest_recipes, mealie/routes/explore/controller_public_recipes.py::PublicRecipesController.get_all, mealie/routes/spa/__init__.py::serve_recipe_with_meta, mealie/routes/households/controller_mealplan.py::GroupMealplanController._get_random_recipes_from_mealplan, mealie/scripts/reprocess_images.py::fetch_recipe_ids |  |
| database/ingredient_foods | SQLAlchemy table, with aliases, substitutions and extras | mealie/db/models/recipe/ingredient.py:212 | entità | mealie/routes/unit_and_foods/foods.py::IngredientFoodsController, mealie/repos/seed/seeders.py::IngredientFoodsSeeder, mealie/services/recipe/recipe_service.py::RecipeService._transform_food | mealie/routes/unit_and_foods/foods.py::IngredientFoodsController, mealie/routes/explore/controller_public_foods.py::PublicFoodsController, mealie/services/parser_services/_base.py |  |
| database/ingredient_units | SQLAlchemy table, with aliases | mealie/db/models/recipe/ingredient.py:91 | entità | mealie/routes/unit_and_foods/units.py::IngredientUnitsController, mealie/repos/seed/seeders.py::IngredientUnitsSeeder, mealie/services/recipe/recipe_service.py::RecipeService._transform_unit | mealie/routes/unit_and_foods/units.py::IngredientUnitsController, mealie/services/parser_services/_base.py |  |
| database/categories | SQLAlchemy table | mealie/db/models/recipe/category.py:54 | entità | mealie/routes/organizers/controller_categories.py::RecipeCategoryController, mealie/services/recipe/recipe_service.py::RecipeService._transform_category_or_tag | mealie/routes/organizers/controller_categories.py::RecipeCategoryController, mealie/routes/explore/controller_public_organizers.py::PublicCategoriesController |  |
| database/tags | SQLAlchemy table | mealie/db/models/recipe/tag.py:46 | entità | mealie/routes/organizers/controller_tags.py::TagController, mealie/services/recipe/recipe_service.py::RecipeService._transform_category_or_tag | mealie/routes/organizers/controller_tags.py::TagController, mealie/routes/explore/controller_public_organizers.py::PublicTagsController |  |
| database/tools | SQLAlchemy table | mealie/db/models/recipe/tool.py:42 | entità | mealie/routes/organizers/controller_tools.py::RecipeToolController, mealie/services/recipe/recipe_service.py::RecipeService._transform_tool | mealie/routes/organizers/controller_tools.py::RecipeToolController, mealie/routes/explore/controller_public_organizers.py::PublicToolsController |  |
| database/multi_purpose_labels | SQLAlchemy table | mealie/db/models/recipe/labels.py:18 | entità | mealie/services/group_services/labels_service.py::MultiPurposeLabelService, mealie/routes/groups/controller_labels.py::MultiPurposeLabelsController | mealie/routes/groups/controller_labels.py::MultiPurposeLabelsController, mealie/services/household_services/shopping_lists.py::create_one_list |  |
| database/recipe_comments | SQLAlchemy table | mealie/db/models/recipe/comment.py:17 | entità | mealie/routes/comments/__init__.py::RecipeCommentRoutes | mealie/routes/comments/__init__.py::RecipeCommentRoutes, mealie/routes/recipe/comments.py::RecipeCommentsController |  |
| database/recipe_timeline_events | SQLAlchemy table | mealie/db/models/recipe/recipe_timeline.py:20 | entità | mealie/routes/recipe/timeline_events.py::RecipeTimelineEventsController, mealie/services/recipe/recipe_service.py::RecipeService.create_one, mealie/services/scheduler/tasks/create_timeline_events.py::create_mealplan_timeline_events | mealie/routes/recipe/timeline_events.py::RecipeTimelineEventsController, mealie/services/scheduler/tasks/create_timeline_events.py::create_mealplan_timeline_events |  |
| database/recipe_share_tokens | SQLAlchemy table | mealie/db/models/recipe/shared.py:22 | entità | mealie/routes/shared/__init__.py::RecipeSharedController, mealie/routes/recipe/shared_routes.py::get_shared_recipe, mealie/services/scheduler/tasks/purge_expired_share_tokens.py::purge_expired_tokens | mealie/routes/shared/__init__.py::RecipeSharedController, mealie/routes/recipe/shared_routes.py::get_shared_recipe, mealie/routes/spa/__init__.py::serve_shared_recipe_with_meta |  |
| database/users_to_recipes | SQLAlchemy table | mealie/db/models/users/user_to_recipe.py:18 | entità | mealie/routes/users/ratings.py::UserRatingsController.set_rating, mealie/services/recipe/recipe_service.py::RecipeService.create_one | mealie/routes/users/ratings.py::UserRatingsController, mealie/routes/users/crud.py::UserController |  |
| database/households_to_recipes | SQLAlchemy table | mealie/db/models/household/household_to_recipe.py:20 | entità | mealie/services/household_services/household_service.py::HouseholdService.set_household_recipe | mealie/services/household_services/household_service.py::HouseholdService.get_household_recipe |  |
| database/users | SQLAlchemy table | mealie/db/models/users/users.py:52 | entità | mealie/services/user_services/registration_service.py::RegistrationService, mealie/routes/users/crud.py::UserController, mealie/routes/users/images.py::UserImageController, mealie/routes/admin/admin_management_users.py::AdminUserManagementRoutes, mealie/core/security/providers/credentials_provider.py::CredentialsProvider, mealie/core/security/providers/ldap_provider.py::LDAPProvider, mealie/core/security/providers/openid_provider.py::OpenIDProvider, mealie/core/security/providers/reverse_proxy_provider.py::ReverseProxyProvider, mealie/services/user_services/user_service.py::UserService, mealie/services/user_services/password_reset_service.py::PasswordResetService, mealie/repos/seed/init_users.py::default_user_init, mealie/scripts/make_admin.py::main, mealie/scripts/change_password.py::main | mealie/core/dependencies/dependencies.py::get_current_user, mealie/core/security/providers/auth_provider.py::AuthProvider, mealie/routes/app/app_about.py::get_startup_info, mealie/db/init_db.py::main |  |
| database/long_live_tokens | SQLAlchemy table | mealie/db/models/users/users.py:28 | entità | mealie/routes/users/api_tokens.py::UserApiTokensController | mealie/core/dependencies/dependencies.py::validate_long_live_token |  |
| database/password_reset_tokens | SQLAlchemy table | mealie/db/models/users/password_reset.py:14 | entità | mealie/services/user_services/password_reset_service.py::PasswordResetService, mealie/services/scheduler/tasks/purge_password_reset.py::purge_password_reset_tokens | mealie/services/user_services/password_reset_service.py::_get_valid_token |  |
| database/groups | SQLAlchemy table, with group_preferences | mealie/db/models/group/group.py:33, mealie/db/models/group/preferences.py:16 | entità | mealie/services/group_services/group_service.py::GroupService.create_group, mealie/routes/groups/controller_group_self_service.py::GroupSelfServiceController, mealie/routes/admin/admin_management_groups.py::AdminGroupManagementRoutes | mealie/routes/groups/controller_group_self_service.py::GroupSelfServiceController, mealie/core/dependencies/dependencies.py::get_public_group, mealie/routes/app/app_about.py::get_app_info |  |
| database/households | SQLAlchemy table, with household_preferences | mealie/db/models/household/household.py:29, mealie/db/models/household/preferences.py:17 | entità | mealie/services/household_services/household_service.py::HouseholdService.create_household, mealie/routes/households/controller_household_self_service.py::HouseholdSelfServiceController, mealie/routes/households/controller_mealplan_ical.py::MealplanICalController, mealie/routes/admin/admin_management_households.py::AdminHouseholdManagementRoutes | mealie/routes/groups/controller_group_households.py::GroupHouseholdsController, mealie/services/household_services/mealplan_ical_service.py::get_feed, mealie/routes/explore/controller_public_households.py::PublicHouseholdsController |  |
| database/invite_tokens | SQLAlchemy table | mealie/db/models/household/invite_tokens.py:16 | entità | mealie/routes/households/controller_invitations.py::GroupInvitationsController.create_invite_token, mealie/services/user_services/registration_service.py::RegistrationService.register_user, mealie/services/scheduler/tasks/purge_registration.py::purge_group_registration | mealie/routes/households/controller_invitations.py::GroupInvitationsController.get_invite_tokens, mealie/services/user_services/registration_service.py::RegistrationService.register_user |  |
| database/group_meal_plans | SQLAlchemy table | mealie/db/models/household/mealplan.py:56 | entità | mealie/routes/households/controller_mealplan.py::GroupMealplanController | mealie/routes/households/controller_mealplan.py::GroupMealplanController, mealie/services/household_services/mealplan_ical_service.py::get_feed, mealie/services/event_bus_service/event_bus_listeners.py::WebhookEventListener, mealie/services/scheduler/tasks/create_timeline_events.py::create_mealplan_timeline_events |  |
| database/group_meal_plan_rules | SQLAlchemy table | mealie/db/models/household/mealplan.py:31 | entità | mealie/routes/households/controller_mealplan_rules.py::GroupMealplanConfigController | mealie/routes/households/controller_mealplan_rules.py::GroupMealplanConfigController, mealie/routes/households/controller_mealplan.py::GroupMealplanController._get_random_recipes_from_mealplan |  |
| database/shopping_lists | SQLAlchemy table, with recipe references, label settings and extras | mealie/db/models/household/shopping_list.py:149 | entità | mealie/routes/households/controller_shopping_lists.py::ShoppingListController, mealie/services/household_services/shopping_lists.py::ShoppingListService, mealie/services/group_services/labels_service.py::MultiPurposeLabelService | mealie/routes/households/controller_shopping_lists.py::ShoppingListController, mealie/services/scheduler/tasks/delete_old_checked_shopping_list_items.py::delete_old_checked_list_items |  |
| database/shopping_list_items | SQLAlchemy table, with recipe references and extras | mealie/db/models/household/shopping_list.py:51 | entità | mealie/services/household_services/shopping_lists.py::ShoppingListService.bulk_create_items, mealie/services/household_services/shopping_lists.py::ShoppingListService.bulk_update_items, mealie/services/household_services/shopping_lists.py::ShoppingListService.bulk_delete_items | mealie/routes/households/controller_shopping_lists.py::ShoppingListItemController |  |
| database/cookbooks | SQLAlchemy table | mealie/db/models/household/cookbook.py:19 | entità | mealie/routes/households/controller_cookbooks.py::GroupCookbookController | mealie/routes/households/controller_cookbooks.py::GroupCookbookController, mealie/routes/explore/controller_public_cookbooks.py::PublicCookbooksController, mealie/routes/recipe/recipe_crud_routes.py::RecipeController.get_all |  |
| database/recipe_actions | SQLAlchemy table | mealie/db/models/household/recipe_action.py:16 | entità | mealie/routes/households/controller_group_recipe_actions.py::GroupRecipeActionController | mealie/routes/households/controller_group_recipe_actions.py::GroupRecipeActionController.trigger_action |  |
| database/group_events_notifiers | SQLAlchemy table, with group_events_notifier_options | mealie/db/models/household/events.py:61 | entità | mealie/routes/households/controller_group_notifications.py::GroupEventsNotifierController | mealie/routes/households/controller_group_notifications.py::GroupEventsNotifierController, mealie/services/event_bus_service/event_bus_listeners.py::AppriseEventListener |  |
| database/webhook_urls | SQLAlchemy table | mealie/db/models/household/webhooks.py:17 | entità | mealie/routes/households/controller_webhooks.py::ReadWebhookController | mealie/routes/households/controller_webhooks.py::ReadWebhookController, mealie/services/event_bus_service/event_bus_listeners.py::WebhookEventListener |  |
| database/group_reports | SQLAlchemy table, with report_entries | mealie/db/models/group/report.py:36 | entità | mealie/services/scraper/recipe_bulk_scraper.py::RecipeBulkScraperService, mealie/services/migrations/_migration_base.py::BaseMigrator, mealie/routes/groups/controller_group_reports.py::GroupReportsController.delete_one | mealie/routes/groups/controller_group_reports.py::GroupReportsController |  |
| database/group_data_exports | SQLAlchemy table | mealie/db/models/group/exports.py:15 | entità | mealie/services/exporter/exporter.py::Exporter.run, mealie/services/recipe/recipe_bulk_service.py::purge_exports, mealie/services/scheduler/tasks/purge_group_exports.py::purge_group_data_exports | mealie/services/recipe/recipe_bulk_service.py::get_exports, mealie/services/recipe/recipe_bulk_service.py::get_export |  |
| database/ai_providers | SQLAlchemy table, with headers and params | mealie/db/models/group/ai_providers.py:65 | entità | mealie/routes/groups/controller_group_ai_providers.py::GroupAIProviderController, mealie/routes/admin/admin_management_ai_providers.py::AdminGroupAIProviderController | mealie/services/openai/openai.py::OpenAIService, mealie/routes/admin/admin_debug.py::AdminDebugController |  |
| database/ai_provider_settings | SQLAlchemy table | mealie/db/models/group/ai_providers.py:123 | entità | mealie/routes/groups/controller_group_ai_providers.py::GroupAIProviderSettingsController, mealie/services/group_services/group_service.py::GroupService.create_group, mealie/routes/admin/admin_management_groups.py::AdminGroupManagementRoutes | mealie/services/openai/openai.py::OpenAIService, mealie/services/scraper/recipe_scraper.py::_should_enrich |  |
| database/ai_prompt_overrides | SQLAlchemy table | mealie/db/models/group/ai_providers.py:97 | entità | mealie/services/openai/openai.py::OpenAIService.save_prompt_override, mealie/services/openai/openai.py::OpenAIService.delete_prompt_override | mealie/services/openai/openai.py::OpenAIService.get_prompts |  |
| database/server_tasks | SQLAlchemy table that no code of the application reads or writes now | mealie/db/models/server/task.py:20 | entità |  |  |  |
| cookies/mealie.access_token | cookie readable by the page | mealie/routes/auth/auth.py:116, frontend/nuxt.config.ts:4 | entità | mealie/routes/auth/auth.py::set_session_cookie, mealie/routes/auth/auth.py::logout, frontend/app/composables/use-auth-backend.ts:96 | mealie/core/dependencies/dependencies.py::get_auth_token, frontend/app/plugins/axios.ts:80, frontend/app/composables/use-auth-backend.ts:265 | the signed session token |
| cookies/oidc id token | HTTP-only cookie on /api/auth | mealie/routes/auth/auth.py:177 | entità | mealie/routes/auth/auth.py::set_oidc_id_token_cookie, mealie/routes/auth/auth.py::logout | mealie/routes/auth/auth.py::oidc_end_session_url, mealie/routes/auth/auth.py::refresh_token | the identity provider's token, to end its session at logout |
| localStorage/shopping-list-queue | browser local storage | frontend/app/composables/shopping-list-page/sub-composables/use-shopping-list-item-actions.ts:6 | coda | frontend/app/composables/shopping-list-page/sub-composables/use-shopping-list-item-actions.ts:37 | frontend/app/composables/shopping-list-page/sub-composables/use-shopping-list-item-actions.ts:27 | pending creations, changes and deletions of items, per list |
| localStorage/preferences | browser local storage, eleven keys | frontend/app/composables/use-users/preferences.ts:94 | entità | frontend/app/composables/use-users/preferences.ts | frontend/app/composables/use-users/preferences.ts | display preferences of the user |
| sessionStorage/pwa_share_redirect | browser session storage | frontend/app/pages/login.vue:249 | entità | frontend/app/pages/login.vue:371 | frontend/app/pages/login.vue:291 | where to go after sign-in |
| data/recipes | folder per recipe | mealie/core/settings/directories.py:9 | filesystem | mealie/services/recipe/recipe_data_service.py::RecipeDataService, mealie/routes/recipe/recipe_crud_routes.py::RecipeController._save_recipe_asset, mealie/routes/admin/admin_maintenance.py::AdminMaintenanceController, mealie/scripts/reprocess_images.py::reprocess_recipe_images | mealie/routes/media/media_recipe.py::get_recipe_img, mealie/routes/media/media_recipe.py::get_recipe_asset | images, assets and timeline pictures |
| data/users | folder per user | mealie/core/settings/directories.py:8 | filesystem | mealie/routes/users/images.py::UserImageController, mealie/core/security/providers/openid_provider.py::OpenIDProvider | mealie/routes/media/media_user.py::get_user_image | profile picture |
| data/backups | zip files | mealie/core/settings/directories.py:7 | filesystem | mealie/services/backups_v2/backup_v2.py::BackupV2.backup, mealie/routes/admin/admin_backups.py::AdminBackupController.upload_one, mealie/routes/admin/admin_backups.py::AdminBackupController.delete_one | mealie/routes/admin/admin_backups.py::AdminBackupController.get_all, mealie/services/backups_v2/backup_v2.py::BackupV2.restore, mealie/routes/utility_routes.py::download_file |  |
| data/groups | zip files per group | mealie/core/settings/directories.py:12 | filesystem | mealie/services/exporter/exporter.py::Exporter.run, mealie/services/recipe/recipe_bulk_service.py::purge_exports, mealie/services/scheduler/tasks/purge_group_exports.py::purge_group_data_exports | mealie/routes/utility_routes.py::download_file |  |
| data/templates | templates of the operator | mealie/core/settings/directories.py:10 | filesystem |  | mealie/services/recipe/template_service.py, mealie/routes/admin/admin_backups.py::AdminBackupController.get_all |  |
| data/mealie.db | SQLite file | mealie/core/settings/db_providers.py:25 | filesystem | mealie/db/db_setup.py | mealie/db/db_setup.py, mealie/services/backups_v2/backup_v2.py::BackupV2._sqlite |  |
| data/mealie.log | rotating log | mealie/core/logger/logconf.prod.json:42 | filesystem | mealie/core/root_logger.py |  |  |
| data/session and token keys | two generated key files in the data directory | mealie/core/settings/settings.py:73 | filesystem | mealie/core/settings/settings.py::determine_secrets | mealie/core/settings/settings.py::determine_secrets | the keys that sign sessions and tokens; values never read here |
| database/group_preferences | SQLAlchemy table, with recipes_ingredients, recipe_instructions, notes, recipe_nutrition, recipe_settings, recipe_assets and api_extras | mealie/db/models/group/group.py:33 | entità |  |  |  |
| database/household_preferences | SQLAlchemy table, with recipes_ingredients, recipe_instructions, notes, recipe_nutrition, recipe_settings, recipe_assets and api_extras | mealie/db/models/household/household.py:29 | entità |  |  |  |
| database/report_entries | SQLAlchemy table, with recipes_ingredients, recipe_instructions, notes, recipe_nutrition, recipe_settings, recipe_assets and api_extras | mealie/db/models/group/report.py:36 | entità |  |  |  |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| mealie/core/config.py:19, mealie/core/settings/settings.py:131 | PRODUCTION | mealie/app.py:120, mealie/app.py:162 |
| mealie/core/config.py:20, mealie/core/settings/settings.py:130 | TESTING | mealie/app.py:162 |
| mealie/core/config.py:21 | DATA_DIR | mealie/core/config.py:31 |
| mealie/db/init_db.py:108 | ALEMBIC_CONFIG_FILE | mealie/db/init_db.py:108, mealie/services/backups_v2/alchemy_exporter.py:207 |
| mealie/core/settings/settings.py:144 | BASE_URL | mealie/routes/spa/__init__.py:145, mealie/routes/spa/manifest.py:11, mealie/services/user_services/password_reset_service.py:65 |
| mealie/core/settings/settings.py:152 | STATIC_FILES | mealie/routes/spa/__init__.py:275 |
| mealie/core/settings/settings.py:159 | API_HOST | mealie/main.py:65 |
| mealie/core/settings/settings.py:162, docker/healthcheck.sh:3 | API_PORT | mealie/app.py:179, mealie/main.py:66 |
| mealie/core/settings/settings.py:163 | API_DOCS | mealie/core/settings/settings.py:302 |
| mealie/core/settings/settings.py:157 | HOST_IP | mealie/main.py:60 |
| mealie/core/settings/settings.py:164 | TOKEN_TIME | mealie/core/security/tokens.py:22 |
| mealie/core/settings/settings.py:307 | DB_ENGINE | mealie/core/settings/settings.py:619, mealie/db/db_setup.py:26 |
| mealie/core/settings/db_providers.py:37 | POSTGRES_USER, POSTGRES_PASSWORD, POSTGRES_SERVER, POSTGRES_PORT, POSTGRES_DB, POSTGRES_URL_OVERRIDE | mealie/core/settings/db_providers.py:68, mealie/core/settings/db_providers.py:62 |
| mealie/core/settings/settings.py:190 | ALLOW_SIGNUP | mealie/routes/users/registration.py:24, mealie/routes/app/app_about.py:42 |
| mealie/core/settings/settings.py:191 | ALLOW_PASSWORD_LOGIN | mealie/routes/households/controller_invitations.py:42 |
| mealie/core/settings/settings.py:249 | DAILY_SCHEDULE_TIME | mealie/services/scheduler/scheduler_service.py:32 |
| mealie/core/settings/settings.py:337 | SMTP_HOST and the other SMTP_ keys | mealie/services/email/email_senders.py:144 |
| mealie/core/settings/settings.py:393 | LDAP_ keys | mealie/core/security/security.py:33, mealie/core/security/providers/ldap_provider.py:126 |
| mealie/core/settings/settings.py:434 | OIDC_ keys | mealie/routes/auth/auth.py:45 |
| mealie/core/settings/settings.py:500 | REVERSE_PROXY_AUTH_ keys | mealie/routes/auth/auth.py:435 |
| mealie/core/settings/settings.py:536 | SCRAPER_ keys | mealie/pkgs/safehttp/fetch.py:330, mealie/pkgs/safehttp/fetch.py:281 |
| mealie/core/settings/settings.py:216, mealie/core/settings/settings.py:221 | HTTP_ALLOW_LIST, HTTP_DISALLOW_LIST | mealie/services/event_bus_service/publisher.py:66 |
| mealie/core/settings/themes.py:20 | theme_ keys | mealie/routes/app/app_about.py:79, mealie/routes/spa/manifest.py:21 |
| mealie/core/settings/branding.py:12 | branding_ keys | mealie/routes/app/app_about.py:52, mealie/routes/spa/manifest.py:14 |
| frontend/nuxt.config.ts:80 | API_URL | frontend/server/api/[...].ts:4, frontend/server/routes/docs.ts:4 |
| frontend/nuxt.config.ts:30, frontend/nuxt.config.ts:84 | SUB_PATH | frontend/app/composables/api/static-routes.ts:7 |
| tests/e2e/playwright.config.ts:28 | E2E_BASE_URL | tests/e2e/playwright.config.ts:28 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | runner | scope | before | needs | note | in_daodan | also_in | targets | surface | port | port_in | whole_system | ports | evidence | shell | env | launcher | interactive |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | . |  |  | . | mise, run, py:test | ci | dichiarato | .github/workflows/test-backend.yml:130 | mise run py:test | Runs the API tests on SQLite and on PostgreSQL. | pytest | integration | `[{"root": ".", "argv": ["sudo", "apt-get", "install", "libsasl2-dev", "libldap2-dev", "libssl-dev"], "declared_in": ".github/workflows/test-backend.yml:82"}, {"root": ".", "argv": ["uv", "sync", "--group", "dev", "--extra", "pgsql"], "declared_in": ".github/workflows/test-backend.yml:84"}]` | `{"services": [{"name": "postgres", "at": ".github/workflows/test-backend.yml:29"}, {"name": "ldap", "at": ".github/workflows/test-backend.yml:38"}], "env": [{"name": "PRODUCTION", "at": ".github/workflows/test-backend.yml:15"}, {"name": "DB_ENGINE", "at": ".github/workflows/test-backend.yml:115"}, {"name": "POSTGRES_SERVER", "at": ".github/workflows/test-backend.yml:116"}, {"name": "LDAP_AUTH_ENABLED", "at": ".github/workflows/test-backend.yml:117"}, {"name": "LDAP_SERVER_URL", "at": ".github/workflows/test-backend.yml:118"}, {"name": "LDAP_QUERY_PASSWORD", "at": ".github/workflows/test-backend.yml:123"}], "tools": [{"name": "python, uv and semgrep with mise", "at": ".github/workflows/test-backend.yml:53"}]}` | Unit and integration tests are one run; the matrix runs it twice, with DB_ENGINE sqlite and postgres. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | uv, sync, --group, dev | ci | dichiarato | .github/workflows/test-backend.yml:86 | uv sync --group dev | Installs the locked dependencies for SQLite. |  |  |  | `{"tools": [{"name": "libsasl2-dev, libldap2-dev and libssl-dev", "at": ".github/workflows/test-backend.yml:82"}], "env": [{"name": "UV_FROZEN", "at": ".github/workflows/test-backend.yml:19"}]}` |  | not measured | .github/workflows/locale-sync.yml:59 |  |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | uv, sync, --group, dev, --extra, pgsql | ci | dichiarato | .github/workflows/test-backend.yml:84 | --extra pgsql | Installs the locked dependencies with the PostgreSQL driver. |  |  |  | `{"env": [{"name": "UV_FROZEN", "at": ".github/workflows/test-backend.yml:19"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | sudo, apt-get, install, libsasl2-dev, libldap2-dev, libssl-dev | ci | dichiarato | .github/workflows/test-backend.yml:82 | libldap2-dev | Installs the system headers python-ldap compiles against. |  |  |  |  |  | not measured | .github/workflows/locale-sync.yml:58 |  |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | uv, sync, --only-group, docs, --no-install-project | ci | dichiarato | .github/workflows/docs.yml:37 | --only-group docs | Installs the documentation tool. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | . | Documentation site |  | docs | uv, run, --no-project, zensical, build | ci | dichiarato | .github/workflows/docs.yml:40 | zensical build | Builds the documentation into docs/site. |  |  | `[{"root": ".", "argv": ["uv", "sync", "--only-group", "docs", "--no-install-project"], "declared_in": ".github/workflows/docs.yml:37"}]` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | dev/code-generation | uv, run, python, main.py, crowdin-approvals, locales | ci | dichiarato | .github/workflows/locale-sync.yml:65 | crowdin-approvals locales | Removes Crowdin approvals and regenerates the locale lists. |  |  |  | `{"env": [{"name": "CROWDIN_API_KEY", "at": ".github/workflows/locale-sync.yml:67"}]}` | It changes the Crowdin project. | not measured |  | ., frontend |  |  |  |  |  |  |  |  |  |  |
| builds | . |  |  | . | mise, run, py:package | ci | dichiarato | .github/workflows/build-package.yml:51 | mise run py:package | Builds the wheel with the generated web app and the pinned requirements. |  |  | `[{"root": "frontend", "argv": ["pnpm", "install", "--prefer-offline"], "declared_in": ".github/workflows/build-package.yml:31"}, {"root": "frontend", "argv": ["pnpm", "generate"], "declared_in": ".github/workflows/build-package.yml:35"}, {"root": ".", "argv": ["cp", "-a", "frontend/dist", "mealie/frontend"], "declared_in": ".github/workflows/build-package.yml:41"}]` | `{"env": [{"name": "SKIP_PACKAGE_DEPS", "at": ".github/workflows/build-package.yml:49"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | . |  |  | . | docker, build, -t, mealie, --file=./docker/Dockerfile, --build-context, packages=dist, . | ci | dichiarato | .github/workflows/partial-trivy-container-scanning.yml:26 | docker build -t mealie | Builds the image from the built package to scan it. |  |  |  | `{"files": [{"name": "dist, the built package", "at": ".github/workflows/partial-trivy-container-scanning.yml:20"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | frontend |  |  | frontend | pnpm, test:ci | ci | dichiarato | .github/workflows/test-frontend.yml:39 | pnpm test:ci | Runs the front-end tests once. | vitest | unit | `[{"root": "frontend", "argv": ["pnpm", "install", "--prefer-offline"], "declared_in": ".github/workflows/test-frontend.yml:27"}, {"root": "frontend", "argv": ["pnpm", "nuxt", "prepare"], "declared_in": ".github/workflows/test-frontend.yml:31"}]` | `{"tools": [{"name": "node and pnpm with mise", "at": ".github/workflows/test-frontend.yml:21"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | frontend |  |  | frontend | pnpm, install, --prefer-offline | ci | dichiarato | .github/workflows/test-frontend.yml:27 | pnpm install --prefer-offline | Installs the front-end dependencies. |  |  |  |  |  | not measured | .github/workflows/build-package.yml:31 |  |  |  |  |  |  |  |  |  |  |  |
| prepares | frontend |  |  | frontend | pnpm, nuxt, prepare | ci | dichiarato | .github/workflows/test-frontend.yml:31 | pnpm nuxt prepare | Generates Nuxt's types and configuration. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | frontend | Web app |  | frontend | pnpm, generate | ci | dichiarato | .github/workflows/build-package.yml:35 | pnpm generate | Generates the static web app in frontend/dist. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | e2e | Web app |  | tests/e2e | pnpm, playwright, test | ci | dichiarato | .github/workflows/e2e.yml:72 | pnpm playwright test | Drives the packaged web app in Chromium, Firefox and WebKit. | playwright | ui | `[{"root": "tests/e2e", "argv": ["pnpm", "install"], "declared_in": ".github/workflows/e2e.yml:20"}, {"root": "tests/e2e", "argv": ["pnpm", "playwright", "install", "--with-deps"], "declared_in": ".github/workflows/e2e.yml:26"}, {"root": "tests/e2e/docker", "argv": ["docker", "compose", "up", "-d", "--wait"], "declared_in": ".github/workflows/e2e.yml:52"}]` | `{"services": [{"name": "mealie", "at": "tests/e2e/docker/docker-compose.yml:20"}, {"name": "oidc-mock-server", "at": "tests/e2e/docker/docker-compose.yml:2"}, {"name": "ldap", "at": "tests/e2e/docker/docker-compose.yml:10"}], "tools": [{"name": "node and pnpm with mise", "at": ".github/workflows/e2e.yml:15"}]}` |  | not measured |  | ., frontend | web | 9000 | tests/e2e/playwright.config.ts:28 |  |  |  |  |  |  |  |
| prepares | e2e |  |  | tests/e2e | pnpm, install | ci | dichiarato | .github/workflows/e2e.yml:20 | pnpm install | Installs the end-to-end test dependencies. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | e2e |  |  | tests/e2e | pnpm, playwright, install, --with-deps | ci | dichiarato | .github/workflows/e2e.yml:26 | pnpm playwright install --with-deps | Installs the browsers and their system packages. |  |  |  |  | CI runs it in the background of the image build. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| starts |  | Web app |  | tests/e2e/docker | docker, compose, up, -d, --wait | ci | dichiarato | .github/workflows/e2e.yml:52 | docker compose up -d --wait | Starts the packaged server with a mock identity provider and a test directory. |  |  |  | `{"files": [{"name": "dist, the built package", "at": "tests/e2e/docker/docker-compose.yml:28"}]}` | The server and the identity provider use the host's network. | not measured |  |  | web | 9000 | tests/e2e/docker/docker-compose.yml:41 | yes | `[{"service": "mealie", "port": 9000, "port_in": "tests/e2e/docker/docker-compose.yml:41"}, {"service": "oidc-mock-server", "port": 8080, "port_in": "tests/e2e/docker/docker-compose.yml:8"}, {"service": "ldap", "port": 10389, "port_in": "tests/e2e/docker/docker-compose.yml:18"}]` |  |  |  |  |  |
| tests | . |  | mise.toml | . | uv, run, pytest, -n, auto, --dist, loadfile | project | dichiarato | mise.toml:105 | uv run pytest -n auto --dist loadfile | Runs the API tests in parallel, one worker per file. | pytest | integration |  |  | Task py:test. On SQLite it needs no service; the LDAP tests are skipped outside GitHub Actions. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | . |  |  | . | mise, run, py:test | project | dichiarato | .vscode/tasks.json:49 | mise run py:test | Editor task that runs the API tests. | pytest | integration |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | . |  | mise.toml | . | uv, run, pytest | project | dichiarato | mise.toml:134 | uv run pytest | Runs the API tests in one process, before the coverage report. | pytest | integration |  |  | First line of the task py:coverage. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | . |  |  | . | pytest | convention | dichiarato | pyproject.toml:100 | [tool.pytest.ini_options] | The runner's own command on the configured test paths. | pytest | integration |  |  |  | not measured |  |  |  |  |  |  |  | tests/unit_tests/core/security/auth_cache/test_auth_cache.py:16 |  |  |  |  |
| prepares | . |  | mise.toml | . | uv, sync, --extra, pgsql, --group, dev | project | dichiarato | mise.toml:42 | uv sync --extra pgsql --group dev | Installs the API with its development tools. |  |  |  |  | Task setup:py. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  | mise.toml | . | uv, run, pre-commit, install | project | dichiarato | mise.toml:42 | uv run pre-commit install | Installs the git hooks. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | mise, install, &&, mise, run, setup, --force | project | dichiarato | .devcontainer/devcontainer.json:44 | mise install && mise run setup --force | Installs the tools and the dependencies of the API and the web app in the dev container. |  |  |  |  |  | not measured |  | ., frontend |  |  |  |  |  |  | yes |  |  |  |
| prepares | . |  | mise.toml | . | uv, run, python, dev/code-generation/main.py | project | dichiarato | mise.toml:60 | dev/code-generation/main.py | Generates the TypeScript types, schema exports, locale lists and test helpers. |  |  |  | `{"env": [{"name": "CROWDIN_API_KEY", "at": "dev/code-generation/gen_ts_locales.py:22"}], "tools": [{"name": "json-schema-to-typescript", "at": "mise.toml:6"}]}` | Task dev:generate; the locale generator reads Crowdin when the key is set. | not measured |  | ., frontend |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  | mise.toml | docker | docker, compose, -f, docker-compose.dev.yml, up | project | dichiarato | mise.toml:66 | docker compose -f docker-compose.dev.yml up | Starts the development PostgreSQL and Mailpit. |  |  |  |  | Task dev:services; PostgreSQL on 5432, Mailpit on 1025 and 8025. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | . |  | mise.toml | . | uv, run, python, mealie/app.py | project | dichiarato | mise.toml:88 | uv run python mealie/app.py | Starts the API with reload on SQLite in dev/data. |  |  |  | `{"env": [{"name": "PRODUCTION", "at": "mise.toml:13"}], "commands": [{"name": "uv sync --extra pgsql --group dev", "at": "mise.toml:42"}]}` | Task py. | not measured |  |  |  | 9000 | mise.toml:18 |  |  |  |  |  |  |  |
| starts | . |  | mise.toml | . | uv, run, python, mealie/app.py | project | dichiarato | mise.toml:92 | uv run python mealie/app.py | Starts the API with reload on the development PostgreSQL. |  |  |  | `{"services": [{"name": "postgres", "at": "docker/docker-compose.dev.yml:12"}], "env": [{"name": "POSTGRES_PASSWORD", "at": "mise.toml:97"}]}` | Task py:postgres. | not measured |  |  |  | 9000 | mise.toml:18 |  |  |  |  | `{"DB_ENGINE": "postgres", "POSTGRES_USER": "mealie", "POSTGRES_SERVER": "localhost", "POSTGRES_PORT": "5432", "POSTGRES_DB": "mealie"}` |  |  |
| starts | . |  |  | . | mise, run, py | project | dichiarato | .vscode/tasks.json:19 | mise run py | Editor task that starts the API. |  |  |  |  |  | not measured |  |  |  | 9000 | mise.toml:18 |  |  |  |  |  |  |  |
| starts | . | Web app |  | . | mealie | project | dichiarato | pyproject.toml:54 | mealie.main:main | Starts the production server, which also serves the web app. |  |  |  | `{"files": [{"name": "mealie/frontend, the generated web app, to serve the pages", "at": "mealie/routes/spa/__init__.py:275"}]}` |  | not measured |  |  | web | 9000 | mealie/core/settings/settings.py:162 |  |  |  |  |  |  |  |
| starts | . | Web app |  | . | /app/run.sh | project | dichiarato | docker/Dockerfile:172 | ENTRYPOINT ["/app/run.sh"] | Entry point of the image. |  |  |  | `{"env": [{"name": "PUID", "at": "docker/entry.sh:5"}, {"name": "PGID", "at": "docker/entry.sh:6"}]}` |  | not measured |  |  | web | 9000 | docker/Dockerfile:158 |  |  |  |  |  |  |  |
| starts | . | Web app | docker/entry.sh | . | exec, mealie | project | dichiarato | docker/entry.sh:95 | exec mealie | Starts the server inside the container. |  |  |  |  |  | not measured |  |  | web | 9000 | docker/Dockerfile:158 |  |  |  | yes |  |  |  |
| starts | . | Documentation site | mise.toml | docs | uv, run, zensical, serve | project | dichiarato | mise.toml:84 | uv run zensical serve | Serves the documentation locally. |  |  |  |  | Task docs. | not measured |  |  | web | 8000 | .devcontainer/devcontainer.json:38 |  |  |  |  |  |  |  |
| starts | . | Documentation site |  | . | mise, run, docs | project | dichiarato | .vscode/tasks.json:39 | mise run docs | Editor task that serves the documentation. |  |  |  |  |  | not measured |  |  | web | 8000 | .devcontainer/devcontainer.json:38 |  |  |  |  |  |  |  |
| builds | . |  | mise.toml | . | uv, build, --out-dir, dist | project | dichiarato | mise.toml:167 | uv build --out-dir dist | Builds the sdist and the wheel. |  |  |  | `{"files": [{"name": "mealie/frontend, the generated web app", "at": "mise.toml:173"}]}` | Task py:package:build; in the image it runs in /mealie. | not measured | docker/Dockerfile:73 |  |  |  |  |  |  |  |  |  |  |  |
| builds | . |  | mise.toml | . | uv, export, --no-dev, --no-editable, --no-emit-project, --extra, pgsql, --format, requirements-txt, --output-file, dist/dependencies.txt | project | dichiarato | mise.toml:151 | uv export --no-dev | Writes the pinned dependencies of the package. |  |  |  |  | Task py:package. | not measured | docker/Dockerfile:78 |  |  |  |  |  |  |  |  |  |  |  |
| builds | . |  | mise.toml | . | cp, -a, frontend/dist, mealie/frontend | project | dichiarato | mise.toml:173 | cp -a frontend/dist mealie/frontend | Copies the generated web app into the Python package. |  |  | `[{"root": "frontend", "argv": ["pnpm", "generate"], "declared_in": "mise.toml:189"}]` |  | Task py:package:copy-frontend. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | . |  | mise.toml | . | docker, build, --tag, mealie:dev, --file, docker/Dockerfile, --build-arg, COMMIT="$(git rev-parse HEAD)", --build-context, packages=dist, . | project | dichiarato | mise.toml:208 | docker build --tag mealie:dev | Builds the image from the built package. |  |  | `[{"root": ".", "argv": ["uv", "build", "--out-dir", "dist"], "declared_in": "mise.toml:167"}]` |  | Task docker:build-from-package. | not measured |  |  |  |  |  |  |  |  | yes |  |  |  |
| builds | . |  | mise.toml | . | docker, build, --tag, mealie:e2e, --file, docker/Dockerfile, --build-context, packages=dist, . | project | dichiarato | mise.toml:227 | docker build --tag mealie:e2e | Builds the image of the end-to-end tests. |  |  | `[{"root": ".", "argv": ["uv", "build", "--out-dir", "dist"], "declared_in": "mise.toml:167"}]` |  | Task e2e:build-image. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | ., $VENV_PATH/bin/activate, &&, pip, install, --require-hashes, -r, /dist/dependencies.txt | project | dichiarato | docker/Dockerfile:116 | pip install --require-hashes -r /dist/dependencies.txt | Installs the pinned dependencies in the image. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  | yes |  |  |  |
| prepares | . |  |  | . | ., $VENV_PATH/bin/activate, &&, pip, install, --require-hashes, -r, /dist/requirements.txt, --find-links, /dist | project | dichiarato | docker/Dockerfile:123 | --find-links /dist | Installs the built wheel in the image. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  | yes |  |  |  |
| prepares | . |  |  | . | $MEALIE_HOME/setup_nltk_data.sh | project | dichiarato | docker/Dockerfile:155 | setup_nltk_data.sh | Downloads the language data of the ingredient parser. |  |  |  | `{"env": [{"name": "NLTK_DATA", "at": "docker/Dockerfile:153"}]}` |  | not measured |  |  |  |  |  |  |  |  | yes |  |  |  |
| debug | . |  |  | . |  | project | dichiarato | .vscode/launch.json:8 | Mealie Backend | Starts the API under the editor's Python debugger. |  |  |  |  | Its preLaunchTask, Init Database, is not in .vscode/tasks.json. | not measured |  |  |  | 9000 | .vscode/launch.json:15 |  |  |  |  |  | `{"tool": "vscode", "name": "Mealie Backend", "type": "python", "request": "launch", "module": "uvicorn", "args": ["mealie.app:app", "--port", "9000"], "preLaunchTask": "Init Database"}` |  |
| tests | frontend |  |  | frontend | vitest | project | dichiarato | frontend/package.json:14 | "test": "vitest" | Runs the front-end tests in watch mode. | vitest | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  | yes |
| tests | frontend |  |  | frontend | vitest, --watch=false | project | dichiarato | frontend/package.json:15 | vitest --watch=false | Runs the front-end tests once. | vitest | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | frontend |  |  | frontend | vitest, run, --coverage | project | dichiarato | frontend/package.json:16 | vitest run --coverage | Runs the front-end tests with coverage. | vitest | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | frontend |  |  | frontend | pnpm, run, vitest, --api.host=0.0.0.0, --ui, --coverage | project | dichiarato | frontend/package.json:17 | --api.host=0.0.0.0 | Opens the test runner's own page. | vitest | unit |  |  | The package has no script named vitest: pnpm run falls back to the binary. | not measured |  |  |  |  |  |  |  |  |  |  |  | yes |
| tests | frontend |  | mise.toml | frontend | pnpm, test | project | dichiarato | mise.toml:199 | pnpm test | Runs the front-end tests. | vitest | unit |  |  | Task ui:test. | not measured |  |  |  |  |  |  |  |  |  |  |  | yes |
| prepares | frontend |  | mise.toml | frontend | pnpm, install | project | dichiarato | mise.toml:49 | pnpm install | Installs the front-end dependencies. |  |  |  |  | Task setup:ui. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | frontend |  |  | frontend | pnpm, clean-install | project | dichiarato | docker/Dockerfile:19 | pnpm clean-install | Installs the locked dependencies in the image build. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | frontend | Web app |  | frontend | nuxt, dev | project | dichiarato | frontend/package.json:6 | nuxt dev | Starts the dev server of the web app, which forwards /api to the API. |  |  |  | `{"commands": [{"name": "uv run python mealie/app.py", "at": "frontend/nuxt.config.ts:80"}], "env": [{"name": "API_URL", "at": "frontend/nuxt.config.ts:80"}]}` |  | not measured |  |  | web | 3000 | mealie/app.py:121 |  |  |  |  |  |  |  |
| starts | frontend | Web app | mise.toml | frontend | pnpm, run, dev, --no-fork | project | dichiarato | mise.toml:178 | pnpm run dev --no-fork | Starts the dev server of the web app. |  |  |  | `{"commands": [{"name": "uv run python mealie/app.py", "at": "frontend/nuxt.config.ts:80"}]}` | Task ui. | not measured |  |  | web | 3000 | mise.toml:26 |  |  |  |  |  |  |  |
| starts | frontend | Web app |  | . | mise, run, ui | project | dichiarato | .vscode/tasks.json:29 | mise run ui | Editor task that starts the web app. |  |  |  |  |  | not measured |  |  | web | 3000 | mise.toml:26 |  |  |  |  |  |  |  |
| starts | frontend | Web app |  | frontend | nuxt, start | project | dichiarato | frontend/package.json:8 | nuxt start | Starts the built web app. |  |  |  | `{"commands": [{"name": "nuxt build", "at": "frontend/package.json:7"}]}` |  | not measured |  |  | web |  |  |  |  |  |  |  |  |  |
| builds | frontend | Web app |  | frontend | nuxt, build | project | dichiarato | frontend/package.json:7 | nuxt build | Builds the web app with its server. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | frontend | Web app |  | frontend | nuxt, generate, --spa | project | dichiarato | frontend/package.json:9 | nuxt generate --spa | Generates the static web app. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | frontend | Web app | mise.toml | frontend | pnpm, build | project | dichiarato | mise.toml:183 | pnpm build | Builds the web app. |  |  |  |  | Task ui:build. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | frontend | Web app | mise.toml | frontend | pnpm, generate | project | dichiarato | mise.toml:189 | pnpm generate | Generates the static web app. |  |  |  |  | Task ui:generate. | not measured | docker/Dockerfile:21 |  |  |  |  |  |  |  |  |  |  |  |
| tests | e2e | Web app | mise.toml | tests/e2e | pnpm, playwright, test | project | dichiarato | mise.toml:244 | pnpm playwright test | Runs the end-to-end tests. | playwright | ui |  | `{"commands": [{"name": "docker compose up -d --wait", "at": "mise.toml:233"}], "env": [{"name": "E2E_BASE_URL", "at": "tests/e2e/playwright.config.ts:28"}]}` | Task e2e:test; E2E_BASE_URL points the same tests at the dev server. | not measured |  | ., frontend | web | 9000 | tests/e2e/playwright.config.ts:28 |  |  |  |  |  |  |  |
| tests |  | Web app | mise.toml | . | mise, run, e2e:test | project | dichiarato | mise.toml:221 | mise run e2e:test | Builds and starts the server, then runs the end-to-end tests. | playwright | ui | `[{"root": ".", "argv": ["mise", "run", "e2e:start-server"], "declared_in": "mise.toml:219"}]` |  | Task e2e; it stops the containers at exit. | not measured |  |  | web | 9000 | tests/e2e/playwright.config.ts:28 | yes |  |  |  | `{"PLAYWRIGHT_HTML_OPEN": "never"}` |  |  |
| prepares | e2e |  | mise.toml | tests/e2e | pnpm, install | project | dichiarato | mise.toml:56 | pnpm install | Installs the end-to-end test dependencies. |  |  |  |  | Task setup:e2e. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | e2e |  | mise.toml | tests/e2e | pnpm, run, playwright, install, --with-deps | project | dichiarato | mise.toml:56 | pnpm run playwright install --with-deps | Installs the browsers. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| starts |  | Web app | mise.toml | tests/e2e/docker | docker, compose, up, -d, --wait | project | dichiarato | mise.toml:233 | docker compose up -d --wait | Starts the containers of the end-to-end tests. |  |  | `[{"root": ".", "argv": ["docker", "build", "--tag", "mealie:e2e", "--file", "docker/Dockerfile", "--build-context", "packages=dist", "."], "declared_in": "mise.toml:227"}]` |  | Task e2e:start-server. | not measured |  |  | web | 9000 | tests/e2e/docker/docker-compose.yml:41 | yes | `[{"service": "mealie", "port": 9000, "port_in": "tests/e2e/docker/docker-compose.yml:41"}, {"service": "oidc-mock-server", "port": 8080, "port_in": "tests/e2e/docker/docker-compose.yml:8"}, {"service": "ldap", "port": 10389, "port_in": "tests/e2e/docker/docker-compose.yml:18"}]` |  |  |  |  |  |
| starts |  | Web app | mise.toml | docker | docker, compose, -f, docker-compose.yml, -p, mealie, up, -d, --build | project | dichiarato | mise.toml:213 | docker compose -f docker-compose.yml -p mealie up -d --build | Builds the production image and starts it on SQLite. |  |  |  |  | Task docker:prod. | not measured |  |  | web | 9091 | docker/docker-compose.yml:13 | yes | `[{"service": "mealie", "port": 9091, "port_in": "docker/docker-compose.yml:13"}]` |  |  |  |  |  |
| starts |  | Web app |  | . | mise, run, docker:prod | project | dichiarato | .vscode/tasks.json:6 | mise run docker:prod | Editor task that builds and starts the production image. |  |  |  |  |  | not measured |  |  | web | 9091 | docker/docker-compose.yml:13 | yes |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | surface | env | port | port_in | rests_on | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | frontend | Web app | frontend | pnpm, run, dev, --no-fork | proposal | proposto | Starts the dev server with Node's inspector. | The dev server is a Node process and --no-fork keeps it in one process, so Node's own inspector attaches to it. | web | `{"NODE_OPTIONS": "--inspect"}` | 3000 | mise.toml:26 | frontend/package.json:6, mise.toml:178 | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PRODUCTION | Production mode: data folder, served pages, no test users. | no | . | tests, starts, debug | mealie/core/config.py:19 | no | mealie/core/config.py:19 | `[{"where": "dockerfile", "at": "docker/Dockerfile:129", "how": "literal"}, {"where": "ci", "at": ".github/workflows/test-backend.yml:15", "how": "literal"}, {"where": "ci", "at": ".github/workflows/locale-sync.yml:69", "how": "literal"}, {"where": "script", "at": "mise.toml:13", "how": "literal"}, {"where": "script", "at": ".vscode/launch.json:18", "how": "literal"}]` |  |
| TESTING | Test mode: data in tests/.temp and no served pages. | no | . | tests, starts | mealie/core/config.py:20 | no | mealie/core/config.py:20 | `[{"where": "dockerfile", "at": "docker/Dockerfile:130", "how": "literal"}, {"where": "script", "at": "tests/conftest.py:26", "how": "literal"}]` |  |
| DATA_DIR | Folder of the data. | no | . | tests, starts | mealie/core/config.py:21 | no | mealie/core/config.py:31 | `[{"where": "script", "at": "tests/conftest.py:29", "how": "literal"}]` |  |
| ALEMBIC_CONFIG_FILE | Path of another Alembic configuration. | no | . | starts, tests | mealie/db/init_db.py:108 | no | mealie/db/init_db.py:108 |  |  |
| LOG_CONFIG_OVERRIDE | Path of another logging configuration. | no | . | starts | mealie/core/settings/settings.py:133 | no | mealie/core/settings/settings.py:133 |  |  |
| LOG_LEVEL | Log level. | no | . | starts | mealie/core/settings/settings.py:136 | no | mealie/core/settings/settings.py:136 | `[{"where": "compose", "at": "docker/docker-compose.yml:16", "how": "literal"}, {"where": "compose", "at": "tests/e2e/docker/docker-compose.yml:7", "how": "literal"}]` |  |
| BASE_URL | Public address of the server, used in links and redirects. | no | . | starts | mealie/core/settings/settings.py:144 | no | mealie/core/settings/settings.py:144 | `[{"where": "compose", "at": "tests/e2e/docker/docker-compose.yml:41", "how": "literal"}, {"where": "script", "at": "mise.toml:26", "how": "literal"}, {"where": "template", "at": "frontend/template.env:2", "how": "empty"}]` |  |
| STATIC_FILES | Folder of the generated web app. | no | . | starts | mealie/core/settings/settings.py:152 | no | mealie/core/settings/settings.py:152 |  |  |
| IS_DEMO | Demo mode. | no | . | starts | mealie/core/settings/settings.py:155 | no | mealie/core/settings/settings.py:155 |  |  |
| HOST_IP | Proxies whose forwarded headers are trusted. | no | . | starts | mealie/core/settings/settings.py:157 | no | mealie/core/settings/settings.py:157 |  |  |
| API_HOST | Listening address. | no | . | starts | mealie/core/settings/settings.py:159 | no | mealie/core/settings/settings.py:159 |  |  |
| API_PORT | Listening port, also read by the health check. | no | . | starts | mealie/core/settings/settings.py:162 | no | mealie/core/settings/settings.py:162 | `[{"where": "script", "at": "mise.toml:18", "how": "literal"}]` |  |
| API_DOCS | Whether the API reference is served. | no | . | starts | mealie/core/settings/settings.py:163 | no | mealie/core/settings/settings.py:163 | `[{"where": "script", "at": "mise.toml:19", "how": "literal"}]` |  |
| TOKEN_TIME | Hours a session lasts. | no | . | starts | mealie/core/settings/settings.py:164 | no | mealie/core/settings/settings.py:164 | `[{"where": "script", "at": "mise.toml:20", "how": "literal"}]` |  |
| PASSWORD_RESET_TOKEN_TIME | Hours a reset link lasts. | no | . | starts | mealie/core/settings/settings.py:175 | no | mealie/core/settings/settings.py:175 |  |  |
| SECRET | Key that signs the tokens; the server passes a generated one kept in the data folder. | yes | . | starts, tests | mealie/core/settings/settings.py:185 | no |  |  |  |
| SESSION_SECRET | Key that signs the sign-in session; the server passes a generated one kept in the data folder. | yes | . | starts, tests | mealie/core/settings/settings.py:186 | no |  |  |  |
| GIT_COMMIT_HASH | Commit of the build, shown to the administrator. | no | . | starts | mealie/core/settings/settings.py:188 | no | mealie/core/settings/settings.py:188 | `[{"where": "dockerfile", "at": "docker/Dockerfile:133", "how": "reference"}]` |  |
| ALLOW_SIGNUP | Whether anyone can register. | no | . | starts, tests | mealie/core/settings/settings.py:190 | no | mealie/core/settings/settings.py:190 | `[{"where": "compose", "at": "docker/docker-compose.yml:15", "how": "literal"}, {"where": "compose", "at": "tests/e2e/docker/docker-compose.yml:40", "how": "literal"}, {"where": "script", "at": "tests/conftest.py:27", "how": "literal"}, {"where": "template", "at": "frontend/template.env:3", "how": "literal"}]` | registration without an invitation |
| ALLOW_PASSWORD_LOGIN | Whether the password form is offered. | no | . | starts | mealie/core/settings/settings.py:191 | no | mealie/core/settings/settings.py:191 |  |  |
| MAX_UPLOAD_SIZE_MB | Largest request body. | no | . | starts | mealie/core/settings/settings.py:193 | no | mealie/core/settings/settings.py:193 |  |  |
| ALLOWED_IFRAME_HOSTS | More hosts allowed in embedded frames. | no | . | starts | mealie/core/settings/settings.py:203 | no | mealie/core/settings/settings.py:203 |  |  |
| HTTP_ALLOW_LIST | Private hosts the server may call. | no | . | starts | mealie/core/settings/settings.py:216 | no | mealie/core/settings/settings.py:216 |  |  |
| HTTP_DISALLOW_LIST | Hosts the server may never call. | no | . | starts | mealie/core/settings/settings.py:221 | no | mealie/core/settings/settings.py:221 |  |  |
| APPRISE_ALLOWED_SCHEMAS | Notification schemas allowed. | no | . | starts | mealie/core/settings/settings.py:233 | no | mealie/core/settings/settings.py:233 |  |  |
| DAILY_SCHEDULE_TIME | Local time of the daily jobs. | no | . | starts | mealie/core/settings/settings.py:249 | no | mealie/core/settings/settings.py:249 |  |  |
| SECURITY_MAX_LOGIN_ATTEMPTS | Failed sign-ins before a lockout. | no | . | starts | mealie/core/settings/settings.py:288 | no | mealie/core/settings/settings.py:288 |  |  |
| SECURITY_USER_LOCKOUT_TIME | Hours of a lockout. | no | . | starts | mealie/core/settings/settings.py:289 | no | mealie/core/settings/settings.py:289 |  |  |
| DB_ENGINE | sqlite or postgres. | no | . | tests, starts | mealie/core/settings/settings.py:307 | no | mealie/core/settings/settings.py:307 | `[{"where": "compose", "at": "docker/docker-compose.yml:18", "how": "literal"}, {"where": "compose", "at": "tests/e2e/docker/docker-compose.yml:42", "how": "literal"}, {"where": "ci", "at": ".github/workflows/test-backend.yml:115", "how": "reference"}, {"where": "script", "at": "mise.toml:95", "how": "literal"}]` |  |
| SQLITE_MIGRATE_JOURNAL_WAL | Whether SQLite uses write-ahead logging. | no | . | starts | mealie/core/settings/settings.py:310 | no | mealie/core/settings/settings.py:310 |  |  |
| DEFAULT_GROUP | Name of the first group. | no | . | starts | mealie/core/settings/settings.py:320 | no | mealie/core/settings/settings.py:320 | `[{"where": "script", "at": "mise.toml:11", "how": "literal"}]` |  |
| DEFAULT_HOUSEHOLD | Name of the first household. | no | . | starts | mealie/core/settings/settings.py:321 | no | mealie/core/settings/settings.py:321 | `[{"where": "script", "at": "mise.toml:12", "how": "literal"}]` |  |
| POSTGRES_USER | PostgreSQL user. | no | . | tests, starts | mealie/core/settings/db_providers.py:37 | no | mealie/core/settings/db_providers.py:37 | `[{"where": "compose", "at": "docker/docker-compose.yml:21", "how": "literal"}, {"where": "compose", "at": "docker/docker-compose.dev.yml:20", "how": "literal"}, {"where": "ci", "at": ".github/workflows/test-backend.yml:32", "how": "literal"}, {"where": "script", "at": "mise.toml:96", "how": "literal"}]` |  |
| POSTGRES_PASSWORD | PostgreSQL password. | yes | . | tests, starts | mealie/core/settings/db_providers.py:38 | no | mealie/core/settings/db_providers.py:38 | `[{"where": "compose", "at": "docker/docker-compose.yml:22", "how": "literal"}, {"where": "compose", "at": "docker/docker-compose.dev.yml:19", "how": "literal"}, {"where": "ci", "at": ".github/workflows/test-backend.yml:33", "how": "literal"}, {"where": "script", "at": "mise.toml:97", "how": "literal"}]` |  |
| POSTGRES_SERVER | PostgreSQL host. | no | . | tests, starts | mealie/core/settings/db_providers.py:39 | no | mealie/core/settings/db_providers.py:39 | `[{"where": "compose", "at": "docker/docker-compose.yml:23", "how": "literal"}, {"where": "ci", "at": ".github/workflows/test-backend.yml:116", "how": "literal"}, {"where": "script", "at": "mise.toml:98", "how": "literal"}]` |  |
| POSTGRES_PORT | PostgreSQL port. | no | . | tests, starts | mealie/core/settings/db_providers.py:40 | no | mealie/core/settings/db_providers.py:40 | `[{"where": "compose", "at": "docker/docker-compose.yml:24", "how": "literal"}, {"where": "script", "at": "mise.toml:99", "how": "literal"}]` |  |
| POSTGRES_DB | PostgreSQL database. | no | . | tests, starts | mealie/core/settings/db_providers.py:41 | no | mealie/core/settings/db_providers.py:41 | `[{"where": "compose", "at": "docker/docker-compose.yml:25", "how": "literal"}, {"where": "ci", "at": ".github/workflows/test-backend.yml:34", "how": "literal"}, {"where": "script", "at": "mise.toml:100", "how": "literal"}, {"where": "script", "at": "tests/conftest.py:42", "how": "reference"}]` |  |
| POSTGRES_URL_OVERRIDE | Whole PostgreSQL address, with its password. | yes | . | starts | mealie/core/settings/db_providers.py:42 | no | mealie/core/settings/db_providers.py:42 |  |  |
| SMTP_HOST | Mail server host. | no | . | starts | mealie/core/settings/settings.py:337 | no | mealie/core/settings/settings.py:337 | `[{"where": "script", "at": "mise.toml:21", "how": "literal"}]` | outgoing e-mail |
| SMTP_PORT | Mail server port. | no | . | starts | mealie/core/settings/settings.py:338 | no | mealie/core/settings/settings.py:338 | `[{"where": "script", "at": "mise.toml:22", "how": "literal"}]` | outgoing e-mail |
| SMTP_FROM_NAME | Sender name. | no | . | starts | mealie/core/settings/settings.py:339 | no | mealie/core/settings/settings.py:339 | `[{"where": "script", "at": "mise.toml:23", "how": "literal"}]` | outgoing e-mail |
| SMTP_FROM_EMAIL | Sender address. | no | . | starts | mealie/core/settings/settings.py:340 | no | mealie/core/settings/settings.py:340 | `[{"where": "script", "at": "mise.toml:24", "how": "literal"}]` | outgoing e-mail |
| SMTP_USER | Mail server user. | no | . | starts | mealie/core/settings/settings.py:341 | no | mealie/core/settings/settings.py:341 |  | outgoing e-mail |
| SMTP_PASSWORD | Mail server password. | yes | . | starts | mealie/core/settings/settings.py:342 | no | mealie/core/settings/settings.py:342 |  | outgoing e-mail |
| SMTP_AUTH_STRATEGY | TLS, SSL or none. | no | . | starts | mealie/core/settings/settings.py:343 | no | mealie/core/settings/settings.py:343 | `[{"where": "script", "at": "mise.toml:25", "how": "literal"}]` | outgoing e-mail |
| LDAP_AUTH_ENABLED | Turns LDAP on. | no | . | tests, starts | mealie/core/settings/settings.py:393 | no | mealie/core/settings/settings.py:393 | `[{"where": "ci", "at": ".github/workflows/test-backend.yml:117", "how": "literal"}, {"where": "compose", "at": "tests/e2e/docker/docker-compose.yml:52", "how": "literal"}]` | LDAP sign-in |
| LDAP_SERVER_URL | Address of the directory. | no | . | tests, starts | mealie/core/settings/settings.py:394 | no | mealie/core/settings/settings.py:394 | `[{"where": "ci", "at": ".github/workflows/test-backend.yml:118", "how": "literal"}, {"where": "compose", "at": "tests/e2e/docker/docker-compose.yml:53", "how": "literal"}]` | LDAP sign-in |
| LDAP_TLS_INSECURE | Whether the certificate is not checked. | no | . | tests, starts | mealie/core/settings/settings.py:395 | no | mealie/core/settings/settings.py:395 | `[{"where": "ci", "at": ".github/workflows/test-backend.yml:119", "how": "literal"}, {"where": "compose", "at": "tests/e2e/docker/docker-compose.yml:54", "how": "literal"}]` | LDAP sign-in |
| LDAP_TLS_CACERTFILE | Certificate authority file. | no | . | starts | mealie/core/settings/settings.py:396 | no | mealie/core/settings/settings.py:396 |  | LDAP sign-in |
| LDAP_ENABLE_STARTTLS | Whether STARTTLS is used. | no | . | tests, starts | mealie/core/settings/settings.py:397 | no | mealie/core/settings/settings.py:397 | `[{"where": "ci", "at": ".github/workflows/test-backend.yml:120", "how": "literal"}, {"where": "compose", "at": "tests/e2e/docker/docker-compose.yml:55", "how": "literal"}]` | LDAP sign-in |
| LDAP_BASE_DN | Where users are searched. | no | . | tests, starts | mealie/core/settings/settings.py:398 | no | mealie/core/settings/settings.py:398 | `[{"where": "ci", "at": ".github/workflows/test-backend.yml:121", "how": "literal"}, {"where": "compose", "at": "tests/e2e/docker/docker-compose.yml:56", "how": "literal"}]` | LDAP sign-in |
| LDAP_QUERY_BIND | User that searches. | no | . | tests, starts | mealie/core/settings/settings.py:399 | no | mealie/core/settings/settings.py:399 | `[{"where": "ci", "at": ".github/workflows/test-backend.yml:122", "how": "literal"}, {"where": "compose", "at": "tests/e2e/docker/docker-compose.yml:57", "how": "literal"}]` | LDAP sign-in |
| LDAP_QUERY_PASSWORD | Password of the user that searches. | yes | . | tests, starts | mealie/core/settings/settings.py:400 | no | mealie/core/settings/settings.py:400 | `[{"where": "ci", "at": ".github/workflows/test-backend.yml:123", "how": "literal"}, {"where": "compose", "at": "tests/e2e/docker/docker-compose.yml:58", "how": "literal"}]` | LDAP sign-in |
| LDAP_USER_FILTER | Filter of the users. | no | . | tests, starts | mealie/core/settings/settings.py:401 | no | mealie/core/settings/settings.py:401 | `[{"where": "ci", "at": ".github/workflows/test-backend.yml:124", "how": "literal"}, {"where": "compose", "at": "tests/e2e/docker/docker-compose.yml:59", "how": "literal"}]` | LDAP sign-in |
| LDAP_ADMIN_FILTER | Filter of the administrators. | no | . | tests, starts | mealie/core/settings/settings.py:402 | no | mealie/core/settings/settings.py:402 | `[{"where": "ci", "at": ".github/workflows/test-backend.yml:125", "how": "literal"}, {"where": "compose", "at": "tests/e2e/docker/docker-compose.yml:60", "how": "literal"}]` | LDAP sign-in |
| LDAP_ID_ATTRIBUTE | Attribute with the user name. | no | . | tests, starts | mealie/core/settings/settings.py:403 | no | mealie/core/settings/settings.py:403 | `[{"where": "ci", "at": ".github/workflows/test-backend.yml:126", "how": "literal"}, {"where": "compose", "at": "tests/e2e/docker/docker-compose.yml:61", "how": "literal"}]` | LDAP sign-in |
| LDAP_MAIL_ATTRIBUTE | Attribute with the e-mail. | no | . | tests, starts | mealie/core/settings/settings.py:404 | no | mealie/core/settings/settings.py:404 | `[{"where": "ci", "at": ".github/workflows/test-backend.yml:128", "how": "literal"}, {"where": "compose", "at": "tests/e2e/docker/docker-compose.yml:63", "how": "literal"}]` | LDAP sign-in |
| LDAP_NAME_ATTRIBUTE | Attribute with the full name. | no | . | tests, starts | mealie/core/settings/settings.py:405 | no | mealie/core/settings/settings.py:405 | `[{"where": "ci", "at": ".github/workflows/test-backend.yml:127", "how": "literal"}, {"where": "compose", "at": "tests/e2e/docker/docker-compose.yml:62", "how": "literal"}]` | LDAP sign-in |
| OIDC_AUTH_ENABLED | Turns OpenID Connect on. | no | . | starts, tests | mealie/core/settings/settings.py:434 | no | mealie/core/settings/settings.py:434 | `[{"where": "compose", "at": "tests/e2e/docker/docker-compose.yml:44", "how": "literal"}]` | OpenID Connect sign-in |
| OIDC_CLIENT_ID | Client id. | no | . | starts, tests | mealie/core/settings/settings.py:435 | no | mealie/core/settings/settings.py:435 | `[{"where": "compose", "at": "tests/e2e/docker/docker-compose.yml:49", "how": "literal"}]` | OpenID Connect sign-in |
| OIDC_CLIENT_SECRET | Client secret. | yes | . | starts, tests | mealie/core/settings/settings.py:436 | no | mealie/core/settings/settings.py:436 | `[{"where": "compose", "at": "tests/e2e/docker/docker-compose.yml:50", "how": "literal"}]` | OpenID Connect sign-in |
| OIDC_CONFIGURATION_URL | Discovery address of the provider. | no | . | starts, tests | mealie/core/settings/settings.py:437 | no | mealie/core/settings/settings.py:437 | `[{"where": "compose", "at": "tests/e2e/docker/docker-compose.yml:48", "how": "literal"}]` | OpenID Connect sign-in |
| OIDC_SIGNUP_ENABLED | Whether unknown users get an account. | no | . | starts, tests | mealie/core/settings/settings.py:438 | no | mealie/core/settings/settings.py:438 | `[{"where": "compose", "at": "tests/e2e/docker/docker-compose.yml:45", "how": "literal"}]` | OpenID Connect sign-in |
| OIDC_REQUIRES_EMAIL_VERIFICATION | Whether the e-mail must be verified. | no | . | starts | mealie/core/settings/settings.py:439 | no | mealie/core/settings/settings.py:439 |  | OpenID Connect sign-in |
| OIDC_USER_GROUP | Group that may sign in. | no | . | starts, tests | mealie/core/settings/settings.py:440 | no | mealie/core/settings/settings.py:440 | `[{"where": "compose", "at": "tests/e2e/docker/docker-compose.yml:46", "how": "literal"}]` | OpenID Connect sign-in |
| OIDC_ADMIN_GROUP | Group of the administrators. | no | . | starts, tests | mealie/core/settings/settings.py:441 | no | mealie/core/settings/settings.py:441 | `[{"where": "compose", "at": "tests/e2e/docker/docker-compose.yml:47", "how": "literal"}]` | OpenID Connect sign-in |
| OIDC_AUTO_REDIRECT | Whether the login page goes straight to the provider. | no | . | starts | mealie/core/settings/settings.py:442 | no | mealie/core/settings/settings.py:442 |  | OpenID Connect sign-in |
| OIDC_PROVIDER_NAME | Name on the button. | no | . | starts | mealie/core/settings/settings.py:443 | no | mealie/core/settings/settings.py:443 |  | OpenID Connect sign-in |
| OIDC_REMEMBER_ME | Whether the session outlives the browser. | no | . | starts | mealie/core/settings/settings.py:444 | no | mealie/core/settings/settings.py:444 |  | OpenID Connect sign-in |
| OIDC_USER_CLAIM | Claim that identifies the user. | no | . | starts | mealie/core/settings/settings.py:445 | no | mealie/core/settings/settings.py:445 |  | OpenID Connect sign-in |
| OIDC_NAME_CLAIM | Claim with the name. | no | . | starts | mealie/core/settings/settings.py:446 | no | mealie/core/settings/settings.py:446 |  | OpenID Connect sign-in |
| OIDC_GROUPS_CLAIM | Claim with the groups. | no | . | starts | mealie/core/settings/settings.py:447 | no | mealie/core/settings/settings.py:447 |  | OpenID Connect sign-in |
| OIDC_SCOPES_OVERRIDE | Scopes to ask for. | no | . | starts | mealie/core/settings/settings.py:448 | no | mealie/core/settings/settings.py:448 |  | OpenID Connect sign-in |
| OIDC_TLS_CACERTFILE | Certificate authority file. | no | . | starts | mealie/core/settings/settings.py:449 | no | mealie/core/settings/settings.py:449 |  | OpenID Connect sign-in |
| OIDC_VERIFY_X509_STRICT | Whether certificates are checked strictly. | no | . | starts | mealie/core/settings/settings.py:450 | no | mealie/core/settings/settings.py:450 |  | OpenID Connect sign-in |
| OIDC_CLIENT_TIMEOUT | Timeout of the provider's answers. | no | . | starts | mealie/core/settings/settings.py:451 | no | mealie/core/settings/settings.py:451 |  | OpenID Connect sign-in |
| OIDC_SIGNOUT_ENABLED | Whether logout ends the provider's session. | no | . | starts | mealie/core/settings/settings.py:453 | no | mealie/core/settings/settings.py:453 |  | end of the provider's session at logout |
| OIDC_NATIVE_CLIENT_ID | Client id of native apps. | no | . | starts | mealie/core/settings/settings.py:456 | no | mealie/core/settings/settings.py:456 |  | OpenID Connect sign-in of native apps |
| OIDC_NATIVE_CONFIDENTIAL | Whether the native client has a secret. | no | . | starts | mealie/core/settings/settings.py:459 | no | mealie/core/settings/settings.py:459 |  | OpenID Connect sign-in of native apps |
| REVERSE_PROXY_AUTH_ENABLED | Turns the proxy header on. | no | . | starts | mealie/core/settings/settings.py:500 | no | mealie/core/settings/settings.py:500 |  | reverse proxy sign-in |
| REVERSE_PROXY_AUTH_HEADER | Header with the user name. | no | . | starts | mealie/core/settings/settings.py:501 | no | mealie/core/settings/settings.py:501 |  | reverse proxy sign-in |
| REVERSE_PROXY_AUTH_SIGNUP_ENABLED | Whether unknown users get an account. | no | . | starts | mealie/core/settings/settings.py:502 | no | mealie/core/settings/settings.py:502 |  | reverse proxy sign-in |
| REVERSE_PROXY_AUTH_SECRET | Shared secret of the proxy. | yes | . | starts | mealie/core/settings/settings.py:504 | no | mealie/core/settings/settings.py:504 |  | reverse proxy sign-in |
| REVERSE_PROXY_AUTH_SECRET_HEADER | Header with the shared secret. | no | . | starts | mealie/core/settings/settings.py:513 | no | mealie/core/settings/settings.py:513 |  | reverse proxy sign-in |
| SCRAPER_PROXY_URL | Address of the proxy, which may hold its password. | yes | . | starts | mealie/core/settings/settings.py:536 | no | mealie/core/settings/settings.py:536 |  | scraping through a proxy |
| SCRAPER_PROXY_MODE | Always, or only after a block. | no | . | starts | mealie/core/settings/settings.py:540 | no | mealie/core/settings/settings.py:540 |  | scraping through a proxy |
| SCRAPER_FLARESOLVERR_URL | Address of FlareSolverr. | no | . | starts | mealie/core/settings/settings.py:546 | no | mealie/core/settings/settings.py:546 |  | scraping of pages with a bot challenge |
| SCRAPER_FLARESOLVERR_TIMEOUT | Seconds it may take. | no | . | starts | mealie/core/settings/settings.py:552 | no | mealie/core/settings/settings.py:552 |  | scraping of pages with a bot challenge |
| WORKER_PER_CORE | Factor of the number of workers. | no | . | starts | mealie/core/settings/settings.py:572 | no | mealie/core/settings/settings.py:572 |  |  |
| UVICORN_WORKERS | Number of workers. | no | . | starts | mealie/core/settings/settings.py:575 | no | mealie/core/settings/settings.py:575 |  |  |
| TLS_CERTIFICATE_PATH | Path of the certificate. | no | . | starts | mealie/core/settings/settings.py:587 | no | mealie/core/settings/settings.py:587 |  | HTTPS without a proxy |
| TLS_PRIVATE_KEY_PATH | Path of the private key. | no | . | starts | mealie/core/settings/settings.py:590 | no | mealie/core/settings/settings.py:590 |  | HTTPS without a proxy |
| YTDLP_COOKIEFILE | Path of a cookies file for yt-dlp. | no | . | starts | mealie/core/settings/settings.py:595 | no | mealie/core/settings/settings.py:595 |  | import of videos that need a session |
| BRANDING_NAME | Name shown by the app. | no | . | starts | mealie/core/settings/branding.py:10 | no | mealie/core/settings/branding.py:10 |  |  |
| BRANDING_LOGO_PATH | Path of a logo. | no | . | starts | mealie/core/settings/branding.py:11 | no | mealie/core/settings/branding.py:11 |  | own logo |
| THEME_LIGHT_PRIMARY | Colour of the light theme. | no | ., frontend | starts, builds | mealie/core/settings/themes.py:5 | no | mealie/core/settings/themes.py:5 | `[{"where": "template", "at": "frontend/template.env:7", "how": "literal"}]` |  |
| THEME_LIGHT_ACCENT | Colour of the light theme. | no | ., frontend | starts, builds | mealie/core/settings/themes.py:6 | no | mealie/core/settings/themes.py:6 | `[{"where": "template", "at": "frontend/template.env:8", "how": "literal"}]` |  |
| THEME_LIGHT_SECONDARY | Colour of the light theme. | no | ., frontend | starts, builds | mealie/core/settings/themes.py:7 | no | mealie/core/settings/themes.py:7 | `[{"where": "template", "at": "frontend/template.env:9", "how": "literal"}]` |  |
| THEME_LIGHT_SUCCESS | Colour of the light theme. | no | ., frontend | starts, builds | mealie/core/settings/themes.py:8 | no | mealie/core/settings/themes.py:8 | `[{"where": "template", "at": "frontend/template.env:10", "how": "literal"}]` |  |
| THEME_LIGHT_INFO | Colour of the light theme. | no | ., frontend | starts, builds | mealie/core/settings/themes.py:9 | no | mealie/core/settings/themes.py:9 | `[{"where": "template", "at": "frontend/template.env:11", "how": "literal"}]` |  |
| THEME_LIGHT_WARNING | Colour of the light theme. | no | ., frontend | starts, builds | mealie/core/settings/themes.py:10 | no | mealie/core/settings/themes.py:10 | `[{"where": "template", "at": "frontend/template.env:12", "how": "literal"}]` |  |
| THEME_LIGHT_ERROR | Colour of the light theme. | no | ., frontend | starts, builds | mealie/core/settings/themes.py:11 | no | mealie/core/settings/themes.py:11 | `[{"where": "template", "at": "frontend/template.env:13", "how": "literal"}]` |  |
| THEME_DARK_PRIMARY | Colour of the dark theme. | no | ., frontend | starts, builds | mealie/core/settings/themes.py:13 | no | mealie/core/settings/themes.py:13 | `[{"where": "template", "at": "frontend/template.env:16", "how": "literal"}]` |  |
| THEME_DARK_ACCENT | Colour of the dark theme. | no | ., frontend | starts, builds | mealie/core/settings/themes.py:14 | no | mealie/core/settings/themes.py:14 | `[{"where": "template", "at": "frontend/template.env:17", "how": "literal"}]` |  |
| THEME_DARK_SECONDARY | Colour of the dark theme. | no | ., frontend | starts, builds | mealie/core/settings/themes.py:15 | no | mealie/core/settings/themes.py:15 | `[{"where": "template", "at": "frontend/template.env:18", "how": "literal"}]` |  |
| THEME_DARK_SUCCESS | Colour of the dark theme. | no | ., frontend | starts, builds | mealie/core/settings/themes.py:16 | no | mealie/core/settings/themes.py:16 | `[{"where": "template", "at": "frontend/template.env:19", "how": "literal"}]` |  |
| THEME_DARK_INFO | Colour of the dark theme. | no | ., frontend | starts, builds | mealie/core/settings/themes.py:17 | no | mealie/core/settings/themes.py:17 | `[{"where": "template", "at": "frontend/template.env:20", "how": "literal"}]` |  |
| THEME_DARK_WARNING | Colour of the dark theme. | no | ., frontend | starts, builds | mealie/core/settings/themes.py:18 | no | mealie/core/settings/themes.py:18 | `[{"where": "template", "at": "frontend/template.env:21", "how": "literal"}]` |  |
| THEME_DARK_ERROR | Colour of the dark theme. | no | ., frontend | starts, builds | mealie/core/settings/themes.py:19 | no | mealie/core/settings/themes.py:19 | `[{"where": "template", "at": "frontend/template.env:22", "how": "literal"}]` |  |
| THEME_USE_DARK | Whether the dark theme is the default. | no | frontend | starts, builds | frontend/nuxt.config.ts:87 | no | frontend/nuxt.config.ts:87 |  |  |
| OPENAI_BASE_URL | Old address of the AI provider. | no | . | starts | mealie/alembic/versions/2026-05-18-16.27.05_2187537c52b8_add_table_for_ai_providers.py:29 | no | mealie/alembic/versions/2026-05-18-16.27.05_2187537c52b8_add_table_for_ai_providers.py:29 |  | one-time move of the old AI settings to the database |
| OPENAI_API_KEY | Old key of the AI provider. | yes | . | starts | mealie/alembic/versions/2026-05-18-16.27.05_2187537c52b8_add_table_for_ai_providers.py:30 | no | mealie/alembic/versions/2026-05-18-16.27.05_2187537c52b8_add_table_for_ai_providers.py:30 |  | one-time move of the old AI settings to the database |
| OPENAI_MODEL | Old model. | no | . | starts | mealie/alembic/versions/2026-05-18-16.27.05_2187537c52b8_add_table_for_ai_providers.py:31 | no | mealie/alembic/versions/2026-05-18-16.27.05_2187537c52b8_add_table_for_ai_providers.py:31 |  | one-time move of the old AI settings to the database |
| OPENAI_AUDIO_MODEL | Old audio model. | no | . | starts | mealie/alembic/versions/2026-05-18-16.27.05_2187537c52b8_add_table_for_ai_providers.py:32 | no | mealie/alembic/versions/2026-05-18-16.27.05_2187537c52b8_add_table_for_ai_providers.py:32 |  | one-time move of the old AI settings to the database |
| OPENAI_CUSTOM_HEADERS | Old request headers, which may hold a key. | yes | . | starts | mealie/alembic/versions/2026-05-18-16.27.05_2187537c52b8_add_table_for_ai_providers.py:33 | no | mealie/alembic/versions/2026-05-18-16.27.05_2187537c52b8_add_table_for_ai_providers.py:33 |  | one-time move of the old AI settings to the database |
| OPENAI_CUSTOM_PARAMS | Old request parameters, which may hold a key. | yes | . | starts | mealie/alembic/versions/2026-05-18-16.27.05_2187537c52b8_add_table_for_ai_providers.py:34 | no | mealie/alembic/versions/2026-05-18-16.27.05_2187537c52b8_add_table_for_ai_providers.py:34 |  | one-time move of the old AI settings to the database |
| OPENAI_ENABLE_IMAGE_SERVICES | Old image switch. | no | . | starts | mealie/alembic/versions/2026-05-18-16.27.05_2187537c52b8_add_table_for_ai_providers.py:35 | no | mealie/alembic/versions/2026-05-18-16.27.05_2187537c52b8_add_table_for_ai_providers.py:35 |  | one-time move of the old AI settings to the database |
| OPENAI_ENABLE_TRANSCRIPTION_SERVICES | Old transcription switch. | no | . | starts | mealie/alembic/versions/2026-05-18-16.27.05_2187537c52b8_add_table_for_ai_providers.py:36 | no | mealie/alembic/versions/2026-05-18-16.27.05_2187537c52b8_add_table_for_ai_providers.py:36 |  | one-time move of the old AI settings to the database |
| OPENAI_REQUEST_TIMEOUT | Old timeout. | no | . | starts | mealie/alembic/versions/2026-05-18-16.27.05_2187537c52b8_add_table_for_ai_providers.py:37 | no | mealie/alembic/versions/2026-05-18-16.27.05_2187537c52b8_add_table_for_ai_providers.py:37 |  | one-time move of the old AI settings to the database |
| PUID | User id of the container's process. | no | . | starts | docker/entry.sh:5 | no | docker/entry.sh:5 |  |  |
| PGID | Group id of the container's process. | no | . | starts | docker/entry.sh:6 | no | docker/entry.sh:6 |  |  |
| APP_PORT | Port the image exposes; the server reads API_PORT instead. | no |  | builds | docker/Dockerfile:160 | no | docker/Dockerfile:158 | `[{"where": "dockerfile", "at": "docker/Dockerfile:158", "how": "literal"}]` |  |
| MEALIE_HOME | Home folder in the image. | no | . | builds | docker/Dockerfile:42 | no | docker/Dockerfile:29 | `[{"where": "dockerfile", "at": "docker/Dockerfile:29", "how": "literal"}]` |  |
| VENV_PATH | Virtual environment in the image. | no | . | builds | docker/Dockerfile:108 | no | docker/Dockerfile:36 | `[{"where": "dockerfile", "at": "docker/Dockerfile:36", "how": "literal"}]` |  |
| NLTK_DATA | Folder of the language data. | no | . | prepares, starts | docker/setup_nltk_data.sh:19 | no | docker/setup_nltk_data.sh:19 | `[{"where": "dockerfile", "at": "docker/Dockerfile:153", "how": "literal"}]` |  |
| COMMIT | Build argument with the commit. | no | . | builds | docker/Dockerfile:132 | no |  | `[{"where": "script", "at": "mise.toml:208", "how": "reference"}, {"where": "ci", "at": ".github/workflows/publish.yml:79", "how": "reference"}]` |  |
| UV_FROZEN | Makes uv install from the lock file without resolving. | no | . | prepares, tests, builds | .github/workflows/test-backend.yml:61 | no |  | `[{"where": "ci", "at": ".github/workflows/test-backend.yml:19", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docs.yml:27", "how": "literal"}, {"where": "ci", "at": ".github/workflows/locale-sync.yml:20", "how": "literal"}, {"where": "dockerfile", "at": "docker/Dockerfile:61", "how": "literal"}, {"where": "script", "at": "mise.toml:17", "how": "literal"}]` |  |
| SKIP_PACKAGE_DEPS | Skips the front-end build before the package. | no | . | builds | mise.toml:164 | no | mise.toml:164 | `[{"where": "ci", "at": ".github/workflows/build-package.yml:49", "how": "literal"}]` |  |
| PYTEST_XDIST_WORKER | Name of the test worker, set by pytest-xdist. | no | . | tests | tests/conftest.py:10 | no | tests/conftest.py:10 |  |  |
| GITHUB_ACTIONS | Set by GitHub Actions; the LDAP tests run only there. | no | . | tests | tests/integration_tests/user_tests/test_user_login.py:263 | no | tests/integration_tests/user_tests/test_user_login.py:263 |  | LDAP tests |
| CROWDIN_API_KEY | Key of the Crowdin project. | yes | . | prepares | dev/code-generation/gen_ts_locales.py:22 | no | dev/code-generation/gen_ts_locales.py:22 | `[{"where": "ci", "at": ".github/workflows/locale-sync.yml:67", "how": "secret"}]` | translation progress of the locale list |
| API_URL | Address of the API behind the dev server. | no | frontend | starts | frontend/nuxt.config.ts:80 | no | frontend/nuxt.config.ts:80 |  |  |
| SUB_PATH | Path under which the app is served. | no | frontend | starts, builds | frontend/nuxt.config.ts:30 | no | frontend/nuxt.config.ts:30 |  |  |
| GLOBAL_MIDDLEWARE | Name of a global middleware, which no code uses now. | no | frontend | starts, builds | frontend/nuxt.config.ts:83 | no | frontend/nuxt.config.ts:83 | `[{"where": "template", "at": "frontend/template.env:1", "how": "literal"}]` |  |
| NODE_ENV | Set by Nuxt; chooses what is transpiled. | no | frontend | builds | frontend/nuxt.config.ts:121 | no |  |  |  |
| CI | Set by GitHub Actions: retries and one worker. | no | e2e | tests | tests/e2e/playwright.config.ts:17 | no |  |  |  |
| E2E_BASE_URL | Address of the page under test. | no | e2e | tests | tests/e2e/playwright.config.ts:28 | no | tests/e2e/playwright.config.ts:28 |  |  |
| PLAYWRIGHT_HTML_OPEN | Keeps Playwright from opening its report. | no | e2e | tests | mise.toml:217 | no |  | `[{"where": "script", "at": "mise.toml:217", "how": "literal"}]` |  |
| POSTGRES_USER_FILE | Path of a file with POSTGRES_USER. | no | . | starts | docker/entry.sh:67 | no |  |  |  |
| POSTGRES_PASSWORD_FILE | Path of a file with POSTGRES_PASSWORD. | no | . | starts | docker/entry.sh:67 | no |  |  |  |
| POSTGRES_SERVER_FILE | Path of a file with POSTGRES_SERVER. | no | . | starts | docker/entry.sh:67 | no |  | `[{"where": "docs", "at": "docs/docs/documentation/getting-started/installation/backend-config.md:416", "how": "literal"}]` |  |
| POSTGRES_PORT_FILE | Path of a file with POSTGRES_PORT. | no | . | starts | docker/entry.sh:67 | no |  | `[{"where": "docs", "at": "docs/docs/documentation/getting-started/installation/backend-config.md:417", "how": "literal"}]` |  |
| POSTGRES_DB_FILE | Path of a file with POSTGRES_DB. | no | . | starts | docker/entry.sh:67 | no |  | `[{"where": "docs", "at": "docs/docs/documentation/getting-started/installation/backend-config.md:418", "how": "literal"}]` |  |
| POSTGRES_URL_OVERRIDE_FILE | Path of a file with POSTGRES_URL_OVERRIDE. | no | . | starts | docker/entry.sh:67 | no |  |  |  |
| SMTP_HOST_FILE | Path of a file with SMTP_HOST. | no | . | starts | docker/entry.sh:67 | no |  |  |  |
| SMTP_PORT_FILE | Path of a file with SMTP_PORT. | no | . | starts | docker/entry.sh:67 | no |  |  |  |
| SMTP_USER_FILE | Path of a file with SMTP_USER. | no | . | starts | docker/entry.sh:67 | no |  |  |  |
| SMTP_PASSWORD_FILE | Path of a file with SMTP_PASSWORD. | no | . | starts | docker/entry.sh:67 | no |  |  |  |
| LDAP_SERVER_URL_FILE | Path of a file with LDAP_SERVER_URL. | no | . | starts | docker/entry.sh:67 | no |  |  |  |
| LDAP_QUERY_PASSWORD_FILE | Path of a file with LDAP_QUERY_PASSWORD. | no | . | starts | docker/entry.sh:67 | no |  |  |  |
| OIDC_CONFIGURATION_URL_FILE | Path of a file with OIDC_CONFIGURATION_URL. | no | . | starts | docker/entry.sh:67 | no |  |  |  |
| OIDC_CLIENT_ID_FILE | Path of a file with OIDC_CLIENT_ID. | no | . | starts | docker/entry.sh:67 | no |  |  |  |
| OIDC_NATIVE_CLIENT_ID_FILE | Path of a file with OIDC_NATIVE_CLIENT_ID. | no | . | starts | docker/entry.sh:67 | no |  |  |  |
| OIDC_CLIENT_SECRET_FILE | Path of a file with OIDC_CLIENT_SECRET. | no | . | starts | docker/entry.sh:67 | no |  |  |  |
| SERVER_PORT | Port of the mock identity provider. | no |  | tests | tests/e2e/docker/docker-compose.yml:8 | yes |  | `[{"where": "compose", "at": "tests/e2e/docker/docker-compose.yml:8", "how": "literal"}]` |  |
| MP_SMTP_AUTH_ACCEPT_ANY | Lets Mailpit accept any credentials. | no |  | prepares | docker/docker-compose.dev.yml:7 | no |  | `[{"where": "compose", "at": "docker/docker-compose.dev.yml:7", "how": "literal"}]` |  |
| MP_SMTP_AUTH_ALLOW_INSECURE | Lets Mailpit accept them without TLS. | no |  | prepares | docker/docker-compose.dev.yml:8 | no |  | `[{"where": "compose", "at": "docker/docker-compose.dev.yml:8", "how": "literal"}]` |  |
| DOCKERHUB_USERNAME | Docker Hub user, kept as a secret of the repository. | yes |  | release | .github/workflows/publish.yml:40 | yes |  | `[{"where": "ci", "at": ".github/workflows/nightly.yml:81", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release.yml:106", "how": "secret"}, {"where": "ci", "at": ".github/workflows/pull-requests.yml:76", "how": "secret"}]` |  |
| DOCKERHUB_TOKEN | Docker Hub token. | yes |  | release | .github/workflows/publish.yml:41 | yes |  | `[{"where": "ci", "at": ".github/workflows/nightly.yml:82", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release.yml:107", "how": "secret"}, {"where": "ci", "at": ".github/workflows/pull-requests.yml:77", "how": "secret"}]` |  |
| GITHUB_TOKEN | Token of the workflow run. | yes |  | release | .github/workflows/publish.yml:35 | yes |  | `[{"where": "ci", "at": ".github/workflows/release-drafter.yml:22", "how": "secret"}, {"where": "ci", "at": ".github/workflows/pull-request-lint.yml:18", "how": "secret"}]` |  |
| GH_TOKEN | Token of the gh commands. | yes |  | release | .github/workflows/scheduled-checks.yml:90 | yes |  | `[{"where": "ci", "at": ".github/workflows/auto-merge-l10n.yml:33", "how": "secret"}, {"where": "ci", "at": ".github/workflows/auto-merge-dependencies.yml:39", "how": "secret"}, {"where": "ci", "at": ".github/workflows/locale-sync.yml:119", "how": "reference"}, {"where": "ci", "at": ".github/workflows/scheduled-checks.yml:90", "how": "secret"}]` |  |
| COMMIT_BOT_APP_ID | Id of the commit bot's app. | yes |  | release | .github/workflows/release.yml:20 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:20", "how": "secret"}, {"where": "ci", "at": ".github/workflows/locale-sync.yml:26", "how": "secret"}]` |  |
| COMMIT_BOT_APP_PRIVATE_KEY | Key of the commit bot's app. | yes |  | release | .github/workflows/release.yml:21 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:21", "how": "secret"}, {"where": "ci", "at": ".github/workflows/locale-sync.yml:27", "how": "secret"}]` |  |
| DISCORD_WEBHOOK | Address of the announcement channel, from the secrets DISCORD_NIGHTLY_WEBHOOK and DISCORD_RELEASE_WEBHOOK. | yes |  | release | .github/workflows/nightly.yml:93 | yes |  | `[{"where": "ci", "at": ".github/workflows/nightly.yml:93", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release.yml:155", "how": "secret"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| . | Web app | form | authenticate | Password form with the administrator created on an empty database. | frontend/app/pages/login.vue:67 | mealie/core/security/providers/credentials_provider.py:24 | `{"from": "seed", "env": [], "at": "mealie/repos/seed/init_users.py:63", "user": "changeme@example.com", "documented_in": "docs/docs/documentation/getting-started/installation/installation-checklist.md:86"}` | Password sign-in, First-time setup, tests of e2e |  |
| . | Web app | form | authenticate | Password form with one of the four members created outside production (jason, bob, sarah, sammy). | frontend/app/pages/login.vue:67 | mealie/core/security/providers/credentials_provider.py:24 | `{"from": "seed", "env": [], "at": "mealie/repos/seed/init_users.py:67", "user": "jason@example.com"}` | Password sign-in |  |
| . | Web app | form | register.register | Account of a person who registers, when sign-up is allowed or with an invitation. | frontend/app/pages/register/index.vue:500 | mealie/core/security/providers/credentials_provider.py:24 | `{"from": "registration", "env": ["ALLOW_SIGNUP"], "at": "mealie/routes/users/registration.py:20"}` | User registration |  |
| . |  | form | /token | Accounts the API tests register with random names. | mealie/routes/auth/auth.py:246 | mealie/core/security/providers/credentials_provider.py:24 | `{"from": "fixture", "env": [], "at": "tests/fixtures/fixture_users.py:21"}` | tests of . |  |
| . | Web app | form | authenticate | Password form checked by the directory; the test image brings the users bender and professor. | frontend/app/pages/login.vue:67 | mealie/core/security/providers/ldap_provider.py:152 | `{"from": "fixture", "env": ["LDAP_SERVER_URL"], "at": "tests/e2e/login.spec.ts:18", "user": "bender"}` | LDAP sign-in, tests of e2e | OpenLDAP |
|  | Web app | external provider | /api/auth/oauth | Button of the identity provider; the mock provider of the tests accepts any user and claims. | frontend/app/pages/login.vue:373 | mealie/routes/auth/auth.py:315 | `{"from": "fixture", "env": ["OIDC_CONFIGURATION_URL", "OIDC_CLIENT_ID", "OIDC_CLIENT_SECRET"], "at": "tests/e2e/login.spec.ts:49", "user": "testUser"}` | OpenID Connect sign-in, tests of e2e | OpenID Connect provider |
|  |  | external provider | /oauth/native/token | Authorization code that a native app sends to the API. | mealie/routes/auth/auth.py:361 | mealie/routes/auth/auth.py:384 | `{"from": "fixture", "env": ["OIDC_CONFIGURATION_URL", "OIDC_CLIENT_ID"], "at": "tests/e2e/oidc-native.spec.ts:23", "user": "nativeUser"}` | Native client sign-in, tests of e2e | OpenID Connect provider |
| . | Web app | external provider | /api/auth/reverse-proxy | User name in a header of a trusted proxy; the account is created when sign-up by proxy is on. | frontend/app/composables/use-mealie-auth.ts:52 | mealie/routes/auth/auth.py:435 | `{"from": "none", "env": ["REVERSE_PROXY_AUTH_ENABLED", "REVERSE_PROXY_AUTH_HEADER"], "at": "mealie/core/security/providers/reverse_proxy_provider.py:35"}` | Reverse proxy sign-in | Reverse proxy |
| . |  | token | /api-tokens | Long-lived token that a signed-in user creates for a client. | mealie/routes/users/api_tokens.py:22 | mealie/core/dependencies/dependencies.py:159 | `{"from": "registration", "env": [], "at": "mealie/routes/users/api_tokens.py:45"}` | API access with a token |  |
| . |  | token | /{token} | Secret token in the address of the calendar feed, created by a household manager. | mealie/routes/households/controller_mealplan_ical.py:51 | mealie/services/household_services/mealplan_ical_service.py:130 | `{"from": "registration", "env": [], "at": "mealie/routes/households/controller_mealplan_ical.py:43"}` | Calendar feed reading |  |
| . | Web app | token | getShared | Token of a share link, created by a signed-in user. | frontend/app/pages/g/[groupSlug]/shared/r/[id].vue:34 | mealie/routes/recipe/shared_routes.py:26 | `{"from": "registration", "env": [], "at": "mealie/routes/shared/__init__.py:42"}` | Shared recipe reading |  |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| lint and agent configuration at the root and in .semgrep, .claude and .mcp.json has no node | tooling of the authors, not part of the product or of its delivery |
| Application info, the pages that only redirect and the layouts have no screen of their own | they show no content: the index page and the old image importer redirect, layouts frame the other screens |
| the database sits on Postgres or on a SQLite file: which one runs is the variable DB_ENGINE | both are in the code; the compose file of production sets sqlite |
| who consumes the API tokens, the webhooks, the notifiers and the recipe actions is not in the repository | users save their addresses in the database |
| the route of the admin analytics client (GET /api/admin/analytics) has no handler, and service_analytics.py is not exposed by a route | frontend/app/lib/api/admin/admin-analytics.ts calls a path no router declares; the menu entry is commented out |
| the mobile apps that use the native OpenID Connect endpoints are not in the repository | only the server side and an end-to-end test of it are here |

### Of the graph

| what | class |
| --- | --- |
| two modules declare the same name mealie (pyproject.toml and frontend/package.json): name is null here, declared_name holds it, and every entry names them by their root, . and frontend | ambiguous_name |
| no line of the API holds a whole path: the decorator's string, the router's prefix, the group's prefix and /api are joined in five files (the empty string in many decorators), and class-based controllers are rewritten by the controller decorator of mealie/routes/_base/controller.py | composed_path |
| the pages are files: their paths come from Nuxt's own manifest, which runs the configuration and so only in the container | file_based_routing |
| most client calls go through BaseCRUDAPI: the address is the baseRoute or itemRoute of a subclass and the request is one shared line of frontend/app/lib/api/base/base-clients.ts; the caller here is the subclass line, sent_at the shared line | indirect_call |
| the stores of foods, units, tags, categories, tools, labels and cookbooks call getAll, createOne, updateOne and deleteOne through useStore (frontend/app/composables/partials/use-actions-factory.ts), so used_by is the line that binds the store to the client | indirect_call |
| useCookbook, useLazyRecipes, useRecipeSearch and the finder pick the signed-in or the public client at run time, so one line calls two routes | runtime_dispatch |
| client methods that call routes no router declares: GET /api/admin/analytics (admin-analytics.ts:12), GET /api/validators/group/recipe (validators.ts:27, the route is /api/validators/recipe), /api/admin/about/docker/validate (admin-about.ts:10), and /api/explore/groups/{group_slug}/organizers/tools/{item_id}, which the client builds without the id | unmatched_call |
| routes without a caller in this repository (used by API clients or unused): create/url, create/html-or-json, create/ai and create/image without stream, PATCH /api/recipes/{slug}, GET /api/recipes/{slug}/exports and GET /api/recipes/exports, webhooks/rerun, mealplans/today, the oauth/native routes, GET one of most organizers, foods, units, labels, rules, notifiers, webhooks and shopping items, groups/members/{username_or_id}, GET of the group and household preferences, GET ai-providers/settings, users/self/favorites, users/self/ratings/{recipe_id}, GET invitations, GET and PUT of comments, GET one share link, GET admin/email, single foods, households, categories, tags and tools of explore, POST and PUT of one shopping item and GET of the items, POST recipe/{recipe_id} of a shopping list, validators/household and validators/recipe; a joined caller without used_by is a client method or store that no page calls directly | route_without_caller |
| the controls of the interface are not enumerated: 536 event attributes in 240 Vue files; the screens and their main controls are in system.json | not_enumerated |
| the test functions are not enumerated: 178 pytest files, 68 Vitest files and 3 Playwright files | not_enumerated |
| the writers and readers of a table go through RepositoryGeneric and the properties of AllRepositories; the lists name the controllers and services that use the repository, not the generic method that runs the SQL | indirect_store_access |
| association tables (recipes_to_tags, recipes_to_categories, recipes_to_tools, plan_rules_to_*, cookbooks_to_*, households_to_tools, households_to_ingredient_foods, group_to_categories) and child tables are named in the kind of their parent or left out, about 25 tables | not_enumerated |
| the addresses of AI providers, notifiers, webhooks and recipe actions are rows of the database | address_from_database |
| docker/docker-compose.yml starts only the product on SQLite; Postgres and Mailpit are in docker-compose.dev.yml | service_in_one_file |
| the settings are read by pydantic from the environment by the name of the attribute, with env_nested_delimiter and env prefixes theme_ and branding_; config here groups the LDAP, OIDC, SMTP, reverse proxy and scraper keys, all listed in commands.json | config_by_reflection |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| . | uv run ruff format . (mise.toml:109), uv run ruff check . (mise.toml:113), uv run mypy mealie (mise.toml:117), semgrep scan (mise.toml:122 to 124), py:check, uv run pre-commit run (test-backend.yml:101), uv lock --check (test-backend.yml:61), coverage report and html (mise.toml:135 to 138), alembic revision --autogenerate (mise.toml:143), dev:clean (mise.toml:70 to 77), docker:build-push in publish.yml, pre-commit autoupdate (scheduled-checks.yml:41) | lint, format, type check, coverage report, authoring of a migration, deletion of local data and release are none of the five kinds | other_kind |
| . | python /opt/mealie/lib64/python3.14/site-packages/mealie/scripts/ with reset_locked_users.py, make_admin.py, change_password.py and reprocess_images.py (docs faq.md:153, 166, 179 and updating.md:17) | maintenance scripts that only the documentation writes, run by hand in a running container; they wait for a person | other_kind |
| frontend | eslint . , node eslint-rules/check-security-rules.mjs, pnpm lint (package.json:10 to 13, mise.toml:194), nuxt cleanup (package.json:18), ui:check | lint and cleaning | other_kind |
| e2e | docker compose down --volumes (mise.toml:238, e2e.yml:87), docker logs mealie-e2e (e2e.yml:84) | stop and logs of the test environment | other_kind |
| frontend | the port of nuxt start | no file names the port of the built server; 3000 is named only for the dev server | port_not_declared |
| . | default password of the first account: mealie/core/settings/settings.py:328, also written in frontend/app/pages/login.vue:273, .claude/skills/frontend-e2e/SKILL.md:82, the installation checklist and tests/e2e/login.spec.ts:5 | the public default account of a fresh installation, to be changed at the first sign-in | secret_in_source |
| . | passwords of the four development users: mealie/repos/seed/init_users.py:16, 25, 34 and 43 | accounts created only outside production | secret_in_source |
| . | default PostgreSQL password: mealie/core/settings/db_providers.py:38, docker/docker-compose.yml:22, docker/docker-compose.dev.yml:19, mise.toml:97, .github/workflows/test-backend.yml:33 | a literal default for local use and CI | secret_in_source |
|  | password of the LDAP query user of the public test image: .github/workflows/test-backend.yml:123, tests/e2e/docker/docker-compose.yml:58; its users in tests/e2e/login.spec.ts:19 and 34 | credentials of a public test image | secret_in_source |
|  | client secret of the mock identity provider: tests/e2e/docker/docker-compose.yml:50 | a literal that the mock provider does not check | secret_in_source |
| . | reverse proxy sign-in | no file starts a proxy that sends the header, and no account is created before it | no_test_account |
| . | AI import, AI parsing and AI enrichment need a provider with a key, saved per group in the database | nothing in the repository starts one; every other function runs without it | external_account_required |
|  | a release needs Docker Hub, Depot, the commit bot's app and the Discord channels; the locale sync needs Crowdin | their keys are secrets of the repository | external_account_required |
|  | the Depot project, the GitHub environments and the Crowdin project are configured elsewhere | publish.yml names the Depot project and the secrets only | outside_repository |
| . | pydantic also reads any setting from the .env file of the root, which is not tracked, and from files named after the setting in the secrets directory; theme and branding can also come nested, with a double underscore | names composed at run time (env_nested_delimiter, secrets directory); the names written in the code are all listed | not_established |
| frontend | PORT of the dev server, which the agent skill of the repository sets to start on another port | Nuxt reads it, no file of the project does; only .claude/skills/frontend-e2e/SKILL.md:49 writes it | not_established |
|  | surface, start and tests are given for the two applications, Web app and Documentation site; the screens inside the Web app are reached through its start and share its tests | the 50 screens are pages of one application, none is started alone; the browser tests cover Login, Recipes and Site Settings | not_established |
| . | variables that only a tool of the pipeline reads: MISE_TASK_RUN_AUTO_INSTALL, UV_PYTHON_INSTALL_DIR, TRIVY_DB_REPOSITORY, the MISE_ and UV_LINK_MODE variables of the dev container and the PIP_ and PYTHON variables of the image have no entry | tool configuration with a literal value, nothing for a person to set | not_established |
