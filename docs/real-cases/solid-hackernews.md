# Solid Hacker News (`solid-hackernews`)

Written by `python tests/references/case_pages.py` from the references in `examples/solid-hackernews/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/solidjs/solid-hackernews |
| commit | 68add8ebaf1398baa9a072c7c62e6ac3ad02e665 |
| licence | MIT |
| why | Client-side SolidJS Hacker News SPA built with Rollup and Babel using pnpm, deployed as static assets behind a Cloudflare Workers edge script (wrangler.toml and @cloudflare/kv-asset-handler) and fetching from two external Hacker News APIs. |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 17 |
| flows | 8 |
| flow steps | 45 |
| modules | 1 |
| entry points | 37 |
| routes joined to callers | 18 |
| external calls | 4 |
| stores | 5 |
| declared commands | 6 |
| proposed commands | 0 |
| environment variables | 2 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Solid Hacker News | altro |  |  |  | Client-side SolidJS Hacker News web application bundled with Rollup and served through a Cloudflare Workers static asset edge script. | . | `[{"at": "README.md:1", "has": "Solid Hacker News"}, {"at": "package.json:2", "has": "\"name\": \"solid-hackernews\""}]` |  |  |  |  |  |  |
| Web app | applicazione |  | Solid Hacker News | Browser | The client-side SolidJS single-page application that displays Hacker News story feeds, story discussion threads, and user profiles. | src | `[{"at": "src/index.jsx:6", "has": "render("}, {"at": "rollup.config.js:18", "has": "<title>Solid - Hacker News</title>"}]` |  |  |  |  |  |  |
| Edge asset worker | servizio o API |  | Solid Hacker News | Cloudflare Workers | The Cloudflare Worker serving static assets from the public/ bucket and falling back to index.html for client-side SPA routes. | index.js, wrangler.toml | `[{"at": "index.js:3", "has": "addEventListener(\"fetch\""}, {"at": "wrangler.toml:4", "has": "main = \"index.js\""}]` | GET /*, HEAD /* |  |  |  |  |  |
| Build pipeline | altro |  | Solid Hacker News |  | The Rollup and Babel build setup that compiles SolidJS JSX into ESM chunks, replaces build-time constants, and generates public/index.html. | rollup.config.js, package.json, pnpm-lock.yaml | `[{"at": "rollup.config.js:33", "has": "input: \"src/index.jsx\""}, {"at": "package.json:9", "has": "rollup -c --environment production"}]` |  |  |  |  |  |  |
| Static bundle directory | filesystem |  | Solid Hacker News |  | The public/ folder holding tracked static assets (stylesheet, icons, web manifest, robots.txt) and build-generated ESM chunks and index.html. | public | `[{"at": "rollup.config.js:35", "has": "dir: \"public\""}, {"at": "wrangler.toml:8", "has": "bucket = \"./public\""}]` |  |  |  |  |  |  |
| Navigation bar | funzionalità |  | Web app | Browser | The persistent top header mounted around every route, linking to the five Hacker News story feeds and the Solid repository. | src/components/nav.jsx, src/routes.js | `[{"at": "src/components/nav.jsx:1", "has": "export default function Nav()"}, {"at": "src/routes.js:11", "has": "<Nav />"}]` |  |  |  |  |  |  |
| Stories feed | schermata |  | Web app | Browser | The paginated list of Hacker News stories for top, new, show, ask, and job feeds, with links to articles, discussions, and authors. | src/pages/[...stories].jsx, src/pages/[...stories].data.js, src/components/story.jsx | `[{"at": "src/pages/[...stories].jsx:5", "has": "export default function Stories(props)"}, {"at": "src/routes.js:27", "has": "path: \"/*stories\""}]` | GET /*stories |  |  |  |  |  |
| Story discussion | schermata |  | Web app | Browser | The detail screen for a single Hacker News item showing its title, external URL, score, author, and recursive collapsible comment tree. | src/pages/stories/[id].jsx, src/pages/stories/[id].data.js, src/components/comment.jsx | `[{"at": "src/pages/stories/[id].jsx:5", "has": "export default function Story(props)"}, {"at": "src/routes.js:22", "has": "path: \"/stories/:id\""}]` | GET /stories/:id |  |  |  |  |  |
| User profile | schermata |  | Web app | Browser | The user detail screen showing a Hacker News user's handle, creation timestamp, karma, about HTML, and links to Hacker News submissions and comments. | src/pages/users/[id].jsx, src/pages/users/[id].data.js | `[{"at": "src/pages/users/[id].jsx:4", "has": "export default function User(props)"}, {"at": "src/routes.js:17", "has": "path: \"/users/:id\""}]` | GET /users/:id |  |  |  |  |  |
| Hacker News API client | funzionalità |  | Web app |  | The browser fetch helper that routes user profile paths to the Hacker News Firebase API and story/item paths to node-hnapi. | src/lib/api.js | `[{"at": "src/lib/api.js:5", "has": "export default function fetchAPI(path)"}]` |  |  |  |  |  |  |
| Client router cache | entità |  | Web app | Browser | In-memory @solidjs/router cache storing fetched story lists, story detail trees, and user profiles under keys stories, story, and user. | store:router-cache/stories, store:router-cache/story, store:router-cache/user, src/pages/[...stories].data.js, src/pages/stories/[id].data.js, src/pages/users/[id].data.js | `[{"at": "src/pages/[...stories].data.js:12", "has": "export const getStories = cache("}, {"at": "src/pages/stories/[id].data.js:4", "has": "export const getStory = cache("}, {"at": "src/pages/users/[id].data.js:4", "has": "export const getUser = cache("}]` |  |  |  |  |  |  |
| Reader | attore | external |  |  | A person browsing Hacker News feeds, expanding or collapsing comments, and inspecting user profiles. |  | `[{"at": "src/components/nav.jsx:5", "has": "<a href=\"/\">"}]` |  | src/components/nav.jsx:5, src/pages/[...stories].jsx:20 |  |  |  |  |
| Developer | attore | external |  |  | The developer who installs packages, runs the local server and watcher, builds production assets, and deploys with Wrangler. |  | `[{"at": "package.json:8", "has": "\"start\":"}]` |  | package.json:8, README.md:10 |  |  |  |  |
| Browser | dispositivo | external |  |  | The web browser that loads the ESM bundle, executes the SolidJS SPA, holds the router cache in memory, and calls the Hacker News APIs. |  | `[{"at": "src/index.jsx:12", "has": "document.body"}, {"at": "rollup.config.js:20", "has": "width=device-width"}]` |  | rollup.config.js:20, src/index.jsx:12 |  |  |  |  |
| Cloudflare Workers | servizio o API | external |  |  | The Cloudflare Workers edge runtime and Workers Sites KV namespace hosting index.js and the static files from public/. |  | `[{"at": "wrangler.toml:1", "has": "name = \"hackernews-csr\""}, {"at": "index.js:1", "has": "@cloudflare/kv-asset-handler"}]` |  | wrangler.toml:1, index.js:1, package.json:34, package.json:45 | cloudflare.workers | provider | edge hosting and static asset KV storage | Wrangler deployment and Workers Sites KV asset lookup |
| node-hnapi | servizio o API | external |  |  | The unofficial Hacker News JSON API at node-hnapi.herokuapp.com serving paginated story lists and nested item comment trees. |  | `[{"at": "src/lib/api.js:1", "has": "https://node-hnapi.herokuapp.com/"}]` |  | src/lib/api.js:1, src/pages/[...stories].data.js:13, src/pages/stories/[id].data.js:4 |  | piattaforma di integrazione | source of Hacker News story feeds and nested comment trees | client-side HTTPS GET requests returning JSON |
| Hacker News Firebase API | servizio o API | external |  |  | The official Hacker News v0 REST API at hacker-news.firebaseio.com serving user records (id, created, karma, about). |  | `[{"at": "src/lib/api.js:3", "has": "https://hacker-news.firebaseio.com/v0/"}]` |  | src/lib/api.js:3, src/pages/users/[id].data.js:4 |  | piattaforma di integrazione | source of Hacker News user profiles | client-side HTTPS GET requests returning JSON |

## 4. Flows

### Story feed browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Navigation bar, Stories feed, Client router cache, Hacker News API client, node-hnapi |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Navigation bar | HN, New, Show, Ask, and Jobs links |
| rotta | Stories feed | GET /*stories (defaulting to top feed, page 1) and prev/more pagination links |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Client router cache | story list cached in memory under key stories |
| shown value | Stories feed | paginated list of Hacker News stories rendered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Navigation bar | click on a feed tab (HN, New, Show, Ask, or Jobs) | attiva | src/components/nav.jsx:5 | <a href="/"> |
| 2 | Navigation bar | Stories feed | client navigation to feed route /*stories | chiama | src/routes.js:27 | path: "/*stories" |
| 3 | Reader | Stories feed | click on previous or next page link | attiva | src/pages/[...stories].jsx:33 | aria-label="Next Page" |
| 4 | Stories feed | Client router cache | feed type and page number lookup | chiama | src/pages/[...stories].jsx:8 | getStories(type(), page()) |
| 5 | Client router cache | Hacker News API client | mapped feed endpoint and page query string | chiama | src/pages/[...stories].data.js:13 | fetchAPI(`${mapStories[type]}?page=${page}`) |
| 6 | Hacker News API client | node-hnapi | HTTPS GET request for paginated story feed | chiama | src/lib/api.js:1 | https://node-hnapi.herokuapp.com/ |
| 7 | node-hnapi | Client router cache | JSON array of story summaries | trasferisce | src/lib/api.js:8 | fetch(url).then((r) => r.json()) |
| 8 | Client router cache | Stories feed | cached story list | legge | src/pages/[...stories].jsx:8 | createAsync(() => getStories |
| 9 | Stories feed | Reader | rendered story list with points, domains, authors, and comment counts | trasferisce | src/pages/[...stories].jsx:41 | <Story story={story} /> |

### Story discussion reading

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Stories feed, Story discussion, Client router cache, Hacker News API client, node-hnapi |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Stories feed | comments, discuss, or job time_ago link on a story item |
| rotta | Story discussion | GET /stories/:id |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Client router cache | story detail cached in memory under key story |
| shown value | Story discussion | story header and nested comment threads rendered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Stories feed | click on a story comments, discuss, or job timestamp link | attiva | src/components/story.jsx:24 | /stories/${props.story.id} |
| 2 | Stories feed | Story discussion | client navigation to /stories/:id | chiama | src/routes.js:22 | path: "/stories/:id" |
| 3 | Story discussion | Client router cache | story item id lookup | chiama | src/pages/stories/[id].jsx:6 | getStory(props.params.id) |
| 4 | Client router cache | Hacker News API client | item/{id} path | chiama | src/pages/stories/[id].data.js:4 | fetchAPI(`item/${id}`) |
| 5 | Hacker News API client | node-hnapi | HTTPS GET request for story detail and comment tree | chiama | src/lib/api.js:1 | https://node-hnapi.herokuapp.com/ |
| 6 | node-hnapi | Client router cache | JSON story record with nested comments array | trasferisce | src/lib/api.js:8 | fetch(url).then((r) => r.json()) |
| 7 | Client router cache | Story discussion | cached story detail and comments | legge | src/pages/stories/[id].jsx:6 | createAsync(() => getStory |
| 8 | Story discussion | Reader | story header and recursive comment threads | trasferisce | src/pages/stories/[id].jsx:32 | <Comment comment={comment} /> |

### Comment thread collapsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Story discussion |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Story discussion | comment collapse and expand toggle link |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Story discussion | child comments shown or hidden with reply count |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Story discussion | click on [-] or [+] toggle control on a comment with replies | attiva | src/components/comment.jsx:16 | onClick={() => setOpen(!open())} |
| 2 | Story discussion | Reader | expanded child comment list or collapsed reply count | trasferisce | src/components/comment.jsx:17 | collapsed |

### User profile viewing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Stories feed, Story discussion, User profile, Client router cache, Hacker News API client, Hacker News Firebase API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Stories feed | author link on a story row |
| controllo dell'interfaccia | Story discussion | author link on a story header or comment |
| rotta | User profile | GET /users/:id |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Client router cache | user profile cached in memory under key user |
| shown value | User profile | user profile details or User not found heading rendered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Stories feed | click on a story author link | attiva | src/components/story.jsx:22 | /users/${props.story.user} |
| 2 | Stories feed | User profile | client navigation to /users/:id | chiama | src/routes.js:17 | path: "/users/:id" |
| 3 | Reader | Story discussion | click on a story header or comment author link | attiva | src/components/comment.jsx:10 | /users/${props.comment.user} |
| 4 | Story discussion | User profile | client navigation to /users/:id | chiama | src/pages/stories/[id].jsx:21 | /users/${story().user} |
| 5 | User profile | Client router cache | username lookup | chiama | src/pages/users/[id].jsx:5 | getUser(props.params.id) |
| 6 | Client router cache | Hacker News API client | user/{id} path | chiama | src/pages/users/[id].data.js:4 | fetchAPI(`user/${id}`) |
| 7 | Hacker News API client | Hacker News Firebase API | HTTPS GET request for v0/user/{id}.json | chiama | src/lib/api.js:3 | https://hacker-news.firebaseio.com/v0/ |
| 8 | Hacker News Firebase API | Client router cache | JSON user profile record (id, created, karma, about) | trasferisce | src/lib/api.js:8 | fetch(url).then((r) => r.json()) |
| 9 | Client router cache | User profile | cached user profile record | legge | src/pages/users/[id].jsx:5 | createAsync(() => getUser |
| 10 | User profile | Reader | user id, created timestamp, karma, about HTML, and external Hacker News links | trasferisce | src/pages/users/[id].jsx:10 | User : {user().id} |

### Dual-API request routing

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | Client router cache, Hacker News API client, node-hnapi, Hacker News Firebase API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Client router cache | route loader invocation of getStories, getStory, or getUser |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Client router cache | fetched JSON response stored in the @solidjs/router cache |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Client router cache | Hacker News API client | resource path (feed query, item/{id}, or user/{id}) | chiama | src/lib/api.js:5 | export default function fetchAPI(path) |
| 2 | Hacker News API client | Hacker News Firebase API | HTTPS GET when path starts with user | chiama | src/lib/api.js:6 | path.startsWith("user") |
| 3 | Hacker News API client | node-hnapi | HTTPS GET for story lists and item detail requests | chiama | src/lib/api.js:1 | https://node-hnapi.herokuapp.com/ |
| 4 | Hacker News Firebase API | Client router cache | parsed JSON user payload | trasferisce | src/lib/api.js:8 | fetch(url).then((r) => r.json()) |
| 5 | node-hnapi | Client router cache | parsed JSON stories array or item payload | trasferisce | src/lib/api.js:8 | fetch(url).then((r) => r.json()) |

### SPA delivery at the edge

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Browser, Cloudflare Workers, Edge asset worker, Static bundle directory, Web app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Edge asset worker | Cloudflare Workers fetch event for GET /* or HEAD /* |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Web app | SolidJS Router mounted into document.body in the browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Cloudflare Workers | HTTP GET or HEAD request for a page path or static asset | chiama | wrangler.toml:1 | name = "hackernews-csr" |
| 2 | Cloudflare Workers | Edge asset worker | fetch event | attiva | index.js:3 | addEventListener("fetch" |
| 3 | Static bundle directory | Edge asset worker | static asset or index.html SPA fallback from Workers Sites KV | legge | index.js:8 | getAssetFromKV(event, { mapRequestToAsset: serveSinglePageApp }) |
| 4 | Edge asset worker | Browser | HTML shell, ESM JavaScript chunks, CSS, icons, and web manifest | trasferisce | index.js:4 | event.respondWith(handleEvent(event)) |
| 5 | Browser | Web app | ESM entry module load and SolidJS mount into document.body | attiva | src/index.jsx:6 | render( |

### Production bundle build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Build pipeline, Web app, Static bundle directory |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Build pipeline | pnpm run build (rollup -c --environment production) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Static bundle directory | public/ refreshed with generated index.html and minified ESM bundles while preserving tracked static assets |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Build pipeline | build command (rollup -c --environment production) | attiva | package.json:9 | rollup -c --environment production |
| 2 | Web app | Build pipeline | SolidJS JSX and JS modules starting at src/index.jsx | legge | rollup.config.js:33 | input: "src/index.jsx" |
| 3 | Build pipeline | Static bundle directory | minified ESM chunks and generated public/index.html | scrive | rollup.config.js:35 | dir: "public" |

### Edge deployment to Cloudflare Workers

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Edge asset worker, Static bundle directory, Cloudflare Workers |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Edge asset worker | wrangler deploy (Wrangler CLI convention for wrangler.toml) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Cloudflare Workers | hackernews-csr worker script and public/ KV asset bucket deployed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Edge asset worker | Wrangler deploy command reading wrangler.toml | attiva | wrangler.toml:1 | name = "hackernews-csr" |
| 2 | Static bundle directory | Edge asset worker | static site bucket ./public selected by wrangler.toml | legge | wrangler.toml:8 | bucket = "./public" |
| 3 | Edge asset worker | Cloudflare Workers | worker entry index.js and ./public static site bucket published to workers.dev | trasferisce | wrangler.toml:4 | main = "index.js" |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | no |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| npm-package | . | package.json |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | build | test | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| solid-hackernews | module | app | web | yes | . | pnpm | package.json | pnpm-lock.yaml | javascript, css, json, toml, yaml, markdown |  | javascript, jsx, solidjs, solid-router, rollup, babel, terser, cloudflare-workers, wrangler, kv-asset-handler, serve, pnpm, prettier | `{"command": "serve public -l 3000 -s & rollup -w -c", "declared_in": "package.json:8", "port": 3000}` | `{"command": "rollup -c --environment production", "declared_in": "package.json:9"}` |  | Client-side SolidJS Hacker News reader built with Rollup and served as static assets by a Cloudflare Worker. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
|  | servizio o API | wrangler.toml:1, index.js:1, package.json:34, package.json:45 | cloudflare.workers | index.js::handleEvent |  |
| node-hnapi | servizio o API | src/lib/api.js:1 |  | src/lib/api.js::fetchAPI, src/pages/[...stories].data.js::getStories, src/pages/stories/[id].data.js::getStory | https://node-hnapi.herokuapp.com |
| Hacker News Firebase API | servizio o API | src/lib/api.js:3 |  | src/lib/api.js::fetchAPI, src/pages/users/[id].data.js::getUser | https://hacker-news.firebaseio.com/v0 |

## 9. Entry points

### route

| kind | module | method | path | literal | handler | at |
| --- | --- | --- | --- | --- | --- | --- |
| Cloudflare Workers fetch event handler serving static files and SPA index.html fallback | solid-hackernews | GET | /* | addEventListener("fetch" | index.js::handleEvent | index.js:3 |
| Cloudflare Workers fetch event handler for HEAD requests via @cloudflare/kv-asset-handler | solid-hackernews | HEAD | /* | getAssetFromKV | index.js::handleEvent | index.js:8 |
| client-side Solid Router route | solid-hackernews | GET | /users/:id |  | src/pages/users/[id].jsx::User | src/routes.js:17 |
| client-side Solid Router route | solid-hackernews | GET | /stories/:id |  | src/pages/stories/[id].jsx::Story | src/routes.js:22 |
| client-side Solid Router catch-all feed route (top, new, show, ask, job) | solid-hackernews | GET | /*stories | /*stories | src/pages/[...stories].jsx::Stories | src/routes.js:27 |

### page

| module | template | title | rendered_by | at | route | includes |
| --- | --- | --- | --- | --- | --- | --- |
| solid-hackernews | src/pages/[...stories].jsx | Solid - Hacker News | src/pages/[...stories].jsx::Stories | src/routes.js:28 | /*stories | src/components/nav.jsx, src/components/story.jsx |
| solid-hackernews | src/pages/stories/[id].jsx | Solid - Hacker News | src/pages/stories/[id].jsx::Story | src/routes.js:23 | /stories/:id | src/components/nav.jsx, src/components/comment.jsx |
| solid-hackernews | src/pages/users/[id].jsx | Solid - Hacker News | src/pages/users/[id].jsx::User | src/routes.js:18 | /users/:id | src/components/nav.jsx |

### partial

| kind | template | used_by |
| --- | --- | --- |
| persistent top navigation bar rendered by the root route layout | src/components/nav.jsx | src/routes.js:11 |
| story list item row component | src/components/story.jsx | src/pages/[...stories].jsx:41 |
| recursive collapsible comment component | src/components/comment.jsx | src/pages/stories/[id].jsx:32, src/components/comment.jsx:22 |

### loader

| module | symbol | at | route | cache_key |
| --- | --- | --- | --- | --- |
| solid-hackernews | src/pages/[...stories].data.js::getStories | src/pages/[...stories].data.js:12 | /*stories | stories |
| solid-hackernews | src/pages/stories/[id].data.js::getStory | src/pages/stories/[id].data.js:4 | /stories/:id | story |
| solid-hackernews | src/pages/users/[id].data.js::getUser | src/pages/users/[id].data.js:4 | /users/:id | user |

### action

| label | in | at | does |
| --- | --- | --- | --- |
| HN | src/components/nav.jsx | src/components/nav.jsx:5 | GET / (top stories feed) |
| New | src/components/nav.jsx | src/components/nav.jsx:8 | GET /new (newest stories feed) |
| Show | src/components/nav.jsx | src/components/nav.jsx:11 | GET /show (Show HN stories feed) |
| Ask | src/components/nav.jsx | src/components/nav.jsx:14 | GET /ask (Ask HN stories feed) |
| Jobs | src/components/nav.jsx | src/components/nav.jsx:17 | GET /job (HN jobs feed) |
| Built with Solid | src/components/nav.jsx | src/components/nav.jsx:20 | opens external URL http://github.com/solidjs/solid in a new tab |
| < prev | src/pages/[...stories].jsx | src/pages/[...stories].jsx:20 | GET /<type>?page=<page - 1> |
| more > | src/pages/[...stories].jsx | src/pages/[...stories].jsx:33 | GET /<type>?page=<page + 1> |
| {story.title} (external) | src/components/story.jsx | src/components/story.jsx:10 | opens external story URL in a new tab |
| {story.title} (internal fallback) | src/components/story.jsx | src/components/story.jsx:8 | GET /item/<id> (unmatched path caught by /*stories; story detail route is /stories/:id) |
| {story.time_ago} (job story) | src/components/story.jsx | src/components/story.jsx:20 | GET /stories/<id> |
| {story.user} | src/components/story.jsx | src/components/story.jsx:22 | GET /users/<user> |
| {comments_count} comments / discuss | src/components/story.jsx | src/components/story.jsx:24 | GET /stories/<id> |
| {story.title} | src/pages/stories/[id].jsx | src/pages/stories/[id].jsx:11 | opens external story URL in a new tab |
| {story.user} | src/pages/stories/[id].jsx | src/pages/stories/[id].jsx:21 | GET /users/<user> |
| {comment.user} | src/components/comment.jsx | src/components/comment.jsx:10 | GET /users/<user> |
| [-] / [+] N replies collapsed | src/components/comment.jsx | src/components/comment.jsx:16 | toggles open signal to collapse or expand child comments |
| submissions | src/pages/users/[id].jsx | src/pages/users/[id].jsx:23 | navigates to external URL https://news.ycombinator.com/submitted?id=<id> |
| comments | src/pages/users/[id].jsx | src/pages/users/[id].jsx:24 | navigates to external URL https://news.ycombinator.com/threads?id=<id> |

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| solid-hackernews | src/index.jsx | src/index.jsx:6 | client SPA entry point bundled by rollup.config.js:33 into public/ and loaded by generated public/index.html |
| solid-hackernews | index.js::handleEvent | index.js:3 | Cloudflare Workers fetch listener referenced by wrangler.toml:4 and package.json:5 |

### event

| module | what | symbol | at |
| --- | --- | --- | --- |
| solid-hackernews | Cloudflare Workers fetch event | index.js::handleEvent | index.js:3 |
| solid-hackernews | inactive service worker fetch and activate listeners (registration commented out in src/index.jsx:15-20) | public/sw.js | public/sw.js:1 |

## 10. Routes and their callers

| kind | module | method | path | caller | handler |
| --- | --- | --- | --- | --- | --- |
| navigation link to / (top stories) | solid-hackernews | GET | /*stories | src/components/nav.jsx:5 | src/pages/[...stories].jsx::Stories |
| navigation link to /new | solid-hackernews | GET | /*stories | src/components/nav.jsx:8 | src/pages/[...stories].jsx::Stories |
| navigation link to /show | solid-hackernews | GET | /*stories | src/components/nav.jsx:11 | src/pages/[...stories].jsx::Stories |
| navigation link to /ask | solid-hackernews | GET | /*stories | src/components/nav.jsx:14 | src/pages/[...stories].jsx::Stories |
| navigation link to /job | solid-hackernews | GET | /*stories | src/components/nav.jsx:17 | src/pages/[...stories].jsx::Stories |
| previous page pagination link | solid-hackernews | GET | /*stories | src/pages/[...stories].jsx:20 | src/pages/[...stories].jsx::Stories |
| next page pagination link | solid-hackernews | GET | /*stories | src/pages/[...stories].jsx:33 | src/pages/[...stories].jsx::Stories |
| unmatched /item/<id> fallback link caught by /*stories | solid-hackernews | GET | /*stories | src/components/story.jsx:8 | src/pages/[...stories].jsx::Stories |
| job story timestamp link | solid-hackernews | GET | /stories/:id | src/components/story.jsx:20 | src/pages/stories/[id].jsx::Story |
| story comments or discuss link | solid-hackernews | GET | /stories/:id | src/components/story.jsx:24 | src/pages/stories/[id].jsx::Story |
| story author link | solid-hackernews | GET | /users/:id | src/components/story.jsx:22 | src/pages/users/[id].jsx::User |
| story detail author link | solid-hackernews | GET | /users/:id | src/pages/stories/[id].jsx:21 | src/pages/users/[id].jsx::User |
| comment author link | solid-hackernews | GET | /users/:id | src/components/comment.jsx:10 | src/pages/users/[id].jsx::User |
| stylesheet link /index.css in generated index.html | solid-hackernews | GET | /* | rollup.config.js:22 | index.js::handleEvent |
| favicon link /favicon.ico in generated index.html | solid-hackernews | GET | /* | rollup.config.js:23 | index.js::handleEvent |
| web manifest link /manifest.webmanifest in generated index.html | solid-hackernews | GET | /* | rollup.config.js:24 | index.js::handleEvent |
| modulepreload link for the stories chunk in generated index.html | solid-hackernews | GET | /* | rollup.config.js:25 | index.js::handleEvent |
| entry module script tag in generated index.html | solid-hackernews | GET | /* | rollup.config.js:27 | index.js::handleEvent |

## 11. Calls to external services

| method | path | to | what | caller | used_by |
| --- | --- | --- | --- | --- | --- |
| GET | /{news\|newest\|show\|ask\|jobs}?page={page} | node-hnapi | fetches a paginated list of Hacker News stories | src/lib/api.js:8 | src/pages/[...stories].data.js:13 |
| GET | /item/{id} | node-hnapi | fetches a single story and its nested comment tree | src/lib/api.js:8 | src/pages/stories/[id].data.js:4 |
| GET | /v0/user/{id}.json | Hacker News Firebase API | fetches a Hacker News user profile record | src/lib/api.js:8 | src/pages/users/[id].data.js:4 |
|  |  | cloudflare.workers | reads static site assets or index.html SPA fallback from Cloudflare Workers Sites KV via @cloudflare/kv-asset-handler | index.js:8 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| router-cache/stories | in-memory @solidjs/router cache | src/pages/[...stories].data.js:12 | entità | src/pages/[...stories].data.js::getStories | src/pages/[...stories].jsx::Stories |
| router-cache/story | in-memory @solidjs/router cache | src/pages/stories/[id].data.js:4 | entità | src/pages/stories/[id].data.js::getStory | src/pages/stories/[id].jsx::Story |
| router-cache/user | in-memory @solidjs/router cache | src/pages/users/[id].data.js:4 | entità | src/pages/users/[id].data.js::getUser | src/pages/users/[id].jsx::User |
| files/public | static asset and Rollup build output directory (also uploaded as Cloudflare Workers Sites KV bucket) | rollup.config.js:35, wrangler.toml:8 | filesystem | rollup.config.js | index.js::handleEvent, package.json:8, package.json:10 |
| cache-storage/solid-hn | browser Cache Storage bucket defined in inactive service worker public/sw.js (registration commented out in src/index.jsx:15-20) | public/sw.js:1 | entità | public/sw.js | public/sw.js |

## 13. Configuration

| kind | declared_in | key | reads | note | value |
| --- | --- | --- | --- | --- | --- |
| environment variable set by Rollup --environment production | package.json:9 | production | rollup.config.js:53, rollup.config.js:75 | when unset, aliases solid-js to solid-js/dist/dev.js; when set, enables Terser minification |  |
| build-time replaced constant always substituted with empty string by @rollup/plugin-replace | rollup.config.js:11, rollup.config.js:64 | PUBLIC_URL | src/index.jsx:8 |  |  |
| Cloudflare Workers service name in wrangler.toml | wrangler.toml:1 | name |  |  | hackernews-csr |
| Cloudflare Workers entry script in wrangler.toml | wrangler.toml:4 | main |  |  | index.js |
| Cloudflare Workers runtime compatibility date | wrangler.toml:5 | compatibility_date |  |  | 2023-12-08 |
| Cloudflare Workers Sites static asset bucket | wrangler.toml:8 | site.bucket |  |  | ./public |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | needs | note | in_daodan | configured_in | before | shell | port | port_in | surface | also_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | solid-hackernews |  |  | . | pnpm, install | convention | dichiarato | pnpm-lock.yaml:1 | lockfileVersion: '6.0' | Installs the JavaScript dependencies locked in pnpm-lock.yaml. | `{"files": [{"name": "package.json", "at": "package.json:1"}, {"name": "pnpm-lock.yaml", "at": "pnpm-lock.yaml:1"}], "tools": [{"name": "pnpm", "at": "pnpm-lock.yaml:1"}]}` | README.md:10 mentions npm install, while the repository commits pnpm-lock.yaml. | not measured |  |  |  |  |  |  |  |
| builds | solid-hackernews |  |  | . | rollup, -c, --environment, production | project | dichiarato | package.json:9 | rollup -c --environment production | Builds the minified production ESM bundle and generates public/index.html. | `{"env": [{"name": "production", "at": "rollup.config.js:53"}], "files": [{"name": "rollup.config.js", "at": "rollup.config.js:1"}], "commands": [{"name": "pnpm install", "at": "pnpm-lock.yaml:1"}]}` | Declared as the build script in package.json (run via pnpm run build); Rollup's --environment production flag sets process.env.production. | not measured | rollup.config.js:31 | `[{"root": ".", "argv": ["pnpm", "install"], "declared_in": "pnpm-lock.yaml:1"}]` |  |  |  |  |  |
| builds | solid-hackernews |  | package.json | . | rollup, -w, -c | project | dichiarato | package.json:8 | rollup -w -c | Builds the development ESM bundle and public/index.html in watch mode. | `{"files": [{"name": "rollup.config.js", "at": "rollup.config.js:1"}], "commands": [{"name": "pnpm install", "at": "pnpm-lock.yaml:1"}]}` | Second half of the start script in package.json:8; runs without --environment production, enabling the solid-js dev alias and skipping Terser. | not measured | rollup.config.js:31 | `[{"root": ".", "argv": ["pnpm", "install"], "declared_in": "pnpm-lock.yaml:1"}]` |  |  |  |  |  |
| starts | solid-hackernews | Web app |  | . | serve, public, -l, 3000, -s, &, rollup, -w, -c | project | dichiarato | package.json:8 | serve public -l 3000 -s & rollup -w -c | Serves public/ on port 3000 with SPA fallback while watching and rebuilding the SolidJS bundle with Rollup. | `{"commands": [{"name": "pnpm install", "at": "pnpm-lock.yaml:1"}]}` | Declared as the start script in package.json (run via pnpm start). Uses POSIX backgrounding (&). README.md:12 says http://localhost:5000/ while package.json:8 binds -l 3000. | not measured | rollup.config.js:31 | `[{"root": ".", "argv": ["pnpm", "install"], "declared_in": "pnpm-lock.yaml:1"}]` | yes | 3000 | package.json:8 | web |  |
| starts | solid-hackernews | Web app |  | . | serve, public, -l, 3000, -s | project | dichiarato | package.json:10 | serve public -l 3000 -s | Serves the built static SPA files from public/ on port 3000 with single-page fallback. | `{"commands": [{"name": "rollup -c --environment production", "at": "package.json:9"}]}` | Declared as the serve script in package.json (run via pnpm run serve). Requires a prior Rollup build to generate public/index.html and JS chunks. | not measured |  | `[{"root": ".", "argv": ["pnpm", "install"], "declared_in": "pnpm-lock.yaml:1"}, {"root": ".", "argv": ["rollup", "-c", "--environment", "production"], "declared_in": "package.json:9"}]` |  | 3000 | package.json:10 | web | package.json:8 |
| starts | solid-hackernews | Web app |  | . | wrangler, dev | convention | dichiarato | wrangler.toml:1 | name = "hackernews-csr" | Runs the Cloudflare Worker (index.js) and its public/ static site bucket locally with Wrangler. | `{"files": [{"name": "wrangler.toml", "at": "wrangler.toml:1"}, {"name": "index.js", "at": "wrangler.toml:4"}], "tools": [{"name": "wrangler", "at": "package.json:45"}], "commands": [{"name": "rollup -c --environment production", "at": "package.json:9"}]}` | Wrangler CLI convention for a project declaring wrangler.toml and wrangler in package.json:45; no port is declared in wrangler.toml. | not measured | wrangler.toml:4 | `[{"root": ".", "argv": ["pnpm", "install"], "declared_in": "pnpm-lock.yaml:1"}, {"root": ".", "argv": ["rollup", "-c", "--environment", "production"], "declared_in": "package.json:9"}]` |  |  |  | web |  |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| production | Set by Rollup --environment production to disable the solid-js dev alias and enable Terser minification. | no | solid-hackernews | builds, starts | rollup.config.js:53, rollup.config.js:75 | no | production Terser minification and disabling solid-js dev build alias |  | `[{"where": "script", "at": "package.json:9", "how": "literal"}]` |
| PUBLIC_URL | Router base URL referenced as process.env.PUBLIC_URL in src/index.jsx:8 and unconditionally replaced at build time with the empty string literal from rollup.config.js:11. | no | solid-hackernews | builds, starts | src/index.jsx:8 | no |  | rollup.config.js:11 | `[{"where": "script", "at": "rollup.config.js:64", "how": "literal"}]` |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| worker/script.js has no runtime node of its own. | It is a stale pre-bundled webpack worker artifact from an older Wrangler v1 setup; wrangler.toml:4 now sets main = 'index.js'. |
| public/404.html is not part of any active flow. | It is a vendored rafgraph/spa-github-pages redirect script left over from GitHub Pages hosting; Cloudflare Workers uses serveSinglePageApp (index.js:8) and local serve uses -s (package.json:8). |
| public/sw.js and its Cache Storage bucket 'solid-hn' are not part of any active flow. | Service worker registration is commented out in src/index.jsx:15-20 and Workbox generation is commented out in rollup.config.js:71-74. |
| Outbound hyperlinks (story article URLs, news.ycombinator.com/submitted and threads in src/pages/users/[id].jsx:23-24, and github.com/solidjs/solid in src/components/nav.jsx:20) are not external service nodes. | They are browser navigation links leaving the application rather than API or runtime dependencies. |
| Internal self-post title links in src/components/story.jsx:8 do not reach Story discussion. | src/components/story.jsx:8 links to /item/${props.story.id}, which is not registered in src/routes.js (the story route is /stories/:id) and instead falls into the /*stories catch-all. |
| README.md, .gitignore, and .prettierrc have no node of their own. | Documentation and repository/formatter configuration files. |
| The npm package registry is not modeled as an external node. | pnpm-lock.yaml uses default npm registry resolution and no custom registry URL is declared in the repository. |

### Of the graph

| what | class |
| --- | --- |
| src/components/story.jsx:8 links self-posts (stories without an external URL or starting with item?id=) to /item/${props.story.id}, which is not declared in src/routes.js (the story detail route is /stories/:id) and falls into the /*stories catch-all | note |
| src/lib/api.js:6 dispatches between hacker-news.firebaseio.com and node-hnapi.herokuapp.com dynamically via path.startsWith('user') and template literals | dynamic_url |
| public/sw.js registers fetch and activate handlers for Cache Storage 'solid-hn', but registration is commented out in src/index.jsx:15-20 and Workbox generation is commented out in rollup.config.js:71-74 | no_caller_in_repository |
| public/404.html is a vendored GitHub Pages SPA redirect script and worker/script.js is a stale pre-bundled webpack worker from an older Wrangler v1 setup; neither is called by index.js or wrangler.toml | no_caller_in_repository |
| public/manifest.webmanifest:16 declares start_url '/solid-hackernews/', whereas rollup.config.js:11 sets publicPath to '' and wrangler.toml serves the SPA at the root | note |
| rollup.config.js:8-9 imports url and requires ./package.json without using them, and public/index.html is generated only during Rollup builds (ignored by .gitignore:1) | note |
| package.json:11 sets the test script to the literal string 'test' with no test runner or test files in the repository | note |
| rendering real story feeds, discussions, and user profiles requires outbound HTTPS access to node-hnapi.herokuapp.com and hacker-news.firebaseio.com | needs_live_service |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| solid-hackernews | the package has no test files or test runner | package.json:11 sets "test": "test" (a placeholder pointing at the POSIX test builtin) and no test suite exists in the repository | no_tests |
| solid-hackernews | Web app has no browser or UI tests | no end-to-end or component test files exist in the checkout | no_ui_tests |
| solid-hackernews | no debug command is declared or proposed | no debugger configuration exists, and application logic executes in the browser or Cloudflare Workers edge runtime rather than a Node.js application server | no_debug |
|  | the system has no login or authentication | Solid Hacker News is a read-only public Hacker News viewer with no user accounts or credentials | no_login |
| solid-hackernews | listening port of wrangler dev | wrangler.toml sets no [dev] port, so Wrangler falls back to its own default | port_not_declared |
| solid-hackernews | wrangler deploy (Cloudflare Workers release command implied by wrangler.toml and package.json:45) | deployment/release is outside the five command kinds | other_kind |
| solid-hackernews | deploying to Cloudflare Workers with wrangler deploy | publishing hackernews-csr (wrangler.toml:1) requires authenticating with a Cloudflare account outside the repository; local serve/rollup and wrangler dev do not | external_account_required |
| solid-hackernews | discrepancy between README.md and package.json/pnpm-lock.yaml | README.md:10-12 documents npm install and http://localhost:5000/, whereas the checkout commits pnpm-lock.yaml and package.json:8-10 passes -l 3000 to serve | not_established |
