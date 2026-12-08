# Documenso (`documenso`)

Written by `python tests/references/case_pages.py` from the references in `examples/documenso/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/documenso/documenso |
| commit | 209d454491eb30f1b91e01ae6a48316a81716257 |
| licence | AGPL-3.0 |
| why | npm workspace of three apps and twelve packages; every package names its own frameworks, and most services exist only as environment variables |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 212 |
| flows | 95 |
| flow steps | 475 |
| modules | 17 |
| entry points | 813 |
| routes joined to callers | 273 |
| external calls | 67 |
| stores | 60 |
| declared commands | 92 |
| proposed commands | 4 |
| environment variables | 164 |
| of which secret | 46 |
| logins | 14 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Documenso | altro |  |  |  | Open-source document signing platform: people upload PDF documents, place fields, send them to recipients who sign in the browser, and get a sealed PDF back; organisations, teams, an API and embedding come with it. | . | `[{"at": "package.json:3", "has": "@documenso/root"}]` |  |  |  |  |  |  |
| Web app | applicazione |  | Documenso | Browser | The React Router application a sender, a recipient and an administrator open, rendered on the server and hydrated in the browser. | apps/remix/app, apps/remix/public | `[{"at": "apps/remix/react-router.config.ts:4", "has": "appDirectory: 'app'"}]` |  |  |  |  |  |  |
| Server | servizio o API |  | Documenso |  | One Hono server process that mounts the authentication, file, AI, remote-signing, tRPC and public API routes and serves the web app. | apps/remix/server, packages/auth, packages/api, packages/trpc, packages/lib/server-only, packages/lib/universal, packages/ee, packages/signing, packages/email | `[{"at": "apps/remix/server/router.ts:53", "has": "new Hono<HonoEnv>()"}]` |  |  |  |  |  |  |
| Background jobs | coda |  | Documenso |  | Thirty-six job definitions run by one of three providers chosen by a variable: a local runner over HTTP and the database, BullMQ on Redis, or Inngest. | packages/lib/jobs | `[{"at": "packages/lib/jobs/client/client.ts:14", "has": "NEXT_PRIVATE_JOBS_PROVIDER"}]` |  |  |  |  |  |  |
| Database | database |  | Documenso | Postgres | The PostgreSQL database reached through Prisma and Kysely, with optional read replicas. | packages/prisma | `[{"at": "packages/prisma/schema.prisma:22", "has": "postgresql"}]` |  |  |  |  |  |  |
| Public statistics API | servizio o API |  | Documenso |  | A Next.js service that publishes growth, community and GitHub numbers as JSON for an open-metrics page. | apps/openpage-api | `[{"at": "apps/openpage-api/app/route.ts:5", "has": "const paths"}]` |  |  |  |  |  |  |
| Documentation site | applicazione |  | Documenso | Browser | The Next.js and Fumadocs site with the user, developer, self-hosting and policy documentation. | apps/docs | `[{"at": "apps/docs/src/app/layout.tsx:13", "has": "docs.documenso.com"}]` |  |  |  |  |  |  |
| E-mail preview | applicazione |  | Documenso | Browser | A development-only React Router app that renders every e-mail template with editable properties, languages and brand colours. | packages/email/preview | `[{"at": "packages/email/preview/vite.config.ts:12", "has": "previewing Documenso emails"}]` |  |  |  |  |  |  |
| Shared components | altro |  | Documenso |  | React components, the field editor steps, hooks, Tailwind preset and static assets the web app is built with. | packages/ui, packages/tailwind-config, packages/assets, packages/lib/client-only | `[{"at": "packages/ui/package.json:2", "has": "@documenso/ui"}]` |  |  |  |  |  |  |
| End-to-end tests | altro |  | Documenso |  | Playwright tests of the API, the interface and the licence behaviour against a running server. | packages/app-tests | `[{"at": "packages/app-tests/playwright.config.ts:31", "has": "testDir: './e2e'"}]` |  |  |  |  |  |  |
| Build and release | altro |  | Documenso |  | What builds, checks, packages, translates and publishes the project. | docker, .github, scripts, turbo.json, render.yaml, railway.toml, lingui.config.ts, crowdin.yml, packages/tsconfig | `[{"at": "docker/Dockerfile:93", "has": "turbo run build"}]` |  |  |  |  |  |  |
| Sign in | schermata |  | Web app | Browser | Password, passkey, Google, Microsoft and OIDC sign-in, with the second-factor step. | apps/remix/app/routes/_unauthenticated+/signin.tsx, apps/remix/app/components/forms/signin.tsx | `[{"at": "apps/remix/app/routes/_unauthenticated+/signin.tsx:78", "has": "SignIn"}]` | GET /signin |  |  |  |  |  |
| Sign up | schermata |  | Web app | Browser | Registration of a new account. | apps/remix/app/routes/_unauthenticated+/signup.tsx, apps/remix/app/components/forms/signup.tsx, apps/remix/app/components/general/claim-account.tsx | `[{"at": "apps/remix/app/routes/_unauthenticated+/signup.tsx:46", "has": "SignUp"}]` | GET /signup |  |  |  |  |  |
| Password reset | schermata |  | Web app | Browser | Request of a reset link and choice of a new password. | apps/remix/app/routes/_unauthenticated+/forgot-password.tsx, apps/remix/app/routes/_unauthenticated+/check-email.tsx, apps/remix/app/routes/_unauthenticated+/reset-password.$token.tsx, apps/remix/app/routes/_unauthenticated+/reset-password._index.tsx | `[{"at": "apps/remix/app/routes/_unauthenticated+/forgot-password.tsx:21", "has": "ForgotPasswordPage"}]` | GET /forgot-password, GET /check-email, GET /reset-password, GET /reset-password/:token |  |  |  |  |  |
| Verify e-mail | schermata |  | Web app | Browser | Confirms the address of a new account and tells an unverified one what to do. | apps/remix/app/routes/_unauthenticated+/verify-email.$token.tsx, apps/remix/app/routes/_unauthenticated+/verify-email._index.tsx, apps/remix/app/routes/_unauthenticated+/unverified-account.tsx | `[{"at": "apps/remix/app/routes/_unauthenticated+/verify-email.$token.tsx:28", "has": "VerifyEmailPage"}]` | GET /verify-email, GET /verify-email/:token, GET /unverified-account |  |  |  |  |  |
| Organisation sign in | schermata |  | Web app | Browser | The single sign-on portal of an organisation and the page that confirms linking an account to it. | apps/remix/app/routes/_unauthenticated+/o.$orgUrl.signin.tsx, apps/remix/app/routes/_unauthenticated+/organisation.sso.confirmation.$token.tsx | `[{"at": "apps/remix/app/routes/_unauthenticated+/o.$orgUrl.signin.tsx:95", "has": "OrganisationSignIn"}]` | GET /o/:orgUrl/signin, GET /organisation/sso/confirmation/:token |  |  |  |  |  |
| Organisation invitation | schermata |  | Web app | Browser | Accepts or declines an invitation to join an organisation. | apps/remix/app/routes/_unauthenticated+/organisation.invite.$token.tsx, apps/remix/app/routes/_unauthenticated+/organisation.decline.$token.tsx | `[{"at": "apps/remix/app/routes/_unauthenticated+/organisation.invite.$token.tsx:75", "has": "AcceptInvitationPage"}]` | GET /organisation/invite/:token, GET /organisation/decline/:token |  |  |  |  |  |
| Team e-mail verification | schermata |  | Web app | Browser | Confirms that an address may be used as the e-mail of a team. | apps/remix/app/routes/_unauthenticated+/team.verify.email.$token.tsx | `[{"at": "apps/remix/app/routes/_unauthenticated+/team.verify.email.$token.tsx:59", "has": "VerifyTeamEmailPage"}]` | GET /team/verify/email/:token |  |  |  |  |  |
| Signature disclosure | schermata |  | Web app | Browser | The static legal text about electronic signatures. | apps/remix/app/routes/_unauthenticated+/articles.signature-disclosure.tsx | `[{"at": "apps/remix/app/routes/_unauthenticated+/articles.signature-disclosure.tsx:6", "has": "SignatureDisclosure"}]` | GET /articles/signature-disclosure |  |  |  |  |  |
| Dashboard | schermata |  | Web app | Browser | The organisations and teams of the signed-in person. | apps/remix/app/routes/_authenticated+/dashboard.tsx | `[{"at": "apps/remix/app/routes/_authenticated+/dashboard.tsx:30", "has": "DashboardPage"}]` | GET /dashboard |  |  |  |  |  |
| Personal inbox | schermata |  | Web app | Browser | Documents that others sent to the signed-in person. | apps/remix/app/routes/_authenticated+/inbox.tsx, apps/remix/app/components/tables/inbox-table.tsx | `[{"at": "apps/remix/app/routes/_authenticated+/inbox.tsx:16", "has": "InboxPage"}]` | GET /inbox |  |  |  |  |  |
| Command menu | schermata |  | Web app | Browser | The keyboard palette that searches documents and templates, switches language and, for administrators, searches the instance. | apps/remix/app/components/general/app-command-menu.tsx, apps/remix/app/components/general/use-admin-search-categories.ts | `[{"at": "apps/remix/app/components/general/app-command-menu.tsx:104", "has": "document.search"}]` |  |  |  |  |  |  |
| Documents | schermata |  | Web app | Browser | The documents of a team by status and folder, with upload and bulk actions. | apps/remix/app/routes/_authenticated+/t.$teamUrl+/documents._index.tsx, apps/remix/app/routes/_authenticated+/t.$teamUrl+/documents.f.$folderId._index.tsx, apps/remix/app/routes/_authenticated+/t.$teamUrl+/documents.folders._index.tsx, apps/remix/app/components/general/envelope, apps/remix/app/components/general/folder | `[{"at": "apps/remix/app/routes/_authenticated+/t.$teamUrl+/documents._index.tsx:51", "has": "DocumentsPage"}]` | GET /t/:teamUrl/documents, GET /t/:teamUrl/documents/f/:folderId, GET /t/:teamUrl/documents/folders |  |  |  |  |  |
| Document | schermata |  | Web app | Browser | One document with its recipients, activity, downloads and audit log. | apps/remix/app/routes/_authenticated+/t.$teamUrl+/documents.$id._index.tsx, apps/remix/app/routes/_authenticated+/t.$teamUrl+/documents.$id._layout.tsx, apps/remix/app/routes/_authenticated+/t.$teamUrl+/documents.$id.logs.tsx, apps/remix/app/components/general/document | `[{"at": "apps/remix/app/routes/_authenticated+/t.$teamUrl+/documents.$id._index.tsx:45", "has": "DocumentPage"}]` | GET /t/:teamUrl/documents/:id, GET /t/:teamUrl/documents/:id/logs |  |  |  |  |  |
| Envelope editor | schermata |  | Web app | Browser | The canvas editor that sets files, recipients, fields, contents and settings of a document or template and saves them as they change. | apps/remix/app/routes/_authenticated+/t.$teamUrl+/documents.$id.edit.tsx, apps/remix/app/routes/_authenticated+/t.$teamUrl+/templates.$id.edit.tsx, apps/remix/app/components/general/envelope-editor, packages/lib/client-only/providers/envelope-editor-provider.tsx | `[{"at": "apps/remix/app/routes/_authenticated+/t.$teamUrl+/documents.$id.edit.tsx:20", "has": "EnvelopeEditorPage"}]` | GET /t/:teamUrl/documents/:id/edit, GET /t/:teamUrl/templates/:id/edit |  |  |  |  |  |
| Legacy editor | schermata |  | Web app | Browser | The older step-by-step editor of documents and templates of the first format. | apps/remix/app/routes/_authenticated+/t.$teamUrl+/documents.$id.legacy_editor.tsx, apps/remix/app/routes/_authenticated+/t.$teamUrl+/templates.$id.legacy_editor.tsx, apps/remix/app/components/general/document/document-edit-form.tsx, apps/remix/app/components/general/template/template-edit-form.tsx | `[{"at": "apps/remix/app/routes/_authenticated+/t.$teamUrl+/documents.$id.legacy_editor.tsx:83", "has": "DocumentEditPage"}]` | GET /t/:teamUrl/documents/:id/legacy_editor, GET /t/:teamUrl/templates/:id/legacy_editor |  |  |  |  |  |
| Templates | schermata |  | Web app | Browser | The templates of a team and of its organisation, with use, bulk send and direct link dialogs. | apps/remix/app/routes/_authenticated+/t.$teamUrl+/templates._index.tsx, apps/remix/app/routes/_authenticated+/t.$teamUrl+/templates.f.$folderId._index.tsx, apps/remix/app/routes/_authenticated+/t.$teamUrl+/templates.folders._index.tsx, apps/remix/app/components/dialogs/template-use-dialog.tsx, apps/remix/app/components/dialogs/template-bulk-send-dialog.tsx, apps/remix/app/components/dialogs/template-direct-link-dialog.tsx | `[{"at": "apps/remix/app/routes/_authenticated+/t.$teamUrl+/templates._index.tsx:39", "has": "TemplatesPage"}]` | GET /t/:teamUrl/templates, GET /t/:teamUrl/templates/f/:folderId, GET /t/:teamUrl/templates/folders |  |  |  |  |  |
| Template | schermata |  | Web app | Browser | One template with the documents made from it. | apps/remix/app/routes/_authenticated+/t.$teamUrl+/templates.$id._index.tsx, apps/remix/app/routes/_authenticated+/t.$teamUrl+/templates.$id._layout.tsx, apps/remix/app/components/general/template | `[{"at": "apps/remix/app/routes/_authenticated+/t.$teamUrl+/templates.$id._index.tsx:38", "has": "TemplatePage"}]` | GET /t/:teamUrl/templates/:id |  |  |  |  |  |
| Team analytics | schermata |  | Web app | Browser | Documents over time, statuses, template use and member activity of a team. | apps/remix/app/routes/_authenticated+/t.$teamUrl+/analytics._index.tsx | `[{"at": "apps/remix/app/routes/_authenticated+/t.$teamUrl+/analytics._index.tsx:63", "has": "TeamAnalyticsPage"}]` | GET /t/:teamUrl/analytics |  |  |  |  |  |
| Team settings | schermata |  | Web app | Browser | Name, document defaults, branding, e-mail, reminders and certificate settings of a team. | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings._layout.tsx, apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.general.tsx, apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.document.tsx, apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.branding.tsx, apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.email.tsx, apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.reminders.tsx, apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.certificates.tsx | `[{"at": "apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings._layout.tsx:38", "has": "TeamSettingsLayout"}]` | GET /t/:teamUrl/settings/general, GET /t/:teamUrl/settings/document, GET /t/:teamUrl/settings/branding, GET /t/:teamUrl/settings/email, GET /t/:teamUrl/settings/reminders, GET /t/:teamUrl/settings/certificates |  |  |  |  |  |
| Team members and groups | schermata |  | Team settings | Browser | Who belongs to the team, directly or through a group. | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.members.tsx, apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.groups.tsx | `[{"at": "apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.members.tsx:9", "has": "TeamsSettingsMembersPage"}]` | GET /t/:teamUrl/settings/members, GET /t/:teamUrl/settings/groups |  |  |  |  |  |
| Public profile settings | schermata |  | Team settings | Browser | Turns the public page of a team on and chooses its templates. | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.public-profile.tsx | `[{"at": "apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.public-profile.tsx:54", "has": "PublicProfilePage"}]` | GET /t/:teamUrl/settings/public-profile |  |  |  |  |  |
| API tokens | schermata |  | Team settings | Browser | Creates and deletes the API tokens of a team. | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.tokens.tsx | `[{"at": "apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.tokens.tsx:24", "has": "ApiTokensPage"}]` | GET /t/:teamUrl/settings/tokens |  |  |  |  |  |
| Webhooks | schermata |  | Team settings | Browser | Webhook endpoints of a team, their calls and the test and resend actions. | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.webhooks._index.tsx, apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.webhooks.$id._index.tsx | `[{"at": "apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.webhooks._index.tsx:32", "has": "WebhookPage"}]` | GET /t/:teamUrl/settings/webhooks, GET /t/:teamUrl/settings/webhooks/:id |  |  |  |  |  |
| Organisation | schermata |  | Web app | Browser | The teams of one organisation. | apps/remix/app/routes/_authenticated+/o.$orgUrl._index.tsx, apps/remix/app/routes/_authenticated+/o.$orgUrl._layout.tsx | `[{"at": "apps/remix/app/routes/_authenticated+/o.$orgUrl._index.tsx:38", "has": "OrganisationSettingsTeamsPage"}]` | GET /o/:orgUrl |  |  |  |  |  |
| Organisation analytics | schermata |  | Web app | Browser | Document numbers of the whole organisation and by team. | apps/remix/app/routes/_authenticated+/o.$orgUrl.analytics._index.tsx | `[{"at": "apps/remix/app/routes/_authenticated+/o.$orgUrl.analytics._index.tsx:74", "has": "OrganisationAnalyticsPage"}]` | GET /o/:orgUrl/analytics |  |  |  |  |  |
| Support | schermata |  | Web app | Browser | Support channels of an organisation and the ticket form. | apps/remix/app/routes/_authenticated+/o.$orgUrl.support.tsx, apps/remix/app/components/forms/support-ticket-form.tsx | `[{"at": "apps/remix/app/routes/_authenticated+/o.$orgUrl.support.tsx:18", "has": "SupportPage"}]` | GET /o/:orgUrl/support |  |  |  |  |  |
| Organisation settings | schermata |  | Web app | Browser | General, document, branding, e-mail, reminder and certificate settings that teams inherit. | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings._layout.tsx, apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.general.tsx, apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.document.tsx, apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.branding.tsx, apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.email.tsx, apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.reminders.tsx, apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.certificates.tsx | `[{"at": "apps/remix/app/routes/_authenticated+/o.$orgUrl.settings._layout.tsx:43", "has": "OrganisationSettingsLayout"}]` | GET /o/:orgUrl/settings/general, GET /o/:orgUrl/settings/document, GET /o/:orgUrl/settings/branding, GET /o/:orgUrl/settings/email, GET /o/:orgUrl/settings/reminders, GET /o/:orgUrl/settings/certificates |  |  |  |  |  |
| Organisation members, groups and teams | schermata |  | Organisation settings | Browser | Members and invitations, groups and teams of an organisation. | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.members.tsx, apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.groups._index.tsx, apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.groups.$id.tsx, apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.teams.tsx | `[{"at": "apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.members.tsx:14", "has": "TeamsSettingsMembersPage"}]` | GET /o/:orgUrl/settings/members, GET /o/:orgUrl/settings/groups, GET /o/:orgUrl/settings/groups/:id, GET /o/:orgUrl/settings/teams |  |  |  |  |  |
| Email Domains | schermata |  | Organisation settings | Browser | Sender domains of an organisation, their DNS records and addresses. | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.email-domains._index.tsx, apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.email-domains.$id.tsx | `[{"at": "apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.email-domains._index.tsx:20", "has": "OrganisationSettingsEmailDomains"}]` | GET /o/:orgUrl/settings/email-domains, GET /o/:orgUrl/settings/email-domains/:id |  |  |  |  |  |
| Organisation SSO Portal | schermata |  | Organisation settings | Browser | Sets the OpenID Connect provider of an organisation. | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.sso.tsx | `[{"at": "apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.sso.tsx:64", "has": "OrganisationSettingSSOLoginPage"}]` | GET /o/:orgUrl/settings/sso |  |  |  |  |  |
| Billing | schermata |  | Organisation settings | Browser | Plan, checkout, billing portal and invoices of an organisation. | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.billing.tsx, apps/remix/app/components/general/billing-plans.tsx, apps/remix/app/components/dialogs/organisation-create-dialog.tsx | `[{"at": "apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.billing.tsx:23", "has": "TeamsSettingBillingPage"}]` | GET /o/:orgUrl/settings/billing |  |  |  |  |  |
| Account settings | schermata |  | Web app | Browser | Profile, organisations and billing list of the signed-in person. | apps/remix/app/routes/_authenticated+/settings+ | `[{"at": "apps/remix/app/routes/_authenticated+/settings+/profile.tsx:20", "has": "SettingsProfile"}]` | GET /settings/profile, GET /settings/organisations, GET /settings/billing |  |  |  |  |  |
| Account security | schermata |  | Account settings | Browser | Password, two-factor authentication, passkeys, linked accounts, sessions and security activity. | apps/remix/app/routes/_authenticated+/settings+/security._index.tsx, apps/remix/app/routes/_authenticated+/settings+/security.activity.tsx, apps/remix/app/routes/_authenticated+/settings+/security.linked-accounts.tsx, apps/remix/app/routes/_authenticated+/settings+/security.passkeys.tsx, apps/remix/app/routes/_authenticated+/settings+/security.sessions.tsx, apps/remix/app/components/forms/2fa, apps/remix/app/components/forms/password.tsx | `[{"at": "apps/remix/app/routes/_authenticated+/settings+/security._index.tsx:37", "has": "SettingsSecurity"}]` | GET /settings/security, GET /settings/security/activity, GET /settings/security/linked-accounts, GET /settings/security/passkeys, GET /settings/security/sessions |  |  |  |  |  |
| Admin panel | schermata |  | Web app | Browser | The instance administration area, open only to accounts with the administrator role. | apps/remix/app/routes/_authenticated+/admin+ | `[{"at": "apps/remix/app/routes/_authenticated+/admin+/_layout.tsx:47", "has": "AdminLayout"}]` | GET /admin |  |  |  |  |  |
| Admin statistics | schermata |  | Admin panel | Browser | Instance statistics, licence card, organisation insights and monthly usage. | apps/remix/app/routes/_authenticated+/admin+/stats.tsx, apps/remix/app/routes/_authenticated+/admin+/organisation-insights._index.tsx, apps/remix/app/routes/_authenticated+/admin+/organisation-insights.$id.tsx, apps/remix/app/routes/_authenticated+/admin+/organisation-stats._index.tsx | `[{"at": "apps/remix/app/routes/_authenticated+/admin+/stats.tsx:70", "has": "AdminStatsPage"}]` | GET /admin/stats, GET /admin/organisation-insights, GET /admin/organisation-insights/:id, GET /admin/organisation-stats |  |  |  |  |  |
| Admin users | schermata |  | Admin panel | Browser | Finds, creates, changes, disables and deletes users. | apps/remix/app/routes/_authenticated+/admin+/users._index.tsx, apps/remix/app/routes/_authenticated+/admin+/users.$id.tsx | `[{"at": "apps/remix/app/routes/_authenticated+/admin+/users._index.tsx:26", "has": "AdminManageUsersPage"}]` | GET /admin/users, GET /admin/users/:id |  |  |  |  |  |
| Admin organisations | schermata |  | Admin panel | Browser | Organisations, teams and the subscription claims that set their limits. | apps/remix/app/routes/_authenticated+/admin+/organisations._index.tsx, apps/remix/app/routes/_authenticated+/admin+/organisations.$id.tsx, apps/remix/app/routes/_authenticated+/admin+/teams.$id.tsx, apps/remix/app/routes/_authenticated+/admin+/claims.tsx | `[{"at": "apps/remix/app/routes/_authenticated+/admin+/claims.tsx:20", "has": "Claims"}]` | GET /admin/organisations, GET /admin/organisations/:id, GET /admin/teams/:id, GET /admin/claims |  |  |  |  |  |
| Admin documents | schermata |  | Admin panel | Browser | Every document, those completed but not sealed, and the reseal and delete actions. | apps/remix/app/routes/_authenticated+/admin+/documents._index.tsx, apps/remix/app/routes/_authenticated+/admin+/documents.$id.tsx, apps/remix/app/routes/_authenticated+/admin+/unsealed-documents._index.tsx | `[{"at": "apps/remix/app/routes/_authenticated+/admin+/unsealed-documents._index.tsx:19", "has": "AdminUnsealedDocumentsPage"}]` | GET /admin/documents, GET /admin/documents/:id, GET /admin/unsealed-documents |  |  |  |  |  |
| Admin e-mail and site settings | schermata |  | Admin panel | Browser | Sender domains, per-plan e-mail transports, the site banner and the blocked e-mail domains. | apps/remix/app/routes/_authenticated+/admin+/email-domains._index.tsx, apps/remix/app/routes/_authenticated+/admin+/email-domains.$id.tsx, apps/remix/app/routes/_authenticated+/admin+/email-transports._index.tsx, apps/remix/app/routes/_authenticated+/admin+/site-settings.tsx | `[{"at": "apps/remix/app/routes/_authenticated+/admin+/site-settings.tsx:21", "has": "AdminSiteSettingsPage"}]` | GET /admin/email-domains, GET /admin/email-domains/:id, GET /admin/email-transports, GET /admin/site-settings |  |  |  |  |  |
| Signing page | schermata |  | Web app | Browser | Where a recipient reads the document, fills the fields, signs, rejects or completes it, without an account. | apps/remix/app/routes/_recipient+/sign.$token+/_index.tsx, apps/remix/app/components/general/document-signing, apps/remix/app/components/general/envelope-signing | `[{"at": "apps/remix/app/routes/_recipient+/sign.$token+/_index.tsx:408", "has": "SigningPage"}]` | GET /sign/:token |  |  |  |  |  |
| Signing outcome | schermata |  | Web app | Browser | The pages after signing or when signing is not possible: complete, rejected, expired, waiting for the turn. | apps/remix/app/routes/_recipient+/sign.$token+/complete.tsx, apps/remix/app/routes/_recipient+/sign.$token+/rejected.tsx, apps/remix/app/routes/_recipient+/sign.$token+/expired.tsx, apps/remix/app/routes/_recipient+/sign.$token+/waiting.tsx | `[{"at": "apps/remix/app/routes/_recipient+/sign.$token+/complete.tsx:105", "has": "CompletedSigningPage"}]` | GET /sign/:token/complete, GET /sign/:token/rejected, GET /sign/:token/expired, GET /sign/:token/waiting |  |  |  |  |  |
| Direct template | schermata |  | Web app | Browser | The public link of a template that makes a document for whoever opens and signs it. | apps/remix/app/routes/_recipient+/d.$token+/_index.tsx, apps/remix/app/components/general/direct-template | `[{"at": "apps/remix/app/routes/_recipient+/d.$token+/_index.tsx:211", "has": "DirectTemplatePage"}]` | GET /d/:token |  |  |  |  |  |
| Report sender | schermata |  | Web app | Browser | Lets a recipient report an unwanted sender from a link in the e-mail. | apps/remix/app/routes/_recipient+/report.$token.tsx | `[{"at": "apps/remix/app/routes/_recipient+/report.$token.tsx:35", "has": "ReportSenderPage"}]` | GET /report/:token |  |  |  |  |  |
| Public profile | schermata |  | Web app | Browser | The public page of a team with the templates anyone may sign. | apps/remix/app/routes/_profile+ | `[{"at": "apps/remix/app/routes/_profile+/p.$url.tsx:50", "has": "PublicProfilePage"}]` | GET /p/:url |  |  |  |  |  |
| Share page | schermata |  | Web app | Browser | The shareable page of a signature and its social image. | apps/remix/app/routes/_share+ | `[{"at": "apps/remix/app/routes/_share+/share.$slug.tsx:76", "has": "SharePage"}]` | GET /share/:slug, GET /share/:slug/opengraph |  |  |  |  |  |
| Embedded signing | schermata |  | Web app | Browser | Signing, direct templates and multi-document signing inside an iframe of another site. | apps/remix/app/routes/embed+/_v0+, apps/remix/app/routes/embed+/v1+/multisign+, apps/remix/app/components/embed, packages/lib/client-only/hooks/use-embed-popup-auth.ts | `[{"at": "apps/remix/app/routes/embed+/_v0+/sign.$token.tsx:442", "has": "EmbedSignDocumentPage"}]` | GET /embed/sign/:token, GET /embed/direct/:token, GET /embed/v1/multisign |  |  |  |  |  |
| Embedded authoring | schermata |  | Web app | Browser | Creation and editing of documents, templates and envelopes inside an iframe of another site. | apps/remix/app/routes/embed+/v1+/authoring+, apps/remix/app/routes/embed+/v1+/authoring_.completed.create.tsx, apps/remix/app/routes/embed+/v2+ | `[{"at": "apps/remix/app/routes/embed+/v2+/authoring+/envelope.create._index.tsx:118", "has": "EmbeddingAuthoringEnvelopeCreatePage"}]` | GET /embed/v1/authoring/document/create, GET /embed/v1/authoring/document/edit/:id, GET /embed/v1/authoring/template/create, GET /embed/v1/authoring/template/edit/:id, GET /embed/v1/authoring/completed/create, GET /embed/v2/authoring/envelope/create, GET /embed/v2/authoring/envelope/edit/:id |  |  |  |  |  |
| Embed sign-in popup | schermata |  | Web app | Browser | The first-party window that signs a recipient in and hands the session over to the iframe. | apps/remix/app/routes/embed+/auth+ | `[{"at": "apps/remix/app/routes/embed+/auth+/popup.tsx:107", "has": "EmbedAuthPopupPage"}]` | GET /embed/auth/popup, GET /embed/auth/complete |  |  |  |  |  |
| Embed playground | schermata |  | Web app | Browser | A development-only page that tries the embedded authoring with a presign token. | apps/remix/app/routes/embed+/playground.tsx | `[{"at": "apps/remix/app/routes/embed+/playground.tsx:27", "has": "EmbedPlaygroundPage"}]` | GET /embed/playground |  |  |  |  |  |
| Print pages | schermata |  | Web app |  | The certificate and audit log pages a headless browser prints to PDF. | apps/remix/app/routes/_internal+ | `[{"at": "apps/remix/app/routes/_internal+/[__htmltopdf]+/certificate.tsx:104", "has": "SigningCertificate"}]` | GET /__htmltopdf/certificate, GET /__htmltopdf/audit-log |  |  |  |  |  |
| Auth API | autenticazione |  | Server |  | Sessions, passwords, OAuth, organisation single sign-on, passkeys, two-factor and the embed hand-off. | packages/auth | `[{"at": "apps/remix/server/router.ts:123", "has": "app.route('/api/auth', auth)"}]` | GET /api/auth/csrf, GET /api/auth/session, GET /api/auth/sessions, GET /api/auth/session-json, POST /api/auth/signout, POST /api/auth/signout-all, POST /api/auth/signout-session, GET /api/auth/accounts, DELETE /api/auth/account/:accountId, GET /api/auth/callback/oidc, GET /api/auth/callback/oidc/org/:orgUrl, GET /api/auth/callback/google, GET /api/auth/callback/microsoft, POST /api/auth/oauth/authorize/google, POST /api/auth/oauth/authorize/microsoft, POST /api/auth/oauth/authorize/oidc, POST /api/auth/oauth/authorize/oidc/org/:orgUrl, POST /api/auth/email-password/authorize, POST /api/auth/email-password/signup, POST /api/auth/email-password/update-password, POST /api/auth/email-password/verify-email, POST /api/auth/email-password/resend-verify-email, POST /api/auth/email-password/forgot-password, POST /api/auth/email-password/reset-password, POST /api/auth/email-password/2fa/setup, POST /api/auth/email-password/2fa/enable, POST /api/auth/email-password/2fa/disable, POST /api/auth/email-password/2fa/view-recovery-codes, POST /api/auth/embed/start, GET /api/auth/embed/complete, POST /api/auth/embed/redeem, POST /api/auth/passkey/authorize, POST /api/auth/two-factor/setup, POST /api/auth/two-factor/enable, POST /api/auth/two-factor/disable, POST /api/auth/two-factor/view-recovery-codes |  |  |  |  |  |
| tRPC API | servizio o API |  | Server |  | The typed procedures the web app calls; those with an OpenAPI description are also the public API v2. | packages/trpc, apps/remix/server/trpc | `[{"at": "packages/trpc/server/router.ts:18", "has": "export const appRouter"}]` | GET /api/trpc/*, POST /api/trpc/* |  |  |  |  |  |
| Envelope procedures | servizio o API |  | tRPC API |  | Create, read, edit, send, cancel, sign and download envelopes of the current format. | packages/trpc/server/envelope-router | `[{"at": "packages/trpc/server/envelope-router/router.ts:55", "has": "export const envelopeRouter"}]` |  |  |  |  |  |  |
| Document procedures | servizio o API |  | tRPC API |  | Documents of the older format, lists, search, inbox, audit log and sharing. | packages/trpc/server/document-router | `[{"at": "packages/trpc/server/document-router/router.ts:29", "has": "export const documentRouter"}]` |  |  |  |  |  |  |
| Recipient and field procedures | servizio o API |  | tRPC API |  | Recipients and fields of documents and templates, and the steps a recipient takes to sign, complete or reject. | packages/trpc/server/recipient-router, packages/trpc/server/field-router | `[{"at": "packages/trpc/server/recipient-router/router.ts:49", "has": "export const recipientRouter"}]` |  |  |  |  |  |  |
| Template procedures | servizio o API |  | tRPC API |  | Templates, documents made from them, direct links and bulk send. | packages/trpc/server/template-router | `[{"at": "packages/trpc/server/template-router/router.ts:68", "has": "export const templateRouter"}]` |  |  |  |  |  |  |
| Folder procedures | servizio o API |  | tRPC API |  | Folders of documents and templates. | packages/trpc/server/folder-router | `[{"at": "packages/trpc/server/folder-router/router.ts:26", "has": "export const folderRouter"}]` |  |  |  |  |  |  |
| Organisation procedures | servizio o API |  | tRPC API |  | Organisations, members, invitations, groups, settings and analytics. | packages/trpc/server/organisation-router | `[{"at": "packages/trpc/server/organisation-router/router.ts:33", "has": "export const organisationRouter"}]` |  |  |  |  |  |  |
| Team procedures | servizio o API |  | tRPC API |  | Teams, their members, groups, e-mail, settings and analytics. | packages/trpc/server/team-router | `[{"at": "packages/trpc/server/team-router/router.ts:38", "has": "export const teamRouter"}]` |  |  |  |  |  |  |
| Enterprise procedures | servizio o API |  | tRPC API |  | Billing, sender domains, organisation single sign-on and remote signing of an envelope. | packages/trpc/server/enterprise-router | `[{"at": "packages/trpc/server/enterprise-router/router.ts:23", "has": "export const enterpriseRouter"}]` |  |  |  |  |  |  |
| Webhook procedures | servizio o API |  | tRPC API |  | Webhook endpoints and their calls. | packages/trpc/server/webhook-router | `[{"at": "packages/trpc/server/webhook-router/router.ts:22", "has": "export const webhookRouter"}]` |  |  |  |  |  |  |
| API token procedures | servizio o API |  | tRPC API |  | API tokens of a team. | packages/trpc/server/api-token-router | `[{"at": "packages/trpc/server/api-token-router/router.ts:6", "has": "export const apiTokenRouter"}]` |  |  |  |  |  |  |
| Embedding procedures | servizio o API |  | tRPC API |  | Presign tokens and the create and update calls of embedded authoring. | packages/trpc/server/embedding-router | `[{"at": "packages/trpc/server/embedding-router/_router.ts:13", "has": "embeddingPresignRouter"}]` |  |  |  |  |  |  |
| Account procedures | servizio o API |  | tRPC API |  | Passkeys, profile, avatar, account deletion and support tickets. | packages/trpc/server/auth-router, packages/trpc/server/profile-router | `[{"at": "packages/trpc/server/profile-router/router.ts:17", "has": "export const profileRouter"}]` |  |  |  |  |  |  |
| Admin procedures | servizio o API |  | tRPC API |  | What only an administrator may do. | packages/trpc/server/admin-router | `[{"at": "packages/trpc/server/admin-router/router.ts:50", "has": "export const adminRouter"}]` |  |  |  |  |  |  |
| Public API v1 | servizio o API |  | Server |  | The older REST API, described by a ts-rest contract and authenticated by an API token. | packages/api, packages/lib/server-only/public-api, packages/lib/server-only/webhooks/zapier | `[{"at": "apps/remix/server/router.ts:137", "has": "tsRestHonoApp"}]` | GET /api/v1/documents, GET /api/v1/documents/:id, GET /api/v1/documents/:id/download, POST /api/v1/documents, POST /api/v1/templates, DELETE /api/v1/templates/:id, GET /api/v1/templates/:id, GET /api/v1/templates, POST /api/v1/templates/:templateId/create-document, POST /api/v1/templates/:templateId/generate-document, POST /api/v1/documents/:id/send, POST /api/v1/documents/:id/resend, DELETE /api/v1/documents/:id, POST /api/v1/documents/:id/recipients, PATCH /api/v1/documents/:id/recipients/:recipientId, DELETE /api/v1/documents/:id/recipients/:recipientId, POST /api/v1/documents/:id/fields, PATCH /api/v1/documents/:id/fields/:fieldId, DELETE /api/v1/documents/:id/fields/:fieldId, GET /api/v1/openapi, GET /api/v1/openapi.json, GET /api/v1/me, ALL /api/v1/zapier/list-documents, ALL /api/v1/zapier/subscribe, ALL /api/v1/zapier/unsubscribe |  |  |  |  |  |
| Public API v2 | servizio o API |  | Server |  | The REST API generated from the tRPC procedures, also under a beta prefix, with its own PDF download routes. | apps/remix/server/trpc/hono-trpc-open-api.ts, apps/remix/server/api/download, packages/trpc/server/open-api.ts | `[{"at": "apps/remix/server/router.ts:147", "has": "/api/v2/*"}]` | GET /api/v2/openapi.json, GET /api/v2/envelope/item/:envelopeItemId/download, GET /api/v2/envelope/:envelopeId/audit-log/download, GET /api/v2/envelope/:envelopeId/certificate/download, GET /api/v2/document/:documentId/download, ALL /api/v2/*, GET /api/v2-beta/openapi.json, ALL /api/v2-beta/* |  |  |  |  |  |
| File API | servizio o API |  | Server |  | PDF upload, view and download, for signed-in people, recipients and embeds. | apps/remix/server/api/files | `[{"at": "apps/remix/server/router.ts:127", "has": "filesRoute"}]` | POST /api/files/upload-pdf, GET /api/files/envelope/:envelopeId/envelopeItem/:envelopeItemId, GET /api/files/envelope/:envelopeId/envelopeItem/:envelopeItemId/download/:version?, GET /api/files/token/:token/envelopeItem/:envelopeItemId, GET /api/files/token/:token/envelopeItem/:envelopeItemId/download/:version?, GET /api/files/envelope/:envelopeId/envelopeItem/:envelopeItemId/dataId/:documentDataId/:version/item.pdf, GET /api/files/token/:token/envelope/:envelopeId/envelopeItem/:envelopeItemId/dataId/:documentDataId/:version/item.pdf, GET /api/files/envelope/:envelopeId/dataContent/:dataContentId/image, GET /api/files/token/:token/envelope/:envelopeId/dataContent/:dataContentId/image |  |  |  |  |  |
| AI detection API | servizio o API |  | Server |  | Finds recipients and field positions in an uploaded document with a language model and streams the progress. | apps/remix/server/api/ai, packages/lib/server-only/ai | `[{"at": "apps/remix/server/router.ts:131", "has": "aiRoute"}]` | POST /api/ai/detect-recipients, POST /api/ai/detect-fields |  |  |  |  |  |
| Remote signing API | servizio o API |  | Server |  | The OAuth round trip with a trust service provider and the signing with its remote keys (AES and QES levels). | packages/ee/server-only/signing/csc | `[{"at": "apps/remix/server/router.ts:134", "has": "app.route('/api/csc', csc)"}]` | GET /api/csc/oauth/authorize, GET /api/csc/oauth/callback, GET /api/csc/session-status |  |  |  |  |  |
| Jobs endpoint | servizio o API |  | Server |  | Where the local provider posts a job, Inngest calls its functions, and the Bull Board is shown for BullMQ. | packages/lib/jobs/client | `[{"at": "apps/remix/server/router.ts:138", "has": "jobsClient.getApiHandler()"}]` | POST /api/jobs/:jobDefinitionId/:jobId, GET /api/jobs/board |  |  |  |  |  |
| Stripe webhook | servizio o API |  | Server |  | Receives the billing events of Stripe. | apps/remix/app/routes/api+/stripe.webhook.ts, packages/ee/server-only/stripe/webhook | `[{"at": "apps/remix/app/routes/api+/stripe.webhook.ts:6", "has": "stripeWebhookHandler(request)"}]` | POST /api/stripe/webhook |  |  |  |  |  |
| Health endpoints | servizio o API |  | Server |  | State of the database and of the signing certificate. | apps/remix/app/routes/api+/health.ts, apps/remix/app/routes/api+/certificate-status.ts, packages/lib/server-only/cert | `[{"at": "apps/remix/app/routes/api+/health.ts:18", "has": "SELECT 1"}]` | GET /api/health, GET /api/certificate-status |  |  |  |  |  |
| Preference endpoints | servizio o API |  | Server |  | Keep language, theme, preferred team and interface preferences in cookies. | apps/remix/app/routes/api+/locale.tsx, apps/remix/app/routes/api+/theme.tsx, apps/remix/app/routes/api+/preferred-team.tsx, apps/remix/app/routes/api+/user-preferences.tsx, apps/remix/app/storage | `[{"at": "apps/remix/app/routes/api+/user-preferences.tsx:10", "has": "export const action"}]` | POST /api/locale, POST /api/theme, POST /api/preferred-team, POST /api/user-preferences |  |  |  |  |  |
| Image endpoints | servizio o API |  | Server |  | Serve avatars and brand logos. | apps/remix/app/routes/api+/avatar.$id.tsx, apps/remix/app/routes/api+/branding.logo.organisation.$orgId.ts, apps/remix/app/routes/api+/branding.logo.team.$teamId.ts | `[{"at": "apps/remix/app/routes/api+/avatar.$id.tsx:5", "has": "loader"}]` | GET /api/avatar/:id, GET /api/branding/logo/organisation/:orgId, GET /api/branding/logo/team/:teamId |  |  |  |  |  |
| Plan limits | funzionalità |  | Server |  | Counts what an organisation may still create or send with its plan and answers the limits to the app. | packages/ee/server-only/limits, apps/remix/app/routes/api+/limits.tsx, packages/lib/server-only/rate-limit/check-monthly-quota.ts, packages/lib/server-only/rate-limit/assert-organisation-rates-and-limits.ts | `[{"at": "packages/ee/server-only/limits/server.ts:17", "has": "getServerLimits"}]` | GET /api/limits |  |  |  |  |  |
| Analytics proxy | gateway |  | Server |  | Forwards the analytics requests of the browser to PostHog under the app's own address. | apps/remix/app/routes/_redirects+/ingest.$.tsx | `[{"at": "apps/remix/app/routes/_redirects+/ingest.$.tsx:9", "has": "posthogProxy"}]` | GET /ingest/*, POST /ingest/* |  |  |  |  |  |
| Webhook dispatch | funzionalità |  | Server |  | Finds the webhooks of an event and starts one job per endpoint; a legacy route accepts signed triggers. | packages/lib/server-only/webhooks, apps/remix/app/routes/api+/webhook.trigger.ts | `[{"at": "packages/lib/server-only/webhooks/trigger/trigger-webhook.ts:15", "has": "getAllWebhooksByEventTrigger"}]` | POST /api/webhook/trigger |  |  |  |  |  |
| Envelope services | funzionalità |  | Server |  | The life of an envelope: creation, editing, sending, viewing, signing, rejection, cancellation and deletion. | packages/lib/server-only/envelope, packages/lib/server-only/document, packages/lib/server-only/recipient, packages/lib/server-only/field, packages/lib/server-only/envelope-item, packages/lib/server-only/envelope-content, packages/lib/server-only/envelope-attachment, packages/lib/server-only/document-data, packages/lib/server-only/data-content, packages/lib/server-only/document-meta, packages/lib/server-only/folder, packages/lib/server-only/share, packages/lib/server-only/signature-level | `[{"at": "packages/lib/server-only/document/send-document.ts:65", "has": "export const sendDocument"}]` |  |  |  |  |  |  |
| Template services | funzionalità |  | Server |  | Documents made from a template, direct links and bulk-send validation. | packages/lib/server-only/template | `[{"at": "packages/lib/server-only/template/create-document-from-template.ts:306", "has": "createDocumentFromTemplate"}]` |  |  |  |  |  |  |
| Account services | funzionalità |  | Server |  | Creation, verification, recovery, second factor, disabling and deletion of user accounts. | packages/lib/server-only/user, packages/lib/server-only/auth, packages/lib/server-only/profile, packages/lib/server-only/captcha, packages/lib/server-only/2fa | `[{"at": "packages/lib/server-only/user/create-user.ts:16", "has": "export const createUser"}]` |  |  |  |  |  |  |
| Organisation and team services | funzionalità |  | Server |  | Organisations, teams, invitations, settings, branding, analytics and embed tokens. | packages/lib/server-only/organisation, packages/lib/server-only/team, packages/lib/server-only/branding, packages/lib/server-only/subscription, packages/lib/server-only/embedding, packages/lib/server-only/embedding-presign | `[{"at": "packages/lib/server-only/organisation/create-organisation.ts:51", "has": "prisma.$transaction"}]` |  |  |  |  |  |  |
| Administration services | funzionalità |  | Server |  | Statistics, global search, user changes and site settings of the instance. | packages/lib/server-only/admin, packages/lib/server-only/site-settings | `[{"at": "packages/lib/server-only/site-settings/upsert-site-setting.ts:10", "has": "siteSettings.upsert"}]` |  |  |  |  |  |  |
| Billing services | funzionalità |  | Server |  | Checkout, portal, invoices, seats and the copy of the Stripe subscription in the database. | packages/ee/server-only/stripe, packages/lib/server-only/stripe | `[{"at": "packages/ee/server-only/stripe/sync-stripe-customer-subscription.ts:39", "has": "stripe.subscriptions.list"}]` |  |  |  |  |  |  |
| Sender domain services | funzionalità |  | Server |  | Registers, verifies and removes the sender domains of organisations, and links organisation accounts. | packages/ee/server-only/lib | `[{"at": "packages/ee/server-only/lib/create-email-domain.ts:41", "has": "CreateEmailIdentityCommand"}]` |  |  |  |  |  |  |
| Document conversion | funzionalità |  | Server |  | Turns an uploaded DOCX into a PDF, with a circuit breaker. | packages/lib/server-only/document-conversion | `[{"at": "packages/lib/server-only/document-conversion/index.ts:27", "has": "convertToPdf"}]` |  |  |  |  |  |  |
| PDF sealing | funzionalità |  | Server |  | Draws fields, certificate and audit log into the PDF and signs it with the instance certificate. | packages/signing, packages/lib/server-only/pdf, packages/lib/server-only/htmltopdf, packages/lib/server-only/konva | `[{"at": "packages/signing/index.ts:39", "has": "export const signPdf"}]` |  |  |  |  |  |  |
| File storage | funzionalità |  | Server |  | Keeps the bytes of a file in the database, on S3 or on Azure Blob Storage, as one variable says. | packages/lib/universal/upload | `[{"at": "packages/lib/universal/upload/put-file.server.ts:90", "has": "putFileServerSide"}]` |  |  |  |  |  |  |
| E-mail delivery | funzionalità |  | Server |  | Templates, branding, languages and the transport (SMTP, Resend or MailChannels) of every e-mail. | packages/email, packages/lib/server-only/email | `[{"at": "packages/email/mailer.ts:108", "has": "export const mailer"}]` |  |  |  |  |  |  |
| Rate limiting | funzionalità |  | Server |  | Counts requests per address and identifier in the database. | packages/lib/server-only/rate-limit | `[{"at": "packages/lib/server-only/rate-limit/rate-limit.ts:84", "has": "rateLimit.upsert"}]` |  |  |  |  |  |  |
| Licence check | funzionalità |  | Server |  | Verifies the enterprise licence key at start and on request and keeps the answer in a local file. | packages/lib/server-only/license | `[{"at": "packages/lib/server-only/license/license-client.ts:159", "has": "fetch(endpoint"}]` |  |  |  |  |  |  |
| Telemetry | funzionalità |  | Server |  | Anonymous start and heartbeat events of self-hosted instances, and server-side product events. | packages/lib/server-only/telemetry, packages/lib/server-only/analytics | `[{"at": "packages/lib/server-only/telemetry/telemetry-client.ts:118", "has": "telemetry_selfhoster_startup"}]` |  |  |  |  |  |  |
| Document sealing job | coda |  | Background jobs |  | Builds and signs the final PDF of a finished or rejected document. | packages/lib/jobs/definitions/internal/seal-document.ts, packages/lib/jobs/definitions/internal/seal-document.handler.ts | `[{"at": "packages/lib/jobs/definitions/internal/seal-document.ts:6", "has": "internal.seal-document"}]` |  |  |  |  |  |  |
| E-mail jobs | coda |  | Background jobs |  | One job per kind of e-mail: signing request, completion, rejection, cancellation, confirmation, membership and limit notices. | packages/lib/jobs/definitions/emails | `[{"at": "packages/lib/jobs/definitions/emails/send-signing-email.ts:6", "has": "send.signing.requested.email"}]` |  |  |  |  |  |  |
| Webhook job | coda |  | Background jobs |  | Posts one event to one webhook endpoint and keeps the answer. | packages/lib/jobs/definitions/internal/execute-webhook.ts, packages/lib/jobs/definitions/internal/execute-webhook.handler.ts | `[{"at": "packages/lib/jobs/definitions/internal/execute-webhook.ts:7", "has": "internal.execute-webhook"}]` |  |  |  |  |  |  |
| Bulk send job | coda |  | Background jobs |  | Makes and sends one document per row of an uploaded CSV. | packages/lib/jobs/definitions/internal/bulk-send-template.ts, packages/lib/jobs/definitions/internal/bulk-send-template.handler.ts | `[{"at": "packages/lib/jobs/definitions/internal/bulk-send-template.ts:6", "has": "internal.bulk-send-template"}]` |  |  |  |  |  |  |
| Recipient expiry job | coda |  | Background jobs |  | Marks one recipient as expired and tells the owner. | packages/lib/jobs/definitions/internal/process-recipient-expired.ts, packages/lib/jobs/definitions/internal/process-recipient-expired.handler.ts | `[{"at": "packages/lib/jobs/definitions/internal/process-recipient-expired.ts:5", "has": "internal.process-recipient-expired"}]` |  |  |  |  |  |  |
| Signing reminder job | coda |  | Background jobs |  | Sends one reminder to one recipient and plans the next. | packages/lib/jobs/definitions/internal/process-signing-reminder.ts, packages/lib/jobs/definitions/internal/process-signing-reminder.handler.ts | `[{"at": "packages/lib/jobs/definitions/internal/process-signing-reminder.ts:5", "has": "internal.process-signing-reminder"}]` |  |  |  |  |  |  |
| Organisation jobs | coda |  | Background jobs |  | Deletion of an organisation, end of its subscription, seat count and changes of claims. | packages/lib/jobs/definitions/internal/admin-delete-organisation.ts, packages/lib/jobs/definitions/internal/admin-delete-organisation.handler.ts, packages/lib/jobs/definitions/internal/cancel-organisation-subscription.ts, packages/lib/jobs/definitions/internal/cancel-organisation-subscription.handler.ts, packages/lib/jobs/definitions/internal/sync-organisation-seats.ts, packages/lib/jobs/definitions/internal/sync-organisation-seats.handler.ts, packages/lib/jobs/definitions/internal/backport-subscription-claims.ts, packages/lib/jobs/definitions/internal/backport-subscription-claims.handler.ts | `[{"at": "packages/lib/jobs/definitions/internal/sync-organisation-seats.ts:5", "has": "internal.sync-organisation-seats"}]` |  |  |  |  |  |  |
| Document sealing sweep | lavoro a orario |  | Background jobs |  | Every fifteen minutes starts the sealing of finished documents that were left pending. | packages/lib/jobs/definitions/internal/seal-document-sweep.ts, packages/lib/jobs/definitions/internal/seal-document-sweep.handler.ts | `[{"at": "packages/lib/jobs/definitions/internal/seal-document-sweep.ts:18", "has": "*/15 * * * *"}]` |  |  |  |  |  |  |
| Recipient expiry sweep | lavoro a orario |  | Background jobs |  | Every fifteen minutes finds the recipients whose time to sign is over. | packages/lib/jobs/definitions/internal/expire-recipients-sweep.ts, packages/lib/jobs/definitions/internal/expire-recipients-sweep.handler.ts | `[{"at": "packages/lib/jobs/definitions/internal/expire-recipients-sweep.ts:18", "has": "*/15 * * * *"}]` |  |  |  |  |  |  |
| Signing reminder sweep | lavoro a orario |  | Background jobs |  | Every fifteen minutes finds the recipients who are due a reminder. | packages/lib/jobs/definitions/internal/send-signing-reminders-sweep.ts, packages/lib/jobs/definitions/internal/send-signing-reminders-sweep.handler.ts | `[{"at": "packages/lib/jobs/definitions/internal/send-signing-reminders-sweep.ts:20", "has": "*/15 * * * *"}]` |  |  |  |  |  |  |
| Sender domain sync | lavoro a orario |  | Background jobs |  | Every hour checks the pending sender domains. | packages/lib/jobs/definitions/internal/sync-email-domains.ts, packages/lib/jobs/definitions/internal/sync-email-domains.handler.ts | `[{"at": "packages/lib/jobs/definitions/internal/sync-email-domains.ts:18", "has": "0 * * * *"}]` |  |  |  |  |  |  |
| Seat drift alert | lavoro a orario |  | Background jobs |  | Once a day reports organisations whose members and paid seats differ. | packages/lib/jobs/definitions/internal/alert-organisation-seat-drift.ts, packages/lib/jobs/definitions/internal/alert-organisation-seat-drift.handler.ts | `[{"at": "packages/lib/jobs/definitions/internal/alert-organisation-seat-drift.ts:20", "has": "0 0 * * *"}]` |  |  |  |  |  |  |
| Rate limit cleanup | lavoro a orario |  | Background jobs |  | Every fifteen minutes deletes old rate-limit counters. | packages/lib/jobs/definitions/internal/cleanup-rate-limits.ts, packages/lib/jobs/definitions/internal/cleanup-rate-limits.handler.ts | `[{"at": "packages/lib/jobs/definitions/internal/cleanup-rate-limits.ts:18", "has": "*/15 * * * *"}]` |  |  |  |  |  |  |
| Auth hand-off cleanup | lavoro a orario |  | Background jobs |  | Every fifteen minutes deletes expired embed hand-offs. | packages/lib/jobs/definitions/internal/cleanup-auth-handoffs.ts, packages/lib/jobs/definitions/internal/cleanup-auth-handoffs.handler.ts | `[{"at": "packages/lib/jobs/definitions/internal/cleanup-auth-handoffs.ts:18", "has": "*/15 * * * *"}]` |  |  |  |  |  |  |
| User | entità |  | Database | Postgres | A person with an account, their roles and second-factor state. | packages/prisma/schema.prisma::User, store:postgresql/User | `[{"at": "packages/prisma/schema.prisma:39", "has": "model User {"}]` |  |  |  |  |  |  |
| Session | entità |  | Database | Postgres | A signed-in browser. | packages/prisma/schema.prisma::Session, store:postgresql/Session | `[{"at": "packages/prisma/schema.prisma:368", "has": "model Session {"}]` |  |  |  |  |  |  |
| Linked account | entità |  | Database | Postgres | The identity of a user at an OAuth provider. | packages/prisma/schema.prisma::Account, store:postgresql/Account | `[{"at": "packages/prisma/schema.prisma:342", "has": "model Account {"}]` |  |  |  |  |  |  |
| Passkey | entità |  | Database | Postgres | A WebAuthn credential of a user. | packages/prisma/schema.prisma::Passkey, store:postgresql/Passkey | `[{"at": "packages/prisma/schema.prisma:130", "has": "model Passkey {"}]` |  |  |  |  |  |  |
| Verification token | entità |  | Database | Postgres | Single-use tokens of e-mail confirmation, password reset, passkey challenges and account linking. | packages/prisma/schema.prisma::VerificationToken, packages/prisma/schema.prisma::PasswordResetToken, packages/prisma/schema.prisma::AnonymousVerificationToken, store:postgresql/VerificationToken, store:postgresql/PasswordResetToken | `[{"at": "packages/prisma/schema.prisma:154", "has": "model VerificationToken {"}]` |  |  |  |  |  |  |
| Auth hand-off | entità |  | Database | Postgres | The short-lived record that carries a sign-in from the popup to the embedding iframe. | packages/prisma/schema.prisma::AuthHandoff, store:postgresql/AuthHandoff | `[{"at": "packages/prisma/schema.prisma:389", "has": "model AuthHandoff {"}]` |  |  |  |  |  |  |
| Security audit log | entità |  | Database | Postgres | Security events of an account. | packages/prisma/schema.prisma::UserSecurityAuditLog, store:postgresql/UserSecurityAuditLog | `[{"at": "packages/prisma/schema.prisma:110", "has": "model UserSecurityAuditLog {"}]` |  |  |  |  |  |  |
| Envelope | entità |  | Database | Postgres | A document or a template with its files, e-mail settings, added contents and attachments. | packages/prisma/schema.prisma::Envelope, packages/prisma/schema.prisma::EnvelopeItem, packages/prisma/schema.prisma::DocumentMeta, packages/prisma/schema.prisma::EnvelopeContent, packages/prisma/schema.prisma::EnvelopeAttachment, store:postgresql/Envelope, store:postgresql/EnvelopeItem, store:postgresql/DocumentMeta | `[{"at": "packages/prisma/schema.prisma:453", "has": "model Envelope {"}]` |  |  |  |  |  |  |
| Document data | entità |  | Database | Postgres | The bytes of a PDF, or the key of the object that holds them, in the current and the initial version. | packages/prisma/schema.prisma::DocumentData, packages/prisma/schema.prisma::DataContent, store:postgresql/DocumentData | `[{"at": "packages/prisma/schema.prisma:567", "has": "model DocumentData {"}]` |  |  |  |  |  |  |
| Recipient record | entità |  | Database | Postgres | Who receives an envelope, with role, order, token, and the send, read and signing state. | packages/prisma/schema.prisma::Recipient, store:postgresql/Recipient | `[{"at": "packages/prisma/schema.prisma:652", "has": "model Recipient {"}]` |  |  |  |  |  |  |
| Field | entità |  | Database | Postgres | A place to fill on a page, its value and its signature. | packages/prisma/schema.prisma::Field, packages/prisma/schema.prisma::Signature, store:postgresql/Field, store:postgresql/Signature | `[{"at": "packages/prisma/schema.prisma:709", "has": "model Field {"}]` |  |  |  |  |  |  |
| Document audit log | entità |  | Database | Postgres | Everything that happened to an envelope. | packages/prisma/schema.prisma::DocumentAuditLog, store:postgresql/DocumentAuditLog | `[{"at": "packages/prisma/schema.prisma:537", "has": "model DocumentAuditLog {"}]` |  |  |  |  |  |  |
| Remote signing session | entità |  | Database | Postgres | The remote credential of a recipient and the prepared hashes of one signing. | packages/prisma/schema.prisma::CscSession, packages/prisma/schema.prisma::CscCredential, store:postgresql/CscSession, store:postgresql/CscCredential | `[{"at": "packages/prisma/schema.prisma:821", "has": "model CscSession {"}]` |  |  |  |  |  |  |
| Share link | entità |  | Database | Postgres | The slug of a shared signature. | packages/prisma/schema.prisma::DocumentShareLink, store:postgresql/DocumentShareLink | `[{"at": "packages/prisma/schema.prisma:849", "has": "model DocumentShareLink {"}]` |  |  |  |  |  |  |
| Template direct link | entità |  | Database | Postgres | The public link of a template. | packages/prisma/schema.prisma::TemplateDirectLink, store:postgresql/TemplateDirectLink | `[{"at": "packages/prisma/schema.prisma:1153", "has": "model TemplateDirectLink {"}]` |  |  |  |  |  |  |
| Folder | entità |  | Database | Postgres | A folder of documents or templates. | packages/prisma/schema.prisma::Folder, store:postgresql/Folder | `[{"at": "packages/prisma/schema.prisma:424", "has": "model Folder {"}]` |  |  |  |  |  |  |
| Organisation record | entità |  | Database | Postgres | An organisation with members, groups, settings and single sign-on portal. | packages/prisma/schema.prisma::Organisation, packages/prisma/schema.prisma::OrganisationMember, packages/prisma/schema.prisma::OrganisationGroup, packages/prisma/schema.prisma::OrganisationGroupMember, packages/prisma/schema.prisma::OrganisationGlobalSettings, packages/prisma/schema.prisma::OrganisationAuthenticationPortal, store:postgresql/Organisation, store:postgresql/OrganisationMember | `[{"at": "packages/prisma/schema.prisma:867", "has": "model Organisation {"}]` |  |  |  |  |  |  |
| Organisation invite | entità |  | Database | Postgres | An invitation to an organisation and its state. | packages/prisma/schema.prisma::OrganisationMemberInvite, store:postgresql/OrganisationMemberInvite | `[{"at": "packages/prisma/schema.prisma:928", "has": "model OrganisationMemberInvite {"}]` |  |  |  |  |  |  |
| Organisation monthly usage | entità |  | Database | Postgres | What an organisation used in a month, counted against its quota. | packages/prisma/schema.prisma::OrganisationMonthlyStat, store:postgresql/OrganisationMonthlyStat | `[{"at": "packages/prisma/schema.prisma:322", "has": "model OrganisationMonthlyStat {"}]` |  |  |  |  |  |  |
| Team | entità |  | Database | Postgres | A team of an organisation with groups, settings and public profile. | packages/prisma/schema.prisma::Team, packages/prisma/schema.prisma::TeamGroup, packages/prisma/schema.prisma::TeamGlobalSettings, packages/prisma/schema.prisma::TeamProfile, store:postgresql/Team | `[{"at": "packages/prisma/schema.prisma:1098", "has": "model Team {"}]` |  |  |  |  |  |  |
| Team e-mail | entità |  | Database | Postgres | The shared address of a team and its pending verification. | packages/prisma/schema.prisma::TeamEmail, packages/prisma/schema.prisma::TeamEmailVerification, store:postgresql/TeamEmail, store:postgresql/TeamEmailVerification | `[{"at": "packages/prisma/schema.prisma:1127", "has": "model TeamEmail {"}]` |  |  |  |  |  |  |
| Subscription | entità |  | Database | Postgres | The copy of the Stripe subscription of an organisation. | packages/prisma/schema.prisma::Subscription, store:postgresql/Subscription | `[{"at": "packages/prisma/schema.prisma:242", "has": "model Subscription {"}]` |  |  |  |  |  |  |
| Subscription claim | entità |  | Database | Postgres | The limits and features of a plan, and the copy an organisation holds. | packages/prisma/schema.prisma::SubscriptionClaim, packages/prisma/schema.prisma::OrganisationClaim, store:postgresql/SubscriptionClaim, store:postgresql/OrganisationClaim | `[{"at": "packages/prisma/schema.prisma:261", "has": "model SubscriptionClaim {"}]` |  |  |  |  |  |  |
| API token | entità |  | Database | Postgres | A hashed token of the public API. | packages/prisma/schema.prisma::ApiToken, store:postgresql/ApiToken | `[{"at": "packages/prisma/schema.prisma:222", "has": "model ApiToken {"}]` |  |  |  |  |  |  |
| Webhook | entità |  | Database | Postgres | An endpoint of a team and the events it wants. | packages/prisma/schema.prisma::Webhook, store:postgresql/Webhook | `[{"at": "packages/prisma/schema.prisma:184", "has": "model Webhook {"}]` |  |  |  |  |  |  |
| Webhook call | entità |  | Database | Postgres | One call of a webhook with its answer. | packages/prisma/schema.prisma::WebhookCall, store:postgresql/WebhookCall | `[{"at": "packages/prisma/schema.prisma:204", "has": "model WebhookCall {"}]` |  |  |  |  |  |  |
| Sender domain | entità |  | Database | Postgres | A domain an organisation sends from, its keys and its addresses. | packages/prisma/schema.prisma::EmailDomain, packages/prisma/schema.prisma::OrganisationEmail, store:postgresql/EmailDomain, store:postgresql/OrganisationEmail | `[{"at": "packages/prisma/schema.prisma:1238", "has": "model EmailDomain {"}]` |  |  |  |  |  |  |
| E-mail transport | entità |  | Database | Postgres | An encrypted e-mail transport an administrator gives to a plan or an organisation. | packages/prisma/schema.prisma::EmailTransport, store:postgresql/EmailTransport | `[{"at": "packages/prisma/schema.prisma:1283", "has": "model EmailTransport {"}]` |  |  |  |  |  |  |
| Site setting | entità |  | Database | Postgres | Banner, e-mail blocklist and telemetry identifier of the instance. | packages/prisma/schema.prisma::SiteSettings, store:postgresql/SiteSettings | `[{"at": "packages/prisma/schema.prisma:1165", "has": "model SiteSettings {"}]` |  |  |  |  |  |  |
| Background job record | entità |  | Database | Postgres | A job and its tasks with their state and retries. | packages/prisma/schema.prisma::BackgroundJob, packages/prisma/schema.prisma::BackgroundJobTask, store:postgresql/BackgroundJob, store:postgresql/BackgroundJobTask | `[{"at": "packages/prisma/schema.prisma:1181", "has": "model BackgroundJob {"}]` |  |  |  |  |  |  |
| Rate limit counter | entità |  | Database | Postgres | Requests counted in a time window. | packages/prisma/schema.prisma::RateLimit, store:postgresql/RateLimit | `[{"at": "packages/prisma/schema.prisma:1343", "has": "model RateLimit {"}]` |  |  |  |  |  |  |
| Avatar image | entità |  | Database | Postgres | The picture of a user, team or organisation. | packages/prisma/schema.prisma::AvatarImage, store:postgresql/AvatarImage | `[{"at": "packages/prisma/schema.prisma:1224", "has": "model AvatarImage {"}]` |  |  |  |  |  |  |
| Embedded signature | entità |  | Database | Postgres | The signature of a user of an embedding site, kept for the next document. | packages/prisma/schema.prisma::EmbedSignature, store:postgresql/EmbedSignature | `[{"at": "packages/prisma/schema.prisma:1325", "has": "model EmbedSignature {"}]` |  |  |  |  |  |  |
| Growth statistics | servizio o API |  | Public statistics API |  | Users, completed documents and signer conversion by month, and customers. | apps/openpage-api/app/growth, apps/openpage-api/lib/growth | `[{"at": "apps/openpage-api/app/growth/route.ts:15", "has": "export function GET"}]` | GET /growth, GET /growth/completed-documents, GET /growth/new-users, GET /growth/signer-conversion, GET /growth/total-completed-documents, GET /growth/total-customers, GET /growth/total-signer-conversion, GET /growth/total-users |  |  |  |  |  |
| Community and GitHub statistics | servizio o API |  | Public statistics API |  | Stars, forks, issues and pull requests, now and over time. | apps/openpage-api/app/community, apps/openpage-api/app/github, apps/openpage-api/app/route.ts | `[{"at": "apps/openpage-api/app/github/stars/route.ts:4", "has": "api.github.com"}]` | GET /, GET /community, GET /community/total-forks, GET /community/total-issues, GET /community/total-prs, GET /community/total-stars, GET /github, GET /github/forks, GET /github/issues, GET /github/prs, GET /github/stars |  |  |  |  |  |
| Documentation pages | schermata |  | Documentation site | Browser | The home page and every documentation page. | apps/docs/content, apps/docs/src/app/docs, apps/docs/src/app/(home), apps/docs/src/components | `[{"at": "apps/docs/src/app/docs/[[...slug]]/page.tsx:15", "has": "/docs/[[...slug]]"}]` | GET /, GET /docs/:slug* |  |  |  |  |  |
| Documentation endpoints | servizio o API |  | Documentation site |  | Search index, plain-text pages for language models, social images, sitemap. | apps/docs/src/app/api/search, apps/docs/src/app/llms.txt, apps/docs/src/app/llms-full.txt, apps/docs/src/app/llms.mdx, apps/docs/src/app/og, apps/docs/src/app/sitemap.ts, apps/docs/src/app/robots.ts | `[{"at": "apps/docs/src/app/api/search/route.ts:4", "has": "createFromSource"}]` | GET /api/search, GET /llms.txt, GET /llms-full.txt, GET /llms.mdx/docs/:slug*, GET /og/docs/:slug* |  |  |  |  |  |
| Template preview | schermata |  | E-mail preview | Browser | One e-mail template with editable properties, shown in a frame. | packages/email/preview/app/routes, packages/email/preview/app/components/playground.tsx | `[{"at": "packages/email/preview/app/routes.ts:6", "has": ":slug"}]` | GET /, GET /:slug, POST /api/render |  |  |  |  |  |
| Continuous integration | altro |  | Build and release |  | Build, container build, end-to-end tests and code scanning. | .github/workflows/ci.yml, .github/workflows/e2e-tests.yml, .github/workflows/codeql-analysis.yml, .github/actions | `[{"at": ".github/workflows/e2e-tests.yml:85", "has": "npm run test:e2e"}]` |  |  |  |  |  |  |
| Release workflows | altro |  | Build and release |  | Moves a tag to the release branch and publishes the container images. | .github/workflows/deploy.yml, .github/workflows/publish.yml, docker/build.sh, docker/buildx.sh, docker/buildx-and-push.sh | `[{"at": ".github/workflows/publish.yml:70", "has": "docker push --all-tags"}]` |  |  |  |  |  |  |
| Translation workflows | lavoro a orario |  | Build and release |  | Extract the messages and exchange the catalogues with Crowdin, every two hours and on a push. | .github/workflows/translations-upload.yml, .github/workflows/translations-pull.yml, .github/workflows/translations-force-pull.yml, crowdin.yml, lingui.config.ts, packages/lib/translations | `[{"at": ".github/workflows/translations-pull.yml:7", "has": "0 */2 * * *"}]` |  |  |  |  |  |  |
| Container image | altro |  | Build and release |  | The image that migrates the database and starts the server. | docker/Dockerfile, docker/Dockerfile.chromium, docker/start.sh | `[{"at": "docker/start.sh:34", "has": "node build/server/main.js"}]` |  |  |  |  |  |  |
| Sender | attore | external |  |  | A member of a team who prepares and sends documents. |  | `[{"at": "apps/remix/app/routes/_authenticated+/t.$teamUrl+/documents._index.tsx:51", "has": "DocumentsPage"}]` |  | apps/remix/app/routes/_authenticated+/t.$teamUrl+/documents._index.tsx:51 |  |  |  |  |
| Recipient | attore | external |  |  | Who signs, approves, views or rejects a document, with or without an account. |  | `[{"at": "apps/remix/app/routes/_recipient+/sign.$token+/_index.tsx:408", "has": "SigningPage"}]` |  | apps/remix/app/routes/_recipient+/sign.$token+/_index.tsx:408 |  |  |  |  |
| Organisation manager | attore | external |  |  | Who runs an organisation and its teams, members and plan. |  | `[{"at": "packages/prisma/schema.prisma:995", "has": "enum OrganisationMemberRole"}]` |  | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings._layout.tsx:43 |  |  |  |  |
| Administrator | attore | external |  |  | Who runs the instance. |  | `[{"at": "packages/prisma/schema.prisma:34", "has": "enum Role"}]` |  | apps/remix/app/routes/_authenticated+/admin+/_layout.tsx:33 |  |  |  |  |
| Visitor | attore | external |  |  | Anyone who opens a public page or the documentation. |  | `[{"at": "apps/docs/src/app/(home)/page.tsx:11", "has": "HomePage"}]` |  | apps/remix/app/routes/_profile+/p.$url.tsx:50, apps/docs/src/app/(home)/page.tsx:11 |  |  |  |  |
| Contributor | attore | external |  |  | Who develops the project. |  | `[{"at": "README.md:130", "has": "npm run dx"}]` |  | README.md:130 |  |  |  |  |
| Browser | dispositivo | external |  |  | The web browser of a person. |  | `[{"at": "apps/remix/app/entry.client.tsx:43", "has": "posthog.init"}]` |  | apps/remix/app/entry.client.tsx |  |  |  |  |
| Signing certificate file | filesystem | external |  |  | The PKCS#12 file the local transport signs with. |  | `[{"at": "packages/signing/transports/local.ts:15", "has": "readFileSync(localFilePath)"}]` |  | packages/signing/transports/local.ts:15, docker/start.sh:9 |  |  |  |  |
| Licence cache file | filesystem | external |  |  | The last answer of the licence server. |  | `[{"at": "packages/lib/server-only/license/license-client.ts:180", "has": "fs.writeFile(licenseFilePath"}]` |  | packages/lib/server-only/license/license-client.ts:177 |  |  |  |  |
| Telemetry node file | filesystem | external |  |  | The identifier of this machine in the temporary folder. |  | `[{"at": "packages/lib/server-only/telemetry/telemetry-client.ts:186", "has": "fs.writeFile(nodeIdPath"}]` |  | packages/lib/server-only/telemetry/telemetry-client.ts:170 |  |  |  |  |
| Log file | filesystem | external |  |  | Where the server log goes when a path is given. |  | `[{"at": "packages/lib/utils/logger.ts:20", "has": "pino/file"}]` |  | packages/lib/utils/logger.ts:16 |  |  |  |  |
| Google Cloud credentials file | filesystem | external |  |  | The credentials written from a variable for the Google Cloud signing transport. |  | `[{"at": "packages/signing/transports/google-cloud.ts:62", "has": "fs.writeFileSync"}]` |  | packages/signing/transports/google-cloud.ts:62 |  |  |  |  |
| Postgres | database | external |  |  | The database server. |  | `[{"at": "docker/development/compose.yml:5", "has": "postgres:15"}]` |  | packages/prisma/schema.prisma:22, docker/development/compose.yml:5 | postgresql | provider | relational database server | Prisma and Kysely over the PostgreSQL protocol |
| Redis | coda | external |  |  | Holds the jobs when BullMQ is chosen. |  | `[{"at": "packages/lib/jobs/client/bullmq.ts:49", "has": "new IORedis"}]` |  | packages/lib/jobs/client/bullmq.ts:49, docker/development/compose.yml:30 | redis | provider | queue store of the BullMQ provider | ioredis connection |
| Inngest | coda | external |  |  | Runs the jobs when it is chosen. |  | `[{"at": "packages/lib/jobs/client/inngest.ts:24", "has": "new InngestClient"}]` |  | packages/lib/jobs/client/inngest.ts:24 | inngest | provider | hosted job queue and scheduler | events sent by its client, functions called back over HTTP |
| SMTP server | servizio o API | external |  |  | The default way e-mail leaves. |  | `[{"at": "packages/email/mailer.ts:94", "has": "NEXT_PRIVATE_SMTP_HOST"}]` |  | packages/email/mailer.ts:93 |  | provider | outgoing e-mail | mail protocol |
| Resend | servizio o API | external |  |  | E-mail service chosen by a variable or by an administrator's transport. |  | `[{"at": "packages/email/mailer.ts:71", "has": "ResendTransport"}]` |  | packages/email/mailer.ts:70 | resend | provider | outgoing e-mail | API calls through a Nodemailer transport |
| MailChannels | servizio o API | external |  |  | E-mail service chosen by a variable or by an administrator's transport. |  | `[{"at": "packages/email/transports/mailchannels.ts:40", "has": "api.mailchannels.net"}]` |  | packages/email/transports/mailchannels.ts:72 | mailchannels | provider | outgoing e-mail | HTTP API calls |
| AWS Simple Email Service | servizio o API | external |  |  | Registers and verifies the domains organisations send from. |  | `[{"at": "packages/ee/server-only/lib/create-email-domain.ts:24", "has": "new SESv2Client"}]` |  | packages/ee/server-only/lib/create-email-domain.ts:24 | aws.ses | provider | identity of the sender domains | SES v2 API calls |
| AWS S3 | servizio o API | external |  |  | Object storage, or another service with the same API. |  | `[{"at": "packages/lib/universal/upload/providers/s3-provider.ts:16", "has": "new S3Client"}]` |  | packages/lib/universal/upload/providers/s3-provider.ts:16 | aws.s3 | provider | storage of the documents | S3 API calls and presigned URLs |
| AWS CloudFront | servizio o API | external |  |  | Serves the objects of S3 when a distribution is set. |  | `[{"at": "packages/lib/universal/upload/providers/s3-provider.ts:78", "has": "getCloudfrontSignedUrl"}]` |  | packages/lib/universal/upload/providers/s3-provider.ts:78 | aws.cloudfront | provider | delivery of stored documents | signed URLs |
| Azure Blob Storage | servizio o API | external |  |  | Object storage when it is chosen. |  | `[{"at": "packages/lib/universal/upload/providers/azure-blob-provider.ts:32", "has": "new BlobServiceClient"}]` |  | packages/lib/universal/upload/providers/azure-blob-provider.ts:32 | azure.blobstorage | provider | storage of the documents | SDK calls and signed URLs |
| Google OAuth | autenticazione | external |  |  | Identity provider. |  | `[{"at": "packages/auth/server/config.ts:29", "has": "accounts.google.com"}]` |  | packages/auth/server/config.ts:29 | google.oauth | provider | sign-in with a Google account | OpenID Connect redirect and token exchange |
| Microsoft OAuth | autenticazione | external |  |  | Identity provider. |  | `[{"at": "packages/auth/server/config.ts:39", "has": "login.microsoftonline.com"}]` |  | packages/auth/server/config.ts:39 | microsoft.oauth | provider | sign-in with a Microsoft account | OpenID Connect redirect and token exchange |
| OpenID Connect provider | autenticazione | external |  |  | Any provider with a discovery document. |  | `[{"at": "packages/auth/server/config.ts:49", "has": "NEXT_PRIVATE_OIDC_WELL_KNOWN"}]` |  | packages/auth/server/config.ts:49, packages/auth/server/lib/utils/open-id.ts:19 |  | provider | sign-in with an identity provider of the instance or of an organisation | OpenID Connect redirect and token exchange |
| Cloudflare Turnstile | servizio o API | external |  |  | Captcha service. |  | `[{"at": "packages/lib/server-only/captcha/verify-captcha.ts:5", "has": "challenges.cloudflare.com"}]` |  | packages/lib/server-only/captcha/verify-captcha.ts:5 | cloudflare.turnstile | provider | check against bots at sign-in and sign-up | browser widget and one verification call |
| Cloud KMS | servizio o API | external |  |  | Key service of the gcloud-hsm transport. |  | `[{"at": "packages/signing/transports/google-cloud.ts:72", "has": "GoogleKmsSigner.create"}]` |  | packages/signing/transports/google-cloud.ts:72 | gcp.kms | provider | hardware key that signs the documents | API calls |
| Cloud Secret Manager | servizio o API | external |  |  | Gives the certificate of the gcloud-hsm transport. |  | `[{"at": "packages/signing/transports/google-cloud.ts:34", "has": "getCertificateFromSecretManager"}]` |  | packages/signing/transports/google-cloud.ts:34 | gcp.secretmanager | provider | store of the signing certificate | API calls |
| Trust service provider | servizio o API | external |  |  | Holds the signing keys of recipients on an instance of the csc transport. |  | `[{"at": "packages/ee/server-only/signing/csc/client/signatures.ts:57", "has": "signatures/signHash"}]` |  | packages/ee/server-only/signing/csc/transport.ts:109 |  | provider | remote advanced and qualified signatures (Cloud Signature Consortium API) | OAuth redirect and API calls |
| Timestamp authority | servizio o API | external |  |  | One or more timestamp servers. |  | `[{"at": "packages/signing/helpers/tsa.ts:17", "has": "HttpTimestampAuthority"}]` |  | packages/signing/helpers/tsa.ts:17 |  | provider | trusted time of a signature | RFC 3161 HTTP requests |
| Stripe | servizio o API | external |  |  | Billing of organisations. |  | `[{"at": "packages/lib/server-only/stripe/index.ts:6", "has": "new Stripe"}]` |  | packages/lib/server-only/stripe/index.ts:6 | stripe | provider | payment processor and subscriptions | API calls and webhooks |
| PostHog | servizio o API | external |  |  | Receives product events and exceptions. |  | `[{"at": "apps/remix/app/routes/_redirects+/ingest.$.tsx:6", "has": "eu.i.posthog.com"}]` |  | apps/remix/app/routes/_redirects+/ingest.$.tsx:6, packages/lib/server-only/analytics/capture-server-event.ts:28 | posthog | provider | product analytics and telemetry | browser and server libraries, through the app's own proxy |
| Plausible | servizio o API | external |  |  | Counts visits of the documentation. |  | `[{"at": "apps/docs/src/app/layout.tsx:33", "has": "PlausibleProvider"}]` |  | apps/docs/src/app/layout.tsx:33 | plausible | provider | page analytics of the documentation | browser script |
| Vertex AI | servizio o API | external |  |  | Runs the Gemini model. |  | `[{"at": "packages/lib/server-only/ai/google.ts:5", "has": "createVertex"}]` |  | packages/lib/server-only/ai/google.ts:5 | gcp.vertex | provider | language model that finds recipients and fields | API calls through the AI SDK |
| Gotenberg | servizio o API | external |  |  | Document conversion service, also in the development compose file. |  | `[{"at": "packages/lib/server-only/document-conversion/gotenberg.ts:82", "has": "fetch(convertEndpoint"}]` |  | packages/lib/server-only/document-conversion/gotenberg.ts:82, docker/development/compose.yml:37 | gotenberg | provider | conversion of DOCX into PDF | HTTP form upload |
| Browserless | servizio o API | external |  |  | Remote Chromium, used only when the browser renderer is turned on. |  | `[{"at": "packages/lib/server-only/htmltopdf/get-certificate-pdf.ts:37", "has": "connectOverCDP(browserlessUrl)"}]` |  | packages/lib/server-only/htmltopdf/get-certificate-pdf.ts:37 | browserless | provider | headless browser that prints certificate and audit log | Chrome DevTools connection |
| Plain | servizio o API | external |  |  | Support tool. |  | `[{"at": "packages/lib/plain/client.ts:4", "has": "new PlainClient"}]` |  | packages/lib/plain/client.ts:4 | plain | provider | customer support tickets | API calls |
| Documenso licence server | servizio o API | external |  |  | Answers which enterprise features a key allows. |  | `[{"at": "packages/lib/server-only/license/license-client.ts:19", "has": "license.documenso.com"}]` |  | packages/lib/server-only/license/license-client.ts:19 |  | provider | verification of the enterprise licence | one API call at start and on request |
| Zapier | servizio o API | external |  |  | Subscribes and unsubscribes hooks with an API token. |  | `[{"at": "packages/api/hono.ts:25", "has": "/zapier/subscribe"}]` |  | packages/api/hono.ts:25 | zapier | piattaforma di integrazione | automation that subscribes to document events | calls to the public API and webhooks back |
| API client | servizio o API | external |  |  | Software of a customer. |  | `[{"at": "packages/api/v1/middleware/authenticated.ts:63", "has": "getApiTokenByToken({ token })"}]` |  | packages/api/v1/middleware/authenticated.ts:63 |  | piattaforma di integrazione | program of a customer that creates and sends documents | REST calls with an API token |
| Webhook receiver | servizio o API | external |  |  | The address a team registered. |  | `[{"at": "packages/lib/server-only/webhooks/execute-webhook-call.ts:33", "has": "fetchWithTimeout(url"}]` |  | packages/lib/server-only/webhooks/execute-webhook-call.ts:33 |  | piattaforma di integrazione | endpoint of a customer that receives document events | outgoing HTTP POST with a secret header |
| Embedding site | servizio o API | external |  |  | Hosts the embedded pages. |  | `[{"at": "packages/trpc/server/embedding-router/create-embedding-presign-token.ts:17", "has": "createEmbeddingPresignTokenRoute"}]` |  | packages/trpc/server/embedding-router/create-embedding-presign-token.ts:17 |  | piattaforma di integrazione | site of a customer that shows signing or authoring in an iframe | iframe, presign token and browser messages |
| X | servizio o API | external |  |  | Opened by the share button. |  | `[{"at": "packages/lib/universal/generate-twitter-intent.ts:1", "has": "generateTwitterIntent"}]` |  | packages/lib/universal/generate-twitter-intent.ts:1 | twitter | piattaforma di integrazione | social network where a signature is shared | link with a prepared text |
| GitHub | servizio o API | external |  |  | Gives stars, forks, issues and pull requests. |  | `[{"at": "apps/openpage-api/app/github/stars/route.ts:4", "has": "api.github.com"}]` |  | apps/openpage-api/app/github/stars/route.ts:4 | github | piattaforma di integrazione | source of the repository numbers | public API calls |
| Stargrazer | servizio o API | external |  |  | A statistics service on another host. |  | `[{"at": "apps/openpage-api/app/community/total-stars/route.ts:5", "has": "stargrazer-live.onrender.com"}]` |  | apps/openpage-api/app/community/total-stars/route.ts:5 |  | piattaforma di integrazione | source of the community and customer history | public API calls |
| Github Actions | servizio o API | external |  |  | Continuous integration service. |  | `[{"at": ".github/workflows/ci.yml:1", "has": "Continuous Integration"}]` |  | .github/workflows/ci.yml | github.actions | provider | runs the workflows | workflow files |
| GitHub CodeQL | servizio o API | external |  |  | Looks for vulnerabilities. |  | `[{"at": ".github/workflows/codeql-analysis.yml:43", "has": "codeql-action/analyze"}]` |  | .github/workflows/codeql-analysis.yml:38 | github.codeql | provider | code scanning | workflow action |
| Docker Hub | servizio o API | external |  |  | Publishes documenso/documenso. |  | `[{"at": ".github/workflows/publish.yml:142", "has": "docker manifest push documenso/documenso"}]` |  | .github/workflows/publish.yml:70 | docker-hub | provider | registry of the container images | image push |
| GitHub Container Registry | servizio o API | external |  |  | Publishes ghcr.io/documenso/documenso. |  | `[{"at": ".github/workflows/publish.yml:75", "has": "ghcr.io/documenso/documenso"}]` |  | .github/workflows/publish.yml:75 |  | provider | registry of the container images | image push |
| Crowdin | servizio o API | external |  |  | Where translators work. |  | `[{"at": ".github/workflows/translations-pull.yml:38", "has": "crowdin/github-action"}]` |  | .github/workflows/translations-pull.yml:38, crowdin.yml | crowdin | piattaforma di integrazione | translation of the messages | two-way synchronisation by a workflow action |
| Render | servizio o API | external |  |  | Deploys the app with a database from the blueprint. |  | `[{"at": "render.yaml:4", "has": "documenso-app"}]` |  | render.yaml:2 | render | provider | hosting of one deployment | blueprint file |
| Railway | servizio o API | external |  |  | Deploys the container image from source. |  | `[{"at": "railway.toml:4", "has": "docker/Dockerfile"}]` |  | railway.toml:3 | railway | provider | hosting of one deployment | configuration file that names the Dockerfile |
| Inbucket | servizio o API | external |  |  | Local mail server of the compose files. |  | `[{"at": "docker/development/compose.yml:22", "has": "inbucket/inbucket"}]` |  | docker/development/compose.yml:22 | inbucket | provider | mailbox that catches e-mail in development and tests | mail protocol and web page |

## 4. Flows

### Account registration

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Sign up, Auth API, Cloudflare Turnstile, Account services, User, E-mail jobs, Verification token, E-mail delivery, SMTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign up | submission of the sign-up form |

**Effects**

| node | what |
| --- | --- |
| User | an unverified account |
| SMTP server | the confirmation e-mail |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Sign up | name, e-mail and password | usa | apps/remix/app/routes/_unauthenticated+/signup.tsx:46 | SignUp |
| 2 | Sign up | Auth API | registration form with the captcha answer | chiama | apps/remix/app/components/forms/signup.tsx:137 | authClient.emailPassword.signUp |
| 3 | Auth API | Cloudflare Turnstile | captcha token | chiama | packages/lib/server-only/captcha/verify-captcha.ts:59 | fetch(TURNSTILE_VERIFY_URL |
| 4 | Auth API | Account services | new account | chiama | packages/auth/server/routes/email-password.ts:234 | createUser({ |
| 5 | Account services | User | user row | scrive | packages/lib/server-only/user/create-user.ts:29 | prisma.user.create |
| 6 | Auth API | E-mail jobs | confirmation request | attiva | packages/auth/server/routes/email-password.ts:240 | send.signup.confirmation.email |
| 7 | E-mail jobs | Account services | address to confirm | chiama | packages/lib/jobs/definitions/emails/send-confirmation-email.handler.ts:5 | sendConfirmationToken |
| 8 | Account services | Verification token | confirmation token | scrive | packages/lib/server-only/user/send-confirmation-token.ts:37 | verificationToken.create |
| 9 | Account services | E-mail delivery | confirmation e-mail | chiama | packages/lib/server-only/auth/send-confirmation-email.ts:55 | mailer.sendMail |
| 10 | E-mail delivery | SMTP server | message | trasferisce | packages/email/mailer.ts:93 | createTransport |

### E-mail address confirmation

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Verify e-mail, Auth API, Account services, Verification token, User, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Verify e-mail | opening of the confirmation link |

**Effects**

| node | what |
| --- | --- |
| User | the address is verified |
| Session | the person is signed in |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Verify e-mail | Auth API | token of the link | chiama | apps/remix/app/routes/_unauthenticated+/verify-email.$token.tsx:43 | authClient.emailPassword.verifyEmail |
| 2 | Auth API | Account services | token | chiama | packages/auth/server/routes/email-password.ts:331 | verifyEmail({ token }) |
| 3 | Verification token | Account services | token | legge | packages/lib/server-only/user/verify-email.ts:13 | verificationToken.findFirst |
| 4 | Account services | User | verified date | scrive | packages/lib/server-only/user/verify-email.ts:68 | prisma.user.update |
| 5 | Auth API | Session | new session | scrive | packages/auth/server/lib/session/session.ts:63 | tx.session.create |

### Password sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Sender, Sign in, Auth API, Cloudflare Turnstile, User, Session, Security audit log |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign in | submission of the sign-in form |

**Effects**

| node | what |
| --- | --- |
| Session | a session and its cookie |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Sender | Sign in | e-mail, password and second factor | usa | apps/remix/app/routes/_unauthenticated+/signin.tsx:78 | SignIn |
| 2 | Sign in | Auth API | credentials, CSRF token and captcha answer | chiama | apps/remix/app/components/forms/signin.tsx:227 | authClient.emailPassword.signIn |
| 3 | Auth API | Cloudflare Turnstile | captcha token | chiama | packages/lib/server-only/captcha/verify-captcha.ts:59 | fetch(TURNSTILE_VERIFY_URL |
| 4 | User | Auth API | account and password hash | legge | packages/auth/server/routes/email-password.ts:108 | prisma.user.findFirst |
| 5 | Auth API | Session | new session | scrive | packages/auth/server/lib/utils/authorizer.ts:27 | createSession |
| 6 | Auth API | Security audit log | sign-in event | scrive | packages/auth/server/lib/session/session.ts:67 | userSecurityAuditLog.create |

### Sign-in with an external account

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Sign in, Auth API, Google OAuth, Microsoft OAuth, OpenID Connect provider, Linked account, User, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign in | provider button |
| rotta | Auth API | GET /api/auth/callback/* |

**Effects**

| node | what |
| --- | --- |
| Session | a session of the linked or new user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Sign in | Auth API | chosen provider | chiama | apps/remix/app/components/forms/signin.tsx:284 | authClient.google.signIn |
| 2 | Auth API | Google OAuth | authorization request | chiama | packages/auth/server/routes/oauth.ts:18 | /authorize/google |
| 3 | Auth API | Microsoft OAuth | authorization request | chiama | packages/auth/server/routes/oauth.ts:31 | /authorize/microsoft |
| 4 | Auth API | OpenID Connect provider | authorization request | chiama | packages/auth/server/routes/oauth.ts:44 | /authorize/oidc |
| 5 | Google OAuth | Auth API | authorization code | chiama | packages/auth/server/routes/callback.ts:47 | /google |
| 6 | Microsoft OAuth | Auth API | authorization code | chiama | packages/auth/server/routes/callback.ts:52 | /microsoft |
| 7 | OpenID Connect provider | Auth API | authorization code | chiama | packages/auth/server/routes/callback.ts:17 | /oidc |
| 8 | Auth API | Linked account | provider identity | scrive | packages/auth/server/lib/utils/handle-oauth-callback-url.ts:188 | tx.account.create |
| 9 | Auth API | User | new user | scrive | packages/auth/server/lib/utils/handle-oauth-callback-url.ts:180 | tx.user.create |
| 10 | Auth API | Session | new session | scrive | packages/auth/server/lib/utils/handle-oauth-callback-url.ts:209 | onAuthorize |

### Organisation single sign-on

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Organisation sign in, Auth API, OpenID Connect provider, User, Verification token, Sender domain services, E-mail delivery, Enterprise procedures, Linked account, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Organisation sign in | sign-in button of the portal |

**Effects**

| node | what |
| --- | --- |
| Linked account | the organisation identity is linked |
| Session | a session, when the account is already linked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Organisation sign in | Auth API | organisation | chiama | apps/remix/app/routes/_unauthenticated+/o.$orgUrl.signin.tsx:112 | authClient.oidc.org.signIn |
| 2 | Auth API | OpenID Connect provider | authorization request | chiama | packages/auth/server/routes/oauth.ts:56 | /authorize/oidc/org/:orgUrl |
| 3 | OpenID Connect provider | Auth API | authorization code | chiama | packages/auth/server/routes/callback.ts:22 | /oidc/org/:orgUrl |
| 4 | Auth API | Session | session of a linked user | scrive | packages/auth/server/lib/utils/handle-oauth-organisation-callback-url.ts:63 | onAuthorize |
| 5 | Auth API | User | user to link | scrive | packages/auth/server/lib/utils/handle-oauth-organisation-callback-url.ts:91 | prisma.user.create |
| 6 | Auth API | Sender domain services | link to confirm | chiama | packages/auth/server/lib/utils/handle-oauth-organisation-callback-url.ts:107 | sendOrganisationAccountLinkConfirmationEmail |
| 7 | Sender domain services | Verification token | link token | scrive | packages/ee/server-only/lib/send-organisation-account-link-confirmation-email.ts:63 | verificationToken.create |
| 8 | Sender domain services | E-mail delivery | link confirmation e-mail | chiama | packages/ee/server-only/lib/send-organisation-account-link-confirmation-email.ts:115 | mailer.sendMail |
| 9 | Organisation sign in | Enterprise procedures | confirmation | chiama | apps/remix/app/routes/_unauthenticated+/organisation.sso.confirmation.$token.tsx:141 | authenticationPortal.linkAccount |
| 10 | Enterprise procedures | Sender domain services | link token | chiama | packages/trpc/server/enterprise-router/link-organisation-account.ts:27 | linkOrganisationAccount |
| 11 | Sender domain services | Linked account | organisation identity | scrive | packages/ee/server-only/lib/link-organisation-account.ts:101 | tx.account.create |

### Passkey sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Sign in, Account procedures, Auth API, Verification token, Passkey, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign in | passkey button |

**Effects**

| node | what |
| --- | --- |
| Session | a session |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Sign in | Account procedures | request of a challenge | chiama | apps/remix/app/components/forms/signin.tsx:120 | passkey.createSigninOptions |
| 2 | Sign in | Auth API | signed challenge | chiama | apps/remix/app/components/forms/signin.tsx:174 | authClient.passkey.signIn |
| 3 | Verification token | Auth API | challenge | legge | packages/auth/server/routes/passkey.ts:55 | anonymousVerificationToken |
| 4 | Passkey | Auth API | credential | legge | packages/auth/server/routes/passkey.ts:71 | prisma.passkey.findFirst |
| 5 | Auth API | Session | new session | scrive | packages/auth/server/routes/passkey.ts:137 | onAuthorize |

### Password recovery

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Password reset, Auth API, Account services, Verification token, E-mail delivery, User, E-mail jobs, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Password reset | forgot password form |

**Effects**

| node | what |
| --- | --- |
| User | a new password |
| Session | the older sessions end |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Password reset | Auth API | e-mail address | chiama | apps/remix/app/components/forms/forgot-password.tsx:42 | authClient.emailPassword.forgotPassword |
| 2 | Auth API | Account services | e-mail address | chiama | packages/auth/server/routes/email-password.ts:403 | forgotPassword({ |
| 3 | Account services | E-mail delivery | reset e-mail | chiama | packages/lib/server-only/auth/send-forgot-password.ts:54 | mailer.sendMail |
| 4 | Password reset | Auth API | token and new password | chiama | apps/remix/app/components/forms/reset-password.tsx:53 | authClient.emailPassword.resetPassword |
| 5 | Auth API | Account services | token and new password | chiama | packages/auth/server/routes/email-password.ts:445 | resetPassword({ |
| 6 | Verification token | Account services | reset token | legge | packages/lib/server-only/user/reset-password.ts:21 | passwordResetToken.findFirst |
| 7 | Account services | User | new password hash | scrive | packages/lib/server-only/user/reset-password.ts:56 | tx.user.update |
| 8 | Account services | E-mail jobs | notice of the change | attiva | packages/lib/server-only/user/reset-password.ts:82 | send.password.reset.success.email |
| 9 | Auth API | Session | ended sessions | scrive | packages/auth/server/lib/session/session.ts:152 | tx.session.deleteMany |

### Two-factor activation

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Account security, Auth API, Account services, User, Security audit log |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Account security | enable two-factor authentication |

**Effects**

| node | what |
| --- | --- |
| User | two-factor authentication is on |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account security | Auth API | request of a secret | chiama | apps/remix/app/components/forms/2fa/enable-authenticator-app-dialog.tsx:67 | authClient.twoFactor.setup |
| 2 | Account security | Auth API | code of the authenticator | chiama | apps/remix/app/components/forms/2fa/enable-authenticator-app-dialog.tsx:86 | authClient.twoFactor.enable |
| 3 | Auth API | Account services | code | chiama | packages/auth/server/routes/two-factor.ts:63 | enableTwoFactorAuthentication({ |
| 4 | Account services | User | encrypted secret and backup codes | scrive | packages/lib/server-only/2fa/setup-2fa.ts:34 | prisma.user.update |
| 5 | Account services | User | enabled state | scrive | packages/lib/server-only/2fa/enable-2fa.ts:37 | tx.user.update |
| 6 | Account services | Security audit log | activation event | scrive | packages/lib/server-only/2fa/enable-2fa.ts:52 | userSecurityAuditLog.create |

### Passkey registration

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Account security, Account procedures, Account services, Passkey, Security audit log |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Account security | add passkey |

**Effects**

| node | what |
| --- | --- |
| Passkey | a new passkey |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account security | Account procedures | credential of the authenticator | chiama | apps/remix/app/components/dialogs/passkey-create-dialog.tsx:59 | auth.passkey.create |
| 2 | Account procedures | Account services | credential | chiama | packages/trpc/server/auth-router/create-passkey.ts:14 | createPasskey({ |
| 3 | Account services | Passkey | passkey row | scrive | packages/lib/server-only/auth/create-passkey.ts:89 | tx.passkey.create |
| 4 | Account services | Security audit log | creation event | scrive | packages/lib/server-only/auth/create-passkey.ts:102 | userSecurityAuditLog.create |

### Session sign-out

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Account security, Auth API, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Account security | revoke a session |

**Effects**

| node | what |
| --- | --- |
| Session | the session is gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account security | Auth API | session to end | chiama | apps/remix/app/routes/_authenticated+/settings+/security.sessions.tsx:191 | authClient.signOutSession |
| 2 | Auth API | Session | ended session | scrive | packages/auth/server/lib/session/session.ts:152 | tx.session.deleteMany |

### Account deletion

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Account settings, Account procedures, Account services, Envelope, User, Organisation jobs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Account settings | delete account |

**Effects**

| node | what |
| --- | --- |
| User | the account is gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account settings | Account procedures | request to delete | chiama | apps/remix/app/components/dialogs/account-delete-dialog.tsx:37 | profile.deleteAccount |
| 2 | Account procedures | Account services | user | chiama | packages/trpc/server/profile-router/router.ts:45 | deleteUser({ |
| 3 | Account services | Envelope | envelopes handed to the service account | scrive | packages/lib/server-only/user/delete-user.ts:81 | prisma.envelope.updateMany |
| 4 | Account services | User | deleted user | scrive | packages/lib/server-only/user/delete-user.ts:93 | prisma.user.delete |
| 5 | Account services | Organisation jobs | organisations whose seats changed | attiva | packages/lib/server-only/user/delete-user.ts:104 | internal.sync-organisation-seats |

### Profile picture change

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Account settings, Account procedures, Account services, Avatar image, Image endpoints |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Account settings | upload of an avatar |

**Effects**

| node | what |
| --- | --- |
| Image endpoints | the new picture is served |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account settings | Account procedures | image | chiama | apps/remix/app/components/forms/avatar-image.tsx:47 | profile.setProfileImage |
| 2 | Account procedures | Account services | image | chiama | packages/trpc/server/profile-router/router.ts:78 | setAvatarImage |
| 3 | Account services | Avatar image | image bytes | scrive | packages/lib/server-only/profile/set-avatar-image.ts:99 | avatarImage.create |
| 4 | Avatar image | Image endpoints | image bytes | legge | packages/lib/server-only/profile/get-avatar-image.ts:10 | avatarImage.findFirst |

### Document upload

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Sender, Documents, Envelope procedures, Plan limits, Document conversion, Gotenberg, File storage, Document data, Envelope services, Envelope, Recipient record, Document audit log, Webhook dispatch |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Documents | upload button or drop of files |

**Effects**

| node | what |
| --- | --- |
| Envelope | a draft document |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Sender | Documents | PDF or DOCX files | usa | apps/remix/app/routes/_authenticated+/t.$teamUrl+/documents._index.tsx:51 | DocumentsPage |
| 2 | Documents | Envelope procedures | files and settings | chiama | apps/remix/app/components/general/envelope/envelope-upload-button.tsx:51 | envelope.create |
| 3 | Envelope procedures | Plan limits | team and user | chiama | packages/trpc/server/envelope-router/create-envelope.ts:102 | getServerLimits |
| 4 | Envelope procedures | Document conversion | uploaded file | chiama | packages/trpc/server/envelope-router/create-envelope.ts:135 | convertToPdf(file |
| 5 | Document conversion | Gotenberg | DOCX file | chiama | packages/lib/server-only/document-conversion/gotenberg.ts:82 | fetch(convertEndpoint |
| 6 | Envelope procedures | File storage | normalised PDF | chiama | packages/trpc/server/envelope-router/create-envelope.ts:152 | putPdfFileServerSide |
| 7 | File storage | Document data | bytes or object key | scrive | packages/lib/universal/upload/put-file.server.ts:43 | createDocumentData |
| 8 | Envelope procedures | Envelope services | envelope to create | chiama | packages/trpc/server/envelope-router/create-envelope.ts:224 | createEnvelope({ |
| 9 | Envelope services | Envelope | draft envelope | scrive | packages/lib/server-only/envelope/create-envelope.ts:402 | tx.envelope.create |
| 10 | Envelope services | Recipient record | recipients | scrive | packages/lib/server-only/envelope/create-envelope.ts:491 | tx.recipient.create |
| 11 | Envelope services | Document audit log | creation event | scrive | packages/lib/server-only/envelope/create-envelope.ts:673 | documentAuditLog.create |
| 12 | Envelope services | Webhook dispatch | created event | chiama | packages/lib/server-only/envelope/create-envelope.ts:768 | triggerWebhook |

### Envelope editing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Envelope editor, Envelope procedures, Envelope services, Recipient record, Field, Envelope, Document audit log |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Envelope editor | any change in the editor, saved by itself |

**Effects**

| node | what |
| --- | --- |
| Envelope | the saved draft |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Envelope editor | Envelope procedures | recipients | chiama | packages/lib/client-only/providers/envelope-editor-provider.tsx:274 | envelope.recipient.set |
| 2 | Envelope editor | Envelope procedures | fields | chiama | packages/lib/client-only/providers/envelope-editor-provider.tsx:275 | envelope.field.set |
| 3 | Envelope editor | Envelope procedures | added texts, images and shapes | chiama | packages/lib/client-only/providers/envelope-editor-provider.tsx:276 | envelope.content.set |
| 4 | Envelope editor | Envelope procedures | title and settings | chiama | packages/lib/client-only/providers/envelope-editor-provider.tsx:277 | envelope.update |
| 5 | Envelope procedures | Envelope services | recipients | chiama | packages/trpc/server/envelope-router/set-envelope-recipients.ts:27 | setDocumentRecipients({ |
| 6 | Envelope procedures | Envelope services | fields | chiama | packages/trpc/server/envelope-router/set-envelope-fields.ts:25 | setFieldsForDocument({ |
| 7 | Envelope procedures | Envelope services | title and settings | chiama | packages/trpc/server/envelope-router/update-envelope.ts:26 | updateEnvelope({ |
| 8 | Envelope services | Recipient record | recipients | scrive | packages/lib/server-only/recipient/set-document-recipients.ts:166 | tx.recipient.upsert |
| 9 | Envelope services | Field | fields | scrive | packages/lib/server-only/field/set-fields-for-document.ts:200 | tx.field.upsert |
| 10 | Envelope procedures | Envelope services | added contents | chiama | packages/trpc/server/envelope-router/set-envelope-contents.ts:20 | setEnvelopeContents({ |
| 11 | Envelope services | Envelope | settings | scrive | packages/lib/server-only/envelope/update-envelope.ts:321 | tx.envelope.update |
| 12 | Envelope services | Document audit log | changes | scrive | packages/lib/server-only/field/set-fields-for-document.ts:259 | documentAuditLog.create |

### Field and recipient detection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Envelope editor, AI detection API, Vertex AI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Envelope editor | detect with AI |

**Effects**

| node | what |
| --- | --- |
| Envelope editor | proposed fields and recipients |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Envelope editor | AI detection API | envelope and context | chiama | apps/remix/server/api/ai/detect-fields.client.ts:73 | /api/ai/detect-fields |
| 2 | Envelope editor | AI detection API | envelope | chiama | apps/remix/server/api/ai/detect-recipients.client.ts:74 | /api/ai/detect-recipients |
| 3 | AI detection API | Vertex AI | page images and prompt | chiama | packages/lib/server-only/ai/envelope/detect-fields/index.ts:274 | generateObject |
| 4 | AI detection API | Vertex AI | page images and prompt | chiama | packages/lib/server-only/ai/envelope/detect-recipients/index.ts:197 | generateObject |

### Document sending

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Envelope editor, Envelope procedures, Envelope services, File storage, Field, Recipient record, Envelope, Document audit log, E-mail jobs, Webhook dispatch, E-mail delivery, SMTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Envelope editor | send document |

**Effects**

| node | what |
| --- | --- |
| SMTP server | the signing request e-mail |
| Envelope | a pending document |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Envelope editor | Envelope procedures | envelope to send with subject and message | chiama | apps/remix/app/components/dialogs/envelope-distribute-dialog.tsx:81 | envelope.distribute |
| 2 | Envelope procedures | Envelope services | envelope | chiama | packages/trpc/server/envelope-router/distribute-envelope.ts:48 | sendDocument({ |
| 3 | Envelope services | File storage | PDF with the added contents | chiama | packages/lib/server-only/document/send-document.ts:478 | putNormalizedPdfFileServerSide |
| 4 | Envelope services | Field | automatic values | scrive | packages/lib/server-only/document/send-document.ts:359 | tx.field.update |
| 5 | Envelope services | Recipient record | expiry date | scrive | packages/lib/server-only/document/send-document.ts:392 | tx.recipient.updateMany |
| 6 | Envelope services | Envelope | pending status | scrive | packages/lib/server-only/document/send-document.ts:409 | tx.envelope.update |
| 7 | Envelope services | E-mail jobs | recipient to invite | attiva | packages/lib/server-only/document/send-document.ts:438 | send.signing.requested.email |
| 8 | Envelope services | Webhook dispatch | sent event | chiama | packages/lib/server-only/document/send-document.ts:450 | triggerWebhook |
| 9 | E-mail jobs | E-mail delivery | signing request | chiama | packages/lib/jobs/definitions/emails/send-signing-email.handler.ts:228 | emailTransport.sendMail |
| 10 | E-mail delivery | SMTP server | message with the signing link | trasferisce | packages/email/mailer.ts:93 | createTransport |
| 11 | E-mail jobs | Recipient record | sent state | scrive | packages/lib/jobs/definitions/emails/send-signing-email.handler.ts:250 | prisma.recipient.update |
| 12 | E-mail jobs | Document audit log | e-mail event | scrive | packages/lib/jobs/definitions/emails/send-signing-email.handler.ts:269 | documentAuditLog.create |

### Document resending

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Document, Envelope procedures, Envelope services, E-mail delivery, Document audit log |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Document | resend |

**Effects**

| node | what |
| --- | --- |
| E-mail delivery | a new e-mail to the chosen recipients |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Document | Envelope procedures | recipients to remind | chiama | apps/remix/app/components/dialogs/envelope-redistribute-dialog.tsx:59 | envelope.redistribute |
| 2 | Envelope procedures | Envelope services | recipients to remind | chiama | packages/trpc/server/envelope-router/redistribute-envelope.ts:26 | resendDocument({ |
| 3 | Envelope services | E-mail delivery | signing request | chiama | packages/lib/server-only/document/resend-document.ts:291 | emailTransport.sendMail |
| 4 | Envelope services | Document audit log | e-mail event | scrive | packages/lib/server-only/document/resend-document.ts:322 | documentAuditLog.create |

### Document viewing by a recipient

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Recipient, Signing page, Envelope services, Recipient record, Document audit log, Webhook dispatch |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Signing page | opening of the signing link |

**Effects**

| node | what |
| --- | --- |
| Signing page | the document and the recipient's fields |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Recipient | Signing page | token of the link | usa | apps/remix/app/routes/_recipient+/sign.$token+/_index.tsx:332 | export async function loader |
| 2 | Signing page | Envelope services | token | chiama | apps/remix/app/routes/_recipient+/sign.$token+/_index.tsx:268 | viewedDocument({ |
| 3 | Envelope services | Recipient record | opened state | scrive | packages/lib/server-only/document/viewed-document.ts:56 | tx.recipient.update |
| 4 | Envelope services | Document audit log | opened event | scrive | packages/lib/server-only/document/viewed-document.ts:69 | documentAuditLog.create |
| 5 | Envelope services | Webhook dispatch | opened event | chiama | packages/lib/server-only/document/viewed-document.ts:102 | triggerWebhook |

### Field signing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signing page, Envelope procedures, Recipient and field procedures, Envelope services, Field, Document audit log |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Signing page | a field is filled or signed |

**Effects**

| node | what |
| --- | --- |
| Field | the inserted value |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signing page | Envelope procedures | value or signature of a field | chiama | apps/remix/app/components/general/document-signing/envelope-signing-provider.tsx:143 | envelope.field.sign |
| 2 | Envelope procedures | Field | value and signature | scrive | packages/trpc/server/envelope-router/sign-envelope-field.ts:202 | tx.field.update |
| 3 | Signing page | Recipient and field procedures | value or signature of a field of the older format | chiama | apps/remix/app/components/general/document-signing/document-signing-signature-field.tsx:70 | field.signFieldWithToken |
| 4 | Recipient and field procedures | Envelope services | value or signature | chiama | packages/trpc/server/field-router/router.ts:626 | signFieldWithToken({ |
| 5 | Envelope services | Field | value and signature | scrive | packages/lib/server-only/field/sign-field-with-token.ts:252 | tx.signature.upsert |
| 6 | Envelope services | Document audit log | field event | scrive | packages/lib/server-only/field/sign-field-with-token.ts:274 | documentAuditLog.create |

### Recipient completion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signing page, Recipient and field procedures, Envelope services, Recipient record, Document audit log, E-mail jobs, Document sealing job, Webhook dispatch, Signing outcome, Envelope procedures |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Signing page | complete |

**Effects**

| node | what |
| --- | --- |
| Recipient record | the recipient has signed |
| Document sealing job | the sealing starts after the last recipient |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signing page | Recipient and field procedures | completion by the recipient | chiama | apps/remix/app/components/general/envelope-signing/envelope-signing-complete-dialog.tsx:54 | completeDocumentWithToken |
| 2 | Recipient and field procedures | Envelope services | token | chiama | packages/trpc/server/recipient-router/router.ts:636 | completeDocumentWithToken({ |
| 3 | Envelope services | Recipient record | signed state | scrive | packages/lib/server-only/document/complete-document-with-token.ts:325 | tx.recipient.updateMany |
| 4 | Envelope services | Document audit log | completion event | scrive | packages/lib/server-only/document/complete-document-with-token.ts:387 | documentAuditLog.create |
| 5 | Envelope services | E-mail jobs | signed notice, pending notice and next recipient | attiva | packages/lib/server-only/document/complete-document-with-token.ts:543 | send.signing.requested.email |
| 6 | Envelope services | Document sealing job | document that everyone signed | attiva | packages/lib/server-only/document/complete-document-with-token.ts:570 | internal.seal-document |
| 7 | Envelope services | Webhook dispatch | signed event | chiama | packages/lib/server-only/document/complete-document-with-token.ts:589 | triggerWebhook |
| 8 | Signing outcome | Envelope procedures | signing state | chiama | apps/remix/app/routes/_recipient+/sign.$token+/complete.tsx:125 | envelope.signingStatus |

### Document sealing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Document sealing job, Envelope, File storage, PDF sealing, Signing certificate file, Cloud KMS, Cloud Secret Manager, Timestamp authority, Print pages, Browserless, Document audit log, Webhook dispatch, E-mail jobs, AWS S3, Azure Blob Storage, Document data |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Document sealing job | internal.seal-document |

**Effects**

| node | what |
| --- | --- |
| Document data | the sealed PDF |
| Envelope | completed or rejected |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Envelope | Document sealing job | document with recipients, fields and files | legge | packages/lib/jobs/definitions/internal/seal-document.handler.ts:43 | envelope.findFirstOrThrow |
| 2 | Document sealing job | File storage | current PDF | legge | packages/lib/jobs/definitions/internal/seal-document.handler.ts:201 | getFileServerSide |
| 3 | Document sealing job | PDF sealing | certificate and audit log pages | chiama | packages/lib/jobs/definitions/internal/seal-document.handler.ts:269 | generateCertificatePdf |
| 4 | PDF sealing | Browserless | page to print, when the browser renderer is on | chiama | packages/lib/server-only/htmltopdf/get-certificate-pdf.ts:37 | connectOverCDP |
| 5 | Browserless | Print pages | encrypted document id | chiama | packages/lib/server-only/htmltopdf/get-certificate-pdf.ts:65 | USE_INTERNAL_URL_BROWSERLESS |
| 6 | Document sealing job | PDF sealing | PDF to sign | chiama | packages/lib/jobs/definitions/internal/seal-document.handler.ts:463 | signPdf({ |
| 7 | Signing certificate file | PDF sealing | certificate and key | legge | packages/signing/transports/local.ts:15 | readFileSync(localFilePath) |
| 8 | PDF sealing | Cloud KMS | digest to sign | chiama | packages/signing/transports/google-cloud.ts:72 | GoogleKmsSigner.create |
| 9 | Cloud Secret Manager | PDF sealing | name of the certificate | legge | packages/signing/transports/google-cloud.ts:34 | getCertificateFromSecretManager |
| 10 | PDF sealing | Timestamp authority | digest to stamp | chiama | packages/signing/helpers/tsa.ts:17 | HttpTimestampAuthority |
| 11 | Document sealing job | File storage | sealed PDF | scrive | packages/lib/jobs/definitions/internal/seal-document.handler.ts:470 | putPdfFileServerSide |
| 12 | File storage | Document data | bytes or object key | scrive | packages/lib/universal/upload/put-file.server.ts:43 | createDocumentData |
| 13 | File storage | AWS S3 | sealed PDF | scrive | packages/lib/universal/upload/providers/s3-provider.ts:109 | PutObjectCommand |
| 14 | File storage | Azure Blob Storage | sealed PDF | scrive | packages/lib/universal/upload/providers/azure-blob-provider.ts:89 | uploadData |
| 15 | Document sealing job | Envelope | completed or rejected status | scrive | packages/lib/jobs/definitions/internal/seal-document.handler.ts:313 | tx.envelope.update |
| 16 | Document sealing job | Document audit log | completion event | scrive | packages/lib/jobs/definitions/internal/seal-document.handler.ts:323 | documentAuditLog.create |
| 17 | Document sealing job | Webhook dispatch | completed or rejected event | chiama | packages/lib/jobs/definitions/internal/seal-document.handler.ts:345 | triggerWebhook |
| 18 | Document sealing job | E-mail jobs | completed document | attiva | packages/lib/jobs/definitions/internal/seal-document.handler.ts:360 | send.document.completed.emails |

### Completed document e-mail

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | E-mail jobs, Envelope, File storage, E-mail delivery, SMTP server, Resend, MailChannels, Document audit log |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | E-mail jobs | send.document.completed.emails |

**Effects**

| node | what |
| --- | --- |
| SMTP server | the sealed document reaches owner and recipients |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Envelope | E-mail jobs | completed document | legge | packages/lib/jobs/definitions/emails/send-document-completed-emails.handler.ts:26 | prisma.envelope.findUnique |
| 2 | E-mail jobs | File storage | sealed PDF | legge | packages/lib/jobs/definitions/emails/send-document-completed-emails.handler.ts:88 | getFileServerSide |
| 3 | E-mail jobs | E-mail delivery | e-mail with the sealed PDF | chiama | packages/lib/jobs/definitions/emails/send-document-completed-emails.handler.ts:238 | emailTransport.sendMail |
| 4 | E-mail delivery | SMTP server | message | trasferisce | packages/email/mailer.ts:93 | createTransport |
| 5 | E-mail delivery | Resend | message | trasferisce | packages/email/mailer.ts:70 | createTransport |
| 6 | E-mail delivery | MailChannels | message | trasferisce | packages/email/transports/mailchannels.ts:72 | fetch(this._options.endpoint |
| 7 | E-mail jobs | Document audit log | e-mail event | scrive | packages/lib/jobs/definitions/emails/send-document-completed-emails.handler.ts:256 | documentAuditLog.create |

### Document rejection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signing page, Recipient and field procedures, Envelope services, Recipient record, Document audit log, Document sealing job, E-mail jobs, E-mail delivery |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Signing page | reject document |

**Effects**

| node | what |
| --- | --- |
| Recipient record | rejected |
| E-mail delivery | owner and recipients are told |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signing page | Recipient and field procedures | reason | chiama | apps/remix/app/components/general/document-signing/document-signing-reject-dialog.tsx:50 | rejectDocumentWithToken |
| 2 | Recipient and field procedures | Envelope services | token and reason | chiama | packages/trpc/server/recipient-router/router.ts:688 | rejectDocumentWithToken({ |
| 3 | Envelope services | Recipient record | rejected state | scrive | packages/lib/server-only/document/reject-document-with-token.ts:67 | prisma.recipient.update |
| 4 | Envelope services | Document audit log | rejection event | scrive | packages/lib/server-only/document/reject-document-with-token.ts:77 | documentAuditLog.create |
| 5 | Envelope services | Document sealing job | rejected document | attiva | packages/lib/server-only/document/reject-document-with-token.ts:101 | internal.seal-document |
| 6 | Envelope services | E-mail jobs | rejection notice | attiva | packages/lib/server-only/document/reject-document-with-token.ts:110 | send.signing.rejected.emails |
| 7 | E-mail jobs | E-mail delivery | rejection e-mails | chiama | packages/lib/jobs/definitions/emails/send-rejection-emails.handler.ts:100 | emailTransport.sendMail |

### Remote qualified signing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signing page, Remote signing API, Trust service provider, Remote signing session, Recipient and field procedures, Enterprise procedures, File storage, Recipient record, Document audit log, Document sealing job |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Signing page | opening and completion of a document of AES or QES level |

**Effects**

| node | what |
| --- | --- |
| File storage | a PDF with the recipient's own signature |
| Recipient record | signed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signing page | Remote signing API | recipient token | chiama | apps/remix/app/routes/_recipient+/sign.$token+/_index.tsx:322 | /api/csc/oauth/authorize?scope=service |
| 2 | Remote signing API | Trust service provider | service authorization request | chiama | packages/ee/server-only/signing/csc/hono/oauth-authorize.ts:158 | c.redirect(authorizeUrl |
| 3 | Trust service provider | Remote signing API | authorization code | chiama | packages/ee/server-only/signing/csc/hono/oauth-callback.ts:224 | exchangeCscAuthorizationCode |
| 4 | Trust service provider | Remote signing API | request of the credential | legge | packages/ee/server-only/signing/csc/hono/oauth-callback.ts:241 | cscCredentialsInfo |
| 5 | Remote signing API | Remote signing session | credential | scrive | packages/ee/server-only/signing/csc/credential.ts:82 | cscCredential.upsert |
| 6 | Signing page | Recipient and field procedures | completion by the recipient | chiama | apps/remix/app/components/general/envelope-signing/envelope-signing-complete-dialog.tsx:54 | completeDocumentWithToken |
| 7 | Recipient and field procedures | Remote signing API | recipient token | chiama | packages/trpc/server/recipient-router/router.ts:630 | prepareCscRecipientSigning |
| 8 | Remote signing API | Remote signing session | prepared hashes | scrive | packages/ee/server-only/signing/csc/sign-session.ts:52 | cscSession.upsert |
| 9 | Signing page | Enterprise procedures | session to sign | chiama | apps/remix/app/components/general/document-signing/csc-recipient-signing-in-progress-page.tsx:24 | enterprise.csc.signEnvelope |
| 10 | Enterprise procedures | Remote signing API | session | chiama | packages/trpc/server/enterprise-router/csc-sign-envelope.ts:24 | executeTspSign({ |
| 11 | Remote signing API | Trust service provider | hashes to sign | chiama | packages/ee/server-only/signing/csc/execute-tsp-sign.ts:286 | cscSignHash |
| 12 | Remote signing API | File storage | signed PDF | scrive | packages/ee/server-only/signing/csc/execute-tsp-sign.ts:346 | putPdfFileServerSide |
| 13 | Remote signing API | Recipient record | signed state | scrive | packages/ee/server-only/signing/csc/execute-tsp-sign.ts:381 | tx.recipient.update |
| 14 | Remote signing API | Document audit log | signing events | scrive | packages/ee/server-only/signing/csc/execute-tsp-sign.ts:394 | documentAuditLog.create |
| 15 | Remote signing API | Document sealing job | document that everyone signed | attiva | packages/ee/server-only/signing/csc/execute-tsp-sign.ts:521 | internal.seal-document |

### Second-factor code for a document

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Signing page, Document procedures, Account services, E-mail delivery, Document audit log |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Signing page | send the code by e-mail |

**Effects**

| node | what |
| --- | --- |
| E-mail delivery | a code by e-mail |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signing page | Document procedures | request of a code | chiama | apps/remix/app/components/general/document-signing/access-auth-2fa-form.tsx:54 | accessAuth.request2FAEmail |
| 2 | Document procedures | Account services | recipient token | chiama | packages/trpc/server/document-router/access-auth-request-2fa-email.ts:83 | send2FATokenEmail({ |
| 3 | Account services | E-mail delivery | one-time code | chiama | packages/lib/server-only/2fa/email/send-2fa-token-email.ts:110 | emailTransport.sendMail |
| 4 | Account services | Document audit log | code event | scrive | packages/lib/server-only/2fa/email/send-2fa-token-email.ts:122 | documentAuditLog.create |

### Document download

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Document, File API, Envelope, File storage, AWS S3, AWS CloudFront |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Document | download |

**Effects**

| node | what |
| --- | --- |
| Document | the PDF is saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Document | File API | file and version | chiama | packages/lib/client-only/download-pdf.ts:47 | fetch(downloadUrl) |
| 2 | Envelope | File API | envelope and access | legge | apps/remix/server/api/files/files.ts:155 | prisma.envelope.findFirst |
| 3 | File storage | File API | file | legge | apps/remix/server/api/files/files.helpers.ts:120 | getFileServerSide |
| 4 | AWS S3 | File storage | object | legge | packages/lib/universal/upload/providers/s3-provider.ts:92 | GetObjectCommand |
| 5 | AWS CloudFront | File storage | signed address of the object | legge | packages/lib/universal/upload/providers/s3-provider.ts:78 | getCloudfrontSignedUrl |

### Certificate and audit log download

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Document, Document procedures, PDF sealing |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Document | download certificate or audit log |

**Effects**

| node | what |
| --- | --- |
| Document | the PDF of the certificate or the log |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Document | Document procedures | document | chiama | apps/remix/app/components/general/document/document-certificate-download-button.tsx:28 | document.downloadCertificate |
| 2 | Document procedures | PDF sealing | document data | chiama | packages/trpc/server/document-router/download-document-certificate.ts:69 | generateCertificatePdf |
| 3 | Document | Document procedures | document | chiama | apps/remix/app/components/general/document/document-audit-log-download-button.tsx:21 | document.auditLog.download |

### Document cancellation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Document, Envelope procedures, Envelope services, Envelope, E-mail jobs, Webhook dispatch |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Document | cancel document |

**Effects**

| node | what |
| --- | --- |
| Envelope | cancelled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Document | Envelope procedures | document and reason | chiama | apps/remix/app/components/dialogs/envelope-cancel-dialog.tsx:35 | envelope.cancel |
| 2 | Envelope procedures | Envelope services | document | chiama | packages/trpc/server/envelope-router/cancel-envelope.ts:25 | cancelDocument({ |
| 3 | Envelope services | Envelope | cancelled status | scrive | packages/lib/server-only/document/cancel-document.ts:78 | tx.envelope.update |
| 4 | Envelope services | E-mail jobs | cancellation notice | attiva | packages/lib/server-only/document/cancel-document.ts:106 | send.document.cancelled.emails |
| 5 | Envelope services | Webhook dispatch | cancelled event | chiama | packages/lib/server-only/document/cancel-document.ts:115 | triggerWebhook |

### Document deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Documents, Envelope procedures, Envelope services, Envelope, Document audit log, E-mail jobs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Documents | delete |

**Effects**

| node | what |
| --- | --- |
| Envelope | deleted, or kept and hidden when completed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Documents | Envelope procedures | document | chiama | apps/remix/app/components/dialogs/envelope-delete-dialog.tsx:54 | envelope.delete |
| 2 | Envelope procedures | Envelope services | document | chiama | packages/trpc/server/envelope-router/delete-envelope.ts:47 | deleteDocument({ |
| 3 | Envelope services | Envelope | deleted or hidden envelope | scrive | packages/lib/server-only/document/delete-document.ts:185 | tx.envelope.delete |
| 4 | Envelope services | Document audit log | deletion event | scrive | packages/lib/server-only/document/delete-document.ts:174 | documentAuditLog.create |
| 5 | Envelope services | E-mail jobs | deletion notice | attiva | packages/lib/server-only/document/delete-document.ts:220 | send.document.deleted.emails |

### Document list

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Documents, Document procedures, Envelope services, Envelope |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Documents | opening of the list or change of a filter |

**Effects**

| node | what |
| --- | --- |
| Documents | documents and counts by status |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Documents | Document procedures | filters and page | chiama | apps/remix/app/routes/_authenticated+/t.$teamUrl+/documents._index.tsx:95 | document.findDocumentsInternal |
| 2 | Document procedures | Envelope services | filters | chiama | packages/trpc/server/document-router/find-documents-internal.ts:41 | findDocuments({ |
| 3 | Document procedures | Envelope services | filters | chiama | packages/trpc/server/document-router/find-documents-internal.ts:33 | getStats({ |
| 4 | Envelope | Envelope services | matching documents | legge | packages/lib/server-only/document/find-documents.ts:151 | selectFrom('Envelope') |

### Inbox reading

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Personal inbox, Document procedures, Envelope |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Personal inbox | opening of the inbox |

**Effects**

| node | what |
| --- | --- |
| Personal inbox | the documents to sign |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Personal inbox | Document procedures | filters | chiama | apps/remix/app/components/tables/inbox-table.tsx:47 | document.inbox.find |
| 2 | Envelope | Document procedures | documents sent to the person | legge | packages/trpc/server/document-router/find-inbox.ts:90 | prisma.envelope.findMany |

### Document and template search

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Command menu, Document procedures, Template procedures, Envelope services, Envelope |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Command menu | typed words |

**Effects**

| node | what |
| --- | --- |
| Command menu | matching documents and templates |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Command menu | Document procedures | words | chiama | apps/remix/app/components/general/app-command-menu.tsx:104 | document.search |
| 2 | Command menu | Template procedures | words | chiama | apps/remix/app/components/general/app-command-menu.tsx:127 | template.search |
| 3 | Document procedures | Envelope services | words | chiama | packages/trpc/server/document-router/search-document.ts:12 | searchDocumentsWithKeyword |
| 4 | Envelope | Envelope services | matching envelopes | legge | packages/lib/server-only/document/search-documents-with-keyword.ts:73 | prisma.envelope.findMany |

### Folder organisation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Documents, Folder procedures, Envelope services, Folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Documents | create folder |

**Effects**

| node | what |
| --- | --- |
| Folder | a new folder |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Documents | Folder procedures | folder name | chiama | apps/remix/app/components/dialogs/folder-create-dialog.tsx:47 | folder.createFolder |
| 2 | Folder procedures | Envelope services | folder | chiama | packages/trpc/server/folder-router/router.ts:184 | createFolder({ |
| 3 | Envelope services | Folder | folder row | scrive | packages/lib/server-only/folder/create-folder.ts:48 | prisma.folder.create |

### Document from a template

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Templates, Envelope procedures, Template services, File storage, Envelope, Envelope services, Webhook dispatch |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Templates | use template |

**Effects**

| node | what |
| --- | --- |
| Envelope | a document, sent when asked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Templates | Envelope procedures | template and recipients | chiama | apps/remix/app/components/dialogs/template-use-dialog.tsx:183 | envelope.use |
| 2 | Envelope procedures | Template services | template and recipients | chiama | packages/trpc/server/envelope-router/use-envelope.ts:120 | createDocumentFromTemplate({ |
| 3 | File storage | Template services | PDF of the template | legge | packages/lib/server-only/template/create-document-from-template.ts:492 | getFileServerSide |
| 4 | Template services | Envelope | new document | scrive | packages/lib/server-only/template/create-document-from-template.ts:610 | tx.envelope.create |
| 5 | Envelope procedures | Envelope services | document to send | chiama | packages/trpc/server/envelope-router/use-envelope.ts:141 | sendDocument({ |
| 6 | Template services | Webhook dispatch | created event | chiama | packages/lib/server-only/template/create-document-from-template.ts:849 | triggerWebhook |

### Bulk send

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | Templates, Template procedures, Bulk send job, Template services, Envelope services, E-mail delivery |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Templates | upload of a CSV |

**Effects**

| node | what |
| --- | --- |
| Envelope services | one document per row |
| E-mail delivery | the summary to the sender |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Templates | Template procedures | CSV file | chiama | apps/remix/app/components/dialogs/template-bulk-send-dialog.tsx:62 | template.uploadBulkSend |
| 2 | Template procedures | Bulk send job | CSV content | attiva | packages/trpc/server/template-router/router.ts:852 | internal.bulk-send-template |
| 3 | Bulk send job | Template services | one row of recipients | chiama | packages/lib/jobs/definitions/internal/bulk-send-template.handler.ts:69 | createDocumentFromTemplate({ |
| 4 | Bulk send job | Envelope services | document to send | chiama | packages/lib/jobs/definitions/internal/bulk-send-template.handler.ts:95 | sendDocument({ |
| 5 | Bulk send job | E-mail delivery | summary | chiama | packages/lib/jobs/definitions/internal/bulk-send-template.handler.ts:158 | sendMail |

### Direct link signing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Direct template, Template procedures, Template services, Template direct link, Envelope, Recipient record, E-mail jobs, Webhook dispatch |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Direct template | completion on the public link |

**Effects**

| node | what |
| --- | --- |
| Envelope | a document signed by the visitor |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Direct template | Template services | token of the link | chiama | apps/remix/app/routes/_recipient+/d.$token+/_index.tsx:46 | getTemplateByDirectLinkToken |
| 2 | Template direct link | Template services | template of the link | legge | packages/lib/server-only/template/get-template-by-direct-link-token.ts:16 | directLink: { |
| 3 | Direct template | Template procedures | signed fields and e-mail of the signer | chiama | apps/remix/app/components/general/direct-template/direct-template-page.tsx:69 | createDocumentFromDirectTemplate |
| 4 | Template procedures | Template services | signed fields | chiama | packages/trpc/server/template-router/router.ts:644 | createDocumentFromDirectTemplate({ |
| 5 | Template services | Envelope | new document | scrive | packages/lib/server-only/template/create-document-from-direct-template.ts:446 | tx.envelope.create |
| 6 | Template services | Recipient record | signer already signed | scrive | packages/lib/server-only/template/create-document-from-direct-template.ts:546 | tx.recipient.create |
| 7 | Template services | E-mail jobs | notice to the owner | attiva | packages/lib/server-only/template/create-document-from-direct-template.ts:859 | send.document.created.from.direct.template.email |
| 8 | Template services | Webhook dispatch | signed event | chiama | packages/lib/server-only/template/create-document-from-direct-template.ts:890 | triggerWebhook |

### Direct link creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Templates, Template procedures, Template services, Template direct link |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Templates | create direct link |

**Effects**

| node | what |
| --- | --- |
| Template direct link | a public link |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Templates | Template procedures | template and recipient | chiama | apps/remix/app/components/dialogs/template-direct-link-dialog.tsx:85 | template.createTemplateDirectLink |
| 2 | Template procedures | Template services | template | chiama | packages/trpc/server/template-router/router.ts:710 | createTemplateDirectLink({ |
| 3 | Template services | Template direct link | link | scrive | packages/lib/server-only/template/create-template-direct-link.ts:87 | templateDirectLink.create |

### Public profile publication

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Public profile settings, Team procedures, Organisation and team services, Team, Public profile, Account services |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Public profile settings | enable the profile |
| controllo dell'interfaccia | Public profile | opening of the public page |

**Effects**

| node | what |
| --- | --- |
| Public profile | the public templates of a team |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Public profile settings | Team procedures | enabled state and biography | chiama | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.public-profile.tsx:72 | team.update |
| 2 | Team procedures | Organisation and team services | profile | chiama | packages/trpc/server/team-router/update-team.ts:34 | updateTeamPublicProfile |
| 3 | Organisation and team services | Team | profile | scrive | packages/lib/server-only/team/update-team-public-profile.ts:16 | prisma.team.update |
| 4 | Public profile | Account services | address of the profile | chiama | apps/remix/app/routes/_profile+/p.$url.tsx:37 | getPublicProfileByUrl |
| 5 | Team | Account services | profile and templates | legge | packages/lib/server-only/profile/get-public-profile-by-url.ts:33 | prisma.team.findFirst |

### Signature sharing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signing outcome, Document procedures, Envelope services, Share link, Share page, X |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Signing outcome | share |

**Effects**

| node | what |
| --- | --- |
| X | a prepared post |
| Share page | a public image of the signature |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signing outcome | Document procedures | document and token | chiama | packages/ui/components/document/document-share-button.tsx:58 | document.share |
| 2 | Document procedures | Envelope services | document | chiama | packages/trpc/server/document-router/share-document.ts:20 | createOrGetShareLink |
| 3 | Envelope services | Share link | slug | scrive | packages/lib/server-only/share/create-or-get-share-link.ts:93 | documentShareLink.upsert |
| 4 | Signing outcome | Share page | request of the social image | chiama | packages/ui/components/document/document-share-button.tsx:101 | /opengraph |
| 5 | Signing outcome | X | prepared text and link | trasferisce | packages/ui/components/document/document-share-button.tsx:107 | generateTwitterIntent( |
| 6 | Share link | Share page | slug | legge | packages/lib/server-only/document/get-recipient-or-sender-by-share-link-slug.ts:8 | documentShareLink |

### Sender report

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Report sender, Envelope procedures, Organisation monthly usage, Account services, User, E-mail jobs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Report sender | report |

**Effects**

| node | what |
| --- | --- |
| User | the sender is disabled when the rule says so |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Report sender | Envelope procedures | recipient token | chiama | apps/remix/app/routes/_recipient+/report.$token.tsx:43 | envelope.recipient.report |
| 2 | Envelope procedures | Organisation monthly usage | report count | scrive | packages/trpc/server/envelope-router/envelope-recipients/report-recipient.ts:68 | organisationMonthlyStat |
| 3 | Envelope procedures | Account services | reported envelope | chiama | packages/trpc/server/envelope-router/envelope-recipients/report-recipient.ts:98 | disableReportedSender({ |
| 4 | Account services | User | disabled state | scrive | packages/lib/server-only/user/disable-user.ts:27 | tx.user.update |
| 5 | Account services | E-mail jobs | notice of the disabled account | attiva | packages/lib/server-only/user/disable-reported-sender.ts:62 | send.account.disabled.email |

### Team analytics view

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Team analytics, Team procedures, Organisation and team services, Envelope |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team analytics | opening or change of the period |

**Effects**

| node | what |
| --- | --- |
| Team analytics | charts and numbers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team analytics | Team procedures | period | chiama | apps/remix/app/routes/_authenticated+/t.$teamUrl+/analytics._index.tsx:74 | team.analytics.getOverview |
| 2 | Team procedures | Organisation and team services | period | chiama | packages/trpc/server/team-router/get-team-analytics-overview.ts:24 | getTeamAnalyticsOverview({ |
| 3 | Envelope | Organisation and team services | numbers of the period | legge | packages/lib/server-only/team/get-team-analytics-overview.ts:47 | kyselyPrisma.$kysely |

### Organisation creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Billing, Organisation procedures, Organisation and team services, Organisation record, Subscription claim |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Billing | create organisation |

**Effects**

| node | what |
| --- | --- |
| Organisation record | a new organisation |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Billing | Organisation procedures | name and plan | chiama | apps/remix/app/components/dialogs/organisation-create-dialog.tsx:76 | organisation.create |
| 2 | Organisation procedures | Organisation and team services | organisation | chiama | packages/trpc/server/organisation-router/create-organisation.ts:119 | createOrganisation({ |
| 3 | Organisation and team services | Subscription claim | limits of the plan | scrive | packages/lib/server-only/organisation/create-organisation.ts:60 | organisationClaim.create |
| 4 | Organisation and team services | Organisation record | organisation and owner | scrive | packages/lib/server-only/organisation/create-organisation.ts:121 | organisationMember.create |

### Member invitation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Organisation members, groups and teams, Organisation procedures, Organisation and team services, Organisation invite, E-mail delivery, Organisation invitation, Organisation record, E-mail jobs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Organisation members, groups and teams | invite members |
| controllo dell'interfaccia | Organisation invitation | accept |

**Effects**

| node | what |
| --- | --- |
| Organisation record | a new member |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Organisation members, groups and teams | Organisation procedures | addresses and roles | chiama | apps/remix/app/components/dialogs/organisation-member-invite-dialog.tsx:119 | organisation.member.invite.createMany |
| 2 | Organisation procedures | Organisation and team services | addresses and roles | chiama | packages/trpc/server/organisation-router/create-organisation-member-invites.ts:23 | createOrganisationMemberInvites({ |
| 3 | Organisation and team services | Organisation invite | invitation | scrive | packages/lib/server-only/organisation/create-organisation-member-invites.ts:112 | organisationMemberInvite.createMany |
| 4 | Organisation and team services | E-mail delivery | invitation e-mail | chiama | packages/lib/server-only/organisation/create-organisation-member-invites.ts:193 | emailTransport.sendMail |
| 5 | Organisation invitation | Organisation procedures | accepted token | chiama | apps/remix/app/routes/_unauthenticated+/organisation.invite.$token.tsx:168 | organisation.member.invite.accept |
| 6 | Organisation procedures | Organisation and team services | accepted token | chiama | packages/trpc/server/organisation-router/accept-organisation-member-invite.ts:15 | acceptOrganisationInvitation({ |
| 7 | Organisation and team services | Organisation record | member | scrive | packages/lib/server-only/organisation/accept-organisation-invitation.ts:142 | organisationMember.create |
| 8 | Organisation and team services | E-mail jobs | new member notice | attiva | packages/lib/server-only/organisation/accept-organisation-invitation.ts:158 | send.organisation-member-joined.email |

### Team creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Organisation members, groups and teams, Team procedures, Organisation and team services, Team |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Organisation members, groups and teams | create team |

**Effects**

| node | what |
| --- | --- |
| Team | a new team |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Organisation members, groups and teams | Team procedures | name and address | chiama | apps/remix/app/components/dialogs/team-create-dialog.tsx:73 | team.create |
| 2 | Team procedures | Organisation and team services | team | chiama | packages/trpc/server/team-router/create-team.ts:20 | createTeam({ |
| 3 | Organisation and team services | Team | team row | scrive | packages/lib/server-only/team/create-team.ts:135 | tx.team.create |

### Team e-mail confirmation

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Team settings, Team procedures, Organisation and team services, Team e-mail, E-mail delivery, Team e-mail verification |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Team settings | add team e-mail |

**Effects**

| node | what |
| --- | --- |
| Team e-mail | a confirmed address |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Team settings | Team procedures | name and address | chiama | apps/remix/app/components/dialogs/team-email-add-dialog.tsx:53 | team.email.verification.send |
| 2 | Team procedures | Organisation and team services | address | chiama | packages/trpc/server/team-router/router.ts:129 | createTeamEmailVerification({ |
| 3 | Organisation and team services | Team e-mail | pending verification | scrive | packages/lib/server-only/team/create-team-email-verification.ts:67 | teamEmailVerification.create |
| 4 | Organisation and team services | E-mail delivery | verification e-mail | chiama | packages/lib/server-only/team/create-team-email-verification.ts:138 | emailTransport.sendMail |
| 5 | Team e-mail verification | Team procedures | token | chiama | apps/remix/app/routes/_unauthenticated+/team.verify.email.$token.tsx:123 | team.email.verification.complete |
| 6 | Team procedures | Team e-mail | confirmed address | scrive | packages/trpc/server/team-router/complete-team-email-verification.ts:79 | tx.teamEmail.create |

### Branding change

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Organisation settings, Organisation procedures, Organisation and team services, File storage, Organisation record, Image endpoints |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Organisation settings | save of the branding |

**Effects**

| node | what |
| --- | --- |
| Image endpoints | the logo on signing pages and e-mails |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Organisation settings | Organisation procedures | logo file | chiama | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.branding.tsx:47 | organisation.settings.updateBrandingLogo |
| 2 | Organisation procedures | Organisation and team services | logo file | chiama | packages/trpc/server/organisation-router/update-organisation-branding-logo.ts:55 | buildBrandingLogoData |
| 3 | Organisation and team services | File storage | logo | scrive | packages/lib/server-only/branding/store-branding-logo.ts:19 | putFileServerSide |
| 4 | Organisation procedures | Organisation record | reference of the logo | scrive | packages/trpc/server/organisation-router/update-organisation-branding-logo.ts:57 | prisma.organisation.update |
| 5 | File storage | Image endpoints | logo | legge | apps/remix/app/routes/api+/branding.logo.team.$teamId.ts:59 | getFileServerSide |

### Sender domain registration

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Email Domains, Enterprise procedures, Sender domain services, AWS Simple Email Service, Sender domain |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Email Domains | add domain |

**Effects**

| node | what |
| --- | --- |
| Sender domain | a domain with the records to publish |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Email Domains | Enterprise procedures | domain | chiama | apps/remix/app/components/dialogs/organisation-email-domain-create-dialog.tsx:67 | emailDomain.create |
| 2 | Enterprise procedures | Sender domain services | domain | chiama | packages/trpc/server/enterprise-router/create-organisation-email-domain.ts:62 | createEmailDomain({ |
| 3 | Sender domain services | AWS Simple Email Service | domain and signing key | chiama | packages/ee/server-only/lib/create-email-domain.ts:49 | getSesClient().send |
| 4 | Sender domain services | Sender domain | pending domain | scrive | packages/ee/server-only/lib/create-email-domain.ts:125 | emailDomain.create |
| 5 | Email Domains | Enterprise procedures | request to verify | chiama | apps/remix/app/components/tables/organisation-email-domains-table.tsx:35 | emailDomain.verify |
| 6 | Sender domain services | Sender domain | verified state | scrive | packages/ee/server-only/lib/verify-email-domain.ts:31 | emailDomain.update |

### Organisation SSO setup

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Organisation SSO Portal, Enterprise procedures, Organisation record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Organisation SSO Portal | save |

**Effects**

| node | what |
| --- | --- |
| Organisation record | the portal settings |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Organisation SSO Portal | Enterprise procedures | provider address and client | chiama | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.sso.tsx:124 | authenticationPortal.update |
| 2 | Enterprise procedures | Organisation record | portal with the encrypted client secret | scrive | packages/trpc/server/enterprise-router/update-organisation-authentication-portal.ts:93 | organisationAuthenticationPortal.update |

### Plan checkout

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale |
| nodes | Billing, Enterprise procedures, Billing services, Stripe, Organisation record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Billing | subscribe |

**Effects**

| node | what |
| --- | --- |
| Stripe | the checkout page opens |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Billing | Enterprise procedures | chosen price | chiama | apps/remix/app/components/general/billing-plans.tsx:155 | billing.subscription.create |
| 2 | Enterprise procedures | Billing services | customer to create | chiama | packages/trpc/server/enterprise-router/create-subscription.ts:56 | createCustomer({ |
| 3 | Enterprise procedures | Organisation record | customer id | scrive | packages/trpc/server/enterprise-router/create-subscription.ts:63 | prisma.organisation.update |
| 4 | Enterprise procedures | Billing services | price and customer | chiama | packages/trpc/server/enterprise-router/create-subscription.ts:75 | createCheckoutSession({ |
| 5 | Billing services | Stripe | checkout session | chiama | packages/ee/server-only/stripe/create-checkout-session.ts:11 | checkout.sessions.create |

### Subscription synchronisation

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | operativo, dati |
| nodes | Stripe, Stripe webhook, Billing services, Subscription, Subscription claim, Organisation record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Stripe webhook | POST /api/stripe/webhook |

**Effects**

| node | what |
| --- | --- |
| Subscription | the same state as at Stripe |
| Subscription claim | the limits of the plan |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Stripe | Stripe webhook | subscription, checkout or invoice event | chiama | packages/ee/server-only/stripe/webhook/handler.ts:72 | constructEvent |
| 2 | Stripe webhook | Billing services | customer | chiama | packages/ee/server-only/stripe/webhook/handler.ts:101 | syncStripeCustomerSubscription({ customerId }) |
| 3 | Stripe | Billing services | customer | legge | packages/ee/server-only/stripe/sync-stripe-customer-subscription.ts:39 | stripe.subscriptions.list |
| 4 | Billing services | Subscription | status, plan and period | scrive | packages/ee/server-only/stripe/sync-stripe-customer-subscription.ts:187 | tx.subscription.upsert |
| 5 | Billing services | Subscription claim | limits of the plan | scrive | packages/ee/server-only/stripe/sync-stripe-customer-subscription.ts:211 | organisationClaim.update |
| 6 | Billing services | Organisation record | type | scrive | packages/ee/server-only/stripe/sync-stripe-customer-subscription.ts:223 | tx.organisation.update |
| 7 | Stripe | Subscription | subscription state | stessa informazione | packages/ee/server-only/stripe/sync-stripe-customer-subscription.ts:187 | tx.subscription.upsert |

### Billing portal opening

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale |
| nodes | Billing, Enterprise procedures, Billing services, Stripe |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Billing | manage billing |

**Effects**

| node | what |
| --- | --- |
| Stripe | the portal opens |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Billing | Enterprise procedures | organisation | chiama | apps/remix/app/components/general/organisations/organisation-billing-portal-button.tsx:20 | billing.subscription.manage |
| 2 | Enterprise procedures | Billing services | customer | chiama | packages/trpc/server/enterprise-router/manage-subscription.ts:98 | getPortalSession({ |
| 3 | Billing services | Stripe | portal session | chiama | packages/ee/server-only/stripe/get-portal-session.ts:9 | billingPortal.sessions.create |

### Seat synchronisation

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | operativo |
| nodes | Organisation procedures, Organisation jobs, Organisation record, Billing services, Stripe |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Organisation jobs | internal.sync-organisation-seats |

**Effects**

| node | what |
| --- | --- |
| Stripe | the paid seats |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Organisation procedures | Organisation jobs | organisation whose members changed | attiva | packages/trpc/server/organisation-router/delete-organisation-members.ts:168 | internal.sync-organisation-seats |
| 2 | Organisation record | Organisation jobs | member count | legge | packages/lib/jobs/definitions/internal/sync-organisation-seats.handler.ts:36 | organisationMember.count |
| 3 | Organisation jobs | Billing services | member count | chiama | packages/lib/jobs/definitions/internal/sync-organisation-seats.handler.ts:48 | syncMemberCountWithStripeSeatPlan |
| 4 | Billing services | Stripe | quantity of seats | chiama | packages/ee/server-only/stripe/update-subscription-item-quantity.ts:49 | stripe.subscriptions.update |

### Seat drift report

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | operativo |
| nodes | Seat drift alert, Organisation record, E-mail delivery |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Seat drift alert | every day at midnight |

**Effects**

| node | what |
| --- | --- |
| E-mail delivery | a report to support |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Organisation record | Seat drift alert | organisations with seat plans | legge | packages/lib/jobs/definitions/internal/alert-organisation-seat-drift.handler.ts:17 | prisma.organisation.findMany |
| 2 | Seat drift alert | E-mail delivery | list of differences | chiama | packages/lib/jobs/definitions/internal/alert-organisation-seat-drift.handler.ts:54 | mailer.sendMail |

### Plan limits check

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | tecnico |
| nodes | Web app, Plan limits, Organisation record, Envelope, Organisation monthly usage, E-mail jobs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Plan limits | GET /api/limits |

**Effects**

| node | what |
| --- | --- |
| Plan limits | what may still be created |
| E-mail jobs | a warning near the quota |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Web app | Plan limits | team | chiama | packages/ee/server-only/limits/client.ts:23 | /api/limits |
| 2 | Organisation record | Plan limits | organisation and its claim | legge | packages/ee/server-only/limits/server.ts:18 | prisma.organisation.findFirst |
| 3 | Envelope | Plan limits | documents of the month | legge | packages/ee/server-only/limits/server.ts:98 | prisma.envelope.count |
| 4 | Plan limits | Organisation monthly usage | usage of the month | scrive | packages/lib/server-only/rate-limit/check-monthly-quota.ts:34 | organisationMonthlyStat.upsert |
| 5 | Plan limits | E-mail jobs | quota alert | attiva | packages/lib/server-only/rate-limit/check-monthly-quota.ts:76 | send.organisation-limit-alert.email |

### Webhook registration

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Webhooks, Webhook procedures, Webhook dispatch, Webhook |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Webhooks | create webhook |

**Effects**

| node | what |
| --- | --- |
| Webhook | a registered endpoint |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Webhooks | Webhook procedures | address, secret and events | chiama | apps/remix/app/components/dialogs/webhook-create-dialog.tsx:65 | webhook.createWebhook |
| 2 | Webhook procedures | Webhook dispatch | webhook | chiama | packages/trpc/server/webhook-router/router.ts:57 | createWebhook({ |
| 3 | Webhook dispatch | Webhook | webhook row | scrive | packages/lib/server-only/webhooks/create-webhook.ts:39 | prisma.webhook.create |

### Webhook delivery

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Webhook dispatch, Webhook, Webhook job, Webhook receiver, Webhook call |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Webhook dispatch | an event of a document |

**Effects**

| node | what |
| --- | --- |
| Webhook receiver | the event is posted |
| Webhook call | the call is kept |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Webhook | Webhook dispatch | endpoints of the event | legge | packages/lib/server-only/webhooks/get-all-webhooks-by-event-trigger.ts:13 | prisma.webhook.findMany |
| 2 | Webhook dispatch | Webhook job | event and payload | attiva | packages/lib/server-only/webhooks/trigger/trigger-webhook.ts:24 | internal.execute-webhook |
| 3 | Webhook | Webhook job | address and secret | legge | packages/lib/jobs/definitions/internal/execute-webhook.handler.ts:12 | webhook.findUniqueOrThrow |
| 4 | Webhook job | Webhook receiver | event and document | chiama | packages/lib/server-only/webhooks/execute-webhook-call.ts:33 | fetchWithTimeout(url |
| 5 | Webhook job | Webhook call | request and answer | scrive | packages/lib/jobs/definitions/internal/execute-webhook.handler.ts:29 | webhookCall.create |

### API token creation

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | API tokens, API token procedures, Public API v1, API token |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | API tokens | create token |

**Effects**

| node | what |
| --- | --- |
| API token | a token shown once |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API tokens | API token procedures | name and expiry | chiama | apps/remix/app/components/dialogs/token-create-dialog.tsx:78 | apiToken.create |
| 2 | API token procedures | Public API v1 | token to create | chiama | packages/trpc/server/api-token-router/create-api-token.ts:21 | createApiToken({ |
| 3 | Public API v1 | API token | hash of the token | scrive | packages/lib/server-only/public-api/create-api-token.ts:45 | apiToken.create |

### Document creation by API v1

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | API client, Public API v1, API token, File storage, AWS S3, Envelope services, Envelope |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Public API v1 | POST /api/v1/documents |

**Effects**

| node | what |
| --- | --- |
| Envelope | a draft and an upload address |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | Public API v1 | document and recipients | chiama | packages/api/v1/contract.ts:93 | /api/v1/documents |
| 2 | API token | Public API v1 | hash of the token | legge | packages/lib/server-only/public-api/get-api-token-by-token.ts:24 | apiToken.findFirst |
| 3 | Public API v1 | File storage | name of the file | chiama | packages/api/v1/implementation.ts:403 | getPresignPostUrl |
| 4 | File storage | AWS S3 | signed address the client uploads the PDF to | usa | packages/lib/universal/upload/providers/s3-provider.ts:52 | PutObjectCommand |
| 5 | Public API v1 | Envelope services | envelope to create | chiama | packages/api/v1/implementation.ts:410 | createEnvelope({ |
| 6 | Envelope services | Envelope | draft envelope | scrive | packages/lib/server-only/envelope/create-envelope.ts:402 | tx.envelope.create |
| 7 | Public API v1 | Envelope services | document to send | chiama | packages/api/v1/implementation.ts:1006 | sendDocument({ |

### Envelope handling by API v2

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | API client, Public API v2, Envelope procedures, API token, File API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Public API v2 | any route of the OpenAPI description |

**Effects**

| node | what |
| --- | --- |
| Public API v2 | the JSON answer or the PDF |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | Public API v2 | REST request with an API token | chiama | apps/remix/server/router.ts:147 | /api/v2/* |
| 2 | Public API v2 | Envelope procedures | request as a procedure call | chiama | apps/remix/server/trpc/hono-trpc-open-api.ts:18 | router: appRouter |
| 3 | API token | Public API v2 | token of a download | legge | apps/remix/server/api/download/download.ts:39 | getApiTokenByToken({ token }) |
| 4 | Public API v2 | File API | file to download | chiama | apps/remix/server/api/download/download.ts:116 | handleEnvelopeItemFileRequest({ |

### Zapier subscription

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Zapier, Public API v1, Webhook |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Public API v1 | /api/v1/zapier/subscribe and /unsubscribe |

**Effects**

| node | what |
| --- | --- |
| Webhook | the hook of the automation |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Zapier | Public API v1 | hook address and event | chiama | packages/api/hono.ts:25 | /zapier/subscribe |
| 2 | Public API v1 | Webhook | new webhook | scrive | packages/lib/server-only/webhooks/zapier/subscribe.ts:45 | prisma.webhook.create |
| 3 | Zapier | Public API v1 | webhook to remove | chiama | packages/api/hono.ts:26 | /zapier/unsubscribe |
| 4 | Public API v1 | Webhook | removed webhook | scrive | packages/lib/server-only/webhooks/zapier/unsubscribe.ts:28 | prisma.webhook.delete |

### Embedded authoring session

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Embedding site, Embedding procedures, Organisation and team services, API token, Embedded authoring, Envelope procedures |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Embedding procedures | POST /api/v2/embedding/create-presign-token |
| controllo dell'interfaccia | Embedded authoring | create in the iframe |

**Effects**

| node | what |
| --- | --- |
| Envelope procedures | an envelope of the customer |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Embedding site | Embedding procedures | API token and scope | chiama | packages/trpc/server/embedding-router/create-embedding-presign-token.types.ts:8 | /embedding/create-presign-token |
| 2 | Embedding procedures | Organisation and team services | API token | chiama | packages/trpc/server/embedding-router/create-embedding-presign-token.ts:54 | createEmbeddingPresignToken({ |
| 3 | Embedding site | Embedded authoring | presign token | usa | apps/remix/app/routes/embed+/v2+/authoring+/envelope.create._index.tsx:50 | verifyEmbeddingPresignToken({ token }) |
| 4 | API token | Embedded authoring | token that signed the presign token | legge | packages/lib/server-only/embedding-presign/verify-embedding-presign-token.ts:55 | apiToken.findFirst |
| 5 | Embedded authoring | Embedding procedures | new envelope | chiama | apps/remix/app/routes/embed+/v2+/authoring+/envelope.create._index.tsx:175 | createEmbeddingEnvelope |
| 6 | Embedding procedures | Envelope procedures | new envelope | chiama | packages/trpc/server/embedding-router/create-embedding-envelope.ts:31 | createEnvelopeRouteCaller({ |

### Embedded signing

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Embedding site, Embedded signing, Recipient and field procedures, Embedding procedures, Embedded signature, Organisation and team services |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Embedded signing | complete in the iframe |

**Effects**

| node | what |
| --- | --- |
| Recipient and field procedures | the recipient has signed |
| Embedded signature | the signature for the next document |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Embedding site | Embedded signing | recipient token | usa | apps/remix/app/routes/embed+/_v0+/sign.$token.tsx:382 | loader |
| 2 | Embedded signing | Recipient and field procedures | completion by the recipient | chiama | apps/remix/app/components/embed/embed-document-signing-page-v1.tsx:125 | completeDocumentWithToken |
| 3 | Embedded signing | Embedding procedures | signature to keep | chiama | apps/remix/app/components/embed/use-persist-embed-signature.ts:16 | persistEmbedSignature |
| 4 | Embedding procedures | Organisation and team services | signature to keep | chiama | packages/trpc/server/embedding-router/persist-embed-signature.ts:69 | upsertEmbedSignature({ |
| 5 | Organisation and team services | Embedded signature | signature | scrive | packages/lib/server-only/embedding/upsert-embed-signature.ts:52 | tx.embedSignature.upsert |

### Embed sign-in hand-off

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Embedded signing, Embed sign-in popup, Auth API, Auth hand-off, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Embedded signing | sign in from the iframe |

**Effects**

| node | what |
| --- | --- |
| Session | a session that can only sign |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Embed sign-in popup | Auth API | nonce of the iframe | chiama | apps/remix/app/routes/embed+/auth+/popup.tsx:155 | authClient.embed.start |
| 2 | Auth API | Auth hand-off | encrypted session hand-off | scrive | packages/auth/server/lib/handoff/create-auth-handoff.ts:44 | authHandoff.upsert |
| 3 | Embedded signing | Auth API | nonce | chiama | packages/lib/client-only/hooks/use-embed-popup-auth.ts:335 | authClient.embed.redeem |
| 4 | Auth hand-off | Auth API | hand-off | legge | packages/auth/server/lib/handoff/redeem-auth-handoff.ts:84 | authHandoff.findUnique |
| 5 | Auth API | Session | signing-only session | scrive | packages/auth/server/lib/handoff/redeem-auth-handoff.ts:189 | createSession |

### Signing reminders

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Signing reminder sweep, Recipient record, Signing reminder job, E-mail delivery, Document audit log, Webhook dispatch |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Signing reminder sweep | every fifteen minutes |

**Effects**

| node | what |
| --- | --- |
| E-mail delivery | a reminder |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Recipient record | Signing reminder sweep | recipients due a reminder | legge | packages/lib/jobs/definitions/internal/send-signing-reminders-sweep.handler.ts:11 | prisma.recipient.findMany |
| 2 | Signing reminder sweep | Signing reminder job | recipient | attiva | packages/lib/jobs/definitions/internal/send-signing-reminders-sweep.handler.ts:41 | internal.process-signing-reminder |
| 3 | Signing reminder job | Recipient record | claimed reminder | scrive | packages/lib/jobs/definitions/internal/process-signing-reminder.handler.ts:41 | prisma.recipient.updateMany |
| 4 | Signing reminder job | E-mail delivery | reminder | chiama | packages/lib/jobs/definitions/internal/process-signing-reminder.handler.ts:216 | emailTransport.sendMail |
| 5 | Signing reminder job | Document audit log | e-mail event | scrive | packages/lib/jobs/definitions/internal/process-signing-reminder.handler.ts:233 | documentAuditLog.create |
| 6 | Signing reminder job | Webhook dispatch | reminder event | chiama | packages/lib/jobs/definitions/internal/process-signing-reminder.handler.ts:248 | triggerWebhook |

### Recipient expiry

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Recipient expiry sweep, Recipient expiry job, Recipient record, Document audit log, Webhook dispatch, E-mail jobs, E-mail delivery |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Recipient expiry sweep | every fifteen minutes |

**Effects**

| node | what |
| --- | --- |
| E-mail delivery | the owner knows |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Recipient record | Recipient expiry sweep | recipients past their date | legge | packages/lib/jobs/definitions/internal/expire-recipients-sweep.handler.ts:11 | prisma.recipient.findMany |
| 2 | Recipient expiry sweep | Recipient expiry job | recipient | attiva | packages/lib/jobs/definitions/internal/expire-recipients-sweep.handler.ts:40 | internal.process-recipient-expired |
| 3 | Recipient expiry job | Recipient record | expired notice | scrive | packages/lib/jobs/definitions/internal/process-recipient-expired.handler.ts:19 | prisma.recipient.updateMany |
| 4 | Recipient expiry job | Document audit log | expiry event | scrive | packages/lib/jobs/definitions/internal/process-recipient-expired.handler.ts:54 | documentAuditLog.create |
| 5 | Recipient expiry job | Webhook dispatch | expired event | chiama | packages/lib/jobs/definitions/internal/process-recipient-expired.handler.ts:68 | triggerWebhook |
| 6 | Recipient expiry job | E-mail jobs | notice to the owner | attiva | packages/lib/jobs/definitions/internal/process-recipient-expired.handler.ts:77 | send.owner.recipient.expired.email |
| 7 | E-mail jobs | E-mail delivery | expiry e-mail | chiama | packages/lib/jobs/definitions/emails/send-owner-recipient-expired-email.handler.ts:100 | emailTransport.sendMail |

### Unsealed document recovery

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Document sealing sweep, Envelope, Document sealing job |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Document sealing sweep | every fifteen minutes |

**Effects**

| node | what |
| --- | --- |
| Document sealing job | the sealing is tried again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Envelope | Document sealing sweep | finished documents still pending | legge | packages/lib/jobs/definitions/internal/seal-document-sweep.handler.ts:26 | .selectFrom('Envelope') |
| 2 | Document sealing sweep | Document sealing job | document | attiva | packages/lib/jobs/definitions/internal/seal-document-sweep.handler.ts:94 | internal.seal-document |

### Sender domain check

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Sender domain sync, Sender domain, Sender domain services, AWS Simple Email Service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Sender domain sync | every hour |

**Effects**

| node | what |
| --- | --- |
| Sender domain | its current state |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Sender domain | Sender domain sync | pending domains | legge | packages/lib/jobs/definitions/internal/sync-email-domains.handler.ts:13 | prisma.emailDomain.findMany |
| 2 | Sender domain sync | Sender domain services | domain | chiama | packages/lib/jobs/definitions/internal/sync-email-domains.handler.ts:48 | verifyEmailDomain(domain.id) |
| 3 | AWS Simple Email Service | Sender domain services | domain | legge | packages/ee/server-only/lib/verify-email-domain.ts:24 | GetEmailIdentityCommand |
| 4 | Sender domain services | Sender domain | verified state | scrive | packages/ee/server-only/lib/verify-email-domain.ts:31 | emailDomain.update |

### Rate limit enforcement

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Server, Rate limiting, Rate limit counter, Rate limit cleanup |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Server | any limited route |
| orario | Rate limit cleanup | every fifteen minutes |

**Effects**

| node | what |
| --- | --- |
| Server | a refused request over the limit |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Server | Rate limiting | address and identifier | chiama | apps/remix/server/router.ts:116 | apiV1RateLimitMiddleware |
| 2 | Rate limiting | Rate limit counter | request count | scrive | packages/lib/server-only/rate-limit/rate-limit.ts:84 | prisma.rateLimit.upsert |
| 3 | Rate limit cleanup | Rate limit counter | old counters | scrive | packages/lib/jobs/definitions/internal/cleanup-rate-limits.handler.ts:18 | $executeRaw |

### Expired hand-off removal

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Auth hand-off cleanup, Auth hand-off |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Auth hand-off cleanup | every fifteen minutes |

**Effects**

| node | what |
| --- | --- |
| Auth hand-off | no expired record left |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Auth hand-off cleanup | Auth hand-off | expired records | scrive | packages/lib/jobs/definitions/internal/cleanup-auth-handoffs.handler.ts:7 | authHandoff.deleteMany |

### Job execution

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Background jobs, Background job record, Jobs endpoint, Redis, Inngest |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Background jobs | a job is triggered |
| orario | Background jobs | the cron poller, the BullMQ scheduler or Inngest |

**Effects**

| node | what |
| --- | --- |
| Background job record | completed, failed or tried again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Background jobs | Background job record | pending job | scrive | packages/lib/jobs/client/local.ts:200 | prisma.backgroundJob.create |
| 2 | Background jobs | Jobs endpoint | signed job | chiama | packages/lib/jobs/client/local.ts:380 | fetch(endpoint |
| 3 | Jobs endpoint | Background job record | state of the job | scrive | packages/lib/jobs/client/local.ts:303 | prisma.backgroundJob.update |
| 4 | Background jobs | Redis | job | scrive | packages/lib/jobs/client/bullmq.ts:149 | this._queue.add |
| 5 | Redis | Background jobs | job | attiva | packages/lib/jobs/client/bullmq.ts:60 | new Worker |
| 6 | Background jobs | Inngest | event | chiama | packages/lib/jobs/client/inngest.ts:67 | this._client.send |
| 7 | Inngest | Jobs endpoint | function call | chiama | packages/lib/jobs/client/inngest.ts:77 | createHonoPagesRoute |

### Licence verification

| field | value |
| --- | --- |
| area | amministrazione |
| types | operativo |
| nodes | Server, Licence check, Documenso licence server, Licence cache file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Server | the server starts |

**Effects**

| node | what |
| --- | --- |
| Licence cache file | the allowed enterprise features |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Server | Licence check | start | attiva | apps/remix/server/router.ts:170 | LicenseClient.start() |
| 2 | Licence check | Documenso licence server | licence key | chiama | packages/lib/server-only/license/license-client.ts:159 | fetch(endpoint |
| 3 | Licence check | Licence cache file | answer | scrive | packages/lib/server-only/license/license-client.ts:180 | fs.writeFile(licenseFilePath |
| 4 | Licence cache file | Licence check | last answer | legge | packages/lib/server-only/license/license-client.ts:190 | fs.readFile(licenseFilePath |

### Self-host telemetry

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Server, Telemetry, Site setting, Telemetry node file, PostHog |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Server | the server starts |

**Effects**

| node | what |
| --- | --- |
| PostHog | anonymous events |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Server | Telemetry | start | attiva | apps/remix/server/router.ts:166 | TelemetryClient.start() |
| 2 | Telemetry | Site setting | installation id | scrive | packages/lib/server-only/telemetry/telemetry-client.ts:156 | upsertSiteSetting |
| 3 | Telemetry | Telemetry node file | node id | scrive | packages/lib/server-only/telemetry/telemetry-client.ts:186 | fs.writeFile(nodeIdPath |
| 4 | Telemetry | PostHog | start and heartbeat events | trasferisce | packages/lib/server-only/telemetry/telemetry-client.ts:131 | this.client.capture |

### Product analytics

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Web app, Analytics proxy, Telemetry, PostHog |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Web app | page views and actions |

**Effects**

| node | what |
| --- | --- |
| PostHog | product events |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Web app | Analytics proxy | events and exceptions | chiama | packages/lib/client-only/hooks/use-analytics.ts:28 | posthog.capture |
| 2 | Analytics proxy | PostHog | the same request | trasferisce | apps/remix/app/routes/_redirects+/ingest.$.tsx:34 | fetch(newUrl |
| 3 | Telemetry | PostHog | server-side events | trasferisce | packages/lib/server-only/analytics/capture-server-event.ts:72 | posthog.capture |

### Health check

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Render, Health endpoints, Database, Signing certificate file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Health endpoints | GET /api/health |

**Effects**

| node | what |
| --- | --- |
| Health endpoints | state of database and certificate |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Render | Health endpoints | probe | chiama | render.yaml:8 | /api/health |
| 2 | Database | Health endpoints | test query | legge | apps/remix/app/routes/api+/health.ts:18 | SELECT 1 |
| 3 | Signing certificate file | Health endpoints | certificate | legge | apps/remix/app/routes/api+/health.ts:25 | getCertificateStatus |

### Server logging

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Server, Log file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Server | any request |

**Effects**

| node | what |
| --- | --- |
| Log file | structured lines |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Server | Log file | log lines | scrive | packages/lib/utils/logger.ts:20 | pino/file |

### Language choice

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Command menu, Preference endpoints |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Command menu | change language |

**Effects**

| node | what |
| --- | --- |
| Preference endpoints | a cookie with the language |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Command menu | Preference endpoints | language | chiama | apps/remix/app/components/general/app-command-menu.tsx:874 | /api/locale |

### Support ticket

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Support, Account procedures, Account services, Plain |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Support | submit the ticket |

**Effects**

| node | what |
| --- | --- |
| Plain | a new thread |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Support | Account procedures | subject and message | chiama | apps/remix/app/components/forms/support-ticket-form.tsx:30 | profile.submitSupportTicket |
| 2 | Account procedures | Account services | ticket | chiama | packages/trpc/server/profile-router/router.ts:103 | submitSupportTicket({ |
| 3 | Account services | Plain | customer and thread | chiama | packages/lib/server-only/user/submit-support-ticket.ts:90 | plainClient.createThread |

### User administration

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Admin users, Admin procedures, Administration services, Account services, User, E-mail jobs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin users | create, save or disable a user |

**Effects**

| node | what |
| --- | --- |
| User | the changed account |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Admin users | Admin procedures | name, e-mail and roles | chiama | apps/remix/app/routes/_authenticated+/admin+/users.$id.tsx:80 | admin.user.update |
| 2 | Admin procedures | Administration services | changes | chiama | packages/trpc/server/admin-router/update-user.ts:19 | updateUser({ |
| 3 | Administration services | User | changed user | scrive | packages/lib/server-only/admin/update-user.ts:25 | prisma.user.update |
| 4 | Admin users | Admin procedures | user to disable | chiama | apps/remix/app/components/dialogs/admin-user-disable-dialog.tsx:34 | admin.user.disable |
| 5 | Admin procedures | Account services | user | chiama | packages/trpc/server/admin-router/disable-user.ts:28 | disableUser({ id }) |
| 6 | Admin procedures | E-mail jobs | new account notice | attiva | packages/trpc/server/admin-router/create-user.ts:23 | send.admin.user.created.email |

### Document resealing

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Admin documents, Admin procedures, Document sealing job |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin documents | reseal |

**Effects**

| node | what |
| --- | --- |
| Document sealing job | the PDF is built and signed again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Admin documents | Admin procedures | document | chiama | apps/remix/app/routes/_authenticated+/admin+/documents.$id.tsx:51 | admin.document.reseal |
| 2 | Admin procedures | Document sealing job | document | attiva | packages/trpc/server/admin-router/reseal-document.ts:33 | internal.seal-document |

### Site settings change

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Admin e-mail and site settings, Admin procedures, Administration services, Site setting, Web app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin e-mail and site settings | save |

**Effects**

| node | what |
| --- | --- |
| Web app | the banner is shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Admin e-mail and site settings | Admin procedures | banner or blocklist | chiama | apps/remix/app/components/general/admin-site-banner-section.tsx:62 | admin.updateSiteSetting |
| 2 | Admin procedures | Administration services | setting | chiama | packages/trpc/server/admin-router/update-site-setting.ts:18 | upsertSiteSetting({ |
| 3 | Administration services | Site setting | setting | scrive | packages/lib/server-only/site-settings/upsert-site-setting.ts:10 | siteSettings.upsert |
| 4 | Administration services | Web app | banner | legge | apps/remix/app/routes/_authenticated+/_layout.tsx:33 | getSiteSettings() |

### E-mail transport setup

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Admin e-mail and site settings, Admin procedures, E-mail transport, E-mail delivery |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin e-mail and site settings | create transport |

**Effects**

| node | what |
| --- | --- |
| E-mail delivery | e-mail of that plan leaves through it |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Admin e-mail and site settings | Admin procedures | transport settings | chiama | apps/remix/app/components/dialogs/email-transport-create-dialog.tsx:32 | admin.emailTransport.create |
| 2 | Admin procedures | E-mail transport | encrypted settings | scrive | packages/trpc/server/admin-router/email-transport/create-email-transport.ts:17 | emailTransport.create |
| 3 | E-mail transport | E-mail delivery | settings of the plan | legge | packages/lib/server-only/email/resolve-email-transport.ts:19 | emailTransport.findUnique |

### Subscription claim change

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale, dati |
| nodes | Admin organisations, Admin procedures, Subscription claim, Organisation jobs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin organisations | save a claim |

**Effects**

| node | what |
| --- | --- |
| Subscription claim | the plan and its copies |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Admin organisations | Admin procedures | limits and features | chiama | apps/remix/app/components/dialogs/claim-update-dialog.tsx:34 | admin.claims.update |
| 2 | Admin procedures | Subscription claim | claim of the plan | scrive | packages/trpc/server/admin-router/update-subscription-claim.ts:32 | subscriptionClaim.update |
| 3 | Admin procedures | Organisation jobs | claim to copy | attiva | packages/trpc/server/admin-router/update-subscription-claim.ts:48 | internal.backport-subscription-claims |
| 4 | Organisation jobs | Subscription claim | copies held by organisations | scrive | packages/lib/jobs/definitions/internal/backport-subscription-claims.handler.ts:23 | $executeRaw |

### Organisation deletion by an administrator

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale, operativo |
| nodes | Admin organisations, Admin procedures, Organisation jobs, Organisation and team services, Organisation record, Stripe |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin organisations | delete organisation |

**Effects**

| node | what |
| --- | --- |
| Organisation record | gone |
| Stripe | the subscription ends |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Admin organisations | Admin procedures | organisation | chiama | apps/remix/app/components/dialogs/admin-organisation-delete-dialog.tsx:59 | admin.organisation.delete |
| 2 | Admin procedures | Organisation jobs | organisation | attiva | packages/trpc/server/admin-router/delete-organisation.ts:47 | internal.admin-delete-organisation |
| 3 | Organisation jobs | Organisation and team services | organisation | chiama | packages/lib/jobs/definitions/internal/admin-delete-organisation.handler.ts:67 | deleteOrganisation({ organisation }) |
| 4 | Organisation and team services | Organisation record | deleted organisation | scrive | packages/lib/server-only/organisation/delete-organisation.ts:39 | tx.organisation.delete |
| 5 | Organisation and team services | Organisation jobs | subscription to end | attiva | packages/lib/server-only/organisation/delete-organisation.ts:48 | internal.cancel-organisation-subscription |
| 6 | Organisation jobs | Stripe | end of the subscription | chiama | packages/lib/jobs/definitions/internal/cancel-organisation-subscription.handler.ts:21 | stripe.subscriptions.update |

### Instance statistics view

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Admin statistics, Administration services, User, Licence check |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin statistics | opening of the page |

**Effects**

| node | what |
| --- | --- |
| Admin statistics | numbers of the instance |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Admin statistics | Administration services | request of the numbers | chiama | apps/remix/app/routes/_authenticated+/admin+/stats.tsx:48 | getUsersCount() |
| 2 | User | Administration services | count | legge | packages/lib/server-only/admin/get-users-stats.ts:6 | prisma.user.count() |
| 3 | Licence check | Admin statistics | cached licence | legge | apps/remix/app/routes/_authenticated+/admin+/stats.tsx:55 | getCachedLicense() |

### Growth numbers publication

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Growth statistics, User, Recipient record, Envelope, Stargrazer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Growth statistics | GET /growth/* |

**Effects**

| node | what |
| --- | --- |
| Growth statistics | JSON series |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Growth statistics | users by month | legge | apps/openpage-api/lib/growth/get-user-monthly-growth.ts:8 | .selectFrom('User') |
| 2 | Recipient record | Growth statistics | recipients who became users | legge | apps/openpage-api/lib/growth/get-signer-conversion.ts:8 | .selectFrom('Recipient') |
| 3 | Envelope | Growth statistics | completed documents by month | legge | apps/openpage-api/lib/growth/get-monthly-completed-document.ts:8 | kyselyPrisma.$kysely |
| 4 | Stargrazer | Growth statistics | customers by month | legge | apps/openpage-api/app/growth/total-customers/route.ts:5 | api/stats/stripe |

### Community numbers publication

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Community and GitHub statistics, GitHub, Stargrazer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Community and GitHub statistics | GET /community/* and /github/* |

**Effects**

| node | what |
| --- | --- |
| Community and GitHub statistics | JSON numbers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Community and GitHub statistics | repository numbers | legge | apps/openpage-api/app/github/stars/route.ts:4 | api.github.com |
| 2 | Stargrazer | Community and GitHub statistics | history of the numbers | legge | apps/openpage-api/app/community/total-stars/route.ts:5 | stargrazer-live |

### Documentation reading

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Documentation pages, Documentation endpoints, Plausible |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Documentation pages | opening of a page |

**Effects**

| node | what |
| --- | --- |
| Documentation pages | the page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Documentation pages | page | usa | apps/docs/src/app/docs/[[...slug]]/page.tsx:15 | PageProps<'/docs/[[...slug]]'> |
| 2 | Documentation pages | Plausible | page view | trasferisce | apps/docs/src/app/layout.tsx:33 | PlausibleProvider |
| 3 | Documentation pages | Documentation endpoints | pages to index | legge | apps/docs/src/app/api/search/route.ts:4 | createFromSource(source |

### E-mail template preview

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Template preview, E-mail delivery |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Template preview | change of a property |

**Effects**

| node | what |
| --- | --- |
| Template preview | the rendered e-mail |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Template preview | E-mail delivery | template, properties and language | chiama | packages/email/preview/app/routes/api.render.tsx:40 | renderEmailWithI18N(element |

### Development mail capture

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | E-mail delivery, Inbucket |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | E-mail delivery | any e-mail of a local run |

**Effects**

| node | what |
| --- | --- |
| Inbucket | a message to read in its page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | E-mail delivery | Inbucket | messages of a local run | trasferisce | .env.example:113 | NEXT_PRIVATE_SMTP_PORT=2500 |

### Build check

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Github Actions, Continuous integration, Container image, GitHub CodeQL |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Continuous integration | push or pull request on main |

**Effects**

| node | what |
| --- | --- |
| Container image | the image builds |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Continuous integration | push or pull request on main | attiva | .github/workflows/ci.yml:5 | push: |
| 2 | Continuous integration | Container image | source | attiva | .github/workflows/ci.yml:51 | ./docker/Dockerfile |
| 3 | Continuous integration | GitHub CodeQL | source | chiama | .github/workflows/codeql-analysis.yml:43 | codeql-action/analyze |

### End-to-end test run

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Github Actions, Continuous integration, End-to-end tests, Database, Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Continuous integration | push or pull request on main |

**Effects**

| node | what |
| --- | --- |
| End-to-end tests | seven shards of results |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Continuous integration | push or pull request on main | attiva | .github/workflows/e2e-tests.yml:3 | push: |
| 2 | Continuous integration | Database | migrations and seed | scrive | .github/workflows/e2e-tests.yml:82 | npm run prisma:seed |
| 3 | Continuous integration | End-to-end tests | shard | attiva | .github/workflows/e2e-tests.yml:85 | npm run test:e2e -w @documenso/app-tests |
| 4 | End-to-end tests | Server | start and requests | chiama | packages/app-tests/package.json:10 | start-server-and-test |

### Release publication

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Github Actions, Release workflows, Container image, Docker Hub, GitHub Container Registry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Release workflows | a tag, then a push to release |

**Effects**

| node | what |
| --- | --- |
| Docker Hub | the published image |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Release workflows | tag | attiva | .github/workflows/deploy.yml:5 | tags: |
| 2 | Release workflows | Github Actions | release branch | trasferisce | .github/workflows/deploy.yml:25 | git push origin release |
| 3 | Github Actions | Release workflows | push to the release branch | attiva | .github/workflows/publish.yml:5 | branches: ['release'] |
| 4 | Release workflows | Container image | source at the tag | attiva | .github/workflows/publish.yml:57 | ./docker/Dockerfile |
| 5 | Release workflows | Docker Hub | images and manifests | trasferisce | .github/workflows/publish.yml:70 | docker push --all-tags |
| 6 | Release workflows | GitHub Container Registry | images and manifests | trasferisce | .github/workflows/publish.yml:75 | ghcr.io/documenso/documenso |

### Translation exchange

| field | value |
| --- | --- |
| area | development and release |
| types | devops |
| nodes | Github Actions, Translation workflows, Crowdin |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Translation workflows | every two hours |
| evento del repository | Translation workflows | push to main |

**Effects**

| node | what |
| --- | --- |
| Translation workflows | a pull request with the translations |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Translation workflows | schedule | attiva | .github/workflows/translations-pull.yml:7 | cron |
| 2 | Translation workflows | Crowdin | source messages | trasferisce | .github/workflows/translations-upload.yml:87 | crowdin/github-action |
| 3 | Crowdin | Translation workflows | translated catalogues | trasferisce | .github/workflows/translations-pull.yml:42 | download_translations: true |

### Self-hosted start

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Container image, Database, Server, Render, Railway |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Container image | the container starts |

**Effects**

| node | what |
| --- | --- |
| Server | the server listens |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Container image | Database | migrations | scrive | docker/start.sh:31 | prisma migrate deploy |
| 2 | Container image | Server | start | attiva | docker/start.sh:34 | node build/server/main.js |
| 3 | Render | Server | migrations and start | attiva | render.yaml:7 | turbo run start |
| 4 | Railway | Container image | build from source | attiva | railway.toml:4 | /docker/Dockerfile |

### Document content copies

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Document data, AWS S3, Azure Blob Storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Document data | a file is stored |

**Effects**

| node | what |
| --- | --- |
| Document data | bytes in the row or the key of the object |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Document data | AWS S3 | PDF of an envelope, when S3 holds the bytes | stessa informazione | packages/lib/universal/upload/put-file.server.ts:94 | putFileInObjectStorage |
| 2 | Document data | Azure Blob Storage | PDF of an envelope, when Azure holds the bytes | stessa informazione | packages/lib/universal/upload/put-file.server.ts:95 | azure-blob |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | yes |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | yes |
| amministrazione | yes |
| esercizio | yes |
| development and release | yes |

| kind | path | manifest |
| --- | --- | --- |
| npm-package | . | package.json |
| npm-package | apps/docs | apps/docs/package.json |
| npm-package | apps/openpage-api | apps/openpage-api/package.json |
| npm-package | apps/remix | apps/remix/package.json |
| npm-package | packages/api | packages/api/package.json |
| npm-package | packages/app-tests | packages/app-tests/package.json |
| npm-package | packages/assets | packages/assets/package.json |
| npm-package | packages/auth | packages/auth/package.json |
| npm-package | packages/ee | packages/ee/package.json |
| npm-package | packages/email | packages/email/package.json |
| npm-package | packages/lib | packages/lib/package.json |
| npm-package | packages/prisma | packages/prisma/package.json |
| npm-package | packages/signing | packages/signing/package.json |
| npm-package | packages/tailwind-config | packages/tailwind-config/package.json |
| npm-package | packages/trpc | packages/trpc/package.json |
| npm-package | packages/tsconfig | packages/tsconfig/package.json |
| npm-package | packages/ui | packages/ui/package.json |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | workspaces | languages | toolchains | technologies | start | test | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| @documenso/root | support | workspace |  | no | . | npm | package.json | package-lock.json | apps/*, packages/* | javascript, typescript, shell | `[{"tool": "npm", "version": "11.19.1", "declared_in": "package.json"}, {"tool": "npm", "version": ">=11.17.0", "declared_in": "package.json"}, {"tool": "node", "version": ">=24.0.0", "declared_in": "package.json"}, {"tool": "node", "version": "24-alpine3.23", "declared_in": "docker/Dockerfile"}, {"tool": "node", "version": "v24.x", "declared_in": ".github/actions/node-install/action.yml"}]` | npm, nodejs, turborepo, typescript, biomejs, react, react-dom, radixui, zod, prisma, trpc, ts-rest, inngest, playwright, vite, esbuild, posthog, vercel.ai, gcp.vertex, cloudflare.turnstile, docker, docker-compose, github.actions, crowdin, dependabot | `{"command": "turbo run start --filter=@documenso/remix --filter=@documenso/docs --filter=@documenso/openpage-api", "declared_in": "package.json", "port": null}` |  | npm workspace root that holds the apps and packages, with turbo scripts for development, database setup, translations and the end-to-end run. |
| @documenso/docs | support | docs |  | no | apps/docs | npm | apps/docs/package.json |  |  | typescript, mdx, css | `[{"tool": "typescript", "version": "^5.9.3", "declared_in": "apps/docs/package.json"}]` | nextjs, react, react-dom, fumadocs, tailwind, typescript, lucideicons, plausible | `{"command": "next dev", "declared_in": "apps/docs/package.json", "port": null}` |  | Next.js and Fumadocs documentation site of Documenso. |
| @documenso/openpage-api | module | service |  | yes | apps/openpage-api | npm | apps/openpage-api/package.json |  |  | typescript | `[{"tool": "typescript", "version": "5.6.2", "declared_in": "apps/openpage-api/package.json"}]` | nextjs, typescript, kysely | `{"command": "next dev -p 3003", "declared_in": "apps/openpage-api/package.json", "port": 3003}` |  | Next.js API that serves Documenso's public open-page statistics on port 3003. |
| @documenso/remix | module | app | web | yes | apps/remix | npm | apps/remix/package.json |  |  | typescript, javascript, css, shell | `[{"tool": "typescript", "version": "5.6.2", "declared_in": "apps/remix/package.json"}]` | reactrouterdom, react, react-dom, honojs, vite, rollup, babel, esbuild, tailwind, typescript, trpc, lucideicons, reacticons, posthog, stripe | `{"command": "react-router dev", "declared_in": "apps/remix/package.json", "port": 3000}` |  | The Documenso web application: React Router pages served with a Hono server for signing documents. |
| @documenso/api | module | library |  | no | packages/api | npm | packages/api/package.json |  |  | typescript |  | ts-rest, zod, honojs, openapi, typescript |  |  | ts-rest contract and Hono handlers of Documenso's public REST API, mounted in the server. |
| @documenso/app-tests | support | test |  | no | packages/app-tests | npm | packages/app-tests/package.json |  |  | typescript |  | playwright, typescript |  | `{"command": "playwright test", "declared_in": "packages/app-tests/package.json", "needs": "a running server with a seeded database"}` | Playwright end-to-end tests that drive the web app, its API and tRPC routes against a seeded database. |
| @documenso/assets | support | config |  | no | packages/assets | npm | packages/assets/package.json |  |  |  |  |  |  |  | Shared static files: images, fonts, icons and PDF fixtures. |
| @documenso/auth | module | library |  | no | packages/auth | npm | packages/auth/package.json |  |  | typescript |  | honojs, zod, typescript |  |  | Hono authentication routes and session handling, including email, passkey and OAuth/OIDC sign-in. |
| @documenso/ee | module | library |  | no | packages/ee | npm | packages/ee/package.json |  |  | typescript |  | aws, aws.ses, honojs, react, zod, stripe, typescript |  |  | Enterprise-edition server code: billing with Stripe, licensing and qualified remote signing. |
| @documenso/email | module | library |  | no | packages/email | npm | packages/email/package.json |  |  | typescript, javascript, css |  | reactemail, react, resend, mailchannels, tailwind, reactrouterdom, vite, typescript | `{"command": "react-router dev --config preview/vite.config.ts", "declared_in": "packages/email/package.json", "port": 3002}` |  | React Email templates, renderer and mail transports that send Documenso's e-mails, with a preview app. |
| @documenso/lib | module | library |  | no | packages/lib | npm | packages/lib/package.json |  |  | typescript |  | typescript, react, zod, kysely, bullmq, redis, inngest, honojs, playwright, vitest, stripe, posthog, plain, aws, aws.s3, aws.cloudfront, aws.ses, azure.blobstorage, vercel.ai, gcp.vertex |  | `{"command": "vitest run", "declared_in": "packages/lib/package.json"}` | Core server and client library of Documenso: documents, envelopes, jobs, PDF handling and shared utilities. |
| @documenso/prisma | module | library |  | no | packages/prisma | npm | packages/prisma/package.json |  |  | typescript, prisma, sql | `[{"tool": "typescript", "version": "5.6.2", "declared_in": "packages/prisma/package.json"}]` | prisma, kysely, zod, postgresql, typescript |  |  | Prisma schema, migrations, generated client and seed scripts of the Postgres database. |
| @documenso/signing | module | library |  | no | packages/signing | npm | packages/signing/package.json |  |  | typescript |  | gcp.kms, gcp.secretmanager, vitest, typescript |  | `{"command": "vitest", "declared_in": "packages/signing/package.json", "needs": "nothing to run: the package has no test file and does not declare vitest"}` | PDF signing transports: local certificate and Google Cloud KMS signing. |
| @documenso/tailwind-config | support | config |  | no | packages/tailwind-config | npm | packages/tailwind-config/package.json |  |  | javascript, typescript |  | tailwind, typescript |  |  | Shared Tailwind CSS preset of the workspace. |
| @documenso/trpc | module | library |  | no | packages/trpc | npm | packages/trpc/package.json |  |  | typescript |  | trpc, ts-rest, zod, react, openapi, typescript |  |  | tRPC routers and client of the web app's internal API. |
| @documenso/tsconfig | support | config |  | no | packages/tsconfig | npm | packages/tsconfig/package.json |  |  | typescript |  | typescript |  |  | Shared TypeScript configurations of the workspace. |
| @documenso/ui | module | library |  | no | packages/ui | npm | packages/ui/package.json |  |  | typescript, javascript, css | `[{"tool": "typescript", "version": "5.6.2", "declared_in": "packages/ui/package.json"}]` | react, react-dom, radixui, tailwind, shadcn, lucideicons, zod, trpc, typescript |  |  | Shared React UI components built on Radix UI and Tailwind. |

## 7. Edges between modules

| kind | from | to | at | via |
| --- | --- | --- | --- | --- |
| dependency | @documenso/root | @documenso/prisma | package.json:107 | npm workspace dependency |
| dependency | @documenso/openpage-api | @documenso/prisma | apps/openpage-api/package.json:13 | npm workspace dependency |
| dependency | @documenso/remix | @documenso/api | apps/remix/package.json:18 | npm workspace dependency |
| dependency | @documenso/remix | @documenso/assets | apps/remix/package.json:19 | npm workspace dependency |
| dependency | @documenso/remix | @documenso/auth | apps/remix/package.json:20 | npm workspace dependency |
| dependency | @documenso/remix | @documenso/ee | apps/remix/package.json:21 | npm workspace dependency |
| dependency | @documenso/remix | @documenso/lib | apps/remix/package.json:22 | npm workspace dependency |
| dependency | @documenso/remix | @documenso/prisma | apps/remix/package.json:23 | npm workspace dependency |
| dependency | @documenso/remix | @documenso/tailwind-config | apps/remix/package.json:24 | npm workspace dependency |
| dependency | @documenso/remix | @documenso/trpc | apps/remix/package.json:25 | npm workspace dependency |
| dependency | @documenso/remix | @documenso/ui | apps/remix/package.json:26 | npm workspace dependency |
| dependency | @documenso/api | @documenso/lib | packages/api/package.json:16 | npm workspace dependency |
| dependency | @documenso/api | @documenso/prisma | packages/api/package.json:17 | npm workspace dependency |
| dependency | @documenso/api | @documenso/ee | packages/api/v1/implementation.ts:1 | import without a declared dependency |
| dependency | @documenso/api | @documenso/remix | packages/api/hono.ts:9 | type import without a declared dependency |
| dependency | @documenso/api | @documenso/trpc | packages/api/v1/contract.ts:4 | import without a declared dependency |
| dependency | @documenso/app-tests | @documenso/lib | packages/app-tests/package.json:15 | npm workspace dependency |
| dependency | @documenso/app-tests | @documenso/prisma | packages/app-tests/package.json:16 | npm workspace dependency |
| http | @documenso/app-tests | @documenso/remix | packages/app-tests/package.json:10 | start-server-and-test starts the server on http://localhost:3000 and the tests call it |
| dependency | @documenso/app-tests | @documenso/auth | packages/app-tests/e2e/api/v2/unauthorized-api-access/api-access-content-image.spec.ts:1 | import without a declared dependency |
| dependency | @documenso/app-tests | @documenso/trpc | packages/app-tests/e2e/api/trpc/create-embedding-envelope-contents.spec.ts:13 | import without a declared dependency |
| dependency | @documenso/app-tests | @documenso/ee | packages/app-tests/e2e/envelopes/envelope-contents-tsp-anchors-on-send.spec.ts:1 | import without a declared dependency |
| dependency | @documenso/app-tests | @documenso/ui | packages/app-tests/constants/field-meta-pdf.ts:5 | import without a declared dependency |
| dependency | @documenso/auth | @documenso/lib | packages/auth/package.json:11 | npm workspace dependency |
| dependency | @documenso/auth | @documenso/prisma | packages/auth/package.json:12 | npm workspace dependency |
| dependency | @documenso/auth | @documenso/ee | packages/auth/server/lib/utils/handle-oauth-organisation-callback-url.ts:1 | import without a declared dependency |
| dependency | @documenso/ee | @documenso/lib | packages/ee/package.json:17 | npm workspace dependency |
| dependency | @documenso/ee | @documenso/prisma | packages/ee/package.json:18 | npm workspace dependency |
| dependency | @documenso/ee | @documenso/auth | packages/ee/server-only/lib/link-organisation-account.ts:1 | import without a declared dependency |
| dependency | @documenso/ee | @documenso/email | packages/ee/server-only/lib/send-organisation-account-link-confirmation-email.ts:1 | import without a declared dependency |
| dependency | @documenso/email | @documenso/tailwind-config | packages/email/package.json:21 | npm workspace dependency |
| dependency | @documenso/email | @documenso/tsconfig | packages/email/package.json:28 | npm workspace dependency |
| dependency | @documenso/email | @documenso/lib | packages/email/mailer.ts:1 | import without a declared dependency |
| dependency | @documenso/lib | @documenso/assets | packages/lib/package.json:27 | npm workspace dependency |
| dependency | @documenso/lib | @documenso/email | packages/lib/package.json:28 | npm workspace dependency |
| dependency | @documenso/lib | @documenso/prisma | packages/lib/package.json:29 | npm workspace dependency |
| dependency | @documenso/lib | @documenso/signing | packages/lib/package.json:30 | npm workspace dependency |
| dependency | @documenso/lib | @documenso/auth | packages/lib/client-only/hooks/use-embed-popup-auth.ts:1 | import without a declared dependency |
| dependency | @documenso/lib | @documenso/ee | packages/lib/jobs/definitions/internal/seal-document.handler.ts:3 | import without a declared dependency |
| dependency | @documenso/lib | @documenso/trpc | packages/lib/client-only/hooks/use-copy-share-link.ts:1 | import without a declared dependency |
| dependency | @documenso/lib | @documenso/ui | packages/lib/advanced-fields-validation/validate-checkbox.ts:1 | import without a declared dependency |
| dependency | @documenso/lib | @documenso/remix | packages/lib/universal/upload/put-file.ts:1 | type import without a declared dependency |
| dependency | @documenso/prisma | @documenso/lib | packages/prisma/seed/initial-seed.ts:12 | import without a declared dependency |
| dependency | @documenso/prisma | @documenso/trpc | packages/prisma/seed/analytics-seed.ts:6 | import without a declared dependency |
| dependency | @documenso/prisma | @documenso/app-tests | packages/prisma/seed/initial-seed.ts:8 | import without a declared dependency |
| dependency | @documenso/signing | @documenso/tsconfig | packages/signing/package.json:20 | npm workspace dependency |
| dependency | @documenso/signing | @documenso/lib | packages/signing/helpers/tsa.ts:1 | import without a declared dependency |
| dependency | @documenso/trpc | @documenso/lib | packages/trpc/package.json:11 | npm workspace dependency |
| dependency | @documenso/trpc | @documenso/prisma | packages/trpc/package.json:12 | npm workspace dependency |
| dependency | @documenso/trpc | @documenso/auth | packages/trpc/server/context.ts:1 | import without a declared dependency |
| dependency | @documenso/trpc | @documenso/ee | packages/trpc/server/admin-router/create-stripe-customer.ts:1 | import without a declared dependency |
| dependency | @documenso/trpc | @documenso/remix | packages/trpc/server/context.ts:8 | type import without a declared dependency |
| dependency | @documenso/ui | @documenso/tailwind-config | packages/ui/package.json:18 | npm workspace dependency |
| dependency | @documenso/ui | @documenso/tsconfig | packages/ui/package.json:19 | npm workspace dependency |
| dependency | @documenso/ui | @documenso/lib | packages/ui/package.json:27 | npm workspace dependency |
| dependency | @documenso/ui | @documenso/ee | packages/ui/primitives/document-flow/add-signers.tsx:1 | import without a declared dependency |
| dependency | @documenso/ui | @documenso/trpc | packages/ui/components/document/document-share-button.tsx:5 | import without a declared dependency |
| config | @documenso/tailwind-config | @documenso/tsconfig | packages/tailwind-config/tsconfig.json:2 | tsconfig extends |
| config | @documenso/api | @documenso/tsconfig | packages/api/tsconfig.json:2 | tsconfig extends |
| config | @documenso/app-tests | @documenso/tsconfig | packages/app-tests/tsconfig.json:2 | tsconfig extends |
| config | @documenso/auth | @documenso/tsconfig | packages/auth/tsconfig.json:2 | tsconfig extends |
| config | @documenso/ee | @documenso/tsconfig | packages/ee/tsconfig.json:2 | tsconfig extends |
| config | @documenso/lib | @documenso/tsconfig | packages/lib/tsconfig.json:2 | tsconfig extends |
| config | @documenso/prisma | @documenso/tsconfig | packages/prisma/tsconfig.json:2 | tsconfig extends |
| config | @documenso/trpc | @documenso/tsconfig | packages/trpc/tsconfig.json:2 | tsconfig extends |

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
|  | database | packages/prisma/schema.prisma, docker/development/compose.yml, docker/production/compose.yml, docker/testing/compose.yml, render.yaml | postgresql | packages/prisma/index.ts::PrismaClient |  |
|  | coda | docker/development/compose.yml, packages/lib/package.json | redis | packages/lib/jobs/client/bullmq.ts::BullMQJobProvider |  |
|  | coda | packages/lib/package.json, package.json | inngest | packages/lib/jobs/client/inngest.ts::InngestJobProvider |  |
| SMTP server | servizio o API | .env.example |  | packages/email/mailer.ts:93, packages/email/mailer.ts:82, packages/email/transports/build-transport.ts:26, packages/email/transports/build-transport.ts:37 |  |
|  | servizio o API | packages/email/package.json, .env.example | resend | packages/email/mailer.ts:70, packages/email/transports/build-transport.ts:19 |  |
|  | servizio o API | .env.example | mailchannels | packages/email/transports/mailchannels.ts::MailChannelsTransport |  |
|  | servizio o API | packages/ee/package.json, packages/lib/package.json, .env.example | aws.ses | packages/ee/server-only/lib/create-email-domain.ts:24, packages/ee/server-only/lib/verify-email-domain.ts:23, packages/ee/server-only/lib/delete-email-domain.ts:34, packages/ee/server-only/lib/reregister-email-domain.ts:46 |  |
|  | servizio o API | packages/lib/package.json, .env.example | aws.s3 | packages/lib/universal/upload/providers/s3-provider.ts::S3Provider |  |
|  | servizio o API | packages/lib/package.json | aws.cloudfront | packages/lib/universal/upload/providers/s3-provider.ts:78 |  |
|  | servizio o API | packages/lib/package.json | azure.blobstorage | packages/lib/universal/upload/providers/azure-blob-provider.ts::AzureBlobProvider |  |
|  | autenticazione | .env.example, packages/auth/server/config.ts | google.oauth | packages/auth/server/config.ts::GoogleAuthOptions |  |
|  | autenticazione | .env.example, packages/auth/server/config.ts | microsoft.oauth | packages/auth/server/config.ts::MicrosoftAuthOptions |  |
| OpenID Connect provider | autenticazione | .env.example, packages/auth/server/config.ts |  | packages/auth/server/config.ts::OidcAuthOptions, packages/auth/server/lib/utils/open-id.ts:19 |  |
|  | servizio o API | package.json, .env.example | cloudflare.turnstile | packages/lib/server-only/captcha/verify-captcha.ts:59, apps/remix/app/components/forms/signin.tsx:390, apps/remix/app/components/forms/signup.tsx:344 |  |
|  | servizio o API | packages/signing/package.json | gcp.kms | packages/signing/transports/google-cloud.ts:72 |  |
|  | servizio o API | packages/signing/package.json | gcp.secretmanager | packages/signing/transports/google-cloud.ts:34 |  |
| Trust service provider | servizio o API | .env.example |  | packages/ee/server-only/signing/csc/client/http.ts::cscJsonPost, packages/ee/server-only/signing/csc/client/oauth.ts::createCscOAuthClient |  |
| Timestamp authority | servizio o API | .env.example |  | packages/signing/helpers/tsa.ts::getTimestampAuthority |  |
|  | servizio o API | packages/lib/package.json, .env.example | stripe | packages/lib/server-only/stripe/index.ts::stripe |  |
|  | servizio o API | package.json, apps/remix/package.json, packages/lib/package.json | posthog | apps/remix/app/entry.client.tsx:43, apps/remix/app/routes/_redirects+/ingest.$.tsx:34, packages/lib/server-only/analytics/capture-server-event.ts:28, packages/lib/server-only/telemetry/telemetry-client.ts:97 |  |
|  | servizio o API | apps/docs/package.json | plausible | apps/docs/src/app/layout.tsx:33 |  |
|  | servizio o API | package.json, packages/lib/package.json, .env.example | gcp.vertex | packages/lib/server-only/ai/google.ts::vertex |  |
|  | servizio o API | docker/development/compose.yml, docker/development/Dockerfile.gotenberg | gotenberg | packages/lib/server-only/document-conversion/gotenberg.ts::convertDocxToPdfViaGotenberg |  |
|  | servizio o API | turbo.json | browserless | packages/lib/server-only/htmltopdf/get-certificate-pdf.ts:37, packages/lib/server-only/htmltopdf/get-audit-logs-pdf.ts:37 |  |
|  | servizio o API | packages/lib/package.json, .env.example | plain | packages/lib/plain/client.ts::plainClient |  |
| Documenso licence server | servizio o API | packages/lib/server-only/license/license-client.ts |  | packages/lib/server-only/license/license-client.ts:159 | https://license.documenso.com |
|  | servizio o API | packages/api/hono.ts | zapier | packages/api/hono.ts:25 |  |
| Webhook receiver | servizio o API | packages/prisma/schema.prisma |  | packages/lib/server-only/webhooks/execute-webhook-call.ts:33 |  |
|  | servizio o API | packages/lib/universal/generate-twitter-intent.ts | twitter | packages/ui/components/document/document-share-button.tsx:107 |  |
|  | servizio o API | apps/openpage-api/app/github/stars/route.ts | github | apps/openpage-api/app/github/stars/route.ts:4, apps/openpage-api/app/github/forks/route.ts:4, apps/openpage-api/app/github/issues/route.ts:4, apps/openpage-api/app/github/prs/route.ts:4 | https://api.github.com/repos/documenso/documenso |
| Stargrazer | servizio o API | apps/openpage-api/app/community/total-stars/route.ts |  | apps/openpage-api/app/community/total-forks/route.ts:5, apps/openpage-api/app/community/total-issues/route.ts:5, apps/openpage-api/app/community/total-prs/route.ts:5, apps/openpage-api/app/community/total-stars/route.ts:5, apps/openpage-api/app/growth/total-customers/route.ts:5 | https://stargrazer-live.onrender.com/api/stats |
|  | servizio o API | docker/development/compose.yml, docker/testing/compose.yml | inbucket |  |  |
|  | servizio o API | .github/workflows/ci.yml | github.actions |  |  |
|  | servizio o API | .github/workflows/codeql-analysis.yml | github.codeql |  |  |
|  | servizio o API | .github/workflows/publish.yml | docker-hub |  |  |
| GitHub Container Registry | servizio o API | .github/workflows/publish.yml |  |  |  |
|  | servizio o API | crowdin.yml, .github/workflows/translations-pull.yml | crowdin |  |  |
|  | servizio o API | render.yaml | render |  |  |
|  | servizio o API | railway.toml | railway |  |  |
|  | servizio o API | .gitpod.yml | gitpod |  |  |

## 9. Entry points

### route

| kind | module | method | path | handler | at | literal | note | procedure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| mount | @documenso/remix | ALL | /api/auth/* | packages/auth/server/index.ts::auth | apps/remix/server/router.ts:123 |  |  |  |
|  | @documenso/auth | GET | /api/auth/csrf | packages/auth/server/index.ts:32 | packages/auth/server/index.ts:32 | /csrf |  |  |
|  | @documenso/auth | GET | /api/auth/session | packages/auth/server/routes/session.ts:8 | packages/auth/server/routes/session.ts:8 | /session |  |  |
|  | @documenso/auth | GET | /api/auth/sessions | packages/auth/server/routes/session.ts:13 | packages/auth/server/routes/session.ts:13 | /sessions |  |  |
|  | @documenso/auth | GET | /api/auth/session-json | packages/auth/server/routes/session.ts:18 | packages/auth/server/routes/session.ts:18 | /session-json |  |  |
|  | @documenso/auth | POST | /api/auth/signout | packages/auth/server/routes/sign-out.ts:15 | packages/auth/server/routes/sign-out.ts:15 | /signout |  |  |
|  | @documenso/auth | POST | /api/auth/signout-all | packages/auth/server/routes/sign-out.ts:44 | packages/auth/server/routes/sign-out.ts:44 | /signout-all |  |  |
|  | @documenso/auth | POST | /api/auth/signout-session | packages/auth/server/routes/sign-out.ts:86 | packages/auth/server/routes/sign-out.ts:86 | /signout-session |  |  |
|  | @documenso/auth | GET | /api/auth/accounts | packages/auth/server/routes/account.ts:11 | packages/auth/server/routes/account.ts:11 | /accounts |  |  |
|  | @documenso/auth | DELETE | /api/auth/account/:accountId | packages/auth/server/routes/account.ts:19 | packages/auth/server/routes/account.ts:19 | /account/:accountId |  |  |
|  | @documenso/auth | GET | /api/auth/callback/oidc | packages/auth/server/routes/callback.ts:17 | packages/auth/server/routes/callback.ts:17 | /oidc |  |  |
|  | @documenso/auth | GET | /api/auth/callback/oidc/org/:orgUrl | packages/auth/server/routes/callback.ts:22 | packages/auth/server/routes/callback.ts:22 | /oidc/org/:orgUrl |  |  |
|  | @documenso/auth | GET | /api/auth/callback/google | packages/auth/server/routes/callback.ts:47 | packages/auth/server/routes/callback.ts:47 | /google |  |  |
|  | @documenso/auth | GET | /api/auth/callback/microsoft | packages/auth/server/routes/callback.ts:52 | packages/auth/server/routes/callback.ts:52 | /microsoft |  |  |
|  | @documenso/auth | POST | /api/auth/oauth/authorize/google | packages/auth/server/routes/oauth.ts:18 | packages/auth/server/routes/oauth.ts:18 | /authorize/google |  |  |
|  | @documenso/auth | POST | /api/auth/oauth/authorize/microsoft | packages/auth/server/routes/oauth.ts:31 | packages/auth/server/routes/oauth.ts:31 | /authorize/microsoft |  |  |
|  | @documenso/auth | POST | /api/auth/oauth/authorize/oidc | packages/auth/server/routes/oauth.ts:44 | packages/auth/server/routes/oauth.ts:44 | /authorize/oidc |  |  |
|  | @documenso/auth | POST | /api/auth/oauth/authorize/oidc/org/:orgUrl | packages/auth/server/routes/oauth.ts:56 | packages/auth/server/routes/oauth.ts:56 | /authorize/oidc/org/:orgUrl |  |  |
|  | @documenso/auth | POST | /api/auth/email-password/authorize | packages/auth/server/routes/email-password.ts:66 | packages/auth/server/routes/email-password.ts:66 | /authorize |  |  |
|  | @documenso/auth | POST | /api/auth/email-password/signup | packages/auth/server/routes/email-password.ts:192 | packages/auth/server/routes/email-password.ts:192 | /signup |  |  |
|  | @documenso/auth | POST | /api/auth/email-password/update-password | packages/auth/server/routes/email-password.ts:251 | packages/auth/server/routes/email-password.ts:251 | /update-password |  |  |
|  | @documenso/auth | POST | /api/auth/email-password/verify-email | packages/auth/server/routes/email-password.ts:313 | packages/auth/server/routes/email-password.ts:313 | /verify-email |  |  |
|  | @documenso/auth | POST | /api/auth/email-password/resend-verify-email | packages/auth/server/routes/email-password.ts:345 | packages/auth/server/routes/email-password.ts:345 | /resend-verify-email |  |  |
|  | @documenso/auth | POST | /api/auth/email-password/forgot-password | packages/auth/server/routes/email-password.ts:375 | packages/auth/server/routes/email-password.ts:375 | /forgot-password |  |  |
|  | @documenso/auth | POST | /api/auth/email-password/reset-password | packages/auth/server/routes/email-password.ts:412 | packages/auth/server/routes/email-password.ts:412 | /reset-password |  |  |
|  | @documenso/auth | POST | /api/auth/email-password/2fa/setup | packages/auth/server/routes/email-password.ts:477 | packages/auth/server/routes/email-password.ts:477 | /2fa/setup |  |  |
|  | @documenso/auth | POST | /api/auth/email-password/2fa/enable | packages/auth/server/routes/email-password.ts:494 | packages/auth/server/routes/email-password.ts:494 | /2fa/enable |  |  |
|  | @documenso/auth | POST | /api/auth/email-password/2fa/disable | packages/auth/server/routes/email-password.ts:540 | packages/auth/server/routes/email-password.ts:540 | /2fa/disable |  |  |
|  | @documenso/auth | POST | /api/auth/email-password/2fa/view-recovery-codes | packages/auth/server/routes/email-password.ts:586 | packages/auth/server/routes/email-password.ts:586 | /2fa/view-recovery-codes |  |  |
|  | @documenso/auth | POST | /api/auth/embed/start | packages/auth/server/routes/embed.ts:104 | packages/auth/server/routes/embed.ts:104 | /start |  |  |
|  | @documenso/auth | GET | /api/auth/embed/complete | packages/auth/server/routes/embed.ts:187 | packages/auth/server/routes/embed.ts:187 | /complete |  |  |
|  | @documenso/auth | POST | /api/auth/embed/redeem | packages/auth/server/routes/embed.ts:214 | packages/auth/server/routes/embed.ts:214 | /redeem |  |  |
|  | @documenso/auth | POST | /api/auth/passkey/authorize | packages/auth/server/routes/passkey.ts:25 | packages/auth/server/routes/passkey.ts:25 | /authorize |  |  |
|  | @documenso/auth | POST | /api/auth/two-factor/setup | packages/auth/server/routes/two-factor.ts:23 | packages/auth/server/routes/two-factor.ts:23 | /setup |  |  |
|  | @documenso/auth | POST | /api/auth/two-factor/enable | packages/auth/server/routes/two-factor.ts:40 | packages/auth/server/routes/two-factor.ts:40 | /enable |  |  |
|  | @documenso/auth | POST | /api/auth/two-factor/disable | packages/auth/server/routes/two-factor.ts:78 | packages/auth/server/routes/two-factor.ts:78 | /disable |  |  |
|  | @documenso/auth | POST | /api/auth/two-factor/view-recovery-codes | packages/auth/server/routes/two-factor.ts:115 | packages/auth/server/routes/two-factor.ts:115 | /view-recovery-codes |  |  |
|  | @documenso/remix | POST | /api/files/upload-pdf | apps/remix/server/api/files/files.ts:32 | apps/remix/server/api/files/files.ts:32 | /upload-pdf |  |  |
|  | @documenso/remix | GET | /api/files/envelope/:envelopeId/envelopeItem/:envelopeItemId | apps/remix/server/api/files/files.ts:66 | apps/remix/server/api/files/files.ts:66 | /envelope/:envelopeId/envelopeItem/:envelopeItemId |  |  |
|  | @documenso/remix | GET | /api/files/envelope/:envelopeId/envelopeItem/:envelopeItemId/download/:version? | apps/remix/server/api/files/files.ts:141 | apps/remix/server/api/files/files.ts:141 | /envelope/:envelopeId/envelopeItem/:envelopeItemId/download/:version? |  |  |
|  | @documenso/remix | GET | /api/files/token/:token/envelopeItem/:envelopeItemId | apps/remix/server/api/files/files.ts:242 | apps/remix/server/api/files/files.ts:242 | /token/:token/envelopeItem/:envelopeItemId |  |  |
|  | @documenso/remix | GET | /api/files/token/:token/envelopeItem/:envelopeItemId/download/:version? | apps/remix/server/api/files/files.ts:294 | apps/remix/server/api/files/files.ts:294 | /token/:token/envelopeItem/:envelopeItemId/download/:version? |  |  |
|  | @documenso/remix | GET | /api/files/envelope/:envelopeId/envelopeItem/:envelopeItemId/dataId/:documentDataId/:version/item.pdf | apps/remix/server/api/files/routes/get-envelope-item-pdf.ts:31 | apps/remix/server/api/files/routes/get-envelope-item-pdf.ts:32 | /envelope/:envelopeId/envelopeItem/:envelopeItemId/dataId/:documentDataId/:version/item.pdf |  |  |
|  | @documenso/remix | GET | /api/files/token/:token/envelope/:envelopeId/envelopeItem/:envelopeItemId/dataId/:documentDataId/:version/item.pdf | apps/remix/server/api/files/routes/get-envelope-item-pdf-by-token.ts:23 | apps/remix/server/api/files/routes/get-envelope-item-pdf-by-token.ts:24 | /token/:token/envelope/:envelopeId/envelopeItem/:envelopeItemId/dataId/:documentDataId/:version/item.pdf |  |  |
|  | @documenso/remix | GET | /api/files/envelope/:envelopeId/dataContent/:dataContentId/image | apps/remix/server/api/files/routes/get-data-content-image.ts:26 | apps/remix/server/api/files/routes/get-data-content-image.ts:27 | /envelope/:envelopeId/dataContent/:dataContentId/image |  |  |
|  | @documenso/remix | GET | /api/files/token/:token/envelope/:envelopeId/dataContent/:dataContentId/image | apps/remix/server/api/files/routes/get-data-content-image-by-token.ts:18 | apps/remix/server/api/files/routes/get-data-content-image-by-token.ts:19 | /token/:token/envelope/:envelopeId/dataContent/:dataContentId/image |  |  |
|  | @documenso/remix | POST | /api/ai/detect-recipients | apps/remix/server/api/ai/detect-recipients.ts::detectRecipientsRoute | apps/remix/server/api/ai/route.ts:8 | /detect-recipients |  |  |
|  | @documenso/remix | POST | /api/ai/detect-fields | apps/remix/server/api/ai/detect-fields.ts::detectFieldsRoute | apps/remix/server/api/ai/route.ts:9 | /detect-fields |  |  |
|  | @documenso/ee | GET | /api/csc/oauth/authorize | packages/ee/server-only/signing/csc/hono/oauth-authorize.ts::cscOAuthAuthorizeRoute | packages/ee/server-only/signing/csc/hono/index.ts:21 | /oauth/authorize |  |  |
|  | @documenso/ee | GET | /api/csc/oauth/callback | packages/ee/server-only/signing/csc/hono/oauth-callback.ts::cscOAuthCallbackRoute | packages/ee/server-only/signing/csc/hono/index.ts:22 | /oauth/callback |  |  |
|  | @documenso/ee | GET | /api/csc/session-status | packages/ee/server-only/signing/csc/hono/session-status.ts::cscSessionStatusRoute | packages/ee/server-only/signing/csc/hono/index.ts:23 | /session-status |  |  |
| mount | @documenso/remix | ALL | /api/jobs/* | packages/lib/jobs/client/client.ts::getApiHandler | apps/remix/server/router.ts:138 |  | POST /api/jobs/:jobDefinitionId/:jobId with the local provider, the Bull Board under /api/jobs/board with BullMQ, the Inngest handler with Inngest |  |
| mount | @documenso/lib | ALL | /api/jobs/board/* | packages/lib/jobs/client/bullmq.ts::createBoardApp | packages/lib/jobs/client/bullmq.ts:211 |  |  |  |
| mount | @documenso/remix | ALL | /api/trpc/* | apps/remix/server/trpc/hono-trpc-remix.ts::reactRouterTrpcServer | apps/remix/server/router.ts:141 |  |  |  |
|  | @documenso/remix | GET | /api/v2/openapi.json | packages/trpc/server/open-api.ts::openApiDocument | apps/remix/server/router.ts:144 |  |  |  |
| mount | @documenso/remix | ALL | /api/v2/* | apps/remix/server/trpc/hono-trpc-open-api.ts::openApiTrpcServerHandler | apps/remix/server/router.ts:147 |  |  |  |
|  | @documenso/remix | GET | /api/v2-beta/openapi.json | packages/trpc/server/open-api.ts::openApiDocument | apps/remix/server/router.ts:154 |  |  |  |
| mount | @documenso/remix | ALL | /api/v2-beta/* | apps/remix/server/trpc/hono-trpc-open-api.ts::openApiTrpcServerHandler | apps/remix/server/router.ts:157 |  |  |  |
|  | @documenso/remix | GET | /api/v2/envelope/item/:envelopeItemId/download | apps/remix/server/api/download/download.ts:55 | apps/remix/server/api/download/download.ts:56 | /envelope/item/:envelopeItemId/download |  |  |
|  | @documenso/remix | GET | /api/v2/envelope/:envelopeId/audit-log/download | apps/remix/server/api/download/download.ts:148 | apps/remix/server/api/download/download.ts:149 | /envelope/:envelopeId/audit-log/download |  |  |
|  | @documenso/remix | GET | /api/v2/envelope/:envelopeId/certificate/download | apps/remix/server/api/download/download.ts:222 | apps/remix/server/api/download/download.ts:223 | /envelope/:envelopeId/certificate/download |  |  |
|  | @documenso/remix | GET | /api/v2/document/:documentId/download | apps/remix/server/api/download/download.ts:322 | apps/remix/server/api/download/download.ts:322 | /document/:documentId/download |  |  |
|  | @documenso/api | GET | /api/v1/openapi | packages/api/hono.ts:18 | packages/api/hono.ts:18 | /openapi |  |  |
|  | @documenso/api | GET | /api/v1/openapi.json | packages/api/hono.ts:19 | packages/api/hono.ts:19 | /openapi.json |  |  |
|  | @documenso/api | GET | /api/v1/me | packages/lib/server-only/public-api/test-credentials.ts::testCredentialsHandler | packages/api/hono.ts:20 | /me |  |  |
|  | @documenso/api | ALL | /api/v1/zapier/list-documents | packages/lib/server-only/webhooks/zapier/list-documents.ts::listDocumentsHandler | packages/api/hono.ts:24 | /zapier/list-documents |  |  |
|  | @documenso/api | ALL | /api/v1/zapier/subscribe | packages/lib/server-only/webhooks/zapier/subscribe.ts::subscribeHandler | packages/api/hono.ts:25 | /zapier/subscribe |  |  |
|  | @documenso/api | ALL | /api/v1/zapier/unsubscribe | packages/lib/server-only/webhooks/zapier/unsubscribe.ts::unsubscribeHandler | packages/api/hono.ts:26 | /zapier/unsubscribe |  |  |
|  | @documenso/api | GET | /api/v1/documents | packages/api/v1/implementation.ts::getDocuments | packages/api/v1/contract.ts:52 |  |  |  |
|  | @documenso/api | GET | /api/v1/documents/:id | packages/api/v1/implementation.ts::getDocument | packages/api/v1/contract.ts:66 |  |  |  |
|  | @documenso/api | GET | /api/v1/documents/:id/download | packages/api/v1/implementation.ts::downloadSignedDocument | packages/api/v1/contract.ts:79 |  |  |  |
|  | @documenso/api | POST | /api/v1/documents | packages/api/v1/implementation.ts::createDocument | packages/api/v1/contract.ts:93 |  |  |  |
|  | @documenso/api | POST | /api/v1/templates | packages/api/v1/implementation.ts::createTemplate | packages/api/v1/contract.ts:107 |  |  |  |
|  | @documenso/api | DELETE | /api/v1/templates/:id | packages/api/v1/implementation.ts::deleteTemplate | packages/api/v1/contract.ts:121 |  |  |  |
|  | @documenso/api | GET | /api/v1/templates/:id | packages/api/v1/implementation.ts::getTemplate | packages/api/v1/contract.ts:135 |  |  |  |
|  | @documenso/api | GET | /api/v1/templates | packages/api/v1/implementation.ts::getTemplates | packages/api/v1/contract.ts:148 |  |  |  |
|  | @documenso/api | POST | /api/v1/templates/:templateId/create-document | packages/api/v1/implementation.ts::createDocumentFromTemplate | packages/api/v1/contract.ts:162 |  |  |  |
|  | @documenso/api | POST | /api/v1/templates/:templateId/generate-document | packages/api/v1/implementation.ts::generateDocumentFromTemplate | packages/api/v1/contract.ts:176 |  |  |  |
|  | @documenso/api | POST | /api/v1/documents/:id/send | packages/api/v1/implementation.ts::sendDocument | packages/api/v1/contract.ts:192 |  |  |  |
|  | @documenso/api | POST | /api/v1/documents/:id/resend | packages/api/v1/implementation.ts::resendDocument | packages/api/v1/contract.ts:208 |  |  |  |
|  | @documenso/api | DELETE | /api/v1/documents/:id | packages/api/v1/implementation.ts::deleteDocument | packages/api/v1/contract.ts:224 |  |  |  |
|  | @documenso/api | POST | /api/v1/documents/:id/recipients | packages/api/v1/implementation.ts::createRecipient | packages/api/v1/contract.ts:238 |  |  |  |
|  | @documenso/api | PATCH | /api/v1/documents/:id/recipients/:recipientId | packages/api/v1/implementation.ts::updateRecipient | packages/api/v1/contract.ts:254 |  |  |  |
|  | @documenso/api | DELETE | /api/v1/documents/:id/recipients/:recipientId | packages/api/v1/implementation.ts::deleteRecipient | packages/api/v1/contract.ts:270 |  |  |  |
|  | @documenso/api | POST | /api/v1/documents/:id/fields | packages/api/v1/implementation.ts::createField | packages/api/v1/contract.ts:286 |  |  |  |
|  | @documenso/api | PATCH | /api/v1/documents/:id/fields/:fieldId | packages/api/v1/implementation.ts::updateField | packages/api/v1/contract.ts:302 |  |  |  |
|  | @documenso/api | DELETE | /api/v1/documents/:id/fields/:fieldId | packages/api/v1/implementation.ts::deleteField | packages/api/v1/contract.ts:318 |  |  |  |
|  | @documenso/trpc | GET | /api/trpc/admin.organisation.find | packages/trpc/server/admin-router/find-admin-organisations.ts::findAdminOrganisationsRoute | packages/trpc/server/admin-router/router.ts:52 | find: findAdminOrganisationsRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/admin.organisation.get | packages/trpc/server/admin-router/get-admin-organisation.ts::getAdminOrganisationRoute | packages/trpc/server/admin-router/router.ts:53 | get: getAdminOrganisationRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/admin.organisation.create | packages/trpc/server/admin-router/create-admin-organisation.ts::createAdminOrganisationRoute | packages/trpc/server/admin-router/router.ts:54 | create: createAdminOrganisationRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/admin.organisation.update | packages/trpc/server/admin-router/update-admin-organisation.ts::updateAdminOrganisationRoute | packages/trpc/server/admin-router/router.ts:55 | update: updateAdminOrganisationRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/admin.organisation.delete | packages/trpc/server/admin-router/delete-organisation.ts::deleteOrganisationRoute | packages/trpc/server/admin-router/router.ts:56 | delete: deleteOrganisationRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/admin.organisation.subscription.swap | packages/trpc/server/admin-router/swap-organisation-subscription.ts::swapOrganisationSubscriptionRoute | packages/trpc/server/admin-router/router.ts:58 | swap: swapOrganisationSubscriptionRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/admin.organisation.subscription.sync | packages/trpc/server/admin-router/sync-organisation-subscription.ts::syncOrganisationSubscriptionRoute | packages/trpc/server/admin-router/router.ts:59 | sync: syncOrganisationSubscriptionRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/admin.organisation.stats.find | packages/trpc/server/admin-router/find-organisation-stats.ts::findOrganisationStatsRoute | packages/trpc/server/admin-router/router.ts:62 | find: findOrganisationStatsRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/admin.organisation.stats.reset | packages/trpc/server/admin-router/reset-organisation-monthly-stat.ts::resetOrganisationMonthlyStatRoute | packages/trpc/server/admin-router/router.ts:63 | reset: resetOrganisationMonthlyStatRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/admin.organisationMember.promoteToOwner | packages/trpc/server/admin-router/promote-member-to-owner.ts::promoteMemberToOwnerRoute | packages/trpc/server/admin-router/router.ts:67 | promoteToOwner: promoteMemberToOwnerRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/admin.organisationMember.updateRole | packages/trpc/server/admin-router/update-organisation-member-role.ts::updateOrganisationMemberRoleRoute | packages/trpc/server/admin-router/router.ts:68 | updateRole: updateOrganisationMemberRoleRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/admin.organisationMember.delete | packages/trpc/server/admin-router/delete-organisation-member.ts::deleteAdminOrganisationMemberRoute | packages/trpc/server/admin-router/router.ts:69 | delete: deleteAdminOrganisationMemberRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/admin.claims.find | packages/trpc/server/admin-router/find-subscription-claims.ts::findSubscriptionClaimsRoute | packages/trpc/server/admin-router/router.ts:72 | find: findSubscriptionClaimsRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/admin.claims.create | packages/trpc/server/admin-router/create-subscription-claim.ts::createSubscriptionClaimRoute | packages/trpc/server/admin-router/router.ts:73 | create: createSubscriptionClaimRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/admin.claims.update | packages/trpc/server/admin-router/update-subscription-claim.ts::updateSubscriptionClaimRoute | packages/trpc/server/admin-router/router.ts:74 | update: updateSubscriptionClaimRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/admin.claims.delete | packages/trpc/server/admin-router/delete-subscription-claim.ts::deleteSubscriptionClaimRoute | packages/trpc/server/admin-router/router.ts:75 | delete: deleteSubscriptionClaimRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/admin.stripe.createCustomer | packages/trpc/server/admin-router/create-stripe-customer.ts::createStripeCustomerRoute | packages/trpc/server/admin-router/router.ts:78 | createCustomer: createStripeCustomerRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/admin.license.resync | packages/trpc/server/admin-router/resync-license.ts::resyncLicenseRoute | packages/trpc/server/admin-router/router.ts:81 | resync: resyncLicenseRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/admin.user.get | packages/trpc/server/admin-router/get-user.ts::getUserRoute | packages/trpc/server/admin-router/router.ts:84 | get: getUserRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/admin.user.create | packages/trpc/server/admin-router/create-user.ts::createUserRoute | packages/trpc/server/admin-router/router.ts:85 | create: createUserRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/admin.user.update | packages/trpc/server/admin-router/update-user.ts::updateUserRoute | packages/trpc/server/admin-router/router.ts:86 | update: updateUserRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/admin.user.delete | packages/trpc/server/admin-router/delete-user.ts::deleteUserRoute | packages/trpc/server/admin-router/router.ts:87 | delete: deleteUserRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/admin.user.enable | packages/trpc/server/admin-router/enable-user.ts::enableUserRoute | packages/trpc/server/admin-router/router.ts:88 | enable: enableUserRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/admin.user.disable | packages/trpc/server/admin-router/disable-user.ts::disableUserRoute | packages/trpc/server/admin-router/router.ts:89 | disable: disableUserRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/admin.user.resetTwoFactor | packages/trpc/server/admin-router/reset-two-factor-authentication.ts::resetTwoFactorRoute | packages/trpc/server/admin-router/router.ts:90 | resetTwoFactor: resetTwoFactorRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/admin.user.findTeams | packages/trpc/server/admin-router/find-user-teams.ts::findUserTeamsRoute | packages/trpc/server/admin-router/router.ts:91 | findTeams: findUserTeamsRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/admin.document.find | packages/trpc/server/admin-router/find-documents.ts::findDocumentsRoute | packages/trpc/server/admin-router/router.ts:94 | find: findDocumentsRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/admin.document.findUnsealed | packages/trpc/server/admin-router/find-unsealed-documents.ts::findUnsealedDocumentsRoute | packages/trpc/server/admin-router/router.ts:95 | findUnsealed: findUnsealedDocumentsRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/admin.document.delete | packages/trpc/server/admin-router/delete-document.ts::deleteDocumentRoute | packages/trpc/server/admin-router/router.ts:96 | delete: deleteDocumentRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/admin.document.reseal | packages/trpc/server/admin-router/reseal-document.ts::resealDocumentRoute | packages/trpc/server/admin-router/router.ts:97 | reseal: resealDocumentRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/admin.document.findJobs | packages/trpc/server/admin-router/find-document-jobs.ts::findDocumentJobsRoute | packages/trpc/server/admin-router/router.ts:98 | findJobs: findDocumentJobsRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/admin.document.findAuditLogs | packages/trpc/server/admin-router/find-document-audit-logs.ts::findDocumentAuditLogsRoute | packages/trpc/server/admin-router/router.ts:99 | findAuditLogs: findDocumentAuditLogsRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/admin.document.downloadAuditLogs | packages/trpc/server/admin-router/download-document-audit-logs.ts::downloadDocumentAuditLogsRoute | packages/trpc/server/admin-router/router.ts:100 | downloadAuditLogs: downloadDocumentAuditLogsRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/admin.recipient.update | packages/trpc/server/admin-router/update-recipient.ts::updateRecipientRoute | packages/trpc/server/admin-router/router.ts:103 | update: updateRecipientRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/admin.recipient.delete | packages/trpc/server/admin-router/delete-recipient.ts::deleteRecipientRoute | packages/trpc/server/admin-router/router.ts:104 | delete: deleteRecipientRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/admin.emailDomain.find | packages/trpc/server/admin-router/find-email-domains.ts::findEmailDomainsRoute | packages/trpc/server/admin-router/router.ts:107 | find: findEmailDomainsRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/admin.emailDomain.get | packages/trpc/server/admin-router/get-email-domain.ts::getEmailDomainRoute | packages/trpc/server/admin-router/router.ts:108 | get: getEmailDomainRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/admin.emailDomain.reregister | packages/trpc/server/admin-router/reregister-email-domain.ts::reregisterEmailDomainRoute | packages/trpc/server/admin-router/router.ts:109 | reregister: reregisterEmailDomainRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/admin.emailTransport.find | packages/trpc/server/admin-router/email-transport/find-email-transports.ts::findEmailTransportsRoute | packages/trpc/server/admin-router/router.ts:112 | find: findEmailTransportsRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/admin.emailTransport.create | packages/trpc/server/admin-router/email-transport/create-email-transport.ts::createEmailTransportRoute | packages/trpc/server/admin-router/router.ts:113 | create: createEmailTransportRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/admin.emailTransport.update | packages/trpc/server/admin-router/email-transport/update-email-transport.ts::updateEmailTransportRoute | packages/trpc/server/admin-router/router.ts:114 | update: updateEmailTransportRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/admin.emailTransport.delete | packages/trpc/server/admin-router/email-transport/delete-email-transport.ts::deleteEmailTransportRoute | packages/trpc/server/admin-router/router.ts:115 | delete: deleteEmailTransportRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/admin.emailTransport.sendTest | packages/trpc/server/admin-router/email-transport/send-test-email-transport.ts::sendTestEmailTransportRoute | packages/trpc/server/admin-router/router.ts:116 | sendTest: sendTestEmailTransportRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/admin.team.get | packages/trpc/server/admin-router/get-admin-team.ts::getAdminTeamRoute | packages/trpc/server/admin-router/router.ts:119 | get: getAdminTeamRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/admin.teamMember.delete | packages/trpc/server/admin-router/delete-team-member.ts::deleteAdminTeamMemberRoute | packages/trpc/server/admin-router/router.ts:122 | delete: deleteAdminTeamMemberRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/admin.search | packages/trpc/server/admin-router/admin-search.ts::adminSearchRoute | packages/trpc/server/admin-router/router.ts:124 | search: adminSearchRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/admin.updateSiteSetting | packages/trpc/server/admin-router/update-site-setting.ts::updateSiteSettingRoute | packages/trpc/server/admin-router/router.ts:125 | updateSiteSetting: updateSiteSettingRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/apiToken.create | packages/trpc/server/api-token-router/create-api-token.ts::createApiTokenRoute | packages/trpc/server/api-token-router/router.ts:7 | create: createApiTokenRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/apiToken.getMany | packages/trpc/server/api-token-router/get-api-tokens.ts::getApiTokensRoute | packages/trpc/server/api-token-router/router.ts:8 | getMany: getApiTokensRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/apiToken.delete | packages/trpc/server/api-token-router/delete-api-token.ts::deleteApiTokenRoute | packages/trpc/server/api-token-router/router.ts:9 | delete: deleteApiTokenRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/auth.getAuthMethods | packages/trpc/server/auth-router/get-auth-methods.ts::getAuthMethodsRoute | packages/trpc/server/auth-router/router.ts:12 | getAuthMethods: getAuthMethodsRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/auth.passkey.create | packages/trpc/server/auth-router/create-passkey.ts::createPasskeyRoute | packages/trpc/server/auth-router/router.ts:14 | create: createPasskeyRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/auth.passkey.createAuthenticationOptions | packages/trpc/server/auth-router/create-passkey-authentication-options.ts::createPasskeyAuthenticationOptionsRoute | packages/trpc/server/auth-router/router.ts:15 | createAuthenticationOptions: createPasskeyAuthenticationOptionsRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/auth.passkey.createRegistrationOptions | packages/trpc/server/auth-router/create-passkey-registration-options.ts::createPasskeyRegistrationOptionsRoute | packages/trpc/server/auth-router/router.ts:16 | createRegistrationOptions: createPasskeyRegistrationOptionsRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/auth.passkey.createSigninOptions | packages/trpc/server/auth-router/create-passkey-signin-options.ts::createPasskeySigninOptionsRoute | packages/trpc/server/auth-router/router.ts:17 | createSigninOptions: createPasskeySigninOptionsRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/auth.passkey.delete | packages/trpc/server/auth-router/delete-passkey.ts::deletePasskeyRoute | packages/trpc/server/auth-router/router.ts:18 | delete: deletePasskeyRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/auth.passkey.find | packages/trpc/server/auth-router/find-passkeys.ts::findPasskeysRoute | packages/trpc/server/auth-router/router.ts:19 | find: findPasskeysRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/auth.passkey.update | packages/trpc/server/auth-router/update-passkey.ts::updatePasskeyRoute | packages/trpc/server/auth-router/router.ts:20 | update: updatePasskeyRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/document.get | packages/trpc/server/document-router/get-document.ts::getDocumentRoute | packages/trpc/server/document-router/router.ts:30 | get: getDocumentRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/document.getMany | packages/trpc/server/document-router/get-documents-by-ids.ts::getDocumentsByIdsRoute | packages/trpc/server/document-router/router.ts:31 | getMany: getDocumentsByIdsRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/document.find | packages/trpc/server/document-router/find-documents.ts::findDocumentsRoute | packages/trpc/server/document-router/router.ts:32 | find: findDocumentsRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/document.create | packages/trpc/server/document-router/create-document.ts::createDocumentRoute | packages/trpc/server/document-router/router.ts:33 | create: createDocumentRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/document.update | packages/trpc/server/document-router/update-document.ts::updateDocumentRoute | packages/trpc/server/document-router/router.ts:34 | update: updateDocumentRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/document.delete | packages/trpc/server/document-router/delete-document.ts::deleteDocumentRoute | packages/trpc/server/document-router/router.ts:35 | delete: deleteDocumentRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/document.duplicate | packages/trpc/server/document-router/duplicate-document.ts::duplicateDocumentRoute | packages/trpc/server/document-router/router.ts:36 | duplicate: duplicateDocumentRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/document.downloadCertificate | packages/trpc/server/document-router/download-document-certificate.ts::downloadDocumentCertificateRoute | packages/trpc/server/document-router/router.ts:37 | downloadCertificate: downloadDocumentCertificateRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/document.distribute | packages/trpc/server/document-router/distribute-document.ts::distributeDocumentRoute | packages/trpc/server/document-router/router.ts:38 | distribute: distributeDocumentRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/document.redistribute | packages/trpc/server/document-router/redistribute-document.ts::redistributeDocumentRoute | packages/trpc/server/document-router/router.ts:39 | redistribute: redistributeDocumentRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/document.search | packages/trpc/server/document-router/search-document.ts::searchDocumentRoute | packages/trpc/server/document-router/router.ts:40 | search: searchDocumentRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/document.share | packages/trpc/server/document-router/share-document.ts::shareDocumentRoute | packages/trpc/server/document-router/router.ts:41 | share: shareDocumentRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/document.download | packages/trpc/server/document-router/download-document.ts::downloadDocumentRoute | packages/trpc/server/document-router/router.ts:43 | download: downloadDocumentRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/document.downloadBeta | packages/trpc/server/document-router/download-document-beta.ts::downloadDocumentBetaRoute | packages/trpc/server/document-router/router.ts:46 | downloadBeta: downloadDocumentBetaRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/document.createDocumentTemporary | packages/trpc/server/document-router/create-document-temporary.ts::createDocumentTemporaryRoute | packages/trpc/server/document-router/router.ts:47 | createDocumentTemporary: createDocumentTemporaryRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/document.getDocumentByToken | packages/trpc/server/document-router/get-document-by-token.ts::getDocumentByTokenRoute | packages/trpc/server/document-router/router.ts:50 | getDocumentByToken: getDocumentByTokenRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/document.findDocumentsInternal | packages/trpc/server/document-router/find-documents-internal.ts::findDocumentsInternalRoute | packages/trpc/server/document-router/router.ts:51 | findDocumentsInternal: findDocumentsInternalRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/document.accessAuth.request2FAEmail | packages/trpc/server/document-router/access-auth-request-2fa-email.ts::accessAuthRequest2FAEmailRoute | packages/trpc/server/document-router/router.ts:54 | request2FAEmail: accessAuthRequest2FAEmailRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/document.auditLog.find | packages/trpc/server/document-router/find-document-audit-logs.ts::findDocumentAuditLogsRoute | packages/trpc/server/document-router/router.ts:58 | find: findDocumentAuditLogsRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/document.auditLog.download | packages/trpc/server/document-router/download-document-audit-logs.ts::downloadDocumentAuditLogsRoute | packages/trpc/server/document-router/router.ts:59 | download: downloadDocumentAuditLogsRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/document.inbox.find | packages/trpc/server/document-router/find-inbox.ts::findInboxRoute | packages/trpc/server/document-router/router.ts:62 | find: findInboxRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/document.inbox.getCount | packages/trpc/server/document-router/get-inbox-count.ts::getInboxCountRoute | packages/trpc/server/document-router/router.ts:63 | getCount: getInboxCountRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/document.attachment.create | packages/trpc/server/document-router/attachment/create-attachment.ts::createAttachmentRoute | packages/trpc/server/document-router/router.ts:66 | create: createAttachmentRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/document.attachment.update | packages/trpc/server/document-router/attachment/update-attachment.ts::updateAttachmentRoute | packages/trpc/server/document-router/router.ts:67 | update: updateAttachmentRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/document.attachment.delete | packages/trpc/server/document-router/attachment/delete-attachment.ts::deleteAttachmentRoute | packages/trpc/server/document-router/router.ts:68 | delete: deleteAttachmentRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/document.attachment.find | packages/trpc/server/document-router/attachment/find-attachments.ts::findAttachmentsRoute | packages/trpc/server/document-router/router.ts:69 | find: findAttachmentsRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/embeddingPresign.createEmbeddingPresignToken | packages/trpc/server/embedding-router/create-embedding-presign-token.ts::createEmbeddingPresignTokenRoute | packages/trpc/server/embedding-router/_router.ts:14 | createEmbeddingPresignToken:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/embeddingPresign.verifyEmbeddingPresignToken | packages/trpc/server/embedding-router/verify-embedding-presign-token.ts::verifyEmbeddingPresignTokenRoute | packages/trpc/server/embedding-router/_router.ts:15 | verifyEmbeddingPresignToken:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/embeddingPresign.createEmbeddingEnvelope | packages/trpc/server/embedding-router/create-embedding-envelope.ts::createEmbeddingEnvelopeRoute | packages/trpc/server/embedding-router/_router.ts:16 | createEmbeddingEnvelope:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/embeddingPresign.createEmbeddingDocument | packages/trpc/server/embedding-router/create-embedding-document.ts::createEmbeddingDocumentRoute | packages/trpc/server/embedding-router/_router.ts:17 | createEmbeddingDocument:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/embeddingPresign.createEmbeddingTemplate | packages/trpc/server/embedding-router/create-embedding-template.ts::createEmbeddingTemplateRoute | packages/trpc/server/embedding-router/_router.ts:18 | createEmbeddingTemplate:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/embeddingPresign.updateEmbeddingEnvelope | packages/trpc/server/embedding-router/update-embedding-envelope.ts::updateEmbeddingEnvelopeRoute | packages/trpc/server/embedding-router/_router.ts:19 | updateEmbeddingEnvelope:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/embeddingPresign.updateEmbeddingDocument | packages/trpc/server/embedding-router/update-embedding-document.ts::updateEmbeddingDocumentRoute | packages/trpc/server/embedding-router/_router.ts:20 | updateEmbeddingDocument:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/embeddingPresign.updateEmbeddingTemplate | packages/trpc/server/embedding-router/update-embedding-template.ts::updateEmbeddingTemplateRoute | packages/trpc/server/embedding-router/_router.ts:21 | updateEmbeddingTemplate:  |  |  |
|  | @documenso/trpc | GET | /api/trpc/embeddingPresign.getMultiSignDocument | packages/trpc/server/embedding-router/get-multi-sign-document.ts::getMultiSignDocumentRoute | packages/trpc/server/embedding-router/_router.ts:22 | getMultiSignDocument:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/embeddingPresign.persistEmbedSignature | packages/trpc/server/embedding-router/persist-embed-signature.ts::persistEmbedSignatureRoute | packages/trpc/server/embedding-router/_router.ts:23 | persistEmbedSignature:  |  |  |
|  | @documenso/trpc | GET | /api/trpc/enterprise.organisation.email.find | packages/trpc/server/enterprise-router/find-organisation-emails.ts::findOrganisationEmailsRoute | packages/trpc/server/enterprise-router/router.ts:26 | find: findOrganisationEmailsRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/enterprise.organisation.email.create | packages/trpc/server/enterprise-router/create-organisation-email.ts::createOrganisationEmailRoute | packages/trpc/server/enterprise-router/router.ts:27 | create: createOrganisationEmailRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/enterprise.organisation.email.update | packages/trpc/server/enterprise-router/update-organisation-email.ts::updateOrganisationEmailRoute | packages/trpc/server/enterprise-router/router.ts:28 | update: updateOrganisationEmailRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/enterprise.organisation.email.delete | packages/trpc/server/enterprise-router/delete-organisation-email.ts::deleteOrganisationEmailRoute | packages/trpc/server/enterprise-router/router.ts:29 | delete: deleteOrganisationEmailRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/enterprise.organisation.emailDomain.get | packages/trpc/server/enterprise-router/get-organisation-email-domain.ts::getOrganisationEmailDomainRoute | packages/trpc/server/enterprise-router/router.ts:32 | get: getOrganisationEmailDomainRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/enterprise.organisation.emailDomain.find | packages/trpc/server/enterprise-router/find-organisation-email-domain.ts::findOrganisationEmailDomainsRoute | packages/trpc/server/enterprise-router/router.ts:33 | find: findOrganisationEmailDomainsRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/enterprise.organisation.emailDomain.create | packages/trpc/server/enterprise-router/create-organisation-email-domain.ts::createOrganisationEmailDomainRoute | packages/trpc/server/enterprise-router/router.ts:34 | create: createOrganisationEmailDomainRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/enterprise.organisation.emailDomain.delete | packages/trpc/server/enterprise-router/delete-organisation-email-domain.ts::deleteOrganisationEmailDomainRoute | packages/trpc/server/enterprise-router/router.ts:35 | delete: deleteOrganisationEmailDomainRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/enterprise.organisation.emailDomain.verify | packages/trpc/server/enterprise-router/verify-organisation-email-domain.ts::verifyOrganisationEmailDomainRoute | packages/trpc/server/enterprise-router/router.ts:36 | verify: verifyOrganisationEmailDomainRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/enterprise.organisation.authenticationPortal.get | packages/trpc/server/enterprise-router/get-organisation-authentication-portal.ts::getOrganisationAuthenticationPortalRoute | packages/trpc/server/enterprise-router/router.ts:39 | get: getOrganisationAuthenticationPortalRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/enterprise.organisation.authenticationPortal.update | packages/trpc/server/enterprise-router/update-organisation-authentication-portal.ts::updateOrganisationAuthenticationPortalRoute | packages/trpc/server/enterprise-router/router.ts:40 | update: updateOrganisationAuthenticationPortalRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/enterprise.organisation.authenticationPortal.linkAccount | packages/trpc/server/enterprise-router/link-organisation-account.ts::linkOrganisationAccountRoute | packages/trpc/server/enterprise-router/router.ts:41 | linkAccount: linkOrganisationAccountRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/enterprise.organisation.authenticationPortal.declineLinkAccount | packages/trpc/server/enterprise-router/decline-link-organisation-account.ts::declineLinkOrganisationAccountRoute | packages/trpc/server/enterprise-router/router.ts:42 | declineLinkAccount: declineLinkOrganisationAccountRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/enterprise.billing.plans.get | packages/trpc/server/enterprise-router/get-plans.ts::getPlansRoute | packages/trpc/server/enterprise-router/router.ts:47 | get: getPlansRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/enterprise.billing.subscription.get | packages/trpc/server/enterprise-router/get-subscription.ts::getSubscriptionRoute | packages/trpc/server/enterprise-router/router.ts:50 | get: getSubscriptionRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/enterprise.billing.subscription.create | packages/trpc/server/enterprise-router/create-subscription.ts::createSubscriptionRoute | packages/trpc/server/enterprise-router/router.ts:51 | create: createSubscriptionRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/enterprise.billing.subscription.manage | packages/trpc/server/enterprise-router/manage-subscription.ts::manageSubscriptionRoute | packages/trpc/server/enterprise-router/router.ts:52 | manage: manageSubscriptionRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/enterprise.billing.subscription.sync | packages/trpc/server/enterprise-router/sync-subscription.ts::syncSubscriptionRoute | packages/trpc/server/enterprise-router/router.ts:53 | sync: syncSubscriptionRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/enterprise.billing.invoices.get | packages/trpc/server/enterprise-router/get-invoices.ts::getInvoicesRoute | packages/trpc/server/enterprise-router/router.ts:56 | get: getInvoicesRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/enterprise.csc.signEnvelope | packages/trpc/server/enterprise-router/csc-sign-envelope.ts::cscSignEnvelopeRoute | packages/trpc/server/enterprise-router/router.ts:60 | signEnvelope: cscSignEnvelopeRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/envelope.attachment.find | packages/trpc/server/envelope-router/attachment/find-attachments.ts::findAttachmentsRoute | packages/trpc/server/envelope-router/router.ts:57 | find: findAttachmentsRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/envelope.attachment.create | packages/trpc/server/envelope-router/attachment/create-attachment.ts::createAttachmentRoute | packages/trpc/server/envelope-router/router.ts:58 | create: createAttachmentRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/envelope.attachment.update | packages/trpc/server/envelope-router/attachment/update-attachment.ts::updateAttachmentRoute | packages/trpc/server/envelope-router/router.ts:59 | update: updateAttachmentRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/envelope.attachment.delete | packages/trpc/server/envelope-router/attachment/delete-attachment.ts::deleteAttachmentRoute | packages/trpc/server/envelope-router/router.ts:60 | delete: deleteAttachmentRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/envelope.item.getMany | packages/trpc/server/envelope-router/get-envelope-items.ts::getEnvelopeItemsRoute | packages/trpc/server/envelope-router/router.ts:63 | getMany: getEnvelopeItemsRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/envelope.item.getManyByToken | packages/trpc/server/envelope-router/get-envelope-items-by-token.ts::getEnvelopeItemsByTokenRoute | packages/trpc/server/envelope-router/router.ts:64 | getManyByToken: getEnvelopeItemsByTokenRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/envelope.item.createMany | packages/trpc/server/envelope-router/create-envelope-items.ts::createEnvelopeItemsRoute | packages/trpc/server/envelope-router/router.ts:65 | createMany: createEnvelopeItemsRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/envelope.item.updateMany | packages/trpc/server/envelope-router/update-envelope-items.ts::updateEnvelopeItemsRoute | packages/trpc/server/envelope-router/router.ts:66 | updateMany: updateEnvelopeItemsRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/envelope.item.delete | packages/trpc/server/envelope-router/delete-envelope-item.ts::deleteEnvelopeItemRoute | packages/trpc/server/envelope-router/router.ts:67 | delete: deleteEnvelopeItemRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/envelope.item.download | packages/trpc/server/envelope-router/download-envelope-item.ts::downloadEnvelopeItemRoute | packages/trpc/server/envelope-router/router.ts:68 | download: downloadEnvelopeItemRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/envelope.item.replacePdf | packages/trpc/server/envelope-router/replace-envelope-item-pdf.ts::replaceEnvelopeItemPdfRoute | packages/trpc/server/envelope-router/router.ts:69 | replacePdf: replaceEnvelopeItemPdfRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/envelope.recipient.get | packages/trpc/server/envelope-router/envelope-recipients/get-envelope-recipient.ts::getEnvelopeRecipientRoute | packages/trpc/server/envelope-router/router.ts:72 | get: getEnvelopeRecipientRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/envelope.recipient.createMany | packages/trpc/server/envelope-router/envelope-recipients/create-envelope-recipients.ts::createEnvelopeRecipientsRoute | packages/trpc/server/envelope-router/router.ts:73 | createMany: createEnvelopeRecipientsRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/envelope.recipient.updateMany | packages/trpc/server/envelope-router/envelope-recipients/update-envelope-recipients.ts::updateEnvelopeRecipientsRoute | packages/trpc/server/envelope-router/router.ts:74 | updateMany: updateEnvelopeRecipientsRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/envelope.recipient.delete | packages/trpc/server/envelope-router/envelope-recipients/delete-envelope-recipient.ts::deleteEnvelopeRecipientRoute | packages/trpc/server/envelope-router/router.ts:75 | delete: deleteEnvelopeRecipientRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/envelope.recipient.set | packages/trpc/server/envelope-router/set-envelope-recipients.ts::setEnvelopeRecipientsRoute | packages/trpc/server/envelope-router/router.ts:76 | set: setEnvelopeRecipientsRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/envelope.recipient.report | packages/trpc/server/envelope-router/envelope-recipients/report-recipient.ts::reportRecipientRoute | packages/trpc/server/envelope-router/router.ts:77 | report: reportRecipientRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/envelope.recipient.rejectOnBehalfOf | packages/trpc/server/envelope-router/envelope-recipients/reject-envelope-recipient-on-behalf-of.ts::rejectEnvelopeRecipientOnBehalfOfRoute | packages/trpc/server/envelope-router/router.ts:78 | rejectOnBehalfOf: rejectEnvelopeRecipientOnBehalfOfRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/envelope.field.get | packages/trpc/server/envelope-router/envelope-fields/get-envelope-field.ts::getEnvelopeFieldRoute | packages/trpc/server/envelope-router/router.ts:81 | get: getEnvelopeFieldRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/envelope.field.getSignatures | packages/trpc/server/envelope-router/envelope-fields/get-envelope-field-signatures.ts::getEnvelopeFieldSignaturesRoute | packages/trpc/server/envelope-router/router.ts:82 | getSignatures: getEnvelopeFieldSignaturesRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/envelope.field.createMany | packages/trpc/server/envelope-router/envelope-fields/create-envelope-fields.ts::createEnvelopeFieldsRoute | packages/trpc/server/envelope-router/router.ts:83 | createMany: createEnvelopeFieldsRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/envelope.field.updateMany | packages/trpc/server/envelope-router/envelope-fields/update-envelope-fields.ts::updateEnvelopeFieldsRoute | packages/trpc/server/envelope-router/router.ts:84 | updateMany: updateEnvelopeFieldsRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/envelope.field.delete | packages/trpc/server/envelope-router/envelope-fields/delete-envelope-field.ts::deleteEnvelopeFieldRoute | packages/trpc/server/envelope-router/router.ts:85 | delete: deleteEnvelopeFieldRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/envelope.field.set | packages/trpc/server/envelope-router/set-envelope-fields.ts::setEnvelopeFieldsRoute | packages/trpc/server/envelope-router/router.ts:86 | set: setEnvelopeFieldsRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/envelope.field.sign | packages/trpc/server/envelope-router/sign-envelope-field.ts::signEnvelopeFieldRoute | packages/trpc/server/envelope-router/router.ts:87 | sign: signEnvelopeFieldRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/envelope.content.set | packages/trpc/server/envelope-router/set-envelope-contents.ts::setEnvelopeContentsRoute | packages/trpc/server/envelope-router/router.ts:90 | set: setEnvelopeContentsRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/envelope.content.uploadImage | packages/trpc/server/envelope-router/upload-envelope-content-image.ts::uploadEnvelopeContentImageRoute | packages/trpc/server/envelope-router/router.ts:91 | uploadImage: uploadEnvelopeContentImageRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/envelope.find | packages/trpc/server/envelope-router/find-envelopes.ts::findEnvelopesRoute | packages/trpc/server/envelope-router/router.ts:93 | find: findEnvelopesRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/envelope.auditLog.find | packages/trpc/server/envelope-router/find-envelope-audit-logs.ts::findEnvelopeAuditLogsRoute | packages/trpc/server/envelope-router/router.ts:95 | find: findEnvelopeAuditLogsRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/envelope.auditLog.downloadPdf | packages/trpc/server/envelope-router/download-envelope-audit-log-pdf.ts::downloadEnvelopeAuditLogPdfRoute | packages/trpc/server/envelope-router/router.ts:96 | downloadPdf: downloadEnvelopeAuditLogPdfRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/envelope.certificate.downloadPdf | packages/trpc/server/envelope-router/download-envelope-certificate-pdf.ts::downloadEnvelopeCertificatePdfRoute | packages/trpc/server/envelope-router/router.ts:99 | downloadPdf: downloadEnvelopeCertificatePdfRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/envelope.bulk.move | packages/trpc/server/envelope-router/bulk-move-envelopes.ts::bulkMoveEnvelopesRoute | packages/trpc/server/envelope-router/router.ts:102 | move: bulkMoveEnvelopesRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/envelope.bulk.delete | packages/trpc/server/envelope-router/bulk-delete-envelopes.ts::bulkDeleteEnvelopesRoute | packages/trpc/server/envelope-router/router.ts:103 | delete: bulkDeleteEnvelopesRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/envelope.bulk.cancel | packages/trpc/server/envelope-router/bulk-cancel-envelopes.ts::bulkCancelEnvelopesRoute | packages/trpc/server/envelope-router/router.ts:104 | cancel: bulkCancelEnvelopesRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/envelope.editor.get | packages/trpc/server/envelope-router/get-editor-envelope.ts::getEditorEnvelopeRoute | packages/trpc/server/envelope-router/router.ts:107 | get: getEditorEnvelopeRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/envelope.get | packages/trpc/server/envelope-router/get-envelope.ts::getEnvelopeRoute | packages/trpc/server/envelope-router/router.ts:109 | get: getEnvelopeRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/envelope.getMany | packages/trpc/server/envelope-router/get-envelopes-by-ids.ts::getEnvelopesByIdsRoute | packages/trpc/server/envelope-router/router.ts:110 | getMany: getEnvelopesByIdsRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/envelope.create | packages/trpc/server/envelope-router/create-envelope.ts::createEnvelopeRoute | packages/trpc/server/envelope-router/router.ts:111 | create: createEnvelopeRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/envelope.use | packages/trpc/server/envelope-router/use-envelope.ts::useEnvelopeRoute | packages/trpc/server/envelope-router/router.ts:112 | use: useEnvelopeRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/envelope.update | packages/trpc/server/envelope-router/update-envelope.ts::updateEnvelopeRoute | packages/trpc/server/envelope-router/router.ts:113 | update: updateEnvelopeRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/envelope.delete | packages/trpc/server/envelope-router/delete-envelope.ts::deleteEnvelopeRoute | packages/trpc/server/envelope-router/router.ts:114 | delete: deleteEnvelopeRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/envelope.cancel | packages/trpc/server/envelope-router/cancel-envelope.ts::cancelEnvelopeRoute | packages/trpc/server/envelope-router/router.ts:115 | cancel: cancelEnvelopeRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/envelope.duplicate | packages/trpc/server/envelope-router/duplicate-envelope.ts::duplicateEnvelopeRoute | packages/trpc/server/envelope-router/router.ts:116 | duplicate: duplicateEnvelopeRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/envelope.saveAsTemplate | packages/trpc/server/envelope-router/save-as-template.ts::saveAsTemplateRoute | packages/trpc/server/envelope-router/router.ts:117 | saveAsTemplate: saveAsTemplateRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/envelope.distribute | packages/trpc/server/envelope-router/distribute-envelope.ts::distributeEnvelopeRoute | packages/trpc/server/envelope-router/router.ts:118 | distribute: distributeEnvelopeRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/envelope.redistribute | packages/trpc/server/envelope-router/redistribute-envelope.ts::redistributeEnvelopeRoute | packages/trpc/server/envelope-router/router.ts:119 | redistribute: redistributeEnvelopeRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/envelope.signingStatus | packages/trpc/server/envelope-router/signing-status-envelope.ts::signingStatusEnvelopeRoute | packages/trpc/server/envelope-router/router.ts:120 | signingStatus: signingStatusEnvelopeRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/folder.getFolders | packages/trpc/server/folder-router/router.ts::getFolders | packages/trpc/server/folder-router/router.ts:30 | getFolders:  |  |  |
|  | @documenso/trpc | GET | /api/trpc/folder.findFolders | packages/trpc/server/folder-router/router.ts::findFolders | packages/trpc/server/folder-router/router.ts:70 | findFolders:  |  |  |
|  | @documenso/trpc | GET | /api/trpc/folder.findFoldersInternal | packages/trpc/server/folder-router/router.ts::findFoldersInternal | packages/trpc/server/folder-router/router.ts:106 | findFoldersInternal:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/folder.createFolder | packages/trpc/server/folder-router/router.ts::createFolder | packages/trpc/server/folder-router/router.ts:146 | createFolder:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/folder.updateFolder | packages/trpc/server/folder-router/router.ts::updateFolder | packages/trpc/server/folder-router/router.ts:198 | updateFolder:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/folder.deleteFolder | packages/trpc/server/folder-router/router.ts::deleteFolder | packages/trpc/server/folder-router/router.ts:235 | deleteFolder:  |  |  |
|  | @documenso/trpc | GET | /api/trpc/field.getDocumentField | packages/trpc/server/field-router/router.ts::getDocumentField | packages/trpc/server/field-router/router.ts:48 | getDocumentField:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/field.createDocumentField | packages/trpc/server/field-router/router.ts::createDocumentField | packages/trpc/server/field-router/router.ts:83 | createDocumentField:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/field.createDocumentFields | packages/trpc/server/field-router/router.ts::createDocumentFields | packages/trpc/server/field-router/router.ts:131 | createDocumentFields:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/field.updateDocumentField | packages/trpc/server/field-router/router.ts::updateDocumentField | packages/trpc/server/field-router/router.ts:175 | updateDocumentField:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/field.updateDocumentFields | packages/trpc/server/field-router/router.ts::updateDocumentFields | packages/trpc/server/field-router/router.ts:217 | updateDocumentFields:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/field.deleteDocumentField | packages/trpc/server/field-router/router.ts::deleteDocumentField | packages/trpc/server/field-router/router.ts:257 | deleteDocumentField:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/field.setFieldsForDocument | packages/trpc/server/field-router/router.ts::setFieldsForDocument | packages/trpc/server/field-router/router.ts:294 | setFieldsForDocument:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/field.createTemplateField | packages/trpc/server/field-router/router.ts::createTemplateField | packages/trpc/server/field-router/router.ts:333 | createTemplateField:  |  |  |
|  | @documenso/trpc | GET | /api/trpc/field.getTemplateField | packages/trpc/server/field-router/router.ts::getTemplateField | packages/trpc/server/field-router/router.ts:381 | getTemplateField:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/field.createTemplateFields | packages/trpc/server/field-router/router.ts::createTemplateFields | packages/trpc/server/field-router/router.ts:416 | createTemplateFields:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/field.updateTemplateField | packages/trpc/server/field-router/router.ts::updateTemplateField | packages/trpc/server/field-router/router.ts:460 | updateTemplateField:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/field.updateTemplateFields | packages/trpc/server/field-router/router.ts::updateTemplateFields | packages/trpc/server/field-router/router.ts:502 | updateTemplateFields:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/field.deleteTemplateField | packages/trpc/server/field-router/router.ts::deleteTemplateField | packages/trpc/server/field-router/router.ts:542 | deleteTemplateField:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/field.setFieldsForTemplate | packages/trpc/server/field-router/router.ts::setFieldsForTemplate | packages/trpc/server/field-router/router.ts:578 | setFieldsForTemplate:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/field.signFieldWithToken | packages/trpc/server/field-router/router.ts::signFieldWithToken | packages/trpc/server/field-router/router.ts:616 | signFieldWithToken:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/field.removeSignedFieldWithToken | packages/trpc/server/field-router/router.ts::removeSignedFieldWithToken | packages/trpc/server/field-router/router.ts:653 | removeSignedFieldWithToken:  |  |  |
|  | @documenso/trpc | GET | /api/trpc/organisation.get | packages/trpc/server/organisation-router/get-organisation.ts::getOrganisationRoute | packages/trpc/server/organisation-router/router.ts:34 | get: getOrganisationRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/organisation.getMany | packages/trpc/server/organisation-router/get-organisations.ts::getOrganisationsRoute | packages/trpc/server/organisation-router/router.ts:35 | getMany: getOrganisationsRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/organisation.getQuotaFlags | packages/trpc/server/organisation-router/get-organisation-quota-flags.ts::getOrganisationQuotaFlagsRoute | packages/trpc/server/organisation-router/router.ts:36 | getQuotaFlags: getOrganisationQuotaFlagsRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/organisation.create | packages/trpc/server/organisation-router/create-organisation.ts::createOrganisationRoute | packages/trpc/server/organisation-router/router.ts:37 | create: createOrganisationRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/organisation.update | packages/trpc/server/organisation-router/update-organisation.ts::updateOrganisationRoute | packages/trpc/server/organisation-router/router.ts:38 | update: updateOrganisationRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/organisation.delete | packages/trpc/server/organisation-router/delete-organisation.ts::deleteOrganisationRoute | packages/trpc/server/organisation-router/router.ts:39 | delete: deleteOrganisationRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/organisation.leave | packages/trpc/server/organisation-router/leave-organisation.ts::leaveOrganisationRoute | packages/trpc/server/organisation-router/router.ts:40 | leave: leaveOrganisationRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/organisation.analytics.getOverview | packages/trpc/server/organisation-router/get-organisation-analytics-overview.ts::getOrganisationAnalyticsOverviewRoute | packages/trpc/server/organisation-router/router.ts:42 | getOverview: getOrganisationAnalyticsOverviewRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/organisation.analytics.getDocumentsOverTime | packages/trpc/server/organisation-router/get-organisation-analytics-documents-over-time.ts::getOrganisationAnalyticsDocumentsOverTimeRoute | packages/trpc/server/organisation-router/router.ts:43 | getDocumentsOverTime:  |  |  |
|  | @documenso/trpc | GET | /api/trpc/organisation.analytics.getStatusBreakdown | packages/trpc/server/organisation-router/get-organisation-analytics-status-breakdown.ts::getOrganisationAnalyticsStatusBreakdownRoute | packages/trpc/server/organisation-router/router.ts:44 | getStatusBreakdown:  |  |  |
|  | @documenso/trpc | GET | /api/trpc/organisation.analytics.getTemplateUsage | packages/trpc/server/organisation-router/get-organisation-analytics-template-usage.ts::getOrganisationAnalyticsTemplateUsageRoute | packages/trpc/server/organisation-router/router.ts:45 | getTemplateUsage:  |  |  |
|  | @documenso/trpc | GET | /api/trpc/organisation.analytics.getTeamActivity | packages/trpc/server/organisation-router/get-organisation-analytics-team-activity.ts::getOrganisationAnalyticsTeamActivityRoute | packages/trpc/server/organisation-router/router.ts:46 | getTeamActivity:  |  |  |
|  | @documenso/trpc | GET | /api/trpc/organisation.member.find | packages/trpc/server/organisation-router/find-organisation-members.ts::findOrganisationMembersRoute | packages/trpc/server/organisation-router/router.ts:49 | find: findOrganisationMembersRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/organisation.member.update | packages/trpc/server/organisation-router/update-organisation-members.ts::updateOrganisationMemberRoute | packages/trpc/server/organisation-router/router.ts:50 | update: updateOrganisationMemberRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/organisation.member.delete | packages/trpc/server/organisation-router/delete-organisation-member.ts::deleteOrganisationMemberRoute | packages/trpc/server/organisation-router/router.ts:51 | delete: deleteOrganisationMemberRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/organisation.member.deleteMany | packages/trpc/server/organisation-router/delete-organisation-members.ts::deleteOrganisationMembersRoute | packages/trpc/server/organisation-router/router.ts:52 | deleteMany: deleteOrganisationMembersRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/organisation.member.invite.find | packages/trpc/server/organisation-router/find-organisation-member-invites.ts::findOrganisationMemberInvitesRoute | packages/trpc/server/organisation-router/router.ts:54 | find: findOrganisationMemberInvitesRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/organisation.member.invite.getMany | packages/trpc/server/organisation-router/get-organisation-member-invites.ts::getOrganisationMemberInvitesRoute | packages/trpc/server/organisation-router/router.ts:55 | getMany: getOrganisationMemberInvitesRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/organisation.member.invite.createMany | packages/trpc/server/organisation-router/create-organisation-member-invites.ts::createOrganisationMemberInvitesRoute | packages/trpc/server/organisation-router/router.ts:56 | createMany: createOrganisationMemberInvitesRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/organisation.member.invite.deleteMany | packages/trpc/server/organisation-router/delete-organisation-member-invites.ts::deleteOrganisationMemberInvitesRoute | packages/trpc/server/organisation-router/router.ts:57 | deleteMany: deleteOrganisationMemberInvitesRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/organisation.member.invite.accept | packages/trpc/server/organisation-router/accept-organisation-member-invite.ts::acceptOrganisationMemberInviteRoute | packages/trpc/server/organisation-router/router.ts:58 | accept: acceptOrganisationMemberInviteRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/organisation.member.invite.decline | packages/trpc/server/organisation-router/decline-organisation-member-invite.ts::declineOrganisationMemberInviteRoute | packages/trpc/server/organisation-router/router.ts:59 | decline: declineOrganisationMemberInviteRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/organisation.member.invite.resend | packages/trpc/server/organisation-router/resend-organisation-member-invite.ts::resendOrganisationMemberInviteRoute | packages/trpc/server/organisation-router/router.ts:60 | resend: resendOrganisationMemberInviteRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/organisation.group.find | packages/trpc/server/organisation-router/find-organisation-groups.ts::findOrganisationGroupsRoute | packages/trpc/server/organisation-router/router.ts:64 | find: findOrganisationGroupsRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/organisation.group.create | packages/trpc/server/organisation-router/create-organisation-group.ts::createOrganisationGroupRoute | packages/trpc/server/organisation-router/router.ts:65 | create: createOrganisationGroupRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/organisation.group.update | packages/trpc/server/organisation-router/update-organisation-group.ts::updateOrganisationGroupRoute | packages/trpc/server/organisation-router/router.ts:66 | update: updateOrganisationGroupRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/organisation.group.delete | packages/trpc/server/organisation-router/delete-organisation-group.ts::deleteOrganisationGroupRoute | packages/trpc/server/organisation-router/router.ts:67 | delete: deleteOrganisationGroupRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/organisation.settings.update | packages/trpc/server/organisation-router/update-organisation-settings.ts::updateOrganisationSettingsRoute | packages/trpc/server/organisation-router/router.ts:70 | update: updateOrganisationSettingsRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/organisation.settings.updateBrandingLogo | packages/trpc/server/organisation-router/update-organisation-branding-logo.ts::updateOrganisationBrandingLogoRoute | packages/trpc/server/organisation-router/router.ts:71 | updateBrandingLogo:  |  |  |
|  | @documenso/trpc | GET | /api/trpc/organisation.internal.getOrganisationSession | packages/trpc/server/organisation-router/get-organisation-session.ts::getOrganisationSessionRoute | packages/trpc/server/organisation-router/router.ts:74 | getOrganisationSession:  |  |  |
|  | @documenso/trpc | GET | /api/trpc/profile.findUserSecurityAuditLogs | packages/trpc/server/profile-router/router.ts::findUserSecurityAuditLogs | packages/trpc/server/profile-router/router.ts:18 | findUserSecurityAuditLogs:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/profile.updateProfile | packages/trpc/server/profile-router/router.ts::updateProfile | packages/trpc/server/profile-router/router.ts:27 | updateProfile:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/profile.deleteAccount | packages/trpc/server/profile-router/router.ts::deleteAccount | packages/trpc/server/profile-router/router.ts:38 | deleteAccount:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/profile.setProfileImage | packages/trpc/server/profile-router/router.ts::setProfileImage | packages/trpc/server/profile-router/router.ts:50 | setProfileImage:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/profile.submitSupportTicket | packages/trpc/server/profile-router/router.ts::submitSupportTicket | packages/trpc/server/profile-router/router.ts:86 | submitSupportTicket:  |  |  |
|  | @documenso/trpc | GET | /api/trpc/recipient.suggestions.find | packages/trpc/server/recipient-router/find-recipient-suggestions.ts::findRecipientSuggestionsRoute | packages/trpc/server/recipient-router/router.ts:51 | find: findRecipientSuggestionsRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/recipient.getDocumentRecipient | packages/trpc/server/recipient-router/router.ts::getDocumentRecipient | packages/trpc/server/recipient-router/router.ts:57 | getDocumentRecipient:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/recipient.createDocumentRecipient | packages/trpc/server/recipient-router/router.ts::createDocumentRecipient | packages/trpc/server/recipient-router/router.ts:92 | createDocumentRecipient:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/recipient.createDocumentRecipients | packages/trpc/server/recipient-router/router.ts::createDocumentRecipients | packages/trpc/server/recipient-router/router.ts:133 | createDocumentRecipients:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/recipient.updateDocumentRecipient | packages/trpc/server/recipient-router/router.ts::updateDocumentRecipient | packages/trpc/server/recipient-router/router.ts:172 | updateDocumentRecipient:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/recipient.updateDocumentRecipients | packages/trpc/server/recipient-router/router.ts::updateDocumentRecipients | packages/trpc/server/recipient-router/router.ts:213 | updateDocumentRecipients:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/recipient.deleteDocumentRecipient | packages/trpc/server/recipient-router/router.ts::deleteDocumentRecipient | packages/trpc/server/recipient-router/router.ts:252 | deleteDocumentRecipient:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/recipient.setDocumentRecipients | packages/trpc/server/recipient-router/router.ts::setDocumentRecipients | packages/trpc/server/recipient-router/router.ts:289 | setDocumentRecipients:  |  |  |
|  | @documenso/trpc | GET | /api/trpc/recipient.getTemplateRecipient | packages/trpc/server/recipient-router/router.ts::getTemplateRecipient | packages/trpc/server/recipient-router/router.ts:324 | getTemplateRecipient:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/recipient.createTemplateRecipient | packages/trpc/server/recipient-router/router.ts::createTemplateRecipient | packages/trpc/server/recipient-router/router.ts:359 | createTemplateRecipient:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/recipient.createTemplateRecipients | packages/trpc/server/recipient-router/router.ts::createTemplateRecipients | packages/trpc/server/recipient-router/router.ts:400 | createTemplateRecipients:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/recipient.updateTemplateRecipient | packages/trpc/server/recipient-router/router.ts::updateTemplateRecipient | packages/trpc/server/recipient-router/router.ts:439 | updateTemplateRecipient:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/recipient.updateTemplateRecipients | packages/trpc/server/recipient-router/router.ts::updateTemplateRecipients | packages/trpc/server/recipient-router/router.ts:480 | updateTemplateRecipients:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/recipient.deleteTemplateRecipient | packages/trpc/server/recipient-router/router.ts::deleteTemplateRecipient | packages/trpc/server/recipient-router/router.ts:519 | deleteTemplateRecipient:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/recipient.setTemplateRecipients | packages/trpc/server/recipient-router/router.ts::setTemplateRecipients | packages/trpc/server/recipient-router/router.ts:556 | setTemplateRecipients:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/recipient.completeDocumentWithToken | packages/trpc/server/recipient-router/router.ts::completeDocumentWithToken | packages/trpc/server/recipient-router/router.ts:590 | completeDocumentWithToken:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/recipient.rejectDocumentWithToken | packages/trpc/server/recipient-router/router.ts::rejectDocumentWithToken | packages/trpc/server/recipient-router/router.ts:679 | rejectDocumentWithToken:  |  |  |
|  | @documenso/trpc | GET | /api/trpc/team.find | packages/trpc/server/team-router/find-teams.ts::findTeamsRoute | packages/trpc/server/team-router/router.ts:39 | find: findTeamsRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/team.get | packages/trpc/server/team-router/get-team.ts::getTeamRoute | packages/trpc/server/team-router/router.ts:40 | get: getTeamRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/team.create | packages/trpc/server/team-router/create-team.ts::createTeamRoute | packages/trpc/server/team-router/router.ts:41 | create: createTeamRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/team.update | packages/trpc/server/team-router/update-team.ts::updateTeamRoute | packages/trpc/server/team-router/router.ts:42 | update: updateTeamRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/team.delete | packages/trpc/server/team-router/delete-team.ts::deleteTeamRoute | packages/trpc/server/team-router/router.ts:43 | delete: deleteTeamRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/team.analytics.getOverview | packages/trpc/server/team-router/get-team-analytics-overview.ts::getTeamAnalyticsOverviewRoute | packages/trpc/server/team-router/router.ts:45 | getOverview: getTeamAnalyticsOverviewRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/team.analytics.getDocumentsOverTime | packages/trpc/server/team-router/get-team-analytics-documents-over-time.ts::getTeamAnalyticsDocumentsOverTimeRoute | packages/trpc/server/team-router/router.ts:46 | getDocumentsOverTime:  |  |  |
|  | @documenso/trpc | GET | /api/trpc/team.analytics.getStatusBreakdown | packages/trpc/server/team-router/get-team-analytics-status-breakdown.ts::getTeamAnalyticsStatusBreakdownRoute | packages/trpc/server/team-router/router.ts:47 | getStatusBreakdown:  |  |  |
|  | @documenso/trpc | GET | /api/trpc/team.analytics.getTemplateUsage | packages/trpc/server/team-router/get-team-analytics-template-usage.ts::getTeamAnalyticsTemplateUsageRoute | packages/trpc/server/team-router/router.ts:48 | getTemplateUsage:  |  |  |
|  | @documenso/trpc | GET | /api/trpc/team.analytics.getMemberActivity | packages/trpc/server/team-router/get-team-analytics-member-activity.ts::getTeamAnalyticsMemberActivityRoute | packages/trpc/server/team-router/router.ts:49 | getMemberActivity:  |  |  |
|  | @documenso/trpc | GET | /api/trpc/team.member.find | packages/trpc/server/team-router/find-team-members.ts::findTeamMembersRoute | packages/trpc/server/team-router/router.ts:52 | find: findTeamMembersRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/team.member.getMany | packages/trpc/server/team-router/get-team-members.ts::getTeamMembersRoute | packages/trpc/server/team-router/router.ts:53 | getMany: getTeamMembersRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/team.member.createMany | packages/trpc/server/team-router/create-team-members.ts::createTeamMembersRoute | packages/trpc/server/team-router/router.ts:54 | createMany: createTeamMembersRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/team.member.update | packages/trpc/server/team-router/update-team-member.ts::updateTeamMemberRoute | packages/trpc/server/team-router/router.ts:55 | update: updateTeamMemberRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/team.member.delete | packages/trpc/server/team-router/delete-team-member.ts::deleteTeamMemberRoute | packages/trpc/server/team-router/router.ts:56 | delete: deleteTeamMemberRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/team.group.find | packages/trpc/server/team-router/find-team-groups.ts::findTeamGroupsRoute | packages/trpc/server/team-router/router.ts:59 | find: findTeamGroupsRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/team.group.createMany | packages/trpc/server/team-router/create-team-groups.ts::createTeamGroupsRoute | packages/trpc/server/team-router/router.ts:60 | createMany: createTeamGroupsRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/team.group.update | packages/trpc/server/team-router/update-team-group.ts::updateTeamGroupRoute | packages/trpc/server/team-router/router.ts:61 | update: updateTeamGroupRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/team.group.delete | packages/trpc/server/team-router/delete-team-group.ts::deleteTeamGroupRoute | packages/trpc/server/team-router/router.ts:62 | delete: deleteTeamGroupRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/team.settings.update | packages/trpc/server/team-router/update-team-settings.ts::updateTeamSettingsRoute | packages/trpc/server/team-router/router.ts:65 | update: updateTeamSettingsRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/team.settings.updateBrandingLogo | packages/trpc/server/team-router/update-team-branding-logo.ts::updateTeamBrandingLogoRoute | packages/trpc/server/team-router/router.ts:66 | updateBrandingLogo:  |  |  |
|  | @documenso/trpc | GET | /api/trpc/team.email.get | packages/trpc/server/team-router/router.ts:72 | packages/trpc/server/team-router/router.ts:72 | get:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/team.email.update | packages/trpc/server/team-router/router.ts:90 | packages/trpc/server/team-router/router.ts:90 | update:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/team.email.delete | packages/trpc/server/team-router/router.ts:102 | packages/trpc/server/team-router/router.ts:102 | delete:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/team.email.verification.send | packages/trpc/server/team-router/router.ts:118 | packages/trpc/server/team-router/router.ts:118 | send:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/team.email.verification.complete | packages/trpc/server/team-router/complete-team-email-verification.ts::completeTeamEmailVerificationRoute | packages/trpc/server/team-router/router.ts:138 | complete:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/team.email.verification.resend | packages/trpc/server/team-router/router.ts:139 | packages/trpc/server/team-router/router.ts:139 | resend:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/team.email.verification.delete | packages/trpc/server/team-router/router.ts:155 | packages/trpc/server/team-router/router.ts:155 | delete:  |  |  |
|  | @documenso/trpc | GET | /api/trpc/template.findTemplates | packages/trpc/server/template-router/router.ts::findTemplates | packages/trpc/server/template-router/router.ts:72 | findTemplates:  |  |  |
|  | @documenso/trpc | GET | /api/trpc/template.findTemplatesInternal | packages/trpc/server/template-router/find-templates-internal.ts::findTemplatesInternalRoute | packages/trpc/server/template-router/router.ts:111 | findTemplatesInternal:  |  |  |
|  | @documenso/trpc | GET | /api/trpc/template.findOrganisationTemplates | packages/trpc/server/template-router/router.ts::findOrganisationTemplates | packages/trpc/server/template-router/router.ts:116 | findOrganisationTemplates:  |  |  |
|  | @documenso/trpc | GET | /api/trpc/template.getOrganisationTemplateById | packages/trpc/server/template-router/router.ts::getOrganisationTemplateById | packages/trpc/server/template-router/router.ts:138 | getOrganisationTemplateById:  |  |  |
|  | @documenso/trpc | GET | /api/trpc/template.getTemplateById | packages/trpc/server/template-router/router.ts::getTemplateById | packages/trpc/server/template-router/router.ts:158 | getTemplateById:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/template.getMany | packages/trpc/server/template-router/get-templates-by-ids.ts::getTemplatesByIdsRoute | packages/trpc/server/template-router/router.ts:195 | getMany: getTemplatesByIdsRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/template.search | packages/trpc/server/template-router/search-template.ts::searchTemplateRoute | packages/trpc/server/template-router/router.ts:197 | search: searchTemplateRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/template.createTemplate | packages/trpc/server/template-router/router.ts::createTemplate | packages/trpc/server/template-router/router.ts:204 | createTemplate:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/template.createTemplateTemporary | packages/trpc/server/template-router/router.ts::createTemplateTemporary | packages/trpc/server/template-router/router.ts:295 | createTemplateTemporary:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/template.updateTemplate | packages/trpc/server/template-router/router.ts::updateTemplate | packages/trpc/server/template-router/router.ts:381 | updateTemplate:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/template.duplicateTemplate | packages/trpc/server/template-router/router.ts::duplicateTemplate | packages/trpc/server/template-router/router.ts:427 | duplicateTemplate:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/template.deleteTemplate | packages/trpc/server/template-router/router.ts::deleteTemplate | packages/trpc/server/template-router/router.ts:467 | deleteTemplate:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/template.createDocumentFromTemplate | packages/trpc/server/template-router/router.ts::createDocumentFromTemplate | packages/trpc/server/template-router/router.ts:507 | createDocumentFromTemplate:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/template.createDocumentFromDirectTemplate | packages/trpc/server/template-router/router.ts::createDocumentFromDirectTemplate | packages/trpc/server/template-router/router.ts:613 | createDocumentFromDirectTemplate:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/template.createTemplateDirectLink | packages/trpc/server/template-router/router.ts::createTemplateDirectLink | packages/trpc/server/template-router/router.ts:666 | createTemplateDirectLink:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/template.deleteTemplateDirectLink | packages/trpc/server/template-router/router.ts::deleteTemplateDirectLink | packages/trpc/server/template-router/router.ts:743 | deleteTemplateDirectLink:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/template.toggleTemplateDirectLink | packages/trpc/server/template-router/router.ts::toggleTemplateDirectLink | packages/trpc/server/template-router/router.ts:777 | toggleTemplateDirectLink:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/template.uploadBulkSend | packages/trpc/server/template-router/router.ts::uploadBulkSend | packages/trpc/server/template-router/router.ts:809 | uploadBulkSend:  |  |  |
|  | @documenso/trpc | GET | /api/trpc/webhook.calls.find | packages/trpc/server/webhook-router/find-webhook-calls.ts::findWebhookCallsRoute | packages/trpc/server/webhook-router/router.ts:24 | find: findWebhookCallsRoute |  |  |
|  | @documenso/trpc | POST | /api/trpc/webhook.calls.resend | packages/trpc/server/webhook-router/resend-webhook-call.ts::resendWebhookCallRoute | packages/trpc/server/webhook-router/router.ts:25 | resend: resendWebhookCallRoute |  |  |
|  | @documenso/trpc | GET | /api/trpc/webhook.getTeamWebhooks | packages/trpc/server/webhook-router/router.ts::getTeamWebhooks | packages/trpc/server/webhook-router/router.ts:28 | getTeamWebhooks:  |  |  |
|  | @documenso/trpc | GET | /api/trpc/webhook.getWebhookById | packages/trpc/server/webhook-router/router.ts::getWebhookById | packages/trpc/server/webhook-router/router.ts:38 | getWebhookById:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/webhook.createWebhook | packages/trpc/server/webhook-router/router.ts::createWebhook | packages/trpc/server/webhook-router/router.ts:54 | createWebhook:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/webhook.deleteWebhook | packages/trpc/server/webhook-router/router.ts::deleteWebhook | packages/trpc/server/webhook-router/router.ts:86 | deleteWebhook:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/webhook.editWebhook | packages/trpc/server/webhook-router/router.ts::editWebhook | packages/trpc/server/webhook-router/router.ts:102 | editWebhook:  |  |  |
|  | @documenso/trpc | POST | /api/trpc/webhook.testWebhook | packages/trpc/server/webhook-router/router.ts::testWebhook | packages/trpc/server/webhook-router/router.ts:119 | testWebhook:  |  |  |
|  | @documenso/trpc | POST | /api/v2/document/attachment/create | packages/trpc/server/document-router/attachment/create-attachment.ts::createAttachmentRoute | packages/trpc/server/document-router/attachment/create-attachment.ts:13 | /document/attachment/create |  | document.attachment.create |
|  | @documenso/trpc | POST | /api/v2/document/attachment/delete | packages/trpc/server/document-router/attachment/delete-attachment.ts::deleteAttachmentRoute | packages/trpc/server/document-router/attachment/delete-attachment.ts:11 | /document/attachment/delete |  | document.attachment.delete |
|  | @documenso/trpc | GET | /api/v2/document/attachment | packages/trpc/server/document-router/attachment/find-attachments.ts::findAttachmentsRoute | packages/trpc/server/document-router/attachment/find-attachments.ts:13 | /document/attachment |  | document.attachment.find |
|  | @documenso/trpc | POST | /api/v2/document/attachment/update | packages/trpc/server/document-router/attachment/update-attachment.ts::updateAttachmentRoute | packages/trpc/server/document-router/attachment/update-attachment.ts:11 | /document/attachment/update |  | document.attachment.update |
|  | @documenso/trpc | POST | /api/v2/document/create/beta | packages/trpc/server/document-router/create-document-temporary.ts::createDocumentTemporaryRoute | packages/trpc/server/document-router/create-document-temporary.types.ts:27 | /document/create/beta |  | document.createDocumentTemporary |
|  | @documenso/trpc | POST | /api/v2/document/create | packages/trpc/server/document-router/create-document.ts::createDocumentRoute | packages/trpc/server/document-router/create-document.types.ts:25 | /document/create |  | document.create |
|  | @documenso/trpc | POST | /api/v2/document/delete | packages/trpc/server/document-router/delete-document.ts::deleteDocumentRoute | packages/trpc/server/document-router/delete-document.types.ts:9 | /document/delete |  | document.delete |
|  | @documenso/trpc | POST | /api/v2/document/distribute | packages/trpc/server/document-router/distribute-document.ts::distributeDocumentRoute | packages/trpc/server/document-router/distribute-document.types.ts:20 | /document/distribute |  | document.distribute |
|  | @documenso/trpc | GET | /api/v2/document/{documentId}/download-beta | packages/trpc/server/document-router/download-document-beta.ts::downloadDocumentBetaRoute | packages/trpc/server/document-router/download-document-beta.types.ts:8 | /document/{documentId}/download-beta |  | document.downloadBeta |
|  | @documenso/trpc | POST | /api/v2/document/duplicate | packages/trpc/server/document-router/duplicate-document.ts::duplicateDocumentRoute | packages/trpc/server/document-router/duplicate-document.types.ts:8 | /document/duplicate |  | document.duplicate |
|  | @documenso/trpc | GET | /api/v2/document | packages/trpc/server/document-router/find-documents.ts::findDocumentsRoute | packages/trpc/server/document-router/find-documents.types.ts:11 | /document |  | document.find |
|  | @documenso/trpc | GET | /api/v2/document/{documentId} | packages/trpc/server/document-router/get-document.ts::getDocumentRoute | packages/trpc/server/document-router/get-document.types.ts:9 | /document/{documentId} |  | document.get |
|  | @documenso/trpc | POST | /api/v2/document/get-many | packages/trpc/server/document-router/get-documents-by-ids.ts::getDocumentsByIdsRoute | packages/trpc/server/document-router/get-documents-by-ids.types.ts:9 | /document/get-many |  | document.getMany |
|  | @documenso/trpc | POST | /api/v2/document/redistribute | packages/trpc/server/document-router/redistribute-document.ts::redistributeDocumentRoute | packages/trpc/server/document-router/redistribute-document.types.ts:9 | /document/redistribute |  | document.redistribute |
|  | @documenso/trpc | POST | /api/v2/document/update | packages/trpc/server/document-router/update-document.ts::updateDocumentRoute | packages/trpc/server/document-router/update-document.types.ts:14 | /document/update |  | document.update |
|  | @documenso/trpc | POST | /api/v2/embedding/create-presign-token | packages/trpc/server/embedding-router/create-embedding-presign-token.ts::createEmbeddingPresignTokenRoute | packages/trpc/server/embedding-router/create-embedding-presign-token.types.ts:8 | /embedding/create-presign-token |  | embeddingPresign.createEmbeddingPresignToken |
|  | @documenso/trpc | POST | /api/v2/embedding/verify-presign-token | packages/trpc/server/embedding-router/verify-embedding-presign-token.ts::verifyEmbeddingPresignTokenRoute | packages/trpc/server/embedding-router/verify-embedding-presign-token.types.ts:8 | /embedding/verify-presign-token |  | embeddingPresign.verifyEmbeddingPresignToken |
|  | @documenso/trpc | POST | /api/v2/envelope/attachment/create | packages/trpc/server/envelope-router/attachment/create-attachment.ts::createAttachmentRoute | packages/trpc/server/envelope-router/attachment/create-attachment.types.ts:9 | /envelope/attachment/create |  | envelope.attachment.create |
|  | @documenso/trpc | POST | /api/v2/envelope/attachment/delete | packages/trpc/server/envelope-router/attachment/delete-attachment.ts::deleteAttachmentRoute | packages/trpc/server/envelope-router/attachment/delete-attachment.types.ts:9 | /envelope/attachment/delete |  | envelope.attachment.delete |
|  | @documenso/trpc | GET | /api/v2/envelope/attachment | packages/trpc/server/envelope-router/attachment/find-attachments.ts::findAttachmentsRoute | packages/trpc/server/envelope-router/attachment/find-attachments.types.ts:9 | /envelope/attachment |  | envelope.attachment.find |
|  | @documenso/trpc | POST | /api/v2/envelope/attachment/update | packages/trpc/server/envelope-router/attachment/update-attachment.ts::updateAttachmentRoute | packages/trpc/server/envelope-router/attachment/update-attachment.types.ts:10 | /envelope/attachment/update |  | envelope.attachment.update |
|  | @documenso/trpc | POST | /api/v2/envelope/cancel | packages/trpc/server/envelope-router/cancel-envelope.ts::cancelEnvelopeRoute | packages/trpc/server/envelope-router/cancel-envelope.types.ts:9 | /envelope/cancel |  | envelope.cancel |
|  | @documenso/trpc | POST | /api/v2/envelope/item/create-many | packages/trpc/server/envelope-router/create-envelope-items.ts::createEnvelopeItemsRoute | packages/trpc/server/envelope-router/create-envelope-items.types.ts:11 | /envelope/item/create-many |  | envelope.item.createMany |
|  | @documenso/trpc | POST | /api/v2/envelope/create | packages/trpc/server/envelope-router/create-envelope.ts::createEnvelopeRoute | packages/trpc/server/envelope-router/create-envelope.types.ts:26 | /envelope/create |  | envelope.create |
|  | @documenso/trpc | POST | /api/v2/envelope/item/delete | packages/trpc/server/envelope-router/delete-envelope-item.ts::deleteEnvelopeItemRoute | packages/trpc/server/envelope-router/delete-envelope-item.types.ts:9 | /envelope/item/delete |  | envelope.item.delete |
|  | @documenso/trpc | POST | /api/v2/envelope/delete | packages/trpc/server/envelope-router/delete-envelope.ts::deleteEnvelopeRoute | packages/trpc/server/envelope-router/delete-envelope.types.ts:9 | /envelope/delete |  | envelope.delete |
|  | @documenso/trpc | POST | /api/v2/envelope/distribute | packages/trpc/server/envelope-router/distribute-envelope.ts::distributeEnvelopeRoute | packages/trpc/server/envelope-router/distribute-envelope.types.ts:11 | /envelope/distribute |  | envelope.distribute |
|  | @documenso/trpc | POST | /api/v2/envelope/duplicate | packages/trpc/server/envelope-router/duplicate-envelope.ts::duplicateEnvelopeRoute | packages/trpc/server/envelope-router/duplicate-envelope.types.ts:8 | /envelope/duplicate |  | envelope.duplicate |
|  | @documenso/trpc | POST | /api/v2/envelope/field/create-many | packages/trpc/server/envelope-router/envelope-fields/create-envelope-fields.ts::createEnvelopeFieldsRoute | packages/trpc/server/envelope-router/envelope-fields/create-envelope-fields.types.ts:17 | /envelope/field/create-many |  | envelope.field.createMany |
|  | @documenso/trpc | POST | /api/v2/envelope/field/delete | packages/trpc/server/envelope-router/envelope-fields/delete-envelope-field.ts::deleteEnvelopeFieldRoute | packages/trpc/server/envelope-router/envelope-fields/delete-envelope-field.types.ts:9 | /envelope/field/delete |  | envelope.field.delete |
|  | @documenso/trpc | GET | /api/v2/envelope/field/{fieldId} | packages/trpc/server/envelope-router/envelope-fields/get-envelope-field.ts::getEnvelopeFieldRoute | packages/trpc/server/envelope-router/envelope-fields/get-envelope-field.types.ts:9 | /envelope/field/{fieldId} |  | envelope.field.get |
|  | @documenso/trpc | POST | /api/v2/envelope/field/update-many | packages/trpc/server/envelope-router/envelope-fields/update-envelope-fields.ts::updateEnvelopeFieldsRoute | packages/trpc/server/envelope-router/envelope-fields/update-envelope-fields.types.ts:11 | /envelope/field/update-many |  | envelope.field.updateMany |
|  | @documenso/trpc | POST | /api/v2/envelope/recipient/create-many | packages/trpc/server/envelope-router/envelope-recipients/create-envelope-recipients.ts::createEnvelopeRecipientsRoute | packages/trpc/server/envelope-router/envelope-recipients/create-envelope-recipients.types.ts:15 | /envelope/recipient/create-many |  | envelope.recipient.createMany |
|  | @documenso/trpc | POST | /api/v2/envelope/recipient/delete | packages/trpc/server/envelope-router/envelope-recipients/delete-envelope-recipient.ts::deleteEnvelopeRecipientRoute | packages/trpc/server/envelope-router/envelope-recipients/delete-envelope-recipient.types.ts:9 | /envelope/recipient/delete |  | envelope.recipient.delete |
|  | @documenso/trpc | GET | /api/v2/envelope/recipient/{recipientId} | packages/trpc/server/envelope-router/envelope-recipients/get-envelope-recipient.ts::getEnvelopeRecipientRoute | packages/trpc/server/envelope-router/envelope-recipients/get-envelope-recipient.types.ts:9 | /envelope/recipient/{recipientId} |  | envelope.recipient.get |
|  | @documenso/trpc | POST | /api/v2/envelope/recipient/{recipientId}/reject | packages/trpc/server/envelope-router/envelope-recipients/reject-envelope-recipient-on-behalf-of.ts::rejectEnvelopeRecipientOnBehalfOfRoute | packages/trpc/server/envelope-router/envelope-recipients/reject-envelope-recipient-on-behalf-of.types.ts:10 | /envelope/recipient/{recipientId}/reject |  | envelope.recipient.rejectOnBehalfOf |
|  | @documenso/trpc | POST | /api/v2/envelope/recipient/update-many | packages/trpc/server/envelope-router/envelope-recipients/update-envelope-recipients.ts::updateEnvelopeRecipientsRoute | packages/trpc/server/envelope-router/envelope-recipients/update-envelope-recipients.types.ts:15 | /envelope/recipient/update-many |  | envelope.recipient.updateMany |
|  | @documenso/trpc | GET | /api/v2/envelope/{envelopeId}/audit-log | packages/trpc/server/envelope-router/find-envelope-audit-logs.ts::findEnvelopeAuditLogsRoute | packages/trpc/server/envelope-router/find-envelope-audit-logs.types.ts:10 | /envelope/{envelopeId}/audit-log |  | envelope.auditLog.find |
|  | @documenso/trpc | GET | /api/v2/envelope | packages/trpc/server/envelope-router/find-envelopes.ts::findEnvelopesRoute | packages/trpc/server/envelope-router/find-envelopes.types.ts:11 | /envelope |  | envelope.find |
|  | @documenso/trpc | GET | /api/v2/envelope/{envelopeId} | packages/trpc/server/envelope-router/get-envelope.ts::getEnvelopeRoute | packages/trpc/server/envelope-router/get-envelope.types.ts:9 | /envelope/{envelopeId} |  | envelope.get |
|  | @documenso/trpc | POST | /api/v2/envelope/get-many | packages/trpc/server/envelope-router/get-envelopes-by-ids.ts::getEnvelopesByIdsRoute | packages/trpc/server/envelope-router/get-envelopes-by-ids.types.ts:9 | /envelope/get-many |  | envelope.getMany |
|  | @documenso/trpc | POST | /api/v2/envelope/redistribute | packages/trpc/server/envelope-router/redistribute-envelope.ts::redistributeEnvelopeRoute | packages/trpc/server/envelope-router/redistribute-envelope.types.ts:10 | /envelope/redistribute |  | envelope.redistribute |
|  | @documenso/trpc | POST | /api/v2/envelope/item/update-many | packages/trpc/server/envelope-router/update-envelope-items.ts::updateEnvelopeItemsRoute | packages/trpc/server/envelope-router/update-envelope-items.types.ts:10 | /envelope/item/update-many |  | envelope.item.updateMany |
|  | @documenso/trpc | POST | /api/v2/envelope/update | packages/trpc/server/envelope-router/update-envelope.ts::updateEnvelopeRoute | packages/trpc/server/envelope-router/update-envelope.types.ts:13 | /envelope/update |  | envelope.update |
|  | @documenso/trpc | POST | /api/v2/envelope/use | packages/trpc/server/envelope-router/use-envelope.ts::useEnvelopeRoute | packages/trpc/server/envelope-router/use-envelope.types.ts:29 | /envelope/use |  | envelope.use |
|  | @documenso/trpc | GET | /api/v2/document/field/{fieldId} | packages/trpc/server/field-router/router.ts::getDocumentField | packages/trpc/server/field-router/router.ts:52 | /document/field/{fieldId} |  | field.getDocumentField |
|  | @documenso/trpc | POST | /api/v2/document/field/create | packages/trpc/server/field-router/router.ts::createDocumentField | packages/trpc/server/field-router/router.ts:87 | /document/field/create |  | field.createDocumentField |
|  | @documenso/trpc | POST | /api/v2/document/field/create-many | packages/trpc/server/field-router/router.ts::createDocumentFields | packages/trpc/server/field-router/router.ts:135 | /document/field/create-many |  | field.createDocumentFields |
|  | @documenso/trpc | POST | /api/v2/document/field/update | packages/trpc/server/field-router/router.ts::updateDocumentField | packages/trpc/server/field-router/router.ts:179 | /document/field/update |  | field.updateDocumentField |
|  | @documenso/trpc | POST | /api/v2/document/field/update-many | packages/trpc/server/field-router/router.ts::updateDocumentFields | packages/trpc/server/field-router/router.ts:221 | /document/field/update-many |  | field.updateDocumentFields |
|  | @documenso/trpc | POST | /api/v2/document/field/delete | packages/trpc/server/field-router/router.ts::deleteDocumentField | packages/trpc/server/field-router/router.ts:261 | /document/field/delete |  | field.deleteDocumentField |
|  | @documenso/trpc | POST | /api/v2/template/field/create | packages/trpc/server/field-router/router.ts::createTemplateField | packages/trpc/server/field-router/router.ts:337 | /template/field/create |  | field.createTemplateField |
|  | @documenso/trpc | GET | /api/v2/template/field/{fieldId} | packages/trpc/server/field-router/router.ts::getTemplateField | packages/trpc/server/field-router/router.ts:385 | /template/field/{fieldId} |  | field.getTemplateField |
|  | @documenso/trpc | POST | /api/v2/template/field/create-many | packages/trpc/server/field-router/router.ts::createTemplateFields | packages/trpc/server/field-router/router.ts:420 | /template/field/create-many |  | field.createTemplateFields |
|  | @documenso/trpc | POST | /api/v2/template/field/update | packages/trpc/server/field-router/router.ts::updateTemplateField | packages/trpc/server/field-router/router.ts:464 | /template/field/update |  | field.updateTemplateField |
|  | @documenso/trpc | POST | /api/v2/template/field/update-many | packages/trpc/server/field-router/router.ts::updateTemplateFields | packages/trpc/server/field-router/router.ts:506 | /template/field/update-many |  | field.updateTemplateFields |
|  | @documenso/trpc | POST | /api/v2/template/field/delete | packages/trpc/server/field-router/router.ts::deleteTemplateField | packages/trpc/server/field-router/router.ts:546 | /template/field/delete |  | field.deleteTemplateField |
|  | @documenso/trpc | GET | /api/v2/folder | packages/trpc/server/folder-router/router.ts::findFolders | packages/trpc/server/folder-router/router.ts:74 | /folder |  | folder.findFolders |
|  | @documenso/trpc | POST | /api/v2/folder/create | packages/trpc/server/folder-router/router.ts::createFolder | packages/trpc/server/folder-router/router.ts:150 | /folder/create |  | folder.createFolder |
|  | @documenso/trpc | POST | /api/v2/folder/update | packages/trpc/server/folder-router/router.ts::updateFolder | packages/trpc/server/folder-router/router.ts:202 | /folder/update |  | folder.updateFolder |
|  | @documenso/trpc | POST | /api/v2/folder/delete | packages/trpc/server/folder-router/router.ts::deleteFolder | packages/trpc/server/folder-router/router.ts:239 | /folder/delete |  | folder.deleteFolder |
|  | @documenso/trpc | GET | /api/v2/document/recipient/{recipientId} | packages/trpc/server/recipient-router/router.ts::getDocumentRecipient | packages/trpc/server/recipient-router/router.ts:61 | /document/recipient/{recipientId} |  | recipient.getDocumentRecipient |
|  | @documenso/trpc | POST | /api/v2/document/recipient/create | packages/trpc/server/recipient-router/router.ts::createDocumentRecipient | packages/trpc/server/recipient-router/router.ts:96 | /document/recipient/create |  | recipient.createDocumentRecipient |
|  | @documenso/trpc | POST | /api/v2/document/recipient/create-many | packages/trpc/server/recipient-router/router.ts::createDocumentRecipients | packages/trpc/server/recipient-router/router.ts:137 | /document/recipient/create-many |  | recipient.createDocumentRecipients |
|  | @documenso/trpc | POST | /api/v2/document/recipient/update | packages/trpc/server/recipient-router/router.ts::updateDocumentRecipient | packages/trpc/server/recipient-router/router.ts:176 | /document/recipient/update |  | recipient.updateDocumentRecipient |
|  | @documenso/trpc | POST | /api/v2/document/recipient/update-many | packages/trpc/server/recipient-router/router.ts::updateDocumentRecipients | packages/trpc/server/recipient-router/router.ts:217 | /document/recipient/update-many |  | recipient.updateDocumentRecipients |
|  | @documenso/trpc | POST | /api/v2/document/recipient/delete | packages/trpc/server/recipient-router/router.ts::deleteDocumentRecipient | packages/trpc/server/recipient-router/router.ts:256 | /document/recipient/delete |  | recipient.deleteDocumentRecipient |
|  | @documenso/trpc | GET | /api/v2/template/recipient/{recipientId} | packages/trpc/server/recipient-router/router.ts::getTemplateRecipient | packages/trpc/server/recipient-router/router.ts:328 | /template/recipient/{recipientId} |  | recipient.getTemplateRecipient |
|  | @documenso/trpc | POST | /api/v2/template/recipient/create | packages/trpc/server/recipient-router/router.ts::createTemplateRecipient | packages/trpc/server/recipient-router/router.ts:363 | /template/recipient/create |  | recipient.createTemplateRecipient |
|  | @documenso/trpc | POST | /api/v2/template/recipient/create-many | packages/trpc/server/recipient-router/router.ts::createTemplateRecipients | packages/trpc/server/recipient-router/router.ts:404 | /template/recipient/create-many |  | recipient.createTemplateRecipients |
|  | @documenso/trpc | POST | /api/v2/template/recipient/update | packages/trpc/server/recipient-router/router.ts::updateTemplateRecipient | packages/trpc/server/recipient-router/router.ts:443 | /template/recipient/update |  | recipient.updateTemplateRecipient |
|  | @documenso/trpc | POST | /api/v2/template/recipient/update-many | packages/trpc/server/recipient-router/router.ts::updateTemplateRecipients | packages/trpc/server/recipient-router/router.ts:484 | /template/recipient/update-many |  | recipient.updateTemplateRecipients |
|  | @documenso/trpc | POST | /api/v2/template/recipient/delete | packages/trpc/server/recipient-router/router.ts::deleteTemplateRecipient | packages/trpc/server/recipient-router/router.ts:523 | /template/recipient/delete |  | recipient.deleteTemplateRecipient |
|  | @documenso/trpc | POST | /api/v2/template/get-many | packages/trpc/server/template-router/get-templates-by-ids.ts::getTemplatesByIdsRoute | packages/trpc/server/template-router/get-templates-by-ids.types.ts:9 | /template/get-many |  | template.getMany |
|  | @documenso/trpc | GET | /api/v2/template | packages/trpc/server/template-router/router.ts::findTemplates | packages/trpc/server/template-router/router.ts:76 | /template |  | template.findTemplates |
|  | @documenso/trpc | GET | /api/v2/template/{templateId} | packages/trpc/server/template-router/router.ts::getTemplateById | packages/trpc/server/template-router/router.ts:162 | /template/{templateId} |  | template.getTemplateById |
|  | @documenso/trpc | POST | /api/v2/template/create | packages/trpc/server/template-router/router.ts::createTemplate | packages/trpc/server/template-router/router.ts:208 | /template/create |  | template.createTemplate |
|  | @documenso/trpc | POST | /api/v2/template/create/beta | packages/trpc/server/template-router/router.ts::createTemplateTemporary | packages/trpc/server/template-router/router.ts:299 | /template/create/beta |  | template.createTemplateTemporary |
|  | @documenso/trpc | POST | /api/v2/template/update | packages/trpc/server/template-router/router.ts::updateTemplate | packages/trpc/server/template-router/router.ts:385 | /template/update |  | template.updateTemplate |
|  | @documenso/trpc | POST | /api/v2/template/duplicate | packages/trpc/server/template-router/router.ts::duplicateTemplate | packages/trpc/server/template-router/router.ts:431 | /template/duplicate |  | template.duplicateTemplate |
|  | @documenso/trpc | POST | /api/v2/template/delete | packages/trpc/server/template-router/router.ts::deleteTemplate | packages/trpc/server/template-router/router.ts:471 | /template/delete |  | template.deleteTemplate |
|  | @documenso/trpc | POST | /api/v2/template/use | packages/trpc/server/template-router/router.ts::createDocumentFromTemplate | packages/trpc/server/template-router/router.ts:511 | /template/use |  | template.createDocumentFromTemplate |
|  | @documenso/trpc | POST | /api/v2/template/direct/create | packages/trpc/server/template-router/router.ts::createTemplateDirectLink | packages/trpc/server/template-router/router.ts:670 | /template/direct/create |  | template.createTemplateDirectLink |
|  | @documenso/trpc | POST | /api/v2/template/direct/delete | packages/trpc/server/template-router/router.ts::deleteTemplateDirectLink | packages/trpc/server/template-router/router.ts:747 | /template/direct/delete |  | template.deleteTemplateDirectLink |
|  | @documenso/trpc | POST | /api/v2/template/direct/toggle | packages/trpc/server/template-router/router.ts::toggleTemplateDirectLink | packages/trpc/server/template-router/router.ts:781 | /template/direct/toggle |  | template.toggleTemplateDirectLink |
|  | @documenso/remix | GET | /api/avatar/:id | apps/remix/app/routes/api+/avatar.$id.tsx::loader | apps/remix/app/routes/api+/avatar.$id.tsx:5 | loader |  |  |
|  | @documenso/remix | GET | /api/branding/logo/organisation/:orgId | apps/remix/app/routes/api+/branding.logo.organisation.$orgId.ts::loader | apps/remix/app/routes/api+/branding.logo.organisation.$orgId.ts:10 | loader |  |  |
|  | @documenso/remix | GET | /api/branding/logo/team/:teamId | apps/remix/app/routes/api+/branding.logo.team.$teamId.ts::loader | apps/remix/app/routes/api+/branding.logo.team.$teamId.ts:10 | loader |  |  |
|  | @documenso/remix | GET | /api/certificate-status | apps/remix/app/routes/api+/certificate-status.ts::loader | apps/remix/app/routes/api+/certificate-status.ts:3 | loader |  |  |
|  | @documenso/remix | GET | /api/health | apps/remix/app/routes/api+/health.ts::loader | apps/remix/app/routes/api+/health.ts:6 | loader |  |  |
|  | @documenso/remix | GET | /api/limits | apps/remix/app/routes/api+/limits.tsx::loader | apps/remix/app/routes/api+/limits.tsx:5 | loader |  |  |
|  | @documenso/remix | POST | /api/locale | apps/remix/app/routes/api+/locale.tsx::action | apps/remix/app/routes/api+/locale.tsx:6 | action |  |  |
|  | @documenso/remix | POST | /api/preferred-team | apps/remix/app/routes/api+/preferred-team.tsx::action | apps/remix/app/routes/api+/preferred-team.tsx:8 | action |  |  |
|  | @documenso/remix | POST | /api/stripe/webhook | packages/ee/server-only/stripe/webhook/handler.ts::stripeWebhookHandler | apps/remix/app/routes/api+/stripe.webhook.ts:5 | action |  |  |
|  | @documenso/remix | POST | /api/theme | apps/remix/app/routes/api+/theme.tsx::action | apps/remix/app/routes/api+/theme.tsx:5 | action |  |  |
|  | @documenso/remix | POST | /api/user-preferences | apps/remix/app/routes/api+/user-preferences.tsx::action | apps/remix/app/routes/api+/user-preferences.tsx:10 | action |  |  |
|  | @documenso/remix | POST | /api/webhook/trigger | packages/lib/server-only/webhooks/trigger/handler.ts::handlerTriggerWebhooks | apps/remix/app/routes/api+/webhook.trigger.ts:6 | action |  |  |
|  | @documenso/remix | GET | /ingest/* | apps/remix/app/routes/_redirects+/ingest.$.tsx::loader | apps/remix/app/routes/_redirects+/ingest.$.tsx:49 | loader |  |  |
|  | @documenso/remix | POST | /ingest/* | apps/remix/app/routes/_redirects+/ingest.$.tsx::action | apps/remix/app/routes/_redirects+/ingest.$.tsx:53 | action |  |  |
|  | @documenso/remix | GET | /share/:slug/opengraph | apps/remix/app/routes/_share+/share.$slug.opengraph.tsx::loader | apps/remix/app/routes/_share+/share.$slug.opengraph.tsx:21 | loader |  |  |
| page | @documenso/remix | GET | /admin | apps/remix/app/routes/_authenticated+/admin+/_index.tsx::AdminPage | apps/remix/app/routes/_authenticated+/admin+/_index.tsx:7 | AdminPage |  |  |
| page | @documenso/remix | GET | /admin/claims | apps/remix/app/routes/_authenticated+/admin+/claims.tsx::loader | apps/remix/app/routes/_authenticated+/admin+/claims.tsx:12 | loader |  |  |
| page | @documenso/remix | GET | /admin/documents/:id | apps/remix/app/routes/_authenticated+/admin+/documents.$id.tsx::loader | apps/remix/app/routes/_authenticated+/admin+/documents.$id.tsx:27 | loader |  |  |
| page | @documenso/remix | GET | /admin/documents | apps/remix/app/routes/_authenticated+/admin+/documents._index.tsx::AdminDocumentsPage | apps/remix/app/routes/_authenticated+/admin+/documents._index.tsx:20 | AdminDocumentsPage |  |  |
| page | @documenso/remix | GET | /admin/email-domains/:id | apps/remix/app/routes/_authenticated+/admin+/email-domains.$id.tsx::AdminEmailDomainDetailPage | apps/remix/app/routes/_authenticated+/admin+/email-domains.$id.tsx:41 | AdminEmailDomainDetailPage |  |  |
| page | @documenso/remix | GET | /admin/email-domains | apps/remix/app/routes/_authenticated+/admin+/email-domains._index.tsx::AdminEmailDomainsPage | apps/remix/app/routes/_authenticated+/admin+/email-domains._index.tsx:20 | AdminEmailDomainsPage |  |  |
| page | @documenso/remix | GET | /admin/email-transports | apps/remix/app/routes/_authenticated+/admin+/email-transports._index.tsx::AdminEmailTransportsPage | apps/remix/app/routes/_authenticated+/admin+/email-transports._index.tsx:9 | AdminEmailTransportsPage |  |  |
| page | @documenso/remix | GET | /admin/organisation-insights/:id | apps/remix/app/routes/_authenticated+/admin+/organisation-insights.$id.tsx::loader | apps/remix/app/routes/_authenticated+/admin+/organisation-insights.$id.tsx:12 | loader |  |  |
| page | @documenso/remix | GET | /admin/organisation-insights | apps/remix/app/routes/_authenticated+/admin+/organisation-insights._index.tsx::loader | apps/remix/app/routes/_authenticated+/admin+/organisation-insights._index.tsx:13 | loader |  |  |
| page | @documenso/remix | GET | /admin/organisation-stats | apps/remix/app/routes/_authenticated+/admin+/organisation-stats._index.tsx::OrganisationStats | apps/remix/app/routes/_authenticated+/admin+/organisation-stats._index.tsx:51 | OrganisationStats |  |  |
| page | @documenso/remix | GET | /admin/organisations/:id | apps/remix/app/routes/_authenticated+/admin+/organisations.$id.tsx::OrganisationGroupSettingsPage | apps/remix/app/routes/_authenticated+/admin+/organisations.$id.tsx:62 | OrganisationGroupSettingsPage |  |  |
| page | @documenso/remix | GET | /admin/organisations | apps/remix/app/routes/_authenticated+/admin+/organisations._index.tsx::Organisations | apps/remix/app/routes/_authenticated+/admin+/organisations._index.tsx:8 | Organisations |  |  |
| page | @documenso/remix | GET | /admin/site-settings | apps/remix/app/routes/_authenticated+/admin+/site-settings.tsx::loader | apps/remix/app/routes/_authenticated+/admin+/site-settings.tsx:12 | loader |  |  |
| page | @documenso/remix | GET | /admin/stats | apps/remix/app/routes/_authenticated+/admin+/stats.tsx::loader | apps/remix/app/routes/_authenticated+/admin+/stats.tsx:37 | loader |  |  |
| page | @documenso/remix | GET | /admin/teams/:id | apps/remix/app/routes/_authenticated+/admin+/teams.$id.tsx::AdminTeamPage | apps/remix/app/routes/_authenticated+/admin+/teams.$id.tsx:26 | AdminTeamPage |  |  |
| page | @documenso/remix | GET | /admin/unsealed-documents | apps/remix/app/routes/_authenticated+/admin+/unsealed-documents._index.tsx::AdminUnsealedDocumentsPage | apps/remix/app/routes/_authenticated+/admin+/unsealed-documents._index.tsx:19 | AdminUnsealedDocumentsPage |  |  |
| page | @documenso/remix | GET | /admin/users/:id | apps/remix/app/routes/_authenticated+/admin+/users.$id.tsx::UserPage | apps/remix/app/routes/_authenticated+/admin+/users.$id.tsx:33 | UserPage |  |  |
| page | @documenso/remix | GET | /admin/users | apps/remix/app/routes/_authenticated+/admin+/users._index.tsx::loader | apps/remix/app/routes/_authenticated+/admin+/users._index.tsx:9 | loader |  |  |
| page | @documenso/remix | GET | /dashboard | apps/remix/app/routes/_authenticated+/dashboard.tsx::DashboardPage | apps/remix/app/routes/_authenticated+/dashboard.tsx:30 | DashboardPage |  |  |
| page | @documenso/remix | GET | /inbox | apps/remix/app/routes/_authenticated+/inbox.tsx::InboxPage | apps/remix/app/routes/_authenticated+/inbox.tsx:16 | InboxPage |  |  |
| page | @documenso/remix | GET | /o/:orgUrl | apps/remix/app/routes/_authenticated+/o.$orgUrl._index.tsx::OrganisationSettingsTeamsPage | apps/remix/app/routes/_authenticated+/o.$orgUrl._index.tsx:38 | OrganisationSettingsTeamsPage |  |  |
| page | @documenso/remix | GET | /o/:orgUrl/analytics | apps/remix/app/routes/_authenticated+/o.$orgUrl.analytics._index.tsx::loader | apps/remix/app/routes/_authenticated+/o.$orgUrl.analytics._index.tsx:36 | loader |  |  |
| page | @documenso/remix | GET | /o/:orgUrl/settings/billing | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.billing.tsx::TeamsSettingBillingPage | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.billing.tsx:23 | TeamsSettingBillingPage |  |  |
| page | @documenso/remix | GET | /o/:orgUrl/settings/branding | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.branding.tsx::OrganisationSettingsBrandingPage | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.branding.tsx:28 | OrganisationSettingsBrandingPage |  |  |
| page | @documenso/remix | GET | /o/:orgUrl/settings/certificates | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.certificates.tsx::OrganisationSettingsCertificatesPage | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.certificates.tsx:13 | OrganisationSettingsCertificatesPage |  |  |
| page | @documenso/remix | GET | /o/:orgUrl/settings/document | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.document.tsx::OrganisationSettingsDocumentPage | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.document.tsx:20 | OrganisationSettingsDocumentPage |  |  |
| page | @documenso/remix | GET | /o/:orgUrl/settings/email-domains/:id | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.email-domains.$id.tsx::OrganisationEmailDomainSettingsPage | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.email-domains.$id.tsx:34 | OrganisationEmailDomainSettingsPage |  |  |
| page | @documenso/remix | GET | /o/:orgUrl/settings/email-domains | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.email-domains._index.tsx::OrganisationSettingsEmailDomains | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.email-domains._index.tsx:20 | OrganisationSettingsEmailDomains |  |  |
| page | @documenso/remix | GET | /o/:orgUrl/settings/email | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.email.tsx::OrganisationSettingsGeneral | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.email.tsx:16 | OrganisationSettingsGeneral |  |  |
| page | @documenso/remix | GET | /o/:orgUrl/settings/general | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.general.tsx::OrganisationSettingsGeneral | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.general.tsx:18 | OrganisationSettingsGeneral |  |  |
| page | @documenso/remix | GET | /o/:orgUrl/settings/groups/:id | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.groups.$id.tsx::OrganisationGroupSettingsPage | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.groups.$id.tsx:41 | OrganisationGroupSettingsPage |  |  |
| page | @documenso/remix | GET | /o/:orgUrl/settings/groups | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.groups._index.tsx::TeamsSettingsMembersPage | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.groups._index.tsx:7 | TeamsSettingsMembersPage |  |  |
| page | @documenso/remix | GET | /o/:orgUrl/settings/members | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.members.tsx::TeamsSettingsMembersPage | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.members.tsx:14 | TeamsSettingsMembersPage |  |  |
| page | @documenso/remix | GET | /o/:orgUrl/settings/reminders | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.reminders.tsx::OrganisationSettingsRemindersPage | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.reminders.tsx:13 | OrganisationSettingsRemindersPage |  |  |
| page | @documenso/remix | GET | /o/:orgUrl/settings/sso | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.sso.tsx::OrganisationSettingSSOLoginPage | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.sso.tsx:64 | OrganisationSettingSSOLoginPage |  |  |
| page | @documenso/remix | GET | /o/:orgUrl/settings/teams | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.teams.tsx::OrganisationSettingsTeamsPage | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.teams.tsx:9 | OrganisationSettingsTeamsPage |  |  |
| page | @documenso/remix | GET | /o/:orgUrl/support | apps/remix/app/routes/_authenticated+/o.$orgUrl.support.tsx::SupportPage | apps/remix/app/routes/_authenticated+/o.$orgUrl.support.tsx:18 | SupportPage |  |  |
| page | @documenso/remix | GET | /settings/billing | apps/remix/app/routes/_authenticated+/settings+/billing.tsx::SettingsBilling | apps/remix/app/routes/_authenticated+/settings+/billing.tsx:12 | SettingsBilling |  |  |
| page | @documenso/remix | GET | /settings/organisations | apps/remix/app/routes/_authenticated+/settings+/organisations.tsx::TeamsSettingsPage | apps/remix/app/routes/_authenticated+/settings+/organisations.tsx:9 | TeamsSettingsPage |  |  |
| page | @documenso/remix | GET | /settings/profile | apps/remix/app/routes/_authenticated+/settings+/profile.tsx::SettingsProfile | apps/remix/app/routes/_authenticated+/settings+/profile.tsx:20 | SettingsProfile |  |  |
| page | @documenso/remix | GET | /settings/security | apps/remix/app/routes/_authenticated+/settings+/security._index.tsx::loader | apps/remix/app/routes/_authenticated+/settings+/security._index.tsx:27 | loader |  |  |
| page | @documenso/remix | GET | /settings/security/activity | apps/remix/app/routes/_authenticated+/settings+/security.activity.tsx::SettingsSecurityActivity | apps/remix/app/routes/_authenticated+/settings+/security.activity.tsx:12 | SettingsSecurityActivity |  |  |
| page | @documenso/remix | GET | /settings/security/linked-accounts | apps/remix/app/routes/_authenticated+/settings+/security.linked-accounts.tsx::SettingsSecurityLinkedAccounts | apps/remix/app/routes/_authenticated+/settings+/security.linked-accounts.tsx:30 | SettingsSecurityLinkedAccounts |  |  |
| page | @documenso/remix | GET | /settings/security/passkeys | apps/remix/app/routes/_authenticated+/settings+/security.passkeys.tsx::SettingsPasskeys | apps/remix/app/routes/_authenticated+/settings+/security.passkeys.tsx:13 | SettingsPasskeys |  |  |
| page | @documenso/remix | GET | /settings/security/sessions | apps/remix/app/routes/_authenticated+/settings+/security.sessions.tsx::SettingsSecuritySessions | apps/remix/app/routes/_authenticated+/settings+/security.sessions.tsx:28 | SettingsSecuritySessions |  |  |
| page | @documenso/remix | GET | /t/:teamUrl/analytics | apps/remix/app/routes/_authenticated+/t.$teamUrl+/analytics._index.tsx::loader | apps/remix/app/routes/_authenticated+/t.$teamUrl+/analytics._index.tsx:34 | loader |  |  |
| page | @documenso/remix | GET | /t/:teamUrl/documents/:id | apps/remix/app/routes/_authenticated+/t.$teamUrl+/documents.$id._index.tsx::DocumentPage | apps/remix/app/routes/_authenticated+/t.$teamUrl+/documents.$id._index.tsx:45 | DocumentPage |  |  |
| page | @documenso/remix | GET | /t/:teamUrl/documents/:id/edit | apps/remix/app/routes/_authenticated+/t.$teamUrl+/documents.$id.edit.tsx::EnvelopeEditorPage | apps/remix/app/routes/_authenticated+/t.$teamUrl+/documents.$id.edit.tsx:20 | EnvelopeEditorPage |  |  |
| page | @documenso/remix | GET | /t/:teamUrl/documents/:id/legacy_editor | apps/remix/app/routes/_authenticated+/t.$teamUrl+/documents.$id.legacy_editor.tsx::loader | apps/remix/app/routes/_authenticated+/t.$teamUrl+/documents.$id.legacy_editor.tsx:20 | loader |  |  |
| page | @documenso/remix | GET | /t/:teamUrl/documents/:id/logs | apps/remix/app/routes/_authenticated+/t.$teamUrl+/documents.$id.logs.tsx::loader | apps/remix/app/routes/_authenticated+/t.$teamUrl+/documents.$id.logs.tsx:27 | loader |  |  |
| page | @documenso/remix | GET | /t/:teamUrl/documents | apps/remix/app/routes/_authenticated+/t.$teamUrl+/documents._index.tsx::DocumentsPage | apps/remix/app/routes/_authenticated+/t.$teamUrl+/documents._index.tsx:51 | DocumentsPage |  |  |
| page | @documenso/remix | GET | /t/:teamUrl/documents/f/:folderId | apps/remix/app/routes/_authenticated+/t.$teamUrl+/documents.f.$folderId._index.tsx::DocumentPage | apps/remix/app/routes/_authenticated+/t.$teamUrl+/documents.f.$folderId._index.tsx:5 | DocumentPage |  |  |
| page | @documenso/remix | GET | /t/:teamUrl/documents/folders | apps/remix/app/routes/_authenticated+/t.$teamUrl+/documents.folders._index.tsx::DocumentsFoldersPage | apps/remix/app/routes/_authenticated+/t.$teamUrl+/documents.folders._index.tsx:25 | DocumentsFoldersPage |  |  |
| page | @documenso/remix | GET | /t/:teamUrl/settings/branding | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.branding.tsx::TeamsSettingsPage | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.branding.tsx:23 | TeamsSettingsPage |  |  |
| page | @documenso/remix | GET | /t/:teamUrl/settings/certificates | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.certificates.tsx::TeamsSettingsCertificatesPage | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.certificates.tsx:13 | TeamsSettingsCertificatesPage |  |  |
| page | @documenso/remix | GET | /t/:teamUrl/settings/document | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.document.tsx::TeamsSettingsPage | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.document.tsx:14 | TeamsSettingsPage |  |  |
| page | @documenso/remix | GET | /t/:teamUrl/settings/email | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.email.tsx::TeamEmailSettingsGeneral | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.email.tsx:10 | TeamEmailSettingsGeneral |  |  |
| page | @documenso/remix | GET | /t/:teamUrl/settings/general | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.general.tsx::loader | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.general.tsx:31 | loader |  |  |
| page | @documenso/remix | GET | /t/:teamUrl/settings/groups | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.groups.tsx::TeamsSettingsGroupsPage | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.groups.tsx:14 | TeamsSettingsGroupsPage |  |  |
| page | @documenso/remix | GET | /t/:teamUrl/settings/members | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.members.tsx::TeamsSettingsMembersPage | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.members.tsx:9 | TeamsSettingsMembersPage |  |  |
| page | @documenso/remix | GET | /t/:teamUrl/settings/public-profile | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.public-profile.tsx::loader | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.public-profile.tsx:36 | loader |  |  |
| page | @documenso/remix | GET | /t/:teamUrl/settings/reminders | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.reminders.tsx::TeamsSettingsRemindersPage | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.reminders.tsx:13 | TeamsSettingsRemindersPage |  |  |
| page | @documenso/remix | GET | /t/:teamUrl/settings/tokens | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.tokens.tsx::ApiTokensPage | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.tokens.tsx:24 | ApiTokensPage |  |  |
| page | @documenso/remix | GET | /t/:teamUrl/settings/webhooks/:id | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.webhooks.$id._index.tsx::WebhookPage | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.webhooks.$id._index.tsx:49 | WebhookPage |  |  |
| page | @documenso/remix | GET | /t/:teamUrl/settings/webhooks | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.webhooks._index.tsx::WebhookPage | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.webhooks._index.tsx:32 | WebhookPage |  |  |
| page | @documenso/remix | GET | /t/:teamUrl/templates/:id | apps/remix/app/routes/_authenticated+/t.$teamUrl+/templates.$id._index.tsx::TemplatePage | apps/remix/app/routes/_authenticated+/t.$teamUrl+/templates.$id._index.tsx:38 | TemplatePage |  |  |
| page | @documenso/remix | GET | /t/:teamUrl/templates/:id/edit | apps/remix/app/routes/_authenticated+/t.$teamUrl+/templates.$id.edit.tsx::EnvelopeEditorPage | apps/remix/app/routes/_authenticated+/t.$teamUrl+/templates.$id.edit.tsx:3 | EnvelopeEditorPage |  |  |
| page | @documenso/remix | GET | /t/:teamUrl/templates/:id/legacy_editor | apps/remix/app/routes/_authenticated+/t.$teamUrl+/templates.$id.legacy_editor.tsx::loader | apps/remix/app/routes/_authenticated+/t.$teamUrl+/templates.$id.legacy_editor.tsx:19 | loader |  |  |
| page | @documenso/remix | GET | /t/:teamUrl/templates | apps/remix/app/routes/_authenticated+/t.$teamUrl+/templates._index.tsx::TemplatesPage | apps/remix/app/routes/_authenticated+/t.$teamUrl+/templates._index.tsx:39 | TemplatesPage |  |  |
| page | @documenso/remix | GET | /t/:teamUrl/templates/f/:folderId | apps/remix/app/routes/_authenticated+/t.$teamUrl+/templates.f.$folderId._index.tsx::TemplatesPage | apps/remix/app/routes/_authenticated+/t.$teamUrl+/templates.f.$folderId._index.tsx:5 | TemplatesPage |  |  |
| page | @documenso/remix | GET | /t/:teamUrl/templates/folders | apps/remix/app/routes/_authenticated+/t.$teamUrl+/templates.folders._index.tsx::TemplatesFoldersPage | apps/remix/app/routes/_authenticated+/t.$teamUrl+/templates.folders._index.tsx:25 | TemplatesFoldersPage |  |  |
| page | @documenso/remix | GET | /__htmltopdf/audit-log | apps/remix/app/routes/_internal+/[__htmltopdf]+/audit-log.tsx::loader | apps/remix/app/routes/_internal+/[__htmltopdf]+/audit-log.tsx:29 | loader |  |  |
| page | @documenso/remix | GET | /__htmltopdf/certificate | apps/remix/app/routes/_internal+/[__htmltopdf]+/certificate.tsx::loader | apps/remix/app/routes/_internal+/[__htmltopdf]+/certificate.tsx:34 | loader |  |  |
| page | @documenso/remix | GET | /p/:url | apps/remix/app/routes/_profile+/p.$url.tsx::loader | apps/remix/app/routes/_profile+/p.$url.tsx:30 | loader |  |  |
| page | @documenso/remix | GET | /d/:token | apps/remix/app/routes/_recipient+/d.$token+/_index.tsx::loader | apps/remix/app/routes/_recipient+/d.$token+/_index.tsx:148 | loader |  |  |
| page | @documenso/remix | GET | /report/:token | apps/remix/app/routes/_recipient+/report.$token.tsx::loader | apps/remix/app/routes/_recipient+/report.$token.tsx:11 | loader |  |  |
| page | @documenso/remix | GET | /sign/:token | apps/remix/app/routes/_recipient+/sign.$token+/_index.tsx::loader | apps/remix/app/routes/_recipient+/sign.$token+/_index.tsx:332 | loader |  |  |
| page | @documenso/remix | GET | /sign/:token/complete | apps/remix/app/routes/_recipient+/sign.$token+/complete.tsx::loader | apps/remix/app/routes/_recipient+/sign.$token+/complete.tsx:34 | loader |  |  |
| page | @documenso/remix | GET | /sign/:token/expired | apps/remix/app/routes/_recipient+/sign.$token+/expired.tsx::loader | apps/remix/app/routes/_recipient+/sign.$token+/expired.tsx:20 | loader |  |  |
| page | @documenso/remix | GET | /sign/:token/rejected | apps/remix/app/routes/_recipient+/sign.$token+/rejected.tsx::loader | apps/remix/app/routes/_recipient+/sign.$token+/rejected.tsx:22 | loader |  |  |
| page | @documenso/remix | GET | /sign/:token/waiting | apps/remix/app/routes/_recipient+/sign.$token+/waiting.tsx::loader | apps/remix/app/routes/_recipient+/sign.$token+/waiting.tsx:19 | loader |  |  |
| page | @documenso/remix | GET | /share/:slug | apps/remix/app/routes/_share+/share.$slug.tsx::loader | apps/remix/app/routes/_share+/share.$slug.tsx:52 | loader |  |  |
| page | @documenso/remix | GET | /articles/signature-disclosure | apps/remix/app/routes/_unauthenticated+/articles.signature-disclosure.tsx::SignatureDisclosure | apps/remix/app/routes/_unauthenticated+/articles.signature-disclosure.tsx:6 | SignatureDisclosure |  |  |
| page | @documenso/remix | GET | /check-email | apps/remix/app/routes/_unauthenticated+/check-email.tsx::ForgotPasswordPage | apps/remix/app/routes/_unauthenticated+/check-email.tsx:12 | ForgotPasswordPage |  |  |
| page | @documenso/remix | GET | /forgot-password | apps/remix/app/routes/_unauthenticated+/forgot-password.tsx::loader | apps/remix/app/routes/_unauthenticated+/forgot-password.tsx:13 | loader |  |  |
| page | @documenso/remix | GET | /o/:orgUrl/signin | apps/remix/app/routes/_unauthenticated+/o.$orgUrl.signin.tsx::loader | apps/remix/app/routes/_unauthenticated+/o.$orgUrl.signin.tsx:46 | loader |  |  |
| page | @documenso/remix | GET | /organisation/invite/:token | apps/remix/app/routes/_unauthenticated+/organisation.invite.$token.tsx::loader | apps/remix/app/routes/_unauthenticated+/organisation.invite.$token.tsx:17 | loader |  |  |
| page | @documenso/remix | GET | /organisation/sso/confirmation/:token | apps/remix/app/routes/_unauthenticated+/organisation.sso.confirmation.$token.tsx::loader | apps/remix/app/routes/_unauthenticated+/organisation.sso.confirmation.$token.tsx:42 | loader |  |  |
| page | @documenso/remix | GET | /reset-password/:token | apps/remix/app/routes/_unauthenticated+/reset-password.$token.tsx::loader | apps/remix/app/routes/_unauthenticated+/reset-password.$token.tsx:16 | loader |  |  |
| page | @documenso/remix | GET | /reset-password | apps/remix/app/routes/_unauthenticated+/reset-password._index.tsx::loader | apps/remix/app/routes/_unauthenticated+/reset-password._index.tsx:13 | loader |  |  |
| page | @documenso/remix | GET | /signin | apps/remix/app/routes/_unauthenticated+/signin.tsx::loader | apps/remix/app/routes/_unauthenticated+/signin.tsx:31 | loader |  |  |
| page | @documenso/remix | GET | /signup | apps/remix/app/routes/_unauthenticated+/signup.tsx::SignUp | apps/remix/app/routes/_unauthenticated+/signup.tsx:46 | SignUp |  |  |
| page | @documenso/remix | GET | /team/verify/email/:token | apps/remix/app/routes/_unauthenticated+/team.verify.email.$token.tsx::loader | apps/remix/app/routes/_unauthenticated+/team.verify.email.$token.tsx:13 | loader |  |  |
| page | @documenso/remix | GET | /unverified-account | apps/remix/app/routes/_unauthenticated+/unverified-account.tsx::UnverifiedAccount | apps/remix/app/routes/_unauthenticated+/unverified-account.tsx:6 | UnverifiedAccount |  |  |
| page | @documenso/remix | GET | /verify-email/:token | apps/remix/app/routes/_unauthenticated+/verify-email.$token.tsx::loader | apps/remix/app/routes/_unauthenticated+/verify-email.$token.tsx:16 | loader |  |  |
| page | @documenso/remix | GET | /verify-email | apps/remix/app/routes/_unauthenticated+/verify-email._index.tsx::EmailVerificationWithoutTokenPage | apps/remix/app/routes/_unauthenticated+/verify-email._index.tsx:13 | EmailVerificationWithoutTokenPage |  |  |
| page | @documenso/remix | GET | /embed/direct/:token | apps/remix/app/routes/embed+/_v0+/direct.$token.tsx::loader | apps/remix/app/routes/embed+/_v0+/direct.$token.tsx:254 | loader |  |  |
| page | @documenso/remix | GET | /embed/sign/:token | apps/remix/app/routes/embed+/_v0+/sign.$token.tsx::loader | apps/remix/app/routes/embed+/_v0+/sign.$token.tsx:382 | loader |  |  |
| page | @documenso/remix | GET | /embed/auth/complete | apps/remix/app/routes/embed+/auth+/complete.tsx::EmbedAuthCompletePage | apps/remix/app/routes/embed+/auth+/complete.tsx:30 | EmbedAuthCompletePage |  |  |
| page | @documenso/remix | GET | /embed/auth/popup | apps/remix/app/routes/embed+/auth+/popup.tsx::EmbedAuthPopupPage | apps/remix/app/routes/embed+/auth+/popup.tsx:107 | EmbedAuthPopupPage |  |  |
| page | @documenso/remix | GET | /embed/playground | apps/remix/app/routes/embed+/playground.tsx::loader | apps/remix/app/routes/embed+/playground.tsx:13 | loader |  |  |
| page | @documenso/remix | GET | /embed/v1/authoring/document/create | apps/remix/app/routes/embed+/v1+/authoring+/document.create.tsx::EmbeddingAuthoringDocumentCreatePage | apps/remix/app/routes/embed+/v1+/authoring+/document.create.tsx:20 | EmbeddingAuthoringDocumentCreatePage |  |  |
| page | @documenso/remix | GET | /embed/v1/authoring/document/edit/:id | apps/remix/app/routes/embed+/v1+/authoring+/document.edit.$id.tsx::loader | apps/remix/app/routes/embed+/v1+/authoring+/document.edit.$id.tsx:30 | loader |  |  |
| page | @documenso/remix | GET | /embed/v1/authoring/template/create | apps/remix/app/routes/embed+/v1+/authoring+/template.create.tsx::EmbeddingAuthoringTemplateCreatePage | apps/remix/app/routes/embed+/v1+/authoring+/template.create.tsx:19 | EmbeddingAuthoringTemplateCreatePage |  |  |
| page | @documenso/remix | GET | /embed/v1/authoring/template/edit/:id | apps/remix/app/routes/embed+/v1+/authoring+/template.edit.$id.tsx::loader | apps/remix/app/routes/embed+/v1+/authoring+/template.edit.$id.tsx:30 | loader |  |  |
| page | @documenso/remix | GET | /embed/v1/authoring/completed/create | apps/remix/app/routes/embed+/v1+/authoring_.completed.create.tsx::EmbeddingAuthoringCompletedPage | apps/remix/app/routes/embed+/v1+/authoring_.completed.create.tsx:6 | EmbeddingAuthoringCompletedPage |  |  |
| page | @documenso/remix | GET | /embed/v1/multisign | apps/remix/app/routes/embed+/v1+/multisign+/_index.tsx::loader | apps/remix/app/routes/embed+/v1+/multisign+/_index.tsx:28 | loader |  |  |
| page | @documenso/remix | GET | /embed/v2/authoring/envelope/create | apps/remix/app/routes/embed+/v2+/authoring+/envelope.create._index.tsx::loader | apps/remix/app/routes/embed+/v2+/authoring+/envelope.create._index.tsx:39 | loader |  |  |
| page | @documenso/remix | GET | /embed/v2/authoring/envelope/edit/:id | apps/remix/app/routes/embed+/v2+/authoring+/envelope.edit.$id.tsx::loader | apps/remix/app/routes/embed+/v2+/authoring+/envelope.edit.$id.tsx:40 | loader |  |  |
| page | @documenso/docs | GET | / | apps/docs/src/app/(home)/page.tsx::HomePage | apps/docs/src/app/(home)/page.tsx:11 | HomePage |  |  |
| page | @documenso/docs | GET | /docs/[[...slug]] | apps/docs/src/app/docs/[[...slug]]/page.tsx::Page | apps/docs/src/app/docs/[[...slug]]/page.tsx:15 | Page |  |  |
| page | @documenso/email | GET | / | packages/email/preview/app/routes/_index.tsx::loader | packages/email/preview/app/routes.ts:4 | routes/_index.tsx |  |  |
| page | @documenso/email | GET | /:slug | packages/email/preview/app/routes/$slug.tsx::loader | packages/email/preview/app/routes.ts:6 | :slug |  |  |
| redirect | @documenso/remix | GET | / | apps/remix/app/routes/_index.tsx::loader | apps/remix/app/routes/_index.tsx:11 | loader |  |  |
| redirect | @documenso/remix | GET | /t/:teamUrl | apps/remix/app/routes/_authenticated+/t.$teamUrl+/_index.tsx::loader | apps/remix/app/routes/_authenticated+/t.$teamUrl+/_index.tsx:6 | loader |  |  |
| redirect | @documenso/remix | GET | /organisation/decline/:token | apps/remix/app/routes/_unauthenticated+/organisation.decline.$token.tsx::loader | apps/remix/app/routes/_unauthenticated+/organisation.decline.$token.tsx:5 | loader |  |  |
|  | @documenso/openpage-api | GET | / | apps/openpage-api/app/route.ts::GET | apps/openpage-api/app/route.ts:11 | GET |  |  |
|  | @documenso/openpage-api | GET | /community | apps/openpage-api/app/community/route.ts::GET | apps/openpage-api/app/community/route.ts:12 | GET |  |  |
|  | @documenso/openpage-api | GET | /community/total-forks | apps/openpage-api/app/community/total-forks/route.ts::GET | apps/openpage-api/app/community/total-forks/route.ts:4 | GET |  |  |
|  | @documenso/openpage-api | GET | /community/total-issues | apps/openpage-api/app/community/total-issues/route.ts::GET | apps/openpage-api/app/community/total-issues/route.ts:4 | GET |  |  |
|  | @documenso/openpage-api | GET | /community/total-prs | apps/openpage-api/app/community/total-prs/route.ts::GET | apps/openpage-api/app/community/total-prs/route.ts:4 | GET |  |  |
|  | @documenso/openpage-api | GET | /community/total-stars | apps/openpage-api/app/community/total-stars/route.ts::GET | apps/openpage-api/app/community/total-stars/route.ts:4 | GET |  |  |
|  | @documenso/openpage-api | GET | /github | apps/openpage-api/app/github/route.ts::GET | apps/openpage-api/app/github/route.ts:12 | GET |  |  |
|  | @documenso/openpage-api | GET | /github/forks | apps/openpage-api/app/github/forks/route.ts::GET | apps/openpage-api/app/github/forks/route.ts:3 | GET |  |  |
|  | @documenso/openpage-api | GET | /github/issues | apps/openpage-api/app/github/issues/route.ts::GET | apps/openpage-api/app/github/issues/route.ts:3 | GET |  |  |
|  | @documenso/openpage-api | GET | /github/prs | apps/openpage-api/app/github/prs/route.ts::GET | apps/openpage-api/app/github/prs/route.ts:3 | GET |  |  |
|  | @documenso/openpage-api | GET | /github/stars | apps/openpage-api/app/github/stars/route.ts::GET | apps/openpage-api/app/github/stars/route.ts:3 | GET |  |  |
|  | @documenso/openpage-api | GET | /growth | apps/openpage-api/app/growth/route.ts::GET | apps/openpage-api/app/growth/route.ts:15 | GET |  |  |
|  | @documenso/openpage-api | GET | /growth/completed-documents | apps/openpage-api/app/growth/completed-documents/route.ts::GET | apps/openpage-api/app/growth/completed-documents/route.ts:4 | GET |  |  |
|  | @documenso/openpage-api | GET | /growth/new-users | apps/openpage-api/app/growth/new-users/route.ts::GET | apps/openpage-api/app/growth/new-users/route.ts:4 | GET |  |  |
|  | @documenso/openpage-api | GET | /growth/signer-conversion | apps/openpage-api/app/growth/signer-conversion/route.ts::GET | apps/openpage-api/app/growth/signer-conversion/route.ts:4 | GET |  |  |
|  | @documenso/openpage-api | GET | /growth/total-completed-documents | apps/openpage-api/app/growth/total-completed-documents/route.ts::GET | apps/openpage-api/app/growth/total-completed-documents/route.ts:4 | GET |  |  |
|  | @documenso/openpage-api | GET | /growth/total-customers | apps/openpage-api/app/growth/total-customers/route.ts::GET | apps/openpage-api/app/growth/total-customers/route.ts:4 | GET |  |  |
|  | @documenso/openpage-api | GET | /growth/total-signer-conversion | apps/openpage-api/app/growth/total-signer-conversion/route.ts::GET | apps/openpage-api/app/growth/total-signer-conversion/route.ts:4 | GET |  |  |
|  | @documenso/openpage-api | GET | /growth/total-users | apps/openpage-api/app/growth/total-users/route.ts::GET | apps/openpage-api/app/growth/total-users/route.ts:4 | GET |  |  |
|  | @documenso/docs | GET | /api/search | apps/docs/src/app/api/search/route.ts::GET | apps/docs/src/app/api/search/route.ts:4 | GET |  |  |
|  | @documenso/docs | GET | /llms.txt | apps/docs/src/app/llms.txt/route.ts::GET | apps/docs/src/app/llms.txt/route.ts:5 | GET |  |  |
|  | @documenso/docs | GET | /llms-full.txt | apps/docs/src/app/llms-full.txt/route.ts::GET | apps/docs/src/app/llms-full.txt/route.ts:5 | GET |  |  |
|  | @documenso/docs | GET | /llms.mdx/docs/[[...slug]] | apps/docs/src/app/llms.mdx/docs/[[...slug]]/route.ts::GET | apps/docs/src/app/llms.mdx/docs/[[...slug]]/route.ts:7 | GET |  |  |
|  | @documenso/docs | GET | /og/docs/[...slug] | apps/docs/src/app/og/docs/[...slug]/route.tsx::GET | apps/docs/src/app/og/docs/[...slug]/route.tsx:27 | GET |  |  |
|  | @documenso/docs | GET | /sitemap.xml | apps/docs/src/app/sitemap.ts::sitemap | apps/docs/src/app/sitemap.ts:7 | sitemap |  |  |
|  | @documenso/docs | GET | /robots.txt | apps/docs/src/app/robots.ts::robots | apps/docs/src/app/robots.ts:3 | robots |  |  |
|  | @documenso/email | POST | /api/render | packages/email/preview/app/routes/api.render.tsx::action | packages/email/preview/app/routes.ts:5 | api/render |  |  |

### page

| module | template | route | title |
| --- | --- | --- | --- |
| @documenso/remix | apps/remix/app/routes/_authenticated+/admin+/_index.tsx | /admin | Admin |
| @documenso/remix | apps/remix/app/routes/_authenticated+/admin+/claims.tsx | /admin/claims | Admin |
| @documenso/remix | apps/remix/app/routes/_authenticated+/admin+/documents.$id.tsx | /admin/documents/:id | Admin |
| @documenso/remix | apps/remix/app/routes/_authenticated+/admin+/documents._index.tsx | /admin/documents | Admin |
| @documenso/remix | apps/remix/app/routes/_authenticated+/admin+/email-domains.$id.tsx | /admin/email-domains/:id | Admin |
| @documenso/remix | apps/remix/app/routes/_authenticated+/admin+/email-domains._index.tsx | /admin/email-domains | Admin |
| @documenso/remix | apps/remix/app/routes/_authenticated+/admin+/email-transports._index.tsx | /admin/email-transports | Admin |
| @documenso/remix | apps/remix/app/routes/_authenticated+/admin+/organisation-insights.$id.tsx | /admin/organisation-insights/:id | Admin |
| @documenso/remix | apps/remix/app/routes/_authenticated+/admin+/organisation-insights._index.tsx | /admin/organisation-insights | Admin |
| @documenso/remix | apps/remix/app/routes/_authenticated+/admin+/organisation-stats._index.tsx | /admin/organisation-stats | Admin |
| @documenso/remix | apps/remix/app/routes/_authenticated+/admin+/organisations.$id.tsx | /admin/organisations/:id | Admin |
| @documenso/remix | apps/remix/app/routes/_authenticated+/admin+/organisations._index.tsx | /admin/organisations | Admin |
| @documenso/remix | apps/remix/app/routes/_authenticated+/admin+/site-settings.tsx | /admin/site-settings | Admin |
| @documenso/remix | apps/remix/app/routes/_authenticated+/admin+/stats.tsx | /admin/stats | Admin |
| @documenso/remix | apps/remix/app/routes/_authenticated+/admin+/teams.$id.tsx | /admin/teams/:id | Admin |
| @documenso/remix | apps/remix/app/routes/_authenticated+/admin+/unsealed-documents._index.tsx | /admin/unsealed-documents | Admin |
| @documenso/remix | apps/remix/app/routes/_authenticated+/admin+/users.$id.tsx | /admin/users/:id | Admin |
| @documenso/remix | apps/remix/app/routes/_authenticated+/admin+/users._index.tsx | /admin/users | Admin |
| @documenso/remix | apps/remix/app/routes/_authenticated+/dashboard.tsx | /dashboard | Dashboard |
| @documenso/remix | apps/remix/app/routes/_authenticated+/inbox.tsx | /inbox | Personal Inbox |
| @documenso/remix | apps/remix/app/routes/_authenticated+/o.$orgUrl._index.tsx | /o/:orgUrl |  |
| @documenso/remix | apps/remix/app/routes/_authenticated+/o.$orgUrl.analytics._index.tsx | /o/:orgUrl/analytics | Analytics |
| @documenso/remix | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.billing.tsx | /o/:orgUrl/settings/billing | Billing |
| @documenso/remix | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.branding.tsx | /o/:orgUrl/settings/branding | Branding Preferences |
| @documenso/remix | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.certificates.tsx | /o/:orgUrl/settings/certificates |  |
| @documenso/remix | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.document.tsx | /o/:orgUrl/settings/document | Document Preferences |
| @documenso/remix | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.email-domains.$id.tsx | /o/:orgUrl/settings/email-domains/:id |  |
| @documenso/remix | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.email-domains._index.tsx | /o/:orgUrl/settings/email-domains | Email Domains |
| @documenso/remix | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.email.tsx | /o/:orgUrl/settings/email | Email Preferences |
| @documenso/remix | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.general.tsx | /o/:orgUrl/settings/general | Settings |
| @documenso/remix | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.groups.$id.tsx | /o/:orgUrl/settings/groups/:id |  |
| @documenso/remix | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.groups._index.tsx | /o/:orgUrl/settings/groups |  |
| @documenso/remix | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.members.tsx | /o/:orgUrl/settings/members |  |
| @documenso/remix | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.reminders.tsx | /o/:orgUrl/settings/reminders |  |
| @documenso/remix | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.sso.tsx | /o/:orgUrl/settings/sso | Organisation SSO Portal |
| @documenso/remix | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.teams.tsx | /o/:orgUrl/settings/teams |  |
| @documenso/remix | apps/remix/app/routes/_authenticated+/o.$orgUrl.support.tsx | /o/:orgUrl/support | Support |
| @documenso/remix | apps/remix/app/routes/_authenticated+/settings+/billing.tsx | /settings/billing | Billing |
| @documenso/remix | apps/remix/app/routes/_authenticated+/settings+/organisations.tsx | /settings/organisations |  |
| @documenso/remix | apps/remix/app/routes/_authenticated+/settings+/profile.tsx | /settings/profile | Profile |
| @documenso/remix | apps/remix/app/routes/_authenticated+/settings+/security._index.tsx | /settings/security | Security |
| @documenso/remix | apps/remix/app/routes/_authenticated+/settings+/security.activity.tsx | /settings/security/activity | Security activity |
| @documenso/remix | apps/remix/app/routes/_authenticated+/settings+/security.linked-accounts.tsx | /settings/security/linked-accounts | Linked Accounts |
| @documenso/remix | apps/remix/app/routes/_authenticated+/settings+/security.passkeys.tsx | /settings/security/passkeys | Manage passkeys |
| @documenso/remix | apps/remix/app/routes/_authenticated+/settings+/security.sessions.tsx | /settings/security/sessions | Active Sessions |
| @documenso/remix | apps/remix/app/routes/_authenticated+/t.$teamUrl+/analytics._index.tsx | /t/:teamUrl/analytics | Analytics |
| @documenso/remix | apps/remix/app/routes/_authenticated+/t.$teamUrl+/documents.$id._index.tsx | /t/:teamUrl/documents/:id |  |
| @documenso/remix | apps/remix/app/routes/_authenticated+/t.$teamUrl+/documents.$id.edit.tsx | /t/:teamUrl/documents/:id/edit |  |
| @documenso/remix | apps/remix/app/routes/_authenticated+/t.$teamUrl+/documents.$id.legacy_editor.tsx | /t/:teamUrl/documents/:id/legacy_editor |  |
| @documenso/remix | apps/remix/app/routes/_authenticated+/t.$teamUrl+/documents.$id.logs.tsx | /t/:teamUrl/documents/:id/logs |  |
| @documenso/remix | apps/remix/app/routes/_authenticated+/t.$teamUrl+/documents._index.tsx | /t/:teamUrl/documents | Documents |
| @documenso/remix | apps/remix/app/routes/_authenticated+/t.$teamUrl+/documents.f.$folderId._index.tsx | /t/:teamUrl/documents/f/:folderId |  |
| @documenso/remix | apps/remix/app/routes/_authenticated+/t.$teamUrl+/documents.folders._index.tsx | /t/:teamUrl/documents/folders | Documents |
| @documenso/remix | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.branding.tsx | /t/:teamUrl/settings/branding | Team Settings |
| @documenso/remix | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.certificates.tsx | /t/:teamUrl/settings/certificates | Team Settings |
| @documenso/remix | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.document.tsx | /t/:teamUrl/settings/document | Team Settings |
| @documenso/remix | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.email.tsx | /t/:teamUrl/settings/email | Team Settings |
| @documenso/remix | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.general.tsx | /t/:teamUrl/settings/general | Team Settings |
| @documenso/remix | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.groups.tsx | /t/:teamUrl/settings/groups | Team Settings |
| @documenso/remix | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.members.tsx | /t/:teamUrl/settings/members | Team Settings |
| @documenso/remix | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.public-profile.tsx | /t/:teamUrl/settings/public-profile | Public Profile |
| @documenso/remix | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.reminders.tsx | /t/:teamUrl/settings/reminders | Team Settings |
| @documenso/remix | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.tokens.tsx | /t/:teamUrl/settings/tokens | API Tokens |
| @documenso/remix | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.webhooks.$id._index.tsx | /t/:teamUrl/settings/webhooks/:id | Webhooks |
| @documenso/remix | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.webhooks._index.tsx | /t/:teamUrl/settings/webhooks | Webhooks |
| @documenso/remix | apps/remix/app/routes/_authenticated+/t.$teamUrl+/templates.$id._index.tsx | /t/:teamUrl/templates/:id |  |
| @documenso/remix | apps/remix/app/routes/_authenticated+/t.$teamUrl+/templates.$id.edit.tsx | /t/:teamUrl/templates/:id/edit |  |
| @documenso/remix | apps/remix/app/routes/_authenticated+/t.$teamUrl+/templates.$id.legacy_editor.tsx | /t/:teamUrl/templates/:id/legacy_editor |  |
| @documenso/remix | apps/remix/app/routes/_authenticated+/t.$teamUrl+/templates._index.tsx | /t/:teamUrl/templates | Templates |
| @documenso/remix | apps/remix/app/routes/_authenticated+/t.$teamUrl+/templates.f.$folderId._index.tsx | /t/:teamUrl/templates/f/:folderId |  |
| @documenso/remix | apps/remix/app/routes/_authenticated+/t.$teamUrl+/templates.folders._index.tsx | /t/:teamUrl/templates/folders | Templates |
| @documenso/remix | apps/remix/app/routes/_internal+/[__htmltopdf]+/audit-log.tsx | /__htmltopdf/audit-log |  |
| @documenso/remix | apps/remix/app/routes/_internal+/[__htmltopdf]+/certificate.tsx | /__htmltopdf/certificate |  |
| @documenso/remix | apps/remix/app/routes/_profile+/p.$url.tsx | /p/:url | Profile |
| @documenso/remix | apps/remix/app/routes/_recipient+/d.$token+/_index.tsx | /d/:token |  |
| @documenso/remix | apps/remix/app/routes/_recipient+/report.$token.tsx | /report/:token |  |
| @documenso/remix | apps/remix/app/routes/_recipient+/sign.$token+/_index.tsx | /sign/:token |  |
| @documenso/remix | apps/remix/app/routes/_recipient+/sign.$token+/complete.tsx | /sign/:token/complete |  |
| @documenso/remix | apps/remix/app/routes/_recipient+/sign.$token+/expired.tsx | /sign/:token/expired |  |
| @documenso/remix | apps/remix/app/routes/_recipient+/sign.$token+/rejected.tsx | /sign/:token/rejected |  |
| @documenso/remix | apps/remix/app/routes/_recipient+/sign.$token+/waiting.tsx | /sign/:token/waiting |  |
| @documenso/remix | apps/remix/app/routes/_share+/share.$slug.tsx | /share/:slug |  |
| @documenso/remix | apps/remix/app/routes/_unauthenticated+/articles.signature-disclosure.tsx | /articles/signature-disclosure |  |
| @documenso/remix | apps/remix/app/routes/_unauthenticated+/check-email.tsx | /check-email | Forgot password |
| @documenso/remix | apps/remix/app/routes/_unauthenticated+/forgot-password.tsx | /forgot-password | Forgot Password |
| @documenso/remix | apps/remix/app/routes/_unauthenticated+/o.$orgUrl.signin.tsx | /o/:orgUrl/signin | Sign In |
| @documenso/remix | apps/remix/app/routes/_unauthenticated+/organisation.invite.$token.tsx | /organisation/invite/:token |  |
| @documenso/remix | apps/remix/app/routes/_unauthenticated+/organisation.sso.confirmation.$token.tsx | /organisation/sso/confirmation/:token |  |
| @documenso/remix | apps/remix/app/routes/_unauthenticated+/reset-password.$token.tsx | /reset-password/:token | Reset Password |
| @documenso/remix | apps/remix/app/routes/_unauthenticated+/reset-password._index.tsx | /reset-password | Reset Password |
| @documenso/remix | apps/remix/app/routes/_unauthenticated+/signin.tsx | /signin | Sign In |
| @documenso/remix | apps/remix/app/routes/_unauthenticated+/signup.tsx | /signup | Sign Up |
| @documenso/remix | apps/remix/app/routes/_unauthenticated+/team.verify.email.$token.tsx | /team/verify/email/:token |  |
| @documenso/remix | apps/remix/app/routes/_unauthenticated+/unverified-account.tsx | /unverified-account |  |
| @documenso/remix | apps/remix/app/routes/_unauthenticated+/verify-email.$token.tsx | /verify-email/:token |  |
| @documenso/remix | apps/remix/app/routes/_unauthenticated+/verify-email._index.tsx | /verify-email | Verify Email |
| @documenso/remix | apps/remix/app/routes/embed+/_v0+/direct.$token.tsx | /embed/direct/:token |  |
| @documenso/remix | apps/remix/app/routes/embed+/_v0+/sign.$token.tsx | /embed/sign/:token |  |
| @documenso/remix | apps/remix/app/routes/embed+/auth+/complete.tsx | /embed/auth/complete |  |
| @documenso/remix | apps/remix/app/routes/embed+/auth+/popup.tsx | /embed/auth/popup |  |
| @documenso/remix | apps/remix/app/routes/embed+/playground.tsx | /embed/playground |  |
| @documenso/remix | apps/remix/app/routes/embed+/v1+/authoring+/document.create.tsx | /embed/v1/authoring/document/create |  |
| @documenso/remix | apps/remix/app/routes/embed+/v1+/authoring+/document.edit.$id.tsx | /embed/v1/authoring/document/edit/:id |  |
| @documenso/remix | apps/remix/app/routes/embed+/v1+/authoring+/template.create.tsx | /embed/v1/authoring/template/create |  |
| @documenso/remix | apps/remix/app/routes/embed+/v1+/authoring+/template.edit.$id.tsx | /embed/v1/authoring/template/edit/:id |  |
| @documenso/remix | apps/remix/app/routes/embed+/v1+/authoring_.completed.create.tsx | /embed/v1/authoring/completed/create |  |
| @documenso/remix | apps/remix/app/routes/embed+/v1+/multisign+/_index.tsx | /embed/v1/multisign |  |
| @documenso/remix | apps/remix/app/routes/embed+/v2+/authoring+/envelope.create._index.tsx | /embed/v2/authoring/envelope/create |  |
| @documenso/remix | apps/remix/app/routes/embed+/v2+/authoring+/envelope.edit.$id.tsx | /embed/v2/authoring/envelope/edit/:id |  |
| @documenso/docs | apps/docs/src/app/(home)/page.tsx | / |  |
| @documenso/docs | apps/docs/src/app/docs/[[...slug]]/page.tsx | /docs/[[...slug]] |  |
| @documenso/email | packages/email/preview/app/routes/_index.tsx | / |  |
| @documenso/email | packages/email/preview/app/routes/$slug.tsx | /:slug |  |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| @documenso/remix | apps/remix/server/context.ts::appContext | apps/remix/server/router.ts:68 | on every request: session and request metadata |
| @documenso/remix | apps/remix/server/security-headers.ts::securityHeadersMiddleware | apps/remix/server/router.ts:77 | on every request: content security policy and other headers |
| @documenso/remix | apps/remix/server/middleware.ts::appMiddleware | apps/remix/server/router.ts:82 | on every page request: redirects and the preferred team cookie |
| @documenso/remix | apps/remix/server/csrf-middleware.ts::csrfMiddleware | apps/remix/server/router.ts:102 | on /api/auth, /api/trpc, /api/v2, /api/v2-beta, /api/files and /api/ai |
| @documenso/auth | packages/auth/server/lib/session/embed-session-restrictions.ts::rejectEmbedSessionMiddleware | apps/remix/server/router.ts:112 | on /api/ai and on part of /api/auth: refuses sessions of embeds |
| @documenso/lib | packages/lib/server-only/rate-limit/rate-limit-middleware.ts::createRateLimitMiddleware | apps/remix/server/router.ts:116 | on /api/v1, /api/v2, /api/v2-beta, /api/trpc, /api/ai and the PDF upload |
| @documenso/remix | apps/remix/app/middleware/authenticated.ts::authenticatedMiddleware | apps/remix/app/middleware/authenticated.ts:12 | on every page of the _authenticated tree |
| @documenso/remix | apps/remix/app/middleware/admin.ts | apps/remix/app/middleware/admin.ts | on every page of the admin tree |
| @documenso/api | packages/api/v1/middleware/authenticated.ts::authenticatedMiddleware | packages/api/v1/middleware/authenticated.ts:63 | on every ts-rest route: API token |
| @documenso/remix | apps/remix/app/root.tsx::loader | apps/remix/app/root.tsx:53 | root layout load, for every page |

### main

| module | symbol | how |
| --- | --- | --- |
| @documenso/remix | apps/remix/server/main.js:49 | node build/server/main.js in production |
| @documenso/remix | apps/remix/server/router.ts::app | react-router dev mounts the Hono app with the Vite adapter |
| @documenso/remix | apps/remix/app/entry.client.tsx | browser entry |
| @documenso/remix | apps/remix/app/entry.server.tsx | server rendering entry |
| @documenso/email | packages/email/preview/app/entry.client.tsx | browser entry of the e-mail preview |
| @documenso/email | packages/email/preview/app/entry.server.tsx | server rendering entry of the e-mail preview |
| @documenso/prisma | packages/prisma/seed-database.ts::seedDatabase | prisma db seed |
| @documenso/prisma | packages/prisma/seed/analytics-seed.ts::main | run by hand with tsx |
| @documenso/prisma | packages/prisma/seed/large-team-seed.ts::main | run by hand with tsx |
| @documenso/root | scripts/copy-wellknown.cjs | node, from the pre-commit hook |
| @documenso/root | scripts/generate-content-alignment-test-pdf.mjs | node, by hand |
| @documenso/root | scripts/generate-overflow-test-pdf.mjs | node, by hand |

### scheduled

| module | what | symbol | at | every | started_at | runs_in |
| --- | --- | --- | --- | --- | --- | --- |
| @documenso/lib | document sealing sweep | packages/lib/jobs/definitions/internal/seal-document-sweep.handler.ts::run | packages/lib/jobs/definitions/internal/seal-document-sweep.ts:18 | */15 * * * * |  |  |
| @documenso/lib | recipient expiry sweep | packages/lib/jobs/definitions/internal/expire-recipients-sweep.handler.ts::run | packages/lib/jobs/definitions/internal/expire-recipients-sweep.ts:18 | */15 * * * * |  |  |
| @documenso/lib | signing reminder sweep | packages/lib/jobs/definitions/internal/send-signing-reminders-sweep.handler.ts::run | packages/lib/jobs/definitions/internal/send-signing-reminders-sweep.ts:20 | */15 * * * * |  |  |
| @documenso/lib | rate limit cleanup | packages/lib/jobs/definitions/internal/cleanup-rate-limits.handler.ts::run | packages/lib/jobs/definitions/internal/cleanup-rate-limits.ts:18 | */15 * * * * |  |  |
| @documenso/lib | auth hand-off cleanup | packages/lib/jobs/definitions/internal/cleanup-auth-handoffs.handler.ts::run | packages/lib/jobs/definitions/internal/cleanup-auth-handoffs.ts:18 | */15 * * * * |  |  |
| @documenso/lib | sender domain sync | packages/lib/jobs/definitions/internal/sync-email-domains.handler.ts::run | packages/lib/jobs/definitions/internal/sync-email-domains.ts:18 | 0 * * * * |  |  |
| @documenso/lib | seat drift alert | packages/lib/jobs/definitions/internal/alert-organisation-seat-drift.handler.ts::run | packages/lib/jobs/definitions/internal/alert-organisation-seat-drift.ts:20 | 0 0 * * * |  |  |
| @documenso/lib | cron poller of the local job provider | packages/lib/jobs/client/local.ts::startCron | packages/lib/jobs/client/local.ts:95 | 30 seconds plus up to 5 of jitter | apps/remix/server/router.ts:174 |  |
| @documenso/lib | telemetry heartbeat | packages/lib/server-only/telemetry/telemetry-client.ts::TelemetryClient | packages/lib/server-only/telemetry/telemetry-client.ts:121 | a fixed interval of the client | apps/remix/server/router.ts:166 |  |
|  | Pull translations |  | .github/workflows/translations-pull.yml:7 | 0 */2 * * * |  | Github Actions |
|  | Mark Stale Issues and PRs |  | .github/workflows/stale.yml:5 | 0 */8 * * * |  | Github Actions |
|  | dependency updates of the workflows and of npm |  | .github/dependabot.yml:7 | weekly |  | Dependabot |

### job

| module | id | at | handler | triggered_by |
| --- | --- | --- | --- | --- |
| @documenso/lib | send.account.disabled.email | packages/lib/jobs/definitions/emails/send-account-disabled-email.ts:5 | packages/lib/jobs/definitions/emails/send-account-disabled-email.handler.ts::run | packages/lib/server-only/user/disable-reported-sender.ts:62 |
| @documenso/lib | send.admin.recipient.removed.emails | packages/lib/jobs/definitions/emails/send-admin-recipient-removed-emails.ts:5 | packages/lib/jobs/definitions/emails/send-admin-recipient-removed-emails.handler.ts::run | packages/lib/server-only/admin/admin-delete-recipient.ts:115 |
| @documenso/lib | send.admin.user.created.email | packages/lib/jobs/definitions/emails/send-admin-user-created-email.ts:5 | packages/lib/jobs/definitions/emails/send-admin-user-created-email.handler.ts::run | packages/trpc/server/admin-router/create-user.ts:23 |
| @documenso/lib | send.signup.confirmation.email | packages/lib/jobs/definitions/emails/send-confirmation-email.ts:6 | packages/lib/jobs/definitions/emails/send-confirmation-email.handler.ts::run | packages/auth/server/routes/email-password.ts:171, packages/auth/server/routes/email-password.ts:240, packages/auth/server/routes/email-password.ts:364, packages/lib/server-only/user/verify-email.ts:47 |
| @documenso/lib | send.document.cancelled.emails | packages/lib/jobs/definitions/emails/send-document-cancelled-emails.ts:5 | packages/lib/jobs/definitions/emails/send-document-cancelled-emails.handler.ts::run | packages/lib/server-only/document/cancel-document.ts:106, packages/lib/server-only/document/reject-document-on-behalf-of.ts:172, packages/lib/server-only/document/reject-document-with-token.ts:119 |
| @documenso/lib | send.document.completed.emails | packages/lib/jobs/definitions/emails/send-document-completed-emails.ts:6 | packages/lib/jobs/definitions/emails/send-document-completed-emails.handler.ts::run | packages/lib/jobs/definitions/internal/seal-document.handler.ts:360 |
| @documenso/lib | send.document.created.from.direct.template.email | packages/lib/jobs/definitions/emails/send-document-created-from-direct-template-email.ts | packages/lib/jobs/definitions/emails/send-document-created-from-direct-template-email.handler.ts::run | packages/lib/server-only/template/create-document-from-direct-template.ts:859 |
| @documenso/lib | send.document.deleted.emails | packages/lib/jobs/definitions/emails/send-document-deleted-emails.ts:5 | packages/lib/jobs/definitions/emails/send-document-deleted-emails.handler.ts::run | packages/lib/server-only/document/delete-document.ts:220 |
| @documenso/lib | send.document.pending.email | packages/lib/jobs/definitions/emails/send-document-pending-email.ts:5 | packages/lib/jobs/definitions/emails/send-document-pending-email.handler.ts::run | packages/lib/server-only/document/complete-document-with-token.ts:452, packages/ee/server-only/signing/csc/execute-tsp-sign.ts:477 |
| @documenso/lib | send.organisation-limit-alert.email | packages/lib/jobs/definitions/emails/send-organisation-limit-alert-email.ts:5 | packages/lib/jobs/definitions/emails/send-organisation-limit-alert-email.handler.ts::run | packages/lib/server-only/rate-limit/check-monthly-quota.ts:76 |
| @documenso/lib | send.organisation-limits-updated.email | packages/lib/jobs/definitions/emails/send-organisation-limits-updated-email.ts:5 | packages/lib/jobs/definitions/emails/send-organisation-limits-updated-email.handler.ts::run | packages/trpc/server/admin-router/update-admin-organisation.ts:77 |
| @documenso/lib | send.organisation-member-joined.email | packages/lib/jobs/definitions/emails/send-organisation-member-joined-email.ts:5 | packages/lib/jobs/definitions/emails/send-organisation-member-joined-email.handler.ts::run | packages/lib/server-only/organisation/accept-organisation-invitation.ts:158 |
| @documenso/lib | send.organisation-member-left.email | packages/lib/jobs/definitions/emails/send-organisation-member-left-email.ts:5 | packages/lib/jobs/definitions/emails/send-organisation-member-left-email.handler.ts::run | packages/trpc/server/admin-router/delete-organisation-member.ts:100, packages/trpc/server/organisation-router/delete-organisation-members.ts:174, packages/trpc/server/organisation-router/leave-organisation.ts:84 |
| @documenso/lib | send.owner.recipient.expired.email | packages/lib/jobs/definitions/emails/send-owner-recipient-expired-email.ts:5 | packages/lib/jobs/definitions/emails/send-owner-recipient-expired-email.handler.ts::run | packages/lib/jobs/definitions/internal/process-recipient-expired.handler.ts:77 |
| @documenso/lib | send.password.reset.success.email | packages/lib/jobs/definitions/emails/send-password-reset-success-email.ts:5 | packages/lib/jobs/definitions/emails/send-password-reset-success-email.handler.ts::run | packages/lib/server-only/user/reset-password.ts:82, packages/lib/server-only/user/update-password.ts:105 |
| @documenso/lib | send.recipient.removed.email | packages/lib/jobs/definitions/emails/send-recipient-removed-email.ts:5 | packages/lib/jobs/definitions/emails/send-recipient-removed-email.handler.ts::run | packages/lib/server-only/recipient/delete-envelope-recipient.ts:146, packages/lib/server-only/recipient/set-document-recipients.ts:298 |
| @documenso/lib | send.recipient.signed.email | packages/lib/jobs/definitions/emails/send-recipient-signed-email.ts:5 | packages/lib/jobs/definitions/emails/send-recipient-signed-email.handler.ts::run | packages/lib/server-only/document/complete-document-with-token.ts:420, packages/ee/server-only/signing/csc/execute-tsp-sign.ts:454 |
| @documenso/lib | send.signing.rejected.emails | packages/lib/jobs/definitions/emails/send-rejection-emails.ts:5 | packages/lib/jobs/definitions/emails/send-rejection-emails.handler.ts::run | packages/lib/server-only/document/reject-document-on-behalf-of.ts:163, packages/lib/server-only/document/reject-document-with-token.ts:110 |
| @documenso/lib | send.signing.requested.email | packages/lib/jobs/definitions/emails/send-signing-email.ts:6 | packages/lib/jobs/definitions/emails/send-signing-email.handler.ts::run | packages/lib/server-only/document/send-document.ts:438, packages/lib/server-only/document/complete-document-with-token.ts:543, packages/lib/server-only/admin/admin-delete-recipient.ts:196, packages/ee/server-only/signing/csc/execute-tsp-sign.ts:498 |
| @documenso/lib | send.team-deleted.email | packages/lib/jobs/definitions/emails/send-team-deleted-email.ts:5 | packages/lib/jobs/definitions/emails/send-team-deleted-email.handler.ts::run | packages/lib/server-only/team/delete-team.ts:98 |
| @documenso/lib | internal.admin-delete-organisation | packages/lib/jobs/definitions/internal/admin-delete-organisation.ts:5 | packages/lib/jobs/definitions/internal/admin-delete-organisation.handler.ts::run | packages/trpc/server/admin-router/delete-organisation.ts:47 |
| @documenso/lib | internal.backport-subscription-claims | packages/lib/jobs/definitions/internal/backport-subscription-claims.ts:5 | packages/lib/jobs/definitions/internal/backport-subscription-claims.handler.ts::run | packages/trpc/server/admin-router/update-subscription-claim.ts:48 |
| @documenso/lib | internal.bulk-send-template | packages/lib/jobs/definitions/internal/bulk-send-template.ts:6 | packages/lib/jobs/definitions/internal/bulk-send-template.handler.ts::run | packages/trpc/server/template-router/router.ts:852 |
| @documenso/lib | internal.cancel-organisation-subscription | packages/lib/jobs/definitions/internal/cancel-organisation-subscription.ts:5 | packages/lib/jobs/definitions/internal/cancel-organisation-subscription.handler.ts::run | packages/lib/server-only/organisation/delete-organisation.ts:48 |
| @documenso/lib | internal.execute-webhook | packages/lib/jobs/definitions/internal/execute-webhook.ts:7 | packages/lib/jobs/definitions/internal/execute-webhook.handler.ts::run | packages/lib/server-only/webhooks/trigger/trigger-webhook.ts:24, packages/lib/server-only/webhooks/trigger/handler.ts:48, packages/lib/server-only/webhooks/trigger-test-webhook.ts:33, packages/trpc/server/webhook-router/resend-webhook-call.ts:45 |
| @documenso/lib | internal.process-recipient-expired | packages/lib/jobs/definitions/internal/process-recipient-expired.ts:5 | packages/lib/jobs/definitions/internal/process-recipient-expired.handler.ts::run | packages/lib/jobs/definitions/internal/expire-recipients-sweep.handler.ts:40 |
| @documenso/lib | internal.process-signing-reminder | packages/lib/jobs/definitions/internal/process-signing-reminder.ts:5 | packages/lib/jobs/definitions/internal/process-signing-reminder.handler.ts::run | packages/lib/jobs/definitions/internal/send-signing-reminders-sweep.handler.ts:41 |
| @documenso/lib | internal.seal-document | packages/lib/jobs/definitions/internal/seal-document.ts:6 | packages/lib/jobs/definitions/internal/seal-document.handler.ts::run | packages/lib/server-only/document/complete-document-with-token.ts:570, packages/lib/server-only/document/send-document.ts:287, packages/lib/server-only/document/reject-document-with-token.ts:101, packages/lib/server-only/document/reject-document-on-behalf-of.ts:154, packages/lib/server-only/admin/admin-delete-recipient.ts:155, packages/lib/jobs/definitions/internal/seal-document-sweep.handler.ts:94, packages/ee/server-only/signing/csc/execute-tsp-sign.ts:521, packages/trpc/server/admin-router/reseal-document.ts:33 |
| @documenso/lib | internal.sync-organisation-seats | packages/lib/jobs/definitions/internal/sync-organisation-seats.ts:5 | packages/lib/jobs/definitions/internal/sync-organisation-seats.handler.ts::run | packages/lib/server-only/user/delete-user.ts:104, packages/trpc/server/admin-router/delete-organisation-member.ts:95, packages/trpc/server/organisation-router/delete-organisation-members.ts:168, packages/trpc/server/organisation-router/leave-organisation.ts:79 |

### event

| what | at | runs_in |
| --- | --- | --- |
| Continuous Integration, on a push or a pull request to main | .github/workflows/ci.yml:5 | Github Actions |
| Playwright Tests, on a push or a pull request to main | .github/workflows/e2e-tests.yml:3 | Github Actions |
| CodeQL, on a push or a pull request to main, or by hand | .github/workflows/codeql-analysis.yml:5 | Github Actions |
| Deploy to Production, on any tag | .github/workflows/deploy.yml:5 | Github Actions |
| Publish Docker, on a push to release or by hand with a tag | .github/workflows/publish.yml:4 | Github Actions |
| Extract and upload translations, on a push to main or by hand | .github/workflows/translations-upload.yml:6 | Github Actions |
| Force pull translations, by hand | .github/workflows/translations-force-pull.yml:10 | Github Actions |
| Validate PR Name, on a pull request | .github/workflows/semantic-pull-requests.yml:4 | Github Actions |
| Welcome New Contributors, on an issue | .github/workflows/first-interaction.yml:4 | Github Actions |
| Auto Label Assigned Issues, on an issue | .github/workflows/issue-labeler.yml:4 | Github Actions |
| Label Issues, on an issue | .github/workflows/issue-opened.yml:4 | Github Actions |
| PR Labeler, on a pull request | .github/workflows/pr-labeler.yml:1 | Github Actions |
| pre-commit hook: copies .well-known and runs lint-staged | .husky/pre-commit:5 | git |
| commit-msg hook: commitlint | .husky/commit-msg:1 | git |

### test

| module | what | runner | at | project |
| --- | --- | --- | --- | --- |
| @documenso/lib |  | vitest | packages/lib/constants/app.test.ts, packages/lib/constants/pdf.test.ts, packages/lib/server-only/data-content/normalize-image.test.ts, packages/lib/server-only/embedding/create-embed-signature-key.test.ts, packages/lib/server-only/pdf/generate-partial-signed-pdf.test.ts, packages/lib/server-only/pdf/insert-page-overlay.test.ts, packages/lib/server-only/recipient/assign-omitted-recipient-signing-orders.test.ts, packages/lib/server-only/signature-level/assert-compatible-recipient-grouping.test.ts, packages/lib/server-only/template/validate-bulk-send-csv.test.ts, packages/lib/server-only/webhooks/assert-webhook-url.test.ts, packages/lib/server-only/webhooks/is-private-url.test.ts, packages/lib/types/envelope-content-meta.test.ts, packages/lib/types/name.test.ts, packages/lib/universal/content-renderer/content-geometry.test.ts, packages/lib/universal/content-renderer/content-image-box.test.ts, packages/lib/universal/content-renderer/content-image-status.test.ts, packages/lib/universal/content-renderer/content-renderer.test.ts, packages/lib/universal/field-renderer/field-canvas-style.test.ts, packages/lib/universal/konva/transformer.test.ts, packages/lib/universal/quota-usage.test.ts, packages/lib/utils/document-audit-logs.test.ts, packages/lib/utils/envelope-content.test.ts, packages/lib/utils/geometry.test.ts, packages/lib/utils/is-http-url.test.ts, packages/lib/utils/recipient-groups.test.ts, packages/lib/utils/recipient-queries.test.ts, packages/lib/utils/recipients.test.ts, packages/lib/utils/render-custom-email-template.test.ts, packages/lib/utils/sanitize-branding-css.test.ts, packages/lib/utils/team-analytics-range.test.ts, packages/lib/utils/user-auth-methods.test.ts |  |
| @documenso/app-tests | every specification under the folders, 44 files | playwright | packages/app-tests/e2e/api/trpc, packages/app-tests/e2e/api/v1, packages/app-tests/e2e/api/v2 | api |
| @documenso/app-tests |  | playwright | packages/app-tests/e2e/license/enterprise-feature-restrictions.spec.ts, packages/app-tests/e2e/license/license-status-banner.spec.ts | license |
| @documenso/app-tests | every specification under the folders | playwright | packages/app-tests/e2e/admin, packages/app-tests/e2e/auto-placing-fields, packages/app-tests/e2e/command-menu, packages/app-tests/e2e/document-auth, packages/app-tests/e2e/document-flow, packages/app-tests/e2e/documents, packages/app-tests/e2e/embed, packages/app-tests/e2e/envelope-editor-v2, packages/app-tests/e2e/envelopes, packages/app-tests/e2e/features, packages/app-tests/e2e/folders, packages/app-tests/e2e/organisations, packages/app-tests/e2e/pdf-viewer, packages/app-tests/e2e/public-profiles, packages/app-tests/e2e/recipient, packages/app-tests/e2e/scenarios, packages/app-tests/e2e/settings, packages/app-tests/e2e/teams, packages/app-tests/e2e/templates, packages/app-tests/e2e/templates-flow, packages/app-tests/e2e/user, packages/app-tests/e2e/webhooks, packages/app-tests/e2e/branding-logo-optimise.spec.ts, packages/app-tests/e2e/branding-logo-upload.spec.ts, packages/app-tests/e2e/signing-branding.spec.ts | ui |

## 10. Routes and their callers

| module | method | path | handler | through | caller |
| --- | --- | --- | --- | --- | --- |
| @documenso/auth | POST | /api/auth/signout | packages/auth/server/routes/sign-out.ts:15 | packages/auth/client/index.ts:57 | apps/remix/app/components/dialogs/account-delete-dialog.tsx:49, apps/remix/app/components/general/app-nav-mobile.tsx:115, apps/remix/app/components/general/direct-template/direct-template-signing-auth-page.tsx:19, apps/remix/app/components/general/document-signing/document-signing-auth-account.tsx:58, apps/remix/app/components/general/document-signing/document-signing-auth-page.tsx:42, apps/remix/app/components/general/org-menu-switcher.tsx:343 |
| @documenso/auth | POST | /api/auth/signout-all | packages/auth/server/routes/sign-out.ts:44 | packages/auth/client/index.ts:63 | apps/remix/app/components/dialogs/session-logout-all-dialog.tsx:33 |
| @documenso/auth | POST | /api/auth/signout-session | packages/auth/server/routes/sign-out.ts:86 | packages/auth/client/index.ts:67 | apps/remix/app/routes/_authenticated+/settings+/security.sessions.tsx:191 |
| @documenso/auth | GET | /api/auth/session-json | packages/auth/server/routes/session.ts:18 | packages/auth/client/index.ts:77 | packages/lib/client-only/providers/session.tsx:63, packages/lib/client-only/hooks/use-embed-popup-auth.ts:244 |
| @documenso/auth | GET | /api/auth/sessions | packages/auth/server/routes/session.ts:13 | packages/auth/client/index.ts:91 | apps/remix/app/routes/_authenticated+/settings+/security.sessions.tsx:33 |
| @documenso/auth | GET | /api/auth/accounts | packages/auth/server/routes/account.ts:11 | packages/auth/client/index.ts:116 | apps/remix/app/routes/_authenticated+/settings+/security.linked-accounts.tsx:35 |
| @documenso/auth | DELETE | /api/auth/account/:accountId | packages/auth/server/routes/account.ts:19 | packages/auth/client/index.ts:129 | apps/remix/app/routes/_authenticated+/settings+/security.linked-accounts.tsx:117 |
| @documenso/auth | GET | /api/auth/csrf | packages/auth/server/index.ts:32 |  | packages/auth/client/index.ts:146 |
| @documenso/auth | POST | /api/auth/email-password/authorize | packages/auth/server/routes/email-password.ts:66 | packages/auth/client/index.ts:149 | apps/remix/app/components/forms/signin.tsx:227 |
| @documenso/auth | POST | /api/auth/email-password/update-password | packages/auth/server/routes/email-password.ts:251 | packages/auth/client/index.ts:166 | apps/remix/app/components/forms/password.tsx:73 |
| @documenso/auth | POST | /api/auth/email-password/forgot-password | packages/auth/server/routes/email-password.ts:375 | packages/auth/client/index.ts:176 | apps/remix/app/components/forms/forgot-password.tsx:42, packages/lib/client-only/hooks/use-password-setup-request.ts:20 |
| @documenso/auth | POST | /api/auth/email-password/reset-password | packages/auth/server/routes/email-password.ts:412 | packages/auth/client/index.ts:186 | apps/remix/app/components/forms/reset-password.tsx:53 |
| @documenso/auth | POST | /api/auth/email-password/signup | packages/auth/server/routes/email-password.ts:192 | packages/auth/client/index.ts:196 | apps/remix/app/components/forms/signup.tsx:137, apps/remix/app/components/general/claim-account.tsx:87 |
| @documenso/auth | POST | /api/auth/email-password/resend-verify-email | packages/auth/server/routes/email-password.ts:345 | packages/auth/client/index.ts:206 | apps/remix/app/components/forms/send-confirmation-email.tsx:40, apps/remix/app/components/general/verify-email-banner.tsx:36 |
| @documenso/auth | POST | /api/auth/email-password/verify-email | packages/auth/server/routes/email-password.ts:313 | packages/auth/client/index.ts:218 | apps/remix/app/routes/_unauthenticated+/verify-email.$token.tsx:43 |
| @documenso/auth | POST | /api/auth/two-factor/setup | packages/auth/server/routes/two-factor.ts:23 | packages/auth/client/index.ts:232 | apps/remix/app/components/forms/2fa/enable-authenticator-app-dialog.tsx:67 |
| @documenso/auth | POST | /api/auth/two-factor/enable | packages/auth/server/routes/two-factor.ts:40 | packages/auth/client/index.ts:243 | apps/remix/app/components/forms/2fa/enable-authenticator-app-dialog.tsx:86 |
| @documenso/auth | POST | /api/auth/two-factor/disable | packages/auth/server/routes/two-factor.ts:78 | packages/auth/client/index.ts:254 | apps/remix/app/components/forms/2fa/disable-authenticator-app-dialog.tsx:73 |
| @documenso/auth | POST | /api/auth/two-factor/view-recovery-codes | packages/auth/server/routes/two-factor.ts:115 | packages/auth/client/index.ts:263 | apps/remix/app/components/forms/2fa/view-recovery-codes-dialog.tsx:50 |
| @documenso/auth | POST | /api/auth/passkey/authorize | packages/auth/server/routes/passkey.ts:25 | packages/auth/client/index.ts:277 | apps/remix/app/components/forms/signin.tsx:174 |
| @documenso/auth | POST | /api/auth/embed/start | packages/auth/server/routes/embed.ts:104 | packages/auth/client/index.ts:291 | apps/remix/app/routes/embed+/auth+/popup.tsx:155 |
| @documenso/auth | POST | /api/auth/embed/redeem | packages/auth/server/routes/embed.ts:214 | packages/auth/client/index.ts:308 | packages/lib/client-only/hooks/use-embed-popup-auth.ts:335, packages/lib/client-only/hooks/use-embed-popup-auth.ts:538 |
| @documenso/auth | POST | /api/auth/oauth/authorize/google | packages/auth/server/routes/oauth.ts:18 | packages/auth/client/index.ts:349 | apps/remix/app/components/forms/signin.tsx:284, apps/remix/app/components/forms/signup.tsx:177 |
| @documenso/auth | POST | /api/auth/oauth/authorize/microsoft | packages/auth/server/routes/oauth.ts:31 | packages/auth/client/index.ts:370 | apps/remix/app/components/forms/signin.tsx:298, apps/remix/app/components/forms/signup.tsx:189 |
| @documenso/auth | POST | /api/auth/oauth/authorize/oidc | packages/auth/server/routes/oauth.ts:44 | packages/auth/client/index.ts:390 | apps/remix/app/components/forms/signin.tsx:312, apps/remix/app/components/forms/signup.tsx:201, apps/remix/app/routes/_unauthenticated+/signin.tsx:102 |
| @documenso/auth | POST | /api/auth/oauth/authorize/oidc/org/:orgUrl | packages/auth/server/routes/oauth.ts:56 | packages/auth/client/index.ts:407 | apps/remix/app/routes/_unauthenticated+/o.$orgUrl.signin.tsx:112 |
| @documenso/remix | POST | /api/ai/detect-fields | apps/remix/server/api/ai/detect-fields.ts::detectFieldsRoute | apps/remix/server/api/ai/detect-fields.client.ts:73 | apps/remix/app/components/dialogs/ai-field-detection-dialog.tsx:72 |
| @documenso/remix | POST | /api/ai/detect-recipients | apps/remix/server/api/ai/detect-recipients.ts::detectRecipientsRoute | apps/remix/server/api/ai/detect-recipients.client.ts:74 | apps/remix/app/components/dialogs/ai-recipient-detection-dialog.tsx:61 |
| @documenso/remix | POST | /api/files/upload-pdf | apps/remix/server/api/files/files.ts:32 | packages/lib/universal/upload/put-file.ts:42 | apps/remix/app/routes/embed+/v1+/authoring+/document.create.tsx:63, apps/remix/app/routes/embed+/v1+/authoring+/template.create.tsx:61 |
| @documenso/remix | GET | /api/files/token/:token/envelopeItem/:envelopeItemId/download/:version? | apps/remix/server/api/files/files.ts:294 | packages/lib/utils/envelope-download.ts:34 | packages/lib/client-only/download-pdf.ts:47 |
| @documenso/remix | GET | /api/files/envelope/:envelopeId/envelopeItem/:envelopeItemId/download/:version? | apps/remix/server/api/files/files.ts:141 | packages/lib/utils/envelope-download.ts:35 | packages/lib/client-only/download-pdf.ts:47 |
| @documenso/ee | GET | /api/csc/oauth/authorize | packages/ee/server-only/signing/csc/hono/oauth-authorize.ts::cscOAuthAuthorizeRoute |  | apps/remix/app/routes/_recipient+/sign.$token+/_index.tsx:322, apps/remix/app/components/general/document-signing/csc-recipient-blocked-page.tsx:23, apps/remix/app/components/general/document-signing/csc-recipient-signing-in-progress-page.tsx:60, packages/ee/server-only/signing/csc/prepare-recipient-signing.ts:244, packages/auth/server/routes/embed.ts:138 |
| @documenso/ee | GET | /api/csc/session-status | packages/ee/server-only/signing/csc/hono/session-status.ts::cscSessionStatusRoute |  | packages/lib/client-only/hooks/use-embed-popup-auth.ts:149 |
| @documenso/remix | POST | /api/jobs/* | packages/lib/jobs/client/local.ts::getApiHandler |  | packages/lib/jobs/client/local.ts:380 |
| @documenso/remix | POST | /api/locale | apps/remix/app/routes/api+/locale.tsx::action |  | apps/remix/app/components/general/app-command-menu.tsx:874, packages/ui/components/common/language-switcher-dialog.tsx:27 |
| @documenso/remix | POST | /api/theme | apps/remix/app/routes/api+/theme.tsx::action |  | apps/remix/app/root.tsx:108 |
| @documenso/remix | POST | /api/preferred-team | apps/remix/app/routes/api+/preferred-team.tsx::action |  | apps/remix/app/components/general/unified-settings-layout.tsx:113 |
| @documenso/remix | POST | /api/user-preferences | apps/remix/app/routes/api+/user-preferences.tsx::action |  | apps/remix/app/providers/user-preferences.tsx:53 |
| @documenso/remix | GET | /api/limits | apps/remix/app/routes/api+/limits.tsx::loader | packages/ee/server-only/limits/client.ts:29 | packages/ee/server-only/limits/provider/client.tsx:59 |
| @documenso/remix | GET | /api/avatar/:id | apps/remix/app/routes/api+/avatar.$id.tsx::loader |  | packages/lib/utils/avatars.ts:8 |
| @documenso/remix | GET | /api/branding/logo/team/:teamId | apps/remix/app/routes/api+/branding.logo.team.$teamId.ts::loader |  | apps/remix/app/components/forms/branding-preferences-form.tsx:164, apps/remix/app/components/general/document-signing/document-signing-page-view-v1.tsx:153, apps/remix/app/components/general/envelope-editor/envelope-editor-header.tsx:75, apps/remix/app/components/general/envelope-signing/envelope-signer-header.tsx:40, packages/lib/utils/team-global-settings-to-branding.ts:19 |
| @documenso/remix | GET | /api/branding/logo/organisation/:orgId | apps/remix/app/routes/api+/branding.logo.organisation.$orgId.ts::loader |  | apps/remix/app/components/forms/branding-preferences-form.tsx:165, packages/lib/utils/team-global-settings-to-branding.ts:38 |
| @documenso/remix | GET | /share/:slug/opengraph | apps/remix/app/routes/_share+/share.$slug.opengraph.tsx::loader |  | packages/ui/components/document/document-share-button.tsx:101, packages/ui/components/document/document-share-button.tsx:169 |
| @documenso/remix | GET | /__htmltopdf/certificate | apps/remix/app/routes/_internal+/[__htmltopdf]+/certificate.tsx::loader |  | packages/lib/server-only/htmltopdf/get-certificate-pdf.ts:64 |
| @documenso/trpc | POST | /api/v2/embedding/create-presign-token | packages/trpc/server/embedding-router/create-embedding-presign-token.ts::createEmbeddingPresignTokenRoute |  | apps/remix/app/routes/embed+/playground.tsx:152 |
| @documenso/email | POST | /api/render | packages/email/preview/app/routes/api.render.tsx::action |  | packages/email/preview/app/components/playground.tsx:71 |
| @documenso/trpc | POST | /api/trpc/admin.claims.create | packages/trpc/server/admin-router/create-subscription-claim.ts::createSubscriptionClaimRoute |  | apps/remix/app/components/dialogs/claim-create-dialog.tsx:34 |
| @documenso/trpc | POST | /api/trpc/admin.claims.delete | packages/trpc/server/admin-router/delete-subscription-claim.ts::deleteSubscriptionClaimRoute |  | apps/remix/app/components/dialogs/claim-delete-dialog.tsx:30 |
| @documenso/trpc | GET | /api/trpc/admin.claims.find | packages/trpc/server/admin-router/find-subscription-claims.ts::findSubscriptionClaimsRoute |  | apps/remix/app/components/tables/admin-claims-table.tsx:41, apps/remix/app/routes/_authenticated+/admin+/organisation-stats._index.tsx:71 |
| @documenso/trpc | POST | /api/trpc/admin.claims.update | packages/trpc/server/admin-router/update-subscription-claim.ts::updateSubscriptionClaimRoute |  | apps/remix/app/components/dialogs/claim-update-dialog.tsx:34 |
| @documenso/trpc | POST | /api/trpc/admin.document.delete | packages/trpc/server/admin-router/delete-document.ts::deleteDocumentRoute |  | apps/remix/app/components/dialogs/admin-document-delete-dialog.tsx:33 |
| @documenso/trpc | POST | /api/trpc/admin.document.downloadAuditLogs | packages/trpc/server/admin-router/download-document-audit-logs.ts::downloadDocumentAuditLogsRoute |  | apps/remix/app/routes/_authenticated+/admin+/documents.$id.tsx:68 |
| @documenso/trpc | GET | /api/trpc/admin.document.find | packages/trpc/server/admin-router/find-documents.ts::findDocumentsRoute |  | apps/remix/app/routes/_authenticated+/admin+/documents._index.tsx:39 |
| @documenso/trpc | GET | /api/trpc/admin.document.findAuditLogs | packages/trpc/server/admin-router/find-document-audit-logs.ts::findDocumentAuditLogsRoute |  | apps/remix/app/components/tables/admin-document-logs-table.tsx:44, apps/remix/app/components/tables/admin-document-recipient-item-table.tsx:293 |
| @documenso/trpc | GET | /api/trpc/admin.document.findJobs | packages/trpc/server/admin-router/find-document-jobs.ts::findDocumentJobsRoute |  | apps/remix/app/components/tables/admin-document-jobs-table.tsx:22 |
| @documenso/trpc | GET | /api/trpc/admin.document.findUnsealed | packages/trpc/server/admin-router/find-unsealed-documents.ts::findUnsealedDocumentsRoute |  | apps/remix/app/routes/_authenticated+/admin+/unsealed-documents._index.tsx:33 |
| @documenso/trpc | POST | /api/trpc/admin.document.reseal | packages/trpc/server/admin-router/reseal-document.ts::resealDocumentRoute |  | apps/remix/app/routes/_authenticated+/admin+/documents.$id.tsx:51, apps/remix/app/routes/_authenticated+/admin+/unsealed-documents._index.tsx:43 |
| @documenso/trpc | GET | /api/trpc/admin.emailDomain.find | packages/trpc/server/admin-router/find-email-domains.ts::findEmailDomainsRoute |  | apps/remix/app/routes/_authenticated+/admin+/email-domains._index.tsx:35 |
| @documenso/trpc | GET | /api/trpc/admin.emailDomain.get | packages/trpc/server/admin-router/get-email-domain.ts::getEmailDomainRoute |  | apps/remix/app/routes/_authenticated+/admin+/email-domains.$id.tsx:47 |
| @documenso/trpc | POST | /api/trpc/admin.emailDomain.reregister | packages/trpc/server/admin-router/reregister-email-domain.ts::reregisterEmailDomainRoute |  | apps/remix/app/routes/_authenticated+/admin+/email-domains.$id.tsx:49 |
| @documenso/trpc | POST | /api/trpc/admin.emailTransport.create | packages/trpc/server/admin-router/email-transport/create-email-transport.ts::createEmailTransportRoute |  | apps/remix/app/components/dialogs/email-transport-create-dialog.tsx:32 |
| @documenso/trpc | POST | /api/trpc/admin.emailTransport.delete | packages/trpc/server/admin-router/email-transport/delete-email-transport.ts::deleteEmailTransportRoute |  | apps/remix/app/components/dialogs/email-transport-delete-dialog.tsx:39 |
| @documenso/trpc | GET | /api/trpc/admin.emailTransport.find | packages/trpc/server/admin-router/email-transport/find-email-transports.ts::findEmailTransportsRoute |  | apps/remix/app/components/forms/subscription-claim-form.tsx:70, apps/remix/app/components/tables/admin-email-transports-table.tsx:33, apps/remix/app/routes/_authenticated+/admin+/organisations.$id.tsx:584 |
| @documenso/trpc | POST | /api/trpc/admin.emailTransport.sendTest | packages/trpc/server/admin-router/email-transport/send-test-email-transport.ts::sendTestEmailTransportRoute |  | apps/remix/app/components/dialogs/email-transport-send-test-dialog.tsx:38 |
| @documenso/trpc | POST | /api/trpc/admin.emailTransport.update | packages/trpc/server/admin-router/email-transport/update-email-transport.ts::updateEmailTransportRoute |  | apps/remix/app/components/dialogs/email-transport-update-dialog.tsx:34 |
| @documenso/trpc | POST | /api/trpc/admin.license.resync | packages/trpc/server/admin-router/resync-license.ts::resyncLicenseRoute |  | apps/remix/app/components/general/admin-license-card.tsx:205 |
| @documenso/trpc | POST | /api/trpc/admin.organisation.create | packages/trpc/server/admin-router/create-admin-organisation.ts::createAdminOrganisationRoute |  | apps/remix/app/components/dialogs/admin-organisation-create-dialog.tsx:52 |
| @documenso/trpc | POST | /api/trpc/admin.organisation.delete | packages/trpc/server/admin-router/delete-organisation.ts::deleteOrganisationRoute |  | apps/remix/app/components/dialogs/admin-organisation-delete-dialog.tsx:59 |
| @documenso/trpc | GET | /api/trpc/admin.organisation.find | packages/trpc/server/admin-router/find-admin-organisations.ts::findAdminOrganisationsRoute |  | apps/remix/app/components/dialogs/admin-swap-subscription-dialog.tsx:39, apps/remix/app/components/tables/admin-organisations-table.tsx:58 |
| @documenso/trpc | GET | /api/trpc/admin.organisation.get | packages/trpc/server/admin-router/get-admin-organisation.ts::getAdminOrganisationRoute |  | apps/remix/app/routes/_authenticated+/admin+/organisations.$id.tsx:72 |
| @documenso/trpc | GET | /api/trpc/admin.organisation.stats.find | packages/trpc/server/admin-router/find-organisation-stats.ts::findOrganisationStatsRoute |  | apps/remix/app/components/tables/admin-organisation-stats-table.tsx:81 |
| @documenso/trpc | POST | /api/trpc/admin.organisation.stats.reset | packages/trpc/server/admin-router/reset-organisation-monthly-stat.ts::resetOrganisationMonthlyStatRoute |  | apps/remix/app/components/general/organisation-usage-reset-button.tsx:18 |
| @documenso/trpc | POST | /api/trpc/admin.organisation.subscription.swap | packages/trpc/server/admin-router/swap-organisation-subscription.ts::swapOrganisationSubscriptionRoute |  | apps/remix/app/components/dialogs/admin-swap-subscription-dialog.tsx:70 |
| @documenso/trpc | POST | /api/trpc/admin.organisation.subscription.sync | packages/trpc/server/admin-router/sync-organisation-subscription.ts::syncOrganisationSubscriptionRoute |  | apps/remix/app/components/dialogs/admin-organisation-sync-subscription-dialog.tsx:52 |
| @documenso/trpc | POST | /api/trpc/admin.organisation.update | packages/trpc/server/admin-router/update-admin-organisation.ts::updateAdminOrganisationRoute |  | apps/remix/app/routes/_authenticated+/admin+/organisations.$id.tsx:477, apps/remix/app/routes/_authenticated+/admin+/organisations.$id.tsx:582 |
| @documenso/trpc | POST | /api/trpc/admin.organisationMember.delete | packages/trpc/server/admin-router/delete-organisation-member.ts::deleteAdminOrganisationMemberRoute |  | apps/remix/app/components/dialogs/admin-organisation-member-delete-dialog.tsx:43 |
| @documenso/trpc | POST | /api/trpc/admin.organisationMember.updateRole | packages/trpc/server/admin-router/update-organisation-member-role.ts::updateOrganisationMemberRoleRoute |  | apps/remix/app/components/dialogs/admin-organisation-member-update-dialog.tsx:66 |
| @documenso/trpc | POST | /api/trpc/admin.recipient.delete | packages/trpc/server/admin-router/delete-recipient.ts::deleteRecipientRoute |  | apps/remix/app/components/dialogs/admin-recipient-delete-dialog.tsx:69 |
| @documenso/trpc | POST | /api/trpc/admin.recipient.update | packages/trpc/server/admin-router/update-recipient.ts::updateRecipientRoute |  | apps/remix/app/components/tables/admin-document-recipient-item-table.tsx:75 |
| @documenso/trpc | GET | /api/trpc/admin.search | packages/trpc/server/admin-router/admin-search.ts::adminSearchRoute |  | apps/remix/app/components/general/use-admin-search-categories.ts:83 |
| @documenso/trpc | POST | /api/trpc/admin.stripe.createCustomer | packages/trpc/server/admin-router/create-stripe-customer.ts::createStripeCustomerRoute |  | apps/remix/app/routes/_authenticated+/admin+/organisations.$id.tsx:82 |
| @documenso/trpc | GET | /api/trpc/admin.team.get | packages/trpc/server/admin-router/get-admin-team.ts::getAdminTeamRoute |  | apps/remix/app/routes/_authenticated+/admin+/teams.$id.tsx:32 |
| @documenso/trpc | POST | /api/trpc/admin.teamMember.delete | packages/trpc/server/admin-router/delete-team-member.ts::deleteAdminTeamMemberRoute |  | apps/remix/app/components/dialogs/admin-team-member-delete-dialog.tsx:43 |
| @documenso/trpc | POST | /api/trpc/admin.updateSiteSetting | packages/trpc/server/admin-router/update-site-setting.ts::updateSiteSettingRoute |  | apps/remix/app/components/general/admin-email-blocklist-section.tsx:70, apps/remix/app/components/general/admin-site-banner-section.tsx:62 |
| @documenso/trpc | POST | /api/trpc/admin.user.create | packages/trpc/server/admin-router/create-user.ts::createUserRoute |  | apps/remix/app/components/dialogs/admin-user-create-dialog.tsx:49 |
| @documenso/trpc | POST | /api/trpc/admin.user.delete | packages/trpc/server/admin-router/delete-user.ts::deleteUserRoute |  | apps/remix/app/components/dialogs/admin-user-delete-dialog.tsx:35 |
| @documenso/trpc | POST | /api/trpc/admin.user.disable | packages/trpc/server/admin-router/disable-user.ts::disableUserRoute |  | apps/remix/app/components/dialogs/admin-user-disable-dialog.tsx:34 |
| @documenso/trpc | POST | /api/trpc/admin.user.enable | packages/trpc/server/admin-router/enable-user.ts::enableUserRoute |  | apps/remix/app/components/dialogs/admin-user-enable-dialog.tsx:34 |
| @documenso/trpc | GET | /api/trpc/admin.user.findTeams | packages/trpc/server/admin-router/find-user-teams.ts::findUserTeamsRoute |  | apps/remix/app/components/tables/admin-user-teams-table.tsx:31 |
| @documenso/trpc | GET | /api/trpc/admin.user.get | packages/trpc/server/admin-router/get-user.ts::getUserRoute |  | apps/remix/app/routes/_authenticated+/admin+/users.$id.tsx:34 |
| @documenso/trpc | POST | /api/trpc/admin.user.resetTwoFactor | packages/trpc/server/admin-router/reset-two-factor-authentication.ts::resetTwoFactorRoute |  | apps/remix/app/components/dialogs/admin-user-reset-two-factor-dialog.tsx:36 |
| @documenso/trpc | POST | /api/trpc/admin.user.update | packages/trpc/server/admin-router/update-user.ts::updateUserRoute |  | apps/remix/app/routes/_authenticated+/admin+/users.$id.tsx:80 |
| @documenso/trpc | POST | /api/trpc/apiToken.create | packages/trpc/server/api-token-router/create-api-token.ts::createApiTokenRoute |  | apps/remix/app/components/dialogs/token-create-dialog.tsx:78 |
| @documenso/trpc | POST | /api/trpc/apiToken.delete | packages/trpc/server/api-token-router/delete-api-token.ts::deleteApiTokenRoute |  | apps/remix/app/components/dialogs/token-delete-dialog.tsx:50 |
| @documenso/trpc | GET | /api/trpc/apiToken.getMany | packages/trpc/server/api-token-router/get-api-tokens.ts::getApiTokensRoute |  | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.tokens.tsx:35 |
| @documenso/trpc | GET | /api/trpc/auth.getAuthMethods | packages/trpc/server/auth-router/get-auth-methods.ts::getAuthMethodsRoute |  | apps/remix/app/components/general/document-signing/document-signing-auth-password.tsx:45 |
| @documenso/trpc | POST | /api/trpc/auth.passkey.create | packages/trpc/server/auth-router/create-passkey.ts::createPasskeyRoute |  | apps/remix/app/components/dialogs/passkey-create-dialog.tsx:59 |
| @documenso/trpc | POST | /api/trpc/auth.passkey.createAuthenticationOptions | packages/trpc/server/auth-router/create-passkey-authentication-options.ts::createPasskeyAuthenticationOptionsRoute |  | apps/remix/app/components/general/document-signing/document-signing-auth-passkey.tsx:65 |
| @documenso/trpc | POST | /api/trpc/auth.passkey.createRegistrationOptions | packages/trpc/server/auth-router/create-passkey-registration-options.ts::createPasskeyRegistrationOptionsRoute |  | apps/remix/app/components/dialogs/passkey-create-dialog.tsx:57 |
| @documenso/trpc | POST | /api/trpc/auth.passkey.createSigninOptions | packages/trpc/server/auth-router/create-passkey-signin-options.ts::createPasskeySigninOptionsRoute |  | apps/remix/app/components/forms/signin.tsx:120 |
| @documenso/trpc | POST | /api/trpc/auth.passkey.delete | packages/trpc/server/auth-router/delete-passkey.ts::deletePasskeyRoute |  | apps/remix/app/components/tables/settings-security-passkey-table-actions.tsx:75 |
| @documenso/trpc | GET | /api/trpc/auth.passkey.find | packages/trpc/server/auth-router/find-passkeys.ts::findPasskeysRoute |  | apps/remix/app/components/general/document-signing/document-signing-auth-provider.tsx:94, apps/remix/app/components/tables/settings-security-passkey-table.tsx:27 |
| @documenso/trpc | POST | /api/trpc/auth.passkey.update | packages/trpc/server/auth-router/update-passkey.ts::updatePasskeyRoute |  | apps/remix/app/components/tables/settings-security-passkey-table-actions.tsx:56 |
| @documenso/trpc | POST | /api/trpc/document.accessAuth.request2FAEmail | packages/trpc/server/document-router/access-auth-request-2fa-email.ts::accessAuthRequest2FAEmailRoute |  | apps/remix/app/components/general/document-signing/access-auth-2fa-form.tsx:54 |
| @documenso/trpc | GET | /api/trpc/organisation.internal.getOrganisationSession | packages/trpc/server/organisation-router/get-organisation-session.ts::getOrganisationSessionRoute |  | packages/lib/client-only/providers/session.tsx:70 |
| @documenso/trpc | POST | /api/trpc/document.auditLog.download | packages/trpc/server/document-router/download-document-audit-logs.ts::downloadDocumentAuditLogsRoute |  | apps/remix/app/components/general/document/document-audit-log-download-button.tsx:21 |
| @documenso/trpc | GET | /api/trpc/document.auditLog.find | packages/trpc/server/document-router/find-document-audit-logs.ts::findDocumentAuditLogsRoute |  | apps/remix/app/components/general/document/document-page-view-recent-activity.tsx:23, apps/remix/app/components/tables/document-logs-table.tsx:37 |
| @documenso/trpc | POST | /api/trpc/document.create | packages/trpc/server/document-router/create-document.ts::createDocumentRoute |  | apps/remix/app/components/general/document/document-upload-button-legacy.tsx:50 |
| @documenso/trpc | POST | /api/trpc/document.distribute | packages/trpc/server/document-router/distribute-document.ts::distributeDocumentRoute |  | apps/remix/app/components/general/document/document-edit-form.tsx:105 |
| @documenso/trpc | POST | /api/trpc/document.downloadCertificate | packages/trpc/server/document-router/download-document-certificate.ts::downloadDocumentCertificateRoute |  | apps/remix/app/components/general/document/document-certificate-download-button.tsx:28 |
| @documenso/trpc | GET | /api/trpc/document.find | packages/trpc/server/document-router/find-documents.ts::findDocumentsRoute |  | apps/remix/app/components/general/template/template-page-view-documents-table.tsx:64, apps/remix/app/components/general/template/template-page-view-recent-activity.tsx:20 |
| @documenso/trpc | GET | /api/trpc/document.findDocumentsInternal | packages/trpc/server/document-router/find-documents-internal.ts::findDocumentsInternalRoute |  | apps/remix/app/routes/_authenticated+/t.$teamUrl+/documents._index.tsx:95 |
| @documenso/trpc | GET | /api/trpc/document.get | packages/trpc/server/document-router/get-document.ts::getDocumentRoute |  | apps/remix/app/components/general/document/document-certificate-qr-view.tsx:52, apps/remix/app/components/general/document/document-edit-form.tsx:57 |
| @documenso/trpc | GET | /api/trpc/document.inbox.find | packages/trpc/server/document-router/find-inbox.ts::findInboxRoute |  | apps/remix/app/components/tables/inbox-table.tsx:47 |
| @documenso/trpc | GET | /api/trpc/document.inbox.getCount | packages/trpc/server/document-router/get-inbox-count.ts::getInboxCountRoute |  | apps/remix/app/components/general/app-header.tsx:29, apps/remix/app/components/general/app-nav-mobile.tsx:30 |
| @documenso/trpc | GET | /api/trpc/document.search | packages/trpc/server/document-router/search-document.ts::searchDocumentRoute |  | apps/remix/app/components/general/app-command-menu.tsx:104 |
| @documenso/trpc | POST | /api/trpc/document.share | packages/trpc/server/document-router/share-document.ts::shareDocumentRoute |  | packages/lib/client-only/hooks/use-copy-share-link.ts:14, packages/ui/components/document/document-share-button.tsx:58 |
| @documenso/trpc | POST | /api/trpc/document.update | packages/trpc/server/document-router/update-document.ts::updateDocumentRoute |  | apps/remix/app/components/general/document/document-edit-form.tsx:69, apps/remix/app/components/general/legacy-field-warning-popover.tsx:28 |
| @documenso/trpc | POST | /api/trpc/embeddingPresign.createEmbeddingDocument | packages/trpc/server/embedding-router/create-embedding-document.ts::createEmbeddingDocumentRoute |  | apps/remix/app/routes/embed+/v1+/authoring+/document.create.tsx:35 |
| @documenso/trpc | POST | /api/trpc/embeddingPresign.createEmbeddingEnvelope | packages/trpc/server/embedding-router/create-embedding-envelope.ts::createEmbeddingEnvelopeRoute |  | apps/remix/app/routes/embed+/v2+/authoring+/envelope.create._index.tsx:175 |
| @documenso/trpc | POST | /api/trpc/embeddingPresign.createEmbeddingTemplate | packages/trpc/server/embedding-router/create-embedding-template.ts::createEmbeddingTemplateRoute |  | apps/remix/app/routes/embed+/v1+/authoring+/template.create.tsx:33 |
| @documenso/trpc | GET | /api/trpc/embeddingPresign.getMultiSignDocument | packages/trpc/server/embedding-router/get-multi-sign-document.ts::getMultiSignDocumentRoute |  | apps/remix/app/components/embed/multisign/multi-sign-document-signing-view.tsx:72 |
| @documenso/trpc | POST | /api/trpc/embeddingPresign.persistEmbedSignature | packages/trpc/server/embedding-router/persist-embed-signature.ts::persistEmbedSignatureRoute |  | apps/remix/app/components/embed/use-persist-embed-signature.ts:16 |
| @documenso/trpc | POST | /api/trpc/embeddingPresign.updateEmbeddingDocument | packages/trpc/server/embedding-router/update-embedding-document.ts::updateEmbeddingDocumentRoute |  | apps/remix/app/routes/embed+/v1+/authoring+/document.edit.$id.tsx:158 |
| @documenso/trpc | POST | /api/trpc/embeddingPresign.updateEmbeddingEnvelope | packages/trpc/server/embedding-router/update-embedding-envelope.ts::updateEmbeddingEnvelopeRoute |  | apps/remix/app/routes/embed+/v2+/authoring+/envelope.edit.$id.tsx:176 |
| @documenso/trpc | POST | /api/trpc/embeddingPresign.updateEmbeddingTemplate | packages/trpc/server/embedding-router/update-embedding-template.ts::updateEmbeddingTemplateRoute |  | apps/remix/app/routes/embed+/v1+/authoring+/template.edit.$id.tsx:158 |
| @documenso/trpc | GET | /api/trpc/enterprise.billing.invoices.get | packages/trpc/server/enterprise-router/get-invoices.ts::getInvoicesRoute |  | apps/remix/app/components/tables/organisation-billing-invoices-table.tsx:26 |
| @documenso/trpc | GET | /api/trpc/enterprise.billing.plans.get | packages/trpc/server/enterprise-router/get-plans.ts::getPlansRoute |  | apps/remix/app/components/dialogs/organisation-create-dialog.tsx:78 |
| @documenso/trpc | POST | /api/trpc/enterprise.billing.subscription.create | packages/trpc/server/enterprise-router/create-subscription.ts::createSubscriptionRoute |  | apps/remix/app/components/general/billing-plans.tsx:155, apps/remix/app/components/general/billing-plans.tsx:313 |
| @documenso/trpc | GET | /api/trpc/enterprise.billing.subscription.get | packages/trpc/server/enterprise-router/get-subscription.ts::getSubscriptionRoute |  | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.billing.tsx:32 |
| @documenso/trpc | POST | /api/trpc/enterprise.billing.subscription.manage | packages/trpc/server/enterprise-router/manage-subscription.ts::manageSubscriptionRoute |  | apps/remix/app/components/general/organisations/organisation-billing-banner.tsx:36, apps/remix/app/components/general/organisations/organisation-billing-portal-button.tsx:20 |
| @documenso/trpc | POST | /api/trpc/enterprise.billing.subscription.sync | packages/trpc/server/enterprise-router/sync-subscription.ts::syncSubscriptionRoute |  | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.billing.tsx:37 |
| @documenso/trpc | POST | /api/trpc/enterprise.csc.signEnvelope | packages/trpc/server/enterprise-router/csc-sign-envelope.ts::cscSignEnvelopeRoute |  | apps/remix/app/components/general/document-signing/csc-recipient-signing-in-progress-page.tsx:24, apps/remix/app/components/general/envelope-signing/envelope-signing-complete-dialog.tsx:64 |
| @documenso/trpc | POST | /api/trpc/enterprise.organisation.authenticationPortal.declineLinkAccount | packages/trpc/server/enterprise-router/decline-link-organisation-account.ts::declineLinkOrganisationAccountRoute |  | apps/remix/app/routes/_unauthenticated+/organisation.sso.confirmation.$token.tsx:124 |
| @documenso/trpc | GET | /api/trpc/enterprise.organisation.authenticationPortal.get | packages/trpc/server/enterprise-router/get-organisation-authentication-portal.ts::getOrganisationAuthenticationPortalRoute |  | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.sso.tsx:71 |
| @documenso/trpc | POST | /api/trpc/enterprise.organisation.authenticationPortal.linkAccount | packages/trpc/server/enterprise-router/link-organisation-account.ts::linkOrganisationAccountRoute |  | apps/remix/app/routes/_unauthenticated+/organisation.sso.confirmation.$token.tsx:141 |
| @documenso/trpc | POST | /api/trpc/enterprise.organisation.authenticationPortal.update | packages/trpc/server/enterprise-router/update-organisation-authentication-portal.ts::updateOrganisationAuthenticationPortalRoute |  | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.sso.tsx:124 |
| @documenso/trpc | POST | /api/trpc/enterprise.organisation.email.create | packages/trpc/server/enterprise-router/create-organisation-email.ts::createOrganisationEmailRoute |  | apps/remix/app/components/dialogs/organisation-email-create-dialog.tsx:70 |
| @documenso/trpc | POST | /api/trpc/enterprise.organisation.email.delete | packages/trpc/server/enterprise-router/delete-organisation-email.ts::deleteOrganisationEmailRoute |  | apps/remix/app/components/dialogs/organisation-email-delete-dialog.tsx:32 |
| @documenso/trpc | GET | /api/trpc/enterprise.organisation.email.find | packages/trpc/server/enterprise-router/find-organisation-emails.ts::findOrganisationEmailsRoute |  | apps/remix/app/components/dialogs/envelope-distribute-dialog.tsx:103, apps/remix/app/components/forms/email-preferences-form.tsx:69, apps/remix/app/components/general/envelope-editor/envelope-editor-settings-dialog.tsx:232, packages/ui/primitives/document-flow/add-subject.tsx:90, packages/ui/primitives/template-flow/add-template-settings.tsx:133 |
| @documenso/trpc | POST | /api/trpc/enterprise.organisation.email.update | packages/trpc/server/enterprise-router/update-organisation-email.ts::updateOrganisationEmailRoute |  | apps/remix/app/components/dialogs/organisation-email-update-dialog.tsx:62 |
| @documenso/trpc | POST | /api/trpc/enterprise.organisation.emailDomain.create | packages/trpc/server/enterprise-router/create-organisation-email-domain.ts::createOrganisationEmailDomainRoute |  | apps/remix/app/components/dialogs/organisation-email-domain-create-dialog.tsx:67 |
| @documenso/trpc | POST | /api/trpc/enterprise.organisation.emailDomain.delete | packages/trpc/server/enterprise-router/delete-organisation-email-domain.ts::deleteOrganisationEmailDomainRoute |  | apps/remix/app/components/dialogs/organisation-email-domain-delete-dialog.tsx:56 |
| @documenso/trpc | GET | /api/trpc/enterprise.organisation.emailDomain.find | packages/trpc/server/enterprise-router/find-organisation-email-domain.ts::findOrganisationEmailDomainsRoute |  | apps/remix/app/components/tables/organisation-email-domains-table.tsx:44 |
| @documenso/trpc | GET | /api/trpc/enterprise.organisation.emailDomain.get | packages/trpc/server/enterprise-router/get-organisation-email-domain.ts::getOrganisationEmailDomainRoute |  | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.email-domains.$id.tsx:41 |
| @documenso/trpc | POST | /api/trpc/enterprise.organisation.emailDomain.verify | packages/trpc/server/enterprise-router/verify-organisation-email-domain.ts::verifyOrganisationEmailDomainRoute |  | apps/remix/app/components/tables/organisation-email-domains-table.tsx:35 |
| @documenso/trpc | POST | /api/trpc/envelope.attachment.create | packages/trpc/server/envelope-router/attachment/create-attachment.ts::createAttachmentRoute |  | apps/remix/app/components/general/document/document-attachments-popover.tsx:58 |
| @documenso/trpc | POST | /api/trpc/envelope.attachment.delete | packages/trpc/server/envelope-router/attachment/delete-attachment.ts::deleteAttachmentRoute |  | apps/remix/app/components/general/document/document-attachments-popover.tsx:64 |
| @documenso/trpc | GET | /api/trpc/envelope.attachment.find | packages/trpc/server/envelope-router/attachment/find-attachments.ts::findAttachmentsRoute |  | apps/remix/app/components/general/document-signing/document-signing-attachments-popover.tsx:19, apps/remix/app/components/general/document/document-attachments-popover.tsx:47 |
| @documenso/trpc | POST | /api/trpc/envelope.bulk.cancel | packages/trpc/server/envelope-router/bulk-cancel-envelopes.ts::bulkCancelEnvelopesRoute |  | apps/remix/app/components/dialogs/envelopes-bulk-cancel-dialog.tsx:47 |
| @documenso/trpc | POST | /api/trpc/envelope.bulk.delete | packages/trpc/server/envelope-router/bulk-delete-envelopes.ts::bulkDeleteEnvelopesRoute |  | apps/remix/app/components/dialogs/envelopes-bulk-delete-dialog.tsx:41 |
| @documenso/trpc | POST | /api/trpc/envelope.bulk.move | packages/trpc/server/envelope-router/bulk-move-envelopes.ts::bulkMoveEnvelopesRoute |  | apps/remix/app/components/dialogs/envelopes-bulk-move-dialog.tsx:73 |
| @documenso/trpc | POST | /api/trpc/envelope.cancel | packages/trpc/server/envelope-router/cancel-envelope.ts::cancelEnvelopeRoute |  | apps/remix/app/components/dialogs/envelope-cancel-dialog.tsx:35 |
| @documenso/trpc | POST | /api/trpc/envelope.content.set | packages/trpc/server/envelope-router/set-envelope-contents.ts::setEnvelopeContentsRoute |  | packages/lib/client-only/providers/envelope-editor-provider.tsx:276 |
| @documenso/trpc | POST | /api/trpc/envelope.content.uploadImage | packages/trpc/server/envelope-router/upload-envelope-content-image.ts::uploadEnvelopeContentImageRoute |  | apps/remix/app/components/general/envelope-editor/content-image-upload-dialog.tsx:54 |
| @documenso/trpc | POST | /api/trpc/envelope.create | packages/trpc/server/envelope-router/create-envelope.ts::createEnvelopeRoute |  | apps/remix/app/components/general/envelope/envelope-drop-zone-wrapper.tsx:53, apps/remix/app/components/general/envelope/envelope-upload-button.tsx:51 |
| @documenso/trpc | POST | /api/trpc/envelope.delete | packages/trpc/server/envelope-router/delete-envelope.ts::deleteEnvelopeRoute |  | apps/remix/app/components/dialogs/envelope-delete-dialog.tsx:54 |
| @documenso/trpc | POST | /api/trpc/envelope.distribute | packages/trpc/server/envelope-router/distribute-envelope.ts::distributeEnvelopeRoute |  | apps/remix/app/components/dialogs/envelope-distribute-dialog.tsx:81 |
| @documenso/trpc | POST | /api/trpc/envelope.duplicate | packages/trpc/server/envelope-router/duplicate-envelope.ts::duplicateEnvelopeRoute |  | apps/remix/app/components/dialogs/envelope-duplicate-dialog.tsx:53 |
| @documenso/trpc | GET | /api/trpc/envelope.editor.get | packages/trpc/server/envelope-router/get-editor-envelope.ts::getEditorEnvelopeRoute |  | apps/remix/app/routes/_authenticated+/t.$teamUrl+/documents.$id.edit.tsx:28, packages/lib/client-only/providers/envelope-editor-provider.tsx:564 |
| @documenso/trpc | GET | /api/trpc/envelope.field.getSignatures | packages/trpc/server/envelope-router/envelope-fields/get-envelope-field-signatures.ts::getEnvelopeFieldSignaturesRoute |  | apps/remix/app/routes/_authenticated+/t.$teamUrl+/documents.$id._index.tsx:64 |
| @documenso/trpc | POST | /api/trpc/envelope.field.set | packages/trpc/server/envelope-router/set-envelope-fields.ts::setEnvelopeFieldsRoute |  | packages/lib/client-only/providers/envelope-editor-provider.tsx:275 |
| @documenso/trpc | POST | /api/trpc/envelope.field.sign | packages/trpc/server/envelope-router/sign-envelope-field.ts::signEnvelopeFieldRoute |  | apps/remix/app/components/general/document-signing/envelope-signing-provider.tsx:143 |
| @documenso/trpc | GET | /api/trpc/envelope.get | packages/trpc/server/envelope-router/get-envelope.ts::getEnvelopeRoute |  | apps/remix/app/routes/_authenticated+/t.$teamUrl+/documents.$id._index.tsx:55, apps/remix/app/routes/_authenticated+/t.$teamUrl+/templates.$id._index.tsx:47 |
| @documenso/trpc | POST | /api/trpc/envelope.item.createMany | packages/trpc/server/envelope-router/create-envelope-items.ts::createEnvelopeItemsRoute |  | apps/remix/app/components/general/envelope-editor/envelope-editor-upload-page.tsx:106 |
| @documenso/trpc | POST | /api/trpc/envelope.item.delete | packages/trpc/server/envelope-router/delete-envelope-item.ts::deleteEnvelopeItemRoute |  | apps/remix/app/components/dialogs/envelope-item-delete-dialog.tsx:39 |
| @documenso/trpc | GET | /api/trpc/envelope.item.getMany | packages/trpc/server/envelope-router/get-envelope-items.ts::getEnvelopeItemsRoute |  | apps/remix/app/components/dialogs/template-use-dialog.tsx:130 |
| @documenso/trpc | GET | /api/trpc/envelope.item.getManyByToken | packages/trpc/server/envelope-router/get-envelope-items-by-token.ts::getEnvelopeItemsByTokenRoute |  | apps/remix/app/components/dialogs/envelope-download-dialog.tsx:94, apps/remix/app/components/dialogs/envelopes-bulk-download-dialog.tsx:153 |
| @documenso/trpc | POST | /api/trpc/envelope.item.replacePdf | packages/trpc/server/envelope-router/replace-envelope-item-pdf.ts::replaceEnvelopeItemPdfRoute |  | apps/remix/app/components/dialogs/envelope-item-edit-dialog.tsx:78, apps/remix/app/components/general/envelope-editor/envelope-editor-upload-page.tsx:142 |
| @documenso/trpc | POST | /api/trpc/envelope.item.updateMany | packages/trpc/server/envelope-router/update-envelope-items.ts::updateEnvelopeItemsRoute |  | apps/remix/app/components/general/envelope-editor/envelope-editor-upload-page.tsx:118 |
| @documenso/trpc | POST | /api/trpc/envelope.recipient.report | packages/trpc/server/envelope-router/envelope-recipients/report-recipient.ts::reportRecipientRoute |  | apps/remix/app/routes/_recipient+/report.$token.tsx:43 |
| @documenso/trpc | POST | /api/trpc/envelope.recipient.set | packages/trpc/server/envelope-router/set-envelope-recipients.ts::setEnvelopeRecipientsRoute |  | packages/lib/client-only/providers/envelope-editor-provider.tsx:274 |
| @documenso/trpc | POST | /api/trpc/envelope.redistribute | packages/trpc/server/envelope-router/redistribute-envelope.ts::redistributeEnvelopeRoute |  | apps/remix/app/components/dialogs/envelope-redistribute-dialog.tsx:59 |
| @documenso/trpc | POST | /api/trpc/envelope.saveAsTemplate | packages/trpc/server/envelope-router/save-as-template.ts::saveAsTemplateRoute |  | apps/remix/app/components/dialogs/envelope-save-as-template-dialog.tsx:60 |
| @documenso/trpc | GET | /api/trpc/envelope.signingStatus | packages/trpc/server/envelope-router/signing-status-envelope.ts::signingStatusEnvelopeRoute |  | apps/remix/app/routes/_recipient+/sign.$token+/complete.tsx:125 |
| @documenso/trpc | POST | /api/trpc/envelope.update | packages/trpc/server/envelope-router/update-envelope.ts::updateEnvelopeRoute |  | apps/remix/app/components/dialogs/envelope-rename-dialog.tsx:41, packages/lib/client-only/providers/envelope-editor-provider.tsx:277 |
| @documenso/trpc | POST | /api/trpc/envelope.use | packages/trpc/server/envelope-router/use-envelope.ts::useEnvelopeRoute |  | apps/remix/app/components/dialogs/template-use-dialog.tsx:183 |
| @documenso/trpc | POST | /api/trpc/field.removeSignedFieldWithToken | packages/trpc/server/field-router/router.ts::removeSignedFieldWithToken |  | apps/remix/app/components/embed/multisign/multi-sign-document-signing-view.tsx:80, apps/remix/app/components/general/document-signing/document-signing-checkbox-field.tsx:88, apps/remix/app/components/general/document-signing/document-signing-date-field.tsx:51, apps/remix/app/components/general/document-signing/document-signing-dropdown-field.tsx:54, apps/remix/app/components/general/document-signing/document-signing-email-field.tsx:47, apps/remix/app/components/general/document-signing/document-signing-initials-field.tsx:53, apps/remix/app/components/general/document-signing/document-signing-name-field.tsx:55, apps/remix/app/components/general/document-signing/document-signing-number-field.tsx:79, apps/remix/app/components/general/document-signing/document-signing-radio-field.tsx:56, apps/remix/app/components/general/document-signing/document-signing-signature-field.tsx:73, apps/remix/app/components/general/document-signing/document-signing-text-field.tsx:71 |
| @documenso/trpc | POST | /api/trpc/field.setFieldsForDocument | packages/trpc/server/field-router/router.ts::setFieldsForDocument |  | apps/remix/app/components/general/document/document-edit-form.tsx:81 |
| @documenso/trpc | POST | /api/trpc/field.setFieldsForTemplate | packages/trpc/server/field-router/router.ts::setFieldsForTemplate |  | apps/remix/app/components/general/template/template-edit-form.tsx:97 |
| @documenso/trpc | POST | /api/trpc/field.signFieldWithToken | packages/trpc/server/field-router/router.ts::signFieldWithToken |  | apps/remix/app/components/embed/multisign/multi-sign-document-signing-view.tsx:79, apps/remix/app/components/general/document-signing/document-signing-auto-sign.tsx:60, apps/remix/app/components/general/document-signing/document-signing-checkbox-field.tsx:85, apps/remix/app/components/general/document-signing/document-signing-date-field.tsx:48, apps/remix/app/components/general/document-signing/document-signing-dropdown-field.tsx:51, apps/remix/app/components/general/document-signing/document-signing-email-field.tsx:44, apps/remix/app/components/general/document-signing/document-signing-initials-field.tsx:50, apps/remix/app/components/general/document-signing/document-signing-name-field.tsx:52, apps/remix/app/components/general/document-signing/document-signing-number-field.tsx:76, apps/remix/app/components/general/document-signing/document-signing-radio-field.tsx:53, apps/remix/app/components/general/document-signing/document-signing-signature-field.tsx:70, apps/remix/app/components/general/document-signing/document-signing-text-field.tsx:68 |
| @documenso/trpc | POST | /api/trpc/folder.createFolder | packages/trpc/server/folder-router/router.ts::createFolder |  | apps/remix/app/components/dialogs/folder-create-dialog.tsx:47 |
| @documenso/trpc | POST | /api/trpc/folder.deleteFolder | packages/trpc/server/folder-router/router.ts::deleteFolder |  | apps/remix/app/components/dialogs/folder-delete-dialog.tsx:34 |
| @documenso/trpc | GET | /api/trpc/folder.findFoldersInternal | packages/trpc/server/folder-router/router.ts::findFoldersInternal |  | apps/remix/app/components/dialogs/envelopes-bulk-move-dialog.tsx:63 |
| @documenso/trpc | GET | /api/trpc/folder.getFolders | packages/trpc/server/folder-router/router.ts::getFolders |  | apps/remix/app/components/general/folder/folder-grid.tsx:41, apps/remix/app/routes/_authenticated+/t.$teamUrl+/documents.folders._index.tsx:43, apps/remix/app/routes/_authenticated+/t.$teamUrl+/templates.folders._index.tsx:43 |
| @documenso/trpc | POST | /api/trpc/folder.updateFolder | packages/trpc/server/folder-router/router.ts::updateFolder |  | apps/remix/app/components/dialogs/folder-move-dialog.tsx:42, apps/remix/app/components/dialogs/folder-update-dialog.tsx:44, apps/remix/app/components/general/folder/folder-card.tsx:38 |
| @documenso/trpc | GET | /api/trpc/organisation.analytics.getDocumentsOverTime | packages/trpc/server/organisation-router/get-organisation-analytics-documents-over-time.ts::getOrganisationAnalyticsDocumentsOverTimeRoute |  | apps/remix/app/routes/_authenticated+/o.$orgUrl.analytics._index.tsx:85 |
| @documenso/trpc | GET | /api/trpc/organisation.analytics.getOverview | packages/trpc/server/organisation-router/get-organisation-analytics-overview.ts::getOrganisationAnalyticsOverviewRoute |  | apps/remix/app/routes/_authenticated+/o.$orgUrl.analytics._index.tsx:84 |
| @documenso/trpc | GET | /api/trpc/organisation.analytics.getStatusBreakdown | packages/trpc/server/organisation-router/get-organisation-analytics-status-breakdown.ts::getOrganisationAnalyticsStatusBreakdownRoute |  | apps/remix/app/routes/_authenticated+/o.$orgUrl.analytics._index.tsx:86 |
| @documenso/trpc | GET | /api/trpc/organisation.analytics.getTeamActivity | packages/trpc/server/organisation-router/get-organisation-analytics-team-activity.ts::getOrganisationAnalyticsTeamActivityRoute |  | apps/remix/app/routes/_authenticated+/o.$orgUrl.analytics._index.tsx:91 |
| @documenso/trpc | GET | /api/trpc/organisation.analytics.getTemplateUsage | packages/trpc/server/organisation-router/get-organisation-analytics-template-usage.ts::getOrganisationAnalyticsTemplateUsageRoute |  | apps/remix/app/routes/_authenticated+/o.$orgUrl.analytics._index.tsx:87 |
| @documenso/trpc | POST | /api/trpc/organisation.create | packages/trpc/server/organisation-router/create-organisation.ts::createOrganisationRoute |  | apps/remix/app/components/dialogs/organisation-create-dialog.tsx:76, apps/remix/app/components/general/billing-plans.tsx:157 |
| @documenso/trpc | POST | /api/trpc/organisation.delete | packages/trpc/server/organisation-router/delete-organisation.ts::deleteOrganisationRoute |  | apps/remix/app/components/dialogs/organisation-delete-dialog.tsx:56 |
| @documenso/trpc | GET | /api/trpc/organisation.get | packages/trpc/server/organisation-router/get-organisation.ts::getOrganisationRoute |  | apps/remix/app/components/dialogs/organisation-member-invite-dialog.tsx:121, apps/remix/app/components/dialogs/team-create-dialog.tsx:58, apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.branding.tsx:41, apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.certificates.tsx:19, apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.document.tsx:26, apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.email.tsx:22, apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.reminders.tsx:19 |
| @documenso/trpc | GET | /api/trpc/organisation.getMany | packages/trpc/server/organisation-router/get-organisations.ts::getOrganisationsRoute |  | apps/remix/app/components/tables/user-organisations-table.tsx:25 |
| @documenso/trpc | GET | /api/trpc/organisation.getQuotaFlags | packages/trpc/server/organisation-router/get-organisation-quota-flags.ts::getOrganisationQuotaFlagsRoute |  | apps/remix/app/components/general/organisations/organisation-quota-banner.tsx:27 |
| @documenso/trpc | POST | /api/trpc/organisation.group.create | packages/trpc/server/organisation-router/create-organisation-group.ts::createOrganisationGroupRoute |  | apps/remix/app/components/dialogs/organisation-group-create-dialog.tsx:71 |
| @documenso/trpc | POST | /api/trpc/organisation.group.delete | packages/trpc/server/organisation-router/delete-organisation-group.ts::deleteOrganisationGroupRoute |  | apps/remix/app/components/dialogs/organisation-group-delete-dialog.tsx:38 |
| @documenso/trpc | GET | /api/trpc/organisation.group.find | packages/trpc/server/organisation-router/find-organisation-groups.ts::findOrganisationGroupsRoute |  | apps/remix/app/components/dialogs/team-inherit-member-enable-dialog.tsx:44, apps/remix/app/components/tables/organisation-groups-table.tsx:30, apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.groups.$id.tsx:48, apps/remix/app/components/general/organisation-groups-multiselect-combobox.tsx:71 |
| @documenso/trpc | POST | /api/trpc/organisation.group.update | packages/trpc/server/organisation-router/update-organisation-group.ts::updateOrganisationGroupRoute |  | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.groups.$id.tsx:136 |
| @documenso/trpc | POST | /api/trpc/organisation.leave | packages/trpc/server/organisation-router/leave-organisation.ts::leaveOrganisationRoute |  | apps/remix/app/components/dialogs/organisation-leave-dialog.tsx:41 |
| @documenso/trpc | POST | /api/trpc/organisation.member.delete | packages/trpc/server/organisation-router/delete-organisation-member.ts::deleteOrganisationMemberRoute |  | apps/remix/app/components/dialogs/organisation-member-delete-dialog.tsx:42 |
| @documenso/trpc | GET | /api/trpc/organisation.member.find | packages/trpc/server/organisation-router/find-organisation-members.ts::findOrganisationMembersRoute |  | apps/remix/app/components/dialogs/team-member-create-dialog.tsx:93, apps/remix/app/components/general/default-recipients-multiselect-combobox.tsx:28, apps/remix/app/components/tables/organisation-members-table.tsx:41, apps/remix/app/components/general/organisation-members-multiselect-combobox.tsx:68 |
| @documenso/trpc | POST | /api/trpc/organisation.member.invite.accept | packages/trpc/server/organisation-router/accept-organisation-member-invite.ts::acceptOrganisationMemberInviteRoute |  | apps/remix/app/components/general/organisations/organisation-invitations.tsx:125, apps/remix/app/routes/_unauthenticated+/organisation.invite.$token.tsx:168 |
| @documenso/trpc | POST | /api/trpc/organisation.member.invite.createMany | packages/trpc/server/organisation-router/create-organisation-member-invites.ts::createOrganisationMemberInvitesRoute |  | apps/remix/app/components/dialogs/organisation-member-invite-dialog.tsx:119 |
| @documenso/trpc | POST | /api/trpc/organisation.member.invite.decline | packages/trpc/server/organisation-router/decline-organisation-member-invite.ts::declineOrganisationMemberInviteRoute |  | apps/remix/app/components/general/organisations/organisation-invitations.tsx:165, apps/remix/app/routes/_unauthenticated+/organisation.invite.$token.tsx:186 |
| @documenso/trpc | POST | /api/trpc/organisation.member.invite.deleteMany | packages/trpc/server/organisation-router/delete-organisation-member-invites.ts::deleteOrganisationMemberInvitesRoute |  | apps/remix/app/components/tables/organisation-member-invites-table.tsx:68 |
| @documenso/trpc | GET | /api/trpc/organisation.member.invite.find | packages/trpc/server/organisation-router/find-organisation-member-invites.ts::findOrganisationMemberInvitesRoute |  | apps/remix/app/components/tables/organisation-member-invites-table.tsx:39 |
| @documenso/trpc | GET | /api/trpc/organisation.member.invite.getMany | packages/trpc/server/organisation-router/get-organisation-member-invites.ts::getOrganisationMemberInvitesRoute |  | apps/remix/app/components/general/organisations/organisation-invitations.tsx:25 |
| @documenso/trpc | POST | /api/trpc/organisation.member.invite.resend | packages/trpc/server/organisation-router/resend-organisation-member-invite.ts::resendOrganisationMemberInviteRoute |  | apps/remix/app/components/tables/organisation-member-invites-table.tsx:52 |
| @documenso/trpc | POST | /api/trpc/organisation.member.update | packages/trpc/server/organisation-router/update-organisation-members.ts::updateOrganisationMemberRoute |  | apps/remix/app/components/dialogs/organisation-member-update-dialog.tsx:64 |
| @documenso/trpc | POST | /api/trpc/organisation.settings.update | packages/trpc/server/organisation-router/update-organisation-settings.ts::updateOrganisationSettingsRoute |  | apps/remix/app/components/dialogs/ai-features-enable-dialog.tsx:33, apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.branding.tsx:45, apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.certificates.tsx:23, apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.document.tsx:30, apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.email.tsx:26, apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.reminders.tsx:23 |
| @documenso/trpc | POST | /api/trpc/organisation.settings.updateBrandingLogo | packages/trpc/server/organisation-router/update-organisation-branding-logo.ts::updateOrganisationBrandingLogoRoute |  | apps/remix/app/routes/_authenticated+/o.$orgUrl.settings.branding.tsx:47 |
| @documenso/trpc | POST | /api/trpc/organisation.update | packages/trpc/server/organisation-router/update-organisation.ts::updateOrganisationRoute |  | apps/remix/app/components/forms/organisation-update-form.tsx:44 |
| @documenso/trpc | POST | /api/trpc/profile.deleteAccount | packages/trpc/server/profile-router/router.ts::deleteAccount |  | apps/remix/app/components/dialogs/account-delete-dialog.tsx:37 |
| @documenso/trpc | GET | /api/trpc/profile.findUserSecurityAuditLogs | packages/trpc/server/profile-router/router.ts::findUserSecurityAuditLogs |  | apps/remix/app/components/tables/settings-security-activity-table.tsx:33 |
| @documenso/trpc | POST | /api/trpc/profile.setProfileImage | packages/trpc/server/profile-router/router.ts::setProfileImage |  | apps/remix/app/components/forms/avatar-image.tsx:47 |
| @documenso/trpc | POST | /api/trpc/profile.submitSupportTicket | packages/trpc/server/profile-router/router.ts::submitSupportTicket |  | apps/remix/app/components/forms/support-ticket-form.tsx:30 |
| @documenso/trpc | POST | /api/trpc/profile.updateProfile | packages/trpc/server/profile-router/router.ts::updateProfile |  | apps/remix/app/components/forms/profile.tsx:49 |
| @documenso/trpc | POST | /api/trpc/recipient.completeDocumentWithToken | packages/trpc/server/recipient-router/router.ts::completeDocumentWithToken |  | apps/remix/app/components/embed/embed-document-signing-page-v1.tsx:125, apps/remix/app/components/embed/multisign/multi-sign-document-signing-view.tsx:82, apps/remix/app/components/general/document-signing/document-signing-page-view-v1.tsx:99, apps/remix/app/components/general/envelope-signing/envelope-signing-complete-dialog.tsx:54 |
| @documenso/trpc | POST | /api/trpc/recipient.rejectDocumentWithToken | packages/trpc/server/recipient-router/router.ts::rejectDocumentWithToken |  | apps/remix/app/components/general/document-signing/document-signing-reject-dialog.tsx:50 |
| @documenso/trpc | POST | /api/trpc/recipient.setDocumentRecipients | packages/trpc/server/recipient-router/router.ts::setDocumentRecipients |  | apps/remix/app/components/general/document/document-edit-form.tsx:93 |
| @documenso/trpc | POST | /api/trpc/recipient.setTemplateRecipients | packages/trpc/server/recipient-router/router.ts::setTemplateRecipients |  | apps/remix/app/components/general/template/template-edit-form.tsx:109 |
| @documenso/trpc | GET | /api/trpc/recipient.suggestions.find | packages/trpc/server/recipient-router/find-recipient-suggestions.ts::findRecipientSuggestionsRoute |  | apps/remix/app/components/general/envelope-editor/recipient-step-list.tsx:59, packages/ui/primitives/document-flow/add-signers.tsx:108 |
| @documenso/trpc | GET | /api/trpc/team.analytics.getDocumentsOverTime | packages/trpc/server/team-router/get-team-analytics-documents-over-time.ts::getTeamAnalyticsDocumentsOverTimeRoute |  | apps/remix/app/routes/_authenticated+/t.$teamUrl+/analytics._index.tsx:75 |
| @documenso/trpc | GET | /api/trpc/team.analytics.getMemberActivity | packages/trpc/server/team-router/get-team-analytics-member-activity.ts::getTeamAnalyticsMemberActivityRoute |  | apps/remix/app/routes/_authenticated+/t.$teamUrl+/analytics._index.tsx:78 |
| @documenso/trpc | GET | /api/trpc/team.analytics.getOverview | packages/trpc/server/team-router/get-team-analytics-overview.ts::getTeamAnalyticsOverviewRoute |  | apps/remix/app/routes/_authenticated+/t.$teamUrl+/analytics._index.tsx:74 |
| @documenso/trpc | GET | /api/trpc/team.analytics.getStatusBreakdown | packages/trpc/server/team-router/get-team-analytics-status-breakdown.ts::getTeamAnalyticsStatusBreakdownRoute |  | apps/remix/app/routes/_authenticated+/t.$teamUrl+/analytics._index.tsx:76 |
| @documenso/trpc | GET | /api/trpc/team.analytics.getTemplateUsage | packages/trpc/server/team-router/get-team-analytics-template-usage.ts::getTeamAnalyticsTemplateUsageRoute |  | apps/remix/app/routes/_authenticated+/t.$teamUrl+/analytics._index.tsx:77 |
| @documenso/trpc | POST | /api/trpc/team.create | packages/trpc/server/team-router/create-team.ts::createTeamRoute |  | apps/remix/app/components/dialogs/team-create-dialog.tsx:73 |
| @documenso/trpc | POST | /api/trpc/team.delete | packages/trpc/server/team-router/delete-team.ts::deleteTeamRoute |  | apps/remix/app/components/dialogs/team-delete-dialog.tsx:65 |
| @documenso/trpc | POST | /api/trpc/team.email.delete | packages/trpc/server/team-router/router.ts:102 |  | apps/remix/app/components/dialogs/team-email-delete-dialog.tsx:45, apps/remix/app/components/general/teams/team-email-usage.tsx:30 |
| @documenso/trpc | GET | /api/trpc/team.email.get | packages/trpc/server/team-router/router.ts:72 |  | apps/remix/app/routes/_authenticated+/settings+/profile.tsx:24 |
| @documenso/trpc | POST | /api/trpc/team.email.update | packages/trpc/server/team-router/router.ts:90 |  | apps/remix/app/components/dialogs/team-email-update-dialog.tsx:52 |
| @documenso/trpc | POST | /api/trpc/team.email.verification.complete | packages/trpc/server/team-router/complete-team-email-verification.ts::completeTeamEmailVerificationRoute |  | apps/remix/app/routes/_unauthenticated+/team.verify.email.$token.tsx:123 |
| @documenso/trpc | POST | /api/trpc/team.email.verification.delete | packages/trpc/server/team-router/router.ts:155 |  | apps/remix/app/components/dialogs/team-email-delete-dialog.tsx:64 |
| @documenso/trpc | POST | /api/trpc/team.email.verification.resend | packages/trpc/server/team-router/router.ts:139 |  | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.general.tsx:94 |
| @documenso/trpc | POST | /api/trpc/team.email.verification.send | packages/trpc/server/team-router/router.ts:118 |  | apps/remix/app/components/dialogs/team-email-add-dialog.tsx:53 |
| @documenso/trpc | GET | /api/trpc/team.find | packages/trpc/server/team-router/find-teams.ts::findTeamsRoute |  | apps/remix/app/components/tables/organisation-teams-table.tsx:31 |
| @documenso/trpc | GET | /api/trpc/team.get | packages/trpc/server/team-router/get-team.ts::getTeamRoute |  | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.branding.tsx:36, apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.certificates.tsx:19, apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.document.tsx:20, apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.email.tsx:16, apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.reminders.tsx:19 |
| @documenso/trpc | POST | /api/trpc/team.group.createMany | packages/trpc/server/team-router/create-team-groups.ts::createTeamGroupsRoute |  | apps/remix/app/components/dialogs/team-group-create-dialog.tsx:71, apps/remix/app/components/dialogs/team-inherit-member-enable-dialog.tsx:27 |
| @documenso/trpc | POST | /api/trpc/team.group.delete | packages/trpc/server/team-router/delete-team-group.ts::deleteTeamGroupRoute |  | apps/remix/app/components/dialogs/team-group-delete-dialog.tsx:43, apps/remix/app/components/dialogs/team-inherit-member-disable-dialog.tsx:29 |
| @documenso/trpc | GET | /api/trpc/team.group.find | packages/trpc/server/team-router/find-team-groups.ts::findTeamGroupsRoute |  | apps/remix/app/components/tables/team-groups-table.tsx:39, apps/remix/app/components/tables/team-members-table.tsx:47, apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.groups.tsx:24 |
| @documenso/trpc | POST | /api/trpc/team.group.update | packages/trpc/server/team-router/update-team-group.ts::updateTeamGroupRoute |  | apps/remix/app/components/dialogs/team-group-update-dialog.tsx:65 |
| @documenso/trpc | POST | /api/trpc/team.member.createMany | packages/trpc/server/team-router/create-team-members.ts::createTeamMembersRoute |  | apps/remix/app/components/dialogs/team-member-create-dialog.tsx:89 |
| @documenso/trpc | POST | /api/trpc/team.member.delete | packages/trpc/server/team-router/delete-team-member.ts::deleteTeamMemberRoute |  | apps/remix/app/components/dialogs/team-member-delete-dialog.tsx:55 |
| @documenso/trpc | GET | /api/trpc/team.member.find | packages/trpc/server/team-router/find-team-members.ts::findTeamMembersRoute |  | apps/remix/app/components/general/default-recipients-multiselect-combobox.tsx:40, apps/remix/app/components/tables/team-members-table.tsx:54 |
| @documenso/trpc | GET | /api/trpc/team.member.getMany | packages/trpc/server/team-router/get-team-members.ts::getTeamMembersRoute |  | apps/remix/app/components/tables/documents-table-sender-filter.tsx:31, apps/remix/app/components/tables/templates-table-owner-filter.tsx:31 |
| @documenso/trpc | POST | /api/trpc/team.member.update | packages/trpc/server/team-router/update-team-member.ts::updateTeamMemberRoute |  | apps/remix/app/components/dialogs/team-member-update-dialog.tsx:64 |
| @documenso/trpc | POST | /api/trpc/team.settings.update | packages/trpc/server/team-router/update-team-settings.ts::updateTeamSettingsRoute |  | apps/remix/app/components/dialogs/ai-features-enable-dialog.tsx:31, apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.branding.tsx:40, apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.certificates.tsx:23, apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.document.tsx:24, apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.email.tsx:20, apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.reminders.tsx:23 |
| @documenso/trpc | POST | /api/trpc/team.settings.updateBrandingLogo | packages/trpc/server/team-router/update-team-branding-logo.ts::updateTeamBrandingLogoRoute |  | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.branding.tsx:41 |
| @documenso/trpc | POST | /api/trpc/team.update | packages/trpc/server/team-router/update-team.ts::updateTeamRoute |  | apps/remix/app/components/forms/team-update-form.tsx:44, apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.public-profile.tsx:72 |
| @documenso/trpc | POST | /api/trpc/template.createDocumentFromDirectTemplate | packages/trpc/server/template-router/router.ts::createDocumentFromDirectTemplate |  | apps/remix/app/components/embed/embed-direct-template-client-page.tsx:113, apps/remix/app/components/general/direct-template/direct-template-page.tsx:69, apps/remix/app/components/general/envelope-signing/envelope-signing-complete-dialog.tsx:57 |
| @documenso/trpc | POST | /api/trpc/template.createTemplate | packages/trpc/server/template-router/router.ts::createTemplate |  | apps/remix/app/components/general/document/document-upload-button-legacy.tsx:51 |
| @documenso/trpc | POST | /api/trpc/template.createTemplateDirectLink | packages/trpc/server/template-router/router.ts::createTemplateDirectLink |  | apps/remix/app/components/dialogs/template-direct-link-dialog.tsx:85 |
| @documenso/trpc | POST | /api/trpc/template.deleteTemplateDirectLink | packages/trpc/server/template-router/router.ts::deleteTemplateDirectLink |  | apps/remix/app/components/dialogs/template-direct-link-dialog.tsx:131 |
| @documenso/trpc | GET | /api/trpc/template.findOrganisationTemplates | packages/trpc/server/template-router/router.ts::findOrganisationTemplates |  | apps/remix/app/routes/_authenticated+/t.$teamUrl+/templates._index.tsx:94 |
| @documenso/trpc | GET | /api/trpc/template.findTemplates | packages/trpc/server/template-router/router.ts::findTemplates |  | apps/remix/app/components/tables/settings-public-profile-templates-table.tsx:38, apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.public-profile.tsx:67 |
| @documenso/trpc | GET | /api/trpc/template.findTemplatesInternal | packages/trpc/server/template-router/find-templates-internal.ts::findTemplatesInternalRoute |  | apps/remix/app/routes/_authenticated+/t.$teamUrl+/templates._index.tsx:80 |
| @documenso/trpc | GET | /api/trpc/template.getOrganisationTemplateById | packages/trpc/server/template-router/router.ts::getOrganisationTemplateById |  | apps/remix/app/routes/_authenticated+/t.$teamUrl+/templates.$id._index.tsx:48 |
| @documenso/trpc | GET | /api/trpc/template.getTemplateById | packages/trpc/server/template-router/router.ts::getTemplateById |  | apps/remix/app/components/general/template/template-edit-form.tsx:53 |
| @documenso/trpc | GET | /api/trpc/template.search | packages/trpc/server/template-router/search-template.ts::searchTemplateRoute |  | apps/remix/app/components/general/app-command-menu.tsx:127 |
| @documenso/trpc | POST | /api/trpc/template.toggleTemplateDirectLink | packages/trpc/server/template-router/router.ts::toggleTemplateDirectLink |  | apps/remix/app/components/dialogs/template-direct-link-dialog.tsx:106 |
| @documenso/trpc | POST | /api/trpc/template.updateTemplate | packages/trpc/server/template-router/router.ts::updateTemplate |  | apps/remix/app/components/dialogs/public-profile-template-manage-dialog.tsx:103, apps/remix/app/components/general/legacy-field-warning-popover.tsx:27, apps/remix/app/components/general/template/template-edit-form.tsx:85 |
| @documenso/trpc | POST | /api/trpc/template.uploadBulkSend | packages/trpc/server/template-router/router.ts::uploadBulkSend |  | apps/remix/app/components/dialogs/template-bulk-send-dialog.tsx:62 |
| @documenso/trpc | GET | /api/trpc/webhook.calls.find | packages/trpc/server/webhook-router/find-webhook-calls.ts::findWebhookCallsRoute |  | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.webhooks.$id._index.tsx:76 |
| @documenso/trpc | POST | /api/trpc/webhook.calls.resend | packages/trpc/server/webhook-router/resend-webhook-call.ts::resendWebhookCallRoute |  | apps/remix/app/components/general/webhook-logs-sheet.tsx:25 |
| @documenso/trpc | POST | /api/trpc/webhook.createWebhook | packages/trpc/server/webhook-router/router.ts::createWebhook |  | apps/remix/app/components/dialogs/webhook-create-dialog.tsx:65 |
| @documenso/trpc | POST | /api/trpc/webhook.deleteWebhook | packages/trpc/server/webhook-router/router.ts::deleteWebhook |  | apps/remix/app/components/dialogs/webhook-delete-dialog.tsx:50 |
| @documenso/trpc | POST | /api/trpc/webhook.editWebhook | packages/trpc/server/webhook-router/router.ts::editWebhook |  | apps/remix/app/components/dialogs/webhook-edit-dialog.tsx:52 |
| @documenso/trpc | GET | /api/trpc/webhook.getTeamWebhooks | packages/trpc/server/webhook-router/router.ts::getTeamWebhooks |  | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.webhooks._index.tsx:37 |
| @documenso/trpc | GET | /api/trpc/webhook.getWebhookById | packages/trpc/server/webhook-router/router.ts::getWebhookById |  | apps/remix/app/routes/_authenticated+/t.$teamUrl+/settings.webhooks.$id._index.tsx:65 |
| @documenso/trpc | POST | /api/trpc/webhook.testWebhook | packages/trpc/server/webhook-router/router.ts::testWebhook |  | apps/remix/app/components/dialogs/webhook-test-dialog.tsx:41 |

## 11. Calls to external services

| method | path | to | what | caller | through |
| --- | --- | --- | --- | --- | --- |
| POST | /turnstile/v0/siteverify | Cloudflare Turnstile | captcha answer of a sign-in or sign-up | packages/lib/server-only/captcha/verify-captcha.ts:59 |  |
| GET | /.well-known/openid-configuration | OpenID Connect provider | discovery document, also of Google and Microsoft | packages/auth/server/lib/utils/open-id.ts:19 |  |
| POST | the token endpoint of the provider | OpenID Connect provider | authorization code against tokens, also for Google and Microsoft | packages/auth/server/lib/utils/handle-oauth-callback-url.ts:256 |  |
|  |  | Stripe | checkout session | packages/ee/server-only/stripe/create-checkout-session.ts:11 |  |
|  |  | Stripe | new customer | packages/ee/server-only/stripe/create-customer.ts:9 |  |
|  |  | Stripe | customer | packages/ee/server-only/stripe/get-customer.ts:5 |  |
|  |  | Stripe | prices of the plans | packages/ee/server-only/stripe/get-internal-claim-plans.ts:26 |  |
|  |  | Stripe | invoices | packages/ee/server-only/stripe/get-invoices.ts:8 |  |
|  |  | Stripe | billing portal session | packages/ee/server-only/stripe/get-portal-session.ts:9 |  |
|  |  | Stripe | subscription | packages/ee/server-only/stripe/get-subscription.ts:34 |  |
|  |  | Stripe | price | packages/ee/server-only/stripe/is-price-seats-based.ts:5 |  |
|  |  | Stripe | subscriptions of a customer | packages/ee/server-only/stripe/sync-stripe-customer-subscription.ts:39 |  |
|  |  | Stripe | product | packages/ee/server-only/stripe/sync-stripe-customer-subscription.ts:270 |  |
|  |  | Stripe | changed customer | packages/ee/server-only/stripe/update-customer.ts:14 |  |
|  |  | Stripe | subscription | packages/ee/server-only/stripe/update-subscription-item-quantity.ts:24 |  |
|  |  | Stripe | quantity of seats | packages/ee/server-only/stripe/update-subscription-item-quantity.ts:49 |  |
|  |  | Stripe | end of a subscription | packages/lib/jobs/definitions/internal/cancel-organisation-subscription.handler.ts:21 |  |
|  |  | Stripe | changed customer | packages/trpc/server/organisation-router/update-organisation.ts:70 |  |
|  |  | AWS Simple Email Service | new e-mail identity | packages/ee/server-only/lib/create-email-domain.ts:49 |  |
|  |  | AWS Simple Email Service | state of an e-mail identity | packages/ee/server-only/lib/verify-email-domain.ts:23 |  |
|  |  | AWS Simple Email Service | removed e-mail identity | packages/ee/server-only/lib/delete-email-domain.ts:34 |  |
|  |  | AWS Simple Email Service | removed and created e-mail identity | packages/ee/server-only/lib/reregister-email-domain.ts:46 |  |
|  |  | AWS S3 | signed address for an upload | packages/lib/universal/upload/providers/s3-provider.ts:58 |  |
|  |  | AWS S3 | signed address for a download | packages/lib/universal/upload/providers/s3-provider.ts:97 |  |
|  |  | AWS S3 | stored object | packages/lib/universal/upload/providers/s3-provider.ts:109 |  |
|  |  | AWS S3 | deleted object | packages/lib/universal/upload/providers/s3-provider.ts:122 |  |
|  |  | AWS CloudFront | signed address of the distribution | packages/lib/universal/upload/providers/s3-provider.ts:78 |  |
| GET |  | AWS S3 | object at a signed address, also of CloudFront and Azure Blob Storage | packages/lib/universal/upload/get-file.server.ts:37 |  |
|  |  | Azure Blob Storage | stored blob | packages/lib/universal/upload/providers/azure-blob-provider.ts:89 |  |
|  |  | Azure Blob Storage | signed address | packages/lib/universal/upload/providers/azure-blob-provider.ts:38 |  |
|  |  | SMTP server | every e-mail of the default transport | packages/email/mailer.ts:93 |  |
|  |  | Resend | every e-mail of the resend transport | packages/email/mailer.ts:70 |  |
| POST | /tx/v1/send | MailChannels | every e-mail of the mailchannels transport | packages/email/transports/mailchannels.ts:72 |  |
|  |  | Cloud Secret Manager | signing certificate | packages/signing/transports/google-cloud.ts:34 |  |
|  |  | Cloud KMS | signature with the hardware key | packages/signing/transports/google-cloud.ts:72 |  |
|  |  | Timestamp authority | timestamp of a signature | packages/signing/helpers/tsa.ts:17 |  |
| POST | credentials/list | Trust service provider | credentials of the recipient | packages/ee/server-only/signing/csc/client/credentials.ts:32 | packages/ee/server-only/signing/csc/client/http.ts:125 |
| POST | credentials/info | Trust service provider | certificate of a credential | packages/ee/server-only/signing/csc/client/credentials.ts:88 | packages/ee/server-only/signing/csc/client/http.ts:125 |
| POST | signatures/signHash | Trust service provider | hashes to sign | packages/ee/server-only/signing/csc/client/signatures.ts:57 | packages/ee/server-only/signing/csc/client/http.ts:125 |
| POST | signatures/timestamp | Trust service provider | timestamp | packages/ee/server-only/signing/csc/client/signatures.ts:104 | packages/ee/server-only/signing/csc/client/http.ts:125 |
|  |  | Trust service provider | authorization code against tokens | packages/ee/server-only/signing/csc/client/oauth.ts:219 |  |
|  |  | Vertex AI | fields found in page images | packages/lib/server-only/ai/envelope/detect-fields/index.ts:274 |  |
|  |  | Vertex AI | recipients found in page images | packages/lib/server-only/ai/envelope/detect-recipients/index.ts:197 |  |
| POST |  | Gotenberg | DOCX against PDF | packages/lib/server-only/document-conversion/gotenberg.ts:82 |  |
|  |  | Browserless | certificate page to print | packages/lib/server-only/htmltopdf/get-certificate-pdf.ts:37 |  |
|  |  | Browserless | audit log page to print | packages/lib/server-only/htmltopdf/get-audit-logs-pdf.ts:37 |  |
|  |  | Plain | customer | packages/lib/server-only/user/submit-support-ticket.ts:62 |  |
|  |  | Plain | support thread | packages/lib/server-only/user/submit-support-ticket.ts:90 |  |
|  | /api/license | Documenso licence server | licence key | packages/lib/server-only/license/license-client.ts:159 |  |
| POST |  | Webhook receiver | event and document | packages/lib/server-only/webhooks/execute-webhook-call.ts:33 |  |
|  |  | PostHog | telemetry events of a self-hosted instance | packages/lib/server-only/telemetry/telemetry-client.ts:131 |  |
|  |  | PostHog | server-side product events | packages/lib/server-only/analytics/capture-server-event.ts:72 |  |
|  |  | PostHog | proxied browser events and scripts | apps/remix/app/routes/_redirects+/ingest.$.tsx:34 |  |
|  |  | PostHog | browser events, through the proxy | packages/lib/client-only/hooks/use-analytics.ts:28 |  |
|  |  | Plausible | page views of the documentation | apps/docs/src/app/layout.tsx:33 |  |
|  |  | X | prepared post in a new window | packages/ui/components/document/document-share-button.tsx:107 |  |
|  |  | Inngest | event that starts a job | packages/lib/jobs/client/inngest.ts:67 |  |
|  |  | Redis | queued job | packages/lib/jobs/client/bullmq.ts:149 |  |
| GET | /repos/documenso/documenso | GitHub | stars | apps/openpage-api/app/github/stars/route.ts:4 |  |
| GET | /repos/documenso/documenso | GitHub | forks | apps/openpage-api/app/github/forks/route.ts:4 |  |
| GET |  | GitHub | open issues | apps/openpage-api/app/github/issues/route.ts:4 |  |
| GET |  | GitHub | pull requests | apps/openpage-api/app/github/prs/route.ts:4 |  |
| GET | /api/stats | Stargrazer | history of forks | apps/openpage-api/app/community/total-forks/route.ts:5 |  |
| GET | /api/stats | Stargrazer | history of issues | apps/openpage-api/app/community/total-issues/route.ts:5 |  |
| GET | /api/stats | Stargrazer | history of pull requests | apps/openpage-api/app/community/total-prs/route.ts:5 |  |
| GET | /api/stats | Stargrazer | history of stars | apps/openpage-api/app/community/total-stars/route.ts:5 |  |
| GET | /api/stats/stripe | Stargrazer | history of customers | apps/openpage-api/app/growth/total-customers/route.ts:5 |  |

## 12. Stores

| store | kind | node_type | writes | reads | holds |
| --- | --- | --- | --- | --- | --- |
| postgresql/User | table | entità | packages/lib/server-only/user/create-user.ts:29, packages/auth/server/lib/utils/handle-oauth-callback-url.ts:180, packages/auth/server/lib/utils/handle-oauth-organisation-callback-url.ts:91, packages/lib/server-only/user/verify-email.ts:68, packages/lib/server-only/user/reset-password.ts:56, packages/lib/server-only/user/disable-user.ts:27, packages/lib/server-only/user/delete-user.ts:93, packages/lib/server-only/admin/update-user.ts:25, packages/lib/server-only/2fa/setup-2fa.ts:34, packages/lib/server-only/2fa/enable-2fa.ts:37, packages/prisma/seed/users.ts:40 | packages/auth/server/routes/email-password.ts:108, packages/lib/server-only/admin/get-users-stats.ts:6, apps/openpage-api/lib/growth/get-user-monthly-growth.ts:8 |  |
| postgresql/Session | table | entità | packages/auth/server/lib/session/session.ts:63, packages/auth/server/lib/session/session.ts:113, packages/auth/server/lib/session/session.ts:121, packages/auth/server/lib/session/session.ts:152 | packages/auth/server/lib/session/session.ts:82 |  |
| postgresql/Account | table | entità | packages/auth/server/lib/utils/handle-oauth-callback-url.ts:117, packages/auth/server/lib/utils/handle-oauth-callback-url.ts:188, packages/ee/server-only/lib/link-organisation-account.ts:101, packages/auth/server/lib/utils/delete-account-provider.ts:14, packages/lib/server-only/organisation/delete-organisation.ts:32 | packages/auth/server/lib/utils/handle-oauth-callback-url.ts:91, packages/auth/server/lib/utils/handle-oauth-organisation-callback-url.ts:51 |  |
| postgresql/Passkey | table | entità | packages/lib/server-only/auth/create-passkey.ts:89, packages/auth/server/routes/passkey.ts:127 | packages/auth/server/routes/passkey.ts:71 |  |
| postgresql/AnonymousVerificationToken | table | entità |  | packages/auth/server/routes/passkey.ts:55 |  |
| postgresql/VerificationToken | table | entità | packages/lib/server-only/user/send-confirmation-token.ts:37, packages/ee/server-only/lib/send-organisation-account-link-confirmation-email.ts:63, packages/lib/server-only/user/verify-email.ts:76, packages/lib/server-only/auth/create-passkey.ts:58, packages/lib/server-only/user/disable-user.ts:46 | packages/lib/server-only/user/verify-email.ts:13, packages/ee/server-only/lib/link-organisation-account.ts:27 |  |
| postgresql/PasswordResetToken | table | entità | packages/lib/server-only/user/forgot-password.ts:24, packages/lib/server-only/user/reset-password.ts:65, packages/lib/server-only/user/disable-user.ts:53 | packages/lib/server-only/user/reset-password.ts:21 |  |
| postgresql/AuthHandoff | table | entità | packages/auth/server/lib/handoff/create-auth-handoff.ts:44, packages/auth/server/lib/handoff/redeem-auth-handoff.ts:95, packages/lib/jobs/definitions/internal/cleanup-auth-handoffs.handler.ts:7 | packages/auth/server/lib/handoff/redeem-auth-handoff.ts:84 |  |
| postgresql/UserSecurityAuditLog | table | entità | packages/auth/server/lib/session/session.ts:67, packages/auth/server/routes/email-password.ts:123, packages/auth/server/routes/email-password.ts:147, packages/auth/server/routes/passkey.ts:115, packages/auth/server/lib/utils/handle-oauth-callback-url.ts:131, packages/lib/server-only/user/reset-password.ts:71, packages/lib/server-only/2fa/enable-2fa.ts:52, packages/lib/server-only/auth/create-passkey.ts:102, packages/ee/server-only/lib/link-organisation-account.ts:115 | packages/lib/server-only/user/find-user-security-audit-logs.ts |  |
| postgresql/Envelope | table | entità | packages/lib/server-only/envelope/create-envelope.ts:402, packages/lib/server-only/envelope/update-envelope.ts:321, packages/lib/server-only/envelope/duplicate-envelope.ts:150, packages/lib/server-only/document/send-document.ts:409, packages/lib/server-only/document/cancel-document.ts:78, packages/lib/server-only/document/delete-document.ts:185, packages/lib/server-only/template/create-document-from-template.ts:610, packages/lib/server-only/template/create-document-from-direct-template.ts:446, packages/lib/jobs/definitions/internal/seal-document.handler.ts:313, packages/ee/server-only/signing/csc/finalize-tsp-completion.ts:100, packages/lib/server-only/user/delete-user.ts:81, packages/trpc/server/organisation-router/leave-organisation.ts:53, packages/prisma/seed/initial-seed.ts:82 | packages/lib/server-only/document/find-documents.ts:151, packages/lib/server-only/document/send-document.ts:78, packages/lib/server-only/document/complete-document-with-token.ts:65, packages/lib/jobs/definitions/internal/seal-document.handler.ts:43, packages/lib/jobs/definitions/internal/seal-document-sweep.handler.ts:26, packages/trpc/server/document-router/find-inbox.ts:90, packages/lib/server-only/template/find-templates.ts:90, packages/ee/server-only/limits/server.ts:98, apps/remix/server/api/files/files.ts:89 |  |
| postgresql/EnvelopeItem | table | entità | packages/lib/server-only/document/send-document.ts:484, packages/lib/server-only/envelope/duplicate-envelope.ts:189, packages/lib/jobs/definitions/internal/seal-document.handler.ts:302 | apps/remix/server/api/files/files.ts:267, apps/remix/server/api/download/download.ts:78 |  |
| postgresql/EnvelopeContent | table | entità | packages/lib/server-only/envelope/create-envelope.ts:533, packages/lib/server-only/envelope-content/set-envelope-contents.ts:163, packages/lib/server-only/envelope-content/set-envelope-contents.ts:212, packages/lib/server-only/envelope-content/set-envelope-contents.ts:247, packages/lib/server-only/envelope/duplicate-envelope.ts:291, packages/lib/server-only/template/create-document-from-direct-template.ts:506 | packages/lib/jobs/definitions/internal/seal-document.handler.ts:43 |  |
| postgresql/EnvelopeAttachment | table | entità | packages/lib/server-only/template/create-document-from-direct-template.ts:838 | packages/lib/server-only/template/create-document-from-direct-template.ts:831 |  |
| postgresql/DocumentMeta | table | entità | packages/lib/server-only/envelope/create-envelope.ts:384, packages/lib/server-only/document/send-document.ts:156, packages/prisma/seed/initial-seed.ts:78 | packages/lib/server-only/field/sign-field-with-token.ts:186 |  |
| postgresql/DocumentData | table | entità | packages/lib/server-only/document-data/create-document-data.ts:17, packages/ee/server-only/signing/csc/execute-tsp-sign.ts:375, packages/ee/server-only/signing/csc/finalize-tsp-completion.ts:94, packages/prisma/seed/initial-seed.ts:34 | packages/lib/server-only/envelope/create-envelope.ts:244, packages/ee/server-only/signing/csc/execute-tsp-sign.ts:211 |  |
| postgresql/DataContent | table | entità |  | packages/lib/server-only/data-content/load-content-images.ts:20 |  |
| postgresql/Recipient | table | entità | packages/lib/server-only/envelope/create-envelope.ts:491, packages/lib/server-only/recipient/set-document-recipients.ts:166, packages/lib/server-only/document/send-document.ts:392, packages/lib/server-only/document/viewed-document.ts:56, packages/lib/server-only/document/complete-document-with-token.ts:325, packages/lib/server-only/document/reject-document-with-token.ts:67, packages/lib/jobs/definitions/emails/send-signing-email.handler.ts:250, packages/lib/jobs/definitions/internal/seal-document.handler.ts:86, packages/lib/jobs/definitions/internal/process-recipient-expired.handler.ts:19, packages/lib/jobs/definitions/internal/process-signing-reminder.handler.ts:41, packages/lib/server-only/template/create-document-from-direct-template.ts:546, packages/lib/server-only/template/create-template-direct-link.ts:66, packages/ee/server-only/signing/csc/execute-tsp-sign.ts:381 | packages/lib/server-only/field/sign-field-with-token.ts:62, packages/lib/jobs/definitions/internal/expire-recipients-sweep.handler.ts:11, packages/lib/jobs/definitions/internal/send-signing-reminders-sweep.handler.ts:11, apps/openpage-api/lib/growth/get-signer-conversion.ts:8, packages/trpc/server/envelope-router/sign-envelope-field.ts:31 |  |
| postgresql/Field | table | entità | packages/lib/server-only/field/set-fields-for-document.ts:200, packages/lib/server-only/field/sign-field-with-token.ts:241, packages/trpc/server/envelope-router/sign-envelope-field.ts:202, packages/lib/server-only/document/send-document.ts:359, packages/lib/server-only/document/complete-document-with-token.ts:264, packages/lib/server-only/envelope/create-envelope.ts:627 | packages/lib/server-only/field/sign-field-with-token.ts:68, packages/trpc/server/envelope-router/sign-envelope-field.ts:41, packages/lib/server-only/document/complete-document-with-token.ts:214 |  |
| postgresql/Signature | table | entità | packages/lib/server-only/field/sign-field-with-token.ts:252, packages/trpc/server/envelope-router/sign-envelope-field.ts:216, packages/trpc/server/envelope-router/sign-envelope-field.ts:143 | packages/lib/jobs/definitions/internal/seal-document.handler.ts:43 |  |
| postgresql/DocumentAuditLog | table | entità | packages/lib/server-only/envelope/create-envelope.ts:673, packages/lib/server-only/envelope/update-envelope.ts:349, packages/lib/server-only/document/send-document.ts:371, packages/lib/server-only/document/viewed-document.ts:31, packages/lib/server-only/document/complete-document-with-token.ts:387, packages/lib/server-only/document/reject-document-with-token.ts:77, packages/lib/server-only/document/delete-document.ts:174, packages/lib/server-only/document/resend-document.ts:322, packages/lib/server-only/field/sign-field-with-token.ts:274, packages/lib/jobs/definitions/internal/seal-document.handler.ts:323, packages/lib/jobs/definitions/emails/send-signing-email.handler.ts:269, packages/lib/server-only/2fa/email/send-2fa-token-email.ts:122, packages/ee/server-only/signing/csc/hono/oauth-callback.ts:292 | packages/lib/server-only/pdf/generate-audit-log-pdf.ts |  |
| postgresql/CscSession | table | entità | packages/ee/server-only/signing/csc/sign-session.ts:52, packages/ee/server-only/signing/csc/sign-session.ts:89 | packages/ee/server-only/signing/csc/sign-session.ts:117 |  |
| postgresql/CscCredential | table | entità | packages/ee/server-only/signing/csc/credential.ts:82, packages/ee/server-only/signing/csc/credential.ts:138 | packages/ee/server-only/signing/csc/credential.ts:120 |  |
| postgresql/DocumentShareLink | table | entità | packages/lib/server-only/share/create-or-get-share-link.ts:93 | packages/lib/server-only/document/get-recipient-or-sender-by-share-link-slug.ts:8 |  |
| postgresql/TemplateDirectLink | table | entità | packages/lib/server-only/template/create-template-direct-link.ts:87 | packages/lib/server-only/template/get-template-by-direct-link-token.ts:16, packages/lib/server-only/profile/get-public-profile-by-url.ts:33 |  |
| postgresql/Folder | table | entità | packages/lib/server-only/folder/create-folder.ts:48, packages/lib/server-only/folder/delete-folder.ts:44 | packages/lib/server-only/envelope/create-envelope.ts:201, packages/lib/server-only/envelope/update-envelope.ts:163 |  |
| postgresql/Organisation | table | entità | packages/lib/server-only/organisation/create-organisation.ts:80, packages/lib/server-only/organisation/delete-organisation.ts:39, packages/trpc/server/organisation-router/update-organisation-settings.ts:150, packages/trpc/server/enterprise-router/create-subscription.ts:63, packages/ee/server-only/stripe/sync-stripe-customer-subscription.ts:223 | packages/ee/server-only/limits/server.ts:18, packages/lib/server-only/email/get-email-context.ts:189, packages/ee/server-only/stripe/sync-stripe-customer-subscription.ts:55 |  |
| postgresql/OrganisationMember | table | entità | packages/lib/server-only/organisation/create-organisation.ts:121, packages/lib/server-only/organisation/accept-organisation-invitation.ts:142, packages/trpc/server/organisation-router/leave-organisation.ts:66 | packages/lib/jobs/definitions/internal/sync-organisation-seats.handler.ts:36, packages/lib/server-only/organisation/accept-organisation-invitation.ts:61 |  |
| postgresql/OrganisationGroupMember | table | entità | packages/trpc/server/team-router/create-team-members.ts:178 | packages/trpc/server/team-router/create-team-members.ts:150 |  |
| postgresql/OrganisationGlobalSettings | table | entità | packages/lib/server-only/organisation/create-organisation.ts:52 | packages/lib/server-only/email/get-email-context.ts:189 |  |
| postgresql/OrganisationAuthenticationPortal | table | entità | packages/lib/server-only/organisation/create-organisation.ts:68, packages/trpc/server/enterprise-router/update-organisation-authentication-portal.ts:93 |  |  |
| postgresql/OrganisationMemberInvite | table | entità | packages/lib/server-only/organisation/create-organisation-member-invites.ts:112, packages/lib/server-only/organisation/accept-organisation-invitation.ts:108 | packages/lib/server-only/organisation/accept-organisation-invitation.ts:20 |  |
| postgresql/OrganisationMonthlyStat | table | entità | packages/lib/server-only/rate-limit/check-monthly-quota.ts:34, packages/trpc/server/envelope-router/envelope-recipients/report-recipient.ts:68 | packages/lib/server-only/rate-limit/check-monthly-quota.ts:34 |  |
| postgresql/Team | table | entità | packages/lib/server-only/team/create-team.ts:135, packages/lib/server-only/team/update-team.ts:41, packages/lib/server-only/team/update-team-public-profile.ts:16 | packages/lib/server-only/envelope/create-envelope.ts:171, packages/lib/server-only/profile/get-public-profile-by-url.ts:33, packages/lib/server-only/email/get-email-context.ts:244 |  |
| postgresql/TeamGlobalSettings | table | entità | packages/lib/server-only/team/create-team.ts:127 |  |  |
| postgresql/TeamEmail | table | entità | packages/trpc/server/team-router/complete-team-email-verification.ts:79 | packages/trpc/server/team-router/complete-team-email-verification.ts:48, packages/lib/server-only/team/create-team-email-verification.ts:55 |  |
| postgresql/TeamEmailVerification | table | entità | packages/lib/server-only/team/create-team-email-verification.ts:67, packages/trpc/server/team-router/complete-team-email-verification.ts:60, packages/trpc/server/team-router/complete-team-email-verification.ts:70 | packages/trpc/server/team-router/complete-team-email-verification.ts:19 |  |
| postgresql/Subscription | table | entità | packages/ee/server-only/stripe/sync-stripe-customer-subscription.ts:102, packages/ee/server-only/stripe/sync-stripe-customer-subscription.ts:125, packages/ee/server-only/stripe/sync-stripe-customer-subscription.ts:187 | packages/ee/server-only/limits/server.ts:18 |  |
| postgresql/SubscriptionClaim | table | entità | packages/trpc/server/admin-router/update-subscription-claim.ts:32 | packages/ee/server-only/stripe/sync-stripe-customer-subscription.ts:287, packages/lib/jobs/definitions/internal/backport-subscription-claims.handler.ts:10 |  |
| postgresql/OrganisationClaim | table | entità | packages/lib/server-only/organisation/create-organisation.ts:60, packages/ee/server-only/stripe/sync-stripe-customer-subscription.ts:211, packages/trpc/server/admin-router/update-subscription-claim.ts:40, packages/lib/jobs/definitions/internal/backport-subscription-claims.handler.ts:23 | packages/lib/server-only/rate-limit/assert-organisation-rates-and-limits.ts:50 |  |
| postgresql/ApiToken | table | entità | packages/lib/server-only/public-api/create-api-token.ts:45, packages/lib/server-only/public-api/get-api-token-by-token.ts:105, packages/lib/server-only/user/disable-user.ts:32 | packages/lib/server-only/public-api/get-api-token-by-token.ts:24, packages/lib/server-only/embedding-presign/verify-embedding-presign-token.ts:55 |  |
| postgresql/Webhook | table | entità | packages/lib/server-only/webhooks/create-webhook.ts:39, packages/lib/server-only/webhooks/zapier/subscribe.ts:45, packages/lib/server-only/webhooks/zapier/unsubscribe.ts:28, packages/lib/server-only/user/disable-user.ts:39 | packages/lib/server-only/webhooks/get-all-webhooks-by-event-trigger.ts:13, packages/lib/jobs/definitions/internal/execute-webhook.handler.ts:12 |  |
| postgresql/WebhookCall | table | entità | packages/lib/jobs/definitions/internal/execute-webhook.handler.ts:29 | packages/trpc/server/webhook-router/find-webhook-calls.ts:82, packages/trpc/server/webhook-router/resend-webhook-call.ts:22 |  |
| postgresql/EmailDomain | table | entità | packages/ee/server-only/lib/create-email-domain.ts:125, packages/ee/server-only/lib/verify-email-domain.ts:31, packages/ee/server-only/lib/reregister-email-domain.ts:81, packages/ee/server-only/lib/delete-email-domain.ts:47 | packages/lib/jobs/definitions/internal/sync-email-domains.handler.ts:13, packages/ee/server-only/lib/verify-email-domain.ts:9 |  |
| postgresql/OrganisationEmail | table | entità |  | packages/lib/server-only/envelope/create-envelope.ts:339, packages/lib/server-only/envelope/update-envelope.ts:145 |  |
| postgresql/EmailTransport | table | entità | packages/trpc/server/admin-router/email-transport/create-email-transport.ts:17 | packages/lib/server-only/email/resolve-email-transport.ts:19 |  |
| postgresql/SiteSettings | table | entità | packages/lib/server-only/site-settings/upsert-site-setting.ts:10 | packages/lib/server-only/site-settings/get-site-setting.ts:14, packages/lib/server-only/site-settings/get-site-settings.ts:6, packages/lib/server-only/site-settings/get-email-blocklist-domains.ts:14 |  |
| postgresql/BackgroundJob | table | entità | packages/lib/jobs/client/local.ts:134, packages/lib/jobs/client/local.ts:200, packages/lib/jobs/client/local.ts:278, packages/lib/jobs/client/local.ts:303, packages/lib/jobs/client/bullmq.ts:139 |  |  |
| postgresql/BackgroundJobTask | table | entità |  | packages/lib/jobs/client/local.ts:396 |  |
| postgresql/RateLimit | table | entità | packages/lib/server-only/rate-limit/rate-limit.ts:84, packages/lib/server-only/rate-limit/rate-limit.ts:130, packages/lib/jobs/definitions/internal/cleanup-rate-limits.handler.ts:18 | packages/lib/server-only/rate-limit/rate-limit.ts:84 |  |
| postgresql/AvatarImage | table | entità | packages/lib/server-only/profile/set-avatar-image.ts:87, packages/lib/server-only/profile/set-avatar-image.ts:99 | packages/lib/server-only/profile/get-avatar-image.ts:10 |  |
| postgresql/EmbedSignature | table | entità | packages/lib/server-only/embedding/upsert-embed-signature.ts:52 | packages/lib/server-only/embedding/upsert-embed-signature.ts:29 |  |
| object storage/documents | objects on S3 or Azure Blob Storage | entità | packages/lib/universal/upload/providers/s3-provider.ts:109, packages/lib/universal/upload/providers/azure-blob-provider.ts:89 | packages/lib/universal/upload/get-file.server.ts:37 | PDF files when the upload transport is s3 or azure-blob |
| redis/documenso-jobs | BullMQ queue | coda | packages/lib/jobs/client/bullmq.ts:107, packages/lib/jobs/client/bullmq.ts:149 | packages/lib/jobs/client/bullmq.ts:60 |  |
| file/signing certificate | PKCS#12 file | filesystem |  | packages/signing/transports/local.ts:15, packages/signing/transports/local.ts:19 |  |
| file/licence cache | JSON file in the working folder | filesystem | packages/lib/server-only/license/license-client.ts:180 | packages/lib/server-only/license/license-client.ts:190 |  |
| file/telemetry node id | file in the temporary folder | filesystem | packages/lib/server-only/telemetry/telemetry-client.ts:186 | packages/lib/server-only/telemetry/telemetry-client.ts:173 |  |
| file/log | log file | filesystem | packages/lib/utils/logger.ts:20 |  |  |
| cookies/preferred team | cookie | altro | apps/remix/server/middleware.ts::appMiddleware | apps/remix/app/routes/_index.tsx::loader |  |
| cookies/language | cookie | altro | apps/remix/app/routes/api+/locale.tsx:16 | apps/remix/app/root.tsx::loader |  |
| cookies/session | signed cookie | altro | packages/auth/server/lib/utils/authorizer.ts:29 | packages/auth/server/lib/utils/get-session.ts |  |

## 13. Configuration

| kind | declared_in | what | key | reads |
| --- | --- | --- | --- | --- |
| environment, secret | .env.example:46 |  | NEXT_PRIVATE_DATABASE_URL | packages/prisma/schema.prisma:23, packages/prisma/helper.ts:4 |
| environment, secret | .env.example:48 |  | NEXT_PRIVATE_DIRECT_DATABASE_URL | packages/prisma/schema.prisma:24 |
| environment, secret | .env.example:5 |  | NEXTAUTH_SECRET | packages/auth/server/lib/session/session-cookies.ts:42 |
| environment, secret | .env.example:10 |  | NEXT_PRIVATE_ENCRYPTION_KEY | packages/lib/constants/crypto.ts:3 |
| environment, secret | .env.example:12 |  | NEXT_PRIVATE_ENCRYPTION_SECONDARY_KEY | packages/lib/constants/crypto.ts:5 |
| environment | .env.example:35 |  | NEXT_PUBLIC_WEBAPP_URL | packages/lib/constants/app.ts:7 |
| environment, one of local, inngest, bullmq | .env.example:159 |  | NEXT_PRIVATE_JOBS_PROVIDER | packages/lib/jobs/client/client.ts:14 |
| environment, one of smtp-auth, smtp-api, resend, mailchannels | .env.example:109 |  | NEXT_PRIVATE_SMTP_TRANSPORT | packages/email/mailer.ts:54 |
| environment, one of database, s3, azure-blob | .env.example:92 |  | NEXT_PUBLIC_UPLOAD_TRANSPORT | packages/lib/universal/upload/put-file.server.ts:91, packages/lib/universal/upload/providers/index.ts:16 |
| environment, one of local, gcloud-hsm, csc | .env.example:52 |  | NEXT_PRIVATE_SIGNING_TRANSPORT | packages/lib/constants/app.ts:105 |
| environment | .env.example:172 |  | NEXT_PUBLIC_FEATURE_BILLING_ENABLED | packages/lib/constants/app.ts:62 |
| environment | .env.example, turbo.json:39 | listed one by one in commands.json | every other variable | packages/lib/utils/env.ts::env |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | also_in | in_daodan | needs | env | before | targets | runner | scope | surface | port | port_in | note | shell | whole_system | ports | interactive | from_docs | configured_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | @documenso/root |  |  | . | cp, .env.example, .env | ci | dichiarato | .github/workflows/ci.yml:28 | cp .env.example .env | Makes the environment file from the template. | .github/workflows/e2e-tests.yml:21, .github/workflows/e2e-tests.yml:64, .github/workflows/codeql-analysis.yml:30 | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @documenso/root |  |  | . | cp, .env.example, .env | project | dichiarato | .devcontainer/on-create.sh:7 | cp .env.example .env | Makes the environment file in the development container. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @documenso/root |  |  | . | corepack, enable, npm | ci | dichiarato | .github/actions/node-install/action.yml:17 | corepack enable npm | Turns on the npm version of the packageManager field. |  | not measured | `{"tools": [{"name": "node v24.x", "at": ".github/actions/node-install/action.yml:5"}]}` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @documenso/root |  |  | . | npm, ci, --no-audit | ci | dichiarato | .github/actions/node-install/action.yml:22 | npm ci --no-audit | Installs the dependencies of the whole workspace. |  | not measured | `{"tools": [{"name": "node v24.x", "at": ".github/actions/node-install/action.yml:5"}, {"name": "npm 11.19.1", "at": "package.json:44"}]}` | `{"HUSKY": "0"}` | `[{"root": ".", "argv": ["corepack", "enable", "npm"], "declared_in": ".github/actions/node-install/action.yml:17"}]` |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @documenso/root |  |  | . | npm, run, prisma:generate | ci | dichiarato | .github/actions/node-install/action.yml:23 | npm run prisma:generate | Generates the Prisma, Kysely, JSON and Zod clients. |  | not measured |  |  | `[{"root": ".", "argv": ["npm", "ci", "--no-audit"], "declared_in": ".github/actions/node-install/action.yml:22"}]` | @documenso/prisma |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @documenso/root |  |  | . | npm, run, dx:up | ci | dichiarato | .github/workflows/e2e-tests.yml:69 | npm run dx:up | Starts database, mail catcher, Redis and Gotenberg. |  | not measured | `{"tools": [{"name": "docker compose", "at": "package.json:26"}]}` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @documenso/root |  |  | . | npx, playwright, install, --with-deps | ci | dichiarato | .github/actions/playwright-install/action.yml:7 | npx playwright install --with-deps | Installs the browsers of Playwright. |  | not measured |  |  |  | @documenso/app-tests |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @documenso/root |  |  | . | npm, run, prisma:migrate-dev | ci | dichiarato | .github/workflows/e2e-tests.yml:79 | npm run prisma:migrate-dev | Applies the migrations. |  | not measured | `{"services": [{"name": "postgres:15", "at": "docker/development/compose.yml:5"}], "env": [{"name": "NEXT_PRIVATE_DATABASE_URL", "at": "packages/prisma/schema.prisma:23"}, {"name": "NEXT_PRIVATE_DIRECT_DATABASE_URL", "at": "packages/prisma/schema.prisma:24"}]}` |  |  | @documenso/prisma |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @documenso/root |  |  | . | npm, run, prisma:seed | ci | dichiarato | .github/workflows/e2e-tests.yml:82 | npm run prisma:seed | Creates the example, administrator and medium accounts with their documents. |  | not measured | `{"services": [{"name": "postgres:15", "at": "docker/development/compose.yml:5"}], "env": [{"name": "NEXT_PRIVATE_DATABASE_URL", "at": "packages/prisma/schema.prisma:23"}]}` |  | `[{"root": ".", "argv": ["npm", "run", "prisma:migrate-dev"], "declared_in": ".github/workflows/e2e-tests.yml:79"}]` | @documenso/prisma |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @documenso/root |  |  | . | npm, run, build | ci | dichiarato | .github/workflows/ci.yml:31 | npm run build | Builds every app. | .github/workflows/codeql-analysis.yml:35 | not measured | `{"tools": [{"name": "node v24.x", "at": ".github/actions/node-install/action.yml:5"}]}` |  | `[{"root": ".", "argv": ["npm", "ci", "--no-audit"], "declared_in": ".github/actions/node-install/action.yml:22"}, {"root": ".", "argv": ["npm", "run", "prisma:generate"], "declared_in": ".github/actions/node-install/action.yml:23"}, {"root": ".", "argv": ["cp", ".env.example", ".env"], "declared_in": ".github/workflows/ci.yml:28"}]` |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @documenso/remix |  |  | . | npm, run, build, -w, @documenso/remix | ci | dichiarato | .github/workflows/e2e-tests.yml:26 | npm run build -w @documenso/remix | Builds the web app and its server for the end-to-end tests. |  | not measured |  |  | `[{"root": ".", "argv": ["cp", ".env.example", ".env"], "declared_in": ".github/workflows/e2e-tests.yml:21"}, {"root": ".", "argv": ["npm", "ci", "--no-audit"], "declared_in": ".github/actions/node-install/action.yml:22"}, {"root": ".", "argv": ["npm", "run", "prisma:generate"], "declared_in": ".github/actions/node-install/action.yml:23"}]` |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | @documenso/app-tests | Web app |  | . | npm, run, test:e2e, -w, @documenso/app-tests | ci | dichiarato | .github/workflows/e2e-tests.yml:85 | npm run test:e2e -w @documenso/app-tests | Starts the built server and runs one shard of the Playwright tests of the API, the licence and the interface. |  | not measured | `{"services": [{"name": "postgres:15", "at": "docker/development/compose.yml:5"}, {"name": "inbucket/inbucket", "at": "docker/development/compose.yml:22"}, {"name": "redis:8-alpine", "at": "docker/development/compose.yml:30"}, {"name": "gotenberg", "at": "docker/development/compose.yml:37"}], "commands": [{"name": "npm run build -w @documenso/remix", "at": ".github/workflows/e2e-tests.yml:26"}], "files": [{"name": "apps/remix/build", "at": ".github/workflows/e2e-tests.yml:76"}], "env": [{"name": "E2E_PLAYWRIGHT_ARGS", "at": ".github/workflows/e2e-tests.yml:87"}, {"name": "NEXT_PRIVATE_SIGNING_LOCAL_FILE_PATH", "at": ".github/workflows/e2e-tests.yml:89"}, {"name": "DANGEROUS_BYPASS_RATE_LIMITS", "at": ".github/workflows/e2e-tests.yml:90"}]}` | `{"E2E_PLAYWRIGHT_ARGS": "${{ matrix.args }}", "NEXT_PRIVATE_SIGNING_LOCAL_FILE_PATH": "./example/cert.p12", "DANGEROUS_BYPASS_RATE_LIMITS": "true"}` | `[{"root": ".", "argv": ["cp", ".env.example", ".env"], "declared_in": ".github/workflows/e2e-tests.yml:64"}, {"root": ".", "argv": ["npm", "ci", "--no-audit"], "declared_in": ".github/actions/node-install/action.yml:22"}, {"root": ".", "argv": ["npm", "run", "prisma:generate"], "declared_in": ".github/actions/node-install/action.yml:23"}, {"root": ".", "argv": ["npm", "run", "dx:up"], "declared_in": ".github/workflows/e2e-tests.yml:69"}, {"root": ".", "argv": ["npx", "playwright", "install", "--with-deps"], "declared_in": ".github/actions/playwright-install/action.yml:7"}, {"root": ".", "argv": ["npm", "run", "prisma:migrate-dev"], "declared_in": ".github/workflows/e2e-tests.yml:79"}, {"root": ".", "argv": ["npm", "run", "prisma:seed"], "declared_in": ".github/workflows/e2e-tests.yml:82"}]` | @documenso/remix, @documenso/api, @documenso/trpc, @documenso/auth | playwright | ui | web | 3000 | packages/app-tests/package.json:10 | Seven shards; the args of each are in the matrix (--project=api --project=license, or --project=ui --shard=n/6). |  |  |  |  |  |  |
| prepares | @documenso/root |  |  | . | npm, run, translate:extract | ci | dichiarato | .github/workflows/translations-upload.yml:29 | npm run translate:extract | Extracts the messages into the catalogues. |  | not measured |  |  | `[{"root": ".", "argv": ["npm", "ci", "--no-audit"], "declared_in": ".github/actions/node-install/action.yml:22"}]` | @documenso/lib |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @documenso/root |  |  | . | npm, run, translate:compile, --, --, --strict | ci | dichiarato | .github/workflows/translations-upload.yml:82 | npm run translate:compile -- -- --strict | Compiles the catalogues and fails on a missing translation. | .github/workflows/translations-pull.yml:33 | not measured |  |  |  | @documenso/lib |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @documenso/root |  |  | . | docker, build, -f, ./docker/Dockerfile, --progress=plain, --build-arg, NEXT_PRIVATE_TELEMETRY_KEY="${NEXT_PRIVATE_TELEMETRY_KEY:-}", --build-arg, NEXT_PRIVATE_TELEMETRY_HOST="${NEXT_PRIVATE_TELEMETRY_HOST:-}", -t, "documenso/documenso-$BUILD_PLATFORM:latest", -t, "documenso/documenso-$BUILD_PLATFORM:$GIT_SHA", -t, "documenso/documenso-$BUILD_PLATFORM:$APP_VERSION", -t, "ghcr.io/documenso/documenso-$BUILD_PLATFORM:latest", -t, "ghcr.io/documenso/documenso-$BUILD_PLATFORM:$GIT_SHA", -t, "ghcr.io/documenso/documenso-$BUILD_PLATFORM:$APP_VERSION", . | ci | dichiarato | .github/workflows/publish.yml:56 | docker build | Builds the image of one platform for the release. |  | not measured | `{"tools": [{"name": "docker", "at": ".github/workflows/publish.yml:56"}], "env": [{"name": "NEXT_PRIVATE_TELEMETRY_KEY", "at": ".github/workflows/publish.yml:47"}, {"name": "NEXT_PRIVATE_TELEMETRY_HOST", "at": ".github/workflows/publish.yml:48"}]}` |  |  |  |  |  |  |  |  |  | yes |  |  |  |  |  |
| prepares | @documenso/root |  |  | . | npm, install | project | dichiarato | .devcontainer/on-create.sh:4 | npm install | Installs the dependencies in the development container. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @documenso/root |  |  | . | patch-package | project | dichiarato | package.json:10 | "postinstall": "patch-package" | Applies the dependency patch after the installation. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @documenso/root |  |  | . | husky, &&, husky, install, \|\|, true | project | dichiarato | package.json:21 | husky && husky install \|\| true | Installs the git hooks. |  | not measured |  |  |  |  |  |  |  |  |  |  | yes |  |  |  |  |  |
| builds | @documenso/root |  |  | . | turbo, run, build | project | dichiarato | package.json:11 | "build": "turbo run build" | Builds every package that has a build script, after its prebuild. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts |  |  |  | . | npm, run, translate:compile, &&, turbo, run, dev, --filter=@documenso/remix | project | dichiarato | package.json:12 | "dev": "npm run translate:compile && turbo run dev --filter=@documenso/remix" | Compiles the translations and starts the web app with its server in development. | package.json:13 | not measured | `{"services": [{"name": "postgres:15", "at": "docker/development/compose.yml:5"}, {"name": "inbucket/inbucket", "at": "docker/development/compose.yml:22"}], "commands": [{"name": "npm run dx", "at": "README.md:130"}]}` |  |  | @documenso/remix |  |  |  | 3000 | apps/remix/vite.config.ts:37 |  | yes | yes |  |  |  |  |
| starts |  |  |  | . | turbo, run, dev, --filter=@documenso/docs | project | dichiarato | package.json:14 | --filter=@documenso/docs | Starts the documentation in development. |  | not measured |  |  |  | @documenso/docs |  |  |  |  |  |  |  | yes |  |  |  |  |
| starts |  |  |  | . | turbo, run, dev, --filter=@documenso/openpage-api | project | dichiarato | package.json:15 | --filter=@documenso/openpage-api | Starts the statistics API in development. |  | not measured |  |  |  | @documenso/openpage-api |  |  |  | 3003 | apps/openpage-api/package.json:6 |  |  | yes |  |  |  |  |
| starts |  |  |  | . | turbo, run, start, --filter=@documenso/remix, --filter=@documenso/docs, --filter=@documenso/openpage-api | project | dichiarato | package.json:16 | "start": "turbo run start | Starts the three built apps together. |  | not measured | `{"commands": [{"name": "npm run build", "at": "package.json:11"}], "services": [{"name": "postgres:15", "at": "docker/development/compose.yml:5"}]}` |  |  |  |  |  |  |  |  | The documentation takes the default port of next start, which is the port of the web app: no file gives it another. |  | yes | `[{"service": "@documenso/remix", "port": 3000, "port_in": "apps/remix/server/main.js:47"}, {"service": "@documenso/openpage-api", "port": 3003, "port_in": "apps/openpage-api/package.json:8"}]` |  |  |  |
| starts |  |  |  | . | npm, run, dx, &&, npm, run, translate:compile, &&, npm, run, dev | project | dichiarato | package.json:24 | "d": "npm run dx | Prepares everything and starts the web app. |  | not measured | `{"tools": [{"name": "docker compose", "at": "package.json:26"}], "files": [{"name": ".env", "at": "README.md:128"}]}` |  |  |  |  |  |  | 3000 | apps/remix/vite.config.ts:37 |  | yes | yes |  |  |  |  |
| prepares | @documenso/root |  |  | . | npm, ci, &&, npm, run, dx:up, &&, npm, run, prisma:migrate-dev, &&, npm, run, prisma:seed | project | dichiarato | package.json:25 | "dx": "npm ci && npm run dx:up | Installs the dependencies, starts the services, migrates and seeds the database. |  | not measured |  |  |  | @documenso/prisma, @documenso/remix |  |  |  |  |  |  | yes |  |  |  |  |  |
| prepares | @documenso/root |  |  | . | docker, compose, -f, docker/development/compose.yml, up, -d | project | dichiarato | package.json:26 | docker compose -f docker/development/compose.yml up -d | Starts the development services. |  | not measured | `{"tools": [{"name": "docker compose", "at": "package.json:26"}]}` |  |  |  |  |  |  |  |  |  |  |  | `[{"service": "database", "port": 54320, "port_in": "docker/development/compose.yml:19"}, {"service": "inbucket", "port": 9000, "port_in": "docker/development/compose.yml:25"}, {"service": "inbucket", "port": 2500, "port_in": "docker/development/compose.yml:26"}, {"service": "redis", "port": 63790, "port_in": "docker/development/compose.yml:33"}, {"service": "gotenberg", "port": 3005, "port_in": "docker/development/compose.yml:45"}]` |  |  |  |
| tests |  |  |  | . | turbo, run, build, --filter=@documenso/remix, &&, turbo, run, test:e2e | project | dichiarato | package.json:28 | "ci": "turbo run build --filter=@documenso/remix && turbo run test:e2e" | Builds the web app and runs the end-to-end tests. |  | not measured |  |  |  |  | playwright | ui |  |  |  |  | yes | yes |  |  |  |  |
| prepares | @documenso/root |  |  | . | npm, run, with:env, --, npm, run, prisma:generate, -w, @documenso/prisma | project | dichiarato | package.json:29 | "prisma:generate": "npm run with:env | Generates the database clients with the environment files loaded. |  | not measured |  |  |  | @documenso/prisma |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @documenso/root |  |  | . | npm, run, with:env, --, npm, run, prisma:migrate-dev, -w, @documenso/prisma | project | dichiarato | package.json:30 | "prisma:migrate-dev": "npm run with:env | Applies and records migrations in development. |  | not measured | `{"services": [{"name": "postgres:15", "at": "docker/development/compose.yml:5"}], "env": [{"name": "NEXT_PRIVATE_DATABASE_URL", "at": "packages/prisma/schema.prisma:23"}]}` |  |  | @documenso/prisma |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @documenso/root |  |  | . | npm, run, with:env, --, npm, run, prisma:migrate-deploy, -w, @documenso/prisma | project | dichiarato | package.json:31 | "prisma:migrate-deploy": "npm run with:env | Applies the recorded migrations. |  | not measured | `{"services": [{"name": "postgres:15", "at": "docker/development/compose.yml:5"}]}` |  |  | @documenso/prisma |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @documenso/root |  |  | . | npm, run, with:env, --, npm, run, prisma:migrate-reset, -w, @documenso/prisma | project | dichiarato | package.json:32 | "prisma:migrate-reset": "npm run with:env | Drops the database and applies every migration again. |  | not measured |  |  |  | @documenso/prisma |  |  |  |  |  | Destroys the data of the database. |  |  |  | yes |  |  |
| prepares | @documenso/root |  |  | . | npm, run, with:env, --, npm, run, prisma:seed, -w, @documenso/prisma | project | dichiarato | package.json:33 | "prisma:seed": "npm run with:env | Seeds the database with the environment files loaded. |  | not measured | `{"services": [{"name": "postgres:15", "at": "docker/development/compose.yml:5"}], "commands": [{"name": "npm run prisma:migrate-dev", "at": "package.json:30"}]}` |  |  | @documenso/prisma |  |  |  |  |  |  |  |  |  |  |  |  |
| starts |  |  |  | . | inngest, dev, -u, http://localhost:3000/api/jobs | project | dichiarato | package.json:38 | inngest dev -u http://localhost:3000/api/jobs | Starts the local Inngest server that calls the functions of the running app. |  | not measured | `{"commands": [{"name": "npm run dev", "at": "package.json:12"}], "env": [{"name": "NEXT_PRIVATE_JOBS_PROVIDER", "at": "packages/lib/jobs/client/client.ts:14"}]}` |  |  |  |  |  |  |  |  |  |  | yes |  |  |  |  |
| prepares | @documenso/root |  |  | . | npm, run, translate:extract, &&, npm, run, translate:compile | project | dichiarato | package.json:40 | "translate": "npm run translate:extract | Extracts and compiles the translations. |  | not measured |  |  |  | @documenso/lib |  |  |  |  |  |  | yes |  |  |  |  |  |
| prepares | @documenso/root |  |  | . | lingui, extract, --clean | project | dichiarato | package.json:41 | lingui extract --clean | Extracts the messages. |  | not measured |  |  |  | @documenso/lib |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @documenso/root |  |  | . | lingui, compile | project | dichiarato | package.json:42 | lingui compile | Compiles the message catalogues. |  | not measured |  |  |  | @documenso/lib |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @documenso/root |  |  | . | npm, run, clean, &&, npm, i, &&, npm, run, prisma:generate | project | dichiarato | package.json:36 | "reset:hard" | Removes the installed packages, installs again and generates the clients. |  | not measured |  |  |  |  |  |  |  |  |  |  | yes |  |  |  |  |  |
| starts | @documenso/remix | Web app |  | apps/remix | npm, run, with:env, --, react-router, dev | project | dichiarato | apps/remix/package.json:9 | npm run with:env -- react-router dev | Starts the web app and the server with Vite. |  | not measured | `{"services": [{"name": "postgres:15", "at": "docker/development/compose.yml:5"}], "env": [{"name": "NEXT_PRIVATE_DATABASE_URL", "at": "packages/prisma/helper.ts:4"}, {"name": "NEXTAUTH_SECRET", "at": "packages/auth/server/lib/session/session-cookies.ts:42"}, {"name": "NEXT_PRIVATE_ENCRYPTION_KEY", "at": "packages/lib/constants/crypto.ts:3"}, {"name": "NEXT_PRIVATE_ENCRYPTION_SECONDARY_KEY", "at": "packages/lib/constants/crypto.ts:5"}], "commands": [{"name": "npm run prisma:migrate-dev", "at": "package.json:30"}]}` |  |  |  |  |  | web | 3000 | apps/remix/vite.config.ts:37 |  |  |  |  |  |  |  |
| starts | @documenso/remix | Web app |  | apps/remix | npm, run, with:env, --, cross-env, NODE_ENV=production, node, build/server/main.js | project | dichiarato | apps/remix/package.json:11 | node build/server/main.js | Starts the built server. |  | not measured | `{"commands": [{"name": "npm run build", "at": "apps/remix/package.json:6"}], "services": [{"name": "postgres:15", "at": "docker/development/compose.yml:5"}], "env": [{"name": "NEXT_PRIVATE_DATABASE_URL", "at": "packages/prisma/helper.ts:4"}, {"name": "NEXTAUTH_SECRET", "at": "packages/auth/server/lib/session/session-cookies.ts:42"}]}` |  |  |  |  |  | web | 3000 | apps/remix/server/main.js:47 |  |  |  |  |  |  |  |
| starts | @documenso/remix |  |  | apps/remix | bash, .bin/stripe-dev.sh | project | dichiarato | apps/remix/package.json:10 | bash .bin/stripe-dev.sh | Forwards the Stripe events of a test account to the local webhook route. |  | not measured | `{"tools": [{"name": "stripe CLI", "at": "apps/remix/.bin/stripe-dev.sh:54"}], "files": [{"name": ".env.local", "at": "apps/remix/.bin/stripe-dev.sh:18"}], "env": [{"name": "NEXT_PRIVATE_STRIPE_API_KEY", "at": "apps/remix/.bin/stripe-dev.sh:44"}, {"name": "NEXT_PUBLIC_FEATURE_BILLING_ENABLED", "at": "apps/remix/.bin/stripe-dev.sh:35"}]}` |  |  |  |  |  |  |  |  | It listens on no port: it calls the running app. |  |  |  | yes |  |  |
| starts | @documenso/remix |  | apps/remix/.bin/stripe-dev.sh | apps/remix | stripe, listen, --api-key, "$NEXT_PRIVATE_STRIPE_API_KEY", --forward-to, "$NEXT_PUBLIC_WEBAPP_URL/api/stripe/webhook" | project | dichiarato | apps/remix/.bin/stripe-dev.sh:84 | /api/stripe/webhook | The listener the script starts. |  | not measured |  |  |  |  |  |  |  |  |  |  | yes |  |  |  |  |  |
| builds | @documenso/remix |  |  | apps/remix | ./.bin/build.sh | project | dichiarato | apps/remix/package.json:6 | ./.bin/build.sh | Builds translations, client, server bundle and the production entry. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @documenso/remix |  | apps/remix/.bin/build.sh | apps/remix | npm, run, translate, --prefix, ../../ | project | dichiarato | apps/remix/.bin/build.sh:20 | npm run translate --prefix ../../ | Extracts and compiles the translations before the build. |  | not measured |  |  |  | @documenso/lib |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @documenso/remix |  | apps/remix/.bin/build.sh | apps/remix | npm, run, build:app | project | dichiarato | apps/remix/.bin/build.sh:23 | npm run build:app | Calls the build of the app. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @documenso/remix |  | apps/remix/.bin/build.sh | apps/remix | npm, run, build:server | project | dichiarato | apps/remix/.bin/build.sh:26 | npm run build:server | Calls the build of the server bundle. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @documenso/remix |  | apps/remix/.bin/build.sh | apps/remix | cp, server/main.js, build/server/main.js | project | dichiarato | apps/remix/.bin/build.sh:29 | cp server/main.js build/server/main.js | Copies the production entry into the build. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @documenso/remix |  | apps/remix/.bin/build.sh | apps/remix | cp, -r, ../../packages/lib/translations, build/server/hono/packages/lib/translations | project | dichiarato | apps/remix/.bin/build.sh:32 | cp -r ../../packages/lib/translations | Copies the translations into the build. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @documenso/remix |  |  | apps/remix | npm, run, typecheck, &&, cross-env, NODE_ENV=production, react-router, build | project | dichiarato | apps/remix/package.json:7 | react-router build | Checks the types and builds client and server rendering. |  | not measured |  |  |  |  |  |  |  |  |  |  | yes |  |  |  |  |  |
| builds | @documenso/remix |  |  | apps/remix | cross-env, NODE_ENV=production, rollup, -c, rollup.config.mjs | project | dichiarato | apps/remix/package.json:8 | rollup -c rollup.config.mjs | Bundles the Hono server. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | @documenso/docs | Documentation site |  | apps/docs | next, dev | project | dichiarato | apps/docs/package.json:7 | "dev": "next dev" | Starts the documentation in development. |  | not measured | `{"commands": [{"name": "fumadocs-mdx", "at": "apps/docs/package.json:10"}]}` |  |  |  |  |  | web |  |  |  |  |  |  |  |  |  |
| starts | @documenso/docs | Documentation site |  | apps/docs | next, start | project | dichiarato | apps/docs/package.json:8 | "start": "next start" | Starts the built documentation. |  | not measured | `{"commands": [{"name": "next build", "at": "apps/docs/package.json:6"}]}` |  |  |  |  |  | web |  |  |  |  |  |  |  |  |  |
| builds | @documenso/docs |  |  | apps/docs | next, build | project | dichiarato | apps/docs/package.json:6 | "build": "next build" | Builds the documentation. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @documenso/docs |  |  | apps/docs | fumadocs-mdx | project | dichiarato | apps/docs/package.json:10 | "postinstall": "fumadocs-mdx" | Generates the index of the MDX pages. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | @documenso/openpage-api |  |  | apps/openpage-api | next, dev, -p, 3003 | project | dichiarato | apps/openpage-api/package.json:6 | next dev -p 3003 | Starts the statistics API in development. |  | not measured | `{"services": [{"name": "postgres:15", "at": "docker/development/compose.yml:5"}], "env": [{"name": "NEXT_PRIVATE_DATABASE_URL", "at": "packages/prisma/helper.ts:4"}]}` |  |  |  |  |  |  | 3003 | apps/openpage-api/package.json:6 | The script does not load the environment files of the root. |  |  |  |  |  |  |
| starts | @documenso/openpage-api |  |  | apps/openpage-api | next, start, -p, 3003 | project | dichiarato | apps/openpage-api/package.json:8 | next start -p 3003 | Starts the built statistics API. |  | not measured | `{"commands": [{"name": "next build", "at": "apps/openpage-api/package.json:7"}]}` |  |  |  |  |  |  | 3003 | apps/openpage-api/package.json:8 |  |  |  |  |  |  |  |
| builds | @documenso/openpage-api |  |  | apps/openpage-api | next, build | project | dichiarato | apps/openpage-api/package.json:7 | "build": "next build" | Builds the statistics API. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | @documenso/app-tests | Web app |  | packages/app-tests | playwright, test | project | dichiarato | packages/app-tests/package.json:8 | "test:dev": "NODE_OPTIONS='--import tsx' playwright test" | Runs the Playwright tests against a server that already runs. |  | not measured | `{"commands": [{"name": "npm run dev", "at": "AGENTS.md:9"}, {"name": "npm run prisma:seed", "at": ".github/workflows/e2e-tests.yml:82"}]}` | `{"NODE_OPTIONS": "--import tsx"}` |  | @documenso/remix, @documenso/api, @documenso/trpc, @documenso/auth | playwright | ui | web | 3000 | packages/app-tests/playwright.config.ts:44 |  |  |  |  |  |  |  |
| tests | @documenso/app-tests | Web app |  | packages/app-tests | playwright, test, --ui | project | dichiarato | packages/app-tests/package.json:9 | playwright test --ui | Opens the Playwright window on the tests. |  | not measured |  | `{"NODE_OPTIONS": "--import tsx"}` |  |  | playwright | ui | web | 3000 | packages/app-tests/playwright.config.ts:44 |  |  |  |  | yes |  |  |
| tests | @documenso/app-tests | Web app |  | packages/app-tests | start-server-and-test, "npm run start -w @documenso/remix", http://localhost:3000, "playwright test $E2E_TEST_PATH $E2E_PLAYWRIGHT_ARGS" | project | dichiarato | packages/app-tests/package.json:10 | start-server-and-test | Starts the built server, waits for it and runs the Playwright tests. |  | not measured | `{"commands": [{"name": "npm run build -w @documenso/remix", "at": ".github/workflows/e2e-tests.yml:26"}], "services": [{"name": "postgres:15", "at": "docker/development/compose.yml:5"}], "env": [{"name": "E2E_TEST_PATH", "at": "packages/app-tests/package.json:10"}, {"name": "E2E_PLAYWRIGHT_ARGS", "at": "packages/app-tests/package.json:10"}]}` | `{"NODE_OPTIONS": "--import tsx", "NODE_ENV": "test", "NEXT_PRIVATE_LOGGER_FILE_PATH": "./logs.json"}` |  | @documenso/remix, @documenso/api, @documenso/trpc, @documenso/auth | playwright | ui | web | 3000 | packages/app-tests/package.json:10 |  | yes |  |  |  |  |  |
| tests | @documenso/app-tests | Web app |  | . | npm, run, test:dev, -w, @documenso/app-tests, --, e2e/path/to/file.spec.ts | project | dichiarato | AGENTS.md:9 | npm run test:dev -w @documenso/app-tests | Runs one test file; the path in the document is a placeholder. |  | not measured |  | `{"CI": "true"}` |  |  | playwright | ui | web | 3000 | packages/app-tests/playwright.config.ts:44 |  |  |  |  |  | yes |  |
| tests | @documenso/app-tests |  |  | . | npm, run, test:e2e, -w, @documenso/app-tests | ci | dichiarato | .github/workflows/e2e-tests.yml:85 | npm run test:e2e -w @documenso/app-tests | The same step on the shard of the API and licence tests. |  | not measured | `{"commands": [{"name": "npm run build -w @documenso/remix", "at": ".github/workflows/e2e-tests.yml:26"}], "services": [{"name": "postgres:15", "at": "docker/development/compose.yml:5"}], "env": [{"name": "E2E_PLAYWRIGHT_ARGS", "at": ".github/workflows/e2e-tests.yml:47"}]}` | `{"E2E_PLAYWRIGHT_ARGS": "--project=api --project=license"}` |  | @documenso/remix, @documenso/api, @documenso/trpc, @documenso/auth | playwright | integration |  | 3000 | packages/app-tests/package.json:10 |  |  |  |  |  |  | packages/app-tests/playwright.config.ts:82, packages/app-tests/playwright.config.ts:88 |
| prepares | @documenso/prisma |  |  | . | npm, run, prisma:seed, -w, @documenso/prisma | project | dichiarato | apps/docs/content/docs/developers/local-development/manual.mdx:81 | npm run prisma:seed -w @documenso/prisma | Seeds the database as the documentation says, without loading the environment files. |  | not measured | `{"commands": [{"name": "npm run prisma:migrate-dev", "at": "apps/docs/content/docs/developers/local-development/manual.mdx:70"}]}` |  |  |  |  |  |  |  |  |  |  |  |  |  | yes |  |
| tests | @documenso/lib |  |  | packages/lib | vitest, run | project | dichiarato | packages/lib/package.json:13 | "test": "vitest run" | Runs the 31 unit test files once. |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  |  |  |  |
| tests | @documenso/lib |  |  | packages/lib | vitest | project | dichiarato | packages/lib/package.json:14 | "test:watch": "vitest" | Runs the unit tests and watches the files. |  | not measured |  |  |  |  | vitest | unit |  |  |  |  |  |  |  | yes |  |  |
| tests | @documenso/signing |  |  | packages/signing | vitest | project | dichiarato | packages/signing/package.json:12 | "test": "vitest" | Declared, but the package holds no test file. |  | not measured |  |  |  |  | vitest | unit |  |  |  | The package does not declare vitest either. |  |  |  | yes |  |  |
| starts | @documenso/email | E-mail preview |  | packages/email | react-router, dev, --config, preview/vite.config.ts | project | dichiarato | packages/email/package.json:15 | react-router dev --config preview/vite.config.ts | Starts the preview of the e-mail templates. |  | not measured |  |  |  |  |  |  | web | 3002 | packages/email/preview/vite.config.ts:26 |  |  |  |  |  |  |  |
| builds | @documenso/email |  |  | packages/email | react-router, build, --config, preview/vite.config.ts | project | dichiarato | packages/email/package.json:16 | "preview:build" | Builds the preview of the e-mail templates. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @documenso/prisma |  |  | packages/prisma | prisma, generate | project | dichiarato | packages/prisma/package.json:8 | "build": "prisma generate" | Generates the database clients. | packages/prisma/package.json:9, packages/prisma/package.json:12, packages/prisma/package.json:13 | not measured |  |  |  |  |  |  |  |  |  | The build and prebuild scripts of the package are this generation; post-install with a hyphen is not a hook of npm. |  |  |  |  |  |  |
| prepares | @documenso/prisma |  |  | packages/prisma | prisma, migrate, dev, --skip-seed | project | dichiarato | packages/prisma/package.json:14 | prisma migrate dev --skip-seed | Applies and records migrations in development. |  | not measured | `{"services": [{"name": "postgres:15", "at": "docker/development/compose.yml:5"}], "env": [{"name": "NEXT_PRIVATE_DATABASE_URL", "at": "packages/prisma/schema.prisma:23"}, {"name": "NEXT_PRIVATE_DIRECT_DATABASE_URL", "at": "packages/prisma/schema.prisma:24"}]}` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @documenso/prisma |  |  | packages/prisma | prisma, migrate, deploy | project | dichiarato | packages/prisma/package.json:15 | prisma migrate deploy | Applies the recorded migrations. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @documenso/prisma |  |  | packages/prisma | prisma, migrate, reset | project | dichiarato | packages/prisma/package.json:16 | prisma migrate reset | Drops the database and applies every migration again. |  | not measured |  |  |  |  |  |  |  |  |  | Destroys the data of the database. |  |  |  | yes |  |  |
| prepares | @documenso/prisma |  |  | packages/prisma | prisma, db, seed | project | dichiarato | packages/prisma/package.json:17 | prisma db seed | Runs the seed of the configuration. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @documenso/prisma |  |  | packages/prisma | tsx, ./seed-database.ts | project | dichiarato | packages/prisma/package.json:21 | tsx ./seed-database.ts | Runs every seed file that exports seedDatabase: the example and administrator accounts, and the medium account. |  | not measured | `{"services": [{"name": "postgres:15", "at": "docker/development/compose.yml:5"}], "files": [{"name": "seed PDFs in assets", "at": "packages/prisma/seed/initial-seed.ts:1"}]}` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @documenso/prisma |  |  | . | npm, run, with:env, --, tsx, packages/prisma/seed/analytics-seed.ts | project | dichiarato | packages/prisma/seed/analytics-seed.ts:30 | tsx packages/prisma/seed/analytics-seed.ts | Adds three teams with analytics data to the administrator's organisation. |  | not measured | `{"commands": [{"name": "npm run prisma:seed", "at": "packages/prisma/seed/analytics-seed.ts:27"}]}` |  |  |  |  |  |  |  |  | Only a comment of the script writes the command. |  |  |  |  | yes |  |
| prepares | @documenso/prisma |  |  | . | npm, run, with:env, --, tsx, packages/prisma/seed/large-team-seed.ts | project | dichiarato | packages/prisma/seed/large-team-seed.ts:11 | tsx packages/prisma/seed/large-team-seed.ts | Creates a team with two hundred organisation members. |  | not measured |  |  |  |  |  |  |  |  |  | Only a comment of the script writes the command. |  |  |  |  | yes |  |
| prepares | @documenso/root |  |  | . | npm, install, -g, "turbo@${TURBO_VERSION}" | project | dichiarato | docker/Dockerfile:25 | npm install -g | Installs the locked turbo in the build stage of the image. |  | not measured |  |  |  |  |  |  |  |  |  |  | yes |  |  |  |  |  |
| prepares | @documenso/root |  |  | . | turbo, prune, --scope=@documenso/remix, --docker | project | dichiarato | docker/Dockerfile:29 | turbo prune --scope=@documenso/remix --docker | Cuts the workspace down to the web app. |  | not measured |  |  |  | @documenso/remix |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @documenso/root |  |  | . | npm, ci | project | dichiarato | docker/Dockerfile:84 | RUN npm ci | Installs the dependencies in the image. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @documenso/remix |  |  | . | npx, turbo, run, build, --filter=@documenso/remix... | project | dichiarato | docker/Dockerfile:93 | npx turbo run build --filter=@documenso/remix... | Builds the web app and what it depends on in the image. |  | not measured |  | `{"NODE_OPTIONS": "--max-old-space-size=8192"}` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | @documenso/root |  |  | . | npm, ci, --omit=dev, --no-audit, --no-fund, &&, npm, cache, clean, --force | project | dichiarato | docker/Dockerfile:124 | npm ci --omit=dev | Installs the production dependencies in the final image. |  | not measured |  |  |  | @documenso/remix |  |  |  |  |  |  | yes |  |  |  |  |  |
| prepares | @documenso/prisma |  |  | . | npx, prisma, generate, --schema, ./packages/prisma/schema.prisma, --generator, client | project | dichiarato | docker/Dockerfile:145 | npx prisma generate | Generates the Prisma client in the final image. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | @documenso/remix | Web app |  | apps/remix | sh, start.sh | project | dichiarato | docker/Dockerfile:154 | CMD ["sh", "start.sh"] | Migrates the database and starts the server in the image. |  | not measured | `{"env": [{"name": "NEXT_PRIVATE_DATABASE_URL", "at": "docker/start.sh:28"}], "services": [{"name": "postgres:15", "at": "docker/production/compose.yml:5"}]}` |  |  |  |  |  | web | 3000 | apps/remix/server/main.js:47 |  |  |  |  |  |  |  |
| prepares | @documenso/prisma |  | docker/start.sh | apps/remix | npx, prisma, migrate, deploy, --schema, ../../packages/prisma/schema.prisma | project | dichiarato | docker/start.sh:31 | npx prisma migrate deploy --schema | Applies the migrations when the container starts. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | @documenso/remix | Web app | docker/start.sh | apps/remix | node, build/server/main.js | project | dichiarato | docker/start.sh:34 | node build/server/main.js | Starts the server in the container. |  | not measured |  | `{"HOSTNAME": "0.0.0.0"}` |  |  |  |  | web | 3000 | apps/remix/server/main.js:47 |  |  |  |  |  |  |  |
| prepares | @documenso/root |  |  | . | npm, install, @playwright/browser-chromium | project | dichiarato | docker/Dockerfile.chromium:5 | npm install @playwright/browser-chromium | Adds Chromium to the published image. |  | not measured |  |  |  | @documenso/remix |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | @documenso/root |  |  | . | docker, build, -f, "$SCRIPT_DIR/Dockerfile", --progress=plain, --build-arg, NEXT_PRIVATE_TELEMETRY_KEY="${NEXT_PRIVATE_TELEMETRY_KEY:-}", --build-arg, NEXT_PRIVATE_TELEMETRY_HOST="${NEXT_PRIVATE_TELEMETRY_HOST:-}", -t, "documenso-base", "$MONOREPO_ROOT" | project | dichiarato | docker/build.sh:20 | docker build -f | Builds the image on this machine. |  | not measured |  |  |  |  |  |  |  |  |  |  | yes |  |  |  |  |  |
| builds | @documenso/root |  |  | . | docker, buildx, build, -f, "$SCRIPT_DIR/Dockerfile", --platform=$PLATFORM, --progress=plain, --build-arg, NEXT_PRIVATE_TELEMETRY_KEY="${NEXT_PRIVATE_TELEMETRY_KEY:-}", --build-arg, NEXT_PRIVATE_TELEMETRY_HOST="${NEXT_PRIVATE_TELEMETRY_HOST:-}", -t, "documenso-base", "$MONOREPO_ROOT" | project | dichiarato | docker/buildx.sh:25 | docker buildx build | Builds the image for another platform. |  | not measured |  |  |  |  |  |  |  |  |  |  | yes |  |  |  |  |  |
| prepares | @documenso/root |  |  | . | npm, run, dx | project | dichiarato | .devcontainer/on-create.sh:10 | npm run dx | Prepares the development container. | README.md:130 | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts |  |  |  | . | npm, run, dev | project | dichiarato | .devcontainer/post-start.sh:3 | npm run dev | Starts the web app in the development container. | README.md:134 | not measured |  |  |  |  |  |  |  | 3000 | .devcontainer/devcontainer.json:13 | devcontainer.json names only on-create.sh; nothing calls post-start.sh. |  | yes |  |  |  |  |
| starts |  |  |  | . | npm, run, d | project | dichiarato | .gitpod.yml:8 | npm run d | Prepares and starts everything in Gitpod. | README.md:139, apps/docs/content/docs/developers/local-development/quickstart.mdx:70 | not measured |  |  |  |  |  |  |  | 3000 | .gitpod.yml:11 |  |  | yes |  |  |  |  |
| builds | @documenso/root |  |  | . | npm, i, &&, npm, run, build | project | dichiarato | render.yaml:6 | npm i && npm run build | Installs and builds on Render. |  | not measured |  |  |  |  |  |  |  |  |  |  | yes |  |  |  |  |  |
| starts |  |  |  | . | npx, prisma, migrate, deploy, --schema, packages/prisma/schema.prisma, &&, npx, turbo, run, start, --filter=@documenso/remix | project | dichiarato | render.yaml:7 | npx turbo run start --filter=@documenso/remix | Migrates and starts the web app on Render. |  | not measured |  |  |  |  |  |  |  | 10000 | render.yaml:16 |  | yes | yes |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | surface | rests_on | before | in_daodan | whole_system | ports | needs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | @documenso/remix | Web app | apps/remix | npm, run, with:env, --, cross-env, NODE_ENV=production, node, --inspect, build/server/main.js | proposal | proposto | Starts the built server with the inspector open. | The production start is a plain node process and --inspect is the documented way to attach to one. | web | apps/remix/package.json:11, apps/remix/server/main.js:49 | `[{"root": "apps/remix", "argv": ["./.bin/build.sh"], "declared_in": "apps/remix/package.json:6"}]` | not measured |  |  |  |
| debug | @documenso/docs | Documentation site | apps/docs | next, dev, --inspect | proposal | proposto | Starts the documentation with the inspector open. | next dev has a documented --inspect option since the release the manifest declares. | web | apps/docs/package.json:7, apps/docs/package.json:18 |  | not measured |  |  |  |
| debug | @documenso/openpage-api |  | apps/openpage-api | next, dev, -p, 3003, --inspect | proposal | proposto | Starts the statistics API with the inspector open. | next dev has a documented --inspect option since the release the manifest declares. |  | apps/openpage-api/package.json:6, apps/openpage-api/package.json:15 |  | not measured |  |  |  |
| starts |  |  | . | docker, compose, -f, docker/testing/compose.yml, up | proposal | proposto | Starts the whole system in containers. | The testing compose file builds the image and starts it with its database and mail catcher, and no script or document calls it. |  | docker/testing/compose.yml:25, docker/testing/compose.yml:28, docker/testing/compose.yml:35 |  | not measured | yes | `[{"service": "documenso", "port": 3000, "port_in": "docker/testing/compose.yml:52"}, {"service": "database", "port": 54322, "port_in": "docker/testing/compose.yml:16"}, {"service": "inbucket", "port": 9000, "port_in": "docker/testing/compose.yml:21"}]` | `{"files": [{"name": "apps/remix/example/cert.p12", "at": "docker/testing/compose.yml:54"}]}` |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NEXT_PRIVATE_DATABASE_URL | Address of the database, with the pooler when there is one. | yes | @documenso/prisma | starts, tests, prepares | packages/prisma/schema.prisma:23 | yes |  |  | `[{"where": "template", "at": ".env.example:46", "how": "literal"}, {"where": "compose", "at": "docker/production/compose.yml:32", "how": "variable"}, {"where": "compose", "at": "docker/testing/compose.yml:40", "how": "literal"}, {"where": "deployment", "at": "render.yaml:28", "how": "reference"}]` |
| NEXT_PRIVATE_DIRECT_DATABASE_URL | Address of the database without a pooler, for migrations. | yes | @documenso/prisma | starts, tests, prepares | packages/prisma/schema.prisma:24 | yes |  | docker/start.sh:28 | `[{"where": "template", "at": ".env.example:48", "how": "literal"}, {"where": "compose", "at": "docker/production/compose.yml:33", "how": "reference"}, {"where": "compose", "at": "docker/testing/compose.yml:41", "how": "literal"}, {"where": "deployment", "at": "render.yaml:33", "how": "reference"}]` |
| NEXT_PRIVATE_DATABASE_REPLICA_URLS | Addresses of the read replicas. | yes | @documenso/prisma | starts | packages/prisma/index.ts:74 | no | read replicas |  |  |
| POSTGRES_URL | Database address of a hosting provider, used when the project's own is missing. | yes | @documenso/prisma | starts | packages/prisma/helper.ts:8 | no |  |  |  |
| DATABASE_URL | Database address of a hosting provider, used when the project's own is missing. | yes | @documenso/prisma | starts | packages/prisma/helper.ts:13 | no |  |  |  |
| DATABASE_URL_UNPOOLED | Direct database address of a hosting provider. | yes | @documenso/prisma | starts | packages/prisma/helper.ts:18 | no |  |  |  |
| POSTGRES_PRISMA_URL | Database address of a hosting provider for Prisma. | yes | @documenso/prisma | starts | packages/prisma/helper.ts:22 | no |  |  |  |
| POSTGRES_URL_NON_POOLING | Direct database address of a hosting provider. | yes | @documenso/prisma | starts | packages/prisma/helper.ts:26 | no |  |  |  |
| POSTGRES_USER | User of the database container. | no |  | starts, prepares | docker/production/compose.yml:7 | yes |  |  | `[{"where": "compose", "at": "docker/development/compose.yml:15", "how": "literal"}, {"where": "compose", "at": "docker/testing/compose.yml:7", "how": "literal"}]` |
| POSTGRES_PASSWORD | Password of the database container. | yes |  | starts, prepares | docker/production/compose.yml:8 | yes |  |  | `[{"where": "compose", "at": "docker/development/compose.yml:16", "how": "literal"}, {"where": "compose", "at": "docker/testing/compose.yml:8", "how": "literal"}]` |
| POSTGRES_DB | Name of the database of the container. | no |  | starts, prepares | docker/production/compose.yml:9 | yes |  |  | `[{"where": "compose", "at": "docker/development/compose.yml:17", "how": "literal"}, {"where": "compose", "at": "docker/testing/compose.yml:9", "how": "literal"}]` |
| NEXTAUTH_SECRET | Signs the session and flow cookies. | yes | @documenso/auth, @documenso/ee | starts, tests | packages/auth/server/lib/session/session-cookies.ts:42 | yes |  |  | `[{"where": "template", "at": ".env.example:5", "how": "literal"}, {"where": "compose", "at": "docker/production/compose.yml:25", "how": "variable"}, {"where": "compose", "at": "docker/testing/compose.yml:37", "how": "literal"}, {"where": "deployment", "at": "render.yaml:24", "how": "secret"}]` |
| NEXT_PRIVATE_ENCRYPTION_KEY | Encrypts data kept by the server. | yes | @documenso/lib, @documenso/ee | starts, tests, builds | packages/lib/constants/crypto.ts:3 | yes |  | docker/Dockerfile:50 | `[{"where": "template", "at": ".env.example:10", "how": "literal"}, {"where": "dockerfile", "at": "docker/Dockerfile:50", "how": "literal"}, {"where": "compose", "at": "docker/production/compose.yml:26", "how": "variable"}, {"where": "compose", "at": "docker/testing/compose.yml:38", "how": "literal"}, {"where": "deployment", "at": "render.yaml:92", "how": "secret"}]` |
| NEXT_PRIVATE_ENCRYPTION_SECONDARY_KEY | Encrypts data that leaves the server, such as the id of a print page. | yes | @documenso/lib | starts, tests, builds | packages/lib/constants/crypto.ts:5 | yes |  | docker/Dockerfile:53 | `[{"where": "template", "at": ".env.example:12", "how": "literal"}, {"where": "dockerfile", "at": "docker/Dockerfile:53", "how": "literal"}, {"where": "compose", "at": "docker/production/compose.yml:27", "how": "variable"}, {"where": "compose", "at": "docker/testing/compose.yml:39", "how": "literal"}, {"where": "deployment", "at": "render.yaml:94", "how": "secret"}]` |
| NEXT_PUBLIC_WEBAPP_URL | Public address of the app. | no | @documenso/lib, @documenso/email, @documenso/app-tests, @documenso/prisma, @documenso/remix | starts, tests | packages/lib/constants/app.ts:7 | no |  | packages/lib/constants/app.ts:7 | `[{"where": "template", "at": ".env.example:35", "how": "literal"}, {"where": "compose", "at": "docker/production/compose.yml:30", "how": "variable"}, {"where": "deployment", "at": "render.yaml:39", "how": "reference"}, {"where": "script", "at": ".gitpod.yml:7", "how": "reference"}]` |
| NEXT_PRIVATE_INTERNAL_WEBAPP_URL | Address the server uses to call itself. | no | @documenso/lib | starts | packages/lib/constants/app.ts:60 | no |  | packages/lib/constants/app.ts:60 | `[{"where": "template", "at": ".env.example:37", "how": "literal"}, {"where": "compose", "at": "docker/production/compose.yml:31", "how": "reference"}, {"where": "deployment", "at": "render.yaml:44", "how": "literal"}]` |
| NEXT_PUBLIC_BASE_PATH | Sub-path the app is served under. | no | @documenso/remix, @documenso/lib | starts, builds | apps/remix/vite.config.ts:30 | no | serving under a sub-path | apps/remix/vite.config.ts:30 | `[{"where": "dockerfile", "at": "docker/Dockerfile:59", "how": "empty"}]` |
| PORT | Port of the server. | no | @documenso/remix, @documenso/lib, @documenso/email | starts | apps/remix/server/main.js:47 | no |  | apps/remix/server/main.js:47 | `[{"where": "template", "at": ".env.example:43", "how": "literal"}, {"where": "compose", "at": "docker/production/compose.yml:24", "how": "variable"}, {"where": "deployment", "at": "render.yaml:15", "how": "literal"}]` |
| NODE_ENV | Development, production or test mode. | no | @documenso/remix, @documenso/lib, @documenso/prisma, @documenso/signing, @documenso/app-tests | starts, builds, tests | apps/remix/server/router.ts:165 | no |  | packages/app-tests/playwright.config.ts:19 | `[{"where": "script", "at": "apps/remix/package.json:11", "how": "literal"}, {"where": "script", "at": "packages/app-tests/package.json:10", "how": "literal"}]` |
| NODE_VERSION | Node version of Render. | no |  | builds, starts | render.yaml:12 | no |  |  | `[{"where": "deployment", "at": "render.yaml:12", "how": "literal"}]` |
| NEXTAUTH_URL | Set by the Render blueprint; no code reads it. | no |  | starts | render.yaml:19 | no |  |  | `[{"where": "deployment", "at": "render.yaml:19", "how": "reference"}]` |
| CI | Retries, forbidden test.only and stop at the first failure. | no | @documenso/app-tests | tests | packages/app-tests/playwright.config.ts:34 | no |  |  |  |
| E2E_TEST_PATH | The test files to run. | no | @documenso/app-tests | tests | packages/app-tests/package.json:10 | no |  |  |  |
| E2E_PLAYWRIGHT_ARGS | Further arguments of Playwright, such as the shard. | no | @documenso/app-tests | tests | packages/app-tests/package.json:10 | no |  |  | `[{"where": "ci", "at": ".github/workflows/e2e-tests.yml:87", "how": "reference"}]` |
| NODE_OPTIONS | Options of the Node process. | no | @documenso/app-tests | tests, builds | packages/app-tests/package.json:8 | no |  |  | `[{"where": "script", "at": "packages/app-tests/package.json:8", "how": "literal"}, {"where": "dockerfile", "at": "docker/Dockerfile:91", "how": "literal"}]` |
| HUSKY | Turns the installation of the git hooks off. | no |  | prepares | docker/Dockerfile:45 | no |  |  | `[{"where": "dockerfile", "at": "docker/Dockerfile:45", "how": "literal"}, {"where": "ci", "at": ".github/actions/node-install/action.yml:25", "how": "literal"}]` |
| DOCKER_OUTPUT | Set in the image; no code reads it. | no |  | builds | docker/Dockerfile:46 | no |  |  | `[{"where": "dockerfile", "at": "docker/Dockerfile:46", "how": "literal"}]` |
| NEXT_TELEMETRY_DISABLED | Turns the telemetry of Next.js off in the build. | no |  | builds | docker/Dockerfile:47 | no |  |  | `[{"where": "dockerfile", "at": "docker/Dockerfile:47", "how": "literal"}]` |
| DANGEROUS_BYPASS_RATE_LIMITS | Turns the rate limits off for tests. | no | @documenso/lib | tests, starts | packages/lib/server-only/rate-limit/rate-limit.ts:73 | no |  |  | `[{"where": "template", "at": ".env.example:233", "how": "empty"}, {"where": "ci", "at": ".github/workflows/e2e-tests.yml:90", "how": "literal"}]` |
| NEXT_PRIVATE_LOGGER_FILE_PATH | File of the server log. | no | @documenso/lib | starts, tests | packages/lib/utils/logger.ts:16 | no | log to a file |  | `[{"where": "template", "at": ".env.example:237", "how": "empty"}, {"where": "script", "at": "packages/app-tests/package.json:10", "how": "literal"}]` |
| INTERNAL_FORCE_JSON_LOGGER | JSON log lines in development. | no | @documenso/lib | starts | packages/lib/utils/logger.ts:9 | no |  |  |  |
| NEXT_DEBUG | Every debug message. | no | @documenso/lib | starts, debug | packages/lib/utils/debugger.ts:17 | no |  |  |  |
| NEXT_DEBUG_AUTH | Debug messages of authentication. | no | @documenso/lib | starts, debug | packages/lib/utils/debugger.ts:7 | no |  |  |  |
| NEXT_DEBUG_JOB | Debug messages of the jobs. | no | @documenso/lib | starts, debug | packages/lib/utils/debugger.ts:8 | no |  |  |  |
| NEXT_DEBUG_MIDDLEWARE | Debug messages of the middleware. | no | @documenso/lib | starts, debug | packages/lib/utils/debugger.ts:9 | no |  |  |  |
| DEBUG_PDF_INSERT | Draws debug marks while fields are inserted. | no | @documenso/lib | starts, debug | packages/lib/server-only/pdf/insert-field-in-pdf-v1.ts:46 | no |  |  |  |
| NEXT_PRIVATE_GOOGLE_CLIENT_ID | Client of Google. | no | @documenso/auth, @documenso/lib | starts | packages/auth/server/config.ts:26 | no | sign-in with Google | packages/auth/server/config.ts:26 | `[{"where": "template", "at": ".env.example:17", "how": "empty"}, {"where": "compose", "at": "docker/production/compose.yml:28", "how": "variable"}, {"where": "deployment", "at": "render.yaml:98", "how": "variable"}]` |
| NEXT_PRIVATE_GOOGLE_CLIENT_SECRET | Secret of the Google client. | yes | @documenso/auth, @documenso/lib | starts | packages/auth/server/config.ts:27 | no | sign-in with Google | packages/auth/server/config.ts:27 | `[{"where": "template", "at": ".env.example:18", "how": "empty"}, {"where": "compose", "at": "docker/production/compose.yml:29", "how": "variable"}, {"where": "deployment", "at": "render.yaml:100", "how": "secret"}]` |
| NEXT_PRIVATE_MICROSOFT_CLIENT_ID | Client of Microsoft. | no | @documenso/auth, @documenso/lib | starts | packages/auth/server/config.ts:36 | no | sign-in with Microsoft | packages/auth/server/config.ts:36 | `[{"where": "template", "at": ".env.example:21", "how": "empty"}]` |
| NEXT_PRIVATE_MICROSOFT_CLIENT_SECRET | Secret of the Microsoft client. | yes | @documenso/auth, @documenso/lib | starts | packages/auth/server/config.ts:37 | no | sign-in with Microsoft | packages/auth/server/config.ts:37 | `[{"where": "template", "at": ".env.example:22", "how": "empty"}]` |
| NEXT_PRIVATE_OIDC_WELL_KNOWN | Discovery address of the provider. | no | @documenso/auth, @documenso/lib | starts | packages/auth/server/config.ts:49 | no | sign-in with OpenID Connect | packages/auth/server/config.ts:49 | `[{"where": "template", "at": ".env.example:24", "how": "empty"}]` |
| NEXT_PRIVATE_OIDC_CLIENT_ID | Client at the provider. | no | @documenso/auth, @documenso/lib | starts | packages/auth/server/config.ts:46 | no | sign-in with OpenID Connect | packages/auth/server/config.ts:46 | `[{"where": "template", "at": ".env.example:25", "how": "empty"}]` |
| NEXT_PRIVATE_OIDC_CLIENT_SECRET | Secret of the client. | yes | @documenso/auth, @documenso/lib | starts | packages/auth/server/config.ts:47 | no | sign-in with OpenID Connect | packages/auth/server/config.ts:47 | `[{"where": "template", "at": ".env.example:26", "how": "empty"}]` |
| NEXT_PRIVATE_OIDC_PROVIDER_LABEL | Text of the OpenID Connect button. | no | @documenso/lib | starts | packages/lib/constants/auth.ts:20 | no |  |  | `[{"where": "template", "at": ".env.example:27", "how": "literal"}]` |
| NEXT_PRIVATE_OIDC_SKIP_VERIFY | Skips the e-mail verification of accounts of the provider. | no | @documenso/auth | starts | packages/auth/server/config.ts:50 | no |  |  | `[{"where": "template", "at": ".env.example:28", "how": "empty"}]` |
| NEXT_PRIVATE_OIDC_PROMPT | Prompt parameter of the authorization request. | no | @documenso/auth | starts | packages/auth/server/lib/utils/handle-oauth-authorize-url.ts:70 | no |  |  | `[{"where": "template", "at": ".env.example:32", "how": "literal"}]` |
| NEXT_PUBLIC_DISABLE_SIGNUP | Turns every registration off. | no | @documenso/lib | starts | packages/lib/constants/auth.ts:166 | no |  |  | `[{"where": "template", "at": ".env.example:177", "how": "empty"}, {"where": "compose", "at": "docker/production/compose.yml:61", "how": "variable"}, {"where": "deployment", "at": "render.yaml:156", "how": "variable"}]` |
| NEXT_PUBLIC_DISABLE_EMAIL_PASSWORD_SIGNUP | Turns registration with a password off. | no | @documenso/lib | starts | packages/lib/constants/auth.ts:171 | no |  |  | `[{"where": "template", "at": ".env.example:179", "how": "empty"}, {"where": "compose", "at": "docker/production/compose.yml:62", "how": "variable"}, {"where": "deployment", "at": "render.yaml:158", "how": "variable"}]` |
| NEXT_PUBLIC_DISABLE_GOOGLE_SIGNUP | Turns registration with Google off. | no | @documenso/lib | starts | packages/lib/constants/auth.ts:172 | no |  |  | `[{"where": "template", "at": ".env.example:181", "how": "empty"}, {"where": "compose", "at": "docker/production/compose.yml:63", "how": "variable"}, {"where": "deployment", "at": "render.yaml:160", "how": "variable"}]` |
| NEXT_PUBLIC_DISABLE_MICROSOFT_SIGNUP | Turns registration with Microsoft off. | no | @documenso/lib | starts | packages/lib/constants/auth.ts:173 | no |  |  | `[{"where": "template", "at": ".env.example:183", "how": "empty"}, {"where": "compose", "at": "docker/production/compose.yml:64", "how": "variable"}, {"where": "deployment", "at": "render.yaml:162", "how": "variable"}]` |
| NEXT_PUBLIC_DISABLE_OIDC_SIGNUP | Turns registration with OpenID Connect off. | no | @documenso/lib | starts | packages/lib/constants/auth.ts:174 | no |  |  | `[{"where": "template", "at": ".env.example:185", "how": "empty"}, {"where": "compose", "at": "docker/production/compose.yml:65", "how": "variable"}, {"where": "deployment", "at": "render.yaml:164", "how": "variable"}]` |
| NEXT_PRIVATE_ALLOWED_SIGNUP_DOMAINS | E-mail domains that may register. | no | @documenso/lib | starts | packages/lib/constants/auth.ts:81 | no |  |  | `[{"where": "template", "at": ".env.example:187", "how": "empty"}, {"where": "compose", "at": "docker/production/compose.yml:66", "how": "variable"}]` |
| NEXT_PUBLIC_DISABLE_SIGNIN | Turns every sign-in off. | no | @documenso/lib | starts | packages/lib/constants/auth.ts:181 | no |  |  | `[{"where": "template", "at": ".env.example:189", "how": "empty"}, {"where": "compose", "at": "docker/production/compose.yml:67", "how": "variable"}, {"where": "deployment", "at": "render.yaml:166", "how": "variable"}]` |
| NEXT_PUBLIC_DISABLE_EMAIL_PASSWORD_SIGNIN | Turns sign-in with a password off. | no | @documenso/lib | starts | packages/lib/constants/auth.ts:194 | no |  |  | `[{"where": "template", "at": ".env.example:191", "how": "empty"}, {"where": "compose", "at": "docker/production/compose.yml:68", "how": "variable"}, {"where": "deployment", "at": "render.yaml:168", "how": "variable"}]` |
| NEXT_PUBLIC_DISABLE_GOOGLE_SIGNIN | Hides sign-in with Google. | no | @documenso/lib | starts | packages/lib/constants/auth.ts:195 | no |  |  | `[{"where": "template", "at": ".env.example:193", "how": "empty"}, {"where": "compose", "at": "docker/production/compose.yml:69", "how": "variable"}, {"where": "deployment", "at": "render.yaml:170", "how": "variable"}]` |
| NEXT_PUBLIC_DISABLE_MICROSOFT_SIGNIN | Hides sign-in with Microsoft. | no | @documenso/lib | starts | packages/lib/constants/auth.ts:196 | no |  |  | `[{"where": "template", "at": ".env.example:195", "how": "empty"}, {"where": "compose", "at": "docker/production/compose.yml:70", "how": "variable"}, {"where": "deployment", "at": "render.yaml:172", "how": "variable"}]` |
| NEXT_PUBLIC_DISABLE_OIDC_SIGNIN | Hides sign-in with OpenID Connect. | no | @documenso/lib | starts | packages/lib/constants/auth.ts:197 | no |  |  | `[{"where": "template", "at": ".env.example:197", "how": "empty"}, {"where": "compose", "at": "docker/production/compose.yml:71", "how": "variable"}, {"where": "deployment", "at": "render.yaml:174", "how": "variable"}]` |
| NEXT_PUBLIC_DISABLE_OIDC_AUTO_REDIRECT | Keeps the sign-in page when OpenID Connect is the only way. | no | @documenso/lib | starts | packages/lib/constants/auth.ts:28 | no |  |  | `[{"where": "template", "at": ".env.example:201", "how": "empty"}, {"where": "compose", "at": "docker/production/compose.yml:72", "how": "variable"}, {"where": "deployment", "at": "render.yaml:176", "how": "variable"}]` |
| NEXT_PUBLIC_TURNSTILE_SITE_KEY | Public key of the captcha widget. | no | @documenso/remix | starts | apps/remix/app/components/forms/signin.tsx:98 | no | captcha |  | `[{"where": "template", "at": ".env.example:224", "how": "empty"}]` |
| NEXT_PRIVATE_TURNSTILE_SECRET_KEY | Key that verifies the captcha. | yes | @documenso/lib | starts | packages/lib/server-only/captcha/verify-captcha.ts:28 | no | captcha |  | `[{"where": "template", "at": ".env.example:226", "how": "empty"}]` |
| NEXT_PRIVATE_WEBHOOK_SSRF_BYPASS_HOSTS | Private hosts webhooks may reach. | no | @documenso/lib | starts | packages/lib/server-only/webhooks/assert-webhook-url.ts:37 | no |  | packages/lib/server-only/webhooks/assert-webhook-url.ts:37 | `[{"where": "template", "at": ".env.example:39", "how": "empty"}]` |
| NEXT_PRIVATE_SIGNING_TRANSPORT | How documents are signed: local, gcloud-hsm or csc. | no | @documenso/lib | starts | packages/lib/constants/app.ts:105 | no |  | packages/lib/constants/app.ts:105 | `[{"where": "template", "at": ".env.example:52", "how": "literal"}, {"where": "deployment", "at": "render.yaml:104", "how": "variable"}]` |
| NEXT_PRIVATE_SIGNING_PASSPHRASE | Passphrase of the local certificate. | yes | @documenso/signing | starts | packages/signing/transports/local.ts:38 | no |  | packages/signing/transports/local.ts:38 | `[{"where": "template", "at": ".env.example:54", "how": "empty"}, {"where": "compose", "at": "docker/production/compose.yml:74", "how": "variable"}, {"where": "deployment", "at": "render.yaml:106", "how": "secret"}]` |
| NEXT_PRIVATE_SIGNING_LOCAL_FILE_PATH | Path of the local certificate. | no | @documenso/signing | starts, tests | packages/signing/transports/local.ts:12 | no | document signing in production | docker/start.sh:9 | `[{"where": "template", "at": ".env.example:56", "how": "empty"}, {"where": "ci", "at": ".github/workflows/e2e-tests.yml:89", "how": "literal"}, {"where": "compose", "at": "docker/production/compose.yml:73", "how": "variable"}, {"where": "compose", "at": "docker/testing/compose.yml:50", "how": "literal"}, {"where": "deployment", "at": "render.yaml:108", "how": "variable"}]` |
| NEXT_PRIVATE_SIGNING_LOCAL_FILE_CONTENTS | Contents of the local certificate. | yes | @documenso/signing | starts | packages/signing/transports/local.ts:6 | no | document signing in production |  | `[{"where": "template", "at": ".env.example:58", "how": "empty"}, {"where": "deployment", "at": "render.yaml:110", "how": "secret"}]` |
| NEXT_PRIVATE_SIGNING_GCLOUD_HSM_KEY_PATH | Name of the key in Cloud KMS. | no | @documenso/signing | starts | packages/signing/transports/google-cloud.ts:47 | no | signing with Cloud KMS |  | `[{"where": "template", "at": ".env.example:60", "how": "empty"}, {"where": "deployment", "at": "render.yaml:112", "how": "variable"}]` |
| NEXT_PRIVATE_SIGNING_GCLOUD_HSM_PUBLIC_CRT_FILE_PATH | Path of the public certificate. | no | @documenso/signing | starts | packages/signing/transports/google-cloud.ts:20 | no | signing with Cloud KMS |  | `[{"where": "template", "at": ".env.example:62", "how": "empty"}, {"where": "deployment", "at": "render.yaml:114", "how": "variable"}]` |
| NEXT_PRIVATE_SIGNING_GCLOUD_HSM_PUBLIC_CRT_FILE_CONTENTS | Contents of the public certificate. | no | @documenso/signing | starts | packages/signing/transports/google-cloud.ts:19 | no | signing with Cloud KMS |  | `[{"where": "template", "at": ".env.example:64", "how": "empty"}, {"where": "deployment", "at": "render.yaml:116", "how": "variable"}]` |
| NEXT_PRIVATE_SIGNING_GCLOUD_APPLICATION_CREDENTIALS_CONTENTS | Credentials of Google Cloud, written to a file at start. | yes | @documenso/signing | starts | packages/signing/transports/google-cloud.ts:54 | no | signing with Cloud KMS |  | `[{"where": "template", "at": ".env.example:66", "how": "empty"}, {"where": "deployment", "at": "render.yaml:118", "how": "secret"}]` |
| GOOGLE_APPLICATION_CREDENTIALS | Path of the Google Cloud credentials file. | no | @documenso/signing | starts | packages/signing/transports/google-cloud.ts:53 | no | signing with Cloud KMS |  |  |
| NEXT_PRIVATE_SIGNING_GCLOUD_HSM_CERT_CHAIN_FILE_PATH | Path of the certificate chain. | no | @documenso/signing | starts | packages/signing/transports/google-cloud.ts:8 | no | signing with Cloud KMS |  | `[{"where": "template", "at": ".env.example:68", "how": "empty"}, {"where": "deployment", "at": "render.yaml:120", "how": "variable"}]` |
| NEXT_PRIVATE_SIGNING_GCLOUD_HSM_CERT_CHAIN_CONTENTS | Contents of the certificate chain. | no | @documenso/signing | starts | packages/signing/transports/google-cloud.ts:7 | no | signing with Cloud KMS |  | `[{"where": "template", "at": ".env.example:70", "how": "empty"}, {"where": "deployment", "at": "render.yaml:122", "how": "variable"}]` |
| NEXT_PRIVATE_SIGNING_GCLOUD_HSM_SECRET_MANAGER_CERT_PATH | Name of the certificate in Cloud Secret Manager. | no | @documenso/signing | starts | packages/signing/transports/google-cloud.ts:31 | no | signing with Cloud KMS |  | `[{"where": "template", "at": ".env.example:72", "how": "empty"}, {"where": "deployment", "at": "render.yaml:124", "how": "variable"}]` |
| NEXT_PRIVATE_SIGNING_CSC_PROVIDER_BASE_URL | Address of the trust service provider. | no | @documenso/ee | starts | packages/ee/server-only/signing/csc/transport.ts:109 | no | remote qualified signing |  | `[{"where": "template", "at": ".env.example:74", "how": "empty"}]` |
| NEXT_PRIVATE_SIGNING_CSC_OAUTH_CLIENT_ID | Client at the trust service provider. | no | @documenso/ee | starts | packages/ee/server-only/signing/csc/transport.ts:110 | no | remote qualified signing |  | `[{"where": "template", "at": ".env.example:76", "how": "empty"}]` |
| NEXT_PRIVATE_SIGNING_CSC_OAUTH_CLIENT_SECRET | Secret of the client at the trust service provider. | yes | @documenso/ee | starts | packages/ee/server-only/signing/csc/transport.ts:111 | no | remote qualified signing |  | `[{"where": "template", "at": ".env.example:78", "how": "empty"}]` |
| NEXT_PRIVATE_SIGNING_CSC_SIGNATURE_LEVEL | Default signature level, AES or QES. | no | @documenso/lib | starts | packages/lib/constants/app.ts:143 | no |  |  | `[{"where": "template", "at": ".env.example:80", "how": "empty"}]` |
| NEXT_PRIVATE_SIGNING_TIMESTAMP_AUTHORITY | Addresses of the timestamp authorities. | no | @documenso/lib | starts | packages/lib/constants/app.ts:102 | no | timestamps and long-term validation |  | `[{"where": "template", "at": ".env.example:82", "how": "empty"}, {"where": "deployment", "at": "render.yaml:126", "how": "variable"}]` |
| NEXT_PRIVATE_SIGNING_REASON | Reason written in the signature. | no | @documenso/lib | starts | packages/lib/constants/app.ts:103 | no |  | packages/lib/constants/app.ts:103 | `[{"where": "template", "at": ".env.example:84", "how": "empty"}]` |
| NEXT_PUBLIC_SIGNING_CONTACT_INFO | Contact written in the signature. | no | @documenso/lib | starts | packages/lib/constants/app.ts:46 | no |  | packages/lib/constants/app.ts:46 | `[{"where": "template", "at": ".env.example:86", "how": "empty"}, {"where": "deployment", "at": "render.yaml:128", "how": "variable"}]` |
| NEXT_PRIVATE_USE_LEGACY_SIGNING_SUBFILTER | Older format of the signature. | no | @documenso/lib | starts | packages/lib/constants/app.ts:57 | no |  |  | `[{"where": "template", "at": ".env.example:88", "how": "empty"}, {"where": "deployment", "at": "render.yaml:130", "how": "variable"}]` |
| NEXT_PRIVATE_USE_PLAYWRIGHT_PDF | Prints certificate and audit log with a browser. | no | @documenso/lib | starts | packages/lib/constants/app.ts:100 | no | certificates printed by a browser |  |  |
| NEXT_PRIVATE_BROWSERLESS_URL | Address of the remote browser, which may carry a token. | yes | @documenso/lib | starts | packages/lib/server-only/htmltopdf/get-certificate-pdf.ts:32 | no | remote browser for certificates |  |  |
| NEXT_PUBLIC_USE_INTERNAL_URL_BROWSERLESS | Which address of the app the browser opens. | no | @documenso/lib | starts | packages/lib/constants/app.ts:77 | no |  |  | `[{"where": "template", "at": ".env.example:203", "how": "literal"}, {"where": "compose", "at": "docker/production/compose.yml:75", "how": "variable"}, {"where": "deployment", "at": "render.yaml:178", "how": "variable"}]` |
| PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH | Path of a local Chromium. | no | @documenso/lib | starts | packages/lib/server-only/htmltopdf/get-certificate-pdf.ts:40 | no |  |  |  |
| NEXT_PUBLIC_UPLOAD_TRANSPORT | Where files are kept: database, s3 or azure-blob. | no | @documenso/lib, @documenso/api, @documenso/trpc | starts | packages/lib/universal/upload/put-file.server.ts:91 | no |  |  | `[{"where": "template", "at": ".env.example:92", "how": "literal"}, {"where": "compose", "at": "docker/production/compose.yml:34", "how": "variable"}, {"where": "compose", "at": "docker/testing/compose.yml:42", "how": "literal"}, {"where": "deployment", "at": "render.yaml:76", "how": "literal"}]` |
| NEXT_PRIVATE_UPLOAD_ENDPOINT | Address of an S3-compatible service. | no | @documenso/lib | starts | packages/lib/universal/upload/providers/s3-provider.ts:17 | no | storage on S3 |  | `[{"where": "template", "at": ".env.example:94", "how": "empty"}, {"where": "compose", "at": "docker/production/compose.yml:35", "how": "variable"}, {"where": "deployment", "at": "render.yaml:78", "how": "variable"}]` |
| NEXT_PRIVATE_UPLOAD_FORCE_PATH_STYLE | Path-style addresses of the bucket. | no | @documenso/lib | starts | packages/lib/universal/upload/providers/s3-provider.ts:18 | no | storage on S3 |  | `[{"where": "template", "at": ".env.example:97", "how": "literal"}, {"where": "compose", "at": "docker/production/compose.yml:36", "how": "variable"}, {"where": "deployment", "at": "render.yaml:80", "how": "variable"}]` |
| NEXT_PRIVATE_UPLOAD_REGION | Region of the bucket. | no | @documenso/lib | starts | packages/lib/universal/upload/providers/s3-provider.ts:19 | no | storage on S3 | packages/lib/universal/upload/providers/s3-provider.ts:19 | `[{"where": "template", "at": ".env.example:99", "how": "literal"}, {"where": "compose", "at": "docker/production/compose.yml:37", "how": "variable"}, {"where": "deployment", "at": "render.yaml:82", "how": "variable"}]` |
| NEXT_PRIVATE_UPLOAD_BUCKET | Name of the bucket. | no | @documenso/lib | starts | packages/lib/universal/upload/providers/s3-provider.ts:53 | no | storage on S3 |  | `[{"where": "template", "at": ".env.example:101", "how": "empty"}, {"where": "compose", "at": "docker/production/compose.yml:38", "how": "variable"}, {"where": "deployment", "at": "render.yaml:84", "how": "variable"}]` |
| NEXT_PRIVATE_UPLOAD_ACCESS_KEY_ID | Key id of the storage. | yes | @documenso/lib | starts | packages/lib/universal/upload/providers/s3-provider.ts:14 | no | storage on S3 |  | `[{"where": "template", "at": ".env.example:103", "how": "empty"}, {"where": "compose", "at": "docker/production/compose.yml:39", "how": "variable"}, {"where": "deployment", "at": "render.yaml:86", "how": "secret"}]` |
| NEXT_PRIVATE_UPLOAD_SECRET_ACCESS_KEY | Secret key of the storage. | yes | @documenso/lib | starts | packages/lib/universal/upload/providers/s3-provider.ts:14 | no | storage on S3 |  | `[{"where": "template", "at": ".env.example:105", "how": "empty"}, {"where": "compose", "at": "docker/production/compose.yml:40", "how": "variable"}, {"where": "deployment", "at": "render.yaml:88", "how": "secret"}]` |
| NEXT_PRIVATE_UPLOAD_DISTRIBUTION_DOMAIN | Domain of the distribution. | no | @documenso/lib | starts | packages/lib/universal/upload/providers/s3-provider.ts:75 | no | delivery by CloudFront |  |  |
| NEXT_PRIVATE_UPLOAD_DISTRIBUTION_KEY_ID | Id of the key pair of the distribution. | no | @documenso/lib | starts | packages/lib/universal/upload/providers/s3-provider.ts:82 | no | delivery by CloudFront |  |  |
| NEXT_PRIVATE_UPLOAD_DISTRIBUTION_KEY_CONTENTS | Private key that signs the addresses. | yes | @documenso/lib | starts | packages/lib/universal/upload/providers/s3-provider.ts:83 | no | delivery by CloudFront |  |  |
| NEXT_PRIVATE_UPLOAD_AZURE_ACCOUNT_NAME | Storage account. | no | @documenso/lib | starts | packages/lib/universal/upload/providers/azure-blob-provider.ts:21 | no | storage on Azure |  |  |
| NEXT_PRIVATE_UPLOAD_AZURE_ACCOUNT_KEY | Key of the storage account. | yes | @documenso/lib | starts | packages/lib/universal/upload/providers/azure-blob-provider.ts:22 | no | storage on Azure |  |  |
| NEXT_PRIVATE_UPLOAD_AZURE_CONTAINER | Container of the storage account. | no | @documenso/lib | starts | packages/lib/universal/upload/providers/azure-blob-provider.ts:23 | no | storage on Azure |  |  |
| NEXT_PRIVATE_UPLOAD_AZURE_ENDPOINT | Other address of the storage account. | no | @documenso/lib | starts | packages/lib/universal/upload/providers/azure-blob-provider.ts:27 | no | storage on Azure |  |  |
| NEXT_PRIVATE_SMTP_TRANSPORT | How e-mail leaves. | no | @documenso/email | starts | packages/email/mailer.ts:54 | no |  | packages/email/mailer.ts:54 | `[{"where": "template", "at": ".env.example:109", "how": "literal"}, {"where": "compose", "at": "docker/production/compose.yml:41", "how": "variable"}, {"where": "compose", "at": "docker/testing/compose.yml:43", "how": "literal"}, {"where": "deployment", "at": "render.yaml:48", "how": "literal"}]` |
| NEXT_PRIVATE_SMTP_HOST | Host of the mail server. | no | @documenso/email | starts | packages/email/mailer.ts:94 | no | outgoing e-mail | packages/email/mailer.ts:94 | `[{"where": "template", "at": ".env.example:111", "how": "literal"}, {"where": "compose", "at": "docker/production/compose.yml:42", "how": "variable"}, {"where": "compose", "at": "docker/testing/compose.yml:44", "how": "literal"}, {"where": "deployment", "at": "render.yaml:50", "how": "variable"}]` |
| NEXT_PRIVATE_SMTP_PORT | Port of the mail server. | no | @documenso/email | starts | packages/email/mailer.ts:95 | no | outgoing e-mail | packages/email/mailer.ts:95 | `[{"where": "template", "at": ".env.example:113", "how": "literal"}, {"where": "compose", "at": "docker/production/compose.yml:43", "how": "variable"}, {"where": "compose", "at": "docker/testing/compose.yml:45", "how": "literal"}, {"where": "deployment", "at": "render.yaml:52", "how": "variable"}]` |
| NEXT_PRIVATE_SMTP_USERNAME | User of the mail server. | no | @documenso/email | starts | packages/email/mailer.ts:98 | no | outgoing e-mail |  | `[{"where": "template", "at": ".env.example:115", "how": "literal"}, {"where": "compose", "at": "docker/production/compose.yml:44", "how": "variable"}, {"where": "compose", "at": "docker/testing/compose.yml:46", "how": "literal"}, {"where": "deployment", "at": "render.yaml:54", "how": "variable"}]` |
| NEXT_PRIVATE_SMTP_PASSWORD | Password of the mail server. | yes | @documenso/email | starts | packages/email/mailer.ts:101 | no | outgoing e-mail | packages/email/mailer.ts:101 | `[{"where": "template", "at": ".env.example:117", "how": "literal"}, {"where": "compose", "at": "docker/production/compose.yml:45", "how": "variable"}, {"where": "compose", "at": "docker/testing/compose.yml:47", "how": "literal"}, {"where": "deployment", "at": "render.yaml:56", "how": "secret"}]` |
| NEXT_PRIVATE_SMTP_APIKEY_USER | User of the smtp-api transport. | no | @documenso/email | starts | packages/email/mailer.ts:87 | no | outgoing e-mail by an API key | packages/email/mailer.ts:87 | `[{"where": "template", "at": ".env.example:119", "how": "empty"}, {"where": "compose", "at": "docker/production/compose.yml:46", "how": "variable"}, {"where": "deployment", "at": "render.yaml:134", "how": "variable"}]` |
| NEXT_PRIVATE_SMTP_APIKEY | Key of the smtp-api transport. | yes | @documenso/email | starts | packages/email/mailer.ts:88 | no | outgoing e-mail by an API key | packages/email/mailer.ts:88 | `[{"where": "template", "at": ".env.example:121", "how": "empty"}, {"where": "compose", "at": "docker/production/compose.yml:47", "how": "variable"}, {"where": "deployment", "at": "render.yaml:136", "how": "secret"}]` |
| NEXT_PRIVATE_SMTP_SECURE | Forces TLS. | no | @documenso/email | starts | packages/email/mailer.ts:96 | no |  |  | `[{"where": "template", "at": ".env.example:123", "how": "empty"}, {"where": "compose", "at": "docker/production/compose.yml:48", "how": "variable"}, {"where": "deployment", "at": "render.yaml:138", "how": "variable"}]` |
| NEXT_PRIVATE_SMTP_UNSAFE_IGNORE_TLS | Ignores TLS. | no | @documenso/email | starts | packages/email/mailer.ts:97 | no |  |  | `[{"where": "template", "at": ".env.example:125", "how": "empty"}, {"where": "compose", "at": "docker/production/compose.yml:49", "how": "variable"}]` |
| NEXT_PRIVATE_SMTP_FROM_NAME | Name of the sender. | no | @documenso/lib | starts | packages/lib/constants/email.ts:4 | no |  | packages/lib/constants/email.ts:4 | `[{"where": "template", "at": ".env.example:127", "how": "literal"}, {"where": "compose", "at": "docker/production/compose.yml:50", "how": "variable"}, {"where": "compose", "at": "docker/testing/compose.yml:48", "how": "literal"}, {"where": "deployment", "at": "render.yaml:58", "how": "variable"}]` |
| NEXT_PRIVATE_SMTP_FROM_ADDRESS | Address of the sender. | no | @documenso/lib | starts | packages/lib/constants/email.ts:3 | no |  | packages/lib/constants/email.ts:3 | `[{"where": "template", "at": ".env.example:129", "how": "literal"}, {"where": "compose", "at": "docker/production/compose.yml:51", "how": "variable"}, {"where": "compose", "at": "docker/testing/compose.yml:49", "how": "literal"}, {"where": "deployment", "at": "render.yaml:60", "how": "variable"}]` |
| NEXT_PRIVATE_SMTP_SERVICE | Known service of Nodemailer. | no | @documenso/email | starts | packages/email/mailer.ts:104 | no |  |  | `[{"where": "template", "at": ".env.example:131", "how": "empty"}, {"where": "compose", "at": "docker/production/compose.yml:52", "how": "variable"}]` |
| NEXT_PRIVATE_RESEND_API_KEY | Key of Resend. | yes | @documenso/email | starts | packages/email/mailer.ts:66 | no | outgoing e-mail by Resend |  | `[{"where": "template", "at": ".env.example:133", "how": "empty"}, {"where": "compose", "at": "docker/production/compose.yml:53", "how": "variable"}, {"where": "deployment", "at": "render.yaml:140", "how": "secret"}]` |
| NEXT_PRIVATE_MAILCHANNELS_API_KEY | Key of MailChannels. | yes | @documenso/email | starts | packages/email/mailer.ts:59 | no | outgoing e-mail by MailChannels |  | `[{"where": "template", "at": ".env.example:135", "how": "empty"}, {"where": "compose", "at": "docker/production/compose.yml:54", "how": "variable"}, {"where": "deployment", "at": "render.yaml:142", "how": "secret"}]` |
| NEXT_PRIVATE_MAILCHANNELS_ENDPOINT | Other address of MailChannels. | no | @documenso/email | starts | packages/email/mailer.ts:60 | no | outgoing e-mail by MailChannels | packages/email/transports/mailchannels.ts:40 | `[{"where": "template", "at": ".env.example:137", "how": "empty"}, {"where": "compose", "at": "docker/production/compose.yml:55", "how": "variable"}, {"where": "deployment", "at": "render.yaml:144", "how": "variable"}]` |
| NEXT_PRIVATE_MAILCHANNELS_DKIM_DOMAIN | Domain of the DKIM signature. | no | @documenso/email | starts | packages/email/transports/mailchannels.ts:85 | no | DKIM of MailChannels |  | `[{"where": "template", "at": ".env.example:139", "how": "empty"}, {"where": "compose", "at": "docker/production/compose.yml:56", "how": "variable"}, {"where": "deployment", "at": "render.yaml:146", "how": "variable"}]` |
| NEXT_PRIVATE_MAILCHANNELS_DKIM_SELECTOR | Selector of the DKIM signature. | no | @documenso/email | starts | packages/email/transports/mailchannels.ts:86 | no | DKIM of MailChannels |  | `[{"where": "template", "at": ".env.example:141", "how": "empty"}, {"where": "compose", "at": "docker/production/compose.yml:57", "how": "variable"}, {"where": "deployment", "at": "render.yaml:148", "how": "variable"}]` |
| NEXT_PRIVATE_MAILCHANNELS_DKIM_PRIVATE_KEY | Private key of the DKIM signature. | yes | @documenso/email | starts | packages/email/transports/mailchannels.ts:87 | no | DKIM of MailChannels |  | `[{"where": "template", "at": ".env.example:143", "how": "empty"}, {"where": "compose", "at": "docker/production/compose.yml:58", "how": "variable"}, {"where": "deployment", "at": "render.yaml:150", "how": "secret"}]` |
| NEXT_PUBLIC_DOCUMENT_SIZE_UPLOAD_LIMIT | Largest document in MB. | no | @documenso/lib | starts | packages/lib/constants/app.ts:5 | no |  | packages/lib/constants/app.ts:5 | `[{"where": "template", "at": ".env.example:145", "how": "literal"}, {"where": "compose", "at": "docker/production/compose.yml:59", "how": "variable"}, {"where": "deployment", "at": "render.yaml:152", "how": "variable"}]` |
| NEXT_PUBLIC_CONTENT_IMAGE_SIZE_UPLOAD_LIMIT | Largest content image in MB. | no | @documenso/lib | starts | packages/lib/constants/envelope-content.ts:3 | no |  | packages/lib/constants/envelope-content.ts:3 |  |
| NEXT_PRIVATE_SES_ACCESS_KEY_ID | Key id of SES. | yes | @documenso/ee | starts | packages/ee/server-only/lib/create-email-domain.ts:14 | no | sender domains |  | `[{"where": "template", "at": ".env.example:149", "how": "empty"}]` |
| NEXT_PRIVATE_SES_SECRET_ACCESS_KEY | Secret key of SES. | yes | @documenso/ee | starts | packages/ee/server-only/lib/create-email-domain.ts:15 | no | sender domains |  | `[{"where": "template", "at": ".env.example:150", "how": "empty"}]` |
| NEXT_PRIVATE_SES_REGION | Region of SES. | no | @documenso/ee | starts | packages/ee/server-only/lib/create-email-domain.ts:16 | no | sender domains |  | `[{"where": "template", "at": ".env.example:151", "how": "empty"}]` |
| NEXT_PUBLIC_FEATURE_BILLING_ENABLED | Turns billing on. | no | @documenso/lib, @documenso/remix | starts | packages/lib/constants/app.ts:62 | no | billing |  | `[{"where": "template", "at": ".env.example:172", "how": "empty"}, {"where": "deployment", "at": "render.yaml:72", "how": "variable"}]` |
| NEXT_PRIVATE_STRIPE_API_KEY | Key of Stripe. | yes | @documenso/lib, @documenso/remix | starts | packages/lib/server-only/stripe/index.ts:6 | no | billing | packages/lib/server-only/stripe/index.ts:6 | `[{"where": "template", "at": ".env.example:154", "how": "empty"}, {"where": "deployment", "at": "render.yaml:64", "how": "secret"}]` |
| NEXT_PRIVATE_STRIPE_WEBHOOK_SECRET | Verifies the events of Stripe. | yes | @documenso/ee, @documenso/remix | starts | packages/ee/server-only/stripe/webhook/handler.ts:31 | no | billing |  | `[{"where": "template", "at": ".env.example:155", "how": "empty"}, {"where": "deployment", "at": "render.yaml:66", "how": "secret"}]` |
| NEXT_PRIVATE_JOBS_PROVIDER | Job provider: local, inngest or bullmq. | no | @documenso/lib | starts | packages/lib/jobs/client/client.ts:14 | no |  | packages/lib/jobs/client/client.ts:17 | `[{"where": "template", "at": ".env.example:159", "how": "literal"}]` |
| NEXT_PRIVATE_REDIS_URL | Address of Redis. | yes | @documenso/lib | starts | packages/lib/jobs/client/bullmq.ts:41 | no | jobs on BullMQ |  | `[{"where": "template", "at": ".env.example:162", "how": "literal"}]` |
| NEXT_PRIVATE_REDIS_PREFIX | Prefix of the queue keys. | no | @documenso/lib | starts | packages/lib/jobs/client/bullmq.ts:47 | no | jobs on BullMQ | packages/lib/jobs/client/bullmq.ts:47 | `[{"where": "template", "at": ".env.example:164", "how": "literal"}]` |
| NEXT_PRIVATE_BULLMQ_CONCURRENCY | Jobs run at once. | no | @documenso/lib | starts | packages/lib/jobs/client/bullmq.ts:58 | no | jobs on BullMQ | packages/lib/jobs/client/bullmq.ts:23 | `[{"where": "template", "at": ".env.example:166", "how": "literal"}]` |
| NEXT_PRIVATE_INNGEST_APP_ID | Name of the app at Inngest. | no | @documenso/lib | starts | packages/lib/jobs/client/inngest.ts:25 | no | jobs on Inngest | packages/lib/jobs/client/inngest.ts:25 |  |
| INNGEST_EVENT_KEY | Key that sends events to Inngest. | yes | @documenso/lib | starts | packages/lib/jobs/client/inngest.ts:26 | no | jobs on Inngest |  |  |
| NEXT_PRIVATE_INNGEST_EVENT_KEY | Key that sends events to Inngest, when the other is missing. | yes | @documenso/lib | starts | packages/lib/jobs/client/inngest.ts:26 | no | jobs on Inngest |  | `[{"where": "template", "at": ".env.example:160", "how": "empty"}]` |
| NEXT_PUBLIC_POSTHOG_KEY | Public key of PostHog. | no | @documenso/lib | starts | packages/lib/constants/feature-flags.ts:5 | no | product analytics |  | `[{"where": "template", "at": ".env.example:170", "how": "empty"}, {"where": "compose", "at": "docker/production/compose.yml:60", "how": "variable"}, {"where": "deployment", "at": "render.yaml:70", "how": "variable"}]` |
| NEXT_PRIVATE_TELEMETRY_KEY | Key of the telemetry project. | yes | @documenso/lib | starts, builds, release | packages/lib/server-only/telemetry/telemetry-client.ts:15 | no | telemetry | docker/Dockerfile:63 | `[{"where": "dockerfile", "at": "docker/Dockerfile:63", "how": "empty"}, {"where": "ci", "at": ".github/workflows/publish.yml:47", "how": "secret"}]` |
| NEXT_PRIVATE_TELEMETRY_HOST | Address of the telemetry project. | no | @documenso/lib | starts, builds, release | packages/lib/server-only/telemetry/telemetry-client.ts:16 | no | telemetry | docker/Dockerfile:66 | `[{"where": "dockerfile", "at": "docker/Dockerfile:66", "how": "empty"}, {"where": "ci", "at": ".github/workflows/publish.yml:48", "how": "secret"}]` |
| DOCUMENSO_DISABLE_TELEMETRY | Turns the telemetry off. | no | @documenso/lib | starts | packages/lib/server-only/telemetry/telemetry-client.ts:17 | no |  |  | `[{"where": "template", "at": ".env.example:209", "how": "empty"}]` |
| NEXT_PRIVATE_DOCUMENSO_LICENSE_KEY | Enterprise licence. | yes | @documenso/lib | starts | packages/lib/server-only/license/license-client.ts:18 | no | enterprise features |  | `[{"where": "template", "at": ".env.example:2", "how": "empty"}]` |
| INTERNAL_OVERRIDE_LICENSE_SERVER_URL | Other address of the licence server. | no | @documenso/lib | starts | packages/lib/server-only/license/license-client.ts:19 | no |  | packages/lib/server-only/license/license-client.ts:19 |  |
| NEXT_PRIVATE_SHOW_NEW_ACCOUNT_EMAIL_WARNING | Warning on e-mails of new accounts. | no | @documenso/lib | starts | packages/lib/utils/sender-trust.ts:21 | no |  |  | `[{"where": "template", "at": ".env.example:175", "how": "empty"}]` |
| NEXT_PUBLIC_IS_DOCUMENSO_CLOUD | Behaviour of the hosted service. | no | @documenso/lib | starts | packages/lib/constants/app.ts:70 | no |  |  |  |
| NEXT_PUBLIC_SUPPORT_EMAIL | Address of support. | no | @documenso/lib | starts | packages/lib/constants/app.ts:75 | no |  | packages/lib/constants/app.ts:75 |  |
| NEXT_PUBLIC_TERMS_OF_SERVICE_URL | Link to the terms. | no | @documenso/lib | starts | packages/lib/constants/app.ts:49 | no |  |  |  |
| NEXT_PUBLIC_PRIVACY_POLICY_URL | Link to the privacy policy. | no | @documenso/lib | starts | packages/lib/constants/app.ts:52 | no |  |  |  |
| NEXT_PUBLIC_IMPRINT_URL | Link to the imprint. | no | @documenso/lib | starts | packages/lib/constants/app.ts:54 | no |  |  |  |
| NEXT_PRIVATE_DELETED_SERVICE_ACCOUNT_EMAIL | Address of the account that keeps documents of deleted users. | no | @documenso/lib | starts | packages/lib/server-only/user/service-accounts/deleted-account.ts:8 | no |  | packages/lib/server-only/user/service-accounts/deleted-account.ts:13 |  |
| NEXT_PRIVATE_LEGACY_SERVICE_ACCOUNT_EMAIL | Address of the older service account. | no | @documenso/lib | starts | packages/lib/server-only/user/service-accounts/legacy-service-account.ts:8 | no |  | packages/lib/server-only/user/service-accounts/legacy-service-account.ts:13 |  |
| GOOGLE_VERTEX_PROJECT_ID | Google Cloud project of Vertex AI. | no | @documenso/lib | starts | packages/lib/server-only/ai/google.ts:6 | no | AI detection |  | `[{"where": "template", "at": ".env.example:213", "how": "empty"}]` |
| GOOGLE_VERTEX_LOCATION | Region of Vertex AI. | no | @documenso/lib | starts | packages/lib/server-only/ai/google.ts:7 | no | AI detection | packages/lib/server-only/ai/google.ts:7 | `[{"where": "template", "at": ".env.example:215", "how": "literal"}]` |
| GOOGLE_VERTEX_API_KEY | Key of Vertex AI. | yes | @documenso/lib | starts | packages/lib/server-only/ai/google.ts:8 | no | AI detection |  | `[{"where": "template", "at": ".env.example:218", "how": "empty"}]` |
| NEXT_PRIVATE_PLAIN_API_KEY | Key of Plain. | yes | @documenso/lib | starts | packages/lib/plain/client.ts:5 | no | support tickets | packages/lib/plain/client.ts:5 | `[{"where": "template", "at": ".env.example:240", "how": "empty"}]` |
| NEXT_PRIVATE_DOCUMENT_CONVERSION_URL | Address of Gotenberg. | no | @documenso/lib | starts | packages/lib/constants/document-conversion.ts:30 | no | DOCX upload |  | `[{"where": "template", "at": ".env.example:246", "how": "literal"}]` |
| NEXT_PRIVATE_DOCUMENT_CONVERSION_TIMEOUT_MS | Time limit of a conversion. | no | @documenso/lib | starts | packages/lib/constants/document-conversion.ts:58 | no | DOCX upload |  | `[{"where": "template", "at": ".env.example:249", "how": "literal"}]` |
| NEXT_PRIVATE_DOCUMENT_CONVERSION_USERNAME | User of Gotenberg. | no | @documenso/lib | starts | packages/lib/constants/document-conversion.ts:41 | no | DOCX upload |  | `[{"where": "template", "at": ".env.example:253", "how": "literal"}]` |
| NEXT_PRIVATE_DOCUMENT_CONVERSION_PASSWORD | Password of Gotenberg. | yes | @documenso/lib | starts | packages/lib/constants/document-conversion.ts:42 | no | DOCX upload |  | `[{"where": "template", "at": ".env.example:254", "how": "literal"}]` |
| GOTENBERG_API_BASIC_AUTH_USERNAME | User the Gotenberg container asks for. | no |  | prepares | docker/development/compose.yml:50 | yes |  |  | `[{"where": "compose", "at": "docker/development/compose.yml:50", "how": "literal"}]` |
| GOTENBERG_API_BASIC_AUTH_PASSWORD | Password the Gotenberg container asks for. | yes |  | prepares | docker/development/compose.yml:51 | yes |  |  | `[{"where": "compose", "at": "docker/development/compose.yml:51", "how": "literal"}]` |
| PLATFORM | Platform of the image. | no |  | builds, release | docker/buildx.sh:12 | no |  | docker/buildx.sh:13 |  |
| DOCKER_REPOSITORY | Other repository for the tags of the image. | no |  | builds, release | docker/build.sh:28 | no |  |  |  |
| TAG | Tag of the base image of the Chromium variant. | no |  | builds | docker/Dockerfile.chromium:1 | no |  | docker/Dockerfile.chromium:1 |  |
| BUILD_PLATFORM | Platform part of the image name. | no |  | release | .github/workflows/publish.yml:61 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/publish.yml:46", "how": "literal"}]` |
| APP_VERSION | Version tag of the image. | no |  | release | .github/workflows/publish.yml:51 | no |  | .github/workflows/publish.yml:52 | `[{"where": "ci", "at": ".github/workflows/publish.yml:49", "how": "reference"}]` |
| CROWDIN_PROJECT_ID | Project at Crowdin. | yes |  | release | .github/workflows/translations-pull.yml:53 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/translations-pull.yml:53", "how": "secret"}]` |
| CROWDIN_PERSONAL_TOKEN | Token of Crowdin. | yes |  | release | .github/workflows/translations-pull.yml:56 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/translations-pull.yml:56", "how": "secret"}]` |
| GITHUB_TOKEN | Token the workflows push with. | yes |  | release | .github/workflows/translations-pull.yml:50 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/translations-pull.yml:50", "how": "secret"}]` |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| @documenso/auth | Web app | form | authClient.emailPassword.signIn | Sign-in with e-mail and password as the seeded example user. | apps/remix/app/components/forms/signin.tsx:227 | packages/auth/server/routes/email-password.ts:120 | `{"from": "seed", "env": [], "at": "packages/prisma/seed/initial-seed.ts:62", "user": "example@documenso.com"}` | Document upload, Envelope editing, Document sending, Document list, Team analytics view, tests of @documenso/app-tests |  |
| @documenso/auth | Web app | form | authClient.emailPassword.signIn | Sign-in as the seeded administrator, which opens the admin panel. | apps/remix/app/components/forms/signin.tsx:227 | packages/auth/server/routes/email-password.ts:120 | `{"from": "seed", "env": [], "at": "packages/prisma/seed/initial-seed.ts:67", "user": "admin@documenso.com"}` | User administration, Document resealing, Site settings change, E-mail transport setup, Subscription claim change, Instance statistics view |  |
| @documenso/auth | Web app | form | authClient.emailPassword.signIn | Sign-in as a seeded account with many documents. | apps/remix/app/components/forms/signin.tsx:227 | packages/auth/server/routes/email-password.ts:120 | `{"from": "seed", "env": [], "at": "packages/prisma/seed/medium-account-seed.ts:26", "user": "medium-account@documenso.com"}` | Document list |  |
| @documenso/auth | Web app | form | apiSignin | The tests create a user with the seed helper and sign in through the API. | packages/app-tests/e2e/fixtures/authentication.ts:21 | packages/auth/server/routes/email-password.ts:120 | `{"from": "fixture", "env": [], "at": "packages/prisma/seed/users.ts:25"}` | tests of @documenso/app-tests |  |
| @documenso/auth | Web app | form | authClient.emailPassword.signUp | A person registers and confirms the address from the mail catcher. | apps/remix/app/components/forms/signup.tsx:137 | packages/auth/server/routes/email-password.ts:192 | `{"from": "registration", "env": [], "at": "packages/lib/server-only/user/create-user.ts:29"}` | Account registration, E-mail address confirmation |  |
|  | Web app | external provider | authClient.google.signIn | Sign-in with a Google account, shown when the client is set. | apps/remix/app/components/forms/signin.tsx:284 | packages/auth/server/routes/callback.ts:47 | `{"from": "external", "env": ["NEXT_PRIVATE_GOOGLE_CLIENT_ID", "NEXT_PRIVATE_GOOGLE_CLIENT_SECRET"], "at": "packages/auth/server/config.ts:26"}` | Sign-in with an external account | Google OAuth |
|  | Web app | external provider | authClient.microsoft.signIn | Sign-in with a Microsoft account, shown when the client is set. | apps/remix/app/components/forms/signin.tsx:298 | packages/auth/server/routes/callback.ts:52 | `{"from": "external", "env": ["NEXT_PRIVATE_MICROSOFT_CLIENT_ID", "NEXT_PRIVATE_MICROSOFT_CLIENT_SECRET"], "at": "packages/auth/server/config.ts:36"}` | Sign-in with an external account | Microsoft OAuth |
|  | Web app | external provider | authClient.oidc.signIn | Sign-in with the provider of the instance, shown when the client is set. | apps/remix/app/components/forms/signin.tsx:312 | packages/auth/server/routes/callback.ts:17 | `{"from": "external", "env": ["NEXT_PRIVATE_OIDC_WELL_KNOWN", "NEXT_PRIVATE_OIDC_CLIENT_ID", "NEXT_PRIVATE_OIDC_CLIENT_SECRET"], "at": "packages/auth/server/config.ts:46"}` | Sign-in with an external account | OpenID Connect provider |
|  | Web app | external provider | authClient.oidc.org.signIn | Sign-in with the provider an organisation set in its portal. | apps/remix/app/routes/_unauthenticated+/o.$orgUrl.signin.tsx:112 | packages/auth/server/routes/callback.ts:22 | `{"from": "external", "env": [], "at": "packages/trpc/server/enterprise-router/update-organisation-authentication-portal.ts:93"}` | Organisation single sign-on | OpenID Connect provider |
| @documenso/auth | Web app | certificate | authClient.passkey.signIn | Sign-in with a passkey the person added before. | apps/remix/app/components/forms/signin.tsx:174 | packages/auth/server/routes/passkey.ts:102 | `{"from": "registration", "env": [], "at": "packages/lib/server-only/auth/create-passkey.ts:89"}` | Passkey sign-in |  |
| @documenso/remix | Web app | token | export async function loader | A recipient opens the signing page with the token of the link; the seed sends documents between its accounts. | apps/remix/app/routes/_recipient+/sign.$token+/_index.tsx:332 | packages/lib/server-only/document/viewed-document.ts:18 | `{"from": "seed", "env": [], "at": "packages/prisma/seed/initial-seed.ts:153"}` | Document viewing by a recipient, Field signing, Recipient completion, Document rejection |  |
| @documenso/api |  | api key | getApiTokenByToken({ token }) | An API client sends a token a person created in the team settings. | packages/api/v1/middleware/authenticated.ts:63 | packages/lib/server-only/public-api/get-api-token-by-token.ts:24 | `{"from": "registration", "env": [], "at": "packages/lib/server-only/public-api/create-api-token.ts:45"}` | Document creation by API v1, Envelope handling by API v2, Zapier subscription |  |
| @documenso/lib | Web app | token | verifyEmbeddingPresignToken({ token }) | An embedding site opens the authoring pages with a presign token made from an API token. | apps/remix/app/routes/embed+/v2+/authoring+/envelope.create._index.tsx:50 | packages/lib/server-only/embedding-presign/verify-embedding-presign-token.ts:101 | `{"from": "registration", "env": [], "at": "packages/trpc/server/embedding-router/create-embedding-presign-token.ts:54"}` | Embedded authoring session |  |
|  | Web app | external provider | /api/csc/oauth/authorize | A recipient proves the identity at the trust service provider before signing. | apps/remix/app/routes/_recipient+/sign.$token+/_index.tsx:322 | packages/ee/server-only/signing/csc/hono/oauth-callback.ts:224 | `{"from": "external", "env": ["NEXT_PRIVATE_SIGNING_CSC_OAUTH_CLIENT_ID", "NEXT_PRIVATE_SIGNING_CSC_OAUTH_CLIENT_SECRET"], "at": "packages/ee/server-only/signing/csc/transport.ts:110"}` | Remote qualified signing | Trust service provider |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| The folders .agents, .opencode, .concepts, .devcontainer, .vscode, .husky, assets, patches and .well-known are in no node. | Agent notes and commands, editor and container settings, git hooks, sample PDFs, a dependency patch and a security contact file: none is a part of the running system. |
| packages/lib/types, packages/lib/constants, packages/lib/schemas, packages/lib/errors, packages/lib/utils and packages/lib/advanced-fields-validation are owned by no node. | Shared types, constants and helpers that every part imports; as a node they would name no thing a person names. |
| Which job provider, e-mail transport, storage transport and signing transport a given instance uses. | Each is chosen by an environment variable at run time; every alternative is drawn and only one is live in an instance. |
| The provider that answers the timestamp authority, OpenID Connect and trust service requests. | Only an address in a variable or a database row names them. |
| What the Zapier integration does after it subscribes. | The Zapier app is not in the repository; only its three endpoints are. |
| Where the hosted services at app.documenso.com, docs.documenso.com and the statistics API run. | render.yaml and railway.toml are templates for self-hosting; no file of the repository names the production host. |
| The Documenso cloud behaviour behind NEXT_PUBLIC_IS_DOCUMENSO_CLOUD beyond the flag. | Only conditions on the flag are in the code. |
| Which of the alternative e-mail, storage and key services a flow really reaches. | The flows draw the alternatives where the code branches; the default e-mail transport stands for the others in most of them. |

### Of the graph

| what | class |
| --- | --- |
| the pages of @documenso/remix are files: no line writes a path, remix-flat-routes builds them from the folder names when the configuration runs | file_based_routing |
| every Hono handler of @documenso/auth and of the file and download routes is an anonymous arrow function; the route cites the line of the call instead of a symbol | anonymous_handler |
| the prefix of a Hono route is added by app.route in apps/remix/server/router.ts and packages/auth/server/index.ts: no line holds the whole path, so most routes carry a literal | mounted_prefix |
| every tRPC procedure is also reachable in a batch, and every route of /api/v2 also under /api/v2-beta; the second prefix is listed once as a mount | same_handler_two_prefixes |
| NEXT_PUBLIC_BASE_PATH puts the whole application under a sub-path; the routes are written without it | runtime_prefix |
| the joined callers of the tRPC procedures are the calls that name a procedure (useQuery, useMutation, useInfiniteQuery, query, fetch); cache operations (invalidate, setData, refetch) are not calls and are not joined, and a procedure without an entry has no caller in apps or packages outside the tests | caller_not_enumerated |
| links between pages (Link, navigate, redirect) are not joined to the page routes: several hundred, most built by helpers such as formatDocumentsPath | caller_not_enumerated |
| the actions (buttons and forms) of the 113 pages are not listed one by one: apps/remix alone has 655 files; the flows of system.json cite the ones that matter | actions_not_enumerated |
| the reads and writes of a store are the ones that decide its flows; the packages and apps hold about 980 Prisma calls, and raw SQL and Kysely queries beside them | store_calls_not_enumerated |
| the 170 files of packages/prisma/migrations were not read one by one; schema.prisma is their result | migrations_not_read |
| customers' programs that call the public API and embedding sites are outside the repository; no caller of /api/v1 and /api/v2 is in it except the tests, the API examples and the embed playground | callers_outside |
| the documentation pages are MDX files compiled by Fumadocs: the pages of @documenso/docs are one catch-all route | generated_pages |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| @documenso/openpage-api | No test file. | The folder holds none and no runner is declared. | no_tests |
| @documenso/lib | Who outside the server could set NEXT_PUBLIC_AI_FEATURES_ENABLED, NEXT_PUBLIC_DOCUMENT_CONVERSION_ENABLED, NEXT_PUBLIC_GOOGLE_SSO_ENABLED, NEXT_PUBLIC_MICROSOFT_SSO_ENABLED, NEXT_PUBLIC_OIDC_SSO_ENABLED, NEXT_PUBLIC_OIDC_PROVIDER_LABEL and NEXT_PUBLIC_SIGNING_TRANSPORT_IS_CSC: they have no entry. | packages/lib/utils/env.ts:55 to 73 computes them for the browser from the settings of the server; they are not settings. | not_established |
| @documenso/ee | No test file. | The folder holds none and no runner is declared. | no_tests |
| @documenso/email | No test file. | The folder holds none and no runner is declared. | no_tests |
| @documenso/prisma | No test file. | The folder holds none and no runner is declared. | no_tests |
| @documenso/signing | A test script and no test file. | packages/signing/package.json:12 declares vitest; the package has no *.test.ts. | no_tests |
| @documenso/ui | No test file. | The folder holds none and no runner is declared. | no_tests |
| @documenso/email | No interface test of the e-mail preview. | No test file drives it. | no_ui_tests |
| @documenso/email | No debug command. | None is declared, and react-router dev has no documented inspector option of its own. | no_debug |
| @documenso/root | lint, lint:fix, lint:staged, format, commitlint, clean, dx:down, prisma:studio, with:env, precommit, make:version. | Lint, format, cleaning, an editor of the data, a helper that loads the environment and release steps. | other_kind |
| @documenso/docs | types:check. | A type check. | other_kind |
| @documenso/openpage-api | lint:fix, clean. | Lint and cleaning. | other_kind |
| @documenso/remix | typecheck, clean, with:env. | A type check, cleaning and a helper. | other_kind |
| @documenso/prisma | format, clean, prisma:studio. | Format, cleaning and an editor of the data. | other_kind |
| @documenso/api | clean. | Cleaning. | other_kind |
| @documenso/auth | clean. | Cleaning. | other_kind |
| @documenso/ee | clean. | Cleaning. | other_kind |
| @documenso/email | clean. | Cleaning. | other_kind |
| @documenso/lib | clean. | Cleaning. | other_kind |
| @documenso/tailwind-config | clean. | Cleaning. | other_kind |
| @documenso/trpc | clean. | Cleaning. | other_kind |
| @documenso/tsconfig | clean. | Cleaning. | other_kind |
| @documenso/ui | clean. | Cleaning. | other_kind |
| @documenso/root | docker/buildx-and-push.sh, the pushes and manifests of publish.yml, the branch push of deploy.yml, the pull requests of the translation workflows. | Release and publication. | other_kind |
| @documenso/docs | Port of next dev and next start. | No file names it; the default of Next.js is the same as the port of the web app. | port_not_declared |
| @documenso/root | Port of inngest dev. | No file names it. | port_not_declared |
| @documenso/prisma | Default password of every seeded account, packages/prisma/seed/users.ts:28. | Written in the helper; no variable carries it. | secret_in_source |
| @documenso/app-tests | Password the sign-in helper of the tests uses, packages/app-tests/e2e/fixtures/authentication.ts:24. | Written in the helper. | secret_in_source |
|  | Passwords and keys of the development and testing services: docker/development/compose.yml:16, docker/development/compose.yml:51, docker/testing/compose.yml:8, docker/testing/compose.yml:37, docker/testing/compose.yml:38, docker/testing/compose.yml:39, docker/testing/compose.yml:40, docker/testing/compose.yml:41, docker/testing/compose.yml:47. | Written in the compose files. | secret_in_source |
|  | Development values of the template: .env.example:5, .env.example:10, .env.example:12, .env.example:46, .env.example:48, .env.example:117, .env.example:231, .env.example:254. | The template gives working values for a local run; they were not read. | secret_in_source |
| @documenso/root | Default encryption keys of the build stage: docker/Dockerfile:50, docker/Dockerfile:53. | Build arguments with a value. | secret_in_source |
| @documenso/remix | The example signing certificate apps/remix/example/cert.p12. | A tracked file of keys, not opened; packages/signing/transports/local.ts:19 reads it outside production. | secret_in_source |
| @documenso/remix | npm run dev:billing needs a Stripe test account. | apps/remix/.bin/stripe-dev.sh:44 asks for its key. | external_account_required |
| @documenso/auth | Google, Microsoft and OpenID Connect sign-in. | Each needs a client at the provider; the repository has no local provider. | external_account_required |
| @documenso/ee | Remote qualified signing and sender domains. | A trust service provider and an SES account are needed. | external_account_required |
| @documenso/lib | AI detection, support tickets, enterprise features. | Vertex AI, Plain and a licence key are needed. | external_account_required |
| @documenso/api | No API token is seeded. | A person creates one in the team settings; the tests create theirs through the library. | no_test_account |
|  | Database, mail catcher, Redis and Gotenberg are declared only as containers. | The variables can point anywhere, and no script starts them another way. | no_start_outside_containers |
| @documenso/root | npm run test:e2e at the root, written in AGENTS.md:8. | The root manifest has no such script; the turbo task and the script of @documenso/app-tests exist. | not_established |
|  | How the image is built in ci.yml. | docker/build-push-action holds no command words; it builds docker/Dockerfile. | not_established |
|  | Variables that turbo.json or the types name and no code reads: NEXT_PUBLIC_PROJECT, NEXT_PRIVATE_GITHUB_TOKEN, NEXT_PRIVATE_SIGNING_LOCAL_FILE_ENCODING, NEXT_IGNORE_INCORRECT_LOCKFILE, E2E_TEST_AUTHENTICATE_USERNAME, E2E_TEST_AUTHENTICATE_USER_EMAIL, E2E_TEST_AUTHENTICATE_USER_PASSWORD. | Only a list of variables of the build cache, the types or the template name them. | not_established |
|  | Names of the secrets the release workflows log in to the registries with. | The lines of publish.yml that hold them were masked and not read. | not_established |
|  | The runners warp-ubuntu-*, the Translations environment of the workflows and the values of their secrets. | They live in the settings of the repository and at the runner provider. | outside_repository |
