# Epic Stack (`stack-epic-stack`)

Written by `python benchmarks/system-map/case_pages.py` from the references in `benchmarks/project-model/fixtures/real-stack-epic-stack/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/epicweb-dev/epic-stack |
| commit | 893610db76127fb5a5f1ffa786bee6b050637429 |
| licence | MIT |
| why | single-package React Router 7 template that still declares a Remix package, with SQLite replicated by LiteFS and every SaaS reached through environment variables |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 93 |
| flows | 46 |
| flow steps | 311 |
| modules | 2 |
| entry points | 216 |
| routes joined to callers | 127 |
| external calls | 20 |
| stores | 30 |
| declared commands | 43 |
| proposed commands | 1 |
| environment variables | 46 |
| of which secret | 11 |
| logins | 11 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Epic Stack | altro |  |  |  | A project template: the demo note-taking app Epic Notes (React Router 7 on an Express server, SQLite through Prisma replicated by LiteFS on Fly.io) with its tests, its mocks of the external services, its deployment files and the script that initialises a new project from it. | . | `[{"at": "package.json:2", "has": "epic-stack-template"}, {"at": "docs/getting-started.md:1", "has": "Getting Started with the Epic Stack"}]` |  |  |  |  |  |  |
| Web app | applicazione |  | Epic Stack | Browser | The React Router application Epic Notes: the route modules with their screens, loaders and actions, the shared components and the server-side helpers. | app, public, types, vite.config.ts, react-router.config.ts | `[{"at": "app/routes.ts:4", "has": "autoRoutes({"}, {"at": "app/root.tsx:66", "has": "Epic Notes"}]` |  |  |  |  |  |  |
| Web server | servizio o API |  | Epic Stack | Flyio | The Node process: an Express server that applies the request middleware, serves the built assets and hands every other request to React Router. | server, index.ts | `[{"at": "server/index.ts:23", "has": "const app = express()"}, {"at": "server/index.ts:211", "has": "app.listen(portToUse"}]` |  |  |  |  |  |  |
| Database | database |  | Epic Stack | SQLite, LiteFS | The application database: the Prisma schema, its one migration, the typed SQL query and the Prisma client. | prisma/schema.prisma, prisma/migrations, prisma/sql, app/utils/db.server.ts | `[{"at": "prisma/schema.prisma:10", "has": "provider = \"sqlite\""}, {"at": "app/utils/db.server.ts:13", "has": "new PrismaClient({"}]` |  |  |  |  |  |  |
| Cache database | database |  | Epic Stack | SQLite, LiteFS | A second SQLite file with one table, cache, opened with node:sqlite, beside an in-memory LRU cache; only the primary instance writes it. | app/utils/cache.server.ts | `[{"at": "app/utils/cache.server.ts:42", "has": "CREATE TABLE IF NOT EXISTS cache"}, {"at": "app/utils/cache.server.ts:35", "has": "new DatabaseSync(databasePath)"}]` |  |  |  |  |  |  |
| External service mocks | funzionalità |  | Epic Stack |  | An MSW server loaded into the Node process when MOCKS is true, and by the Vitest setup: it answers in place of Resend, GitHub, Tigris and Pwned Passwords. | tests/mocks | `[{"at": "tests/mocks/index.ts:8", "has": "setupServer("}, {"at": "index.ts:20", "has": "await import('./tests/mocks/index.ts')"}]` |  |  |  |  |  |  |
| Tests | altro |  | Epic Stack |  | The Playwright end-to-end tests with their fixtures and the setup of the Vitest unit tests that sit beside the code in app/. | tests/e2e, tests/setup, tests/playwright-utils.ts, tests/db-utils.ts, tests/utils.ts, playwright.config.ts | `[{"at": "playwright.config.ts:6", "has": "testDir: './tests/e2e'"}, {"at": "vite.config.ts:77", "has": "./app/**/*.test.{ts,tsx}"}]` |  |  |  |  |  |  |
| Template setup script | funzionalità |  | Epic Stack |  | The script the project generator runs once in a new copy of the template: it renames the app, writes .env, runs the setup and can create the Fly.io apps. | remix.init | `[{"at": "remix.init/index.mjs:34", "has": "export default async function main({ rootDirectory })"}, {"at": "remix.init/package.json:2", "has": "remix.init"}]` |  |  |  |  |  |  |
| Deployment configuration | altro |  | Epic Stack |  | The container image, the LiteFS configuration that starts the app inside it and the Fly.io app definition. | other/Dockerfile, other/Dockerfile.dockerignore, other/litefs.yml, fly.toml | `[{"at": "fly.toml:17", "has": "dockerfile = \"/other/Dockerfile\""}, {"at": "other/Dockerfile:96", "has": "CMD [\"litefs\", \"mount\"]"}]` |  |  |  |  |  |  |
| CI and deploy workflow | altro |  | Epic Stack | Github Actions | The one GitHub Actions workflow: lint, type check, Vitest, Playwright, then the image build and the deployment on pushes to main and dev. | .github/workflows/deploy.yml | `[{"at": ".github/workflows/deploy.yml:195", "has": "needs: [lint, typecheck, vitest, playwright, container]"}]` |  |  |  |  |  |  |
| App layout | schermata |  | Web app | Browser | The frame of every page: logo, search bar, Log In button or user menu, theme switch and toasts; its loader recognises the signed-in user. | app/root.tsx, app/components/user-dropdown.tsx, app/components/search-bar.tsx, app/components/toaster.tsx, app/entry.client.tsx | `[{"at": "app/root.tsx:71", "has": "export async function loader({ request }: Route.LoaderArgs)"}, {"at": "app/root.tsx:214", "has": "<Link to=\"/login\">Log In</Link>"}]` |  |  |  |  |  |  |
| Marketing pages | schermata |  | Web app | Browser | The home page with the logos of the stack and the static About, Privacy, Support and Terms of Service pages. | app/routes/_marketing | `[{"at": "app/routes/_marketing/index.tsx:55", "has": "The Epic Stack</a>"}]` | GET /, GET /about, GET /privacy, GET /support, GET /tos |  |  |  |  |  |
| Sign-in and sign-up | funzionalità |  | Web app |  | The route modules of authentication: login, sign-up, verification, onboarding, password recovery, provider and passkey routes, logout. | app/routes/_auth | `[{"at": "app/routes/_auth/login.tsx:45", "has": "export async function action({ request }: Route.ActionArgs)"}]` |  |  |  |  |  |  |
| Login | schermata |  | Sign-in and sign-up | Browser | The login page with the username and password form, the passkey button and the GitHub button; its server file puts a new session in the cookie or asks for the two-factor code. | app/routes/_auth/login.tsx, app/routes/_auth/login.server.ts | `[{"at": "app/routes/_auth/login.tsx:105", "has": "Welcome back!"}, {"at": "app/routes/_auth/login.server.ts:17", "has": "export async function handleNewSession("}]` | GET /login, POST /login |  |  |  |  |  |
| Sign up | schermata |  | Sign-in and sign-up | Browser | The page that asks for an e-mail address and sends the verification code. | app/routes/_auth/signup.tsx | `[{"at": "app/routes/_auth/signup.tsx:143", "has": "Let's start your journey!"}]` | GET /signup, POST /signup |  |  |  |  |  |
| Verify code | schermata |  | Sign-in and sign-up | Browser | The page where a six-character code is entered, for onboarding, password reset, e-mail change and two-factor; its server file creates and checks the codes. | app/routes/_auth/verify.tsx, app/routes/_auth/verify.server.ts | `[{"at": "app/routes/_auth/verify.tsx:51", "has": "Check your email"}, {"at": "app/routes/_auth/verify.server.ts:140", "has": "export async function validateRequest("}]` | GET /verify, POST /verify |  |  |  |  |  |
| Onboarding | schermata |  | Sign-in and sign-up | Browser | The page that completes a new account, after the e-mail code or after a first sign-in with a provider. | app/routes/_auth/onboarding | `[{"at": "app/routes/_auth/onboarding/index.tsx:157", "has": "Welcome aboard {loaderData.email}!"}]` | GET /onboarding, POST /onboarding, GET /onboarding/:provider, POST /onboarding/:provider |  |  |  |  |  |
| Forgot Password | schermata |  | Sign-in and sign-up | Browser | The page that asks for a username or an e-mail and sends the reset code. | app/routes/_auth/forgot-password.tsx | `[{"at": "app/routes/_auth/forgot-password.tsx:137", "has": "Forgot Password</h1>"}]` | GET /forgot-password, POST /forgot-password |  |  |  |  |  |
| Password Reset | schermata |  | Sign-in and sign-up | Browser | The page where the new password is chosen after the reset code. | app/routes/_auth/reset-password.tsx, app/routes/_auth/reset-password.server.ts | `[{"at": "app/routes/_auth/reset-password.tsx:101", "has": "Password Reset</h1>"}]` | GET /reset-password, POST /reset-password |  |  |  |  |  |
| Provider sign-in routes | servizio o API |  | Sign-in and sign-up |  | The two routes of a sign-in with an external provider: the action that starts it and the callback that links the account, opens a session or sends to onboarding. | app/routes/_auth/auth.$provider | `[{"at": "app/routes/_auth/auth.$provider/index.ts:18", "has": "authenticator.authenticate(providerName, request)"}, {"at": "app/routes/_auth/auth.$provider/callback.ts:31", "has": "export async function loader"}]` | GET /auth/:provider, POST /auth/:provider, GET /auth/:provider/callback |  |  |  |  |  |
| Passkey routes | servizio o API |  | Sign-in and sign-up |  | The JSON routes of WebAuthn: options and verification for a login with a passkey and for the registration of one. | app/routes/_auth/webauthn | `[{"at": "app/routes/_auth/webauthn/authentication.ts:17", "has": "generateAuthenticationOptions({"}, {"at": "app/routes/_auth/webauthn/registration.ts:84", "has": "verifyRegistrationResponse({"}]` | GET /webauthn/authentication, POST /webauthn/authentication, GET /webauthn/registration, POST /webauthn/registration |  |  |  |  |  |
| Logout route | servizio o API |  | Sign-in and sign-up |  | The route that ends the session. | app/routes/_auth/logout.tsx | `[{"at": "app/routes/_auth/logout.tsx:10", "has": "return logout({ request })"}]` | GET /logout, POST /logout |  |  |  |  |  |
| Users | schermata |  | Web app | Browser | The search page of the users. | app/routes/users/index.tsx | `[{"at": "app/routes/users/index.tsx:30", "has": "Epic Notes Users"}]` | GET /users |  |  |  |  |  |
| User profile | schermata |  | Web app | Browser | The public page of a user, with the links to the notes and, for its owner, to the settings and the logout; /me redirects to one's own. | app/routes/users/$username/index.tsx, app/routes/me.tsx | `[{"at": "app/routes/users/$username/index.tsx:70", "has": "Joined {data.userJoinedDisplay}"}, {"at": "app/routes/me.tsx:18", "has": "return redirect(`/users/${user.username}`)"}]` | GET /users/:username, GET /me |  |  |  |  |  |
| Notes | funzionalità |  | Web app |  | The route modules of a user's notes: the list, a note and the editor. | app/routes/users/$username/notes | `[{"at": "app/routes/users/$username/notes/_layout.tsx:51", "has": "{ownerDisplayName}'s Notes"}]` |  |  |  |  |  |  |
| Notes list | schermata |  | Notes | Browser | The column with the titles of a user's notes and, for the owner, the New Note link. | app/routes/users/$username/notes/_layout.tsx, app/routes/users/$username/notes/index.tsx | `[{"at": "app/routes/users/$username/notes/_layout.tsx:63", "has": "New Note"}]` | GET /users/:username/notes |  |  |  |  |  |
| Note page | schermata |  | Notes | Browser | One note with its images and, for who may, the Edit link and the Delete button. | app/routes/users/$username/notes/$noteId.tsx | `[{"at": "app/routes/users/$username/notes/$noteId.tsx:122", "has": "{loaderData.note.title}"}]` | GET /users/:username/notes/:noteId, POST /users/:username/notes/:noteId |  |  |  |  |  |
| Note editor | schermata |  | Notes | Browser | The form of a note (title, content, images), used to create one and to edit one, with the action that saves it. | app/routes/users/$username/notes/+shared, app/routes/users/$username/notes/new.tsx, app/routes/users/$username/notes/$noteId_.edit.tsx | `[{"at": "app/routes/users/$username/notes/+shared/note-editor.server.tsx:27", "has": "export async function action({ request }: ActionFunctionArgs)"}]` | GET /users/:username/notes/new, POST /users/:username/notes/new, GET /users/:username/notes/:noteId/edit, POST /users/:username/notes/:noteId/edit |  |  |  |  |  |
| Profile settings | funzionalità |  | Web app |  | The route modules under /settings/profile, where a signed-in user changes the account. | app/routes/settings/profile | `[{"at": "app/routes/settings/profile/_layout.tsx:21", "has": "export async function loader({ request }: Route.LoaderArgs)"}]` |  |  |  |  |  |  |
| Edit Profile | schermata |  | Profile settings | Browser | The main settings page: name and username, the links to the other settings, the download of one's data, the sign-out of the other sessions and the deletion of the account. | app/routes/settings/profile/index.tsx, app/routes/settings/profile/_layout.tsx | `[{"at": "app/routes/settings/profile/_layout.tsx:17", "has": "Edit Profile"}, {"at": "app/routes/settings/profile/index.tsx:365", "has": "Delete all your data"}]` | GET /settings/profile, POST /settings/profile |  |  |  |  |  |
| Change Email | schermata |  | Profile settings | Browser | The page that asks for a new e-mail address and confirms it with a code sent there. | app/routes/settings/profile/change-email.tsx, app/routes/settings/profile/change-email.server.tsx | `[{"at": "app/routes/settings/profile/change-email.tsx:118", "has": "Change Email</h1>"}]` | GET /settings/profile/change-email, POST /settings/profile/change-email |  |  |  |  |  |
| Change Password | schermata |  | Profile settings | Browser | The page that changes the password, and the one that creates it for an account born from a provider. | app/routes/settings/profile/password.tsx, app/routes/settings/profile/password_.create.tsx | `[{"at": "app/routes/settings/profile/password.tsx:177", "has": "Change Password"}, {"at": "app/routes/settings/profile/password_.create.tsx:132", "has": "Create Password"}]` | GET /settings/profile/password, POST /settings/profile/password, GET /settings/profile/password/create, POST /settings/profile/password/create |  |  |  |  |  |
| Profile photo | schermata |  | Profile settings | Browser | The page that uploads a new profile photo or deletes the current one. | app/routes/settings/profile/photo.tsx | `[{"at": "app/routes/settings/profile/photo.tsx:198", "has": "Save Photo"}]` | GET /settings/profile/photo, POST /settings/profile/photo |  |  |  |  |  |
| Two-factor authentication | schermata |  | Profile settings | Browser | The pages that enable two-factor authentication with a QR code and a first code, and that disable it. | app/routes/settings/profile/two-factor | `[{"at": "app/routes/settings/profile/two-factor/index.tsx:83", "has": "Enable 2FA"}, {"at": "app/routes/settings/profile/two-factor/verify.tsx:147", "has": "Scan this QR code with your authenticator app."}]` | GET /settings/profile/two-factor, POST /settings/profile/two-factor, GET /settings/profile/two-factor/verify, POST /settings/profile/two-factor/verify, GET /settings/profile/two-factor/disable, POST /settings/profile/two-factor/disable |  |  |  |  |  |
| Connections | schermata |  | Profile settings | Browser | The page that lists the provider accounts connected to the user, connects another and disconnects one. | app/routes/settings/profile/connections.tsx | `[{"at": "app/routes/settings/profile/connections.tsx:30", "has": "Connections</Icon>"}]` | GET /settings/profile/connections, POST /settings/profile/connections |  |  |  |  |  |
| Passkeys | schermata |  | Profile settings | Browser | The page that lists the user's passkeys, registers a new one and deletes one. | app/routes/settings/profile/passkeys.tsx | `[{"at": "app/routes/settings/profile/passkeys.tsx:129", "has": "Passkeys</h1>"}]` | GET /settings/profile/passkeys, POST /settings/profile/passkeys |  |  |  |  |  |
| Cache Admin | schermata |  | Web app | Browser | The page, for the role admin only, that searches the keys of the two caches on a chosen instance, shows a value and deletes an entry. | app/routes/admin/cache/index.tsx, app/routes/admin/cache/lru.$cacheKey.ts, app/routes/admin/cache/sqlite.$cacheKey.ts | `[{"at": "app/routes/admin/cache/index.tsx:101", "has": "Cache Admin</h1>"}, {"at": "app/routes/admin/cache/index.tsx:35", "has": "requireUserWithRole(request, 'admin')"}]` | GET /admin/cache, POST /admin/cache, GET /admin/cache/lru/:cacheKey, GET /admin/cache/sqlite/:cacheKey |  |  |  |  |  |
| Cache update route | servizio o API |  | Web app |  | The internal route through which an instance that is not the primary asks the primary to write or delete a cache entry, protected by the internal command token. | app/routes/admin/cache/sqlite.server.ts, app/routes/admin/cache/sqlite.tsx | `[{"at": "app/routes/admin/cache/sqlite.server.ts:35", "has": "export async function action({ request }: Route.ActionArgs)"}, {"at": "app/routes/admin/cache/sqlite.server.ts:44", "has": "request.headers.get('Authorization') === `Bearer ${token}`"}]` | POST /admin/cache/sqlite |  |  |  |  |  |
| Health check route | servizio o API |  | Web app |  | The route the Fly.io service check calls: it queries the database and makes a HEAD request to the app itself. | app/routes/resources/healthcheck.tsx | `[{"at": "app/routes/resources/healthcheck.tsx:15", "has": "prisma.$queryRaw`SELECT 1`"}]` | GET /resources/healthcheck |  |  |  |  |  |
| Image route | servizio o API |  | Web app |  | The route that returns an image resized by openimg, taken from the object storage by key, from an allowed URL or from the public folder. | app/routes/resources/images.tsx | `[{"at": "app/routes/resources/images.tsx:37", "has": "return getImgResponse(request, {"}]` | GET /resources/images |  |  |  |  |  |
| User data download route | servizio o API |  | Web app |  | The route that returns as JSON the signed-in user with the photo, the notes and their images, the sessions and the roles; the password is left out, and connections and passkeys are not included. | app/routes/resources/download-user-data.tsx | `[{"at": "app/routes/resources/download-user-data.tsx:36", "has": "password: false"}]` | GET /resources/download-user-data |  |  |  |  |  |
| Theme switch | funzionalità |  | Web app | Browser | The button that cycles between the system, light and dark theme, and the action that stores the choice in a cookie. | app/routes/resources/theme-switch.tsx | `[{"at": "app/routes/resources/theme-switch.tsx:81", "has": "action=\"/resources/theme-switch\""}]` | POST /resources/theme-switch |  |  |  |  |  |
| SEO routes | servizio o API |  | Web app |  | The routes that generate robots.txt and the sitemap from the routes of the server build. | app/routes/_seo | `[{"at": "app/routes/_seo/sitemap[.]xml.ts:8", "has": "generateSitemap(request, context.serverBuild.routes"}]` | GET /robots.txt, GET /sitemap.xml |  |  |  |  |  |
| Not found page | schermata |  | Web app | Browser | The catch-all route: it answers 404 and shows the path that was not found. | app/routes/$.tsx | `[{"at": "app/routes/$.tsx:34", "has": "We can't find this page:"}]` | GET /*, POST /* |  |  |  |  |  |
| Authentication | autenticazione |  | Web app |  | The server-side functions of identity: who is signed in, login, sign-up, logout, password hashing and the check of a password against the breach database, with the cookie storages they use. | app/utils/auth.server.ts, app/utils/session.server.ts, app/utils/verification.server.ts, app/utils/totp.server.ts, app/utils/honeypot.server.ts, app/utils/redirect-cookie.server.ts | `[{"at": "app/utils/auth.server.ts:29", "has": "export async function getUserId(request: Request)"}, {"at": "app/utils/auth.server.ts:20", "has": "new Authenticator<ProviderUser>()"}]` |  |  |  |  |  |  |
| Permissions | funzionalità |  | Web app |  | The role-based access control: the checks that a user has a role or a permission such as delete:note:own. | app/utils/permissions.server.ts, app/utils/user.ts | `[{"at": "app/utils/permissions.server.ts:6", "has": "export async function requireUserWithPermission("}]` |  |  |  |  |  |  |
| GitHub provider | funzionalità |  | Web app |  | The one external identity provider configured: the GitHub strategy, the lookup of a connected account's name and the form button that starts the sign-in. | app/utils/providers, app/utils/connections.server.ts, app/utils/connections.tsx | `[{"at": "app/utils/providers/github.server.ts:55", "has": "return new GitHubStrategy("}, {"at": "app/utils/connections.server.ts:8", "has": "github: new GitHubProvider()"}]` |  |  |  |  |  |  |
| E-mail sending | funzionalità |  | Web app |  | The function that renders a React e-mail and posts it to the mail service; without a key and without mocks it only logs the e-mail. | app/utils/email.server.ts | `[{"at": "app/utils/email.server.ts:24", "has": "export async function sendEmail({"}]` |  |  |  |  |  |  |
| Image storage | funzionalità |  | Web app |  | The client of the object storage: it signs the requests with AWS Signature V4 and uploads profile and note images. | app/utils/storage.server.ts | `[{"at": "app/utils/storage.server.ts:11", "has": "async function uploadToStorage(file: File \| FileUpload, key: string)"}]` |  |  |  |  |  |  |
| Error monitoring | funzionalità |  | Web app |  | The initialisation of the monitoring SDK in the server and in the browser, the filters of the events and the error boundary that reports what it catches. | app/utils/monitoring.client.tsx, server/utils/monitoring.ts, app/utils/sentry-event-filters.ts, app/components/error-boundary.tsx | `[{"at": "server/utils/monitoring.ts:10", "has": "Sentry.init({"}, {"at": "app/utils/monitoring.client.tsx:4", "has": "Sentry.init({"}]` |  |  |  |  |  |  |
| Server rendering entry | funzionalità |  | Web app |  | The server entry of React Router: it validates the environment at start, renders the documents with the security headers and handles the errors of loaders and actions. | app/entry.server.tsx, app/utils/env.server.ts | `[{"at": "app/entry.server.tsx:30", "has": "export default async function handleRequest("}, {"at": "app/utils/env.server.ts:42", "has": "export function init()"}]` |  |  |  |  |  |  |
| LiteFS client | funzionalità |  | Web app |  | The re-export of litefs-js: which instance is the primary, the replay of a request on the primary or on a named instance. | app/utils/litefs.server.ts | `[{"at": "app/utils/litefs.server.ts:14", "has": "from 'litefs-js'"}]` |  |  |  |  |  |  |
| Session cookie | entità |  | Web app | Browser | The signed cookie en_session: the id of the session, its expiry and the time of the last two-factor verification. | app/utils/session.server.ts, store:cookies/en_session | `[{"at": "app/utils/session.server.ts:5", "has": "name: 'en_session'"}]` |  |  |  |  |  |  |
| Verification cookie | entità |  | Web app | Browser | The signed cookie en_verification, ten minutes long: what a flow in several steps carries between them (the onboarding e-mail, the username of a reset, the new e-mail, the session waiting for the two-factor code). | app/utils/verification.server.ts, store:cookies/en_verification | `[{"at": "app/utils/verification.server.ts:5", "has": "name: 'en_verification'"}]` |  |  |  |  |  |  |
| Theme cookie | entità |  | Web app | Browser | The cookie en_theme: light or dark, absent for the system theme. | app/utils/theme.server.ts, store:cookies/en_theme | `[{"at": "app/utils/theme.server.ts:3", "has": "const cookieName = 'en_theme'"}]` |  |  |  |  |  |  |
| Toast cookie | entità |  | Web app | Browser | The signed cookie en_toast: the message to show on the next page, destroyed once it is read. | app/utils/toast.server.ts, store:cookies/en_toast | `[{"at": "app/utils/toast.server.ts:20", "has": "name: 'en_toast'"}]` |  |  |  |  |  |  |
| Passkey challenge cookie | entità |  | Web app | Browser | The signed cookie webauthn-challenge, two hours long: the challenge of a passkey login or registration and, for a registration, the WebAuthn user id. | app/routes/_auth/webauthn/utils.server.ts::passkeyCookie, store:cookies/webauthn-challenge | `[{"at": "app/routes/_auth/webauthn/utils.server.ts:9", "has": "createCookie('webauthn-challenge'"}]` |  |  |  |  |  |  |
| Return address cookie | entità |  | Web app | Browser | The cookie redirectTo, ten minutes long: the page to go back to after a sign-in with a provider. | app/utils/redirect-cookie.server.ts, store:cookies/redirectTo | `[{"at": "app/utils/redirect-cookie.server.ts:3", "has": "const key = 'redirectTo'"}]` |  |  |  |  |  |  |
| Request middleware | funzionalità |  | Web server |  | What every request passes before React Router: the redirect to HTTPS, the removal of a trailing slash, compression, security headers, the access log, three levels of rate limit and the static files. | server/index.ts, server/app.ts | `[{"at": "server/index.ts:104", "has": "const strongestRateLimit = rateLimit({"}, {"at": "server/app.ts:16", "has": "createRequestHandler({"}]` |  |  |  |  |  |  |
| Process entry | funzionalità |  | Web server |  | The file node starts: it loads .env, installs the mocks when MOCKS is true and imports the server. | index.ts | `[{"at": "index.ts:23", "has": "await import('./server/index.ts')"}]` |  |  |  |  |  |  |
| Database seed | funzionalità |  | Database |  | The Prisma seed: five random users with notes and images and the administrator kody with a connected mock GitHub account. | prisma/seed.ts | `[{"at": "prisma/seed.ts:12", "has": "async function seed()"}, {"at": "package.json:160", "has": "\"seed\": \"tsx prisma/seed.ts\""}]` |  |  |  |  |  |  |
| User | entità |  | Database | Database | A person with an account: e-mail, username and name. | prisma/schema.prisma::User, store:sqlite/User | `[{"at": "prisma/schema.prisma:14", "has": "model User {"}]` |  |  |  |  |  |  |
| Note | entità |  | Database | Database | A note of a user: title and content. | prisma/schema.prisma::Note, store:sqlite/Note | `[{"at": "prisma/schema.prisma:32", "has": "model Note {"}]` |  |  |  |  |  |  |
| Note image | entità |  | Database | Database | An image of a note: the alternative text and the key of the object in the storage. | prisma/schema.prisma::NoteImage, store:sqlite/NoteImage | `[{"at": "prisma/schema.prisma:51", "has": "model NoteImage {"}]` |  |  |  |  |  |  |
| User image | entità |  | Database | Database | The profile photo of a user, as the key of the object in the storage. | prisma/schema.prisma::UserImage, store:sqlite/UserImage | `[{"at": "prisma/schema.prisma:66", "has": "model UserImage {"}]` |  |  |  |  |  |  |
| Password | entità |  | Database | Database | The bcrypt hash of a user's password; an account born from a provider has none. | prisma/schema.prisma::Password, store:sqlite/Password | `[{"at": "prisma/schema.prisma:78", "has": "model Password {"}]` |  |  |  |  |  |  |
| Session | entità |  | Database | Database | A signed-in session of a user, with its expiry. | prisma/schema.prisma::Session, store:sqlite/Session | `[{"at": "prisma/schema.prisma:85", "has": "model Session {"}]` |  |  |  |  |  |  |
| Permission | entità |  | Database | Database | An action on an entity with an access (own or any), given to roles. | prisma/schema.prisma::Permission, store:sqlite/Permission | `[{"at": "prisma/schema.prisma:99", "has": "model Permission {"}]` |  |  |  |  |  |  |
| Role | entità |  | Database | Database | A named set of permissions given to users: admin and user. | prisma/schema.prisma::Role, store:sqlite/Role | `[{"at": "prisma/schema.prisma:114", "has": "model Role {"}]` |  |  |  |  |  |  |
| Verification | entità |  | Database | Database | The secret and the settings of a one-time code for a target and a type: an e-mail code that expires, or the lasting two-factor secret of a user. | prisma/schema.prisma::Verification, store:sqlite/Verification | `[{"at": "prisma/schema.prisma:126", "has": "model Verification {"}]` |  |  |  |  |  |  |
| Connection | entità |  | Database | Database | The link between a user and an account of an external provider. | prisma/schema.prisma::Connection, store:sqlite/Connection | `[{"at": "prisma/schema.prisma:157", "has": "model Connection {"}]` |  |  |  |  |  |  |
| Passkey | entità |  | Database | Database | A WebAuthn credential of a user: public key, counter and device type. | prisma/schema.prisma::Passkey, store:sqlite/Passkey | `[{"at": "prisma/schema.prisma:171", "has": "model Passkey {"}]` |  |  |  |  |  |  |
| Cache entry | entità |  | Cache database | Cache database | A cached value with its metadata (creation time, time to live, stale time) under a key, such as the data of a connected GitHub account. | app/utils/cache.server.ts::cache, store:sqlite-cache/cache | `[{"at": "app/utils/cache.server.ts:134", "has": "INSERT OR REPLACE INTO cache (key, value, metadata)"}]` |  |  |  |  |  |  |
| Mock fixtures folder | filesystem |  | External service mocks |  | The folder where the mocks keep what the services would hold: the e-mails sent, the uploaded images, the mock GitHub users; it also holds the images of the seed. | tests/fixtures | `[{"at": "tests/mocks/utils.ts:7", "has": "path.join(__dirname, '..', 'fixtures')"}, {"at": "tests/mocks/tigris.ts:13", "has": "path.join(FIXTURES_DIR, 'uploaded')"}]` |  |  |  |  |  |  |
| Visitor | attore | external |  |  | A person who is not signed in: reads profiles and notes, searches users, signs up and logs in. |  | `[{"at": "app/routes/_auth/login.tsx:41", "has": "await requireAnonymous(request)"}]` |  | app/routes/_auth/login.tsx:41, app/root.tsx:214 |  |  |  |  |
| Signed-in user | attore | external |  |  | A person with a session: writes notes and manages the account. |  | `[{"at": "app/utils/auth.server.ts:49", "has": "export async function requireUserId("}]` |  | app/utils/auth.server.ts:49 |  |  |  |  |
| Administrator | attore | external |  |  | A signed-in user with the role admin: manages the cache and may delete any note. |  | `[{"at": "app/routes/admin/cache/index.tsx:35", "has": "requireUserWithRole(request, 'admin')"}]` |  | app/routes/admin/cache/index.tsx:35, prisma/seed.ts:126 |  |  |  |  |
| Developer | attore | external |  |  | Who creates a project from the template, runs it locally and pushes it. |  | `[{"at": "package.json:14", "has": "\"dev\": \"cross-env NODE_ENV=development MOCKS=true node index.ts\""}]` |  | package.json:14, docs/getting-started.md:8 |  |  |  |  |
| Browser | dispositivo | external |  |  | The web browser that shows the pages and hydrates them. |  | `[{"at": "app/entry.client.tsx:10", "has": "hydrateRoot(document, <HydratedRouter />)"}]` |  | app/entry.client.tsx:10, playwright.config.ts:25 |  |  |  |  |
| Passkey authenticator | dispositivo | external |  |  | The device or security key that holds a passkey and signs the challenge, reached through the browser's WebAuthn interface. |  | `[{"at": "app/routes/_auth/login.tsx:247", "has": "startAuthentication({ optionsJSON: options })"}]` |  | app/routes/_auth/login.tsx:247, app/routes/settings/profile/passkeys.tsx:105 |  |  |  |  |
| Flyio | servizio o API | external |  |  | Fly.io, where the app runs in one or more regions. |  | `[{"at": "fly.toml:1", "has": "app = \"epic-stack-template\""}, {"at": ".github/workflows/deploy.yml:226", "has": "flyctl deploy"}]` |  | fly.toml:1, .github/workflows/deploy.yml:226, other/Dockerfile:57 | flyio | provider | hosting of the app's machines, with their volume, private network and health checks | container image built and released with flyctl; its proxy forwards to the internal port and calls the check paths |
| Fly volume | filesystem | external |  | Flyio | The volume data mounted on /data in each machine: the internal storage of LiteFS and the cache of the resized images. |  | `[{"at": "fly.toml:14", "has": "destination = \"/data\""}]` |  | fly.toml:14, other/litefs.yml:9 |  |  |  |  |
| Optimized image cache | filesystem | external |  | Fly volume | The folder where openimg keeps the resized images: /data/images in production when the volume is writable, tests/fixtures/openimg otherwise. |  | `[{"at": "app/routes/resources/images.tsx:21", "has": "dir = '/data/images'"}]` |  | app/routes/resources/images.tsx:13, app/routes/resources/images.tsx:21 |  |  |  |  |
| LiteFS | database | external |  | Flyio, Fly volume | The distributed file system for SQLite that mounts the databases, elects a primary and starts the app. |  | `[{"at": "other/litefs.yml:5", "has": "dir: '${LITEFS_DIR}'"}, {"at": "other/Dockerfile:90", "has": "COPY --from=flyio/litefs:0.5.11"}]` |  | other/litefs.yml:2, other/Dockerfile:90, package.json:88 | litefs | provider | replication of the two SQLite files across the instances, and supervisor and proxy of the app inside the container | binary copied into the image and started as its command; FUSE mount and HTTP proxy configured in other/litefs.yml; its state read through litefs-js |
| Consul | servizio o API | external |  | Flyio | The Consul cluster Fly.io attaches to the app. |  | `[{"at": "other/litefs.yml:28", "has": "url: '${FLY_CONSUL_URL}'"}]` |  | other/litefs.yml:22, other/litefs.yml:28 | consul | provider | lease that decides which instance is the LiteFS primary | address taken from FLY_CONSUL_URL, used by LiteFS only |
| SQLite | database | external |  | LiteFS | The embedded database engine; there is no database server. |  | `[{"at": "prisma/schema.prisma:10", "has": "provider = \"sqlite\""}]` |  | prisma/schema.prisma:10, app/utils/cache.server.ts:3, other/Dockerfile:10 | sqlite | provider | database engine of the application data and of the cache | local files: one opened by Prisma from DATABASE_URL, one by node:sqlite from CACHE_DATABASE_PATH |
| Resend | servizio o API | external |  |  | The service that delivers the e-mails with the codes and the notices. |  | `[{"at": "app/utils/email.server.ts:55", "has": "https://api.resend.com/emails"}]` |  | app/utils/email.server.ts:55, app/utils/env.server.ts:14, .env.example:7 | resend | provider | outgoing e-mail | HTTPS POST to api.resend.com/emails with a bearer key, without an SDK |
| Sentry | servizio o API | external |  |  | The monitoring service the errors of the server and of the browser are sent to. |  | `[{"at": "server/utils/monitoring.ts:11", "has": "dsn: process.env.SENTRY_DSN"}]` |  | server/utils/monitoring.ts:10, app/utils/monitoring.client.tsx:4, vite.config.ts:73, react-router.config.ts:18 | sentry | provider | error, performance and session-replay monitoring | SDK initialised with the DSN in the server and in the browser, only in production; source maps uploaded at build when the auth token is given |
| GitHub OAuth | autenticazione | external |  |  | The identity provider a user can log in, sign up or connect an account with. |  | `[{"at": "app/utils/providers/github.server.ts:55", "has": "new GitHubStrategy("}]` |  | app/utils/providers/github.server.ts:55, app/utils/providers/github.server.ts:64, .env.example:15 | github.oauth | provider | sign-in with a GitHub account | OAuth 2 redirect and callback through remix-auth-github, then two calls for the profile and the verified e-mail with the access token |
| GitHub | servizio o API | external |  |  | The GitHub REST API, apart from the sign-in. |  | `[{"at": "app/utils/providers/github.server.ts:116", "has": "https://api.github.com/user/${providerId}"}]` |  | app/utils/providers/github.server.ts:116, remix.init/index.mjs:20 | github | provider | source of the login name of a connected account and of the template's current version | HTTPS GET to api.github.com, with a token for the account and without one for the commit |
| Tigris | servizio o API | external |  |  | The object storage of Fly.io where profile photos and note images live. |  | `[{"at": ".env.example:33", "has": "https://fly.storage.tigris.dev"}, {"at": "app/utils/storage.server.ts:88", "has": "${STORAGE_ENDPOINT}/${STORAGE_BUCKET}/${key}"}]` |  | app/utils/storage.server.ts:5, .env.example:33, app/utils/env.server.ts:28 | tigris | provider | object storage of the uploaded images | S3-compatible HTTP calls signed by hand with AWS Signature V4, to the endpoint and bucket of the environment |
| Pwned Passwords | servizio o API | external |  |  | The range API of Have I Been Pwned. |  | `[{"at": "app/utils/auth.server.ts:276", "has": "https://api.pwnedpasswords.com/range/${prefix}"}]` |  | app/utils/auth.server.ts:276 |  | provider | check of a new password against the passwords found in breaches | HTTPS GET of the range of a five-character SHA-1 prefix, with a one-second timeout; a failure lets the password pass |
| Github Actions | servizio o API | external |  |  | The runner of the project's workflow. |  | `[{"at": ".github/workflows/deploy.yml:20", "has": "runs-on: ubuntu-24.04"}]` |  | .github/workflows/deploy.yml:1 | github.actions | provider | continuous integration and deployment | one workflow started by pushes to main and dev and by pull requests |

## 4. Flows

### Login with username and password

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Login, Authentication, User, Password, Session, Verification, Session cookie |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login | submit of the login form |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Session | a session row is created |
| state change | Session cookie | the cookie en_session carries the session id and the browser is redirected |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Login | username, password and the remember choice | attiva | app/routes/_auth/login.tsx:114 | <Form method="POST" {...getFormProps(form)}> |
| 2 | Login | Authentication | username and password | chiama | app/routes/_auth/login.tsx:54 | await login(data) |
| 3 | User | Authentication | the user looked up by username | legge | app/utils/auth.server.ts:244 | prisma.user.findUnique({ |
| 4 | Password | Authentication | the stored hash, compared with bcrypt | legge | app/utils/auth.server.ts:246 | password: { select: { hash: true } } |
| 5 | Authentication | Session | a new session of the user with its expiry | scrive | app/utils/auth.server.ts:85 | prisma.session.create({ |
| 6 | Verification | Login | whether the user has two-factor authentication | legge | app/routes/_auth/login.server.ts:31 | prisma.verification.findUnique({ |
| 7 | Login | Session cookie | the session id, kept until the expiry when remember is set | scrive | app/routes/_auth/login.server.ts:65 | authSession.set(sessionKey, session.id) |

### Two-factor verification at login

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Login, Verification cookie, Verify code, Verification, Session, Session cookie |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login | a login by a user who has two-factor authentication |
| controllo dell'interfaccia | Verify code | submit of the code |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Session cookie | the session becomes the browser's session and the verification cookie is destroyed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Login | Verification cookie | the id of the session not yet verified and the remember choice | scrive | app/routes/_auth/login.server.ts:41 | verifySession.set(unverifiedSessionIdKey, session.id) |
| 2 | Login | Verify code | redirect to /verify with type 2fa and the user id as target | attiva | app/routes/_auth/login.server.ts:43 | getRedirectToUrl({ |
| 3 | Visitor | Verify code | the code of the authenticator app | attiva | app/routes/_auth/verify.tsx:100 | <Form method="POST" |
| 4 | Verification | Verify code | the two-factor secret of the user, to check the code | legge | app/routes/_auth/verify.server.ts:123 | prisma.verification.findUnique({ |
| 5 | Verify code | Login | the verified submission of type 2fa | chiama | app/routes/_auth/verify.server.ts:197 | handleLoginTwoFactorVerification( |
| 6 | Verification cookie | Login | the id of the unverified session and the remember choice | legge | app/routes/_auth/login.server.ts:102 | verifySession.get(unverifiedSessionIdKey) |
| 7 | Session | Login | the unverified session, whose user must be the target | legge | app/routes/_auth/login.server.ts:104 | prisma.session.findUnique({ |
| 8 | Login | Session cookie | the session id and the time of the verification | scrive | app/routes/_auth/login.server.ts:123 | authSession.set(sessionKey, unverifiedSessionId) |

### Sign-up with e-mail verification

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Sign up, User, Verify code, Verification, E-mail sending, Resend, Onboarding, Verification cookie, Authentication, Pwned Passwords, Password, Session, Session cookie |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign up | submit of the e-mail address |

**Effects**

| kind | node | what |
| --- | --- | --- |
| emitted event | Resend | the e-mail with the code is sent |
| state change | User | the account exists |
| state change | Session cookie | the new user is signed in |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Sign up | an e-mail address | attiva | app/routes/_auth/signup.tsx:149 | <Form method="POST" |
| 2 | User | Sign up | whether a user already has the e-mail | legge | app/routes/_auth/signup.tsx:44 | prisma.user.findUnique({ |
| 3 | Sign up | Verify code | a verification of type onboarding to prepare for the e-mail | chiama | app/routes/_auth/signup.tsx:66 | await prepareVerification({ |
| 4 | Verify code | Verification | secret, settings and expiry of the code, ten minutes | scrive | app/routes/_auth/verify.server.ts:102 | prisma.verification.upsert({ |
| 5 | Sign up | E-mail sending | the welcome e-mail with the code and the link | chiama | app/routes/_auth/signup.tsx:73 | await sendEmail({ |
| 6 | E-mail sending | Resend | the e-mail as JSON | chiama | app/utils/email.server.ts:55 | fetch('https://api.resend.com/emails' |
| 7 | Visitor | Verify code | the code received, typed or carried by the link | attiva | app/routes/_auth/verify.tsx:100 | <Form method="POST" |
| 8 | Verification | Verify code | the stored secret, to check the code | legge | app/routes/_auth/verify.server.ts:123 | prisma.verification.findUnique({ |
| 9 | Verify code | Verification | the used verification, deleted | scrive | app/routes/_auth/verify.server.ts:173 | prisma.verification.delete({ |
| 10 | Verify code | Onboarding | the verified e-mail address | chiama | app/routes/_auth/verify.server.ts:190 | handleOnboardingVerification( |
| 11 | Onboarding | Verification cookie | the onboarding e-mail | scrive | app/routes/_auth/onboarding/index.server.ts:13 | verifySession.set(onboardingEmailSessionKey |
| 12 | Visitor | Onboarding | username, name, password and the agreement to the terms | attiva | app/routes/_auth/onboarding/index.tsx:164 | method="POST" |
| 13 | Verification cookie | Onboarding | the onboarding e-mail, without which the page redirects to /signup | legge | app/routes/_auth/onboarding/index.tsx:49 | verifySession.get(onboardingEmailSessionKey) |
| 14 | User | Onboarding | whether a user already has the username | legge | app/routes/_auth/onboarding/index.tsx:68 | prisma.user.findUnique({ |
| 15 | Onboarding | Authentication | the password to check against the breaches | chiama | app/routes/_auth/onboarding/index.tsx:80 | await checkIsCommonPassword(data.password) |
| 16 | Onboarding | Authentication | the account to create | chiama | app/routes/_auth/onboarding/index.tsx:91 | await signup({ ...data, email }) |
| 17 | Authentication | Pwned Passwords | the first five characters of the SHA-1 of the password | chiama | app/utils/auth.server.ts:276 | https://api.pwnedpasswords.com/range/${prefix} |
| 18 | Authentication | User | the new user with the role user | scrive | app/utils/auth.server.ts:138 | roles: { connect: { name: 'user' } } |
| 19 | Authentication | Password | the hash of the password | scrive | app/utils/auth.server.ts:141 | hash: hashedPassword |
| 20 | Authentication | Session | the first session of the user | scrive | app/utils/auth.server.ts:130 | prisma.session.create({ |
| 21 | Onboarding | Session cookie | the session id | scrive | app/routes/_auth/onboarding/index.tsx:109 | authSession.set(sessionKey, session.id) |

### Login with GitHub

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Login, Provider sign-in routes, Authentication, GitHub provider, GitHub OAuth, Connection, User, User image, Session, Session cookie, Verification cookie, Return address cookie, Onboarding, Image storage, Tigris |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login | the Login with GitHub button (the same button is on Sign up) |
| rotta | Provider sign-in routes | GET /auth/github/callback, reached by the browser coming back from GitHub |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Session cookie | the person is signed in |
| state change | Connection | the GitHub account is linked to a user |
| state change | User | a new account, when the person had none |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Login | click on Login with GitHub | attiva | app/routes/_auth/login.tsx:186 | <ProviderConnectionForm |
| 2 | Login | Provider sign-in routes | POST /auth/github with the page to return to | chiama | app/utils/connections.tsx:37 | action={formAction} |
| 3 | Provider sign-in routes | Authentication | the request to authenticate with the named provider | chiama | app/routes/_auth/auth.$provider/index.ts:18 | authenticator.authenticate(providerName, request) |
| 4 | Authentication | GitHub provider | the strategy of the provider | usa | app/utils/auth.server.ts:23 | provider.getAuthStrategy() |
| 5 | GitHub provider | GitHub OAuth | client id, secret and redirect address of the OAuth application | chiama | app/utils/providers/github.server.ts:55 | new GitHubStrategy( |
| 6 | Provider sign-in routes | Return address cookie | the page to return to, when it is not the home page | scrive | app/routes/_auth/auth.$provider/index.ts:27 | getRedirectCookieHeader(redirectTo) |
| 7 | GitHub OAuth | Provider sign-in routes | the authorization code and the state, on the callback address | chiama | app/routes/_auth/auth.$provider/callback.ts:41 | .authenticate(providerName, request) |
| 8 | Return address cookie | Provider sign-in routes | the page to return to, passed on to the onboarding only | legge | app/routes/_auth/auth.$provider/callback.ts:37 | getRedirectCookieValue(request) |
| 9 | GitHub provider | GitHub OAuth | the access token, for the profile and the verified primary e-mail | chiama | app/utils/providers/github.server.ts:64 | fetch('https://api.github.com/user' |
| 10 | Connection | Provider sign-in routes | the connection of this GitHub account, if any | legge | app/routes/_auth/auth.$provider/callback.ts:70 | prisma.connection.findUnique({ |
| 11 | User | Provider sign-in routes | a user with the same e-mail | legge | app/routes/_auth/auth.$provider/callback.ts:131 | prisma.user.findUnique({ |
| 12 | Provider sign-in routes | Connection | a connection for the user found by e-mail | scrive | app/routes/_auth/auth.$provider/callback.ts:136 | prisma.connection.create({ |
| 13 | Provider sign-in routes | Session | a new session of the connected user | scrive | app/routes/_auth/auth.$provider/callback.ts:189 | prisma.session.create({ |
| 14 | Provider sign-in routes | Login | the new session, to put in the cookie or to verify with two factors | chiama | app/routes/_auth/auth.$provider/callback.ts:196 | return handleNewSession( |
| 15 | Login | Session cookie | the session id | scrive | app/routes/_auth/login.server.ts:65 | authSession.set(sessionKey, session.id) |
| 16 | Provider sign-in routes | Verification cookie | e-mail, provider id and prefilled profile of a new person | scrive | app/routes/_auth/auth.$provider/callback.ts:157 | verifySession.set(prefilledProfileKey |
| 17 | Provider sign-in routes | Onboarding | redirect to /onboarding/github | attiva | app/routes/_auth/auth.$provider/callback.ts:167 | `/onboarding/${providerName}` |
| 18 | Visitor | Onboarding | username, name and the agreement to the terms | attiva | app/routes/_auth/onboarding/$provider.tsx:194 | <Form |
| 19 | Verification cookie | Onboarding | the e-mail and the provider id, without which the page redirects to /signup | legge | app/routes/_auth/onboarding/$provider.tsx:60 | verifySession.get(onboardingEmailSessionKey) |
| 20 | User | Onboarding | whether a user already has the username | legge | app/routes/_auth/onboarding/$provider.tsx:106 | prisma.user.findUnique({ |
| 21 | Onboarding | Authentication | the account to create with its connection | chiama | app/routes/_auth/onboarding/$provider.tsx:119 | await signupWithConnection({ |
| 22 | Authentication | User | the new user with the role user | scrive | app/utils/auth.server.ts:168 | prisma.user.create({ |
| 23 | Authentication | Connection | the connection to the GitHub account | scrive | app/utils/auth.server.ts:174 | connections: { create: { providerId, providerName } } |
| 24 | Authentication | Image storage | the avatar downloaded from the provider | chiama | app/utils/auth.server.ts:186 | await uploadProfileImage(user.id, imageFile) |
| 25 | Image storage | Tigris | the image, with a signed PUT | chiama | app/utils/storage.server.ts:14 | await fetch(url, { |
| 26 | Authentication | User image | the object key of the avatar | scrive | app/utils/auth.server.ts:184 | image: { |
| 27 | Authentication | Session | the first session of the new user | scrive | app/utils/auth.server.ts:194 | prisma.session.create({ |
| 28 | Onboarding | Session cookie | the session id | scrive | app/routes/_auth/onboarding/$provider.tsx:142 | authSession.set(sessionKey, session.id) |

### Login with a passkey

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale, hardware |
| nodes | Visitor, Login, Passkey routes, Passkey challenge cookie, Passkey authenticator, Passkey, Session, Verification, Session cookie |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login | the passkey button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Session cookie | the person is signed in and the page navigates to the returned location |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Login | click on Login with a passkey | attiva | app/routes/_auth/login.tsx:280 | <form action={handlePasskeyLogin}> |
| 2 | Login | Passkey routes | request of the authentication options | chiama | app/routes/_auth/login.tsx:242 | fetch('/webauthn/authentication') |
| 3 | Passkey routes | Passkey challenge cookie | the challenge of the options | scrive | app/routes/_auth/webauthn/authentication.ts:22 | passkeyCookie.serialize({ |
| 4 | Login | Passkey authenticator | the challenge to sign | chiama | app/routes/_auth/login.tsx:247 | startAuthentication({ optionsJSON: options }) |
| 5 | Login | Passkey routes | the signed response, the remember choice and the page to return to | chiama | app/routes/_auth/login.tsx:251 | fetch('/webauthn/authentication', { |
| 6 | Passkey challenge cookie | Passkey routes | the expected challenge | legge | app/routes/_auth/webauthn/authentication.ts:31 | passkeyCookie.parse(cookieHeader) |
| 7 | Passkey | Passkey routes | the public key and the counter of the credential | legge | app/routes/_auth/webauthn/authentication.ts:45 | prisma.passkey.findUnique({ |
| 8 | Passkey routes | Passkey | the new counter | scrive | app/routes/_auth/webauthn/authentication.ts:72 | prisma.passkey.update({ |
| 9 | Passkey routes | Session | a new session of the passkey's user | scrive | app/routes/_auth/webauthn/authentication.ts:77 | prisma.session.create({ |
| 10 | Passkey routes | Login | the new session, to put in the cookie or to verify with two factors | chiama | app/routes/_auth/webauthn/authentication.ts:85 | await handleNewSession( |
| 11 | Verification | Login | whether the user has two-factor authentication | legge | app/routes/_auth/login.server.ts:31 | prisma.verification.findUnique({ |
| 12 | Login | Session cookie | the session id | scrive | app/routes/_auth/login.server.ts:65 | authSession.set(sessionKey, session.id) |

### Passkey registration

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale, hardware |
| nodes | Signed-in user, Passkeys, Passkey routes, User, Passkey challenge cookie, Passkey authenticator, Passkey |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Passkeys | the Register new passkey button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Passkey | the passkey is stored and the list is reloaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Passkeys | click on Register new passkey | attiva | app/routes/settings/profile/passkeys.tsx:130 | <form action={handlePasskeyRegistration}> |
| 2 | Passkeys | Passkey routes | request of the registration options | chiama | app/routes/settings/profile/passkeys.tsx:101 | fetch('/webauthn/registration') |
| 3 | User | Passkey routes | username, name and e-mail for the credential | legge | app/routes/_auth/webauthn/registration.ts:22 | prisma.user.findUniqueOrThrow({ |
| 4 | Passkey | Passkey routes | the passkeys the user already has, to exclude them | legge | app/routes/_auth/webauthn/registration.ts:18 | prisma.passkey.findMany({ |
| 5 | Passkey routes | Passkey challenge cookie | the challenge and the WebAuthn user id | scrive | app/routes/_auth/webauthn/registration.ts:46 | await passkeyCookie.serialize( |
| 6 | Passkeys | Passkey authenticator | the options of the new credential | chiama | app/routes/settings/profile/passkeys.tsx:105 | await startRegistration({ |
| 7 | Passkeys | Passkey routes | the response of the authenticator | chiama | app/routes/settings/profile/passkeys.tsx:109 | fetch('/webauthn/registration', { |
| 8 | Passkey challenge cookie | Passkey routes | the expected challenge and the WebAuthn user id | legge | app/routes/_auth/webauthn/registration.ts:70 | await passkeyCookie.parse( |
| 9 | Passkey routes | Passkey | the verified credential | scrive | app/routes/_auth/webauthn/registration.ts:109 | prisma.passkey.create({ |

### Passkey deletion

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Signed-in user, Passkeys, Passkey |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Passkeys | the Delete button of a passkey |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Passkey | the passkey is deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Passkeys | click on Delete beside a passkey | attiva | app/routes/settings/profile/passkeys.tsx:168 | <Form method="POST"> |
| 2 | Passkeys | Passkey | the passkey of the user to remove | scrive | app/routes/settings/profile/passkeys.tsx:44 | prisma.passkey.delete({ |

### Password reset

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Forgot Password, User, Verify code, Verification, E-mail sending, Resend, Password Reset, Verification cookie, Authentication, Pwned Passwords, Password, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Forgot Password | the Recover password button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Password | the password is replaced |
| state change | Session | whoever used the old password is signed out |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Forgot Password | a username or an e-mail | attiva | app/routes/_auth/forgot-password.tsx:143 | <forgotPassword.Form method="POST" |
| 2 | User | Forgot Password | the user with that username or e-mail | legge | app/routes/_auth/forgot-password.tsx:31 | prisma.user.findFirst({ |
| 3 | Forgot Password | Verify code | a verification of type reset-password to prepare | chiama | app/routes/_auth/forgot-password.tsx:64 | await prepareVerification({ |
| 4 | Verify code | Verification | secret, settings and expiry of the code | scrive | app/routes/_auth/verify.server.ts:102 | prisma.verification.upsert({ |
| 5 | Forgot Password | E-mail sending | the reset e-mail with the code and the link | chiama | app/routes/_auth/forgot-password.tsx:71 | await sendEmail({ |
| 6 | E-mail sending | Resend | the e-mail as JSON | chiama | app/utils/email.server.ts:55 | fetch('https://api.resend.com/emails' |
| 7 | Visitor | Verify code | the code received | attiva | app/routes/_auth/verify.tsx:100 | <Form method="POST" |
| 8 | Verification | Verify code | the stored secret, to check the code | legge | app/routes/_auth/verify.server.ts:123 | prisma.verification.findUnique({ |
| 9 | Verify code | Verification | the used verification, deleted | scrive | app/routes/_auth/verify.server.ts:173 | prisma.verification.delete({ |
| 10 | Verify code | Password Reset | the verified username or e-mail | chiama | app/routes/_auth/verify.server.ts:186 | handleResetPasswordVerification( |
| 11 | User | Password Reset | the username of the verified target | legge | app/routes/_auth/reset-password.server.ts:14 | prisma.user.findFirst({ |
| 12 | Password Reset | Verification cookie | the username whose password may be reset | scrive | app/routes/_auth/reset-password.server.ts:28 | verifySession.set(resetPasswordUsernameSessionKey |
| 13 | Visitor | Password Reset | the new password, twice | attiva | app/routes/_auth/reset-password.tsx:108 | <Form method="POST" |
| 14 | Verification cookie | Password Reset | the username whose password may be reset | legge | app/routes/_auth/reset-password.tsx:31 | verifySession.get( |
| 15 | Password Reset | Authentication | the new password, to check against the breaches | chiama | app/routes/_auth/reset-password.tsx:50 | await checkIsCommonPassword(password) |
| 16 | Password Reset | Authentication | the username and the new password | chiama | app/routes/_auth/reset-password.tsx:69 | await resetUserPassword({ |
| 17 | Authentication | Pwned Passwords | the first five characters of the SHA-1 of the password | chiama | app/utils/auth.server.ts:276 | https://api.pwnedpasswords.com/range/${prefix} |
| 18 | Authentication | Password | the new hash | scrive | app/utils/auth.server.ts:108 | hash: hashedPassword |
| 19 | Authentication | Session | every session of the user, deleted | scrive | app/utils/auth.server.ts:112 | sessions: { deleteMany: {} } |

### Two-factor authentication setup

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Signed-in user, Two-factor authentication, Verification, Verify code |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Two-factor authentication | the Enable 2FA button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Verification | the user has a lasting two-factor secret |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Two-factor authentication | click on Enable 2FA | attiva | app/routes/settings/profile/two-factor/index.tsx:75 | <enable2FAFetcher.Form method="POST"> |
| 2 | Two-factor authentication | Verification | a new secret of type 2fa-verify for the user | scrive | app/routes/settings/profile/two-factor/index.tsx:33 | prisma.verification.upsert({ |
| 3 | Verification | Two-factor authentication | the secret, shown as a QR code and as a URI | legge | app/routes/settings/profile/two-factor/verify.tsx:40 | prisma.verification.findUnique({ |
| 4 | Signed-in user | Two-factor authentication | the first code of the authenticator app | attiva | app/routes/settings/profile/two-factor/verify.tsx:168 | <Form method="POST" |
| 5 | Two-factor authentication | Verify code | the code to check against the secret | chiama | app/routes/settings/profile/two-factor/verify.tsx:77 | await isCodeValid({ |
| 6 | Verification | Verify code | the stored secret, to check the code | legge | app/routes/_auth/verify.server.ts:123 | prisma.verification.findUnique({ |
| 7 | Two-factor authentication | Verification | the type changed from 2fa-verify to 2fa | scrive | app/routes/settings/profile/two-factor/verify.tsx:109 | prisma.verification.update({ |

### Two-factor authentication removal

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Signed-in user, Two-factor authentication, Verify code, Verification |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Two-factor authentication | the Disable 2FA button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Verification | the user no longer has two-factor authentication |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Two-factor authentication | click on Disable 2FA, twice | attiva | app/routes/settings/profile/two-factor/disable.tsx:42 | <disable2FAFetcher.Form method="POST"> |
| 2 | Two-factor authentication | Verify code | the check that the user verified in the last two hours | chiama | app/routes/settings/profile/two-factor/disable.tsx:25 | await requireRecentVerification(request) |
| 3 | Two-factor authentication | Verification | the two-factor secret of the user, deleted | scrive | app/routes/settings/profile/two-factor/disable.tsx:27 | prisma.verification.delete({ |

### Logout

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Signed-in user, App layout, Logout route, Authentication, Session, Session cookie |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | App layout | the Logout button of the user menu (the same form is on one's own profile page) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Session | the session is deleted |
| state change | Session cookie | the browser is signed out and redirected to / |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | App layout | click on Logout in the user menu | attiva | app/components/user-dropdown.tsx:64 | Logout |
| 2 | App layout | Logout route | POST /logout | chiama | app/components/user-dropdown.tsx:60 | <Form action="/logout" method="POST" |
| 3 | Logout route | Authentication | the request | chiama | app/routes/_auth/logout.tsx:10 | return logout({ request }) |
| 4 | Authentication | Session | the session of the cookie, deleted | scrive | app/utils/auth.server.ts:224 | prisma.session.deleteMany({ where: { id: sessionId } }) |
| 5 | Authentication | Session cookie | the cookie, destroyed | scrive | app/utils/auth.server.ts:229 | authSessionStorage.destroySession(authSession) |

### Recognition of the signed-in user

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | App layout, Authentication, Session cookie, Session, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | App layout | the root loader, at every document request and revalidation |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | App layout | the user menu, or the Log In button |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | App layout | Authentication | the request with its cookies | chiama | app/root.tsx:73 | getUserId(request) |
| 2 | Session cookie | Authentication | the session id | legge | app/utils/auth.server.ts:30 | authSessionStorage.getSession( |
| 3 | Session | Authentication | the session that has not expired, with its user id | legge | app/utils/auth.server.ts:35 | prisma.session.findUnique({ |
| 4 | User | App layout | name, username, image, roles and permissions of the user | legge | app/root.tsx:82 | prisma.user.findUnique({ |

### Role and permission check

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | Note page, Cache Admin, Permissions, Authentication, User, Role, Permission |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Note page | the action that deletes a note |
| rotta | Cache Admin | every loader and action of the cache administration |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Permissions | the user id, or a 403 response |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Note page | Permissions | the permission delete:note:own or delete:note:any | chiama | app/routes/users/$username/notes/$noteId.tsx:78 | await requireUserWithPermission( |
| 2 | Cache Admin | Permissions | the role admin | chiama | app/routes/admin/cache/index.tsx:35 | await requireUserWithRole(request, 'admin') |
| 3 | Permissions | Authentication | the request, to know the user | chiama | app/utils/permissions.server.ts:10 | await requireUserId(request) |
| 4 | User | Permissions | the user, if a role of theirs gives the permission | legge | app/utils/permissions.server.ts:12 | prisma.user.findFirst({ |
| 5 | Role | Permissions | the roles of the user | legge | app/utils/permissions.server.ts:16 | roles: { |
| 6 | Permission | Permissions | action, entity and access of the roles' permissions | legge | app/utils/permissions.server.ts:18 | permissions: { |

### Note creation and editing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, Note editor, Authentication, Image storage, Tigris, Note, Note image, Note page |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Note editor | the Submit button of the note form, at /notes/new or /notes/:noteId/edit |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Note | the note is saved |
| state change | Tigris | the new images are stored |
| shown value | Note page | the saved note is shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Note editor | title, content and images with their alternative text | attiva | app/routes/users/$username/notes/+shared/note-editor.tsx:81 | method="POST" |
| 2 | Note editor | Authentication | the request, to know the user | chiama | app/routes/users/$username/notes/+shared/note-editor.server.tsx:28 | await requireUserId(request) |
| 3 | Note | Note editor | the note being edited, which must belong to the user | legge | app/routes/users/$username/notes/+shared/note-editor.server.tsx:38 | prisma.note.findUnique({ |
| 4 | Note editor | Image storage | each new image file | chiama | app/routes/users/$username/notes/+shared/note-editor.server.tsx:76 | await uploadNoteImage(userId, noteId, image.file) |
| 5 | Image storage | Tigris | the image, with a signed PUT | chiama | app/utils/storage.server.ts:14 | await fetch(url, { |
| 6 | Note editor | Note | the note, created or updated | scrive | app/routes/users/$username/notes/+shared/note-editor.server.tsx:100 | prisma.note.upsert({ |
| 7 | Note editor | Note image | the images added, changed and removed | scrive | app/routes/users/$username/notes/+shared/note-editor.server.tsx:108 | images: { create: newImages } |
| 8 | Note editor | Note page | redirect to the saved note | attiva | app/routes/users/$username/notes/+shared/note-editor.server.tsx:129 | /notes/${updatedNote.id} |

### Note deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, Note page, Note, Permissions, Notes list |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Note page | the Delete button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Note | the note is deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Note page | click on Delete | attiva | app/routes/users/$username/notes/$noteId.tsx:186 | <Form method="POST" {...getFormProps(form)}> |
| 2 | Note | Note page | the note with its owner | legge | app/routes/users/$username/notes/$noteId.tsx:71 | prisma.note.findFirst({ |
| 3 | Note page | Permissions | the permission to delete one's own note or any note | chiama | app/routes/users/$username/notes/$noteId.tsx:78 | await requireUserWithPermission( |
| 4 | Note page | Note | the note, deleted with its images | scrive | app/routes/users/$username/notes/$noteId.tsx:83 | prisma.note.delete({ where: { id: note.id } }) |
| 5 | Note page | Notes list | redirect with a toast | attiva | app/routes/users/$username/notes/$noteId.tsx:85 | redirectWithToast(`/users/${note.owner.username}/notes` |

### Note reading

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Notes list, User, Note, Note page, Note image, Image route |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Notes list | GET /users/:username/notes |
| rotta | Note page | GET /users/:username/notes/:noteId |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Note page | the note with its images |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Notes list | the owner of the notes, by username | legge | app/routes/users/$username/notes/_layout.tsx:12 | prisma.user.findFirst({ |
| 2 | Note | Notes list | id and title of the owner's notes | legge | app/routes/users/$username/notes/_layout.tsx:18 | notes: { select: { id: true, title: true } } |
| 3 | Visitor | Notes list | click on a title | attiva | app/routes/users/$username/notes/_layout.tsx:69 | <NavLink |
| 4 | Notes list | Note page | navigation to the note | attiva | app/routes/users/$username/notes/_layout.tsx:70 | to={note.id} |
| 5 | Note | Note page | title, content and time of the last change | legge | app/routes/users/$username/notes/$noteId.tsx:25 | prisma.note.findUnique({ |
| 6 | Note image | Note page | alternative text and object key of the images | legge | app/routes/users/$username/notes/$noteId.tsx:33 | images: { |
| 7 | Note page | Image route | the address of each image, by object key | chiama | app/routes/users/$username/notes/$noteId.tsx:130 | src={getNoteImgSrc(image.objectKey)} |

### User search

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, App layout, Users, User, User image, Note, User profile |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | App layout | the search bar in the header (the Users page has the same bar, submitted while typing) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Users | the list of the users found |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | App layout | the text typed in the search bar | attiva | app/components/search-bar.tsx:43 | name="search" |
| 2 | App layout | Users | GET /users with the search text | chiama | app/components/search-bar.tsx:33 | action="/users" |
| 3 | User | Users | the users whose username or name contains the text, at most fifty | legge | app/routes/users/index.tsx:18 | prisma.$queryRawTyped(searchUsers(like)) |
| 4 | User image | Users | the object key of each photo | legge | prisma/sql/searchUsers.sql:9 | LEFT JOIN "UserImage" |
| 5 | Note | Users | the time of each user's latest note, for the order | legge | prisma/sql/searchUsers.sql:15 | WHERE "Note".ownerId = "User".id |
| 6 | Users | User profile | link to a found user | attiva | app/routes/users/index.tsx:46 | to={user.username} |

### Display of a user profile

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, User profile, User, User image, Notes list |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | User profile | GET /users/:username |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | User profile | the profile, or a 404 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | User profile | name, username and date of creation, by username | legge | app/routes/users/$username/index.tsx:19 | prisma.user.findFirst({ |
| 2 | User image | User profile | the object key of the photo | legge | app/routes/users/$username/index.tsx:25 | image: { select: { id: true, objectKey: true } } |
| 3 | Visitor | User profile | click on the notes button | attiva | app/routes/users/$username/index.tsx:97 | <Link to="notes" |
| 4 | User profile | Notes list | navigation to the user's notes | attiva | app/routes/users/$username/index.tsx:97 | to="notes" |

### Publication of the sitemap and robots.txt

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Browser, SEO routes, Request middleware |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | SEO routes | GET /sitemap.xml and GET /robots.txt, asked by a crawler |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | SEO routes | the sitemap of the routes that do not exclude themselves, and a robots.txt that points to it |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | SEO routes | GET /robots.txt, which names the sitemap, and GET /sitemap.xml | chiama | app/routes/_seo/robots[.]txt.ts:7 | /sitemap.xml |
| 2 | Request middleware | SEO routes | the server build with its routes, in the load context of every request | trasferisce | server/app.ts:20 | serverBuild: await import('virtual:react-router/server-build') |

### Profile update

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Signed-in user, Edit Profile, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Edit Profile | the Save changes button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | name and username are changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Edit Profile | username and name | attiva | app/routes/settings/profile/index.tsx:243 | <fetcher.Form method="POST" {...getFormProps(form)}> |
| 2 | User | Edit Profile | whether another user has the username | legge | app/routes/settings/profile/index.tsx:186 | prisma.user.findUnique({ |
| 3 | Edit Profile | User | the new name and username | scrive | app/routes/settings/profile/index.tsx:208 | prisma.user.update({ |

### Profile photo change

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Signed-in user, Profile photo, Image storage, Tigris, User image, Edit Profile |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Profile photo | the Save Photo and the Delete buttons |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User image | the photo is replaced or removed |
| state change | Tigris | the new image is stored; the old object is not deleted there |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Profile photo | an image file, or the request to delete the photo | attiva | app/routes/settings/profile/photo.tsx:136 | method="POST" |
| 2 | Profile photo | Image storage | the image file | chiama | app/routes/settings/profile/photo.tsx:77 | await uploadProfileImage(userId, data.photoFile) |
| 3 | Image storage | Tigris | the image, with a signed PUT | chiama | app/utils/storage.server.ts:14 | await fetch(url, { |
| 4 | Profile photo | User image | the old photo removed and the new object key written, in one transaction | scrive | app/routes/settings/profile/photo.tsx:99 | $prisma.userImage.deleteMany({ where: { userId } }) |
| 5 | Profile photo | Edit Profile | redirect to the settings | attiva | app/routes/settings/profile/photo.tsx:106 | return redirect('/settings/profile') |

### E-mail address change

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Signed-in user, Change Email, User, Verify code, Verification, E-mail sending, Resend, Verification cookie, Edit Profile |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Change Email | the Send Confirmation button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | the e-mail address is changed |
| emitted event | Resend | a confirmation to the new address and a notice to the old one |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Change Email | the new e-mail address | attiva | app/routes/settings/profile/change-email.tsx:125 | <Form method="POST" {...getFormProps(form)}> |
| 2 | User | Change Email | whether the address is already in use | legge | app/routes/settings/profile/change-email.tsx:53 | prisma.user.findUnique({ |
| 3 | Change Email | Verify code | a verification of type change-email to prepare for the user | chiama | app/routes/settings/profile/change-email.tsx:73 | await prepareVerification({ |
| 4 | Verify code | Verification | secret, settings and expiry of the code | scrive | app/routes/_auth/verify.server.ts:102 | prisma.verification.upsert({ |
| 5 | Change Email | E-mail sending | the confirmation e-mail to the new address | chiama | app/routes/settings/profile/change-email.tsx:80 | await sendEmail({ |
| 6 | E-mail sending | Resend | the e-mail as JSON | chiama | app/utils/email.server.ts:55 | fetch('https://api.resend.com/emails' |
| 7 | Change Email | Verification cookie | the new e-mail address | scrive | app/routes/settings/profile/change-email.tsx:88 | verifySession.set(newEmailAddressSessionKey |
| 8 | Signed-in user | Verify code | the code received at the new address | attiva | app/routes/_auth/verify.tsx:100 | <Form method="POST" |
| 9 | Verification | Verify code | the stored secret, to check the code | legge | app/routes/_auth/verify.server.ts:123 | prisma.verification.findUnique({ |
| 10 | Verify code | Verification | the used verification, deleted | scrive | app/routes/_auth/verify.server.ts:173 | prisma.verification.delete({ |
| 11 | Verify code | Change Email | the verified submission of type change-email | chiama | app/routes/_auth/verify.server.ts:194 | handleChangeEmailVerification( |
| 12 | Verification cookie | Change Email | the new e-mail address, kept on the device that asked for the change | legge | app/routes/settings/profile/change-email.server.tsx:27 | verifySession.get(newEmailAddressSessionKey) |
| 13 | User | Change Email | the old e-mail address, for the notice | legge | app/routes/settings/profile/change-email.server.tsx:40 | prisma.user.findFirstOrThrow({ |
| 14 | Change Email | User | the new e-mail address | scrive | app/routes/settings/profile/change-email.server.tsx:44 | prisma.user.update({ |
| 15 | Change Email | E-mail sending | a notice of the change to the old address | chiama | app/routes/settings/profile/change-email.server.tsx:50 | void sendEmail({ |
| 16 | Change Email | Edit Profile | redirect with a toast | attiva | app/routes/settings/profile/change-email.server.tsx:57 | '/settings/profile' |

### Password change

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Signed-in user, Change Password, Authentication, Pwned Passwords, Password, Edit Profile |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Change Password | the Change Password button, or Create Password at /settings/profile/password/create |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Password | the password is changed or created |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Change Password | the current password and the new one, twice | attiva | app/routes/settings/profile/password.tsx:141 | <Form method="POST" |
| 2 | Change Password | Authentication | the current password to verify | chiama | app/routes/settings/profile/password.tsx:69 | await verifyUserPassword({ id: userId }, currentPassword) |
| 3 | Password | Authentication | the stored hash | legge | app/utils/auth.server.ts:246 | password: { select: { hash: true } } |
| 4 | Change Password | Authentication | the new password, to check against the breaches | chiama | app/routes/settings/profile/password.tsx:77 | await checkIsCommonPassword(newPassword) |
| 5 | Authentication | Pwned Passwords | the first five characters of the SHA-1 of the password | chiama | app/utils/auth.server.ts:276 | https://api.pwnedpasswords.com/range/${prefix} |
| 6 | Change Password | Password | the new hash | scrive | app/routes/settings/profile/password.tsx:108 | hash: await getPasswordHash(newPassword) |
| 7 | Change Password | Password | a first hash, for an account that had no password | scrive | app/routes/settings/profile/password_.create.tsx:79 | hash: await getPasswordHash(password) |
| 8 | Change Password | Edit Profile | redirect with a toast | attiva | app/routes/settings/profile/password.tsx:115 | `/settings/profile` |

### Download of the user's data

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Signed-in user, Edit Profile, User data download route, User, User image, Note, Note image, Session, Role |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Edit Profile | the Download your data link |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | User data download route | a JSON file with the user's data and the addresses of the images |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Edit Profile | click on Download your data | attiva | app/routes/settings/profile/index.tsx:172 | Download your data |
| 2 | Edit Profile | User data download route | GET /resources/download-user-data as a document | chiama | app/routes/settings/profile/index.tsx:170 | to="/resources/download-user-data" |
| 3 | User | User data download route | every field of the user, without the password | legge | app/routes/resources/download-user-data.tsx:8 | prisma.user.findUniqueOrThrow({ |
| 4 | User image | User data download route | the photo, as dates and object key | legge | app/routes/resources/download-user-data.tsx:16 | image: { |
| 5 | Note | User data download route | every note of the user | legge | app/routes/resources/download-user-data.tsx:24 | notes: { |
| 6 | Note image | User data download route | the images of the notes, as dates and object key | legge | app/routes/resources/download-user-data.tsx:26 | images: { |
| 7 | Session | User data download route | the sessions of the user | legge | app/routes/resources/download-user-data.tsx:37 | sessions: true |
| 8 | Role | User data download route | the roles of the user | legge | app/routes/resources/download-user-data.tsx:38 | roles: true |

### Account deletion

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Signed-in user, Edit Profile, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Edit Profile | the Delete all your data button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | the account and its notes, images, sessions, connections and passkeys are deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Edit Profile | click on Delete all your data, twice | attiva | app/routes/settings/profile/index.tsx:354 | <fetcher.Form method="POST"> |
| 2 | Edit Profile | User | the user, deleted with everything that cascades from it | scrive | app/routes/settings/profile/index.tsx:340 | prisma.user.delete({ where: { id: userId } }) |

### Sign-out of the other sessions

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Signed-in user, Edit Profile, Session cookie, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Edit Profile | the button that signs out of the other sessions |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Session | only the current session remains |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Edit Profile | click on Sign out of the other sessions, twice | attiva | app/routes/settings/profile/index.tsx:311 | <fetcher.Form method="POST"> |
| 2 | Session cookie | Edit Profile | the id of the current session | legge | app/routes/settings/profile/index.tsx:282 | authSessionStorage.getSession( |
| 3 | Edit Profile | Session | every other session of the user, deleted | scrive | app/routes/settings/profile/index.tsx:290 | prisma.session.deleteMany({ |

### Theme choice

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Visitor, Theme switch, Theme cookie, App layout |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Theme switch | the theme button in the footer |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Theme cookie | the choice is kept for a year |
| shown value | App layout | the page takes the theme |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Theme switch | click on the theme button | attiva | app/routes/resources/theme-switch.tsx:78 | <fetcher.Form |
| 2 | Theme switch | Theme cookie | light or dark, or the removal for the system theme | scrive | app/routes/resources/theme-switch.tsx:33 | headers: { 'set-cookie': setTheme(theme) } |
| 3 | Theme cookie | App layout | the chosen theme | legge | app/root.tsx:119 | theme: getTheme(request) |

### Connection of a GitHub account

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Signed-in user, Connections, Provider sign-in routes, Authentication, GitHub provider, GitHub OAuth, Connection |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Connections | the Connect with GitHub button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Connection | the GitHub account is connected, unless it already is |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Connections | click on Connect with GitHub | attiva | app/routes/settings/profile/connections.tsx:138 | <ProviderConnectionForm |
| 2 | Connections | Provider sign-in routes | POST /auth/github | chiama | app/utils/connections.tsx:37 | action={formAction} |
| 3 | Provider sign-in routes | Authentication | the request to authenticate with the provider | chiama | app/routes/_auth/auth.$provider/index.ts:18 | authenticator.authenticate(providerName, request) |
| 4 | Authentication | GitHub provider | the strategy of the provider | usa | app/utils/auth.server.ts:23 | provider.getAuthStrategy() |
| 5 | GitHub provider | GitHub OAuth | client id, secret and redirect address of the OAuth application | chiama | app/utils/providers/github.server.ts:55 | new GitHubStrategy( |
| 6 | GitHub OAuth | Provider sign-in routes | the authorization code and the state, on the callback address | chiama | app/routes/_auth/auth.$provider/callback.ts:41 | .authenticate(providerName, request) |
| 7 | GitHub provider | GitHub OAuth | the access token, for the profile and the verified primary e-mail | chiama | app/utils/providers/github.server.ts:64 | fetch('https://api.github.com/user' |
| 8 | Connection | Provider sign-in routes | the connection of this GitHub account, if any | legge | app/routes/_auth/auth.$provider/callback.ts:70 | prisma.connection.findUnique({ |
| 9 | Provider sign-in routes | Connection | a connection between the signed-in user and the GitHub account | scrive | app/routes/_auth/auth.$provider/callback.ts:106 | prisma.connection.create({ |
| 10 | Provider sign-in routes | Connections | redirect with a toast | attiva | app/routes/_auth/auth.$provider/callback.ts:114 | '/settings/profile/connections' |

### Display of the connected accounts

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Connections, Connection, GitHub provider, Cache entry, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Connections | GET /settings/profile/connections |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Connections | each connection with the login name and the link to the account |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Connection | Connections | the connections of the user | legge | app/routes/settings/profile/connections.tsx:51 | prisma.connection.findMany({ |
| 2 | Connections | GitHub provider | the provider id of each connection | chiama | app/routes/settings/profile/connections.tsx:66 | await resolveConnectionData( |
| 3 | GitHub provider | Cache entry | the account data under connection-data:github:<id>, fresh for a minute and stale for a week | usa | app/utils/providers/github.server.ts:109 | key: `connection-data:github:${providerId}` |
| 4 | GitHub provider | GitHub | the user of that id, asked with the token of the environment | chiama | app/utils/providers/github.server.ts:116 | https://api.github.com/user/${providerId} |

### Disconnection of a provider account

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Signed-in user, Connections, User, Connection |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Connections | the Disconnect this account button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Connection | the connection is removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Connections | click on the cross of a connection | attiva | app/routes/settings/profile/connections.tsx:175 | <deleteFetcher.Form method="POST"> |
| 2 | User | Connections | whether the user has a password or another connection | legge | app/routes/settings/profile/connections.tsx:35 | prisma.user.findUnique({ |
| 3 | Connections | Connection | the connection, deleted | scrive | app/routes/settings/profile/connections.tsx:103 | prisma.connection.delete({ |

### Delivery of an optimized image

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | Browser, Image route, Image storage, Tigris, Optimized image cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Image route | GET /resources/images, asked by every image of the pages |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Image route | the image, cacheable for a year |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Image route | GET /resources/images with an object key or a source, a size and a format | chiama | app/root.tsx:199 | optimizerEndpoint="/resources/images" |
| 2 | Image route | Image storage | the object key, for a signed GET request | chiama | app/routes/resources/images.tsx:47 | getSignedGetRequestInfo(objectKey) |
| 3 | Image route | Tigris | the signed GET of the original image, made by openimg | chiama | app/routes/resources/images.tsx:49 | type: 'fetch' |
| 4 | Image route | Optimized image cache | the resized image, kept and read again | scrive | app/routes/resources/images.tsx:43 | cacheFolder: await getCacheDir() |

### Delivery of a transactional e-mail

| field | value |
| --- | --- |
| area | comunicazioni |
| types | tecnico |
| nodes | Sign up, Forgot Password, Change Email, E-mail sending, Resend |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Sign up | the action of the sign-up |
| rotta | Forgot Password | the action of the password recovery |
| rotta | Change Email | the action of the e-mail change and its verification |

**Effects**

| kind | node | what |
| --- | --- | --- |
| emitted event | Resend | the e-mail is accepted for delivery; without a key and without mocks it is only written to the log |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Sign up | E-mail sending | the welcome e-mail with the onboarding code | chiama | app/routes/_auth/signup.tsx:73 | await sendEmail({ |
| 2 | Forgot Password | E-mail sending | the password reset e-mail with its code | chiama | app/routes/_auth/forgot-password.tsx:71 | await sendEmail({ |
| 3 | Change Email | E-mail sending | the confirmation to the new address and the notice to the old one | chiama | app/routes/settings/profile/change-email.tsx:80 | await sendEmail({ |
| 4 | E-mail sending | Resend | sender, recipient, subject and the rendered HTML and text | chiama | app/utils/email.server.ts:55 | fetch('https://api.resend.com/emails' |

### Inspection and deletion of cache entries

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Cache Admin, Permissions, LiteFS client, Cache entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Cache Admin | the search form and the Delete button of a key |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Cache Admin | the keys found and, on a key's link, its value |
| state change | Cache entry | the entry is deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Cache Admin | a search text, a limit and an instance | attiva | app/routes/admin/cache/index.tsx:103 | <Form |
| 2 | Cache Admin | Permissions | the role admin | chiama | app/routes/admin/cache/index.tsx:35 | await requireUserWithRole(request, 'admin') |
| 3 | Cache Admin | LiteFS client | the instance that must answer, with a replay if it is another | chiama | app/routes/admin/cache/index.tsx:48 | await ensureInstance(instance) |
| 4 | Cache entry | Cache Admin | the keys of the SQLite cache and of the memory cache | legge | app/routes/admin/cache/index.tsx:54 | await getAllCacheKeys(limit) |
| 5 | Administrator | Cache Admin | click on Delete beside a key, twice | attiva | app/routes/admin/cache/index.tsx:211 | <fetcher.Form method="POST"> |
| 6 | Cache Admin | Cache entry | the entry of that key, deleted | scrive | app/routes/admin/cache/index.tsx:74 | await cache.delete(key) |

### Health check

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Flyio, Health check route, Database, Web server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Health check route | the HTTP check of the Fly.io service |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Health check route | OK, or ERROR with status 500 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Flyio | Health check route | GET /resources/healthcheck every ten seconds | chiama | fly.toml:50 | path = "/resources/healthcheck" |
| 2 | Database | Health check route | the query SELECT 1 | legge | app/routes/resources/healthcheck.tsx:15 | prisma.$queryRaw`SELECT 1` |
| 3 | Health check route | Web server | a HEAD request to the host of the request | chiama | app/routes/resources/healthcheck.tsx:16 | fetch(`${new URL(request.url).protocol}${host}` |

### Cache write through the primary instance

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | GitHub provider, Cache database, LiteFS client, Cache update route, Web server, Cache entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Cache database | a set or a delete on the SQLite cache |
| rotta | Cache update route | POST /admin/cache/sqlite, from another instance |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Cache entry | the entry is written on the primary and replicated to the others |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub provider | Cache database | a value to cache under a key | chiama | app/utils/providers/github.server.ts:108 | await cachified({ |
| 2 | Cache database | LiteFS client | whether this instance is the primary | chiama | app/utils/cache.server.ts:159 | await getInstanceInfo() |
| 3 | Cache database | Cache entry | on the primary: key, value and metadata | scrive | app/utils/cache.server.ts:163 | setStatement.run(key, value, JSON.stringify(entry.metadata)) |
| 4 | Cache database | Cache update route | elsewhere: key and value to hand to the primary, without waiting | chiama | app/utils/cache.server.ts:166 | void updatePrimaryCacheValue({ |
| 5 | Cache update route | Web server | POST /admin/cache/sqlite to the internal address of the primary, with the internal command token | chiama | app/routes/admin/cache/sqlite.server.ts:25 | fetch(`${domain}/admin/cache/sqlite` |
| 6 | Cache update route | Cache entry | on the primary: the value written, or the entry deleted | scrive | app/routes/admin/cache/sqlite.server.ts:56 | await cache.set(key, cacheValue) |

### Error reporting

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Request middleware, App layout, Error monitoring, Server rendering entry, Sentry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Request middleware | the start of the server in production with SENTRY_DSN |
| cambio di un dato | Server rendering entry | an error thrown while a request is handled |

**Effects**

| kind | node | what |
| --- | --- | --- |
| emitted event | Sentry | the error, the traces and the profiles are sent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Request middleware | Error monitoring | the start of the server SDK, in production with a DSN | attiva | server/index.ts:20 | import('./utils/monitoring.ts').then(({ init }) => init()) |
| 2 | App layout | Error monitoring | the start of the browser SDK, in production with a DSN | attiva | app/entry.client.tsx:6 | import('./utils/monitoring.client.tsx').then(({ init }) => init()) |
| 3 | Server rendering entry | Sentry | an error of a loader, an action or the rendering | chiama | app/entry.server.tsx:151 | Sentry.captureException(error) |
| 4 | Error monitoring | Sentry | an error caught by a route's error boundary in the browser | chiama | app/components/error-boundary.tsx:40 | captureException(error) |
| 5 | Request middleware | Sentry | the error that closes the process | chiama | server/index.ts:248 | Sentry.captureException(err) |

### Toast after a redirect

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Note page, Toast cookie, App layout |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Note page | an action that ends with a toast (the deletion of a note; also the actions of the settings, the onboarding and the sign-in with a provider) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | App layout | the toast is shown once |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Note page | Toast cookie | title, description and type of the message, set with the redirect | scrive | app/routes/users/$username/notes/$noteId.tsx:85 | redirectWithToast( |
| 2 | Toast cookie | App layout | the message, read by the root loader, which destroys the cookie | legge | app/root.tsx:108 | await getToast(request) |

### Server rendering of a page

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Browser, Request middleware, Server rendering entry, App layout, LiteFS client |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Request middleware | a request of a page |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Browser | the page, with a Content Security Policy that only reports, then hydrated by React |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Request middleware | the request of a document | chiama | server/index.ts:198 | app.use(await import(BUILD_PATH) |
| 2 | Request middleware | Server rendering entry | the request, with the server build | chiama | server/app.ts:16 | createRequestHandler({ |
| 3 | Server rendering entry | LiteFS client | the names of the current and of the primary instance, for the response headers | chiama | app/entry.server.tsx:33 | await getInstanceInfo() |
| 4 | Server rendering entry | App layout | the matched routes with their data and the nonce of the scripts | chiama | app/entry.server.tsx:56 | <ServerRouter |
| 5 | App layout | Browser | the streamed HTML, hydrated with the public environment values | trasferisce | app/root.tsx:166 | window.ENV =  |

### Rate limiting of the requests

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Browser, Request middleware, Server rendering entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Request middleware | every request to the server |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Request middleware | status 429 when the limit is passed; outside production the limits are ten thousand times higher |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Request middleware | every HTTP request, counted by client address against a limit chosen by method and path: ten a minute for the writes on the authentication, /admin and /settings/profile paths and for /verify, a hundred for the other writes, a thousand for the reads | chiama | server/index.ts:132 | return strongestRateLimit(req, res, next) |
| 2 | Request middleware | Server rendering entry | the request that passed, handed to React Router | chiama | server/index.ts:198 | app.use(await import(BUILD_PATH).then((mod) => mod.app)) |

### Replication of the database between instances

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | LiteFS, Consul, Fly volume, Web server, Provider sign-in routes, Server rendering entry, LiteFS client |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | LiteFS | litefs mount, the command of the container |
| rotta | Provider sign-in routes | a GET that writes to the database |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Fly volume | every instance holds a copy of the databases, written only by the primary |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | LiteFS | Consul | the lease of the primary, asked by an instance of the primary region | usa | other/litefs.yml:22 | type: 'consul' |
| 2 | LiteFS | Fly volume | its internal copy of the two SQLite files | scrive | other/litefs.yml:9 | dir: '/data/litefs' |
| 3 | LiteFS | Web server | the requests of the public port, proxied to the port of the app | chiama | other/litefs.yml:14 | target: 'localhost:${PORT}' |
| 4 | Provider sign-in routes | LiteFS client | a loader that writes: the request is replayed on the primary instance | chiama | app/routes/_auth/auth.$provider/callback.ts:34 | await ensurePrimary() |
| 5 | Server rendering entry | LiteFS client | the names of the current and of the primary instance, put in the response headers | chiama | app/entry.server.tsx:33 | await getInstanceInfo() |

### Instance start with migrations

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Deployment configuration, LiteFS, Database, Role, Permission, Process entry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Deployment configuration | the start of a machine on Fly.io |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Database | the schema is current |
| state change | Process entry | the server listens behind the LiteFS proxy |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Deployment configuration | LiteFS | the command of the container | attiva | other/Dockerfile:96 | CMD ["litefs", "mount"] |
| 2 | LiteFS | Database | on a candidate primary: the pending migrations, then WAL mode on both files | attiva | other/litefs.yml:32 | cmd: npx prisma migrate deploy |
| 3 | Database | Role | the roles admin and user, inserted by the first migration | scrive | prisma/migrations/20250221233640_init/migration.sql:257 | INSERT INTO Role VALUES( |
| 4 | Database | Permission | the sixteen permissions, inserted by the first migration and tied to the roles | scrive | prisma/migrations/20250221233640_init/migration.sql:240 | INSERT INTO Permission VALUES( |
| 5 | LiteFS | Process entry | the start of the app as a supervised process | attiva | other/litefs.yml:46 | cmd: npm start |

### Deployment to Fly.io

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, CI and deploy workflow, Github Actions, Deployment configuration, Sentry, Flyio |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI and deploy workflow | a push to main or to dev |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Flyio | the new image runs in production, or in the staging app |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | CI and deploy workflow | a push to main (production) or dev (staging) | attiva | .github/workflows/deploy.yml:3 | push: |
| 2 | CI and deploy workflow | Github Actions | the container and deploy jobs run on ubuntu-24.04 runners | usa | .github/workflows/deploy.yml:148 | runs-on: ubuntu-24.04 |
| 3 | Deployment configuration | CI and deploy workflow | the app name read from fly.toml and the image built from other/Dockerfile | legge | .github/workflows/deploy.yml:161 | file: 'fly.toml' |
| 4 | CI and deploy workflow | Flyio | the image, built with flyctl and pushed to the registry of Fly.io with the commit as label | chiama | .github/workflows/deploy.yml:183 | --build-only |
| 5 | CI and deploy workflow | Sentry | the auth token as a build secret, with which the build uploads the source maps | usa | .github/workflows/deploy.yml:187 | --build-secret SENTRY_AUTH_TOKEN= |
| 6 | CI and deploy workflow | Flyio | the release of that image, after the four checks passed | chiama | .github/workflows/deploy.yml:227 | --image "registry.fly.io/ |

### Checks on a push or a pull request

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, CI and deploy workflow, Database, Database seed, Tests, External service mocks |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI and deploy workflow | a push to main or dev, or a pull request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Tests | the result of the checks and the Playwright report as an artifact |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | CI and deploy workflow | the jobs lint, typecheck, vitest and playwright on ubuntu-24.04 runners | attiva | .github/workflows/deploy.yml:20 | runs-on: ubuntu-24.04 |
| 2 | CI and deploy workflow | Database | the migrations applied to a local file and the typed SQL generated | attiva | .github/workflows/deploy.yml:88 | npx prisma migrate deploy && npx prisma generate --sql |
| 3 | CI and deploy workflow | Database seed | a reset of the database, which runs the seed, when the cached file is missing | attiva | .github/workflows/deploy.yml:130 | npx prisma migrate reset --force |
| 4 | CI and deploy workflow | Tests | the Vitest run with coverage and the Playwright run | attiva | .github/workflows/deploy.yml:136 | npx playwright test |
| 5 | Tests | External service mocks | the server started for Playwright with the mocks on | usa | playwright.config.ts:31 | npm run start:mocks |

### Database seeding

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Database seed, External service mocks, Mock fixtures folder, User, Password, Connection, User image, Note, Note image, Role |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Database seed | npx prisma db seed, or a migrate reset that runs it |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | the local database has users, notes and an administrator to log in with |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Database seed | the seed command of Prisma | attiva | package.json:160 | "seed": "tsx prisma/seed.ts" |
| 2 | Database seed | External service mocks | a mock GitHub user for the administrator | chiama | prisma/seed.ts:111 | await insertGitHubUser(MOCK_CODE_GITHUB) |
| 3 | External service mocks | Mock fixtures folder | the mock GitHub users, as a JSON file | scrive | tests/mocks/github.ts:18 | users.${process.env.VITEST_POOL_ID \|\| 0}.local.json |
| 4 | Database seed | User | five random users and the administrator kody | scrive | prisma/seed.ts:113 | prisma.user.create({ |
| 5 | Database seed | Password | the hash of the password of each user | scrive | prisma/seed.ts:27 | createPassword(userData.username) |
| 6 | Database seed | Connection | the connection of the administrator to the mock GitHub user | scrive | prisma/seed.ts:120 | connections: { |
| 7 | Database seed | Role | the roles admin and user, connected to the administrator | usa | prisma/seed.ts:126 | roles: { connect: [{ name: 'admin' }, { name: 'user' }] } |
| 8 | Database seed | User image | the object keys of the fixture photos | scrive | prisma/seed.ts:130 | prisma.userImage.create({ |
| 9 | Database seed | Note | the notes of the users | scrive | prisma/seed.ts:226 | prisma.note.create({ |
| 10 | Database seed | Note image | the object keys of the fixture images | scrive | prisma/seed.ts:237 | prisma.noteImage.create({ |

### Project creation from the template

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Template setup script, GitHub, Deployment configuration, Web app, Flyio, Tigris |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Template setup script | the project generator, once per new project |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Web app | a renamed project with its .env, built and migrated |
| state change | Flyio | the production and staging apps exist, when the developer chose to set up the deployment |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Template setup script | the command that copies the template and runs its init script | attiva | docs/getting-started.md:8 | npx epicli new <project-name> |
| 2 | Template setup script | GitHub | the latest commit of the template, recorded in package.json | chiama | remix.init/index.mjs:20 | https://api.github.com/repos/epicweb-dev/epic-stack/commits/main |
| 3 | Template setup script | Deployment configuration | fly.toml with the new app name | scrive | remix.init/index.mjs:84 | fs.writeFile(FLY_TOML_PATH, newFlyTomlContent) |
| 4 | Template setup script | Web app | the setup script of the new project: build, migrations, typed SQL and browsers | attiva | remix.init/index.mjs:100 | execSync('npm run setup' |
| 5 | Template setup script | Flyio | the apps, their secrets, the volume and the Consul attachment, through the fly command | chiama | remix.init/index.mjs:197 | fly apps create ${APP_NAME} |
| 6 | Template setup script | Flyio | the regions, asked to the GraphQL API with the token of the fly command | chiama | remix.init/index.mjs:355 | https://api.fly.io/graphql |
| 7 | Template setup script | Tigris | a bucket for each app, through the fly command | chiama | remix.init/index.mjs:222 | fly storage create --yes --app ${APP_NAME} |

### Interception of the external services in development

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Process entry, External service mocks, E-mail sending, Image storage, GitHub provider, Provider sign-in routes, Authentication, Mock fixtures folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Process entry | node index.ts with MOCKS=true (npm run dev, npm run start:mocks) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Mock fixtures folder | e-mails and uploads are files a developer or a test can read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Process entry | External service mocks | the mock server, loaded before the app when MOCKS is true | attiva | index.ts:20 | await import('./tests/mocks/index.ts') |
| 2 | E-mail sending | External service mocks | the e-mail meant for Resend | chiama | tests/mocks/resend.ts:8 | http.post(`https://api.resend.com/emails` |
| 3 | External service mocks | Mock fixtures folder | the e-mail, as a JSON file named after the recipient | scrive | tests/mocks/utils.ts:33 | await createFixture('email', email.to, email) |
| 4 | Image storage | External service mocks | the image meant for the object storage | chiama | tests/mocks/tigris.ts:44 | ${STORAGE_ENDPOINT}/${STORAGE_BUCKET}/:key* |
| 5 | External service mocks | Mock fixtures folder | the uploaded image, as a file | scrive | tests/mocks/tigris.ts:58 | await fs.writeFile(filePath, fileBuffer) |
| 6 | GitHub provider | Provider sign-in routes | redirect straight to the callback with a mock code, without GitHub's page, when the client id begins with MOCK_ | attiva | app/utils/providers/github.server.ts:154 | throw redirect(`/auth/github/callback?${searchParams}` |
| 7 | GitHub provider | External service mocks | the calls meant for GitHub, answered with a mock user unless the client id is a real one | chiama | tests/mocks/github.ts:176 | http.get('https://api.github.com/user' |
| 8 | Authentication | External service mocks | the password range meant for Pwned Passwords, answered empty | chiama | tests/mocks/pwned-passwords.ts:4 | http.get('https://api.pwnedpasswords.com/range/:prefix' |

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
| npm-package | . | package.json |
| npm-package | remix.init | remix.init/package.json |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| epic-stack-template | . | npm | package.json | package-lock.json | typescript, css, sql, markup, javascript | `[{"tool": "node", "version": "^22.18.0", "declared_in": "package.json:157"}, {"tool": "node", "version": "22", "declared_in": ".github/workflows/deploy.yml:28"}, {"tool": "node", "version": "22-bookworm-slim", "declared_in": "other/Dockerfile:4"}, {"tool": "typescript", "version": "^5.9.3", "declared_in": "package.json:151"}]` | reactrouterdom, react, express, prisma, sqlite, litefs, flyio, consul, resend, tigris, github.actions, tailwind, zod, conform, simplewebauthn, remix-auth, reactemail, openimg, sharp, sonner, bcryptjs, cachified, lru-cache, helmet, express-rate-limit, morgan, compression, dotenv, date-fns, qrcode, class-variance-authority, clsx, tailwind-merge, vite, vitest, playwright, testinglibrary, msw, faker, jsdom, radixui, shadcn, sly, sentry, esbuild, tsx, typescript, eslint, prettier, npm, nodejs, docker | `{"command": "npm run dev", "declared_in": "package.json:14", "port": 3000}` | `{"command": "npm test", "declared_in": "package.json:21"}` |
| remix.init | remix.init | npm | remix.init/package.json | remix.init/package-lock.json | javascript |  | npm, nodejs, inquirer, execa, toml, open, parse-github-url, flyio, github |  |  |

## 7. Edges between modules

| kind | from | to | what | at |
| --- | --- | --- | --- | --- |
| runs its scripts and rewrites its files | remix.init | epic-stack-template | main runs npm run setup and npm run format in the root, rewrites fly.toml, package.json and .env and deletes some files; no import joins the two packages | remix.init/index.mjs:100 |

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
|  | servizio o API | fly.toml:1, other/Dockerfile:57, .github/workflows/deploy.yml:226 | flyio | app/entry.server.tsx:34, server/index.ts:100, app/utils/misc.tsx:73, remix.init/index.mjs:197, remix.init/index.mjs:355 |  |
|  | database | other/litefs.yml:2, other/Dockerfile:90, package.json:88 | litefs | app/utils/litefs.server.ts:14, app/utils/litefs.server.ts:22 |  |
|  | servizio o API | other/litefs.yml:22 | consul | other/litefs.yml:28, remix.init/index.mjs:215 |  |
|  | database | prisma/schema.prisma:10, other/Dockerfile:10 | sqlite | app/utils/db.server.ts:13, app/utils/cache.server.ts:35 |  |
|  | servizio o API | .env.example:7, app/utils/env.server.ts:14 | resend | app/utils/email.server.ts::sendEmail | https://api.resend.com/emails |
|  | servizio o API | package.json:65, .env.example:8 | sentry | server/utils/monitoring.ts::init, app/utils/monitoring.client.tsx::init, app/entry.server.tsx::handleError, app/components/error-boundary.tsx:40, server/index.ts:248, vite.config.ts:73, react-router.config.ts:18 |  |
|  | autenticazione | package.json:99, .env.example:15 | github.oauth | app/utils/providers/github.server.ts::GitHubProvider.getAuthStrategy |  |
|  | servizio o API | app/utils/providers/github.server.ts:116, .env.example:17 | github | app/utils/providers/github.server.ts::GitHubProvider.resolveConnectionData, remix.init/index.mjs::getEpicStackVersion | https://api.github.com |
|  | servizio o API | .env.example:33, app/utils/env.server.ts:32 | tigris | app/utils/storage.server.ts::uploadToStorage, app/routes/resources/images.tsx:47, remix.init/index.mjs:222 |  |
| Pwned Passwords | servizio o API | app/utils/auth.server.ts:276 |  | app/utils/auth.server.ts::checkIsCommonPassword | https://api.pwnedpasswords.com/range |
|  | servizio o API | .github/workflows/deploy.yml:1 | github.actions |  |  |

## 9. Entry points

### route

| kind | module | method | path | handler | at | literal | layout_loads | intents |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| page without loader | epic-stack-template | GET | / | app/routes/_marketing/index.tsx::Index | app/routes/_marketing/index.tsx:30 | export default | app/root.tsx::loader |  |
| page without loader | epic-stack-template | GET | /about | app/routes/_marketing/about.tsx::AboutRoute | app/routes/_marketing/about.tsx:1 | export default | app/root.tsx::loader |  |
| page without loader | epic-stack-template | GET | /privacy | app/routes/_marketing/privacy.tsx::PrivacyRoute | app/routes/_marketing/privacy.tsx:1 | export default | app/root.tsx::loader |  |
| page without loader | epic-stack-template | GET | /support | app/routes/_marketing/support.tsx::SupportRoute | app/routes/_marketing/support.tsx:1 | export default | app/root.tsx::loader |  |
| page without loader | epic-stack-template | GET | /tos | app/routes/_marketing/tos.tsx::TermsOfServiceRoute | app/routes/_marketing/tos.tsx:1 | export default | app/root.tsx::loader |  |
| page loader | epic-stack-template | GET | /login | app/routes/_auth/login.tsx::loader | app/routes/_auth/login.tsx:40 | loader | app/root.tsx::loader |  |
| action | epic-stack-template | POST | /login | app/routes/_auth/login.tsx::action | app/routes/_auth/login.tsx:45 | action |  |  |
| page loader | epic-stack-template | GET | /signup | app/routes/_auth/signup.tsx::loader | app/routes/_auth/signup.tsx:32 | loader | app/root.tsx::loader |  |
| action | epic-stack-template | POST | /signup | app/routes/_auth/signup.tsx::action | app/routes/_auth/signup.tsx:37 | action |  |  |
| page without loader | epic-stack-template | GET | /verify | app/routes/_auth/verify.tsx::VerifyRoute | app/routes/_auth/verify.tsx:41 | export default | app/root.tsx::loader |  |
| action | epic-stack-template | POST | /verify | app/routes/_auth/verify.tsx::action | app/routes/_auth/verify.tsx:35 | action |  |  |
| page loader | epic-stack-template | GET | /onboarding | app/routes/_auth/onboarding/index.tsx::loader | app/routes/_auth/onboarding/index.tsx:56 | loader | app/root.tsx::loader |  |
| action | epic-stack-template | POST | /onboarding | app/routes/_auth/onboarding/index.tsx::action | app/routes/_auth/onboarding/index.tsx:61 | action |  |  |
| page loader | epic-stack-template | GET | /onboarding/:provider | app/routes/_auth/onboarding/$provider.tsx::loader | app/routes/_auth/onboarding/$provider.tsx:77 | loader | app/root.tsx::loader |  |
| action | epic-stack-template | POST | /onboarding/:provider | app/routes/_auth/onboarding/$provider.tsx::action | app/routes/_auth/onboarding/$provider.tsx:94 | action |  |  |
| page without loader | epic-stack-template | GET | /forgot-password | app/routes/_auth/forgot-password.tsx::ForgotPasswordRoute | app/routes/_auth/forgot-password.tsx:120 | export default | app/root.tsx::loader |  |
| action | epic-stack-template | POST | /forgot-password | app/routes/_auth/forgot-password.tsx::action | app/routes/_auth/forgot-password.tsx:26 | action |  |  |
| page loader | epic-stack-template | GET | /reset-password | app/routes/_auth/reset-password.tsx::loader | app/routes/_auth/reset-password.tsx:40 | loader | app/root.tsx::loader |  |
| action | epic-stack-template | POST | /reset-password | app/routes/_auth/reset-password.tsx::action | app/routes/_auth/reset-password.tsx:45 | action |  |  |
| resource loader | epic-stack-template | GET | /auth/:provider | app/routes/_auth/auth.$provider/index.ts::loader | app/routes/_auth/auth.$provider/index.ts:9 | loader |  |  |
| action | epic-stack-template | POST | /auth/:provider | app/routes/_auth/auth.$provider/index.ts::action | app/routes/_auth/auth.$provider/index.ts:13 | action |  |  |
| resource loader | epic-stack-template | GET | /auth/:provider/callback | app/routes/_auth/auth.$provider/callback.ts::loader | app/routes/_auth/auth.$provider/callback.ts:31 | loader |  |  |
| resource loader | epic-stack-template | GET | /webauthn/authentication | app/routes/_auth/webauthn/authentication.ts::loader | app/routes/_auth/webauthn/authentication.ts:15 | loader |  |  |
| action | epic-stack-template | POST | /webauthn/authentication | app/routes/_auth/webauthn/authentication.ts::action | app/routes/_auth/webauthn/authentication.ts:29 | action |  |  |
| resource loader | epic-stack-template | GET | /webauthn/registration | app/routes/_auth/webauthn/registration.ts::loader | app/routes/_auth/webauthn/registration.ts:16 | loader |  |  |
| action | epic-stack-template | POST | /webauthn/registration | app/routes/_auth/webauthn/registration.ts::action | app/routes/_auth/webauthn/registration.ts:57 | action |  |  |
| resource loader | epic-stack-template | GET | /logout | app/routes/_auth/logout.tsx::loader | app/routes/_auth/logout.tsx:5 | loader |  |  |
| action | epic-stack-template | POST | /logout | app/routes/_auth/logout.tsx::action | app/routes/_auth/logout.tsx:9 | action |  |  |
| resource loader | epic-stack-template | GET | /robots.txt | app/routes/_seo/robots[.]txt.ts::loader | app/routes/_seo/robots[.]txt.ts:5 | loader |  |  |
| resource loader | epic-stack-template | GET | /sitemap.xml | app/routes/_seo/sitemap[.]xml.ts::loader | app/routes/_seo/sitemap[.]xml.ts:5 | loader |  |  |
| page loader | epic-stack-template | GET | /admin/cache | app/routes/admin/cache/index.tsx::loader | app/routes/admin/cache/index.tsx:34 | loader | app/root.tsx::loader |  |
| action | epic-stack-template | POST | /admin/cache | app/routes/admin/cache/index.tsx::action | app/routes/admin/cache/index.tsx:59 | action |  |  |
| resource loader | epic-stack-template | GET | /admin/cache/lru/:cacheKey | app/routes/admin/cache/lru.$cacheKey.ts::loader | app/routes/admin/cache/lru.$cacheKey.ts:11 | loader |  |  |
| action | epic-stack-template | POST | /admin/cache/sqlite | app/routes/admin/cache/sqlite.server.ts::action | app/routes/admin/cache/sqlite.tsx:1 | action |  |  |
| resource loader | epic-stack-template | GET | /admin/cache/sqlite/:cacheKey | app/routes/admin/cache/sqlite.$cacheKey.ts::loader | app/routes/admin/cache/sqlite.$cacheKey.ts:11 | loader |  |  |
| resource loader | epic-stack-template | GET | /me | app/routes/me.tsx::loader | app/routes/me.tsx:6 | loader |  |  |
| resource loader | epic-stack-template | GET | /resources/download-user-data | app/routes/resources/download-user-data.tsx::loader | app/routes/resources/download-user-data.tsx:6 | loader |  |  |
| resource loader | epic-stack-template | GET | /resources/healthcheck | app/routes/resources/healthcheck.tsx::loader | app/routes/resources/healthcheck.tsx:5 | loader |  |  |
| resource loader | epic-stack-template | GET | /resources/images | app/routes/resources/images.tsx::loader | app/routes/resources/images.tsx:28 | loader |  |  |
| action | epic-stack-template | POST | /resources/theme-switch | app/routes/resources/theme-switch.tsx::action | app/routes/resources/theme-switch.tsx:22 | action |  |  |
| page loader | epic-stack-template | GET | /settings/profile | app/routes/settings/profile/index.tsx::loader | app/routes/settings/profile/index.tsx:30 | loader | app/root.tsx::loader, app/routes/settings/profile/_layout.tsx::loader |  |
| action | epic-stack-template | POST | /settings/profile | app/routes/settings/profile/index.tsx::action | app/routes/settings/profile/index.tsx:80 | action |  | update-profile, sign-out-of-sessions, delete-data |
| page loader | epic-stack-template | GET | /settings/profile/change-email | app/routes/settings/profile/change-email.tsx::loader | app/routes/settings/profile/change-email.tsx:34 | loader | app/root.tsx::loader, app/routes/settings/profile/_layout.tsx::loader |  |
| action | epic-stack-template | POST | /settings/profile/change-email | app/routes/settings/profile/change-email.tsx::action | app/routes/settings/profile/change-email.tsx:48 | action |  |  |
| page loader | epic-stack-template | GET | /settings/profile/connections | app/routes/settings/profile/connections.tsx::loader | app/routes/settings/profile/connections.tsx:48 | loader | app/root.tsx::loader, app/routes/settings/profile/_layout.tsx::loader |  |
| action | epic-stack-template | POST | /settings/profile/connections | app/routes/settings/profile/connections.tsx::action | app/routes/settings/profile/connections.tsx:90 | action |  | delete-connection |
| page loader | epic-stack-template | GET | /settings/profile/passkeys | app/routes/settings/profile/passkeys.tsx::loader | app/routes/settings/profile/passkeys.tsx:16 | loader | app/root.tsx::loader, app/routes/settings/profile/_layout.tsx::loader |  |
| action | epic-stack-template | POST | /settings/profile/passkeys | app/routes/settings/profile/passkeys.tsx::action | app/routes/settings/profile/passkeys.tsx:30 | action |  | delete |
| page loader | epic-stack-template | GET | /settings/profile/password | app/routes/settings/profile/password.tsx::loader | app/routes/settings/profile/password.tsx:54 | loader | app/root.tsx::loader, app/routes/settings/profile/_layout.tsx::loader |  |
| action | epic-stack-template | POST | /settings/profile/password | app/routes/settings/profile/password.tsx::action | app/routes/settings/profile/password.tsx:60 | action |  |  |
| page loader | epic-stack-template | GET | /settings/profile/password/create | app/routes/settings/profile/password_.create.tsx::loader | app/routes/settings/profile/password_.create.tsx:37 | loader | app/root.tsx::loader, app/routes/settings/profile/_layout.tsx::loader |  |
| action | epic-stack-template | POST | /settings/profile/password/create | app/routes/settings/profile/password_.create.tsx::action | app/routes/settings/profile/password_.create.tsx:43 | action |  |  |
| page loader | epic-stack-template | GET | /settings/profile/photo | app/routes/settings/profile/photo.tsx::loader | app/routes/settings/profile/photo.tsx:51 | loader | app/root.tsx::loader, app/routes/settings/profile/_layout.tsx::loader |  |
| action | epic-stack-template | POST | /settings/profile/photo | app/routes/settings/profile/photo.tsx::action | app/routes/settings/profile/photo.tsx:66 | action |  | submit, delete |
| page loader | epic-stack-template | GET | /settings/profile/two-factor | app/routes/settings/profile/two-factor/index.tsx::loader | app/routes/settings/profile/two-factor/index.tsx:16 | loader | app/root.tsx::loader, app/routes/settings/profile/_layout.tsx::loader |  |
| action | epic-stack-template | POST | /settings/profile/two-factor | app/routes/settings/profile/two-factor/index.tsx::action | app/routes/settings/profile/two-factor/index.tsx:25 | action |  |  |
| page loader | epic-stack-template | GET | /settings/profile/two-factor/verify | app/routes/settings/profile/two-factor/verify.tsx::loader | app/routes/settings/profile/two-factor/verify.tsx:38 | loader | app/root.tsx::loader, app/routes/settings/profile/_layout.tsx::loader |  |
| action | epic-stack-template | POST | /settings/profile/two-factor/verify | app/routes/settings/profile/two-factor/verify.tsx::action | app/routes/settings/profile/two-factor/verify.tsx:69 | action |  | verify, cancel |
| page loader | epic-stack-template | GET | /settings/profile/two-factor/disable | app/routes/settings/profile/two-factor/disable.tsx::loader | app/routes/settings/profile/two-factor/disable.tsx:19 | loader | app/root.tsx::loader, app/routes/settings/profile/_layout.tsx::loader |  |
| action | epic-stack-template | POST | /settings/profile/two-factor/disable | app/routes/settings/profile/two-factor/disable.tsx::action | app/routes/settings/profile/two-factor/disable.tsx:24 | action |  |  |
| page loader | epic-stack-template | GET | /users | app/routes/users/index.tsx::loader | app/routes/users/index.tsx:11 | loader | app/root.tsx::loader |  |
| page loader | epic-stack-template | GET | /users/:username | app/routes/users/$username/index.tsx::loader | app/routes/users/$username/index.tsx:18 | loader | app/root.tsx::loader |  |
| page without loader | epic-stack-template | GET | /users/:username/notes | app/routes/users/$username/notes/index.tsx::NotesIndexRoute | app/routes/users/$username/notes/index.tsx:4 | export default | app/root.tsx::loader, app/routes/users/$username/notes/_layout.tsx::loader |  |
| page loader | epic-stack-template | GET | /users/:username/notes/new | app/routes/users/$username/notes/new.tsx::loader | app/routes/users/$username/notes/new.tsx:7 | loader | app/root.tsx::loader, app/routes/users/$username/notes/_layout.tsx::loader |  |
| action | epic-stack-template | POST | /users/:username/notes/new | app/routes/users/$username/notes/+shared/note-editor.server.tsx::action | app/routes/users/$username/notes/new.tsx:5 | action |  |  |
| page loader | epic-stack-template | GET | /users/:username/notes/:noteId | app/routes/users/$username/notes/$noteId.tsx::loader | app/routes/users/$username/notes/$noteId.tsx:24 | loader | app/root.tsx::loader, app/routes/users/$username/notes/_layout.tsx::loader |  |
| action | epic-stack-template | POST | /users/:username/notes/:noteId | app/routes/users/$username/notes/$noteId.tsx::action | app/routes/users/$username/notes/$noteId.tsx:56 | action |  | delete-note |
| page loader | epic-stack-template | GET | /users/:username/notes/:noteId/edit | app/routes/users/$username/notes/$noteId_.edit.tsx::loader | app/routes/users/$username/notes/$noteId_.edit.tsx:10 | loader | app/root.tsx::loader, app/routes/users/$username/notes/_layout.tsx::loader |  |
| action | epic-stack-template | POST | /users/:username/notes/:noteId/edit | app/routes/users/$username/notes/+shared/note-editor.server.tsx::action | app/routes/users/$username/notes/$noteId_.edit.tsx:8 | action |  |  |
| catch-all loader, always a 404 | epic-stack-template | GET | /* | app/routes/$.tsx::loader | app/routes/$.tsx:12 | loader | app/root.tsx::loader |  |
| catch-all action, always a 404 | epic-stack-template | POST | /* | app/routes/$.tsx::action | app/routes/$.tsx:16 | action |  |  |

### page

| module | template | rendered_by | route | title |
| --- | --- | --- | --- | --- |
| epic-stack-template | app/root.tsx | app/root.tsx::loader | every page (root layout) | Epic Notes |
| epic-stack-template | app/routes/_marketing/index.tsx |  | / | Epic Notes |
| epic-stack-template | app/routes/_marketing/about.tsx |  | /about |  |
| epic-stack-template | app/routes/_marketing/privacy.tsx |  | /privacy |  |
| epic-stack-template | app/routes/_marketing/support.tsx |  | /support |  |
| epic-stack-template | app/routes/_marketing/tos.tsx |  | /tos |  |
| epic-stack-template | app/routes/_auth/login.tsx | app/routes/_auth/login.tsx::loader | /login | Login to Epic Notes |
| epic-stack-template | app/routes/_auth/signup.tsx | app/routes/_auth/signup.tsx::loader | /signup | Sign Up \| Epic Notes |
| epic-stack-template | app/routes/_auth/verify.tsx |  | /verify |  |
| epic-stack-template | app/routes/_auth/onboarding/index.tsx | app/routes/_auth/onboarding/index.tsx::loader | /onboarding | Setup Epic Notes Account |
| epic-stack-template | app/routes/_auth/onboarding/$provider.tsx | app/routes/_auth/onboarding/$provider.tsx::loader | /onboarding/:provider | Setup Epic Notes Account |
| epic-stack-template | app/routes/_auth/forgot-password.tsx |  | /forgot-password | Password Recovery for Epic Notes |
| epic-stack-template | app/routes/_auth/reset-password.tsx | app/routes/_auth/reset-password.tsx::loader | /reset-password | Reset Password \| Epic Notes |
| epic-stack-template | app/routes/admin/cache/index.tsx | app/routes/admin/cache/index.tsx::loader | /admin/cache |  |
| epic-stack-template | app/routes/settings/profile/_layout.tsx | app/routes/settings/profile/_layout.tsx::loader | /settings/profile and every route below it (layout) |  |
| epic-stack-template | app/routes/settings/profile/index.tsx | app/routes/settings/profile/index.tsx::loader | /settings/profile |  |
| epic-stack-template | app/routes/settings/profile/change-email.tsx | app/routes/settings/profile/change-email.tsx::loader | /settings/profile/change-email |  |
| epic-stack-template | app/routes/settings/profile/connections.tsx | app/routes/settings/profile/connections.tsx::loader | /settings/profile/connections |  |
| epic-stack-template | app/routes/settings/profile/passkeys.tsx | app/routes/settings/profile/passkeys.tsx::loader | /settings/profile/passkeys |  |
| epic-stack-template | app/routes/settings/profile/password.tsx | app/routes/settings/profile/password.tsx::loader | /settings/profile/password |  |
| epic-stack-template | app/routes/settings/profile/password_.create.tsx | app/routes/settings/profile/password_.create.tsx::loader | /settings/profile/password/create |  |
| epic-stack-template | app/routes/settings/profile/photo.tsx | app/routes/settings/profile/photo.tsx::loader | /settings/profile/photo |  |
| epic-stack-template | app/routes/settings/profile/two-factor/_layout.tsx |  | /settings/profile/two-factor and every route below it (layout) |  |
| epic-stack-template | app/routes/settings/profile/two-factor/index.tsx | app/routes/settings/profile/two-factor/index.tsx::loader | /settings/profile/two-factor |  |
| epic-stack-template | app/routes/settings/profile/two-factor/verify.tsx | app/routes/settings/profile/two-factor/verify.tsx::loader | /settings/profile/two-factor/verify |  |
| epic-stack-template | app/routes/settings/profile/two-factor/disable.tsx | app/routes/settings/profile/two-factor/disable.tsx::loader | /settings/profile/two-factor/disable |  |
| epic-stack-template | app/routes/users/index.tsx | app/routes/users/index.tsx::loader | /users |  |
| epic-stack-template | app/routes/users/$username/index.tsx | app/routes/users/$username/index.tsx::loader | /users/:username | {displayName} \| Epic Notes |
| epic-stack-template | app/routes/users/$username/notes/_layout.tsx | app/routes/users/$username/notes/_layout.tsx::loader | /users/:username/notes and every route below it (layout) |  |
| epic-stack-template | app/routes/users/$username/notes/index.tsx | app/routes/users/$username/notes/_layout.tsx::loader | /users/:username/notes | {displayName}'s Notes \| Epic Notes |
| epic-stack-template | app/routes/users/$username/notes/+shared/note-editor.tsx | app/routes/users/$username/notes/new.tsx::loader | /users/:username/notes/new |  |
| epic-stack-template | app/routes/users/$username/notes/$noteId.tsx | app/routes/users/$username/notes/$noteId.tsx::loader | /users/:username/notes/:noteId | {noteTitle} \| {displayName}'s Notes \| Epic Notes |
| epic-stack-template | app/routes/users/$username/notes/$noteId_.edit.tsx | app/routes/users/$username/notes/$noteId_.edit.tsx::loader | /users/:username/notes/:noteId/edit |  |
| epic-stack-template | app/routes/$.tsx |  | every other path (its ErrorBoundary, with status 404) |  |
| epic-stack-template | app/components/error-boundary.tsx |  | every route with an ErrorBoundary (error page) |  |

### action

| label | in | at | does |
| --- | --- | --- | --- |
| epic notes (logo, in the header and in the footer) | app/root.tsx | app/root.tsx:239 | GET / |
| Log In | app/root.tsx | app/root.tsx:214 | GET /login |
| Search | app/components/search-bar.tsx | app/components/search-bar.tsx:33 | GET /users?search={text} |
| Search (while typing, on the Users page) | app/components/search-bar.tsx | app/components/search-bar.tsx:35 | GET /users?search={text}, 400 ms after the last key |
| User menu | app/components/user-dropdown.tsx | app/components/user-dropdown.tsx:24 | opens the menu; without JavaScript GET /users/{username} |
| Profile (user menu) | app/components/user-dropdown.tsx | app/components/user-dropdown.tsx:47 | GET /users/{username} |
| Notes (user menu) | app/components/user-dropdown.tsx | app/components/user-dropdown.tsx:54 | GET /users/{username}/notes |
| Logout (user menu) | app/components/user-dropdown.tsx | app/components/user-dropdown.tsx:60 | POST /logout |
| Light, Dark or System (theme button) | app/routes/resources/theme-switch.tsx | app/routes/resources/theme-switch.tsx:78 | POST /resources/theme-switch with the next mode |
| Back to home | app/routes/$.tsx | app/routes/$.tsx:39 | GET / |
| Log in | app/routes/_auth/login.tsx | app/routes/_auth/login.tsx:114 | POST /login |
| Forgot password? | app/routes/_auth/login.tsx | app/routes/_auth/login.tsx:151 | GET /forgot-password |
| Login with a passkey | app/routes/_auth/login.tsx | app/routes/_auth/login.tsx:280 | handlePasskeyLogin: GET then POST /webauthn/authentication |
| Create an account (login page) | app/routes/_auth/login.tsx | app/routes/_auth/login.tsx:197 | GET /signup |
| Login with GitHub, Signup with GitHub, Connect with GitHub | app/utils/connections.tsx | app/utils/connections.tsx:35 | POST /auth/github |
| Submit (sign-up) | app/routes/_auth/signup.tsx | app/routes/_auth/signup.tsx:149 | POST /signup |
| Submit (code) | app/routes/_auth/verify.tsx | app/routes/_auth/verify.tsx:100 | POST /verify |
| Create an account (onboarding) | app/routes/_auth/onboarding/index.tsx | app/routes/_auth/onboarding/index.tsx:163 | POST /onboarding |
| Create an account (onboarding with a provider) | app/routes/_auth/onboarding/$provider.tsx | app/routes/_auth/onboarding/$provider.tsx:194 | POST /onboarding/github |
| Recover password | app/routes/_auth/forgot-password.tsx | app/routes/_auth/forgot-password.tsx:143 | POST /forgot-password |
| Back to Login | app/routes/_auth/forgot-password.tsx | app/routes/_auth/forgot-password.tsx:176 | GET /login |
| Reset password | app/routes/_auth/reset-password.tsx | app/routes/_auth/reset-password.tsx:108 | POST /reset-password |
| Profile (breadcrumb of the settings) | app/routes/settings/profile/_layout.tsx | app/routes/settings/profile/_layout.tsx:57 | GET /users/{username} |
| breadcrumbs of the settings | app/routes/settings/profile/_layout.tsx | app/routes/settings/profile/_layout.tsx:43 | GET the pathname of each matched route with a breadcrumb |
| Change profile photo | app/routes/settings/profile/index.tsx | app/routes/settings/profile/index.tsx:120 | GET /settings/profile/photo |
| Change email from {email} | app/routes/settings/profile/index.tsx | app/routes/settings/profile/index.tsx:134 | GET /settings/profile/change-email |
| 2FA is enabled, or Enable 2FA | app/routes/settings/profile/index.tsx | app/routes/settings/profile/index.tsx:141 | GET /settings/profile/two-factor |
| Change Password, or Create a Password | app/routes/settings/profile/index.tsx | app/routes/settings/profile/index.tsx:150 | GET /settings/profile/password or /settings/profile/password/create |
| Manage connections | app/routes/settings/profile/index.tsx | app/routes/settings/profile/index.tsx:157 | GET /settings/profile/connections |
| Manage passkeys | app/routes/settings/profile/index.tsx | app/routes/settings/profile/index.tsx:162 | GET /settings/profile/passkeys |
| Download your data | app/routes/settings/profile/index.tsx | app/routes/settings/profile/index.tsx:170 | GET /resources/download-user-data, as a document |
| Save changes | app/routes/settings/profile/index.tsx | app/routes/settings/profile/index.tsx:243 | POST /settings/profile with intent update-profile |
| Sign out of {n} other sessions | app/routes/settings/profile/index.tsx | app/routes/settings/profile/index.tsx:311 | POST /settings/profile with intent sign-out-of-sessions, on the second click |
| Delete all your data | app/routes/settings/profile/index.tsx | app/routes/settings/profile/index.tsx:354 | POST /settings/profile with intent delete-data, on the second click |
| Send Confirmation | app/routes/settings/profile/change-email.tsx | app/routes/settings/profile/change-email.tsx:125 | POST /settings/profile/change-email |
| Disconnect this account | app/routes/settings/profile/connections.tsx | app/routes/settings/profile/connections.tsx:175 | POST /settings/profile/connections with intent delete-connection |
| Register new passkey | app/routes/settings/profile/passkeys.tsx | app/routes/settings/profile/passkeys.tsx:130 | handlePasskeyRegistration: GET then POST /webauthn/registration |
| Delete (a passkey) | app/routes/settings/profile/passkeys.tsx | app/routes/settings/profile/passkeys.tsx:168 | POST /settings/profile/passkeys with intent delete |
| Change Password | app/routes/settings/profile/password.tsx | app/routes/settings/profile/password.tsx:141 | POST /settings/profile/password |
| Cancel (change password) | app/routes/settings/profile/password.tsx | app/routes/settings/profile/password.tsx:171 | GET /settings/profile |
| Create Password | app/routes/settings/profile/password_.create.tsx | app/routes/settings/profile/password_.create.tsx:104 | POST /settings/profile/password/create |
| Cancel (create password) | app/routes/settings/profile/password_.create.tsx | app/routes/settings/profile/password_.create.tsx:126 | GET /settings/profile |
| Save Photo, Delete | app/routes/settings/profile/photo.tsx | app/routes/settings/profile/photo.tsx:135 | POST /settings/profile/photo with intent submit or delete |
| Change (photo file) | app/routes/settings/profile/photo.tsx | app/routes/settings/profile/photo.tsx:166 | reads the chosen file and previews it in the browser |
| Enable 2FA | app/routes/settings/profile/two-factor/index.tsx | app/routes/settings/profile/two-factor/index.tsx:75 | POST /settings/profile/two-factor |
| Disable 2FA (link) | app/routes/settings/profile/two-factor/index.tsx | app/routes/settings/profile/two-factor/index.tsx:55 | GET /settings/profile/two-factor/disable |
| Submit, Cancel (two-factor setup) | app/routes/settings/profile/two-factor/verify.tsx | app/routes/settings/profile/two-factor/verify.tsx:168 | POST /settings/profile/two-factor/verify with intent verify or cancel |
| Disable 2FA (button) | app/routes/settings/profile/two-factor/disable.tsx | app/routes/settings/profile/two-factor/disable.tsx:42 | POST /settings/profile/two-factor/disable, on the second click |
| a user found | app/routes/users/index.tsx | app/routes/users/index.tsx:46 | GET /users/{username} |
| Logout (profile) | app/routes/users/$username/index.tsx | app/routes/users/$username/index.tsx:73 | POST /logout |
| My notes | app/routes/users/$username/index.tsx | app/routes/users/$username/index.tsx:85 | GET /users/{username}/notes |
| Edit profile | app/routes/users/$username/index.tsx | app/routes/users/$username/index.tsx:90 | GET /settings/profile |
| {name}'s notes | app/routes/users/$username/index.tsx | app/routes/users/$username/index.tsx:97 | GET /users/{username}/notes |
| {name}'s Notes (owner, above the list) | app/routes/users/$username/notes/_layout.tsx | app/routes/users/$username/notes/_layout.tsx:40 | GET /users/{username} |
| New Note | app/routes/users/$username/notes/_layout.tsx | app/routes/users/$username/notes/_layout.tsx:58 | GET /users/{username}/notes/new |
| a note's title | app/routes/users/$username/notes/_layout.tsx | app/routes/users/$username/notes/_layout.tsx:70 | GET /users/{username}/notes/{id} |
| an image of the note | app/routes/users/$username/notes/$noteId.tsx | app/routes/users/$username/notes/$noteId.tsx:128 | GET /resources/images?objectKey={key} |
| Edit | app/routes/users/$username/notes/$noteId.tsx | app/routes/users/$username/notes/$noteId.tsx:159 | GET /users/{username}/notes/{id}/edit |
| Delete (a note) | app/routes/users/$username/notes/$noteId.tsx | app/routes/users/$username/notes/$noteId.tsx:186 | POST /users/{username}/notes/{id} with intent delete-note |
| Submit (note editor) | app/routes/users/$username/notes/+shared/note-editor.tsx | app/routes/users/$username/notes/+shared/note-editor.tsx:80 | POST /users/{username}/notes/new or /users/{username}/notes/{id}/edit |
| Add image, Remove image {n}, Reset | app/routes/users/$username/notes/+shared/note-editor.tsx | app/routes/users/$username/notes/+shared/note-editor.tsx:147 | form intents of Conform: change the fields of the form without saving |
| Search (cache keys) | app/routes/admin/cache/index.tsx | app/routes/admin/cache/index.tsx:103 | GET /admin/cache with query, limit and instance, also 400 ms after a change |
| Delete (a cache key) | app/routes/admin/cache/index.tsx | app/routes/admin/cache/index.tsx:211 | POST /admin/cache, on the second click |
| a cache key | app/routes/admin/cache/index.tsx | app/routes/admin/cache/index.tsx:227 | GET /admin/cache/lru/{key} or /admin/cache/sqlite/{key}, as a document |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| epic-stack-template | app/root.tsx::loader | app/root.tsx:71 | root loader, for every document and every revalidation |
| epic-stack-template | app/routes/settings/profile/_layout.tsx::loader | app/routes/settings/profile/_layout.tsx:21 | layout loader of /settings/profile and below |
| epic-stack-template | app/routes/users/$username/notes/_layout.tsx::loader | app/routes/users/$username/notes/_layout.tsx:11 | layout loader of /users/:username/notes and below |
| epic-stack-template | app/entry.server.tsx::handleRequest | app/entry.server.tsx:30 | for every document response |
| epic-stack-template | app/entry.server.tsx::handleDataRequest | app/entry.server.tsx:116 | for every data response |
| epic-stack-template | app/entry.server.tsx::handleError | app/entry.server.tsx:126 | for every error of a loader, an action or the rendering |
| epic-stack-template | server/index.ts:32 | server/index.ts:32 | Express middleware: redirect of a GET to HTTPS |
| epic-stack-template | server/index.ts:46 | server/index.ts:46 | Express: removal of the trailing slash of a GET |
| epic-stack-template | server/index.ts:61 | server/index.ts:61 | Express middleware: security headers (compression before it, the access log after it) |
| epic-stack-template | server/index.ts:117 | server/index.ts:117 | Express middleware: rate limit by method and path |
| epic-stack-template | server/index.ts:147 | server/index.ts:147 | Express middleware: X-Robots-Tag, only when ALLOW_INDEXING is false |
| epic-stack-template | server/index.ts::missingFileHandler | server/index.ts:156 | Express: 404 for a missing file under /img and /favicons |
| epic-stack-template | react-router.config.ts::buildEnd | react-router.config.ts:16 | at the end of a build |
| epic-stack-template | tests/setup/global-setup.ts::setup | tests/setup/global-setup.ts:12 | once before the Vitest run |

### main

| module | symbol | how |
| --- | --- | --- |
| epic-stack-template | index.ts | node index.ts, by the scripts dev, dev:no-mocks, start and start:mocks |
| epic-stack-template | server/index.ts | imported by index.ts; it builds the Express app and listens |
| epic-stack-template | server/app.ts::app | the input of the server build (vite.config.ts:33), loaded by server/index.ts from build/server/index.js or by the Vite server |
| epic-stack-template | app/entry.client.tsx | React Router's client entry, in the browser |
| epic-stack-template | prisma/seed.ts::seed | tsx prisma/seed.ts, by prisma db seed or prisma migrate reset |
| remix.init | remix.init/index.js | module loaded by the project generator; it calls main of index.mjs |
| remix.init | remix.init/index.mjs::main | called by index.js with the root directory of the new project |

### scheduled

| what | at | every | runs_in |
| --- | --- | --- | --- |
| HTTP check of /resources/healthcheck | fly.toml:47 | 10s | Flyio |
| HTTP check of /litefs/health | fly.toml:58 | 30s | Flyio |
| TCP check of the internal port | fly.toml:42 | 15s | Flyio |

### event

| what | at | runs_in |
| --- | --- | --- |
| Deploy workflow, on a push to main or dev | .github/workflows/deploy.yml:3 | Github Actions |
| Deploy workflow, on a pull request (checks only) | .github/workflows/deploy.yml:7 | Github Actions |

### test

| module | at | runner |
| --- | --- | --- |
| epic-stack-template | app/routes/_auth/auth.$provider/callback.test.ts:34 | vitest |
| epic-stack-template | app/routes/_auth/forgot-password.test.ts:50 | vitest |
| epic-stack-template | app/routes/_auth/reset-password.test.ts:17 | vitest |
| epic-stack-template | app/routes/_auth/verify.test.ts:41 | vitest |
| epic-stack-template | app/routes/resources/theme-switch.test.ts:23 | vitest |
| epic-stack-template | app/routes/users/$username/index.test.tsx:16 | vitest |
| epic-stack-template | app/utils/auth.server.test.ts:7 | vitest |
| epic-stack-template | app/utils/headers.server.test.ts:5 | vitest |
| epic-stack-template | app/utils/misc.error-message.test.ts:6 | vitest |
| epic-stack-template | app/utils/misc.use-double-check.test.tsx:30 | vitest |
| epic-stack-template | app/utils/sentry-event-filters.test.ts:8 | vitest |
| epic-stack-template | tests/e2e/2fa.test.ts:5 | playwright |
| epic-stack-template | tests/e2e/error-boundary.test.ts:3 | playwright |
| epic-stack-template | tests/e2e/note-images.test.ts:6 | playwright |
| epic-stack-template | tests/e2e/notes.test.ts:5 | playwright |
| epic-stack-template | tests/e2e/onboarding.test.ts:48 | playwright |
| epic-stack-template | tests/e2e/passkey.test.ts:22 | playwright |
| epic-stack-template | tests/e2e/search.test.ts:3 | playwright |
| epic-stack-template | tests/e2e/settings-profile.test.ts:10 | playwright |
| epic-stack-template | tests/e2e/static-files.test.ts:3 | playwright |

## 10. Routes and their callers

| module | method | path | caller | handler | used_by | via |
| --- | --- | --- | --- | --- | --- | --- |
| epic-stack-template | GET | /login | app/root.tsx:214 | app/routes/_auth/login.tsx::loader |  |  |
| epic-stack-template | GET | / | app/root.tsx:239 | app/routes/_marketing/index.tsx::Index |  |  |
| epic-stack-template | GET | / | app/routes/$.tsx:39 | app/routes/_marketing/index.tsx::Index |  |  |
| epic-stack-template | HEAD | / | app/routes/resources/healthcheck.tsx:16 | app/routes/_marketing/index.tsx::Index |  |  |
| epic-stack-template | GET | /users | app/components/search-bar.tsx:33 | app/routes/users/index.tsx::loader |  |  |
| epic-stack-template | GET | /users | app/components/search-bar.tsx:27 | app/routes/users/index.tsx::loader |  |  |
| epic-stack-template | GET | /users/:username | app/components/user-dropdown.tsx:24 | app/routes/users/$username/index.tsx::loader |  |  |
| epic-stack-template | GET | /users/:username | app/components/user-dropdown.tsx:47 | app/routes/users/$username/index.tsx::loader |  |  |
| epic-stack-template | GET | /users/:username/notes | app/components/user-dropdown.tsx:54 | app/routes/users/$username/notes/index.tsx::NotesIndexRoute |  |  |
| epic-stack-template | POST | /logout | app/components/user-dropdown.tsx:60 | app/routes/_auth/logout.tsx::action |  |  |
| epic-stack-template | POST | /resources/theme-switch | app/routes/resources/theme-switch.tsx:81 | app/routes/resources/theme-switch.tsx::action |  |  |
| epic-stack-template | POST | /login | app/routes/_auth/login.tsx:114 | app/routes/_auth/login.tsx::action |  |  |
| epic-stack-template | GET | /forgot-password | app/routes/_auth/login.tsx:151 | app/routes/_auth/forgot-password.tsx::ForgotPasswordRoute |  |  |
| epic-stack-template | GET | /signup | app/routes/_auth/login.tsx:197 | app/routes/_auth/signup.tsx::loader |  |  |
| epic-stack-template | GET | /webauthn/authentication | app/routes/_auth/login.tsx:242 | app/routes/_auth/webauthn/authentication.ts::loader |  |  |
| epic-stack-template | POST | /webauthn/authentication | app/routes/_auth/login.tsx:251 | app/routes/_auth/webauthn/authentication.ts::action |  |  |
| epic-stack-template | POST | /auth/:provider | app/utils/connections.tsx:37 | app/routes/_auth/auth.$provider/index.ts::action | app/routes/_auth/login.tsx:186, app/routes/_auth/signup.tsx:178, app/routes/settings/profile/connections.tsx:138 |  |
| epic-stack-template | POST | /signup | app/routes/_auth/signup.tsx:149 | app/routes/_auth/signup.tsx::action |  |  |
| epic-stack-template | POST | /verify | app/routes/_auth/verify.tsx:100 | app/routes/_auth/verify.tsx::action |  |  |
| epic-stack-template | POST | /onboarding | app/routes/_auth/onboarding/index.tsx:163 | app/routes/_auth/onboarding/index.tsx::action |  |  |
| epic-stack-template | POST | /onboarding/:provider | app/routes/_auth/onboarding/$provider.tsx:194 | app/routes/_auth/onboarding/$provider.tsx::action |  |  |
| epic-stack-template | POST | /forgot-password | app/routes/_auth/forgot-password.tsx:143 | app/routes/_auth/forgot-password.tsx::action |  |  |
| epic-stack-template | GET | /login | app/routes/_auth/forgot-password.tsx:176 | app/routes/_auth/login.tsx::loader |  |  |
| epic-stack-template | POST | /reset-password | app/routes/_auth/reset-password.tsx:108 | app/routes/_auth/reset-password.tsx::action |  |  |
| epic-stack-template | GET | /admin/cache | app/routes/admin/cache/index.tsx:103 | app/routes/admin/cache/index.tsx::loader |  |  |
| epic-stack-template | GET | /admin/cache | app/routes/admin/cache/index.tsx:96 | app/routes/admin/cache/index.tsx::loader |  |  |
| epic-stack-template | POST | /admin/cache | app/routes/admin/cache/index.tsx:211 | app/routes/admin/cache/index.tsx::action |  |  |
| epic-stack-template | GET | /admin/cache/lru/:cacheKey | app/routes/admin/cache/index.tsx:227 | app/routes/admin/cache/lru.$cacheKey.ts::loader |  |  |
| epic-stack-template | GET | /admin/cache/sqlite/:cacheKey | app/routes/admin/cache/index.tsx:227 | app/routes/admin/cache/sqlite.$cacheKey.ts::loader |  |  |
| epic-stack-template | POST | /admin/cache/sqlite | app/routes/admin/cache/sqlite.server.ts:25 | app/routes/admin/cache/sqlite.server.ts::action |  |  |
| epic-stack-template | GET | /users/:username | app/routes/settings/profile/_layout.tsx:57 | app/routes/users/$username/index.tsx::loader |  |  |
| epic-stack-template | GET | /settings/profile/photo | app/routes/settings/profile/index.tsx:120 | app/routes/settings/profile/photo.tsx::loader |  |  |
| epic-stack-template | GET | /settings/profile/change-email | app/routes/settings/profile/index.tsx:134 | app/routes/settings/profile/change-email.tsx::loader |  |  |
| epic-stack-template | GET | /settings/profile/two-factor | app/routes/settings/profile/index.tsx:141 | app/routes/settings/profile/two-factor/index.tsx::loader |  |  |
| epic-stack-template | GET | /settings/profile/password | app/routes/settings/profile/index.tsx:150 | app/routes/settings/profile/password.tsx::loader |  |  |
| epic-stack-template | GET | /settings/profile/password/create | app/routes/settings/profile/index.tsx:150 | app/routes/settings/profile/password_.create.tsx::loader |  |  |
| epic-stack-template | GET | /settings/profile/connections | app/routes/settings/profile/index.tsx:157 | app/routes/settings/profile/connections.tsx::loader |  |  |
| epic-stack-template | GET | /settings/profile/passkeys | app/routes/settings/profile/index.tsx:162 | app/routes/settings/profile/passkeys.tsx::loader |  |  |
| epic-stack-template | GET | /resources/download-user-data | app/routes/settings/profile/index.tsx:170 | app/routes/resources/download-user-data.tsx::loader |  |  |
| epic-stack-template | POST | /settings/profile | app/routes/settings/profile/index.tsx:243 | app/routes/settings/profile/index.tsx::action |  |  |
| epic-stack-template | POST | /settings/profile | app/routes/settings/profile/index.tsx:311 | app/routes/settings/profile/index.tsx::action |  |  |
| epic-stack-template | POST | /settings/profile | app/routes/settings/profile/index.tsx:354 | app/routes/settings/profile/index.tsx::action |  |  |
| epic-stack-template | POST | /settings/profile/change-email | app/routes/settings/profile/change-email.tsx:125 | app/routes/settings/profile/change-email.tsx::action |  |  |
| epic-stack-template | POST | /settings/profile/connections | app/routes/settings/profile/connections.tsx:175 | app/routes/settings/profile/connections.tsx::action |  |  |
| epic-stack-template | GET | /webauthn/registration | app/routes/settings/profile/passkeys.tsx:101 | app/routes/_auth/webauthn/registration.ts::loader |  |  |
| epic-stack-template | POST | /webauthn/registration | app/routes/settings/profile/passkeys.tsx:109 | app/routes/_auth/webauthn/registration.ts::action |  |  |
| epic-stack-template | POST | /settings/profile/passkeys | app/routes/settings/profile/passkeys.tsx:168 | app/routes/settings/profile/passkeys.tsx::action |  |  |
| epic-stack-template | POST | /settings/profile/password | app/routes/settings/profile/password.tsx:141 | app/routes/settings/profile/password.tsx::action |  |  |
| epic-stack-template | GET | /settings/profile | app/routes/settings/profile/password.tsx:171 | app/routes/settings/profile/index.tsx::loader |  |  |
| epic-stack-template | POST | /settings/profile/password/create | app/routes/settings/profile/password_.create.tsx:104 | app/routes/settings/profile/password_.create.tsx::action |  |  |
| epic-stack-template | GET | /settings/profile | app/routes/settings/profile/password_.create.tsx:126 | app/routes/settings/profile/index.tsx::loader |  |  |
| epic-stack-template | POST | /settings/profile/photo | app/routes/settings/profile/photo.tsx:135 | app/routes/settings/profile/photo.tsx::action |  |  |
| epic-stack-template | GET | /settings/profile/two-factor/disable | app/routes/settings/profile/two-factor/index.tsx:55 | app/routes/settings/profile/two-factor/disable.tsx::loader |  |  |
| epic-stack-template | POST | /settings/profile/two-factor | app/routes/settings/profile/two-factor/index.tsx:75 | app/routes/settings/profile/two-factor/index.tsx::action |  |  |
| epic-stack-template | POST | /settings/profile/two-factor/verify | app/routes/settings/profile/two-factor/verify.tsx:168 | app/routes/settings/profile/two-factor/verify.tsx::action |  |  |
| epic-stack-template | POST | /settings/profile/two-factor/disable | app/routes/settings/profile/two-factor/disable.tsx:42 | app/routes/settings/profile/two-factor/disable.tsx::action |  |  |
| epic-stack-template | GET | /users/:username | app/routes/users/index.tsx:46 | app/routes/users/$username/index.tsx::loader |  |  |
| epic-stack-template | POST | /logout | app/routes/users/$username/index.tsx:73 | app/routes/_auth/logout.tsx::action |  |  |
| epic-stack-template | GET | /users/:username/notes | app/routes/users/$username/index.tsx:85 | app/routes/users/$username/notes/index.tsx::NotesIndexRoute |  |  |
| epic-stack-template | GET | /settings/profile | app/routes/users/$username/index.tsx:90 | app/routes/settings/profile/index.tsx::loader |  |  |
| epic-stack-template | GET | /users/:username/notes | app/routes/users/$username/index.tsx:97 | app/routes/users/$username/notes/index.tsx::NotesIndexRoute |  |  |
| epic-stack-template | GET | /users/:username | app/routes/users/$username/notes/_layout.tsx:40 | app/routes/users/$username/index.tsx::loader |  |  |
| epic-stack-template | GET | /users/:username/notes/new | app/routes/users/$username/notes/_layout.tsx:58 | app/routes/users/$username/notes/new.tsx::loader |  |  |
| epic-stack-template | GET | /users/:username/notes/:noteId | app/routes/users/$username/notes/_layout.tsx:70 | app/routes/users/$username/notes/$noteId.tsx::loader |  |  |
| epic-stack-template | GET | /users/:username/notes/:noteId/edit | app/routes/users/$username/notes/$noteId.tsx:159 | app/routes/users/$username/notes/$noteId_.edit.tsx::loader |  |  |
| epic-stack-template | POST | /users/:username/notes/:noteId | app/routes/users/$username/notes/$noteId.tsx:186 | app/routes/users/$username/notes/$noteId.tsx::action |  |  |
| epic-stack-template | POST | /users/:username/notes/new | app/routes/users/$username/notes/+shared/note-editor.tsx:80 | app/routes/users/$username/notes/+shared/note-editor.server.tsx::action |  |  |
| epic-stack-template | POST | /users/:username/notes/:noteId/edit | app/routes/users/$username/notes/+shared/note-editor.tsx:80 | app/routes/users/$username/notes/+shared/note-editor.server.tsx::action |  |  |
| epic-stack-template | GET | /resources/images | app/routes/users/$username/notes/$noteId.tsx:128 | app/routes/resources/images.tsx::loader |  |  |
| epic-stack-template | GET | /resources/images | app/routes/users/$username/notes/$noteId.tsx:130 | app/routes/resources/images.tsx::loader |  |  |
| epic-stack-template | GET | /resources/images | app/routes/users/$username/notes/_layout.tsx:44 | app/routes/resources/images.tsx::loader |  |  |
| epic-stack-template | GET | /resources/images | app/routes/users/$username/notes/+shared/note-editor.tsx:206 | app/routes/resources/images.tsx::loader |  |  |
| epic-stack-template | GET | /resources/images | app/routes/users/$username/index.tsx:53 | app/routes/resources/images.tsx::loader |  |  |
| epic-stack-template | GET | /resources/images | app/routes/users/index.tsx:52 | app/routes/resources/images.tsx::loader |  |  |
| epic-stack-template | GET | /resources/images | app/routes/settings/profile/index.tsx:106 | app/routes/resources/images.tsx::loader |  |  |
| epic-stack-template | GET | /resources/images | app/routes/settings/profile/photo.tsx:146 | app/routes/resources/images.tsx::loader |  |  |
| epic-stack-template | GET | /resources/images | app/components/user-dropdown.tsx:33 | app/routes/resources/images.tsx::loader |  |  |
| epic-stack-template | GET | /resources/healthcheck | fly.toml:50 | app/routes/resources/healthcheck.tsx::loader |  |  |
| epic-stack-template | GET | / | app/utils/auth.server.ts:40 | app/routes/_marketing/index.tsx::Index |  | redirect |
| epic-stack-template | GET | / | app/utils/auth.server.ts:72 | app/routes/_marketing/index.tsx::Index |  | redirect |
| epic-stack-template | GET | / | app/routes/_auth/logout.tsx:6 | app/routes/_marketing/index.tsx::Index |  | redirect |
| epic-stack-template | GET | / | app/routes/settings/profile/index.tsx:341 | app/routes/_marketing/index.tsx::Index |  | redirect |
| epic-stack-template | GET | / | app/root.tsx:106 | app/routes/_marketing/index.tsx::Index |  | redirect |
| epic-stack-template | GET | /login | app/utils/auth.server.ts:64 | app/routes/_auth/login.tsx::loader |  | redirect |
| epic-stack-template | GET | /login | app/routes/_auth/auth.$provider/index.ts:10 | app/routes/_auth/login.tsx::loader |  | redirect |
| epic-stack-template | GET | /login | app/routes/_auth/auth.$provider/callback.ts:58 | app/routes/_auth/login.tsx::loader |  | redirect |
| epic-stack-template | GET | /login | app/routes/_auth/login.server.ts:109 | app/routes/_auth/login.tsx::loader |  | redirect |
| epic-stack-template | GET | /login | app/routes/_auth/login.server.ts:116 | app/routes/_auth/login.tsx::loader |  | redirect |
| epic-stack-template | GET | /login | app/routes/_auth/login.server.ts:134 | app/routes/_auth/login.tsx::loader |  | redirect |
| epic-stack-template | GET | /login | app/routes/_auth/reset-password.tsx:35 | app/routes/_auth/login.tsx::loader |  | redirect |
| epic-stack-template | GET | /login | app/routes/_auth/reset-password.tsx:71 | app/routes/_auth/login.tsx::loader |  | redirect |
| epic-stack-template | GET | /login | app/routes/settings/profile/change-email.tsx:43 | app/routes/_auth/login.tsx::loader |  | redirect |
| epic-stack-template | GET | /login | app/routes/me.tsx:16 | app/routes/_auth/login.tsx::loader |  | redirect |
| epic-stack-template | GET | /users/:username | app/routes/me.tsx:18 | app/routes/users/$username/index.tsx::loader |  | redirect |
| epic-stack-template | GET | /signup | app/routes/_auth/onboarding/index.tsx:51 | app/routes/_auth/signup.tsx::loader |  | redirect |
| epic-stack-template | GET | /signup | app/routes/_auth/onboarding/$provider.tsx:73 | app/routes/_auth/signup.tsx::loader |  | redirect |
| epic-stack-template | GET | /verify | app/routes/_auth/login.server.ts:49 | app/routes/_auth/verify.tsx::VerifyRoute |  | redirect |
| epic-stack-template | GET | /verify | app/routes/_auth/verify.server.ts:69 | app/routes/_auth/verify.tsx::VerifyRoute |  | redirect |
| epic-stack-template | GET | /verify | app/routes/_auth/signup.tsx:80 | app/routes/_auth/verify.tsx::VerifyRoute |  | redirect |
| epic-stack-template | GET | /verify | app/routes/_auth/forgot-password.tsx:80 | app/routes/_auth/verify.tsx::VerifyRoute |  | redirect |
| epic-stack-template | GET | /verify | app/routes/settings/profile/change-email.tsx:89 | app/routes/_auth/verify.tsx::VerifyRoute |  | redirect |
| epic-stack-template | GET | /verify | app/routes/_auth/signup.tsx:76 | app/routes/_auth/verify.tsx::VerifyRoute |  | link in the e-mail |
| epic-stack-template | GET | /verify | app/routes/_auth/forgot-password.tsx:75 | app/routes/_auth/verify.tsx::VerifyRoute |  | link in the e-mail |
| epic-stack-template | GET | /verify | app/routes/settings/profile/change-email.tsx:83 | app/routes/_auth/verify.tsx::VerifyRoute |  | link in the e-mail |
| epic-stack-template | GET | /onboarding | app/routes/_auth/onboarding/index.server.ts:14 | app/routes/_auth/onboarding/index.tsx::loader |  | redirect |
| epic-stack-template | GET | /reset-password | app/routes/_auth/reset-password.server.ts:29 | app/routes/_auth/reset-password.tsx::loader |  | redirect |
| epic-stack-template | GET | /onboarding/:provider | app/routes/_auth/auth.$provider/callback.ts:172 | app/routes/_auth/onboarding/$provider.tsx::loader |  | redirect |
| epic-stack-template | GET | /auth/:provider/callback | app/utils/providers/github.server.ts:154 | app/routes/_auth/auth.$provider/callback.ts::loader |  | redirect |
| epic-stack-template | GET | /settings/profile/connections | app/routes/_auth/auth.$provider/callback.ts:85 | app/routes/settings/profile/connections.tsx::loader |  | redirect |
| epic-stack-template | GET | /settings/profile/connections | app/routes/_auth/auth.$provider/callback.ts:94 | app/routes/settings/profile/connections.tsx::loader |  | redirect |
| epic-stack-template | GET | /settings/profile/connections | app/routes/_auth/auth.$provider/callback.ts:114 | app/routes/settings/profile/connections.tsx::loader |  | redirect |
| epic-stack-template | GET | /settings/profile | app/routes/settings/profile/change-email.server.tsx:57 | app/routes/settings/profile/index.tsx::loader |  | redirect |
| epic-stack-template | GET | /settings/profile | app/routes/settings/profile/password.tsx:115 | app/routes/settings/profile/index.tsx::loader |  | redirect |
| epic-stack-template | GET | /settings/profile | app/routes/settings/profile/password_.create.tsx:85 | app/routes/settings/profile/index.tsx::loader |  | redirect |
| epic-stack-template | GET | /settings/profile | app/routes/settings/profile/photo.tsx:95 | app/routes/settings/profile/index.tsx::loader |  | redirect |
| epic-stack-template | GET | /settings/profile | app/routes/settings/profile/photo.tsx:106 | app/routes/settings/profile/index.tsx::loader |  | redirect |
| epic-stack-template | GET | /settings/profile/password/create | app/routes/settings/profile/password.tsx:50 | app/routes/settings/profile/password_.create.tsx::loader |  | redirect |
| epic-stack-template | GET | /settings/profile/password | app/routes/settings/profile/password_.create.tsx:33 | app/routes/settings/profile/password.tsx::loader |  | redirect |
| epic-stack-template | GET | /settings/profile/two-factor/verify | app/routes/settings/profile/two-factor/index.tsx:40 | app/routes/settings/profile/two-factor/verify.tsx::loader |  | redirect |
| epic-stack-template | GET | /settings/profile/two-factor | app/routes/settings/profile/two-factor/verify.tsx:53 | app/routes/settings/profile/two-factor/index.tsx::loader |  | redirect |
| epic-stack-template | GET | /settings/profile/two-factor | app/routes/settings/profile/two-factor/verify.tsx:106 | app/routes/settings/profile/two-factor/index.tsx::loader |  | redirect |
| epic-stack-template | GET | /settings/profile/two-factor | app/routes/settings/profile/two-factor/verify.tsx:115 | app/routes/settings/profile/two-factor/index.tsx::loader |  | redirect |
| epic-stack-template | GET | /settings/profile/two-factor | app/routes/settings/profile/two-factor/disable.tsx:30 | app/routes/settings/profile/two-factor/index.tsx::loader |  | redirect |
| epic-stack-template | GET | /users/:username/notes | app/routes/users/$username/notes/$noteId.tsx:85 | app/routes/users/$username/notes/index.tsx::NotesIndexRoute |  | redirect |
| epic-stack-template | GET | /users/:username/notes/:noteId | app/routes/users/$username/notes/+shared/note-editor.server.tsx:128 | app/routes/users/$username/notes/$noteId.tsx::loader |  | redirect |
| epic-stack-template | GET | /users | app/routes/users/index.tsx:14 | app/routes/users/index.tsx::loader |  | redirect |
| epic-stack-template | GET | /admin/cache | app/routes/admin/cache/index.tsx:40 | app/routes/admin/cache/index.tsx::loader |  | redirect |

## 11. Calls to external services

| method | path | to | what | caller | through |
| --- | --- | --- | --- | --- | --- |
| POST | /emails | resend | sender, recipient, subject, HTML and text of an e-mail; bearer key | app/utils/email.server.ts:55 |  |
| GET | /user | github.oauth | the profile of the person signing in; their access token | app/utils/providers/github.server.ts:64 |  |
| GET | /user/emails | github.oauth | the e-mails of the person signing in, for the verified primary one; their access token | app/utils/providers/github.server.ts:74 |  |
|  |  | github.oauth | authorization redirect and token exchange, inside remix-auth-github | app/utils/providers/github.server.ts:55 |  |
| GET | /user/{providerId} | github | the login name of a connected account; the token of the environment | app/utils/providers/github.server.ts:115 |  |
| GET | /range/{prefix} | Pwned Passwords | the hash suffixes of a five-character SHA-1 prefix; one second of timeout | app/utils/auth.server.ts:275 |  |
| PUT | /{bucket}/{key} | tigris | an uploaded image, with an AWS Signature V4 | app/utils/storage.server.ts:14 | app/utils/storage.server.ts:12 |
| GET | /{bucket}/{key} | tigris | the original of an image; the request is made by openimg | app/routes/resources/images.tsx:47 |  |
|  |  | sentry | server errors, traces and profiles, by the SDK | server/utils/monitoring.ts:10 |  |
|  |  | sentry | browser errors, traces, profiles and session replays, by the SDK | app/utils/monitoring.client.tsx:4 |  |
|  |  | sentry | release and source maps of a production build, when SENTRY_AUTH_TOKEN is set | vite.config.ts:73 |  |
|  |  | sentry | end of a production build, when SENTRY_AUTH_TOKEN is set | react-router.config.ts:18 |  |
|  |  | consul | lease of the primary, by LiteFS | other/litefs.yml:28 |  |
| GET | /repos/epicweb-dev/epic-stack/commits/main | github | the latest commit of the template | remix.init/index.mjs:19 |  |
| POST | /graphql | flyio | the regions of Fly.io, with the token of the fly command | remix.init/index.mjs:355 |  |
|  |  | flyio | fly apps create, and the fly commands for secrets, volumes and deployment after it | remix.init/index.mjs:197 |  |
|  |  | consul | fly consul attach | remix.init/index.mjs:215 |  |
|  |  | tigris | fly storage create | remix.init/index.mjs:222 |  |
|  |  | flyio | flyctl deploy --build-only: builds and pushes the production image (the staging one at line 170) | .github/workflows/deploy.yml:182 |  |
|  |  | flyio | flyctl deploy --image: releases the production image (the staging one at line 217) | .github/workflows/deploy.yml:226 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | through |
| --- | --- | --- | --- | --- | --- | --- |
| sqlite/User | sqlite table (Prisma) | prisma/schema.prisma:14, prisma/migrations/20250221233640_init/migration.sql:2 | entità | app/utils/auth.server.ts::signup, app/utils/auth.server.ts::signupWithConnection, app/routes/settings/profile/change-email.server.tsx::handleVerification, app/routes/settings/profile/index.tsx::profileUpdateAction, app/routes/settings/profile/index.tsx::deleteDataAction, prisma/seed.ts::seed | app/root.tsx::loader, app/utils/auth.server.ts::verifyUserPassword, app/utils/permissions.server.ts::requireUserWithPermission, app/utils/permissions.server.ts::requireUserWithRole, app/routes/me.tsx::loader, app/routes/users/index.tsx::loader, app/routes/users/$username/index.tsx::loader, app/routes/users/$username/notes/_layout.tsx::loader, app/routes/_auth/signup.tsx::action, app/routes/_auth/forgot-password.tsx::action, app/routes/_auth/reset-password.server.ts::handleVerification, app/routes/_auth/onboarding/index.tsx::action, app/routes/_auth/onboarding/$provider.tsx::action, app/routes/_auth/auth.$provider/callback.ts::loader, app/routes/_auth/webauthn/authentication.ts::action, app/routes/_auth/webauthn/registration.ts::loader, app/routes/settings/profile/_layout.tsx::loader, app/routes/settings/profile/index.tsx::loader, app/routes/settings/profile/index.tsx::profileUpdateAction, app/routes/settings/profile/change-email.tsx::loader, app/routes/settings/profile/change-email.tsx::action, app/routes/settings/profile/change-email.server.tsx::handleVerification, app/routes/settings/profile/connections.tsx::userCanDeleteConnections, app/routes/settings/profile/photo.tsx::loader, app/routes/settings/profile/two-factor/verify.tsx::loader, app/routes/resources/download-user-data.tsx::loader |  |
| sqlite/Note | sqlite table (Prisma) | prisma/schema.prisma:32, prisma/migrations/20250221233640_init/migration.sql:12 | entità | app/routes/users/$username/notes/+shared/note-editor.server.tsx::action, app/routes/users/$username/notes/$noteId.tsx::action, prisma/seed.ts::seed | app/routes/users/$username/notes/_layout.tsx::loader, app/routes/users/$username/notes/$noteId.tsx::loader, app/routes/users/$username/notes/$noteId.tsx::action, app/routes/users/$username/notes/$noteId_.edit.tsx::loader, app/routes/users/$username/notes/+shared/note-editor.server.tsx::action, app/routes/users/index.tsx::loader, app/routes/resources/download-user-data.tsx::loader |  |
| sqlite/NoteImage | sqlite table (Prisma) | prisma/schema.prisma:51, prisma/migrations/20250221233640_init/migration.sql:23 | entità | app/routes/users/$username/notes/+shared/note-editor.server.tsx::action, prisma/seed.ts::seed | app/routes/users/$username/notes/$noteId.tsx::loader, app/routes/users/$username/notes/$noteId_.edit.tsx::loader, app/routes/resources/download-user-data.tsx::loader |  |
| sqlite/UserImage | sqlite table (Prisma) | prisma/schema.prisma:66, prisma/migrations/20250221233640_init/migration.sql:34 | entità | app/utils/auth.server.ts::signupWithConnection, app/routes/settings/profile/photo.tsx::action, prisma/seed.ts::seed | app/root.tsx::loader, app/routes/users/index.tsx::loader, app/routes/users/$username/index.tsx::loader, app/routes/users/$username/notes/_layout.tsx::loader, app/routes/settings/profile/index.tsx::loader, app/routes/settings/profile/photo.tsx::loader, app/routes/resources/download-user-data.tsx::loader |  |
| sqlite/Password | sqlite table (Prisma) | prisma/schema.prisma:78, prisma/migrations/20250221233640_init/migration.sql:45 | entità | app/utils/auth.server.ts::signup, app/utils/auth.server.ts::resetUserPassword, app/routes/settings/profile/password.tsx::action, app/routes/settings/profile/password_.create.tsx::action, prisma/seed.ts::seed | app/utils/auth.server.ts::verifyUserPassword, app/routes/settings/profile/index.tsx::loader, app/routes/settings/profile/password.tsx::requirePassword, app/routes/settings/profile/password_.create.tsx::requireNoPassword, app/routes/settings/profile/connections.tsx::userCanDeleteConnections |  |
| sqlite/Session | sqlite table (Prisma) | prisma/schema.prisma:85, prisma/migrations/20250221233640_init/migration.sql:52 | entità | app/utils/auth.server.ts::login, app/utils/auth.server.ts::signup, app/utils/auth.server.ts::signupWithConnection, app/utils/auth.server.ts::logout, app/utils/auth.server.ts::resetUserPassword, app/routes/_auth/auth.$provider/callback.ts::makeSession, app/routes/_auth/webauthn/authentication.ts::action, app/routes/settings/profile/index.tsx::signOutOfSessionsAction | app/utils/auth.server.ts::getUserId, app/routes/_auth/login.server.ts::handleVerification, app/routes/settings/profile/index.tsx::loader, app/routes/resources/download-user-data.tsx::loader |  |
| sqlite/Permission | sqlite table (Prisma), filled by the migration | prisma/schema.prisma:99, prisma/migrations/20250221233640_init/migration.sql:62 | entità | prisma/migrations/20250221233640_init/migration.sql:240 | app/root.tsx::loader, app/utils/permissions.server.ts::requireUserWithPermission |  |
| sqlite/Role | sqlite table (Prisma), filled by the migration; joined to users and permissions by _RoleToUser and _PermissionToRole | prisma/schema.prisma:114, prisma/migrations/20250221233640_init/migration.sql:73 | entità | prisma/migrations/20250221233640_init/migration.sql:257 | app/root.tsx::loader, app/utils/permissions.server.ts::requireUserWithPermission, app/utils/permissions.server.ts::requireUserWithRole, app/routes/resources/download-user-data.tsx::loader |  |
| sqlite/_RoleToUser | sqlite join table (Prisma) | prisma/migrations/20250221233640_init/migration.sql:131 | entità | app/utils/auth.server.ts::signup, app/utils/auth.server.ts::signupWithConnection, prisma/seed.ts::seed | app/root.tsx::loader, app/utils/permissions.server.ts::requireUserWithPermission, app/utils/permissions.server.ts::requireUserWithRole |  |
| sqlite/_PermissionToRole | sqlite join table (Prisma), filled by the migration | prisma/migrations/20250221233640_init/migration.sql:123 | entità | prisma/migrations/20250221233640_init/migration.sql:260 | app/root.tsx::loader, app/utils/permissions.server.ts::requireUserWithPermission |  |
| sqlite/Verification | sqlite table (Prisma) | prisma/schema.prisma:126, prisma/migrations/20250221233640_init/migration.sql:82 | entità | app/routes/_auth/verify.server.ts::prepareVerification, app/routes/_auth/verify.server.ts::validateRequest, app/routes/settings/profile/two-factor/index.tsx::action, app/routes/settings/profile/two-factor/verify.tsx::action, app/routes/settings/profile/two-factor/disable.tsx::action | app/routes/_auth/verify.server.ts::isCodeValid, app/routes/_auth/login.server.ts::handleNewSession, app/routes/_auth/login.server.ts::shouldRequestTwoFA, app/routes/settings/profile/index.tsx::loader, app/routes/settings/profile/two-factor/index.tsx::loader, app/routes/settings/profile/two-factor/verify.tsx::loader |  |
| sqlite/Connection | sqlite table (Prisma) | prisma/schema.prisma:157, prisma/migrations/20250221233640_init/migration.sql:96 | entità | app/utils/auth.server.ts::signupWithConnection, app/routes/_auth/auth.$provider/callback.ts::loader, app/routes/settings/profile/connections.tsx::action, prisma/seed.ts::seed | app/routes/_auth/auth.$provider/callback.ts::loader, app/routes/settings/profile/connections.tsx::loader, app/routes/settings/profile/connections.tsx::userCanDeleteConnections |  |
| sqlite/Passkey | sqlite table (Prisma) | prisma/schema.prisma:171, prisma/migrations/20250221233640_init/migration.sql:107 | entità | app/routes/_auth/webauthn/registration.ts::action, app/routes/_auth/webauthn/authentication.ts::action, app/routes/settings/profile/passkeys.tsx::action | app/routes/_auth/webauthn/registration.ts::loader, app/routes/_auth/webauthn/registration.ts::action, app/routes/_auth/webauthn/authentication.ts::action, app/routes/settings/profile/passkeys.tsx::loader |  |
| sqlite-cache/cache | table of the SQLite file CACHE_DATABASE_PATH, opened with node:sqlite | app/utils/cache.server.ts:42 | entità | app/utils/cache.server.ts::cache.set, app/utils/cache.server.ts::cache.delete | app/utils/cache.server.ts::cache.get, app/utils/cache.server.ts::getAllCacheKeys, app/utils/cache.server.ts::searchCacheKeys | `{"writes": ["app/utils/providers/github.server.ts::GitHubProvider.resolveConnectionData", "app/routes/admin/cache/index.tsx::action", "app/routes/admin/cache/sqlite.server.ts::action"], "reads": ["app/utils/providers/github.server.ts::GitHubProvider.resolveConnectionData", "app/routes/admin/cache/index.tsx::loader", "app/routes/admin/cache/sqlite.$cacheKey.ts::loader"]}` |
| memory/lru | in-memory LRUCache of at most 5000 entries | app/utils/cache.server.ts:73 | altro | app/utils/cache.server.ts::lruCache.set, app/utils/cache.server.ts::lruCache.delete | app/utils/cache.server.ts::lruCache.get, app/utils/cache.server.ts::getAllCacheKeys, app/utils/cache.server.ts::searchCacheKeys | `{"writes": ["app/routes/admin/cache/index.tsx::action"], "reads": ["app/routes/admin/cache/index.tsx::loader", "app/routes/admin/cache/lru.$cacheKey.ts::loader"]}` |
| cookies/en_session | signed cookie session | app/utils/session.server.ts:5 | entità | app/routes/_auth/login.server.ts::handleNewSession, app/routes/_auth/login.server.ts::handleVerification, app/routes/_auth/onboarding/index.tsx::action, app/routes/_auth/onboarding/$provider.tsx::action, app/utils/auth.server.ts::logout, app/utils/auth.server.ts::getUserId | app/utils/auth.server.ts::getUserId, app/utils/auth.server.ts::logout, app/routes/_auth/login.server.ts::handleVerification, app/routes/_auth/login.server.ts::shouldRequestTwoFA, app/routes/settings/profile/index.tsx::signOutOfSessionsAction |  |
| cookies/en_verification | signed cookie session, ten minutes | app/utils/verification.server.ts:5 | entità | app/routes/_auth/login.server.ts::handleNewSession, app/routes/_auth/login.server.ts::handleVerification, app/routes/_auth/onboarding/index.server.ts::handleVerification, app/routes/_auth/onboarding/index.tsx::action, app/routes/_auth/onboarding/$provider.tsx::action, app/routes/_auth/reset-password.server.ts::handleVerification, app/routes/_auth/reset-password.tsx::action, app/routes/_auth/auth.$provider/callback.ts::loader, app/routes/settings/profile/change-email.tsx::action, app/routes/settings/profile/change-email.server.tsx::handleVerification | app/routes/_auth/login.server.ts::handleVerification, app/routes/_auth/login.server.ts::shouldRequestTwoFA, app/routes/_auth/onboarding/index.tsx::requireOnboardingEmail, app/routes/_auth/onboarding/$provider.tsx::requireData, app/routes/_auth/onboarding/$provider.tsx::loader, app/routes/_auth/reset-password.tsx::requireResetPasswordUsername, app/routes/settings/profile/change-email.server.tsx::handleVerification |  |
| cookies/en_toast | signed cookie session | app/utils/toast.server.ts:20 | entità | app/utils/toast.server.ts::createToastHeaders, app/utils/toast.server.ts::getToast | app/utils/toast.server.ts::getToast | `{"reads": ["app/root.tsx::loader"]}` |
| cookies/en_theme | cookie, one year | app/utils/theme.server.ts:3 | entità | app/utils/theme.server.ts::setTheme | app/utils/theme.server.ts::getTheme | `{"writes": ["app/routes/resources/theme-switch.tsx::action"], "reads": ["app/root.tsx::loader"]}` |
| cookies/webauthn-challenge | signed cookie, two hours | app/routes/_auth/webauthn/utils.server.ts:9 | entità | app/routes/_auth/webauthn/authentication.ts::loader, app/routes/_auth/webauthn/authentication.ts::action, app/routes/_auth/webauthn/registration.ts::loader, app/routes/_auth/webauthn/registration.ts::action | app/routes/_auth/webauthn/authentication.ts::action, app/routes/_auth/webauthn/registration.ts::action |  |
| cookies/redirectTo | cookie, ten minutes | app/utils/redirect-cookie.server.ts:3 | entità | app/utils/redirect-cookie.server.ts::getRedirectCookieHeader, app/utils/redirect-cookie.server.ts::destroyRedirectToHeader | app/utils/redirect-cookie.server.ts::getRedirectCookieValue | `{"writes": ["app/routes/_auth/auth.$provider/index.ts::action", "app/routes/_auth/auth.$provider/callback.ts::loader"], "reads": ["app/routes/_auth/auth.$provider/callback.ts::loader"]}` |
| cookies/github | cookie with the OAuth code and state, ten minutes; written by the project only when the sign-in is mocked | app/utils/providers/github.server.ts:146 | entità | app/utils/providers/github.server.ts::GitHubProvider.handleMockAction |  |  |
| cookies/client hints | cookies of the colour scheme and of the time zone, set by an inline script of @epic-web/client-hints | app/utils/client-hints.tsx:15 | entità | app/utils/client-hints.tsx::ClientHintCheck | app/utils/client-hints.tsx::getHints | `{"reads": ["app/root.tsx::loader"]}` |
| page data/root | React Router loader data of the root route: user, requestInfo, ENV, toast, honeypot fields | app/root.tsx:111 | entità | app/root.tsx::loader | app/utils/user.ts::useOptionalUser, app/utils/request-info.ts::useOptionalRequestInfo, app/root.tsx::App, app/root.tsx::Layout, app/root.tsx::AppWithProviders |  |
| window/ENV | global of the browser: MODE, SENTRY_DSN and ALLOW_INDEXING | app/utils/env.server.ts:64, app/root.tsx:166 | entità | app/root.tsx::Document | app/entry.client.tsx:5, app/utils/monitoring.client.tsx:5, app/root.tsx:148 |  |
| tigris/objects | objects of the bucket BUCKET_NAME, users/{userId}/profile-images/* and users/{userId}/notes/{noteId}/images/* | app/utils/storage.server.ts:36, app/utils/storage.server.ts:48 | altro | app/utils/storage.server.ts::uploadProfileImage, app/utils/storage.server.ts::uploadNoteImage | app/utils/storage.server.ts::getSignedGetRequestInfo | `{"writes": ["app/utils/auth.server.ts::signupWithConnection", "app/routes/settings/profile/photo.tsx::action", "app/routes/users/$username/notes/+shared/note-editor.server.tsx::action"], "reads": ["app/routes/resources/images.tsx::loader"]}` |
| filesystem/optimized images | folder /data/images in production, ./tests/fixtures/openimg otherwise | app/routes/resources/images.tsx:13, app/routes/resources/images.tsx:21 | filesystem | app/routes/resources/images.tsx::loader | app/routes/resources/images.tsx::loader |  |
| filesystem/public | folders public and assets, read for an image without an object key | app/routes/resources/images.tsx:70, app/routes/resources/images.tsx:76 | filesystem |  | app/routes/resources/images.tsx::loader |  |
| filesystem/mock fixtures | folder tests/fixtures: email/*.json, uploaded/*, github/users.*.local.json, images/* | tests/mocks/utils.ts:7, tests/mocks/tigris.ts:12, tests/mocks/github.ts:13 | filesystem | tests/mocks/utils.ts::writeEmail, tests/mocks/tigris.ts::handlers, tests/mocks/github.ts::setGitHubUsers | tests/mocks/utils.ts::readEmail, tests/mocks/tigris.ts::handlers, tests/mocks/github.ts::getGitHubUsers |  |
| filesystem/test databases | tests/prisma/base.db, copied to tests/prisma/data.{pool}.db before each Vitest test | tests/setup/global-setup.ts:7, tests/setup/db-setup.ts:7 | filesystem | tests/setup/global-setup.ts::setup, tests/setup/db-setup.ts:22 | tests/setup/db-setup.ts:22 |  |

## 13. Configuration

| kind | declared_in | key | reads | value |
| --- | --- | --- | --- | --- |
|  | package.json:14, package.json:15, package.json:19, package.json:20, other/Dockerfile:7, other/Dockerfile:66, playwright.config.ts:39 | NODE_ENV | app/utils/env.server.ts:4, server/index.ts:12, server/app.ts:17, app/entry.server.tsx:26, react-router.config.ts:4, vite.config.ts:14, app/routes/resources/images.tsx:14, app/utils/honeypot.server.ts:4, app/utils/providers/github.server.ts:25, app/utils/session.server.ts:10, tests/mocks/index.ts:33 |  |
|  | package.json:14, package.json:20 | MOCKS | index.ts:19, app/utils/email.server.ts:43 |  |
|  | other/Dockerfile:65, playwright.config.ts:38 | PORT | server/index.ts:201, playwright.config.ts:4, app/utils/misc.tsx:101, other/litefs.yml:14 |  |
|  | other/Dockerfile:64 | INTERNAL_PORT | other/litefs.yml:13 |  |
|  | other/Dockerfile:58, .env.example:1 | LITEFS_DIR | other/Dockerfile:60, other/Dockerfile:63, other/Dockerfile:92, other/litefs.yml:5 |  |
|  | other/Dockerfile:59 | DATABASE_FILENAME | other/Dockerfile:60, other/litefs.yml:15 |  |
|  | other/Dockerfile:60, .env.example:2 | DATABASE_PATH | app/utils/env.server.ts:5, other/Dockerfile:61, other/litefs.yml:36 |  |
|  | other/Dockerfile:61, .env.example:3, tests/setup/db-setup.ts:9, tests/setup/global-setup.ts:33 | DATABASE_URL | prisma/schema.prisma:11, app/utils/env.server.ts:6, other/Dockerfile:71 |  |
|  | other/Dockerfile:62 | CACHE_DATABASE_FILENAME | other/Dockerfile:63 |  |
|  | other/Dockerfile:63, .env.example:4 | CACHE_DATABASE_PATH | app/utils/cache.server.ts:22, app/utils/env.server.ts:10, tests/setup/db-setup.ts:11, other/litefs.yml:40 |  |
|  |  | CACHE_DATABASE_URL | other/Dockerfile:73 |  |
|  | other/Dockerfile:68 | PRISMA_SCHEMA_DISABLE_ADVISORY_LOCK |  |  |
|  | tests/setup/global-setup.ts:35 | PRISMA_USER_CONSENT_FOR_DANGEROUS_AI_ACTION |  |  |
|  | .env.example:5, remix.init/index.mjs:58, remix.init/index.mjs:201, remix.init/index.mjs:203 | SESSION_SECRET | app/utils/env.server.ts:7, app/utils/session.server.ts:9, app/utils/toast.server.ts:24, app/utils/verification.server.ts:10, app/routes/_auth/webauthn/utils.server.ts:15 |  |
|  | .env.example:6, remix.init/index.mjs:201, remix.init/index.mjs:203 | HONEYPOT_SECRET | app/utils/env.server.ts:9, app/utils/honeypot.server.ts:5 |  |
|  | .env.example:11, other/Dockerfile:79, remix.init/index.mjs:201, remix.init/index.mjs:203 | INTERNAL_COMMAND_TOKEN | app/utils/env.server.ts:8, app/routes/admin/cache/sqlite.server.ts:24, app/routes/admin/cache/sqlite.server.ts:42 |  |
|  | .env.example:7 | RESEND_API_KEY | app/utils/env.server.ts:14, app/utils/email.server.ts:43, app/utils/email.server.ts:59 |  |
|  | .env.example:8 | SENTRY_DSN | app/utils/env.server.ts:12, app/utils/env.server.ts:67, server/index.ts:16, server/utils/monitoring.ts:11, app/entry.server.tsx:39, app/entry.server.tsx:77 |  |
|  | .github/workflows/deploy.yml:187, other/Dockerfile:51 | SENTRY_AUTH_TOKEN | vite.config.ts:72, vite.config.ts:95, react-router.config.ts:17 |  |
|  |  | SENTRY_ORG | vite.config.ts:96 |  |
|  |  | SENTRY_PROJECT | vite.config.ts:97 |  |
|  | other/Dockerfile:33, .github/workflows/deploy.yml:174, .github/workflows/deploy.yml:186 | COMMIT_SHA | vite.config.ts:100 |  |
|  | .env.example:15 | GITHUB_CLIENT_ID | app/utils/env.server.ts:16, app/utils/providers/github.server.ts:24, app/utils/providers/github.server.ts:57, tests/mocks/github.ts:132 |  |
|  | .env.example:16 | GITHUB_CLIENT_SECRET | app/utils/env.server.ts:17, app/utils/providers/github.server.ts:58 |  |
|  | .env.example:17 | GITHUB_TOKEN | app/utils/env.server.ts:19, app/utils/providers/github.server.ts:117 |  |
|  | .env.example:18 | GITHUB_REDIRECT_URI | app/utils/env.server.ts:18, app/utils/providers/github.server.ts:59 |  |
|  |  | ALLOWED_HOSTS | app/utils/env.server.ts:26, app/utils/misc.tsx:69 |  |
|  | .env.example:27, remix.init/index.mjs:201 | ALLOW_INDEXING | app/utils/env.server.ts:21, app/utils/env.server.ts:68, server/index.ts:15 |  |
|  | .env.example:30 | AWS_ACCESS_KEY_ID | app/utils/env.server.ts:29, app/utils/storage.server.ts:7, tests/mocks/tigris.ts:17 |  |
|  | .env.example:31 | AWS_SECRET_ACCESS_KEY | app/utils/env.server.ts:30, app/utils/storage.server.ts:8 |  |
|  | .env.example:32 | AWS_REGION | app/utils/env.server.ts:31, app/utils/storage.server.ts:9 |  |
|  | .env.example:33 | AWS_ENDPOINT_URL_S3 | app/utils/env.server.ts:32, app/utils/storage.server.ts:5, app/routes/resources/images.tsx:41, tests/mocks/tigris.ts:15 |  |
|  | .env.example:34 | BUCKET_NAME | app/utils/env.server.ts:33, app/utils/storage.server.ts:6, tests/mocks/tigris.ts:16 |  |
|  | other/Dockerfile:57 | FLY |  |  |
|  |  | FLY_APP_NAME | app/entry.server.tsx:35, app/entry.server.tsx:119, app/utils/misc.tsx:73, other/litefs.yml:25 |  |
|  |  | FLY_REGION | app/entry.server.tsx:34, app/entry.server.tsx:118, other/litefs.yml:23 |  |
|  | fly.toml:2 | PRIMARY_REGION | other/litefs.yml:23 |  |
|  |  | HOSTNAME | other/litefs.yml:25 |  |
|  |  | FLY_CONSUL_URL | other/litefs.yml:28 |  |
|  | .github/workflows/deploy.yml:177, .github/workflows/deploy.yml:190, .github/workflows/deploy.yml:221, .github/workflows/deploy.yml:229 | FLY_API_TOKEN |  |  |
|  | package.json:26 | CI | playwright.config.ts:12, playwright.config.ts:31 |  |
|  |  | PLAYWRIGHT_TEST_BASE_URL | server/index.ts:87 |  |
|  |  | VITEST | vite.config.ts:15, vite.config.ts:20 |  |
|  |  | VITEST_POOL_ID | tests/setup/db-setup.ts:6, tests/mocks/github.ts:18 |  |
|  | docs/getting-started.md:24 | SKIP_SETUP | remix.init/index.mjs:99 |  |
|  | docs/getting-started.md:25 | SKIP_FORMAT | remix.init/index.mjs:103 |  |
|  | docs/getting-started.md:26 | SKIP_DEPLOYMENT | remix.init/index.mjs:110 |  |
| framework configuration | react-router.config.ts:8 | ssr |  | yes |
| framework configuration | app/routes.ts:4 | routes |  | react-router-auto-routes |
| literal constant: the sender of every e-mail | app/utils/email.server.ts:34 | from | app/utils/email.server.ts:37 | hello@epicstack.dev |
| literal constant: thirty days in milliseconds | app/utils/auth.server.ts:14 | SESSION_EXPIRATION_TIME | app/utils/auth.server.ts:16 |  |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | runner | scope | needs | before | note | in_daodan | port | port_in | surface | interactive | whole_system | ports | also_in | shell | from_docs | configured_in | targets |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | epic-stack-template |  |  | . | npm, run, test, --, --coverage | ci | dichiarato | .github/workflows/deploy.yml:91 | npm run test -- --coverage | Runs the Vitest tests beside the code in app/ with coverage. | vitest | unit | `{"tools": [{"name": "node 22", "at": ".github/workflows/deploy.yml:79"}, {"name": "dependencies installed by bahmutov/npm-install", "at": ".github/workflows/deploy.yml:82"}], "files": [{"name": ".env", "at": ".github/workflows/deploy.yml:85"}], "env": [{"name": "DATABASE_URL", "at": "prisma/schema.prisma:11"}, {"name": "SESSION_SECRET", "at": "app/utils/session.server.ts:9"}, {"name": "HONEYPOT_SECRET", "at": "app/utils/honeypot.server.ts:5"}]}` | `[{"root": ".", "argv": ["cp", ".env.example", ".env"], "declared_in": ".github/workflows/deploy.yml:85"}, {"root": ".", "argv": ["npx", "prisma", "migrate", "deploy", "&&", "npx", "prisma", "generate", "--sql"], "declared_in": ".github/workflows/deploy.yml:88"}]` | The mocks of the external services and a SQLite copy per worker are set up by vite.config.ts:78 and 79: many of these tests reach the database through the actions. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | epic-stack-template | Web app |  | . | npx, playwright, test | ci | dichiarato | .github/workflows/deploy.yml:136 | npx playwright test | Runs the end-to-end tests in Chromium against the built app with the mocks on, which Playwright itself starts. | playwright | ui | `{"tools": [{"name": "node 22", "at": ".github/workflows/deploy.yml:107"}, {"name": "dependencies installed by bahmutov/npm-install", "at": ".github/workflows/deploy.yml:110"}, {"name": "Chromium of Playwright", "at": ".github/workflows/deploy.yml:113"}], "files": [{"name": ".env", "at": ".github/workflows/deploy.yml:102"}], "env": [{"name": "CI", "at": "playwright.config.ts:31"}, {"name": "DATABASE_PATH", "at": "app/utils/env.server.ts:5"}, {"name": "DATABASE_URL", "at": "app/utils/env.server.ts:6"}, {"name": "SESSION_SECRET", "at": "app/utils/env.server.ts:7"}, {"name": "INTERNAL_COMMAND_TOKEN", "at": "app/utils/env.server.ts:8"}, {"name": "HONEYPOT_SECRET", "at": "app/utils/env.server.ts:9"}, {"name": "CACHE_DATABASE_PATH", "at": "app/utils/env.server.ts:10"}, {"name": "AWS_ACCESS_KEY_ID", "at": "app/utils/env.server.ts:29"}, {"name": "AWS_SECRET_ACCESS_KEY", "at": "app/utils/env.server.ts:30"}, {"name": "AWS_REGION", "at": "app/utils/env.server.ts:31"}, {"name": "AWS_ENDPOINT_URL_S3", "at": "app/utils/env.server.ts:32"}, {"name": "BUCKET_NAME", "at": "app/utils/env.server.ts:33"}]}` | `[{"root": ".", "argv": ["cp", ".env.example", ".env"], "declared_in": ".github/workflows/deploy.yml:102"}, {"root": ".", "argv": ["npm", "run", "test:e2e:install"], "declared_in": ".github/workflows/deploy.yml:113"}, {"root": ".", "argv": ["npx", "prisma", "migrate", "deploy", "&&", "npx", "prisma", "generate", "--sql"], "declared_in": ".github/workflows/deploy.yml:116"}, {"root": ".", "argv": ["npx", "prisma", "migrate", "reset", "--force"], "declared_in": ".github/workflows/deploy.yml:130"}, {"root": ".", "argv": ["npm", "run", "build"], "declared_in": ".github/workflows/deploy.yml:133"}]` | The seeding step is skipped when the cached database is found (deploy.yml:129). Without CI the server started is npm run dev. | not measured | 3000 | playwright.config.ts:4 | web |  |  |  |  |  |  |  |  |
| tests | epic-stack-template |  |  | . | vitest | project | dichiarato | package.json:21 | "test": "vitest" | Runs the Vitest tests and, in a terminal, keeps watching. | vitest | unit | `{"files": [{"name": ".env", "at": "docs/testing.md:9"}], "commands": [{"name": "npx prisma generate --sql", "at": ".github/workflows/deploy.yml:88"}], "env": [{"name": "DATABASE_URL", "at": "prisma/schema.prisma:11"}, {"name": "SESSION_SECRET", "at": "app/utils/session.server.ts:9"}, {"name": "HONEYPOT_SECRET", "at": "app/utils/honeypot.server.ts:5"}]}` |  | Run as npm test; npm run test -- --run does not watch (package.json:29). | not measured |  |  |  | yes |  |  |  |  |  |  |  |
| tests | epic-stack-template |  |  | . | vitest, run, --coverage | project | dichiarato | package.json:22 | vitest run --coverage | Runs the Vitest tests once with coverage. | vitest | unit | `{"files": [{"name": ".env", "at": "docs/testing.md:9"}], "commands": [{"name": "npx prisma generate --sql", "at": ".github/workflows/deploy.yml:88"}], "env": [{"name": "DATABASE_URL", "at": "prisma/schema.prisma:11"}, {"name": "SESSION_SECRET", "at": "app/utils/session.server.ts:9"}, {"name": "HONEYPOT_SECRET", "at": "app/utils/honeypot.server.ts:5"}]}` |  | Run as npm run coverage. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | epic-stack-template | Web app |  | . | npm, run, test:e2e:dev, --silent | project | dichiarato | package.json:23 | npm run test:e2e:dev --silent | Forwards to the interactive end-to-end tests. | playwright | ui |  |  | Run as npm run test:e2e. | not measured | 3000 | playwright.config.ts:4 | web | yes |  |  |  |  |  |  |  |
| tests | epic-stack-template | Web app |  | . | playwright, test, --ui | project | dichiarato | package.json:24 | playwright test --ui | Opens Playwright's own window on the development server it starts. | playwright | ui | `{"files": [{"name": ".env", "at": "docs/testing.md:9"}], "tools": [{"name": "Chromium of Playwright", "at": "package.json:27"}], "commands": [{"name": "npx prisma migrate deploy && npx prisma generate --sql", "at": ".github/workflows/deploy.yml:116"}], "env": [{"name": "DATABASE_PATH", "at": "app/utils/env.server.ts:5"}, {"name": "DATABASE_URL", "at": "app/utils/env.server.ts:6"}, {"name": "SESSION_SECRET", "at": "app/utils/env.server.ts:7"}, {"name": "INTERNAL_COMMAND_TOKEN", "at": "app/utils/env.server.ts:8"}, {"name": "HONEYPOT_SECRET", "at": "app/utils/env.server.ts:9"}, {"name": "CACHE_DATABASE_PATH", "at": "app/utils/env.server.ts:10"}, {"name": "AWS_ACCESS_KEY_ID", "at": "app/utils/env.server.ts:29"}, {"name": "AWS_SECRET_ACCESS_KEY", "at": "app/utils/env.server.ts:30"}, {"name": "AWS_REGION", "at": "app/utils/env.server.ts:31"}, {"name": "AWS_ENDPOINT_URL_S3", "at": "app/utils/env.server.ts:32"}, {"name": "BUCKET_NAME", "at": "app/utils/env.server.ts:33"}]}` |  | Run as npm run test:e2e:dev. | not measured | 3000 | playwright.config.ts:4 | web | yes |  |  |  |  |  |  |  |
| tests | epic-stack-template | Web app |  | . | cross-env, CI=true, playwright, test | project | dichiarato | package.json:26 | cross-env CI=true playwright test | Runs the end-to-end tests without a window against the built app with the mocks on. | playwright | ui | `{"files": [{"name": ".env", "at": "docs/testing.md:9"}], "tools": [{"name": "Chromium of Playwright", "at": "package.json:27"}], "commands": [{"name": "npx prisma migrate deploy && npx prisma generate --sql", "at": ".github/workflows/deploy.yml:116"}], "env": [{"name": "DATABASE_PATH", "at": "app/utils/env.server.ts:5"}, {"name": "DATABASE_URL", "at": "app/utils/env.server.ts:6"}, {"name": "SESSION_SECRET", "at": "app/utils/env.server.ts:7"}, {"name": "INTERNAL_COMMAND_TOKEN", "at": "app/utils/env.server.ts:8"}, {"name": "HONEYPOT_SECRET", "at": "app/utils/env.server.ts:9"}, {"name": "CACHE_DATABASE_PATH", "at": "app/utils/env.server.ts:10"}, {"name": "AWS_ACCESS_KEY_ID", "at": "app/utils/env.server.ts:29"}, {"name": "AWS_SECRET_ACCESS_KEY", "at": "app/utils/env.server.ts:30"}, {"name": "AWS_REGION", "at": "app/utils/env.server.ts:31"}, {"name": "AWS_ENDPOINT_URL_S3", "at": "app/utils/env.server.ts:32"}, {"name": "BUCKET_NAME", "at": "app/utils/env.server.ts:33"}]}` | `[{"root": ".", "argv": ["npm", "run", "build"], "declared_in": "package.json:25"}]` | Run as npm run test:e2e:run, whose pre-script builds. | not measured | 3000 | playwright.config.ts:4 | web |  |  |  |  |  |  |  |  |
| starts | epic-stack-template | Web app |  | . | cross-env, NODE_ENV=development, MOCKS=true, node, index.ts | project | dichiarato | package.json:14 | NODE_ENV=development MOCKS=true node index.ts | Starts the Express server with the Vite development server inside it and the external services mocked. |  |  | `{"tools": [{"name": "node ^22.18.0", "at": "package.json:157"}], "files": [{"name": ".env", "at": "CONTRIBUTING.md:50"}], "commands": [{"name": "npx prisma migrate deploy", "at": "CONTRIBUTING.md:59"}, {"name": "npx prisma generate --sql", "at": "CONTRIBUTING.md:62"}], "env": [{"name": "DATABASE_PATH", "at": "app/utils/env.server.ts:5"}, {"name": "DATABASE_URL", "at": "app/utils/env.server.ts:6"}, {"name": "SESSION_SECRET", "at": "app/utils/env.server.ts:7"}, {"name": "INTERNAL_COMMAND_TOKEN", "at": "app/utils/env.server.ts:8"}, {"name": "HONEYPOT_SECRET", "at": "app/utils/env.server.ts:9"}, {"name": "CACHE_DATABASE_PATH", "at": "app/utils/env.server.ts:10"}, {"name": "AWS_ACCESS_KEY_ID", "at": "app/utils/env.server.ts:29"}, {"name": "AWS_SECRET_ACCESS_KEY", "at": "app/utils/env.server.ts:30"}, {"name": "AWS_REGION", "at": "app/utils/env.server.ts:31"}, {"name": "AWS_ENDPOINT_URL_S3", "at": "app/utils/env.server.ts:32"}, {"name": "BUCKET_NAME", "at": "app/utils/env.server.ts:33"}]}` |  | Run as npm run dev. Where port 3000 is taken it listens on the next free one (server/index.ts:203). | not measured | 3000 | server/index.ts:201 | web |  |  |  |  |  |  |  |  |
| starts | epic-stack-template | Web app |  | . | cross-env, NODE_ENV=development, node, index.ts | project | dichiarato | package.json:15 | cross-env NODE_ENV=development node index.ts | Starts the development server against the real external services. |  |  | `{"tools": [{"name": "node ^22.18.0", "at": "package.json:157"}], "files": [{"name": ".env", "at": "CONTRIBUTING.md:50"}], "services": [{"name": "Tigris", "at": "app/utils/storage.server.ts:5"}], "commands": [{"name": "npx prisma migrate deploy", "at": "CONTRIBUTING.md:59"}, {"name": "npx prisma generate --sql", "at": "CONTRIBUTING.md:62"}], "env": [{"name": "DATABASE_PATH", "at": "app/utils/env.server.ts:5"}, {"name": "DATABASE_URL", "at": "app/utils/env.server.ts:6"}, {"name": "SESSION_SECRET", "at": "app/utils/env.server.ts:7"}, {"name": "INTERNAL_COMMAND_TOKEN", "at": "app/utils/env.server.ts:8"}, {"name": "HONEYPOT_SECRET", "at": "app/utils/env.server.ts:9"}, {"name": "CACHE_DATABASE_PATH", "at": "app/utils/env.server.ts:10"}, {"name": "AWS_ACCESS_KEY_ID", "at": "app/utils/env.server.ts:29"}, {"name": "AWS_SECRET_ACCESS_KEY", "at": "app/utils/env.server.ts:30"}, {"name": "AWS_REGION", "at": "app/utils/env.server.ts:31"}, {"name": "AWS_ENDPOINT_URL_S3", "at": "app/utils/env.server.ts:32"}, {"name": "BUCKET_NAME", "at": "app/utils/env.server.ts:33"}]}` |  | Run as npm run dev:no-mocks. With the values of the template the sign-in with GitHub still ends in a mock redirect (GITHUB_CLIENT_ID begins with MOCK_), whose mock code then goes to the real GitHub. | not measured | 3000 | server/index.ts:201 | web |  |  |  |  |  |  |  |  |
| starts | epic-stack-template | Web app |  | . | cross-env, NODE_ENV=production, node, index.ts | project | dichiarato | package.json:19 | cross-env NODE_ENV=production node index.ts | Starts the built app in production mode. |  |  | `{"commands": [{"name": "npm run build", "at": "server/index.ts:198"}, {"name": "npx prisma migrate deploy", "at": "other/litefs.yml:32"}, {"name": "npx prisma generate --sql", "at": "other/litefs.yml:44"}], "services": [{"name": "Tigris", "at": "app/utils/storage.server.ts:5"}], "env": [{"name": "DATABASE_PATH", "at": "app/utils/env.server.ts:5"}, {"name": "DATABASE_URL", "at": "app/utils/env.server.ts:6"}, {"name": "SESSION_SECRET", "at": "app/utils/env.server.ts:7"}, {"name": "INTERNAL_COMMAND_TOKEN", "at": "app/utils/env.server.ts:8"}, {"name": "HONEYPOT_SECRET", "at": "app/utils/env.server.ts:9"}, {"name": "CACHE_DATABASE_PATH", "at": "app/utils/env.server.ts:10"}, {"name": "AWS_ACCESS_KEY_ID", "at": "app/utils/env.server.ts:29"}, {"name": "AWS_SECRET_ACCESS_KEY", "at": "app/utils/env.server.ts:30"}, {"name": "AWS_REGION", "at": "app/utils/env.server.ts:31"}, {"name": "AWS_ENDPOINT_URL_S3", "at": "app/utils/env.server.ts:32"}, {"name": "BUCKET_NAME", "at": "app/utils/env.server.ts:33"}]}` |  | Run as npm start. In the image PORT is 8081 (other/Dockerfile:65). If the port is taken it exits. | not measured | 3000 | server/index.ts:201 | web |  |  |  |  |  |  |  |  |
| starts | epic-stack-template | Web app |  | . | cross-env, NODE_ENV=production, MOCKS=true, node, index.ts | project | dichiarato | package.json:20 | NODE_ENV=production MOCKS=true node index.ts | Starts the built app with the external services mocked. |  |  | `{"commands": [{"name": "npm run build", "at": "server/index.ts:198"}, {"name": "npx prisma migrate deploy && npx prisma generate --sql", "at": ".github/workflows/deploy.yml:116"}], "files": [{"name": ".env", "at": ".github/workflows/deploy.yml:102"}], "env": [{"name": "DATABASE_PATH", "at": "app/utils/env.server.ts:5"}, {"name": "DATABASE_URL", "at": "app/utils/env.server.ts:6"}, {"name": "SESSION_SECRET", "at": "app/utils/env.server.ts:7"}, {"name": "INTERNAL_COMMAND_TOKEN", "at": "app/utils/env.server.ts:8"}, {"name": "HONEYPOT_SECRET", "at": "app/utils/env.server.ts:9"}, {"name": "CACHE_DATABASE_PATH", "at": "app/utils/env.server.ts:10"}, {"name": "AWS_ACCESS_KEY_ID", "at": "app/utils/env.server.ts:29"}, {"name": "AWS_SECRET_ACCESS_KEY", "at": "app/utils/env.server.ts:30"}, {"name": "AWS_REGION", "at": "app/utils/env.server.ts:31"}, {"name": "AWS_ENDPOINT_URL_S3", "at": "app/utils/env.server.ts:32"}, {"name": "BUCKET_NAME", "at": "app/utils/env.server.ts:33"}]}` |  | Run as npm run start:mocks; it needs the development dependencies, which hold MSW. In production mode the session cookie is Secure (app/utils/session.server.ts:10). | not measured | 3000 | server/index.ts:201 | web |  |  |  |  |  |  |  |  |
| starts | epic-stack-template | Web app |  | . | npm, run, start:mocks | project | dichiarato | playwright.config.ts:31 | npm run start:mocks | The server Playwright starts under CI. |  |  | `{"env": [{"name": "CI", "at": "playwright.config.ts:31"}]}` |  |  | not measured | 3000 | playwright.config.ts:4 | web |  |  |  |  |  |  |  |  |
| starts | epic-stack-template | Web app |  | . | npm, run, dev | project | dichiarato | playwright.config.ts:31 | npm run dev | The server Playwright starts outside CI, unless one already listens. |  |  |  |  |  | not measured | 3000 | playwright.config.ts:4 | web |  |  |  |  |  |  |  |  |
| starts |  | Web app |  | . | litefs, mount | project | dichiarato | other/Dockerfile:96 | CMD ["litefs", "mount"] | The command of the production image: LiteFS mounts the databases, runs the migrations, starts the app and proxies to it. |  |  | `{"services": [{"name": "Consul", "at": "other/litefs.yml:28"}, {"name": "Tigris", "at": "app/utils/storage.server.ts:5"}], "tools": [{"name": "fuse3 and sqlite3", "at": "other/Dockerfile:10"}, {"name": "litefs", "at": "other/Dockerfile:90"}], "files": [{"name": "/data volume", "at": "fly.toml:14"}], "env": [{"name": "LITEFS_DIR", "at": "other/litefs.yml:5"}, {"name": "INTERNAL_PORT", "at": "other/litefs.yml:13"}, {"name": "PORT", "at": "other/litefs.yml:14"}, {"name": "DATABASE_FILENAME", "at": "other/litefs.yml:15"}, {"name": "DATABASE_PATH", "at": "other/litefs.yml:36"}, {"name": "DATABASE_URL", "at": "app/utils/env.server.ts:6"}, {"name": "CACHE_DATABASE_PATH", "at": "other/litefs.yml:40"}, {"name": "INTERNAL_COMMAND_TOKEN", "at": "app/utils/env.server.ts:8"}, {"name": "FLY_CONSUL_URL", "at": "other/litefs.yml:28"}, {"name": "FLY_APP_NAME", "at": "other/litefs.yml:25"}, {"name": "SESSION_SECRET", "at": "app/utils/env.server.ts:7"}, {"name": "HONEYPOT_SECRET", "at": "app/utils/env.server.ts:9"}, {"name": "AWS_ACCESS_KEY_ID", "at": "app/utils/env.server.ts:29"}, {"name": "AWS_SECRET_ACCESS_KEY", "at": "app/utils/env.server.ts:30"}, {"name": "AWS_REGION", "at": "app/utils/env.server.ts:31"}, {"name": "AWS_ENDPOINT_URL_S3", "at": "app/utils/env.server.ts:32"}, {"name": "BUCKET_NAME", "at": "app/utils/env.server.ts:33"}]}` |  | Made for Fly.io: FUSE, the volume and the Consul address come from there. | not measured | 8080 | other/Dockerfile:64 | web |  | yes | `[{"service": "LiteFS proxy", "port": 8080, "port_in": "other/Dockerfile:64"}, {"service": "app", "port": 8081, "port_in": "other/Dockerfile:65"}]` |  |  |  |  |  |
| starts | epic-stack-template |  | other/litefs.yml | . | npm, start | project | dichiarato | other/litefs.yml:46 | cmd: npm start | Starts the app inside the container, after the other steps of LiteFS. |  |  |  |  |  | not measured | 8081 | other/Dockerfile:65 |  |  |  |  |  |  |  |  |  |
| builds | epic-stack-template |  |  | . | npm, run, build | ci | dichiarato | .github/workflows/deploy.yml:58 | run: npm run build | Builds the client and the server in the type check and the Playwright jobs. |  |  | `{"tools": [{"name": "node 22", "at": ".github/workflows/deploy.yml:52"}, {"name": "dependencies installed by bahmutov/npm-install", "at": ".github/workflows/deploy.yml:55"}]}` |  |  | not measured |  |  |  |  |  |  | .github/workflows/deploy.yml:133 |  |  |  |  |
| builds | epic-stack-template |  |  | . | react-router, build | project | dichiarato | package.json:13 | "build": "react-router build" | Builds the client into build/client and the server into build/server, with the icon sprite. |  |  |  |  | Run as npm run build. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | epic-stack-template |  | package.json | . | npm, run, build | project | dichiarato | package.json:25 | "pretest:e2e:run": "npm run build" | The build before the end-to-end run, as its pre-script. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | epic-stack-template |  | other/Dockerfile | . | npm, run, build | project | dichiarato | other/Dockerfile:52 | npm run build | Builds the app inside the image, in production mode, with the Sentry token of the build secret. |  |  | `{"env": [{"name": "SENTRY_AUTH_TOKEN", "at": "other/Dockerfile:51"}, {"name": "COMMIT_SHA", "at": "other/Dockerfile:33"}]}` | `[{"root": ".", "argv": ["npm", "ci", "--include=dev"], "declared_in": "other/Dockerfile:18"}, {"root": ".", "argv": ["npm", "exec", "prisma", "generate"], "declared_in": "other/Dockerfile:45"}]` | The token is optional: without it the source maps are not uploaded. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | epic-stack-template |  |  | . | flyctl, deploy, --build-only, --push, --image-label, ${{ github.sha }}, --build-arg, COMMIT_SHA=${{ github.sha }}, --build-secret, SENTRY_AUTH_TOKEN=${{ secrets.SENTRY_AUTH_TOKEN }}, --app, ${{ steps.app_name.outputs.value }} | ci | dichiarato | .github/workflows/deploy.yml:183 | --build-only | Builds and pushes the production image, on a push to main. |  |  | `{"tools": [{"name": "flyctl", "at": ".github/workflows/deploy.yml:165"}], "env": [{"name": "FLY_API_TOKEN", "at": ".github/workflows/deploy.yml:190"}, {"name": "SENTRY_AUTH_TOKEN", "at": ".github/workflows/deploy.yml:187"}]}` |  |  | not measured |  |  |  |  |  |  |  | yes |  |  |  |
| builds | epic-stack-template |  |  | . | flyctl, deploy, --build-only, --push, --image-label, ${{ github.sha }}, --build-arg, COMMIT_SHA=${{ github.sha }}, --app, ${{ steps.app_name.outputs.value }}-staging | ci | dichiarato | .github/workflows/deploy.yml:171 | --build-only | Builds and pushes the staging image, on a push to dev. |  |  | `{"tools": [{"name": "flyctl", "at": ".github/workflows/deploy.yml:165"}], "env": [{"name": "FLY_API_TOKEN", "at": ".github/workflows/deploy.yml:177"}]}` |  |  | not measured |  |  |  |  |  |  |  | yes |  |  |  |
| builds | epic-stack-template |  |  | . | docker, build, -t, epic-stack, ., -f, other/Dockerfile, --build-arg, COMMIT_SHA=`git rev-parse --short HEAD` | project | dichiarato | docs/deployment.md:204 | docker build -t epic-stack . -f other/Dockerfile | Builds the image locally. |  |  |  |  |  | not measured |  |  |  |  |  |  |  | yes | yes | other/Dockerfile:4 |  |
| prepares | epic-stack-template |  |  | . | cp, .env.example, .env | ci | dichiarato | .github/workflows/deploy.yml:34 | cp .env.example .env | Gives the local run and the tests their variables, from the template. |  |  |  |  |  | not measured |  |  |  |  |  |  | .github/workflows/deploy.yml:61, .github/workflows/deploy.yml:85, .github/workflows/deploy.yml:102 |  |  |  |  |
| prepares | epic-stack-template |  |  | . | npx, prisma, migrate, deploy, &&, npx, prisma, generate, --sql | ci | dichiarato | .github/workflows/deploy.yml:37 | npx prisma migrate deploy && npx prisma generate --sql | Applies the migrations to the SQLite file and generates the Prisma client with the typed SQL. |  |  | `{"files": [{"name": ".env", "at": ".github/workflows/deploy.yml:34"}], "env": [{"name": "DATABASE_URL", "at": "prisma/schema.prisma:11"}]}` |  |  | not measured |  |  |  |  |  |  | .github/workflows/deploy.yml:64, .github/workflows/deploy.yml:88, .github/workflows/deploy.yml:116 | yes |  |  |  |
| prepares | epic-stack-template |  |  | . | npm, run, test:e2e:install | ci | dichiarato | .github/workflows/deploy.yml:113 | npm run test:e2e:install | Installs the browser of the end-to-end tests. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | epic-stack-template |  |  | . | npx, prisma, migrate, reset, --force | ci | dichiarato | .github/workflows/deploy.yml:130 | npx prisma migrate reset --force | Recreates the database and runs the seed. |  |  | `{"env": [{"name": "DATABASE_URL", "at": "prisma/schema.prisma:11"}]}` |  | It deletes the data of the database; CI skips it when the cached file is found. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | epic-stack-template |  |  | . | npm, run, build, &&, prisma, migrate, deploy, &&, prisma, generate, --sql, &&, playwright, install | project | dichiarato | package.json:18 | npm run build && prisma migrate deploy | The first setup: build, migrations, typed SQL and browsers. |  |  | `{"env": [{"name": "DATABASE_URL", "at": "prisma/schema.prisma:11"}]}` |  | Run as npm run setup; it does not write .env and does not seed. | not measured |  |  |  |  |  |  |  | yes |  |  |  |
| prepares | epic-stack-template |  |  | . | npx, playwright, install, --with-deps, chromium | project | dichiarato | package.json:27 | npx playwright install --with-deps chromium | Installs Chromium for Playwright with its system packages. |  |  |  |  | Run as npm run test:e2e:install. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | epic-stack-template |  |  | . | tsx, prisma/seed.ts | project | dichiarato | package.json:160 | tsx prisma/seed.ts | Seeds five random users, the administrator kody and a mock GitHub user. |  |  | `{"commands": [{"name": "npx prisma migrate deploy && npx prisma generate --sql", "at": ".github/workflows/deploy.yml:116"}], "env": [{"name": "DATABASE_URL", "at": "prisma/schema.prisma:11"}]}` |  | The seed command of Prisma: prisma db seed and prisma migrate reset run it. The images are object keys the mock of Tigris serves from tests/fixtures/images. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | epic-stack-template |  |  | . | npx, prisma@6, db, seed | project | dichiarato | docs/getting-started.md:51 | npx prisma@6 db seed | Runs the seed command of the manifest. |  |  | `{"env": [{"name": "DATABASE_URL", "at": "prisma/schema.prisma:11"}]}` |  |  | not measured |  |  |  |  |  |  |  |  | yes | package.json:160 |  |
| prepares | epic-stack-template |  |  | . | npm, install | project | dichiarato | CONTRIBUTING.md:53 | npm install | Installs the dependencies in a clone. |  |  |  |  | CI installs them through an action (.github/workflows/deploy.yml:31), not through a command. | not measured |  |  |  |  |  |  |  |  | yes | package.json:37 |  |
| prepares | epic-stack-template |  | tests/setup/global-setup.ts | . | npx, prisma, migrate, reset, --force, --skip-seed, --skip-generate | project | dichiarato | tests/setup/global-setup.ts:28 | npx prisma migrate reset --force --skip-seed --skip-generate | Vitest's global setup: recreates tests/prisma/base.db when it is missing or older than the schema. |  |  | `{"env": [{"name": "PRISMA_USER_CONSENT_FOR_DANGEROUS_AI_ACTION", "at": "tests/setup/global-setup.ts:35"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | epic-stack-template |  | other/litefs.yml | . | npx, prisma, migrate, deploy | project | dichiarato | other/litefs.yml:32 | cmd: npx prisma migrate deploy | Applies the migrations at the start of a candidate primary. |  |  | `{"env": [{"name": "DATABASE_URL", "at": "prisma/schema.prisma:11"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | epic-stack-template |  | other/litefs.yml | . | sqlite3, $DATABASE_PATH, "PRAGMA journal_mode = WAL;" | project | dichiarato | other/litefs.yml:36 | sqlite3 $DATABASE_PATH | Sets WAL mode on the database of a candidate primary. |  |  | `{"env": [{"name": "DATABASE_PATH", "at": "other/litefs.yml:36"}]}` |  |  | not measured |  |  |  |  |  |  |  | yes |  |  |  |
| prepares | epic-stack-template |  | other/litefs.yml | . | sqlite3, $CACHE_DATABASE_PATH, "PRAGMA journal_mode = WAL;" | project | dichiarato | other/litefs.yml:40 | sqlite3 $CACHE_DATABASE_PATH | Sets WAL mode on the cache database of a candidate primary. |  |  | `{"env": [{"name": "CACHE_DATABASE_PATH", "at": "other/litefs.yml:40"}]}` |  |  | not measured |  |  |  |  |  |  |  | yes |  |  |  |
| prepares | epic-stack-template |  | other/litefs.yml | . | npx, prisma, generate, --sql | project | dichiarato | other/litefs.yml:44 | cmd: npx prisma generate --sql | Generates the typed SQL on every instance before the start. |  |  | `{"env": [{"name": "DATABASE_URL", "at": "prisma/schema.prisma:11"}]}` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | epic-stack-template |  | other/Dockerfile | . | apt-get, update, &&, apt-get, install, -y, fuse3, openssl, sqlite3, ca-certificates | project | dichiarato | other/Dockerfile:10 | apt-get install -y fuse3 openssl sqlite3 ca-certificates | Installs the system packages of the image. |  |  |  |  |  | not measured |  |  |  |  |  |  |  | yes |  |  |  |
| prepares | epic-stack-template |  | other/Dockerfile | . | npm, ci, --include=dev | project | dichiarato | other/Dockerfile:18 | npm ci --include=dev | Installs all the dependencies in the image. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | epic-stack-template |  | other/Dockerfile | . | npm, prune, --omit=dev | project | dichiarato | other/Dockerfile:27 | npm prune --omit=dev | Leaves only the production dependencies for the final image. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | epic-stack-template |  | other/Dockerfile | . | npm, exec, prisma, generate | project | dichiarato | other/Dockerfile:45 | npm exec prisma generate | Generates the Prisma client in the image. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | epic-stack-template |  | other/Dockerfile | . | INTERNAL_COMMAND_TOKEN=$(openssl rand -hex 32), &&, echo, "INTERNAL_COMMAND_TOKEN=$INTERNAL_COMMAND_TOKEN", >, .env | project | dichiarato | other/Dockerfile:78 | openssl rand -hex 32 | Writes a random internal command token in the image's .env. |  |  |  |  |  | not measured |  |  |  |  |  |  |  | yes |  |  |  |
| prepares | remix.init |  | remix.init/index.mjs | . | npm, run, setup | project | dichiarato | remix.init/index.mjs:100 | execSync('npm run setup' | The setup of a new project, run by the init script unless SKIP_SETUP is set. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  | epic-stack-template |
| prepares | remix.init |  |  | . | npx, epicli, new, <project-name> | project | dichiarato | docs/getting-started.md:8 | npx epicli new <project-name> | Creates a new project from the template and runs its init script. |  |  | `{"env": [{"name": "SKIP_SETUP", "at": "remix.init/index.mjs:99"}, {"name": "SKIP_FORMAT", "at": "remix.init/index.mjs:103"}, {"name": "SKIP_DEPLOYMENT", "at": "remix.init/index.mjs:110"}]}` |  | The generator is outside the repository. The three variables are optional; it can create apps on Fly.io. | not measured |  |  |  | yes |  |  |  |  | yes | remix.init/index.mjs:34 | epic-stack-template |

## 15. Commands proposed where the project declares none

| kind | unit | root | argv | source | grade | what | why | rests_on | needs | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | epic-stack-template | . | cross-env, NODE_ENV=development, MOCKS=true, node, --inspect, index.ts | proposal | proposto | Starts the development server with Node's inspector open. | The project declares no debug command and npm run dev is a plain node process, whose documented way to attach is the inspector. | package.json:14, index.ts:23 | `{"files": [{"name": ".env", "at": "CONTRIBUTING.md:50"}]}` | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NODE_ENV | Development, production or test mode; the server has a default, the validation of the environment has none. | no | epic-stack-template | starts, builds, tests | app/utils/env.server.ts:4, server/index.ts:12, server/app.ts:17, app/entry.server.tsx:26, react-router.config.ts:4, vite.config.ts:14, app/routes/resources/images.tsx:14, app/utils/honeypot.server.ts:4, app/utils/providers/github.server.ts:25, app/utils/session.server.ts:10, tests/mocks/index.ts:33 | yes |  | `[{"where": "script", "at": "package.json:14", "how": "literal"}, {"where": "script", "at": "package.json:15", "how": "literal"}, {"where": "script", "at": "package.json:19", "how": "literal"}, {"where": "script", "at": "package.json:20", "how": "literal"}, {"where": "dockerfile", "at": "other/Dockerfile:7", "how": "literal"}, {"where": "dockerfile", "at": "other/Dockerfile:66", "how": "literal"}, {"where": "script", "at": "playwright.config.ts:39", "how": "literal"}]` |  |
| MOCKS | Loads the MSW mocks in the server when it is true. | no | epic-stack-template | starts | index.ts:19, app/utils/email.server.ts:43 | no |  | `[{"where": "script", "at": "package.json:14", "how": "literal"}, {"where": "script", "at": "package.json:20", "how": "literal"}]` | mocks of the external services |
| PORT | The port the app listens on and the end-to-end tests open. | no | epic-stack-template | starts, tests | server/index.ts:201, playwright.config.ts:4, app/utils/misc.tsx:101, other/litefs.yml:14 | no | server/index.ts:201 | `[{"where": "dockerfile", "at": "other/Dockerfile:65", "how": "literal"}, {"where": "script", "at": "playwright.config.ts:38", "how": "reference"}]` |  |
| INTERNAL_PORT | The port of the LiteFS proxy in the container. | no |  | starts | other/litefs.yml:13 | yes |  | `[{"where": "dockerfile", "at": "other/Dockerfile:64", "how": "literal"}]` |  |
| LITEFS_DIR | The mount folder of LiteFS in the container; the library litefs-js may also read it. | no |  | starts | other/litefs.yml:5, other/Dockerfile:60, other/Dockerfile:63, other/Dockerfile:92 | yes |  | `[{"where": "dockerfile", "at": "other/Dockerfile:58", "how": "literal"}, {"where": "template", "at": ".env.example:1", "how": "literal"}]` |  |
| DATABASE_FILENAME | The name of the database file, which the LiteFS proxy tracks. | no |  | starts | other/litefs.yml:15, other/Dockerfile:60 | yes |  | `[{"where": "dockerfile", "at": "other/Dockerfile:59", "how": "literal"}]` |  |
| DATABASE_PATH | The path of the database file: validated at start and used by the WAL step of the container. | no | epic-stack-template | starts, prepares, tests | app/utils/env.server.ts:5, other/Dockerfile:61, other/litefs.yml:36 | yes |  | `[{"where": "template", "at": ".env.example:2", "how": "literal"}, {"where": "dockerfile", "at": "other/Dockerfile:60", "how": "reference"}]` |  |
| DATABASE_URL | The file address of the SQLite database for Prisma. | no | epic-stack-template | starts, prepares, tests | prisma/schema.prisma:11, app/utils/env.server.ts:6, other/Dockerfile:71 | yes |  | `[{"where": "template", "at": ".env.example:3", "how": "literal"}, {"where": "dockerfile", "at": "other/Dockerfile:61", "how": "reference"}, {"where": "script", "at": "tests/setup/db-setup.ts:9", "how": "literal"}, {"where": "script", "at": "tests/setup/global-setup.ts:33", "how": "literal"}]` |  |
| CACHE_DATABASE_FILENAME | The name of the cache file in the image. | no |  | starts | other/Dockerfile:63 | yes |  | `[{"where": "dockerfile", "at": "other/Dockerfile:62", "how": "literal"}]` |  |
| CACHE_DATABASE_PATH | The path of the SQLite cache file. | no | epic-stack-template | starts, prepares, tests | app/utils/cache.server.ts:22, app/utils/env.server.ts:10, tests/setup/db-setup.ts:11, other/litefs.yml:40 | yes |  | `[{"where": "template", "at": ".env.example:4", "how": "literal"}, {"where": "dockerfile", "at": "other/Dockerfile:63", "how": "reference"}, {"where": "script", "at": "tests/setup/db-setup.ts:18", "how": "reference"}]` |  |
| CACHE_DATABASE_URL | The cache file opened by the cache-database-cli shortcut; nothing sets it. | no |  | release | other/Dockerfile:73 | no |  |  | console of the cache database in the container |
| PRISMA_SCHEMA_DISABLE_ADVISORY_LOCK | Read by Prisma: turns off the lock of the migrations, for WAL. | no |  | prepares | other/Dockerfile:68 | no |  | `[{"where": "dockerfile", "at": "other/Dockerfile:68", "how": "literal"}]` |  |
| PRISMA_USER_CONSENT_FOR_DANGEROUS_AI_ACTION | Read by Prisma: lets an agent reset the test database. | no | epic-stack-template | tests | tests/setup/global-setup.ts:35 | no | tests/setup/global-setup.ts:35 | `[{"where": "script", "at": "tests/setup/global-setup.ts:35", "how": "literal"}]` |  |
| SESSION_SECRET | Signs the session, verification, toast and passkey cookies; several separated by commas. | yes | epic-stack-template | starts, tests | app/utils/env.server.ts:7, app/utils/session.server.ts:9, app/utils/toast.server.ts:24, app/utils/verification.server.ts:10, app/routes/_auth/webauthn/utils.server.ts:15 | yes |  | `[{"where": "template", "at": ".env.example:5", "how": "literal"}, {"where": "script", "at": "remix.init/index.mjs:58", "how": "reference"}, {"where": "script", "at": "remix.init/index.mjs:201", "how": "secret"}, {"where": "script", "at": "remix.init/index.mjs:203", "how": "secret"}, {"where": "docs", "at": "docs/deployment.md:62", "how": "secret"}, {"where": "docs", "at": "docs/deployment.md:210", "how": "literal"}]` |  |
| HONEYPOT_SECRET | Encrypts the time field of the honeypot of the forms. | yes | epic-stack-template | starts, tests | app/utils/env.server.ts:9, app/utils/honeypot.server.ts:5 | yes |  | `[{"where": "template", "at": ".env.example:6", "how": "literal"}, {"where": "script", "at": "remix.init/index.mjs:201", "how": "secret"}, {"where": "script", "at": "remix.init/index.mjs:203", "how": "secret"}, {"where": "docs", "at": "docs/deployment.md:62", "how": "secret"}, {"where": "docs", "at": "docs/deployment.md:210", "how": "literal"}]` |  |
| INTERNAL_COMMAND_TOKEN | The bearer token of the internal cache route; random in the image. | yes | epic-stack-template | starts, tests | app/utils/env.server.ts:8, app/routes/admin/cache/sqlite.server.ts:24, app/routes/admin/cache/sqlite.server.ts:42 | yes |  | `[{"where": "template", "at": ".env.example:11", "how": "literal"}, {"where": "dockerfile", "at": "other/Dockerfile:79", "how": "reference"}, {"where": "script", "at": "remix.init/index.mjs:201", "how": "secret"}, {"where": "script", "at": "remix.init/index.mjs:203", "how": "secret"}, {"where": "docs", "at": "docs/deployment.md:62", "how": "secret"}]` |  |
| RESEND_API_KEY | The key of Resend; without it and without MOCKS the e-mail is only logged, and the tests that read an e-mail find none. | yes | epic-stack-template | starts, tests | app/utils/env.server.ts:14, app/utils/email.server.ts:43, app/utils/email.server.ts:59 | no |  | `[{"where": "template", "at": ".env.example:7", "how": "literal"}, {"where": "docs", "at": "docs/email.md:15", "how": "secret"}]` | outgoing e-mail |
| SENTRY_DSN | The address events are sent to, in production only; it is also given to the browser. | no | epic-stack-template | starts | app/utils/env.server.ts:12, app/utils/env.server.ts:67, server/index.ts:16, server/utils/monitoring.ts:11, app/entry.server.tsx:39, app/entry.server.tsx:77 | no |  | `[{"where": "template", "at": ".env.example:8", "how": "literal"}, {"where": "docs", "at": "docs/monitoring.md:30", "how": "secret"}]` | error monitoring |
| SENTRY_AUTH_TOKEN | Lets a production build upload the source maps to Sentry. | yes | epic-stack-template | builds | vite.config.ts:72, vite.config.ts:95, react-router.config.ts:17 | no |  | `[{"where": "ci", "at": ".github/workflows/deploy.yml:187", "how": "secret"}, {"where": "dockerfile", "at": "other/Dockerfile:51", "how": "secret"}]` | Sentry releases and source maps |
| SENTRY_ORG | The Sentry organisation; the Dockerfile names it in a comment (other/Dockerfile line 36). | no | epic-stack-template | builds | vite.config.ts:96 | no |  |  | Sentry releases and source maps |
| SENTRY_PROJECT | The Sentry project; the Dockerfile names it in a comment (other/Dockerfile line 37). | no | epic-stack-template | builds | vite.config.ts:97 | no |  |  | Sentry releases and source maps |
| COMMIT_SHA | The commit that names the release. | no | epic-stack-template | builds | vite.config.ts:100 | no |  | `[{"where": "ci", "at": ".github/workflows/deploy.yml:186", "how": "variable"}, {"where": "ci", "at": ".github/workflows/deploy.yml:174", "how": "variable"}, {"where": "dockerfile", "at": "other/Dockerfile:33", "how": "reference"}, {"where": "docs", "at": "docs/deployment.md:204", "how": "reference"}]` | name of the Sentry release |
| GITHUB_CLIENT_ID | The OAuth application; a value that begins with MOCK_ keeps the sign-in mocked. The tests of the callback need it. | no | epic-stack-template | starts, tests | app/utils/env.server.ts:16, app/utils/providers/github.server.ts:24, app/utils/providers/github.server.ts:46, app/utils/providers/github.server.ts:57, tests/mocks/github.ts:132 | no |  | `[{"where": "template", "at": ".env.example:15", "how": "literal"}]` | sign-in with GitHub |
| GITHUB_CLIENT_SECRET | The secret of the OAuth application. | yes | epic-stack-template | starts, tests | app/utils/env.server.ts:17, app/utils/providers/github.server.ts:47, app/utils/providers/github.server.ts:58 | no |  | `[{"where": "template", "at": ".env.example:16", "how": "literal"}]` | sign-in with GitHub |
| GITHUB_REDIRECT_URI | The callback address registered at GitHub. | no | epic-stack-template | starts, tests | app/utils/env.server.ts:18, app/utils/providers/github.server.ts:48, app/utils/providers/github.server.ts:59 | no |  | `[{"where": "template", "at": ".env.example:18", "how": "literal"}]` | sign-in with GitHub |
| GITHUB_TOKEN | The token the profile of a connected account is read with. | yes | epic-stack-template | starts | app/utils/env.server.ts:19, app/utils/providers/github.server.ts:117 | no |  | `[{"where": "template", "at": ".env.example:17", "how": "literal"}]` | names of the connected GitHub accounts |
| ALLOWED_HOSTS | The host names links may use, beside the Fly.io one and localhost; commented out in the template (.env.example line 23). | no | epic-stack-template | starts | app/utils/env.server.ts:26, app/utils/misc.tsx:69 | no | app/utils/misc.tsx:69 | `[{"where": "docs", "at": "docs/deployment.md:85", "how": "secret"}]` |  |
| ALLOW_INDEXING | Set to false it asks search engines not to index the site. | no | epic-stack-template | starts | app/utils/env.server.ts:21, app/utils/env.server.ts:68, server/index.ts:15 | no | server/index.ts:15 | `[{"where": "template", "at": ".env.example:27", "how": "literal"}, {"where": "script", "at": "remix.init/index.mjs:201", "how": "literal"}, {"where": "docs", "at": "docs/deployment.md:75", "how": "secret"}]` |  |
| AWS_ACCESS_KEY_ID | The key id of the Tigris bucket. | yes | epic-stack-template | starts, tests | app/utils/env.server.ts:29, app/utils/storage.server.ts:7, tests/mocks/tigris.ts:17 | yes |  | `[{"where": "template", "at": ".env.example:30", "how": "literal"}]` |  |
| AWS_SECRET_ACCESS_KEY | The secret the storage requests are signed with. | yes | epic-stack-template | starts, tests | app/utils/env.server.ts:30, app/utils/storage.server.ts:8 | yes |  | `[{"where": "template", "at": ".env.example:31", "how": "literal"}]` |  |
| AWS_REGION | The region of the storage signature. | no | epic-stack-template | starts, tests | app/utils/env.server.ts:31, app/utils/storage.server.ts:9 | yes |  | `[{"where": "template", "at": ".env.example:32", "how": "literal"}]` |  |
| AWS_ENDPOINT_URL_S3 | The address of the object storage, Tigris. | no | epic-stack-template | starts, tests | app/utils/env.server.ts:32, app/utils/storage.server.ts:5, app/routes/resources/images.tsx:41, tests/mocks/tigris.ts:15 | yes |  | `[{"where": "template", "at": ".env.example:33", "how": "literal"}]` |  |
| BUCKET_NAME | The bucket of the images. | no | epic-stack-template | starts, tests | app/utils/env.server.ts:33, app/utils/storage.server.ts:6, tests/mocks/tigris.ts:16 | yes |  | `[{"where": "template", "at": ".env.example:34", "how": "literal"}]` |  |
| FLY_APP_NAME | The name of the app, given by Fly.io to its machines. | no | epic-stack-template | starts | app/entry.server.tsx:35, app/entry.server.tsx:119, app/utils/misc.tsx:73, other/litefs.yml:25 | no |  |  | the fly.dev host in links and the address an instance advertises to LiteFS |
| FLY_REGION | The region of the machine, given by Fly.io. | no | epic-stack-template | starts | app/entry.server.tsx:34, app/entry.server.tsx:118, other/litefs.yml:23 | no | app/entry.server.tsx:34 |  | region header and choice of the primary |
| PRIMARY_REGION | The region whose machines may become the primary. | no |  | starts | other/litefs.yml:23 | no |  | `[{"where": "deployment", "at": "fly.toml:2", "how": "reference"}]` | choice of the LiteFS primary |
| HOSTNAME | The machine's name, given by the container. | no |  | starts | other/litefs.yml:25 | no |  |  | address an instance advertises to LiteFS |
| FLY_CONSUL_URL | The address of the Consul cluster, set by fly consul attach; needed by litefs mount only. Taken as secret because such an address can carry a token: no line shows its form. | yes |  | starts | other/litefs.yml:28 | yes |  |  |  |
| FLY_API_TOKEN | The token flyctl builds and deploys with in CI. | yes |  | builds, release | .github/workflows/deploy.yml:177, .github/workflows/deploy.yml:190, .github/workflows/deploy.yml:221, .github/workflows/deploy.yml:229 | yes |  | `[{"where": "ci", "at": ".github/workflows/deploy.yml:177", "how": "secret"}, {"where": "ci", "at": ".github/workflows/deploy.yml:190", "how": "secret"}, {"where": "ci", "at": ".github/workflows/deploy.yml:221", "how": "secret"}, {"where": "ci", "at": ".github/workflows/deploy.yml:229", "how": "secret"}]` |  |
| CI | Chooses the built app instead of the development server for the end-to-end tests; set by GitHub Actions itself. | no | epic-stack-template | tests | playwright.config.ts:12, playwright.config.ts:13, playwright.config.ts:14, playwright.config.ts:31 | no | playwright.config.ts:31 | `[{"where": "script", "at": "package.json:26", "how": "literal"}]` |  |
| PLAYWRIGHT_TEST_BASE_URL | When set, the rate limits are ten thousand times higher also in production mode; the project never sets it. | no | epic-stack-template | tests | server/index.ts:87 | no |  |  | higher rate limits in production mode |
| VITEST | Set by Vitest: leaves the React Router plugin out and replaces the cache module. | no | epic-stack-template | tests | vite.config.ts:15, vite.config.ts:20 | no |  |  |  |
| VITEST_POOL_ID | Set by Vitest: the number of the worker, in the names of its files. | no | epic-stack-template | tests | tests/setup/db-setup.ts:6, tests/mocks/github.ts:18 | no | tests/setup/db-setup.ts:6 |  |  |
| SKIP_SETUP | Skips npm run setup in a new project. | no | remix.init | prepares | remix.init/index.mjs:99 | no |  | `[{"where": "docs", "at": "docs/getting-started.md:31", "how": "literal"}]` |  |
| SKIP_FORMAT | Skips npm run format in a new project. | no | remix.init | prepares | remix.init/index.mjs:103 | no |  | `[{"where": "docs", "at": "docs/getting-started.md:31", "how": "literal"}]` |  |
| SKIP_DEPLOYMENT | Skips the questions on Fly.io in a new project. | no | remix.init | prepares | remix.init/index.mjs:110 | no |  | `[{"where": "docs", "at": "docs/getting-started.md:31", "how": "literal"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| epic-stack-template | Login | form | <Form method="POST" {...getFormProps(form)}> | The administrator the seed creates signs in with username and password; the only account with the role admin. | app/routes/_auth/login.tsx:114 | app/utils/auth.server.ts:253 | `{"from": "seed", "env": [], "at": "prisma/seed.ts:113", "user": "kody", "documented_in": "docs/getting-started.md:65"}` | Inspection and deletion of cache entries, Role and permission check, Note creation and editing, Profile update, Display of the connected accounts |  |
| epic-stack-template | Login | form | <Form method="POST" {...getFormProps(form)}> | Five random users of the seed, with the role user and names known only after the seed. | app/routes/_auth/login.tsx:114 | app/utils/auth.server.ts:253 | `{"from": "seed", "env": [], "at": "prisma/seed.ts:23"}` | Note creation and editing, Note deletion |  |
| epic-stack-template | Login | form | <Form method="POST" {...getFormProps(form)}> | A user the end-to-end tests insert in the database and sign in through the form. | app/routes/_auth/login.tsx:114 | app/utils/auth.server.ts:253 | `{"from": "fixture", "env": [], "at": "tests/playwright-utils.ts:54"}` | tests of epic-stack-template, Login with username and password, Password reset |  |
| epic-stack-template | Sign up | form | <Form method="POST" {...getFormProps(form)}> | A person registers with an e-mail address and a code; with the mocks the e-mail is a JSON file in tests/fixtures/email. | app/routes/_auth/signup.tsx:149 | app/routes/_auth/verify.server.ts:123 | `{"from": "registration", "env": [], "at": "app/utils/auth.server.ts:130"}` | Sign-up with e-mail verification |  |
| epic-stack-template | Login | external provider | <ProviderConnectionForm | With the mocks and a client id that begins with MOCK_, the sign-in returns the mock GitHub user the seed connects to kody. | app/routes/_auth/login.tsx:186 | app/routes/_auth/auth.$provider/callback.ts:41 | `{"from": "seed", "env": [], "at": "prisma/seed.ts:111"}` | Login with GitHub, Connection of a GitHub account | GitHub OAuth |
| epic-stack-template | Sign up | external provider | <ProviderConnectionForm | A mock GitHub user of each end-to-end test, chosen by the header with the mock code. | app/routes/_auth/signup.tsx:178 | app/routes/_auth/auth.$provider/callback.ts:41 | `{"from": "fixture", "env": [], "at": "tests/playwright-utils.ts:131"}` | tests of epic-stack-template, Login with GitHub | GitHub OAuth |
| epic-stack-template | Login | external provider | <ProviderConnectionForm | A real GitHub account with a verified primary e-mail, with the variables of a real OAuth application. | app/routes/_auth/login.tsx:186 | app/utils/providers/github.server.ts:88 | `{"from": "external", "env": ["GITHUB_CLIENT_ID", "GITHUB_CLIENT_SECRET", "GITHUB_REDIRECT_URI"], "at": "app/utils/providers/github.server.ts:55"}` | Login with GitHub | GitHub OAuth |
| epic-stack-template | Login | certificate | <form action={handlePasskeyLogin}> | A passkey (a WebAuthn key pair); the end-to-end test adds a virtual authenticator to Chromium and registers one. | app/routes/_auth/login.tsx:280 | app/routes/_auth/webauthn/authentication.ts:55 | `{"from": "fixture", "env": [], "at": "tests/e2e/passkey.test.ts:8"}` | tests of epic-stack-template, Login with a passkey, Passkey registration |  |
| epic-stack-template | Verify code | form | <Form method="POST" {...getFormProps(form)} className="flex-1"> | The second factor of a user who enabled it: the test reads the one-time password URI of the setup page and computes the code. | app/routes/_auth/verify.tsx:100 | app/routes/_auth/verify.server.ts:131 | `{"from": "fixture", "env": [], "at": "tests/e2e/2fa.test.ts:11"}` | tests of epic-stack-template, Two-factor verification at login |  |
| epic-stack-template | Web app | token | addCookies([newConfig]) | The login fixture of the end-to-end tests: it writes a session in the database and puts the signed cookie in the browser, without the form. | tests/playwright-utils.ts:115 | app/utils/auth.server.ts:35 | `{"from": "fixture", "env": [], "at": "tests/playwright-utils.ts:96"}` | tests of epic-stack-template |  |
| epic-stack-template |  | token | export async function action | The bearer token with which an instance asks the primary to write its cache. | app/routes/admin/cache/sqlite.server.ts:35 | app/routes/admin/cache/sqlite.server.ts:44 | `{"from": "none", "env": ["INTERNAL_COMMAND_TOKEN"], "at": ".env.example:11"}` | Cache write through the primary instance |  |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| The paths of the routes. | They come from the names of the files under app/routes through react-router-auto-routes (app/routes.ts:4): no line writes a path. They were taken from the naming convention and from the list in docs/routing.md, not from the framework's own command, which runs the project's configuration. |
| The addresses of GitHub's authorization page and token exchange, and the content of the redirect. | They are inside the library remix-auth-github (app/utils/providers/github.server.ts:55); the project writes only the two profile calls and the mock of the token address (tests/mocks/github.ts:137). |
| How LiteFS is asked which instance is the primary, how the instances are listed and how a request is replayed. | It is inside the library litefs-js, re-exported by app/utils/litefs.server.ts; the project only calls getInstanceInfo, getAllInstances, ensurePrimary and ensureInstance. |
| The path /litefs/health of the second service check (fly.toml:61). | No route of the project answers it: it is served by the LiteFS proxy in front of the app. |
| The upload of the source maps to Sentry and the requests the Sentry SDK makes. | They are inside @sentry/react-router (vite.config.ts:73, react-router.config.ts:18, server/utils/monitoring.ts:10); the project gives the DSN, the organisation, the project and the token. |
| The generator that copies the template and calls remix.init (npx epicli, docs/getting-started.md:8). | It is a tool outside the repository; only the script it runs is here. |
| The staging app on Fly.io. | It exists only as the suffix -staging of the app name in the workflow and in the setup script (.github/workflows/deploy.yml:175, remix.init/index.mjs:195): fly.toml describes one app. |
| Whether an object in Tigris is ever deleted. | The storage client has only a PUT and a signed GET (app/utils/storage.server.ts:14, 169): deleting a photo, a note or an account removes the rows and no line removes the objects. |
| The folder docs. | Documentation and decision records, with the agent skills under docs/skills: no node owns them. |
| The folders .cursor and .vscode and the files eslint.config.js, components.json, tsconfig.json, .npmrc, .prettierignore. | Tooling of the editor, the linter, the formatter and the component generator. |
| The folders other/svg-icons and other/sly. | The source of the icons and the configuration of the tool that downloads them: vite-plugin-icons-spritesheet turns them into a sprite at build time (vite.config.ts:62), so they are code of the Web app once built, not something the running program reads. |
| The images under tests/fixtures/images and tests/fixtures/github. | Data: the seed and the tests name them by object key and the mock of the object storage serves them (tests/mocks/tigris.ts:73). |
| Who fills the in-memory LRU cache. | app/utils/cache.server.ts:78 exports lruCache, but no line of the project passes it to cachified or calls its set: only the cache administration reads and deletes its keys. |
| Who calls handleVerification in app/routes/_auth/onboarding/$provider.server.ts. | Nobody imports the file: the verification of type onboarding goes through onboarding/index.server.ts (app/routes/_auth/verify.server.ts:17). |
| The host the avatar of a new provider account is downloaded from. | The address is the hidden field imageUrl of the onboarding form, prefilled with the avatar_url of the GitHub profile (app/utils/providers/github.server.ts:98, app/utils/auth.server.ts:180): no line writes a host, so the download has no arrow. |
| The redirect /me. | app/routes/me.tsx answers it and no line of the project links to it. |
| The static marketing pages have no flow. | They read and write nothing: index, about, privacy, support and tos only render markup. |

### Of the graph

| what | class |
| --- | --- |
| the routes are files read by react-router-auto-routes (app/routes.ts): no line of the project writes a path; the list of routes comes from React Router's own command (react-router routes), which runs the project's configuration and so only in the container. The paths here follow the file names and the tree written in docs/routing.md | file_based_routing |
| docs/routing.md:133 shows admin/cache/sqlite/:cacheKey as a child of admin/cache/sqlite, whose module exports only an action: whether the version installed still nests them was not established; the paths are the same | note |
| the action of /users/:username/notes/new, of /users/:username/notes/:noteId/edit and of /admin/cache/sqlite is a re-export of a .server file, which the router ignores as a route (app/routes.ts:15): the route's file and its handler's file differ | reexported_handler |
| a form without an action posts to the route that renders it: Form and fetcher.Form of most pages write no path, and the one form of note-editor.tsx posts to /new or to /:noteId/edit | relative_action |
| links and redirects relative to the route (photo, change-email, notes, edit, new, .., {note.id}, {user.username}) were resolved against the route that renders them | relative_link |
| the target of some redirects is known only at run time: safeRedirect(redirectTo) in login.server.ts:68 and 152, onboarding/index.tsx:124, onboarding/$provider.tsx:156, theme-switch.tsx:36 and auth.server.ts:226; the pathname of the breadcrumbs (_layout.tsx:43) and the location of the passkey login (login.tsx:272) | dynamic_target |
| one action serves several operations by the form field intent (settings/profile, photo, connections, passkeys, two-factor/verify, notes/:noteId): the route has one handler and the branch is a value of the form | dispatch_by_value |
| validateRequest (verify.server.ts:183) chooses among four handleVerification of the same name, in onboarding/index.server.ts, reset-password.server.ts, change-email.server.tsx and login.server.ts; a fifth, in onboarding/$provider.server.ts, is never imported | dispatch_by_value |
| GET /auth/:provider/callback is called by the browser coming back from GitHub, at the address of GITHUB_REDIRECT_URI: no call of the project reaches it except the redirect of the mock | inbound_from_external |
| GET /sitemap.xml and GET /robots.txt are asked by crawlers: the project only writes the sitemap's address in robots.txt | inbound_from_external |
| POST /admin/cache/sqlite is called by another instance of the same app: the host comes from getInternalInstanceDomain of litefs-js (admin/cache/sqlite.server.ts:23) | dynamic_host |
| the endpoint and the bucket of the object storage are environment variables (app/utils/storage.server.ts:88); the variables are named AWS_* but the service is Tigris: the host is written only in .env.example:33, and the same endpoint with another value would be another provider | dynamic_host |
| the avatar of a new provider account is downloaded (app/utils/misc.tsx:315, called at app/utils/auth.server.ts:180) from the form field imageUrl, prefilled with the avatar_url of the GitHub profile: no line writes a host, so it is not in external_calls | dynamic_host |
| no line of the project links, posts or redirects to GET /about, /privacy, /support, /tos, /me, /logout, /auth/:provider, /sitemap.xml and /robots.txt: they are entry points without a joined caller | no_caller |
| the provider is a parameter: /auth/:provider and /onboarding/:provider accept only the names of providerNames (app/utils/connections.tsx:10), today github; the form's path is the template /auth/${providerName} | dynamic_path |
| the image addresses are built by getUserImgSrc, getNoteImgSrc and getImgSrc (app/utils/misc.tsx:8, 14 and 18) and by openimg with the optimizerEndpoint of app/root.tsx:199: the callers are the places of the images; a user without a photo loads /img/user.png instead, through the same endpoint | wrapper_call |
| the 30 navigate calls of the Playwright tests (tests/playwright-utils.ts:78) and the loader and action calls of the Vitest tests are not listed as callers of the routes | not_enumerated |
| writes by a non-primary instance: LiteFS forwards the requests that write to the primary and the code forces a replay only in the GitHub callback (ensurePrimary, callback.ts:34); the forwarding itself is in the LiteFS proxy and in litefs-js | framework_behaviour |
| loader data passes from the root route to components by route id (useRouteLoaderData('root') in app/utils/user.ts:11 and app/utils/request-info.ts:16) and from the notes layout by useMatches: no call joins writer and reader | framework_data |
| after an action React Router runs the loaders again: the change of the page after a fetcher (profile update, deletion of a connection, theme) has no call in the project | framework_behaviour |
| rows deleted by a cascade of the database (notes, images, password, sessions, connections and passkeys of a deleted user, images of a deleted note) have no write in the code: the rule is onDelete: Cascade in prisma/schema.prisma; verifications have no relation to User and stay | database_cascade |
| the cookie github is read by remix-auth-github; the cookies of the client hints are named by @epic-web/client-hints; the cookie names are not in the project | library_store |
| lruCache is never filled: no line calls its set or passes it to cachified, so the LRU list of the cache administration is always empty | note |
| the loader of /admin/cache/sqlite/:cacheKey returns cache.get(cacheKey) without awaiting it (sqlite.$cacheKey.ts:29): the value is a promise the framework streams | note |
| @remix-run/server-runtime is declared (package.json:63) and never imported; types/env.env.d.ts:2 references @remix-run/node, which is not declared; remix-auth, remix-auth-github and remix-utils are community libraries: the framework is React Router 7 and Remix is not a technology of the module | declared_not_used |
| the logos of app/routes/_marketing/+logos name products (Remix, Docker, GitHub, Faker.js and others) as links of the home page: a logo is not a dependency | forbidden_link |
| the redirect of an unauthorized call of /admin/cache/sqlite goes to a YouTube video (sqlite.server.ts:47): an address, not an external service the system uses | forbidden_link |
| connections.tsx imports #app/utils/headers.server.js, whose file is headers.server.ts; change-email.server.tsx and note-editor.server.tsx import ./change-email and ./note-editor without an extension | import_resolution |
| under Vitest an import that ends with cache.server.ts resolves to tests/mocks/cache-server.ts (vite.config.ts:19): the graph of the tests differs from that of the app | import_resolution |
| @prisma/client and @prisma/client/sql (searchUsers) are generated by prisma generate --sql from prisma/schema.prisma and prisma/sql, app/components/ui/icons by a Vite plugin, +types/* by react-router typegen: none is in the checkout | generated |
| CACHE_DATABASE_URL: the image's cache-database-cli uses it (other/Dockerfile:73) and nothing sets it; DATABASE_URL is a file: address, which the other command passes to sqlite3 | note |
| the node image and the LiteFS binary come from Docker Hub images (other/Dockerfile:4 and 90): Docker Hub is not listed as an external | note |
| run_and_observe needs only the mocks: with MOCKS=true and the values of .env.example, Resend, GitHub, Tigris and Pwned Passwords are answered by MSW in the same process; only Sentry is neither mocked nor needed | note |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| remix.init | remix.init has no test. | Its manifest has no scripts and no test file is in the folder. | no_tests |
| remix.init | remix.init is not started on its own. | It is a module the project generator loads once (remix.init/package.json:4). | not_started |
| remix.init | No debug command of remix.init. | Nothing starts it but the generator, which is outside the repository. | no_debug |
| epic-stack-template | npm run lint (package.json:17), npm run typecheck (package.json:28, in CI with --if-present), npm run format (package.json:16), npm run validate (package.json:29, which runs together the Vitest script, lint, typecheck and test:e2e:run), flyctl deploy --image for staging and production (.github/workflows/deploy.yml:217 and 226). | Lint, type check, format and release are none of the five kinds; validate mixes them with tests that have their own entries. | other_kind |
| remix.init | npm run format (remix.init/index.mjs:104) and the fly commands that create apps, secrets, volumes, storage and the first deployment (remix.init/index.mjs:195 to 241). | Format and release of a new project. | other_kind |
| epic-stack-template | No end-to-end test opens Cache Admin, the Connections settings, the About, Privacy, Support and Terms pages, Create Password, the page that disables two-factor authentication or the theme button. | The nine files of tests/e2e open the other screens only; Web app stands for all the screens in the commands. | no_ui_tests |
| epic-stack-template | The password of the seeded administrator. | It is written at prisma/seed.ts:119 and repeated in docs/getting-started.md:66. | secret_in_source |
| epic-stack-template | Sample values of SESSION_SECRET and HONEYPOT_SECRET in a docker run. | The command of docs/deployment.md:210 writes them inline. | secret_in_source |
| epic-stack-template | The documented docker run of the image without LiteFS (docs/deployment.md:210, port 8081). | It is not a command of this repository as it is: the guide first replaces the end of other/Dockerfile with another ENTRYPOINT and adds other/docker-entry-point.sh (docs/deployment.md:177), which is not here; it also gives none of the AWS variables the app requires. | outside_repository |
| epic-stack-template | npm run dev:no-mocks and the production start need accounts of Tigris, Resend and a GitHub OAuth application for uploads, e-mail and sign-in. | Only the mocks answer in their place (tests/mocks/index.ts:8); the values of .env.example are not real. | external_account_required |
| epic-stack-template | litefs mount, the image build in CI and the release need a Fly.io account. | FLY_API_TOKEN, the volume and the Consul address come from Fly.io (.github/workflows/deploy.yml:177, fly.toml:13, other/litefs.yml:28). | external_account_required |
| epic-stack-template | The install command of CI and the installation of flyctl. | They are in the actions bahmutov/npm-install and superfly/flyctl-actions (.github/workflows/deploy.yml:31 and 165). | outside_repository |
| epic-stack-template | The secrets of the deployed app and the variables Fly.io gives its machines (FLY_APP_NAME, FLY_REGION, FLY_CONSUL_URL, the AWS variables of the storage). | They live on Fly.io: the setup script and the guide set them with fly secrets, fly consul attach and fly storage create. | outside_repository |
| remix.init | The generator npx epicli and how it installs the dependencies of remix.init. | Only the script it runs is here (remix.init/index.js). | outside_repository |
| epic-stack-template | Who reads the variable FLY. | other/Dockerfile:57 and docs/deployment.md:210 set it and no line of the project reads it. | not_established |
| epic-stack-template | Whether the app treats itself as the primary outside Fly.io, where LITEFS_DIR does not exist. | It is decided inside litefs-js (app/utils/litefs.server.ts:14). | not_established |
| epic-stack-template | How a Secure session cookie behaves in the end-to-end run in production mode over http://localhost. | It depends on Chromium: the project runs that way in CI (playwright.config.ts:31, app/utils/session.server.ts:10). | not_established |
