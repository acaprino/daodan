# Hexpm (`stack-hexpm`)

Written by `python benchmarks/system-map/case_pages.py` from the references in `benchmarks/project-model/fixtures/real-stack-hexpm/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/hexpm/hexpm |
| commit | 92147c5982cfdf4fe34f742efbf9ae5ecf069beb |
| licence | Apache-2.0 |
| why | Phoenix package registry whose only compose service is PostgreSQL, while S3, SQS, GCS, Fastly, Typesense and a dozen other services come only from System.fetch_env! in config/runtime.exs |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 176 |
| flows | 91 |
| flow steps | 374 |
| modules | 1 |
| entry points | 564 |
| routes joined to callers | 135 |
| external calls | 60 |
| stores | 58 |
| declared commands | 40 |
| proposed commands | 2 |
| environment variables | 114 |
| of which secret | 26 |
| logins | 14 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | family | role | mode | registry | where |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Hexpm | altro |  |  |  | The API server and the website of the Hex package registry, with the background work that keeps the registry, the documentation and the previews up to date. | lib, config, priv, assets, mix.exs | `[{"at": "mix.exs:6", "has": "app: :hexpm"}, {"at": "README.md:5", "has": "API server and website"}]` |  |  |  |  |  |  |  |
| Website | applicazione |  | Hexpm | Browser | The hex.pm site that a person opens: packages, documentation, account, organizations, administration. | lib/hexpm_web, assets, priv/static | `[{"at": "lib/hexpm_web/router.ex:192", "has": "scope \"/\", HexpmWeb"}, {"at": "lib/hexpm_web/endpoint.ex:3", "has": "Phoenix.Endpoint"}]` |  |  |  |  |  |  |  |
| Home and information pages | schermata |  | Website | Browser | The home page with its counters, the about, pricing and sponsors pages, the documentation, the policies and the blog. | lib/hexpm_web/controllers/page_controller.ex, lib/hexpm_web/controllers/policy_controller.ex, lib/hexpm_web/controllers/docs_controller.ex, lib/hexpm_web/controllers/blog_controller.ex, lib/hexpm_web/templates/page, lib/hexpm_web/templates/policy, lib/hexpm_web/templates/docs, lib/hexpm_web/templates/blog | `[{"at": "lib/hexpm_web/router.ex:195", "has": "PageController, :index"}]` | GET /, GET /about, GET /pricing, GET /sponsors, GET /docs, GET /blog, GET /blog/:slug |  |  |  |  |  |  |
| Package search | schermata |  | Website | Browser | The list of packages with search, filters and sorting, and the suggestions under every search box. | lib/hexpm_web/live/package_live, lib/hexpm_web/live/search_suggestions_live.ex, lib/hexpm_web/live/components | `[{"at": "lib/hexpm_web/router.ex:330", "has": "live \"/packages\", PackageLive.Index"}]` | GET /packages |  |  |  |  |  |  |
| Package page | schermata |  | Website | Browser | One package or release: description, dependencies, dependents, versions, advisories, activity and documentation files. | lib/hexpm_web/controllers/package_controller.ex, lib/hexpm_web/package_layout_assigns.ex, lib/hexpm_web/views/package_view.ex, lib/hexpm_web/templates/package | `[{"at": "lib/hexpm_web/router.ex:369", "has": "PackageController, :show"}]` | GET /packages/:name, GET /packages/:name/:version, GET /packages/:name/versions, GET /packages/:name/advisories, GET /packages/:name/dependents, GET /packages/:name/audit-logs |  |  |  |  |  |  |
| README frame | schermata |  | Website | Browser | The sanitized README or documentation file of a release, served from the readme. host. | lib/hexpm_web/controllers/readme_controller.ex, lib/hexpm_web/readme, lib/hexpm_web/readme_token.ex, lib/hexpm_web/templates/readme, lib/hexpm_web/controllers/preview_image_controller.ex | `[{"at": "lib/hexpm_web/router.ex:177", "has": "host: \"readme.\""}]` | GET /:name, GET /:name/:version, GET /:repository/:name/:version |  |  |  |  |  |  |
| Package files | schermata |  | Website | Browser | The source files of a release, with a tree, highlighting and the raw file. | lib/hexpm_web/live/preview_live.ex, lib/hexpm_web/controllers/preview_raw_controller.ex, lib/hexpm_web/controllers/preview_redirect_controller.ex | `[{"at": "lib/hexpm_web/router.ex:346", "has": "PreviewLive, :files"}]` | GET /packages/:package/:version/files, GET /packages/:repository/:package/:version/files, GET /packages/:repository/:name/:version/raw/*filename |  |  |  |  |  |  |
| Version diff | schermata |  | Website | Browser | The differences between two versions of a package. | lib/hexpm_web/live/diff_live.ex, lib/hexpm_web/live/diff_component.ex, lib/hexpm_web/controllers/diff_controller.ex, lib/hexpm_web/templates/diff | `[{"at": "lib/hexpm_web/router.ex:333", "has": "DiffLive, :show"}]` | GET /diff/:package/:versions, GET /diff/:repository/:package/:versions, GET /diffs |  |  |  |  |  |  |
| Package report form | schermata |  | Website | Browser | The form that reports a package for a vulnerability or another reason. | lib/hexpm_web/live/package_report_live.ex, lib/hexpm_web/live/package_report_live.html.heex | `[{"at": "lib/hexpm_web/router.ex:331", "has": "PackageReportLive, :new"}]` | GET /packages/:name/report, GET /packages/:repository/:name/report |  |  |  |  |  |  |
| Package settings | schermata |  | Website | Browser | What an owner manages of a package: owners, workload identities, staged publishing, retired versions. | lib/hexpm_web/controllers/package_owner_controller.ex, lib/hexpm_web/controllers/package_staged_publishing_controller.ex, lib/hexpm_web/controllers/package_workload_identity_controller.ex, lib/hexpm_web/controllers/release_retirement_controller.ex, lib/hexpm_web/live/package_owner_live, lib/hexpm_web/templates/package_owner, lib/hexpm_web/templates/package_workload_identity, lib/hexpm_web/templates/package_staged_publishing, lib/hexpm_web/templates/release_retirement | `[{"at": "lib/hexpm_web/router.ex:352", "has": "PackageOwnerController, :index"}]` | GET /packages/:name/owners, POST /packages/:name/owners, GET /packages/:name/workload-identities, POST /packages/:name/workload-identities, POST /packages/:name/staged-publishing/enable, POST /packages/:name/:version/retire |  |  |  |  |  |  |
| Staged releases | schermata |  | Website | Browser | The releases and documentation that wait for a person's approval, with the review, approval and rejection. | lib/hexpm_web/controllers/staged_release_controller.ex, lib/hexpm_web/templates/staged_release | `[{"at": "lib/hexpm_web/router.ex:260", "has": "StagedReleaseController, :index"}]` | GET /dashboard/staged-releases, POST /dashboard/staged-releases/:repository/:name/:version/approve, POST /dashboard/staged-releases/:repository/:name/:version/reject |  |  |  |  |  |  |
| Log in | schermata |  | Website | Browser | The sign-in form, the second factor and its recovery, the GitHub sign-in and the choice of a username after it. | lib/hexpm_web/controllers/login_controller.ex, lib/hexpm_web/controllers/tfa_auth_controller.ex, lib/hexpm_web/controllers/tfa_recovery_controller.ex, lib/hexpm_web/controllers/auth_controller.ex, lib/hexpm_web/templates/login, lib/hexpm_web/templates/tfa_auth, lib/hexpm_web/templates/tfa_recovery, lib/hexpm_web/templates/auth | `[{"at": "lib/hexpm_web/router.ex:201", "has": "LoginController, :create"}]` | GET /login, POST /login, POST /logout, GET /tfa, POST /tfa, POST /tfa/recovery, GET /auth/:provider, GET /auth/:provider/callback, POST /auth/complete-signup |  |  |  |  |  |  |
| Organization sign-on | schermata |  | Website | Browser | The sign-in to an organization through its identity provider, the linking of the identity and the authorization of a client session. | lib/hexpm_web/controllers/sso_controller.ex, lib/hexpm_web/controllers/organization_auth_controller.ex, lib/hexpm_web/templates/sso | `[{"at": "lib/hexpm_web/router.ex:234", "has": "SSOController, :start"}]` | GET /sso/org/:organization, GET /sso/callback/:organization, POST /sso/link, GET /organizations/authorize, POST /organizations/authorize |  |  |  |  |  |  |
| Verify your identity | schermata |  | Website | Browser | The second confirmation of identity that dangerous actions ask for. | lib/hexpm_web/controllers/sudo_controller.ex, lib/hexpm_web/plugs/sudo.ex, lib/hexpm_web/templates/sudo | `[{"at": "lib/hexpm_web/router.ex:247", "has": "SudoController, :show"}]` | GET /sudo, POST /sudo, GET /sudo/github, POST /sudo/recovery |  |  |  |  |  |  |
| Create account | schermata |  | Website | Browser | The sign-up form and the verification of the e-mail address. | lib/hexpm_web/controllers/signup_controller.ex, lib/hexpm_web/controllers/email_verification_controller.ex, lib/hexpm_web/templates/signup, lib/hexpm_web/templates/email_verification | `[{"at": "lib/hexpm_web/router.ex:213", "has": "SignupController, :create"}]` | GET /signup, POST /signup, GET /email/verify, POST /email/verification |  |  |  |  |  |  |
| Reset your password | schermata |  | Website | Browser | The request of a reset link and the form that sets the new password. | lib/hexpm_web/controllers/password_reset_controller.ex, lib/hexpm_web/controllers/password_controller.ex, lib/hexpm_web/templates/password_reset, lib/hexpm_web/templates/password | `[{"at": "lib/hexpm_web/router.ex:219", "has": "PasswordResetController, :create"}]` | GET /password/reset, POST /password/reset, GET /password/new, POST /password/new |  |  |  |  |  |  |
| Client authorization | schermata |  | Website | Browser | The pages where a person grants scopes to an OAuth client or to a device. | lib/hexpm_web/controllers/oauth_controller.ex, lib/hexpm_web/controllers/device_controller.ex, lib/hexpm_web/templates/o_auth, lib/hexpm_web/templates/device, lib/hexpm_web/templates/shared | `[{"at": "lib/hexpm_web/router.ex:253", "has": "OAuthController, :authorize"}]` | GET /oauth/authorize, POST /oauth/authorize, GET /oauth/device, POST /oauth/device, POST /oauth/device/authorize |  |  |  |  |  |  |
| User and organization profiles | schermata |  | Website | Browser | The public profile of a user or of an organization, with its packages, statistics and members. | lib/hexpm_web/controllers/user_controller.ex, lib/hexpm_web/templates/user | `[{"at": "lib/hexpm_web/router.ex:291", "has": "UserController, :show"}]` | GET /users/:username, GET /users/:username/stats, GET /orgs/:username, GET /orgs/:username/members |  |  |  |  |  |  |
| Account dashboard | schermata |  | Website | Browser | The pages where a signed-in person manages the own account. | lib/hexpm_web/controllers/dashboard, lib/hexpm_web/controllers/dashboard_controller.ex, lib/hexpm_web/templates/dashboard | `[{"at": "lib/hexpm_web/router.ex:450", "has": "scope \"/dashboard\", HexpmWeb.Dashboard"}]` | GET /dashboard |  |  |  |  |  |  |
| Profile and e-mail | schermata |  | Account dashboard | Browser | The public profile, the e-mail addresses and the optional mail. | lib/hexpm_web/controllers/dashboard/profile_controller.ex, lib/hexpm_web/controllers/dashboard/email_controller.ex, lib/hexpm_web/templates/dashboard/profile, lib/hexpm_web/templates/dashboard/email | `[{"at": "lib/hexpm_web/router.ex:453", "has": "ProfileController, :index"}]` | GET /dashboard/profile, POST /dashboard/profile, GET /dashboard/email, POST /dashboard/email, POST /dashboard/email/primary |  |  |  |  |  |  |
| Account security | schermata |  | Account dashboard | Browser | Password, two-factor authentication, recovery codes, the connected GitHub account and the open sessions. | lib/hexpm_web/controllers/dashboard/security_controller.ex, lib/hexpm_web/controllers/dashboard/session_controller.ex, lib/hexpm_web/templates/dashboard/security, lib/hexpm_web/templates/dashboard/session | `[{"at": "lib/hexpm_web/router.ex:458", "has": "SecurityController, :index"}]` | GET /dashboard/security, POST /dashboard/security/change-password, POST /dashboard/security/verify-tfa-code, GET /dashboard/sessions, DELETE /dashboard/sessions |  |  |  |  |  |  |
| User keys | schermata |  | Account dashboard | Browser | The API keys of the person: generation and revocation. | lib/hexpm_web/controllers/dashboard/key_controller.ex, lib/hexpm_web/templates/dashboard/key | `[{"at": "lib/hexpm_web/router.ex:601", "has": "KeyController, :index"}]` | GET /dashboard/keys, POST /dashboard/keys, DELETE /dashboard/keys, DELETE /dashboard/keys/all |  |  |  |  |  |  |
| Recent activities | schermata |  | Account dashboard | Browser | The audit log of the account with the country of each address. | lib/hexpm_web/controllers/dashboard/audit_log_controller.ex, lib/hexpm_web/templates/dashboard/audit_log | `[{"at": "lib/hexpm_web/router.ex:609", "has": "AuditLogController, :index"}]` | GET /dashboard/audit-logs |  |  |  |  |  |  |
| Invitations | schermata |  | Account dashboard | Browser | The invitations to organizations, accepted, declined or blocked. | lib/hexpm_web/controllers/dashboard/invitation_controller.ex, lib/hexpm_web/controllers/organization_invitation_controller.ex, lib/hexpm_web/templates/dashboard/invitation, lib/hexpm_web/templates/organization_invitation | `[{"at": "lib/hexpm_web/router.ex:486", "has": "InvitationController, :index"}]` | GET /dashboard/invitations, POST /dashboard/invitations/:organization/accept, GET /invites, POST /invites |  |  |  |  |  |  |
| Delete account | schermata |  | Account dashboard | Browser | The request and the confirmation of the account's deletion. | lib/hexpm_web/controllers/dashboard/delete_account_controller.ex, lib/hexpm_web/templates/dashboard/delete_account | `[{"at": "lib/hexpm_web/router.ex:611", "has": "DeleteAccountController, :show"}]` | GET /dashboard/delete-account, POST /dashboard/delete-account, POST /dashboard/delete-account/confirm |  |  |  |  |  |  |
| Organization dashboard | schermata |  | Website | Browser | The pages where an organization is created and managed. | lib/hexpm_web/controllers/dashboard/organization_controller.ex, lib/hexpm_web/templates/dashboard/organization, lib/hexpm_web/controllers/staged_publishing_controller.ex, lib/hexpm_web/templates/staged_publishing | `[{"at": "lib/hexpm_web/router.ex:506", "has": "OrganizationController, :show"}]` | GET /dashboard/orgs, POST /dashboard/orgs, GET /dashboard/orgs/:dashboard_org |  |  |  |  |  |  |
| Organization members | schermata |  | Organization dashboard | Browser | Members, roles, invitations and the two-factor requirement. | lib/hexpm_web/templates/dashboard/organization/components/members_tab.ex | `[{"at": "lib/hexpm_web/router.ex:508", "has": "OrganizationController, :members"}]` | GET /dashboard/orgs/:dashboard_org/members, POST /dashboard/orgs/:dashboard_org, POST /dashboard/orgs/:dashboard_org/tfa |  |  |  |  |  |  |
| Organization single sign-on | schermata |  | Organization dashboard | Browser | The identity provider of the organization, its domains, provisioning and enforcement. | lib/hexpm_web/controllers/dashboard/organization_sso_controller.ex, lib/hexpm_web/templates/dashboard/organization/components/sso_tab.ex | `[{"at": "lib/hexpm_web/router.ex:514", "has": "OrganizationSSOController, :configure"}]` | GET /dashboard/orgs/:dashboard_org/sso, POST /dashboard/orgs/:dashboard_org/sso, POST /dashboard/orgs/:dashboard_org/sso/domains/verify, POST /dashboard/orgs/:dashboard_org/sso/scim/generate, POST /dashboard/orgs/:dashboard_org/sso/enforcement |  |  |  |  |  |  |
| Organization billing | schermata |  | Organization dashboard | Browser | Subscription, seats, payment method and invoices. | lib/hexpm_web/controllers/dashboard/billing_proxy_controller.ex, lib/hexpm_web/templates/dashboard/organization/components/billing_tab.ex, lib/hexpm_web/templates/dashboard/organization/components/billing_subscription.ex, lib/hexpm_web/templates/dashboard/organization/components/billing_invoices.ex, lib/hexpm_web/templates/dashboard/organization/components/billing_info_forms.ex | `[{"at": "lib/hexpm_web/router.ex:543", "has": "OrganizationController, :billing"}]` | GET /dashboard/orgs/:dashboard_org/billing, POST /dashboard/orgs/:dashboard_org/create-billing, POST /dashboard/orgs/:dashboard_org/add-seats, POST /dashboard/orgs/:dashboard_org/billing-token, POST /dashboard/billing-api/*path |  |  |  |  |  |  |
| Organization policies | schermata |  | Organization dashboard | Browser | The dependency policies of the organization. | lib/hexpm_web/templates/dashboard/policy | `[{"at": "lib/hexpm_web/router.ex:581", "has": "OrganizationController, :policies"}]` | GET /dashboard/orgs/:dashboard_org/policies, POST /dashboard/orgs/:dashboard_org/policies, POST /dashboard/orgs/:dashboard_org/policies/:name, DELETE /dashboard/orgs/:dashboard_org/policies/:name |  |  |  |  |  |  |
| Organization keys and workload identities | schermata |  | Organization dashboard | Browser | The keys of the organization and the CI workloads that may publish for it. | lib/hexpm_web/templates/dashboard/organization/components/keys_tab.ex, lib/hexpm_web/templates/dashboard/organization/components/workload_identities_tab.ex | `[{"at": "lib/hexpm_web/router.ex:559", "has": "OrganizationController, :workload_identities"}]` | POST /dashboard/orgs/:dashboard_org/keys, GET /dashboard/orgs/:dashboard_org/workload-identities, POST /dashboard/orgs/:dashboard_org/workload-identities |  |  |  |  |  |  |
| Organization recovery | schermata |  | Website | Browser | The page where a person proves the payment method of an organization in order to become its admin. | lib/hexpm_web/controllers/organization_recovery_controller.ex, lib/hexpm_web/templates/organization_recovery | `[{"at": "lib/hexpm_web/router.ex:244", "has": "OrganizationRecoveryController, :show"}]` | GET /organization-recovery, POST /organization-recovery |  |  |  |  |  |  |
| Admin | schermata |  | Website | Browser | The moderators' panel: lookups and administrative tasks. | lib/hexpm_web/controllers/dashboard/admin_controller.ex, lib/hexpm_web/templates/dashboard/admin | `[{"at": "lib/hexpm_web/router.ex:623", "has": "AdminController, :run"}]` | GET /dashboard/admin, GET /dashboard/admin/lookup, GET /dashboard/admin/tasks/:task, POST /dashboard/admin/tasks/:task |  |  |  |  |  |  |
| Runtime dashboard | schermata |  | Website | Browser | Phoenix LiveDashboard at /db, behind basic authentication. | lib/hexpm_web/plugs/dashboard_auth.ex, lib/hexpm_web/telemetry.ex | `[{"at": "lib/hexpm_web/router.ex:809", "has": "live_dashboard(\"/db\""}]` | GET /db |  |  |  |  |  |  |
| Feeds and redirects | servizio o API |  | Website |  | Sitemaps, the blog feed, the OpenSearch description, the Hex archive redirect, the short links and the old hosts' redirects. | lib/hexpm_web/controllers/sitemap_controller.ex, lib/hexpm_web/controllers/feeds_controller.ex, lib/hexpm_web/controllers/opensearch_controller.ex, lib/hexpm_web/controllers/install_controller.ex, lib/hexpm_web/controllers/short_url_controller.ex, lib/hexpm_web/controllers/diff_redirect_controller.ex | `[{"at": "lib/hexpm_web/router.ex:633", "has": "SitemapController, :main"}]` | GET /sitemap.xml, GET /docs_sitemap.xml, GET /feeds/blog.xml, GET /hexsearch.xml, GET /installs/hex.ez, GET /l/:short_code |  |  |  |  |  |  |
| Request guard | gateway |  | Website |  | What every request passes: address blocking, throttling, read-only mode, content security policy, captcha. | lib/hexpm_web/plugs, lib/hexpm_web/rate_limit_pub_sub.ex, lib/hexpm/block_address, lib/hexpm/rate_limits.ex, lib/hexpm_web/captcha.ex | `[{"at": "lib/hexpm_web/plugs/attack.ex:27", "has": "rule \"allow addresses\""}]` |  |  |  |  |  |  |  |
| HTTP API | servizio o API |  | Hexpm |  | The API at /api that the Hex clients use, in JSON, Elixir terms and Erlang terms. | lib/hexpm_web/controllers/api, lib/hexpm_web/views/api | `[{"at": "lib/hexpm_web/router.ex:661", "has": "scope \"/api\", HexpmWeb.API"}]` | GET /api |  |  |  |  |  |  |
| Publishing API | servizio o API |  | HTTP API |  | Publication, reversion and retirement of releases, and upload and removal of their documentation. | lib/hexpm_web/controllers/api/release_controller.ex, lib/hexpm_web/controllers/api/docs_controller.ex, lib/hexpm_web/controllers/api/staged_release_controller.ex, lib/hexpm_web/controllers/api/retirement_controller.ex | `[{"at": "lib/hexpm_web/router.ex:654", "has": "ReleaseController, :publish"}]` | POST /api/publish, POST /api/packages/:name/releases, POST /api/packages/:name/releases/:version/docs, DELETE /api/packages/:name/releases/:version, POST /api/packages/:name/releases/:version/retire |  |  |  |  |  |  |
| Packages API | servizio o API |  | HTTP API |  | Lists and details of packages and repositories, and the owners of a package. | lib/hexpm_web/controllers/api/package_controller.ex, lib/hexpm_web/controllers/api/repository_controller.ex, lib/hexpm_web/controllers/api/owner_controller.ex | `[{"at": "lib/hexpm_web/router.ex:688", "has": "PackageController, :index"}]` | GET /api/packages, GET /api/packages/:name, GET /api/repos, PUT /api/packages/:name/owners/:username, DELETE /api/packages/:name/owners/:username |  |  |  |  |  |  |
| Accounts API | servizio o API |  | HTTP API |  | The user, the keys, the organizations with their members and seats, and the check of a credential for a resource. | lib/hexpm_web/controllers/api/user_controller.ex, lib/hexpm_web/controllers/api/key_controller.ex, lib/hexpm_web/controllers/api/auth_controller.ex, lib/hexpm_web/controllers/api/organization_controller.ex, lib/hexpm_web/controllers/api/organization_user_controller.ex | `[{"at": "lib/hexpm_web/router.ex:726", "has": "AuthController, :show"}]` | GET /api/users/me, GET /api/keys, POST /api/keys, GET /api/auth, POST /api/orgs/:organization, POST /api/orgs/:organization/members |  |  |  |  |  |  |
| OAuth API | autenticazione |  | HTTP API |  | Tokens for clients, devices, keys and CI workloads. | lib/hexpm_web/controllers/api/oauth_controller.ex, lib/hexpm_web/controllers/api/oidc_controller.ex, lib/hexpm_web/controllers/api/sso_authorization_controller.ex | `[{"at": "lib/hexpm_web/router.ex:734", "has": "OAuthController, :token"}]` | POST /api/oauth/token, POST /api/oauth/device_authorization, POST /api/oauth/revoke, POST /api/oauth/revoke_by_hash, GET /api/oidc/audience, POST /api/oauth/organization_authorization |  |  |  |  |  |  |
| Secret scanning webhook | servizio o API |  | HTTP API |  | The address where GitHub reports leaked API keys. | lib/hexpm_web/controllers/api/github_secret_scanning_controller.ex, lib/hexpm/github | `[{"at": "lib/hexpm_web/router.ex:646", "has": "GitHubSecretScanningController, :create"}]` | POST /api/github/secret-scanning |  |  |  |  |  |  |
| Contact API | servizio o API |  | HTTP API |  | The contact of a maintainer, for Varsel only. | lib/hexpm_web/controllers/api/user_contact_controller.ex, lib/hexpm_web/plugs/varsel_auth.ex | `[{"at": "lib/hexpm_web/router.ex:745", "has": "UserContactController, :show"}]` | GET /api/users/:name/contact |  |  |  |  |  |  |
| Short link API | servizio o API |  | HTTP API |  | Creation of a short link. | lib/hexpm_web/controllers/api/short_url_controller.ex, lib/hexpm/short_urls | `[{"at": "lib/hexpm_web/router.ex:725", "has": "ShortURLController, :create"}]` | POST /api/short_url |  |  |  |  |  |  |
| SCIM API | servizio o API |  | Hexpm |  | The provisioning of organization members by an identity provider. | lib/hexpm_web/controllers/scim, lib/hexpm_web/plugs/scim_auth.ex, lib/hexpm_web/scim_helpers.ex, lib/hexpm/accounts/scim.ex, lib/hexpm/accounts/scim | `[{"at": "lib/hexpm_web/router.ex:748", "has": "/scim/v2"}]` | GET /scim/v2/Users, POST /scim/v2/Users, PUT /scim/v2/Users/:id, PATCH /scim/v2/Users/:id, DELETE /scim/v2/Users/:id |  |  |  |  |  |  |
| Local registry | servizio o API |  | Hexpm |  | The registry and test helpers that development, test and the Hex client's test suite use in place of the CDN; not compiled in production. | lib/hexpm_web/controllers/test_controller.ex | `[{"at": "lib/hexpm_web/router.ex:763", "has": "Mix.env() in [:dev, :test, :hex]"}]` | GET /repo/names, GET /repo/packages/:package, GET /repo/tarballs/:ball, POST /api/user, POST /api/repo |  |  |  |  |  |  |
| Registry core | funzionalità |  | Hexpm |  | The domain logic that the website, the API and the jobs share. | lib/hexpm, lib/hexpm.ex | `[{"at": "lib/hexpm/application.ex:1", "has": "Hexpm.Application"}]` |  |  |  |  |  |  |  |
| Accounts | funzionalità |  | Registry core |  | Users, passwords, second factor, keys, sessions, permissions and the audit log. | lib/hexpm/accounts/users.ex, lib/hexpm/accounts/auth.ex, lib/hexpm/accounts/keys.ex, lib/hexpm/accounts/user_providers.ex, lib/hexpm/accounts/tfa.ex, lib/hexpm/user_sessions.ex, lib/hexpm/accounts/audit_logs.ex, lib/hexpm/permissions.ex, lib/hexpm/pwned, lib/hexpm/geo | `[{"at": "lib/hexpm/accounts/users.ex:79", "has": "def add(params"}]` |  |  |  |  |  |  |  |
| Organizations | funzionalità |  | Registry core |  | Organizations with their members, invitations, domains, seats, recovery and deletion. | lib/hexpm/accounts/organizations.ex, lib/hexpm/accounts/organization_invitations.ex, lib/hexpm/accounts/organization_recoveries.ex, lib/hexpm/accounts/organization_domains.ex, lib/hexpm/accounts/organization_tfa.ex, lib/hexpm/accounts/organization_tfa_notifications.ex, lib/hexpm/accounts/organization_auth.ex, lib/hexpm/accounts/organization_deletions.ex, lib/hexpm/accounts/seats.ex | `[{"at": "lib/hexpm/accounts/organizations.ex:114", "has": "def create(user"}]` |  |  |  |  |  |  |  |
| Single sign-on | autenticazione |  | Registry core |  | The OpenID Connect connection of an organization, its identities, sessions and enforcement. | lib/hexpm/accounts/sso.ex, lib/hexpm/accounts/sso | `[{"at": "lib/hexpm/accounts/sso.ex:320", "has": "def start_login"}]` |  |  |  |  |  |  |  |
| OAuth server | autenticazione |  | Registry core |  | OAuth clients, authorization codes, device codes and tokens. | lib/hexpm/oauth | `[{"at": "lib/hexpm/oauth/tokens.ex:271", "has": "create_session_and_token_for_user"}]` |  |  |  |  |  |  |  |
| Workload identities | autenticazione |  | Registry core |  | The CI workloads that may publish with an OpenID Connect token. | lib/hexpm/workload_identities.ex, lib/hexpm/workload_identities | `[{"at": "lib/hexpm/workload_identities.ex:835", "has": "def mint("}]` |  |  |  |  |  |  |  |
| Package publishing | funzionalità |  | Registry core |  | Publication, staging, reversion and retirement of releases, and the owners of packages. | lib/hexpm/repository/releases.ex, lib/hexpm/repository/assets.ex, lib/hexpm/repository/staged_releases.ex, lib/hexpm/repository/owners.ex, lib/hexpm/repository/packages.ex, lib/hexpm/tarball_limits.ex | `[{"at": "lib/hexpm/repository/releases.ex:211", "has": "def publish("}]` |  |  |  |  |  |  |  |
| Registry files | funzionalità |  | Registry core |  | The signed registry objects and dependency policies that the clients download. | lib/hexpm/repository/registry_builder.ex, lib/hexpm/repository/policy_builder.ex, lib/hexpm/repository/policies.ex, lib/hexpm/repository/storage.ex, lib/hexpm/repository/org_names_publisher.ex | `[{"at": "lib/hexpm/repository/registry_builder.ex:79", "has": "def packages(repository"}]` |  |  |  |  |  |  |  |
| Documentation processing | funzionalità |  | Registry core |  | Unpacking, rewriting, publication and indexing of the documentation of releases. | lib/hexpm/hexdocs | `[{"at": "lib/hexpm/hexdocs/hexdocs.ex:31", "has": "def upload(key)"}]` |  |  |  |  |  |  |  |
| Preview processing | funzionalità |  | Registry core |  | The unpacked files of releases and their sitemaps. | lib/hexpm/preview, lib/hexpm/docs | `[{"at": "lib/hexpm/preview/preview.ex:121", "has": "def upload(key)"}]` |  |  |  |  |  |  |  |
| Diff generation | funzionalità |  | Registry core |  | The differences between two releases and their cache. | lib/hexpm/diff.ex, lib/hexpm/diff | `[{"at": "lib/hexpm/diff.ex:32", "has": "def enqueue"}]` |  |  |  |  |  |  |  |
| Release secret scan | funzionalità |  | Registry core |  | The search for secrets inside published releases. | lib/hexpm/secret_scan | `[{"at": "lib/hexpm/secret_scan/secret_scan.ex:30", "has": "def scan_key"}]` |  |  |  |  |  |  |  |
| Security advisories | funzionalità |  | Registry core |  | The advisories matched with the releases. | lib/hexpm/security | `[{"at": "lib/hexpm/security/advisories.ex:232", "has": "def upsert"}]` |  |  |  |  |  |  |  |
| Package reports | funzionalità |  | Registry core |  | Reports on packages, sent to Varsel or by e-mail, and the disclosures of personal data that follow. | lib/hexpm/package_reports.ex, lib/hexpm/package_reports | `[{"at": "lib/hexpm/package_reports.ex:13", "has": "def submit"}]` |  |  |  |  |  |  |  |
| Billing client | funzionalità |  | Registry core |  | The client of the billing service, with a local double for development. | lib/hexpm/billing | `[{"at": "lib/hexpm/billing/billing.ex:4", "has": "defp impl"}]` |  |  |  |  |  |  |  |
| E-mail | funzionalità |  | Registry core |  | The messages, the outbox and the mailer. | lib/hexpm/emails, lib/hexpm_web/templates/email, lib/hexpm/accounts/optional_emails.ex | `[{"at": "lib/hexpm/emails/mailer.ex:2", "has": "use Swoosh.Mailer"}]` |  |  |  |  |  |  |  |
| CDN invalidation | funzionalità |  | Registry core |  | The purge of the CDN and its verification. | lib/hexpm/cdn/cdn.ex, lib/hexpm/cdn/fastly.ex, lib/hexpm/cdn/local.ex | `[{"at": "lib/hexpm/cdn/cdn.ex:58", "has": "def purge("}]` |  |  |  |  |  |  |  |
| Administrative tasks | funzionalità |  | Registry core |  | The tasks of the operators, recorded in their own log. | lib/hexpm/admin_tasks.ex, lib/hexpm/admin_tasks, lib/hexpm/orphaned_objects.ex, lib/hexpm/backups.ex | `[{"at": "lib/hexpm/admin_tasks.ex:771", "has": "def remove_package"}]` |  |  |  |  |  |  |  |
| Object store | funzionalità |  | Registry core |  | The buckets of the system behind one interface; the prefix of the bucket's name chooses S3, Cloud Storage or the local disk. | lib/hexpm/store | `[{"at": "lib/hexpm/store/store.ex:12", "has": "impl_bucket(bucket)"}]` |  |  |  |  |  |  |  |
| Read-only switch | funzionalità |  | Registry core |  | The mode that refuses every write, shared by the nodes. | lib/hexpm/write_mode.ex, lib/hexpm/write_mode_pub_sub.ex | `[{"at": "lib/hexpm/write_mode_pub_sub.ex:10", "has": "def configure(mode)"}]` |  |  |  |  |  |  |  |
| Operation | funzionalità |  | Registry core |  | Migrations at deploy, metrics, error reports, monitors of the scheduled jobs and notices to Slack. | lib/hexpm/release_tasks.ex, lib/hexpm/prom_ex.ex, lib/hexpm/prom_ex, lib/hexpm/sentry_client.ex, lib/hexpm/cron_monitor.ex, lib/hexpm/slack.ex, lib/hexpm_web/sentry_scrubber.ex | `[{"at": "lib/hexpm/release_tasks.ex:29", "has": "def migrate"}]` |  |  |  |  |  |  |  |
| Background worker | servizio o API |  | Hexpm |  | The worker mode of the release: the Oban queues, the schedules and the two queue consumers. | lib/hexpm/oban, config/prod.exs | `[{"at": "lib/hexpm/application.ex:271", "has": "Hexpm.Hexdocs.Queue, Hexpm.Preview.Queue"}, {"at": "config/runtime.exs:224", "has": "mode == :worker"}]` |  |  |  |  |  |  |  |
| Documentation queue | coda |  | Background worker | AWS SQS | The consumer of the events of documentation archives. | lib/hexpm/hexdocs/queue.ex | `[{"at": "lib/hexpm/hexdocs/queue.ex:2", "has": "use Broadway"}]` |  |  |  |  |  |  |  |
| Preview queue | coda |  | Background worker | AWS SQS | The consumer of the events of package tarballs. | lib/hexpm/preview/queue.ex | `[{"at": "lib/hexpm/preview/queue.ex:2", "has": "use Broadway"}]` |  |  |  |  |  |  |  |
| Job queue | coda |  | Background worker | Hexpm database | The Oban queues periodic, heavy, registry, purge and email, kept in the database. | config/config.exs, lib/hexpm/oban/pruner.ex, store:hexpm-db/oban_jobs | `[{"at": "config/config.exs:74", "has": "queues: [periodic: 2"}]` |  |  |  |  |  |  |  |
| Registry rebuild | coda |  | Background worker | Job queue | The queue job that rebuilds the registry objects. | lib/hexpm/repository/registry_worker.ex | `[{"at": "lib/hexpm/repository/registry_worker.ex:37", "has": "queue: :registry"}]` |  |  |  |  |  |  |  |
| CDN purge | coda |  | Background worker | Job queue | The queue job that purges the CDN and verifies it. | lib/hexpm/cdn/purge_worker.ex | `[{"at": "lib/hexpm/cdn/purge_worker.ex:33", "has": "queue: :purge"}]` |  |  |  |  |  |  |  |
| E-mail delivery | coda |  | Background worker | Job queue | The queue job that delivers one message of the outbox. | lib/hexpm/emails/outbox_worker.ex | `[{"at": "lib/hexpm/emails/outbox_worker.ex:3", "has": "queue: :email"}]` |  |  |  |  |  |  |  |
| Documentation jobs | coda |  | Background worker | Job queue | The queue jobs that publish, index and remove documentation. | lib/hexpm/hexdocs/workers.ex | `[{"at": "lib/hexpm/hexdocs/workers.ex:1", "has": "Workers.Upload"}]` |  |  |  |  |  |  |  |
| Preview jobs | coda |  | Background worker | Job queue | The queue jobs that unpack a release for the preview and scan it for secrets. | lib/hexpm/preview/workers.ex, lib/hexpm/secret_scan/worker.ex | `[{"at": "lib/hexpm/preview/workers.ex:1", "has": "Workers.Upload"}]` |  |  |  |  |  |  |  |
| Diff jobs | coda |  | Background worker | Job queue | The queue jobs that compute a diff and that clear the cache of diffs. | lib/hexpm/diff/worker.ex, lib/hexpm/diff/cache_delete_worker.ex | `[{"at": "lib/hexpm/diff/worker.ex:3", "has": "queue: :heavy"}]` |  |  |  |  |  |  |  |
| Staged publication jobs | coda |  | Background worker | Job queue | The queue jobs that complete an approved release and delete the staged files. | lib/hexpm/repository/staged_release_publish_worker.ex, lib/hexpm/repository/staged_release_cleanup_worker.ex | `[{"at": "lib/hexpm/repository/staged_release_publish_worker.ex:7", "has": "def enqueue(id)"}]` |  |  |  |  |  |  |  |
| Erasure jobs | coda |  | Background worker | Job queue | The queue jobs that erase a person at Varsel and the stored data of a deleted organization. | lib/hexpm/package_reports/erasure_worker.ex, lib/hexpm/accounts/organization_data_worker.ex | `[{"at": "lib/hexpm/package_reports/erasure_worker.ex:27", "has": "def perform"}]` |  |  |  |  |  |  |  |
| Billing report | lavoro a orario |  | Background worker |  | Every minute, which organizations pay and for how many seats. | lib/hexpm/billing/report.ex | `[{"at": "config/prod.exs:69", "has": "Hexpm.Billing.Report"}]` |  |  |  |  |  |  |  |
| Outbox reconciliation | lavoro a orario |  | Background worker |  | Every minute, the messages without a job are queued again and the expired ones removed. | lib/hexpm/emails/outbox_reconciler.ex | `[{"at": "config/prod.exs:70", "has": "OutboxReconciler"}]` |  |  |  |  |  |  |  |
| Advisory update | lavoro a orario |  | Background worker |  | Every half hour, the OSV advisories for Hex. | lib/hexpm/security/updater.ex | `[{"at": "config/prod.exs:71", "has": "Hexpm.Security.Updater"}]` |  |  |  |  |  |  |  |
| Typosquat check | lavoro a orario |  | Background worker |  | Every night, new package names close to existing ones. | lib/hexpm/repository/typosquat_worker.ex | `[{"at": "config/prod.exs:72", "has": "TyposquatWorker"}]` |  |  |  |  |  |  |  |
| Download statistics | lavoro a orario |  | Background worker |  | Every night, the downloads counted from the CDN logs. | lib/hexpm/repository/downloads_worker.ex | `[{"at": "config/prod.exs:73", "has": "DownloadsWorker"}]` |  |  |  |  |  |  |  |
| Expired records purge | lavoro a orario |  | Background worker |  | Every night, expired records are archived and deleted. | lib/hexpm/purge_expired_records.ex | `[{"at": "config/prod.exs:74", "has": "PurgeExpiredRecords"}]` |  |  |  |  |  |  |  |
| Staged release expiry | lavoro a orario |  | Background worker |  | Every quarter of an hour, staged releases nobody approved in time are removed. | lib/hexpm/repository/staged_release_expiry_worker.ex | `[{"at": "config/prod.exs:75", "has": "StagedReleaseExpiryWorker"}]` |  |  |  |  |  |  |  |
| Domain recheck | lavoro a orario |  | Background worker |  | Every night, the DNS records of verified organization domains. | lib/hexpm/accounts/organization_domains/recheck_worker.ex | `[{"at": "config/prod.exs:76", "has": "RecheckWorker"}]` |  |  |  |  |  |  |  |
| Sign-on enforcement | lavoro a orario |  | Background worker |  | Every night, notices of pending enforcement and removal of refused keys. | lib/hexpm/accounts/sso/enforcement_worker.ex | `[{"at": "config/prod.exs:77", "has": "EnforcementWorker"}]` |  |  |  |  |  |  |  |
| Two-factor reminders | lavoro a orario |  | Background worker |  | Every quarter of an hour, notices to members without the second factor their organization requires. | lib/hexpm/accounts/organization_tfa_worker.ex | `[{"at": "config/prod.exs:78", "has": "OrganizationTFAWorker"}]` |  |  |  |  |  |  |  |
| Organization deletion | lavoro a orario |  | Background worker |  | Every morning, the data of organizations that stopped paying is announced for deletion and deleted. | lib/hexpm/accounts/organization_deletions.ex | `[{"at": "config/prod.exs:79", "has": "OrganizationDeletions.Worker"}]` |  |  |  |  |  |  |  |
| Recovery completion | lavoro a orario |  | Background worker |  | Every quarter of an hour, the recoveries whose notice ran out are completed. | lib/hexpm/accounts/organization_recoveries.ex | `[{"at": "config/prod.exs:80", "has": "OrganizationRecoveries.Worker"}]` |  |  |  |  |  |  |  |
| Access log sweep | lavoro a orario |  | Background worker |  | Every morning, access logs of names without an organization are deleted. | lib/hexpm/accounts/private_access_logs_sweep.ex | `[{"at": "config/prod.exs:81", "has": "PrivateAccessLogsSweep"}]` |  |  |  |  |  |  |  |
| Hexpm database | database |  | Hexpm | Postgres | The relational data of the registry. | lib/hexpm/repo.ex, priv/repo/structure.sql, priv/repo/migrations, lib/hexpm/ecto | `[{"at": "lib/hexpm/repo.ex:110", "has": "Ecto.Adapters.Postgres"}]` |  |  |  |  |  |  |  |
| User | entità |  | Hexpm database | Hexpm database | A person or an organization's account, with its linked providers. | lib/hexpm/accounts/user.ex, lib/hexpm/accounts/user_provider.ex, lib/hexpm/accounts/reserved_username.ex, store:hexpm-db/users | `[{"at": "lib/hexpm/accounts/user.ex:9", "has": "schema \"users\""}]` |  |  |  |  |  |  |  |
| E-mail address | entità |  | Hexpm database | Hexpm database | An address of a user and whether it is verified. | lib/hexpm/accounts/email.ex, lib/hexpm/accounts/blocked_email_domain.ex, store:hexpm-db/emails | `[{"at": "lib/hexpm/accounts/email.ex:10", "has": "schema \"emails\""}]` |  |  |  |  |  |  |  |
| API key | entità |  | Hexpm database | Hexpm database | A key of a user or an organization with its permissions. | lib/hexpm/accounts/key.ex, store:hexpm-db/keys | `[{"at": "lib/hexpm/accounts/key.ex:13", "has": "schema \"keys\""}]` |  |  |  |  |  |  |  |
| Session | entità |  | Hexpm database | Hexpm database | A browser, OAuth or key session. | lib/hexpm/user_session.ex, store:hexpm-db/user_sessions | `[{"at": "lib/hexpm/user_session.ex:9", "has": "schema \"user_sessions\""}]` |  |  |  |  |  |  |  |
| Password reset | entità |  | Hexpm database | Hexpm database | A pending request to reset a password or to delete an account. | lib/hexpm/accounts/password_reset.ex, lib/hexpm/accounts/account_deletion_request.ex, store:hexpm-db/password_resets, store:hexpm-db/account_deletion_requests | `[{"at": "lib/hexpm/accounts/password_reset.ex:4", "has": "schema \"password_resets\""}]` |  |  |  |  |  |  |  |
| OAuth grant | entità |  | Hexpm database | Hexpm database | An OAuth client with the codes and tokens issued to it. | lib/hexpm/oauth/client.ex, lib/hexpm/oauth/authorization_code.ex, lib/hexpm/oauth/device_code.ex, lib/hexpm/oauth/token.ex, store:hexpm-db/oauth_clients, store:hexpm-db/authorization_codes, store:hexpm-db/device_codes, store:hexpm-db/oauth_tokens | `[{"at": "lib/hexpm/oauth/token.ex:8", "has": "schema \"oauth_tokens\""}]` |  |  |  |  |  |  |  |
| Organization | entità |  | Hexpm database | Hexpm database | An organization with its members and its billing state. | lib/hexpm/accounts/organization.ex, lib/hexpm/accounts/organization_user.ex, store:hexpm-db/organizations, store:hexpm-db/organization_users | `[{"at": "lib/hexpm/accounts/organization.ex:8", "has": "schema \"organizations\""}]` |  |  |  |  |  |  |  |
| Organization invitation | entità |  | Hexpm database | Hexpm database | An invitation to an organization or the block of its invitations. | lib/hexpm/accounts/organization_invitation.ex, lib/hexpm/accounts/organization_invitation_block.ex, store:hexpm-db/organization_invitations | `[{"at": "lib/hexpm/accounts/organization_invitation.ex:9", "has": "schema \"organization_invitations\""}]` |  |  |  |  |  |  |  |
| Organization recovery request | entità |  | Hexpm database | Hexpm database | A recovery of an organization without an admin. | lib/hexpm/accounts/organization_recovery.ex, store:hexpm-db/organization_recoveries | `[{"at": "lib/hexpm/accounts/organization_recovery.ex:6", "has": "schema \"organization_recoveries\""}]` |  |  |  |  |  |  |  |
| Organization domain | entità |  | Hexpm database | Hexpm database | A domain the organization proved to own. | lib/hexpm/accounts/organization_domain.ex, store:hexpm-db/organization_domains | `[{"at": "lib/hexpm/accounts/organization_domain.ex:13", "has": "schema \"organization_domains\""}]` |  |  |  |  |  |  |  |
| Sign-on connection | entità |  | Hexpm database | Hexpm database | The identity provider of an organization, with the identities, the open sign-ins, the sessions and the failures. | lib/hexpm/accounts/sso/connection.ex, lib/hexpm/accounts/sso/identity.ex, lib/hexpm/accounts/sso/org_session.ex, lib/hexpm/accounts/sso/transaction.ex, lib/hexpm/accounts/sso/failure.ex, lib/hexpm/accounts/sso/authorization.ex, store:hexpm-db/organization_sso_connections, store:hexpm-db/organization_sso_sessions | `[{"at": "lib/hexpm/accounts/sso/connection.ex:6", "has": "organization_sso_connections"}]` |  |  |  |  |  |  |  |
| Provisioned member | entità |  | Hexpm database | Hexpm database | A member that an identity provider manages. | lib/hexpm/accounts/scim/resource.ex, store:hexpm-db/organization_scim_resources | `[{"at": "lib/hexpm/accounts/scim/resource.ex:17", "has": "organization_scim_resources"}]` |  |  |  |  |  |  |  |
| Package | entità |  | Hexpm database | Hexpm database | A package of the public or of a private repository. | lib/hexpm/repository/package.ex, lib/hexpm/repository/package_dependant.ex, lib/hexpm/repository/repository.ex, store:hexpm-db/packages, store:hexpm-db/repositories | `[{"at": "lib/hexpm/repository/package.ex:10", "has": "schema \"packages\""}]` |  |  |  |  |  |  |  |
| Release | entità |  | Hexpm database | Hexpm database | A version of a package with its requirements, its retirement and its documentation files. | lib/hexpm/repository/release.ex, lib/hexpm/repository/requirement.ex, lib/hexpm/repository/release_doc_files.ex, store:hexpm-db/releases, store:hexpm-db/requirements | `[{"at": "lib/hexpm/repository/release.ex:8", "has": "schema \"releases\""}]` |  |  |  |  |  |  |  |
| Package owner | entità |  | Hexpm database | Hexpm database | Who maintains a package and at what level. | lib/hexpm/repository/package_owner.ex, store:hexpm-db/package_owners | `[{"at": "lib/hexpm/repository/package_owner.ex:4", "has": "schema \"package_owners\""}]` |  |  |  |  |  |  |  |
| Staged release | entità |  | Hexpm database | Hexpm database | A release or documentation that waits for approval. | lib/hexpm/repository/staged_release.ex, store:hexpm-db/staged_releases | `[{"at": "lib/hexpm/repository/staged_release.ex:4", "has": "schema \"staged_releases\""}]` |  |  |  |  |  |  |  |
| Download | entità |  | Hexpm database | Hexpm database | The downloads of a release per day, with two materialized views. | lib/hexpm/repository/download.ex, lib/hexpm/repository/package_download.ex, lib/hexpm/repository/release_download.ex, store:hexpm-db/downloads | `[{"at": "lib/hexpm/repository/download.ex:6", "has": "schema \"downloads\""}]` |  |  |  |  |  |  |  |
| Hex install | entità |  | Hexpm database | Hexpm database | A version of the Hex archive with the Elixir versions it supports. | lib/hexpm/repository/install.ex, lib/hexpm/repository/installs.ex, store:hexpm-db/installs | `[{"at": "lib/hexpm/repository/install.ex:4", "has": "schema \"installs\""}]` |  |  |  |  |  |  |  |
| Dependency policy | entità |  | Hexpm database | Hexpm database | The rules an organization sets on dependencies. | lib/hexpm/repository/policy.ex, store:hexpm-db/policies | `[{"at": "lib/hexpm/repository/policy.ex:29", "has": "schema \"policies\""}]` |  |  |  |  |  |  |  |
| Workload identity | entità |  | Hexpm database | Hexpm database | A CI workload that may publish a package. | lib/hexpm/workload_identities/workload_identity.ex, store:hexpm-db/workload_identities | `[{"at": "lib/hexpm/workload_identities/workload_identity.ex:14", "has": "schema \"workload_identities\""}]` |  |  |  |  |  |  |  |
| Security advisory | entità |  | Hexpm database | Hexpm database | An advisory with the versions it affects. | lib/hexpm/security/advisory.ex, lib/hexpm/security/advisory_affected_version.ex, lib/hexpm/security/advisory_reference.ex, store:hexpm-db/security_advisories | `[{"at": "lib/hexpm/security/advisory.ex:12", "has": "schema \"security_advisories\""}]` |  |  |  |  |  |  |  |
| Secret finding | entità |  | Hexpm database | Hexpm database | A secret found inside a release. | lib/hexpm/secret_scan/finding.ex, lib/hexpm/secret_scan/scan.ex, store:hexpm-db/secret_findings, store:hexpm-db/secret_scans | `[{"at": "lib/hexpm/secret_scan/finding.ex:14", "has": "schema \"secret_findings\""}]` |  |  |  |  |  |  |  |
| Package report | entità |  | Hexpm database | Hexpm database | A report on a package and whom it disclosed to Varsel. | lib/hexpm/package_reports/report.ex, lib/hexpm/package_reports/disclosure.ex, store:hexpm-db/package_reports, store:hexpm-db/varsel_disclosures | `[{"at": "lib/hexpm/package_reports/report.ex:4", "has": "schema \"package_reports\""}]` |  |  |  |  |  |  |  |
| Audit log entry | entità |  | Hexpm database | Hexpm database | What an account or an administrative task did. | lib/hexpm/accounts/audit_log.ex, lib/hexpm/admin_tasks/audit_log.ex, store:hexpm-db/audit_logs, store:hexpm-db/admin_audit_logs | `[{"at": "lib/hexpm/accounts/audit_log.ex:4", "has": "schema \"audit_logs\""}]` |  |  |  |  |  |  |  |
| Outbox message | entità |  | Hexpm database | Hexpm database | A message that waits for delivery. | lib/hexpm/emails/outbox_entry.ex, store:hexpm-db/email_outbox_entries | `[{"at": "lib/hexpm/emails/outbox_entry.ex:4", "has": "email_outbox_entries"}]` |  |  |  |  |  |  |  |
| Short link | entità |  | Hexpm database | Hexpm database | A short address and its target. | lib/hexpm/short_urls/short_url.ex, lib/hexpm/short_urls/target.ex, store:hexpm-db/short_urls | `[{"at": "lib/hexpm/short_urls/short_url.ex:34", "has": "schema \"short_urls\""}]` |  |  |  |  |  |  |  |
| Blocked address | entità |  | Hexpm database | Hexpm database | A blocked address and the shared counters of the throttles. | lib/hexpm/block_address/entry.ex, lib/hexpm/rate_limit.ex, store:hexpm-db/blocked_addresses, store:hexpm-db/rate_limits | `[{"at": "lib/hexpm/block_address/entry.ex:5", "has": "blocked_addresses"}]` |  |  |  |  |  |  |  |
| Local store folder | filesystem |  | Object store |  | The folder that stands for every bucket in development and in the hex environment. | lib/hexpm/store/local.ex | `[{"at": "lib/hexpm/store/local.ex:124", "has": "\"store\""}]` |  |  |  |  |  |  |  |
| Temporary folder | filesystem |  | Registry core |  | The tarballs and unpacked packages of the running jobs and uploads. | lib/hexpm/tmp_dir.ex | `[{"at": "lib/hexpm/tmp_dir.ex:21", "has": "File.mkdir_p!"}]` |  |  |  |  |  |  |  |
| Geolocation database | filesystem |  | Accounts |  | The file of countries by address that the image carries. | lib/hexpm/geo/geolix.ex | `[{"at": "config/runtime.exs:172", "has": "HEXPM_GEOIP_COUNTRY_PATH"}]` |  |  |  |  |  |  |  |
| Billing token file | filesystem |  | Billing client |  | The file with the token of the billing service, read at every call. | lib/hexpm/billing/hexpm.ex | `[{"at": "lib/hexpm/billing/hexpm.ex:142", "has": "File.read!"}]` |  |  |  |  |  |  |  |
| Repository file | entità |  | Object store | AWS S3, Local store folder | Package tarballs, documentation archives, staged files and signed registry objects. | lib/hexpm/repository/assets.ex, store:buckets/repo_bucket | `[{"at": "config/runtime.exs:66", "has": "HEXPM_REPO_BUCKET"}]` |  |  |  |  |  |  |  |
| Documentation page | entità |  | Object store | Cloud Storage, Local store folder | The pages of the documentation of public and private packages. | lib/hexpm/hexdocs/bucket.ex, store:buckets/docs_bucket, store:buckets/docs_private_bucket | `[{"at": "config/runtime.exs:72", "has": "HEXPM_DOCS_BUCKET"}]` |  |  |  |  |  |  |  |
| Preview file | entità |  | Object store | Cloud Storage, Local store folder | The unpacked files of every release. | lib/hexpm/preview/bucket.ex, store:buckets/preview_bucket | `[{"at": "config/runtime.exs:73", "has": "HEXPM_PREVIEW_BUCKET"}]` |  |  |  |  |  |  |  |
| Diff result | entità |  | Object store | Cloud Storage, Local store folder | The computed differences between two releases. | lib/hexpm/diff/cache.ex, store:buckets/diff_bucket | `[{"at": "config/runtime.exs:74", "has": "HEXPM_DIFF_BUCKET"}]` |  |  |  |  |  |  |  |
| CDN log | entità |  | Object store | Cloud Storage, Local store folder | The request logs of the CDN, read for the statistics. | lib/hexpm/repository/downloads_worker.ex, store:buckets/logs_bucket | `[{"at": "config/runtime.exs:67", "has": "HEXPM_LOGS_BUCKET"}]` |  |  |  |  |  |  |  |
| Private access log | entità |  | Object store | Cloud Storage, Local store folder | The access logs of private documentation and packages, by organization. | lib/hexpm/accounts/private_access_logs_sweep.ex, store:buckets/access_logs_private_bucket | `[{"at": "config/config.exs:19", "has": "access_logs_private_bucket"}]` |  |  |  |  |  |  |  |
| Audit archive | entità |  | Object store | Cloud Storage, Local store folder | The records archived before their deletion. | lib/hexpm/purge_expired_records.ex, store:buckets/audit_bucket | `[{"at": "config/runtime.exs:71", "has": "HEXPM_AUDIT_BUCKET"}]` |  |  |  |  |  |  |  |
| Deletion record | entità |  | Object store | Cloud Storage, Local store folder | The organizations whose data the backup has to forget. | lib/hexpm/backups.ex, store:buckets/deletions_bucket | `[{"at": "config/runtime.exs:75", "has": "HEXPM_DELETIONS_BUCKET"}]` |  |  |  |  |  |  |  |
| Build and release | altro |  | Hexpm |  | The CI workflows, the image and the Mix tasks that prepare it. | .github, Dockerfile, rel, docker-compose.yaml, config, lib/mix | `[{"at": ".github/workflows/main.yml:1", "has": "name: CI"}]` |  |  |  |  |  |  |  |
| CI workflow | altro |  | Build and release |  | Format, tests, the Hex client's suite and the image. | .github/workflows/main.yml | `[{"at": ".github/workflows/main.yml:3", "has": "push, pull_request"}]` |  |  |  |  |  |  |  |
| Security workflows | altro |  | Build and release |  | Code scanning, dependency review, dependency submission and automatic updates. | .github/workflows/codeql.yml, .github/workflows/dependency-review.yml, .github/workflows/dependency-submission.yml, .github/dependabot.yml | `[{"at": ".github/workflows/codeql.yml:1", "has": "CodeQL Advanced"}]` |  |  |  |  |  |  |  |
| Release image | altro |  | Build and release |  | The container image with the Elixir release. | Dockerfile, rel, lib/mix/tasks/download_geoip.ex, lib/mix/tasks/generate_lumis_css.ex | `[{"at": "Dockerfile:66", "has": "release"}]` |  |  |  |  |  |  |  |
| Test suite | altro |  | Build and release |  | The ExUnit tests with their fixtures and helpers. | test | `[{"at": "test/test_helper.exs:2", "has": "ExUnit.start"}]` |  |  |  |  |  |  |  |
| Development data | altro |  | Build and release |  | The sample accounts and packages of a local database. | priv/repo/seeds.exs, priv/fake, lib/hexpm/factory.ex, lib/hexpm/fake.ex | `[{"at": "priv/repo/seeds.exs:7", "has": "Hexpm.setup()"}]` |  |  |  |  |  |  |  |
| Visitor | attore | external |  |  | Anyone who looks for packages. |  | `[{"at": "lib/hexpm_web/router.ex:195", "has": "get \"/\""}]` |  | lib/hexpm_web/router.ex:195, lib/hexpm_web/router.ex:330 |  |  |  |  |  |
| Account holder | attore | external |  |  | A person with an account. |  | `[{"at": "lib/hexpm_web/router.ex:289", "has": "DashboardController"}]` |  | lib/hexpm_web/router.ex:453, lib/hexpm_web/router.ex:201 |  |  |  |  |  |
| Package maintainer | attore | external |  |  | A person who owns packages. |  | `[{"at": "lib/hexpm_web/router.ex:353", "has": "PackageOwnerController, :create"}]` |  | lib/hexpm_web/router.ex:353, lib/hexpm_web/router.ex:264 |  |  |  |  |  |
| Organization admin | attore | external |  |  | A person who manages an organization. |  | `[{"at": "lib/hexpm_web/router.ex:505", "has": "OrganizationController, :create"}]` |  | lib/hexpm_web/router.ex:505, lib/hexpm_web/router.ex:514 |  |  |  |  |  |
| Moderator | attore | external |  |  | A person with the mod role. |  | `[{"at": "lib/hexpm_web/controllers/dashboard/admin_controller.ex:10", "has": "requires_mod"}]` |  | lib/hexpm_web/controllers/dashboard/admin_controller.ex:10 |  |  |  |  |  |
| Operator | attore | external |  |  | Who runs the deployment and its console. |  | `[{"at": "lib/hexpm/release_tasks.ex:29", "has": "def migrate"}]` |  | lib/hexpm/release_tasks.ex:29, lib/hexpm/write_mode_pub_sub.ex:10 |  |  |  |  |  |
| Contributor | attore | external |  |  | Who pushes commits to the repository. |  | `[{"at": ".github/workflows/main.yml:3", "has": "push, pull_request"}]` |  | .github/workflows/main.yml:3 |  |  |  |  |  |
| Browser | dispositivo | external |  |  | The browser that shows the website. |  | `[{"at": "lib/hexpm_web/router.ex:14", "has": "pipeline :browser"}]` |  | lib/hexpm_web/router.ex:14 |  |  |  |  |  |
| Hex client | applicazione | external |  |  | The hex, rebar3 and gleam clients on a developer's machine. |  | `[{"at": "README.md:11", "has": "client repository"}]` |  | lib/hexpm_web/router.ex:653, README.md:11 | piattaforma di integrazione | package client of the developers | calls the HTTP API and downloads the registry from the CDN |  |  |
| Postgres | database | external |  |  | The database server. |  | `[{"at": "docker-compose.yaml:3", "has": "postgres:14"}]` |  | docker-compose.yaml:3, lib/hexpm/repo.ex:110 | provider | relational database | SQL connection | postgresql |  |
| AWS S3 | servizio o API | external |  |  | The bucket of the package repository; its events fill the two queues. |  | `[{"at": "lib/hexpm/store/s3.ex:4", "has": "ExAws.S3"}]` |  | lib/hexpm/store/s3.ex:4, config/runtime.exs:66 | provider | storage of package files and registry | API calls | aws.s3 |  |
| AWS SQS | servizio o API | external |  |  | The queues that receive the events of the repository bucket. |  | `[{"at": "config/prod.exs:8", "has": "BroadwaySQS.Producer"}]` |  | config/runtime.exs:236, config/prod.exs:8 | provider | queues of storage events | long polling by Broadway | aws.sqs |  |
| Cloud Storage | servizio o API | external |  |  | The buckets named with the gcs, prefix. |  | `[{"at": "lib/hexpm/store/gcs.ex:5", "has": "storage.googleapis.com"}]` |  | lib/hexpm/store/gcs.ex:5, config/runtime.exs:235 | provider | storage of documentation, previews, diffs and logs | XML API calls with a service account's token | gcp.gcs |  |
| Google Compute | servizio o API | external |  |  | The metadata server of the machine, in production. |  | `[{"at": "lib/hexpm/application.ex:273", "has": "source: {:metadata"}]` |  | lib/hexpm/application.ex:273 | provider | source of the service account's token | metadata server read by Goth | gcp.gce |  |
| Kubernetes | servizio o API | external |  |  | The cluster that runs the web and the worker pods. |  | `[{"at": "config/prod.exs:43", "has": "Cluster.Strategy.Kubernetes"}]` |  | config/prod.exs:43, rel/env.sh.eex:13 | provider | cluster that runs the pods | DNS discovery of the other pods | kubernetes |  |
| Fastly | servizio o API | external |  |  | The CDN before the repository and the documentation. |  | `[{"at": "lib/hexpm/cdn/fastly.ex:39", "has": "api.fastly.com"}]` |  | lib/hexpm/cdn/fastly.ex:39, config/runtime.exs:90 | provider | content delivery network | purge calls, probes and the list of its addresses | fastly |  |
| Sendgrid | servizio o API | external |  |  | The mail provider of production. |  | `[{"at": "config/config.exs:149", "has": "Swoosh.Adapters.Sendgrid"}]` |  | config/config.exs:149 | provider | outgoing e-mail | API calls by Swoosh | sendgrid |  |
| GitHub OAuth | autenticazione | external |  |  | The sign-in of GitHub. |  | `[{"at": "config/config.exs:204", "has": "Ueberauth.Strategy.Github"}]` |  | config/config.exs:204, lib/hexpm_web/controllers/auth_controller.ex:5 | provider | sign-in with a GitHub account | OAuth redirect by Ueberauth | github.oauth |  |
| GitHub | servizio o API | external |  |  | The GitHub API and its secret scanning partner programme. |  | `[{"at": "lib/hexpm/github/secret_scanning.ex:14", "has": "api.github.com"}]` |  | lib/hexpm/github/secret_scanning.ex:14, lib/hexpm/hexdocs/source_repo/github.ex:3, lib/hexpm/workload_identities/provider/github.ex:11 | piattaforma di integrazione | reports of leaked keys, tags of special packages and ids of repositories | webhook and API calls | github |  |
| Github Actions | servizio o API | external |  |  | The CI whose jobs publish with a workload identity, and which tests and builds this repository. |  | `[{"at": "lib/hexpm/workload_identities/provider/github.ex:10", "has": "token.actions.githubusercontent.com"}]` |  | lib/hexpm/workload_identities/provider/github.ex:10, .github/workflows/main.yml:1 | provider | issuer of workload tokens, and CI of this repository | OpenID Connect tokens and workflows | github.actions |  |
| GitHub CodeQL | servizio o API | external |  |  | The code scanning of GitHub. |  | `[{"at": ".github/workflows/codeql.yml:32", "has": "codeql-action/init"}]` |  | .github/workflows/codeql.yml:32 | provider | scan of the workflows | CI action | github.codeql |  |
| Google Container Registry | servizio o API | external |  |  | The registry that receives the release image. |  | `[{"at": ".github/workflows/main.yml:282", "has": "registry: gcr.io"}]` |  | .github/workflows/main.yml:282, .github/workflows/main.yml:290 | provider | registry of the image | image push from CI | google-container-registry |  |
| Identity provider | autenticazione | external |  |  | The OpenID Connect provider that each organization configures. |  | `[{"at": "lib/hexpm/accounts/sso/oidc/oidcc.ex:58", "has": "create_redirect_url"}]` |  | lib/hexpm/accounts/sso/oidc/oidcc.ex:58, lib/hexpm_web/router.ex:748 | piattaforma di integrazione | sign-on and provisioning of an organization's members | OpenID Connect and SCIM |  |  |
| Typesense | servizio o API | external |  |  | The index that the documentation's search reads. |  | `[{"at": "lib/hexpm/hexdocs/search/typesense.ex:41", "has": "documents/import"}]` |  | lib/hexpm/hexdocs/search/typesense.ex:42, config/runtime.exs:238 | provider | search index of the documentation | API calls | typesense |  |
| Sentry | servizio o API | external |  |  | The collector of errors. |  | `[{"at": "lib/hexpm/application.ex:7", "has": "Sentry.LoggerHandler"}]` |  | lib/hexpm/application.ex:7, config/runtime.exs:145, .github/workflows/main.yml:308 | provider | error reports and monitors of the jobs | events sent by the SDK and releases created by CI | sentry |  |
| Prometheus | servizio o API | external |  |  | The collector that scrapes every pod. |  | `[{"at": "lib/hexpm/application.ex:237", "has": "PromEx.Plug"}]` |  | lib/hexpm/application.ex:237, config/runtime.exs:185 | provider | collection of metrics | scrape of the metrics port | prometheus |  |
| Slack | servizio o API | external |  |  | The channel of the operators' notices. |  | `[{"at": "config/runtime.exs:77", "has": "HEXPM_SLACK_WEBHOOK_URL"}]` |  | lib/hexpm/slack.ex:20, config/runtime.exs:77 | provider | notices to the operators | incoming webhook | slack |  |
| hCaptcha | servizio o API | external |  |  | The captcha of the sign-up, reset, verification and report forms. |  | `[{"at": "lib/hexpm_web/captcha.ex:5", "has": "hcaptcha.com/siteverify"}]` |  | lib/hexpm_web/captcha.ex:5, assets/js/hooks/hcaptcha.js:12 | provider | check that a form is sent by a person | widget in the page and verification call | hcaptcha |  |
| Have I Been Pwned | servizio o API | external |  |  | The range service of breached passwords. |  | `[{"at": "lib/hexpm/pwned/hexpm.ex:7", "has": "api.pwnedpasswords.com"}]` |  | lib/hexpm/pwned/hexpm.ex:7, config/prod.exs:11 | provider | check of breached passwords | API calls |  |  |
| OSV | servizio o API | external |  |  | The open database of vulnerabilities. |  | `[{"at": "lib/hexpm/security/updater.ex:17", "has": "osv-vulnerabilities"}]` |  | lib/hexpm/security/updater.ex:17 | piattaforma di integrazione | source of the security advisories | periodic download of an archive |  |  |
| Varsel | servizio o API | external |  |  | The vulnerability reporting service of the Erlang Ecosystem Foundation. |  | `[{"at": "config/config.exs:64", "has": "cna.erlef.org"}]` |  | config/config.exs:64, lib/hexpm/package_reports/varsel.ex:32 | piattaforma di integrazione | coordination of vulnerability reports | signed API calls in both directions |  |  |
| Hex billing | servizio o API | unseen |  |  | The billing service: customers, seats, invoices and the report of who pays. |  | `[{"at": "README.md:157", "has": "hexpm_billing running locally"}]` |  | config/runtime.exs:93, README.md:157 |  |  |  |  | The hexpm_billing repository, started on its own on port 4001 (README.md:157) |
| Stripe | servizio o API | external |  |  | The processor that confirms a card payment in the browser. |  | `[{"at": "lib/hexpm_web/templates/dashboard/organization/components/billing_subscription.ex:314", "has": "confirmCardPayment"}]` |  | lib/hexpm_web/templates/dashboard/organization/components/billing_subscription.ex:313, lib/hexpm_web/router.ex:40 | provider | payment processor | script in the billing page; the server side is in Hex billing | stripe |  |
| Plausible | servizio o API | external |  |  | The visit statistics, served from the s. host. |  | `[{"at": "lib/hexpm_web/templates/layout/root.html.heex:73", "has": "plausible.init"}]` |  | lib/hexpm_web/templates/layout/root.html.heex:68, lib/hexpm_web/plugs/content_security_policy.ex:46 | provider | statistics of the site's visits | script in the page, only where the host is set | plausible |  |
| Gravatar | servizio o API | external |  |  | The pictures of users and organizations. |  | `[{"at": "lib/hexpm_web/views/view_helpers.ex:281", "has": "gravatar.com/avatar"}]` |  | lib/hexpm_web/views/view_helpers.ex:281, lib/hexpm_web/router.ex:33 | provider | profile pictures | image address built from the hash of the e-mail | gravatar |  |
| Image proxy | servizio o API | external |  |  | The proxy that serves the remote images of a README. |  | `[{"at": "lib/hexpm_web/readme/url_rewriter.ex:146", "has": "/fetch/"}]` |  | lib/hexpm_web/readme/url_rewriter.ex:146, config/runtime.exs:97 | provider | proxy of the remote images of README files | signed image address |  |  |
| DNS | servizio o API | external |  |  | The TXT records of the organizations' domains. |  | `[{"at": "lib/hexpm/accounts/organization_domains.ex:283", "has": ":inet_res.resolve"}]` |  | lib/hexpm/accounts/organization_domains.ex:283 | provider | proof that an organization owns a domain | TXT lookups |  |  |
| DB-IP | servizio o API | external |  |  | The publisher of the IP to country file. |  | `[{"at": "lib/mix/tasks/download_geoip.ex:23", "has": "download.db-ip.com"}]` |  | lib/mix/tasks/download_geoip.ex:23 | provider | source of the geolocation database | download while the image is built |  |  |

## 4. Flows

### Account sign-up

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Create account, Request guard, hCaptcha, Accounts, User, E-mail, Sendgrid |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Create account | the sign-up form is sent |

**Effects**

| node | what |
| --- | --- |
| User | an account that is not confirmed |
| Sendgrid | a verification message |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Create account | username, e-mail and password | attiva | lib/hexpm_web/templates/signup/show.html.heex:12 | ~p"/signup" |
| 2 | Create account | Request guard | captcha response | chiama | lib/hexpm_web/controllers/signup_controller.ex:22 | Captcha.verify |
| 3 | Request guard | hCaptcha | captcha response | chiama | lib/hexpm_web/captcha.ex:23 | @verify_endpoint |
| 4 | Create account | Accounts | new user | chiama | lib/hexpm_web/controllers/signup_controller.ex:23 | Users.add |
| 5 | Accounts | User | user with its first address | scrive | lib/hexpm/accounts/users.ex:82 | Multi.insert(:user |
| 6 | Accounts | E-mail | verification message | chiama | lib/hexpm/accounts/users.ex:96 | Emails.verification |
| 7 | E-mail | Sendgrid | message | trasferisce | config/config.exs:149 | Swoosh.Adapters.Sendgrid |

### E-mail address verification

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Account holder, Create account, Accounts, E-mail address |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Create account | GET /email/verify |

**Effects**

| node | what |
| --- | --- |
| E-mail address | the address is verified |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account holder | Create account | key of the link | attiva | lib/hexpm_web/router.ex:221 | /email/verify |
| 2 | Create account | Accounts | username, address and key | chiama | lib/hexpm_web/controllers/email_verification_controller.ex:31 | Users.verify_email |
| 3 | Accounts | E-mail address | verified flag | scrive | lib/hexpm/accounts/users.ex:482 | Email.verify(email) \|> Repo.update() |

### Password sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Account holder, Log in, Accounts, User, Have I Been Pwned, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Log in | the sign-in form is sent |

**Effects**

| node | what |
| --- | --- |
| Session | an open session, or a request of the second factor |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account holder | Log in | username and password | attiva | lib/hexpm_web/templates/login/show.html.heex:9 | ~p"/login" |
| 2 | Log in | Accounts | username and password | chiama | lib/hexpm_web/controllers/login_controller.ex:20 | password_auth |
| 3 | User | Accounts | user with its password hash | legge | lib/hexpm/accounts/auth.ex:89 | Users.get |
| 4 | Log in | Accounts | password to check against breaches | chiama | lib/hexpm_web/controllers/login_controller.ex:22 | password_breached? |
| 5 | Accounts | Have I Been Pwned | prefix of the password's hash | chiama | lib/hexpm/pwned/hexpm.ex:31 | HTTP.get |
| 6 | Accounts | Session | browser session | scrive | lib/hexpm/user_sessions.ex:84 | insert(:session |

### Second factor check

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Account holder, Log in, Accounts, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Log in | the code or a recovery code is sent |

**Effects**

| node | what |
| --- | --- |
| Session | an open session |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account holder | Log in | code of the authenticator | attiva | lib/hexpm_web/templates/tfa_auth/show.html.heex:5 | ~p"/tfa" |
| 2 | Log in | Accounts | secret and code | chiama | lib/hexpm_web/controllers/tfa_auth_controller.ex:21 | token_valid? |
| 3 | Log in | Accounts | recovery code | chiama | lib/hexpm_web/controllers/tfa_recovery_controller.ex:13 | tfa_recover |
| 4 | Accounts | Session | browser session | scrive | lib/hexpm/user_sessions.ex:84 | insert(:session |

### GitHub sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Account holder, Log in, GitHub OAuth, Accounts, User, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Log in | the GitHub button is pressed |

**Effects**

| node | what |
| --- | --- |
| Session | an open session |
| User | a new user, where the identity is unknown and a username is chosen |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account holder | Log in | choice of GitHub | attiva | lib/hexpm_web/router.ex:227 | /auth/:provider |
| 2 | Log in | GitHub OAuth | redirect to the authorization | chiama | lib/hexpm_web/controllers/auth_controller.ex:5 | plug Ueberauth |
| 3 | GitHub OAuth | Log in | identity with its verified addresses | trasferisce | lib/hexpm_web/router.ex:228 | /auth/:provider/callback |
| 4 | Log in | Accounts | id at the provider | chiama | lib/hexpm_web/controllers/auth_controller.ex:87 | Auth.provider_auth |
| 5 | Log in | Accounts | new user with its provider | chiama | lib/hexpm_web/controllers/auth_controller.ex:285 | add_from_oauth_with_provider |
| 6 | Accounts | User | user linked to GitHub | scrive | lib/hexpm/accounts/users.ex:786 | build_from_oauth |
| 7 | Accounts | Session | browser session | scrive | lib/hexpm/user_sessions.ex:84 | insert(:session |

### Organization sign-in through its identity provider

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Account holder, Organization sign-on, Single sign-on, Identity provider, Sign-on connection |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Organization sign-on | GET /sso/org/:organization |

**Effects**

| node | what |
| --- | --- |
| Sign-on connection | an organization session, or a link to confirm |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account holder | Organization sign-on | organization | attiva | lib/hexpm_web/router.ex:234 | /sso/org/:organization |
| 2 | Organization sign-on | Single sign-on | start of the sign-in | chiama | lib/hexpm_web/controllers/sso_controller.ex:63 | SSO.start_login |
| 3 | Organization sign-on | Identity provider | redirect to the authorization | chiama | lib/hexpm_web/controllers/sso_controller.ex:72 | redirect(external: uri) |
| 4 | Identity provider | Organization sign-on | state and code | trasferisce | lib/hexpm_web/router.ex:230 | /sso/callback/:organization |
| 5 | Organization sign-on | Single sign-on | code | chiama | lib/hexpm_web/controllers/sso_controller.ex:287 | SSO.exchange_code |
| 6 | Single sign-on | Identity provider | code for the identity's claims | chiama | lib/hexpm/accounts/sso/oidc/oidcc.ex:213 | Oidcc.Token.retrieve |
| 7 | Single sign-on | Sign-on connection | session of the organization | scrive | lib/hexpm/accounts/sso.ex:1320 | insert_or_update! |

### Password reset

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Account holder, Reset your password, Request guard, hCaptcha, Accounts, Password reset, E-mail, Sendgrid, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Reset your password | the reset form is sent |

**Effects**

| node | what |
| --- | --- |
| User | the new password, with sessions and tokens revoked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account holder | Reset your password | username or address | attiva | lib/hexpm_web/templates/password_reset/show.html.heex:6 | ~p"/password/reset" |
| 2 | Reset your password | Request guard | captcha response | chiama | lib/hexpm_web/controllers/password_reset_controller.ex:9 | Captcha.verify |
| 3 | Request guard | hCaptcha | captcha response | chiama | lib/hexpm_web/captcha.ex:23 | @verify_endpoint |
| 4 | Reset your password | Accounts | request | chiama | lib/hexpm_web/controllers/password_reset_controller.ex:10 | password_reset_init |
| 5 | Accounts | Password reset | pending reset | scrive | lib/hexpm/accounts/users.ex:497 | insert(:reset |
| 6 | Accounts | E-mail | message with the link | chiama | lib/hexpm/accounts/users.ex:501 | password_reset_request |
| 7 | E-mail | Sendgrid | message | trasferisce | config/config.exs:149 | Swoosh.Adapters.Sendgrid |
| 8 | Reset your password | Accounts | key and new password | chiama | lib/hexpm_web/controllers/password_controller.ex:40 | password_reset_finish |
| 9 | Accounts | User | new password hash | scrive | lib/hexpm/accounts/users.ex:545 | update_password_no_check |

### Identity confirmation before a sensitive action

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Account holder, Verify your identity, Accounts, Log in |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Verify your identity | the confirmation form is sent |

**Effects**

| node | what |
| --- | --- |
| Verify your identity | the session is confirmed for an hour |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account holder | Verify your identity | password or code | attiva | lib/hexpm_web/templates/sudo/show.html.heex:48 | ~p"/sudo" |
| 2 | Verify your identity | Accounts | second factor code | chiama | lib/hexpm_web/controllers/sudo_controller.ex:133 | TFA.token_valid? |
| 3 | Log in | Verify your identity | confirmation after the GitHub callback | chiama | lib/hexpm_web/controllers/auth_controller.ex:375 | set_sudo_authenticated |

### Two-factor activation

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Account holder, Account security, Accounts, User, E-mail |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Account security | the code of the new authenticator is sent |

**Effects**

| node | what |
| --- | --- |
| User | second factor active |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account holder | Account security | first code | attiva | lib/hexpm_web/templates/dashboard/security/components/tfa_setup_modal.ex:106 | verify-tfa-code |
| 2 | Account security | Accounts | secret and code | chiama | lib/hexpm_web/controllers/dashboard/security_controller.ex:129 | Users.tfa_enable |
| 3 | Accounts | User | second factor with recovery codes | scrive | lib/hexpm/accounts/users.ex:404 | Multi.update( |
| 4 | Accounts | E-mail | notice | chiama | lib/hexpm/accounts/users.ex:416 | Emails.tfa_enabled |

### API key generation

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Account holder, User keys, Hex client, Accounts API, Accounts, API key, E-mail |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User keys | a key is generated |
| rotta | Accounts API | POST /api/keys |

**Effects**

| node | what |
| --- | --- |
| API key | the key exists and is shown once |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account holder | User keys | name and permissions | attiva | lib/hexpm_web/templates/dashboard/key/components/generate_key_modal.ex:42 | @create_key_path |
| 2 | User keys | Accounts | new key | chiama | lib/hexpm_web/controllers/dashboard/key_controller.ex:45 | Keys.create |
| 3 | Hex client | Accounts API | name and permissions | chiama | lib/hexpm_web/router.ex:719 | post "/keys" |
| 4 | Accounts API | Accounts | new key | chiama | lib/hexpm_web/controllers/api/key_controller.ex:70 | Keys.create |
| 5 | Accounts | API key | key | scrive | lib/hexpm/accounts/keys.ex:102 | insert(:key |
| 6 | Accounts | E-mail | notice | chiama | lib/hexpm/accounts/keys.ex:109 | api_key_created |

### Device authorization of a client

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Hex client, OAuth API, OAuth server, OAuth grant, Account holder, Client authorization |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | OAuth API | POST /api/oauth/device_authorization |
| controllo dell'interfaccia | Client authorization | the code is confirmed |

**Effects**

| node | what |
| --- | --- |
| Hex client | access and refresh tokens |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Hex client | OAuth API | client and scopes | chiama | lib/hexpm_web/router.ex:735 | device_authorization |
| 2 | OAuth API | OAuth server | request of a device code | chiama | lib/hexpm_web/controllers/api/oauth_controller.ex:57 | initiate_device_authorization |
| 3 | OAuth server | OAuth grant | device code | scrive | lib/hexpm/oauth/device_codes.ex:39 | Repo.insert |
| 4 | Account holder | Client authorization | code shown by the client | attiva | lib/hexpm_web/templates/device/show.html.heex:29 | ~p"/oauth/device" |
| 5 | Client authorization | OAuth server | granted scopes | chiama | lib/hexpm_web/controllers/device_controller.ex:200 | authorize_device |
| 6 | OAuth API | OAuth server | device code | chiama | lib/hexpm_web/controllers/api/oauth_controller.ex:165 | poll_device_token |

### OAuth authorization code grant

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Account holder, Client authorization, OAuth server, OAuth grant, OAuth API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Client authorization | GET /oauth/authorize |

**Effects**

| node | what |
| --- | --- |
| OAuth grant | a token of the client |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account holder | Client authorization | granted scopes | attiva | lib/hexpm_web/templates/shared/_authorization.html.eex:33 | @form_action |
| 2 | Client authorization | OAuth server | grant | chiama | lib/hexpm_web/controllers/oauth_controller.ex:136 | create_and_insert_for_user |
| 3 | OAuth server | OAuth grant | authorization code | scrive | lib/hexpm/oauth/authorization_codes.ex:44 | Repo.insert |
| 4 | OAuth API | OAuth server | code for tokens | chiama | lib/hexpm_web/controllers/api/oauth_controller.ex:119 | create_session_and_token_for_user |
| 5 | OAuth server | OAuth grant | token | scrive | lib/hexpm/oauth/tokens.ex:317 | Repo.insert |

### Token exchange of a CI workload

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Github Actions, OAuth API, Workload identities, Workload identity, OAuth grant |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | OAuth API | POST /api/oauth/token with the JWT bearer grant |

**Effects**

| node | what |
| --- | --- |
| OAuth grant | a token limited to a package or repository |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | OAuth API | signed token of the job | chiama | lib/hexpm_web/controllers/api/oauth_controller.ex:317 | WorkloadIdentities.verify |
| 2 | OAuth API | Workload identities | verified token and scope | chiama | lib/hexpm_web/controllers/api/oauth_controller.ex:340 | WorkloadIdentities.mint |
| 3 | Workload identities | Github Actions | request of the issuer's keys | chiama | lib/hexpm/workload_identities/oidc.ex:255 | HTTP.impl().get |
| 4 | Workload identity | Workload identities | identities that match the claims | legge | lib/hexpm/workload_identities.ex:937 | Repo.all |
| 5 | Workload identities | OAuth grant | short-lived token | scrive | lib/hexpm/workload_identities.ex:1116 | Repo.insert |

### Workload identity registration

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Package maintainer, Package settings, Workload identities, GitHub, Workload identity |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Package settings | the identity's form is sent |

**Effects**

| node | what |
| --- | --- |
| Workload identity | the workload may publish |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Package maintainer | Package settings | repository and workflow | attiva | lib/hexpm_web/router.ex:361 | PackageWorkloadIdentityController, :create |
| 2 | Package settings | Workload identities | new identity | chiama | lib/hexpm_web/controllers/package_workload_identity_controller.ex:86 | WorkloadIdentities.create |
| 3 | Workload identities | GitHub | names to resolve into permanent ids | chiama | lib/hexpm/workload_identities/provider/github.ex:281 | HTTP.impl().get |
| 4 | Workload identities | Workload identity | identity | scrive | lib/hexpm/workload_identities.ex:387 | insert(:workload_identity |

### Package publication

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Hex client, Publishing API, Temporary folder, Package publishing, Release, Repository file, CDN invalidation, Registry rebuild, CDN purge |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Publishing API | POST /api/publish |

**Effects**

| node | what |
| --- | --- |
| Release | the release exists |
| Registry rebuild | jobs queued |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Hex client | Publishing API | package tarball | chiama | lib/hexpm_web/router.ex:654 | ReleaseController, :publish |
| 2 | Publishing API | Temporary folder | unpacked tarball | scrive | lib/hexpm_web/controllers/api/release_controller.ex:300 | TmpDir.tmp_dir |
| 3 | Publishing API | Package publishing | tarball, metadata and checksums | chiama | lib/hexpm_web/controllers/api/release_controller.ex:207 | Releases.publish |
| 4 | Package publishing | Release | package and release | scrive | lib/hexpm/repository/releases.ex:298 | Repo.transaction |
| 5 | Package publishing | Repository file | tarball | scrive | lib/hexpm/repository/assets.ex:12 | put_file(:repo_bucket |
| 6 | Package publishing | CDN invalidation | key of the tarball | chiama | lib/hexpm/repository/assets.ex:62 | Hexpm.CDN.purge |
| 7 | CDN invalidation | CDN purge | purge job | attiva | lib/hexpm/cdn/cdn.ex:68 | Oban.insert! |
| 8 | Package publishing | Registry rebuild | package and repository to rebuild | attiva | lib/hexpm/repository/releases.ex:499 | enqueue_package |

### Release staging

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Publishing API, Package publishing, Repository file, Staged release, E-mail |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Publishing API | POST /api/publish where staging is required |

**Effects**

| node | what |
| --- | --- |
| Staged release | a release that waits for approval |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Publishing API | Package publishing | tarball of a package that requires approval | chiama | lib/hexpm_web/controllers/api/release_controller.ex:207 | Releases.publish |
| 2 | Package publishing | Repository file | tarball under staged/ | scrive | lib/hexpm/repository/staged_releases.ex:980 | put_file(:repo_bucket |
| 3 | Package publishing | Staged release | staged release | scrive | lib/hexpm/repository/staged_releases.ex:970 | insert_or_update |
| 4 | Package publishing | E-mail | notice to the approvers | chiama | lib/hexpm/repository/staged_releases.ex:1045 | Emails.staged_release |

### Staged release approval

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Package maintainer, Staged releases, Package publishing, Staged publication jobs, Staged release, Release, Repository file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Staged releases | the approve button is pressed |

**Effects**

| node | what |
| --- | --- |
| Release | the release is published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Package maintainer | Staged releases | approval with the checksum | attiva | lib/hexpm_web/templates/staged_release/show.html.heex:135 | "approve" |
| 2 | Staged releases | Package publishing | approval | chiama | lib/hexpm_web/controllers/staged_release_controller.ex:37 | StagedReleases.approve |
| 3 | Package publishing | Release | published release | scrive | lib/hexpm/repository/staged_releases.ex:441 | publish_transaction |
| 4 | Package publishing | Staged publication jobs | publication to complete | attiva | lib/hexpm/repository/staged_releases.ex:428 | StagedReleasePublishWorker.enqueue |
| 5 | Staged publication jobs | Package publishing | staged release | chiama | lib/hexpm/repository/staged_release_publish_worker.ex:11 | StagedReleases.complete_approval |
| 6 | Package publishing | Repository file | tarball of the approved release | scrive | lib/hexpm/repository/assets.ex:12 | put_file(:repo_bucket |
| 7 | Package publishing | Staged release | removal of the staged release | scrive | lib/hexpm/repository/staged_releases.ex:537 | Repo.delete! |

### Staged release rejection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Package maintainer, Staged releases, Package publishing, Staged release |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Staged releases | the reject button is pressed |

**Effects**

| node | what |
| --- | --- |
| Staged release | the staged release is gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Package maintainer | Staged releases | rejection | attiva | lib/hexpm_web/templates/staged_release/show.html.heex:145 | "reject" |
| 2 | Staged releases | Package publishing | rejection | chiama | lib/hexpm_web/controllers/staged_release_controller.ex:55 | StagedReleases.reject |
| 3 | Package publishing | Staged release | removal | scrive | lib/hexpm/repository/staged_releases.ex:580 | Repo.delete! |

### Registry rebuild and publication

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo, tecnico |
| nodes | Registry rebuild, Registry files, Package, Repository file, CDN invalidation, CDN purge |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Registry rebuild | a job of the registry queue |

**Effects**

| node | what |
| --- | --- |
| Repository file | new registry objects |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Registry rebuild | Registry files | packages or repository to build | chiama | lib/hexpm/repository/registry_worker.ex:303 | RegistryBuilder.packages |
| 2 | Package | Registry files | packages, releases and requirements | legge | lib/hexpm/repository/registry_builder.ex:454 | Repo.all |
| 3 | Registry files | Repository file | signed registry objects | scrive | lib/hexpm/repository/storage.ex:39 | Store.put(:repo_bucket |
| 4 | Registry rebuild | CDN invalidation | keys to purge | chiama | lib/hexpm/repository/registry_worker.ex:109 | Hexpm.CDN.purge |
| 5 | CDN invalidation | CDN purge | purge job | attiva | lib/hexpm/cdn/cdn.ex:68 | Oban.insert! |

### CDN purge with verification

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | CDN purge, CDN invalidation, Fastly |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | CDN purge | a job of the purge queue |

**Effects**

| node | what |
| --- | --- |
| Fastly | no point serves the old object |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CDN purge | CDN invalidation | keys to purge | chiama | lib/hexpm/cdn/purge_worker.ex:201 | CDN.purge_key |
| 2 | CDN invalidation | Fastly | purge of the surrogate keys | chiama | lib/hexpm/cdn/fastly.ex:294 | HTTP.impl().post |
| 3 | CDN purge | CDN invalidation | objects to verify | chiama | lib/hexpm/cdn/purge_worker.ex:108 | CDN.verify |
| 4 | CDN invalidation | Fastly | probe of the object at several points | chiama | lib/hexpm/cdn/fastly.ex:139 | HTTP.impl().head |

### Documentation upload

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Hex client, Publishing API, Package publishing, Repository file, Release, CDN invalidation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Publishing API | POST /api/packages/:name/releases/:version/docs |

**Effects**

| node | what |
| --- | --- |
| Repository file | the archive is in the repository bucket |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Hex client | Publishing API | documentation archive | chiama | lib/hexpm_web/router.ex:656 | DocsController, :create |
| 2 | Publishing API | Package publishing | archive | chiama | lib/hexpm_web/controllers/api/docs_controller.ex:101 | Releases.publish_docs |
| 3 | Package publishing | Repository file | archive | scrive | lib/hexpm/repository/assets.ex:33 | put_file(:repo_bucket |
| 4 | Package publishing | CDN invalidation | key of the archive | chiama | lib/hexpm/repository/assets.ex:34 | purge(release |
| 5 | Package publishing | Release | flag of the documentation | scrive | lib/hexpm/repository/releases.ex:349 | Multi.update(:release |

### Documentation publication

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | AWS SQS, Documentation queue, Job queue, Documentation jobs, Documentation processing, Repository file, Documentation page, GitHub, CDN invalidation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Documentation queue | an SQS message |

**Effects**

| node | what |
| --- | --- |
| Documentation page | the documentation is online |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | AWS SQS | Documentation queue | event of a created archive | trasferisce | lib/hexpm/hexdocs/queue.ex:72 | ObjectCreated |
| 2 | Documentation queue | Job queue | jobs of the archive | scrive | lib/hexpm/hexdocs/queue.ex:45 | Oban.insert! |
| 3 | Job queue | Documentation jobs | upload job | attiva | lib/hexpm/hexdocs/workers.ex:2 | use Oban.Worker |
| 4 | Documentation jobs | Documentation processing | key of the archive | chiama | lib/hexpm/hexdocs/workers.ex:18 | Hexpm.Hexdocs.upload |
| 5 | Repository file | Documentation processing | archive | legge | lib/hexpm/hexdocs/hexdocs.ex:319 | get_to_file(:repo_bucket |
| 6 | Documentation processing | GitHub | request of the tags of a special package | chiama | lib/hexpm/hexdocs/source_repo/github.ex:15 | HTTP.impl().get |
| 7 | Documentation processing | Documentation page | rewritten pages, sitemap and configuration | scrive | lib/hexpm/hexdocs/bucket.ex:264 | Store.put_file |
| 8 | Documentation processing | CDN invalidation | keys of the pages | chiama | lib/hexpm/hexdocs/bucket.ex:400 | Hexpm.CDN.purge |

### Documentation search indexing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Documentation queue, Job queue, Documentation jobs, Documentation processing, Repository file, Typesense |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Documentation queue | an SQS message of a public archive |

**Effects**

| node | what |
| --- | --- |
| Typesense | the pages can be searched |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Documentation queue | Job queue | search job of a public package | scrive | lib/hexpm/hexdocs/queue.ex:45 | Oban.insert! |
| 2 | Job queue | Documentation jobs | search job | attiva | lib/hexpm/hexdocs/workers.ex:43 | use Oban.Worker |
| 3 | Documentation jobs | Documentation processing | key of the archive | chiama | lib/hexpm/hexdocs/workers.ex:60 | Hexpm.Hexdocs.search |
| 4 | Repository file | Documentation processing | archive | legge | lib/hexpm/hexdocs/hexdocs.ex:319 | get_to_file(:repo_bucket |
| 5 | Documentation processing | Typesense | search items | trasferisce | lib/hexpm/hexdocs/search/typesense.ex:45 | HTTP.impl().post |

### Release preview preparation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | AWS SQS, Preview queue, Job queue, Preview jobs, Preview processing, Repository file, Preview file, CDN invalidation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Preview queue | an SQS message |

**Effects**

| node | what |
| --- | --- |
| Preview file | the files of the release can be browsed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | AWS SQS | Preview queue | event of a created tarball | trasferisce | lib/hexpm/preview/queue.ex:65 | ObjectCreated |
| 2 | Preview queue | Job queue | preview and scan jobs | scrive | lib/hexpm/preview/queue.ex:45 | Oban.insert! |
| 3 | Job queue | Preview jobs | preview job | attiva | lib/hexpm/preview/workers.ex:2 | use Oban.Worker |
| 4 | Preview jobs | Preview processing | key of the tarball | chiama | lib/hexpm/preview/workers.ex:17 | Hexpm.Preview.upload |
| 5 | Repository file | Preview processing | tarball | legge | lib/hexpm/preview/bucket.ex:10 | get_to_file(:repo_bucket |
| 6 | Preview processing | Preview file | files and their list | scrive | lib/hexpm/preview/bucket.ex:30 | put_file(:preview_bucket |
| 7 | Preview processing | CDN invalidation | keys of the preview | chiama | lib/hexpm/preview/preview.ex:338 | Hexpm.CDN.purge |

### Secret scan of a release

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Preview queue, Job queue, Preview jobs, Release secret scan, Preview processing, Secret finding, Outbox message |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Preview queue | an SQS message |

**Effects**

| node | what |
| --- | --- |
| Secret finding | the findings of the release |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Preview queue | Job queue | scan job | scrive | lib/hexpm/preview/queue.ex:66 | SecretScan.Worker |
| 2 | Job queue | Preview jobs | scan job | attiva | lib/hexpm/secret_scan/worker.ex:13 | use Oban.Worker |
| 3 | Preview jobs | Release secret scan | key of the tarball | chiama | lib/hexpm/secret_scan/worker.ex:23 | SecretScan.scan_key |
| 4 | Release secret scan | Preview processing | request of the unpacked release | chiama | lib/hexpm/secret_scan/secret_scan.ex:35 | Preview.download_and_unpack! |
| 5 | Release secret scan | Secret finding | findings | scrive | lib/hexpm/secret_scan/secret_scan.ex:197 | insert_all(Finding |
| 6 | Release secret scan | Outbox message | notice to the owners, where notices are on | scrive | lib/hexpm/secret_scan/secret_scan.ex:287 | Outbox.insert! |

### Release reversion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Hex client, Publishing API, Package publishing, Release, Repository file, Registry rebuild |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Publishing API | DELETE /api/packages/:name/releases/:version |

**Effects**

| node | what |
| --- | --- |
| Release | the release is gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Hex client | Publishing API | package and version | chiama | lib/hexpm_web/router.ex:693 | ReleaseController, :delete |
| 2 | Publishing API | Package publishing | release | chiama | lib/hexpm_web/controllers/api/release_controller.ex:129 | Releases.revert |
| 3 | Package publishing | Release | removal | scrive | lib/hexpm/repository/releases.ex:361 | Multi.delete(:release |
| 4 | Package publishing | Registry rebuild | package and repository to rebuild | attiva | lib/hexpm/repository/releases.ex:368 | enqueue_repository |
| 5 | Package publishing | Repository file | removal of the tarball | scrive | lib/hexpm/repository/assets.ex:20 | Store.delete(:repo_bucket |

### Release retirement

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Package maintainer, Package settings, Hex client, Publishing API, Package publishing, Release, Registry rebuild |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Package settings | the retirement form is sent |
| rotta | Publishing API | POST /api/packages/:name/releases/:version/retire |

**Effects**

| node | what |
| --- | --- |
| Release | the release is marked as retired |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Package maintainer | Package settings | reason and message | attiva | lib/hexpm_web/templates/release_retirement/show.html.heex:35 | path_for_retirement |
| 2 | Package settings | Package publishing | retirement | chiama | lib/hexpm_web/controllers/release_retirement_controller.ex:24 | Releases.retire |
| 3 | Hex client | Publishing API | reason and message | chiama | lib/hexpm_web/router.ex:702 | RetirementController, :create |
| 4 | Publishing API | Package publishing | retirement | chiama | lib/hexpm_web/controllers/api/retirement_controller.ex:34 | Releases.retire |
| 5 | Package publishing | Release | retirement | scrive | lib/hexpm/repository/releases.ex:429 | Release.retire |
| 6 | Package publishing | Registry rebuild | package to rebuild | attiva | lib/hexpm/repository/releases.ex:432 | enqueue_package |

### Package owner addition

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Package maintainer, Package settings, Hex client, Packages API, Package publishing, Package owner, E-mail |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Package settings | the owner's form is sent |
| rotta | Packages API | PUT /api/packages/:name/owners/:username |

**Effects**

| node | what |
| --- | --- |
| Package owner | a new owner |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Package maintainer | Package settings | username and level | attiva | lib/hexpm_web/live/package_owner_live/add_owner.ex:172 | path_for_owners |
| 2 | Package settings | Package publishing | new owner | chiama | lib/hexpm_web/controllers/package_owner_controller.ex:74 | Owners.add |
| 3 | Hex client | Packages API | username and level | chiama | lib/hexpm_web/router.ex:710 | OwnerController, :create |
| 4 | Packages API | Package publishing | new owner | chiama | lib/hexpm_web/controllers/api/owner_controller.ex:59 | Owners.add |
| 5 | Package publishing | Package owner | owner | scrive | lib/hexpm/repository/owners.ex:104 | insert_or_update(:owner |
| 6 | Package publishing | E-mail | notice to the owners | chiama | lib/hexpm/repository/owners.ex:144 | Emails.owner_added |

### Package search

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Package search, Package publishing, Package |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Package search | a search is sent or typed |

**Effects**

| node | what |
| --- | --- |
| Package search | the list of packages |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Package search | words and filters | attiva | lib/hexpm_web/components/navbar.ex:228 | ~p"/packages" |
| 2 | Package search | Package publishing | query and page | chiama | lib/hexpm_web/live/package_live/index.ex:61 | Packages.search |
| 3 | Package search | Package publishing | term to complete | chiama | lib/hexpm_web/live/search_suggestions_live.ex:48 | Packages.suggest |
| 4 | Package | Package publishing | packages found | legge | lib/hexpm/repository/packages.ex:168 | Repo.all |

### Package page view

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Package page, Package publishing, Release |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Package page | GET /packages/:name |

**Effects**

| node | what |
| --- | --- |
| Package page | the package with its latest release |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Package page | name of the package | attiva | lib/hexpm_web/router.ex:369 | PackageController, :show |
| 2 | Package page | Package publishing | request of the releases | chiama | lib/hexpm_web/controllers/package_controller.ex:18 | Releases.all |
| 3 | Release | Package publishing | releases | legge | lib/hexpm/repository/releases.ex:10 | Repo.all |

### README display

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Package page, README frame, Preview processing, Preview file, Image proxy |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | README frame | GET /:name/:version on the readme. host |

**Effects**

| node | what |
| --- | --- |
| README frame | the sanitized page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Package page | README frame | address of the frame | chiama | lib/hexpm_web/views/package_view.ex:393 | readme_url |
| 2 | README frame | Preview processing | release and kind of file | chiama | lib/hexpm_web/controllers/readme_controller.ex:79 | Preview.doc |
| 3 | Preview file | Preview processing | file | legge | lib/hexpm/preview/bucket.ex:67 | Store.get(:preview_bucket |
| 4 | README frame | Image proxy | signed addresses of the remote images | usa | lib/hexpm_web/readme/url_rewriter.ex:146 | /fetch/ |

### Package file browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Package files, Preview processing, Preview file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Package files | GET /packages/:package/:version/files |

**Effects**

| node | what |
| --- | --- |
| Package files | the highlighted file |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Package files | release and file | attiva | lib/hexpm_web/router.ex:347 | PreviewLive, :files |
| 2 | Package files | Preview processing | release and file | chiama | lib/hexpm_web/live/preview_live.ex:163 | Hexpm.Preview.source |
| 3 | Preview file | Preview processing | list and content | legge | lib/hexpm/preview/bucket.ex:60 | Store.get(:preview_bucket |

### Version comparison

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Version diff, Diff generation, Job queue, Diff result, Diff jobs, Repository file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Version diff | GET /diff/:package/:versions |

**Effects**

| node | what |
| --- | --- |
| Version diff | the differences |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Version diff | package and two versions | attiva | lib/hexpm_web/router.ex:333 | DiffLive, :show |
| 2 | Version diff | Diff generation | comparison | chiama | lib/hexpm_web/live/diff_live.ex:237 | Hexpm.Diff.fetch |
| 3 | Diff result | Diff generation | stored result | legge | lib/hexpm/diff/cache.ex:68 | Store.fetch(:diff_bucket |
| 4 | Version diff | Diff generation | comparison that is not stored | chiama | lib/hexpm_web/live/diff_live.ex:482 | Hexpm.Diff.enqueue |
| 5 | Diff generation | Job queue | diff job | scrive | lib/hexpm/diff.ex:69 | Oban.insert |
| 6 | Job queue | Diff jobs | diff job | attiva | lib/hexpm/diff/worker.ex:2 | use Oban.Worker |
| 7 | Diff jobs | Diff generation | comparison | chiama | lib/hexpm/diff/worker.ex:22 | Generator.generate |
| 8 | Repository file | Diff generation | two tarballs | legge | lib/hexpm/diff/generator.ex:57 | get_to_file(:repo_bucket |
| 9 | Diff generation | Diff result | result | scrive | lib/hexpm/diff/cache.ex:155 | Store.put(:diff_bucket |

### Short link creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Hex client, Short link API, Short link |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Short link API | POST /api/short_url |

**Effects**

| node | what |
| --- | --- |
| Short link | a short address |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Hex client | Short link API | address | chiama | lib/hexpm_web/router.ex:725 | /short_url |
| 2 | Short link API | Short link | code and target | scrive | lib/hexpm/short_urls/short_urls.ex:69 | Repo.insert |

### Short link redirect

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Feeds and redirects, Short link |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Feeds and redirects | GET /l/:short_code |

**Effects**

| node | what |
| --- | --- |
| Visitor | a redirect to the target |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Feeds and redirects | code | attiva | lib/hexpm_web/router.ex:447 | ShortURLController, :show |
| 2 | Short link | Feeds and redirects | target | legge | lib/hexpm_web/controllers/short_url_controller.ex:7 | ShortURLs.get |

### Hex archive redirect

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Hex client, Feeds and redirects, Hex install, Fastly |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Feeds and redirects | GET /installs/hex.ez |

**Effects**

| node | what |
| --- | --- |
| Hex client | a redirect to the archive of its version |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Hex client | Feeds and redirects | Elixir version | chiama | lib/hexpm_web/router.ex:636 | /installs/hex.ez |
| 2 | Hex install | Feeds and redirects | versions | legge | lib/hexpm_web/controllers/install_controller.ex:7 | Installs.all |
| 3 | Feeds and redirects | Fastly | redirect to the archive | usa | lib/hexpm_web/controllers/install_controller.ex:20 | cdn_url |

### Credential check for a private resource

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Accounts API, Accounts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Accounts API | GET /api/auth |

**Effects**

| node | what |
| --- | --- |
| Accounts API | allowed or refused |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Accounts API | Accounts | credential, domain and resource | chiama | lib/hexpm_web/controllers/api/auth_controller.ex:15 | verify_access? |

### Organization creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Organization admin, Organization dashboard, Organizations, Organization, Registry files, Documentation page |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Organization dashboard | the form of a new organization is sent |

**Effects**

| node | what |
| --- | --- |
| Organization | a new organization |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Organization admin | Organization dashboard | name | attiva | lib/hexpm_web/templates/dashboard/organization/new.html.heex:37 | ~p"/dashboard/orgs" |
| 2 | Organization dashboard | Organizations | new organization | chiama | lib/hexpm_web/controllers/dashboard/organization_controller.ex:943 | Organizations.create |
| 3 | Organizations | Organization | organization with its repository | scrive | lib/hexpm/accounts/organizations.ex:117 | insert(:organization |
| 4 | Organizations | Registry files | names to publish | chiama | lib/hexpm/accounts/organizations.ex:542 | OrgNamesPublisher.publish |
| 5 | Registry files | Documentation page | list of the organizations' names | scrive | lib/hexpm/repository/org_names_publisher.ex:34 | Store.put(:docs_bucket |

### Organization subscription

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale |
| nodes | Organization admin, Organization billing, Organizations, Billing client, Billing token file, Hex billing |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Organization billing | the billing form is sent |

**Effects**

| node | what |
| --- | --- |
| Hex billing | a customer for the organization |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Organization admin | Organization billing | billing data | attiva | lib/hexpm_web/templates/dashboard/organization/components/billing_info_forms.ex:106 | billing_form_path |
| 2 | Organization billing | Organizations | number of members | chiama | lib/hexpm_web/controllers/dashboard/organization_controller.ex:801 | Seats.update_quantity |
| 3 | Organization billing | Billing client | new customer | chiama | lib/hexpm_web/controllers/dashboard/organization_controller.ex:802 | Hexpm.Billing.create |
| 4 | Billing token file | Billing client | token | legge | lib/hexpm/billing/hexpm.ex:142 | File.read! |
| 5 | Billing client | Hex billing | new customer | chiama | lib/hexpm/billing/hexpm.ex:40 | /api/customers |

### Payment method update

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale |
| nodes | Organization admin, Organization billing, Billing client, Hex billing |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Organization billing | the payment form is confirmed |

**Effects**

| node | what |
| --- | --- |
| Hex billing | the new payment method |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Organization billing | Hex billing | setup of the card, through the proxy | chiama | lib/hexpm_web/controllers/dashboard/billing_proxy_controller.ex:39 | HTTP.impl().post |
| 2 | Organization admin | Organization billing | payment method, sent by the page as a token | attiva | assets/js/app.js:124 | fetch(postAction |
| 3 | Organization billing | Billing client | payment source | chiama | lib/hexpm_web/controllers/dashboard/organization_controller.ex:676 | Hexpm.Billing.checkout |
| 4 | Billing client | Hex billing | payment source | chiama | lib/hexpm/billing/hexpm.ex:10 | payment_source |

### Seat purchase

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale |
| nodes | Organization admin, Organization billing, Organizations, Billing client, Hex billing, Stripe |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Organization billing | the seats' form is sent |

**Effects**

| node | what |
| --- | --- |
| Hex billing | more seats |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Organization admin | Organization billing | seats to add | attiva | lib/hexpm_web/templates/dashboard/organization/components/billing_subscription.ex:557 | add-seats |
| 2 | Organization billing | Organizations | seats | chiama | lib/hexpm_web/controllers/dashboard/organization_controller.ex:824 | Seats.update_quantity |
| 3 | Organization billing | Billing client | quantity | chiama | lib/hexpm_web/controllers/dashboard/organization_controller.ex:826 | Hexpm.Billing.update |
| 4 | Billing client | Hex billing | quantity | chiama | lib/hexpm/billing/hexpm.ex:48 | patch( |
| 5 | Organization billing | Stripe | confirmation of the card payment | chiama | lib/hexpm_web/templates/dashboard/organization/components/billing_subscription.ex:314 | confirmCardPayment |

### Invoice payment

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale |
| nodes | Organization admin, Organization billing, Billing client, Hex billing |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Organization billing | the pay button is pressed |

**Effects**

| node | what |
| --- | --- |
| Hex billing | the invoice is paid |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Organization admin | Organization billing | invoice | attiva | lib/hexpm_web/templates/dashboard/organization/components/billing_invoices.ex:186 | /pay" |
| 2 | Organization billing | Billing client | invoice | chiama | lib/hexpm_web/controllers/dashboard/organization_controller.ex:760 | Hexpm.Billing.pay_invoice |
| 3 | Billing client | Hex billing | invoice | chiama | lib/hexpm/billing/hexpm.ex:86 | /pay |

### Billing state update

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | operativo |
| nodes | Billing report, Billing client, Hex billing, Organization |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Billing report | every minute |

**Effects**

| node | what |
| --- | --- |
| Organization | billing state and seats up to date |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Billing report | Billing client | request of the report | chiama | lib/hexpm/billing/report.ex:28 | Hexpm.Billing.report |
| 2 | Billing client | Hex billing | request of the report | chiama | lib/hexpm/billing/hexpm.ex:93 | def report |
| 3 | Billing report | Organization | paying state and seats | scrive | lib/hexpm/billing/report.ex:128 | billing_active |

### Organization invitation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Organization admin, Organization members, Organization dashboard, Organizations, Organization invitation, E-mail, Outbox message |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Organization members | the invitation form is sent |

**Effects**

| node | what |
| --- | --- |
| Organization invitation | a pending invitation |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Organization admin | Organization members | address or username with a role | attiva | lib/hexpm_web/templates/dashboard/organization/components/members_tab.ex:518 | /dashboard/orgs/ |
| 2 | Organization dashboard | Organizations | invitation | chiama | lib/hexpm_web/controllers/dashboard/organization_controller.ex:326 | OrganizationInvitations.invite |
| 3 | Organizations | Organization invitation | invitation | scrive | lib/hexpm/accounts/organization_invitations.ex:255 | insert(:invitation |
| 4 | Organizations | E-mail | invitation message | chiama | lib/hexpm/accounts/organization_invitations.ex:711 | Emails.organization_invitation |
| 5 | Organizations | Outbox message | invitation message | scrive | lib/hexpm/accounts/organization_invitations.ex:736 | Outbox.enqueue! |

### Invitation acceptance

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Account holder, Invitations, Organizations, Organization |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Invitations | the accept button is pressed |

**Effects**

| node | what |
| --- | --- |
| Organization | a new member |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account holder | Invitations | invitation | attiva | lib/hexpm_web/templates/dashboard/invitation/index.html.heex:65 | /accept |
| 2 | Invitations | Organizations | invitation | chiama | lib/hexpm_web/controllers/dashboard/invitation_controller.ex:19 | OrganizationInvitations.accept |
| 3 | Invitations | Organizations | invitation of the link | chiama | lib/hexpm_web/controllers/organization_invitation_controller.ex:33 | OrganizationInvitations.accept |
| 4 | Organizations | Organization | new member | scrive | lib/hexpm/accounts/organization_invitations.ex:684 | insert(:organization_user |

### Sign-on connection setup

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Organization admin, Organization single sign-on, Single sign-on, Identity provider, Sign-on connection |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Organization single sign-on | the connection form is sent |

**Effects**

| node | what |
| --- | --- |
| Sign-on connection | a connection to test and enable |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Organization admin | Organization single sign-on | issuer and client | attiva | lib/hexpm_web/templates/dashboard/organization/components/sso_tab.ex:70 | /sso" |
| 2 | Organization single sign-on | Single sign-on | connection | chiama | lib/hexpm_web/controllers/dashboard/organization_sso_controller.ex:70 | SSO.configure |
| 3 | Single sign-on | Identity provider | discovery of its configuration | chiama | lib/hexpm/accounts/sso/oidc/oidcc.ex:119 | load_configuration |
| 4 | Single sign-on | Sign-on connection | connection | scrive | lib/hexpm/accounts/sso.ex:137 | Repo.insert_or_update |

### Organization domain verification

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Organization admin, Organization single sign-on, Organizations, DNS, Organization domain |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Organization single sign-on | the verify button is pressed |

**Effects**

| node | what |
| --- | --- |
| Organization domain | a verified domain |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Organization admin | Organization single sign-on | domain | attiva | lib/hexpm_web/templates/dashboard/organization/components/sso_tab.ex:204 | domains/verify |
| 2 | Organization single sign-on | Organizations | domain | chiama | lib/hexpm_web/controllers/dashboard/organization_sso_controller.ex:432 | OrganizationDomains.verify |
| 3 | Organizations | DNS | TXT lookup | chiama | lib/hexpm/accounts/organization_domains.ex:283 | :inet_res.resolve |
| 4 | Organizations | Organization domain | verified date | scrive | lib/hexpm/accounts/organization_domains.ex:119 | verified_changeset |

### Member provisioning by the identity provider

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, operativo |
| nodes | Identity provider, SCIM API, Single sign-on, Provisioned member, Organizations |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | SCIM API | POST, PUT, PATCH and DELETE /scim/v2/Users |

**Effects**

| node | what |
| --- | --- |
| Provisioned member | the member follows the identity provider |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Identity provider | SCIM API | user to provision | chiama | lib/hexpm_web/router.ex:755 | UserController, :create |
| 2 | SCIM API | Single sign-on | bearer token of the connection | chiama | lib/hexpm_web/plugs/scim_auth.ex:30 | SSO.scim_auth |
| 3 | SCIM API | Provisioned member | member | scrive | lib/hexpm/accounts/scim.ex:949 | Repo.insert |
| 4 | SCIM API | Organizations | member to remove | chiama | lib/hexpm/accounts/scim.ex:755 | Organizations.remove_member |

### Dependency policy publication

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Organization admin, Organization policies, Organization dashboard, Registry files, Dependency policy, Repository file, CDN invalidation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Organization policies | the policy form is sent |

**Effects**

| node | what |
| --- | --- |
| Repository file | the signed policy |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Organization admin | Organization policies | rules | attiva | lib/hexpm_web/templates/dashboard/policy/components/policy_new.ex:55 | /policies" |
| 2 | Organization dashboard | Registry files | policy | chiama | lib/hexpm_web/controllers/dashboard/organization_controller.ex:473 | Policies.create |
| 3 | Registry files | Dependency policy | policy | scrive | lib/hexpm/repository/policies.ex:33 | insert(:policy |
| 4 | Registry files | Repository file | signed policy | scrive | lib/hexpm/repository/policy_builder.ex:44 | Storage.put_object |
| 5 | Registry files | CDN invalidation | key of the policy | chiama | lib/hexpm/repository/policy_builder.ex:46 | Hexpm.CDN.purge |

### Organization recovery

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Moderator, Admin, Administrative tasks, Organizations, Billing client, Hex billing, Organization recovery request, Account holder, Organization recovery |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin | a moderator starts the recovery |
| controllo dell'interfaccia | Organization recovery | the code is sent |

**Effects**

| node | what |
| --- | --- |
| Organization recovery request | a verified recovery with its notice period |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Moderator | Admin | organization and user | attiva | lib/hexpm_web/templates/dashboard/admin/show.html.heex:65 | /dashboard/admin/tasks/ |
| 2 | Admin | Administrative tasks | recovery to start | chiama | lib/hexpm_web/controllers/dashboard/admin_controller.ex:367 | start_organization_recovery |
| 3 | Administrative tasks | Organizations | recovery to start | chiama | lib/hexpm/admin_tasks.ex:1190 | OrganizationRecoveries.start |
| 4 | Organizations | Organization recovery request | recovery | scrive | lib/hexpm/accounts/organization_recoveries.ex:86 | Multi.insert( |
| 5 | Account holder | Organization recovery | code on the bank statement | attiva | lib/hexpm_web/templates/organization_recovery/show.html.heex:29 | /organization-recovery |
| 6 | Organization recovery | Organizations | code | chiama | lib/hexpm_web/controllers/organization_recovery_controller.ex:20 | OrganizationRecoveries.verify |
| 7 | Organizations | Billing client | code | chiama | lib/hexpm/accounts/organization_recoveries.ex:190 | Billing.verify_payment |
| 8 | Billing client | Hex billing | code | chiama | lib/hexpm/billing/hexpm.ex:109 | payment_verification/verify |

### Recovery completion after the notice

| field | value |
| --- | --- |
| area | amministrazione |
| types | operativo |
| nodes | Recovery completion, Administrative tasks, Organizations, Organization |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Recovery completion | every 15 minutes |

**Effects**

| node | what |
| --- | --- |
| Organization | the user is an admin |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Recovery completion | Administrative tasks | due recovery | chiama | lib/hexpm/accounts/organization_recoveries.ex:250 | complete_organization_recovery |
| 2 | Administrative tasks | Organizations | recovery | chiama | lib/hexpm/admin_tasks.ex:1219 | OrganizationRecoveries.complete |
| 3 | Organizations | Organization | new admin | scrive | lib/hexpm/accounts/organization_recoveries.ex:328 | Repo.update! |

### Organization data deletion

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | operativo |
| nodes | Organization deletion, Administrative tasks, Organizations, Job queue, Erasure jobs, Object store, Slack, Outbox message |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Organization deletion | every day at 05:00 |

**Effects**

| node | what |
| --- | --- |
| Object store | the stored data of the organization is gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Organization deletion | Outbox message | notices before the deletion | scrive | lib/hexpm/accounts/organization_deletions.ex:387 | Outbox.enqueue! |
| 2 | Organization deletion | Administrative tasks | organization to empty | chiama | lib/hexpm/accounts/organization_deletions.ex:336 | delete_organization_data |
| 3 | Administrative tasks | Organizations | organization with the job of its files | chiama | lib/hexpm/admin_tasks.ex:1418 | Organizations.delete_data |
| 4 | Organizations | Job queue | job of the stored files | scrive | lib/hexpm/accounts/organizations.ex:268 | Oban.insert |
| 5 | Job queue | Erasure jobs | job of the stored files | attiva | lib/hexpm/accounts/organization_data_worker.ex:21 | use Oban.Worker |
| 6 | Erasure jobs | Object store | prefixes to delete | chiama | lib/hexpm/accounts/organization_data_worker.ex:72 | Store.delete_prefix |
| 7 | Organization deletion | Slack | report of the run | trasferisce | lib/hexpm/accounts/organization_deletions.ex:78 | Hexpm.Slack.post |

### Account deletion

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Account holder, Delete account, Accounts, Password reset, User, Audit archive, Package reports, Job queue |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Delete account | the deletion is asked and confirmed |

**Effects**

| node | what |
| --- | --- |
| User | the account is gone and its name reserved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account holder | Delete account | request | attiva | lib/hexpm_web/templates/dashboard/delete_account/show.html.heex:57 | /dashboard/delete-account |
| 2 | Delete account | Accounts | request | chiama | lib/hexpm_web/controllers/dashboard/delete_account_controller.ex:28 | Users.delete_request |
| 3 | Accounts | Password reset | deletion request | scrive | lib/hexpm/accounts/users.ex:212 | insert(:request |
| 4 | Delete account | Accounts | confirmation | chiama | lib/hexpm_web/controllers/dashboard/delete_account_controller.ex:83 | Users.delete_confirm |
| 5 | Accounts | Audit archive | keys and tokens of the user | scrive | lib/hexpm/accounts/users.ex:165 | archive_user_credentials |
| 6 | Accounts | User | removal | scrive | lib/hexpm/accounts/users.ex:181 | Multi.delete(:user |
| 7 | Accounts | Package reports | user disclosed to Varsel | chiama | lib/hexpm/accounts/users.ex:180 | notify_erasure |
| 8 | Package reports | Job queue | erasure job | scrive | lib/hexpm/package_reports.ex:114 | Oban.insert |

### Erasure at Varsel

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | operativo |
| nodes | Erasure jobs, Package reports, Varsel |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Erasure jobs | a job of the heavy queue, after its delay |

**Effects**

| node | what |
| --- | --- |
| Varsel | the person is erased |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Erasure jobs | Package reports | username and address | chiama | lib/hexpm/package_reports/erasure_worker.ex:28 | Varsel.erase |
| 2 | Package reports | Varsel | person to erase | chiama | lib/hexpm/package_reports/varsel.ex:57 | JSON.encode!(person) |

### Profile update

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Account holder, Profile and e-mail, Accounts, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Profile and e-mail | the profile form is sent |

**Effects**

| node | what |
| --- | --- |
| User | the new profile |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account holder | Profile and e-mail | public profile | attiva | lib/hexpm_web/templates/dashboard/profile/index.html.heex:20 | ~p"/dashboard/profile" |
| 2 | Profile and e-mail | Accounts | public profile | chiama | lib/hexpm_web/controllers/dashboard/profile_controller.ex:17 | Users.update_profile |
| 3 | Accounts | User | public profile | scrive | lib/hexpm/accounts/users.ex:286 | User.update_profile |

### Account activity with its country

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Account holder, Recent activities, Audit log entry, Accounts, Geolocation database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Recent activities | GET /dashboard/audit-logs |

**Effects**

| node | what |
| --- | --- |
| Recent activities | the activities with their country |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account holder | Recent activities | page | attiva | lib/hexpm_web/router.ex:609 | AuditLogController, :index |
| 2 | Audit log entry | Recent activities | entries of the account | legge | lib/hexpm_web/controllers/dashboard/audit_log_controller.ex:10 | AuditLogs.all_by |
| 3 | Recent activities | Accounts | address | chiama | lib/hexpm_web/templates/dashboard/audit_log/components/audit_log_card.ex:88 | Geo.lookup_country |
| 4 | Geolocation database | Accounts | country | legge | lib/hexpm/geo/geolix.ex:15 | Geolix.lookup |

### Package report

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Account holder, Package report form, Request guard, hCaptcha, Package reports, Package report, Varsel, Outbox message |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Package report form | the report form is sent |

**Effects**

| node | what |
| --- | --- |
| Varsel | a vulnerability report |
| Outbox message | a message to the support |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account holder | Package report form | reason and description | attiva | lib/hexpm_web/live/package_report_live.html.heex:69 | <.form |
| 2 | Package report form | Request guard | captcha response | chiama | lib/hexpm_web/live/package_report_live.ex:103 | Captcha.verify |
| 3 | Request guard | hCaptcha | captcha response | chiama | lib/hexpm_web/captcha.ex:23 | @verify_endpoint |
| 4 | Package report form | Package reports | report | chiama | lib/hexpm_web/live/package_report_live.ex:117 | PackageReports.submit |
| 5 | Package reports | Package report | report | scrive | lib/hexpm/package_reports.ex:128 | Repo.insert! |
| 6 | Package reports | Varsel | vulnerability with its maintainers and reporter | trasferisce | lib/hexpm/package_reports/varsel.ex:32 | HTTP.impl().post |
| 7 | Package reports | Outbox message | report of another kind, for the support | scrive | lib/hexpm/package_reports.ex:73 | Outbox.insert! |

### Maintainer contact lookup

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Varsel, Contact API, Accounts, Package reports, Package report |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Contact API | GET /api/users/:name/contact |

**Effects**

| node | what |
| --- | --- |
| Varsel | the contact of the maintainer |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Varsel | Contact API | username with a signed token | chiama | lib/hexpm_web/router.ex:745 | UserContactController, :show |
| 2 | Contact API | Accounts | username | chiama | lib/hexpm_web/controllers/api/user_contact_controller.ex:8 | Users.get |
| 3 | Contact API | Package reports | user disclosed | chiama | lib/hexpm_web/controllers/api/user_contact_controller.ex:10 | record_disclosure |
| 4 | Package reports | Package report | disclosure | scrive | lib/hexpm/package_reports.ex:102 | insert_all(Disclosure |

### Leaked key revocation

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | GitHub, Secret scanning webhook, Accounts, API key, Outbox message |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Secret scanning webhook | POST /api/github/secret-scanning |

**Effects**

| node | what |
| --- | --- |
| API key | the key is revoked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Secret scanning webhook | signed alerts | chiama | lib/hexpm_web/router.ex:646 | GitHubSecretScanningController, :create |
| 2 | Secret scanning webhook | GitHub | request of the signing keys | chiama | lib/hexpm/github/secret_scanning.ex:72 | http.get(@public_keys_url |
| 3 | Secret scanning webhook | Accounts | leaked key | chiama | lib/hexpm/github/secret_scanning.ex:98 | Keys.revoke_leaked |
| 4 | Accounts | API key | revocation | scrive | lib/hexpm/accounts/keys.ex:177 | Key.revoke(key) |
| 5 | Accounts | Outbox message | notice to the owner | scrive | lib/hexpm/accounts/keys.ex:187 | Outbox.enqueue! |

### Security advisory import

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Advisory update, OSV, Security advisories, Security advisory, Registry rebuild |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Advisory update | every 30 minutes |

**Effects**

| node | what |
| --- | --- |
| Security advisory | advisories up to date |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Advisory update | OSV | request of the archive | chiama | lib/hexpm/security/updater.ex:33 | @advisory_download_url |
| 2 | Advisory update | Security advisories | advisories | chiama | lib/hexpm/security/updater.ex:132 | Advisories.upsert |
| 3 | Security advisories | Security advisory | advisories with the affected versions | scrive | lib/hexpm/security/advisories.ex:243 | Repo.transaction |
| 4 | Security advisories | Registry rebuild | packages to rebuild | attiva | lib/hexpm/security/advisories.ex:510 | enqueue_package |

### Download count

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Download statistics, CDN log, Download |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Download statistics | every day at 01:00 |

**Effects**

| node | what |
| --- | --- |
| Download | the downloads of the day |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CDN log | Download statistics | logs of the day | legge | lib/hexpm/repository/downloads_worker.ex:190 | Store.stream |
| 2 | Download statistics | Download | downloads per release | scrive | lib/hexpm/repository/downloads_worker.ex:121 | insert_all(Download |

### Outbox message delivery

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | E-mail, Outbox message, Job queue, E-mail delivery, Sendgrid |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | E-mail delivery | a job of the email queue |

**Effects**

| node | what |
| --- | --- |
| Sendgrid | the message is handed over |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | E-mail | Outbox message | message | scrive | lib/hexpm/emails/outbox.ex:52 | Repo.insert! |
| 2 | E-mail | Job queue | delivery job | scrive | lib/hexpm/emails/outbox_worker.ex:16 | Oban.insert! |
| 3 | Job queue | E-mail delivery | delivery job | attiva | lib/hexpm/emails/outbox_worker.ex:2 | use Oban.Worker |
| 4 | Outbox message | E-mail delivery | message | legge | lib/hexpm/emails/outbox_worker.ex:69 | OutboxEntry.undelivered |
| 5 | E-mail delivery | E-mail | message | chiama | lib/hexpm/emails/outbox_worker.ex:134 | Mailer.deliver! |
| 6 | E-mail | Sendgrid | message | trasferisce | config/config.exs:149 | Swoosh.Adapters.Sendgrid |

### Outbox repair

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo, tecnico |
| nodes | Outbox reconciliation, Outbox message, E-mail delivery |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Outbox reconciliation | every minute |

**Effects**

| node | what |
| --- | --- |
| E-mail delivery | every message has a job |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Outbox reconciliation | Outbox message | removal of the expired messages | scrive | lib/hexpm/emails/outbox_reconciler.ex:68 | Repo.delete_all |
| 2 | Outbox reconciliation | E-mail delivery | messages without a job | attiva | lib/hexpm/emails/outbox_reconciler.ex:116 | OutboxWorker.enqueue! |

### Typosquat notice

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Typosquat check, Hexpm database, E-mail, Sendgrid |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Typosquat check | every day at 00:30 |

**Effects**

| node | what |
| --- | --- |
| Sendgrid | a message with the candidates |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Hexpm database | Typosquat check | names close to one another | legge | lib/hexpm/repository/typosquat_worker.ex:76 | Repo.query! |
| 2 | Typosquat check | E-mail | candidates | chiama | lib/hexpm/repository/typosquat_worker.ex:55 | Emails.typosquat_candidates |
| 3 | E-mail | Sendgrid | message | trasferisce | config/config.exs:149 | Swoosh.Adapters.Sendgrid |

### Two-factor reminder

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Two-factor reminders, Organizations, Organization, Outbox message |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Two-factor reminders | every 15 minutes |

**Effects**

| node | what |
| --- | --- |
| Outbox message | reminders to the members |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Two-factor reminders | Organizations | run | chiama | lib/hexpm/accounts/organization_tfa_worker.ex:9 | OrganizationTFANotifications.sweep |
| 2 | Organization | Organizations | organizations with a requirement | legge | lib/hexpm/accounts/organization_tfa_notifications.ex:23 | tfa_required_at |
| 3 | Organizations | Outbox message | reminder | scrive | lib/hexpm/accounts/organization_tfa_notifications.ex:201 | Outbox.enqueue! |

### Sign-on enforcement sweep

| field | value |
| --- | --- |
| area | accesso e identità |
| types | operativo |
| nodes | Sign-on enforcement, Single sign-on, Sign-on connection, Outbox message |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Sign-on enforcement | every day at 03:45 |

**Effects**

| node | what |
| --- | --- |
| Outbox message | notices to the members |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Sign-on enforcement | Single sign-on | run | chiama | lib/hexpm/accounts/sso/enforcement_worker.ex:28 | sweep_personal_keys |
| 2 | Sign-on connection | Single sign-on | connections that block personal keys | legge | lib/hexpm/accounts/sso/enforcement.ex:595 | from(connection in Connection |
| 3 | Single sign-on | Outbox message | notice of the pending enforcement | scrive | lib/hexpm/accounts/sso/enforcement.ex:548 | Outbox.enqueue! |

### Domain proof recheck

| field | value |
| --- | --- |
| area | accesso e identità |
| types | operativo |
| nodes | Domain recheck, Organizations, DNS, Organization domain |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Domain recheck | every day at 03:15 |

**Effects**

| node | what |
| --- | --- |
| Organization domain | domains without their record are no longer verified |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Domain recheck | Organizations | run | chiama | lib/hexpm/accounts/organization_domains/recheck_worker.ex:25 | recheck_all |
| 2 | Organizations | DNS | TXT lookup | chiama | lib/hexpm/accounts/organization_domains.ex:283 | :inet_res.resolve |
| 3 | Organizations | Organization domain | removal of the verified date | scrive | lib/hexpm/accounts/organization_domains.ex:208 | unverified_changeset |

### Staged release cleanup at expiry

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Staged release expiry, Package publishing, Staged release, Staged publication jobs, Repository file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Staged release expiry | every 15 minutes |

**Effects**

| node | what |
| --- | --- |
| Staged release | expired releases are gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Staged release expiry | Package publishing | run | chiama | lib/hexpm/repository/staged_release_expiry_worker.ex:9 | StagedReleases.expire() |
| 2 | Package publishing | Staged release | removal | scrive | lib/hexpm/repository/staged_releases.ex:614 | Repo.delete! |
| 3 | Package publishing | Staged publication jobs | files to delete | attiva | lib/hexpm/repository/staged_releases.ex:1023 | StagedReleaseCleanupWorker.enqueue |
| 4 | Staged publication jobs | Repository file | removal of the staged files | scrive | lib/hexpm/repository/staged_release_cleanup_worker.ex:13 | delete_many(:repo_bucket |

### Expired records archiving

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Expired records purge, Hexpm database, Audit archive |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Expired records purge | every day at 02:00 |

**Effects**

| node | what |
| --- | --- |
| Audit archive | archived records |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Expired records purge | Hexpm database | removal of the expired records | scrive | lib/hexpm/purge_expired_records.ex:377 | repo.delete_all |
| 2 | Expired records purge | Audit archive | records before their deletion | scrive | lib/hexpm/purge_expired_records.ex:409 | Store.put(:audit_bucket |

### Private access log cleanup

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Access log sweep, Organization, Private access log |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Access log sweep | every day at 06:30 |

**Effects**

| node | what |
| --- | --- |
| Private access log | only the logs of existing organizations |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Organization | Access log sweep | existing names | legge | lib/hexpm/accounts/private_access_logs_sweep.ex:80 | from(o in Organization |
| 2 | Access log sweep | Private access log | removal of the logs without an organization | scrive | lib/hexpm/accounts/private_access_logs_sweep.ex:50 | Store.delete_prefix |

### Package removal by a moderator

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Moderator, Admin, Administrative tasks, Package, Registry rebuild, Package publishing, Repository file, Diff jobs, E-mail |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin | the task is run and confirmed |

**Effects**

| node | what |
| --- | --- |
| Package | the package is gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Moderator | Admin | package and reason | attiva | lib/hexpm_web/templates/dashboard/admin/confirm.html.heex:49 | /dashboard/admin/tasks/ |
| 2 | Admin | Administrative tasks | package and reason | chiama | lib/hexpm_web/controllers/dashboard/admin_controller.ex:344 | AdminTasks.remove_package |
| 3 | Administrative tasks | Package | removal | scrive | lib/hexpm/admin_tasks.ex:837 | Repo.delete!(package) |
| 4 | Administrative tasks | Registry rebuild | package to drop | attiva | lib/hexpm/admin_tasks.ex:838 | enqueue_package_delete |
| 5 | Administrative tasks | Package publishing | releases whose files go | chiama | lib/hexpm/admin_tasks.ex:844 | Assets.revert_release |
| 6 | Package publishing | Repository file | removal of the tarballs | scrive | lib/hexpm/repository/assets.ex:20 | Store.delete(:repo_bucket |
| 7 | Administrative tasks | Diff jobs | cache to clear | attiva | lib/hexpm/admin_tasks.ex:845 | CacheDeleteWorker.enqueue |
| 8 | Administrative tasks | E-mail | notice to the owners | chiama | lib/hexpm/admin_tasks.ex:789 | Emails.package_removed |

### Administrative lookup

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Moderator, Admin, Administrative tasks |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin | the lookup form is sent |

**Effects**

| node | what |
| --- | --- |
| Admin | the card of what was found |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Moderator | Admin | name of a user, package or organization | attiva | lib/hexpm_web/templates/dashboard/admin/index.html.heex:23 | /dashboard/admin/lookup |
| 2 | Admin | Administrative tasks | name | chiama | lib/hexpm_web/controllers/dashboard/admin_controller.ex:68 | AdminTasks.lookup_user |

### Runtime inspection

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Operator, Runtime dashboard |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Runtime dashboard | GET /db |

**Effects**

| node | what |
| --- | --- |
| Runtime dashboard | the metrics of the node |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Runtime dashboard | user and password | attiva | lib/hexpm_web/router.ex:808 | [:browser, :admin] |

### Request throttling and blocking

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Request guard, Blocked address, CDN invalidation, Fastly |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Request guard | any request of a pipeline |

**Effects**

| node | what |
| --- | --- |
| Request guard | the request passes or is refused |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Blocked address | Request guard | blocked addresses | legge | lib/hexpm/block_address/block_address.ex:21 | BlockAddress.Entry |
| 2 | Request guard | CDN invalidation | request of the CDN's own addresses | chiama | lib/hexpm/block_address/block_address.ex:28 | CDN.public_ips |
| 3 | CDN invalidation | Fastly | request of the CDN's own addresses | chiama | lib/hexpm/cdn/fastly.ex:303 | HTTP.impl().get |
| 4 | Request guard | Blocked address | shared counters | scrive | lib/hexpm/rate_limits.ex:30 | insert_all(RateLimit |

### Read-only mode switch

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Operator, Read-only switch, Request guard |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Read-only switch | a call on the console of a node |

**Effects**

| node | what |
| --- | --- |
| Request guard | writes are refused |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Read-only switch | mode | attiva | lib/hexpm/write_mode.ex:16 | def configure!(mode) |
| 2 | Read-only switch | Read-only switch | mode for the other nodes | trasferisce | lib/hexpm/write_mode_pub_sub.ex:23 | broadcast_from! |
| 3 | Read-only switch | Request guard | mode | legge | lib/hexpm_web/plugs/read_only.ex:18 | WriteMode.mode() |

### Error reporting

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Registry core, Operation, Sentry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Registry core | an error event of the logger |

**Effects**

| node | what |
| --- | --- |
| Sentry | an issue |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Registry core | Operation | errors of the logger | usa | lib/hexpm/application.ex:7 | Sentry.LoggerHandler |
| 2 | Operation | Sentry | event | trasferisce | lib/hexpm/sentry_client.ex:14 | Finch.build(:post |

### Monitoring of the scheduled jobs

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Download statistics, Typosquat check, Expired records purge, Organization deletion, Operation, Sentry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Download statistics | the schedule of the job |

**Effects**

| node | what |
| --- | --- |
| Sentry | the state of the monitor |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Download statistics | Operation | run | chiama | lib/hexpm/repository/downloads_worker.ex:57 | CronMonitor.run |
| 2 | Typosquat check | Operation | run | chiama | lib/hexpm/repository/typosquat_worker.ex:25 | CronMonitor.run |
| 3 | Expired records purge | Operation | run | chiama | lib/hexpm/purge_expired_records.ex:48 | CronMonitor.run |
| 4 | Organization deletion | Operation | run | chiama | lib/hexpm/accounts/organization_deletions.ex:466 | CronMonitor.run |
| 5 | Operation | Sentry | check-in | trasferisce | lib/hexpm/cron_monitor.ex:32 | capture_check_in |

### Metrics scrape

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Prometheus, Operation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Operation | GET on the metrics port |

**Effects**

| node | what |
| --- | --- |
| Prometheus | the metrics of the pod |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Prometheus | Operation | request of the metrics | chiama | lib/hexpm/application.ex:237 | PromEx.Plug |

### Cluster formation

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Registry core, Kubernetes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Registry core | the start of a web pod with clustering on |

**Effects**

| node | what |
| --- | --- |
| Registry core | the web nodes are connected |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Registry core | Kubernetes | request of the other pods | chiama | lib/hexpm/application.ex:256 | Cluster.Supervisor |

### Storage credential retrieval

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Object store, Google Compute, Cloud Storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Object store | the first access to a bucket |

**Effects**

| node | what |
| --- | --- |
| Cloud Storage | an authorized request |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Object store | Google Compute | request of a token | chiama | lib/hexpm/store/gcs.ex:193 | Goth.fetch! |
| 2 | Object store | Cloud Storage | request with the token | chiama | lib/hexpm/store/gcs.ex:22 | HTTP.impl().get |

### Visit statistics

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Website, Plausible |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Website | any page, where the host is set |

**Effects**

| node | what |
| --- | --- |
| Plausible | a counted visit |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Website | Plausible | visit of a page | trasferisce | lib/hexpm_web/templates/layout/root.html.heex:73 | plausible.init |

### Profile picture display

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User and organization profiles, Gravatar |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | User and organization profiles | GET /users/:username |

**Effects**

| node | what |
| --- | --- |
| User and organization profiles | the picture |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User and organization profiles | Gravatar | address of the picture with the hash of the e-mail | usa | lib/hexpm_web/templates/user/members.html.heex:41 | gravatar_url |

### Release record across its copies

| field | value |
| --- | --- |
| area | funzioni principali |
| types | dati |
| nodes | Release, Repository file, Preview file, Documentation page, Typesense |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Release | a release is published |

**Effects**

| node | what |
| --- | --- |
| Repository file | the copies agree once the jobs are done |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Release | Repository file | versions and requirements | stessa informazione | lib/hexpm/repository/registry_builder.ex:269 | encode_package |
| 2 | Repository file | Preview file | files of the tarball | stessa informazione | lib/hexpm/preview/bucket.ex:30 | put_file(:preview_bucket |
| 3 | Repository file | Documentation page | pages of the archive | stessa informazione | lib/hexpm/hexdocs/bucket.ex:264 | Store.put_file |
| 4 | Documentation page | Typesense | search items of the pages | stessa informazione | lib/hexpm/hexdocs/search/typesense.ex:41 | documents/import |

### Organization names across the registry and the CDN

| field | value |
| --- | --- |
| area | funzioni principali |
| types | dati |
| nodes | Organization, Documentation page |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Organization | an organization is created, renamed or deleted |

**Effects**

| node | what |
| --- | --- |
| Documentation page | the list that the CDN reads |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Organization | Documentation page | names of the organizations | stessa informazione | lib/hexpm/repository/org_names_publisher.ex:34 | Store.put(:docs_bucket |

### Database migration at deploy

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Kubernetes, Operation, Hexpm database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Operation | the migrate task of the release, at the boot of a pod |

**Effects**

| node | what |
| --- | --- |
| Hexpm database | the schema is up to date |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Kubernetes | Operation | start of a pod | attiva | lib/hexpm/release_tasks.ex:141 | Every app pod runs migrate() at boot |
| 2 | Operation | Hexpm database | schema changes | scrive | lib/hexpm/release_tasks.ex:205 | Ecto.Migrator.run |

### Test run in CI

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Contributor, CI workflow, Test suite |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI workflow | a push or a pull request |

**Effects**

| node | what |
| --- | --- |
| CI workflow | the state of the check |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Contributor | CI workflow | commit | attiva | .github/workflows/main.yml:3 | push, pull_request |
| 2 | CI workflow | Test suite | run | chiama | .github/workflows/main.yml:141 | mix test |

### Hex client compatibility check

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Contributor, CI workflow, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI workflow | a push or a pull request |

**Effects**

| node | what |
| --- | --- |
| CI workflow | the supported client versions still work |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Contributor | CI workflow | commit | attiva | .github/workflows/main.yml:3 | push, pull_request |
| 2 | CI workflow | GitHub | clone of the Hex client | chiama | .github/workflows/main.yml:202 | git clone https://github.com/hexpm/hex |

### Release image build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Contributor, CI workflow, Release image, DB-IP, Google Container Registry, Sentry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI workflow | a push or a pull request |

**Effects**

| node | what |
| --- | --- |
| Google Container Registry | the image of the commit |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Contributor | CI workflow | commit | attiva | .github/workflows/main.yml:3 | push, pull_request |
| 2 | CI workflow | Release image | build | chiama | .github/workflows/main.yml:287 | docker/build-push-action |
| 3 | Release image | DB-IP | request of the geolocation file | chiama | lib/mix/tasks/download_geoip.ex:43 | Req.get |
| 4 | CI workflow | Google Container Registry | image | trasferisce | .github/workflows/main.yml:290 | gcr.io/ |
| 5 | CI workflow | Sentry | new release | trasferisce | .github/workflows/main.yml:311 | curl -sf -X POST |

### Workflow code scan

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Security workflows, GitHub CodeQL |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Security workflows | every Monday at 08:29 |
| evento del repository | Security workflows | a push to main or a pull request |

**Effects**

| node | what |
| --- | --- |
| GitHub CodeQL | alerts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Security workflows | GitHub CodeQL | analysis of the workflows | chiama | .github/workflows/codeql.yml:37 | codeql-action/analyze |

### Dependency submission

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Security workflows, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Security workflows | a push to main or a change of the Mix files |

**Effects**

| node | what |
| --- | --- |
| GitHub | the dependency graph |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Security workflows | GitHub | dependency graph of the Mix project | trasferisce | .github/workflows/dependency-submission.yml:28 | mix-dependency-submission |

### Local database setup

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Contributor, Development data, Hexpm database, Local store folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Development data | mix ecto.setup |

**Effects**

| node | what |
| --- | --- |
| Hexpm database | a seeded development database |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Contributor | Development data | seed command | attiva | mix.exs:185 | priv/repo/seeds.exs |
| 2 | Development data | Hexpm database | sample accounts and packages | scrive | priv/repo/seeds.exs:14 | Repo.transaction |
| 3 | Development data | Local store folder | registry objects and preview files | scrive | priv/repo/seeds.exs:169 | Store.put(:preview_bucket |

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

| kind | path | manifest |
| --- | --- | --- |
| mix-project | . | mix.exs |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| hexpm | . | mix | mix.exs | mix.lock | elixir, javascript, heex, eex, css, markdown, sql, shell | `[{"tool": "elixir", "version": "~> 1.20", "declared_in": "mix.exs:8"}, {"tool": "elixir", "version": "1.20.4", "declared_in": "Dockerfile:1"}, {"tool": "elixir", "version": "1.20.4", "declared_in": ".github/workflows/main.yml:25"}, {"tool": "erlang", "version": "29.1.1", "declared_in": "Dockerfile:2"}, {"tool": "erlang", "version": "29.1", "declared_in": ".github/workflows/main.yml:24"}, {"tool": "esbuild", "version": "0.25.0", "declared_in": "config/config.exs:184"}, {"tool": "tailwind", "version": "4.1.11", "declared_in": "config/config.exs:193"}]` | phoenix, phoenix-liveview, ecto, oban, broadway, bandit, tailwind, esbuild, swoosh, ueberauth, oidcc, prom_ex, exunit, docker | `{"command": "mix phx.server", "declared_in": "README.md:82", "port": 4000}` | `{"command": "mix test", "declared_in": ".github/workflows/main.yml:141"}` |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | used_by | note | url |
| --- | --- | --- | --- | --- | --- | --- |
|  | database | docker-compose.yaml:3, mix.exs:146, .github/workflows/main.yml:95 | postgresql | lib/hexpm/repo.ex::RepoBase |  |  |
|  | servizio o API | mix.exs:48, config/runtime.exs:66 | aws.s3 | lib/hexpm/store/s3.ex::put_file |  |  |
|  | servizio o API | mix.exs:40, config/prod.exs:8, config/runtime.exs:236 | aws.sqs | lib/hexpm/hexdocs/queue.ex::start_link, lib/hexpm/preview/queue.ex::start_link |  |  |
|  | servizio o API | config/runtime.exs:235 | gcp.gcs | lib/hexpm/store/gcs.ex::put_file, lib/hexpm/application.ex::finch_pools |  |  |
|  | servizio o API | mix.exs:63 | gcp.gce | lib/hexpm/application.ex::goth_spec, lib/hexpm/store/gcs.ex:193 |  |  |
|  | servizio o API | config/prod.exs:43, rel/env.sh.eex:13 | kubernetes | lib/hexpm/application.ex::cluster_topologies |  |  |
|  | servizio o API | config/runtime.exs:90, config/runtime.exs:244 | fastly | lib/hexpm/cdn/fastly.ex::purge_key, lib/hexpm/cdn/fastly.ex::verify, lib/hexpm/cdn/fastly.ex::public_ips |  |  |
|  | servizio o API | config/config.exs:149, config/runtime.exs:155 | sendgrid | lib/hexpm/emails/mailer.ex::Mailer |  |  |
|  | autenticazione | config/config.exs:204, config/runtime.exs:120, mix.exs:157 | github.oauth | lib/hexpm_web/controllers/auth_controller.ex::callback |  |  |
|  | servizio o API | lib/hexpm/github/secret_scanning.ex:14, lib/hexpm/hexdocs/source_repo/github.ex:3, lib/hexpm/workload_identities/provider/github.ex:11 | github | lib/hexpm/github/secret_scanning.ex::fetch_public_keys, lib/hexpm/hexdocs/source_repo/github.ex::versions, lib/hexpm/workload_identities/provider/github.ex::resolve_immutable_ids |  |  |
|  | servizio o API | .github/workflows/main.yml:1, lib/hexpm/workload_identities/provider/github.ex:10 | github.actions | lib/hexpm/workload_identities/oidc.ex::fetch_json |  |  |
|  | servizio o API | .github/workflows/codeql.yml:32 | github.codeql |  |  |  |
|  | servizio o API | .github/workflows/main.yml:282 | google-container-registry |  |  |  |
| Identity provider | autenticazione | mix.exs:132, config/config.exs:59 |  | lib/hexpm/accounts/sso/oidc/oidcc.ex::exchange_code, lib/hexpm/accounts/sso/oidc/oidcc.ex::discover | the OpenID Connect provider of each organization; its address is a column of the database |  |
|  | servizio o API | config/runtime.exs:238, config/prod.exs:7 | typesense | lib/hexpm/hexdocs/search/typesense.ex::index, lib/hexpm/hexdocs/search/typesense.ex::delete |  |  |
|  | servizio o API | mix.exs:149, config/runtime.exs:145, .github/workflows/main.yml:308 | sentry | lib/hexpm/application.ex::start, lib/hexpm/sentry_client.ex::post, lib/hexpm/cron_monitor.ex::run |  |  |
|  | servizio o API | mix.exs:148, config/runtime.exs:186 | prometheus | lib/hexpm/application.ex::metrics_server_spec, lib/hexpm/prom_ex.ex::plugins |  |  |
|  | servizio o API | config/runtime.exs:77 | slack | lib/hexpm/slack.ex::post |  |  |
|  | servizio o API | config/runtime.exs:115, lib/hexpm_web/captcha.ex:5 | hcaptcha | lib/hexpm_web/captcha.ex::verify_token, assets/js/hooks/hcaptcha.js |  |  |
| Have I Been Pwned | servizio o API | lib/hexpm/pwned/hexpm.ex:7, config/prod.exs:11 |  | lib/hexpm/pwned/hexpm.ex:31 |  | https://api.pwnedpasswords.com/ |
| OSV | servizio o API | lib/hexpm/security/updater.ex:17 |  | lib/hexpm/security/updater.ex::perform |  | https://osv-vulnerabilities.storage.googleapis.com/Hex/all.zip |
| Varsel | servizio o API | config/config.exs:64, config/runtime.exs:105 |  | lib/hexpm/package_reports/varsel.ex::submit, lib/hexpm/package_reports/varsel.ex::erase |  | https://cna.erlef.org/api/hex |
| Hex billing | servizio o API | config/runtime.exs:93, config/dev.exs:47 |  | lib/hexpm/billing/hexpm.ex::report, lib/hexpm_web/controllers/dashboard/billing_proxy_controller.ex::proxy |  |  |
|  | servizio o API | lib/hexpm_web/router.ex:40 | stripe | lib/hexpm_web/templates/dashboard/organization/components/billing_subscription.ex:313 | only in the browser; the server side is in Hex billing |  |
|  | servizio o API | lib/hexpm_web/plugs/content_security_policy.ex:57 | plausible | lib/hexpm_web/templates/layout/root.html.heex:73, lib/hexpm/hexdocs/file_rewriter.ex:7 |  |  |
|  | servizio o API | lib/hexpm_web/router.ex:33 | gravatar | lib/hexpm_web/views/view_helpers.ex::gravatar_url |  |  |
| Image proxy | servizio o API | config/runtime.exs:97 |  | lib/hexpm_web/readme/url_rewriter.ex:146 |  |  |
| DNS | servizio o API | lib/hexpm/accounts/organization_domains.ex:283 |  | lib/hexpm/accounts/organization_domains.ex::lookup |  |  |
| DB-IP | servizio o API | lib/mix/tasks/download_geoip.ex:23 |  | lib/mix/tasks/download_geoip.ex::run |  | https://download.db-ip.com/free |

## 9. Entry points

### route

| kind | module | method | path | host | handler | at | literal | only_in | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | hexpm | GET | / | preview. | lib/hexpm_web/controllers/preview_redirect_controller.ex::index | lib/hexpm_web/router.ex:163 |  |  |  |
|  | hexpm | GET | /sitemap.xml | preview. | lib/hexpm_web/controllers/preview_redirect_controller.ex::sitemap | lib/hexpm_web/router.ex:164 |  |  |  |
|  | hexpm | GET | /preview/:package/sitemap.xml | preview. | lib/hexpm_web/controllers/preview_redirect_controller.ex::package_sitemap | lib/hexpm_web/router.ex:165 |  |  |  |
|  | hexpm | GET | /preview/:package/:version/sitemap.xml | preview. | lib/hexpm_web/controllers/preview_redirect_controller.ex::package_sitemap | lib/hexpm_web/router.ex:166 |  |  |  |
|  | hexpm | GET | /*path | preview. | lib/hexpm_web/controllers/preview_redirect_controller.ex::path | lib/hexpm_web/router.ex:167 |  |  |  |
|  | hexpm | GET | / | diff. | lib/hexpm_web/controllers/diff_redirect_controller.ex::index | lib/hexpm_web/router.ex:171 |  |  |  |
|  | hexpm | GET | /diff/:package/:versions | diff. | lib/hexpm_web/controllers/diff_redirect_controller.ex::show | lib/hexpm_web/router.ex:172 |  |  |  |
|  | hexpm | GET | /diffs | diff. | lib/hexpm_web/controllers/diff_redirect_controller.ex::index | lib/hexpm_web/router.ex:173 |  |  |  |
|  | hexpm | GET | /*path | diff. | lib/hexpm_web/controllers/diff_redirect_controller.ex::path | lib/hexpm_web/router.ex:174 |  |  |  |
|  | hexpm | GET | /:repository/:name/:version | readme. | lib/hexpm_web/controllers/readme_controller.ex::show | lib/hexpm_web/router.ex:180 |  |  |  |
|  | hexpm | GET | /:name/:version | readme. | lib/hexpm_web/controllers/readme_controller.ex::show | lib/hexpm_web/router.ex:181 |  |  |  |
|  | hexpm | GET | /:name | readme. | lib/hexpm_web/controllers/readme_controller.ex::show | lib/hexpm_web/router.ex:182 |  |  |  |
|  | hexpm | * | /*path | readme. | lib/hexpm_web/controllers/readme_controller.ex::not_found | lib/hexpm_web/router.ex:183 |  |  |  |
|  | hexpm | GET | /preview_sitemap.xml |  | lib/hexpm_web/controllers/preview_redirect_controller.ex::sitemap | lib/hexpm_web/router.ex:187 |  |  |  |
|  | hexpm | GET | /preview/sitemap.xml |  | lib/hexpm_web/controllers/sitemap_controller.ex::preview_index | lib/hexpm_web/router.ex:188 |  |  |  |
|  | hexpm | GET | /preview/:package/sitemap.xml |  | lib/hexpm_web/controllers/sitemap_controller.ex::preview_package | lib/hexpm_web/router.ex:189 |  |  |  |
|  | hexpm | GET | / |  | lib/hexpm_web/controllers/page_controller.ex::index | lib/hexpm_web/router.ex:195 |  |  |  |
|  | hexpm | GET | /about |  | lib/hexpm_web/controllers/page_controller.ex::about | lib/hexpm_web/router.ex:196 |  |  |  |
|  | hexpm | GET | /pricing |  | lib/hexpm_web/controllers/page_controller.ex::pricing | lib/hexpm_web/router.ex:197 |  |  |  |
|  | hexpm | GET | /sponsors |  | lib/hexpm_web/controllers/page_controller.ex::sponsors | lib/hexpm_web/router.ex:198 |  |  |  |
|  | hexpm | GET | /login |  | lib/hexpm_web/controllers/login_controller.ex::show | lib/hexpm_web/router.ex:200 |  |  |  |
|  | hexpm | POST | /login |  | lib/hexpm_web/controllers/login_controller.ex::create | lib/hexpm_web/router.ex:201 |  |  |  |
|  | hexpm | POST | /logout |  | lib/hexpm_web/controllers/login_controller.ex::delete | lib/hexpm_web/router.ex:202 |  |  |  |
|  | hexpm | GET | /organizations/:organization/authenticate |  | lib/hexpm_web/controllers/organization_auth_controller.ex::authenticate | lib/hexpm_web/router.ex:204 |  |  |  |
|  | hexpm | GET | /tfa |  | lib/hexpm_web/controllers/tfa_auth_controller.ex::show | lib/hexpm_web/router.ex:206 |  |  |  |
|  | hexpm | POST | /tfa |  | lib/hexpm_web/controllers/tfa_auth_controller.ex::create | lib/hexpm_web/router.ex:207 |  |  |  |
|  | hexpm | GET | /tfa/recovery |  | lib/hexpm_web/controllers/tfa_recovery_controller.ex::show | lib/hexpm_web/router.ex:209 |  |  |  |
|  | hexpm | POST | /tfa/recovery |  | lib/hexpm_web/controllers/tfa_recovery_controller.ex::create | lib/hexpm_web/router.ex:210 |  |  |  |
|  | hexpm | GET | /signup |  | lib/hexpm_web/controllers/signup_controller.ex::show | lib/hexpm_web/router.ex:212 |  |  |  |
|  | hexpm | POST | /signup |  | lib/hexpm_web/controllers/signup_controller.ex::create | lib/hexpm_web/router.ex:213 |  |  |  |
|  | hexpm | GET | /password/new |  | lib/hexpm_web/controllers/password_controller.ex::show | lib/hexpm_web/router.ex:215 |  |  |  |
|  | hexpm | POST | /password/new |  | lib/hexpm_web/controllers/password_controller.ex::update | lib/hexpm_web/router.ex:216 |  |  |  |
|  | hexpm | GET | /password/reset |  | lib/hexpm_web/controllers/password_reset_controller.ex::show | lib/hexpm_web/router.ex:218 |  |  |  |
|  | hexpm | POST | /password/reset |  | lib/hexpm_web/controllers/password_reset_controller.ex::create | lib/hexpm_web/router.ex:219 |  |  |  |
|  | hexpm | GET | /email/verify |  | lib/hexpm_web/controllers/email_verification_controller.ex::verify | lib/hexpm_web/router.ex:221 |  |  |  |
|  | hexpm | GET | /email/verification |  | lib/hexpm_web/controllers/email_verification_controller.ex::show | lib/hexpm_web/router.ex:222 |  |  |  |
|  | hexpm | POST | /email/verification |  | lib/hexpm_web/controllers/email_verification_controller.ex::create | lib/hexpm_web/router.ex:223 |  |  |  |
|  | hexpm | GET | /auth/complete-signup |  | lib/hexpm_web/controllers/auth_controller.ex::show_username_form | lib/hexpm_web/router.ex:225 |  |  |  |
|  | hexpm | POST | /auth/complete-signup |  | lib/hexpm_web/controllers/auth_controller.ex::complete_signup | lib/hexpm_web/router.ex:226 |  |  |  |
|  | hexpm | GET | /auth/:provider |  | lib/hexpm_web/controllers/auth_controller.ex::request | lib/hexpm_web/router.ex:227 |  |  |  |
|  | hexpm | GET | /auth/:provider/callback |  | lib/hexpm_web/controllers/auth_controller.ex::callback | lib/hexpm_web/router.ex:228 |  |  |  |
|  | hexpm | GET | /sso/callback/:organization |  | lib/hexpm_web/controllers/sso_controller.ex::callback | lib/hexpm_web/router.ex:230 |  |  |  |
|  | hexpm | GET | /sso/link |  | lib/hexpm_web/controllers/sso_controller.ex::link | lib/hexpm_web/router.ex:231 |  |  |  |
|  | hexpm | POST | /sso/link |  | lib/hexpm_web/controllers/sso_controller.ex::confirm_link | lib/hexpm_web/router.ex:232 |  |  |  |
|  | hexpm | POST | /sso/link/cancel |  | lib/hexpm_web/controllers/sso_controller.ex::cancel_link | lib/hexpm_web/router.ex:233 |  |  |  |
|  | hexpm | GET | /sso/org/:organization |  | lib/hexpm_web/controllers/sso_controller.ex::start | lib/hexpm_web/router.ex:234 |  |  |  |
|  | hexpm | GET | /organizations/authorize |  | lib/hexpm_web/controllers/sso_controller.ex::authorize | lib/hexpm_web/router.ex:238 |  |  |  |
|  | hexpm | POST | /organizations/authorize |  | lib/hexpm_web/controllers/sso_controller.ex::authorize_organization | lib/hexpm_web/router.ex:239 |  |  |  |
|  | hexpm | GET | /invites |  | lib/hexpm_web/controllers/organization_invitation_controller.ex::show | lib/hexpm_web/router.ex:241 |  |  |  |
|  | hexpm | POST | /invites |  | lib/hexpm_web/controllers/organization_invitation_controller.ex::accept | lib/hexpm_web/router.ex:242 |  |  |  |
|  | hexpm | GET | /organization-recovery |  | lib/hexpm_web/controllers/organization_recovery_controller.ex::show | lib/hexpm_web/router.ex:244 |  |  |  |
|  | hexpm | POST | /organization-recovery |  | lib/hexpm_web/controllers/organization_recovery_controller.ex::verify | lib/hexpm_web/router.ex:245 |  |  |  |
|  | hexpm | GET | /sudo |  | lib/hexpm_web/controllers/sudo_controller.ex::show | lib/hexpm_web/router.ex:247 |  |  |  |
|  | hexpm | POST | /sudo |  | lib/hexpm_web/controllers/sudo_controller.ex::create | lib/hexpm_web/router.ex:248 |  |  |  |
|  | hexpm | GET | /sudo/github |  | lib/hexpm_web/controllers/sudo_controller.ex::github | lib/hexpm_web/router.ex:249 |  |  |  |
|  | hexpm | GET | /sudo/recovery |  | lib/hexpm_web/controllers/sudo_controller.ex::show_recovery | lib/hexpm_web/router.ex:250 |  |  |  |
|  | hexpm | POST | /sudo/recovery |  | lib/hexpm_web/controllers/sudo_controller.ex::verify_recovery | lib/hexpm_web/router.ex:251 |  |  |  |
|  | hexpm | GET | /oauth/authorize |  | lib/hexpm_web/controllers/oauth_controller.ex::authorize | lib/hexpm_web/router.ex:253 |  |  |  |
|  | hexpm | POST | /oauth/authorize |  | lib/hexpm_web/controllers/oauth_controller.ex::consent | lib/hexpm_web/router.ex:254 |  |  |  |
|  | hexpm | GET | /oauth/device |  | lib/hexpm_web/controllers/device_controller.ex::show | lib/hexpm_web/router.ex:255 |  |  |  |
|  | hexpm | POST | /oauth/device |  | lib/hexpm_web/controllers/device_controller.ex::create | lib/hexpm_web/router.ex:256 |  |  |  |
|  | hexpm | GET | /oauth/device/authorize |  | lib/hexpm_web/controllers/device_controller.ex::authorize_show | lib/hexpm_web/router.ex:257 |  |  |  |
|  | hexpm | POST | /oauth/device/authorize |  | lib/hexpm_web/controllers/device_controller.ex::authorize_create | lib/hexpm_web/router.ex:258 |  |  |  |
|  | hexpm | GET | /dashboard/staged-releases |  | lib/hexpm_web/controllers/staged_release_controller.ex::index | lib/hexpm_web/router.ex:260 |  |  |  |
|  | hexpm | GET | /dashboard/staged-releases/:repository/:name/:version |  | lib/hexpm_web/controllers/staged_release_controller.ex::show | lib/hexpm_web/router.ex:264 | "/" |  |  |
|  | hexpm | POST | /dashboard/staged-releases/:repository/:name/:version/approve |  | lib/hexpm_web/controllers/staged_release_controller.ex::approve | lib/hexpm_web/router.ex:265 | /approve |  |  |
|  | hexpm | POST | /dashboard/staged-releases/:repository/:name/:version/reject |  | lib/hexpm_web/controllers/staged_release_controller.ex::reject | lib/hexpm_web/router.ex:266 | /reject |  |  |
|  | hexpm | GET | /dashboard/staged-releases/:repository/:name/:version/release.tar |  | lib/hexpm_web/controllers/staged_release_controller.ex::tarball | lib/hexpm_web/router.ex:267 | /release.tar |  |  |
|  | hexpm | GET | /dashboard/staged-releases/:repository/:name/:version/docs.tar.gz |  | lib/hexpm_web/controllers/staged_release_controller.ex::docs | lib/hexpm_web/router.ex:268 | /docs.tar.gz |  |  |
|  | hexpm | GET | /dashboard/staged-releases/:repository/:name/:version/docs |  | lib/hexpm_web/controllers/staged_release_controller.ex::show | lib/hexpm_web/router.ex:273 | "/" |  |  |
|  | hexpm | POST | /dashboard/staged-releases/:repository/:name/:version/docs/approve |  | lib/hexpm_web/controllers/staged_release_controller.ex::approve | lib/hexpm_web/router.ex:274 | /approve |  |  |
|  | hexpm | POST | /dashboard/staged-releases/:repository/:name/:version/docs/reject |  | lib/hexpm_web/controllers/staged_release_controller.ex::reject | lib/hexpm_web/router.ex:275 | /reject |  |  |
|  | hexpm | GET | /dashboard/staged-releases/:repository/:name/:version/docs/docs.tar.gz |  | lib/hexpm_web/controllers/staged_release_controller.ex::docs | lib/hexpm_web/router.ex:276 | /docs.tar.gz |  |  |
|  | hexpm | GET | /dashboard/orgs/:dashboard_org/staged-publishing |  | lib/hexpm_web/controllers/staged_publishing_controller.ex::show | lib/hexpm_web/router.ex:279 |  |  |  |
|  | hexpm | POST | /dashboard/orgs/:dashboard_org/staged-publishing/enable |  | lib/hexpm_web/controllers/staged_publishing_controller.ex::enable | lib/hexpm_web/router.ex:281 |  |  |  |
|  | hexpm | POST | /dashboard/orgs/:dashboard_org/staged-publishing/disable |  | lib/hexpm_web/controllers/staged_publishing_controller.ex::disable | lib/hexpm_web/router.ex:285 |  |  |  |
|  | hexpm | GET | /dashboard |  | lib/hexpm_web/controllers/dashboard_controller.ex::index | lib/hexpm_web/router.ex:289 |  |  |  |
|  | hexpm | GET | /users/:username |  | lib/hexpm_web/controllers/user_controller.ex::show | lib/hexpm_web/router.ex:291 |  |  |  |
|  | hexpm | GET | /users/:username/stats |  | lib/hexpm_web/controllers/user_controller.ex::stats | lib/hexpm_web/router.ex:292 |  |  |  |
|  | hexpm | GET | /orgs/:username |  | lib/hexpm_web/controllers/user_controller.ex::show | lib/hexpm_web/router.ex:294 |  |  |  |
|  | hexpm | GET | /orgs/:username/members |  | lib/hexpm_web/controllers/user_controller.ex::members | lib/hexpm_web/router.ex:295 |  |  |  |
|  | hexpm | GET | /docs |  | lib/hexpm_web/controllers/docs_controller.ex::index | lib/hexpm_web/router.ex:297 |  |  |  |
|  | hexpm | GET | /docs/usage |  | lib/hexpm_web/controllers/docs_controller.ex::usage | lib/hexpm_web/router.ex:298 |  |  |  |
|  | hexpm | GET | /docs/publish |  | lib/hexpm_web/controllers/docs_controller.ex::publish | lib/hexpm_web/router.ex:299 |  |  |  |
|  | hexpm | GET | /docs/tasks |  | lib/hexpm_web/controllers/docs_controller.ex::tasks | lib/hexpm_web/router.ex:300 |  |  |  |
|  | hexpm | GET | /docs/gleam-usage |  | lib/hexpm_web/controllers/docs_controller.ex::gleam_usage | lib/hexpm_web/router.ex:301 |  |  |  |
|  | hexpm | GET | /docs/rebar3-usage |  | lib/hexpm_web/controllers/docs_controller.ex::rebar3_usage | lib/hexpm_web/router.ex:302 |  |  |  |
|  | hexpm | GET | /docs/rebar3-publish |  | lib/hexpm_web/controllers/docs_controller.ex::rebar3_publish | lib/hexpm_web/router.ex:303 |  |  |  |
|  | hexpm | GET | /docs/rebar3-private |  | lib/hexpm_web/controllers/docs_controller.ex::rebar3_private | lib/hexpm_web/router.ex:304 |  |  |  |
|  | hexpm | GET | /docs/rebar3-tasks |  | lib/hexpm_web/controllers/docs_controller.ex::rebar3_tasks | lib/hexpm_web/router.ex:305 |  |  |  |
|  | hexpm | GET | /docs/private |  | lib/hexpm_web/controllers/docs_controller.ex::private | lib/hexpm_web/router.ex:306 |  |  |  |
|  | hexpm | GET | /docs/dependency-policies |  | lib/hexpm_web/controllers/docs_controller.ex::dependency_policies | lib/hexpm_web/router.ex:307 |  |  |  |
|  | hexpm | GET | /docs/keys |  | lib/hexpm_web/controllers/docs_controller.ex::keys | lib/hexpm_web/router.ex:308 |  |  |  |
|  | hexpm | GET | /docs/organization-sso |  | lib/hexpm_web/controllers/docs_controller.ex::organization_sso | lib/hexpm_web/router.ex:309 |  |  |  |
|  | hexpm | GET | /docs/workload-identity |  | lib/hexpm_web/controllers/docs_controller.ex::workload_identity | lib/hexpm_web/router.ex:310 |  |  |  |
|  | hexpm | GET | /docs/organization-tfa |  | lib/hexpm_web/controllers/docs_controller.ex::organization_tfa | lib/hexpm_web/router.ex:311 |  |  |  |
|  | hexpm | GET | /docs/faq |  | lib/hexpm_web/controllers/docs_controller.ex::faq | lib/hexpm_web/router.ex:312 |  |  |  |
|  | hexpm | GET | /docs/mirrors |  | lib/hexpm_web/controllers/docs_controller.ex::mirrors | lib/hexpm_web/router.ex:313 |  |  |  |
|  | hexpm | GET | /docs/public-keys |  | lib/hexpm_web/controllers/docs_controller.ex::public_keys | lib/hexpm_web/router.ex:314 |  |  |  |
|  | hexpm | GET | /docs/leaked-keys |  | lib/hexpm_web/controllers/docs_controller.ex::leaked_keys | lib/hexpm_web/router.ex:315 |  |  |  |
|  | hexpm | GET | /docs/self-hosting |  | lib/hexpm_web/controllers/docs_controller.ex::self_hosting | lib/hexpm_web/router.ex:316 |  |  |  |
|  | hexpm | GET | /policies/codeofconduct |  | lib/hexpm_web/controllers/policy_controller.ex::coc | lib/hexpm_web/router.ex:318 |  |  |  |
|  | hexpm | GET | /policies/privacy |  | lib/hexpm_web/controllers/policy_controller.ex::privacy | lib/hexpm_web/router.ex:319 |  |  |  |
|  | hexpm | GET | /policies/termsofservice |  | lib/hexpm_web/controllers/policy_controller.ex::tos | lib/hexpm_web/router.ex:320 |  |  |  |
|  | hexpm | GET | /policies/copyright |  | lib/hexpm_web/controllers/policy_controller.ex::copyright | lib/hexpm_web/router.ex:321 |  |  |  |
|  | hexpm | GET | /policies/dispute |  | lib/hexpm_web/controllers/policy_controller.ex::dispute | lib/hexpm_web/router.ex:322 |  |  |  |
|  | hexpm | GET | /policies/subprocessors |  | lib/hexpm_web/controllers/policy_controller.ex::subprocessors | lib/hexpm_web/router.ex:323 |  |  |  |
|  | hexpm | GET | /policies/dpa |  | lib/hexpm_web/controllers/policy_controller.ex::dpa | lib/hexpm_web/router.ex:324 |  |  |  |
|  | hexpm | GET | /policies/security |  | lib/hexpm_web/controllers/policy_controller.ex::security | lib/hexpm_web/router.ex:325 |  |  |  |
| live | hexpm | GET | /packages |  | lib/hexpm_web/live/package_live/index.ex::mount | lib/hexpm_web/router.ex:330 |  |  |  |
| live | hexpm | GET | /packages/:name/report |  | lib/hexpm_web/live/package_report_live.ex::mount | lib/hexpm_web/router.ex:331 |  |  |  |
| live | hexpm | GET | /packages/:repository/:name/report |  | lib/hexpm_web/live/package_report_live.ex::mount | lib/hexpm_web/router.ex:332 |  |  |  |
| live | hexpm | GET | /diff/:package/:versions |  | lib/hexpm_web/live/diff_live.ex::mount | lib/hexpm_web/router.ex:333 |  |  |  |
| live | hexpm | GET | /diff/:repository/:package/:versions |  | lib/hexpm_web/live/diff_live.ex::mount | lib/hexpm_web/router.ex:334 |  |  |  |
|  | hexpm | GET | /diffs |  | lib/hexpm_web/controllers/diff_controller.ex::index | lib/hexpm_web/router.ex:337 |  |  |  |
|  | hexpm | GET | /preview/:package |  | lib/hexpm_web/controllers/preview_redirect_controller.ex::latest | lib/hexpm_web/router.ex:339 |  |  |  |
|  | hexpm | GET | /preview/:package/show/*filename |  | lib/hexpm_web/controllers/preview_redirect_controller.ex::latest_file | lib/hexpm_web/router.ex:340 |  |  |  |
|  | hexpm | GET | /preview/:package/:version |  | lib/hexpm_web/controllers/preview_redirect_controller.ex::version | lib/hexpm_web/router.ex:341 |  |  |  |
|  | hexpm | GET | /preview/:package/:version/show/*filename |  | lib/hexpm_web/controllers/preview_redirect_controller.ex::version_file | lib/hexpm_web/router.ex:342 |  |  |  |
| live | hexpm | GET | /packages/:package/:version/files |  | lib/hexpm_web/live/preview_live.ex::mount | lib/hexpm_web/router.ex:346 |  |  |  |
| live | hexpm | GET | /packages/:package/:version/files/*filename |  | lib/hexpm_web/live/preview_live.ex::mount | lib/hexpm_web/router.ex:347 |  |  |  |
| live | hexpm | GET | /packages/:repository/:package/:version/files |  | lib/hexpm_web/live/preview_live.ex::mount | lib/hexpm_web/router.ex:348 |  |  |  |
| live | hexpm | GET | /packages/:repository/:package/:version/files/*filename |  | lib/hexpm_web/live/preview_live.ex::mount | lib/hexpm_web/router.ex:349 |  |  |  |
|  | hexpm | GET | /packages/:name/owners |  | lib/hexpm_web/controllers/package_owner_controller.ex::index | lib/hexpm_web/router.ex:352 |  |  |  |
|  | hexpm | POST | /packages/:name/owners |  | lib/hexpm_web/controllers/package_owner_controller.ex::create | lib/hexpm_web/router.ex:353 |  |  |  |
|  | hexpm | PUT | /packages/:name/owners/:username |  | lib/hexpm_web/controllers/package_owner_controller.ex::update | lib/hexpm_web/router.ex:354 |  |  |  |
|  | hexpm | DELETE | /packages/:name/owners/:username |  | lib/hexpm_web/controllers/package_owner_controller.ex::delete | lib/hexpm_web/router.ex:355 |  |  |  |
|  | hexpm | GET | /packages/:name/staged-publishing |  | lib/hexpm_web/controllers/package_staged_publishing_controller.ex::show | lib/hexpm_web/router.ex:356 |  |  |  |
|  | hexpm | POST | /packages/:name/staged-publishing/enable |  | lib/hexpm_web/controllers/package_staged_publishing_controller.ex::enable | lib/hexpm_web/router.ex:357 |  |  |  |
|  | hexpm | POST | /packages/:name/staged-publishing/disable |  | lib/hexpm_web/controllers/package_staged_publishing_controller.ex::disable | lib/hexpm_web/router.ex:359 |  |  |  |
|  | hexpm | GET | /packages/:name/workload-identities |  | lib/hexpm_web/controllers/package_workload_identity_controller.ex::index | lib/hexpm_web/router.ex:360 |  |  |  |
|  | hexpm | POST | /packages/:name/workload-identities |  | lib/hexpm_web/controllers/package_workload_identity_controller.ex::create | lib/hexpm_web/router.ex:361 |  |  |  |
|  | hexpm | GET | /packages/:name/workload-identities/:id/edit |  | lib/hexpm_web/controllers/package_workload_identity_controller.ex::edit | lib/hexpm_web/router.ex:363 |  |  |  |
|  | hexpm | PUT | /packages/:name/workload-identities/:id |  | lib/hexpm_web/controllers/package_workload_identity_controller.ex::update | lib/hexpm_web/router.ex:367 |  |  |  |
|  | hexpm | DELETE | /packages/:name/workload-identities/:id |  | lib/hexpm_web/controllers/package_workload_identity_controller.ex::delete | lib/hexpm_web/router.ex:368 |  |  |  |
|  | hexpm | GET | /packages/:name |  | lib/hexpm_web/controllers/package_controller.ex::show | lib/hexpm_web/router.ex:369 |  |  |  |
|  | hexpm | GET | /packages/:name/audit-logs |  | lib/hexpm_web/controllers/package_controller.ex::audit_logs | lib/hexpm_web/router.ex:370 |  |  |  |
|  | hexpm | GET | /packages/:name/dependents |  | lib/hexpm_web/controllers/package_controller.ex::dependents | lib/hexpm_web/router.ex:371 |  |  |  |
|  | hexpm | GET | /packages/:name/dependencies |  | lib/hexpm_web/controllers/package_controller.ex::dependencies | lib/hexpm_web/router.ex:372 |  |  |  |
|  | hexpm | GET | /packages/:name/versions |  | lib/hexpm_web/controllers/package_controller.ex::versions | lib/hexpm_web/router.ex:373 |  |  |  |
|  | hexpm | GET | /packages/:name/advisories |  | lib/hexpm_web/controllers/package_controller.ex::advisories | lib/hexpm_web/router.ex:374 |  |  |  |
|  | hexpm | GET | /packages/:name/:version/dependencies |  | lib/hexpm_web/controllers/package_controller.ex::dependencies | lib/hexpm_web/router.ex:375 |  |  |  |
|  | hexpm | GET | /packages/:name/versions/retire |  | lib/hexpm_web/controllers/release_retirement_controller.ex::show_all | lib/hexpm_web/router.ex:376 |  |  |  |
|  | hexpm | POST | /packages/:name/versions/retire |  | lib/hexpm_web/controllers/release_retirement_controller.ex::create_all | lib/hexpm_web/router.ex:377 |  |  |  |
|  | hexpm | GET | /packages/:name/:version/retire |  | lib/hexpm_web/controllers/release_retirement_controller.ex::show | lib/hexpm_web/router.ex:378 |  |  |  |
|  | hexpm | POST | /packages/:name/:version/retire |  | lib/hexpm_web/controllers/release_retirement_controller.ex::create | lib/hexpm_web/router.ex:379 |  |  |  |
|  | hexpm | DELETE | /packages/:name/:version/retire |  | lib/hexpm_web/controllers/release_retirement_controller.ex::delete | lib/hexpm_web/router.ex:380 |  |  |  |
|  | hexpm | GET | /packages/:name/:version/changelog |  | lib/hexpm_web/controllers/package_controller.ex::docs_file | lib/hexpm_web/router.ex:384 | /packages/:name/:version/#{kind} |  |  |
|  | hexpm | GET | /packages/:name/:version/license |  | lib/hexpm_web/controllers/package_controller.ex::docs_file | lib/hexpm_web/router.ex:384 | /packages/:name/:version/#{kind} |  |  |
|  | hexpm | GET | /packages/:name/:version/security |  | lib/hexpm_web/controllers/package_controller.ex::docs_file | lib/hexpm_web/router.ex:384 | /packages/:name/:version/#{kind} |  |  |
|  | hexpm | GET | /packages/:name/:version/threat_model |  | lib/hexpm_web/controllers/package_controller.ex::docs_file | lib/hexpm_web/router.ex:384 | /packages/:name/:version/#{kind} |  |  |
|  | hexpm | GET | /packages/:name/:version/support |  | lib/hexpm_web/controllers/package_controller.ex::docs_file | lib/hexpm_web/router.ex:384 | /packages/:name/:version/#{kind} |  |  |
|  | hexpm | GET | /packages/:name/:version/acknowledgments |  | lib/hexpm_web/controllers/package_controller.ex::docs_file | lib/hexpm_web/router.ex:384 | /packages/:name/:version/#{kind} |  |  |
|  | hexpm | GET | /packages/:repository/:name/:version/changelog |  | lib/hexpm_web/controllers/package_controller.ex::docs_file | lib/hexpm_web/router.ex:387 | /packages/:repository/:name/:version/#{kind} |  |  |
|  | hexpm | GET | /packages/:repository/:name/:version/license |  | lib/hexpm_web/controllers/package_controller.ex::docs_file | lib/hexpm_web/router.ex:387 | /packages/:repository/:name/:version/#{kind} |  |  |
|  | hexpm | GET | /packages/:repository/:name/:version/security |  | lib/hexpm_web/controllers/package_controller.ex::docs_file | lib/hexpm_web/router.ex:387 | /packages/:repository/:name/:version/#{kind} |  |  |
|  | hexpm | GET | /packages/:repository/:name/:version/threat_model |  | lib/hexpm_web/controllers/package_controller.ex::docs_file | lib/hexpm_web/router.ex:387 | /packages/:repository/:name/:version/#{kind} |  |  |
|  | hexpm | GET | /packages/:repository/:name/:version/support |  | lib/hexpm_web/controllers/package_controller.ex::docs_file | lib/hexpm_web/router.ex:387 | /packages/:repository/:name/:version/#{kind} |  |  |
|  | hexpm | GET | /packages/:repository/:name/:version/acknowledgments |  | lib/hexpm_web/controllers/package_controller.ex::docs_file | lib/hexpm_web/router.ex:387 | /packages/:repository/:name/:version/#{kind} |  |  |
|  | hexpm | GET | /packages/:name/:version |  | lib/hexpm_web/controllers/package_controller.ex::show | lib/hexpm_web/router.ex:391 |  |  |  |
|  | hexpm | GET | /packages/:repository/:name/owners |  | lib/hexpm_web/controllers/package_owner_controller.ex::index | lib/hexpm_web/router.ex:392 |  |  |  |
|  | hexpm | POST | /packages/:repository/:name/owners |  | lib/hexpm_web/controllers/package_owner_controller.ex::create | lib/hexpm_web/router.ex:393 |  |  |  |
|  | hexpm | PUT | /packages/:repository/:name/owners/:username |  | lib/hexpm_web/controllers/package_owner_controller.ex::update | lib/hexpm_web/router.ex:394 |  |  |  |
|  | hexpm | DELETE | /packages/:repository/:name/owners/:username |  | lib/hexpm_web/controllers/package_owner_controller.ex::delete | lib/hexpm_web/router.ex:395 |  |  |  |
|  | hexpm | GET | /packages/:repository/:name/staged-publishing |  | lib/hexpm_web/controllers/package_staged_publishing_controller.ex::show | lib/hexpm_web/router.ex:396 |  |  |  |
|  | hexpm | POST | /packages/:repository/:name/staged-publishing/enable |  | lib/hexpm_web/controllers/package_staged_publishing_controller.ex::enable | lib/hexpm_web/router.ex:398 |  |  |  |
|  | hexpm | POST | /packages/:repository/:name/staged-publishing/disable |  | lib/hexpm_web/controllers/package_staged_publishing_controller.ex::disable | lib/hexpm_web/router.ex:402 |  |  |  |
|  | hexpm | GET | /packages/:repository/:name/workload-identities |  | lib/hexpm_web/controllers/package_workload_identity_controller.ex::index | lib/hexpm_web/router.ex:406 |  |  |  |
|  | hexpm | POST | /packages/:repository/:name/workload-identities |  | lib/hexpm_web/controllers/package_workload_identity_controller.ex::create | lib/hexpm_web/router.ex:410 |  |  |  |
|  | hexpm | GET | /packages/:repository/:name/workload-identities/:id/edit |  | lib/hexpm_web/controllers/package_workload_identity_controller.ex::edit | lib/hexpm_web/router.ex:414 |  |  |  |
|  | hexpm | PUT | /packages/:repository/:name/workload-identities/:id |  | lib/hexpm_web/controllers/package_workload_identity_controller.ex::update | lib/hexpm_web/router.ex:418 |  |  |  |
|  | hexpm | DELETE | /packages/:repository/:name/workload-identities/:id |  | lib/hexpm_web/controllers/package_workload_identity_controller.ex::delete | lib/hexpm_web/router.ex:422 |  |  |  |
|  | hexpm | GET | /packages/:repository/:name/audit-logs |  | lib/hexpm_web/controllers/package_controller.ex::audit_logs | lib/hexpm_web/router.ex:426 |  |  |  |
|  | hexpm | GET | /packages/:repository/:name/dependents |  | lib/hexpm_web/controllers/package_controller.ex::dependents | lib/hexpm_web/router.ex:427 |  |  |  |
|  | hexpm | GET | /packages/:repository/:name/versions |  | lib/hexpm_web/controllers/package_controller.ex::versions | lib/hexpm_web/router.ex:428 |  |  |  |
|  | hexpm | GET | /packages/:repository/:name/advisories |  | lib/hexpm_web/controllers/package_controller.ex::advisories | lib/hexpm_web/router.ex:429 |  |  |  |
|  | hexpm | GET | /packages/:repository/:name/:version/dependencies |  | lib/hexpm_web/controllers/package_controller.ex::dependencies | lib/hexpm_web/router.ex:430 |  |  |  |
|  | hexpm | GET | /packages/:repository/:name/versions/retire |  | lib/hexpm_web/controllers/release_retirement_controller.ex::show_all | lib/hexpm_web/router.ex:431 |  |  |  |
|  | hexpm | POST | /packages/:repository/:name/versions/retire |  | lib/hexpm_web/controllers/release_retirement_controller.ex::create_all | lib/hexpm_web/router.ex:432 |  |  |  |
|  | hexpm | GET | /packages/:repository/:name/:version/retire |  | lib/hexpm_web/controllers/release_retirement_controller.ex::show | lib/hexpm_web/router.ex:433 |  |  |  |
|  | hexpm | POST | /packages/:repository/:name/:version/retire |  | lib/hexpm_web/controllers/release_retirement_controller.ex::create | lib/hexpm_web/router.ex:434 |  |  |  |
|  | hexpm | DELETE | /packages/:repository/:name/:version/retire |  | lib/hexpm_web/controllers/release_retirement_controller.ex::delete | lib/hexpm_web/router.ex:435 |  |  |  |
|  | hexpm | GET | /packages/:repository/:name/:version/raw/*filename |  | lib/hexpm_web/controllers/preview_raw_controller.ex::show | lib/hexpm_web/router.ex:436 |  |  |  |
|  | hexpm | GET | /packages/:repository/:name/:version/readme-image/*filename |  | lib/hexpm_web/controllers/preview_image_controller.ex::show | lib/hexpm_web/router.ex:438 |  |  |  |
|  | hexpm | GET | /packages/:repository/:name/:version |  | lib/hexpm_web/controllers/package_controller.ex::show | lib/hexpm_web/router.ex:442 |  |  |  |
|  | hexpm | GET | /blog |  | lib/hexpm_web/controllers/blog_controller.ex::index | lib/hexpm_web/router.ex:444 |  |  |  |
|  | hexpm | GET | /blog/:slug |  | lib/hexpm_web/controllers/blog_controller.ex::show | lib/hexpm_web/router.ex:445 |  |  |  |
|  | hexpm | GET | /l/:short_code |  | lib/hexpm_web/controllers/short_url_controller.ex::show | lib/hexpm_web/router.ex:447 |  |  |  |
|  | hexpm | GET | /dashboard/profile |  | lib/hexpm_web/controllers/dashboard/profile_controller.ex::index | lib/hexpm_web/router.ex:453 | /profile |  |  |
|  | hexpm | POST | /dashboard/profile |  | lib/hexpm_web/controllers/dashboard/profile_controller.ex::update | lib/hexpm_web/router.ex:454 | /profile |  |  |
|  | hexpm | POST | /dashboard/profile/organizations/:organization |  | lib/hexpm_web/controllers/dashboard/profile_controller.ex::update_membership_visibility | lib/hexpm_web/router.ex:456 | /profile/organizations/:organization |  |  |
|  | hexpm | GET | /dashboard/security |  | lib/hexpm_web/controllers/dashboard/security_controller.ex::index | lib/hexpm_web/router.ex:458 | /security |  |  |
|  | hexpm | POST | /dashboard/security/change-password |  | lib/hexpm_web/controllers/dashboard/security_controller.ex::change_password | lib/hexpm_web/router.ex:460 | /security/change-password |  |  |
|  | hexpm | POST | /dashboard/security/add-password |  | lib/hexpm_web/controllers/dashboard/security_controller.ex::add_password | lib/hexpm_web/router.ex:463 | /security/add-password |  |  |
|  | hexpm | POST | /dashboard/security/remove-password |  | lib/hexpm_web/controllers/dashboard/security_controller.ex::remove_password | lib/hexpm_web/router.ex:465 | /security/remove-password |  |  |
|  | hexpm | POST | /dashboard/security/connect-github |  | lib/hexpm_web/controllers/dashboard/security_controller.ex::connect_github | lib/hexpm_web/router.ex:468 | /security/connect-github |  |  |
|  | hexpm | POST | /dashboard/security/disconnect-github |  | lib/hexpm_web/controllers/dashboard/security_controller.ex::disconnect_github | lib/hexpm_web/router.ex:470 | /security/disconnect-github |  |  |
|  | hexpm | POST | /dashboard/security/enable-tfa |  | lib/hexpm_web/controllers/dashboard/security_controller.ex::enable_tfa | lib/hexpm_web/router.ex:473 | /security/enable-tfa |  |  |
|  | hexpm | POST | /dashboard/security/disable-tfa |  | lib/hexpm_web/controllers/dashboard/security_controller.ex::disable_tfa | lib/hexpm_web/router.ex:474 | /security/disable-tfa |  |  |
|  | hexpm | GET | /dashboard/security/recovery-codes |  | lib/hexpm_web/controllers/dashboard/security_controller.ex::recovery_codes | lib/hexpm_web/router.ex:476 | /security/recovery-codes |  |  |
|  | hexpm | POST | /dashboard/security/rotate-recovery-codes |  | lib/hexpm_web/controllers/dashboard/security_controller.ex::rotate_recovery_codes | lib/hexpm_web/router.ex:478 | /security/rotate-recovery-codes |  |  |
|  | hexpm | POST | /dashboard/security/reset-auth-app |  | lib/hexpm_web/controllers/dashboard/security_controller.ex::reset_auth_app | lib/hexpm_web/router.ex:481 | /security/reset-auth-app |  |  |
|  | hexpm | POST | /dashboard/security/verify-tfa-code |  | lib/hexpm_web/controllers/dashboard/security_controller.ex::verify_tfa_code | lib/hexpm_web/router.ex:483 | /security/verify-tfa-code |  |  |
|  | hexpm | GET | /dashboard/invitations |  | lib/hexpm_web/controllers/dashboard/invitation_controller.ex::index | lib/hexpm_web/router.ex:486 | /invitations |  |  |
|  | hexpm | POST | /dashboard/invitations/:organization/accept |  | lib/hexpm_web/controllers/dashboard/invitation_controller.ex::accept | lib/hexpm_web/router.ex:487 | /invitations/:organization/accept |  |  |
|  | hexpm | POST | /dashboard/invitations/:organization/decline |  | lib/hexpm_web/controllers/dashboard/invitation_controller.ex::decline | lib/hexpm_web/router.ex:488 | /invitations/:organization/decline |  |  |
|  | hexpm | POST | /dashboard/invitations/:organization/restore |  | lib/hexpm_web/controllers/dashboard/invitation_controller.ex::restore | lib/hexpm_web/router.ex:489 | /invitations/:organization/restore |  |  |
|  | hexpm | POST | /dashboard/invitations/:organization/block |  | lib/hexpm_web/controllers/dashboard/invitation_controller.ex::block | lib/hexpm_web/router.ex:490 | /invitations/:organization/block |  |  |
|  | hexpm | POST | /dashboard/invitations/blocks/:organization/unblock |  | lib/hexpm_web/controllers/dashboard/invitation_controller.ex::unblock | lib/hexpm_web/router.ex:491 | /invitations/blocks/:organization/unblock |  |  |
|  | hexpm | GET | /dashboard/email |  | lib/hexpm_web/controllers/dashboard/email_controller.ex::index | lib/hexpm_web/router.ex:493 | /email |  |  |
|  | hexpm | POST | /dashboard/email |  | lib/hexpm_web/controllers/dashboard/email_controller.ex::create | lib/hexpm_web/router.ex:494 | /email |  |  |
|  | hexpm | DELETE | /dashboard/email |  | lib/hexpm_web/controllers/dashboard/email_controller.ex::delete | lib/hexpm_web/router.ex:495 | /email |  |  |
|  | hexpm | POST | /dashboard/email/primary |  | lib/hexpm_web/controllers/dashboard/email_controller.ex::primary | lib/hexpm_web/router.ex:496 | /email/primary |  |  |
|  | hexpm | POST | /dashboard/email/public |  | lib/hexpm_web/controllers/dashboard/email_controller.ex::public | lib/hexpm_web/router.ex:497 | /email/public |  |  |
|  | hexpm | POST | /dashboard/email/resend |  | lib/hexpm_web/controllers/dashboard/email_controller.ex::resend_verify | lib/hexpm_web/router.ex:498 | /email/resend |  |  |
|  | hexpm | POST | /dashboard/email/gravatar |  | lib/hexpm_web/controllers/dashboard/email_controller.ex::gravatar | lib/hexpm_web/router.ex:499 | /email/gravatar |  |  |
|  | hexpm | POST | /dashboard/email/options |  | lib/hexpm_web/controllers/dashboard/email_controller.ex::update_options | lib/hexpm_web/router.ex:500 | /email/options |  |  |
|  | hexpm | GET | /dashboard/repos |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::redirect_repo | lib/hexpm_web/router.ex:502 | /repos |  |  |
|  | hexpm | GET | /dashboard/repos/*glob |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::redirect_repo | lib/hexpm_web/router.ex:503 | /repos/*glob |  |  |
|  | hexpm | GET | /dashboard/orgs |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::new | lib/hexpm_web/router.ex:504 | /orgs |  |  |
|  | hexpm | POST | /dashboard/orgs |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::create | lib/hexpm_web/router.ex:505 | /orgs |  |  |
|  | hexpm | GET | /dashboard/orgs/:dashboard_org |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::show | lib/hexpm_web/router.ex:506 | /orgs/:dashboard_org |  |  |
|  | hexpm | POST | /dashboard/orgs/:dashboard_org |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::update | lib/hexpm_web/router.ex:507 | /orgs/:dashboard_org |  |  |
|  | hexpm | GET | /dashboard/orgs/:dashboard_org/members |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::members | lib/hexpm_web/router.ex:508 | /orgs/:dashboard_org/members |  |  |
|  | hexpm | POST | /dashboard/orgs/:dashboard_org/tfa |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::configure_tfa | lib/hexpm_web/router.ex:509 | /orgs/:dashboard_org/tfa |  |  |
|  | hexpm | GET | /dashboard/orgs/:dashboard_org/keys |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::keys | lib/hexpm_web/router.ex:510 | /orgs/:dashboard_org/keys |  |  |
|  | hexpm | GET | /dashboard/orgs/:dashboard_org/packages |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::packages | lib/hexpm_web/router.ex:511 | /orgs/:dashboard_org/packages |  |  |
|  | hexpm | GET | /dashboard/orgs/:dashboard_org/audit-logs |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::audit_logs | lib/hexpm_web/router.ex:512 | /orgs/:dashboard_org/audit-logs |  |  |
|  | hexpm | GET | /dashboard/orgs/:dashboard_org/sso |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::sso | lib/hexpm_web/router.ex:513 | /orgs/:dashboard_org/sso |  |  |
|  | hexpm | POST | /dashboard/orgs/:dashboard_org/sso |  | lib/hexpm_web/controllers/dashboard/organization_sso_controller.ex::configure | lib/hexpm_web/router.ex:514 | /orgs/:dashboard_org/sso |  |  |
|  | hexpm | POST | /dashboard/orgs/:dashboard_org/sso/test |  | lib/hexpm_web/controllers/dashboard/organization_sso_controller.ex::test | lib/hexpm_web/router.ex:515 | /orgs/:dashboard_org/sso/test |  |  |
|  | hexpm | POST | /dashboard/orgs/:dashboard_org/sso/enable |  | lib/hexpm_web/controllers/dashboard/organization_sso_controller.ex::enable | lib/hexpm_web/router.ex:516 | /orgs/:dashboard_org/sso/enable |  |  |
|  | hexpm | POST | /dashboard/orgs/:dashboard_org/sso/disable |  | lib/hexpm_web/controllers/dashboard/organization_sso_controller.ex::disable | lib/hexpm_web/router.ex:517 | /orgs/:dashboard_org/sso/disable |  |  |
|  | hexpm | POST | /dashboard/orgs/:dashboard_org/sso/delete |  | lib/hexpm_web/controllers/dashboard/organization_sso_controller.ex::delete | lib/hexpm_web/router.ex:518 | /orgs/:dashboard_org/sso/delete |  |  |
|  | hexpm | POST | /dashboard/orgs/:dashboard_org/sso/rotate |  | lib/hexpm_web/controllers/dashboard/organization_sso_controller.ex::rotate | lib/hexpm_web/router.ex:519 | /orgs/:dashboard_org/sso/rotate |  |  |
|  | hexpm | POST | /dashboard/orgs/:dashboard_org/sso/promote |  | lib/hexpm_web/controllers/dashboard/organization_sso_controller.ex::promote | lib/hexpm_web/router.ex:520 | /orgs/:dashboard_org/sso/promote |  |  |
|  | hexpm | POST | /dashboard/orgs/:dashboard_org/sso/unlink |  | lib/hexpm_web/controllers/dashboard/organization_sso_controller.ex::unlink | lib/hexpm_web/router.ex:521 | /orgs/:dashboard_org/sso/unlink |  |  |
|  | hexpm | POST | /dashboard/orgs/:dashboard_org/sso/jit |  | lib/hexpm_web/controllers/dashboard/organization_sso_controller.ex::configure_jit | lib/hexpm_web/router.ex:522 | /orgs/:dashboard_org/sso/jit |  |  |
|  | hexpm | POST | /dashboard/orgs/:dashboard_org/sso/scim |  | lib/hexpm_web/controllers/dashboard/organization_sso_controller.ex::configure_scim | lib/hexpm_web/router.ex:523 | /orgs/:dashboard_org/sso/scim |  |  |
|  | hexpm | POST | /dashboard/orgs/:dashboard_org/sso/scim/generate |  | lib/hexpm_web/controllers/dashboard/organization_sso_controller.ex::generate_scim_token | lib/hexpm_web/router.ex:525 | /orgs/:dashboard_org/sso/scim/generate |  |  |
|  | hexpm | POST | /dashboard/orgs/:dashboard_org/sso/scim/delete |  | lib/hexpm_web/controllers/dashboard/organization_sso_controller.ex::delete_scim_token | lib/hexpm_web/router.ex:529 | /orgs/:dashboard_org/sso/scim/delete |  |  |
|  | hexpm | POST | /dashboard/orgs/:dashboard_org/sso/enforcement |  | lib/hexpm_web/controllers/dashboard/organization_sso_controller.ex::configure_enforcement | lib/hexpm_web/router.ex:531 | /orgs/:dashboard_org/sso/enforcement |  |  |
|  | hexpm | POST | /dashboard/orgs/:dashboard_org/sso/enforcement/member |  | lib/hexpm_web/controllers/dashboard/organization_sso_controller.ex::set_member_enforcement | lib/hexpm_web/router.ex:535 | /orgs/:dashboard_org/sso/enforcement/member |  |  |
|  | hexpm | POST | /dashboard/orgs/:dashboard_org/sso/domains |  | lib/hexpm_web/controllers/dashboard/organization_sso_controller.ex::add_domain | lib/hexpm_web/router.ex:539 | /orgs/:dashboard_org/sso/domains |  |  |
|  | hexpm | POST | /dashboard/orgs/:dashboard_org/sso/domains/verify |  | lib/hexpm_web/controllers/dashboard/organization_sso_controller.ex::verify_domain | lib/hexpm_web/router.ex:540 | /orgs/:dashboard_org/sso/domains/verify |  |  |
|  | hexpm | POST | /dashboard/orgs/:dashboard_org/sso/domains/remove |  | lib/hexpm_web/controllers/dashboard/organization_sso_controller.ex::remove_domain | lib/hexpm_web/router.ex:541 | /orgs/:dashboard_org/sso/domains/remove |  |  |
|  | hexpm | GET | /dashboard/orgs/:dashboard_org/billing |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::billing | lib/hexpm_web/router.ex:543 | /orgs/:dashboard_org/billing |  |  |
|  | hexpm | GET | /dashboard/orgs/:dashboard_org/danger-zone |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::danger_zone | lib/hexpm_web/router.ex:544 | /orgs/:dashboard_org/danger-zone |  |  |
|  | hexpm | POST | /dashboard/orgs/:dashboard_org/leave |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::leave | lib/hexpm_web/router.ex:545 | /orgs/:dashboard_org/leave |  |  |
|  | hexpm | POST | /dashboard/orgs/:dashboard_org/billing-token |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::billing_token | lib/hexpm_web/router.ex:546 | /orgs/:dashboard_org/billing-token |  |  |
|  | hexpm | POST | /dashboard/orgs/:dashboard_org/cancel-billing |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::cancel_billing | lib/hexpm_web/router.ex:547 | /orgs/:dashboard_org/cancel-billing |  |  |
|  | hexpm | POST | /dashboard/orgs/:dashboard_org/resume-billing |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::resume_billing | lib/hexpm_web/router.ex:548 | /orgs/:dashboard_org/resume-billing |  |  |
|  | hexpm | POST | /dashboard/orgs/:dashboard_org/update-billing |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::update_billing | lib/hexpm_web/router.ex:549 | /orgs/:dashboard_org/update-billing |  |  |
|  | hexpm | POST | /dashboard/orgs/:dashboard_org/create-billing |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::create_billing | lib/hexpm_web/router.ex:550 | /orgs/:dashboard_org/create-billing |  |  |
|  | hexpm | POST | /dashboard/orgs/:dashboard_org/add-seats |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::add_seats | lib/hexpm_web/router.ex:551 | /orgs/:dashboard_org/add-seats |  |  |
|  | hexpm | POST | /dashboard/orgs/:dashboard_org/remove-seats |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::remove_seats | lib/hexpm_web/router.ex:552 | /orgs/:dashboard_org/remove-seats |  |  |
|  | hexpm | POST | /dashboard/orgs/:dashboard_org/void-invoice |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::void_invoice | lib/hexpm_web/router.ex:553 | /orgs/:dashboard_org/void-invoice |  |  |
|  | hexpm | POST | /dashboard/orgs/:dashboard_org/change-plan |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::change_plan | lib/hexpm_web/router.ex:554 | /orgs/:dashboard_org/change-plan |  |  |
|  | hexpm | POST | /dashboard/orgs/:dashboard_org/keys |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::create_key | lib/hexpm_web/router.ex:555 | /orgs/:dashboard_org/keys |  |  |
|  | hexpm | DELETE | /dashboard/orgs/:dashboard_org/keys |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::delete_key | lib/hexpm_web/router.ex:556 | /orgs/:dashboard_org/keys |  |  |
|  | hexpm | DELETE | /dashboard/orgs/:dashboard_org/keys/all |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::delete_all_keys | lib/hexpm_web/router.ex:557 | /orgs/:dashboard_org/keys/all |  |  |
|  | hexpm | GET | /dashboard/orgs/:dashboard_org/workload-identities |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::workload_identities | lib/hexpm_web/router.ex:559 | /orgs/:dashboard_org/workload-identities |  |  |
|  | hexpm | POST | /dashboard/orgs/:dashboard_org/workload-identities |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::create_workload_identity | lib/hexpm_web/router.ex:561 | /orgs/:dashboard_org/workload-identities |  |  |
|  | hexpm | GET | /dashboard/orgs/:dashboard_org/workload-identities/:id/edit |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::edit_workload_identity | lib/hexpm_web/router.ex:565 | /orgs/:dashboard_org/workload-identities/:id/edit |  |  |
|  | hexpm | PUT | /dashboard/orgs/:dashboard_org/workload-identities/:id |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::update_workload_identity | lib/hexpm_web/router.ex:569 | /orgs/:dashboard_org/workload-identities/:id |  |  |
|  | hexpm | DELETE | /dashboard/orgs/:dashboard_org/workload-identities/:id |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::delete_workload_identity | lib/hexpm_web/router.ex:573 | /orgs/:dashboard_org/workload-identities/:id |  |  |
|  | hexpm | GET | /dashboard/orgs/:dashboard_org/invoices/:id |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::show_invoice | lib/hexpm_web/router.ex:577 | /orgs/:dashboard_org/invoices/:id |  |  |
|  | hexpm | POST | /dashboard/orgs/:dashboard_org/invoices/:id/pay |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::pay_invoice | lib/hexpm_web/router.ex:578 | /orgs/:dashboard_org/invoices/:id/pay |  |  |
|  | hexpm | POST | /dashboard/orgs/:dashboard_org/profile |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::update_profile | lib/hexpm_web/router.ex:579 | /orgs/:dashboard_org/profile |  |  |
|  | hexpm | GET | /dashboard/orgs/:dashboard_org/policies |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::policies | lib/hexpm_web/router.ex:581 | /orgs/:dashboard_org/policies |  |  |
|  | hexpm | GET | /dashboard/orgs/:dashboard_org/policies/new |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::new_policy | lib/hexpm_web/router.ex:582 | /orgs/:dashboard_org/policies/new |  |  |
|  | hexpm | GET | /dashboard/orgs/:dashboard_org/policies/package-suggestions |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::policy_package_suggestions | lib/hexpm_web/router.ex:584 | /orgs/:dashboard_org/policies/package-suggestions |  |  |
|  | hexpm | GET | /dashboard/orgs/:dashboard_org/policies/version-suggestions |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::policy_version_suggestions | lib/hexpm_web/router.ex:588 | /orgs/:dashboard_org/policies/version-suggestions |  |  |
|  | hexpm | GET | /dashboard/orgs/:dashboard_org/policies/advisory-suggestions |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::policy_advisory_suggestions | lib/hexpm_web/router.ex:592 | /orgs/:dashboard_org/policies/advisory-suggestions |  |  |
|  | hexpm | POST | /dashboard/orgs/:dashboard_org/policies |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::create_policy | lib/hexpm_web/router.ex:596 | /orgs/:dashboard_org/policies |  |  |
|  | hexpm | GET | /dashboard/orgs/:dashboard_org/policies/:name |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::edit_policy | lib/hexpm_web/router.ex:597 | /orgs/:dashboard_org/policies/:name |  |  |
|  | hexpm | POST | /dashboard/orgs/:dashboard_org/policies/:name |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::update_policy | lib/hexpm_web/router.ex:598 | /orgs/:dashboard_org/policies/:name |  |  |
|  | hexpm | DELETE | /dashboard/orgs/:dashboard_org/policies/:name |  | lib/hexpm_web/controllers/dashboard/organization_controller.ex::delete_policy | lib/hexpm_web/router.ex:599 | /orgs/:dashboard_org/policies/:name |  |  |
|  | hexpm | GET | /dashboard/keys |  | lib/hexpm_web/controllers/dashboard/key_controller.ex::index | lib/hexpm_web/router.ex:601 | /keys |  |  |
|  | hexpm | DELETE | /dashboard/keys |  | lib/hexpm_web/controllers/dashboard/key_controller.ex::delete | lib/hexpm_web/router.ex:602 | /keys |  |  |
|  | hexpm | DELETE | /dashboard/keys/all |  | lib/hexpm_web/controllers/dashboard/key_controller.ex::delete_all | lib/hexpm_web/router.ex:603 | /keys/all |  |  |
|  | hexpm | POST | /dashboard/keys |  | lib/hexpm_web/controllers/dashboard/key_controller.ex::create | lib/hexpm_web/router.ex:604 | /keys |  |  |
|  | hexpm | GET | /dashboard/sessions |  | lib/hexpm_web/controllers/dashboard/session_controller.ex::index | lib/hexpm_web/router.ex:606 | /sessions |  |  |
|  | hexpm | DELETE | /dashboard/sessions |  | lib/hexpm_web/controllers/dashboard/session_controller.ex::delete | lib/hexpm_web/router.ex:607 | /sessions |  |  |
|  | hexpm | GET | /dashboard/audit-logs |  | lib/hexpm_web/controllers/dashboard/audit_log_controller.ex::index | lib/hexpm_web/router.ex:609 | /audit-logs |  |  |
|  | hexpm | GET | /dashboard/delete-account |  | lib/hexpm_web/controllers/dashboard/delete_account_controller.ex::show | lib/hexpm_web/router.ex:611 | /delete-account |  |  |
|  | hexpm | POST | /dashboard/delete-account |  | lib/hexpm_web/controllers/dashboard/delete_account_controller.ex::create | lib/hexpm_web/router.ex:612 | /delete-account |  |  |
|  | hexpm | GET | /dashboard/delete-account/confirm |  | lib/hexpm_web/controllers/dashboard/delete_account_controller.ex::confirm | lib/hexpm_web/router.ex:613 | /delete-account/confirm |  |  |
|  | hexpm | POST | /dashboard/delete-account/confirm |  | lib/hexpm_web/controllers/dashboard/delete_account_controller.ex::confirm_delete | lib/hexpm_web/router.ex:614 | /delete-account/confirm |  |  |
|  | hexpm | GET | /dashboard/admin |  | lib/hexpm_web/controllers/dashboard/admin_controller.ex::index | lib/hexpm_web/router.ex:616 | /admin |  |  |
|  | hexpm | GET | /dashboard/admin/audit-log |  | lib/hexpm_web/controllers/dashboard/admin_controller.ex::audit_log | lib/hexpm_web/router.ex:617 | /admin/audit-log |  |  |
|  | hexpm | GET | /dashboard/admin/lookup |  | lib/hexpm_web/controllers/dashboard/admin_controller.ex::lookup | lib/hexpm_web/router.ex:618 | /admin/lookup |  |  |
|  | hexpm | GET | /dashboard/admin/users/:name |  | lib/hexpm_web/controllers/dashboard/admin_controller.ex::user | lib/hexpm_web/router.ex:619 | /admin/users/:name |  |  |
|  | hexpm | GET | /dashboard/admin/packages/:repository/:name |  | lib/hexpm_web/controllers/dashboard/admin_controller.ex::package | lib/hexpm_web/router.ex:620 | /admin/packages/:repository/:name |  |  |
|  | hexpm | GET | /dashboard/admin/organizations/:name |  | lib/hexpm_web/controllers/dashboard/admin_controller.ex::organization | lib/hexpm_web/router.ex:621 | /admin/organizations/:name |  |  |
|  | hexpm | GET | /dashboard/admin/tasks/:task |  | lib/hexpm_web/controllers/dashboard/admin_controller.ex::show | lib/hexpm_web/router.ex:622 | /admin/tasks/:task |  |  |
|  | hexpm | POST | /dashboard/admin/tasks/:task |  | lib/hexpm_web/controllers/dashboard/admin_controller.ex::run | lib/hexpm_web/router.ex:623 | /admin/tasks/:task |  |  |
|  | hexpm | POST | /dashboard/billing-api/*path |  | lib/hexpm_web/controllers/dashboard/billing_proxy_controller.ex::proxy | lib/hexpm_web/router.ex:629 | /billing-api/*path |  |  |
|  | hexpm | GET | /sitemap.xml |  | lib/hexpm_web/controllers/sitemap_controller.ex::main | lib/hexpm_web/router.ex:633 |  |  |  |
|  | hexpm | GET | /docs_sitemap.xml |  | lib/hexpm_web/controllers/sitemap_controller.ex::docs | lib/hexpm_web/router.ex:634 |  |  |  |
|  | hexpm | GET | /hexsearch.xml |  | lib/hexpm_web/controllers/opensearch_controller.ex::opensearch | lib/hexpm_web/router.ex:635 |  |  |  |
|  | hexpm | GET | /installs/hex.ez |  | lib/hexpm_web/controllers/install_controller.ex::archive | lib/hexpm_web/router.ex:636 |  |  |  |
|  | hexpm | GET | /feeds/blog.xml |  | lib/hexpm_web/controllers/feeds_controller.ex::blog | lib/hexpm_web/router.ex:637 |  |  |  |
|  | hexpm | POST | /api/github/secret-scanning |  | lib/hexpm_web/controllers/api/github_secret_scanning_controller.ex::create | lib/hexpm_web/router.ex:646 | /secret-scanning |  |  |
|  | hexpm | POST | /api/publish |  | lib/hexpm_web/controllers/api/release_controller.ex::publish | lib/hexpm_web/router.ex:654 | /publish |  |  |
|  | hexpm | POST | /api/packages/:name/releases |  | lib/hexpm_web/controllers/api/release_controller.ex::create | lib/hexpm_web/router.ex:655 | /packages/:name/releases |  |  |
|  | hexpm | POST | /api/packages/:name/releases/:version/docs |  | lib/hexpm_web/controllers/api/docs_controller.ex::create | lib/hexpm_web/router.ex:656 | /packages/:name/releases/:version/docs |  |  |
|  | hexpm | POST | /api/repos/:repository/publish |  | lib/hexpm_web/controllers/api/release_controller.ex::publish | lib/hexpm_web/router.ex:654 | /publish |  |  |
|  | hexpm | POST | /api/repos/:repository/packages/:name/releases |  | lib/hexpm_web/controllers/api/release_controller.ex::create | lib/hexpm_web/router.ex:655 | /packages/:name/releases |  |  |
|  | hexpm | POST | /api/repos/:repository/packages/:name/releases/:version/docs |  | lib/hexpm_web/controllers/api/docs_controller.ex::create | lib/hexpm_web/router.ex:656 | /packages/:name/releases/:version/docs |  |  |
|  | hexpm | GET | /api |  | lib/hexpm_web/controllers/api/index_controller.ex::index | lib/hexpm_web/router.ex:664 | "/" |  |  |
|  | hexpm | GET | /api/users/me |  | lib/hexpm_web/controllers/api/user_controller.ex::me | lib/hexpm_web/router.ex:666 | /users/me |  |  |
|  | hexpm | GET | /api/users/me/audit-logs |  | lib/hexpm_web/controllers/api/user_controller.ex::audit_logs | lib/hexpm_web/router.ex:667 | /users/me/audit-logs |  |  |
|  | hexpm | GET | /api/users/:name |  | lib/hexpm_web/controllers/api/user_controller.ex::show | lib/hexpm_web/router.ex:668 | /users/:name |  |  |
|  | hexpm | GET | /api/users/:name/test |  | lib/hexpm_web/controllers/api/user_controller.ex::test | lib/hexpm_web/router.ex:670 | /users/:name/test |  |  |
|  | hexpm | GET | /api/orgs |  | lib/hexpm_web/controllers/api/organization_controller.ex::index | lib/hexpm_web/router.ex:672 | /orgs |  |  |
|  | hexpm | GET | /api/orgs/:organization |  | lib/hexpm_web/controllers/api/organization_controller.ex::show | lib/hexpm_web/router.ex:673 | /orgs/:organization |  |  |
|  | hexpm | POST | /api/orgs/:organization |  | lib/hexpm_web/controllers/api/organization_controller.ex::update | lib/hexpm_web/router.ex:674 | /orgs/:organization |  |  |
|  | hexpm | GET | /api/orgs/:organization/audit-logs |  | lib/hexpm_web/controllers/api/organization_controller.ex::audit_logs | lib/hexpm_web/router.ex:675 | /orgs/:organization/audit-logs |  |  |
|  | hexpm | GET | /api/orgs/:organization/members |  | lib/hexpm_web/controllers/api/organization_user_controller.ex::index | lib/hexpm_web/router.ex:677 | /orgs/:organization/members |  |  |
|  | hexpm | POST | /api/orgs/:organization/members |  | lib/hexpm_web/controllers/api/organization_user_controller.ex::create | lib/hexpm_web/router.ex:678 | /orgs/:organization/members |  |  |
|  | hexpm | GET | /api/orgs/:organization/members/:name |  | lib/hexpm_web/controllers/api/organization_user_controller.ex::show | lib/hexpm_web/router.ex:679 | /orgs/:organization/members/:name |  |  |
|  | hexpm | POST | /api/orgs/:organization/members/:name |  | lib/hexpm_web/controllers/api/organization_user_controller.ex::update | lib/hexpm_web/router.ex:680 | /orgs/:organization/members/:name |  |  |
|  | hexpm | DELETE | /api/orgs/:organization/members/:name |  | lib/hexpm_web/controllers/api/organization_user_controller.ex::delete | lib/hexpm_web/router.ex:681 | /orgs/:organization/members/:name |  |  |
|  | hexpm | GET | /api/repos |  | lib/hexpm_web/controllers/api/repository_controller.ex::index | lib/hexpm_web/router.ex:683 | /repos |  |  |
|  | hexpm | GET | /api/repos/:repository |  | lib/hexpm_web/controllers/api/repository_controller.ex::show | lib/hexpm_web/router.ex:684 | /repos/:repository |  |  |
|  | hexpm | GET | /api/packages |  | lib/hexpm_web/controllers/api/package_controller.ex::index | lib/hexpm_web/router.ex:688 | /packages |  |  |
|  | hexpm | GET | /api/packages/:name |  | lib/hexpm_web/controllers/api/package_controller.ex::show | lib/hexpm_web/router.ex:689 | /packages/:name |  |  |
|  | hexpm | GET | /api/packages/:name/audit-logs |  | lib/hexpm_web/controllers/api/package_controller.ex::audit_logs | lib/hexpm_web/router.ex:690 | /packages/:name/audit-logs |  |  |
|  | hexpm | GET | /api/packages/:name/releases/:version |  | lib/hexpm_web/controllers/api/release_controller.ex::show | lib/hexpm_web/router.ex:692 | /packages/:name/releases/:version |  |  |
|  | hexpm | DELETE | /api/packages/:name/releases/:version |  | lib/hexpm_web/controllers/api/release_controller.ex::delete | lib/hexpm_web/router.ex:693 | /packages/:name/releases/:version |  |  |
|  | hexpm | GET | /api/packages/:name/releases/:version/staged |  | lib/hexpm_web/controllers/api/staged_release_controller.ex::show | lib/hexpm_web/router.ex:695 | /packages/:name/releases/:version/staged |  |  |
|  | hexpm | GET | /api/packages/:name/releases/:version/docs/staged |  | lib/hexpm_web/controllers/api/staged_release_controller.ex::show | lib/hexpm_web/router.ex:698 | /packages/:name/releases/:version/docs/staged |  |  |
|  | hexpm | POST | /api/packages/:name/retire |  | lib/hexpm_web/controllers/api/retirement_controller.ex::create_all | lib/hexpm_web/router.ex:701 | /packages/:name/retire |  |  |
|  | hexpm | POST | /api/packages/:name/releases/:version/retire |  | lib/hexpm_web/controllers/api/retirement_controller.ex::create | lib/hexpm_web/router.ex:702 | /packages/:name/releases/:version/retire |  |  |
|  | hexpm | DELETE | /api/packages/:name/releases/:version/retire |  | lib/hexpm_web/controllers/api/retirement_controller.ex::delete | lib/hexpm_web/router.ex:703 | /packages/:name/releases/:version/retire |  |  |
|  | hexpm | GET | /api/packages/:name/releases/:version/docs |  | lib/hexpm_web/controllers/api/docs_controller.ex::show | lib/hexpm_web/router.ex:705 | /packages/:name/releases/:version/docs |  |  |
|  | hexpm | DELETE | /api/packages/:name/releases/:version/docs |  | lib/hexpm_web/controllers/api/docs_controller.ex::delete | lib/hexpm_web/router.ex:706 | /packages/:name/releases/:version/docs |  |  |
|  | hexpm | GET | /api/packages/:name/owners |  | lib/hexpm_web/controllers/api/owner_controller.ex::index | lib/hexpm_web/router.ex:708 | /packages/:name/owners |  |  |
|  | hexpm | GET | /api/packages/:name/owners/:username |  | lib/hexpm_web/controllers/api/owner_controller.ex::show | lib/hexpm_web/router.ex:709 | /packages/:name/owners/:username |  |  |
|  | hexpm | PUT | /api/packages/:name/owners/:username |  | lib/hexpm_web/controllers/api/owner_controller.ex::create | lib/hexpm_web/router.ex:710 | /packages/:name/owners/:username |  |  |
|  | hexpm | DELETE | /api/packages/:name/owners/:username |  | lib/hexpm_web/controllers/api/owner_controller.ex::delete | lib/hexpm_web/router.ex:711 | /packages/:name/owners/:username |  |  |
|  | hexpm | GET | /api/repos/:repository/packages |  | lib/hexpm_web/controllers/api/package_controller.ex::index | lib/hexpm_web/router.ex:688 | /packages |  |  |
|  | hexpm | GET | /api/repos/:repository/packages/:name |  | lib/hexpm_web/controllers/api/package_controller.ex::show | lib/hexpm_web/router.ex:689 | /packages/:name |  |  |
|  | hexpm | GET | /api/repos/:repository/packages/:name/audit-logs |  | lib/hexpm_web/controllers/api/package_controller.ex::audit_logs | lib/hexpm_web/router.ex:690 | /packages/:name/audit-logs |  |  |
|  | hexpm | GET | /api/repos/:repository/packages/:name/releases/:version |  | lib/hexpm_web/controllers/api/release_controller.ex::show | lib/hexpm_web/router.ex:692 | /packages/:name/releases/:version |  |  |
|  | hexpm | DELETE | /api/repos/:repository/packages/:name/releases/:version |  | lib/hexpm_web/controllers/api/release_controller.ex::delete | lib/hexpm_web/router.ex:693 | /packages/:name/releases/:version |  |  |
|  | hexpm | GET | /api/repos/:repository/packages/:name/releases/:version/staged |  | lib/hexpm_web/controllers/api/staged_release_controller.ex::show | lib/hexpm_web/router.ex:695 | /packages/:name/releases/:version/staged |  |  |
|  | hexpm | GET | /api/repos/:repository/packages/:name/releases/:version/docs/staged |  | lib/hexpm_web/controllers/api/staged_release_controller.ex::show | lib/hexpm_web/router.ex:698 | /packages/:name/releases/:version/docs/staged |  |  |
|  | hexpm | POST | /api/repos/:repository/packages/:name/retire |  | lib/hexpm_web/controllers/api/retirement_controller.ex::create_all | lib/hexpm_web/router.ex:701 | /packages/:name/retire |  |  |
|  | hexpm | POST | /api/repos/:repository/packages/:name/releases/:version/retire |  | lib/hexpm_web/controllers/api/retirement_controller.ex::create | lib/hexpm_web/router.ex:702 | /packages/:name/releases/:version/retire |  |  |
|  | hexpm | DELETE | /api/repos/:repository/packages/:name/releases/:version/retire |  | lib/hexpm_web/controllers/api/retirement_controller.ex::delete | lib/hexpm_web/router.ex:703 | /packages/:name/releases/:version/retire |  |  |
|  | hexpm | GET | /api/repos/:repository/packages/:name/releases/:version/docs |  | lib/hexpm_web/controllers/api/docs_controller.ex::show | lib/hexpm_web/router.ex:705 | /packages/:name/releases/:version/docs |  |  |
|  | hexpm | DELETE | /api/repos/:repository/packages/:name/releases/:version/docs |  | lib/hexpm_web/controllers/api/docs_controller.ex::delete | lib/hexpm_web/router.ex:706 | /packages/:name/releases/:version/docs |  |  |
|  | hexpm | GET | /api/repos/:repository/packages/:name/owners |  | lib/hexpm_web/controllers/api/owner_controller.ex::index | lib/hexpm_web/router.ex:708 | /packages/:name/owners |  |  |
|  | hexpm | GET | /api/repos/:repository/packages/:name/owners/:username |  | lib/hexpm_web/controllers/api/owner_controller.ex::show | lib/hexpm_web/router.ex:709 | /packages/:name/owners/:username |  |  |
|  | hexpm | PUT | /api/repos/:repository/packages/:name/owners/:username |  | lib/hexpm_web/controllers/api/owner_controller.ex::create | lib/hexpm_web/router.ex:710 | /packages/:name/owners/:username |  |  |
|  | hexpm | DELETE | /api/repos/:repository/packages/:name/owners/:username |  | lib/hexpm_web/controllers/api/owner_controller.ex::delete | lib/hexpm_web/router.ex:711 | /packages/:name/owners/:username |  |  |
|  | hexpm | GET | /api/keys |  | lib/hexpm_web/controllers/api/key_controller.ex::index | lib/hexpm_web/router.ex:717 | /keys |  |  |
|  | hexpm | GET | /api/keys/:name |  | lib/hexpm_web/controllers/api/key_controller.ex::show | lib/hexpm_web/router.ex:718 | /keys/:name |  |  |
|  | hexpm | POST | /api/keys |  | lib/hexpm_web/controllers/api/key_controller.ex::create | lib/hexpm_web/router.ex:719 | /keys |  |  |
|  | hexpm | DELETE | /api/keys |  | lib/hexpm_web/controllers/api/key_controller.ex::delete_all | lib/hexpm_web/router.ex:720 | /keys |  |  |
|  | hexpm | DELETE | /api/keys/:name |  | lib/hexpm_web/controllers/api/key_controller.ex::delete | lib/hexpm_web/router.ex:721 | /keys/:name |  |  |
|  | hexpm | GET | /api/orgs/:organization/keys |  | lib/hexpm_web/controllers/api/key_controller.ex::index | lib/hexpm_web/router.ex:717 | /keys |  |  |
|  | hexpm | GET | /api/orgs/:organization/keys/:name |  | lib/hexpm_web/controllers/api/key_controller.ex::show | lib/hexpm_web/router.ex:718 | /keys/:name |  |  |
|  | hexpm | POST | /api/orgs/:organization/keys |  | lib/hexpm_web/controllers/api/key_controller.ex::create | lib/hexpm_web/router.ex:719 | /keys |  |  |
|  | hexpm | DELETE | /api/orgs/:organization/keys |  | lib/hexpm_web/controllers/api/key_controller.ex::delete_all | lib/hexpm_web/router.ex:720 | /keys |  |  |
|  | hexpm | DELETE | /api/orgs/:organization/keys/:name |  | lib/hexpm_web/controllers/api/key_controller.ex::delete | lib/hexpm_web/router.ex:721 | /keys/:name |  |  |
|  | hexpm | POST | /api/short_url |  | lib/hexpm_web/controllers/api/short_url_controller.ex::create | lib/hexpm_web/router.ex:725 | /short_url |  |  |
|  | hexpm | GET | /api/auth |  | lib/hexpm_web/controllers/api/auth_controller.ex::show | lib/hexpm_web/router.ex:726 | /auth |  |  |
|  | hexpm | POST | /api/oauth/organization_authorization |  | lib/hexpm_web/controllers/api/sso_authorization_controller.ex::create | lib/hexpm_web/router.ex:728 | /oauth/organization_authorization |  |  |
|  | hexpm | POST | /api/oauth/token |  | lib/hexpm_web/controllers/api/oauth_controller.ex::token | lib/hexpm_web/router.ex:734 | /oauth/token |  |  |
|  | hexpm | POST | /api/oauth/device_authorization |  | lib/hexpm_web/controllers/api/oauth_controller.ex::device_authorization | lib/hexpm_web/router.ex:735 | /oauth/device_authorization |  |  |
|  | hexpm | POST | /api/oauth/revoke |  | lib/hexpm_web/controllers/api/oauth_controller.ex::revoke | lib/hexpm_web/router.ex:736 | /oauth/revoke |  |  |
|  | hexpm | POST | /api/oauth/revoke_by_hash |  | lib/hexpm_web/controllers/api/oauth_controller.ex::revoke_by_hash | lib/hexpm_web/router.ex:737 | /oauth/revoke_by_hash |  |  |
|  | hexpm | GET | /api/oidc/audience |  | lib/hexpm_web/controllers/api/oidc_controller.ex::audience | lib/hexpm_web/router.ex:739 | /oidc/audience |  |  |
|  | hexpm | GET | /api/users/:name/contact |  | lib/hexpm_web/controllers/api/user_contact_controller.ex::show | lib/hexpm_web/router.ex:745 | /users/:name/contact |  |  |
|  | hexpm | GET | /scim/v2/ServiceProviderConfig |  | lib/hexpm_web/controllers/scim/discovery_controller.ex::service_provider_config | lib/hexpm_web/router.ex:751 | /ServiceProviderConfig |  |  |
|  | hexpm | GET | /scim/v2/ResourceTypes |  | lib/hexpm_web/controllers/scim/discovery_controller.ex::resource_types | lib/hexpm_web/router.ex:752 | /ResourceTypes |  |  |
|  | hexpm | GET | /scim/v2/Schemas |  | lib/hexpm_web/controllers/scim/discovery_controller.ex::schemas | lib/hexpm_web/router.ex:753 | /Schemas |  |  |
|  | hexpm | GET | /scim/v2/Users |  | lib/hexpm_web/controllers/scim/user_controller.ex::index | lib/hexpm_web/router.ex:754 | /Users |  |  |
|  | hexpm | POST | /scim/v2/Users |  | lib/hexpm_web/controllers/scim/user_controller.ex::create | lib/hexpm_web/router.ex:755 | /Users |  |  |
|  | hexpm | GET | /scim/v2/Users/:id |  | lib/hexpm_web/controllers/scim/user_controller.ex::show | lib/hexpm_web/router.ex:756 | /Users/:id |  |  |
|  | hexpm | PUT | /scim/v2/Users/:id |  | lib/hexpm_web/controllers/scim/user_controller.ex::update | lib/hexpm_web/router.ex:757 | /Users/:id |  |  |
|  | hexpm | PATCH | /scim/v2/Users/:id |  | lib/hexpm_web/controllers/scim/user_controller.ex::patch | lib/hexpm_web/router.ex:758 | /Users/:id |  |  |
|  | hexpm | DELETE | /scim/v2/Users/:id |  | lib/hexpm_web/controllers/scim/user_controller.ex::delete | lib/hexpm_web/router.ex:759 | /Users/:id |  |  |
|  | hexpm | * | /scim/v2/*path |  | lib/hexpm_web/controllers/scim/discovery_controller.ex::not_found | lib/hexpm_web/router.ex:760 | /*path |  |  |
|  | hexpm | GET | /repo/names |  | lib/hexpm_web/controllers/test_controller.ex::names | lib/hexpm_web/router.ex:765 | /names | dev, test, hex |  |
|  | hexpm | GET | /repo/versions |  | lib/hexpm_web/controllers/test_controller.ex::versions | lib/hexpm_web/router.ex:766 | /versions | dev, test, hex |  |
|  | hexpm | GET | /repo/installs/hex-1.x.csv |  | lib/hexpm_web/controllers/test_controller.ex::installs_csv | lib/hexpm_web/router.ex:767 | /installs/hex-1.x.csv | dev, test, hex |  |
|  | hexpm | GET | /repo/packages/:package |  | lib/hexpm_web/controllers/test_controller.ex::package | lib/hexpm_web/router.ex:771 | /packages/:package | dev, test, hex |  |
|  | hexpm | GET | /repo/tarballs/:ball |  | lib/hexpm_web/controllers/test_controller.ex::tarball | lib/hexpm_web/router.ex:772 | /tarballs/:ball | dev, test, hex |  |
|  | hexpm | GET | /repo/repos/:repository/packages/:package |  | lib/hexpm_web/controllers/test_controller.ex::package | lib/hexpm_web/router.ex:771 | /packages/:package | dev, test, hex |  |
|  | hexpm | GET | /repo/repos/:repository/tarballs/:ball |  | lib/hexpm_web/controllers/test_controller.ex::tarball | lib/hexpm_web/router.ex:772 | /tarballs/:ball | dev, test, hex |  |
|  | hexpm | GET | /repo/repos/:repository/policies/:name |  | lib/hexpm_web/controllers/test_controller.ex::policy | lib/hexpm_web/router.ex:776 | /repos/:repository/policies/:name | dev, test, hex |  |
|  | hexpm | POST | /api/user |  | lib/hexpm_web/controllers/test_controller.ex::user | lib/hexpm_web/router.ex:782 | /user | dev, test, hex |  |
|  | hexpm | POST | /api/key |  | lib/hexpm_web/controllers/test_controller.ex::key | lib/hexpm_web/router.ex:783 | /key | dev, test, hex |  |
|  | hexpm | POST | /api/repo |  | lib/hexpm_web/controllers/test_controller.ex::repo | lib/hexpm_web/router.ex:784 | /repo | dev, test, hex |  |
|  | hexpm | POST | /api/oauth_client |  | lib/hexpm_web/controllers/test_controller.ex::oauth_client | lib/hexpm_web/router.ex:785 | /oauth_client | dev, test, hex |  |
|  | hexpm | POST | /api/oauth_token |  | lib/hexpm_web/controllers/test_controller.ex::oauth_token | lib/hexpm_web/router.ex:786 | /oauth_token | dev, test, hex |  |
|  | hexpm | POST | /api/organization_tfa |  | lib/hexpm_web/controllers/test_controller.ex::organization_tfa | lib/hexpm_web/router.ex:789 | /organization_tfa | hex |  |
|  | hexpm | POST | /api/oauth_device_authorize |  | lib/hexpm_web/controllers/test_controller.ex::oauth_device_authorize | lib/hexpm_web/router.ex:792 | /oauth_device_authorize | dev, test, hex |  |
|  | hexpm | GET | /api/oauth_device_pending |  | lib/hexpm_web/controllers/test_controller.ex::oauth_device_pending | lib/hexpm_web/router.ex:793 | /oauth_device_pending | dev, test, hex |  |
|  | hexpm | GET | /_test/raise |  | lib/hexpm_web/controllers/test_controller.ex::raise_error | lib/hexpm_web/router.ex:801 | /raise | test |  |
|  | hexpm | GET | /_test/exit |  | lib/hexpm_web/controllers/test_controller.ex::exit_process | lib/hexpm_web/router.ex:802 | /exit | test |  |
|  | hexpm | GET | /_test/throw |  | lib/hexpm_web/controllers/test_controller.ex::throw_value | lib/hexpm_web/router.ex:803 | /throw | test |  |
| forward to Plug.Swoosh.MailboxPreview | hexpm | * | /dev/mailbox |  |  | lib/hexpm_web/router.ex:159 |  | dev |  |
| live dashboard | hexpm | GET | /db |  |  | lib/hexpm_web/router.ex:809 |  |  |  |
| plug of the endpoint | hexpm | GET | /status |  | lib/hexpm_web/plugs/status.ex::call | lib/hexpm_web/plugs/status.ex:7 | ["status"] |  |  |
| LiveView socket | hexpm | WS | /live |  |  | lib/hexpm_web/endpoint.ex:33 |  |  |  |
| PromEx plug on its own listener, only where metrics_port is set | hexpm | GET | /metrics |  | lib/hexpm/application.ex::metrics_server_spec | lib/hexpm/application.ex:237 | PromEx.Plug |  | the path is the default of PromEx.Plug; no file of the project writes it |

### page

| module | template | rendered_by | route | title | also |
| --- | --- | --- | --- | --- | --- |
| hexpm | lib/hexpm_web/templates/page/index.html.heex | lib/hexpm_web/controllers/page_controller.ex::index | / |  |  |
| hexpm | lib/hexpm_web/templates/page/about.html.heex | lib/hexpm_web/controllers/page_controller.ex::about | /about | About Hex |  |
| hexpm | lib/hexpm_web/templates/page/pricing.html.heex | lib/hexpm_web/controllers/page_controller.ex::pricing | /pricing | Pricing |  |
| hexpm | lib/hexpm_web/templates/page/sponsors.html.heex | lib/hexpm_web/controllers/page_controller.ex::sponsors | /sponsors | Sponsors |  |
| hexpm | lib/hexpm_web/templates/login/show.html.heex | lib/hexpm_web/controllers/login_controller.ex::show | /login | Log In |  |
| hexpm | lib/hexpm_web/templates/tfa_auth/show.html.heex | lib/hexpm_web/controllers/tfa_auth_controller.ex::show | /tfa | Two-factor authentication |  |
| hexpm | lib/hexpm_web/templates/tfa_recovery/show.html.heex | lib/hexpm_web/controllers/tfa_recovery_controller.ex::show | /tfa/recovery |  |  |
| hexpm | lib/hexpm_web/templates/auth/complete_signup.html.heex | lib/hexpm_web/controllers/auth_controller.ex::show_username_form | /auth/complete-signup |  |  |
| hexpm | lib/hexpm_web/templates/signup/show.html.heex | lib/hexpm_web/controllers/signup_controller.ex::show | /signup | Create Account |  |
| hexpm | lib/hexpm_web/templates/email_verification/show.html.heex | lib/hexpm_web/controllers/email_verification_controller.ex::show | /email/verification |  |  |
| hexpm | lib/hexpm_web/templates/password_reset/show.html.heex | lib/hexpm_web/controllers/password_reset_controller.ex::show | /password/reset | Reset your password |  |
| hexpm | lib/hexpm_web/templates/password_reset/create.html.heex | lib/hexpm_web/controllers/password_reset_controller.ex::create | /password/reset | Check your email |  |
| hexpm | lib/hexpm_web/templates/password/show.html.heex | lib/hexpm_web/controllers/password_controller.ex::show | /password/new |  |  |
| hexpm | lib/hexpm_web/templates/sudo/show.html.heex | lib/hexpm_web/controllers/sudo_controller.ex::show | /sudo | Verify your identity |  |
| hexpm | lib/hexpm_web/templates/sudo/recovery.html.heex | lib/hexpm_web/controllers/sudo_controller.ex::show_recovery | /sudo/recovery | Enter a recovery code |  |
| hexpm | lib/hexpm_web/templates/sso/link.html.heex | lib/hexpm_web/controllers/sso_controller.ex::link | /sso/link |  |  |
| hexpm | lib/hexpm_web/templates/sso/authorize.html.heex | lib/hexpm_web/controllers/sso_controller.ex::authorize | /organizations/authorize |  |  |
| hexpm | lib/hexpm_web/templates/o_auth/authorize.html.eex | lib/hexpm_web/controllers/oauth_controller.ex::authorize | /oauth/authorize |  |  |
| hexpm | lib/hexpm_web/templates/device/show.html.heex | lib/hexpm_web/controllers/device_controller.ex::show | /oauth/device | Device Authorization |  |
| hexpm | lib/hexpm_web/templates/device/authorize.html.heex | lib/hexpm_web/controllers/device_controller.ex::authorize_show | /oauth/device/authorize | Device Authorization |  |
| hexpm | lib/hexpm_web/templates/organization_invitation/show.html.heex | lib/hexpm_web/controllers/organization_invitation_controller.ex::show | /invites |  |  |
| hexpm | lib/hexpm_web/templates/organization_recovery/show.html.heex | lib/hexpm_web/controllers/organization_recovery_controller.ex::show | /organization-recovery |  |  |
| hexpm | lib/hexpm_web/templates/staged_release/index.html.heex | lib/hexpm_web/controllers/staged_release_controller.ex::index | /dashboard/staged-releases | Staged releases |  |
| hexpm | lib/hexpm_web/templates/staged_release/show.html.heex | lib/hexpm_web/controllers/staged_release_controller.ex::show | /dashboard/staged-releases/:repository/:name/:version |  |  |
| hexpm | lib/hexpm_web/templates/staged_publishing/show.html.heex | lib/hexpm_web/controllers/staged_publishing_controller.ex::show | /dashboard/orgs/:dashboard_org/staged-publishing |  |  |
| hexpm | lib/hexpm_web/templates/user/show.html.heex | lib/hexpm_web/controllers/user_controller.ex::show | /users/:username |  |  |
| hexpm | lib/hexpm_web/templates/user/stats.html.heex | lib/hexpm_web/controllers/user_controller.ex::stats | /users/:username/stats |  |  |
| hexpm | lib/hexpm_web/templates/user/members.html.heex | lib/hexpm_web/controllers/user_controller.ex::members | /orgs/:username/members |  |  |
| hexpm | lib/hexpm_web/templates/docs/index.html.eex | lib/hexpm_web/controllers/docs_controller.ex::index | /docs |  | 17 Markdown pages of the same folder in templates/docs/layout.html.heex |
| hexpm | lib/hexpm_web/templates/policy/tos.html.md | lib/hexpm_web/controllers/policy_controller.ex::tos | /policies/termsofservice |  | 8 Markdown pages of the same folder |
| hexpm | lib/hexpm_web/templates/blog/index.html.eex | lib/hexpm_web/controllers/blog_controller.ex::index | /blog |  | 27 Markdown posts of the same folder under /blog/:slug |
| hexpm | lib/hexpm_web/live/package_live/index.ex | lib/hexpm_web/live/package_live/index.ex::render | /packages |  |  |
| hexpm | lib/hexpm_web/live/package_report_live.html.heex | lib/hexpm_web/live/package_report_live.ex::mount | /packages/:name/report |  |  |
| hexpm | lib/hexpm_web/live/diff_live.html.heex | lib/hexpm_web/live/diff_live.ex::mount | /diff/:package/:versions |  |  |
| hexpm | lib/hexpm_web/live/preview_live.html.heex | lib/hexpm_web/live/preview_live.ex::mount | /packages/:package/:version/files |  |  |
| hexpm | lib/hexpm_web/templates/diff/index.html.heex | lib/hexpm_web/controllers/diff_controller.ex::index | /diffs |  |  |
| hexpm | lib/hexpm_web/templates/readme/show.html.heex | lib/hexpm_web/controllers/readme_controller.ex::show | /:name/:version on the readme. host |  |  |
| hexpm | lib/hexpm_web/templates/package/show.html.heex | lib/hexpm_web/controllers/package_controller.ex::show | /packages/:name |  |  |
| hexpm | lib/hexpm_web/templates/package/dependencies.html.heex | lib/hexpm_web/controllers/package_controller.ex::dependencies | /packages/:name/dependencies |  |  |
| hexpm | lib/hexpm_web/templates/package/dependents.html.heex | lib/hexpm_web/controllers/package_controller.ex::dependents | /packages/:name/dependents |  |  |
| hexpm | lib/hexpm_web/templates/package/versions.html.heex | lib/hexpm_web/controllers/package_controller.ex::versions | /packages/:name/versions |  |  |
| hexpm | lib/hexpm_web/templates/package/advisories.html.heex | lib/hexpm_web/controllers/package_controller.ex::advisories | /packages/:name/advisories |  |  |
| hexpm | lib/hexpm_web/templates/package/audit_logs.html.heex | lib/hexpm_web/controllers/package_controller.ex::audit_logs | /packages/:name/audit-logs |  |  |
| hexpm | lib/hexpm_web/templates/package_owner/index.html.heex | lib/hexpm_web/controllers/package_owner_controller.ex::index | /packages/:name/owners |  |  |
| hexpm | lib/hexpm_web/templates/package_staged_publishing/show.html.heex | lib/hexpm_web/controllers/package_staged_publishing_controller.ex::show | /packages/:name/staged-publishing |  |  |
| hexpm | lib/hexpm_web/templates/package_workload_identity/index.html.heex | lib/hexpm_web/controllers/package_workload_identity_controller.ex::index | /packages/:name/workload-identities |  |  |
| hexpm | lib/hexpm_web/templates/release_retirement/show.html.heex | lib/hexpm_web/controllers/release_retirement_controller.ex::show | /packages/:name/:version/retire |  |  |
| hexpm | lib/hexpm_web/templates/release_retirement/show_all.html.heex | lib/hexpm_web/controllers/release_retirement_controller.ex::show_all | /packages/:name/versions/retire |  |  |
| hexpm | lib/hexpm_web/templates/dashboard/profile/index.html.heex | lib/hexpm_web/controllers/dashboard/profile_controller.ex::index | /dashboard/profile | Dashboard - Public profile |  |
| hexpm | lib/hexpm_web/templates/dashboard/security/index.html.heex | lib/hexpm_web/controllers/dashboard/security_controller.ex::index | /dashboard/security | Dashboard - Security |  |
| hexpm | lib/hexpm_web/templates/dashboard/security/recovery_codes.html.heex | lib/hexpm_web/controllers/dashboard/security_controller.ex::recovery_codes | /dashboard/security/recovery-codes | Dashboard - Recovery codes |  |
| hexpm | lib/hexpm_web/templates/dashboard/invitation/index.html.heex | lib/hexpm_web/controllers/dashboard/invitation_controller.ex::index | /dashboard/invitations | Dashboard - Invitations |  |
| hexpm | lib/hexpm_web/templates/dashboard/email/index.html.heex | lib/hexpm_web/controllers/dashboard/email_controller.ex::index | /dashboard/email | Dashboard - Email |  |
| hexpm | lib/hexpm_web/templates/dashboard/organization/new.html.heex | lib/hexpm_web/controllers/dashboard/organization_controller.ex::new | /dashboard/orgs | Dashboard - Organization sign up |  |
| hexpm | lib/hexpm_web/templates/dashboard/organization/index.html.heex | lib/hexpm_web/controllers/dashboard/organization_controller.ex::show | /dashboard/orgs/:dashboard_org | Dashboard - Organization | every tab of the organization: members, keys, packages, audit logs, sso, billing, policies, workload identities, danger zone |
| hexpm | lib/hexpm_web/templates/dashboard/key/index.html.heex | lib/hexpm_web/controllers/dashboard/key_controller.ex::index | /dashboard/keys | Dashboard - User keys |  |
| hexpm | lib/hexpm_web/templates/dashboard/session/index.html.heex | lib/hexpm_web/controllers/dashboard/session_controller.ex::index | /dashboard/sessions | Dashboard - Sessions |  |
| hexpm | lib/hexpm_web/templates/dashboard/audit_log/index.html.heex | lib/hexpm_web/controllers/dashboard/audit_log_controller.ex::index | /dashboard/audit-logs | Dashboard - Recent activities |  |
| hexpm | lib/hexpm_web/templates/dashboard/delete_account/show.html.heex | lib/hexpm_web/controllers/dashboard/delete_account_controller.ex::show | /dashboard/delete-account | Delete account |  |
| hexpm | lib/hexpm_web/templates/dashboard/delete_account/confirm.html.heex | lib/hexpm_web/controllers/dashboard/delete_account_controller.ex::confirm | /dashboard/delete-account/confirm | Confirm account deletion |  |
| hexpm | lib/hexpm_web/templates/dashboard/admin/index.html.heex | lib/hexpm_web/controllers/dashboard/admin_controller.ex::index | /dashboard/admin | Admin |  |
| hexpm | lib/hexpm_web/templates/dashboard/admin/show.html.heex | lib/hexpm_web/controllers/dashboard/admin_controller.ex::show | /dashboard/admin/tasks/:task |  |  |
| hexpm | lib/hexpm_web/templates/dashboard/admin/confirm.html.heex | lib/hexpm_web/controllers/dashboard/admin_controller.ex::run | /dashboard/admin/tasks/:task |  |  |
| hexpm | lib/hexpm_web/templates/dashboard/admin/lookup.html.heex | lib/hexpm_web/controllers/dashboard/admin_controller.ex::lookup | /dashboard/admin/users/:name |  |  |
| hexpm | lib/hexpm_web/templates/dashboard/admin/audit_log.html.heex | lib/hexpm_web/controllers/dashboard/admin_controller.ex::audit_log | /dashboard/admin/audit-log | Admin audit log |  |

### action

| label | in | at | does | handler |
| --- | --- | --- | --- | --- |
| load-gap | lib/hexpm_web/live/diff_live.ex | lib/hexpm_web/live/diff_live.ex:79 | shows the hidden lines of a diff | lib/hexpm_web/live/diff_live.ex::handle_event |
| filter_files | lib/hexpm_web/live/diff_live.ex | lib/hexpm_web/live/diff_live.ex:93 | filters the files of a diff | lib/hexpm_web/live/diff_live.ex::handle_event |
| select-file | lib/hexpm_web/live/diff_live.ex | lib/hexpm_web/live/diff_live.ex:104 | goes to a file of a diff | lib/hexpm_web/live/diff_live.ex::handle_event |
| load-piece | lib/hexpm_web/live/diff_live.ex | lib/hexpm_web/live/diff_live.ex:120 | loads one file of a diff | lib/hexpm_web/live/diff_live.ex::handle_event |
| view-diff | lib/hexpm_web/live/diff_live.ex | lib/hexpm_web/live/diff_live.ex:138 | goes to GET /diff/:package/:versions | lib/hexpm_web/live/diff_live.ex::handle_event |
| retry | lib/hexpm_web/live/diff_live.ex | lib/hexpm_web/live/diff_live.ex:162 | queues the diff again | lib/hexpm_web/live/diff_live.ex::handle_event |
| filter_change | lib/hexpm_web/live/package_live/index.ex | lib/hexpm_web/live/package_live/index.ex:327 | changes the filters of the package list | lib/hexpm_web/live/package_live/index.ex::handle_event |
| remove_filter | lib/hexpm_web/live/package_live/index.ex | lib/hexpm_web/live/package_live/index.ex:353 | removes a filter | lib/hexpm_web/live/package_live/index.ex::handle_event |
| sort_change | lib/hexpm_web/live/package_live/index.ex | lib/hexpm_web/live/package_live/index.ex:371 | changes the order | lib/hexpm_web/live/package_live/index.ex::handle_event |
| search_submit | lib/hexpm_web/live/package_live/index.ex | lib/hexpm_web/live/package_live/index.ex:386 | searches | lib/hexpm_web/live/package_live/index.ex::handle_event |
| clear_filters | lib/hexpm_web/live/package_live/index.ex | lib/hexpm_web/live/package_live/index.ex:397 | clears the filters | lib/hexpm_web/live/package_live/index.ex::handle_event |
| lookup, confirm_transfer, back | lib/hexpm_web/live/package_owner_live/add_owner.ex | lib/hexpm_web/live/package_owner_live/add_owner.ex:33 | looks up the new owner and confirms a transfer | lib/hexpm_web/live/package_owner_live/add_owner.ex::handle_event |
| validate | lib/hexpm_web/live/package_report_live.ex | lib/hexpm_web/live/package_report_live.ex:53 | validates the report | lib/hexpm_web/live/package_report_live.ex::handle_event |
| submit | lib/hexpm_web/live/package_report_live.ex | lib/hexpm_web/live/package_report_live.ex:72 | sends the report | lib/hexpm_web/live/package_report_live.ex::handle_event |
| suggest | lib/hexpm_web/live/search_suggestions_live.ex | lib/hexpm_web/live/search_suggestions_live.ex:41 | suggests packages | lib/hexpm_web/live/search_suggestions_live.ex::handle_event |
| close | lib/hexpm_web/live/search_suggestions_live.ex | lib/hexpm_web/live/search_suggestions_live.ex:61 | closes the suggestions | lib/hexpm_web/live/search_suggestions_live.ex::handle_event |
| sync_term | lib/hexpm_web/live/search_suggestions_live.ex | lib/hexpm_web/live/search_suggestions_live.ex:68 | follows the search of the page | lib/hexpm_web/live/search_suggestions_live.ex::handle_event |
| submit | lib/hexpm_web/live/search_suggestions_live.ex | lib/hexpm_web/live/search_suggestions_live.ex:77 | goes to GET /packages or to the chosen package | lib/hexpm_web/live/search_suggestions_live.ex::handle_event |
| keydown | lib/hexpm_web/live/search_suggestions_live.ex | lib/hexpm_web/live/search_suggestions_live.ex:89 | moves among the suggestions | lib/hexpm_web/live/search_suggestions_live.ex::handle_event |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| hexpm | lib/hexpm_web/endpoint.ex::router | lib/hexpm_web/endpoint.ex:88 | the endpoint's plugs, in the order of the file, on every request before the router |
| hexpm | lib/hexpm_web/router.ex::accepts_json | lib/hexpm_web/router.ex:8 | pipeline of POST /api/github/secret-scanning |
| hexpm | lib/hexpm_web/router.ex::browser | lib/hexpm_web/router.ex:14 | pipeline of the pages (router lines 192 to 448, 450 to 624, 797 to 805) and of /db |
| hexpm | lib/hexpm_web/router.ex::upload | lib/hexpm_web/router.ex:64 | pipeline of the three upload routes (router lines 649 to 659) |
| hexpm | lib/hexpm_web/router.ex::api | lib/hexpm_web/router.ex:74 | pipeline of the API (router lines 661 to 729) and of the API helpers of dev, test and hex |
| hexpm | lib/hexpm_web/router.ex::oauth | lib/hexpm_web/router.ex:90 | pipeline of the OAuth routes (router lines 731 to 740) |
| hexpm | lib/hexpm_web/router.ex::varsel | lib/hexpm_web/router.ex:101 | pipeline of GET /api/users/:name/contact |
| hexpm | lib/hexpm_web/router.ex::browser_api | lib/hexpm_web/router.ex:112 | pipeline of POST /dashboard/billing-api/*path |
| hexpm | lib/hexpm_web/router.ex::readme | lib/hexpm_web/router.ex:125 | pipeline of the readme. host |
| hexpm | lib/hexpm_web/router.ex::scim | lib/hexpm_web/router.ex:134 | pipeline of /scim/v2 |
| hexpm | lib/hexpm_web/router.ex::admin | lib/hexpm_web/router.ex:154 | pipeline of /db, after the browser one |
| hexpm | lib/hexpm_web/live/init_assigns.ex::on_mount | lib/hexpm_web/router.ex:328 | on the mount of every LiveView of the two live sessions |

### main

| module | symbol | how |
| --- | --- | --- |
| hexpm | lib/hexpm/application.ex::start | OTP application of mix.exs: web, worker or both by HEXPM_MODE in production, both elsewhere |
| hexpm | lib/hexpm/release_tasks.ex::migrate | release command: runs the migrations |
| hexpm | lib/hexpm/release_tasks.ex::rollback | release command: rolls migrations back |
| hexpm | lib/hexpm/release_tasks.ex::seed | release command: migrations and seeds |
| hexpm | lib/hexpm/release_tasks.ex::script | release command: runs a script |
| hexpm | lib/mix/tasks/download_geoip.ex::run | mix download_geoip |
| hexpm | lib/mix/tasks/generate_lumis_css.ex::run | mix generate_lumis_css |
| hexpm | lib/hexpm/admin_tasks.ex | functions an operator calls on the console or a moderator runs from the admin panel |
| hexpm | assets/js/app.js | the browser's bundle, by esbuild |

### scheduled

| module | what | symbol | at | every | runs_in |
| --- | --- | --- | --- | --- | --- |
| hexpm | billing report | lib/hexpm/billing/report.ex::perform | config/prod.exs:69 | * * * * * |  |
| hexpm | outbox reconciliation | lib/hexpm/emails/outbox_reconciler.ex::perform | config/prod.exs:70 | * * * * * |  |
| hexpm | security advisories | lib/hexpm/security/updater.ex::perform | config/prod.exs:71 | */30 * * * * |  |
| hexpm | typosquat check | lib/hexpm/repository/typosquat_worker.ex::perform | config/prod.exs:72 | 30 0 * * * |  |
| hexpm | download statistics | lib/hexpm/repository/downloads_worker.ex::perform | config/prod.exs:73 | 0 1 * * * |  |
| hexpm | purge of expired records | lib/hexpm/purge_expired_records.ex::perform | config/prod.exs:74 | 0 2 * * * |  |
| hexpm | expiry of staged releases | lib/hexpm/repository/staged_release_expiry_worker.ex::perform | config/prod.exs:75 | */15 * * * * |  |
| hexpm | recheck of organization domains | lib/hexpm/accounts/organization_domains/recheck_worker.ex::perform | config/prod.exs:76 | 15 3 * * * |  |
| hexpm | single sign-on enforcement | lib/hexpm/accounts/sso/enforcement_worker.ex::perform | config/prod.exs:77 | 45 3 * * * |  |
| hexpm | two-factor reminders | lib/hexpm/accounts/organization_tfa_worker.ex::perform | config/prod.exs:78 | */15 * * * * |  |
| hexpm | organization data deletion | lib/hexpm/accounts/organization_deletions.ex::perform | config/prod.exs:79 | 0 5 * * * |  |
| hexpm | completion of organization recoveries | lib/hexpm/accounts/organization_recoveries.ex::perform | config/prod.exs:80 | */15 * * * * |  |
| hexpm | sweep of the private access logs | lib/hexpm/accounts/private_access_logs_sweep.ex::perform | config/prod.exs:81 | 30 6 * * * |  |
| hexpm | pruning of finished jobs | lib/hexpm/oban/pruner.ex::prune_jobs | config/prod.exs:86 | the interval of the plugin |  |
|  | code scan of the workflows |  | .github/workflows/codeql.yml:8 | 29 8 * * 1 | Github Actions |

### event

| module | what | symbol | at | queue | runs_in |
| --- | --- | --- | --- | --- | --- |
| hexpm | SQS message of a documentation archive | lib/hexpm/hexdocs/queue.ex::handle_message | lib/hexpm/hexdocs/queue.ex:29 |  |  |
| hexpm | SQS message of a package tarball | lib/hexpm/preview/queue.ex::handle_message | lib/hexpm/preview/queue.ex:29 |  |  |
| hexpm | Oban job: registry rebuild | lib/hexpm/repository/registry_worker.ex::perform | lib/hexpm/repository/registry_worker.ex:54 | registry |  |
| hexpm | Oban job: CDN purge | lib/hexpm/cdn/purge_worker.ex::perform | lib/hexpm/cdn/purge_worker.ex:51 | purge |  |
| hexpm | Oban job: e-mail delivery | lib/hexpm/emails/outbox_worker.ex::perform | lib/hexpm/emails/outbox_worker.ex:31 | email |  |
| hexpm | Oban job: documentation upload | lib/hexpm/hexdocs/workers.ex::Upload | lib/hexpm/hexdocs/workers.ex:17 | heavy |  |
| hexpm | Oban job: documentation search index | lib/hexpm/hexdocs/workers.ex::Search | lib/hexpm/hexdocs/workers.ex:59 | heavy |  |
| hexpm | Oban job: removal from the search index | lib/hexpm/hexdocs/workers.ex::DeleteSearch | lib/hexpm/hexdocs/workers.ex:97 | heavy |  |
| hexpm | Oban job: documentation removal | lib/hexpm/hexdocs/workers.ex::Delete | lib/hexpm/hexdocs/workers.ex:118 | heavy |  |
| hexpm | Oban job: documentation sitemap | lib/hexpm/hexdocs/workers.ex::Sitemap | lib/hexpm/hexdocs/workers.ex:158 | heavy |  |
| hexpm | Oban job: preview upload | lib/hexpm/preview/workers.ex::Upload | lib/hexpm/preview/workers.ex:16 | heavy |  |
| hexpm | Oban job: preview removal | lib/hexpm/preview/workers.ex::Delete | lib/hexpm/preview/workers.ex:46 | heavy |  |
| hexpm | Oban job: backfill of the documentation files | lib/hexpm/preview/workers.ex::BackfillDocFiles | lib/hexpm/preview/workers.ex:77 | heavy |  |
| hexpm | Oban job: secret scan | lib/hexpm/secret_scan/worker.ex::perform | lib/hexpm/secret_scan/worker.ex:23 | heavy |  |
| hexpm | Oban job: diff | lib/hexpm/diff/worker.ex::perform | lib/hexpm/diff/worker.ex:14 | heavy |  |
| hexpm | Oban job: removal of cached diffs | lib/hexpm/diff/cache_delete_worker.ex::perform | lib/hexpm/diff/cache_delete_worker.ex:10 | heavy |  |
| hexpm | Oban job: completion of an approved staged release | lib/hexpm/repository/staged_release_publish_worker.ex::perform | lib/hexpm/repository/staged_release_publish_worker.ex:10 | heavy |  |
| hexpm | Oban job: removal of staged files | lib/hexpm/repository/staged_release_cleanup_worker.ex::perform | lib/hexpm/repository/staged_release_cleanup_worker.ex:12 | heavy |  |
| hexpm | Oban job: erasure at Varsel | lib/hexpm/package_reports/erasure_worker.ex::perform | lib/hexpm/package_reports/erasure_worker.ex:27 | heavy |  |
| hexpm | Oban job: removal of the stored data of an organization | lib/hexpm/accounts/organization_data_worker.ex::perform | lib/hexpm/accounts/organization_data_worker.ex:44 | heavy |  |
| hexpm | PubSub message: throttle of another node | lib/hexpm_web/rate_limit_pub_sub.ex::handle_info | lib/hexpm_web/rate_limit_pub_sub.ex:19 |  |  |
| hexpm | PubSub message: read-only mode of another node | lib/hexpm/write_mode_pub_sub.ex::handle_info | lib/hexpm/write_mode_pub_sub.ex:27 |  |  |
| hexpm | telemetry of a mail delivery | lib/hexpm/emails/telemetry.ex::handle_event | lib/hexpm/emails/telemetry.ex:19 |  |  |
|  | CI, on a push or a pull request |  | .github/workflows/main.yml:3 |  | Github Actions |
|  | CodeQL Advanced, on a push to main or a pull request |  | .github/workflows/codeql.yml:3 |  | Github Actions |
|  | Dependency Review, on a pull request that touches the Mix files or the workflows |  | .github/workflows/dependency-review.yml:7 |  | Github Actions |
|  | Mix Dependency Submission, on a push to main or a pull request that touches the Mix files |  | .github/workflows/dependency-submission.yml:3 |  | Github Actions |

### test

| module | what | at | files | runner |
| --- | --- | --- | --- | --- |
| hexpm |  | test/hexpm/accounts | 38 | ExUnit |
| hexpm | the domain, without the accounts folder | test/hexpm | 118 | ExUnit |
| hexpm |  | test/hexpm_web/controllers | 79 | ExUnit |
| hexpm |  | test/hexpm_web/live | 9 | ExUnit |
| hexpm | plugs, views, components and helpers, without the controllers and live folders | test/hexpm_web | 49 | ExUnit |
| hexpm |  | test/safe_erl_term_test.exs | 1 | ExUnit |

## 10. Routes and their callers

| module | method | path | caller | handler | how | built_at |
| --- | --- | --- | --- | --- | --- | --- |
| hexpm | POST | /dashboard/orgs/:dashboard_org/billing-token | assets/js/app.js:124 | lib/hexpm_web/controllers/dashboard/organization_controller.ex::billing_token | fetch; the address is in a data attribute | lib/hexpm_web/controllers/dashboard/organization_controller.ex:1624 |
| hexpm | GET | /dashboard/orgs/:dashboard_org/policies/package-suggestions | assets/js/hooks/override_list.js:197 | lib/hexpm_web/controllers/dashboard/organization_controller.ex::policy_package_suggestions | fetch; the address is in a data attribute | lib/hexpm_web/templates/dashboard/policy/components/policy_edit.ex:703 |
| hexpm | GET | /dashboard/orgs/:dashboard_org/policies/advisory-suggestions | assets/js/hooks/policy_exception_list.js:160 | lib/hexpm_web/controllers/dashboard/organization_controller.ex::policy_advisory_suggestions | fetch; the address is in a data attribute | lib/hexpm_web/templates/dashboard/policy/components/policy_edit.ex:815 |
| hexpm | GET | /dashboard/orgs/:dashboard_org/policies/version-suggestions | assets/js/hooks/override_list.js:197 | lib/hexpm_web/controllers/dashboard/organization_controller.ex::policy_version_suggestions | fetch; the address is in a data attribute | lib/hexpm_web/templates/dashboard/policy/components/policy_edit.ex:707 |
| hexpm | POST | /dashboard/orgs/:dashboard_org/add-seats | lib/hexpm_web/templates/dashboard/organization/components/billing_subscription.ex:298 | lib/hexpm_web/controllers/dashboard/organization_controller.ex::add_seats | fetch of an inline script |  |
| hexpm | POST | /dashboard/orgs/:dashboard_org/void-invoice | lib/hexpm_web/templates/dashboard/organization/components/billing_subscription.ex:320 | lib/hexpm_web/controllers/dashboard/organization_controller.ex::void_invoice | fetch of an inline script |  |
| hexpm | WS | /live | assets/js/app.js:63 | lib/hexpm_web/endpoint.ex:33 | LiveSocket |  |
| hexpm | GET | /packages | lib/hexpm_web/components/navbar.ex:228 | lib/hexpm_web/live/package_live/index.ex::mount | form |  |
| hexpm | GET | /packages | lib/hexpm_web/components/navbar.ex:279 | lib/hexpm_web/live/package_live/index.ex::mount | form |  |
| hexpm | GET | /packages | lib/hexpm_web/components/navbar.ex:405 | lib/hexpm_web/live/package_live/index.ex::mount | form |  |
| hexpm | GET | /packages | lib/hexpm_web/live/search_suggestions_live.ex:136 | lib/hexpm_web/live/package_live/index.ex::mount | form |  |
| hexpm | GET | /packages | lib/hexpm_web/live/search_suggestions_live.ex:189 | lib/hexpm_web/live/package_live/index.ex::mount | form |  |
| hexpm | POST | /logout | lib/hexpm_web/components/navbar.ex:366 | lib/hexpm_web/controllers/login_controller.ex::delete | form |  |
| hexpm | POST | /logout | lib/hexpm_web/components/navbar.ex:607 | lib/hexpm_web/controllers/login_controller.ex::delete | form | lib/hexpm_web/components/navbar.ex:125 |
| hexpm | POST | /login | lib/hexpm_web/templates/login/show.html.heex:9 | lib/hexpm_web/controllers/login_controller.ex::create | form |  |
| hexpm | POST | /tfa | lib/hexpm_web/templates/tfa_auth/show.html.heex:5 | lib/hexpm_web/controllers/tfa_auth_controller.ex::create | form |  |
| hexpm | POST | /tfa/recovery | lib/hexpm_web/templates/tfa_recovery/show.html.heex:5 | lib/hexpm_web/controllers/tfa_recovery_controller.ex::create | form |  |
| hexpm | POST | /auth/complete-signup | lib/hexpm_web/templates/auth/complete_signup.html.heex:10 | lib/hexpm_web/controllers/auth_controller.ex::complete_signup | form |  |
| hexpm | POST | /signup | lib/hexpm_web/templates/signup/show.html.heex:12 | lib/hexpm_web/controllers/signup_controller.ex::create | form |  |
| hexpm | POST | /email/verification | lib/hexpm_web/templates/email_verification/show.html.heex:8 | lib/hexpm_web/controllers/email_verification_controller.ex::create | form |  |
| hexpm | POST | /password/reset | lib/hexpm_web/templates/password_reset/show.html.heex:6 | lib/hexpm_web/controllers/password_reset_controller.ex::create | form |  |
| hexpm | POST | /password/new | lib/hexpm_web/templates/password/show.html.heex:10 | lib/hexpm_web/controllers/password_controller.ex::update | form |  |
| hexpm | POST | /sudo | lib/hexpm_web/templates/sudo/show.html.heex:7 | lib/hexpm_web/controllers/sudo_controller.ex::create | form |  |
| hexpm | POST | /sudo | lib/hexpm_web/templates/sudo/show.html.heex:48 | lib/hexpm_web/controllers/sudo_controller.ex::create | form |  |
| hexpm | POST | /sudo/recovery | lib/hexpm_web/templates/sudo/recovery.html.heex:6 | lib/hexpm_web/controllers/sudo_controller.ex::verify_recovery | form |  |
| hexpm | POST | /sso/link | lib/hexpm_web/templates/sso/link.html.heex:24 | lib/hexpm_web/controllers/sso_controller.ex::confirm_link | form |  |
| hexpm | POST | /sso/link/cancel | lib/hexpm_web/templates/sso/link.html.heex:27 | lib/hexpm_web/controllers/sso_controller.ex::cancel_link | form |  |
| hexpm | POST | /organizations/authorize | lib/hexpm_web/templates/sso/authorize.html.heex:39 | lib/hexpm_web/controllers/sso_controller.ex::authorize_organization | form |  |
| hexpm | POST | /invites | lib/hexpm_web/templates/organization_invitation/show.html.heex:19 | lib/hexpm_web/controllers/organization_invitation_controller.ex::accept | form |  |
| hexpm | POST | /organization-recovery | lib/hexpm_web/templates/organization_recovery/show.html.heex:29 | lib/hexpm_web/controllers/organization_recovery_controller.ex::verify | form |  |
| hexpm | POST | /oauth/authorize | lib/hexpm_web/templates/shared/_authorization.html.eex:33 | lib/hexpm_web/controllers/oauth_controller.ex::consent | form | lib/hexpm_web/views/oauth_view.ex:46 |
| hexpm | POST | /oauth/device/authorize | lib/hexpm_web/templates/shared/_authorization.html.eex:33 | lib/hexpm_web/controllers/device_controller.ex::authorize_create | form | lib/hexpm_web/views/device_view.ex:53 |
| hexpm | POST | /oauth/device | lib/hexpm_web/templates/device/show.html.heex:29 | lib/hexpm_web/controllers/device_controller.ex::create | form |  |
| hexpm | GET | /oauth/device | lib/hexpm_web/templates/device/show.html.heex:64 | lib/hexpm_web/controllers/device_controller.ex::show | form |  |
| hexpm | POST | /dashboard/staged-releases/:repository/:name/:version/approve | lib/hexpm_web/templates/staged_release/show.html.heex:135 | lib/hexpm_web/controllers/staged_release_controller.ex::approve | form | lib/hexpm_web/views/staged_release_view.ex:8 |
| hexpm | POST | /dashboard/staged-releases/:repository/:name/:version/reject | lib/hexpm_web/templates/staged_release/show.html.heex:145 | lib/hexpm_web/controllers/staged_release_controller.ex::reject | form | lib/hexpm_web/views/staged_release_view.ex:8 |
| hexpm | POST | /dashboard/orgs/:dashboard_org/staged-publishing/enable | lib/hexpm_web/templates/staged_publishing/show.html.heex:50 | lib/hexpm_web/controllers/staged_publishing_controller.ex::enable | form |  |
| hexpm | POST | /dashboard/orgs/:dashboard_org/staged-publishing/disable | lib/hexpm_web/templates/staged_publishing/show.html.heex:83 | lib/hexpm_web/controllers/staged_publishing_controller.ex::disable | form |  |
| hexpm | POST | /packages/:name/owners | lib/hexpm_web/live/package_owner_live/add_owner.ex:172 | lib/hexpm_web/controllers/package_owner_controller.ex::create | form |  |
| hexpm | PUT | /packages/:name/owners/:username | lib/hexpm_web/templates/package_owner/index.html.heex:87 | lib/hexpm_web/controllers/package_owner_controller.ex::update | form |  |
| hexpm | DELETE | /packages/:name/owners/:username | lib/hexpm_web/templates/package_owner/index.html.heex:204 | lib/hexpm_web/controllers/package_owner_controller.ex::delete | form |  |
| hexpm | POST | /packages/:name/staged-publishing/enable | lib/hexpm_web/templates/package_staged_publishing/show.html.heex:56 | lib/hexpm_web/controllers/package_staged_publishing_controller.ex::enable | form |  |
| hexpm | POST | /packages/:name/staged-publishing/disable | lib/hexpm_web/templates/package_staged_publishing/show.html.heex:104 | lib/hexpm_web/controllers/package_staged_publishing_controller.ex::disable | form |  |
| hexpm | PUT | /packages/:name/workload-identities/:id | lib/hexpm_web/templates/package_workload_identity/index.html.heex:176 | lib/hexpm_web/controllers/package_workload_identity_controller.ex::update | form |  |
| hexpm | POST | /packages/:name/workload-identities | lib/hexpm_web/templates/package_workload_identity/index.html.heex:177 | lib/hexpm_web/controllers/package_workload_identity_controller.ex::create | form |  |
| hexpm | DELETE | /packages/:name/workload-identities/:id | lib/hexpm_web/templates/package_workload_identity/index.html.heex:262 | lib/hexpm_web/controllers/package_workload_identity_controller.ex::delete | form |  |
| hexpm | POST | /packages/:name/:version/retire | lib/hexpm_web/templates/release_retirement/show.html.heex:35 | lib/hexpm_web/controllers/release_retirement_controller.ex::create | form |  |
| hexpm | DELETE | /packages/:name/:version/retire | lib/hexpm_web/templates/release_retirement/show.html.heex:139 | lib/hexpm_web/controllers/release_retirement_controller.ex::delete | form |  |
| hexpm | POST | /packages/:name/versions/retire | lib/hexpm_web/templates/release_retirement/show_all.html.heex:37 | lib/hexpm_web/controllers/release_retirement_controller.ex::create_all | form |  |
| hexpm | POST | /dashboard/profile | lib/hexpm_web/templates/dashboard/profile/index.html.heex:20 | lib/hexpm_web/controllers/dashboard/profile_controller.ex::update | form |  |
| hexpm | POST | /dashboard/profile/organizations/:organization | lib/hexpm_web/templates/dashboard/profile/index.html.heex:211 | lib/hexpm_web/controllers/dashboard/profile_controller.ex::update_membership_visibility | form |  |
| hexpm | POST | /dashboard/security/change-password | lib/hexpm_web/templates/dashboard/security/components/password_card.ex:35 | lib/hexpm_web/controllers/dashboard/security_controller.ex::change_password | form |  |
| hexpm | POST | /dashboard/security/remove-password | lib/hexpm_web/templates/dashboard/security/components/password_card.ex:99 | lib/hexpm_web/controllers/dashboard/security_controller.ex::remove_password | form |  |
| hexpm | POST | /dashboard/security/add-password | lib/hexpm_web/templates/dashboard/security/components/password_card.ex:116 | lib/hexpm_web/controllers/dashboard/security_controller.ex::add_password | form |  |
| hexpm | POST | /dashboard/security/disconnect-github | lib/hexpm_web/templates/dashboard/security/components/connected_accounts_card.ex:42 | lib/hexpm_web/controllers/dashboard/security_controller.ex::disconnect_github | form |  |
| hexpm | POST | /dashboard/security/connect-github | lib/hexpm_web/templates/dashboard/security/components/connected_accounts_card.ex:51 | lib/hexpm_web/controllers/dashboard/security_controller.ex::connect_github | form |  |
| hexpm | POST | /dashboard/security/enable-tfa | lib/hexpm_web/templates/dashboard/security/components/tfa_card.ex:42 | lib/hexpm_web/controllers/dashboard/security_controller.ex::enable_tfa | form |  |
| hexpm | POST | /dashboard/security/disable-tfa | lib/hexpm_web/templates/dashboard/security/components/tfa_card.ex:69 | lib/hexpm_web/controllers/dashboard/security_controller.ex::disable_tfa | form of the confirmation window |  |
| hexpm | POST | /dashboard/security/reset-auth-app | lib/hexpm_web/templates/dashboard/security/components/authenticator_app_card.ex:44 | lib/hexpm_web/controllers/dashboard/security_controller.ex::reset_auth_app | form of the confirmation window |  |
| hexpm | POST | /dashboard/security/rotate-recovery-codes | lib/hexpm_web/templates/dashboard/security/components/recovery_codes_card.ex:49 | lib/hexpm_web/controllers/dashboard/security_controller.ex::rotate_recovery_codes | form |  |
| hexpm | POST | /dashboard/security/verify-tfa-code | lib/hexpm_web/templates/dashboard/security/components/tfa_setup_modal.ex:106 | lib/hexpm_web/controllers/dashboard/security_controller.ex::verify_tfa_code | form |  |
| hexpm | POST | /dashboard/invitations/:organization/accept | lib/hexpm_web/templates/dashboard/invitation/index.html.heex:65 | lib/hexpm_web/controllers/dashboard/invitation_controller.ex::accept | form |  |
| hexpm | POST | /dashboard/invitations/:organization/decline | lib/hexpm_web/templates/dashboard/invitation/index.html.heex:59 | lib/hexpm_web/controllers/dashboard/invitation_controller.ex::decline | form |  |
| hexpm | POST | /dashboard/invitations/:organization/block | lib/hexpm_web/templates/dashboard/invitation/index.html.heex:53 | lib/hexpm_web/controllers/dashboard/invitation_controller.ex::block | form |  |
| hexpm | POST | /dashboard/invitations/:organization/block | lib/hexpm_web/templates/dashboard/invitation/index.html.heex:144 | lib/hexpm_web/controllers/dashboard/invitation_controller.ex::block | form |  |
| hexpm | POST | /dashboard/invitations/:organization/restore | lib/hexpm_web/templates/dashboard/invitation/index.html.heex:138 | lib/hexpm_web/controllers/dashboard/invitation_controller.ex::restore | form |  |
| hexpm | POST | /dashboard/invitations/blocks/:organization/unblock | lib/hexpm_web/templates/dashboard/invitation/index.html.heex:131 | lib/hexpm_web/controllers/dashboard/invitation_controller.ex::unblock | form |  |
| hexpm | POST | /dashboard/email | lib/hexpm_web/templates/dashboard/email/components/add_email_modal.ex:32 | lib/hexpm_web/controllers/dashboard/email_controller.ex::create | form |  |
| hexpm | DELETE | /dashboard/email | lib/hexpm_web/templates/dashboard/email/components/delete_email_modal.ex:79 | lib/hexpm_web/controllers/dashboard/email_controller.ex::delete | form |  |
| hexpm | POST | /dashboard/email/primary | lib/hexpm_web/templates/dashboard/email/components/email_management_card.ex:122 | lib/hexpm_web/controllers/dashboard/email_controller.ex::primary | form |  |
| hexpm | POST | /dashboard/email/public | lib/hexpm_web/templates/dashboard/email/components/email_management_card.ex:136 | lib/hexpm_web/controllers/dashboard/email_controller.ex::public | form |  |
| hexpm | POST | /dashboard/email/public | lib/hexpm_web/templates/dashboard/email/components/email_management_card.ex:154 | lib/hexpm_web/controllers/dashboard/email_controller.ex::public | form |  |
| hexpm | POST | /dashboard/email/gravatar | lib/hexpm_web/templates/dashboard/email/components/email_management_card.ex:173 | lib/hexpm_web/controllers/dashboard/email_controller.ex::gravatar | form |  |
| hexpm | POST | /dashboard/email/gravatar | lib/hexpm_web/templates/dashboard/email/components/email_management_card.ex:191 | lib/hexpm_web/controllers/dashboard/email_controller.ex::gravatar | form |  |
| hexpm | POST | /dashboard/email/resend | lib/hexpm_web/templates/dashboard/email/components/email_management_card.ex:210 | lib/hexpm_web/controllers/dashboard/email_controller.ex::resend_verify | form |  |
| hexpm | POST | /dashboard/email/options | lib/hexpm_web/templates/dashboard/email/components/email_options_card.ex:34 | lib/hexpm_web/controllers/dashboard/email_controller.ex::update_options | form |  |
| hexpm | POST | /dashboard/keys | lib/hexpm_web/templates/dashboard/key/components/generate_key_modal.ex:42 | lib/hexpm_web/controllers/dashboard/key_controller.ex::create | form | lib/hexpm_web/controllers/dashboard/key_controller.ex:77 |
| hexpm | DELETE | /dashboard/keys | lib/hexpm_web/templates/dashboard/key/components/revoke_key_modal.ex:32 | lib/hexpm_web/controllers/dashboard/key_controller.ex::delete | form | lib/hexpm_web/controllers/dashboard/key_controller.ex:75 |
| hexpm | DELETE | /dashboard/keys/all | lib/hexpm_web/templates/dashboard/key/components/revoke_all_keys_modal.ex:31 | lib/hexpm_web/controllers/dashboard/key_controller.ex::delete_all | form | lib/hexpm_web/controllers/dashboard/key_controller.ex:76 |
| hexpm | POST | /dashboard/orgs/:dashboard_org/keys | lib/hexpm_web/templates/dashboard/key/components/generate_key_modal.ex:42 | lib/hexpm_web/controllers/dashboard/organization_controller.ex::create_key | form | lib/hexpm_web/controllers/dashboard/organization_controller.ex:1417 |
| hexpm | DELETE | /dashboard/orgs/:dashboard_org/keys | lib/hexpm_web/templates/dashboard/key/components/revoke_key_modal.ex:32 | lib/hexpm_web/controllers/dashboard/organization_controller.ex::delete_key | form | lib/hexpm_web/controllers/dashboard/organization_controller.ex:1415 |
| hexpm | DELETE | /dashboard/orgs/:dashboard_org/keys/all | lib/hexpm_web/templates/dashboard/key/components/revoke_all_keys_modal.ex:31 | lib/hexpm_web/controllers/dashboard/organization_controller.ex::delete_all_keys | form | lib/hexpm_web/controllers/dashboard/organization_controller.ex:1416 |
| hexpm | DELETE | /dashboard/sessions | lib/hexpm_web/templates/dashboard/session/components/revoke_session_modal.ex:50 | lib/hexpm_web/controllers/dashboard/session_controller.ex::delete | form |  |
| hexpm | POST | /dashboard/delete-account | lib/hexpm_web/templates/dashboard/delete_account/show.html.heex:57 | lib/hexpm_web/controllers/dashboard/delete_account_controller.ex::create | form |  |
| hexpm | POST | /dashboard/delete-account/confirm | lib/hexpm_web/templates/dashboard/delete_account/confirm.html.heex:34 | lib/hexpm_web/controllers/dashboard/delete_account_controller.ex::confirm_delete | form |  |
| hexpm | GET | /dashboard/admin/lookup | lib/hexpm_web/templates/dashboard/admin/index.html.heex:23 | lib/hexpm_web/controllers/dashboard/admin_controller.ex::lookup | form |  |
| hexpm | POST | /dashboard/admin/tasks/:task | lib/hexpm_web/templates/dashboard/admin/show.html.heex:65 | lib/hexpm_web/controllers/dashboard/admin_controller.ex::run | form |  |
| hexpm | POST | /dashboard/admin/tasks/:task | lib/hexpm_web/templates/dashboard/admin/confirm.html.heex:49 | lib/hexpm_web/controllers/dashboard/admin_controller.ex::run | form |  |
| hexpm | POST | /dashboard/orgs | lib/hexpm_web/templates/dashboard/organization/new.html.heex:37 | lib/hexpm_web/controllers/dashboard/organization_controller.ex::create | form |  |
| hexpm | POST | /dashboard/orgs/:dashboard_org/tfa | lib/hexpm_web/templates/dashboard/organization/components/members_tab.ex:61 | lib/hexpm_web/controllers/dashboard/organization_controller.ex::configure_tfa | form |  |
| hexpm | POST | /dashboard/orgs/:dashboard_org/sso/enforcement/member | lib/hexpm_web/templates/dashboard/organization/components/members_tab.ex:225 | lib/hexpm_web/controllers/dashboard/organization_sso_controller.ex::set_member_enforcement | form |  |
| hexpm | POST | /dashboard/orgs/:dashboard_org/sso/enforcement/member | lib/hexpm_web/templates/dashboard/organization/components/members_tab.ex:313 | lib/hexpm_web/controllers/dashboard/organization_sso_controller.ex::set_member_enforcement | form |  |
| hexpm | POST | /dashboard/orgs/:dashboard_org/sso/enforcement/member | lib/hexpm_web/templates/dashboard/organization/components/members_tab.ex:346 | lib/hexpm_web/controllers/dashboard/organization_sso_controller.ex::set_member_enforcement | form |  |
| hexpm | POST | /dashboard/orgs/:dashboard_org | lib/hexpm_web/templates/dashboard/organization/components/members_tab.ex:249 | lib/hexpm_web/controllers/dashboard/organization_controller.ex::update | form |  |
| hexpm | POST | /dashboard/orgs/:dashboard_org | lib/hexpm_web/templates/dashboard/organization/components/members_tab.ex:387 | lib/hexpm_web/controllers/dashboard/organization_controller.ex::update | form |  |
| hexpm | POST | /dashboard/orgs/:dashboard_org | lib/hexpm_web/templates/dashboard/organization/components/members_tab.ex:440 | lib/hexpm_web/controllers/dashboard/organization_controller.ex::update | form |  |
| hexpm | POST | /dashboard/orgs/:dashboard_org | lib/hexpm_web/templates/dashboard/organization/components/members_tab.ex:471 | lib/hexpm_web/controllers/dashboard/organization_controller.ex::update | form |  |
| hexpm | POST | /dashboard/orgs/:dashboard_org | lib/hexpm_web/templates/dashboard/organization/components/members_tab.ex:518 | lib/hexpm_web/controllers/dashboard/organization_controller.ex::update | form |  |
| hexpm | POST | /dashboard/orgs/:dashboard_org/profile | lib/hexpm_web/templates/dashboard/organization/components/profile_tab.ex:83 | lib/hexpm_web/controllers/dashboard/organization_controller.ex::update_profile | form |  |
| hexpm | POST | /dashboard/orgs/:dashboard_org/leave | lib/hexpm_web/templates/dashboard/organization/components/danger_zone_tab.ex:71 | lib/hexpm_web/controllers/dashboard/organization_controller.ex::leave | form |  |
| hexpm | POST | /dashboard/orgs/:dashboard_org/create-billing | lib/hexpm_web/templates/dashboard/organization/components/billing_info_forms.ex:106 | lib/hexpm_web/controllers/dashboard/organization_controller.ex::create_billing | form | lib/hexpm_web/templates/dashboard/organization/components/billing_info_forms.ex:176 |
| hexpm | POST | /dashboard/orgs/:dashboard_org/update-billing | lib/hexpm_web/templates/dashboard/organization/components/billing_info_forms.ex:106 | lib/hexpm_web/controllers/dashboard/organization_controller.ex::update_billing | form | lib/hexpm_web/templates/dashboard/organization/components/billing_info_forms.ex:173 |
| hexpm | POST | /dashboard/orgs/:dashboard_org/create-billing | lib/hexpm_web/templates/dashboard/organization/components/billing_info_forms.ex:126 | lib/hexpm_web/controllers/dashboard/organization_controller.ex::create_billing | form | lib/hexpm_web/templates/dashboard/organization/components/billing_info_forms.ex:176 |
| hexpm | POST | /dashboard/orgs/:dashboard_org/update-billing | lib/hexpm_web/templates/dashboard/organization/components/billing_info_forms.ex:126 | lib/hexpm_web/controllers/dashboard/organization_controller.ex::update_billing | form | lib/hexpm_web/templates/dashboard/organization/components/billing_info_forms.ex:173 |
| hexpm | POST | /dashboard/orgs/:dashboard_org/invoices/:id/pay | lib/hexpm_web/templates/dashboard/organization/components/billing_invoices.ex:186 | lib/hexpm_web/controllers/dashboard/organization_controller.ex::pay_invoice | form |  |
| hexpm | POST | /dashboard/orgs/:dashboard_org/resume-billing | lib/hexpm_web/templates/dashboard/organization/components/billing_subscription.ex:207 | lib/hexpm_web/controllers/dashboard/organization_controller.ex::resume_billing | form |  |
| hexpm | POST | /dashboard/orgs/:dashboard_org/cancel-billing | lib/hexpm_web/templates/dashboard/organization/components/billing_subscription.ex:519 | lib/hexpm_web/controllers/dashboard/organization_controller.ex::cancel_billing | form |  |
| hexpm | POST | /dashboard/orgs/:dashboard_org/add-seats | lib/hexpm_web/templates/dashboard/organization/components/billing_subscription.ex:557 | lib/hexpm_web/controllers/dashboard/organization_controller.ex::add_seats | form |  |
| hexpm | POST | /dashboard/orgs/:dashboard_org/remove-seats | lib/hexpm_web/templates/dashboard/organization/components/billing_subscription.ex:626 | lib/hexpm_web/controllers/dashboard/organization_controller.ex::remove_seats | form |  |
| hexpm | POST | /dashboard/orgs/:dashboard_org/change-plan | lib/hexpm_web/templates/dashboard/organization/components/billing_subscription.ex:690 | lib/hexpm_web/controllers/dashboard/organization_controller.ex::change_plan | form |  |
| hexpm | POST | /dashboard/orgs/:dashboard_org/sso | lib/hexpm_web/templates/dashboard/organization/components/sso_tab.ex:70 | lib/hexpm_web/controllers/dashboard/organization_sso_controller.ex::configure | form |  |
| hexpm | POST | /dashboard/orgs/:dashboard_org/sso/test | lib/hexpm_web/templates/dashboard/organization/components/sso_tab.ex:103 | lib/hexpm_web/controllers/dashboard/organization_sso_controller.ex::test | form |  |
| hexpm | POST | /dashboard/orgs/:dashboard_org/sso/test | lib/hexpm_web/templates/dashboard/organization/components/sso_tab.ex:165 | lib/hexpm_web/controllers/dashboard/organization_sso_controller.ex::test | form |  |
| hexpm | POST | /dashboard/orgs/:dashboard_org/sso/enable | lib/hexpm_web/templates/dashboard/organization/components/sso_tab.ex:111 | lib/hexpm_web/controllers/dashboard/organization_sso_controller.ex::enable | form |  |
| hexpm | POST | /dashboard/orgs/:dashboard_org/sso/disable | lib/hexpm_web/templates/dashboard/organization/components/sso_tab.ex:119 | lib/hexpm_web/controllers/dashboard/organization_sso_controller.ex::disable | form |  |
| hexpm | POST | /dashboard/orgs/:dashboard_org/sso/delete | lib/hexpm_web/templates/dashboard/organization/components/sso_tab.ex:132 | lib/hexpm_web/controllers/dashboard/organization_sso_controller.ex::delete | form |  |
| hexpm | POST | /dashboard/orgs/:dashboard_org/sso/rotate | lib/hexpm_web/templates/dashboard/organization/components/sso_tab.ex:149 | lib/hexpm_web/controllers/dashboard/organization_sso_controller.ex::rotate | form |  |
| hexpm | POST | /dashboard/orgs/:dashboard_org/sso/promote | lib/hexpm_web/templates/dashboard/organization/components/sso_tab.ex:172 | lib/hexpm_web/controllers/dashboard/organization_sso_controller.ex::promote | form |  |
| hexpm | POST | /dashboard/orgs/:dashboard_org/sso/domains/verify | lib/hexpm_web/templates/dashboard/organization/components/sso_tab.ex:204 | lib/hexpm_web/controllers/dashboard/organization_sso_controller.ex::verify_domain | form |  |
| hexpm | POST | /dashboard/orgs/:dashboard_org/sso/domains/remove | lib/hexpm_web/templates/dashboard/organization/components/sso_tab.ex:209 | lib/hexpm_web/controllers/dashboard/organization_sso_controller.ex::remove_domain | form |  |
| hexpm | POST | /dashboard/orgs/:dashboard_org/sso/domains | lib/hexpm_web/templates/dashboard/organization/components/sso_tab.ex:228 | lib/hexpm_web/controllers/dashboard/organization_sso_controller.ex::add_domain | form |  |
| hexpm | POST | /dashboard/orgs/:dashboard_org/sso/jit | lib/hexpm_web/templates/dashboard/organization/components/sso_tab.ex:274 | lib/hexpm_web/controllers/dashboard/organization_sso_controller.ex::configure_jit | form |  |
| hexpm | POST | /dashboard/orgs/:dashboard_org/sso/scim | lib/hexpm_web/templates/dashboard/organization/components/sso_tab.ex:359 | lib/hexpm_web/controllers/dashboard/organization_sso_controller.ex::configure_scim | form |  |
| hexpm | POST | /dashboard/orgs/:dashboard_org/sso/scim/generate | lib/hexpm_web/templates/dashboard/organization/components/sso_tab.ex:360 | lib/hexpm_web/controllers/dashboard/organization_sso_controller.ex::generate_scim_token | form |  |
| hexpm | POST | /dashboard/orgs/:dashboard_org/sso/scim/generate | lib/hexpm_web/templates/dashboard/organization/components/sso_tab.ex:397 | lib/hexpm_web/controllers/dashboard/organization_sso_controller.ex::generate_scim_token | form |  |
| hexpm | POST | /dashboard/orgs/:dashboard_org/sso/scim/delete | lib/hexpm_web/templates/dashboard/organization/components/sso_tab.ex:406 | lib/hexpm_web/controllers/dashboard/organization_sso_controller.ex::delete_scim_token | form |  |
| hexpm | POST | /dashboard/orgs/:dashboard_org/sso/enforcement | lib/hexpm_web/templates/dashboard/organization/components/sso_tab.ex:428 | lib/hexpm_web/controllers/dashboard/organization_sso_controller.ex::configure_enforcement | form |  |
| hexpm | POST | /dashboard/orgs/:dashboard_org/sso/unlink | lib/hexpm_web/templates/dashboard/organization/components/sso_tab.ex:573 | lib/hexpm_web/controllers/dashboard/organization_sso_controller.ex::unlink | form |  |
| hexpm | POST | /dashboard/orgs/:dashboard_org/workload-identities | lib/hexpm_web/templates/dashboard/organization/components/workload_identities_tab.ex:192 | lib/hexpm_web/controllers/dashboard/organization_controller.ex::create_workload_identity | form | lib/hexpm_web/templates/dashboard/organization/components/workload_identities_tab.ex:513 |
| hexpm | PUT | /dashboard/orgs/:dashboard_org/workload-identities/:id | lib/hexpm_web/templates/dashboard/organization/components/workload_identities_tab.ex:192 | lib/hexpm_web/controllers/dashboard/organization_controller.ex::update_workload_identity | form | lib/hexpm_web/templates/dashboard/organization/components/workload_identities_tab.ex:516 |
| hexpm | DELETE | /dashboard/orgs/:dashboard_org/workload-identities/:id | lib/hexpm_web/templates/dashboard/organization/components/workload_identities_tab.ex:416 | lib/hexpm_web/controllers/dashboard/organization_controller.ex::delete_workload_identity | form |  |
| hexpm | POST | /dashboard/orgs/:dashboard_org/policies | lib/hexpm_web/templates/dashboard/policy/components/policy_new.ex:55 | lib/hexpm_web/controllers/dashboard/organization_controller.ex::create_policy | form |  |
| hexpm | POST | /dashboard/orgs/:dashboard_org/policies/:name | lib/hexpm_web/templates/dashboard/policy/components/policy_edit.ex:66 | lib/hexpm_web/controllers/dashboard/organization_controller.ex::update_policy | form |  |
| hexpm | DELETE | /dashboard/orgs/:dashboard_org/policies/:name | lib/hexpm_web/templates/dashboard/policy/components/policy_edit.ex:1611 | lib/hexpm_web/controllers/dashboard/organization_controller.ex::delete_policy | form |  |
| hexpm | GET | /:name/:version | lib/hexpm_web/views/package_view.ex:393 | lib/hexpm_web/controllers/readme_controller.ex::show | iframe on the readme. host |  |

## 11. Calls to external services

| method | path | to | what | caller | through |
| --- | --- | --- | --- | --- | --- |
| POST | /api/customers/:organization/payment_source | Hex billing | payment method | lib/hexpm/billing/hexpm.ex:10 | lib/hexpm/billing/hexpm.ex:157 |
| GET | /api/customers/:organization | Hex billing | the customer | lib/hexpm/billing/hexpm.ex:17 | lib/hexpm/billing/hexpm.ex:180 |
| POST | /api/customers/:organization/cancel | Hex billing | cancellation | lib/hexpm/billing/hexpm.ex:28 | lib/hexpm/billing/hexpm.ex:157 |
| POST | /api/customers/:organization/resume | Hex billing | resumption | lib/hexpm/billing/hexpm.ex:33 | lib/hexpm/billing/hexpm.ex:157 |
| POST | /api/customers | Hex billing | new customer | lib/hexpm/billing/hexpm.ex:40 | lib/hexpm/billing/hexpm.ex:157 |
| PATCH | /api/customers/:organization | Hex billing | seats and data | lib/hexpm/billing/hexpm.ex:48 | lib/hexpm/billing/hexpm.ex:172 |
| POST | /api/customers/:organization/void_invoice | Hex billing | void of an invoice | lib/hexpm/billing/hexpm.ex:58 | lib/hexpm/billing/hexpm.ex:157 |
| POST | /api/customers/:organization/plan | Hex billing | plan | lib/hexpm/billing/hexpm.ex:68 | lib/hexpm/billing/hexpm.ex:157 |
| GET | /api/invoices/:id/html | Hex billing | the invoice page | lib/hexpm/billing/hexpm.ex:75 | lib/hexpm/billing/hexpm.ex:188 |
| POST | /api/invoices/:id/pay | Hex billing | payment of an invoice | lib/hexpm/billing/hexpm.ex:86 | lib/hexpm/billing/hexpm.ex:157 |
| GET | /api/reports/customers | Hex billing | the paying organizations with their seats | lib/hexpm/billing/hexpm.ex:94 | lib/hexpm/billing/hexpm.ex:180 |
| POST | /api/customers/:organization/payment_verification | Hex billing | start of a verification | lib/hexpm/billing/hexpm.ex:101 | lib/hexpm/billing/hexpm.ex:157 |
| POST | /api/customers/:organization/payment_verification/verify | Hex billing | the code of the statement | lib/hexpm/billing/hexpm.ex:109 | lib/hexpm/billing/hexpm.ex:157 |
| POST | /api/customers/:organization/setup_intent and /confirm_setup_intent | Hex billing | proxy of the payment form | lib/hexpm_web/controllers/dashboard/billing_proxy_controller.ex:39 |  |
| POST | /service/:service_id/purge | fastly | purge of surrogate keys | lib/hexpm/cdn/fastly.ex:294 |  |
| GET | /public-ip-list | fastly | the list of the CDN's addresses | lib/hexpm/cdn/fastly.ex:303 |  |
| HEAD | the purged object | fastly | probe of the object at a point of presence | lib/hexpm/cdn/fastly.ex:139 |  |
| POST | /collections/:collection/documents/import | typesense | search items | lib/hexpm/hexdocs/search/typesense.ex:45 |  |
| DELETE | /collections/:collection/documents | typesense | removal of a version | lib/hexpm/hexdocs/search/typesense.ex:107 |  |
| GET | the tags of a repository | github | versions of a special package | lib/hexpm/hexdocs/source_repo/github.ex:15 |  |
| GET | /meta/public_keys/secret_scanning | github | the keys that sign the alerts | lib/hexpm/github/secret_scanning.ex:72 |  |
| GET | a user, organization or repository | github | permanent ids | lib/hexpm/workload_identities/provider/github.ex:281 |  |
| GET | the discovery document and its keys | github.actions | keys of the issuer | lib/hexpm/workload_identities/oidc.ex:255 |  |
| GET | discovery, keys, user info | Identity provider | OpenID Connect requests | lib/hexpm/accounts/sso/oidc/http_adapter.ex:78 |  |
| POST | the token endpoint | Identity provider | exchange of the code | lib/hexpm/accounts/sso/oidc/http_adapter.ex:82 |  |
| POST | /api/hex/reports | Varsel | vulnerability report | lib/hexpm/package_reports/varsel.ex:32 |  |
| POST | /api/hex/erasures | Varsel | person to erase | lib/hexpm/package_reports/varsel.ex:57 |  |
| GET | the range of a prefix | Have I Been Pwned | breached passwords | lib/hexpm/pwned/hexpm.ex:31 |  |
| GET | /Hex/all.zip | OSV | archive of the advisories | lib/hexpm/security/updater.ex:33 |  |
| POST | the webhook | slack | notice | lib/hexpm/slack.ex:20 |  |
| POST | /siteverify | hcaptcha | verification of the response | lib/hexpm_web/captcha.ex:23 |  |
| GET | an object | gcp.gcs | read | lib/hexpm/store/gcs.ex:22 |  |
| HEAD | an object | gcp.gcs | size | lib/hexpm/store/gcs.ex:33 |  |
| GET | an object | gcp.gcs | streamed read | lib/hexpm/store/gcs.ex:54 |  |
| PUT | an object | gcp.gcs | write of a file | lib/hexpm/store/gcs.ex:77 |  |
| PUT | an object | gcp.gcs | write | lib/hexpm/store/gcs.ex:83 |  |
| DELETE | an object | gcp.gcs | removal | lib/hexpm/store/gcs.ex:121 |  |
| GET | a bucket | gcp.gcs | listing | lib/hexpm/store/gcs.ex:165 |  |
|  |  | gcp.gce | token of the service account, through Goth | lib/hexpm/store/gcs.ex:193 |  |
|  |  | aws.s3 | listing | lib/hexpm/store/s3.ex:8 |  |
|  |  | aws.s3 | listing with prefixes | lib/hexpm/store/s3.ex:36 |  |
|  |  | aws.s3 | read | lib/hexpm/store/s3.ex:51 |  |
|  |  | aws.s3 | size | lib/hexpm/store/s3.ex:60 |  |
|  |  | aws.s3 | streamed read | lib/hexpm/store/s3.ex:74 |  |
|  |  | aws.s3 | download to a file | lib/hexpm/store/s3.ex:85 |  |
|  |  | aws.s3 | write | lib/hexpm/store/s3.ex:97 |  |
|  |  | aws.s3 | write of a file | lib/hexpm/store/s3.ex:107 |  |
|  |  | aws.s3 | removal | lib/hexpm/store/s3.ex:114 |  |
|  |  | aws.s3 | removal of many objects | lib/hexpm/store/s3.ex:123 |  |
|  |  | aws.sqs | long polling, through BroadwaySQS | lib/hexpm/hexdocs/queue.ex:16 |  |
|  |  | aws.sqs | long polling, through BroadwaySQS | lib/hexpm/preview/queue.ex:16 |  |
|  |  | sendgrid | a message of the outbox, through Swoosh | lib/hexpm/emails/outbox_worker.ex:134 |  |
|  |  | sendgrid | a message sent at once (verification and other account mail), through Swoosh | lib/hexpm/accounts/users.ex:97 |  |
|  |  | sendgrid | the typosquat candidates, through Swoosh | lib/hexpm/repository/typosquat_worker.ex:56 |  |
| POST |  | sentry | events and check-ins | lib/hexpm/sentry_client.ex:14 |  |
| POST | /api/0/organizations/hexpm/releases/ | sentry | the release, from CI | .github/workflows/main.yml:311 |  |
|  |  | github.oauth | authorization and token exchange, through Ueberauth | lib/hexpm_web/controllers/auth_controller.ex:5 |  |
|  |  | DNS | TXT lookup | lib/hexpm/accounts/organization_domains.ex:283 |  |
|  |  | stripe | confirmation of a card payment, in the browser | lib/hexpm_web/templates/dashboard/organization/components/billing_subscription.ex:314 |  |
| GET |  | DB-IP | the geolocation file, while the image is built | lib/mix/tasks/download_geoip.ex:43 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| hexpm-db/users | postgres table | priv/repo/structure.sql:1313, lib/hexpm/accounts/user.ex:9 | entità | lib/hexpm/accounts/users.ex::add, lib/hexpm/accounts/users.ex::update_profile, lib/hexpm/accounts/users.ex::delete, lib/hexpm/accounts/users.ex::tfa_enable | lib/hexpm/accounts/users.ex::get_by_username, lib/hexpm/accounts/auth.ex::password_auth |
| hexpm-db/emails | postgres table | priv/repo/structure.sql:368, lib/hexpm/accounts/email.ex:10 | entità | lib/hexpm/accounts/users.ex::add_email, lib/hexpm/accounts/users.ex::verify_email | lib/hexpm/accounts/users.ex::get_email |
| hexpm-db/user_providers | postgres table | priv/repo/structure.sql:1238, lib/hexpm/accounts/user_provider.ex:4 | entità | lib/hexpm/accounts/user_providers.ex::create, lib/hexpm/accounts/user_providers.ex::delete | lib/hexpm/accounts/user_providers.ex::get_by_provider |
| hexpm-db/keys | postgres table | priv/repo/structure.sql:438, lib/hexpm/accounts/key.ex:13 | entità | lib/hexpm/accounts/keys.ex::create, lib/hexpm/accounts/keys.ex::revoke, lib/hexpm/accounts/keys.ex::revoke_leaked | lib/hexpm/accounts/keys.ex::all, lib/hexpm/accounts/auth.ex::key_auth |
| hexpm-db/user_sessions | postgres table | priv/repo/structure.sql:1273, lib/hexpm/user_session.ex:9 | entità | lib/hexpm/user_sessions.ex::create_browser_session, lib/hexpm/user_sessions.ex::revoke | lib/hexpm/user_sessions.ex::get_browser_session_by_token, lib/hexpm/user_sessions.ex::all_for_user |
| hexpm-db/password_resets | postgres table | priv/repo/structure.sql:835, lib/hexpm/accounts/password_reset.ex:4 | entità | lib/hexpm/accounts/users.ex::password_reset_init | lib/hexpm/accounts/users.ex::password_reset_finish |
| hexpm-db/account_deletion_requests | postgres table | priv/repo/structure.sql:153, lib/hexpm/accounts/account_deletion_request.ex:4 | entità | lib/hexpm/accounts/users.ex::delete_request | lib/hexpm/accounts/users.ex::delete_confirm |
| hexpm-db/oauth_clients | postgres table | priv/repo/structure.sql:478, lib/hexpm/oauth/client.ex:10 | entità | priv/repo/seeds.exs | lib/hexpm/oauth/clients.ex::get |
| hexpm-db/authorization_codes | postgres table | priv/repo/structure.sql:224, lib/hexpm/oauth/authorization_code.ex:7 | entità | lib/hexpm/oauth/authorization_codes.ex::create_and_insert_for_user, lib/hexpm/oauth/authorization_codes.ex::consume | lib/hexpm/oauth/authorization_codes.ex::get_by_code |
| hexpm-db/device_codes | postgres table | priv/repo/structure.sql:294, lib/hexpm/oauth/device_code.ex:8 | entità | lib/hexpm/oauth/device_codes.ex::initiate_device_authorization, lib/hexpm/oauth/device_codes.ex::authorize_device | lib/hexpm/oauth/device_codes.ex::poll_device_token |
| hexpm-db/oauth_tokens | postgres table | priv/repo/structure.sql:495, lib/hexpm/oauth/token.ex:8 | entità | lib/hexpm/oauth/tokens.ex::create_session_and_token_for_user, lib/hexpm/oauth/tokens.ex::revoke, lib/hexpm/workload_identities.ex::mint_token | lib/hexpm/oauth/tokens.ex::lookup |
| hexpm-db/organizations | postgres table | priv/repo/structure.sql:555, lib/hexpm/accounts/organization.ex:8 | entità | lib/hexpm/accounts/organizations.ex::create, lib/hexpm/billing/report.ex::update, lib/hexpm/accounts/organizations.ex::delete | lib/hexpm/accounts/organizations.ex::get, lib/hexpm/billing/report.ex::organizations |
| hexpm-db/organization_users | postgres table | priv/repo/structure.sql:541, lib/hexpm/accounts/organization_user.ex:6 | entità | lib/hexpm/accounts/organizations.ex::create, lib/hexpm/accounts/organizations.ex::remove_member, lib/hexpm/accounts/organization_invitations.ex::accept | lib/hexpm/accounts/organizations.ex::get_role |
| hexpm-db/organization_invitations | postgres table | priv/repo/migrations/20260801130000_create_organization_invitations.exs:5, lib/hexpm/accounts/organization_invitation.ex:9 | entità | lib/hexpm/accounts/organization_invitations.ex::invite, lib/hexpm/accounts/organization_invitations.ex::accept | lib/hexpm/accounts/organization_invitations.ex::all_pending |
| hexpm-db/organization_recoveries | postgres table | priv/repo/migrations/20261111120000_create_organization_recoveries.exs:5, lib/hexpm/accounts/organization_recovery.ex:6 | entità | lib/hexpm/accounts/organization_recoveries.ex::start, lib/hexpm/accounts/organization_recoveries.ex::complete | lib/hexpm/accounts/organization_recoveries.ex::all_due |
| hexpm-db/organization_domains | postgres table | priv/repo/migrations/20260801140000_create_organization_domains.exs:5, lib/hexpm/accounts/organization_domain.ex:13 | entità | lib/hexpm/accounts/organization_domains.ex::add, lib/hexpm/accounts/organization_domains.ex::verify, lib/hexpm/accounts/organization_domains.ex::remove | lib/hexpm/accounts/organization_domains.ex::all |
| hexpm-db/organization_sso_connections | postgres table | priv/repo/migrations/20260722120000_create_organization_sso_tables.exs:5, lib/hexpm/accounts/sso/connection.ex:6 | entità | lib/hexpm/accounts/sso.ex::configure, lib/hexpm/accounts/sso.ex::enable | lib/hexpm/accounts/sso.ex::get_connection, lib/hexpm/accounts/sso/enforcement.ex::sweep_personal_keys |
| hexpm-db/organization_sso_sessions | postgres table | priv/repo/migrations/20260724120000_add_organization_sso_sessions.exs:5, lib/hexpm/accounts/sso/org_session.ex:6 | entità | lib/hexpm/accounts/sso.ex::establish_org_session! | lib/hexpm/accounts/sso.ex::current_org_session |
| hexpm-db/organization_scim_resources | postgres table | priv/repo/migrations/20260901140000_create_organization_scim_resources.exs:11, lib/hexpm/accounts/scim/resource.ex:17 | entità | lib/hexpm/accounts/scim.ex::create_user, lib/hexpm/accounts/scim.ex::replace_user | lib/hexpm/accounts/scim.ex::get_user |
| hexpm-db/repositories | postgres table | priv/repo/structure.sql:900, lib/hexpm/repository/repository.ex:7 | entità | lib/hexpm/accounts/organizations.ex::create | lib/hexpm/repository/repositories.ex::get |
| hexpm-db/packages | postgres table | priv/repo/structure.sql:800, lib/hexpm/repository/package.ex:10 | entità | lib/hexpm/repository/releases.ex::publish_transaction, lib/hexpm/admin_tasks.ex::remove_package_db | lib/hexpm/repository/packages.ex::search, lib/hexpm/repository/packages.ex::get, lib/hexpm/repository/registry_builder.ex::packages |
| hexpm-db/releases | postgres table | priv/repo/structure.sql:602, lib/hexpm/repository/release.ex:8 | entità | lib/hexpm/repository/releases.ex::publish_transaction, lib/hexpm/repository/releases.ex::revert, lib/hexpm/repository/releases.ex::retire | lib/hexpm/repository/releases.ex::all, lib/hexpm/repository/registry_builder.ex::packages |
| hexpm-db/release_doc_files | postgres table | priv/repo/migrations/20260921203000_create_release_doc_files.exs:5, lib/hexpm/repository/release_doc_files.ex:12 | entità | lib/hexpm/repository/releases.ex::put_doc_files | lib/hexpm/repository/releases.ex::doc_files |
| hexpm-db/requirements | postgres table | priv/repo/structure.sql:970, lib/hexpm/repository/requirement.ex:9 | entità | lib/hexpm/repository/releases.ex::publish_transaction | lib/hexpm/repository/registry_builder.ex::packages |
| hexpm-db/package_owners | postgres table | priv/repo/structure.sql:667, lib/hexpm/repository/package_owner.ex:4 | entità | lib/hexpm/repository/owners.ex::add, lib/hexpm/repository/owners.ex::update_level, lib/hexpm/repository/owners.ex::remove | lib/hexpm/repository/owners.ex::all |
| hexpm-db/package_dependants | postgres table | priv/repo/structure.sql:571, lib/hexpm/repository/package_dependant.ex:4 | entità | lib/hexpm/repository/package_dependants.ex::backfill | lib/hexpm/repository/packages.ex::dependants |
| hexpm-db/staged_releases | postgres table | priv/repo/migrations/20261025120000_create_staged_releases.exs:24, lib/hexpm/repository/staged_release.ex:4 | entità | lib/hexpm/repository/staged_releases.ex::stage, lib/hexpm/repository/staged_releases.ex::reject, lib/hexpm/repository/staged_releases.ex::expire | lib/hexpm/repository/staged_releases.ex::get, lib/hexpm/repository/staged_releases.ex::for_user |
| hexpm-db/downloads | postgres table, with two materialized views | priv/repo/structure.sql:335, lib/hexpm/repository/download.ex:6 | entità | lib/hexpm/repository/downloads_worker.ex::do_run | lib/hexpm/repository/downloads.ex |
| hexpm-db/installs | postgres table | priv/repo/structure.sql:407, lib/hexpm/repository/install.ex:4 | entità | lib/hexpm/admin_tasks.ex::add_install | lib/hexpm/repository/installs.ex::all |
| hexpm-db/policies | postgres table | priv/repo/migrations/20260521120000_add_policies.exs:5, lib/hexpm/repository/policy.ex:29 | entità | lib/hexpm/repository/policies.ex::create, lib/hexpm/repository/policies.ex::update, lib/hexpm/repository/policies.ex::delete | lib/hexpm/repository/policies.ex::all |
| hexpm-db/workload_identities | postgres table, created as trusted_publishers and renamed | priv/repo/migrations/20260926140000_add_trusted_publishers.exs:10, priv/repo/migrations/20261005110000_rename_trusted_publishers_to_workload_identities.exs:12, lib/hexpm/workload_identities/workload_identity.ex:14 | entità | lib/hexpm/workload_identities.ex::create, lib/hexpm/workload_identities.ex::update, lib/hexpm/workload_identities.ex::delete | lib/hexpm/workload_identities.ex::list, lib/hexpm/workload_identities.ex::find_identity |
| hexpm-db/security_advisories | postgres table | priv/repo/structure.sql:1076, lib/hexpm/security/advisory.ex:12 | entità | lib/hexpm/security/advisories.ex::upsert | lib/hexpm/security/advisories.ex::all |
| hexpm-db/secret_scans | postgres table | priv/repo/migrations/20260802170000_create_secret_scans.exs:7, lib/hexpm/secret_scan/scan.ex:6 | entità | lib/hexpm/secret_scan/secret_scan.ex::run | lib/hexpm/secret_scan/secret_scan.ex::scanned? |
| hexpm-db/secret_findings | postgres table | priv/repo/migrations/20260802170000_create_secret_scans.exs:23, lib/hexpm/secret_scan/finding.ex:14 | entità | lib/hexpm/secret_scan/secret_scan.ex::do_insert_findings | lib/hexpm/secret_scan/secret_scan.ex::findings |
| hexpm-db/package_reports | postgres table | priv/repo/migrations/20260810130000_create_package_reports.exs:5, lib/hexpm/package_reports/report.ex:4 | entità | lib/hexpm/package_reports.ex::insert_report, lib/hexpm/package_reports.ex::update_report |  |
| hexpm-db/varsel_disclosures | postgres table | priv/repo/migrations/20261003120000_create_varsel_disclosures.exs:5, lib/hexpm/package_reports/disclosure.ex:11 | entità | lib/hexpm/package_reports.ex::record_disclosure | lib/hexpm/package_reports.ex::notify_erasure |
| hexpm-db/audit_logs | postgres table | priv/repo/structure.sql:185, lib/hexpm/accounts/audit_log.ex:4 | entità | lib/hexpm/accounts/audit_log.ex::audit | lib/hexpm/accounts/audit_logs.ex::all_by |
| hexpm-db/admin_audit_logs | postgres table | priv/repo/migrations/20261110120000_create_admin_audit_logs.exs:5, lib/hexpm/admin_tasks/audit_log.ex:20 | entità | lib/hexpm/admin_tasks.ex::audited | lib/hexpm/admin_tasks.ex::audit_logs |
| hexpm-db/email_outbox_entries | postgres table | priv/repo/migrations/20260722121000_create_email_outbox.exs:5, lib/hexpm/emails/outbox_entry.ex:4 | entità | lib/hexpm/emails/outbox.ex::insert!, lib/hexpm/emails/outbox_worker.ex::perform_entry | lib/hexpm/emails/outbox_worker.ex::locked_entry, lib/hexpm/emails/outbox_reconciler.ex::perform |
| hexpm-db/oban_jobs | postgres table of Oban | priv/repo/migrations/20260711120000_add_oban_jobs.exs, config/config.exs:72 | coda | lib/hexpm/cdn/cdn.ex::purge, lib/hexpm/diff.ex::insert_job, lib/hexpm/repository/registry_worker.ex::insert, lib/hexpm/hexdocs/queue.ex::insert_jobs, lib/hexpm/preview/queue.ex::insert_jobs, lib/hexpm/emails/outbox_worker.ex::enqueue! | lib/hexpm/diff.ex::job_status, lib/hexpm/oban/pruner.ex::prune_jobs |
| hexpm-db/short_urls | postgres table | priv/repo/structure.sql:1207, lib/hexpm/short_urls/short_url.ex:34 | entità | lib/hexpm/short_urls/short_urls.ex::add | lib/hexpm/short_urls/short_urls.ex::get |
| hexpm-db/blocked_addresses | postgres table | priv/repo/structure.sql:263, lib/hexpm/block_address/entry.ex:5 | entità |  | lib/hexpm/block_address/block_address.ex::reload |
| hexpm-db/rate_limits | postgres table | priv/repo/migrations/20261016120000_create_rate_limits.exs:5, lib/hexpm/rate_limit.ex:6 | entità | lib/hexpm/rate_limits.ex::increment | lib/hexpm/rate_limits.ex::increment |
| buckets/repo_bucket | bucket: S3 in production, local folder in dev and hex, memory in test | config/config.exs:11, config/runtime.exs:66, config/test.exs:5 | entità | lib/hexpm/repository/assets.ex::push_release, lib/hexpm/repository/assets.ex::push_docs, lib/hexpm/repository/storage.ex::put_object, lib/hexpm/repository/staged_releases.ex::stage | lib/hexpm/hexdocs/hexdocs.ex::download_and_unpack!, lib/hexpm/preview/bucket.ex::get_tarball_to_file, lib/hexpm/diff/generator.ex::download, lib/hexpm_web/controllers/test_controller.ex::names |
| buckets/docs_bucket | bucket | config/config.exs:14, config/runtime.exs:72, config/test.exs:8 | entità | lib/hexpm/hexdocs/bucket.ex::upload_versioned, lib/hexpm/repository/org_names_publisher.ex::publish | lib/hexpm/hexdocs/bucket.ex::delete |
| buckets/docs_private_bucket | bucket, Cloud Storage in production | config/config.exs:15, config/runtime.exs:235 | entità | lib/hexpm/hexdocs/bucket.ex::upload_versioned | lib/hexpm/hexdocs/bucket.ex::delete |
| buckets/preview_bucket | bucket | config/config.exs:16, config/runtime.exs:73 | entità | lib/hexpm/preview/bucket.ex::put_files | lib/hexpm/preview/bucket.ex::get_file, lib/hexpm/preview/bucket.ex::get_file_list |
| buckets/diff_bucket | bucket | config/config.exs:17, config/runtime.exs:74 | entità | lib/hexpm/diff/cache.ex::put_metadata!, lib/hexpm/diff/cache.ex::put_piece! | lib/hexpm/diff/cache.ex::fetch |
| buckets/logs_bucket | bucket, written by the CDN | config/config.exs:12, config/runtime.exs:67 | entità |  | lib/hexpm/repository/downloads_worker.ex::process_key |
| buckets/audit_bucket | bucket | config/config.exs:13, config/runtime.exs:71 | entità | lib/hexpm/purge_expired_records.ex:409 |  |
| buckets/deletions_bucket | bucket, read by a backup outside the repository | config/config.exs:18, config/runtime.exs:75 | entità | lib/hexpm/backups.ex::delete_organization |  |
| buckets/access_logs_private_bucket | bucket, written outside the repository | config/config.exs:19, config/runtime.exs:76 | entità | lib/hexpm/accounts/private_access_logs_sweep.ex::run | lib/hexpm/accounts/private_access_logs_sweep.ex::run |
| local store | folder of every bucket in dev and hex | config/dev.exs:38 | filesystem | lib/hexpm/store/local.ex::put, lib/hexpm/store/local.ex::put_file | lib/hexpm/store/local.ex::get |
| session cookie | signed and encrypted browser cookie | lib/hexpm_web/endpoint.ex:7 | entità | lib/hexpm_web/controllers/controller_helpers.ex::start_session_internal | lib/hexpm_web/router.ex::fetch_session |
| ets/cache | in-memory table, web nodes only | lib/hexpm/cache.ex:5 | entità | lib/hexpm/cache.ex::fetch | lib/hexpm/cache.ex::fetch |
| ets/throttles | in-memory table of PlugAttack | lib/hexpm/application.ex:260 | entità | lib/hexpm_web/plugs/attack.ex::user_throttle | lib/hexpm_web/plugs/attack.ex::user_throttle |
| geoip file | MMDB file, written while the image is built | config/runtime.exs:172 | filesystem | lib/mix/tasks/download_geoip.ex::run | lib/hexpm/geo/geolix.ex:15 |
| billing token file | file named by a variable, written outside the repository | config/runtime.exs:92 | filesystem |  | lib/hexpm/billing/hexpm.ex::auth_headers |

## 13. Configuration

| kind | declared_in | key | reads | value |
| --- | --- | --- | --- | --- |
|  |  | HEXPM_MODE | config/runtime.exs:57, lib/hexpm/application.ex:36 |  |
|  |  | HEXPM_DATABASE_URL | lib/hexpm/repo.ex:130, lib/hexpm/repo.ex:79 |  |
|  | config/config.exs:11 | HEXPM_REPO_BUCKET | config/runtime.exs:66 |  |
|  | config/config.exs:14 | HEXPM_DOCS_BUCKET | config/runtime.exs:72 |  |
|  | config/config.exs:15 | HEXPM_DOCS_PRIVATE_BUCKET | config/runtime.exs:235 |  |
|  | config/config.exs:33 | HEXPM_PREVIEW_QUEUE_ID | config/runtime.exs:236 |  |
|  | config/config.exs:29 | HEXPM_DOCS_QUEUE_ID | config/runtime.exs:237 |  |
|  |  | HEXPM_DOCS_TYPESENSE_URL | config/runtime.exs:238 |  |
|  | config/dev.exs:47, config/test.exs:47 | HEXPM_BILLING_URL | config/runtime.exs:93 |  |
|  | config/config.exs:64 | HEXPM_VARSEL_REPORT_URL | config/runtime.exs:105 |  |
|  | config/hex.exs:18 | HEXPM_CDN_URL | config/runtime.exs:86 |  |
|  |  | HEXPM_HOST | config/runtime.exs:94, config/runtime.exs:204 |  |
|  | config/dev.exs:64 | HEXPM_PORT | config/runtime.exs:198 |  |
|  | config/dev.exs:117 | HEXPM_METRICS_PORT | config/runtime.exs:186 |  |
| implementation of a behaviour, by environment | config/config.exs:45, config/prod.exs:4 | billing_impl | lib/hexpm/billing/billing.ex:4 | Hexpm.Billing.Local, Hexpm.Billing.Hexpm in production |
| implementation of a behaviour, by environment | config/config.exs:26, config/prod.exs:5 | cdn_impl | lib/hexpm/cdn/cdn.ex:40 | Hexpm.CDN.Local, Hexpm.CDN.Fastly in production |
| implementation of a behaviour, by environment | config/config.exs:27, config/prod.exs:7 | hexdocs_search_impl | lib/hexpm/hexdocs/search.ex:78 | Local, Typesense in production |
| producer of the queue, by environment | config/config.exs:30, config/prod.exs:8 | hexdocs_queue_producer | lib/hexpm/hexdocs/queue.ex:8 | Broadway.DummyProducer, BroadwaySQS.Producer in production |
| producer of the queue, by environment | config/config.exs:34, config/prod.exs:10 | preview_queue_producer | lib/hexpm/preview/queue.ex:8 | Broadway.DummyProducer, BroadwaySQS.Producer in production |
| adapter, by environment | config/config.exs:149, config/dev.exs:113, config/hex.exs:39, config/test.exs:78 | Hexpm.Emails.Mailer adapter | lib/hexpm/emails/mailer.ex:2 | Sendgrid, Local in dev and hex, Test in test |
| off, beta or enabled per feature | config/runtime.exs:33 | feature_flags | lib/hexpm/feature_flags.ex |  |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | also_in | needs | in_daodan | before | note | runner | scope | shell | env | from_docs | configured_in | port | port_in | ports | surface | interactive |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | hexpm |  |  | . | mix, deps.get | ci | dichiarato | .github/workflows/main.yml:60 | mix deps.get | Installs the dependencies. | .github/workflows/main.yml:126 | `{"tools": [{"name": "erlang and elixir", "at": ".github/workflows/main.yml:44"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | hexpm |  |  | . | mix, compile, --warnings-as-errors | ci | dichiarato | .github/workflows/main.yml:63 | mix compile --warnings-as-errors | Compiles and fails on a warning. |  |  | not measured | `[{"root": ".", "argv": ["mix", "deps.get"], "declared_in": ".github/workflows/main.yml:60"}]` |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | hexpm |  |  | . | mix, compile | ci | dichiarato | .github/workflows/main.yml:129 | mix compile | Compiles for the tests. |  | `{"env": [{"name": "MIX_ENV", "at": ".github/workflows/main.yml:91"}]}` | not measured | `[{"root": ".", "argv": ["mix", "deps.get"], "declared_in": ".github/workflows/main.yml:126"}]` |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | hexpm |  |  | . | mix, ecto.setup | ci | dichiarato | .github/workflows/main.yml:81 | mix ecto.setup | Recreates the development database and seeds it. |  | `{"services": [{"name": "postgres", "at": ".github/workflows/main.yml:29"}]}` | not measured | `[{"root": ".", "argv": ["mix", "deps.get"], "declared_in": ".github/workflows/main.yml:60"}, {"root": ".", "argv": ["mix", "compile", "--warnings-as-errors"], "declared_in": ".github/workflows/main.yml:63"}]` | It drops the development database first (mix.exs:186). |  |  |  |  |  |  |  |  |  |  |  |
| tests | hexpm |  |  | . | mix, test | ci | dichiarato | .github/workflows/main.yml:141 | mix test | Runs the whole ExUnit suite. |  | `{"services": [{"name": "postgres", "at": ".github/workflows/main.yml:95"}], "env": [{"name": "MIX_ENV", "at": ".github/workflows/main.yml:91"}]}` | not measured | `[{"root": ".", "argv": ["mix", "deps.get"], "declared_in": ".github/workflows/main.yml:126"}, {"root": ".", "argv": ["mix", "compile"], "declared_in": ".github/workflows/main.yml:129"}]` | Most tests read and write the test database; the external services are mocks. | ExUnit | unit |  |  |  |  |  |  |  |  |  |
| prepares | hexpm |  |  | . | git, clone, https://github.com/hexpm/hex, hex, -b, ${{ matrix.hex-version }}, --depth, 1 | ci | dichiarato | .github/workflows/main.yml:202 | git clone https://github.com/hexpm/hex | Clones the Hex client, whose suite tests this server. |  |  | not measured |  |  |  |  | yes |  |  |  |  |  |  |  |  |
| prepares | hexpm |  |  | . | cd, hex, &&, mix, deps.get, &&, MIX_ENV=test, mix, deps.compile, &&, cd, .. | ci | dichiarato | .github/workflows/main.yml:215 | cd hex && mix deps.get | Installs the dependencies of the Hex client. |  |  | not measured | `[{"root": ".", "argv": ["git", "clone", "https://github.com/hexpm/hex", "hex", "-b", "${{ matrix.hex-version }}", "--depth", "1"], "declared_in": ".github/workflows/main.yml:202"}]` |  |  |  | yes |  |  |  |  |  |  |  |  |
| tests | hexpm |  |  | . | cd, hex, &&, mix, test, --include, integration, &&, cd, .. | ci | dichiarato | .github/workflows/main.yml:234 | mix test --include integration | Runs the suite of the Hex client against this server. |  | `{"services": [{"name": "postgres", "at": ".github/workflows/main.yml:151"}], "env": [{"name": "HEXPM_PATH", "at": ".github/workflows/main.yml:175"}, {"name": "MIX_OS_CONCURRENCY_LOCK", "at": ".github/workflows/main.yml:233"}]}` | not measured | `[{"root": ".", "argv": ["git", "clone", "https://github.com/hexpm/hex", "hex", "-b", "${{ matrix.hex-version }}", "--depth", "1"], "declared_in": ".github/workflows/main.yml:202"}, {"root": ".", "argv": ["cd", "hex", "&&", "mix", "deps.get", "&&", "MIX_ENV=test", "mix", "deps.compile", "&&", "cd", ".."], "declared_in": ".github/workflows/main.yml:215"}]` | The client's suite fetches this project's dependencies, compiles it with MIX_ENV=hex and starts it itself (.github/workflows/main.yml:188). | ExUnit | integration | yes |  |  |  |  |  |  |  |  |
| prepares | hexpm |  |  | . | mix, setup | project | dichiarato | mix.exs:178 | setup: [ | Alias that installs the dependencies, recreates the database, seeds it and installs the assets' tools. |  | `{"services": [{"name": "postgres", "at": "config/dev.exs:110"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | hexpm |  | mix.exs:178 | . | mix, deps.get | project | dichiarato | mix.exs:179 | deps.get | Installs the dependencies. | Dockerfile:28 |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | hexpm |  | mix.exs:178 | . | mix, ecto.setup | project | dichiarato | mix.exs:185 | "ecto.setup": [ | Alias that recreates and seeds the database. |  | `{"services": [{"name": "postgres", "at": "config/dev.exs:110"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | hexpm |  | mix.exs:185 | . | mix, ecto.reset | project | dichiarato | mix.exs:186 | "ecto.reset": [ | Alias that drops, creates, loads and migrates the database. |  | `{"services": [{"name": "postgres", "at": "config/dev.exs:110"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | hexpm |  | mix.exs:186 | . | mix, ecto.drop | project | dichiarato | mix.exs:186 | ecto.drop | Drops the database. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | hexpm |  | mix.exs:186 | . | mix, ecto.create | project | dichiarato | mix.exs:186 | ecto.create | Creates the database. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | hexpm |  | mix.exs:186 | . | mix, ecto.load | project | dichiarato | mix.exs:186 | ecto.load | Loads the schema dump. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | hexpm |  | mix.exs:186 | . | mix, ecto.migrate | project | dichiarato | mix.exs:186 | ecto.migrate | Applies the migrations after the dump. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | hexpm |  | mix.exs:185 | . | mix, run, priv/repo/seeds.exs | project | dichiarato | mix.exs:185 | run priv/repo/seeds.exs | Writes the sample accounts, packages and registry files. |  | `{"services": [{"name": "postgres", "at": "config/dev.exs:110"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | hexpm |  | mix.exs:178 | . | mix, esbuild.install | project | dichiarato | mix.exs:181 | esbuild.install | Downloads esbuild. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | hexpm |  | mix.exs:178 | . | mix, tailwind.install | project | dichiarato | mix.exs:182 | tailwind.install | Downloads Tailwind. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | hexpm |  | mix.exs:178 | . | mix, generate_lumis_css | project | dichiarato | mix.exs:183 | generate_lumis_css | Generates the style sheet of the highlighter. | mix.exs:188 |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | hexpm |  |  | . | mix, test | project | dichiarato | mix.exs:193 | test: [ | Alias that prepares the test database and runs the suite. |  | `{"services": [{"name": "postgres", "at": "config/test.exs:92"}]}` | not measured |  |  | ExUnit | unit |  |  |  |  |  |  |  |  |  |
| prepares | hexpm |  | mix.exs:193 | . | mix, ecto.create, --quiet | project | dichiarato | mix.exs:193 | ecto.create --quiet | Creates the test database. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | hexpm |  | mix.exs:193 | . | mix, ecto.load, --skip-if-loaded | project | dichiarato | mix.exs:193 | ecto.load --skip-if-loaded | Loads the schema dump into the test database. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | hexpm |  | mix.exs:193 | . | mix, ecto.migrate | project | dichiarato | mix.exs:193 | "ecto.migrate" | Applies the migrations to the test database. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | hexpm |  |  | . | mix, assets.deploy | project | dichiarato | mix.exs:187 | "assets.deploy": [ | Alias that builds and digests the assets. | Dockerfile:51 |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | hexpm |  | mix.exs:187 | . | mix, esbuild, hexpm, --minify | project | dichiarato | mix.exs:189 | esbuild hexpm --minify | Bundles the JavaScript. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | hexpm |  | mix.exs:187 | . | mix, tailwind, default, --minify | project | dichiarato | mix.exs:190 | tailwind default --minify | Builds the style sheet. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | hexpm |  | mix.exs:187 | . | mix, phx.digest | project | dichiarato | mix.exs:191 | phx.digest | Digests the static files. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | hexpm |  |  | . | mix, local.hex, --force, &&, mix, local.rebar, --force | project | dichiarato | Dockerfile:20 | mix local.hex --force | Installs Hex and rebar in the image. |  |  | not measured |  |  |  |  | yes |  |  |  |  |  |  |  |  |
| builds | hexpm |  |  | . | mix, deps.compile | project | dichiarato | Dockerfile:40 | mix deps.compile | Compiles the dependencies in the image. |  | `{"env": [{"name": "MIX_ENV", "at": "Dockerfile:24"}]}` | not measured |  |  |  |  |  | `{"MIX_OS_DEPS_COMPILE_PARTITION_COUNT": "$PARTITIONS"}` |  |  |  |  |  |  |  |
| prepares | hexpm |  |  | . | mix, do, esbuild.install, --if-missing, +, tailwind.install, --if-missing | project | dichiarato | Dockerfile:45 | esbuild.install --if-missing | Downloads esbuild and Tailwind in the image. |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | hexpm |  |  | . | mix, compile | project | dichiarato | Dockerfile:52 | mix compile | Compiles the project in the image. |  | `{"env": [{"name": "MIX_ENV", "at": "Dockerfile:24"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | hexpm |  |  | . | mix, download_geoip${GEOIP_MONTH:+, --month, ${GEOIP_MONTH}} | project | dichiarato | Dockerfile:61 | mix download_geoip | Downloads the geolocation database into the release. |  | `{"env": [{"name": "GEOIP_MONTH", "at": "Dockerfile:60"}]}` | not measured |  |  |  |  | yes |  |  |  |  |  |  |  |  |
| prepares | hexpm |  |  | . | mix, download_geoip | project | dichiarato | README.md:111 | mix download_geoip | Downloads the geolocation database for a deployment without the image. |  |  | not measured |  |  |  |  |  |  | yes | lib/mix/tasks/download_geoip.ex:23 |  |  |  |  |  |
| builds | hexpm |  |  | . | mix, do, sentry.package_source_code, +, release | project | dichiarato | Dockerfile:66 | sentry.package_source_code + release | Builds the release. |  | `{"env": [{"name": "MIX_ENV", "at": "Dockerfile:24"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | hexpm |  |  | . | docker-compose, up, -d, db | project | dichiarato | README.md:40 | docker-compose up -d db | Starts PostgreSQL for development. |  | `{"tools": [{"name": "docker-compose", "at": "README.md:40"}]}` | not measured |  |  |  |  |  |  | yes | docker-compose.yaml:2 |  |  |  |  |  |
| prepares | hexpm |  |  | . | mix, do, ecto.create, +, ecto.migrate | project | dichiarato | README.md:46 | mix do ecto.create + ecto.migrate | Creates and migrates the development database. |  |  | not measured |  | The alias of mix.exs loads the dump before migrating; whether the migrations alone build the database was not established. |  |  |  |  | yes |  |  |  |  |  |  |
| starts | hexpm | Website |  | . | mix, phx.server | project | dichiarato | README.md:82 | mix phx.server | Starts the website, the API and the jobs for development, with the asset watchers. |  | `{"services": [{"name": "postgres", "at": "config/dev.exs:110"}], "commands": [{"name": "mix setup", "at": "README.md:15"}]}` | not measured | `[{"root": ".", "argv": ["docker-compose", "up", "-d", "db"], "declared_in": "README.md:40"}, {"root": ".", "argv": ["mix", "setup"], "declared_in": "README.md:15"}]` | The README frame answers on readme.localhost:4000. In development the process runs both the web and the worker parts; billing, CDN, search and queues are local doubles, and the job schedules are off. |  |  |  |  | yes | config/dev.exs:63 | 4000 | config/dev.exs:64 | `[{"service": "website and API", "port": 4000, "port_in": "config/dev.exs:64"}, {"service": "metrics", "port": 9568, "port_in": "config/dev.exs:117"}]` | web |  |
| starts | hexpm | Website |  | . | iex, -S, mix, phx.server | project | dichiarato | README.md:79 | iex -S mix phx.server | Starts the same server with a console. | README.md:17 | `{"services": [{"name": "postgres", "at": "config/dev.exs:110"}], "commands": [{"name": "mix setup", "at": "README.md:15"}]}` | not measured |  |  |  |  |  |  | yes | config/dev.exs:63 | 4000 | config/dev.exs:64 |  | web | yes |
| starts | hexpm | Website |  | . | bin/hexpm, start | convention | dichiarato | mix.exs:199 | hexpm: [ | Starts the web part of the production release. |  | `{"services": [{"name": "postgres", "at": "lib/hexpm/repo.ex:130"}], "commands": [{"name": "mix release", "at": "Dockerfile:66"}], "env": [{"name": "HEXPM_DATABASE_URL", "at": "lib/hexpm/repo.ex:130"}, {"name": "COOKIE", "at": "rel/env.sh.eex:10"}, {"name": "POD_IP", "at": "rel/env.sh.eex:11"}, {"name": "POD_NAMESPACE", "at": "rel/env.sh.eex:13"}, {"name": "HEXPM_SECRET", "at": "config/runtime.exs:64"}, {"name": "HEXPM_SIGNING_KEY", "at": "config/runtime.exs:65"}, {"name": "HEXPM_REPO_BUCKET", "at": "config/runtime.exs:66"}, {"name": "HEXPM_LOGS_BUCKET", "at": "config/runtime.exs:67"}, {"name": "HEXPM_ENV", "at": "config/runtime.exs:70"}, {"name": "HEXPM_AUDIT_BUCKET", "at": "config/runtime.exs:71"}, {"name": "HEXPM_DOCS_BUCKET", "at": "config/runtime.exs:72"}, {"name": "HEXPM_PREVIEW_BUCKET", "at": "config/runtime.exs:73"}, {"name": "HEXPM_DIFF_BUCKET", "at": "config/runtime.exs:74"}, {"name": "HEXPM_DELETIONS_BUCKET", "at": "config/runtime.exs:75"}, {"name": "HEXPM_ACCESS_LOGS_PRIVATE_BUCKET", "at": "config/runtime.exs:76"}, {"name": "HEXPM_DIFF_CACHE_VERSION", "at": "config/runtime.exs:85"}, {"name": "HEXPM_CDN_URL", "at": "config/runtime.exs:86"}, {"name": "HEXPM_DOCS_URL", "at": "config/runtime.exs:87"}, {"name": "HEXPM_PRIVATE_DOCS_URL", "at": "config/runtime.exs:88"}, {"name": "HEXPM_FASTLY_KEY", "at": "config/runtime.exs:89"}, {"name": "HEXPM_FASTLY_HEXREPO", "at": "config/runtime.exs:90"}, {"name": "HEXPM_JWT_SIGNING_KEY", "at": "config/runtime.exs:91"}, {"name": "HEXPM_BILLING_TOKEN_PATH", "at": "config/runtime.exs:92"}, {"name": "HEXPM_BILLING_URL", "at": "config/runtime.exs:93"}, {"name": "HEXPM_HOST", "at": "config/runtime.exs:94"}, {"name": "HEXPM_DASHBOARD_USER", "at": "config/runtime.exs:95"}, {"name": "HEXPM_DASHBOARD_PASSWORD", "at": "config/runtime.exs:96"}, {"name": "HEXPM_IMG_URL", "at": "config/runtime.exs:97"}, {"name": "HEXPM_IMG_PROXY_SECRET", "at": "config/runtime.exs:98"}, {"name": "HEXPM_LOAD_BALANCER_SECRET", "at": "config/runtime.exs:99"}, {"name": "HEXPM_README_HOST", "at": "config/runtime.exs:100"}, {"name": "HEXPM_README_URL", "at": "config/runtime.exs:101"}, {"name": "HEXPM_VARSEL_REPORT_URL", "at": "config/runtime.exs:105"}, {"name": "HEXPM_VARSEL_JWT_AUDIENCE", "at": "config/runtime.exs:106"}, {"name": "HEXPM_VARSEL_ERASURE_URL", "at": "config/runtime.exs:107"}, {"name": "HEXPM_VARSEL_SIGNING_KEY", "at": "config/runtime.exs:108"}, {"name": "HEXPM_VARSEL_KEY_ID", "at": "config/runtime.exs:109"}, {"name": "HEXPM_VARSEL_JWKS", "at": "config/runtime.exs:110"}, {"name": "HEXPM_WORKLOAD_IDENTITY_AUDIENCE", "at": "config/runtime.exs:113"}, {"name": "HEXPM_HCAPTCHA_SITEKEY", "at": "config/runtime.exs:116"}, {"name": "HEXPM_HCAPTCHA_SECRET", "at": "config/runtime.exs:117"}, {"name": "HEXPM_GITHUB_CLIENT_ID", "at": "config/runtime.exs:120"}, {"name": "HEXPM_GITHUB_CLIENT_SECRET", "at": "config/runtime.exs:121"}, {"name": "HEXPM_AWS_ACCESS_KEY_ID", "at": "config/runtime.exs:124"}, {"name": "HEXPM_AWS_ACCESS_KEY_SECRET", "at": "config/runtime.exs:125"}, {"name": "HEXPM_SENTRY_DSN", "at": "config/runtime.exs:146"}, {"name": "HEXPM_EMAIL_HOST", "at": "config/runtime.exs:152"}, {"name": "HEXPM_LEVENSHTEIN_THRESHOLD", "at": "config/runtime.exs:153"}, {"name": "HEXPM_SENDGRID_API_KEY", "at": "config/runtime.exs:155"}, {"name": "HEXPM_SECRET_KEY_BASE", "at": "config/runtime.exs:205"}, {"name": "HEXPM_LIVE_VIEW_SIGNING_SALT", "at": "config/runtime.exs:206"}, {"name": "BEAM_PORT", "at": "config/runtime.exs:220"}, {"name": "HEXPM_PORT", "at": "config/runtime.exs:198"}]}` | not measured |  | bin/hexpm exists only inside the release (in the image, its root is /app, Dockerfile:80). The image declares no command (Dockerfile); start is the own command of a Mix release. Without HEXPM_PORT the server is off (config/runtime.exs:214). The release reads an access token from Google's metadata server (lib/hexpm/application.ex:273), so it starts in full only there. |  |  |  |  |  |  |  |  |  | web |  |

## 15. Commands proposed where the project declares none

| kind | unit | root | argv | source | grade | what | why | env | rests_on | port | needs | note | in_daodan | whole_system | port_in | surface | before |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | hexpm | . | bin/hexpm, start | proposal | proposto | Starts the worker part of the production release: queues, schedules and queue consumers. | The release has its own start command, and the code starts the worker part when HEXPM_MODE is worker; no file writes the two together. | `{"HEXPM_MODE": "worker"}` | mix.exs:199, config/runtime.exs:59, lib/hexpm/application.ex:39 |  | `{"services": [{"name": "postgres", "at": "lib/hexpm/repo.ex:130"}], "commands": [{"name": "mix release", "at": "Dockerfile:66"}], "env": [{"name": "HEXPM_MODE", "at": "config/runtime.exs:57"}, {"name": "HEXPM_OBAN_PERIODIC_CONCURRENCY", "at": "config/runtime.exs:227"}, {"name": "HEXPM_OBAN_HEAVY_CONCURRENCY", "at": "config/runtime.exs:228"}, {"name": "HEXPM_OBAN_REGISTRY_CONCURRENCY", "at": "config/runtime.exs:229"}, {"name": "HEXPM_OBAN_PURGE_CONCURRENCY", "at": "config/runtime.exs:230"}, {"name": "HEXPM_OBAN_EMAIL_CONCURRENCY", "at": "config/runtime.exs:231"}, {"name": "HEXPM_DOCS_PRIVATE_BUCKET", "at": "config/runtime.exs:235"}, {"name": "HEXPM_PREVIEW_QUEUE_ID", "at": "config/runtime.exs:236"}, {"name": "HEXPM_DOCS_QUEUE_ID", "at": "config/runtime.exs:237"}, {"name": "HEXPM_DOCS_TYPESENSE_URL", "at": "config/runtime.exs:238"}, {"name": "HEXPM_DOCS_TYPESENSE_API_KEY", "at": "config/runtime.exs:239"}, {"name": "HEXPM_DOCS_TYPESENSE_COLLECTION", "at": "config/runtime.exs:240"}, {"name": "HEXPM_DOCS_GITHUB_USER", "at": "config/runtime.exs:241"}, {"name": "HEXPM_DOCS_GITHUB_TOKEN", "at": "config/runtime.exs:242"}, {"name": "HEXPM_FASTLY_DOCS_KEY", "at": "config/runtime.exs:243"}, {"name": "HEXPM_FASTLY_DOCS", "at": "config/runtime.exs:244"}, {"name": "HEXPM_FASTLY_PRIVATE_DOCS", "at": "config/runtime.exs:245"}]}` | It also needs every variable of the web start that config/runtime.exs reads between lines 63 and 155, and the database's and the node's. | not measured |  |  |  |  |
| starts |  | . | mix, phx.server | proposal | proposto | Starts the whole system for local use. | No file starts the database and the server together: compose has only the database, the alias prepares it, and in development one process runs both the web and the worker parts. |  | docker-compose.yaml:2, mix.exs:178, config/dev.exs:64, lib/hexpm/application.ex:46 | 4000 | `{"tools": [{"name": "docker-compose", "at": "README.md:40"}, {"name": "elixir", "at": "mix.exs:8"}]}` | Hex billing and the external services stay out: development has local doubles. | not measured | yes | config/dev.exs:64 | web | `[{"root": ".", "argv": ["docker-compose", "up", "-d", "db"], "declared_in": "README.md:40"}, {"root": ".", "argv": ["mix", "setup"], "declared_in": "mix.exs:178"}]` |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MIX_ENV | Environment of Mix: dev by default, test, hex or prod. | no | hexpm | tests, starts, builds | mix.exs:9 | no |  | `[{"where": "ci", "at": ".github/workflows/main.yml:91", "how": "literal"}, {"where": "dockerfile", "at": "Dockerfile:24", "how": "literal"}]` |  |
| MIX_OS_DEPS_COMPILE_PARTITION_COUNT | Processes that compile the dependencies, read by Mix. | no | hexpm | builds | .envrc:5 | no |  | `[{"where": "ci", "at": ".github/workflows/main.yml:13", "how": "literal"}, {"where": "dockerfile", "at": "Dockerfile:40", "how": "reference"}, {"where": "script", "at": ".envrc:18", "how": "reference"}]` |  |
| MIX_OS_CONCURRENCY_LOCK | Turns off the lock of Mix in the Hex client's suite. | no |  | tests | .github/workflows/main.yml:233 | no |  | `[{"where": "ci", "at": ".github/workflows/main.yml:233", "how": "literal"}]` |  |
| HEXPM_PATH | Where the Hex client's suite finds this project; read in the client's repository. | no |  | tests | .github/workflows/main.yml:175 | yes |  | `[{"where": "ci", "at": ".github/workflows/main.yml:175", "how": "literal"}]` |  |
| HEX_CORE_PATH | Local folder of the hex_core dependency in place of the repository. | no | hexpm | prepares, builds | mix.exs:167 | no | mix.exs:172 |  |  |
| HEXPM_DEV_DEBUG_ERRORS | Development only: shows the debug error pages. | no | hexpm | starts | config/dev.exs:4 | no | config/dev.exs:4 |  |  |
| HEXPM_DEV_LOG_LEVEL | Development only: level of the log. | no | hexpm | starts | config/dev.exs:11 | no | config/dev.exs:11 |  |  |
| HEXPM_LOCAL_STORE_DIR | Development only: folder that stands for the buckets. | no | hexpm | starts, prepares | config/dev.exs:38 | no | config/dev.exs:38 |  |  |
| HEXPM_FORCE_STAGED_PUBLISHING | Requires a person's approval for every publication. | no | hexpm | starts | config/runtime.exs:22 | no | config/runtime.exs:22 |  |  |
| HEXPM_SSO_MODE | Off, beta or enabled: enabled by default in development, off elsewhere. | no | hexpm | starts | config/runtime.exs:35 | no | config/runtime.exs:35 |  | single sign-on of organizations |
| HEXPM_SSO_BETA_ORGANIZATIONS | Organizations of the single sign-on beta. | no | hexpm | starts | config/runtime.exs:36 | no | config/runtime.exs:13 |  |  |
| HEXPM_ORGANIZATION_TFA_MODE | Off, beta or enabled. | no | hexpm | starts | config/runtime.exs:39 | no | config/runtime.exs:39 |  | two-factor requirement of organizations |
| HEXPM_ORGANIZATION_TFA_BETA_ORGANIZATIONS | Organizations of the two-factor beta. | no | hexpm | starts | config/runtime.exs:40 | no | config/runtime.exs:13 |  |  |
| HEXPM_WORKLOAD_IDENTITY_MODE | Off, beta or enabled, for workload identities and staged publishing; enabled by default. | no | hexpm | starts | config/runtime.exs:43 | no | config/runtime.exs:43 |  |  |
| HEXPM_WORKLOAD_IDENTITY_BETA_USERS | Users of the workload identity beta. | no | hexpm | starts | config/runtime.exs:44 | no | config/runtime.exs:13 |  |  |
| HEXPM_WORKLOAD_IDENTITY_BETA_ORGANIZATIONS | Organizations of the workload identity beta. | no | hexpm | starts | config/runtime.exs:45 | no | config/runtime.exs:13 |  |  |
| HEXPM_SSO_EXEMPT_ISSUER_HOSTS | Not read in production: hosts of identity providers exempt from the address checks. | no | hexpm | starts | config/runtime.exs:51 | no | config/runtime.exs:13 |  |  |
| HEXPM_MODE | Production only: web or worker; web without a value. | no | hexpm | starts | config/runtime.exs:57 | no | config/runtime.exs:58 |  |  |
| HEXPM_DATABASE_URL | Address of the database with its password, in place of the configured one: development, test and hex configure theirs, production configures none and has no database without it. | yes | hexpm | starts | lib/hexpm/repo.ex:130 | no |  |  |  |
| HEXPM_DATABASE_POOL_SIZE | Connections of the pool, read only with HEXPM_DATABASE_URL. | no | hexpm | starts | lib/hexpm/repo.ex:131 | no | lib/hexpm/repo.ex:132 |  |  |
| HEXPM_READ_ONLY_MODE | 1 starts in read-only mode. | no | hexpm | starts | lib/hexpm/application.ex:170 | no |  |  |  |
| HEXPM_SETUP | 1 creates the base records at the start. | no | hexpm | starts | lib/hexpm/application.ex:183 | no |  |  |  |
| HEXPM_CLUSTER | 1 connects the nodes through Kubernetes. | no | hexpm | starts | lib/hexpm/application.ex:208 | no |  |  | cluster of the web nodes |
| HEXPM_SECRET | Production start only: secret of the API keys' hash. | yes | hexpm | starts | config/runtime.exs:64 | yes |  |  |  |
| HEXPM_SIGNING_KEY | Production start only: private key that signs the registry. | yes | hexpm | starts | config/runtime.exs:65 | yes |  |  |  |
| HEXPM_REPO_BUCKET | Production start only: bucket of the repository, with the prefix of its service. | no | hexpm | starts | config/runtime.exs:66 | yes |  |  |  |
| HEXPM_LOGS_BUCKET | Production start only: bucket of the CDN logs. | no | hexpm | starts | config/runtime.exs:67 | yes |  |  |  |
| HEXPM_ENV | Production start only: name of the environment, for the statistics and Sentry. | no | hexpm | starts | config/runtime.exs:70 | yes |  |  |  |
| HEXPM_AUDIT_BUCKET | Production start only: bucket of the archived records. | no | hexpm | starts | config/runtime.exs:71 | yes |  |  |  |
| HEXPM_DOCS_BUCKET | Production start only: bucket of the public documentation. | no | hexpm | starts | config/runtime.exs:72 | yes |  |  |  |
| HEXPM_PREVIEW_BUCKET | Production start only: bucket of the previews. | no | hexpm | starts | config/runtime.exs:73 | yes |  |  |  |
| HEXPM_DIFF_BUCKET | Production start only: bucket of the diffs. | no | hexpm | starts | config/runtime.exs:74 | yes |  |  |  |
| HEXPM_DELETIONS_BUCKET | Production start only: bucket of the deletion records. | no | hexpm | starts | config/runtime.exs:75 | yes |  |  |  |
| HEXPM_ACCESS_LOGS_PRIVATE_BUCKET | Production start only: bucket of the private access logs. | no | hexpm | starts | config/runtime.exs:76 | yes |  |  |  |
| HEXPM_SLACK_WEBHOOK_URL | Production only: address of the Slack webhook. | yes | hexpm | starts | config/runtime.exs:77 | no | config/config.exs:20 |  | notices to Slack |
| HEXPM_ORGANIZATION_DELETIONS | Production only: off, report or on. | no | hexpm | starts | config/runtime.exs:79 | no | config/runtime.exs:79 |  | deletion of the data of organizations that stopped paying |
| HEXPM_DIFF_CACHE_VERSION | Production start only: version of the cached diffs. | no | hexpm | starts | config/runtime.exs:85 | yes |  |  |  |
| HEXPM_CDN_URL | Production start only: address of the CDN. | no | hexpm | starts | config/runtime.exs:86 | yes |  |  |  |
| HEXPM_DOCS_URL | Production start only: address of the documentation. | no | hexpm | starts | config/runtime.exs:87 | yes |  |  |  |
| HEXPM_PRIVATE_DOCS_URL | Production start only: address of the private documentation. | no | hexpm | starts | config/runtime.exs:88 | yes |  |  |  |
| HEXPM_FASTLY_KEY | Production start only: key of the Fastly API. | yes | hexpm | starts | config/runtime.exs:89 | yes |  |  |  |
| HEXPM_FASTLY_HEXREPO | Production start only: Fastly service of the repository. | no | hexpm | starts | config/runtime.exs:90 | yes |  |  |  |
| HEXPM_JWT_SIGNING_KEY | Production start only: key that signs the access tokens. | yes | hexpm | starts | config/runtime.exs:91 | yes |  |  |  |
| HEXPM_BILLING_TOKEN_PATH | Production start only: path of the file with the token of the billing service. | no | hexpm | starts | config/runtime.exs:92 | yes |  |  |  |
| HEXPM_BILLING_URL | Production start only: address of the billing service. | no | hexpm | starts | config/runtime.exs:93 | yes |  |  |  |
| HEXPM_HOST | Production start only: host of the website. | no | hexpm | starts | config/runtime.exs:94 | yes |  |  |  |
| HEXPM_DASHBOARD_USER | Production start only: user of the runtime dashboard. | no | hexpm | starts | config/runtime.exs:95 | yes |  |  |  |
| HEXPM_DASHBOARD_PASSWORD | Production start only: password of the runtime dashboard. | yes | hexpm | starts | config/runtime.exs:96 | yes |  |  |  |
| HEXPM_IMG_URL | Production start only: address of the image proxy. | no | hexpm | starts | config/runtime.exs:97 | yes |  |  |  |
| HEXPM_IMG_PROXY_SECRET | Production start only: secret that signs the addresses of the image proxy. | yes | hexpm | starts | config/runtime.exs:98 | yes |  |  |  |
| HEXPM_LOAD_BALANCER_SECRET | Production start only: secret that proves the forwarded address. | yes | hexpm | starts | config/runtime.exs:99 | yes |  |  |  |
| HEXPM_README_HOST | Production start only: host of the README frame. | no | hexpm | starts | config/runtime.exs:100 | yes |  |  |  |
| HEXPM_README_URL | Production start only: address of the README frame. | no | hexpm | starts | config/runtime.exs:101 | yes |  |  |  |
| HEXPM_SECRET_SCAN_NOTIFY | Production only: true sends the notices. | no | hexpm | starts | config/runtime.exs:102 | no | config/config.exs:53 |  | notices of the secrets found in releases |
| HEXPM_VARSEL_REPORT_URL | Production start only: address of the reports at Varsel. | no | hexpm | starts | config/runtime.exs:105 | yes |  |  |  |
| HEXPM_VARSEL_JWT_AUDIENCE | Production start only: audience of the tokens for Varsel. | no | hexpm | starts | config/runtime.exs:106 | yes |  |  |  |
| HEXPM_VARSEL_ERASURE_URL | Production start only: address of the erasures at Varsel. | no | hexpm | starts | config/runtime.exs:107 | yes |  |  |  |
| HEXPM_VARSEL_SIGNING_KEY | Production start only: key that signs the tokens for Varsel. | yes | hexpm | starts | config/runtime.exs:108 | yes |  |  |  |
| HEXPM_VARSEL_KEY_ID | Production start only: id of that key. | no | hexpm | starts | config/runtime.exs:109 | yes |  |  |  |
| HEXPM_VARSEL_JWKS | Production start only: public keys that verify Varsel's calls. | no | hexpm | starts | config/runtime.exs:110 | yes |  |  |  |
| HEXPM_WORKLOAD_IDENTITY_AUDIENCE | Production start only: audience of the workload tokens. | no | hexpm | starts | config/runtime.exs:113 | yes |  |  |  |
| HEXPM_HCAPTCHA_SITEKEY | Production start only: public key of hCaptcha. | no | hexpm | starts | config/runtime.exs:116 | yes |  |  |  |
| HEXPM_HCAPTCHA_SECRET | Production start only: secret of hCaptcha. | yes | hexpm | starts | config/runtime.exs:117 | yes |  |  |  |
| HEXPM_GITHUB_CLIENT_ID | OAuth client of GitHub: the production start needs it, development goes on without it (config/dev.exs:130). | no | hexpm | starts | config/runtime.exs:120 | yes |  |  | GitHub sign-in, in development |
| HEXPM_GITHUB_CLIENT_SECRET | Secret of that client: the production start needs it, development goes on without it (config/dev.exs:131). | yes | hexpm | starts | config/runtime.exs:121 | yes |  |  | GitHub sign-in, in development |
| HEXPM_AWS_ACCESS_KEY_ID | Production start only: access key of AWS, for S3 and SQS. | yes | hexpm | starts | config/runtime.exs:124 | yes |  |  |  |
| HEXPM_AWS_ACCESS_KEY_SECRET | Production start only: secret of that key. | yes | hexpm | starts | config/runtime.exs:125 | yes |  |  |  |
| HEXPM_SENTRY_DSN | Production start only: address of the Sentry project with its key. | yes | hexpm | starts | config/runtime.exs:146 | yes |  |  |  |
| HEXPM_EMAIL_HOST | Production start only: host of the senders' addresses. | no | hexpm | starts | config/runtime.exs:152 | yes |  |  |  |
| HEXPM_LEVENSHTEIN_THRESHOLD | Production start only: distance of the typosquat check. | no | hexpm | starts | config/runtime.exs:153 | yes |  |  |  |
| HEXPM_SENDGRID_API_KEY | Production start only: key of Sendgrid. | yes | hexpm | starts | config/runtime.exs:155 | yes |  |  |  |
| HEXPM_GEOIP_COUNTRY_PATH | Production only: file of the geolocation database; the image has one. | no | hexpm | starts | config/runtime.exs:172 | no | config/runtime.exs:169 | `[{"where": "docs", "at": "README.md:112", "how": "literal"}]` | country of the addresses in the activities |
| HEXPM_METRICS_PORT | Production only: port of the metrics. | no | hexpm | starts | config/runtime.exs:186 | no |  |  | metrics for Prometheus |
| HEXPM_PORT | Production web start only: port of the server; without it the release starts and serves nothing. | no | hexpm | starts | config/runtime.exs:198 | no |  |  | the web server of the production release |
| HEXPM_SECRET_KEY_BASE | Production web start only: secret of the cookies and the signed tokens. | yes | hexpm | starts | config/runtime.exs:205 | yes |  |  |  |
| HEXPM_LIVE_VIEW_SIGNING_SALT | Production web start only: salt of the LiveView tokens. | yes | hexpm | starts | config/runtime.exs:206 | yes |  |  |  |
| BEAM_PORT | Production web start only: port of the distribution between nodes. | no | hexpm | starts | config/runtime.exs:220 | yes |  |  |  |
| HEXPM_OBAN_PERIODIC_CONCURRENCY | Production worker start only: jobs of the periodic queue. | no | hexpm | starts | config/runtime.exs:227 | yes |  |  |  |
| HEXPM_OBAN_HEAVY_CONCURRENCY | Production worker start only: jobs of the heavy queue. | no | hexpm | starts | config/runtime.exs:228 | yes |  |  |  |
| HEXPM_OBAN_REGISTRY_CONCURRENCY | Production worker start only: jobs of the registry queue. | no | hexpm | starts | config/runtime.exs:229 | yes |  |  |  |
| HEXPM_OBAN_PURGE_CONCURRENCY | Production worker start only: jobs of the purge queue. | no | hexpm | starts | config/runtime.exs:230 | yes |  |  |  |
| HEXPM_OBAN_EMAIL_CONCURRENCY | Production worker start only: jobs of the email queue. | no | hexpm | starts | config/runtime.exs:231 | yes |  |  |  |
| HEXPM_DOCS_PRIVATE_BUCKET | Production worker start only: Cloud Storage bucket of the private documentation. | no | hexpm | starts | config/runtime.exs:235 | yes |  |  |  |
| HEXPM_PREVIEW_QUEUE_ID | Production worker start only: SQS queue of the tarballs. | no | hexpm | starts | config/runtime.exs:236 | yes |  |  |  |
| HEXPM_DOCS_QUEUE_ID | Production worker start only: SQS queue of the documentation. | no | hexpm | starts | config/runtime.exs:237 | yes |  |  |  |
| HEXPM_DOCS_TYPESENSE_URL | Production worker start only: address of Typesense. | no | hexpm | starts | config/runtime.exs:238 | yes |  |  |  |
| HEXPM_DOCS_TYPESENSE_API_KEY | Production worker start only: key of Typesense. | yes | hexpm | starts | config/runtime.exs:239 | yes |  |  |  |
| HEXPM_DOCS_TYPESENSE_COLLECTION | Production worker start only: collection of Typesense. | no | hexpm | starts | config/runtime.exs:240 | yes |  |  |  |
| HEXPM_DOCS_GITHUB_USER | Production worker start only: user of the GitHub API. | no | hexpm | starts | config/runtime.exs:241 | yes |  |  |  |
| HEXPM_DOCS_GITHUB_TOKEN | Production worker start only: token of the GitHub API. | yes | hexpm | starts | config/runtime.exs:242 | yes |  |  |  |
| HEXPM_FASTLY_DOCS_KEY | Production worker start only: Fastly key of the documentation. | yes | hexpm | starts | config/runtime.exs:243 | yes |  |  |  |
| HEXPM_FASTLY_DOCS | Production worker start only: Fastly service of the documentation. | no | hexpm | starts | config/runtime.exs:244 | yes |  |  |  |
| HEXPM_FASTLY_PRIVATE_DOCS | Production worker start only: Fastly service of the private documentation. | no | hexpm | starts | config/runtime.exs:245 | yes |  |  |  |
| COOKIE | Production only: cookie of the nodes; an empty one becomes the release's own variable as it is. | yes | hexpm | starts | rel/env.sh.eex:10 | no |  |  |  |
| POD_IP | Production only: address of the pod, part of the node's name. | no | hexpm | starts | rel/env.sh.eex:11 | no |  |  |  |
| POD_NAMESPACE | Production only: namespace of the pod, part of the node's name. | no | hexpm | starts | rel/env.sh.eex:13 | no |  |  |  |
| ELIXIR_VERSION | Argument of the image: version of Elixir. | no |  | builds | Dockerfile:5 | no | Dockerfile:1 | `[{"where": "dockerfile", "at": "Dockerfile:1", "how": "literal"}]` |  |
| ERLANG_VERSION | Argument of the image: version of Erlang. | no |  | builds | Dockerfile:5 | no | Dockerfile:2 | `[{"where": "dockerfile", "at": "Dockerfile:2", "how": "literal"}]` |  |
| DEBIAN_VERSION | Argument of the image: version of Debian. | no |  | builds | Dockerfile:5 | no | Dockerfile:3 | `[{"where": "dockerfile", "at": "Dockerfile:3", "how": "literal"}]` |  |
| GEOIP_MONTH | Argument of the image: month of the geolocation database. | no |  | builds, prepares | Dockerfile:61 | no |  |  |  |
| GIT_SHA | Commit of the image, for Sentry and the metrics. | no | hexpm | builds, starts | config/runtime.exs:140 | no | Dockerfile:96 | `[{"where": "ci", "at": ".github/workflows/main.yml:292", "how": "reference"}, {"where": "dockerfile", "at": "Dockerfile:98", "how": "reference"}]` |  |
| GIT_AUTHOR | Author of the commit, read by the metrics library. | no |  | builds, starts | Dockerfile:99 | no | Dockerfile:97 | `[{"where": "ci", "at": ".github/workflows/main.yml:293", "how": "reference"}, {"where": "dockerfile", "at": "Dockerfile:99", "how": "reference"}]` |  |
| HOME | Home of the image's user. | no |  | starts | Dockerfile:88 | no | Dockerfile:88 | `[{"where": "dockerfile", "at": "Dockerfile:88", "how": "literal"}]` |  |
| LANG | Locale of the image. | no |  | builds, starts | Dockerfile:7 | no | Dockerfile:7 | `[{"where": "dockerfile", "at": "Dockerfile:7", "how": "literal"}, {"where": "dockerfile", "at": "Dockerfile:89", "how": "literal"}]` |  |
| IMAGE_NAME | Name of the image. | no |  | release | .github/workflows/main.yml:290 | yes |  | `[{"where": "ci", "at": ".github/workflows/main.yml:256", "how": "literal"}]` |  |
| PROJECT_ID | Google project of the image's registry. | no |  | release | .github/workflows/main.yml:274 | yes |  | `[{"where": "ci", "at": ".github/workflows/main.yml:257", "how": "literal"}]` |  |
| SERVICE_ACCOUNT | Google service account that pushes the image; without it the image is built and not pushed. | yes |  | release | .github/workflows/main.yml:275 | no |  | `[{"where": "ci", "at": ".github/workflows/main.yml:258", "how": "secret"}]` | push of the image |
| WORKLOAD_IDENTITY_PROVIDER | Google identity pool for the push. | yes |  | release | .github/workflows/main.yml:276 | no |  | `[{"where": "ci", "at": ".github/workflows/main.yml:259", "how": "secret"}]` | push of the image |
| SENTRY_AUTH_TOKEN | Token that creates the release at Sentry. | yes |  | release | .github/workflows/main.yml:312 | no |  | `[{"where": "ci", "at": ".github/workflows/main.yml:260", "how": "secret"}]` | release at Sentry |
| COMMIT_SHORT_SHA | Short commit, tag of the image and name of the release. | no |  | release | .github/workflows/main.yml:290 | yes |  | `[{"where": "ci", "at": ".github/workflows/main.yml:265", "how": "reference"}]` |  |
| POSTGRES_USER | User of the database's container. | no |  | prepares, tests | docker-compose.yaml:5 | no |  | `[{"where": "compose", "at": "docker-compose.yaml:5", "how": "literal"}, {"where": "ci", "at": ".github/workflows/main.yml:97", "how": "literal"}]` |  |
| POSTGRES_PASSWORD | Password of the database's container. | yes |  | prepares, tests | docker-compose.yaml:6 | yes |  | `[{"where": "compose", "at": "docker-compose.yaml:6", "how": "literal"}, {"where": "ci", "at": ".github/workflows/main.yml:98", "how": "literal"}]` |  |
| POSTGRES_DB | First database of the CI container. | no |  | tests | .github/workflows/main.yml:99 | no |  | `[{"where": "ci", "at": ".github/workflows/main.yml:99", "how": "literal"}]` |  |
| PGDATA | Data folder of the database's container. | no |  | prepares | docker-compose.yaml:7 | no |  | `[{"where": "compose", "at": "docker-compose.yaml:7", "how": "literal"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| hexpm | Website | form | ~p"/login" | Signs in with the seeded account that has the mod role and administers the organization myrepo. | lib/hexpm_web/templates/login/show.html.heex:9 | lib/hexpm/accounts/auth.ex:98 | `{"from": "seed", "env": [], "at": "priv/repo/seeds.exs:47", "user": "eric", "documented_in": null}` | Password sign-in, Package removal by a moderator, Administrative lookup, Organization creation, API key generation |  |
| hexpm | Website | form | ~p"/login" | Signs in with one of the other seeded accounts (maennchen, jose, joe, justin, nopkg). | lib/hexpm_web/templates/login/show.html.heex:9 | lib/hexpm/accounts/auth.ex:98 | `{"from": "seed", "env": [], "at": "priv/repo/seeds.exs:72", "user": "jose", "documented_in": null}` | Package owner addition, Release retirement |  |
| hexpm | Website | form | ~p"/signup" | Registers an account; the verification message is in the development mailbox (lib/hexpm_web/router.ex:159). | lib/hexpm_web/templates/signup/show.html.heex:12 | lib/hexpm/accounts/auth.ex:98 | `{"from": "registration", "env": [], "at": "lib/hexpm/accounts/users.ex:82", "documented_in": null}` | Account sign-up, E-mail address verification |  |
| hexpm | Website | form | ~p"/login" | The tests create a user with the factory; most put its session into the connection (test/support/conn_case.ex:53) without the form. | lib/hexpm_web/templates/login/show.html.heex:9 | lib/hexpm/accounts/auth.ex:98 | `{"from": "fixture", "env": [], "at": "lib/hexpm/factory.ex:9", "documented_in": null}` | tests of hexpm |  |
| hexpm | Website | external provider | /auth/:provider | Signs in with a GitHub account; in development it needs an OAuth client of one's own. | lib/hexpm_web/router.ex:227 | lib/hexpm_web/controllers/auth_controller.ex:87 | `{"from": "external", "env": ["HEXPM_GITHUB_CLIENT_ID", "HEXPM_GITHUB_CLIENT_SECRET"], "at": "config/dev.exs:130"}` | GitHub sign-in | GitHub OAuth |
| hexpm | Organization sign-on | external provider | /sso/org/:organization | Signs in to an organization through the identity provider it configured. | lib/hexpm_web/router.ex:234 | lib/hexpm/accounts/sso/oidc/oidcc.ex:213 | `{"from": "external", "env": [], "at": "lib/hexpm/accounts/sso.ex:65"}` | Organization sign-in through its identity provider, Sign-on connection setup | Identity provider |
| hexpm | Runtime dashboard | basic | [:browser, :admin] | Basic authentication of the runtime dashboard; development writes the account in its configuration, production takes it from two variables. | lib/hexpm_web/router.ex:808 | lib/hexpm_web/plugs/dashboard_auth.ex:11 | `{"from": "seed", "env": ["HEXPM_DASHBOARD_USER", "HEXPM_DASHBOARD_PASSWORD"], "at": "config/dev.exs:48", "user": "hex_user", "documented_in": null}` | Runtime inspection |  |
| hexpm |  | api key | plug :authenticate | Calls the API with a key; the seeds give one to the account eric. | lib/hexpm_web/router.ex:80 | lib/hexpm_web/auth_helpers.ex:339 | `{"from": "seed", "env": [], "at": "priv/repo/seeds.exs:51", "user": "eric"}` | Package publication, Documentation upload, Credential check for a private resource |  |
| hexpm |  | api key | plug :authenticate | The tests create keys with the factory. | lib/hexpm_web/router.ex:80 | lib/hexpm_web/auth_helpers.ex:339 | `{"from": "fixture", "env": [], "at": "lib/hexpm/factory.ex:46"}` | tests of hexpm |  |
| hexpm |  | token | /oauth/token | Calls the API with an OAuth token; the seeds create the client of the Hex command, and a person of the website grants it. | lib/hexpm_web/router.ex:734 | lib/hexpm_web/auth_helpers.ex:328 | `{"from": "seed", "env": [], "at": "priv/repo/seeds.exs:15", "user": "Hex CLI"}` | Device authorization of a client, OAuth authorization code grant |  |
| hexpm |  | token | /oauth/token | A CI job exchanges its signed token for a token of the API. | lib/hexpm_web/router.ex:734 | lib/hexpm/workload_identities.ex:810 | `{"from": "external", "env": [], "at": "lib/hexpm/workload_identities/provider/github.ex:10"}` | Token exchange of a CI workload | Github Actions |
| hexpm |  | token | SCIMAuth | The SCIM API takes the bearer token that an admin generates in the organization's single sign-on page. | lib/hexpm_web/router.ex:142 | lib/hexpm_web/plugs/scim_auth.ex:30 | `{"from": "registration", "env": [], "at": "lib/hexpm/accounts/sso.ex:551"}` | Member provisioning by the identity provider |  |
| hexpm |  | token | VarselAuth | Varsel signs a token that the configured public keys verify. | lib/hexpm_web/router.ex:109 | lib/hexpm_web/plugs/varsel_auth.ex:16 | `{"from": "external", "env": ["HEXPM_VARSEL_JWKS"], "at": "config/dev.exs:123"}` | Maintainer contact lookup | Varsel |
| hexpm |  | certificate | GitHubSecretScanningController, :create | GitHub signs the body of its alerts with a key it publishes. | lib/hexpm_web/router.ex:646 | lib/hexpm_web/controllers/api/github_secret_scanning_controller.ex:29 | `{"from": "external", "env": [], "at": "lib/hexpm/github/secret_scanning.ex:72"}` | Leaked key revocation | GitHub |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| who changes the read-only mode of a running system and who starts the migrations | no line of the repository calls Hexpm.WriteMode.configure! (lib/hexpm/write_mode.ex:16) or Hexpm.ReleaseTasks.migrate: the operator on a console and the boot of a pod are read from the function and from the comment of lib/hexpm/release_tasks.ex:141 |
| the link from the repository bucket to the two SQS queues | the notifications of the bucket are configured outside the repository; the code only parses the S3 events that arrive (lib/hexpm/hexdocs/queue.ex, lib/hexpm/preview/queue.ex) |
| which storage service holds each bucket | the prefix of the variable's value chooses it (lib/hexpm/store/store.ex:13) and production values are outside the repository; the nodes follow the values of test/hexpm/runtime_config_test.exs and the gcs, prefix written for the private documentation (config/runtime.exs:235) |
| the sites that serve the registry and the documentation to clients, and the search page that reads Typesense | they are a Fastly service and another repository; here are only the buckets, the purges and the addresses |
| the hosting of the pods, the load balancer, the worker deployment and the Prometheus server | the deployment lives in hexpm-ops, which README.md and .github/workflows/main.yml name and the repository does not contain |
| who sends POST /api/oauth/revoke_by_hash and GET /api/auth | the callers are clients and edge services outside the repository; no line names them |
| folders that are nobody's on purpose: priv/static/images, priv/static/reports, assets/vendor | static and vendored files, inside the Website's members |

### Of the graph

| what | class |
| --- | --- |
| 683 occurrences of ~p" in lib/hexpm_web and lib/hexpm: the 135 entries of `routes` hold every form, fetch and frame; the GET links of the pages and the redirects (174 lines) are not enumerated | joined_callers_not_enumerated |
| the 294 test files are given by folder with their counts; the Markdown pages of the documentation, of the policies and of the blog are one page entry per folder with their count; the LiveView events are the 19 that a handler of lib/hexpm_web/live names, not every phx- attribute (70 lines) that sends them | regular_entries_not_enumerated |
| the routes of /api, /scim/v2, /repo and the webhooks have no caller in the repository: the Hex, rebar3 and gleam clients, the identity providers, GitHub and Varsel call them | callers_outside_repository |
| resources in `for prefix <- [...]` (router lines 652, 686, 715, 769) and `for kind <- ...` (line 383) make several routes from one line; each is an entry with the same `at` and its own path | route_from_macro |
| the same path answers differently on the preview., diff. and readme. hosts (router lines 162, 170, 177): `host` tells them apart | host_scoped_routes |
| billing, CDN, search, breach check, geolocation and stores are behind a configured implementation (impl()): the call that reaches the service exists only in production | indirect_call |
| the address of an organization's identity provider is a column of organization_sso_connections | address_from_database |
| the checkout HTML comes from Hex billing and calls window.hexpm_billing_checkout and /dashboard/billing-api: the caller of POST /dashboard/billing-api/*path is in that HTML; only the base address is set here (lib/hexpm_web/templates/dashboard/organization/components/billing_subscription.ex:178) | payment_form_outside_repository |
| the address of a fetch in a hook of the page is in a data attribute that the template builds: assets/js/hooks/override_list.js:197 reaches the package or the version suggestions, assets/js/hooks/policy_exception_list.js:160 the advisory ones; the same modal of a key serves the person's keys and the organization's, with the address the controller passes | indirect_caller |
| the tables organization_sso_identities, organization_sso_transactions, organization_sso_failures, organization_sso_authorizations, organization_invitation_blocks, organization_tfa_notifications, reserved_usernames, reserved_packages, blocked_email_domains, security_advisory_affected_versions, security_advisory_references, short_url_targets and the old sessions table are not entries; the readers and writers of each store are the main ones, not every query | stores_not_enumerated |
| priv/repo/structure.sql holds the schema up to an older migration: the tables added later are only in priv/repo/migrations (mix.exs:186 loads the dump, then migrates) | schema_dump_older_than_migrations |
| /dev/mailbox (Plug.Swoosh.MailboxPreview), /db (Phoenix LiveDashboard), Tidewave and the live reload socket add their own routes, which the repository does not write | routes_of_a_dependency |
| the Hex client's test suite of CI runs on the branches main, v2.5 and v2.4 of another repository (.github/workflows/main.yml:164) | version_from_branch |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| hexpm | Website, README frame, Runtime dashboard and the other screens have no test that drives a browser | The tests of controllers and LiveViews run inside ExUnit without a browser; README.md:185 names a browser test that is not in the repository. | no_ui_tests |
| hexpm | No debug command | No file declares one, and the runtime is not among those whose attaching is a documented convention of this reference; iex -S mix phx.server is a start with a console. | no_debug |
| hexpm | mix format --check-formatted (.github/workflows/main.yml:78), the build and push of the image by an action (.github/workflows/main.yml:287), the release at Sentry with curl (.github/workflows/main.yml:311), the CodeQL, zizmor, dependency review and dependency submission workflows | They format, scan or release. The image's build has no command words of its own: the action builds the Dockerfile, whose RUN lines are entries. | other_kind |
| hexpm | The port of the production release | It comes from HEXPM_PORT, and the deployment that sets it is outside the repository; the same holds for HEXPM_METRICS_PORT. | port_not_declared |
| hexpm | The start, the worker's deployment, the migrations at deploy and the values of the production variables | The image declares no command; README.md and .github/workflows/main.yml:301 name hexpm-ops, another repository. lib/hexpm/release_tasks.ex:141 says every pod migrates at boot, and no file here calls it. | outside_repository |
| hexpm | The tests of the Hex client and the variable HEXPM_PATH | CI clones https://github.com/hexpm/hex and runs its suite, which compiles and starts this project with MIX_ENV=hex. | outside_repository |
| hexpm | The billing service and the Stripe command that forwards its webhooks (README.md:150 and README.md:163) | They are in the hexpm_billing repository and on the developer's machine; no test of this repository uses them. | outside_repository |
| hexpm | GitHub sign-in, single sign-on, workload identities and the billing integration | Each needs a real client, identity provider, CI job or sandbox of a third party; the rest of the local system works without them. | external_account_required |
| hexpm | No account with the second factor in the seeds | The actions that require it (staged release approval, workload identity registration) need a person to enrol an authenticator; only the tests have a factory for it (lib/hexpm/factory.ex:227). | no_test_account |
| hexpm | Development and test secrets in the configuration: config/dev.exs:28, 29, 39, 44, 49, 70, 71 and 108, config/hex.exs:4, 5, 13, 29, 30 and 34, config/test.exs:17, 18, 27, 33, 39, 40, 71, 72, 90 and 104 | Signing keys, passwords of the local database and of the dashboard, salts and cookie secrets are written as literals; production takes its own from variables. | secret_in_source |
| hexpm | Salts of the session cookie in lib/hexpm_web/endpoint.ex:8 and :9, used in every environment | They are literals of the source; the cookie's secret itself is a variable in production. | secret_in_source |
| hexpm | Password of the database's container in docker-compose.yaml:6 and .github/workflows/main.yml:32, 98 and 154 | A literal for local use and CI. | secret_in_source |
| hexpm | Password, keys and client secret of the sample accounts in priv/repo/seeds.exs:12, 27, 39 and 54, and the password of the factory in lib/hexpm/factory.ex:6 | Literals of the development and test data. | secret_in_source |
| hexpm | corepack enable and yarn install in assets (README.md:62 and README.md:68) | The repository has no package.json: the assets are built by the Mix packages of esbuild and Tailwind, so these lines of the documentation are out of date and are not entries. | not_established |
| hexpm | mix test --only integration and the browser test of README.md:182 and README.md:185 | No test of the repository has that tag and test/hexpm_web/integration does not exist, so they are not entries. | not_established |
| hexpm | The apt lines of the image (Dockerfile:10 and Dockerfile:72) and the variables that .envrc takes from an untracked .local/envrc | The first install packages of the operating system and are not entries; the second file is ignored by git and absent. | not_established |
| hexpm | The version of PostgreSQL the project needs | Compose uses 14 (docker-compose.yaml:3), CI 18 (.github/workflows/main.yml:95) and README.md:25 says 9.4 or later. | not_established |
