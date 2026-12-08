# Pocket ID (`pocket-id`)

Written by `python tests/references/case_pages.py` from the references in `examples/pocket-id/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/pocket-id/pocket-id |
| commit | 6f00a50bc603812d68d9e44ceed7ccd17fae9028 |
| licence | BSD-2-Clause |
| why | Real-world repository pocket-id/pocket-id (Go BE + SvelteKit FE + OIDC/Passkeys). |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 114 |
| flows | 32 |
| flow steps | 225 |
| modules | 7 |
| entry points | 251 |
| routes joined to callers | 141 |
| external calls | 15 |
| stores | 27 |
| declared commands | 43 |
| proposed commands | 1 |
| environment variables | 110 |
| of which secret | 22 |
| logins | 9 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Pocket ID | altro |  |  |  | Self-hosted OpenID Connect provider that signs users in with passkeys: a Go server with an embedded SvelteKit single-page interface, SQLite or PostgreSQL storage, an actor runtime for sessions and scheduled work, and LDAP and SCIM integrations. | . | `[{"at": "backend/internal/appconfig/model.go:143", "has": "\"Pocket ID\""}, {"at": "backend/cmd/main.go:21", "has": "cmds.Execute()"}]` |  |  |  |  |  |
| Pocket ID server | servizio o API |  | Pocket ID |  | Go HTTP server (Gin) that serves the REST API under /api, the OIDC protocol endpoints at the root and, when built without the exclude_frontend tag, the compiled web interface. | backend/cmd/main.go, backend/internal/bootstrap, backend/internal/cmds/root.go, backend/frontend, backend/go.mod, backend/internal/middleware, backend/internal/httpserver, backend/internal/apperror, backend/internal/dto, backend/internal/utils, backend/internal/i18n, backend/internal/outbound, backend/internal/background, backend/internal/version, backend/internal/instanceid, backend/internal/openapi, backend/cmd/openapi/main.go | `[{"at": "backend/internal/bootstrap/router_bootstrap.go:199", "has": "r.Group(\"/api\""}, {"at": "backend/internal/bootstrap/router_bootstrap.go:187", "has": "frontend.RegisterFrontend("}]` |  |  |  |  |  |
| Web interface | applicazione |  | Pocket ID | Browser | SvelteKit single-page application built with adapter-static into the server's embed folder; it calls the server API with axios under /api. | frontend/src, frontend/package.json, frontend/vite.config.ts, frontend/messages | `[{"at": "frontend/src/lib/services/api-service.ts:13", "has": "baseURL: '/api'"}, {"at": "frontend/vite.config.ts:29", "has": "../backend/frontend/dist"}]` |  |  |  |  |  |
| Sign-in screen | schermata |  | Web interface |  | Passkey sign-in page at /login. | frontend/src/routes/login/+page.svelte | `[{"at": "frontend/src/routes/login/+page.svelte:49", "has": "webauthnService.getLoginOptions()"}]` |  |  |  |  |  |
| Login code and email sign-in screens | schermata |  | Web interface |  | Alternative sign-in pages where a user enters a one-time login code or asks for one by email. | frontend/src/routes/login/alternative/code, frontend/src/routes/login/alternative/email | `[{"at": "frontend/src/routes/login/alternative/code/+page.svelte:65", "has": "userService.exchangeOneTimeAccessToken(token)"}, {"at": "frontend/src/routes/login/alternative/email/+page.svelte:36", "has": "requestOneTimeAccessEmailAsUnauthenticatedUser"}]` |  |  |  |  |  |
| Sign in with another device screen | schermata |  | Web interface |  | Page that creates a device sign-in request, shows its code and polls until another signed-in device approves it. | frontend/src/routes/login/alternative/device | `[{"at": "frontend/src/routes/login/alternative/device/+page.svelte:71", "has": "deviceLoginService.createRequest("}]` |  |  |  |  |  |
| Device code approval screen | schermata |  | Web interface |  | Page at /device where a signed-in user enters a user code to approve an OIDC device authorization or another device's sign-in request. | frontend/src/routes/device | `[{"at": "frontend/src/routes/device/+page.svelte:132", "has": "oidcService.verifyDeviceCode("}, {"at": "frontend/src/routes/device/+page.svelte:159", "has": "deviceLoginService.decideRequest("}]` |  |  |  |  |  |
| Authorization interaction screen | schermata |  | Web interface |  | Page at /interaction where the user signs in with a passkey, re-authenticates or consents during an OIDC authorization request. | frontend/src/routes/interaction | `[{"at": "frontend/src/routes/interaction/+page.svelte:129", "has": "oidcService.completeAuthorizeInteractionStep("}]` |  |  |  |  |  |
| End-session screen | schermata |  | Web interface |  | Page that confirms an RP-initiated logout and redirects back to the client. | frontend/src/routes/end-session | `[{"at": "frontend/src/routes/end-session/+page.svelte:26", "has": "oidcService.confirmEndSession("}]` |  |  |  |  |  |
| Sign-up screens | schermata |  | Web interface |  | Self sign-up, initial administrator setup, passkey creation and welcome pages. | frontend/src/routes/signup | `[{"at": "frontend/src/routes/signup/+page.svelte:29", "has": "userService.signup("}, {"at": "frontend/src/routes/signup/setup/+page.svelte:22", "has": "userService.signupInitialUser("}]` |  |  |  |  |  |
| Email verification screen | schermata |  | Web interface |  | Page opened from the verification link that submits the emailed token. | frontend/src/routes/verify-email | `[{"at": "frontend/src/routes/verify-email/+page.ts:13", "has": ".verifyEmail(token!)"}]` |  |  |  |  |  |
| Account settings screen | schermata |  | Web interface |  | The signed-in user's profile, language and passkey list. | frontend/src/routes/settings/account/+page.ts, frontend/src/routes/settings/account/account-form.svelte, frontend/src/routes/settings/account/passkey-list.svelte, frontend/src/routes/settings/account/locale-picker.svelte | `[{"at": "frontend/src/routes/settings/account/account-form.svelte:84", "has": "userService.updateCurrent(data)"}, {"at": "frontend/src/routes/settings/account/passkey-list.svelte:26", "has": "webauthnService.getRegistrationOptions()"}]` |  |  |  |  |  |
| API keys screen | schermata |  | Web interface |  | List, creation, renewal and revocation of the user's API keys. | frontend/src/routes/settings/account/api-keys | `[{"at": "frontend/src/routes/settings/account/api-keys/+page.svelte:78", "has": "apiKeyService.list("}]` |  |  |  |  |  |
| My apps screen | schermata |  | Web interface |  | Applications the user can open and the clients the user has authorized, with revocation. | frontend/src/routes/settings/apps | `[{"at": "frontend/src/routes/settings/apps/+page.svelte:103", "has": "oidcService.listOwnAccessibleClients("}]` |  |  |  |  |  |
| Activity and sessions screen | schermata |  | Web interface |  | The user's audit log and active sessions, the global audit log for administrators. | frontend/src/routes/settings/audit-log, frontend/src/lib/components/audit-log-list.svelte | `[{"at": "frontend/src/routes/settings/audit-log/session-list.svelte:39", "has": "sessionService.revoke(session.id)"}]` |  |  |  |  |  |
| Sign-out screen | schermata |  | Web interface |  | Page at /logout that ends the current session. | frontend/src/routes/logout | `[{"at": "frontend/src/routes/logout/+page.svelte:25", "has": "webauthnService.logout()"}]` |  |  |  |  |  |
| User administration screens | schermata |  | Web interface |  | Administrator list and detail of users, with groups, passkeys, sessions, login codes and signup invitations. | frontend/src/routes/settings/admin/users | `[{"at": "frontend/src/routes/settings/admin/users/+page.svelte:85", "has": "userService.list("}, {"at": "frontend/src/routes/settings/admin/users/login-code-dialog.svelte:48", "has": "userService.createOneTimeAccessToken("}]` |  |  |  |  |  |
| User group administration screens | schermata |  | Web interface |  | Administrator list and detail of user groups, their members, custom claims and allowed clients. | frontend/src/routes/settings/admin/user-groups | `[{"at": "frontend/src/routes/settings/admin/user-groups/+page.svelte:39", "has": "userGroupService.list("}]` |  |  |  |  |  |
| OIDC client administration screens | schermata |  | Web interface |  | Administrator list and detail of OIDC clients: secrets, logos, allowed groups, API access and SCIM provider. | frontend/src/routes/settings/admin/oidc-clients | `[{"at": "frontend/src/routes/settings/admin/oidc-clients/+page.svelte:44", "has": "oidcService.listClients("}, {"at": "frontend/src/routes/settings/admin/oidc-clients/[id]/scim-section.svelte:127", "has": "scimService.syncServiceProvider("}]` |  |  |  |  |  |
| API administration screens | schermata |  | Web interface |  | Administrator list and detail of protected APIs, their permissions and client access. | frontend/src/routes/settings/admin/apis | `[{"at": "frontend/src/routes/settings/admin/apis/+page.svelte:38", "has": "apisService.list("}]` |  |  |  |  |  |
| Claim mapping screens | schermata |  | Web interface |  | Administrator pages for claim mapping policies. | frontend/src/routes/settings/admin/claim-mappings | `[{"at": "frontend/src/routes/settings/admin/claim-mappings/[id]/claim-sheet.svelte:93", "has": "customClaimService.getSuggestions()"}]` |  |  |  |  |  |
| Application configuration screens | schermata |  | Web interface |  | Administrator settings by category (general, email, LDAP, passkeys, appearance) with logo, favicon, font and background uploads. | frontend/src/routes/settings/admin/application-configuration, frontend/src/lib/components/appearance | `[{"at": "frontend/src/routes/settings/admin/application-configuration/[category]/+page.svelte:32", "has": "appConfigService.update(updatedAppConfig)"}, {"at": "frontend/src/routes/settings/admin/application-configuration/forms/app-config-ldap-form.svelte:153", "has": "appConfigService.syncLdap()"}]` |  |  |  |  |  |
| Passkey authentication | funzionalità |  | Pocket ID server |  | WebAuthn registration, sign-in and re-authentication: stores challenges and credentials, then starts a session. | backend/internal/webauthn/handler.go, backend/internal/webauthn/service.go, backend/internal/webauthn/module.go | `[{"at": "backend/internal/webauthn/handler.go:118", "has": "h.service.VerifyLogin("}, {"at": "backend/internal/webauthn/service.go:290", "has": "Create(&credentialToStore)"}]` |  |  |  |  |  |
| OpenID Connect provider | funzionalità |  | Pocket ID server |  | OAuth 2.0 and OpenID Connect endpoints built on fosite: authorize, token, userinfo, introspection, device authorization, PAR, end session, discovery, plus client administration. | backend/internal/oidc, backend/internal/authz, backend/internal/signingkey | `[{"at": "backend/internal/oidc/authorization_handler.go:79", "has": "h.provider.NewAuthorizeRequest(ctx, c.Request)"}, {"at": "backend/internal/oidc/token_handler.go:125", "has": "h.provider.NewAccessResponse("}]` |  |  |  |  |  |
| One-time access codes | funzionalità |  | Pocket ID server |  | Login codes created by an administrator, the CLI or by email request, exchanged once for a session. | backend/internal/onetimeaccess | `[{"at": "backend/internal/onetimeaccess/service.go:183", "has": "s.actorService.Invoke(ctx, TokenActorType"}]` |  |  |  |  |  |
| Device sign-in | funzionalità |  | Pocket ID server |  | Sign-in of a new device approved from an already signed-in device. | backend/internal/devicelogin | `[{"at": "backend/internal/devicelogin/service.go:232", "has": "s.sessions.Create("}]` |  |  |  |  |  |
| User sign-up | funzionalità |  | Pocket ID server |  | Initial administrator setup, open or token-based sign-up and signup token management. | backend/internal/usersignup | `[{"at": "backend/internal/usersignup/service.go:61", "has": "func (s *Service) SignUp("}, {"at": "backend/internal/usersignup/service.go:185", "has": "func (s *Service) SignUpInitialAdmin("}]` |  |  |  |  |  |
| Email verification | funzionalità |  | Pocket ID server |  | Issues and checks email verification tokens and pending email changes. | backend/internal/emailverification | `[{"at": "backend/internal/emailverification/service.go:172", "has": "MethodIssue"}, {"at": "backend/internal/emailverification/service.go:178", "has": "s.emailSender.SendEmailVerification("}]` |  |  |  |  |  |
| Session management | funzionalità |  | Pocket ID server |  | Creates, validates, remembers and revokes browser sessions, one actor per user. | backend/internal/session | `[{"at": "backend/internal/session/service.go:73", "has": "s.actorService.Invoke(ctx, ActorType, userID, MethodCreate"}]` |  |  |  |  |  |
| User management | funzionalità |  | Pocket ID server |  | User records, profile pictures and the user's own profile. | backend/internal/users | `[{"at": "backend/internal/users/service.go:372", "has": "Create(&user)"}, {"at": "backend/internal/users/service.go:224", "has": "s.fileStorage.Save(ctx, profilePicturePath, profilePicture)"}]` |  |  |  |  |  |
| User group management | funzionalità |  | Pocket ID server |  | User groups, their members and their allowed OIDC clients. | backend/internal/usergroups | `[{"at": "backend/internal/usergroups/service.go:187", "has": "Create(&group)"}]` |  |  |  |  |  |
| API key management | funzionalità |  | Pocket ID server |  | Personal API keys: creation, renewal with a grace period and revocation. | backend/internal/apikey/service.go, backend/internal/apikey/handler.go, backend/internal/apikey/module.go | `[{"at": "backend/internal/apikey/service.go:81", "has": "Create(&apiKey)"}]` |  |  |  |  |  |
| Protected API management | funzionalità |  | Pocket ID server |  | Resource APIs with permissions that OIDC clients may be granted. | backend/internal/api | `[{"at": "backend/internal/api/models.go:35", "has": "api_permissions"}]` |  |  |  |  |  |
| Claim mapping and custom claims | funzionalità |  | Pocket ID server |  | Claim mapping policies, custom scopes and custom claims of users and groups. | backend/internal/claimmappingpolicy, backend/internal/customclaims | `[{"at": "backend/internal/claimmappingpolicy/models.go:26", "has": "oidc_claim_mapping_policies"}]` |  |  |  |  |  |
| Audit log | funzionalità |  | Pocket ID server |  | Records sign-ins and account events with IP location and sends new-device sign-in emails. | backend/internal/auditlogs/signin.go, backend/internal/auditlogs/service.go, backend/internal/auditlogs/module.go, backend/internal/iplocation | `[{"at": "backend/internal/auditlogs/signin.go:17", "has": "func (s *service) CreateSignIn("}, {"at": "backend/internal/auditlogs/signin.go:143", "has": "s.emailSender.SendNewLogin("}]` |  |  |  |  |  |
| Application configuration | funzionalità |  | Pocket ID server |  | Runtime settings editable in the interface or forced by environment variables, held by a singleton actor. | backend/internal/appconfig, backend/internal/feature | `[{"at": "backend/internal/appconfig/service.go:286", "has": "s.actSvc.Invoke(ctx, AppConfigActorType"}]` |  |  |  |  |  |
| Application assets | funzionalità |  | Pocket ID server |  | Logos, favicon, background, font and default profile picture, plus the searchable logo preset library. | backend/internal/appassets, backend/internal/logopreset | `[{"at": "backend/internal/appassets/service.go:117", "has": "s.storage.Save("}, {"at": "backend/internal/logopreset/service.go:103", "has": "/index.json"}]` |  |  |  |  |  |
| Email delivery | funzionalità |  | Pocket ID server |  | Renders the embedded HTML and text templates and sends them over SMTP. | backend/internal/email | `[{"at": "backend/internal/email/module.go:228", "has": "smtpConnString(dbConfig)"}, {"at": "backend/internal/email/module.go:324", "has": "_html.tmpl"}]` |  |  |  |  |  |
| LDAP synchronization | funzionalità |  | Pocket ID server |  | Imports users and groups from an LDAP directory every hour or on demand. | backend/internal/ldapsync | `[{"at": "backend/internal/ldapsync/service.go:107", "has": "ldap.DialURL("}, {"at": "backend/internal/ldapsync/actor.go:30", "has": "syncInterval = \"PT1H\""}]` |  |  |  |  |  |
| SCIM provisioning | funzionalità |  | Pocket ID server |  | Pushes users and groups to a client's SCIM service provider every hour or on demand. | backend/internal/scimsync | `[{"at": "backend/internal/scimsync/service.go:281", "has": "\"/Users\""}, {"at": "backend/internal/scimsync/actor.go:34", "has": "recurringSyncPeriod = time.Hour"}]` |  |  |  |  |  |
| Back-channel logout | funzionalità |  | Pocket ID server |  | Sends signed logout tokens to clients when a user loses access or a session ends. | backend/internal/backchannellogout | `[{"at": "backend/internal/backchannellogout/service.go:347", "has": "http.MethodPost, t.LogoutURL"}]` |  |  |  |  |  |
| IP geolocation | funzionalità |  | Pocket ID server |  | Downloads the GeoLite2 City database into the cache folder and refreshes it when older than 14 days. | backend/internal/geolite | `[{"at": "backend/internal/geolite/download.go:36", "has": "http.MethodGet, downloadURL"}, {"at": "backend/internal/geolite/refresh.go:18", "has": "databaseMaxAge = 14 * 24 * time.Hour"}]` |  |  |  |  |  |
| MCP server | funzionalità |  | Pocket ID server |  | Model Context Protocol endpoint at /mcp exposing administration tools and documentation search. | backend/internal/mcp, backend/internal/users/tools.go, backend/internal/usergroups/tools.go, backend/internal/oidc/client_tools.go | `[{"at": "backend/internal/mcp/module.go:64", "has": "r.Dispatch(method, authz.MCPPath, m.serve)"}]` |  |  |  |  |  |
| Telemetry forwarding | funzionalità |  | Pocket ID server |  | Receives browser traces and forwards them to the OTLP traces endpoint. | backend/internal/tracing | `[{"at": "backend/internal/tracing/telemetry_controller.go:39", "has": "/internal/telemetry/traces"}]` |  |  |  |  |  |
| Version check | funzionalità |  | Pocket ID server |  | Reads the latest release from GitHub, shares it through the kv table and reports warnings to administrators. | backend/internal/environment | `[{"at": "backend/internal/environment/service.go:114", "has": "versionCheckURL"}]` |  |  |  |  |  |
| Admin command line | funzionalità |  | Pocket ID server |  | Cobra subcommands of the pocket-id binary: one-time access token, key rotation, export, import, healthcheck, version. | backend/internal/cmds, backend/internal/backup | `[{"at": "backend/internal/cmds/one_time_access_token.go:118", "has": "onetimeaccess.StoreToken("}]` |  |  |  |  |  |
| Actor runtime | servizio o API |  | Pocket ID server |  | Francis actor host, embedded by default, that runs sessions, tokens, settings, sync actors and cron jobs. | backend/internal/bootstrap/actors_bootstrap.go | `[{"at": "backend/internal/bootstrap/actors_bootstrap.go:51", "has": "Starting the embedded Francis runtime"}]` |  |  |  |  |  |
| API key expiry job | lavoro a orario |  | Pocket ID server |  | Daily cron job at midnight that emails users whose API keys expire soon. | backend/internal/apikey/expiry_job.go | `[{"at": "backend/internal/apikey/expiry_job.go:36", "has": "cronjob.WithCron(\"0 0 * * *\")"}]` |  |  |  |  |  |
| Audit log retention job | lavoro a orario |  | Pocket ID server |  | Daily job that deletes audit log entries older than AUDIT_LOG_RETENTION_DAYS. | backend/internal/auditlogs/cleanup_job.go | `[{"at": "backend/internal/auditlogs/cleanup_job.go:17", "has": "cleanupJobInterval = 24 * time.Hour"}]` |  |  |  |  |  |
| OIDC cleanup job | lavoro a orario |  | Pocket ID server |  | Daily job that deletes expired OAuth2 sessions, client assertion JTIs and old interaction sessions. | backend/internal/oidc/cleanup_job.go, backend/internal/oidc/cleanup.go | `[{"at": "backend/internal/oidc/cleanup_job.go:54", "has": "cronjob.WithInterval(cleanupJobInterval)"}, {"at": "backend/internal/oidc/cleanup.go:19", "has": "Delete(&OAuth2Session{}"}]` |  |  |  |  |  |
| Unverified sign-up cleanup job | lavoro a orario |  | Pocket ID server |  | Hourly job that removes non-admin accounts whose email verification deadline passed. | backend/internal/usersignup/cleanup_job.go | `[{"at": "backend/internal/usersignup/cleanup_job.go:89", "has": "email_verification_deadline < ?"}]` |  |  |  |  |  |
| WebAuthn cleanup job | lavoro a orario |  | Pocket ID server |  | Daily job that clears expired WebAuthn sessions and re-authentication tokens. | backend/internal/webauthn/cleanup_job.go | `[{"at": "backend/internal/webauthn/cleanup_job.go:62", "has": "clearWebauthnSessions"}, {"at": "backend/internal/webauthn/cleanup_job.go:74", "has": "clearReauthenticationTokens"}]` |  |  |  |  |  |
| Passkey metadata job | lavoro a orario |  | Pocket ID server |  | Hourly job that downloads the FIDO metadata blobs into file storage and records the current version in the kv table. | backend/internal/webauthn/metadata_job.go | `[{"at": "backend/internal/webauthn/metadata_job.go:161", "has": "cronjob.WithInterval(metadataJobInterval)"}, {"at": "backend/internal/webauthn/metadata_job.go:284", "has": "j.httpClient.Do(req)"}]` |  |  |  |  |  |
| Temporary file cleanup job | lavoro a orario |  | Pocket ID server |  | Job every 12 hours that deletes leftover temporary files of the filesystem storage. | backend/internal/storage/cleanup_job.go | `[{"at": "backend/internal/storage/cleanup_job.go:20", "has": "cronjob.WithInterval(12*time.Hour)"}]` |  |  |  |  |  |
| Analytics heartbeat job | lavoro a orario |  | Pocket ID server |  | Daily heartbeat of the instance ID to the Pocket ID analytics endpoint, only in production and unless ANALYTICS_DISABLED. | backend/internal/analytics | `[{"at": "backend/internal/analytics/job.go:36", "has": "cronjob.WithInterval(24*time.Hour)"}, {"at": "backend/internal/analytics/job.go:85", "has": "http.MethodPost, heartbeatUrl"}]` |  |  |  |  |  |
| Database | database |  | Pocket ID | SQLite, Postgres | Relational schema managed by SQL migrations, in SQLite by default or PostgreSQL when DB_CONNECTION_STRING starts with postgres://. | backend/resources/migrations, backend/internal/model, backend/internal/bootstrap/db_bootstrap.go | `[{"at": "backend/internal/bootstrap/bootstrap.go:57", "has": "NewDatabase(ctx)"}, {"at": "backend/resources/migrations/postgres/20261114130000_baseline.sql:221", "has": "CREATE TABLE users ("}]` |  |  |  |  |  |
| Users | entità |  | Database |  | User accounts: username, email, names, locale, admin flag, LDAP id, verification state. | store:database/users, store:database/user_groups_users | `[{"at": "backend/resources/migrations/postgres/20261114130000_baseline.sql:221", "has": "CREATE TABLE users ("}]` |  |  |  |  |  |
| User groups | entità |  | Database |  | Groups and their memberships. | store:database/user_groups, store:database/user_groups_users | `[{"at": "backend/resources/migrations/postgres/20261114130000_baseline.sql:206", "has": "CREATE TABLE user_groups ("}]` |  |  |  |  |  |
| Passkey credentials | entità |  | Database |  | Registered WebAuthn public keys of each user. | store:database/webauthn_credentials | `[{"at": "backend/resources/migrations/postgres/20261114130000_baseline.sql:238", "has": "CREATE TABLE webauthn_credentials ("}]` |  |  |  |  |  |
| WebAuthn challenges | entità |  | Database |  | Pending WebAuthn challenges and short-lived re-authentication tokens. | store:database/webauthn_sessions, store:database/reauthentication_tokens | `[{"at": "backend/resources/migrations/postgres/20261114130000_baseline.sql:253", "has": "CREATE TABLE webauthn_sessions ("}]` |  |  |  |  |  |
| OIDC clients | entità |  | Database |  | Registered clients, their allowed groups and the users' authorizations. | store:database/oidc_clients, store:database/oidc_clients_allowed_user_groups, store:database/user_authorized_oidc_clients | `[{"at": "backend/resources/migrations/postgres/20261114130000_baseline.sql:115", "has": "CREATE TABLE oidc_clients ("}]` |  |  |  |  |  |
| OAuth2 sessions | entità |  | Database |  | Authorization codes, access, refresh and device tokens stored by the fosite store, and used client assertion JTIs. | store:database/oauth2_sessions, store:database/oauth2_jtis | `[{"at": "backend/resources/migrations/postgres/20261114130000_baseline.sql:92", "has": "CREATE TABLE oauth2_sessions ("}]` |  |  |  |  |  |
| Authorization interactions | entità |  | Database |  | State of an authorization request waiting for sign-in or consent. | store:database/interaction_sessions | `[{"at": "backend/resources/migrations/postgres/20261114130000_baseline.sql:65", "has": "CREATE TABLE interaction_sessions ("}]` |  |  |  |  |  |
| API keys | entità |  | Database |  | Hashed personal API keys with scopes and expiry. | store:database/api_keys | `[{"at": "backend/resources/migrations/postgres/20261114130000_baseline.sql:5", "has": "CREATE TABLE api_keys ("}]` |  |  |  |  |  |
| Protected APIs | entità |  | Database |  | Resource APIs, their permissions and client grants. | store:database/apis, store:database/api_permissions, store:database/oidc_clients_allowed_apis, store:database/oidc_clients_allowed_api_permissions | `[{"at": "backend/resources/migrations/postgres/20261114130000_baseline.sql:31", "has": "CREATE TABLE apis ("}]` |  |  |  |  |  |
| Audit logs | entità |  | Database |  | Sign-in and account events with IP, user agent and location. | store:database/audit_logs | `[{"at": "backend/resources/migrations/postgres/20261114130000_baseline.sql:40", "has": "CREATE TABLE audit_logs ("}]` |  |  |  |  |  |
| Custom claims | entità |  | Database |  | Key-value claims attached to users or groups. | store:database/custom_claims | `[{"at": "backend/resources/migrations/postgres/20261114130000_baseline.sql:55", "has": "CREATE TABLE custom_claims ("}]` |  |  |  |  |  |
| Claim mapping policies and scopes | entità |  | Database |  | Claim mapping policies and custom scopes of clients. | store:database/oidc_claim_mapping_policies, store:database/oidc_custom_scopes | `[{"at": "backend/resources/migrations/postgres/20261114130000_baseline.sql:107", "has": "CREATE TABLE oidc_claim_mapping_policies ("}]` |  |  |  |  |  |
| SCIM service providers | entità |  | Database |  | SCIM endpoint settings of a client. | store:database/scim_service_providers | `[{"at": "backend/resources/migrations/postgres/20261114130000_baseline.sql:181", "has": "CREATE TABLE scim_service_providers ("}]` |  |  |  |  |  |
| Key-value records | entità |  | Database |  | Instance ID, latest release and FIDO metadata versions shared between replicas. | store:database/kv | `[{"at": "backend/resources/migrations/postgres/20261114130000_baseline.sql:80", "has": "CREATE TABLE kv ("}]` |  |  |  |  |  |
| Actor state store | database |  | Pocket ID | SQLite, Postgres | State of the Francis actors, in its own SQLite file francis.db or in the PostgreSQL database. | backend/internal/bootstrap/actors_bootstrap.go::ActorsProviderOptions | `[{"at": "backend/internal/bootstrap/actors_bootstrap.go:246", "has": "SqliteConnString(\"francis.db\")"}]` |  |  |  |  |  |
| User sessions | entità |  | Actor state store |  | All browser sessions of one user, in one actor keyed by the user ID. | backend/internal/session/actor.go | `[{"at": "backend/internal/session/actor.go:24", "has": "ActorType = \"UserSessions\""}]` |  |  |  |  |  |
| One-time access tokens | entità |  | Actor state store |  | Single-use login codes with expiry. | backend/internal/onetimeaccess/actor.go | `[{"at": "backend/internal/onetimeaccess/actor.go:19", "has": "TokenActorType = \"OneTimeAccessToken\""}]` |  |  |  |  |  |
| Signup tokens | entità |  | Actor state store |  | Signup invitation tokens with usage counts. | backend/internal/usersignup/actor.go | `[{"at": "backend/internal/usersignup/actor.go:21", "has": "SignupTokenActorType = \"SignupToken\""}]` |  |  |  |  |  |
| Email verification tokens | entità |  | Actor state store |  | Pending email verification and email change tokens. | backend/internal/emailverification/actor.go | `[{"at": "backend/internal/emailverification/actor.go:16", "has": "ActorType = \"EmailVerification\""}]` |  |  |  |  |  |
| Device sign-in requests | entità |  | Actor state store |  | Pending requests of a new device waiting for approval. | backend/internal/devicelogin/actor.go | `[{"at": "backend/internal/devicelogin/actor.go:15", "has": "requestActorType"}]` |  |  |  |  |  |
| Application settings | entità |  | Actor state store |  | Saved application configuration held by the singleton AppConfig actor. | backend/internal/appconfig/appconfig_actor.go | `[{"at": "backend/internal/appconfig/appconfig_actor.go:24", "has": "AppConfigActorType = \"AppConfig\""}]` |  |  |  |  |  |
| File storage | filesystem |  | Pocket ID |  | Uploaded files (profile pictures, client logos, application assets, FIDO blobs) on the filesystem (data/uploads), in the database table storage or in S3, by FILE_BACKEND. | backend/internal/storage, store:database/storage | `[{"at": "backend/internal/bootstrap/bootstrap.go:76", "has": "InitStorage(ctx, db)"}, {"at": "backend/internal/storage/filesystem.go:45", "has": "func (s *filesystemStorage) Save("}]` |  |  |  |  |  |
| Cache folder | filesystem |  | Pocket ID |  | Local folder (CACHE_PATH, default cache) that holds the GeoLite2 City database. | backend/internal/common/env_config.go::CachePath | `[{"at": "backend/internal/bootstrap/bootstrap.go:90", "has": "storage.NewFilesystemStorage(common.EnvConfig.CachePath)"}]` |  |  |  |  |  |
| Embedded resources | filesystem |  | Pocket ID |  | Files compiled into the binary: email templates, translations, images, default images, migrations and fonts. | backend/resources | `[{"at": "backend/resources/files.go:7", "has": "//go:embed email-templates/*.tmpl"}]` |  |  |  |  |  |
| Email template sources | altro |  | Pocket ID |  | React Email sources rendered by build.ts into the Go templates of backend/resources/email-templates. | packages/email-templates | `[{"at": "packages/email-templates/build.ts:5", "has": "../../backend/resources/email-templates"}]` |  |  |  |  |  |
| UI component library | altro |  | Pocket ID |  | Workspace Svelte component library @pocket-id/ui used by the web interface. | packages/ui | `[{"at": "packages/ui/package.json:54", "has": "svelte-package"}]` |  |  |  |  |  |
| End-to-end tests | altro |  | Pocket ID |  | Playwright suite with Docker Compose and Kubernetes setups that runs against a test build of the server. | packages/tests | `[{"at": "packages/tests/package.json:6", "has": "playwright test"}]` |  |  |  |  |  |
| Container images | altro |  | Pocket ID |  | Dockerfiles, GoReleaser configuration and the production compose file that runs the image on port 1411. | docker, docker-compose.yml, .goreleaser.yaml, depot.json, .dockerignore | `[{"at": "docker/Dockerfile:67", "has": "/app/pocket-id"}, {"at": ".goreleaser.yaml:123", "has": "pocketid/pocket-id"}]` |  |  |  |  |  |
| Helm chart | altro |  | Pocket ID |  | Helm chart to deploy Pocket ID on Kubernetes, linted and tested in CI. | charts/pocket-id | `[{"at": ".github/workflows/ci.yml:261", "has": "helm lint charts/pocket-id --strict"}]` |  |  |  |  |  |
| Translations | altro |  | Pocket ID |  | Locale message files of the interface and emails, synchronized with Crowdin. | frontend/messages, crowdin.yml, backend/resources/i18n | `[{"at": ".github/workflows/crowdin-download.yml:5", "has": "cron: \"0 3 * * 1\""}]` |  |  |  |  |  |
| CI and release workflows | altro |  | Pocket ID |  | GitHub Actions workflows for tests, lint, end-to-end tests, chart tests, next and release builds and translation sync. | .github, cliff.toml, .version, CHANGELOG.md | `[{"at": ".github/workflows/release.yml:257", "has": "args: release --clean --skip=validate --parallelism=4"}]` |  |  |  |  |  |
| Developer environment | altro |  | Pocket ID |  | Workspace scripts, dev container, VS Code launch configurations and helper scripts for development images and SBOMs. | .devcontainer, .vscode, scripts, package.json, pnpm-workspace.yaml, vite.config.ts, .vite-hooks, .node-version | `[{"at": "package.json:7", "has": "vp -C frontend run dev"}, {"at": ".devcontainer/devcontainer.json:24", "has": "go mod download"}]` |  |  |  |  |  |
| User | attore | external |  |  | Person who signs in with a passkey or a login code, manages their account, passkeys, API keys and authorized apps. |  | `[{"at": "frontend/src/routes/login/+page.svelte:51", "has": "webauthnService.finishLogin(authResponse)"}]` | frontend/src/routes/login/+page.svelte:49, frontend/src/routes/settings/account/account-form.svelte:84 |  |  |  |  |
| Administrator | attore | external |  |  | User with the admin flag who manages users, groups, clients, APIs and settings; the first one is created by the initial setup. |  | `[{"at": "frontend/src/routes/settings/admin/users/+page.svelte:85", "has": "userService.list("}]` | frontend/src/routes/settings/admin/users/+page.svelte:85, backend/internal/usersignup/service.go:185 |  |  |  |  |
| Relying party application | attore | external |  |  | Application registered as an OIDC client that redirects users to Pocket ID, exchanges codes for tokens and receives back-channel logout tokens. |  | `[{"at": "backend/internal/oidc/token_handler.go:35", "has": "h.provider.NewAccessRequest(ctx, c.Request, session)"}]` | backend/internal/oidc/token_handler.go:35, backend/internal/backchannellogout/service.go:347 |  |  |  |  |
| MCP client | attore | external |  |  | AI assistant or tool that calls the MCP endpoint with an OAuth access token. |  | `[{"at": "backend/internal/mcp/module.go:66", "has": "authz.MCPResourceMetadataPath"}]` | backend/internal/mcp/module.go:64 |  |  |  |  |
| Operator | attore | external |  |  | Person who deploys and runs the server and its command-line subcommands. |  | `[{"at": "backend/internal/cmds/root.go:21", "has": "bootstrap.Bootstrap(cmd.Context())"}]` | docker-compose.yml:7, backend/internal/cmds/root.go:21 |  |  |  |  |
| Developer | attore | external |  |  | Person who develops, tests and releases Pocket ID. |  | `[{"at": "package.json:7", "has": "vp -C frontend run dev"}]` | package.json:7, .vscode/launch.json:4 |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser that runs the web interface and holds the session cookies. |  | `[{"at": "frontend/src/routes/login/+page.svelte:22", "has": "@simplewebauthn/browser"}]` | frontend/src/routes/login/+page.svelte:22, frontend/src/lib/services/api-service.ts:13 |  |  |  |  |
| Passkey authenticator | dispositivo | external |  |  | Platform or roaming FIDO2 authenticator that creates and signs WebAuthn credentials. |  | `[{"at": "frontend/src/routes/login/+page.svelte:50", "has": "startAuthentication({ optionsJSON: loginOptions })"}]` | frontend/src/routes/login/+page.svelte:50, frontend/src/routes/settings/account/passkey-list.svelte:26 |  |  |  |  |
| SQLite | database | external |  |  | Default database engine of the application tables and of the actor state. |  | `[{"at": "backend/internal/common/env_config.go:198", "has": "\"sqlite\""}]` | backend/internal/common/env_config.go:198, backend/internal/bootstrap/actors_bootstrap.go:246 | sqlite | provider | default embedded database | database files in the data folder, opened through GORM and the Francis SQLite provider |
| Postgres | database | external |  |  | PostgreSQL server used instead of SQLite for the tables and the actor state. |  | `[{"at": "backend/internal/common/env_config.go:346", "has": "\"postgres://\""}]` | backend/internal/common/env_config.go:346, backend/internal/common/env_config.go:281 | postgresql | provider | optional relational database server, required for high availability | TCP connection from DB_CONNECTION_STRING starting with postgres:// |
| AWS S3 or compatible object storage | database | external |  |  | S3 bucket that holds uploads instead of the local filesystem. |  | `[{"at": "backend/internal/storage/s3.go:79", "has": "s.client.PutObject("}]` | backend/internal/storage/s3.go:79, backend/internal/common/env_config.go:94 | aws.s3 | provider | optional object storage of uploaded files | AWS SDK v2 PutObject and GetObject when FILE_BACKEND is s3 |
| SMTP server | servizio o API | external |  |  | Mail server that delivers verification, login code, invitation, new sign-in and API key expiry emails. |  | `[{"at": "backend/internal/email/module.go:256", "has": "Scheme: \"smtp\""}]` | backend/internal/email/module.go:248, backend/internal/appconfig/model.go:44 |  | provider | outgoing mail relay | SMTP connection built from the SMTP_* settings |
| LDAP directory | autenticazione | external |  |  | Directory server whose users and groups are imported when LDAP is enabled. |  | `[{"at": "backend/internal/ldapsync/service.go:115", "has": "client.Bind("}]` | backend/internal/ldapsync/service.go:107, backend/internal/appconfig/model.go:58 |  | provider | external source of users and groups | LDAP bind and search on LDAP_URL |
| SCIM service provider | servizio o API | external |  |  | SCIM endpoint of an OIDC client, kept in sync with its allowed users and groups. |  | `[{"at": "backend/internal/scimsync/service.go:285", "has": "\"/Groups\""}]` | backend/internal/scimsync/service.go:281, backend/internal/scimsync/service.go:285 |  | piattaforma di integrazione | downstream application that receives provisioned users and groups | SCIM 2.0 HTTP calls on /Users and /Groups |
| MaxMind GeoLite2 download | servizio o API | external |  |  | MaxMind download service of the GeoLite2 City database. |  | `[{"at": "backend/internal/common/env_config.go:44", "has": "download.maxmind.com"}]` | backend/internal/common/env_config.go:44, backend/internal/geolite/download.go:36 | maxmind | provider | IP geolocation database download | HTTPS GET with MAXMIND_LICENSE_KEY, or GEOLITE_DB_URL |
| FIDO Alliance Metadata Service | servizio o API | external |  |  | FIDO metadata blobs used to name and check authenticators. |  | `[{"at": "backend/internal/common/env_config.go:54", "has": "mds.fidoalliance.org"}]` | backend/internal/common/env_config.go:54, backend/internal/webauthn/metadata_job.go:280 |  | provider | authenticator metadata source | HTTPS GET of the MDS and convenience metadata blobs |
| selfh.st icon library | servizio o API | external |  |  | Icon library searched for OIDC client logo presets. |  | `[{"at": "backend/internal/common/env_config.go:52", "has": "cdn.jsdelivr.net/gh/selfhst/icons@main"}]` | backend/internal/common/env_config.go:52, backend/internal/logopreset/service.go:103 |  | provider | logo preset index | HTTPS GET of index.json through jsDelivr (ICON_LIBRARY_URL) |
| GitHub | servizio o API | external |  |  | GitHub releases API queried by the version check, and release downloads of the upgrade tool. |  | `[{"at": "backend/internal/environment/service.go:24", "has": "api.github.com/repos/pocket-id/pocket-id/releases/latest"}]` | backend/internal/environment/service.go:24, backend/internal/bootstrap/upgrade_tool_bootstrap.go:66 | github | provider | source of the latest release and of the upgrade tool | HTTPS GET of the releases API and of release downloads |
| Pocket ID analytics service | servizio o API | external |  |  | Endpoint of the Pocket ID project that counts running instances. |  | `[{"at": "backend/internal/analytics/job.go:19", "has": "analytics.pocket-id.org/heartbeat"}]` | backend/internal/analytics/job.go:19 |  | provider | anonymous usage heartbeat receiver | daily HTTPS POST |
| Pocket ID documentation site | servizio o API | external |  |  | Project documentation site read by the MCP server. |  | `[{"at": "backend/internal/mcp/docs.go:26", "has": "pocket-id.org/docs-index.json"}]` | backend/internal/mcp/docs.go:26, backend/internal/mcp/docs.go:150 |  | provider | documentation index for the MCP documentation tools | HTTPS GET of docs-index.json, cached for 24 hours |
| OpenTelemetry Collector | servizio o API | external |  |  | OTLP endpoint that receives server telemetry and forwarded browser traces. |  | `[{"at": "backend/internal/tracing/telemetry_controller.go:159", "has": "OTEL_EXPORTER_OTLP_ENDPOINT"}]` | backend/internal/tracing/telemetry_controller.go:159, backend/internal/bootstrap/observability_boostrap.go:146 | otel-collector | provider | optional receiver of traces, metrics and logs | OTLP export configured by the OTEL_* variables |
| Standalone Francis runtime | servizio o API | external |  |  | Separate Francis runtime that owns actor state when the embedded one is not used. |  | `[{"at": "backend/internal/bootstrap/actors_bootstrap.go:54", "has": "Connecting to a standalone Francis runtime"}]` | backend/internal/common/env_config.go:150, backend/internal/bootstrap/actors_bootstrap.go:54 |  | provider | shared actor runtime for several Pocket ID hosts | network connection to FRANCIS_RUNTIME_ADDRESS |
| Crowdin | servizio o API | external |  |  | Translation platform that receives source messages and returns translations. |  | `[{"at": ".github/workflows/crowdin-upload.yml:30", "has": "crowdin/github-action@"}]` | .github/workflows/crowdin-download.yml:46, .github/workflows/crowdin-upload.yml:30 | crowdin | provider | translation management | crowdin/github-action upload on main and weekly download |
| Github Actions | servizio o API | external |  |  | Runs tests, lint, end-to-end tests, chart tests and releases. |  | `[{"at": ".github/workflows/ci.yml:183", "has": "go test \"-tags=exclude_frontend,unit\" -v ./..."}]` | .github/workflows/ci.yml:183, .github/workflows/release.yml:253 | github.actions | provider | CI and release runner | workflows on pull requests, pushes, schedules and manual dispatch |
| Docker Hub | altro | external |  |  | Hosts the pocketid/pocket-id images. |  | `[{"at": ".goreleaser.yaml:123", "has": "pocketid/pocket-id"}]` | .goreleaser.yaml:123, docker-compose.yml:3 | docker-hub | provider | published image registry and base image source | image push by GoReleaser, image pull by compose |
| GitHub Container Registry | altro | external |  |  | Hosts ghcr.io copies of the release images. |  | `[{"at": ".goreleaser.yaml:124", "has": "ghcr.io/"}]` | .goreleaser.yaml:124 |  | provider | secondary published image registry | image push by GoReleaser |

## 4. Flows

### Passkey sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Sign-in screen, Passkey authenticator, Passkey authentication, WebAuthn challenges, Passkey credentials, Audit log, Audit logs, Session management, User sessions, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign-in screen | Sign in with passkey button on /login |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User sessions | a new session of the user |
| state change | Browser | session token cookie set |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Sign-in screen | passkey sign-in click | attiva | frontend/src/routes/login/+page.svelte:49 | webauthnService.getLoginOptions() |
| 2 | Sign-in screen | Passkey authentication | request for login options (GET /api/webauthn/login/start) | chiama | backend/internal/webauthn/module.go:110 | /webauthn/login/start |
| 3 | Passkey authentication | WebAuthn challenges | login challenge | scrive | backend/internal/webauthn/service.go:349 | Create(&sessionToStore) |
| 4 | Passkey authentication | Browser | WebAuthn session id cookie | scrive | backend/internal/webauthn/handler.go:95 | cookie.AddSessionIdCookie( |
| 5 | Sign-in screen | Passkey authenticator | credential request options and signed assertion | chiama | frontend/src/routes/login/+page.svelte:50 | startAuthentication({ optionsJSON: loginOptions }) |
| 6 | Sign-in screen | Passkey authentication | signed assertion (POST /api/webauthn/login/finish) | chiama | frontend/src/routes/login/+page.svelte:51 | webauthnService.finishLogin(authResponse) |
| 7 | WebAuthn challenges | Passkey authentication | stored challenge, deleted when read | legge | backend/internal/webauthn/service.go:373 | Delete(&storedSession, "id = ?", sessionID) |
| 8 | Passkey credentials | Passkey authentication | public key credentials of the user named by the user handle | legge | backend/internal/webauthn/service.go:665 | Find(&user.credentials, "user_id = ?", userID) |
| 9 | Passkey authentication | Audit log | sign-in event with IP and user agent | chiama | backend/internal/webauthn/service.go:417 | s.auditLog.CreateSignIn( |
| 10 | Audit log | Audit logs | sign-in entry | scrive | backend/internal/auditlogs/signin.go:28 | s.Create(ctx, event, ipAddress, userAgent, userID, data, tx) |
| 11 | Passkey authentication | Session management | new session for the user | chiama | backend/internal/webauthn/service.go:428 | s.sessions.Create( |
| 12 | Session management | User sessions | session record | scrive | backend/internal/session/service.go:73 | MethodCreate |
| 13 | Passkey authentication | Browser | session token cookie | scrive | backend/internal/webauthn/handler.go:128 | cookie.AddSignInSessionTokenCookie( |

### Passkey registration

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Account settings screen, Sign-up screens, Passkey authenticator, Passkey authentication, WebAuthn challenges, Passkey credentials |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Account settings screen | Add passkey button |
| controllo dell'interfaccia | Sign-up screens | Add passkey step of the sign-up |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Passkey credentials | a credential stored for the user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Account settings screen | add passkey click | attiva | frontend/src/routes/settings/account/passkey-list.svelte:26 | webauthnService.getRegistrationOptions() |
| 2 | Account settings screen | Passkey authentication | request for registration options (GET /api/webauthn/register/start) | chiama | backend/internal/webauthn/module.go:107 | /webauthn/register/start |
| 3 | Passkey authentication | WebAuthn challenges | registration challenge | scrive | backend/internal/webauthn/service.go:175 | Create(&sessionToStore) |
| 4 | Account settings screen | Passkey authenticator | credential creation options and attestation | chiama | frontend/src/routes/settings/account/passkey-list.svelte:27 | startRegistration |
| 5 | Account settings screen | Passkey authentication | attestation (POST /api/webauthn/register/finish) | chiama | frontend/src/routes/settings/account/passkey-list.svelte:28 | webauthnService.finishRegistration(attResp) |
| 6 | Sign-up screens | Passkey authentication | first passkey of a new account | chiama | frontend/src/routes/signup/add-passkey/+page.svelte:35 | webauthnService.finishRegistration(response) |
| 7 | Passkey authentication | Passkey credentials | new public key credential | scrive | backend/internal/webauthn/service.go:290 | Create(&credentialToStore) |

### OIDC authorization

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Relying party application, OpenID Connect provider, Authorization interactions, Authorization interaction screen, Passkey authentication, OAuth2 sessions |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | OpenID Connect provider | GET or POST /authorize |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Relying party application | authorization code |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Relying party application | OpenID Connect provider | authorization request through the browser (GET /authorize) | attiva | backend/internal/oidc/module.go:224 | authorize.GET("/authorize" |
| 2 | OpenID Connect provider | Authorization interactions | pending interaction | scrive | backend/internal/oidc/interaction_session_service.go:27 | Create(&interactionSession) |
| 3 | OpenID Connect provider | Authorization interaction screen | redirect to /interaction with the interaction id | chiama | backend/internal/oidc/authorization_handler.go:116 | "/interaction?interaction=" |
| 4 | Authorization interaction screen | Passkey authentication | passkey sign-in when no session exists | chiama | frontend/src/routes/interaction/+page.svelte:112 | webauthnService.finishLogin(authResponse) |
| 5 | Authorization interaction screen | OpenID Connect provider | completed interaction step (POST /api/oidc/interactions/:id/complete) | chiama | frontend/src/routes/interaction/+page.svelte:129 | oidcService.completeAuthorizeInteractionStep( |
| 6 | Authorization interactions | OpenID Connect provider | stored interaction state | legge | backend/internal/oidc/interaction_session_service.go:40 | First(&interactionSession, "id = ?", id) |
| 7 | OpenID Connect provider | OAuth2 sessions | authorization code session | scrive | backend/internal/oidc/store.go:351 | func (s *Store) CreateAuthorizeCodeSession( |
| 8 | OpenID Connect provider | Relying party application | authorization code in the redirect | trasferisce | backend/internal/oidc/authorization_handler.go:130 | h.provider.WriteAuthorizeResponse( |

### Token issuance and user info

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Relying party application, OpenID Connect provider, OAuth2 sessions |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | OpenID Connect provider | POST /api/oidc/token and GET /api/oidc/userinfo |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | OAuth2 sessions | token sessions stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Relying party application | OpenID Connect provider | token request with code, refresh token, device code or client credentials (POST /api/oidc/token) | chiama | backend/internal/oidc/module.go:252 | /oidc/token |
| 2 | OAuth2 sessions | OpenID Connect provider | stored authorization code session | legge | backend/internal/oidc/store.go:355 | func (s *Store) GetAuthorizeCodeSession( |
| 3 | OpenID Connect provider | OAuth2 sessions | access and refresh token sessions | scrive | backend/internal/oidc/store.go:377 | func (s *Store) CreateAccessTokenSession( |
| 4 | OpenID Connect provider | Relying party application | ID, access and refresh tokens | trasferisce | backend/internal/oidc/token_handler.go:125 | h.provider.NewAccessResponse( |
| 5 | Relying party application | OpenID Connect provider | user info request with the access token | chiama | backend/internal/oidc/module.go:254 | /oidc/userinfo |
| 6 | OAuth2 sessions | OpenID Connect provider | access token session | legge | backend/internal/oidc/userinfo_handler.go:29 | h.provider.IntrospectToken( |
| 7 | OpenID Connect provider | Relying party application | user claims | trasferisce | backend/internal/oidc/userinfo_handler.go:72 | h.claimsService.buildClaims( |

### Device authorization grant

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Relying party application, OpenID Connect provider, User, Device code approval screen |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | OpenID Connect provider | POST /api/oidc/device/authorize |
| controllo dell'interfaccia | Device code approval screen | user code form on /device |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Relying party application | tokens after approval |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Relying party application | OpenID Connect provider | device authorization request (POST /api/oidc/device/authorize) | chiama | backend/internal/oidc/module.go:275 | /oidc/device/authorize |
| 2 | User | Device code approval screen | user code typed on /device | attiva | frontend/src/routes/device/+page.svelte:121 | oidcService.getDeviceCodeInfo(normalizedUserCode) |
| 3 | Device code approval screen | OpenID Connect provider | user code and approved scopes (POST /api/oidc/device/verify) | chiama | frontend/src/routes/device/+page.svelte:132 | oidcService.verifyDeviceCode(normalizedUserCode, selectedScopes) |
| 4 | Relying party application | OpenID Connect provider | device code polled at the token endpoint | chiama | backend/internal/oidc/token_handler.go:106 | fosite.GrantTypeDeviceCode |

### Login code sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Login code and email sign-in screens, One-time access codes, One-time access tokens, Email delivery, SMTP server, Session management, User sessions, Administrator, User administration screens, Operator, Admin command line |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login code and email sign-in screens | login code and email forms |
| controllo dell'interfaccia | User administration screens | login code dialog |
| comando | Admin command line | pocket-id one-time-access-token |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User sessions | a new session |
| message | SMTP server | email with the login code |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Login code and email sign-in screens | email address for a login code | attiva | frontend/src/routes/login/alternative/email/+page.svelte:36 | requestOneTimeAccessEmailAsUnauthenticatedUser(values.email |
| 2 | Login code and email sign-in screens | One-time access codes | email request (POST /api/one-time-access-email) | chiama | backend/internal/onetimeaccess/module.go:95 | /one-time-access-email |
| 3 | Administrator | User administration screens | login code for a user | attiva | frontend/src/routes/settings/admin/users/login-code-dialog.svelte:48 | userService.createOneTimeAccessToken(user!.id, seconds) |
| 4 | User administration screens | One-time access codes | code or email request for a user (POST /api/admin/users/:id/one-time-access-token) | chiama | backend/internal/onetimeaccess/module.go:77 | /users/:id/one-time-access-token |
| 5 | Operator | Admin command line | one-time-access-token subcommand | attiva | backend/internal/cmds/one_time_access_token.go:23 | one-time-access-token [username or email] |
| 6 | Admin command line | One-time access tokens | token valid for one hour | scrive | backend/internal/cmds/one_time_access_token.go:118 | time.Hour |
| 7 | One-time access codes | Email delivery | code and login link | chiama | backend/internal/onetimeaccess/service.go:135 | s.emailSender.SendOneTimeAccessEmail( |
| 8 | Email delivery | SMTP server | one-time access email | trasferisce | backend/internal/email/module.go:228 | smtpConnString(dbConfig) |
| 9 | User | Login code and email sign-in screens | login code | attiva | frontend/src/routes/login/alternative/code/+page.svelte:65 | userService.exchangeOneTimeAccessToken(token) |
| 10 | Login code and email sign-in screens | One-time access codes | code exchange (POST /api/one-time-access-token) | chiama | backend/internal/onetimeaccess/module.go:89 | /one-time-access-token |
| 11 | One-time access codes | One-time access tokens | consume the token | scrive | backend/internal/onetimeaccess/service.go:183 | TokenActorType |
| 12 | One-time access codes | Session management | new session | chiama | backend/internal/onetimeaccess/service.go:251 | s.sessions.Create( |
| 13 | Session management | User sessions | session record | scrive | backend/internal/session/service.go:73 | MethodCreate |

### Sign-in approved from another device

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Sign in with another device screen, Device code approval screen, Device sign-in, Device sign-in requests, Session management, User sessions |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign in with another device screen | sign in with another device option |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User sessions | a session on the new device |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Sign in with another device screen | start of a device sign-in | attiva | frontend/src/routes/login/alternative/device/+page.svelte:71 | deviceLoginService.createRequest(controller.signal) |
| 2 | Sign in with another device screen | Device sign-in | new request (POST /api/device-login/requests) | chiama | backend/internal/devicelogin/module.go:88 | /device-login/requests |
| 3 | Device sign-in | Device sign-in requests | pending request with its code | scrive | backend/internal/devicelogin/service.go:310 | s.actService.Invoke(ctx, requestActorType |
| 4 | User | Device code approval screen | code shown on the new device, typed on a signed-in device | attiva | frontend/src/routes/device/+page.svelte:115 | deviceLoginService.inspectRequest(normalizedUserCode) |
| 5 | Device code approval screen | Device sign-in | approve or deny decision (POST /api/device-login/verification/decision) | chiama | backend/internal/devicelogin/module.go:107 | /device-login/verification/decision |
| 6 | Sign in with another device screen | Device sign-in | polling exchange of the approved request | chiama | frontend/src/routes/login/alternative/device/+page.svelte:95 | deviceLoginService.exchangeRequest(request.id |
| 7 | Device sign-in | Session management | session for the new device | chiama | backend/internal/devicelogin/service.go:232 | s.sessions.Create( |
| 8 | Session management | User sessions | session record | scrive | backend/internal/session/service.go:73 | MethodCreate |

### Account sign-up and initial setup

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Administrator, Sign-up screens, User administration screens, User sign-up, Signup tokens, User management, Users, Audit log, Session management, User sessions, Email verification |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign-up screens | sign-up and setup forms |
| controllo dell'interfaccia | User administration screens | signup tokens sheet |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Users | a new account |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | User administration screens | signup invitation settings | attiva | frontend/src/routes/settings/admin/users/signup-tokens-sheet.svelte:126 | userService.createSignupToken( |
| 2 | User administration screens | User sign-up | new signup token (POST /api/admin/signup-tokens) | chiama | backend/internal/usersignup/module.go:109 | /signup-tokens |
| 3 | User | Sign-up screens | name, username, email and optional token | attiva | frontend/src/routes/signup/+page.svelte:29 | userService.signup( |
| 4 | Sign-up screens | User sign-up | sign-up form (POST /api/signup) | chiama | backend/internal/usersignup/module.go:127 | "/signup" |
| 5 | User sign-up | Signup tokens | token consumption and usage count | scrive | backend/internal/usersignup/service.go:73 | SignupTokenActorType |
| 6 | Administrator | Sign-up screens | first administrator account | attiva | frontend/src/routes/signup/setup/+page.svelte:22 | userService.signupInitialUser( |
| 7 | Sign-up screens | User sign-up | initial setup (POST /api/signup/setup) | chiama | backend/internal/usersignup/module.go:137 | /signup/setup |
| 8 | User sign-up | User management | user to create | chiama | backend/internal/usersignup/service.go:135 | s.userCreator.CreateUserInternal( |
| 9 | User management | Users | new user row | scrive | backend/internal/users/service.go:372 | Create(&user) |
| 10 | User sign-up | Audit log | account created event | chiama | backend/internal/usersignup/service.go:152 | auditlogs.EventAccountCreated |
| 11 | User sign-up | Session management | session of the new account | chiama | backend/internal/usersignup/service.go:112 | s.sessions.Create( |
| 12 | Session management | User sessions | session record | scrive | backend/internal/session/service.go:73 | MethodCreate |
| 13 | User sign-up | Email verification | verification request for the new email | chiama | backend/internal/usersignup/service.go:118 | s.emailVerification.Send(ctx, config, user.ID) |

### Email address verification

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, Account settings screen, Email verification screen, Email verification, Email verification tokens, Email delivery, SMTP server, Users |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Email verification screen | link of the verification email |
| controllo dell'interfaccia | Account settings screen | email field of the account form |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Users | email verified or changed |
| message | SMTP server | verification email |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account settings screen | Email verification | verification email request (POST /api/users/me/send-email-verification) | chiama | frontend/src/routes/settings/account/+page.svelte:82 | .sendEmailVerification() |
| 2 | Email verification | Email verification tokens | issued token | scrive | backend/internal/emailverification/service.go:172 | MethodIssue |
| 3 | Email verification | Email delivery | verification link | chiama | backend/internal/emailverification/service.go:178 | s.emailSender.SendEmailVerification( |
| 4 | Email delivery | SMTP server | verification email | trasferisce | backend/internal/email/module.go:228 | smtpConnString(dbConfig) |
| 5 | User | Email verification screen | verification link opened | attiva | frontend/src/routes/verify-email/+page.ts:13 | .verifyEmail(token!) |
| 6 | Email verification screen | Email verification | token (POST /api/users/me/verify-email) | chiama | backend/internal/emailverification/module.go:77 | /users/me/verify-email |
| 7 | Email verification | Email verification tokens | token consumption | scrive | backend/internal/emailverification/service.go:198 | methodConsume |
| 8 | Email verification | Users | verified flag or new email address | scrive | backend/internal/emailverification/service.go:239 | query.Updates(updates) |
| 9 | Account settings screen | Email verification | pending email change (GET /api/users/me/email-change) | chiama | backend/internal/emailverification/module.go:82 | /users/me/email-change |

### Sessions and sign-out

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Administrator, Activity and sessions screen, Sign-out screen, User administration screens, End-session screen, Relying party application, Session management, User sessions, Passkey authentication, OpenID Connect provider |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Activity and sessions screen | revoke buttons of the session list |
| controllo dell'interfaccia | Sign-out screen | sign out link |
| rotta | OpenID Connect provider | GET /api/oidc/end-session |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User sessions | sessions revoked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Activity and sessions screen | revoke a session | attiva | frontend/src/routes/settings/audit-log/session-list.svelte:39 | sessionService.revoke(session.id) |
| 2 | Activity and sessions screen | Session management | session id (DELETE /api/sessions/:id) | chiama | backend/internal/session/module.go:71 | /sessions/:id |
| 3 | Session management | User sessions | revoked session | scrive | backend/internal/session/service.go:184 | methodRevoke |
| 4 | Administrator | User administration screens | sign out a user everywhere | attiva | frontend/src/routes/settings/admin/users/[id]/admin-session-list.svelte:64 | sessionService.revokeAllForUser(userId) |
| 5 | User administration screens | Session management | user id (DELETE /api/admin/users/:id/sessions) | chiama | backend/internal/session/module.go:94 | /users/:id/sessions |
| 6 | Session management | User sessions | all sessions of the user revoked | scrive | backend/internal/session/service.go:209 | methodRevokeAll |
| 7 | User | Sign-out screen | sign out | attiva | frontend/src/routes/logout/+page.svelte:25 | webauthnService.logout() |
| 8 | Sign-out screen | Passkey authentication | logout (POST /api/webauthn/logout) | chiama | backend/internal/webauthn/module.go:113 | /webauthn/logout |
| 9 | Relying party application | OpenID Connect provider | RP-initiated logout (GET /api/oidc/end-session) | attiva | backend/internal/oidc/module.go:270 | /oidc/end-session |
| 10 | End-session screen | OpenID Connect provider | logout confirmation (POST /api/oidc/end-session/confirm) | chiama | frontend/src/routes/end-session/+page.svelte:26 | oidcService.confirmEndSession(data.params) |

### Back-channel logout notification

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | User group management, OpenID Connect provider, LDAP synchronization, Back-channel logout, Relying party application |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | User group management | group membership or client access removed |

**Effects**

| kind | node | what |
| --- | --- | --- |
| message | Relying party application | logout token |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User group management | Back-channel logout | members who lost access to a client | chiama | backend/internal/usergroups/service.go:129 | s.backchannelLogout.NotifyLostGroupAccess( |
| 2 | OpenID Connect provider | Back-channel logout | revoked authorization of a user for a client | chiama | backend/internal/oidc/client_service.go:881 | PrepareAuthorizationNotification |
| 3 | LDAP synchronization | Back-channel logout | deprovisioned LDAP users | chiama | backend/internal/ldapsync/service.go:653 | PrepareUserNotifications |
| 4 | Back-channel logout | Relying party application | signed logout token posted to the client's back-channel logout URL | trasferisce | backend/internal/backchannellogout/service.go:347 | http.MethodPost, t.LogoutURL |

### Own profile editing

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, Account settings screen, User management, Users, File storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Account settings screen | account form |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Users | profile updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Account settings screen | profile changes and language | attiva | frontend/src/routes/settings/account/account-form.svelte:84 | userService.updateCurrent(data) |
| 2 | Account settings screen | User management | profile (PATCH /api/users/me) | chiama | backend/internal/users/module.go:145 | /users/me |
| 3 | User management | Users | updated user row | scrive | backend/internal/users/service.go:736 | Save(&user) |
| 4 | Account settings screen | User management | profile picture (PUT /api/users/me/profile-picture) | chiama | backend/internal/users/module.go:182 | /users/me/profile-picture |
| 5 | User management | File storage | profile picture file | scrive | backend/internal/users/service.go:224 | s.fileStorage.Save(ctx, profilePicturePath, profilePicture) |

### User and group administration

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, User administration screens, User group administration screens, User management, User group management, Claim mapping and custom claims, Users, User groups, Custom claims |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User administration screens | user forms |
| controllo dell'interfaccia | User group administration screens | group forms |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Users | users changed |
| state change | User groups | groups changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | User administration screens | new or edited user | attiva | frontend/src/routes/settings/admin/users/user-form.svelte:61 | userService.update(user.id, data) |
| 2 | User administration screens | User management | user (POST /api/admin/users, PATCH /api/admin/users/:id) | chiama | backend/internal/users/module.go:114 | admin.POST("/users" |
| 3 | User management | Users | user row | scrive | backend/internal/users/service.go:372 | Create(&user) |
| 4 | Administrator | User group administration screens | group and its members | attiva | frontend/src/routes/settings/admin/user-groups/[id]/+page.svelte:92 | userGroupService.updateUsers(group.id, userIds) |
| 5 | User group administration screens | User group management | members (PUT /api/admin/user-groups/:id/users) | chiama | backend/internal/usergroups/module.go:90 | /:id/users |
| 6 | User group management | User groups | group memberships replaced | scrive | backend/internal/usergroups/service.go:373 | Replace(users) |
| 7 | User group administration screens | Claim mapping and custom claims | custom claims of the group (PUT /api/admin/custom-claims/user-group/:userGroupId) | chiama | frontend/src/routes/settings/admin/user-groups/[id]/+page.svelte:87 | customClaimService.updateUserGroupCustomClaims( |
| 8 | Claim mapping and custom claims | Custom claims | claim rows of the group, created or updated by key | scrive | backend/internal/customclaims/service.go:180 | FirstOrCreate(&model.CustomClaim{}) |

### OIDC client administration

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, OIDC client administration screens, OpenID Connect provider, OIDC clients, File storage, Application assets, selfh.st icon library, Protected API management, Protected APIs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | OIDC client administration screens | client create sheet and detail page |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | OIDC clients | client created or changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | OIDC client administration screens | new client settings | attiva | frontend/src/routes/settings/admin/oidc-clients/oidc-client-create-sheet.svelte:62 | oidcService.createClient({ |
| 2 | OIDC client administration screens | OpenID Connect provider | client (POST /api/admin/oidc/clients) | chiama | backend/internal/oidc/module.go:297 | /oidc/clients |
| 3 | OpenID Connect provider | OIDC clients | client row | scrive | backend/internal/oidc/client_service.go:163 | Create(&client) |
| 4 | OIDC client administration screens | OpenID Connect provider | new client secret request | chiama | frontend/src/routes/settings/admin/oidc-clients/[id]/secrets-section.svelte:75 | oidcService.createClientSecret(client.id |
| 5 | OIDC client administration screens | OpenID Connect provider | client logo upload | chiama | frontend/src/routes/settings/admin/oidc-clients/[id]/+page.svelte:112 | oidcService.updateClientLogo( |
| 6 | OpenID Connect provider | File storage | client logo image | scrive | backend/internal/oidc/client_service.go:670 | s.fileStorage.Save(ctx, imagePath, strippedReader) |
| 7 | OIDC client administration screens | Application assets | logo preset search | chiama | frontend/src/routes/settings/admin/oidc-clients/oidc-client-logo-picker.svelte:87 | oidcService.searchLogoPresets(query, signal) |
| 8 | selfh.st icon library | Application assets | icon index.json, cached | legge | backend/internal/logopreset/service.go:110 | s.httpClient.Do(req) |
| 9 | OIDC client administration screens | Protected API management | API access granted to the client | chiama | frontend/src/routes/settings/admin/oidc-clients/[id]/api-access-section.svelte:57 | apisService.updateClientAccessForApi(entry.api.id, client.id |
| 10 | Protected API management | Protected APIs | client grant rows for the API and its permissions | scrive | backend/internal/api/service.go:517 | Create(&apiRows) |

### API key lifecycle and expiry notice

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, API keys screen, API key management, API keys, API key expiry job, Actor runtime, Email delivery, SMTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | API keys screen | create and renew key |
| orario | API key expiry job | cron 0 0 * * * |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | API keys | key stored |
| message | SMTP server | expiry notice |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | API keys screen | name, scopes and expiry of a new key | attiva | frontend/src/routes/settings/account/api-keys/api-key-sheet.svelte:89 | apiKeyService.create(data) |
| 2 | API keys screen | API key management | key request (POST /api/api-keys) | chiama | backend/internal/apikey/module.go:79 | AccountAPIKeysCreate |
| 3 | API key management | API keys | hashed key | scrive | backend/internal/apikey/service.go:81 | Create(&apiKey) |
| 4 | API keys screen | API key management | renewal with grace period (POST /api/api-keys/:id/renew) | chiama | frontend/src/routes/settings/account/api-keys/renew-api-key-dialog.svelte:49 | apiKeyService.renew( |
| 5 | API key management | API keys | renewed key | scrive | backend/internal/apikey/service.go:132 | Save(&apiKey) |
| 6 | Actor runtime | API key expiry job | daily trigger at midnight | attiva | backend/internal/apikey/expiry_job.go:36 | cronjob.WithCron("0 0 * * *") |
| 7 | API key expiry job | Email delivery | expiring key name and date | chiama | backend/internal/apikey/expiry_job.go:70 | j.email.SendAPIKeyExpiringSoon( |
| 8 | Email delivery | SMTP server | API key expiring soon email | trasferisce | backend/internal/email/module.go:228 | smtpConnString(dbConfig) |

### Claim mapping policy administration

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Claim mapping screens, Claim mapping and custom claims, Claim mapping policies and scopes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Claim mapping screens | policy create sheet and policy detail page |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Claim mapping policies and scopes | policy created or changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Claim mapping screens | name and claim mappings of a new policy | attiva | frontend/src/routes/settings/admin/claim-mappings/policy-create-sheet.svelte:60 | policyService.createClaimMappingPolicy({ |
| 2 | Claim mapping screens | Claim mapping and custom claims | policy (POST /api/admin/oidc/claim-mapping-policies) | chiama | backend/internal/claimmappingpolicy/module.go:39 | policies.POST("", authz.OidcClaimMappingPoliciesWrite |
| 3 | Claim mapping and custom claims | Claim mapping policies and scopes | policy row | scrive | backend/internal/claimmappingpolicy/service.go:268 | Create(&claimMappingPolicy) |
| 4 | Administrator | Claim mapping screens | edited claim mappings of a policy | attiva | frontend/src/routes/settings/admin/claim-mappings/[id]/+page.svelte:101 | policyService.updateClaimMappingPolicy(policy.id, { |
| 5 | Claim mapping and custom claims | Claim mapping policies and scopes | updated policy row | scrive | backend/internal/claimmappingpolicy/service.go:337 | Save(&claimMappingPolicy) |

### Protected API administration

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, API administration screens, Protected API management, Protected APIs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | API administration screens | API create sheet |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Protected APIs | API created |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | API administration screens | name and audience of a new API | attiva | frontend/src/routes/settings/admin/apis/api-create-sheet.svelte:35 | apisService.create(data) |
| 2 | API administration screens | Protected API management | API (POST /api/admin/apis) | chiama | backend/internal/api/module.go:126 | apis.POST("", authz.APIsWrite |
| 3 | Protected API management | Protected APIs | API row | scrive | backend/internal/api/service.go:126 | Create(&api) |

### Application configuration and assets

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Application configuration screens, Application configuration, Application settings, Application assets, File storage, Email delivery |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Application configuration screens | save buttons and asset pickers |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Application settings | configuration saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Application configuration screens | changed settings of a category | attiva | frontend/src/routes/settings/admin/application-configuration/[category]/+page.svelte:32 | appConfigService.update(updatedAppConfig) |
| 2 | Application configuration screens | Application configuration | settings (PATCH /api/admin/application-configuration) | chiama | backend/internal/appconfig/handler.go:46 | /application-configuration |
| 3 | Application configuration | Application settings | saved configuration | scrive | backend/internal/appconfig/service.go:286 | s.actSvc.Invoke(ctx, AppConfigActorType |
| 4 | Application configuration screens | Application assets | logo upload (PUT /api/admin/application-assets/logo) | chiama | backend/internal/appassets/module.go:95 | /application-assets/logo |
| 5 | Application assets | File storage | asset file | scrive | backend/internal/appassets/service.go:117 | s.storage.Save( |
| 6 | Application configuration screens | Application configuration | test email request (POST /api/admin/application-configuration/test-email) | chiama | backend/internal/appconfig/handler.go:48 | test-email |
| 7 | Application configuration | Email delivery | test email to the administrator | chiama | backend/internal/email/module.go:77 | func (m *Module) SendTestEmail( |

### LDAP user and group import

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | dati |
| nodes | Administrator, Application configuration screens, Actor runtime, LDAP synchronization, LDAP directory, User management, Users, User group management, User groups |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | LDAP synchronization | alarm every hour (PT1H) |
| controllo dell'interfaccia | Application configuration screens | LDAP sync button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Users | users created, updated or soft-deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Actor runtime | LDAP synchronization | hourly alarm | attiva | backend/internal/ldapsync/actor.go:128 | func (a *syncActor) Alarm( |
| 2 | Administrator | Application configuration screens | sync now | attiva | frontend/src/routes/settings/admin/application-configuration/forms/app-config-ldap-form.svelte:153 | appConfigService.syncLdap() |
| 3 | Application configuration screens | LDAP synchronization | manual sync (POST /api/admin/application-configuration/sync-ldap) | chiama | backend/internal/ldapsync/module.go:96 | sync-ldap |
| 4 | LDAP synchronization | LDAP directory | bind with the bind DN | chiama | backend/internal/ldapsync/service.go:115 | client.Bind( |
| 5 | LDAP directory | LDAP synchronization | user and group entries | legge | backend/internal/ldapsync/service.go:259 | client.Search(searchReq) |
| 6 | LDAP synchronization | User management | users to create | chiama | backend/internal/ldapsync/service.go:614 | s.users.CreateUserInternal( |
| 7 | LDAP synchronization | User group management | LDAP groups to create and the ids of their members | chiama | backend/internal/ldapsync/service.go:508 | s.groups.CreateInternal(ctx, desiredGroup.input, tx) |
| 8 | User group management | User groups | group memberships replaced | scrive | backend/internal/usergroups/service.go:373 | Replace(users) |
| 9 | User management | Users | imported user rows | scrive | backend/internal/users/service.go:372 | Create(&user) |

### SCIM provisioning to clients

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | dati |
| nodes | Administrator, OIDC client administration screens, Actor runtime, SCIM provisioning, SCIM service providers, OIDC clients, SCIM service provider |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | SCIM provisioning | hourly alarm |
| controllo dell'interfaccia | OIDC client administration screens | SCIM section of a client |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | SCIM service provider | remote users and groups in sync |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | OIDC client administration screens | sync now | attiva | frontend/src/routes/settings/admin/oidc-clients/[id]/scim-section.svelte:127 | scimService.syncServiceProvider( |
| 2 | OIDC client administration screens | SCIM provisioning | provider settings (POST /api/admin/scim/service-provider) | chiama | backend/internal/scimsync/module.go:65 | /scim/service-provider |
| 3 | SCIM provisioning | SCIM service providers | provider row | scrive | backend/internal/scimsync/service.go:148 | Create(&provider) |
| 4 | OIDC client administration screens | SCIM provisioning | manual sync (POST /api/admin/scim/service-provider/:id/sync) | chiama | backend/internal/scimsync/module.go:70 | /scim/service-provider/:id/sync |
| 5 | Actor runtime | SCIM provisioning | hourly alarm | attiva | backend/internal/scimsync/actor.go:113 | Interval: recurringSyncInterval |
| 6 | OIDC clients | SCIM provisioning | client with its allowed user groups | legge | backend/internal/scimsync/service.go:89 | Preload("OidcClient.AllowedUserGroups") |
| 7 | SCIM provisioning | SCIM service provider | users and groups listed, created, updated or deleted | trasferisce | backend/internal/scimsync/service.go:293 | s.syncUsers( |

### Audit trail and new sign-in email

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale, dati |
| nodes | Passkey authentication, Audit log, IP geolocation, Cache folder, Audit logs, Email delivery, SMTP server, User, Activity and sessions screen |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Audit log | a successful sign-in |
| controllo dell'interfaccia | Activity and sessions screen | audit log page |

**Effects**

| kind | node | what |
| --- | --- | --- |
| message | SMTP server | new sign-in email when EMAIL_LOGIN_NOTIFICATION_MODE asks for it |
| shown value | Activity and sessions screen | audit entries |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Audit log | IP geolocation | client IP address to locate | chiama | backend/internal/auditlogs/service.go:44 | s.ipLocator.GetLocationByIP(ctx, ipAddress) |
| 2 | Cache folder | IP geolocation | GeoLite2 City database opened from GEOLITE_DB_PATH | legge | backend/internal/geolite/service.go:118 | maxminddb.Open(s.dbPath) |
| 3 | Passkey authentication | Audit log | sign-in with IP, user agent and browser token | chiama | backend/internal/webauthn/service.go:417 | s.auditLog.CreateSignIn( |
| 4 | Audit logs | Audit log | earlier sign-ins of the user, to detect a new browser | legge | backend/internal/auditlogs/signin.go:79 | Where("user_id = ? AND event IN ?", userID, signInEvents) |
| 5 | Audit log | Audit logs | sign-in entry | scrive | backend/internal/auditlogs/signin.go:28 | s.Create(ctx, event, ipAddress, userAgent, userID, data, tx) |
| 6 | Audit log | Email delivery | new sign-in details: IP, location, device, method | chiama | backend/internal/auditlogs/signin.go:143 | s.emailSender.SendNewLogin( |
| 7 | Email delivery | SMTP server | new sign-in email | trasferisce | backend/internal/email/module.go:228 | smtpConnString(dbConfig) |
| 8 | User | Activity and sessions screen | audit log page | attiva | frontend/src/lib/components/audit-log-list.svelte:73 | auditLogService.listAllLogs( |
| 9 | Activity and sessions screen | Audit log | audit entries (GET /api/audit-logs) | chiama | backend/internal/auditlogs/module.go:100 | /audit-logs |

### MCP tool access

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | MCP client, MCP server, OpenID Connect provider, OAuth2 sessions, User management, Users, Pocket ID documentation site |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | MCP server | POST, GET and DELETE /api/admin/mcp |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | MCP client | tool results |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | MCP server | MCP client | protected resource metadata | trasferisce | backend/internal/mcp/module.go:66 | authz.MCPResourceMetadataPath |
| 2 | MCP client | MCP server | MCP requests on /api/admin/mcp with a bearer token | chiama | backend/internal/mcp/module.go:64 | r.Dispatch(method, authz.MCPPath, m.serve) |
| 3 | MCP server | OpenID Connect provider | bearer access token to verify | chiama | backend/internal/middleware/authenticator.go:204 | a.verifier.VerifyAccessToken(ctx, bearerToken(c)) |
| 4 | OAuth2 sessions | OpenID Connect provider | access token session and granted scopes | legge | backend/internal/oidc/store.go:384 | s.getRequesterSession(ctx, sessionKindAccessToken, signature) |
| 5 | MCP server | User management | create user tool call | chiama | backend/internal/users/tools.go:156 | h.service.CreateUser( |
| 6 | User management | Users | new user row | scrive | backend/internal/users/service.go:372 | Create(&user) |
| 7 | Pocket ID documentation site | MCP server | documentation index | legge | backend/internal/mcp/docs.go:157 | d.httpClient.Do(req) |

### Server start-up

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Operator, Pocket ID server, Database, File storage, Embedded resources, Actor runtime, Actor state store, Standalone Francis runtime |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Pocket ID server | pocket-id binary started without a subcommand |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Pocket ID server | listening on PORT (default 1411) |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Pocket ID server | container or binary start | attiva | docker/Dockerfile:67 | /app/pocket-id |
| 2 | Pocket ID server | Database | connection and migrations | chiama | backend/internal/bootstrap/bootstrap.go:57 | NewDatabase(ctx) |
| 3 | Embedded resources | Pocket ID server | embedded migrations, templates, translations and images | legge | backend/resources/files.go:7 | //go:embed |
| 4 | Pocket ID server | File storage | storage backend chosen by FILE_BACKEND | chiama | backend/internal/bootstrap/bootstrap.go:76 | InitStorage(ctx, db) |
| 5 | Pocket ID server | Actor runtime | actor host with cron jobs | chiama | backend/internal/bootstrap/bootstrap.go:123 | NewActors(actorsOpts) |
| 6 | Actor runtime | Actor state store | actor state provider | usa | backend/internal/bootstrap/actors_bootstrap.go:246 | SqliteConnString("francis.db") |
| 7 | Actor runtime | Standalone Francis runtime | connection when FRANCIS_RUNTIME_ADDRESS names one | chiama | backend/internal/bootstrap/actors_bootstrap.go:54 | Connecting to a standalone Francis runtime |

### Passkey metadata refresh

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico, dati |
| nodes | Actor runtime, Passkey metadata job, FIDO Alliance Metadata Service, File storage, Key-value records |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Passkey metadata job | every hour |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Key-value records | metadata version shared with replicas |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Actor runtime | Passkey metadata job | hourly trigger | attiva | backend/internal/webauthn/metadata_job.go:161 | cronjob.WithInterval(metadataJobInterval) |
| 2 | FIDO Alliance Metadata Service | Passkey metadata job | metadata blob | legge | backend/internal/webauthn/metadata_job.go:284 | j.httpClient.Do(req) |
| 3 | Passkey metadata job | File storage | blob file | scrive | backend/internal/webauthn/metadata_job.go:341 | j.storage.Save(ctx, state.Path, file) |
| 4 | Passkey metadata job | Key-value records | current blob version | scrive | backend/internal/webauthn/metadata_job.go:257 | Create(&model.KV{Key: blob.key |

### GeoLite database refresh

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico, dati |
| nodes | Pocket ID server, IP geolocation, MaxMind GeoLite2 download, Cache folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | IP geolocation | refresh when the database is older than 14 days, retried hourly |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Cache folder | fresh geolocation database |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Pocket ID server | IP geolocation | background service started when a licence key or URL is set | attiva | backend/internal/bootstrap/bootstrap.go:143 | svc.geoLiteModule.Run |
| 2 | MaxMind GeoLite2 download | IP geolocation | GeoLite2 City archive | legge | backend/internal/geolite/download.go:41 | httpClient.Do(req) |
| 3 | IP geolocation | Cache folder | GeoLite2-City.mmdb | scrive | backend/internal/geolite/download.go:104 | os.Rename(tmpName, targetPath) |

### Expired data cleanup

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico, dati |
| nodes | Actor runtime, OIDC cleanup job, OAuth2 sessions, Authorization interactions, Unverified sign-up cleanup job, Users, User management, WebAuthn cleanup job, WebAuthn challenges, Temporary file cleanup job, File storage, Audit log retention job, Audit logs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Actor runtime | cron jobs registered at start-up |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | OAuth2 sessions | expired rows removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Actor runtime | OIDC cleanup job | daily trigger | attiva | backend/internal/oidc/cleanup_job.go:54 | cronjob.WithInterval(cleanupJobInterval) |
| 2 | OIDC cleanup job | OAuth2 sessions | expired sessions deleted | scrive | backend/internal/oidc/cleanup.go:19 | Delete(&OAuth2Session{}, "expires_at < ?" |
| 3 | OIDC cleanup job | Authorization interactions | old interactions deleted | scrive | backend/internal/oidc/cleanup.go:35 | Delete(&InteractionSession{} |
| 4 | Actor runtime | Unverified sign-up cleanup job | hourly trigger | attiva | backend/internal/usersignup/cleanup_job.go:46 | cronjob.WithInterval(cleanupJobInterval) |
| 5 | Users | Unverified sign-up cleanup job | ids of unverified non-admin accounts past their deadline | legge | backend/internal/usersignup/cleanup_job.go:89 | email_verification_deadline < ? |
| 6 | Unverified sign-up cleanup job | User management | accounts to delete | chiama | backend/internal/usersignup/cleanup_job.go:103 | j.users.DeleteUser( |
| 7 | Actor runtime | WebAuthn cleanup job | daily trigger | attiva | backend/internal/webauthn/cleanup_job.go:48 | cronjob.WithInterval(cleanupJobInterval) |
| 8 | WebAuthn cleanup job | WebAuthn challenges | expired challenges and re-authentication tokens deleted | scrive | backend/internal/webauthn/cleanup_job.go:62 | clearWebauthnSessions |
| 9 | Actor runtime | Temporary file cleanup job | trigger every 12 hours | attiva | backend/internal/storage/cleanup_job.go:20 | cronjob.WithInterval(12*time.Hour) |
| 10 | Temporary file cleanup job | File storage | leftover temporary files deleted | scrive | backend/internal/storage/cleanup_job.go:49 | j.fileStorage.Delete(ctx, p.Path) |
| 11 | Actor runtime | Audit log retention job | daily trigger for entries past the retention | attiva | backend/internal/auditlogs/cleanup_job.go:31 | newCleanupJob("ClearAuditLogs", jobs.clearAuditLogs) |
| 12 | Audit log retention job | Audit logs | entries older than AUDIT_LOG_RETENTION_DAYS deleted | scrive | backend/internal/auditlogs/cleanup_job.go:63 | Delete(&AuditLog{}, "created_at < ?" |

### Release check and usage heartbeat

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Administrator, Version check, GitHub, Key-value records, Actor runtime, Analytics heartbeat job, Pocket ID analytics service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Version check | GET /api/version/latest |
| orario | Analytics heartbeat job | every 24 hours |

**Effects**

| kind | node | what |
| --- | --- | --- |
| message | Pocket ID analytics service | heartbeat |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Version check | latest version and warnings (GET /api/version/latest, GET /api/admin/warnings) | chiama | backend/internal/environment/module.go:38 | /version/latest |
| 2 | GitHub | Version check | latest release tag | legge | backend/internal/environment/service.go:119 | s.httpClient.Do(req) |
| 3 | Version check | Key-value records | latest release shared between replicas | scrive | backend/internal/environment/service.go:95 | Create(&model.KV{Key: latestVersionKey |
| 4 | Actor runtime | Analytics heartbeat job | daily trigger | attiva | backend/internal/analytics/job.go:36 | cronjob.WithInterval(24*time.Hour) |
| 5 | Analytics heartbeat job | Pocket ID analytics service | instance ID and version heartbeat | trasferisce | backend/internal/analytics/job.go:90 | j.httpClient.Do(req) |

### Browser trace forwarding

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Browser, Telemetry forwarding, OpenTelemetry Collector |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Telemetry forwarding | POST /internal/telemetry/traces |

**Effects**

| kind | node | what |
| --- | --- | --- |
| message | OpenTelemetry Collector | browser traces |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Telemetry forwarding | OTLP traces of the web interface (POST /internal/telemetry/traces) | chiama | backend/internal/tracing/telemetry_controller.go:39 | /internal/telemetry/traces |
| 2 | Telemetry forwarding | OpenTelemetry Collector | forwarded trace payload | trasferisce | backend/internal/tracing/telemetry_controller.go:75 | tc.client.Do(req) |

### Email template build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Email template sources, Embedded resources, Email delivery |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Email template sources | npm script build of pocketid-email-templates |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Embedded resources | templates regenerated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Email template sources | template build | attiva | packages/email-templates/package.json:6 | tsx build.ts |
| 2 | Email template sources | Embedded resources | rendered Go templates | scrive | packages/email-templates/build.ts:34 | fs.writeFileSync(templatePath, goTemplate) |
| 3 | Embedded resources | Email delivery | HTML and text templates | legge | backend/internal/email/module.go:324 | _html.tmpl |

### Continuous integration

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Pocket ID server, Web interface, UI component library, End-to-end tests, Helm chart |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push and pull request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Github Actions | check results |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Pocket ID server | Go unit tests on Linux and Windows | chiama | .github/workflows/ci.yml:183 | go test "-tags=exclude_frontend,unit" -v ./... |
| 2 | Github Actions | Web interface | svelte-check | chiama | .github/workflows/ci.yml:240 | vp -C frontend run check |
| 3 | Github Actions | UI component library | svelte-check of the library | chiama | .github/workflows/ci.yml:243 | vp -C packages/ui run check |
| 4 | Github Actions | End-to-end tests | sharded Playwright run | chiama | .github/workflows/ci.yml:481 | playwright test |
| 5 | End-to-end tests | Pocket ID server | test build started with Docker Compose | chiama | .github/workflows/ci.yml:444 | up -d --no-build |
| 6 | Github Actions | Helm chart | chart lint and template | chiama | .github/workflows/ci.yml:261 | helm lint charts/pocket-id --strict |

### Release publishing

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, Translations, Container images, Web interface, Docker Hub, GitHub Container Registry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | release workflow dispatch |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Docker Hub | new image tags |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | manual release dispatch | attiva | .github/workflows/release.yml:4 | workflow_dispatch: |
| 2 | Github Actions | Translations | translation download before release | chiama | .github/workflows/release.yml:30 | ./.github/workflows/crowdin-download.yml |
| 3 | Github Actions | Container images | GoReleaser release | chiama | .github/workflows/release.yml:257 | args: release --clean |
| 4 | Container images | Web interface | frontend build hook | chiama | .goreleaser.yaml:11 | vp -C frontend run build |
| 5 | Container images | Docker Hub | pocketid/pocket-id images | trasferisce | .goreleaser.yaml:123 | pocketid/pocket-id |
| 6 | Container images | GitHub Container Registry | ghcr.io images | trasferisce | .goreleaser.yaml:124 | ghcr.io/ |

### Translation sync

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Translations, Crowdin |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Github Actions | Mondays at 03:00 UTC |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Translations | updated locale files |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Translations | Crowdin | source messages uploaded on push to main | trasferisce | .github/workflows/crowdin-upload.yml:30 | crowdin/github-action@ |
| 2 | Github Actions | Crowdin | weekly download job | chiama | .github/workflows/crowdin-download.yml:5 | cron: "0 3 * * 1" |
| 3 | Crowdin | Translations | translated messages | scrive | .github/workflows/crowdin-download.yml:46 | crowdin/github-action@ |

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
| npm-package | frontend | frontend/package.json |
| npm-package | packages/ui | packages/ui/package.json |
| npm-package | packages/tests | packages/tests/package.json |
| npm-package | packages/email-templates | packages/email-templates/package.json |
| go-module | backend | backend/go.mod |
| helm-chart | charts/pocket-id | charts/pocket-id/Chart.yaml |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pocket-id-repo | support | workspace |  | no | . | pnpm | package.json | pnpm-lock.yaml | typescript, javascript, yaml | `[{"tool": "node", "version": "24", "declared_in": ".node-version"}, {"tool": "pnpm", "version": "11.28.3", "declared_in": "package.json"}]` | pnpm-workspace, vite-plus | pnpm workspace root of Pocket ID: scripts that run the frontend, the e2e suite and the checks; no product code of its own. |
| pocket-id-frontend | module | app | web | yes | frontend | pnpm | frontend/package.json | pnpm-lock.yaml | typescript, svelte, javascript, css, json | `[{"tool": "node", "version": "24", "declared_in": ".node-version"}]` | sveltekit, svelte, adapter-static, vite, tailwind, bits-ui, axios, simplewebauthn, paraglide-js, opentelemetry, zod | The SvelteKit web interface of Pocket ID: sign-in with passkeys, account settings and the admin pages for users, groups, OIDC clients and configuration. |
| @pocket-id/ui | module | library |  | no | packages/ui | pnpm | packages/ui/package.json | pnpm-lock.yaml | typescript, svelte, css | `[{"tool": "node", "version": "24", "declared_in": ".node-version"}]` | svelte, bits-ui, svelte-package | The Svelte components and design tokens of Pocket ID, used by the frontend. |
| pocket-id-tests | support | test |  | no | packages/tests | pnpm | packages/tests/package.json | pnpm-lock.yaml | typescript, yaml, shell, python | `[{"tool": "node", "version": "24", "declared_in": ".node-version"}]` | playwright, docker-compose, kind, jose | Playwright end-to-end suite of Pocket ID with the Docker Compose and kind stacks it runs against. |
| pocketid-email-templates | module | library |  | no | packages/email-templates | pnpm | packages/email-templates/package.json | pnpm-lock.yaml | typescript, tsx | `[{"tool": "node", "version": "24", "declared_in": ".node-version"}]` | react, react-email, tsx | React Email templates of the emails Pocket ID sends, compiled into Go templates under backend/resources/email-templates. |
| github.com/pocket-id/pocket-id/backend | module | app | web | yes | backend | go | backend/go.mod | backend/go.sum | go, sql | `[{"tool": "go", "version": "1.27.4", "declared_in": "backend/go.mod"}]` | gin, gorm, pgx, sqlite, fosite, go-webauthn, francis, go-ldap, aws-sdk-go-v2, maxminddb, opentelemetry, cobra, mcp-go-sdk, go-jose, jwx, caarlos0-env | The Pocket ID server in Go: the OIDC provider with passkey login, its REST API, LDAP sync and the embedded web interface, on port 1411. |
| pocket-id | support | config |  | no | charts/pocket-id | helm | charts/pocket-id/Chart.yaml |  | yaml |  | helm, kubernetes | Helm chart that deploys Pocket ID on Kubernetes. |

## 7. Edges between modules

| kind | from | to | declared_in | via |
| --- | --- | --- | --- | --- |
| dependency | pocket-id-frontend | @pocket-id/ui | frontend/package.json:25 | workspace-dependency |
| build-dependency | pocket-id-frontend | github.com/pocket-id/pocket-id/backend | frontend/vite.config.ts:29 | build-output |
| codegen | pocketid-email-templates | github.com/pocket-id/pocket-id/backend | packages/email-templates/build.ts:5 | generates |

## 8. External services and projects

| type | declared_in | registry | used_by |
| --- | --- | --- | --- |
| database | backend/internal/common/env_config.go:198, backend/go.mod:38 | sqlite | backend/internal/bootstrap/db_bootstrap.go, backend/internal/bootstrap/actors_bootstrap.go::ActorsProviderOptions |
| database | backend/internal/common/env_config.go:346, backend/go.mod:65 | postgresql | backend/internal/bootstrap/db_bootstrap.go, backend/internal/bootstrap/actors_bootstrap.go::ActorsProviderOptions |
| database | backend/internal/common/env_config.go:94, backend/go.mod:13 | aws.s3 | backend/internal/storage/s3.go::Save |
| servizio o API | backend/internal/common/env_config.go:44 | maxmind | backend/internal/geolite/download.go:36 |
| servizio o API | backend/internal/environment/service.go:24, backend/internal/bootstrap/upgrade_tool_bootstrap.go:66 | github | backend/internal/environment/service.go:114 |
| servizio o API | backend/internal/tracing/telemetry_controller.go:159, backend/internal/bootstrap/observability_boostrap.go:146 | otel-collector | backend/internal/tracing/telemetry_controller.go:75 |
| servizio o API | crowdin.yml, .github/workflows/crowdin-upload.yml:30 | crowdin | .github/workflows/crowdin-download.yml:46 |
| servizio o API | .github/workflows/ci.yml, .github/workflows/release.yml | github.actions | .github/workflows/ci.yml:183 |
| altro | .goreleaser.yaml:123, docker-compose.yml:3 | docker-hub | .goreleaser.yaml:123 |

## 9. Entry points

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| github.com/pocket-id/pocket-id/backend | backend/cmd/main.go | backend/cmd/main.go:21 | pocket-id binary; the root cobra command runs the HTTP server on PORT (default 1411) |
| github.com/pocket-id/pocket-id/backend | backend/cmd/openapi/main.go | backend/cmd/openapi/main.go:12 | prints the OpenAPI spec of the API to stdout (bootstrap.OpenAPISpec) |

### command

| name | module | at |
| --- | --- | --- |
| encryption-key-rotate | github.com/pocket-id/pocket-id/backend | backend/internal/cmds/encryption_key_rotate.go:32 |
| export | github.com/pocket-id/pocket-id/backend | backend/internal/cmds/export.go:24 |
| healthcheck | github.com/pocket-id/pocket-id/backend | backend/internal/cmds/healthcheck.go:34 |
| import | github.com/pocket-id/pocket-id/backend | backend/internal/cmds/import.go:30 |
| key-rotate | github.com/pocket-id/pocket-id/backend | backend/internal/cmds/key_rotate.go:32 |
| one-time-access-token | github.com/pocket-id/pocket-id/backend | backend/internal/cmds/one_time_access_token.go:23 |
| version | github.com/pocket-id/pocket-id/backend | backend/internal/cmds/version.go:13 |

### scheduled

| module | what | symbol | at |
| --- | --- | --- | --- |
| github.com/pocket-id/pocket-id/backend | API key expiry emails (0 0 * * *) | backend/internal/apikey/expiry_job.go::newExpiryJob | backend/internal/apikey/expiry_job.go:36 |
| github.com/pocket-id/pocket-id/backend | Audit log retention (24 h) | backend/internal/auditlogs/cleanup_job.go::newCleanupJobs | backend/internal/auditlogs/cleanup_job.go:31 |
| github.com/pocket-id/pocket-id/backend | Expired OAuth2 sessions, JTIs and interactions (24 h) | backend/internal/oidc/cleanup_job.go | backend/internal/oidc/cleanup_job.go:54 |
| github.com/pocket-id/pocket-id/backend | Unverified sign-ups past their deadline (1 h) | backend/internal/usersignup/cleanup_job.go::newCleanupJob | backend/internal/usersignup/cleanup_job.go:46 |
| github.com/pocket-id/pocket-id/backend | WebAuthn sessions and re-authentication tokens (24 h) | backend/internal/webauthn/cleanup_job.go::newCleanupJobs | backend/internal/webauthn/cleanup_job.go:48 |
| github.com/pocket-id/pocket-id/backend | FIDO metadata download (1 h) | backend/internal/webauthn/metadata_job.go | backend/internal/webauthn/metadata_job.go:161 |
| github.com/pocket-id/pocket-id/backend | Temporary upload files (12 h) | backend/internal/storage/cleanup_job.go::NewTempFileCleanupJob | backend/internal/storage/cleanup_job.go:20 |
| github.com/pocket-id/pocket-id/backend | Analytics heartbeat (24 h) | backend/internal/analytics/job.go::NewJob | backend/internal/analytics/job.go:36 |
| github.com/pocket-id/pocket-id/backend | LDAP sync alarm (PT1H) | backend/internal/ldapsync/actor.go::syncActor.Alarm | backend/internal/ldapsync/actor.go:101 |
| github.com/pocket-id/pocket-id/backend | SCIM sync alarm (1 h) | backend/internal/scimsync/actor.go | backend/internal/scimsync/actor.go:113 |
| github.com/pocket-id/pocket-id/backend | GeoLite2 refresh when older than 14 days | backend/internal/geolite/refresh.go | backend/internal/geolite/refresh.go:18 |

### page

| module | template | route | at |
| --- | --- | --- | --- |
| pocket-id-frontend | frontend/src/routes/login/+page.svelte | /login | frontend/src/routes/login/+page.svelte:1 |
| pocket-id-frontend | frontend/src/routes/login/alternative/+page.svelte | /login/alternative | frontend/src/routes/login/alternative/+page.svelte:1 |
| pocket-id-frontend | frontend/src/routes/login/alternative/code/+page.svelte | /login/alternative/code | frontend/src/routes/login/alternative/code/+page.svelte:1 |
| pocket-id-frontend | frontend/src/routes/login/alternative/device/+page.svelte | /login/alternative/device | frontend/src/routes/login/alternative/device/+page.svelte:1 |
| pocket-id-frontend | frontend/src/routes/login/alternative/email/+page.svelte | /login/alternative/email | frontend/src/routes/login/alternative/email/+page.svelte:1 |
| pocket-id-frontend | frontend/src/routes/logout/+page.svelte | /logout | frontend/src/routes/logout/+page.svelte:1 |
| pocket-id-frontend | frontend/src/routes/device/+page.svelte | /device | frontend/src/routes/device/+page.svelte:1 |
| pocket-id-frontend | frontend/src/routes/interaction/+page.svelte | /interaction | frontend/src/routes/interaction/+page.svelte:1 |
| pocket-id-frontend | frontend/src/routes/interaction/error/+page.svelte | /interaction/error | frontend/src/routes/interaction/error/+page.svelte:1 |
| pocket-id-frontend | frontend/src/routes/end-session/+page.svelte | /end-session | frontend/src/routes/end-session/+page.svelte:1 |
| pocket-id-frontend | frontend/src/routes/preview/sign-in-again/+page.svelte | /preview/sign-in-again | frontend/src/routes/preview/sign-in-again/+page.svelte:1 |
| pocket-id-frontend | frontend/src/routes/signup/+page.svelte | /signup | frontend/src/routes/signup/+page.svelte:1 |
| pocket-id-frontend | frontend/src/routes/signup/add-passkey/+page.svelte | /signup/add-passkey | frontend/src/routes/signup/add-passkey/+page.svelte:1 |
| pocket-id-frontend | frontend/src/routes/signup/setup/+page.svelte | /signup/setup | frontend/src/routes/signup/setup/+page.svelte:1 |
| pocket-id-frontend | frontend/src/routes/signup/welcome/+page.svelte | /signup/welcome | frontend/src/routes/signup/welcome/+page.svelte:1 |
| pocket-id-frontend | frontend/src/routes/verify-email/+page.ts | /verify-email | frontend/src/routes/verify-email/+page.ts:13 |
| pocket-id-frontend | frontend/src/routes/settings/account/+page.svelte | /settings/account | frontend/src/routes/settings/account/+page.svelte:1 |
| pocket-id-frontend | frontend/src/routes/settings/account/api-keys/+page.svelte | /settings/account/api-keys | frontend/src/routes/settings/account/api-keys/+page.svelte:1 |
| pocket-id-frontend | frontend/src/routes/settings/apps/+page.svelte | /settings/apps | frontend/src/routes/settings/apps/+page.svelte:1 |
| pocket-id-frontend | frontend/src/routes/settings/audit-log/+page.svelte | /settings/audit-log | frontend/src/routes/settings/audit-log/+page.svelte:1 |
| pocket-id-frontend | frontend/src/routes/settings/audit-log/global/+page.svelte | /settings/audit-log/global | frontend/src/routes/settings/audit-log/global/+page.svelte:1 |
| pocket-id-frontend | frontend/src/routes/settings/admin/users/+page.svelte | /settings/admin/users | frontend/src/routes/settings/admin/users/+page.svelte:1 |
| pocket-id-frontend | frontend/src/routes/settings/admin/users/[id]/+page.svelte | /settings/admin/users/[id] | frontend/src/routes/settings/admin/users/[id]/+page.svelte:1 |
| pocket-id-frontend | frontend/src/routes/settings/admin/user-groups/+page.svelte | /settings/admin/user-groups | frontend/src/routes/settings/admin/user-groups/+page.svelte:1 |
| pocket-id-frontend | frontend/src/routes/settings/admin/user-groups/[id]/+page.svelte | /settings/admin/user-groups/[id] | frontend/src/routes/settings/admin/user-groups/[id]/+page.svelte:1 |
| pocket-id-frontend | frontend/src/routes/settings/admin/oidc-clients/+page.svelte | /settings/admin/oidc-clients | frontend/src/routes/settings/admin/oidc-clients/+page.svelte:1 |
| pocket-id-frontend | frontend/src/routes/settings/admin/oidc-clients/[id]/+page.svelte | /settings/admin/oidc-clients/[id] | frontend/src/routes/settings/admin/oidc-clients/[id]/+page.svelte:1 |
| pocket-id-frontend | frontend/src/routes/settings/admin/apis/+page.svelte | /settings/admin/apis | frontend/src/routes/settings/admin/apis/+page.svelte:1 |
| pocket-id-frontend | frontend/src/routes/settings/admin/apis/[id]/+page.svelte | /settings/admin/apis/[id] | frontend/src/routes/settings/admin/apis/[id]/+page.svelte:1 |
| pocket-id-frontend | frontend/src/routes/settings/admin/claim-mappings/+page.svelte | /settings/admin/claim-mappings | frontend/src/routes/settings/admin/claim-mappings/+page.svelte:1 |
| pocket-id-frontend | frontend/src/routes/settings/admin/claim-mappings/[id]/+page.svelte | /settings/admin/claim-mappings/[id] | frontend/src/routes/settings/admin/claim-mappings/[id]/+page.svelte:1 |
| pocket-id-frontend | frontend/src/routes/settings/admin/application-configuration/[category]/+page.svelte | /settings/admin/application-configuration/[category] | frontend/src/routes/settings/admin/application-configuration/[category]/+page.svelte:1 |

### email

| module | template | rendered_by | at |
| --- | --- | --- | --- |
| pocketid-email-templates | packages/email-templates/emails/api-key-expiring-soon.tsx | backend/internal/email/module.go::SendAPIKeyExpiringSoon | backend/internal/email/module.go:153 |
| pocketid-email-templates | packages/email-templates/emails/email-verification.tsx | backend/internal/email/module.go::SendEmailVerification | backend/internal/email/module.go:102 |
| pocketid-email-templates | packages/email-templates/emails/login-with-new-device.tsx | backend/internal/email/module.go::SendNewLogin | backend/internal/email/module.go:138 |
| pocketid-email-templates | packages/email-templates/emails/one-time-access.tsx | backend/internal/email/module.go::SendOneTimeAccessEmail | backend/internal/email/module.go:114 |
| pocketid-email-templates | packages/email-templates/emails/signup-invitation.tsx | backend/internal/email/module.go::SendSignupInvitation | backend/internal/email/module.go:128 |
| pocketid-email-templates | packages/email-templates/emails/test.tsx | backend/internal/email/module.go::SendTestEmail | backend/internal/email/module.go:77 |

### test

| module | what | at | runner | scope |
| --- | --- | --- | --- | --- |
| github.com/pocket-id/pocket-id/backend | Go tests with the tags exclude_frontend,unit | backend/Makefile:3 | go test | unit |
| pocket-id-tests | 26 Playwright spec files under packages/tests/specs against a running test build | packages/tests/package.json:6 | playwright | ui |

### route

| module | method | path | handler | at | literal |
| --- | --- | --- | --- | --- | --- |
| github.com/pocket-id/pocket-id/backend | GET | /healthz | backend/internal/bootstrap/router_bootstrap.go | backend/internal/bootstrap/router_bootstrap.go:248 |  |
| github.com/pocket-id/pocket-id/backend | GET | /livez | backend/internal/bootstrap/router_bootstrap.go | backend/internal/bootstrap/router_bootstrap.go:258 |  |
| github.com/pocket-id/pocket-id/backend | POST | /internal/telemetry/traces | backend/internal/tracing/telemetry_controller.go::forwardTraces | backend/internal/tracing/telemetry_controller.go:39 |  |
| github.com/pocket-id/pocket-id/backend | POST | /api/admin/mcp | backend/internal/mcp/module.go::Module.serve | backend/internal/mcp/module.go:64 | authz.MCPPath |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/mcp | backend/internal/mcp/module.go::Module.serve | backend/internal/mcp/module.go:64 | authz.MCPPath |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/admin/mcp | backend/internal/mcp/module.go::Module.serve | backend/internal/mcp/module.go:64 | authz.MCPPath |
| github.com/pocket-id/pocket-id/backend | GET | /.well-known/oauth-protected-resource/api/admin/mcp | backend/internal/mcp/module.go::protectedResourceMetadata | backend/internal/mcp/module.go:66 | authz.MCPResourceMetadataPath |
| github.com/pocket-id/pocket-id/backend | GET | /api/api-keys | backend/internal/apikey/handler.go::handler.list | backend/internal/apikey/module.go:73 | group.GET("" |
| github.com/pocket-id/pocket-id/backend | POST | /api/api-keys | backend/internal/apikey/handler.go::handler.create | backend/internal/apikey/module.go:79 | group.POST("" |
| github.com/pocket-id/pocket-id/backend | PUT | /api/api-keys/:id | backend/internal/apikey/handler.go::handler.update | backend/internal/apikey/module.go:90 | group.PUT("/:id" |
| github.com/pocket-id/pocket-id/backend | PATCH | /api/api-keys/:id | backend/internal/apikey/handler.go::handler.update | backend/internal/apikey/module.go:91 | group.PATCH("/:id" |
| github.com/pocket-id/pocket-id/backend | POST | /api/api-keys/:id/renew | backend/internal/apikey/handler.go::handler.renew | backend/internal/apikey/module.go:92 | /:id/renew |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/api-keys/:id | backend/internal/apikey/handler.go::handler.revoke | backend/internal/apikey/module.go:98 | group.DELETE("/:id" |
| github.com/pocket-id/pocket-id/backend | POST | /api/device-login/requests | backend/internal/devicelogin/handler.go::handler.createRequest | backend/internal/devicelogin/module.go:88 | /device-login/requests |
| github.com/pocket-id/pocket-id/backend | POST | /api/device-login/requests/:id/exchange | backend/internal/devicelogin/handler.go::handler.exchangeRequest | backend/internal/devicelogin/module.go:93 | /device-login/requests/:id/exchange |
| github.com/pocket-id/pocket-id/backend | POST | /api/device-login/verification | backend/internal/devicelogin/handler.go::handler.inspectRequest | backend/internal/devicelogin/module.go:102 | /device-login/verification |
| github.com/pocket-id/pocket-id/backend | POST | /api/device-login/verification/decision | backend/internal/devicelogin/handler.go::handler.decideRequest | backend/internal/devicelogin/module.go:107 | /device-login/verification/decision |
| github.com/pocket-id/pocket-id/backend | POST | /api/users/me/send-email-verification | backend/internal/emailverification/handler.go::handler.send | backend/internal/emailverification/module.go:72 | /users/me/send-email-verification |
| github.com/pocket-id/pocket-id/backend | POST | /api/users/me/verify-email | backend/internal/emailverification/handler.go::handler.verify | backend/internal/emailverification/module.go:77 | /users/me/verify-email |
| github.com/pocket-id/pocket-id/backend | GET | /api/users/me/email-change | backend/internal/emailverification/handler.go::handler.pendingEmailChange | backend/internal/emailverification/module.go:82 | /users/me/email-change |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/users/me/email-change | backend/internal/emailverification/handler.go::handler.cancelEmailChange | backend/internal/emailverification/module.go:89 | /users/me/email-change |
| github.com/pocket-id/pocket-id/backend | POST | /api/admin/users/:id/one-time-access-token | backend/internal/onetimeaccess/handler.go::handler.createTokenForUser | backend/internal/onetimeaccess/module.go:77 | /users/:id/one-time-access-token |
| github.com/pocket-id/pocket-id/backend | POST | /api/admin/users/:id/one-time-access-email | backend/internal/onetimeaccess/handler.go::handler.requestEmailAsAdmin | backend/internal/onetimeaccess/module.go:83 | /users/:id/one-time-access-email |
| github.com/pocket-id/pocket-id/backend | POST | /api/one-time-access-token | backend/internal/onetimeaccess/handler.go::handler.exchangeToken | backend/internal/onetimeaccess/module.go:89 | "/one-time-access-token" |
| github.com/pocket-id/pocket-id/backend | POST | /api/one-time-access-email | backend/internal/onetimeaccess/handler.go::handler.requestEmailAsUnauthenticatedUser | backend/internal/onetimeaccess/module.go:95 | "/one-time-access-email" |
| github.com/pocket-id/pocket-id/backend | GET | /api/sessions | backend/internal/session/handler.go::handler.listOwn | backend/internal/session/module.go:61 | "/sessions" |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/sessions | backend/internal/session/handler.go::handler.revokeOtherOwn | backend/internal/session/module.go:66 | "/sessions" |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/sessions/:id | backend/internal/session/handler.go::handler.revokeOwn | backend/internal/session/module.go:71 | /sessions/:id |
| github.com/pocket-id/pocket-id/backend | POST | /api/sessions/current/remember | backend/internal/session/handler.go::handler.rememberCurrent | backend/internal/session/module.go:77 | /sessions/current/remember |
| github.com/pocket-id/pocket-id/backend | POST | /api/sessions/current/binding | backend/internal/session/binding.go::bind | backend/internal/session/module.go:84 | /sessions/current/binding |
| github.com/pocket-id/pocket-id/backend | POST | /api/sessions/binding/refresh | backend/internal/session/binding.go::refreshBinding | backend/internal/session/module.go:85 | /sessions/binding/refresh |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/users/:id/sessions | backend/internal/session/handler.go::handler.listForUser | backend/internal/session/module.go:88 | /users/:id/sessions |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/admin/users/:id/sessions | backend/internal/session/handler.go::handler.revokeAllForUser | backend/internal/session/module.go:94 | /users/:id/sessions |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/admin/users/:id/sessions/:sessionId | backend/internal/session/handler.go::handler.revokeForUser | backend/internal/session/module.go:100 | /users/:id/sessions/:sessionId |
| github.com/pocket-id/pocket-id/backend | POST | /api/admin/signup-tokens | backend/internal/usersignup/handler.go::handler.createSignupToken | backend/internal/usersignup/module.go:109 | /signup-tokens |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/signup-tokens | backend/internal/usersignup/handler.go::handler.listSignupTokens | backend/internal/usersignup/module.go:115 | /signup-tokens |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/admin/signup-tokens/:id | backend/internal/usersignup/handler.go::handler.deleteSignupToken | backend/internal/usersignup/module.go:121 | /signup-tokens/:id |
| github.com/pocket-id/pocket-id/backend | POST | /api/signup | backend/internal/usersignup/handler.go::handler.signup | backend/internal/usersignup/module.go:127 | "/signup" |
| github.com/pocket-id/pocket-id/backend | GET | /api/signup/setup | backend/internal/usersignup/handler.go::handler.checkInitialAdminSetupAvailable | backend/internal/usersignup/module.go:132 | /signup/setup |
| github.com/pocket-id/pocket-id/backend | POST | /api/signup/setup | backend/internal/usersignup/handler.go::handler.signUpInitialAdmin | backend/internal/usersignup/module.go:137 | /signup/setup |
| github.com/pocket-id/pocket-id/backend | GET | /api/webauthn/register/start | backend/internal/webauthn/handler.go::handler.beginRegistration | backend/internal/webauthn/module.go:107 | /webauthn/register/start |
| github.com/pocket-id/pocket-id/backend | POST | /api/webauthn/register/finish | backend/internal/webauthn/handler.go::handler.verifyRegistration | backend/internal/webauthn/module.go:108 | /webauthn/register/finish |
| github.com/pocket-id/pocket-id/backend | GET | /api/webauthn/login/start | backend/internal/webauthn/handler.go::handler.beginLogin | backend/internal/webauthn/module.go:110 | /webauthn/login/start |
| github.com/pocket-id/pocket-id/backend | POST | /api/webauthn/login/finish | backend/internal/webauthn/handler.go::handler.verifyLogin | backend/internal/webauthn/module.go:111 | /webauthn/login/finish |
| github.com/pocket-id/pocket-id/backend | POST | /api/webauthn/logout | backend/internal/webauthn/handler.go::handler.logout | backend/internal/webauthn/module.go:113 | /webauthn/logout |
| github.com/pocket-id/pocket-id/backend | POST | /api/webauthn/reauthenticate | backend/internal/webauthn/handler.go::handler.reauthenticate | backend/internal/webauthn/module.go:115 | /webauthn/reauthenticate |
| github.com/pocket-id/pocket-id/backend | GET | /api/webauthn/credentials | backend/internal/webauthn/handler.go::handler.listCredentials | backend/internal/webauthn/module.go:117 | /webauthn/credentials |
| github.com/pocket-id/pocket-id/backend | PATCH | /api/webauthn/credentials/:id | backend/internal/webauthn/handler.go::handler.updateCredential | backend/internal/webauthn/module.go:118 | /webauthn/credentials/:id |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/webauthn/credentials/:id | backend/internal/webauthn/handler.go::handler.deleteCredential | backend/internal/webauthn/module.go:119 | /webauthn/credentials/:id |
| github.com/pocket-id/pocket-id/backend | GET | /api/webauthn/authenticator-icons/:aaguid | backend/internal/webauthn/handler.go::handler.getAuthenticatorIcon | backend/internal/webauthn/module.go:121 | /webauthn/authenticator-icons/:aaguid |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/users | backend/internal/users/handler.go::handler.listUsersHandler | backend/internal/users/module.go:96 | admin.GET("/users" |
| github.com/pocket-id/pocket-id/backend | GET | /api/users/me | backend/internal/users/handler.go::handler.getCurrentUserHandler | backend/internal/users/module.go:103 | "/users/me" |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/users/:id | backend/internal/users/handler.go::handler.getUserHandler | backend/internal/users/module.go:108 | "/users/:id" |
| github.com/pocket-id/pocket-id/backend | POST | /api/admin/users | backend/internal/users/handler.go::handler.createUserHandler | backend/internal/users/module.go:114 | admin.POST("/users" |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/users/:id | backend/internal/users/handler.go::handler.updateUserHandler | backend/internal/users/module.go:125 | "/users/:id" |
| github.com/pocket-id/pocket-id/backend | PATCH | /api/admin/users/:id | backend/internal/users/handler.go::handler.updateUserHandler | backend/internal/users/module.go:126 | "/users/:id" |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/users/:id/groups | backend/internal/users/handler.go::handler.getUserGroupsHandler | backend/internal/users/module.go:127 | /users/:id/groups |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/users/:id/webauthn-credentials | backend/internal/users/handler.go::handler.listUserWebauthnCredentialsHandler | backend/internal/users/module.go:133 | /users/:id/webauthn-credentials |
| github.com/pocket-id/pocket-id/backend | PUT | /api/users/me | backend/internal/users/handler.go::handler.updateCurrentUserHandler | backend/internal/users/module.go:144 | "/users/me" |
| github.com/pocket-id/pocket-id/backend | PATCH | /api/users/me | backend/internal/users/handler.go::handler.updateCurrentUserHandler | backend/internal/users/module.go:145 | "/users/me" |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/admin/users/:id | backend/internal/users/handler.go::handler.deleteUserHandler | backend/internal/users/module.go:146 | "/users/:id" |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/admin/users/:id/webauthn-credentials/:credentialId | backend/internal/users/handler.go::handler.deleteUserWebauthnCredentialHandler | backend/internal/users/module.go:152 | /users/:id/webauthn-credentials/:credentialId |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/users/:id/user-groups | backend/internal/users/handler.go::handler.updateUserGroups | backend/internal/users/module.go:160 | /users/:id/user-groups |
| github.com/pocket-id/pocket-id/backend | GET | /api/users/:id/profile-picture.png | backend/internal/users/handler.go::handler.getUserProfilePictureHandler | backend/internal/users/module.go:167 | /users/:id/profile-picture.png |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/users/:id/profile-picture | backend/internal/users/handler.go::handler.updateUserProfilePictureHandler | backend/internal/users/module.go:175 | /users/:id/profile-picture |
| github.com/pocket-id/pocket-id/backend | PUT | /api/users/me/profile-picture | backend/internal/users/handler.go::handler.updateCurrentUserProfilePictureHandler | backend/internal/users/module.go:182 | /users/me/profile-picture |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/admin/users/:id/profile-picture | backend/internal/users/handler.go::handler.resetUserProfilePictureHandler | backend/internal/users/module.go:189 | /users/:id/profile-picture |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/users/me/profile-picture | backend/internal/users/handler.go::handler.resetCurrentUserProfilePictureHandler | backend/internal/users/module.go:195 | /users/me/profile-picture |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/user-groups | backend/internal/usergroups/handler.go::handler.list | backend/internal/usergroups/module.go:58 | group.GET("" |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/user-groups/:id | backend/internal/usergroups/handler.go::handler.get | backend/internal/usergroups/module.go:65 | group.GET("/:id" |
| github.com/pocket-id/pocket-id/backend | POST | /api/admin/user-groups | backend/internal/usergroups/handler.go::handler.create | backend/internal/usergroups/module.go:71 | group.POST("" |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/user-groups/:id | backend/internal/usergroups/handler.go::handler.update | backend/internal/usergroups/module.go:82 | group.PUT("/:id" |
| github.com/pocket-id/pocket-id/backend | PATCH | /api/admin/user-groups/:id | backend/internal/usergroups/handler.go::handler.update | backend/internal/usergroups/module.go:83 | group.PATCH("/:id" |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/admin/user-groups/:id | backend/internal/usergroups/handler.go::handler.delete | backend/internal/usergroups/module.go:84 | group.DELETE("/:id" |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/user-groups/:id/users | backend/internal/usergroups/handler.go::handler.updateUsers | backend/internal/usergroups/module.go:90 | /:id/users |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/user-groups/:id/allowed-oidc-clients | backend/internal/usergroups/handler.go::handler.updateAllowedOidcClients | backend/internal/usergroups/module.go:96 | /:id/allowed-oidc-clients |
| github.com/pocket-id/pocket-id/backend | GET | /api/version/latest | backend/internal/environment/handler.go::handler.getLatestVersion | backend/internal/environment/module.go:38 | /version/latest |
| github.com/pocket-id/pocket-id/backend | GET | /api/version/current | backend/internal/environment/handler.go::handler.getCurrentVersion | backend/internal/environment/module.go:42 | /version/current |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/warnings | backend/internal/environment/handler.go::handler.getWarnings | backend/internal/environment/module.go:48 | "/warnings" |
| github.com/pocket-id/pocket-id/backend | GET | /api/features | backend/internal/feature/module.go::Module.list | backend/internal/feature/module.go:31 | "/features" |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/oidc/logo-presets | backend/internal/logopreset/handler.go::handler.search | backend/internal/logopreset/module.go:35 | /admin/oidc/logo-presets |
| github.com/pocket-id/pocket-id/backend | GET | /api/application-configuration | backend/internal/appconfig/handler.go::listAppConfigHandler | backend/internal/appconfig/handler.go:29 | r.GET("/application-configuration" |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/application-configuration | backend/internal/appconfig/handler.go::listAllAppConfigHandler | backend/internal/appconfig/handler.go:35 | admin.GET("/application-configuration" |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/application-configuration | backend/internal/appconfig/handler.go::updateAppConfigHandler | backend/internal/appconfig/handler.go:45 | admin.PUT("/application-configuration" |
| github.com/pocket-id/pocket-id/backend | PATCH | /api/admin/application-configuration | backend/internal/appconfig/handler.go::updateAppConfigHandler | backend/internal/appconfig/handler.go:46 | admin.PATCH("/application-configuration" |
| github.com/pocket-id/pocket-id/backend | POST | /api/admin/application-configuration/test-email | backend/internal/appconfig/handler.go::testEmailHandler | backend/internal/appconfig/handler.go:48 | /application-configuration/test-email |
| github.com/pocket-id/pocket-id/backend | GET | /app.webmanifest | backend/internal/appconfig/handler.go::webManifestHandler | backend/internal/appconfig/handler.go:55 |  |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/audit-logs | backend/internal/auditlogs/handler.go::handler.listAllAuditLogsHandler | backend/internal/auditlogs/module.go:89 | admin.GET("/audit-logs" |
| github.com/pocket-id/pocket-id/backend | GET | /api/audit-logs | backend/internal/auditlogs/handler.go::handler.listAuditLogsForUserHandler | backend/internal/auditlogs/module.go:100 | r.GET("/audit-logs" |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/audit-logs/filters/client-names | backend/internal/auditlogs/handler.go::handler.listClientNamesHandler | backend/internal/auditlogs/module.go:108 | /audit-logs/filters/client-names |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/audit-logs/filters/users | backend/internal/auditlogs/handler.go::handler.listUserNamesWithIdsHandler | backend/internal/auditlogs/module.go:113 | /audit-logs/filters/users |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/custom-claims/suggestions | backend/internal/customclaims/handler.go::handler.getSuggestions | backend/internal/customclaims/module.go:32 | "/suggestions" |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/custom-claims/user/:userId | backend/internal/customclaims/handler.go::handler.updateForUser | backend/internal/customclaims/module.go:37 | /user/:userId |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/custom-claims/user-group/:userGroupId | backend/internal/customclaims/handler.go::handler.updateForUserGroup | backend/internal/customclaims/module.go:43 | /user-group/:userGroupId |
| github.com/pocket-id/pocket-id/backend | POST | /api/admin/application-configuration/sync-ldap | backend/internal/ldapsync/handler.go::handler.syncLdap | backend/internal/ldapsync/module.go:96 | /admin/application-configuration/sync-ldap |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/oidc/clients/:id/scim-service-provider | backend/internal/scimsync/handler.go::handler.getServiceProviderByClient | backend/internal/scimsync/module.go:59 | /oidc/clients/:id/scim-service-provider |
| github.com/pocket-id/pocket-id/backend | POST | /api/admin/scim/service-provider | backend/internal/scimsync/handler.go::handler.createServiceProvider | backend/internal/scimsync/module.go:65 | "/scim/service-provider" |
| github.com/pocket-id/pocket-id/backend | POST | /api/admin/scim/service-provider/:id/sync | backend/internal/scimsync/handler.go::handler.syncServiceProvider | backend/internal/scimsync/module.go:70 | /scim/service-provider/:id/sync |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/scim/service-provider/:id | backend/internal/scimsync/handler.go::handler.updateServiceProvider | backend/internal/scimsync/module.go:83 | /scim/service-provider/:id |
| github.com/pocket-id/pocket-id/backend | PATCH | /api/admin/scim/service-provider/:id | backend/internal/scimsync/handler.go::handler.updateServiceProvider | backend/internal/scimsync/module.go:84 | /scim/service-provider/:id |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/admin/scim/service-provider/:id | backend/internal/scimsync/handler.go::handler.deleteServiceProvider | backend/internal/scimsync/module.go:85 | /scim/service-provider/:id |
| github.com/pocket-id/pocket-id/backend | POST | /api/test/reset | backend/internal/e2etest/handler.go::handler.resetAndSeedHandler | backend/internal/e2etest/module.go:66 | /test/reset |
| github.com/pocket-id/pocket-id/backend | POST | /api/test/accesstoken | backend/internal/e2etest/handler.go::handler.signAccessToken | backend/internal/e2etest/module.go:67 | /test/accesstoken |
| github.com/pocket-id/pocket-id/backend | POST | /api/test/refreshtoken | backend/internal/e2etest/handler.go::handler.signRefreshToken | backend/internal/e2etest/module.go:68 | /test/refreshtoken |
| github.com/pocket-id/pocket-id/backend | GET | /api/externalidp/jwks.json | backend/internal/e2etest/handler.go::handler.externalIdPJWKS | backend/internal/e2etest/module.go:70 | /externalidp/jwks.json |
| github.com/pocket-id/pocket-id/backend | POST | /api/externalidp/sign | backend/internal/e2etest/handler.go::handler.externalIdPSignToken | backend/internal/e2etest/module.go:71 | /externalidp/sign |
| github.com/pocket-id/pocket-id/backend | GET | /authorize | backend/internal/oidc/authorization_handler.go::authorizationHandler.authorize | backend/internal/oidc/module.go:224 | /authorize |
| github.com/pocket-id/pocket-id/backend | POST | /authorize | backend/internal/oidc/authorization_handler.go::authorizationHandler.authorize | backend/internal/oidc/module.go:225 | /authorize |
| github.com/pocket-id/pocket-id/backend | GET | /.well-known/jwks.json | backend/internal/oidc/discovery_handler.go::discoveryHandler.jwksHandler | backend/internal/oidc/module.go:227 | /.well-known/jwks.json |
| github.com/pocket-id/pocket-id/backend | GET | /.well-known/openid-configuration | backend/internal/oidc/discovery_handler.go::discoveryHandler.openIDConfigurationHandler | backend/internal/oidc/module.go:233 | /.well-known/openid-configuration |
| github.com/pocket-id/pocket-id/backend | GET | /.well-known/oauth-authorization-server | backend/internal/oidc/discovery_handler.go::discoveryHandler.oauthAuthorizationServerHandler | backend/internal/oidc/module.go:239 | /.well-known/oauth-authorization-server |
| github.com/pocket-id/pocket-id/backend | GET | /api/oidc/interactions/:id | backend/internal/oidc/authorization_handler.go::authorizationHandler.getInteractionSession | backend/internal/oidc/module.go:247 | /oidc/interactions/:id |
| github.com/pocket-id/pocket-id/backend | POST | /api/oidc/interactions/:id/complete | backend/internal/oidc/authorization_handler.go::authorizationHandler.completeInteraction | backend/internal/oidc/module.go:248 | /oidc/interactions/:id/complete |
| github.com/pocket-id/pocket-id/backend | POST | /api/oidc/par | backend/internal/oidc/par_handler.go::parHandler.pushedAuthorizationRequest | backend/internal/oidc/module.go:250 | /oidc/par |
| github.com/pocket-id/pocket-id/backend | POST | /api/oidc/token | backend/internal/oidc/token_handler.go::tokenHandler.token | backend/internal/oidc/module.go:252 | /oidc/token |
| github.com/pocket-id/pocket-id/backend | GET | /api/oidc/userinfo | backend/internal/oidc/userinfo_handler.go::userInfoHandler.userInfo | backend/internal/oidc/module.go:254 | /oidc/userinfo |
| github.com/pocket-id/pocket-id/backend | POST | /api/oidc/userinfo | backend/internal/oidc/userinfo_handler.go::userInfoHandler.userInfo | backend/internal/oidc/module.go:260 | /oidc/userinfo |
| github.com/pocket-id/pocket-id/backend | POST | /api/oidc/introspect | backend/internal/oidc/introspection_handler.go::introspectionHandler.introspectToken | backend/internal/oidc/module.go:262 | /oidc/introspect |
| github.com/pocket-id/pocket-id/backend | GET | /api/oidc/end-session | backend/internal/oidc/end_session_handler.go::endSessionHandler.endSession | backend/internal/oidc/module.go:270 | /oidc/end-session |
| github.com/pocket-id/pocket-id/backend | POST | /api/oidc/end-session | backend/internal/oidc/end_session_handler.go::endSessionHandler.endSession | backend/internal/oidc/module.go:271 | /oidc/end-session |
| github.com/pocket-id/pocket-id/backend | GET | /api/oidc/end-session/request | backend/internal/oidc/end_session_handler.go::endSessionHandler.getEndSessionRequest | backend/internal/oidc/module.go:272 | /oidc/end-session/request |
| github.com/pocket-id/pocket-id/backend | POST | /api/oidc/end-session/confirm | backend/internal/oidc/end_session_handler.go::endSessionHandler.confirmEndSession | backend/internal/oidc/module.go:273 | /oidc/end-session/confirm |
| github.com/pocket-id/pocket-id/backend | POST | /api/oidc/device/authorize | backend/internal/oidc/device_handler.go::deviceHandler.authorizeDevice | backend/internal/oidc/module.go:275 | /oidc/device/authorize |
| github.com/pocket-id/pocket-id/backend | POST | /api/oidc/device/verify | backend/internal/oidc/device_handler.go::deviceHandler.verifyDeviceCode | backend/internal/oidc/module.go:276 | /oidc/device/verify |
| github.com/pocket-id/pocket-id/backend | GET | /api/oidc/device/info | backend/internal/oidc/device_handler.go::deviceHandler.deviceCodeInfo | backend/internal/oidc/module.go:277 | /oidc/device/info |
| github.com/pocket-id/pocket-id/backend | POST | /api/admin/oidc/claim-mapping-policies/preview | backend/internal/oidc/claim_mappings_preview_handler.go::claimMappingsPreviewHandler.previewClaimMappings | backend/internal/oidc/module.go:284 | /oidc/claim-mapping-policies/preview |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/oidc/clients | backend/internal/oidc/client_handler.go::clientHandler.listClientsHandler | backend/internal/oidc/module.go:290 | /oidc/clients |
| github.com/pocket-id/pocket-id/backend | POST | /api/admin/oidc/clients | backend/internal/oidc/client_handler.go::clientHandler.createClientHandler | backend/internal/oidc/module.go:297 | /oidc/clients |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/oidc/clients/:id | backend/internal/oidc/client_handler.go::clientHandler.getClientHandler | backend/internal/oidc/module.go:302 | /oidc/clients/:id |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/oidc/clients/:id | backend/internal/oidc/client_handler.go::clientHandler.updateClientHandler | backend/internal/oidc/module.go:314 | /oidc/clients/:id |
| github.com/pocket-id/pocket-id/backend | PATCH | /api/admin/oidc/clients/:id | backend/internal/oidc/client_handler.go::clientHandler.updateClientHandler | backend/internal/oidc/module.go:315 | /oidc/clients/:id |
| github.com/pocket-id/pocket-id/backend | POST | /api/admin/oidc/clients/:id/refresh | backend/internal/oidc/client_handler.go::clientHandler.refreshClientMetadataHandler | backend/internal/oidc/module.go:316 | /oidc/clients/:id/refresh |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/admin/oidc/clients/:id | backend/internal/oidc/client_handler.go::clientHandler.deleteClientHandler | backend/internal/oidc/module.go:322 | /oidc/clients/:id |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/oidc/clients/:id/allowed-user-groups | backend/internal/oidc/client_handler.go::clientHandler.updateAllowedUserGroupsHandler | backend/internal/oidc/module.go:329 | /oidc/clients/:id/allowed-user-groups |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/oidc/clients/:id/secrets | backend/internal/oidc/client_handler.go::clientHandler.listClientSecretsHandler | backend/internal/oidc/module.go:335 | /oidc/clients/:id/secrets |
| github.com/pocket-id/pocket-id/backend | POST | /api/admin/oidc/clients/:id/secrets | backend/internal/oidc/client_handler.go::clientHandler.createClientSecretHandler | backend/internal/oidc/module.go:341 | /oidc/clients/:id/secrets |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/admin/oidc/clients/:id/secrets/:secretId | backend/internal/oidc/client_handler.go::clientHandler.deleteClientSecretHandler | backend/internal/oidc/module.go:350 | /oidc/clients/:id/secrets/:secretId |
| github.com/pocket-id/pocket-id/backend | GET | /api/oidc/clients/:id/logo | backend/internal/oidc/client_handler.go::clientHandler.getClientLogoHandler | backend/internal/oidc/module.go:358 | /oidc/clients/:id/logo |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/admin/oidc/clients/:id/logo | backend/internal/oidc/client_handler.go::clientHandler.deleteClientLogoHandler | backend/internal/oidc/module.go:366 | /oidc/clients/:id/logo |
| github.com/pocket-id/pocket-id/backend | POST | /api/admin/oidc/clients/:id/logo | backend/internal/oidc/client_handler.go::clientHandler.updateClientLogoHandler | backend/internal/oidc/module.go:373 | /oidc/clients/:id/logo |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/oidc/clients/:id/preview/:userId | backend/internal/oidc/client_handler.go::clientHandler.getClientPreviewHandler | backend/internal/oidc/module.go:383 | /oidc/clients/:id/preview/:userId |
| github.com/pocket-id/pocket-id/backend | GET | /api/oidc/users/me/authorized-clients | backend/internal/oidc/client_handler.go::clientHandler.listOwnAuthorizedClientsHandler | backend/internal/oidc/module.go:392 | /oidc/users/me/authorized-clients |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/oidc/users/:id/authorized-clients | backend/internal/oidc/client_handler.go::clientHandler.listAuthorizedClientsHandler | backend/internal/oidc/module.go:400 | /oidc/users/:id/authorized-clients |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/oidc/users/me/authorized-clients/:clientId | backend/internal/oidc/client_handler.go::clientHandler.revokeOwnClientAuthorizationHandler | backend/internal/oidc/module.go:410 | /oidc/users/me/authorized-clients/:clientId |
| github.com/pocket-id/pocket-id/backend | GET | /api/oidc/users/me/clients | backend/internal/oidc/client_handler.go::clientHandler.listOwnAccessibleClientsHandler | backend/internal/oidc/module.go:417 | /oidc/users/me/clients |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/apis | backend/internal/api/handler.go::handler.list | backend/internal/api/module.go:119 | apis.GET("" |
| github.com/pocket-id/pocket-id/backend | POST | /api/admin/apis | backend/internal/api/handler.go::handler.create | backend/internal/api/module.go:126 | apis.POST("" |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/apis/:id | backend/internal/api/handler.go::handler.get | backend/internal/api/module.go:131 | /:id |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/apis/:id | backend/internal/api/handler.go::handler.update | backend/internal/api/module.go:143 | /:id |
| github.com/pocket-id/pocket-id/backend | PATCH | /api/admin/apis/:id | backend/internal/api/handler.go::handler.update | backend/internal/api/module.go:144 | /:id |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/admin/apis/:id | backend/internal/api/handler.go::handler.delete | backend/internal/api/module.go:145 | /:id |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/apis/:id/permissions | backend/internal/api/handler.go::handler.updatePermissions | backend/internal/api/module.go:151 | /:id/permissions |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/apis/:id/cimd-access | backend/internal/api/handler.go::handler.updateCimdAccess | backend/internal/api/module.go:157 | /:id/cimd-access |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/apis/:id/clients | backend/internal/api/handler.go::handler.listClients | backend/internal/api/module.go:165 | /:id/clients |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/apis/:id/assignable-clients | backend/internal/api/handler.go::handler.listAssignableClients | backend/internal/api/module.go:173 | /:id/assignable-clients |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/apis/:id/clients/:clientId | backend/internal/api/handler.go::handler.updateClientAccessForApi | backend/internal/api/module.go:181 | /:id/clients/:clientId |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/admin/apis/:id/clients/:clientId | backend/internal/api/handler.go::handler.removeClientAccessForApi | backend/internal/api/module.go:188 | /:id/clients/:clientId |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/api-access/:clientId/apis | backend/internal/api/handler.go::handler.listClientApis | backend/internal/api/module.go:197 | /:clientId/apis |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/api-access/:clientId/assignable-apis | backend/internal/api/handler.go::handler.listAssignableApis | backend/internal/api/module.go:203 | /:clientId/assignable-apis |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/oidc/claim-mapping-policies | backend/internal/claimmappingpolicy/handler.go::handler.list | backend/internal/claimmappingpolicy/module.go:32 | policies.GET("" |
| github.com/pocket-id/pocket-id/backend | POST | /api/admin/oidc/claim-mapping-policies | backend/internal/claimmappingpolicy/handler.go::handler.create | backend/internal/claimmappingpolicy/module.go:39 | policies.POST("" |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/oidc/claim-mapping-policies/:id | backend/internal/claimmappingpolicy/handler.go::handler.get | backend/internal/claimmappingpolicy/module.go:44 | /:id |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/oidc/claim-mapping-policies/:id | backend/internal/claimmappingpolicy/handler.go::handler.update | backend/internal/claimmappingpolicy/module.go:56 | /:id |
| github.com/pocket-id/pocket-id/backend | PATCH | /api/admin/oidc/claim-mapping-policies/:id | backend/internal/claimmappingpolicy/handler.go::handler.update | backend/internal/claimmappingpolicy/module.go:57 | /:id |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/admin/oidc/claim-mapping-policies/:id | backend/internal/claimmappingpolicy/handler.go::handler.delete | backend/internal/claimmappingpolicy/module.go:58 | /:id |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/oidc/claim-mapping-policies/:id/clients | backend/internal/claimmappingpolicy/handler.go::handler.listClients | backend/internal/claimmappingpolicy/module.go:66 | /:id/clients |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/oidc/claim-mapping-policies/:id/assignable-clients | backend/internal/claimmappingpolicy/handler.go::handler.listAssignableClients | backend/internal/claimmappingpolicy/module.go:74 | /:id/assignable-clients |
| github.com/pocket-id/pocket-id/backend | POST | /api/admin/oidc/claim-mapping-policies/:id/clients/:clientId | backend/internal/claimmappingpolicy/handler.go::handler.assignClient | backend/internal/claimmappingpolicy/module.go:82 | /:id/clients/:clientId |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/admin/oidc/claim-mapping-policies/:id/clients/:clientId | backend/internal/claimmappingpolicy/handler.go::handler.removeClient | backend/internal/claimmappingpolicy/module.go:89 | /:id/clients/:clientId |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/oidc/custom-scopes | backend/internal/claimmappingpolicy/custom_scope_handler.go::handler.listCustomScopes | backend/internal/claimmappingpolicy/module.go:98 | scopes.GET("" |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/oidc/custom-scopes/keys | backend/internal/claimmappingpolicy/custom_scope_handler.go::handler.listCustomScopeKeys | backend/internal/claimmappingpolicy/module.go:105 | /keys |
| github.com/pocket-id/pocket-id/backend | POST | /api/admin/oidc/custom-scopes | backend/internal/claimmappingpolicy/custom_scope_handler.go::handler.createCustomScope | backend/internal/claimmappingpolicy/module.go:110 | scopes.POST("" |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/oidc/custom-scopes/:id | backend/internal/claimmappingpolicy/custom_scope_handler.go::handler.updateCustomScope | backend/internal/claimmappingpolicy/module.go:121 | /:id |
| github.com/pocket-id/pocket-id/backend | PATCH | /api/admin/oidc/custom-scopes/:id | backend/internal/claimmappingpolicy/custom_scope_handler.go::handler.updateCustomScope | backend/internal/claimmappingpolicy/module.go:122 | /:id |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/admin/oidc/custom-scopes/:id | backend/internal/claimmappingpolicy/custom_scope_handler.go::handler.deleteCustomScope | backend/internal/claimmappingpolicy/module.go:123 | /:id |
| github.com/pocket-id/pocket-id/backend | GET | /api/application-assets/logo | backend/internal/appassets/handler.go::handler.getLogoHandler | backend/internal/appassets/module.go:47 | /application-assets/logo |
| github.com/pocket-id/pocket-id/backend | GET | /api/application-assets/email | backend/internal/appassets/handler.go::handler.getEmailLogoHandler | backend/internal/appassets/module.go:55 | /application-assets/email |
| github.com/pocket-id/pocket-id/backend | GET | /api/application-assets/background | backend/internal/appassets/handler.go::handler.getBackgroundImageHandler | backend/internal/appassets/module.go:62 | /application-assets/background |
| github.com/pocket-id/pocket-id/backend | GET | /api/application-assets/favicon | backend/internal/appassets/handler.go::handler.getFaviconHandler | backend/internal/appassets/module.go:69 | /application-assets/favicon |
| github.com/pocket-id/pocket-id/backend | GET | /api/application-assets/font | backend/internal/appassets/handler.go::handler.getFontHandler | backend/internal/appassets/module.go:76 | /application-assets/font |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/application-assets/default-profile-picture | backend/internal/appassets/handler.go::handler.getDefaultProfilePicture | backend/internal/appassets/module.go:86 | /application-assets/default-profile-picture |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/application-assets/logo | backend/internal/appassets/handler.go::handler.updateLogoHandler | backend/internal/appassets/module.go:95 | /application-assets/logo |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/application-assets/email | backend/internal/appassets/handler.go::handler.updateEmailLogoHandler | backend/internal/appassets/module.go:102 | /application-assets/email |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/application-assets/background | backend/internal/appassets/handler.go::handler.updateBackgroundImageHandler | backend/internal/appassets/module.go:108 | /application-assets/background |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/application-assets/favicon | backend/internal/appassets/handler.go::handler.updateFaviconHandler | backend/internal/appassets/module.go:114 | /application-assets/favicon |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/application-assets/default-profile-picture | backend/internal/appassets/handler.go::handler.updateDefaultProfilePicture | backend/internal/appassets/module.go:120 | /application-assets/default-profile-picture |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/application-assets/font | backend/internal/appassets/handler.go::handler.updateFontHandler | backend/internal/appassets/module.go:126 | /application-assets/font |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/admin/application-assets/logo | backend/internal/appassets/handler.go::handler.deleteLogoHandler | backend/internal/appassets/module.go:133 | /application-assets/logo |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/admin/application-assets/background | backend/internal/appassets/handler.go::handler.deleteBackgroundImageHandler | backend/internal/appassets/module.go:139 | /application-assets/background |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/admin/application-assets/default-profile-picture | backend/internal/appassets/handler.go::handler.deleteDefaultProfilePicture | backend/internal/appassets/module.go:144 | /application-assets/default-profile-picture |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/admin/application-assets/font | backend/internal/appassets/handler.go::handler.deleteFontHandler | backend/internal/appassets/module.go:149 | /application-assets/font |

## 10. Routes and their callers

| module | method | path | caller | handler |
| --- | --- | --- | --- | --- |
| github.com/pocket-id/pocket-id/backend | GET | /api/api-keys | frontend/src/lib/services/api-key-service.ts:13 | backend/internal/apikey/handler.go::handler.list |
| github.com/pocket-id/pocket-id/backend | POST | /api/api-keys | frontend/src/lib/services/api-key-service.ts:18 | backend/internal/apikey/handler.go::handler.create |
| github.com/pocket-id/pocket-id/backend | PUT | /api/api-keys/:id | frontend/src/lib/services/api-key-service.ts:23 | backend/internal/apikey/handler.go::handler.update |
| github.com/pocket-id/pocket-id/backend | POST | /api/api-keys/:id/renew | frontend/src/lib/services/api-key-service.ts:32 | backend/internal/apikey/handler.go::handler.renew |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/api-keys/:id | frontend/src/lib/services/api-key-service.ts:40 | backend/internal/apikey/handler.go::handler.revoke |
| github.com/pocket-id/pocket-id/backend | POST | /api/admin/application-configuration/test-email | frontend/src/lib/services/app-config-service.ts:121 | backend/internal/appconfig/handler.go::testEmailHandler |
| github.com/pocket-id/pocket-id/backend | POST | /api/admin/application-configuration/sync-ldap | frontend/src/lib/services/app-config-service.ts:125 | backend/internal/ldapsync/handler.go::handler.syncLdap |
| github.com/pocket-id/pocket-id/backend | GET | /api/audit-logs | frontend/src/lib/services/audit-log-service.ts:7 | backend/internal/auditlogs/handler.go::handler.listAuditLogsForUserHandler |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/audit-logs | frontend/src/lib/services/audit-log-service.ts:16 | backend/internal/auditlogs/handler.go::handler.listAllAuditLogsHandler |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/custom-claims/suggestions | frontend/src/lib/services/custom-claim-service.ts:7 | backend/internal/customclaims/handler.go::handler.getSuggestions |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/custom-claims/user/:userId | frontend/src/lib/services/custom-claim-service.ts:12 | backend/internal/customclaims/handler.go::handler.updateForUser |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/custom-claims/user-group/:userGroupId | frontend/src/lib/services/custom-claim-service.ts:17 | backend/internal/customclaims/handler.go::handler.updateForUserGroup |
| github.com/pocket-id/pocket-id/backend | POST | /api/device-login/requests | frontend/src/lib/services/device-login-service.ts:13 | backend/internal/devicelogin/handler.go::handler.createRequest |
| github.com/pocket-id/pocket-id/backend | POST | /api/device-login/requests/:id/exchange | frontend/src/lib/services/device-login-service.ts:21 | backend/internal/devicelogin/handler.go::handler.exchangeRequest |
| github.com/pocket-id/pocket-id/backend | POST | /api/device-login/verification | frontend/src/lib/services/device-login-service.ts:30 | backend/internal/devicelogin/handler.go::handler.inspectRequest |
| github.com/pocket-id/pocket-id/backend | POST | /api/device-login/verification/decision | frontend/src/lib/services/device-login-service.ts:35 | backend/internal/devicelogin/handler.go::handler.decideRequest |
| github.com/pocket-id/pocket-id/backend | POST | /api/admin/scim/service-provider | frontend/src/lib/services/scim-service.ts:13 | backend/internal/scimsync/handler.go::handler.createServiceProvider |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/admin/scim/service-provider/:id | frontend/src/lib/services/scim-service.ts:30 | backend/internal/scimsync/handler.go::handler.deleteServiceProvider |
| github.com/pocket-id/pocket-id/backend | GET | /api/sessions | frontend/src/lib/services/session-service.ts:6 | backend/internal/session/handler.go::handler.listOwn |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/sessions/:id | frontend/src/lib/services/session-service.ts:9 | backend/internal/session/handler.go::handler.revokeOwn |
| github.com/pocket-id/pocket-id/backend | POST | /api/sessions/current/remember | frontend/src/lib/services/session-service.ts:13 | backend/internal/session/handler.go::handler.rememberCurrent |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/sessions | frontend/src/lib/services/session-service.ts:17 | backend/internal/session/handler.go::handler.revokeOtherOwn |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/users/:id/sessions | frontend/src/lib/services/session-service.ts:21 | backend/internal/session/handler.go::handler.listForUser |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/admin/users/:id/sessions/:sessionId | frontend/src/lib/services/session-service.ts:24 | backend/internal/session/handler.go::handler.revokeForUser |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/admin/users/:id/sessions | frontend/src/lib/services/session-service.ts:28 | backend/internal/session/handler.go::handler.revokeAllForUser |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/user-groups | frontend/src/lib/services/user-group-service.ts:8 | backend/internal/usergroups/handler.go::handler.list |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/user-groups/:id | frontend/src/lib/services/user-group-service.ts:13 | backend/internal/usergroups/handler.go::handler.get |
| github.com/pocket-id/pocket-id/backend | POST | /api/admin/user-groups | frontend/src/lib/services/user-group-service.ts:18 | backend/internal/usergroups/handler.go::handler.create |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/user-groups/:id | frontend/src/lib/services/user-group-service.ts:23 | backend/internal/usergroups/handler.go::handler.update |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/admin/user-groups/:id | frontend/src/lib/services/user-group-service.ts:28 | backend/internal/usergroups/handler.go::handler.delete |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/user-groups/:id/users | frontend/src/lib/services/user-group-service.ts:32 | backend/internal/usergroups/handler.go::handler.updateUsers |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/user-groups/:id/allowed-oidc-clients | frontend/src/lib/services/user-group-service.ts:39 | backend/internal/usergroups/handler.go::handler.updateAllowedOidcClients |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/users | frontend/src/lib/services/user-service.ts:21 | backend/internal/users/handler.go::handler.listUsersHandler |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/users/:id | frontend/src/lib/services/user-service.ts:26 | backend/internal/users/handler.go::handler.getUserHandler |
| github.com/pocket-id/pocket-id/backend | GET | /api/users/me | frontend/src/lib/services/user-service.ts:31 | backend/internal/users/handler.go::handler.getCurrentUserHandler |
| github.com/pocket-id/pocket-id/backend | POST | /api/admin/users | frontend/src/lib/services/user-service.ts:36 | backend/internal/users/handler.go::handler.createUserHandler |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/users/:id/groups | frontend/src/lib/services/user-service.ts:41 | backend/internal/users/handler.go::handler.getUserGroupsHandler |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/users/:id/webauthn-credentials | frontend/src/lib/services/user-service.ts:46 | backend/internal/users/handler.go::handler.listUserWebauthnCredentialsHandler |
| github.com/pocket-id/pocket-id/backend | PATCH | /api/admin/users/:id | frontend/src/lib/services/user-service.ts:51 | backend/internal/users/handler.go::handler.updateUserHandler |
| github.com/pocket-id/pocket-id/backend | PATCH | /api/users/me | frontend/src/lib/services/user-service.ts:56 | backend/internal/users/handler.go::handler.updateCurrentUserHandler |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/admin/users/:id | frontend/src/lib/services/user-service.ts:61 | backend/internal/users/handler.go::handler.deleteUserHandler |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/users/:id/profile-picture | frontend/src/lib/services/user-service.ts:73 | backend/internal/users/handler.go::handler.updateUserProfilePictureHandler |
| github.com/pocket-id/pocket-id/backend | PUT | /api/users/me/profile-picture | frontend/src/lib/services/user-service.ts:80 | backend/internal/users/handler.go::handler.updateCurrentUserProfilePictureHandler |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/users/me/profile-picture | frontend/src/lib/services/user-service.ts:85 | backend/internal/users/handler.go::handler.resetCurrentUserProfilePictureHandler |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/admin/users/:id/profile-picture | frontend/src/lib/services/user-service.ts:90 | backend/internal/users/handler.go::handler.resetUserProfilePictureHandler |
| github.com/pocket-id/pocket-id/backend | POST | /api/admin/users/:id/one-time-access-token | frontend/src/lib/services/user-service.ts:95 | backend/internal/onetimeaccess/handler.go::handler.createTokenForUser |
| github.com/pocket-id/pocket-id/backend | POST | /api/admin/signup-tokens | frontend/src/lib/services/user-service.ts:107 | backend/internal/usersignup/handler.go::handler.createSignupToken |
| github.com/pocket-id/pocket-id/backend | POST | /api/one-time-access-email | frontend/src/lib/services/user-service.ts:128 | backend/internal/onetimeaccess/handler.go::handler.requestEmailAsUnauthenticatedUser |
| github.com/pocket-id/pocket-id/backend | POST | /api/admin/users/:id/one-time-access-email | frontend/src/lib/services/user-service.ts:132 | backend/internal/onetimeaccess/handler.go::handler.requestEmailAsAdmin |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/users/:id/user-groups | frontend/src/lib/services/user-service.ts:138 | backend/internal/users/handler.go::handler.updateUserGroups |
| github.com/pocket-id/pocket-id/backend | POST | /api/signup | frontend/src/lib/services/user-service.ts:145 | backend/internal/usersignup/handler.go::handler.signup |
| github.com/pocket-id/pocket-id/backend | POST | /api/signup/setup | frontend/src/lib/services/user-service.ts:150 | backend/internal/usersignup/handler.go::handler.signUpInitialAdmin |
| github.com/pocket-id/pocket-id/backend | GET | /api/signup/setup | frontend/src/lib/services/user-service.ts:155 | backend/internal/usersignup/handler.go::handler.checkInitialAdminSetupAvailable |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/signup-tokens | frontend/src/lib/services/user-service.ts:159 | backend/internal/usersignup/handler.go::handler.listSignupTokens |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/admin/signup-tokens/:id | frontend/src/lib/services/user-service.ts:164 | backend/internal/usersignup/handler.go::handler.deleteSignupToken |
| github.com/pocket-id/pocket-id/backend | POST | /api/users/me/send-email-verification | frontend/src/lib/services/user-service.ts:168 | backend/internal/emailverification/handler.go::handler.send |
| github.com/pocket-id/pocket-id/backend | POST | /api/users/me/verify-email | frontend/src/lib/services/user-service.ts:173 | backend/internal/emailverification/handler.go::handler.verify |
| github.com/pocket-id/pocket-id/backend | GET | /api/users/me/email-change | frontend/src/lib/services/user-service.ts:178 | backend/internal/emailverification/handler.go::handler.pendingEmailChange |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/users/me/email-change | frontend/src/lib/services/user-service.ts:183 | backend/internal/emailverification/handler.go::handler.cancelEmailChange |
| github.com/pocket-id/pocket-id/backend | GET | /api/version/current | frontend/src/lib/services/version-service.ts:12 | backend/internal/environment/handler.go::handler.getCurrentVersion |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/warnings | frontend/src/lib/services/warning-service.ts:5 | backend/internal/environment/handler.go::handler.getWarnings |
| github.com/pocket-id/pocket-id/backend | GET | /api/webauthn/register/start | frontend/src/lib/services/webauthn-service.ts:11 | backend/internal/webauthn/handler.go::handler.beginRegistration |
| github.com/pocket-id/pocket-id/backend | POST | /api/webauthn/register/finish | frontend/src/lib/services/webauthn-service.ts:14 | backend/internal/webauthn/handler.go::handler.verifyRegistration |
| github.com/pocket-id/pocket-id/backend | GET | /api/webauthn/login/start | frontend/src/lib/services/webauthn-service.ts:16 | backend/internal/webauthn/handler.go::handler.beginLogin |
| github.com/pocket-id/pocket-id/backend | POST | /api/webauthn/login/finish | frontend/src/lib/services/webauthn-service.ts:20 | backend/internal/webauthn/handler.go::handler.verifyLogin |
| github.com/pocket-id/pocket-id/backend | POST | /api/webauthn/logout | frontend/src/lib/services/webauthn-service.ts:26 | backend/internal/webauthn/handler.go::handler.logout |
| github.com/pocket-id/pocket-id/backend | GET | /api/webauthn/credentials | frontend/src/lib/services/webauthn-service.ts:33 | backend/internal/webauthn/handler.go::handler.listCredentials |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/webauthn/credentials/:id | frontend/src/lib/services/webauthn-service.ts:36 | backend/internal/webauthn/handler.go::handler.deleteCredential |
| github.com/pocket-id/pocket-id/backend | PATCH | /api/webauthn/credentials/:id | frontend/src/lib/services/webauthn-service.ts:40 | backend/internal/webauthn/handler.go::handler.updateCredential |
| github.com/pocket-id/pocket-id/backend | POST | /api/webauthn/reauthenticate | frontend/src/lib/services/webauthn-service.ts:44 | backend/internal/webauthn/handler.go::handler.reauthenticate |
| github.com/pocket-id/pocket-id/backend | GET | /api/oidc/interactions/:id | frontend/src/lib/services/oidc-service.ts:28 | backend/internal/oidc/authorization_handler.go::authorizationHandler.getInteractionSession |
| github.com/pocket-id/pocket-id/backend | GET | /api/oidc/end-session/request | frontend/src/lib/services/oidc-service.ts:35 | backend/internal/oidc/end_session_handler.go::endSessionHandler.getEndSessionRequest |
| github.com/pocket-id/pocket-id/backend | POST | /api/oidc/end-session/confirm | frontend/src/lib/services/oidc-service.ts:47 | backend/internal/oidc/end_session_handler.go::endSessionHandler.confirmEndSession |
| github.com/pocket-id/pocket-id/backend | POST | /api/oidc/interactions/:id/complete | frontend/src/lib/services/oidc-service.ts:59 | backend/internal/oidc/authorization_handler.go::authorizationHandler.completeInteraction |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/oidc/clients | frontend/src/lib/services/oidc-service.ts:67 | backend/internal/oidc/client_handler.go::clientHandler.listClientsHandler |
| github.com/pocket-id/pocket-id/backend | POST | /api/admin/oidc/clients | frontend/src/lib/services/oidc-service.ts:72 | backend/internal/oidc/client_handler.go::clientHandler.createClientHandler |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/admin/oidc/clients/:id | frontend/src/lib/services/oidc-service.ts:75 | backend/internal/oidc/client_handler.go::clientHandler.deleteClientHandler |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/oidc/clients/:id | frontend/src/lib/services/oidc-service.ts:79 | backend/internal/oidc/client_handler.go::clientHandler.getClientHandler |
| github.com/pocket-id/pocket-id/backend | PATCH | /api/admin/oidc/clients/:id | frontend/src/lib/services/oidc-service.ts:83 | backend/internal/oidc/client_handler.go::clientHandler.updateClientHandler |
| github.com/pocket-id/pocket-id/backend | POST | /api/admin/oidc/clients/:id/refresh | frontend/src/lib/services/oidc-service.ts:87 | backend/internal/oidc/client_handler.go::clientHandler.refreshClientMetadataHandler |
| github.com/pocket-id/pocket-id/backend | POST | /api/admin/oidc/clients/:id/logo | frontend/src/lib/services/oidc-service.ts:104 | backend/internal/oidc/client_handler.go::clientHandler.updateClientLogoHandler |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/admin/oidc/clients/:id/logo | frontend/src/lib/services/oidc-service.ts:111 | backend/internal/oidc/client_handler.go::clientHandler.deleteClientLogoHandler |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/oidc/logo-presets | frontend/src/lib/services/oidc-service.ts:118 | backend/internal/logopreset/handler.go::handler.search |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/oidc/clients/:id/secrets | frontend/src/lib/services/oidc-service.ts:126 | backend/internal/oidc/client_handler.go::clientHandler.listClientSecretsHandler |
| github.com/pocket-id/pocket-id/backend | POST | /api/admin/oidc/clients/:id/secrets | frontend/src/lib/services/oidc-service.ts:131 | backend/internal/oidc/client_handler.go::clientHandler.createClientSecretHandler |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/admin/oidc/clients/:id/secrets/:secretId | frontend/src/lib/services/oidc-service.ts:137 | backend/internal/oidc/client_handler.go::clientHandler.deleteClientSecretHandler |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/oidc/clients/:id/allowed-user-groups | frontend/src/lib/services/oidc-service.ts:143 | backend/internal/oidc/client_handler.go::clientHandler.updateAllowedUserGroupsHandler |
| github.com/pocket-id/pocket-id/backend | POST | /api/oidc/device/verify | frontend/src/lib/services/oidc-service.ts:153 | backend/internal/oidc/device_handler.go::deviceHandler.verifyDeviceCode |
| github.com/pocket-id/pocket-id/backend | GET | /api/oidc/device/info | frontend/src/lib/services/oidc-service.ts:157 | backend/internal/oidc/device_handler.go::deviceHandler.deviceCodeInfo |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/oidc/clients/:id/preview/:userId | frontend/src/lib/services/oidc-service.ts:162 | backend/internal/oidc/client_handler.go::clientHandler.getClientPreviewHandler |
| github.com/pocket-id/pocket-id/backend | GET | /api/oidc/users/me/clients | frontend/src/lib/services/oidc-service.ts:172 | backend/internal/oidc/client_handler.go::clientHandler.listOwnAccessibleClientsHandler |
| github.com/pocket-id/pocket-id/backend | GET | /api/oidc/users/me/authorized-clients | frontend/src/lib/services/oidc-service.ts:177 | backend/internal/oidc/client_handler.go::clientHandler.listOwnAuthorizedClientsHandler |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/oidc/users/me/authorized-clients/:clientId | frontend/src/lib/services/oidc-service.ts:185 | backend/internal/oidc/client_handler.go::clientHandler.revokeOwnClientAuthorizationHandler |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/oidc/clients/:id/scim-service-provider | frontend/src/lib/services/oidc-service.ts:189 | backend/internal/scimsync/handler.go::handler.getServiceProviderByClient |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/apis | frontend/src/lib/services/apis-service.ts:19 | backend/internal/api/handler.go::handler.list |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/apis/:id | frontend/src/lib/services/apis-service.ts:31 | backend/internal/api/handler.go::handler.get |
| github.com/pocket-id/pocket-id/backend | POST | /api/admin/apis | frontend/src/lib/services/apis-service.ts:36 | backend/internal/api/handler.go::handler.create |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/apis/:id | frontend/src/lib/services/apis-service.ts:41 | backend/internal/api/handler.go::handler.update |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/admin/apis/:id | frontend/src/lib/services/apis-service.ts:46 | backend/internal/api/handler.go::handler.delete |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/apis/:id/permissions | frontend/src/lib/services/apis-service.ts:50 | backend/internal/api/handler.go::handler.updatePermissions |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/apis/:id/cimd-access | frontend/src/lib/services/apis-service.ts:57 | backend/internal/api/handler.go::handler.updateCimdAccess |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/apis/:id/clients | frontend/src/lib/services/apis-service.ts:62 | backend/internal/api/handler.go::handler.listClients |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/apis/:id/assignable-clients | frontend/src/lib/services/apis-service.ts:69 | backend/internal/api/handler.go::handler.listAssignableClients |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/apis/:id/clients/:clientId | frontend/src/lib/services/apis-service.ts:76 | backend/internal/api/handler.go::handler.updateClientAccessForApi |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/admin/apis/:id/clients/:clientId | frontend/src/lib/services/apis-service.ts:84 | backend/internal/api/handler.go::handler.removeClientAccessForApi |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/api-access/:clientId/apis | frontend/src/lib/services/apis-service.ts:90 | backend/internal/api/handler.go::handler.listClientApis |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/api-access/:clientId/assignable-apis | frontend/src/lib/services/apis-service.ts:99 | backend/internal/api/handler.go::handler.listAssignableApis |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/oidc/claim-mapping-policies | frontend/src/lib/services/oidc-claim-mapping-policy-service.ts:18 | backend/internal/claimmappingpolicy/handler.go::handler.list |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/oidc/claim-mapping-policies/:id | frontend/src/lib/services/oidc-claim-mapping-policy-service.ts:26 | backend/internal/claimmappingpolicy/handler.go::handler.get |
| github.com/pocket-id/pocket-id/backend | POST | /api/admin/oidc/claim-mapping-policies | frontend/src/lib/services/oidc-claim-mapping-policy-service.ts:31 | backend/internal/claimmappingpolicy/handler.go::handler.create |
| github.com/pocket-id/pocket-id/backend | PATCH | /api/admin/oidc/claim-mapping-policies/:id | frontend/src/lib/services/oidc-claim-mapping-policy-service.ts:36 | backend/internal/claimmappingpolicy/handler.go::handler.update |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/admin/oidc/claim-mapping-policies/:id | frontend/src/lib/services/oidc-claim-mapping-policy-service.ts:44 | backend/internal/claimmappingpolicy/handler.go::handler.delete |
| github.com/pocket-id/pocket-id/backend | POST | /api/admin/oidc/claim-mapping-policies/preview | frontend/src/lib/services/oidc-claim-mapping-policy-service.ts:53 | backend/internal/oidc/claim_mappings_preview_handler.go::claimMappingsPreviewHandler.previewClaimMappings |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/oidc/claim-mapping-policies/:id/clients | frontend/src/lib/services/oidc-claim-mapping-policy-service.ts:62 | backend/internal/claimmappingpolicy/handler.go::handler.listClients |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/oidc/claim-mapping-policies/:id/assignable-clients | frontend/src/lib/services/oidc-claim-mapping-policy-service.ts:76 | backend/internal/claimmappingpolicy/handler.go::handler.listAssignableClients |
| github.com/pocket-id/pocket-id/backend | POST | /api/admin/oidc/claim-mapping-policies/:id/clients/:clientId | frontend/src/lib/services/oidc-claim-mapping-policy-service.ts:84 | backend/internal/claimmappingpolicy/handler.go::handler.assignClient |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/admin/oidc/claim-mapping-policies/:id/clients/:clientId | frontend/src/lib/services/oidc-claim-mapping-policy-service.ts:90 | backend/internal/claimmappingpolicy/handler.go::handler.removeClient |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/oidc/custom-scopes | frontend/src/lib/services/oidc-claim-mapping-policy-service.ts:96 | backend/internal/claimmappingpolicy/custom_scope_handler.go::handler.listCustomScopes |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/oidc/custom-scopes/keys | frontend/src/lib/services/oidc-claim-mapping-policy-service.ts:101 | backend/internal/claimmappingpolicy/custom_scope_handler.go::handler.listCustomScopeKeys |
| github.com/pocket-id/pocket-id/backend | POST | /api/admin/oidc/custom-scopes | frontend/src/lib/services/oidc-claim-mapping-policy-service.ts:106 | backend/internal/claimmappingpolicy/custom_scope_handler.go::handler.createCustomScope |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/oidc/custom-scopes/:id | frontend/src/lib/services/oidc-claim-mapping-policy-service.ts:111 | backend/internal/claimmappingpolicy/custom_scope_handler.go::handler.updateCustomScope |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/admin/oidc/custom-scopes/:id | frontend/src/lib/services/oidc-claim-mapping-policy-service.ts:116 | backend/internal/claimmappingpolicy/custom_scope_handler.go::handler.deleteCustomScope |
| github.com/pocket-id/pocket-id/backend | GET | /api/application-configuration | frontend/src/lib/services/app-config-service.ts:20 | backend/internal/appconfig/handler.go::listAppConfigHandler |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/application-configuration | frontend/src/lib/services/app-config-service.ts:26 | backend/internal/appconfig/handler.go::listAllAppConfigHandler |
| github.com/pocket-id/pocket-id/backend | PATCH | /api/admin/application-configuration | frontend/src/lib/services/app-config-service.ts:41 | backend/internal/appconfig/handler.go::updateAppConfigHandler |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/application-assets/favicon | frontend/src/lib/services/app-config-service.ts:52 | backend/internal/appassets/handler.go::handler.updateFaviconHandler |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/application-assets/logo | frontend/src/lib/services/app-config-service.ts:59 | backend/internal/appassets/handler.go::handler.updateLogoHandler |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/admin/application-assets/logo | frontend/src/lib/services/app-config-service.ts:66 | backend/internal/appassets/handler.go::handler.deleteLogoHandler |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/application-assets/email | frontend/src/lib/services/app-config-service.ts:76 | backend/internal/appassets/handler.go::handler.updateEmailLogoHandler |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/application-assets/default-profile-picture | frontend/src/lib/services/app-config-service.ts:84 | backend/internal/appassets/handler.go::handler.updateDefaultProfilePicture |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/application-assets/background | frontend/src/lib/services/app-config-service.ts:92 | backend/internal/appassets/handler.go::handler.updateBackgroundImageHandler |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/admin/application-assets/background | frontend/src/lib/services/app-config-service.ts:97 | backend/internal/appassets/handler.go::handler.deleteBackgroundImageHandler |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/admin/application-assets/default-profile-picture | frontend/src/lib/services/app-config-service.ts:102 | backend/internal/appassets/handler.go::handler.deleteDefaultProfilePicture |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/application-assets/font | frontend/src/lib/services/app-config-service.ts:111 | backend/internal/appassets/handler.go::handler.updateFontHandler |
| github.com/pocket-id/pocket-id/backend | DELETE | /api/admin/application-assets/font | frontend/src/lib/services/app-config-service.ts:116 | backend/internal/appassets/handler.go::handler.deleteFontHandler |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/audit-logs/filters/client-names | frontend/src/lib/services/audit-log-service.ts:24 | backend/internal/auditlogs/handler.go::handler.listClientNamesHandler |
| github.com/pocket-id/pocket-id/backend | GET | /api/admin/audit-logs/filters/users | frontend/src/lib/services/audit-log-service.ts:29 | backend/internal/auditlogs/handler.go::handler.listUserNamesWithIdsHandler |
| github.com/pocket-id/pocket-id/backend | POST | /api/admin/scim/service-provider/:id/sync | frontend/src/lib/services/scim-service.ts:7 | backend/internal/scimsync/handler.go::handler.syncServiceProvider |
| github.com/pocket-id/pocket-id/backend | PUT | /api/admin/scim/service-provider/:id | frontend/src/lib/services/scim-service.ts:22 | backend/internal/scimsync/handler.go::handler.updateServiceProvider |
| github.com/pocket-id/pocket-id/backend | GET | /api/features | frontend/src/lib/services/feature-service.ts:5 | backend/internal/feature/module.go::Module.list |
| github.com/pocket-id/pocket-id/backend | GET | /api/version/latest | frontend/src/lib/services/version-service.ts:5 | backend/internal/environment/handler.go::handler.getLatestVersion |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| aws.s3 | PutObject of an uploaded file | backend/internal/storage/s3.go:79 |
| maxmind | GeoLite2 City download | backend/internal/geolite/download.go:41 |
| github | latest release lookup | backend/internal/environment/service.go:119 |
| otel-collector | forwarded browser traces | backend/internal/tracing/telemetry_controller.go:75 |
| crowdin | source message upload | .github/workflows/crowdin-upload.yml:30 |
| crowdin | translation download | .github/workflows/crowdin-download.yml:46 |
| docker-hub | release image push | .goreleaser.yaml:123 |
| FIDO Alliance Metadata Service | metadata blob download | backend/internal/webauthn/metadata_job.go:284 |
| selfh.st icon library | icon index download | backend/internal/logopreset/service.go:110 |
| Pocket ID analytics service | daily heartbeat | backend/internal/analytics/job.go:90 |
| Pocket ID documentation site | documentation index download | backend/internal/mcp/docs.go:157 |
| LDAP directory | LDAP connection, bind and search | backend/internal/ldapsync/service.go:107 |
| SCIM service provider | SCIM /Users and /Groups calls | backend/internal/scimsync/service.go:281 |
| Relying party application | back-channel logout token POST | backend/internal/backchannellogout/service.go:353 |
| SMTP server | SMTP delivery | backend/internal/email/module.go:228 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| database/users | SQL table (GORM) | backend/resources/migrations/sqlite/20261114130000_baseline.sql:60 | entità | backend/internal/users/service.go:372, backend/internal/users/service.go:296, backend/internal/usersignup/cleanup_job.go:89 |  |
| database/user_groups | SQL table (GORM) | backend/resources/migrations/sqlite/20261114130000_baseline.sql:3 | entità | backend/internal/usergroups/service.go:187, backend/internal/usergroups/service.go:137 |  |
| database/user_groups_users | SQL join table | backend/resources/migrations/sqlite/20261114130000_baseline.sql:11 | entità |  |  |
| database/custom_claims | SQL table (GORM) | backend/resources/migrations/sqlite/20261114130000_baseline.sql:20 | entità |  |  |
| database/kv | SQL key-value table | backend/resources/migrations/sqlite/20261114130000_baseline.sql:45 | entità | backend/internal/webauthn/metadata_job.go:257, backend/internal/environment/service.go:95 |  |
| database/storage | SQL table (database file backend) | backend/resources/migrations/sqlite/20261114130000_baseline.sql:51 | entità |  |  |
| database/user_authorized_oidc_clients | SQL table (GORM) | backend/resources/migrations/sqlite/20261114130000_baseline.sql:78 | entità |  |  |
| database/apis | SQL table (GORM) | backend/resources/migrations/sqlite/20261114130000_baseline.sql:86 | entità |  |  |
| database/api_permissions | SQL table (GORM) | backend/resources/migrations/sqlite/20261114130000_baseline.sql:94, backend/internal/api/models.go:35 | entità |  |  |
| database/oauth2_jtis | SQL table (GORM) | backend/resources/migrations/sqlite/20261114130000_baseline.sql:111 | entità |  |  |
| database/interaction_sessions | SQL table (GORM) | backend/resources/migrations/sqlite/20261114130000_baseline.sql:118 | entità | backend/internal/oidc/cleanup.go:35 |  |
| database/webauthn_sessions | SQL table (GORM) | backend/resources/migrations/sqlite/20261114130000_baseline.sql:140 | entità | backend/internal/webauthn/cleanup_job.go:62 |  |
| database/oauth2_sessions | SQL table (GORM) | backend/resources/migrations/sqlite/20261114130000_baseline.sql:151 | entità | backend/internal/oidc/cleanup.go:19 |  |
| database/api_keys | SQL table (GORM) | backend/resources/migrations/sqlite/20261114130000_baseline.sql:167 | entità | backend/internal/apikey/service.go:81, backend/internal/apikey/service.go:239, backend/internal/apikey/service.go:318 |  |
| database/oidc_clients | SQL table (GORM) | backend/resources/migrations/sqlite/20261114130000_baseline.sql:180 | entità |  |  |
| database/reauthentication_tokens | SQL table (GORM) | backend/resources/migrations/sqlite/20261114130000_baseline.sql:208 | entità | backend/internal/webauthn/cleanup_job.go:74 |  |
| database/scim_service_providers | SQL table (GORM) | backend/resources/migrations/sqlite/20261114130000_baseline.sql:217 | entità |  |  |
| database/webauthn_credentials | SQL table (GORM) | backend/resources/migrations/sqlite/20261114130000_baseline.sql:228 | entità |  |  |
| database/oidc_claim_mapping_policies | SQL table (GORM) | backend/resources/migrations/sqlite/20261114130000_baseline.sql:243 | entità |  |  |
| database/audit_logs | SQL table (GORM) | backend/resources/migrations/sqlite/20261114130000_baseline.sql:251 | entità | backend/internal/auditlogs/service.go:64 |  |
| database/oidc_custom_scopes | SQL table (GORM) | backend/resources/migrations/sqlite/20261114130000_baseline.sql:267 | entità |  |  |
| actor-state/francis.db | Francis actor state (SQLite file, or the main Postgres) | backend/internal/bootstrap/actors_bootstrap.go:246 | database |  |  |
| files/uploads | file storage (filesystem, S3 or database backend) | backend/internal/common/env_config.go:46, backend/internal/common/env_config.go:92 | filesystem | backend/internal/users/service.go:224, backend/internal/webauthn/metadata_job.go:341, backend/internal/storage/cleanup_job.go:49 |  |
| files/cache | cache folder | backend/internal/common/env_config.go:200 | filesystem | backend/internal/users/service.go:163, backend/internal/geolite/download.go:104 |  |
| database/oidc_clients_allowed_user_groups | SQL table (GORM) | backend/resources/migrations/postgres/20261114130000_baseline.sql:115 | entità |  |  |
| database/oidc_clients_allowed_apis | SQL table (GORM) | backend/resources/migrations/postgres/20261114130000_baseline.sql:31 | entità |  |  |
| database/oidc_clients_allowed_api_permissions | SQL table (GORM) | backend/resources/migrations/postgres/20261114130000_baseline.sql:31 | entità |  |  |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| backend/internal/common/env_config.go:67, .env.example:4 | APP_URL | backend/internal/common/env_config.go:227 |
| backend/internal/common/env_config.go:66, .env.example:9 | ENCRYPTION_KEY | backend/internal/common/env_config.go:227 |
| backend/internal/common/env_config.go:69 | DB_CONNECTION_STRING | backend/internal/common/env_config.go:227 |
| backend/internal/common/env_config.go:65 | APP_ENV | backend/internal/common/env_config.go:227 |
| backend/internal/common/env_config.go:70, .env.example:15 | TRUST_PROXY | backend/internal/common/env_config.go:227 |
| backend/internal/common/env_config.go:73 | AUDIT_LOG_RETENTION_DAYS | backend/internal/common/env_config.go:227 |
| backend/internal/common/env_config.go:81 | STATIC_API_KEY | backend/internal/common/env_config.go:227 |
| backend/internal/common/env_config.go:92 | FILE_BACKEND | backend/internal/common/env_config.go:227 |
| backend/internal/common/env_config.go:93 | UPLOAD_PATH | backend/internal/common/env_config.go:227 |
| backend/internal/common/env_config.go:102 | PORT | backend/internal/common/env_config.go:227 |
| backend/internal/common/env_config.go:103 | HOST | backend/internal/common/env_config.go:227 |
| backend/internal/common/env_config.go:124, .env.example:16 | MAXMIND_LICENSE_KEY | backend/internal/common/env_config.go:227 |
| backend/internal/common/env_config.go:126 | GEOLITE_DB_URL | backend/internal/common/env_config.go:227 |
| backend/internal/common/env_config.go:137 | FIDO_MDS_URL | backend/internal/common/env_config.go:227 |
| backend/internal/common/env_config.go:150 | FRANCIS_RUNTIME_ADDRESS | backend/internal/common/env_config.go:227 |
| backend/internal/common/env_config.go:164 | HA_ENABLED | backend/internal/common/env_config.go:227 |
| backend/internal/common/env_config.go:166 | LOG_LEVEL | backend/internal/common/env_config.go:227 |
| backend/internal/common/env_config.go:71 | PROXY_PROTOCOL | backend/internal/common/env_config.go:227, backend/internal/bootstrap/router_bootstrap.go:299 |
| backend/internal/common/env_config.go:72 | TRUSTED_PLATFORM | backend/internal/common/env_config.go:227, backend/internal/bootstrap/router_bootstrap.go:132 |
| backend/internal/common/env_config.go:74 | ANALYTICS_DISABLED | backend/internal/common/env_config.go:227, backend/internal/analytics/job.go:75 |
| backend/internal/common/env_config.go:75 | ALLOW_DOWNGRADE | backend/internal/common/env_config.go:227, backend/internal/utils/db_migration_util.go:212 |
| backend/internal/common/env_config.go:76 | ALLOW_INSECURE_CALLBACK_URLS | backend/internal/common/env_config.go:227, backend/internal/bootstrap/services_bootstrap.go:230 |
| backend/internal/common/env_config.go:77 | INTERNAL_APP_URL | backend/internal/common/env_config.go:227, backend/internal/oidc/discovery_handler.go:55 |
| backend/internal/common/env_config.go:78 | UI_CONFIG_DISABLED | backend/internal/common/env_config.go:227, backend/internal/appconfig/service.go:48 |
| backend/internal/common/env_config.go:79 | DISABLE_RATE_LIMITING | backend/internal/common/env_config.go:227, backend/internal/middleware/rate_limit.go:72 |
| backend/internal/common/env_config.go:80 | VERSION_CHECK_DISABLED | backend/internal/common/env_config.go:227, backend/internal/environment/service.go:64 |
| backend/internal/common/env_config.go:85 | ALLOWED_FRAME_ANCESTORS | backend/internal/common/env_config.go:227, backend/internal/utils/csp.go:86 |
| backend/internal/common/env_config.go:90 | CACHE_PATH | backend/internal/common/env_config.go:227 |
| backend/internal/common/env_config.go:94 | S3_BUCKET | backend/internal/common/env_config.go:227, backend/internal/bootstrap/bootstrap.go:245 |
| backend/internal/common/env_config.go:95 | S3_REGION | backend/internal/common/env_config.go:227, backend/internal/bootstrap/bootstrap.go:246 |
| backend/internal/common/env_config.go:96 | S3_ENDPOINT | backend/internal/common/env_config.go:227, backend/internal/bootstrap/bootstrap.go:247 |
| backend/internal/common/env_config.go:97 | S3_ACCESS_KEY_ID | backend/internal/common/env_config.go:227, backend/internal/bootstrap/bootstrap.go:248 |
| backend/internal/common/env_config.go:98 | S3_SECRET_ACCESS_KEY | backend/internal/common/env_config.go:227, backend/internal/bootstrap/bootstrap.go:249 |
| backend/internal/common/env_config.go:99 | S3_FORCE_PATH_STYLE | backend/internal/common/env_config.go:227, backend/internal/bootstrap/bootstrap.go:250 |
| backend/internal/common/env_config.go:100 | S3_DISABLE_DEFAULT_INTEGRITY_CHECKS | backend/internal/common/env_config.go:227, backend/internal/bootstrap/bootstrap.go:251 |
| backend/internal/common/env_config.go:104 | UNIX_SOCKET | backend/internal/common/env_config.go:227, backend/internal/bootstrap/router_bootstrap.go:283 |
| backend/internal/common/env_config.go:105 | UNIX_SOCKET_MODE | backend/internal/common/env_config.go:227, backend/internal/bootstrap/socket.go:33 |
| backend/internal/common/env_config.go:106 | SYSTEMD_SOCKET | backend/internal/common/env_config.go:227, backend/internal/bootstrap/router_bootstrap.go:281 |
| backend/internal/common/env_config.go:107 | LOCAL_IPV6_RANGES | backend/internal/common/env_config.go:227, backend/internal/iplocation/ip.go:81 |
| backend/internal/common/env_config.go:111 | OUTBOUND_ALLOWED_HOSTS_CLIENT_LOGO | backend/internal/common/env_config.go:227, backend/internal/outbound/clients.go:50 |
| backend/internal/common/env_config.go:112 | OUTBOUND_ALLOWED_HOSTS_CLIENT_METADATA | backend/internal/common/env_config.go:227, backend/internal/outbound/clients.go:52 |
| backend/internal/common/env_config.go:113 | OUTBOUND_ALLOWED_HOSTS_SCIM | backend/internal/common/env_config.go:227 |
| backend/internal/common/env_config.go:114 | OUTBOUND_ALLOWED_HOSTS_BACKCHANNEL_LOGOUT | backend/internal/common/env_config.go:227 |
| backend/internal/common/env_config.go:115 | OUTBOUND_ALLOWED_HOSTS_FEDERATED_JWKS | backend/internal/common/env_config.go:227 |
| backend/internal/common/env_config.go:116 | OUTBOUND_ALLOWED_HOSTS_LDAP_PICTURE | backend/internal/common/env_config.go:227, backend/internal/outbound/clients.go:60 |
| backend/internal/common/env_config.go:119 | TLS_CERT | backend/internal/common/env_config.go:227, backend/internal/bootstrap/router_bootstrap.go:353 |
| backend/internal/common/env_config.go:120 | TLS_KEY | backend/internal/common/env_config.go:227, backend/internal/bootstrap/router_bootstrap.go:354 |
| backend/internal/common/env_config.go:121 | TLS_CERT_FILE | backend/internal/common/env_config.go:227, backend/internal/bootstrap/router_bootstrap.go:355 |
| backend/internal/common/env_config.go:122 | TLS_KEY_FILE | backend/internal/common/env_config.go:227, backend/internal/bootstrap/router_bootstrap.go:356 |
| backend/internal/common/env_config.go:125 | GEOLITE_DB_PATH | backend/internal/common/env_config.go:227, backend/internal/bootstrap/services_bootstrap.go:396 |
| backend/internal/common/env_config.go:128 | CLOUDFLARE_LOCATION_HEADERS | backend/internal/common/env_config.go:227, backend/internal/bootstrap/services_bootstrap.go:389 |
| backend/internal/common/env_config.go:133 | ICON_LIBRARY_URL | backend/internal/common/env_config.go:227 |
| backend/internal/common/env_config.go:141 | FIDO_CMDS_URL | backend/internal/common/env_config.go:227 |
| backend/internal/common/env_config.go:144 | CLUSTER_PORT | backend/internal/common/env_config.go:227 |
| backend/internal/common/env_config.go:145 | CLUSTER_ADDRESS | backend/internal/common/env_config.go:227 |
| backend/internal/common/env_config.go:154 | FRANCIS_HOST_PSK | backend/internal/common/env_config.go:227 |
| backend/internal/common/env_config.go:158 | FRANCIS_HOST_JWT_FILE | backend/internal/common/env_config.go:227 |
| backend/internal/common/env_config.go:161 | FRANCIS_CA | backend/internal/common/env_config.go:227 |
| backend/internal/common/env_config.go:167 | LOG_JSON | backend/internal/common/env_config.go:227, backend/internal/bootstrap/observability_boostrap.go:97 |
| backend/internal/common/env_config.go:171 | LOG_QUERY_ARGS | backend/internal/common/env_config.go:227 |
| backend/internal/common/env_config.go:175 | DISMISS_SQLITE_STORAGE_WARNING | backend/internal/common/env_config.go:227 |
| frontend/src/routes/healthz/+server.ts:5 | INTERNAL_BACKEND_URL | frontend/src/routes/healthz/+server.ts:5 |
| frontend/src/lib/services/api-service.ts:17 | DEVELOPMENT_BACKEND_URL | frontend/src/lib/services/api-service.ts:17 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | whole_system | port | port_in | surface | needs | note | in_daodan | targets | runner | scope | launcher | shell | env | also_in | before | interactive |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts |  | Web interface | . | docker, compose, up | convention | dichiarato | docker-compose.yml:2 | pocket-id: | Starts the released pocketid/pocket-id image with its data and cache volumes | yes | 1411 | docker-compose.yml:7 | web | `{"files": [{"name": ".env", "at": "docker-compose.yml:5"}], "env": [{"name": "APP_URL", "at": ".env.example:4"}, {"name": "ENCRYPTION_KEY", "at": ".env.example:9"}]}` | The compose file pulls the published image; it does not build the checkout | not measured |  |  |  |  |  |  |  |  |  |
| prepares | pocket-id-repo |  | . | vp, config, --no-agent | project | dichiarato | package.json:6 | vp config --no-agent | Root prepare script run on install: writes the Vite+ configuration hooks |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| starts |  | Web interface | . | vp, -C, frontend, run, dev | project | dichiarato | package.json:7 | vp -C frontend run dev | Root wrapper that starts the SvelteKit dev server of the frontend | yes | 3000 | frontend/package.json:10 | web | `{"commands": [{"name": "backend start on port 1411", "at": "frontend/vite.config.ts:52"}]}` |  | not measured | pocket-id-frontend |  |  |  |  |  |  |  |  |
| builds | pocket-id-repo |  | . | vp, -C, frontend, run, build | project | dichiarato | package.json:8 | vp -C frontend run build | Root wrapper that builds the static frontend into backend/frontend/dist |  |  |  |  |  |  | not measured | pocket-id-frontend |  |  |  |  |  |  |  |  |
| tests | pocket-id-repo | Web interface | . | vp, -C, packages/tests, run, test | project | dichiarato | package.json:9 | vp -C packages/tests run test | Root wrapper that runs the Playwright end-to-end suite |  | 1511 | packages/tests/playwright.config.ts:33 | web |  |  | not measured | pocket-id-tests, pocket-id-frontend, github.com/pocket-id/pocket-id/backend | playwright | ui |  |  |  |  |  |  |
| starts | pocket-id-frontend | Web interface | frontend | vp, dev, --port, 3000 | project | dichiarato | frontend/package.json:10 | vp dev --port 3000 | SvelteKit dev server; /api and the OIDC paths are proxied to the back end |  | 3000 | frontend/package.json:10 | web | `{"env": [{"name": "DEVELOPMENT_BACKEND_URL", "at": "frontend/vite.config.ts:52"}]}` | DEVELOPMENT_BACKEND_URL is optional: the proxy falls back to http://localhost:1411 | not measured |  |  |  |  |  |  |  |  |  |
| builds | pocket-id-frontend |  | frontend | vp, build | project | dichiarato | frontend/package.json:11 | "build": "vp build" | Builds the static SvelteKit site (adapter-static) into BUILD_OUTPUT_PATH or ../backend/frontend/dist |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| starts | pocket-id-frontend | Web interface | frontend | vp, preview, --port, 3000 | project | dichiarato | frontend/package.json:12 | vp preview --port 3000 | Serves the built frontend for a preview |  | 3000 | frontend/package.json:12 | web |  |  | not measured |  |  |  |  |  |  |  |  |  |
| debug | pocket-id-frontend | Web interface | frontend | vp, run, dev | project | dichiarato | .vscode/launch.json:18 | "name": "Frontend" | VS Code launch configuration that runs the frontend dev server under the Node debugger |  | 3000 | frontend/package.json:10 | web | `{"files": [{"name": "frontend/.env", "at": ".vscode/launch.json:21"}]}` |  | not measured |  |  |  | `{"tool": "vscode", "type": "node", "request": "launch", "runtimeExecutable": "vp"}` |  |  |  |  |  |
| builds | @pocket-id/ui |  | packages/ui | svelte-package | project | dichiarato | packages/ui/package.json:54 | "prepack": "svelte-package" | Packages the Svelte component library into dist before packing |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| tests | pocket-id-tests | Web interface | packages/tests | playwright, test | project | dichiarato | packages/tests/package.json:6 | "test": "playwright test" | Runs the 26 Playwright specs against a running e2e test build of the server |  | 1511 | packages/tests/playwright.config.ts:33 | web | `{"services": [{"name": "pocket-id (e2etest build)", "at": "packages/tests/setup/docker-compose.yml:17"}, {"name": "lldap", "at": "packages/tests/setup/docker-compose.yml:3"}, {"name": "scim-test-server", "at": "packages/tests/setup/docker-compose.yml:13"}], "env": [{"name": "APP_URL", "at": "packages/tests/playwright.config.ts:33"}]}` |  | not measured | pocket-id-frontend, github.com/pocket-id/pocket-id/backend | playwright | ui |  |  |  |  |  |  |
| builds | pocket-id-tests |  | packages/tests/setup | docker, compose, -f, $DOCKER_COMPOSE_FILE, build | ci | dichiarato | .github/workflows/ci.yml:343 | docker compose -f "$DOCKER_COMPOSE_FILE" build | Builds the e2e images: the server with BUILD_TAGS=e2etest and the seeded LLDAP image |  |  |  |  |  | DOCKER_COMPOSE_FILE is one of docker-compose.yml, -postgres, -s3 or -francis by matrix (ci.yml:324-331); each variant extends lldap, scim-test-server and pocket-id from docker-compose.yml and adds postgres:17 (docker-compose-postgres.yml:11-12), the standalone francis-runtime (docker-compose-francis.yml:12-15) or localstack-s3 (docker-compose-s3.yml:10-11), which pocket-id waits for | not measured |  |  |  |  | yes |  |  |  |  |
| starts | pocket-id-tests | Web interface | packages/tests/setup | docker, compose, -f, $DOCKER_COMPOSE_FILE, up, -d, --no-build | ci | dichiarato | .github/workflows/ci.yml:444 | up -d --no-build | Starts one e2e stack per shard (server over HTTPS, LLDAP, SCIM test server) |  | 1511 | packages/tests/setup/docker-compose.yml:22 | web |  |  | not measured |  |  |  |  | yes | `{"COMPOSE_PROJECT_NAME": "e2e-$shard", "APP_PORT": "$((1510 + shard))", "SCIM_PORT": "$((18200 + shard))"}` |  |  |  |
| prepares | pocket-id-tests |  | . | vp, -C, packages/tests, install, --frozen-lockfile | ci | dichiarato | .github/workflows/ci.yml:424 | vp -C packages/tests install --frozen-lockfile | Installs the test package dependencies |  |  |  |  |  |  | not measured |  |  |  |  |  |  | .github/workflows/ci.yml:588 |  |  |
| prepares | pocket-id-tests |  | . | vp, -C, packages/tests, exec, playwright, install, --with-deps, chromium | ci | dichiarato | .github/workflows/ci.yml:428 | playwright install --with-deps chromium | Installs Chromium and its system libraries for Playwright |  |  |  |  |  |  | not measured |  |  |  |  |  |  | .github/workflows/ci.yml:592 |  |  |
| tests | pocket-id-tests | Web interface | packages/tests | vp, exec, playwright, test, --shard=$shard/$E2E_SHARDS | ci | dichiarato | .github/workflows/ci.yml:481 | vp exec playwright test --shard | Sharded Playwright run over six database, storage and Francis combinations |  | 1511 | packages/tests/setup/docker-compose.yml:22 | web | `{"tools": [{"name": "vite-plus", "at": ".github/workflows/ci.yml:348"}], "env": [{"name": "APP_URL", "at": ".github/workflows/ci.yml:480"}, {"name": "E2E_SHARD", "at": ".github/workflows/ci.yml:479"}, {"name": "SCIM_SERVICE_PROVIDER_URL", "at": ".github/workflows/ci.yml:480"}]}` |  | not measured | pocket-id-frontend, github.com/pocket-id/pocket-id/backend | playwright | ui |  | yes | `{"E2E_SHARD": "$shard", "APP_URL": "https://localhost:$APP_PORT"}` | .github/workflows/ci.yml:615 | `[{"root": ".", "argv": ["vp", "-C", "packages/tests", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:424"}, {"root": ".", "argv": ["vp", "-C", "packages/tests", "exec", "playwright", "install", "--with-deps", "chromium"], "declared_in": ".github/workflows/ci.yml:428"}, {"root": "packages/tests/setup", "argv": ["docker", "compose", "-f", "$DOCKER_COMPOSE_FILE", "up", "-d", "--no-build"], "declared_in": ".github/workflows/ci.yml:444"}]` |  |
| prepares | pocket-id-tests |  | packages/tests/setup | ./kubernetes/cluster.sh | ci | dichiarato | .github/workflows/ci.yml:569 | ./kubernetes/cluster.sh | Creates the kind cluster for the Helm chart e2e job |  |  |  |  |  |  | not measured |  |  |  |  | yes |  |  |  |  |
| starts | pocket-id | Web interface | packages/tests/setup/kubernetes | ./up.sh, $E2E_SHARDS | ci | dichiarato | .github/workflows/ci.yml:605 | ./up.sh "$E2E_SHARDS" | Installs the Helm chart in the kind cluster, one namespace per shard |  |  |  | web |  |  | not measured |  |  |  |  | yes |  |  |  |  |
| builds | pocket-id |  | . | helm, template, pocket-id, charts/pocket-id, --values, $values | ci | dichiarato | .github/workflows/ci.yml:262 | helm template pocket-id charts/pocket-id | Renders the chart with each values file of charts/pocket-id/ci |  |  |  |  |  |  | not measured |  |  |  |  | yes |  |  |  |  |
| prepares | pocketid-email-templates |  | packages/email-templates | tsx, build.ts | project | dichiarato | packages/email-templates/package.json:6 | "build": "tsx build.ts" | Renders the React Email templates into Go templates under backend/resources/email-templates |  |  |  |  |  |  | not measured | github.com/pocket-id/pocket-id/backend |  |  |  |  |  |  |  |  |
| prepares | pocketid-email-templates |  | packages/email-templates | tsx, watch, build.ts | project | dichiarato | packages/email-templates/package.json:7 | tsx watch build.ts | Same template generation, rerun on every change |  |  |  |  |  |  | not measured | github.com/pocket-id/pocket-id/backend |  |  |  |  |  |  |  | yes |
| starts | pocketid-email-templates |  | packages/email-templates | email, dev, --port, 3030 | project | dichiarato | packages/email-templates/package.json:8 | email dev --port 3030 | React Email preview server for the templates |  | 3030 | packages/email-templates/package.json:8 | web |  |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | pocketid-email-templates |  | packages/email-templates | email, export | project | dichiarato | packages/email-templates/package.json:9 | "export": "email export" | Exports the templates as static HTML |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| tests | github.com/pocket-id/pocket-id/backend |  | backend | go, test, -tags, exclude_frontend,unit, ./... | project | dichiarato | backend/Makefile:3 | go test -tags exclude_frontend,unit ./... | Go unit tests without the embedded frontend |  |  |  |  |  |  | not measured |  | go test | unit |  |  |  |  |  |  |
| tests | github.com/pocket-id/pocket-id/backend |  | backend | go, test, -race, -tags, exclude_frontend,unit, ./... | project | dichiarato | backend/Makefile:7 | CGO_ENABLED=1 go test -race | Go unit tests with the race detector |  |  |  |  |  |  | not measured |  | go test | unit |  |  | `{"CGO_ENABLED": "1"}` |  |  |  |
| prepares | github.com/pocket-id/pocket-id/backend |  | backend | go, mod, download | ci | dichiarato | .github/workflows/ci.yml:170 | run: go mod download | Downloads the Go modules |  |  |  |  |  |  | not measured |  |  |  |  |  |  | .github/workflows/ci.yml:205 |  |  |
| tests | github.com/pocket-id/pocket-id/backend |  | backend | go, test, -tags=exclude_frontend,unit, -v, ./... | ci | dichiarato | .github/workflows/ci.yml:183 | go test "-tags=exclude_frontend,unit" -v ./... | Backend unit tests on Linux and Windows runners |  |  |  |  | `{"services": [{"name": "postgres (Linux runners only, for the SQLite/Postgres schema parity test)", "at": ".github/workflows/ci.yml:176"}], "env": [{"name": "POCKET_ID_TEST_POSTGRES_URL", "at": ".github/workflows/ci.yml:178"}, {"name": "POCKET_ID_TEST_POSTGRES_REQUIRED", "at": ".github/workflows/ci.yml:179"}], "tools": [{"name": "go", "at": ".github/workflows/ci.yml:165"}]}` |  | not measured |  | go test | unit |  |  |  |  | `[{"root": "backend", "argv": ["go", "mod", "download"], "declared_in": ".github/workflows/ci.yml:170"}]` |  |
| tests | github.com/pocket-id/pocket-id/backend |  | backend | go, test, -race, -tags=exclude_frontend,unit, ./... | ci | dichiarato | .github/workflows/ci.yml:209 | go test -race "-tags=exclude_frontend,unit" ./... | Backend unit tests with the race detector |  |  |  |  |  |  | not measured |  | go test | unit |  |  |  |  | `[{"root": "backend", "argv": ["go", "mod", "download"], "declared_in": ".github/workflows/ci.yml:205"}]` |  |
| builds | github.com/pocket-id/pocket-id/backend |  | backend | go, build, -o, ./.bin/pocket-id, ./cmd | project | dichiarato | backend/.air.toml:6 | go build -o ./.bin/pocket-id ./cmd | Build step of the air live-reload configuration |  |  |  |  |  |  | not measured |  |  |  |  |  | `{"CGO_ENABLED": "0"}` |  |  |  |
| debug | github.com/pocket-id/pocket-id/backend | Web interface | backend |  | project | dichiarato | .vscode/launch.json:5 | "name": "Backend" | VS Code Go debug launch of the server without the embedded frontend |  | 1411 | backend/internal/common/env_config.go:204 | web | `{"files": [{"name": "backend/.env", "at": ".vscode/launch.json:8"}], "env": [{"name": "ENCRYPTION_KEY", "at": "backend/internal/common/env_config.go:255"}]}` |  | not measured |  |  |  | `{"tool": "vscode", "type": "go", "request": "launch", "mode": "debug", "program": "${workspaceFolder}/backend/cmd/main.go", "buildFlags": "-tags=exclude_frontend"}` |  | `{"APP_ENV": "development"}` |  |  |  |
| prepares | pocket-id-frontend |  | docker | vp, -C, frontend, install, --frozen-lockfile, --prefer-offline | project | dichiarato | docker/Dockerfile:16 | vp -C frontend install --frozen-lockfile --prefer-offline | Installs the frontend dependencies in the image build |  |  |  |  |  | Image stage frontend-builder, WORKDIR /app (docker/Dockerfile:11); the build context is the repository root | not measured |  |  |  |  |  |  |  |  |  |
| builds | pocket-id-frontend |  | docker | vp, -C, frontend, run, build | project | dichiarato | docker/Dockerfile:23 | BUILD_OUTPUT_PATH=dist vp -C frontend run build | Builds the frontend into frontend/dist inside the image build |  |  |  |  |  | Image stage frontend-builder, WORKDIR /app (docker/Dockerfile:11) | not measured |  |  |  |  |  | `{"BUILD_OUTPUT_PATH": "dist"}` |  |  |  |
| prepares | github.com/pocket-id/pocket-id/backend |  | docker | go, mod, download | project | dichiarato | docker/Dockerfile:31 | go mod download | Downloads the Go modules in the image build |  |  |  |  |  | Image stage backend-builder, WORKDIR /build (docker/Dockerfile:28), holding backend/go.mod and go.sum | not measured |  |  |  |  |  |  |  |  |  |
| builds | github.com/pocket-id/pocket-id/backend |  | docker | go, build, -tags, ${BUILD_TAGS}, -ldflags=-X github.com/pocket-id/pocket-id/backend/internal/version.Current=${VERSION} -buildid=${VERSION}, -trimpath, -o, /build/pocket-id, . | project | dichiarato | docker/Dockerfile:43 | go build | Builds the static server binary with the frontend embedded |  |  |  |  |  | Image stage backend-builder, WORKDIR /build/cmd (docker/Dockerfile:37), the backend copied to /build; VERSION is read from .version (docker/Dockerfile:40) | not measured |  |  |  |  | yes | `{"CGO_ENABLED": "0", "GOOS": "linux"}` |  |  |  |
| starts | github.com/pocket-id/pocket-id/backend | Web interface | docker | /app/pocket-id | project | dichiarato | docker/Dockerfile:67 | CMD ["/app/pocket-id"] | Container start of the server, which also serves the embedded web interface |  | 1411 | docker/Dockerfile:62 | web | `{"env": [{"name": "ENCRYPTION_KEY", "at": "backend/internal/common/env_config.go:255"}]}` | Final distroless image, WORKDIR /app (docker/Dockerfile:60) | not measured |  |  |  |  |  |  |  |  |  |
| starts | github.com/pocket-id/pocket-id/backend | Web interface | docker | /app/pocket-id | project | dichiarato | docker/Dockerfile-prebuilt:26 | CMD ["/app/pocket-id"] | Container start of the prebuilt release binary, which also serves the embedded web interface |  | 1411 | docker/Dockerfile-prebuilt:21 | web | `{"env": [{"name": "ENCRYPTION_KEY", "at": "backend/internal/common/env_config.go:255"}]}` | Distroless image around the binary GoReleaser built (COPY at docker/Dockerfile-prebuilt:12), WORKDIR /app (:19) | not measured |  |  |  |  |  |  |  |  |  |
| starts | github.com/pocket-id/pocket-id/backend | Web interface | docker | /app/pocket-id | project | dichiarato | docker/Dockerfile-prebuilt-debian:33 | CMD ["/app/pocket-id"] | Container start of the prebuilt release binary on Debian, which also serves the embedded web interface |  | 1411 | docker/Dockerfile-prebuilt-debian:28 | web | `{"env": [{"name": "ENCRYPTION_KEY", "at": "backend/internal/common/env_config.go:255"}]}` | Debian slim image around the binary GoReleaser built (COPY at docker/Dockerfile-prebuilt-debian:19), WORKDIR /app (:26) | not measured |  |  |  |  |  |  |  |  |  |
| prepares | pocket-id-frontend |  | . | vp, -C, frontend, install, --frozen-lockfile | ci | dichiarato | .github/workflows/ci.yml:231 | vp -C frontend install --frozen-lockfile | Installs the frontend dependencies before svelte-check |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | pocket-id-frontend |  | . | vp, -C, frontend, run, build | ci | dichiarato | .github/workflows/ci.yml:234 | vp -C frontend run build | Builds the frontend before svelte-check |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| builds |  |  | . | goreleaser, release, --clean, --skip=validate, --parallelism=4 | ci | dichiarato | .github/workflows/release.yml:257 | args: release --clean --skip=validate --parallelism=4 | Release build: frontend build hook, Go binaries for every platform, container images and the GitHub release | yes |  |  |  | `{"tools": [{"name": "goreleaser", "at": ".github/workflows/release.yml:253"}]}` | Run through the GoReleaser action; its before hooks are .goreleaser.yaml:10-11 | not measured |  |  |  |  |  |  |  |  |  |
| builds |  |  | . | goreleaser, release, --clean, --skip=announce,validate, --parallelism=4 | ci | dichiarato | .github/workflows/build-next.yml:77 | release --clean --skip=announce,validate --parallelism=4 | Build of the next images on every push to the main branch | yes |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| prepares |  |  | . | vp, install | project | dichiarato | .devcontainer/devcontainer.json:24 | "postCreateCommand" | Dev container post-create step: installs the pnpm workspace. | yes |  |  |  | `{"tools": [{"name": "vite-plus", "at": ".devcontainer/devcontainer.json:3"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |
| prepares |  |  | backend | go, mod, download | project | dichiarato | .devcontainer/devcontainer.json:24 | "postCreateCommand" | Dev container post-create step: downloads the Go modules of the backend. | yes |  |  |  | `{"tools": [{"name": "go", "at": ".devcontainer/devcontainer.json:6"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | rests_on | port | port_in | surface | needs | note | in_daodan | before |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | github.com/pocket-id/pocket-id/backend | Web interface | backend | air | proposal | proposto | Live-reload start of the server with air | The project ships an air configuration whose build and binary lines give the live-reload start; no script calls air | backend/.air.toml:5, backend/.air.toml:6 | 1411 | backend/internal/common/env_config.go:204 | web | `{"env": [{"name": "ENCRYPTION_KEY", "at": "backend/internal/common/env_config.go:255"}]}` | air itself is not a dependency of the project; without the frontend build the binary needs -tags exclude_frontend | not measured | `[{"root": ".", "argv": ["vp", "-C", "frontend", "run", "build"], "declared_in": "package.json:8"}]` |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| APP_URL | Public URL of the instance; the e2e suite also uses it as the base URL under test | no | github.com/pocket-id/pocket-id/backend, pocket-id-tests | starts, tests, debug | backend/internal/common/env_config.go:67, packages/tests/playwright.config.ts:33 | no | backend/internal/common/env_config.go:203 | `[{"where": "template", "at": ".env.example:4", "how": "literal"}, {"where": "compose", "at": "packages/tests/setup/docker-compose.yml:26", "how": "reference"}, {"where": "ci", "at": ".github/workflows/ci.yml:480", "how": "reference"}, {"where": "template", "at": "backend/.env.development-example:7", "how": "literal"}]` |  |
| ENCRYPTION_KEY | Key that encrypts stored secrets; validation rejects it under 16 bytes (env_config.go:255); can be read from a file | yes | github.com/pocket-id/pocket-id/backend | starts, tests, debug | backend/internal/common/env_config.go:66 | yes |  | `[{"where": "template", "at": ".env.example:9", "how": "empty"}, {"where": "compose", "at": "packages/tests/setup/docker-compose.yml:30", "how": "literal"}, {"where": "compose", "at": "packages/tests/setup/docker-compose-francis.yml:32", "how": "literal"}, {"where": "template", "at": "backend/.env.development-example:12", "how": "empty"}]` |  |
| DB_CONNECTION_STRING | SQLite path or postgres:// URL of the database; empty uses the SQLite default; can be read from a file | yes | github.com/pocket-id/pocket-id/backend | starts, tests | backend/internal/common/env_config.go:69, backend/internal/common/env_config.go:345 | no | backend/internal/common/env_config.go:345 |  |  |
| APP_ENV | Runtime environment (production, development or test) | no | github.com/pocket-id/pocket-id/backend | starts, tests, debug | backend/internal/common/env_config.go:65 | no | backend/internal/common/env_config.go:196 | `[{"where": "dockerfile", "at": "docker/Dockerfile:63", "how": "literal"}, {"where": "compose", "at": "packages/tests/setup/docker-compose.yml:24", "how": "literal"}, {"where": "script", "at": ".vscode/launch.json:10", "how": "literal"}, {"where": "compose", "at": "packages/tests/setup/docker-compose-postgres.yml:27", "how": "literal"}, {"where": "compose", "at": "packages/tests/setup/docker-compose-francis.yml:31", "how": "literal"}, {"where": "template", "at": "backend/.env.development-example:4", "how": "literal"}]` |  |
| PORT | HTTP port of the server | no | github.com/pocket-id/pocket-id/backend | starts, tests | backend/internal/common/env_config.go:102 | no | backend/internal/common/env_config.go:204 | `[{"where": "compose", "at": "packages/tests/setup/docker-compose.yml:25", "how": "reference"}, {"where": "template", "at": "backend/.env.development-example:8", "how": "literal"}, {"where": "template", "at": "frontend/.env.development-example:3", "how": "literal"}]` |  |
| HOST | Address the server listens on | no | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:103 | no | backend/internal/common/env_config.go:205 | `[{"where": "script", "at": ".devcontainer/devcontainer.json:21", "how": "literal"}]` |  |
| TRUST_PROXY | Whether the server trusts a reverse proxy in front of it | no | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:70 | no |  | `[{"where": "template", "at": ".env.example:15", "how": "literal"}]` |  |
| AUDIT_LOG_RETENTION_DAYS | Days audit log entries are kept; validated to be above 0 | no | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:73 | no | backend/internal/common/env_config.go:201 |  |  |
| STATIC_API_KEY | Optional static API key, at least 16 characters when set; can be read from a file | yes | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:81 | no |  |  | static API key for the X-API-Key header |
| CACHE_PATH | Folder of files Pocket ID can download or render again, such as the GeoLite database | no | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:90 | no | backend/internal/common/env_config.go:200 |  |  |
| FILE_BACKEND | Storage backend for uploads: filesystem, s3 or database | no | github.com/pocket-id/pocket-id/backend | starts, tests | backend/internal/common/env_config.go:92 | no | backend/internal/common/env_config.go:199 | `[{"where": "compose", "at": "packages/tests/setup/docker-compose.yml:31", "how": "reference"}, {"where": "compose", "at": "packages/tests/setup/docker-compose-postgres.yml:29", "how": "reference"}, {"where": "compose", "at": "packages/tests/setup/docker-compose-francis.yml:33", "how": "reference"}, {"where": "compose", "at": "packages/tests/setup/docker-compose-s3.yml:33", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:335", "how": "variable"}]` |  |
| UPLOAD_PATH | Folder of uploaded files for the filesystem backend | no | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:93, backend/internal/common/env_config.go:599 | no | backend/internal/common/env_config.go:599 |  |  |
| MAXMIND_LICENSE_KEY | MaxMind licence key for the GeoLite2 download; can be read from a file | yes | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:124 | no |  | `[{"where": "template", "at": ".env.example:16", "how": "empty"}, {"where": "template", "at": "backend/.env.development-example:9", "how": "literal"}]` | GeoLite2 IP geolocation of sign-ins |
| GEOLITE_DB_URL | Download URL of the GeoLite2 City database | no | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:126 | no | backend/internal/common/env_config.go:209 |  |  |
| CLOUDFLARE_LOCATION_HEADERS | Trusts location headers of a Cloudflare proxy instead of GeoLite | no | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:128 | no |  |  |  |
| ICON_LIBRARY_URL | Base URL of the icon collection for OIDC client logos; disabled turns it off | no | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:133 | no | backend/internal/common/env_config.go:210 |  |  |
| FIDO_MDS_URL | URL of the FIDO metadata blob; disabled never downloads it | no | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:137 | no | backend/internal/common/env_config.go:211 |  |  |
| FIDO_CMDS_URL | URL of the FIDO convenience metadata | no | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:141 | no | backend/internal/common/env_config.go:212 |  |  |
| CLUSTER_PORT | Port where this replica listens for the other replicas | no | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:144 | no | backend/internal/common/env_config.go:206 |  |  |
| CLUSTER_ADDRESS | Address where this replica listens for the other replicas | no | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:145 | no | backend/internal/common/env_config.go:207 |  |  |
| FRANCIS_RUNTIME_ADDRESS | embedded runs the actor runtime in process; any other value is the address of a standalone Francis runtime | no | github.com/pocket-id/pocket-id/backend | starts, tests | backend/internal/common/env_config.go:150 | no | backend/internal/common/env_config.go:208 | `[{"where": "compose", "at": "packages/tests/setup/docker-compose-francis.yml:35", "how": "literal"}]` |  |
| FRANCIS_HOST_PSK | Pre-shared key matching the runtime's bootstrap.hostPSK; one of it or FRANCIS_HOST_JWT_FILE is needed with a standalone runtime | yes | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:154 | no |  | `[{"where": "compose", "at": "packages/tests/setup/docker-compose-francis.yml:37", "how": "literal"}]` | connection to a standalone Francis runtime |
| FRANCIS_HOST_JWT_FILE | Path of the host JWT file, the alternative to FRANCIS_HOST_PSK | no | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:158 | no |  |  | connection to a standalone Francis runtime |
| FRANCIS_CA | PEM cluster CA of a standalone Francis runtime, pinned before the first connection | no | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:161 | no |  |  |  |
| HA_ENABLED | High-availability mode for several replicas on one database; requires PostgreSQL | no | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:164 | no |  |  |  |
| LOG_LEVEL | Log level: debug, info, warn or error | no | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:166 | no | backend/internal/common/env_config.go:197 |  |  |
| LOG_QUERY_ARGS | Includes SQL parameter values in traces and debug query logs | no | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:171 | no |  |  |  |
| DISMISS_SQLITE_STORAGE_WARNING | Dismisses the SQLite storage warning when set to the exact confirmation phrase | no | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:175 | no |  |  |  |
| OUTBOUND_ALLOWED_HOSTS_SCIM | Private or reserved destinations SCIM requests may reach | no | github.com/pocket-id/pocket-id/backend | starts, tests | backend/internal/common/env_config.go:113 | no | backend/internal/common/env_config.go:214 | `[{"where": "compose", "at": "packages/tests/setup/docker-compose.yml:33", "how": "literal"}]` |  |
| OUTBOUND_ALLOWED_HOSTS_BACKCHANNEL_LOGOUT | Private or reserved destinations back-channel logout requests may reach | no | github.com/pocket-id/pocket-id/backend | starts, tests | backend/internal/common/env_config.go:114 | no | backend/internal/common/env_config.go:215 | `[{"where": "compose", "at": "packages/tests/setup/docker-compose.yml:32", "how": "literal"}]` |  |
| OUTBOUND_ALLOWED_HOSTS_FEDERATED_JWKS | Private or reserved destinations federated JWKS requests may reach | no | github.com/pocket-id/pocket-id/backend | starts, tests | backend/internal/common/env_config.go:115 | no | backend/internal/common/env_config.go:216 | `[{"where": "compose", "at": "packages/tests/setup/docker-compose.yml:34", "how": "literal"}]` |  |
| TLS_CERT_FILE | Certificate file the e2e stack serves HTTPS with | no | github.com/pocket-id/pocket-id/backend | tests | backend/internal/common/env_config.go:121 | no |  | `[{"where": "compose", "at": "packages/tests/setup/docker-compose.yml:27", "how": "literal"}]` |  |
| INTERNAL_BACKEND_URL | Back-end URL the frontend health route forwards /healthz to | no | pocket-id-frontend | starts | frontend/src/routes/healthz/+server.ts:5 | no |  |  |  |
| DEVELOPMENT_BACKEND_URL | Back end the dev server proxies to and the API client calls during server rendering | no | pocket-id-frontend | starts, debug | frontend/vite.config.ts:52, frontend/src/lib/services/api-service.ts:17 | no | frontend/vite.config.ts:52 | `[{"where": "template", "at": "frontend/.env.development-example:2", "how": "literal"}]` |  |
| BUILD_OUTPUT_PATH | Output folder of the static frontend build | no | pocket-id-frontend | builds | frontend/vite.config.ts:29 | no | frontend/vite.config.ts:29 | `[{"where": "dockerfile", "at": "docker/Dockerfile:23", "how": "literal"}]` |  |
| E2E_SHARD | Shard number; selects the per-shard output folder and the blob reporter | no | pocket-id-tests | tests | packages/tests/playwright.config.ts:8 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:479", "how": "reference"}]` |  |
| SCIM_SERVICE_PROVIDER_URL | URL of the SCIM test server the e2e cleanup resets | no | pocket-id-tests | tests | packages/tests/utils/cleanup.util.ts:24 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:480", "how": "reference"}]` | reset of the SCIM test server between tests |
| APP_PORT | Host port of one e2e stack | no |  | tests | packages/tests/setup/docker-compose.yml:22 | no | packages/tests/setup/docker-compose.yml:22 | `[{"where": "ci", "at": ".github/workflows/ci.yml:443", "how": "reference"}]` |  |
| SCIM_PORT | Host port of the SCIM test server of one e2e stack | no |  | tests | packages/tests/setup/docker-compose.yml:16 | no | packages/tests/setup/docker-compose.yml:16 | `[{"where": "ci", "at": ".github/workflows/ci.yml:443", "how": "reference"}]` |  |
| POCKET_ID_TEST_POSTGRES_URL | Address of the Postgres the backend unit tests compare the schema with | yes | github.com/pocket-id/pocket-id/backend | tests | backend/internal/utils/testing/database.go:132 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:178", "how": "literal"}]` | SQLite/Postgres schema parity test |
| POCKET_ID_TEST_POSTGRES_REQUIRED | Makes the schema parity test fail instead of skipping when Postgres is missing (ci.yml:173) | no | github.com/pocket-id/pocket-id/backend | tests | backend/internal/utils/testing/database.go:134 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:179", "how": "literal"}]` |  |
| BUILD_TAGS | Go build tags of the image build; e2etest adds the test routes | no | github.com/pocket-id/pocket-id/backend | builds, tests | docker/Dockerfile:6, docker/Dockerfile:44 | no | docker/Dockerfile:6 | `[{"where": "compose", "at": "packages/tests/setup/docker-compose.yml:41", "how": "literal"}]` |  |
| FRANCIS_VERSION | Francis runtime version written into the e2e .env from backend/go.mod | no |  | tests | .github/workflows/ci.yml:336 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:336", "how": "reference"}]` |  |
| PROXY_PROTOCOL | Trusted senders whose PROXY protocol header the TCP listener accepts; not used with a Unix socket | no | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:71, backend/internal/bootstrap/router_bootstrap.go:299 | no |  |  |  |
| TRUSTED_PLATFORM | Platform header Gin takes the client IP from (r.TrustedPlatform) | no | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:72, backend/internal/bootstrap/router_bootstrap.go:133 | no |  |  |  |
| ANALYTICS_DISABLED | Turns off the daily analytics heartbeat of production instances | no | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:74, backend/internal/analytics/job.go:75 | no |  |  |  |
| ALLOW_DOWNGRADE | Rolls back database migrations of a newer version at start instead of keeping them | no | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:75, backend/internal/utils/db_migration_util.go:212 | no |  |  |  |
| ALLOW_INSECURE_CALLBACK_URLS | Accepts non-HTTPS OIDC redirect URLs; true by default | no | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:76, backend/internal/oidc/provider.go:59 | no | backend/internal/common/env_config.go:202 |  |  |
| INTERNAL_APP_URL | Base URL of the token, userinfo, introspection, JWKS and PAR endpoints in the OIDC discovery document; APP_URL when unset | no | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:77, backend/internal/oidc/discovery_handler.go:55 | no | backend/internal/common/env_config.go:546 |  |  |
| UI_CONFIG_DISABLED | The environment holds the whole application configuration, which the admin interface then cannot change | no | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:78, backend/internal/appconfig/service.go:48 | no |  |  |  |
| DISABLE_RATE_LIMITING | Turns off the request rate limits | no | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:79, backend/internal/middleware/rate_limit.go:72 | no |  |  |  |
| VERSION_CHECK_DISABLED | Turns off the check for a newer release | no | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:80, backend/internal/environment/service.go:64 | no |  |  |  |
| ALLOWED_FRAME_ANCESTORS | Origins allowed to embed Pocket ID in a frame (CSP frame-ancestors) | no | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:85, backend/internal/utils/csp.go:86 | no |  |  |  |
| S3_BUCKET | Bucket of the S3 file backend | no | github.com/pocket-id/pocket-id/backend | starts, tests | backend/internal/common/env_config.go:94, backend/internal/bootstrap/bootstrap.go:245 | no |  | `[{"where": "compose", "at": "packages/tests/setup/docker-compose-s3.yml:34", "how": "literal"}]` |  |
| S3_REGION | Region of the S3 file backend | no | github.com/pocket-id/pocket-id/backend | starts, tests | backend/internal/common/env_config.go:95, backend/internal/bootstrap/bootstrap.go:246 | no |  | `[{"where": "compose", "at": "packages/tests/setup/docker-compose-s3.yml:35", "how": "literal"}]` |  |
| S3_ENDPOINT | Endpoint of an S3-compatible store (LocalStack in the e2e S3 stack) | no | github.com/pocket-id/pocket-id/backend | starts, tests | backend/internal/common/env_config.go:96, backend/internal/bootstrap/bootstrap.go:247 | no |  | `[{"where": "compose", "at": "packages/tests/setup/docker-compose-s3.yml:36", "how": "literal"}]` |  |
| S3_ACCESS_KEY_ID | Access key id of the S3 credentials | yes | github.com/pocket-id/pocket-id/backend | starts, tests | backend/internal/common/env_config.go:97, backend/internal/bootstrap/bootstrap.go:248 | no |  | `[{"where": "compose", "at": "packages/tests/setup/docker-compose-s3.yml:37", "how": "literal"}]` |  |
| S3_SECRET_ACCESS_KEY | Secret access key of the S3 credentials | yes | github.com/pocket-id/pocket-id/backend | starts, tests | backend/internal/common/env_config.go:98, backend/internal/bootstrap/bootstrap.go:249 | no |  | `[{"where": "compose", "at": "packages/tests/setup/docker-compose-s3.yml:38", "how": "literal"}]` |  |
| S3_FORCE_PATH_STYLE | Path-style bucket addressing for the S3 client | no | github.com/pocket-id/pocket-id/backend | starts, tests | backend/internal/common/env_config.go:99, backend/internal/bootstrap/bootstrap.go:250 | no |  | `[{"where": "compose", "at": "packages/tests/setup/docker-compose-s3.yml:39", "how": "literal"}]` |  |
| S3_DISABLE_DEFAULT_INTEGRITY_CHECKS | Turns off the S3 client's default integrity checks | no | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:100, backend/internal/bootstrap/bootstrap.go:251 | no |  |  |  |
| UNIX_SOCKET | Unix socket path the server listens on instead of TCP; exclusive with SYSTEMD_SOCKET and PROXY_PROTOCOL | no | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:104, backend/internal/bootstrap/router_bootstrap.go:283 | no |  |  |  |
| UNIX_SOCKET_MODE | Octal file mode of the Unix socket | no | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:105, backend/internal/bootstrap/socket.go:34 | no |  |  |  |
| SYSTEMD_SOCKET | Listens on the socket passed by systemd socket activation | no | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:106, backend/internal/bootstrap/router_bootstrap.go:281 | no |  |  |  |
| LOCAL_IPV6_RANGES | Comma-separated IPv6 ranges treated as local network for IP location and outbound checks | no | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:107, backend/internal/iplocation/ip.go:81 | no |  |  |  |
| OUTBOUND_ALLOWED_HOSTS_CLIENT_LOGO | Private or reserved destinations client logo downloads may reach | no | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:111, backend/internal/outbound/clients.go:50 | no |  |  |  |
| OUTBOUND_ALLOWED_HOSTS_CLIENT_METADATA | Private or reserved destinations client metadata fetches may reach | no | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:112, backend/internal/outbound/clients.go:52 | no |  |  |  |
| OUTBOUND_ALLOWED_HOSTS_LDAP_PICTURE | Private or reserved destinations LDAP profile picture downloads may reach | no | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:116, backend/internal/outbound/clients.go:60 | no |  |  |  |
| TLS_CERT | TLS certificate given inline; any TLS variable turns on HTTPS | no | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:119, backend/internal/bootstrap/router_bootstrap.go:353 | no |  |  |  |
| TLS_KEY | TLS private key given inline | yes | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:120, backend/internal/bootstrap/router_bootstrap.go:354 | no |  |  |  |
| TLS_KEY_FILE | Path of the TLS private key file | no | github.com/pocket-id/pocket-id/backend, pocket-id-tests | starts, tests | backend/internal/common/env_config.go:122, backend/internal/bootstrap/router_bootstrap.go:356 | no |  | `[{"where": "compose", "at": "packages/tests/setup/docker-compose.yml:28", "how": "literal"}]` |  |
| GEOLITE_DB_PATH | Path of the GeoLite2 City database; GeoLite2-City.mmdb in CACHE_PATH by default | no | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:125, backend/internal/bootstrap/services_bootstrap.go:396 | no | backend/internal/common/env_config.go:309 |  |  |
| LOG_JSON | Writes logs as JSON | no | github.com/pocket-id/pocket-id/backend | starts | backend/internal/common/env_config.go:167, backend/internal/bootstrap/observability_boostrap.go:97 | no |  |  |  |
| SCIM_SERVICE_PROVIDER_URL_INTERNAL | SCIM endpoint as Pocket ID reaches it inside the test stack, typed into the provider form; the tests that need it are skipped without it | no | pocket-id-tests | tests | packages/tests/specs/scim.spec.ts:19, packages/tests/specs/scim.spec.ts:104 | no | packages/tests/specs/scim.spec.ts:19 | `[{"where": "ci", "at": ".github/workflows/ci.yml:480", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:614", "how": "literal"}]` | SCIM provisioning tests |
| E2E_KUBERNETES_NAMESPACE | Namespace of the chart stack; when set, the CLI tests run their commands with kubectl instead of Docker Compose | no | pocket-id-tests | tests | packages/tests/specs/cli.spec.ts:17 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:613", "how": "reference"}]` | command line tests against the Helm chart stack |
| GITHUB_TOKEN | Token of the workflow run, given to GoReleaser (release.yml:259, build-next.yml:79), to the version and changelog update step (release.yml:115), to the Publish step that pushes the Helm chart (release.yml:353) and as the password of the GitHub Container Registry login of each image push (release.yml:244, build-next.yml:54) | yes |  | release | .github/workflows/release.yml:259, .github/workflows/build-next.yml:79, .github/workflows/release.yml:121, .github/workflows/release.yml:244, .github/workflows/release.yml:355, .github/workflows/build-next.yml:54 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:259", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-next.yml:79", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release.yml:121", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release.yml:244", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release.yml:355", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-next.yml:54", "how": "secret"}]` |  |
| GORELEASER_KEY | Licence key of GoReleaser Pro, the distribution both release steps run (distribution: goreleaser-pro) | yes |  | release | .github/workflows/release.yml:260, .github/workflows/build-next.yml:82 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:260", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-next.yml:82", "how": "secret"}]` |  |
| MACOS_SIGN_P12 | Signing certificate of the macOS binaries; notarization runs only when it is set (.goreleaser.yaml:234) | yes |  | release | .github/workflows/release.yml:261, .github/workflows/build-next.yml:83, .goreleaser.yaml:234, .goreleaser.yaml:238 | no |  | `[{"where": "ci", "at": ".github/workflows/release.yml:261", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-next.yml:83", "how": "secret"}]` | macOS signing and notarization of the binaries |
| MACOS_SIGN_PASSWORD | Password of the macOS signing certificate | yes |  | release | .github/workflows/release.yml:262, .github/workflows/build-next.yml:84, .goreleaser.yaml:239 | no |  | `[{"where": "ci", "at": ".github/workflows/release.yml:262", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-next.yml:84", "how": "secret"}]` | macOS signing and notarization of the binaries |
| MACOS_NOTARY_KEY | Key of the notarization service account | yes |  | release | .github/workflows/release.yml:263, .github/workflows/build-next.yml:85, .goreleaser.yaml:243 | no |  | `[{"where": "ci", "at": ".github/workflows/release.yml:263", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-next.yml:85", "how": "secret"}]` | macOS signing and notarization of the binaries |
| MACOS_NOTARY_KEY_ID | Id of the notarization key | yes |  | release | .github/workflows/release.yml:264, .github/workflows/build-next.yml:86, .goreleaser.yaml:242 | no |  | `[{"where": "ci", "at": ".github/workflows/release.yml:264", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-next.yml:86", "how": "secret"}]` | macOS signing and notarization of the binaries |
| MACOS_NOTARY_ISSUER_ID | Issuer id of the notarization key | yes |  | release | .github/workflows/release.yml:265, .github/workflows/build-next.yml:87, .goreleaser.yaml:241 | no |  | `[{"where": "ci", "at": ".github/workflows/release.yml:265", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-next.yml:87", "how": "secret"}]` | macOS signing and notarization of the binaries |
| DISCORD_WEBHOOK_ID | Id of the Discord webhook GoReleaser's enabled discord announcer posts the release to (build-next skips announce) | yes |  | release | .github/workflows/release.yml:266, .goreleaser.yaml:251 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:266", "how": "secret"}]` |  |
| DISCORD_WEBHOOK_TOKEN | Token of that Discord webhook | yes |  | release | .github/workflows/release.yml:267, .goreleaser.yaml:251 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:267", "how": "secret"}]` |  |
| SKIP_RELEASE | When set, GoReleaser publishes no GitHub release (.goreleaser.yaml:263); the next build sets it | no |  | release | .github/workflows/build-next.yml:80, .goreleaser.yaml:263 | no |  | `[{"where": "ci", "at": ".github/workflows/build-next.yml:80", "how": "literal"}]` |  |
| SKIP_CHANGELOG | Set by the next build; no file of the repository reads it (.goreleaser.yaml:248 disables the changelog anyway) | no |  | release | .github/workflows/build-next.yml:81 | no |  | `[{"where": "ci", "at": ".github/workflows/build-next.yml:81", "how": "literal"}]` |  |
| DOCKERHUB_USERNAME | Docker Hub user of the image push login | no |  | release | .github/workflows/release.yml:249, .github/workflows/build-next.yml:59 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:249", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-next.yml:59", "how": "secret"}]` |  |
| DOCKERHUB_TOKEN | Docker Hub token of the image push login | yes |  | release | .github/workflows/release.yml:250, .github/workflows/build-next.yml:60 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:250", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-next.yml:60", "how": "secret"}]` |  |
| CROWDIN_PERSONAL_TOKEN | Crowdin API token (crowdin.yml:2 names it) for uploading sources and downloading translations; the release first downloads translations | yes |  | release | crowdin.yml:2, .github/workflows/crowdin-upload.yml:39, .github/workflows/crowdin-download.yml:56, .github/workflows/release.yml:32 | yes |  | `[{"where": "ci", "at": ".github/workflows/crowdin-upload.yml:39", "how": "secret"}, {"where": "ci", "at": ".github/workflows/crowdin-download.yml:56", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release.yml:32", "how": "secret"}]` |  |
| BOT_APP_CLIENT_ID | Client id of the GitHub App whose installation token the release, the translation download and the PR check use | no |  | release | .github/workflows/release.yml:138, .github/workflows/release.yml:197, .github/workflows/release.yml:289, .github/workflows/crowdin-download.yml:62, .github/workflows/pr-quality.yml:17 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:138", "how": "variable"}, {"where": "ci", "at": ".github/workflows/crowdin-download.yml:62", "how": "variable"}, {"where": "ci", "at": ".github/workflows/pr-quality.yml:17", "how": "variable"}]` |  |
| BOT_APP_PRIVATE_KEY | Private key of that GitHub App | yes |  | release | .github/workflows/release.yml:139, .github/workflows/release.yml:198, .github/workflows/release.yml:290, .github/workflows/crowdin-download.yml:63, .github/workflows/pr-quality.yml:18, .github/workflows/release.yml:33 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:139", "how": "secret"}, {"where": "ci", "at": ".github/workflows/crowdin-download.yml:63", "how": "secret"}, {"where": "ci", "at": ".github/workflows/pr-quality.yml:18", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release.yml:33", "how": "secret"}]` |  |
| GH_TOKEN | Token of the gh command: the run token where CI lists the changed files (ci.yml:48, :52), the App token in the release and translation jobs | yes |  | tests, release | .github/workflows/ci.yml:36, .github/workflows/crowdin-download.yml:69, .github/workflows/release.yml:149, .github/workflows/release.yml:203, .github/workflows/release.yml:295 | yes |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:36", "how": "variable"}, {"where": "ci", "at": ".github/workflows/crowdin-download.yml:69", "how": "variable"}, {"where": "ci", "at": ".github/workflows/release.yml:149", "how": "variable"}, {"where": "ci", "at": ".github/workflows/release.yml:203", "how": "variable"}, {"where": "ci", "at": ".github/workflows/release.yml:295", "how": "variable"}]` |  |
| APP_SLUG | Slug of the GitHub App, used to name the bot that commits | no |  | release | .github/workflows/crowdin-download.yml:73, .github/workflows/release.yml:153 | yes |  | `[{"where": "ci", "at": ".github/workflows/crowdin-download.yml:70", "how": "variable"}, {"where": "ci", "at": ".github/workflows/release.yml:150", "how": "variable"}]` |  |
| BUMP | Version bump chosen when the release is dispatched, passed to git cliff --bump | no |  | release | .github/workflows/release.yml:70 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:68", "how": "variable"}]` |  |
| VERSION | New version, written to .version and to the chart's version and appVersion | no |  | release | .github/workflows/release.yml:123, .github/workflows/release.yml:125 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:118", "how": "variable"}, {"where": "ci", "at": ".github/workflows/release.yml:146", "how": "variable"}]` |  |
| UI_VERSION | New version of @pocket-id/ui, written to packages/ui/package.json when it is not empty | no |  | release | .github/workflows/release.yml:126, .github/workflows/release.yml:127 | no |  | `[{"where": "ci", "at": ".github/workflows/release.yml:119", "how": "variable"}]` |  |
| RELEASE_TAG | Tag of the release: changelog entry, git tag and the published draft | no |  | release | .github/workflows/release.yml:131, .github/workflows/release.yml:161, .github/workflows/release.yml:206, .github/workflows/release.yml:300 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:120", "how": "variable"}, {"where": "ci", "at": ".github/workflows/release.yml:147", "how": "variable"}, {"where": "ci", "at": ".github/workflows/release.yml:184", "how": "variable"}, {"where": "ci", "at": ".github/workflows/release.yml:297", "how": "variable"}]` |  |
| UI_TAG | Tag of the @pocket-id/ui release, pushed when it is not empty | no |  | release | .github/workflows/release.yml:163, .github/workflows/release.yml:164 | no |  | `[{"where": "ci", "at": ".github/workflows/release.yml:148", "how": "variable"}]` |  |
| GH_REPO | Repository of the run, for gh and the link to the published release | no |  | release | .github/workflows/release.yml:300 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:296", "how": "variable"}]` |  |
| OWNER | Repository owner, the namespace of the chart pushed to oci://ghcr.io/OWNER/charts | no |  | release | .github/workflows/release.yml:360 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:356", "how": "variable"}]` |  |
| REPO | Repository whose changed files decide which CI jobs run | no |  | tests | .github/workflows/ci.yml:48, .github/workflows/ci.yml:52 | yes |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:37", "how": "variable"}]` |  |
| EVENT_NAME | Event of the run: pull request files or push comparison | no |  | tests | .github/workflows/ci.yml:46, .github/workflows/ci.yml:80 | yes |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:38", "how": "variable"}]` |  |
| PR_NUMBER | Pull request whose files are listed | no |  | tests | .github/workflows/ci.yml:48 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:39", "how": "variable"}]` |  |
| BEFORE | Commit before the push, start of the compared range | no |  | tests | .github/workflows/ci.yml:52 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:40", "how": "variable"}]` |  |
| SHA | Commit of the push, end of the compared range | no |  | tests | .github/workflows/ci.yml:52 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:41", "how": "variable"}]` |  |
| LOCALE_FILES | Changed translated locale files, each rejected because translations are managed on Crowdin | no |  | tests | .github/workflows/ci.yml:99 | yes |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:96", "how": "variable"}]` |  |
| E2E_SHARDS | Number of parallel end-to-end shards, each with its own stack and playwright --shard | no |  | tests | .github/workflows/ci.yml:441, .github/workflows/ci.yml:477, .github/workflows/ci.yml:481 | yes |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:276", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:542", "how": "literal"}]` |  |
| DOCKER_COMPOSE_FILE | Compose file of the test stack, chosen by matrix (ci.yml:324-330) and exported to the later steps | no |  | tests | .github/workflows/ci.yml:343, .github/workflows/ci.yml:444 | yes |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:332", "how": "variable"}]` |  |
| COMPOSE_PROJECT_NAME | Compose project of each shard (e2e-N), read by docker compose so the shards' stacks stay apart | no |  | tests | .github/workflows/ci.yml:444 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:443", "how": "variable"}, {"where": "ci", "at": ".github/workflows/ci.yml:479", "how": "variable"}]` |  |
| RESULTS | Results of the needed jobs, checked by the final status job | no |  | tests | .github/workflows/ci.yml:677 | yes |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:673", "how": "variable"}]` |  |
| PLAYWRIGHT_HTML_OUTPUT_DIR | Folder of the merged Playwright HTML report | no | pocket-id-tests | tests | .github/workflows/ci.yml:501, .github/workflows/ci.yml:643 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:501", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:643", "how": "literal"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/pocket-id/pocket-id/backend | Web interface | certificate | /webauthn/login/finish | Passkey (WebAuthn) sign-in; the e2e build seeds users with stored passkeys through POST /api/test/reset | frontend/src/lib/services/webauthn-service.ts:20 | backend/internal/webauthn/module.go:111 | `{"from": "fixture", "env": [], "at": "backend/internal/e2etest/service.go:148", "user": "tim"}` | tests of pocket-id-tests, Passkey sign-in | method certificate: the method list is closed and a passkey is a public-key credential |
| github.com/pocket-id/pocket-id/backend | Web interface | certificate | userService.signupInitialUser( | On a fresh instance the first administrator registers through the initial setup and adds a passkey | frontend/src/routes/signup/setup/+page.svelte:22 | backend/internal/usersignup/module.go:137 | `{"from": "registration", "env": []}` | Account sign-up and initial setup, Passkey registration | method certificate: the method list is closed and a passkey is a public-key credential |
| github.com/pocket-id/pocket-id/backend | Web interface | token | "/one-time-access-token" | One-time access token, created by an administrator, by email, or by the one-time-access-token command for an existing user | backend/internal/onetimeaccess/module.go:89 | backend/internal/onetimeaccess/module.go:89 | `{"from": "seed", "env": [], "at": "backend/internal/cmds/one_time_access_token.go:23"}` | Login code sign-in |  |
| github.com/pocket-id/pocket-id/backend |  | api key | X-API-Key | API access with the static API key from STATIC_API_KEY in the X-API-Key header | backend/internal/authz/openapi.go:9 | backend/internal/apikey/service.go:258 | `{"from": "none", "env": ["STATIC_API_KEY"]}` |  |  |
| github.com/pocket-id/pocket-id/backend |  | api key | X-API-Key | Personal API key created by a signed-in user and sent in the X-API-Key header | backend/internal/authz/openapi.go:9 | backend/internal/middleware/authenticator.go:140 | `{"from": "registration", "env": [], "at": "backend/internal/apikey/module.go:79"}` | API key lifecycle and expiry notice |  |
| github.com/pocket-id/pocket-id/backend |  | basic | /oidc/token | Confidential OIDC client authenticating to the token endpoint with its client secret (client_secret_basic or client_secret_post); the e2e build seeds client secrets, an administrator creates them otherwise | backend/internal/oidc/module.go:252 | backend/internal/oidc/client_secret_hasher.go:24 | `{"from": "fixture", "env": [], "at": "backend/internal/e2etest/service.go:221", "user": "3654a746-35d4-4321-ac61-0bdcff2b4055"}` | Token issuance and user info, tests of pocket-id-tests |  |
| github.com/pocket-id/pocket-id/backend |  | basic | /oidc/token | Client secret generated by an administrator for an OIDC client | backend/internal/oidc/module.go:252 | backend/internal/oidc/client_secret_hasher.go:24 | `{"from": "registration", "env": [], "at": "frontend/src/routes/settings/admin/oidc-clients/[id]/secrets-section.svelte:75"}` | OIDC client administration, Token issuance and user info |  |
| github.com/pocket-id/pocket-id/backend |  | token | /oidc/token | OIDC client authenticating with a JWT client assertion signed by a federated identity provider; the e2e build signs assertions with POST /api/externalidp/sign | backend/internal/oidc/module.go:252 | backend/internal/oidc/federated_client_auth.go:142 | `{"from": "fixture", "env": [], "at": "backend/internal/e2etest/module.go:71"}` | Token issuance and user info, tests of pocket-id-tests |  |
| github.com/pocket-id/pocket-id/backend |  | token | r.Dispatch(method, authz.MCPPath, m.serve) | OAuth bearer access token issued by Pocket ID itself, accepted by the MCP endpoint and the REST API; the e2e build mints one with POST /api/test/accesstoken | backend/internal/mcp/module.go:64 | backend/internal/middleware/authenticator.go:204 | `{"from": "fixture", "env": [], "at": "backend/internal/e2etest/module.go:67"}` | MCP tool access, tests of pocket-id-tests |  |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Top-level folder .oss-scanner/ and the files AGENTS.md, README.md, LICENSE | Scanner threat model, agent instructions and documentation: not part of the running system. |
| End-to-end test routes /api/test/* and /api/externalidp/* (backend/internal/e2etest) | Registered only by the e2e test build of the router; modelled in graph.json, not as a node. |
| Reverse proxy or platform in front of the server (CLOUDFLARE_LOCATION_HEADERS, TRUSTED_PLATFORM) | Optional deployment component that only supplies request headers: the client IP header (backend/internal/bootstrap/router_bootstrap.go:133) and Cloudflare location headers that replace the GeoLite resolver (backend/internal/bootstrap/services_bootstrap.go:389-390); no file of the repository declares the proxy, so no external node is drawn. |

### Of the graph

| what | class |
| --- | --- |
| Image URLs built in frontend/src/lib/utils/cached-asset-util.ts (application assets, profile pictures, client logos, authenticator icons) and the /authorize link of frontend/src/routes/interaction/+page.svelte are loaded by the browser, not through the API service; they are not joined as callers | large_surface_not_enumerated |
| Database writers are listed only for the tables whose write lines were read; readers of every table are not enumerated | large_surface_not_enumerated |
| Application settings live both in environment variables (env_config.go) and in the database-backed AppConfig model (backend/internal/appconfig/model.go, 51 fields with an env tag) read at runtime; only the server's environment variables of env_config.go are listed in config, the build, test and CI variables are in commands.json | large_surface_not_enumerated |
| The SvelteKit build writes to backend/frontend/dist (frontend/vite.config.ts:29, BUILD_OUTPUT_PATH overrides it; docker/Dockerfile:34 copies it there), which backend/frontend/frontend_included.go:25 embeds (//go:embed all:dist/*) unless the exclude_frontend build tag selects frontend_excluded.go; RegisterFrontend (frontend_included.go:76) serves it as a single-page app, so its page routes are not Gin registrations | build_wiring |
| 26 Playwright spec files in packages/tests/specs are not listed one by one | large_surface_not_enumerated |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| pocket-id-tests | packages/tests/setup/docker-compose.yml lines 9, 11 and 30 set LLDAP_JWT_SECRET, LLDAP_LDAP_USER_PASS and ENCRYPTION_KEY to literal values | Test-only values written in the e2e compose file; the values were not read | secret_in_source |
| github.com/pocket-id/pocket-id/backend | .github/workflows/ci.yml lines 176 and 178 write the CI Postgres password and the test Postgres URL as literals | Throwaway database of the unit test job; the values were not read | secret_in_source |
| pocket-id-tests | packages/tests/setup/tls/key.pem is a committed private key of the e2e TLS certificate | Test certificate for the HTTPS e2e stack; the file was not opened | secret_in_source |
|  | docker-compose.yml (env_file .env) and .vscode/launch.json (backend/.env, frontend/.env) read .env files that are not committed | Only the templates .env.example, backend/.env.development-example and frontend/.env.development-example are tracked; the values come from the person | environment_file |
| pocketid-email-templates | the email template package has no tests | No test file or test script in packages/email-templates | no_tests |
| @pocket-id/ui | the UI component library has no tests of its own | Its only scripts are prepack and svelte-check (packages/ui/package.json:54-55); it is exercised through the frontend e2e suite | no_tests |
| pocket-id-frontend | the frontend has no unit tests, only the Playwright suite of pocket-id-tests | frontend/package.json declares no test script | no_unit_tests |
| pocket-id-frontend | svelte-check (frontend/package.json:13, ci.yml:240), lint and format scripts | Type checking and formatting are none of the five kinds | other_kind |
| github.com/pocket-id/pocket-id/backend | golangci-lint run -c .golangci.yml (backend/Makefile:11) | Lint is none of the five kinds | other_kind |
| pocket-id | helm lint charts/pocket-id --strict (ci.yml:261) | Lint is none of the five kinds | other_kind |
| pocket-id-repo | check, lint, format and format:check root scripts (package.json:10-13) and svelte-check of packages/ui (ci.yml:243) | Checks and formatting are none of the five kinds | other_kind |
| github.com/pocket-id/pocket-id/backend | The <NAME>_FILE variants of the variables tagged options:"file" (DB_CONNECTION_STRING, ENCRYPTION_KEY, FRANCIS_HOST_PSK, FRANCIS_CA and others), resolved by resolveFileBasedEnvVariable (backend/internal/common/env_config.go:718), and the 51 env-tagged fields of backend/internal/appconfig/model.go that hold the whole application configuration when UI_CONFIG_DISABLED is set (backend/internal/appconfig/service.go:47-48) | Generated per field by reflection rather than declared one by one; listing each would repeat the struct tags, so they are counted here, not listed | not_established |
|  | PUID and PGID set in .env.example:17-18 | No tracked file reads them: the images run as USER 65532:65532 (docker/Dockerfile-prebuilt:15, docker/Dockerfile-prebuilt-debian:22) and docker-compose.yml does not pass them, so their effect cannot be established from the repository | not_established |
| pocket-id-tests | packages/tests/setup/docker-compose-s3.yml lines 14, 15, 37 and 38 (LocalStack and S3 credentials), docker-compose-postgres.yml lines 15 and 28 (Postgres password and connection string), docker-compose-francis.yml lines 32 and 37 (ENCRYPTION_KEY, FRANCIS_HOST_PSK; francis-config.yaml, whose hostPSK must match, was not opened) and kubernetes/values.yaml lines 14 and 15 (ENCRYPTION_KEY, DB_CONNECTION_STRING) hold literal values | Test-only values of the e2e stacks; the values were not read | secret_in_source |
| github.com/pocket-id/pocket-id/backend | backend/internal/e2etest/service.go holds literal fixture tokens and a session secret (lines 79, 80, 83, 85), literal client secrets of the seeded OIDC clients (lines 226, 239, 252, 272, 288, 302, 311), the seed the external IdP signing key is derived from (line 106) and the stored Key of the two seeded API keys (lines 537, 547: 64 hex characters, the SHA-256 form apikey/service.go:72 stores, so hashes rather than usable keys) | Fixtures compiled only into the e2etest build; the values were not read | secret_in_source |
| pocketid-email-templates | no debug configuration for the email preview server | No launch configuration or inspect flag for packages/email-templates | no_debug |
| pocket-id | the port of the chart e2e install started by ./up.sh $E2E_SHARDS | It depends on the shard: up.sh gives stack N the port 1510+N (packages/tests/setup/kubernetes/up.sh:42) and 1511 when run without an argument (up.sh:34), matching APP_PORT of the Playwright step (ci.yml:613) | port_not_declared |
| pocket-id-tests | packages/tests/setup/seed-lldap.sh (run by the ENTRYPOINT of packages/tests/setup/Dockerfile:9 to seed the test LLDAP), packages/tests/setup/kubernetes/services.yaml (the services up.sh deploys into the kind cluster) and packages/tests/setup/francis-config.yaml were not read | They are seed and configuration files whose masked listing shows credential lines; the users, groups and services they create are not listed here | not_established |
|  | docker buildx build --push of the development image (scripts/development/deploy-development-image.sh:3), the SBOM script scripts/development/generate-binary-sbom.sh, the vp staged pre-commit hook (.vite-hooks/pre-commit:1) and the GoReleaser before hooks (.goreleaser.yaml:10-13) | Publishing, SBOM generation and staged-file checks are none of the five kinds; the GoReleaser hooks repeat the install and frontend build already listed and run inside the release command | other_kind |
