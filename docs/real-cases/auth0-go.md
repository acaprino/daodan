# Auth0 - Go Web App (`auth0-go`)

Written by `python benchmarks/system-map/case_pages.py` from the references in `benchmarks/project-model/fixtures/real-auth0-go/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/auth0-samples/auth0-golang-web-app |
| commit | c497850bb91f05f452572aac022945ba9d5ab857 |
| licence | MIT |
| why | the smallest case: one external service, Auth0, reached by redirects and by two different client libraries; the same sample written twice, on Gin and on net/http, with nothing joining the two |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 41 |
| flows | 18 |
| flow steps | 96 |
| modules | 3 |
| entry points | 35 |
| routes joined to callers | 22 |
| external calls | 19 |
| stores | 13 |
| declared commands | 34 |
| proposed commands | 3 |
| environment variables | 9 |
| of which secret | 4 |
| logins | 2 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Auth0 - Go Web App | altro |  |  |  | Two independent Go web applications that show sign-in with Auth0, with one browser test run against each of them in CI. | 01-Login, 01-Login-Quickstart, tests, .github | `[{"at": "README.md:1", "has": "Go Web App"}]` |  |  |  |  |  |  |
| Login sample | applicazione |  | Auth0 - Go Web App | Browser | The Gin application that signs a person in with Auth0 through OpenID Connect and shows the profile; pages are rendered on the server. | 01-Login | `[{"at": "01-Login/go.mod:1", "has": "module 01-Login"}, {"at": "01-Login/main.go:26", "has": "0.0.0.0:3000"}]` |  |  |  |  |  |  |
| Login Quickstart | applicazione |  | Auth0 - Go Web App | Browser | The same sign-in sample on the standard library net/http and the go-auth0 SDK, with nothing shared with the Login sample. | 01-Login-Quickstart | `[{"at": "01-Login-Quickstart/go.mod:1", "has": "module myapp"}, {"at": "01-Login-Quickstart/main.go:34", "has": "0.0.0.0:3000"}]` |  |  |  |  |  |  |
| Browser tests | altro |  | Auth0 - Go Web App |  | The Playwright test that signs in through Universal Login, on Chromium and on Firefox, against whichever sample answers on port 3000. | tests | `[{"at": "tests/login.spec.js:3", "has": "Log in using Universal Login"}, {"at": "tests/playwright.config.js:8", "has": "baseURL"}]` |  |  |  |  |  |  |
| Repository automation | altro |  | Auth0 - Go Web App |  | The CI and scan workflows and the settings of the bots that work on the repository. | .github | `[{"at": ".github/workflows/ci.yml:1", "has": "name: CI"}]` |  |  |  |  |  |  |
| Auth0 Example | schermata |  | Login sample | Browser | The home page of the Login sample, with the SignIn button. | 01-Login/web/template/home.html, 01-Login/web/app/home/home.go | `[{"at": "01-Login/web/template/home.html:18", "has": "Auth0 Example"}, {"at": "01-Login/platform/router/router.go:33", "has": "home.Handler"}]` | GET / |  |  |  |  |  |
| Welcome | schermata |  | Login sample | Browser | The page of the signed-in user of the Login sample: picture, nickname and the Logout button. | 01-Login/web/template/user.html, 01-Login/web/app/user/user.go, 01-Login/web/static/js/user.js | `[{"at": "01-Login/web/template/user.html:20", "has": "Welcome"}, {"at": "01-Login/platform/router/router.go:36", "has": "user.Handler"}]` | GET /user |  |  |  |  |  |
| Login sample: sign-in routes | servizio o API |  | Login sample |  | The route that sends the browser to Auth0 and the one Auth0 sends it back to. | 01-Login/web/app/login/login.go, 01-Login/web/app/callback/callback.go | `[{"at": "01-Login/platform/router/router.go:34", "has": "\"/login\""}, {"at": "01-Login/platform/router/router.go:35", "has": "\"/callback\""}]` | GET /login, GET /callback |  |  |  |  |  |
| Login sample: sign-out route | servizio o API |  | Login sample |  | The route that sends the browser to the logout address of Auth0. | 01-Login/web/app/logout/logout.go | `[{"at": "01-Login/platform/router/router.go:37", "has": "\"/logout\""}]` | GET /logout |  |  |  |  |  |
| Login sample: OpenID Connect client | autenticazione |  | Login sample |  | The wrapper of the go-oidc provider and the oauth2 configuration: authorization address, code exchange and check of the ID token. | 01-Login/platform/authenticator | `[{"at": "01-Login/platform/authenticator/auth.go:13", "has": "type Authenticator struct"}]` |  |  |  |  |  |  |
| Login sample: access guard | funzionalità |  | Login sample |  | The middleware of /user that redirects to the home page when the session has no profile. | 01-Login/platform/middleware | `[{"at": "01-Login/platform/middleware/isAuthenticated.go:12", "has": "func IsAuthenticated"}]` |  |  |  |  |  |  |
| Login sample: server | servizio o API |  | Login sample |  | The program entry and the Gin router: loads the environment, builds the client, registers the routes and listens on port 3000. | 01-Login/main.go, 01-Login/platform/router | `[{"at": "01-Login/main.go:13", "has": "func main()"}, {"at": "01-Login/platform/router/router.go:20", "has": "func New("}]` |  |  |  |  |  |  |
| Login sample: session | entità |  | Login sample | Browser | The signed cookie auth-session: the OAuth state, the access token and the profile of the user. | store:01-Login auth-session/state, store:01-Login auth-session/access_token, store:01-Login auth-session/profile | `[{"at": "01-Login/platform/router/router.go:28", "has": "auth-session"}]` |  |  |  |  |  |  |
| Login sample: static files | filesystem |  | Login sample |  | The folder of style sheet, scripts and logo, read from disk and served under /public. | 01-Login/web/static | `[{"at": "01-Login/platform/router/router.go:30", "has": "router.Static(\"/public\""}]` | GET /public/*filepath, HEAD /public/*filepath |  |  |  |  |  |
| Login sample: .env file | filesystem |  | Login sample |  | The file of the Auth0 settings, read at start; the program stops without it. Only its template is in the repository. | 01-Login/.env.example | `[{"at": "01-Login/main.go:14", "has": "godotenv.Load()"}, {"at": "01-Login/.gitignore:1", "has": ".env"}]` |  |  |  |  |  |  |
| Login sample: container image | altro |  | Login sample |  | The image of the Login sample and the two scripts that build and run it. | 01-Login/Dockerfile, 01-Login/.dockerignore, 01-Login/exec.sh, 01-Login/exec.ps1 | `[{"at": "01-Login/Dockerfile:1", "has": "FROM golang"}]` |  |  |  |  |  |  |
| Go + Auth0 | schermata |  | Login Quickstart | Browser | The home page of the Login Quickstart, with the Sign In button; it answers every path no other route takes. | 01-Login-Quickstart/templates/home.html, 01-Login-Quickstart/handlers.go::HomeHandler | `[{"at": "01-Login-Quickstart/templates/home.html:73", "has": "Go + Auth0"}, {"at": "01-Login-Quickstart/main.go:27", "has": "HomeHandler"}]` | * / |  |  |  |  |  |
| Profile | schermata |  | Login Quickstart | Browser | The page of the signed-in user of the Login Quickstart: picture, name, nickname, e-mail and the Sign Out button. | 01-Login-Quickstart/templates/user.html, 01-Login-Quickstart/handlers.go::UserHandler | `[{"at": "01-Login-Quickstart/templates/user.html:6", "has": "Profile"}, {"at": "01-Login-Quickstart/main.go:30", "has": "UserHandler"}]` | * /user |  |  |  |  |  |
| Login Quickstart: sign-in routes | servizio o API |  | Login Quickstart |  | The route that sends the browser to Auth0 and the one Auth0 sends it back to. | 01-Login-Quickstart/handlers.go::LoginHandler, 01-Login-Quickstart/handlers.go::CallbackHandler, 01-Login-Quickstart/handlers.go::generateRandomState | `[{"at": "01-Login-Quickstart/main.go:28", "has": "\"/login\""}, {"at": "01-Login-Quickstart/main.go:29", "has": "\"/callback\""}]` | * /login, * /callback |  |  |  |  |  |
| Login Quickstart: sign-out route | servizio o API |  | Login Quickstart |  | The route that expires the session and sends the browser to the logout address of Auth0. | 01-Login-Quickstart/handlers.go::LogoutHandler | `[{"at": "01-Login-Quickstart/main.go:31", "has": "\"/logout\""}]` | * /logout |  |  |  |  |  |
| Login Quickstart: Auth0 client | autenticazione |  | Login Quickstart |  | The wrapper of the go-auth0 authentication client and the builder of the authorization address. | 01-Login-Quickstart/auth.go | `[{"at": "01-Login-Quickstart/auth.go:13", "has": "type Authenticator struct"}]` |  |  |  |  |  |  |
| Login Quickstart: server | servizio o API |  | Login Quickstart |  | The program entry: loads the environment, sets up the session store and the client, parses the templates, registers the routes and listens on port 3000. | 01-Login-Quickstart/main.go | `[{"at": "01-Login-Quickstart/main.go:13", "has": "func main()"}]` |  |  |  |  |  |  |
| Login Quickstart: session | entità |  | Login Quickstart | Browser | The signed cookie auth-session, valid for one day and hidden from scripts: the OAuth state, the access token and four fields of the profile. | 01-Login-Quickstart/handlers.go::initSessionStore, store:01-Login-Quickstart auth-session/state, store:01-Login-Quickstart auth-session/access_token, store:01-Login-Quickstart auth-session/profile | `[{"at": "01-Login-Quickstart/handlers.go:25", "has": "MaxAge:   86400"}, {"at": "01-Login-Quickstart/handlers.go:34", "has": "auth-session"}]` |  |  |  |  |  |  |
| Login Quickstart: .env file | filesystem |  | Login Quickstart |  | The optional file of the Auth0 settings and of the session key, read at start. Only its template is in the repository. | 01-Login-Quickstart/.env.example | `[{"at": "01-Login-Quickstart/main.go:15", "has": "godotenv.Load()"}, {"at": "01-Login-Quickstart/.gitignore:1", "has": ".env"}]` |  |  |  |  |  |  |
| Login Quickstart: container image | altro |  | Login Quickstart |  | The image of the Login Quickstart and the two scripts that build and run it. | 01-Login-Quickstart/Dockerfile, 01-Login-Quickstart/.dockerignore, 01-Login-Quickstart/exec.sh, 01-Login-Quickstart/exec.ps1 | `[{"at": "01-Login-Quickstart/Dockerfile:1", "has": "FROM golang"}]` |  |  |  |  |  |  |
| CI workflow | altro |  | Repository automation | Github Actions | For each sample: writes its .env, builds its image, starts it and runs the browser test against it. | .github/workflows/ci.yml | `[{"at": ".github/workflows/ci.yml:39", "has": "Build and start app"}]` |  |  |  |  |  |  |
| Semgrep scan | lavoro a orario |  | Repository automation | Github Actions | The static scan of the code on pull requests, on pushes to master or main and on the 1st and 15th of each month. | .github/workflows/semgrep.yml | `[{"at": ".github/workflows/semgrep.yml:10", "has": "cron"}, {"at": ".github/workflows/semgrep.yml:23", "has": "semgrep ci"}]` |  |  |  |  |  |  |
| Dependency update settings | altro |  | Repository automation |  | What Dependabot checks every day: the Go modules of the two samples, minor versions only. | .github/dependabot.yml | `[{"at": ".github/dependabot.yml:3", "has": "gomod"}]` |  |  |  |  |  |  |
| Stale issue settings | altro |  | Repository automation |  | When an issue or a pull request without activity is marked stale (90 days) and closed (7 more). | .github/stale.yml | `[{"at": ".github/stale.yml:4", "has": "daysUntilStale"}]` |  |  |  |  |  |  |
| User | attore | external |  |  | The person who signs in to a sample. |  | `[{"at": "01-Login/web/template/home.html:20", "has": "qsLoginBtn"}]` |  | 01-Login/web/template/home.html:20, 01-Login-Quickstart/templates/home.html:75 |  |  |  |  |
| Developer | attore | external |  |  | The person who builds and runs a sample, or pushes a change of it. |  | `[{"at": "01-Login-Quickstart/README.md:24", "has": "go run ."}]` |  | 01-Login/exec.sh:2, 01-Login-Quickstart/README.md:24 |  |  |  |  |
| Browser | dispositivo | external |  |  | The web browser that shows the pages and keeps the session cookie. |  | `[{"at": "01-Login/web/template/home.html:5", "has": "width=device-width"}, {"at": "tests/playwright.config.js:14", "has": "chromium"}]` |  | 01-Login/web/template/home.html:5, 01-Login-Quickstart/templates/home.html:5, tests/playwright.config.js:14 |  |  |  |  |
| Auth0 | autenticazione | external |  |  | The tenant whose Universal Login signs the person in and that gives the tokens and the profile. |  | `[{"at": "01-Login/platform/authenticator/auth.go:20", "has": "oidc.NewProvider"}, {"at": "01-Login-Quickstart/auth.go:27", "has": "authentication.New("}]` |  | 01-Login/platform/authenticator/auth.go:20, 01-Login/web/app/logout/logout.go:13, 01-Login-Quickstart/auth.go:27, 01-Login-Quickstart/auth.go:48, 01-Login-Quickstart/handlers.go:129 | auth0 | provider | identity provider | browser redirects and API calls |
| jQuery CDN | servizio o API | external |  |  | code.jquery.com, which serves jQuery 3.1.0 to the pages of the Login sample. |  | `[{"at": "01-Login/web/template/user.html:4", "has": "code.jquery.com"}]` |  | 01-Login/web/template/home.html:3, 01-Login/web/template/user.html:4 |  | provider | source of the jQuery script | script loaded by the page |
| BootstrapCDN | servizio o API | external |  |  | maxcdn.bootstrapcdn.com, which serves Bootstrap 3.3.7 and Font Awesome 4.7.0 to the pages of the Login sample. |  | `[{"at": "01-Login/web/template/home.html:8", "has": "maxcdn.bootstrapcdn.com"}]` |  | 01-Login/web/template/home.html:8, 01-Login/web/template/user.html:7 |  | provider | source of the Bootstrap and Font Awesome style sheets | style sheets loaded by the page |
| Cloudup | servizio o API | external |  |  | i.cloudup.com, which serves one image to the home page of the Login sample. |  | `[{"at": "01-Login/web/template/home.html:17", "has": "i.cloudup.com"}]` |  | 01-Login/web/template/home.html:17 |  | provider | host of the logo of the home page | image loaded by the page |
| Github Actions | servizio o API | external |  |  | Runs the CI workflow and the Semgrep scan and holds their secrets. |  | `[{"at": ".github/workflows/ci.yml:16", "has": "runs-on: ubuntu-latest"}]` |  | .github/workflows/ci.yml, .github/workflows/semgrep.yml | github.actions | provider | runner of the workflows | workflow files read on repository events and on a schedule |
| Docker Hub | altro | external |  |  | The default registry of the golang base images and of the Semgrep image: no image name carries another host. |  | `[{"at": "01-Login-Quickstart/Dockerfile:1", "has": "golang:1.25-alpine"}]` |  | 01-Login/Dockerfile:1, 01-Login-Quickstart/Dockerfile:1, .github/workflows/semgrep.yml:17 | docker-hub | provider | source of the base images | image pull at build time |
| Semgrep | servizio o API | external |  |  | The scan service whose account the workflow's token names. |  | `[{"at": ".github/workflows/semgrep.yml:23", "has": "semgrep ci"}]` |  | .github/workflows/semgrep.yml:23 |  | provider | static code scan | command line in a workflow, with a token of the Semgrep account |
| Dependabot | servizio o API | external |  |  | The bot of GitHub that proposes updates of the Go modules. |  | `[{"at": ".github/dependabot.yml:2", "has": "updates:"}]` |  | .github/dependabot.yml | dependabot | provider | dependency updates | settings file read by the bot |
| Probot Stale | servizio o API | external |  |  | The bot that marks and closes issues and pull requests without activity. |  | `[{"at": ".github/stale.yml:1", "has": "probot-stale"}]` |  | .github/stale.yml:1 |  | provider | closing of inactive issues | settings file read by the bot |

## 4. Flows

### Sign-in in the Login sample

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Auth0 Example, Login sample: sign-in routes, Login sample: session, Login sample: OpenID Connect client, Auth0, Login sample: access guard, Welcome |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Auth0 Example | SignIn button |
| rotta | Login sample: sign-in routes | GET /callback, called by Auth0 through the browser |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Login sample: session | session with access token and profile |
| shown value | Welcome | page of the signed-in user |
| returned value | Login sample: sign-in routes | 400 on a wrong state, 401 on a failed exchange, 500 on a failed check of the ID token |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Auth0 Example | click on SignIn | attiva | 01-Login/web/template/home.html:20 | SignIn |
| 2 | Auth0 Example | Login sample: sign-in routes | sign-in request | chiama | 01-Login/web/template/home.html:20 | href="/login" |
| 3 | Login sample: sign-in routes | Login sample: session | random state | scrive | 01-Login/web/app/login/login.go:25 | session.Set("state" |
| 4 | Login sample: sign-in routes | Login sample: OpenID Connect client | random state, for the authorization address | chiama | 01-Login/web/app/login/login.go:31 | auth.AuthCodeURL(state) |
| 5 | Login sample: sign-in routes | Auth0 | authorization request, by redirect of the browser | chiama | 01-Login/web/app/login/login.go:31 | ctx.Redirect |
| 6 | Auth0 | Login sample: sign-in routes | authorization code and state, by redirect of the browser | chiama | 01-Login/platform/router/router.go:35 | "/callback" |
| 7 | Login sample: session | Login sample: sign-in routes | saved state, compared with the received one | legge | 01-Login/web/app/callback/callback.go:16 | session.Get("state") |
| 8 | Login sample: sign-in routes | Login sample: OpenID Connect client | authorization code | chiama | 01-Login/web/app/callback/callback.go:22 | auth.Exchange( |
| 9 | Login sample: OpenID Connect client | Auth0 | authorization code, exchanged for tokens at the token endpoint | chiama | 01-Login/platform/authenticator/auth.go:32 | provider.Endpoint() |
| 10 | Login sample: sign-in routes | Login sample: OpenID Connect client | token holding the ID token to check | chiama | 01-Login/web/app/callback/callback.go:28 | auth.VerifyIDToken( |
| 11 | Login sample: OpenID Connect client | Auth0 | request of the signing keys, for the check of the ID token | chiama | 01-Login/platform/authenticator/auth.go:53 | Verify(ctx, rawIDToken) |
| 12 | Login sample: sign-in routes | Login sample: session | access token and profile | scrive | 01-Login/web/app/callback/callback.go:41 | session.Set("profile" |
| 13 | Login sample: sign-in routes | Login sample: access guard | redirect to the user page | chiama | 01-Login/web/app/callback/callback.go:48 | "/user" |
| 14 | Login sample: session | Login sample: access guard | presence of the profile | legge | 01-Login/platform/middleware/isAuthenticated.go:13 | Get("profile") |
| 15 | Login sample: access guard | Welcome | request of the user page | chiama | 01-Login/platform/middleware/isAuthenticated.go:16 | ctx.Next() |
| 16 | Login sample: session | Welcome | profile | legge | 01-Login/web/app/user/user.go:13 | session.Get("profile") |
| 17 | Welcome | User | picture and nickname | trasferisce | 01-Login/web/template/user.html:20 | .nickname |

### Sign-out from the Login sample

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Welcome, Login sample: session, Login sample: sign-out route, Auth0, Auth0 Example |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Welcome | Logout button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Login sample: session | cookie removed by the script of the page; the server route does not touch it |
| state change | Auth0 | logout address of Auth0 called |
| shown value | Auth0 Example | home page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Welcome | click on Logout | attiva | 01-Login/web/template/user.html:21 | qsLogoutBtn |
| 2 | Welcome | Login sample: session | removal of the cookie in the browser | scrive | 01-Login/web/static/js/user.js:3 | Cookies.remove('auth-session') |
| 3 | Welcome | Login sample: sign-out route | sign-out request | chiama | 01-Login/web/template/user.html:21 | href="/logout" |
| 4 | Login sample: sign-out route | Auth0 | logout request with client id and return address, by redirect of the browser | chiama | 01-Login/web/app/logout/logout.go:35 | ctx.Redirect |
| 5 | Auth0 | Auth0 Example | return of the browser to the host of the sample | chiama | 01-Login/web/app/logout/logout.go:31 | returnTo |

### Access check of the Welcome page

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Welcome, Login sample: access guard, Login sample: session, Auth0 Example |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Login sample: access guard | GET /user |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Auth0 Example | 303 to / without a profile |
| shown value | Welcome | page of the user with a profile |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Login sample: access guard | request of /user | attiva | 01-Login/platform/router/router.go:36 | middleware.IsAuthenticated |
| 2 | Login sample: session | Login sample: access guard | presence of the profile | legge | 01-Login/platform/middleware/isAuthenticated.go:13 | Get("profile") |
| 3 | Login sample: access guard | Auth0 Example | redirect when there is no profile | chiama | 01-Login/platform/middleware/isAuthenticated.go:14 | ctx.Redirect |
| 4 | Login sample: access guard | Welcome | passage when there is a profile | chiama | 01-Login/platform/middleware/isAuthenticated.go:16 | ctx.Next() |

### Page loading in the Login sample

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | User, Auth0 Example, Welcome, Login sample: static files, jQuery CDN, BootstrapCDN, Cloudup |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Auth0 Example | GET / |
| rotta | Welcome | GET /user |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Auth0 Example | styled home page |
| shown value | Welcome | styled user page, with the script of the Logout button |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Auth0 Example | opening of the home page | attiva | 01-Login/platform/router/router.go:33 | router.GET("/" |
| 2 | Auth0 Example | jQuery CDN | jQuery script | usa | 01-Login/web/template/home.html:3 | code.jquery.com |
| 3 | Auth0 Example | BootstrapCDN | Bootstrap and Font Awesome style sheets | usa | 01-Login/web/template/home.html:8 | maxcdn.bootstrapcdn.com |
| 4 | Auth0 Example | Cloudup | logo image | usa | 01-Login/web/template/home.html:17 | i.cloudup.com |
| 5 | Auth0 Example | Login sample: static files | style sheet | chiama | 01-Login/web/template/home.html:11 | /public/css/app.css |
| 6 | User | Welcome | opening of the user page | attiva | 01-Login/platform/router/router.go:36 | router.GET("/user" |
| 7 | Welcome | jQuery CDN | jQuery script | usa | 01-Login/web/template/user.html:4 | code.jquery.com |
| 8 | Welcome | BootstrapCDN | Bootstrap and Font Awesome style sheets | usa | 01-Login/web/template/user.html:7 | maxcdn.bootstrapcdn.com |
| 9 | Welcome | Login sample: static files | style sheet, cookie scripts and logo | chiama | 01-Login/web/template/user.html:11 | /public/js/user.js |

### Start of the Login sample

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Developer, Login sample: server, Login sample: .env file, Login sample: OpenID Connect client, Auth0 |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Login sample: server | main, by go run main.go or by the container |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Login sample: server | server listening on 0.0.0.0:3000; the process ends when .env is missing or the discovery fails |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Login sample: server | start command | attiva | 01-Login/README.md:24 | go run main.go |
| 2 | Login sample: .env file | Login sample: server | Auth0 settings | legge | 01-Login/main.go:14 | godotenv.Load() |
| 3 | Login sample: server | Login sample: OpenID Connect client | construction of the client | chiama | 01-Login/main.go:18 | authenticator.New() |
| 4 | Login sample: OpenID Connect client | Auth0 | discovery of the OpenID Connect configuration of the domain | chiama | 01-Login/platform/authenticator/auth.go:20 | oidc.NewProvider |

### Profile copy in the Login sample

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Auth0, Login sample: session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Login sample: session | GET /callback |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Login sample: session | copy of the profile as it was at sign-in |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Auth0 | Login sample: session | claims of the ID token, all kept as the profile | stessa informazione | 01-Login/web/app/callback/callback.go:35 | idToken.Claims(&profile) |

### Image build and run of the Login sample

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Login sample: container image, Docker Hub, Login sample: server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Login sample: container image | exec.sh or exec.ps1 |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Login sample: server | container with port 3000 published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Login sample: container image | build command | attiva | 01-Login/exec.sh:2 | docker build |
| 2 | Login sample: container image | Docker Hub | Go base image | usa | 01-Login/Dockerfile:1 | golang:1.19.3-alpine3.17 |
| 3 | Login sample: container image | Login sample: server | compiled program, started on port 3000 | attiva | 01-Login/Dockerfile:20 | /01-Login/out/auth0-go-web-app |

### Sign-in in the Login Quickstart

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Go + Auth0, Login Quickstart: sign-in routes, Login Quickstart: session, Login Quickstart: Auth0 client, Auth0, Profile |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Go + Auth0 | Sign In button |
| rotta | Login Quickstart: sign-in routes | /callback, called by Auth0 through the browser |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Login Quickstart: session | session with access token and profile |
| shown value | Profile | page of the signed-in user |
| returned value | Login Quickstart: sign-in routes | 400 on a wrong state, 401 on a failed exchange, 500 on a failed request of the profile |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Go + Auth0 | click on Sign In | attiva | 01-Login-Quickstart/templates/home.html:75 | Sign In |
| 2 | Go + Auth0 | Login Quickstart: sign-in routes | sign-in request | chiama | 01-Login-Quickstart/templates/home.html:75 | href="/login" |
| 3 | Login Quickstart: sign-in routes | Login Quickstart: session | random state | scrive | 01-Login-Quickstart/handlers.go:54 | session.Values["state"] = state |
| 4 | Login Quickstart: sign-in routes | Login Quickstart: Auth0 client | random state, for the authorization address | chiama | 01-Login-Quickstart/handlers.go:60 | auth.AuthorizationURL(state) |
| 5 | Login Quickstart: sign-in routes | Auth0 | authorization request, by redirect of the browser | chiama | 01-Login-Quickstart/handlers.go:60 | http.Redirect |
| 6 | Auth0 | Login Quickstart: sign-in routes | authorization code and state, by redirect of the browser | chiama | 01-Login-Quickstart/main.go:29 | "/callback" |
| 7 | Login Quickstart: session | Login Quickstart: sign-in routes | saved state, compared with the received one | legge | 01-Login-Quickstart/handlers.go:70 | session.Values["state"] |
| 8 | Login Quickstart: sign-in routes | Login Quickstart: Auth0 client | authorization code | chiama | 01-Login-Quickstart/handlers.go:76 | auth.OAuth.LoginWithAuthCode |
| 9 | Login Quickstart: Auth0 client | Auth0 | authorization code, exchanged for tokens | chiama | 01-Login-Quickstart/handlers.go:76 | LoginWithAuthCode(r.Context() |
| 10 | Login Quickstart: sign-in routes | Login Quickstart: Auth0 client | access token | chiama | 01-Login-Quickstart/handlers.go:86 | auth.UserInfo( |
| 11 | Login Quickstart: Auth0 client | Auth0 | access token, for the profile of the user | chiama | 01-Login-Quickstart/handlers.go:86 | UserInfo(r.Context() |
| 12 | Login Quickstart: sign-in routes | Login Quickstart: session | access token, nickname, name, picture and e-mail | scrive | 01-Login-Quickstart/handlers.go:93 | session.Values["profile"] |
| 13 | Login Quickstart: sign-in routes | Profile | redirect to the user page | chiama | 01-Login-Quickstart/handlers.go:104 | "/user" |
| 14 | Login Quickstart: session | Profile | profile | legge | 01-Login-Quickstart/handlers.go:111 | session.Values["profile"] |
| 15 | Profile | User | picture, name, nickname and e-mail | trasferisce | 01-Login-Quickstart/templates/user.html:114 | .nickname |

### Sign-out from the Login Quickstart

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Profile, Login Quickstart: sign-out route, Login Quickstart: session, Auth0, Go + Auth0 |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Profile | Sign Out button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Login Quickstart: session | expired cookie |
| state change | Auth0 | logout address of Auth0 called |
| shown value | Go + Auth0 | home page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Profile | click on Sign Out | attiva | 01-Login-Quickstart/templates/user.html:130 | Sign Out |
| 2 | Profile | Login Quickstart: sign-out route | sign-out request | chiama | 01-Login-Quickstart/templates/user.html:130 | href="/logout" |
| 3 | Login Quickstart: sign-out route | Login Quickstart: session | expiry of the cookie | scrive | 01-Login-Quickstart/handlers.go:126 | MaxAge = -1 |
| 4 | Login Quickstart: sign-out route | Auth0 | logout request with client id and return address, by redirect of the browser | chiama | 01-Login-Quickstart/handlers.go:141 | http.Redirect |
| 5 | Auth0 | Go + Auth0 | return of the browser to the host of the sample | chiama | 01-Login-Quickstart/handlers.go:137 | returnTo |

### Access check of the Profile page

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Profile, Login Quickstart: session, Go + Auth0 |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Profile | /user |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Go + Auth0 | 303 to / without a profile |
| shown value | Profile | page of the user with a profile |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Profile | request of /user | attiva | 01-Login-Quickstart/main.go:30 | "/user" |
| 2 | Login Quickstart: session | Profile | presence of the profile | legge | 01-Login-Quickstart/handlers.go:111 | session.Values["profile"] |
| 3 | Profile | Go + Auth0 | redirect when there is no profile | chiama | 01-Login-Quickstart/handlers.go:113 | http.Redirect |

### Redirect of a signed-in user from the home page

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Go + Auth0, Login Quickstart: session, Profile |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Go + Auth0 | / |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Profile | 303 to /user with a profile |
| shown value | Go + Auth0 | home page without a profile |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Go + Auth0 | opening of the home page | attiva | 01-Login-Quickstart/main.go:27 | HomeHandler |
| 2 | Login Quickstart: session | Go + Auth0 | presence of the profile | legge | 01-Login-Quickstart/handlers.go:35 | session.Values["profile"] |
| 3 | Go + Auth0 | Profile | redirect when there is a profile | chiama | 01-Login-Quickstart/handlers.go:36 | "/user" |

### Start of the Login Quickstart

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Developer, Login Quickstart: server, Login Quickstart: .env file, Login Quickstart: session, Login Quickstart: Auth0 client |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Login Quickstart: server | main, by go run . or by the container |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Login Quickstart: server | server listening on 0.0.0.0:3000; the process ends when the client cannot be built |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Login Quickstart: server | start command | attiva | 01-Login-Quickstart/README.md:24 | go run . |
| 2 | Login Quickstart: .env file | Login Quickstart: server | Auth0 settings and session key, when the file is there | legge | 01-Login-Quickstart/main.go:15 | godotenv.Load() |
| 3 | Login Quickstart: server | Login Quickstart: session | set-up of the cookie store | chiama | 01-Login-Quickstart/main.go:17 | initSessionStore() |
| 4 | Login Quickstart: server | Login Quickstart: Auth0 client | construction of the client | chiama | 01-Login-Quickstart/main.go:19 | NewAuthenticator() |

### Profile copy in the Login Quickstart

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Auth0, Login Quickstart: session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Login Quickstart: session | /callback |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Login Quickstart: session | copy of the profile as it was at sign-in |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Auth0 | Login Quickstart: session | nickname, name, picture and e-mail of the user | stessa informazione | 01-Login-Quickstart/handlers.go:94 | userInfo.Nickname |

### Image build and run of the Login Quickstart

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Login Quickstart: container image, Docker Hub, Login Quickstart: server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Login Quickstart: container image | exec.sh or exec.ps1 |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Login Quickstart: server | container with port 3000 published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Login Quickstart: container image | build command | attiva | 01-Login-Quickstart/exec.sh:2 | docker build |
| 2 | Login Quickstart: container image | Docker Hub | Go base image | usa | 01-Login-Quickstart/Dockerfile:1 | golang:1.25-alpine |
| 3 | Login Quickstart: container image | Login Quickstart: server | compiled program, started on port 3000 | attiva | 01-Login-Quickstart/Dockerfile:15 | /app/out/auth0-go-web-app |

### Sign-in test in CI

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, CI workflow, Login sample: .env file, Login Quickstart: .env file, Login sample: container image, Login Quickstart: container image, Browser tests, Auth0 Example, Go + Auth0, Auth0, Welcome, Profile |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI workflow | pull request, or push to master, not by Dependabot |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | CI workflow | pass or fail of the job of each sample |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | pull request, or push to master | attiva | .github/workflows/ci.yml:4 | pull_request: |
| 2 | Github Actions | CI workflow | one job for each sample | attiva | .github/workflows/ci.yml:15 | matrix.sample |
| 3 | CI workflow | Login sample: .env file | test settings of Auth0 | scrive | .github/workflows/ci.yml:23 | 01-Login/.env |
| 4 | CI workflow | Login Quickstart: .env file | test settings of Auth0 and a random session key | scrive | .github/workflows/ci.yml:25 | 01-Login-Quickstart/.env |
| 5 | CI workflow | Login sample: container image | build and start commands | attiva | .github/workflows/ci.yml:42 | docker build |
| 6 | CI workflow | Login Quickstart: container image | build and start commands | attiva | .github/workflows/ci.yml:42 | docker build |
| 7 | CI workflow | Browser tests | test command | attiva | .github/workflows/ci.yml:61 | npm test |
| 8 | Browser tests | Auth0 Example | opening of the home page and click on the sign-in button, in the job of the Login sample | attiva | tests/login.spec.js:6 | #qsLoginBtn |
| 9 | Browser tests | Go + Auth0 | opening of the home page and click on the sign-in button, in the job of the Login Quickstart | attiva | tests/login.spec.js:6 | #qsLoginBtn |
| 10 | Browser tests | Auth0 | user name and password of the test account, in the Universal Login form | trasferisce | tests/login.spec.js:9 | input[name="username"] |
| 11 | Welcome | Browser tests | presence of the sign-out button, in the job of the Login sample | legge | tests/login.spec.js:13 | #qsLogoutBtn |
| 12 | Profile | Browser tests | presence of the sign-out button, in the job of the Login Quickstart | legge | tests/login.spec.js:13 | #qsLogoutBtn |

### Static scan of the code

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | Github Actions, Semgrep scan, Docker Hub, Semgrep |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Semgrep scan | 00:30 UTC on the 1st and the 15th of the month |
| evento del repository | Semgrep scan | pull request, or push to master or main, not by Dependabot |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Semgrep scan | result of the scan |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Semgrep scan | schedule, pull request, or push to master or main | attiva | .github/workflows/semgrep.yml:10 | 30 0 1,15 * * |
| 2 | Semgrep scan | Docker Hub | Semgrep image | usa | .github/workflows/semgrep.yml:17 | returntocorp/semgrep |
| 3 | Semgrep scan | Semgrep | scan of the checked-out code | usa | .github/workflows/semgrep.yml:23 | semgrep ci |

### Update of the Go dependencies

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | Dependabot, Dependency update settings, Login sample, Login Quickstart |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Dependabot | daily |

**Effects**

| kind | node | what |
| --- | --- | --- |
| emitted event | Dependabot | pull request with a minor update |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Dependency update settings | Dependabot | folders, interval and ignored versions | legge | .github/dependabot.yml:3 | package-ecosystem |
| 2 | Login sample | Dependabot | required Go modules | legge | .github/dependabot.yml:4 | /01-Login |
| 3 | Login Quickstart | Dependabot | required Go modules | legge | .github/dependabot.yml:11 | /01-Login-Quickstart |

### Closing of stale issues

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Probot Stale, Stale issue settings |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Probot Stale | the schedule of the bot, not declared in the repository |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Probot Stale | issue or pull request labelled closed:stale after 90 days, closed after 7 more |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Stale issue settings | Probot Stale | days, label and comment | legge | .github/stale.yml:4 | daysUntilStale: 90 |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | no |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| go-module | 01-Login | 01-Login/go.mod |
| go-module | 01-Login-Quickstart | 01-Login-Quickstart/go.mod |
| npm-package | tests | tests/package.json |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies | start | build | test |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01-Login | 01-Login | go | 01-Login/go.mod | 01-Login/go.sum | go, markup, css, javascript, shell | `[{"tool": "go", "version": "1.19", "declared_in": "01-Login/go.mod"}, {"tool": "go", "version": "1.19.3-alpine3.17", "declared_in": "01-Login/Dockerfile"}]` | golang, gin, gin-contrib/sessions, html/template, go-oidc, golang.org/x/oauth2, godotenv, auth0, jquery, js-cookie, bootstrap, fontawesome, docker | `{"command": "/01-Login/out/auth0-go-web-app", "declared_in": "01-Login/Dockerfile", "port": 3000}` | `{"command": "go build -o out/auth0-go-web-app .", "declared_in": "01-Login/Dockerfile"}` |  |
| myapp | 01-Login-Quickstart | go | 01-Login-Quickstart/go.mod | 01-Login-Quickstart/go.sum | go, markup, shell | `[{"tool": "go", "version": "1.25.0", "declared_in": "01-Login-Quickstart/go.mod"}, {"tool": "go", "version": "1.25-alpine", "declared_in": "01-Login-Quickstart/Dockerfile"}]` | golang, net/http, html/template, go-auth0, auth0, gorilla/sessions, godotenv, docker | `{"command": "/app/out/auth0-go-web-app", "declared_in": "01-Login-Quickstart/Dockerfile", "port": 3000}` | `{"command": "go build -o out/auth0-go-web-app .", "declared_in": "01-Login-Quickstart/Dockerfile"}` |  |
| auth0-golang-web-app-tests | tests | npm | tests/package.json |  | javascript | `[{"tool": "node", "version": "20", "declared_in": ".github/workflows/ci.yml"}]` | playwright, nodejs, npm |  |  | `{"command": "npx playwright test --config=playwright.config.js", "declared_in": "tests/package.json", "needs": "one of the two samples listening on port 3000 and an Auth0 tenant that has the test account"}` |

## 7. Edges between modules

| kind | from | to | declared_in | at | via |
| --- | --- | --- | --- | --- | --- |
| http | auth0-golang-web-app-tests | 01-Login | tests/playwright.config.js:8, .github/workflows/ci.yml:22, .github/workflows/ci.yml:43 | tests/login.spec.js:4 | baseURL http://localhost:3000, in the CI job of 01-Login |
| http | auth0-golang-web-app-tests | myapp | tests/playwright.config.js:8, .github/workflows/ci.yml:24, .github/workflows/ci.yml:43 | tests/login.spec.js:4 | baseURL http://localhost:3000, in the CI job of 01-Login-Quickstart |

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
|  | autenticazione | 01-Login/go.mod:6, 01-Login/go.mod:10, 01-Login-Quickstart/go.mod:6, 01-Login/.env.example, 01-Login-Quickstart/.env.example | auth0 | 01-Login/platform/authenticator/auth.go::New, 01-Login/platform/authenticator/auth.go::Authenticator.VerifyIDToken, 01-Login/web/app/login/login.go::Handler, 01-Login/web/app/callback/callback.go::Handler, 01-Login/web/app/logout/logout.go::Handler, 01-Login-Quickstart/auth.go::NewAuthenticator, 01-Login-Quickstart/auth.go::Authenticator.AuthorizationURL, 01-Login-Quickstart/handlers.go::LoginHandler, 01-Login-Quickstart/handlers.go::CallbackHandler, 01-Login-Quickstart/handlers.go::LogoutHandler, tests/login.spec.js |  |
| jQuery CDN | servizio o API | 01-Login/web/template/home.html:3, 01-Login/web/template/user.html:4 |  | 01-Login/web/template/home.html, 01-Login/web/template/user.html | http://code.jquery.com |
| BootstrapCDN | servizio o API | 01-Login/web/template/home.html:8, 01-Login/web/template/home.html:9, 01-Login/web/template/user.html:7, 01-Login/web/template/user.html:8 |  | 01-Login/web/template/home.html, 01-Login/web/template/user.html | //maxcdn.bootstrapcdn.com |
| Cloudup | servizio o API | 01-Login/web/template/home.html:17 |  | 01-Login/web/template/home.html | https://i.cloudup.com |
|  | servizio o API | .github/workflows/ci.yml, .github/workflows/semgrep.yml | github.actions |  |  |
|  | altro | 01-Login/Dockerfile:1, 01-Login-Quickstart/Dockerfile:1, .github/workflows/semgrep.yml:17 | docker-hub |  |  |
| Semgrep | servizio o API | .github/workflows/semgrep.yml |  |  |  |
|  | servizio o API | .github/dependabot.yml | dependabot |  |  |
| Probot Stale | servizio o API | .github/stale.yml |  |  |  |

## 9. Entry points

### route

| kind | module | method | path | handler | at | middleware | static |
| --- | --- | --- | --- | --- | --- | --- | --- |
|  | 01-Login | GET | / | 01-Login/web/app/home/home.go::Handler | 01-Login/platform/router/router.go:33 |  |  |
|  | 01-Login | GET | /login | 01-Login/web/app/login/login.go::Handler | 01-Login/platform/router/router.go:34 |  |  |
|  | 01-Login | GET | /callback | 01-Login/web/app/callback/callback.go::Handler | 01-Login/platform/router/router.go:35 |  |  |
|  | 01-Login | GET | /user | 01-Login/web/app/user/user.go::Handler | 01-Login/platform/router/router.go:36 | 01-Login/platform/middleware/isAuthenticated.go::IsAuthenticated |  |
|  | 01-Login | GET | /logout | 01-Login/web/app/logout/logout.go::Handler | 01-Login/platform/router/router.go:37 |  |  |
| static files | 01-Login | GET | /public/*filepath |  | 01-Login/platform/router/router.go:30 |  | 01-Login/web/static |
| static files | 01-Login | HEAD | /public/*filepath |  | 01-Login/platform/router/router.go:30 |  | 01-Login/web/static |
| also every path no other route takes | myapp | * | / | 01-Login-Quickstart/handlers.go::HomeHandler | 01-Login-Quickstart/main.go:27 |  |  |
|  | myapp | * | /login | 01-Login-Quickstart/handlers.go::LoginHandler | 01-Login-Quickstart/main.go:28 |  |  |
|  | myapp | * | /callback | 01-Login-Quickstart/handlers.go::CallbackHandler | 01-Login-Quickstart/main.go:29 |  |  |
|  | myapp | * | /user | 01-Login-Quickstart/handlers.go::UserHandler | 01-Login-Quickstart/main.go:30 |  |  |
|  | myapp | * | /logout | 01-Login-Quickstart/handlers.go::LogoutHandler | 01-Login-Quickstart/main.go:31 |  |  |

### page

| module | template | title | rendered_by | at | route | styles | scripts | document_title |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01-Login | 01-Login/web/template/home.html | Auth0 Example | 01-Login/web/app/home/home.go::Handler | 01-Login/web/app/home/home.go:11 | / | 01-Login/web/static/css/app.css |  |  |
| 01-Login | 01-Login/web/template/user.html | Welcome {nickname} | 01-Login/web/app/user/user.go::Handler | 01-Login/web/app/user/user.go:15 | /user | 01-Login/web/static/css/app.css | 01-Login/web/static/js/js.cookie.js, 01-Login/web/static/js/user.js |  |
| myapp | 01-Login-Quickstart/templates/home.html | Go + Auth0 | 01-Login-Quickstart/handlers.go::HomeHandler | 01-Login-Quickstart/handlers.go:39 | / |  |  | Auth0 Go Web App |
| myapp | 01-Login-Quickstart/templates/user.html | {nickname} | 01-Login-Quickstart/handlers.go::UserHandler | 01-Login-Quickstart/handlers.go:117 | /user |  |  | Profile |

### action

| module | label | in | at | does | handler |
| --- | --- | --- | --- | --- | --- |
| 01-Login | SignIn | 01-Login/web/template/home.html | 01-Login/web/template/home.html:20 | GET /login |  |
| 01-Login | Logout | 01-Login/web/template/user.html | 01-Login/web/template/user.html:21 | removes the cookie auth-session in the browser, then GET /logout | 01-Login/web/static/js/user.js:2 |
| myapp | Sign In | 01-Login-Quickstart/templates/home.html | 01-Login-Quickstart/templates/home.html:75 | GET /login |  |
| myapp | Auth0 | 01-Login-Quickstart/templates/home.html | 01-Login-Quickstart/templates/home.html:77 | opens https://auth0.com |  |
| myapp | Sign Out | 01-Login-Quickstart/templates/user.html | 01-Login-Quickstart/templates/user.html:130 | GET /logout |  |

### main

| module | symbol | how |
| --- | --- | --- |
| 01-Login | 01-Login/main.go::main | go run main.go, or the binary of the image |
| myapp | 01-Login-Quickstart/main.go::main | go run ., or the binary of the image |

### scheduled

| what | at | every | runs_in |
| --- | --- | --- | --- |
| Semgrep scan | .github/workflows/semgrep.yml:10 | 30 0 1,15 * * | Github Actions |
| check of the Go modules of 01-Login | .github/dependabot.yml:6 | daily | Dependabot |
| check of the Go modules of 01-Login-Quickstart | .github/dependabot.yml:13 | daily | Dependabot |

### event

| module | what | at | runs_in |
| --- | --- | --- | --- |
|  | CI, on a pull request | .github/workflows/ci.yml:4 | Github Actions |
|  | CI, on a push to master | .github/workflows/ci.yml:5 | Github Actions |
|  | Semgrep scan, on a pull request | .github/workflows/semgrep.yml:4 | Github Actions |
|  | Semgrep scan, on a push to master or main | .github/workflows/semgrep.yml:6 | Github Actions |
| 01-Login | document ready, in the browser: binds the click of the Logout button | 01-Login/web/static/js/user.js:1 | the browser |
| 01-Login | click on the Logout button, in the browser | 01-Login/web/static/js/user.js:2 | the browser |
| myapp | failed load of the picture, in the browser: shows the initial of the nickname | 01-Login-Quickstart/templates/user.html:111 | the browser |
| myapp | package initialisation: registers the profile type with gob | 01-Login-Quickstart/handlers.go:17 | the server, before main |

### test

| name | module | at | runner |
| --- | --- | --- | --- |
| Log in using Universal Login | auth0-golang-web-app-tests | tests/login.spec.js:3 | playwright |

## 10. Routes and their callers

| module | method | path | from | caller | handler | how | static | address |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01-Login | GET | /login |  | 01-Login/web/template/home.html:20 | 01-Login/web/app/login/login.go::Handler | link |  |  |
| 01-Login | GET | /logout |  | 01-Login/web/template/user.html:21 | 01-Login/web/app/logout/logout.go::Handler | link |  |  |
| 01-Login | GET | /user |  | 01-Login/web/app/callback/callback.go:48 | 01-Login/web/app/user/user.go::Handler | redirect, 307 |  |  |
| 01-Login | GET | / |  | 01-Login/platform/middleware/isAuthenticated.go:14 | 01-Login/web/app/home/home.go::Handler | redirect, 303 |  |  |
| 01-Login | GET | /public/*filepath |  | 01-Login/web/template/home.html:11 |  | style sheet of the page | 01-Login/web/static/css/app.css |  |
| 01-Login | GET | /public/*filepath |  | 01-Login/web/template/user.html:10 |  | script of the page | 01-Login/web/static/js/js.cookie.js |  |
| 01-Login | GET | /public/*filepath |  | 01-Login/web/template/user.html:11 |  | script of the page | 01-Login/web/static/js/user.js |  |
| 01-Login | GET | /public/*filepath |  | 01-Login/web/template/user.html:12 |  | style sheet of the page | 01-Login/web/static/css/app.css |  |
| 01-Login | GET | /public/*filepath |  | 01-Login/web/template/user.html:18 |  | image of the page | 01-Login/web/static/image/auth0_logo_final_blue_RGB.png |  |
| 01-Login | GET | /callback |  | 01-Login/platform/authenticator/auth.go:31 | 01-Login/web/app/callback/callback.go::Handler | Auth0 sends the browser back to the redirect address of the client |  | AUTH0_CALLBACK_URL=http://localhost:3000/callback |
| 01-Login | GET | / |  | 01-Login/web/app/logout/logout.go:31 | 01-Login/web/app/home/home.go::Handler | Auth0 sends the browser back to the host of the sample after the logout |  | {scheme}://{host of the request} |
| myapp | GET | /login |  | 01-Login-Quickstart/templates/home.html:75 | 01-Login-Quickstart/handlers.go::LoginHandler | link |  |  |
| myapp | GET | /logout |  | 01-Login-Quickstart/templates/user.html:130 | 01-Login-Quickstart/handlers.go::LogoutHandler | link |  |  |
| myapp | GET | /user |  | 01-Login-Quickstart/handlers.go:36 | 01-Login-Quickstart/handlers.go::UserHandler | redirect, 303 |  |  |
| myapp | GET | /user |  | 01-Login-Quickstart/handlers.go:104 | 01-Login-Quickstart/handlers.go::UserHandler | redirect, 307 |  |  |
| myapp | GET | / |  | 01-Login-Quickstart/handlers.go:113 | 01-Login-Quickstart/handlers.go::HomeHandler | redirect, 303 |  |  |
| myapp | GET | /callback |  | 01-Login-Quickstart/auth.go:52 | 01-Login-Quickstart/handlers.go::CallbackHandler | Auth0 sends the browser back to the redirect address of the request |  | AUTH0_CALLBACK_URL=http://localhost:3000/callback |
| myapp | GET | / |  | 01-Login-Quickstart/handlers.go:137 | 01-Login-Quickstart/handlers.go::HomeHandler | Auth0 sends the browser back to the host of the sample after the logout |  | {scheme}://{host of the request} |
| 01-Login | GET | / | auth0-golang-web-app-tests | tests/login.spec.js:4 | 01-Login/web/app/home/home.go::Handler | page opened by the test, in the CI job of 01-Login |  |  |
| myapp | GET | / | auth0-golang-web-app-tests | tests/login.spec.js:4 | 01-Login-Quickstart/handlers.go::HomeHandler | page opened by the test, in the CI job of 01-Login-Quickstart |  |  |
| 01-Login | GET | / |  | .github/workflows/ci.yml:47 | 01-Login/web/app/home/home.go::Handler | curl of the CI step that waits for the sample |  |  |
| myapp | GET | / |  | .github/workflows/ci.yml:47 | 01-Login-Quickstart/handlers.go::HomeHandler | curl of the CI step that waits for the sample |  |  |

## 11. Calls to external services

| method | path | to | what | caller | through |
| --- | --- | --- | --- | --- | --- |
| GET | https://{AUTH0_DOMAIN}/.well-known/openid-configuration | auth0 | discovery of the OpenID Connect configuration, at start; go-oidc adds the path to the issuer | 01-Login/platform/authenticator/auth.go:20 |  |
| GET | authorization endpoint of the discovery document | auth0 | redirect of the browser to Universal Login, with client id, redirect address, scopes openid and profile, and state | 01-Login/web/app/login/login.go:31 | 01-Login/platform/authenticator/auth.go:32 |
| POST | token endpoint of the discovery document | auth0 | exchange of the authorization code for the tokens | 01-Login/web/app/callback/callback.go:22 | 01-Login/platform/authenticator/auth.go:32 |
| GET | jwks_uri of the discovery document | auth0 | signing keys for the check of the ID token, by go-oidc | 01-Login/web/app/callback/callback.go:28 | 01-Login/platform/authenticator/auth.go:53 |
| GET | https://{AUTH0_DOMAIN}/v2/logout | auth0 | redirect of the browser to the logout address, with returnTo and client_id | 01-Login/web/app/logout/logout.go:35 |  |
|  |  | auth0 | construction of the authentication client; whether it makes a request is inside the library | 01-Login-Quickstart/auth.go:27 |  |
| GET | https://{AUTH0_DOMAIN}/authorize | auth0 | redirect of the browser to Universal Login, with response type code, client id, redirect address, scopes openid, profile and email, and state | 01-Login-Quickstart/handlers.go:60 | 01-Login-Quickstart/auth.go:48 |
| POST | https://{AUTH0_DOMAIN}/oauth/token | auth0 | exchange of the authorization code for the tokens, by go-auth0, which writes the path | 01-Login-Quickstart/handlers.go:76 |  |
| GET | https://{AUTH0_DOMAIN}/userinfo | auth0 | profile of the user, by go-auth0, which writes the path | 01-Login-Quickstart/handlers.go:86 |  |
| GET | https://{AUTH0_DOMAIN}/v2/logout | auth0 | redirect of the browser to the logout address, with returnTo and client_id | 01-Login-Quickstart/handlers.go:141 |  |
| GET | /jquery-3.1.0.min.js | jQuery CDN | script of the home page | 01-Login/web/template/home.html:3 |  |
| GET | /bootstrap/3.3.7/css/bootstrap.min.css | BootstrapCDN | style sheet of the home page | 01-Login/web/template/home.html:8 |  |
| GET | /font-awesome/4.7.0/css/font-awesome.min.css | BootstrapCDN | style sheet of the home page | 01-Login/web/template/home.html:9 |  |
| GET | /StzWWrY34s.png | Cloudup | logo of the home page | 01-Login/web/template/home.html:17 |  |
| GET | /jquery-3.1.0.min.js | jQuery CDN | script of the user page | 01-Login/web/template/user.html:4 |  |
| GET | /bootstrap/3.3.7/css/bootstrap.min.css | BootstrapCDN | style sheet of the user page | 01-Login/web/template/user.html:7 |  |
| GET | /font-awesome/4.7.0/css/font-awesome.min.css | BootstrapCDN | style sheet of the user page | 01-Login/web/template/user.html:8 |  |
|  |  | auth0 | form of Universal Login filled and sent by the browser test | tests/login.spec.js:8 |  |
|  |  | Semgrep | scan of the checked-out code | .github/workflows/semgrep.yml:23 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | holds |
| --- | --- | --- | --- | --- | --- | --- |
| 01-Login auth-session/state | key of a signed browser cookie (gin-contrib/sessions cookie store) | 01-Login/platform/router/router.go:28 | entità | 01-Login/web/app/login/login.go::Handler | 01-Login/web/app/callback/callback.go::Handler |  |
| 01-Login auth-session/access_token | key of a signed browser cookie (gin-contrib/sessions cookie store) | 01-Login/platform/router/router.go:28 | entità | 01-Login/web/app/callback/callback.go::Handler |  |  |
| 01-Login auth-session/profile | key of a signed browser cookie (gin-contrib/sessions cookie store) | 01-Login/platform/router/router.go:28 | entità | 01-Login/web/app/callback/callback.go::Handler | 01-Login/platform/middleware/isAuthenticated.go::IsAuthenticated, 01-Login/web/app/user/user.go::Handler | all the claims of the ID token |
| 01-Login auth-session | the whole cookie, removed in the browser by js-cookie | 01-Login/platform/router/router.go:28 | entità | 01-Login/web/static/js/user.js:3 |  |  |
| 01-Login .env | file read at start, required | 01-Login/.env.example, 01-Login/.gitignore:1 | filesystem | .github/workflows/ci.yml:32 | 01-Login/main.go:14 |  |
| 01-Login web/template | folder of page templates, parsed at start | 01-Login/platform/router/router.go:31 | filesystem |  | 01-Login/platform/router/router.go:31 |  |
| 01-Login web/static | folder of static files, served under /public | 01-Login/platform/router/router.go:30 | filesystem |  | 01-Login/platform/router/router.go:30 |  |
| 01-Login-Quickstart auth-session/state | key of a signed browser cookie (gorilla/sessions cookie store), max age one day, HttpOnly, SameSite Lax, not Secure | 01-Login-Quickstart/handlers.go:22 | entità | 01-Login-Quickstart/handlers.go::LoginHandler | 01-Login-Quickstart/handlers.go::CallbackHandler |  |
| 01-Login-Quickstart auth-session/access_token | key of a signed browser cookie (gorilla/sessions cookie store), max age one day, HttpOnly, SameSite Lax, not Secure | 01-Login-Quickstart/handlers.go:22 | entità | 01-Login-Quickstart/handlers.go::CallbackHandler |  |  |
| 01-Login-Quickstart auth-session/profile | key of a signed browser cookie (gorilla/sessions cookie store), max age one day, HttpOnly, SameSite Lax, not Secure | 01-Login-Quickstart/handlers.go:22 | entità | 01-Login-Quickstart/handlers.go::CallbackHandler | 01-Login-Quickstart/handlers.go::HomeHandler, 01-Login-Quickstart/handlers.go::UserHandler | nickname, name, picture and email |
| 01-Login-Quickstart auth-session | the whole cookie, expired by the sign-out route | 01-Login-Quickstart/handlers.go:22 | entità | 01-Login-Quickstart/handlers.go::LogoutHandler |  |  |
| 01-Login-Quickstart .env | file read at start, optional | 01-Login-Quickstart/.env.example, 01-Login-Quickstart/.gitignore:1 | filesystem | .github/workflows/ci.yml:32 | 01-Login-Quickstart/main.go:15 |  |
| 01-Login-Quickstart templates | folder of page templates, parsed at start | 01-Login-Quickstart/main.go:24 | filesystem |  | 01-Login-Quickstart/main.go:24 |  |

## 13. Configuration

| kind | declared_in | key | reads | value |
| --- | --- | --- | --- | --- |
|  | 01-Login/.env.example:2, 01-Login-Quickstart/.env.example:1 | AUTH0_DOMAIN | 01-Login/platform/authenticator/auth.go:22, 01-Login/web/app/logout/logout.go:13, 01-Login-Quickstart/auth.go:22 |  |
|  | 01-Login/.env.example:1, 01-Login-Quickstart/.env.example:2 | AUTH0_CLIENT_ID | 01-Login/platform/authenticator/auth.go:29, 01-Login/web/app/logout/logout.go:32, 01-Login-Quickstart/auth.go:23 |  |
|  | 01-Login/.env.example:3, 01-Login-Quickstart/.env.example:3 | AUTH0_CLIENT_SECRET | 01-Login/platform/authenticator/auth.go:30, 01-Login-Quickstart/auth.go:24 |  |
|  | 01-Login/.env.example:4, 01-Login-Quickstart/.env.example:4 | AUTH0_CALLBACK_URL | 01-Login/platform/authenticator/auth.go:31, 01-Login-Quickstart/auth.go:25 | http://localhost:3000/callback, in the templates |
|  | 01-Login-Quickstart/.env.example:5 | SESSION_SECRET | 01-Login-Quickstart/handlers.go:22 |  |
| literal, not an environment key | 01-Login/platform/router/router.go:27 | session key of 01-Login | 01-Login/platform/router/router.go:28 |  |
| literal, not an environment key | 01-Login/main.go:26, 01-Login-Quickstart/main.go:34 | address 0.0.0.0:3000 | 01-Login/main.go:26, 01-Login-Quickstart/main.go:34 |  |
| literal of the Playwright configuration | tests/playwright.config.js:8 | baseURL | tests/login.spec.js:4 | http://localhost:3000 |
| secret of the CI | .github/workflows/ci.yml:9 | AUTH0_TEST_DOMAIN | .github/workflows/ci.yml:34 |  |
| secret of the CI | .github/workflows/ci.yml:10 | AUTH0_TEST_CLIENT_ID | .github/workflows/ci.yml:33 |  |
| secret of the CI | .github/workflows/ci.yml:11 | AUTH0_TEST_CLIENT_SECRET | .github/workflows/ci.yml:35 |  |
| secret of the CI | .github/workflows/semgrep.yml:25 | SEMGREP_APP_TOKEN | .github/workflows/semgrep.yml:23 |  |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | from_docs | configured_in | port | port_in | surface | needs | in_daodan | note | also_in | before | shell | runner | scope |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | 01-Login | Login sample |  | 01-Login | go, run, main.go | project | dichiarato | 01-Login/README.md:24 | go run main.go | Compiles and starts the Login sample. | yes | 01-Login/.env.example:1 | 3000 | 01-Login/main.go:26 | web | `{"services": [{"name": "Auth0", "at": "01-Login/platform/authenticator/auth.go:20"}], "env": [{"name": "AUTH0_DOMAIN", "at": "01-Login/platform/authenticator/auth.go:22"}, {"name": "AUTH0_CLIENT_ID", "at": "01-Login/platform/authenticator/auth.go:29"}, {"name": "AUTH0_CLIENT_SECRET", "at": "01-Login/platform/authenticator/auth.go:30"}, {"name": "AUTH0_CALLBACK_URL", "at": "01-Login/platform/authenticator/auth.go:31"}], "files": [{"name": "01-Login/.env", "at": "01-Login/main.go:14"}], "tools": [{"name": "go", "at": "01-Login/go.mod:3"}]}` | not measured | The program stops when .env is missing or when the discovery of the Auth0 domain fails; templates and static files are read relative to the folder it runs in. |  |  |  |  |  |
| starts | 01-Login | Login sample |  | 01-Login | docker, run, --env-file, .env, -p, 3000:3000, -it, auth0-golang-web-app | project | dichiarato | 01-Login/exec.sh:3 | docker run --env-file .env -p 3000:3000 | Starts the Login sample in a container. |  |  | 3000 | 01-Login/exec.sh:3 | web | `{"services": [{"name": "Auth0", "at": "01-Login/platform/authenticator/auth.go:20"}], "env": [{"name": "AUTH0_DOMAIN", "at": "01-Login/platform/authenticator/auth.go:22"}, {"name": "AUTH0_CLIENT_ID", "at": "01-Login/platform/authenticator/auth.go:29"}, {"name": "AUTH0_CLIENT_SECRET", "at": "01-Login/platform/authenticator/auth.go:30"}, {"name": "AUTH0_CALLBACK_URL", "at": "01-Login/platform/authenticator/auth.go:31"}], "files": [{"name": "01-Login/.env", "at": "01-Login/exec.sh:3"}], "tools": [{"name": "docker", "at": "01-Login/exec.sh:3"}]}` | not measured | The .env must be in the folder when the image is built: the program reads the file, and .dockerignore leaves it in the image; the same image name is used by the Login Quickstart. | 01-Login/exec.ps1:2 | `[{"root": "01-Login", "argv": ["docker", "build", "-t", "auth0-golang-web-app", "."], "declared_in": "01-Login/exec.sh:2"}]` |  |  |  |
| starts | 01-Login | Login sample |  | 01-Login | /01-Login/out/auth0-go-web-app | project | dichiarato | 01-Login/Dockerfile:20 | /01-Login/out/auth0-go-web-app | The command of the image of the Login sample. |  |  | 3000 | 01-Login/Dockerfile:18 | web | `{"services": [{"name": "Auth0", "at": "01-Login/platform/authenticator/auth.go:20"}], "files": [{"name": "01-Login/.env", "at": "01-Login/main.go:14"}], "env": [{"name": "AUTH0_DOMAIN", "at": "01-Login/platform/authenticator/auth.go:22"}, {"name": "AUTH0_CLIENT_ID", "at": "01-Login/platform/authenticator/auth.go:29"}, {"name": "AUTH0_CLIENT_SECRET", "at": "01-Login/platform/authenticator/auth.go:30"}, {"name": "AUTH0_CALLBACK_URL", "at": "01-Login/platform/authenticator/auth.go:31"}]}` | not measured | The path is inside the image, where the folder is /01-Login. |  | `[{"root": "01-Login", "argv": ["go", "build", "-o", "out/auth0-go-web-app", "."], "declared_in": "01-Login/Dockerfile:15"}]` |  |  |  |
| starts | 01-Login | Login sample |  | . | docker, run, -d, -p, 3000:3000, --name, app, --env-file, ./${{ matrix.env_file }}, $IMAGE_TAG | ci | dichiarato | .github/workflows/ci.yml:43 | docker run -d -p 3000:3000 --name app | Starts the Login sample in a container, for the browser test of CI. |  |  | 3000 | .github/workflows/ci.yml:43 | web | `{"services": [{"name": "Auth0", "at": "01-Login/platform/authenticator/auth.go:20"}], "env": [{"name": "AUTH0_TEST_DOMAIN", "at": ".github/workflows/ci.yml:9"}, {"name": "AUTH0_TEST_CLIENT_ID", "at": ".github/workflows/ci.yml:10"}, {"name": "AUTH0_TEST_CLIENT_SECRET", "at": ".github/workflows/ci.yml:11"}], "files": [{"name": "01-Login/.env", "at": ".github/workflows/ci.yml:23"}]}` | not measured | The same step serves both samples through the matrix. |  | `[{"root": ".", "argv": ["mv", "${{ matrix.env_file }}.example", "${{ matrix.env_file }}"], "declared_in": ".github/workflows/ci.yml:32"}, {"root": ".", "argv": ["sed", "-i", "'s/{CLIENT_ID}/'$AUTH0_TEST_CLIENT_ID'/g'", "${{ matrix.env_file }}"], "declared_in": ".github/workflows/ci.yml:33"}, {"root": ".", "argv": ["sed", "-i", "'s/{DOMAIN}/'$AUTH0_TEST_DOMAIN'/g'", "${{ matrix.env_file }}"], "declared_in": ".github/workflows/ci.yml:34"}, {"root": ".", "argv": ["sed", "-i", "'s/{CLIENT_SECRET}/'$AUTH0_TEST_CLIENT_SECRET'/g'", "${{ matrix.env_file }}"], "declared_in": ".github/workflows/ci.yml:35"}, {"root": ".", "argv": ["docker", "build", "-t", "$IMAGE_TAG", "./${{ matrix.sample }}"], "declared_in": ".github/workflows/ci.yml:42"}]` | yes |  |  |
| builds | 01-Login |  |  | 01-Login | go, build, -o, out/auth0-go-web-app, . | project | dichiarato | 01-Login/Dockerfile:15 | go build -o out/auth0-go-web-app . | Compiles the Login sample, inside the image. |  |  |  |  |  | `{"tools": [{"name": "go", "at": "01-Login/Dockerfile:1"}]}` | not measured |  |  | `[{"root": "01-Login", "argv": ["go", "mod", "download"], "declared_in": "01-Login/Dockerfile:10"}]` |  |  |  |
| builds | 01-Login |  |  | 01-Login | docker, build, -t, auth0-golang-web-app, . | project | dichiarato | 01-Login/exec.sh:2 | docker build -t auth0-golang-web-app . | Builds the image of the Login sample. |  |  |  |  |  | `{"tools": [{"name": "docker", "at": "01-Login/exec.sh:2"}]}` | not measured |  | 01-Login/exec.ps1:1 |  |  |  |  |
| builds | 01-Login |  |  | . | docker, build, -t, $IMAGE_TAG, ./${{ matrix.sample }} | ci | dichiarato | .github/workflows/ci.yml:42 | docker build -t | Builds the image of the Login sample in CI. |  |  |  |  |  | `{"tools": [{"name": "docker", "at": ".github/workflows/ci.yml:42"}]}` | not measured | IMAGE_TAG is the name of the sample in lower case, set at ci.yml:41. |  | `[{"root": ".", "argv": ["mv", "${{ matrix.env_file }}.example", "${{ matrix.env_file }}"], "declared_in": ".github/workflows/ci.yml:32"}, {"root": ".", "argv": ["sed", "-i", "'s/{CLIENT_ID}/'$AUTH0_TEST_CLIENT_ID'/g'", "${{ matrix.env_file }}"], "declared_in": ".github/workflows/ci.yml:33"}, {"root": ".", "argv": ["sed", "-i", "'s/{DOMAIN}/'$AUTH0_TEST_DOMAIN'/g'", "${{ matrix.env_file }}"], "declared_in": ".github/workflows/ci.yml:34"}, {"root": ".", "argv": ["sed", "-i", "'s/{CLIENT_SECRET}/'$AUTH0_TEST_CLIENT_SECRET'/g'", "${{ matrix.env_file }}"], "declared_in": ".github/workflows/ci.yml:35"}]` | yes |  |  |
| prepares | 01-Login |  |  | 01-Login | go, mod, download | project | dichiarato | 01-Login/Dockerfile:10 | go mod download | Downloads the Go modules, inside the image. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |
| prepares | 01-Login |  |  | 01-Login | go, mod, vendor | project | dichiarato | 01-Login/README.md:22 | go mod vendor | Copies the Go modules into a vendor folder, before a local start. | yes | 01-Login/go.mod:1 |  |  |  |  | not measured |  |  |  |  |  |  |
| prepares | 01-Login |  |  | . | mv, ${{ matrix.env_file }}.example, ${{ matrix.env_file }} | ci | dichiarato | .github/workflows/ci.yml:32 | mv ${{ matrix.env_file }}.example | Makes the .env of the Login sample from its template. |  |  |  |  |  |  | not measured |  |  |  | yes |  |  |
| prepares | 01-Login |  |  | . | sed, -i, 's/{CLIENT_ID}/'$AUTH0_TEST_CLIENT_ID'/g', ${{ matrix.env_file }} | ci | dichiarato | .github/workflows/ci.yml:33 | sed -i 's/{CLIENT_ID}/' | Writes the client id of the test tenant into the .env. |  |  |  |  |  | `{"env": [{"name": "AUTH0_TEST_CLIENT_ID", "at": ".github/workflows/ci.yml:10"}]}` | not measured |  |  |  | yes |  |  |
| prepares | 01-Login |  |  | . | sed, -i, 's/{DOMAIN}/'$AUTH0_TEST_DOMAIN'/g', ${{ matrix.env_file }} | ci | dichiarato | .github/workflows/ci.yml:34 | sed -i 's/{DOMAIN}/' | Writes the domain of the test tenant into the .env. |  |  |  |  |  | `{"env": [{"name": "AUTH0_TEST_DOMAIN", "at": ".github/workflows/ci.yml:9"}]}` | not measured |  |  |  | yes |  |  |
| prepares | 01-Login |  |  | . | sed, -i, 's/{CLIENT_SECRET}/'$AUTH0_TEST_CLIENT_SECRET'/g', ${{ matrix.env_file }} | ci | dichiarato | .github/workflows/ci.yml:35 | sed -i 's/{CLIENT_SECRET}/' | Writes the client secret of the test tenant into the .env. |  |  |  |  |  | `{"env": [{"name": "AUTH0_TEST_CLIENT_SECRET", "at": ".github/workflows/ci.yml:11"}]}` | not measured |  |  |  | yes |  |  |
| starts | myapp | Login Quickstart |  | 01-Login-Quickstart | go, run, . | project | dichiarato | 01-Login-Quickstart/README.md:24 | go run . | Compiles and starts the Login Quickstart. | yes | 01-Login-Quickstart/.env.example:1 | 3000 | 01-Login-Quickstart/main.go:34 | web | `{"services": [{"name": "Auth0", "at": "01-Login-Quickstart/auth.go:27"}], "env": [{"name": "AUTH0_DOMAIN", "at": "01-Login-Quickstart/auth.go:22"}, {"name": "AUTH0_CLIENT_ID", "at": "01-Login-Quickstart/auth.go:23"}, {"name": "AUTH0_CLIENT_SECRET", "at": "01-Login-Quickstart/auth.go:24"}, {"name": "AUTH0_CALLBACK_URL", "at": "01-Login-Quickstart/auth.go:25"}, {"name": "SESSION_SECRET", "at": "01-Login-Quickstart/handlers.go:22"}], "tools": [{"name": "go", "at": "01-Login-Quickstart/go.mod:3"}]}` | not measured | The .env file is optional: the variables may come from the environment; the templates are read relative to the folder it runs in. |  |  |  |  |  |
| starts | myapp | Login Quickstart |  | 01-Login-Quickstart | ./exec.sh | project | dichiarato | 01-Login-Quickstart/README.md:34 | ./exec.sh | Builds the image of the Login Quickstart and starts it in a container. | yes | 01-Login-Quickstart/exec.sh:1 | 3000 | 01-Login-Quickstart/exec.sh:3 | web | `{"services": [{"name": "Auth0", "at": "01-Login-Quickstart/auth.go:27"}], "env": [{"name": "AUTH0_DOMAIN", "at": "01-Login-Quickstart/auth.go:22"}, {"name": "AUTH0_CLIENT_ID", "at": "01-Login-Quickstart/auth.go:23"}, {"name": "AUTH0_CLIENT_SECRET", "at": "01-Login-Quickstart/auth.go:24"}, {"name": "AUTH0_CALLBACK_URL", "at": "01-Login-Quickstart/auth.go:25"}, {"name": "SESSION_SECRET", "at": "01-Login-Quickstart/handlers.go:22"}], "files": [{"name": "01-Login-Quickstart/.env", "at": "01-Login-Quickstart/exec.sh:3"}], "tools": [{"name": "docker", "at": "01-Login-Quickstart/exec.sh:2"}]}` | not measured |  |  | `[{"root": "01-Login-Quickstart", "argv": ["cp", ".env.example", ".env"], "declared_in": "01-Login-Quickstart/README.md:32"}]` |  |  |  |
| starts | myapp | Login Quickstart | 01-Login-Quickstart/exec.sh | 01-Login-Quickstart | docker, run, --env-file, .env, -p, 3000:3000, -it, auth0-golang-web-app | project | dichiarato | 01-Login-Quickstart/exec.sh:3 | docker run --env-file .env -p 3000:3000 | Starts the Login Quickstart in a container. |  |  | 3000 | 01-Login-Quickstart/exec.sh:3 | web | `{"services": [{"name": "Auth0", "at": "01-Login-Quickstart/auth.go:27"}], "env": [{"name": "AUTH0_DOMAIN", "at": "01-Login-Quickstart/auth.go:22"}, {"name": "AUTH0_CLIENT_ID", "at": "01-Login-Quickstart/auth.go:23"}, {"name": "AUTH0_CLIENT_SECRET", "at": "01-Login-Quickstart/auth.go:24"}, {"name": "AUTH0_CALLBACK_URL", "at": "01-Login-Quickstart/auth.go:25"}, {"name": "SESSION_SECRET", "at": "01-Login-Quickstart/handlers.go:22"}], "files": [{"name": "01-Login-Quickstart/.env", "at": "01-Login-Quickstart/exec.sh:3"}], "tools": [{"name": "docker", "at": "01-Login-Quickstart/exec.sh:3"}]}` | not measured | The variables reach the program through --env-file: .dockerignore keeps .env out of the image. The same image name is used by the Login sample. | 01-Login-Quickstart/exec.ps1:2 | `[{"root": "01-Login-Quickstart", "argv": ["docker", "build", "-t", "auth0-golang-web-app", "."], "declared_in": "01-Login-Quickstart/exec.sh:2"}]` |  |  |  |
| starts | myapp | Login Quickstart |  | 01-Login-Quickstart | /app/out/auth0-go-web-app | project | dichiarato | 01-Login-Quickstart/Dockerfile:15 | /app/out/auth0-go-web-app | The command of the image of the Login Quickstart. |  |  | 3000 | 01-Login-Quickstart/Dockerfile:13 | web | `{"services": [{"name": "Auth0", "at": "01-Login-Quickstart/auth.go:27"}], "env": [{"name": "AUTH0_DOMAIN", "at": "01-Login-Quickstart/auth.go:22"}, {"name": "AUTH0_CLIENT_ID", "at": "01-Login-Quickstart/auth.go:23"}, {"name": "AUTH0_CLIENT_SECRET", "at": "01-Login-Quickstart/auth.go:24"}, {"name": "AUTH0_CALLBACK_URL", "at": "01-Login-Quickstart/auth.go:25"}, {"name": "SESSION_SECRET", "at": "01-Login-Quickstart/handlers.go:22"}]}` | not measured | The path is inside the image, where the folder is /app. |  | `[{"root": "01-Login-Quickstart", "argv": ["go", "build", "-o", "out/auth0-go-web-app", "."], "declared_in": "01-Login-Quickstart/Dockerfile:11"}]` |  |  |  |
| starts | myapp | Login Quickstart |  | . | docker, run, -d, -p, 3000:3000, --name, app, --env-file, ./${{ matrix.env_file }}, $IMAGE_TAG | ci | dichiarato | .github/workflows/ci.yml:43 | docker run -d -p 3000:3000 --name app | Starts the Login Quickstart in a container, for the browser test of CI. |  |  | 3000 | .github/workflows/ci.yml:43 | web | `{"services": [{"name": "Auth0", "at": "01-Login-Quickstart/auth.go:27"}], "env": [{"name": "AUTH0_TEST_DOMAIN", "at": ".github/workflows/ci.yml:9"}, {"name": "AUTH0_TEST_CLIENT_ID", "at": ".github/workflows/ci.yml:10"}, {"name": "AUTH0_TEST_CLIENT_SECRET", "at": ".github/workflows/ci.yml:11"}], "files": [{"name": "01-Login-Quickstart/.env", "at": ".github/workflows/ci.yml:25"}]}` | not measured | The sed of ci.yml:37, after the fifth step of before, writes the random session key into the .env: see the gap not_established. The same step serves both samples through the matrix. |  | `[{"root": ".", "argv": ["mv", "${{ matrix.env_file }}.example", "${{ matrix.env_file }}"], "declared_in": ".github/workflows/ci.yml:32"}, {"root": ".", "argv": ["sed", "-i", "'s/{CLIENT_ID}/'$AUTH0_TEST_CLIENT_ID'/g'", "${{ matrix.env_file }}"], "declared_in": ".github/workflows/ci.yml:33"}, {"root": ".", "argv": ["sed", "-i", "'s/{DOMAIN}/'$AUTH0_TEST_DOMAIN'/g'", "${{ matrix.env_file }}"], "declared_in": ".github/workflows/ci.yml:34"}, {"root": ".", "argv": ["sed", "-i", "'s/{CLIENT_SECRET}/'$AUTH0_TEST_CLIENT_SECRET'/g'", "${{ matrix.env_file }}"], "declared_in": ".github/workflows/ci.yml:35"}, {"root": ".", "argv": ["SESSION_SECRET=$(openssl", "rand", "-base64", "32)"], "declared_in": ".github/workflows/ci.yml:36"}, {"root": ".", "argv": ["docker", "build", "-t", "$IMAGE_TAG", "./${{ matrix.sample }}"], "declared_in": ".github/workflows/ci.yml:42"}]` | yes |  |  |
| builds | myapp |  |  | 01-Login-Quickstart | go, build, -o, out/auth0-go-web-app, . | project | dichiarato | 01-Login-Quickstart/Dockerfile:11 | go build -o out/auth0-go-web-app . | Compiles the Login Quickstart, inside the image. |  |  |  |  |  | `{"tools": [{"name": "go", "at": "01-Login-Quickstart/Dockerfile:1"}]}` | not measured |  |  | `[{"root": "01-Login-Quickstart", "argv": ["go", "mod", "download"], "declared_in": "01-Login-Quickstart/Dockerfile:7"}]` |  |  |  |
| builds | myapp |  | 01-Login-Quickstart/exec.sh | 01-Login-Quickstart | docker, build, -t, auth0-golang-web-app, . | project | dichiarato | 01-Login-Quickstart/exec.sh:2 | docker build -t auth0-golang-web-app . | Builds the image of the Login Quickstart. |  |  |  |  |  | `{"tools": [{"name": "docker", "at": "01-Login-Quickstart/exec.sh:2"}]}` | not measured |  | 01-Login-Quickstart/exec.ps1:1 |  |  |  |  |
| builds | myapp |  |  | . | docker, build, -t, $IMAGE_TAG, ./${{ matrix.sample }} | ci | dichiarato | .github/workflows/ci.yml:42 | docker build -t | Builds the image of the Login Quickstart in CI. |  |  |  |  |  | `{"tools": [{"name": "docker", "at": ".github/workflows/ci.yml:42"}]}` | not measured | IMAGE_TAG is the name of the sample in lower case, set at ci.yml:41. |  | `[{"root": ".", "argv": ["mv", "${{ matrix.env_file }}.example", "${{ matrix.env_file }}"], "declared_in": ".github/workflows/ci.yml:32"}]` | yes |  |  |
| prepares | myapp |  |  | 01-Login-Quickstart | go, mod, download | project | dichiarato | 01-Login-Quickstart/Dockerfile:7 | go mod download | Downloads the Go modules, inside the image. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |
| prepares | myapp |  |  | 01-Login-Quickstart | cp, .env.example, .env | project | dichiarato | 01-Login-Quickstart/README.md:32 | cp .env.example .env | Makes the .env from its template, to be filled in by hand. | yes | 01-Login-Quickstart/.env.example:1 |  |  |  |  | not measured |  |  |  |  |  |  |
| prepares | myapp |  |  | . | mv, ${{ matrix.env_file }}.example, ${{ matrix.env_file }} | ci | dichiarato | .github/workflows/ci.yml:32 | mv ${{ matrix.env_file }}.example | Makes the .env of the Login Quickstart from its template. |  |  |  |  |  |  | not measured |  |  |  | yes |  |  |
| prepares | myapp |  |  | . | sed, -i, 's/{CLIENT_ID}/'$AUTH0_TEST_CLIENT_ID'/g', ${{ matrix.env_file }} | ci | dichiarato | .github/workflows/ci.yml:33 | sed -i 's/{CLIENT_ID}/' | Writes the client id of the test tenant into the .env. |  |  |  |  |  | `{"env": [{"name": "AUTH0_TEST_CLIENT_ID", "at": ".github/workflows/ci.yml:10"}]}` | not measured |  |  |  | yes |  |  |
| prepares | myapp |  |  | . | sed, -i, 's/{DOMAIN}/'$AUTH0_TEST_DOMAIN'/g', ${{ matrix.env_file }} | ci | dichiarato | .github/workflows/ci.yml:34 | sed -i 's/{DOMAIN}/' | Writes the domain of the test tenant into the .env. |  |  |  |  |  | `{"env": [{"name": "AUTH0_TEST_DOMAIN", "at": ".github/workflows/ci.yml:9"}]}` | not measured |  |  |  | yes |  |  |
| prepares | myapp |  |  | . | sed, -i, 's/{CLIENT_SECRET}/'$AUTH0_TEST_CLIENT_SECRET'/g', ${{ matrix.env_file }} | ci | dichiarato | .github/workflows/ci.yml:35 | sed -i 's/{CLIENT_SECRET}/' | Writes the client secret of the test tenant into the .env. |  |  |  |  |  | `{"env": [{"name": "AUTH0_TEST_CLIENT_SECRET", "at": ".github/workflows/ci.yml:11"}]}` | not measured |  |  |  | yes |  |  |
| prepares | myapp |  |  | . | SESSION_SECRET=$(openssl, rand, -base64, 32) | ci | dichiarato | .github/workflows/ci.yml:36 | openssl rand -base64 32 | Generates a random session key in CI before writing it into the .env of the Login Quickstart. |  |  |  |  |  | `{"tools": [{"name": "openssl", "at": ".github/workflows/ci.yml:36"}]}` | not measured |  |  |  | yes |  |  |
| tests | auth0-golang-web-app-tests | Login sample |  | tests | npm, test | ci | dichiarato | .github/workflows/ci.yml:61 | run: npm test | Runs the sign-in test against the Login sample, in the job of the matrix that starts it. |  |  | 3000 | tests/playwright.config.js:8 | web | `{"services": [{"name": "Auth0", "at": "tests/login.spec.js:8"}], "commands": [{"name": "the start of 01-Login in CI", "at": ".github/workflows/ci.yml:43"}], "tools": [{"name": "node 20", "at": ".github/workflows/ci.yml:51"}], "env": [{"name": "AUTH0_TEST_DOMAIN", "at": ".github/workflows/ci.yml:9"}, {"name": "AUTH0_TEST_CLIENT_ID", "at": ".github/workflows/ci.yml:10"}, {"name": "AUTH0_TEST_CLIENT_SECRET", "at": ".github/workflows/ci.yml:11"}]}` | not measured |  |  | `[{"root": ".", "argv": ["docker", "build", "-t", "$IMAGE_TAG", "./${{ matrix.sample }}"], "declared_in": ".github/workflows/ci.yml:42"}, {"root": ".", "argv": ["docker", "run", "-d", "-p", "3000:3000", "--name", "app", "--env-file", "./${{ matrix.env_file }}", "$IMAGE_TAG"], "declared_in": ".github/workflows/ci.yml:43"}, {"root": ".", "argv": ["timeout", "60", "bash", "-c", "'until curl -sf http://localhost:3000; do sleep 2; done'"], "declared_in": ".github/workflows/ci.yml:47"}, {"root": "tests", "argv": ["npm", "install"], "declared_in": ".github/workflows/ci.yml:56"}, {"root": "tests", "argv": ["npx", "playwright", "install", "--with-deps", "chromium", "firefox"], "declared_in": ".github/workflows/ci.yml:57"}]` |  | playwright | ui |
| tests | auth0-golang-web-app-tests | Login Quickstart |  | tests | npm, test | ci | dichiarato | .github/workflows/ci.yml:61 | run: npm test | Runs the sign-in test against the Login Quickstart, in the job of the matrix that starts it. |  |  | 3000 | tests/playwright.config.js:8 | web | `{"services": [{"name": "Auth0", "at": "tests/login.spec.js:8"}], "commands": [{"name": "the start of 01-Login-Quickstart in CI", "at": ".github/workflows/ci.yml:43"}], "tools": [{"name": "node 20", "at": ".github/workflows/ci.yml:51"}], "env": [{"name": "AUTH0_TEST_DOMAIN", "at": ".github/workflows/ci.yml:9"}, {"name": "AUTH0_TEST_CLIENT_ID", "at": ".github/workflows/ci.yml:10"}, {"name": "AUTH0_TEST_CLIENT_SECRET", "at": ".github/workflows/ci.yml:11"}]}` | not measured |  |  | `[{"root": ".", "argv": ["docker", "build", "-t", "$IMAGE_TAG", "./${{ matrix.sample }}"], "declared_in": ".github/workflows/ci.yml:42"}, {"root": ".", "argv": ["docker", "run", "-d", "-p", "3000:3000", "--name", "app", "--env-file", "./${{ matrix.env_file }}", "$IMAGE_TAG"], "declared_in": ".github/workflows/ci.yml:43"}, {"root": ".", "argv": ["timeout", "60", "bash", "-c", "'until curl -sf http://localhost:3000; do sleep 2; done'"], "declared_in": ".github/workflows/ci.yml:47"}, {"root": "tests", "argv": ["npm", "install"], "declared_in": ".github/workflows/ci.yml:56"}, {"root": "tests", "argv": ["npx", "playwright", "install", "--with-deps", "chromium", "firefox"], "declared_in": ".github/workflows/ci.yml:57"}]` |  | playwright | ui |
| tests | auth0-golang-web-app-tests | Login sample |  | tests | npx, playwright, test, --config=playwright.config.js | project | dichiarato | tests/package.json:8 | npx playwright test --config=playwright.config.js | The script test of the tests, when the Login sample is the one on port 3000. |  | tests/playwright.config.js:3 | 3000 | tests/playwright.config.js:8 | web | `{"services": [{"name": "Auth0", "at": "tests/login.spec.js:8"}], "commands": [{"name": "a start of 01-Login", "at": "tests/playwright.config.js:8"}], "tools": [{"name": "chromium and firefox of Playwright", "at": "tests/playwright.config.js:14"}]}` | not measured | The configuration starts no server: the sample must already be listening. |  |  |  | playwright | ui |
| tests | auth0-golang-web-app-tests | Login Quickstart |  | tests | npx, playwright, test, --config=playwright.config.js | project | dichiarato | tests/package.json:8 | npx playwright test --config=playwright.config.js | The script test of the tests, when the Login Quickstart is the one on port 3000. |  | tests/playwright.config.js:3 | 3000 | tests/playwright.config.js:8 | web | `{"services": [{"name": "Auth0", "at": "tests/login.spec.js:8"}], "commands": [{"name": "a start of 01-Login-Quickstart", "at": "tests/playwright.config.js:8"}], "tools": [{"name": "chromium and firefox of Playwright", "at": "tests/playwright.config.js:14"}]}` | not measured | The configuration starts no server: the sample must already be listening. |  |  |  | playwright | ui |
| prepares | auth0-golang-web-app-tests |  |  | tests | npm, install | ci | dichiarato | .github/workflows/ci.yml:56 | npm install | Installs Playwright. |  |  |  |  |  | `{"tools": [{"name": "node 20", "at": ".github/workflows/ci.yml:51"}]}` | not measured |  |  |  |  |  |  |
| prepares | auth0-golang-web-app-tests |  |  | tests | npx, playwright, install, --with-deps, chromium, firefox | ci | dichiarato | .github/workflows/ci.yml:57 | npx playwright install --with-deps chromium firefox | Installs the two browsers of the test and their system libraries. |  |  |  |  |  |  | not measured |  |  | `[{"root": "tests", "argv": ["npm", "install"], "declared_in": ".github/workflows/ci.yml:56"}]` |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | rests_on | port | port_in | surface | needs | in_daodan | whole_system | before | ports | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | 01-Login | Login sample | 01-Login | dlv, debug | proposal | proposto | Starts the Login sample under Delve. | The module is a Go main package started with go run from its folder, and Delve is the debugger of Go; run from the same folder, the program finds its .env and its templates. | 01-Login/main.go:13, 01-Login/README.md:24, 01-Login/main.go:14, 01-Login/platform/router/router.go:31 | 3000 | 01-Login/main.go:26 | web | `{"services": [{"name": "Auth0", "at": "01-Login/platform/authenticator/auth.go:20"}], "files": [{"name": "01-Login/.env", "at": "01-Login/main.go:14"}], "env": [{"name": "AUTH0_DOMAIN", "at": "01-Login/platform/authenticator/auth.go:22"}, {"name": "AUTH0_CLIENT_ID", "at": "01-Login/platform/authenticator/auth.go:29"}, {"name": "AUTH0_CLIENT_SECRET", "at": "01-Login/platform/authenticator/auth.go:30"}, {"name": "AUTH0_CALLBACK_URL", "at": "01-Login/platform/authenticator/auth.go:31"}]}` | not measured |  |  |  |  |
| debug | myapp | Login Quickstart | 01-Login-Quickstart | dlv, debug | proposal | proposto | Starts the Login Quickstart under Delve. | The module is a Go main package started with go run from its folder, and Delve is the debugger of Go; run from the same folder, the program finds its templates. | 01-Login-Quickstart/main.go:13, 01-Login-Quickstart/README.md:24, 01-Login-Quickstart/main.go:24 | 3000 | 01-Login-Quickstart/main.go:34 | web | `{"services": [{"name": "Auth0", "at": "01-Login-Quickstart/auth.go:27"}], "env": [{"name": "AUTH0_DOMAIN", "at": "01-Login-Quickstart/auth.go:22"}, {"name": "AUTH0_CLIENT_ID", "at": "01-Login-Quickstart/auth.go:23"}, {"name": "AUTH0_CLIENT_SECRET", "at": "01-Login-Quickstart/auth.go:24"}, {"name": "AUTH0_CALLBACK_URL", "at": "01-Login-Quickstart/auth.go:25"}, {"name": "SESSION_SECRET", "at": "01-Login-Quickstart/handlers.go:22"}]}` | not measured |  |  |  |  |
| starts |  |  | . | docker, run, -d, -p, 3001:3000, --env-file, ./01-Login-Quickstart/.env, 01-login-quickstart | proposal | proposto | Starts the two samples side by side. | The two samples do not need each other and both listen on the literal port 3000, so together they run only in containers, with one of the two published on another port; the images take the names CI gives them. | .github/workflows/ci.yml:41, .github/workflows/ci.yml:42, .github/workflows/ci.yml:43, 01-Login/main.go:26, 01-Login-Quickstart/main.go:34 | 3000 | 01-Login/main.go:26 |  | `{"services": [{"name": "Auth0", "at": "01-Login/platform/authenticator/auth.go:20"}], "env": [{"name": "AUTH0_DOMAIN", "at": "01-Login/platform/authenticator/auth.go:22"}, {"name": "AUTH0_CLIENT_ID", "at": "01-Login/platform/authenticator/auth.go:29"}, {"name": "AUTH0_CLIENT_SECRET", "at": "01-Login/platform/authenticator/auth.go:30"}, {"name": "AUTH0_CALLBACK_URL", "at": "01-Login-Quickstart/auth.go:25"}, {"name": "SESSION_SECRET", "at": "01-Login-Quickstart/handlers.go:22"}], "files": [{"name": "01-Login/.env", "at": "01-Login/main.go:14"}, {"name": "01-Login-Quickstart/.env", "at": "01-Login-Quickstart/exec.sh:3"}], "tools": [{"name": "docker", "at": ".github/workflows/ci.yml:42"}]}` | not measured | yes | `[{"root": ".", "argv": ["docker", "build", "-t", "01-login", "./01-Login"], "declared_in": ".github/workflows/ci.yml:42"}, {"root": ".", "argv": ["docker", "run", "-d", "-p", "3000:3000", "--env-file", "./01-Login/.env", "01-login"], "declared_in": ".github/workflows/ci.yml:43"}, {"root": ".", "argv": ["docker", "build", "-t", "01-login-quickstart", "./01-Login-Quickstart"], "declared_in": ".github/workflows/ci.yml:42"}]` | `[{"service": "Login sample", "port": 3000, "port_in": "01-Login/main.go:26"}, {"service": "Login Quickstart", "port": 3001, "port_in": null}]` | AUTH0_CALLBACK_URL of the Login Quickstart must then name port 3001, and the Auth0 tenant must allow it. Cookies do not tell ports apart: on one host the two samples overwrite each other's cookie auth-session. |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AUTH0_DOMAIN | The domain of the Auth0 tenant. | no | 01-Login, myapp | starts, tests, debug | 01-Login/platform/authenticator/auth.go:22, 01-Login/web/app/logout/logout.go:13, 01-Login-Quickstart/auth.go:22 | yes |  | `[{"where": "template", "at": "01-Login/.env.example:2", "how": "empty"}, {"where": "template", "at": "01-Login-Quickstart/.env.example:1", "how": "empty"}, {"where": "ci", "at": ".github/workflows/ci.yml:34", "how": "reference"}, {"where": "docs", "at": "01-Login/README.md:17", "how": "empty"}, {"where": "docs", "at": "01-Login-Quickstart/README.md:14", "how": "empty"}]` |  |
| AUTH0_CLIENT_ID | The client id of the application in the Auth0 tenant; the Login sample starts without it, but nobody can sign in and the test fails. | no | 01-Login, myapp | starts, tests, debug | 01-Login/platform/authenticator/auth.go:29, 01-Login/web/app/logout/logout.go:32, 01-Login-Quickstart/auth.go:23 | yes |  | `[{"where": "template", "at": "01-Login/.env.example:1", "how": "empty"}, {"where": "template", "at": "01-Login-Quickstart/.env.example:2", "how": "empty"}, {"where": "ci", "at": ".github/workflows/ci.yml:33", "how": "reference"}, {"where": "docs", "at": "01-Login/README.md:16", "how": "empty"}, {"where": "docs", "at": "01-Login-Quickstart/README.md:15", "how": "empty"}]` |  |
| AUTH0_CLIENT_SECRET | The secret of the application in the Auth0 tenant; the Login sample starts without it, but nobody can sign in and the test fails. | yes | 01-Login, myapp | starts, tests, debug | 01-Login/platform/authenticator/auth.go:30, 01-Login-Quickstart/auth.go:24 | yes |  | `[{"where": "template", "at": "01-Login/.env.example:3", "how": "empty"}, {"where": "template", "at": "01-Login-Quickstart/.env.example:3", "how": "empty"}, {"where": "ci", "at": ".github/workflows/ci.yml:35", "how": "reference"}, {"where": "docs", "at": "01-Login/README.md:18", "how": "empty"}, {"where": "docs", "at": "01-Login-Quickstart/README.md:16", "how": "empty"}]` |  |
| AUTH0_CALLBACK_URL | The address Auth0 sends the browser back to; the tenant must allow it. The program starts without it, but nobody can sign in. | no | 01-Login, myapp | starts, tests, debug | 01-Login/platform/authenticator/auth.go:31, 01-Login-Quickstart/auth.go:25 | yes |  | `[{"where": "template", "at": "01-Login/.env.example:4", "how": "literal"}, {"where": "template", "at": "01-Login-Quickstart/.env.example:4", "how": "literal"}, {"where": "docs", "at": "01-Login/README.md:19", "how": "literal"}, {"where": "docs", "at": "01-Login-Quickstart/README.md:17", "how": "literal"}]` |  |
| SESSION_SECRET | The key that signs the session cookie of the Login Quickstart; the templates hold a placeholder, CI makes a random one. | yes | myapp | starts, tests, debug | 01-Login-Quickstart/handlers.go:22 | no |  | `[{"where": "template", "at": "01-Login-Quickstart/.env.example:5", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:37", "how": "reference"}, {"where": "docs", "at": "01-Login-Quickstart/README.md:18", "how": "literal"}]` | signed session, so sign-in |
| AUTH0_TEST_DOMAIN | The domain of the Auth0 test tenant, written into the .env of the sample under test. | no |  | prepares, starts, tests | .github/workflows/ci.yml:34 | yes |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:9", "how": "secret"}]` |  |
| AUTH0_TEST_CLIENT_ID | The client id in the Auth0 test tenant, written into the .env of the sample under test. | no |  | prepares, starts, tests | .github/workflows/ci.yml:33 | yes |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:10", "how": "secret"}]` |  |
| AUTH0_TEST_CLIENT_SECRET | The client secret in the Auth0 test tenant, written into the .env of the sample under test. | yes |  | prepares, starts, tests | .github/workflows/ci.yml:35 | yes |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:11", "how": "secret"}]` |  |
| SEMGREP_APP_TOKEN | The token of the Semgrep account, read by semgrep ci; no command of the project needs it. | yes |  | release | .github/workflows/semgrep.yml:25 | no |  | `[{"where": "ci", "at": ".github/workflows/semgrep.yml:25", "how": "secret"}]` | static scan of the repository in CI |

## 17. Logins

| unit | interface | method | has | what | external | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01-Login | Login sample | external provider | href="/login" | Sign-in of the Login sample through Universal Login of Auth0; the one account the project names is that of the browser test, in the tenant of CI. | Auth0 | 01-Login/web/template/home.html:20 | 01-Login/web/app/callback/callback.go:28 | `{"from": "external", "env": [], "user": "asdasd", "used_in": "tests/login.spec.js:9"}` | tests of auth0-golang-web-app-tests, Sign-in in the Login sample, Sign-out from the Login sample, Profile copy in the Login sample, Sign-in test in CI |
| myapp | Login Quickstart | external provider | href="/login" | Sign-in of the Login Quickstart through Universal Login of Auth0; the one account the project names is that of the browser test, in the tenant of CI. | Auth0 | 01-Login-Quickstart/templates/home.html:75 | 01-Login-Quickstart/handlers.go:76 | `{"from": "external", "env": [], "user": "asdasd", "used_in": "tests/login.spec.js:9"}` | tests of auth0-golang-web-app-tests, Sign-in in the Login Quickstart, Sign-out from the Login Quickstart, Profile copy in the Login Quickstart, Sign-in test in CI |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| The host of the user's picture on the Welcome and Profile pages is not a node. | The address is the picture field of the profile, which Auth0 gives at run time. |
| Which addresses the Auth0 tenant allows for the callback and for the return after logout. | They are settings of the tenant, outside the repository; the sources only hold the callback address of the templates (.env.example). |
| The paths of the authorization and token endpoints and of the signing keys in the Login sample, and whether go-auth0 makes a request to Auth0 when the client of the Login Quickstart is built or fetches keys in the callback. | The first come from the discovery document at run time; the second is inside the library, which is not in the checkout. |
| The sources of the Go modules and of the npm packages are not nodes. | go mod download and npm install use the defaults of their tools; no file of the project names them. |
| No arrow joins the Login sample and the Login Quickstart. | They are the same sample written twice, with the same paths, cookie name and port; no code, call or file is shared. |
| The call to /callback and the return after logout are not seen in the project. | Auth0 makes them through the browser; the arrows cite the route and the return address the project sends. |
| CircleCI is not a node. | README.md:3 shows a CircleCI badge, but no configuration of it is in the repository: CI is on Github Actions. |
| LICENSE, the READMEs and .gitignore at the root, CODEOWNERS and the issue forms have no node of their own. | Documentation and repository settings; those under .github belong to Repository automation. |

### Of the graph

| what | class |
| --- | --- |
| the two samples share no code and no call: the same five paths exist twice, and a caller joins a route only inside its own module; the test and the CI step reach either one, whichever the CI job started on port 3000 | same_routes_in_two_modules |
| the routes of 01-Login-Quickstart are registered with HandleFunc and a pattern without a method: they answer every method, and the pattern / answers every path no other one takes | any_method |
| login.Handler, callback.Handler, LoginHandler, CallbackHandler and LogoutHandler are factories: the registered handler is the anonymous function they return | handler_factory |
| the links between a sample and Auth0 are redirects of the browser: no HTTP client of the project makes them, and the return to /callback joins its route only through the value of AUTH0_CALLBACK_URL | browser_redirect |
| the authorization, token and key addresses of 01-Login come from the discovery document at run time; only the domain is in the configuration | address_from_discovery |
| the paths /.well-known/openid-configuration, /oauth/token and /userinfo, and the rest of what go-oidc, oauth2 and go-auth0 request, are written in the libraries, which are not in the checkout | path_in_library |
| IsAuthenticated redirects without a call to ctx.Abort(): whether the handler of /user still runs after the redirect depends on Gin, and is not established here | not_established |
| access_token is written into both sessions and nothing reads it | write_without_read |
| the picture of the user pages (01-Login/web/template/user.html:19, 01-Login-Quickstart/templates/user.html:111) is loaded from an address of the profile, known only at run time | address_at_run_time |
| CircleCI is named only by the badge of README.md:3: no configuration of it is in the repository | documentation_only |
| jQuery, Bootstrap and Font Awesome of 01-Login come from addresses of the templates, and js-cookie is a file copied into web/static/js: no manifest declares them | undeclared_dependency |
| a run cannot get past the first page without a real Auth0 tenant and an account of it, which only the secrets of the CI and the test name | needs_credentials |
| tests has no lockfile: the version of Playwright is the range of its package.json | no_lockfile |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| 01-Login | The module has no Go tests. | No _test.go file is tracked; only the browser test of the module in tests reaches it. | no_tests |
| myapp | The module has no Go tests. | No _test.go file is tracked; only the browser test of the module in tests reaches it. | no_tests |
| auth0-golang-web-app-tests | The module holds only the browser test. | tests/login.spec.js is its one test file. | no_unit_tests |
| auth0-golang-web-app-tests | The module is not started. | It only holds the browser test. | not_started |
| auth0-golang-web-app-tests | No debug command of the test is declared or proposed. | The module has one script, test, and is not started. | no_debug |
|  | semgrep ci (.github/workflows/semgrep.yml:23), on the whole repository. | It is a static scan, none of the five kinds; SEMGREP_APP_TOKEN serves only it, and no value of used_for says scan, so the entry carries release. | other_kind |
| 01-Login | The key that signs the session cookie is written at 01-Login/platform/router/router.go:27. | It is a literal of the code and no variable changes it. | secret_in_source |
| auth0-golang-web-app-tests | The password of the test account is written at tests/login.spec.js:10. | The test fills the form of Universal Login with a literal and no variable changes it. | secret_in_source |
| 01-Login | A start needs an Auth0 tenant that answers the discovery, and a sign-in an application of it with its client id, secret and allowed callback address. | 01-Login/main.go:20 ends the process when the discovery fails. | external_account_required |
| myapp | A sign-in needs an Auth0 tenant and an application of it with its client id, secret and allowed callback address. | The code and the profile are exchanged with that tenant (01-Login-Quickstart/handlers.go:76 and 86). | external_account_required |
| 01-Login | No account can be made by the project. | The account of the test exists only in the Auth0 tenant whose settings are secrets of the CI; in another tenant a person must create one. | no_test_account |
| myapp | No account can be made by the project. | The account of the test exists only in the Auth0 tenant whose settings are secrets of the CI; in another tenant a person must create one. | no_test_account |
|  | The values of AUTH0_TEST_DOMAIN, AUTH0_TEST_CLIENT_ID, AUTH0_TEST_CLIENT_SECRET and SEMGREP_APP_TOKEN. | They are secrets of the GitHub repository. | outside_repository |
| myapp | The sed of .github/workflows/ci.yml:37, which puts the random session key in the place of the placeholder of the .env, is not an entry. | Its line holds the placeholder of a secret, which was not read; in the job of 01-Login, whose template has no SESSION_SECRET, it changes nothing. | not_established |
| myapp | Whether the Login Quickstart can sign in with an empty SESSION_SECRET, and whether it starts with an empty domain or client. | The code checks none of them; what gorilla/sessions and go-auth0 do is inside the libraries, which are not in the checkout. | not_established |
| 01-Login | How exec.sh is called. | No file calls it, and it is tracked without the execute permission; its two lines are entries of their own. | not_established |
