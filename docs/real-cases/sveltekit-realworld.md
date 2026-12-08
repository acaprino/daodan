# Conduit (`sveltekit-realworld`)

Written by `python tests/references/case_pages.py` from the references in `examples/sveltekit-realworld/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/sveltejs/realworld |
| commit | df796708040f5200ec572b28ab7f88ecee5794dd |
| licence | MIT |
| why | one SvelteKit app whose pages, form actions and server routes all go to one external REST API; the framework's own tool lists the routes |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 20 |
| flows | 22 |
| flow steps | 79 |
| modules | 1 |
| entry points | 88 |
| routes joined to callers | 57 |
| external calls | 24 |
| stores | 3 |
| declared commands | 4 |
| proposed commands | 1 |
| environment variables | 0 |
| of which secret | 0 |
| logins | 1 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Conduit | altro |  |  |  | Full-stack RealWorld blogging web application built with SvelteKit on top of the external RealWorld REST API. | . | `[{"at": "package.json:2", "has": "\"name\": \"realworld.svelte.dev\""}, {"at": "src/routes/+page.svelte:16", "has": "<title>Conduit</title>"}]` |  |  |  |  |  |  |
| Web app | applicazione |  | Conduit | Browser, Vercel | SvelteKit application serving server-rendered pages, form actions, session cookie middleware and the RealWorld API HTTP client. | src, static, svelte.config.js, vite.config.js, jsconfig.json | `[{"at": "svelte.config.js:9", "has": "adapter: adapter()"}, {"at": "vite.config.js:5", "has": "plugins: [sveltekit()]"}]` |  |  |  |  |  |  |
| App shell | schermata |  | Web app | Browser | Shared HTML document shell, top navigation bar, client navigation progress bar, error boundary page, shared error list and static assets. | src/app.html, src/routes/+layout.svelte, src/routes/+layout.server.js, src/routes/Nav.svelte, src/routes/PreloadingIndicator.svelte, src/routes/+error.svelte, src/lib/ListErrors.svelte, src/lib/constants.js, src/lib/assets, static | `[{"at": "src/routes/+layout.svelte:18", "has": "<Nav />"}, {"at": "src/routes/+error.svelte:10", "has": "page.status === 404"}]` |  |  |  |  |  |  |
| Home feed | schermata |  | Web app | Browser | Landing page displaying the Global Feed, authenticated Your Feed, tag-filtered articles, popular tags sidebar, pagination and article preview cards. | src/routes/+page.svelte, src/routes/+page.server.js, src/routes/Pagination.svelte, src/lib/ArticleList/index.svelte, src/lib/ArticleList/ArticlePreview.svelte | `[{"at": "src/routes/+page.server.js:5", "has": "export async function load({ locals, url })"}, {"at": "src/routes/+page.svelte:38", "has": "Global Feed"}]` | GET / |  |  |  |  |  |
| Article page | schermata |  | Web app | Browser | Article detail page rendering sanitized Markdown content, author edit/delete actions, comment creation/deletion and favorite toggling. | src/routes/article/[slug]/+page.svelte, src/routes/article/[slug]/+page.server.js, src/routes/article/[slug]/ArticleMeta.svelte, src/routes/article/[slug]/CommentContainer.svelte, src/routes/article/[slug]/CommentInput.svelte, src/routes/article/[slug]/Comment.svelte | `[{"at": "src/routes/article/[slug]/+page.server.js:7", "has": "export async function load({ locals, params })"}, {"at": "src/routes/article/[slug]/+page.server.js:20", "has": "export const actions = {"}]` | GET /article/[slug], POST /article/[slug]?/createComment, POST /article/[slug]?/deleteComment, POST /article/[slug]?/deleteArticle, POST /article/[slug]?/toggleFavorite |  |  |  |  |  |
| Article editor | schermata |  | Web app | Browser | Authenticated editor screen to compose and publish new articles or modify existing articles and their tags. | src/routes/editor/+page.svelte, src/routes/editor/+page.server.js, src/routes/editor/[slug]/+page.svelte, src/routes/editor/[slug]/+page.server.js, src/routes/editor/Editor.svelte | `[{"at": "src/routes/editor/+page.server.js:10", "has": "export const actions = {"}, {"at": "src/routes/editor/[slug]/+page.server.js:12", "has": "export const actions = {"}]` | GET /editor, POST /editor, GET /editor/[slug], POST /editor/[slug] |  |  |  |  |  |
| Sign in | schermata |  | Web app | Browser | Authentication page where a visitor submits email and password to sign in. | src/routes/login/+page.svelte, src/routes/login/+page.server.js | `[{"at": "src/routes/login/+page.svelte:16", "has": "<h1 class=\"text-xs-center\">Sign In</h1>"}, {"at": "src/routes/login/+page.server.js:14", "has": "api.post('users/login'"}]` | GET /login, POST /login |  |  |  |  |  |
| Sign up | schermata |  | Web app | Browser | Registration page where a visitor creates a new Conduit account with username, email and password. | src/routes/register/+page.svelte, src/routes/register/+page.server.js | `[{"at": "src/routes/register/+page.svelte:16", "has": "<h1 class=\"text-xs-center\">Sign up</h1>"}, {"at": "src/routes/register/+page.server.js:21", "has": "api.post('users', { user })"}]` | GET /register, POST /register |  |  |  |  |  |
| User profile | schermata |  | Web app | Browser | Profile screen displaying user bio, follow toggle and tabs for authored and favorited articles, plus the /profile redirect. | src/routes/profile/+page.js, src/routes/profile/+page.svelte, src/routes/profile/@[user]/+layout.svelte, src/routes/profile/@[user]/+layout.server.js, src/routes/profile/@[user]/+page.svelte, src/routes/profile/@[user]/+page.server.js, src/routes/profile/@[user]/favorites/+page.svelte, src/routes/profile/@[user]/favorites/+page.server.js, src/routes/profile/@[user]/get_articles.js, src/lib/ArticleList/index.svelte, src/lib/ArticleList/ArticlePreview.svelte | `[{"at": "src/routes/profile/@[user]/+layout.server.js:4", "has": "api.get(`profiles/${params.user}`"}, {"at": "src/routes/profile/@[user]/+page.server.js:13", "has": "toggleFollow: async"}]` | GET /profile, GET /profile/@[user], POST /profile/@[user]?/toggleFollow, GET /profile/@[user]/favorites |  |  |  |  |  |
| Settings | schermata |  | Web app | Browser | Authenticated account settings page to update profile details, email or password, and sign out. | src/routes/settings/+page.svelte, src/routes/settings/+page.server.js | `[{"at": "src/routes/settings/+page.svelte:16", "has": "<h1 class=\"text-xs-center\">Your Settings</h1>"}, {"at": "src/routes/settings/+page.server.js:28", "has": "api.put('user', { user }"}]` | GET /settings, POST /settings?/save, POST /settings?/logout |  |  |  |  |  |
| Session handling | autenticazione |  | Web app |  | SvelteKit server handle hook that reads and decodes the jwt cookie into event.locals.user on every request. | src/hooks.server.js | `[{"at": "src/hooks.server.js:2", "has": "export function handle({ event, resolve })"}, {"at": "src/hooks.server.js:4", "has": "event.locals.user = jwt ? JSON.parse(atob(jwt)) : null;"}]` |  |  |  |  |  |  |
| Session cookie | entità |  | Web app | Browser | Browser cookie named jwt storing the base64-encoded JSON user profile and API authentication token. | store:cookies/jwt | `[{"at": "src/hooks.server.js:3", "has": "const jwt = event.cookies.get('jwt');"}, {"at": "src/routes/login/+page.server.js:26", "has": "cookies.set('jwt', value, { path: '/' });"}]` |  |  |  |  |  |  |
| Visitor | attore | external |  |  | Unauthenticated person who browses public feeds, articles and profiles, and signs in or registers. |  | `[{"at": "src/routes/Nav.svelte:36", "has": "href=\"/login\""}, {"at": "src/routes/article/[slug]/CommentContainer.svelte:15", "has": "<a href=\"/login\">Sign in</a>"}]` |  | src/routes/+page.svelte:20, src/routes/Nav.svelte:34, src/routes/article/[slug]/CommentContainer.svelte:13 |  |  |  |  |
| Signed-in user | attore | external |  |  | Authenticated user who reads their personal feed, writes and edits articles, comments, favorites articles, follows authors and updates settings. |  | `[{"at": "src/routes/Nav.svelte:16", "has": "{#if page.data.user}"}, {"at": "src/routes/+page.svelte:44", "has": "Your Feed"}]` |  | src/routes/+page.svelte:42, src/routes/Nav.svelte:16, src/routes/settings/+page.svelte:16 |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser displaying the Conduit interface, sending requests and holding the jwt session cookie. |  | `[{"at": "src/app.html:1", "has": "<!doctype html>"}, {"at": "static/manifest.json:4", "has": "\"name\": \"Svelte RealWorld\""}]` |  | src/app.html:1, static/manifest.json:1 |  |  |  |  |
| RealWorld API | servizio o API | external |  |  | External RealWorld REST backend at https://api.realworld.show/api storing users, profiles, articles, comments, favorites, follows and tags. |  | `[{"at": "src/lib/api.js:3", "has": "const base = 'https://api.realworld.show/api';"}, {"at": "src/lib/api.js:17", "has": "const res = await fetch(`${base}/${path}`, opts);"}]` |  | src/lib/api.js:3, src/lib/api.js:17 | provider | application backend and data store | JSON REST API calls over HTTPS with token authentication |  |
| Vercel | servizio o API | external |  |  | Deployment platform targeted by @sveltejs/adapter-vercel during production builds. |  | `[{"at": "svelte.config.js:1", "has": "import adapter from '@sveltejs/adapter-vercel';"}, {"at": "svelte.config.js:9", "has": "adapter: adapter()"}]` |  | package.json:15, svelte.config.js:1, svelte.config.js:9 | provider | application hosting and deployment platform | SvelteKit deployment adapter | vercel |
| Ionicons | servizio o API | external |  |  | External CDN at code.ionicframework.com serving the Ionicons 2.0.1 CSS stylesheet. |  | `[{"at": "src/app.html:10", "has": "code.ionicframework.com/ionicons/2.0.1/css/ionicons.min.css"}]` |  | src/app.html:10 | provider | icon font stylesheet CDN | browser CSS stylesheet request |  |
| Google Fonts | servizio o API | external |  |  | External CDN at fonts.googleapis.com serving the Titillium Web, Source Serif Pro, Merriweather Sans and Source Sans Pro font families. |  | `[{"at": "src/app.html:15", "has": "fonts.googleapis.com/css?family=Titillium+Web"}]` |  | src/app.html:15 | provider | web font stylesheet CDN | browser CSS stylesheet request |  |
| ProductionReady static CDN | servizio o API | external |  |  | External static host at static.productionready.io serving the default avatar image when a user has no profile image. |  | `[{"at": "src/lib/constants.js:2", "has": "https://static.productionready.io/images/smiley-cyrus.jpg"}]` |  | src/lib/constants.js:2, src/routes/article/[slug]/CommentInput.svelte:15 | provider | fallback avatar image host | browser image request |  |

## 4. Flows

### User sign-up

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Sign up, RealWorld API, Session cookie, Home feed |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Visitor | submits the Sign up form on /register |

**Effects**

| node | what |
| --- | --- |
| Session cookie | stores the base64-encoded user profile and JWT token |
| Home feed | redirects the newly registered user to / |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Sign up | username, email and password | attiva | src/routes/register/+page.svelte:23 | <form use:enhance method="POST"> |
| 2 | Sign up | RealWorld API | POST /api/users registration payload | chiama | src/routes/register/+page.server.js:21 | api.post('users', { user }) |
| 3 | RealWorld API | Sign up | created user profile and JWT token | legge | src/routes/register/+page.server.js:21 | const body = await api.post('users' |
| 4 | Sign up | Session cookie | base64-encoded user and JWT token | scrive | src/routes/register/+page.server.js:28 | cookies.set('jwt', value, { path: '/' }); |
| 5 | Sign up | Home feed | 307 redirect to / | attiva | src/routes/register/+page.server.js:30 | redirect(307, '/'); |

### User sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Sign in, RealWorld API, Session cookie, Home feed |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Visitor | submits the Sign in form on /login |

**Effects**

| node | what |
| --- | --- |
| Session cookie | stores the base64-encoded user profile and JWT token |
| Home feed | redirects the authenticated user to / |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Sign in | email and password | attiva | src/routes/login/+page.svelte:23 | <form use:enhance method="POST"> |
| 2 | Sign in | RealWorld API | POST /api/users/login credentials | chiama | src/routes/login/+page.server.js:14 | api.post('users/login' |
| 3 | RealWorld API | Sign in | authenticated user profile and JWT token | legge | src/routes/login/+page.server.js:14 | const body = await api.post('users/login' |
| 4 | Sign in | Session cookie | base64-encoded user and JWT token | scrive | src/routes/login/+page.server.js:26 | cookies.set('jwt', value, { path: '/' }); |
| 5 | Sign in | Home feed | 307 redirect to / | attiva | src/routes/login/+page.server.js:28 | redirect(307, '/'); |

### User sign-out

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Signed-in user, Settings, Session cookie |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Signed-in user | clicks the logout button on /settings |

**Effects**

| node | what |
| --- | --- |
| Session cookie | deletes the jwt cookie |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Settings | logout form submission | attiva | src/routes/settings/+page.svelte:86 | action="?/logout" |
| 2 | Settings | Session cookie | deletion of jwt cookie | scrive | src/routes/settings/+page.server.js:11 | cookies.delete('jwt', { path: '/' }); |

### Request session resolution

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | Session cookie, Session handling, App shell |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Session cookie | incoming HTTP request carrying the jwt cookie |

**Effects**

| node | what |
| --- | --- |
| App shell | exposes username, email, image and bio to layout and pages |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Session cookie | Session handling | base64-encoded jwt cookie | legge | src/hooks.server.js:3 | const jwt = event.cookies.get('jwt'); |
| 2 | Session handling | App shell | decoded user object in event.locals.user | trasferisce | src/routes/+layout.server.js:4 | user: locals.user && { |

### Account settings update

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Signed-in user, Settings, RealWorld API, Session cookie |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Signed-in user | submits the Update Settings form on /settings |

**Effects**

| node | what |
| --- | --- |
| RealWorld API | persists updated user profile and credentials |
| Session cookie | overwrites the jwt cookie with the updated user payload |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Settings | image URL, username, bio, email and optional new password | attiva | src/routes/settings/+page.svelte:28 | action="?/save" |
| 2 | Settings | RealWorld API | PUT /api/user payload with auth token | chiama | src/routes/settings/+page.server.js:28 | api.put('user', { user }, locals.user.token) |
| 3 | RealWorld API | Settings | updated user profile and token | legge | src/routes/settings/+page.server.js:28 | const body = await api.put('user' |
| 4 | Settings | Session cookie | updated base64-encoded user session | scrive | src/routes/settings/+page.server.js:32 | cookies.set('jwt', value, { path: '/' }); |

### Global and tagged feed browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Home feed, RealWorld API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Visitor | opens / or chooses a tag or page number |

**Effects**

| node | what |
| --- | --- |
| Home feed | renders paginated articles and popular tags |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Home feed | GET / with optional tag and page query parameters | attiva | src/routes/+page.server.js:5 | export async function load({ locals, url }) |
| 2 | Home feed | RealWorld API | GET /api/articles with limit, offset and optional tag | chiama | src/routes/+page.server.js:19 | api.get(`${endpoint}?${q}`, locals.user?.token) |
| 3 | Home feed | RealWorld API | GET /api/tags request | chiama | src/routes/+page.server.js:20 | api.get('tags') |
| 4 | RealWorld API | Home feed | articles list, total count and popular tags | legge | src/routes/+page.server.js:18 | const [{ articles, articlesCount }, { tags }] |

### Personal feed browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, Home feed, RealWorld API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Signed-in user | clicks Your Feed on / |

**Effects**

| node | what |
| --- | --- |
| Home feed | renders paginated articles from followed authors and popular tags |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Home feed | GET /?tab=feed request | attiva | src/routes/+page.svelte:44 | href="/?tab=feed" |
| 2 | Home feed | RealWorld API | GET /api/articles/feed with limit, offset and auth token | chiama | src/routes/+page.server.js:10 | const endpoint = tab === 'feed' ? 'articles/feed' : 'articles'; |
| 3 | Home feed | RealWorld API | GET /api/tags request | chiama | src/routes/+page.server.js:20 | api.get('tags') |
| 4 | RealWorld API | Home feed | followed authors' articles, total count and tags | legge | src/routes/+page.server.js:19 | api.get(`${endpoint}?${q}`, locals.user?.token) |

### Article reading

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Article page, RealWorld API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Visitor | opens /article/[slug] |

**Effects**

| node | what |
| --- | --- |
| Article page | renders sanitized HTML article body, tags and comments |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Article page | article slug in GET /article/[slug] | attiva | src/routes/article/[slug]/+page.server.js:7 | export async function load({ locals, params }) |
| 2 | Article page | RealWorld API | GET /api/articles/{slug} | chiama | src/routes/article/[slug]/+page.server.js:9 | api.get(`articles/${params.slug}`, locals.user?.token) |
| 3 | Article page | RealWorld API | GET /api/articles/{slug}/comments | chiama | src/routes/article/[slug]/+page.server.js:10 | api.get(`articles/${params.slug}/comments`, locals.user?.token) |
| 4 | RealWorld API | Article page | article Markdown body, metadata and comment list | legge | src/routes/article/[slug]/+page.server.js:8 | const [{ article }, { comments }] |

### Article publication

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, Article editor, RealWorld API, Article page |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Signed-in user | submits the Publish Article form on /editor |

**Effects**

| node | what |
| --- | --- |
| RealWorld API | creates the new article |
| Article page | redirects the author to /article/{slug} |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Article editor | title, description, Markdown body and tags | attiva | src/routes/editor/Editor.svelte:18 | <form use:enhance method="POST"> |
| 2 | Article editor | RealWorld API | POST /api/articles payload with auth token | chiama | src/routes/editor/+page.server.js:16 | const result = await api.post( |
| 3 | RealWorld API | Article editor | created article slug | legge | src/routes/editor/+page.server.js:31 | result.article.slug |
| 4 | Article editor | Article page | 303 redirect to /article/{slug} | attiva | src/routes/editor/+page.server.js:31 | redirect(303, `/article/${result.article.slug}`); |

### Article editing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, Article editor, RealWorld API, Article page |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Signed-in user | opens /editor/[slug] and submits the updated article |

**Effects**

| node | what |
| --- | --- |
| RealWorld API | updates the existing article |
| Article page | redirects the author to /article/{slug} |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Article editor | article slug in GET /editor/[slug] | attiva | src/routes/editor/[slug]/+page.server.js:4 | export async function load({ locals, params }) |
| 2 | Article editor | RealWorld API | GET /api/articles/{slug} with auth token | chiama | src/routes/editor/[slug]/+page.server.js:7 | api.get(`articles/${params.slug}`, locals.user.token) |
| 3 | RealWorld API | Article editor | existing article fields and tag list | legge | src/routes/editor/[slug]/+page.server.js:7 | const { article } = await api.get( |
| 4 | Signed-in user | Article editor | updated title, description, Markdown body and tags | attiva | src/routes/editor/Editor.svelte:86 | Publish Article |
| 5 | Article editor | RealWorld API | PUT /api/articles/{slug} payload with auth token | chiama | src/routes/editor/[slug]/+page.server.js:18 | const result = await api.put( |
| 6 | RealWorld API | Article editor | updated article slug | legge | src/routes/editor/[slug]/+page.server.js:33 | result.article.slug |
| 7 | Article editor | Article page | 303 redirect to /article/{slug} | attiva | src/routes/editor/[slug]/+page.server.js:33 | redirect(303, `/article/${result.article.slug}`); |

### Article deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, Article page, RealWorld API, Home feed |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Signed-in user | clicks Delete Article on /article/[slug] |

**Effects**

| node | what |
| --- | --- |
| RealWorld API | deletes the article |
| Home feed | redirects the author to / |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Article page | deleteArticle form submission | attiva | src/routes/article/[slug]/ArticleMeta.svelte:25 | action="?/deleteArticle" |
| 2 | Article page | RealWorld API | DELETE /api/articles/{slug} with auth token | chiama | src/routes/article/[slug]/+page.server.js:49 | api.del(`articles/${params.slug}`, locals.user.token) |
| 3 | Article page | Home feed | 307 redirect to / | attiva | src/routes/article/[slug]/+page.server.js:50 | redirect(307, '/'); |

### Comment creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, Article page, RealWorld API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Signed-in user | submits the Post Comment form on /article/[slug] |

**Effects**

| node | what |
| --- | --- |
| RealWorld API | stores the new comment on the article |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Article page | comment body text | attiva | src/routes/article/[slug]/CommentInput.svelte:8 | action="?/createComment" |
| 2 | Article page | RealWorld API | POST /api/articles/{slug}/comments payload with auth token | chiama | src/routes/article/[slug]/+page.server.js:26 | await api.post( |

### Comment deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, Article page, RealWorld API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Signed-in user | clicks Delete comment on /article/[slug] |

**Effects**

| node | what |
| --- | --- |
| RealWorld API | deletes the selected comment |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Article page | comment id in deleteComment form action | attiva | src/routes/article/[slug]/Comment.svelte:24 | action="?/deleteComment&id={comment.id}" |
| 2 | Article page | RealWorld API | DELETE /api/articles/{slug}/comments/{id} with auth token | chiama | src/routes/article/[slug]/+page.server.js:41 | api.del(`articles/${params.slug}/comments/${id}` |

### Article favorite toggle

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, Home feed, User profile, Article page, RealWorld API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Signed-in user | clicks the favorite heart button on an article preview card |

**Effects**

| node | what |
| --- | --- |
| RealWorld API | adds or removes the article from the user's favorites |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Home feed | current favorited checkbox state | attiva | src/lib/ArticleList/ArticlePreview.svelte:21 | action="/article/{article.slug}?/toggleFavorite" |
| 2 | Home feed | Article page | POST /article/[slug]?/toggleFavorite form submission | chiama | src/lib/ArticleList/ArticlePreview.svelte:21 | toggleFavorite |
| 3 | Signed-in user | User profile | current favorited checkbox state from a profile article list | attiva | src/routes/profile/@[user]/+page.svelte:7 | <ArticleList articles={data.articles} /> |
| 4 | User profile | Article page | POST /article/[slug]?/toggleFavorite form submission | chiama | src/lib/ArticleList/ArticlePreview.svelte:21 | toggleFavorite |
| 5 | Article page | RealWorld API | POST /api/articles/{slug}/favorite with auth token | chiama | src/routes/article/[slug]/+page.server.js:60 | api.post(`articles/${params.slug}/favorite` |
| 6 | Article page | RealWorld API | DELETE /api/articles/{slug}/favorite with auth token | chiama | src/routes/article/[slug]/+page.server.js:62 | api.del(`articles/${params.slug}/favorite` |

### Author profile viewing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, User profile, RealWorld API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Visitor | opens /profile/@[user] |

**Effects**

| node | what |
| --- | --- |
| User profile | renders the author's profile header and authored articles |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | User profile | username parameter in GET /profile/@[user] | attiva | src/routes/profile/@[user]/+page.server.js:6 | export async function load(event) |
| 2 | User profile | RealWorld API | GET /api/profiles/{user} | chiama | src/routes/profile/@[user]/+layout.server.js:4 | api.get(`profiles/${params.user}` |
| 3 | User profile | RealWorld API | GET /api/articles filtered by author | chiama | src/routes/profile/@[user]/get_articles.js:12 | const { articles, articlesCount } = await api.get( |
| 4 | RealWorld API | User profile | profile metadata and authored articles | legge | src/routes/profile/@[user]/+layout.server.js:4 | const { profile } = await api.get( |

### User favorited articles viewing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, User profile, RealWorld API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Visitor | selects the Favorites tab on /profile/@[user] |

**Effects**

| node | what |
| --- | --- |
| User profile | renders articles favorited by that user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | User profile | GET /profile/@[user]/favorites request | attiva | src/routes/profile/@[user]/+layout.svelte:83 | href="/profile/@{data.profile.username}/favorites" |
| 2 | User profile | RealWorld API | GET /api/profiles/{user} | chiama | src/routes/profile/@[user]/+layout.server.js:4 | api.get(`profiles/${params.user}` |
| 3 | User profile | RealWorld API | GET /api/articles filtered by favorited | chiama | src/routes/profile/@[user]/favorites/+page.server.js:5 | get_articles(event, 'favorited') |
| 4 | RealWorld API | User profile | profile metadata and favorited articles | legge | src/routes/profile/@[user]/get_articles.js:12 | const { articles, articlesCount } = await api.get( |

### Author follow toggle

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, User profile, RealWorld API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Signed-in user | clicks Follow or Unfollow on /profile/@[user] |

**Effects**

| node | what |
| --- | --- |
| RealWorld API | creates or removes the follow relationship |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | User profile | current following checkbox state | attiva | src/routes/profile/@[user]/+layout.svelte:33 | action="/profile/@{data.profile.username}?/toggleFollow" |
| 2 | User profile | RealWorld API | POST /api/profiles/{user}/follow with auth token | chiama | src/routes/profile/@[user]/+page.server.js:20 | api.post(`profiles/${params.user}/follow` |
| 3 | User profile | RealWorld API | DELETE /api/profiles/{user}/follow with auth token | chiama | src/routes/profile/@[user]/+page.server.js:21 | api.del(`profiles/${params.user}/follow` |

### Profile shortcut redirect

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | Visitor, Signed-in user, User profile, Sign in |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Visitor | opens /profile directly |
| rotta | Signed-in user | opens /profile directly |

**Effects**

| node | what |
| --- | --- |
| User profile | redirects a signed-in user to /profile/@{username} |
| Sign in | redirects an unauthenticated visitor to /login |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | User profile | GET /profile request | attiva | src/routes/profile/+page.js:3 | export async function load({ parent }) |
| 2 | Signed-in user | User profile | GET /profile request by signed-in user | attiva | src/routes/profile/+page.js:5 | redirect(307, user ? `/profile/@${user.username}` : '/login'); |
| 3 | User profile | Sign in | 307 redirect to /login when unauthenticated | attiva | src/routes/profile/+page.js:5 | redirect(307, user ? `/profile/@${user.username}` : '/login'); |

### External stylesheet loading

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Browser, App shell, Ionicons, Google Fonts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Browser | loads the HTML document shell |

**Effects**

| node | what |
| --- | --- |
| App shell | applies Ionicons and Google Fonts stylesheets to the page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | App shell | initial HTML document request | attiva | src/app.html:1 | <!doctype html> |
| 2 | App shell | Ionicons | CSS request for Ionicons 2.0.1 | chiama | src/app.html:10 | code.ionicframework.com/ionicons/2.0.1/css/ionicons.min.css |
| 3 | Ionicons | App shell | icon stylesheet and glyph definitions | legge | src/app.html:10 | ionicons.min.css |
| 4 | App shell | Google Fonts | CSS request for theme font families | chiama | src/app.html:15 | fonts.googleapis.com/css?family=Titillium+Web |
| 5 | Google Fonts | App shell | web font CSS definitions | legge | src/app.html:15 | fonts.googleapis.com/css |

### Fallback avatar loading

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Browser, Article page, ProductionReady static CDN |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Browser | renders CommentInput for a signed-in user without a profile image |

**Effects**

| node | what |
| --- | --- |
| Article page | displays the default avatar image next to the comment box |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Article page | comment composer render without user.image | attiva | src/routes/article/[slug]/CommentInput.svelte:15 | user.image \|\| placeholder |
| 2 | Article page | ProductionReady static CDN | GET request for smiley-cyrus.jpg | chiama | src/routes/article/[slug]/CommentInput.svelte:15 | user.image \|\| placeholder |
| 3 | ProductionReady static CDN | Article page | placeholder avatar image | legge | src/lib/constants.js:2 | static.productionready.io/images/smiley-cyrus.jpg |

### API error display

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | RealWorld API, Web app, App shell |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | RealWorld API | returns a non-OK HTTP status other than 422 |

**Effects**

| node | what |
| --- | --- |
| App shell | renders the 404 or generic error view |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | RealWorld API | Web app | non-OK HTTP error status | trasferisce | src/lib/api.js:23 | error(res.status); |
| 2 | Web app | App shell | SvelteKit error status for +error.svelte | attiva | src/routes/+error.svelte:10 | page.status === 404 |

### Vercel production build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Web app, Vercel |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Web app | pnpm run build (vite build) |

**Effects**

| node | what |
| --- | --- |
| Vercel | produces a Vercel-ready SvelteKit deployment bundle |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Web app | Vercel | compiled SvelteKit server and static bundle | usa | svelte.config.js:9 | adapter: adapter() |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | no |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| npm-package | . | package.json |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | build | preview | lint | format | test | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| realworld.svelte.dev | module | app | web | yes | . | pnpm | package.json | pnpm-lock.yaml | javascript, svelte, html, css | `[{"tool": "node", "version": "20", "declared_in": ".nvmrc"}, {"tool": "pnpm", "version": "10.20.0", "declared_in": "package.json"}, {"tool": "pnpm-lockfile", "version": "9.0", "declared_in": "pnpm-lock.yaml"}, {"tool": "typescript", "version": "^5.9.3", "declared_in": "package.json"}, {"tool": "vite", "version": "^7.3.2", "declared_in": "package.json"}]` | svelte, sveltekit, vite, javascript, typescript, nodejs, pnpm, esbuild, vercel, marked, sanitize-html, prettier, prettier-plugin-svelte, ionicons, google-fonts | `{"command": "vite dev", "declared_in": "package.json", "port": null}` | `{"command": "vite build", "declared_in": "package.json"}` | `{"command": "vite preview", "declared_in": "package.json", "port": null}` | `{"command": "prettier --check .", "declared_in": "package.json"}` | `{"command": "prettier --write .", "declared_in": "package.json"}` |  | SvelteKit implementation of the RealWorld blogging app (articles, comments, profiles, sign-in), whose pages and server routes call an external REST API. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | url | used_by | note | registry |
| --- | --- | --- | --- | --- | --- | --- |
| RealWorld API | servizio o API | src/lib/api.js:3 | https://api.realworld.show/api | src/lib/api.js::send, src/lib/api.js::get, src/lib/api.js::del, src/lib/api.js::post, src/lib/api.js::put | All page loads and form actions call this external REST API through src/lib/api.js |  |
| Vercel | servizio o API | package.json:15, svelte.config.js:1, svelte.config.js:9 |  | svelte.config.js |  | vercel |
| Ionic Icons CDN | servizio o API | src/app.html:10 | https://code.ionicframework.com/ionicons/2.0.1/css/ionicons.min.css | src/app.html |  |  |
| Google Fonts | servizio o API | src/app.html:15 | https://fonts.googleapis.com/css | src/app.html |  |  |
| ProductionReady static CDN | servizio o API | src/lib/constants.js:2 | https://static.productionready.io/images/smiley-cyrus.jpg | src/routes/article/[slug]/CommentInput.svelte |  |  |

## 9. Entry points

### route

| kind | module | method | path | handler | at | literal | middleware | auth | static |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| page | realworld.svelte.dev | GET | / | src/routes/+page.server.js::load | src/routes/+page.server.js:5 | export async function load | src/hooks.server.js::handle |  |  |
| page | realworld.svelte.dev | GET | /article/[slug] | src/routes/article/[slug]/+page.server.js::load | src/routes/article/[slug]/+page.server.js:7 | export async function load | src/hooks.server.js::handle |  |  |
| form action | realworld.svelte.dev | POST | /article/[slug]?/createComment | src/routes/article/[slug]/+page.server.js::actions.createComment | src/routes/article/[slug]/+page.server.js:21 | createComment | src/hooks.server.js::handle | 401 when locals.user is null |  |
| form action | realworld.svelte.dev | POST | /article/[slug]?/deleteComment | src/routes/article/[slug]/+page.server.js::actions.deleteComment | src/routes/article/[slug]/+page.server.js:37 | deleteComment | src/hooks.server.js::handle | 401 when locals.user is null |  |
| form action | realworld.svelte.dev | POST | /article/[slug]?/deleteArticle | src/routes/article/[slug]/+page.server.js::actions.deleteArticle | src/routes/article/[slug]/+page.server.js:46 | deleteArticle | src/hooks.server.js::handle | 401 when locals.user is null |  |
| form action | realworld.svelte.dev | POST | /article/[slug]?/toggleFavorite | src/routes/article/[slug]/+page.server.js::actions.toggleFavorite | src/routes/article/[slug]/+page.server.js:53 | toggleFavorite | src/hooks.server.js::handle | 401 when locals.user is null |  |
| page | realworld.svelte.dev | GET | /editor | src/routes/editor/+page.server.js::load | src/routes/editor/+page.server.js:5 | export async function load | src/hooks.server.js::handle | redirects 302 to /login when locals.user is null |  |
| form action | realworld.svelte.dev | POST | /editor | src/routes/editor/+page.server.js::actions.default | src/routes/editor/+page.server.js:11 | default: | src/hooks.server.js::handle | 401 when locals.user is null |  |
| page | realworld.svelte.dev | GET | /editor/[slug] | src/routes/editor/[slug]/+page.server.js::load | src/routes/editor/[slug]/+page.server.js:4 | export async function load | src/hooks.server.js::handle | redirects 302 to /login when locals.user is null |  |
| form action | realworld.svelte.dev | POST | /editor/[slug] | src/routes/editor/[slug]/+page.server.js::actions.default | src/routes/editor/[slug]/+page.server.js:13 | default: | src/hooks.server.js::handle | 401 when locals.user is null |  |
| page | realworld.svelte.dev | GET | /login | src/routes/login/+page.server.js::load | src/routes/login/+page.server.js:5 | export async function load | src/hooks.server.js::handle | redirects 307 to / when locals.user is set |  |
| form action | realworld.svelte.dev | POST | /login | src/routes/login/+page.server.js::actions.default | src/routes/login/+page.server.js:11 | default: | src/hooks.server.js::handle |  |  |
| page | realworld.svelte.dev | GET | /register | src/routes/register/+page.server.js::load | src/routes/register/+page.server.js:5 | export async function load | src/hooks.server.js::handle | redirects 307 to / when parent user is set |  |
| form action | realworld.svelte.dev | POST | /register | src/routes/register/+page.server.js::actions.default | src/routes/register/+page.server.js:12 | default: | src/hooks.server.js::handle |  |  |
| page redirect | realworld.svelte.dev | GET | /profile | src/routes/profile/+page.js::load | src/routes/profile/+page.js:3 | export async function load | src/hooks.server.js::handle |  |  |
| page | realworld.svelte.dev | GET | /profile/@[user] | src/routes/profile/@[user]/+page.server.js::load | src/routes/profile/@[user]/+page.server.js:6 | export async function load | src/hooks.server.js::handle |  |  |
| form action | realworld.svelte.dev | POST | /profile/@[user]?/toggleFollow | src/routes/profile/@[user]/+page.server.js::actions.toggleFollow | src/routes/profile/@[user]/+page.server.js:13 | toggleFollow | src/hooks.server.js::handle | 401 when locals.user is null |  |
| page | realworld.svelte.dev | GET | /profile/@[user]/favorites | src/routes/profile/@[user]/favorites/+page.server.js::load | src/routes/profile/@[user]/favorites/+page.server.js:4 | export async function load | src/hooks.server.js::handle |  |  |
| page | realworld.svelte.dev | GET | /settings | src/routes/settings/+page.server.js::load | src/routes/settings/+page.server.js:4 | export function load | src/hooks.server.js::handle | redirects 302 to /login when locals.user is null |  |
| form action | realworld.svelte.dev | POST | /settings?/logout | src/routes/settings/+page.server.js::actions.logout | src/routes/settings/+page.server.js:10 | logout: | src/hooks.server.js::handle |  |  |
| form action | realworld.svelte.dev | POST | /settings?/save | src/routes/settings/+page.server.js::actions.save | src/routes/settings/+page.server.js:15 | save: | src/hooks.server.js::handle | 401 when locals.user is null |  |
| static files | realworld.svelte.dev | GET | /* |  | static |  |  |  | static |

### page

| kind | module | template | route | title | layout | components | rendered_by | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | realworld.svelte.dev | src/routes/+page.svelte | / | Conduit | src/routes/+layout.svelte | ArticleList, Pagination | src/routes/+page.server.js::load |  |
|  | realworld.svelte.dev | src/routes/article/[slug]/+page.svelte | /article/[slug] | {data.article.title} | src/routes/+layout.svelte | ArticleMeta, CommentContainer | src/routes/article/[slug]/+page.server.js::load |  |
|  | realworld.svelte.dev | src/routes/editor/+page.svelte | /editor |  | src/routes/+layout.svelte | Editor | src/routes/editor/+page.server.js::load |  |
|  | realworld.svelte.dev | src/routes/editor/[slug]/+page.svelte | /editor/[slug] |  | src/routes/+layout.svelte | Editor | src/routes/editor/[slug]/+page.server.js::load |  |
|  | realworld.svelte.dev | src/routes/login/+page.svelte | /login | Sign in • Conduit | src/routes/+layout.svelte | ListErrors | src/routes/login/+page.server.js::load |  |
|  | realworld.svelte.dev | src/routes/register/+page.svelte | /register | Sign up • Conduit | src/routes/+layout.svelte | ListErrors | src/routes/register/+page.server.js::load |  |
|  | realworld.svelte.dev | src/routes/profile/+page.svelte | /profile |  | src/routes/+layout.svelte |  | src/routes/profile/+page.js::load | Empty file; src/routes/profile/+page.js always redirects to /profile/@{username} or /login |
|  | realworld.svelte.dev | src/routes/profile/@[user]/+page.svelte | /profile/@[user] | {data.profile.username} • Conduit | src/routes/profile/@[user]/+layout.svelte | ArticleList | src/routes/profile/@[user]/+page.server.js::load |  |
|  | realworld.svelte.dev | src/routes/profile/@[user]/favorites/+page.svelte | /profile/@[user]/favorites | {data.profile.username} • Conduit | src/routes/profile/@[user]/+layout.svelte | ArticleList | src/routes/profile/@[user]/favorites/+page.server.js::load |  |
|  | realworld.svelte.dev | src/routes/settings/+page.svelte | /settings | Settings • Conduit | src/routes/+layout.svelte | ListErrors | src/routes/settings/+page.server.js::load |  |
| error page | realworld.svelte.dev | src/routes/+error.svelte |  | {page.status} | src/routes/+layout.svelte |  |  |  |

### layout

| module | template | handler | at | components | title |
| --- | --- | --- | --- | --- | --- |
| realworld.svelte.dev | src/routes/+layout.svelte | src/routes/+layout.server.js::load | src/routes/+layout.server.js:2 | Nav, PreloadingIndicator |  |
| realworld.svelte.dev | src/routes/profile/@[user]/+layout.svelte | src/routes/profile/@[user]/+layout.server.js::load | src/routes/profile/@[user]/+layout.server.js:3 |  | {data.profile.username} • Conduit |

### form_action

| name | module | route | handler | at | used_by |
| --- | --- | --- | --- | --- | --- |
| createComment | realworld.svelte.dev | /article/[slug]?/createComment | src/routes/article/[slug]/+page.server.js::actions.createComment | src/routes/article/[slug]/+page.server.js:21 | src/routes/article/[slug]/CommentInput.svelte:8 |
| deleteComment | realworld.svelte.dev | /article/[slug]?/deleteComment | src/routes/article/[slug]/+page.server.js::actions.deleteComment | src/routes/article/[slug]/+page.server.js:37 | src/routes/article/[slug]/Comment.svelte:24 |
| deleteArticle | realworld.svelte.dev | /article/[slug]?/deleteArticle | src/routes/article/[slug]/+page.server.js::actions.deleteArticle | src/routes/article/[slug]/+page.server.js:46 | src/routes/article/[slug]/ArticleMeta.svelte:25 |
| toggleFavorite | realworld.svelte.dev | /article/[slug]?/toggleFavorite | src/routes/article/[slug]/+page.server.js::actions.toggleFavorite | src/routes/article/[slug]/+page.server.js:53 | src/lib/ArticleList/ArticlePreview.svelte:21 |
| default | realworld.svelte.dev | /editor | src/routes/editor/+page.server.js::actions.default | src/routes/editor/+page.server.js:11 | src/routes/editor/Editor.svelte:18 |
| default | realworld.svelte.dev | /editor/[slug] | src/routes/editor/[slug]/+page.server.js::actions.default | src/routes/editor/[slug]/+page.server.js:13 | src/routes/editor/Editor.svelte:18 |
| default | realworld.svelte.dev | /login | src/routes/login/+page.server.js::actions.default | src/routes/login/+page.server.js:11 | src/routes/login/+page.svelte:23 |
| default | realworld.svelte.dev | /register | src/routes/register/+page.server.js::actions.default | src/routes/register/+page.server.js:12 | src/routes/register/+page.svelte:23 |
| toggleFollow | realworld.svelte.dev | /profile/@[user]?/toggleFollow | src/routes/profile/@[user]/+page.server.js::actions.toggleFollow | src/routes/profile/@[user]/+page.server.js:13 | src/routes/profile/@[user]/+layout.svelte:33 |
| logout | realworld.svelte.dev | /settings?/logout | src/routes/settings/+page.server.js::actions.logout | src/routes/settings/+page.server.js:10 | src/routes/settings/+page.svelte:86 |
| save | realworld.svelte.dev | /settings?/save | src/routes/settings/+page.server.js::actions.save | src/routes/settings/+page.server.js:15 | src/routes/settings/+page.svelte:28 |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| realworld.svelte.dev | src/hooks.server.js::handle | src/hooks.server.js:2 | on every incoming server request before route loads and form actions, decoding the jwt cookie into event.locals.user |

### action

| label | in | at | does | handler |
| --- | --- | --- | --- | --- |
| Conduit logo | src/routes/Nav.svelte | src/routes/Nav.svelte:8 | GET / |  |
| Home | src/routes/Nav.svelte | src/routes/Nav.svelte:13 | GET / |  |
| New Post | src/routes/Nav.svelte | src/routes/Nav.svelte:18 | GET /editor (signed-in users only) |  |
| Settings | src/routes/Nav.svelte | src/routes/Nav.svelte:24 | GET /settings (signed-in users only) |  |
| Username profile link | src/routes/Nav.svelte | src/routes/Nav.svelte:30 | GET /profile/@{username} (signed-in users only) |  |
| Sign in | src/routes/Nav.svelte | src/routes/Nav.svelte:36 | GET /login (visitors only) |  |
| Sign up | src/routes/Nav.svelte | src/routes/Nav.svelte:42 | GET /register (visitors only) |  |
| Global Feed | src/routes/+page.svelte | src/routes/+page.svelte:37 | GET /?tab=all |  |
| Your Feed | src/routes/+page.svelte | src/routes/+page.svelte:44 | GET /?tab=feed (signed-in users only) |  |
| Sign in to see your Feed | src/routes/+page.svelte | src/routes/+page.svelte:48 | GET /login (visitors only) |  |
| Active tag tab | src/routes/+page.svelte | src/routes/+page.svelte:54 | GET /?tag={tag} |  |
| Popular tag pill | src/routes/+page.svelte | src/routes/+page.svelte:72 | GET /?tag={tag} |  |
| Page number | src/routes/Pagination.svelte | src/routes/Pagination.svelte:17 | GET /?{page_link_base}&page={n} |  |
| Author avatar | src/lib/ArticleList/ArticlePreview.svelte | src/lib/ArticleList/ArticlePreview.svelte:9 | GET /profile/@{author} |  |
| Author name | src/lib/ArticleList/ArticlePreview.svelte | src/lib/ArticleList/ArticlePreview.svelte:14 | GET /profile/@{author} |  |
| Favorite heart button | src/lib/ArticleList/ArticlePreview.svelte | src/lib/ArticleList/ArticlePreview.svelte:21 | POST /article/{slug}?/toggleFavorite with optimistic toggle (signed-in users only) | src/routes/article/[slug]/+page.server.js::actions.toggleFavorite |
| Article preview (Read more...) | src/lib/ArticleList/ArticlePreview.svelte | src/lib/ArticleList/ArticlePreview.svelte:51 | GET /article/{slug} |  |
| Article author avatar | src/routes/article/[slug]/ArticleMeta.svelte | src/routes/article/[slug]/ArticleMeta.svelte:8 | GET /profile/@{author} |  |
| Article author name | src/routes/article/[slug]/ArticleMeta.svelte | src/routes/article/[slug]/ArticleMeta.svelte:13 | GET /profile/@{author} |  |
| Edit Article | src/routes/article/[slug]/ArticleMeta.svelte | src/routes/article/[slug]/ArticleMeta.svelte:21 | GET /editor/{slug} (article author only) |  |
| Delete Article | src/routes/article/[slug]/ArticleMeta.svelte | src/routes/article/[slug]/ArticleMeta.svelte:25 | POST /article/{slug}?/deleteArticle (article author only) | src/routes/article/[slug]/+page.server.js::actions.deleteArticle |
| Sign in to comment | src/routes/article/[slug]/CommentContainer.svelte | src/routes/article/[slug]/CommentContainer.svelte:15 | GET /login (visitors only) |  |
| Sign up to comment | src/routes/article/[slug]/CommentContainer.svelte | src/routes/article/[slug]/CommentContainer.svelte:17 | GET /register (visitors only) |  |
| Post Comment | src/routes/article/[slug]/CommentInput.svelte | src/routes/article/[slug]/CommentInput.svelte:8 | POST /article/{slug}?/createComment (signed-in users only) | src/routes/article/[slug]/+page.server.js::actions.createComment |
| Comment author avatar | src/routes/article/[slug]/Comment.svelte | src/routes/article/[slug]/Comment.svelte:13 | GET /profile/@{author} |  |
| Comment author name | src/routes/article/[slug]/Comment.svelte | src/routes/article/[slug]/Comment.svelte:17 | GET /profile/@{author} |  |
| Delete comment | src/routes/article/[slug]/Comment.svelte | src/routes/article/[slug]/Comment.svelte:24 | POST /article/{slug}?/deleteComment&id={id} (comment author only) | src/routes/article/[slug]/+page.server.js::actions.deleteComment |
| Add tag on Enter | src/routes/editor/Editor.svelte | src/routes/editor/Editor.svelte:51 | appends the entered tag to the client-side tagList state |  |
| Remove tag | src/routes/editor/Editor.svelte | src/routes/editor/Editor.svelte:71 | removes the clicked tag from the client-side tagList state |  |
| Publish Article | src/routes/editor/Editor.svelte | src/routes/editor/Editor.svelte:18 | POST /editor or POST /editor/{slug} depending on the host page |  |
| Need an account? | src/routes/login/+page.svelte | src/routes/login/+page.svelte:18 | GET /register |  |
| Sign in | src/routes/login/+page.svelte | src/routes/login/+page.svelte:23 | POST /login | src/routes/login/+page.server.js::actions.default |
| Have an account? | src/routes/register/+page.svelte | src/routes/register/+page.svelte:18 | GET /login |  |
| Sign up | src/routes/register/+page.svelte | src/routes/register/+page.svelte:23 | POST /register | src/routes/register/+page.server.js::actions.default |
| Edit Profile Settings | src/routes/profile/@[user]/+layout.svelte | src/routes/profile/@[user]/+layout.svelte:26 | GET /settings (own profile only) |  |
| Follow / Unfollow | src/routes/profile/@[user]/+layout.svelte | src/routes/profile/@[user]/+layout.svelte:33 | POST /profile/@{username}?/toggleFollow with optimistic toggle (signed-in users viewing another profile) | src/routes/profile/@[user]/+page.server.js::actions.toggleFollow |
| Sign in to follow | src/routes/profile/@[user]/+layout.svelte | src/routes/profile/@[user]/+layout.svelte:59 | GET /login (visitors only) |  |
| Articles tab | src/routes/profile/@[user]/+layout.svelte | src/routes/profile/@[user]/+layout.svelte:73 | GET /profile/@{username} |  |
| Favorites tab | src/routes/profile/@[user]/+layout.svelte | src/routes/profile/@[user]/+layout.svelte:83 | GET /profile/@{username}/favorites |  |
| Update Settings | src/routes/settings/+page.svelte | src/routes/settings/+page.svelte:28 | POST /settings?/save | src/routes/settings/+page.server.js::actions.save |
| Or click here to logout. | src/routes/settings/+page.svelte | src/routes/settings/+page.svelte:86 | POST /settings?/logout | src/routes/settings/+page.server.js::actions.logout |

### main

None.

### scheduled

None.

### event

None.

### test

None.

## 10. Routes and their callers

| module | method | path | caller | handler | address | how | static |
| --- | --- | --- | --- | --- | --- | --- | --- |
| realworld.svelte.dev | GET | / | src/routes/Nav.svelte:8 | src/routes/+page.server.js::load |  |  |  |
| realworld.svelte.dev | GET | / | src/routes/Nav.svelte:13 | src/routes/+page.server.js::load |  |  |  |
| realworld.svelte.dev | GET | /editor | src/routes/Nav.svelte:18 | src/routes/editor/+page.server.js::load |  |  |  |
| realworld.svelte.dev | GET | /settings | src/routes/Nav.svelte:24 | src/routes/settings/+page.server.js::load |  |  |  |
| realworld.svelte.dev | GET | /profile/@[user] | src/routes/Nav.svelte:30 | src/routes/profile/@[user]/+page.server.js::load |  |  |  |
| realworld.svelte.dev | GET | /login | src/routes/Nav.svelte:36 | src/routes/login/+page.server.js::load |  |  |  |
| realworld.svelte.dev | GET | /register | src/routes/Nav.svelte:42 | src/routes/register/+page.server.js::load |  |  |  |
| realworld.svelte.dev | GET | / | src/routes/+page.svelte:37 | src/routes/+page.server.js::load | /?tab=all |  |  |
| realworld.svelte.dev | GET | / | src/routes/+page.svelte:44 | src/routes/+page.server.js::load | /?tab=feed |  |  |
| realworld.svelte.dev | GET | /login | src/routes/+page.svelte:48 | src/routes/login/+page.server.js::load |  |  |  |
| realworld.svelte.dev | GET | / | src/routes/+page.svelte:54 | src/routes/+page.server.js::load | /?tag={tag} |  |  |
| realworld.svelte.dev | GET | / | src/routes/+page.svelte:64 | src/routes/+page.server.js::load | /?{page_link_base}&page={p} | Pagination href callback rendered at src/routes/Pagination.svelte:17 |  |
| realworld.svelte.dev | GET | / | src/routes/+page.svelte:72 | src/routes/+page.server.js::load | /?tag={tag} |  |  |
| realworld.svelte.dev | GET | /profile/@[user] | src/lib/ArticleList/ArticlePreview.svelte:9 | src/routes/profile/@[user]/+page.server.js::load |  |  |  |
| realworld.svelte.dev | GET | /profile/@[user] | src/lib/ArticleList/ArticlePreview.svelte:14 | src/routes/profile/@[user]/+page.server.js::load |  |  |  |
| realworld.svelte.dev | POST | /article/[slug]?/toggleFavorite | src/lib/ArticleList/ArticlePreview.svelte:21 | src/routes/article/[slug]/+page.server.js::actions.toggleFavorite |  | enhanced form submission |  |
| realworld.svelte.dev | GET | /article/[slug] | src/lib/ArticleList/ArticlePreview.svelte:51 | src/routes/article/[slug]/+page.server.js::load |  |  |  |
| realworld.svelte.dev | GET | /profile/@[user] | src/routes/article/[slug]/ArticleMeta.svelte:8 | src/routes/profile/@[user]/+page.server.js::load |  |  |  |
| realworld.svelte.dev | GET | /profile/@[user] | src/routes/article/[slug]/ArticleMeta.svelte:13 | src/routes/profile/@[user]/+page.server.js::load |  |  |  |
| realworld.svelte.dev | GET | /editor/[slug] | src/routes/article/[slug]/ArticleMeta.svelte:21 | src/routes/editor/[slug]/+page.server.js::load |  |  |  |
| realworld.svelte.dev | POST | /article/[slug]?/deleteArticle | src/routes/article/[slug]/ArticleMeta.svelte:25 | src/routes/article/[slug]/+page.server.js::actions.deleteArticle |  | enhanced relative form action |  |
| realworld.svelte.dev | GET | /login | src/routes/article/[slug]/CommentContainer.svelte:15 | src/routes/login/+page.server.js::load |  |  |  |
| realworld.svelte.dev | GET | /register | src/routes/article/[slug]/CommentContainer.svelte:17 | src/routes/register/+page.server.js::load |  |  |  |
| realworld.svelte.dev | POST | /article/[slug]?/createComment | src/routes/article/[slug]/CommentInput.svelte:8 | src/routes/article/[slug]/+page.server.js::actions.createComment |  | enhanced relative form action |  |
| realworld.svelte.dev | GET | /profile/@[user] | src/routes/article/[slug]/Comment.svelte:13 | src/routes/profile/@[user]/+page.server.js::load |  |  |  |
| realworld.svelte.dev | GET | /profile/@[user] | src/routes/article/[slug]/Comment.svelte:17 | src/routes/profile/@[user]/+page.server.js::load |  |  |  |
| realworld.svelte.dev | POST | /article/[slug]?/deleteComment | src/routes/article/[slug]/Comment.svelte:24 | src/routes/article/[slug]/+page.server.js::actions.deleteComment | ?/deleteComment&id={comment.id} | enhanced relative form action |  |
| realworld.svelte.dev | POST | /editor | src/routes/editor/Editor.svelte:18 | src/routes/editor/+page.server.js::actions.default |  | enhanced default form action when mounted by src/routes/editor/+page.svelte |  |
| realworld.svelte.dev | POST | /editor/[slug] | src/routes/editor/Editor.svelte:18 | src/routes/editor/[slug]/+page.server.js::actions.default |  | enhanced default form action when mounted by src/routes/editor/[slug]/+page.svelte |  |
| realworld.svelte.dev | GET | /register | src/routes/login/+page.svelte:18 | src/routes/register/+page.server.js::load |  |  |  |
| realworld.svelte.dev | POST | /login | src/routes/login/+page.svelte:23 | src/routes/login/+page.server.js::actions.default |  | enhanced default form action |  |
| realworld.svelte.dev | GET | /login | src/routes/register/+page.svelte:18 | src/routes/login/+page.server.js::load |  |  |  |
| realworld.svelte.dev | POST | /register | src/routes/register/+page.svelte:23 | src/routes/register/+page.server.js::actions.default |  | enhanced default form action |  |
| realworld.svelte.dev | GET | /settings | src/routes/profile/@[user]/+layout.svelte:26 | src/routes/settings/+page.server.js::load |  |  |  |
| realworld.svelte.dev | POST | /profile/@[user]?/toggleFollow | src/routes/profile/@[user]/+layout.svelte:33 | src/routes/profile/@[user]/+page.server.js::actions.toggleFollow |  | enhanced form submission |  |
| realworld.svelte.dev | GET | /login | src/routes/profile/@[user]/+layout.svelte:59 | src/routes/login/+page.server.js::load |  |  |  |
| realworld.svelte.dev | GET | /profile/@[user] | src/routes/profile/@[user]/+layout.svelte:73 | src/routes/profile/@[user]/+page.server.js::load |  |  |  |
| realworld.svelte.dev | GET | /profile/@[user]/favorites | src/routes/profile/@[user]/+layout.svelte:83 | src/routes/profile/@[user]/favorites/+page.server.js::load |  |  |  |
| realworld.svelte.dev | POST | /settings?/save | src/routes/settings/+page.svelte:28 | src/routes/settings/+page.server.js::actions.save |  | enhanced relative form action |  |
| realworld.svelte.dev | POST | /settings?/logout | src/routes/settings/+page.svelte:86 | src/routes/settings/+page.server.js::actions.logout |  | enhanced relative form action |  |
| realworld.svelte.dev | GET | / | src/routes/article/[slug]/+page.server.js:50 | src/routes/+page.server.js::load |  | redirect 307 after deleteArticle |  |
| realworld.svelte.dev | GET | /article/[slug] | src/routes/article/[slug]/+page.server.js:65 | src/routes/article/[slug]/+page.server.js::load |  | redirect 307 fallback after toggleFavorite when referer header is absent |  |
| realworld.svelte.dev | GET | /login | src/routes/editor/+page.server.js:6 | src/routes/login/+page.server.js::load |  | redirect 302 when unauthenticated |  |
| realworld.svelte.dev | GET | /article/[slug] | src/routes/editor/+page.server.js:31 | src/routes/article/[slug]/+page.server.js::load |  | redirect 303 after creating article |  |
| realworld.svelte.dev | GET | /login | src/routes/editor/[slug]/+page.server.js:5 | src/routes/login/+page.server.js::load |  | redirect 302 when unauthenticated |  |
| realworld.svelte.dev | GET | /article/[slug] | src/routes/editor/[slug]/+page.server.js:33 | src/routes/article/[slug]/+page.server.js::load |  | redirect 303 after updating article |  |
| realworld.svelte.dev | GET | / | src/routes/login/+page.server.js:6 | src/routes/+page.server.js::load |  | redirect 307 when already signed in |  |
| realworld.svelte.dev | GET | / | src/routes/login/+page.server.js:28 | src/routes/+page.server.js::load |  | redirect 307 after sign-in |  |
| realworld.svelte.dev | GET | /profile/@[user] | src/routes/profile/+page.js:5 | src/routes/profile/@[user]/+page.server.js::load |  | redirect 307 when signed in |  |
| realworld.svelte.dev | GET | /login | src/routes/profile/+page.js:5 | src/routes/login/+page.server.js::load |  | redirect 307 when unauthenticated |  |
| realworld.svelte.dev | GET | / | src/routes/register/+page.server.js:7 | src/routes/+page.server.js::load |  | redirect 307 when already signed in |  |
| realworld.svelte.dev | GET | / | src/routes/register/+page.server.js:30 | src/routes/+page.server.js::load |  | redirect 307 after sign-up |  |
| realworld.svelte.dev | GET | /login | src/routes/settings/+page.server.js:5 | src/routes/login/+page.server.js::load |  | redirect 302 when unauthenticated |  |
| realworld.svelte.dev | GET | /* | src/app.html:6 |  | /manifest.json |  | static/manifest.json |
| realworld.svelte.dev | GET | /* | src/app.html:20 |  | /conduit-theme.css |  | static/conduit-theme.css |
| realworld.svelte.dev | GET | / | static/manifest.json:7 | src/routes/+page.server.js::load |  | PWA start_url |  |
| realworld.svelte.dev | GET | /* | static/manifest.json:10 |  | /logo-256.png |  | static/logo-256.png |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| RealWorld API | GET /api/articles?limit=10&offset=...&tag=... (global or tagged feed, optional auth token) | src/routes/+page.server.js:19 |
| RealWorld API | GET /api/articles/feed?limit=10&offset=... (personal feed when tab=feed, optional auth token) | src/routes/+page.server.js:19 |
| RealWorld API | GET /api/tags | src/routes/+page.server.js:20 |
| RealWorld API | GET /api/articles/{slug} (optional auth token) | src/routes/article/[slug]/+page.server.js:9 |
| RealWorld API | GET /api/articles/{slug}/comments (optional auth token) | src/routes/article/[slug]/+page.server.js:10 |
| RealWorld API | POST /api/articles/{slug}/comments (create comment, auth token) | src/routes/article/[slug]/+page.server.js:26 |
| RealWorld API | DELETE /api/articles/{slug}/comments/{id} (delete comment, auth token) | src/routes/article/[slug]/+page.server.js:41 |
| RealWorld API | DELETE /api/articles/{slug} (delete article, auth token) | src/routes/article/[slug]/+page.server.js:49 |
| RealWorld API | POST /api/articles/{slug}/favorite (favorite article, auth token, not awaited) | src/routes/article/[slug]/+page.server.js:60 |
| RealWorld API | DELETE /api/articles/{slug}/favorite (unfavorite article, auth token, not awaited) | src/routes/article/[slug]/+page.server.js:62 |
| RealWorld API | POST /api/articles (publish new article, auth token) | src/routes/editor/+page.server.js:16 |
| RealWorld API | GET /api/articles/{slug} (load article for editing, auth token) | src/routes/editor/[slug]/+page.server.js:7 |
| RealWorld API | PUT /api/articles/{slug} (update existing article, auth token) | src/routes/editor/[slug]/+page.server.js:18 |
| RealWorld API | POST /api/users/login (authenticate user) | src/routes/login/+page.server.js:14 |
| RealWorld API | GET /api/profiles/{user} (optional auth token) | src/routes/profile/@[user]/+layout.server.js:4 |
| RealWorld API | POST /api/profiles/{user}/follow (follow author, auth token) | src/routes/profile/@[user]/+page.server.js:20 |
| RealWorld API | DELETE /api/profiles/{user}/follow (unfollow author, auth token) | src/routes/profile/@[user]/+page.server.js:21 |
| RealWorld API | GET /api/articles?limit=10&offset=...&author={user} (authored articles, called from +page.server.js:7) | src/routes/profile/@[user]/get_articles.js:12 |
| RealWorld API | GET /api/articles?limit=10&offset=...&favorited={user} (favorited articles, called from favorites/+page.server.js:5) | src/routes/profile/@[user]/get_articles.js:12 |
| RealWorld API | POST /api/users (register new account) | src/routes/register/+page.server.js:21 |
| RealWorld API | PUT /api/user (update current user settings, auth token) | src/routes/settings/+page.server.js:28 |
| Ionicons | GET //code.ionicframework.com/ionicons/2.0.1/css/ionicons.min.css (from browser) | src/app.html:10 |
| Google Fonts | GET //fonts.googleapis.com/css?family=Titillium+Web\|Source+Serif+Pro\|Merriweather+Sans\|Source+Sans+Pro (from browser) | src/app.html:15 |
| ProductionReady static CDN | GET https://static.productionready.io/images/smiley-cyrus.jpg when user.image is empty (from browser) | src/routes/article/[slug]/CommentInput.svelte:15 |

## 12. Stores

| store | kind | declared_in | node_type | holds | writes | reads |
| --- | --- | --- | --- | --- | --- | --- |
| cookies/jwt | browser cookie containing base64-encoded JSON user and API token | src/hooks.server.js:3, src/routes/login/+page.server.js:26, src/routes/register/+page.server.js:28, src/routes/settings/+page.server.js:11, src/routes/settings/+page.server.js:32 | entità | base64-encoded JSON of the RealWorld user object (username, email, bio, image, token) | src/routes/login/+page.server.js::actions.default, src/routes/register/+page.server.js::actions.default, src/routes/settings/+page.server.js::actions.save, src/routes/settings/+page.server.js::actions.logout | src/hooks.server.js::handle |
| locals/user | SvelteKit per-request server locals slot | src/hooks.server.js:4 | entità | decoded user object with API bearer token, or null | src/hooks.server.js::handle, src/routes/settings/+page.server.js::actions.logout, src/routes/settings/+page.server.js::actions.save | src/routes/+layout.server.js::load, src/routes/+page.server.js::load, src/routes/article/[slug]/+page.server.js::load, src/routes/article/[slug]/+page.server.js::actions.createComment, src/routes/article/[slug]/+page.server.js::actions.deleteComment, src/routes/article/[slug]/+page.server.js::actions.deleteArticle, src/routes/article/[slug]/+page.server.js::actions.toggleFavorite, src/routes/editor/+page.server.js::load, src/routes/editor/+page.server.js::actions.default, src/routes/editor/[slug]/+page.server.js::load, src/routes/editor/[slug]/+page.server.js::actions.default, src/routes/login/+page.server.js::load, src/routes/profile/@[user]/+layout.server.js::load, src/routes/profile/@[user]/+page.server.js::actions.toggleFollow, src/routes/profile/@[user]/get_articles.js::get_articles, src/routes/settings/+page.server.js::load, src/routes/settings/+page.server.js::actions.save |
| url/query | URL query parameters (tab, tag, page, id) | src/routes/+page.server.js:6, src/routes/profile/@[user]/get_articles.js:5, src/routes/article/[slug]/+page.server.js:40 | entità | active feed tab, selected tag filter, page number, and comment id to delete | src/routes/+page.svelte, src/routes/article/[slug]/Comment.svelte | src/routes/+page.server.js::load, src/routes/+page.svelte, src/routes/profile/@[user]/get_articles.js::get_articles, src/routes/article/[slug]/+page.server.js::actions.deleteComment |

## 13. Configuration

| kind | declared_in | key | value | reads |
| --- | --- | --- | --- | --- |
| literal constant | src/lib/api.js:3 | base | https://api.realworld.show/api | src/lib/api.js:17 |
| literal constant | src/lib/constants.js:1 | page_size | 10 | src/routes/+page.server.js:14, src/routes/+page.server.js:15, src/routes/+page.server.js:25, src/routes/profile/@[user]/get_articles.js:8, src/routes/profile/@[user]/get_articles.js:9, src/routes/profile/@[user]/get_articles.js:19 |
| literal constant | src/lib/constants.js:2 | placeholder | https://static.productionready.io/images/smiley-cyrus.jpg | src/routes/article/[slug]/CommentInput.svelte:15 |
| framework configuration | svelte.config.js:6 | compilerOptions.runes | yes |  |
| framework configuration | svelte.config.js:9 | kit.adapter | @sveltejs/adapter-vercel |  |
| package manager configuration | .npmrc:1 | engine-strict | yes |  |
| package manager configuration | pnpm-workspace.yaml:1 | onlyBuiltDependencies | esbuild |  |
| framework configuration | src/app.html:24 | data-sveltekit-preload-data | hover |  |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | from_docs | configured_in | needs | in_daodan | surface | also_in | port | port_in | before | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | realworld.svelte.dev |  | . | pnpm, install | project | dichiarato | README.md:14 | pnpm install | Install JavaScript dependencies from pnpm-lock.yaml. | yes | package.json:26 | `{"files": [{"name": "package.json", "at": "package.json:1"}, {"name": "pnpm-lock.yaml", "at": "pnpm-lock.yaml:1"}], "tools": [{"name": "node 20", "at": ".nvmrc:1"}, {"name": "pnpm 10.20.0", "at": "package.json:26"}]}` | not measured |  |  |  |  |  |  |
| starts | realworld.svelte.dev | Web app | . | pnpm, run, dev | project | dichiarato | package.json:8 | "dev": "vite dev" | Start the SvelteKit Vite development server for the Conduit web app. |  |  | `{"services": [{"name": "RealWorld API", "at": "src/lib/api.js:3"}], "tools": [{"name": "node 20", "at": ".nvmrc:1"}, {"name": "pnpm 10.20.0", "at": "package.json:26"}]}` | not measured | web | README.md:15 |  |  | `[{"root": ".", "argv": ["pnpm", "install"], "declared_in": "README.md:14"}]` | Runs vite dev; listen port is not declared in any project file. Content pages (/, /article/[slug], /profile/@[user], /editor/[slug]) and all form actions except logout require network access to https://api.realworld.show/api. |
| builds | realworld.svelte.dev |  | . | pnpm, run, build | project | dichiarato | package.json:9 | "build": "vite build" | Build the SvelteKit production bundle with Vite and @sveltejs/adapter-vercel. |  |  | `{"tools": [{"name": "node 20", "at": ".nvmrc:1"}, {"name": "pnpm 10.20.0", "at": "package.json:26"}]}` | not measured |  | README.md:21 |  |  | `[{"root": ".", "argv": ["pnpm", "install"], "declared_in": "README.md:14"}]` |  |
| starts | realworld.svelte.dev | Web app | . | pnpm, run, preview | project | dichiarato | package.json:10 | "preview": "vite preview" | Serve the built SvelteKit application locally with Vite preview. |  |  | `{"services": [{"name": "RealWorld API", "at": "src/lib/api.js:3"}], "tools": [{"name": "node 20", "at": ".nvmrc:1"}, {"name": "pnpm 10.20.0", "at": "package.json:26"}]}` | not measured | web | README.md:22 |  |  | `[{"root": ".", "argv": ["pnpm", "install"], "declared_in": "README.md:14"}, {"root": ".", "argv": ["pnpm", "run", "build"], "declared_in": "package.json:9"}]` | Runs vite preview; listen port is not declared in any project file. |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | surface | env | port | port_in | before | rests_on | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | realworld.svelte.dev | Web app | . | pnpm, run, dev | proposal | proposto | Start the SvelteKit dev server with the Node.js inspector enabled for server-side debugging. | No debug command or launch configuration is declared; Node.js attaches its inspector to the Vite dev server when NODE_OPTIONS=--inspect is set. | web | `{"NODE_OPTIONS": "--inspect"}` |  |  | `[{"root": ".", "argv": ["pnpm", "install"], "declared_in": "README.md:14"}]` | package.json:8, package.json:24, .nvmrc:1 | not measured |

## 16. Environment variables and credentials

None.

## 17. Logins

| unit | interface | method | has | what | external | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | Sign in | form | <form use:enhance method="POST"> | Email and password form on /login verified by RealWorld API (POST /api/users/login); a user can register a new account on /register (POST /api/users). | RealWorld API | src/routes/login/+page.svelte:23 | src/routes/login/+page.server.js:14 | `{"from": "registration", "env": [], "at": "src/routes/register/+page.server.js:21"}` | Personal feed browsing, Article publication, Article editing, Article deletion, Comment creation, Comment deletion, Article favorite toggle, Author follow toggle, Account settings update, User sign-out, Fallback avatar loading |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Backend persistence, schema and JWT signing of RealWorld API | The backend runs externally at https://api.realworld.show/api (src/lib/api.js:3) and its source code is outside this repository. |
| Error handling on favorite toggling | src/routes/article/[slug]/+page.server.js:60 and :62 call api.post and api.del without await before redirecting, so API responses and errors are not observed by the action. |
| Pagination on user profile article lists | src/routes/profile/@[user]/+page.server.js:7 and favorites/+page.server.js:5 destructure page from get_articles, which returns pages (get_articles.js:19), and neither profile template renders Pagination.svelte. |
| Settings and edit-article form validation feedback | src/routes/settings/+page.server.js:29 returns fail(400, body.errors) while settings/+page.svelte:18 reads form?.errors, and src/routes/editor/[slug]/+page.server.js:31 throws error(400, result.errors) instead of returning fail(400, result). |
| Top-level documentation and repository configuration files | README.md, CHANGELOG.md, LICENSE, logo.png, .gitignore, .npmrc, .nvmrc, .prettierignore, .prettierrc, pnpm-lock.yaml and pnpm-workspace.yaml are documentation or tooling files owned by the root Conduit node rather than runtime components. |

### Of the graph

| what | class |
| --- | --- |
| SvelteKit derives page and form action routes from filenames under src/routes/ (+page.svelte, +page.server.js, +page.js, +layout.svelte, +layout.server.js, +error.svelte); no line of code writes the route path string | file_based_routing |
| Forms using relative action="?/name" (ArticleMeta.svelte:25, CommentInput.svelte:8, Comment.svelte:24, settings/+page.svelte:28, settings/+page.svelte:86) or omitted action (Editor.svelte:18, login/+page.svelte:23, register/+page.svelte:23) post to the current page route; Editor.svelte:18 resolves to POST /editor or POST /editor/[slug] depending on its host page | relative_form_action |
| All external API calls pass through src/lib/api.js::send; src/routes/+page.server.js:10,19 switches between articles/feed and articles dynamically from the tab query parameter, and src/routes/profile/@[user]/get_articles.js:10,12 switches the query key between author and favorited from its type parameter | dynamic_endpoint |
| src/routes/article/[slug]/+page.server.js:60 and :62 call api.post and api.del for toggleFavorite without await before redirecting, so API failures are not awaited or reported | unawaited_call |
| src/routes/article/[slug]/+page.server.js:65 redirects to request.headers.get('referer') ?? /article/${params.slug}, so the redirect destination during normal browsing comes from the HTTP referer header rather than a static route literal | address_from_value |
| src/routes/profile/@[user]/+page.server.js:7 and favorites/+page.server.js:5 destructure page from get_articles, which returns pages (get_articles.js:19); neither profile page renders Pagination.svelte | behaviour |
| src/routes/settings/+page.server.js:29 returns fail(400, body.errors) while settings/+page.svelte:18 reads form?.errors, and src/routes/editor/[slug]/+page.server.js:31 calls error(400, result.errors) instead of fail(400, result) | behaviour |
| src/routes/article/[slug]/+page.svelte:37 renders an empty article-actions container and line 40 passes errors={[]} to CommentContainer, which does not accept an errors prop | unused |
| src/routes/profile/+page.svelte is empty because src/routes/profile/+page.js:5 always redirects | empty_template |
| GET /profile (src/routes/profile/+page.js) has no link or caller in the project; UI links point directly to /profile/@{username} | orphan_route |
| Users, articles, comments, favorites, follows, tags and JWT signing live behind the external RealWorld API at https://api.realworld.show/api (src/lib/api.js:3) | behind_a_service |
| src/hooks.server.js:4 base64-decodes the jwt cookie with atob and JSON.parse without verifying a signature | behaviour |
| src/routes/+page.svelte:2 and src/routes/profile/@[user]/+layout.svelte:3 still import page from $app/stores while other components import page from $app/state | mixed_api |
| No environment variables are read by the application; the API base URL and fallback avatar URL are hardcoded literals | hardcoded_config |
| No test runner, test script or test files exist in the repository | no_tests |
| No file declares the listen port of vite dev or vite preview | port_not_declared |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| realworld.svelte.dev | No automated tests or test runner | package.json declares no test script or test dependency and the repository contains no test files. | no_tests |
| realworld.svelte.dev | No UI tests for Web app | No browser or end-to-end test framework or suite exists for the SvelteKit interface. | no_ui_tests |
| realworld.svelte.dev | Listen ports of pnpm run dev and pnpm run preview | Neither package.json nor vite.config.js sets a server or preview port; Vite's built-in defaults are not declared in the repository. | port_not_declared |
| realworld.svelte.dev | Declared formatting and linting scripts: lint (prettier --check ., package.json:11) and format (prettier --write ., package.json:12) | These package.json scripts check or apply code formatting rather than testing, starting, building, preparing or debugging. | other_kind |
| realworld.svelte.dev | Account for authenticated flows against RealWorld API | Sign-in and self-registration both call the external https://api.realworld.show/api service (src/lib/api.js:3); the repository contains no local backend, seed script or fixture account. | external_account_required |
