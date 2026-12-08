# Next.js Subscription Starter (`next-subscriptions`)

Written by `python tests/references/case_pages.py` from the references in `examples/next-subscriptions/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/vercel/nextjs-subscription-payments |
| commit | bdd0813206e47e6b218d42f15a7976c8a0d3c3eb |
| licence | MIT |
| why | one Next.js app between two services that call each other through it: Supabase for login and data, Stripe for checkout, with a webhook that writes back |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 49 |
| flows | 41 |
| flow steps | 178 |
| modules | 1 |
| entry points | 83 |
| routes joined to callers | 70 |
| external calls | 41 |
| stores | 11 |
| declared commands | 16 |
| proposed commands | 2 |
| environment variables | 18 |
| of which secret | 11 |
| logins | 3 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Next.js Subscription Starter | altro |  |  |  | The whole system: a site that sells subscriptions, with sign-in and data on Supabase and payments on Stripe. | package.json, app, components, utils, middleware.ts, schema.sql, supabase, fixtures | `[{"at": "app/layout.tsx:9", "has": "Next.js Subscription Starter"}]` |  |  |  |  |  |  |
| Web app | applicazione |  | Next.js Subscription Starter | Browser, Vercel | The Next.js site a person opens: its pages, its server actions and its API routes. | app, components, utils, middleware.ts, styles, public | `[{"at": "package.json:33", "has": "\"next\""}, {"at": "app/layout.tsx:22", "has": "RootLayout"}]` |  |  |  |  |  |  |
| Page layout | schermata |  | Web app | Browser | The frame of every page: navigation bar, content, footer and notifications. | app/layout.tsx, components/ui/Footer, components/icons, styles/main.css | `[{"at": "app/layout.tsx:26", "has": "<Navbar />"}, {"at": "app/layout.tsx:33", "has": "<Footer />"}]` |  |  |  |  |  |  |
| Navigation bar | schermata |  | Page layout | Browser | The links to Pricing and Account, and Sign In or Sign out, after the state of the session. | components/ui/Navbar | `[{"at": "components/ui/Navbar/Navbar.tsx:10", "has": "supabase.auth.getUser()"}, {"at": "components/ui/Navbar/Navlinks.tsx:37", "has": "SignOut"}]` |  |  |  |  |  |  |
| Notifications | schermata |  | Page layout | Browser | The toast that shows the outcome of an action, read from the address of the page. | components/ui/Toasts | `[{"at": "components/ui/Toasts/toaster.tsx:22", "has": "searchParams.get('status')"}]` |  |  |  |  |  |  |
| Pricing Plans | schermata |  | Web app | Browser | The home page: the plans with their monthly and yearly prices, each with its Subscribe button. | app/page.tsx, components/ui/Pricing, components/ui/LogoCloud, utils/stripe/client.ts | `[{"at": "app/page.tsx:9", "has": "PricingPage"}, {"at": "components/ui/Pricing/Pricing.tsx:111", "has": "Pricing Plans"}]` | GET / |  |  |  |  |  |
| Account | schermata |  | Web app | Browser | The page of a signed-in user: plan, name and e-mail. | app/account/page.tsx, components/ui/AccountForms | `[{"at": "app/account/page.tsx:12", "has": "Account()"}, {"at": "app/account/page.tsx:29", "has": "Account"}]` | GET /account |  |  |  |  |  |
| Your Plan | schermata |  | Account | Browser | The card with the current plan and its price, and the button that opens the customer portal. | components/ui/AccountForms/CustomerPortalForm.tsx | `[{"at": "components/ui/AccountForms/CustomerPortalForm.tsx:49", "has": "Your Plan"}]` |  |  |  |  |  |  |
| Your Name | schermata |  | Account | Browser | The card that shows and changes the name. | components/ui/AccountForms/NameForm.tsx | `[{"at": "components/ui/AccountForms/NameForm.tsx:28", "has": "Your Name"}]` |  |  |  |  |  |  |
| Your Email | schermata |  | Account | Browser | The card that shows and changes the e-mail address. | components/ui/AccountForms/EmailForm.tsx | `[{"at": "components/ui/AccountForms/EmailForm.tsx:32", "has": "Your Email"}]` |  |  |  |  |  |  |
| Sign-in pages | schermata |  | Web app | Browser | The five access pages, one address each; /signin opens the preferred one and a signed-in user is sent to the home page. | app/signin, components/ui/AuthForms, utils/auth-helpers/settings.ts, utils/auth-helpers/client.ts | `[{"at": "app/signin/[id]/page.tsx:35", "has": "viewTypes.includes(params.id)"}, {"at": "app/signin/page.tsx:10", "has": "redirect("}]` | GET /signin, GET /signin/[id] |  |  |  |  |  |
| Sign In (password) | schermata |  | Sign-in pages | Browser | The page /signin/password_signin, titled Sign In: e-mail and password. | components/ui/AuthForms/PasswordSignIn.tsx | `[{"at": "app/signin/[id]/page.tsx:74", "has": "password_signin"}]` |  |  |  |  |  |  |
| Sign In (magic link) | schermata |  | Sign-in pages | Browser | The page /signin/email_signin, titled Sign In: the e-mail a one-time link is sent to. | components/ui/AuthForms/EmailSignIn.tsx | `[{"at": "app/signin/[id]/page.tsx:80", "has": "email_signin"}]` |  |  |  |  |  |  |
| Sign Up | schermata |  | Sign-in pages | Browser | The page /signin/signup: registration with e-mail and password. | components/ui/AuthForms/Signup.tsx | `[{"at": "app/signin/[id]/page.tsx:97", "has": "signup"}]` |  |  |  |  |  |  |
| Reset Password | schermata |  | Sign-in pages | Browser | The page /signin/forgot_password: the e-mail a password reset link is sent to. | components/ui/AuthForms/ForgotPassword.tsx | `[{"at": "app/signin/[id]/page.tsx:87", "has": "forgot_password"}]` |  |  |  |  |  |  |
| Update Password | schermata |  | Sign-in pages | Browser | The page /signin/update_password, for a signed-in user: the new password, twice. | components/ui/AuthForms/UpdatePassword.tsx | `[{"at": "app/signin/[id]/page.tsx:94", "has": "update_password"}]` |  |  |  |  |  |  |
| Third-party sign-in | schermata |  | Sign-in pages | Browser | The block with the GitHub button, under the sign-in and the reset forms. | components/ui/AuthForms/OauthSignIn.tsx, components/ui/AuthForms/Separator.tsx, utils/auth-helpers/client.ts::signInWithOAuth | `[{"at": "app/signin/[id]/page.tsx:104", "has": "Third-party sign-in"}]` |  |  |  |  |  |  |
| Account actions | servizio o API |  | Web app |  | The server actions of sign-in, registration, sign-out, password, name and e-mail; each answers with the address to go to. | utils/auth-helpers/server.ts, utils/supabase/server.ts | `[{"at": "utils/auth-helpers/server.ts:1", "has": "use server"}, {"at": "utils/auth-helpers/server.ts:166", "has": "signUp"}]` |  |  |  |  |  |  |
| Auth callback routes | servizio o API |  | Web app |  | Where a link of an e-mail or a third-party sign-in comes back: the code is exchanged for a session. | app/auth | `[{"at": "app/auth/callback/route.ts:6", "has": "GET"}, {"at": "app/auth/reset_password/route.ts:6", "has": "GET"}]` | GET /auth/callback, GET /auth/reset_password |  |  |  |  |  |
| Session middleware | autenticazione |  | Web app |  | Runs before every request that is not a static file and refreshes the session. | middleware.ts, utils/supabase/middleware.ts | `[{"at": "middleware.ts:4", "has": "middleware("}, {"at": "utils/supabase/middleware.ts:63", "has": "updateSession"}]` |  |  |  |  |  |  |
| Data queries | funzionalità |  | Web app |  | The reads of the pages, made with the session of the user and cached for one request. | utils/supabase/queries.ts | `[{"at": "utils/supabase/queries.ts:21", "has": "getProducts"}]` |  |  |  |  |  |  |
| Billing actions | servizio o API |  | Web app |  | The server actions that open a Stripe checkout and the Stripe customer portal. | utils/stripe/server.ts, utils/stripe/config.ts | `[{"at": "utils/stripe/server.ts:21", "has": "checkoutWithStripe"}, {"at": "utils/stripe/server.ts:122", "has": "createStripePortal"}]` |  |  |  |  |  |  |
| Stripe webhook | servizio o API |  | Web app |  | Receives the signed events of Stripe and passes on the ten kinds it knows. | app/api/webhooks/route.ts | `[{"at": "app/api/webhooks/route.ts:24", "has": "POST"}, {"at": "app/api/webhooks/route.ts:11", "has": "relevantEvents"}]` | POST /api/webhooks |  |  |  |  |  |
| Billing records | funzionalità |  | Web app |  | Writes customers, products, prices, subscriptions and billing details with the service role, past the row policies. | utils/supabase/admin.ts | `[{"at": "utils/supabase/admin.ts:15", "has": "supabaseAdmin"}]` |  |  |  |  |  |  |
| Session cookie | entità |  | Web app | Browser | The Supabase session of a person, kept in the cookies of the browser. | store:cookies/session | `[{"at": "utils/supabase/server.ts:25", "has": "cookieStore.set"}, {"at": "utils/supabase/middleware.ts:32", "has": "response.cookies.set"}]` |  |  |  |  |  |  |
| Preferred sign-in view | entità |  | Web app | Browser | The cookie with the last way of sign-in, password or magic link. | store:cookies/preferredSignInView | `[{"at": "app/signin/page.tsx:7", "has": "preferredSignInView"}]` |  |  |  |  |  |  |
| Generated database types | altro |  | Web app |  | The TypeScript types of the tables, generated from the local database. | types_db.ts | `[{"at": "package.json:18", "has": "types_db.ts"}, {"at": "utils/supabase/server.ts:3", "has": "@/types_db"}]` |  |  |  |  |  |  |
| Database | database |  | Next.js Subscription Starter | Supabase Postgres, Local Supabase services | The Postgres database of the site, with row policies: a person reads only its own profile and subscriptions, everyone reads the catalogue. | schema.sql, supabase/migrations | `[{"at": "schema.sql:5", "has": "create table users"}, {"at": "supabase/config.toml:25", "has": "major_version = 15"}]` |  |  |  |  |  |  |
| User account | entità |  | Database | Database | A person of the site as Supabase Auth keeps it: e-mail, password and metadata such as the name. | store:supabase/auth.users | `[{"at": "schema.sql:7", "has": "references auth.users"}]` |  |  |  |  |  |  |
| User profile | entità |  | Database | Database | Name, picture, billing address and payment method of a user. | store:supabase/users, schema.sql::users | `[{"at": "schema.sql:5", "has": "create table users"}]` |  |  |  |  |  |  |
| Customer | entità |  | Database | Database | The pair of a user and its Stripe customer; no policy lets a person read it. | store:supabase/customers, schema.sql::customers | `[{"at": "schema.sql:38", "has": "create table customers"}]` |  |  |  |  |  |  |
| Product | entità |  | Database | Database | A plan on sale, copied from Stripe. | store:supabase/products, schema.sql::products | `[{"at": "schema.sql:51", "has": "create table products"}]` |  |  |  |  |  |  |
| Price | entità |  | Database | Database | A price of a product, with its billing interval and trial days, copied from Stripe. | store:supabase/prices, schema.sql::prices | `[{"at": "schema.sql:74", "has": "create table prices"}]` |  |  |  |  |  |  |
| Subscription | entità |  | Database | Database | The subscription of a user to a price, with its status and dates, copied from Stripe. | store:supabase/subscriptions, schema.sql::subscriptions | `[{"at": "schema.sql:106", "has": "create table subscriptions"}]` |  |  |  |  |  |  |
| New user trigger | funzionalità |  | Database | Database | The trigger and the function that create the profile of every new account. | schema.sql::handle_new_user, schema.sql::on_auth_user_created | `[{"at": "schema.sql:30", "has": "on_auth_user_created"}]` |  |  |  |  |  |  |
| Schema migrations | altro |  | Database |  | The SQL files that build the schema, applied in order. | supabase/migrations | `[{"at": "package.json:19", "has": "supabase migration new"}]` |  |  |  |  |  |  |
| Seed file | altro |  | Database |  | The data a reset of the local database loads; empty in the repository. | supabase/seed.sql | `[{"at": "package.json:20", "has": "supabase/seed.sql"}]` |  |  |  |  |  |  |
| Local Supabase services | altro |  | Next.js Subscription Starter |  | The Supabase a developer runs on the own machine: API, Auth, Postgres, Studio and an e-mail catcher. | supabase/config.toml | `[{"at": "supabase/config.toml:3", "has": "project_id"}, {"at": "package.json:12", "has": "supabase start"}]` |  |  |  |  |  |  |
| Test catalogue | altro |  | Next.js Subscription Starter |  | Two products and four prices to create in a Stripe test account. | fixtures | `[{"at": "fixtures/stripe-fixtures.json:7", "has": "prod_hobby"}, {"at": "package.json:11", "has": "stripe fixtures"}]` |  |  |  |  |  |  |
| Visitor | attore | external |  |  | A person who has not signed in. |  | `[{"at": "components/ui/Pricing/Pricing.tsx:52", "has": "!user"}]` |  | components/ui/Pricing/Pricing.tsx:52, components/ui/Navbar/Navlinks.tsx:44 |  |  |  |  |
| Signed-in user | attore | external |  |  | A person with a session, subscribed or not. |  | `[{"at": "app/account/page.tsx:20", "has": "!user"}]` |  | app/account/page.tsx:20, components/ui/Navbar/Navlinks.tsx:28 |  |  |  |  |
| Product owner | attore | external |  |  | Who creates products and prices in the Stripe dashboard. |  | `[{"at": "components/ui/Pricing/Pricing.tsx:93", "has": "dashboard.stripe.com/products"}]` |  | components/ui/Pricing/Pricing.tsx:90 |  |  |  |  |
| Developer | attore | external |  |  | Who runs the scripts of the project. |  | `[{"at": "package.json:4", "has": "next dev"}]` |  | package.json:3 |  |  |  |  |
| Browser | dispositivo | external |  |  | The browser that opens the site and keeps its cookies. |  | `[{"at": "utils/supabase/client.ts:6", "has": "createBrowserClient"}]` |  | tsconfig.json:4, utils/supabase/client.ts:6 |  |  |  |  |
| Supabase Postgres | database | external |  |  | Hosts the database and answers the reads and the writes of the tables. |  | `[{"at": "utils/supabase/server.ts:12", "has": "NEXT_PUBLIC_SUPABASE_URL"}]` |  | utils/supabase/server.ts:12, utils/supabase/admin.ts:16 | supabase.postgres | provider | hosted Postgres database and its data API | API calls with supabase-js, with the key of the user session or the service role |
| Supabase Auth | autenticazione | external |  |  | Registers people, checks passwords, sends links and gives sessions. |  | `[{"at": "utils/auth-helpers/server.ts:141", "has": "auth.signInWithPassword"}]` |  | utils/auth-helpers/server.ts:141, utils/auth-helpers/client.ts:38, supabase/config.toml:68 | supabase.auth | provider | accounts, sessions and the e-mails of sign-in | API calls from server and browser, and redirects to the callback routes |
| GitHub OAuth | autenticazione | external |  |  | Signs a person in with a GitHub account. |  | `[{"at": "components/ui/AuthForms/OauthSignIn.tsx:18", "has": "github"}]` |  | components/ui/AuthForms/OauthSignIn.tsx:18, supabase/config.toml:130 | github.oauth | provider | third-party identity of a person | OAuth through Supabase Auth |
| Stripe | gateway | external |  |  | Sells the subscriptions and keeps their truth. |  | `[{"at": "utils/stripe/config.ts:3", "has": "new Stripe("}]` |  | utils/stripe/config.ts:3, utils/stripe/client.ts:7, app/api/webhooks/route.ts:33 | stripe | provider | payment processor: catalogue, checkout, customer portal and subscriptions | API calls, redirects to hosted pages and webhooks |
| Vercel | servizio o API | external |  |  | Builds and serves the site. |  | `[{"at": "utils/helpers.ts:12", "has": "NEXT_PUBLIC_VERCEL_URL"}]` |  | utils/helpers.ts:11, README.md:34 | vercel | provider | hosting of the site and its variables | deployment of the repository |

## 4. Flows

### Sign-in page choice

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Navigation bar, Sign-in pages, Preferred sign-in view, Sign In (password), Sign In (magic link) |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Navigation bar | Sign In |

**Effects**

| node | what |
| --- | --- |
| Sign-in pages | the sign-in page last used is open |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Navigation bar | click on Sign In | attiva | components/ui/Navbar/Navlinks.tsx:44 | /signin |
| 2 | Navigation bar | Sign-in pages | request of /signin | chiama | components/ui/Navbar/Navlinks.tsx:44 | /signin |
| 3 | Preferred sign-in view | Sign-in pages | last way of sign-in | legge | app/signin/page.tsx:7 | preferredSignInView |
| 4 | Sign-in pages | Sign In (password) | redirect to the default view | attiva | utils/auth-helpers/settings.ts:39 | password_signin |
| 5 | Sign-in pages | Sign In (magic link) | redirect to the preferred view | attiva | app/signin/page.tsx:10 | redirect( |

### Sign-up with e-mail and password

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Sign Up, Account actions, Supabase Auth, User account, Auth callback routes, Session cookie |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign Up | Sign up |
| rotta | Auth callback routes | GET /auth/callback from the confirmation link |

**Effects**

| node | what |
| --- | --- |
| User account | the account exists |
| Session cookie | the person is signed in |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Sign Up | e-mail and password | attiva | components/ui/AuthForms/Signup.tsx:32 | handleSubmit(e) |
| 2 | Sign Up | Account actions | registration form | chiama | components/ui/AuthForms/Signup.tsx:23 | signUp |
| 3 | Account actions | Supabase Auth | e-mail, password and return address | chiama | utils/auth-helpers/server.ts:182 | auth.signUp |
| 4 | Supabase Auth | User account | new account | scrive | schema.sql:20 | new user signs up via Supabase Auth |
| 5 | Account actions | Session cookie | session, when no confirmation is asked | scrive | utils/supabase/server.ts:25 | cookieStore.set |
| 6 | Supabase Auth | Visitor | confirmation link by e-mail, when confirmation is asked | trasferisce | utils/auth-helpers/server.ts:212 | confirmation link |
| 7 | Supabase Auth | Auth callback routes | code of the opened link | chiama | utils/auth-helpers/server.ts:186 | emailRedirectTo |
| 8 | Auth callback routes | Supabase Auth | code to exchange for a session | chiama | app/auth/callback/route.ts:15 | exchangeCodeForSession |
| 9 | Auth callback routes | Session cookie | session | scrive | utils/supabase/server.ts:25 | cookieStore.set |

### Profile creation

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | operativo |
| nodes | User account, New user trigger, User profile |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | New user trigger | a row inserted in auth.users |

**Effects**

| node | what |
| --- | --- |
| User profile | the profile exists |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User account | New user trigger | inserted account | attiva | schema.sql:31 | after insert on auth.users |
| 2 | User account | New user trigger | id, full name and picture | legge | schema.sql:26 | new.raw_user_meta_data |
| 3 | New user trigger | User profile | new profile | scrive | schema.sql:25 | insert into public.users |

### Sign-in with password

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Sign In (password), Account actions, Supabase Auth, Session cookie, Preferred sign-in view, Pricing Plans |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign In (password) | Sign in |

**Effects**

| node | what |
| --- | --- |
| Session cookie | the person is signed in |
| Pricing Plans | the home page is open |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Sign In (password) | e-mail and password | attiva | components/ui/AuthForms/PasswordSignIn.tsx:34 | handleSubmit(e) |
| 2 | Sign In (password) | Account actions | sign-in form | chiama | components/ui/AuthForms/PasswordSignIn.tsx:25 | signInWithPassword |
| 3 | Account actions | Supabase Auth | e-mail and password | chiama | utils/auth-helpers/server.ts:141 | auth.signInWithPassword |
| 4 | Account actions | Session cookie | session | scrive | utils/supabase/server.ts:25 | cookieStore.set |
| 5 | Account actions | Preferred sign-in view | password_signin | scrive | utils/auth-helpers/server.ts:153 | preferredSignInView |
| 6 | Sign In (password) | Pricing Plans | redirect to the address the action answered | attiva | utils/auth-helpers/client.ts:22 | router.push(redirectUrl) |

### Sign-in with magic link

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Sign In (magic link), Account actions, Supabase Auth, Preferred sign-in view, Auth callback routes, Session cookie, Account |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign In (magic link) | Sign in |
| rotta | Auth callback routes | GET /auth/callback from the magic link |

**Effects**

| node | what |
| --- | --- |
| Session cookie | the person is signed in |
| Account | the account page is open |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Sign In (magic link) | e-mail | attiva | components/ui/AuthForms/EmailSignIn.tsx:36 | handleSubmit(e) |
| 2 | Sign In (magic link) | Account actions | e-mail | chiama | components/ui/AuthForms/EmailSignIn.tsx:27 | signInWithEmail |
| 3 | Account actions | Supabase Auth | e-mail and return address, without creating accounts | chiama | utils/auth-helpers/server.ts:59 | auth.signInWithOtp |
| 4 | Account actions | Preferred sign-in view | email_signin | scrive | utils/auth-helpers/server.ts:71 | preferredSignInView |
| 5 | Supabase Auth | Visitor | magic link by e-mail | trasferisce | utils/auth-helpers/server.ts:75 | magic link |
| 6 | Supabase Auth | Auth callback routes | code of the opened link | chiama | utils/auth-helpers/server.ts:52 | emailRedirectTo |
| 7 | Auth callback routes | Supabase Auth | code to exchange for a session | chiama | app/auth/callback/route.ts:15 | exchangeCodeForSession |
| 8 | Auth callback routes | Session cookie | session | scrive | utils/supabase/server.ts:25 | cookieStore.set |
| 9 | Auth callback routes | Account | redirect with the outcome | attiva | app/auth/callback/route.ts:31 | /account |

### Sign-in with GitHub

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Third-party sign-in, Supabase Auth, GitHub OAuth, Auth callback routes, Session cookie, Account |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Third-party sign-in | GitHub |
| rotta | Auth callback routes | GET /auth/callback after GitHub |

**Effects**

| node | what |
| --- | --- |
| Session cookie | the person is signed in |
| Account | the account page is open |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Third-party sign-in | click on GitHub | attiva | components/ui/AuthForms/OauthSignIn.tsx:38 | handleSubmit(e) |
| 2 | Third-party sign-in | Supabase Auth | provider and return address | chiama | utils/auth-helpers/client.ts:38 | auth.signInWithOAuth |
| 3 | Supabase Auth | GitHub OAuth | request of authorization | chiama | supabase/config.toml:130 | auth.external.github |
| 4 | GitHub OAuth | Supabase Auth | identity of the person | trasferisce | supabase/config.toml:136 | GITHUB_REDIRECT_URI |
| 5 | Supabase Auth | Auth callback routes | sign-in code | chiama | utils/auth-helpers/client.ts:41 | redirectTo |
| 6 | Auth callback routes | Supabase Auth | code to exchange for a session | chiama | app/auth/callback/route.ts:15 | exchangeCodeForSession |
| 7 | Auth callback routes | Session cookie | session | scrive | utils/supabase/server.ts:25 | cookieStore.set |
| 8 | Auth callback routes | Account | redirect with the outcome | attiva | app/auth/callback/route.ts:31 | /account |

### Password reset request

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Reset Password, Account actions, Supabase Auth, Auth callback routes, Session cookie, Update Password |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Reset Password | Send Email |
| rotta | Auth callback routes | GET /auth/reset_password from the reset link |

**Effects**

| node | what |
| --- | --- |
| Update Password | the page for the new password is open, with a session |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Reset Password | e-mail | attiva | components/ui/AuthForms/ForgotPassword.tsx:36 | handleSubmit(e) |
| 2 | Reset Password | Account actions | e-mail | chiama | components/ui/AuthForms/ForgotPassword.tsx:27 | requestPasswordUpdate |
| 3 | Account actions | Supabase Auth | e-mail and return address | chiama | utils/auth-helpers/server.ts:106 | resetPasswordForEmail |
| 4 | Supabase Auth | Visitor | reset link by e-mail | trasferisce | utils/auth-helpers/server.ts:120 | password reset link |
| 5 | Supabase Auth | Auth callback routes | code of the opened link | chiama | utils/auth-helpers/server.ts:107 | redirectTo |
| 6 | Auth callback routes | Supabase Auth | code to exchange for a session | chiama | app/auth/reset_password/route.ts:15 | exchangeCodeForSession |
| 7 | Auth callback routes | Session cookie | session | scrive | utils/supabase/server.ts:25 | cookieStore.set |
| 8 | Auth callback routes | Update Password | redirect with the outcome | attiva | app/auth/reset_password/route.ts:31 | /signin/update_password |

### Password update

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Signed-in user, Update Password, Account actions, Supabase Auth, User account, Pricing Plans |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Update Password | Update Password |

**Effects**

| node | what |
| --- | --- |
| User account | the password is changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Update Password | new password, twice | attiva | components/ui/AuthForms/UpdatePassword.tsx:30 | handleSubmit(e) |
| 2 | Update Password | Account actions | new password | chiama | components/ui/AuthForms/UpdatePassword.tsx:21 | updatePassword |
| 3 | Account actions | Supabase Auth | new password | chiama | utils/auth-helpers/server.ts:240 | auth.updateUser |
| 4 | Supabase Auth | User account | new password | scrive | utils/auth-helpers/server.ts:240 | auth.updateUser |
| 5 | Update Password | Pricing Plans | redirect to the address the action answered | attiva | utils/auth-helpers/client.ts:22 | router.push(redirectUrl) |

### Sign-out

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Signed-in user, Navigation bar, Account actions, Supabase Auth, Session cookie, Sign-in pages |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Navigation bar | Sign out |

**Effects**

| node | what |
| --- | --- |
| Session cookie | the session is gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Navigation bar | click on Sign out | attiva | components/ui/Navbar/Navlinks.tsx:39 | submit |
| 2 | Navigation bar | Account actions | current path | chiama | components/ui/Navbar/Navlinks.tsx:37 | SignOut |
| 3 | Account actions | Supabase Auth | end of the session | chiama | utils/auth-helpers/server.ts:22 | auth.signOut |
| 4 | Account actions | Session cookie | empty value | scrive | utils/supabase/server.ts:34 | value: '' |
| 5 | Navigation bar | Sign-in pages | redirect to the address the action answered | attiva | utils/auth-helpers/client.ts:22 | router.push(redirectUrl) |

### Session refresh

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | Browser, Session middleware, Session cookie, Supabase Auth |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Session middleware | every path but the static files and the images |

**Effects**

| node | what |
| --- | --- |
| Session cookie | the session is fresh, or removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Session middleware | request of a page or a route | attiva | middleware.ts:18 | _next/static |
| 2 | Session cookie | Session middleware | session | legge | utils/supabase/middleware.ts:18 | request.cookies.get |
| 3 | Session middleware | Supabase Auth | session to check | chiama | utils/supabase/middleware.ts:71 | supabase.auth.getUser() |
| 4 | Session middleware | Session cookie | refreshed session | scrive | utils/supabase/middleware.ts:32 | response.cookies.set |

### Plan catalogue display

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Signed-in user, Pricing Plans, Data queries, Supabase Auth, Product, Price, Subscription |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Pricing Plans | GET / |

**Effects**

| node | what |
| --- | --- |
| Pricing Plans | the plans are shown, the current one marked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Pricing Plans | opening of the home page | attiva | app/page.tsx:9 | PricingPage |
| 2 | Signed-in user | Pricing Plans | opening of the home page | attiva | app/page.tsx:9 | PricingPage |
| 3 | Pricing Plans | Data queries | request of user, plans and subscription | chiama | app/page.tsx:13 | getProducts(supabase) |
| 4 | Data queries | Supabase Auth | session to check | chiama | utils/supabase/queries.ts:7 | supabase.auth.getUser() |
| 5 | Product | Data queries | active products | legge | utils/supabase/queries.ts:23 | products |
| 6 | Price | Data queries | active prices of the products | legge | utils/supabase/queries.ts:24 | prices(*) |
| 7 | Subscription | Data queries | active or trial subscription of the user | legge | utils/supabase/queries.ts:13 | subscriptions |

### Billing interval choice

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Signed-in user, Pricing Plans |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Pricing Plans | Monthly billing, Yearly billing |

**Effects**

| node | what |
| --- | --- |
| Pricing Plans | each plan shows its price for the interval |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Pricing Plans | monthly or yearly | attiva | components/ui/Pricing/Pricing.tsx:133 | setBillingInterval('year') |
| 2 | Signed-in user | Pricing Plans | monthly or yearly | attiva | components/ui/Pricing/Pricing.tsx:120 | setBillingInterval('month') |

### Subscription start without an account

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Pricing Plans, Sign Up |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Pricing Plans | Subscribe |

**Effects**

| node | what |
| --- | --- |
| Sign Up | the registration page is open |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Pricing Plans | click on Subscribe | attiva | components/ui/Pricing/Pricing.tsx:189 | handleStripeCheckout(price) |
| 2 | Pricing Plans | Sign Up | redirect to registration | attiva | components/ui/Pricing/Pricing.tsx:54 | /signin/signup |

### Subscription checkout

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale |
| nodes | Signed-in user, Pricing Plans, Billing actions, Supabase Auth, Billing records, Customer, Stripe |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Pricing Plans | Subscribe, Manage |

**Effects**

| node | what |
| --- | --- |
| Stripe | the checkout page of the price is open |
| Customer | the user has a Stripe customer |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Pricing Plans | click on Subscribe, or on Manage when subscribed | attiva | components/ui/Pricing/Pricing.tsx:189 | handleStripeCheckout(price) |
| 2 | Pricing Plans | Billing actions | price and current path | chiama | components/ui/Pricing/Pricing.tsx:57 | checkoutWithStripe |
| 3 | Billing actions | Supabase Auth | session to check | chiama | utils/stripe/server.ts:31 | supabase.auth.getUser() |
| 4 | Billing actions | Billing records | id and e-mail of the user | chiama | utils/stripe/server.ts:41 | createOrRetrieveCustomer |
| 5 | Customer | Billing records | Stripe customer of the user | legge | utils/supabase/admin.ts:124 | customers |
| 6 | Billing records | Stripe | customer to find, by id or by e-mail | chiama | utils/supabase/admin.ts:142 | stripe.customers.list |
| 7 | Billing records | Stripe | new customer with the e-mail and the user id | chiama | utils/supabase/admin.ts:108 | stripe.customers.create |
| 8 | Billing records | Customer | Stripe customer of the user | scrive | utils/supabase/admin.ts:98 | upsert |
| 9 | Billing actions | Stripe | customer, price, trial end and return addresses | chiama | utils/stripe/server.ts:89 | checkout.sessions.create |
| 10 | Pricing Plans | Stripe | redirect to the checkout session | chiama | components/ui/Pricing/Pricing.tsx:79 | redirectToCheckout |
| 11 | Stripe | Pricing Plans | return after payment or cancellation | attiva | utils/stripe/server.ts:64 | success_url |

### Subscription synchronisation

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | operativo |
| nodes | Stripe, Stripe webhook, Billing records, Customer, Subscription |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Stripe webhook | POST /api/webhooks, checkout.session.completed and customer.subscription.* |

**Effects**

| node | what |
| --- | --- |
| Subscription | the subscription is as on Stripe |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Stripe | Stripe webhook | completed checkout, or subscription created, updated or deleted | chiama | app/api/webhooks/route.ts:24 | POST |
| 2 | Stripe webhook | Billing records | subscription and customer | chiama | app/api/webhooks/route.ts:61 | manageSubscriptionStatusChange |
| 3 | Customer | Billing records | user of the Stripe customer | legge | utils/supabase/admin.ts:218 | customers |
| 4 | Billing records | Stripe | subscription to read | chiama | utils/supabase/admin.ts:228 | stripe.subscriptions.retrieve |
| 5 | Billing records | Subscription | status, price and dates | scrive | utils/supabase/admin.ts:267 | subscriptions |

### Billing details copy

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | operativo |
| nodes | Stripe, Stripe webhook, Billing records, Customer, User profile |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Stripe webhook | POST /api/webhooks, checkout.session.completed and customer.subscription.created |

**Effects**

| node | what |
| --- | --- |
| User profile | billing address and payment method are saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Stripe | Stripe webhook | new subscription or completed checkout | chiama | app/api/webhooks/route.ts:24 | POST |
| 2 | Stripe webhook | Billing records | subscription, marked as new | chiama | app/api/webhooks/route.ts:71 | manageSubscriptionStatusChange |
| 3 | Customer | Billing records | user of the Stripe customer | legge | utils/supabase/admin.ts:218 | customers |
| 4 | Billing records | Stripe | subscription with its default payment method to read | chiama | utils/supabase/admin.ts:228 | stripe.subscriptions.retrieve |
| 5 | Billing records | Stripe | name, phone and address of the payment method | chiama | utils/supabase/admin.ts:200 | stripe.customers.update |
| 6 | Billing records | User profile | billing address and payment method | scrive | utils/supabase/admin.ts:202 | users |

### Product synchronisation

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Product owner, Stripe, Stripe webhook, Billing records, Product |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Stripe webhook | POST /api/webhooks, product.* |

**Effects**

| node | what |
| --- | --- |
| Product | the product is as on Stripe |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Product owner | Stripe | new, changed or deleted product | attiva | components/ui/Pricing/Pricing.tsx:93 | dashboard.stripe.com/products |
| 2 | Stripe | Stripe webhook | product created, updated or deleted | chiama | app/api/webhooks/route.ts:24 | POST |
| 3 | Stripe webhook | Billing records | product | chiama | app/api/webhooks/route.ts:45 | upsertProductRecord |
| 4 | Stripe webhook | Billing records | deleted product | chiama | app/api/webhooks/route.ts:55 | deleteProductRecord |
| 5 | Billing records | Product | saved or deleted product | scrive | utils/supabase/admin.ts:31 | products |

### Price synchronisation

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Product owner, Stripe, Stripe webhook, Billing records, Price |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Stripe webhook | POST /api/webhooks, price.* |

**Effects**

| node | what |
| --- | --- |
| Price | the price is as on Stripe |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Product owner | Stripe | new, changed or deleted price | attiva | components/ui/Pricing/Pricing.tsx:93 | dashboard.stripe.com/products |
| 2 | Stripe | Stripe webhook | price created, updated or deleted | chiama | app/api/webhooks/route.ts:24 | POST |
| 3 | Stripe webhook | Billing records | price | chiama | app/api/webhooks/route.ts:49 | upsertPriceRecord |
| 4 | Stripe webhook | Billing records | deleted price | chiama | app/api/webhooks/route.ts:52 | deletePriceRecord |
| 5 | Billing records | Price | saved or deleted price, tried again while its product is missing | scrive | utils/supabase/admin.ts:56 | prices |

### Account page display

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Signed-in user, Account, Data queries, Supabase Auth, User profile, Subscription, Price, Product |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Account | GET /account |

**Effects**

| node | what |
| --- | --- |
| Account | plan, name and e-mail are shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Account | opening of the page | attiva | components/ui/Navbar/Navlinks.tsx:29 | /account |
| 2 | Account | Data queries | request of user, profile and subscription | chiama | app/account/page.tsx:16 | getUserDetails(supabase) |
| 3 | Data queries | Supabase Auth | session to check | chiama | utils/supabase/queries.ts:7 | supabase.auth.getUser() |
| 4 | User profile | Data queries | name of the user | legge | utils/supabase/queries.ts:35 | users |
| 5 | Subscription | Data queries | active or trial subscription | legge | utils/supabase/queries.ts:13 | subscriptions |
| 6 | Price | Data queries | price of the subscription | legge | utils/supabase/queries.ts:14 | prices(*, products(*)) |
| 7 | Product | Data queries | plan of the subscription | legge | utils/supabase/queries.ts:14 | products(*) |

### Account page refusal without a session

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Account, Data queries, Supabase Auth, Sign-in pages |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Account | GET /account |

**Effects**

| node | what |
| --- | --- |
| Sign-in pages | the sign-in page is open |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Account | opening of the page without a session | attiva | app/account/page.tsx:20 | !user |
| 2 | Account | Data queries | request of the user | chiama | app/account/page.tsx:15 | getUser(supabase) |
| 3 | Data queries | Supabase Auth | session to check | chiama | utils/supabase/queries.ts:7 | supabase.auth.getUser() |
| 4 | Account | Sign-in pages | redirect to /signin | attiva | app/account/page.tsx:21 | redirect('/signin') |

### Sign-in page refusal with a session

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Signed-in user, Sign-in pages, Supabase Auth, Pricing Plans |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Sign-in pages | GET /signin/[id] |

**Effects**

| node | what |
| --- | --- |
| Pricing Plans | the home page is open |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Sign-in pages | opening of a sign-in page other than Update Password | attiva | app/signin/[id]/page.tsx:51 | user && viewProp !== 'update_password' |
| 2 | Sign-in pages | Supabase Auth | session to check | chiama | app/signin/[id]/page.tsx:49 | supabase.auth.getUser() |
| 3 | Sign-in pages | Pricing Plans | redirect to / | attiva | app/signin/[id]/page.tsx:52 | redirect('/') |

### Name update

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Signed-in user, Your Name, Account actions, Supabase Auth, User account, Account |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Your Name | Update Name |

**Effects**

| node | what |
| --- | --- |
| User account | the name of the account is changed; the profile keeps the old one |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Your Name | new name | attiva | components/ui/AccountForms/NameForm.tsx:45 | handleSubmit(e) |
| 2 | Your Name | Account actions | new name | chiama | components/ui/AccountForms/NameForm.tsx:22 | updateName |
| 3 | Account actions | Supabase Auth | full name | chiama | utils/auth-helpers/server.ts:313 | auth.updateUser |
| 4 | Supabase Auth | User account | full name in the metadata of the account | scrive | utils/auth-helpers/server.ts:314 | full_name |
| 5 | Your Name | Account | redirect to the address the action answered | attiva | utils/auth-helpers/client.ts:22 | router.push(redirectUrl) |

### E-mail change

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Signed-in user, Your Email, Account actions, Supabase Auth, User account, Account |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Your Email | Update Email |

**Effects**

| node | what |
| --- | --- |
| User account | the e-mail is changed after both confirmations |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Your Email | new e-mail | attiva | components/ui/AccountForms/EmailForm.tsx:51 | handleSubmit(e) |
| 2 | Your Email | Account actions | new e-mail | chiama | components/ui/AccountForms/EmailForm.tsx:26 | updateEmail |
| 3 | Account actions | Supabase Auth | new e-mail and return address | chiama | utils/auth-helpers/server.ts:286 | auth.updateUser |
| 4 | Supabase Auth | Signed-in user | confirmation links to the old and the new address | trasferisce | utils/auth-helpers/server.ts:303 | both the old and new email addresses |
| 5 | Supabase Auth | User account | new e-mail, once confirmed | scrive | supabase/config.toml:92 | double_confirm_changes |
| 6 | Supabase Auth | Account | return from the link | attiva | utils/auth-helpers/server.ts:289 | emailRedirectTo |

### Customer portal opening

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale |
| nodes | Signed-in user, Your Plan, Billing actions, Supabase Auth, Billing records, Customer, Stripe, Account |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Your Plan | Open customer portal |

**Effects**

| node | what |
| --- | --- |
| Stripe | the customer portal is open |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Your Plan | click on Open customer portal | attiva | components/ui/AccountForms/CustomerPortalForm.tsx:60 | handleStripePortalRequest |
| 2 | Your Plan | Billing actions | current path | chiama | components/ui/AccountForms/CustomerPortalForm.tsx:42 | createStripePortal |
| 3 | Billing actions | Supabase Auth | session to check | chiama | utils/stripe/server.ts:128 | supabase.auth.getUser() |
| 4 | Billing actions | Billing records | id and e-mail of the user | chiama | utils/stripe/server.ts:139 | createOrRetrieveCustomer |
| 5 | Customer | Billing records | Stripe customer of the user | legge | utils/supabase/admin.ts:124 | customers |
| 6 | Billing records | Stripe | customer to check | chiama | utils/supabase/admin.ts:136 | stripe.customers.retrieve |
| 7 | Billing records | Customer | Stripe customer, when it was missing | scrive | utils/supabase/admin.ts:98 | upsert |
| 8 | Billing actions | Stripe | customer and return address | chiama | utils/stripe/server.ts:153 | billingPortal.sessions.create |
| 9 | Your Plan | Stripe | redirect to the portal | chiama | components/ui/AccountForms/CustomerPortalForm.tsx:44 | router.push(redirectUrl) |
| 10 | Stripe | Account | return from the portal | attiva | utils/stripe/server.ts:155 | return_url |

### Outcome notification

| field | value |
| --- | --- |
| area | comunicazioni |
| types | tecnico |
| nodes | Account actions, Billing actions, Auth callback routes, Notifications, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Account actions | a form sent |
| controllo dell'interfaccia | Billing actions | Subscribe or Open customer portal error |
| rotta | Auth callback routes | GET /auth/callback and GET /auth/reset_password |

**Effects**

| node | what |
| --- | --- |
| Notifications | a toast with the outcome is shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account actions | Notifications | status or error, in the address to go to | trasferisce | utils/auth-helpers/server.ts:154 | getStatusRedirect |
| 2 | Billing actions | Notifications | error, in the address to go to | trasferisce | utils/stripe/server.ts:104 | getErrorRedirect |
| 3 | Auth callback routes | Notifications | status or error, in the address of the redirect | trasferisce | app/auth/callback/route.ts:30 | getStatusRedirect |
| 4 | Browser | Notifications | parameters of the address | legge | components/ui/Toasts/toaster.tsx:22 | searchParams.get('status') |
| 5 | Notifications | Browser | address without those parameters | scrive | components/ui/Toasts/toaster.tsx:46 | router.replace |

### Catalogue copies

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | dati |
| nodes | Stripe, Product, Price |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Stripe | a product or a price changed on Stripe |

**Effects**

| node | what |
| --- | --- |
| Product | copy of the product |
| Price | copy of the price |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Stripe | Product | product | stessa informazione | schema.sql:49 | synced to our DB via Stripe webhooks |
| 2 | Stripe | Price | price | stessa informazione | schema.sql:70 | synced to our DB via Stripe webhooks |

### Subscription copies

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | dati |
| nodes | Stripe, Subscription |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Stripe | a subscription changed on Stripe |

**Effects**

| node | what |
| --- | --- |
| Subscription | copy of the subscription |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Stripe | Subscription | subscription | stessa informazione | schema.sql:103 | synced to our DB via Stripe webhooks |

### Customer identity copies

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | dati |
| nodes | User account, Customer, Stripe |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | User account | a user gets a Stripe customer |

**Effects**

| node | what |
| --- | --- |
| Customer | the user and the Stripe customer are tied |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User account | Customer | id of the user | stessa informazione | schema.sql:40 | references auth.users |
| 2 | User account | Stripe | id and e-mail of the user, in the customer of Stripe | stessa informazione | utils/supabase/admin.ts:107 | supabaseUUID |
| 3 | Stripe | Customer | id of the Stripe customer | stessa informazione | utils/supabase/admin.ts:98 | stripe_customer_id |

### Full name copies

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | User account, User profile |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | User account | a new account |

**Effects**

| node | what |
| --- | --- |
| User profile | copy of the name |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User account | User profile | full name and picture, copied once at registration | stessa informazione | schema.sql:26 | full_name |

### Database schema copies

| field | value |
| --- | --- |
| area | esercizio |
| types | dati |
| nodes | Database, Schema migrations, Generated database types |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Database | a change of the schema |

**Effects**

| node | what |
| --- | --- |
| Generated database types | copy of the schema as types |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Database | Schema migrations | tables, policies and trigger | stessa informazione | supabase/migrations/20230530034630_init.sql:5 | create table users |
| 2 | Database | Generated database types | tables and enumerations | stessa informazione | package.json:18 | gen types typescript |

### Local Supabase start

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Local Supabase services, Schema migrations, Database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Local Supabase services | npx supabase start |

**Effects**

| node | what |
| --- | --- |
| Database | the local database answers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Local Supabase services | supabase start | attiva | package.json:12 | npx supabase start |
| 2 | Schema migrations | Local Supabase services | migrations to run | legge | README.md:156 | run the migrations |
| 3 | Local Supabase services | Database | schema | scrive | README.md:156 | set up the database schema |

### Local database reset

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Local Supabase services, Schema migrations, Seed file, Database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Local Supabase services | npx supabase db reset |

**Effects**

| node | what |
| --- | --- |
| Database | the local database is new |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Local Supabase services | supabase db reset | attiva | package.json:16 | npx supabase db reset |
| 2 | Schema migrations | Local Supabase services | migrations to run | legge | package.json:16 | npx supabase db reset |
| 3 | Seed file | Local Supabase services | data to load | legge | README.md:188 | seed your local database |
| 4 | Local Supabase services | Database | schema and data | scrive | package.json:16 | npx supabase db reset |

### Seed export

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Supabase Postgres, Seed file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Supabase Postgres | npx supabase db dump |

**Effects**

| node | what |
| --- | --- |
| Seed file | the data is in the seed file |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Supabase Postgres | supabase db dump | attiva | package.json:20 | supabase db dump |
| 2 | Supabase Postgres | Seed file | data of the linked project | scrive | package.json:20 | supabase/seed.sql |

### Database types generation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Local Supabase services, Generated database types |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Local Supabase services | npx supabase gen types |

**Effects**

| node | what |
| --- | --- |
| Generated database types | the types follow the schema |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Local Supabase services | supabase gen types | attiva | package.json:18 | npx supabase gen types |
| 2 | Local Supabase services | Generated database types | types of the public schema | scrive | package.json:18 | > types_db.ts |

### Migration generation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Local Supabase services, Schema migrations |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Local Supabase services | npx supabase db diff |

**Effects**

| node | what |
| --- | --- |
| Schema migrations | a migration holds the change |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Local Supabase services | supabase db diff | attiva | package.json:19 | npx supabase db diff |
| 2 | Local Supabase services | Schema migrations | new migration | scrive | package.json:19 | supabase migration new |

### Schema push to Supabase

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Schema migrations, Supabase Postgres |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Schema migrations | npx supabase db push |

**Effects**

| node | what |
| --- | --- |
| Supabase Postgres | the hosted database has the schema |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Schema migrations | supabase db push | attiva | package.json:21 | npx supabase db push |
| 2 | Schema migrations | Supabase Postgres | migrations | trasferisce | README.md:209 | push those changes to your remote database |

### Schema pull from Supabase

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Supabase Postgres, Schema migrations |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Supabase Postgres | npx supabase db pull |

**Effects**

| node | what |
| --- | --- |
| Schema migrations | the local migrations hold the remote changes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Supabase Postgres | supabase db pull | attiva | package.json:22 | npx supabase db pull |
| 2 | Supabase Postgres | Schema migrations | changes of the remote schema | trasferisce | README.md:182 | pull down any schema changes |

### Test catalogue creation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Test catalogue, Stripe |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Test catalogue | stripe fixtures fixtures/stripe-fixtures.json |

**Effects**

| node | what |
| --- | --- |
| Stripe | the test account has products and prices |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Test catalogue | stripe fixtures | attiva | package.json:11 | stripe fixtures |
| 2 | Test catalogue | Stripe | test products and prices | trasferisce | fixtures/stripe-fixtures.json:8 | /v1/products |

### Local webhook forwarding

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Stripe, Stripe webhook |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Stripe | stripe listen |

**Effects**

| node | what |
| --- | --- |
| Stripe webhook | the local server receives the events |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Stripe | stripe listen | attiva | package.json:10 | stripe listen |
| 2 | Stripe | Stripe webhook | events of the account | trasferisce | package.json:10 | --forward-to=localhost:3000/api/webhooks |

### Site build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Web app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Web app | next build |

**Effects**

| node | what |
| --- | --- |
| Web app | the production build is ready |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Web app | next build | attiva | package.json:5 | next build |

### Deployment on Vercel

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Vercel, Web app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Vercel | deployment from the Vercel dashboard |

**Effects**

| node | what |
| --- | --- |
| Web app | the site is online |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Vercel | deployment, or a new one after a change of variables | attiva | README.md:83 | Redeploy |
| 2 | Vercel | Web app | address of the deployment | trasferisce | utils/helpers.ts:11 | automatically set by Vercel |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | yes |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | yes |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| npm-package | . | package.json |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | build | lint | test | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | module | app | web | yes | . | pnpm | package.json | pnpm-lock.yaml | typescript, javascript, css, sql | `[{"tool": "typescript", "version": "^5.4.5", "declared_in": "package.json"}, {"tool": "pnpm", "version": "lockfile 6.0", "declared_in": "pnpm-lock.yaml"}, {"tool": "supabase", "version": "^1.172.2", "declared_in": "package.json"}, {"tool": "postgres", "version": "15", "declared_in": "supabase/config.toml"}]` | nextjs, react, typescript, tailwind, postcss, autoprefixer, tailwindcss-animate, css-modules, radixui, shadcn, lucideicons, class-variance-authority, classnames, clsx, tailwind-merge, react-merge-refs, supabase, postgresql, stripe, vercel, eslint, prettier, pnpm | `{"command": "next dev --turbo", "declared_in": "package.json", "port": 3000}` | `{"command": "next build", "declared_in": "package.json"}` | `{"command": "next lint", "declared_in": "package.json"}` |  | Next.js subscription payments app that signs users in with Supabase, sells plans through Stripe Checkout and syncs products, prices and subscriptions from a Stripe webhook. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | used_by | note |
| --- | --- | --- | --- | --- | --- |
| Supabase | servizio o API | package.json:28, package.json:27, package.json:55, supabase/config.toml | supabase | utils/supabase/server.ts::createClient, utils/supabase/client.ts::createClient, utils/supabase/middleware.ts::createClient, utils/supabase/admin.ts::supabaseAdmin | the platform: its SDK packages, its CLI and its local services; what the code uses of it are supabase.auth and supabase.postgres |
| Supabase Postgres | database | utils/supabase/server.ts:12, utils/supabase/admin.ts:16, supabase/config.toml:25, schema.sql, supabase/migrations/20230530034630_init.sql | supabase.postgres | utils/supabase/queries.ts::getSubscription, utils/supabase/queries.ts::getProducts, utils/supabase/queries.ts::getUserDetails, utils/supabase/admin.ts::upsertProductRecord, utils/supabase/admin.ts::upsertPriceRecord, utils/supabase/admin.ts::deleteProductRecord, utils/supabase/admin.ts::deletePriceRecord, utils/supabase/admin.ts::upsertCustomerToSupabase, utils/supabase/admin.ts::createOrRetrieveCustomer, utils/supabase/admin.ts::copyBillingDetailsToCustomer, utils/supabase/admin.ts::manageSubscriptionStatusChange |  |
| Supabase Auth | autenticazione | supabase/config.toml:68, utils/supabase/server.ts:10, utils/supabase/client.ts:6 | supabase.auth | utils/auth-helpers/server.ts::SignOut, utils/auth-helpers/server.ts::signInWithEmail, utils/auth-helpers/server.ts::requestPasswordUpdate, utils/auth-helpers/server.ts::signInWithPassword, utils/auth-helpers/server.ts::signUp, utils/auth-helpers/server.ts::updatePassword, utils/auth-helpers/server.ts::updateEmail, utils/auth-helpers/server.ts::updateName, utils/auth-helpers/client.ts::signInWithOAuth, app/auth/callback/route.ts::GET, app/auth/reset_password/route.ts::GET, utils/supabase/middleware.ts::updateSession, utils/supabase/queries.ts::getUser, utils/stripe/server.ts::checkoutWithStripe, utils/stripe/server.ts::createStripePortal, components/ui/Navbar/Navbar.tsx::Navbar, app/signin/[id]/page.tsx::SignIn |  |
| Stripe | gateway | package.json:37, package.json:26, utils/stripe/config.ts:3, utils/stripe/client.ts:7 | stripe | utils/stripe/server.ts::checkoutWithStripe, utils/stripe/server.ts::createStripePortal, utils/supabase/admin.ts::createCustomerInStripe, utils/supabase/admin.ts::createOrRetrieveCustomer, utils/supabase/admin.ts::copyBillingDetailsToCustomer, utils/supabase/admin.ts::manageSubscriptionStatusChange, utils/stripe/client.ts::getStripe, components/ui/Pricing/Pricing.tsx::handleStripeCheckout, app/api/webhooks/route.ts::POST |  |
| GitHub OAuth | autenticazione | components/ui/AuthForms/OauthSignIn.tsx:18, supabase/config.toml:130, .env.example:2 | github.oauth |  | reached by Supabase Auth, never by the code of the project, which only names the provider |
| Vercel | servizio o API | utils/helpers.ts:11, README.md:34 | vercel | utils/helpers.ts::getURL |  |
| Inbucket | servizio o API | supabase/config.toml:55 | inbucket |  | only among the local Supabase services: it catches the e-mails of Supabase Auth |

## 9. Entry points

### route

| kind | module | method | path | handler | at | literal | middleware | static |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| page | . | GET | / | app/page.tsx::PricingPage | app/page.tsx:9 | PricingPage | middleware.ts::middleware |  |
| page | . | GET | /account | app/account/page.tsx::Account | app/account/page.tsx:12 | Account | middleware.ts::middleware |  |
| page | . | GET | /signin | app/signin/page.tsx::SignIn | app/signin/page.tsx:5 | SignIn | middleware.ts::middleware |  |
| page | . | GET | /signin/[id] | app/signin/[id]/page.tsx::SignIn | app/signin/[id]/page.tsx:20 | SignIn | middleware.ts::middleware |  |
| route handler | . | POST | /api/webhooks | app/api/webhooks/route.ts::POST | app/api/webhooks/route.ts:24 | POST | middleware.ts::middleware |  |
| route handler | . | GET | /auth/callback | app/auth/callback/route.ts::GET | app/auth/callback/route.ts:6 | GET | middleware.ts::middleware |  |
| route handler | . | GET | /auth/reset_password | app/auth/reset_password/route.ts::GET | app/auth/reset_password/route.ts:6 | GET | middleware.ts::middleware |  |
| metadata file | . | GET | /opengraph-image.png |  | app/opengraph-image.png |  |  | app/opengraph-image.png |
| static files | . | GET | /* |  | public |  |  | public |

### page

| module | template | route | title | layout | components | rendered_by | note | values |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| . | app/page.tsx | / | Pricing Plans | RootLayout | Pricing, LogoCloud | app/page.tsx::PricingPage |  |  |
| . | app/account/page.tsx | /account | Account | RootLayout | CustomerPortalForm, NameForm, EmailForm | app/account/page.tsx::Account |  |  |
| . | app/signin/page.tsx | /signin |  | RootLayout |  | app/signin/page.tsx::SignIn | draws nothing: it redirects to /signin/{view} |  |
| . | app/signin/[id]/page.tsx | /signin/[id] | Sign In, Sign Up, Reset Password or Update Password, after the id | RootLayout | PasswordSignIn, EmailSignIn, ForgotPassword, UpdatePassword, SignUp, Separator, OauthSignIn | app/signin/[id]/page.tsx::SignIn |  | email_signin, password_signin, forgot_password, update_password, signup |

### layout

| module | template | symbol | at | components | title |
| --- | --- | --- | --- | --- | --- |
| . | app/layout.tsx | app/layout.tsx::RootLayout | app/layout.tsx:22 | Navbar, Footer, Toaster | Next.js Subscription Starter |

### server_action

| module | symbol | at | used_by |
| --- | --- | --- | --- |
| . | utils/auth-helpers/server.ts::redirectToPath | utils/auth-helpers/server.ts:14 | utils/auth-helpers/client.ts:25 |
| . | utils/auth-helpers/server.ts::SignOut | utils/auth-helpers/server.ts:18 | components/ui/Navbar/Navlinks.tsx:37 |
| . | utils/auth-helpers/server.ts::signInWithEmail | utils/auth-helpers/server.ts:35 | components/ui/AuthForms/EmailSignIn.tsx:27 |
| . | utils/auth-helpers/server.ts::requestPasswordUpdate | utils/auth-helpers/server.ts:89 | components/ui/AuthForms/ForgotPassword.tsx:27 |
| . | utils/auth-helpers/server.ts::signInWithPassword | utils/auth-helpers/server.ts:134 | components/ui/AuthForms/PasswordSignIn.tsx:25 |
| . | utils/auth-helpers/server.ts::signUp | utils/auth-helpers/server.ts:166 | components/ui/AuthForms/Signup.tsx:23 |
| . | utils/auth-helpers/server.ts::updatePassword | utils/auth-helpers/server.ts:225 | components/ui/AuthForms/UpdatePassword.tsx:21 |
| . | utils/auth-helpers/server.ts::updateEmail | utils/auth-helpers/server.ts:267 | components/ui/AccountForms/EmailForm.tsx:26 |
| . | utils/auth-helpers/server.ts::updateName | utils/auth-helpers/server.ts:308 | components/ui/AccountForms/NameForm.tsx:22 |
| . | utils/stripe/server.ts::checkoutWithStripe | utils/stripe/server.ts:21 | components/ui/Pricing/Pricing.tsx:57 |
| . | utils/stripe/server.ts::createStripePortal | utils/stripe/server.ts:122 | components/ui/AccountForms/CustomerPortalForm.tsx:42 |

### action

| label | in | at | does | handler |
| --- | --- | --- | --- | --- |
| Logo | components/ui/Navbar/Navlinks.tsx | components/ui/Navbar/Navlinks.tsx:21 | GET / |  |
| Pricing | components/ui/Navbar/Navlinks.tsx | components/ui/Navbar/Navlinks.tsx:25 | GET / |  |
| Account | components/ui/Navbar/Navlinks.tsx | components/ui/Navbar/Navlinks.tsx:29 | GET /account |  |
| Sign out | components/ui/Navbar/Navlinks.tsx | components/ui/Navbar/Navlinks.tsx:37 | server action SignOut | utils/auth-helpers/server.ts::SignOut |
| Sign In | components/ui/Navbar/Navlinks.tsx | components/ui/Navbar/Navlinks.tsx:44 | GET /signin |  |
| Skip to content | components/ui/Navbar/Navbar.tsx | components/ui/Navbar/Navbar.tsx:14 | moves to the content of the page (#skip) |  |
| ACME | components/ui/Footer/Footer.tsx | components/ui/Footer/Footer.tsx:12 | GET / |  |
| Home | components/ui/Footer/Footer.tsx | components/ui/Footer/Footer.tsx:25 | GET / |  |
| About | components/ui/Footer/Footer.tsx | components/ui/Footer/Footer.tsx:33 | GET / |  |
| Careers | components/ui/Footer/Footer.tsx | components/ui/Footer/Footer.tsx:41 | GET / |  |
| Blog | components/ui/Footer/Footer.tsx | components/ui/Footer/Footer.tsx:49 | GET / |  |
| Privacy Policy | components/ui/Footer/Footer.tsx | components/ui/Footer/Footer.tsx:66 | GET / |  |
| Terms of Use | components/ui/Footer/Footer.tsx | components/ui/Footer/Footer.tsx:74 | GET / |  |
| Github Repository | components/ui/Footer/Footer.tsx | components/ui/Footer/Footer.tsx:86 | opens https://github.com/vercel/nextjs-subscription-payments |  |
| Vercel.com Link | components/ui/Footer/Footer.tsx | components/ui/Footer/Footer.tsx:101 | opens https://vercel.com |  |
| Stripe Dashboard | components/ui/Pricing/Pricing.tsx | components/ui/Pricing/Pricing.tsx:93 | opens https://dashboard.stripe.com/products, when there is no plan |  |
| Monthly billing | components/ui/Pricing/Pricing.tsx | components/ui/Pricing/Pricing.tsx:120 | shows the monthly prices |  |
| Yearly billing | components/ui/Pricing/Pricing.tsx | components/ui/Pricing/Pricing.tsx:133 | shows the yearly prices |  |
| Subscribe, or Manage when subscribed | components/ui/Pricing/Pricing.tsx | components/ui/Pricing/Pricing.tsx:189 | server action checkoutWithStripe, then redirect to Stripe Checkout; GET /signin/signup without a session | components/ui/Pricing/Pricing.tsx::handleStripeCheckout |
| Next.js Link | components/ui/LogoCloud/LogoCloud.tsx | components/ui/LogoCloud/LogoCloud.tsx:9 | opens https://nextjs.org |  |
| Vercel.com Link | components/ui/LogoCloud/LogoCloud.tsx | components/ui/LogoCloud/LogoCloud.tsx:18 | opens https://vercel.com |  |
| stripe.com Link | components/ui/LogoCloud/LogoCloud.tsx | components/ui/LogoCloud/LogoCloud.tsx:27 | opens https://stripe.com |  |
| supabase.io Link | components/ui/LogoCloud/LogoCloud.tsx | components/ui/LogoCloud/LogoCloud.tsx:36 | opens https://supabase.io |  |
| github.com Link | components/ui/LogoCloud/LogoCloud.tsx | components/ui/LogoCloud/LogoCloud.tsx:45 | opens https://github.com |  |
| Open customer portal | components/ui/AccountForms/CustomerPortalForm.tsx | components/ui/AccountForms/CustomerPortalForm.tsx:60 | server action createStripePortal, then the address of the portal | components/ui/AccountForms/CustomerPortalForm.tsx::handleStripePortalRequest |
| Choose your plan | components/ui/AccountForms/CustomerPortalForm.tsx | components/ui/AccountForms/CustomerPortalForm.tsx:72 | GET / |  |
| Update Name | components/ui/AccountForms/NameForm.tsx | components/ui/AccountForms/NameForm.tsx:45 | server action updateName; nothing when the name is the same | components/ui/AccountForms/NameForm.tsx::handleSubmit |
| Update Email | components/ui/AccountForms/EmailForm.tsx | components/ui/AccountForms/EmailForm.tsx:51 | server action updateEmail; nothing when the e-mail is the same | components/ui/AccountForms/EmailForm.tsx::handleSubmit |
| Sign in (e-mail and password) | components/ui/AuthForms/PasswordSignIn.tsx | components/ui/AuthForms/PasswordSignIn.tsx:34 | server action signInWithPassword | components/ui/AuthForms/PasswordSignIn.tsx::handleSubmit |
| Forgot your password? | components/ui/AuthForms/PasswordSignIn.tsx | components/ui/AuthForms/PasswordSignIn.tsx:70 | GET /signin/forgot_password |  |
| Sign in via magic link | components/ui/AuthForms/PasswordSignIn.tsx | components/ui/AuthForms/PasswordSignIn.tsx:76 | GET /signin/email_signin |  |
| Don't have an account? Sign up | components/ui/AuthForms/PasswordSignIn.tsx | components/ui/AuthForms/PasswordSignIn.tsx:82 | GET /signin/signup |  |
| Sign in (magic link) | components/ui/AuthForms/EmailSignIn.tsx | components/ui/AuthForms/EmailSignIn.tsx:36 | server action signInWithEmail | components/ui/AuthForms/EmailSignIn.tsx::handleSubmit |
| Sign in with email and password | components/ui/AuthForms/EmailSignIn.tsx | components/ui/AuthForms/EmailSignIn.tsx:66 | GET /signin/password_signin |  |
| Don't have an account? Sign up | components/ui/AuthForms/EmailSignIn.tsx | components/ui/AuthForms/EmailSignIn.tsx:71 | GET /signin/signup |  |
| Send Email | components/ui/AuthForms/ForgotPassword.tsx | components/ui/AuthForms/ForgotPassword.tsx:36 | server action requestPasswordUpdate | components/ui/AuthForms/ForgotPassword.tsx::handleSubmit |
| Sign in with email and password | components/ui/AuthForms/ForgotPassword.tsx | components/ui/AuthForms/ForgotPassword.tsx:64 | GET /signin/password_signin |  |
| Sign in via magic link | components/ui/AuthForms/ForgotPassword.tsx | components/ui/AuthForms/ForgotPassword.tsx:70 | GET /signin/email_signin |  |
| Don't have an account? Sign up | components/ui/AuthForms/ForgotPassword.tsx | components/ui/AuthForms/ForgotPassword.tsx:76 | GET /signin/signup |  |
| Sign up | components/ui/AuthForms/Signup.tsx | components/ui/AuthForms/Signup.tsx:32 | server action signUp | components/ui/AuthForms/Signup.tsx::handleSubmit |
| Sign in with email and password | components/ui/AuthForms/Signup.tsx | components/ui/AuthForms/Signup.tsx:69 | GET /signin/password_signin |  |
| Sign in via magic link | components/ui/AuthForms/Signup.tsx | components/ui/AuthForms/Signup.tsx:75 | GET /signin/email_signin |  |
| Update Password | components/ui/AuthForms/UpdatePassword.tsx | components/ui/AuthForms/UpdatePassword.tsx:30 | server action updatePassword | components/ui/AuthForms/UpdatePassword.tsx::handleSubmit |
| GitHub | components/ui/AuthForms/OauthSignIn.tsx | components/ui/AuthForms/OauthSignIn.tsx:38 | browser call signInWithOAuth, then the sign-in of GitHub through Supabase Auth | utils/auth-helpers/client.ts::signInWithOAuth |
| close of a toast | components/ui/Toasts/toaster.tsx | components/ui/Toasts/toaster.tsx:62 | closes the notification |  |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| . | middleware.ts::middleware | middleware.ts:4 | before every request whose path is not _next/static, _next/image, favicon.ico or an image file |
| . | components/ui/Toasts/toaster.tsx::Toaster | components/ui/Toasts/toaster.tsx:21 | in the browser, every time the parameters of the address change |

### trigger

| module | symbol | at | handler | runs |
| --- | --- | --- | --- | --- |
| . | schema.sql::on_auth_user_created | schema.sql:30 | schema.sql::handle_new_user | in the database, after a row is inserted in auth.users |

### event

| module | from | what | at | handler |
| --- | --- | --- | --- | --- |
| . | Stripe | product.created | app/api/webhooks/route.ts:43 | utils/supabase/admin.ts::upsertProductRecord |
| . | Stripe | product.updated | app/api/webhooks/route.ts:44 | utils/supabase/admin.ts::upsertProductRecord |
| . | Stripe | price.created | app/api/webhooks/route.ts:47 | utils/supabase/admin.ts::upsertPriceRecord |
| . | Stripe | price.updated | app/api/webhooks/route.ts:48 | utils/supabase/admin.ts::upsertPriceRecord |
| . | Stripe | price.deleted | app/api/webhooks/route.ts:51 | utils/supabase/admin.ts::deletePriceRecord |
| . | Stripe | product.deleted | app/api/webhooks/route.ts:54 | utils/supabase/admin.ts::deleteProductRecord |
| . | Stripe | customer.subscription.created | app/api/webhooks/route.ts:57 | utils/supabase/admin.ts::manageSubscriptionStatusChange |
| . | Stripe | customer.subscription.updated | app/api/webhooks/route.ts:58 | utils/supabase/admin.ts::manageSubscriptionStatusChange |
| . | Stripe | customer.subscription.deleted | app/api/webhooks/route.ts:59 | utils/supabase/admin.ts::manageSubscriptionStatusChange |
| . | Stripe | checkout.session.completed (mode subscription) | app/api/webhooks/route.ts:67 | utils/supabase/admin.ts::manageSubscriptionStatusChange |

### main

None.

### scheduled

None.

### test

None.

## 10. Routes and their callers

| module | method | path | from | caller | handler | address | how | sent_at |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| . | GET | / |  | components/ui/Navbar/Navlinks.tsx:21 | app/page.tsx::PricingPage |  |  |  |
| . | GET | / |  | components/ui/Navbar/Navlinks.tsx:25 | app/page.tsx::PricingPage |  |  |  |
| . | GET | /account |  | components/ui/Navbar/Navlinks.tsx:29 | app/account/page.tsx::Account |  |  |  |
| . | GET | /signin |  | components/ui/Navbar/Navlinks.tsx:44 | app/signin/page.tsx::SignIn |  |  |  |
| . | GET | / |  | components/ui/Footer/Footer.tsx:12 | app/page.tsx::PricingPage |  |  |  |
| . | GET | / |  | components/ui/Footer/Footer.tsx:25 | app/page.tsx::PricingPage |  |  |  |
| . | GET | / |  | components/ui/Footer/Footer.tsx:33 | app/page.tsx::PricingPage |  |  |  |
| . | GET | / |  | components/ui/Footer/Footer.tsx:41 | app/page.tsx::PricingPage |  |  |  |
| . | GET | / |  | components/ui/Footer/Footer.tsx:49 | app/page.tsx::PricingPage |  |  |  |
| . | GET | / |  | components/ui/Footer/Footer.tsx:66 | app/page.tsx::PricingPage |  |  |  |
| . | GET | / |  | components/ui/Footer/Footer.tsx:74 | app/page.tsx::PricingPage |  |  |  |
| . | GET | / |  | components/ui/AccountForms/CustomerPortalForm.tsx:72 | app/page.tsx::PricingPage |  |  |  |
| . | GET | /signin/[id] |  | components/ui/Pricing/Pricing.tsx:54 | app/signin/[id]/page.tsx::SignIn | /signin/signup | router.push |  |
| . | GET | / |  | components/ui/Pricing/Pricing.tsx:69 | app/page.tsx::PricingPage |  | router.push of the current path with an error |  |
| . | GET | /signin/[id] |  | components/ui/AuthForms/EmailSignIn.tsx:66 | app/signin/[id]/page.tsx::SignIn | /signin/password_signin |  |  |
| . | GET | /signin/[id] |  | components/ui/AuthForms/EmailSignIn.tsx:71 | app/signin/[id]/page.tsx::SignIn | /signin/signup |  |  |
| . | GET | /signin/[id] |  | components/ui/AuthForms/ForgotPassword.tsx:64 | app/signin/[id]/page.tsx::SignIn | /signin/password_signin |  |  |
| . | GET | /signin/[id] |  | components/ui/AuthForms/ForgotPassword.tsx:70 | app/signin/[id]/page.tsx::SignIn | /signin/email_signin |  |  |
| . | GET | /signin/[id] |  | components/ui/AuthForms/ForgotPassword.tsx:76 | app/signin/[id]/page.tsx::SignIn | /signin/signup |  |  |
| . | GET | /signin/[id] |  | components/ui/AuthForms/PasswordSignIn.tsx:70 | app/signin/[id]/page.tsx::SignIn | /signin/forgot_password |  |  |
| . | GET | /signin/[id] |  | components/ui/AuthForms/PasswordSignIn.tsx:76 | app/signin/[id]/page.tsx::SignIn | /signin/email_signin |  |  |
| . | GET | /signin/[id] |  | components/ui/AuthForms/PasswordSignIn.tsx:82 | app/signin/[id]/page.tsx::SignIn | /signin/signup |  |  |
| . | GET | /signin/[id] |  | components/ui/AuthForms/Signup.tsx:69 | app/signin/[id]/page.tsx::SignIn | /signin/password_signin |  |  |
| . | GET | /signin/[id] |  | components/ui/AuthForms/Signup.tsx:75 | app/signin/[id]/page.tsx::SignIn | /signin/email_signin |  |  |
| . | GET | /signin |  | app/account/page.tsx:21 | app/signin/page.tsx::SignIn |  | redirect |  |
| . | GET | /signin/[id] |  | app/signin/page.tsx:10 | app/signin/[id]/page.tsx::SignIn | /signin/{defaultView} | redirect |  |
| . | GET | /signin/[id] |  | app/signin/[id]/page.tsx:41 | app/signin/[id]/page.tsx::SignIn | /signin/{viewProp} | redirect |  |
| . | GET | / |  | app/signin/[id]/page.tsx:52 | app/page.tsx::PricingPage |  | redirect |  |
| . | GET | /signin |  | app/signin/[id]/page.tsx:54 | app/signin/page.tsx::SignIn |  | redirect |  |
| . | GET | /signin |  | app/auth/callback/route.ts:20 | app/signin/page.tsx::SignIn |  | redirect with an error |  |
| . | GET | /account |  | app/auth/callback/route.ts:31 | app/account/page.tsx::Account |  | redirect with a status |  |
| . | GET | /signin/[id] |  | app/auth/reset_password/route.ts:20 | app/signin/[id]/page.tsx::SignIn | /signin/forgot_password | redirect with an error |  |
| . | GET | /signin/[id] |  | app/auth/reset_password/route.ts:31 | app/signin/[id]/page.tsx::SignIn | /signin/update_password | redirect with a status |  |
| . | GET | /signin |  | utils/auth-helpers/server.ts:32 | app/signin/page.tsx::SignIn |  | address answered by a server action, pushed by the router | utils/auth-helpers/client.ts:22 |
| . | GET | /signin/[id] |  | utils/auth-helpers/server.ts:66 | app/signin/[id]/page.tsx::SignIn | /signin/email_signin | address answered by a server action, pushed by the router | utils/auth-helpers/client.ts:22 |
| . | GET | /signin/[id] |  | utils/auth-helpers/server.ts:73 | app/signin/[id]/page.tsx::SignIn | /signin/email_signin | address answered by a server action, pushed by the router | utils/auth-helpers/client.ts:22 |
| . | GET | /signin/[id] |  | utils/auth-helpers/server.ts:80 | app/signin/[id]/page.tsx::SignIn | /signin/email_signin | address answered by a server action, pushed by the router | utils/auth-helpers/client.ts:22 |
| . | GET | /signin/[id] |  | utils/auth-helpers/server.ts:112 | app/signin/[id]/page.tsx::SignIn | /signin/forgot_password | address answered by a server action, pushed by the router | utils/auth-helpers/client.ts:22 |
| . | GET | /signin/[id] |  | utils/auth-helpers/server.ts:118 | app/signin/[id]/page.tsx::SignIn | /signin/forgot_password | address answered by a server action, pushed by the router | utils/auth-helpers/client.ts:22 |
| . | GET | /signin/[id] |  | utils/auth-helpers/server.ts:125 | app/signin/[id]/page.tsx::SignIn | /signin/forgot_password | address answered by a server action, pushed by the router | utils/auth-helpers/client.ts:22 |
| . | GET | /signin/[id] |  | utils/auth-helpers/server.ts:148 | app/signin/[id]/page.tsx::SignIn | /signin/password_signin | address answered by a server action, pushed by the router | utils/auth-helpers/client.ts:22 |
| . | GET | / |  | utils/auth-helpers/server.ts:154 | app/page.tsx::PricingPage |  | address answered by a server action, pushed by the router | utils/auth-helpers/client.ts:22 |
| . | GET | /signin/[id] |  | utils/auth-helpers/server.ts:157 | app/signin/[id]/page.tsx::SignIn | /signin/password_signin | address answered by a server action, pushed by the router | utils/auth-helpers/client.ts:22 |
| . | GET | /signin/[id] |  | utils/auth-helpers/server.ts:192 | app/signin/[id]/page.tsx::SignIn | /signin/signup | address answered by a server action, pushed by the router | utils/auth-helpers/client.ts:22 |
| . | GET | / |  | utils/auth-helpers/server.ts:197 | app/page.tsx::PricingPage |  | address answered by a server action, pushed by the router | utils/auth-helpers/client.ts:22 |
| . | GET | /signin/[id] |  | utils/auth-helpers/server.ts:204 | app/signin/[id]/page.tsx::SignIn | /signin/signup | address answered by a server action, pushed by the router | utils/auth-helpers/client.ts:22 |
| . | GET | / |  | utils/auth-helpers/server.ts:210 | app/page.tsx::PricingPage |  | address answered by a server action, pushed by the router | utils/auth-helpers/client.ts:22 |
| . | GET | /signin/[id] |  | utils/auth-helpers/server.ts:216 | app/signin/[id]/page.tsx::SignIn | /signin/signup | address answered by a server action, pushed by the router | utils/auth-helpers/client.ts:22 |
| . | GET | /signin/[id] |  | utils/auth-helpers/server.ts:246 | app/signin/[id]/page.tsx::SignIn | /signin/update_password | address answered by a server action, pushed by the router | utils/auth-helpers/client.ts:22 |
| . | GET | / |  | utils/auth-helpers/server.ts:252 | app/page.tsx::PricingPage |  | address answered by a server action, pushed by the router | utils/auth-helpers/client.ts:22 |
| . | GET | /signin/[id] |  | utils/auth-helpers/server.ts:258 | app/signin/[id]/page.tsx::SignIn | /signin/update_password | address answered by a server action, pushed by the router | utils/auth-helpers/client.ts:22 |
| . | GET | /account |  | utils/auth-helpers/server.ts:274 | app/account/page.tsx::Account |  | address answered by a server action, pushed by the router | utils/auth-helpers/client.ts:22 |
| . | GET | /account |  | utils/auth-helpers/server.ts:295 | app/account/page.tsx::Account |  | address answered by a server action, pushed by the router | utils/auth-helpers/client.ts:22 |
| . | GET | /account |  | utils/auth-helpers/server.ts:301 | app/account/page.tsx::Account |  | address answered by a server action, pushed by the router | utils/auth-helpers/client.ts:22 |
| . | GET | /account |  | utils/auth-helpers/server.ts:319 | app/account/page.tsx::Account |  | address answered by a server action, pushed by the router | utils/auth-helpers/client.ts:22 |
| . | GET | /account |  | utils/auth-helpers/server.ts:325 | app/account/page.tsx::Account |  | address answered by a server action, pushed by the router | utils/auth-helpers/client.ts:22 |
| . | GET | /account |  | utils/auth-helpers/server.ts:331 | app/account/page.tsx::Account |  | address answered by a server action, pushed by the router | utils/auth-helpers/client.ts:22 |
| . | GET | /auth/callback | Supabase Auth | utils/auth-helpers/server.ts:37 | app/auth/callback/route.ts::GET |  | return address of the magic link |  |
| . | GET | /auth/callback | Supabase Auth | utils/auth-helpers/server.ts:167 | app/auth/callback/route.ts::GET |  | return address of the confirmation link |  |
| . | GET | /auth/callback | Supabase Auth | utils/auth-helpers/client.ts:37 | app/auth/callback/route.ts::GET |  | return address of the third-party sign-in |  |
| . | GET | /auth/reset_password | Supabase Auth | utils/auth-helpers/server.ts:90 | app/auth/reset_password/route.ts::GET |  | return address of the reset link |  |
| . | GET | /account | Supabase Auth | utils/auth-helpers/server.ts:283 | app/account/page.tsx::Account |  | return address of the e-mail change links |  |
| . | GET | / | Stripe | utils/stripe/server.ts:63 | app/page.tsx::PricingPage |  | cancel address of the checkout |  |
| . | GET | / | Stripe | utils/stripe/server.ts:64 | app/page.tsx::PricingPage |  | success address of the checkout: the path the Pricing Plans page passes |  |
| . | GET | / |  | utils/stripe/server.ts:104 | app/page.tsx::PricingPage |  | error address answered by a server action (the current path), pushed by the router | components/ui/Pricing/Pricing.tsx:64 |
| . | GET | / |  | utils/stripe/server.ts:112 | app/page.tsx::PricingPage |  | error address answered by a server action (the current path), pushed by the router | components/ui/Pricing/Pricing.tsx:64 |
| . | GET | /account | Stripe | utils/stripe/server.ts:155 | app/account/page.tsx::Account |  | return address of the customer portal |  |
| . | GET | /account |  | utils/stripe/server.ts:168 | app/account/page.tsx::Account |  | error address answered by a server action (the current path), pushed by the router | components/ui/AccountForms/CustomerPortalForm.tsx:44 |
| . | GET | /account |  | utils/stripe/server.ts:174 | app/account/page.tsx::Account |  | error address answered by a server action (the current path), pushed by the router | components/ui/AccountForms/CustomerPortalForm.tsx:44 |
| . | POST | /api/webhooks | Stripe | package.json:10 | app/api/webhooks/route.ts::POST |  | events forwarded to the local server by the Stripe CLI |  |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| supabase.auth | auth.signOut | utils/auth-helpers/server.ts:22 |
| supabase.auth | auth.signInWithOtp: magic link by e-mail, no new account | utils/auth-helpers/server.ts:59 |
| supabase.auth | auth.resetPasswordForEmail | utils/auth-helpers/server.ts:106 |
| supabase.auth | auth.signInWithPassword | utils/auth-helpers/server.ts:141 |
| supabase.auth | auth.signUp | utils/auth-helpers/server.ts:182 |
| supabase.auth | auth.updateUser: password | utils/auth-helpers/server.ts:240 |
| supabase.auth | auth.updateUser: e-mail | utils/auth-helpers/server.ts:286 |
| supabase.auth | auth.updateUser: full name in the metadata | utils/auth-helpers/server.ts:313 |
| supabase.auth | auth.signInWithOAuth, from the browser | utils/auth-helpers/client.ts:38 |
| supabase.auth | auth.exchangeCodeForSession | app/auth/callback/route.ts:15 |
| supabase.auth | auth.exchangeCodeForSession | app/auth/reset_password/route.ts:15 |
| supabase.auth | auth.getUser, which refreshes the session | utils/supabase/middleware.ts:71 |
| supabase.auth | auth.getUser | utils/supabase/queries.ts:7 |
| supabase.auth | auth.getUser | components/ui/Navbar/Navbar.tsx:10 |
| supabase.auth | auth.getUser | app/signin/[id]/page.tsx:49 |
| supabase.auth | auth.getUser | utils/stripe/server.ts:31 |
| supabase.auth | auth.getUser | utils/stripe/server.ts:128 |
| supabase.postgres | select of subscriptions with prices and products, trialing or active | utils/supabase/queries.ts:13 |
| supabase.postgres | select of active products with their active prices | utils/supabase/queries.ts:23 |
| supabase.postgres | select of the row of users | utils/supabase/queries.ts:35 |
| supabase.postgres | upsert of products | utils/supabase/admin.ts:31 |
| supabase.postgres | upsert of prices, tried again up to three times while the product is missing | utils/supabase/admin.ts:56 |
| supabase.postgres | delete of products | utils/supabase/admin.ts:78 |
| supabase.postgres | delete of prices | utils/supabase/admin.ts:88 |
| supabase.postgres | upsert of customers | utils/supabase/admin.ts:97 |
| supabase.postgres | select of customers by user | utils/supabase/admin.ts:124 |
| supabase.postgres | update of customers | utils/supabase/admin.ts:157 |
| supabase.postgres | update of users: billing address and payment method | utils/supabase/admin.ts:202 |
| supabase.postgres | select of customers by Stripe customer | utils/supabase/admin.ts:218 |
| supabase.postgres | upsert of subscriptions | utils/supabase/admin.ts:267 |
| stripe | customers.create | utils/supabase/admin.ts:108 |
| stripe | customers.retrieve | utils/supabase/admin.ts:136 |
| stripe | customers.list by e-mail | utils/supabase/admin.ts:142 |
| stripe | customers.update: name, phone and address | utils/supabase/admin.ts:200 |
| stripe | subscriptions.retrieve with the default payment method | utils/supabase/admin.ts:228 |
| stripe | checkout.sessions.create | utils/stripe/server.ts:89 |
| stripe | billingPortal.sessions.create | utils/stripe/server.ts:153 |
| stripe | loadStripe, from the browser | utils/stripe/client.ts:7 |
| stripe | redirectToCheckout, from the browser | components/ui/Pricing/Pricing.tsx:79 |
| stripe | POST /v1/products, two products, sent by the Stripe CLI (line 50 is the second) | fixtures/stripe-fixtures.json:8 |
| stripe | POST /v1/prices, four prices, sent by the Stripe CLI (the others are at lines 35, 62 and 77) | fixtures/stripe-fixtures.json:20 |

## 12. Stores

| store | kind | declared_in | node_type | holds | writes | reads |
| --- | --- | --- | --- | --- | --- | --- |
| supabase/auth.users | table of Supabase Auth | schema.sql:7 | entità | account of a person: e-mail, password, metadata | utils/auth-helpers/server.ts::signUp, utils/auth-helpers/server.ts::updatePassword, utils/auth-helpers/server.ts::updateEmail, utils/auth-helpers/server.ts::updateName, utils/auth-helpers/client.ts::signInWithOAuth | utils/supabase/queries.ts::getUser, components/ui/Navbar/Navbar.tsx::Navbar, app/signin/[id]/page.tsx::SignIn, utils/stripe/server.ts::checkoutWithStripe, utils/stripe/server.ts::createStripePortal, utils/supabase/middleware.ts::updateSession, utils/auth-helpers/server.ts::signInWithPassword, utils/auth-helpers/server.ts::signInWithEmail, utils/auth-helpers/server.ts::requestPasswordUpdate, schema.sql::handle_new_user |
| supabase/users | postgres table; a user reads and updates only its own row | schema.sql:5, supabase/migrations/20230530034630_init.sql:5, types_db.ts | entità |  | schema.sql::handle_new_user, utils/supabase/admin.ts::copyBillingDetailsToCustomer | utils/supabase/queries.ts::getUserDetails |
| supabase/customers | postgres table without policies: only the service role reaches it | schema.sql:38, supabase/migrations/20230530034630_init.sql:38, types_db.ts | entità |  | utils/supabase/admin.ts::upsertCustomerToSupabase, utils/supabase/admin.ts::createOrRetrieveCustomer | utils/supabase/admin.ts::createOrRetrieveCustomer, utils/supabase/admin.ts::manageSubscriptionStatusChange |
| supabase/products | postgres table, readable by everyone | schema.sql:51, supabase/migrations/20230530034630_init.sql:51, types_db.ts | entità |  | utils/supabase/admin.ts::upsertProductRecord, utils/supabase/admin.ts::deleteProductRecord | utils/supabase/queries.ts::getProducts, utils/supabase/queries.ts::getSubscription |
| supabase/prices | postgres table, readable by everyone | schema.sql:74, supabase/migrations/20230530034630_init.sql:74, types_db.ts | entità |  | utils/supabase/admin.ts::upsertPriceRecord, utils/supabase/admin.ts::deletePriceRecord | utils/supabase/queries.ts::getProducts, utils/supabase/queries.ts::getSubscription |
| supabase/subscriptions | postgres table; a user reads only its own rows | schema.sql:106, supabase/migrations/20230530034630_init.sql:106, types_db.ts | entità |  | utils/supabase/admin.ts::manageSubscriptionStatusChange | utils/supabase/queries.ts::getSubscription |
| cookies/session | browser cookies named by @supabase/ssr | utils/supabase/server.ts:17, utils/supabase/middleware.ts:16 | entità | the Supabase session | utils/supabase/server.ts::createClient, utils/supabase/middleware.ts::createClient, utils/supabase/client.ts::createClient | utils/supabase/server.ts::createClient, utils/supabase/middleware.ts::createClient, utils/supabase/client.ts::createClient |
| cookies/preferredSignInView | browser cookie | utils/auth-helpers/server.ts:71, utils/auth-helpers/server.ts:153 | entità | email_signin or password_signin | utils/auth-helpers/server.ts::signInWithEmail, utils/auth-helpers/server.ts::signInWithPassword | app/signin/page.tsx::SignIn, app/signin/[id]/page.tsx::SignIn |
| url/outcome | parameters of the address: status, status_description, error, error_description | utils/helpers.ts:71 | entità | the outcome of an action, for the toast of the page it goes to | utils/helpers.ts::getToastRedirect, components/ui/Toasts/toaster.tsx::Toaster | components/ui/Toasts/toaster.tsx::Toaster |
| url/disable_button | parameter of the address | utils/helpers.ts:93 | entità | that the button of the form is off after an e-mail was sent | utils/helpers.ts::getToastRedirect | app/signin/[id]/page.tsx::SignIn |
| memory/toasts | state of the browser page, outside React | components/ui/Toasts/use-toast.ts:132 | entità | the toast on screen, one at most | components/ui/Toasts/use-toast.ts::dispatch | components/ui/Toasts/use-toast.ts::useToast |

## 13. Configuration

| kind | declared_in | key | reads | default | value |
| --- | --- | --- | --- | --- | --- |
|  | .env.local.example:1 | NEXT_PUBLIC_SITE_URL | utils/helpers.ts:8, utils/helpers.ts:10 | http://localhost:3000/ |  |
|  |  | NEXT_PUBLIC_VERCEL_URL | utils/helpers.ts:12, utils/helpers.ts:14 |  |  |
|  | .env.local.example:5 | NEXT_PUBLIC_SUPABASE_URL | utils/supabase/server.ts:12, utils/supabase/client.ts:8, utils/supabase/middleware.ts:13, utils/supabase/admin.ts:16 |  |  |
|  | .env.local.example:4 | NEXT_PUBLIC_SUPABASE_ANON_KEY | utils/supabase/server.ts:13, utils/supabase/client.ts:9, utils/supabase/middleware.ts:14 |  |  |
|  | .env.local.example:6 | SUPABASE_SERVICE_ROLE_KEY | utils/supabase/admin.ts:17 |  |  |
|  |  | NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY_LIVE | utils/stripe/client.ts:8 |  |  |
|  | .env.local.example:9 | NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY | utils/stripe/client.ts:9 |  |  |
|  |  | STRIPE_SECRET_KEY_LIVE | utils/stripe/config.ts:4 |  |  |
|  | .env.local.example:10 | STRIPE_SECRET_KEY | utils/stripe/config.ts:4 |  |  |
|  | .env.local.example:11 | STRIPE_WEBHOOK_SECRET | app/api/webhooks/route.ts:27 |  |  |
|  | .env.example:1 | SUPABASE_AUTH_EXTERNAL_GITHUB_REDIRECT_URI | supabase/config.toml:136 |  |  |
|  | .env.example:2 | SUPABASE_AUTH_EXTERNAL_GITHUB_CLIENT_ID | supabase/config.toml:132 |  |  |
|  | .env.example:3 | SUPABASE_AUTH_EXTERNAL_GITHUB_SECRET | supabase/config.toml:134 |  |  |
|  |  | SUPABASE_AUTH_SMS_TWILIO_AUTH_TOKEN | supabase/config.toml:125 |  |  |
|  |  | S3_HOST | supabase/config.toml:153 |  |  |
|  |  | S3_REGION | supabase/config.toml:155 |  |  |
|  |  | S3_ACCESS_KEY | supabase/config.toml:157 |  |  |
|  |  | S3_SECRET_KEY | supabase/config.toml:159 |  |  |
| literal constant | utils/auth-helpers/settings.ts:2 | allowOauth | utils/auth-helpers/settings.ts:15 |  | yes |
| literal constant | utils/auth-helpers/settings.ts:3 | allowEmail | utils/auth-helpers/settings.ts:11, utils/auth-helpers/settings.ts:15, utils/auth-helpers/settings.ts:21 |  | yes |
| literal constant | utils/auth-helpers/settings.ts:4 | allowPassword | utils/auth-helpers/settings.ts:11, utils/auth-helpers/settings.ts:15, utils/auth-helpers/settings.ts:24, utils/auth-helpers/settings.ts:39 |  | yes |
| literal constant | utils/auth-helpers/settings.ts:8 | allowServerRedirect | utils/auth-helpers/settings.ts:48 |  | no |
| literal constant | utils/supabase/admin.ts:11 | TRIAL_PERIOD_DAYS | utils/supabase/admin.ts:52 |  | 0 |
| literal constant, the ten events of Stripe the webhook accepts | app/api/webhooks/route.ts:11 | relevantEvents | app/api/webhooks/route.ts:40 |  |  |
| framework configuration, the paths the middleware runs on | middleware.ts:9 | matcher |  |  |  |
| configuration of the local Supabase | supabase/config.toml:72 | auth.site_url |  |  | http://localhost:3000 |
| configuration of the local Supabase | supabase/config.toml:94 | auth.email.enable_confirmations |  |  | no |
| configuration of the local Supabase | supabase/config.toml:92 | auth.email.double_confirm_changes |  |  | yes |
| configuration of the local Supabase | supabase/config.toml:131 | auth.external.github.enabled |  |  | yes |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | in_daodan | port | port_in | surface | needs | note | ports | from_docs | configured_in | interactive |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | . | Web app | . | next, dev, --turbo | project | dichiarato | package.json:4 | next dev --turbo | Starts the Next.js development server of the web app, pages, server actions and API routes together. | not measured | 3000 | package.json:10 | web | `{"services": [{"name": "Supabase", "at": "utils/supabase/server.ts:12"}, {"name": "Stripe", "at": "utils/stripe/config.ts:4"}], "env": [{"name": "NEXT_PUBLIC_SUPABASE_URL", "at": "utils/supabase/server.ts:12"}, {"name": "NEXT_PUBLIC_SUPABASE_ANON_KEY", "at": "utils/supabase/server.ts:13"}, {"name": "SUPABASE_SERVICE_ROLE_KEY", "at": "utils/supabase/admin.ts:17"}, {"name": "STRIPE_SECRET_KEY", "at": "utils/stripe/config.ts:4"}, {"name": "STRIPE_WEBHOOK_SECRET", "at": "app/api/webhooks/route.ts:27"}, {"name": "NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY", "at": "utils/stripe/client.ts:9"}], "commands": [{"name": "pnpm install", "at": "README.md:127"}, {"name": "npx supabase start", "at": "README.md:159"}, {"name": "stripe listen --forward-to=localhost:3000/api/webhooks", "at": "README.md:243"}], "files": [{"name": ".env.local, made from .env.local.example or pulled from Vercel", "at": "README.md:153"}]}` | The README calls it as pnpm dev (README.md:240). Port 3000 is the one stripe:listen, NEXT_PUBLIC_SITE_URL and the Supabase site_url name; the command itself gives none. The Supabase stack is needed only for local data: a hosted project works with its own address and keys. |  |  |  |  |
| starts | . | Web app | . | next, start | project | dichiarato | package.json:6 | next start | Serves the production build of the web app. | not measured | 3000 | package.json:10 | web | `{"services": [{"name": "Supabase", "at": "utils/supabase/server.ts:12"}, {"name": "Stripe", "at": "utils/stripe/config.ts:4"}], "env": [{"name": "NEXT_PUBLIC_SUPABASE_URL", "at": "utils/supabase/server.ts:12"}, {"name": "NEXT_PUBLIC_SUPABASE_ANON_KEY", "at": "utils/supabase/server.ts:13"}, {"name": "SUPABASE_SERVICE_ROLE_KEY", "at": "utils/supabase/admin.ts:17"}, {"name": "STRIPE_SECRET_KEY", "at": "utils/stripe/config.ts:4"}, {"name": "STRIPE_WEBHOOK_SECRET", "at": "app/api/webhooks/route.ts:27"}], "commands": [{"name": "next build", "at": "package.json:5"}]}` | The command gives no port: 3000 is the one the rest of the project names for the site. |  |  |  |  |
| starts | . |  | . | npx, supabase, start | project | dichiarato | package.json:12 | npx supabase start | Starts the local Supabase services (API, Auth, Postgres, Studio, e-mail catcher) and runs the migrations. | not measured | 54321 | supabase/config.toml:8 |  | `{"env": [{"name": "SUPABASE_AUTH_EXTERNAL_GITHUB_CLIENT_ID", "at": "supabase/config.toml:132"}, {"name": "SUPABASE_AUTH_EXTERNAL_GITHUB_SECRET", "at": "supabase/config.toml:134"}, {"name": "SUPABASE_AUTH_EXTERNAL_GITHUB_REDIRECT_URI", "at": "supabase/config.toml:136"}], "commands": [{"name": "pnpm install", "at": "package.json:55"}], "files": [{"name": ".env, made from .env.example", "at": "README.md:154"}], "tools": [{"name": "Docker", "at": "README.md:151"}]}` | It is also what prepares the database of a local run (README.md:156). The pooler and the analytics ports of config.toml are of services that are off. | `[{"service": "Supabase API", "port": 54321, "port_in": "supabase/config.toml:8"}, {"service": "Postgres", "port": 54322, "port_in": "supabase/config.toml:20"}, {"service": "Supabase Studio", "port": 54323, "port_in": "supabase/config.toml:49"}, {"service": "Inbucket web interface", "port": 54324, "port_in": "supabase/config.toml:58"}]` |  |  |  |
| starts | . |  | . | pnpm, run, supabase:restart | project | dichiarato | package.json:15 | "supabase:restart" | Stops the local Supabase services and starts them again. | not measured | 54321 | supabase/config.toml:8 |  | `{"tools": [{"name": "Docker", "at": "README.md:151"}], "commands": [{"name": "npx supabase stop", "at": "package.json:13"}, {"name": "npx supabase start", "at": "package.json:12"}]}` | It calls npm although the lock file of the project is pnpm's. |  |  |  |  |
| starts | . |  | . | stripe, listen, --forward-to=localhost:3000/api/webhooks | project | dichiarato | package.json:10 | stripe listen --forward-to=localhost:3000/api/webhooks | Forwards the events of the Stripe account to the webhook of the local server, for as long as it runs. | not measured |  |  |  | `{"commands": [{"name": "stripe login", "at": "README.md:222"}, {"name": "next dev --turbo", "at": "README.md:243"}], "tools": [{"name": "Stripe CLI", "at": "README.md:219"}], "services": [{"name": "Stripe", "at": "package.json:10"}]}` | It listens on no port of its own: localhost:3000 is the server it forwards to. |  |  |  |  |
| builds | . | Web app | . | next, build | project | dichiarato | package.json:5 | next build | Builds the web app for production. | not measured |  |  |  | `{"env": [{"name": "NEXT_PUBLIC_SUPABASE_URL", "at": "utils/supabase/client.ts:8"}, {"name": "NEXT_PUBLIC_SUPABASE_ANON_KEY", "at": "utils/supabase/client.ts:9"}, {"name": "SUPABASE_SERVICE_ROLE_KEY", "at": "utils/supabase/admin.ts:17"}, {"name": "NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY", "at": "utils/stripe/client.ts:9"}, {"name": "NEXT_PUBLIC_SITE_URL", "at": "utils/helpers.ts:8"}], "commands": [{"name": "pnpm install", "at": "README.md:127"}]}` | The NEXT_PUBLIC_ variables are written into the browser code at build time. |  |  |  |  |
| prepares | . |  | . | pnpm, install | project | dichiarato | README.md:127 | pnpm install | Installs the dependencies, the Supabase CLI included. | not measured |  |  |  | `{"tools": [{"name": "pnpm", "at": "README.md:124"}]}` |  |  | yes | pnpm-lock.yaml:1 |  |
| prepares | . |  | . | npx, supabase, db, reset | project | dichiarato | package.json:16 | npx supabase db reset | Recreates the local database from the migrations and loads supabase/seed.sql. | not measured |  |  |  | `{"commands": [{"name": "npx supabase start", "at": "package.json:12"}], "tools": [{"name": "Docker", "at": "README.md:151"}]}` | It deletes the data of the local database. The tracked seed.sql is empty, so nothing is loaded until it is generated. |  |  |  |  |
| prepares | . |  | . | npx, supabase, db, dump, --data-only, -f, supabase/seed.sql | project | dichiarato | package.json:20 | supabase db dump --data-only -f supabase/seed.sql | Writes the data of the linked Supabase project to supabase/seed.sql, for the next reset of the local database. | not measured |  |  |  | `{"commands": [{"name": "npx supabase link", "at": "README.md:175"}], "tools": [{"name": "Docker", "at": "README.md:151"}], "services": [{"name": "Supabase", "at": "README.md:188"}]}` |  |  |  |  |  |
| prepares | . |  | . | npx, supabase, link | project | dichiarato | package.json:17 | npx supabase link | Links the local folder to a hosted Supabase project, before its schema or data is pulled. | not measured |  |  |  | `{"services": [{"name": "Supabase", "at": "README.md:180"}]}` | It needs an account and a project of Supabase. |  |  |  | yes |
| prepares | . |  | . | pnpm, run, supabase:generate-types | project | dichiarato | package.json:18 | "supabase:generate-types" | Generates the TypeScript types of the database from the local schema into types_db.ts. | not measured |  |  |  | `{"commands": [{"name": "npx supabase start", "at": "package.json:12"}]}` | The generated file is tracked, so a start does not need this step until the schema changes. |  |  |  |  |
| prepares | . |  | . | stripe, login | project | dichiarato | package.json:9 | stripe login | Signs the Stripe CLI in to a Stripe account, in the browser. | not measured |  |  |  | `{"services": [{"name": "Stripe", "at": "README.md:219"}], "tools": [{"name": "Stripe CLI", "at": "README.md:219"}]}` |  |  |  |  | yes |
| prepares | . |  | . | stripe, fixtures, fixtures/stripe-fixtures.json | project | dichiarato | package.json:11 | stripe fixtures fixtures/stripe-fixtures.json | Creates two test products and four prices in the Stripe account; the webhook copies them to the database. | not measured |  |  |  | `{"commands": [{"name": "stripe login", "at": "README.md:222"}, {"name": "stripe listen --forward-to=localhost:3000/api/webhooks", "at": "README.md:87"}], "files": [{"name": "fixtures/stripe-fixtures.json", "at": "fixtures/stripe-fixtures.json:5"}], "tools": [{"name": "Stripe CLI", "at": "README.md:100"}], "services": [{"name": "Stripe", "at": "fixtures/stripe-fixtures.json:8"}]}` |  |  |  |  |  |
| prepares | . |  | . | pnpm, dlx, vercel, login | project | dichiarato | README.md:133 | pnpm dlx vercel login | Signs the Vercel CLI in to a Vercel account. | not measured |  |  |  | `{"services": [{"name": "Vercel", "at": "README.md:130"}]}` |  |  | yes |  | yes |
| prepares | . |  | . | pnpm, dlx, vercel, link | project | dichiarato | README.md:134 | pnpm dlx vercel link | Links the local folder to its Vercel project. | not measured |  |  |  | `{"commands": [{"name": "pnpm dlx vercel login", "at": "README.md:133"}], "services": [{"name": "Vercel", "at": "README.md:130"}]}` |  |  | yes |  | yes |
| prepares | . |  | . | pnpm, dlx, vercel, env, pull, .env.local | project | dichiarato | README.md:142 | pnpm dlx vercel env pull .env.local | Downloads the development variables of the Vercel project to .env.local, for a run without a local Supabase. | not measured |  |  |  | `{"commands": [{"name": "pnpm dlx vercel link", "at": "README.md:134"}], "services": [{"name": "Vercel", "at": "README.md:139"}]}` | The service role key is not downloaded: it is set by hand from the Supabase dashboard. |  | yes |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | whole_system | in_daodan | port | port_in | surface | before | needs | rests_on | env |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts |  | Web app | . | next, dev, --turbo | proposal | proposto | Starts the local Supabase services, the webhook forwarding and the web app. | No file starts the parts together; the three scripts do, with the webhook forwarding and the development server running at the same time in two terminals. | yes | not measured | 3000 | package.json:10 | web | `[{"root": ".", "argv": ["pnpm", "install"], "declared_in": "README.md:127"}, {"root": ".", "argv": ["npx", "supabase", "start"], "declared_in": "package.json:12"}, {"root": ".", "argv": ["stripe", "login"], "declared_in": "package.json:9"}, {"root": ".", "argv": ["stripe", "listen", "--forward-to=localhost:3000/api/webhooks"], "declared_in": "package.json:10"}]` | `{"services": [{"name": "Stripe", "at": "utils/stripe/config.ts:4"}], "env": [{"name": "NEXT_PUBLIC_SUPABASE_URL", "at": "utils/supabase/server.ts:12"}, {"name": "NEXT_PUBLIC_SUPABASE_ANON_KEY", "at": "utils/supabase/server.ts:13"}, {"name": "SUPABASE_SERVICE_ROLE_KEY", "at": "utils/supabase/admin.ts:17"}, {"name": "STRIPE_SECRET_KEY", "at": "utils/stripe/config.ts:4"}, {"name": "STRIPE_WEBHOOK_SECRET", "at": "app/api/webhooks/route.ts:27"}, {"name": "NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY", "at": "utils/stripe/client.ts:9"}], "files": [{"name": ".env.local", "at": "README.md:153"}, {"name": ".env", "at": "README.md:154"}], "tools": [{"name": "Docker", "at": "README.md:151"}, {"name": "Stripe CLI", "at": "README.md:219"}]}` | README.md:127, package.json:4, package.json:9, package.json:10, package.json:12, README.md:243 |  |
| debug | . | Web app | . | next, dev, --turbo | proposal | proposto | Starts the development server with the Node inspector open for server code. | Nothing declares a debug command; the development server runs on Node, whose inspector is opened with --inspect, passed here through NODE_OPTIONS to the same start. |  | not measured | 3000 | package.json:10 | web | `[{"root": ".", "argv": ["pnpm", "install"], "declared_in": "README.md:127"}]` |  | package.json:4, package.json:33 | `{"NODE_OPTIONS": "--inspect"}` |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NEXT_PUBLIC_SITE_URL | The public address of the site. | no | . | starts, builds | utils/helpers.ts:8, utils/helpers.ts:10 | no | return addresses of sign-in e-mails and of Stripe, on a site that is not localhost | utils/helpers.ts:16 | `[{"where": "template", "at": ".env.local.example:1", "how": "literal"}, {"where": "docs", "at": "README.md:44", "how": "variable"}]` |
| NEXT_PUBLIC_VERCEL_URL | The address of the deployment, which Vercel sets by itself. | no | . | starts, builds | utils/helpers.ts:12, utils/helpers.ts:14 | no | return addresses on a Vercel deployment without its own site address | utils/helpers.ts:16 |  |
| NEXT_PUBLIC_SUPABASE_URL | The address of the Supabase project; the local API in the template. | no | . | starts, builds | utils/supabase/server.ts:12, utils/supabase/client.ts:8, utils/supabase/middleware.ts:13, utils/supabase/admin.ts:16 | yes |  |  | `[{"where": "template", "at": ".env.local.example:5", "how": "literal"}, {"where": "docs", "at": "README.md:60", "how": "variable"}]` |
| NEXT_PUBLIC_SUPABASE_ANON_KEY | The anonymous key of the Supabase project; it is sent to the browser by design and the rows are protected by policies. | yes | . | starts, builds | utils/supabase/server.ts:13, utils/supabase/client.ts:9, utils/supabase/middleware.ts:14 | yes |  |  | `[{"where": "template", "at": ".env.local.example:4", "how": "literal"}, {"where": "docs", "at": "README.md:60", "how": "variable"}]` |
| SUPABASE_SERVICE_ROLE_KEY | The service role key of Supabase, which passes over the row policies, for the billing records. | yes | . | starts, builds | utils/supabase/admin.ts:17 | yes |  |  | `[{"where": "template", "at": ".env.local.example:6", "how": "empty"}, {"where": "docs", "at": "README.md:60", "how": "variable"}]` |
| NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY | The publishable key of Stripe in test mode; it is sent to the browser by design. | yes | . | starts, builds | utils/stripe/client.ts:9 | no | redirect to Stripe Checkout |  | `[{"where": "template", "at": ".env.local.example:9", "how": "empty"}, {"where": "docs", "at": "README.md:79", "how": "variable"}]` |
| NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY_LIVE | The publishable key of Stripe in live mode; when it is set it comes before NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY. | yes | . | starts, builds | utils/stripe/client.ts:8 | no | redirect to Stripe Checkout in live mode |  |  |
| STRIPE_SECRET_KEY | The secret key of Stripe in test mode. | yes | . | starts | utils/stripe/config.ts:4 | no | checkout, customer portal and subscription synchronisation |  | `[{"where": "template", "at": ".env.local.example:10", "how": "empty"}, {"where": "docs", "at": "README.md:79", "how": "variable"}]` |
| STRIPE_SECRET_KEY_LIVE | The secret key of Stripe in live mode; when it is set it comes before STRIPE_SECRET_KEY. | yes | . | starts | utils/stripe/config.ts:4 | no | Stripe calls in live mode |  |  |
| STRIPE_WEBHOOK_SECRET | The secret that signs the events of the Stripe webhook. | yes | . | starts | app/api/webhooks/route.ts:27 | no | Stripe webhook (every event is answered 400 without it) |  | `[{"where": "template", "at": ".env.local.example:11", "how": "empty"}, {"where": "docs", "at": "README.md:79", "how": "variable"}, {"where": "docs", "at": "README.md:233", "how": "variable"}]` |
| SUPABASE_AUTH_EXTERNAL_GITHUB_CLIENT_ID | The client id of the GitHub OAuth app, for the local Supabase. | no | . | starts | supabase/config.toml:132 | no | sign-in with GitHub on the local Supabase |  | `[{"where": "template", "at": ".env.example:2", "how": "empty"}]` |
| SUPABASE_AUTH_EXTERNAL_GITHUB_SECRET | The secret of the GitHub OAuth app, for the local Supabase. | yes | . | starts | supabase/config.toml:134 | no | sign-in with GitHub on the local Supabase |  | `[{"where": "template", "at": ".env.example:3", "how": "empty"}]` |
| SUPABASE_AUTH_EXTERNAL_GITHUB_REDIRECT_URI | The address GitHub sends the person back to, for the local Supabase. | no | . | starts | supabase/config.toml:136 | no | sign-in with GitHub on the local Supabase |  | `[{"where": "template", "at": ".env.example:1", "how": "literal"}]` |
| SUPABASE_AUTH_SMS_TWILIO_AUTH_TOKEN | The Twilio token of the local Supabase, whose provider is not enabled. | yes | . | starts | supabase/config.toml:125 | no | text messages through Twilio, off in the configuration |  |  |
| S3_HOST | The S3 bucket address of the experimental storage engine. | no | . | starts | supabase/config.toml:153 | no | experimental storage of the local Postgres on S3, off in the configuration |  |  |
| S3_REGION | The S3 region of the experimental storage engine. | no | . | starts | supabase/config.toml:155 | no | experimental storage of the local Postgres on S3, off in the configuration |  |  |
| S3_ACCESS_KEY | The S3 access key of the experimental storage engine. | yes | . | starts | supabase/config.toml:157 | no | experimental storage of the local Postgres on S3, off in the configuration |  |  |
| S3_SECRET_KEY | The S3 secret key of the experimental storage engine. | yes | . | starts | supabase/config.toml:159 | no | experimental storage of the local Postgres on S3, off in the configuration |  |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | external | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | Sign In (password) | form | handleSubmit(e) | A person signs in with e-mail and password; Supabase Auth checks them. The account is the one registered on the Sign Up page, which the local Supabase accepts without a confirmation e-mail. | components/ui/AuthForms/PasswordSignIn.tsx:34 | utils/auth-helpers/server.ts:141 | `{"from": "registration", "env": [], "at": "utils/auth-helpers/server.ts:182"}` | Supabase Auth | Subscription checkout, Customer portal opening, Account page display, Name update, E-mail change, Password update, Sign-out, Sign-in page refusal with a session |
|  | Sign In (magic link) | form | handleSubmit(e) | A person asks for a link by e-mail and opens it. The account must exist: the form creates none while password sign-in is allowed. On the local Supabase the e-mail is read in Inbucket. | components/ui/AuthForms/EmailSignIn.tsx:36 | app/auth/callback/route.ts:15 | `{"from": "registration", "env": [], "at": "utils/auth-helpers/server.ts:182"}` | Supabase Auth |  |
|  | Third-party sign-in | external provider | handleSubmit(e) | A person signs in with a GitHub account, through Supabase Auth. | components/ui/AuthForms/OauthSignIn.tsx:38 | app/auth/callback/route.ts:15 | `{"from": "external", "env": [], "at": "components/ui/AuthForms/OauthSignIn.tsx:18"}` | GitHub OAuth |  |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| No arrow from Name update to User profile, which the account page shows. | updateName writes only the metadata of the Supabase account; the trigger copies the name to the users table only when the account is created, and no code updates users.full_name. |
| Nobody listens to the realtime publication of products and prices. | schema.sql creates it for the two tables, and no code opens a realtime channel. |
| The one-time payment of checkoutWithStripe is reached from no button. | The Pricing Plans page shows only prices whose interval is month or year; a one-time price has none. |
| The Manage button of a subscribed user opens a new checkout, not the customer portal. | Both labels of the button call handleStripeCheckout; the portal is opened only from Your Plan. |
| Where the writes of Supabase Auth, its e-mails and its exchange with GitHub happen. | They are inside Supabase: the arrows cite the call, the message or the configuration of the project that asks for them. |
| The name of the session cookie. | It is chosen by @supabase/ssr; the project passes it on as a parameter. |
| The provider that sends the e-mails of Supabase Auth. | The project declares none: hosted Supabase decides, and the local services catch them in Inbucket. |
| redirectToPath, the redirect from the server, is in no flow. | It runs only when the form has no router, and allowServerRedirect is the constant false. |
| The text messages of Twilio are not in the map. | supabase/config.toml holds the provider with enabled = false and no code signs in by phone. |
| How Vercel builds and deploys the site. | No vercel.json and no CI workflow: the deploy button of the README and the settings of the Vercel project decide. |
| The realtime, storage and analytics services of the local Supabase are in no flow. | supabase/config.toml enables realtime and storage and turns analytics off, and no code uses them. |
| components/ui/Input and postData of utils/helpers.ts are in no flow. | Nothing imports them. |
| The configuration files and templates of the root (tsconfig.json, next-env.d.ts, tailwind.config.js, postcss.config.js, components.json, .prettierrc.json, .prettierignore, .gitignore, pnpm-lock.yaml, .env.example, .env.local.example) and the documents (README.md, LICENSE) are members of no node. | Tooling, environment templates and documentation. |
| The proof of the generated types is the script that writes them. | types_db.ts is UTF-16, so a text of one of its lines cannot be cited. |

### Of the graph

| what | class |
| --- | --- |
| the routes are files: no line of the project writes the path of a page or of a route handler, it comes from the place of the file under app/; [id] accepts five values of utils/auth-helpers/settings.ts and any other value is redirected | file_based_routing |
| a server action has no address of its own: the browser posts to the address of the page it is called from, so its callers are joined by the imported symbol and not by method and path | server_action |
| most forms pass the server action as a parameter to handleRequest (utils/auth-helpers/client.ts:18), which calls it as requestFunc: the caller given is the line that names the action | indirect_call |
| the address a server action answers is pushed by another file (router.push), and the sign-out error uses the path the form sent (utils/auth-helpers/server.ts:26), which no literal gives; redirectToPath would send the same addresses from the server and is not reached while allowServerRedirect is false | address_from_value |
| the addresses of the invalid e-mail in signInWithEmail (utils/auth-helpers/server.ts:43), requestPasswordUpdate (97), signUp (174) and of the different passwords in updatePassword (232) are written to redirectPath and always overwritten below: the action goes on and they are never answered, so they are not among the joined callers | dead_value |
| createOrRetrieveCustomer never reaches the update of utils/supabase/admin.ts:157 with a different id unless Stripe answers another id than the one asked for, or the row exists with an empty Stripe id | rare_branch |
| the webhook address of the hosted Stripe is set in the Stripe dashboard (README.md:75): only the local forwarding writes the path /api/webhooks in a file | outside_repository |
| an event that is not among the ten is answered 400, so a Stripe webhook that sends all events, as the README asks, shows failures | behaviour |
| the realtime publication of products and prices (schema.sql:145) has no listener in the code | unused |
| components/ui/Input and postData of utils/helpers.ts:29 have no caller | unused |
| schema.sql and the migration are the same text; types_db.ts lacks the description and metadata columns of prices that both declare | schema_drift |
| types_db.ts is UTF-16 with a byte order mark: it is cited only as a file | encoding |
| eslint is a dependency and next lint a script, with no ESLint configuration in the repository; tailwind.config.js also looks in a pages folder that does not exist | configuration_missing |
| Twilio and S3 are named in supabase/config.toml for features that are off, so they are not among the externals; the local Docker that runs the services is named only by the README | declared_and_off |
| four functions are named createClient: those of utils/supabase/server.ts, client.ts and middleware.ts, and the one of supabase-js imported by utils/supabase/admin.ts; a join by name alone takes the wrong one | forbidden_link |
| updateName writes the metadata of the account, not the users table the account page reads: a link from it to supabase/users is false | forbidden_link |
| stripe.webhooks.constructEvent (app/api/webhooks/route.ts:33) checks the signature without calling Stripe, so it is not an external call | forbidden_link |
| the tables are string literals of supabase-js calls and of their select strings ('*, prices(*, products(*))'), so a read of a joined table has no symbol of its own | store_by_string |
| the version of Node is declared nowhere | toolchain_missing |
| the writes to auth.users are made by Supabase Auth: the symbols given are those that ask for them | behind_a_service |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| . | The module has no test of any kind. | No test file, no test runner among the dependencies and no test script in package.json. | no_tests |
| . | The Web app has no interface test. | No browser driver among the dependencies and no test file. | no_ui_tests |
| . | Declared commands of no kind: next lint (package.json:7), prettier --write . (package.json:8), npx supabase stop (package.json:13), npx supabase status (package.json:14), npx supabase db diff \| npx supabase migration new (package.json:19), npx supabase db push (package.json:21), npx supabase db pull (package.json:22). | They lint, format, stop, report, or move the schema between the local database, the migrations and the hosted project. next lint has no ESLint configuration in the repository. | other_kind |
| . | No port for stripe listen. | It opens no port: it forwards events to localhost:3000. | port_not_declared |
| . | Checkout, customer portal, webhook and test catalogue need a Stripe account and its test keys. | The code calls the Stripe API (utils/stripe/config.ts) and nothing in the project stands in for it. | external_account_required |
| . | Sign-in with GitHub needs a GitHub account and a GitHub OAuth app. | supabase/config.toml takes the client id and the secret of the app from two variables the template leaves empty. | external_account_required |
| . | The anonymous key of the local Supabase is written in .env.local.example, line 4. | The template gives it a value instead of leaving it empty; it is a key the browser receives anyway. | secret_in_source |
| . | The build and the deployment on Vercel, with the variables of production and preview. | There is no vercel.json and no CI workflow: they are settings of the Vercel project, filled by its Supabase integration. | outside_repository |
| . | Whether the local Supabase starts when the GitHub, Twilio or S3 variables have no value. | It depends on the Supabase CLI, which reads env(...) of supabase/config.toml; GitHub sign-in is enabled there and its template values are empty. The variables are marked not required. | not_established |
| . | The version of Node. | No engines field, no .nvmrc and no packageManager in the project. | not_established |
| . | How a person gets SUPABASE_SERVICE_ROLE_KEY for a local run as a command. | The README has it copied by hand from the output of the local Supabase or from its dashboard. | not_established |
| . | A login entry for the Stripe webhook. | Its caller is checked by the signature of the event (app/api/webhooks/route.ts:33), which is none of the login methods. | not_established |
