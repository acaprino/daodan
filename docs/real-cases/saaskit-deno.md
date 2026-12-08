# Deno SaaSKit (`saaskit-deno`)

Written by `python tests/references/case_pages.py` from the references in `examples/saaskit-deno/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/denoland/saaskit |
| commit | bc8043e85a1e8ba8d097ce21af3b7b49e7dfc5ad |
| licence | MIT |
| why | Deno, Fresh, Preact, and Tailwind CSS SaaS web application template (Deno Hunt) backed by Deno KV, GitHub OAuth, and optional Stripe billing, run locally via deno task start. |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 49 |
| flows | 25 |
| flow steps | 123 |
| modules | 1 |
| entry points | 141 |
| routes joined to callers | 50 |
| external calls | 16 |
| stores | 11 |
| declared commands | 16 |
| proposed commands | 1 |
| environment variables | 8 |
| of which secret | 3 |
| logins | 2 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Deno SaaSKit | altro |  |  |  | Open-source Deno SaaS web application template (Deno Hunt) combining a Fresh/Preact web app, Deno KV database, CLI maintenance tasks, test suite, container setup, and GitHub workflows. | . | `[{"at": "README.md:3", "has": "# Deno SaaSKit"}, {"at": "deno.json:10", "has": "\"start\":"}]` |  |  |  |  |  |  |
| Web app | applicazione |  | Deno SaaSKit | Browser, Deno Deploy | The Fresh web application serving SSR HTML pages, interactive Preact islands, JSON REST API endpoints, GitHub OAuth session flows, optional Stripe billing, and an Atom feed. | main.ts, dev.ts, fresh.config.ts, fresh.gen.ts, tailwind.config.ts, routes, islands, components, plugins, middlewares, static, posts, utils/constants.ts, utils/display.ts, utils/github.ts, utils/http.ts, utils/posts.ts, utils/stripe.ts | `[{"at": "main.ts:21", "has": "await start(manifest, config);"}, {"at": "fresh.config.ts:10", "has": "export default {"}]` |  |  |  |  |  |  |
| Deno KV database | database |  | Deno SaaSKit | Deno Deploy | Deno KV key-value database storing items, users, sessions, and votes locally, in memory during tests, or via KV Connect / Deno Deploy. | utils/db.ts | `[{"at": "utils/db.ts:15", "has": "export const kv = await Deno.openKv(path);"}, {"at": "deno.json:44", "has": "\"kv\""}]` |  |  |  |  |  |  |
| Operational tasks | altro |  | Deno SaaSKit |  | CLI maintenance scripts executed with deno task for Stripe product setup, Deno KV seeding/dump/restore/reset/migration, and license header checks. | tasks | `[{"at": "deno.json:4", "has": "tasks/init_stripe.ts"}, {"at": "deno.json:7", "has": "tasks/db_seed.ts"}]` |  |  |  |  |  |  |
| Test suite | altro |  | Deno SaaSKit |  | Unit tests for utility modules and in-process Fresh HTTP end-to-end tests running against an in-memory Deno KV database with mocked GitHub and Stripe responses. | e2e_test.ts, utils/db_test.ts, utils/display_test.ts, utils/github_test.ts, utils/http_test.ts, utils/posts_test.ts, utils/stripe_test.ts | `[{"at": "deno.json:11", "has": "DENO_KV_PATH=:memory: deno test"}, {"at": "e2e_test.ts:48", "has": "const handler = await createHandler(manifest, options);"}]` |  |  |  |  |  |  |
| Container image | altro |  | Deno SaaSKit |  | Docker image and Compose configuration for building and running the Fresh server on port 8000. | Dockerfile, docker-compose.yml, .dockerignore | `[{"at": "Dockerfile:1", "has": "FROM denoland/deno"}, {"at": "docker-compose.yml:16", "has": "\"8000:8000\""}]` |  |  |  |  |  |  |
| Repository automation | altro |  | Deno SaaSKit |  | GitHub Actions workflows for CI and Deno Deploy releases, Codecov settings, Dependabot config, and issue templates. | .github | `[{"at": ".github/workflows/ci.yml:1", "has": "name: CI"}, {"at": ".github/workflows/deploy.yml:1", "has": "name: Deploy"}]` |  |  |  |  |  |  |
| Home page | schermata |  | Web app | Browser | Main page displaying the paginated Deno Hunt project feed with upvote controls, global header and footer navigation, and redirect to /welcome if GitHub OAuth is unconfigured. | routes/index.tsx, islands/ItemsList.tsx, routes/_app.tsx, components/Header.tsx, components/Footer.tsx, components/Head.tsx, components/Meta.tsx, components/GitHubAvatarImg.tsx, utils/constants.ts, utils/display.ts | `[{"at": "routes/index.tsx:15", "has": "const endpoint = \"/api/items\";"}, {"at": "islands/ItemsList.tsx:130", "has": "export default function ItemsList"}]` | GET / |  |  |  |  |  |
| Welcome page | schermata |  | Web app | Browser | Onboarding screen showing GitHub OAuth setup instructions when GITHUB_CLIENT_ID and GITHUB_CLIENT_SECRET are not configured. | routes/welcome.tsx | `[{"at": "routes/welcome.tsx:9", "has": "Welcome to SaaSKit!"}, {"at": "routes/welcome.tsx:53", "has": "!isGitHubSetup()"}]` | GET /welcome |  |  |  |  |  |
| Submit page | schermata |  | Web app | Browser | Project submission screen and POST form handler validating title and URL and creating a new Item for signed-in users. | routes/submit.tsx | `[{"at": "routes/submit.tsx:20", "has": "async POST(req, ctx) {"}, {"at": "routes/submit.tsx:53", "has": "Share your project"}]` | GET /submit, POST /submit |  |  |  |  |  |
| User profile page | schermata |  | Web app | Browser | Public profile screen showing a user's GitHub avatar, premium badge, GitHub profile link, and paginated list of submitted projects. | routes/users/[login].tsx, components/PremiumBadge.tsx | `[{"at": "routes/users/[login].tsx:42", "has": "const user = await getUser(login);"}, {"at": "routes/users/[login].tsx:46", "has": "/api/users/${login}/items"}]` | GET /users/:login |  |  |  |  |  |
| Account page | schermata |  | Web app | Browser | Signed-in user account page showing avatar, username, profile link, Free or Premium subscription status, Upgrade/Manage link, and Sign out button. | routes/account/index.tsx | `[{"at": "routes/account/index.tsx:15", "has": "<Head title=\"Account\""}, {"at": "routes/account/index.tsx:60", "has": "href=\"/signout?success_url=/\""}]` | GET /account |  |  |  |  |  |
| Pricing page | schermata |  | Web app | Browser | Subscription plans screen displaying Free, Stripe-backed Premium, and Enterprise tiers when Stripe is enabled. | routes/pricing.tsx | `[{"at": "routes/pricing.tsx:166", "has": "stripe.products.list"}, {"at": "routes/pricing.tsx:182", "has": ">Pricing</h1>"}]` | GET /pricing |  |  |  |  |  |
| Dashboard stats page | schermata |  | Web app | Browser | Signed-in analytics dashboard tab rendering a client-side multi-series line chart with randomized sample metrics and Fresh Partial tab navigation. | routes/dashboard/index.tsx, routes/dashboard/stats.tsx, islands/Chart.tsx, components/TabsBar.tsx | `[{"at": "routes/dashboard/index.tsx:7", "has": "redirect(\"/dashboard/stats\")"}, {"at": "routes/dashboard/stats.tsx:47", "has": "<Head title=\"Dashboard\""}]` | GET /dashboard, GET /dashboard/stats |  |  |  |  |  |
| Dashboard users page | schermata |  | Web app | Browser | Signed-in users directory tab rendering a paginated table fetched from /api/users with subscription badges and randomized sample revenue figures. | routes/dashboard/users.tsx, islands/UsersTable.tsx, components/TabsBar.tsx | `[{"at": "routes/dashboard/users.tsx:9", "has": "const endpoint = \"/api/users\";"}, {"at": "islands/UsersTable.tsx:45", "has": "export default function UsersTable"}]` | GET /dashboard/users |  |  |  |  |  |
| Blog pages | schermata |  | Web app | Browser | Blog index and article screens reading Markdown posts from disk, rendering GitHub Flavored Markdown, and displaying social share links. | routes/blog/index.tsx, routes/blog/[slug].tsx, components/Share.tsx, utils/posts.ts | `[{"at": "routes/blog/index.tsx:32", "has": "const posts = await getPosts();"}, {"at": "routes/blog/[slug].tsx:9", "has": "const post = await getPost(ctx.params.slug);"}]` | GET /blog, GET /blog/:slug |  |  |  |  |  |
| Error pages | schermata |  | Web app | Browser | Custom Fresh 404 Not Found and 500 Server Error HTML pages linking back to the home page. | routes/_404.tsx, routes/_500.tsx | `[{"at": "routes/_404.tsx:6", "has": "Page not found"}, {"at": "routes/_500.tsx:7", "has": "Server error"}]` |  |  |  |  |  |  |
| Fresh server | servizio o API |  | Web app |  | Fresh runtime bootstrap, manifest loader, Tailwind plugin, GA4 analytics plugin, HTTP security headers middleware, and error-handling middleware. | main.ts, dev.ts, fresh.config.ts, fresh.gen.ts, tailwind.config.ts, plugins/error_handling.ts, plugins/security_headers.ts, middlewares/security_headers.ts | `[{"at": "main.ts:21", "has": "await start(manifest, config);"}, {"at": "plugins/error_handling.ts:26", "has": "name: \"error-handling\","}, {"at": "middlewares/security_headers.ts:16", "has": "\"Strict-Transport-Security\","}]` |  |  |  |  |  |  |
| Authentication and session | autenticazione |  | Web app |  | GitHub OAuth sign-in, callback, and sign-out routes via deno_kv_oauth, GitHub user profile fetch, Stripe customer provisioning on first login, and session resolution and guard middlewares. | plugins/kv_oauth.ts, plugins/session.ts, utils/github.ts | `[{"at": "plugins/kv_oauth.ts:33", "has": "path: \"/signin\","}, {"at": "plugins/session.ts:65", "has": "name: \"session\","}, {"at": "utils/github.ts:35", "has": "https://api.github.com/user"}]` | GET /signin, GET /callback, GET /signout |  |  |  |  |  |
| Billing routes | servizio o API |  | Web app |  | Stripe SDK client and HTTP handlers for Checkout subscription upgrade, Billing Portal redirects, and signed subscription webhook processing. | routes/account/upgrade.ts, routes/account/manage.ts, routes/api/stripe-webhooks.ts, utils/stripe.ts | `[{"at": "routes/account/upgrade.ts:20", "has": "stripe.checkout.sessions.create"}, {"at": "routes/account/manage.ts:13", "has": "stripe.billingPortal.sessions.create"}, {"at": "routes/api/stripe-webhooks.ts:36", "has": "stripe.webhooks.constructEventAsync"}]` | GET /account/upgrade, GET /account/manage, POST /api/stripe-webhooks |  |  |  |  |  |
| REST API | servizio o API |  | Web app |  | Cursor-paginated JSON API exposing items, users, per-user items, authenticated user votes, and item voting. | routes/api/items/index.ts, routes/api/items/[id].ts, routes/api/users/index.ts, routes/api/users/[login]/index.ts, routes/api/users/[login]/items.ts, routes/api/me/votes.ts, routes/api/vote.ts, utils/http.ts | `[{"at": "routes/api/items/index.ts:10", "has": "const iter = listItems({"}, {"at": "routes/api/vote.ts:15", "has": "await createVote({"}]` | GET /api/items, GET /api/items/:id, GET /api/users, GET /api/users/:login, GET /api/users/:login/items, GET /api/me/votes, POST /api/vote |  |  |  |  |  |
| Atom feed route | servizio o API |  | Web app |  | Syndication endpoint building an Atom 1.0 XML feed from Markdown blog posts using npm:feed. | routes/feed.ts | `[{"at": "routes/feed.ts:40", "has": "const atomFeed = feed.atom1();"}]` | GET /feed |  |  |  |  |  |
| Blog posts directory | filesystem |  | Web app |  | Folder of YAML-front-matter Markdown blog post files read from disk at runtime by utils/posts.ts. | posts | `[{"at": "utils/posts.ts:40", "has": "Deno.readTextFile(join(\"./posts\""}, {"at": "utils/posts.ts:72", "has": "Deno.readDir(\"./posts\")"}]` |  |  |  |  |  |  |
| Static assets | filesystem |  | Web app |  | Static Tailwind CSS stylesheet and image files served directly by Fresh from static/. | static | `[{"at": "routes/_app.tsx:13", "has": "href=\"/styles.css\""}, {"at": "components/Header.tsx:32", "has": "src=\"/logo.webp\""}]` | GET /styles.css, GET /logo.webp, GET /cover.png, GET /favicon.ico |  |  |  |  |  |
| Environment file | filesystem |  | Web app |  | Local .env configuration file loaded by Deno --env on start and Stripe initialization; only the .example.env template is tracked in git. | .example.env | `[{"at": "deno.json:10", "has": "--env dev.ts"}, {"at": ".gitignore:1", "has": ".env"}]` |  |  |  |  |  |  |
| Session cookie | entità |  | Web app | Browser | Browser HTTP cookie site-session managed by deno_kv_oauth carrying the authenticated sessionId between requests. | plugins/kv_oauth.ts, plugins/session.ts, store:cookie/site-session | `[{"at": "plugins/session.ts:32", "has": "const sessionId = getSessionId(req);"}, {"at": "e2e_test.ts:264", "has": "site-session="}]` |  |  |  |  |  |  |
| Item | entità |  | Deno KV database | Deno KV database | Submitted project record with ULID id, userLogin, title, url, and upvote score stored under items and items_by_user prefixes. | utils/db.ts::Item, store:deno-kv/items, store:deno-kv/items_by_user | `[{"at": "utils/db.ts:38", "has": "export interface Item {"}, {"at": "utils/db.ts:77", "has": "const itemsKey = [\"items\", item.id];"}]` |  |  |  |  |  |  |
| User | entità |  | Deno KV database | Deno KV database | Authenticated user account indexed in Deno KV by GitHub login, active sessionId, and optional stripeCustomerId. | utils/db.ts::User, store:deno-kv/users, store:deno-kv/users_by_session, store:deno-kv/users_by_stripe_customer | `[{"at": "utils/db.ts:231", "has": "export interface User {"}, {"at": "utils/db.ts:269", "has": "const usersKey = [\"users\", user.login];"}]` |  |  |  |  |  |  |
| Vote | entità |  | Deno KV database | Deno KV database | Atomic upvote relation between a user and an item indexed under items_voted_by_user and users_voted_for_item. | utils/db.ts::Vote, store:deno-kv/items_voted_by_user, store:deno-kv/users_voted_for_item | `[{"at": "utils/db.ts:154", "has": "export interface Vote {"}, {"at": "utils/db.ts:183", "has": "\"items_voted_by_user\","}]` |  |  |  |  |  |  |
| Database maintenance tasks | funzionalità |  | Operational tasks |  | Deno CLI tasks for seeding Deno KV from Hacker News stories, dumping JSON backups, restoring from backup files, resetting all entries, and housing database migrations. | tasks/db_seed.ts, tasks/db_dump.ts, tasks/db_restore.ts, tasks/db_reset.ts, tasks/db_migrate.ts | `[{"at": "tasks/db_seed.ts:7", "has": "hacker-news.firebaseio.com/v0"}, {"at": "tasks/db_dump.ts:19", "has": "kv.list({ prefix: [] })"}, {"at": "tasks/db_restore.ts:38", "has": "kv.set(key, value)"}]` |  |  |  |  |  |  |
| Stripe setup task | funzionalità |  | Operational tasks |  | CLI script creating the Premium recurring product/price and default Billing Portal configuration in Stripe. | tasks/init_stripe.ts | `[{"at": "tasks/init_stripe.ts:11", "has": "stripe.products.create"}, {"at": "tasks/init_stripe.ts:29", "has": "stripe.billingPortal.configurations.create"}]` |  |  |  |  |  |  |
| License header task | funzionalità |  | Operational tasks |  | CLI script checking or inserting MIT copyright headers across repository .ts and .tsx source files. | tasks/check_license.ts | `[{"at": "tasks/check_license.ts:26", "has": "walk(ROOT"}]` |  |  |  |  |  |  |
| CI workflow | altro |  | Repository automation | Github Actions | GitHub Actions matrix workflow running typos check, deno task ok (fmt, lint, license check, type check, tests), and Codecov coverage upload. | .github/workflows/ci.yml, .github/codecov.yml | `[{"at": ".github/workflows/ci.yml:32", "has": "run: deno task ok"}, {"at": ".github/workflows/ci.yml:35", "has": "codecov/codecov-action@v5"}]` |  |  |  |  |  |  |
| Deploy workflow | altro |  | Repository automation | Github Actions | GitHub Actions workflow building Fresh assets with deno task build and deploying main.ts to Deno Deploy via deployctl. | .github/workflows/deploy.yml | `[{"at": ".github/workflows/deploy.yml:28", "has": "run: deno task build"}, {"at": ".github/workflows/deploy.yml:31", "has": "denoland/deployctl@v1"}]` |  |  |  |  |  |  |
| Dependabot config | altro |  | Repository automation |  | Weekly Dependabot configuration for updating GitHub Actions versions. | .github/dependabot.yml | `[{"at": ".github/dependabot.yml:3", "has": "package-ecosystem: \"github-actions\""}]` |  |  |  |  |  |  |
| Visitor | attore | external |  |  | Unauthenticated person browsing the project feed, user profiles, blog posts, Atom feed, pricing, or starting sign-in. |  | `[{"at": "components/Header.tsx:86", "has": "href=\"/signin\""}]` |  | routes/index.tsx:14, components/Header.tsx:86 |  |  |  |  |
| Member | attore | external |  |  | Signed-in GitHub user who submits projects, votes on items, accesses the dashboard, and upgrades or manages a subscription. |  | `[{"at": "routes/account/index.tsx:10", "has": "const { sessionUser } = ctx.state;"}]` |  | plugins/session.ts:13, routes/submit.tsx:21, routes/account/index.tsx:10 |  |  |  |  |
| Developer | attore | external |  |  | Developer or operator running the local server, maintenance CLI tasks, tests, container builds, or pushing commits to GitHub. |  | `[{"at": "README.md:68", "has": "deno task start"}]` |  | deno.json:10, README.md:68 |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser displaying Fresh SSR pages, executing hydrated Preact islands, fetching avatars, and storing session cookies. |  | `[{"at": "routes/_app.tsx:12", "has": "width=device-width"}]` |  | routes/_app.tsx:12, islands/ItemsList.tsx:39 |  |  |  |  |
| GitHub OAuth | autenticazione | external |  |  | GitHub OAuth authorization and token service used to authenticate users and issue access tokens. |  | `[{"at": "plugins/kv_oauth.ts:34", "has": "createGitHubOAuthConfig()"}, {"at": "e2e_test.ts:236", "has": "https://github.com/login/oauth/authorize"}]` |  | plugins/kv_oauth.ts:4, plugins/kv_oauth.ts:34, e2e_test.ts:236 | github.oauth | provider | OAuth 2.0 identity provider | browser authorization redirects and token exchange via deno_kv_oauth |
| GitHub | servizio o API | external |  |  | GitHub REST API for resolving a signed-in user's login and avatar CDN serving user profile images. |  | `[{"at": "utils/github.ts:35", "has": "https://api.github.com/user"}, {"at": "components/GitHubAvatarImg.tsx:17", "has": "avatars.githubusercontent.com"}]` |  | utils/github.ts:35, components/GitHubAvatarImg.tsx:17 | github | provider | authenticated user profile API and avatar image host | HTTPS REST call to api.github.com/user and browser image requests to avatars.githubusercontent.com |
| Stripe | gateway | external |  |  | Stripe billing platform managing customer records, Premium product pricing, Checkout sessions, Billing Portal sessions, and subscription lifecycle webhooks. |  | `[{"at": "utils/stripe.ts:17", "has": "new Stripe(STRIPE_SECRET_KEY!"}, {"at": "routes/api/stripe-webhooks.ts:36", "has": "stripe.webhooks.constructEventAsync"}]` |  | utils/stripe.ts:17, routes/pricing.tsx:166, routes/account/upgrade.ts:20, routes/account/manage.ts:13, routes/api/stripe-webhooks.ts:36, tasks/init_stripe.ts:11 | stripe | provider | optional subscription billing and payment processor | HTTPS SDK calls, Checkout and Billing Portal redirects, and signed webhooks |
| Google Analytics | servizio o API | external |  |  | Google Analytics 4 reporting wired via the Fresh ga4Plugin. |  | `[{"at": "fresh.config.ts:8", "has": "fresh_ga4@0.0.4/mod.ts"}, {"at": "fresh.config.ts:12", "has": "ga4Plugin(),"}]` |  | fresh.config.ts:8, fresh.config.ts:12, README.md:282 | google.analytics | provider | optional web traffic analytics | server-side Measurement Protocol plugin (fresh_ga4) when GA4_MEASUREMENT_ID is set |
| Hacker News API | servizio o API | external |  |  | Public Firebase-hosted Hacker News API queried by deno task db:seed to populate initial items and users. |  | `[{"at": "tasks/db_seed.ts:7", "has": "https://hacker-news.firebaseio.com/v0"}]` |  | tasks/db_seed.ts:7, tasks/db_seed.ts:21 |  | piattaforma di integrazione | source of sample stories for local database seeding | one-off HTTPS JSON requests from tasks/db_seed.ts |
| Deno Deploy | servizio o API | external |  |  | Managed Deno runtime platform hosting the production saaskit deployment. |  | `[{"at": ".github/workflows/deploy.yml:31", "has": "uses: denoland/deployctl@v1"}]` |  | .github/workflows/deploy.yml:31, README.md:201 | denodeploy | provider | managed serverless hosting and KV runtime | deployment upload via denoland/deployctl in GitHub Actions |
| Github Actions | servizio o API | external |  |  | Executes cross-platform CI verification and Deno Deploy deployment workflows. |  | `[{"at": ".github/workflows/ci.yml:16", "has": "ubuntu-latest"}]` |  | .github/workflows/ci.yml:1, .github/workflows/deploy.yml:1 | github.actions | provider | CI and deployment workflow runner | workflow YAML files triggered by pushes and pull requests to main |
| Codecov | servizio o API | external |  |  | Receives coverage/lcov.info reports uploaded by the CI workflow across OS targets. |  | `[{"at": ".github/workflows/ci.yml:35", "has": "uses: codecov/codecov-action@v5"}]` |  | .github/workflows/ci.yml:35, .github/codecov.yml:1 | codecov | provider | test coverage reporting | lcov coverage report upload from CI workflow |
| Dependabot | servizio o API | external |  |  | Monitors and proposes weekly updates for GitHub Actions references. |  | `[{"at": ".github/dependabot.yml:3", "has": "package-ecosystem: \"github-actions\""}]` |  | .github/dependabot.yml:3 | dependabot | provider | automated dependency update pull requests | weekly GitHub Actions ecosystem schedule in .github/dependabot.yml |
| Docker Hub | altro | external |  |  | Container registry hosting the denoland/deno base image referenced in Dockerfile. |  | `[{"at": "Dockerfile:1", "has": "FROM denoland/deno"}]` |  | Dockerfile:1 | docker-hub | provider | source of the Deno base container image | image pull at container build time |

## 4. Flows

### GitHub OAuth sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Home page, Authentication and session, GitHub OAuth, GitHub, Stripe, User, Session cookie |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Home page | Sign in link in the site header (or on Submit page and vote prompt) |
| rotta | Authentication and session | GET /callback invoked by GitHub OAuth redirect |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | User created or updated with new sessionId in Deno KV |
| state change | Session cookie | site-session cookie set in browser |
| shown value | Home page | Signed-in navigation state after redirect |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Home page | click on Sign in | attiva | components/Header.tsx:86 | href="/signin" |
| 2 | Home page | Authentication and session | sign-in navigation to /signin | chiama | plugins/kv_oauth.ts:33 | path: "/signin" |
| 3 | Authentication and session | GitHub OAuth | OAuth authorization redirect | chiama | plugins/kv_oauth.ts:34 | signIn(req, createGitHubOAuthConfig()) |
| 4 | GitHub OAuth | Authentication and session | OAuth callback with authorization code | chiama | plugins/kv_oauth.ts:37 | path: "/callback" |
| 5 | Authentication and session | GitHub OAuth | authorization code exchanged for access token | chiama | plugins/kv_oauth.ts:39 | _internals.handleCallback( |
| 6 | Authentication and session | GitHub | Bearer access token to fetch authenticated GitHub user | chiama | utils/github.ts:35 | https://api.github.com/user |
| 7 | User | Authentication and session | existing user record lookup by GitHub login | legge | plugins/kv_oauth.ts:45 | await getUser(githubUser.login) |
| 8 | Authentication and session | Stripe | create Stripe customer for new user when Stripe is enabled | chiama | plugins/kv_oauth.ts:54 | stripe.customers.create() |
| 9 | Authentication and session | User | new user creation or sessionId update across KV indexes | scrive | plugins/kv_oauth.ts:57 | await createUser(user) |
| 10 | Authentication and session | Session cookie | site-session cookie set on callback redirect response | scrive | plugins/kv_oauth.ts:62 | return response; |
| 11 | Authentication and session | Home page | post-login redirect response | chiama | plugins/kv_oauth.ts:62 | return response; |

### User sign-out

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Member, Account page, Authentication and session, Session cookie, Home page |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Account page | Sign out button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Session cookie | Session cleared in browser and OAuth KV store |
| shown value | Home page | Signed-out home page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Member | Account page | click on Sign out | attiva | routes/account/index.tsx:60 | href="/signout?success_url=/" |
| 2 | Account page | Authentication and session | sign-out request to /signout | chiama | plugins/kv_oauth.ts:66 | path: "/signout" |
| 3 | Authentication and session | Session cookie | session cookie cleared by deno_kv_oauth signOut | scrive | plugins/kv_oauth.ts:67 | handler: signOut |
| 4 | Authentication and session | Home page | redirect to / via success_url | chiama | routes/account/index.tsx:60 | success_url=/ |

### Session resolution and access guard

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | Visitor, Fresh server, Authentication and session, Session cookie, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Fresh server | Middleware pipeline on /, /account, /dashboard, /api/me, and /api/vote |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Authentication and session | ctx.state.sessionUser populated or 303 redirect to /signin |
| returned value | Fresh server | 401 Unauthorized error response returned on unauthenticated /api/me or /api/vote requests |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Fresh server | HTTP request to any route | attiva | plugins/session.ts:68 | path: "/" |
| 2 | Fresh server | Authentication and session | dispatch to setSessionState and ensureSignedIn middlewares | chiama | plugins/session.ts:69 | handler: setSessionState |
| 3 | Session cookie | Authentication and session | sessionId from site-session cookie | legge | plugins/session.ts:32 | getSessionId(req) |
| 4 | User | Authentication and session | user lookup by sessionId (eventual then strong consistency) | legge | plugins/session.ts:34 | getUserBySession(sessionId) |
| 5 | Authentication and session | Fresh server | UnauthorizedError when sessionUser is absent on guarded routes | chiama | plugins/session.ts:19 | throw new UnauthorizedError |
| 6 | Fresh server | Authentication and session | redirect to /signin for unauthenticated page routes | chiama | plugins/error_handling.ts:36 | return redirect("/signin") |
| 7 | Fresh server | Visitor | 401 Unauthorized text response for guarded /api routes | trasferisce | plugins/error_handling.ts:51 | return new Response((error as Error).message |

### Initial GitHub OAuth setup check

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Home page, Authentication and session, Welcome page |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Home page | GET / when GitHub OAuth is not configured |
| rotta | Welcome page | GET /welcome |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Welcome page | Setup instructions naming GITHUB_CLIENT_ID and GITHUB_CLIENT_SECRET |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Home page | opening of / | attiva | routes/index.tsx:9 | defineRoute<State> |
| 2 | Home page | Authentication and session | check whether GitHub OAuth env vars are configured | chiama | routes/index.tsx:10 | isGitHubSetup() |
| 3 | Home page | Welcome page | 303 redirect to /welcome when GitHub OAuth is unconfigured | chiama | routes/index.tsx:11 | return redirect("/welcome"); |
| 4 | Welcome page | Authentication and session | re-check isGitHubSetup() before showing checklist | chiama | routes/welcome.tsx:53 | !isGitHubSetup() |
| 5 | Welcome page | Visitor | GitHub OAuth setup instructions | trasferisce | routes/welcome.tsx:9 | Welcome to SaaSKit! |

### Project feed browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Home page, REST API, Item, Vote, GitHub, Static assets |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Home page | GET / and Load more button in ItemsList island |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Home page | Paginated project list with scores, author avatars, and voted states |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Home page | opening of / | attiva | routes/index.tsx:9 | defineRoute<State> |
| 2 | Home page | Static assets | request for /styles.css and /logo.webp | chiama | routes/_app.tsx:13 | href="/styles.css" |
| 3 | Home page | REST API | paginated GET /api/items fetch (with cursor on Load more) | chiama | islands/ItemsList.tsx:143 | fetchValues<Item>( |
| 4 | Home page | REST API | GET /api/me/votes fetch when signed in | chiama | islands/ItemsList.tsx:12 | const url = "/api/me/votes"; |
| 5 | Item | REST API | reverse-chronological page of 10 items | legge | routes/api/items/index.ts:10 | listItems({ |
| 6 | Vote | REST API | list of items voted by current user | legge | routes/api/me/votes.ts:8 | listItemsVotedByUser( |
| 7 | REST API | Home page | JSON items, pagination cursor, and voted item IDs | trasferisce | routes/api/items/index.ts:16 | Response.json({ values, cursor: iter.cursor }) |
| 8 | Home page | GitHub | author avatar image requests to avatars.githubusercontent.com | usa | components/GitHubAvatarImg.tsx:17 | avatars.githubusercontent.com |
| 9 | Home page | Visitor | rendered project list with scores and links | trasferisce | islands/ItemsList.tsx:178 | <ItemSummary |

### Project submission

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Member, Submit page, Authentication and session, Item, Home page |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Submit page | Submit form button posting to POST /submit |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Item | New item persisted under items and items_by_user |
| shown value | Home page | Home feed after redirect |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Member | Submit page | title and URL submitted via form | attiva | routes/submit.tsx:77 | method="post" |
| 2 | Submit page | Authentication and session | check that sessionUser is signed in | chiama | routes/submit.tsx:21 | assertSignedIn(ctx); |
| 3 | Submit page | Item | new item with ULID written atomically to items and items_by_user | scrive | routes/submit.tsx:36 | await createItem({ |
| 4 | Submit page | Home page | redirect to / after creation (or /submit?error on invalid input) | chiama | routes/submit.tsx:43 | return redirect("/"); |

### Project upvoting

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Member, Home page, REST API, Item, User, Vote |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Home page | Upvote triangle button in ItemsList island (also on User profile page) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Vote | Vote indexes created in Deno KV |
| state change | Item | Item score incremented by 1 |
| shown value | Home page | Updated score and voted state shown to member |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Member | Home page | click on upvote button | attiva | islands/ItemsList.tsx:48 | <button onClick={onClick} |
| 2 | Home page | REST API | POST /api/vote?item_id=<id> | chiama | islands/ItemsList.tsx:39 | fetch(`/api/vote?item_id=${props.item.id}` |
| 3 | Item | REST API | current item record verified before increment | legge | utils/db.ts:176 | kv.getMany<[Item, User]> |
| 4 | User | REST API | voter record verified to exist | legge | utils/db.ts:176 | kv.getMany<[Item, User]> |
| 5 | REST API | Vote | vote written atomically to items_voted_by_user and users_voted_for_item | scrive | utils/db.ts:203 | .set(itemVotedByUserKey, item) |
| 6 | REST API | Item | incremented score written to items and items_by_user | scrive | utils/db.ts:201 | .set(itemKey, item) |
| 7 | REST API | Home page | 201 Created response triggering UI score increment | trasferisce | routes/api/vote.ts:20 | STATUS_CODE.Created |

### User profile browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, User profile page, User, REST API, Item, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | User profile page | GET /users/:login |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | User profile page | User profile with avatar, optional premium badge, and submitted items (or 404 if unknown) |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | User profile page | opening of /users/:login | attiva | routes/users/[login].tsx:39 | export default defineRoute<State>( |
| 2 | User | User profile page | user login and subscription status | legge | routes/users/[login].tsx:42 | const user = await getUser(login); |
| 3 | User profile page | REST API | paginated GET /api/users/:login/items fetch | chiama | routes/users/[login].tsx:46 | /api/users/${login}/items |
| 4 | User | REST API | verification that user exists | legge | routes/api/users/[login]/items.ts:8 | getUser(ctx.params.login) |
| 5 | Item | REST API | items submitted by that user | legge | routes/api/users/[login]/items.ts:12 | listItemsByUser(ctx.params.login |
| 6 | REST API | User profile page | JSON page of user's submitted items | trasferisce | routes/api/users/[login]/items.ts:17 | Response.json({ values, cursor: iter.cursor }) |
| 7 | User profile page | GitHub | profile avatar image fetch | usa | routes/users/[login].tsx:19 | <GitHubAvatarImg |
| 8 | User profile page | Visitor | rendered profile card, premium badge, and submitted items | trasferisce | routes/users/[login].tsx:68 | <UserProfile {...user} /> |

### Blog reading

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Blog pages, Blog posts directory |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Blog pages | GET /blog and GET /blog/:slug |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Blog pages | Blog list or formatted article HTML |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Blog pages | request to /blog or /blog/:slug | attiva | routes/blog/index.tsx:31 | export default defineRoute |
| 2 | Blog posts directory | Blog pages | Markdown files with YAML front matter | legge | utils/posts.ts:40 | Deno.readTextFile(join("./posts" |
| 3 | Blog pages | Visitor | rendered blog index or GitHub Flavored Markdown article | trasferisce | routes/blog/[slug].tsx:36 | render(post.content) |

### Atom feed syndication

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Atom feed route, Blog posts directory |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Atom feed route | GET /feed |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Atom feed route | Atom XML document |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Atom feed route | request to /feed | attiva | routes/feed.ts:10 | export default defineRoute |
| 2 | Blog posts directory | Atom feed route | sorted list of blog posts | legge | routes/feed.ts:26 | const posts = await getPosts(); |
| 3 | Atom feed route | Visitor | Atom 1.0 XML feed | trasferisce | routes/feed.ts:43 | application/atom+xml |

### Public REST API lookup

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, REST API, Item, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | REST API | GET /api/items, /api/items/:id, /api/users, /api/users/:login, /api/users/:login/items |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | REST API | JSON payload of items or users, or 404 text error |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | REST API | HTTP GET to /api/items, /api/items/:id, /api/users, /api/users/:login, or /api/users/:login/items | attiva | routes/api/items/[id].ts:6 | async GET(_req, ctx) { |
| 2 | Item | REST API | single item or paginated items list | legge | routes/api/items/[id].ts:7 | getItem(ctx.params.id) |
| 3 | User | REST API | single user or paginated users list | legge | routes/api/users/[login]/index.ts:7 | getUser(ctx.params.login) |
| 4 | REST API | Visitor | JSON resource payload or 404 Not Found | trasferisce | routes/api/users/[login]/index.ts:9 | return Response.json(user); |

### Pricing plan display

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale |
| nodes | Visitor, Pricing page, Billing routes, Stripe |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Pricing page | GET /pricing |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Pricing page | Rendered subscription pricing cards (or 404 when Stripe is disabled) |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Pricing page | opening of /pricing | attiva | routes/pricing.tsx:163 | export default defineRoute<State> |
| 2 | Pricing page | Billing routes | Stripe client call for active products | chiama | routes/pricing.tsx:166 | stripe.products.list({ |
| 3 | Billing routes | Stripe | fetch active products with expanded default_price | chiama | routes/pricing.tsx:167 | expand: ["data.default_price"] |
| 4 | Pricing page | Visitor | Free, Premium (with live Stripe price), and Enterprise cards | trasferisce | routes/pricing.tsx:187 | <PremiumPlanCard |

### Subscription checkout upgrade

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale |
| nodes | Member, Account page, Pricing page, Billing routes, Stripe |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Pricing page | Upgrade link on Premium plan card |
| controllo dell'interfaccia | Account page | Upgrade link on Account page |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Stripe | Checkout session created for customer subscription |
| returned value | Billing routes | 303 redirect to Stripe Checkout |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Member | Pricing page | click Upgrade on Premium plan | attiva | routes/pricing.tsx:110 | href="/account/upgrade" |
| 2 | Member | Account page | click Upgrade on Account page | attiva | routes/account/index.tsx:50 | /account/${action.toLowerCase()} |
| 3 | Pricing page | Billing routes | GET /account/upgrade | chiama | routes/pricing.tsx:110 | href="/account/upgrade" |
| 4 | Account page | Billing routes | GET /account/upgrade | chiama | routes/account/upgrade.ts:11 | export default defineRoute<SignedInState> |
| 5 | Billing routes | Stripe | create subscription Checkout session for stripeCustomerId and STRIPE_PREMIUM_PLAN_PRICE_ID | chiama | routes/account/upgrade.ts:20 | stripe.checkout.sessions.create({ |
| 6 | Billing routes | Member | 303 redirect to hosted Stripe Checkout URL | trasferisce | routes/account/upgrade.ts:33 | return redirect(url); |

### Billing portal access

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale |
| nodes | Member, Account page, Billing routes, Stripe |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Account page | Manage link on Account page (or Pricing page) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Stripe | Billing Portal session created |
| returned value | Billing routes | 303 redirect to hosted Stripe Billing Portal |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Member | Account page | opening of /account and click on Manage | attiva | routes/account/index.tsx:50 | /account/${action.toLowerCase()} |
| 2 | Account page | Billing routes | GET /account/manage request | chiama | routes/account/manage.ts:7 | export default defineRoute<SignedInState> |
| 3 | Billing routes | Stripe | create Billing Portal session for stripeCustomerId with /account return_url | chiama | routes/account/manage.ts:13 | stripe.billingPortal.sessions.create({ |
| 4 | Billing routes | Member | 303 redirect to Stripe Billing Portal URL | trasferisce | routes/account/manage.ts:17 | return redirect(url); |

### Stripe subscription webhook synchronization

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | operativo |
| nodes | Stripe, Billing routes, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Billing routes | POST /api/stripe-webhooks invoked by Stripe |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | User isSubscribed status synchronized across Deno KV indexes |
| returned value | Billing routes | 201, 202, 400, 404, or 500 HTTP response |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Stripe | Billing routes | signed POST /api/stripe-webhooks event (customer.subscription.created or deleted) | attiva | routes/api/stripe-webhooks.ts:18 | async POST(req) { |
| 2 | User | Billing routes | user lookup by Stripe customer ID | legge | routes/api/stripe-webhooks.ts:52 | getUserByStripeCustomer(customer) |
| 3 | Billing routes | User | updated isSubscribed flag (true on created, false on deleted) | scrive | routes/api/stripe-webhooks.ts:57 | updateUser({ ...user, isSubscribed: true }) |
| 4 | Billing routes | Stripe | 201 Created or 202 Accepted acknowledgement | trasferisce | routes/api/stripe-webhooks.ts:67 | STATUS_CODE.Accepted |

### Stripe catalog initialization

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | operativo |
| nodes | Developer, Stripe setup task, Environment file, Stripe |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Stripe setup task | deno task init:stripe |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Stripe | Premium product, recurring price, and Billing Portal config created in Stripe |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Stripe setup task | deno task init:stripe command | attiva | deno.json:4 | tasks/init_stripe.ts |
| 2 | Environment file | Stripe setup task | STRIPE_SECRET_KEY loaded via --env | legge | utils/stripe.ts:5 | Deno.env.get("STRIPE_SECRET_KEY") |
| 3 | Stripe setup task | Stripe | create Premium recurring product ($5/month) and default Billing Portal configuration | chiama | tasks/init_stripe.ts:11 | stripe.products.create({ |
| 4 | Stripe setup task | Developer | generated STRIPE_PREMIUM_PLAN_PRICE_ID printed to stdout | trasferisce | tasks/init_stripe.ts:68 | STRIPE_PREMIUM_PLAN_PRICE_ID |

### Dashboard stats and users directory view

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Member, Dashboard stats page, Dashboard users page, REST API, User, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Dashboard stats page | GET /dashboard and GET /dashboard/stats |
| rotta | Dashboard users page | GET /dashboard/users |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Dashboard stats page | Sample analytics chart |
| shown value | Dashboard users page | Paginated table of registered users |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Member | Dashboard stats page | opening of /dashboard (redirects to /dashboard/stats) | attiva | routes/dashboard/index.tsx:7 | redirect("/dashboard/stats") |
| 2 | Dashboard stats page | Member | rendered line chart with random sample weekly stats | trasferisce | routes/dashboard/stats.tsx:62 | <Chart |
| 3 | Dashboard stats page | Dashboard users page | Fresh Partial tab switch to /dashboard/users | chiama | routes/dashboard/stats.tsx:55 | path: "/dashboard/users" |
| 4 | Dashboard users page | REST API | paginated GET /api/users fetch from UsersTable island | chiama | islands/UsersTable.tsx:54 | fetchValues<User>( |
| 5 | User | REST API | alphabetical page of 10 users from Deno KV | legge | routes/api/users/index.ts:9 | listUsers({ |
| 6 | REST API | Dashboard users page | JSON users array and pagination cursor | trasferisce | routes/api/users/index.ts:14 | Response.json({ values, cursor: iter.cursor }) |
| 7 | Dashboard users page | GitHub | user avatar image fetches | usa | islands/UsersTable.tsx:16 | <GitHubAvatarImg |
| 8 | Dashboard users page | Member | rendered users table with subscription badges and random sample revenue | trasferisce | islands/UsersTable.tsx:83 | <UserTableRow |

### Database seeding from Hacker News

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Developer, Database maintenance tasks, Hacker News API, Item, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Database maintenance tasks | deno task db:seed |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Item | Up to 10 Hacker News items with URLs inserted into Deno KV |
| state change | User | Distinct story authors created as users in Deno KV |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Database maintenance tasks | deno task db:seed command | attiva | deno.json:7 | tasks/db_seed.ts |
| 2 | Database maintenance tasks | Hacker News API | fetch topstories.json and top 10 item/{id}.json records | chiama | tasks/db_seed.ts:21 | fetch(API_TOP_STORIES_URL) |
| 3 | Database maintenance tasks | Item | seeded items written to items and items_by_user | scrive | tasks/db_seed.ts:47 | createItem(item) |
| 4 | Database maintenance tasks | User | seeded author users written to users, users_by_session, and users_by_stripe_customer | scrive | tasks/db_seed.ts:54 | createUser({ |

### Web traffic analytics reporting

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | Visitor, Fresh server, Google Analytics |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Fresh server | Fresh plugin pipeline running ga4Plugin on incoming requests |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Google Analytics | Analytics event recorded when GA4_MEASUREMENT_ID is configured |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Fresh server | HTTP page request | attiva | fresh.config.ts:12 | ga4Plugin() |
| 2 | Fresh server | Google Analytics | server-side GA4 Measurement Protocol hit when GA4_MEASUREMENT_ID is set | chiama | fresh.config.ts:8 | fresh_ga4@0.0.4/mod.ts |

### Server startup

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Developer, Fresh server, Environment file, Deno KV database, Billing routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Fresh server | deno task start / deno run -A main.ts |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Fresh server | Fresh HTTP server listening with manifest and plugins |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Fresh server | deno task start or deno task preview | attiva | deno.json:10 | dev.ts |
| 2 | Environment file | Fresh server | local environment variables loaded by --env | legge | deno.json:10 | --env dev.ts |
| 3 | Fresh server | Deno KV database | open Deno KV store at DENO_KV_PATH or default location | chiama | utils/db.ts:15 | Deno.openKv(path) |
| 4 | Fresh server | Billing routes | check STRIPE_SECRET_KEY presence and log Stripe enabled state | chiama | main.ts:15 | isStripeEnabled() |

### HTTP error page rendering and security headers

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Visitor, Fresh server, Error pages |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Fresh server | Any unmatched or failing non-API route |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Error pages | Custom 404 or 500 HTML response with security headers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Fresh server | HTTP request for missing or failing HTML route | attiva | middlewares/security_headers.ts:4 | export default async |
| 2 | Fresh server | Error pages | dispatch to _404 or _500 page on missing route or uncaught error | chiama | fresh.gen.ts:37 | ./routes/_404.tsx |
| 3 | Error pages | Visitor | 404 or 500 HTML page with security headers (HSTS, Referrer-Policy, X-Content-Type-Options, X-Frame-Options, X-XSS-Protection) | trasferisce | routes/_500.tsx:7 | Server error |

### Database backup, restore, and reset

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Developer, Database maintenance tasks, Deno KV database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Database maintenance tasks | deno task db:dump, deno task db:restore <file>, deno task db:reset |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Deno KV database | KV contents exported, restored from JSON file, or cleared |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Database maintenance tasks | deno task db:dump, db:restore, or db:reset | attiva | deno.json:5 | tasks/db_dump.ts |
| 2 | Deno KV database | Database maintenance tasks | all KV entries read for JSON export or deletion | legge | tasks/db_dump.ts:19 | kv.list({ prefix: [] }) |
| 3 | Database maintenance tasks | Deno KV database | restored entries written or all keys deleted after confirmation | scrive | tasks/db_restore.ts:38 | kv.set(key, value) |
| 4 | Database maintenance tasks | Developer | JSON dump written to stdout | trasferisce | tasks/db_dump.ts:22 | console.log(JSON.stringify(items |

### Container image build and run

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Container image, Docker Hub, Fresh server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Container image | docker build / docker compose up |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Fresh server | Containerized Fresh server listening on port 8000 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Container image | docker compose up or docker build | attiva | docker-compose.yml:5 | build: . |
| 2 | Container image | Docker Hub | pull denoland/deno base image | chiama | Dockerfile:1 | FROM denoland/deno |
| 3 | Container image | Fresh server | cache main.ts and run deno task start exposing port 8000 | chiama | Dockerfile:8 | CMD ["task", "start"] |

### Continuous integration verification

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, CI workflow, License header task, Test suite, Codecov |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI workflow | push or pull_request targeting main |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Codecov | Test coverage uploaded per OS |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | push or pull request to main | attiva | .github/workflows/ci.yml:4 | push: |
| 2 | Github Actions | CI workflow | trigger cross-OS CI matrix (ubuntu, windows, macOS) | chiama | .github/workflows/ci.yml:32 | run: deno task ok |
| 3 | CI workflow | License header task | verify MIT copyright headers via deno task check:license --check | chiama | deno.json:14 | check:license --check |
| 4 | CI workflow | Test suite | run unit and e2e tests with coverage on in-memory KV | chiama | deno.json:11 | deno test -A --parallel --coverage |
| 5 | CI workflow | Codecov | upload coverage/lcov.info report | chiama | .github/workflows/ci.yml:35 | codecov/codecov-action@v5 |

### Deno Deploy release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, Deploy workflow, Deno Deploy |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Deploy workflow | push or pull_request targeting main |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Deno Deploy | Fresh application deployed to Deno Deploy |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | push or pull request to main | attiva | .github/workflows/deploy.yml:3 | push: |
| 2 | Github Actions | Deploy workflow | run deno task build with GitHub OAuth secrets in env | chiama | .github/workflows/deploy.yml:28 | run: deno task build |
| 3 | Deploy workflow | Deno Deploy | upload built project with ./main.ts entrypoint to project saaskit | chiama | .github/workflows/deploy.yml:31 | denoland/deployctl@v1 |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | yes |
| dati dell'utente | no |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | yes |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| deno-project | . | deno.json |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | build | test | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | module | app | web | yes | . | deno | deno.json |  | typescript, tsx, css, dockerfile, markdown, yaml, json |  | deno, fresh, preact, preact-signals, typescript, tailwind, deno-kv, deno-kv-oauth, stripe, fresh-charts, chartjs, fresh-ga4, google-analytics, gfm, feed, github-oauth, deno-deploy, docker, docker-compose, github.actions, codecov, dependabot | `{"command": "deno task start", "declared_in": "deno.json:10", "port": 8000}` | `{"command": "deno task build", "declared_in": "deno.json:16"}` | `{"command": "deno task test", "declared_in": "deno.json:11", "runner": "deno test", "source": "project"}` | Deno Fresh SaaS starter web app (Deno Hunt) with Deno KV storage, GitHub OAuth sign-in and optional Stripe billing. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
| GitHub OAuth | autenticazione | deno.json:39, plugins/kv_oauth.ts:4, .example.env:1 | github.oauth | plugins/kv_oauth.ts:34, plugins/kv_oauth.ts:39, plugins/kv_oauth.ts:67, utils/github.ts::isGitHubSetup |  |
| GitHub | servizio o API | utils/github.ts:35, components/GitHubAvatarImg.tsx:17 | github | utils/github.ts::getGitHubUser, components/GitHubAvatarImg.tsx::GitHubAvatarImg | https://api.github.com |
| Stripe | gateway | deno.json:38, utils/stripe.ts:2, utils/stripe.ts:17 | stripe | plugins/kv_oauth.ts:54, routes/pricing.tsx:166, routes/account/upgrade.ts:20, routes/account/manage.ts:13, routes/api/stripe-webhooks.ts:36, tasks/init_stripe.ts::createPremiumTierProduct, tasks/init_stripe.ts::createDefaultPortalConfiguration |  |
| Google Analytics | servizio o API | fresh.config.ts:8, fresh.config.ts:12 | google.analytics | fresh.config.ts:12 |  |
| Hacker News API | servizio o API | tasks/db_seed.ts:7 |  | tasks/db_seed.ts:21, tasks/db_seed.ts:27 | https://hacker-news.firebaseio.com/v0 |
| Deno Deploy | servizio o API | .github/workflows/deploy.yml:31 | denodeploy | .github/workflows/deploy.yml:31 |  |
| Github Actions | servizio o API | .github/workflows/ci.yml:1, .github/workflows/deploy.yml:1 | github.actions | .github/workflows/ci.yml, .github/workflows/deploy.yml |  |
| Codecov | servizio o API | .github/workflows/ci.yml:35, .github/codecov.yml:1 | codecov | .github/workflows/ci.yml:35 |  |
| Dependabot | servizio o API | .github/dependabot.yml:3 | dependabot |  |  |
| Docker Hub | altro | Dockerfile:1 | docker-hub | Dockerfile:1 |  |

## 9. Entry points

### route

| kind | module | method | path | handler | at | literal | auth | middleware | static |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| page | . | GET | / | routes/index.tsx | routes/index.tsx:9 | defineRoute |  |  |  |
| page | . | GET | /welcome | routes/welcome.tsx | routes/welcome.tsx:48 | defineRoute |  |  |  |
| page | . | GET | /submit | routes/submit.tsx | routes/submit.tsx:47 | defineRoute |  |  |  |
| form handler | . | POST | /submit | routes/submit.tsx::handler | routes/submit.tsx:20 | POST | assertSignedIn |  |  |
| page | . | GET | /users/:login | routes/users/[login].tsx | routes/users/[login].tsx:39 | defineRoute |  |  |  |
| page | . | GET | /account | routes/account/index.tsx | routes/account/index.tsx:9 | defineRoute | ensureSignedIn | plugins/session.ts::ensureSignedIn |  |
| route handler | . | GET | /account/upgrade | routes/account/upgrade.ts | routes/account/upgrade.ts:11 | defineRoute | ensureSignedIn | plugins/session.ts::ensureSignedIn |  |
| route handler | . | GET | /account/manage | routes/account/manage.ts | routes/account/manage.ts:7 | defineRoute | ensureSignedIn | plugins/session.ts::ensureSignedIn |  |
| page | . | GET | /pricing | routes/pricing.tsx | routes/pricing.tsx:163 | defineRoute |  |  |  |
| redirect | . | GET | /dashboard | routes/dashboard/index.tsx::handler | routes/dashboard/index.tsx:6 | GET | ensureSignedIn | plugins/session.ts::ensureSignedIn |  |
| page | . | GET | /dashboard/stats | routes/dashboard/stats.tsx | routes/dashboard/stats.tsx:12 | defineRoute | ensureSignedIn | plugins/session.ts::ensureSignedIn |  |
| page | . | GET | /dashboard/users | routes/dashboard/users.tsx | routes/dashboard/users.tsx:8 | defineRoute | ensureSignedIn | plugins/session.ts::ensureSignedIn |  |
| page | . | GET | /blog | routes/blog/index.tsx | routes/blog/index.tsx:31 | defineRoute |  |  |  |
| page | . | GET | /blog/:slug | routes/blog/[slug].tsx | routes/blog/[slug].tsx:8 | defineRoute |  |  |  |
| Atom XML feed | . | GET | /feed | routes/feed.ts | routes/feed.ts:10 | defineRoute |  |  |  |
| plugin route | . | GET | /signin | plugins/kv_oauth.ts:34 | plugins/kv_oauth.ts:33 |  |  |  |  |
| plugin route | . | GET | /callback | plugins/kv_oauth.ts:38 | plugins/kv_oauth.ts:37 |  |  |  |  |
| plugin route | . | GET | /signout | plugins/kv_oauth.ts:67 | plugins/kv_oauth.ts:66 |  |  |  |  |
| REST API | . | GET | /api/items | routes/api/items/index.ts::handler | routes/api/items/index.ts:8 | GET |  |  |  |
| REST API | . | GET | /api/items/:id | routes/api/items/[id].ts::handler | routes/api/items/[id].ts:6 | GET |  |  |  |
| REST API | . | GET | /api/users | routes/api/users/index.ts::handler | routes/api/users/index.ts:7 | GET |  |  |  |
| REST API | . | GET | /api/users/:login | routes/api/users/[login]/index.ts::handler | routes/api/users/[login]/index.ts:6 | GET |  |  |  |
| REST API | . | GET | /api/users/:login/items | routes/api/users/[login]/items.ts::handler | routes/api/users/[login]/items.ts:7 | GET |  |  |  |
| REST API | . | GET | /api/me/votes | routes/api/me/votes.ts::handler | routes/api/me/votes.ts:7 | GET | ensureSignedIn | plugins/session.ts::ensureSignedIn |  |
| REST API | . | POST | /api/vote | routes/api/vote.ts::handler | routes/api/vote.ts:9 | POST | ensureSignedIn | plugins/session.ts::ensureSignedIn |  |
| webhook | . | POST | /api/stripe-webhooks | routes/api/stripe-webhooks.ts::handler | routes/api/stripe-webhooks.ts:18 | POST | Stripe-Signature header |  |  |
| static files served by Fresh | . | GET | /* |  | static |  |  |  | static |

### page

| module | template | route | title | layout | islands |
| --- | --- | --- | --- | --- | --- |
| . | routes/index.tsx | / | Deno Hunt (Beta) | routes/_app.tsx | islands/ItemsList.tsx |
| . | routes/welcome.tsx | /welcome | Welcome ▲ Deno Hunt (Beta) | routes/_app.tsx |  |
| . | routes/submit.tsx | /submit | Submit ▲ Deno Hunt (Beta) | routes/_app.tsx |  |
| . | routes/users/[login].tsx | /users/:login | {login} ▲ Deno Hunt (Beta) | routes/_app.tsx | islands/ItemsList.tsx |
| . | routes/account/index.tsx | /account | Account ▲ Deno Hunt (Beta) | routes/_app.tsx |  |
| . | routes/pricing.tsx | /pricing | Pricing ▲ Deno Hunt (Beta) | routes/_app.tsx |  |
| . | routes/dashboard/stats.tsx | /dashboard/stats | Dashboard ▲ Deno Hunt (Beta) | routes/_app.tsx | islands/Chart.tsx |
| . | routes/dashboard/users.tsx | /dashboard/users | Users ▲ Deno Hunt (Beta) | routes/_app.tsx | islands/UsersTable.tsx |
| . | routes/blog/index.tsx | /blog | Blog ▲ Deno Hunt (Beta) | routes/_app.tsx |  |
| . | routes/blog/[slug].tsx | /blog/:slug | {post.title} ▲ Deno Hunt (Beta) | routes/_app.tsx |  |
| . | routes/_404.tsx |  | Page not found | routes/_app.tsx |  |
| . | routes/_500.tsx |  | Server error | routes/_app.tsx |  |

### layout

| module | template | at | components |
| --- | --- | --- | --- |
| . | routes/_app.tsx | routes/_app.tsx:7 | components/Header.tsx, components/Footer.tsx |

### island

| module | symbol | at | used_by |
| --- | --- | --- | --- |
| . | islands/ItemsList.tsx::ItemsList | islands/ItemsList.tsx:130 | routes/index.tsx:36, routes/users/[login].tsx:70 |
| . | islands/UsersTable.tsx::UsersTable | islands/UsersTable.tsx:45 | routes/dashboard/users.tsx:34 |
| . | islands/Chart.tsx | islands/Chart.tsx:2 | routes/dashboard/stats.tsx:62 |

### plugin

| name | module | what | at | symbol |
| --- | --- | --- | --- | --- |
| ga4 | . | Google Analytics 4 Measurement Protocol plugin | fresh.config.ts:12 |  |
| kv-oauth | . | Registers /signin, /callback, and /signout GitHub OAuth routes | fresh.config.ts:13 | plugins/kv_oauth.ts |
| session | . | Resolves sessionUser on / and guards /account, /dashboard, /api/me, and /api/vote | fresh.config.ts:14 | plugins/session.ts |
| tailwind | . | Compiles Tailwind CSS classes from routes, islands, and components | fresh.config.ts:15 |  |
| error-handling | . | Redirects UnauthorizedError on pages to /signin and converts API errors to HTTP status responses | fresh.config.ts:16 | plugins/error_handling.ts |
| security-headers | . | Sets HTTP security headers on non-API HTML routes | fresh.config.ts:17 | plugins/security_headers.ts |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| . | plugins/session.ts::setSessionState | plugins/session.ts:23 | before every route under / to populate ctx.state.sessionUser from site-session cookie |
| . | plugins/session.ts::ensureSignedIn | plugins/session.ts:42 | before /account, /dashboard, /api/me, and /api/vote to enforce authentication |
| . | plugins/error_handling.ts | plugins/error_handling.ts:31 | around every route under / to catch UnauthorizedError and redirect to /signin |
| . | plugins/error_handling.ts::toErrorStatus | plugins/error_handling.ts:46 | around every route under /api to map NotFound, UnauthorizedError, and BadRequestError via toErrorStatus to HTTP status responses |
| . | middlewares/security_headers.ts | middlewares/security_headers.ts:4 | on non-API route responses to add HSTS, Referrer-Policy, X-Content-Type-Options, X-Frame-Options, and X-XSS-Protection |

### action

| label | in | at | does | handler |
| --- | --- | --- | --- | --- |
| Logo | components/Header.tsx | components/Header.tsx:28 | GET / |  |
| Navigation menu toggle | components/Header.tsx | components/Header.tsx:38 | toggles mobile navigation drawer checkbox |  |
| Dashboard | components/Header.tsx | components/Header.tsx:62 | GET /dashboard |  |
| Pricing | components/Header.tsx | components/Header.tsx:70 | GET /pricing (when Stripe is enabled) |  |
| Account | components/Header.tsx | components/Header.tsx:79 | GET /account (signed-in users) |  |
| Sign in | components/Header.tsx | components/Header.tsx:86 | GET /signin (visitors) |  |
| Submit | components/Header.tsx | components/Header.tsx:92 | GET /submit |  |
| Blog | components/Footer.tsx | components/Footer.tsx:58 | GET /blog |  |
| RSS Feed | components/Footer.tsx | components/Footer.tsx:63 | GET /feed |  |
| Discord | components/Footer.tsx | components/Footer.tsx:67 | opens https://discord.gg/deno |  |
| GitHub repo | components/Footer.tsx | components/Footer.tsx:76 | opens https://github.com/denoland/saaskit |  |
| Made with Fresh | components/Footer.tsx | components/Footer.tsx:84 | opens https://fresh.deno.dev |  |
| Submit your project | islands/ItemsList.tsx | islands/ItemsList.tsx:23 | GET /submit (when list is empty) |  |
| Sign in to vote (▲) | islands/ItemsList.tsx | islands/ItemsList.tsx:76 | GET /signin (visitors) |  |
| Upvote (▲) | islands/ItemsList.tsx | islands/ItemsList.tsx:48 | POST /api/vote?item_id=<id> | islands/ItemsList.tsx::VoteButton |
| Item link | islands/ItemsList.tsx | islands/ItemsList.tsx:94 | opens external submitted project URL |  |
| Author username | islands/ItemsList.tsx | islands/ItemsList.tsx:113 | GET /users/:login |  |
| Load more (items) | islands/ItemsList.tsx | islands/ItemsList.tsx:188 | GET /api/items?cursor=... or /api/users/:login/items?cursor=... | islands/ItemsList.tsx::ItemsList |
| Sign in to submit | routes/submit.tsx | routes/submit.tsx:122 | GET /signin (visitors) |  |
| Submit project form | routes/submit.tsx | routes/submit.tsx:77 | POST /submit |  |
| GitHub profile icon | routes/users/[login].tsx | routes/users/[login].tsx:26 | opens https://github.com/{login} |  |
| Go to my profile | routes/account/index.tsx | routes/account/index.tsx:29 | GET /users/:login |  |
| Upgrade / Manage | routes/account/index.tsx | routes/account/index.tsx:50 | GET /account/upgrade or GET /account/manage (when Stripe is enabled) |  |
| Sign out | routes/account/index.tsx | routes/account/index.tsx:60 | GET /signout?success_url=/ |  |
| Manage (Free card) | routes/pricing.tsx | routes/pricing.tsx:46 | GET /account/manage |  |
| Manage (Premium card) | routes/pricing.tsx | routes/pricing.tsx:102 | GET /account/manage |  |
| Upgrade (Premium card) | routes/pricing.tsx | routes/pricing.tsx:110 | GET /account/upgrade |  |
| Andy / Asher links | routes/pricing.tsx | routes/pricing.tsx:142 | GET /users/lambtron and GET /users/iuioiua |  |
| Contact us | routes/pricing.tsx | routes/pricing.tsx:153 | opens mailto:andy@deno.com |  |
| Stats / Users dashboard tabs | components/TabsBar.tsx | components/TabsBar.tsx:15 | GET /dashboard/stats or GET /dashboard/users via Fresh Partials |  |
| User row link | islands/UsersTable.tsx | islands/UsersTable.tsx:19 | GET /users/:login |  |
| Load more (users) | islands/UsersTable.tsx | islands/UsersTable.tsx:88 | GET /api/users?cursor=... | islands/UsersTable.tsx::UsersTable |
| Blog post card | routes/blog/index.tsx | routes/blog/index.tsx:9 | GET /blog/:slug |  |
| Share on Facebook / LinkedIn / Reddit / Twitter | components/Share.tsx | components/Share.tsx:23 | opens external social share dialogs |  |
| Return home (404) | routes/_404.tsx | routes/_404.tsx:8 | GET / |  |
| Return home (500) | routes/_500.tsx | routes/_500.tsx:10 | GET / |  |

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| . | main.ts | main.ts:21 | production entry point (deno task preview, Deno Deploy) |
| . | dev.ts | dev.ts:7 | development and build entry point (deno task start, deno task build) |

### command

| module | what | symbol | at |
| --- | --- | --- | --- |
| . | deno task init:stripe | tasks/init_stripe.ts::main | tasks/init_stripe.ts:55 |
| . | deno task db:dump | tasks/db_dump.ts | tasks/db_dump.ts:18 |
| . | deno task db:restore | tasks/db_restore.ts | tasks/db_restore.ts:28 |
| . | deno task db:seed | tasks/db_seed.ts | tasks/db_seed.ts:21 |
| . | deno task db:migrate | tasks/db_migrate.ts | tasks/db_migrate.ts:1 |
| . | deno task db:reset | tasks/db_reset.ts | tasks/db_reset.ts:4 |
| . | deno task check:license | tasks/check_license.ts | tasks/check_license.ts:26 |

### event

| module | what | symbol | at |
| --- | --- | --- | --- |
| . | keydown Space/Enter on mobile navigation label | components/Header.tsx::Header | components/Header.tsx:52 |
| . | useEffect on mount loading voted items and first page of items | islands/ItemsList.tsx::ItemsList | islands/ItemsList.tsx:156 |
| . | useEffect on mount loading first page of users | islands/UsersTable.tsx::UsersTable | islands/UsersTable.tsx:67 |

### test

| name | module | at | symbol | runner |
| --- | --- | --- | --- | --- |
| [db] items | . | utils/db_test.ts:25 | utils/db_test.ts | deno test |
| [db] user | . | utils/db_test.ts:56 | utils/db_test.ts | deno test |
| [db] votes | . | utils/db_test.ts:96 | utils/db_test.ts | deno test |
| [db] getAreVotedByUser() | . | utils/db_test.ts:126 | utils/db_test.ts | deno test |
| [display] timeAgo() | . | utils/display_test.ts:6 | utils/display_test.ts | deno test |
| [display] formatCurrency() | . | utils/display_test.ts:28 | utils/display_test.ts | deno test |
| [plugins] getGitHubUser() | . | utils/github_test.ts:9 | utils/github_test.ts | deno test |
| [http] redirect() defaults | . | utils/http_test.ts:8 | utils/http_test.ts | deno test |
| [http] redirect() | . | utils/http_test.ts:18 | utils/http_test.ts | deno test |
| [http] getCursor() | . | utils/http_test.ts:29 | utils/http_test.ts | deno test |
| [http] fetchValues() | . | utils/http_test.ts:34 | utils/http_test.ts | deno test |
| [blog] getPost() | . | utils/posts_test.ts:6 | utils/posts_test.ts | deno test |
| [blog] getPosts() | . | utils/posts_test.ts:15 | utils/posts_test.ts | deno test |
| [stripe] assertIsPrice() | . | utils/stripe_test.ts:5 | utils/stripe_test.ts | deno test |
| [e2e] security headers | . | e2e_test.ts:101 | e2e_test.ts | deno test |
| [e2e] GET / | . | e2e_test.ts:118 | e2e_test.ts | deno test |
| [e2e] GET /callback | . | e2e_test.ts:126 | e2e_test.ts | deno test |
| [e2e] GET /blog | . | e2e_test.ts:204 | e2e_test.ts | deno test |
| [e2e] GET /pricing | . | e2e_test.ts:214 | e2e_test.ts | deno test |
| [e2e] GET /signin | . | e2e_test.ts:228 | e2e_test.ts | deno test |
| [e2e] GET /signout | . | e2e_test.ts:240 | e2e_test.ts | deno test |
| [e2e] GET /dashboard | . | e2e_test.ts:249 | e2e_test.ts | deno test |
| [e2e] GET /dashboard/stats | . | e2e_test.ts:272 | e2e_test.ts | deno test |
| [e2e] GET /dashboard/users | . | e2e_test.ts:297 | e2e_test.ts | deno test |
| [e2e] GET /submit | . | e2e_test.ts:322 | e2e_test.ts | deno test |
| [e2e] GET /feed | . | e2e_test.ts:332 | e2e_test.ts | deno test |
| [e2e] GET /api/items | . | e2e_test.ts:342 | e2e_test.ts | deno test |
| [e2e] POST /submit | . | e2e_test.ts:357 | e2e_test.ts | deno test |
| [e2e] GET /api/items/[id] | . | e2e_test.ts:425 | e2e_test.ts | deno test |
| [e2e] GET /api/users | . | e2e_test.ts:447 | e2e_test.ts | deno test |
| [e2e] GET /api/users/[login] | . | e2e_test.ts:464 | e2e_test.ts | deno test |
| [e2e] GET /api/users/[login]/items | . | e2e_test.ts:487 | e2e_test.ts | deno test |
| [e2e] POST /api/vote | . | e2e_test.ts:516 | e2e_test.ts | deno test |
| [e2e] POST /api/stripe-webhooks | . | e2e_test.ts:592 | e2e_test.ts | deno test |
| [e2e] GET /account | . | e2e_test.ts:767 | e2e_test.ts | deno test |
| [e2e] GET /account/manage | . | e2e_test.ts:808 | e2e_test.ts | deno test |
| [e2e] GET /account/upgrade | . | e2e_test.ts:854 | e2e_test.ts | deno test |
| [e2e] GET /api/me/votes | . | e2e_test.ts:947 | e2e_test.ts | deno test |
| [e2e] GET /welcome | . | e2e_test.ts:975 | e2e_test.ts | deno test |

## 10. Routes and their callers

| kind | module | method | path | from | caller | handler | through |
| --- | --- | --- | --- | --- | --- | --- | --- |
|  | . | GET | / |  | components/Header.tsx:28 | routes/index.tsx |  |
| static logo /logo.webp | . | GET | /* |  | components/Header.tsx:32 |  |  |
|  | . | GET | /dashboard |  | components/Header.tsx:62 | routes/dashboard/index.tsx::handler |  |
|  | . | GET | /pricing |  | components/Header.tsx:70 | routes/pricing.tsx |  |
|  | . | GET | /account |  | components/Header.tsx:79 | routes/account/index.tsx |  |
|  | . | GET | /signin |  | components/Header.tsx:86 | plugins/kv_oauth.ts:34 |  |
|  | . | GET | /submit |  | components/Header.tsx:92 | routes/submit.tsx |  |
|  | . | GET | /blog |  | components/Footer.tsx:58 | routes/blog/index.tsx |  |
|  | . | GET | /feed |  | components/Footer.tsx:63 | routes/feed.ts |  |
| static cover image /cover.png | . | GET | /* |  | components/Head.tsx:21 |  |  |
| static stylesheet /styles.css | . | GET | /* |  | routes/_app.tsx:13 |  |  |
| redirect when GitHub OAuth is not set up | . | GET | /welcome |  | routes/index.tsx:11 | routes/welcome.tsx |  |
| fetch preload | . | GET | /api/items |  | routes/index.tsx:23 | routes/api/items/index.ts::handler |  |
| fetch preload | . | GET | /api/me/votes |  | routes/index.tsx:30 | routes/api/me/votes.ts::handler |  |
|  | . | GET | /api/me/votes |  | islands/ItemsList.tsx:13 | routes/api/me/votes.ts::handler |  |
|  | . | GET | /submit |  | islands/ItemsList.tsx:23 | routes/submit.tsx |  |
|  | . | POST | /api/vote |  | islands/ItemsList.tsx:39 | routes/api/vote.ts::handler |  |
|  | . | GET | /signin |  | islands/ItemsList.tsx:76 | plugins/kv_oauth.ts:34 |  |
|  | . | GET | /users/:login |  | islands/ItemsList.tsx:113 | routes/users/[login].tsx |  |
|  | . | GET | /api/items | routes/index.tsx:36 | islands/ItemsList.tsx:143 | routes/api/items/index.ts::handler | utils/http.ts::fetchValues |
|  | . | GET | /api/users/:login/items | routes/users/[login].tsx:70 | islands/ItemsList.tsx:143 | routes/api/users/[login]/items.ts::handler | utils/http.ts::fetchValues |
| redirect with ?error on invalid form input | . | GET | /submit |  | routes/submit.tsx:33 | routes/submit.tsx |  |
| redirect after item creation | . | GET | / |  | routes/submit.tsx:43 | routes/index.tsx |  |
|  | . | POST | /submit |  | routes/submit.tsx:77 | routes/submit.tsx::handler |  |
|  | . | GET | /signin |  | routes/submit.tsx:122 | plugins/kv_oauth.ts:34 |  |
| fetch preload | . | GET | /api/users/:login/items |  | routes/users/[login].tsx:54 | routes/api/users/[login]/items.ts::handler |  |
| fetch preload | . | GET | /api/me/votes |  | routes/users/[login].tsx:61 | routes/api/me/votes.ts::handler |  |
|  | . | GET | /users/:login |  | routes/account/index.tsx:29 | routes/users/[login].tsx |  |
| dynamic link when user is not subscribed | . | GET | /account/upgrade |  | routes/account/index.tsx:50 | routes/account/upgrade.ts |  |
| dynamic link when user is subscribed | . | GET | /account/manage |  | routes/account/index.tsx:50 | routes/account/manage.ts |  |
|  | . | GET | /signout |  | routes/account/index.tsx:60 | plugins/kv_oauth.ts:67 |  |
| Stripe Billing Portal return_url | . | GET | /account |  | routes/account/manage.ts:15 | routes/account/index.tsx |  |
| Stripe Checkout success_url | . | GET | /account |  | routes/account/upgrade.ts:21 | routes/account/index.tsx |  |
|  | . | GET | /account/manage |  | routes/pricing.tsx:46 | routes/account/manage.ts |  |
|  | . | GET | /account/manage |  | routes/pricing.tsx:102 | routes/account/manage.ts |  |
|  | . | GET | /account/upgrade |  | routes/pricing.tsx:110 | routes/account/upgrade.ts |  |
|  | . | GET | /users/:login |  | routes/pricing.tsx:142 | routes/users/[login].tsx |  |
|  | . | GET | /users/:login |  | routes/pricing.tsx:143 | routes/users/[login].tsx |  |
| redirect | . | GET | /dashboard/stats |  | routes/dashboard/index.tsx:7 | routes/dashboard/stats.tsx |  |
|  | . | GET | /dashboard/stats |  | routes/dashboard/stats.tsx:52 | routes/dashboard/stats.tsx | components/TabsBar.tsx:15 |
|  | . | GET | /dashboard/users |  | routes/dashboard/stats.tsx:55 | routes/dashboard/users.tsx | components/TabsBar.tsx:15 |
| fetch preload | . | GET | /api/users |  | routes/dashboard/users.tsx:17 | routes/api/users/index.ts::handler |  |
|  | . | GET | /dashboard/stats |  | routes/dashboard/users.tsx:25 | routes/dashboard/stats.tsx | components/TabsBar.tsx:15 |
|  | . | GET | /dashboard/users |  | routes/dashboard/users.tsx:28 | routes/dashboard/users.tsx | components/TabsBar.tsx:15 |
|  | . | GET | /users/:login |  | islands/UsersTable.tsx:19 | routes/users/[login].tsx |  |
|  | . | GET | /api/users | routes/dashboard/users.tsx:34 | islands/UsersTable.tsx:54 | routes/api/users/index.ts::handler | utils/http.ts::fetchValues |
|  | . | GET | /blog/:slug |  | routes/blog/index.tsx:9 | routes/blog/[slug].tsx |  |
|  | . | GET | / |  | routes/_404.tsx:8 | routes/index.tsx |  |
|  | . | GET | / |  | routes/_500.tsx:10 | routes/index.tsx |  |
| redirect on UnauthorizedError for HTML routes | . | GET | /signin |  | plugins/error_handling.ts:36 | plugins/kv_oauth.ts:34 |  |

## 11. Calls to external services

| method | path | to | what | caller | used_by |
| --- | --- | --- | --- | --- | --- |
|  |  | github.oauth | redirects browser to GitHub OAuth authorization endpoint | plugins/kv_oauth.ts:34 |  |
|  |  | github.oauth | exchanges authorization code for GitHub OAuth tokens via deno_kv_oauth | plugins/kv_oauth.ts:39 |  |
| GET | /user | github | fetches authenticated GitHub user login and email with Bearer token | utils/github.ts:35 | plugins/kv_oauth.ts:44 |
| GET |  | github | browser image request to avatars.githubusercontent.com/{login}?s={2*size} | components/GitHubAvatarImg.tsx:17 | islands/ItemsList.tsx:108, islands/UsersTable.tsx:16, routes/account/index.tsx:17, routes/users/[login].tsx:19 |
|  |  | stripe | creates a Stripe customer for a newly signed-in user when Stripe is enabled | plugins/kv_oauth.ts:54 |  |
|  |  | stripe | lists active Stripe products with expanded default_price | routes/pricing.tsx:166 |  |
|  |  | stripe | creates a Stripe Checkout subscription session and redirects the browser | routes/account/upgrade.ts:20 |  |
|  |  | stripe | creates a Stripe Billing Portal session and redirects the browser | routes/account/manage.ts:13 |  |
|  |  | stripe | creates the Premium $5/month recurring product and price | tasks/init_stripe.ts:11 |  |
|  |  | stripe | creates the default Stripe Billing Portal configuration | tasks/init_stripe.ts:29 |  |
|  |  | google.analytics | sends server-side GA4 Measurement Protocol hits via fresh_ga4 when GA4_MEASUREMENT_ID is set | fresh.config.ts:12 |  |
| GET | /v0/topstories.json | Hacker News API | fetches top story IDs for local database seeding | tasks/db_seed.ts:21 |  |
| GET | /v0/item/{id}.json | Hacker News API | fetches individual Hacker News story payloads for seeding | tasks/db_seed.ts:27 |  |
|  |  | docker-hub | pulls denoland/deno base image at container build time | Dockerfile:1 |  |
|  |  | codecov | uploads coverage/lcov.info in CI | .github/workflows/ci.yml:35 |  |
|  |  | denodeploy | deploys ./main.ts bundle to Deno Deploy project saaskit | .github/workflows/deploy.yml:31 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | through |
| --- | --- | --- | --- | --- | --- | --- |
| deno-kv/items | Deno KV key prefix ["items", id] | utils/db.ts:77 | entità | utils/db.ts::createItem, utils/db.ts::createVote, tasks/db_restore.ts:38, tasks/db_reset.ts:8 | utils/db.ts::getItem, utils/db.ts::listItems, utils/db.ts::createVote, tasks/db_dump.ts:19 | `{"writes": ["routes/submit.tsx::handler", "routes/api/vote.ts::handler", "tasks/db_seed.ts:47"], "reads": ["routes/api/items/index.ts::handler", "routes/api/items/[id].ts::handler", "routes/api/vote.ts::handler"]}` |
| deno-kv/items_by_user | Deno KV secondary index ["items_by_user", userLogin, id] | utils/db.ts:78 | entità | utils/db.ts::createItem, utils/db.ts::createVote, tasks/db_restore.ts:38, tasks/db_reset.ts:8 | utils/db.ts::listItemsByUser, tasks/db_dump.ts:19 | `{"writes": ["routes/submit.tsx::handler", "routes/api/vote.ts::handler", "tasks/db_seed.ts:47"], "reads": ["routes/api/users/[login]/items.ts::handler"]}` |
| deno-kv/users | Deno KV key prefix ["users", login] | utils/db.ts:269 | entità | utils/db.ts::createUser, utils/db.ts::updateUser, utils/db.ts::updateUserSession, tasks/db_restore.ts:38, tasks/db_reset.ts:8 | utils/db.ts::getUser, utils/db.ts::listUsers, utils/db.ts::createVote, tasks/db_dump.ts:19 | `{"writes": ["plugins/kv_oauth.ts:57", "plugins/kv_oauth.ts:59", "routes/api/stripe-webhooks.ts::handler", "tasks/db_seed.ts:54"], "reads": ["plugins/kv_oauth.ts:45", "routes/users/[login].tsx", "routes/api/users/index.ts::handler", "routes/api/users/[login]/index.ts::handler", "routes/api/users/[login]/items.ts::handler", "routes/api/vote.ts::handler"]}` |
| deno-kv/users_by_session | Deno KV secondary index ["users_by_session", sessionId] | utils/db.ts:270 | entità | utils/db.ts::createUser, utils/db.ts::updateUser, utils/db.ts::updateUserSession, tasks/db_restore.ts:38, tasks/db_reset.ts:8 | utils/db.ts::getUserBySession, tasks/db_dump.ts:19 | `{"writes": ["plugins/kv_oauth.ts:57", "plugins/kv_oauth.ts:59", "routes/api/stripe-webhooks.ts::handler", "tasks/db_seed.ts:54"], "reads": ["plugins/session.ts::setSessionState"]}` |
| deno-kv/users_by_stripe_customer | Deno KV secondary index ["users_by_stripe_customer", stripeCustomerId] | utils/db.ts:280 | entità | utils/db.ts::createUser, utils/db.ts::updateUser, utils/db.ts::updateUserSession, tasks/db_restore.ts:38, tasks/db_reset.ts:8 | utils/db.ts::getUserByStripeCustomer, tasks/db_dump.ts:19 | `{"writes": ["plugins/kv_oauth.ts:57", "plugins/kv_oauth.ts:59", "routes/api/stripe-webhooks.ts::handler", "tasks/db_seed.ts:54"], "reads": ["routes/api/stripe-webhooks.ts::handler"]}` |
| deno-kv/items_voted_by_user | Deno KV key prefix ["items_voted_by_user", userLogin, itemId] | utils/db.ts:183 | entità | utils/db.ts::createVote, tasks/db_restore.ts:38, tasks/db_reset.ts:8 | utils/db.ts::listItemsVotedByUser, utils/db.ts::getAreVotedByUser, tasks/db_dump.ts:19 | `{"writes": ["routes/api/vote.ts::handler"], "reads": ["routes/api/me/votes.ts::handler"]}` |
| deno-kv/users_voted_for_item | Deno KV key prefix ["users_voted_for_item", itemId, userLogin] | utils/db.ts:188 | entità | utils/db.ts::createVote, tasks/db_restore.ts:38, tasks/db_reset.ts:8 | tasks/db_dump.ts:19 | `{"writes": ["routes/api/vote.ts::handler"]}` |
| cookie/site-session | browser session cookie managed by deno_kv_oauth | plugins/session.ts:32, e2e_test.ts:264 | entità | plugins/kv_oauth.ts:39, plugins/kv_oauth.ts:67 | plugins/session.ts::setSessionState |  |
| files/posts | Markdown blog posts with YAML front matter in ./posts | utils/posts.ts:40, posts/first-post.md, posts/second-post.md | filesystem |  | utils/posts.ts::getPost, utils/posts.ts::getPosts | `{"reads": ["routes/blog/index.tsx", "routes/blog/[slug].tsx", "routes/feed.ts"]}` |
| files/static | static CSS and image assets in ./static | static/styles.css, static/logo.webp, static/cover.png, static/favicon.ico | filesystem |  | routes/_app.tsx:13, components/Header.tsx:32, components/Head.tsx:21, routes/feed.ts:18 |  |
| files/backup.json | JSON KV backup file passed on CLI to db:restore (gitignored) | .gitignore:6, tasks/db_restore.ts:31 | filesystem | tasks/db_dump.ts:22 | tasks/db_restore.ts:31 |  |

## 13. Configuration

| kind | declared_in | key | reads | note | value |
| --- | --- | --- | --- | --- | --- |
|  | .example.env:1, docker-compose.yml:10, .github/workflows/deploy.yml:13 | GITHUB_CLIENT_ID | plugins/kv_oauth.ts:34, plugins/kv_oauth.ts:41, utils/github.ts:7 | read inside deno_kv_oauth createGitHubOAuthConfig() |  |
|  | .example.env:2, docker-compose.yml:11, .github/workflows/deploy.yml:14 | GITHUB_CLIENT_SECRET | plugins/kv_oauth.ts:34, plugins/kv_oauth.ts:41, utils/github.ts:7 | read inside deno_kv_oauth createGitHubOAuthConfig() |  |
|  | docker-compose.yml:12, utils/stripe.ts:5 | STRIPE_SECRET_KEY | utils/stripe.ts:5, utils/stripe.ts:8 |  |  |
|  | docker-compose.yml:13, routes/api/stripe-webhooks.ts:27 | STRIPE_WEBHOOK_SECRET | routes/api/stripe-webhooks.ts:27 |  |  |
|  | docker-compose.yml:14, utils/stripe.ts:13 | STRIPE_PREMIUM_PLAN_PRICE_ID | utils/stripe.ts:12 |  |  |
|  | deno.json:11, utils/db.ts:7 | DENO_KV_PATH | utils/db.ts:13 |  |  |
|  | docker-compose.yml:9, README.md:243 | DENO_DEPLOYMENT_ID |  | read by Fresh internally for asset caching in Docker deployments |  |
|  | README.md:282 | GA4_MEASUREMENT_ID | fresh.config.ts:12 | read inside fresh_ga4 ga4Plugin() |  |
| literal constant | utils/constants.ts:2 | SITE_NAME | components/Head.tsx:18, components/Header.tsx:33, components/Footer.tsx:55, routes/feed.ts:7 |  | Deno Hunt (Beta) |
| literal constant | utils/constants.ts:3 | SITE_DESCRIPTION | components/Head.tsx:19, tasks/init_stripe.ts:50 |  | Discover new Deno projects. Share your own. |
| local environment file loaded by Deno --env, gitignored | deno.json:4, deno.json:10, .gitignore:1 | .env |  |  |  |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | env | runner | scope | needs | note | in_daodan | shell | interactive | port | port_in | surface | before | whole_system | from_docs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | . |  | . | deno, test, -A, --parallel, --coverage | project | dichiarato | deno.json:11 | DENO_KV_PATH=:memory: deno test -A --parallel --coverage | Runs unit tests in utils/*_test.ts and in-process Fresh HTTP end-to-end tests in e2e_test.ts on an in-memory Deno KV store with coverage. | `{"DENO_KV_PATH": ":memory:"}` | deno test | integration | `{"env": [{"name": "DENO_KV_PATH", "at": "deno.json:11"}], "tools": [{"name": "deno", "at": "deno.json:11"}]}` | e2e_test.ts stubs GitHub and Stripe calls and sets random env values in setupEnv(), so no external service is required. | not measured |  |  |  |  |  |  |  |  |
| tests | . |  | . | deno, fmt, --check, &&, deno, lint, &&, deno, task, check:license, --check, &&, deno, task, check:types, &&, deno, task, test | project | dichiarato | deno.json:14 | deno fmt --check && deno lint | Project task deno task ok: checks formatting, linting, MIT license headers, and TypeScript types, then runs deno task test. |  | deno test | integration | `{"tools": [{"name": "deno", "at": "deno.json:14"}]}` |  | not measured | yes |  |  |  |  |  |  |  |
| tests | . |  | . | deno, task, ok | ci | dichiarato | .github/workflows/ci.yml:32 | run: deno task ok | CI verification step running formatting, linting, license check, type check, and tests on Ubuntu, Windows, and macOS. |  | deno test | integration | `{"tools": [{"name": "deno", "at": ".github/workflows/ci.yml:25"}]}` |  | not measured |  |  |  |  |  |  |  |  |
| prepares | . |  | . | deno, cache, main.ts | project | dichiarato | Dockerfile:7 | RUN deno cache main.ts | Downloads and caches Deno dependencies reachable from main.ts inside the container image. |  |  |  | `{"files": [{"name": "deno.json", "at": "Dockerfile:4"}], "tools": [{"name": "deno", "at": "Dockerfile:1"}]}` |  | not measured |  |  |  |  |  |  |  |  |
| prepares | . |  | . | deno, run, --allow-read, --allow-env, --allow-net, --env, tasks/init_stripe.ts | project | dichiarato | deno.json:4 | tasks/init_stripe.ts | Project task deno task init:stripe: creates the Premium $5/month product and default Billing Portal configuration in Stripe. |  |  |  | `{"services": [{"name": "Stripe", "at": "tasks/init_stripe.ts:11"}], "env": [{"name": "STRIPE_SECRET_KEY", "at": "utils/stripe.ts:5"}], "tools": [{"name": "deno", "at": "deno.json:4"}]}` |  | not measured |  |  |  |  |  |  |  |  |
| prepares | . |  | . | deno, run, --allow-read, --allow-env, --allow-net, tasks/db_seed.ts | project | dichiarato | deno.json:7 | tasks/db_seed.ts | Project task deno task db:seed: populates Deno KV with top stories and author users fetched from the Hacker News API. |  |  |  | `{"services": [{"name": "Hacker News API", "at": "tasks/db_seed.ts:7"}], "tools": [{"name": "deno", "at": "deno.json:7"}]}` |  | not measured |  |  |  |  |  |  |  |  |
| prepares | . |  | . | deno, run, --allow-read, --allow-env, tasks/db_restore.ts | project | dichiarato | deno.json:6 | tasks/db_restore.ts | Project task deno task db:restore: prompts for confirmation and restores Deno KV entries from a JSON backup file argument. |  |  |  | `{"tools": [{"name": "deno", "at": "deno.json:6"}]}` |  | not measured |  | yes |  |  |  |  |  |  |
| prepares | . |  | . | deno, run, --allow-read, --allow-env, --allow-net, tasks/db_migrate.ts | project | dichiarato | deno.json:8 | tasks/db_migrate.ts | Project task deno task db:migrate: entry point for Deno KV migrations (currently a comment-only placeholder). |  |  |  | `{"tools": [{"name": "deno", "at": "deno.json:8"}]}` |  | not measured |  |  |  |  |  |  |  |  |
| builds | . |  | . | deno, run, -A, dev.ts, build | project | dichiarato | deno.json:16 | deno run -A dev.ts build | Project task deno task build: compiles Fresh production bundles and islands into _fresh/. |  |  |  | `{"tools": [{"name": "deno", "at": "deno.json:16"}]}` |  | not measured |  |  |  |  |  |  |  |  |
| builds | . |  | . | deno, task, build | ci | dichiarato | .github/workflows/deploy.yml:28 | run: deno task build | Deploy workflow build step compiling Fresh production assets before uploading to Deno Deploy. |  |  |  | `{"env": [{"name": "GITHUB_CLIENT_ID", "at": ".github/workflows/deploy.yml:13"}, {"name": "GITHUB_CLIENT_SECRET", "at": ".github/workflows/deploy.yml:14"}], "tools": [{"name": "deno", "at": ".github/workflows/deploy.yml:25"}]}` |  | not measured |  |  |  |  |  |  |  |  |
| builds | . |  | . | docker, build, . | convention | dichiarato | Dockerfile:1 | FROM denoland/deno | Builds the Docker container image of the Fresh web application. |  |  |  | `{"tools": [{"name": "docker", "at": "Dockerfile:1"}]}` |  | not measured |  |  |  |  |  |  |  |  |
| starts | . | Web app | . | deno, run, -A, --watch=static/,routes/, --env, dev.ts | project | dichiarato | deno.json:10 | deno run -A --watch=static/,routes/ --env dev.ts | Project task deno task start: starts the Fresh development server with file watching and .env loading on port 8000. |  |  |  | `{"env": [{"name": "GITHUB_CLIENT_ID", "at": ".example.env:1"}, {"name": "GITHUB_CLIENT_SECRET", "at": ".example.env:2"}], "tools": [{"name": "deno", "at": "deno.json:10"}]}` | Starts even without GitHub OAuth credentials, redirecting / to /welcome until GITHUB_CLIENT_ID and GITHUB_CLIENT_SECRET are set; Stripe and GA4 are optional. | not measured |  |  | 8000 | README.md:54 | web |  |  |  |
| starts | . | Web app | . | deno, run, -A, main.ts | project | dichiarato | deno.json:17 | deno run -A main.ts | Project task deno task preview: runs the built production Fresh server from main.ts on port 8000. |  |  |  | `{"tools": [{"name": "deno", "at": "deno.json:17"}]}` |  | not measured |  |  | 8000 | README.md:54 | web | `[{"root": ".", "argv": ["deno", "run", "-A", "dev.ts", "build"], "declared_in": "deno.json:16"}]` |  |  |
| starts | . | Web app | . | deno, task, start | project | dichiarato | Dockerfile:8 | CMD ["task", "start"] | Container CMD starting the Fresh server inside the denoland/deno image on port 8000. |  |  |  | `{"tools": [{"name": "deno", "at": "Dockerfile:1"}]}` |  | not measured |  |  | 8000 | Dockerfile:2 | web | `[{"root": ".", "argv": ["deno", "cache", "main.ts"], "declared_in": "Dockerfile:7"}]` |  |  |
| starts |  | Web app | . | docker, compose, up | convention | dichiarato | docker-compose.yml:4 | web: | Builds and starts the whole containerized web app with its built-in Deno KV runtime on port 8000. |  |  |  | `{"env": [{"name": "DENO_DEPLOYMENT_ID", "at": "docker-compose.yml:9"}, {"name": "GITHUB_CLIENT_ID", "at": "docker-compose.yml:10"}, {"name": "GITHUB_CLIENT_SECRET", "at": "docker-compose.yml:11"}, {"name": "STRIPE_SECRET_KEY", "at": "docker-compose.yml:12"}, {"name": "STRIPE_WEBHOOK_SECRET", "at": "docker-compose.yml:13"}, {"name": "STRIPE_PREMIUM_PLAN_PRICE_ID", "at": "docker-compose.yml:14"}], "tools": [{"name": "docker", "at": "docker-compose.yml:5"}]}` |  | not measured |  |  | 8000 | docker-compose.yml:16 | web |  | yes |  |
| prepares | . |  | . | stripe, listen, --forward-to, localhost:8000/api/stripe-webhooks, --events=customer.subscription.created,customer.subscription.deleted | project | dichiarato | README.md:105 | stripe listen --forward-to localhost:8000/api/stripe-webhooks | Optional Stripe CLI webhook listener forwarding subscription events to the local Fresh server. |  |  |  | `{"tools": [{"name": "stripe", "at": "README.md:80"}]}` |  | not measured |  |  |  |  |  |  |  | yes |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | port | port_in | surface | rests_on | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | . | Web app | . | deno, run, --inspect, -A, --watch=static/,routes/, --env, dev.ts | proposal | proposto | Starts the Fresh development server with the Deno V8 inspector enabled for debugger attachment. | No debug command is declared; Deno supports the V8 inspector flag --inspect in front of the declared start command. | 8000 | README.md:54 | web | deno.json:10, dev.ts:7, README.md:54 | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GITHUB_CLIENT_ID | GitHub OAuth application client ID read internally by deno_kv_oauth. | no | . | starts, builds, release | plugins/kv_oauth.ts:34, plugins/kv_oauth.ts:41, utils/github.ts:7 | no | GitHub OAuth sign-in and home feed access (redirects / to /welcome when unset) |  | `[{"where": "template", "at": ".example.env:1", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:10", "how": "reference"}, {"where": "ci", "at": ".github/workflows/deploy.yml:13", "how": "secret"}, {"where": "docs", "at": "README.md:59", "how": "empty"}]` |
| GITHUB_CLIENT_SECRET | GitHub OAuth application client secret read internally by deno_kv_oauth. | yes | . | starts, builds, release | plugins/kv_oauth.ts:34, plugins/kv_oauth.ts:41, utils/github.ts:7 | no | GitHub OAuth sign-in and home feed access |  | `[{"where": "template", "at": ".example.env:2", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:11", "how": "reference"}, {"where": "ci", "at": ".github/workflows/deploy.yml:14", "how": "secret"}, {"where": "docs", "at": "README.md:64", "how": "empty"}]` |
| STRIPE_SECRET_KEY | Stripe API secret key enabling Stripe billing integration across the app and init:stripe task. | yes | . | starts, prepares | utils/stripe.ts:5, utils/stripe.ts:8 | no | Stripe billing, pricing page, checkout/portal routes, webhooks, and init:stripe task |  | `[{"where": "compose", "at": "docker-compose.yml:12", "how": "reference"}, {"where": "docs", "at": "README.md:92", "how": "empty"}]` |
| STRIPE_PREMIUM_PLAN_PRICE_ID | Stripe recurring Price ID for the Premium Plan used when creating Checkout sessions. | no | . | starts | utils/stripe.ts:12 | no | Stripe Checkout subscription upgrade (/account/upgrade) |  | `[{"where": "compose", "at": "docker-compose.yml:14", "how": "reference"}, {"where": "docs", "at": "README.md:100", "how": "empty"}]` |
| STRIPE_WEBHOOK_SECRET | Signing secret verifying incoming Stripe webhook signatures. | yes | . | starts | routes/api/stripe-webhooks.ts:27 | no | Stripe webhook signature verification (/api/stripe-webhooks) |  | `[{"where": "compose", "at": "docker-compose.yml:13", "how": "reference"}, {"where": "docs", "at": "README.md:109", "how": "empty"}]` |
| DENO_KV_PATH | Optional path passed to Deno.openKv(); defaults to Deno's local KV store when unset and :memory: in tests. | no | . | starts, tests, prepares | utils/db.ts:13 | no | custom local file, :memory:, or remote KV Connect database path |  | `[{"where": "script", "at": "deno.json:11", "how": "literal"}]` |
| DENO_DEPLOYMENT_ID | Commit hash or deployment ID read internally by Fresh to enable asset caching outside Deno Deploy. | no | . | starts | docker-compose.yml:9 | no | Fresh static asset caching in Docker deployments |  | `[{"where": "compose", "at": "docker-compose.yml:9", "how": "reference"}, {"where": "docs", "at": "README.md:243", "how": "empty"}]` |
| GA4_MEASUREMENT_ID | Optional Google Analytics 4 measurement ID read internally by fresh_ga4. | no | . | starts | fresh.config.ts:12 | no | Google Analytics 4 event reporting |  | `[{"where": "docs", "at": "README.md:282", "how": "empty"}]` |

## 17. Logins

| unit | interface | method | has | what | external | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| . | Web app | external provider | path: "/signin" | Users sign in through GitHub OAuth 2.0 via /signin and /callback, receiving a site-session cookie verified by plugins/session.ts. | GitHub OAuth | plugins/kv_oauth.ts:33 | plugins/session.ts:32 | `{"from": "external", "env": ["GITHUB_CLIENT_ID", "GITHUB_CLIENT_SECRET"], "at": "plugins/kv_oauth.ts:34", "documented_in": "README.md:51"}` | Project submission, Project upvoting, User sign-out, Subscription checkout upgrade, Billing portal access, Dashboard stats and users directory view |
| . | Web app | token | getSessionId(req) | In-process e2e tests insert a random User into in-memory Deno KV and send its sessionId via the site-session request cookie. |  | plugins/session.ts:32 | plugins/session.ts:34 | `{"from": "fixture", "env": [], "at": "e2e_test.ts:253"}` | tests of . |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Dashboard routes have no separate administrator role check | plugins/session.ts:76 protects /dashboard with ensureSignedIn only, so any signed-in member can view /dashboard/stats and /dashboard/users; stats chart data (routes/dashboard/stats.tsx:25) and user revenue column (islands/UsersTable.tsx:34) are random placeholders. |
| tasks/db_migrate.ts is currently an empty placeholder | tasks/db_migrate.ts contains only a JSDoc comment with no executable migration code at this commit. |
| deno_kv_oauth internal KV keys and OAuth endpoints live in the external dependency | deno_kv_oauth@v0.9.1 manages OAuth state/PKCE cookies, site-session cookie parsing, and GitHub authorize/token URLs inside the remote module; only the site-session cookie name appears in e2e_test.ts:264. |
| Google Analytics Measurement Protocol details live inside fresh_ga4@0.0.4 | fresh.config.ts:12 calls ga4Plugin() without arguments; the GA4_MEASUREMENT_ID environment variable is only documented in README.md:282. |
| Static repository documentation and editor/git files (.vscode/settings.json, README.md, CONTRIBUTING.md, LICENSE, .gitignore, .gitattributes) | Documentation, editor settings, and git metadata do not participate in runtime flows; they remain covered at the root Deno SaaSKit node. |
| Outbound social sharing and community hyperlinks (Facebook, LinkedIn, Reddit, Twitter/X, Discord, GitHub repo, Fresh badge, mailto:andy@deno.com) | Plain browser anchor links in components/Share.tsx, components/Footer.tsx, and routes/pricing.tsx:153 do not exchange data with external APIs. |
| CI workflow coverage upload references coverage/lcov.info while deno task test runs --coverage without an explicit lcov export step | deno.json:11 runs deno test -A --parallel --coverage and .github/workflows/ci.yml:38 points Codecov at coverage/lcov.info; whether lcov.info is generated depends on the Deno version in CI. |
| No user self-service data deletion/export or outgoing email/notification flows exist | No route or task implements account deletion, personal data export, or transactional email/messaging. |

### Of the graph

| what | class |
| --- | --- |
| Fresh resolves routes from file paths under routes/ (index.tsx, [id].ts, [login].tsx, [slug].tsx) and manifest fresh.gen.ts, while /signin, /callback, and /signout are added dynamically by plugins/kv_oauth.ts | file_based_routing |
| ItemsList and UsersTable islands receive their API endpoint via props and call fetchValues(props.endpoint, cursor), so the fetch call site in utils/http.ts:66 serves /api/items, /api/users/:login/items, and /api/users indirectly | indirect_call |
| routes/account/index.tsx:50 builds /account/${action.toLowerCase()} dynamically to target either /account/upgrade or /account/manage | dynamic_url |
| GET /api/items/:id and GET /api/users/:login have no UI callers in the repository (only README documentation and e2e_test.ts); POST /api/stripe-webhooks and GET /callback are invoked externally by Stripe and GitHub OAuth | no_caller_in_repository |
| utils/db.ts::getAreVotedByUser is exported and unit-tested in utils/db_test.ts:126, and users_voted_for_item KV prefix is written in createVote, but neither has a runtime reader in routes/ (the UI reads /api/me/votes instead) | no_caller_in_repository |
| deno_kv_oauth@v0.9.1 reads GITHUB_CLIENT_ID and GITHUB_CLIENT_SECRET and sets site-session and OAuth state cookies inside the remote dependency; fresh_ga4@0.0.4 reads GA4_MEASUREMENT_ID inside the remote dependency | address_in_library |
| fresh.config.ts:8, routes/blog/[slug].tsx:3, and routes/feed.ts:2 import external modules directly by URL/JSR/npm specifier outside deno.json | dependency_outside_manifest |
| tasks/db_migrate.ts contains only comments and no executable migration logic at this commit | note |
| routes/dashboard/stats.tsx:25 and islands/UsersTable.tsx:34 generate random placeholder numbers rather than reading real analytics or revenue stores | note |
| updateUserSession in utils/db.ts:359 writes the old user object (before sessionId update) to users_by_stripe_customer instead of newUser | note |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| . | No browser-driven UI tests exercise hydrated Preact islands (ItemsList, UsersTable, Chart) | e2e_test.ts calls Fresh's createHandler() directly in-process rather than driving a web browser. | no_ui_tests |
| . | Live browser sign-in cannot be performed without a real GitHub account and OAuth app credentials | Authentication relies exclusively on GitHub OAuth (GITHUB_CLIENT_ID and GITHUB_CLIENT_SECRET); only in-process e2e tests stub the OAuth callback. | no_test_account |
| . | Live Stripe checkout, billing portal, webhooks, and deno task init:stripe require a Stripe account and Stripe CLI | Stripe features require STRIPE_SECRET_KEY, STRIPE_PREMIUM_PLAN_PRICE_ID, and STRIPE_WEBHOOK_SECRET from a Stripe account. | external_account_required |
| . | deno task db:dump (deno.json:5), deno task db:reset (deno.json:9), deno task check:license (deno.json:12), deno task check:types (deno.json:13), deno task update (deno.json:15), deno fmt --check, deno lint (deno.json:14), crate-ci/typos (.github/workflows/ci.yml:29), codecov/codecov-action@v5 (.github/workflows/ci.yml:35), and denoland/deployctl@v1 (.github/workflows/deploy.yml:31) | Backup, reset, formatting, linting, license/type/typo checks, Fresh updater, coverage upload, and Deno Deploy release are outside the five command kinds. | other_kind |
| . | Port 8000 is Fresh's default rather than an explicit CLI flag on deno task start or main.ts | Dockerfile:2, docker-compose.yml:16, and README.md:54 name port 8000, while deno.json:10 and main.ts:21 pass no port option. | not_established |
| . | Executable migration steps of deno task db:migrate | tasks/db_migrate.ts contains only a JSDoc comment and no migration code at this commit. | not_established |
