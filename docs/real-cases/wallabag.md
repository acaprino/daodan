# wallabag (`wallabag`)

Written by `python tests/references/case_pages.py` from the references in `examples/wallabag/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/wallabag/wallabag |
| commit | 15a90c68cde2aaf2591740c949449e07ac477f32 |
| licence | MIT |
| why | Symfony application with a webpack Encore front end; SQLite by default, the other databases and RabbitMQ only as documented alternatives |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 124 |
| flows | 106 |
| flow steps | 355 |
| modules | 3 |
| entry points | 464 |
| routes joined to callers | 231 |
| external calls | 26 |
| stores | 27 |
| declared commands | 65 |
| proposed commands | 1 |
| environment variables | 64 |
| of which secret | 15 |
| logins | 9 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | routes | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| wallabag | altro |  |  |  | The whole system: a self-hosted application that saves web pages and lets a person read them later. | . | `[{"at": "composer.json:3", "has": "read-it-later"}]` |  |  |  |  |  |  |
| Reader | attore | external |  |  | A signed-in user who saves and reads entries. |  | `[{"at": "app/config/security.yml:81", "has": "ROLE_USER"}]` | app/config/security.yml:81 |  |  |  |  |  |
| Administrator | attore | external |  |  | A user with the super administrator role, or whoever runs the console and the install scripts on the server. |  | `[{"at": "src/Security/Voter/AdminVoter.php:40", "has": "ROLE_SUPER_ADMIN"}]` | src/Security/Voter/AdminVoter.php:40 |  |  |  |  |  |
| Visitor | attore | external |  |  | A person who is not signed in: registers, resets a password or reads a public entry. |  | `[{"at": "app/config/security.yml:78", "has": "^/share"}]` | app/config/security.yml:78 |  |  |  |  |  |
| Maintainer | attore | external |  |  | Who develops the project, pushes to it and publishes its releases. |  | `[{"at": ".github/workflows/upload-release-package.yml:4", "has": "release"}]` | .github/workflows/upload-release-package.yml:4 |  |  |  |  |  |
| Browser | dispositivo | external |  |  | The web browser that shows the pages and runs the Stimulus controllers. |  | `[{"at": "templates/base.html.twig:6", "has": "viewport"}]` | templates/base.html.twig:6 |  |  |  |  |  |
| Terminal | dispositivo | external |  |  | The command line of the server, where the console commands and the scripts are run. |  | `[{"at": "bin/console:1", "has": "/usr/bin/env php"}]` | bin/console:1 |  |  |  |  |  |
| Web application | applicazione |  | wallabag | Browser | The Symfony site a person opens: Twig pages with Stimulus controllers. | app, web, templates, assets, translations, src/Controller, src/Form, src/Twig, src/ExpressionLanguage, src/DependencyInjection, src/Enum, src/Tools, src/Helper/Redirect.php, src/Helper/PreparePagerForEntries.php | `[{"at": "web/index.php:5", "has": "AppKernel"}, {"at": "templates/layout.html.twig:30", "has": "encore_entry_script_tags"}]` |  |  |  |  |  |  |
| Log in | schermata |  | Web application | Browser | The sign-in form, with the choice of the language. | templates/bundles/FOSUserBundle/Security, templates/bundles/FOSUserBundle/layout.html.twig, src/Controller/ConfigController.php::setLocaleAction | `[{"at": "templates/bundles/FOSUserBundle/Security/login.html.twig:4", "has": "fos_user_security_check"}]` |  | GET /login, POST /login_check, GET /logout, POST /locale/{language} |  |  |  |  |
| Create an account | schermata |  | Web application | Browser | The registration form, shown when registration is enabled, with an optional captcha. | templates/bundles/FOSUserBundle/Registration, src/Form/Type/RegistrationFormType.php | `[{"at": "templates/bundles/FOSUserBundle/Registration/register_content.html.twig:3", "has": "fos_user_registration_register"}]` |  | GET /register/, POST /register/, GET /_captcha/generate-captcha/{key} |  |  |  |  |
| Password reset | schermata |  | Web application | Browser | The pages that ask for a reset e-mail and set a new password. | templates/bundles/FOSUserBundle/Resetting, templates/Resetting, templates/Mail | `[{"at": "templates/bundles/FOSUserBundle/Resetting/request_content.html.twig:3", "has": "fos_user_resetting_send_email"}]` |  | GET /resetting/request, POST /resetting/send-email, GET /resetting/reset/{token}, POST /resetting/reset/{token} |  |  |  |  |
| Two-factor authentication | schermata |  | Web application | Browser | The page that asks for the second factor: a code from an app, from an e-mail or a backup code. | templates/Authentication | `[{"at": "templates/Authentication/form.html.twig:5", "has": "2fa_login_check"}]` |  | GET /2fa, POST /2fa_check |  |  |  |  |
| Entries | schermata |  | Web application | Browser | The lists of entries: unread, starred, archive, all, annotated, untagged, same domain and search results, with filters and mass actions. | src/Controller/EntryController.php::showEntries, src/Controller/EntryController.php::homepageAction, src/Controller/EntryController.php::showAllAction, src/Controller/EntryController.php::showUnreadAction, src/Controller/EntryController.php::showArchiveAction, src/Controller/EntryController.php::showStarredAction, src/Controller/EntryController.php::showUntaggedEntriesAction, src/Controller/EntryController.php::showWithAnnotationsEntriesAction, src/Controller/EntryController.php::getSameDomainEntries, src/Controller/EntryController.php::redirectRandomEntryAction, src/Controller/ConfigController.php::changeViewModeAction, src/Controller/EntryController.php::massAction, src/Controller/EntryController.php::searchFormAction, templates/Entry/entries.html.twig, templates/Entry/_card_list.html.twig, templates/Entry/_card_preview.html.twig, templates/Entry/_card_actions.html.twig, templates/Entry/search_form.html.twig, src/Form/Type/EntryFilterType.php, src/Form/Type/SearchEntryType.php, src/Event/Subscriber/CustomDoctrineORMSubscriber.php | `[{"at": "src/Controller/EntryController.php:639", "has": "function showEntries"}]` |  | GET /, GET /unread/list/{page}, GET /starred/list/{page}, GET /archive/list/{page}, GET /all/list/{page}, GET /untagged/list/{page}, GET /annotated/list/{page}, GET /domain/{id}/{page}, GET /search/{page}, POST /search/{page}, GET /{type}/random, POST /mass, POST /config/view-mode |  |  |  |  |
| Entry view | schermata |  | Web application | Browser | The page where an entry is read, with its actions, sharing links, exports, tags and annotations. | src/Controller/EntryController.php::viewAction, src/Controller/EntryController.php::reloadAction, src/Controller/EntryController.php::updateEntry, src/Controller/EntryController.php::toggleArchiveAction, src/Controller/EntryController.php::toggleStarAction, src/Controller/EntryController.php::deleteEntryAction, src/Controller/EntryController.php::shareAction, src/Controller/EntryController.php::deleteShareAction, templates/Entry/entry.html.twig, assets/controllers/annotations_controller.js, assets/controllers/scroll_storage_controller.js | `[{"at": "src/Controller/EntryController.php:399", "has": "/view/{id}"}]` |  | GET /view/{id}, POST /reload/{id}, POST /archive/{id}, POST /star/{id}, POST /delete/{id}, POST /share/{id}, POST /share/delete/{id} |  |  |  |  |
| Save new entry | schermata |  | Web application | Browser | The form in the top bar, its page and the bookmarklet address that save a URL. | src/Controller/EntryController.php::addEntryFormAction, src/Controller/EntryController.php::addEntryAction, src/Controller/EntryController.php::addEntryViaBookmarkletAction, src/Controller/EntryController.php::updateEntry, src/Controller/EntryController.php::checkIfEntryAlreadyExists, templates/Entry/new.html.twig, templates/Entry/new_form.html.twig, src/Form/Type/NewEntryType.php | `[{"at": "src/Controller/EntryController.php:181", "has": "/new-entry"}]` |  | GET /new, GET /new-entry, POST /new-entry, GET /bookmarklet |  |  |  |  |
| Edit an entry | schermata |  | Web application | Browser | The form that changes the title and the addresses of an entry. | src/Controller/EntryController.php::editEntryAction, templates/Entry/edit.html.twig, src/Form/Type/EditEntryType.php | `[{"at": "src/Controller/EntryController.php:259", "has": "/edit/{id}"}]` |  | GET /edit/{id}, POST /edit/{id} |  |  |  |  |
| Public entry | schermata |  | Web application | Browser | The public page of a shared entry, readable without signing in. | src/Controller/EntryController.php::shareEntryAction, templates/Entry/share.html.twig, assets/share.js | `[{"at": "src/Controller/EntryController.php:601", "has": "/share/{uid}"}]` |  | GET /share/{uid} |  |  |  |  |
| Tags | schermata |  | Web application | Browser | The list of the tags with their rename and delete forms, the entries of a tag, and the form that tags an entry. | src/Controller/TagController.php, templates/Tag, src/Helper/TagsAssigner.php | `[{"at": "src/Controller/TagController.php:116", "has": "/tag/list"}]` |  | GET /tag/list, GET /tag/list/{slug}/{page}, POST /new-tag/{entry}, POST /remove-tag/{entry}/{tag}, POST /tag/rename/{slug}, POST /tag/search/{filter}, POST /tag/delete/{slug} |  |  |  |  |
| Annotation endpoints | servizio o API |  | Web application |  | The JSON routes the annotator of the entry page calls. | src/Controller/AnnotationController.php | `[{"at": "src/Controller/AnnotationController.php:37", "has": "/annotations/{entry}"}]` |  | GET /annotations/{entry}.{_format}, POST /annotations/{entry}.{_format}, PUT /annotations/{annotation}.{_format}, DELETE /annotations/{annotation}.{_format} |  |  |  |  |
| Config | schermata |  | Web application | Browser | The preferences of a user: reading settings, feeds, personal data, two-factor authentication, password, tagging rules, ignore origin rules, reset and account deletion. | src/Controller/ConfigController.php, templates/Config, src/Form/Type/ConfigType.php, src/Form/Type/FeedType.php | `[{"at": "src/Controller/ConfigController.php:60", "has": "'/config'"}]` |  | GET /config, POST /config, POST /config/otp/email, POST /config/otp/email/disable, POST /config/otp/app, POST /config/otp/app/disable, POST /config/otp/app/check, POST /generate-token, POST /revoke-token, POST /tagging-rule/delete/{taggingRule}, GET /tagging-rule/edit/{taggingRule}, GET /tagging-rule/export, POST /ignore-origin-user-rule/delete/{ignoreOriginUserRule}, GET /ignore-origin-user-rule/edit/{ignoreOriginUserRule}, POST /reset/{type}, POST /account/delete |  |  |  |  |
| Custom CSS generator | funzionalità |  | Config |  | Compiles the reading style of a user (font, size, width) into CSS each time the preferences are saved. | src/Event/Subscriber/GenerateCustomCSSSubscriber.php, src/Event/ConfigUpdatedEvent.php | `[{"at": "src/Event/Subscriber/GenerateCustomCSSSubscriber.php:21", "has": "onConfigUpdated"}]` |  |  |  |  |  |  |
| Import | schermata |  | Web application | Browser | The list of the importers and their 13 upload forms, with the number of queued messages for the administrator. | src/Controller/Import, templates/Import, src/Form/Type/UploadImportType.php | `[{"at": "src/Controller/Import/ImportController.php:22", "has": "/import/"}]` |  | GET /import/, GET /import/chrome, POST /import/chrome, GET /import/delicious, POST /import/delicious, GET /import/elcurator, POST /import/elcurator, GET /import/firefox, POST /import/firefox, GET /import/instapaper, POST /import/instapaper, GET /import/omnivore, POST /import/omnivore, GET /import/pinboard, POST /import/pinboard, GET /import/pocket_csv, POST /import/pocket_csv, GET /import/pocket_html, POST /import/pocket_html, GET /import/readability, POST /import/readability, GET /import/shaarli, POST /import/shaarli, GET /import/wallabag-v1, POST /import/wallabag-v1, GET /import/wallabag-v2, POST /import/wallabag-v2 |  |  |  |  |
| API clients management | schermata |  | Web application | Browser | The pages where a user creates and deletes the OAuth clients of the API. | src/Controller/Api/DeveloperController.php, templates/Developer, src/Form/Type/Api | `[{"at": "src/Controller/Api/DeveloperController.php:24", "has": "/developer"}]` |  | GET /developer, GET /developer/client/create, POST /developer/client/create, POST /developer/client/delete/{id}, GET /developer/howto/first-app |  |  |  |  |
| Site credentials management | schermata |  | Web application | Browser | The pages where a user stores the accounts of the sites that ask for a login, when restricted access is enabled. | src/Controller/SiteCredentialController.php, templates/SiteCredential, src/Form/Type/SiteCredentialType.php, src/Helper/CryptoProxy.php | `[{"at": "src/Controller/SiteCredentialController.php:37", "has": "/site-credentials"}]` |  | GET /site-credentials, GET /site-credentials/new, POST /site-credentials/new, GET /site-credentials/{id}/edit, POST /site-credentials/{id}/edit, DELETE /site-credentials/{id} |  |  |  |  |
| Users management | schermata |  | Web application | Browser | The administrator's list of users, with creation, change and deletion. | src/Controller/UserController.php, templates/User, src/Form/Type/NewUserType.php, src/Form/Type/UserType.php | `[{"at": "src/Controller/UserController.php:147", "has": "/users/list"}]` |  | GET /users/list/{page}, GET /users/new, POST /users/new, GET /users/{id}/edit, POST /users/{id}/edit, DELETE /users/{id} |  |  |  |  |
| Internal Settings | schermata |  | Web application | Browser | The administrator's form of the settings of the whole instance, served by CraueConfigBundle. | templates/bundles/CraueConfigBundle | `[{"at": "app/config/routing.yml:25", "has": "/settings"}]` |  | GET /settings, POST /settings |  |  |  |  |
| Global ignore origin rules | schermata |  | Web application | Browser | The administrator's list of the ignore origin rules of the whole instance. | src/Controller/IgnoreOriginInstanceRuleController.php, templates/IgnoreOriginInstanceRule | `[{"at": "src/Controller/IgnoreOriginInstanceRuleController.php:32", "has": "/ignore-origin-instance-rules"}]` |  | GET /ignore-origin-instance-rules, GET /ignore-origin-instance-rules/new, POST /ignore-origin-instance-rules/new, GET /ignore-origin-instance-rules/{id}/edit, POST /ignore-origin-instance-rules/{id}/edit, DELETE /ignore-origin-instance-rules/{id} |  |  |  |  |
| Help pages | schermata |  | Web application | Browser | Howto (with the bookmarklet), Quickstart and About. | src/Controller/StaticController.php, templates/Static | `[{"at": "src/Controller/StaticController.php:17", "has": "/howto"}]` |  | GET /howto, GET /quickstart, GET /about |  |  |  |  |
| Session files | filesystem |  | Web application |  | The sessions of the signed-in users, one folder per environment. | var/sessions | `[{"at": "app/config/config.yml:32", "has": "var/sessions"}]` |  |  |  |  |  |  |
| Log files | filesystem |  | Web application |  | The log of each environment. | var/logs | `[{"at": "app/AppKernel.php:99", "has": "/var/logs"}]` |  |  |  |  |  |  |
| Cache folder | filesystem |  | Web application |  | The compiled container, templates and cached settings of each environment. | var/cache | `[{"at": "app/AppKernel.php:94", "has": "/var/cache/"}]` |  |  |  |  |  |  |
| Authentication | autenticazione |  | wallabag |  | The firewalls, the voters and the account events: sign-in, second factor, registration, reset and creation of the preferences. | app/config/security.yml, src/Security, src/Event/Listener, src/Form/Type/CompromisedPasswordExtension.php, src/Event/Subscriber/AccessDeniedToNotFoundSubscriber.php | `[{"at": "app/config/security.yml:42", "has": "form_login"}]` |  |  |  |  |  |  |
| Two-factor code mailer | funzionalità |  | Authentication |  | Sends the six-digit sign-in code by e-mail. | src/Mailer/AuthCodeMailer.php, templates/TwoFactor | `[{"at": "src/Mailer/AuthCodeMailer.php:36", "has": "sendAuthCode"}]` |  |  |  |  |  |  |
| Article processing | funzionalità |  | wallabag |  | What the pages, the API, the console and the queue consumers share: fetching, tagging, images, export and import of entries. | src/Helper, src/HttpClient, src/SiteConfig, src/Import, src/Operator, src/Event/EntrySavedEvent.php, src/Event/EntryDeletedEvent.php, src/Event/Subscriber/DownloadImagesSubscriber.php | `[{"at": "app/config/services.yml:206", "has": "Graby"}]` |  |  |  |  |  |  |
| Content fetching | funzionalità |  | Article processing |  | Fetches a page with Graby, signs in to the site when it must, and fills the entry. | src/Helper/ContentProxy.php, src/HttpClient, src/SiteConfig, src/Helper/CryptoProxy.php, src/Helper/RuleBasedIgnoreOriginProcessor.php | `[{"at": "src/Helper/ContentProxy.php:43", "has": "function updateEntry"}]` |  |  |  |  |  |  |
| Rule-based tagging | funzionalità |  | Article processing |  | Applies the tagging rules of a user to an entry. | src/Helper/RuleBasedTagger.php, src/Operator | `[{"at": "src/Helper/RuleBasedTagger.php:30", "has": "function tag"}]` |  |  |  |  |  |  |
| Image downloading | funzionalità |  | Article processing |  | Keeps a local copy of the images of an entry when the setting is on, and removes it with the entry. | src/Event/Subscriber/DownloadImagesSubscriber.php, src/Helper/DownloadImages.php, src/Event/EntrySavedEvent.php, src/Event/EntryDeletedEvent.php | `[{"at": "src/Event/Subscriber/DownloadImagesSubscriber.php:26", "has": "onEntrySaved"}]` |  |  |  |  |  |  |
| Downloaded images folder | filesystem |  | Image downloading |  | The local copies of the images of the entries. | web/assets/images | `[{"at": "app/config/services.yml:264", "has": "web/assets/images"}]` |  |  |  |  |  |  |
| Export | funzionalità |  | Article processing |  | Writes one or more entries as EPUB, PDF, CSV, JSON, XML, TXT or Markdown. | src/Helper/EntriesExport.php, src/Controller/ExportController.php | `[{"at": "src/Helper/EntriesExport.php:130", "has": "function exportAs"}]` |  | GET /export/{entry}.{format}, GET /export/{category}.{format} |  |  |  |  |
| Importers | funzionalità |  | Article processing |  | One reader per source of exported bookmarks, all writing entries the same way or queueing them. | src/Import | `[{"at": "src/Import/AbstractImport.php:140", "has": "function parseEntries"}]` |  |  |  |  |  |  |
| REST API | servizio o API |  | wallabag |  | The JSON API of the mobile apps, the browser extensions and any other client, protected by OAuth. | src/Controller/Api | `[{"at": "app/config/security.yml:30", "has": "/api/.*"}]` |  |  |  |  |  |  |
| Entries API | servizio o API |  | REST API |  | The routes that list, save, change, reload, export, tag and delete entries. | src/Controller/Api/EntryRestController.php | `[{"at": "src/Controller/Api/EntryRestController.php:312", "has": "/api/entries.{_format}"}]` |  | GET /api/entries/exists.{_format}, GET /api/entries.{_format}, GET /api/entries/{entry}.{_format}, GET /api/entries/{entry}/export.{_format}, DELETE /api/entries/list.{_format}, POST /api/entries/lists.{_format}, POST /api/entries.{_format}, PATCH /api/entries/{entry}.{_format}, PATCH /api/entries/{entry}/reload.{_format}, DELETE /api/entries/{entry}.{_format}, GET /api/entries/{entry}/tags.{_format}, POST /api/entries/{entry}/tags.{_format}, DELETE /api/entries/{entry}/tags/{tag}.{_format}, DELETE /api/entries/tags/list.{_format}, POST /api/entries/tags/lists.{_format} |  |  |  |  |
| Tags API | servizio o API |  | REST API |  | The routes that list and delete tags. | src/Controller/Api/TagRestController.php | `[{"at": "src/Controller/Api/TagRestController.php:31", "has": "/api/tags.{_format}"}]` |  | GET /api/tags.{_format}, DELETE /api/tag/label.{_format}, DELETE /api/tags/label.{_format}, DELETE /api/tags/{tag}.{_format} |  |  |  |  |
| Annotations API | servizio o API |  | REST API |  | The annotation routes of the API, which forward to the annotation endpoints. | src/Controller/Api/AnnotationRestController.php | `[{"at": "src/Controller/Api/AnnotationRestController.php:44", "has": "AnnotationController::getAnnotationsAction"}]` |  | GET /api/annotations/{entry}.{_format}, POST /api/annotations/{entry}.{_format}, PUT /api/annotations/{annotation}.{_format}, DELETE /api/annotations/{annotation}.{_format} |  |  |  |  |
| Search API | servizio o API |  | REST API |  | The full-text search of the entries. | src/Controller/Api/SearchRestController.php | `[{"at": "src/Controller/Api/SearchRestController.php:60", "has": "/api/search"}]` |  | GET /api/search.{_format} |  |  |  |  |
| Account API | servizio o API |  | REST API |  | The routes of the user, the preferences, the tagging rules and the version of the instance. | src/Controller/Api/UserRestController.php, src/Controller/Api/ConfigRestController.php, src/Controller/Api/TaggingRuleRestController.php, src/Controller/Api/WallabagRestController.php | `[{"at": "src/Controller/Api/UserRestController.php:37", "has": "/api/user"}]` |  | GET /api/user.{_format}, PUT /api/user.{_format}, GET /api/config.{_format}, GET /api/taggingrule/export.{_format}, GET /api/version.{_format}, GET /api/info.{_format} |  |  |  |  |
| API documentation | schermata |  | REST API | Browser | The Swagger page of the API and its JSON description, served by NelmioApiDocBundle. | app/config/routing.yml, app/config/config.yml | `[{"at": "app/config/routing.yml:11", "has": "/api/doc"}]` |  | GET /api/doc/, GET /api/doc.json |  |  |  |  |
| OAuth token endpoint | autenticazione |  | REST API |  | The route of FOSOAuthServerBundle that gives the access and refresh tokens. | app/config/routing.yml, app/config/config.yml | `[{"at": "app/config/security.yml:26", "has": "^/oauth/v2/token"}]` |  | POST /oauth/v2/token |  |  |  |  |
| Feeds | servizio o API |  | wallabag |  | The Atom feeds of a user, addressed by the user name and a private feed token. | src/Controller/FeedController.php, src/ParamConverter, templates/Entry/entries.xml.twig | `[{"at": "src/Controller/FeedController.php:35", "has": "/feed/{username}"}]` |  | GET /feed/{username}/{token}/unread/{page}, GET /feed/{username}/{token}/archive/{page}, GET /feed/{username}/{token}/starred/{page}, GET /feed/{username}/{token}/all/{page}, GET /feed/{username}/{token}/tags/{slug}/{page}, GET /{username}/{token}/unread.xml, GET /{username}/{token}/archive.xml, GET /{username}/{token}/starred.xml, GET /{username}/{token}/all.xml, GET /{username}/{token}/tags/{slug}.xml |  |  |  |  |
| OPDS catalog | servizio o API |  | wallabag |  | The catalog of the entries as EPUB books for e-readers, addressed like the feeds. | src/Controller/OpdsController.php, src/ParamConverter, templates/Opds | `[{"at": "src/Controller/OpdsController.php:47", "has": "/opds/{username}"}]` |  | GET /opds/{username}/{token}, GET /opds/{username}/{token}/{type}/{page}, GET /opds/{username}/{token}/digest.epub, GET /opds/{username}/{token}/entries/{id}.epub |  |  |  |  |
| Console | funzionalità |  | wallabag | Terminal | The commands an administrator runs on the server: installation, imports, export, users and maintenance. | bin/console, src/Command | `[{"at": "bin/console:5", "has": "autoload_runtime"}]` |  |  |  |  |  |  |
| Install command | funzionalità |  | Console | Terminal | Checks the requirements, creates the schema, the first administrator and the default settings. | src/Command/InstallCommand.php | `[{"at": "src/Command/InstallCommand.php:30", "has": "wallabag:install"}]` |  |  |  |  |  |  |
| Import commands | funzionalità |  | Console | Terminal | Import a file of entries or a single URL for a user. | src/Command/Import/ImportCommand.php, src/Command/Import/UrlCommand.php | `[{"at": "src/Command/Import/ImportCommand.php:34", "has": "wallabag:import"}]` |  |  |  |  |  |  |
| Entry maintenance commands | funzionalità |  | Console | Terminal | Clean, reload, tag, hash, rewrite or export the entries. | src/Command/CleanDownloadedImagesCommand.php, src/Command/CleanDuplicatesCommand.php, src/Command/GenerateUrlHashesCommand.php, src/Command/ReloadEntryCommand.php, src/Command/TagAllCommand.php, src/Command/UpdatePicturesPathCommand.php, src/Command/ExportCommand.php | `[{"at": "src/Command/CleanDuplicatesCommand.php:20", "has": "wallabag:clean-duplicates"}]` |  |  |  |  |  |  |
| User commands | funzionalità |  | Console | Terminal | List and show the users, and create an API client for one of them. | src/Command/ListUserCommand.php, src/Command/ShowUserCommand.php, src/Command/CreateApiClientCommand.php | `[{"at": "src/Command/ListUserCommand.php:15", "has": "wallabag:user:list"}]` |  |  |  |  |  |  |
| Import queues | coda |  | wallabag | Redis, RabbitMQ | The 13 optional queues, one per importer, that hold the entries still to import. | app/config/services_redis.yml, app/config/services_rabbit.yml, src/Consumer, src/Redis | `[{"at": "app/config/services_redis.yml:12", "has": "wallabag.import.readability"}]` |  |  |  |  |  |  |
| Redis worker | coda |  | Import queues | Redis, Terminal | The console worker that reads one Redis queue and imports its entries. | src/Command/Import/RedisWorkerCommand.php, src/Consumer/RedisEntryConsumer.php, src/Consumer/AbstractConsumer.php | `[{"at": "src/Command/Import/RedisWorkerCommand.php:16", "has": "wallabag:import:redis-worker"}]` |  |  |  |  |  |  |
| RabbitMQ consumer | coda |  | Import queues | RabbitMQ, Terminal | The consumer that the RabbitMQ bundle runs for one queue to import its entries. | src/Consumer/AMQPEntryConsumer.php, src/Consumer/AbstractConsumer.php, app/config/services_rabbit.yml | `[{"at": "src/Consumer/AMQPEntryConsumer.php:10", "has": "function execute"}]` |  |  |  |  |  |  |
| Database | database |  | wallabag | SQLite, Mysql, MariaDB, Postgres | The relational database of the application: SQLite by default, another engine by its address. | src/Entity, src/Repository, src/Doctrine, migrations, src/Event/Subscriber/TablePrefixSubscriber.php, src/Event/Subscriber/SchemaAdapterSubscriber.php, src/Event/Subscriber/SQLiteCascadeDeleteSubscriber.php | `[{"at": "app/config/config.yml:78", "has": "DATABASE_URL"}]` |  |  |  |  |  |  |
| Entry | entità |  | Database | Database | A saved page with its content, status and public identifier. | src/Entity/Entry.php, src/Repository/EntryRepository.php, store:database/entry, store:database/entry_tag | `[{"at": "src/Entity/Entry.php:25", "has": "entry"}]` |  |  |  |  |  |  |
| Tag | entità |  | Database | Database | A label put on entries, shared by every user of the instance. | src/Entity/Tag.php, src/Repository/TagRepository.php, store:database/tag | `[{"at": "src/Entity/Tag.php:17", "has": "tag"}]` |  |  |  |  |  |  |
| Annotation | entità |  | Database | Database | A note of a user on a passage of an entry. | src/Entity/Annotation.php, src/Repository/AnnotationRepository.php, store:database/annotation | `[{"at": "src/Entity/Annotation.php:18", "has": "annotation"}]` |  |  |  |  |  |  |
| User | entità |  | Database | Database | An account with its roles, password hash and second factors. | src/Entity/User.php, src/Repository/UserRepository.php, store:database/user | `[{"at": "src/Entity/User.php:25", "has": "user"}]` |  |  |  |  |  |  |
| User configuration | entità |  | Database | Database | The preferences of one user, with the feed token. | src/Entity/Config.php, src/Repository/ConfigRepository.php, store:database/config | `[{"at": "src/Entity/Config.php:15", "has": "config"}]` |  |  |  |  |  |  |
| Tagging rule | entità |  | Database | Database | A condition of a user and the tags it adds. | src/Entity/TaggingRule.php, src/Repository/TaggingRuleRepository.php, store:database/tagging_rule | `[{"at": "src/Entity/TaggingRule.php:16", "has": "tagging_rule"}]` |  |  |  |  |  |  |
| Ignore origin user rule | entità |  | Database | Database | A condition of one user under which the first address of a redirected entry is dropped. | src/Entity/IgnoreOriginUserRule.php, src/Repository/IgnoreOriginUserRuleRepository.php, store:database/ignore_origin_user_rule | `[{"at": "src/Entity/IgnoreOriginUserRule.php:13", "has": "ignore_origin_user_rule"}]` |  |  |  |  |  |  |
| Ignore origin instance rule | entità |  | Database | Database | The same condition for every user of the instance. | src/Entity/IgnoreOriginInstanceRule.php, src/Repository/IgnoreOriginInstanceRuleRepository.php, store:database/ignore_origin_instance_rule | `[{"at": "src/Entity/IgnoreOriginInstanceRule.php:13", "has": "ignore_origin_instance_rule"}]` |  |  |  |  |  |  |
| Internal setting | entità |  | Database | Database | A named setting of the whole instance. | src/Entity/InternalSetting.php, app/config/wallabag.yml, store:database/internal_setting | `[{"at": "src/Entity/InternalSetting.php:14", "has": "internal_setting"}]` |  |  |  |  |  |  |
| Site credential | entità |  | Database | Database | The encrypted account of a user on a site that asks for a login. | src/Entity/SiteCredential.php, src/Repository/SiteCredentialRepository.php, store:database/site_credential | `[{"at": "src/Entity/SiteCredential.php:13", "has": "site_credential"}]` |  |  |  |  |  |  |
| API client | entità |  | Database | Database | An OAuth client of a user. | src/Entity/Api/Client.php, src/Repository/Api/ClientRepository.php, store:database/oauth2_clients | `[{"at": "src/Entity/Api/Client.php:14", "has": "oauth2_clients"}]` |  |  |  |  |  |  |
| Access token | entità |  | Database | Database | An OAuth access token. | src/Entity/Api/AccessToken.php, store:database/oauth2_access_tokens | `[{"at": "src/Entity/Api/AccessToken.php:9", "has": "oauth2_access_tokens"}]` |  |  |  |  |  |  |
| Refresh token | entità |  | Database | Database | An OAuth refresh token. | src/Entity/Api/RefreshToken.php, store:database/oauth2_refresh_tokens | `[{"at": "src/Entity/Api/RefreshToken.php:9", "has": "oauth2_refresh_tokens"}]` |  |  |  |  |  |  |
| Authorization code | entità |  | Database | Database | An OAuth authorization code; no route of the project gives one, only the token route is mounted. | src/Entity/Api/AuthCode.php, store:database/oauth2_auth_codes | `[{"at": "src/Entity/Api/AuthCode.php:9", "has": "oauth2_auth_codes"}]` |  |  |  |  |  |  |
| Documentation site | applicazione |  | wallabag | Browser, Netlify | The Hugo site of the documentation, doc.wallabag.org. | doc | `[{"at": "doc/hugo.yaml:1", "has": "doc.wallabag.org"}]` |  |  |  |  |  |  |
| Development tooling | altro |  | wallabag |  | What builds, tests, installs and releases the application. | .github, scripts, docker, Makefile, compose.yaml, package.json, webpack.config.js, tests, fixtures | `[{"at": "Makefile:118", "has": "lint:"}]` |  |  |  |  |  |  |
| Continuous integration | altro |  | Development tooling | Github Actions | The workflows that test, check, package and auto-merge. | .github/workflows | `[{"at": ".github/workflows/continuous-integration.yml:1", "has": "CI"}]` |  |  |  |  |  |  |
| Test suite | altro |  | Development tooling |  | The PHPUnit suites: unit, integration and functional. | tests, phpunit.xml.dist | `[{"at": "phpunit.xml.dist:15", "has": "unit"}]` |  |  |  |  |  |  |
| Sample data | altro |  | Development tooling |  | The fixtures of a development instance. | fixtures | `[{"at": "app/config/services_dev.yml:2", "has": "Fixtures"}]` |  |  |  |  |  |  |
| Front-end build | altro |  | Development tooling |  | The webpack Encore build of the scripts and styles. | webpack.config.js, package.json, postcss.config.js, assets | `[{"at": "webpack.config.js:10", "has": "web/build/"}]` |  |  |  |  |  |  |
| Development stack | altro |  | Development tooling |  | The Docker Compose stack of a developer: PHP and Redis, the other services commented. | compose.yaml, docker | `[{"at": "compose.yaml:3", "has": "php:"}]` |  |  |  |  |  |  |
| Install and update scripts | altro |  | Development tooling | Terminal | The scripts of make install and make update. | scripts/install.sh, scripts/update.sh, scripts/require.sh | `[{"at": "Makefile:41", "has": "install.sh"}]` |  |  |  |  |  |  |
| Release script | altro |  | Development tooling |  | The script that clones a version, builds it and packs it. | scripts/release.sh | `[{"at": "scripts/release.sh:18", "has": "tar czf"}]` |  |  |  |  |  |  |
| SQLite | database | external |  |  | The default database engine, a file under data/db. |  | `[{"at": "app/config/env_fallback.yml:21", "has": "sqlite:///"}]` | app/config/env_fallback.yml:21 |  | sqlite | provider | default relational database | database file opened by Doctrine |
| Mysql | database | external |  |  | A documented alternative to SQLite. |  | `[{"at": "src/Command/InstallCommand.php:223", "has": "pdo_mysql"}]` | src/Command/InstallCommand.php:223, docker/php/Dockerfile:54 |  | mysql | provider | alternative relational database | SQL connection by address |
| MariaDB | database | external |  |  | A documented alternative to SQLite, a commented service of the Compose stack. |  | `[{"at": "compose.yaml:61", "has": "mariadb:10"}]` | compose.yaml:61 |  | mariadb | provider | alternative relational database | SQL connection by address |
| Postgres | database | external |  |  | A documented alternative to SQLite, a commented service of the Compose stack. |  | `[{"at": "compose.yaml:49", "has": "postgres:11-alpine"}]` | compose.yaml:49, src/Command/InstallCommand.php:224 |  | postgresql | provider | alternative relational database | SQL connection by address |
| Redis | database | external |  |  | Holds the import queues when the Redis setting is on. |  | `[{"at": "app/config/services.yml:252", "has": "REDIS_URL"}]` | app/config/services.yml:252, compose.yaml:75 |  | redis | provider | queue of the asynchronous imports | Redis protocol through Predis |
| RabbitMQ | coda | external |  |  | Holds the import queues when the RabbitMQ setting is on. |  | `[{"at": "app/config/config.yml:250", "has": "RABBITMQ_URL"}]` | app/config/config.yml:250 |  | rabbitmq | provider | queue of the asynchronous imports | AMQP protocol through the RabbitMQ bundle |
| SMTP server | servizio o API | external |  |  | The mail server that carries the messages of the application. |  | `[{"at": "app/config/config.yml:42", "has": "MAILER_DSN"}]` | app/config/config.yml:42 |  |  | provider | outgoing e-mail | mail protocol by address |
| Gmail | servizio o API | external |  |  | An installed transport of the mailer. |  | `[{"at": "composer.json:139", "has": "symfony/google-mailer"}]` | composer.json:139 |  | google.gmail | provider | alternative outgoing e-mail | mail transport of Symfony Mailer, when the address names it |
| Sentry | servizio o API | external |  |  | Receives the errors of a production instance when its address is set. |  | `[{"at": "app/config/config_prod.yml:24", "has": "SENTRY_DSN"}]` | app/config/config_prod.yml:24 |  | sentry | provider | error tracking | events sent by the Symfony bundle |
| Matomo | servizio o API | external |  |  | Counts the visits when the setting is on. |  | `[{"at": "templates/base.html.twig:71", "has": "matomo("}]` | templates/base.html.twig:71 |  | matomo | provider | audience measurement | tracking script in the pages |
| Have I Been Pwned | servizio o API | external |  |  | The service the NotCompromisedPassword constraint asks when the check is enabled. |  | `[{"at": "src/Form/Type/CompromisedPasswordExtension.php:18", "has": "NotCompromisedPassword"}]` | app/config/config.yml:24, src/Form/Type/CompromisedPasswordExtension.php:18 |  |  | provider | check of compromised passwords | API calls by the Symfony validator |
| Article web site | servizio o API | external |  |  | Any site whose page a user saves. |  | `[{"at": "src/Helper/ContentProxy.php:54", "has": "fetchContent"}]` | src/HttpClient/WallabagClient.php:33, src/Helper/DownloadImages.php:131 |  |  | piattaforma di integrazione | source of the saved pages and images | HTTP requests for the page, its images and its login form |
| X | servizio o API | external |  |  | The Twitter share page. |  | `[{"at": "templates/Entry/entry.html.twig:199", "has": "twitter.com/share"}]` | templates/Entry/entry.html.twig:199 |  | twitter | piattaforma di integrazione | social network an entry is shared to | link opened in the browser |
| Diaspora | servizio o API | external |  |  | The pod named in the settings. |  | `[{"at": "templates/Entry/entry.html.twig:213", "has": "diaspora_url"}]` | templates/Entry/entry.html.twig:213, app/config/wallabag.yml:53 |  |  | piattaforma di integrazione | social network an entry is shared to | link opened in the browser |
| Unmark | servizio o API | external |  |  | The Unmark instance named in the settings. |  | `[{"at": "templates/Entry/entry.html.twig:220", "has": "unmark_url"}]` | templates/Entry/entry.html.twig:220 |  |  | piattaforma di integrazione | bookmark manager an entry is shared to | link opened in the browser |
| linkding | servizio o API | external |  |  | The linkding instance named in the settings. |  | `[{"at": "templates/Entry/entry.html.twig:227", "has": "linkding_url"}]` | templates/Entry/entry.html.twig:227 |  |  | piattaforma di integrazione | bookmark manager an entry is shared to | link opened in the browser |
| Shaarli | servizio o API | external |  |  | The Shaarli instance named in the settings, or the one a bookmark file comes from. |  | `[{"at": "templates/Entry/entry.html.twig:206", "has": "shaarli_url"}]` | templates/Entry/entry.html.twig:206, src/Import/ShaarliImport.php:11 |  |  | piattaforma di integrazione | bookmark manager an entry is shared to and source of imported bookmarks | link opened in the browser, and one-off import of an exported HTML file |
| Pocket | servizio o API | external |  |  | The read-it-later service. |  | `[{"at": "src/Import/PocketCsvImport.php:13", "has": "Pocket CSV"}]` | src/Import/PocketCsvImport.php:13, src/Import/PocketHtmlImport.php:13 |  |  | piattaforma di integrazione | source of imported bookmarks | one-off import of an exported CSV or HTML file |
| Instapaper | servizio o API | external |  |  | The read-it-later service. |  | `[{"at": "src/Import/InstapaperImport.php:13", "has": "Instapaper"}]` | src/Import/InstapaperImport.php:13 |  |  | piattaforma di integrazione | source of imported bookmarks | one-off import of an exported CSV file |
| Pinboard | servizio o API | external |  |  | The bookmarking service. |  | `[{"at": "src/Import/PinboardImport.php:13", "has": "Pinboard"}]` | src/Import/PinboardImport.php:13 |  |  | piattaforma di integrazione | source of imported bookmarks | one-off import of an exported JSON file |
| Readability | servizio o API | external |  |  | The read-it-later service. |  | `[{"at": "src/Import/ReadabilityImport.php:13", "has": "Readability"}]` | src/Import/ReadabilityImport.php:13 |  |  | piattaforma di integrazione | source of imported bookmarks | one-off import of an exported JSON file |
| Delicious | servizio o API | external |  |  | The bookmarking service. |  | `[{"at": "src/Import/DeliciousImport.php:13", "has": "Delicious"}]` | src/Import/DeliciousImport.php:13 |  |  | piattaforma di integrazione | source of imported bookmarks | one-off import of an exported JSON file |
| Omnivore | servizio o API | external |  |  | The read-it-later service. |  | `[{"at": "src/Import/OmnivoreImport.php:13", "has": "Omnivore"}]` | src/Import/OmnivoreImport.php:13 |  |  | piattaforma di integrazione | source of imported bookmarks | one-off import of an exported JSON file |
| elCurator | servizio o API | external |  |  | The content curation service. |  | `[{"at": "src/Import/ElcuratorImport.php:9", "has": "elcurator"}]` | src/Import/ElcuratorImport.php:9 |  |  | piattaforma di integrazione | source of imported bookmarks | one-off import of an exported JSON file |
| Firefox | altro | external |  |  | The browser whose bookmarks are imported. |  | `[{"at": "src/Import/FirefoxImport.php:11", "has": "Firefox"}]` | src/Import/FirefoxImport.php:11 |  |  | piattaforma di integrazione | source of imported bookmarks | one-off import of a JSON bookmark backup |
| Chrome | altro | external |  |  | The browser whose bookmarks are imported. |  | `[{"at": "src/Import/ChromeImport.php:11", "has": "Chrome"}]` | src/Import/ChromeImport.php:11 |  |  | piattaforma di integrazione | source of imported bookmarks | one-off import of the JSON bookmarks file |
| wallabag v1 instance | applicazione | external |  |  | An old instance whose entries are moved here. |  | `[{"at": "src/Import/WallabagV1Import.php:27", "has": "wallabag v1"}]` | src/Import/WallabagV1Import.php:27 |  |  | piattaforma di integrazione | source of imported entries | one-off import of an exported JSON file |
| wallabag v2 instance | applicazione | external |  |  | Another instance whose entries are moved here. |  | `[{"at": "src/Import/WallabagV2Import.php:9", "has": "wallabag v2"}]` | src/Import/WallabagV2Import.php:9 |  |  | piattaforma di integrazione | source of imported entries | one-off import of an exported JSON file |
| API client app | applicazione | external |  |  | A browser extension, a mobile app or any other program of a user. |  | `[{"at": "app/config/parameters_addons.yml:3", "has": "wallabagger"}]` | app/config/parameters_addons.yml:3, app/config/parameters_addons.yml:7 |  |  | piattaforma di integrazione | client of the REST API | HTTP calls with an OAuth token |
| Feed reader | applicazione | external |  |  | The program a user follows the feeds with. |  | `[{"at": "src/Controller/FeedController.php:149", "has": "application/atom+xml"}]` | src/Controller/FeedController.php:35 |  |  | piattaforma di integrazione | reader of the Atom feeds | HTTP requests with the feed token in the address |
| OPDS reader | applicazione | external |  |  | The e-reader program a user opens the catalog with. |  | `[{"at": "templates/Opds/navigation.xml.twig:6", "has": "opds-catalog"}]` | src/Controller/OpdsController.php:47 |  |  | piattaforma di integrazione | e-reader that downloads the entries as books | HTTP requests with the feed token in the address |
| GitHub | servizio o API | external |  |  | Where the source and the release packages live. |  | `[{"at": "scripts/release.sh:12", "has": "github.com/wallabag/wallabag.git"}]` | scripts/release.sh:12 |  | github | provider | host of the repository and of the releases | git operations, release uploads and API calls |
| Github Actions | servizio o API | external |  |  | Runs the continuous integration. |  | `[{"at": ".github/workflows/continuous-integration.yml:24", "has": "ubuntu-latest"}]` | .github/workflows/continuous-integration.yml:3 |  | github.actions | provider | runner of the workflows | workflows started by repository events |
| Codecov | servizio o API | external |  |  | Receives the coverage of the tests and the size of the bundles. |  | `[{"at": ".github/workflows/continuous-integration.yml:126", "has": "codecov/codecov-action"}]` | .github/workflows/continuous-integration.yml:126, webpack.config.js:35 |  | codecov | provider | coverage, test results and bundle analysis | uploads from the workflows and from the webpack plugin |
| Dependabot | servizio o API | external |  |  | Opens the pull requests that update the dependencies. |  | `[{"at": ".github/dependabot.yml:3", "has": "npm"}]` | .github/dependabot.yml:3 |  | dependabot | provider | dependency updates | scheduled pull requests |
| Netlify | servizio o API | external |  |  | Builds and serves the documentation site. |  | `[{"at": "doc/netlify.toml:9", "has": "context.production"}]` | doc/netlify.toml:1 |  | netlify | provider | build and hosting of the documentation | builds started by the repository |
| Import upload folder | filesystem | external |  |  | The folder var/import, where an uploaded file stays while it is imported. |  | `[{"at": "app/config/wallabag.yml:187", "has": "var/import"}]` | app/config/wallabag.yml:187 |  |  |  |  |  |
| Site credentials key | filesystem | external |  |  | The file under data that holds the key the site credentials are encrypted with. |  | `[{"at": "src/Helper/CryptoProxy.php:25", "has": "file_put_contents"}]` | src/Helper/CryptoProxy.php:25 |  |  |  |  |  |
| Built assets | filesystem | external |  |  | The folder web/build the front-end build writes and the pages read. |  | `[{"at": "app/config/config.yml:40", "has": "web/build/manifest.json"}]` | webpack.config.js:10, app/config/config.yml:40 |  |  |  |  |  |
| Custom stylesheet | filesystem | external |  |  | The optional file web/custom.css of the administrator. |  | `[{"at": "templates/base.html.twig:39", "has": "custom.css"}]` | templates/base.html.twig:39 |  |  |  |  |  |
| Export file | filesystem | external |  |  | The JSON file the export command writes. |  | `[{"at": "src/Command/ExportCommand.php:77", "has": "file_put_contents"}]` | src/Command/ExportCommand.php:77 |  |  |  |  |  |
| Release package | filesystem | external |  |  | The compressed archive of a version. |  | `[{"at": "scripts/release.sh:18", "has": "tar.gz"}]` | scripts/release.sh:18 |  |  |  |  |  |

## 4. Flows

### Sign-in with a password

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Reader, Log in, Authentication, User, Session files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Log in | submit of the login form |

**Effects**

| node | what |
| --- | --- |
| Session files | an open session |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Log in | user name and password | usa | templates/bundles/FOSUserBundle/Security/login.html.twig:4 | loginform |
| 2 | Log in | Authentication | credentials | chiama | templates/bundles/FOSUserBundle/Security/login.html.twig:4 | fos_user_security_check |
| 3 | User | Authentication | account by name or e-mail | legge | app/config/security.yml:43 | provider: fos_userbundle |
| 4 | Authentication | Session files | session | scrive | app/config/config.yml:32 | save_path |

### Failed sign-in record

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Authentication, Log files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Authentication | POST /login_check that fails |

**Effects**

| node | what |
| --- | --- |
| Log files | an error line |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Authentication | Log files | user name, address and user agent | scrive | src/Event/Listener/AuthenticationFailureListener.php:32 | Authentication failure for user |

### Sign-in with a second factor

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Reader, Two-factor authentication, Authentication, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Two-factor authentication | submit of the code |

**Effects**

| node | what |
| --- | --- |
| Authentication | the sign-in is complete |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Two-factor authentication | code | usa | templates/Authentication/form.html.twig:5 | <form |
| 2 | Two-factor authentication | Authentication | code | chiama | templates/Authentication/form.html.twig:5 | 2fa_login_check |
| 3 | User | Authentication | second factors of the account | legge | app/config/security.yml:59 | provider: fos_userbundle |

### Sign-in code by e-mail

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Authentication, Two-factor code mailer, SMTP server, Reader |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Authentication | POST /login_check of a user with e-mail codes |

**Effects**

| node | what |
| --- | --- |
| Reader | the code arrives |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Authentication | Two-factor code mailer | user and code | chiama | app/config/config.yml:245 | AuthCodeMailer |
| 2 | Two-factor code mailer | SMTP server | e-mail with the code | trasferisce | src/Mailer/AuthCodeMailer.php:61 | mailer->send |
| 3 | SMTP server | Reader | e-mail with the code | trasferisce | src/Mailer/AuthCodeMailer.php:56 | getEmailAuthRecipient |

### Account registration

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Create an account, Authentication, Have I Been Pwned, User, User configuration, SMTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Create an account | submit of the registration form |

**Effects**

| node | what |
| --- | --- |
| User | a new account |
| SMTP server | a confirmation e-mail |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Create an account | name, e-mail and password | usa | templates/bundles/FOSUserBundle/Registration/register_content.html.twig:3 | form_start |
| 2 | Create an account | Authentication | account data | chiama | templates/bundles/FOSUserBundle/Registration/register_content.html.twig:3 | fos_user_registration_register |
| 3 | Authentication | Have I Been Pwned | password check | chiama | src/Form/Type/CompromisedPasswordExtension.php:18 | NotCompromisedPassword |
| 4 | Authentication | User | new account | scrive | app/config/config.yml:201 | user_class |
| 5 | Authentication | User configuration | default preferences | scrive | src/Event/Listener/CreateConfigListener.php:64 | persist($config) |
| 6 | Authentication | SMTP server | confirmation e-mail | trasferisce | app/config/config.yml:207 | WALLABAG_CONFIRMATION_ENABLED |

### Password reset by e-mail

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Password reset, Authentication, User, SMTP server, Have I Been Pwned |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Password reset | submit of the reset request |

**Effects**

| node | what |
| --- | --- |
| User | the password is changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Password reset | user name or e-mail | usa | templates/bundles/FOSUserBundle/Resetting/request_content.html.twig:3 | <form |
| 2 | Password reset | Authentication | reset request | chiama | templates/bundles/FOSUserBundle/Resetting/request_content.html.twig:3 | fos_user_resetting_send_email |
| 3 | Authentication | SMTP server | e-mail with the reset link | trasferisce | app/config/config.yml:212 | fos_user.mailer.twig_symfony |
| 4 | Password reset | Authentication | new password | chiama | templates/bundles/FOSUserBundle/Resetting/reset_content.html.twig:3 | fos_user_resetting_reset |
| 5 | Authentication | Have I Been Pwned | password check | chiama | src/Form/Type/CompromisedPasswordExtension.php:24 | ResettingFormType |
| 6 | Authentication | User | new password hash | scrive | app/config/config.yml:201 | user_class |

### Two-factor setup with an app

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Reader, Config, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Config | button that enables the app factor |

**Effects**

| node | what |
| --- | --- |
| User | the app factor is on |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Config | request of the app factor | usa | templates/Config/index.html.twig:330 | config_otp_app |
| 2 | Config | User | shared key and backup codes | scrive | src/Controller/ConfigController.php:355 | updateUser |
| 3 | Reader | Config | first code | usa | templates/Config/otp_app.html.twig:39 | config_otp_app_check |
| 4 | Config | User | app factor enabled | scrive | src/Controller/ConfigController.php:407 | setGoogleAuthenticator(true) |

### Two-factor setup by e-mail

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Reader, Config, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Config | button that enables the e-mail factor |

**Effects**

| node | what |
| --- | --- |
| User | the e-mail factor is on |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Config | request of the e-mail factor | usa | templates/Config/index.html.twig:312 | config_otp_email |
| 2 | Config | User | e-mail factor enabled | scrive | src/Controller/ConfigController.php:289 | setEmailTwoFactor(true) |

### Password change

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Reader, Config, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Config | submit of the password form |

**Effects**

| node | what |
| --- | --- |
| User | the password is changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Config | old and new password | usa | templates/Config/index.html.twig:350 | form.pwd |
| 2 | Config | User | new password | scrive | src/Controller/ConfigController.php:94 | updateUser |

### OAuth token grant

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | API client app, OAuth token endpoint, API client, User, Access token, Refresh token |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | OAuth token endpoint | POST /oauth/v2/token |

**Effects**

| node | what |
| --- | --- |
| API client app | an access token |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client app | OAuth token endpoint | client and user credentials | chiama | app/config/routing.yml:21 | fos_oauth_server_token |
| 2 | API client | OAuth token endpoint | client and its allowed grants | legge | app/config/config.yml:216 | client_class |
| 3 | User | OAuth token endpoint | account by name or e-mail | legge | app/config/config.yml:221 | user_provider |
| 4 | OAuth token endpoint | Access token | new access token | scrive | app/config/config.yml:217 | access_token_class |
| 5 | OAuth token endpoint | Refresh token | new refresh token | scrive | app/config/config.yml:218 | refresh_token_class |

### API request authorization

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | API client app, REST API, Access token |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | REST API | any /api route |

**Effects**

| node | what |
| --- | --- |
| REST API | the request runs as its user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client app | REST API | request with a bearer token | chiama | app/config/security.yml:30 | /api/.* |
| 2 | Access token | REST API | token and its user | legge | app/config/security.yml:31 | fos_oauth: true |

### Interface language choice

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Visitor, Log in, Session files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Log in | language button |

**Effects**

| node | what |
| --- | --- |
| Session files | the pages use the language |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Log in | language | usa | templates/bundles/FOSUserBundle/layout.html.twig:19 | changeLocale |
| 2 | Log in | Session files | language | scrive | src/Controller/ConfigController.php:678 | _locale |

### Entry saving from the site

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Save new entry, Entry, Content fetching, Article web site, Rule-based tagging, Tagging rule, Tag, Image downloading |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Save new entry | submit of the new entry form |

**Effects**

| node | what |
| --- | --- |
| Entry | the page is saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Save new entry | URL | usa | templates/Entry/new_form.html.twig:1 | new_entry |
| 2 | Entry | Save new entry | existing entry with the URL | legge | src/Controller/EntryController.php:753 | findByUrlAndUserId |
| 3 | Save new entry | Content fetching | entry and URL | chiama | src/Controller/EntryController.php:725 | contentProxy->updateEntry |
| 4 | Content fetching | Article web site | page request | chiama | src/Helper/ContentProxy.php:54 | fetchContent |
| 5 | Content fetching | Rule-based tagging | entry | chiama | src/Helper/ContentProxy.php:325 | tagger->tag |
| 6 | Tagging rule | Rule-based tagging | rules of the user | legge | src/Helper/RuleBasedTagger.php:123 | getTaggingRules |
| 7 | Rule-based tagging | Tag | existing or new tag | scrive | src/Helper/RuleBasedTagger.php:49 | addTag |
| 8 | Save new entry | Entry | entry | scrive | src/Controller/EntryController.php:205 | persist($entry) |
| 9 | Save new entry | Image downloading | saved entry event | attiva | src/Controller/EntryController.php:209 | EntrySavedEvent |

### Entry saving by bookmarklet

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Browser, Help pages, Save new entry, Content fetching, Article web site, Entry, Image downloading |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Save new entry | GET /bookmarklet |

**Effects**

| node | what |
| --- | --- |
| Entry | the page is saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Help pages | Browser | bookmarklet | trasferisce | templates/Static/howto.html.twig:52 | _bookmarklet |
| 2 | Browser | Save new entry | address of the open page | chiama | templates/Static/_bookmarklet.html.twig:1 | url('bookmarklet') |
| 3 | Save new entry | Content fetching | entry and URL | chiama | src/Controller/EntryController.php:725 | contentProxy->updateEntry |
| 4 | Content fetching | Article web site | page request | chiama | src/Helper/ContentProxy.php:54 | fetchContent |
| 5 | Save new entry | Entry | entry | scrive | src/Controller/EntryController.php:234 | persist($entry) |
| 6 | Save new entry | Image downloading | saved entry event | attiva | src/Controller/EntryController.php:238 | EntrySavedEvent |

### Entry saving by the API

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API client app, Entries API, Content fetching, Article web site, Entry, Image downloading |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Entries API | POST /api/entries |

**Effects**

| node | what |
| --- | --- |
| Entry | the page is saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client app | Entries API | URL and optional content | chiama | src/Controller/Api/EntryRestController.php:751 | /api/entries.{_format} |
| 2 | Entries API | Content fetching | entry, URL and given content | chiama | src/Controller/Api/EntryRestController.php:777 | contentProxy->updateEntry |
| 3 | Content fetching | Article web site | page request | chiama | src/Helper/ContentProxy.php:54 | fetchContent |
| 4 | Entries API | Entry | entry | scrive | src/Controller/Api/EntryRestController.php:818 | persist($entry) |
| 5 | Entries API | Image downloading | saved entry event | attiva | src/Controller/Api/EntryRestController.php:822 | EntrySavedEvent |

### Entry saving from the console

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Administrator, Import commands, Content fetching, Article web site, Entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Import commands | wallabag:import:url |

**Effects**

| node | what |
| --- | --- |
| Entry | the page is saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Import commands | user and URL | usa | src/Command/Import/UrlCommand.php:37 | wallabag:import:url |
| 2 | Import commands | Content fetching | entry and URL | chiama | src/Command/Import/UrlCommand.php:90 | contentProxy->updateEntry |
| 3 | Content fetching | Article web site | page request | chiama | src/Helper/ContentProxy.php:54 | fetchContent |
| 4 | Import commands | Entry | entry | scrive | src/Command/Import/UrlCommand.php:101 | persist($entry) |

### Entry list browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Entries, User configuration, Entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Entries | menu item of a list |

**Effects**

| node | what |
| --- | --- |
| Entries | the list is shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Entries | chosen list | usa | templates/layout.html.twig:61 | path('unread') |
| 2 | User configuration | Entries | default list of the user | legge | src/Controller/EntryController.php:56 | getDefaultHomepage |
| 3 | Entry | Entries | page of entries | legge | src/Controller/EntryController.php:691 | getQuery |

### Entry search

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Entries, Entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Entries | submit of the search form |

**Effects**

| node | what |
| --- | --- |
| Entries | the results are shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Entries | search term | usa | templates/Entry/search_form.html.twig:1 | path('search') |
| 2 | Entry | Entries | matching entries | legge | src/Controller/EntryController.php:649 | getBuilderForSearchByUser |

### Entry search by the API

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API client app, Search API, Entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Search API | GET /api/search |

**Effects**

| node | what |
| --- | --- |
| API client app | the results |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client app | Search API | search term | chiama | src/Controller/Api/SearchRestController.php:60 | /api/search |
| 2 | Entry | Search API | matching entries | legge | src/Controller/Api/SearchRestController.php:68 | getBuilderForSearchByUser |

### Entry list by the API

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API client app, Entries API, Entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Entries API | GET /api/entries |

**Effects**

| node | what |
| --- | --- |
| API client app | a page of entries |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client app | Entries API | filters | chiama | src/Controller/Api/EntryRestController.php:312 | /api/entries.{_format} |
| 2 | Entry | Entries API | page of entries | legge | src/Controller/Api/EntryRestController.php:333 | findEntries |

### Random entry opening

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Entries, Entry, Entry view |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Entries | random entry button |

**Effects**

| node | what |
| --- | --- |
| Entry view | an entry is shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Entries | list to draw from | usa | templates/Entry/entries.html.twig:27 | random_entry |
| 2 | Entry | Entries | random entry | legge | src/Controller/EntryController.php:384 | getRandomEntry |
| 3 | Entries | Entry view | redirect to the entry | attiva | src/Controller/EntryController.php:391 | 'view' |

### Entry reading

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Entries, Entry view, Entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Entries | click on a card |

**Effects**

| node | what |
| --- | --- |
| Entry view | the article is shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Entries | chosen entry | usa | templates/Entry/_card_list.html.twig:7 | path('view' |
| 2 | Entries | Entry view | entry id | chiama | templates/Entry/_card_preview.html.twig:28 | path('view' |
| 3 | Entry | Entry view | content of the entry | legge | src/Controller/EntryController.php:405 | 'entry' => $entry |

### Reading position memory

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | tecnico |
| nodes | Entry view, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Entry view | scroll of the article |

**Effects**

| node | what |
| --- | --- |
| Entry view | the article reopens where it was left |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Entry view | Browser | scroll percentage of the entry | scrive | assets/controllers/scroll_storage_controller.js:17 | localStorage |
| 2 | Browser | Entry view | saved scroll percentage | legge | assets/controllers/scroll_storage_controller.js:8 | localStorage |

### Theme choice

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Reader, Web application, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Web application | theme item of the account menu |

**Effects**

| node | what |
| --- | --- |
| Browser | the theme is kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Web application | light, dark or automatic theme | usa | templates/layout.html.twig:143 | useDark |
| 2 | Web application | Browser | theme cookie | scrive | assets/controllers/dark_theme_controller.js:23 | document.cookie |

### Entry reload

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Entry view, Content fetching, Article web site, Entry, Image downloading |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Entry view | reload button |

**Effects**

| node | what |
| --- | --- |
| Entry | the content is refreshed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Entry view | reload request | usa | templates/Entry/entry.html.twig:72 | reload_entry |
| 2 | Entry view | Content fetching | entry and its URL | chiama | src/Controller/EntryController.php:725 | contentProxy->updateEntry |
| 3 | Content fetching | Article web site | page request | chiama | src/Helper/ContentProxy.php:54 | fetchContent |
| 4 | Entry view | Entry | new content | scrive | src/Controller/EntryController.php:432 | persist($entry) |
| 5 | Entry view | Image downloading | saved entry event | attiva | src/Controller/EntryController.php:436 | EntrySavedEvent |

### Entries reload from the console

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | Administrator, Entry maintenance commands, Content fetching, Entry, Image downloading |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Entry maintenance commands | wallabag:entry:reload |

**Effects**

| node | what |
| --- | --- |
| Entry | the contents are refreshed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Entry maintenance commands | user and choice of entries | usa | src/Command/ReloadEntryCommand.php:21 | wallabag:entry:reload |
| 2 | Entry | Entry maintenance commands | entry | legge | src/Command/ReloadEntryCommand.php:90 | entryRepository->find |
| 3 | Entry maintenance commands | Content fetching | entry and its URL | chiama | src/Command/ReloadEntryCommand.php:92 | updateEntry |
| 4 | Entry maintenance commands | Entry | new content | scrive | src/Command/ReloadEntryCommand.php:93 | persist($entry) |
| 5 | Entry maintenance commands | Image downloading | saved entry event | attiva | src/Command/ReloadEntryCommand.php:96 | EntrySavedEvent |

### Entry archiving

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Entry view, Entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Entry view | mark as read button |

**Effects**

| node | what |
| --- | --- |
| Entry | the read status changes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Entry view | entry to mark as read or unread | usa | templates/Entry/entry.html.twig:30 | archive_entry |
| 2 | Entry view | Entry | read status | scrive | src/Controller/EntryController.php:454 | toggleArchive |

### Entry starring

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Entry view, Entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Entry view | star button |

**Effects**

| node | what |
| --- | --- |
| Entry | the star changes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Entry view | entry to star | usa | templates/Entry/entry.html.twig:41 | star_entry |
| 2 | Entry view | Entry | star and its date | scrive | src/Controller/EntryController.php:485 | toggleStar |

### Mass action on entries

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Entries, Tag, Entry, Image downloading |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Entries | a mass action button |

**Effects**

| node | what |
| --- | --- |
| Entry | every selected entry is changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Entries | selected entries and action | usa | templates/Entry/entries.html.twig:57 | mass_action |
| 2 | Tag | Entries | tag by its label | legge | src/Controller/EntryController.php:98 | findOneByLabel |
| 3 | Entries | Image downloading | deleted entry event | attiva | src/Controller/EntryController.php:135 | EntryDeletedEvent |
| 4 | Entries | Entry | status, tags or deletion | scrive | src/Controller/EntryController.php:140 | flush |

### Entry edit

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Edit an entry, Entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Edit an entry | submit of the edit form |

**Effects**

| node | what |
| --- | --- |
| Entry | the entry is changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Edit an entry | title and addresses | usa | templates/Entry/edit.html.twig:11 | name="entry" |
| 2 | Edit an entry | Entry | changed entry | scrive | src/Controller/EntryController.php:268 | persist($entry) |

### Entry update by the API

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API client app, Entries API, Entry, Image downloading |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Entries API | PATCH /api/entries/{entry} |

**Effects**

| node | what |
| --- | --- |
| Entry | the entry is changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client app | Entries API | changed fields | chiama | src/Controller/Api/EntryRestController.php:922 | api_patch_entries |
| 2 | Entries API | Entry | changed entry | scrive | src/Controller/Api/EntryRestController.php:959 | persist($entry) |
| 3 | Entries API | Image downloading | saved entry event | attiva | src/Controller/Api/EntryRestController.php:963 | EntrySavedEvent |

### Entry deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Entry view, Image downloading, Downloaded images folder, Entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Entry view | delete button |

**Effects**

| node | what |
| --- | --- |
| Entry | the entry is gone |
| Downloaded images folder | its images are gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Entry view | entry to delete | usa | templates/Entry/entry.html.twig:119 | delete_entry |
| 2 | Entry view | Image downloading | deleted entry event | attiva | src/Controller/EntryController.php:525 | EntryDeletedEvent |
| 3 | Image downloading | Downloaded images folder | removal of the images | scrive | src/Helper/DownloadImages.php:246 | unlink |
| 4 | Entry view | Entry | deletion | scrive | src/Controller/EntryController.php:527 | remove($entry) |

### Entry deletion by the API

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API client app, Entries API, Image downloading, Entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Entries API | DELETE /api/entries/{entry} |

**Effects**

| node | what |
| --- | --- |
| Entry | the entry is gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client app | Entries API | entry id | chiama | src/Controller/Api/EntryRestController.php:1047 | api_delete_entries |
| 2 | Entries API | Image downloading | deleted entry event | attiva | src/Controller/Api/EntryRestController.php:1066 | EntryDeletedEvent |
| 3 | Entries API | Entry | deletion | scrive | src/Controller/Api/EntryRestController.php:1068 | remove($entry) |

### Image download of an entry

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo, tecnico |
| nodes | Image downloading, Internal setting, Article web site, Downloaded images folder, Entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Image downloading | the entry saved event |

**Effects**

| node | what |
| --- | --- |
| Downloaded images folder | local copies of the images |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Internal setting | Image downloading | download_images_enabled | legge | app/config/services.yml:260 | download_images_enabled |
| 2 | Image downloading | Article web site | image requests | chiama | src/Helper/DownloadImages.php:131 | client->request |
| 3 | Image downloading | Downloaded images folder | images | scrive | src/Helper/DownloadImages.php:162 | file_put_contents |
| 4 | Image downloading | Entry | content with the local addresses | scrive | src/Event/Subscriber/DownloadImagesSubscriber.php:59 | persist($entry) |

### Article copy

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Article web site, Entry, Downloaded images folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Entry | an entry is fetched |

**Effects**

| node | what |
| --- | --- |
| Entry | a copy that does not follow the site until a reload |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Article web site | Entry | text of the page | stessa informazione | src/Helper/ContentProxy.php:275 | setContent |
| 2 | Article web site | Downloaded images folder | images of the page | stessa informazione | src/Helper/DownloadImages.php:162 | file_put_contents |

### Tag assignment

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Entry view, Tags, Tag, Entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Entry view | submit of the tag form |

**Effects**

| node | what |
| --- | --- |
| Entry | the entry has the tags |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Entry view | labels | usa | templates/Tag/new_form.html.twig:1 | new_tag |
| 2 | Entry view | Tags | entry id | chiama | templates/Entry/entry.html.twig:356 | TagController |
| 3 | Tags | Tag | existing or new tags | scrive | src/Controller/TagController.php:62 | assignTagsToEntry |
| 4 | Tags | Entry | tagged entry | scrive | src/Controller/TagController.php:67 | persist($entry) |

### Tag assignment by the API

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API client app, Entries API, Tag, Entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Entries API | POST /api/entries/{entry}/tags |

**Effects**

| node | what |
| --- | --- |
| Entry | the entry has the tags |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client app | Entries API | labels | chiama | src/Controller/Api/EntryRestController.php:1139 | api_post_entries_tags |
| 2 | Entries API | Tag | existing or new tags | scrive | src/Controller/Api/EntryRestController.php:1145 | assignTagsToEntry |
| 3 | Entries API | Entry | tagged entry | scrive | src/Controller/Api/EntryRestController.php:1148 | persist($entry) |

### Tag removal from an entry

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Entry view, Tags, Entry, Tag |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Entry view | remove button of a tag |

**Effects**

| node | what |
| --- | --- |
| Entry | the tag is off the entry |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Entry view | tag to remove | usa | templates/Entry/_tags.html.twig:8 | remove_tag |
| 2 | Entry view | Tags | entry and tag | chiama | templates/Entry/_tags.html.twig:8 | remove_tag |
| 3 | Tags | Entry | entry without the tag | scrive | src/Controller/TagController.php:97 | removeTag($tag) |
| 4 | Tags | Tag | deletion of an orphan tag | scrive | src/Controller/TagController.php:102 | remove($tag) |

### Tag rename

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Tags, Entry, Tag |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Tags | submit of the rename form |

**Effects**

| node | what |
| --- | --- |
| Entry | the entries carry the new tag |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Tags | new label | usa | templates/Tag/tags.html.twig:27 | tag_rename |
| 2 | Tag | Tags | tag with the new label | legge | src/Controller/TagController.php:200 | findOneByLabel |
| 3 | Tags | Entry | entries moved to the new tag | scrive | src/Controller/TagController.php:211 | assignTagsToEntry |

### Tag deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Tags, Entry, Tag |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Tags | delete button of a tag |

**Effects**

| node | what |
| --- | --- |
| Tag | the tag is gone for the user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Tags | tag to delete | usa | templates/Tag/tags.html.twig:37 | tag_delete |
| 2 | Tags | Entry | entries without the tag | scrive | src/Controller/TagController.php:284 | removeTag |
| 3 | Tags | Tag | deletion of an orphan tag | scrive | src/Controller/TagController.php:289 | remove($tag) |

### Tag deletion by the API

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API client app, Tags API, Entry, Tag |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Tags API | DELETE /api/tags/{tag} |

**Effects**

| node | what |
| --- | --- |
| Tag | the tag is gone for the user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client app | Tags API | tag id | chiama | src/Controller/Api/TagRestController.php:160 | api_delete_tag |
| 2 | Tags API | Entry | entries without the tag | scrive | src/Controller/Api/TagRestController.php:171 | removeTag |
| 3 | Tags API | Tag | deletion of an orphan tag | scrive | src/Controller/Api/TagRestController.php:193 | remove($tag) |

### Search results tagging

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Entries, Tags, Entry, Tag |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Entries | button that tags the results |

**Effects**

| node | what |
| --- | --- |
| Entry | the results carry the tag |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Entries | search term | usa | templates/Entry/entries.html.twig:80 | tag_this_search |
| 2 | Entries | Tags | search term | chiama | templates/Entry/entries.html.twig:80 | tag_this_search |
| 3 | Entry | Tags | matching entries | legge | src/Controller/TagController.php:246 | getBuilderForSearchByUser |
| 4 | Tags | Tag | tag named as the term | scrive | src/Controller/TagController.php:251 | assignTagsToEntry |

### Annotation writing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Entry view, Annotation endpoints, Annotation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Entry view | save of the annotator |

**Effects**

| node | what |
| --- | --- |
| Annotation | the note is kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Entry view | passage and note | usa | assets/controllers/annotations_controller.js:16 | annotator.ui.main |
| 2 | Entry view | Annotation endpoints | new annotation | chiama | assets/controllers/annotations_controller.js:28 | createUrlValue |
| 3 | Annotation endpoints | Annotation | annotation | scrive | src/Controller/AnnotationController.php:74 | persist($annotation) |

### Annotations display

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Entry view, Annotation endpoints, Annotation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Entry view | opening of an entry |

**Effects**

| node | what |
| --- | --- |
| Entry view | the notes are highlighted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Entry view | Annotation endpoints | entry id | chiama | assets/controllers/annotations_controller.js:50 | annotations.load |
| 2 | Annotation | Annotation endpoints | notes of the user on the entry | legge | src/Controller/AnnotationController.php:41 | findByEntryIdAndUserId |

### Annotation deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Entry view, Annotation endpoints, Annotation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Entry view | delete of the annotator |

**Effects**

| node | what |
| --- | --- |
| Annotation | the note is gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Entry view | Annotation endpoints | annotation id | chiama | assets/controllers/annotations_controller.js:30 | destroyUrlValue |
| 2 | Annotation endpoints | Annotation | deletion | scrive | src/Controller/AnnotationController.php:132 | remove($annotation) |

### Annotation writing by the API

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API client app, Annotations API, Annotation endpoints, Annotation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Annotations API | POST /api/annotations/{entry} |

**Effects**

| node | what |
| --- | --- |
| Annotation | the note is kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client app | Annotations API | new annotation | chiama | src/Controller/Api/AnnotationRestController.php:104 | api_post_annotation |
| 2 | Annotations API | Annotation endpoints | request and entry | chiama | src/Controller/Api/AnnotationRestController.php:108 | postAnnotationAction |
| 3 | Annotation endpoints | Annotation | annotation | scrive | src/Controller/AnnotationController.php:74 | persist($annotation) |

### Public link of an entry

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Entry view, Entry, Public entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Entry view | public link button |

**Effects**

| node | what |
| --- | --- |
| Public entry | the entry has a public address |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Entry view | entry to share | usa | templates/Entry/entry.html.twig:176 | path('share' |
| 2 | Entry view | Entry | public identifier | scrive | src/Controller/EntryController.php:564 | persist($entry) |
| 3 | Entry view | Public entry | redirect to the public page | attiva | src/Controller/EntryController.php:568 | share_entry |

### Public link withdrawal

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Entry view, Entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Entry view | button that deletes the public link |

**Effects**

| node | what |
| --- | --- |
| Entry | the entry has no public address |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Entry view | entry to hide | usa | templates/Entry/entry.html.twig:187 | delete_share |
| 2 | Entry view | Entry | no public identifier | scrive | src/Controller/EntryController.php:588 | persist($entry) |

### Public entry reading

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Public entry, Entry, Internal setting |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Public entry | GET /share/{uid} |

**Effects**

| node | what |
| --- | --- |
| Public entry | the article is shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Public entry | public address | usa | src/Controller/EntryController.php:601 | /share/{uid} |
| 2 | Internal setting | Public entry | share_public | legge | src/Controller/EntryController.php:606 | share_public |
| 3 | Entry | Public entry | content of the entry | legge | src/Controller/EntryController.php:612 | 'entry' => $entry |

### Sharing to another service

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Entry view, X, Shaarli, Diaspora, Unmark, linkding |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Entry view | a sharing link |

**Effects**

| node | what |
| --- | --- |
| X | the service opens with the entry |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Entry view | X | title and URL | trasferisce | templates/Entry/entry.html.twig:199 | twitter.com/share |
| 2 | Entry view | Shaarli | URL, title and tags | trasferisce | templates/Entry/entry.html.twig:206 | shaarli_url |
| 3 | Entry view | Diaspora | title and URL | trasferisce | templates/Entry/entry.html.twig:213 | diaspora_url |
| 4 | Entry view | Unmark | title and URL | trasferisce | templates/Entry/entry.html.twig:220 | unmark_url |
| 5 | Entry view | linkding | URL | trasferisce | templates/Entry/entry.html.twig:227 | linkding_url |

### Entries export

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Entries, Export, Entry, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Entries | an export link of a list |

**Effects**

| node | what |
| --- | --- |
| Browser | the file is downloaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Entries | Export | list and format | chiama | templates/Entry/entries.html.twig:145 | export_entries |
| 2 | Entry | Export | entries of the list | legge | src/Controller/ExportController.php:91 | entryRepository |
| 3 | Export | Browser | file | trasferisce | src/Controller/ExportController.php:102 | exportAs |

### Entry export

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Entry view, Export, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Entry view | an export link of an entry |

**Effects**

| node | what |
| --- | --- |
| Browser | the file is downloaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Entry view | Export | entry and format | chiama | templates/Entry/entry.html.twig:272 | export_entry |
| 2 | Export | Browser | file | trasferisce | src/Controller/ExportController.php:35 | exportAs |

### Entry export by the API

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API client app, Entries API, Export |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Entries API | GET /api/entries/{entry}/export |

**Effects**

| node | what |
| --- | --- |
| API client app | the file |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client app | Entries API | entry and format | chiama | src/Controller/Api/EntryRestController.php:468 | api_get_entry_export |
| 2 | Entries API | Export | entry | chiama | src/Controller/Api/EntryRestController.php:472 | entriesExport |

### Entries export from the console

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Administrator, Entry maintenance commands, Export, Export file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Entry maintenance commands | wallabag:export |

**Effects**

| node | what |
| --- | --- |
| Export file | the entries are in a file |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Entry maintenance commands | user and file path | usa | src/Command/ExportCommand.php:17 | wallabag:export |
| 2 | Entry maintenance commands | Export | entries of the user | chiama | src/Command/ExportCommand.php:76 | exportJsonData |
| 3 | Entry maintenance commands | Export file | JSON of the entries | scrive | src/Command/ExportCommand.php:77 | file_put_contents |

### Feed token creation

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Reader, Config, User configuration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Config | create token button |

**Effects**

| node | what |
| --- | --- |
| User configuration | the feeds and the catalog have an address |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Config | request of a token | usa | templates/Config/index.html.twig:216 | generate_token |
| 2 | Config | User configuration | new feed token | scrive | src/Controller/ConfigController.php:440 | setFeedToken |

### Feed reading

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo, funzionale |
| nodes | Feed reader, Feeds, User, Entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Feeds | GET /feed/{username}/{token}/unread |

**Effects**

| node | what |
| --- | --- |
| Feed reader | an Atom feed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Feed reader | Feeds | user name and feed token | chiama | src/Controller/FeedController.php:35 | /feed/{username} |
| 2 | User | Feeds | user of the token | legge | src/ParamConverter/UsernameFeedTokenConverter.php:86 | findOneByUsernameAndFeedtoken |
| 3 | Entry | Feeds | entries of the list | legge | src/Controller/FeedController.php:188 | getQuery |

### OPDS catalog browsing

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | OPDS reader, OPDS catalog, User, Entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | OPDS catalog | GET /opds/{username}/{token}/{type} |

**Effects**

| node | what |
| --- | --- |
| OPDS reader | a shelf of books |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | OPDS reader | OPDS catalog | shelf, user name and feed token | chiama | src/Controller/OpdsController.php:83 | opds_shelf |
| 2 | User | OPDS catalog | user of the token | legge | src/ParamConverter/UsernameFeedTokenConverter.php:86 | findOneByUsernameAndFeedtoken |
| 3 | Entry | OPDS catalog | entries of the shelf | legge | src/Controller/OpdsController.php:97 | getQuery |

### OPDS book download

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | OPDS reader, OPDS catalog, Entry, Export |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | OPDS catalog | GET /opds/{username}/{token}/entries/{id}.epub |

**Effects**

| node | what |
| --- | --- |
| OPDS reader | an EPUB of the entry |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | OPDS reader | OPDS catalog | entry id | chiama | src/Controller/OpdsController.php:159 | opds_entry_export |
| 2 | Entry | OPDS catalog | entry | legge | src/Controller/OpdsController.php:164 | entryRepository->find |
| 3 | OPDS catalog | Export | entry | chiama | src/Controller/OpdsController.php:170 | entriesExport |

### OPDS digest download

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | OPDS reader, OPDS catalog, Entry, Export |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | OPDS catalog | GET /opds/{username}/{token}/digest.epub |

**Effects**

| node | what |
| --- | --- |
| OPDS reader | one EPUB with several entries |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | OPDS reader | OPDS catalog | number of entries | chiama | src/Controller/OpdsController.php:127 | digest.epub |
| 2 | Entry | OPDS catalog | newest unread entries | legge | src/Controller/OpdsController.php:136 | getBuilderForUnreadByUser |
| 3 | OPDS catalog | Export | entries | chiama | src/Controller/OpdsController.php:145 | entriesExport |

### Import of an exported file

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Reader, Import, Import upload folder, Importers, Pocket, Instapaper, Pinboard, Readability, Delicious, Omnivore, elCurator, Shaarli, Firefox, Chrome, wallabag v1 instance, wallabag v2 instance, Content fetching, Entry, Image downloading |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Import | submit of an upload form |

**Effects**

| node | what |
| --- | --- |
| Entry | the bookmarks are entries |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Import | exported file | usa | templates/Import/PocketCsv/index.html.twig:16 | form_start |
| 2 | Import | Import upload folder | uploaded file | scrive | src/Controller/Import/PocketCsvController.php:48 | file->move |
| 3 | Import | Importers | path of the file | chiama | src/Controller/Import/PocketCsvController.php:53 | ->import() |
| 4 | Import upload folder | Importers | bookmarks | legge | src/Import/PocketCsvImport.php:57 | fopen |
| 5 | Pocket | Importers | CSV or HTML export | trasferisce | src/Import/PocketHtmlImport.php:13 | Pocket HTML |
| 6 | Instapaper | Importers | CSV export | trasferisce | src/Import/InstapaperImport.php:13 | Instapaper |
| 7 | Pinboard | Importers | JSON export | trasferisce | src/Import/PinboardImport.php:13 | Pinboard |
| 8 | Readability | Importers | JSON export | trasferisce | src/Import/ReadabilityImport.php:13 | Readability |
| 9 | Delicious | Importers | JSON export | trasferisce | src/Import/DeliciousImport.php:13 | Delicious |
| 10 | Omnivore | Importers | JSON export | trasferisce | src/Import/OmnivoreImport.php:13 | Omnivore |
| 11 | elCurator | Importers | JSON export | trasferisce | src/Import/ElcuratorImport.php:9 | elcurator |
| 12 | Shaarli | Importers | HTML export | trasferisce | src/Import/ShaarliImport.php:11 | Shaarli |
| 13 | Firefox | Importers | JSON bookmark backup | trasferisce | src/Import/FirefoxImport.php:11 | Firefox |
| 14 | Chrome | Importers | JSON bookmarks file | trasferisce | src/Import/ChromeImport.php:11 | Chrome |
| 15 | wallabag v1 instance | Importers | JSON export | trasferisce | src/Import/WallabagV1Import.php:27 | wallabag v1 |
| 16 | wallabag v2 instance | Importers | JSON export | trasferisce | src/Import/WallabagV2Import.php:9 | wallabag v2 |
| 17 | Importers | Content fetching | entry and imported content | chiama | src/Import/AbstractImport.php:128 | contentProxy->updateEntry |
| 18 | Importers | Entry | entries | scrive | src/Import/PocketCsvImport.php:121 | persist($entry) |
| 19 | Importers | Image downloading | saved entry events | attiva | src/Import/AbstractImport.php:190 | EntrySavedEvent |

### Queued import with Redis

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Importers, Redis, Redis worker, User, Entry, Image downloading |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Importers | an upload with import_with_redis on |
| messaggio | Redis worker | a message of the queue |

**Effects**

| node | what |
| --- | --- |
| Entry | the queued bookmarks are entries |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Importers | Redis | one message per entry | scrive | src/Redis/Producer.php:32 | sendJob |
| 2 | Redis | Redis worker | next message | legge | src/Command/Import/RedisWorkerCommand.php:45 | wallabag.queue.redis. |
| 3 | User | Redis worker | user of the message | legge | src/Consumer/AbstractConsumer.php:44 | userRepository->find |
| 4 | Redis worker | Importers | entry to import | chiama | src/Consumer/AbstractConsumer.php:73 | parseEntry |
| 5 | Redis worker | Entry | entry | scrive | src/Consumer/AbstractConsumer.php:83 | em->flush |
| 6 | Redis worker | Image downloading | saved entry event | attiva | src/Consumer/AbstractConsumer.php:86 | EntrySavedEvent |

### Queued import with RabbitMQ

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Importers, RabbitMQ, RabbitMQ consumer, User, Entry, Image downloading |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Importers | an upload with import_with_rabbitmq on |
| messaggio | RabbitMQ consumer | a message of the queue |

**Effects**

| node | what |
| --- | --- |
| Entry | the queued bookmarks are entries |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Importers | RabbitMQ | one message per entry | scrive | src/Import/AbstractImport.php:215 | producer->publish |
| 2 | RabbitMQ | RabbitMQ consumer | message | trasferisce | src/Consumer/AMQPEntryConsumer.php:12 | getBody |
| 3 | User | RabbitMQ consumer | user of the message | legge | src/Consumer/AbstractConsumer.php:44 | userRepository->find |
| 4 | RabbitMQ consumer | Importers | entry to import | chiama | src/Consumer/AbstractConsumer.php:73 | parseEntry |
| 5 | RabbitMQ consumer | Entry | entry | scrive | src/Consumer/AbstractConsumer.php:83 | em->flush |
| 6 | RabbitMQ consumer | Image downloading | saved entry event | attiva | src/Consumer/AbstractConsumer.php:86 | EntrySavedEvent |

### Queue size display

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Import, Redis, RabbitMQ |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Import | GET /import/ |

**Effects**

| node | what |
| --- | --- |
| Import | the number of queued messages is shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Import | opening of the page | usa | templates/Import/index.html.twig:6 | checkQueueAction |
| 2 | Redis | Import | length of each queue | legge | src/Controller/Import/ImportController.php:68 | llen |
| 3 | RabbitMQ | Import | messages of each queue | legge | src/Controller/Import/ImportController.php:49 | getTotalMessage |

### Import from the console

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Administrator, Import commands, Importers, Entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Import commands | wallabag:import |

**Effects**

| node | what |
| --- | --- |
| Entry | the bookmarks are entries |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Import commands | user, file and importer | usa | src/Command/Import/ImportCommand.php:34 | wallabag:import |
| 2 | Import commands | Importers | path of the file | chiama | src/Command/Import/ImportCommand.php:125 | ->import() |
| 3 | Importers | Entry | entries | scrive | src/Import/AbstractImport.php:186 | em->flush |

### Site credential storage

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Reader, Site credentials management, Site credentials key, Site credential |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Site credentials management | submit of the new credential form |

**Effects**

| node | what |
| --- | --- |
| Site credential | the account is stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Site credentials management | host, name and password | usa | templates/SiteCredential/new.html.twig:15 | form_start |
| 2 | Site credentials key | Site credentials management | encryption key | legge | src/Helper/CryptoProxy.php:29 | file_get_contents |
| 3 | Site credentials management | Site credential | encrypted account | scrive | src/Controller/SiteCredentialController.php:70 | persist($credential) |

### Paywall sign-in

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | Save new entry, Content fetching, Site credential, Site credentials key, Article web site |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Save new entry | POST /new-entry with restricted access on |

**Effects**

| node | what |
| --- | --- |
| Content fetching | the full article |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Save new entry | Content fetching | entry and URL | chiama | src/Controller/EntryController.php:725 | contentProxy->updateEntry |
| 2 | Site credential | Content fetching | account of the user on the host | legge | src/SiteConfig/GrabySiteConfigBuilder.php:49 | findOneByHostsAndUser |
| 3 | Site credentials key | Content fetching | decryption key | legge | src/Helper/CryptoProxy.php:29 | file_get_contents |
| 4 | Content fetching | Article web site | login form | chiama | src/SiteConfig/LoginFormAuthenticator.php:34 | browser->request |
| 5 | Content fetching | Article web site | page request with the session cookie | chiama | src/HttpClient/WallabagClient.php:46 | httpClient->request |

### Ignore origin evaluation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | Save new entry, Content fetching, Ignore origin instance rule, Ignore origin user rule, Entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Save new entry | POST /new-entry of a redirected address |

**Effects**

| node | what |
| --- | --- |
| Entry | the first address is dropped |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Save new entry | Content fetching | entry and URL | chiama | src/Controller/EntryController.php:725 | contentProxy->updateEntry |
| 2 | Ignore origin user rule | Content fetching | rules of the user | legge | src/Helper/RuleBasedIgnoreOriginProcessor.php:27 | getIgnoreOriginRules |
| 3 | Ignore origin instance rule | Content fetching | rules of the instance | legge | src/Helper/RuleBasedIgnoreOriginProcessor.php:28 | ignoreOriginInstanceRuleRepository |
| 4 | Content fetching | Entry | address after the redirect | scrive | src/Helper/ContentProxy.php:369 | setUrl |

### Preferences change

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Reader, Config, Custom CSS generator, User configuration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Config | submit of the settings form |

**Effects**

| node | what |
| --- | --- |
| User configuration | the preferences are kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Config | preferences | usa | templates/Config/index.html.twig:25 | form.config |
| 2 | Config | Custom CSS generator | updated configuration event | attiva | src/Controller/ConfigController.php:72 | ConfigUpdatedEvent |
| 3 | Custom CSS generator | User configuration | compiled CSS | scrive | src/Event/Subscriber/GenerateCustomCSSSubscriber.php:47 | persist($config) |
| 4 | Config | User configuration | preferences | scrive | src/Controller/ConfigController.php:73 | persist($config) |

### Personal data change

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Reader, Config, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Config | submit of the user information form |

**Effects**

| node | what |
| --- | --- |
| User | the data are kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Config | name and e-mail | usa | templates/Config/index.html.twig:257 | form.user |
| 2 | Config | User | name and e-mail | scrive | src/Controller/ConfigController.php:110 | updateUser |

### List layout switch

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Reader, Entries, User configuration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Entries | layout button |

**Effects**

| node | what |
| --- | --- |
| User configuration | the layout is kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Entries | list or grid | usa | templates/Entry/entries.html.twig:64 | switch_view_mode |
| 2 | Entries | User configuration | layout | scrive | src/Controller/ConfigController.php:650 | setListMode |

### Tagging rule definition

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Reader, Config, Tagging rule |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Config | submit of the rule form |

**Effects**

| node | what |
| --- | --- |
| Tagging rule | the rule is kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Config | condition and tags | usa | templates/Config/index.html.twig:423 | new_tagging_rule |
| 2 | Config | Tagging rule | rule | scrive | src/Controller/ConfigController.php:156 | persist($taggingRule) |

### Tagging rules import

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Reader, Config, Tagging rule |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Config | submit of the rules file |

**Effects**

| node | what |
| --- | --- |
| Tagging rule | the rules are kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Config | JSON file of rules | usa | templates/Config/index.html.twig:453 | import_tagging_rule |
| 2 | Config | Tagging rule | rules | scrive | src/Controller/ConfigController.php:184 | persist($taggingRule) |

### Tagging rules export

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Reader, Config, Tagging rule, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Config | export link |

**Effects**

| node | what |
| --- | --- |
| Browser | the file is downloaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Config | export request | usa | templates/Config/index.html.twig:482 | export_tagging_rule |
| 2 | Tagging rule | Config | rules of the user | legge | src/Controller/ConfigController.php:694 | getTaggingRules |
| 3 | Config | Browser | JSON file of rules | trasferisce | src/Controller/ConfigController.php:704 | Content-Disposition |

### Tagging of all entries

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | Administrator, Entry maintenance commands, Rule-based tagging, Tagging rule, Entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Entry maintenance commands | wallabag:tag:all |

**Effects**

| node | what |
| --- | --- |
| Entry | every entry follows the rules |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Entry maintenance commands | user | usa | src/Command/TagAllCommand.php:18 | wallabag:tag:all |
| 2 | Entry maintenance commands | Rule-based tagging | user | chiama | src/Command/TagAllCommand.php:54 | tagAllForUser |
| 3 | Tagging rule | Rule-based tagging | rules of the user | legge | src/Helper/RuleBasedTagger.php:123 | getTaggingRules |
| 4 | Entry maintenance commands | Entry | tagged entries | scrive | src/Command/TagAllCommand.php:59 | persist($entry) |

### Ignore origin rule definition

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Reader, Config, Ignore origin user rule |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Config | submit of the rule form |

**Effects**

| node | what |
| --- | --- |
| Ignore origin user rule | the rule is kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Config | condition | usa | templates/Config/index.html.twig:601 | new_ignore_origin_user_rule |
| 2 | Config | Ignore origin user rule | rule | scrive | src/Controller/ConfigController.php:220 | persist($ignoreOriginUserRule) |

### User data reset

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Reader, Config, Annotation, Tagging rule, Tag, Entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Config | a reset button |

**Effects**

| node | what |
| --- | --- |
| Entry | the chosen data are gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Config | kind of data to remove | usa | templates/Config/index.html.twig:697 | config_reset |
| 2 | Config | Annotation | deletion | scrive | src/Controller/ConfigController.php:565 | removeAllByUserId |
| 3 | Config | Tagging rule | deletion | scrive | src/Controller/ConfigController.php:568 | removeAllByConfigId |
| 4 | Config | Tag | deletion of the orphan tags | scrive | src/Controller/ConfigController.php:727 | remove($tag) |
| 5 | Config | Entry | deletion | scrive | src/Controller/ConfigController.php:583 | removeAllByUserId |

### Account deletion

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Reader, Config, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Config | delete my account button |

**Effects**

| node | what |
| --- | --- |
| User | the account is gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Config | deletion request | usa | templates/Config/index.html.twig:711 | delete_account |
| 2 | Config | User | deletion | scrive | src/Controller/ConfigController.php:631 | deleteUser |

### User creation by the administrator

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Users management, User, Authentication, User configuration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Users management | submit of the new user form |

**Effects**

| node | what |
| --- | --- |
| User | a new account |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Users management | name, e-mail and password | usa | templates/User/new.html.twig:15 | form_start |
| 2 | Users management | User | new account | scrive | src/Controller/UserController.php:57 | updateUser |
| 3 | Users management | Authentication | created user event | attiva | src/Controller/UserController.php:61 | USER_CREATED |
| 4 | Authentication | User configuration | default preferences | scrive | src/Event/Listener/CreateConfigListener.php:64 | persist($config) |

### User change by the administrator

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Users management, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Users management | submit of the edit form |

**Effects**

| node | what |
| --- | --- |
| User | the account is changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Users management | account data | usa | templates/User/edit.html.twig:15 | edit_form |
| 2 | Users management | User | changed account | scrive | src/Controller/UserController.php:102 | updateUser |

### User deletion by the administrator

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Users management, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Users management | delete button |

**Effects**

| node | what |
| --- | --- |
| User | the account is gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Users management | account to delete | usa | templates/User/edit.html.twig:73 | delete_form |
| 2 | Users management | User | deletion | scrive | src/Controller/UserController.php:135 | remove($user) |

### Users listing from the console

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, User commands, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | User commands | wallabag:user:list |

**Effects**

| node | what |
| --- | --- |
| User commands | the accounts are listed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | User commands | search term | usa | src/Command/ListUserCommand.php:15 | wallabag:user:list |
| 2 | User | User commands | matching accounts | legge | src/Command/ListUserCommand.php:38 | getQueryBuilderForSearch |

### User registration by the API

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | API client app, Account API, User, API client, Authentication, User configuration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Account API | PUT /api/user |

**Effects**

| node | what |
| --- | --- |
| User | an account to enable |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client app | Account API | name, e-mail and password | chiama | src/Controller/Api/UserRestController.php:101 | api_put_user |
| 2 | Account API | API client | first client of the user | scrive | src/Controller/Api/UserRestController.php:165 | persist($client) |
| 3 | Account API | User | disabled account | scrive | src/Controller/Api/UserRestController.php:169 | updateUser |
| 4 | Account API | Authentication | created user event | attiva | src/Controller/Api/UserRestController.php:172 | USER_CREATED |
| 5 | Authentication | User configuration | default preferences | scrive | src/Event/Listener/CreateConfigListener.php:64 | persist($config) |

### Instance settings change

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Internal Settings, Internal setting |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Internal Settings | submit of the settings form |

**Effects**

| node | what |
| --- | --- |
| Internal setting | the settings are kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Internal Settings | values of the settings | usa | templates/bundles/CraueConfigBundle/Settings/modify.html.twig:9 | form_start |
| 2 | Internal Settings | Internal setting | values of the settings | scrive | app/config/config.yml:465 | InternalSetting |

### Global ignore origin rule definition

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Global ignore origin rules, Ignore origin instance rule |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Global ignore origin rules | submit of the new rule form |

**Effects**

| node | what |
| --- | --- |
| Ignore origin instance rule | the rule is kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Global ignore origin rules | condition | usa | templates/IgnoreOriginInstanceRule/new.html.twig:15 | form_start |
| 2 | Global ignore origin rules | Ignore origin instance rule | rule | scrive | src/Controller/IgnoreOriginInstanceRuleController.php:58 | persist($ignoreOriginInstanceRule) |

### API client creation

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Reader, API clients management, API client |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | API clients management | submit of the new client form |

**Effects**

| node | what |
| --- | --- |
| API client | a client with its credentials |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | API clients management | name of the client | usa | templates/Developer/client.html.twig:12 | form_start |
| 2 | API clients management | API client | new client | scrive | src/Controller/Api/DeveloperController.php:48 | persist($client) |

### API client deletion

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Reader, API clients management, API client |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | API clients management | delete button of a client |

**Effects**

| node | what |
| --- | --- |
| API client | the client is gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | API clients management | client to delete | usa | templates/Developer/index.html.twig:60 | developer_delete_client |
| 2 | API clients management | API client | deletion | scrive | src/Controller/Api/DeveloperController.php:84 | remove($client) |

### API client creation from the console

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, User commands, API client |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | User commands | wallabag:api-client:create |

**Effects**

| node | what |
| --- | --- |
| API client | a client with its credentials |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | User commands | user and name of the client | usa | src/Command/CreateApiClientCommand.php:19 | wallabag:api-client:create |
| 2 | User commands | API client | new client | scrive | src/Command/CreateApiClientCommand.php:98 | persist($client) |

### Installation

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale, devops |
| nodes | Administrator, Install command, Database, User, Authentication, User configuration, Internal setting, Ignore origin instance rule, Sample data, Cache folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Install command | wallabag:install |

**Effects**

| node | what |
| --- | --- |
| Database | a working instance |
| User | the first administrator |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Install command | answers of the installer | usa | src/Command/InstallCommand.php:30 | wallabag:install |
| 2 | Install command | Database | schema | scrive | src/Command/InstallCommand.php:262 | doctrine:migrations:migrate |
| 3 | Install command | User | first administrator | scrive | src/Command/InstallCommand.php:332 | persist($user) |
| 4 | Install command | Authentication | created user event | attiva | src/Command/InstallCommand.php:335 | USER_CREATED |
| 5 | Authentication | User configuration | default preferences | scrive | src/Event/Listener/CreateConfigListener.php:64 | persist($config) |
| 6 | Install command | Internal setting | default settings | scrive | src/Command/InstallCommand.php:358 | persist($newSetting) |
| 7 | Install command | Ignore origin instance rule | default rules | scrive | src/Command/InstallCommand.php:365 | persist($newIgnoreOriginInstanceRule) |
| 8 | Install command | Sample data | loading of the sample data in dev and test | chiama | src/Command/InstallCommand.php:107 | doctrine:fixtures:load |
| 9 | Install command | Cache folder | clearing | scrive | src/Command/InstallCommand.php:115 | cache:clear |

### Installation of the latest release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Administrator, Install and update scripts, Install command |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Install and update scripts | make install |

**Effects**

| node | what |
| --- | --- |
| Install command | the installer runs on the newest tag |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Install and update scripts | environment | usa | Makefile:41 | scripts/install.sh |
| 2 | Install and update scripts | Install command | environment | chiama | scripts/install.sh:41 | wallabag:install |

### Update of an instance

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Administrator, Install and update scripts, GitHub, Database, Cache folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Install and update scripts | make update |

**Effects**

| node | what |
| --- | --- |
| Database | the schema of the newest release |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Install and update scripts | environment | usa | Makefile:44 | scripts/update.sh |
| 2 | GitHub | Install and update scripts | newest tags | legge | scripts/update.sh:47 | git fetch origin |
| 3 | Install and update scripts | Database | new migrations | scrive | scripts/update.sh:57 | doctrine:migrations:migrate |
| 4 | Install and update scripts | Cache folder | clearing | scrive | scripts/update.sh:58 | cache:clear |

### Duplicates cleanup

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | Administrator, Entry maintenance commands, Image downloading, Entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Entry maintenance commands | wallabag:clean-duplicates |

**Effects**

| node | what |
| --- | --- |
| Entry | one entry per address |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Entry maintenance commands | user | usa | src/Command/CleanDuplicatesCommand.php:20 | wallabag:clean-duplicates |
| 2 | Entry maintenance commands | Image downloading | deleted entry event | attiva | src/Command/CleanDuplicatesCommand.php:94 | EntryDeletedEvent |
| 3 | Entry maintenance commands | Entry | deletion of the duplicates | scrive | src/Command/CleanDuplicatesCommand.php:96 | remove($entryToDelete) |

### Downloaded images cleanup

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | Administrator, Entry maintenance commands, Downloaded images folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Entry maintenance commands | wallabag:clean-downloaded-images |

**Effects**

| node | what |
| --- | --- |
| Downloaded images folder | only the images of existing entries |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Entry maintenance commands | cleanup request | usa | src/Command/CleanDownloadedImagesCommand.php:16 | wallabag:clean-downloaded-images |
| 2 | Entry maintenance commands | Downloaded images folder | removal of the unused images | scrive | src/Command/CleanDownloadedImagesCommand.php:96 | unlink |

### URL hashes generation

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | Administrator, Entry maintenance commands, Entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Entry maintenance commands | wallabag:generate-hashed-urls |

**Effects**

| node | what |
| --- | --- |
| Entry | every entry has its hash |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Entry maintenance commands | user | usa | src/Command/GenerateUrlHashesCommand.php:18 | wallabag:generate-hashed-urls |
| 2 | Entry maintenance commands | Entry | hash of the address | scrive | src/Command/GenerateUrlHashesCommand.php:75 | persist($entry) |

### Pictures address rewrite

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | Administrator, Entry maintenance commands, Entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Entry maintenance commands | wallabag:update-pictures-path |

**Effects**

| node | what |
| --- | --- |
| Entry | the pictures point at the new address |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Entry maintenance commands | old address of the instance | usa | src/Command/UpdatePicturesPathCommand.php:15 | wallabag:update-pictures-path |
| 2 | Entry maintenance commands | Entry | new address of the pictures | scrive | src/Command/UpdatePicturesPathCommand.php:53 | setPreviewPicture |

### Error report

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Web application, Sentry, Log files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Web application | a request that fails in production |

**Effects**

| node | what |
| --- | --- |
| Sentry | the error is recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Web application | Log files | error and its context | scrive | app/config/config_prod.yml:18 | kernel.logs_dir |
| 2 | Web application | Sentry | error | trasferisce | app/config/config_prod.yml:24 | SENTRY_DSN |

### Audience measurement

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Web application, Internal setting, Browser, Matomo |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Web application | any page with the setting on |

**Effects**

| node | what |
| --- | --- |
| Matomo | the visit is counted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Internal setting | Web application | matomo_enabled, host and site | legge | templates/base.html.twig:70 | matomo_enabled |
| 2 | Web application | Browser | tracking script | trasferisce | templates/base.html.twig:71 | matomo( |
| 3 | Browser | Matomo | page view | trasferisce | templates/base.html.twig:71 | matomo_host |

### Custom style loading

| field | value |
| --- | --- |
| area | amministrazione |
| types | tecnico |
| nodes | Web application, Custom stylesheet |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Web application | any page |

**Effects**

| node | what |
| --- | --- |
| Web application | the style of the administrator applies |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Custom stylesheet | Web application | presence of the file | legge | templates/base.html.twig:39 | asset_file_exists |

### Front-end build of the pages

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Front-end build, Built assets, Web application |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Front-end build | make build |

**Effects**

| node | what |
| --- | --- |
| Built assets | the files the pages load |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Front-end build | build request | usa | Makefile:71 | build:$(ENV) |
| 2 | Front-end build | Built assets | scripts and styles | scrive | webpack.config.js:10 | web/build/ |
| 3 | Built assets | Web application | manifest of the files | legge | app/config/config.yml:40 | web/build/manifest.json |

### Development stack start

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Development stack, Web application, Redis |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Development stack | make dev-docker-up |

**Effects**

| node | what |
| --- | --- |
| Web application | the site answers on port 8000 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Development stack | start request | usa | Makefile:47 | docker compose up -d |
| 2 | Development stack | Redis | Redis container | attiva | compose.yaml:75 | redis:6-alpine |
| 3 | Development stack | Web application | built-in server | attiva | docker/php/Dockerfile:101 | server:run |

### Test run

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub, Continuous integration, Front-end build, Test suite, Database, Redis, RabbitMQ, Codecov |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Continuous integration | pull request, or push to master or 2.** |

**Effects**

| node | what |
| --- | --- |
| Codecov | the results are published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Continuous integration | push or pull request | attiva | .github/workflows/continuous-integration.yml:4 | pull_request |
| 2 | Continuous integration | Redis | service container | attiva | .github/workflows/continuous-integration.yml:36 | redis:6-alpine |
| 3 | Continuous integration | RabbitMQ | service container | attiva | .github/workflows/continuous-integration.yml:32 | rabbitmq:3-alpine |
| 4 | Continuous integration | Front-end build | build of the assets | chiama | .github/workflows/continuous-integration.yml:96 | yarn build:dev |
| 5 | Continuous integration | Test suite | suites | chiama | .github/workflows/continuous-integration.yml:104 | bin/phpunit --testsuite unit |
| 6 | Test suite | Database | test schema and fixtures | scrive | tests/bootstrap.php:39 | doctrine:migrations:migrate |
| 7 | Continuous integration | Codecov | coverage and test results | trasferisce | .github/workflows/continuous-integration.yml:126 | codecov/codecov-action |

### Bundle analysis

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub, Continuous integration, Front-end build, Codecov |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Continuous integration | a change of the front-end files |

**Effects**

| node | what |
| --- | --- |
| Codecov | the sizes are published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Continuous integration | push or pull request | attiva | .github/workflows/continuous-integration.yml:4 | pull_request |
| 2 | Continuous integration | Front-end build | production build | chiama | .github/workflows/continuous-integration.yml:722 | yarn build:prod |
| 3 | Front-end build | Codecov | size of the bundles | trasferisce | webpack.config.js:35 | codecovWebpackPlugin |

### Code style check

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub, Continuous integration, Web application, Front-end build |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Continuous integration | pull request, or push to master or 2.** |

**Effects**

| node | what |
| --- | --- |
| Continuous integration | the check passes or fails |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Continuous integration | push or pull request | attiva | .github/workflows/coding-standards.yml:4 | pull_request |
| 2 | Web application | Continuous integration | PHP and Twig sources | legge | .github/workflows/coding-standards.yml:75 | phpstan analyse |
| 3 | Continuous integration | Front-end build | lint scripts | chiama | .github/workflows/coding-standards.yml:87 | yarn lint:js |

### Translations check

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub, Continuous integration, Web application |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Continuous integration | pull request, or push to master or 2.** |

**Effects**

| node | what |
| --- | --- |
| Continuous integration | the check passes or fails |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Continuous integration | push or pull request | attiva | .github/workflows/translations.yml:4 | pull_request |
| 2 | Web application | Continuous integration | translation files | legge | .github/workflows/translations.yml:44 | lint:yaml translations |

### Release package

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, GitHub, Continuous integration, Release script, Front-end build, Install command, Release package |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Continuous integration | a release is created |

**Effects**

| node | what |
| --- | --- |
| GitHub | the archive is on the release |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | GitHub | new release | usa | .github/workflows/upload-release-package.yml:4 | release |
| 2 | GitHub | Continuous integration | created release | attiva | .github/workflows/upload-release-package.yml:6 | created |
| 3 | Continuous integration | Release script | tag of the release | chiama | .github/workflows/upload-release-package.yml:42 | make release |
| 4 | GitHub | Release script | source of the tag | legge | scripts/release.sh:12 | git clone |
| 5 | Release script | Front-end build | production build | chiama | scripts/release.sh:14 | build:prod |
| 6 | Release script | Install command | installation without questions | chiama | scripts/release.sh:16 | wallabag:install |
| 7 | Release script | Release package | archive | scrive | scripts/release.sh:18 | tar czf |
| 8 | Continuous integration | GitHub | archive | trasferisce | .github/workflows/upload-release-package.yml:45 | upload-release-asset |

### Documentation publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Netlify, Documentation site |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Netlify | a change of the doc folder |

**Effects**

| node | what |
| --- | --- |
| Documentation site | the site is published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Netlify | Documentation site | build of the site | attiva | doc/netlify.toml:10 | command = "hugo" |

### Dependency update

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Dependabot, GitHub, Continuous integration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Dependabot | weekly schedule |

**Effects**

| node | what |
| --- | --- |
| GitHub | minor JavaScript updates are merged |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Dependabot | GitHub | pull request | trasferisce | .github/dependabot.yml:3 | package-ecosystem |
| 2 | GitHub | Continuous integration | pull request of Dependabot | attiva | .github/workflows/dependabot-automerge-js.yml:2 | pull_request_target |
| 3 | Continuous integration | GitHub | approval and automatic merge | chiama | .github/workflows/dependabot-automerge-js.yml:22 | gh pr merge |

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
| go-module | doc | doc/go.mod |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | runnable | description | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| wallabag/wallabag | web | . | composer | composer.json | composer.lock | php, twig, yaml, shell, dockerfile | `[{"tool": "php", "version": ">=8.2", "declared_in": "composer.json"}, {"tool": "php", "version": "8.2", "declared_in": "docker/php/Dockerfile"}, {"tool": "php", "version": "8.2, 8.3, 8.4", "declared_in": ".github/workflows/continuous-integration.yml"}, {"tool": "composer", "version": "latest", "declared_in": "docker/php/Dockerfile"}]` | php, phpcomposer, symfony, doctrinephp, twigphp, jms-serializer, phpunit, phpstan, docker, docker-compose | `{"command": "php bin/console --env=dev server:run 0.0.0.0:8000", "declared_in": "docker/php/Dockerfile", "port": 8000}` | `{"command": "php bin/phpunit -v", "declared_in": "Makefile"}` | yes | Symfony web application and API of wallabag, a self-hostable read-it-later service. |  |
| wallabag | library | . | yarn | package.json | yarn.lock | javascript, scss | `[{"tool": "node", "version": ">=24", "declared_in": "package.json"}, {"tool": "node", "version": "24", "declared_in": ".nvmrc"}, {"tool": "node", "version": "24", "declared_in": "docker/php/Dockerfile"}]` | nodejs, yarn, webpack, webpack-encore, stimulus, materialize-css, babel, javascript, scss, eslint, stylelint |  |  | no | Scripts and styles of the web interface, built with webpack Encore into the files the PHP pages load. | built and watched, not served: the pages of wallabag/wallabag load its output |
| github.com/wallabag/wallabag/doc | docs | doc | hugo | doc/go.mod | doc/go.sum | markdown, yaml | `[{"tool": "go", "version": "1.22.5", "declared_in": "doc/go.mod"}, {"tool": "hugo", "version": "0.132.1", "declared_in": "doc/netlify.toml"}, {"tool": "go", "version": "1.22.5", "declared_in": "doc/netlify.toml"}]` | hugo, golang, netlify |  |  | no | Hugo documentation site of wallabag. |  |

## 7. Edges between modules

| kind | from | to | declared_in | at | via |
| --- | --- | --- | --- | --- | --- |
| built assets | wallabag/wallabag | wallabag | app/config/config.yml:40, webpack.config.js:10 | templates/layout.html.twig:30 | web/build/manifest.json |
| built assets | wallabag/wallabag | wallabag | webpack.config.js:13 | templates/Entry/share.html.twig:22 | the public entry of webpack |
| Stimulus controllers named in the pages | wallabag/wallabag | wallabag | assets/bootstrap.js | templates/base.html.twig:3 | data-controller attributes |
| http | wallabag | wallabag/wallabag | templates/Entry/entry.html.twig:365 | assets/controllers/annotations_controller.js:25 | addresses written in data attributes of the page |
| page navigation | wallabag | wallabag/wallabag | app/config/config.yml:437, templates/base.html.twig:44 | assets/controllers/shortcuts_controller.js:15 | Routing.generate of FOSJsRoutingBundle |

## 8. External services and projects

| name | type | declared_in | registry | used_by | note |
| --- | --- | --- | --- | --- | --- |
| SQLite | database | app/config/env_fallback.yml:21 | sqlite | app/config/config.yml:78, src/Event/Subscriber/SQLiteCascadeDeleteSubscriber.php::SQLiteCascadeDeleteSubscriber | the default store |
| Mysql | database | src/Command/InstallCommand.php:223, docker/php/Dockerfile:54 | mysql | app/config/config.yml:78, src/Event/Subscriber/SchemaAdapterSubscriber.php::SchemaAdapterSubscriber | documented alternative |
| MariaDB | database | compose.yaml:61 | mariadb |  | documented alternative, commented service |
| Postgres | database | compose.yaml:49, src/Command/InstallCommand.php:224 | postgresql | app/config/config.yml:78 | documented alternative, commented service |
| Redis | database | compose.yaml:75, app/config/services.yml:252 | redis | src/Redis/Producer.php::publish, src/Command/Import/RedisWorkerCommand.php::execute, src/Controller/Import/ImportController.php::checkQueueAction | import queues, when import_with_redis is on |
| RabbitMQ | coda | app/config/config.yml:250, compose.yaml:70 | rabbitmq | src/Import/AbstractImport.php::parseEntriesForProducer, src/Consumer/AMQPEntryConsumer.php::execute, src/Consumer/RabbitMQConsumerTotalProxy.php::getTotalMessage | import queues, when import_with_rabbitmq is on |
| SMTP server | servizio o API | app/config/config.yml:42, app/config/env_fallback.yml:5 |  | src/Mailer/AuthCodeMailer.php::sendAuthCode, app/config/config.yml:212 |  |
| Gmail | servizio o API | composer.json:139 | google.gmail |  | a transport of the mailer, chosen by MAILER_DSN |
| Sentry | servizio o API | app/config/config_prod.yml:24, composer.json | sentry | app/AppKernel.php:69 |  |
| Matomo | servizio o API | app/config/wallabag.yml:137 | matomo | templates/base.html.twig:71 |  |
| Have I Been Pwned | servizio o API | app/config/config.yml:24 |  | src/Form/Type/CompromisedPasswordExtension.php::buildForm | called by Symfony's NotCompromisedPassword constraint |
| Article web site | servizio o API | app/config/services.yml:206 |  | src/HttpClient/WallabagClient.php::request, src/Helper/DownloadImages.php::processSingleImage, src/SiteConfig/LoginFormAuthenticator.php::login | any site a user saves a page of |
| X | servizio o API | templates/Entry/entry.html.twig:199 | twitter | templates/Entry/entry.html.twig:199 |  |
| Shaarli | servizio o API | app/config/wallabag.yml:69 |  | templates/Entry/entry.html.twig:206, src/Import/ShaarliImport.php::ShaarliImport |  |
| Diaspora | servizio o API | app/config/wallabag.yml:53 |  | templates/Entry/entry.html.twig:213 |  |
| Unmark | servizio o API | app/config/wallabag.yml:61 |  | templates/Entry/entry.html.twig:220 |  |
| linkding | servizio o API | app/config/wallabag.yml:77 |  | templates/Entry/entry.html.twig:227 |  |
| Pocket | servizio o API | src/Import/PocketCsvImport.php:13 |  | src/Import/PocketCsvImport.php::import, src/Import/PocketHtmlImport.php::import | import of an exported file |
| Instapaper | servizio o API | src/Import/InstapaperImport.php:13 |  | src/Import/InstapaperImport.php::import | import of an exported file |
| Pinboard | servizio o API | src/Import/PinboardImport.php:13 |  | src/Import/PinboardImport.php::import | import of an exported file |
| Readability | servizio o API | src/Import/ReadabilityImport.php:13 |  | src/Import/ReadabilityImport.php::import | import of an exported file |
| Delicious | servizio o API | src/Import/DeliciousImport.php:13 |  | src/Import/DeliciousImport.php::import | import of an exported file |
| Omnivore | servizio o API | src/Import/OmnivoreImport.php:13 |  | src/Import/OmnivoreImport.php::import | import of an exported file |
| elCurator | servizio o API | src/Import/ElcuratorImport.php:9 |  | src/Import/WallabagImport.php::import | import of an exported file |
| Firefox | altro | src/Import/FirefoxImport.php:11 |  | src/Import/BrowserImport.php::import | import of a bookmark backup |
| Chrome | altro | src/Import/ChromeImport.php:11 |  | src/Import/BrowserImport.php::import | import of the bookmarks file |
| wallabag v1 instance | applicazione | src/Import/WallabagV1Import.php:27 |  | src/Import/WallabagImport.php::import | import of an exported file |
| wallabag v2 instance | applicazione | src/Import/WallabagV2Import.php:9 |  | src/Import/WallabagImport.php::import | import of an exported file |
| GitHub | servizio o API | scripts/release.sh:12 | github | scripts/release.sh:12, scripts/update.sh:47 | development |
| Github Actions | servizio o API | .github/workflows/continuous-integration.yml, .github/workflows/coding-standards.yml, .github/workflows/translations.yml, .github/workflows/upload-release-package.yml, .github/workflows/git.yml, .github/workflows/dependabot-automerge-js.yml | github.actions |  | development |
| Codecov | servizio o API | codecov.yml, .github/workflows/continuous-integration.yml:126 | codecov | webpack.config.js:35 | development |
| Dependabot | servizio o API | .github/dependabot.yml | dependabot |  | development |
| Netlify | servizio o API | doc/netlify.toml | netlify |  | documentation hosting |

## 9. Entry points

### route

| name | module | method | path | handler | at | bundle | note | redirects_to | literal | path_from |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| homepage | wallabag/wallabag | GET | / | src/Controller/EntryController.php::homepageAction | src/Controller/EntryController.php:52 |  |  |  |  |  |
| mass_action | wallabag/wallabag | POST | /mass | src/Controller/EntryController.php::massAction | src/Controller/EntryController.php:64 |  |  |  |  |  |
| search | wallabag/wallabag | GET | /search/{page} | src/Controller/EntryController.php::searchFormAction | src/Controller/EntryController.php:155 |  |  |  |  |  |
| search | wallabag/wallabag | POST | /search/{page} | src/Controller/EntryController.php::searchFormAction | src/Controller/EntryController.php:155 |  |  |  |  |  |
| new_entry | wallabag/wallabag | GET | /new-entry | src/Controller/EntryController.php::addEntryFormAction | src/Controller/EntryController.php:181 |  |  |  |  |  |
| new_entry | wallabag/wallabag | POST | /new-entry | src/Controller/EntryController.php::addEntryFormAction | src/Controller/EntryController.php:181 |  |  |  |  |  |
| bookmarklet | wallabag/wallabag | GET | /bookmarklet | src/Controller/EntryController.php::addEntryViaBookmarkletAction | src/Controller/EntryController.php:224 |  |  |  |  |  |
| new | wallabag/wallabag | GET | /new | src/Controller/EntryController.php::addEntryAction | src/Controller/EntryController.php:247 |  |  |  |  |  |
| edit | wallabag/wallabag | GET | /edit/{id} | src/Controller/EntryController.php::editEntryAction | src/Controller/EntryController.php:259 |  |  |  |  |  |
| edit | wallabag/wallabag | POST | /edit/{id} | src/Controller/EntryController.php::editEntryAction | src/Controller/EntryController.php:259 |  |  |  |  |  |
| all | wallabag/wallabag | GET | /all/list/{page} | src/Controller/EntryController.php::showAllAction | src/Controller/EntryController.php:291 |  |  |  |  |  |
| unread | wallabag/wallabag | GET | /unread/list/{page} | src/Controller/EntryController.php::showUnreadAction | src/Controller/EntryController.php:305 |  |  |  |  |  |
| archive | wallabag/wallabag | GET | /archive/list/{page} | src/Controller/EntryController.php::showArchiveAction | src/Controller/EntryController.php:324 |  |  |  |  |  |
| starred | wallabag/wallabag | GET | /starred/list/{page} | src/Controller/EntryController.php::showStarredAction | src/Controller/EntryController.php:338 |  |  |  |  |  |
| untagged | wallabag/wallabag | GET | /untagged/list/{page} | src/Controller/EntryController.php::showUntaggedEntriesAction | src/Controller/EntryController.php:352 |  |  |  |  |  |
| annotated | wallabag/wallabag | GET | /annotated/list/{page} | src/Controller/EntryController.php::showWithAnnotationsEntriesAction | src/Controller/EntryController.php:366 |  |  |  |  |  |
| random_entry | wallabag/wallabag | GET | /{type}/random | src/Controller/EntryController.php::redirectRandomEntryAction | src/Controller/EntryController.php:378 |  |  |  |  |  |
| view | wallabag/wallabag | GET | /view/{id} | src/Controller/EntryController.php::viewAction | src/Controller/EntryController.php:399 |  |  |  |  |  |
| reload_entry | wallabag/wallabag | POST | /reload/{id} | src/Controller/EntryController.php::reloadAction | src/Controller/EntryController.php:415 |  |  |  |  |  |
| archive_entry | wallabag/wallabag | POST | /archive/{id} | src/Controller/EntryController.php::toggleArchiveAction | src/Controller/EntryController.php:446 |  |  |  |  |  |
| star_entry | wallabag/wallabag | POST | /star/{id} | src/Controller/EntryController.php::toggleStarAction | src/Controller/EntryController.php:477 |  |  |  |  |  |
| delete_entry | wallabag/wallabag | POST | /delete/{id} | src/Controller/EntryController.php::deleteEntryAction | src/Controller/EntryController.php:509 |  |  |  |  |  |
| share | wallabag/wallabag | POST | /share/{id} | src/Controller/EntryController.php::shareAction | src/Controller/EntryController.php:553 |  |  |  |  |  |
| delete_share | wallabag/wallabag | POST | /share/delete/{id} | src/Controller/EntryController.php::deleteShareAction | src/Controller/EntryController.php:578 |  |  |  |  |  |
| share_entry | wallabag/wallabag | GET | /share/{uid} | src/Controller/EntryController.php::shareEntryAction | src/Controller/EntryController.php:601 |  |  |  |  |  |
| same_domain | wallabag/wallabag | GET | /domain/{id}/{page} | src/Controller/EntryController.php::getSameDomainEntries | src/Controller/EntryController.php:623 |  |  |  |  |  |
| export_entry | wallabag/wallabag | GET | /export/{entry}.{format} | src/Controller/ExportController.php::downloadEntryAction | src/Controller/ExportController.php:26 |  |  |  |  |  |
| export_entries | wallabag/wallabag | GET | /export/{category}.{format} | src/Controller/ExportController.php::downloadEntriesAction | src/Controller/ExportController.php:46 |  |  |  |  |  |
| new_tag | wallabag/wallabag | POST | /new-tag/{entry} | src/Controller/TagController.php::addTagFormAction | src/Controller/TagController.php:40 |  |  |  |  |  |
| remove_tag | wallabag/wallabag | POST | /remove-tag/{entry}/{tag} | src/Controller/TagController.php::removeTagFromEntry | src/Controller/TagController.php:89 |  |  |  |  |  |
| tag | wallabag/wallabag | GET | /tag/list | src/Controller/TagController.php::showTagAction | src/Controller/TagController.php:116 |  |  |  |  |  |
| tag_entries | wallabag/wallabag | GET | /tag/list/{slug}/{page} | src/Controller/TagController.php::showEntriesForTagAction | src/Controller/TagController.php:140 |  |  |  |  |  |
| tag_rename | wallabag/wallabag | POST | /tag/rename/{slug} | src/Controller/TagController.php::renameTagAction | src/Controller/TagController.php:182 |  |  |  |  |  |
| tag_this_search | wallabag/wallabag | POST | /tag/search/{filter} | src/Controller/TagController.php::tagThisSearchAction | src/Controller/TagController.php:235 |  |  |  |  |  |
| tag_delete | wallabag/wallabag | POST | /tag/delete/{slug} | src/Controller/TagController.php::removeTagAction | src/Controller/TagController.php:274 |  |  |  |  |  |
| annotations_get_annotations | wallabag/wallabag | GET | /annotations/{entry}.{_format} | src/Controller/AnnotationController.php::getAnnotationsAction | src/Controller/AnnotationController.php:37 |  |  |  |  |  |
| annotations_post_annotation | wallabag/wallabag | POST | /annotations/{entry}.{_format} | src/Controller/AnnotationController.php::postAnnotationAction | src/Controller/AnnotationController.php:58 |  |  |  |  |  |
| annotations_put_annotation | wallabag/wallabag | PUT | /annotations/{annotation}.{_format} | src/Controller/AnnotationController.php::putAnnotationAction | src/Controller/AnnotationController.php:92 |  |  |  |  |  |
| annotations_delete_annotation | wallabag/wallabag | DELETE | /annotations/{annotation}.{_format} | src/Controller/AnnotationController.php::deleteAnnotationAction | src/Controller/AnnotationController.php:127 |  |  |  |  |  |
| config | wallabag/wallabag | GET | /config | src/Controller/ConfigController.php::indexAction | src/Controller/ConfigController.php:60 |  |  |  |  |  |
| config | wallabag/wallabag | POST | /config | src/Controller/ConfigController.php::indexAction | src/Controller/ConfigController.php:60 |  |  |  |  |  |
| disable_otp_email | wallabag/wallabag | POST | /config/otp/email/disable | src/Controller/ConfigController.php::disableOtpEmailAction | src/Controller/ConfigController.php:252 |  |  |  |  |  |
| config_otp_email | wallabag/wallabag | POST | /config/otp/email | src/Controller/ConfigController.php::otpEmailAction | src/Controller/ConfigController.php:277 |  |  |  |  |  |
| disable_otp_app | wallabag/wallabag | POST | /config/otp/app/disable | src/Controller/ConfigController.php::disableOtpAppAction | src/Controller/ConfigController.php:305 |  |  |  |  |  |
| config_otp_app | wallabag/wallabag | POST | /config/otp/app | src/Controller/ConfigController.php::otpAppAction | src/Controller/ConfigController.php:333 |  |  |  |  |  |
| config_otp_app_check | wallabag/wallabag | POST | /config/otp/app/check | src/Controller/ConfigController.php::otpAppCheckAction | src/Controller/ConfigController.php:387 |  |  |  |  |  |
| generate_token | wallabag/wallabag | POST | /generate-token | src/Controller/ConfigController.php::generateTokenAction | src/Controller/ConfigController.php:431 |  |  |  |  |  |
| revoke_token | wallabag/wallabag | POST | /revoke-token | src/Controller/ConfigController.php::revokeTokenAction | src/Controller/ConfigController.php:456 |  |  |  |  |  |
| delete_tagging_rule | wallabag/wallabag | POST | /tagging-rule/delete/{taggingRule} | src/Controller/ConfigController.php::deleteTaggingRuleAction | src/Controller/ConfigController.php:483 |  |  |  |  |  |
| edit_tagging_rule | wallabag/wallabag | GET | /tagging-rule/edit/{taggingRule} | src/Controller/ConfigController.php::editTaggingRuleAction | src/Controller/ConfigController.php:507 |  |  |  |  |  |
| delete_ignore_origin_rule | wallabag/wallabag | POST | /ignore-origin-user-rule/delete/{ignoreOriginUserRule} | src/Controller/ConfigController.php::deleteIgnoreOriginRuleAction | src/Controller/ConfigController.php:519 |  |  |  |  |  |
| edit_ignore_origin_rule | wallabag/wallabag | GET | /ignore-origin-user-rule/edit/{ignoreOriginUserRule} | src/Controller/ConfigController.php::editIgnoreOriginRuleAction | src/Controller/ConfigController.php:543 |  |  |  |  |  |
| config_reset | wallabag/wallabag | POST | /reset/{type} | src/Controller/ConfigController.php::resetAction | src/Controller/ConfigController.php:555 |  |  |  |  |  |
| delete_account | wallabag/wallabag | POST | /account/delete | src/Controller/ConfigController.php::deleteAccountAction | src/Controller/ConfigController.php:611 |  |  |  |  |  |
| switch_view_mode | wallabag/wallabag | POST | /config/view-mode | src/Controller/ConfigController.php::changeViewModeAction | src/Controller/ConfigController.php:641 |  |  |  |  |  |
| changeLocale | wallabag/wallabag | POST | /locale/{language} | src/Controller/ConfigController.php::setLocaleAction | src/Controller/ConfigController.php:667 |  |  |  |  |  |
| export_tagging_rule | wallabag/wallabag | GET | /tagging-rule/export | src/Controller/ConfigController.php::exportTaggingRulesAction | src/Controller/ConfigController.php:689 |  |  |  |  |  |
| unread_feed | wallabag/wallabag | GET | /feed/{username}/{token}/unread/{page} | src/Controller/FeedController.php::showUnreadFeedAction | src/Controller/FeedController.php:35 |  |  |  |  |  |
| archive_feed | wallabag/wallabag | GET | /feed/{username}/{token}/archive/{page} | src/Controller/FeedController.php::showArchiveFeedAction | src/Controller/FeedController.php:48 |  |  |  |  |  |
| starred_feed | wallabag/wallabag | GET | /feed/{username}/{token}/starred/{page} | src/Controller/FeedController.php::showStarredFeedAction | src/Controller/FeedController.php:61 |  |  |  |  |  |
| all_feed | wallabag/wallabag | GET | /feed/{username}/{token}/all/{page} | src/Controller/FeedController.php::showAllFeedAction | src/Controller/FeedController.php:74 |  |  |  |  |  |
| tag_feed | wallabag/wallabag | GET | /feed/{username}/{token}/tags/{slug}/{page} | src/Controller/FeedController.php::showTagsFeedAction | src/Controller/FeedController.php:87 |  |  |  |  |  |
| opds_root | wallabag/wallabag | GET | /opds/{username}/{token} | src/Controller/OpdsController.php::rootAction | src/Controller/OpdsController.php:47 |  |  |  |  |  |
| opds_shelf | wallabag/wallabag | GET | /opds/{username}/{token}/{type}/{page} | src/Controller/OpdsController.php::shelfAction | src/Controller/OpdsController.php:83 |  |  |  |  |  |
| opds_digest | wallabag/wallabag | GET | /opds/{username}/{token}/digest.epub | src/Controller/OpdsController.php::digestAction | src/Controller/OpdsController.php:127 |  |  |  |  |  |
| opds_entry_export | wallabag/wallabag | GET | /opds/{username}/{token}/entries/{id}.epub | src/Controller/OpdsController.php::entryExportAction | src/Controller/OpdsController.php:159 |  |  |  |  |  |
| ignore_origin_instance_rules_index | wallabag/wallabag | GET | /ignore-origin-instance-rules | src/Controller/IgnoreOriginInstanceRuleController.php::indexAction | src/Controller/IgnoreOriginInstanceRuleController.php:32 |  |  |  |  |  |
| ignore_origin_instance_rules_new | wallabag/wallabag | GET | /ignore-origin-instance-rules/new | src/Controller/IgnoreOriginInstanceRuleController.php::newAction | src/Controller/IgnoreOriginInstanceRuleController.php:48 |  |  |  |  |  |
| ignore_origin_instance_rules_new | wallabag/wallabag | POST | /ignore-origin-instance-rules/new | src/Controller/IgnoreOriginInstanceRuleController.php::newAction | src/Controller/IgnoreOriginInstanceRuleController.php:48 |  |  |  |  |  |
| ignore_origin_instance_rules_edit | wallabag/wallabag | GET | /ignore-origin-instance-rules/{id}/edit | src/Controller/IgnoreOriginInstanceRuleController.php::editAction | src/Controller/IgnoreOriginInstanceRuleController.php:80 |  |  |  |  |  |
| ignore_origin_instance_rules_edit | wallabag/wallabag | POST | /ignore-origin-instance-rules/{id}/edit | src/Controller/IgnoreOriginInstanceRuleController.php::editAction | src/Controller/IgnoreOriginInstanceRuleController.php:80 |  |  |  |  |  |
| ignore_origin_instance_rules_delete | wallabag/wallabag | DELETE | /ignore-origin-instance-rules/{id} | src/Controller/IgnoreOriginInstanceRuleController.php::deleteAction | src/Controller/IgnoreOriginInstanceRuleController.php:112 |  |  |  |  |  |
| site_credentials_index | wallabag/wallabag | GET | /site-credentials | src/Controller/SiteCredentialController.php::indexAction | src/Controller/SiteCredentialController.php:37 |  |  |  |  |  |
| site_credentials_new | wallabag/wallabag | GET | /site-credentials/new | src/Controller/SiteCredentialController.php::newAction | src/Controller/SiteCredentialController.php:55 |  |  |  |  |  |
| site_credentials_new | wallabag/wallabag | POST | /site-credentials/new | src/Controller/SiteCredentialController.php::newAction | src/Controller/SiteCredentialController.php:55 |  |  |  |  |  |
| site_credentials_edit | wallabag/wallabag | GET | /site-credentials/{id}/edit | src/Controller/SiteCredentialController.php::editAction | src/Controller/SiteCredentialController.php:92 |  |  |  |  |  |
| site_credentials_edit | wallabag/wallabag | POST | /site-credentials/{id}/edit | src/Controller/SiteCredentialController.php::editAction | src/Controller/SiteCredentialController.php:92 |  |  |  |  |  |
| site_credentials_delete | wallabag/wallabag | DELETE | /site-credentials/{id} | src/Controller/SiteCredentialController.php::deleteAction | src/Controller/SiteCredentialController.php:129 |  |  |  |  |  |
| howto | wallabag/wallabag | GET | /howto | src/Controller/StaticController.php::howtoAction | src/Controller/StaticController.php:17 |  |  |  |  |  |
| about | wallabag/wallabag | GET | /about | src/Controller/StaticController.php::aboutAction | src/Controller/StaticController.php:29 |  |  |  |  |  |
| quickstart | wallabag/wallabag | GET | /quickstart | src/Controller/StaticController.php::quickstartAction | src/Controller/StaticController.php:42 |  |  |  |  |  |
| user_new | wallabag/wallabag | GET | /users/new | src/Controller/UserController.php::newAction | src/Controller/UserController.php:42 |  |  |  |  |  |
| user_new | wallabag/wallabag | POST | /users/new | src/Controller/UserController.php::newAction | src/Controller/UserController.php:42 |  |  |  |  |  |
| user_edit | wallabag/wallabag | GET | /users/{id}/edit | src/Controller/UserController.php::editAction | src/Controller/UserController.php:80 |  |  |  |  |  |
| user_edit | wallabag/wallabag | POST | /users/{id}/edit | src/Controller/UserController.php::editAction | src/Controller/UserController.php:80 |  |  |  |  |  |
| user_delete | wallabag/wallabag | DELETE | /users/{id} | src/Controller/UserController.php::deleteAction | src/Controller/UserController.php:122 |  |  |  |  |  |
| user_index | wallabag/wallabag | GET | /users/list/{page} | src/Controller/UserController.php::searchFormAction | src/Controller/UserController.php:147 |  |  |  |  |  |
| developer | wallabag/wallabag | GET | /developer | src/Controller/Api/DeveloperController.php::indexAction | src/Controller/Api/DeveloperController.php:24 |  |  |  |  |  |
| developer_create_client | wallabag/wallabag | GET | /developer/client/create | src/Controller/Api/DeveloperController.php::createClientAction | src/Controller/Api/DeveloperController.php:39 |  |  |  |  |  |
| developer_create_client | wallabag/wallabag | POST | /developer/client/create | src/Controller/Api/DeveloperController.php::createClientAction | src/Controller/Api/DeveloperController.php:39 |  |  |  |  |  |
| developer_delete_client | wallabag/wallabag | POST | /developer/client/delete/{id} | src/Controller/Api/DeveloperController.php::deleteClientAction | src/Controller/Api/DeveloperController.php:73 |  |  |  |  |  |
| developer_howto_firstapp | wallabag/wallabag | GET | /developer/howto/first-app | src/Controller/Api/DeveloperController.php::howtoFirstAppAction | src/Controller/Api/DeveloperController.php:100 |  |  |  |  |  |
| import | wallabag/wallabag | GET | /import/ | src/Controller/Import/ImportController.php::importAction | src/Controller/Import/ImportController.php:22 |  |  |  |  |  |
| import_chrome | wallabag/wallabag | GET | /import/chrome | src/Controller/Import/ChromeController.php::indexAction | src/Controller/Import/ChromeController.php:27 |  |  |  |  |  |
| import_chrome | wallabag/wallabag | POST | /import/chrome | src/Controller/Import/ChromeController.php::indexAction | src/Controller/Import/ChromeController.php:27 |  |  |  |  |  |
| import_delicious | wallabag/wallabag | GET | /import/delicious | src/Controller/Import/DeliciousController.php::indexAction | src/Controller/Import/DeliciousController.php:26 |  |  |  |  |  |
| import_delicious | wallabag/wallabag | POST | /import/delicious | src/Controller/Import/DeliciousController.php::indexAction | src/Controller/Import/DeliciousController.php:26 |  |  |  |  |  |
| import_elcurator | wallabag/wallabag | GET | /import/elcurator | src/Controller/Import/ElcuratorController.php::indexAction | src/Controller/Import/ElcuratorController.php:27 |  |  |  |  |  |
| import_elcurator | wallabag/wallabag | POST | /import/elcurator | src/Controller/Import/ElcuratorController.php::indexAction | src/Controller/Import/ElcuratorController.php:27 |  |  |  |  |  |
| import_firefox | wallabag/wallabag | GET | /import/firefox | src/Controller/Import/FirefoxController.php::indexAction | src/Controller/Import/FirefoxController.php:27 |  |  |  |  |  |
| import_firefox | wallabag/wallabag | POST | /import/firefox | src/Controller/Import/FirefoxController.php::indexAction | src/Controller/Import/FirefoxController.php:27 |  |  |  |  |  |
| import_instapaper | wallabag/wallabag | GET | /import/instapaper | src/Controller/Import/InstapaperController.php::indexAction | src/Controller/Import/InstapaperController.php:26 |  |  |  |  |  |
| import_instapaper | wallabag/wallabag | POST | /import/instapaper | src/Controller/Import/InstapaperController.php::indexAction | src/Controller/Import/InstapaperController.php:26 |  |  |  |  |  |
| import_omnivore | wallabag/wallabag | GET | /import/omnivore | src/Controller/Import/OmnivoreController.php::indexAction | src/Controller/Import/OmnivoreController.php:26 |  |  |  |  |  |
| import_omnivore | wallabag/wallabag | POST | /import/omnivore | src/Controller/Import/OmnivoreController.php::indexAction | src/Controller/Import/OmnivoreController.php:26 |  |  |  |  |  |
| import_pinboard | wallabag/wallabag | GET | /import/pinboard | src/Controller/Import/PinboardController.php::indexAction | src/Controller/Import/PinboardController.php:26 |  |  |  |  |  |
| import_pinboard | wallabag/wallabag | POST | /import/pinboard | src/Controller/Import/PinboardController.php::indexAction | src/Controller/Import/PinboardController.php:26 |  |  |  |  |  |
| import_pocket_csv | wallabag/wallabag | GET | /import/pocket_csv | src/Controller/Import/PocketCsvController.php::indexAction | src/Controller/Import/PocketCsvController.php:28 |  |  |  |  |  |
| import_pocket_csv | wallabag/wallabag | POST | /import/pocket_csv | src/Controller/Import/PocketCsvController.php::indexAction | src/Controller/Import/PocketCsvController.php:28 |  |  |  |  |  |
| import_pocket_html | wallabag/wallabag | GET | /import/pocket_html | src/Controller/Import/PocketHtmlController.php::indexAction | src/Controller/Import/PocketHtmlController.php:27 |  |  |  |  |  |
| import_pocket_html | wallabag/wallabag | POST | /import/pocket_html | src/Controller/Import/PocketHtmlController.php::indexAction | src/Controller/Import/PocketHtmlController.php:27 |  |  |  |  |  |
| import_readability | wallabag/wallabag | GET | /import/readability | src/Controller/Import/ReadabilityController.php::indexAction | src/Controller/Import/ReadabilityController.php:26 |  |  |  |  |  |
| import_readability | wallabag/wallabag | POST | /import/readability | src/Controller/Import/ReadabilityController.php::indexAction | src/Controller/Import/ReadabilityController.php:26 |  |  |  |  |  |
| import_shaarli | wallabag/wallabag | GET | /import/shaarli | src/Controller/Import/ShaarliController.php::indexAction | src/Controller/Import/ShaarliController.php:27 |  |  |  |  |  |
| import_shaarli | wallabag/wallabag | POST | /import/shaarli | src/Controller/Import/ShaarliController.php::indexAction | src/Controller/Import/ShaarliController.php:27 |  |  |  |  |  |
| import_wallabag_v1 | wallabag/wallabag | GET | /import/wallabag-v1 | src/Controller/Import/WallabagV1Controller.php::indexAction | src/Controller/Import/WallabagV1Controller.php:27 |  |  |  |  |  |
| import_wallabag_v1 | wallabag/wallabag | POST | /import/wallabag-v1 | src/Controller/Import/WallabagV1Controller.php::indexAction | src/Controller/Import/WallabagV1Controller.php:27 |  |  |  |  |  |
| import_wallabag_v2 | wallabag/wallabag | GET | /import/wallabag-v2 | src/Controller/Import/WallabagV2Controller.php::indexAction | src/Controller/Import/WallabagV2Controller.php:27 |  |  |  |  |  |
| import_wallabag_v2 | wallabag/wallabag | POST | /import/wallabag-v2 | src/Controller/Import/WallabagV2Controller.php::indexAction | src/Controller/Import/WallabagV2Controller.php:27 |  |  |  |  |  |
| api_get_entries_exists | wallabag/wallabag | GET | /api/entries/exists.{_format} | src/Controller/Api/EntryRestController.php::getEntriesExistsAction | src/Controller/Api/EntryRestController.php:90 |  |  |  |  |  |
| api_get_entries | wallabag/wallabag | GET | /api/entries.{_format} | src/Controller/Api/EntryRestController.php::getEntriesAction | src/Controller/Api/EntryRestController.php:312 |  |  |  |  |  |
| api_get_entry | wallabag/wallabag | GET | /api/entries/{entry}.{_format} | src/Controller/Api/EntryRestController.php::getEntryAction | src/Controller/Api/EntryRestController.php:416 |  |  |  |  |  |
| api_get_entry_export | wallabag/wallabag | GET | /api/entries/{entry}/export.{_format} | src/Controller/Api/EntryRestController.php::getEntryExportAction | src/Controller/Api/EntryRestController.php:468 |  |  |  |  |  |
| api_delete_entries_list | wallabag/wallabag | DELETE | /api/entries/list.{_format} | src/Controller/Api/EntryRestController.php::deleteEntriesListAction | src/Controller/Api/EntryRestController.php:500 |  |  |  |  |  |
| api_post_entries_list | wallabag/wallabag | POST | /api/entries/lists.{_format} | src/Controller/Api/EntryRestController.php::postEntriesListAction | src/Controller/Api/EntryRestController.php:562 |  |  |  |  |  |
| api_post_entries | wallabag/wallabag | POST | /api/entries.{_format} | src/Controller/Api/EntryRestController.php::postEntriesAction | src/Controller/Api/EntryRestController.php:751 |  |  |  |  |  |
| api_patch_entries | wallabag/wallabag | PATCH | /api/entries/{entry}.{_format} | src/Controller/Api/EntryRestController.php::patchEntriesAction | src/Controller/Api/EntryRestController.php:922 |  |  |  |  |  |
| api_patch_entries_reload | wallabag/wallabag | PATCH | /api/entries/{entry}/reload.{_format} | src/Controller/Api/EntryRestController.php::patchEntriesReloadAction | src/Controller/Api/EntryRestController.php:993 |  |  |  |  |  |
| api_delete_entries | wallabag/wallabag | DELETE | /api/entries/{entry}.{_format} | src/Controller/Api/EntryRestController.php::deleteEntriesAction | src/Controller/Api/EntryRestController.php:1047 |  |  |  |  |  |
| api_get_entries_tags | wallabag/wallabag | GET | /api/entries/{entry}/tags.{_format} | src/Controller/Api/EntryRestController.php::getEntriesTagsAction | src/Controller/Api/EntryRestController.php:1098 |  |  |  |  |  |
| api_post_entries_tags | wallabag/wallabag | POST | /api/entries/{entry}/tags.{_format} | src/Controller/Api/EntryRestController.php::postEntriesTagsAction | src/Controller/Api/EntryRestController.php:1139 |  |  |  |  |  |
| api_delete_entries_tags | wallabag/wallabag | DELETE | /api/entries/{entry}/tags/{tag}.{_format} | src/Controller/Api/EntryRestController.php::deleteEntriesTagsAction | src/Controller/Api/EntryRestController.php:1188 |  |  |  |  |  |
| api_delete_entries_tags_list | wallabag/wallabag | DELETE | /api/entries/tags/list.{_format} | src/Controller/Api/EntryRestController.php::deleteEntriesTagsListAction | src/Controller/Api/EntryRestController.php:1221 |  |  |  |  |  |
| api_post_entries_tags_list | wallabag/wallabag | POST | /api/entries/tags/lists.{_format} | src/Controller/Api/EntryRestController.php::postEntriesTagsListAction | src/Controller/Api/EntryRestController.php:1286 |  |  |  |  |  |
| api_get_tags | wallabag/wallabag | GET | /api/tags.{_format} | src/Controller/Api/TagRestController.php::getTagsAction | src/Controller/Api/TagRestController.php:31 |  |  |  |  |  |
| api_delete_tag_label | wallabag/wallabag | DELETE | /api/tag/label.{_format} | src/Controller/Api/TagRestController.php::deleteTagLabelAction | src/Controller/Api/TagRestController.php:67 |  |  |  |  |  |
| api_delete_tags_label | wallabag/wallabag | DELETE | /api/tags/label.{_format} | src/Controller/Api/TagRestController.php::deleteTagsLabelAction | src/Controller/Api/TagRestController.php:114 |  |  |  |  |  |
| api_delete_tag | wallabag/wallabag | DELETE | /api/tags/{tag}.{_format} | src/Controller/Api/TagRestController.php::deleteTagAction | src/Controller/Api/TagRestController.php:160 |  |  |  |  |  |
| api_get_annotations | wallabag/wallabag | GET | /api/annotations/{entry}.{_format} | src/Controller/Api/AnnotationRestController.php::getAnnotationsAction | src/Controller/Api/AnnotationRestController.php:40 |  |  |  |  |  |
| api_post_annotation | wallabag/wallabag | POST | /api/annotations/{entry}.{_format} | src/Controller/Api/AnnotationRestController.php::postAnnotationAction | src/Controller/Api/AnnotationRestController.php:104 |  |  |  |  |  |
| api_put_annotation | wallabag/wallabag | PUT | /api/annotations/{annotation}.{_format} | src/Controller/Api/AnnotationRestController.php::putAnnotationAction | src/Controller/Api/AnnotationRestController.php:138 |  |  |  |  |  |
| api_delete_annotation | wallabag/wallabag | DELETE | /api/annotations/{annotation}.{_format} | src/Controller/Api/AnnotationRestController.php::deleteAnnotationAction | src/Controller/Api/AnnotationRestController.php:172 |  |  |  |  |  |
| api_get_search | wallabag/wallabag | GET | /api/search.{_format} | src/Controller/Api/SearchRestController.php::getSearchAction | src/Controller/Api/SearchRestController.php:60 |  |  |  |  |  |
| api_get_config | wallabag/wallabag | GET | /api/config.{_format} | src/Controller/Api/ConfigRestController.php::getConfigAction | src/Controller/Api/ConfigRestController.php:28 |  |  |  |  |  |
| api_get_taggingrule_export | wallabag/wallabag | GET | /api/taggingrule/export.{_format} | src/Controller/Api/TaggingRuleRestController.php::getTaggingruleExportAction | src/Controller/Api/TaggingRuleRestController.php:28 |  |  |  |  |  |
| api_get_user | wallabag/wallabag | GET | /api/user.{_format} | src/Controller/Api/UserRestController.php::getUserAction | src/Controller/Api/UserRestController.php:37 |  |  |  |  |  |
| api_put_user | wallabag/wallabag | PUT | /api/user.{_format} | src/Controller/Api/UserRestController.php::putUserAction | src/Controller/Api/UserRestController.php:101 |  |  |  |  |  |
| api_get_version | wallabag/wallabag | GET | /api/version.{_format} | src/Controller/Api/WallabagRestController.php::getVersionAction | src/Controller/Api/WallabagRestController.php:58 |  |  |  |  |  |
| api_get_info | wallabag/wallabag | GET | /api/info.{_format} | src/Controller/Api/WallabagRestController.php::getInfoAction | src/Controller/Api/WallabagRestController.php:79 |  |  |  |  |  |
| doc-api-json | wallabag/wallabag | GET | /api/doc.json |  | app/config/routing.yml:14 | NelmioApiDocBundle |  |  |  |  |
| nelmio_api_doc.swagger_ui | wallabag/wallabag | GET | /api/doc/ |  | app/config/routing.yml:11 | NelmioApiDocBundle |  |  |  |  |
| craue_config_settings_modify | wallabag/wallabag | GET | /settings |  | app/config/routing.yml:25 | CraueConfigBundle |  |  |  |  |
| craue_config_settings_modify | wallabag/wallabag | POST | /settings |  | app/config/routing.yml:25 | CraueConfigBundle |  |  |  |  |
| 2fa_login | wallabag/wallabag | GET | /2fa |  | app/config/routing.yml:34 | SchebTwoFactorBundle |  |  |  |  |
| 2fa_login_check | wallabag/wallabag | POST | /2fa_check |  | app/config/routing.yml:40 | SchebTwoFactorBundle | answered by the two_factor firewall (app/config/security.yml:61) |  |  |  |
| rss_to_atom_unread | wallabag/wallabag | GET | /{username}/{token}/unread.xml |  | app/config/routing.yml:45 |  |  | unread_feed |  |  |
| rss_to_atom_archive | wallabag/wallabag | GET | /{username}/{token}/archive.xml |  | app/config/routing.yml:53 |  |  | archive_feed |  |  |
| rss_to_atom_starred | wallabag/wallabag | GET | /{username}/{token}/starred.xml |  | app/config/routing.yml:61 |  |  | starred_feed |  |  |
| rss_to_atom_all | wallabag/wallabag | GET | /{username}/{token}/all.xml |  | app/config/routing.yml:69 |  |  | all_feed |  |  |
| rss_to_atom_tags | wallabag/wallabag | GET | /{username}/{token}/tags/{slug}.xml |  | app/config/routing.yml:77 |  |  | tag_feed |  |  |
| fos_user_security_login | wallabag/wallabag | GET | /login |  | app/config/routing.yml:19 | FOSUserBundle |  |  | FOSUserBundle |  |
| fos_user_security_check | wallabag/wallabag | POST | /login_check |  | app/config/routing.yml:19 | FOSUserBundle |  |  | FOSUserBundle | bundle |
| fos_user_security_logout | wallabag/wallabag | GET | /logout |  | app/config/routing.yml:19 | FOSUserBundle |  |  | FOSUserBundle |  |
| fos_user_registration_register | wallabag/wallabag | GET | /register/ |  | app/config/routing.yml:19 | FOSUserBundle |  |  | FOSUserBundle |  |
| fos_user_registration_register | wallabag/wallabag | POST | /register/ |  | app/config/routing.yml:19 | FOSUserBundle |  |  | FOSUserBundle |  |
| fos_user_resetting_request | wallabag/wallabag | GET | /resetting/request |  | app/config/routing.yml:19 | FOSUserBundle |  |  | FOSUserBundle | bundle |
| fos_user_resetting_send_email | wallabag/wallabag | POST | /resetting/send-email |  | app/config/routing.yml:19 | FOSUserBundle |  |  | FOSUserBundle | bundle |
| fos_user_resetting_reset | wallabag/wallabag | GET | /resetting/reset/{token} |  | app/config/routing.yml:19 | FOSUserBundle |  |  | FOSUserBundle | bundle |
| fos_user_resetting_reset | wallabag/wallabag | POST | /resetting/reset/{token} |  | app/config/routing.yml:19 | FOSUserBundle |  |  | FOSUserBundle | bundle |
| fos_user_change_password | wallabag/wallabag | GET | /profile/change-password |  | app/config/routing.yml:19 | FOSUserBundle |  |  | FOSUserBundle | bundle |
| fos_user_change_password | wallabag/wallabag | POST | /profile/change-password |  | app/config/routing.yml:19 | FOSUserBundle |  |  | FOSUserBundle | bundle |
| fos_oauth_server_token | wallabag/wallabag | POST | /oauth/v2/token |  | app/config/routing.yml:22 | FOSOAuthServerBundle |  |  | FOSOAuthServerBundle |  |
|  | wallabag/wallabag | GET | /_captcha/generate-captcha/{key} |  | app/config/routing.yml:7 | GregwarCaptchaBundle |  |  | /_captcha |  |
| fos_js_routing_js | wallabag/wallabag | GET | /js/routing.{_format} |  | app/config/routing.yml:31 | FOSJsRoutingBundle |  |  | FOSJsRoutingBundle | bundle |

### page

| module | template | title | route | bundle | at | rendered_by | also |
| --- | --- | --- | --- | --- | --- | --- | --- |
| wallabag/wallabag | templates/bundles/FOSUserBundle/Security/login.html.twig | Welcome to wallabag! | /login | FOSUserBundle |  |  |  |
| wallabag/wallabag | templates/bundles/FOSUserBundle/Registration/register_content.html.twig | Welcome to wallabag! | /register/ | FOSUserBundle |  |  |  |
| wallabag/wallabag | templates/bundles/FOSUserBundle/Registration/check_email.html.twig | Welcome to wallabag! |  | FOSUserBundle |  |  |  |
| wallabag/wallabag | templates/bundles/FOSUserBundle/Registration/confirmed.html.twig | Welcome to wallabag! |  | FOSUserBundle |  |  |  |
| wallabag/wallabag | templates/bundles/FOSUserBundle/Resetting/request_content.html.twig | Welcome to wallabag! | /resetting/request | FOSUserBundle |  |  |  |
| wallabag/wallabag | templates/bundles/FOSUserBundle/Resetting/check_email.html.twig | Welcome to wallabag! |  | FOSUserBundle |  |  |  |
| wallabag/wallabag | templates/bundles/FOSUserBundle/Resetting/reset_content.html.twig | Welcome to wallabag! | /resetting/reset/{token} | FOSUserBundle |  |  |  |
| wallabag/wallabag | templates/bundles/FOSUserBundle/ChangePassword/changePassword_content.html.twig |  | /profile/change-password | FOSUserBundle |  |  |  |
| wallabag/wallabag | templates/Authentication/form.html.twig | Welcome to wallabag! | /2fa | SchebTwoFactorBundle | app/config/config.yml:244 |  |  |
| wallabag/wallabag | templates/Entry/entries.html.twig | Unread entries, Starred entries, Entries with annotations, Untagged entries, All entries, Filtered entries, … | /unread/list/{page} |  |  | src/Controller/EntryController.php::showEntries | every list, the same domain list, the search and (from TagController) the entries of a tag |
| wallabag/wallabag | templates/Entry/entry.html.twig | {entry.title} ({entry.domainName}) | /view/{id} |  |  | src/Controller/EntryController.php::viewAction |  |
| wallabag/wallabag | templates/Entry/new.html.twig | Save new entry | /new |  |  | src/Controller/EntryController.php::addEntryAction |  |
| wallabag/wallabag | templates/Entry/edit.html.twig | Edit an entry | /edit/{id} |  |  | src/Controller/EntryController.php::editEntryAction |  |
| wallabag/wallabag | templates/Entry/share.html.twig | {entry.title} | /share/{uid} |  |  | src/Controller/EntryController.php::shareEntryAction |  |
| wallabag/wallabag | templates/Tag/tags.html.twig | Tags | /tag/list |  |  | src/Controller/TagController.php::showTagAction |  |
| wallabag/wallabag | templates/Config/index.html.twig | Config | /config |  |  | src/Controller/ConfigController.php::indexAction |  |
| wallabag/wallabag | templates/Config/otp_app.html.twig | Config > Two-factor authentication | /config/otp/app |  |  | src/Controller/ConfigController.php::otpAppAction |  |
| wallabag/wallabag | templates/Import/index.html.twig | Import | /import/ |  |  | src/Controller/Import/ImportController.php::importAction |  |
| wallabag/wallabag | templates/Import/Chrome/index.html.twig | Import > Chrome | /import/chrome |  |  | src/Controller/Import/BrowserController.php::indexAction |  |
| wallabag/wallabag | templates/Import/Delicious/index.html.twig | Import > del.icio.us | /import/delicious |  |  | src/Controller/Import/DeliciousController.php::indexAction |  |
| wallabag/wallabag | templates/Import/Elcurator/index.html.twig | Import > elCurator | /import/elcurator |  |  | src/Controller/Import/WallabagController.php::indexAction |  |
| wallabag/wallabag | templates/Import/Firefox/index.html.twig | Import > Firefox | /import/firefox |  |  | src/Controller/Import/BrowserController.php::indexAction |  |
| wallabag/wallabag | templates/Import/Instapaper/index.html.twig | Import > Instapaper | /import/instapaper |  |  | src/Controller/Import/InstapaperController.php::indexAction |  |
| wallabag/wallabag | templates/Import/Omnivore/index.html.twig | Import > Omnivore | /import/omnivore |  |  | src/Controller/Import/OmnivoreController.php::indexAction |  |
| wallabag/wallabag | templates/Import/Pinboard/index.html.twig | Import > Pinboard | /import/pinboard |  |  | src/Controller/Import/PinboardController.php::indexAction |  |
| wallabag/wallabag | templates/Import/PocketCsv/index.html.twig | Import > Pocket CSV | /import/pocket_csv |  |  | src/Controller/Import/PocketCsvController.php::indexAction |  |
| wallabag/wallabag | templates/Import/PocketHtml/index.html.twig | Import > Pocket HTML | /import/pocket_html |  |  | src/Controller/Import/HtmlController.php::indexAction |  |
| wallabag/wallabag | templates/Import/Readability/index.html.twig | Import > Readability | /import/readability |  |  | src/Controller/Import/ReadabilityController.php::indexAction |  |
| wallabag/wallabag | templates/Import/Shaarli/index.html.twig | Import > Shaarli | /import/shaarli |  |  | src/Controller/Import/HtmlController.php::indexAction |  |
| wallabag/wallabag | templates/Import/WallabagV1/index.html.twig | Import > Wallabag v1 | /import/wallabag-v1 |  |  | src/Controller/Import/WallabagController.php::indexAction |  |
| wallabag/wallabag | templates/Import/WallabagV2/index.html.twig | Import > Wallabag v2 | /import/wallabag-v2 |  |  | src/Controller/Import/WallabagController.php::indexAction |  |
| wallabag/wallabag | templates/Developer/index.html.twig | API clients management | /developer |  |  | src/Controller/Api/DeveloperController.php::indexAction |  |
| wallabag/wallabag | templates/Developer/client.html.twig | API clients management > New client | /developer/client/create |  |  | src/Controller/Api/DeveloperController.php::createClientAction |  |
| wallabag/wallabag | templates/Developer/client_parameters.html.twig | API clients management > Client parameters | /developer/client/create |  |  | src/Controller/Api/DeveloperController.php::createClientAction |  |
| wallabag/wallabag | templates/Developer/howto_app.html.twig | API clients management > How to create my first application | /developer/howto/first-app |  |  | src/Controller/Api/DeveloperController.php::howtoFirstAppAction |  |
| wallabag/wallabag | templates/SiteCredential/index.html.twig | Site credentials management | /site-credentials |  |  | src/Controller/SiteCredentialController.php::indexAction |  |
| wallabag/wallabag | templates/SiteCredential/new.html.twig | Site credentials management | /site-credentials/new |  |  | src/Controller/SiteCredentialController.php::newAction |  |
| wallabag/wallabag | templates/SiteCredential/edit.html.twig | Site credentials management | /site-credentials/{id}/edit |  |  | src/Controller/SiteCredentialController.php::editAction |  |
| wallabag/wallabag | templates/User/index.html.twig | Users management | /users/list/{page} |  |  | src/Controller/UserController.php::searchFormAction |  |
| wallabag/wallabag | templates/User/new.html.twig | Users management | /users/new |  |  | src/Controller/UserController.php::newAction |  |
| wallabag/wallabag | templates/User/edit.html.twig | Users management | /users/{id}/edit |  |  | src/Controller/UserController.php::editAction |  |
| wallabag/wallabag | templates/bundles/CraueConfigBundle/Settings/modify.html.twig | Internal Settings | /settings | CraueConfigBundle |  |  |  |
| wallabag/wallabag | templates/IgnoreOriginInstanceRule/index.html.twig | Global ignore origin rules | /ignore-origin-instance-rules |  |  | src/Controller/IgnoreOriginInstanceRuleController.php::indexAction |  |
| wallabag/wallabag | templates/IgnoreOriginInstanceRule/new.html.twig | Global ignore origin rules | /ignore-origin-instance-rules/new |  |  | src/Controller/IgnoreOriginInstanceRuleController.php::newAction |  |
| wallabag/wallabag | templates/IgnoreOriginInstanceRule/edit.html.twig | Global ignore origin rules | /ignore-origin-instance-rules/{id}/edit |  |  | src/Controller/IgnoreOriginInstanceRuleController.php::editAction |  |
| wallabag/wallabag | templates/Static/howto.html.twig | Howto | /howto |  |  | src/Controller/StaticController.php::howtoAction |  |
| wallabag/wallabag | templates/Static/quickstart.html.twig | Quickstart | /quickstart |  |  | src/Controller/StaticController.php::quickstartAction |  |
| wallabag/wallabag | templates/Static/about.html.twig | About | /about |  |  | src/Controller/StaticController.php::aboutAction |  |
| wallabag/wallabag | templates/bundles/TwigBundle/Exception/error.html.twig | An error occurred |  | TwigBundle |  |  |  |
| wallabag/wallabag | templates/Entry/entries.xml.twig | Atom feed | /feed/{username}/{token}/unread/{page} |  |  | src/Controller/FeedController.php::showEntries |  |
| wallabag/wallabag | templates/Opds/navigation.xml.twig | OPDS navigation feed | /opds/{username}/{token} |  |  | src/Controller/OpdsController.php::rootAction |  |
| wallabag/wallabag | templates/Opds/acquisition.xml.twig | OPDS acquisition feed | /opds/{username}/{token}/{type}/{page} |  |  | src/Controller/OpdsController.php::shelfAction |  |

### fragment

| module | what | at | handler | template |
| --- | --- | --- | --- | --- |
| wallabag/wallabag | search form of the top bar | templates/layout.html.twig:163 | src/Controller/EntryController.php::searchFormAction | templates/Entry/search_form.html.twig |
| wallabag/wallabag | new entry form of the top bar | templates/layout.html.twig:166 | src/Controller/EntryController.php::addEntryFormAction | templates/Entry/new_form.html.twig |
| wallabag/wallabag | tag form of an entry | templates/Entry/entry.html.twig:356 | src/Controller/TagController.php::addTagFormAction | templates/Tag/new_form.html.twig |
| wallabag/wallabag | number of queued messages | templates/Import/index.html.twig:6 | src/Controller/Import/ImportController.php::checkQueueAction | templates/Import/check_queue.html.twig |

### action

| label | in | at | does | handler |
| --- | --- | --- | --- | --- |
| Log in | templates/bundles/FOSUserBundle/Security/login.html.twig | templates/bundles/FOSUserBundle/Security/login.html.twig:4 | POST /login_check |  |
| Register | templates/bundles/FOSUserBundle/Registration/register_content.html.twig | templates/bundles/FOSUserBundle/Registration/register_content.html.twig:3 | POST /register/ |  |
| Reset password | templates/bundles/FOSUserBundle/Resetting/request_content.html.twig | templates/bundles/FOSUserBundle/Resetting/request_content.html.twig:3 | POST /resetting/send-email |  |
| Second factor code | templates/Authentication/form.html.twig | templates/Authentication/form.html.twig:5 | POST /2fa_check |  |
| Light theme | templates/layout.html.twig | templates/layout.html.twig:137 | sets the theme cookie | assets/controllers/dark_theme_controller.js::useLight |
| Dark theme | templates/layout.html.twig | templates/layout.html.twig:143 | sets the theme cookie | assets/controllers/dark_theme_controller.js::useDark |
| Automatic theme | templates/layout.html.twig | templates/layout.html.twig:149 | removes the theme cookie | assets/controllers/dark_theme_controller.js::useAuto |
| Add a new entry (top bar) | templates/layout.html.twig | templates/layout.html.twig:93 | shows the new entry form | assets/controllers/topbar_controller.js::showAddUrl |
| Search (top bar) | templates/layout.html.twig | templates/layout.html.twig:98 | shows the search form | assets/controllers/topbar_controller.js::showSearch |
| new entry form | templates/Entry/new_form.html.twig | templates/Entry/new_form.html.twig:1 | POST /new-entry | assets/controllers/topbar_controller.js::submittingUrl |
| search form | templates/Entry/search_form.html.twig | templates/Entry/search_form.html.twig:1 | GET /search |  |
| Select all entries | templates/Entry/entries.html.twig | templates/Entry/entries.html.twig:95 | checks every entry of the page | assets/controllers/batch_edit_controller.js::toggleSelection |
| Mass toggle read | templates/Entry/entries.html.twig | templates/Entry/entries.html.twig:96 | POST /mass |  |
| Mass toggle star | templates/Entry/entries.html.twig | templates/Entry/entries.html.twig:97 | POST /mass |  |
| Mass delete | templates/Entry/entries.html.twig | templates/Entry/entries.html.twig:98 | POST /mass |  |
| Mass add tags | templates/Entry/entries.html.twig | templates/Entry/entries.html.twig:102 | POST /mass |  |
| List or grid | templates/Entry/entries.html.twig | templates/Entry/entries.html.twig:64 | POST /config/view-mode |  |
| Tag this search | templates/Entry/entries.html.twig | templates/Entry/entries.html.twig:80 | POST /tag/search/{filter} |  |
| Filters form | templates/Entry/entries.html.twig | templates/Entry/entries.html.twig:159 | GET /all/list |  |
| Reload entry | templates/Entry/entry.html.twig | templates/Entry/entry.html.twig:72 | POST /reload/{id} |  |
| Mark as read or unread | templates/Entry/entry.html.twig | templates/Entry/entry.html.twig:91 | POST /archive/{id} |  |
| Toggle starred | templates/Entry/entry.html.twig | templates/Entry/entry.html.twig:105 | POST /star/{id} |  |
| Delete | templates/Entry/entry.html.twig | templates/Entry/entry.html.twig:119 | POST /delete/{id} |  |
| Add a tag | templates/Entry/entry.html.twig | templates/Entry/entry.html.twig:132 | shows the tag form | assets/controllers/leftbar_controller.js::toggleAddTagForm |
| Public link | templates/Entry/entry.html.twig | templates/Entry/entry.html.twig:176 | POST /share/{id} |  |
| Delete public link | templates/Entry/entry.html.twig | templates/Entry/entry.html.twig:187 | POST /share/delete/{id} |  |
| Print | templates/Entry/entry.html.twig | templates/Entry/entry.html.twig:247 | opens the print dialog of the browser |  |
| Scroll of the article | templates/Entry/entry.html.twig | templates/Entry/entry.html.twig:297 | stores the position in localStorage | assets/controllers/scroll_storage_controller.js::saveScroll |
| Edit entry form | templates/Entry/edit.html.twig | templates/Entry/edit.html.twig:11 | POST /edit/{id} |  |
| Tag form | templates/Tag/new_form.html.twig | templates/Tag/new_form.html.twig:1 | POST /new-tag/{entry} |  |
| Remove tag | templates/Entry/_tags.html.twig | templates/Entry/_tags.html.twig:8 | POST /remove-tag/{entry}/{tag} |  |
| Edit tag | templates/Tag/tags.html.twig | templates/Tag/tags.html.twig:32 | shows the rename form | assets/controllers/tag_controller.js::showForm |
| Rename tag | templates/Tag/tags.html.twig | templates/Tag/tags.html.twig:27 | POST /tag/rename/{slug} |  |
| Delete tag | templates/Tag/tags.html.twig | templates/Tag/tags.html.twig:37 | POST /tag/delete/{slug} |  |
| Settings form | templates/Config/index.html.twig | templates/Config/index.html.twig:25 | POST /config |  |
| Feed form | templates/Config/index.html.twig | templates/Config/index.html.twig:240 | POST /config |  |
| User information form | templates/Config/index.html.twig | templates/Config/index.html.twig:257 | POST /config |  |
| Password form | templates/Config/index.html.twig | templates/Config/index.html.twig:350 | POST /config |  |
| Tagging rule form | templates/Config/index.html.twig | templates/Config/index.html.twig:423 | POST /config |  |
| Import tagging rules | templates/Config/index.html.twig | templates/Config/index.html.twig:453 | POST /config |  |
| Ignore origin rule form | templates/Config/index.html.twig | templates/Config/index.html.twig:601 | POST /config |  |
| Regenerate feed token | templates/Config/index.html.twig | templates/Config/index.html.twig:203 | POST /generate-token |  |
| Revoke feed token | templates/Config/index.html.twig | templates/Config/index.html.twig:209 | POST /revoke-token |  |
| Create feed token | templates/Config/index.html.twig | templates/Config/index.html.twig:216 | POST /generate-token |  |
| Use e-mail codes | templates/Config/index.html.twig | templates/Config/index.html.twig:312 | POST /config/otp/email |  |
| Stop e-mail codes | templates/Config/index.html.twig | templates/Config/index.html.twig:318 | POST /config/otp/email/disable |  |
| Use an OTP app | templates/Config/index.html.twig | templates/Config/index.html.twig:330 | POST /config/otp/app |  |
| Stop the OTP app | templates/Config/index.html.twig | templates/Config/index.html.twig:336 | POST /config/otp/app/disable |  |
| Check the first code | templates/Config/otp_app.html.twig | templates/Config/otp_app.html.twig:39 | POST /config/otp/app/check |  |
| Remove all tagging rules | templates/Config/index.html.twig | templates/Config/index.html.twig:668 | POST /reset/tagging_rules |  |
| Remove all annotations | templates/Config/index.html.twig | templates/Config/index.html.twig:676 | POST /reset/annotations |  |
| Remove all tags | templates/Config/index.html.twig | templates/Config/index.html.twig:683 | POST /reset/tags |  |
| Remove all archived entries | templates/Config/index.html.twig | templates/Config/index.html.twig:690 | POST /reset/archived |  |
| Remove all entries | templates/Config/index.html.twig | templates/Config/index.html.twig:697 | POST /reset/entries |  |
| Delete my account | templates/Config/index.html.twig | templates/Config/index.html.twig:711 | POST /account/delete |  |
| New client form | templates/Developer/client.html.twig | templates/Developer/client.html.twig:12 | POST /developer/client/create |  |
| Delete client | templates/Developer/index.html.twig | templates/Developer/index.html.twig:60 | POST /developer/client/delete/{id} |  |
| Internal settings form | templates/bundles/CraueConfigBundle/Settings/modify.html.twig | templates/bundles/CraueConfigBundle/Settings/modify.html.twig:9 | POST /settings |  |
| Import upload form (one per source) | templates/Import/PocketCsv/index.html.twig | templates/Import/PocketCsv/index.html.twig:16 | POST /import/pocket_csv; the other 12 forms post to their own page |  |
| keyboard shortcuts | templates/base.html.twig | templates/base.html.twig:3 | ten page shortcuts and the shortcuts of the list and of the entry | assets/controllers/shortcuts_controller.js::connect |

### main

| module | symbol | how | at |
| --- | --- | --- | --- |
| wallabag/wallabag | web/index.php | front controller of the web server; the Symfony runtime calls the returned closure |  |
| wallabag/wallabag | web/app.php | deprecated front controller, requires web/index.php with prod defaults |  |
| wallabag/wallabag | web/app_dev.php | deprecated front controller, requires web/index.php with dev defaults |  |
| wallabag/wallabag | bin/console | console application |  |
| wallabag | assets/index.js | webpack entry main | webpack.config.js:12 |
| wallabag | assets/share.js | webpack entry public | webpack.config.js:13 |

### command

| name | module | symbol | at |
| --- | --- | --- | --- |
| wallabag:clean-downloaded-images | wallabag/wallabag | src/Command/CleanDownloadedImagesCommand.php::CleanDownloadedImagesCommand | src/Command/CleanDownloadedImagesCommand.php:16 |
| wallabag:clean-duplicates | wallabag/wallabag | src/Command/CleanDuplicatesCommand.php::CleanDuplicatesCommand | src/Command/CleanDuplicatesCommand.php:20 |
| wallabag:api-client:create | wallabag/wallabag | src/Command/CreateApiClientCommand.php::CreateApiClientCommand | src/Command/CreateApiClientCommand.php:19 |
| wallabag:export | wallabag/wallabag | src/Command/ExportCommand.php::ExportCommand | src/Command/ExportCommand.php:17 |
| wallabag:generate-hashed-urls | wallabag/wallabag | src/Command/GenerateUrlHashesCommand.php::GenerateUrlHashesCommand | src/Command/GenerateUrlHashesCommand.php:18 |
| wallabag:install | wallabag/wallabag | src/Command/InstallCommand.php::InstallCommand | src/Command/InstallCommand.php:30 |
| wallabag:user:list | wallabag/wallabag | src/Command/ListUserCommand.php::ListUserCommand | src/Command/ListUserCommand.php:15 |
| wallabag:entry:reload | wallabag/wallabag | src/Command/ReloadEntryCommand.php::ReloadEntryCommand | src/Command/ReloadEntryCommand.php:21 |
| wallabag:user:show | wallabag/wallabag | src/Command/ShowUserCommand.php::ShowUserCommand | src/Command/ShowUserCommand.php:16 |
| wallabag:tag:all | wallabag/wallabag | src/Command/TagAllCommand.php::TagAllCommand | src/Command/TagAllCommand.php:18 |
| wallabag:update-pictures-path | wallabag/wallabag | src/Command/UpdatePicturesPathCommand.php::UpdatePicturesPathCommand | src/Command/UpdatePicturesPathCommand.php:15 |
| wallabag:import | wallabag/wallabag | src/Command/Import/ImportCommand.php::ImportCommand | src/Command/Import/ImportCommand.php:34 |
| wallabag:import:redis-worker | wallabag/wallabag | src/Command/Import/RedisWorkerCommand.php::RedisWorkerCommand | src/Command/Import/RedisWorkerCommand.php:16 |
| wallabag:import:url | wallabag/wallabag | src/Command/Import/UrlCommand.php::UrlCommand | src/Command/Import/UrlCommand.php:37 |

### message

| module | queue | at | handler | redis_at | redis_handler |
| --- | --- | --- | --- | --- | --- |
| wallabag/wallabag | wallabag.import.readability | app/config/config.yml:325 | src/Consumer/AMQPEntryConsumer.php::execute | app/config/services_redis.yml:9 | src/Consumer/RedisEntryConsumer.php::manage |
| wallabag/wallabag | wallabag.import.instapaper | app/config/config.yml:334 | src/Consumer/AMQPEntryConsumer.php::execute | app/config/services_redis.yml:25 | src/Consumer/RedisEntryConsumer.php::manage |
| wallabag/wallabag | wallabag.import.pinboard | app/config/config.yml:343 | src/Consumer/AMQPEntryConsumer.php::execute | app/config/services_redis.yml:41 | src/Consumer/RedisEntryConsumer.php::manage |
| wallabag/wallabag | wallabag.import.delicious | app/config/config.yml:352 | src/Consumer/AMQPEntryConsumer.php::execute | app/config/services_redis.yml:57 | src/Consumer/RedisEntryConsumer.php::manage |
| wallabag/wallabag | wallabag.import.wallabag_v1 | app/config/config.yml:361 | src/Consumer/AMQPEntryConsumer.php::execute | app/config/services_redis.yml:89 | src/Consumer/RedisEntryConsumer.php::manage |
| wallabag/wallabag | wallabag.import.wallabag_v2 | app/config/config.yml:370 | src/Consumer/AMQPEntryConsumer.php::execute | app/config/services_redis.yml:105 | src/Consumer/RedisEntryConsumer.php::manage |
| wallabag/wallabag | wallabag.import.elcurator | app/config/config.yml:379 | src/Consumer/AMQPEntryConsumer.php::execute | app/config/services_redis.yml:121 | src/Consumer/RedisEntryConsumer.php::manage |
| wallabag/wallabag | wallabag.import.omnivore | app/config/config.yml:388 | src/Consumer/AMQPEntryConsumer.php::execute | app/config/services_redis.yml:73 | src/Consumer/RedisEntryConsumer.php::manage |
| wallabag/wallabag | wallabag.import.firefox | app/config/config.yml:397 | src/Consumer/AMQPEntryConsumer.php::execute | app/config/services_redis.yml:137 | src/Consumer/RedisEntryConsumer.php::manage |
| wallabag/wallabag | wallabag.import.chrome | app/config/config.yml:406 | src/Consumer/AMQPEntryConsumer.php::execute | app/config/services_redis.yml:153 | src/Consumer/RedisEntryConsumer.php::manage |
| wallabag/wallabag | wallabag.import.shaarli | app/config/config.yml:415 | src/Consumer/AMQPEntryConsumer.php::execute | app/config/services_redis.yml:169 | src/Consumer/RedisEntryConsumer.php::manage |
| wallabag/wallabag | wallabag.import.pocket_html | app/config/config.yml:424 | src/Consumer/AMQPEntryConsumer.php::execute | app/config/services_redis.yml:185 | src/Consumer/RedisEntryConsumer.php::manage |
| wallabag/wallabag | wallabag.import.pocket_csv | app/config/config.yml:433 | src/Consumer/AMQPEntryConsumer.php::execute | app/config/services_redis.yml:201 | src/Consumer/RedisEntryConsumer.php::manage |

### scheduled

| what | at | every | runs_in |
| --- | --- | --- | --- |
| Dependabot updates of the npm packages, weekly at 04:00 | .github/dependabot.yml:3 | week | Dependabot |
| Dependabot updates of the Composer packages, weekly at 04:00 | .github/dependabot.yml:21 | week | Dependabot |
| Dependabot updates of the GitHub Actions, weekly | .github/dependabot.yml:44 | week | Dependabot |

### event

| module | what | at | symbol | runs_in |
| --- | --- | --- | --- | --- |
| wallabag/wallabag | entry.saved and entry.deleted: download or remove the images | src/Event/Subscriber/DownloadImagesSubscriber.php:26 | src/Event/Subscriber/DownloadImagesSubscriber.php::onEntrySaved |  |
| wallabag/wallabag | config.updated: compile the CSS of the user | src/Event/Subscriber/GenerateCustomCSSSubscriber.php:21 | src/Event/Subscriber/GenerateCustomCSSSubscriber.php::onConfigUpdated |  |
| wallabag/wallabag | Doctrine preRemove of an entry on SQLite: remove tags and annotations | src/Event/Subscriber/SQLiteCascadeDeleteSubscriber.php:31 | src/Event/Subscriber/SQLiteCascadeDeleteSubscriber.php::preRemove |  |
| wallabag/wallabag | Doctrine loadClassMetadata: prefix the tables | src/Event/Subscriber/TablePrefixSubscriber.php:30 | src/Event/Subscriber/TablePrefixSubscriber.php::loadClassMetadata |  |
| wallabag/wallabag | Doctrine postGenerateSchema on MySQL: charsets and lengths | src/Event/Subscriber/SchemaAdapterSubscriber.php:18 | src/Event/Subscriber/SchemaAdapterSubscriber.php::postGenerateSchema |  |
| wallabag/wallabag | kernel.exception: an access denied answers not found | src/Event/Subscriber/AccessDeniedToNotFoundSubscriber.php:16 | src/Event/Subscriber/AccessDeniedToNotFoundSubscriber.php::onKernelException |  |
| wallabag/wallabag | filter conditions of the entry lists | app/config/services.yml:7 | src/Event/Subscriber/CustomDoctrineORMSubscriber.php::CustomDoctrineORMSubscriber |  |
| wallabag/wallabag | failed sign-in: log | src/Event/Listener/AuthenticationFailureListener.php:21 | src/Event/Listener/AuthenticationFailureListener.php::onAuthenticationFailure |  |
| wallabag/wallabag | registered or created user: create the preferences | src/Event/Listener/CreateConfigListener.php:36 | src/Event/Listener/CreateConfigListener.php::createConfig |  |
| wallabag/wallabag | kernel.request: language of the session | src/Event/Listener/LocaleListener.php:39 | src/Event/Listener/LocaleListener.php::onKernelRequest |  |
| wallabag/wallabag | password reset done: redirect to the homepage | src/Event/Listener/PasswordResettingListener.php:26 | src/Event/Listener/PasswordResettingListener.php::onPasswordResettingSuccess |  |
| wallabag/wallabag | registration page when registration is off: redirect to the login | src/Event/Listener/RegistrationListener.php:25 | src/Event/Listener/RegistrationListener.php::onRegistrationInitialize |  |
| wallabag/wallabag | interactive login: language of the user | app/config/services.yml:185 | src/Event/Listener/UserLocaleListener.php::onInteractiveLogin |  |
|  | CI, on a pull request or a push to master or 2.** | .github/workflows/continuous-integration.yml:4 |  | Github Actions |
|  | CS, on a pull request or a push to master or 2.** | .github/workflows/coding-standards.yml:4 |  | Github Actions |
|  | Translations, on a pull request or a push to master or 2.** | .github/workflows/translations.yml:4 |  | Github Actions |
|  | Git, no fixup commits, on a pull request | .github/workflows/git.yml:3 |  | Github Actions |
|  | Upload release package, on a created release | .github/workflows/upload-release-package.yml:6 |  | Github Actions |
|  | Auto-merge Dependabot JS, on pull_request_target | .github/workflows/dependabot-automerge-js.yml:2 |  | Github Actions |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| wallabag/wallabag | src/ParamConverter/UsernameFeedTokenConverter.php::apply | app/config/services.yml:189 | before every feed and OPDS route: the user of the name and token |
| wallabag/wallabag | src/Import/ImportCompilerPass.php::process | app/AppKernel.php:132 | when the container is compiled: registers the importers |
| wallabag/wallabag | src/DependencyInjection/Compiler/ArticleReportingUrlPass.php::process | app/AppKernel.php:133 | when the container is compiled: checks the reporting address |
| wallabag/wallabag | src/Doctrine/MigrationFactoryDecorator.php::MigrationFactoryDecorator | app/config/services.yml:126 | when a migration is created |
| wallabag/wallabag | src/Security/Voter/MainVoter.php::MainVoter | src/Security/Voter/MainVoter.php:45 | on the IsGranted of the lists, exports, imports, tags and preferences |
| wallabag/wallabag | src/Security/Voter/AdminVoter.php::AdminVoter | src/Security/Voter/AdminVoter.php:40 | on the IsGranted of the administration pages |
| wallabag/wallabag | src/Security/Voter/EntryVoter.php::EntryVoter | src/Security/Voter/EntryVoter.php:10 | on the IsGranted of one entry |
| wallabag/wallabag | src/Security/Voter/AnnotationVoter.php::AnnotationVoter | src/Security/Voter/AnnotationVoter.php:10 | on the IsGranted of one annotation |
| wallabag/wallabag | src/Security/Voter/TagVoter.php::TagVoter | src/Security/Voter/TagVoter.php:11 | on the IsGranted of one tag |
| wallabag/wallabag | src/Security/Voter/TaggingRuleVoter.php::TaggingRuleVoter | src/Security/Voter/TaggingRuleVoter.php:10 | on the IsGranted of one tagging rule |
| wallabag/wallabag | src/Security/Voter/IgnoreOriginUserRuleVoter.php::IgnoreOriginUserRuleVoter | src/Security/Voter/IgnoreOriginUserRuleVoter.php:10 | on the IsGranted of one user rule |
| wallabag/wallabag | src/Security/Voter/IgnoreOriginInstanceRuleVoter.php::IgnoreOriginInstanceRuleVoter | src/Security/Voter/IgnoreOriginInstanceRuleVoter.php:10 | on the IsGranted of one instance rule |
| wallabag/wallabag | src/Security/Voter/SiteCredentialVoter.php::SiteCredentialVoter | src/Security/Voter/SiteCredentialVoter.php:10 | on the IsGranted of one site credential |
| wallabag/wallabag | src/Security/Voter/UserVoter.php::UserVoter | src/Security/Voter/UserVoter.php:10 | on the IsGranted of one user |

### test

| module | at | runner | suite |
| --- | --- | --- | --- |
| wallabag/wallabag | tests/functional/Controller/AnnotationControllerTest.php | phpunit | functional |
| wallabag/wallabag | tests/functional/Controller/Api/ConfigRestControllerTest.php | phpunit | functional |
| wallabag/wallabag | tests/functional/Controller/Api/DeveloperControllerTest.php | phpunit | functional |
| wallabag/wallabag | tests/functional/Controller/Api/EntryOptionalFieldsTest.php | phpunit | functional |
| wallabag/wallabag | tests/functional/Controller/Api/EntryRestControllerTest.php | phpunit | functional |
| wallabag/wallabag | tests/functional/Controller/Api/SearchRestControllerTest.php | phpunit | functional |
| wallabag/wallabag | tests/functional/Controller/Api/TagRestControllerTest.php | phpunit | functional |
| wallabag/wallabag | tests/functional/Controller/Api/TaggingRuleRestControllerTest.php | phpunit | functional |
| wallabag/wallabag | tests/functional/Controller/Api/UserRestControllerTest.php | phpunit | functional |
| wallabag/wallabag | tests/functional/Controller/Api/WallabagRestControllerTest.php | phpunit | functional |
| wallabag/wallabag | tests/functional/Controller/CaptchaControllerTest.php | phpunit | functional |
| wallabag/wallabag | tests/functional/Controller/CaptchaRegistrationControllerTest.php | phpunit | functional |
| wallabag/wallabag | tests/functional/Controller/CaptchaUserControllerTest.php | phpunit | functional |
| wallabag/wallabag | tests/functional/Controller/ConfigControllerTest.php | phpunit | functional |
| wallabag/wallabag | tests/functional/Controller/EntryControllerTest.php | phpunit | functional |
| wallabag/wallabag | tests/functional/Controller/ExportControllerTest.php | phpunit | functional |
| wallabag/wallabag | tests/functional/Controller/FeedControllerTest.php | phpunit | functional |
| wallabag/wallabag | tests/functional/Controller/IgnoreOriginInstanceRuleControllerTest.php | phpunit | functional |
| wallabag/wallabag | tests/functional/Controller/Import/ChromeControllerTest.php | phpunit | functional |
| wallabag/wallabag | tests/functional/Controller/Import/DeliciousControllerTest.php | phpunit | functional |
| wallabag/wallabag | tests/functional/Controller/Import/ElcuratorControllerTest.php | phpunit | functional |
| wallabag/wallabag | tests/functional/Controller/Import/FirefoxControllerTest.php | phpunit | functional |
| wallabag/wallabag | tests/functional/Controller/Import/ImportControllerTest.php | phpunit | functional |
| wallabag/wallabag | tests/functional/Controller/Import/InstapaperControllerTest.php | phpunit | functional |
| wallabag/wallabag | tests/functional/Controller/Import/OmnivoreControllerTest.php | phpunit | functional |
| wallabag/wallabag | tests/functional/Controller/Import/PinboardControllerTest.php | phpunit | functional |
| wallabag/wallabag | tests/functional/Controller/Import/PocketCsvControllerTest.php | phpunit | functional |
| wallabag/wallabag | tests/functional/Controller/Import/PocketHtmlControllerTest.php | phpunit | functional |
| wallabag/wallabag | tests/functional/Controller/Import/ReadabilityControllerTest.php | phpunit | functional |
| wallabag/wallabag | tests/functional/Controller/Import/ShaarliControllerTest.php | phpunit | functional |
| wallabag/wallabag | tests/functional/Controller/Import/UploadedFileCleanupTest.php | phpunit | functional |
| wallabag/wallabag | tests/functional/Controller/Import/WallabagV1ControllerTest.php | phpunit | functional |
| wallabag/wallabag | tests/functional/Controller/Import/WallabagV2ControllerTest.php | phpunit | functional |
| wallabag/wallabag | tests/functional/Controller/OpdsControllerTest.php | phpunit | functional |
| wallabag/wallabag | tests/functional/Controller/SecurityControllerTest.php | phpunit | functional |
| wallabag/wallabag | tests/functional/Controller/SettingsControllerTest.php | phpunit | functional |
| wallabag/wallabag | tests/functional/Controller/SiteCredentialControllerTest.php | phpunit | functional |
| wallabag/wallabag | tests/functional/Controller/StaticControllerTest.php | phpunit | functional |
| wallabag/wallabag | tests/functional/Controller/TagControllerTest.php | phpunit | functional |
| wallabag/wallabag | tests/functional/Controller/UserControllerTest.php | phpunit | functional |
| wallabag/wallabag | tests/integration/AppKernelDeprecationTest.php | phpunit | integration |
| wallabag/wallabag | tests/integration/Command/CleanDuplicatesCommandTest.php | phpunit | integration |
| wallabag/wallabag | tests/integration/Command/CreateApiClientCommandTest.php | phpunit | integration |
| wallabag/wallabag | tests/integration/Command/ExportCommandTest.php | phpunit | integration |
| wallabag/wallabag | tests/integration/Command/GenerateUrlHashesCommandTest.php | phpunit | integration |
| wallabag/wallabag | tests/integration/Command/Import/ImportCommandTest.php | phpunit | integration |
| wallabag/wallabag | tests/integration/Command/Import/RedisWorkerCommandTest.php | phpunit | integration |
| wallabag/wallabag | tests/integration/Command/Import/UrlCommandTest.php | phpunit | integration |
| wallabag/wallabag | tests/integration/Command/InstallCommandTest.php | phpunit | integration |
| wallabag/wallabag | tests/integration/Command/ListUserCommandTest.php | phpunit | integration |
| wallabag/wallabag | tests/integration/Command/ReloadEntryCommandTest.php | phpunit | integration |
| wallabag/wallabag | tests/integration/Command/ShowUserCommandTest.php | phpunit | integration |
| wallabag/wallabag | tests/integration/Command/TagAllCommandTest.php | phpunit | integration |
| wallabag/wallabag | tests/integration/Command/UpdatePicturesPathCommandTest.php | phpunit | integration |
| wallabag/wallabag | tests/integration/SiteConfig/GrabySiteConfigBuilderTest.php | phpunit | integration |
| wallabag/wallabag | tests/unit/AppKernelLegacyRedisTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/Consumer/AMQPEntryConsumerTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/Consumer/AuthenticationContextTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/Consumer/RedisEntryConsumerTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/DependencyInjection/Compiler/ArticleReportingUrlPassTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/Entity/EntryTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/Event/Listener/AuthenticationFailureListenerTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/Event/Listener/CreateConfigListenerTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/Event/Listener/LocaleListenerTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/Event/Listener/UserLocaleListenerTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/Event/Subscriber/TablePrefixSubscriberTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/Form/DataTransformer/StringToListTransformerTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/Helper/ContentProxyTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/Helper/CryptoProxyTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/Helper/DownloadImagesTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/Helper/RedirectTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/Helper/RuleBasedIgnoreOriginProcessorTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/Helper/RuleBasedTaggerTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/Helper/TagsAssignerTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/HttpClient/AuthenticatorTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/HttpClient/WallabagClientTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/Import/ChromeImportTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/Import/FirefoxImportTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/Import/ImportChainTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/Import/ImportCompilerPassTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/Import/InstapaperImportTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/Import/PocketCsvImportTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/Import/PocketHtmlImportTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/Import/ReadabilityImportTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/Import/ShaarliImportTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/Import/WallabagV1ImportTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/Import/WallabagV2ImportTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/Mailer/AuthCodeMailerTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/ParamConverter/UsernameFeedTokenConverterTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/Security/Voter/AdminVoterTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/Security/Voter/AnnotationVoterTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/Security/Voter/EntryVoterTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/Security/Voter/IgnoreOriginInstanceRuleVoterTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/Security/Voter/IgnoreOriginUserRuleVoterTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/Security/Voter/MainVoterTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/Security/Voter/SiteCredentialVoterTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/Security/Voter/TagVoterTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/Security/Voter/TaggingRuleVoterTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/Security/Voter/UserVoterTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/SiteConfig/ArraySiteConfigBuilderTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/SiteConfig/GrabySiteConfigBuilderTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/SiteConfig/LoginFormAuthenticatorTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/SiteConfig/SiteConfigTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/Tools/UtilsTest.php | phpunit | unit |
| wallabag/wallabag | tests/unit/Twig/WallabagExtensionTest.php | phpunit | unit |

## 10. Routes and their callers

| method | path | from | caller | handler | via | note | built_at | bundle |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GET | / |  | templates/layout.html.twig:50 | src/Controller/EntryController.php::homepageAction |  |  |  |  |
| GET | / |  | templates/Entry/entry.html.twig:22 | src/Controller/EntryController.php::homepageAction |  |  |  |  |
| GET | / |  | templates/Entry/entry.html.twig:55 | src/Controller/EntryController.php::homepageAction |  |  |  |  |
| GET | / |  | templates/Entry/share.html.twig:28 | src/Controller/EntryController.php::homepageAction |  |  |  |  |
| GET | / |  | templates/bundles/FOSUserBundle/Registration/confirmed.html.twig:14 | src/Controller/EntryController.php::homepageAction |  |  |  |  |
| GET | / | wallabag | assets/controllers/shortcuts_controller.js:15 | src/Controller/EntryController.php::homepageAction | Routing.generate |  |  |  |
| POST | /mass |  | templates/Entry/entries.html.twig:57 | src/Controller/EntryController.php::massAction |  |  |  |  |
| GET | /search/{page} |  | templates/Entry/search_form.html.twig:1 | src/Controller/EntryController.php::searchFormAction |  |  |  |  |
| POST | /new-entry |  | templates/Entry/new_form.html.twig:1 | src/Controller/EntryController.php::addEntryFormAction |  |  |  |  |
| GET | /bookmarklet |  | templates/Static/_bookmarklet.html.twig:1 | src/Controller/EntryController.php::addEntryViaBookmarkletAction |  |  |  |  |
| GET | /new |  | templates/layout.html.twig:93 | src/Controller/EntryController.php::addEntryAction |  |  |  |  |
| GET | /new |  | templates/Static/howto.html.twig:26 | src/Controller/EntryController.php::addEntryAction |  |  |  |  |
| GET | /edit/{id} |  | templates/Entry/entry.html.twig:302 | src/Controller/EntryController.php::editEntryAction |  |  |  |  |
| POST | /edit/{id} |  | templates/Entry/edit.html.twig:11 | src/Controller/EntryController.php::editEntryAction | a form that posts to its own page |  |  |  |
| GET | /all/list/{page} |  | templates/layout.html.twig:73 | src/Controller/EntryController.php::showAllAction |  |  |  |  |
| GET | /all/list/{page} |  | templates/Entry/entries.html.twig:159 | src/Controller/EntryController.php::showAllAction |  |  |  |  |
| GET | /all/list/{page} | wallabag | assets/controllers/shortcuts_controller.js:24 | src/Controller/EntryController.php::showAllAction | Routing.generate |  |  |  |
| GET | /unread/list/{page} |  | templates/layout.html.twig:61 | src/Controller/EntryController.php::showUnreadAction |  |  |  |  |
| GET | /unread/list/{page} |  | templates/Static/quickstart.html.twig:43 | src/Controller/EntryController.php::showUnreadAction |  |  |  |  |
| GET | /archive/list/{page} |  | templates/layout.html.twig:67 | src/Controller/EntryController.php::showArchiveAction |  |  |  |  |
| GET | /archive/list/{page} | wallabag | assets/controllers/shortcuts_controller.js:21 | src/Controller/EntryController.php::showArchiveAction | Routing.generate |  |  |  |
| GET | /starred/list/{page} |  | templates/layout.html.twig:64 | src/Controller/EntryController.php::showStarredAction |  |  |  |  |
| GET | /starred/list/{page} | wallabag | assets/controllers/shortcuts_controller.js:18 | src/Controller/EntryController.php::showStarredAction | Routing.generate |  |  |  |
| GET | /untagged/list/{page} |  | templates/Entry/entries.html.twig:166 | src/Controller/EntryController.php::showUntaggedEntriesAction |  |  |  |  |
| GET | /untagged/list/{page} |  | templates/Tag/tags.html.twig:16 | src/Controller/EntryController.php::showUntaggedEntriesAction |  |  |  |  |
| GET | /annotated/list/{page} |  | templates/layout.html.twig:70 | src/Controller/EntryController.php::showWithAnnotationsEntriesAction |  |  |  |  |
| GET | /{type}/random |  | templates/Entry/entries.html.twig:27 | src/Controller/EntryController.php::redirectRandomEntryAction |  |  |  |  |
| GET | /{type}/random |  | templates/Entry/entry.html.twig:257 | src/Controller/EntryController.php::redirectRandomEntryAction |  |  |  |  |
| GET | /view/{id} |  | templates/Entry/Card/_content.html.twig:6 | src/Controller/EntryController.php::viewAction |  |  |  |  |
| GET | /view/{id} |  | templates/Entry/_card_full_image.html.twig:11 | src/Controller/EntryController.php::viewAction |  |  |  |  |
| GET | /view/{id} |  | templates/Entry/_card_list.html.twig:7 | src/Controller/EntryController.php::viewAction |  |  |  |  |
| GET | /view/{id} |  | templates/Entry/_card_preview.html.twig:13 | src/Controller/EntryController.php::viewAction |  |  |  |  |
| GET | /view/{id} |  | templates/Entry/_card_preview.html.twig:28 | src/Controller/EntryController.php::viewAction |  |  |  |  |
| GET | /view/{id} |  | templates/Entry/entries.xml.twig:36 | src/Controller/EntryController.php::viewAction |  |  |  |  |
| POST | /reload/{id} |  | templates/Entry/entry.html.twig:72 | src/Controller/EntryController.php::reloadAction |  |  |  |  |
| POST | /archive/{id} |  | templates/Entry/entry.html.twig:30 | src/Controller/EntryController.php::toggleArchiveAction |  |  |  |  |
| POST | /archive/{id} |  | templates/Entry/entry.html.twig:91 | src/Controller/EntryController.php::toggleArchiveAction |  |  |  |  |
| POST | /archive/{id} |  | templates/Entry/entry.html.twig:380 | src/Controller/EntryController.php::toggleArchiveAction |  |  |  |  |
| POST | /archive/{id} |  | templates/Entry/_card_actions.html.twig:20 | src/Controller/EntryController.php::toggleArchiveAction |  |  |  |  |
| POST | /archive/{id} |  | templates/Entry/_card_list.html.twig:25 | src/Controller/EntryController.php::toggleArchiveAction |  |  |  |  |
| POST | /star/{id} |  | templates/Entry/entry.html.twig:41 | src/Controller/EntryController.php::toggleStarAction |  |  |  |  |
| POST | /star/{id} |  | templates/Entry/entry.html.twig:105 | src/Controller/EntryController.php::toggleStarAction |  |  |  |  |
| POST | /star/{id} |  | templates/Entry/entry.html.twig:391 | src/Controller/EntryController.php::toggleStarAction |  |  |  |  |
| POST | /star/{id} |  | templates/Entry/_card_actions.html.twig:31 | src/Controller/EntryController.php::toggleStarAction |  |  |  |  |
| POST | /star/{id} |  | templates/Entry/_card_list.html.twig:34 | src/Controller/EntryController.php::toggleStarAction |  |  |  |  |
| POST | /delete/{id} |  | templates/Entry/entry.html.twig:119 | src/Controller/EntryController.php::deleteEntryAction |  |  |  |  |
| POST | /delete/{id} |  | templates/Entry/entry.html.twig:402 | src/Controller/EntryController.php::deleteEntryAction |  |  |  |  |
| POST | /delete/{id} |  | templates/Entry/_card_actions.html.twig:42 | src/Controller/EntryController.php::deleteEntryAction |  |  |  |  |
| POST | /delete/{id} |  | templates/Entry/_card_list.html.twig:43 | src/Controller/EntryController.php::deleteEntryAction |  |  |  |  |
| POST | /share/{id} |  | templates/Entry/entry.html.twig:176 | src/Controller/EntryController.php::shareAction |  |  |  |  |
| POST | /share/delete/{id} |  | templates/Entry/entry.html.twig:187 | src/Controller/EntryController.php::deleteShareAction |  |  |  |  |
| GET | /share/{uid} |  | src/Controller/EntryController.php:568 | src/Controller/EntryController.php::shareEntryAction | redirect |  |  |  |
| GET | /domain/{id}/{page} |  | templates/Entry/_card_actions.html.twig:15 | src/Controller/EntryController.php::getSameDomainEntries |  |  |  |  |
| GET | /domain/{id}/{page} |  | templates/Entry/_card_list.html.twig:22 | src/Controller/EntryController.php::getSameDomainEntries |  |  |  |  |
| GET | /export/{entry}.{format} |  | templates/Entry/entry.html.twig:272 | src/Controller/ExportController.php::downloadEntryAction |  | epub |  |  |
| GET | /export/{entry}.{format} |  | templates/Entry/entry.html.twig:273 | src/Controller/ExportController.php::downloadEntryAction |  | pdf |  |  |
| GET | /export/{entry}.{format} |  | templates/Entry/entry.html.twig:274 | src/Controller/ExportController.php::downloadEntryAction |  | csv |  |  |
| GET | /export/{entry}.{format} |  | templates/Entry/entry.html.twig:275 | src/Controller/ExportController.php::downloadEntryAction |  | json |  |  |
| GET | /export/{entry}.{format} |  | templates/Entry/entry.html.twig:276 | src/Controller/ExportController.php::downloadEntryAction |  | txt |  |  |
| GET | /export/{entry}.{format} |  | templates/Entry/entry.html.twig:277 | src/Controller/ExportController.php::downloadEntryAction |  | xml |  |  |
| GET | /export/{entry}.{format} |  | templates/Entry/entry.html.twig:278 | src/Controller/ExportController.php::downloadEntryAction |  | md |  |  |
| GET | /export/{category}.{format} |  | templates/Entry/entries.html.twig:145 | src/Controller/ExportController.php::downloadEntriesAction |  | epub |  |  |
| GET | /export/{category}.{format} |  | templates/Entry/entries.html.twig:146 | src/Controller/ExportController.php::downloadEntriesAction |  | pdf |  |  |
| GET | /export/{category}.{format} |  | templates/Entry/entries.html.twig:147 | src/Controller/ExportController.php::downloadEntriesAction |  | json |  |  |
| GET | /export/{category}.{format} |  | templates/Entry/entries.html.twig:148 | src/Controller/ExportController.php::downloadEntriesAction |  | csv |  |  |
| GET | /export/{category}.{format} |  | templates/Entry/entries.html.twig:149 | src/Controller/ExportController.php::downloadEntriesAction |  | txt |  |  |
| GET | /export/{category}.{format} |  | templates/Entry/entries.html.twig:150 | src/Controller/ExportController.php::downloadEntriesAction |  | xml |  |  |
| GET | /export/{category}.{format} |  | templates/Entry/entries.html.twig:151 | src/Controller/ExportController.php::downloadEntriesAction |  | md |  |  |
| POST | /new-tag/{entry} |  | templates/Tag/new_form.html.twig:1 | src/Controller/TagController.php::addTagFormAction |  |  |  |  |
| POST | /remove-tag/{entry}/{tag} |  | templates/Entry/_tags.html.twig:8 | src/Controller/TagController.php::removeTagFromEntry |  |  |  |  |
| GET | /tag/list |  | templates/layout.html.twig:78 | src/Controller/TagController.php::showTagAction |  |  |  |  |
| GET | /tag/list | wallabag | assets/controllers/shortcuts_controller.js:27 | src/Controller/TagController.php::showTagAction | Routing.generate |  |  |  |
| GET | /tag/list/{slug}/{page} |  | templates/Entry/_card_full_image.html.twig:6 | src/Controller/TagController.php::showEntriesForTagAction |  |  |  |  |
| GET | /tag/list/{slug}/{page} |  | templates/Entry/_card_preview.html.twig:7 | src/Controller/TagController.php::showEntriesForTagAction |  |  |  |  |
| GET | /tag/list/{slug}/{page} |  | templates/Entry/_card_preview.html.twig:40 | src/Controller/TagController.php::showEntriesForTagAction |  |  |  |  |
| GET | /tag/list/{slug}/{page} |  | templates/Entry/_tags.html.twig:5 | src/Controller/TagController.php::showEntriesForTagAction |  |  |  |  |
| GET | /tag/list/{slug}/{page} |  | templates/Entry/entries.xml.twig:10 | src/Controller/TagController.php::showEntriesForTagAction |  |  |  |  |
| GET | /tag/list/{slug}/{page} |  | templates/Tag/tags.html.twig:23 | src/Controller/TagController.php::showEntriesForTagAction |  |  |  |  |
| POST | /tag/rename/{slug} |  | templates/Tag/tags.html.twig:27 | src/Controller/TagController.php::renameTagAction |  |  |  |  |
| POST | /tag/search/{filter} |  | templates/Entry/entries.html.twig:80 | src/Controller/TagController.php::tagThisSearchAction |  |  |  |  |
| POST | /tag/delete/{slug} |  | templates/Tag/tags.html.twig:37 | src/Controller/TagController.php::removeTagAction |  |  |  |  |
| GET | /annotations/{entry}.{_format} | wallabag | assets/controllers/annotations_controller.js:31 | src/Controller/AnnotationController.php::getAnnotationsAction |  |  | templates/Entry/entry.html.twig:368 |  |
| POST | /annotations/{entry}.{_format} | wallabag | assets/controllers/annotations_controller.js:28 | src/Controller/AnnotationController.php::postAnnotationAction |  |  | templates/Entry/entry.html.twig:365 |  |
| PUT | /annotations/{annotation}.{_format} | wallabag | assets/controllers/annotations_controller.js:29 | src/Controller/AnnotationController.php::putAnnotationAction |  |  | templates/Entry/entry.html.twig:366 |  |
| DELETE | /annotations/{annotation}.{_format} | wallabag | assets/controllers/annotations_controller.js:30 | src/Controller/AnnotationController.php::deleteAnnotationAction |  |  | templates/Entry/entry.html.twig:367 |  |
| GET | /config |  | templates/layout.html.twig:111 | src/Controller/ConfigController.php::indexAction |  |  |  |  |
| GET | /config |  | templates/Static/quickstart.html.twig:24 | src/Controller/ConfigController.php::indexAction |  |  |  |  |
| GET | /config |  | templates/Static/quickstart.html.twig:25 | src/Controller/ConfigController.php::indexAction |  |  |  |  |
| GET | /config |  | templates/Static/quickstart.html.twig:26 | src/Controller/ConfigController.php::indexAction |  |  |  |  |
| GET | /config | wallabag | assets/controllers/shortcuts_controller.js:30 | src/Controller/ConfigController.php::indexAction | Routing.generate |  |  |  |
| POST | /config |  | templates/Config/index.html.twig:25 | src/Controller/ConfigController.php::indexAction |  |  | src/Controller/ConfigController.php:68 |  |
| POST | /config |  | templates/Config/index.html.twig:240 | src/Controller/ConfigController.php::indexAction |  |  | src/Controller/ConfigController.php:122 |  |
| POST | /config |  | templates/Config/index.html.twig:257 | src/Controller/ConfigController.php::indexAction |  |  | src/Controller/ConfigController.php:105 |  |
| POST | /config |  | templates/Config/index.html.twig:350 | src/Controller/ConfigController.php::indexAction |  |  | src/Controller/ConfigController.php:87 |  |
| POST | /config |  | templates/Config/index.html.twig:423 | src/Controller/ConfigController.php::indexAction |  |  | src/Controller/ConfigController.php:151 |  |
| POST | /config |  | templates/Config/index.html.twig:453 | src/Controller/ConfigController.php::indexAction |  |  | src/Controller/ConfigController.php:168 |  |
| POST | /config |  | templates/Config/index.html.twig:601 | src/Controller/ConfigController.php::indexAction |  |  | src/Controller/ConfigController.php:215 |  |
| POST | /generate-token |  | templates/Config/index.html.twig:203 | src/Controller/ConfigController.php::generateTokenAction |  |  |  |  |
| POST | /generate-token |  | templates/Config/index.html.twig:216 | src/Controller/ConfigController.php::generateTokenAction |  |  |  |  |
| POST | /revoke-token |  | templates/Config/index.html.twig:209 | src/Controller/ConfigController.php::revokeTokenAction |  |  |  |  |
| POST | /config/otp/email |  | templates/Config/index.html.twig:312 | src/Controller/ConfigController.php::otpEmailAction |  |  |  |  |
| POST | /config/otp/email/disable |  | templates/Config/index.html.twig:318 | src/Controller/ConfigController.php::disableOtpEmailAction |  |  |  |  |
| POST | /config/otp/app |  | templates/Config/index.html.twig:330 | src/Controller/ConfigController.php::otpAppAction |  |  |  |  |
| POST | /config/otp/app |  | src/Controller/ConfigController.php:425 | src/Controller/ConfigController.php::otpAppAction | redirect 307 after a wrong code |  |  |  |
| POST | /config/otp/app/disable |  | templates/Config/index.html.twig:336 | src/Controller/ConfigController.php::disableOtpAppAction |  |  |  |  |
| POST | /config/otp/app/check |  | templates/Config/otp_app.html.twig:39 | src/Controller/ConfigController.php::otpAppCheckAction |  |  |  |  |
| GET | /tagging-rule/edit/{taggingRule} |  | templates/Config/index.html.twig:400 | src/Controller/ConfigController.php::editTaggingRuleAction |  |  |  |  |
| POST | /tagging-rule/delete/{taggingRule} |  | templates/Config/index.html.twig:403 | src/Controller/ConfigController.php::deleteTaggingRuleAction |  |  |  |  |
| GET | /tagging-rule/export |  | templates/Config/index.html.twig:482 | src/Controller/ConfigController.php::exportTaggingRulesAction |  |  |  |  |
| GET | /ignore-origin-user-rule/edit/{ignoreOriginUserRule} |  | templates/Config/index.html.twig:584 | src/Controller/ConfigController.php::editIgnoreOriginRuleAction |  |  |  |  |
| POST | /ignore-origin-user-rule/delete/{ignoreOriginUserRule} |  | templates/Config/index.html.twig:587 | src/Controller/ConfigController.php::deleteIgnoreOriginRuleAction |  |  |  |  |
| POST | /reset/{type} |  | templates/Config/index.html.twig:668 | src/Controller/ConfigController.php::resetAction |  | tagging_rules |  |  |
| POST | /reset/{type} |  | templates/Config/index.html.twig:676 | src/Controller/ConfigController.php::resetAction |  | annotations |  |  |
| POST | /reset/{type} |  | templates/Config/index.html.twig:683 | src/Controller/ConfigController.php::resetAction |  | tags |  |  |
| POST | /reset/{type} |  | templates/Config/index.html.twig:690 | src/Controller/ConfigController.php::resetAction |  | archived |  |  |
| POST | /reset/{type} |  | templates/Config/index.html.twig:697 | src/Controller/ConfigController.php::resetAction |  | entries |  |  |
| POST | /account/delete |  | templates/Config/index.html.twig:711 | src/Controller/ConfigController.php::deleteAccountAction |  |  |  |  |
| POST | /config/view-mode |  | templates/Entry/entries.html.twig:64 | src/Controller/ConfigController.php::changeViewModeAction |  |  |  |  |
| POST | /locale/{language} |  | templates/bundles/FOSUserBundle/layout.html.twig:19 | src/Controller/ConfigController.php::setLocaleAction |  |  |  |  |
| POST | /locale/{language} |  | templates/bundles/FOSUserBundle/layout.html.twig:25 | src/Controller/ConfigController.php::setLocaleAction |  |  |  |  |
| POST | /locale/{language} |  | templates/bundles/FOSUserBundle/layout.html.twig:31 | src/Controller/ConfigController.php::setLocaleAction |  |  |  |  |
| GET | /feed/{username}/{token}/unread/{page} |  | templates/Config/index.html.twig:230 | src/Controller/FeedController.php::showUnreadFeedAction |  |  |  |  |
| GET | /feed/{username}/{token}/starred/{page} |  | templates/Config/index.html.twig:231 | src/Controller/FeedController.php::showStarredFeedAction |  |  |  |  |
| GET | /feed/{username}/{token}/archive/{page} |  | templates/Config/index.html.twig:232 | src/Controller/FeedController.php::showArchiveFeedAction |  |  |  |  |
| GET | /feed/{username}/{token}/all/{page} |  | templates/Config/index.html.twig:233 | src/Controller/FeedController.php::showAllFeedAction |  |  |  |  |
| GET | /feed/{username}/{token}/unread/{page} |  | app/config/routing.yml:45 | src/Controller/FeedController.php::showUnreadFeedAction | permanent redirect |  |  |  |
| GET | /feed/{username}/{token}/archive/{page} |  | app/config/routing.yml:53 | src/Controller/FeedController.php::showArchiveFeedAction | permanent redirect |  |  |  |
| GET | /feed/{username}/{token}/starred/{page} |  | app/config/routing.yml:61 | src/Controller/FeedController.php::showStarredFeedAction | permanent redirect |  |  |  |
| GET | /feed/{username}/{token}/all/{page} |  | app/config/routing.yml:69 | src/Controller/FeedController.php::showAllFeedAction | permanent redirect |  |  |  |
| GET | /feed/{username}/{token}/tags/{slug}/{page} |  | app/config/routing.yml:77 | src/Controller/FeedController.php::showTagsFeedAction | permanent redirect |  |  |  |
| GET | /feed/{username}/{token}/tags/{slug}/{page} |  | templates/Entry/entries.html.twig:9 | src/Controller/FeedController.php::showTagsFeedAction |  |  |  |  |
| GET | /feed/{username}/{token}/tags/{slug}/{page} |  | templates/Tag/tags.html.twig:46 | src/Controller/FeedController.php::showTagsFeedAction |  |  |  |  |
| GET | /opds/{username}/{token} |  | templates/Config/index.html.twig:234 | src/Controller/OpdsController.php::rootAction |  |  |  |  |
| GET | /opds/{username}/{token} |  | templates/Opds/acquisition.xml.twig:8 | src/Controller/OpdsController.php::rootAction |  |  |  |  |
| GET | /opds/{username}/{token}/{type}/{page} |  | templates/Opds/navigation.xml.twig:32 | src/Controller/OpdsController.php::shelfAction |  |  | src/Controller/OpdsController.php:58 |  |
| GET | /opds/{username}/{token}/digest.epub |  | templates/Opds/navigation.xml.twig:21 | src/Controller/OpdsController.php::digestAction |  |  | src/Controller/OpdsController.php:66 |  |
| GET | /opds/{username}/{token}/entries/{id}.epub |  | templates/Opds/acquisition.xml.twig:43 | src/Controller/OpdsController.php::entryExportAction |  |  |  |  |
| GET | /ignore-origin-instance-rules |  | templates/layout.html.twig:131 | src/Controller/IgnoreOriginInstanceRuleController.php::indexAction |  |  |  |  |
| GET | /ignore-origin-instance-rules |  | templates/IgnoreOriginInstanceRule/new.html.twig:29 | src/Controller/IgnoreOriginInstanceRuleController.php::indexAction |  |  |  |  |
| GET | /ignore-origin-instance-rules |  | templates/IgnoreOriginInstanceRule/edit.html.twig:38 | src/Controller/IgnoreOriginInstanceRuleController.php::indexAction |  |  |  |  |
| GET | /ignore-origin-instance-rules/new |  | templates/IgnoreOriginInstanceRule/index.html.twig:37 | src/Controller/IgnoreOriginInstanceRuleController.php::newAction |  |  |  |  |
| POST | /ignore-origin-instance-rules/new |  | templates/IgnoreOriginInstanceRule/new.html.twig:15 | src/Controller/IgnoreOriginInstanceRuleController.php::newAction | a form that posts to its own page |  |  |  |
| GET | /ignore-origin-instance-rules/{id}/edit |  | templates/IgnoreOriginInstanceRule/index.html.twig:27 | src/Controller/IgnoreOriginInstanceRuleController.php::editAction |  |  |  |  |
| POST | /ignore-origin-instance-rules/{id}/edit |  | templates/IgnoreOriginInstanceRule/edit.html.twig:15 | src/Controller/IgnoreOriginInstanceRuleController.php::editAction | a form that posts to its own page |  |  |  |
| DELETE | /ignore-origin-instance-rules/{id} |  | templates/IgnoreOriginInstanceRule/edit.html.twig:33 | src/Controller/IgnoreOriginInstanceRuleController.php::deleteAction |  |  | src/Controller/IgnoreOriginInstanceRuleController.php:142 |  |
| GET | /site-credentials |  | templates/layout.html.twig:118 | src/Controller/SiteCredentialController.php::indexAction |  |  |  |  |
| GET | /site-credentials |  | templates/SiteCredential/new.html.twig:45 | src/Controller/SiteCredentialController.php::indexAction |  |  |  |  |
| GET | /site-credentials |  | templates/SiteCredential/edit.html.twig:54 | src/Controller/SiteCredentialController.php::indexAction |  |  |  |  |
| GET | /site-credentials/new |  | templates/SiteCredential/index.html.twig:37 | src/Controller/SiteCredentialController.php::newAction |  |  |  |  |
| POST | /site-credentials/new |  | templates/SiteCredential/new.html.twig:15 | src/Controller/SiteCredentialController.php::newAction | a form that posts to its own page |  |  |  |
| GET | /site-credentials/{id}/edit |  | templates/SiteCredential/index.html.twig:27 | src/Controller/SiteCredentialController.php::editAction |  |  |  |  |
| POST | /site-credentials/{id}/edit |  | templates/SiteCredential/edit.html.twig:15 | src/Controller/SiteCredentialController.php::editAction | a form that posts to its own page |  |  |  |
| DELETE | /site-credentials/{id} |  | templates/SiteCredential/edit.html.twig:49 | src/Controller/SiteCredentialController.php::deleteAction |  |  | src/Controller/SiteCredentialController.php:171 |  |
| GET | /howto |  | templates/layout.html.twig:155 | src/Controller/StaticController.php::howtoAction |  |  |  |  |
| GET | /howto | wallabag | assets/controllers/shortcuts_controller.js:39 | src/Controller/StaticController.php::howtoAction | Routing.generate |  |  |  |
| GET | /about |  | templates/layout.html.twig:185 | src/Controller/StaticController.php::aboutAction |  |  |  |  |
| GET | /quickstart |  | templates/layout.html.twig:156 | src/Controller/StaticController.php::quickstartAction |  |  |  |  |
| GET | /quickstart |  | src/Controller/EntryController.php:311 | src/Controller/StaticController.php::quickstartAction | redirect of a user with no entry |  |  |  |
| GET | /users/list/{page} |  | templates/layout.html.twig:125 | src/Controller/UserController.php::searchFormAction |  |  |  |  |
| GET | /users/list/{page} |  | templates/User/index.html.twig:20 | src/Controller/UserController.php::searchFormAction |  |  |  |  |
| GET | /users/list/{page} |  | templates/User/new.html.twig:63 | src/Controller/UserController.php::searchFormAction |  |  |  |  |
| GET | /users/list/{page} |  | templates/User/edit.html.twig:80 | src/Controller/UserController.php::searchFormAction |  |  |  |  |
| GET | /users/new |  | templates/User/index.html.twig:64 | src/Controller/UserController.php::newAction |  |  |  |  |
| POST | /users/new |  | templates/User/new.html.twig:15 | src/Controller/UserController.php::newAction | a form that posts to its own page |  |  |  |
| GET | /users/{id}/edit |  | templates/User/index.html.twig:54 | src/Controller/UserController.php::editAction |  |  |  |  |
| POST | /users/{id}/edit |  | templates/User/edit.html.twig:15 | src/Controller/UserController.php::editAction | a form that posts to its own page |  |  |  |
| DELETE | /users/{id} |  | templates/User/edit.html.twig:73 | src/Controller/UserController.php::deleteAction |  |  | src/Controller/UserController.php:190 |  |
| GET | /developer |  | templates/layout.html.twig:113 | src/Controller/Api/DeveloperController.php::indexAction |  |  |  |  |
| GET | /developer |  | templates/Developer/client.html.twig:27 | src/Controller/Api/DeveloperController.php::indexAction |  |  |  |  |
| GET | /developer |  | templates/Developer/client_parameters.html.twig:35 | src/Controller/Api/DeveloperController.php::indexAction |  |  |  |  |
| GET | /developer |  | templates/Developer/howto_app.html.twig:50 | src/Controller/Api/DeveloperController.php::indexAction |  |  |  |  |
| GET | /developer |  | templates/Static/quickstart.html.twig:77 | src/Controller/Api/DeveloperController.php::indexAction |  |  |  |  |
| GET | /developer | wallabag | assets/controllers/shortcuts_controller.js:36 | src/Controller/Api/DeveloperController.php::indexAction | Routing.generate |  |  |  |
| GET | /developer/client/create |  | templates/Developer/index.html.twig:23 | src/Controller/Api/DeveloperController.php::createClientAction |  |  |  |  |
| GET | /developer/client/create |  | templates/Developer/howto_app.html.twig:13 | src/Controller/Api/DeveloperController.php::createClientAction |  |  |  |  |
| POST | /developer/client/create |  | templates/Developer/client.html.twig:12 | src/Controller/Api/DeveloperController.php::createClientAction | a form that posts to its own page |  |  |  |
| POST | /developer/client/delete/{id} |  | templates/Developer/index.html.twig:60 | src/Controller/Api/DeveloperController.php::deleteClientAction |  |  |  |  |
| GET | /developer/howto/first-app |  | templates/Developer/index.html.twig:16 | src/Controller/Api/DeveloperController.php::howtoFirstAppAction |  |  |  |  |
| GET | /developer/howto/first-app |  | templates/Developer/client_parameters.html.twig:36 | src/Controller/Api/DeveloperController.php::howtoFirstAppAction |  |  |  |  |
| GET | /import/ |  | templates/layout.html.twig:115 | src/Controller/Import/ImportController.php::importAction |  |  |  |  |
| GET | /import/ |  | templates/Static/quickstart.html.twig:62 | src/Controller/Import/ImportController.php::importAction |  |  |  |  |
| GET | /import/ | wallabag | assets/controllers/shortcuts_controller.js:33 | src/Controller/Import/ImportController.php::importAction | Routing.generate |  |  |  |
| GET | /import/chrome |  | templates/Import/index.html.twig:26 | src/Controller/Import/ChromeController.php::indexAction |  |  | src/Import/ChromeImport.php:16 |  |
| GET | /import/delicious |  | templates/Import/index.html.twig:26 | src/Controller/Import/DeliciousController.php::indexAction |  |  | src/Import/DeliciousImport.php:18 |  |
| GET | /import/elcurator |  | templates/Import/index.html.twig:26 | src/Controller/Import/ElcuratorController.php::indexAction |  |  | src/Import/ElcuratorImport.php:14 |  |
| GET | /import/firefox |  | templates/Import/index.html.twig:26 | src/Controller/Import/FirefoxController.php::indexAction |  |  | src/Import/FirefoxImport.php:16 |  |
| GET | /import/instapaper |  | templates/Import/index.html.twig:26 | src/Controller/Import/InstapaperController.php::indexAction |  |  | src/Import/InstapaperImport.php:18 |  |
| GET | /import/omnivore |  | templates/Import/index.html.twig:26 | src/Controller/Import/OmnivoreController.php::indexAction |  |  | src/Import/OmnivoreImport.php:18 |  |
| GET | /import/pinboard |  | templates/Import/index.html.twig:26 | src/Controller/Import/PinboardController.php::indexAction |  |  | src/Import/PinboardImport.php:18 |  |
| GET | /import/pocket_csv |  | templates/Import/index.html.twig:26 | src/Controller/Import/PocketCsvController.php::indexAction |  |  | src/Import/PocketCsvImport.php:18 |  |
| GET | /import/pocket_html |  | templates/Import/index.html.twig:26 | src/Controller/Import/PocketHtmlController.php::indexAction |  |  | src/Import/PocketHtmlImport.php:18 |  |
| GET | /import/readability |  | templates/Import/index.html.twig:26 | src/Controller/Import/ReadabilityController.php::indexAction |  |  | src/Import/ReadabilityImport.php:18 |  |
| GET | /import/shaarli |  | templates/Import/index.html.twig:26 | src/Controller/Import/ShaarliController.php::indexAction |  |  | src/Import/ShaarliImport.php:16 |  |
| GET | /import/wallabag-v1 |  | templates/Import/index.html.twig:26 | src/Controller/Import/WallabagV1Controller.php::indexAction |  |  | src/Import/WallabagV1Import.php:32 |  |
| GET | /import/wallabag-v2 |  | templates/Import/index.html.twig:26 | src/Controller/Import/WallabagV2Controller.php::indexAction |  |  | src/Import/WallabagV2Import.php:14 |  |
| GET | /import/pocket_csv |  | templates/Static/quickstart.html.twig:59 | src/Controller/Import/PocketCsvController.php::indexAction |  |  |  |  |
| GET | /import/readability |  | templates/Static/quickstart.html.twig:60 | src/Controller/Import/ReadabilityController.php::indexAction |  |  |  |  |
| GET | /import/instapaper |  | templates/Static/quickstart.html.twig:61 | src/Controller/Import/InstapaperController.php::indexAction |  |  |  |  |
| POST | /import/chrome |  | templates/Import/Chrome/index.html.twig:16 | src/Controller/Import/ChromeController.php::indexAction | a form that posts to its own page |  |  |  |
| POST | /import/delicious |  | templates/Import/Delicious/index.html.twig:16 | src/Controller/Import/DeliciousController.php::indexAction | a form that posts to its own page |  |  |  |
| POST | /import/elcurator |  | templates/Import/Elcurator/index.html.twig:16 | src/Controller/Import/ElcuratorController.php::indexAction | a form that posts to its own page |  |  |  |
| POST | /import/firefox |  | templates/Import/Firefox/index.html.twig:16 | src/Controller/Import/FirefoxController.php::indexAction | a form that posts to its own page |  |  |  |
| POST | /import/instapaper |  | templates/Import/Instapaper/index.html.twig:16 | src/Controller/Import/InstapaperController.php::indexAction | a form that posts to its own page |  |  |  |
| POST | /import/omnivore |  | templates/Import/Omnivore/index.html.twig:16 | src/Controller/Import/OmnivoreController.php::indexAction | a form that posts to its own page |  |  |  |
| POST | /import/pinboard |  | templates/Import/Pinboard/index.html.twig:16 | src/Controller/Import/PinboardController.php::indexAction | a form that posts to its own page |  |  |  |
| POST | /import/pocket_csv |  | templates/Import/PocketCsv/index.html.twig:16 | src/Controller/Import/PocketCsvController.php::indexAction | a form that posts to its own page |  |  |  |
| POST | /import/pocket_html |  | templates/Import/PocketHtml/index.html.twig:16 | src/Controller/Import/PocketHtmlController.php::indexAction | a form that posts to its own page |  |  |  |
| POST | /import/readability |  | templates/Import/Readability/index.html.twig:16 | src/Controller/Import/ReadabilityController.php::indexAction | a form that posts to its own page |  |  |  |
| POST | /import/shaarli |  | templates/Import/Shaarli/index.html.twig:16 | src/Controller/Import/ShaarliController.php::indexAction | a form that posts to its own page |  |  |  |
| POST | /import/wallabag-v1 |  | templates/Import/WallabagV1/index.html.twig:16 | src/Controller/Import/WallabagV1Controller.php::indexAction | a form that posts to its own page |  |  |  |
| POST | /import/wallabag-v2 |  | templates/Import/WallabagV1/index.html.twig:16 | src/Controller/Import/WallabagV2Controller.php::indexAction | a form that posts to its own page; templates/Import/WallabagV2/index.html.twig extends this template |  |  |  |
| GET | /settings |  | templates/layout.html.twig:128 |  |  |  |  | CraueConfigBundle |
| POST | /settings |  | templates/bundles/CraueConfigBundle/Settings/modify.html.twig:9 |  | a form that posts to its own page |  |  | CraueConfigBundle |
| POST | /2fa_check |  | templates/Authentication/form.html.twig:5 |  |  |  |  | SchebTwoFactorBundle |
| GET | /logout |  | templates/Authentication/form.html.twig:34 |  |  |  |  | FOSUserBundle |
| GET | /logout |  | templates/layout.html.twig:158 |  |  |  |  | FOSUserBundle |
| GET | /logout | wallabag | assets/controllers/shortcuts_controller.js:42 |  | Routing.generate |  |  | FOSUserBundle |
| POST | /login_check |  | templates/bundles/FOSUserBundle/Security/login.html.twig:4 |  |  |  |  | FOSUserBundle |
| GET | /register/ |  | templates/bundles/FOSUserBundle/Security/login.html.twig:39 |  |  |  |  | FOSUserBundle |
| GET | /resetting/request |  | templates/bundles/FOSUserBundle/Security/login.html.twig:47 |  |  |  |  | FOSUserBundle |
| POST | /register/ |  | templates/bundles/FOSUserBundle/Registration/register_content.html.twig:3 |  |  |  |  | FOSUserBundle |
| GET | /login |  | templates/bundles/FOSUserBundle/Registration/register_content.html.twig:46 |  |  |  |  | FOSUserBundle |
| POST | /resetting/send-email |  | templates/bundles/FOSUserBundle/Resetting/request_content.html.twig:3 |  |  |  |  | FOSUserBundle |
| GET | /login |  | templates/bundles/FOSUserBundle/Resetting/request_content.html.twig:23 |  |  |  |  | FOSUserBundle |
| POST | /resetting/reset/{token} |  | templates/bundles/FOSUserBundle/Resetting/reset_content.html.twig:3 |  |  |  |  | FOSUserBundle |
| POST | /profile/change-password |  | templates/bundles/FOSUserBundle/ChangePassword/changePassword_content.html.twig:3 |  |  |  |  | FOSUserBundle |
| GET | /login |  | src/Event/Listener/RegistrationListener.php:35 |  | redirect when registration is off |  |  | FOSUserBundle |
| GET | /login |  | src/Controller/ConfigController.php:633 |  | redirect after the account is deleted |  |  | FOSUserBundle |
| GET | /api/doc/ |  | templates/Developer/index.html.twig:18 |  |  |  |  | NelmioApiDocBundle |
| GET | /api/doc/ |  | templates/Developer/howto_app.html.twig:49 |  |  |  |  | NelmioApiDocBundle |
| GET | /js/routing.{_format} |  | templates/base.html.twig:44 |  |  |  |  | FOSJsRoutingBundle |

## 11. Calls to external services

| method | to | what | caller | through |
| --- | --- | --- | --- | --- |
| GET | Article web site | the page of an entry, through Graby | src/Helper/ContentProxy.php:54 | src/HttpClient/WallabagClient.php:33 |
|  | Article web site | any request of Graby, restricted access off | src/HttpClient/WallabagClient.php:33 |  |
|  | Article web site | the page with the cookies of the site session | src/HttpClient/WallabagClient.php:46 |  |
|  | Article web site | the page again after a requested login | src/HttpClient/WallabagClient.php:58 |  |
| POST | Article web site | the login form of the site, with the stored credential | src/SiteConfig/LoginFormAuthenticator.php:34 |  |
| GET | Article web site | one image of the entry | src/Helper/DownloadImages.php:131 |  |
|  | SMTP server | the sign-in code | src/Mailer/AuthCodeMailer.php:61 |  |
|  | SMTP server | registration confirmation and password reset, sent by FOSUserBundle | app/config/config.yml:212 |  |
|  | Sentry | errors of a production instance, sent by the bundle | app/config/config_prod.yml:24 |  |
|  | Matomo | tracking script, from the browser | templates/base.html.twig:71 |  |
|  | Have I Been Pwned | check of a new password, by Symfony's validator | src/Form/Type/CompromisedPasswordExtension.php:18 |  |
|  | Redis | push of one entry to import | src/Redis/Producer.php:32 |  |
|  | Redis | loop of the worker | src/Command/Import/RedisWorkerCommand.php:50 |  |
|  | Redis | LLEN of the 13 queues | src/Controller/Import/ImportController.php:68 |  |
|  | RabbitMQ | publish of one entry to import (Redis when that producer is set) | src/Import/AbstractImport.php:215 |  |
|  | RabbitMQ | publish of one bookmark of a browser (Redis when that producer is set) | src/Import/BrowserImport.php:202 |  |
|  | RabbitMQ | publish of one bookmark of an HTML file (Redis when that producer is set) | src/Import/HtmlImport.php:176 |  |
|  | RabbitMQ | basic_get, to count the messages | src/Consumer/RabbitMQConsumerTotalProxy.php:87 |  |
|  | X | link to the share page, from the browser | templates/Entry/entry.html.twig:199 |  |
|  | Shaarli | link to the new post page, from the browser | templates/Entry/entry.html.twig:206 |  |
|  | Diaspora | link to the bookmarklet page, from the browser | templates/Entry/entry.html.twig:213 |  |
|  | Unmark | link to the new mark page, from the browser | templates/Entry/entry.html.twig:220 |  |
|  | linkding | link to the new bookmark page, from the browser | templates/Entry/entry.html.twig:227 |  |
|  | GitHub | git clone of the tag | scripts/release.sh:12 |  |
|  | GitHub | git fetch | scripts/update.sh:47 |  |
|  | Codecov | bundle analysis, when the upload token is set | webpack.config.js:35 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | note |
| --- | --- | --- | --- | --- | --- | --- |
| database/entry | relational table (prefix WALLABAG_TABLE_PREFIX) | src/Entity/Entry.php:25 | entità | src/Controller/EntryController.php::addEntryFormAction, src/Controller/EntryController.php::addEntryViaBookmarkletAction, src/Controller/EntryController.php::editEntryAction, src/Controller/EntryController.php::massAction, src/Controller/EntryController.php::reloadAction, src/Controller/EntryController.php::toggleArchiveAction, src/Controller/EntryController.php::toggleStarAction, src/Controller/EntryController.php::deleteEntryAction, src/Controller/EntryController.php::shareAction, src/Controller/EntryController.php::deleteShareAction, src/Controller/TagController.php::addTagFormAction, src/Controller/Api/EntryRestController.php::postEntriesAction, src/Controller/Api/EntryRestController.php::postEntriesListAction, src/Controller/Api/EntryRestController.php::patchEntriesAction, src/Controller/Api/EntryRestController.php::patchEntriesReloadAction, src/Controller/Api/EntryRestController.php::deleteEntriesAction, src/Controller/Api/EntryRestController.php::deleteEntriesListAction, src/Controller/Api/EntryRestController.php::postEntriesTagsAction, src/Controller/Api/EntryRestController.php::postEntriesTagsListAction, src/Controller/Api/EntryRestController.php::deleteEntriesTagsAction, src/Controller/Api/EntryRestController.php::deleteEntriesTagsListAction, src/Import/AbstractImport.php::parseEntries, src/Import/HtmlImport.php::parseEntries, src/Import/BrowserImport.php::parseEntries, src/Consumer/AbstractConsumer.php::handleMessage, src/Event/Subscriber/DownloadImagesSubscriber.php::onEntrySaved, src/Command/CleanDuplicatesCommand.php::CleanDuplicatesCommand, src/Command/GenerateUrlHashesCommand.php::GenerateUrlHashesCommand, src/Command/ReloadEntryCommand.php::ReloadEntryCommand, src/Command/TagAllCommand.php::TagAllCommand, src/Command/UpdatePicturesPathCommand.php::UpdatePicturesPathCommand, src/Command/Import/UrlCommand.php::UrlCommand, src/Repository/EntryRepository.php::removeAllByUserId, src/Repository/EntryRepository.php::removeArchivedByUserId, fixtures/EntryFixtures.php::EntryFixtures | src/Repository/EntryRepository.php::EntryRepository, src/Controller/EntryController.php::showEntries, src/Controller/EntryController.php::viewAction, src/Controller/EntryController.php::shareEntryAction, src/Controller/ExportController.php::downloadEntriesAction, src/Controller/FeedController.php::showEntries, src/Controller/OpdsController.php::shelfAction, src/Controller/Api/EntryRestController.php::getEntriesAction, src/Controller/Api/SearchRestController.php::getSearchAction, src/Twig/WallabagExtension.php::countEntries |  |
| database/entry_tag | relational join table | src/Entity/Entry.php:241 | entità | src/Helper/TagsAssigner.php::assignTagsToEntry, src/Helper/RuleBasedTagger.php::tag, src/Controller/TagController.php::removeTagFromEntry, src/Repository/EntryRepository.php::removeTag, src/Event/Subscriber/SQLiteCascadeDeleteSubscriber.php::preRemove | src/Repository/EntryRepository.php::findAllByTagId, src/Repository/TagRepository.php::TagRepository |  |
| database/tag | relational table | src/Entity/Tag.php:17 | entità | src/Helper/TagsAssigner.php::assignTagsToEntry, src/Helper/RuleBasedTagger.php::tag, src/Controller/EntryController.php::massAction, src/Controller/TagController.php::removeTagFromEntry, src/Controller/TagController.php::removeTagAction, src/Controller/TagController.php::renameTagAction, src/Controller/ConfigController.php::removeAllTagsByStatusAndUserId, src/Controller/Api/TagRestController.php::TagRestController, fixtures/TagFixtures.php::TagFixtures | src/Repository/TagRepository.php::TagRepository, src/Controller/TagController.php::showTagAction, src/Controller/Api/TagRestController.php::getTagsAction, src/Twig/WallabagExtension.php::countTags |  |
| database/annotation | relational table | src/Entity/Annotation.php:18 | entità | src/Controller/AnnotationController.php::postAnnotationAction, src/Controller/AnnotationController.php::putAnnotationAction, src/Controller/AnnotationController.php::deleteAnnotationAction, src/Repository/AnnotationRepository.php::removeAllByUserId, src/Controller/ConfigController.php::removeAnnotationsForArchivedByUserId, src/Event/Subscriber/SQLiteCascadeDeleteSubscriber.php::preRemove, fixtures/AnnotationFixtures.php::AnnotationFixtures | src/Repository/AnnotationRepository.php::AnnotationRepository, src/Controller/AnnotationController.php::getAnnotationsAction |  |
| database/user | relational table | src/Entity/User.php:25 | entità | src/Controller/UserController.php::newAction, src/Controller/UserController.php::editAction, src/Controller/UserController.php::deleteAction, src/Controller/ConfigController.php::indexAction, src/Controller/ConfigController.php::otpEmailAction, src/Controller/ConfigController.php::disableOtpEmailAction, src/Controller/ConfigController.php::otpAppAction, src/Controller/ConfigController.php::disableOtpAppAction, src/Controller/ConfigController.php::otpAppCheckAction, src/Controller/ConfigController.php::deleteAccountAction, src/Controller/Api/UserRestController.php::putUserAction, src/Command/InstallCommand.php::setupAdmin, fixtures/UserFixtures.php::UserFixtures | src/Repository/UserRepository.php::UserRepository, app/config/security.yml:15, src/ParamConverter/UsernameFeedTokenConverter.php::apply, src/Consumer/AbstractConsumer.php::handleMessage, src/Command/ListUserCommand.php::ListUserCommand, src/Command/ShowUserCommand.php::ShowUserCommand, src/Controller/UserController.php::searchFormAction | registration and password reset write it from FOSUserBundle (app/config/config.yml:201) |
| database/config | relational table | src/Entity/Config.php:15 | entità | src/Event/Listener/CreateConfigListener.php::createConfig, src/Controller/ConfigController.php::indexAction, src/Controller/ConfigController.php::generateTokenAction, src/Controller/ConfigController.php::revokeTokenAction, src/Controller/ConfigController.php::changeViewModeAction, src/Event/Subscriber/GenerateCustomCSSSubscriber.php::onConfigUpdated, fixtures/ConfigFixtures.php::ConfigFixtures | src/Repository/ConfigRepository.php::ConfigRepository, src/Controller/ConfigController.php::getConfig, src/Controller/EntryController.php::homepageAction, src/Controller/Api/ConfigRestController.php::getConfigAction, src/Event/Listener/UserLocaleListener.php::onInteractiveLogin |  |
| database/tagging_rule | relational table | src/Entity/TaggingRule.php:16 | entità | src/Controller/ConfigController.php::indexAction, src/Controller/ConfigController.php::deleteTaggingRuleAction, src/Repository/TaggingRuleRepository.php::removeAllByConfigId, fixtures/TaggingRuleFixtures.php::TaggingRuleFixtures | src/Helper/RuleBasedTagger.php::getRulesForUser, src/Controller/ConfigController.php::exportTaggingRulesAction, src/Controller/Api/TaggingRuleRestController.php::getTaggingruleExportAction |  |
| database/ignore_origin_user_rule | relational table | src/Entity/IgnoreOriginUserRule.php:13 | entità | src/Controller/ConfigController.php::indexAction, src/Controller/ConfigController.php::deleteIgnoreOriginRuleAction, fixtures/IgnoreOriginUserRuleFixtures.php::IgnoreOriginUserRuleFixtures | src/Helper/RuleBasedIgnoreOriginProcessor.php::process, src/Controller/ConfigController.php::indexAction |  |
| database/ignore_origin_instance_rule | relational table | src/Entity/IgnoreOriginInstanceRule.php:13 | entità | src/Controller/IgnoreOriginInstanceRuleController.php::newAction, src/Controller/IgnoreOriginInstanceRuleController.php::editAction, src/Controller/IgnoreOriginInstanceRuleController.php::deleteAction, src/Command/InstallCommand.php::setupConfig | src/Helper/RuleBasedIgnoreOriginProcessor.php::process, src/Controller/IgnoreOriginInstanceRuleController.php::indexAction |  |
| database/internal_setting | relational table, cached in the pool craue_config_cache | src/Entity/InternalSetting.php:14, app/config/wallabag.yml:42 | entità | src/Command/InstallCommand.php::setupConfig | src/Controller/EntryController.php::shareEntryAction, src/Controller/SiteCredentialController.php::isSiteCredentialsEnabled, src/Controller/Import/ImportController.php::checkQueueAction, src/Controller/Import/PocketCsvController.php::indexAction, src/Controller/Api/UserRestController.php::putUserAction, src/Controller/Api/WallabagRestController.php::getInfoAction, templates/base.html.twig:70, app/config/services.yml:260 | the settings page writes it from CraueConfigBundle (app/config/config.yml:465) |
| database/site_credential | relational table, name and password encrypted | src/Entity/SiteCredential.php:13 | entità | src/Controller/SiteCredentialController.php::newAction, src/Controller/SiteCredentialController.php::editAction, src/Controller/SiteCredentialController.php::deleteAction | src/Repository/SiteCredentialRepository.php::findOneByHostsAndUser, src/Controller/SiteCredentialController.php::indexAction, src/SiteConfig/GrabySiteConfigBuilder.php::buildForHost |  |
| database/oauth2_clients | relational table | src/Entity/Api/Client.php:14 | entità | src/Controller/Api/DeveloperController.php::createClientAction, src/Controller/Api/DeveloperController.php::deleteClientAction, src/Controller/Api/UserRestController.php::putUserAction, src/Command/CreateApiClientCommand.php::CreateApiClientCommand | src/Repository/Api/ClientRepository.php::ClientRepository, src/Controller/Api/DeveloperController.php::indexAction | FOSOAuthServerBundle reads it (app/config/config.yml:216) |
| database/oauth2_access_tokens | relational table | src/Entity/Api/AccessToken.php:9 | entità |  |  | written and read by FOSOAuthServerBundle (app/config/config.yml:217, app/config/security.yml:31) |
| database/oauth2_refresh_tokens | relational table | src/Entity/Api/RefreshToken.php:9 | entità |  |  | written and read by FOSOAuthServerBundle (app/config/config.yml:218) |
| database/oauth2_auth_codes | relational table | src/Entity/Api/AuthCode.php:9 | entità |  |  | configured for FOSOAuthServerBundle; no route that gives a code is mounted |
| database/migration_versions | relational table of Doctrine Migrations | app/config/config.yml:108 | entità | migrations | src/Command/InstallCommand.php::isSchemaPresent |  |
| redis/import queues | 13 Redis lists wallabag.import.<source> | app/config/services_redis.yml:9 | coda | src/Redis/Producer.php::publish | src/Command/Import/RedisWorkerCommand.php::RedisWorkerCommand, src/Controller/Import/ImportController.php::checkQueueAction |  |
| rabbitmq/import queues | 13 topic exchanges and queues wallabag.import.<source> | app/config/config.yml:253, app/config/config.yml:318 | coda | src/Import/AbstractImport.php::parseEntriesForProducer, src/Import/HtmlImport.php::parseEntriesForProducer, src/Import/BrowserImport.php::parseEntriesForProducer | src/Consumer/AMQPEntryConsumer.php::execute, src/Consumer/RabbitMQConsumerTotalProxy.php::getTotalMessage |  |
| files/web/assets/images | folder of images | app/config/services.yml:264 | filesystem | src/Helper/DownloadImages.php::processSingleImage, src/Helper/DownloadImages.php::removeImages, src/Command/CleanDownloadedImagesCommand.php::CleanDownloadedImagesCommand | src/Command/CleanDownloadedImagesCommand.php::CleanDownloadedImagesCommand |  |
| files/var/import | folder of uploaded files, removed after the import | app/config/wallabag.yml:187 | filesystem | src/Controller/Import/BrowserController.php::indexAction, src/Controller/Import/HtmlController.php::indexAction, src/Controller/Import/WallabagController.php::indexAction, src/Controller/Import/DeliciousController.php::indexAction, src/Controller/Import/InstapaperController.php::indexAction, src/Controller/Import/OmnivoreController.php::indexAction, src/Controller/Import/PinboardController.php::indexAction, src/Controller/Import/PocketCsvController.php::indexAction, src/Controller/Import/ReadabilityController.php::indexAction | src/Import/BrowserImport.php::import, src/Import/HtmlImport.php::import, src/Import/PocketHtmlImport.php::import, src/Import/WallabagImport.php::import, src/Import/DeliciousImport.php::import, src/Import/InstapaperImport.php::import, src/Import/OmnivoreImport.php::import, src/Import/PinboardImport.php::import, src/Import/PocketCsvImport.php::import, src/Import/ReadabilityImport.php::import |  |
| files/site credentials key | key file under data | app/config/wallabag.yml:41 | filesystem | src/Helper/CryptoProxy.php::__construct | src/Helper/CryptoProxy.php::__construct |  |
| files/web/build | build output | webpack.config.js:10, app/config/config.yml:472 | filesystem | webpack.config.js | templates/layout.html.twig:30, templates/Entry/share.html.twig:22 |  |
| files/web/custom.css | optional stylesheet | templates/base.html.twig:39 | filesystem |  | src/Twig/WallabagExtension.php::assetFileExists |  |
| files/var/sessions | PHP sessions | app/config/config.yml:32 | filesystem | src/Controller/ConfigController.php::setLocaleAction, src/Controller/EntryController.php::showEntries, src/Event/Listener/LocaleListener.php::onKernelRequest, src/Event/Listener/UserLocaleListener.php::onInteractiveLogin | src/Event/Listener/LocaleListener.php::onKernelRequest, src/Controller/EntryController.php::deleteEntryAction |  |
| files/export | JSON file of the export command | src/Command/ExportCommand.php:77 | filesystem | src/Command/ExportCommand.php::ExportCommand |  |  |
| browser/theme cookie | cookie | assets/controllers/dark_theme_controller.js:18 | entità | assets/controllers/dark_theme_controller.js::useLight, assets/controllers/dark_theme_controller.js::useDark, assets/controllers/dark_theme_controller.js::useAuto | assets/controllers/dark_theme_controller.js:32, src/Twig/WallabagExtension.php::themeClass |  |
| browser/reading position | localStorage key per entry | assets/controllers/scroll_storage_controller.js:17 | entità | assets/controllers/scroll_storage_controller.js::saveScroll | assets/controllers/scroll_storage_controller.js::connect |  |

## 13. Configuration

| kind | declared_in | key | reads | note |
| --- | --- | --- | --- | --- |
|  |  | APP_SECRET | app/config/config.yml:16, app/config/security.yml:49 | no default in the configuration; given by the committed .env |
|  | app/config/env_fallback.yml:21 | DATABASE_URL | app/config/config.yml:78 |  |
|  | app/config/env_fallback.yml:22 | REDIS_URL | app/config/services.yml:252 |  |
|  | app/config/env_fallback.yml:23 | RABBITMQ_URL | app/config/config.yml:250 |  |
|  | app/config/env_fallback.yml:5 | MAILER_DSN | app/config/config.yml:42 |  |
|  | app/config/env_fallback.yml:13 | SENTRY_DSN | app/config/config_prod.yml:24 |  |
|  | app/config/env_fallback.yml:3 | DEFAULT_LOCALE | app/config/config.yml:14, app/config/config.yml:26, app/config/config.yml:96, app/config/services.yml:22, app/config/services.yml:275 |  |
|  | app/config/env_fallback.yml:4, compose.yaml:9 | WALLABAG_BASE_URL | app/config/config.yml:39, app/config/config.yml:72, app/config/services.yml:24 |  |
|  | app/config/env_fallback.yml:6 | WALLABAG_REGISTRATION_ENABLED | app/config/config.yml:73, app/config/services.yml:38 |  |
|  | app/config/env_fallback.yml:7 | WALLABAG_CAPTCHA_ENABLED | app/config/services.yml:39 |  |
|  | app/config/env_fallback.yml:8 | WALLABAG_CONFIRMATION_ENABLED | app/config/config.yml:207 |  |
|  | app/config/services.yml:10 | WALLABAG_COMPROMISED_PASSWORD_CHECK_ENABLED | app/config/config.yml:25 |  |
|  | app/config/env_fallback.yml:9 | WALLABAG_FROM_EMAIL | app/config/config.yml:209 |  |
|  | app/config/env_fallback.yml:10 | WALLABAG_SERVER_NAME | app/config/config.yml:237 |  |
|  | app/config/env_fallback.yml:11 | WALLABAG_TWOFACTOR_SENDER | app/config/config.yml:242 |  |
|  | app/config/env_fallback.yml:12 | WALLABAG_RABBITMQ_PREFETCH_COUNT | app/config/config.yml:327 | read once per consumer, 13 times |
|  | app/config/env_fallback.yml:14 | WALLABAG_USER_AGENT | app/config/services.yml:47, app/config/services.yml:212 |  |
|  | app/config/env_fallback.yml:15 | WALLABAG_OAUTH_ACCESS_TOKEN_LIFETIME | app/config/config.yml:224 |  |
|  | app/config/env_fallback.yml:16 | WALLABAG_OAUTH_REFRESH_TOKEN_LIFETIME | app/config/config.yml:223 |  |
|  | app/config/env_fallback.yml:17 | WALLABAG_TABLE_PREFIX | app/config/services.yml:25, app/config/services.yml:197 |  |
|  | app/config/env_fallback.yml:18, compose.yaml:10 | WALLABAG_SESSION_COOKIE_NAME | app/config/config.yml:29 |  |
|  | app/config/env_fallback.yml:19, compose.yaml:11 | WALLABAG_REMEMBER_ME_COOKIE_NAME | app/config/security.yml:48 |  |
|  | app/config/env_fallback.yml:20, compose.yaml:12 | WALLABAG_TRUSTED_DEVICE_COOKIE_NAME | app/config/config.yml:229 |  |
|  | app/config/services.yml:8 | WALLABAG_LOG_LEVEL | app/config/config_prod.yml:19 |  |
|  | app/config/services.yml:9 | WALLABAG_SITE_CONFIG_FOLDERS | app/config/services.yml:11 |  |
|  | app/config/wallabag.yml:2 | WALLABAG_ARTICLE_REPORTING_URL | app/config/wallabag.yml:3, src/DependencyInjection/Compiler/ArticleReportingUrlPass.php::process |  |
|  | web/app.php:11, web/app_dev.php:21, phpunit.xml.dist:29 | APP_ENV | web/index.php:6, bin/console:9 | without a value the Symfony runtime starts the dev environment |
|  | web/app.php:12, phpunit.xml.dist:30 | APP_DEBUG | web/index.php:6, bin/console:9 |  |
|  |  | CI | tests/functions.php:62 |  |
|  | webpack.config.js:6 | NODE_ENV | webpack.config.js:6 |  |
|  | .github/workflows/continuous-integration.yml:721 | CODECOV_TOKEN | webpack.config.js:36, webpack.config.js:38 |  |
|  | compose.yaml:42 | PORT | compose.yaml:9, compose.yaml:42 |  |
| optional legacy file, deprecated | app/AppKernel.php:147 | app/config/parameters.yml | app/AppKernel.php::loadLegacyParametersIfPresent, app/AppKernel.php::defineLegacyEnvFallbacks |  |
| literal list of the instance settings | app/config/wallabag.yml:42 | default internal settings | src/Command/InstallCommand.php::setupConfig |  |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | runner | scope | also_in | needs | before | note | in_daodan | shell | port | port_in | surface | from_docs | configured_in | whole_system | ports | interactive | targets | env |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | wallabag/wallabag |  |  | . | php, bin/phpunit, --testsuite, unit, -v, --coverage-clover=.coverage/unit.xml, --log-junit=.coverage/unit.junit.xml | ci | dichiarato | .github/workflows/continuous-integration.yml:104 | bin/phpunit --testsuite unit | Runs the unit suite with coverage. | phpunit | unit | .github/workflows/continuous-integration.yml:328, .github/workflows/continuous-integration.yml:542 | `{"env": [{"name": "SYMFONY_DEPRECATIONS_HELPER", "at": ".github/workflows/continuous-integration.yml:103"}, {"name": "DOCTRINE_DEPRECATIONS", "at": ".github/workflows/continuous-integration.yml:12"}], "tools": [{"name": "PHP 8.2, 8.3 or 8.4 with pcov", "at": ".github/workflows/continuous-integration.yml:59"}, {"name": "ramsey/composer-install", "at": ".github/workflows/continuous-integration.yml:88"}]}` | `[{"root": ".", "argv": ["yarn", "install"], "declared_in": ".github/workflows/continuous-integration.yml:93"}, {"root": ".", "argv": ["yarn", "build:dev"], "declared_in": ".github/workflows/continuous-integration.yml:96"}, {"root": ".", "argv": ["mkdir", "-p", ".coverage"], "declared_in": ".github/workflows/continuous-integration.yml:99"}]` | The bootstrap stops before the database when the suite is unit (tests/bootstrap.php:12). Composer dependencies come from an action, which has no command words. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | wallabag/wallabag |  |  | . | php, bin/phpunit, --testsuite, integration, -v, --coverage-clover=.coverage/integration.xml, --log-junit=.coverage/integration.junit.xml | ci | dichiarato | .github/workflows/continuous-integration.yml:153 | bin/phpunit --testsuite integration | Runs the integration suite with coverage. | phpunit | integration | .github/workflows/continuous-integration.yml:377, .github/workflows/continuous-integration.yml:591 | `{"services": [{"name": "rabbitmq", "at": ".github/workflows/continuous-integration.yml:31"}, {"name": "redis", "at": ".github/workflows/continuous-integration.yml:35"}], "env": [{"name": "DATABASE_URL", "at": ".github/workflows/continuous-integration.yml:26"}, {"name": "SYMFONY_DEPRECATIONS_HELPER", "at": ".github/workflows/continuous-integration.yml:152"}, {"name": "DOCTRINE_DEPRECATIONS", "at": ".github/workflows/continuous-integration.yml:12"}], "tools": [{"name": "PHP 8.2, 8.3 or 8.4 with pcov", "at": ".github/workflows/continuous-integration.yml:59"}, {"name": "ramsey/composer-install", "at": ".github/workflows/continuous-integration.yml:88"}]}` | `[{"root": ".", "argv": ["yarn", "install"], "declared_in": ".github/workflows/continuous-integration.yml:93"}, {"root": ".", "argv": ["yarn", "build:dev"], "declared_in": ".github/workflows/continuous-integration.yml:96"}, {"root": ".", "argv": ["mkdir", "-p", ".coverage"], "declared_in": ".github/workflows/continuous-integration.yml:99"}]` | SQLite, MySQL or PostgreSQL by the matrix. The job phpunit-without-rmq-redis (line 471) runs it without the two services. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | wallabag/wallabag |  |  | . | php, bin/phpunit, --testsuite, functional, -v, --coverage-clover=.coverage/functional.xml, --log-junit=.coverage/functional.junit.xml | ci | dichiarato | .github/workflows/continuous-integration.yml:202 | bin/phpunit --testsuite functional | Runs the functional suite with coverage. | phpunit | integration | .github/workflows/continuous-integration.yml:426, .github/workflows/continuous-integration.yml:640 | `{"services": [{"name": "rabbitmq", "at": ".github/workflows/continuous-integration.yml:31"}, {"name": "redis", "at": ".github/workflows/continuous-integration.yml:35"}], "env": [{"name": "DATABASE_URL", "at": ".github/workflows/continuous-integration.yml:26"}, {"name": "SYMFONY_DEPRECATIONS_HELPER", "at": ".github/workflows/continuous-integration.yml:201"}, {"name": "DOCTRINE_DEPRECATIONS", "at": ".github/workflows/continuous-integration.yml:12"}], "tools": [{"name": "PHP 8.2, 8.3 or 8.4 with pcov", "at": ".github/workflows/continuous-integration.yml:59"}, {"name": "ramsey/composer-install", "at": ".github/workflows/continuous-integration.yml:88"}]}` | `[{"root": ".", "argv": ["yarn", "install"], "declared_in": ".github/workflows/continuous-integration.yml:93"}, {"root": ".", "argv": ["yarn", "build:dev"], "declared_in": ".github/workflows/continuous-integration.yml:96"}, {"root": ".", "argv": ["mkdir", "-p", ".coverage"], "declared_in": ".github/workflows/continuous-integration.yml:99"}]` | Requests go through Symfony's in-process client, not a browser (tests/functional/WallabagTestCase.php:25). The job phpunit-without-rmq-redis runs it without the two services. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | wallabag |  |  | . | yarn, install | ci | dichiarato | .github/workflows/continuous-integration.yml:93 | yarn install | Installs the front-end dependencies. |  |  | .github/workflows/continuous-integration.yml:317, .github/workflows/continuous-integration.yml:531, .github/workflows/continuous-integration.yml:716, .github/workflows/coding-standards.yml:54 | `{"tools": [{"name": "Node of .nvmrc", "at": ".github/workflows/continuous-integration.yml:70"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | wallabag |  |  | . | yarn, build:dev | ci | dichiarato | .github/workflows/continuous-integration.yml:96 | yarn build:dev | Builds the assets for development. |  |  | .github/workflows/continuous-integration.yml:320, .github/workflows/continuous-integration.yml:534 |  | `[{"root": ".", "argv": ["yarn", "install"], "declared_in": ".github/workflows/continuous-integration.yml:93"}]` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | wallabag |  |  | . | yarn, build:prod | ci | dichiarato | .github/workflows/continuous-integration.yml:722 | yarn build:prod | Builds the assets for production and uploads the size of the bundles. |  |  |  | `{"env": [{"name": "CODECOV_TOKEN", "at": ".github/workflows/continuous-integration.yml:721"}]}` | `[{"root": ".", "argv": ["yarn", "install"], "declared_in": ".github/workflows/continuous-integration.yml:716"}]` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | wallabag/wallabag |  |  | . | sudo, mysql, -u, root, -p$MYSQL_ROOT_PASSWORD, -h, 127.0.0.1, -e, CREATE DATABASE wallabag_test | ci | dichiarato | .github/workflows/continuous-integration.yml:77 | CREATE DATABASE wallabag_test | Creates the MySQL test database on the CI runner. |  |  | .github/workflows/continuous-integration.yml:301, .github/workflows/continuous-integration.yml:515, .github/workflows/coding-standards.yml:44 |  | `[{"root": ".", "argv": ["sudo", "systemctl", "start", "mysql.service"], "declared_in": ".github/workflows/continuous-integration.yml:76"}]` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | wallabag/wallabag |  |  | . | createdb, -h, localhost, -p, 5432, -U, wallabag, wallabag_test | ci | dichiarato | .github/workflows/continuous-integration.yml:84 | createdb -h localhost | Creates the PostgreSQL test database on the CI runner. |  |  | .github/workflows/continuous-integration.yml:308, .github/workflows/continuous-integration.yml:522 | `{"env": [{"name": "PGPASSWORD", "at": ".github/workflows/continuous-integration.yml:15"}]}` | `[{"root": ".", "argv": ["sudo", "systemctl", "start", "postgresql"], "declared_in": ".github/workflows/continuous-integration.yml:82"}]` | The line between the two, which creates the role, holds a password and was not read. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | wallabag/wallabag |  |  | . | php, bin/console, cache:clear, --env=test | ci | dichiarato | .github/workflows/coding-standards.yml:71 | cache:clear --env=test | Compiles the test container that PHPStan reads. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | wallabag/wallabag |  |  | . | make, test | project | dichiarato | Makefile:73 | test: ## Launch wallabag testsuite | Runs the three suites together. | phpunit | integration |  |  |  | Runs inside the php container when the Compose stack is up (Makefile:14). | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | wallabag/wallabag |  | Makefile | . | $(PHP_NO_XDEBUG), -dmemory_limit=-1, bin/phpunit, -v, $(PHPUNIT_PATH_ARGS) | project | dichiarato | Makefile:74 | bin/phpunit -v | Runs every suite of phpunit.xml.dist. | phpunit | integration |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |
| tests | wallabag/wallabag |  |  | . | make, test-unit | project | dichiarato | Makefile:76 | test-unit: | Runs the unit suite. | phpunit | unit |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | wallabag/wallabag |  | Makefile | . | $(PHP_NO_XDEBUG), -dmemory_limit=-1, bin/phpunit, --testsuite, unit, -v, $(PHPUNIT_PATH_ARGS) | project | dichiarato | Makefile:77 | --testsuite unit -v | Runs the unit suite. | phpunit | unit |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |
| tests | wallabag/wallabag |  |  | . | make, test-integration | project | dichiarato | Makefile:79 | test-integration: | Runs the integration suite. | phpunit | integration |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | wallabag/wallabag |  | Makefile | . | $(PHP_NO_XDEBUG), -dmemory_limit=-1, bin/phpunit, --testsuite, integration, -v, $(PHPUNIT_PATH_ARGS) | project | dichiarato | Makefile:80 | --testsuite integration -v | Runs the integration suite. | phpunit | integration |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |
| tests | wallabag/wallabag |  |  | . | make, test-functional | project | dichiarato | Makefile:82 | test-functional: | Runs the functional suite. | phpunit | integration |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | wallabag/wallabag |  | Makefile | . | $(PHP_NO_XDEBUG), -dmemory_limit=-1, bin/phpunit, --testsuite, functional, -v, $(PHPUNIT_PATH_ARGS) | project | dichiarato | Makefile:83 | --testsuite functional -v | Runs the functional suite. | phpunit | integration |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |
| tests | wallabag/wallabag |  |  | . | bin/phpunit | project | dichiarato | phpunit.xml.dist:14 | <testsuites> | Runs the suites the PHPUnit configuration declares. | phpunit | integration |  |  |  | Composer puts the runner in bin (composer.json:243). | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | wallabag/wallabag |  | tests/bootstrap.php | . | php, bin/console, doctrine:database:drop, --force, --env=test, --no-debug | project | dichiarato | tests/bootstrap.php:22 | doctrine:database:drop | Drops the test database before a full run. |  |  |  |  |  | The bootstrap runs it itself, for every suite but unit; it writes the console path from its own folder. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | wallabag/wallabag |  | tests/bootstrap.php | . | php, bin/console, doctrine:database:create, --env=test, --no-debug | project | dichiarato | tests/bootstrap.php:31 | doctrine:database:create | Creates the test database. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | wallabag/wallabag |  | tests/bootstrap.php | . | php, bin/console, doctrine:migrations:migrate, --no-interaction, --env=test, --no-debug, -vv | project | dichiarato | tests/bootstrap.php:39 | doctrine:migrations:migrate | Creates the schema of the test database. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | wallabag/wallabag |  | tests/bootstrap.php | . | php, bin/console, doctrine:fixtures:load, --no-interaction, --env=test, --no-debug | project | dichiarato | tests/bootstrap.php:59 | doctrine:fixtures:load | Loads the test fixtures, with their users. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | wallabag/wallabag | Web application |  | . | php, bin/console, --env=dev, server:run, 0.0.0.0:8000 | project | dichiarato | docker/php/Dockerfile:101 | server:run | Serves the site in development from the php container. |  |  |  | `{"commands": [{"name": "make dev-setup", "at": "Makefile:52"}], "files": [{"name": "docker/php/env", "at": "compose.yaml:33"}], "services": [{"name": "redis", "at": "compose.yaml:46"}]}` |  |  | not measured |  | 8000 | docker/php/Dockerfile:101 | web |  |  |  |  |  |  |  |
| starts | wallabag/wallabag | Web application |  | . | make, run | project | dichiarato | Makefile:63 | run: ## Run the built-in server | Serves the site in development. |  |  |  | `{"commands": [{"name": "make dev-setup", "at": "Makefile:52"}], "tools": [{"name": "PHP", "at": "composer.json"}]}` |  |  | not measured |  | 8000 | app/config/env_fallback.yml:4 | web |  |  |  |  |  |  |  |
| starts | wallabag/wallabag | Web application | Makefile | . | $(PHP), bin/console, server:run, --env=dev | project | dichiarato | Makefile:64 | server:run --env=dev | Serves the site with the built-in server of PHP. |  |  |  | `{"commands": [{"name": "make dev-setup", "at": "Makefile:52"}]}` |  | The command writes no port: it is the default of the server bundle, the one of the default base address. | not measured | yes | 8000 | app/config/env_fallback.yml:4 | web |  |  |  |  |  |  |  |
| starts | wallabag/wallabag | Web application |  | . | bin/console, server:run, --env=prod | project | dichiarato | doc/content/developer/front_end.md:34 | server:run --env=prod | Serves the site in production mode to check a production build. |  |  |  |  |  | The server bundle is registered only in dev (app/AppKernel.php:85), so the documented command has no such command in prod. | not measured |  | 8000 | app/config/env_fallback.yml:4 | web | yes | app/config/config_prod.yml:1 |  |  |  |  |  |
| starts |  | Web application |  | . | make, dev-docker-up | project | dichiarato | Makefile:46 | dev-docker-up: | Starts the development containers. |  |  |  | `{"files": [{"name": "docker/php/env", "at": "compose.yaml:33"}], "tools": [{"name": "Docker Compose", "at": "Makefile:47"}]}` |  |  | not measured |  | 8000 | compose.yaml:42 | web |  |  | yes | `[{"service": "php", "port": 8000, "port_in": "compose.yaml:42"}]` |  |  |  |
| starts |  | Web application | Makefile | . | docker, compose, up, -d | project | dichiarato | Makefile:47 | docker compose up -d | Starts PHP and Redis in containers. |  |  |  | `{"files": [{"name": "docker/php/env", "at": "compose.yaml:33"}]}` |  | The first start needs make dev-setup after it: the stack mounts the checkout and installs nothing. | not measured |  | 8000 | compose.yaml:42 | web |  |  | yes | `[{"service": "php", "port": 8000, "port_in": "compose.yaml:42"}]` |  |  |  |
| starts |  | Web application |  | . | make, dev | project | dichiarato | Makefile:61 | dev: dev-setup run | Installs everything for development and serves the site. |  |  |  | `{"tools": [{"name": "PHP", "at": "composer.json"}, {"name": "Composer", "at": "Makefile:53"}, {"name": "Yarn", "at": "Makefile:15"}]}` |  | The installer asks questions. | not measured |  | 8000 | app/config/env_fallback.yml:4 | web |  |  | yes |  | yes |  |  |
| starts | wallabag/wallabag |  |  | . | bin/console, wallabag:import:redis-worker, --env=prod, pocket_csv, -vv | project | dichiarato | doc/content/admin/asynchronous.md:126 | wallabag:import:redis-worker --env=prod pocket_csv | Runs the worker of one Redis import queue. |  |  |  | `{"services": [{"name": "redis", "at": "app/config/services.yml:252"}], "env": [{"name": "REDIS_URL", "at": "app/config/services.yml:252"}]}` |  | One worker per source, 13 queues; the line sends its output to a log file. The setting import_with_redis must be on. | not measured |  |  |  |  | yes | src/Command/Import/RedisWorkerCommand.php:16 |  |  |  |  |  |
| starts | wallabag/wallabag |  |  | . | bin/console, rabbitmq:consumer, --env=prod, import_pocket_csv, -w | project | dichiarato | doc/content/admin/asynchronous.md:59 | rabbitmq:consumer --env=prod import_pocket_csv | Runs the consumer of one RabbitMQ import queue. |  |  |  | `{"services": [{"name": "rabbitmq", "at": "app/config/config.yml:250"}], "env": [{"name": "RABBITMQ_URL", "at": "app/config/config.yml:250"}]}` |  | One consumer per source, 13 queues. The setting import_with_rabbitmq must be on. | not measured |  |  |  |  | yes | app/config/config.yml:318 |  |  |  |  |  |
| prepares | wallabag/wallabag |  |  | . | make, dev-setup | project | dichiarato | Makefile:52 | dev-setup: | Installs the dependencies, builds the assets and runs the installer. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  | yes | wallabag/wallabag, wallabag |  |
| prepares | wallabag/wallabag |  | Makefile | . | $(COMPOSER), install | project | dichiarato | Makefile:54 | $(COMPOSER) install | Installs the PHP dependencies. |  |  |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |
| prepares | wallabag/wallabag |  | Makefile | . | $(YARN), install | project | dichiarato | Makefile:55 | $(YARN) install | Installs the front-end dependencies. |  |  | Makefile:70 |  |  |  | not measured | yes |  |  |  |  |  |  |  |  | wallabag |  |
| builds | wallabag |  | Makefile | . | $(YARN), build:dev | project | dichiarato | Makefile:56 | $(YARN) build:dev | Builds the assets for development. |  |  |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |
| prepares | wallabag/wallabag |  | Makefile | . | $(PHP), bin/console, wallabag:install, --env=dev | project | dichiarato | Makefile:57 | wallabag:install --env=dev | Creates the database, the first administrator, the default settings and the sample data. |  |  |  |  |  | It asks for the first user; with -n it takes the defaults written in the command. | not measured | yes |  |  |  |  |  |  |  | yes |  |  |
| prepares | wallabag/wallabag |  |  | . | make, install | project | dichiarato | Makefile:40 | install: ## Install wallabag | Installs the latest release for production. |  |  |  | `{"env": [{"name": "ENV", "at": "Makefile:8"}]}` |  |  | not measured |  |  |  |  |  |  |  |  | yes |  |  |
| prepares | wallabag/wallabag |  | Makefile | . | ./scripts/install.sh, $(ENV) | project | dichiarato | Makefile:41 | ./scripts/install.sh | Checks out the newest tag and installs it. |  |  |  |  |  |  | not measured | yes |  |  |  |  |  |  |  | yes |  |  |
| prepares | wallabag/wallabag |  | scripts/install.sh | . | $COMPOSER_COMMAND, install, --no-dev, -o, --prefer-dist | project | dichiarato | scripts/install.sh:40 | install --no-dev -o --prefer-dist | Installs the PHP dependencies without the development ones. |  |  |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  | `{"APP_ENV": "$ENV"}` |
| prepares | wallabag/wallabag |  | scripts/install.sh | . | php, bin/console, wallabag:install, --env=$ENV | project | dichiarato | scripts/install.sh:41 | wallabag:install --env=$ENV | Runs the installer. |  |  |  |  |  |  | not measured | yes |  |  |  |  |  |  |  | yes |  |  |
| prepares | wallabag/wallabag |  |  | . | make, update | project | dichiarato | Makefile:43 | update: ## Update | Updates an installation made with git to the latest release. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | wallabag/wallabag |  | Makefile | . | ./scripts/update.sh, $(ENV) | project | dichiarato | Makefile:44 | ./scripts/update.sh | Checks out the newest stable tag and updates to it. |  |  |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |
| prepares | wallabag/wallabag |  | scripts/update.sh | . | $COMPOSER_COMMAND, install, --no-dev, -o, --prefer-dist | project | dichiarato | scripts/update.sh:56 | install --no-dev -o --prefer-dist | Installs the PHP dependencies of the new release. |  |  |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  | `{"SYMFONY_ENV": "$ENV"}` |
| prepares | wallabag/wallabag |  | scripts/update.sh | . | php, bin/console, doctrine:migrations:migrate, --no-interaction, --env=$ENV | project | dichiarato | scripts/update.sh:57 | doctrine:migrations:migrate | Runs the new migrations. |  |  |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |
| prepares | wallabag/wallabag |  | scripts/update.sh | . | php, bin/console, cache:clear, --env=$ENV | project | dichiarato | scripts/update.sh:58 | cache:clear | Clears the cache after an update. |  |  |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |
| prepares | wallabag/wallabag |  | composer.json | . | bin/console, cache:clear, --no-warmup | project | dichiarato | composer.json:261 | cache:clear --no-warmup | Clears the cache after every composer install or update. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | wallabag/wallabag |  | composer.json | . | bin/console, assets:install, web, --symlink, --relative | project | dichiarato | composer.json:262 | assets:install web | Links the files of the bundles into web after every composer install or update. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | wallabag/wallabag |  | scripts/release.sh | . | php, bin/console, wallabag:install, --env=$ENV, -n | project | dichiarato | scripts/release.sh:16 | wallabag:install | Runs the installer without questions, in the folder of the release. |  |  |  |  |  | The one declared form of the installer that waits for nobody. | not measured | yes |  |  |  |  |  |  |  |  |  |  |
| prepares | wallabag/wallabag |  | scripts/release.sh | . | composer, install, -n, --no-dev | project | dichiarato | scripts/release.sh:15 | composer install -n --no-dev | Installs the PHP dependencies of a release. |  |  |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  | `{"APP_ENV": "$ENV", "COMPOSER_MEMORY_LIMIT": "-1"}` |
| prepares | wallabag/wallabag |  | scripts/release.sh | . | php, bin/console, assets:install, --env=$ENV, --symlink, --relative | project | dichiarato | scripts/release.sh:17 | assets:install | Links the files of the bundles of a release. |  |  |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |
| prepares | wallabag/wallabag |  | scripts/release.sh | . | yarn, install, --non-interactive | project | dichiarato | scripts/release.sh:13 | yarn install --non-interactive | Installs the front-end dependencies of a release. |  |  |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  | wallabag |  |
| builds | wallabag |  | scripts/release.sh | . | yarn, run, --non-interactive, build:prod | project | dichiarato | scripts/release.sh:14 | build:prod | Builds the assets of a release. |  |  |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |
| prepares | wallabag/wallabag |  | docker/php/Dockerfile | docker/php | go, install, -ldflags, -s -w, -v, github.com/a8m/envsubst/cmd/envsubst@${ENVSUBST_VERSION} | project | dichiarato | docker/php/Dockerfile:8 | go install -ldflags | Builds the tool that fills the PHP settings of the container. |  |  |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |
| prepares | wallabag/wallabag |  | docker/php/Dockerfile | docker/php | docker-php-ext-install, -j, $(nproc), bcmath, gd, gettext, iconv, intl, mbstring, opcache, pdo, pdo_mysql, pdo_pgsql, pdo_sqlite, sockets, tidy, zip | project | dichiarato | docker/php/Dockerfile:45 | docker-php-ext-install | Installs the PHP extensions in the image. |  |  |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |
| prepares | wallabag/wallabag |  | docker/php/Dockerfile | docker/php | pecl, install, redis-6.3.0 | project | dichiarato | docker/php/Dockerfile:61 | pecl install redis-6.3.0 | Installs the Redis extension in the image; the next lines do the same for imagick and Xdebug. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | wallabag/wallabag |  | docker/php/Dockerfile | docker/php | npm, install, -g, yarn | project | dichiarato | docker/php/Dockerfile:84 | npm install -g yarn | Installs Yarn in the image. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  | wallabag |  |
| builds | wallabag |  |  | . | make, build | project | dichiarato | Makefile:69 | build: ## Run webpack | Installs the front-end dependencies and builds the assets. |  |  |  | `{"env": [{"name": "ENV", "at": "Makefile:8"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | wallabag |  | Makefile | . | $(YARN), build:$(ENV) | project | dichiarato | Makefile:71 | build:$(ENV) | Builds the assets of the chosen environment. |  |  |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |
| builds | wallabag |  |  | . | encore, dev | project | dichiarato | package.json:106 | "build:dev": "encore dev" | Builds the assets for development (the script build:dev). |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | wallabag |  |  | . | encore, production, --progress | project | dichiarato | package.json:108 | encore production --progress | Builds the assets for production (the script build:prod). |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | wallabag |  |  | . | encore, dev, --watch | project | dichiarato | package.json:107 | encore dev --watch | Rebuilds the assets at each change (the script watch). |  |  |  |  |  | It stays running and serves nothing. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | wallabag |  |  | . | make, dev-watch | project | dichiarato | Makefile:66 | dev-watch: | Rebuilds the assets at each change. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | wallabag |  | Makefile | . | $(YARN), watch | project | dichiarato | Makefile:67 | $(YARN) watch | Rebuilds the assets at each change. |  |  |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/wallabag/wallabag/doc |  |  | doc | hugo | project | dichiarato | doc/netlify.toml:10 | command = "hugo" | Builds the documentation site. |  |  |  | `{"env": [{"name": "HUGO_VERSION", "at": "doc/netlify.toml:6"}, {"name": "GO_VERSION", "at": "doc/netlify.toml:7"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/wallabag/wallabag/doc |  |  | doc | hugo, --buildDrafts, -e, preview, -b, $DEPLOY_PRIME_URL | project | dichiarato | doc/netlify.toml:13 | hugo --buildDrafts | Builds a preview of the documentation site. |  |  |  | `{"env": [{"name": "DEPLOY_PRIME_URL", "at": "doc/netlify.toml:13"}]}` |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | port | surface | rests_on | note | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | github.com/wallabag/wallabag/doc | Documentation site | doc | hugo, server | proposal | proposto | Serves the documentation site locally. | The site is a Hugo site built with the hugo command, and hugo server is Hugo's own command to serve it locally. |  | web | doc/hugo.yaml:1, doc/netlify.toml:10, doc/go.mod:1 | It downloads the theme as a Go module. | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| APP_SECRET | Key of the framework: CSRF tokens and the remember-me cookie. | yes | wallabag/wallabag | tests, starts, prepares | app/config/config.yml:16 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}]` |  |
| APP_ENV | Environment of Symfony: dev, test or prod. | no | wallabag/wallabag | tests, starts, prepares, release | web/index.php:6 | no | web/app.php:11 | `[{"where": "script", "at": "phpunit.xml.dist:29", "how": "literal"}, {"where": "script", "at": "scripts/install.sh:40", "how": "reference"}, {"where": "script", "at": "scripts/release.sh:15", "how": "reference"}]` |  |
| APP_DEBUG | Debug mode of Symfony. | no | wallabag/wallabag | tests, starts | web/index.php:6 | no | web/app.php:12 | `[{"where": "script", "at": "phpunit.xml.dist:30", "how": "literal"}]` |  |
| SYMFONY_ENV | Old name of the environment, written before composer install in the update script; no code found reads it. | no |  | prepares | scripts/update.sh:56 | no |  | `[{"where": "script", "at": "scripts/update.sh:56", "how": "reference"}]` |  |
| DATABASE_URL | Address of the database; SQLite by default. | yes | wallabag/wallabag | tests, starts, prepares | app/config/config.yml:78 | no | app/config/env_fallback.yml:21 | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}, {"where": "ci", "at": ".github/workflows/continuous-integration.yml:26", "how": "literal"}, {"where": "ci", "at": ".github/workflows/continuous-integration.yml:251", "how": "literal"}, {"where": "ci", "at": ".github/workflows/continuous-integration.yml:475", "how": "literal"}, {"where": "ci", "at": ".github/workflows/coding-standards.yml:18", "how": "literal"}]` |  |
| REDIS_URL | Address of Redis, with its password where it has one. | yes | wallabag/wallabag | tests, starts | app/config/services.yml:252 | no | app/config/env_fallback.yml:22 | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}, {"where": "template", "at": "docker/php/env.example:2", "how": "literal"}]` | queued imports with Redis |
| RABBITMQ_URL | Address of RabbitMQ, with its user and password. | yes | wallabag/wallabag | tests, starts | app/config/config.yml:250 | no | app/config/env_fallback.yml:23 | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}]` | queued imports with RabbitMQ |
| WALLABAG_RABBITMQ_PREFETCH_COUNT | Messages a RabbitMQ consumer takes at a time. | no | wallabag/wallabag | starts | app/config/config.yml:327 | no | app/config/env_fallback.yml:12 | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}]` |  |
| MAILER_DSN | Transport of the outgoing mail; the dev and test configurations write their own. | yes | wallabag/wallabag | starts | app/config/config.yml:42 | no | app/config/env_fallback.yml:5 | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}]` | outgoing e-mail |
| SENTRY_DSN | Address of the Sentry project. | yes | wallabag/wallabag | starts | app/config/config_prod.yml:24 | no | app/config/env_fallback.yml:13 | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}]` | error tracking |
| DEFAULT_LOCALE | Default language. | no | wallabag/wallabag | starts, tests, prepares | app/config/config.yml:26 | no | app/config/env_fallback.yml:3 | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}]` |  |
| WALLABAG_BASE_URL | Public address of the instance. | no | wallabag/wallabag | starts, tests | app/config/config.yml:39 | no | app/config/env_fallback.yml:4 | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}, {"where": "compose", "at": "compose.yaml:9", "how": "reference"}]` |  |
| WALLABAG_REGISTRATION_ENABLED | Opens the registration page. | no | wallabag/wallabag | starts, tests | app/config/config.yml:73 | no | app/config/env_fallback.yml:6 | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}]` | public registration |
| WALLABAG_CAPTCHA_ENABLED | Adds a captcha to the account forms. | no | wallabag/wallabag | starts, tests | app/config/services.yml:39 | no | app/config/env_fallback.yml:7 | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}]` | captcha of the account forms |
| WALLABAG_CONFIRMATION_ENABLED | Asks a new user to confirm the address. | no | wallabag/wallabag | starts, tests | app/config/config.yml:207 | no | app/config/env_fallback.yml:8 | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}]` | confirmation e-mail of a registration |
| WALLABAG_COMPROMISED_PASSWORD_CHECK_ENABLED | Checks new passwords against the known leaks. | no | wallabag/wallabag | starts | app/config/config.yml:25 | no | app/config/services.yml:10 | `[{"where": "env file", "at": ".env", "how": "literal"}]` | check of compromised passwords |
| WALLABAG_FROM_EMAIL | Sender of the account e-mails. | no | wallabag/wallabag | starts | app/config/config.yml:209 | no | app/config/env_fallback.yml:9 | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}]` |  |
| WALLABAG_SERVER_NAME | Name shown by the authenticator apps. | no | wallabag/wallabag | starts | app/config/config.yml:237 | no | app/config/env_fallback.yml:10 | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}]` |  |
| WALLABAG_TWOFACTOR_SENDER | Sender of the sign-in codes. | no | wallabag/wallabag | starts | app/config/config.yml:242 | no | app/config/env_fallback.yml:11 | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}]` |  |
| WALLABAG_LOG_LEVEL | Level of the production log. | no | wallabag/wallabag | starts | app/config/config_prod.yml:19 | no | app/config/services.yml:8 | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}]` |  |
| WALLABAG_USER_AGENT | User agent of the fetched pages. | no | wallabag/wallabag | starts | app/config/services.yml:212 | no | app/config/env_fallback.yml:14 | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}]` |  |
| WALLABAG_OAUTH_ACCESS_TOKEN_LIFETIME | Seconds an API access token lives. | no | wallabag/wallabag | starts | app/config/config.yml:224 | no | app/config/env_fallback.yml:15 | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}]` |  |
| WALLABAG_OAUTH_REFRESH_TOKEN_LIFETIME | Seconds an API refresh token lives. | no | wallabag/wallabag | starts | app/config/config.yml:223 | no | app/config/env_fallback.yml:16 | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}]` |  |
| WALLABAG_TABLE_PREFIX | Prefix of the tables. | no | wallabag/wallabag | tests, starts, prepares | app/config/services.yml:25 | no | app/config/env_fallback.yml:17 | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}, {"where": "ci", "at": ".github/workflows/continuous-integration.yml:255", "how": "literal"}]` |  |
| WALLABAG_SESSION_COOKIE_NAME | Name of the session cookie. | no | wallabag/wallabag | starts | app/config/config.yml:29 | no | app/config/env_fallback.yml:18 | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "compose", "at": "compose.yaml:10", "how": "reference"}]` |  |
| WALLABAG_REMEMBER_ME_COOKIE_NAME | Name of the remember-me cookie. | no | wallabag/wallabag | starts | app/config/security.yml:48 | no | app/config/env_fallback.yml:19 | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "compose", "at": "compose.yaml:11", "how": "reference"}]` |  |
| WALLABAG_TRUSTED_DEVICE_COOKIE_NAME | Name of the cookie of a trusted device. | no | wallabag/wallabag | starts | app/config/config.yml:229 | no | app/config/env_fallback.yml:20 | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "compose", "at": "compose.yaml:12", "how": "reference"}]` |  |
| WALLABAG_ARTICLE_REPORTING_URL | Address that receives the reports of a badly displayed article. | no | wallabag/wallabag | starts, prepares | app/config/wallabag.yml:3 | no | app/config/wallabag.yml:2 | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}]` |  |
| WALLABAG_SITE_CONFIG_FOLDERS | Folders with the site configurations of the administrator. | no | wallabag/wallabag | starts | app/config/services.yml:11 | no | app/config/services.yml:9 | `[{"where": "docs", "at": "doc/content/admin/parameters.md:61", "how": "empty"}]` | own extraction rules per site |
| CI | Keeps the output of the test bootstrap quiet; the CI service sets it. | no | wallabag/wallabag | tests | tests/functions.php:62 | no |  |  |  |
| SYMFONY_DEPRECATIONS_HELPER | How many deprecations make the tests fail, and the log of the rest. | no | wallabag/wallabag | tests | phpunit.xml.dist:31 | no | phpunit.xml.dist:31 | `[{"where": "ci", "at": ".github/workflows/continuous-integration.yml:103", "how": "reference"}, {"where": "ci", "at": ".github/workflows/continuous-integration.yml:152", "how": "reference"}, {"where": "ci", "at": ".github/workflows/continuous-integration.yml:201", "how": "reference"}, {"where": "script", "at": "phpunit.xml.dist:31", "how": "literal"}]` |  |
| WALLABAG_SYMFONY_DEPRECATIONS_HELPER_BASE | Base value of the deprecation policy in the CI. | no |  | tests | .github/workflows/continuous-integration.yml:103 | no |  | `[{"where": "ci", "at": ".github/workflows/continuous-integration.yml:14", "how": "literal"}]` |  |
| DOCTRINE_DEPRECATIONS | Turns off the deprecation notices of Doctrine; its library reads it. | no |  | tests | .github/workflows/continuous-integration.yml:12 | no |  | `[{"where": "ci", "at": ".github/workflows/continuous-integration.yml:12", "how": "literal"}]` |  |
| PGPASSWORD | Password of the PostgreSQL client commands of the CI. | yes |  | prepares | .github/workflows/continuous-integration.yml:84 | yes |  | `[{"where": "ci", "at": ".github/workflows/continuous-integration.yml:15", "how": "literal"}]` |  |
| COMPOSER_TOKEN | GitHub token that the PHP setup action gives to Composer. | yes |  | tests, release | .github/workflows/continuous-integration.yml:16 | no |  | `[{"where": "ci", "at": ".github/workflows/continuous-integration.yml:16", "how": "secret"}, {"where": "ci", "at": ".github/workflows/coding-standards.yml:33", "how": "secret"}, {"where": "ci", "at": ".github/workflows/translations.yml:36", "how": "secret"}, {"where": "ci", "at": ".github/workflows/upload-release-package.yml:34", "how": "secret"}]` |  |
| CODECOV_TOKEN | Token of the Codecov uploads. | yes | wallabag | builds | webpack.config.js:36 | no |  | `[{"where": "ci", "at": ".github/workflows/continuous-integration.yml:721", "how": "secret"}]` | upload of the bundle analysis |
| NODE_ENV | Environment of Encore when the configuration is read outside its own command. | no | wallabag | builds | webpack.config.js:6 | no | webpack.config.js:6 |  |  |
| ENV | Environment of the make targets: prod, dev or test. | no |  | prepares, builds, release | Makefile:8 | no | Makefile:8 |  |  |
| VERSION | Tag or branch to package. | no |  | release | Makefile:121 | yes |  | `[{"where": "ci", "at": ".github/workflows/upload-release-package.yml:42", "how": "variable"}]` |  |
| COMPOSER_MEMORY_LIMIT | Memory limit of Composer in the release script. | no |  | release | scripts/release.sh:15 | no |  | `[{"where": "script", "at": "scripts/release.sh:15", "how": "literal"}]` |  |
| PORT | Host port of the development stack. | no |  | starts | compose.yaml:42 | no | compose.yaml:42 | `[{"where": "docs", "at": ".github/CONTRIBUTING.md:18", "how": "literal"}]` |  |
| COMPOSE_PROJECT_NAME | Name of the Compose project, to run several stacks; Docker Compose reads it. | no |  | starts | .github/CONTRIBUTING.md:25 | no |  | `[{"where": "docs", "at": ".github/CONTRIBUTING.md:28", "how": "literal"}]` |  |
| PHP_MEMORY_LIMIT | Memory limit of PHP in the container. | no |  | starts | docker/php/config/wallabag-php.ini:1 | no | docker/php/config/wallabag-php.ini:1 |  |  |
| PHP_MAX_EXECUTION_TIME | Execution time limit of PHP in the container. | no |  | starts | docker/php/config/wallabag-php.ini:3 | no | docker/php/config/wallabag-php.ini:3 |  |  |
| PHP_TIMEZONE | Time zone of PHP in the container. | no |  | starts | docker/php/config/wallabag-php.ini:5 | no | docker/php/config/wallabag-php.ini:5 |  |  |
| PHP_SESSION_HANDLER | Session handler of PHP in the container. | no |  | starts | docker/php/config/wallabag-php.ini:7 | no | docker/php/config/wallabag-php.ini:7 | `[{"where": "template", "at": "docker/php/env.example:4", "how": "literal"}]` |  |
| PHP_SESSION_SAVE_PATH | Where PHP keeps the sessions in the container. | no |  | starts | docker/php/config/wallabag-php.ini:8 | no | docker/php/config/wallabag-php.ini:8 | `[{"where": "template", "at": "docker/php/env.example:3", "how": "literal"}]` |  |
| TRUSTED_PROXIES | Proxies to trust; only the template names it, no code of the project found reads it. | no |  | starts | compose.yaml:33 | no |  | `[{"where": "template", "at": "docker/php/env.example:5", "how": "literal"}]` |  |
| XDEBUG_MODE | Mode of Xdebug: off for the tests and the checks, debug in the optional file of the container. | no |  | tests, debug | Makefile:14 | no |  | `[{"where": "script", "at": "Makefile:14", "how": "literal"}, {"where": "env file", "at": "docker/php/xdebug", "how": "literal"}]` |  |
| XDEBUG_CONFIG | Where Xdebug connects; the Compose line that loads the file is commented. | no |  | debug | compose.yaml:36 | no |  | `[{"where": "env file", "at": "docker/php/xdebug", "how": "literal"}]` |  |
| BLACKFIRE_SERVER_ID | Identifier of the Blackfire server account; the Compose lines are commented. | yes |  | starts | compose.yaml:86 | no |  | `[{"where": "template", "at": "docker/php/blackfire.example:1", "how": "literal"}]` | Blackfire profiling |
| BLACKFIRE_SERVER_TOKEN | Key of the Blackfire server account. | yes |  | starts | compose.yaml:86 | no |  | `[{"where": "template", "at": "docker/php/blackfire.example:2", "how": "literal"}]` | Blackfire profiling |
| BLACKFIRE_CLIENT_ID | Identifier of the Blackfire client account. | yes |  | starts | compose.yaml:38 | no |  | `[{"where": "template", "at": "docker/php/blackfire.example:3", "how": "literal"}]` | Blackfire profiling |
| BLACKFIRE_CLIENT_TOKEN | Key of the Blackfire client account. | yes |  | starts | compose.yaml:38 | no |  | `[{"where": "template", "at": "docker/php/blackfire.example:4", "how": "literal"}]` | Blackfire profiling |
| MYSQL_ROOT_PASSWORD | Root password of the optional MariaDB container. | yes |  | starts, prepares | compose.yaml:67 | no |  | `[{"where": "env file", "at": "docker/mariadb/env", "how": "literal"}]` | MariaDB as database |
| MYSQL_DATABASE | Database of the optional MariaDB container. | no |  | starts | compose.yaml:67 | no |  | `[{"where": "env file", "at": "docker/mariadb/env", "how": "literal"}]` | MariaDB as database |
| POSTGRES_USER | User of the optional PostgreSQL container. | no |  | starts | compose.yaml:53 | no |  | `[{"where": "env file", "at": "docker/postgres/env", "how": "literal"}]` | PostgreSQL as database |
| POSTGRES_PASSWORD | Password of the optional PostgreSQL container. | yes |  | starts | compose.yaml:53 | no |  | `[{"where": "env file", "at": "docker/postgres/env", "how": "literal"}]` | PostgreSQL as database |
| POSTGRES_DB | Database of the optional PostgreSQL container. | no |  | starts | compose.yaml:53 | no |  | `[{"where": "env file", "at": "docker/postgres/env", "how": "literal"}]` | PostgreSQL as database |
| HUGO_VERSION | Version of Hugo that Netlify installs. | no |  | builds | doc/netlify.toml:6 | no | doc/netlify.toml:6 | `[{"where": "deployment", "at": "doc/netlify.toml:6", "how": "literal"}]` |  |
| GO_VERSION | Version of Go that Netlify installs. | no |  | builds | doc/netlify.toml:7 | no | doc/netlify.toml:7 | `[{"where": "deployment", "at": "doc/netlify.toml:7", "how": "literal"}]` |  |
| DEPLOY_PRIME_URL | Address of a preview; Netlify gives it. | no |  | builds | doc/netlify.toml:13 | yes |  |  |  |
| CACHED_COMMIT_REF | Last built commit, to skip a build; Netlify gives it. | no |  | builds | doc/netlify.toml:2 | no |  |  |  |
| COMMIT_REF | Commit to build; Netlify gives it. | no |  | builds | doc/netlify.toml:2 | no |  |  |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| wallabag/wallabag | Log in | form | fos_user_security_check | The first administrator that the installer creates; it asks for the name and the password and proposes a default of each. | templates/bundles/FOSUserBundle/Security/login.html.twig:4 | app/config/security.yml:42 | `{"from": "seed", "env": [], "at": "src/Command/InstallCommand.php:332", "user": "wallabag", "documented_in": "doc/content/admin/installation/installation.md:63"}` | starts of wallabag/wallabag, Entry saving from the site, User creation by the administrator, Instance settings change |
| wallabag/wallabag | Log in | form | fos_user_security_check | The administrator of the development fixtures, created only when there is no user yet. | templates/bundles/FOSUserBundle/Security/login.html.twig:4 | app/config/security.yml:42 | `{"from": "seed", "env": [], "at": "fixtures/UserFixtures.php:31", "user": "wallabag"}` | starts of wallabag/wallabag |
| wallabag/wallabag | Log in | form | fos_user_security_check | The administrator of the test database. | templates/bundles/FOSUserBundle/Security/login.html.twig:4 | app/config/security.yml:42 | `{"from": "fixture", "env": [], "at": "tests/fixtures/Doctrine/UserFixtures.php:16", "user": "admin"}` | tests of wallabag/wallabag |
| wallabag/wallabag | Log in | form | fos_user_security_check | A plain user of the test database. | templates/bundles/FOSUserBundle/Security/login.html.twig:4 | app/config/security.yml:42 | `{"from": "fixture", "env": [], "at": "tests/fixtures/Doctrine/UserFixtures.php:28", "user": "bob"}` | tests of wallabag/wallabag |
| wallabag/wallabag | Log in | form | fos_user_security_check | A user of the test database without entries. | templates/bundles/FOSUserBundle/Security/login.html.twig:4 | app/config/security.yml:42 | `{"from": "fixture", "env": [], "at": "tests/fixtures/Doctrine/UserFixtures.php:39", "user": "empty"}` | tests of wallabag/wallabag |
| wallabag/wallabag | Create an account | form | fos_user_registration_register | A person registers when WALLABAG_REGISTRATION_ENABLED is on, and confirms by e-mail when WALLABAG_CONFIRMATION_ENABLED is on. | templates/bundles/FOSUserBundle/Registration/register_content.html.twig:3 | src/Event/Listener/RegistrationListener.php:31 | `{"from": "registration", "env": [], "at": "app/config/config.yml:201"}` | Account registration |
| wallabag/wallabag | Two-factor authentication | form | 2fa_login_check | The code of a user who turned a second factor on; a new account has none, so a local run meets this page only after that. | templates/Authentication/form.html.twig:5 | app/config/security.yml:58 | `{"from": "none", "env": [], "at": "src/Controller/ConfigController.php:407"}` | Sign-in with a second factor |
| wallabag/wallabag |  | token | FOSOAuthServerBundle | A client of the REST API exchanges its credentials and those of a user for a bearer token; the client is created by a console command, or by the user in API clients management. | app/config/routing.yml:22 | app/config/security.yml:31 | `{"from": "seed", "env": [], "at": "src/Command/CreateApiClientCommand.php:98", "documented_in": "doc/content/admin/console_commands.md:73"}` | OAuth token grant, API request authorization, Entry saving by the API |
| wallabag/wallabag |  | token | /feed/{username} | The feeds and the OPDS catalog take the user name and a feed token in the address; a signed-in user creates the token in Config. | src/Controller/FeedController.php:35 | src/ParamConverter/UsernameFeedTokenConverter.php:86 | `{"from": "none", "env": [], "at": "src/Controller/ConfigController.php:440"}` | Feed reading, OPDS catalog browsing, OPDS book download |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| the code behind sign-in, registration, reset, OAuth tokens, captcha, the instance settings page and the API documentation | it is in Symfony bundles (FOSUserBundle, FOSOAuthServerBundle, SchebTwoFactorBundle, GregwarCaptchaBundle, CraueConfigBundle, NelmioApiDocBundle) that are not in the checkout: their arrows cite the configuration that mounts them |
| the schedule of the queue workers | the documentation says to run them from cron (doc/content/admin/asynchronous.md); no file of the project declares a schedule or a service unit |
| Blackfire has no node | only a commented service of compose.yaml, the probe in docker/php/Dockerfile and an example of environment file name it: developer tooling |
| the profile and change password pages of FOSUserBundle have no node | the bundle's routes mount them (app/config/routing.yml:18) and the template of the password page is overridden, but no page of the project links to them |
| whether Netlify publishes on each push | doc/netlify.toml holds only the build; the site's settings are on Netlify |
| the address opened by the wrong display report has no node | it is a mailto or an https address given by WALLABAG_ARTICLE_REPORTING_URL, not a service the code names |
| the files AppCache.php and web/js/fos_js_routes.js are used by no page or class found | no file of the project names them: the routes of the pages come from the fos_js_routing_js route (templates/base.html.twig:44) |
| docs, licences, changelog, code of conduct and the linter settings of the root are owned only by the whole system | documentation and tooling: CHANGELOG.md, COPYING.md, phpstan.neon, rector.php and similar |

### Of the graph

| what | class |
| --- | --- |
| the routing files of FOSUserBundle, FOSOAuthServerBundle, GregwarCaptchaBundle and FOSJsRoutingBundle are not in the checkout, only their import is: of the 14 routes listed, the paths /login, /logout, /register/, /oauth/v2/token and /_captcha/generate-captcha are written by the tests, the security configuration or the documentation; the 8 with path_from bundle are named by a page of the project and take the path the bundle documents; 8 more that no file names (the registration and reset confirmation pages, the profile pages, GET of the token route) are left out | vendor_routes |
| the handlers of the bundle routes (sign-in, registration, reset, profile, token, settings, second factor, API documentation, captcha, js routing) are in vendor, not in the checkout | vendor_handler |
| two Route attributes sit on abstract controllers (src/Controller/Import/BrowserController.php:25 /import/browser and src/Controller/Import/HtmlController.php:25 /import/html): the attribute loader skips abstract classes and every subclass overrides the method with its own Route, so they are not routes | route_on_abstract_class |
| src/Controller/ConfigController.php:368 holds a Route of /config/otp/app/cancel over a method that is commented out: it is not a route | commented_route |
| a page names its route by name (path, url, generateUrl, Routing.generate), never by path: each caller is joined through the route name | route_by_name |
| some callers take the name of the route from a variable: path(import.url) in templates/Import/index.html.twig:26 (joined through getUrl of each importer), url(type) in templates/Entry/entries.xml.twig:7 (unread, starred, archive, all) and the default homepage in src/Controller/EntryController.php:58 (not joined) | dynamic_route_name |
| the deletions of users, site credentials and instance rules are HTML forms that post _method=DELETE (http_method_override in app/config/config.yml:37), built by createDeleteForm in the controller | method_override |
| forms of Symfony have no address in the template when they post to their own page: the route is the one of the page | implicit_form_action |
| the redirects after a form (redirectToRoute, generateUrl in controllers, the page links of Pagerfanta, the previous and next links of the feeds) are not joined one by one, about 40 places, except the ones that are the only caller of a route | not_enumerated |
| the REST API has no caller in the project: its clients are other repositories; the development tooling bar (_wdt, _profiler, _error of app/config/routing_dev.yml) is left out | callers_outside |
| the producer of an importer is chosen at run time by two settings of the database: RabbitMQ first, then Redis, else the import runs inside the request | runtime_choice |
| the repositories hold most reads: stores name the repository class and the main readers, not each of its query methods | not_enumerated |
| tokens, registration, reset and instance settings are written by code of the bundles, so those stores have no writer in the checkout | vendor_writer |
| web/js/fos_js_routes.js is an old dump of the routes (it still holds /import/pocket/auth): no page loads it | stale_file |
| LoginFormAuthenticator.getExtraFields and the request_html function of AuthenticatorProvider are not called by any code found: login posts only the name and the password | unreached_code |
| the search and new-entry forms are controllers rendered inside the layout (render(controller(...))): they are listed as fragments, not as routes called | fragment |
| .composer-auth.json is a file of credentials by its name: it was not opened, and no file of the project names it | file_of_secrets |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| wallabag/wallabag | no test drives Web application in a browser | the functional suite uses Symfony's in-process client (tests/functional/WallabagTestCase.php:25) | no_ui_tests |
| wallabag | no tests of the scripts | package.json declares no test script and no test file is in assets | no_tests |
| wallabag | the front end is not started on its own | Encore builds or watches files that the PHP site serves; no dev server is configured | not_started |
| github.com/wallabag/wallabag/doc | no tests of the documentation site | only Markdown pages and the Hugo settings are there | no_tests |
| github.com/wallabag/wallabag/doc | no test drives Documentation site | no test of the documentation is declared | no_ui_tests |
| wallabag/wallabag | no debug command | Xdebug is in the image and an optional file of its variables is tracked, but the Compose line that loads it is commented (compose.yaml:36) and no launch configuration is in the project | no_debug |
| wallabag | no debug command | the module is not started | no_debug |
| github.com/wallabag/wallabag/doc | no debug command | Hugo has no attach convention | no_debug |
| github.com/wallabag/wallabag/doc | the port of hugo server | no file of the project names it: it is Hugo's default | port_not_declared |
| wallabag/wallabag | php-cs-fixer, phpstan (and its baseline), twigcs, composer validate, composer normalize, composer-dependency-analyser, lint:yaml of the translations, doctrine:schema:validate of the test bootstrap, make lint, make release, make deploy, make dev-docker-down, pg_isready | format, lint, release and stop (Makefile:85 to 127, the CS and Translations workflows, tests/bootstrap.php:49) | other_kind |
| wallabag | lint:js and lint:scss | lint (package.json, Makefile:109 and 112) | other_kind |
| wallabag/wallabag | make deploy runs bundle exec cap staging deploy | the Capistrano configuration and its Gemfile are not in the checkout (Makefile:127) | outside_repository |
| wallabag/wallabag | the file docker/php/env that the Compose stack needs | it is ignored by git; the contributor copies docker/php/env.example to it | outside_repository |
| wallabag/wallabag | .env | a tracked file of values: the names of its variables were read, its values were not | environment_file |
| wallabag/wallabag | .env.test | a tracked file of values: the names of its variables were read, its values were not | environment_file |
|  | docker/mariadb/env | a tracked file of values: the names of its variables were read, its values were not | environment_file |
|  | docker/postgres/env | a tracked file of values: the names of its variables were read, its values were not | environment_file |
|  | docker/php/xdebug | a tracked file of values (two Xdebug variables, no credential): its values were printed once while it was found, and none is written here | environment_file |
| wallabag/wallabag | the MySQL root password in the CI setup step | .github/workflows/continuous-integration.yml:77 and 301, 515, .github/workflows/coding-standards.yml:44: the value is replaced by $MYSQL_ROOT_PASSWORD in the command | secret_in_source |
| wallabag/wallabag | database addresses with a user and a password in the CI | .github/workflows/continuous-integration.yml:27 and 28, 252, 253, 476, 477, .github/workflows/coding-standards.yml:18 | secret_in_source |
| wallabag/wallabag | the password of the PostgreSQL client and the statement that creates the role in the CI | .github/workflows/continuous-integration.yml:15, 83, 307 and 521 | secret_in_source |
| wallabag/wallabag | the default RabbitMQ address holds a user and a password | app/config/env_fallback.yml:23 | secret_in_source |
| wallabag/wallabag | the password the installer proposes for the first administrator | src/Command/InstallCommand.php:323 | secret_in_source |
| wallabag/wallabag | the passwords of the development and test users | fixtures/UserFixtures.php:26, tests/fixtures/Doctrine/UserFixtures.php:17, 29 and 40 | secret_in_source |
| wallabag/wallabag | the other RUN lines of docker/php/Dockerfile have no entry: apt-get, the Node repository, the Blackfire probe and client, folders and users | they prepare the image, not the project; the ones that install the compiler extensions and the package manager are entries | not_established |
| wallabag/wallabag | what .composer-auth.json holds and who reads it | a file of credentials by its name: not opened; no file of the project names it | not_established |
| wallabag/wallabag | whether the integration and functional suites pass without internet | several tests fetch pages through the content proxy; nothing was run | not_established |
