# Symfony Demo (`symfony-demo`)

Written by `python tests/references/case_pages.py` from the references in `examples/symfony-demo/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/symfony/demo |
| commit | f42980c690b4bf335fa41bbafdb075bb67b719c2 |
| licence | MIT |
| why | Symfony application with no package.json: the front end comes from an import map and Composer bundles, and the only store is SQLite |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 51 |
| flows | 30 |
| flow steps | 111 |
| modules | 1 |
| entry points | 150 |
| routes joined to callers | 91 |
| external calls | 9 |
| stores | 11 |
| declared commands | 25 |
| proposed commands | 0 |
| environment variables | 14 |
| of which secret | 2 |
| logins | 5 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode | routes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Symfony Demo | altro |  |  |  | The Symfony Demo Application: a reference blog with a public part, an admin backend and console commands, written to show the Symfony best practices; one Symfony application over one SQLite database. | . | `[{"at": "composer.json:5", "has": "Symfony Demo Application"}, {"at": "templates/base.html.twig:12", "has": "Symfony Demo application"}]` |  |  |  |  |  |  |
| Visitor | attore | external |  |  | Whoever opens the site without signing in: reads the welcome page, the blog posts, the RSS feed and the search, and can look at the source code of each page. |  | `[{"at": "templates/default/homepage.html.twig:27", "has": "path('blog_index')"}, {"at": "templates/blog/post_show.html.twig:33", "has": "path('security_login'"}]` | templates/default/homepage.html.twig, templates/base.html.twig |  |  |  |  |  |
| Registered user | attore | external |  |  | A signed-in user with ROLE_USER: publishes comments, edits the own profile and changes the own password. |  | `[{"at": "src/Controller/UserController.php:34", "has": "IsGranted(User::ROLE_USER)"}, {"at": "src/Controller/BlogController.php:107", "has": "IsGranted('IS_AUTHENTICATED')"}]` | src/Controller/UserController.php, src/Entity/User.php |  |  |  |  |  |
| Administrator | attore | external |  |  | A signed-in user with ROLE_ADMIN (which includes ROLE_USER): writes, edits and deletes the own posts in the backend. |  | `[{"at": "src/Controller/Admin/BlogController.php:42", "has": "IsGranted(User::ROLE_ADMIN)"}, {"at": "config/packages/security.yaml:66", "has": "ROLE_ADMIN: ROLE_USER"}]` | src/Controller/Admin/BlogController.php, config/packages/security.yaml |  |  |  |  |  |
| Developer | attore | external |  |  | Whoever installs and runs the project: runs Composer, the console commands and the tests, and opens the pull requests the workflows check. |  | `[{"at": "src/Command/AddUserCommand.php:37", "has": "php bin/console app:add-user"}, {"at": "README.md:38", "has": "composer install"}]` | README.md, src/Command/AddUserCommand.php |  |  |  |  |  |
| Browser | dispositivo | external |  |  | The web browser that shows the server-rendered pages and runs the JavaScript of the import map (Stimulus, Bootstrap, the live search). |  | `[{"at": "templates/base.html.twig:22", "has": "importmap('app')"}, {"at": "templates/base.html.twig:10", "has": "name=\"viewport\""}]` | templates/base.html.twig, importmap.php |  |  |  |  |  |
| GitHub | servizio o API | external |  |  | GitHub: it hosts the repository, runs the three workflows of .github/workflows and receives the issue the daily workflow opens when an installation fails. |  | `[{"at": ".github/workflows/end_to_end_tests.yaml:221", "has": "github.rest.issues.create"}, {"at": ".github/workflows/end_to_end_tests.yaml:124", "has": "https://github.com/symfony/demo.git"}]` | .github/workflows/tests.yaml, .github/workflows/lint.yaml, .github/workflows/end_to_end_tests.yaml | github | provider | repository hosting, CI runner and issue tracker | workflow triggers (pull request, push, schedule, manual), a git clone over HTTPS and REST calls from actions/github-script |  |
| jsDelivr | servizio o API | external |  |  | The jsDelivr CDN: the browser loads from it the two hot-reload scripts, only when the page is served by FrankenPHP with hot reload on. |  | `[{"at": "templates/base.html.twig:30", "has": "https://cdn.jsdelivr.net/npm/idiomorph"}, {"at": "templates/base.html.twig:27", "has": "FRANKENPHP_HOT_RELOAD"}]` | templates/base.html.twig |  | provider | CDN of the hot-reload scripts used in development | script tags the browser loads when the server variable FRANKENPHP_HOT_RELOAD is set |  |
| Blog | applicazione |  | Symfony Demo |  | The public part of the site: welcome page, list of posts, post page with comments, search, RSS feed, sign-in and the pages of the signed-in user; it also holds what every page shares (layout, security, locale, error pages). | src/Controller/BlogController.php, src/Controller/SecurityController.php, src/Controller/UserController.php, src/EventSubscriber, src/Event, src/Twig, src/Security, src/Repository, src/Pagination, src/Form/CommentType.php, src/Form/UserType.php, src/Form/ChangePasswordType.php, src/Kernel.php, templates/base.html.twig, templates/blog, templates/default, templates/security, templates/user, templates/components, templates/debug, templates/bundles, public, config, translations | `[{"at": "src/Controller/BlogController.php:39", "has": "#[Route('/blog')]"}, {"at": "public/index.php:8", "has": "new Kernel("}]` |  |  |  |  |  |  |
| Navigation bar | schermata |  | Blog | Browser | The layout of every page but the welcome page: the Symfony Demo brand, Homepage, Backend (administrators only), Search, the user menu with Account and Logout, the language selector, the flash messages, the About box of the sidebar and the footer. | templates/base.html.twig, templates/default/_language_selector.html.twig, templates/default/_flash_messages.html.twig, templates/blog/about.html.twig, src/Twig/AppExtension.php | `[{"at": "templates/base.html.twig:52", "has": "path('blog_index')"}, {"at": "templates/default/_language_selector.html.twig:15", "has": "Choose your language"}]` |  |  |  |  |  |  |
| Welcome page | schermata |  | Blog | Browser | The home page of the site («Welcome to the Symfony Demo application»): the language selector and the two buttons Browse application and Browse backend. A route of config/routes.yaml renders its template with no controller of the project. | templates/default/homepage.html.twig, config/routes.yaml | `[{"at": "config/routes.yaml:18", "has": "template: default/homepage.html.twig"}, {"at": "templates/default/homepage.html.twig:14", "has": "title.homepage"}]` |  |  |  |  |  | GET /{_locale} |
| Blog homepage | schermata |  | Blog | Browser | The list of the published posts (menu «Homepage»), ten per page, newest first, optionally of one tag: title, date, author, summary and tags of each post, the pagination and the link to the RSS feed. | src/Controller/BlogController.php::index, templates/blog/index.html.twig, templates/blog/_post.html.twig, templates/blog/_post_tags.html.twig, templates/blog/_rss.html.twig, src/Pagination/Paginator.php | `[{"at": "src/Controller/BlogController.php:48", "has": "name: 'blog_index'"}, {"at": "templates/blog/index.html.twig:6", "has": "paginator.results"}]` |  |  |  |  |  | GET /{_locale}/blog/, GET /{_locale}/blog/page/{page} |
| Blog post | schermata |  | Blog | Browser | The page of one post: title, date, author, content rendered from Markdown, tags, the comments and, for a signed-in user, the form «Add a comment»; a comment that fails validation shows the comment error page. | src/Controller/BlogController.php::postShow, src/Controller/BlogController.php::commentNew, src/Controller/BlogController.php::commentForm, templates/blog/post_show.html.twig, templates/blog/_comment_form.html.twig, templates/blog/comment_form_error.html.twig, src/Form/CommentType.php | `[{"at": "src/Controller/BlogController.php:80", "has": "name: 'blog_post'"}, {"at": "src/Controller/BlogController.php:106", "has": "name: 'comment_new'"}]` |  |  |  |  |  | GET /{_locale}/blog/posts/{slug}, POST /{_locale}/blog/comment/{postSlug}/new |
| Search | schermata |  | Blog | Browser | The search page (menu «Search»): one field, and under it the posts whose title holds one of the words typed, refreshed while typing by the live component. | src/Controller/BlogController.php::search, templates/blog/search.html.twig | `[{"at": "src/Controller/BlogController.php:161", "has": "name: 'blog_search'"}, {"at": "templates/blog/search.html.twig:10", "has": "<twig:BlogSearch"}]` |  |  |  |  |  | GET /{_locale}/blog/search |
| Live search component | servizio o API |  | Blog |  | The BlogSearch live component: the browser sends it the query at every change and it answers the re-rendered list of matching posts, through the route the LiveComponent bundle adds under /{_locale}/_components. | src/Twig/Components/BlogSearch.php, templates/components/BlogSearch.html.twig, config/routes/ux_live_component.yaml, assets/controllers.json | `[{"at": "src/Twig/Components/BlogSearch.php:27", "has": "#[AsLiveComponent]"}, {"at": "config/routes/ux_live_component.yaml:3", "has": "/{_locale}/_components"}]` |  |  |  |  |  |  |
| RSS feed | servizio o API |  | Blog |  | The feed «Symfony Demo blog»: the latest posts as RSS XML, from the same controller action as the list of posts. | src/Controller/BlogController.php::index, templates/blog/index.xml.twig | `[{"at": "src/Controller/BlogController.php:49", "has": "name: 'blog_rss'"}, {"at": "templates/blog/index.xml.twig:15", "has": "url('blog_post'"}]` |  |  |  |  |  | GET /{_locale}/blog/rss.xml |
| Secure Sign in | schermata |  | Blog | Browser | The login page («Secure Sign in»): username, password, remember me, and a help table of the sample accounts with a button that prefills each of them. | src/Controller/SecurityController.php, templates/security/login.html.twig, assets/controllers/login-controller.js | `[{"at": "src/Controller/SecurityController.php:38", "has": "name: 'security_login'"}, {"at": "templates/security/login.html.twig:22", "has": "title.login"}]` |  |  |  |  |  | GET /{_locale}/login, POST /{_locale}/login |
| Edit user | schermata |  | Blog | Browser | The account page of the signed-in user (menu «Account», title «Edit user»): the username, shown but not editable, the full name and the e-mail, and the link to the change of password. | src/Controller/UserController.php::edit, templates/user/edit.html.twig, src/Form/UserType.php | `[{"at": "src/Controller/UserController.php:37", "has": "name: 'user_edit'"}, {"at": "templates/user/edit.html.twig:6", "has": "title.edit_user"}]` |  |  |  |  |  | GET /{_locale}/profile/edit, POST /{_locale}/profile/edit |
| Change password | schermata |  | Blog | Browser | The page where the signed-in user types the current password and twice the new one; after the change the user is logged out. | src/Controller/UserController.php::changePassword, templates/user/change_password.html.twig, src/Form/ChangePasswordType.php | `[{"at": "src/Controller/UserController.php:60", "has": "name: 'user_change_password'"}, {"at": "src/Form/ChangePasswordType.php:54", "has": "hash_property_path"}]` |  |  |  |  |  | GET /{_locale}/profile/change-password, POST /{_locale}/profile/change-password |
| Security firewall | autenticazione |  | Blog |  | Symfony's security as the project configures it: the firewall main with the login form, remember me and logout, users loaded from the database by username, the role hierarchy, the CSRF tokens and the voter that lets only its author show, edit or delete a post. | config/packages/security.yaml, config/routes/security.yaml, config/packages/csrf.yaml, src/Security/PostVoter.php, assets/controllers/csrf_protection_controller.js | `[{"at": "config/packages/security.yaml:30", "has": "form_login:"}, {"at": "src/Security/PostVoter.php:64", "has": "$user === $post->getAuthor()"}]` |  |  |  |  |  |  |
| Comment notification | funzionalità |  | Blog |  | The subscriber of CommentCreatedEvent: it writes an e-mail to the author of the post with the link to the new comment and hands it to Symfony Mailer. | src/EventSubscriber/CommentNotificationSubscriber.php, src/Event/CommentCreatedEvent.php, config/packages/mailer.yaml | `[{"at": "src/EventSubscriber/CommentNotificationSubscriber.php:43", "has": "CommentCreatedEvent::class => 'onCommentCreated'"}, {"at": "src/EventSubscriber/CommentNotificationSubscriber.php:83", "has": "$this->mailer->send($email)"}]` |  |  |  |  |  |  |
| Preferred locale redirect | funzionalità |  | Blog |  | The listener of every request that, on the path / and unless the visitor comes from a page of the site itself, redirects to the welcome page in the language the browser prefers among the enabled locales. | src/EventSubscriber/RedirectToPreferredLocaleSubscriber.php | `[{"at": "src/EventSubscriber/RedirectToPreferredLocaleSubscriber.php:58", "has": "KernelEvents::REQUEST => 'onKernelRequest'"}, {"at": "src/EventSubscriber/RedirectToPreferredLocaleSubscriber.php:78", "has": "getPreferredLanguage"}]` |  |  |  |  |  |  |
| Source code viewer | schermata |  | Blog | Browser | The «Show code» button in the sidebar of every page but the welcome page and the comment error page, and its dialog «Source code used to render this page»: the code of the controller action and of the Twig template, highlighted, with links to the Symfony and Twig documentation. | src/Twig/SourceCodeExtension.php, src/EventSubscriber/ControllerSubscriber.php, templates/debug/source_code.html.twig, assets/js/highlight.js, assets/js/doclinks.js | `[{"at": "src/Twig/SourceCodeExtension.php:74", "has": "show_source_code"}, {"at": "templates/debug/source_code.html.twig:14", "has": "title.source_code"}]` |  |  |  |  |  |  |
| Controller and template files | filesystem |  | Blog |  | The project's own PHP controllers and Twig templates as files on disk: the source code viewer reads them at every page it is shown on. | src/Controller, templates | `[{"at": "src/Twig/SourceCodeExtension.php:98", "has": "file($fileName)"}, {"at": "src/Twig/SourceCodeExtension.php:156", "has": "getPath()"}]` |  |  |  |  |  |  |
| Error pages | schermata |  | Blog | Browser | The pages shown for an HTTP error (403, 404, 500 and the others), in the site's layout; a subscriber rewrites the message when the SQLite extension of PHP is missing. | templates/bundles/TwigBundle/Exception, src/EventSubscriber/CheckRequirementsSubscriber.php | `[{"at": "templates/bundles/TwigBundle/Exception/error404.html.twig:22", "has": "http_error_404.suggestion"}, {"at": "src/EventSubscriber/CheckRequirementsSubscriber.php:50", "has": "KernelEvents::EXCEPTION => 'handleKernelException'"}]` |  |  |  |  |  |  |
| Backend | applicazione |  | Symfony Demo |  | The admin backend under /admin/post, for administrators only: the list of the own posts and the pages that create, show, edit and delete a post. | src/Controller/Admin, templates/admin, assets/admin.js, assets/styles/admin.css, src/Form/PostType.php, src/Form/Type, src/Form/DataTransformer, templates/form | `[{"at": "src/Controller/Admin/BlogController.php:41", "has": "#[Route('/admin/post')]"}, {"at": "templates/admin/layout.html.twig:12", "has": "importmap(['app', 'admin'])"}]` |  |  |  |  |  |  |
| Post List | schermata |  | Backend | Browser | The home of the backend («Post List»): the posts of the signed-in administrator, newest first, with Show and Edit on each row and the button «Create a new post». | src/Controller/Admin/BlogController.php::index, templates/admin/blog/index.html.twig, templates/admin/layout.html.twig | `[{"at": "src/Controller/Admin/BlogController.php:57", "has": "name: 'admin_post_index'"}, {"at": "templates/admin/blog/index.html.twig:6", "has": "title.post_list"}]` |  |  |  |  |  | GET /{_locale}/admin/post/ |
| Post creation | schermata |  | Backend | Browser | The page «Post creation»: the post form with the buttons Create post and Save and create new. | src/Controller/Admin/BlogController.php::new, templates/admin/blog/new.html.twig | `[{"at": "src/Controller/Admin/BlogController.php:74", "has": "name: 'admin_post_new'"}, {"at": "templates/admin/blog/new.html.twig:6", "has": "title.post_new"}]` |  |  |  |  |  | GET /{_locale}/admin/post/new, POST /{_locale}/admin/post/new |
| Post details | schermata |  | Backend | Browser | The backend page that shows one post of the administrator (title, date, author, summary, content, tags), with Edit contents and Delete post. | src/Controller/Admin/BlogController.php::show, templates/admin/blog/show.html.twig | `[{"at": "src/Controller/Admin/BlogController.php:122", "has": "name: 'admin_post_show'"}, {"at": "templates/admin/blog/show.html.twig:24", "has": "path('admin_post_edit'"}]` |  |  |  |  |  | GET /{_locale}/admin/post/{id} |
| Edit post | schermata |  | Backend | Browser | The page «Edit post #id»: the post form filled with the post, Save changes, Show post and Delete post. | src/Controller/Admin/BlogController.php::edit, templates/admin/blog/edit.html.twig | `[{"at": "src/Controller/Admin/BlogController.php:137", "has": "name: 'admin_post_edit'"}, {"at": "templates/admin/blog/edit.html.twig:6", "has": "title.edit_post"}]` |  |  |  |  |  | GET /{_locale}/admin/post/{id}/edit, POST /{_locale}/admin/post/{id}/edit |
| Post deletion | servizio o API |  | Backend |  | The route the «Delete post» form posts to, after the confirmation dialog: it checks the CSRF token, clears the tags of the post, removes it and goes back to the list. | src/Controller/Admin/BlogController.php::delete, templates/admin/blog/_delete_form.html.twig, templates/blog/_delete_post_confirmation.html.twig | `[{"at": "src/Controller/Admin/BlogController.php:160", "has": "name: 'admin_post_delete'"}, {"at": "templates/admin/blog/_delete_form.html.twig:2", "has": "url('admin_post_delete'"}]` |  |  |  |  |  | POST /{_locale}/admin/post/{id}/delete |
| Post form | funzionalità |  | Backend |  | The form of a post shared by creation and editing: title, summary, content, publication date with a date picker, tags typed as a comma-separated list with autocomplete; it computes the slug of a new post from the title and turns the tag names into Tag entities, creating the new ones. | src/Form/PostType.php, src/Form/Type, src/Form/DataTransformer, templates/form/fields.html.twig, templates/admin/blog/_form.html.twig, assets/admin.js | `[{"at": "src/Form/PostType.php:80", "has": "$post->setSlug("}, {"at": "src/Form/DataTransformer/TagArrayToStringTransformer.php:69", "has": "new Tag($name)"}]` |  |  |  |  |  |  |
| Console commands | funzionalità |  | Symfony Demo |  | The commands the project adds to bin/console to manage the users from a terminal. | src/Command, bin/console, src/Utils/Validator.php | `[{"at": "bin/console:20", "has": "new Application($kernel)"}, {"at": "src/Command/AddUserCommand.php:52", "has": "name: 'app:add-user'"}]` |  |  |  |  |  |  |
| app:add-user | funzionalità |  | Console commands |  | The command that creates a user, or an administrator with --admin: it asks for the missing arguments, validates them, refuses a username or e-mail already taken and saves the user with the hashed password. | src/Command/AddUserCommand.php | `[{"at": "src/Command/AddUserCommand.php:52", "has": "name: 'app:add-user'"}, {"at": "src/Command/AddUserCommand.php:181", "has": "persist($user)"}]` |  |  |  |  |  |  |
| app:delete-user | funzionalità |  | Console commands |  | The command that deletes the user with a given username and logs the deletion. | src/Command/DeleteUserCommand.php | `[{"at": "src/Command/DeleteUserCommand.php:43", "has": "name: 'app:delete-user'"}, {"at": "src/Command/DeleteUserCommand.php:117", "has": "remove($user)"}]` |  |  |  |  |  |  |
| app:list-users | funzionalità |  | Console commands |  | The command (alias app:users) that prints the table of the most recent users and, with --send-to, also sends it by e-mail. | src/Command/ListUsersCommand.php | `[{"at": "src/Command/ListUsersCommand.php:43", "has": "name: 'app:list-users'"}, {"at": "src/Command/ListUsersCommand.php:134", "has": "$this->mailer->send($email)"}]` |  |  |  |  |  |  |
| SQLite database | database |  | Symfony Demo |  | The one store of the application: an SQLite file reached through Doctrine ORM, with the connection taken from DATABASE_URL and the schema given by the attributes of the four entities; the repository tracks the database file and the one of the tests. | src/Entity, config/packages/doctrine.yaml, data/database.sqlite, data/database_test.sqlite | `[{"at": "config/packages/doctrine.yaml:3", "has": "env(resolve:DATABASE_URL)"}, {"at": "composer.json:12", "has": "ext-pdo_sqlite"}, {"at": "src/EventSubscriber/CheckRequirementsSubscriber.php:25", "has": "uses by default an SQLite database"}]` |  |  |  |  |  |  |
| Post | entità |  | SQLite database | SQLite database | A blog post: title, unique slug, summary, Markdown content, publication date, author, its comments and up to four tags. | src/Entity/Post.php, src/Repository/PostRepository.php, store:sqlite/symfony_demo_post, store:sqlite/symfony_demo_post_tag | `[{"at": "src/Entity/Post.php:33", "has": "symfony_demo_post"}, {"at": "src/Entity/Post.php:77", "has": "symfony_demo_post_tag"}]` |  |  |  |  |  |  |
| Comment | entità |  | SQLite database | SQLite database | A comment of a user on a post: content, publication date, author and post. | src/Entity/Comment.php, store:sqlite/symfony_demo_comment | `[{"at": "src/Entity/Comment.php:30", "has": "symfony_demo_comment"}]` |  |  |  |  |  |  |
| Tag | entità |  | SQLite database | SQLite database | A tag of the posts: a unique name. | src/Entity/Tag.php, src/Repository/TagRepository.php, store:sqlite/symfony_demo_tag | `[{"at": "src/Entity/Tag.php:25", "has": "symfony_demo_tag"}]` |  |  |  |  |  |  |
| User | entità |  | SQLite database | SQLite database | An account: full name, unique username and e-mail, password hash and roles (ROLE_USER or ROLE_ADMIN). | src/Entity/User.php, src/Repository/UserRepository.php, store:sqlite/symfony_demo_user | `[{"at": "src/Entity/User.php:30", "has": "symfony_demo_user"}, {"at": "src/Entity/User.php:37", "has": "ROLE_ADMIN"}]` |  |  |  |  |  |  |
| Front-end assets | altro |  | Symfony Demo |  | The front end without Node: the two entry points app and admin of the import map, the Stimulus controllers, the Sass and CSS styles and the icons, served by Symfony's AssetMapper; the packages the import map lists by version are downloaded at installation. | assets, importmap.php, config/packages/asset_mapper.yaml, config/packages/symfonycasts_sass.yaml, config/packages/ux_icons.yaml | `[{"at": "importmap.php:16", "has": "./assets/app.js"}, {"at": "config/packages/symfonycasts_sass.yaml:3", "has": "assets/styles/app.scss"}]` |  |  |  |  |  |  |
| Application log | filesystem |  | Symfony Demo |  | The log file of the environment under var/log: in dev Monolog writes every message to it, in test only the messages that lead to an error; in prod the messages that lead to an error go to the standard error instead. | var/log | `[{"at": "config/packages/monolog.yaml:10", "has": "%kernel.logs_dir%/%kernel.environment%.log"}]` |  |  |  |  |  |  |
| Development tooling | altro |  | Symfony Demo |  | What installs, seeds, tests and checks the project at development time: the Composer scripts, the sample data, the PHPUnit suite, the dev container and the three GitHub workflows. | composer.json, composer.lock, symfony.lock, tests, phpunit.dist.xml, bin/phpunit, src/DataFixtures, .devcontainer, .github/workflows, phpstan.dist.neon, phpstan-baseline.neon, .php-cs-fixer.dist.php | `[{"at": "composer.json:98", "has": "\"scripts\""}, {"at": "phpunit.dist.xml:22", "has": "<directory>tests</directory>"}]` |  |  |  |  |  |  |
| Composer scripts | altro |  | Development tooling |  | The auto-scripts Composer runs after every install and update: rename .env.local.demo to .env.local, clear the cache, install the bundles' public files, download the packages of the import map and compile the Sass. | composer.json | `[{"at": "composer.json:99", "has": "auto-scripts"}, {"at": "composer.json:103", "has": "importmap:install"}]` |  |  |  |  |  |  |
| Sample data fixtures | funzionalità |  | Development tooling |  | The Doctrine fixtures of the dev and test environments: three sample users (two administrators and one user), nine tags and the sample posts with five comments each. | src/DataFixtures/AppFixtures.php | `[{"at": "src/DataFixtures/AppFixtures.php:35", "has": "public function load(ObjectManager $manager)"}, {"at": "config/bundles.php:12", "has": "DoctrineFixturesBundle"}]` |  |  |  |  |  |  |
| Test suite | altro |  | Development tooling |  | The PHPUnit tests: unit tests of the validator, the Twig extension and the tag transformer, tests of the console commands on the booted kernel and functional tests of the controllers with the in-process test client, each in a database transaction that is rolled back. | tests, phpunit.dist.xml, bin/phpunit, config/packages/dama_doctrine_test_bundle.yaml | `[{"at": "phpunit.dist.xml:45", "has": "DAMA\\DoctrineTestBundle\\PHPUnit\\PHPUnitExtension"}, {"at": "tests/Controller/BlogControllerTest.php:29", "has": "extends WebTestCase"}]` |  |  |  |  |  |  |
| Dev container | altro |  | Development tooling |  | The development container definition: Ubuntu with PHP 8.4 and the Symfony CLI, which installs the dependencies and, on attach, starts the local server and the Sass watcher. | .devcontainer/devcontainer.json | `[{"at": ".devcontainer/devcontainer.json:13", "has": "symfony server:start"}]` |  |  |  |  |  |  |
| Tests workflow | altro |  | Development tooling | GitHub | The workflow «Tests»: on every pull request and push to main it installs the dependencies and runs PHPUnit on Ubuntu (PHP 8.4 and 8.5), macOS and Windows. | .github/workflows/tests.yaml | `[{"at": ".github/workflows/tests.yaml:50", "has": "vendor/bin/phpunit"}]` |  |  |  |  |  |  |
| Lint workflow | altro |  | Development tooling | GitHub | The workflow «Lint»: on every pull request and push to main it runs PHP-CS-Fixer, the linters of Composer, YAML, Twig, XLIFF, translations, container and Doctrine mapping, composer audit and PHPStan. | .github/workflows/lint.yaml | `[{"at": ".github/workflows/lint.yaml:100", "has": "vendor/bin/phpstan analyze"}]` |  |  |  |  |  |  |
| End to End Tests workflow | lavoro a orario |  | Development tooling | GitHub | The workflow «End to End Tests», every day at 02:00 UTC or by hand: it installs the demo in the three documented ways, starts it with the Symfony CLI, fetches its home page and opens an issue when one of the three fails. | .github/workflows/end_to_end_tests.yaml | `[{"at": ".github/workflows/end_to_end_tests.yaml:6", "has": "cron: '0 2 * * *'"}, {"at": ".github/workflows/end_to_end_tests.yaml:42", "has": "http://127.0.0.1:8000/"}]` |  |  |  |  |  |  |

## 4. Flows

### Browsing of the blog posts

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Welcome page, Blog homepage, Tag, Post |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Blog homepage | GET /{_locale}/blog/ and GET /{_locale}/blog/page/{page} |
| controllo dell'interfaccia | Blog homepage | the menu Homepage, a tag badge, the pagination links |

**Effects**

| node | what |
| --- | --- |
| Blog homepage | the list of posts, ten per page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Welcome page | the click on Browse application | usa | templates/default/homepage.html.twig:27 | path('blog_index') |
| 2 | Welcome page | Blog homepage | the request for the first page of the posts | chiama | src/Controller/BlogController.php:48 | name: 'blog_index' |
| 3 | Visitor | Blog homepage | the page number and, if one is chosen, the tag | usa | templates/blog/index.html.twig:34 | path('blog_index_paginated', {page: i, tag: tagName}) |
| 4 | Tag | Blog homepage | the tag named in the query string | legge | src/Controller/BlogController.php:57 | $tags->findOneBy |
| 5 | Post | Blog homepage | the published posts of the page, newest first, with their authors and tags | legge | src/Controller/BlogController.php:60 | findLatest($page, $tag) |

### Reading of a blog post

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Blog homepage, Blog post, Post, Comment |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Blog post | GET /{_locale}/blog/posts/{slug} |
| controllo dell'interfaccia | Blog homepage | the title of a post in the list; the search results and the feed link to the same page |

**Effects**

| node | what |
| --- | --- |
| Blog post | the post with its content rendered from Markdown and its comments |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Blog homepage | the click on the title of a post | usa | templates/blog/_post.html.twig:3 | path('blog_post', {slug: post.slug}) |
| 2 | Blog homepage | Blog post | the slug of the chosen post | chiama | src/Controller/BlogController.php:80 | /posts/{slug:post} |
| 3 | Post | Blog post | the post with that slug, its author and its tags | legge | src/Controller/BlogController.php:81 | postShow(Post $post) |
| 4 | Comment | Blog post | the comments of the post, newest first, with their authors | legge | templates/blog/post_show.html.twig:45 | for comment in post.comments |

### Search of the blog posts

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Search, Live search component, Post |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Search | GET /{_locale}/blog/search?q= |
| controllo dell'interfaccia | Search | typing in the search field |

**Effects**

| node | what |
| --- | --- |
| Search | the matching posts, re-rendered under the field |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Search | the words typed in the search field | usa | templates/components/BlogSearch.html.twig:12 | data-model="query" |
| 2 | Search | Live search component | the query, at the first rendering and at every change of the field | chiama | templates/blog/search.html.twig:10 | <twig:BlogSearch query= |
| 3 | Post | Live search component | at most ten posts whose title holds one of the words of two letters or more, newest first | legge | src/Twig/Components/BlogSearch.php:54 | findBySearchQuery($this->query) |

### RSS feed of the blog posts

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Blog homepage, RSS feed, Tag, Post |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | RSS feed | GET /{_locale}/blog/rss.xml, also advertised in the head of every page |

**Effects**

| node | what |
| --- | --- |
| RSS feed | the RSS document with title, summary, link, date, author's e-mail address and tags of each post |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Blog homepage | the click on Blog Posts RSS in the sidebar | usa | templates/blog/_rss.html.twig:2 | path('blog_rss' |
| 2 | Blog homepage | RSS feed | the request for the feed, with the tag of the page if any | chiama | src/Controller/BlogController.php:49 | /rss.xml |
| 3 | Tag | RSS feed | the tag named in the query string, if any | legge | src/Controller/BlogController.php:57 | $tags->findOneBy |
| 4 | Post | RSS feed | the latest published posts | legge | src/Controller/BlogController.php:60 | findLatest($page, $tag) |

### Publication of a comment

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Registered user, Blog post, Security firewall, Post, Comment, Comment notification |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Blog post | the button Publish comment of the form Add a comment |
| rotta | Blog post | POST /{_locale}/blog/comment/{postSlug}/new |

**Effects**

| node | what |
| --- | --- |
| Comment | a new row of symfony_demo_comment |
| Blog post | the post page with the new comment, or the page of the comment error |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Registered user | Blog post | the text of the comment | usa | templates/blog/_comment_form.html.twig:9 | path('comment_new', {postSlug: post.slug}) |
| 2 | Blog post | Security firewall | the check that the request comes from a signed-in user | usa | src/Controller/BlogController.php:107 | IsGranted('IS_AUTHENTICATED') |
| 3 | Post | Blog post | the post the slug names | legge | src/Controller/BlogController.php:111 | MapEntity(mapping: ['postSlug' => 'slug']) |
| 4 | Blog post | Comment | the new comment with its author, post and date | scrive | src/Controller/BlogController.php:123 | persist($comment) |
| 5 | Blog post | Comment notification | the event of the comment just saved | attiva | src/Controller/BlogController.php:135 | dispatch(new CommentCreatedEvent($comment)) |

### E-mail notification of a new comment

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Blog post, Comment notification, Post, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Comment notification | CommentCreatedEvent, dispatched in the request that saved the comment |

**Effects**

| node | what |
| --- | --- |
| Comment notification | an e-mail to the post's author handed to Symfony Mailer; the dev and test environments disable its delivery |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Blog post | Comment notification | the event of the comment just saved | attiva | src/Controller/BlogController.php:135 | dispatch(new CommentCreatedEvent($comment)) |
| 2 | Post | Comment notification | the title and the slug of the commented post | legge | src/EventSubscriber/CommentNotificationSubscriber.php:52 | $comment->getPost() |
| 3 | User | Comment notification | the e-mail address of the post's author | legge | src/EventSubscriber/CommentNotificationSubscriber.php:58 | $author->getEmail() |

### Sign-in with username and password

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Blog post, Secure Sign in, Security firewall, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Secure Sign in | GET and POST /{_locale}/login; a protected page redirects here |
| controllo dell'interfaccia | Secure Sign in | the button Sign in; the two buttons that prefill a sample account |
| controllo dell'interfaccia | Blog post | the button Sign in that a post shows instead of the comment form, with the post's path in redirect_to |

**Effects**

| node | what |
| --- | --- |
| Security firewall | the session of the user, a remember-me cookie of one week when asked, and the redirect to the page named in redirect_to or, without it, to the backend home, which the login page saves as the target of the session (src/Controller/SecurityController.php:53) |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Secure Sign in | username, password, the remember-me choice and the CSRF token | usa | templates/security/login.html.twig:20 | <form action="{{ path('security_login') }}" method="post"> |
| 2 | Blog post | Secure Sign in | the path of the post to come back to | chiama | templates/blog/post_show.html.twig:33 | redirect_to: app.request.pathInfo |
| 3 | Secure Sign in | Security firewall | the posted credentials, which the firewall intercepts on the login route | chiama | config/packages/security.yaml:32 | check_path: security_login |
| 4 | User | Security firewall | the user with that username, with its password hash and roles | legge | config/packages/security.yaml:14 | property: username |

### Sign-out

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Registered user, Navigation bar, Security firewall, Welcome page |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Navigation bar | Logout in the menu with the user's name |

**Effects**

| node | what |
| --- | --- |
| Security firewall | the session closed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Registered user | Navigation bar | the click on Logout in the user menu | usa | templates/base.html.twig:81 | logout_path() |
| 2 | Navigation bar | Security firewall | the logout request with its CSRF token | chiama | config/packages/security.yaml:52 | logout: |
| 3 | Security firewall | Welcome page | the redirect after the logout | chiama | config/packages/security.yaml:54 | target: homepage |

### Change of the password

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Registered user, Edit user, Change password, User, Security firewall |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Change password | GET and POST /{_locale}/profile/change-password |

**Effects**

| node | what |
| --- | --- |
| User | the password hash replaced |
| Security firewall | the user logged out and sent to the welcome page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Registered user | Edit user | the click on Change password | usa | templates/user/edit.html.twig:19 | path('user_change_password') |
| 2 | Edit user | Change password | the request for the form | chiama | src/Controller/UserController.php:60 | /change-password |
| 3 | Change password | User | the hash of the new password, after the current one is verified | scrive | src/Controller/UserController.php:71 | $entityManager->flush() |
| 4 | Change password | Security firewall | the logout of the user whose password changed | chiama | src/Controller/UserController.php:75 | $security->logout(validateCsrfToken: false) |

### Editing of the user profile

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Registered user, Navigation bar, Edit user, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Edit user | GET and POST /{_locale}/profile/edit |

**Effects**

| node | what |
| --- | --- |
| User | the row of the signed-in user updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Registered user | Navigation bar | the click on Account in the user menu | usa | templates/base.html.twig:77 | path('user_edit') |
| 2 | Navigation bar | Edit user | the request for the account page | chiama | src/Controller/UserController.php:37 | name: 'user_edit' |
| 3 | Edit user | User | the full name and the e-mail typed in the form (the username field is disabled) | scrive | src/Controller/UserController.php:47 | $entityManager->flush() |

### Listing of the administrator's posts

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Welcome page, Navigation bar, Post List, Security firewall, Post |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Post List | GET /{_locale}/admin/post/ (routes admin_index and admin_post_index); an anonymous visitor is sent to the login page |

**Effects**

| node | what |
| --- | --- |
| Post List | the table of the administrator's posts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Welcome page | the click on Browse backend | usa | templates/default/homepage.html.twig:40 | path('admin_index') |
| 2 | Welcome page | Post List | the request for the backend home | chiama | src/Controller/Admin/BlogController.php:56 | name: 'admin_index' |
| 3 | Administrator | Navigation bar | the click on Backend | usa | templates/base.html.twig:58 | path('admin_post_index') |
| 4 | Navigation bar | Post List | the request for the backend home | chiama | src/Controller/Admin/BlogController.php:57 | name: 'admin_post_index' |
| 5 | Post List | Security firewall | the check of the role ROLE_ADMIN, on every route of the backend | usa | src/Controller/Admin/BlogController.php:42 | IsGranted(User::ROLE_ADMIN) |
| 6 | Post | Post List | the posts written by the signed-in administrator, newest first | legge | src/Controller/Admin/BlogController.php:62 | findBy(['author' => $user] |

### Creation of a post

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Post List, Post creation, Post form, Tag, Post |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Post creation | GET and POST /{_locale}/admin/post/new |
| controllo dell'interfaccia | Post creation | the buttons Create post and Save and create new |

**Effects**

| node | what |
| --- | --- |
| Post | a new row of symfony_demo_post and its rows of symfony_demo_post_tag |
| Post List | the list with the message that the post was created, or an empty form again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Post List | the click on Create a new post | usa | templates/admin/blog/index.html.twig:49 | path('admin_post_new') |
| 2 | Post List | Post creation | the request for the empty form | chiama | src/Controller/Admin/BlogController.php:74 | name: 'admin_post_new' |
| 3 | Post creation | Post form | the new post with the signed-in administrator as author | usa | src/Controller/Admin/BlogController.php:84 | createForm(PostType::class, $post) |
| 4 | Tag | Post form | all the tags, for the autocomplete, and those the typed names match | legge | src/Form/Type/TagsInputType.php:52 | $this->tags->findAll() |
| 5 | Post form | Tag | the tags typed that do not exist yet, saved with the post by cascade | scrive | src/Form/DataTransformer/TagArrayToStringTransformer.php:69 | new Tag($name) |
| 6 | Post creation | Post | the new post with title, slug, summary, content, date and tags | scrive | src/Controller/Admin/BlogController.php:94 | persist($post) |

### Display of a post in the backend

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Post List, Post details, Security firewall, Post |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Post details | GET /{_locale}/admin/post/{id} |

**Effects**

| node | what |
| --- | --- |
| Post details | the post, or the 403 page for a post of another author |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Post List | the click on Show | usa | templates/admin/blog/index.html.twig:28 | path('admin_post_show', {id: post.id}) |
| 2 | Post List | Post details | the id of the post | chiama | src/Controller/Admin/BlogController.php:122 | name: 'admin_post_show' |
| 3 | Post details | Security firewall | the vote that the signed-in user is the author of the post | usa | src/Controller/Admin/BlogController.php:127 | denyAccessUnlessGranted(PostVoter::SHOW, $post |
| 4 | Post | Post details | the post with that id | legge | src/Controller/Admin/BlogController.php:123 | show(Post $post) |

### Editing of a post

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Post List, Edit post, Security firewall, Post form, Tag, Post |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Edit post | GET and POST /{_locale}/admin/post/{id}/edit |
| controllo dell'interfaccia | Edit post | the button Save changes; Edit post on the public page of an own post |

**Effects**

| node | what |
| --- | --- |
| Post | the row of the post updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Post List | the click on Edit | usa | templates/admin/blog/index.html.twig:32 | path('admin_post_edit', {id: post.id}) |
| 2 | Post List | Edit post | the id of the post | chiama | src/Controller/Admin/BlogController.php:137 | name: 'admin_post_edit' |
| 3 | Post | Edit post | the existing post with that id | legge | src/Controller/Admin/BlogController.php:139 | edit(Request $request, Post $post |
| 4 | Edit post | Security firewall | the vote that the signed-in user is the author of the post | usa | src/Controller/Admin/BlogController.php:138 | IsGranted('edit', subject: 'post' |
| 5 | Edit post | Post form | the post to fill the form with | usa | src/Controller/Admin/BlogController.php:141 | createForm(PostType::class, $post) |
| 6 | Tag | Post form | all the tags, for the autocomplete, and those the typed names match | legge | src/Form/DataTransformer/TagArrayToStringTransformer.php:62 | $this->tags->findBy([ |
| 7 | Post form | Tag | the tags typed that do not exist yet, saved with the post by cascade | scrive | src/Form/DataTransformer/TagArrayToStringTransformer.php:69 | new Tag($name) |
| 8 | Edit post | Post | the changed title, summary, content, date and tags; the slug stays the one given at creation | scrive | src/Controller/Admin/BlogController.php:145 | $entityManager->flush() |

### Deletion of a post

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Post details, Post deletion, Security firewall, Post, Comment, Post List |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Post deletion | POST /{_locale}/admin/post/{id}/delete |
| controllo dell'interfaccia | Post details | the button Delete post, also on the page Edit post |

**Effects**

| node | what |
| --- | --- |
| Post | the row of the post and its rows of symfony_demo_post_tag removed |
| Comment | the comments of the post removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Post details | the click on Delete post and the confirmation in the dialog | usa | templates/admin/blog/show.html.twig:30 | admin/blog/_delete_form.html.twig |
| 2 | Post details | Post deletion | the id of the post and the CSRF token | chiama | templates/admin/blog/_delete_form.html.twig:2 | url('admin_post_delete', {id: post.id}) |
| 3 | Post | Post deletion | the post with that id | legge | src/Controller/Admin/BlogController.php:162 | delete(Request $request, Post $post |
| 4 | Post deletion | Security firewall | the vote that the signed-in user is the author of the post, and the validity of the token | usa | src/Controller/Admin/BlogController.php:161 | IsGranted('delete', subject: 'post') |
| 5 | Post deletion | Post | the removal of the post, after its links to the tags are cleared | scrive | src/Controller/Admin/BlogController.php:176 | $entityManager->remove($post) |
| 6 | Post deletion | Comment | the removal of the comments of the post, which Doctrine removes with it because of orphanRemoval | scrive | src/Entity/Post.php:69 | orphanRemoval: true |
| 7 | Post deletion | Post List | the redirect with the message that the post was deleted | chiama | src/Controller/Admin/BlogController.php:181 | redirectToRoute('admin_post_index' |

### Creation of a user from the console

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Developer, app:add-user, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | app:add-user | php bin/console app:add-user [username password email full-name] [--admin] |

**Effects**

| node | what |
| --- | --- |
| User | a new row of symfony_demo_user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | app:add-user | username, password, e-mail, full name and the option --admin, as arguments or typed when asked | usa | src/Command/AddUserCommand.php:52 | name: 'app:add-user' |
| 2 | User | app:add-user | the users with the same username or e-mail, to refuse a duplicate | legge | src/Command/AddUserCommand.php:198 | findOneBy(['username' => $username]) |
| 3 | app:add-user | User | the new user with its hashed password and role | scrive | src/Command/AddUserCommand.php:181 | persist($user) |

### Deletion of a user from the console

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Developer, app:delete-user, User, Application log |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | app:delete-user | php bin/console app:delete-user [username] |

**Effects**

| node | what |
| --- | --- |
| User | the row of the user removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | app:delete-user | the username, as an argument or typed when asked | usa | src/Command/DeleteUserCommand.php:43 | name: 'app:delete-user' |
| 2 | User | app:delete-user | the user with that username | legge | src/Command/DeleteUserCommand.php:106 | findOneByUsername($username) |
| 3 | app:delete-user | User | the removal of the user | scrive | src/Command/DeleteUserCommand.php:117 | remove($user) |
| 4 | app:delete-user | Application log | one line with the username, id and e-mail of the deleted user | scrive | src/Command/DeleteUserCommand.php:127 | $this->logger->info( |

### Listing of the users from the console

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Developer, app:list-users, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | app:list-users | php bin/console app:list-users [--max-results=N] [--send-to=address] |

**Effects**

| node | what |
| --- | --- |
| app:list-users | the table of users printed and, with --send-to, the same table in an e-mail handed to Symfony Mailer |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | app:list-users | the options --max-results and --send-to | usa | src/Command/ListUsersCommand.php:43 | name: 'app:list-users' |
| 2 | User | app:list-users | the most recent users, fifty unless told otherwise | legge | src/Command/ListUsersCommand.php:87 | findBy([], ['id' => 'DESC'], $maxResults) |

### Display of the source code of a page

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Source code viewer, Controller and template files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Source code viewer | the button Show code in the sidebar, on every page but the welcome page and the comment error page |
| rotta | Source code viewer | every main request: the controller is recorded on kernel.controller and the code is rendered into the page |

**Effects**

| node | what |
| --- | --- |
| Source code viewer | the dialog with the controller code and the Twig template code |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Source code viewer | the click on Show code | usa | templates/debug/source_code.html.twig:6 | data-bs-target="#sourceCodeModal" |
| 2 | Controller and template files | Source code viewer | the lines of the controller action that served the request and the source of the page's template | legge | src/Twig/SourceCodeExtension.php:98 | file($fileName) |

### Choice of the language

| field | value |
| --- | --- |
| area | localization |
| types | funzionale |
| nodes | Visitor, Navigation bar, Welcome page |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Navigation bar | one of the thirty languages of the selector: a link to the current route with another _locale |

**Effects**

| node | what |
| --- | --- |
| Navigation bar | the same page in the chosen language, with the right-to-left styles for Arabic |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Navigation bar | the language chosen in the dialog Choose your language | usa | templates/default/_language_selector.html.twig:24 | merge({_locale: locale.code}) |
| 2 | Visitor | Welcome page | the language chosen from the selector of the welcome page | usa | templates/default/homepage.html.twig:17 | render_language_selector(true) |

### Redirect to the preferred language

| field | value |
| --- | --- |
| area | localization |
| types | tecnico |
| nodes | Visitor, Preferred locale redirect, Welcome page |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Preferred locale redirect | GET / from outside the site |

**Effects**

| node | what |
| --- | --- |
| Welcome page | the welcome page in the browser's language |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Preferred locale redirect | the request for / with the languages the browser accepts | usa | src/EventSubscriber/RedirectToPreferredLocaleSubscriber.php:67 | '/' !== $request->getPathInfo() |
| 2 | Preferred locale redirect | Welcome page | the redirect to the welcome page in the preferred language, when it is not the default one | chiama | src/EventSubscriber/RedirectToPreferredLocaleSubscriber.php:81 | generate('homepage', ['_locale' => $preferredLanguage]) |

### Display of an error page

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Visitor, Error pages, Blog homepage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Error pages | any request that ends in an exception: kernel.exception, then the template of its status code |

**Effects**

| node | what |
| --- | --- |
| Error pages | the page of the error 403, 404 or 500, or the general one, in the site's layout |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Error pages | the click on the suggested link | usa | templates/bundles/TwigBundle/Exception/error404.html.twig:22 | http_error_404.suggestion |
| 2 | Error pages | Blog homepage | the request for the list of posts | chiama | templates/bundles/TwigBundle/Exception/error404.html.twig:22 | path('blog_index') |

### Sample accounts kept in several places

| field | value |
| --- | --- |
| area | accesso e identità |
| types | dati |
| nodes | Sample data fixtures, Secure Sign in, Test suite |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Sample data fixtures | php bin/console doctrine:fixtures:load, which writes the accounts the other places name |

**Effects**

| node | what |
| --- | --- |
| Secure Sign in | the sample accounts offered to whoever opens the login page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Sample data fixtures | Secure Sign in | the usernames, the password and the roles of the sample accounts, repeated in the help table of the login page and in the Stimulus controller that prefills the form | stessa informazione | templates/security/login.html.twig:68 | john_user |
| 2 | Sample data fixtures | Test suite | the usernames of the sample accounts the functional tests sign in with | stessa informazione | tests/Controller/Admin/BlogControllerTest.php:49 | findOneByUsername('jane_admin') |

### Loading of the sample data

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Sample data fixtures, User, Tag, Post, Comment |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Sample data fixtures | php bin/console doctrine:fixtures:load |

**Effects**

| node | what |
| --- | --- |
| User | the database emptied and filled again with the sample data |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Sample data fixtures | the command that reloads the fixtures | usa | templates/security/login.html.twig:95 | php bin/console doctrine:fixtures:load |
| 2 | Sample data fixtures | User | the three sample users with hashed passwords | scrive | src/DataFixtures/AppFixtures.php:52 | $manager->persist($user) |
| 3 | Sample data fixtures | Tag | the nine sample tags | scrive | src/DataFixtures/AppFixtures.php:65 | $manager->persist($tag) |
| 4 | Sample data fixtures | Post | the sample posts with random text, author and tags | scrive | src/DataFixtures/AppFixtures.php:94 | $manager->persist($post) |
| 5 | Sample data fixtures | Comment | five comments on each post, saved with it by cascade | scrive | src/DataFixtures/AppFixtures.php:91 | $post->addComment($comment) |

### Installation of the dependencies and of the front-end assets

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Composer scripts, Front-end assets |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Composer scripts | composer install or composer update |

**Effects**

| node | what |
| --- | --- |
| Front-end assets | the packages of the import map and the compiled stylesheet on disk, .env.local created from .env.local.demo, the cache cleared |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Composer scripts | composer install, whose post-install hook runs the auto-scripts | usa | composer.json:106 | post-install-cmd |
| 2 | Composer scripts | Front-end assets | the JavaScript and CSS packages the import map lists by version, downloaded into the vendor folder of the assets | scrive | composer.json:103 | importmap:install |
| 3 | Composer scripts | Front-end assets | the CSS compiled from assets/styles/app.scss | scrive | composer.json:104 | sass:build |

### Start in the dev container

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Dev container, Composer scripts, Front-end assets |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Dev container | the creation of the container and the attach to it, which also starts symfony server:start |

**Effects**

| node | what |
| --- | --- |
| Dev container | the application served by the Symfony CLI's local server inside the container |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Dev container | the opening of the repository in a dev container | usa | .devcontainer/devcontainer.json:2 | mcr.microsoft.com/devcontainers/base:ubuntu |
| 2 | Dev container | Composer scripts | composer install when the content of the container is updated | chiama | .devcontainer/devcontainer.json:10 | "composer", "install" |
| 3 | Dev container | Front-end assets | the Sass compiled again at every change, by the watcher started on attach | scrive | .devcontainer/devcontainer.json:14 | "sass:build", "-w" |

### Hot reload of the pages under FrankenPHP

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Navigation bar, jsDelivr |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Navigation bar | every page rendered from the base layout while FRANKENPHP_HOT_RELOAD is set |

**Effects**

| node | what |
| --- | --- |
| Navigation bar | the page reloaded in place when a file changes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Navigation bar | any page opened while the server sets FRANKENPHP_HOT_RELOAD | usa | templates/base.html.twig:27 | app.request.server.get('FRANKENPHP_HOT_RELOAD') |
| 2 | Navigation bar | jsDelivr | the scripts idiomorph and frankenphp-hot-reload, which the browser loads | chiama | templates/base.html.twig:31 | https://cdn.jsdelivr.net/npm/frankenphp-hot-reload/+esm |

### Tests on pull requests and pushes to main

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub, Tests workflow, Composer scripts, Test suite, User, Post |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Tests workflow | every pull request and every push to main |

**Effects**

| node | what |
| --- | --- |
| Tests workflow | the result of the suite on Ubuntu with PHP 8.4 and 8.5, macOS and Windows |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Tests workflow | a pull request, or a push to main | attiva | .github/workflows/tests.yaml:4 | pull_request: |
| 2 | Tests workflow | Composer scripts | composer install, with its auto-scripts | chiama | .github/workflows/tests.yaml:47 | composer install --ansi --no-interaction --no-progress |
| 3 | Tests workflow | Test suite | the run of PHPUnit with phpunit.dist.xml | chiama | .github/workflows/tests.yaml:50 | run: vendor/bin/phpunit |
| 4 | User | Test suite | the sample users of the test database the functional tests sign in as | legge | tests/Controller/Admin/BlogControllerTest.php:49 | findOneByUsername('jane_admin') |
| 5 | Post | Test suite | the post a test has just created through the backend, looked up by its title, inside a transaction that is rolled back | legge | tests/Controller/Admin/BlogControllerTest.php:112 | findOneByTitle($postTitle) |

### Lint and static analysis on pull requests and pushes to main

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub, Lint workflow, Composer scripts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Lint workflow | every pull request and every push to main |

**Effects**

| node | what |
| --- | --- |
| Lint workflow | the result of PHP-CS-Fixer, of the linters of Composer, YAML, Twig, XLIFF, translations, container and Doctrine mapping, of composer audit and of PHPStan |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Lint workflow | a pull request, or a push to main | attiva | .github/workflows/lint.yaml:4 | pull_request: |
| 2 | Lint workflow | Composer scripts | composer install, with its auto-scripts, before the linters and before PHPStan | chiama | .github/workflows/lint.yaml:52 | composer install --ansi --no-interaction --no-progress |

### Daily end-to-end test of the installation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | GitHub, End to End Tests workflow |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | End to End Tests workflow | every day at 02:00 UTC; also workflow_dispatch |

**Effects**

| node | what |
| --- | --- |
| GitHub | an issue labelled bug when an installation or the first request fails |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | End to End Tests workflow | the daily schedule, or a manual start | attiva | .github/workflows/end_to_end_tests.yaml:6 | cron: '0 2 * * *' |
| 2 | GitHub | End to End Tests workflow | a fresh clone of the public repository, for the third way of installing | legge | .github/workflows/end_to_end_tests.yaml:124 | git clone https://github.com/symfony/demo.git |
| 3 | End to End Tests workflow | GitHub | an issue «E2E Test Failure» with the failed jobs, unless one is already open | scrive | .github/workflows/end_to_end_tests.yaml:221 | github.rest.issues.create |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | no |
| comunicazioni | yes |
| amministrazione | yes |
| esercizio | yes |
| localization | yes |

| kind | path | manifest |
| --- | --- | --- |
| composer-package | . | composer.json |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | toolchains | technologies | javascript | start | test | lint | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| symfony/symfony-demo | web | . | composer | composer.json | composer.lock | php, twig, javascript, scss, css | `[{"tool": "php", "version": ">=8.4", "declared_in": "composer.json"}, {"tool": "php", "version": "8.4.1", "declared_in": "composer.json"}, {"tool": "php", "version": "8.4", "declared_in": ".devcontainer/devcontainer.json"}, {"tool": "php", "version": "8.4, 8.5", "declared_in": ".github/workflows/tests.yaml"}, {"tool": "composer", "version": "v2", "declared_in": ".github/workflows/tests.yaml"}, {"tool": "symfony-cli", "version": null, "declared_in": ".devcontainer/devcontainer.json"}]` | symfony, doctrinephp, twigphp, bootstrap, bootswatch, stimulus, phpunit, phpstan, phpcomposer, sqlite, symfony asset mapper, symfony flex, symfony ux twig component, symfony ux live component, symfony ux icons, tablericons, symfonycasts sass bundle, monolog, league commonmark, jquery, @popperjs/core, flatpickr, highlight.js, typeahead.js, bloodhound-js, bootstrap-tagsinput, lato-font, php-cs-fixer, dama doctrine test bundle, doctrine fixtures bundle | `{"declared_in": "importmap.php", "entrypoints": ["app", "admin"], "packages_by_version": 20, "note": "no package.json and no Node toolchain: the packages are downloaded by importmap:install at installation"}` | `{"command": "symfony server:start", "declared_in": ".devcontainer/devcontainer.json", "port": 8000}` | `{"command": "vendor/bin/phpunit", "declared_in": ".github/workflows/tests.yaml"}` | `{"command": "vendor/bin/phpstan analyze --no-progress", "declared_in": ".github/workflows/lint.yaml"}` | yes | Symfony Demo Application: a blog with an admin back end, on Doctrine and SQLite, with Twig pages and assets from the import map. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | used_by | note |
| --- | --- | --- | --- | --- | --- |
|  | database | composer.json:12, config/packages/doctrine.yaml:3, .env, .env.test | sqlite | src/Repository/PostRepository.php::PostRepository, src/Repository/TagRepository.php::TagRepository, src/Repository/UserRepository.php::UserRepository, src/EventSubscriber/CheckRequirementsSubscriber.php::CheckRequirementsSubscriber.isSQLitePlatform | an embedded engine: the store is a file of the project |
| jsDelivr | servizio o API | templates/base.html.twig:30, templates/base.html.twig:31 |  | templates/base.html.twig:30, templates/base.html.twig:31 | development only, while FRANKENPHP_HOT_RELOAD is set |
|  | servizio o API | .github/workflows/end_to_end_tests.yaml:124, .github/workflows/end_to_end_tests.yaml:164 | github | .github/workflows/end_to_end_tests.yaml:124, .github/workflows/end_to_end_tests.yaml:221 | repository cloned by the daily workflow and issues it opens; never called by the program |
|  | servizio o API | .github/workflows/tests.yaml, .github/workflows/lint.yaml, .github/workflows/end_to_end_tests.yaml | github.actions |  |  |
| GitHub Container Registry | servizio o API | .github/workflows/lint.yaml:24, .devcontainer/devcontainer.json:4, .devcontainer/devcontainer.json:5 |  |  | tooling only: the PHP-CS-Fixer image and two dev container features |
| Microsoft Container Registry | servizio o API | .devcontainer/devcontainer.json:2 |  |  | tooling only: the base image of the dev container |

## 9. Entry points

### route

| name | kind | module | method | path | handler | template | at | note | literal | prefixed_at | cache | middleware | requires |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| homepage | yaml route | symfony/symfony-demo | ANY | /{_locale} | config/routes.yaml:16 | templates/default/homepage.html.twig | config/routes.yaml:15 | no controller of the project: the framework's TemplateController; _locale defaults to app.locale, so / matches too |  |  |  |  |  |
| blog_index | attribute | symfony/symfony-demo | GET | /{_locale}/blog/ | src/Controller/BlogController.php::BlogController.index |  | src/Controller/BlogController.php:48 |  | #[Route('/', name: 'blog_index' | src/Controller/BlogController.php:39 | shared, 10 seconds |  |  |
| blog_rss | attribute | symfony/symfony-demo | GET | /{_locale}/blog/rss.xml | src/Controller/BlogController.php::BlogController.index |  | src/Controller/BlogController.php:49 |  | /rss.xml | src/Controller/BlogController.php:39 | shared, 10 seconds |  |  |
| blog_index_paginated | attribute | symfony/symfony-demo | GET | /{_locale}/blog/page/{page} | src/Controller/BlogController.php::BlogController.index |  | src/Controller/BlogController.php:50 |  | /page/{page} | src/Controller/BlogController.php:39 | shared, 10 seconds |  |  |
| blog_post | attribute | symfony/symfony-demo | GET | /{_locale}/blog/posts/{slug} | src/Controller/BlogController.php::BlogController.postShow |  | src/Controller/BlogController.php:80 |  | /posts/{slug:post} | src/Controller/BlogController.php:39 |  |  |  |
| comment_new | attribute | symfony/symfony-demo | POST | /{_locale}/blog/comment/{postSlug}/new | src/Controller/BlogController.php::BlogController.commentNew |  | src/Controller/BlogController.php:106 |  | /comment/{postSlug}/new | src/Controller/BlogController.php:39 |  | src/Controller/BlogController.php:107 | IS_AUTHENTICATED |
| blog_search | attribute | symfony/symfony-demo | GET | /{_locale}/blog/search | src/Controller/BlogController.php::BlogController.search |  | src/Controller/BlogController.php:161 |  | /search | src/Controller/BlogController.php:39 |  |  |  |
| security_login | attribute | symfony/symfony-demo | ANY | /{_locale}/login | src/Controller/SecurityController.php::SecurityController.login |  | src/Controller/SecurityController.php:38 | no methods declared; the firewall intercepts the POST (config/packages/security.yaml:32), so the action answers the GET | /login |  |  |  |  |
| user_edit | attribute | symfony/symfony-demo | GET | /{_locale}/profile/edit | src/Controller/UserController.php::UserController.edit |  | src/Controller/UserController.php:37 |  | /edit | src/Controller/UserController.php:34 |  | src/Controller/UserController.php:34 | ROLE_USER |
| user_edit | attribute | symfony/symfony-demo | POST | /{_locale}/profile/edit | src/Controller/UserController.php::UserController.edit |  | src/Controller/UserController.php:37 |  | /edit | src/Controller/UserController.php:34 |  | src/Controller/UserController.php:34 | ROLE_USER |
| user_change_password | attribute | symfony/symfony-demo | GET | /{_locale}/profile/change-password | src/Controller/UserController.php::UserController.changePassword |  | src/Controller/UserController.php:60 |  | /change-password | src/Controller/UserController.php:34 |  | src/Controller/UserController.php:34 | ROLE_USER |
| user_change_password | attribute | symfony/symfony-demo | POST | /{_locale}/profile/change-password | src/Controller/UserController.php::UserController.changePassword |  | src/Controller/UserController.php:60 |  | /change-password | src/Controller/UserController.php:34 |  | src/Controller/UserController.php:34 | ROLE_USER |
| admin_index | attribute | symfony/symfony-demo | GET | /{_locale}/admin/post/ | src/Controller/Admin/BlogController.php::BlogController.index |  | src/Controller/Admin/BlogController.php:56 |  | #[Route('/', name: 'admin_index' | src/Controller/Admin/BlogController.php:41 |  | src/Controller/Admin/BlogController.php:42 | ROLE_ADMIN |
| admin_post_index | attribute | symfony/symfony-demo | GET | /{_locale}/admin/post/ | src/Controller/Admin/BlogController.php::BlogController.index |  | src/Controller/Admin/BlogController.php:57 | same path as admin_index: used to generate URLs, the first of the two matches a request | #[Route('/', name: 'admin_post_index' | src/Controller/Admin/BlogController.php:41 |  | src/Controller/Admin/BlogController.php:42 | ROLE_ADMIN |
| admin_post_new | attribute | symfony/symfony-demo | GET | /{_locale}/admin/post/new | src/Controller/Admin/BlogController.php::BlogController.new |  | src/Controller/Admin/BlogController.php:74 |  | /new | src/Controller/Admin/BlogController.php:41 |  | src/Controller/Admin/BlogController.php:42 | ROLE_ADMIN |
| admin_post_new | attribute | symfony/symfony-demo | POST | /{_locale}/admin/post/new | src/Controller/Admin/BlogController.php::BlogController.new |  | src/Controller/Admin/BlogController.php:74 |  | /new | src/Controller/Admin/BlogController.php:41 |  | src/Controller/Admin/BlogController.php:42 | ROLE_ADMIN |
| admin_post_show | attribute | symfony/symfony-demo | GET | /{_locale}/admin/post/{id} | src/Controller/Admin/BlogController.php::BlogController.show |  | src/Controller/Admin/BlogController.php:122 |  | /{id:post} | src/Controller/Admin/BlogController.php:41 |  | src/Controller/Admin/BlogController.php:42, src/Controller/Admin/BlogController.php:127 | ROLE_ADMIN and the vote show of PostVoter |
| admin_post_edit | attribute | symfony/symfony-demo | GET | /{_locale}/admin/post/{id}/edit | src/Controller/Admin/BlogController.php::BlogController.edit |  | src/Controller/Admin/BlogController.php:137 |  | /{id:post}/edit | src/Controller/Admin/BlogController.php:41 |  | src/Controller/Admin/BlogController.php:42, src/Controller/Admin/BlogController.php:138 | ROLE_ADMIN and the vote edit of PostVoter |
| admin_post_edit | attribute | symfony/symfony-demo | POST | /{_locale}/admin/post/{id}/edit | src/Controller/Admin/BlogController.php::BlogController.edit |  | src/Controller/Admin/BlogController.php:137 |  | /{id:post}/edit | src/Controller/Admin/BlogController.php:41 |  | src/Controller/Admin/BlogController.php:42, src/Controller/Admin/BlogController.php:138 | ROLE_ADMIN and the vote edit of PostVoter |
| admin_post_delete | attribute | symfony/symfony-demo | POST | /{_locale}/admin/post/{id}/delete | src/Controller/Admin/BlogController.php::BlogController.delete |  | src/Controller/Admin/BlogController.php:160 |  | /{id:post}/delete | src/Controller/Admin/BlogController.php:41 |  | src/Controller/Admin/BlogController.php:42, src/Controller/Admin/BlogController.php:161 | ROLE_ADMIN, the vote delete of PostVoter and a valid CSRF token (line 167) |

### imported_routes

| module | what | at | prefix |
| --- | --- | --- | --- |
| symfony/symfony-demo | every #[Route] attribute of the controllers, under the prefix /{_locale} | config/routes.yaml:22 | /{_locale} |
| symfony/symfony-demo | the logout route of the firewall main | config/routes/security.yaml:2 |  |
| symfony/symfony-demo | the route of the live components | config/routes/ux_live_component.yaml:2 | /{_locale}/_components |
| symfony/symfony-demo | the previews of the error pages, dev only | config/routes/framework.yaml:3 | /_error |
| symfony/symfony-demo | the web debug toolbar, dev only | config/routes/web_profiler.yaml:3 | /_wdt |
| symfony/symfony-demo | the profiler, dev only | config/routes/web_profiler.yaml:7 | /_profiler |

### page

| module | template | title | rendered_by | at | route | extends | includes | scripts | menu | also | format | title_key | shown_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| symfony/symfony-demo | templates/default/homepage.html.twig | Welcome to the Symfony Demo application | config/routes.yaml:16 | config/routes.yaml:18 | /{_locale} | templates/base.html.twig | templates/default/_language_selector.html.twig | assets/app.js |  |  |  |  |  |
| symfony/symfony-demo | templates/blog/index.html.twig |  | src/Controller/BlogController.php::BlogController.index | src/Controller/BlogController.php:65 | /{_locale}/blog/ | templates/base.html.twig | templates/blog/_post.html.twig, templates/blog/_post_tags.html.twig, templates/blog/_rss.html.twig | assets/app.js | Homepage | /{_locale}/blog/page/{page} |  |  |  |
| symfony/symfony-demo | templates/blog/index.xml.twig | Symfony Demo blog | src/Controller/BlogController.php::BlogController.index | src/Controller/BlogController.php:65 | /{_locale}/blog/rss.xml |  |  |  |  |  | xml |  |  |
| symfony/symfony-demo | templates/blog/post_show.html.twig | {{ post.title }} | src/Controller/BlogController.php::BlogController.postShow | src/Controller/BlogController.php:97 | /{_locale}/blog/posts/{slug} | templates/base.html.twig | templates/blog/_post_tags.html.twig, templates/blog/_comment_form.html.twig, templates/blog/_rss.html.twig | assets/app.js |  |  |  |  |  |
| symfony/symfony-demo | templates/blog/comment_form_error.html.twig | There was an error publishing your comment | src/Controller/BlogController.php::BlogController.commentNew | src/Controller/BlogController.php:140 | /{_locale}/blog/comment/{postSlug}/new | templates/base.html.twig | templates/blog/_comment_form.html.twig | assets/app.js |  |  |  |  |  |
| symfony/symfony-demo | templates/blog/search.html.twig |  | src/Controller/BlogController.php::BlogController.search | src/Controller/BlogController.php:164 | /{_locale}/blog/search | templates/base.html.twig | templates/components/BlogSearch.html.twig | assets/app.js | Search |  |  |  |  |
| symfony/symfony-demo | templates/security/login.html.twig | Secure Sign in | src/Controller/SecurityController.php::SecurityController.login | src/Controller/SecurityController.php:55 | /{_locale}/login | templates/base.html.twig |  | assets/app.js, assets/controllers/login-controller.js, assets/controllers/csrf_protection_controller.js |  |  |  |  |  |
| symfony/symfony-demo | templates/user/edit.html.twig | Edit user | src/Controller/UserController.php::UserController.edit | src/Controller/UserController.php:54 | /{_locale}/profile/edit | templates/base.html.twig |  | assets/app.js |  |  |  |  |  |
| symfony/symfony-demo | templates/user/change_password.html.twig | Change password | src/Controller/UserController.php::UserController.changePassword | src/Controller/UserController.php:78 | /{_locale}/profile/change-password | templates/base.html.twig |  | assets/app.js |  |  |  |  |  |
| symfony/symfony-demo | templates/admin/blog/index.html.twig | Post List | src/Controller/Admin/BlogController.php::BlogController.index | src/Controller/Admin/BlogController.php:64 | /{_locale}/admin/post/ | templates/admin/layout.html.twig |  | assets/app.js, assets/admin.js |  |  |  |  |  |
| symfony/symfony-demo | templates/admin/blog/new.html.twig | Post creation | src/Controller/Admin/BlogController.php::BlogController.new | src/Controller/Admin/BlogController.php:113 | /{_locale}/admin/post/new | templates/admin/layout.html.twig | templates/form/fields.html.twig | assets/app.js, assets/admin.js |  |  |  |  |  |
| symfony/symfony-demo | templates/admin/blog/show.html.twig | {{ post.title }} | src/Controller/Admin/BlogController.php::BlogController.show | src/Controller/Admin/BlogController.php:129 | /{_locale}/admin/post/{id} | templates/admin/layout.html.twig | templates/blog/_post_tags.html.twig, templates/admin/blog/_delete_form.html.twig, templates/blog/_delete_post_confirmation.html.twig | assets/app.js, assets/admin.js |  |  |  |  |  |
| symfony/symfony-demo | templates/admin/blog/edit.html.twig | Edit post #{id, number} | src/Controller/Admin/BlogController.php::BlogController.edit | src/Controller/Admin/BlogController.php:151 | /{_locale}/admin/post/{id}/edit | templates/admin/layout.html.twig | templates/admin/blog/_form.html.twig, templates/form/fields.html.twig, templates/admin/blog/_delete_form.html.twig, templates/blog/_delete_post_confirmation.html.twig | assets/app.js, assets/admin.js |  |  |  |  |  |
| symfony/symfony-demo | templates/bundles/TwigBundle/Exception/error403.html.twig |  |  |  |  | templates/base.html.twig |  | assets/app.js |  |  |  | http_error.name | HTTP 403 |
| symfony/symfony-demo | templates/bundles/TwigBundle/Exception/error404.html.twig |  |  |  |  | templates/base.html.twig |  | assets/app.js |  |  |  | http_error.name | HTTP 404 |
| symfony/symfony-demo | templates/bundles/TwigBundle/Exception/error500.html.twig |  |  |  |  | templates/base.html.twig |  | assets/app.js |  |  |  | http_error.name | HTTP 500 |
| symfony/symfony-demo | templates/bundles/TwigBundle/Exception/error.html.twig |  |  |  |  | templates/base.html.twig |  | assets/app.js |  |  |  | http_error.name | any other HTTP error |

### fragment

| module | what | template | at | handler |
| --- | --- | --- | --- | --- |
| symfony/symfony-demo | the About box of the sidebar, rendered through ESI with a shared age of 600 seconds by the framework's TemplateController | templates/blog/about.html.twig | templates/base.html.twig:110 |  |
| symfony/symfony-demo | the comment form, a sub-request to a controller action that has no route | templates/blog/_comment_form.html.twig | templates/blog/post_show.html.twig:30 | src/Controller/BlogController.php::BlogController.commentForm |

### live_component

| name | module | symbol | at | template | state | used_by | loaded_in |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BlogSearch | symfony/symfony-demo | src/Twig/Components/BlogSearch.php::BlogSearch | src/Twig/Components/BlogSearch.php:27 | templates/components/BlogSearch.html.twig | query (writable) | templates/blog/search.html.twig:10 | assets/controllers.json |

### stimulus_controller

| name | module | symbol | at | used_by | actions | loading |
| --- | --- | --- | --- | --- | --- | --- |
| login | symfony/symfony-demo | assets/controllers/login-controller.js | assets/controllers/login-controller.js:13 | templates/security/login.html.twig:17 | togglePasswordInputType, prefillJohnUser, prefillJaneAdmin | lazy |
| csrf-protection | symfony/symfony-demo | assets/controllers/csrf_protection_controller.js | assets/controllers/csrf_protection_controller.js:81 | templates/security/login.html.twig:42 |  | lazy |
| live (@symfony/ux-live-component) | symfony/symfony-demo | assets/controllers.json | assets/controllers.json:3 | templates/components/BlogSearch.html.twig:2 |  | eager |

### action

| label | in | at | does | form | handler |
| --- | --- | --- | --- | --- | --- |
| Browse application | templates/default/homepage.html.twig | templates/default/homepage.html.twig:27 | GET /{_locale}/blog/ |  |  |
| Browse backend | templates/default/homepage.html.twig | templates/default/homepage.html.twig:40 | GET /{_locale}/admin/post/ |  |  |
| Symfony Demo (brand) | templates/base.html.twig | templates/base.html.twig:42 | GET /{_locale} |  |  |
| Homepage | templates/base.html.twig | templates/base.html.twig:52 | GET /{_locale}/blog/ |  |  |
| Backend (administrators only) | templates/base.html.twig | templates/base.html.twig:58 | GET /{_locale}/admin/post/ |  |  |
| Search | templates/base.html.twig | templates/base.html.twig:66 | GET /{_locale}/blog/search |  |  |
| Account | templates/base.html.twig | templates/base.html.twig:77 | GET /{_locale}/profile/edit |  |  |
| Logout | templates/base.html.twig | templates/base.html.twig:81 | GET of the firewall's logout path, with a CSRF token |  |  |
| Choose your language (opens the dialog) | templates/default/_language_selector.html.twig | templates/default/_language_selector.html.twig:2 | opens the Bootstrap modal #locale-selector-modal |  |  |
| a language of the dialog | templates/default/_language_selector.html.twig | templates/default/_language_selector.html.twig:24 | GET of the current route with another _locale |  |  |
| the cross of a flash message | templates/default/_flash_messages.html.twig | templates/default/_flash_messages.html.twig:24 | dismisses the Bootstrap alert |  |  |
| X/Twitter | templates/base.html.twig | templates/base.html.twig:131 | opens https://twitter.com/symfony |  |  |
| RSS feed (footer) | templates/base.html.twig | templates/base.html.twig:134 | opens https://symfony.com/blog/ |  |  |
| title of a post | templates/blog/_post.html.twig | templates/blog/_post.html.twig:3 | GET /{_locale}/blog/posts/{slug} |  |  |
| a tag | templates/blog/_post_tags.html.twig | templates/blog/_post_tags.html.twig:4 | GET /{_locale}/blog/?tag=, or without the tag when it is the chosen one |  |  |
| Previous | templates/blog/index.html.twig | templates/blog/index.html.twig:18 | GET /{_locale}/blog/page/{page} |  |  |
| a page number | templates/blog/index.html.twig | templates/blog/index.html.twig:34 | GET /{_locale}/blog/page/{page} |  |  |
| Next | templates/blog/index.html.twig | templates/blog/index.html.twig:40 | GET /{_locale}/blog/page/{page} |  |  |
| Blog Posts RSS | templates/blog/_rss.html.twig | templates/blog/_rss.html.twig:2 | GET /{_locale}/blog/rss.xml with the query string of the page |  |  |
| Sign in (under a post) | templates/blog/post_show.html.twig | templates/blog/post_show.html.twig:33 | GET /{_locale}/login?redirect_to= |  |  |
| Publish comment | templates/blog/_comment_form.html.twig | templates/blog/_comment_form.html.twig:36 | POST /{_locale}/blog/comment/{postSlug}/new | templates/blog/_comment_form.html.twig:9 |  |
| Edit post (under an own post) | templates/blog/post_show.html.twig | templates/blog/post_show.html.twig:71 | GET /{_locale}/admin/post/{id}/edit |  |  |
| search field | templates/components/BlogSearch.html.twig | templates/components/BlogSearch.html.twig:12 | re-renders the live component BlogSearch with the typed query |  | src/Twig/Components/BlogSearch.php::BlogSearch.getPosts |
| Show code | templates/debug/source_code.html.twig | templates/debug/source_code.html.twig:6 | opens the Bootstrap modal #sourceCodeModal |  |  |
| Controller code (tab) | templates/debug/source_code.html.twig | templates/debug/source_code.html.twig:21 | shows the code of the controller |  |  |
| Twig template code (tab) | templates/debug/source_code.html.twig | templates/debug/source_code.html.twig:24 | shows the code of the template |  |  |
| Sign in | templates/security/login.html.twig | templates/security/login.html.twig:43 | POST /{_locale}/login | templates/security/login.html.twig:20 |  |
| Toggle password visibility | templates/security/login.html.twig | templates/security/login.html.twig:32 | shows or hides the password typed |  | assets/controllers/login-controller.js:29 |
| Log in as the user John | templates/security/login.html.twig | templates/security/login.html.twig:72 | fills the form with the sample account john_user |  | assets/controllers/login-controller.js:19 |
| Log in as the user Jane | templates/security/login.html.twig | templates/security/login.html.twig:82 | fills the form with the sample account jane_admin |  | assets/controllers/login-controller.js:24 |
| Save changes (profile) | templates/user/edit.html.twig | templates/user/edit.html.twig:11 | POST /{_locale}/profile/edit | templates/user/edit.html.twig:8 |  |
| Change password | templates/user/edit.html.twig | templates/user/edit.html.twig:19 | GET /{_locale}/profile/change-password |  |  |
| Save changes (password) | templates/user/change_password.html.twig | templates/user/change_password.html.twig:13 | POST /{_locale}/profile/change-password | templates/user/change_password.html.twig:10 |  |
| Edit user | templates/user/change_password.html.twig | templates/user/change_password.html.twig:21 | GET /{_locale}/profile/edit |  |  |
| Post list (menu) | templates/admin/layout.html.twig | templates/admin/layout.html.twig:17 | GET /{_locale}/admin/post/ |  |  |
| Back to blog | templates/admin/layout.html.twig | templates/admin/layout.html.twig:22 | GET /{_locale}/blog/ |  |  |
| Show | templates/admin/blog/index.html.twig | templates/admin/blog/index.html.twig:28 | GET /{_locale}/admin/post/{id} |  |  |
| Edit | templates/admin/blog/index.html.twig | templates/admin/blog/index.html.twig:32 | GET /{_locale}/admin/post/{id}/edit |  |  |
| Create a new post | templates/admin/blog/index.html.twig | templates/admin/blog/index.html.twig:49 | GET /{_locale}/admin/post/new |  |  |
| Create post | templates/admin/blog/new.html.twig | templates/admin/blog/new.html.twig:15 | POST /{_locale}/admin/post/new | templates/admin/blog/new.html.twig:8 |  |
| Save and create new | templates/admin/blog/new.html.twig | templates/admin/blog/new.html.twig:18 | POST /{_locale}/admin/post/new, then the empty form again | templates/admin/blog/new.html.twig:8 |  |
| Back to the post list (creation) | templates/admin/blog/new.html.twig | templates/admin/blog/new.html.twig:19 | GET /{_locale}/admin/post/ |  |  |
| Edit contents | templates/admin/blog/show.html.twig | templates/admin/blog/show.html.twig:24 | GET /{_locale}/admin/post/{id}/edit |  |  |
| Save changes (post) | templates/admin/blog/_form.html.twig | templates/admin/blog/_form.html.twig:17 | POST /{_locale}/admin/post/{id}/edit | templates/admin/blog/_form.html.twig:14 |  |
| Back to the post list (editing) | templates/admin/blog/_form.html.twig | templates/admin/blog/_form.html.twig:22 | GET /{_locale}/admin/post/ |  |  |
| Show post | templates/admin/blog/edit.html.twig | templates/admin/blog/edit.html.twig:17 | GET /{_locale}/admin/post/{id} |  |  |
| Delete post | templates/admin/blog/_delete_form.html.twig | templates/admin/blog/_delete_form.html.twig:4 | opens the confirmation dialog | templates/admin/blog/_delete_form.html.twig:2 | assets/admin.js:34 |
| Cancel (confirmation) | templates/blog/_delete_post_confirmation.html.twig | templates/blog/_delete_post_confirmation.html.twig:10 | closes the dialog |  |  |
| Delete post (confirmation) | templates/blog/_delete_post_confirmation.html.twig | templates/blog/_delete_post_confirmation.html.twig:13 | POST /{_locale}/admin/post/{id}/delete |  | assets/admin.js:44 |
| calendar button of the publication date | templates/form/fields.html.twig | templates/form/fields.html.twig:13 | opens the flatpickr calendar |  | assets/js/flatpicker.js:8 |
| clear button of the publication date | templates/form/fields.html.twig | templates/form/fields.html.twig:14 | clears the date |  | assets/js/flatpicker.js:8 |
| tags field with autocomplete | templates/form/fields.html.twig | templates/form/fields.html.twig:20 | suggests the existing tags and keeps the typed ones as a comma-separated list |  | assets/admin.js:22 |

### form

| module | symbol | data | fields | used_by |
| --- | --- | --- | --- | --- |
| symfony/symfony-demo | src/Form/CommentType.php::CommentType | Comment | content | src/Controller/BlogController.php:119, src/Controller/BlogController.php:153 |
| symfony/symfony-demo | src/Form/PostType.php::PostType | Post | title, summary, content, publishedAt, tags | src/Controller/Admin/BlogController.php:84, src/Controller/Admin/BlogController.php:141 |
| symfony/symfony-demo | src/Form/UserType.php::UserType | User | username (disabled), fullName, email | src/Controller/UserController.php:43 |
| symfony/symfony-demo | src/Form/ChangePasswordType.php::ChangePasswordType | User | currentPassword (unmapped), newPassword (unmapped, hashed into password) | src/Controller/UserController.php:67 |
| symfony/symfony-demo | src/Form/Type/TagsInputType.php::TagsInputType | Tag collection as text |  | src/Form/PostType.php:69 |
| symfony/symfony-demo | src/Form/Type/DateTimePickerType.php::DateTimePickerType | DatePoint |  | src/Form/PostType.php:65 |

### twig_function

| name | module | symbol | at | used_by |
| --- | --- | --- | --- | --- |
| locales | symfony/symfony-demo | src/Twig/AppExtension.php::AppExtension.getLocales | src/Twig/AppExtension.php:47 | templates/default/_language_selector.html.twig:21 |
| is_rtl | symfony/symfony-demo | src/Twig/AppExtension.php::AppExtension.isRtl | src/Twig/AppExtension.php:66 | templates/base.html.twig:7, templates/base.html.twig:35, templates/default/_language_selector.html.twig:23 |
| link_source_file | symfony/symfony-demo | src/Twig/SourceCodeExtension.php::SourceCodeExtension.linkSourceFile | src/Twig/SourceCodeExtension.php:54 | templates/debug/source_code.html.twig:31, templates/debug/source_code.html.twig:39 |
| show_source_code | symfony/symfony-demo | src/Twig/SourceCodeExtension.php::SourceCodeExtension.showSourceCode | src/Twig/SourceCodeExtension.php:74 | templates/blog/index.html.twig:57, templates/blog/post_show.html.twig:84, templates/blog/search.html.twig:16, templates/security/login.html.twig:112, templates/user/edit.html.twig:26, templates/user/change_password.html.twig:28, templates/admin/blog/index.html.twig:56, templates/admin/blog/new.html.twig:28, templates/admin/blog/show.html.twig:35, templates/admin/blog/edit.html.twig:28, templates/bundles/TwigBundle/Exception/error.html.twig:29, templates/bundles/TwigBundle/Exception/error403.html.twig:29, templates/bundles/TwigBundle/Exception/error404.html.twig:29, templates/bundles/TwigBundle/Exception/error500.html.twig:29 |

### guard

| module | what | at | symbol |
| --- | --- | --- | --- |
| symfony/symfony-demo | the firewall main: login form, remember me, logout, on every path | config/packages/security.yaml:23 |  |
| symfony/symfony-demo | the firewall dev: security off for the profiler, the toolbar and the assets | config/packages/security.yaml:18 |  |
| symfony/symfony-demo | the voter of show, edit and delete of a Post: only its author | src/Security/PostVoter.php:47 | src/Security/PostVoter.php::PostVoter.voteOnAttribute |

### main

| module | declared_in | symbol | how |
| --- | --- | --- | --- |
| symfony/symfony-demo |  | public/index.php:7 | front controller of every web request: the Symfony Runtime calls the returned closure and serves the Kernel |
| symfony/symfony-demo |  | bin/console:17 | console application: php bin/console COMMAND |
| symfony/symfony-demo | importmap.php:15 | assets/app.js | entry point app of the import map, on every page |
| symfony/symfony-demo | importmap.php:19 | assets/admin.js | entry point admin of the import map, on the pages of the backend |

### command

| name | module | symbol | at | arguments | options | aliases |
| --- | --- | --- | --- | --- | --- | --- |
| app:add-user | symfony/symfony-demo | src/Command/AddUserCommand.php::AddUserCommand.__invoke | src/Command/AddUserCommand.php:52 | username, password, email, full-name | admin |  |
| app:delete-user | symfony/symfony-demo | src/Command/DeleteUserCommand.php::DeleteUserCommand.__invoke | src/Command/DeleteUserCommand.php:43 | username |  |  |
| app:list-users | symfony/symfony-demo | src/Command/ListUsersCommand.php::ListUsersCommand.__invoke | src/Command/ListUsersCommand.php:43 |  | send-to, max-results | app:users |

### fixture

| module | symbol | at | how |
| --- | --- | --- | --- |
| symfony/symfony-demo | src/DataFixtures/AppFixtures.php::AppFixtures.load | src/DataFixtures/AppFixtures.php:35 | php bin/console doctrine:fixtures:load, in dev and test |

### scheduled

| what | at | every | runs_in |
| --- | --- | --- | --- |
| End to End Tests: installs the demo in three ways, starts it and fetches its home page | .github/workflows/end_to_end_tests.yaml:6 | day at 02:00 UTC (0 2 * * *) | Github Actions |

### event

| module | what | symbol | at | emitted_at | runs_in |
| --- | --- | --- | --- | --- | --- |
| symfony/symfony-demo | kernel.request: redirect to the preferred language | src/EventSubscriber/RedirectToPreferredLocaleSubscriber.php::RedirectToPreferredLocaleSubscriber.onKernelRequest | src/EventSubscriber/RedirectToPreferredLocaleSubscriber.php:58 |  |  |
| symfony/symfony-demo | kernel.controller: record of the controller of the main request, for the source code viewer | src/EventSubscriber/ControllerSubscriber.php::ControllerSubscriber.registerCurrentController | src/EventSubscriber/ControllerSubscriber.php:36 |  |  |
| symfony/symfony-demo | kernel.exception: clearer message when the SQLite extension is missing | src/EventSubscriber/CheckRequirementsSubscriber.php::CheckRequirementsSubscriber.handleKernelException | src/EventSubscriber/CheckRequirementsSubscriber.php:50 |  |  |
| symfony/symfony-demo | console.error: the same message for four Doctrine commands | src/EventSubscriber/CheckRequirementsSubscriber.php::CheckRequirementsSubscriber.handleConsoleError | src/EventSubscriber/CheckRequirementsSubscriber.php:48 |  |  |
| symfony/symfony-demo | CommentCreatedEvent: e-mail to the author of the post | src/EventSubscriber/CommentNotificationSubscriber.php::CommentNotificationSubscriber.onCommentCreated | src/EventSubscriber/CommentNotificationSubscriber.php:43 | src/Controller/BlogController.php:135 |  |
| symfony/symfony-demo | form.submit of the post form: slug of a new post from its title |  | src/Form/PostType.php:76 |  |  |
| symfony/symfony-demo | browser submit of a form with data-confirmation: the confirmation dialog |  | assets/admin.js:34 |  |  |
| symfony/symfony-demo | browser submit of any form: CSRF token in a field and a cookie |  | assets/controllers/csrf_protection_controller.js:7 |  |  |
| symfony/symfony-demo | turbo:submit-start: CSRF token in a header (Turbo is not in the import map) |  | assets/controllers/csrf_protection_controller.js:13 |  |  |
| symfony/symfony-demo | turbo:submit-end: CSRF cookie removed (Turbo is not in the import map) |  | assets/controllers/csrf_protection_controller.js:21 |  |  |
| symfony/symfony-demo | browser DOMContentLoaded: links to the documentation in the source code viewer |  | assets/js/doclinks.js:4 |  |  |
|  | Tests, on a pull request or a push to main |  | .github/workflows/tests.yaml:4 |  | Github Actions |
|  | Lint, on a pull request or a push to main |  | .github/workflows/lint.yaml:4 |  | Github Actions |
|  | End to End Tests, started by hand |  | .github/workflows/end_to_end_tests.yaml:9 |  | Github Actions |
| symfony/symfony-demo | Composer post-install-cmd: the auto-scripts |  | composer.json:106 |  |  |
| symfony/symfony-demo | Composer post-update-cmd: the auto-scripts |  | composer.json:109 |  |  |
|  | dev container updateContentCommand: composer install |  | .devcontainer/devcontainer.json:9 |  | dev container |
|  | dev container postAttachCommand: server and Sass watcher |  | .devcontainer/devcontainer.json:12 |  | dev container |

### test

| module | at | runner | scope | methods |
| --- | --- | --- | --- | --- |
| symfony/symfony-demo | tests/Command/AddUserCommandTest.php:18 | phpunit | integration | 2 |
| symfony/symfony-demo | tests/Command/ListUsersCommandTest.php:16 | phpunit | integration | 3 |
| symfony/symfony-demo | tests/Controller/Admin/BlogControllerTest.php:37 | phpunit | integration | 7 |
| symfony/symfony-demo | tests/Controller/BlogControllerTest.php:29 | phpunit | integration | 4 |
| symfony/symfony-demo | tests/Controller/DefaultControllerTest.php:30 | phpunit | integration | 3 |
| symfony/symfony-demo | tests/Controller/UserControllerTest.php:35 | phpunit | integration | 3 |
| symfony/symfony-demo | tests/Form/DataTransformer/TagArrayToStringTransformerTest.php:24 | phpunit | unit | 6 |
| symfony/symfony-demo | tests/Twig/AppExtensionTest.php:17 | phpunit | unit | 2 |
| symfony/symfony-demo | tests/Utils/ValidatorTest.php:17 | phpunit | unit | 11 |

## 10. Routes and their callers

| name | kind | module | method | path | caller | handler | sent_at | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| homepage |  | symfony/symfony-demo | GET | /{_locale} | templates/base.html.twig:42 | config/routes.yaml:16 |  |  |
| homepage | redirect | symfony/symfony-demo | GET | /{_locale} | src/EventSubscriber/RedirectToPreferredLocaleSubscriber.php:81 | config/routes.yaml:16 |  |  |
| homepage | redirect | symfony/symfony-demo | GET | /{_locale} | src/Controller/UserController.php:75 | config/routes.yaml:16 |  |  |
| homepage | redirect | symfony/symfony-demo | GET | /{_locale} | config/packages/security.yaml:54 | config/routes.yaml:16 |  |  |
| homepage | test | symfony/symfony-demo | GET | /{_locale} | tests/Controller/DefaultControllerTest.php:91 | config/routes.yaml:16 | tests/Controller/DefaultControllerTest.php:41 |  |
| blog_index |  | symfony/symfony-demo | GET | /{_locale}/blog/ | templates/default/homepage.html.twig:27 | src/Controller/BlogController.php::BlogController.index |  |  |
| blog_index |  | symfony/symfony-demo | GET | /{_locale}/blog/ | templates/base.html.twig:52 | src/Controller/BlogController.php::BlogController.index |  |  |
| blog_index |  | symfony/symfony-demo | GET | /{_locale}/blog/ | templates/admin/layout.html.twig:22 | src/Controller/BlogController.php::BlogController.index |  |  |
| blog_index |  | symfony/symfony-demo | GET | /{_locale}/blog/ | templates/blog/_post_tags.html.twig:4 | src/Controller/BlogController.php::BlogController.index |  |  |
| blog_index | link in the feed | symfony/symfony-demo | GET | /{_locale}/blog/ | templates/blog/index.xml.twig:8 | src/Controller/BlogController.php::BlogController.index |  |  |
| blog_index |  | symfony/symfony-demo | GET | /{_locale}/blog/ | templates/bundles/TwigBundle/Exception/error.html.twig:22 | src/Controller/BlogController.php::BlogController.index |  |  |
| blog_index |  | symfony/symfony-demo | GET | /{_locale}/blog/ | templates/bundles/TwigBundle/Exception/error404.html.twig:22 | src/Controller/BlogController.php::BlogController.index |  |  |
| blog_index |  | symfony/symfony-demo | GET | /{_locale}/blog/ | templates/bundles/TwigBundle/Exception/error500.html.twig:22 | src/Controller/BlogController.php::BlogController.index |  |  |
| blog_index | redirect | symfony/symfony-demo | GET | /{_locale}/blog/ | src/Controller/SecurityController.php:46 | src/Controller/BlogController.php::BlogController.index |  |  |
| blog_index | redirect | symfony/symfony-demo | GET | /{_locale}/blog/ | config/packages/security.yaml:41 | src/Controller/BlogController.php::BlogController.index |  |  |
| blog_index | fallback of a dynamic link | symfony/symfony-demo | GET | /{_locale}/blog/ | templates/default/_language_selector.html.twig:24 | src/Controller/BlogController.php::BlogController.index |  | the link names the current route, whichever it is; blog_index only where there is none |
| blog_index | test | symfony/symfony-demo | GET | /{_locale}/blog/ | tests/Controller/BlogControllerTest.php:34 | src/Controller/BlogController.php::BlogController.index |  |  |
| blog_index | test | symfony/symfony-demo | GET | /{_locale}/blog/ | tests/Controller/BlogControllerTest.php:80 | src/Controller/BlogController.php::BlogController.index |  |  |
| blog_index | test | symfony/symfony-demo | GET | /{_locale}/blog/ | tests/Controller/DefaultControllerTest.php:92 | src/Controller/BlogController.php::BlogController.index | tests/Controller/DefaultControllerTest.php:41 |  |
| blog_rss | alternate link in the head | symfony/symfony-demo | GET | /{_locale}/blog/rss.xml | templates/base.html.twig:13 | src/Controller/BlogController.php::BlogController.index |  |  |
| blog_rss |  | symfony/symfony-demo | GET | /{_locale}/blog/rss.xml | templates/blog/_rss.html.twig:2 | src/Controller/BlogController.php::BlogController.index |  |  |
| blog_rss | test | symfony/symfony-demo | GET | /{_locale}/blog/rss.xml | tests/Controller/BlogControllerTest.php:48 | src/Controller/BlogController.php::BlogController.index |  |  |
| blog_index_paginated |  | symfony/symfony-demo | GET | /{_locale}/blog/page/{page} | templates/blog/index.html.twig:18 | src/Controller/BlogController.php::BlogController.index |  |  |
| blog_index_paginated |  | symfony/symfony-demo | GET | /{_locale}/blog/page/{page} | templates/blog/index.html.twig:34 | src/Controller/BlogController.php::BlogController.index |  |  |
| blog_index_paginated |  | symfony/symfony-demo | GET | /{_locale}/blog/page/{page} | templates/blog/index.html.twig:40 | src/Controller/BlogController.php::BlogController.index |  |  |
| blog_post |  | symfony/symfony-demo | GET | /{_locale}/blog/posts/{slug} | templates/blog/_post.html.twig:3 | src/Controller/BlogController.php::BlogController.postShow |  |  |
| blog_post | link in the feed | symfony/symfony-demo | GET | /{_locale}/blog/posts/{slug} | templates/blog/index.xml.twig:15 | src/Controller/BlogController.php::BlogController.postShow |  |  |
| blog_post | link in the feed | symfony/symfony-demo | GET | /{_locale}/blog/posts/{slug} | templates/blog/index.xml.twig:16 | src/Controller/BlogController.php::BlogController.postShow |  |  |
| blog_post | redirect | symfony/symfony-demo | GET | /{_locale}/blog/posts/{slug} | src/Controller/BlogController.php:137 | src/Controller/BlogController.php::BlogController.postShow |  |  |
| blog_post | link in an e-mail | symfony/symfony-demo | GET | /{_locale}/blog/posts/{slug} | src/EventSubscriber/CommentNotificationSubscriber.php:60 | src/Controller/BlogController.php::BlogController.postShow |  |  |
| blog_post | test | symfony/symfony-demo | GET | /{_locale}/blog/posts/{slug} | tests/Controller/BlogControllerTest.php:83 | src/Controller/BlogController.php::BlogController.postShow |  | a click on the first link of the list: the path is in the rendered page |
| blog_post | test | symfony/symfony-demo | GET | /{_locale}/blog/posts/{slug} | tests/Controller/DefaultControllerTest.php:67 | src/Controller/BlogController.php::BlogController.postShow |  |  |
| comment_new | form | symfony/symfony-demo | POST | /{_locale}/blog/comment/{postSlug}/new | templates/blog/_comment_form.html.twig:9 | src/Controller/BlogController.php::BlogController.commentNew |  |  |
| comment_new | test | symfony/symfony-demo | POST | /{_locale}/blog/comment/{postSlug}/new | tests/Controller/BlogControllerTest.php:84 | src/Controller/BlogController.php::BlogController.commentNew |  | a form submitted by the label of its button |
| blog_search |  | symfony/symfony-demo | GET | /{_locale}/blog/search | templates/base.html.twig:66 | src/Controller/BlogController.php::BlogController.search |  |  |
| blog_search | test | symfony/symfony-demo | GET | /{_locale}/blog/search | tests/Controller/BlogControllerTest.php:96 | src/Controller/BlogController.php::BlogController.search |  |  |
| security_login |  | symfony/symfony-demo | GET | /{_locale}/login | templates/blog/post_show.html.twig:33 | src/Controller/SecurityController.php::SecurityController.login |  |  |
| security_login | redirect | symfony/symfony-demo | GET | /{_locale}/login | config/packages/security.yaml:35 | src/Controller/SecurityController.php::SecurityController.login |  | from every protected page, for an anonymous visitor |
| security_login | form | symfony/symfony-demo | POST | /{_locale}/login | templates/security/login.html.twig:20 | config/packages/security.yaml:32 |  | answered by the firewall, not by the controller action |
| security_login | test | symfony/symfony-demo | GET | /{_locale}/login | tests/Controller/DefaultControllerTest.php:93 | src/Controller/SecurityController.php::SecurityController.login | tests/Controller/DefaultControllerTest.php:41 |  |
| user_edit |  | symfony/symfony-demo | GET | /{_locale}/profile/edit | templates/base.html.twig:77 | src/Controller/UserController.php::UserController.edit |  |  |
| user_edit |  | symfony/symfony-demo | GET | /{_locale}/profile/edit | templates/user/change_password.html.twig:21 | src/Controller/UserController.php::UserController.edit |  |  |
| user_edit | redirect | symfony/symfony-demo | GET | /{_locale}/profile/edit | src/Controller/UserController.php:51 | src/Controller/UserController.php::UserController.edit |  |  |
| user_edit | form | symfony/symfony-demo | POST | /{_locale}/profile/edit | templates/user/edit.html.twig:8 | src/Controller/UserController.php::UserController.edit |  |  |
| user_edit | test | symfony/symfony-demo | GET | /{_locale}/profile/edit | tests/Controller/UserControllerTest.php:52 | src/Controller/UserController.php::UserController.edit | tests/Controller/UserControllerTest.php:41 |  |
| user_edit | test | symfony/symfony-demo | GET | /{_locale}/profile/edit | tests/Controller/UserControllerTest.php:70 | src/Controller/UserController.php::UserController.edit |  |  |
| user_edit | test | symfony/symfony-demo | POST | /{_locale}/profile/edit | tests/Controller/UserControllerTest.php:71 | src/Controller/UserController.php::UserController.edit |  | a form submitted by the label of its button |
| user_change_password |  | symfony/symfony-demo | GET | /{_locale}/profile/change-password | templates/user/edit.html.twig:19 | src/Controller/UserController.php::UserController.changePassword |  |  |
| user_change_password | form | symfony/symfony-demo | POST | /{_locale}/profile/change-password | templates/user/change_password.html.twig:10 | src/Controller/UserController.php::UserController.changePassword |  |  |
| user_change_password | test | symfony/symfony-demo | GET | /{_locale}/profile/change-password | tests/Controller/UserControllerTest.php:53 | src/Controller/UserController.php::UserController.changePassword | tests/Controller/UserControllerTest.php:41 |  |
| user_change_password | test | symfony/symfony-demo | GET | /{_locale}/profile/change-password | tests/Controller/UserControllerTest.php:96 | src/Controller/UserController.php::UserController.changePassword |  |  |
| user_change_password | test | symfony/symfony-demo | POST | /{_locale}/profile/change-password | tests/Controller/UserControllerTest.php:97 | src/Controller/UserController.php::UserController.changePassword |  | a form submitted by the label of its button |
| admin_index |  | symfony/symfony-demo | GET | /{_locale}/admin/post/ | templates/default/homepage.html.twig:40 | src/Controller/Admin/BlogController.php::BlogController.index |  |  |
| admin_index | redirect | symfony/symfony-demo | GET | /{_locale}/admin/post/ | src/Controller/SecurityController.php:53 | src/Controller/Admin/BlogController.php::BlogController.index |  | saved in the session as the target of the next sign-in |
| admin_post_index |  | symfony/symfony-demo | GET | /{_locale}/admin/post/ | templates/base.html.twig:58 | src/Controller/Admin/BlogController.php::BlogController.index |  |  |
| admin_post_index |  | symfony/symfony-demo | GET | /{_locale}/admin/post/ | templates/admin/layout.html.twig:17 | src/Controller/Admin/BlogController.php::BlogController.index |  |  |
| admin_post_index |  | symfony/symfony-demo | GET | /{_locale}/admin/post/ | templates/admin/blog/_form.html.twig:22 | src/Controller/Admin/BlogController.php::BlogController.index |  |  |
| admin_post_index |  | symfony/symfony-demo | GET | /{_locale}/admin/post/ | templates/admin/blog/new.html.twig:19 | src/Controller/Admin/BlogController.php::BlogController.index |  |  |
| admin_post_index | redirect | symfony/symfony-demo | GET | /{_locale}/admin/post/ | src/Controller/Admin/BlogController.php:110 | src/Controller/Admin/BlogController.php::BlogController.index |  |  |
| admin_post_index | redirect | symfony/symfony-demo | GET | /{_locale}/admin/post/ | src/Controller/Admin/BlogController.php:168 | src/Controller/Admin/BlogController.php::BlogController.index |  |  |
| admin_post_index | redirect | symfony/symfony-demo | GET | /{_locale}/admin/post/ | src/Controller/Admin/BlogController.php:181 | src/Controller/Admin/BlogController.php::BlogController.index |  |  |
| admin_index | test | symfony/symfony-demo | GET | /{_locale}/admin/post/ | tests/Controller/Admin/BlogControllerTest.php:71 | src/Controller/Admin/BlogController.php::BlogController.index | tests/Controller/Admin/BlogControllerTest.php:64 |  |
| admin_index | test | symfony/symfony-demo | GET | /{_locale}/admin/post/ | tests/Controller/Admin/BlogControllerTest.php:79 | src/Controller/Admin/BlogController.php::BlogController.index |  |  |
| admin_index | test | symfony/symfony-demo | GET | /{_locale}/admin/post/ | tests/Controller/DefaultControllerTest.php:98 | src/Controller/Admin/BlogController.php::BlogController.index | tests/Controller/DefaultControllerTest.php:80 |  |
| admin_post_new |  | symfony/symfony-demo | GET | /{_locale}/admin/post/new | templates/admin/blog/index.html.twig:49 | src/Controller/Admin/BlogController.php::BlogController.new |  |  |
| admin_post_new | redirect | symfony/symfony-demo | GET | /{_locale}/admin/post/new | src/Controller/Admin/BlogController.php:107 | src/Controller/Admin/BlogController.php::BlogController.new |  |  |
| admin_post_new | form | symfony/symfony-demo | POST | /{_locale}/admin/post/new | templates/admin/blog/new.html.twig:8 | src/Controller/Admin/BlogController.php::BlogController.new |  |  |
| admin_post_new | test | symfony/symfony-demo | GET | /{_locale}/admin/post/new | tests/Controller/Admin/BlogControllerTest.php:100 | src/Controller/Admin/BlogController.php::BlogController.new |  |  |
| admin_post_new | test | symfony/symfony-demo | POST | /{_locale}/admin/post/new | tests/Controller/Admin/BlogControllerTest.php:101 | src/Controller/Admin/BlogController.php::BlogController.new |  | a form submitted by the label of its button |
| admin_post_new | test | symfony/symfony-demo | GET | /{_locale}/admin/post/new | tests/Controller/Admin/BlogControllerTest.php:125 | src/Controller/Admin/BlogController.php::BlogController.new |  |  |
| admin_post_new | test | symfony/symfony-demo | POST | /{_locale}/admin/post/new | tests/Controller/Admin/BlogControllerTest.php:131 | src/Controller/Admin/BlogController.php::BlogController.new |  | a form submitted by the test client |
| admin_post_new | test | symfony/symfony-demo | POST | /{_locale}/admin/post/new | tests/Controller/Admin/BlogControllerTest.php:134 | src/Controller/Admin/BlogController.php::BlogController.new |  | a form submitted by the test client |
| admin_post_new | test | symfony/symfony-demo | GET | /{_locale}/admin/post/new | tests/Controller/DefaultControllerTest.php:99 | src/Controller/Admin/BlogController.php::BlogController.new | tests/Controller/DefaultControllerTest.php:80 |  |
| admin_post_show |  | symfony/symfony-demo | GET | /{_locale}/admin/post/{id} | templates/admin/blog/index.html.twig:28 | src/Controller/Admin/BlogController.php::BlogController.show |  |  |
| admin_post_show |  | symfony/symfony-demo | GET | /{_locale}/admin/post/{id} | templates/admin/blog/edit.html.twig:17 | src/Controller/Admin/BlogController.php::BlogController.show |  |  |
| admin_post_show | test | symfony/symfony-demo | GET | /{_locale}/admin/post/{id} | tests/Controller/Admin/BlogControllerTest.php:72 | src/Controller/Admin/BlogController.php::BlogController.show | tests/Controller/Admin/BlogControllerTest.php:64 |  |
| admin_post_show | test | symfony/symfony-demo | GET | /{_locale}/admin/post/{id} | tests/Controller/Admin/BlogControllerTest.php:145 | src/Controller/Admin/BlogController.php::BlogController.show |  |  |
| admin_post_show | test | symfony/symfony-demo | GET | /{_locale}/admin/post/{id} | tests/Controller/Admin/BlogControllerTest.php:184 | src/Controller/Admin/BlogController.php::BlogController.show |  |  |
| admin_post_show | test | symfony/symfony-demo | GET | /{_locale}/admin/post/{id} | tests/Controller/DefaultControllerTest.php:100 | src/Controller/Admin/BlogController.php::BlogController.show | tests/Controller/DefaultControllerTest.php:80 |  |
| admin_post_edit |  | symfony/symfony-demo | GET | /{_locale}/admin/post/{id}/edit | templates/admin/blog/index.html.twig:32 | src/Controller/Admin/BlogController.php::BlogController.edit |  |  |
| admin_post_edit |  | symfony/symfony-demo | GET | /{_locale}/admin/post/{id}/edit | templates/admin/blog/show.html.twig:24 | src/Controller/Admin/BlogController.php::BlogController.edit |  |  |
| admin_post_edit |  | symfony/symfony-demo | GET | /{_locale}/admin/post/{id}/edit | templates/blog/post_show.html.twig:71 | src/Controller/Admin/BlogController.php::BlogController.edit |  |  |
| admin_post_edit | redirect | symfony/symfony-demo | GET | /{_locale}/admin/post/{id}/edit | src/Controller/Admin/BlogController.php:148 | src/Controller/Admin/BlogController.php::BlogController.edit |  |  |
| admin_post_edit | form | symfony/symfony-demo | POST | /{_locale}/admin/post/{id}/edit | templates/admin/blog/_form.html.twig:14 | src/Controller/Admin/BlogController.php::BlogController.edit |  |  |
| admin_post_edit | test | symfony/symfony-demo | GET | /{_locale}/admin/post/{id}/edit | tests/Controller/Admin/BlogControllerTest.php:73 | src/Controller/Admin/BlogController.php::BlogController.edit | tests/Controller/Admin/BlogControllerTest.php:64 |  |
| admin_post_edit | test | symfony/symfony-demo | GET | /{_locale}/admin/post/{id}/edit | tests/Controller/Admin/BlogControllerTest.php:160 | src/Controller/Admin/BlogController.php::BlogController.edit |  |  |
| admin_post_edit | test | symfony/symfony-demo | POST | /{_locale}/admin/post/{id}/edit | tests/Controller/Admin/BlogControllerTest.php:161 | src/Controller/Admin/BlogController.php::BlogController.edit |  | a form submitted by the label of its button |
| admin_post_edit | test | symfony/symfony-demo | GET | /{_locale}/admin/post/{id}/edit | tests/Controller/DefaultControllerTest.php:101 | src/Controller/Admin/BlogController.php::BlogController.edit | tests/Controller/DefaultControllerTest.php:80 |  |
| admin_post_delete | form | symfony/symfony-demo | POST | /{_locale}/admin/post/{id}/delete | templates/admin/blog/_delete_form.html.twig:2 | src/Controller/Admin/BlogController.php::BlogController.delete |  |  |
| admin_post_delete | test | symfony/symfony-demo | POST | /{_locale}/admin/post/{id}/delete | tests/Controller/Admin/BlogControllerTest.php:74 | src/Controller/Admin/BlogController.php::BlogController.delete | tests/Controller/Admin/BlogControllerTest.php:64 |  |
| admin_post_delete | test | symfony/symfony-demo | POST | /{_locale}/admin/post/{id}/delete | tests/Controller/Admin/BlogControllerTest.php:185 | src/Controller/Admin/BlogController.php::BlogController.delete |  | a form submitted by the test client |

## 11. Calls to external services

| method | to | what | caller |
| --- | --- | --- | --- |
|  | the mail transport of MAILER_DSN | the e-mail about a new comment, to the author of the post; delivery is disabled in dev and test | src/EventSubscriber/CommentNotificationSubscriber.php:83 |
|  | the mail transport of MAILER_DSN | the table of users, to the address of --send-to; delivery is disabled in dev and test | src/Command/ListUsersCommand.php:134 |
| GET | jsDelivr | the script idiomorph, loaded by the browser while FRANKENPHP_HOT_RELOAD is set | templates/base.html.twig:30 |
| GET | jsDelivr | the script frankenphp-hot-reload, loaded by the browser while FRANKENPHP_HOT_RELOAD is set | templates/base.html.twig:31 |
|  | github | git clone of the public repository over HTTPS | .github/workflows/end_to_end_tests.yaml:124 |
|  | github | REST: the label bug is read | .github/workflows/end_to_end_tests.yaml:204 |
|  | github | REST: the label bug is created when it is missing | .github/workflows/end_to_end_tests.yaml:206 |
|  | github | REST: the open issues are listed | .github/workflows/end_to_end_tests.yaml:212 |
|  | github | REST: an issue is created when an installation failed and none is open | .github/workflows/end_to_end_tests.yaml:221 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | through | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| sqlite/symfony_demo_post | SQLite table through Doctrine ORM | src/Entity/Post.php:33 | entità | src/Controller/Admin/BlogController.php::BlogController.new, src/Controller/Admin/BlogController.php::BlogController.edit, src/Controller/Admin/BlogController.php::BlogController.delete, src/DataFixtures/AppFixtures.php::AppFixtures.loadPosts | src/Repository/PostRepository.php::PostRepository.findLatest, src/Repository/PostRepository.php::PostRepository.findBySearchQuery, src/Controller/BlogController.php::BlogController.postShow, src/Controller/BlogController.php::BlogController.commentNew, src/Controller/Admin/BlogController.php::BlogController.index, src/Controller/Admin/BlogController.php::BlogController.show, src/Controller/Admin/BlogController.php::BlogController.edit, src/Controller/Admin/BlogController.php::BlogController.delete, src/EventSubscriber/CommentNotificationSubscriber.php::CommentNotificationSubscriber.onCommentCreated | `{"reads": ["src/Controller/BlogController.php::BlogController.index", "src/Twig/Components/BlogSearch.php::BlogSearch.getPosts"]}` |  |
| sqlite/symfony_demo_post_tag | SQLite join table of Post and Tag | src/Entity/Post.php:77 | entità | src/Controller/Admin/BlogController.php::BlogController.new, src/Controller/Admin/BlogController.php::BlogController.edit, src/Controller/Admin/BlogController.php::BlogController.delete, src/DataFixtures/AppFixtures.php::AppFixtures.loadPosts | src/Repository/PostRepository.php::PostRepository.findLatest, templates/blog/_post_tags.html.twig:3 |  |  |
| sqlite/symfony_demo_comment | SQLite table through Doctrine ORM | src/Entity/Comment.php:30 | entità | src/Controller/BlogController.php::BlogController.commentNew, src/Controller/Admin/BlogController.php::BlogController.delete, src/DataFixtures/AppFixtures.php::AppFixtures.loadPosts | templates/blog/post_show.html.twig:42, templates/blog/post_show.html.twig:45 |  | the deletion of a post removes its comments by orphanRemoval (src/Entity/Post.php:69), the fixtures write them by cascade |
| sqlite/symfony_demo_tag | SQLite table through Doctrine ORM | src/Entity/Tag.php:25 | entità | src/Form/DataTransformer/TagArrayToStringTransformer.php::TagArrayToStringTransformer.reverseTransform, src/DataFixtures/AppFixtures.php::AppFixtures.loadTags | src/Controller/BlogController.php::BlogController.index, src/Form/Type/TagsInputType.php::TagsInputType.buildView, src/Form/DataTransformer/TagArrayToStringTransformer.php::TagArrayToStringTransformer.reverseTransform, src/Repository/PostRepository.php::PostRepository.findLatest, templates/blog/_post_tags.html.twig:3 | `{"writes": ["src/Controller/Admin/BlogController.php::BlogController.new", "src/Controller/Admin/BlogController.php::BlogController.edit"]}` |  |
| sqlite/symfony_demo_user | SQLite table through Doctrine ORM | src/Entity/User.php:30 | entità | src/Controller/UserController.php::UserController.edit, src/Controller/UserController.php::UserController.changePassword, src/Command/AddUserCommand.php::AddUserCommand.__invoke, src/Command/DeleteUserCommand.php::DeleteUserCommand.__invoke, src/DataFixtures/AppFixtures.php::AppFixtures.loadUsers | config/packages/security.yaml:14, src/Command/AddUserCommand.php::AddUserCommand.validateUserData, src/Command/DeleteUserCommand.php::DeleteUserCommand.__invoke, src/Command/ListUsersCommand.php::ListUsersCommand.__invoke, src/EventSubscriber/CommentNotificationSubscriber.php::CommentNotificationSubscriber.onCommentCreated, src/Repository/PostRepository.php::PostRepository.findLatest, templates/blog/post_show.html.twig:10, templates/blog/post_show.html.twig:49, templates/admin/blog/show.html.twig:10 |  |  |
| session/target path of the firewall main | session value | config/packages/framework.yaml:10 | entità | src/Controller/SecurityController.php::SecurityController.login | config/packages/security.yaml:30 |  |  |
| session/flash messages | session value | config/packages/framework.yaml:10 | entità | src/Controller/UserController.php::UserController.edit, src/Controller/Admin/BlogController.php::BlogController.new, src/Controller/Admin/BlogController.php::BlogController.edit, src/Controller/Admin/BlogController.php::BlogController.delete | templates/default/_flash_messages.html.twig:19 |  |  |
| cookies/remember me | browser cookie signed with the kernel secret, one week | config/packages/security.yaml:45 | entità | config/packages/security.yaml:45 | config/packages/security.yaml:45 |  | written and read by the security bundle, when the checkbox of templates/security/login.html.twig:37 is ticked |
| cookies/csrf token | browser cookie of the stateless CSRF protection | config/packages/csrf.yaml:8 | entità | assets/controllers/csrf_protection_controller.js::generateCsrfToken, assets/controllers/csrf_protection_controller.js::removeCsrfToken | config/packages/csrf.yaml:7 |  | read by the framework |
| filesystem/var/log | log file of the environment, dev and test | config/packages/monolog.yaml:10, config/packages/monolog.yaml:29 | filesystem | src/Command/DeleteUserCommand.php::DeleteUserCommand.__invoke | .github/workflows/end_to_end_tests.yaml:55, .github/workflows/end_to_end_tests.yaml:102, .github/workflows/end_to_end_tests.yaml:146 |  | the one logger call of the project; the framework and the bundles write to the same file |
| filesystem/source files of the controllers and templates | PHP and Twig files of the project read at run time | src/Twig/SourceCodeExtension.php:98 | filesystem |  | src/Twig/SourceCodeExtension.php::SourceCodeExtension.getController, src/Twig/SourceCodeExtension.php::SourceCodeExtension.getTemplateSource |  |  |

## 13. Configuration

| kind | declared_in | key | reads | through | note | value |
| --- | --- | --- | --- | --- | --- | --- |
|  | .env, phpunit.dist.xml:16 | APP_ENV | public/index.php:8, bin/console:18, tests/object-manager.php:19 |  |  |  |
|  |  | APP_DEBUG | public/index.php:8, bin/console:18, tests/bootstrap.php:20, tests/object-manager.php:19 |  |  |  |
|  | .env, .env.local.demo, .env.test | APP_SECRET | config/packages/framework.yaml:3 | `{"reads": ["config/packages/security.yaml:46"]}` |  |  |
|  | .env | APP_SHARE_DIR |  |  | read by the framework only |  |
|  | .env, .env.test | DATABASE_URL | config/packages/doctrine.yaml:3 |  |  |  |
|  |  | TEST_TOKEN | config/packages/doctrine.yaml:30 |  |  |  |
|  | .env | MAILER_DSN | config/packages/mailer.yaml:3 |  | replaced by a literal in dev and test (config/packages/mailer.yaml:9 and :15) |  |
|  | .env | DEFAULT_URI | config/packages/routing.yaml:5 |  |  |  |
|  | .env.test | KERNEL_CLASS |  |  | read by the framework's KernelTestCase only |  |
|  |  | VAR_DUMPER_SERVER | config/packages/debug.yaml:5 |  |  |  |
|  |  | FRANKENPHP_HOT_RELOAD | templates/base.html.twig:27 |  |  |  |
|  | phpunit.dist.xml:17 | SHELL_VERBOSITY |  |  | read by the framework only |  |
|  | .devcontainer/devcontainer.json:17 | SYMFONY_TRUSTED_PROXIES |  |  | read by the framework only |  |
|  | .devcontainer/devcontainer.json:18 | SYMFONY_TRUSTED_HEADERS |  |  | read by the framework only |  |
| container parameter | config/services.yaml:10 | app.locale | config/services.yaml:23, config/routes.yaml:19, config/routes.yaml:25, config/packages/translation.yaml:3 |  |  | en |
| container parameter | config/services.yaml:11 | app.notifications.email_sender | src/EventSubscriber/CommentNotificationSubscriber.php:35, src/Command/ListUsersCommand.php:66 |  |  | anonymous@example.com |
| container parameter | config/packages/framework.yaml:7 | kernel.enabled_locales | config/services.yaml:22 | `{"reads": ["src/Twig/AppExtension.php:35", "src/EventSubscriber/RedirectToPreferredLocaleSubscriber.php:35"]}` |  | 30 locales |
| container parameter of the framework |  | kernel.project_dir | src/Twig/SourceCodeExtension.php:40, config/packages/doctrine.yaml:22, config/packages/translation.yaml:7 |  |  |  |
| class constant | src/Pagination/Paginator.php:29 | PAGE_SIZE | src/Pagination/Paginator.php:41, src/Repository/PostRepository.php:66, tests/Controller/BlogControllerTest.php:39, tests/Controller/BlogControllerTest.php:53 |  |  | 10 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | runner | scope | before | needs | note | in_daodan | from_docs | configured_in | whole_system | also_in | port | port_in | surface | interactive |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | symfony/symfony-demo |  |  | . | vendor/bin/phpunit | ci | dichiarato | .github/workflows/tests.yaml:50 | run: vendor/bin/phpunit | Runs the whole PHPUnit suite on Ubuntu with PHP 8.4 and 8.5, macOS and Windows. | phpunit | integration | `[{"root": ".", "argv": ["composer", "install", "--ansi", "--no-interaction", "--no-progress"], "declared_in": ".github/workflows/tests.yaml:47"}]` | `{"tools": [{"name": "php 8.4 or 8.5 with intl, mbstring, pdo_sqlite and zip", "at": ".github/workflows/tests.yaml:39"}, {"name": "composer v2", "at": ".github/workflows/tests.yaml:41"}], "files": [{"name": "vendor/autoload.php", "at": "tests/bootstrap.php:14"}, {"name": "data/database_test.sqlite", "at": "data/database_test.sqlite"}], "env": [{"name": "APP_ENV", "at": "phpunit.dist.xml:16"}, {"name": "APP_SECRET", "at": "config/packages/framework.yaml:3"}, {"name": "DATABASE_URL", "at": "config/packages/doctrine.yaml:3"}, {"name": "DEFAULT_URI", "at": "config/packages/routing.yaml:5"}, {"name": "KERNEL_CLASS", "at": "tests/Command/AbstractCommandTestCase.php:18"}]}` | One suite for the unit tests (validator, Twig extension, tag transformer), the console command tests and the functional tests of the controllers with the in-process client. On Windows the tests of app:add-user are skipped. No step prepares a test database; that the suite uses the tracked data/database_test.sqlite is inferred from its name, because the address is in .env.test, which was not opened. | not measured |  |  |  |  |  |  |  |  |
| tests | symfony/symfony-demo |  |  | . | vendor/bin/phpunit | project | dichiarato | phpunit.dist.xml:20 | <testsuites> | The runner's own command on the configuration of the project, which takes every test of the folder tests. | phpunit | integration |  | `{"files": [{"name": "vendor/autoload.php", "at": "tests/bootstrap.php:14"}, {"name": "data/database_test.sqlite", "at": "data/database_test.sqlite"}], "env": [{"name": "APP_ENV", "at": "phpunit.dist.xml:16"}, {"name": "APP_SECRET", "at": "config/packages/framework.yaml:3"}, {"name": "DATABASE_URL", "at": "config/packages/doctrine.yaml:3"}, {"name": "DEFAULT_URI", "at": "config/packages/routing.yaml:5"}, {"name": "KERNEL_CLASS", "at": "tests/Command/AbstractCommandTestCase.php:18"}]}` | The configuration does not write the words of the command: they are PHPUnit's own. | not measured |  |  |  |  |  |  |  |  |
| tests | symfony/symfony-demo |  |  | . | ./bin/phpunit | project | dichiarato | README.md:73 | ./bin/phpunit | Runs the whole PHPUnit suite through the wrapper of the project. | phpunit | integration |  | `{"files": [{"name": "vendor/phpunit/phpunit/phpunit", "at": "bin/phpunit:4"}, {"name": "data/database_test.sqlite", "at": "data/database_test.sqlite"}], "env": [{"name": "APP_ENV", "at": "phpunit.dist.xml:16"}, {"name": "APP_SECRET", "at": "config/packages/framework.yaml:3"}, {"name": "DATABASE_URL", "at": "config/packages/doctrine.yaml:3"}, {"name": "DEFAULT_URI", "at": "config/packages/routing.yaml:5"}, {"name": "KERNEL_CLASS", "at": "tests/Command/AbstractCommandTestCase.php:18"}]}` |  | not measured | yes | phpunit.dist.xml:20 |  |  |  |  |  |  |
| tests |  |  |  | . | curl, --fail, --max-time, 5, --no-progress-meter, --output, home.html, -v, http://127.0.0.1:8000/ | ci | dichiarato | .github/workflows/end_to_end_tests.yaml:133 | curl --fail --max-time 5 | Smoke test of an installation: the home page of the started application must answer within five seconds. | curl | integration | `[{"root": ".", "argv": ["git", "clone", "https://github.com/symfony/demo.git", "${{ github.job }}"], "declared_in": ".github/workflows/end_to_end_tests.yaml:124"}, {"root": ".", "argv": ["composer", "install"], "declared_in": ".github/workflows/end_to_end_tests.yaml:126"}, {"root": ".", "argv": ["php", "bin/console", "about"], "declared_in": ".github/workflows/end_to_end_tests.yaml:131"}, {"root": ".", "argv": ["symfony", "server:start", "-d", "--no-tls"], "declared_in": ".github/workflows/end_to_end_tests.yaml:132"}]` | `{"tools": [{"name": "php 8.4 with pdo_sqlite, intl and the other extensions listed", "at": ".github/workflows/end_to_end_tests.yaml:118"}, {"name": "symfony-cli", "at": ".github/workflows/end_to_end_tests.yaml:120"}]}` | It runs in the folder of the clone (working-directory ${{ github.job }}), which is the project's root; also_in runs the same words on the demo installed with symfony new --demo and with composer create-project. | not measured |  |  | yes | .github/workflows/end_to_end_tests.yaml:42, .github/workflows/end_to_end_tests.yaml:89 | 8000 | .github/workflows/end_to_end_tests.yaml:133 |  |  |
| starts | symfony/symfony-demo | Blog |  | . | symfony, server:start, -d, --no-tls | ci | dichiarato | .github/workflows/end_to_end_tests.yaml:132 | symfony server:start -d --no-tls | Starts the Symfony CLI's local server in the background, without TLS, and leaves it running. |  |  | `[{"root": ".", "argv": ["git", "clone", "https://github.com/symfony/demo.git", "${{ github.job }}"], "declared_in": ".github/workflows/end_to_end_tests.yaml:124"}, {"root": ".", "argv": ["composer", "install"], "declared_in": ".github/workflows/end_to_end_tests.yaml:126"}, {"root": ".", "argv": ["php", "bin/console", "about"], "declared_in": ".github/workflows/end_to_end_tests.yaml:131"}]` | `{"tools": [{"name": "php 8.4 with pdo_sqlite, intl and the other extensions listed", "at": ".github/workflows/end_to_end_tests.yaml:118"}, {"name": "symfony-cli", "at": ".github/workflows/end_to_end_tests.yaml:120"}], "env": [{"name": "APP_ENV", "at": "public/index.php:8"}, {"name": "APP_SECRET", "at": "config/packages/framework.yaml:3"}, {"name": "DATABASE_URL", "at": "config/packages/doctrine.yaml:3"}, {"name": "DEFAULT_URI", "at": "config/packages/routing.yaml:5"}]}` | The same server serves the Backend, under /{_locale}/admin/post/; the workflow only fetches the home page. | not measured |  |  |  | .github/workflows/end_to_end_tests.yaml:41, .github/workflows/end_to_end_tests.yaml:88 | 8000 | .github/workflows/end_to_end_tests.yaml:133 | web |  |
| starts | symfony/symfony-demo | Blog |  | . | symfony, server:start | project | dichiarato | .devcontainer/devcontainer.json:13 | symfony server:start | Starts the Symfony CLI's local server when a person attaches to the dev container. |  |  | `[{"root": ".", "argv": ["composer", "install"], "declared_in": ".devcontainer/devcontainer.json:10"}]` | `{"tools": [{"name": "symfony-cli", "at": ".devcontainer/devcontainer.json:4"}, {"name": "php 8.4", "at": ".devcontainer/devcontainer.json:6"}], "env": [{"name": "APP_ENV", "at": "public/index.php:8"}, {"name": "APP_SECRET", "at": "config/packages/framework.yaml:3"}, {"name": "DATABASE_URL", "at": "config/packages/doctrine.yaml:3"}, {"name": "DEFAULT_URI", "at": "config/packages/routing.yaml:5"}]}` | The dev container names no port: 8000 is the default the README gives for the same tool. | not measured |  |  |  |  | 8000 | README.md:54 | web |  |
| starts | symfony/symfony-demo | Blog |  | . | symfony, serve | project | dichiarato | README.md:51 | symfony serve | Starts the Symfony CLI's local server, the first way of the README. |  |  | `[{"root": ".", "argv": ["composer", "install"], "declared_in": "README.md:38"}]` | `{"tools": [{"name": "symfony-cli", "at": "README.md:47"}], "env": [{"name": "APP_ENV", "at": "public/index.php:8"}, {"name": "APP_SECRET", "at": "config/packages/framework.yaml:3"}, {"name": "DATABASE_URL", "at": "config/packages/doctrine.yaml:3"}, {"name": "DEFAULT_URI", "at": "config/packages/routing.yaml:5"}]}` |  | not measured | yes |  |  |  | 8000 | README.md:54 | web |  |
| starts | symfony/symfony-demo | Blog |  | . | php, -S, localhost:8000, -t, public/ | project | dichiarato | README.md:63 | php -S localhost:8000 -t public/ | Starts PHP's built-in web server on the public folder, the README's way without the Symfony CLI. |  |  | `[{"root": ".", "argv": ["composer", "install"], "declared_in": "README.md:38"}]` | `{"tools": [{"name": "php >=8.4", "at": "composer.json:9"}], "env": [{"name": "APP_ENV", "at": "public/index.php:8"}, {"name": "APP_SECRET", "at": "config/packages/framework.yaml:3"}, {"name": "DATABASE_URL", "at": "config/packages/doctrine.yaml:3"}, {"name": "DEFAULT_URI", "at": "config/packages/routing.yaml:5"}]}` |  | not measured | yes | public/index.php:7 |  |  | 8000 | README.md:63 | web |  |
| starts | symfony/symfony-demo | Backend |  | . | symfony, server:start | project | dichiarato | .devcontainer/devcontainer.json:13 | symfony server:start | The same start serves the backend, under /{_locale}/admin/post/, behind the sign-in. |  |  | `[{"root": ".", "argv": ["composer", "install"], "declared_in": ".devcontainer/devcontainer.json:10"}]` | `{"tools": [{"name": "symfony-cli", "at": ".devcontainer/devcontainer.json:4"}, {"name": "php 8.4", "at": ".devcontainer/devcontainer.json:6"}], "env": [{"name": "APP_ENV", "at": "public/index.php:8"}, {"name": "APP_SECRET", "at": "config/packages/framework.yaml:3"}, {"name": "DATABASE_URL", "at": "config/packages/doctrine.yaml:3"}, {"name": "DEFAULT_URI", "at": "config/packages/routing.yaml:5"}]}` |  | not measured |  |  |  |  | 8000 | README.md:54 | web |  |
| starts | symfony/symfony-demo | Backend |  | . | symfony, serve | project | dichiarato | README.md:51 | symfony serve | The same start serves the backend, under /{_locale}/admin/post/, behind the sign-in. |  |  | `[{"root": ".", "argv": ["composer", "install"], "declared_in": "README.md:38"}]` | `{"tools": [{"name": "symfony-cli", "at": "README.md:47"}], "env": [{"name": "APP_ENV", "at": "public/index.php:8"}, {"name": "APP_SECRET", "at": "config/packages/framework.yaml:3"}, {"name": "DATABASE_URL", "at": "config/packages/doctrine.yaml:3"}, {"name": "DEFAULT_URI", "at": "config/packages/routing.yaml:5"}]}` |  | not measured | yes |  |  |  | 8000 | README.md:54 | web |  |
| starts | symfony/symfony-demo | Backend |  | . | php, -S, localhost:8000, -t, public/ | project | dichiarato | README.md:63 | php -S localhost:8000 -t public/ | The same start serves the backend, under /{_locale}/admin/post/, behind the sign-in. |  |  | `[{"root": ".", "argv": ["composer", "install"], "declared_in": "README.md:38"}]` | `{"tools": [{"name": "php >=8.4", "at": "composer.json:9"}], "env": [{"name": "APP_ENV", "at": "public/index.php:8"}, {"name": "APP_SECRET", "at": "config/packages/framework.yaml:3"}, {"name": "DATABASE_URL", "at": "config/packages/doctrine.yaml:3"}, {"name": "DEFAULT_URI", "at": "config/packages/routing.yaml:5"}]}` |  | not measured | yes | public/index.php:7 |  |  | 8000 | README.md:63 | web |  |
| starts | symfony/symfony-demo | Backend |  | . | symfony, server:start, -d, --no-tls | ci | dichiarato | .github/workflows/end_to_end_tests.yaml:132 | symfony server:start -d --no-tls | The same start serves the backend, under /{_locale}/admin/post/, behind the sign-in. |  |  | `[{"root": ".", "argv": ["git", "clone", "https://github.com/symfony/demo.git", "${{ github.job }}"], "declared_in": ".github/workflows/end_to_end_tests.yaml:124"}, {"root": ".", "argv": ["composer", "install"], "declared_in": ".github/workflows/end_to_end_tests.yaml:126"}, {"root": ".", "argv": ["php", "bin/console", "about"], "declared_in": ".github/workflows/end_to_end_tests.yaml:131"}]` | `{"tools": [{"name": "php 8.4 with pdo_sqlite, intl and the other extensions listed", "at": ".github/workflows/end_to_end_tests.yaml:118"}, {"name": "symfony-cli", "at": ".github/workflows/end_to_end_tests.yaml:120"}], "env": [{"name": "APP_ENV", "at": "public/index.php:8"}, {"name": "APP_SECRET", "at": "config/packages/framework.yaml:3"}, {"name": "DATABASE_URL", "at": "config/packages/doctrine.yaml:3"}, {"name": "DEFAULT_URI", "at": "config/packages/routing.yaml:5"}]}` | The workflow itself never opens the backend. | not measured |  |  |  | .github/workflows/end_to_end_tests.yaml:41, .github/workflows/end_to_end_tests.yaml:88 | 8000 | .github/workflows/end_to_end_tests.yaml:133 | web |  |
| starts |  |  |  | . | symfony, server:start | project | dichiarato | .devcontainer/devcontainer.json:13 | symfony server:start | Starts the whole system: one Symfony application over a database file, with no other part to start. |  |  | `[{"root": ".", "argv": ["composer", "install"], "declared_in": ".devcontainer/devcontainer.json:10"}]` | `{"tools": [{"name": "symfony-cli", "at": ".devcontainer/devcontainer.json:4"}, {"name": "php 8.4", "at": ".devcontainer/devcontainer.json:6"}]}` | The same command as the start of the module. The dev container starts it on attach together with the Sass watcher of line 14. | not measured |  |  | yes |  | 8000 | README.md:54 |  |  |
| builds | symfony/symfony-demo |  | composer.json | . | sass:build | project | dichiarato | composer.json:104 | "sass:build": "symfony-cmd" | Compiles assets/styles/app.scss to CSS after an install or an update. |  |  |  |  | A symfony-cmd: Symfony Flex runs it as a command of bin/console. | not measured |  |  |  |  |  |  |  |  |
| builds | symfony/symfony-demo |  |  | . | symfony, console, sass:build, -w | project | dichiarato | .devcontainer/devcontainer.json:14 | "sass:build", "-w" | Compiles the Sass again at every change, when a person attaches to the dev container. |  |  | `[{"root": ".", "argv": ["composer", "install"], "declared_in": ".devcontainer/devcontainer.json:10"}]` | `{"tools": [{"name": "symfony-cli", "at": ".devcontainer/devcontainer.json:4"}]}` | A watcher: it does not end by itself. | not measured |  |  |  |  |  |  |  |  |
| prepares | symfony/symfony-demo |  |  | . | composer, install, --ansi, --no-interaction, --no-progress | ci | dichiarato | .github/workflows/tests.yaml:47 | composer install --ansi --no-interaction --no-progress | Installs the PHP packages of the lock file and, through the post-install hook, runs the auto-scripts. |  |  |  | `{"tools": [{"name": "php 8.4 or 8.5", "at": ".github/workflows/tests.yaml:40"}, {"name": "composer v2", "at": ".github/workflows/tests.yaml:41"}], "files": [{"name": "composer.lock", "at": "composer.lock"}]}` |  | not measured |  |  |  | .github/workflows/lint.yaml:52, .github/workflows/lint.yaml:97 |  |  |  |  |
| prepares | symfony/symfony-demo |  |  | . | composer, install | ci | dichiarato | .github/workflows/end_to_end_tests.yaml:126 | composer install | Installs the dependencies of a fresh clone of the repository. |  |  | `[{"root": ".", "argv": ["git", "clone", "https://github.com/symfony/demo.git", "${{ github.job }}"], "declared_in": ".github/workflows/end_to_end_tests.yaml:124"}]` | `{"tools": [{"name": "php 8.4", "at": ".github/workflows/end_to_end_tests.yaml:119"}], "files": [{"name": "composer.lock", "at": "composer.lock"}]}` | It runs in the folder of the clone, which is the project's root. | not measured |  |  |  |  |  |  |  |  |
| prepares | symfony/symfony-demo |  |  | . | composer, install | project | dichiarato | .devcontainer/devcontainer.json:10 | "composer", "install" | Installs the dependencies when the content of the dev container is updated. |  |  |  | `{"tools": [{"name": "php 8.4", "at": ".devcontainer/devcontainer.json:6"}], "files": [{"name": "composer.lock", "at": "composer.lock"}]}` |  | not measured |  |  |  | README.md:38 |  |  |  |  |
| prepares | symfony/symfony-demo |  | composer.json | . | @auto-scripts | project | dichiarato | composer.json:107 | @auto-scripts | The call of the auto-scripts, which Composer makes after an install (post-install-cmd) and an update (post-update-cmd). |  |  |  |  |  | not measured |  |  |  | composer.json:110 |  |  |  |  |
| prepares | symfony/symfony-demo |  | composer.json | . | -r, @rename('.env.local.demo', '.env.local'); | project | dichiarato | composer.json:100 | @rename('.env.local.demo', '.env.local') | Renames .env.local.demo to .env.local, so that the local environment has its secret. |  |  |  | `{"files": [{"name": ".env.local.demo", "at": ".env.local.demo"}]}` | A php-script: Symfony Flex runs these words with the PHP interpreter. It moves a tracked file: after it the checkout shows .env.local.demo as deleted. | not measured |  |  |  |  |  |  |  |  |
| prepares | symfony/symfony-demo |  | composer.json | . | cache:clear | project | dichiarato | composer.json:101 | "cache:clear": "symfony-cmd" | Clears and warms up the Symfony cache of the environment. |  |  |  |  | A symfony-cmd: Symfony Flex runs it as a command of bin/console. | not measured |  |  |  |  |  |  |  |  |
| prepares | symfony/symfony-demo |  | composer.json | . | assets:install, %PUBLIC_DIR% | project | dichiarato | composer.json:102 | assets:install %PUBLIC_DIR% | Puts the public files of the bundles in the public folder. |  |  |  |  | A symfony-cmd: Symfony Flex runs it as a command of bin/console and replaces %PUBLIC_DIR%. | not measured |  |  |  |  |  |  |  |  |
| prepares | symfony/symfony-demo |  | composer.json | . | importmap:install | project | dichiarato | composer.json:103 | "importmap:install": "symfony-cmd" | Downloads into assets/vendor the JavaScript and CSS packages the import map lists by version. |  |  |  | `{"files": [{"name": "importmap.php", "at": "importmap.php:14"}]}` | A symfony-cmd: Symfony Flex runs it as a command of bin/console. | not measured |  |  |  |  |  |  |  |  |
| prepares | symfony/symfony-demo |  |  | . | php, bin/console, doctrine:fixtures:load | project | dichiarato | templates/security/login.html.twig:95 | php bin/console doctrine:fixtures:load | Empties the database and loads the sample data: three users (jane_admin, tom_admin, john_user), nine tags and the sample posts with their comments. |  |  | `[{"root": ".", "argv": ["composer", "install"], "declared_in": "README.md:38"}]` | `{"files": [{"name": "vendor/autoload_runtime.php", "at": "bin/console:11"}], "env": [{"name": "APP_ENV", "at": "config/bundles.php:12"}, {"name": "DATABASE_URL", "at": "config/packages/doctrine.yaml:3"}]}` | Only the help text of the login page writes the command. It exists only in dev and test (config/bundles.php:12), it asks before it empties the database, and it writes random texts: the posts differ at every load. | not measured | yes | src/DataFixtures/AppFixtures.php:35 |  |  |  |  |  | yes |
| prepares | symfony/symfony-demo |  |  | . | php, bin/console, app:add-user | project | dichiarato | src/Command/AddUserCommand.php:37 | php bin/console app:add-user | Creates a user, or an administrator with --admin, asking for what is not given as an argument. |  |  | `[{"root": ".", "argv": ["composer", "install"], "declared_in": "README.md:38"}]` | `{"files": [{"name": "vendor/autoload_runtime.php", "at": "bin/console:11"}], "env": [{"name": "APP_ENV", "at": "bin/console:18"}, {"name": "DATABASE_URL", "at": "config/packages/doctrine.yaml:3"}]}` |  | not measured | yes | src/Command/AddUserCommand.php:52 |  | templates/security/login.html.twig:101 |  |  |  | yes |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | note | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| APP_ENV | The Symfony environment: dev, prod or test. | no | symfony/symfony-demo | tests, starts, builds, prepares | public/index.php:8 | no |  | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "script", "at": "phpunit.dist.xml:16", "how": "literal"}]` | Also read at bin/console:18 and tests/object-manager.php:19. Without it the Symfony Runtime, vendor code, has its own default. |  |
| APP_DEBUG | Whether the kernel runs in debug mode. | no | symfony/symfony-demo | tests, starts, prepares | public/index.php:8 | no |  |  | Also read at bin/console:18 and tests/bootstrap.php:20. No file of the project sets it: Symfony's Dotenv and Runtime, vendor code, derive it from APP_ENV. |  |
| APP_SECRET | The secret of the kernel, which also signs the remember-me cookie (config/packages/security.yaml:46). | yes | symfony/symfony-demo | tests, starts, prepares | config/packages/framework.yaml:3 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "env file", "at": ".env.local.demo", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}]` |  |  |
| APP_SHARE_DIR | The folder for the data the servers of one application share. | no | symfony/symfony-demo | starts | src/Kernel.php:19 | no |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` | Read by the framework: read_in is the line of the project that binds it (the kernel trait). |  |
| DATABASE_URL | The address of the database. | no | symfony/symfony-demo | tests, starts, prepares | config/packages/doctrine.yaml:3 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}]` | Not a secret by default here: composer.json:12, src/EventSubscriber/CheckRequirementsSubscriber.php:25 and src/Controller/Admin/BlogController.php:172 state the application uses an SQLite database file by default. With a client-server database it would hold a password. |  |
| MAILER_DSN | The address of the transport of the outgoing e-mail. | yes | symfony/symfony-demo | starts | config/packages/mailer.yaml:3 | no |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` | Dev and test override it with a literal that disables delivery (config/packages/mailer.yaml:9 and :15); only prod reads MAILER_DSN, where a real mail transport DSN carries credentials (.env was not opened). | outgoing e-mail |
| DEFAULT_URI | The address the router builds absolute links from outside of a request. | no | symfony/symfony-demo | tests, starts, prepares | config/packages/routing.yaml:5 | yes |  | `[{"where": "env file", "at": ".env", "how": "literal"}]` |  |  |
| KERNEL_CLASS | The kernel class the functional tests boot. | no | symfony/symfony-demo | tests | tests/Command/AbstractCommandTestCase.php:18 | yes |  | `[{"where": "env file", "at": ".env.test", "how": "literal"}]` | Read by the framework's KernelTestCase: read_in is a line of the project that extends it. |  |
| TEST_TOKEN | The suffix of the test database of one parallel process, typically set by ParaTest. | no | symfony/symfony-demo | tests | config/packages/doctrine.yaml:30 | no | config/packages/doctrine.yaml:30 |  |  |  |
| VAR_DUMPER_SERVER | The address of the dump server in dev. | no | symfony/symfony-demo | starts, prepares | config/packages/debug.yaml:5 | no |  |  | No file of the project sets it; the default is the debug bundle's, vendor code. | dumps sent to a central server |
| FRANKENPHP_HOT_RELOAD | The address of the hot-reload stream, which FrankenPHP sets when it serves the application with that feature. | no | symfony/symfony-demo | starts | templates/base.html.twig:27 | no |  |  |  | hot reload of the pages in the browser |
| SHELL_VERBOSITY | The verbosity of the kernel and of the console, lowered in the tests. | no | symfony/symfony-demo | tests | src/Kernel.php:17 | no |  | `[{"where": "script", "at": "phpunit.dist.xml:17", "how": "literal"}]` | Read by the framework: read_in is the line of the project that binds it (the base kernel). |  |
| SYMFONY_TRUSTED_PROXIES | The proxies whose forwarded headers the application trusts. | no | symfony/symfony-demo | starts | config/bundles.php:4 | no |  | `[{"where": "script", "at": ".devcontainer/devcontainer.json:17", "how": "literal"}]` | Read by the framework: read_in is the line of the project that registers it. | requests forwarded by a proxy |
| SYMFONY_TRUSTED_HEADERS | The forwarded headers the application trusts. | no | symfony/symfony-demo | starts | config/bundles.php:4 | no |  | `[{"where": "script", "at": ".devcontainer/devcontainer.json:18", "how": "literal"}]` | Read by the framework: read_in is the line of the project that registers it. | requests forwarded by a proxy |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| symfony/symfony-demo | Secure Sign in | form | path('security_login') | The sample administrator of the fixtures, author of the first post, signs in with the form. | templates/security/login.html.twig:20 | config/packages/security.yaml:30 | `{"from": "seed", "env": [], "at": "src/DataFixtures/AppFixtures.php:107", "user": "jane_admin", "documented_in": "templates/security/login.html.twig:78"}` | tests of symfony/symfony-demo, Publication of a comment, Sign-in with username and password, Sign-out, Change of the password, Editing of the user profile, Listing of the administrator's posts, Creation of a post, Display of a post in the backend, Editing of a post, Deletion of a post | The password is written in the fixtures and shown on the login page: see the gaps secret_in_source. The functional tests sign in as this user through the test client (loginUser), without the form, and need it in the test database. Whether the tracked database files already hold it was not established. |
| symfony/symfony-demo | Secure Sign in | form | path('security_login') | The sample user without the administrator's role signs in with the form. | templates/security/login.html.twig:20 | config/packages/security.yaml:30 | `{"from": "seed", "env": [], "at": "src/DataFixtures/AppFixtures.php:109", "user": "john_user", "documented_in": "templates/security/login.html.twig:68"}` | tests of symfony/symfony-demo | It comments and edits its profile, and gets the 403 page from the backend; the test of the denied access signs in as this user through the test client. Without redirect_to a sign-in sends it to the backend, hence to that page. |
| symfony/symfony-demo | Secure Sign in | form | path('security_login') | The second sample administrator signs in with the form; it shows that an administrator cannot open the posts of another. | templates/security/login.html.twig:20 | config/packages/security.yaml:30 | `{"from": "seed", "env": [], "at": "src/DataFixtures/AppFixtures.php:108", "user": "tom_admin"}` |  |  |
| symfony/symfony-demo | Secure Sign in | form | path('security_login') | An account created on demand with app:add-user, with the name and the password its arguments give, signs in with the form. | templates/security/login.html.twig:20 | config/packages/security.yaml:30 | `{"from": "seed", "env": [], "at": "src/Command/AddUserCommand.php:181", "documented_in": "templates/security/login.html.twig:101"}` |  | There is no registration page. |
| symfony/symfony-demo |  | basic | http_basic | HTTP Basic with the users of the database, in the test environment only. | config/packages/security.yaml:83 | config/packages/security.yaml:83 | `{"from": "seed", "env": [], "at": "src/DataFixtures/AppFixtures.php:107", "user": "jane_admin"}` |  | No test of the project uses it: they sign in through loginUser. |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| The transport of the outgoing e-mail (the comment notification and the report of app:list-users) is not a node. | config/packages/mailer.yaml:3 takes it from MAILER_DSN, whose value lives in the tracked .env, a file of values that is not opened; lines 9 and 15 of the same file disable delivery in dev and test, and no SMTP server or mail provider is named anywhere in the checkout. The flows end at the node that hands the message to Symfony Mailer. |
| The file the SQLite database lives in is not proved from a line. | The path is the value of DATABASE_URL in .env and .env.test, which are not opened. The node rests on config/packages/doctrine.yaml:3, on ext-pdo_sqlite in composer.json:12, on src/EventSubscriber/CheckRequirementsSubscriber.php:25 and src/Controller/Admin/BlogController.php:172, and on the two tracked files data/database.sqlite and data/database_test.sqlite; whether the tracked files already hold the sample data was not established (they are binary and were not opened). |
| Google Fonts is not a node, though a style sheet of the project names fonts.googleapis.com. | assets/styles/bootswatch/_bootswatch.scss:7 writes that address with !default, and assets/styles/_variables.scss:4, imported first (assets/styles/app.scss:2), sets the same variable to an empty data URL on purpose: the compiled style sheet asks Google for nothing. The Lato font comes from the import map. |
| Iconify, from which Symfony UX Icons can fetch icons on demand, is not a node. | Every icon the templates name is a tracked file of assets/icons/tabler, with one alias in config/packages/ux_icons.yaml:17; no line of the project names the service. |
| The container images and features of the tooling are not nodes: PHP-CS-Fixer from ghcr.io, the Ubuntu base image from mcr.microsoft.com and two dev container features from ghcr.io. | .github/workflows/lint.yaml:24 and .devcontainer/devcontainer.json:2-5 only name them for the CI runner and for the dev container tool: the program exchanges nothing with those registries. |
| That the comments of a deleted post are removed rests on Doctrine, not on a call of the project. | src/Entity/Post.php:69 declares orphanRemoval, which Doctrine ORM treats as a removal in cascade; the vendor code is not tracked. The deletion of a user (src/Command/DeleteUserCommand.php:117) has no such cascade: what happens to the user's posts and comments was not established. |
| The SQLite database has no `on`. | SQLite is an embedded engine: no server or cloud service hosts it, and the file is in the project's own data folder. |
| The paths of the logout route, of the live component's endpoint, of the ESI fragment of the sidebar and of the development routes (_wdt, _profiler, _error) are not written in the project. | They come from the bundles: config/routes/security.yaml:2 loads the logout route from a service, config/routes/ux_live_component.yaml:2 and config/routes/web_profiler.yaml import the bundles' route files, templates/base.html.twig:110 calls render_esi on a framework controller. Only Symfony's own router (debug:router) lists them, in the container. |
| Where importmap:install and sass:build download from is not in the checkout. | importmap.php gives only package names and versions (lines 29-91); the registry they are fetched from and the Sass binary are choices of the AssetMapper and of the Sass bundle, in vendor code that is not tracked. |
| No HTTP cache or reverse proxy is a node, though the blog index is cacheable for ten seconds and the About box of the sidebar is rendered through ESI with a shared age of 600 seconds. | src/Controller/BlogController.php:51 and templates/base.html.twig:110-112 only declare the cache headers and the ESI tag; config/packages/framework.yaml:15-16 enables ESI and fragments, and no file configures a gateway cache or names one. |
| The session store and the application cache are not nodes. | config/packages/framework.yaml:10 turns the session on and config/packages/cache.yaml leaves the filesystem default: the folders (under var/, ignored by git) are named by no line of the project. |
| The web server in front of public/index.php is not a node. | The README offers the Symfony CLI, PHP's built-in server or Nginx and Apache (README.md:47-64) and public/.htaccess serves Apache; no deployment file chooses one. |
| The links to twitter.com/symfony, symfony.com/blog and the Symfony and Twig documentation are not external nodes. | They are plain links the visitor follows (templates/base.html.twig:131-134, assets/js/doclinks.js:30-51): the program exchanges nothing with those sites. |
| The packages the End to End Tests workflow installs with `symfony new --demo` and `composer create-project` are not this checkout. | .github/workflows/end_to_end_tests.yaml:35 and :82 download the published demo from outside the repository (the Symfony CLI's source and the Composer registry are named by no line), so the workflow has no arrow to the nodes of the application. |
| tests is owned by the node Test suite and .devcontainer, .github, the linters' configurations and the lock files by Development tooling; translations (58 XLIFF files) is data owned by Blog; data holds the two SQLite files of the node SQLite database; var holds only the tracked placeholder of the log folder. | Tooling and data: none of them is a part a person opens. |
| The README asks for PHP 8.2.0 or higher while composer.json asks for 8.4 or higher. | README.md:12 against composer.json:9: the manifest is what Composer enforces, so the map and the commands follow it. |

### Of the graph

| what | class |
| --- | --- |
| the path of an attribute route is never written whole: /{_locale} comes from config/routes.yaml:23, the middle part from the attribute of the class and only the tail from the attribute of the method; only the route homepage is whole on one line | composed_path |
| every caller in a template, a controller or a configuration names the route (path, url, redirectToRoute, generateUrl), not its method and path: the join is by name, the method is the one of the element that uses the name (a link or a redirect is a GET, a form is the method of the form) | join_by_route_name |
| a form rendered with form_start(form) and no action posts to the address of the page that shows it: no line writes the path (templates/user/edit.html.twig:8, templates/user/change_password.html.twig:10, templates/admin/blog/new.html.twig:8, templates/admin/blog/_form.html.twig:14) | implicit_form_action |
| the language selector links to the current route, whichever it is, with another _locale (templates/default/_language_selector.html.twig:24): its targets are known only when a page is rendered | dynamic_route |
| the template of the list of posts is chosen at run time from the format ('blog/index.'.$_format.'.twig', src/Controller/BlogController.php:65): html and xml are the two the routes allow | dynamic_template |
| the paths of the routes the bundles add (logout, live component, fragments, error previews, toolbar, profiler) are in vendor code that is not tracked; their imports are in imported_routes, and their callers (logout_path() at templates/base.html.twig:81, the live component at templates/blog/search.html.twig:10, render_esi at templates/base.html.twig:110) are not joined | vendor_route |
| routes homepage and security_login declare no method: ANY is how Symfony's router lists them; the POST of the login route is intercepted by the firewall, whose configuration is cited as the handler | method_not_declared |
| admin_index and admin_post_index have the same path and method: a request matches the first, the name is told apart only when a URL is generated | duplicate_route |
| the entity arguments of the controllers (Post $post) are loaded by Doctrine's value resolver from the route parameter, with no query in the project; the user is loaded by the security provider | implicit_read |
| findOneByUsername, findOneByEmail and findOneByTitle are magic methods of Doctrine's repositories, named only in docblocks (src/Repository/UserRepository.php:28, src/Repository/PostRepository.php:33) | magic_method |
| lazy loading: comments, authors and tags are read by the templates through the entities' collections, without a call that names a query | lazy_loading |
| subscribers, voters, commands, Twig functions and live components are registered by autoconfiguration (config/services.yaml:17): no line of the project lists them | autoconfiguration |
| the Stimulus controllers are found by the file name in assets/controllers (login-controller.js is login, csrf_protection_controller.js is csrf-protection) by the stimulus-bundle | convention_over_code |
| the values of .env, .env.local.demo and .env.test were not read: only the names of their variables; .env.dev declares none. That SQLite is the default database rests on composer.json:12, src/EventSubscriber/CheckRequirementsSubscriber.php:25, src/Controller/Admin/BlogController.php:172 and the tracked data/*.sqlite files; dev and test disable mail delivery in config/packages/mailer.yaml:9 and :15, while MAILER_DSN's value in .env was not read | environment_file |
| the two tracked SQLite files in data are binary and were not opened: their tables and rows are not established | binary_file |
| APP_SHARE_DIR, KERNEL_CLASS, SHELL_VERBOSITY, SYMFONY_TRUSTED_PROXIES and SYMFONY_TRUSTED_HEADERS are read by vendor code only | vendor_read |
| where Composer, importmap:install and sass:build download from is named by no line of the project | unnamed_external |
| e-mail leaves through the transport MAILER_DSN names: it is an external call whose other end no file of the project names, so it is not in externals | address_from_environment |
| the script of the e2e workflow reaches GitHub through actions/github-script: the client and the token are given by the action | ci_action |
| the tests that submit a form name the label of its button, not the route; the route is the action of the form in the rendered page | indirect_call |
| the links of doclinks.js to the Symfony and Twig documentation and the two links of the footer are followed by the visitor: they are not external calls | plain_link |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| symfony/symfony-demo | The Blog has no test driven by a browser. | The functional tests use the in-process client of WebTestCase, which opens no browser; the Panther extension is commented out in phpunit.dist.xml:48. | no_ui_tests |
| symfony/symfony-demo | The Backend has no test driven by a browser. | As for the Blog: tests/Controller/Admin/BlogControllerTest.php uses the in-process client, so the confirmation dialog and the tags field of assets/admin.js are never exercised. | no_ui_tests |
| symfony/symfony-demo | No debug command or debug configuration. | No launch configuration, no Xdebug setting and no such script in the checkout; the profiler, the toolbar and the dump server of the dev environment (config/packages/debug.yaml:4) observe the application and attach no debugger, and the commands brief gives no attach convention for PHP. | no_debug |
| symfony/symfony-demo | Linters, audits and operations: PHP-CS-Fixer (check --diff --using-cache=no), composer validate, lint:yaml, lint:twig, lint:xliff, lint:translations, lint:container, doctrine:schema:validate, composer audit and phpstan analyze; php bin/console about and symfony server:stop; app:list-users and app:delete-user. | .github/workflows/lint.yaml:26, :48, :56, :60, :64, :68, :72, :76, :80 and :100; .github/workflows/end_to_end_tests.yaml:131 and :134; src/Command/ListUsersCommand.php:33 and src/Command/DeleteUserCommand.php:33. None of them tests, starts, builds, prepares or debugs. | other_kind |
| symfony/symfony-demo | .env is a tracked file of values: APP_ENV, APP_SECRET, APP_SHARE_DIR, DATABASE_URL, MAILER_DSN, DEFAULT_URI. | Its names were read, its values were not: what is empty there and what is not was not established. | environment_file |
| symfony/symfony-demo | .env.dev is a tracked file with no variable. | The listing of its names is empty; the file was not opened. | environment_file |
| symfony/symfony-demo | .env.local.demo is a tracked file of values: APP_SECRET. | Its names were read, its values were not. Composer renames it to .env.local at installation (composer.json:100). | environment_file |
| symfony/symfony-demo | .env.test is a tracked file of values: KERNEL_CLASS, APP_SECRET, DATABASE_URL. | Its names were read, its values were not. | environment_file |
| symfony/symfony-demo | The password of the three sample users is written in the fixtures. | src/DataFixtures/AppFixtures.php:107, :108 and :109: sample credentials of a demo, by design. | secret_in_source |
| symfony/symfony-demo | The password of two sample users is written in the login page. | templates/security/login.html.twig:69 and :79: the help table shows it to whoever opens the page. | secret_in_source |
| symfony/symfony-demo | The password of two sample users is written in the Stimulus controller that prefills the login form. | assets/controllers/login-controller.js:21 and :26. | secret_in_source |
| symfony/symfony-demo | Passwords of test users are written in the tests. | tests/Controller/UserControllerTest.php:93 and :98, tests/Command/AddUserCommandTest.php:25. | secret_in_source |
| symfony/symfony-demo | What symfony new --demo and composer create-project install is not this checkout. | .github/workflows/end_to_end_tests.yaml:35 and :82 (README.md:25 and :33) download the published demo into a new folder, so they are not preparations of this one. | outside_repository |
| symfony/symfony-demo | That the starts use the tracked data/database.sqlite and the tests data/database_test.sqlite, and whether the two files hold the schema, the sample users and the sample posts. | The addresses are in .env and .env.test, which were not opened: the link is inferred from the files' names. The files are binary and were not opened either. The README says that nothing has to be configured before a start (README.md:44) and no CI step creates or fills a database, so the tests and the starts must find it ready. | not_established |
| symfony/symfony-demo | How the schema is created from nothing. | There are no migrations and no file declares the commands; src/EventSubscriber/CheckRequirementsSubscriber.php:61 only names doctrine:database:create, doctrine:schema:create and doctrine:database:drop to give a better error. | not_established |
| symfony/symfony-demo | A build for production. | No file declares one (asset-map:compile and dotenv dump are written nowhere); config/preload.php:3 and the when@prod blocks of config/packages only configure the environment. | not_established |
| symfony/symfony-demo | How APP_SHARE_DIR, KERNEL_CLASS, SHELL_VERBOSITY, SYMFONY_TRUSTED_PROXIES and SYMFONY_TRUSTED_HEADERS are read, and the defaults of APP_ENV, APP_DEBUG and VAR_DUMPER_SERVER. | Only vendor code, which is not tracked, reads or defaults them: read_in is the line of the project that binds the reader, and what each is for is Symfony's documented meaning. | not_established |
| symfony/symfony-demo | The variables only the workflow steps read are not in environment: NEEDS_CONTEXT, GITHUB_SERVER_URL, GITHUB_REPOSITORY and GITHUB_RUN_ID in the issue script, HOME, XDG_DATA_HOME and XDG_CONFIG_HOME in the diagnostics. | .github/workflows/end_to_end_tests.yaml:166-169, :182 and :57-58: the runner gives them and no test, start, build, preparation or release of the project needs them; so for the workflow variable fail-fast (tests.yaml:10, lint.yaml:10), which nothing reads. | not_established |
| symfony/symfony-demo | How Apache or Nginx serve the application. | README.md:56 names them and public/.htaccess configures Apache's rewriting, but no file gives a start command or a port. | not_established |
| symfony/symfony-demo | The PHP version a person needs, by the documentation. | README.md:12 says 8.2.0 or higher and composer.json:9 requires 8.4 or higher: the commands follow the manifest. | not_established |
