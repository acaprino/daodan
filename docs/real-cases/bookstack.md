# BookStack (`bookstack`)

Written by `python tests/references/case_pages.py` from the references in `examples/bookstack/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/BookStackApp/BookStack |
| commit | 0b6b667e0d84ebb3406de6de9fadbf4230c29c0b |
| licence | MIT |
| why | Laravel application with a nameless npm build beside it; most services are single-sign-on providers chosen in a long environment example |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 221 |
| flows | 86 |
| flow steps | 542 |
| modules | 2 |
| entry points | 638 |
| routes joined to callers | 193 |
| external calls | 31 |
| stores | 54 |
| declared commands | 55 |
| proposed commands | 2 |
| environment variables | 202 |
| of which secret | 28 |
| logins | 19 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode | routes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BookStack | altro |  |  |  | A self-hosted documentation platform: a Laravel server that renders the website, offers a REST API and console commands, with its browser code and styles built by npm scripts. | . | `[{"at": "composer.json:3", "has": "BookStack documentation platform"}]` |  |  |  |  |  |  |
| Visitor | attore | external |  |  | A person who is not signed in: signs in, registers or, where public access is on, reads as the guest user. |  | `[{"at": "routes/web.php:349", "has": "/login"}]` | routes/web.php:349, app/App/Providers/AuthServiceProvider.php:70 |  |  |  |  |  |
| Reader | attore | external |  |  | A signed-in person who may view content, comment, watch and export. |  | `[{"at": "database/migrations/2015_08_29_105422_add_roles_and_permissions.php:85", "has": "viewerId"}]` | database/migrations/2015_08_29_105422_add_roles_and_permissions.php:85 |  |  |  |  |  |
| Editor | attore | external |  |  | A signed-in person who writes shelves, books, chapters and pages. |  | `[{"at": "database/migrations/2015_08_29_105422_add_roles_and_permissions.php:78", "has": "editorId"}]` | database/migrations/2015_08_29_105422_add_roles_and_permissions.php:78 |  |  |  |  |  |
| Administrator | attore | external |  |  | Manages settings, users, roles, webhooks and maintenance, on the website or with the console commands. |  | `[{"at": "database/migrations/2015_08_29_105422_add_roles_and_permissions.php:71", "has": "adminId"}]` | database/migrations/2015_08_29_105422_add_roles_and_permissions.php:71, app/Console/Commands/CreateAdminCommand.php:19 |  |  |  |  |  |
| Developer | attore | external |  |  | Works on the source: starts the development containers, builds the assets, runs the tests and pushes. |  | `[{"at": "dev/docs/development.md:1", "has": "Development & Testing"}]` | dev/docs/development.md:1 |  |  |  |  |  |
| Browser | dispositivo | external |  |  | The web browser the website runs in (bundles for es2021). |  | `[{"at": "dev/build/esbuild.mjs:38", "has": "es2021"}]` | dev/build/esbuild.mjs:38, resources/views/layouts/base.blade.php:67 |  |  |  |  |  |
| Server host | dispositivo | external |  |  | The machine with PHP that serves the website and runs the console commands. |  | `[{"at": "composer.json:11", "has": "\"php\""}]` | dev/docker/Dockerfile:1, composer.json:11 |  |  |  |  |  |
| Temporary files | filesystem | external |  |  | Files in the system's temporary folder: the HTML and PDF of an external PDF command, ZIP exports being built, files taken out of a ZIP import, a downloaded module. |  | `[{"at": "app/Exports/PdfGenerator.php:130", "has": "tempnam"}]` | app/Exports/PdfGenerator.php:130, app/Exports/ZipExports/ZipExportBuilder.php:77, app/Exports/ZipExports/ZipImportRunner.php:265 |  |  |  |  |  |
| Mysql | database | external |  |  | The MySQL (or MariaDB) server that holds the application's data. |  | `[{"at": "app/Config/database.php:66", "has": "'mysql'"}]` | app/Config/database.php:65, docker-compose.yml:9, .env.example:24 | mysql | provider | database server | SQL connection through PDO |  |
| Redis | database | external |  |  | Optional server for cache, sessions or the job queue, chosen by CACHE_DRIVER, SESSION_DRIVER and QUEUE_CONNECTION. |  | `[{"at": "app/Config/cache.php:63", "has": "'redis'"}]` | app/Config/cache.php:63, app/Config/database.php:13, app/Config/queue.php:33, .env.example.complete:116 | redis | provider | optional cache, session and queue store | Redis protocol through predis |  |
| Memcached | database | external |  |  | Optional server for cache and sessions. |  | `[{"at": "app/Config/cache.php:55", "has": "'memcached'"}]` | app/Config/cache.php:55, .env.example.complete:110 | memcached | provider | optional cache and session store | memcached protocol |  |
| AWS S3 | database | external |  |  | Optional Amazon S3, or an S3-compatible service at STORAGE_S3_ENDPOINT, that holds images and attachments instead of the local folders. |  | `[{"at": "app/Config/filesystems.php:54", "has": "'s3'"}]` | app/Config/filesystems.php:54, .env.example.complete:139 | aws.s3 | provider | optional storage of uploaded files | S3 API through Flysystem |  |
| SMTP server | servizio o API | external |  |  | The mail server that sends the e-mails (MAIL_DRIVER also allows the local sendmail command). |  | `[{"at": "app/Config/mail.php:33", "has": "'smtp'"}]` | app/Config/mail.php:33, .env.example:38 |  | provider | outgoing e-mail | mail protocol |  |
| Mailhog | servizio o API | external |  |  | The mail catcher of the development containers: it receives every e-mail and shows it on a web page. |  | `[{"at": "docker-compose.yml:50", "has": "mailhog/mailhog"}]` | docker-compose.yml:49 | mailhog | provider | catches outgoing e-mail in development | mail protocol on port 1025 |  |
| LDAP directory | autenticazione | external |  |  | The directory server that checks the credentials and gives the groups when AUTH_METHOD is ldap. |  | `[{"at": "app/Access/Ldap.php:20", "has": "ldap_connect"}]` | app/Access/Ldap.php:20, .env.example.complete:219 |  | provider | directory of users and groups | LDAP bind and search, with optional StartTLS |  |
| SAML 2.0 identity provider | autenticazione | external |  |  | The single-sign-on provider used when AUTH_METHOD is saml2. |  | `[{"at": "app/Config/saml2.php:91", "has": "SAML2_IDP_ENTITYID"}]` | app/Config/saml2.php:91, app/Access/Saml2Service.php:190 |  | provider | single sign-on and sign-out | browser redirects, a signed response posted back, optional metadata download |  |
| OpenID Connect provider | autenticazione | external |  |  | The single-sign-on provider used when AUTH_METHOD is oidc. |  | `[{"at": "app/Config/oidc.php:25", "has": "OIDC_ISSUER"}]` | app/Config/oidc.php:25, app/Access/Oidc/OidcProviderSettings.php:117 |  | provider | single sign-on and sign-out | authorization code flow with PKCE, optional discovery and userinfo calls |  |
| Google OAuth | autenticazione | external |  |  | Optional social sign-in, on when GOOGLE_APP_ID and its secret are set. |  | `[{"at": "app/Config/services.php:37", "has": "/login/service/google/callback"}]` | app/Config/services.php:35, app/Access/SocialDriverManager.php:18 | google.oauth | provider | social sign-in | OAuth redirect and callback |  |
| GitHub OAuth | autenticazione | external |  |  | Optional social sign-in, on when GITHUB_APP_ID and its secret are set. |  | `[{"at": "app/Config/services.php:28", "has": "/login/service/github/callback"}]` | app/Config/services.php:26, app/Access/SocialDriverManager.php:19 | github.oauth | provider | social sign-in | OAuth redirect and callback |  |
| Facebook sign-in | autenticazione | external |  |  | Optional social sign-in, on when FACEBOOK_APP_ID and its secret are set. |  | `[{"at": "app/Config/services.php:56", "has": "/login/service/facebook/callback"}]` | app/Config/services.php:54, app/Access/SocialDriverManager.php:20 | facebook | provider | social sign-in | OAuth redirect and callback |  |
| Slack sign-in | autenticazione | external |  |  | Optional social sign-in, on when SLACK_APP_ID and its secret are set. |  | `[{"at": "app/Config/services.php:47", "has": "/login/service/slack/callback"}]` | app/Config/services.php:45, app/Access/SocialDriverManager.php:21 | slack | provider | social sign-in | OAuth redirect and callback |  |
| X (Twitter) sign-in | autenticazione | external |  |  | Optional social sign-in, on when TWITTER_APP_ID and its secret are set. |  | `[{"at": "app/Config/services.php:65", "has": "/login/service/twitter/callback"}]` | app/Config/services.php:63, app/Access/SocialDriverManager.php:22 | twitter | provider | social sign-in | OAuth redirect and callback |  |
| Microsoft Entra ID OAuth | autenticazione | external |  |  | Optional social sign-in (driver azure), on when AZURE_APP_ID and its secret are set. |  | `[{"at": "app/Config/services.php:75", "has": "/login/service/azure/callback"}]` | app/Config/services.php:72, app/App/Providers/EventServiceProvider.php:22 | microsoft-entra-oauth | provider | social sign-in | OAuth redirect and callback |  |
| Okta OAuth | autenticazione | external |  |  | Optional social sign-in, on when OKTA_APP_ID and its secret are set. |  | `[{"at": "app/Config/services.php:84", "has": "/login/service/okta/callback"}]` | app/Config/services.php:82, app/App/Providers/EventServiceProvider.php:23 | okta.oauth | provider | social sign-in | OAuth redirect and callback |  |
| GitLab OAuth | autenticazione | external |  |  | Optional social sign-in, gitlab.com or the instance of GITLAB_BASE_URI. |  | `[{"at": "app/Config/services.php:94", "has": "/login/service/gitlab/callback"}]` | app/Config/services.php:92, app/App/Providers/EventServiceProvider.php:24 | gitlab.oauth | provider | social sign-in | OAuth redirect and callback |  |
| Twitch OAuth | autenticazione | external |  |  | Optional social sign-in, on when TWITCH_APP_ID and its secret are set. |  | `[{"at": "app/Config/services.php:104", "has": "/login/service/twitch/callback"}]` | app/Config/services.php:102, app/App/Providers/EventServiceProvider.php:25 | twitch.oauth | provider | social sign-in | OAuth redirect and callback |  |
| Discord OAuth | autenticazione | external |  |  | Optional social sign-in, on when DISCORD_APP_ID and its secret are set. |  | `[{"at": "app/Config/services.php:113", "has": "/login/service/discord/callback"}]` | app/Config/services.php:111, app/App/Providers/EventServiceProvider.php:26 | discord.oauth | provider | social sign-in | OAuth redirect and callback |  |
| Gravatar | servizio o API | external |  |  | The default source of a new user's avatar; AVATAR_URL names another, DISABLE_EXTERNAL_SERVICES turns it off. |  | `[{"at": "app/Uploads/UserAvatars.php:190", "has": "www.gravatar.com/avatar"}]` | app/Uploads/UserAvatars.php:190 | gravatar | provider | source of user avatars | image download by the hash of the e-mail |  |
| diagrams.net | servizio o API | external |  |  | The drawing editor shown in a frame of the page editor; DRAWIO names another instance or turns it off. |  | `[{"at": "app/Util/CspService.php:231", "has": "embed.diagrams.net"}]` | resources/views/pages/parts/form.blade.php:4, app/Util/CspService.php:231 | diagrams-net | provider | drawing editor | embedded frame exchanging messages with the page |  |
| Webhook receiver | servizio o API | external |  |  | Any system whose address an administrator writes in a webhook. |  | `[{"at": "app/Activity/DispatchWebhookJob.php:64", "has": "jsonRequest('POST'"}]` | app/Activity/DispatchWebhookJob.php:64 |  | piattaforma di integrazione | receiver of activity events | HTTP POST of JSON |  |
| API client | servizio o API | external |  |  | A program of others that calls the REST API with an API token. |  | `[{"at": "app/Api/ApiTokenGuard.php:81", "has": "Authorization"}]` | app/Api/ApiTokenGuard.php:81, routes/api.php:4 |  | piattaforma di integrazione | caller of the REST API | HTTP requests with a token header |  |
| Module download host | servizio o API | external |  |  | The web address a theme module's ZIP file is downloaded from. |  | `[{"at": "app/Console/Commands/InstallModuleCommand.php:209", "has": "new Request('GET'"}]` | app/Console/Commands/InstallModuleCommand.php:209 |  | piattaforma di integrazione | source of theme modules | one-off file download |  |
| Codeberg | servizio o API | external |  |  | The Forgejo host of the repository, whose actions run the workflows of .forgejo. |  | `[{"at": ".forgejo/workflows/sync-translations.yml:31", "has": "codeberg.org"}]` | .forgejo/workflows/test-php.yml:3, .forgejo/workflows/sync-translations.yml:31 |  | provider | repository host and workflow runner | Forgejo Actions workflows on pushes, pull requests and a schedule |  |
| Crowdin | servizio o API | external |  |  | The translation platform: it receives the English texts and gives back the translations. |  | `[{"at": ".forgejo/workflows/sync-translations.yml:23", "has": "crowdin/github-action"}]` | crowdin.yml:1, .forgejo/workflows/sync-translations.yml:23 | crowdin | piattaforma di integrazione | translation platform | two-way synchronisation from a workflow |  |
| Snyk | servizio o API | external |  |  | The service that watches the dependencies for known vulnerabilities. |  | `[{"at": ".forgejo/workflows/update-snyk.yml:26", "has": "snyk monitor"}]` | .forgejo/workflows/update-snyk.yml:22 | snyk | provider | dependency monitoring | snapshots of the lockfiles sent by a workflow |  |
| Website | applicazione |  | BookStack | Browser | The pages a person opens in the browser: Blade templates rendered by the server, with browser components and editors. | resources/views, resources/js, resources/sass, resources/icons, public, lang | `[{"at": "resources/views/layouts/base.blade.php:67", "has": "dist/app.js"}]` |  |  |  |  |  |  |
| Page header | schermata |  | Website | Browser | The bar on every page: search with suggestions, the main links, the user menu with sign-out and dark mode. | resources/views/layouts, resources/js/components/global-search.js | `[{"at": "resources/views/layouts/parts/header-search.blade.php:1", "has": "global-search"}]` |  |  |  |  |  |  |
| Sign-in screens | schermata |  | Website | Browser | The screens a person passes to get in: sign-in, registration, confirmation, password reset, invitation, multi-factor. | resources/views/auth, resources/views/mfa | `[{"at": "resources/views/auth/login.blade.php:14", "has": "login-form-"}]` |  |  |  |  |  |  |
| Log in screen | schermata |  | Sign-in screens | Browser | The sign-in form of the chosen method (e-mail, LDAP, SAML 2.0 or OpenID Connect) and the social sign-in buttons. | resources/views/auth/login.blade.php, resources/views/auth/login-initiate.blade.php, resources/views/auth/parts | `[{"at": "resources/views/auth/parts/login-form-standard.blade.php:1", "has": "login-form"}]` |  |  |  |  |  |  |
| Register screen | schermata |  | Sign-in screens | Browser | The registration form and the social registration buttons. | resources/views/auth/register.blade.php | `[{"at": "resources/views/auth/register.blade.php:13", "has": "/register"}]` |  |  |  |  |  |  |
| E-mail confirmation screens | schermata |  | Sign-in screens | Browser | The notices about the confirmation e-mail, the resend form and the page its link opens. | resources/views/auth/register-confirm.blade.php, resources/views/auth/register-confirm-awaiting.blade.php, resources/views/auth/register-confirm-accept.blade.php | `[{"at": "resources/views/auth/register-confirm-accept.blade.php:16", "has": "/register/confirm/accept"}]` |  |  |  |  |  |  |
| Reset Password screens | schermata |  | Sign-in screens | Browser | The request of a reset link and the form for the new password. | resources/views/auth/passwords | `[{"at": "resources/views/auth/passwords/email.blade.php:10", "has": "/password/email"}]` |  |  |  |  |  |  |
| Invitation screen | schermata |  | Sign-in screens | Browser | The page where an invited user sets a password. | resources/views/auth/invite-set-password.blade.php | `[{"at": "resources/views/auth/invite-set-password.blade.php:10", "has": "/register/invite/"}]` |  |  |  |  |  |  |
| Multi-factor setup screens | schermata |  | Sign-in screens | Browser | The choice and setup of a mobile app code or backup codes. | resources/views/mfa/setup.blade.php, resources/views/mfa/totp-generate.blade.php, resources/views/mfa/backup-codes-generate.blade.php, resources/views/mfa/parts/setup-method-row.blade.php | `[{"at": "resources/views/mfa/totp-generate.blade.php:22", "has": "/mfa/totp/confirm"}]` |  |  |  |  |  |  |
| Verify Access screen | schermata |  | Sign-in screens | Browser | The multi-factor code asked after the credentials. | resources/views/mfa/verify.blade.php, resources/views/mfa/parts/verify-totp.blade.php, resources/views/mfa/parts/verify-backup_codes.blade.php | `[{"at": "resources/views/mfa/parts/verify-totp.blade.php:5", "has": "/mfa/totp/verify"}]` |  |  |  |  |  |  |
| Content screens | schermata |  | Website | Browser | The screens where content is read, found, arranged and shared. | resources/views/home, resources/views/shelves, resources/views/books, resources/views/chapters, resources/views/pages, resources/views/search, resources/views/tags, resources/views/comments, resources/views/exports, resources/views/entities, resources/views/common, resources/views/form | `[{"at": "resources/views/pages/show.blade.php:23", "has": "page-display"}]` |  |  |  |  |  |  |
| Home screen | schermata |  | Content screens | Browser | The start page: drafts, recent views, recent activity and favourites, or the books, shelves or page chosen in the settings. | resources/views/home | `[{"at": "app/App/HomeController.php:79", "has": "home.default"}]` |  |  |  |  |  |  |
| Shelves screens | schermata |  | Content screens | Browser | The list of shelves, one shelf, its form and its delete confirmation. | resources/views/shelves | `[{"at": "resources/views/shelves/create.blade.php:22", "has": "/shelves"}]` |  |  |  |  |  |  |
| Books screens | schermata |  | Content screens | Browser | The list of books, one book, its form, copy and delete confirmation. | resources/views/books | `[{"at": "resources/views/books/create.blade.php:30", "has": "/create-book"}]` |  |  |  |  |  |  |
| Sort Book screen | schermata |  | Content screens | Browser | Chapters and pages of books dragged into a new order. | resources/views/books/sort.blade.php, resources/views/books/parts/sort-box.blade.php, resources/js/components/book-sort.js | `[{"at": "resources/views/books/sort.blade.php:61", "has": "sort-form"}]` |  |  |  |  |  |  |
| Chapter screens | schermata |  | Content screens | Browser | One chapter, its form, move, copy and delete confirmation. | resources/views/chapters | `[{"at": "resources/views/chapters/create.blade.php:18", "has": "/create-chapter"}]` |  |  |  |  |  |  |
| Page screen | schermata |  | Content screens | Browser | One page with its content, comments, attachments, tags and actions. | resources/views/pages/show.blade.php, resources/views/pages/parts/page-display.blade.php, resources/views/comments, resources/js/components/page-display.js, resources/js/components/page-comments.ts, resources/js/components/page-comment.ts, resources/js/components/pointer.ts | `[{"at": "resources/views/pages/show.blade.php:32", "has": "comments.comments"}]` |  |  |  |  |  |  |
| Page revisions screens | schermata |  | Content screens | Browser | The revisions of a page, one revision, its changes, its restore and delete. | resources/views/pages/revisions.blade.php, resources/views/pages/revision.blade.php, resources/views/pages/parts/revisions-index-row.blade.php | `[{"at": "resources/views/pages/parts/revisions-index-row.blade.php:48", "has": "/restore"}]` |  |  |  |  |  |  |
| Page move, copy and delete screens | schermata |  | Content screens | Browser | The choice of a new place for a page or its copy, and the delete confirmation. | resources/views/pages/move.blade.php, resources/views/pages/copy.blade.php, resources/views/pages/delete.blade.php, resources/js/components/entity-selector.ts | `[{"at": "resources/views/pages/move.blade.php:22", "has": "/move"}]` |  |  |  |  |  |  |
| Permissions screens | schermata |  | Content screens | Browser | The owner and the per-role permissions of one shelf, book, chapter or page. | resources/views/shelves/permissions.blade.php, resources/views/books/permissions.blade.php, resources/views/chapters/permissions.blade.php, resources/views/pages/permissions.blade.php, resources/views/form/entity-permissions.blade.php, resources/js/components/entity-permissions.js | `[{"at": "resources/views/form/entity-permissions.blade.php:4", "has": "entity-permissions"}]` |  |  |  |  |  |  |
| References screens | schermata |  | Content screens | Browser | Where a content item is linked from. | resources/views/shelves/references.blade.php, resources/views/books/references.blade.php, resources/views/chapters/references.blade.php, resources/views/pages/references.blade.php, resources/views/entities/references.blade.php | `[{"at": "app/References/ReferenceController.php:24", "has": "pages.references"}]` |  |  |  |  |  |  |
| Search screen | schermata |  | Content screens | Browser | Search results with filters by type, date, tag and option. | resources/views/search | `[{"at": "resources/views/search/all.blade.php:14", "has": "/search"}]` |  |  |  |  |  |  |
| Tags screen | schermata |  | Content screens | Browser | The tags in use and their counts. | resources/views/tags | `[{"at": "resources/views/tags/index.blade.php:14", "has": "/tags"}]` |  |  |  |  |  |  |
| My Favourites screen | schermata |  | Content screens | Browser | The content a person marked as favourite. | resources/views/common/detailed-listing-with-more.blade.php, resources/views/entities/favourite-action.blade.php | `[{"at": "app/Activity/Controllers/FavouriteController.php:28", "has": "my_favourites"}]` |  |  |  |  |  |  |
| Recently Updated Pages screen | schermata |  | Content screens | Browser | The pages changed most recently. | resources/views/common/detailed-listing-paginated.blade.php | `[{"at": "app/Entities/Controllers/PageController.php:380", "has": "detailed-listing-paginated"}]` |  |  |  |  |  |  |
| Import screens | schermata |  | Content screens | Browser | Upload of a ZIP export, its content and the run of the import. | resources/views/exports/import.blade.php, resources/views/exports/import-show.blade.php, resources/views/exports/parts/import.blade.php, resources/views/exports/parts/import-item.blade.php | `[{"at": "resources/views/exports/import.blade.php:9", "has": "/import"}]` |  |  |  |  |  |  |
| User profile screen | schermata |  | Content screens | Browser | What a user created and did. | resources/views/users/profile.blade.php | `[{"at": "app/Users/Controllers/UserProfileController.php:35", "has": "users.profile"}]` |  |  |  |  |  |  |
| Edit Layout screen | schermata |  | Content screens | Browser | The blocks of a screen's columns, dragged into a personal arrangement. | resources/views/settings/layouts, resources/js/components/layout-editor.ts | `[{"at": "resources/views/settings/layouts/edit.blade.php:35", "has": "layout-editor"}]` |  |  |  |  |  |  |
| Page editor | schermata |  | Website | Browser | The screen where a page is written, with autosaved drafts and the choice between three editors. | resources/views/pages/edit.blade.php, resources/views/pages/parts, resources/js/components/page-editor.js, resources/js/wysiwyg, resources/js/markdown, resources/js/wysiwyg-tinymce, resources/js/code | `[{"at": "resources/views/pages/edit.blade.php:8", "has": "data-page-id"}]` |  |  |  |  |  |  |
| WYSIWYG editor | schermata |  | Page editor | Browser | The visual editor, built on a copy of Lexical kept in the repository. | resources/js/wysiwyg, resources/js/components/wysiwyg-editor.js, resources/views/pages/parts/wysiwyg-editor.blade.php | `[{"at": "resources/js/wysiwyg/index.ts:47", "has": "createPageEditorInstance"}]` |  |  |  |  |  |  |
| Markdown editor | schermata |  | Page editor | Browser | The Markdown text editor with a preview. | resources/js/markdown, resources/js/components/markdown-editor.js, resources/views/pages/parts/markdown-editor.blade.php | `[{"at": "resources/js/markdown/index.mts:35", "has": "function init"}]` |  |  |  |  |  |  |
| TinyMCE editor | schermata |  | Page editor | Browser | The older visual editor, marked as deprecated. | resources/js/wysiwyg-tinymce, resources/js/components/wysiwyg-editor-tinymce.js, resources/views/pages/parts/wysiwyg-editor-tinymce.blade.php, public/libs/tinymce | `[{"at": "resources/views/pages/parts/form.blade.php:41", "has": "TinyMCE - Deprecated"}]` |  |  |  |  |  |  |
| Image manager | schermata |  | Page editor | Browser | The popup to upload, find, rename and delete images and drawings. | resources/views/pages/parts/image-manager.blade.php, resources/views/pages/parts/image-manager-list.blade.php, resources/views/pages/parts/image-manager-form.blade.php, resources/js/components/image-manager.js, resources/js/components/dropzone.js | `[{"at": "resources/js/components/image-manager.js:6", "has": "class ImageManager"}]` |  |  |  |  |  |  |
| Drawing frame | schermata |  | Page editor | Browser | The full-screen frame that shows the drawing editor and receives the drawing. | resources/js/services/drawio.ts | `[{"at": "resources/js/services/drawio.ts:120", "has": "createElement('iframe')"}]` |  |  |  |  |  |  |
| Editor toolbox | schermata |  | Page editor | Browser | The side panel of the editor: tags, attachments, templates, comments and contents. | resources/views/pages/parts/editor-toolbox.blade.php, resources/views/attachments, resources/js/components/editor-toolbox.ts, resources/js/components/attachments.js, resources/js/components/template-manager.js, resources/js/components/tag-manager.js | `[{"at": "resources/views/pages/parts/editor-toolbox.blade.php:26", "has": "attachments.manager"}]` |  |  |  |  |  |  |
| Browser storage | database |  | Page editor | Browser | What the editors keep in the browser: the last unsaved drawing (IndexedDB), an unsaved draft, Markdown editor settings, custom colours, code history. | resources/js/services/store.ts, resources/js/markdown/settings.ts | `[{"at": "resources/js/components/page-editor.js:155", "has": "localStorage"}]` |  |  |  |  |  |  |
| My Account screens | schermata |  | Website | Browser | The signed-in user's own details, access, preferences and API tokens. | resources/views/users/account, resources/views/users/api-tokens | `[{"at": "resources/views/users/account/layout.blade.php:1", "has": "@extends"}]` |  |  |  |  |  |  |
| Profile Details screen | schermata |  | My Account screens | Browser | Name, e-mail, language and avatar, and the deletion of the own account. | resources/views/users/account/profile.blade.php, resources/views/users/account/delete.blade.php | `[{"at": "resources/views/users/account/profile.blade.php:6", "has": "/my-account/profile"}]` |  |  |  |  |  |  |
| Access & Security screen | schermata |  | My Account screens | Browser | Password change, multi-factor setup, connected social accounts and API tokens. | resources/views/users/account/auth.blade.php | `[{"at": "resources/views/users/account/auth.blade.php:7", "has": "/my-account/auth/password"}]` |  |  |  |  |  |  |
| Preferences screens | schermata |  | My Account screens | Browser | Interface, shortcut and notification preferences. | resources/views/users/account/interface.blade.php, resources/views/users/account/shortcuts.blade.php, resources/views/users/account/notifications.blade.php | `[{"at": "resources/views/users/account/notifications.blade.php:5", "has": "/my-account/notifications"}]` |  |  |  |  |  |  |
| API Token screens | schermata |  | My Account screens | Browser | Creation, edit and deletion of API tokens. | resources/views/users/api-tokens | `[{"at": "resources/views/users/api-tokens/create.blade.php:10", "has": "/api-tokens/"}]` |  |  |  |  |  |  |
| Settings screens | schermata |  | Website | Browser | The administration of the instance. | resources/views/settings, resources/views/users/index.blade.php, resources/views/users/create.blade.php, resources/views/users/edit.blade.php, resources/views/users/delete.blade.php | `[{"at": "resources/views/settings/parts/navbar.blade.php:2", "has": "nav"}]` |  |  |  |  |  |  |
| Settings screen | schermata |  | Settings screens | Browser | Features and security, customization, registration, lists and sorting. | resources/views/settings/categories, resources/views/settings/layout.blade.php | `[{"at": "resources/views/settings/categories/features.blade.php:5", "has": "/settings/features"}]` |  |  |  |  |  |  |
| Maintenance screen | schermata |  | Settings screens | Browser | Image cleanup, test e-mail, reference regeneration and the recycle bin's counts. | resources/views/settings/maintenance.blade.php | `[{"at": "resources/views/settings/maintenance.blade.php:34", "has": "cleanup-images"}]` |  |  |  |  |  |  |
| Recycle Bin screens | schermata |  | Settings screens | Browser | Deleted content, its restore and its permanent deletion. | resources/views/settings/recycle-bin | `[{"at": "resources/views/settings/recycle-bin/index.blade.php:23", "has": "/settings/recycle-bin/empty"}]` |  |  |  |  |  |  |
| Audit Log screen | schermata |  | Settings screens | Browser | The recorded activities with filters. | resources/views/settings/audit.blade.php | `[{"at": "resources/views/settings/audit.blade.php:12", "has": "/settings/audit"}]` |  |  |  |  |  |  |
| Users screens | schermata |  | Settings screens | Browser | The list of users, the form of one user, its deletion and its multi-factor reset. | resources/views/users/index.blade.php, resources/views/users/create.blade.php, resources/views/users/edit.blade.php, resources/views/users/delete.blade.php, resources/views/users/parts | `[{"at": "resources/views/users/create.blade.php:12", "has": "/settings/users/create"}]` |  |  |  |  |  |  |
| Roles screens | schermata |  | Settings screens | Browser | The roles and their permissions. | resources/views/settings/roles | `[{"at": "resources/views/settings/roles/create.blade.php:12", "has": "/settings/roles/new"}]` |  |  |  |  |  |  |
| Webhooks screens | schermata |  | Settings screens | Browser | The webhooks, their address, events and last result. | resources/views/settings/webhooks, resources/js/components/webhook-events.js | `[{"at": "resources/views/settings/webhooks/create.blade.php:12", "has": "/settings/webhooks/create"}]` |  |  |  |  |  |  |
| Sort Rule screens | schermata |  | Settings screens | Browser | The rules that sort a book automatically. | resources/views/settings/sort-rules, resources/js/components/sort-rule-manager.ts | `[{"at": "resources/views/settings/sort-rules/create.blade.php:12", "has": "/settings/sorting/rules"}]` |  |  |  |  |  |  |
| API Documentation screen | schermata |  | Website | Browser | The endpoints of the REST API with their parameters and examples. | resources/views/api-docs | `[{"at": "resources/views/api-docs/index.blade.php:16", "has": "$docs"}]` |  |  |  |  |  |  |
| Help and licences screens | schermata |  | Website | Browser | Editor help and the licences of the libraries. | resources/views/help | `[{"at": "routes/web.php:391", "has": "/help/wysiwyg"}]` |  |  |  |  |  |  |
| Error screens | schermata |  | Website | Browser | Not found, server error, maintenance and debug pages. | resources/views/errors | `[{"at": "app/App/MetaController.php:32", "has": "errors.404"}]` |  |  |  |  |  |  |
| Application server | servizio o API |  | BookStack | Server host | The Laravel program behind the website: its routes, the content logic, permissions, search, uploads and notifications. | app, routes/web.php, bootstrap, public/index.php, public/.htaccess, public/web.config, resources/views | `[{"at": "app/App/Providers/RouteServiceProvider.php:49", "has": "routes/web.php"}]` |  |  |  |  |  |  |
| Sign-in | autenticazione |  | Application server |  | How a person gets in: the four sign-in methods, social accounts, registration, invitations, password reset and multi-factor. | app/Access | `[{"at": "app/Config/auth.php:33", "has": "guards"}]` |  |  |  |  |  |  |
| Log in routes | servizio o API |  | Sign-in |  | The sign-in with e-mail and password or with LDAP, and the sign-out. | app/Access/Controllers/LoginController.php, app/Access/LoginService.php, app/Access/Guards/LdapSessionGuard.php, app/Access/LdapService.php, app/Access/Ldap.php | `[{"at": "routes/web.php:350", "has": "/login"}]` |  |  |  |  |  | GET /login, POST /login, POST /logout |
| SAML 2.0 routes | servizio o API |  | Sign-in |  | The service-provider side of SAML 2.0. | app/Access/Controllers/Saml2Controller.php, app/Access/Saml2Service.php | `[{"at": "routes/web.php:361", "has": "/saml2/login"}]` |  |  |  |  |  | POST /saml2/login, POST /saml2/logout, GET /saml2/metadata, GET /saml2/sls, POST /saml2/acs, GET /saml2/acs |
| OpenID Connect routes | servizio o API |  | Sign-in |  | The client side of OpenID Connect. | app/Access/Controllers/OidcController.php, app/Access/Oidc | `[{"at": "routes/web.php:373", "has": "/oidc/login"}]` |  |  |  |  |  | POST /oidc/login, GET /oidc/callback, POST /oidc/logout |
| Social sign-in routes | servizio o API |  | Sign-in |  | Sign-in, registration and account connection through ten social providers. | app/Access/Controllers/SocialController.php, app/Access/SocialAuthService.php, app/Access/SocialDriverManager.php | `[{"at": "routes/web.php:343", "has": "/login/service/"}]` |  |  |  |  |  | GET /login/service/{socialDriver}, GET /login/service/{socialDriver}/callback, POST /login/service/{socialDriver}/detach, GET /register/service/{socialDriver} |
| Multi-factor routes | servizio o API |  | Sign-in |  | Setup and check of mobile app codes and backup codes. | app/Access/Controllers/MfaController.php, app/Access/Controllers/MfaTotpController.php, app/Access/Controllers/MfaBackupCodesController.php, app/Access/Mfa | `[{"at": "routes/web.php:329", "has": "/mfa/setup"}]` |  |  |  |  |  | GET /mfa/setup, GET /mfa/totp/generate, POST /mfa/totp/confirm, GET /mfa/backup_codes/generate, POST /mfa/backup_codes/confirm, GET /mfa/verify, POST /mfa/totp/verify, POST /mfa/backup_codes/verify, DELETE /mfa/{method}/remove |
| Registration routes | servizio o API |  | Sign-in |  | Registration, e-mail confirmation and invitations. | app/Access/Controllers/RegisterController.php, app/Access/Controllers/ConfirmEmailController.php, app/Access/Controllers/UserInviteController.php, app/Access/RegistrationService.php, app/Access/EmailConfirmationService.php, app/Access/UserInviteService.php, app/Access/UserTokenService.php | `[{"at": "routes/web.php:358", "has": "/register"}]` |  |  |  |  |  | GET /register, POST /register, GET /register/confirm, GET /register/confirm/awaiting, POST /register/confirm/resend, GET /register/confirm/{token}, POST /register/confirm/accept, GET /register/invite/{token}, POST /register/invite/{token} |
| Password reset routes | servizio o API |  | Sign-in |  | Reset link by e-mail and the new password. | app/Access/Controllers/ForgotPasswordController.php, app/Access/Controllers/ResetPasswordController.php | `[{"at": "routes/web.php:383", "has": "/password/email"}]` |  |  |  |  |  | GET /password/email, POST /password/email, GET /password/reset/{token}, POST /password/reset |
| Group synchronisation | funzionalità |  | Sign-in |  | Roles given to a user from the groups of LDAP, SAML 2.0 or OpenID Connect. | app/Access/GroupSyncService.php | `[{"at": "app/Access/GroupSyncService.php:73", "has": "syncUserWithFoundGroups"}]` |  |  |  |  |  |  |
| Content routes | servizio o API |  | Application server |  | The routes of shelves, books, chapters and pages. | app/Entities/Controllers, app/Sorting, app/Permissions/PermissionsController.php, app/References/ReferenceController.php, app/App/HomeController.php | `[{"at": "routes/web.php:47", "has": "Shelves"}]` |  |  |  |  |  |  |
| Home route | servizio o API |  | Content routes |  | The start page. | app/App/HomeController.php | `[{"at": "routes/web.php:228", "has": "HomeController"}]` |  |  |  |  |  | GET /, GET /home |
| Shelf routes | servizio o API |  | Content routes |  | Shelves listed, shown, created, changed and deleted. | app/Entities/Controllers/BookshelfController.php | `[{"at": "routes/web.php:50", "has": "/shelves/"}]` |  |  |  |  |  | GET /create-shelf, GET /shelves, POST /shelves, GET /shelves/{slug}/edit, GET /shelves/{slug}/delete, GET /shelves/{slug}, PUT /shelves/{slug}, DELETE /shelves/{slug} |
| Book routes | servizio o API |  | Content routes |  | Books listed, shown, created, changed, copied, converted and deleted. | app/Entities/Controllers/BookController.php | `[{"at": "routes/web.php:68", "has": "/books/"}]` |  |  |  |  |  | GET /shelves/{shelfSlug}/create-book, POST /shelves/{shelfSlug}/create-book, GET /create-book, GET /books, POST /books, GET /books/{slug}/edit, PUT /books/{slug}, DELETE /books/{id}, GET /books/{slug}, GET /books/{slug}/delete, GET /books/{bookSlug}/copy, POST /books/{bookSlug}/copy, POST /books/{bookSlug}/convert-to-shelf |
| Chapter routes | servizio o API |  | Content routes |  | Chapters shown, created, changed, moved, copied, converted and deleted. | app/Entities/Controllers/ChapterController.php | `[{"at": "routes/web.php:129", "has": "/create-chapter"}]` |  |  |  |  |  | GET /books/{bookSlug}/create-chapter, POST /books/{bookSlug}/create-chapter, GET /books/{bookSlug}/chapter/{chapterSlug}, PUT /books/{bookSlug}/chapter/{chapterSlug}, GET /books/{bookSlug}/chapter/{chapterSlug}/move, PUT /books/{bookSlug}/chapter/{chapterSlug}/move, GET /books/{bookSlug}/chapter/{chapterSlug}/copy, POST /books/{bookSlug}/chapter/{chapterSlug}/copy, GET /books/{bookSlug}/chapter/{chapterSlug}/edit, POST /books/{bookSlug}/chapter/{chapterSlug}/convert-to-book, GET /books/{bookSlug}/chapter/{chapterSlug}/delete, DELETE /books/{bookSlug}/chapter/{chapterSlug} |
| Page routes | servizio o API |  | Content routes |  | Pages shown, drafted, saved, moved, copied and deleted. | app/Entities/Controllers/PageController.php, app/Entities/Controllers/PageUpdateDraftController.php | `[{"at": "routes/web.php:94", "has": "/page/{pageSlug}"}]` |  |  |  |  |  | GET /pages/recently-updated, GET /books/{bookSlug}/create-page, POST /books/{bookSlug}/create-guest-page, GET /books/{bookSlug}/draft/{pageId}, POST /books/{bookSlug}/draft/{pageId}, GET /books/{bookSlug}/page/{pageSlug}, GET /books/{bookSlug}/page/{pageSlug}/edit, GET /books/{bookSlug}/page/{pageSlug}/move, PUT /books/{bookSlug}/page/{pageSlug}/move, GET /books/{bookSlug}/page/{pageSlug}/copy, POST /books/{bookSlug}/page/{pageSlug}/copy, GET /books/{bookSlug}/page/{pageSlug}/delete, GET /books/{bookSlug}/draft/{pageId}/delete, PUT /books/{bookSlug}/page/{pageSlug}, DELETE /books/{bookSlug}/page/{pageSlug}, DELETE /books/{bookSlug}/draft/{pageId}, DELETE /page-user-drafts/{pageId}, GET /books/{bookSlug}/chapter/{chapterSlug}/create-page, POST /books/{bookSlug}/chapter/{chapterSlug}/create-guest-page, PUT /ajax/page/{id}/save-draft, GET /ajax/page/{id}, DELETE /ajax/page/{id}, GET /link/{id} |
| Revision routes | servizio o API |  | Content routes |  | Revisions of a page listed, compared, restored and deleted. | app/Entities/Controllers/PageRevisionController.php | `[{"at": "routes/web.php:119", "has": "/restore"}]` |  |  |  |  |  | GET /books/{bookSlug}/page/{pageSlug}/revisions, GET /books/{bookSlug}/page/{pageSlug}/revision/{revisionNum}, GET /books/{bookSlug}/page/{pageSlug}/revision/{revisionNum}/changes, PUT /books/{bookSlug}/page/{pageSlug}/revision/{revisionNum}/restore, DELETE /books/{bookSlug}/page/{pageSlug}/revision/{revisionNum}/delete, GET /books/{bookSlug}/page/{pageSlug}/revisions/{revisionId}, GET /books/{bookSlug}/page/{pageSlug}/revisions/{revisionId}/changes |
| Template routes | servizio o API |  | Content routes |  | The pages marked as templates, for the editor. | app/Entities/Controllers/PageTemplateController.php | `[{"at": "routes/web.php:209", "has": "/templates"}]` |  |  |  |  |  | GET /templates, GET /templates/{templateId} |
| Book sort routes | servizio o API |  | Content routes |  | The order of a book's content, by hand or by a rule. | app/Sorting/BookSortController.php, app/Sorting/BookSorter.php | `[{"at": "routes/web.php:81", "has": "/sort"}]` |  |  |  |  |  | GET /books/{slug}/sort-item, GET /books/{bookSlug}/sort, PUT /books/{bookSlug}/sort |
| Content permission routes | servizio o API |  | Content routes |  | The permissions of one content item. | app/Permissions/PermissionsController.php, app/Entities/Tools/PermissionsUpdater.php | `[{"at": "routes/web.php:57", "has": "updateForShelf"}]` |  |  |  |  |  | GET /shelves/{slug}/permissions, PUT /shelves/{slug}/permissions, POST /shelves/{slug}/copy-permissions, GET /books/{bookSlug}/permissions, PUT /books/{bookSlug}/permissions, GET /books/{bookSlug}/page/{pageSlug}/permissions, PUT /books/{bookSlug}/page/{pageSlug}/permissions, GET /books/{bookSlug}/chapter/{chapterSlug}/permissions, PUT /books/{bookSlug}/chapter/{chapterSlug}/permissions, GET /permissions/form-row/{entityType}/{roleId} |
| Reference routes | servizio o API |  | Content routes |  | Where an item is linked from. | app/References/ReferenceController.php | `[{"at": "routes/web.php:59", "has": "ReferenceController"}]` |  |  |  |  |  | GET /shelves/{slug}/references, GET /books/{slug}/references, GET /books/{bookSlug}/page/{pageSlug}/references, GET /books/{bookSlug}/chapter/{chapterSlug}/references |
| Interaction routes | servizio o API |  | Application server |  | Comments, tags, favourites and watches. | app/Activity/Controllers | `[{"at": "routes/web.php:186", "has": "/comment/"}]` |  |  |  |  |  |  |
| Comment routes | servizio o API |  | Interaction routes |  | Comments written, changed, archived and deleted. | app/Activity/Controllers/CommentController.php, app/Activity/CommentRepo.php | `[{"at": "routes/web.php:186", "has": "savePageComment"}]` |  |  |  |  |  | POST /comment/{pageId}, PUT /comment/{id}/archive, PUT /comment/{id}/unarchive, PUT /comment/{id}, DELETE /comment/{id} |
| Tag routes | servizio o API |  | Interaction routes |  | The list of tags and the suggestions for names and values. | app/Activity/Controllers/TagController.php, app/Activity/TagRepo.php | `[{"at": "routes/web.php:181", "has": "/tags"}]` |  |  |  |  |  | GET /tags, GET /ajax/tags/suggest/names, GET /ajax/tags/suggest/values |
| Favourite routes | servizio o API |  | Interaction routes |  | Favourites listed, added and removed. | app/Activity/Controllers/FavouriteController.php | `[{"at": "routes/web.php:214", "has": "/favourites/add"}]` |  |  |  |  |  | GET /favourites, POST /favourites/add, POST /favourites/remove |
| Watch routes | servizio o API |  | Interaction routes |  | The level at which a person watches an item. | app/Activity/Controllers/WatchController.php, app/Activity/Tools/UserEntityWatchOptions.php | `[{"at": "routes/web.php:218", "has": "/watching/update"}]` |  |  |  |  |  | PUT /watching/update |
| Upload routes | servizio o API |  | Application server |  | Images, drawings and attachments. | app/Uploads/Controllers | `[{"at": "routes/web.php:152", "has": "Image routes"}]` |  |  |  |  |  |  |
| Image routes | servizio o API |  | Upload routes |  | Images and drawings listed, uploaded, served, replaced and deleted. | app/Uploads/Controllers/ImageController.php, app/Uploads/Controllers/GalleryImageController.php, app/Uploads/Controllers/DrawioImageController.php | `[{"at": "routes/web.php:154", "has": "/images/gallery"}]` |  |  |  |  |  | GET /uploads/images/{path}, GET /images/gallery, POST /images/gallery, GET /images/drawio, GET /images/drawio/base64/{id}, POST /images/drawio, GET /images/edit/{id}, PUT /images/{id}/file, PUT /images/{id}/rebuild-thumbnails, PUT /images/{id}, DELETE /images/{id} |
| Attachment routes | servizio o API |  | Upload routes |  | Attachments and links uploaded, downloaded, ordered and deleted. | app/Uploads/Controllers/AttachmentController.php, app/Uploads/AttachmentService.php | `[{"at": "routes/web.php:166", "has": "/attachments/upload"}]` |  |  |  |  |  | GET /attachments/{id}, POST /attachments/upload, POST /attachments/upload/{id}, POST /attachments/link, PUT /attachments/{id}, GET /attachments/edit/{id}, GET /attachments/get/page/{pageId}, PUT /attachments/sort/page/{pageId}, DELETE /attachments/{id} |
| Search routes | servizio o API |  | Application server |  | Search of content, suggestions, selectors and users. | app/Search/SearchController.php, app/Users/Controllers/UserSearchController.php | `[{"at": "routes/web.php:196", "has": "/search"}]` |  |  |  |  |  | GET /search, GET /search/book/{bookId}, GET /search/chapter/{bookId}, GET /search/entity/siblings, GET /search/entity-selector, GET /search/entity-selector-templates, GET /search/suggest, GET /search/users/select, GET /search/users/mention |
| Export routes | servizio o API |  | Application server |  | A book, chapter or page as PDF, HTML, Markdown, plain text or ZIP. | app/Exports/Controllers/BookExportController.php, app/Exports/Controllers/ChapterExportController.php, app/Exports/Controllers/PageExportController.php | `[{"at": "routes/web.php:95", "has": "/export/pdf"}]` |  |  |  |  |  | GET /books/{bookSlug}/export/html, GET /books/{bookSlug}/export/pdf, GET /books/{bookSlug}/export/markdown, GET /books/{bookSlug}/export/zip, GET /books/{bookSlug}/export/plaintext, GET /books/{bookSlug}/page/{pageSlug}/export/pdf, GET /books/{bookSlug}/page/{pageSlug}/export/html, GET /books/{bookSlug}/page/{pageSlug}/export/markdown, GET /books/{bookSlug}/page/{pageSlug}/export/plaintext, GET /books/{bookSlug}/page/{pageSlug}/export/zip, GET /books/{bookSlug}/chapter/{chapterSlug}/export/pdf, GET /books/{bookSlug}/chapter/{chapterSlug}/export/html, GET /books/{bookSlug}/chapter/{chapterSlug}/export/markdown, GET /books/{bookSlug}/chapter/{chapterSlug}/export/plaintext, GET /books/{bookSlug}/chapter/{chapterSlug}/export/zip |
| Import routes | servizio o API |  | Application server |  | ZIP imports uploaded, reviewed, run and deleted. | app/Exports/Controllers/ImportController.php | `[{"at": "routes/web.php:222", "has": "/import"}]` |  |  |  |  |  | GET /import, POST /import, GET /import/{id}, POST /import/{id}, DELETE /import/{id} |
| Account routes | servizio o API |  | Application server |  | The signed-in user's own account. | app/Users/Controllers/UserAccountController.php, app/Users/Controllers/UserPreferencesController.php, app/Users/Controllers/UserProfileController.php, app/View/LayoutController.php, app/Api/UserApiTokenController.php | `[{"at": "routes/web.php:261", "has": "User Account"}]` |  |  |  |  |  |  |
| My account routes | servizio o API |  | Account routes |  | Profile, password, preferences and deletion of the own account, and public profiles. | app/Users/Controllers/UserAccountController.php, app/Users/Controllers/UserProfileController.php | `[{"at": "routes/web.php:264", "has": "/my-account/profile"}]` |  |  |  |  |  | GET /my-account, GET /my-account/profile, PUT /my-account/profile, GET /my-account/shortcuts, PUT /my-account/shortcuts, GET /my-account/notifications, PUT /my-account/notifications, GET /my-account/interface, PUT /my-account/interface, GET /my-account/auth, PUT /my-account/auth/password, GET /my-account/delete, DELETE /my-account, GET /user/{slug} |
| Preference routes | servizio o API |  | Account routes |  | View, sort, expansion, dark mode and code language preferences. | app/Users/Controllers/UserPreferencesController.php | `[{"at": "routes/web.php:280", "has": "/preferences/toggle-dark-mode"}]` |  |  |  |  |  | PATCH /preferences/change-view/{type}, PATCH /preferences/change-sort/{type}, PATCH /preferences/change-expansion/{type}, PATCH /preferences/toggle-dark-mode, PATCH /preferences/update-code-language-favourite |
| Layout routes | servizio o API |  | Account routes |  | The personal arrangement of a screen's blocks. | app/View | `[{"at": "routes/web.php:285", "has": "/layouts/{location}"}]` |  |  |  |  |  | GET /layouts/{location}, PUT /layouts/{location}, PUT /layouts/{location}/reset |
| API token routes | servizio o API |  | Account routes |  | API tokens created, changed and deleted. | app/Api/UserApiTokenController.php | `[{"at": "routes/web.php:290", "has": "/api-tokens/"}]` |  |  |  |  |  | GET /api-tokens/{userId}/create, POST /api-tokens/{userId}/create, GET /api-tokens/{userId}/{tokenId}, PUT /api-tokens/{userId}/{tokenId}, GET /api-tokens/{userId}/{tokenId}/delete, DELETE /api-tokens/{userId}/{tokenId} |
| Administration routes | servizio o API |  | Application server |  | The administration of the instance. | app/Settings, app/Users/Controllers/UserController.php, app/Users/Controllers/RoleController.php, app/Activity/Controllers/AuditLogController.php, app/Activity/Controllers/WebhookController.php, app/Sorting/SortRuleController.php, app/Entities/Controllers/RecycleBinController.php | `[{"at": "routes/web.php:322", "has": "/settings"}]` |  |  |  |  |  |  |
| Settings routes | servizio o API |  | Administration routes |  | The instance's settings by category. | app/Settings/SettingController.php, app/Settings/AppSettingsStore.php, app/Settings/SettingService.php | `[{"at": "routes/web.php:324", "has": "/settings/{category}"}]` |  |  |  |  |  | GET /settings, GET /settings/{category}, POST /settings/{category} |
| Maintenance routes | servizio o API |  | Administration routes |  | Image cleanup, test e-mail and reference regeneration. | app/Settings/MaintenanceController.php | `[{"at": "routes/web.php:236", "has": "cleanup-images"}]` |  |  |  |  |  | GET /settings/maintenance, DELETE /settings/maintenance/cleanup-images, POST /settings/maintenance/send-test-email, POST /settings/maintenance/regenerate-references |
| Recycle bin routes | servizio o API |  | Administration routes |  | Deleted content listed, restored and destroyed. | app/Entities/Controllers/RecycleBinController.php, app/Entities/Repos/DeletionRepo.php | `[{"at": "routes/web.php:242", "has": "/settings/recycle-bin/empty"}]` |  |  |  |  |  | GET /settings/recycle-bin, POST /settings/recycle-bin/empty, GET /settings/recycle-bin/{id}/destroy, DELETE /settings/recycle-bin/{id}, GET /settings/recycle-bin/{id}/restore, POST /settings/recycle-bin/{id}/restore |
| Audit log route | servizio o API |  | Administration routes |  | The recorded activities. | app/Activity/Controllers/AuditLogController.php | `[{"at": "routes/web.php:249", "has": "/settings/audit"}]` |  |  |  |  |  | GET /settings/audit |
| User routes | servizio o API |  | Administration routes |  | Users listed, created, changed and deleted. | app/Users/Controllers/UserController.php, app/Users/UserRepo.php | `[{"at": "routes/web.php:255", "has": "/settings/users/create"}]` |  |  |  |  |  | GET /settings/users, GET /settings/users/create, GET /settings/users/{id}/delete, POST /settings/users/create, GET /settings/users/{id}, PUT /settings/users/{id}, DELETE /settings/users/{id}, DELETE /settings/users/{id}/mfa |
| Role routes | servizio o API |  | Administration routes |  | Roles and their permissions. | app/Users/Controllers/RoleController.php, app/Permissions/PermissionsRepo.php | `[{"at": "routes/web.php:299", "has": "/settings/roles/new"}]` |  |  |  |  |  | GET /settings/roles, GET /settings/roles/new, POST /settings/roles/new, GET /settings/roles/delete/{id}, DELETE /settings/roles/delete/{id}, GET /settings/roles/{id}, PUT /settings/roles/{id} |
| Webhook routes | servizio o API |  | Administration routes |  | Webhooks created, changed and deleted. | app/Activity/Controllers/WebhookController.php | `[{"at": "routes/web.php:308", "has": "/settings/webhooks/create"}]` |  |  |  |  |  | GET /settings/webhooks, GET /settings/webhooks/create, POST /settings/webhooks/create, GET /settings/webhooks/{id}, PUT /settings/webhooks/{id}, GET /settings/webhooks/{id}/delete, DELETE /settings/webhooks/{id} |
| Sort rule routes | servizio o API |  | Administration routes |  | Rules that sort a book automatically. | app/Sorting/SortRuleController.php | `[{"at": "routes/web.php:316", "has": "/settings/sorting/rules"}]` |  |  |  |  |  | GET /settings/sorting/rules/new, POST /settings/sorting/rules, GET /settings/sorting/rules/{id}, PUT /settings/sorting/rules/{id}, DELETE /settings/sorting/rules/{id} |
| Status and meta routes | servizio o API |  | Application server |  | The health status, what browsers and crawlers ask for, help, licences and the not-found page. | app/Settings/StatusController.php, app/App/MetaController.php, app/App/PwaManifestBuilder.php, app/Uploads/FaviconHandler.php | `[{"at": "routes/web.php:26", "has": "/status"}]` |  |  |  |  |  | GET /status, GET /robots.txt, GET /favicon.ico, GET /manifest.json, GET /licenses, GET /opensearch.xml, GET /help/tinymce, GET /help/wysiwyg, GET /{fallbackPlaceholder} |
| API documentation routes | servizio o API |  | Application server |  | The pages of the API documentation, built from the routes, the controllers and the examples of dev/api. | app/Api/ApiDocsController.php, app/Api/ApiDocsGenerator.php, dev/api | `[{"at": "routes/web.php:42", "has": "/api/docs"}]` |  |  |  |  |  | GET /api, GET /api/docs, GET /api/docs/download |
| Theme file route | servizio o API |  | Application server |  | Public files of the active theme. | app/Theming/ThemeController.php | `[{"at": "routes/web.php:394", "has": "/theme/{theme}/{path}"}]` |  |  |  |  |  | GET /theme/{theme}/{path} |
| Content store | funzionalità |  | Application server |  | What creates, changes, moves, copies, converts and deletes content, with its revisions, index and references. | app/Entities/Repos, app/Entities/Queries, app/Entities/Tools | `[{"at": "app/Entities/Repos/BaseRepo.php:42", "has": "function create"}]` |  |  |  |  |  |  |
| Recycle bin | funzionalità |  | Content store |  | Soft deletion, restore, permanent destruction and automatic clearing after RECYCLE_BIN_LIFETIME days. | app/Entities/Tools/TrashCan.php | `[{"at": "app/Entities/Tools/TrashCan.php:318", "has": "autoClearOld"}]` |  |  |  |  |  |  |
| Page rendering | funzionalità |  | Content store |  | A page's HTML with its includes resolved, filtered and cached. | app/Entities/Tools/PageContent.php, app/Util/HtmlContentFilter.php, app/Util/HtmlPurifier | `[{"at": "app/Entities/Tools/PageContent.php:314", "has": "function render"}]` |  |  |  |  |  |  |
| Permission engine | funzionalità |  | Application server |  | What each role may see and do, and the joint table that lists are filtered with. | app/Permissions | `[{"at": "app/Permissions/JointPermissionBuilder.php:54", "has": "rebuildForEntity"}]` |  |  |  |  |  |  |
| Search index | funzionalità |  | Application server |  | The scored terms of every content item and the queries on them. | app/Search/SearchIndex.php, app/Search/SearchRunner.php, app/Search/SearchTextTokenizer.php | `[{"at": "app/Search/SearchIndex.php:35", "has": "indexEntity"}]` |  |  |  |  |  |  |
| Reference index | funzionalità |  | Application server |  | The links between content items, and their rewriting when an item's address changes. | app/References | `[{"at": "app/References/ReferenceStore.php:19", "has": "updateForEntity"}]` |  |  |  |  |  |  |
| Activity log | funzionalità |  | Application server |  | What records every activity and starts the webhooks and the notifications. | app/Activity/Tools/ActivityLogger.php, app/Activity/ActivityQueries.php, app/Activity/ActivityType.php | `[{"at": "app/Activity/Tools/ActivityLogger.php:27", "has": "function add"}]` |  |  |  |  |  |  |
| Notification e-mails | coda |  | Application server |  | The e-mails the server sends, queued on the job queue (run at once with the default sync connection). | app/Activity/Notifications, app/Access/Notifications, app/App/MailNotification.php, app/Settings/TestEmailNotification.php | `[{"at": "app/App/MailNotification.php:12", "has": "implements ShouldQueue"}]` |  |  |  |  |  |  |
| Webhook calls | coda |  | Application server |  | The job that posts an activity to a webhook's address. | app/Activity/DispatchWebhookJob.php, app/Activity/Tools/WebhookFormatter.php | `[{"at": "app/Activity/DispatchWebhookJob.php:20", "has": "implements ShouldQueue"}]` |  |  |  |  |  |  |
| Upload storage | funzionalità |  | Application server |  | Where uploaded images and files are written and read, on the local disk or on S3, with the thumbnails. | app/Uploads/ImageService.php, app/Uploads/ImageRepo.php, app/Uploads/ImageStorage.php, app/Uploads/ImageStorageDisk.php, app/Uploads/ImageResizer.php, app/Uploads/FileStorage.php, app/Config/filesystems.php | `[{"at": "app/Uploads/FileStorage.php:49", "has": "uploadFile"}]` |  |  |  |  |  |  |
| User avatars | funzionalità |  | Application server |  | The download of a user's avatar. | app/Uploads/UserAvatars.php | `[{"at": "app/Uploads/UserAvatars.php:26", "has": "fetchAndAssignToUser"}]` |  |  |  |  |  |  |
| Export and import tools | funzionalità |  | Application server |  | The formatting of exports, the PDF engines (dompdf, wkhtmltopdf or a command), the ZIP export and its import. | app/Exports/ExportFormatter.php, app/Exports/PdfGenerator.php, app/Exports/ZipExports, app/Exports/ImportRepo.php | `[{"at": "app/Exports/PdfGenerator.php:23", "has": "function fromHtml"}]` |  |  |  |  |  |  |
| Theme system | funzionalità |  | Application server |  | What loads the active theme, its modules, views and event listeners. | app/Theming, app/App/Providers/ThemeServiceProvider.php | `[{"at": "app/Theming/ThemeService.php:109", "has": "loadModules"}]` |  |  |  |  |  |  |
| Translations | funzionalità |  | Application server |  | The choice of the language and the texts in 53 languages. | app/Translation, lang, app/Http/Middleware/Localization.php | `[{"at": "app/Translation/FileLoader.php:8", "has": "class FileLoader"}]` |  |  |  |  |  |  |
| Request safeguards | funzionalità |  | Application server |  | The middleware of every request: sessions, forgery check, content security policy, throttling, error pages. | app/Http, app/Util/CspService.php, app/Util/SsrUrlValidator.php, app/Exceptions | `[{"at": "app/Http/Kernel.php:28", "has": "middlewareGroups"}]` |  |  |  |  |  |  |
| Job queue | coda |  | Application server |  | Where e-mails and webhook calls wait: run at once by default, or kept in the database or Redis for a worker. | app/Config/queue.php | `[{"at": "app/Config/queue.php:15", "has": "QUEUE_CONNECTION"}]` |  |  |  |  |  |  |
| Public uploads folder | filesystem |  | Application server |  | Images served directly by the web server, with local storage. | public/uploads | `[{"at": "app/Config/filesystems.php:34", "has": "public_path()"}]` |  |  |  |  |  |  |
| Secure uploads folder | filesystem |  | Application server |  | Attachments, import files and, with secure images, the images, outside the public folder. | storage/uploads | `[{"at": "app/Config/filesystems.php:42", "has": "uploads/files/"}]` |  |  |  |  |  |  |
| Cache and session files | filesystem |  | Application server |  | The default place of cache entries, sessions, compiled views and the HTML filter's definitions. | storage/framework | `[{"at": "app/Config/cache.php:51", "has": "framework/cache"}]` |  |  |  |  |  |  |
| Application log file | filesystem |  | Application server |  | The log of errors and warnings. | storage/logs | `[{"at": "app/Config/logging.php:50", "has": "logs/laravel.log"}]` |  |  |  |  |  |  |
| PDF fonts folder | filesystem |  | Application server |  | Fonts the dompdf engine uses and the metrics it writes beside them. | storage/fonts | `[{"at": "app/Exports/PdfGenerator.php:87", "has": "fonts/dompdf"}]` |  |  |  |  |  |  |
| Themes folder | filesystem |  | Application server |  | The active theme's functions, views, public files and modules. | themes | `[{"at": "app/Theming/ThemeService.php:111", "has": "theme_path('modules')"}]` |  |  |  |  |  |  |
| REST API | servizio o API |  | BookStack | Server host | The JSON interface under /api for programs of others. | routes/api.php, app/Http/ApiController.php, app/Api | `[{"at": "app/App/Providers/RouteServiceProvider.php:72", "has": "routes/api.php"}]` |  |  |  |  |  |  |
| API access check | autenticazione |  | REST API |  | The token (or the browser's session, for reading only) checked before every API route. | app/Http/Middleware/ApiAuthenticate.php, app/Api/ApiTokenGuard.php, app/Http/Middleware/ThrottleApiRequests.php | `[{"at": "app/Api/ApiTokenGuard.php:79", "has": "getAuthorisedUserFromRequest"}]` |  |  |  |  |  |  |
| Content endpoints | servizio o API |  | REST API |  | Pages, chapters, books and shelves. | app/Entities/Controllers/PageApiController.php, app/Entities/Controllers/ChapterApiController.php, app/Entities/Controllers/BookApiController.php, app/Entities/Controllers/BookshelfApiController.php | `[{"at": "routes/api.php:25", "has": "'pages'"}]` |  |  |  |  |  | GET /api/pages, POST /api/pages, GET /api/pages/{id}, PUT /api/pages/{id}, DELETE /api/pages/{id}, GET /api/chapters, POST /api/chapters, GET /api/chapters/{id}, PUT /api/chapters/{id}, DELETE /api/chapters/{id}, GET /api/books, POST /api/books, GET /api/books/{id}, PUT /api/books/{id}, DELETE /api/books/{id}, GET /api/shelves, POST /api/shelves, GET /api/shelves/{id}, PUT /api/shelves/{id}, DELETE /api/shelves/{id} |
| Export and import endpoints | servizio o API |  | REST API |  | Exports in five formats and ZIP imports. | app/Exports/Controllers/PageExportApiController.php, app/Exports/Controllers/ChapterExportApiController.php, app/Exports/Controllers/BookExportApiController.php, app/Exports/Controllers/ImportApiController.php | `[{"at": "routes/api.php:96", "has": "imports/{id}"}]` |  |  |  |  |  | GET /api/pages/{id}/export/html, GET /api/pages/{id}/export/pdf, GET /api/pages/{id}/export/plaintext, GET /api/pages/{id}/export/markdown, GET /api/pages/{id}/export/zip, GET /api/chapters/{id}/export/html, GET /api/chapters/{id}/export/pdf, GET /api/chapters/{id}/export/plaintext, GET /api/chapters/{id}/export/markdown, GET /api/chapters/{id}/export/zip, GET /api/books/{id}/export/html, GET /api/books/{id}/export/pdf, GET /api/books/{id}/export/plaintext, GET /api/books/{id}/export/markdown, GET /api/books/{id}/export/zip, GET /api/imports, POST /api/imports, GET /api/imports/{id}, POST /api/imports/{id}, DELETE /api/imports/{id} |
| Upload endpoints | servizio o API |  | REST API |  | Attachments and images. | app/Uploads/Controllers/AttachmentApiController.php, app/Uploads/Controllers/ImageGalleryApiController.php | `[{"at": "routes/api.php:67", "has": "'attachments'"}]` |  |  |  |  |  | GET /api/attachments, POST /api/attachments, GET /api/attachments/{id}, PUT /api/attachments/{id}, DELETE /api/attachments/{id}, GET /api/image-gallery, POST /api/image-gallery, GET /api/image-gallery/url/data, GET /api/image-gallery/{id}, GET /api/image-gallery/{id}/data, PUT /api/image-gallery/{id}, DELETE /api/image-gallery/{id} |
| Interaction endpoints | servizio o API |  | REST API |  | Comments, tags and search. | app/Activity/Controllers/CommentApiController.php, app/Activity/Controllers/TagApiController.php, app/Search/SearchApiController.php | `[{"at": "routes/api.php:75", "has": "'comments'"}]` |  |  |  |  |  | GET /api/comments, POST /api/comments, GET /api/comments/{id}, PUT /api/comments/{id}, DELETE /api/comments/{id}, GET /api/tags/names, GET /api/tags/values-for-name, GET /api/search, GET /api/search/book/{id}, GET /api/search/chapter/{id} |
| Administration endpoints | servizio o API |  | REST API |  | Users, roles, content permissions, recycle bin, audit log, system details and the API description. | app/Users/Controllers/UserApiController.php, app/Users/Controllers/RoleApiController.php, app/Permissions/ContentPermissionApiController.php, app/Entities/Controllers/RecycleBinApiController.php, app/Activity/Controllers/AuditLogApiController.php, app/App/SystemApiController.php, app/Api/ApiDocsController.php | `[{"at": "routes/api.php:119", "has": "'users'"}]` |  |  |  |  |  | GET /api/audit-log, GET /api/content-permissions/{contentType}/{contentId}, PUT /api/content-permissions/{contentType}/{contentId}, GET /api/docs.json, GET /api/recycle-bin, PUT /api/recycle-bin/{deletionId}, DELETE /api/recycle-bin/{deletionId}, GET /api/roles, POST /api/roles, GET /api/roles/{id}, PUT /api/roles/{id}, DELETE /api/roles/{id}, GET /api/system, GET /api/users, POST /api/users, GET /api/users/{id}, PUT /api/users/{id}, DELETE /api/users/{id} |
| Console commands | funzionalità |  | BookStack | Server host | The artisan commands an administrator runs on the server. | artisan, app/Console | `[{"at": "app/Console/Kernel.php:29", "has": "/Commands"}]` |  |  |  |  |  |  |
| User commands | funzionalità |  | Console commands | Server host | Creation of an administrator, deletion of users, multi-factor reset, avatar refresh. | app/Console/Commands/CreateAdminCommand.php, app/Console/Commands/DeleteUsersCommand.php, app/Console/Commands/ResetMfaCommand.php, app/Console/Commands/RefreshAvatarCommand.php, app/Console/Commands/HandlesSingleUser.php | `[{"at": "app/Console/Commands/CreateAdminCommand.php:19", "has": "bookstack:create-admin"}]` |  |  |  |  |  |  |
| Content commands | funzionalità |  | Console commands | Server host | Sort rules, image cleanup, clearing of activity, revisions and views, shelf permissions. | app/Console/Commands/AssignSortRuleCommand.php, app/Console/Commands/CleanupImagesCommand.php, app/Console/Commands/ClearActivityCommand.php, app/Console/Commands/ClearRevisionsCommand.php, app/Console/Commands/ClearViewsCommand.php, app/Console/Commands/CopyShelfPermissionsCommand.php | `[{"at": "app/Console/Commands/CleanupImagesCommand.php:16", "has": "bookstack:cleanup-images"}]` |  |  |  |  |  |  |
| Index commands | funzionalità |  | Console commands | Server host | Regeneration of permissions, references and search. | app/Console/Commands/RegeneratePermissionsCommand.php, app/Console/Commands/RegenerateReferencesCommand.php, app/Console/Commands/RegenerateSearchCommand.php | `[{"at": "app/Console/Commands/RegenerateSearchCommand.php:17", "has": "bookstack:regenerate-search"}]` |  |  |  |  |  |  |
| Database commands | funzionalità |  | Console commands | Server host | Replacement of the instance's address in the data, and the SQL that upgrades the text encoding. | app/Console/Commands/UpdateUrlCommand.php, app/Console/Commands/UpgradeDatabaseEncodingCommand.php | `[{"at": "app/Console/Commands/UpdateUrlCommand.php:15", "has": "bookstack:update-url"}]` |  |  |  |  |  |  |
| Module install command | funzionalità |  | Console commands | Server host | Installation of a theme module from a ZIP file or an address. | app/Console/Commands/InstallModuleCommand.php | `[{"at": "app/Console/Commands/InstallModuleCommand.php:22", "has": "bookstack:install-module"}]` |  |  |  |  |  |  |
| System CLI | altro |  | Console commands | Server host | A built PHP archive shipped in the root, whose source is not in this repository. | bookstack-system-cli | `[{"at": "bookstack-system-cli:6", "has": "phar"}]` |  |  |  |  |  |  |
| Database | database |  | BookStack | Mysql | The tables of the application, defined by 107 migrations. | database/migrations, app/Config/database.php | `[{"at": "app/Config/database.php:65", "has": "'mysql'"}]` |  |  |  |  |  |  |
| User | entità |  | Database | Database | A person's account (or the guest account); the first migration creates the administrator's. | app/Users/Models/User.php, store:mysql/users | `[{"at": "database/migrations/2014_10_12_000000_create_users_table.php:16", "has": "'users'"}]` |  |  |  |  |  |  |
| Role | entità |  | Database | Database | A named set of permissions given to users. | app/Users/Models/Role.php, app/Permissions/Models/RolePermission.php, store:mysql/roles, store:mysql/role_user, store:mysql/role_permissions, store:mysql/permission_role | `[{"at": "database/migrations/2015_08_29_105422_add_roles_and_permissions.php:27", "has": "'roles'"}]` |  |  |  |  |  |  |
| Social account | entità |  | Database | Database | The connection of a user with an account at a social provider. | app/Access/SocialAccount.php, store:mysql/social_accounts | `[{"at": "database/migrations/2015_09_04_165821_create_social_accounts_table.php:14", "has": "social_accounts"}]` |  |  |  |  |  |  |
| Multi-factor value | entità |  | Database | Database | A user's encrypted multi-factor method. | app/Access/Mfa/MfaValue.php, store:mysql/mfa_values | `[{"at": "database/migrations/2021_06_30_173111_create_mfa_values_table.php:14", "has": "mfa_values"}]` |  |  |  |  |  |  |
| E-mailed access link | entità |  | Database | Database | The one-time links of confirmations, invitations and password resets. | app/Access/UserTokenService.php, store:mysql/email_confirmations, store:mysql/user_invites, store:mysql/password_resets | `[{"at": "database/migrations/2019_08_17_140214_add_user_invites_table.php:14", "has": "user_invites"}]` |  |  |  |  |  |  |
| API token | entità |  | Database | Database | The id and hashed secret a program signs in with. | app/Api/ApiToken.php, store:mysql/api_tokens | `[{"at": "database/migrations/2019_12_29_120917_add_api_auth.php:18", "has": "api_tokens"}]` |  |  |  |  |  |  |
| Session | entità |  | Database | Database | A signed-in browser's session, in files by default or in the table, Redis or Memcached. | app/Config/session.php, store:mysql/sessions | `[{"at": "database/migrations/2017_01_21_163602_create_sessions_table.php:14", "has": "'sessions'"}]` |  |  |  |  |  |  |
| Shelf | entità |  | Database | Database | A group of books. | app/Entities/Models/Bookshelf.php, store:mysql/entities, store:mysql/entity_container_data, store:mysql/bookshelves_books | `[{"at": "app/Entities/Models/Bookshelf.php:15", "has": "class Bookshelf"}]` |  |  |  |  |  |  |
| Book | entità |  | Database | Database | A book of chapters and pages. | app/Entities/Models/Book.php, store:mysql/entities, store:mysql/entity_container_data | `[{"at": "app/Entities/Models/Book.php:29", "has": "class Book"}]` |  |  |  |  |  |  |
| Chapter | entità |  | Database | Database | A group of pages in a book. | app/Entities/Models/Chapter.php, store:mysql/entities, store:mysql/entity_container_data | `[{"at": "app/Entities/Models/Chapter.php:16", "has": "class Chapter"}]` |  |  |  |  |  |  |
| Page | entità |  | Database | Database | A page with its HTML, Markdown and plain text. | app/Entities/Models/Page.php, app/Entities/Models/EntityPageData.php, store:mysql/entities, store:mysql/entity_page_data | `[{"at": "database/migrations/2025_09_15_132850_create_entities_table.php:48", "has": "entity_page_data"}]` |  |  |  |  |  |  |
| Page revision | entità |  | Database | Database | The content of a page at one save. | app/Entities/Models/PageRevision.php, store:mysql/page_revisions | `[{"at": "database/migrations/2015_08_09_093534_create_page_revisions_table.php:14", "has": "page_revisions"}]` |  |  |  |  |  |  |
| Page draft | entità |  | Database | Database | A user's unsaved changes to a page. | app/Entities/Models/PageUpdateDraft.php, store:mysql/page_update_drafts | `[{"at": "database/migrations/2026_11_01_111505_split_page_drafts_from_revisions.php:16", "has": "page_update_drafts"}]` |  |  |  |  |  |  |
| Old address | entità |  | Database | Database | A former address of a content item. | app/Entities/Models/SlugHistory.php, store:mysql/slug_history | `[{"at": "database/migrations/2025_11_23_161812_create_slug_history_table.php:16", "has": "slug_history"}]` |  |  |  |  |  |  |
| Deletion | entità |  | Database | Database | An entry of the recycle bin. | app/Entities/Models/Deletion.php, store:mysql/deletions | `[{"at": "database/migrations/2020_09_27_210528_create_deletions_table.php:14", "has": "deletions"}]` |  |  |  |  |  |  |
| Tag | entità |  | Database | Database | A name and value on a content item. | app/Activity/Models/Tag.php, store:mysql/tags | `[{"at": "database/migrations/2016_05_06_185215_create_tags_table.php:14", "has": "'tags'"}]` |  |  |  |  |  |  |
| Comment | entità |  | Database | Database | A comment or reply on a page. | app/Activity/Models/Comment.php, store:mysql/comments | `[{"at": "database/migrations/2017_08_01_130541_create_comments_table.php:16", "has": "comments"}]` |  |  |  |  |  |  |
| Mention | entità |  | Database | Database | A user already notified of a mention. | app/Activity/Models/MentionHistory.php, store:mysql/mention_history | `[{"at": "database/migrations/2025_12_15_140219_create_mention_history_table.php:14", "has": "mention_history"}]` |  |  |  |  |  |  |
| View | entità |  | Database | Database | How often a user viewed an item. | app/Activity/Models/View.php, store:mysql/views | `[{"at": "database/migrations/2015_11_21_145609_create_views_table.php:14", "has": "views"}]` |  |  |  |  |  |  |
| Favourite | entità |  | Database | Database | An item a user marked. | app/Activity/Models/Favourite.php, store:mysql/favourites | `[{"at": "database/migrations/2021_05_15_173110_create_favourites_table.php:14", "has": "favourites"}]` |  |  |  |  |  |  |
| Watch | entità |  | Database | Database | The level at which a user watches an item. | app/Activity/Models/Watch.php, store:mysql/watches | `[{"at": "database/migrations/2023_07_31_104430_create_watches_table.php:14", "has": "watches"}]` |  |  |  |  |  |  |
| Activity | entità |  | Database | Database | One recorded action. | app/Activity/Models/Activity.php, store:mysql/activities | `[{"at": "database/migrations/2015_08_16_142133_create_activities_table.php:14", "has": "activities"}]` |  |  |  |  |  |  |
| Webhook | entità |  | Database | Database | An address with the events sent to it and its last result. | app/Activity/Models/Webhook.php, app/Activity/Models/WebhookTrackedEvent.php, store:mysql/webhooks, store:mysql/webhook_tracked_events | `[{"at": "database/migrations/2021_12_07_111343_create_webhooks_table.php:14", "has": "webhooks"}]` |  |  |  |  |  |  |
| Image | entità |  | Database | Database | The record of an uploaded image, drawing, cover or avatar. | app/Uploads/Image.php, store:mysql/images | `[{"at": "database/migrations/2015_07_13_172121_create_images_table.php:14", "has": "images"}]` |  |  |  |  |  |  |
| Attachment | entità |  | Database | Database | A file or link attached to a page. | app/Uploads/Attachment.php, store:mysql/attachments | `[{"at": "database/migrations/2016_10_09_142037_create_attachments_table.php:16", "has": "attachments"}]` |  |  |  |  |  |  |
| Pending import | entità |  | Database | Database | An uploaded ZIP waiting to be imported. | app/Exports/Import.php, store:mysql/imports | `[{"at": "database/migrations/2024_11_02_160700_create_imports_table.php:14", "has": "imports"}]` |  |  |  |  |  |  |
| Content permission | entità |  | Database | Database | What one role may do with one item. | app/Permissions/Models/EntityPermission.php, store:mysql/entity_permissions | `[{"at": "app/Permissions/Models/EntityPermission.php:19", "has": "class EntityPermission"}]` |  |  |  |  |  |  |
| Joint permission | entità |  | Database | Database | The computed visibility of each item for each role. | app/Permissions/Models/JointPermission.php, store:mysql/joint_permissions | `[{"at": "database/migrations/2016_04_20_192649_create_joint_permissions_table.php:17", "has": "joint_permissions"}]` |  |  |  |  |  |  |
| Search term | entità |  | Database | Database | A scored word of a content item. | app/Search/SearchTerm.php, store:mysql/search_terms | `[{"at": "database/migrations/2017_03_19_091553_create_search_index_table.php:15", "has": "search_terms"}]` |  |  |  |  |  |  |
| Reference | entità |  | Database | Database | A link from one item to another. | app/References/Reference.php, store:mysql/references | `[{"at": "database/migrations/2022_08_17_092941_create_references_table.php:14", "has": "references"}]` |  |  |  |  |  |  |
| Setting | entità |  | Database | Database | A setting of the instance or a preference of one user. | app/Settings/Setting.php, app/Config/setting-defaults.php, store:mysql/settings | `[{"at": "database/migrations/2015_08_30_125859_create_settings_table.php:14", "has": "settings"}]` |  |  |  |  |  |  |
| Sort rule | entità |  | Database | Database | An ordered list of sort operations. | app/Sorting/SortRule.php, store:mysql/sort_rules | `[{"at": "database/migrations/2025_01_29_180933_create_sort_rules_table.php:14", "has": "sort_rules"}]` |  |  |  |  |  |  |
| Queued job | entità |  | Database | Database | An e-mail or webhook call that waits for a worker, or that failed. | app/Config/queue.php, store:mysql/jobs, store:mysql/failed_jobs | `[{"at": "database/migrations/2021_12_13_152024_create_jobs_table.php:14", "has": "jobs"}]` |  |  |  |  |  |  |
| Cached entry | entità |  | Database | Database | Cache entries when CACHE_DRIVER is database. | app/Config/cache.php, store:mysql/cache | `[{"at": "database/migrations/2017_01_21_163556_create_cache_table.php:14", "has": "'cache'"}]` |  |  |  |  |  |  |
| Front-end build | altro |  | BookStack |  | The npm scripts that build the browser code with esbuild and the styles with Sass, check and test it. | package.json, package-lock.json, .npmrc, tsconfig.json, dev/build, eslint.config.mjs, jest.config.ts | `[{"at": "package.json:9", "has": "dev/build/esbuild.mjs production"}]` |  |  |  |  |  |  |
| Development containers | altro |  | BookStack |  | The containers for local work: the PHP server, MySQL, the asset watcher and the mail catcher; and the image of the database compatibility run. | docker-compose.yml, dev/docker | `[{"at": "docker-compose.yml:18", "has": "app:"}]` |  |  |  |  |  |  |
| Sample data seeders | altro |  | BookStack |  | What fills a database with users, roles, content and an API token for tests and local work. | database/seeders, database/factories | `[{"at": "database/seeders/DummyContentSeeder.php:21", "has": "class DummyContentSeeder"}]` |  |  |  |  |  |  |
| Test suites | altro |  | BookStack |  | The PHPUnit tests of the server and the Jest tests of the browser code. | tests, phpunit.xml, resources/js/wysiwyg/lexical/core/__tests__, resources/js/services/__tests__ | `[{"at": "phpunit.xml:8", "has": "Application Test Suite"}]` |  |  |  |  |  |  |
| Workflows | altro |  | BookStack |  | The checks and jobs the repository host runs. | .forgejo/workflows, crowdin.yml, phpcs.xml, phpstan.neon.dist | `[{"at": ".forgejo/workflows/test-php.yml:1", "has": "test-php"}]` |  |  |  |  |  |  |
| PHP tests workflow | altro |  | Workflows |  | PHPUnit on four PHP versions. | .forgejo/workflows/test-php.yml | `[{"at": ".forgejo/workflows/test-php.yml:88", "has": "phpunit"}]` |  |  |  |  |  |  |
| Migration tests workflow | altro |  | Workflows |  | Migration, rollback and migration again on MariaDB. | .forgejo/workflows/test-migrations.yml | `[{"at": ".forgejo/workflows/test-migrations.yml:75", "has": "migrate:rollback"}]` |  |  |  |  |  |  |
| JavaScript tests workflow | altro |  | Workflows |  | Type check and Jest. | .forgejo/workflows/test-js.yml | `[{"at": ".forgejo/workflows/test-js.yml:32", "has": "test:ci"}]` |  |  |  |  |  |  |
| Code checks workflows | altro |  | Workflows |  | ESLint, PHP_CodeSniffer and PHPStan. | .forgejo/workflows/lint-js.yml, .forgejo/workflows/lint-php.yml, .forgejo/workflows/analyse-php.yml | `[{"at": ".forgejo/workflows/analyse-php.yml:45", "has": "check-static"}]` |  |  |  |  |  |  |
| Translation sync workflow | lavoro a orario |  | Workflows |  | The daily exchange of texts with Crowdin. | .forgejo/workflows/sync-translations.yml, crowdin.yml | `[{"at": ".forgejo/workflows/sync-translations.yml:9", "has": "30 4 * * *"}]` |  |  |  |  |  |  |
| Dependency monitoring workflow | altro |  | Workflows |  | The lockfiles sent to Snyk. | .forgejo/workflows/update-snyk.yml | `[{"at": ".forgejo/workflows/update-snyk.yml:26", "has": "composer.lock"}]` |  |  |  |  |  |  |
| Licence list generators | altro |  | BookStack |  | The scripts that write the lists of library licences the website shows. | dev/licensing | `[{"at": "composer.json:79", "has": "gen-js-licenses"}]` |  |  |  |  |  |  |

## 4. Flows

### Sign-in with e-mail and password

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Log in screen, Log in routes, User, Session, Activity log, Activity |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Log in screen | the Log in button |

**Effects**

| node | what |
| --- | --- |
| Session | a signed-in session |
| Activity | the sign-in recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Log in screen | e-mail and password | attiva | resources/views/auth/parts/login-form-standard.blade.php:30 | auth.log_in |
| 2 | Log in screen | Log in routes | e-mail, password and the remember choice | chiama | resources/views/auth/parts/login-form-standard.blade.php:1 | url('/login') |
| 3 | User | Log in routes | the account of the e-mail and its password hash | legge | app/Access/LoginService.php:167 | auth()->attempt |
| 4 | Log in routes | Session | the signed-in user | scrive | app/Access/LoginService.php:51 | auth()->login |
| 5 | Log in routes | Activity log | the sign-in | chiama | app/Access/LoginService.php:52 | AUTH_LOGIN |
| 6 | Activity log | Activity | the sign-in record | scrive | app/Activity/Tools/ActivityLogger.php:39 | activity->save |

### Sign-in with LDAP

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Log in screen, Log in routes, LDAP directory, User, Group synchronisation, Role, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Log in screen | the Log in button |

**Effects**

| node | what |
| --- | --- |
| Session | a signed-in session |
| User | the account exists |
| Role | roles from the directory groups |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Log in screen | username and password | attiva | resources/views/auth/parts/login-form-ldap.blade.php:24 | auth.log_in |
| 2 | Log in screen | Log in routes | username and password | chiama | resources/views/auth/parts/login-form-ldap.blade.php:1 | url('/login') |
| 3 | Log in routes | LDAP directory | the search of the user and the bind with the password | chiama | app/Access/Guards/LdapSessionGuard.php:74 | validateUserCredentials |
| 4 | LDAP directory | Log in routes | name, e-mail, groups and thumbnail | trasferisce | app/Access/LdapService.php:65 | searchAndGetEntries |
| 5 | Log in routes | User | the account, created at the first sign-in | scrive | app/Access/Guards/LdapSessionGuard.php:127 | registerUser |
| 6 | Log in routes | Group synchronisation | the user and the directory groups | chiama | app/Access/Guards/LdapSessionGuard.php:92 | syncGroups |
| 7 | Group synchronisation | Role | the roles of the matching groups | scrive | app/Access/GroupSyncService.php:80 | sync($groupsAsRoles) |
| 8 | Log in routes | Session | the signed-in user | scrive | app/Access/Guards/LdapSessionGuard.php:100 | this->login |

### Sign-in with SAML 2.0

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Log in screen, SAML 2.0 routes, SAML 2.0 identity provider, Cache and session files, User, Group synchronisation, Role, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Log in screen | the sign-in button |
| rotta | SAML 2.0 routes | POST /saml2/acs |

**Effects**

| node | what |
| --- | --- |
| Session | a signed-in session |
| User | the account exists |
| Role | roles from the provider's groups |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Log in screen | the choice to sign in | attiva | resources/views/auth/parts/login-form-saml2.blade.php:5 | saml-login |
| 2 | Log in screen | SAML 2.0 routes | the sign-in request | chiama | resources/views/auth/parts/login-form-saml2.blade.php:1 | /saml2/login |
| 3 | SAML 2.0 routes | SAML 2.0 identity provider | the authentication request, by browser redirect | chiama | app/Access/Saml2Service.php:44 | toolKit->login |
| 4 | SAML 2.0 identity provider | SAML 2.0 routes | the signed response | chiama | routes/web.php:365 | startAcs |
| 5 | SAML 2.0 routes | Cache and session files | the encrypted response for ten seconds | scrive | app/Access/Controllers/Saml2Controller.php:91 | cache()->set |
| 6 | SAML 2.0 routes | User | the account, created at the first sign-in | scrive | app/Access/Saml2Service.php:368 | findOrRegister |
| 7 | SAML 2.0 routes | Group synchronisation | the user and the provider's groups | chiama | app/Access/Saml2Service.php:375 | syncUserWithFoundGroups |
| 8 | Group synchronisation | Role | the roles of the matching groups | scrive | app/Access/GroupSyncService.php:80 | sync($groupsAsRoles) |
| 9 | SAML 2.0 routes | Session | the signed-in user | scrive | app/Access/Saml2Service.php:378 | login($user, 'saml2') |

### Sign-in with OpenID Connect

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Log in screen, OpenID Connect routes, OpenID Connect provider, User, User avatars, Group synchronisation, Role, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Log in screen | the sign-in button |
| rotta | OpenID Connect routes | GET /oidc/callback |

**Effects**

| node | what |
| --- | --- |
| Session | a signed-in session |
| User | the account exists |
| Role | roles from the provider's groups |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Log in screen | the choice to sign in | attiva | resources/views/auth/parts/login-form-oidc.blade.php:5 | oidc-login |
| 2 | Log in screen | OpenID Connect routes | the sign-in request | chiama | resources/views/auth/parts/login-form-oidc.blade.php:1 | /oidc/login |
| 3 | OpenID Connect routes | OpenID Connect provider | the authorization request, by browser redirect, after the discovery where it is on | chiama | app/Access/Oidc/OidcService.php:49 | getAuthorizationUrl |
| 4 | OpenID Connect provider | OpenID Connect routes | the authorization code | chiama | routes/web.php:374 | /oidc/callback |
| 5 | OpenID Connect routes | OpenID Connect provider | the code exchanged for the tokens | chiama | app/Access/Oidc/OidcService.php:84 | getAccessToken |
| 6 | OpenID Connect routes | User | the account, created at the first sign-in | scrive | app/Access/Oidc/OidcService.php:222 | findOrRegister |
| 7 | OpenID Connect routes | User avatars | the picture's address, where the option is on | chiama | app/Access/Oidc/OidcService.php:232 | assignToUserFromUrl |
| 8 | User avatars | User | the avatar | scrive | app/Uploads/UserAvatars.php:74 | user->save |
| 9 | OpenID Connect routes | Group synchronisation | the user and the provider's groups | chiama | app/Access/Oidc/OidcService.php:237 | syncUserWithFoundGroups |
| 10 | Group synchronisation | Role | the roles of the matching groups | scrive | app/Access/GroupSyncService.php:80 | sync($groupsAsRoles) |
| 11 | OpenID Connect routes | Session | the signed-in user | scrive | app/Access/Oidc/OidcService.php:240 | login($user, 'oidc') |

### Sign-in with a social account

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Log in screen, Register screen, Social sign-in routes, Google OAuth, GitHub OAuth, Facebook sign-in, Slack sign-in, X (Twitter) sign-in, Microsoft Entra ID OAuth, Okta OAuth, GitLab OAuth, Twitch OAuth, Discord OAuth, Social account, User, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Log in screen | a provider's button |
| controllo dell'interfaccia | Register screen | a provider's button |
| rotta | Social sign-in routes | GET /login/service/{socialDriver}/callback |

**Effects**

| node | what |
| --- | --- |
| Session | a signed-in session |
| User | a new account, when registering |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Log in screen | the chosen provider | attiva | resources/views/auth/login.blade.php:20 | social-login- |
| 2 | Visitor | Register screen | the chosen provider | attiva | resources/views/auth/register.blade.php:52 | social-register- |
| 3 | Log in screen | Social sign-in routes | the chosen provider | chiama | resources/views/auth/login.blade.php:20 | /login/service/ |
| 4 | Register screen | Social sign-in routes | the chosen provider | chiama | resources/views/auth/register.blade.php:52 | /register/service/ |
| 5 | Social sign-in routes | Google OAuth | the authorization request | chiama | app/Access/SocialDriverManager.php:18 | 'google' |
| 6 | Social sign-in routes | GitHub OAuth | the authorization request | chiama | app/Access/SocialDriverManager.php:19 | 'github' |
| 7 | Social sign-in routes | Facebook sign-in | the authorization request | chiama | app/Access/SocialDriverManager.php:20 | 'facebook' |
| 8 | Social sign-in routes | Slack sign-in | the authorization request | chiama | app/Access/SocialDriverManager.php:21 | 'slack' |
| 9 | Social sign-in routes | X (Twitter) sign-in | the authorization request | chiama | app/Access/SocialDriverManager.php:22 | 'twitter' |
| 10 | Social sign-in routes | Microsoft Entra ID OAuth | the authorization request | chiama | app/Access/SocialDriverManager.php:23 | 'azure' |
| 11 | Social sign-in routes | Okta OAuth | the authorization request | chiama | app/Access/SocialDriverManager.php:24 | 'okta' |
| 12 | Social sign-in routes | GitLab OAuth | the authorization request | chiama | app/Access/SocialDriverManager.php:25 | 'gitlab' |
| 13 | Social sign-in routes | Twitch OAuth | the authorization request | chiama | app/Access/SocialDriverManager.php:26 | 'twitch' |
| 14 | Social sign-in routes | Discord OAuth | the authorization request | chiama | app/Access/SocialDriverManager.php:27 | 'discord' |
| 15 | Google OAuth | Social sign-in routes | the person's identity | chiama | app/Config/services.php:37 | google/callback |
| 16 | GitHub OAuth | Social sign-in routes | the person's identity | chiama | app/Config/services.php:28 | github/callback |
| 17 | Facebook sign-in | Social sign-in routes | the person's identity | chiama | app/Config/services.php:56 | facebook/callback |
| 18 | Slack sign-in | Social sign-in routes | the person's identity | chiama | app/Config/services.php:47 | slack/callback |
| 19 | X (Twitter) sign-in | Social sign-in routes | the person's identity | chiama | app/Config/services.php:65 | twitter/callback |
| 20 | Microsoft Entra ID OAuth | Social sign-in routes | the person's identity | chiama | app/Config/services.php:75 | azure/callback |
| 21 | Okta OAuth | Social sign-in routes | the person's identity | chiama | app/Config/services.php:84 | okta/callback |
| 22 | GitLab OAuth | Social sign-in routes | the person's identity | chiama | app/Config/services.php:94 | gitlab/callback |
| 23 | Twitch OAuth | Social sign-in routes | the person's identity | chiama | app/Config/services.php:104 | twitch/callback |
| 24 | Discord OAuth | Social sign-in routes | the person's identity | chiama | app/Config/services.php:113 | discord/callback |
| 25 | Social account | Social sign-in routes | the connection with the provider's account | legge | app/Access/SocialAuthService.php:81 | SocialAccount::query |
| 26 | Social sign-in routes | User | the new account, when registering | scrive | app/Access/Controllers/SocialController.php:131 | registerUser |
| 27 | Social sign-in routes | Session | the signed-in user | scrive | app/Access/SocialAuthService.php:119 | loginService->login |

### Connection of a social account

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Reader, Access & Security screen, Social sign-in routes, Social account |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Access & Security screen | connect or disconnect a social account |

**Effects**

| node | what |
| --- | --- |
| Social account | the account connected or disconnected |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Access & Security screen | the provider to connect or disconnect | attiva | resources/views/users/account/auth.blade.php:77 | /login/service/ |
| 2 | Access & Security screen | Social sign-in routes | the provider to connect or disconnect | chiama | resources/views/users/account/auth.blade.php:71 | /detach |
| 3 | Social sign-in routes | Social account | the connection saved or removed | scrive | app/Access/SocialAuthService.php:128 | socialAccounts()->save |

### Registration with e-mail confirmation

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Register screen, Registration routes, User, E-mailed access link, Notification e-mails, SMTP server, E-mail confirmation screens |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Register screen | the Create Account button |
| controllo dell'interfaccia | E-mail confirmation screens | the page the e-mailed link opens |

**Effects**

| node | what |
| --- | --- |
| User | a confirmed account |
| SMTP server | the confirmation e-mail sent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Register screen | name, e-mail and password | attiva | resources/views/auth/register.blade.php:42 | auth.create_account |
| 2 | Register screen | Registration routes | name, e-mail and password | chiama | resources/views/auth/register.blade.php:13 | /register |
| 3 | Registration routes | User | the new account with the default role | scrive | app/Access/RegistrationService.php:97 | createWithoutActivity |
| 4 | Registration routes | E-mailed access link | the confirmation link | scrive | app/Access/EmailConfirmationService.php:29 | createTokenForUser |
| 5 | Registration routes | Notification e-mails | the confirmation message | chiama | app/Access/EmailConfirmationService.php:31 | ConfirmEmailNotification |
| 6 | Notification e-mails | SMTP server | the confirmation message | trasferisce | app/Config/mail.php:34 | 'smtp' |
| 7 | Visitor | E-mail confirmation screens | the link of the e-mail | attiva | resources/views/auth/register-confirm-accept.blade.php:19 | common.continue |
| 8 | E-mail confirmation screens | Registration routes | the link's code | chiama | resources/views/auth/register-confirm-accept.blade.php:16 | /register/confirm/accept |
| 9 | Registration routes | User | the confirmed e-mail | scrive | app/Access/Controllers/ConfirmEmailController.php:85 | email_confirmed = true |

### Password reset

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Reset Password screens, Password reset routes, Notification e-mails, SMTP server, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Reset Password screens | the Send Reset Link and Reset Password buttons |

**Effects**

| node | what |
| --- | --- |
| User | a new password |
| SMTP server | the reset e-mail sent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Reset Password screens | the e-mail, then the new password | attiva | resources/views/auth/passwords/email.blade.php:19 | reset_password_send_button |
| 2 | Reset Password screens | Password reset routes | the e-mail | chiama | resources/views/auth/passwords/email.blade.php:10 | /password/email |
| 3 | Password reset routes | Notification e-mails | the reset link | chiama | app/Users/Models/User.php:349 | ResetPasswordNotification |
| 4 | Notification e-mails | SMTP server | the reset message | trasferisce | app/Config/mail.php:34 | 'smtp' |
| 5 | Reset Password screens | Password reset routes | the link's code and the new password | chiama | resources/views/auth/passwords/reset.blade.php:9 | /password/reset |
| 6 | Password reset routes | User | the new password hash | scrive | app/Access/Controllers/ResetPasswordController.php:56 | user->save |

### User invitation

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Administrator, Users screens, User routes, E-mailed access link, Notification e-mails, SMTP server, Visitor, Invitation screen, Registration routes, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Users screens | Save of a new user with invitation |
| controllo dell'interfaccia | Invitation screen | the Confirm Password button |

**Effects**

| node | what |
| --- | --- |
| User | an account with its own password |
| SMTP server | the invitation sent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Users screens | the new user's details and the invitation choice | attiva | resources/views/users/create.blade.php:22 | common.save |
| 2 | Users screens | User routes | the new user's details | chiama | resources/views/users/create.blade.php:12 | /settings/users/create |
| 3 | User routes | User | the new account | scrive | app/Users/UserRepo.php:111 | createWithoutActivity |
| 4 | User routes | E-mailed access link | the invitation link | scrive | app/Access/UserInviteService.php:21 | createTokenForUser |
| 5 | User routes | Notification e-mails | the invitation | chiama | app/Users/UserRepo.php:114 | sendInvitation |
| 6 | Notification e-mails | SMTP server | the invitation message | trasferisce | app/Config/mail.php:34 | 'smtp' |
| 7 | Visitor | Invitation screen | the password | attiva | resources/views/auth/invite-set-password.blade.php:19 | user_invite_page_confirm_button |
| 8 | Invitation screen | Registration routes | the link's code and the password | chiama | resources/views/auth/invite-set-password.blade.php:10 | /register/invite/ |
| 9 | E-mailed access link | Registration routes | the link checked | legge | app/Access/Controllers/UserInviteController.php:64 | checkTokenAndGetUserId |
| 10 | Registration routes | User | the password hash and the confirmed e-mail | scrive | app/Access/Controllers/UserInviteController.php:72 | user->save |

### Multi-factor setup

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Reader, Multi-factor setup screens, Multi-factor routes, Multi-factor value, Activity log, Activity |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Multi-factor setup screens | the Confirm and Enable button |

**Effects**

| node | what |
| --- | --- |
| Multi-factor value | the method enabled |
| Activity | the setup recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Multi-factor setup screens | the method and its first code | attiva | resources/views/mfa/totp-generate.blade.php:34 | mfa_gen_confirm_and_enable |
| 2 | Multi-factor setup screens | Multi-factor routes | the code of the mobile app, or the accepted backup codes | chiama | resources/views/mfa/totp-generate.blade.php:22 | /mfa/totp/confirm |
| 3 | Multi-factor routes | Multi-factor value | the encrypted method | scrive | app/Access/Controllers/MfaTotpController.php:70 | upsertWithValue |
| 4 | Multi-factor routes | Activity log | the setup | chiama | app/Access/Controllers/MfaTotpController.php:72 | MFA_SETUP_METHOD |
| 5 | Activity log | Activity | the setup record | scrive | app/Activity/Tools/ActivityLogger.php:39 | activity->save |

### Multi-factor verification

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Verify Access screen, Multi-factor routes, Multi-factor value, Log in routes, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Verify Access screen | the Confirm button |

**Effects**

| node | what |
| --- | --- |
| Session | a signed-in session |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Verify Access screen | the code | attiva | resources/views/mfa/parts/verify-totp.blade.php:17 | common.confirm |
| 2 | Verify Access screen | Multi-factor routes | the code | chiama | resources/views/mfa/parts/verify-totp.blade.php:5 | /mfa/totp/verify |
| 3 | Multi-factor value | Multi-factor routes | the user's method | legge | app/Access/Controllers/MfaTotpController.php:97 | getValueForUser |
| 4 | Multi-factor routes | Log in routes | the sign-in that waited | chiama | app/Access/Controllers/MfaTotpController.php:108 | reattemptLoginFor |
| 5 | Log in routes | Session | the signed-in user | scrive | app/Access/LoginService.php:51 | auth()->login |

### Sign-out

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Reader, Page header, Log in routes, SAML 2.0 routes, OpenID Connect routes, SAML 2.0 identity provider, OpenID Connect provider, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Page header | the Logout button |

**Effects**

| node | what |
| --- | --- |
| Session | no session |
| SAML 2.0 identity provider | signed out there too |
| OpenID Connect provider | signed out there too |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Page header | the sign-out | attiva | resources/views/layouts/parts/header-user-menu.blade.php:51 | data-shortcut="logout" |
| 2 | Page header | Log in routes | the sign-out | chiama | resources/views/layouts/parts/header-user-menu.blade.php:46 | '/logout' |
| 3 | Page header | SAML 2.0 routes | the sign-out | chiama | resources/views/layouts/parts/header-user-menu.blade.php:44 | /saml2/logout |
| 4 | Page header | OpenID Connect routes | the sign-out | chiama | resources/views/layouts/parts/header-user-menu.blade.php:45 | /oidc/logout |
| 5 | SAML 2.0 routes | Log in routes | the local sign-out | chiama | app/Access/Saml2Service.php:60 | loginService->logout |
| 6 | OpenID Connect routes | Log in routes | the local sign-out | chiama | app/Access/Oidc/OidcService.php:309 | loginService->logout |
| 7 | SAML 2.0 routes | SAML 2.0 identity provider | the single sign-out request | chiama | app/Access/Saml2Service.php:63 | toolKit->logout |
| 8 | OpenID Connect routes | OpenID Connect provider | the end of the session, where an endpoint is set | chiama | app/Access/Oidc/OidcService.php:323 | endSessionEndpoint |
| 9 | Log in routes | Session | the session invalidated | scrive | app/Access/LoginService.php:218 | session()->invalidate |

### Page reading

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Books screens, Page routes, Page, Page rendering, Comment, View, Page screen |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Books screens | a page in the list |
| rotta | Page routes | GET /books/{bookSlug}/page/{pageSlug} |

**Effects**

| node | what |
| --- | --- |
| Page screen | the page shown |
| View | the view counted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Books screens | the chosen page | attiva | resources/views/books/show.blade.php:36 | pages.parts.list-item |
| 2 | Books screens | Page routes | the page's address | chiama | resources/views/entities/list-item-basic.blade.php:2 | entity->getUrl() |
| 3 | Page | Page routes | the visible page of the address | legge | app/Entities/Controllers/PageController.php:142 | findVisibleBySlugsOrFail |
| 4 | Page routes | Page rendering | the page's HTML | chiama | app/Entities/Controllers/PageController.php:153 | pageContent->render |
| 5 | Comment | Page routes | the page's comments | legge | app/Entities/Controllers/PageController.php:156 | CommentTree |
| 6 | Page routes | View | one more view of the user | scrive | app/Entities/Controllers/PageController.php:159 | View::incrementFor |
| 7 | Page rendering | Page screen | the filtered HTML | trasferisce | resources/views/pages/show.blade.php:23 | page-display |

### Page creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Editor, Books screens, Page editor, Page routes, Content store, Page, Page revision, Search index, Search term, Reference index, Reference, Permission engine, Joint permission, Activity log, Activity |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Books screens | New Page |
| controllo dell'interfaccia | Page editor | the Save Page button |

**Effects**

| node | what |
| --- | --- |
| Page | a published page |
| Page revision | its first revision |
| Search term | the page can be found |
| Reference | its links recorded |
| Joint permission | its visibility computed |
| Activity | the creation recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Editor | Books screens | the new page | attiva | resources/views/books/parts/show-sidebar-section-actions.blade.php:6 | /create-page |
| 2 | Books screens | Page routes | the book or chapter | chiama | resources/views/books/parts/show-sidebar-section-actions.blade.php:6 | /create-page |
| 3 | Page routes | Content store | the empty draft page | chiama | app/Entities/Controllers/PageController.php:57 | getNewDraftPage |
| 4 | Editor | Page editor | name and content | attiva | resources/views/pages/parts/editor-toolbar.blade.php:125 | save-button |
| 5 | Page editor | Page routes | name and content | chiama | resources/views/pages/edit.blade.php:8 | page->getUrl() |
| 6 | Page routes | Content store | the draft to publish | chiama | app/Entities/Controllers/PageController.php:128 | publishDraft |
| 7 | Content store | Page | the published page | scrive | app/Entities/Repos/PageRepo.php:93 | baseRepo->update |
| 8 | Content store | Page revision | the first revision | scrive | app/Entities/Repos/PageRepo.php:97 | storeNewForPage |
| 9 | Content store | Search index | the page's text | chiama | app/Entities/Repos/BaseRepo.php:100 | indexForSearch |
| 10 | Search index | Search term | the scored words | scrive | app/Search/SearchIndex.php:114 | insert |
| 11 | Content store | Reference index | the page's links | chiama | app/Entities/Repos/BaseRepo.php:101 | updateForEntity |
| 12 | Reference index | Reference | the links | scrive | app/References/ReferenceStore.php:68 | insert |
| 13 | Content store | Permission engine | the page to compute | chiama | app/Entities/Repos/PageRepo.php:94 | rebuildPermissions |
| 14 | Permission engine | Joint permission | its visibility for each role | scrive | app/Permissions/JointPermissionBuilder.php:233 | joint_permissions |
| 15 | Content store | Activity log | the creation | chiama | app/Entities/Repos/PageRepo.php:100 | PAGE_CREATE |
| 16 | Activity log | Activity | the creation record | scrive | app/Activity/Tools/ActivityLogger.php:39 | activity->save |

### Page update

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Editor, Page screen, Page editor, Page routes, Content store, Page, Page draft, Page revision, Search index, Search term, Reference index, Reference, Activity log, Activity |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Page screen | Edit |
| controllo dell'interfaccia | Page editor | the Save Page button |

**Effects**

| node | what |
| --- | --- |
| Page | the page changed |
| Page draft | no draft left |
| Page revision | a new revision |
| Search term | the index renewed |
| Reference | the links renewed |
| Activity | the change recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Editor | Page screen | the page to edit | attiva | resources/views/pages/parts/show-sidebar-section-actions.blade.php:8 | /edit |
| 2 | Page screen | Page routes | the page to edit | chiama | resources/views/pages/parts/show-sidebar-section-actions.blade.php:8 | /edit |
| 3 | Page routes | Page editor | the page and its draft | trasferisce | app/Entities/Controllers/PageController.php:208 | pages.edit |
| 4 | Editor | Page editor | the changes and a changelog | attiva | resources/views/pages/parts/editor-toolbar.blade.php:125 | save-button |
| 5 | Page editor | Page routes | the new content | chiama | resources/views/pages/edit.blade.php:8 | page->getUrl() |
| 6 | Page routes | Content store | the new content | chiama | app/Entities/Controllers/PageController.php:225 | pageRepo->update |
| 7 | Content store | Page | the changed page | scrive | app/Entities/Repos/PageRepo.php:133 | page->save |
| 8 | Content store | Page draft | the user's drafts removed | scrive | app/Entities/Repos/PageRepo.php:136 | deleteForCurrentUser |
| 9 | Content store | Page revision | the new revision | scrive | app/Entities/Repos/PageRepo.php:144 | storeNewForPage |
| 10 | Content store | Search index | the page's text | chiama | app/Entities/Repos/BaseRepo.php:100 | indexForSearch |
| 11 | Search index | Search term | the scored words | scrive | app/Search/SearchIndex.php:114 | insert |
| 12 | Content store | Reference index | the page's links, and its old address where it changed | chiama | app/Entities/Repos/BaseRepo.php:104 | updateEntityReferences |
| 13 | Reference index | Reference | the links | scrive | app/References/ReferenceStore.php:68 | insert |
| 14 | Content store | Activity log | the change | chiama | app/Entities/Repos/PageRepo.php:147 | PAGE_UPDATE |
| 15 | Activity log | Activity | the change record | scrive | app/Activity/Tools/ActivityLogger.php:39 | activity->save |

### Automatic draft saving

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Page editor, Page routes, Content store, Page draft, Browser storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Page editor | the autosave timer of the editor |

**Effects**

| node | what |
| --- | --- |
| Page draft | the draft kept |
| Browser storage | the content kept in the browser when the save fails |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Page editor | Page routes | name, content and changelog | chiama | resources/js/components/page-editor.js:136 | save-draft |
| 2 | Page routes | Content store | the draft | chiama | app/Entities/Controllers/PageController.php:249 | updatePageDraft |
| 3 | Content store | Page draft | the user's draft | scrive | app/Entities/Repos/PageRepo.php:215 | draft->save |
| 4 | Page editor | Browser storage | the content, when the save fails | scrive | resources/js/components/page-editor.js:155 | localStorage.setItem |

### Revision restore

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Editor, Page revisions screens, Revision routes, Content store, Page, Page revision, Activity log, Activity |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Page revisions screens | Restore |

**Effects**

| node | what |
| --- | --- |
| Page | the older content is back |
| Page revision | a new revision |
| Activity | the restore recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Editor | Page revisions screens | the revision | attiva | resources/views/pages/parts/revisions-index-row.blade.php:51 | button |
| 2 | Page revisions screens | Revision routes | the revision | chiama | resources/views/pages/parts/revisions-index-row.blade.php:48 | /restore |
| 3 | Revision routes | Content store | the page and the revision | chiama | app/Entities/Controllers/PageRevisionController.php:179 | restoreRevision |
| 4 | Content store | Page | the revision's content | scrive | app/Entities/Repos/PageRepo.php:254 | page->save |
| 5 | Content store | Page revision | a revision that tells of the restore | scrive | app/Entities/Repos/PageRepo.php:259 | storeNewForPage |
| 6 | Content store | Activity log | the restore | chiama | app/Entities/Repos/PageRepo.php:265 | PAGE_RESTORE |
| 7 | Activity log | Activity | the restore record | scrive | app/Activity/Tools/ActivityLogger.php:39 | activity->save |

### Book creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Editor, Books screens, Book routes, Content store, Book, Image, Tag, Activity log, Activity |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Books screens | the Save Book button |

**Effects**

| node | what |
| --- | --- |
| Book | a new book |
| Image | its cover |
| Tag | its tags |
| Activity | the creation recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Editor | Books screens | name, description, cover and tags | attiva | resources/views/books/parts/form.blade.php:48 | books_save |
| 2 | Books screens | Book routes | name, description, cover and tags | chiama | resources/views/books/create.blade.php:30 | url('/books') |
| 3 | Book routes | Content store | the new book | chiama | app/Entities/Controllers/BookController.php:107 | bookRepo->create |
| 4 | Content store | Book | the book | scrive | app/Entities/Repos/BookRepo.php:33 | new Book() |
| 5 | Content store | Image | the cover | scrive | app/Entities/Repos/BaseRepo.php:121 | imageRepo->saveNew |
| 6 | Content store | Tag | the tags | scrive | app/Entities/Repos/BaseRepo.php:60 | saveTagsToEntity |
| 7 | Content store | Activity log | the creation | chiama | app/Entities/Repos/BookRepo.php:36 | BOOK_CREATE |
| 8 | Activity log | Activity | the creation record | scrive | app/Activity/Tools/ActivityLogger.php:39 | activity->save |

### Chapter creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Editor, Chapter screens, Chapter routes, Content store, Chapter, Activity log, Activity |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Chapter screens | the Save Chapter button |

**Effects**

| node | what |
| --- | --- |
| Chapter | a new chapter |
| Activity | the creation recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Editor | Chapter screens | name, description and tags | attiva | resources/views/chapters/parts/form.blade.php:32 | chapters_save |
| 2 | Chapter screens | Chapter routes | name, description and tags | chiama | resources/views/chapters/create.blade.php:18 | /create-chapter |
| 3 | Chapter routes | Content store | the new chapter | chiama | app/Entities/Controllers/ChapterController.php:67 | chapterRepo->create |
| 4 | Content store | Chapter | the chapter | scrive | app/Entities/Repos/ChapterRepo.php:42 | chapter->save |
| 5 | Content store | Activity log | the creation | chiama | app/Entities/Repos/ChapterRepo.php:43 | CHAPTER_CREATE |
| 6 | Activity log | Activity | the creation record | scrive | app/Activity/Tools/ActivityLogger.php:39 | activity->save |

### Shelf creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Editor, Shelves screens, Shelf routes, Content store, Shelf, Activity log, Activity |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Shelves screens | the Save Shelf button |

**Effects**

| node | what |
| --- | --- |
| Shelf | a new shelf |
| Activity | the creation recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Editor | Shelves screens | name, description, cover and books | attiva | resources/views/shelves/parts/form.blade.php:89 | shelves_save |
| 2 | Shelves screens | Shelf routes | name, description, cover and books | chiama | resources/views/shelves/create.blade.php:22 | /shelves |
| 3 | Shelf routes | Content store | the new shelf | chiama | app/Entities/Controllers/BookshelfController.php:86 | shelfRepo->create |
| 4 | Content store | Shelf | the shelf with its books | scrive | app/Entities/Repos/BookshelfRepo.php:28 | new Bookshelf() |
| 5 | Content store | Activity log | the creation | chiama | app/Entities/Repos/BookshelfRepo.php:31 | BOOKSHELF_CREATE |
| 6 | Activity log | Activity | the creation record | scrive | app/Activity/Tools/ActivityLogger.php:39 | activity->save |

### Book sorting

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Editor, Sort Book screen, Book sort routes, Page, Chapter, Book, Activity log, Activity |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sort Book screen | the Save New Order button |

**Effects**

| node | what |
| --- | --- |
| Page | a new order |
| Chapter | a new order |
| Book | a sort rule |
| Activity | the sorting recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Editor | Sort Book screen | the new order or a sort rule | attiva | resources/views/books/sort.blade.php:67 | books_sort_save |
| 2 | Sort Book screen | Book sort routes | another book to sort with | chiama | resources/js/components/book-sort.js:225 | $http.get |
| 3 | Sort Book screen | Book sort routes | the new order or a sort rule | chiama | resources/views/books/sort.blade.php:61 | /sort |
| 4 | Book sort routes | Page | place and order | scrive | app/Sorting/BookSorter.php:172 | model->save |
| 5 | Book sort routes | Chapter | place and order | scrive | app/Sorting/BookSorter.php:172 | model->save |
| 6 | Book sort routes | Book | the sort rule | scrive | app/Sorting/BookSortController.php:80 | book->save |
| 7 | Book sort routes | Activity log | the sorting | chiama | app/Sorting/BookSortController.php:66 | BOOK_SORT |
| 8 | Activity log | Activity | the sorting record | scrive | app/Activity/Tools/ActivityLogger.php:39 | activity->save |

### Page move

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Editor, Page move, copy and delete screens, Search routes, Page routes, Content store, Page, Permission engine, Joint permission, Activity log, Activity |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Page move, copy and delete screens | the Move Page button |

**Effects**

| node | what |
| --- | --- |
| Page | the page in its new place |
| Joint permission | its visibility computed |
| Activity | the move recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Editor | Page move, copy and delete screens | the new place | attiva | resources/views/pages/move.blade.php:30 | pages_move |
| 2 | Page move, copy and delete screens | Search routes | the search of the new place | chiama | resources/js/components/entity-selector.ts:158 | $http.get |
| 3 | Page move, copy and delete screens | Page routes | the new place | chiama | resources/views/pages/move.blade.php:22 | /move |
| 4 | Page routes | Content store | the page and its new place | chiama | app/Entities/Controllers/PageController.php:423 | pageRepo->move |
| 5 | Search routes | Page move, copy and delete screens | the places found | trasferisce | app/Search/SearchController.php:88 | entity-selector-list |
| 6 | Content store | Page | the new book or chapter | scrive | app/Entities/Repos/PageRepo.php:281 | function move |
| 7 | Content store | Permission engine | the page to compute again | chiama | app/Entities/Repos/PageRepo.php:296 | rebuildPermissions |
| 8 | Permission engine | Joint permission | its visibility for each role | scrive | app/Permissions/JointPermissionBuilder.php:233 | joint_permissions |
| 9 | Content store | Activity log | the move | chiama | app/Entities/Repos/PageRepo.php:298 | PAGE_MOVE |
| 10 | Activity log | Activity | the move record | scrive | app/Activity/Tools/ActivityLogger.php:39 | activity->save |

### Page copy

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Editor, Page move, copy and delete screens, Page routes, Content store, Page |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Page move, copy and delete screens | the Copy Page button |

**Effects**

| node | what |
| --- | --- |
| Page | a new page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Editor | Page move, copy and delete screens | the copy's name and place | attiva | resources/views/pages/copy.blade.php:44 | pages_copy |
| 2 | Page move, copy and delete screens | Page routes | the copy's name and place | chiama | resources/views/pages/copy.blade.php:23 | /copy |
| 3 | Page routes | Content store | the page to copy | chiama | app/Entities/Controllers/PageController.php:474 | clonePage |
| 4 | Content store | Page | the copied page | scrive | app/Entities/Tools/Cloner.php:53 | publishDraft |

### Conversion of a chapter into a book

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Editor, Chapter screens, Chapter routes, Content store, Book, Page, Chapter, Activity log, Activity |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Chapter screens | Convert Chapter |

**Effects**

| node | what |
| --- | --- |
| Book | a new book |
| Page | its pages |
| Chapter | no chapter left |
| Activity | the conversion recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Editor | Chapter screens | the conversion | attiva | resources/views/chapters/parts/convert-to-book.blade.php:21 | common.confirm |
| 2 | Chapter screens | Chapter routes | the chapter | chiama | resources/views/chapters/parts/convert-to-book.blade.php:19 | /convert-to-book |
| 3 | Chapter routes | Content store | the chapter | chiama | app/Entities/Controllers/ChapterController.php:275 | transformChapterToBook |
| 4 | Content store | Book | the new book | scrive | app/Entities/Tools/HierarchyTransformer.php:32 | bookRepo->create |
| 5 | Content store | Page | the new place of each page | scrive | app/Entities/Tools/HierarchyTransformer.php:38 | page->save |
| 6 | Content store | Chapter | the chapter removed | scrive | app/Entities/Tools/HierarchyTransformer.php:42 | destroyEntity |
| 7 | Content store | Activity log | the conversion | chiama | app/Entities/Tools/HierarchyTransformer.php:44 | BOOK_CREATE_FROM_CHAPTER |
| 8 | Activity log | Activity | the conversion record | scrive | app/Activity/Tools/ActivityLogger.php:39 | activity->save |

### Conversion of a book into a shelf

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Editor, Books screens, Book routes, Content store, Shelf, Book, Activity log, Activity |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Books screens | Convert Book |

**Effects**

| node | what |
| --- | --- |
| Shelf | a new shelf |
| Book | its books |
| Activity | the conversion recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Editor | Books screens | the conversion | attiva | resources/views/books/parts/convert-to-shelf.blade.php:20 | common.confirm |
| 2 | Books screens | Book routes | the book | chiama | resources/views/books/parts/convert-to-shelf.blade.php:18 | /convert-to-shelf |
| 3 | Book routes | Content store | the book | chiama | app/Entities/Controllers/BookController.php:261 | HierarchyTransformer $transformer |
| 4 | Content store | Shelf | the new shelf with its books | scrive | app/Entities/Tools/HierarchyTransformer.php:57 | shelfRepo->create |
| 5 | Content store | Book | the book kept for the loose pages, and one book for each chapter | scrive | app/Entities/Tools/HierarchyTransformer.php:74 | book->save |
| 6 | Content store | Activity log | the conversion | chiama | app/Entities/Tools/HierarchyTransformer.php:81 | BOOKSHELF_CREATE_FROM_BOOK |
| 7 | Activity log | Activity | the conversion record | scrive | app/Activity/Tools/ActivityLogger.php:39 | activity->save |

### Page deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Editor, Page move, copy and delete screens, Page routes, Content store, Recycle bin, Deletion, Page, Activity log, Activity |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Page move, copy and delete screens | the Confirm button |

**Effects**

| node | what |
| --- | --- |
| Deletion | the page in the recycle bin |
| Page | the page hidden |
| Activity | the deletion recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Editor | Page move, copy and delete screens | the confirmation | attiva | resources/views/pages/delete.blade.php:40 | common.confirm |
| 2 | Page move, copy and delete screens | Page routes | the page | chiama | resources/views/pages/delete.blade.php:35 | page->getUrl() |
| 3 | Page routes | Content store | the page | chiama | app/Entities/Controllers/PageController.php:331 | pageRepo->destroy |
| 4 | Content store | Recycle bin | the page | chiama | app/Entities/Repos/PageRepo.php:227 | softDestroyPage |
| 5 | Recycle bin | Deletion | the entry of the recycle bin | scrive | app/Entities/Tools/TrashCan.php:95 | createForEntity |
| 6 | Recycle bin | Page | the page marked as deleted | scrive | app/Entities/Tools/TrashCan.php:98 | page->delete |
| 7 | Content store | Activity log | the deletion | chiama | app/Entities/Repos/PageRepo.php:228 | PAGE_DELETE |
| 8 | Activity log | Activity | the deletion record | scrive | app/Activity/Tools/ActivityLogger.php:39 | activity->save |

### Content search

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Page header, Search routes, Search index, Search term, Search screen |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Page header | the search field |

**Effects**

| node | what |
| --- | --- |
| Search screen | the results shown |
| Page header | the suggestions shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Page header | the search terms | attiva | resources/views/layouts/parts/header-search.blade.php:1 | role="search" |
| 2 | Page header | Search routes | the typed terms, for suggestions | chiama | resources/js/components/global-search.js:54 | /search/suggest |
| 3 | Page header | Search routes | the search terms | chiama | resources/views/layouts/parts/header-search.blade.php:1 | url('/search') |
| 4 | Search routes | Search index | the parsed search | chiama | app/Search/SearchController.php:30 | searchEntities |
| 5 | Search term | Search index | the scored words of the visible content | legge | app/Search/SearchRunner.php:177 | search_terms |
| 6 | Search routes | Search screen | the results | trasferisce | app/Search/SearchController.php:38 | search.all |
| 7 | Search routes | Page header | the suggestions | trasferisce | app/Search/SearchController.php:129 | entity-suggestion-list |

### Image upload

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Editor, Image manager, WYSIWYG editor, Image routes, Upload storage, Public uploads folder, Secure uploads folder, AWS S3, Image |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Image manager | Upload Image |
| controllo dell'interfaccia | WYSIWYG editor | a pasted or dropped image |

**Effects**

| node | what |
| --- | --- |
| Public uploads folder | the file |
| Secure uploads folder | the file |
| AWS S3 | the file |
| Image | the image's record |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Editor | Image manager | the image file | attiva | resources/views/pages/parts/image-manager.blade.php:7 | dropzone |
| 2 | Image manager | Image routes | the image file | chiama | resources/views/pages/parts/image-manager.blade.php:7 | /images/gallery |
| 3 | Editor | WYSIWYG editor | a pasted or dropped image | attiva | resources/js/wysiwyg/services/drop-paste-handling.ts:98 | loadingImage |
| 4 | WYSIWYG editor | Image routes | the image file | chiama | resources/js/wysiwyg/utils/images.ts:68 | /images/gallery |
| 5 | Image routes | Upload storage | the image file | chiama | app/Uploads/Controllers/GalleryImageController.php:81 | imageRepo->saveNew |
| 6 | Upload storage | Public uploads folder | the image and its thumbnails, with local storage | scrive | app/Uploads/ImageService.php:90 | disk->put |
| 7 | Upload storage | Secure uploads folder | the image and its thumbnails, with secure local storage | scrive | app/Uploads/ImageStorage.php:86 | local_secure_images |
| 8 | Upload storage | AWS S3 | the image and its thumbnails, with S3 storage | scrive | app/Config/filesystems.php:54 | 's3' |
| 9 | Upload storage | Image | the image's record | scrive | app/Uploads/ImageService.php:112 | image->save |

### Drawing creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Editor, WYSIWYG editor, Markdown editor, TinyMCE editor, Drawing frame, diagrams.net, Browser storage, Image routes, Upload storage, Image |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | WYSIWYG editor | insert or edit a drawing |
| controllo dell'interfaccia | Markdown editor | insert or edit a drawing |
| controllo dell'interfaccia | TinyMCE editor | insert or edit a drawing |

**Effects**

| node | what |
| --- | --- |
| Image | the drawing saved |
| Browser storage | a copy kept until it is saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Editor | WYSIWYG editor | a new or existing drawing | attiva | resources/js/wysiwyg/utils/diagrams.ts:66 | DrawIO.show |
| 2 | Editor | Markdown editor | a new or existing drawing | attiva | resources/js/markdown/actions.ts:97 | DrawIO.show |
| 3 | Editor | TinyMCE editor | a new or existing drawing | attiva | resources/js/wysiwyg-tinymce/plugin-drawio.js:97 | DrawIO.show |
| 4 | WYSIWYG editor | Drawing frame | the drawing to open | chiama | resources/js/wysiwyg/utils/diagrams.ts:66 | DrawIO.show |
| 5 | Markdown editor | Drawing frame | the drawing to open | chiama | resources/js/markdown/actions.ts:97 | DrawIO.show |
| 6 | TinyMCE editor | Drawing frame | the drawing to open | chiama | resources/js/wysiwyg-tinymce/plugin-drawio.js:97 | DrawIO.show |
| 7 | Drawing frame | Image routes | the request of the existing drawing | chiama | resources/js/services/drawio.ts:148 | /images/drawio/base64/ |
| 8 | Drawing frame | diagrams.net | the drawing, by messages to the frame | trasferisce | resources/js/services/drawio.ts:26 | postMessage |
| 9 | diagrams.net | Drawing frame | the drawing as an image | trasferisce | resources/js/services/drawio.ts:79 | 'export' |
| 10 | Drawing frame | Browser storage | a copy until it is saved | scrive | resources/js/services/drawio.ts:30 | store.set |
| 11 | Drawing frame | Image routes | the drawing as an image | chiama | resources/js/services/drawio.ts:135 | /images/drawio |
| 12 | Image routes | Upload storage | the drawing | chiama | app/Uploads/Controllers/DrawioImageController.php:71 | saveDrawing |
| 13 | Upload storage | Image | the drawing's record | scrive | app/Uploads/ImageService.php:112 | image->save |

### Attachment upload

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Editor, Editor toolbox, Attachment routes, Upload storage, Secure uploads folder, AWS S3, Attachment |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Editor toolbox | the upload area and the link form |

**Effects**

| node | what |
| --- | --- |
| Secure uploads folder | the file |
| AWS S3 | the file |
| Attachment | the attachment's record |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Editor | Editor toolbox | the file or link | attiva | resources/views/attachments/manager.blade.php:10 | dropzone |
| 2 | Editor toolbox | Attachment routes | the file | chiama | resources/views/attachments/manager.blade.php:10 | /attachments/upload |
| 3 | Editor toolbox | Attachment routes | the link | chiama | resources/views/attachments/manager-link-form.blade.php:5 | /attachments/link |
| 4 | Attachment routes | Upload storage | the file | chiama | app/Uploads/AttachmentService.php:170 | uploadFile |
| 5 | Upload storage | Secure uploads folder | the file, with local storage | scrive | app/Uploads/FileStorage.php:63 | writeStream |
| 6 | Upload storage | AWS S3 | the file, with S3 storage | scrive | app/Uploads/FileStorage.php:78 | 's3' |
| 7 | Attachment routes | Attachment | the attachment's record | scrive | app/Uploads/AttachmentService.php:46 | forceCreate |

### Attachment download

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Page screen, Attachment routes, Attachment, Upload storage, Secure uploads folder, AWS S3 |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Page screen | an attachment in the list |

**Effects**

| node | what |
| --- | --- |
| Page screen | the file downloaded or shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Page screen | the chosen attachment | attiva | resources/views/pages/parts/show-sidebar-section-attachments.blade.php:5 | attachments.list |
| 2 | Page screen | Attachment routes | the attachment | chiama | resources/views/attachments/list.blade.php:5 | attachment->getUrl() |
| 3 | Attachment | Attachment routes | its record | legge | app/Uploads/Controllers/AttachmentController.php:214 | function get |
| 4 | Attachment routes | Upload storage | the file's path | chiama | app/Uploads/Controllers/AttachmentController.php:231 | streamAttachmentFromStorage |
| 5 | Secure uploads folder | Upload storage | the file, with local storage | legge | app/Uploads/FileStorage.php:26 | readStream |
| 6 | AWS S3 | Upload storage | the file, with S3 storage | legge | app/Uploads/FileStorage.php:26 | readStream |
| 7 | Attachment routes | Page screen | the file | trasferisce | app/Uploads/Controllers/AttachmentController.php:238 | streamedDirectly |

### Page comment

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Page screen, Comment routes, Comment, Activity log, Activity |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Page screen | the Save Comment button |

**Effects**

| node | what |
| --- | --- |
| Comment | a new comment |
| Activity | the comment recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Page screen | the comment | attiva | resources/views/comments/create.blade.php:36 | comment_save |
| 2 | Page screen | Comment routes | the comment, its parent and its place in the page | chiama | resources/js/components/page-comments.ts:124 | /comment/ |
| 3 | Comment routes | Comment | the filtered comment | scrive | app/Activity/CommentRepo.php:73 | comments()->save |
| 4 | Comment routes | Activity log | the comment | chiama | app/Activity/CommentRepo.php:74 | COMMENT_CREATE |
| 5 | Activity log | Activity | the comment record | scrive | app/Activity/Tools/ActivityLogger.php:39 | activity->save |

### Favourite change

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Page screen, Favourite routes, Favourite |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Page screen | Favourite |

**Effects**

| node | what |
| --- | --- |
| Favourite | the mark added or removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Page screen | the mark | attiva | resources/views/entities/favourite-action.blade.php:8 | data-shortcut="favourite" |
| 2 | Page screen | Favourite routes | the item | chiama | resources/views/entities/favourite-action.blade.php:4 | /favourites/ |
| 3 | Favourite routes | Favourite | the mark added or removed | scrive | app/Activity/Controllers/FavouriteController.php:44 | firstOrCreate |

### Watch change

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Reader, Page screen, Watch routes, Watch |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Page screen | Watch |

**Effects**

| node | what |
| --- | --- |
| Watch | the level saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Page screen | the watch level | attiva | resources/views/entities/watch-controls.blade.php:21 | name="level" |
| 2 | Page screen | Watch routes | the item and the level | chiama | resources/views/entities/watch-controls.blade.php:12 | /watching/update |
| 3 | Watch routes | Watch | the level | scrive | app/Activity/Tools/UserEntityWatchOptions.php:110 | updateOrCreate |

### PDF export

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Page screen, Export routes, Export and import tools, Page rendering, PDF fonts folder, Temporary files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Page screen | Export, PDF File |

**Effects**

| node | what |
| --- | --- |
| Page screen | the PDF downloaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Page screen | the format | attiva | resources/views/entities/export-menu.blade.php:5 | dropdown@toggle |
| 2 | Page screen | Export routes | the item | chiama | resources/views/entities/export-menu.blade.php:17 | /export/ |
| 3 | Export routes | Export and import tools | the item | chiama | app/Exports/Controllers/PageExportController.php:35 | pageToPdf |
| 4 | Export and import tools | Page rendering | the page's HTML | chiama | app/Exports/ExportFormatter.php:36 | PageContent |
| 5 | PDF fonts folder | Export and import tools | fonts and their metrics, with dompdf | legge | app/Exports/PdfGenerator.php:87 | fonts/dompdf |
| 6 | Export and import tools | Temporary files | the HTML and the PDF, with an external command | scrive | app/Exports/PdfGenerator.php:142 | file_put_contents |
| 7 | Export routes | Page screen | the PDF file | trasferisce | app/Exports/Controllers/PageExportController.php:31 | function pdf |

### HTML, Markdown and text export

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Reader, Page screen, Export routes, Export and import tools, Upload storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Page screen | Export, the HTML, Markdown and text files |

**Effects**

| node | what |
| --- | --- |
| Page screen | the file downloaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Page screen | the format | attiva | resources/views/entities/export-menu.blade.php:5 | dropdown@toggle |
| 2 | Page screen | Export routes | the item | chiama | resources/views/entities/export-menu.blade.php:17 | /export/ |
| 3 | Export routes | Export and import tools | the item | chiama | app/Exports/Controllers/PageExportController.php:50 | pageToContainedHtml |
| 4 | Upload storage | Export and import tools | the images to put in the HTML | legge | app/Exports/ExportFormatter.php:216 | imageUrlToBase64 |
| 5 | Export routes | Page screen | the file | trasferisce | app/Exports/Controllers/PageExportController.php:46 | function html |

### ZIP export

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Reader, Page screen, Export routes, Export and import tools, Temporary files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Page screen | Export, Portable ZIP |

**Effects**

| node | what |
| --- | --- |
| Page screen | the ZIP downloaded |
| Temporary files | the ZIP built |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Page screen | the format | attiva | resources/views/entities/export-menu.blade.php:5 | dropdown@toggle |
| 2 | Page screen | Export routes | the item | chiama | resources/views/entities/export-menu.blade.php:20 | /export/zip |
| 3 | Export routes | Export and import tools | the item | chiama | app/Exports/Controllers/PageExportController.php:88 | buildForPage |
| 4 | Export and import tools | Temporary files | the ZIP with data, images and attachments | scrive | app/Exports/ZipExports/ZipExportBuilder.php:77 | tempnam |
| 5 | Export routes | Page screen | the ZIP file | trasferisce | app/Exports/Controllers/PageExportController.php:85 | function zip |

### ZIP import

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Editor, Import screens, Import routes, Export and import tools, Secure uploads folder, Pending import, Content store, Book, Attachment, Image, Activity log, Activity |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Import screens | the Validate Import and Run Import buttons |

**Effects**

| node | what |
| --- | --- |
| Book | the imported content |
| Attachment | the imported attachments |
| Image | the imported images |
| Secure uploads folder | the ZIP kept until the run |
| Pending import | the import listed until the run |
| Activity | the import recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Editor | Import screens | the ZIP file, then the run | attiva | resources/views/exports/import.blade.php:37 | import_validate |
| 2 | Import screens | Import routes | the ZIP file | chiama | resources/views/exports/import.blade.php:9 | /import |
| 3 | Import routes | Export and import tools | the ZIP file | chiama | app/Exports/Controllers/ImportController.php:50 | storeFromUpload |
| 4 | Export and import tools | Secure uploads folder | the ZIP file, with local storage | scrive | app/Exports/ImportRepo.php:101 | uploadFile |
| 5 | Export and import tools | Pending import | what the ZIP holds | scrive | app/Exports/ImportRepo.php:109 | import->save |
| 6 | Import screens | Import routes | the run and the parent | chiama | resources/views/exports/import-show.blade.php:40 | import-run-form |
| 7 | Import routes | Export and import tools | the import to run | chiama | app/Exports/Controllers/ImportController.php:91 | runImport |
| 8 | Export and import tools | Content store | the book, chapter or page | chiama | app/Exports/ZipExports/ZipImportRunner.php:129 | bookRepo->create |
| 9 | Content store | Book | the imported content | scrive | app/Entities/Repos/BookRepo.php:33 | new Book() |
| 10 | Export and import tools | Attachment | the imported attachments | scrive | app/Exports/ZipExports/ZipImportRunner.php:212 | saveNewUpload |
| 11 | Export and import tools | Image | the imported images | scrive | app/Exports/ZipExports/ZipImportRunner.php:231 | saveNewFromUpload |
| 12 | Export and import tools | Activity log | the import | chiama | app/Exports/ImportRepo.php:140 | IMPORT_RUN |
| 13 | Activity log | Activity | the import record | scrive | app/Activity/Tools/ActivityLogger.php:39 | activity->save |

### Template insertion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Editor, Editor toolbox, Template routes, Page, Page editor |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Editor toolbox | a template in the list |

**Effects**

| node | what |
| --- | --- |
| Page editor | the content inserted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Editor | Editor toolbox | the template | attiva | resources/js/components/template-manager.js:67 | insertTemplate |
| 2 | Editor toolbox | Template routes | the template | chiama | resources/js/components/template-manager.js:68 | /templates/ |
| 3 | Page | Template routes | the template page's content | legge | app/Entities/Controllers/PageTemplateController.php:54 | function get |
| 4 | Editor toolbox | Page editor | the template's content | trasferisce | resources/js/components/template-manager.js:70 | $events.emit |

### Layout change

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Edit Layout screen, Layout routes, Setting |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Edit Layout screen | the Save Layout button |

**Effects**

| node | what |
| --- | --- |
| Setting | the arrangement saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Edit Layout screen | the arrangement of the blocks | attiva | resources/views/settings/layouts/edit.blade.php:56 | layout_edit_save |
| 2 | Edit Layout screen | Layout routes | the arrangement | chiama | resources/views/settings/layouts/edit.blade.php:35 | layouts/ |
| 3 | Layout routes | Setting | the user's arrangement | scrive | app/View/ViewBlockManager.php:165 | storeByIdPositionMap |

### Profile update

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Reader, Profile Details screen, My account routes, User, Upload storage, Image |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Profile Details screen | the Save button |

**Effects**

| node | what |
| --- | --- |
| User | the account changed |
| Image | the avatar saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Profile Details screen | name, e-mail, language and avatar | attiva | resources/views/users/account/profile.blade.php:72 | common.save |
| 2 | Profile Details screen | My account routes | name, e-mail, language and avatar | chiama | resources/views/users/account/profile.blade.php:6 | /my-account/profile |
| 3 | My account routes | User | the changed account | scrive | app/Users/Controllers/UserAccountController.php:67 | userRepo->update |
| 4 | My account routes | Upload storage | the avatar | chiama | app/Users/Controllers/UserAccountController.php:73 | imageRepo->saveNew |
| 5 | Upload storage | Image | the avatar's record | scrive | app/Uploads/ImageService.php:112 | image->save |

### Password change

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Reader, Access & Security screen, My account routes, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Access & Security screen | the Update button |

**Effects**

| node | what |
| --- | --- |
| User | a new password |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Access & Security screen | the new password | attiva | resources/views/users/account/auth.blade.php:34 | common.update |
| 2 | Access & Security screen | My account routes | the new password | chiama | resources/views/users/account/auth.blade.php:7 | /my-account/auth/password |
| 3 | My account routes | User | the new password hash | scrive | app/Users/Controllers/UserAccountController.php:228 | userRepo->update |

### Account deletion

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Reader, Profile Details screen, My account routes, User, Activity log, Activity |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Profile Details screen | Delete My Account, Confirm |

**Effects**

| node | what |
| --- | --- |
| User | no account |
| Activity | the deletion recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Profile Details screen | the confirmation and the new owner of the content | attiva | resources/views/users/account/delete.blade.php:36 | common.confirm |
| 2 | Profile Details screen | My account routes | the confirmation and the new owner of the content | chiama | resources/views/users/account/delete.blade.php:6 | /my-account |
| 3 | My account routes | User | the account removed with its tokens, favourites, watches and connections | scrive | app/Users/UserRepo.php:193 | user->delete |
| 4 | My account routes | Activity log | the deletion | chiama | app/Users/UserRepo.php:208 | USER_DELETE |
| 5 | Activity log | Activity | the deletion record | scrive | app/Activity/Tools/ActivityLogger.php:39 | activity->save |

### Preference change

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Reader, Preferences screens, Page header, My account routes, Preference routes, Setting |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Preferences screens | the save buttons |
| controllo dell'interfaccia | Page header | Dark Mode |

**Effects**

| node | what |
| --- | --- |
| Setting | the preference saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Preferences screens | shortcut, notification and interface choices | attiva | resources/views/users/account/shortcuts.blade.php:66 | shortcuts_save |
| 2 | Preferences screens | My account routes | shortcut, notification and interface choices | chiama | resources/views/users/account/shortcuts.blade.php:5 | /my-account/shortcuts |
| 3 | My account routes | Setting | the user's preference | scrive | app/Users/Controllers/UserAccountController.php:114 | putForCurrentUser |
| 4 | Reader | Page header | dark or light mode | attiva | resources/views/common/dark-mode-toggle.blade.php:8 | common.dark_mode |
| 5 | Page header | Preference routes | dark or light mode | chiama | resources/views/common/dark-mode-toggle.blade.php:1 | /preferences/toggle-dark-mode |
| 6 | Preference routes | Setting | the user's view and order choices | scrive | app/Users/Controllers/UserPreferencesController.php:32 | putForCurrentUser |

### API token creation

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Reader, API Token screens, API token routes, API token, Activity log, Activity |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | API Token screens | the Save button |

**Effects**

| node | what |
| --- | --- |
| API token | a token to call the API with |
| Activity | the creation recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | API Token screens | name and expiry | attiva | resources/views/users/api-tokens/create.blade.php:25 | common.save |
| 2 | API Token screens | API token routes | name and expiry | chiama | resources/views/users/api-tokens/create.blade.php:10 | /api-tokens/ |
| 3 | API token routes | API token | the id and the hashed secret | scrive | app/Api/UserApiTokenController.php:62 | token->save |
| 4 | API token routes | Activity log | the creation | chiama | app/Api/UserApiTokenController.php:65 | API_TOKEN_CREATE |
| 5 | Activity log | Activity | the creation record | scrive | app/Activity/Tools/ActivityLogger.php:39 | activity->save |

### Page creation through the API

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | API client, API access check, API token, Content endpoints, Content store, Page, Activity log, Activity |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | API access check | POST /api/pages |

**Effects**

| node | what |
| --- | --- |
| Page | a published page |
| Activity | the creation recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | API access check | the token and the page | chiama | app/Api/ApiTokenGuard.php:81 | Authorization |
| 2 | API token | API access check | the token's id and hashed secret | legge | app/Api/ApiTokenGuard.php:85 | ApiToken::query |
| 3 | API access check | Content endpoints | the request of the token's user | attiva | app/Http/Middleware/ApiAuthenticate.php:22 | $next($request) |
| 4 | Content endpoints | Content store | the page | chiama | app/Entities/Controllers/PageApiController.php:90 | publishDraft |
| 5 | Content store | Page | the published page | scrive | app/Entities/Repos/PageRepo.php:93 | baseRepo->update |
| 6 | Content store | Activity log | the creation | chiama | app/Entities/Repos/PageRepo.php:100 | PAGE_CREATE |
| 7 | Activity log | Activity | the creation record | scrive | app/Activity/Tools/ActivityLogger.php:39 | activity->save |

### File upload through the API

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | API client, API access check, Upload endpoints, Upload storage, Attachment |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | API access check | POST /api/attachments |

**Effects**

| node | what |
| --- | --- |
| Upload storage | the file kept |
| Attachment | a new attachment |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | API access check | the token and the file | chiama | app/Api/ApiTokenGuard.php:81 | Authorization |
| 2 | API access check | Upload endpoints | the request of the token's user | attiva | app/Http/Middleware/ApiAuthenticate.php:22 | $next($request) |
| 3 | Upload endpoints | Upload storage | the file | chiama | app/Uploads/AttachmentService.php:170 | uploadFile |
| 4 | Upload endpoints | Attachment | the attachment's record | scrive | app/Uploads/Controllers/AttachmentApiController.php:59 | saveNewUpload |

### Search through the API

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | API client, API access check, Interaction endpoints, Search index, Search term |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | API access check | GET /api/search |

**Effects**

| node | what |
| --- | --- |
| API client | the results |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | API access check | the token and the search terms | chiama | app/Api/ApiTokenGuard.php:81 | Authorization |
| 2 | API access check | Interaction endpoints | the request of the token's user | attiva | app/Http/Middleware/ApiAuthenticate.php:22 | $next($request) |
| 3 | Interaction endpoints | Search index | the parsed search | chiama | app/Search/SearchApiController.php:55 | searchEntities |
| 4 | Search term | Search index | the scored words of the visible content | legge | app/Search/SearchRunner.php:177 | search_terms |
| 5 | Interaction endpoints | API client | the results | trasferisce | app/Search/SearchApiController.php:50 | JsonResponse |

### Import through the API

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | API client, API access check, Export and import endpoints, Export and import tools, Content store, Book |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | API access check | POST /api/imports/{id} |

**Effects**

| node | what |
| --- | --- |
| Book | the imported content |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | API access check | the token and the ZIP file, then the run | chiama | app/Api/ApiTokenGuard.php:81 | Authorization |
| 2 | API access check | Export and import endpoints | the request of the token's user | attiva | app/Http/Middleware/ApiAuthenticate.php:22 | $next($request) |
| 3 | Export and import endpoints | Export and import tools | the import to run | chiama | app/Exports/Controllers/ImportApiController.php:85 | function run |
| 4 | Export and import tools | Content store | the book, chapter or page | chiama | app/Exports/ZipExports/ZipImportRunner.php:129 | bookRepo->create |
| 5 | Content store | Book | the imported content | scrive | app/Entities/Repos/BookRepo.php:33 | new Book() |

### User administration through the API

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | API client, API access check, Administration endpoints, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | API access check | POST /api/users |

**Effects**

| node | what |
| --- | --- |
| User | the account created or changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | API access check | the token and the user's details | chiama | app/Api/ApiTokenGuard.php:81 | Authorization |
| 2 | API access check | Administration endpoints | the request of the token's user | attiva | app/Http/Middleware/ApiAuthenticate.php:22 | $next($request) |
| 3 | Administration endpoints | User | the account created or changed | scrive | app/Users/Controllers/UserApiController.php:98 | userRepo->create |

### Webhook call

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Activity log, Webhook, Job queue, Webhook calls, Webhook receiver |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Activity log | a recorded activity |

**Effects**

| node | what |
| --- | --- |
| Webhook receiver | the event received |
| Webhook | the result of the call |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Webhook | Activity log | the active webhooks of the event | legge | app/Activity/Tools/ActivityLogger.php:87 | Webhook::query |
| 2 | Activity log | Job queue | the webhook and the event | scrive | app/Activity/Tools/ActivityLogger.php:96 | DispatchWebhookJob |
| 3 | Job queue | Webhook calls | the webhook and the event | attiva | app/Config/queue.php:15 | QUEUE_CONNECTION |
| 4 | Webhook calls | Webhook receiver | the event as JSON | chiama | app/Activity/DispatchWebhookJob.php:64 | sendRequest |
| 5 | Webhook calls | Webhook | the time and the error of the last call | scrive | app/Activity/DispatchWebhookJob.php:82 | webhook->save |

### Avatar download

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Registration routes, User routes, User avatars, Gravatar, Upload storage, Image, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Registration routes | a new account |
| cambio di un dato | User routes | a new account |

**Effects**

| node | what |
| --- | --- |
| User | an avatar |
| Image | the avatar's record |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Registration routes | User avatars | the new user | chiama | app/Users/UserRepo.php:98 | downloadAndAssignUserAvatar |
| 2 | User routes | User avatars | the new user | chiama | app/Users/UserRepo.php:280 | fetchAndAssignToUser |
| 3 | User avatars | Gravatar | the hash of the e-mail | chiama | app/Uploads/UserAvatars.php:147 | sendRequest |
| 4 | Gravatar | User avatars | the image | trasferisce | app/Uploads/UserAvatars.php:161 | getBody |
| 5 | User avatars | Upload storage | the image | chiama | app/Uploads/UserAvatars.php:127 | imageService->saveNew |
| 6 | Upload storage | Image | the avatar's record | scrive | app/Uploads/ImageService.php:112 | image->save |
| 7 | User avatars | User | the avatar of the account | scrive | app/Uploads/UserAvatars.php:36 | user->save |

### Activity notification by e-mail

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Activity log, Notification e-mails, Watch, User, Job queue, SMTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Activity log | a page created or changed, a comment written |

**Effects**

| node | what |
| --- | --- |
| SMTP server | the e-mails sent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Activity log | Notification e-mails | the new page, changed page or comment | chiama | app/Activity/Tools/ActivityLogger.php:43 | notifications->handle |
| 2 | Watch | Notification e-mails | who watches the item | legge | app/Activity/Tools/EntityWatchers.php:73 | Watch::query |
| 3 | User | Notification e-mails | the users to notify, where they may see the item | legge | app/Activity/Notifications/Handlers/BaseNotificationHandler.php:21 | User::query |
| 4 | Notification e-mails | Job queue | one message for each user | scrive | app/Activity/Notifications/Handlers/BaseNotificationHandler.php:43 | user->notify |
| 5 | Job queue | SMTP server | the message | trasferisce | app/Config/mail.php:34 | 'smtp' |

### Mention notification

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Comment routes, Activity log, Notification e-mails, Mention, SMTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Comment routes | POST /comment/{pageId} |

**Effects**

| node | what |
| --- | --- |
| SMTP server | the e-mails sent |
| Mention | the mention recorded, so that it is not sent twice |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Comment routes | Activity log | the comment with its mentions | chiama | app/Activity/CommentRepo.php:74 | COMMENT_CREATE |
| 2 | Activity log | Notification e-mails | the comment | chiama | app/Activity/Notifications/NotificationManager.php:52 | CommentMentionNotificationHandler |
| 3 | Notification e-mails | Mention | who was mentioned | scrive | app/Activity/Notifications/Handlers/CommentMentionNotificationHandler.php:74 | MentionHistory::query()->insert |
| 4 | Notification e-mails | SMTP server | the message to each mentioned user | trasferisce | app/Config/mail.php:34 | 'smtp' |

### Test e-mail

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Administrator, Maintenance screen, Maintenance routes, Notification e-mails, SMTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Maintenance screen | Send test email |

**Effects**

| node | what |
| --- | --- |
| SMTP server | the e-mail sent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Maintenance screen | the request | attiva | resources/views/settings/maintenance.blade.php:66 | maint_send_test_email_run |
| 2 | Maintenance screen | Maintenance routes | the request | chiama | resources/views/settings/maintenance.blade.php:64 | send-test-email |
| 3 | Maintenance routes | Notification e-mails | the test message | chiama | app/Settings/MaintenanceController.php:70 | TestEmailNotification |
| 4 | Notification e-mails | SMTP server | the test message | trasferisce | app/Config/mail.php:34 | 'smtp' |

### E-mail in development

| field | value |
| --- | --- |
| area | comunicazioni |
| types | tecnico |
| nodes | Notification e-mails, Development containers, Mailhog |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Development containers | the app container starts |

**Effects**

| node | what |
| --- | --- |
| Mailhog | the messages caught |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Development containers | Notification e-mails | the address of the mail catcher | attiva | docker-compose.yml:32 | MAIL_HOST: mailhog |
| 2 | Notification e-mails | Mailhog | every message | trasferisce | docker-compose.yml:33 | MAIL_PORT: 1025 |

### Settings change

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Settings screen, Settings routes, Setting, Upload storage, Image, Activity log, Activity |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings screen | the Save Settings button |

**Effects**

| node | what |
| --- | --- |
| Setting | the settings saved |
| Image | the logo and icon |
| Activity | the change recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Settings screen | the settings of a category | attiva | resources/views/settings/categories/features.blade.php:63 | settings_save |
| 2 | Settings screen | Settings routes | the settings of a category | chiama | resources/views/settings/categories/features.blade.php:5 | /settings/features |
| 3 | Settings routes | Setting | each setting | scrive | app/Settings/SettingService.php:197 | setting->save |
| 4 | Settings routes | Upload storage | the logo and the icon | chiama | app/Settings/AppSettingsStore.php:34 | imageRepo->saveNew |
| 5 | Upload storage | Image | the image's record | scrive | app/Uploads/ImageService.php:112 | image->save |
| 6 | Settings routes | Activity log | the change | chiama | app/Settings/SettingController.php:52 | SETTINGS_UPDATE |
| 7 | Activity log | Activity | the change record | scrive | app/Activity/Tools/ActivityLogger.php:39 | activity->save |

### User update

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Users screens, User routes, User, Role, Multi-factor value, Activity log, Activity |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Users screens | the Save button and the multi-factor reset |

**Effects**

| node | what |
| --- | --- |
| User | the account changed |
| Role | the roles changed |
| Multi-factor value | no method left after a reset |
| Activity | the change recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Users screens | details, roles, password or the multi-factor reset | attiva | resources/views/users/edit.blade.php:49 | common.save |
| 2 | Users screens | User routes | details, roles and password | chiama | resources/views/users/edit.blade.php:10 | /settings/users/ |
| 3 | Users screens | User routes | the multi-factor reset | chiama | resources/views/users/edit.blade.php:82 | /mfa |
| 4 | User routes | User | the changed account | scrive | app/Users/UserRepo.php:161 | user->save |
| 5 | User routes | Role | the user's roles | scrive | app/Users/UserRepo.php:308 | setUserRoles |
| 6 | User routes | Multi-factor value | the methods removed | scrive | app/Users/Controllers/UserController.php:222 | mfaValues()->delete |
| 7 | User routes | Activity log | the change | chiama | app/Users/UserRepo.php:177 | USER_UPDATE |
| 8 | Activity log | Activity | the change record | scrive | app/Activity/Tools/ActivityLogger.php:39 | activity->save |

### Role change

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Roles screens, Role routes, Role, Permission engine, Joint permission, Activity log, Activity |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Roles screens | the Save Role button |

**Effects**

| node | what |
| --- | --- |
| Role | the role changed |
| Joint permission | the visibility computed |
| Activity | the change recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Roles screens | the role's permissions | attiva | resources/views/settings/roles/edit.blade.php:21 | role_save |
| 2 | Roles screens | Role routes | the role's permissions | chiama | resources/views/settings/roles/edit.blade.php:11 | /settings/roles/ |
| 3 | Role routes | Role | the role and its permissions | scrive | app/Permissions/PermissionsRepo.php:81 | role->save |
| 4 | Role routes | Permission engine | the role to compute | chiama | app/Permissions/PermissionsRepo.php:82 | rebuildForRole |
| 5 | Permission engine | Joint permission | the visibility for the role | scrive | app/Permissions/JointPermissionBuilder.php:233 | joint_permissions |
| 6 | Role routes | Activity log | the change | chiama | app/Permissions/PermissionsRepo.php:84 | ROLE_UPDATE |
| 7 | Activity log | Activity | the change record | scrive | app/Activity/Tools/ActivityLogger.php:39 | activity->save |

### Content permission change

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Editor, Permissions screens, Content permission routes, Content permission, Permission engine, Joint permission, Activity log, Activity |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Permissions screens | the Save Permissions button |

**Effects**

| node | what |
| --- | --- |
| Content permission | the permissions saved |
| Joint permission | the visibility computed |
| Activity | the change recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Editor | Permissions screens | the owner and the permissions of each role | attiva | resources/views/form/entity-permissions.blade.php:83 | permissions_save |
| 2 | Permissions screens | Content permission routes | the role to add a row for | chiama | resources/js/components/entity-permissions.js:55 | /permissions/form-row/ |
| 3 | Permissions screens | Content permission routes | the owner and the permissions of each role | chiama | resources/views/form/entity-permissions.blade.php:4 | <form |
| 4 | Content permission routes | Content permission | the permissions of each role | scrive | app/Entities/Tools/PermissionsUpdater.php:29 | createMany |
| 5 | Content permission routes | Permission engine | the item to compute | chiama | app/Entities/Tools/PermissionsUpdater.php:37 | rebuildPermissions |
| 6 | Permission engine | Joint permission | its visibility for each role | scrive | app/Permissions/JointPermissionBuilder.php:233 | joint_permissions |
| 7 | Content permission routes | Activity log | the change | chiama | app/Entities/Tools/PermissionsUpdater.php:39 | PERMISSIONS_UPDATE |
| 8 | Activity log | Activity | the change record | scrive | app/Activity/Tools/ActivityLogger.php:39 | activity->save |

### Webhook setup

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Webhooks screens, Webhook routes, Webhook, Activity log, Activity |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Webhooks screens | the Save Webhook button |

**Effects**

| node | what |
| --- | --- |
| Webhook | a new webhook |
| Activity | the creation recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Webhooks screens | name, address and events | attiva | resources/views/settings/webhooks/create.blade.php:18 | webhooks_save |
| 2 | Webhooks screens | Webhook routes | name, address and events | chiama | resources/views/settings/webhooks/create.blade.php:12 | /settings/webhooks/create |
| 3 | Webhook routes | Webhook | the webhook and its events | scrive | app/Activity/Controllers/WebhookController.php:71 | webhook->save |
| 4 | Webhook routes | Activity log | the creation | chiama | app/Activity/Controllers/WebhookController.php:74 | WEBHOOK_CREATE |
| 5 | Activity log | Activity | the creation record | scrive | app/Activity/Tools/ActivityLogger.php:39 | activity->save |

### Sort rule setup

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Sort Rule screens, Sort rule routes, Sort rule, Book sort routes, Page |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sort Rule screens | the Save button |

**Effects**

| node | what |
| --- | --- |
| Sort rule | the rule saved |
| Page | the books sorted again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Sort Rule screens | the name and the operations | attiva | resources/views/settings/sort-rules/edit.blade.php:20 | common.save |
| 2 | Sort Rule screens | Sort rule routes | the name and the operations | chiama | resources/views/settings/sort-rules/edit.blade.php:12 | rule->getUrl() |
| 3 | Sort rule routes | Sort rule | the rule | scrive | app/Sorting/SortRuleController.php:72 | rule->save |
| 4 | Sort rule routes | Book sort routes | the books that use the rule | chiama | app/Sorting/SortRuleController.php:77 | runBookAutoSortForAllWithSet |
| 5 | Book sort routes | Page | the new order | scrive | app/Sorting/BookSorter.php:74 | page->save |

### Audit log reading

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Audit Log screen, Audit log route, Activity |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Audit Log screen | the filter form |

**Effects**

| node | what |
| --- | --- |
| Audit Log screen | the activities shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Audit Log screen | the filters | attiva | resources/views/settings/audit.blade.php:65 | type="submit" |
| 2 | Audit Log screen | Audit log route | the filters | chiama | resources/views/settings/audit.blade.php:12 | /settings/audit |
| 3 | Activity | Audit log route | the recorded activities | legge | app/Activity/Controllers/AuditLogController.php:35 | Activity::query |
| 4 | Audit log route | Audit Log screen | the activities | trasferisce | app/Activity/Controllers/AuditLogController.php:65 | settings.audit |

### Restore from the recycle bin

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Recycle Bin screens, Recycle bin routes, Recycle bin, Page, Deletion, Activity log, Activity |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Recycle Bin screens | the Restore button |

**Effects**

| node | what |
| --- | --- |
| Page | the content is back |
| Deletion | no entry left |
| Activity | the restore recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Recycle Bin screens | the item | attiva | resources/views/settings/recycle-bin/restore.blade.php:14 | recycle_bin_restore |
| 2 | Recycle Bin screens | Recycle bin routes | the item | chiama | resources/views/settings/recycle-bin/restore.blade.php:11 | /restore |
| 3 | Recycle bin routes | Recycle bin | the entry | chiama | app/Entities/Repos/DeletionRepo.php:23 | restoreFromDeletion |
| 4 | Recycle bin | Page | the item and its children visible again | scrive | app/Entities/Tools/TrashCan.php:343 | entity->restore |
| 5 | Recycle bin | Deletion | the entry removed | scrive | app/Entities/Tools/TrashCan.php:347 | deletions()->delete |
| 6 | Recycle bin routes | Activity log | the restore | chiama | app/Entities/Repos/DeletionRepo.php:21 | RECYCLE_BIN_RESTORE |
| 7 | Activity log | Activity | the restore record | scrive | app/Activity/Tools/ActivityLogger.php:39 | activity->save |

### Permanent deletion

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Recycle Bin screens, Recycle bin routes, Recycle bin, Page, Page revision, Attachment, Image, Activity log, Activity |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Recycle Bin screens | Confirm Deletion, Empty Recycle Bin |

**Effects**

| node | what |
| --- | --- |
| Page | no page |
| Page revision | no revisions |
| Attachment | no attachments |
| Image | images without a page |
| Activity | the destruction recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Recycle Bin screens | one item or the whole bin | attiva | resources/views/settings/recycle-bin/destroy.blade.php:15 | delete_confirm |
| 2 | Recycle Bin screens | Recycle bin routes | one item | chiama | resources/views/settings/recycle-bin/destroy.blade.php:11 | /settings/recycle-bin/ |
| 3 | Recycle Bin screens | Recycle bin routes | the whole bin | chiama | resources/views/settings/recycle-bin/index.blade.php:23 | /settings/recycle-bin/empty |
| 4 | Recycle bin routes | Recycle bin | what to destroy | chiama | app/Entities/Repos/DeletionRepo.php:32 | destroyFromDeletion |
| 5 | Recycle bin | Page | the page removed | scrive | app/Entities/Tools/TrashCan.php:228 | forceDelete |
| 6 | Recycle bin | Page revision | its revisions removed | scrive | app/Entities/Tools/TrashCan.php:208 | allRevisions()->delete |
| 7 | Recycle bin | Attachment | its attachments removed with their files | scrive | app/Entities/Tools/TrashCan.php:214 | deleteFile |
| 8 | Recycle bin | Image | its images left without a page | scrive | app/Entities/Tools/TrashCan.php:226 | uploaded_to |
| 9 | Recycle bin routes | Activity log | the destruction | chiama | app/Entities/Repos/DeletionRepo.php:30 | RECYCLE_BIN_DESTROY |
| 10 | Activity log | Activity | the destruction record | scrive | app/Activity/Tools/ActivityLogger.php:39 | activity->save |

### Unused image cleanup

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Administrator, Maintenance screen, Maintenance routes, Content commands, Upload storage, Page, Page revision, Page draft, Image |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Maintenance screen | Run Cleanup |
| comando | Content commands | bookstack:cleanup-images |

**Effects**

| node | what |
| --- | --- |
| Image | the unused images removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Maintenance screen | the cleanup and its confirmation | attiva | resources/views/settings/maintenance.blade.php:51 | maint_image_cleanup_run |
| 2 | Maintenance screen | Maintenance routes | the cleanup and its confirmation | chiama | resources/views/settings/maintenance.blade.php:34 | cleanup-images |
| 3 | Maintenance routes | Upload storage | what to check | chiama | app/Settings/MaintenanceController.php:44 | deleteUnusedImages |
| 4 | Administrator | Content commands | the command | attiva | app/Console/Commands/CleanupImagesCommand.php:16 | bookstack:cleanup-images |
| 5 | Content commands | Upload storage | what to check | chiama | app/Console/Commands/CleanupImagesCommand.php:44 | deleteUnusedImages |
| 6 | Page | Upload storage | whether a page uses the image | legge | app/Uploads/ImageService.php:189 | entity_page_data |
| 7 | Page revision | Upload storage | whether a revision uses the image | legge | app/Uploads/ImageService.php:194 | page_revisions |
| 8 | Page draft | Upload storage | whether a draft uses the image | legge | app/Uploads/ImageService.php:200 | page_update_drafts |
| 9 | Upload storage | Image | the unused images removed with their files | scrive | app/Uploads/ImageService.php:210 | this->destroy |

### Index regeneration

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Administrator, Index commands, Maintenance screen, Maintenance routes, Search index, Search term, Reference index, Reference, Permission engine, Joint permission |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Index commands | bookstack:regenerate-search, -references, -permissions |
| controllo dell'interfaccia | Maintenance screen | Regenerate References |

**Effects**

| node | what |
| --- | --- |
| Search term | the search index renewed |
| Reference | the references renewed |
| Joint permission | the visibility renewed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Index commands | the command | attiva | app/Console/Commands/RegenerateSearchCommand.php:17 | bookstack:regenerate-search |
| 2 | Index commands | Search index | the whole content | chiama | app/Console/Commands/RegenerateSearchCommand.php:37 | indexAllEntities |
| 3 | Index commands | Reference index | the whole content | chiama | app/Console/Commands/RegenerateReferencesCommand.php:37 | updateForAll |
| 4 | Index commands | Permission engine | the whole content | chiama | app/Console/Commands/RegeneratePermissionsCommand.php:37 | rebuildForAll |
| 5 | Administrator | Maintenance screen | the regeneration of the references | attiva | resources/views/settings/maintenance.blade.php:82 | maint_regen_references |
| 6 | Maintenance screen | Maintenance routes | the request | chiama | resources/views/settings/maintenance.blade.php:80 | regenerate-references |
| 7 | Maintenance routes | Reference index | the whole content | chiama | app/Settings/MaintenanceController.php:89 | updateForAll |
| 8 | Search index | Search term | the scored words | scrive | app/Search/SearchIndex.php:114 | insert |
| 9 | Reference index | Reference | the links | scrive | app/References/ReferenceStore.php:68 | insert |
| 10 | Permission engine | Joint permission | the visibility of each item | scrive | app/Permissions/JointPermissionBuilder.php:233 | joint_permissions |

### Administrator creation by command

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Administrator, User commands, User, Role |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | User commands | bookstack:create-admin |

**Effects**

| node | what |
| --- | --- |
| User | an administrator account |
| Role | the administrator role given |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | User commands | e-mail, name and password | attiva | app/Console/Commands/CreateAdminCommand.php:19 | bookstack:create-admin |
| 2 | User commands | User | the administrator's account | scrive | app/Console/Commands/CreateAdminCommand.php:74 | createWithoutActivity |
| 3 | User commands | Role | the administrator role | scrive | app/Console/Commands/CreateAdminCommand.php:75 | attachRole |

### Address replacement

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Administrator, Database commands, Page, Page revision, Page draft, Attachment, Image, Setting, Comment |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Database commands | bookstack:update-url |

**Effects**

| node | what |
| --- | --- |
| Page | the new address |
| Page revision | the new address |
| Page draft | the new address |
| Attachment | the new address |
| Image | the new address |
| Setting | the new address |
| Comment | the new address |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Database commands | the old and the new address | attiva | app/Console/Commands/UpdateUrlCommand.php:15 | bookstack:update-url |
| 2 | Database commands | Attachment | the new address in paths | scrive | app/Console/Commands/UpdateUrlCommand.php:47 | 'attachments' |
| 3 | Database commands | Page | the new address in the content | scrive | app/Console/Commands/UpdateUrlCommand.php:48 | entity_page_data |
| 4 | Database commands | Page revision | the new address in the content | scrive | app/Console/Commands/UpdateUrlCommand.php:50 | page_revisions |
| 5 | Database commands | Page draft | the new address in the content | scrive | app/Console/Commands/UpdateUrlCommand.php:51 | page_update_drafts |
| 6 | Database commands | Image | the new address of the file | scrive | app/Console/Commands/UpdateUrlCommand.php:52 | 'images' |
| 7 | Database commands | Setting | the new address in values | scrive | app/Console/Commands/UpdateUrlCommand.php:53 | 'settings' |
| 8 | Database commands | Comment | the new address in the text | scrive | app/Console/Commands/UpdateUrlCommand.php:54 | 'comments' |

### Theme module installation

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Administrator, Module install command, Module download host, Temporary files, Themes folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Module install command | bookstack:install-module |

**Effects**

| node | what |
| --- | --- |
| Themes folder | the module installed |
| Temporary files | the downloaded file |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Module install command | the file or address of the module | attiva | app/Console/Commands/InstallModuleCommand.php:22 | bookstack:install-module |
| 2 | Module install command | Module download host | the download request | chiama | app/Console/Commands/InstallModuleCommand.php:209 | sendRequest |
| 3 | Module download host | Module install command | the ZIP file | trasferisce | app/Console/Commands/InstallModuleCommand.php:246 | getBody |
| 4 | Module install command | Temporary files | the ZIP file | scrive | app/Console/Commands/InstallModuleCommand.php:244 | tempnam |
| 5 | Module install command | Themes folder | the module's files | scrive | app/Console/Commands/InstallModuleCommand.php:83 | addFromZip |

### Theme loading

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Theme system, Themes folder, Theme file route, Website |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Theme system | the start of the application |

**Effects**

| node | what |
| --- | --- |
| Website | the theme shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Themes folder | Theme system | modules and functions | legge | app/Theming/ThemeService.php:98 | require $functionFile |
| 2 | Theme system | Website | the theme's views in place of the standard ones | trasferisce | app/App/Providers/ThemeServiceProvider.php:53 | registerViewPathsForTheme |
| 3 | Website | Theme file route | the request of a public file | chiama | routes/web.php:394 | /theme/{theme}/{path} |
| 4 | Themes folder | Theme file route | the public file | legge | app/Theming/ThemeController.php:22 | findFirstFile |
| 5 | Theme file route | Website | the public file | trasferisce | app/Theming/ThemeController.php:27 | streamedFileInline |

### Page cache

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Page rendering, Cache and session files, Redis, Memcached, Cached entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Page rendering | GET /books/{bookSlug}/page/{pageSlug} |

**Effects**

| node | what |
| --- | --- |
| Cache and session files | the HTML kept |
| Redis | the HTML kept |
| Memcached | the HTML kept |
| Cached entry | the HTML kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Page rendering | Cache and session files | the filtered HTML for one week, by default | scrive | app/Entities/Tools/PageContent.php:348 | cache()->put |
| 2 | Page rendering | Redis | the filtered HTML, with CACHE_DRIVER redis | scrive | app/Config/cache.php:63 | 'redis' |
| 3 | Page rendering | Memcached | the filtered HTML, with CACHE_DRIVER memcached | scrive | app/Config/cache.php:55 | 'memcached' |
| 4 | Page rendering | Cached entry | the filtered HTML, with CACHE_DRIVER database | scrive | app/Config/cache.php:41 | 'database' |

### Queued work

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Notification e-mails, Webhook calls, Job queue, Queued job, Redis |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Notification e-mails | an e-mail to send |
| messaggio | Webhook calls | a webhook to call |

**Effects**

| node | what |
| --- | --- |
| Queued job | the job waits for a worker |
| Redis | the job waits for a worker |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Notification e-mails | Job queue | a message to send | scrive | app/App/MailNotification.php:12 | ShouldQueue |
| 2 | Webhook calls | Job queue | a call to make | scrive | app/Activity/Tools/ActivityLogger.php:96 | dispatch(new DispatchWebhookJob |
| 3 | Job queue | Queued job | the waiting job, with QUEUE_CONNECTION database | scrive | app/Config/queue.php:27 | 'jobs' |
| 4 | Job queue | Redis | the waiting job, with QUEUE_CONNECTION redis | scrive | app/Config/queue.php:34 | 'redis' |

### Error log

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Request safeguards, Application log file, Error screens |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Request safeguards | a request that fails |

**Effects**

| node | what |
| --- | --- |
| Application log file | the error recorded |
| Error screens | the error shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Request safeguards | Application log file | the error | scrive | app/Exceptions/Handler.php:62 | parent::report |
| 2 | Request safeguards | Error screens | the error as a page | trasferisce | app/Exceptions/Handler.php:70 | function render |

### Health check

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Status and meta routes, Database, Cache and session files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Status and meta routes | GET /status |

**Effects**

| node | what |
| --- | --- |
| Status and meta routes | the state of database, cache and session answered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Database | Status and meta routes | whether the migrations table answers | legge | app/Settings/StatusController.php:20 | migrations |
| 2 | Status and meta routes | Cache and session files | a value written and read back | scrive | app/Settings/StatusController.php:25 | Cache::add |

### API documentation

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Reader, API Documentation screen, API documentation routes, Cache and session files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | API documentation routes | GET /api/docs |

**Effects**

| node | what |
| --- | --- |
| API Documentation screen | the endpoints shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | API documentation routes | the request | attiva | resources/views/users/api-tokens/parts/list.blade.php:6 | /api/docs |
| 2 | API documentation routes | Cache and session files | the generated description | scrive | app/Api/ApiDocsGenerator.php:46 | Cache::put |
| 3 | API documentation routes | API Documentation screen | the endpoints with parameters and examples | trasferisce | app/Api/ApiDocsController.php:28 | api-docs.index |

### Copies of a page's content

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Page, Page revision, Page draft, Search term, Reference, Cached entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Page draft | the content being written |
| cambio di un dato | Page | the saved content |

**Effects**

| node | what |
| --- | --- |
| Page revision | a copy at each save |
| Search term | its words |
| Reference | its links |
| Cached entry | its filtered HTML |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Page | Page revision | the content at each save | stessa informazione | app/Entities/Repos/RevisionRepo.php:37 | revision->save |
| 2 | Page draft | Page | the content not yet saved | stessa informazione | app/Entities/Repos/PageRepo.php:201 | draft->fill |
| 3 | Page | Search term | the words of the content | stessa informazione | app/Search/SearchIndex.php:37 | deleteEntityTerms |
| 4 | Page | Reference | the links of the content | stessa informazione | app/References/ReferenceStore.php:68 | insert |
| 5 | Page | Cached entry | the filtered HTML | stessa informazione | app/Entities/Tools/PageContent.php:348 | cache()->put |

### Copies of the access rights

| field | value |
| --- | --- |
| area | amministrazione |
| types | dati |
| nodes | Role, Content permission, Joint permission |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Role | a role changed |
| cambio di un dato | Content permission | an item's permissions changed |

**Effects**

| node | what |
| --- | --- |
| Joint permission | the visibility computed again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Content permission | Joint permission | the rights on one item | stessa informazione | app/Permissions/JointPermissionBuilder.php:54 | rebuildForEntity |
| 2 | Role | Joint permission | the rights of one role | stessa informazione | app/Permissions/JointPermissionBuilder.php:88 | rebuildForRole |

### Start of the development containers

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Development containers, Database, Front-end build, Application server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Development containers | docker-compose up |

**Effects**

| node | what |
| --- | --- |
| Application server | the server answers |
| Database | the tables created, with the first administrator |
| Front-end build | the assets rebuilt at every change |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Development containers | the start command | attiva | dev/docs/development.md:86 | docker-compose up |
| 2 | Development containers | Database | the migrations | scrive | dev/docker/entrypoint.app.sh:12 | artisan migrate |
| 3 | Development containers | Front-end build | the watch of the assets | attiva | dev/docker/entrypoint.node.sh:8 | npm run watch |
| 4 | Development containers | Application server | the start of the web server | attiva | dev/docker/entrypoint.app.sh:14 | apache2-foreground |

### Build of the browser code and styles

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Front-end build, Website |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Front-end build | npm run production |

**Effects**

| node | what |
| --- | --- |
| Website | the built bundles and styles |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Front-end build | the build command | attiva | package.json:11 | build:*:production |
| 2 | Front-end build | Website | the bundles and styles of public/dist | scrive | dev/build/esbuild.mjs:29 | public/dist |

### Server tests on push

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Codeberg, PHP tests workflow, Sample data seeders, Test suites, Migration tests workflow, Database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Codeberg | a push or pull request that touches PHP or composer files |

**Effects**

| node | what |
| --- | --- |
| Test suites | the result of the tests |
| Database | the migrations proved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Codeberg | the pushed code | trasferisce | .forgejo/workflows/test-php.yml:5 | push: |
| 2 | Codeberg | PHP tests workflow | the push or pull request | attiva | .forgejo/workflows/test-php.yml:5 | push: |
| 3 | PHP tests workflow | Sample data seeders | the seeding of the test database | chiama | .forgejo/workflows/test-php.yml:83 | DummyContentSeeder |
| 4 | Sample data seeders | Database | users, roles, content and a token | scrive | database/seeders/DummyContentSeeder.php:29 | User::factory()->create |
| 5 | PHP tests workflow | Test suites | the start of the tests | chiama | .forgejo/workflows/test-php.yml:88 | phpunit |
| 6 | Codeberg | Migration tests workflow | the push or pull request | attiva | .forgejo/workflows/test-migrations.yml:5 | push: |
| 7 | Migration tests workflow | Database | migration, rollback and migration | scrive | .forgejo/workflows/test-migrations.yml:75 | migrate:rollback |

### Browser code tests on push

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Codeberg, JavaScript tests workflow, Test suites, Code checks workflows, Front-end build |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Codeberg | a push or pull request that touches JavaScript, TypeScript or JSON files |

**Effects**

| node | what |
| --- | --- |
| Test suites | the result of the tests |
| Front-end build | the result of the checks |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Codeberg | the pushed code | trasferisce | .forgejo/workflows/test-js.yml:5 | push: |
| 2 | Codeberg | JavaScript tests workflow | the push or pull request | attiva | .forgejo/workflows/test-js.yml:5 | push: |
| 3 | JavaScript tests workflow | Test suites | the start of the tests | chiama | .forgejo/workflows/test-js.yml:32 | test:ci |
| 4 | Codeberg | Code checks workflows | the push or pull request | attiva | .forgejo/workflows/lint-js.yml:5 | push: |
| 5 | Code checks workflows | Front-end build | the check of the code | chiama | .forgejo/workflows/lint-js.yml:27 | npm run lint |

### Translation exchange

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Codeberg, Translation sync workflow, Translations, Crowdin |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Translation sync workflow | every day at 04:30 |
| evento del repository | Codeberg | a push to development that touches lang |

**Effects**

| node | what |
| --- | --- |
| Translations | the new translations on a branch |
| Crowdin | the new texts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Codeberg | Translation sync workflow | the schedule or a push to lang | attiva | .forgejo/workflows/sync-translations.yml:9 | cron |
| 2 | Translation sync workflow | Crowdin | the English texts | trasferisce | .forgejo/workflows/sync-translations.yml:26 | upload_sources: true |
| 3 | Crowdin | Translation sync workflow | the translations | trasferisce | .forgejo/workflows/sync-translations.yml:28 | download_translations: true |
| 4 | Translation sync workflow | Translations | the translated files on a branch | scrive | .forgejo/workflows/sync-translations.yml:29 | l10n_development |

### Dependency monitoring

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Codeberg, Dependency monitoring workflow, Snyk |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Codeberg | a push to development or release that touches the manifests |

**Effects**

| node | what |
| --- | --- |
| Snyk | the dependencies watched |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Codeberg | Dependency monitoring workflow | a push to development or release | attiva | .forgejo/workflows/update-snyk.yml:5 | push: |
| 2 | Dependency monitoring workflow | Snyk | the versions of the PHP and npm dependencies | trasferisce | .forgejo/workflows/update-snyk.yml:26 | snyk monitor |

### Licence lists

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Licence list generators, Status and meta routes, Help and licences screens |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Licence list generators | composer build-licenses |

**Effects**

| node | what |
| --- | --- |
| Help and licences screens | the licences shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Licence list generators | the command | attiva | composer.json:78 | build-licenses |
| 2 | Licence list generators | Status and meta routes | the lists kept as files | trasferisce | app/App/MetaController.php:63 | php-library-licenses.txt |
| 3 | Status and meta routes | Help and licences screens | the licences | trasferisce | app/App/MetaController.php:61 | help.licenses |

### Database compatibility run

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Development containers, Mysql, Sample data seeders, Test suites |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Development containers | ./run.sh in dev/docker/db-testing |

**Effects**

| node | what |
| --- | --- |
| Test suites | the result on each database version |
| Mysql | a database for each version |
| Sample data seeders | the sample data |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Development containers | the branch | attiva | dev/docker/db-testing/run.sh:32 | build --no-cache |
| 2 | Development containers | Mysql | each MySQL and MariaDB version in turn | attiva | dev/docker/db-testing/run.sh:59 | bs-dbtest-db |
| 3 | Development containers | Sample data seeders | the seeding | chiama | dev/docker/db-testing/run.sh:69 | DummyContentSeeder |
| 4 | Development containers | Test suites | the start of the tests | chiama | dev/docker/db-testing/run.sh:70 | vendor/bin/phpunit |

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
| composer-package | . | composer.json |
| npm-package | . | package.json |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | lint | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| bookstackapp/bookstack | module | app | web | yes | . | composer | composer.json | composer.lock | php, blade, markup, sql | `[{"tool": "php", "version": "^8.3.0", "declared_in": "composer.json:11"}, {"tool": "php", "version": "8.3, 8.4, 8.5, 8.6", "declared_in": ".forgejo/workflows/test-php.yml:22"}, {"tool": "php", "version": "8.6", "declared_in": ".forgejo/workflows/analyse-php.yml:24"}, {"tool": "php", "version": "8.5-apache", "declared_in": "dev/docker/Dockerfile:1"}]` | laravel, laravel-socialite, socialiteproviders, laravel-tinker, blade, dompdf, knp-snappy, htmlpurifier, htmlpurifier-html5, guzzle, intervention-image, league-commonmark, html-to-markdown, flysystem-aws-s3, league-oauth2-client, onelogin-php-saml, phpseclib, google2fa, bacon-qr-code, predis, htmldiff, ext-ldap, phpunit, mockery, faker, asserthtml, collision, clockwork, larastan, phpstan, php_codesniffer, composer, docker, docker-compose, apache, xdebug, codemirror, lexicaleditor | `{"command": "apache2-foreground", "declared_in": "dev/docker/entrypoint.app.sh:14", "port": 8080}` | `{"command": "phpunit", "declared_in": "composer.json:76"}` | `{"command": "phpcs", "declared_in": "composer.json:75"}` | BookStack, a Laravel wiki and documentation platform: shelves, books, chapters and pages, with editors, search, permissions, a REST API and single sign-on. |
|  | support | tooling |  | no | . | npm | package.json | package-lock.json | typescript, javascript, scss | `[{"tool": "node", "version": "22-alpine", "declared_in": "docker-compose.yml:43"}, {"tool": "node", "version": "24-trixie", "declared_in": ".forgejo/workflows/test-js.yml:21"}, {"tool": "typescript", "version": "6.0.*", "declared_in": "package.json:35"}]` | esbuild, sass, typescript, jest, jest-environment-jsdom, swc, eslint, npm-run-all, lezer, codemirror, lexical, tinymce, markdown-it, snabbdom, sortablejs, idb-keyval | `{"command": "npm-run-all --parallel build:*:watch", "declared_in": "package.json:12", "port": 8000}` | `{"command": "jest", "declared_in": "package.json:18"}` | `{"command": "eslint \"resources/**/*.js\" \"resources/**/*.mjs\"", "declared_in": "package.json:15"}` | BookStack's browser code: the TypeScript and JavaScript components, the WYSIWYG and Markdown editors and the Sass styles, bundled with esbuild into public/dist for the pages. |

## 7. Edges between modules

| kind | from | to | declared_in | at | via |
| --- | --- | --- | --- | --- | --- |
| assets | bookstackapp/bookstack | .@npm | dev/build/esbuild.mjs:29, package.json:6 | resources/views/layouts/base.blade.php:67 | the pages load public/dist/app.js and, on demand, code, legacy-modes, markdown and wysiwyg, the bundles of dev/build/esbuild.mjs, and the styles Sass writes to public/dist |
| http | .@npm | bookstackapp/bookstack | resources/js/services/util.ts:107 | resources/js/services/http.ts:106 | fetch on window.baseUrl, whose value is the page's base-url meta |

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
|  | database | app/Config/database.php:65, docker-compose.yml:9, .env.example:24, .forgejo/workflows/test-php.yml:67 | mysql | app/Config/database.php:66 |
|  | database | .forgejo/workflows/test-migrations.yml:25, dev/docker/db-testing/run.sh:44 | mariadb |  |
|  | database | composer.json:35, app/Config/database.php:13, app/Config/cache.php:63, .env.example.complete:116 | redis | app/Config/database.php:16 |
|  | database | app/Config/cache.php:55, .env.example.complete:110 | memcached | app/Config/cache.php:56 |
|  | database | composer.json:29, app/Config/filesystems.php:54, .env.example.complete:139 | aws.s3 | app/Uploads/FileStorage.php::FileStorage.getStorageDisk, app/Uploads/ImageStorage.php::ImageStorage.getDisk, app/Uploads/ImageStorage.php::ImageStorage.getPublicBaseUrl |
| SMTP | servizio o API | app/Config/mail.php:33, .env.example:38, .env.example.complete:79 |  | app/App/MailNotification.php::MailNotification.via |
|  | servizio o API | docker-compose.yml:50 | mailhog |  |
| LDAP | autenticazione | app/Config/services.php:120, .env.example.complete:219, composer.json:55 |  | app/Access/Ldap.php::Ldap.connect, app/Access/LdapService.php::LdapService.getUserDetails, app/Access/LdapService.php::LdapService.validateUserCredentials, app/Access/LdapService.php::LdapService.getUserGroups |
| SAML 2.0 | autenticazione | composer.json:32, app/Config/saml2.php:91, .env.example.complete:248 |  | app/Access/Saml2Service.php::Saml2Service.login, app/Access/Saml2Service.php::Saml2Service.logout, app/Access/Saml2Service.php::Saml2Service.getToolkit |
| OpenID Connect | autenticazione | composer.json:31, app/Config/oidc.php:25, .env.example.complete:271 |  | app/Access/Oidc/OidcService.php::OidcService.login, app/Access/Oidc/OidcService.php::OidcService.processAuthorizeResponse, app/Access/Oidc/OidcService.php::OidcService.logout, app/Access/Oidc/OidcProviderSettings.php::OidcProviderSettings.discoverFromIssuer |
|  | autenticazione | app/Config/services.php:35, .env.example.complete:190 | google.oauth | app/Access/SocialAuthService.php::SocialAuthService.getDriverForRedirect |
|  | autenticazione | app/Config/services.php:26, .env.example.complete:179 | github.oauth | app/Access/SocialAuthService.php::SocialAuthService.getDriverForRedirect |
|  | autenticazione | app/Config/services.php:54, .env.example.complete:174 | facebook | app/Access/SocialAuthService.php::SocialAuthService.getDriverForRedirect |
|  | autenticazione | app/Config/services.php:45, .env.example.complete:202 | slack | app/Access/SocialAuthService.php::SocialAuthService.getDriverForRedirect |
|  | autenticazione | app/Config/services.php:63, .env.example.complete:212 | twitter | app/Access/SocialAuthService.php::SocialAuthService.getDriverForRedirect |
|  | autenticazione | composer.json:38, app/Config/services.php:72, .env.example.complete:163 | microsoft-entra-oauth | app/App/Providers/EventServiceProvider.php:22 |
|  | autenticazione | composer.json:39, app/Config/services.php:82, .env.example.complete:196 | okta.oauth | app/App/Providers/EventServiceProvider.php:23 |
|  | autenticazione | composer.json:37, app/Config/services.php:92, .env.example.complete:184 | gitlab.oauth | app/App/Providers/EventServiceProvider.php:24 |
|  | autenticazione | composer.json:40, app/Config/services.php:102, .env.example.complete:207 | twitch.oauth | app/App/Providers/EventServiceProvider.php:25 |
|  | autenticazione | composer.json:36, app/Config/services.php:111, .env.example.complete:169 | discord.oauth | app/App/Providers/EventServiceProvider.php:26 |
|  | servizio o API | app/Uploads/UserAvatars.php:190 | gravatar | app/Uploads/UserAvatars.php::UserAvatars.getAvatarImageData |
|  | servizio o API | resources/views/pages/parts/form.blade.php:4, app/Util/CspService.php:231 | diagrams-net | resources/js/services/drawio.ts::show |
| Webhook receiver | servizio o API | app/Activity/Models/Webhook.php |  | app/Activity/DispatchWebhookJob.php::DispatchWebhookJob.handle |
| Module download host | servizio o API | app/Console/Commands/InstallModuleCommand.php:22 |  | app/Console/Commands/InstallModuleCommand.php::InstallModuleCommand.downloadModuleFile |
| Codeberg (Forgejo Actions) | servizio o API | .forgejo/workflows/sync-translations.yml:31 |  |  |
|  | servizio o API | crowdin.yml:1, .forgejo/workflows/sync-translations.yml:23 | crowdin |  |
|  | servizio o API | .forgejo/workflows/update-snyk.yml:22 | snyk |  |
|  | altro | docker-compose.yml:7 | docker-compose |  |
|  | altro | composer.json:50 | phpunit | phpunit.xml:2 |
|  | altro | composer.json:49 | phpstan | phpstan.neon.dist:2 |
|  | altro | package.json:28 | esbuild | dev/build/esbuild.mjs:3 |
|  | altro | package.json:31 | jest | jest.config.ts |
|  | altro | package.json:29 | eslint | eslint.config.mjs |

## 9. Entry points

### route

| module | method | path | handler | at | note | literal |
| --- | --- | --- | --- | --- | --- | --- |
| bookstackapp/bookstack | GET | /status | app/Settings/StatusController.php::StatusController.show | routes/web.php:26 |  |  |
| bookstackapp/bookstack | GET | /robots.txt | app/App/MetaController.php::MetaController.robots | routes/web.php:27 |  |  |
| bookstackapp/bookstack | GET | /favicon.ico | app/App/MetaController.php::MetaController.favicon | routes/web.php:28 |  |  |
| bookstackapp/bookstack | GET | /manifest.json | app/App/MetaController.php::MetaController.pwaManifest | routes/web.php:29 |  |  |
| bookstackapp/bookstack | GET | /licenses | app/App/MetaController.php::MetaController.licenses | routes/web.php:30 |  |  |
| bookstackapp/bookstack | GET | /opensearch.xml | app/App/MetaController.php::MetaController.opensearch | routes/web.php:31 |  |  |
| bookstackapp/bookstack | GET | /uploads/images/{path} | app/Uploads/Controllers/ImageController.php::ImageController.showImage | routes/web.php:37 |  |  |
| bookstackapp/bookstack | GET | /api | app/Api/ApiDocsController.php::ApiDocsController.redirect | routes/web.php:41 |  |  |
| bookstackapp/bookstack | GET | /api/docs | app/Api/ApiDocsController.php::ApiDocsController.display | routes/web.php:42 |  |  |
| bookstackapp/bookstack | GET | /api/docs/download | app/Api/ApiDocsController.php::ApiDocsController.download | routes/web.php:43 |  |  |
| bookstackapp/bookstack | GET | /pages/recently-updated | app/Entities/Controllers/PageController.php::PageController.showRecentlyUpdated | routes/web.php:45 |  |  |
| bookstackapp/bookstack | GET | /create-shelf | app/Entities/Controllers/BookshelfController.php::BookshelfController.create | routes/web.php:48 |  |  |
| bookstackapp/bookstack | GET | /shelves | app/Entities/Controllers/BookshelfController.php::BookshelfController.index | routes/web.php:49 |  |  |
| bookstackapp/bookstack | POST | /shelves | app/Entities/Controllers/BookshelfController.php::BookshelfController.store | routes/web.php:50 |  |  |
| bookstackapp/bookstack | GET | /shelves/{slug}/edit | app/Entities/Controllers/BookshelfController.php::BookshelfController.edit | routes/web.php:51 |  |  |
| bookstackapp/bookstack | GET | /shelves/{slug}/delete | app/Entities/Controllers/BookshelfController.php::BookshelfController.showDelete | routes/web.php:52 |  |  |
| bookstackapp/bookstack | GET | /shelves/{slug} | app/Entities/Controllers/BookshelfController.php::BookshelfController.show | routes/web.php:53 |  |  |
| bookstackapp/bookstack | PUT | /shelves/{slug} | app/Entities/Controllers/BookshelfController.php::BookshelfController.update | routes/web.php:54 |  |  |
| bookstackapp/bookstack | DELETE | /shelves/{slug} | app/Entities/Controllers/BookshelfController.php::BookshelfController.destroy | routes/web.php:55 |  |  |
| bookstackapp/bookstack | GET | /shelves/{slug}/permissions | app/Permissions/PermissionsController.php::PermissionsController.showForShelf | routes/web.php:56 |  |  |
| bookstackapp/bookstack | PUT | /shelves/{slug}/permissions | app/Permissions/PermissionsController.php::PermissionsController.updateForShelf | routes/web.php:57 |  |  |
| bookstackapp/bookstack | POST | /shelves/{slug}/copy-permissions | app/Permissions/PermissionsController.php::PermissionsController.copyShelfPermissionsToBooks | routes/web.php:58 |  |  |
| bookstackapp/bookstack | GET | /shelves/{slug}/references | app/References/ReferenceController.php::ReferenceController.shelf | routes/web.php:59 |  |  |
| bookstackapp/bookstack | GET | /shelves/{shelfSlug}/create-book | app/Entities/Controllers/BookController.php::BookController.create | routes/web.php:62 |  |  |
| bookstackapp/bookstack | POST | /shelves/{shelfSlug}/create-book | app/Entities/Controllers/BookController.php::BookController.store | routes/web.php:63 |  |  |
| bookstackapp/bookstack | GET | /create-book | app/Entities/Controllers/BookController.php::BookController.create | routes/web.php:64 |  |  |
| bookstackapp/bookstack | GET | /books | app/Entities/Controllers/BookController.php::BookController.index | routes/web.php:67 |  |  |
| bookstackapp/bookstack | POST | /books | app/Entities/Controllers/BookController.php::BookController.store | routes/web.php:68 |  |  |
| bookstackapp/bookstack | GET | /books/{slug}/edit | app/Entities/Controllers/BookController.php::BookController.edit | routes/web.php:69 |  |  |
| bookstackapp/bookstack | PUT | /books/{slug} | app/Entities/Controllers/BookController.php::BookController.update | routes/web.php:70 |  |  |
| bookstackapp/bookstack | DELETE | /books/{id} | app/Entities/Controllers/BookController.php::BookController.destroy | routes/web.php:71 |  |  |
| bookstackapp/bookstack | GET | /books/{slug}/sort-item | app/Sorting/BookSortController.php::BookSortController.showItem | routes/web.php:72 |  |  |
| bookstackapp/bookstack | GET | /books/{slug} | app/Entities/Controllers/BookController.php::BookController.show | routes/web.php:73 |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/permissions | app/Permissions/PermissionsController.php::PermissionsController.showForBook | routes/web.php:74 |  |  |
| bookstackapp/bookstack | PUT | /books/{bookSlug}/permissions | app/Permissions/PermissionsController.php::PermissionsController.updateForBook | routes/web.php:75 |  |  |
| bookstackapp/bookstack | GET | /books/{slug}/delete | app/Entities/Controllers/BookController.php::BookController.showDelete | routes/web.php:76 |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/copy | app/Entities/Controllers/BookController.php::BookController.showCopy | routes/web.php:77 |  |  |
| bookstackapp/bookstack | POST | /books/{bookSlug}/copy | app/Entities/Controllers/BookController.php::BookController.copy | routes/web.php:78 |  |  |
| bookstackapp/bookstack | POST | /books/{bookSlug}/convert-to-shelf | app/Entities/Controllers/BookController.php::BookController.convertToShelf | routes/web.php:79 |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/sort | app/Sorting/BookSortController.php::BookSortController.show | routes/web.php:80 |  |  |
| bookstackapp/bookstack | PUT | /books/{bookSlug}/sort | app/Sorting/BookSortController.php::BookSortController.update | routes/web.php:81 |  |  |
| bookstackapp/bookstack | GET | /books/{slug}/references | app/References/ReferenceController.php::ReferenceController.book | routes/web.php:82 |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/export/html | app/Exports/Controllers/BookExportController.php::BookExportController.html | routes/web.php:83 |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/export/pdf | app/Exports/Controllers/BookExportController.php::BookExportController.pdf | routes/web.php:84 |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/export/markdown | app/Exports/Controllers/BookExportController.php::BookExportController.markdown | routes/web.php:85 |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/export/zip | app/Exports/Controllers/BookExportController.php::BookExportController.zip | routes/web.php:86 |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/export/plaintext | app/Exports/Controllers/BookExportController.php::BookExportController.plainText | routes/web.php:87 |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/create-page | app/Entities/Controllers/PageController.php::PageController.create | routes/web.php:90 |  |  |
| bookstackapp/bookstack | POST | /books/{bookSlug}/create-guest-page | app/Entities/Controllers/PageController.php::PageController.createAsGuest | routes/web.php:91 |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/draft/{pageId} | app/Entities/Controllers/PageController.php::PageController.editDraft | routes/web.php:92 |  |  |
| bookstackapp/bookstack | POST | /books/{bookSlug}/draft/{pageId} | app/Entities/Controllers/PageController.php::PageController.store | routes/web.php:93 |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/page/{pageSlug} | app/Entities/Controllers/PageController.php::PageController.show | routes/web.php:94 |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/page/{pageSlug}/export/pdf | app/Exports/Controllers/PageExportController.php::PageExportController.pdf | routes/web.php:95 |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/page/{pageSlug}/export/html | app/Exports/Controllers/PageExportController.php::PageExportController.html | routes/web.php:96 |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/page/{pageSlug}/export/markdown | app/Exports/Controllers/PageExportController.php::PageExportController.markdown | routes/web.php:97 |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/page/{pageSlug}/export/plaintext | app/Exports/Controllers/PageExportController.php::PageExportController.plainText | routes/web.php:98 |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/page/{pageSlug}/export/zip | app/Exports/Controllers/PageExportController.php::PageExportController.zip | routes/web.php:99 |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/page/{pageSlug}/edit | app/Entities/Controllers/PageController.php::PageController.edit | routes/web.php:100 |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/page/{pageSlug}/move | app/Entities/Controllers/PageController.php::PageController.showMove | routes/web.php:101 |  |  |
| bookstackapp/bookstack | PUT | /books/{bookSlug}/page/{pageSlug}/move | app/Entities/Controllers/PageController.php::PageController.move | routes/web.php:102 |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/page/{pageSlug}/copy | app/Entities/Controllers/PageController.php::PageController.showCopy | routes/web.php:103 |  |  |
| bookstackapp/bookstack | POST | /books/{bookSlug}/page/{pageSlug}/copy | app/Entities/Controllers/PageController.php::PageController.copy | routes/web.php:104 |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/page/{pageSlug}/delete | app/Entities/Controllers/PageController.php::PageController.showDelete | routes/web.php:105 |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/draft/{pageId}/delete | app/Entities/Controllers/PageController.php::PageController.showDeleteDraft | routes/web.php:106 |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/page/{pageSlug}/permissions | app/Permissions/PermissionsController.php::PermissionsController.showForPage | routes/web.php:107 |  |  |
| bookstackapp/bookstack | PUT | /books/{bookSlug}/page/{pageSlug}/permissions | app/Permissions/PermissionsController.php::PermissionsController.updateForPage | routes/web.php:108 |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/page/{pageSlug}/references | app/References/ReferenceController.php::ReferenceController.page | routes/web.php:109 |  |  |
| bookstackapp/bookstack | PUT | /books/{bookSlug}/page/{pageSlug} | app/Entities/Controllers/PageController.php::PageController.update | routes/web.php:110 |  |  |
| bookstackapp/bookstack | DELETE | /books/{bookSlug}/page/{pageSlug} | app/Entities/Controllers/PageController.php::PageController.destroy | routes/web.php:111 |  |  |
| bookstackapp/bookstack | DELETE | /books/{bookSlug}/draft/{pageId} | app/Entities/Controllers/PageController.php::PageController.destroyDraft | routes/web.php:112 |  |  |
| bookstackapp/bookstack | DELETE | /page-user-drafts/{pageId} | app/Entities/Controllers/PageUpdateDraftController.php::PageUpdateDraftController.destroy | routes/web.php:113 |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/page/{pageSlug}/revisions | app/Entities/Controllers/PageRevisionController.php::PageRevisionController.index | routes/web.php:116 |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/page/{pageSlug}/revision/{revisionNum} | app/Entities/Controllers/PageRevisionController.php::PageRevisionController.showByNumber | routes/web.php:117 |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/page/{pageSlug}/revision/{revisionNum}/changes | app/Entities/Controllers/PageRevisionController.php::PageRevisionController.changesByNumber | routes/web.php:118 |  |  |
| bookstackapp/bookstack | PUT | /books/{bookSlug}/page/{pageSlug}/revision/{revisionNum}/restore | app/Entities/Controllers/PageRevisionController.php::PageRevisionController.restore | routes/web.php:119 |  |  |
| bookstackapp/bookstack | DELETE | /books/{bookSlug}/page/{pageSlug}/revision/{revisionNum}/delete | app/Entities/Controllers/PageRevisionController.php::PageRevisionController.destroy | routes/web.php:120 |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/page/{pageSlug}/revisions/{revisionId} | app/Entities/Controllers/PageRevisionController.php::PageRevisionController.showById | routes/web.php:122 |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/page/{pageSlug}/revisions/{revisionId}/changes | app/Entities/Controllers/PageRevisionController.php::PageRevisionController.changesById | routes/web.php:123 |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/chapter/{chapterSlug}/create-page | app/Entities/Controllers/PageController.php::PageController.create | routes/web.php:126 |  |  |
| bookstackapp/bookstack | POST | /books/{bookSlug}/chapter/{chapterSlug}/create-guest-page | app/Entities/Controllers/PageController.php::PageController.createAsGuest | routes/web.php:127 |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/create-chapter | app/Entities/Controllers/ChapterController.php::ChapterController.create | routes/web.php:128 |  |  |
| bookstackapp/bookstack | POST | /books/{bookSlug}/create-chapter | app/Entities/Controllers/ChapterController.php::ChapterController.store | routes/web.php:129 |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/chapter/{chapterSlug} | app/Entities/Controllers/ChapterController.php::ChapterController.show | routes/web.php:130 |  |  |
| bookstackapp/bookstack | PUT | /books/{bookSlug}/chapter/{chapterSlug} | app/Entities/Controllers/ChapterController.php::ChapterController.update | routes/web.php:131 |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/chapter/{chapterSlug}/move | app/Entities/Controllers/ChapterController.php::ChapterController.showMove | routes/web.php:132 |  |  |
| bookstackapp/bookstack | PUT | /books/{bookSlug}/chapter/{chapterSlug}/move | app/Entities/Controllers/ChapterController.php::ChapterController.move | routes/web.php:133 |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/chapter/{chapterSlug}/copy | app/Entities/Controllers/ChapterController.php::ChapterController.showCopy | routes/web.php:134 |  |  |
| bookstackapp/bookstack | POST | /books/{bookSlug}/chapter/{chapterSlug}/copy | app/Entities/Controllers/ChapterController.php::ChapterController.copy | routes/web.php:135 |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/chapter/{chapterSlug}/edit | app/Entities/Controllers/ChapterController.php::ChapterController.edit | routes/web.php:136 |  |  |
| bookstackapp/bookstack | POST | /books/{bookSlug}/chapter/{chapterSlug}/convert-to-book | app/Entities/Controllers/ChapterController.php::ChapterController.convertToBook | routes/web.php:137 |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/chapter/{chapterSlug}/permissions | app/Permissions/PermissionsController.php::PermissionsController.showForChapter | routes/web.php:138 |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/chapter/{chapterSlug}/export/pdf | app/Exports/Controllers/ChapterExportController.php::ChapterExportController.pdf | routes/web.php:139 |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/chapter/{chapterSlug}/export/html | app/Exports/Controllers/ChapterExportController.php::ChapterExportController.html | routes/web.php:140 |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/chapter/{chapterSlug}/export/markdown | app/Exports/Controllers/ChapterExportController.php::ChapterExportController.markdown | routes/web.php:141 |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/chapter/{chapterSlug}/export/plaintext | app/Exports/Controllers/ChapterExportController.php::ChapterExportController.plainText | routes/web.php:142 |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/chapter/{chapterSlug}/export/zip | app/Exports/Controllers/ChapterExportController.php::ChapterExportController.zip | routes/web.php:143 |  |  |
| bookstackapp/bookstack | PUT | /books/{bookSlug}/chapter/{chapterSlug}/permissions | app/Permissions/PermissionsController.php::PermissionsController.updateForChapter | routes/web.php:144 |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/chapter/{chapterSlug}/references | app/References/ReferenceController.php::ReferenceController.chapter | routes/web.php:145 |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/chapter/{chapterSlug}/delete | app/Entities/Controllers/ChapterController.php::ChapterController.showDelete | routes/web.php:146 |  |  |
| bookstackapp/bookstack | DELETE | /books/{bookSlug}/chapter/{chapterSlug} | app/Entities/Controllers/ChapterController.php::ChapterController.destroy | routes/web.php:147 |  |  |
| bookstackapp/bookstack | GET | /user/{slug} | app/Users/Controllers/UserProfileController.php::UserProfileController.show | routes/web.php:150 |  |  |
| bookstackapp/bookstack | GET | /images/gallery | app/Uploads/Controllers/GalleryImageController.php::GalleryImageController.list | routes/web.php:153 |  |  |
| bookstackapp/bookstack | POST | /images/gallery | app/Uploads/Controllers/GalleryImageController.php::GalleryImageController.create | routes/web.php:154 |  |  |
| bookstackapp/bookstack | GET | /images/drawio | app/Uploads/Controllers/DrawioImageController.php::DrawioImageController.list | routes/web.php:155 |  |  |
| bookstackapp/bookstack | GET | /images/drawio/base64/{id} | app/Uploads/Controllers/DrawioImageController.php::DrawioImageController.getAsBase64 | routes/web.php:156 |  |  |
| bookstackapp/bookstack | POST | /images/drawio | app/Uploads/Controllers/DrawioImageController.php::DrawioImageController.create | routes/web.php:157 |  |  |
| bookstackapp/bookstack | GET | /images/edit/{id} | app/Uploads/Controllers/ImageController.php::ImageController.edit | routes/web.php:158 |  |  |
| bookstackapp/bookstack | PUT | /images/{id}/file | app/Uploads/Controllers/ImageController.php::ImageController.updateFile | routes/web.php:159 |  |  |
| bookstackapp/bookstack | PUT | /images/{id}/rebuild-thumbnails | app/Uploads/Controllers/ImageController.php::ImageController.rebuildThumbnails | routes/web.php:160 |  |  |
| bookstackapp/bookstack | PUT | /images/{id} | app/Uploads/Controllers/ImageController.php::ImageController.update | routes/web.php:161 |  |  |
| bookstackapp/bookstack | DELETE | /images/{id} | app/Uploads/Controllers/ImageController.php::ImageController.destroy | routes/web.php:162 |  |  |
| bookstackapp/bookstack | GET | /attachments/{id} | app/Uploads/Controllers/AttachmentController.php::AttachmentController.get | routes/web.php:165 |  |  |
| bookstackapp/bookstack | POST | /attachments/upload | app/Uploads/Controllers/AttachmentController.php::AttachmentController.upload | routes/web.php:166 |  |  |
| bookstackapp/bookstack | POST | /attachments/upload/{id} | app/Uploads/Controllers/AttachmentController.php::AttachmentController.uploadUpdate | routes/web.php:167 |  |  |
| bookstackapp/bookstack | POST | /attachments/link | app/Uploads/Controllers/AttachmentController.php::AttachmentController.attachLink | routes/web.php:168 |  |  |
| bookstackapp/bookstack | PUT | /attachments/{id} | app/Uploads/Controllers/AttachmentController.php::AttachmentController.update | routes/web.php:169 |  |  |
| bookstackapp/bookstack | GET | /attachments/edit/{id} | app/Uploads/Controllers/AttachmentController.php::AttachmentController.getUpdateForm | routes/web.php:170 |  |  |
| bookstackapp/bookstack | GET | /attachments/get/page/{pageId} | app/Uploads/Controllers/AttachmentController.php::AttachmentController.listForPage | routes/web.php:171 |  |  |
| bookstackapp/bookstack | PUT | /attachments/sort/page/{pageId} | app/Uploads/Controllers/AttachmentController.php::AttachmentController.sortForPage | routes/web.php:172 |  |  |
| bookstackapp/bookstack | DELETE | /attachments/{id} | app/Uploads/Controllers/AttachmentController.php::AttachmentController.delete | routes/web.php:173 |  |  |
| bookstackapp/bookstack | PUT | /ajax/page/{id}/save-draft | app/Entities/Controllers/PageController.php::PageController.saveDraft | routes/web.php:176 |  |  |
| bookstackapp/bookstack | GET | /ajax/page/{id} | app/Entities/Controllers/PageController.php::PageController.getPageAjax | routes/web.php:177 |  |  |
| bookstackapp/bookstack | DELETE | /ajax/page/{id} |  | routes/web.php:178 | PageController has no method ajaxDestroy |  |
| bookstackapp/bookstack | GET | /tags | app/Activity/Controllers/TagController.php::TagController.index | routes/web.php:181 |  |  |
| bookstackapp/bookstack | GET | /ajax/tags/suggest/names | app/Activity/Controllers/TagController.php::TagController.getNameSuggestions | routes/web.php:182 |  |  |
| bookstackapp/bookstack | GET | /ajax/tags/suggest/values | app/Activity/Controllers/TagController.php::TagController.getValueSuggestions | routes/web.php:183 |  |  |
| bookstackapp/bookstack | POST | /comment/{pageId} | app/Activity/Controllers/CommentController.php::CommentController.savePageComment | routes/web.php:186 |  |  |
| bookstackapp/bookstack | PUT | /comment/{id}/archive | app/Activity/Controllers/CommentController.php::CommentController.archive | routes/web.php:187 |  |  |
| bookstackapp/bookstack | PUT | /comment/{id}/unarchive | app/Activity/Controllers/CommentController.php::CommentController.unarchive | routes/web.php:188 |  |  |
| bookstackapp/bookstack | PUT | /comment/{id} | app/Activity/Controllers/CommentController.php::CommentController.update | routes/web.php:189 |  |  |
| bookstackapp/bookstack | DELETE | /comment/{id} | app/Activity/Controllers/CommentController.php::CommentController.destroy | routes/web.php:190 |  |  |
| bookstackapp/bookstack | GET | /link/{id} | app/Entities/Controllers/PageController.php::PageController.redirectFromLink | routes/web.php:193 |  |  |
| bookstackapp/bookstack | GET | /search | app/Search/SearchController.php::SearchController.search | routes/web.php:196 |  |  |
| bookstackapp/bookstack | GET | /search/book/{bookId} | app/Search/SearchController.php::SearchController.searchBook | routes/web.php:197 |  |  |
| bookstackapp/bookstack | GET | /search/chapter/{bookId} | app/Search/SearchController.php::SearchController.searchChapter | routes/web.php:198 |  |  |
| bookstackapp/bookstack | GET | /search/entity/siblings | app/Search/SearchController.php::SearchController.searchSiblings | routes/web.php:199 |  |  |
| bookstackapp/bookstack | GET | /search/entity-selector | app/Search/SearchController.php::SearchController.searchForSelector | routes/web.php:200 |  |  |
| bookstackapp/bookstack | GET | /search/entity-selector-templates | app/Search/SearchController.php::SearchController.templatesForSelector | routes/web.php:201 |  |  |
| bookstackapp/bookstack | GET | /search/suggest | app/Search/SearchController.php::SearchController.searchSuggestions | routes/web.php:202 |  |  |
| bookstackapp/bookstack | GET | /search/users/select | app/Users/Controllers/UserSearchController.php::UserSearchController.forSelect | routes/web.php:205 |  |  |
| bookstackapp/bookstack | GET | /search/users/mention | app/Users/Controllers/UserSearchController.php::UserSearchController.forMentions | routes/web.php:206 |  |  |
| bookstackapp/bookstack | GET | /templates | app/Entities/Controllers/PageTemplateController.php::PageTemplateController.list | routes/web.php:209 |  |  |
| bookstackapp/bookstack | GET | /templates/{templateId} | app/Entities/Controllers/PageTemplateController.php::PageTemplateController.get | routes/web.php:210 |  |  |
| bookstackapp/bookstack | GET | /favourites | app/Activity/Controllers/FavouriteController.php::FavouriteController.index | routes/web.php:213 |  |  |
| bookstackapp/bookstack | POST | /favourites/add | app/Activity/Controllers/FavouriteController.php::FavouriteController.add | routes/web.php:214 |  |  |
| bookstackapp/bookstack | POST | /favourites/remove | app/Activity/Controllers/FavouriteController.php::FavouriteController.remove | routes/web.php:215 |  |  |
| bookstackapp/bookstack | PUT | /watching/update | app/Activity/Controllers/WatchController.php::WatchController.update | routes/web.php:218 |  |  |
| bookstackapp/bookstack | GET | /import | app/Exports/Controllers/ImportController.php::ImportController.start | routes/web.php:221 |  |  |
| bookstackapp/bookstack | POST | /import | app/Exports/Controllers/ImportController.php::ImportController.upload | routes/web.php:222 |  |  |
| bookstackapp/bookstack | GET | /import/{id} | app/Exports/Controllers/ImportController.php::ImportController.show | routes/web.php:223 |  |  |
| bookstackapp/bookstack | POST | /import/{id} | app/Exports/Controllers/ImportController.php::ImportController.run | routes/web.php:224 |  |  |
| bookstackapp/bookstack | DELETE | /import/{id} | app/Exports/Controllers/ImportController.php::ImportController.delete | routes/web.php:225 |  |  |
| bookstackapp/bookstack | GET | / | app/App/HomeController.php::HomeController.index | routes/web.php:228 |  |  |
| bookstackapp/bookstack | GET | /home | app/App/HomeController.php::HomeController.index | routes/web.php:229 |  |  |
| bookstackapp/bookstack | GET | /permissions/form-row/{entityType}/{roleId} | app/Permissions/PermissionsController.php::PermissionsController.formRowForRole | routes/web.php:232 |  |  |
| bookstackapp/bookstack | GET | /settings/maintenance | app/Settings/MaintenanceController.php::MaintenanceController.index | routes/web.php:235 |  |  |
| bookstackapp/bookstack | DELETE | /settings/maintenance/cleanup-images | app/Settings/MaintenanceController.php::MaintenanceController.cleanupImages | routes/web.php:236 |  |  |
| bookstackapp/bookstack | POST | /settings/maintenance/send-test-email | app/Settings/MaintenanceController.php::MaintenanceController.sendTestEmail | routes/web.php:237 |  |  |
| bookstackapp/bookstack | POST | /settings/maintenance/regenerate-references | app/Settings/MaintenanceController.php::MaintenanceController.regenerateReferences | routes/web.php:238 |  |  |
| bookstackapp/bookstack | GET | /settings/recycle-bin | app/Entities/Controllers/RecycleBinController.php::RecycleBinController.index | routes/web.php:241 |  |  |
| bookstackapp/bookstack | POST | /settings/recycle-bin/empty | app/Entities/Controllers/RecycleBinController.php::RecycleBinController.empty | routes/web.php:242 |  |  |
| bookstackapp/bookstack | GET | /settings/recycle-bin/{id}/destroy | app/Entities/Controllers/RecycleBinController.php::RecycleBinController.showDestroy | routes/web.php:243 |  |  |
| bookstackapp/bookstack | DELETE | /settings/recycle-bin/{id} | app/Entities/Controllers/RecycleBinController.php::RecycleBinController.destroy | routes/web.php:244 |  |  |
| bookstackapp/bookstack | GET | /settings/recycle-bin/{id}/restore | app/Entities/Controllers/RecycleBinController.php::RecycleBinController.showRestore | routes/web.php:245 |  |  |
| bookstackapp/bookstack | POST | /settings/recycle-bin/{id}/restore | app/Entities/Controllers/RecycleBinController.php::RecycleBinController.restore | routes/web.php:246 |  |  |
| bookstackapp/bookstack | GET | /settings/audit | app/Activity/Controllers/AuditLogController.php::AuditLogController.index | routes/web.php:249 |  |  |
| bookstackapp/bookstack | GET | /settings/users | app/Users/Controllers/UserController.php::UserController.index | routes/web.php:252 |  |  |
| bookstackapp/bookstack | GET | /settings/users/create | app/Users/Controllers/UserController.php::UserController.create | routes/web.php:253 |  |  |
| bookstackapp/bookstack | GET | /settings/users/{id}/delete | app/Users/Controllers/UserController.php::UserController.delete | routes/web.php:254 |  |  |
| bookstackapp/bookstack | POST | /settings/users/create | app/Users/Controllers/UserController.php::UserController.store | routes/web.php:255 |  |  |
| bookstackapp/bookstack | GET | /settings/users/{id} | app/Users/Controllers/UserController.php::UserController.edit | routes/web.php:256 |  |  |
| bookstackapp/bookstack | PUT | /settings/users/{id} | app/Users/Controllers/UserController.php::UserController.update | routes/web.php:257 |  |  |
| bookstackapp/bookstack | DELETE | /settings/users/{id} | app/Users/Controllers/UserController.php::UserController.destroy | routes/web.php:258 |  |  |
| bookstackapp/bookstack | DELETE | /settings/users/{id}/mfa | app/Users/Controllers/UserController.php::UserController.resetMfa | routes/web.php:259 |  |  |
| bookstackapp/bookstack | GET | /my-account | app/Users/Controllers/UserAccountController.php::UserAccountController.redirect | routes/web.php:262 |  |  |
| bookstackapp/bookstack | GET | /my-account/profile | app/Users/Controllers/UserAccountController.php::UserAccountController.showProfile | routes/web.php:263 |  |  |
| bookstackapp/bookstack | PUT | /my-account/profile | app/Users/Controllers/UserAccountController.php::UserAccountController.updateProfile | routes/web.php:264 |  |  |
| bookstackapp/bookstack | GET | /my-account/shortcuts | app/Users/Controllers/UserAccountController.php::UserAccountController.showShortcuts | routes/web.php:265 |  |  |
| bookstackapp/bookstack | PUT | /my-account/shortcuts | app/Users/Controllers/UserAccountController.php::UserAccountController.updateShortcuts | routes/web.php:266 |  |  |
| bookstackapp/bookstack | GET | /my-account/notifications | app/Users/Controllers/UserAccountController.php::UserAccountController.showNotifications | routes/web.php:267 |  |  |
| bookstackapp/bookstack | PUT | /my-account/notifications | app/Users/Controllers/UserAccountController.php::UserAccountController.updateNotifications | routes/web.php:268 |  |  |
| bookstackapp/bookstack | GET | /my-account/interface | app/Users/Controllers/UserAccountController.php::UserAccountController.showInterface | routes/web.php:269 |  |  |
| bookstackapp/bookstack | PUT | /my-account/interface | app/Users/Controllers/UserAccountController.php::UserAccountController.updateInterface | routes/web.php:270 |  |  |
| bookstackapp/bookstack | GET | /my-account/auth | app/Users/Controllers/UserAccountController.php::UserAccountController.showAuth | routes/web.php:271 |  |  |
| bookstackapp/bookstack | PUT | /my-account/auth/password | app/Users/Controllers/UserAccountController.php::UserAccountController.updatePassword | routes/web.php:272 |  |  |
| bookstackapp/bookstack | GET | /my-account/delete | app/Users/Controllers/UserAccountController.php::UserAccountController.delete | routes/web.php:273 |  |  |
| bookstackapp/bookstack | DELETE | /my-account | app/Users/Controllers/UserAccountController.php::UserAccountController.destroy | routes/web.php:274 |  |  |
| bookstackapp/bookstack | PATCH | /preferences/change-view/{type} | app/Users/Controllers/UserPreferencesController.php::UserPreferencesController.changeView | routes/web.php:277 |  |  |
| bookstackapp/bookstack | PATCH | /preferences/change-sort/{type} | app/Users/Controllers/UserPreferencesController.php::UserPreferencesController.changeSort | routes/web.php:278 |  |  |
| bookstackapp/bookstack | PATCH | /preferences/change-expansion/{type} | app/Users/Controllers/UserPreferencesController.php::UserPreferencesController.changeExpansion | routes/web.php:279 |  |  |
| bookstackapp/bookstack | PATCH | /preferences/toggle-dark-mode | app/Users/Controllers/UserPreferencesController.php::UserPreferencesController.toggleDarkMode | routes/web.php:280 |  |  |
| bookstackapp/bookstack | PATCH | /preferences/update-code-language-favourite | app/Users/Controllers/UserPreferencesController.php::UserPreferencesController.updateCodeLanguageFavourite | routes/web.php:281 |  |  |
| bookstackapp/bookstack | GET | /layouts/{location} | app/View/LayoutController.php::LayoutController.edit | routes/web.php:284 |  |  |
| bookstackapp/bookstack | PUT | /layouts/{location} | app/View/LayoutController.php::LayoutController.update | routes/web.php:285 |  |  |
| bookstackapp/bookstack | PUT | /layouts/{location}/reset | app/View/LayoutController.php::LayoutController.reset | routes/web.php:286 |  |  |
| bookstackapp/bookstack | GET | /api-tokens/{userId}/create | app/Api/UserApiTokenController.php::UserApiTokenController.create | routes/web.php:289 |  |  |
| bookstackapp/bookstack | POST | /api-tokens/{userId}/create | app/Api/UserApiTokenController.php::UserApiTokenController.store | routes/web.php:290 |  |  |
| bookstackapp/bookstack | GET | /api-tokens/{userId}/{tokenId} | app/Api/UserApiTokenController.php::UserApiTokenController.edit | routes/web.php:291 |  |  |
| bookstackapp/bookstack | PUT | /api-tokens/{userId}/{tokenId} | app/Api/UserApiTokenController.php::UserApiTokenController.update | routes/web.php:292 |  |  |
| bookstackapp/bookstack | GET | /api-tokens/{userId}/{tokenId}/delete | app/Api/UserApiTokenController.php::UserApiTokenController.delete | routes/web.php:293 |  |  |
| bookstackapp/bookstack | DELETE | /api-tokens/{userId}/{tokenId} | app/Api/UserApiTokenController.php::UserApiTokenController.destroy | routes/web.php:294 |  |  |
| bookstackapp/bookstack | GET | /settings/roles | app/Users/Controllers/RoleController.php::RoleController.index | routes/web.php:297 |  |  |
| bookstackapp/bookstack | GET | /settings/roles/new | app/Users/Controllers/RoleController.php::RoleController.create | routes/web.php:298 |  |  |
| bookstackapp/bookstack | POST | /settings/roles/new | app/Users/Controllers/RoleController.php::RoleController.store | routes/web.php:299 |  |  |
| bookstackapp/bookstack | GET | /settings/roles/delete/{id} | app/Users/Controllers/RoleController.php::RoleController.showDelete | routes/web.php:300 |  |  |
| bookstackapp/bookstack | DELETE | /settings/roles/delete/{id} | app/Users/Controllers/RoleController.php::RoleController.delete | routes/web.php:301 |  |  |
| bookstackapp/bookstack | GET | /settings/roles/{id} | app/Users/Controllers/RoleController.php::RoleController.edit | routes/web.php:302 |  |  |
| bookstackapp/bookstack | PUT | /settings/roles/{id} | app/Users/Controllers/RoleController.php::RoleController.update | routes/web.php:303 |  |  |
| bookstackapp/bookstack | GET | /settings/webhooks | app/Activity/Controllers/WebhookController.php::WebhookController.index | routes/web.php:306 |  |  |
| bookstackapp/bookstack | GET | /settings/webhooks/create | app/Activity/Controllers/WebhookController.php::WebhookController.create | routes/web.php:307 |  |  |
| bookstackapp/bookstack | POST | /settings/webhooks/create | app/Activity/Controllers/WebhookController.php::WebhookController.store | routes/web.php:308 |  |  |
| bookstackapp/bookstack | GET | /settings/webhooks/{id} | app/Activity/Controllers/WebhookController.php::WebhookController.edit | routes/web.php:309 |  |  |
| bookstackapp/bookstack | PUT | /settings/webhooks/{id} | app/Activity/Controllers/WebhookController.php::WebhookController.update | routes/web.php:310 |  |  |
| bookstackapp/bookstack | GET | /settings/webhooks/{id}/delete | app/Activity/Controllers/WebhookController.php::WebhookController.delete | routes/web.php:311 |  |  |
| bookstackapp/bookstack | DELETE | /settings/webhooks/{id} | app/Activity/Controllers/WebhookController.php::WebhookController.destroy | routes/web.php:312 |  |  |
| bookstackapp/bookstack | GET | /settings/sorting/rules/new | app/Sorting/SortRuleController.php::SortRuleController.create | routes/web.php:315 |  |  |
| bookstackapp/bookstack | POST | /settings/sorting/rules | app/Sorting/SortRuleController.php::SortRuleController.store | routes/web.php:316 |  |  |
| bookstackapp/bookstack | GET | /settings/sorting/rules/{id} | app/Sorting/SortRuleController.php::SortRuleController.edit | routes/web.php:317 |  |  |
| bookstackapp/bookstack | PUT | /settings/sorting/rules/{id} | app/Sorting/SortRuleController.php::SortRuleController.update | routes/web.php:318 |  |  |
| bookstackapp/bookstack | DELETE | /settings/sorting/rules/{id} | app/Sorting/SortRuleController.php::SortRuleController.destroy | routes/web.php:319 |  |  |
| bookstackapp/bookstack | GET | /settings | app/Settings/SettingController.php::SettingController.index | routes/web.php:322 |  |  |
| bookstackapp/bookstack | GET | /settings/{category} | app/Settings/SettingController.php::SettingController.category | routes/web.php:323 |  |  |
| bookstackapp/bookstack | POST | /settings/{category} | app/Settings/SettingController.php::SettingController.update | routes/web.php:324 |  |  |
| bookstackapp/bookstack | GET | /mfa/setup | app/Access/Controllers/MfaController.php::MfaController.setup | routes/web.php:329 |  |  |
| bookstackapp/bookstack | GET | /mfa/totp/generate | app/Access/Controllers/MfaTotpController.php::MfaTotpController.generate | routes/web.php:330 |  |  |
| bookstackapp/bookstack | POST | /mfa/totp/confirm | app/Access/Controllers/MfaTotpController.php::MfaTotpController.confirm | routes/web.php:331 |  |  |
| bookstackapp/bookstack | GET | /mfa/backup_codes/generate | app/Access/Controllers/MfaBackupCodesController.php::MfaBackupCodesController.generate | routes/web.php:332 |  |  |
| bookstackapp/bookstack | POST | /mfa/backup_codes/confirm | app/Access/Controllers/MfaBackupCodesController.php::MfaBackupCodesController.confirm | routes/web.php:333 |  |  |
| bookstackapp/bookstack | GET | /mfa/verify | app/Access/Controllers/MfaController.php::MfaController.verify | routes/web.php:336 |  |  |
| bookstackapp/bookstack | POST | /mfa/totp/verify | app/Access/Controllers/MfaTotpController.php::MfaTotpController.verify | routes/web.php:337 |  |  |
| bookstackapp/bookstack | POST | /mfa/backup_codes/verify | app/Access/Controllers/MfaBackupCodesController.php::MfaBackupCodesController.verify | routes/web.php:338 |  |  |
| bookstackapp/bookstack | DELETE | /mfa/{method}/remove | app/Access/Controllers/MfaController.php::MfaController.remove | routes/web.php:340 |  |  |
| bookstackapp/bookstack | GET | /login/service/{socialDriver} | app/Access/Controllers/SocialController.php::SocialController.login | routes/web.php:343 |  |  |
| bookstackapp/bookstack | GET | /login/service/{socialDriver}/callback | app/Access/Controllers/SocialController.php::SocialController.callback | routes/web.php:344 |  |  |
| bookstackapp/bookstack | POST | /login/service/{socialDriver}/detach | app/Access/Controllers/SocialController.php::SocialController.detach | routes/web.php:345 |  |  |
| bookstackapp/bookstack | GET | /register/service/{socialDriver} | app/Access/Controllers/SocialController.php::SocialController.register | routes/web.php:346 |  |  |
| bookstackapp/bookstack | GET | /login | app/Access/Controllers/LoginController.php::LoginController.getLogin | routes/web.php:349 |  |  |
| bookstackapp/bookstack | POST | /login | app/Access/Controllers/LoginController.php::LoginController.login | routes/web.php:350 |  |  |
| bookstackapp/bookstack | POST | /logout | app/Access/Controllers/LoginController.php::LoginController.logout | routes/web.php:351 |  |  |
| bookstackapp/bookstack | GET | /register | app/Access/Controllers/RegisterController.php::RegisterController.getRegister | routes/web.php:352 |  |  |
| bookstackapp/bookstack | GET | /register/confirm | app/Access/Controllers/ConfirmEmailController.php::ConfirmEmailController.show | routes/web.php:353 |  |  |
| bookstackapp/bookstack | GET | /register/confirm/awaiting | app/Access/Controllers/ConfirmEmailController.php::ConfirmEmailController.showAwaiting | routes/web.php:354 |  |  |
| bookstackapp/bookstack | POST | /register/confirm/resend | app/Access/Controllers/ConfirmEmailController.php::ConfirmEmailController.resend | routes/web.php:355 |  |  |
| bookstackapp/bookstack | GET | /register/confirm/{token} | app/Access/Controllers/ConfirmEmailController.php::ConfirmEmailController.showAcceptForm | routes/web.php:356 |  |  |
| bookstackapp/bookstack | POST | /register/confirm/accept | app/Access/Controllers/ConfirmEmailController.php::ConfirmEmailController.confirm | routes/web.php:357 |  |  |
| bookstackapp/bookstack | POST | /register | app/Access/Controllers/RegisterController.php::RegisterController.postRegister | routes/web.php:358 |  |  |
| bookstackapp/bookstack | POST | /saml2/login | app/Access/Controllers/Saml2Controller.php::Saml2Controller.login | routes/web.php:361 |  |  |
| bookstackapp/bookstack | POST | /saml2/logout | app/Access/Controllers/Saml2Controller.php::Saml2Controller.logout | routes/web.php:362 |  |  |
| bookstackapp/bookstack | GET | /saml2/metadata | app/Access/Controllers/Saml2Controller.php::Saml2Controller.metadata | routes/web.php:363 |  |  |
| bookstackapp/bookstack | GET | /saml2/sls | app/Access/Controllers/Saml2Controller.php::Saml2Controller.sls | routes/web.php:364 |  |  |
| bookstackapp/bookstack | POST | /saml2/acs | app/Access/Controllers/Saml2Controller.php::Saml2Controller.startAcs | routes/web.php:365 |  |  |
| bookstackapp/bookstack | GET | /saml2/acs | app/Access/Controllers/Saml2Controller.php::Saml2Controller.processAcs | routes/web.php:370 |  |  |
| bookstackapp/bookstack | POST | /oidc/login | app/Access/Controllers/OidcController.php::OidcController.login | routes/web.php:373 |  |  |
| bookstackapp/bookstack | GET | /oidc/callback | app/Access/Controllers/OidcController.php::OidcController.callback | routes/web.php:374 |  |  |
| bookstackapp/bookstack | POST | /oidc/logout | app/Access/Controllers/OidcController.php::OidcController.logout | routes/web.php:375 |  |  |
| bookstackapp/bookstack | GET | /register/invite/{token} | app/Access/Controllers/UserInviteController.php::UserInviteController.showSetPassword | routes/web.php:378 |  |  |
| bookstackapp/bookstack | POST | /register/invite/{token} | app/Access/Controllers/UserInviteController.php::UserInviteController.setPassword | routes/web.php:379 |  |  |
| bookstackapp/bookstack | GET | /password/email | app/Access/Controllers/ForgotPasswordController.php::ForgotPasswordController.showLinkRequestForm | routes/web.php:382 |  |  |
| bookstackapp/bookstack | POST | /password/email | app/Access/Controllers/ForgotPasswordController.php::ForgotPasswordController.sendResetLinkEmail | routes/web.php:383 |  |  |
| bookstackapp/bookstack | GET | /password/reset/{token} | app/Access/Controllers/ResetPasswordController.php::ResetPasswordController.showResetForm | routes/web.php:386 |  |  |
| bookstackapp/bookstack | POST | /password/reset | app/Access/Controllers/ResetPasswordController.php::ResetPasswordController.reset | routes/web.php:387 |  |  |
| bookstackapp/bookstack | GET | /help/tinymce | resources/views/help/tinymce.blade.php | routes/web.php:390 |  |  |
| bookstackapp/bookstack | GET | /help/wysiwyg | resources/views/help/wysiwyg.blade.php | routes/web.php:391 |  |  |
| bookstackapp/bookstack | GET | /theme/{theme}/{path} | app/Theming/ThemeController.php::ThemeController.publicFile | routes/web.php:394 |  |  |
| bookstackapp/bookstack | GET | /{fallbackPlaceholder} | app/App/MetaController.php::MetaController.notFound | routes/web.php:397 |  | Route::fallback |
| bookstackapp/bookstack | GET | /api/pages | app/Entities/Controllers/PageApiController.php::PageApiController.list | routes/api.php:25 |  | 'pages' |
| bookstackapp/bookstack | POST | /api/pages | app/Entities/Controllers/PageApiController.php::PageApiController.create | routes/api.php:26 |  | 'pages' |
| bookstackapp/bookstack | GET | /api/pages/{id} | app/Entities/Controllers/PageApiController.php::PageApiController.read | routes/api.php:27 |  | 'pages/{id}' |
| bookstackapp/bookstack | PUT | /api/pages/{id} | app/Entities/Controllers/PageApiController.php::PageApiController.update | routes/api.php:28 |  | 'pages/{id}' |
| bookstackapp/bookstack | DELETE | /api/pages/{id} | app/Entities/Controllers/PageApiController.php::PageApiController.delete | routes/api.php:29 |  | 'pages/{id}' |
| bookstackapp/bookstack | GET | /api/pages/{id}/export/html | app/Exports/Controllers/PageExportApiController.php::PageExportApiController.exportHtml | routes/api.php:30 |  | pages/{id}/export/html |
| bookstackapp/bookstack | GET | /api/pages/{id}/export/pdf | app/Exports/Controllers/PageExportApiController.php::PageExportApiController.exportPdf | routes/api.php:31 |  | pages/{id}/export/pdf |
| bookstackapp/bookstack | GET | /api/pages/{id}/export/plaintext | app/Exports/Controllers/PageExportApiController.php::PageExportApiController.exportPlainText | routes/api.php:32 |  | pages/{id}/export/plaintext |
| bookstackapp/bookstack | GET | /api/pages/{id}/export/markdown | app/Exports/Controllers/PageExportApiController.php::PageExportApiController.exportMarkdown | routes/api.php:33 |  | pages/{id}/export/markdown |
| bookstackapp/bookstack | GET | /api/pages/{id}/export/zip | app/Exports/Controllers/PageExportApiController.php::PageExportApiController.exportZip | routes/api.php:34 |  | pages/{id}/export/zip |
| bookstackapp/bookstack | GET | /api/chapters | app/Entities/Controllers/ChapterApiController.php::ChapterApiController.list | routes/api.php:36 |  | 'chapters' |
| bookstackapp/bookstack | POST | /api/chapters | app/Entities/Controllers/ChapterApiController.php::ChapterApiController.create | routes/api.php:37 |  | 'chapters' |
| bookstackapp/bookstack | GET | /api/chapters/{id} | app/Entities/Controllers/ChapterApiController.php::ChapterApiController.read | routes/api.php:38 |  | 'chapters/{id}' |
| bookstackapp/bookstack | PUT | /api/chapters/{id} | app/Entities/Controllers/ChapterApiController.php::ChapterApiController.update | routes/api.php:39 |  | 'chapters/{id}' |
| bookstackapp/bookstack | DELETE | /api/chapters/{id} | app/Entities/Controllers/ChapterApiController.php::ChapterApiController.delete | routes/api.php:40 |  | 'chapters/{id}' |
| bookstackapp/bookstack | GET | /api/chapters/{id}/export/html | app/Exports/Controllers/ChapterExportApiController.php::ChapterExportApiController.exportHtml | routes/api.php:41 |  | chapters/{id}/export/html |
| bookstackapp/bookstack | GET | /api/chapters/{id}/export/pdf | app/Exports/Controllers/ChapterExportApiController.php::ChapterExportApiController.exportPdf | routes/api.php:42 |  | chapters/{id}/export/pdf |
| bookstackapp/bookstack | GET | /api/chapters/{id}/export/plaintext | app/Exports/Controllers/ChapterExportApiController.php::ChapterExportApiController.exportPlainText | routes/api.php:43 |  | chapters/{id}/export/plaintext |
| bookstackapp/bookstack | GET | /api/chapters/{id}/export/markdown | app/Exports/Controllers/ChapterExportApiController.php::ChapterExportApiController.exportMarkdown | routes/api.php:44 |  | chapters/{id}/export/markdown |
| bookstackapp/bookstack | GET | /api/chapters/{id}/export/zip | app/Exports/Controllers/ChapterExportApiController.php::ChapterExportApiController.exportZip | routes/api.php:45 |  | chapters/{id}/export/zip |
| bookstackapp/bookstack | GET | /api/books | app/Entities/Controllers/BookApiController.php::BookApiController.list | routes/api.php:47 |  | 'books' |
| bookstackapp/bookstack | POST | /api/books | app/Entities/Controllers/BookApiController.php::BookApiController.create | routes/api.php:48 |  | 'books' |
| bookstackapp/bookstack | GET | /api/books/{id} | app/Entities/Controllers/BookApiController.php::BookApiController.read | routes/api.php:49 |  | 'books/{id}' |
| bookstackapp/bookstack | PUT | /api/books/{id} | app/Entities/Controllers/BookApiController.php::BookApiController.update | routes/api.php:50 |  | 'books/{id}' |
| bookstackapp/bookstack | DELETE | /api/books/{id} | app/Entities/Controllers/BookApiController.php::BookApiController.delete | routes/api.php:51 |  | 'books/{id}' |
| bookstackapp/bookstack | GET | /api/books/{id}/export/html | app/Exports/Controllers/BookExportApiController.php::BookExportApiController.exportHtml | routes/api.php:52 |  | books/{id}/export/html |
| bookstackapp/bookstack | GET | /api/books/{id}/export/pdf | app/Exports/Controllers/BookExportApiController.php::BookExportApiController.exportPdf | routes/api.php:53 |  | books/{id}/export/pdf |
| bookstackapp/bookstack | GET | /api/books/{id}/export/plaintext | app/Exports/Controllers/BookExportApiController.php::BookExportApiController.exportPlainText | routes/api.php:54 |  | books/{id}/export/plaintext |
| bookstackapp/bookstack | GET | /api/books/{id}/export/markdown | app/Exports/Controllers/BookExportApiController.php::BookExportApiController.exportMarkdown | routes/api.php:55 |  | books/{id}/export/markdown |
| bookstackapp/bookstack | GET | /api/books/{id}/export/zip | app/Exports/Controllers/BookExportApiController.php::BookExportApiController.exportZip | routes/api.php:56 |  | books/{id}/export/zip |
| bookstackapp/bookstack | GET | /api/shelves | app/Entities/Controllers/BookshelfApiController.php::BookshelfApiController.list | routes/api.php:58 |  | 'shelves' |
| bookstackapp/bookstack | POST | /api/shelves | app/Entities/Controllers/BookshelfApiController.php::BookshelfApiController.create | routes/api.php:59 |  | 'shelves' |
| bookstackapp/bookstack | GET | /api/shelves/{id} | app/Entities/Controllers/BookshelfApiController.php::BookshelfApiController.read | routes/api.php:60 |  | 'shelves/{id}' |
| bookstackapp/bookstack | PUT | /api/shelves/{id} | app/Entities/Controllers/BookshelfApiController.php::BookshelfApiController.update | routes/api.php:61 |  | 'shelves/{id}' |
| bookstackapp/bookstack | DELETE | /api/shelves/{id} | app/Entities/Controllers/BookshelfApiController.php::BookshelfApiController.delete | routes/api.php:62 |  | 'shelves/{id}' |
| bookstackapp/bookstack | GET | /api/attachments | app/Uploads/Controllers/AttachmentApiController.php::AttachmentApiController.list | routes/api.php:66 |  | 'attachments' |
| bookstackapp/bookstack | POST | /api/attachments | app/Uploads/Controllers/AttachmentApiController.php::AttachmentApiController.create | routes/api.php:67 |  | 'attachments' |
| bookstackapp/bookstack | GET | /api/attachments/{id} | app/Uploads/Controllers/AttachmentApiController.php::AttachmentApiController.read | routes/api.php:68 |  | 'attachments/{id}' |
| bookstackapp/bookstack | PUT | /api/attachments/{id} | app/Uploads/Controllers/AttachmentApiController.php::AttachmentApiController.update | routes/api.php:69 |  | 'attachments/{id}' |
| bookstackapp/bookstack | DELETE | /api/attachments/{id} | app/Uploads/Controllers/AttachmentApiController.php::AttachmentApiController.delete | routes/api.php:70 |  | 'attachments/{id}' |
| bookstackapp/bookstack | GET | /api/audit-log | app/Activity/Controllers/AuditLogApiController.php::AuditLogApiController.list | routes/api.php:72 |  | 'audit-log' |
| bookstackapp/bookstack | GET | /api/comments | app/Activity/Controllers/CommentApiController.php::CommentApiController.list | routes/api.php:74 |  | 'comments' |
| bookstackapp/bookstack | POST | /api/comments | app/Activity/Controllers/CommentApiController.php::CommentApiController.create | routes/api.php:75 |  | 'comments' |
| bookstackapp/bookstack | GET | /api/comments/{id} | app/Activity/Controllers/CommentApiController.php::CommentApiController.read | routes/api.php:76 |  | 'comments/{id}' |
| bookstackapp/bookstack | PUT | /api/comments/{id} | app/Activity/Controllers/CommentApiController.php::CommentApiController.update | routes/api.php:77 |  | 'comments/{id}' |
| bookstackapp/bookstack | DELETE | /api/comments/{id} | app/Activity/Controllers/CommentApiController.php::CommentApiController.delete | routes/api.php:78 |  | 'comments/{id}' |
| bookstackapp/bookstack | GET | /api/content-permissions/{contentType}/{contentId} | app/Permissions/ContentPermissionApiController.php::ContentPermissionApiController.read | routes/api.php:80 |  | content-permissions/{contentType}/{contentId} |
| bookstackapp/bookstack | PUT | /api/content-permissions/{contentType}/{contentId} | app/Permissions/ContentPermissionApiController.php::ContentPermissionApiController.update | routes/api.php:81 |  | content-permissions/{contentType}/{contentId} |
| bookstackapp/bookstack | GET | /api/docs.json | app/Api/ApiDocsController.php::ApiDocsController.json | routes/api.php:83 |  | docs.json |
| bookstackapp/bookstack | GET | /api/image-gallery | app/Uploads/Controllers/ImageGalleryApiController.php::ImageGalleryApiController.list | routes/api.php:85 |  | 'image-gallery' |
| bookstackapp/bookstack | POST | /api/image-gallery | app/Uploads/Controllers/ImageGalleryApiController.php::ImageGalleryApiController.create | routes/api.php:86 |  | 'image-gallery' |
| bookstackapp/bookstack | GET | /api/image-gallery/url/data | app/Uploads/Controllers/ImageGalleryApiController.php::ImageGalleryApiController.readDataForUrl | routes/api.php:87 |  | image-gallery/url/data |
| bookstackapp/bookstack | GET | /api/image-gallery/{id} | app/Uploads/Controllers/ImageGalleryApiController.php::ImageGalleryApiController.read | routes/api.php:88 |  | 'image-gallery/{id}' |
| bookstackapp/bookstack | GET | /api/image-gallery/{id}/data | app/Uploads/Controllers/ImageGalleryApiController.php::ImageGalleryApiController.readData | routes/api.php:89 |  | image-gallery/{id}/data |
| bookstackapp/bookstack | PUT | /api/image-gallery/{id} | app/Uploads/Controllers/ImageGalleryApiController.php::ImageGalleryApiController.update | routes/api.php:90 |  | 'image-gallery/{id}' |
| bookstackapp/bookstack | DELETE | /api/image-gallery/{id} | app/Uploads/Controllers/ImageGalleryApiController.php::ImageGalleryApiController.delete | routes/api.php:91 |  | 'image-gallery/{id}' |
| bookstackapp/bookstack | GET | /api/imports | app/Exports/Controllers/ImportApiController.php::ImportApiController.list | routes/api.php:93 |  | 'imports' |
| bookstackapp/bookstack | POST | /api/imports | app/Exports/Controllers/ImportApiController.php::ImportApiController.create | routes/api.php:94 |  | 'imports' |
| bookstackapp/bookstack | GET | /api/imports/{id} | app/Exports/Controllers/ImportApiController.php::ImportApiController.read | routes/api.php:95 |  | 'imports/{id}' |
| bookstackapp/bookstack | POST | /api/imports/{id} | app/Exports/Controllers/ImportApiController.php::ImportApiController.run | routes/api.php:96 |  | 'imports/{id}' |
| bookstackapp/bookstack | DELETE | /api/imports/{id} | app/Exports/Controllers/ImportApiController.php::ImportApiController.delete | routes/api.php:97 |  | 'imports/{id}' |
| bookstackapp/bookstack | GET | /api/recycle-bin | app/Entities/Controllers/RecycleBinApiController.php::RecycleBinApiController.list | routes/api.php:99 |  | 'recycle-bin' |
| bookstackapp/bookstack | PUT | /api/recycle-bin/{deletionId} | app/Entities/Controllers/RecycleBinApiController.php::RecycleBinApiController.restore | routes/api.php:100 |  | recycle-bin/{deletionId} |
| bookstackapp/bookstack | DELETE | /api/recycle-bin/{deletionId} | app/Entities/Controllers/RecycleBinApiController.php::RecycleBinApiController.destroy | routes/api.php:101 |  | recycle-bin/{deletionId} |
| bookstackapp/bookstack | GET | /api/roles | app/Users/Controllers/RoleApiController.php::RoleApiController.list | routes/api.php:103 |  | 'roles' |
| bookstackapp/bookstack | POST | /api/roles | app/Users/Controllers/RoleApiController.php::RoleApiController.create | routes/api.php:104 |  | 'roles' |
| bookstackapp/bookstack | GET | /api/roles/{id} | app/Users/Controllers/RoleApiController.php::RoleApiController.read | routes/api.php:105 |  | 'roles/{id}' |
| bookstackapp/bookstack | PUT | /api/roles/{id} | app/Users/Controllers/RoleApiController.php::RoleApiController.update | routes/api.php:106 |  | 'roles/{id}' |
| bookstackapp/bookstack | DELETE | /api/roles/{id} | app/Users/Controllers/RoleApiController.php::RoleApiController.delete | routes/api.php:107 |  | 'roles/{id}' |
| bookstackapp/bookstack | GET | /api/search | app/Search/SearchApiController.php::SearchApiController.all | routes/api.php:109 |  | 'search' |
| bookstackapp/bookstack | GET | /api/search/book/{id} | app/Search/SearchApiController.php::SearchApiController.book | routes/api.php:110 |  | search/book/{id} |
| bookstackapp/bookstack | GET | /api/search/chapter/{id} | app/Search/SearchApiController.php::SearchApiController.chapter | routes/api.php:111 |  | search/chapter/{id} |
| bookstackapp/bookstack | GET | /api/system | app/App/SystemApiController.php::SystemApiController.read | routes/api.php:113 |  | 'system' |
| bookstackapp/bookstack | GET | /api/tags/names | app/Activity/Controllers/TagApiController.php::TagApiController.listNames | routes/api.php:115 |  | tags/names |
| bookstackapp/bookstack | GET | /api/tags/values-for-name | app/Activity/Controllers/TagApiController.php::TagApiController.listValues | routes/api.php:116 |  | tags/values-for-name |
| bookstackapp/bookstack | GET | /api/users | app/Users/Controllers/UserApiController.php::UserApiController.list | routes/api.php:118 |  | 'users' |
| bookstackapp/bookstack | POST | /api/users | app/Users/Controllers/UserApiController.php::UserApiController.create | routes/api.php:119 |  | 'users' |
| bookstackapp/bookstack | GET | /api/users/{id} | app/Users/Controllers/UserApiController.php::UserApiController.read | routes/api.php:120 |  | 'users/{id}' |
| bookstackapp/bookstack | PUT | /api/users/{id} | app/Users/Controllers/UserApiController.php::UserApiController.update | routes/api.php:121 |  | 'users/{id}' |
| bookstackapp/bookstack | DELETE | /api/users/{id} | app/Users/Controllers/UserApiController.php::UserApiController.delete | routes/api.php:122 |  | 'users/{id}' |

### page

| module | template | title | rendered_by | at | route | also |
| --- | --- | --- | --- | --- | --- | --- |
| bookstackapp/bookstack | resources/views/auth/login.blade.php | Log in | app/Access/Controllers/LoginController.php::LoginController.getLogin | app/Access/Controllers/LoginController.php:54 | /login | resources/views/auth/parts/login-form-{standard, ldap, saml2 or oidc} by AUTH_METHOD |
| bookstackapp/bookstack | resources/views/auth/login-initiate.blade.php | Attempting Login | app/Access/Controllers/LoginController.php::LoginController.getLogin | app/Access/Controllers/LoginController.php:49 | /login | when AUTH_AUTO_INITIATE is on with saml2 or oidc |
| bookstackapp/bookstack | resources/views/auth/register.blade.php | Sign up | app/Access/Controllers/RegisterController.php::RegisterController.getRegister | app/Access/Controllers/RegisterController.php:37 | /register |  |
| bookstackapp/bookstack | resources/views/auth/register-confirm.blade.php |  | app/Access/Controllers/ConfirmEmailController.php::ConfirmEmailController.show | app/Access/Controllers/ConfirmEmailController.php:30 | /register/confirm |  |
| bookstackapp/bookstack | resources/views/auth/register-confirm-awaiting.blade.php | Email Address Not Confirmed | app/Access/Controllers/ConfirmEmailController.php::ConfirmEmailController.showAwaiting | app/Access/Controllers/ConfirmEmailController.php:45 | /register/confirm/awaiting |  |
| bookstackapp/bookstack | resources/views/auth/register-confirm-accept.blade.php | Thanks for confirming! | app/Access/Controllers/ConfirmEmailController.php::ConfirmEmailController.showAcceptForm | app/Access/Controllers/ConfirmEmailController.php:53 | /register/confirm/{token} |  |
| bookstackapp/bookstack | resources/views/auth/invite-set-password.blade.php | Welcome to :appName! | app/Access/Controllers/UserInviteController.php::UserInviteController.showSetPassword | app/Access/Controllers/UserInviteController.php:47 | /register/invite/{token} |  |
| bookstackapp/bookstack | resources/views/auth/passwords/email.blade.php | Reset Password | app/Access/Controllers/ForgotPasswordController.php::ForgotPasswordController.showLinkRequestForm | app/Access/Controllers/ForgotPasswordController.php:24 | /password/email |  |
| bookstackapp/bookstack | resources/views/auth/passwords/reset.blade.php | Reset Password | app/Access/Controllers/ResetPasswordController.php::ResetPasswordController.showResetForm | app/Access/Controllers/ResetPasswordController.php:33 | /password/reset/{token} |  |
| bookstackapp/bookstack | resources/views/mfa/setup.blade.php | Setup Multi-Factor Authentication | app/Access/Controllers/MfaController.php::MfaController.setup | app/Access/Controllers/MfaController.php:26 | /mfa/setup |  |
| bookstackapp/bookstack | resources/views/mfa/totp-generate.blade.php | Mobile App Setup | app/Access/Controllers/MfaTotpController.php::MfaTotpController.generate | app/Access/Controllers/MfaTotpController.php:46 | /mfa/totp/generate |  |
| bookstackapp/bookstack | resources/views/mfa/backup-codes-generate.blade.php | Backup Codes Setup | app/Access/Controllers/MfaBackupCodesController.php::MfaBackupCodesController.generate | app/Access/Controllers/MfaBackupCodesController.php:40 | /mfa/backup_codes/generate |  |
| bookstackapp/bookstack | resources/views/mfa/verify.blade.php | Verify Access | app/Access/Controllers/MfaController.php::MfaController.verify | app/Access/Controllers/MfaController.php:67 | /mfa/verify |  |
| bookstackapp/bookstack | resources/views/home/default.blade.php |  | app/App/HomeController.php::HomeController.index | app/App/HomeController.php:79 | / | /home |
| bookstackapp/bookstack | resources/views/home/shelves.blade.php |  | app/App/HomeController.php::HomeController.index | app/App/HomeController.php:56 | / | when the homepage setting is the shelves |
| bookstackapp/bookstack | resources/views/home/books.blade.php |  | app/App/HomeController.php::HomeController.index | app/App/HomeController.php:65 | / | when the homepage setting is the books |
| bookstackapp/bookstack | resources/views/home/specific-page.blade.php |  | app/App/HomeController.php::HomeController.index | app/App/HomeController.php:76 | / | when the homepage setting is a page |
| bookstackapp/bookstack | resources/views/shelves/index.blade.php | Shelves | app/Entities/Controllers/BookshelfController.php::BookshelfController.index | app/Entities/Controllers/BookshelfController.php:50 | /shelves |  |
| bookstackapp/bookstack | resources/views/shelves/create.blade.php | Create New Shelf | app/Entities/Controllers/BookshelfController.php::BookshelfController.create | app/Entities/Controllers/BookshelfController.php:66 | /create-shelf |  |
| bookstackapp/bookstack | resources/views/shelves/show.blade.php | {shelf name} | app/Entities/Controllers/BookshelfController.php::BookshelfController.show | app/Entities/Controllers/BookshelfController.php:131 | /shelves/{slug} |  |
| bookstackapp/bookstack | resources/views/shelves/edit.blade.php | Edit Shelf :name | app/Entities/Controllers/BookshelfController.php::BookshelfController.edit | app/Entities/Controllers/BookshelfController.php:155 | /shelves/{slug}/edit |  |
| bookstackapp/bookstack | resources/views/shelves/delete.blade.php | Delete Shelf :name | app/Entities/Controllers/BookshelfController.php::BookshelfController.showDelete | app/Entities/Controllers/BookshelfController.php:201 | /shelves/{slug}/delete |  |
| bookstackapp/bookstack | resources/views/shelves/permissions.blade.php | Shelf Permissions | app/Permissions/PermissionsController.php::PermissionsController.showForShelf | app/Permissions/PermissionsController.php:126 | /shelves/{slug}/permissions |  |
| bookstackapp/bookstack | resources/views/shelves/references.blade.php | References | app/References/ReferenceController.php::ReferenceController.shelf | app/References/ReferenceController.php:66 | /shelves/{slug}/references |  |
| bookstackapp/bookstack | resources/views/books/index.blade.php | Books | app/Entities/Controllers/BookController.php::BookController.index | app/Entities/Controllers/BookController.php:57 | /books |  |
| bookstackapp/bookstack | resources/views/books/create.blade.php | Create New Book | app/Entities/Controllers/BookController.php::BookController.create | app/Entities/Controllers/BookController.php:79 | /create-book | /shelves/{shelfSlug}/create-book |
| bookstackapp/bookstack | resources/views/books/show.blade.php | {book name} | app/Entities/Controllers/BookController.php::BookController.show | app/Entities/Controllers/BookController.php:141 | /books/{slug} |  |
| bookstackapp/bookstack | resources/views/books/edit.blade.php | Edit Book :bookName | app/Entities/Controllers/BookController.php::BookController.edit | app/Entities/Controllers/BookController.php:157 | /books/{slug}/edit |  |
| bookstackapp/bookstack | resources/views/books/delete.blade.php | Delete Book :bookName | app/Entities/Controllers/BookController.php::BookController.showDelete | app/Entities/Controllers/BookController.php:200 | /books/{slug}/delete |  |
| bookstackapp/bookstack | resources/views/books/copy.blade.php | Copy Book | app/Entities/Controllers/BookController.php::BookController.showCopy | app/Entities/Controllers/BookController.php:235 | /books/{bookSlug}/copy |  |
| bookstackapp/bookstack | resources/views/books/sort.blade.php | Sort Book :bookName | app/Sorting/BookSortController.php::BookSortController.show | app/Sorting/BookSortController.php:33 | /books/{bookSlug}/sort |  |
| bookstackapp/bookstack | resources/views/books/permissions.blade.php | Book Permissions | app/Permissions/PermissionsController.php::PermissionsController.showForBook | app/Permissions/PermissionsController.php:94 | /books/{bookSlug}/permissions |  |
| bookstackapp/bookstack | resources/views/books/references.blade.php | References | app/References/ReferenceController.php::ReferenceController.book | app/References/ReferenceController.php:52 | /books/{slug}/references |  |
| bookstackapp/bookstack | resources/views/chapters/create.blade.php | Create New Chapter | app/Entities/Controllers/ChapterController.php::ChapterController.create | app/Entities/Controllers/ChapterController.php:44 | /books/{bookSlug}/create-chapter |  |
| bookstackapp/bookstack | resources/views/chapters/show.blade.php | {chapter name} | app/Entities/Controllers/ChapterController.php::ChapterController.show | app/Entities/Controllers/ChapterController.php:95 | /books/{bookSlug}/chapter/{chapterSlug} |  |
| bookstackapp/bookstack | resources/views/chapters/edit.blade.php | Edit Chapter :chapterName | app/Entities/Controllers/ChapterController.php::ChapterController.edit | app/Entities/Controllers/ChapterController.php:116 | /books/{bookSlug}/chapter/{chapterSlug}/edit |  |
| bookstackapp/bookstack | resources/views/chapters/delete.blade.php | Delete Chapter :chapterName | app/Entities/Controllers/ChapterController.php::ChapterController.showDelete | app/Entities/Controllers/ChapterController.php:153 | /books/{bookSlug}/chapter/{chapterSlug}/delete |  |
| bookstackapp/bookstack | resources/views/chapters/move.blade.php | Move Chapter :chapterName | app/Entities/Controllers/ChapterController.php::ChapterController.showMove | app/Entities/Controllers/ChapterController.php:184 | /books/{bookSlug}/chapter/{chapterSlug}/move |  |
| bookstackapp/bookstack | resources/views/chapters/copy.blade.php | Copy Chapter | app/Entities/Controllers/ChapterController.php::ChapterController.showCopy | app/Entities/Controllers/ChapterController.php:230 | /books/{bookSlug}/chapter/{chapterSlug}/copy |  |
| bookstackapp/bookstack | resources/views/chapters/permissions.blade.php | Chapter Permissions | app/Permissions/PermissionsController.php::PermissionsController.showForChapter | app/Permissions/PermissionsController.php:62 | /books/{bookSlug}/chapter/{chapterSlug}/permissions |  |
| bookstackapp/bookstack | resources/views/chapters/references.blade.php | References | app/References/ReferenceController.php::ReferenceController.chapter | app/References/ReferenceController.php:38 | /books/{bookSlug}/chapter/{chapterSlug}/references |  |
| bookstackapp/bookstack | resources/views/pages/guest-create.blade.php | New Page | app/Entities/Controllers/PageController.php::PageController.create | app/Entities/Controllers/PageController.php:65 | /books/{bookSlug}/create-page | for a guest; /books/{bookSlug}/chapter/{chapterSlug}/create-page |
| bookstackapp/bookstack | resources/views/pages/edit.blade.php | Edit Page Draft | app/Entities/Controllers/PageController.php::PageController.editDraft | app/Entities/Controllers/PageController.php:109 | /books/{bookSlug}/draft/{pageId} |  |
| bookstackapp/bookstack | resources/views/pages/edit.blade.php | Editing Page :pageName | app/Entities/Controllers/PageController.php::PageController.edit | app/Entities/Controllers/PageController.php:208 | /books/{bookSlug}/page/{pageSlug}/edit |  |
| bookstackapp/bookstack | resources/views/pages/show.blade.php | {page name} | app/Entities/Controllers/PageController.php::PageController.show | app/Entities/Controllers/PageController.php:162 | /books/{bookSlug}/page/{pageSlug} |  |
| bookstackapp/bookstack | resources/views/pages/delete.blade.php | Delete Page :pageName | app/Entities/Controllers/PageController.php::PageController.showDelete | app/Entities/Controllers/PageController.php:286 | /books/{bookSlug}/page/{pageSlug}/delete |  |
| bookstackapp/bookstack | resources/views/pages/delete.blade.php | Delete Draft Page :pageName | app/Entities/Controllers/PageController.php::PageController.showDeleteDraft | app/Entities/Controllers/PageController.php:311 | /books/{bookSlug}/draft/{pageId}/delete |  |
| bookstackapp/bookstack | resources/views/pages/move.blade.php | Move Page | app/Entities/Controllers/PageController.php::PageController.showMove | app/Entities/Controllers/PageController.php:399 | /books/{bookSlug}/page/{pageSlug}/move |  |
| bookstackapp/bookstack | resources/views/pages/copy.blade.php | Copy Page | app/Entities/Controllers/PageController.php::PageController.showCopy | app/Entities/Controllers/PageController.php:445 | /books/{bookSlug}/page/{pageSlug}/copy |  |
| bookstackapp/bookstack | resources/views/pages/permissions.blade.php | Page Permissions | app/Permissions/PermissionsController.php::PermissionsController.showForPage | app/Permissions/PermissionsController.php:30 | /books/{bookSlug}/page/{pageSlug}/permissions |  |
| bookstackapp/bookstack | resources/views/pages/references.blade.php | References | app/References/ReferenceController.php::ReferenceController.page | app/References/ReferenceController.php:24 | /books/{bookSlug}/page/{pageSlug}/references |  |
| bookstackapp/bookstack | resources/views/pages/revisions.blade.php | Page Revisions for :pageName | app/Entities/Controllers/PageRevisionController.php::PageRevisionController.index | app/Entities/Controllers/PageRevisionController.php:62 | /books/{bookSlug}/page/{pageSlug}/revisions |  |
| bookstackapp/bookstack | resources/views/pages/revision.blade.php | Page Revision for :pageName | app/Entities/Controllers/PageRevisionController.php::PageRevisionController.showByNumber | app/Entities/Controllers/PageRevisionController.php:108 | /books/{bookSlug}/page/{pageSlug}/revision/{revisionNum} | /books/{bookSlug}/page/{pageSlug}/revisions/{revisionId} |
| bookstackapp/bookstack | resources/views/pages/revision.blade.php | Page Revision for :pageName | app/Entities/Controllers/PageRevisionController.php::PageRevisionController.changesByNumber | app/Entities/Controllers/PageRevisionController.php:158 | /books/{bookSlug}/page/{pageSlug}/revision/{revisionNum}/changes | /books/{bookSlug}/page/{pageSlug}/revisions/{revisionId}/changes |
| bookstackapp/bookstack | resources/views/common/detailed-listing-paginated.blade.php | Recently Updated Pages | app/Entities/Controllers/PageController.php::PageController.showRecentlyUpdated | app/Entities/Controllers/PageController.php:380 | /pages/recently-updated |  |
| bookstackapp/bookstack | resources/views/common/detailed-listing-with-more.blade.php | My Favourites | app/Activity/Controllers/FavouriteController.php::FavouriteController.index | app/Activity/Controllers/FavouriteController.php:30 | /favourites |  |
| bookstackapp/bookstack | resources/views/search/all.blade.php | Search for :term | app/Search/SearchController.php::SearchController.search | app/Search/SearchController.php:38 | /search |  |
| bookstackapp/bookstack | resources/views/tags/index.blade.php | Tags | app/Activity/Controllers/TagController.php::TagController.index | app/Activity/Controllers/TagController.php:37 | /tags |  |
| bookstackapp/bookstack | resources/views/exports/import.blade.php | Import | app/Exports/Controllers/ImportController.php::ImportController.start | app/Exports/Controllers/ImportController.php:33 | /import |  |
| bookstackapp/bookstack | resources/views/exports/import-show.blade.php | Continue Import | app/Exports/Controllers/ImportController.php::ImportController.show | app/Exports/Controllers/ImportController.php:68 | /import/{id} |  |
| bookstackapp/bookstack | resources/views/users/profile.blade.php | {user name} | app/Users/Controllers/UserProfileController.php::UserProfileController.show | app/Users/Controllers/UserProfileController.php:35 | /user/{slug} |  |
| bookstackapp/bookstack | resources/views/settings/layouts/edit.blade.php | Edit Layout | app/View/LayoutController.php::LayoutController.edit | app/View/LayoutController.php:32 | /layouts/{location} |  |
| bookstackapp/bookstack | resources/views/users/account/profile.blade.php | Profile Details | app/Users/Controllers/UserAccountController.php::UserAccountController.showProfile | app/Users/Controllers/UserAccountController.php:46 | /my-account/profile |  |
| bookstackapp/bookstack | resources/views/users/account/shortcuts.blade.php | UI Shortcut Preferences | app/Users/Controllers/UserAccountController.php::UserAccountController.showShortcuts | app/Users/Controllers/UserAccountController.php:98 | /my-account/shortcuts |  |
| bookstackapp/bookstack | resources/views/users/account/notifications.blade.php | Notification Preferences | app/Users/Controllers/UserAccountController.php::UserAccountController.showNotifications | app/Users/Controllers/UserAccountController.php:137 | /my-account/notifications |  |
| bookstackapp/bookstack | resources/views/users/account/interface.blade.php | Interface Preferences | app/Users/Controllers/UserAccountController.php::UserAccountController.showInterface | app/Users/Controllers/UserAccountController.php:170 | /my-account/interface |  |
| bookstackapp/bookstack | resources/views/users/account/auth.blade.php | Access & Security | app/Users/Controllers/UserAccountController.php::UserAccountController.showAuth | app/Users/Controllers/UserAccountController.php:203 | /my-account/auth |  |
| bookstackapp/bookstack | resources/views/users/account/delete.blade.php | Delete My Account | app/Users/Controllers/UserAccountController.php::UserAccountController.delete | app/Users/Controllers/UserAccountController.php:242 | /my-account/delete |  |
| bookstackapp/bookstack | resources/views/users/api-tokens/create.blade.php | Create API Token | app/Api/UserApiTokenController.php::UserApiTokenController.create | app/Api/UserApiTokenController.php:28 | /api-tokens/{userId}/create |  |
| bookstackapp/bookstack | resources/views/users/api-tokens/edit.blade.php | API Token | app/Api/UserApiTokenController.php::UserApiTokenController.edit | app/Api/UserApiTokenController.php:82 | /api-tokens/{userId}/{tokenId} |  |
| bookstackapp/bookstack | resources/views/users/api-tokens/delete.blade.php | Delete Token | app/Api/UserApiTokenController.php::UserApiTokenController.delete | app/Api/UserApiTokenController.php:121 | /api-tokens/{userId}/{tokenId}/delete |  |
| bookstackapp/bookstack | resources/views/settings/categories/features.blade.php | Settings: Features & Security | app/Settings/SettingController.php::SettingController.category | app/Settings/SettingController.php:31 | /settings/{category} |  |
| bookstackapp/bookstack | resources/views/settings/categories/customization.blade.php | Settings: Customization | app/Settings/SettingController.php::SettingController.category | app/Settings/SettingController.php:31 | /settings/{category} |  |
| bookstackapp/bookstack | resources/views/settings/categories/registration.blade.php | Settings: Registration | app/Settings/SettingController.php::SettingController.category | app/Settings/SettingController.php:31 | /settings/{category} |  |
| bookstackapp/bookstack | resources/views/settings/categories/sorting.blade.php | Settings: Lists & Sorting | app/Settings/SettingController.php::SettingController.category | app/Settings/SettingController.php:31 | /settings/{category} |  |
| bookstackapp/bookstack | resources/views/settings/maintenance.blade.php | Maintenance | app/Settings/MaintenanceController.php::MaintenanceController.index | app/Settings/MaintenanceController.php:27 | /settings/maintenance |  |
| bookstackapp/bookstack | resources/views/settings/recycle-bin/index.blade.php | Recycle Bin | app/Entities/Controllers/RecycleBinController.php::RecycleBinController.index | app/Entities/Controllers/RecycleBinController.php:40 | /settings/recycle-bin |  |
| bookstackapp/bookstack | resources/views/settings/recycle-bin/restore.blade.php |  | app/Entities/Controllers/RecycleBinController.php::RecycleBinController.showRestore | app/Entities/Controllers/RecycleBinController.php:68 | /settings/recycle-bin/{id}/restore |  |
| bookstackapp/bookstack | resources/views/settings/recycle-bin/destroy.blade.php |  | app/Entities/Controllers/RecycleBinController.php::RecycleBinController.showDestroy | app/Entities/Controllers/RecycleBinController.php:96 | /settings/recycle-bin/{id}/destroy |  |
| bookstackapp/bookstack | resources/views/settings/audit.blade.php | Audit Log | app/Activity/Controllers/AuditLogController.php::AuditLogController.index | app/Activity/Controllers/AuditLogController.php:65 | /settings/audit |  |
| bookstackapp/bookstack | resources/views/users/index.blade.php | Users | app/Users/Controllers/UserController.php::UserController.index | app/Users/Controllers/UserController.php:52 | /settings/users |  |
| bookstackapp/bookstack | resources/views/users/create.blade.php | Add New User | app/Users/Controllers/UserController.php::UserController.create | app/Users/Controllers/UserController.php:68 | /settings/users/create |  |
| bookstackapp/bookstack | resources/views/users/edit.blade.php | User Profile | app/Users/Controllers/UserController.php::UserController.edit | app/Users/Controllers/UserController.php:127 | /settings/users/{id} |  |
| bookstackapp/bookstack | resources/views/users/delete.blade.php | Delete user :userName | app/Users/Controllers/UserController.php::UserController.delete | app/Users/Controllers/UserController.php:192 | /settings/users/{id}/delete |  |
| bookstackapp/bookstack | resources/views/settings/roles/index.blade.php | Roles | app/Users/Controllers/RoleController.php::RoleController.index | app/Users/Controllers/RoleController.php:42 | /settings/roles |  |
| bookstackapp/bookstack | resources/views/settings/roles/create.blade.php | Create New Role | app/Users/Controllers/RoleController.php::RoleController.create | app/Users/Controllers/RoleController.php:67 | /settings/roles/new |  |
| bookstackapp/bookstack | resources/views/settings/roles/edit.blade.php | Edit Role | app/Users/Controllers/RoleController.php::RoleController.edit | app/Users/Controllers/RoleController.php:101 | /settings/roles/{id} |  |
| bookstackapp/bookstack | resources/views/settings/roles/delete.blade.php | Delete Role | app/Users/Controllers/RoleController.php::RoleController.showDelete | app/Users/Controllers/RoleController.php:139 | /settings/roles/delete/{id} |  |
| bookstackapp/bookstack | resources/views/settings/webhooks/index.blade.php | Webhooks | app/Activity/Controllers/WebhookController.php::WebhookController.index | app/Activity/Controllers/WebhookController.php:40 | /settings/webhooks |  |
| bookstackapp/bookstack | resources/views/settings/webhooks/create.blade.php | Create New Webhook | app/Activity/Controllers/WebhookController.php::WebhookController.create | app/Activity/Controllers/WebhookController.php:53 | /settings/webhooks/create |  |
| bookstackapp/bookstack | resources/views/settings/webhooks/edit.blade.php | Edit Webhook | app/Activity/Controllers/WebhookController.php::WebhookController.edit | app/Activity/Controllers/WebhookController.php:91 | /settings/webhooks/{id} |  |
| bookstackapp/bookstack | resources/views/settings/webhooks/delete.blade.php | Delete Webhook | app/Activity/Controllers/WebhookController.php::WebhookController.delete | app/Activity/Controllers/WebhookController.php:129 | /settings/webhooks/{id}/delete |  |
| bookstackapp/bookstack | resources/views/settings/sort-rules/create.blade.php | Create Sort Rule | app/Sorting/SortRuleController.php::SortRuleController.create | app/Sorting/SortRuleController.php:22 | /settings/sorting/rules/new |  |
| bookstackapp/bookstack | resources/views/settings/sort-rules/edit.blade.php | Edit Sort Rule | app/Sorting/SortRuleController.php::SortRuleController.edit | app/Sorting/SortRuleController.php:53 | /settings/sorting/rules/{id} |  |
| bookstackapp/bookstack | resources/views/api-docs/index.blade.php | API Documentation | app/Api/ApiDocsController.php::ApiDocsController.display | app/Api/ApiDocsController.php:28 | /api/docs |  |
| bookstackapp/bookstack | resources/views/api-docs/download.blade.php |  | app/Api/ApiDocsController.php::ApiDocsController.download | app/Api/ApiDocsController.php:62 | /api/docs/download | sent as a file |
| bookstackapp/bookstack | resources/views/help/licenses.blade.php | Licenses | app/App/MetaController.php::MetaController.licenses | app/App/MetaController.php:61 | /licenses |  |
| bookstackapp/bookstack | resources/views/help/tinymce.blade.php |  | routes/web.php:390 | routes/web.php:390 | /help/tinymce |  |
| bookstackapp/bookstack | resources/views/help/wysiwyg.blade.php |  | routes/web.php:391 | routes/web.php:391 | /help/wysiwyg |  |
| bookstackapp/bookstack | resources/views/errors/404.blade.php |  | app/App/MetaController.php::MetaController.notFound | app/App/MetaController.php:32 | /{fallbackPlaceholder} |  |

### action

| label | in | at | does | form | handler |
| --- | --- | --- | --- | --- | --- |
| Log in | resources/views/auth/parts/login-form-standard.blade.php | resources/views/auth/parts/login-form-standard.blade.php:30 | POST /login | resources/views/auth/parts/login-form-standard.blade.php:1 |  |
| Log in | resources/views/auth/parts/login-form-ldap.blade.php | resources/views/auth/parts/login-form-ldap.blade.php:24 | POST /login | resources/views/auth/parts/login-form-ldap.blade.php:1 |  |
| Login with {SAML2_NAME} | resources/views/auth/parts/login-form-saml2.blade.php | resources/views/auth/parts/login-form-saml2.blade.php:5 | POST /saml2/login | resources/views/auth/parts/login-form-saml2.blade.php:1 |  |
| Login with {OIDC_NAME} | resources/views/auth/parts/login-form-oidc.blade.php | resources/views/auth/parts/login-form-oidc.blade.php:5 | POST /oidc/login | resources/views/auth/parts/login-form-oidc.blade.php:1 |  |
| Login with {provider} | resources/views/auth/login.blade.php | resources/views/auth/login.blade.php:20 | GET /login/service/{socialDriver} |  |  |
| Create Account | resources/views/auth/register.blade.php | resources/views/auth/register.blade.php:42 | POST /register | resources/views/auth/register.blade.php:13 |  |
| Sign up with {provider} | resources/views/auth/register.blade.php | resources/views/auth/register.blade.php:52 | GET /register/service/{socialDriver} |  |  |
| Continue | resources/views/auth/register-confirm-accept.blade.php | resources/views/auth/register-confirm-accept.blade.php:19 | POST /register/confirm/accept, submitted at load by the auto-submit component | resources/views/auth/register-confirm-accept.blade.php:16 |  |
| Resend Confirmation Email | resources/views/auth/register-confirm-awaiting.blade.php | resources/views/auth/register-confirm-awaiting.blade.php:19 | POST /register/confirm/resend | resources/views/auth/register-confirm-awaiting.blade.php:16 |  |
| Confirm Password | resources/views/auth/invite-set-password.blade.php | resources/views/auth/invite-set-password.blade.php:19 | POST /register/invite/{token} | resources/views/auth/invite-set-password.blade.php:10 |  |
| Send Reset Link | resources/views/auth/passwords/email.blade.php | resources/views/auth/passwords/email.blade.php:19 | POST /password/email | resources/views/auth/passwords/email.blade.php:10 |  |
| Reset Password | resources/views/auth/passwords/reset.blade.php | resources/views/auth/passwords/reset.blade.php:29 | POST /password/reset | resources/views/auth/passwords/reset.blade.php:9 |  |
| Confirm and Enable | resources/views/mfa/totp-generate.blade.php | resources/views/mfa/totp-generate.blade.php:34 | POST /mfa/totp/confirm | resources/views/mfa/totp-generate.blade.php:22 |  |
| Confirm and Enable | resources/views/mfa/backup-codes-generate.blade.php | resources/views/mfa/backup-codes-generate.blade.php:30 | POST /mfa/backup_codes/confirm | resources/views/mfa/backup-codes-generate.blade.php:26 |  |
| Confirm | resources/views/mfa/parts/setup-method-row.blade.php | resources/views/mfa/parts/setup-method-row.blade.php:22 | DELETE /mfa/{method}/remove | resources/views/mfa/parts/setup-method-row.blade.php:19 |  |
| Confirm | resources/views/mfa/parts/verify-totp.blade.php | resources/views/mfa/parts/verify-totp.blade.php:17 | POST /mfa/totp/verify | resources/views/mfa/parts/verify-totp.blade.php:5 |  |
| Confirm | resources/views/mfa/parts/verify-backup_codes.blade.php | resources/views/mfa/parts/verify-backup_codes.blade.php:16 | POST /mfa/backup_codes/verify | resources/views/mfa/parts/verify-backup_codes.blade.php:5 |  |
| Logout | resources/views/layouts/parts/header-user-menu.blade.php | resources/views/layouts/parts/header-user-menu.blade.php:51 | POST /logout, POST /saml2/logout or POST /oidc/logout by AUTH_METHOD | resources/views/layouts/parts/header-user-menu.blade.php:49 |  |
| Search | resources/views/layouts/parts/header-search.blade.php | resources/views/layouts/parts/header-search.blade.php:2 | GET /search; typing calls GET /search/suggest | resources/views/layouts/parts/header-search.blade.php:1 | resources/js/components/global-search.js:54 |
| Dark Mode / Light Mode | resources/views/common/dark-mode-toggle.blade.php | resources/views/common/dark-mode-toggle.blade.php:8 | PATCH /preferences/toggle-dark-mode | resources/views/common/dark-mode-toggle.blade.php:1 |  |
| Grid or List view | resources/views/entities/view-toggle.blade.php | resources/views/entities/view-toggle.blade.php:8 | PATCH /preferences/change-view/{type} | resources/views/entities/view-toggle.blade.php:2 |  |
| Sort by | resources/views/common/sort.blade.php | resources/views/common/sort.blade.php:32 | PATCH /preferences/change-sort/{type} | resources/views/common/sort.blade.php:7 |  |
| Toggle Details | resources/views/home/parts/expand-toggle.blade.php | resources/views/home/parts/expand-toggle.blade.php:6 | PATCH /preferences/change-expansion/{type} |  | resources/js/components/expand-toggle.js:37 |
| Favourite / Unfavourite | resources/views/entities/favourite-action.blade.php | resources/views/entities/favourite-action.blade.php:8 | POST /favourites/add or POST /favourites/remove | resources/views/entities/favourite-action.blade.php:4 |  |
| Watch | resources/views/entities/watch-action.blade.php | resources/views/entities/watch-action.blade.php:6 | PUT /watching/update | resources/views/entities/watch-action.blade.php:1 |  |
| {watch level} | resources/views/entities/watch-controls.blade.php | resources/views/entities/watch-controls.blade.php:21 | PUT /watching/update | resources/views/entities/watch-controls.blade.php:12 |  |
| Export: .html, .pdf, .txt, .md, .zip | resources/views/entities/export-menu.blade.php | resources/views/entities/export-menu.blade.php:5 | GET .../export/{html, pdf, plaintext, markdown or zip} of the book, chapter or page |  |  |
| Save Shelf | resources/views/shelves/create.blade.php | resources/views/shelves/parts/form.blade.php:89 | POST /shelves | resources/views/shelves/create.blade.php:22 |  |
| Save Shelf | resources/views/shelves/edit.blade.php | resources/views/shelves/parts/form.blade.php:89 | PUT /shelves/{slug} | resources/views/shelves/edit.blade.php:19 |  |
| Confirm | resources/views/shelves/delete.blade.php | resources/views/shelves/delete.blade.php:31 | DELETE /shelves/{slug} | resources/views/shelves/delete.blade.php:26 |  |
| Copy Permissions | resources/views/shelves/permissions.blade.php | resources/views/shelves/permissions.blade.php:28 | POST /shelves/{slug}/copy-permissions | resources/views/shelves/permissions.blade.php:26 |  |
| Save Book | resources/views/books/create.blade.php | resources/views/books/parts/form.blade.php:48 | POST /books or POST /shelves/{shelfSlug}/create-book | resources/views/books/create.blade.php:30 |  |
| Save Book | resources/views/books/edit.blade.php | resources/views/books/parts/form.blade.php:48 | PUT /books/{slug} | resources/views/books/edit.blade.php:19 |  |
| Confirm | resources/views/books/delete.blade.php | resources/views/books/delete.blade.php:26 | DELETE /books/{id} | resources/views/books/delete.blade.php:22 |  |
| Copy Book | resources/views/books/copy.blade.php | resources/views/books/copy.blade.php:33 | POST /books/{bookSlug}/copy | resources/views/books/copy.blade.php:21 |  |
| Convert Book, Confirm | resources/views/books/parts/convert-to-shelf.blade.php | resources/views/books/parts/convert-to-shelf.blade.php:20 | POST /books/{bookSlug}/convert-to-shelf | resources/views/books/parts/convert-to-shelf.blade.php:18 |  |
| Save New Order | resources/views/books/sort.blade.php | resources/views/books/sort.blade.php:67 | PUT /books/{bookSlug}/sort | resources/views/books/sort.blade.php:61 |  |
| Save Chapter | resources/views/chapters/create.blade.php | resources/views/chapters/parts/form.blade.php:32 | POST /books/{bookSlug}/create-chapter | resources/views/chapters/create.blade.php:18 |  |
| Save Chapter | resources/views/chapters/edit.blade.php | resources/views/chapters/parts/form.blade.php:32 | PUT /books/{bookSlug}/chapter/{chapterSlug} | resources/views/chapters/edit.blade.php:20 |  |
| Confirm | resources/views/chapters/delete.blade.php | resources/views/chapters/delete.blade.php:30 | DELETE /books/{bookSlug}/chapter/{chapterSlug} | resources/views/chapters/delete.blade.php:23 |  |
| Move Chapter | resources/views/chapters/move.blade.php | resources/views/chapters/move.blade.php:30 | PUT /books/{bookSlug}/chapter/{chapterSlug}/move | resources/views/chapters/move.blade.php:21 |  |
| Copy Chapter | resources/views/chapters/copy.blade.php | resources/views/chapters/copy.blade.php:43 | POST /books/{bookSlug}/chapter/{chapterSlug}/copy | resources/views/chapters/copy.blade.php:22 |  |
| Convert Chapter, Confirm | resources/views/chapters/parts/convert-to-book.blade.php | resources/views/chapters/parts/convert-to-book.blade.php:21 | POST /books/{bookSlug}/chapter/{chapterSlug}/convert-to-book | resources/views/chapters/parts/convert-to-book.blade.php:19 |  |
| Continue | resources/views/pages/guest-create.blade.php | resources/views/pages/guest-create.blade.php:30 | POST /books/{bookSlug}/create-guest-page or POST /books/{bookSlug}/chapter/{chapterSlug}/create-guest-page | resources/views/pages/guest-create.blade.php:20 |  |
| Save Page | resources/views/pages/edit.blade.php | resources/views/pages/parts/editor-toolbar.blade.php:125 | POST /books/{bookSlug}/draft/{pageId} for a draft, PUT /books/{bookSlug}/page/{pageSlug} otherwise | resources/views/pages/edit.blade.php:8 |  |
| Save Draft | resources/views/pages/parts/editor-toolbar.blade.php | resources/js/components/page-editor.js:88 | PUT /ajax/page/{id}/save-draft, also on a timer |  | resources/js/components/page-editor.js:125 |
| Discard Draft | resources/views/pages/parts/editor-toolbar.blade.php | resources/js/components/page-editor.js:174 | GET /ajax/page/{id} |  | resources/js/components/page-editor.js:174 |
| Delete Draft | resources/views/pages/parts/editor-toolbar.blade.php | resources/js/components/page-editor.js:214 | DELETE /page-user-drafts/{pageId} |  | resources/js/components/page-editor.js:214 |
| Confirm | resources/views/pages/delete.blade.php | resources/views/pages/delete.blade.php:40 | DELETE /books/{bookSlug}/page/{pageSlug} or DELETE /books/{bookSlug}/draft/{pageId} | resources/views/pages/delete.blade.php:35 |  |
| Move Page | resources/views/pages/move.blade.php | resources/views/pages/move.blade.php:30 | PUT /books/{bookSlug}/page/{pageSlug}/move | resources/views/pages/move.blade.php:22 |  |
| Copy Page | resources/views/pages/copy.blade.php | resources/views/pages/copy.blade.php:44 | POST /books/{bookSlug}/page/{pageSlug}/copy | resources/views/pages/copy.blade.php:23 |  |
| Restore | resources/views/pages/parts/revisions-index-row.blade.php | resources/views/pages/parts/revisions-index-row.blade.php:51 | PUT /books/{bookSlug}/page/{pageSlug}/revision/{revisionNum}/restore | resources/views/pages/parts/revisions-index-row.blade.php:48 |  |
| Delete revision | resources/views/pages/parts/revisions-index-row.blade.php | resources/views/pages/parts/revisions-index-row.blade.php:71 | DELETE /books/{bookSlug}/page/{pageSlug}/revision/{revisionNum}/delete | resources/views/pages/parts/revisions-index-row.blade.php:68 |  |
| Save Permissions | resources/views/form/entity-permissions.blade.php | resources/views/form/entity-permissions.blade.php:83 | PUT .../permissions of the shelf, book, chapter or page | resources/views/form/entity-permissions.blade.php:4 |  |
| {role to add} | resources/views/form/entity-permissions.blade.php | resources/js/components/entity-permissions.js:55 | GET /permissions/form-row/{entityType}/{roleId} |  | resources/js/components/entity-permissions.js:55 |
| Save Comment | resources/views/comments/create.blade.php | resources/views/comments/create.blade.php:36 | POST /comment/{pageId} |  | resources/js/components/page-comments.ts:124 |
| Save Comment (edit) | resources/views/comments/comment.blade.php | resources/views/comments/comment.blade.php:112 | PUT /comment/{id} |  | resources/js/components/page-comment.ts:126 |
| Archive / Un-Archive | resources/views/comments/comment.blade.php | resources/views/comments/comment.blade.php:43 | PUT /comment/{id}/archive or PUT /comment/{id}/unarchive |  | resources/js/components/page-comment.ts:163 |
| Delete comment | resources/views/comments/comment.blade.php | resources/js/components/page-comment.ts:143 | DELETE /comment/{id} |  | resources/js/components/page-comment.ts:143 |
| Upload image | resources/views/pages/parts/image-manager.blade.php | resources/views/pages/parts/image-manager.blade.php:7 | POST /images/gallery |  | resources/js/components/dropzone.js:176 |
| Search images | resources/views/pages/parts/image-manager.blade.php | resources/views/pages/parts/image-manager.blade.php:72 | GET /images/gallery or GET /images/drawio |  | resources/js/components/image-manager.js:177 |
| Replace Image | resources/views/pages/parts/image-manager-form.blade.php | resources/views/pages/parts/image-manager-form.blade.php:2 | PUT /images/{id}/file |  | resources/js/components/dropzone.js:176 |
| Save (image name) | resources/views/pages/parts/image-manager-form.blade.php | resources/views/pages/parts/image-manager-form.blade.php:63 | PUT /images/{id} |  | resources/js/components/ajax-form.js:64 |
| Delete image | resources/views/pages/parts/image-manager-form.blade.php | resources/views/pages/parts/image-manager-form.blade.php:89 | DELETE /images/{id} |  | resources/js/components/ajax-form.js:64 |
| Regenerate Size Variations | resources/views/pages/parts/image-manager-form.blade.php | resources/js/components/image-manager.js:294 | PUT /images/{id}/rebuild-thumbnails |  | resources/js/components/image-manager.js:294 |
| Insert or edit drawing | resources/js/wysiwyg/utils/diagrams.ts | resources/js/wysiwyg/utils/diagrams.ts:66 | opens the diagrams.net frame, then POST /images/drawio |  | resources/js/services/drawio.ts:114 |
| Upload attachment | resources/views/attachments/manager.blade.php | resources/views/attachments/manager.blade.php:10 | POST /attachments/upload |  | resources/js/components/dropzone.js:176 |
| Attach | resources/views/attachments/manager-link-form.blade.php | resources/views/attachments/manager-link-form.blade.php:28 | POST /attachments/link |  | resources/js/components/ajax-form.js:64 |
| Save (attachment) | resources/views/attachments/manager-edit-form.blade.php | resources/views/attachments/manager-edit-form.blade.php:2 | PUT /attachments/{id} |  | resources/js/components/ajax-form.js:64 |
| Delete attachment | resources/views/attachments/manager-list.blade.php | resources/views/attachments/manager-list.blade.php:5 | DELETE /attachments/{id} |  | resources/js/components/ajax-delete-row.ts:22 |
| {template} | resources/views/pages/parts/template-manager-list.blade.php | resources/js/components/template-manager.js:67 | GET /templates/{templateId} |  | resources/js/components/template-manager.js:68 |
| Validate Import | resources/views/exports/import.blade.php | resources/views/exports/import.blade.php:37 | POST /import | resources/views/exports/import.blade.php:9 |  |
| Run Import | resources/views/exports/import-show.blade.php | resources/views/exports/import-show.blade.php:75 | POST /import/{id} | resources/views/exports/import-show.blade.php:40 |  |
| Delete, Confirm (import) | resources/views/exports/import-show.blade.php | resources/views/exports/import-show.blade.php:72 | DELETE /import/{id} | resources/views/exports/import-show.blade.php:81 |  |
| Update Search | resources/views/search/all.blade.php | resources/views/search/all.blade.php:68 | GET /search | resources/views/search/all.blade.php:14 |  |
| Search in this book or chapter | resources/views/entities/search-form.blade.php | resources/views/entities/search-form.blade.php:8 | GET /search/book/{bookId} or GET /search/chapter/{bookId} |  | resources/js/components/entity-search.js:43 |
| Clear Filter (tags) | resources/views/tags/index.blade.php | resources/views/tags/index.blade.php:33 | GET /tags | resources/views/tags/index.blade.php:31 |  |
| Save Layout | resources/views/settings/layouts/edit.blade.php | resources/views/settings/layouts/edit.blade.php:56 | PUT /layouts/{location} | resources/views/settings/layouts/edit.blade.php:35 |  |
| Reset to Default | resources/views/settings/layouts/edit.blade.php | resources/views/settings/layouts/edit.blade.php:55 | PUT /layouts/{location}/reset | resources/views/settings/layouts/edit.blade.php:60 |  |
| Save (profile) | resources/views/users/account/profile.blade.php | resources/views/users/account/profile.blade.php:72 | PUT /my-account/profile | resources/views/users/account/profile.blade.php:6 |  |
| Update (password) | resources/views/users/account/auth.blade.php | resources/views/users/account/auth.blade.php:34 | PUT /my-account/auth/password | resources/views/users/account/auth.blade.php:7 |  |
| Disconnect Account | resources/views/users/account/auth.blade.php | resources/views/users/account/auth.blade.php:73 | POST /login/service/{socialDriver}/detach | resources/views/users/account/auth.blade.php:71 |  |
| Connect Account | resources/views/users/account/auth.blade.php | resources/views/users/account/auth.blade.php:77 | GET /login/service/{socialDriver} |  |  |
| Save (interface) | resources/views/users/account/interface.blade.php | resources/views/users/account/interface.blade.php:18 | PUT /my-account/interface | resources/views/users/account/interface.blade.php:5 |  |
| Save Shortcuts | resources/views/users/account/shortcuts.blade.php | resources/views/users/account/shortcuts.blade.php:66 | PUT /my-account/shortcuts | resources/views/users/account/shortcuts.blade.php:5 |  |
| Save Preferences | resources/views/users/account/notifications.blade.php | resources/views/users/account/notifications.blade.php:47 | PUT /my-account/notifications | resources/views/users/account/notifications.blade.php:5 |  |
| Confirm (delete my account) | resources/views/users/account/delete.blade.php | resources/views/users/account/delete.blade.php:36 | DELETE /my-account | resources/views/users/account/delete.blade.php:6 |  |
| Save (new API token) | resources/views/users/api-tokens/create.blade.php | resources/views/users/api-tokens/create.blade.php:25 | POST /api-tokens/{userId}/create | resources/views/users/api-tokens/create.blade.php:10 |  |
| Save (API token) | resources/views/users/api-tokens/edit.blade.php | resources/views/users/api-tokens/edit.blade.php:57 | PUT /api-tokens/{userId}/{tokenId} | resources/views/users/api-tokens/edit.blade.php:10 |  |
| Confirm (delete API token) | resources/views/users/api-tokens/delete.blade.php | resources/views/users/api-tokens/delete.blade.php:19 | DELETE /api-tokens/{userId}/{tokenId} | resources/views/users/api-tokens/delete.blade.php:14 |  |
| Save Settings (features) | resources/views/settings/categories/features.blade.php | resources/views/settings/categories/features.blade.php:63 | POST /settings/{category} | resources/views/settings/categories/features.blade.php:5 |  |
| Save Settings (customization) | resources/views/settings/categories/customization.blade.php | resources/views/settings/categories/customization.blade.php:171 | POST /settings/{category} | resources/views/settings/categories/customization.blade.php:5 |  |
| Save Settings (registration) | resources/views/settings/categories/registration.blade.php | resources/views/settings/categories/registration.blade.php:74 | POST /settings/{category} | resources/views/settings/categories/registration.blade.php:5 |  |
| Save Settings (sorting) | resources/views/settings/categories/sorting.blade.php | resources/views/settings/categories/sorting.blade.php:66 | POST /settings/{category} | resources/views/settings/categories/sorting.blade.php:9 |  |
| Run Cleanup | resources/views/settings/maintenance.blade.php | resources/views/settings/maintenance.blade.php:51 | DELETE /settings/maintenance/cleanup-images | resources/views/settings/maintenance.blade.php:34 |  |
| Send test email | resources/views/settings/maintenance.blade.php | resources/views/settings/maintenance.blade.php:66 | POST /settings/maintenance/send-test-email | resources/views/settings/maintenance.blade.php:64 |  |
| Regenerate References | resources/views/settings/maintenance.blade.php | resources/views/settings/maintenance.blade.php:82 | POST /settings/maintenance/regenerate-references | resources/views/settings/maintenance.blade.php:80 |  |
| Empty Recycle Bin, Confirm | resources/views/settings/recycle-bin/index.blade.php | resources/views/settings/recycle-bin/index.blade.php:25 | POST /settings/recycle-bin/empty | resources/views/settings/recycle-bin/index.blade.php:23 |  |
| Confirm Deletion | resources/views/settings/recycle-bin/destroy.blade.php | resources/views/settings/recycle-bin/destroy.blade.php:15 | DELETE /settings/recycle-bin/{id} | resources/views/settings/recycle-bin/destroy.blade.php:11 |  |
| Restore | resources/views/settings/recycle-bin/restore.blade.php | resources/views/settings/recycle-bin/restore.blade.php:14 | POST /settings/recycle-bin/{id}/restore | resources/views/settings/recycle-bin/restore.blade.php:11 |  |
| Audit log filter | resources/views/settings/audit.blade.php | resources/views/settings/audit.blade.php:65 | GET /settings/audit | resources/views/settings/audit.blade.php:12 |  |
| Save (new user) | resources/views/users/create.blade.php | resources/views/users/create.blade.php:22 | POST /settings/users/create | resources/views/users/create.blade.php:12 |  |
| Save (user) | resources/views/users/edit.blade.php | resources/views/users/edit.blade.php:49 | PUT /settings/users/{id} | resources/views/users/edit.blade.php:10 |  |
| Reset Multi-Factor Authentication Methods | resources/views/users/edit.blade.php | resources/views/users/edit.blade.php:97 | DELETE /settings/users/{id}/mfa | resources/views/users/edit.blade.php:82 |  |
| Confirm (delete user) | resources/views/users/delete.blade.php | resources/views/users/delete.blade.php:35 | DELETE /settings/users/{id} | resources/views/users/delete.blade.php:8 |  |
| Save Role (new) | resources/views/settings/roles/create.blade.php | resources/views/settings/roles/create.blade.php:19 | POST /settings/roles/new | resources/views/settings/roles/create.blade.php:12 |  |
| Save Role | resources/views/settings/roles/edit.blade.php | resources/views/settings/roles/edit.blade.php:21 | PUT /settings/roles/{id} | resources/views/settings/roles/edit.blade.php:11 |  |
| Confirm (delete role) | resources/views/settings/roles/delete.blade.php | resources/views/settings/roles/delete.blade.php:33 | DELETE /settings/roles/delete/{id} | resources/views/settings/roles/delete.blade.php:13 |  |
| Save Webhook (new) | resources/views/settings/webhooks/create.blade.php | resources/views/settings/webhooks/create.blade.php:18 | POST /settings/webhooks/create | resources/views/settings/webhooks/create.blade.php:12 |  |
| Save Webhook | resources/views/settings/webhooks/edit.blade.php | resources/views/settings/webhooks/edit.blade.php:51 | PUT /settings/webhooks/{id} | resources/views/settings/webhooks/edit.blade.php:43 |  |
| Confirm (delete webhook) | resources/views/settings/webhooks/delete.blade.php | resources/views/settings/webhooks/delete.blade.php:27 | DELETE /settings/webhooks/{id} | resources/views/settings/webhooks/delete.blade.php:14 |  |
| Save (new sort rule) | resources/views/settings/sort-rules/create.blade.php | resources/views/settings/sort-rules/create.blade.php:18 | POST /settings/sorting/rules | resources/views/settings/sort-rules/create.blade.php:12 |  |
| Save (sort rule) | resources/views/settings/sort-rules/edit.blade.php | resources/views/settings/sort-rules/edit.blade.php:20 | PUT /settings/sorting/rules/{id} | resources/views/settings/sort-rules/edit.blade.php:12 |  |
| Delete (sort rule) | resources/views/settings/sort-rules/edit.blade.php | resources/views/settings/sort-rules/edit.blade.php:46 | DELETE /settings/sorting/rules/{id} | resources/views/settings/sort-rules/edit.blade.php:37 |  |

### main

| module | symbol | how |
| --- | --- | --- |
| bookstackapp/bookstack | public/index.php | every web request, through Apache |
| bookstackapp/bookstack | artisan | php artisan, the console commands |
| bookstackapp/bookstack | bookstack-system-cli | a built PHP archive run by itself |
| bookstackapp/bookstack | resources/js/app.ts | the bundle app.js of every page |
| bookstackapp/bookstack | resources/js/code/index.mjs | the bundle code.js, loaded on demand |
| bookstackapp/bookstack | resources/js/code/legacy-modes.mjs | the bundle legacy-modes.js, loaded on demand |
| bookstackapp/bookstack | resources/js/markdown/index.mts | the bundle markdown.js, loaded by the Markdown editor |
| bookstackapp/bookstack | resources/js/wysiwyg/index.ts | the bundle wysiwyg.js, loaded by the WYSIWYG editor and the comments |
| bookstackapp/bookstack | dev/build/esbuild.mjs | node, the build and its watch |

### command

| name | module | symbol | at |
| --- | --- | --- | --- |
| bookstack:assign-sort-rule | bookstackapp/bookstack | app/Console/Commands/AssignSortRuleCommand.php::AssignSortRuleCommand.handle | app/Console/Commands/AssignSortRuleCommand.php:17 |
| bookstack:cleanup-images | bookstackapp/bookstack | app/Console/Commands/CleanupImagesCommand.php::CleanupImagesCommand.handle | app/Console/Commands/CleanupImagesCommand.php:16 |
| bookstack:clear-activity | bookstackapp/bookstack | app/Console/Commands/ClearActivityCommand.php::ClearActivityCommand.handle | app/Console/Commands/ClearActivityCommand.php:15 |
| bookstack:clear-revisions | bookstackapp/bookstack | app/Console/Commands/ClearRevisionsCommand.php::ClearRevisionsCommand.handle | app/Console/Commands/ClearRevisionsCommand.php:16 |
| bookstack:clear-views | bookstackapp/bookstack | app/Console/Commands/ClearViewsCommand.php::ClearViewsCommand.handle | app/Console/Commands/ClearViewsCommand.php:15 |
| bookstack:copy-shelf-permissions | bookstackapp/bookstack | app/Console/Commands/CopyShelfPermissionsCommand.php::CopyShelfPermissionsCommand.handle | app/Console/Commands/CopyShelfPermissionsCommand.php:16 |
| bookstack:create-admin | bookstackapp/bookstack | app/Console/Commands/CreateAdminCommand.php::CreateAdminCommand.handle | app/Console/Commands/CreateAdminCommand.php:19 |
| bookstack:delete-users | bookstackapp/bookstack | app/Console/Commands/DeleteUsersCommand.php::DeleteUsersCommand.handle | app/Console/Commands/DeleteUsersCommand.php:16 |
| bookstack:install-module | bookstackapp/bookstack | app/Console/Commands/InstallModuleCommand.php::InstallModuleCommand.handle | app/Console/Commands/InstallModuleCommand.php:22 |
| bookstack:refresh-avatar | bookstackapp/bookstack | app/Console/Commands/RefreshAvatarCommand.php::RefreshAvatarCommand.handle | app/Console/Commands/RefreshAvatarCommand.php:19 |
| bookstack:regenerate-permissions | bookstackapp/bookstack | app/Console/Commands/RegeneratePermissionsCommand.php::RegeneratePermissionsCommand.handle | app/Console/Commands/RegeneratePermissionsCommand.php:16 |
| bookstack:regenerate-references | bookstackapp/bookstack | app/Console/Commands/RegenerateReferencesCommand.php::RegenerateReferencesCommand.handle | app/Console/Commands/RegenerateReferencesCommand.php:16 |
| bookstack:regenerate-search | bookstackapp/bookstack | app/Console/Commands/RegenerateSearchCommand.php::RegenerateSearchCommand.handle | app/Console/Commands/RegenerateSearchCommand.php:17 |
| bookstack:reset-mfa | bookstackapp/bookstack | app/Console/Commands/ResetMfaCommand.php::ResetMfaCommand.handle | app/Console/Commands/ResetMfaCommand.php:17 |
| bookstack:update-url | bookstackapp/bookstack | app/Console/Commands/UpdateUrlCommand.php::UpdateUrlCommand.handle | app/Console/Commands/UpdateUrlCommand.php:15 |
| bookstack:db-utf8mb4 | bookstackapp/bookstack | app/Console/Commands/UpgradeDatabaseEncodingCommand.php::UpgradeDatabaseEncodingCommand.handle | app/Console/Commands/UpgradeDatabaseEncodingCommand.php:15 |

### job

| module | symbol | at | how |
| --- | --- | --- | --- |
| bookstackapp/bookstack | app/Activity/DispatchWebhookJob.php::DispatchWebhookJob.handle | app/Activity/DispatchWebhookJob.php:20 | queued by ActivityLogger.dispatchWebhooks, on the connection of QUEUE_CONNECTION (sync by default) |
| bookstackapp/bookstack | app/App/MailNotification.php::MailNotification | app/App/MailNotification.php:12 | every e-mail notification is queued, on the same connection |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| bookstackapp/bookstack | app/Http/Kernel.php::middleware | app/Http/Kernel.php:15 | on every request: maintenance mode, body size, trimming, proxies, response caching |
| bookstackapp/bookstack | app/Http/Kernel.php::web | app/Http/Kernel.php:29 | on the website's routes: content security policy, cookies, session, forgery check, e-mail confirmation, theme actions, language |
| bookstackapp/bookstack | app/Http/Kernel.php::api | app/Http/Kernel.php:41 | on the API's routes: content security policy, throttling, cookies, optional session, API access, e-mail confirmation |
| bookstackapp/bookstack | app/Http/Middleware/Authenticate.php::Authenticate.handle | app/Http/Kernel.php:57 | on the routes in the auth group of routes/web.php |
| bookstackapp/bookstack | app/Http/Middleware/RedirectIfAuthenticated.php::RedirectIfAuthenticated.handle | app/Http/Kernel.php:59 | on the guest routes |
| bookstackapp/bookstack | app/Http/Middleware/AuthenticatedOrPendingMfa.php::AuthenticatedOrPendingMfa.handle | app/Http/Kernel.php:62 | on the multi-factor setup routes |
| bookstackapp/bookstack | app/Http/Middleware/CheckGuard.php::CheckGuard.handle | app/Http/Kernel.php:61 | on the routes of one sign-in method, where a controller asks for it |
| bookstackapp/bookstack | app/App/Providers/ThemeServiceProvider.php::ThemeServiceProvider.boot | app/App/Providers/ThemeServiceProvider.php:26 | at the start of the application: loads the active theme, its modules and listeners |
| bookstackapp/bookstack | app/App/Providers/EventServiceProvider.php::EventServiceProvider | app/App/Providers/EventServiceProvider.php:21 | when Socialite is asked for a driver: registers Azure, Okta, GitLab, Twitch and Discord |
| bookstackapp/bookstack | app/App/Providers/RouteServiceProvider.php::RouteServiceProvider.mapWebRoutes | app/App/Providers/RouteServiceProvider.php:50 | after routes/web.php: the theme event that lets a theme add routes |

### scheduled

| module | what | at | every | runs_in |
| --- | --- | --- | --- | --- |
|  | Crowdin Action | .forgejo/workflows/sync-translations.yml:9 | 30 4 * * * | Forgejo Actions |

### event

| what | at | runs_in |
| --- | --- | --- |
| test-php, on a push or pull request that touches PHP or composer files, or by hand | .forgejo/workflows/test-php.yml:3 | Forgejo Actions |
| test-migrations, on a push or pull request that touches PHP or composer files, or by hand | .forgejo/workflows/test-migrations.yml:3 | Forgejo Actions |
| test-js, on a push or pull request that touches JavaScript, TypeScript or JSON files, or by hand | .forgejo/workflows/test-js.yml:3 | Forgejo Actions |
| lint-js, on a push or pull request that touches JavaScript or JSON files, or by hand | .forgejo/workflows/lint-js.yml:3 | Forgejo Actions |
| lint-php, on a push or pull request that touches PHP files, or by hand | .forgejo/workflows/lint-php.yml:3 | Forgejo Actions |
| analyse-php, on a push or pull request that touches PHP files, or by hand | .forgejo/workflows/analyse-php.yml:3 | Forgejo Actions |
| Crowdin Action, on a push to development that touches lang, every day, or by hand | .forgejo/workflows/sync-translations.yml:3 | Forgejo Actions |
| update-snyk, on a push to development or release that touches the manifests, or by hand | .forgejo/workflows/update-snyk.yml:3 | Forgejo Actions |

### test

| module | at | runner | files |
| --- | --- | --- | --- |
| bookstackapp/bookstack | tests/DebugViewTest.php | phpunit |  |
| bookstackapp/bookstack | tests/ErrorTest.php | phpunit |  |
| bookstackapp/bookstack | tests/FavouriteTest.php | phpunit |  |
| bookstackapp/bookstack | tests/HomepageTest.php | phpunit |  |
| bookstackapp/bookstack | tests/LanguageTest.php | phpunit |  |
| bookstackapp/bookstack | tests/PublicActionTest.php | phpunit |  |
| bookstackapp/bookstack | tests/SecurityHeaderTest.php | phpunit |  |
| bookstackapp/bookstack | tests/SessionTest.php | phpunit |  |
| bookstackapp/bookstack | tests/StatusTest.php | phpunit |  |
| bookstackapp/bookstack | tests/UrlTest.php | phpunit |  |
| bookstackapp/bookstack | tests/Activity | phpunit | 11 |
| bookstackapp/bookstack | tests/Api | phpunit | 20 |
| bookstackapp/bookstack | tests/Auth | phpunit | 12 |
| bookstackapp/bookstack | tests/Commands | phpunit | 16 |
| bookstackapp/bookstack | tests/Entity | phpunit | 18 |
| bookstackapp/bookstack | tests/Exports | phpunit | 9 |
| bookstackapp/bookstack | tests/Meta | phpunit | 6 |
| bookstackapp/bookstack | tests/Permissions | phpunit | 6 |
| bookstackapp/bookstack | tests/References | phpunit | 2 |
| bookstackapp/bookstack | tests/Search | phpunit | 4 |
| bookstackapp/bookstack | tests/Settings | phpunit | 7 |
| bookstackapp/bookstack | tests/Sorting | phpunit | 3 |
| bookstackapp/bookstack | tests/Theme | phpunit | 4 |
| bookstackapp/bookstack | tests/Unit | phpunit | 5 |
| bookstackapp/bookstack | tests/Uploads | phpunit | 5 |
| bookstackapp/bookstack | tests/User | phpunit | 8 |
| bookstackapp/bookstack | tests/Util | phpunit | 5 |
| bookstackapp/bookstack | tests/View | phpunit | 3 |
| bookstackapp/bookstack | resources/js/services/__tests__/translations.test.ts | jest |  |
| bookstackapp/bookstack | resources/js/wysiwyg/api/__tests__ | jest | 2 |
| bookstackapp/bookstack | resources/js/wysiwyg/services/__tests__ | jest | 4 |
| bookstackapp/bookstack | resources/js/wysiwyg/utils/__tests__ | jest | 2 |
| bookstackapp/bookstack | resources/js/wysiwyg/lexical | jest | 41 |

## 10. Routes and their callers

| module | method | path | from | caller | handler | also | built_at |
| --- | --- | --- | --- | --- | --- | --- | --- |
| bookstackapp/bookstack | POST | /login |  | resources/views/auth/parts/login-form-standard.blade.php:1 | app/Access/Controllers/LoginController.php::LoginController.login |  |  |
| bookstackapp/bookstack | POST | /login |  | resources/views/auth/parts/login-form-ldap.blade.php:1 | app/Access/Controllers/LoginController.php::LoginController.login |  |  |
| bookstackapp/bookstack | POST | /saml2/login |  | resources/views/auth/parts/login-form-saml2.blade.php:1 | app/Access/Controllers/Saml2Controller.php::Saml2Controller.login |  |  |
| bookstackapp/bookstack | POST | /oidc/login |  | resources/views/auth/parts/login-form-oidc.blade.php:1 | app/Access/Controllers/OidcController.php::OidcController.login |  |  |
| bookstackapp/bookstack | GET | /login/service/{socialDriver} |  | resources/views/auth/login.blade.php:20 | app/Access/Controllers/SocialController.php::SocialController.login |  |  |
| bookstackapp/bookstack | GET | /login/service/{socialDriver} |  | resources/views/users/account/auth.blade.php:77 | app/Access/Controllers/SocialController.php::SocialController.login |  |  |
| bookstackapp/bookstack | POST | /login/service/{socialDriver}/detach |  | resources/views/users/account/auth.blade.php:71 | app/Access/Controllers/SocialController.php::SocialController.detach |  |  |
| bookstackapp/bookstack | GET | /register/service/{socialDriver} |  | resources/views/auth/register.blade.php:52 | app/Access/Controllers/SocialController.php::SocialController.register |  |  |
| bookstackapp/bookstack | POST | /register |  | resources/views/auth/register.blade.php:13 | app/Access/Controllers/RegisterController.php::RegisterController.postRegister |  |  |
| bookstackapp/bookstack | POST | /register/confirm/accept |  | resources/views/auth/register-confirm-accept.blade.php:16 | app/Access/Controllers/ConfirmEmailController.php::ConfirmEmailController.confirm |  |  |
| bookstackapp/bookstack | POST | /register/confirm/resend |  | resources/views/auth/register-confirm-awaiting.blade.php:16 | app/Access/Controllers/ConfirmEmailController.php::ConfirmEmailController.resend |  |  |
| bookstackapp/bookstack | POST | /register/invite/{token} |  | resources/views/auth/invite-set-password.blade.php:10 | app/Access/Controllers/UserInviteController.php::UserInviteController.setPassword |  |  |
| bookstackapp/bookstack | POST | /password/email |  | resources/views/auth/passwords/email.blade.php:10 | app/Access/Controllers/ForgotPasswordController.php::ForgotPasswordController.sendResetLinkEmail |  |  |
| bookstackapp/bookstack | POST | /password/reset |  | resources/views/auth/passwords/reset.blade.php:9 | app/Access/Controllers/ResetPasswordController.php::ResetPasswordController.reset |  |  |
| bookstackapp/bookstack | POST | /mfa/totp/confirm |  | resources/views/mfa/totp-generate.blade.php:22 | app/Access/Controllers/MfaTotpController.php::MfaTotpController.confirm |  |  |
| bookstackapp/bookstack | POST | /mfa/backup_codes/confirm |  | resources/views/mfa/backup-codes-generate.blade.php:26 | app/Access/Controllers/MfaBackupCodesController.php::MfaBackupCodesController.confirm |  |  |
| bookstackapp/bookstack | GET | /mfa/totp/generate |  | resources/views/mfa/parts/setup-method-row.blade.php:14 | app/Access/Controllers/MfaTotpController.php::MfaTotpController.generate | GET /mfa/backup_codes/generate |  |
| bookstackapp/bookstack | DELETE | /mfa/{method}/remove |  | resources/views/mfa/parts/setup-method-row.blade.php:19 | app/Access/Controllers/MfaController.php::MfaController.remove |  |  |
| bookstackapp/bookstack | POST | /mfa/totp/verify |  | resources/views/mfa/parts/verify-totp.blade.php:5 | app/Access/Controllers/MfaTotpController.php::MfaTotpController.verify |  |  |
| bookstackapp/bookstack | POST | /mfa/backup_codes/verify |  | resources/views/mfa/parts/verify-backup_codes.blade.php:5 | app/Access/Controllers/MfaBackupCodesController.php::MfaBackupCodesController.verify |  |  |
| bookstackapp/bookstack | GET | /mfa/setup |  | resources/views/users/account/auth.blade.php:55 | app/Access/Controllers/MfaController.php::MfaController.setup |  |  |
| bookstackapp/bookstack | POST | /logout |  | resources/views/layouts/parts/header-user-menu.blade.php:49 | app/Access/Controllers/LoginController.php::LoginController.logout |  |  |
| bookstackapp/bookstack | POST | /saml2/logout |  | resources/views/layouts/parts/header-user-menu.blade.php:49 | app/Access/Controllers/Saml2Controller.php::Saml2Controller.logout |  |  |
| bookstackapp/bookstack | POST | /oidc/logout |  | resources/views/layouts/parts/header-user-menu.blade.php:49 | app/Access/Controllers/OidcController.php::OidcController.logout |  |  |
| bookstackapp/bookstack | GET | /search |  | resources/views/layouts/parts/header-search.blade.php:1 | app/Search/SearchController.php::SearchController.search |  |  |
| bookstackapp/bookstack | GET | /search |  | resources/views/search/all.blade.php:14 | app/Search/SearchController.php::SearchController.search |  |  |
| bookstackapp/bookstack | GET | /search |  | resources/views/search/all.blade.php:77 | app/Search/SearchController.php::SearchController.search |  |  |
| bookstackapp/bookstack | GET | /shelves |  | resources/views/layouts/parts/header-links.blade.php:6 | app/Entities/Controllers/BookshelfController.php::BookshelfController.index |  |  |
| bookstackapp/bookstack | GET | /books |  | resources/views/layouts/parts/header-links.blade.php:9 | app/Entities/Controllers/BookController.php::BookController.index |  |  |
| bookstackapp/bookstack | GET | /settings |  | resources/views/layouts/parts/header-links.blade.php:11 | app/Settings/SettingController.php::SettingController.index |  |  |
| bookstackapp/bookstack | GET | /settings/users |  | resources/views/layouts/parts/header-links.blade.php:15 | app/Users/Controllers/UserController.php::UserController.index |  |  |
| bookstackapp/bookstack | GET | /register |  | resources/views/layouts/parts/header-links.blade.php:22 | app/Access/Controllers/RegisterController.php::RegisterController.getRegister |  |  |
| bookstackapp/bookstack | GET | /login |  | resources/views/layouts/parts/header-links.blade.php:24 | app/Access/Controllers/LoginController.php::LoginController.getLogin |  |  |
| bookstackapp/bookstack | PATCH | /preferences/toggle-dark-mode |  | resources/views/common/dark-mode-toggle.blade.php:1 | app/Users/Controllers/UserPreferencesController.php::UserPreferencesController.toggleDarkMode |  |  |
| bookstackapp/bookstack | PATCH | /preferences/change-view/{type} |  | resources/views/entities/view-toggle.blade.php:2 | app/Users/Controllers/UserPreferencesController.php::UserPreferencesController.changeView |  |  |
| bookstackapp/bookstack | PATCH | /preferences/change-sort/{type} |  | resources/views/common/sort.blade.php:7 | app/Users/Controllers/UserPreferencesController.php::UserPreferencesController.changeSort |  | resources/views/common/sort.blade.php:12 |
| bookstackapp/bookstack | PATCH | /preferences/change-expansion/{type} | . | resources/js/components/expand-toggle.js:37 | app/Users/Controllers/UserPreferencesController.php::UserPreferencesController.changeExpansion |  | resources/views/home/parts/expand-toggle.blade.php:8 |
| bookstackapp/bookstack | PATCH | /preferences/update-code-language-favourite | . | resources/js/components/code-editor.js:94 | app/Users/Controllers/UserPreferencesController.php::UserPreferencesController.updateCodeLanguageFavourite |  |  |
| bookstackapp/bookstack | GET | /search/suggest | . | resources/js/components/global-search.js:54 | app/Search/SearchController.php::SearchController.searchSuggestions |  |  |
| bookstackapp/bookstack | GET | /search/book/{bookId} | . | resources/js/components/entity-search.js:43 | app/Search/SearchController.php::SearchController.searchBook |  | resources/js/components/entity-search.js:42 |
| bookstackapp/bookstack | GET | /search/chapter/{bookId} | . | resources/js/components/entity-search.js:43 | app/Search/SearchController.php::SearchController.searchChapter |  | resources/js/components/entity-search.js:42 |
| bookstackapp/bookstack | GET | /search/entity-selector | . | resources/js/components/entity-selector.ts:140 | app/Search/SearchController.php::SearchController.searchForSelector |  | resources/views/entities/selector.blade.php:15 |
| bookstackapp/bookstack | GET | /search/entity-selector | . | resources/js/components/entity-selector.ts:158 | app/Search/SearchController.php::SearchController.searchForSelector |  | resources/views/entities/selector.blade.php:15 |
| bookstackapp/bookstack | GET | /search/entity-selector-templates | . | resources/js/components/entity-selector.ts:140 | app/Search/SearchController.php::SearchController.templatesForSelector |  | resources/views/entities/template-selector.blade.php:11 |
| bookstackapp/bookstack | GET | /search/entity/siblings | . | resources/js/components/dropdown-search.js:55 | app/Search/SearchController.php::SearchController.searchSiblings |  | resources/views/entities/breadcrumb-listing.blade.php:2 |
| bookstackapp/bookstack | GET | /search/users/select | . | resources/js/components/dropdown-search.js:55 | app/Users/Controllers/UserSearchController.php::UserSearchController.forSelect |  | resources/views/form/user-select.blade.php:2 |
| bookstackapp/bookstack | GET | /search/users/mention | . | resources/js/wysiwyg/ui/decorators/MentionDecorator.ts:70 | app/Users/Controllers/UserSearchController.php::UserSearchController.forMentions |  |  |
| bookstackapp/bookstack | GET | /ajax/tags/suggest/names | . | resources/js/components/auto-suggest.js:100 | app/Activity/Controllers/TagController.php::TagController.getNameSuggestions |  | resources/views/entities/tag-manager-list.blade.php:6 |
| bookstackapp/bookstack | GET | /ajax/tags/suggest/values | . | resources/js/components/auto-suggest.js:100 | app/Activity/Controllers/TagController.php::TagController.getValueSuggestions |  | resources/views/entities/tag-manager-list.blade.php:6 |
| bookstackapp/bookstack | GET | /tags |  | resources/views/tags/index.blade.php:14 | app/Activity/Controllers/TagController.php::TagController.index |  |  |
| bookstackapp/bookstack | GET | /tags |  | resources/views/tags/index.blade.php:31 | app/Activity/Controllers/TagController.php::TagController.index |  |  |
| bookstackapp/bookstack | POST | /favourites/add |  | resources/views/entities/favourite-action.blade.php:4 | app/Activity/Controllers/FavouriteController.php::FavouriteController.add |  |  |
| bookstackapp/bookstack | POST | /favourites/remove |  | resources/views/entities/favourite-action.blade.php:4 | app/Activity/Controllers/FavouriteController.php::FavouriteController.remove |  |  |
| bookstackapp/bookstack | PUT | /watching/update |  | resources/views/entities/watch-action.blade.php:1 | app/Activity/Controllers/WatchController.php::WatchController.update |  |  |
| bookstackapp/bookstack | PUT | /watching/update |  | resources/views/entities/watch-controls.blade.php:12 | app/Activity/Controllers/WatchController.php::WatchController.update |  |  |
| bookstackapp/bookstack | POST | /shelves |  | resources/views/shelves/create.blade.php:22 | app/Entities/Controllers/BookshelfController.php::BookshelfController.store |  |  |
| bookstackapp/bookstack | PUT | /shelves/{slug} |  | resources/views/shelves/edit.blade.php:19 | app/Entities/Controllers/BookshelfController.php::BookshelfController.update |  |  |
| bookstackapp/bookstack | DELETE | /shelves/{slug} |  | resources/views/shelves/delete.blade.php:26 | app/Entities/Controllers/BookshelfController.php::BookshelfController.destroy |  |  |
| bookstackapp/bookstack | POST | /shelves/{slug}/copy-permissions |  | resources/views/shelves/permissions.blade.php:26 | app/Permissions/PermissionsController.php::PermissionsController.copyShelfPermissionsToBooks |  |  |
| bookstackapp/bookstack | PUT | /shelves/{slug}/permissions |  | resources/views/form/entity-permissions.blade.php:4 | app/Permissions/PermissionsController.php::PermissionsController.updateForShelf |  | resources/views/shelves/permissions.blade.php:18 |
| bookstackapp/bookstack | PUT | /books/{bookSlug}/permissions |  | resources/views/form/entity-permissions.blade.php:4 | app/Permissions/PermissionsController.php::PermissionsController.updateForBook |  | resources/views/books/permissions.blade.php:18 |
| bookstackapp/bookstack | PUT | /books/{bookSlug}/chapter/{chapterSlug}/permissions |  | resources/views/form/entity-permissions.blade.php:4 | app/Permissions/PermissionsController.php::PermissionsController.updateForChapter |  | resources/views/chapters/permissions.blade.php:19 |
| bookstackapp/bookstack | PUT | /books/{bookSlug}/page/{pageSlug}/permissions |  | resources/views/form/entity-permissions.blade.php:4 | app/Permissions/PermissionsController.php::PermissionsController.updateForPage |  | resources/views/pages/permissions.blade.php:20 |
| bookstackapp/bookstack | GET | /permissions/form-row/{entityType}/{roleId} | . | resources/js/components/entity-permissions.js:55 | app/Permissions/PermissionsController.php::PermissionsController.formRowForRole |  |  |
| bookstackapp/bookstack | POST | /books |  | resources/views/books/create.blade.php:30 | app/Entities/Controllers/BookController.php::BookController.store |  |  |
| bookstackapp/bookstack | POST | /shelves/{shelfSlug}/create-book |  | resources/views/books/create.blade.php:30 | app/Entities/Controllers/BookController.php::BookController.store |  |  |
| bookstackapp/bookstack | PUT | /books/{slug} |  | resources/views/books/edit.blade.php:19 | app/Entities/Controllers/BookController.php::BookController.update |  |  |
| bookstackapp/bookstack | DELETE | /books/{id} |  | resources/views/books/delete.blade.php:22 | app/Entities/Controllers/BookController.php::BookController.destroy |  |  |
| bookstackapp/bookstack | POST | /books/{bookSlug}/copy |  | resources/views/books/copy.blade.php:21 | app/Entities/Controllers/BookController.php::BookController.copy |  |  |
| bookstackapp/bookstack | POST | /books/{bookSlug}/convert-to-shelf |  | resources/views/books/parts/convert-to-shelf.blade.php:18 | app/Entities/Controllers/BookController.php::BookController.convertToShelf |  |  |
| bookstackapp/bookstack | PUT | /books/{bookSlug}/sort |  | resources/views/books/sort.blade.php:61 | app/Sorting/BookSortController.php::BookSortController.update |  |  |
| bookstackapp/bookstack | GET | /books/{slug}/sort-item | . | resources/js/components/book-sort.js:225 | app/Sorting/BookSortController.php::BookSortController.showItem |  | resources/js/components/book-sort.js:224 |
| bookstackapp/bookstack | GET | /books/{bookSlug}/create-page |  | resources/views/books/parts/show-sidebar-section-actions.blade.php:6 | app/Entities/Controllers/PageController.php::PageController.create |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/create-chapter |  | resources/views/books/parts/show-sidebar-section-actions.blade.php:12 | app/Entities/Controllers/ChapterController.php::ChapterController.create |  |  |
| bookstackapp/bookstack | GET | /books/{slug}/edit |  | resources/views/books/parts/show-sidebar-section-actions.blade.php:21 | app/Entities/Controllers/BookController.php::BookController.edit |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/sort |  | resources/views/books/parts/show-sidebar-section-actions.blade.php:25 | app/Sorting/BookSortController.php::BookSortController.show |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/copy |  | resources/views/books/parts/show-sidebar-section-actions.blade.php:31 | app/Entities/Controllers/BookController.php::BookController.showCopy |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/permissions |  | resources/views/books/parts/show-sidebar-section-actions.blade.php:37 | app/Permissions/PermissionsController.php::PermissionsController.showForBook |  |  |
| bookstackapp/bookstack | GET | /books/{slug}/delete |  | resources/views/books/parts/show-sidebar-section-actions.blade.php:43 | app/Entities/Controllers/BookController.php::BookController.showDelete |  |  |
| bookstackapp/bookstack | POST | /books/{bookSlug}/create-chapter |  | resources/views/chapters/create.blade.php:18 | app/Entities/Controllers/ChapterController.php::ChapterController.store |  |  |
| bookstackapp/bookstack | PUT | /books/{bookSlug}/chapter/{chapterSlug} |  | resources/views/chapters/edit.blade.php:20 | app/Entities/Controllers/ChapterController.php::ChapterController.update |  |  |
| bookstackapp/bookstack | DELETE | /books/{bookSlug}/chapter/{chapterSlug} |  | resources/views/chapters/delete.blade.php:23 | app/Entities/Controllers/ChapterController.php::ChapterController.destroy |  |  |
| bookstackapp/bookstack | PUT | /books/{bookSlug}/chapter/{chapterSlug}/move |  | resources/views/chapters/move.blade.php:21 | app/Entities/Controllers/ChapterController.php::ChapterController.move |  |  |
| bookstackapp/bookstack | POST | /books/{bookSlug}/chapter/{chapterSlug}/copy |  | resources/views/chapters/copy.blade.php:22 | app/Entities/Controllers/ChapterController.php::ChapterController.copy |  |  |
| bookstackapp/bookstack | POST | /books/{bookSlug}/chapter/{chapterSlug}/convert-to-book |  | resources/views/chapters/parts/convert-to-book.blade.php:19 | app/Entities/Controllers/ChapterController.php::ChapterController.convertToBook |  |  |
| bookstackapp/bookstack | POST | /books/{bookSlug}/create-guest-page |  | resources/views/pages/guest-create.blade.php:20 | app/Entities/Controllers/PageController.php::PageController.createAsGuest |  |  |
| bookstackapp/bookstack | POST | /books/{bookSlug}/chapter/{chapterSlug}/create-guest-page |  | resources/views/pages/guest-create.blade.php:20 | app/Entities/Controllers/PageController.php::PageController.createAsGuest |  |  |
| bookstackapp/bookstack | PUT | /books/{bookSlug}/page/{pageSlug} |  | resources/views/pages/edit.blade.php:8 | app/Entities/Controllers/PageController.php::PageController.update |  |  |
| bookstackapp/bookstack | POST | /books/{bookSlug}/draft/{pageId} |  | resources/views/pages/edit.blade.php:8 | app/Entities/Controllers/PageController.php::PageController.store |  |  |
| bookstackapp/bookstack | PUT | /ajax/page/{id}/save-draft | . | resources/js/components/page-editor.js:136 | app/Entities/Controllers/PageController.php::PageController.saveDraft |  |  |
| bookstackapp/bookstack | GET | /ajax/page/{id} | . | resources/js/components/page-editor.js:177 | app/Entities/Controllers/PageController.php::PageController.getPageAjax |  |  |
| bookstackapp/bookstack | DELETE | /page-user-drafts/{pageId} | . | resources/js/components/page-editor.js:214 | app/Entities/Controllers/PageUpdateDraftController.php::PageUpdateDraftController.destroy |  |  |
| bookstackapp/bookstack | DELETE | /books/{bookSlug}/page/{pageSlug} |  | resources/views/pages/delete.blade.php:35 | app/Entities/Controllers/PageController.php::PageController.destroy |  |  |
| bookstackapp/bookstack | DELETE | /books/{bookSlug}/draft/{pageId} |  | resources/views/pages/delete.blade.php:35 | app/Entities/Controllers/PageController.php::PageController.destroyDraft |  |  |
| bookstackapp/bookstack | PUT | /books/{bookSlug}/page/{pageSlug}/move |  | resources/views/pages/move.blade.php:22 | app/Entities/Controllers/PageController.php::PageController.move |  |  |
| bookstackapp/bookstack | POST | /books/{bookSlug}/page/{pageSlug}/copy |  | resources/views/pages/copy.blade.php:23 | app/Entities/Controllers/PageController.php::PageController.copy |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/page/{pageSlug}/edit |  | resources/views/pages/parts/show-sidebar-section-actions.blade.php:8 | app/Entities/Controllers/PageController.php::PageController.edit |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/page/{pageSlug}/copy |  | resources/views/pages/parts/show-sidebar-section-actions.blade.php:14 | app/Entities/Controllers/PageController.php::PageController.showCopy |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/page/{pageSlug}/move |  | resources/views/pages/parts/show-sidebar-section-actions.blade.php:21 | app/Entities/Controllers/PageController.php::PageController.showMove |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/page/{pageSlug}/revisions |  | resources/views/pages/parts/show-sidebar-section-actions.blade.php:28 | app/Entities/Controllers/PageRevisionController.php::PageRevisionController.index |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/page/{pageSlug}/permissions |  | resources/views/pages/parts/show-sidebar-section-actions.blade.php:34 | app/Permissions/PermissionsController.php::PermissionsController.showForPage |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/page/{pageSlug}/delete |  | resources/views/pages/parts/show-sidebar-section-actions.blade.php:40 | app/Entities/Controllers/PageController.php::PageController.showDelete |  |  |
| bookstackapp/bookstack | PUT | /books/{bookSlug}/page/{pageSlug}/revision/{revisionNum}/restore |  | resources/views/pages/parts/revisions-index-row.blade.php:48 | app/Entities/Controllers/PageRevisionController.php::PageRevisionController.restore |  |  |
| bookstackapp/bookstack | DELETE | /books/{bookSlug}/page/{pageSlug}/revision/{revisionNum}/delete |  | resources/views/pages/parts/revisions-index-row.blade.php:68 | app/Entities/Controllers/PageRevisionController.php::PageRevisionController.destroy |  |  |
| bookstackapp/bookstack | GET | /link/{id} | . | resources/js/components/page-picker.js:61 | app/Entities/Controllers/PageController.php::PageController.redirectFromLink |  |  |
| bookstackapp/bookstack | GET | /link/{id} | . | resources/js/components/pointer.ts:151 | app/Entities/Controllers/PageController.php::PageController.redirectFromLink |  |  |
| bookstackapp/bookstack | POST | /comment/{pageId} | . | resources/js/components/page-comments.ts:124 | app/Activity/Controllers/CommentController.php::CommentController.savePageComment |  |  |
| bookstackapp/bookstack | PUT | /comment/{id} | . | resources/js/components/page-comment.ts:126 | app/Activity/Controllers/CommentController.php::CommentController.update |  |  |
| bookstackapp/bookstack | DELETE | /comment/{id} | . | resources/js/components/page-comment.ts:143 | app/Activity/Controllers/CommentController.php::CommentController.destroy |  |  |
| bookstackapp/bookstack | PUT | /comment/{id}/archive | . | resources/js/components/page-comment.ts:163 | app/Activity/Controllers/CommentController.php::CommentController.archive |  |  |
| bookstackapp/bookstack | PUT | /comment/{id}/unarchive | . | resources/js/components/page-comment.ts:163 | app/Activity/Controllers/CommentController.php::CommentController.unarchive |  |  |
| bookstackapp/bookstack | POST | /images/gallery | . | resources/js/components/dropzone.js:176 | app/Uploads/Controllers/GalleryImageController.php::GalleryImageController.create |  | resources/views/pages/parts/image-manager.blade.php:7 |
| bookstackapp/bookstack | POST | /images/gallery | . | resources/js/wysiwyg/utils/images.ts:68 | app/Uploads/Controllers/GalleryImageController.php::GalleryImageController.create |  |  |
| bookstackapp/bookstack | POST | /images/gallery | . | resources/js/markdown/actions.ts:431 | app/Uploads/Controllers/GalleryImageController.php::GalleryImageController.create |  |  |
| bookstackapp/bookstack | POST | /images/gallery | . | resources/js/wysiwyg-tinymce/drop-paste-handling.js:25 | app/Uploads/Controllers/GalleryImageController.php::GalleryImageController.create |  |  |
| bookstackapp/bookstack | GET | /images/gallery | . | resources/js/components/image-manager.js:177 | app/Uploads/Controllers/GalleryImageController.php::GalleryImageController.list |  |  |
| bookstackapp/bookstack | GET | /images/drawio | . | resources/js/components/image-manager.js:177 | app/Uploads/Controllers/DrawioImageController.php::DrawioImageController.list |  |  |
| bookstackapp/bookstack | GET | /images/edit/{id} | . | resources/js/components/image-manager.js:273 | app/Uploads/Controllers/ImageController.php::ImageController.edit |  |  |
| bookstackapp/bookstack | PUT | /images/{id}/rebuild-thumbnails | . | resources/js/components/image-manager.js:294 | app/Uploads/Controllers/ImageController.php::ImageController.rebuildThumbnails |  |  |
| bookstackapp/bookstack | PUT | /images/{id}/file | . | resources/js/components/dropzone.js:176 | app/Uploads/Controllers/ImageController.php::ImageController.updateFile |  | resources/views/pages/parts/image-manager-form.blade.php:2 |
| bookstackapp/bookstack | PUT | /images/{id} | . | resources/js/components/ajax-form.js:64 | app/Uploads/Controllers/ImageController.php::ImageController.update |  | resources/views/pages/parts/image-manager-form.blade.php:26 |
| bookstackapp/bookstack | DELETE | /images/{id} | . | resources/js/components/ajax-form.js:64 | app/Uploads/Controllers/ImageController.php::ImageController.destroy |  | resources/views/pages/parts/image-manager-form.blade.php:88 |
| bookstackapp/bookstack | POST | /images/drawio | . | resources/js/services/drawio.ts:135 | app/Uploads/Controllers/DrawioImageController.php::DrawioImageController.create |  |  |
| bookstackapp/bookstack | POST | /images/drawio | . | resources/js/markdown/actions.ts:104 | app/Uploads/Controllers/DrawioImageController.php::DrawioImageController.create |  |  |
| bookstackapp/bookstack | POST | /images/drawio | . | resources/js/markdown/actions.ts:139 | app/Uploads/Controllers/DrawioImageController.php::DrawioImageController.create |  |  |
| bookstackapp/bookstack | GET | /images/drawio/base64/{id} | . | resources/js/services/drawio.ts:148 | app/Uploads/Controllers/DrawioImageController.php::DrawioImageController.getAsBase64 |  |  |
| bookstackapp/bookstack | GET | /attachments/get/page/{pageId} | . | resources/js/components/attachments.js:63 | app/Uploads/Controllers/AttachmentController.php::AttachmentController.listForPage |  |  |
| bookstackapp/bookstack | PUT | /attachments/sort/page/{pageId} | . | resources/js/components/attachments.js:70 | app/Uploads/Controllers/AttachmentController.php::AttachmentController.sortForPage |  |  |
| bookstackapp/bookstack | GET | /attachments/edit/{id} | . | resources/js/components/attachments.js:79 | app/Uploads/Controllers/AttachmentController.php::AttachmentController.getUpdateForm |  |  |
| bookstackapp/bookstack | POST | /attachments/upload | . | resources/js/components/dropzone.js:176 | app/Uploads/Controllers/AttachmentController.php::AttachmentController.upload |  | resources/views/attachments/manager.blade.php:10 |
| bookstackapp/bookstack | POST | /attachments/upload/{id} | . | resources/js/components/dropzone.js:176 | app/Uploads/Controllers/AttachmentController.php::AttachmentController.uploadUpdate |  | resources/views/attachments/manager-edit-form.blade.php:40 |
| bookstackapp/bookstack | POST | /attachments/link | . | resources/js/components/ajax-form.js:64 | app/Uploads/Controllers/AttachmentController.php::AttachmentController.attachLink |  | resources/views/attachments/manager-link-form.blade.php:5 |
| bookstackapp/bookstack | PUT | /attachments/{id} | . | resources/js/components/ajax-form.js:64 | app/Uploads/Controllers/AttachmentController.php::AttachmentController.update |  | resources/views/attachments/manager-edit-form.blade.php:2 |
| bookstackapp/bookstack | DELETE | /attachments/{id} | . | resources/js/components/ajax-delete-row.ts:22 | app/Uploads/Controllers/AttachmentController.php::AttachmentController.delete |  | resources/views/attachments/manager-list.blade.php:5 |
| bookstackapp/bookstack | GET | /attachments/{id} |  | resources/views/attachments/list.blade.php:5 | app/Uploads/Controllers/AttachmentController.php::AttachmentController.get |  |  |
| bookstackapp/bookstack | GET | /templates/{templateId} | . | resources/js/components/template-manager.js:68 | app/Entities/Controllers/PageTemplateController.php::PageTemplateController.get |  |  |
| bookstackapp/bookstack | GET | /templates/{templateId} | . | resources/js/markdown/actions.ts:385 | app/Entities/Controllers/PageTemplateController.php::PageTemplateController.get |  |  |
| bookstackapp/bookstack | GET | /templates/{templateId} | . | resources/js/wysiwyg/services/drop-paste-handling.ts:44 | app/Entities/Controllers/PageTemplateController.php::PageTemplateController.get |  |  |
| bookstackapp/bookstack | GET | /templates/{templateId} | . | resources/js/wysiwyg-tinymce/drop-paste-handling.js:108 | app/Entities/Controllers/PageTemplateController.php::PageTemplateController.get |  |  |
| bookstackapp/bookstack | GET | /templates | . | resources/js/components/template-manager.js:76 | app/Entities/Controllers/PageTemplateController.php::PageTemplateController.list |  |  |
| bookstackapp/bookstack | GET | /templates | . | resources/js/components/template-manager.js:82 | app/Entities/Controllers/PageTemplateController.php::PageTemplateController.list |  |  |
| bookstackapp/bookstack | GET | /help/wysiwyg | . | resources/js/wysiwyg/ui/framework/blocks/external-content.ts:21 | resources/views/help/wysiwyg.blade.php |  | resources/js/wysiwyg/ui/defaults/forms/controls.ts:33 |
| bookstackapp/bookstack | GET | /help/tinymce | . | resources/js/wysiwyg-tinymce/plugins-about.js:7 | resources/views/help/tinymce.blade.php |  |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/page/{pageSlug}/export/html |  | resources/views/entities/export-menu.blade.php:16 | app/Exports/Controllers/PageExportController.php::PageExportController.html | the html export of a book or chapter |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/page/{pageSlug}/export/pdf |  | resources/views/entities/export-menu.blade.php:17 | app/Exports/Controllers/PageExportController.php::PageExportController.pdf | the pdf export of a book or chapter |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/page/{pageSlug}/export/plaintext |  | resources/views/entities/export-menu.blade.php:18 | app/Exports/Controllers/PageExportController.php::PageExportController.plainText | the text export of a book or chapter |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/page/{pageSlug}/export/markdown |  | resources/views/entities/export-menu.blade.php:19 | app/Exports/Controllers/PageExportController.php::PageExportController.markdown | the Markdown export of a book or chapter |  |
| bookstackapp/bookstack | GET | /books/{bookSlug}/page/{pageSlug}/export/zip |  | resources/views/entities/export-menu.blade.php:20 | app/Exports/Controllers/PageExportController.php::PageExportController.zip | the ZIP export of a book or chapter |  |
| bookstackapp/bookstack | POST | /import |  | resources/views/exports/import.blade.php:9 | app/Exports/Controllers/ImportController.php::ImportController.upload |  |  |
| bookstackapp/bookstack | POST | /import/{id} |  | resources/views/exports/import-show.blade.php:40 | app/Exports/Controllers/ImportController.php::ImportController.run |  |  |
| bookstackapp/bookstack | DELETE | /import/{id} |  | resources/views/exports/import-show.blade.php:81 | app/Exports/Controllers/ImportController.php::ImportController.delete |  |  |
| bookstackapp/bookstack | PUT | /layouts/{location} |  | resources/views/settings/layouts/edit.blade.php:35 | app/View/LayoutController.php::LayoutController.update |  |  |
| bookstackapp/bookstack | PUT | /layouts/{location}/reset |  | resources/views/settings/layouts/edit.blade.php:60 | app/View/LayoutController.php::LayoutController.reset |  |  |
| bookstackapp/bookstack | PUT | /my-account/profile |  | resources/views/users/account/profile.blade.php:6 | app/Users/Controllers/UserAccountController.php::UserAccountController.updateProfile |  |  |
| bookstackapp/bookstack | PUT | /my-account/auth/password |  | resources/views/users/account/auth.blade.php:7 | app/Users/Controllers/UserAccountController.php::UserAccountController.updatePassword |  |  |
| bookstackapp/bookstack | PUT | /my-account/interface |  | resources/views/users/account/interface.blade.php:5 | app/Users/Controllers/UserAccountController.php::UserAccountController.updateInterface |  |  |
| bookstackapp/bookstack | PUT | /my-account/shortcuts |  | resources/views/users/account/shortcuts.blade.php:5 | app/Users/Controllers/UserAccountController.php::UserAccountController.updateShortcuts |  |  |
| bookstackapp/bookstack | PUT | /my-account/notifications |  | resources/views/users/account/notifications.blade.php:5 | app/Users/Controllers/UserAccountController.php::UserAccountController.updateNotifications |  |  |
| bookstackapp/bookstack | DELETE | /my-account |  | resources/views/users/account/delete.blade.php:6 | app/Users/Controllers/UserAccountController.php::UserAccountController.destroy |  |  |
| bookstackapp/bookstack | GET | /api/docs |  | resources/views/users/api-tokens/parts/list.blade.php:6 | app/Api/ApiDocsController.php::ApiDocsController.display |  |  |
| bookstackapp/bookstack | GET | /api-tokens/{userId}/create |  | resources/views/users/api-tokens/parts/list.blade.php:7 | app/Api/UserApiTokenController.php::UserApiTokenController.create |  |  |
| bookstackapp/bookstack | POST | /api-tokens/{userId}/create |  | resources/views/users/api-tokens/create.blade.php:10 | app/Api/UserApiTokenController.php::UserApiTokenController.store |  |  |
| bookstackapp/bookstack | PUT | /api-tokens/{userId}/{tokenId} |  | resources/views/users/api-tokens/edit.blade.php:10 | app/Api/UserApiTokenController.php::UserApiTokenController.update |  |  |
| bookstackapp/bookstack | DELETE | /api-tokens/{userId}/{tokenId} |  | resources/views/users/api-tokens/delete.blade.php:14 | app/Api/UserApiTokenController.php::UserApiTokenController.destroy |  |  |
| bookstackapp/bookstack | POST | /settings/{category} |  | resources/views/settings/categories/features.blade.php:5 | app/Settings/SettingController.php::SettingController.update |  |  |
| bookstackapp/bookstack | POST | /settings/{category} |  | resources/views/settings/categories/customization.blade.php:5 | app/Settings/SettingController.php::SettingController.update |  |  |
| bookstackapp/bookstack | POST | /settings/{category} |  | resources/views/settings/categories/registration.blade.php:5 | app/Settings/SettingController.php::SettingController.update |  |  |
| bookstackapp/bookstack | POST | /settings/{category} |  | resources/views/settings/categories/sorting.blade.php:9 | app/Settings/SettingController.php::SettingController.update |  |  |
| bookstackapp/bookstack | DELETE | /settings/maintenance/cleanup-images |  | resources/views/settings/maintenance.blade.php:34 | app/Settings/MaintenanceController.php::MaintenanceController.cleanupImages |  |  |
| bookstackapp/bookstack | POST | /settings/maintenance/send-test-email |  | resources/views/settings/maintenance.blade.php:64 | app/Settings/MaintenanceController.php::MaintenanceController.sendTestEmail |  |  |
| bookstackapp/bookstack | POST | /settings/maintenance/regenerate-references |  | resources/views/settings/maintenance.blade.php:80 | app/Settings/MaintenanceController.php::MaintenanceController.regenerateReferences |  |  |
| bookstackapp/bookstack | POST | /settings/recycle-bin/empty |  | resources/views/settings/recycle-bin/index.blade.php:23 | app/Entities/Controllers/RecycleBinController.php::RecycleBinController.empty |  |  |
| bookstackapp/bookstack | DELETE | /settings/recycle-bin/{id} |  | resources/views/settings/recycle-bin/destroy.blade.php:11 | app/Entities/Controllers/RecycleBinController.php::RecycleBinController.destroy |  |  |
| bookstackapp/bookstack | POST | /settings/recycle-bin/{id}/restore |  | resources/views/settings/recycle-bin/restore.blade.php:11 | app/Entities/Controllers/RecycleBinController.php::RecycleBinController.restore |  |  |
| bookstackapp/bookstack | GET | /settings/audit |  | resources/views/settings/audit.blade.php:12 | app/Activity/Controllers/AuditLogController.php::AuditLogController.index |  |  |
| bookstackapp/bookstack | GET | /settings/users |  | resources/views/users/index.blade.php:22 | app/Users/Controllers/UserController.php::UserController.index |  |  |
| bookstackapp/bookstack | POST | /settings/users/create |  | resources/views/users/create.blade.php:12 | app/Users/Controllers/UserController.php::UserController.store |  |  |
| bookstackapp/bookstack | PUT | /settings/users/{id} |  | resources/views/users/edit.blade.php:10 | app/Users/Controllers/UserController.php::UserController.update |  |  |
| bookstackapp/bookstack | DELETE | /settings/users/{id}/mfa |  | resources/views/users/edit.blade.php:82 | app/Users/Controllers/UserController.php::UserController.resetMfa |  |  |
| bookstackapp/bookstack | DELETE | /settings/users/{id} |  | resources/views/users/delete.blade.php:8 | app/Users/Controllers/UserController.php::UserController.destroy |  |  |
| bookstackapp/bookstack | GET | /settings/roles |  | resources/views/settings/roles/index.blade.php:24 | app/Users/Controllers/RoleController.php::RoleController.index |  |  |
| bookstackapp/bookstack | POST | /settings/roles/new |  | resources/views/settings/roles/create.blade.php:12 | app/Users/Controllers/RoleController.php::RoleController.store |  |  |
| bookstackapp/bookstack | PUT | /settings/roles/{id} |  | resources/views/settings/roles/edit.blade.php:11 | app/Users/Controllers/RoleController.php::RoleController.update |  |  |
| bookstackapp/bookstack | DELETE | /settings/roles/delete/{id} |  | resources/views/settings/roles/delete.blade.php:13 | app/Users/Controllers/RoleController.php::RoleController.delete |  |  |
| bookstackapp/bookstack | GET | /settings/webhooks |  | resources/views/settings/webhooks/index.blade.php:25 | app/Activity/Controllers/WebhookController.php::WebhookController.index |  |  |
| bookstackapp/bookstack | POST | /settings/webhooks/create |  | resources/views/settings/webhooks/create.blade.php:12 | app/Activity/Controllers/WebhookController.php::WebhookController.store |  |  |
| bookstackapp/bookstack | PUT | /settings/webhooks/{id} |  | resources/views/settings/webhooks/edit.blade.php:43 | app/Activity/Controllers/WebhookController.php::WebhookController.update |  |  |
| bookstackapp/bookstack | DELETE | /settings/webhooks/{id} |  | resources/views/settings/webhooks/delete.blade.php:14 | app/Activity/Controllers/WebhookController.php::WebhookController.destroy |  |  |
| bookstackapp/bookstack | POST | /settings/sorting/rules |  | resources/views/settings/sort-rules/create.blade.php:12 | app/Sorting/SortRuleController.php::SortRuleController.store |  |  |
| bookstackapp/bookstack | PUT | /settings/sorting/rules/{id} |  | resources/views/settings/sort-rules/edit.blade.php:12 | app/Sorting/SortRuleController.php::SortRuleController.update |  |  |
| bookstackapp/bookstack | DELETE | /settings/sorting/rules/{id} |  | resources/views/settings/sort-rules/edit.blade.php:37 | app/Sorting/SortRuleController.php::SortRuleController.destroy |  |  |
| bookstackapp/bookstack | GET | /manifest.json |  | resources/views/layouts/base.blade.php:32 | app/App/MetaController.php::MetaController.pwaManifest |  |  |
| bookstackapp/bookstack | GET | /opensearch.xml |  | resources/views/layouts/base.blade.php:36 | app/App/MetaController.php::MetaController.opensearch |  |  |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| LDAP | connection to LDAP_SERVER | app/Access/Ldap.php:20 |
| LDAP | StartTLS, when LDAP_START_TLS is on | app/Access/Ldap.php:36 |
| LDAP | search of a user under LDAP_BASE_DN | app/Access/Ldap.php:54 |
| LDAP | read of a group, for nested groups | app/Access/Ldap.php:64 |
| LDAP | bind with the system account or with the user's password | app/Access/Ldap.php:99 |
| SAML 2.0 | authentication request, by browser redirect | app/Access/Saml2Service.php:44 |
| SAML 2.0 | single sign-out request, by browser redirect | app/Access/Saml2Service.php:63 |
| SAML 2.0 | GET of the provider's metadata, when SAML2_AUTOLOAD_METADATA is on | app/Access/Saml2Service.php:190 |
| OpenID Connect | authorization request, by browser redirect | app/Access/Oidc/OidcService.php:49 |
| OpenID Connect | GET of the discovery document of OIDC_ISSUER, cached for 15 minutes | app/Access/Oidc/OidcProviderSettings.php:117 |
| OpenID Connect | GET of the signing keys | app/Access/Oidc/OidcProviderSettings.php:176 |
| OpenID Connect | POST of the code to the token endpoint | app/Access/Oidc/OidcService.php:84 |
| OpenID Connect | GET of the userinfo endpoint, when a claim is missing | app/Access/Oidc/OidcService.php:260 |
| OpenID Connect | end of the session, by browser redirect | app/Access/Oidc/OidcService.php:323 |
| google.oauth, github.oauth, facebook, slack, twitter, microsoft-entra-oauth, okta.oauth, gitlab.oauth, twitch.oauth, discord.oauth | OAuth redirect of Socialite's driver | app/Access/SocialAuthService.php:35 |
| google.oauth, github.oauth, facebook, slack, twitter, microsoft-entra-oauth, okta.oauth, gitlab.oauth, twitch.oauth, discord.oauth | token exchange and profile, by Socialite's driver | app/Access/SocialAuthService.php:97 |
| gravatar | GET of the avatar at AVATAR_URL or Gravatar, or of an OpenID Connect picture | app/Uploads/UserAvatars.php:147 |
| Webhook receiver | POST of the event as JSON to the webhook's address | app/Activity/DispatchWebhookJob.php:64 |
| Module download host | GET of the module's ZIP file | app/Console/Commands/InstallModuleCommand.php:209 |
| diagrams-net | the drawing editor in a frame | resources/js/services/drawio.ts:123 |
| SMTP | page and comment notifications | app/Activity/Notifications/Handlers/BaseNotificationHandler.php:43 |
| SMTP | e-mail confirmation | app/Access/EmailConfirmationService.php:31 |
| SMTP | invitation | app/Access/UserInviteService.php:24 |
| SMTP | password reset | app/Users/Models/User.php:349 |
| SMTP | test e-mail | app/Settings/MaintenanceController.php:70 |
| aws.s3 | write of an attachment, when STORAGE_ATTACHMENT_TYPE is s3 | app/Uploads/FileStorage.php:63 |
| aws.s3 | read of an attachment, when STORAGE_ATTACHMENT_TYPE is s3 | app/Uploads/FileStorage.php:26 |
| aws.s3 | write of an image, when STORAGE_IMAGE_TYPE is s3 | app/Uploads/ImageStorageDisk.php:86 |
| aws.s3 | read of an image, when STORAGE_IMAGE_TYPE is s3 | app/Uploads/ImageStorageDisk.php:59 |
| external PDF command | the command of EXPORT_PDF_COMMAND, run in a shell on the server | app/Exports/PdfGenerator.php:157 |
| wkhtmltopdf | the wkhtmltopdf binary of WKHTMLTOPDF, run on the server | app/Exports/PdfGenerator.php:184 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| mysql/users | mysql table | database/migrations/2014_10_12_000000_create_users_table.php:16, app/Users/Models/User.php:48 | entità | app/Users/UserRepo.php::UserRepo.createWithoutActivity, app/Users/UserRepo.php::UserRepo.updateWithoutActivity, app/Users/UserRepo.php::UserRepo.destroy, app/Access/Controllers/ConfirmEmailController.php::ConfirmEmailController.confirm, app/Access/Controllers/ResetPasswordController.php::ResetPasswordController.reset, app/Access/Controllers/UserInviteController.php::UserInviteController.setPassword, app/Uploads/UserAvatars.php::UserAvatars.fetchAndAssignToUser, database/migrations/2014_10_12_000000_create_users_table.php:26, database/seeders/DummyContentSeeder.php::DummyContentSeeder.run | app/Users/UserRepo.php::UserRepo.getByEmail, app/Users/UserRepo.php::UserRepo.getById, app/Users/UserRepo.php::UserRepo.getByExternalAuthId, app/Activity/Notifications/Handlers/BaseNotificationHandler.php::BaseNotificationHandler.sendNotificationToUserIds, app/Users/Queries/UsersAllPaginatedAndSorted.php |
| mysql/roles | mysql table | database/migrations/2015_08_29_105422_add_roles_and_permissions.php:27, app/Users/Models/Role.php:26 | entità | app/Permissions/PermissionsRepo.php::PermissionsRepo.saveNewRole, app/Permissions/PermissionsRepo.php::PermissionsRepo.updateRole, app/Permissions/PermissionsRepo.php::PermissionsRepo.deleteRole | app/Permissions/PermissionsRepo.php::PermissionsRepo.getAllRoles, app/Access/GroupSyncService.php::GroupSyncService.matchGroupsToSystemsRoles, app/Permissions/JointPermissionBuilder.php::JointPermissionBuilder.rebuildForAll |
| mysql/role_user | mysql table | database/migrations/2015_08_29_105422_add_roles_and_permissions.php:36 | entità | app/Users/UserRepo.php::UserRepo.setUserRoles, app/Access/GroupSyncService.php::GroupSyncService.syncUserWithFoundGroups, app/Console/Commands/CreateAdminCommand.php::CreateAdminCommand.handle | app/Access/Mfa/MfaSession.php::MfaSession.userRoleEnforcesMfa |
| mysql/role_permissions | mysql table | database/migrations/2015_08_29_105422_add_roles_and_permissions.php:49, app/Permissions/Models/RolePermission.php:13 | entità |  | app/Permissions/PermissionsRepo.php::PermissionsRepo.assignRolePermissions |
| mysql/permission_role | mysql table | database/migrations/2015_08_29_105422_add_roles_and_permissions.php:58 | entità | app/Permissions/PermissionsRepo.php::PermissionsRepo.assignRolePermissions |  |
| mysql/social_accounts | mysql table | database/migrations/2015_09_04_165821_create_social_accounts_table.php:14, app/Access/SocialAccount.php:15 | entità | app/Access/SocialAuthService.php::SocialAuthService.handleLoginCallback, app/Access/SocialAuthService.php::SocialAuthService.detachSocialAccount, app/Access/RegistrationService.php::RegistrationService.registerUser | app/Access/SocialAuthService.php::SocialAuthService.getSocialAccountById |
| mysql/mfa_values | mysql table | database/migrations/2021_06_30_173111_create_mfa_values_table.php:14, app/Access/Mfa/MfaValue.php:18 | entità | app/Access/Mfa/MfaValue.php::MfaValue.upsertWithValue, app/Access/Controllers/MfaController.php::MfaController.remove, app/Users/Controllers/UserController.php::UserController.resetMfa, app/Console/Commands/ResetMfaCommand.php::ResetMfaCommand.handle | app/Access/Mfa/MfaValue.php::MfaValue.getValueForUser |
| mysql/email_confirmations | mysql table | database/migrations/2015_09_05_164707_add_email_confirmation_table.php:18 | entità | app/Access/UserTokenService.php::UserTokenService.createTokenForUser, app/Access/UserTokenService.php::UserTokenService.deleteByUser | app/Access/UserTokenService.php::UserTokenService.getEntryByToken |
| mysql/user_invites | mysql table | database/migrations/2019_08_17_140214_add_user_invites_table.php:14 | entità | app/Access/UserTokenService.php::UserTokenService.createTokenForUser, app/Access/UserTokenService.php::UserTokenService.deleteByUser | app/Access/UserTokenService.php::UserTokenService.getEntryByToken |
| mysql/password_resets | mysql table | database/migrations/2014_10_12_100000_create_password_resets_table.php:14 | entità | app/Access/Controllers/ForgotPasswordController.php::ForgotPasswordController.sendResetLinkEmail, app/Access/Controllers/ResetPasswordController.php::ResetPasswordController.reset | app/Access/Controllers/ResetPasswordController.php::ResetPasswordController.reset |
| mysql/api_tokens | mysql table | database/migrations/2019_12_29_120917_add_api_auth.php:18, app/Api/ApiToken.php:22 | entità | app/Api/UserApiTokenController.php::UserApiTokenController.store, app/Api/UserApiTokenController.php::UserApiTokenController.update, app/Api/UserApiTokenController.php::UserApiTokenController.destroy, database/seeders/DummyContentSeeder.php::DummyContentSeeder.run | app/Api/ApiTokenGuard.php::ApiTokenGuard.getAuthorisedUserFromRequest |
| mysql/entities | mysql table of shelves, books, chapters and pages | database/migrations/2025_09_15_132850_create_entities_table.php:14, app/Entities/Models/EntityTable.php:19 | entità | app/Entities/Repos/BaseRepo.php::BaseRepo.create, app/Entities/Repos/BaseRepo.php::BaseRepo.update, app/Entities/Repos/PageRepo.php::PageRepo.getNewDraftPage, app/Entities/Repos/PageRepo.php::PageRepo.update, app/Entities/Tools/TrashCan.php::TrashCan.softDestroyPage, app/Entities/Tools/TrashCan.php::TrashCan.destroyPage, app/Entities/Tools/TrashCan.php::TrashCan.restoreEntity, app/Sorting/BookSorter.php::BookSorter.sortUsingMap, app/Users/UserRepo.php::UserRepo.migrateOwnership | app/Entities/Queries/EntityQueries.php, app/Entities/Queries/PageQueries.php, app/Entities/Queries/BookQueries.php, app/Entities/Queries/ChapterQueries.php, app/Entities/Queries/BookshelfQueries.php |
| mysql/entity_page_data | mysql table, the content of pages | database/migrations/2025_09_15_132850_create_entities_table.php:48, app/Entities/Models/EntityPageData.php:10 | entità | app/Entities/Repos/PageRepo.php::PageRepo.update, app/Entities/Repos/PageRepo.php::PageRepo.restoreRevision, app/References/ReferenceUpdater.php::ReferenceUpdater.updateReferencesWithinPage, app/Console/Commands/UpdateUrlCommand.php::UpdateUrlCommand.handle | app/Entities/Queries/PageQueries.php, app/Uploads/ImageService.php::ImageService.deleteUnusedImages |
| mysql/entity_container_data | mysql table, the descriptions of shelves, books and chapters | database/migrations/2025_09_15_132850_create_entities_table.php:35, app/Entities/Models/EntityContainerData.php:17 | entità | app/Entities/Repos/BaseRepo.php::BaseRepo.updateDescription, app/Entities/Tools/TrashCan.php::TrashCan.destroyPage, app/Console/Commands/UpdateUrlCommand.php::UpdateUrlCommand.handle | app/Entities/Queries/BookQueries.php |
| mysql/bookshelves_books | mysql table | database/migrations/2018_08_04_115700_create_bookshelves_table.php:56 | entità | app/Entities/Repos/BookshelfRepo.php::BookshelfRepo.updateBooks, app/Entities/Tools/HierarchyTransformer.php::HierarchyTransformer.transformBookToShelf | app/Entities/Models/Bookshelf.php::Bookshelf |
| mysql/page_revisions | mysql table | database/migrations/2015_08_09_093534_create_page_revisions_table.php:14, app/Entities/Models/PageRevision.php:31 | entità | app/Entities/Repos/RevisionRepo.php::RevisionRepo.storeNewForPage, app/Entities/Repos/RevisionRepo.php::RevisionRepo.deleteOldRevisions, app/Entities/Controllers/PageRevisionController.php::PageRevisionController.destroy, app/Console/Commands/ClearRevisionsCommand.php::ClearRevisionsCommand.handle | app/Entities/Queries/PageRevisionQueries.php, app/Uploads/ImageService.php::ImageService.deleteUnusedImages |
| mysql/page_update_drafts | mysql table | database/migrations/2026_11_01_111505_split_page_drafts_from_revisions.php:16, app/Entities/Models/PageUpdateDraft.php:25 | entità | app/Entities/Repos/PageRepo.php::PageRepo.updatePageDraft, app/Entities/Repos/PageUpdateDraftRepo.php::PageUpdateDraftRepo.deleteForCurrentUser, app/Console/Commands/ClearRevisionsCommand.php::ClearRevisionsCommand.handle | app/Entities/Queries/PageUpdateDraftQueries.php, app/Entities/Tools/PageEditActivity.php |
| mysql/slug_history | mysql table | database/migrations/2025_11_23_161812_create_slug_history_table.php:16, app/Entities/Models/SlugHistory.php:17 | entità | app/Entities/Tools/SlugHistory.php:46, app/Entities/Tools/SlugHistory.php:62 | app/Entities/Tools/SlugHistory.php:73, app/Entities/Queries/EntityQueries.php::EntityQueries.findVisibleByOldSlugs |
| mysql/deletions | mysql table | database/migrations/2020_09_27_210528_create_deletions_table.php:14, app/Entities/Models/Deletion.php:19 | entità | app/Entities/Models/Deletion.php::Deletion.createForEntity, app/Entities/Tools/TrashCan.php::TrashCan.destroyFromDeletion, app/Entities/Tools/TrashCan.php::TrashCan.restoreFromDeletion | app/Entities/Controllers/RecycleBinController.php::RecycleBinController.index, app/Entities/Controllers/RecycleBinApiController.php::RecycleBinApiController.list, app/Entities/Repos/DeletionRepo.php::DeletionRepo.restore, app/Entities/Tools/TrashCan.php::TrashCan.autoClearOld |
| mysql/tags | mysql table | database/migrations/2016_05_06_185215_create_tags_table.php:14, app/Activity/Models/Tag.php:19 | entità | app/Activity/TagRepo.php::TagRepo.saveTagsToEntity | app/Activity/TagRepo.php::TagRepo.baseQueryWithTotals, app/Activity/TagRepo.php::TagRepo.getNameSuggestions, app/Activity/TagRepo.php::TagRepo.getValueSuggestions, app/Entities/Tools/EntityHydrator.php |
| mysql/comments | mysql table | database/migrations/2017_08_01_130541_create_comments_table.php:16, app/Activity/Models/Comment.php:30 | entità | app/Activity/CommentRepo.php::CommentRepo.create, app/Activity/CommentRepo.php::CommentRepo.update, app/Activity/CommentRepo.php::CommentRepo.archive, app/Activity/CommentRepo.php::CommentRepo.delete, app/Console/Commands/UpdateUrlCommand.php::UpdateUrlCommand.handle | app/Activity/CommentRepo.php::CommentRepo.getQueryForVisible, app/Activity/Tools/CommentTree.php |
| mysql/mention_history | mysql table | database/migrations/2025_12_15_140219_create_mention_history_table.php:14, app/Activity/Models/MentionHistory.php:17 | entità | app/Activity/Notifications/Handlers/CommentMentionNotificationHandler.php:74 | app/Activity/Notifications/Handlers/CommentMentionNotificationHandler.php:79 |
| mysql/views | mysql table | database/migrations/2015_11_21_145609_create_views_table.php:14, app/Activity/Models/View.php:20 | entità | app/Activity/Models/View.php::View.incrementFor, app/Console/Commands/ClearViewsCommand.php::ClearViewsCommand.handle | app/Entities/Queries/QueryPopular.php, app/Entities/Queries/QueryRecentlyViewed.php |
| mysql/favourites | mysql table | database/migrations/2021_05_15_173110_create_favourites_table.php:14, app/Activity/Models/Favourite.php:11 | entità | app/Activity/Controllers/FavouriteController.php::FavouriteController.add, app/Activity/Controllers/FavouriteController.php::FavouriteController.remove | app/Entities/Queries/QueryTopFavourites.php |
| mysql/watches | mysql table | database/migrations/2023_07_31_104430_create_watches_table.php:14, app/Activity/Models/Watch.php:22 | entità | app/Activity/Tools/UserEntityWatchOptions.php::UserEntityWatchOptions.updateLevel, app/Activity/Tools/UserEntityWatchOptions.php::UserEntityWatchOptions.remove | app/Activity/Tools/EntityWatchers.php::EntityWatchers.getRelevantWatches, app/Activity/Tools/UserEntityWatchOptions.php::UserEntityWatchOptions.getWatchMap |
| mysql/activities | mysql table | database/migrations/2015_08_16_142133_create_activities_table.php:14, app/Activity/Models/Activity.php:26 | entità | app/Activity/Tools/ActivityLogger.php::ActivityLogger.add, app/Activity/Tools/ActivityLogger.php::ActivityLogger.removeEntity, app/Console/Commands/ClearActivityCommand.php::ClearActivityCommand.handle | app/Activity/ActivityQueries.php::ActivityQueries.latest, app/Activity/Controllers/AuditLogController.php::AuditLogController.index, app/Activity/Controllers/AuditLogApiController.php::AuditLogApiController.list |
| mysql/webhooks | mysql table | database/migrations/2021_12_07_111343_create_webhooks_table.php:14, app/Activity/Models/Webhook.php:23 | entità | app/Activity/Controllers/WebhookController.php::WebhookController.store, app/Activity/Controllers/WebhookController.php::WebhookController.update, app/Activity/Controllers/WebhookController.php::WebhookController.destroy, app/Activity/DispatchWebhookJob.php::DispatchWebhookJob.handle | app/Activity/Tools/ActivityLogger.php::ActivityLogger.dispatchWebhooks, app/Activity/Queries/WebhooksAllPaginatedAndSorted.php |
| mysql/webhook_tracked_events | mysql table | database/migrations/2021_12_07_111343_create_webhooks_table.php:25, app/Activity/Models/WebhookTrackedEvent.php:13 | entità | app/Activity/Controllers/WebhookController.php::WebhookController.store, app/Activity/Controllers/WebhookController.php::WebhookController.destroy | app/Activity/Tools/ActivityLogger.php::ActivityLogger.dispatchWebhooks |
| mysql/images | mysql table | database/migrations/2015_07_13_172121_create_images_table.php:14, app/Uploads/Image.php:25 | entità | app/Uploads/ImageService.php::ImageService.saveNew, app/Uploads/ImageService.php::ImageService.destroy, app/Uploads/ImageRepo.php::ImageRepo.updateImageDetails, app/Uploads/ImageRepo.php::ImageRepo.updateImageFile, app/Entities/Tools/TrashCan.php::TrashCan.destroyPage, app/Console/Commands/UpdateUrlCommand.php::UpdateUrlCommand.handle | app/Uploads/ImageRepo.php::ImageRepo.getPaginatedByType, app/Uploads/ImageRepo.php::ImageRepo.getById, app/Uploads/ImageService.php::ImageService.deleteUnusedImages |
| mysql/attachments | mysql table | database/migrations/2016_10_09_142037_create_attachments_table.php:16, app/Uploads/Attachment.php:32 | entità | app/Uploads/AttachmentService.php::AttachmentService.saveNewUpload, app/Uploads/AttachmentService.php::AttachmentService.saveNewFromLink, app/Uploads/AttachmentService.php::AttachmentService.updateFile, app/Uploads/AttachmentService.php::AttachmentService.deleteFile, app/Console/Commands/UpdateUrlCommand.php::UpdateUrlCommand.handle | app/Uploads/Controllers/AttachmentController.php::AttachmentController.get, app/Uploads/Controllers/AttachmentApiController.php::AttachmentApiController.list |
| mysql/imports | mysql table | database/migrations/2024_11_02_160700_create_imports_table.php:14, app/Exports/Import.php:27 | entità | app/Exports/ImportRepo.php::ImportRepo.storeFromUpload, app/Exports/ImportRepo.php::ImportRepo.deleteImport | app/Exports/ImportRepo.php::ImportRepo.queryVisible, app/Exports/ImportRepo.php::ImportRepo.findVisible |
| mysql/entity_permissions | mysql table | database/migrations/2022_10_07_091406_flatten_entity_permissions_table.php:21, app/Permissions/Models/EntityPermission.php:19 | entità | app/Entities/Tools/PermissionsUpdater.php::PermissionsUpdater.updateFromPermissionsForm, app/Entities/Tools/PermissionsUpdater.php::PermissionsUpdater.updateFromApiRequestData, app/Entities/Tools/PermissionsUpdater.php::PermissionsUpdater.updateBookPermissionsFromShelf, app/Permissions/PermissionsRepo.php::PermissionsRepo.deleteRole | app/Permissions/EntityPermissionEvaluator.php, app/Permissions/PermissionApplicator.php |
| mysql/joint_permissions | mysql table | database/migrations/2016_04_20_192649_create_joint_permissions_table.php:17, app/Permissions/Models/JointPermission.php:11 | entità | app/Permissions/JointPermissionBuilder.php::JointPermissionBuilder.rebuildForAll, app/Permissions/JointPermissionBuilder.php::JointPermissionBuilder.rebuildForEntity, app/Permissions/JointPermissionBuilder.php::JointPermissionBuilder.rebuildForRole | app/Permissions/PermissionApplicator.php::PermissionApplicator |
| mysql/search_terms | mysql table | database/migrations/2017_03_19_091553_create_search_index_table.php:15, app/Search/SearchTerm.php:7 | entità | app/Search/SearchIndex.php::SearchIndex.insertTerms, app/Search/SearchIndex.php::SearchIndex.deleteEntityTerms | app/Search/SearchRunner.php:177 |
| mysql/references | mysql table | database/migrations/2022_08_17_092941_create_references_table.php:14, app/References/Reference.php:16 | entità | app/References/ReferenceStore.php::ReferenceStore.updateForEntities, app/References/ReferenceStore.php::ReferenceStore.updateForAll | app/References/ReferenceFetcher.php |
| mysql/settings | mysql table | database/migrations/2015_08_30_125859_create_settings_table.php:14, app/Settings/Setting.php:7 | entità | app/Settings/SettingService.php::SettingService.put, app/Settings/SettingService.php::SettingService.remove, app/Settings/SettingService.php::SettingService.deleteUserSettings, app/Console/Commands/UpdateUrlCommand.php::UpdateUrlCommand.handle | app/Settings/SettingService.php::SettingService.loadToLocalCache |
| mysql/sort_rules | mysql table | database/migrations/2025_01_29_180933_create_sort_rules_table.php:14, app/Sorting/SortRule.php:20 | entità | app/Sorting/SortRuleController.php::SortRuleController.store, app/Sorting/SortRuleController.php::SortRuleController.update, app/Sorting/SortRuleController.php::SortRuleController.destroy | app/Sorting/BookSorter.php::BookSorter.runBookAutoSort, app/Console/Commands/AssignSortRuleCommand.php::AssignSortRuleCommand.handle |
| mysql/jobs | mysql table, with QUEUE_CONNECTION database | database/migrations/2021_12_13_152024_create_jobs_table.php:14, app/Config/queue.php:27 | coda | app/Activity/Tools/ActivityLogger.php::ActivityLogger.dispatchWebhooks |  |
| mysql/failed_jobs | mysql table | database/migrations/2021_12_13_152120_create_failed_jobs_table.php:14, app/Config/queue.php:54 | entità |  |  |
| mysql/sessions | mysql table, with SESSION_DRIVER database | database/migrations/2017_01_21_163602_create_sessions_table.php:14, app/Config/session.php:38 | entità |  |  |
| mysql/cache | mysql table, with CACHE_DRIVER database | database/migrations/2017_01_21_163556_create_cache_table.php:14, app/Config/cache.php:43 | entità | app/Entities/Tools/PageContent.php::PageContent.render, app/Uploads/ImageResizer.php::ImageResizer.resizeToThumbnailUrl, app/Api/ApiDocsGenerator.php::ApiDocsGenerator.generateConsideringCache, app/Access/Controllers/Saml2Controller.php::Saml2Controller.startAcs | app/Entities/Tools/PageContent.php::PageContent.render, app/Uploads/ImageResizer.php::ImageResizer.resizeToThumbnailUrl, app/Api/ApiDocsGenerator.php::ApiDocsGenerator.generateConsideringCache, app/Access/Controllers/Saml2Controller.php::Saml2Controller.processAcs |
| files/public uploads | folder public/uploads, with local storage of images | app/Config/filesystems.php:32 | filesystem | app/Uploads/ImageStorageDisk.php::ImageStorageDisk.put | app/Uploads/ImageStorageDisk.php::ImageStorageDisk.get |
| files/secure uploads | folder storage/uploads, attachments and secure images | app/Config/filesystems.php:40, app/Config/filesystems.php:47 | filesystem | app/Uploads/FileStorage.php::FileStorage.uploadFile, app/Uploads/ImageStorageDisk.php::ImageStorageDisk.put | app/Uploads/FileStorage.php::FileStorage.getReadStream, app/Uploads/ImageStorageDisk.php::ImageStorageDisk.response |
| files/cache | folder storage/framework/cache, the default cache | app/Config/cache.php:51 | filesystem | app/Entities/Tools/PageContent.php::PageContent.render, app/Util/HtmlPurifier/ConfiguredHtmlPurifier.php::ConfiguredHtmlPurifier.createCacheFolderIfNeeded | app/Entities/Tools/PageContent.php::PageContent.render |
| files/sessions | folder storage/framework/sessions, the default sessions | app/Config/session.php:29 | filesystem |  |  |
| files/log | file storage/logs/laravel.log | app/Config/logging.php:50 | filesystem | app/Exceptions/Handler.php::Handler.report |  |
| files/dompdf fonts | folder storage/fonts/dompdf | app/Config/exports.php:71 | filesystem | app/Exports/PdfGenerator.php::PdfGenerator.getUserDomPdfFontFamilies | app/Exports/PdfGenerator.php::PdfGenerator.getUserDomPdfFontFamilies |
| files/favicon | file public/favicon.ico | app/Uploads/FaviconHandler.php | filesystem | app/Uploads/FaviconHandler.php::FaviconHandler.saveForUploadedImage, app/Uploads/FaviconHandler.php::FaviconHandler.restoreOriginal | app/App/MetaController.php::MetaController.favicon |
| files/themes | folder themes/{APP_THEME} | app/Config/view.php:17 | filesystem | app/Theming/ThemeModuleManager.php::ThemeModuleManager.addFromZip | app/Theming/ThemeService.php::ThemeService.readThemeActions, app/Theming/ThemeService.php::ThemeService.loadModules, app/Theming/ThemeController.php::ThemeController.publicFile |
| browser/indexeddb last-drawing-save | IndexedDB key | resources/js/services/drawio.ts:23, resources/js/services/store.ts | database | resources/js/services/drawio.ts::drawEventExport | resources/js/services/drawio.ts::attemptRestoreIfExists |
| browser/localStorage unsaved page | localStorage key | resources/js/components/page-editor.js:155 | database | resources/js/components/page-editor.js::saveDraft |  |
| browser/localStorage md-editor-settings | localStorage key | resources/js/markdown/settings.ts:46 | database | resources/js/markdown/settings.ts:65 | resources/js/markdown/settings.ts:46 |
| browser/localStorage custom colours | localStorage key | resources/js/wysiwyg/ui/framework/blocks/color-picker.ts:118 | database | resources/js/wysiwyg/ui/framework/blocks/color-picker.ts:118 | resources/js/wysiwyg/ui/framework/blocks/color-picker.ts:122 |
| browser/sessionStorage code history | sessionStorage key | resources/js/components/code-editor.js:200 | database | resources/js/components/code-editor.js:220 | resources/js/components/code-editor.js:200 |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| .env.example.complete:12, phpunit.xml:19 | APP_ENV | app/Config/app.php:18 |
| .env.example.complete:17, phpunit.xml:20 | APP_DEBUG | app/Config/app.php:23, app/Config/saml2.php:43 |
| .env.example:12, .env.example.complete:22, phpunit.xml:26 | APP_KEY | app/Config/app.php:123 |
| .env.example:21, .env.example.complete:27, docker-compose.yml:23, phpunit.xml:24 | APP_URL | app/Config/app.php:62, app/Config/services.php:23, app/Config/session.php:62, app/Config/session.php:75, app/Config/debugbar.php:131 |
| .env.example.complete:32, phpunit.xml:21 | APP_LANG | app/Config/app.php:107, app/Config/app.php:108 |
| .env.example.complete:37, phpunit.xml:23 | APP_AUTO_LANG_PUBLIC | app/Config/app.php:120 |
| .env.example.complete:45, phpunit.xml:25, composer.json:100 | APP_TIMEZONE | app/Config/app.php:100, app/Config/app.php:102 |
| .env.example.complete:46, phpunit.xml:27 | APP_DISPLAY_TIMEZONE | app/Config/app.php:102 |
| .env.example.complete:51, phpunit.xml:22 | APP_THEME | app/Config/view.php:17 |
| .env.example.complete:59 | APP_PROXIES | app/Config/app.php:162 |
| docker-compose.yml:24, phpunit.xml:36 | DB_CONNECTION | app/Config/database.php:59 |
| .env.example:24, .env.example.complete:64, docker-compose.yml:25 | DB_HOST | app/Config/database.php:43 |
| .env.example.complete:65, docker-compose.yml:26 | DB_PORT | app/Config/database.php:45 |
| .env.example:25, .env.example.complete:66, docker-compose.yml:27 | DB_DATABASE | app/Config/database.php:69 |
| .env.example:26, .env.example.complete:67, docker-compose.yml:28 | DB_USERNAME | app/Config/database.php:70 |
| .env.example:27, .env.example.complete:68, docker-compose.yml:29 | DB_PASSWORD | app/Config/database.php:71 |
|  | DB_SOCKET | app/Config/database.php:72 |
|  | DB_TABLE_PREFIX | app/Config/database.php:79 |
|  | DATABASE_URL | app/Config/database.php:67 |
| docker-compose.yml:30, .forgejo/workflows/test-php.yml:87 | TEST_DATABASE_URL | app/Config/database.php:90 |
| docker-compose.yml:12 | MYSQL_USER | app/Config/database.php:93 |
| docker-compose.yml:13 | MYSQL_PASSWORD | app/Config/database.php:94 |
| .env.example.complete:75 | MYSQL_ATTR_SSL_CA | app/Config/database.php:84 |
| .env.example:38, .env.example.complete:79, docker-compose.yml:31, phpunit.xml:39 | MAIL_DRIVER | app/Config/mail.php:22 |
| .env.example:42, .env.example.complete:80 | MAIL_FROM | app/Config/mail.php:26 |
| .env.example:41, .env.example.complete:81 | MAIL_FROM_NAME | app/Config/mail.php:27 |
| .env.example:49, .env.example.complete:83, docker-compose.yml:32 | MAIL_HOST | app/Config/mail.php:36 |
| .env.example:50, .env.example.complete:84, docker-compose.yml:33, phpunit.xml:40 | MAIL_PORT | app/Config/mail.php:14 |
| .env.example:51, .env.example.complete:85 | MAIL_USERNAME | app/Config/mail.php:38 |
| .env.example:52, .env.example.complete:86 | MAIL_PASSWORD | app/Config/mail.php:39 |
| .env.example:53, .env.example.complete:87 | MAIL_ENCRYPTION | app/Config/mail.php:13 |
| .env.example.complete:88, phpunit.xml:41 | MAIL_VERIFY_SSL | app/Config/mail.php:40 |
| .env.example.complete:90 | MAIL_SENDMAIL_COMMAND | app/Config/mail.php:48 |
|  | MAIL_LOG_CHANNEL | app/Config/mail.php:53 |
| .env.example.complete:94, phpunit.xml:33 | CACHE_DRIVER | app/Config/cache.php:12, app/Config/cache.php:31 |
| .env.example.complete:104 | CACHE_PREFIX | app/Config/cache.php:77 |
| .env.example.complete:110 | MEMCACHED_SERVERS | app/Config/cache.php:14 |
| .env.example.complete:116 | REDIS_SERVERS | app/Config/database.php:13, app/Config/database.php:15 |
|  | REDIS_QUEUE | app/Config/queue.php:36 |
| .env.example.complete:120, phpunit.xml:35 | QUEUE_CONNECTION | app/Config/queue.php:15 |
| .env.example.complete:95, phpunit.xml:34 | SESSION_DRIVER | app/Config/session.php:17 |
| .env.example.complete:98 | SESSION_LIFETIME | app/Config/session.php:20 |
| .env.example.complete:99 | SESSION_COOKIE_NAME | app/Config/session.php:56 |
|  | SESSION_DOMAIN | app/Config/session.php:68 |
| .env.example.complete:100, phpunit.xml:53 | SESSION_SECURE_COOKIE | app/Config/session.php:74 |
| .env.example:34, .env.example.complete:124, phpunit.xml:54 | STORAGE_TYPE | app/Config/filesystems.php:15, app/Config/filesystems.php:18, app/Config/filesystems.php:21 |
| .env.example.complete:129, phpunit.xml:56 | STORAGE_IMAGE_TYPE | app/Config/filesystems.php:18 |
| .env.example.complete:134, phpunit.xml:55 | STORAGE_ATTACHMENT_TYPE | app/Config/filesystems.php:21 |
| .env.example.complete:149 | STORAGE_URL | app/Config/filesystems.php:26 |
| .env.example.complete:137 | STORAGE_S3_KEY | app/Config/filesystems.php:56 |
| .env.example.complete:138 | STORAGE_S3_SECRET | app/Config/filesystems.php:57 |
| .env.example.complete:140 | STORAGE_S3_REGION | app/Config/filesystems.php:58 |
| .env.example.complete:139 | STORAGE_S3_BUCKET | app/Config/filesystems.php:59 |
| .env.example.complete:144 | STORAGE_S3_ENDPOINT | app/Config/filesystems.php:60 |
| .env.example.complete:153, phpunit.xml:42 | AUTH_METHOD | app/Config/auth.php:14, app/Config/auth.php:24 |
| .env.example.complete:157, phpunit.xml:43 | AUTH_AUTO_INITIATE | app/Config/auth.php:18 |
| .env.example.complete:163 | AZURE_* (APP_ID, APP_SECRET, TENANT, AUTO_REGISTER, AUTO_CONFIRM_EMAIL) | app/Config/services.php:72, app/Config/services.php:73, app/Config/services.php:74, app/Config/services.php:77, app/Config/services.php:78 |
| .env.example.complete:169 | DISCORD_* (APP_ID, APP_SECRET, AUTO_REGISTER, AUTO_CONFIRM_EMAIL) | app/Config/services.php:111, app/Config/services.php:112, app/Config/services.php:115, app/Config/services.php:116 |
| .env.example.complete:174 | FACEBOOK_* (APP_ID, APP_SECRET, AUTO_REGISTER, AUTO_CONFIRM_EMAIL) | app/Config/services.php:54, app/Config/services.php:55, app/Config/services.php:58, app/Config/services.php:59 |
| .env.example.complete:179, phpunit.xml:57 | GITHUB_* (APP_ID, APP_SECRET, AUTO_REGISTER, AUTO_CONFIRM_EMAIL) | app/Config/services.php:26, app/Config/services.php:27, app/Config/services.php:30, app/Config/services.php:31 |
| .env.example.complete:184 | GITLAB_* (APP_ID, APP_SECRET, BASE_URI, AUTO_REGISTER, AUTO_CONFIRM_EMAIL) | app/Config/services.php:92, app/Config/services.php:93, app/Config/services.php:95, app/Config/services.php:97, app/Config/services.php:98 |
| .env.example.complete:190, phpunit.xml:61 | GOOGLE_* (APP_ID, APP_SECRET, SELECT_ACCOUNT, AUTO_REGISTER, AUTO_CONFIRM_EMAIL) | app/Config/services.php:35, app/Config/services.php:36, app/Config/services.php:39, app/Config/services.php:40, app/Config/services.php:41 |
| .env.example.complete:196 | OKTA_* (BASE_URL, APP_ID, APP_SECRET, AUTO_REGISTER, AUTO_CONFIRM_EMAIL) | app/Config/services.php:82, app/Config/services.php:83, app/Config/services.php:85, app/Config/services.php:87, app/Config/services.php:88 |
| .env.example.complete:202 | SLACK_* (APP_ID, APP_SECRET, AUTO_REGISTER, AUTO_CONFIRM_EMAIL) | app/Config/services.php:45, app/Config/services.php:46, app/Config/services.php:49, app/Config/services.php:50 |
| .env.example.complete:207 | TWITCH_* (APP_ID, APP_SECRET, AUTO_REGISTER, AUTO_CONFIRM_EMAIL) | app/Config/services.php:102, app/Config/services.php:103, app/Config/services.php:106, app/Config/services.php:107 |
| .env.example.complete:212 | TWITTER_* (APP_ID, APP_SECRET, AUTO_REGISTER, AUTO_CONFIRM_EMAIL) | app/Config/services.php:63, app/Config/services.php:64, app/Config/services.php:67, app/Config/services.php:68 |
| .env.example.complete:219, phpunit.xml:49 | LDAP_* (19 keys, SERVER to THUMBNAIL_ATTRIBUTE) | app/Config/services.php:120, app/Config/services.php:123, app/Config/services.php:124, app/Config/services.php:125, app/Config/services.php:126, app/Config/services.php:138 |
| .env.example.complete:244 | SAML2_* (17 keys, NAME to REMOVE_FROM_GROUPS) | app/Config/saml2.php:3, app/Config/saml2.php:4, app/Config/saml2.php:9, app/Config/saml2.php:30, app/Config/saml2.php:33, app/Config/saml2.php:86, app/Config/saml2.php:91, app/Config/saml2.php:95, app/Config/saml2.php:104, app/Config/saml2.php:114 |
| .env.example.complete:267 | OIDC_* (18 keys, NAME to REMOVE_FROM_GROUPS) | app/Config/oidc.php:6, app/Config/oidc.php:18, app/Config/oidc.php:21, app/Config/oidc.php:25, app/Config/oidc.php:29, app/Config/oidc.php:36, app/Config/oidc.php:37, app/Config/oidc.php:38, app/Config/oidc.php:44 |
| .env.example.complete:287, phpunit.xml:44 | DISABLE_EXTERNAL_SERVICES | app/Config/services.php:14, app/Config/services.php:17 |
| .env.example.complete:293, phpunit.xml:48 | AVATAR_URL | app/Config/services.php:20 |
| .env.example.complete:299 | DRAWIO | app/Config/services.php:17 |
| .env.example.complete:304 | APP_VIEWS_BOOKS | app/Config/setting-defaults.php:44 |
| .env.example.complete:305 | APP_VIEWS_BOOKSHELVES | app/Config/setting-defaults.php:42 |
| .env.example.complete:306 | APP_VIEWS_BOOKSHELF | app/Config/setting-defaults.php:43 |
| .env.example.complete:310, phpunit.xml:73 | APP_DEFAULT_DARK_MODE | app/Config/setting-defaults.php:41 |
| .env.example.complete:315 | REVISION_LIMIT | app/Config/app.php:28 |
| .env.example.complete:323 | RECYCLE_BIN_LIFETIME | app/Config/app.php:35 |
| .env.example.complete:327 | FILE_UPLOAD_SIZE_LIMIT | app/Config/app.php:38 |
| .env.example.complete:332 | EXPORT_PAGE_SIZE | app/Config/exports.php:21 |
| .env.example.complete:340, phpunit.xml:72 | EXPORT_PDF_COMMAND | app/Config/exports.php:30 |
| .env.example.complete:345 | EXPORT_PDF_COMMAND_TIMEOUT | app/Config/exports.php:34 |
| .env.example.complete:352, phpunit.xml:71 | WKHTMLTOPDF | app/Config/exports.php:38 |
| .env.example.complete:359, phpunit.xml:47 | ALLOW_CONTENT_SCRIPTS | app/Config/app.php:48 |
| .env.example.complete:371 | APP_CONTENT_FILTERING | app/Config/app.php:48 |
| .env.example.complete:377 | ALLOW_ROBOTS | app/Config/app.php:58 |
| .env.example.complete:383, phpunit.xml:45 | ALLOW_UNTRUSTED_SERVER_FETCHING | app/Config/app.php:53, app/Config/exports.php:291 |
| .env.example.complete:389, phpunit.xml:30 | ALLOWED_IFRAME_HOSTS | app/Config/app.php:66 |
| .env.example.complete:396, phpunit.xml:31 | ALLOWED_IFRAME_SOURCES | app/Config/app.php:73 |
| .env.example.complete:402, phpunit.xml:28 | ALLOWED_STYLE_SOURCES | app/Config/app.php:78 |
| .env.example.complete:409, phpunit.xml:29 | ALLOWED_IMAGE_SOURCES | app/Config/app.php:84 |
| .env.example.complete:418, phpunit.xml:32 | ALLOWED_SSR_HOSTS | app/Config/app.php:93 |
| .env.example.complete:421 | API_DEFAULT_ITEM_COUNT | app/Config/api.php:15 |
| .env.example.complete:422 | API_MAX_ITEM_COUNT | app/Config/api.php:18 |
| .env.example.complete:425, phpunit.xml:68 | API_REQUESTS_PER_MIN | app/Config/api.php:21 |
| phpunit.xml:41 | LOG_CHANNEL | app/Config/logging.php:23 |
| .env.example.complete:432, phpunit.xml:69 | LOG_FAILED_LOGIN_MESSAGE | app/Config/logging.php:120 |
| .env.example.complete:433, phpunit.xml:70 | LOG_FAILED_LOGIN_CHANNEL | app/Config/logging.php:121 |
| .env.example.complete:441, phpunit.xml:74 | IP_ADDRESS_PRECISION | app/Config/app.php:97 |
| phpunit.xml:37 | BCRYPT_ROUNDS | app/Config/hashing.php:24 |
|  | CLOCKWORK_ENABLE | app/Config/clockwork.php:15 |
| phpunit.xml:66 | DEBUGBAR_ENABLED | app/Config/debugbar.php:17 |
| docker-compose.yml:35 | DEV_PORT | docker-compose.yml:23, docker-compose.yml:35 |
| docker-compose.yml:52 | DEV_MAIL_PORT | docker-compose.yml:52 |
| dev/docker/Dockerfile:39 | APACHE_DOCUMENT_ROOT | dev/docker/Dockerfile:32 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | shell | runner | scope | needs | before | note | in_daodan | from_docs | configured_in | interactive | whole_system | port | port_in | ports | surface | also_in | env | targets | launcher |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | bookstackapp/bookstack |  |  | . | php${{ matrix.php }}, ./vendor/bin/phpunit | ci | dichiarato | .forgejo/workflows/test-php.yml:88 | ./vendor/bin/phpunit | Runs the PHP tests on four PHP versions, on a seeded MySQL database. | yes | phpunit | integration | `{"services": [{"name": "MySQL", "at": ".forgejo/workflows/test-php.yml:69"}], "env": [{"name": "TEST_DATABASE_URL", "at": ".forgejo/workflows/test-php.yml:87"}], "tools": [{"name": "PHP 8.3, 8.4, 8.5, 8.6", "at": ".forgejo/workflows/test-php.yml:47"}, {"name": "PHP extensions gd, mbstring, curl, xml, dom, mysql, ldap, gmp", "at": ".forgejo/workflows/test-php.yml:24"}], "files": [{"name": "phpunit.xml", "at": "phpunit.xml:9"}]}` | `[{"root": ".", "argv": ["composer", "install", "--prefer-dist", "--no-interaction", "--ansi"], "declared_in": ".forgejo/workflows/test-php.yml:63"}, {"root": ".", "argv": ["sudo", "systemctl", "start", "mysql"], "declared_in": ".forgejo/workflows/test-php.yml:69"}, {"root": ".", "argv": ["mysql", "-uroot", "-p$MYSQL_ROOT_PASSWORD", "-e", "CREATE DATABASE IF NOT EXISTS `bookstack-test`;"], "declared_in": ".forgejo/workflows/test-php.yml:73"}, {"root": ".", "argv": ["php${{ matrix.php }}", "artisan", "migrate", "--force", "-n", "--database=mysql_testing"], "declared_in": ".forgejo/workflows/test-php.yml:82"}, {"root": ".", "argv": ["php${{ matrix.php }}", "artisan", "db:seed", "--force", "-n", "--class=DummyContentSeeder", "--database=mysql_testing"], "declared_in": ".forgejo/workflows/test-php.yml:83"}]` | two more steps between, lines 74 to 76, create the database user and its rights; the groups slow and lang are excluded by phpunit.xml | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | bookstackapp/bookstack |  |  | . | phpunit | project | dichiarato | composer.json:76 | "test": "phpunit" | Runs the PHP tests, as composer test. |  | phpunit | integration | `{"services": [{"name": "MySQL", "at": "app/Config/database.php:88"}], "env": [{"name": "TEST_DATABASE_URL", "at": "app/Config/database.php:90"}], "commands": [{"name": "composer refresh-test-database", "at": "dev/docs/php-testing.md:20"}], "files": [{"name": "phpunit.xml", "at": "phpunit.xml:9"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | bookstackapp/bookstack |  |  | . | @php, artisan, test, --recreate-databases | project | dichiarato | composer.json:77 | artisan test --recreate-databases | Runs the PHP tests through artisan, with the databases of parallel runs created again. |  | phpunit | integration | `{"services": [{"name": "MySQL", "at": "app/Config/database.php:88"}]}` |  | @php is Composer's word for the PHP that runs it | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | bookstackapp/bookstack |  |  | . | php, vendor/bin/phpunit | project | dichiarato | dev/docs/php-testing.md:25 | php vendor/bin/phpunit | Runs the PHP tests without Composer. |  | phpunit | integration |  |  |  | not measured | yes | phpunit.xml:7 |  |  |  |  |  |  |  |  |  |  |
| tests | bookstackapp/bookstack |  |  | . | php, vendor/bin/phpunit, --group, slow | project | dichiarato | dev/docs/php-testing.md:44 | --group slow | Runs the slow PHP tests, left out by default. |  | phpunit | integration |  |  |  | not measured | yes | phpunit.xml:14 |  |  |  |  |  |  |  |  |  |  |
| tests | bookstackapp/bookstack |  |  | . | php, vendor/bin/phpunit, --group, lang | project | dichiarato | dev/docs/php-testing.md:47 | --group lang | Checks the list of languages, left out by default. |  | phpunit | unit |  |  |  | not measured | yes | phpunit.xml:15 |  |  |  |  |  |  |  |  |  |  |
| tests | bookstackapp/bookstack |  |  | . | docker-compose, run, app, php, vendor/bin/phpunit | project | dichiarato | dev/docs/development.md:110 | docker-compose run app php vendor/bin/phpunit | Runs the PHP tests in the development container. |  | phpunit | integration | `{"commands": [{"name": "docker-compose run app php artisan migrate --database=mysql_testing", "at": "dev/docs/development.md:103"}, {"name": "docker-compose run app php artisan db:seed --class=DummyContentSeeder --database=mysql_testing", "at": "dev/docs/development.md:104"}], "services": [{"name": "db", "at": "docker-compose.yml:8"}], "tools": [{"name": "Docker Compose", "at": "dev/docs/development.md:78"}]}` |  |  | not measured | yes | docker-compose.yml:18 |  |  |  |  |  |  |  |  |  |  |
| tests | bookstackapp/bookstack |  |  | dev/docker/db-testing | ./run.sh | project | dichiarato | dev/docker/db-testing/readme.md:29 | ./run.sh | Runs the PHP tests on eight MySQL and MariaDB versions, one after the other. | yes | phpunit | integration | `{"tools": [{"name": "podman or docker", "at": "dev/docker/db-testing/run.sh:19"}]}` |  | it tests a branch cloned from the repository host, not the checkout; after a failure it asks whether to go on | not measured | yes | dev/docker/db-testing/run.sh:40 | yes |  |  |  |  |  |  |  |  |  |
| tests | bookstackapp/bookstack |  | dev/docker/db-testing/run.sh | dev/docker/db-testing | $APP_RUN, vendor/bin/phpunit | project | dichiarato | dev/docker/db-testing/run.sh:70 | vendor/bin/phpunit | Runs the PHP tests on one database version. | yes | phpunit | integration | `{"env": [{"name": "TEST_DATABASE_URL", "at": "dev/docker/db-testing/run.sh:67"}], "services": [{"name": "bs-dbtest-db", "at": "dev/docker/db-testing/run.sh:59"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | .@npm |  |  | . | npm, run, test:ci | ci | dichiarato | .forgejo/workflows/test-js.yml:32 | npm run test:ci | Runs the Jest tests of the browser code. |  | jest | unit | `{"tools": [{"name": "node 24", "at": ".forgejo/workflows/test-js.yml:21"}]}` | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".forgejo/workflows/test-js.yml:26"}, {"root": ".", "argv": ["npm", "run", "ts:lint"], "declared_in": ".forgejo/workflows/test-js.yml:29"}]` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | .@npm |  |  | . | jest | project | dichiarato | package.json:18 | "test": "jest" | Runs the Jest tests, as npm test. |  | jest | unit | `{"files": [{"name": "jest.config.ts", "at": "jest.config.ts"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | .@npm |  |  | . | jest, --maxWorkers=1 | project | dichiarato | package.json:19 | jest --maxWorkers=1 | Runs the Jest tests one file at a time, as npm run test:ci. |  | jest | unit |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| starts |  |  |  | . | docker-compose, up | project | dichiarato | dev/docs/development.md:86 | docker-compose up | Starts the PHP server, MySQL, the asset watcher and the mail catcher for local work. |  |  |  | `{"files": [{"name": ".env", "at": "dev/docs/development.md:83"}], "env": [{"name": "APP_KEY", "at": "dev/docs/development.md:83"}, {"name": "APP_ENV", "at": "dev/docs/development.md:83"}, {"name": "DEV_PORT", "at": "docker-compose.yml:35"}, {"name": "DEV_MAIL_PORT", "at": "docker-compose.yml:52"}], "commands": [{"name": "chgrp -R docker storage", "at": "dev/docs/development.md:85"}], "tools": [{"name": "Docker and Docker Compose", "at": "dev/docs/development.md:78"}]}` |  | its first start builds the image and runs the migrations, which create the first administrator | not measured | yes | docker-compose.yml:7 |  | yes | 8080 | docker-compose.yml:35 | `[{"service": "app", "port": 8080, "port_in": "docker-compose.yml:35"}, {"service": "mailhog", "port": 8025, "port_in": "docker-compose.yml:52"}]` | web |  |  |  |  |
| starts | bookstackapp/bookstack | Website |  | . | /app/dev/docker/entrypoint.app.sh | project | dichiarato | docker-compose.yml:39 | /app/dev/docker/entrypoint.app.sh | Prepares and starts the server in its container; with words it runs them instead. |  |  |  | `{"services": [{"name": "db", "at": "docker-compose.yml:8"}], "env": [{"name": "APP_KEY", "at": "dev/docs/development.md:83"}, {"name": "DB_HOST", "at": "docker-compose.yml:25"}, {"name": "DB_DATABASE", "at": "docker-compose.yml:27"}, {"name": "DB_USERNAME", "at": "docker-compose.yml:28"}, {"name": "DB_PASSWORD", "at": "docker-compose.yml:29"}]}` |  | port 8080 of the host is port 80 of the container | not measured |  |  |  |  | 8080 | docker-compose.yml:35 |  | web |  |  |  |  |
| starts | bookstackapp/bookstack | Website | dev/docker/entrypoint.app.sh | . | apache2-foreground | project | dichiarato | dev/docker/entrypoint.app.sh:14 | apache2-foreground | Starts Apache with PHP on the public folder. |  |  |  |  |  |  | not measured |  |  |  |  | 8080 | docker-compose.yml:35 |  | web |  |  |  |  |
| builds | .@npm |  |  | . | npm-run-all, --parallel, build:*:watch | project | dichiarato | package.json:12 | "dev": "npm-run-all --parallel build:*:watch" | Builds the browser code and the styles at every change and reloads the page, as npm run dev or npm run watch. |  |  |  |  |  |  | not measured |  |  |  |  | 8000 | dev/build/livereload.js:9 |  |  | package.json:13 |  |  |  |
| builds | .@npm |  |  | . | node, dev/build/esbuild.mjs, watch | project | dichiarato | package.json:8 | node dev/build/esbuild.mjs watch | Builds the browser code at every change and serves the live reload events. |  |  |  |  |  |  | not measured |  |  |  |  | 8000 | dev/build/livereload.js:9 |  |  |  |  |  |  |
| builds | .@npm |  |  | . | /app/dev/docker/entrypoint.node.sh | project | dichiarato | docker-compose.yml:48 | /app/dev/docker/entrypoint.node.sh | Installs the packages and watches the assets in the node container. |  |  |  |  |  | the compose file publishes no port of this container | not measured |  |  |  |  | 8000 | dev/build/livereload.js:9 |  |  |  |  |  |  |
| builds | .@npm |  | dev/docker/entrypoint.node.sh | . | npm, run, watch | project | dichiarato | dev/docker/entrypoint.node.sh:8 | npm run watch | Watches the assets. |  |  |  |  |  |  | not measured |  |  |  |  | 8000 | dev/build/livereload.js:9 |  |  |  | `{"SHELL": "/bin/sh"}` |  |  |
| builds | .@npm |  |  | . | npm-run-all, --parallel, build:*:dev | project | dichiarato | package.json:10 | build:*:dev | Builds the browser code and the styles for development, as npm run build. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | .@npm |  |  | . | npm-run-all, --parallel, build:*:production | project | dichiarato | package.json:11 | build:*:production | Builds and minifies the browser code and the styles, as npm run production. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | .@npm |  |  | . | sass, ./resources/sass:./public/dist, --embed-sources | project | dichiarato | package.json:4 | build:css:dev | Builds the styles. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | .@npm |  |  | . | sass, ./resources/sass:./public/dist, --watch, --embed-sources | project | dichiarato | package.json:5 | build:css:watch | Builds the styles at every change. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | .@npm |  |  | . | sass, ./resources/sass:./public/dist, -s, compressed | project | dichiarato | package.json:6 | build:css:production | Builds the compressed styles. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | .@npm |  |  | . | node, dev/build/esbuild.mjs | project | dichiarato | package.json:7 | build:js:dev | Builds the five bundles of the browser code. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | .@npm |  |  | . | node, dev/build/esbuild.mjs, production | project | dichiarato | package.json:9 | esbuild.mjs production | Builds the five bundles, minified. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | bookstackapp/bookstack |  | dev/docker/db-testing/run.sh | dev/docker/db-testing | $ENGINE, build, --no-cache, --build-arg, BRANCH="$BRANCH", -t, bookstack:db-testing, . | project | dichiarato | dev/docker/db-testing/run.sh:32 | bookstack:db-testing | Builds the image of the database compatibility run from a branch of the repository host. | yes |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | bookstackapp/bookstack |  |  | . | composer, install, --prefer-dist, --no-interaction, --ansi | ci | dichiarato | .forgejo/workflows/test-php.yml:63 | composer install --prefer-dist | Installs the PHP dependencies. |  |  |  | `{"env": [{"name": "COMPOSER_AUTH", "at": ".forgejo/workflows/test-php.yml:65"}]}` |  | Composer's scripts run artisan commands after it (composer.json lines 82 to 98) | not measured |  |  |  |  |  |  |  |  | .forgejo/workflows/test-migrations.yml:61, .forgejo/workflows/analyse-php.yml:40 |  |  |  |
| prepares | bookstackapp/bookstack |  |  | . | php${{ matrix.php }}, artisan, migrate, --force, -n, --database=mysql_testing | ci | dichiarato | .forgejo/workflows/test-php.yml:82 | artisan migrate --force -n | Creates the tables of the test database, with the first administrator. | yes |  |  | `{"services": [{"name": "MySQL", "at": ".forgejo/workflows/test-php.yml:69"}], "env": [{"name": "TEST_DATABASE_URL", "at": ".forgejo/workflows/test-php.yml:80"}]}` | `[{"root": ".", "argv": ["composer", "install", "--prefer-dist", "--no-interaction", "--ansi"], "declared_in": ".forgejo/workflows/test-php.yml:63"}, {"root": ".", "argv": ["sudo", "systemctl", "start", "mysql"], "declared_in": ".forgejo/workflows/test-php.yml:69"}]` | in test-migrations.yml the same words are the test of the migrations, on MariaDB | not measured |  |  |  |  |  |  |  |  | .forgejo/workflows/test-migrations.yml:69, .forgejo/workflows/test-migrations.yml:81 |  |  |  |
| prepares | bookstackapp/bookstack |  |  | . | php${{ matrix.php }}, artisan, migrate:rollback, --force, -n, --database=mysql_testing | ci | dichiarato | .forgejo/workflows/test-migrations.yml:75 | migrate:rollback | Undoes the migrations, to prove that they can be undone. | yes |  |  | `{"services": [{"name": "MariaDB", "at": ".forgejo/workflows/test-migrations.yml:24"}], "env": [{"name": "TEST_DATABASE_URL", "at": ".forgejo/workflows/test-migrations.yml:73"}]}` | `[{"root": ".", "argv": ["php${{ matrix.php }}", "artisan", "migrate", "--force", "-n", "--database=mysql_testing"], "declared_in": ".forgejo/workflows/test-migrations.yml:69"}]` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | bookstackapp/bookstack |  |  | . | php${{ matrix.php }}, artisan, db:seed, --force, -n, --class=DummyContentSeeder, --database=mysql_testing | ci | dichiarato | .forgejo/workflows/test-php.yml:83 | --class=DummyContentSeeder | Fills the test database with an editor, a viewer, content and an API token. | yes |  |  | `{"env": [{"name": "TEST_DATABASE_URL", "at": ".forgejo/workflows/test-php.yml:80"}], "commands": [{"name": "artisan migrate", "at": ".forgejo/workflows/test-php.yml:82"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | bookstackapp/bookstack |  | dev/docker/entrypoint.app.sh | . | composer, install | project | dichiarato | dev/docker/entrypoint.app.sh:10 | composer install | Installs the PHP dependencies. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | bookstackapp/bookstack |  | dev/docker/entrypoint.app.sh | . | php, artisan, migrate, --database=mysql, --force | project | dichiarato | dev/docker/entrypoint.app.sh:12 | migrate --database=mysql --force | Creates or updates the tables; the first migration creates the first administrator. |  |  |  | `{"services": [{"name": "db", "at": "dev/docker/entrypoint.app.sh:11"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | bookstackapp/bookstack |  | dev/docker/entrypoint.app.sh | . | chown, -R, www-data, storage, public/uploads, bootstrap/cache | project | dichiarato | dev/docker/entrypoint.app.sh:13 | chown -R www-data | Lets the web server write to the folders it needs. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | bookstackapp/bookstack |  | dev/docker/Dockerfile | . | docker-php-ext-install, -j$(nproc), pdo_mysql, gd, ldap, zip | project | dichiarato | dev/docker/Dockerfile:23 | docker-php-ext-install | Installs the PHP extensions in the development image. | yes |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | bookstackapp/bookstack |  |  | . | composer, refresh-test-database | project | dichiarato | dev/docs/php-testing.md:20 | composer refresh-test-database | Creates the test database's tables again and fills them. |  |  |  | `{"services": [{"name": "MySQL", "at": "app/Config/database.php:88"}]}` |  |  | not measured | yes | composer.json:99 |  |  |  |  |  |  |  |  |  |  |
| prepares | bookstackapp/bookstack |  | composer.json | . | @php, artisan, migrate:refresh, --database=mysql_testing | project | dichiarato | composer.json:101 | migrate:refresh | Creates the test database's tables again. |  |  |  | `{"env": [{"name": "APP_TIMEZONE", "at": "composer.json:100"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | bookstackapp/bookstack |  | composer.json | . | @php, artisan, db:seed, --class=DummyContentSeeder, --database=mysql_testing | project | dichiarato | composer.json:102 | db:seed --class=DummyContentSeeder | Fills the test database with an editor, a viewer, content and an API token. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | bookstackapp/bookstack |  |  | . | docker-compose, run, app, php, artisan, migrate, --database=mysql_testing | project | dichiarato | dev/docs/development.md:103 | artisan migrate --database=mysql_testing | Creates the tables of the test database in the development containers. |  |  |  |  |  |  | not measured | yes | docker-compose.yml:18 |  |  |  |  |  |  |  |  |  |  |
| prepares | bookstackapp/bookstack |  |  | . | docker-compose, run, app, php, artisan, db:seed, --class=DummyContentSeeder, --database=mysql_testing | project | dichiarato | dev/docs/development.md:104 | db:seed --class=DummyContentSeeder | Fills the test database in the development containers. |  |  |  |  |  |  | not measured | yes | docker-compose.yml:18 |  |  |  |  |  |  |  |  |  |  |
| prepares | bookstackapp/bookstack |  |  | . | chgrp, -R, docker, storage | project | dichiarato | dev/docs/development.md:85 | chgrp -R docker storage | Keeps the host's access to the storage folder that the container takes over. |  |  |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |
| prepares | bookstackapp/bookstack |  | composer.json | . | @php, -r, file_exists('.env') \|\| copy('.env.example', '.env'); | project | dichiarato | composer.json:87 | copy('.env.example', '.env') | Creates the configuration file from its template, when Composer creates the project. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | bookstackapp/bookstack |  | composer.json | . | @php, artisan, key:generate, --ansi | project | dichiarato | composer.json:90 | artisan key:generate | Writes a new APP_KEY in the configuration file, when Composer creates the project. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | bookstackapp/bookstack |  | composer.json | . | @php, artisan, package:discover, --ansi | project | dichiarato | composer.json:84 | artisan package:discover | Registers the Laravel packages, after Composer writes its autoloader. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | bookstackapp/bookstack |  | composer.json | . | @php, artisan, cache:clear | project | dichiarato | composer.json:96 | artisan cache:clear | Empties the cache, after an install. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | bookstackapp/bookstack |  | composer.json | . | @php, artisan, view:clear | project | dichiarato | composer.json:97 | artisan view:clear | Removes the compiled views, after an install. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | bookstackapp/bookstack |  |  | . | php, artisan, bookstack:create-admin | project | dichiarato | app/Console/Commands/CreateAdminCommand.php:19 | bookstack:create-admin | Creates an administrator account, or with --initial changes the one of the migrations. |  |  |  | `{"services": [{"name": "MySQL", "at": "app/Config/database.php:65"}], "commands": [{"name": "php artisan migrate", "at": "dev/docker/entrypoint.app.sh:12"}]}` |  | it asks what its options --email, --name and --password do not give; --generate-password prints a random password | not measured |  |  | yes |  |  |  |  |  |  |  |  |  |
| prepares | bookstackapp/bookstack |  | dev/docker/db-testing/run.sh | dev/docker/db-testing | $APP_RUN, artisan, migrate, --force, --database=mysql_testing | project | dichiarato | dev/docker/db-testing/run.sh:68 | artisan migrate --force | Creates the tables on one database version. | yes |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | bookstackapp/bookstack |  | dev/docker/db-testing/run.sh | dev/docker/db-testing | $APP_RUN, artisan, db:seed, --force, --class=DummyContentSeeder, --database=mysql_testing | project | dichiarato | dev/docker/db-testing/run.sh:69 | db:seed --force | Fills one database version. | yes |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | .@npm |  |  | . | npm, ci | ci | dichiarato | .forgejo/workflows/test-js.yml:26 | npm ci | Installs the npm packages of the lockfile. |  |  |  | `{"files": [{"name": "package-lock.json", "at": "package-lock.json"}]}` |  | .npmrc turns off the packages' install scripts | not measured |  |  |  |  |  |  |  |  | .forgejo/workflows/lint-js.yml:24 |  |  |  |
| prepares | .@npm |  | dev/docker/entrypoint.node.sh | . | npm, install | project | dichiarato | dev/docker/entrypoint.node.sh:5 | npm install | Installs the npm packages in the node container. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | .@npm |  | dev/docker/entrypoint.node.sh | . | npm, rebuild, node-sass | project | dichiarato | dev/docker/entrypoint.node.sh:6 | npm rebuild node-sass | Rebuilds node-sass, a package that the manifest no longer has. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | .@npm |  |  | . | npm, install | project | dichiarato | dev/docs/development.md:14 | npm install | Installs the npm packages for local work. |  |  |  |  |  |  | not measured | yes | package.json:21 |  |  |  |  |  |  |  |  |  |  |
| prepares | .@npm |  |  | . | chown, -R, $USER:$USER, bootstrap/cache, storage, public/uploads | project | dichiarato | package.json:14 | chown -R $USER:$USER | Gives the folders the server writes back to the current user. | yes |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  | bookstackapp/bookstack |  |
| debug | bookstackapp/bookstack |  |  | . |  | project | dichiarato | dev/docker/php/conf.d/xdebug.ini:4 | xdebug.mode=debug | Every request in the development container connects to the editor's debugger. |  |  |  | `{"commands": [{"name": "docker-compose up", "at": "dev/docs/development.md:86"}], "files": [{"name": "the mount of the Xdebug configuration", "at": "docker-compose.yml:38"}], "tools": [{"name": "an editor that listens for Xdebug on port 9090", "at": "dev/docs/development.md:115"}]}` |  | the project's folder is /app in the container, so the editor maps it | not measured |  |  |  |  |  |  |  |  |  |  |  | `{"tool": "xdebug", "type": "php", "request": "the server connects to the editor", "mode": "debug", "client_host": "host.docker.internal", "client_port": 9090, "start_with_request": "yes"}` |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | port | surface | before | rests_on | needs | note | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | bookstackapp/bookstack | Website | . | php, artisan, serve | proposal | proposto | Starts the server on the host, without containers. | The project is a Laravel application with the standard artisan and public/index.php, and artisan serve is Laravel's own local server. |  | web | `[{"root": ".", "argv": ["composer", "install"], "declared_in": "dev/docker/entrypoint.app.sh:10"}, {"root": ".", "argv": ["cp", ".env.example", ".env"], "declared_in": "composer.json:87"}, {"root": ".", "argv": ["php", "artisan", "key:generate"], "declared_in": ".env.example:11"}, {"root": ".", "argv": ["php", "artisan", "migrate"], "declared_in": "dev/docker/entrypoint.app.sh:12"}, {"root": ".", "argv": ["npm", "install"], "declared_in": "dev/docs/development.md:14"}, {"root": ".", "argv": ["npm", "run", "build"], "declared_in": "dev/docs/development.md:17"}]` | artisan:33, composer.json:25, public/index.php:18 | `{"services": [{"name": "MySQL", "at": "app/Config/database.php:65"}], "env": [{"name": "APP_KEY", "at": ".env.example:12"}, {"name": "APP_URL", "at": ".env.example:21"}, {"name": "DB_HOST", "at": ".env.example:24"}, {"name": "DB_DATABASE", "at": ".env.example:25"}, {"name": "DB_USERNAME", "at": ".env.example:26"}, {"name": "DB_PASSWORD", "at": ".env.example:27"}]}` | APP_URL must be the address it is opened at, because every address is built from it | not measured |
| prepares | bookstackapp/bookstack |  | . | php, artisan, db:seed, --class=LargeContentSeeder | proposal | proposto | Fills the database with one book of fifty chapters and five thousand pages. | The seeder class exists and db:seed with its class is how the project runs the other one. |  |  |  | database/seeders/LargeContentSeeder.php:13, dev/docker/db-testing/run.sh:69 | `{"services": [{"name": "MySQL", "at": "app/Config/database.php:65"}]}` |  | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| APP_ENV | The environment name: production, local or testing. | no | bookstackapp/bookstack | starts, tests | app/Config/app.php:18 | no | app/Config/app.php:18 | `[{"where": "template", "at": ".env.example.complete:12", "how": "literal"}, {"where": "script", "at": "phpunit.xml:19", "how": "literal"}]` |  |
| APP_DEBUG | Shows the details of errors. | no | bookstackapp/bookstack | starts, tests | app/Config/app.php:23 | no | app/Config/app.php:23 | `[{"where": "template", "at": ".env.example.complete:17", "how": "literal"}, {"where": "script", "at": "phpunit.xml:20", "how": "literal"}]` |  |
| APP_KEY | The key of everything the application encrypts; key:generate writes one. | yes | bookstackapp/bookstack | starts, tests | app/Config/app.php:123 | yes |  | `[{"where": "template", "at": ".env.example:12", "how": "literal"}, {"where": "template", "at": ".env.example.complete:22", "how": "literal"}, {"where": "script", "at": "phpunit.xml:26", "how": "literal"}]` |  |
| APP_URL | The address of the instance, from which every address and sign-in callback is built. | no | bookstackapp/bookstack | starts, tests | app/Config/app.php:62 | no | app/Config/app.php:62 | `[{"where": "template", "at": ".env.example:21", "how": "literal"}, {"where": "template", "at": ".env.example.complete:27", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:23", "how": "reference"}, {"where": "script", "at": "phpunit.xml:24", "how": "literal"}]` |  |
| APP_LANG | The default language. | no | bookstackapp/bookstack | starts, tests | app/Config/app.php:107 | no | app/Config/app.php:107 | `[{"where": "template", "at": ".env.example.complete:32", "how": "literal"}, {"where": "script", "at": "phpunit.xml:21", "how": "literal"}]` |  |
| APP_AUTO_LANG_PUBLIC | Follows the browser's language for guests. | no | bookstackapp/bookstack | starts, tests | app/Config/app.php:120 | no | app/Config/app.php:120 | `[{"where": "template", "at": ".env.example.complete:37", "how": "literal"}, {"where": "script", "at": "phpunit.xml:23", "how": "literal"}]` |  |
| APP_TIMEZONE | The time zone of stored dates. | no | bookstackapp/bookstack | starts, tests, prepares | app/Config/app.php:100 | no | app/Config/app.php:100 | `[{"where": "template", "at": ".env.example.complete:45", "how": "literal"}, {"where": "script", "at": "phpunit.xml:25", "how": "literal"}, {"where": "script", "at": "composer.json:100", "how": "literal"}]` |  |
| APP_DISPLAY_TIMEZONE | The time zone of shown dates. | no | bookstackapp/bookstack | starts, tests | app/Config/app.php:102 | no | app/Config/app.php:102 | `[{"where": "template", "at": ".env.example.complete:46", "how": "literal"}, {"where": "script", "at": "phpunit.xml:27", "how": "literal"}]` |  |
| APP_THEME | The folder of the active theme. | no | bookstackapp/bookstack | starts, tests | app/Config/view.php:17 | no | app/Config/view.php:17 | `[{"where": "template", "at": ".env.example.complete:51", "how": "literal"}, {"where": "script", "at": "phpunit.xml:22", "how": "literal"}]` | a custom theme |
| APP_PROXIES | The proxies whose headers are trusted. | no | bookstackapp/bookstack | starts | app/Config/app.php:162 | no | app/Config/app.php:162 | `[{"where": "template", "at": ".env.example.complete:59", "how": "literal"}]` |  |
| DB_CONNECTION | The database connection to use: mysql or mysql_testing. | no | bookstackapp/bookstack | starts, tests | app/Config/database.php:59 | no | app/Config/database.php:59 | `[{"where": "compose", "at": "docker-compose.yml:24", "how": "literal"}, {"where": "script", "at": "phpunit.xml:36", "how": "literal"}]` |  |
| DB_HOST | The database host, with an optional port. | no | bookstackapp/bookstack | starts, prepares | app/Config/database.php:43 | no | app/Config/database.php:43 | `[{"where": "template", "at": ".env.example:24", "how": "literal"}, {"where": "template", "at": ".env.example.complete:64", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:25", "how": "literal"}]` |  |
| DB_PORT | The database port. | no | bookstackapp/bookstack | starts, tests, prepares | app/Config/database.php:45 | no | app/Config/database.php:45 | `[{"where": "template", "at": ".env.example.complete:65", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:26", "how": "literal"}]` |  |
| DB_DATABASE | The database name; the default is a placeholder, so a real one is given. | no | bookstackapp/bookstack | starts, prepares | app/Config/database.php:69 | no | app/Config/database.php:69 | `[{"where": "template", "at": ".env.example:25", "how": "literal"}, {"where": "template", "at": ".env.example.complete:66", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:27", "how": "literal"}]` |  |
| DB_USERNAME | The database user; the default is a placeholder, so a real one is given. | no | bookstackapp/bookstack | starts, prepares | app/Config/database.php:70 | no | app/Config/database.php:70 | `[{"where": "template", "at": ".env.example:26", "how": "literal"}, {"where": "template", "at": ".env.example.complete:67", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:28", "how": "literal"}]` |  |
| DB_PASSWORD | The database password; empty by default. | yes | bookstackapp/bookstack | starts, prepares | app/Config/database.php:71 | no | app/Config/database.php:71 | `[{"where": "template", "at": ".env.example:27", "how": "literal"}, {"where": "template", "at": ".env.example.complete:68", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:29", "how": "literal"}]` |  |
| DB_SOCKET | A database socket instead of a host. | no | bookstackapp/bookstack | starts, prepares | app/Config/database.php:72 | no | app/Config/database.php:72 |  |  |
| DB_TABLE_PREFIX | A prefix of every table. | no | bookstackapp/bookstack | starts, prepares | app/Config/database.php:79 | no | app/Config/database.php:79 |  |  |
| DATABASE_URL | The whole database address, with its password, instead of the single values. | yes | bookstackapp/bookstack | starts, prepares | app/Config/database.php:67 | no |  |  |  |
| TEST_DATABASE_URL | The address of the test database; without it, the host 127.0.0.1 and the database bookstack-test. | yes | bookstackapp/bookstack | tests, prepares | app/Config/database.php:90 | no |  | `[{"where": "compose", "at": "docker-compose.yml:30", "how": "literal"}, {"where": "ci", "at": ".forgejo/workflows/test-php.yml:80", "how": "literal"}, {"where": "ci", "at": ".forgejo/workflows/test-php.yml:87", "how": "literal"}, {"where": "ci", "at": ".forgejo/workflows/test-migrations.yml:67", "how": "literal"}, {"where": "script", "at": "dev/docker/db-testing/run.sh:67", "how": "literal"}, {"where": "docs", "at": "dev/docs/php-testing.md:17", "how": "literal"}]` |  |
| MYSQL_DATABASE | The database the MySQL container creates. | no |  | starts, tests | docker-compose.yml:11 | yes |  | `[{"where": "compose", "at": "docker-compose.yml:11", "how": "literal"}, {"where": "script", "at": "dev/docker/db-testing/run.sh:60", "how": "literal"}]` |  |
| MYSQL_USER | The user of the MySQL container and of the test database. | no | bookstackapp/bookstack | starts, tests | app/Config/database.php:93 | no | app/Config/database.php:93 | `[{"where": "compose", "at": "docker-compose.yml:12", "how": "literal"}, {"where": "script", "at": "dev/docker/db-testing/run.sh:61", "how": "literal"}]` |  |
| MYSQL_PASSWORD | The password of the MySQL container's user and of the test database. | yes | bookstackapp/bookstack | starts, tests | app/Config/database.php:94 | no | app/Config/database.php:94 | `[{"where": "compose", "at": "docker-compose.yml:13", "how": "literal"}, {"where": "script", "at": "dev/docker/db-testing/run.sh:62", "how": "literal"}]` |  |
| MYSQL_RANDOM_ROOT_PASSWORD | Asks the MySQL container for a random root password; a switch, not a password. | no |  | starts | docker-compose.yml:14 | yes |  | `[{"where": "compose", "at": "docker-compose.yml:14", "how": "literal"}]` |  |
| MYSQL_ROOT_PASSWORD | The root password of the databases of the compatibility run. | yes |  | tests | dev/docker/db-testing/run.sh:63 | yes |  | `[{"where": "script", "at": "dev/docker/db-testing/run.sh:63", "how": "literal"}]` |  |
| MARIADB_USER | The user of the migration tests' MariaDB. | no |  | tests | .forgejo/workflows/test-migrations.yml:35 | yes |  | `[{"where": "ci", "at": ".forgejo/workflows/test-migrations.yml:35", "how": "literal"}]` |  |
| MARIADB_PASSWORD | The password of the migration tests' MariaDB. | yes |  | tests | .forgejo/workflows/test-migrations.yml:36 | yes |  | `[{"where": "ci", "at": ".forgejo/workflows/test-migrations.yml:36", "how": "literal"}]` |  |
| MARIADB_DATABASE | The database of the migration tests' MariaDB. | no |  | tests | .forgejo/workflows/test-migrations.yml:37 | yes |  | `[{"where": "ci", "at": ".forgejo/workflows/test-migrations.yml:37", "how": "literal"}]` |  |
| MARIADB_ROOT_PASSWORD | The root password of the migration tests' MariaDB. | yes |  | tests | .forgejo/workflows/test-migrations.yml:38 | yes |  | `[{"where": "ci", "at": ".forgejo/workflows/test-migrations.yml:38", "how": "literal"}]` |  |
| MYSQL_ATTR_SSL_CA | The certificate file of the database connection. | no | bookstackapp/bookstack | starts, prepares | app/Config/database.php:84 | no |  | `[{"where": "template", "at": ".env.example.complete:75", "how": "literal"}]` | encrypted database connection |
| MAIL_DRIVER | How e-mails leave: smtp or sendmail. | no | bookstackapp/bookstack | starts, tests | app/Config/mail.php:22 | no | app/Config/mail.php:22 | `[{"where": "template", "at": ".env.example:38", "how": "literal"}, {"where": "template", "at": ".env.example.complete:79", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:31", "how": "literal"}, {"where": "script", "at": "phpunit.xml:39", "how": "literal"}]` |  |
| MAIL_FROM | The sender's address. | no | bookstackapp/bookstack | starts | app/Config/mail.php:26 | no | app/Config/mail.php:26 | `[{"where": "template", "at": ".env.example:42", "how": "literal"}, {"where": "template", "at": ".env.example.complete:80", "how": "literal"}]` |  |
| MAIL_FROM_NAME | The sender's name. | no | bookstackapp/bookstack | starts | app/Config/mail.php:27 | no | app/Config/mail.php:27 | `[{"where": "template", "at": ".env.example:41", "how": "literal"}, {"where": "template", "at": ".env.example.complete:81", "how": "literal"}]` |  |
| MAIL_HOST | The mail server's host. | no | bookstackapp/bookstack | starts | app/Config/mail.php:36 | no | app/Config/mail.php:36 | `[{"where": "template", "at": ".env.example:49", "how": "literal"}, {"where": "template", "at": ".env.example.complete:83", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:32", "how": "literal"}]` | outgoing e-mail |
| MAIL_PORT | The mail server's port. | no | bookstackapp/bookstack | starts, tests | app/Config/mail.php:14 | no | app/Config/mail.php:14 | `[{"where": "template", "at": ".env.example:50", "how": "literal"}, {"where": "template", "at": ".env.example.complete:84", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:33", "how": "literal"}, {"where": "script", "at": "phpunit.xml:40", "how": "literal"}]` | outgoing e-mail |
| MAIL_USERNAME | The mail server's user. | no | bookstackapp/bookstack | starts | app/Config/mail.php:38 | no |  | `[{"where": "template", "at": ".env.example:51", "how": "empty"}, {"where": "template", "at": ".env.example.complete:85", "how": "empty"}]` | outgoing e-mail |
| MAIL_PASSWORD | The mail server's password. | yes | bookstackapp/bookstack | starts | app/Config/mail.php:39 | no |  | `[{"where": "template", "at": ".env.example:52", "how": "empty"}, {"where": "template", "at": ".env.example.complete:86", "how": "empty"}]` | outgoing e-mail |
| MAIL_ENCRYPTION | Requires TLS to the mail server. | no | bookstackapp/bookstack | starts | app/Config/mail.php:13 | no | app/Config/mail.php:13 | `[{"where": "template", "at": ".env.example:53", "how": "empty"}, {"where": "template", "at": ".env.example.complete:87", "how": "empty"}]` |  |
| MAIL_VERIFY_SSL | Checks the mail server's certificate. | no | bookstackapp/bookstack | starts, tests | app/Config/mail.php:40 | no | app/Config/mail.php:40 | `[{"where": "template", "at": ".env.example.complete:88", "how": "literal"}, {"where": "script", "at": "phpunit.xml:41", "how": "literal"}]` |  |
| MAIL_SENDMAIL_COMMAND | The sendmail command. | no | bookstackapp/bookstack | starts | app/Config/mail.php:48 | no | app/Config/mail.php:48 | `[{"where": "template", "at": ".env.example.complete:90", "how": "literal"}]` |  |
| MAIL_LOG_CHANNEL | The log channel of e-mails written to the log. | no | bookstackapp/bookstack | starts | app/Config/mail.php:53 | no |  |  |  |
| CACHE_DRIVER | Where the cache is kept: file, database, memcached or redis. | no | bookstackapp/bookstack | starts, tests | app/Config/cache.php:31 | no | app/Config/cache.php:31 | `[{"where": "template", "at": ".env.example.complete:94", "how": "literal"}, {"where": "script", "at": "phpunit.xml:33", "how": "literal"}]` |  |
| CACHE_PREFIX | The prefix of the cache's keys. | no | bookstackapp/bookstack | starts | app/Config/cache.php:77 | no | app/Config/cache.php:77 | `[{"where": "template", "at": ".env.example.complete:104", "how": "literal"}]` |  |
| MEMCACHED_SERVERS | The Memcached servers. | no | bookstackapp/bookstack | starts | app/Config/cache.php:14 | no | app/Config/cache.php:14 | `[{"where": "template", "at": ".env.example.complete:110", "how": "literal"}]` | Memcached cache and sessions |
| REDIS_SERVERS | The Redis servers, each with an optional password. | yes | bookstackapp/bookstack | starts | app/Config/database.php:13 | no | app/Config/database.php:13 | `[{"where": "template", "at": ".env.example.complete:116", "how": "literal"}]` | Redis cache, sessions and queue |
| REDIS_QUEUE | The name of the Redis queue. | no | bookstackapp/bookstack | starts | app/Config/queue.php:36 | no | app/Config/queue.php:36 |  |  |
| QUEUE_CONNECTION | Where jobs wait: sync (at once), database or redis. | no | bookstackapp/bookstack | starts, tests | app/Config/queue.php:15 | no | app/Config/queue.php:15 | `[{"where": "template", "at": ".env.example.complete:120", "how": "literal"}, {"where": "script", "at": "phpunit.xml:35", "how": "literal"}]` |  |
| SESSION_DRIVER | Where sessions are kept. | no | bookstackapp/bookstack | starts, tests | app/Config/session.php:17 | no | app/Config/session.php:17 | `[{"where": "template", "at": ".env.example.complete:95", "how": "literal"}, {"where": "script", "at": "phpunit.xml:34", "how": "literal"}]` |  |
| SESSION_LIFETIME | Minutes of a session. | no | bookstackapp/bookstack | starts | app/Config/session.php:20 | no | app/Config/session.php:20 | `[{"where": "template", "at": ".env.example.complete:98", "how": "literal"}]` |  |
| SESSION_COOKIE_NAME | The session cookie's name. | no | bookstackapp/bookstack | starts | app/Config/session.php:56 | no | app/Config/session.php:56 | `[{"where": "template", "at": ".env.example.complete:99", "how": "literal"}]` |  |
| SESSION_DOMAIN | The session cookie's domain. | no | bookstackapp/bookstack | starts | app/Config/session.php:68 | no | app/Config/session.php:68 |  |  |
| SESSION_SECURE_COOKIE | Sends the cookie on HTTPS only; by default it follows APP_URL. | no | bookstackapp/bookstack | starts, tests | app/Config/session.php:74 | no | app/Config/session.php:75 | `[{"where": "template", "at": ".env.example.complete:100", "how": "literal"}, {"where": "script", "at": "phpunit.xml:53", "how": "literal"}]` |  |
| STORAGE_TYPE | Where uploads are kept: local, local_secure, local_secure_restricted or s3. | no | bookstackapp/bookstack | starts, tests | app/Config/filesystems.php:15 | no | app/Config/filesystems.php:15 | `[{"where": "template", "at": ".env.example:34", "how": "literal"}, {"where": "template", "at": ".env.example.complete:124", "how": "literal"}, {"where": "script", "at": "phpunit.xml:54", "how": "literal"}]` |  |
| STORAGE_IMAGE_TYPE | Where images are kept, where different. | no | bookstackapp/bookstack | starts, tests | app/Config/filesystems.php:18 | no | app/Config/filesystems.php:18 | `[{"where": "template", "at": ".env.example.complete:129", "how": "literal"}, {"where": "script", "at": "phpunit.xml:56", "how": "literal"}]` |  |
| STORAGE_ATTACHMENT_TYPE | Where attachments are kept, where different. | no | bookstackapp/bookstack | starts, tests | app/Config/filesystems.php:21 | no | app/Config/filesystems.php:21 | `[{"where": "template", "at": ".env.example.complete:134", "how": "literal"}, {"where": "script", "at": "phpunit.xml:55", "how": "literal"}]` |  |
| STORAGE_S3_KEY | The S3 access key. | yes | bookstackapp/bookstack | starts | app/Config/filesystems.php:56 | no | app/Config/filesystems.php:56 | `[{"where": "template", "at": ".env.example.complete:137", "how": "literal"}]` | S3 storage |
| STORAGE_S3_SECRET | The S3 secret key. | yes | bookstackapp/bookstack | starts | app/Config/filesystems.php:57 | no | app/Config/filesystems.php:57 | `[{"where": "template", "at": ".env.example.complete:138", "how": "literal"}]` | S3 storage |
| STORAGE_S3_BUCKET | The S3 bucket. | no | bookstackapp/bookstack | starts | app/Config/filesystems.php:59 | no | app/Config/filesystems.php:59 | `[{"where": "template", "at": ".env.example.complete:139", "how": "literal"}]` | S3 storage |
| STORAGE_S3_REGION | The S3 region. | no | bookstackapp/bookstack | starts | app/Config/filesystems.php:58 | no | app/Config/filesystems.php:58 | `[{"where": "template", "at": ".env.example.complete:140", "how": "literal"}]` | S3 storage |
| STORAGE_S3_ENDPOINT | The address of an S3-compatible service. | no | bookstackapp/bookstack | starts | app/Config/filesystems.php:60 | no | app/Config/filesystems.php:60 | `[{"where": "template", "at": ".env.example.complete:144", "how": "literal"}]` | S3-compatible storage |
| STORAGE_URL | The public address of the images. | no | bookstackapp/bookstack | starts | app/Config/filesystems.php:26 | no | app/Config/filesystems.php:26 | `[{"where": "template", "at": ".env.example.complete:149", "how": "literal"}]` |  |
| AUTH_METHOD | The sign-in method: standard, ldap, saml2 or oidc. | no | bookstackapp/bookstack | starts, tests | app/Config/auth.php:14 | no | app/Config/auth.php:14 | `[{"where": "template", "at": ".env.example.complete:153", "how": "literal"}, {"where": "script", "at": "phpunit.xml:42", "how": "literal"}]` |  |
| AUTH_AUTO_INITIATE | Starts the single sign-on without a click. | no | bookstackapp/bookstack | starts, tests | app/Config/auth.php:18 | no | app/Config/auth.php:18 | `[{"where": "template", "at": ".env.example.complete:157", "how": "literal"}, {"where": "script", "at": "phpunit.xml:43", "how": "literal"}]` |  |
| AZURE_APP_ID | The application id at Microsoft. | no | bookstackapp/bookstack | starts | app/Config/services.php:72 | no | app/Config/services.php:72 | `[{"where": "template", "at": ".env.example.complete:163", "how": "empty"}]` | sign-in with Microsoft Entra ID |
| AZURE_APP_SECRET | The application secret at Microsoft. | yes | bookstackapp/bookstack | starts | app/Config/services.php:73 | no | app/Config/services.php:73 | `[{"where": "template", "at": ".env.example.complete:164", "how": "empty"}]` | sign-in with Microsoft Entra ID |
| AZURE_TENANT | The Microsoft tenant. | no | bookstackapp/bookstack | starts | app/Config/services.php:74 | no | app/Config/services.php:74 | `[{"where": "template", "at": ".env.example.complete:165", "how": "empty"}]` | sign-in with Microsoft Entra ID |
| AZURE_AUTO_REGISTER | Registers a person at the first sign-in with Microsoft. | no | bookstackapp/bookstack | starts | app/Config/services.php:77 | no | app/Config/services.php:77 | `[{"where": "template", "at": ".env.example.complete:166", "how": "literal"}]` |  |
| AZURE_AUTO_CONFIRM_EMAIL | Trusts the e-mail that Microsoft gives. | no | bookstackapp/bookstack | starts | app/Config/services.php:78 | no | app/Config/services.php:78 | `[{"where": "template", "at": ".env.example.complete:167", "how": "literal"}]` |  |
| DISCORD_APP_ID | The application id at Discord. | no | bookstackapp/bookstack | starts | app/Config/services.php:111 | no |  | `[{"where": "template", "at": ".env.example.complete:169", "how": "empty"}]` | sign-in with Discord |
| DISCORD_APP_SECRET | The application secret at Discord. | yes | bookstackapp/bookstack | starts | app/Config/services.php:112 | no |  | `[{"where": "template", "at": ".env.example.complete:170", "how": "empty"}]` | sign-in with Discord |
| DISCORD_AUTO_REGISTER | Registers a person at the first sign-in with Discord. | no | bookstackapp/bookstack | starts | app/Config/services.php:115 | no | app/Config/services.php:115 | `[{"where": "template", "at": ".env.example.complete:171", "how": "literal"}]` |  |
| DISCORD_AUTO_CONFIRM_EMAIL | Trusts the e-mail that Discord gives. | no | bookstackapp/bookstack | starts | app/Config/services.php:116 | no | app/Config/services.php:116 | `[{"where": "template", "at": ".env.example.complete:172", "how": "literal"}]` |  |
| FACEBOOK_APP_ID | The application id at Facebook. | no | bookstackapp/bookstack | starts | app/Config/services.php:54 | no | app/Config/services.php:54 | `[{"where": "template", "at": ".env.example.complete:174", "how": "empty"}]` | sign-in with Facebook |
| FACEBOOK_APP_SECRET | The application secret at Facebook. | yes | bookstackapp/bookstack | starts | app/Config/services.php:55 | no | app/Config/services.php:55 | `[{"where": "template", "at": ".env.example.complete:175", "how": "empty"}]` | sign-in with Facebook |
| FACEBOOK_AUTO_REGISTER | Registers a person at the first sign-in with Facebook. | no | bookstackapp/bookstack | starts | app/Config/services.php:58 | no | app/Config/services.php:58 | `[{"where": "template", "at": ".env.example.complete:176", "how": "literal"}]` |  |
| FACEBOOK_AUTO_CONFIRM_EMAIL | Trusts the e-mail that Facebook gives. | no | bookstackapp/bookstack | starts | app/Config/services.php:59 | no | app/Config/services.php:59 | `[{"where": "template", "at": ".env.example.complete:177", "how": "literal"}]` |  |
| GITHUB_APP_ID | The application id at GitHub. | no | bookstackapp/bookstack | starts, tests | app/Config/services.php:26 | no | app/Config/services.php:26 | `[{"where": "template", "at": ".env.example.complete:179", "how": "empty"}, {"where": "script", "at": "phpunit.xml:57", "how": "literal"}]` | sign-in with GitHub |
| GITHUB_APP_SECRET | The application secret at GitHub. | yes | bookstackapp/bookstack | starts, tests | app/Config/services.php:27 | no | app/Config/services.php:27 | `[{"where": "template", "at": ".env.example.complete:180", "how": "empty"}, {"where": "script", "at": "phpunit.xml:58", "how": "literal"}]` | sign-in with GitHub |
| GITHUB_AUTO_REGISTER | Registers a person at the first sign-in with GitHub. | no | bookstackapp/bookstack | starts, tests | app/Config/services.php:30 | no | app/Config/services.php:30 | `[{"where": "template", "at": ".env.example.complete:181", "how": "literal"}, {"where": "script", "at": "phpunit.xml:59", "how": "empty"}]` |  |
| GITHUB_AUTO_CONFIRM_EMAIL | Trusts the e-mail that GitHub gives. | no | bookstackapp/bookstack | starts, tests | app/Config/services.php:31 | no | app/Config/services.php:31 | `[{"where": "template", "at": ".env.example.complete:182", "how": "literal"}, {"where": "script", "at": "phpunit.xml:60", "how": "empty"}]` |  |
| GITLAB_APP_ID | The application id at GitLab. | no | bookstackapp/bookstack | starts | app/Config/services.php:92 | no |  | `[{"where": "template", "at": ".env.example.complete:184", "how": "empty"}]` | sign-in with GitLab |
| GITLAB_APP_SECRET | The application secret at GitLab. | yes | bookstackapp/bookstack | starts | app/Config/services.php:93 | no |  | `[{"where": "template", "at": ".env.example.complete:185", "how": "empty"}]` | sign-in with GitLab |
| GITLAB_BASE_URI | The address of a self-hosted GitLab. | no | bookstackapp/bookstack | starts | app/Config/services.php:95 | no |  | `[{"where": "template", "at": ".env.example.complete:186", "how": "empty"}]` | sign-in with a self-hosted GitLab |
| GITLAB_AUTO_REGISTER | Registers a person at the first sign-in with GitLab. | no | bookstackapp/bookstack | starts | app/Config/services.php:97 | no | app/Config/services.php:97 | `[{"where": "template", "at": ".env.example.complete:187", "how": "literal"}]` |  |
| GITLAB_AUTO_CONFIRM_EMAIL | Trusts the e-mail that GitLab gives. | no | bookstackapp/bookstack | starts | app/Config/services.php:98 | no | app/Config/services.php:98 | `[{"where": "template", "at": ".env.example.complete:188", "how": "literal"}]` |  |
| GOOGLE_APP_ID | The application id at Google. | no | bookstackapp/bookstack | starts, tests | app/Config/services.php:35 | no | app/Config/services.php:35 | `[{"where": "template", "at": ".env.example.complete:190", "how": "empty"}, {"where": "script", "at": "phpunit.xml:61", "how": "literal"}]` | sign-in with Google |
| GOOGLE_APP_SECRET | The application secret at Google. | yes | bookstackapp/bookstack | starts, tests | app/Config/services.php:36 | no | app/Config/services.php:36 | `[{"where": "template", "at": ".env.example.complete:191", "how": "empty"}, {"where": "script", "at": "phpunit.xml:62", "how": "literal"}]` | sign-in with Google |
| GOOGLE_SELECT_ACCOUNT | Asks Google for the account at each sign-in. | no | bookstackapp/bookstack | starts, tests | app/Config/services.php:41 | no | app/Config/services.php:41 | `[{"where": "template", "at": ".env.example.complete:192", "how": "literal"}, {"where": "script", "at": "phpunit.xml:65", "how": "empty"}]` |  |
| GOOGLE_AUTO_REGISTER | Registers a person at the first sign-in with Google. | no | bookstackapp/bookstack | starts, tests | app/Config/services.php:39 | no | app/Config/services.php:39 | `[{"where": "template", "at": ".env.example.complete:193", "how": "literal"}, {"where": "script", "at": "phpunit.xml:63", "how": "empty"}]` |  |
| GOOGLE_AUTO_CONFIRM_EMAIL | Trusts the e-mail that Google gives. | no | bookstackapp/bookstack | starts, tests | app/Config/services.php:40 | no | app/Config/services.php:40 | `[{"where": "template", "at": ".env.example.complete:194", "how": "literal"}, {"where": "script", "at": "phpunit.xml:64", "how": "empty"}]` |  |
| OKTA_BASE_URL | The address of the Okta organization. | no | bookstackapp/bookstack | starts | app/Config/services.php:85 | no |  | `[{"where": "template", "at": ".env.example.complete:196", "how": "empty"}]` | sign-in with Okta |
| OKTA_APP_ID | The application id at Okta. | no | bookstackapp/bookstack | starts | app/Config/services.php:82 | no |  | `[{"where": "template", "at": ".env.example.complete:197", "how": "empty"}]` | sign-in with Okta |
| OKTA_APP_SECRET | The application secret at Okta. | yes | bookstackapp/bookstack | starts | app/Config/services.php:83 | no |  | `[{"where": "template", "at": ".env.example.complete:198", "how": "empty"}]` | sign-in with Okta |
| OKTA_AUTO_REGISTER | Registers a person at the first sign-in with Okta. | no | bookstackapp/bookstack | starts | app/Config/services.php:87 | no | app/Config/services.php:87 | `[{"where": "template", "at": ".env.example.complete:199", "how": "literal"}]` |  |
| OKTA_AUTO_CONFIRM_EMAIL | Trusts the e-mail that Okta gives. | no | bookstackapp/bookstack | starts | app/Config/services.php:88 | no | app/Config/services.php:88 | `[{"where": "template", "at": ".env.example.complete:200", "how": "literal"}]` |  |
| SLACK_APP_ID | The application id at Slack. | no | bookstackapp/bookstack | starts | app/Config/services.php:45 | no | app/Config/services.php:45 | `[{"where": "template", "at": ".env.example.complete:202", "how": "empty"}]` | sign-in with Slack |
| SLACK_APP_SECRET | The application secret at Slack. | yes | bookstackapp/bookstack | starts | app/Config/services.php:46 | no | app/Config/services.php:46 | `[{"where": "template", "at": ".env.example.complete:203", "how": "empty"}]` | sign-in with Slack |
| SLACK_AUTO_REGISTER | Registers a person at the first sign-in with Slack. | no | bookstackapp/bookstack | starts | app/Config/services.php:49 | no | app/Config/services.php:49 | `[{"where": "template", "at": ".env.example.complete:204", "how": "literal"}]` |  |
| SLACK_AUTO_CONFIRM_EMAIL | Trusts the e-mail that Slack gives. | no | bookstackapp/bookstack | starts | app/Config/services.php:50 | no | app/Config/services.php:50 | `[{"where": "template", "at": ".env.example.complete:205", "how": "literal"}]` |  |
| TWITCH_APP_ID | The application id at Twitch. | no | bookstackapp/bookstack | starts | app/Config/services.php:102 | no |  | `[{"where": "template", "at": ".env.example.complete:207", "how": "empty"}]` | sign-in with Twitch |
| TWITCH_APP_SECRET | The application secret at Twitch. | yes | bookstackapp/bookstack | starts | app/Config/services.php:103 | no |  | `[{"where": "template", "at": ".env.example.complete:208", "how": "empty"}]` | sign-in with Twitch |
| TWITCH_AUTO_REGISTER | Registers a person at the first sign-in with Twitch. | no | bookstackapp/bookstack | starts | app/Config/services.php:106 | no | app/Config/services.php:106 | `[{"where": "template", "at": ".env.example.complete:209", "how": "literal"}]` |  |
| TWITCH_AUTO_CONFIRM_EMAIL | Trusts the e-mail that Twitch gives. | no | bookstackapp/bookstack | starts | app/Config/services.php:107 | no | app/Config/services.php:107 | `[{"where": "template", "at": ".env.example.complete:210", "how": "literal"}]` |  |
| TWITTER_APP_ID | The application id at X. | no | bookstackapp/bookstack | starts | app/Config/services.php:63 | no | app/Config/services.php:63 | `[{"where": "template", "at": ".env.example.complete:212", "how": "empty"}]` | sign-in with X |
| TWITTER_APP_SECRET | The application secret at X. | yes | bookstackapp/bookstack | starts | app/Config/services.php:64 | no | app/Config/services.php:64 | `[{"where": "template", "at": ".env.example.complete:213", "how": "empty"}]` | sign-in with X |
| TWITTER_AUTO_REGISTER | Registers a person at the first sign-in with X. | no | bookstackapp/bookstack | starts | app/Config/services.php:67 | no | app/Config/services.php:67 | `[{"where": "template", "at": ".env.example.complete:214", "how": "literal"}]` |  |
| TWITTER_AUTO_CONFIRM_EMAIL | Trusts the e-mail that X gives. | no | bookstackapp/bookstack | starts | app/Config/services.php:68 | no | app/Config/services.php:68 | `[{"where": "template", "at": ".env.example.complete:215", "how": "literal"}]` |  |
| LDAP_SERVER | The directory's address. | no | bookstackapp/bookstack | starts | app/Config/services.php:120 | no | app/Config/services.php:120 | `[{"where": "template", "at": ".env.example.complete:219", "how": "empty"}]` | sign-in with LDAP |
| LDAP_BASE_DN | Where users are searched. | no | bookstackapp/bookstack | starts | app/Config/services.php:125 | no | app/Config/services.php:125 | `[{"where": "template", "at": ".env.example.complete:220", "how": "empty"}]` | sign-in with LDAP |
| LDAP_DN | The system account that searches. | no | bookstackapp/bookstack | starts | app/Config/services.php:123 | no | app/Config/services.php:123 | `[{"where": "template", "at": ".env.example.complete:221", "how": "empty"}]` | sign-in with LDAP |
| LDAP_PASS | The password of the system account. | yes | bookstackapp/bookstack | starts | app/Config/services.php:124 | no | app/Config/services.php:124 | `[{"where": "template", "at": ".env.example.complete:222", "how": "empty"}]` | sign-in with LDAP |
| LDAP_USER_FILTER | The search of a user. | no | bookstackapp/bookstack | starts | app/Config/services.php:126 | no | app/Config/services.php:126 | `[{"where": "template", "at": ".env.example.complete:223", "how": "literal"}]` |  |
| LDAP_VERSION | The LDAP version. | no | bookstackapp/bookstack | starts, tests | app/Config/services.php:127 | no | app/Config/services.php:127 | `[{"where": "template", "at": ".env.example.complete:224", "how": "literal"}, {"where": "script", "at": "phpunit.xml:50", "how": "literal"}]` |  |
| LDAP_START_TLS | Encrypts the LDAP connection. | no | bookstackapp/bookstack | starts, tests | app/Config/services.php:137 | no | app/Config/services.php:137 | `[{"where": "template", "at": ".env.example.complete:225", "how": "literal"}, {"where": "script", "at": "phpunit.xml:49", "how": "literal"}]` |  |
| LDAP_TLS_INSECURE | Skips the check of the directory's certificate. | no | bookstackapp/bookstack | starts | app/Config/services.php:135 | no | app/Config/services.php:135 | `[{"where": "template", "at": ".env.example.complete:226", "how": "literal"}]` |  |
| LDAP_TLS_CA_CERT | The certificate file or folder of the directory. | no | bookstackapp/bookstack | starts | app/Config/services.php:136 | no | app/Config/services.php:136 | `[{"where": "template", "at": ".env.example.complete:227", "how": "literal"}]` |  |
| LDAP_ID_ATTRIBUTE | The attribute that identifies a user. | no | bookstackapp/bookstack | starts | app/Config/services.php:128 | no | app/Config/services.php:128 | `[{"where": "template", "at": ".env.example.complete:228", "how": "literal"}]` |  |
| LDAP_EMAIL_ATTRIBUTE | The attribute of the e-mail. | no | bookstackapp/bookstack | starts | app/Config/services.php:129 | no | app/Config/services.php:129 | `[{"where": "template", "at": ".env.example.complete:229", "how": "literal"}]` |  |
| LDAP_DISPLAY_NAME_ATTRIBUTE | The attribute of the name. | no | bookstackapp/bookstack | starts | app/Config/services.php:130 | no | app/Config/services.php:130 | `[{"where": "template", "at": ".env.example.complete:230", "how": "literal"}]` |  |
| LDAP_THUMBNAIL_ATTRIBUTE | The attribute of the avatar. | no | bookstackapp/bookstack | starts | app/Config/services.php:138 | no | app/Config/services.php:138 | `[{"where": "template", "at": ".env.example.complete:231", "how": "empty"}]` | avatar from the directory |
| LDAP_FOLLOW_REFERRALS | Follows the directory's referrals. | no | bookstackapp/bookstack | starts | app/Config/services.php:131 | no | app/Config/services.php:131 | `[{"where": "template", "at": ".env.example.complete:232", "how": "literal"}]` |  |
| LDAP_DUMP_USER_DETAILS | Shows the directory's details of a user, to find errors. | no | bookstackapp/bookstack | starts, tests | app/Config/services.php:121 | no | app/Config/services.php:121 | `[{"where": "template", "at": ".env.example.complete:233", "how": "literal"}, {"where": "script", "at": "phpunit.xml:51", "how": "literal"}]` |  |
| LDAP_USER_TO_GROUPS | Gives roles from the directory's groups. | no | bookstackapp/bookstack | starts | app/Config/services.php:132 | no | app/Config/services.php:132 | `[{"where": "template", "at": ".env.example.complete:237", "how": "literal"}]` | roles from the directory's groups |
| LDAP_GROUP_ATTRIBUTE | The attribute of the groups. | no | bookstackapp/bookstack | starts | app/Config/services.php:133 | no | app/Config/services.php:133 | `[{"where": "template", "at": ".env.example.complete:238", "how": "literal"}]` |  |
| LDAP_REMOVE_FROM_GROUPS | Removes the roles that no group gives. | no | bookstackapp/bookstack | starts | app/Config/services.php:134 | no | app/Config/services.php:134 | `[{"where": "template", "at": ".env.example.complete:239", "how": "literal"}]` |  |
| LDAP_DUMP_USER_GROUPS | Shows the directory's groups of a user, to find errors. | no | bookstackapp/bookstack | starts, tests | app/Config/services.php:122 | no | app/Config/services.php:122 | `[{"where": "template", "at": ".env.example.complete:240", "how": "literal"}, {"where": "script", "at": "phpunit.xml:52", "how": "literal"}]` |  |
| SAML2_NAME | The name on the sign-in button. | no | bookstackapp/bookstack | starts | app/Config/saml2.php:9 | no | app/Config/saml2.php:9 | `[{"where": "template", "at": ".env.example.complete:244", "how": "literal"}]` |  |
| SAML2_EMAIL_ATTRIBUTE | The attribute of the e-mail. | no | bookstackapp/bookstack | starts | app/Config/saml2.php:15 | no | app/Config/saml2.php:15 | `[{"where": "template", "at": ".env.example.complete:245", "how": "literal"}]` |  |
| SAML2_DISPLAY_NAME_ATTRIBUTES | The attributes of the name. | no | bookstackapp/bookstack | starts | app/Config/saml2.php:17 | no | app/Config/saml2.php:17 | `[{"where": "template", "at": ".env.example.complete:246", "how": "literal"}]` |  |
| SAML2_EXTERNAL_ID_ATTRIBUTE | The attribute that identifies a user. | no | bookstackapp/bookstack | starts | app/Config/saml2.php:19 | no | app/Config/saml2.php:19 | `[{"where": "template", "at": ".env.example.complete:247", "how": "empty"}]` |  |
| SAML2_IDP_ENTITYID | The identity provider's id, or the address of its metadata. | no | bookstackapp/bookstack | starts | app/Config/saml2.php:91 | no | app/Config/saml2.php:91 | `[{"where": "template", "at": ".env.example.complete:248", "how": "empty"}]` | sign-in with SAML 2.0 |
| SAML2_IDP_SSO | The provider's sign-in address. | no | bookstackapp/bookstack | starts | app/Config/saml2.php:95 | no | app/Config/saml2.php:95 | `[{"where": "template", "at": ".env.example.complete:249", "how": "empty"}]` | sign-in with SAML 2.0 |
| SAML2_IDP_SLO | The provider's sign-out address. | no | bookstackapp/bookstack | starts | app/Config/saml2.php:104 | no | app/Config/saml2.php:104 | `[{"where": "template", "at": ".env.example.complete:250", "how": "empty"}]` | single sign-out with SAML 2.0 |
| SAML2_IDP_x509 | The provider's public certificate. | no | bookstackapp/bookstack | starts | app/Config/saml2.php:114 | no | app/Config/saml2.php:114 | `[{"where": "template", "at": ".env.example.complete:251", "how": "empty"}]` | sign-in with SAML 2.0 |
| SAML2_ONELOGIN_OVERRIDES | Any other setting of the SAML library, as JSON. | no | bookstackapp/bookstack | starts | app/Config/saml2.php:33 | no | app/Config/saml2.php:33 | `[{"where": "template", "at": ".env.example.complete:252", "how": "empty"}]` |  |
| SAML2_DUMP_USER_DETAILS | Shows the provider's details of a user, to find errors. | no | bookstackapp/bookstack | starts | app/Config/saml2.php:12 | no | app/Config/saml2.php:12 | `[{"where": "template", "at": ".env.example.complete:253", "how": "literal"}]` |  |
| SAML2_AUTOLOAD_METADATA | Reads the provider's settings from its metadata. | no | bookstackapp/bookstack | starts | app/Config/saml2.php:30 | no | app/Config/saml2.php:30 | `[{"where": "template", "at": ".env.example.complete:254", "how": "literal"}]` |  |
| SAML2_IDP_AUTHNCONTEXT | The authentication context asked of the provider. | no | bookstackapp/bookstack | starts | app/Config/saml2.php:3 | no | app/Config/saml2.php:3 | `[{"where": "template", "at": ".env.example.complete:255", "how": "literal"}]` |  |
| SAML2_SP_x509 | The instance's own public certificate. | no | bookstackapp/bookstack | starts | app/Config/saml2.php:4 | no | app/Config/saml2.php:4 | `[{"where": "template", "at": ".env.example.complete:256", "how": "empty"}]` | signed SAML requests |
| SAML2_SP_x509_KEY | The instance's own private key. | yes | bookstackapp/bookstack | starts | app/Config/saml2.php:86 | no | app/Config/saml2.php:86 | `[{"where": "template", "at": ".env.example.complete:257", "how": "empty"}]` | signed SAML requests |
| SAML2_USER_TO_GROUPS | Gives roles from the provider's groups. | no | bookstackapp/bookstack | starts | app/Config/saml2.php:23 | no | app/Config/saml2.php:23 | `[{"where": "template", "at": ".env.example.complete:261", "how": "literal"}]` | roles from the provider's groups |
| SAML2_GROUP_ATTRIBUTE | The attribute of the groups. | no | bookstackapp/bookstack | starts | app/Config/saml2.php:25 | no | app/Config/saml2.php:25 | `[{"where": "template", "at": ".env.example.complete:262", "how": "literal"}]` |  |
| SAML2_REMOVE_FROM_GROUPS | Removes the roles that no group gives. | no | bookstackapp/bookstack | starts | app/Config/saml2.php:27 | no | app/Config/saml2.php:27 | `[{"where": "template", "at": ".env.example.complete:263", "how": "literal"}]` |  |
| OIDC_NAME | The name on the sign-in button. | no | bookstackapp/bookstack | starts | app/Config/oidc.php:6 | no | app/Config/oidc.php:6 | `[{"where": "template", "at": ".env.example.complete:267", "how": "literal"}]` |  |
| OIDC_DISPLAY_NAME_CLAIMS | The claims of the name. | no | bookstackapp/bookstack | starts | app/Config/oidc.php:12 | no | app/Config/oidc.php:12 | `[{"where": "template", "at": ".env.example.complete:268", "how": "literal"}]` |  |
| OIDC_CLIENT_ID | The client id at the provider. | no | bookstackapp/bookstack | starts | app/Config/oidc.php:18 | no | app/Config/oidc.php:18 | `[{"where": "template", "at": ".env.example.complete:269", "how": "empty"}]` | sign-in with OpenID Connect |
| OIDC_CLIENT_SECRET | The client secret at the provider. | yes | bookstackapp/bookstack | starts | app/Config/oidc.php:21 | no | app/Config/oidc.php:21 | `[{"where": "template", "at": ".env.example.complete:270", "how": "empty"}]` | sign-in with OpenID Connect |
| OIDC_ISSUER | The provider's address, which must be https. | no | bookstackapp/bookstack | starts | app/Config/oidc.php:25 | no | app/Config/oidc.php:25 | `[{"where": "template", "at": ".env.example.complete:271", "how": "empty"}]` | sign-in with OpenID Connect |
| OIDC_ISSUER_DISCOVER | Reads the endpoints and keys from the provider. | no | bookstackapp/bookstack | starts | app/Config/oidc.php:29 | no | app/Config/oidc.php:29 | `[{"where": "template", "at": ".env.example.complete:272", "how": "literal"}]` |  |
| OIDC_PUBLIC_KEY | The provider's public signing key. | no | bookstackapp/bookstack | starts | app/Config/oidc.php:33 | no | app/Config/oidc.php:33 | `[{"where": "template", "at": ".env.example.complete:273", "how": "empty"}]` | sign-in with OpenID Connect without discovery |
| OIDC_AUTH_ENDPOINT | The authorization endpoint. | no | bookstackapp/bookstack | starts | app/Config/oidc.php:36 | no | app/Config/oidc.php:36 | `[{"where": "template", "at": ".env.example.complete:274", "how": "empty"}]` | sign-in with OpenID Connect without discovery |
| OIDC_TOKEN_ENDPOINT | The token endpoint. | no | bookstackapp/bookstack | starts | app/Config/oidc.php:37 | no | app/Config/oidc.php:37 | `[{"where": "template", "at": ".env.example.complete:275", "how": "empty"}]` | sign-in with OpenID Connect without discovery |
| OIDC_USERINFO_ENDPOINT | The userinfo endpoint. | no | bookstackapp/bookstack | starts | app/Config/oidc.php:38 | no | app/Config/oidc.php:38 | `[{"where": "template", "at": ".env.example.complete:276", "how": "empty"}]` |  |
| OIDC_ADDITIONAL_SCOPES | More scopes to ask for. | no | bookstackapp/bookstack | starts | app/Config/oidc.php:48 | no | app/Config/oidc.php:48 | `[{"where": "template", "at": ".env.example.complete:277", "how": "empty"}]` |  |
| OIDC_DUMP_USER_DETAILS | Shows the provider's details of a user, to find errors. | no | bookstackapp/bookstack | starts | app/Config/oidc.php:9 | no | app/Config/oidc.php:9 | `[{"where": "template", "at": ".env.example.complete:278", "how": "literal"}]` |  |
| OIDC_USER_TO_GROUPS | Gives roles from the provider's groups. | no | bookstackapp/bookstack | starts | app/Config/oidc.php:58 | no | app/Config/oidc.php:58 | `[{"where": "template", "at": ".env.example.complete:279", "how": "literal"}]` | roles from the provider's groups |
| OIDC_GROUPS_CLAIM | The claim of the groups. | no | bookstackapp/bookstack | starts | app/Config/oidc.php:60 | no | app/Config/oidc.php:60 | `[{"where": "template", "at": ".env.example.complete:280", "how": "literal"}]` |  |
| OIDC_REMOVE_FROM_GROUPS | Removes the roles that no group gives. | no | bookstackapp/bookstack | starts | app/Config/oidc.php:62 | no | app/Config/oidc.php:62 | `[{"where": "template", "at": ".env.example.complete:281", "how": "literal"}]` |  |
| OIDC_EXTERNAL_ID_CLAIM | The claim that identifies a user. | no | bookstackapp/bookstack | starts | app/Config/oidc.php:15 | no | app/Config/oidc.php:15 | `[{"where": "template", "at": ".env.example.complete:282", "how": "literal"}]` |  |
| OIDC_END_SESSION_ENDPOINT | The sign-out endpoint, or whether to use the discovered one. | no | bookstackapp/bookstack | starts | app/Config/oidc.php:44 | no | app/Config/oidc.php:44 | `[{"where": "template", "at": ".env.example.complete:283", "how": "literal"}]` | single sign-out with OpenID Connect |
| OIDC_FETCH_AVATAR | Downloads the picture of the provider as the avatar. | no | bookstackapp/bookstack | starts | app/Config/oidc.php:54 | no | app/Config/oidc.php:54 |  | avatar from the provider |
| DISABLE_EXTERNAL_SERVICES | Turns off Gravatar and diagrams.net. | no | bookstackapp/bookstack | starts, tests | app/Config/services.php:14 | no | app/Config/services.php:14 | `[{"where": "template", "at": ".env.example.complete:287", "how": "literal"}, {"where": "script", "at": "phpunit.xml:44", "how": "literal"}]` |  |
| AVATAR_URL | The source of avatars; empty means Gravatar. | no | bookstackapp/bookstack | starts, tests | app/Config/services.php:20 | no | app/Config/services.php:20 | `[{"where": "template", "at": ".env.example.complete:293", "how": "empty"}, {"where": "script", "at": "phpunit.xml:48", "how": "empty"}]` |  |
| DRAWIO | Turns the drawing editor off, or names another instance of it. | no | bookstackapp/bookstack | starts | app/Config/services.php:17 | no | app/Config/services.php:17 | `[{"where": "template", "at": ".env.example.complete:299", "how": "literal"}]` |  |
| APP_VIEWS_BOOKS | The default view of the books: list or grid. | no | bookstackapp/bookstack | starts | app/Config/setting-defaults.php:44 | no | app/Config/setting-defaults.php:44 | `[{"where": "template", "at": ".env.example.complete:304", "how": "literal"}]` |  |
| APP_VIEWS_BOOKSHELVES | The default view of the shelves. | no | bookstackapp/bookstack | starts | app/Config/setting-defaults.php:42 | no | app/Config/setting-defaults.php:42 | `[{"where": "template", "at": ".env.example.complete:305", "how": "literal"}]` |  |
| APP_VIEWS_BOOKSHELF | The default view of one shelf. | no | bookstackapp/bookstack | starts | app/Config/setting-defaults.php:43 | no | app/Config/setting-defaults.php:43 | `[{"where": "template", "at": ".env.example.complete:306", "how": "literal"}]` |  |
| APP_DEFAULT_DARK_MODE | Dark mode by default. | no | bookstackapp/bookstack | starts, tests | app/Config/setting-defaults.php:41 | no | app/Config/setting-defaults.php:41 | `[{"where": "template", "at": ".env.example.complete:310", "how": "literal"}, {"where": "script", "at": "phpunit.xml:73", "how": "literal"}]` |  |
| REVISION_LIMIT | How many revisions of a page are kept. | no | bookstackapp/bookstack | starts | app/Config/app.php:28 | no | app/Config/app.php:28 | `[{"where": "template", "at": ".env.example.complete:315", "how": "literal"}]` |  |
| RECYCLE_BIN_LIFETIME | Days of the recycle bin. | no | bookstackapp/bookstack | starts | app/Config/app.php:35 | no | app/Config/app.php:35 | `[{"where": "template", "at": ".env.example.complete:323", "how": "literal"}]` |  |
| FILE_UPLOAD_SIZE_LIMIT | The largest upload in megabytes. | no | bookstackapp/bookstack | starts | app/Config/app.php:38 | no | app/Config/app.php:38 | `[{"where": "template", "at": ".env.example.complete:327", "how": "literal"}]` |  |
| EXPORT_PAGE_SIZE | The paper size of PDF exports. | no | bookstackapp/bookstack | starts | app/Config/exports.php:21 | no | app/Config/exports.php:21 | `[{"where": "template", "at": ".env.example.complete:332", "how": "literal"}]` |  |
| EXPORT_PDF_COMMAND | The command that makes PDF exports instead of dompdf. | no | bookstackapp/bookstack | starts, tests | app/Config/exports.php:30 | no | app/Config/exports.php:30 | `[{"where": "template", "at": ".env.example.complete:340", "how": "literal"}, {"where": "script", "at": "phpunit.xml:72", "how": "literal"}]` | PDF export by an external command |
| EXPORT_PDF_COMMAND_TIMEOUT | Seconds that command may take. | no | bookstackapp/bookstack | starts | app/Config/exports.php:34 | no | app/Config/exports.php:34 | `[{"where": "template", "at": ".env.example.complete:345", "how": "literal"}]` |  |
| WKHTMLTOPDF | The path of the wkhtmltopdf binary. | no | bookstackapp/bookstack | starts, tests | app/Config/exports.php:38 | no | app/Config/exports.php:38 | `[{"where": "template", "at": ".env.example.complete:352", "how": "literal"}, {"where": "script", "at": "phpunit.xml:71", "how": "literal"}]` | PDF export by wkhtmltopdf |
| ALLOW_CONTENT_SCRIPTS | Allows scripts in pages; replaced by APP_CONTENT_FILTERING. | no | bookstackapp/bookstack | starts, tests | app/Config/app.php:48 | no | app/Config/app.php:48 | `[{"where": "template", "at": ".env.example.complete:359", "how": "literal"}, {"where": "script", "at": "phpunit.xml:47", "how": "literal"}]` |  |
| APP_CONTENT_FILTERING | What is filtered out of the pages' content. | no | bookstackapp/bookstack | starts | app/Config/app.php:48 | no | app/Config/app.php:48 | `[{"where": "template", "at": ".env.example.complete:371", "how": "literal"}]` |  |
| ALLOW_ROBOTS | Lets crawlers in. | no | bookstackapp/bookstack | starts | app/Config/app.php:58 | no | app/Config/app.php:58 | `[{"where": "template", "at": ".env.example.complete:377", "how": "empty"}]` |  |
| ALLOW_UNTRUSTED_SERVER_FETCHING | Lets PDF exports fetch addresses written in pages. | no | bookstackapp/bookstack | starts, tests | app/Config/app.php:53 | no | app/Config/app.php:53 | `[{"where": "template", "at": ".env.example.complete:383", "how": "literal"}, {"where": "script", "at": "phpunit.xml:45", "how": "literal"}]` |  |
| ALLOWED_IFRAME_HOSTS | The sites that may show the instance in a frame. | no | bookstackapp/bookstack | starts, tests | app/Config/app.php:66 | no | app/Config/app.php:66 | `[{"where": "template", "at": ".env.example.complete:389", "how": "empty"}, {"where": "script", "at": "phpunit.xml:30", "how": "empty"}]` |  |
| ALLOWED_IFRAME_SOURCES | The sites a page may show in a frame. | no | bookstackapp/bookstack | starts, tests | app/Config/app.php:73 | no | app/Config/app.php:73 | `[{"where": "template", "at": ".env.example.complete:396", "how": "literal"}, {"where": "script", "at": "phpunit.xml:31", "how": "literal"}]` |  |
| ALLOWED_STYLE_SOURCES | The sources of styles. | no | bookstackapp/bookstack | starts, tests | app/Config/app.php:78 | no | app/Config/app.php:78 | `[{"where": "template", "at": ".env.example.complete:402", "how": "empty"}, {"where": "script", "at": "phpunit.xml:28", "how": "empty"}]` |  |
| ALLOWED_IMAGE_SOURCES | The sources of images. | no | bookstackapp/bookstack | starts, tests | app/Config/app.php:84 | no | app/Config/app.php:84 | `[{"where": "template", "at": ".env.example.complete:409", "how": "empty"}, {"where": "script", "at": "phpunit.xml:29", "how": "empty"}]` |  |
| ALLOWED_SSR_HOSTS | The hosts the server may call for webhooks. | no | bookstackapp/bookstack | starts, tests | app/Config/app.php:93 | no | app/Config/app.php:93 | `[{"where": "template", "at": ".env.example.complete:418", "how": "literal"}, {"where": "script", "at": "phpunit.xml:32", "how": "literal"}]` |  |
| API_DEFAULT_ITEM_COUNT | Items of an API list. | no | bookstackapp/bookstack | starts | app/Config/api.php:15 | no | app/Config/api.php:15 | `[{"where": "template", "at": ".env.example.complete:421", "how": "literal"}]` |  |
| API_MAX_ITEM_COUNT | The most items of an API list. | no | bookstackapp/bookstack | starts | app/Config/api.php:18 | no | app/Config/api.php:18 | `[{"where": "template", "at": ".env.example.complete:422", "how": "literal"}]` |  |
| API_REQUESTS_PER_MIN | API requests of a user in a minute. | no | bookstackapp/bookstack | starts, tests | app/Config/api.php:21 | no | app/Config/api.php:21 | `[{"where": "template", "at": ".env.example.complete:425", "how": "literal"}, {"where": "script", "at": "phpunit.xml:68", "how": "literal"}]` |  |
| LOG_CHANNEL | Where the log goes. | no | bookstackapp/bookstack | starts, tests | app/Config/logging.php:23 | no | app/Config/logging.php:23 | `[{"where": "script", "at": "phpunit.xml:41", "how": "literal"}]` |  |
| LOG_FAILED_LOGIN_MESSAGE | The message of a failed sign-in. | no | bookstackapp/bookstack | starts, tests | app/Config/logging.php:120 | no | app/Config/logging.php:120 | `[{"where": "template", "at": ".env.example.complete:432", "how": "literal"}, {"where": "script", "at": "phpunit.xml:69", "how": "empty"}]` | log of failed sign-ins |
| LOG_FAILED_LOGIN_CHANNEL | Where failed sign-ins are logged. | no | bookstackapp/bookstack | starts, tests | app/Config/logging.php:121 | no | app/Config/logging.php:121 | `[{"where": "template", "at": ".env.example.complete:433", "how": "literal"}, {"where": "script", "at": "phpunit.xml:70", "how": "literal"}]` |  |
| IP_ADDRESS_PRECISION | How much of an address the activities keep. | no | bookstackapp/bookstack | starts, tests | app/Config/app.php:97 | no | app/Config/app.php:97 | `[{"where": "template", "at": ".env.example.complete:441", "how": "literal"}, {"where": "script", "at": "phpunit.xml:74", "how": "literal"}]` |  |
| BCRYPT_ROUNDS | The cost of password hashes. | no | bookstackapp/bookstack | starts, tests | app/Config/hashing.php:24 | no | app/Config/hashing.php:24 | `[{"where": "script", "at": "phpunit.xml:37", "how": "literal"}]` |  |
| CLOCKWORK_ENABLE | Turns the development profiler on. | no | bookstackapp/bookstack | starts | app/Config/clockwork.php:15 | no | app/Config/clockwork.php:15 |  | Clockwork profiler |
| DEBUGBAR_ENABLED | Turns the debug bar on, a package that composer.json no longer has. | no | bookstackapp/bookstack | starts, tests | app/Config/debugbar.php:17 | no | app/Config/debugbar.php:17 | `[{"where": "script", "at": "phpunit.xml:66", "how": "literal"}]` |  |
| DEV_PORT | The host port of the development server. | no |  | starts | docker-compose.yml:35 | no | docker-compose.yml:35 | `[{"where": "docs", "at": "dev/docs/development.md:84", "how": "literal"}]` |  |
| DEV_MAIL_PORT | The host port of the mail catcher's page. | no |  | starts | docker-compose.yml:52 | no | docker-compose.yml:52 | `[{"where": "docs", "at": "dev/docs/development.md:95", "how": "literal"}]` |  |
| APACHE_DOCUMENT_ROOT | The folder Apache serves in the development image. | no |  | starts | dev/docker/Dockerfile:32 | yes |  | `[{"where": "dockerfile", "at": "dev/docker/Dockerfile:39", "how": "literal"}]` |  |
| BRANCH | The branch the database compatibility image clones. | no |  | builds | dev/docker/db-testing/Containerfile:17 | no | dev/docker/db-testing/Containerfile:17 | `[{"where": "script", "at": "dev/docker/db-testing/run.sh:32", "how": "reference"}]` |  |
| COMPOSER_AUTH | Composer's token for GitHub downloads, from the secret GH_TOKEN. | yes | bookstackapp/bookstack | prepares | .forgejo/workflows/test-php.yml:65 | no |  | `[{"where": "ci", "at": ".forgejo/workflows/test-php.yml:65", "how": "secret"}, {"where": "ci", "at": ".forgejo/workflows/test-migrations.yml:63", "how": "secret"}, {"where": "ci", "at": ".forgejo/workflows/analyse-php.yml:42", "how": "secret"}]` |  |
| CROWDIN_PROJECT_ID | The project at Crowdin. | no |  | release | .forgejo/workflows/sync-translations.yml:33 | yes |  | `[{"where": "ci", "at": ".forgejo/workflows/sync-translations.yml:33", "how": "secret"}]` |  |
| CROWDIN_PERSONAL_TOKEN | The token for Crowdin. | yes |  | release | crowdin.yml:3 | yes |  | `[{"where": "ci", "at": ".forgejo/workflows/sync-translations.yml:34", "how": "secret"}]` |  |
| SNYK_TOKEN | The token for Snyk. | yes |  | release | .forgejo/workflows/update-snyk.yml:24 | yes |  | `[{"where": "ci", "at": ".forgejo/workflows/update-snyk.yml:24", "how": "secret"}, {"where": "ci", "at": ".forgejo/workflows/update-snyk.yml:31", "how": "secret"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| bookstackapp/bookstack | Website | form | login-form | The e-mail and password form, with the administrator that the first migration creates. | resources/views/auth/parts/login-form-standard.blade.php:1 | app/Access/LoginService.php:167 | `{"from": "seed", "env": [], "at": "database/migrations/2014_10_12_000000_create_users_table.php:26", "user": "admin@admin.com", "documented_in": "dev/docs/development.md:87"}` | starts of bookstackapp/bookstack, Sign-in with e-mail and password, Page creation, Settings change, User invitation |  |
| bookstackapp/bookstack | Website | form | login-form | The e-mail and password form, with an administrator made by bookstack:create-admin, whose options give the e-mail and the password. | resources/views/auth/parts/login-form-standard.blade.php:1 | app/Access/LoginService.php:167 | `{"from": "seed", "env": [], "at": "app/Console/Commands/CreateAdminCommand.php:74"}` | starts of bookstackapp/bookstack |  |
| bookstackapp/bookstack | Website | form | login-form | The editor and the viewer of the sample data, with generated e-mails; the tests act as them without the form. | resources/views/auth/parts/login-form-standard.blade.php:1 | app/Access/LoginService.php:167 | `{"from": "seed", "env": [], "at": "database/seeders/DummyContentSeeder.php:29"}` | tests of bookstackapp/bookstack |  |
| bookstackapp/bookstack | Website | form | /register | A person registers, when the setting registration-enabled is on and the method is standard. | resources/views/auth/register.blade.php:13 | app/Access/Controllers/RegisterController.php:54 | `{"from": "registration", "env": [], "at": "app/Access/RegistrationService.php:97"}` | Registration with e-mail confirmation |  |
| bookstackapp/bookstack | Website | form | login-form | The username and password form, checked by the LDAP directory, when AUTH_METHOD is ldap. | resources/views/auth/parts/login-form-ldap.blade.php:1 | app/Access/LdapService.php:177 | `{"from": "external", "env": [], "at": "app/Access/Guards/LdapSessionGuard.php:127"}` | Sign-in with LDAP | LDAP directory |
| bookstackapp/bookstack | Website | external provider | /saml2/login | Single sign-on, when AUTH_METHOD is saml2. | resources/views/auth/parts/login-form-saml2.blade.php:1 | app/Access/Saml2Service.php:101 | `{"from": "external", "env": [], "at": "app/Access/Saml2Service.php:368"}` | Sign-in with SAML 2.0 | SAML 2.0 identity provider |
| bookstackapp/bookstack | Website | external provider | /oidc/login | Single sign-on, when AUTH_METHOD is oidc. | resources/views/auth/parts/login-form-oidc.blade.php:1 | app/Access/Oidc/OidcService.php:203 | `{"from": "external", "env": [], "at": "app/Access/Oidc/OidcService.php:222"}` | Sign-in with OpenID Connect | OpenID Connect provider |
| bookstackapp/bookstack | Website | external provider | social-login- | Sign-in with Google, when GOOGLE_APP_ID and GOOGLE_APP_SECRET are set. | resources/views/auth/login.blade.php:20 | app/Access/SocialAuthService.php:97 | `{"from": "external", "env": [], "at": "app/Access/Controllers/SocialController.php:131"}` | Sign-in with a social account | Google OAuth |
| bookstackapp/bookstack | Website | external provider | social-login- | Sign-in with GitHub, when GITHUB_APP_ID and GITHUB_APP_SECRET are set. | resources/views/auth/login.blade.php:20 | app/Access/SocialAuthService.php:97 | `{"from": "external", "env": [], "at": "app/Access/Controllers/SocialController.php:131"}` | Sign-in with a social account | GitHub OAuth |
| bookstackapp/bookstack | Website | external provider | social-login- | Sign-in with Facebook, when FACEBOOK_APP_ID and FACEBOOK_APP_SECRET are set. | resources/views/auth/login.blade.php:20 | app/Access/SocialAuthService.php:97 | `{"from": "external", "env": [], "at": "app/Access/Controllers/SocialController.php:131"}` | Sign-in with a social account | Facebook sign-in |
| bookstackapp/bookstack | Website | external provider | social-login- | Sign-in with Slack, when SLACK_APP_ID and SLACK_APP_SECRET are set. | resources/views/auth/login.blade.php:20 | app/Access/SocialAuthService.php:97 | `{"from": "external", "env": [], "at": "app/Access/Controllers/SocialController.php:131"}` | Sign-in with a social account | Slack sign-in |
| bookstackapp/bookstack | Website | external provider | social-login- | Sign-in with X, when TWITTER_APP_ID and TWITTER_APP_SECRET are set. | resources/views/auth/login.blade.php:20 | app/Access/SocialAuthService.php:97 | `{"from": "external", "env": [], "at": "app/Access/Controllers/SocialController.php:131"}` | Sign-in with a social account | X (Twitter) sign-in |
| bookstackapp/bookstack | Website | external provider | social-login- | Sign-in with Microsoft Entra ID, when AZURE_APP_ID and AZURE_APP_SECRET are set. | resources/views/auth/login.blade.php:20 | app/Access/SocialAuthService.php:97 | `{"from": "external", "env": [], "at": "app/Access/Controllers/SocialController.php:131"}` | Sign-in with a social account | Microsoft Entra ID OAuth |
| bookstackapp/bookstack | Website | external provider | social-login- | Sign-in with Okta, when OKTA_APP_ID and OKTA_APP_SECRET are set. | resources/views/auth/login.blade.php:20 | app/Access/SocialAuthService.php:97 | `{"from": "external", "env": [], "at": "app/Access/Controllers/SocialController.php:131"}` | Sign-in with a social account | Okta OAuth |
| bookstackapp/bookstack | Website | external provider | social-login- | Sign-in with GitLab, when GITLAB_APP_ID and GITLAB_APP_SECRET are set. | resources/views/auth/login.blade.php:20 | app/Access/SocialAuthService.php:97 | `{"from": "external", "env": [], "at": "app/Access/Controllers/SocialController.php:131"}` | Sign-in with a social account | GitLab OAuth |
| bookstackapp/bookstack | Website | external provider | social-login- | Sign-in with Twitch, when TWITCH_APP_ID and TWITCH_APP_SECRET are set. | resources/views/auth/login.blade.php:20 | app/Access/SocialAuthService.php:97 | `{"from": "external", "env": [], "at": "app/Access/Controllers/SocialController.php:131"}` | Sign-in with a social account | Twitch OAuth |
| bookstackapp/bookstack | Website | external provider | social-login- | Sign-in with Discord, when DISCORD_APP_ID and DISCORD_APP_SECRET are set. | resources/views/auth/login.blade.php:20 | app/Access/SocialAuthService.php:97 | `{"from": "external", "env": [], "at": "app/Access/Controllers/SocialController.php:131"}` | Sign-in with a social account | Discord OAuth |
| bookstackapp/bookstack |  | api key | Authorization | The id and secret of an API token in the Authorization header, with the token of the sample data's editor. | app/Api/ApiTokenGuard.php:81 | app/Api/ApiTokenGuard.php:126 | `{"from": "seed", "env": [], "at": "database/seeders/DummyContentSeeder.php:70"}` | tests of bookstackapp/bookstack, Page creation through the API, Search through the API |  |
| bookstackapp/bookstack |  | api key | Authorization | An API token that a signed-in user with the access-api permission creates on the website. | app/Api/ApiTokenGuard.php:81 | app/Api/ApiTokenGuard.php:126 | `{"from": "registration", "env": [], "at": "app/Api/UserApiTokenController.php:62"}` | Page creation through the API |  |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| theme modules, theme functions and the routes a theme registers are outside this repository (themes/ holds only its .gitignore), and so are the listeners of the theme events | a theme is added by each instance |
| bookstack-system-cli is a built PHP archive: what its commands do is not drawn | its source is not in this repository and the archive was not opened |
| the release process: merging into the release branch and committing the built assets | its script is in another repository, which dev/docs/release-process.md names |
| who runs the queue worker when QUEUE_CONNECTION is database or redis, and who runs Laravel's scheduler | no file of the repository starts a worker, and the console kernel schedules nothing |
| the move, copy, deletion and editing of shelves, books and chapters are drawn once, on pages, where the steps are the same | the same content store serves the four kinds |
| the read-only endpoints of the REST API, its exports, comments, tags, roles, permissions, recycle bin and audit log are nodes with their routes, without a flow each | each repeats the access check and calls the same services as the website's flows |
| public/dist is not in the repository | it is built by the npm scripts and ignored by git |
| resources/js/wysiwyg/lexical (130 files) is a copy of Lexical and public/libs/tinymce (62 files) is the TinyMCE distribution: both belong to their editor nodes and were not read | code of others kept in the repository |
| lang holds 689 files, 53 languages of 13 files: only some English texts were read, for labels | translations |
| tests (180 files) and the 50 Jest test files are owned by one node and not drawn one by one | tests |
| dev/docs, dev/checksums, the .forgejo templates, .github, readme.md, LICENSE, version and the images of public are documentation and assets without a node of their own; storage/app, storage/backups and storage/clockwork hold only a .gitignore | documentation, assets and empty folders |
| which hosts an embedded frame of a page shows (YouTube, Vimeo, draw.io are the default allowed ones) is configuration of the content security policy, not a call of the program | ALLOWED_IFRAME_SOURCES, the content is written by the editors |
| tests/DebugViewTest and Clockwork, a development profiler whose data would go to storage/clockwork, are not drawn | a development dependency, off by default |

### Of the graph

| what | class |
| --- | --- |
| two modules share the root folder: the composer package bookstackapp/bookstack and a nameless npm package, named here by its root "."; the browser code (resources/js, resources/sass) belongs to the npm one, the templates to the composer one | two_modules_one_root |
| 345 routes are listed: 265 of routes/web.php and 80 of routes/api.php (whose prefix /api is given by RouteServiceProvider, so the line holds the path without it: `literal`) | route_prefix |
| DELETE /ajax/page/{id} names PageController::ajaxDestroy, a method that does not exist: the route has no handler | dead_route |
| the routes a theme adds (events ROUTES_REGISTER_WEB and ROUTES_REGISTER_WEB_AUTH) are outside the repository; Socialite drivers added by a theme with addSocialDriver too | routes_from_plugins |
| of the links of the templates, about 220 `href` built with url() or getUrl() remain; the joined callers are the 193 listed (every form, every call of the browser code, the main navigation and the actions of a book and a page) | not_enumerated |
| form actions are built by a model's getUrl() or by url() with a value, so the join holds by the view that shows the form, its hidden _method and the model's getUrl: the route's text is not in the form | computed_path |
| the address of the calls of dropzone, ajax-form, ajax-delete-row, auto-suggest, dropdown-search, entity-selector and expand-toggle is in an option of the template (`built_at`), read by the component at run time | indirect_call |
| every call of the browser code goes through window.$http, whose base is the base-url of the page: no host is written | address_from_page |
| no caller in the repository for the 80 API routes except the API documentation: their callers are programs of others | external_callers |
| GET /saml2/metadata, GET /saml2/sls, /saml2/acs, GET /oidc/callback, the social callbacks and GET /status are called from outside; GET /books/{bookSlug}/page/{pageSlug}/revisions/{revisionId} and its changes are kept for old links | external_callers |
| the group middleware of each route (auth, mfa-setup, guest, throttle) is in `hook`, not on each route; permissions are checked inside the controllers | middleware |
| phpunit.xml sets CONTENT_FILTERING and SAML2_ENABLED, which no code reads | unread_key |
| the variables of the ten social providers, LDAP, SAML 2.0 and OpenID Connect are grouped in `config`; commands.json lists each | grouped |
| Twitter, Facebook, GitHub, Google and Slack are drivers of laravel/socialite itself; the other five come from socialiteproviders packages | driver_by_name |
| the wkhtmltopdf binary and the command of EXPORT_PDF_COMMAND are programs on the server chosen by configuration; a file wkhtmltopdf in the root would be used too | external_program |
| the writes of Laravel itself (sessions, password_resets, jobs, failed_jobs) have no line of the project | framework_store |
| the models reach their table by Eloquent's conventions: entities are kept in entities, entity_page_data and entity_container_data since the migration of September 2025, and the tables pages, chapters, books and bookshelves are gone | table_by_convention |
| 154 PHPUnit test files and 50 Jest test files are grouped by folder, except those at the root of tests | grouped |
| lang (689 files, 53 languages) was not read except some English texts; resources/js/wysiwyg/lexical and public/libs/tinymce are copies of other projects | not_read |
| no scheduled work in the application: the console kernel's schedule is empty; the recycle bin is cleared at each deletion | no_schedule |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| bookstackapp/bookstack | the Website has no tests driven by a browser | the PHPUnit tests call the routes and read the HTML, the Jest tests run on jsdom | no_ui_tests |
| bookstackapp/bookstack | the port of the proposed php artisan serve | no file of the project names it; Laravel's default is also the port of the esbuild live reload | port_not_declared |
| bookstackapp/bookstack | check-static (phpstan), format (phpcbf), lint (phpcs), build-licenses, and the pre-install removal of bootstrap/cache/services.php; in CI composer check-static and composer lint; in docs composer lint -- -s | static analysis, format, lint, licence lists | other_kind |
| .@npm | lint and fix (eslint), ts:lint (tsc --noEmit); in CI npm run lint and npm run ts:lint | lint and type check | other_kind |
| bookstackapp/bookstack | the maintenance commands bookstack:* (16, listed in graph.json) other than create-admin | administration of a running instance | other_kind |
|  | the workflows sync-translations (Crowdin) and update-snyk | translation exchange and dependency monitoring | other_kind |
| bookstackapp/bookstack | database passwords of the development containers: docker-compose.yml lines 13, 29, 30 | fixed values for local use | secret_in_source |
| bookstackapp/bookstack | database passwords of the tests: app/Config/database.php:94, .forgejo/workflows/test-php.yml lines 73 to 76, 80, 87, .forgejo/workflows/test-migrations.yml lines 36, 38, 67, 73, 79, dev/docker/db-testing/run.sh lines 62, 63, 67 | fixed values for test databases | secret_in_source |
| bookstackapp/bookstack | phpunit.xml lines 26, 58 and 62 hold an application key and two OAuth secrets for the tests | fixed values for tests | secret_in_source |
| bookstackapp/bookstack | the password of the first administrator is in database/migrations/2014_10_12_000000_create_users_table.php:29, and written in dev/docs/development.md:87 and tests/Auth/AuthTest.php:21; the secret of the sample API token is in database/seeders/DummyContentSeeder.php:77 and tests/Api/TestsApi.php | a default to be changed at the first sign-in, and sample data | secret_in_source |
| bookstackapp/bookstack | the ten social providers, LDAP, SAML 2.0 and OpenID Connect each need an account or an application of theirs | they are external; the tests replace them | external_account_required |
| bookstackapp/bookstack | the release steps are a script of another repository | dev/docs/release-process.md:24 | outside_repository |
| bookstackapp/bookstack | bookstack-system-cli has its own commands, which are not listed | a built archive whose source is not here | outside_repository |
| bookstackapp/bookstack | how a queue worker is started when QUEUE_CONNECTION is database or redis | no file of the project starts one | not_established |
| bookstackapp/bookstack | a production start: no file of the repository deploys the application | the only containers are for development and tests | not_established |
| .@npm | whether npm rebuild node-sass in the node container's script still succeeds | package.json has sass and not node-sass, and nothing was run | not_established |
