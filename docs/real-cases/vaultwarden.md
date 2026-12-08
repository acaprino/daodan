# Vaultwarden (`vaultwarden`)

Written by `python tests/references/case_pages.py` from the references in `examples/vaultwarden/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/dani-garcia/vaultwarden |
| commit | 2b31cea14776d398dffe37056c27d22393a31eb9 |
| licence | AGPL-3.0-only |
| why | Rust Rocket server implementing the Bitwarden client API (about 317 routes mounted from a handful of files), Diesel over SQLite/MySQL/PostgreSQL chosen by Cargo features, one big configuration macro, an admin panel, scheduled jobs, and a Web Vault that is a downloaded external build. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 92 |
| flows | 26 |
| flow steps | 192 |
| modules | 3 |
| entry points | 364 |
| routes joined to callers | 56 |
| external calls | 21 |
| stores | 38 |
| declared commands | 28 |
| proposed commands | 1 |
| environment variables | 257 |
| of which secret | 26 |
| logins | 7 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | where | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Vaultwarden | altro |  |  |  | Self-hosted server that implements the Bitwarden client API in Rust with Rocket, keeps vaults in SQLite, MySQL or PostgreSQL through Diesel, serves an admin panel and, when its files are present, the downloaded Bitwarden Web Vault build. | . | `[{"at": "src/main.rs:584", "has": "api::core_routes()"}, {"at": "Cargo.toml:4", "has": "AGPL-3.0-only"}]` |  |  |  |  |  |
| Vaultwarden server | servizio o API |  | Vaultwarden |  | Rocket application configured from the ROCKET_* figment that mounts its route sets under /, /api, /admin, /events, /identity, /icons and /notifications below the path of DOMAIN, with rate limits, an outbound HTTP client and file storage on the filesystem or S3. | src/main.rs, src/api/mod.rs, src/error.rs, src/util.rs, src/http_client.rs, src/ratelimit.rs, src/crypto.rs, src/storage.rs, macros, Cargo.toml, Cargo.lock, build.rs | `[{"at": "src/main.rs:556", "has": "rocket::Config::figment()"}, {"at": "src/main.rs:584", "has": "\"/api\""}]` |  |  |  |  |  |
| Configuration | altro |  | Vaultwarden server |  | Settings declared in one make_config! macro: each is read from the environment variable of its upper-case name (or NAME_FILE), from the .env file named by ENV_FILE, and from config.json in the data folder, which the admin panel writes and which wins over the environment. | src/config.rs | `[{"at": "src/config.rs:227", "has": "get_env(\"ENV_FILE\")"}, {"at": "src/config.rs:276", "has": "operator.read(&CONFIG_FILENAME)"}]` |  |  |  |  |  |
| Identity endpoint | autenticazione |  | Vaultwarden server |  | /identity routes: the token endpoint with password, refresh_token, client_credentials (API key), webauthn and SSO authorization_code grants, prelogin, account registration and the OpenID Connect redirects. | src/api/identity.rs | `[{"at": "src/api/identity.rs:66", "has": "match data.grant_type"}, {"at": "src/api/identity.rs:60", "has": "/connect/token"}]` |  |  |  |  |  |
| Token and key handling | autenticazione |  | Vaultwarden server |  | Signs and checks the JWTs of logins, invitations, file downloads and the admin session with an RSA key that is read, or created and written, at startup; request guards for users, organization roles and the admin token. | src/auth.rs, src/auth/send.rs | `[{"at": "src/auth.rs:84", "has": "operator.read(&rsa_key_filename)"}, {"at": "src/auth.rs:96", "has": "operator.write(&rsa_key_filename"}]` |  |  |  |  |  |
| Two-step login | autenticazione |  | Vaultwarden server |  | /api/two-factor routes that enable an authenticator app (TOTP), email codes, WebAuthn keys, YubiKey OTP and Duo, recovery codes and protected-action codes, used again when a sign-in needs a second factor. | src/api/core/two_factor, src/auth/two_factor.rs | `[{"at": "src/api/core/two_factor/authenticator.rs:150", "has": "twofactor.save(conn)"}, {"at": "src/api/core/two_factor/email.rs:148", "has": "mail::send_token("}]` |  |  |  |  |  |
| Passkey sign-in API | autenticazione |  | Vaultwarden server |  | /api/webauthn routes that register, update and delete passkeys usable for passwordless sign-in through the webauthn grant. | src/api/core/webauthn_login.rs | `[{"at": "src/api/core/webauthn_login.rs:320", "has": "\"/webauthn\""}]` |  |  |  |  |  |
| Single sign-on | autenticazione |  | Vaultwarden server |  | OpenID Connect client that discovers the provider at SSO_AUTHORITY, builds the authorize URL, exchanges the code, reads the user info and links users to the provider subject. | src/sso.rs, src/sso_client.rs | `[{"at": "src/sso_client.rs:121", "has": "discover_async"}, {"at": "src/sso.rs:282", "has": "client.exchange_code(code"}]` |  |  |  |  |  |
| Accounts API | funzionalità |  | Vaultwarden server |  | /api/accounts, /api/devices, /api/auth-requests and /api/tasks routes: registration, profile, keys and key rotation, password and KDF change, email change, deletion, API keys, devices and login-with-device requests. | src/api/core/accounts.rs | `[{"at": "src/api/core/accounts.rs:515", "has": "pub async fn register"}]` |  |  |  |  |  |
| Vault items API | funzionalità |  | Vaultwarden server |  | /api/sync and /api/ciphers routes: full vault sync, create, update, share, move, delete, restore, archive, import and purge of vault items, and their attachments. | src/api/core/ciphers.rs | `[{"at": "src/api/core/ciphers.rs:132", "has": "Cipher::find_by_user_visible"}, {"at": "src/api/core/ciphers.rs:743", "has": "cipher.save(conn)"}]` |  |  |  |  |  |
| Folders API | funzionalità |  | Vaultwarden server |  | /api/folders routes that list, create, rename and delete a user's folders. | src/api/core/folders.rs | `[{"at": "src/api/core/folders.rs:53", "has": "folder.save(&conn)"}]` |  |  |  |  |  |
| Organizations API | funzionalità |  | Vaultwarden server |  | /api/organizations routes and related ones: organizations, collections, members and invitations, groups, policies, organization import, account recovery and organization API keys. | src/api/core/organizations.rs | `[{"at": "src/api/core/organizations.rs:232", "has": "org.save(&conn)"}, {"at": "src/api/core/organizations.rs:1181", "has": "/users/invite"}]` |  |  |  |  |  |
| Directory import API | funzionalità |  | Vaultwarden server |  | POST /api/public/organization/import, authenticated with an organization API key, that adds, invites and removes members and groups from a directory export. | src/api/core/public.rs | `[{"at": "src/api/core/public.rs:53", "has": "/public/organization/import"}]` |  |  |  |  |  |
| Emergency access API | funzionalità |  | Vaultwarden server |  | /api/emergency-access routes: invite a trusted contact, confirm, request access, approve or reject, then view the grantor's vault or take over the account. | src/api/core/emergency_access.rs | `[{"at": "src/api/core/emergency_access.rs:271", "has": "new_emergency_access.save(&conn)"}]` |  |  |  |  |  |
| Send API | funzionalità |  | Vaultwarden server |  | /api/sends routes that create text or file Sends and let anyone with the link access them, with expiry, access count and optional password. | src/api/core/sends.rs | `[{"at": "src/api/core/sends.rs:220", "has": "send.save(&conn)"}, {"at": "src/api/core/sends.rs:394", "has": "/sends/access"}]` |  |  |  |  |  |
| Event log API | funzionalità |  | Vaultwarden server |  | Organization, item, Send and member event queries under /api, POST /events/collect for events sent by clients, and the log_event function the other APIs call. | src/api/core/events.rs | `[{"at": "src/api/core/events.rs:393", "has": "event.save(conn)"}, {"at": "src/api/core/events.rs:206", "has": "/collect"}]` |  |  |  |  |  |
| Settings and server info API | funzionalità |  | Vaultwarden server |  | Equivalent domains settings, the Have I Been Pwned breach lookup, and /api/alive, /api/now, /api/version and /api/config. | src/api/core/mod.rs, src/static/global_domains.json | `[{"at": "src/api/core/mod.rs:160", "has": "hibp-api-key"}]` |  |  |  |  |  |
| Notifications hub | servizio o API |  | Vaultwarden server |  | WebSocket hubs /notifications/hub for signed-in clients and /notifications/anonymous-hub for login-with-device requests; sends sync messages to connected clients and passes them to the push relay client. | src/api/notifications.rs | `[{"at": "src/api/notifications.rs:153", "has": "Arc::clone(&WS_USERS)"}, {"at": "src/api/notifications.rs:509", "has": "CONFIG.enable_websocket()"}]` |  |  |  |  |  |
| Push relay client | servizio o API |  | Vaultwarden server |  | When PUSH_ENABLED, gets a token from the Bitwarden identity service and registers devices and sends notifications through the Bitwarden push relay, for mobile clients. | src/api/push.rs | `[{"at": "src/api/push.rs:293", "has": "/push/send"}, {"at": "src/api/push.rs:62", "has": "/connect/token"}]` |  |  |  |  |  |
| Icon service | servizio o API |  | Vaultwarden server |  | /icons/<host>/icon.png: with ICON_SERVICE internal it fetches the site's favicon and caches it; otherwise it redirects to the configured external icon service. | src/api/icons.rs | `[{"at": "src/api/icons.rs:546", "has": "operator.write(path, icon)"}, {"at": "src/api/icons.rs:98", "has": "_icon_service_url()"}]` |  |  |  |  |  |
| Web routes | servizio o API |  | Vaultwarden server |  | Serves the Web Vault files from WEB_VAULT_FOLDER when WEB_VAULT_ENABLED, attachment downloads checked by a token, /alive and the bundled static files under /vw_static. | src/api/web.rs, src/static/images, src/static/templates/404.hbs, src/static/templates/scss, src/static/scripts/404.css | `[{"at": "src/api/web.rs:225", "has": "CONFIG.web_vault_folder()"}, {"at": "src/api/web.rs:228", "has": "/attachments/<cipher_id>/<file_id>"}]` |  |  |  |  |  |
| Admin API | servizio o API |  | Vaultwarden server |  | /admin routes behind ADMIN_TOKEN: login, user and organization management, saving the configuration, SQLite backup and diagnostics; when no token is set the panel answers that it is disabled. | src/api/admin.rs | `[{"at": "src/api/admin.rs:209", "has": "encode_jwt(&claims)"}, {"at": "src/api/admin.rs:103", "has": "The admin panel is disabled"}]` |  |  |  |  |  |
| Mail sender | servizio o API |  | Vaultwarden server |  | Renders the Handlebars email templates and sends them with lettre through SMTP or a sendmail command. | src/mail.rs, src/static/templates/email | `[{"at": "src/mail.rs:702", "has": "smtp_transport().send(email)"}, {"at": "src/mail.rs:686", "has": "sendmail_transport().send(email)"}]` |  |  |  |  |  |
| Command line | funzionalità |  | Vaultwarden server |  | `vaultwarden hash [--preset]` prompts for a password and prints the Argon2id string for ADMIN_TOKEN; `vaultwarden backup` copies the SQLite database; SIGUSR1 triggers the same backup. | src/main.rs::parse_args | `[{"at": "src/main.rs:160", "has": "rpassword::prompt_password"}, {"at": "src/main.rs:188", "has": "db::backup_sqlite()"}]` |  |  |  |  |  |
| Test seeder | servizio o API |  | Vaultwarden server |  | /test/seeder routes compiled only with the unsafe_test_mode feature, which create and delete test accounts and data for the SDK live tests. | src/api/test_seeder.rs | `[{"at": "src/main.rs:577", "has": "/test/seeder"}, {"at": "src/api/test_seeder.rs:107", "has": "/seed"}]` |  |  |  |  |  |
| Job scheduler | lavoro a orario |  | Vaultwarden server |  | Thread that ticks every JOB_POLL_INTERVAL_MS and runs each job whose cron schedule is set and due. | src/main.rs::schedule_jobs | `[{"at": "src/main.rs:91", "has": "schedule_jobs(pool.clone())"}]` |  |  |  |  |  |
| Send purge job | lavoro a orario |  | Vaultwarden server |  | Deletes Sends past their deletion date and logs each deletion (SEND_PURGE_SCHEDULE). | src/api/core/sends.rs::purge_sends | `[{"at": "src/api/core/sends.rs:63", "has": "Send::find_by_past_deletion_date"}]` |  |  |  |  |  |
| Trash purge job | lavoro a orario |  | Vaultwarden server |  | Permanently deletes vault items left in the trash longer than TRASH_AUTO_DELETE_DAYS (TRASH_PURGE_SCHEDULE). | src/api/core/ciphers.rs::purge_trashed_ciphers | `[{"at": "src/api/core/ciphers.rs:115", "has": "Cipher::purge_trash"}]` |  |  |  |  |  |
| Incomplete two-step login notice job | lavoro a orario |  | Vaultwarden server |  | Emails users whose sign-in stopped at the second factor for longer than INCOMPLETE_2FA_TIME_LIMIT minutes (INCOMPLETE_2FA_SCHEDULE). | src/api/core/two_factor/mod.rs::send_incomplete_2fa_notifications | `[{"at": "src/api/core/two_factor/mod.rs:236", "has": "TwoFactorIncomplete::find_logins_before"}]` |  |  |  |  |  |
| Emergency request timeout job | lavoro a orario |  | Vaultwarden server |  | Grants emergency access requests whose wait time has passed and emails both parties (EMERGENCY_REQUEST_TIMEOUT_SCHEDULE). | src/api/core/emergency_access.rs::emergency_request_timeout_job | `[{"at": "src/api/core/emergency_access.rs:819", "has": "find_all_recoveries_initiated"}]` |  |  |  |  |  |
| Emergency reminder job | lavoro a orario |  | Vaultwarden server |  | Reminds grantors by email of pending emergency access requests (EMERGENCY_NOTIFICATION_REMINDER_SCHEDULE). | src/api/core/emergency_access.rs::emergency_notification_reminder_job | `[{"at": "src/api/core/emergency_access.rs:893", "has": "find_all_recoveries_initiated"}]` |  |  |  |  |  |
| Auth request purge job | lavoro a orario |  | Vaultwarden server |  | Deletes expired login-with-device requests (AUTH_REQUEST_PURGE_SCHEDULE). | src/api/core/accounts.rs::purge_auth_requests | `[{"at": "src/api/core/accounts.rs:2655", "has": "purge_expired_auth_requests"}]` |  |  |  |  |  |
| Duo context purge job | lavoro a orario |  | Vaultwarden server |  | Deletes expired Duo Universal Prompt contexts when Duo is enabled (DUO_CONTEXT_PURGE_SCHEDULE). | src/api/core/two_factor/duo_oidc.rs::purge_duo_contexts | `[{"at": "src/api/core/two_factor/duo_oidc.rs:341", "has": "purge_duo_contexts"}]` |  |  |  |  |  |
| Event cleanup job | lavoro a orario |  | Vaultwarden server |  | Deletes organization events older than EVENTS_DAYS_RETAIN when events are enabled (EVENT_CLEANUP_SCHEDULE). | src/api/core/events.rs::event_cleanup_job | `[{"at": "src/api/core/events.rs:446", "has": "Event::clean_events"}]` |  |  |  |  |  |
| Incomplete SSO purge job | lavoro a orario |  | Vaultwarden server |  | Deletes SSO sign-in states that were never completed (PURGE_INCOMPLETE_SSO_AUTH). | src/db/models/sso_auth.rs::delete_expired | `[{"at": "src/db/models/sso_auth.rs:142", "has": "delete_expired"}]` |  |  |  |  |  |
| Admin panel | applicazione |  | Vaultwarden | Browser | Server-rendered Handlebars pages under /admin with vendored Bootstrap, DataTables and Jdenticon; its scripts call the /admin API with fetch. | src/static/templates/admin/base.hbs, src/static/scripts/admin.js, src/static/scripts/admin.css, src/static/scripts/bootstrap.bundle.js, src/static/scripts/bootstrap.css, src/static/scripts/datatables.js, src/static/scripts/datatables.css, src/static/scripts/jdenticon-3.3.0.js | `[{"at": "src/static/templates/admin/base.hbs:8", "has": "Vaultwarden Admin Panel"}]` |  |  |  |  |  |
| Admin login screen | schermata |  | Admin panel |  | Form that posts the admin token to /admin. | src/static/templates/admin/login.hbs | `[{"at": "src/static/templates/admin/login.hbs:15", "has": "{{urlpath}}/admin"}]` |  |  |  |  |  |
| Admin settings screen | schermata |  | Admin panel |  | Editable view of every configuration group with save, reset, SMTP test and database backup buttons. | src/static/templates/admin/settings.hbs, src/static/scripts/admin_settings.js | `[{"at": "src/static/scripts/admin_settings.js:47", "has": "/admin/config"}]` |  |  |  |  |  |
| Admin users screen | schermata |  | Admin panel |  | Table of users with invite, delete, deauthorize, disable, enable, remove two-step login and organization role actions. | src/static/templates/admin/users.hbs, src/static/scripts/admin_users.js | `[{"at": "src/static/scripts/admin_users.js:16", "has": "/admin/users/${id}/delete"}]` |  |  |  |  |  |
| Admin organizations screen | schermata |  | Admin panel |  | Table of organizations with a delete action. | src/static/templates/admin/organizations.hbs, src/static/scripts/admin_organizations.js | `[{"at": "src/static/scripts/admin_organizations.js:21", "has": "/admin/organizations/${org_uuid}/delete"}]` |  |  |  |  |  |
| Admin diagnostics screen | schermata |  | Admin panel |  | Versions, latest releases, database, DNS, time and WebSocket checks, with a copy of the support information. | src/static/templates/admin/diagnostics.hbs, src/static/scripts/admin_diagnostics.js | `[{"at": "src/static/scripts/admin_diagnostics.js:395", "has": "/notifications/anonymous-hub"}]` |  |  |  |  |  |
| Web Vault | applicazione | unseen |  | Browser | Bitwarden's web client, built elsewhere and downloaded, that the browser runs and that calls the /identity, /api and /notifications routes. |  | `[{"at": "docker/Dockerfile.debian:198", "has": "COPY --from=vault /web-vault ./web-vault"}, {"at": "src/main.rs:530", "has": "join(\"index.html\")"}]` | Not in this repository: the container copies it from the docker.io/vaultwarden/web-vault image (docker/Dockerfile.debian:30, :198); the server serves it from WEB_VAULT_FOLDER (src/config.rs:575, src/api/web.rs:225). |  |  |  |  |
| Database | database |  | Vaultwarden | SQLite, MySQL or MariaDB, Postgres | Diesel schema migrated at startup in SQLite, MySQL/MariaDB or PostgreSQL, chosen by the DATABASE_URL scheme among the backends compiled in by Cargo features. | migrations, diesel.toml, src/db/mod.rs, src/db/schema.rs, src/db/models, src/db/query_logger.rs | `[{"at": "src/main.rs:90", "has": "create_db_pool()"}, {"at": "src/db/schema.rs:190", "has": "users (uuid)"}]` |  |  |  |  |  |
| Users | entità |  | Database |  | Accounts with email, master password hash and KDF settings, encrypted keys, security stamp and API key. | store:database/users, store:database/user_signature_key_pairs | `[{"at": "src/db/schema.rs:190", "has": "users (uuid)"}]` |  |  |  |  |  |
| Devices | entità |  | Database |  | Client devices of each user with refresh token and push registration. | store:database/devices | `[{"at": "src/db/schema.rs:47", "has": "devices (uuid, user_uuid)"}]` |  |  |  |  |  |
| Vault items | entità |  | Database |  | Encrypted logins, notes, cards and identities with their collections, folders, favorites and archive marks. | store:database/ciphers, store:database/ciphers_collections, store:database/favorites, store:database/folders_ciphers, store:database/archives | `[{"at": "src/db/schema.rs:12", "has": "ciphers (uuid)"}]` |  |  |  |  |  |
| Attachment records | entità |  | Database |  | Name, size and key of each file attached to a vault item. | store:database/attachments | `[{"at": "src/db/schema.rs:2", "has": "attachments (id)"}]` |  |  |  |  |  |
| Folders | entità |  | Database |  | Encrypted folder names of a user. | store:database/folders | `[{"at": "src/db/schema.rs:91", "has": "folders (uuid)"}]` |  |  |  |  |  |
| Collections | entità |  | Database |  | Organization collections and the access of members and groups to them. | store:database/collections, store:database/users_collections, store:database/collections_groups | `[{"at": "src/db/schema.rs:38", "has": "collections (uuid)"}]` |  |  |  |  |  |
| Organization records | entità |  | Database |  | Organizations with their keys and organization API keys. | store:database/organizations, store:database/organization_api_key | `[{"at": "src/db/schema.rs:125", "has": "organizations (uuid)"}]` |  |  |  |  |  |
| Memberships | entità |  | Database |  | Membership of a user in an organization with role, status and keys. | store:database/users_organizations | `[{"at": "src/db/schema.rs:253", "has": "users_organizations (uuid)"}]` |  |  |  |  |  |
| Groups | entità |  | Database |  | Organization groups and their members. | store:database/groups, store:database/groups_users | `[{"at": "src/db/schema.rs:328", "has": "groups (uuid)"}]` |  |  |  |  |  |
| Policies | entità |  | Database |  | Organization policies such as two-step login, master password and single organization. | store:database/org_policies | `[{"at": "src/db/schema.rs:114", "has": "org_policies (uuid)"}]` |  |  |  |  |  |
| Invitations | entità |  | Database |  | Emails invited to register when signups are closed. | store:database/invitations | `[{"at": "src/db/schema.rs:108", "has": "invitations (email)"}]` |  |  |  |  |  |
| Send records | entità |  | Database |  | Text or file Sends with expiry, deletion date, access count and password hash. | store:database/sends | `[{"at": "src/db/schema.rs:135", "has": "sends (uuid)"}]` |  |  |  |  |  |
| Two-factor records | entità |  | Database |  | Second-factor settings of each user, sign-ins waiting for a second factor and Duo prompt contexts. | store:database/twofactor, store:database/twofactor_incomplete, store:database/twofactor_duo_ctx | `[{"at": "src/db/schema.rs:159", "has": "twofactor (uuid)"}]` |  |  |  |  |  |
| Emergency access records | entità |  | Database |  | Grantor and grantee pairs with access type, wait time and request status. | store:database/emergency_access | `[{"at": "src/db/schema.rs:311", "has": "emergency_access (uuid)"}]` |  |  |  |  |  |
| Event records | entità |  | Database |  | Organization and user events with device, IP and date. | store:database/event | `[{"at": "src/db/schema.rs:62", "has": "event (uuid)"}]` |  |  |  |  |  |
| Auth requests | entità |  | Database |  | Login-with-device requests and their approvals. | store:database/auth_requests | `[{"at": "src/db/schema.rs:357", "has": "auth_requests"}]` |  |  |  |  |  |
| SSO records | entità |  | Database |  | Pending SSO sign-in states and the link between a user and the provider subject. | store:database/sso_auth, store:database/sso_users | `[{"at": "src/db/schema.rs:289", "has": "sso_auth (state)"}]` |  |  |  |  |  |
| Passkey credentials | entità |  | Database |  | Passkeys registered for passwordless sign-in. | store:database/webauthn_credentials | `[{"at": "src/db/schema.rs:385", "has": "webauthn_credentials (uuid)"}]` |  |  |  |  |  |
| Data folder | filesystem |  | Vaultwarden |  | DATA_FOLDER (default data, may be an s3:// URI) that holds the SQLite file, config.json, the RSA key and, by default, the attachments, sends, icon cache and tmp folders. | store:files/data_folder | `[{"at": "src/config.rs:559", "has": "data_folder"}]` |  |  |  |  |  |
| Attachment files | filesystem |  | Data folder |  | Encrypted attachment files under ATTACHMENTS_FOLDER, one folder per vault item. | store:files/attachments | `[{"at": "src/config.rs:565", "has": "attachments_folder"}]` |  |  |  |  |  |
| Send files | filesystem |  | Data folder |  | Encrypted files of file Sends under SENDS_FOLDER. | store:files/sends | `[{"at": "src/config.rs:567", "has": "sends_folder"}]` |  |  |  |  |  |
| Icon cache | filesystem |  | Data folder |  | Downloaded favicons and miss markers under ICON_CACHE_FOLDER, kept for ICON_CACHE_TTL. | store:files/icon_cache | `[{"at": "src/config.rs:563", "has": "icon_cache_folder"}]` |  |  |  |  |  |
| RSA key file | filesystem |  | Data folder |  | Private key (rsa_key.pem) that signs every JWT; created on first start. | store:files/rsa_key | `[{"at": "src/config.rs:573", "has": "rsa_key_filename"}]` |  |  |  |  |  |
| Configuration file | filesystem |  | Data folder |  | config.json written by the admin panel; its values override the environment. | store:files/config.json | `[{"at": "src/config.rs:1681", "has": "operator.write(&CONFIG_FILENAME, config_str)"}]` |  |  |  |  |  |
| Web Vault folder | filesystem |  | Vaultwarden |  | WEB_VAULT_FOLDER (default web-vault/) holding the downloaded Web Vault build; startup stops if index.html is missing while WEB_VAULT_ENABLED. | store:files/web_vault | `[{"at": "src/config.rs:575", "has": "web_vault_folder"}, {"at": "src/main.rs:530", "has": "index.html"}]` |  |  |  |  |  |
| Container image | altro |  | Vaultwarden |  | Debian or Alpine image built from templates with buildx bake: compiles the server, copies the Web Vault image's files and starts /vaultwarden through start.sh. | docker, Dockerfile | `[{"at": "docker/Dockerfile.debian:203", "has": "CMD [\"/start.sh\"]"}, {"at": "docker/start.sh:29", "has": "exec /vaultwarden"}]` |  |  |  |  |  |
| Container health check | lavoro a orario |  | Container image |  | Script run by the container HEALTHCHECK that calls /alive on the configured address and port. | docker/healthcheck.sh | `[{"at": "docker/healthcheck.sh:65", "has": "/alive"}]` |  |  |  |  |  |
| Playwright scenarios | altro |  | Vaultwarden |  | End-to-end tests that drive the Web Vault in Firefox against a server built in Docker Compose with databases, MailDev and Keycloak. | playwright | `[{"at": "playwright/playwright.config.ts:39", "has": "process.env.DOMAIN"}]` |  |  |  |  |  |
| SDK live test runner | altro |  | Vaultwarden |  | Script that builds the server with unsafe_test_mode, starts it on port 8099 and runs the Bitwarden SDK live tests against it, using the test seeder. | tools/sdk-live-tests, .github/workflows/sdk-live-tests.yml | `[{"at": "tools/sdk-live-tests/run.sh:77", "has": "/debug/vaultwarden"}, {"at": "tools/sdk-live-tests/run.sh:106", "has": "BW_LIVE_SEEDER_URL"}]` |  |  |  |  |  |
| User | attore | external |  |  | Person who keeps passwords and other secrets in a vault through a Bitwarden client. |  | `[{"at": "src/api/identity.rs:66", "has": "match data.grant_type"}]` |  |  |  |  |  |
| Administrator | attore | external |  |  | Person who holds ADMIN_TOKEN and uses the admin panel. |  | `[{"at": "src/static/templates/admin/login.hbs:15", "has": "{{urlpath}}/admin"}]` |  |  |  |  |  |
| Send recipient | attore | external |  |  | Anyone with a Send link, signed in or not, who opens its text or downloads its file. |  | `[{"at": "src/api/core/sends.rs:394", "has": "/sends/access"}]` |  |  |  |  |  |
| Bitwarden clients | attore | external |  |  | Bitwarden browser extensions, desktop, mobile, CLI and Directory Connector, plus the Web Vault, which call the server through the Bitwarden API. |  | `[{"at": "src/api/identity.rs:1311", "has": "web, cli, desktop, browser, mobile"}]` |  |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser that runs the Web Vault and the admin panel and keeps the admin session cookie. |  | `[{"at": "src/api/admin.rs:218", "has": "cookies.add(cookie)"}]` |  |  |  |  |  |
| SQLite | database | external |  |  | Database engine used when the sqlite feature is built and DATABASE_URL is a file path. |  | `[{"at": "src/config.rs:561", "has": "database_url"}]` |  | sqlite | provider | embedded database, the default | file named by DATABASE_URL (default data/db.sqlite3), opened through Diesel |
| MySQL or MariaDB | database | external |  |  | MySQL or MariaDB server holding the schema instead of SQLite. |  | `[{"at": "src/db/schema.rs:190", "has": "users (uuid)"}]` |  | mysql | provider | optional relational database server | mysql:// connection from DATABASE_URL, through Diesel, with the mysql feature |
| Postgres | database | external |  |  | PostgreSQL server holding the schema instead of SQLite. |  | `[{"at": "src/db/schema.rs:190", "has": "users (uuid)"}]` |  | postgresql | provider | optional relational database server | postgresql:// connection from DATABASE_URL, through Diesel, with the postgresql feature |
| AWS S3 or compatible object storage | database | external |  |  | Bucket that holds attachments, Send files, icons, the RSA key and config.json instead of the local disk. |  | `[{"at": "src/storage.rs:220", "has": "S3Config::from_uri"}, {"at": "src/storage.rs:62", "has": "s3://"}]` |  | aws.s3 | provider | optional storage of the data folder files | opendal S3 service when a folder setting is an s3:// URI, with the s3 feature |
| Mail server | servizio o API | external |  |  | Server that delivers verification, invitation, two-step login and notice emails. |  | `[{"at": "src/mail.rs:702", "has": "smtp_transport().send(email)"}]` |  |  | provider | outgoing email | SMTP to SMTP_HOST, or a local sendmail command when USE_SENDMAIL |
| Have I Been Pwned | servizio o API | external |  |  | Breach database queried for the breach report of an email address. |  | `[{"at": "src/api/core/mod.rs:160", "has": "hibp-api-key"}]` |  |  | provider | breached account lookup | HTTPS GET with the HIBP_API_KEY header |
| Duo Security | autenticazione | external |  |  | Duo service used as a two-step login method. |  | `[{"at": "src/api/core/two_factor/duo.rs:182", "has": "make_http_request(m, &url)"}, {"at": "src/api/core/two_factor/duo_oidc.rs:262", "has": "make_http_request(reqwest::Method::POST, &token_url)"}]` |  |  | provider | second factor by push or prompt | HTTPS calls to the Duo API host for the legacy flow and the Universal Prompt (OIDC) |
| YubiCloud | autenticazione | external |  |  | Yubico validation service that checks YubiKey one-time passwords. |  | `[{"at": "src/api/core/two_factor/yubikey.rs:49", "has": "self.client.get(url)"}]` |  |  | provider | YubiKey OTP validation | HTTPS GET through yubico_ng with YUBICO_CLIENT_ID, optional YUBICO_SERVER |
| OpenID Connect provider | autenticazione | external |  |  | Identity provider (Keycloak in the tests) that signs users in when SSO_ENABLED. |  | `[{"at": "src/sso_client.rs:121", "has": "discover_async"}]` |  |  | provider | single sign-on identity provider | OIDC discovery, authorization code with PKCE, token and userinfo calls to SSO_AUTHORITY |
| Bitwarden push relay | autenticazione | external |  |  | Bitwarden's relay that forwards sync notifications to mobile apps. |  | `[{"at": "src/api/push.rs:293", "has": "/push/send"}]` |  | bitwarden | provider | mobile push notifications | HTTPS POST to PUSH_RELAY_URI /push/register, /push/delete and /push/send |
| Bitwarden identity service | autenticazione | external |  |  | Bitwarden identity server that issues the token the push relay accepts. |  | `[{"at": "src/api/push.rs:62", "has": "/connect/token"}]` |  | bitwarden | provider | token for the push relay | client credentials POST to PUSH_IDENTITY_URI /connect/token with the installation id and key |
| GitHub API | servizio o API | external |  |  | GitHub repositories of Vaultwarden and of the Web Vault builds, read for the latest versions. |  | `[{"at": "src/api/admin.rs:712", "has": "api.github.com"}]` |  | github | provider | latest release and commit lookup | HTTPS GET from the admin diagnostics page |
| Websites of saved logins | altro | external |  |  | Sites named by vault item URIs, from which the internal icon service downloads favicons. |  | `[{"at": "src/api/icons.rs:397", "has": "CLIENT.get(url)"}]` |  |  | provider | source of favicons | HTTP GET of the site page and of its icon, with blocked hosts and non-global IPs refused |
| External icon service | servizio o API | external |  |  | Third-party favicon service the client is redirected to when ICON_SERVICE is not internal. |  | `[{"at": "src/api/icons.rs:98", "has": "_icon_service_url()"}]` |  |  | provider | favicon provider | HTTP redirect from /icons to the URL template of ICON_SERVICE (bitwarden, duckduckgo, google or a custom URL) |
| Github Actions | servizio o API | external |  |  | Runs the Rust tests, lints, the SDK live tests and the image release. |  | `[{"at": ".github/workflows/sdk-live-tests.yml:164", "has": "tools/sdk-live-tests/run.sh"}]` |  | github.actions | piattaforma di integrazione | continuous integration | workflows in .github/workflows run on push, pull request, schedule and tags |

## 4. Flows

### Password sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Bitwarden clients, Identity endpoint, Users, Two-step login, Two-factor records, Devices, Token and key handling, Mail sender, Push relay client |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Identity endpoint | POST /identity/connect/token with grant_type password |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Devices | device saved with a refresh token |
| shown value | Bitwarden clients | tokens and encrypted keys of the account |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Bitwarden clients | email and master password | attiva | src/api/identity.rs:1320 | username: Option<String> |
| 2 | Bitwarden clients | Identity endpoint | password grant with email, master password hash and device (POST /identity/connect/token) | chiama | src/api/identity.rs:60 | /connect/token |
| 3 | Users | Identity endpoint | account found by email, checked against the password hash | legge | src/api/identity.rs:414 | User::find_by_mail(username, conn) |
| 4 | Identity endpoint | Two-step login | second factor check when the user has one | chiama | src/api/identity.rs:496 | twofactor_auth(&mut user, &data, &mut device, ip, conn) |
| 5 | Identity endpoint | Two-factor records | sign-in waiting for its second factor | scrive | src/api/identity.rs:981 | TwoFactorIncomplete::mark_incomplete |
| 6 | Identity endpoint | Devices | device with a new refresh token | scrive | src/api/identity.rs:724 | device.save(true, conn) |
| 7 | Identity endpoint | Token and key handling | access and refresh token claims for the password grant | chiama | src/api/identity.rs:511 | auth::AuthTokens::new(&device, &user, AuthMethod::Password |
| 8 | Identity endpoint | Mail sender | new device notice | chiama | src/api/identity.rs:675 | mail::send_new_device_logged_in |
| 9 | Identity endpoint | Push relay client | push registration of the device | chiama | src/api/identity.rs:718 | register_push_device(device, conn) |
| 10 | Identity endpoint | Bitwarden clients | access token, refresh token and encrypted keys | trasferisce | src/api/identity.rs:700 | async fn authenticated_response( |

### Account registration

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Bitwarden clients, Identity endpoint, Accounts API, Invitations, Users, Mail sender, Mail server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Identity endpoint | POST /identity/accounts/register/finish |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Users | a new account |
| external message | Mail server | verification and welcome emails |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Bitwarden clients | Identity endpoint | email to verify | chiama | src/api/identity.rs:1221 | /accounts/register/send-verification-email |
| 2 | Identity endpoint | Mail sender | verification link with a signed token | chiama | src/api/identity.rs:1255 | mail::send_register_verify_email |
| 3 | Mail sender | Mail server | verification email | trasferisce | src/mail.rs:702 | smtp_transport().send(email) |
| 4 | Bitwarden clients | Identity endpoint | master password hash, KDF settings and encrypted keys | chiama | src/api/identity.rs:1289 | /accounts/register/finish |
| 5 | Identity endpoint | Accounts API | registration data | chiama | src/api/identity.rs:1292 | register(data, conn) |
| 6 | Invitations | Accounts API | invitation of the email, taken when signups are closed | legge | src/api/core/accounts.rs:630 | Invitation::take(&email, &conn) |
| 7 | Accounts API | Users | new account | scrive | src/api/core/accounts.rs:687 | user.save(&conn) |
| 8 | Accounts API | Mail sender | welcome email | chiama | src/api/core/accounts.rs:670 | mail::send_welcome(&user.email) |

### Single sign-on sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Bitwarden clients, Browser, Identity endpoint, Single sign-on, OpenID Connect provider, SSO records |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Identity endpoint | GET /identity/connect/authorize when SSO_ENABLED |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | SSO records | user linked to the provider subject |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Bitwarden clients | Identity endpoint | authorize request with state and PKCE challenge | chiama | src/api/identity.rs:1499 | /connect/authorize |
| 2 | Identity endpoint | Single sign-on | state and code challenge | chiama | src/api/identity.rs:1520 | sso::authorize_url( |
| 3 | Single sign-on | OpenID Connect provider | discovery of the provider metadata | chiama | src/sso_client.rs:121 | discover_async |
| 4 | Single sign-on | SSO records | pending sign-in state | scrive | src/sso.rs:213 | sso_auth.save(&conn) |
| 5 | Browser | Identity endpoint | authorization code and state from the provider redirect | chiama | src/api/identity.rs:1397 | /connect/oidc-signin |
| 6 | Identity endpoint | Single sign-on | code to exchange | chiama | src/api/identity.rs:224 | sso::exchange_code(code |
| 7 | Single sign-on | OpenID Connect provider | code and verifier for tokens | chiama | src/sso.rs:282 | client.exchange_code(code |
| 8 | OpenID Connect provider | Single sign-on | user info: email, verified flag, name | trasferisce | src/sso.rs:285 | client.user_info( |
| 9 | SSO records | Identity endpoint | user linked to the email | legge | src/api/identity.rs:226 | SsoUser::find_by_mail |
| 10 | Single sign-on | SSO records | link of the user and the provider subject | scrive | src/sso.rs:342 | user_sso.save(conn) |
| 11 | Identity endpoint | Single sign-on | device and user for the session tokens | chiama | src/api/identity.rs:393 | sso::redeem( |

### Two-step login setup

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Bitwarden clients, Two-step login, Two-factor records, Mail sender, YubiCloud, Duo Security |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Two-step login | POST /api/two-factor/authenticator, /send-email, /yubikey or /duo |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Two-factor records | a second factor enabled for the user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Bitwarden clients | Two-step login | authenticator key and a first code | chiama | src/api/core/two_factor/authenticator.rs:51 | /two-factor/authenticator |
| 2 | Two-step login | Two-factor records | authenticator setting | scrive | src/api/core/two_factor/authenticator.rs:150 | twofactor.save(conn) |
| 3 | Bitwarden clients | Two-step login | email address for codes | chiama | src/api/core/two_factor/email.rs:187 | /two-factor/send-email |
| 4 | Two-step login | Two-factor records | email verification challenge | scrive | src/api/core/two_factor/email.rs:208 | twofactor.save(&conn) |
| 5 | Two-step login | Mail sender | code by email | chiama | src/api/core/two_factor/email.rs:210 | mail::send_token( |
| 6 | Bitwarden clients | Two-step login | YubiKey one-time passwords | chiama | src/api/core/two_factor/yubikey.rs:148 | /two-factor/yubikey |
| 7 | Two-step login | YubiCloud | one-time password to validate | chiama | src/api/core/two_factor/yubikey.rs:49 | self.client.get(url) |
| 8 | Bitwarden clients | Two-step login | Duo integration keys and host | chiama | src/api/core/two_factor/duo.rs:107 | /two-factor/duo |
| 9 | Two-step login | Duo Security | request to the Duo API | chiama | src/api/core/two_factor/duo.rs:182 | make_http_request(m, &url) |
| 10 | Two-step login | Two-factor records | Duo setting | scrive | src/api/core/two_factor/duo.rs:125 | twofactor.save(&conn) |

### Vault sync

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Bitwarden clients, Vault items API, Vault items, Collections, Folders, Send records, Policies |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Vault items API | GET /api/sync |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Bitwarden clients | profile, folders, collections, items, policies and Sends |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Bitwarden clients | Vault items API | sync request (GET /api/sync) | chiama | src/api/core/ciphers.rs:127 | /sync |
| 2 | Vault items | Vault items API | items visible to the user | legge | src/api/core/ciphers.rs:132 | Cipher::find_by_user_visible |
| 3 | Collections | Vault items API | collections of the user | legge | src/api/core/ciphers.rs:153 | Collection::find_by_user_uuid |
| 4 | Folders | Vault items API | folders of the user | legge | src/api/core/ciphers.rs:160 | Folder::find_by_user |
| 5 | Send records | Vault items API | Sends of the user | legge | src/api/core/ciphers.rs:163 | Send::find_by_user |
| 6 | Policies | Vault items API | policies of the user's organizations | legge | src/api/core/ciphers.rs:166 | OrgPolicy::find_confirmed_by_user |

### Vault item save

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Bitwarden clients, Vault items API, Vault items, Event log API, Event records, Notifications hub, Push relay client, Bitwarden identity service, Bitwarden push relay |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Vault items API | POST /api/ciphers |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Vault items | item stored |
| external message | Bitwarden push relay | push notification to mobile clients |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Bitwarden clients | Vault items API | encrypted item (POST /api/ciphers) | chiama | src/api/core/ciphers.rs:532 | "/ciphers" |
| 2 | Vault items API | Vault items | item | scrive | src/api/core/ciphers.rs:743 | cipher.save(conn) |
| 3 | Vault items API | Event log API | item event, for organization items | chiama | src/api/core/ciphers.rs:764 | log_event(event_type |
| 4 | Event log API | Event records | event with device, IP and date | scrive | src/api/core/events.rs:393 | event.save(conn) |
| 5 | Vault items API | Notifications hub | sync message for the affected users | chiama | src/api/core/ciphers.rs:767 | nt.send_cipher_update( |
| 6 | Notifications hub | Bitwarden clients | WebSocket sync message | trasferisce | src/api/notifications.rs:387 | sender.send(Message::binary(data.clone())) |
| 7 | Notifications hub | Push relay client | item update for mobile devices | chiama | src/api/notifications.rs:516 | push_cipher_update(ut, cipher, device, conn) |
| 8 | Push relay client | Bitwarden identity service | installation id and key for a token | chiama | src/api/push.rs:62 | /connect/token |
| 9 | Push relay client | Bitwarden push relay | notification for the user's devices | chiama | src/api/push.rs:293 | /push/send |

### Attachment upload and download

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Bitwarden clients, Vault items API, Attachment records, Attachment files, AWS S3 or compatible object storage, Web routes, Token and key handling |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Vault items API | POST /api/ciphers/<cipher_id>/attachment/v2 |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Attachment files | encrypted file stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Bitwarden clients | Vault items API | attachment name, key and size | chiama | src/api/core/ciphers.rs:1742 | /attachment/v2 |
| 2 | Vault items API | Attachment records | attachment record | scrive | src/api/core/ciphers.rs:1778 | attachment.save(&conn) |
| 3 | Vault items API | Attachment files | encrypted file | scrive | src/api/core/ciphers.rs:1893 | save_temp_file(&PathType::Attachments |
| 4 | Attachment files | AWS S3 or compatible object storage | the same files when ATTACHMENTS_FOLDER is an s3:// URI | trasferisce | src/storage.rs:62 | s3:// |
| 5 | Attachment files | Vault items API | location for the download URL | legge | src/db/models/attachment.rs:58 | opendal_operator_for_path_type(&PathType::Attachments) |
| 6 | Bitwarden clients | Web routes | download with a signed token | chiama | src/api/web.rs:228 | /attachments/<cipher_id>/<file_id> |
| 7 | Web routes | Token and key handling | download token to check | chiama | src/api/web.rs:230 | decode_file_download(&token) |
| 8 | Attachment files | Web routes | file bytes | legge | src/api/web.rs:237 | CONFIG.attachments_folder() |

### Folder creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Bitwarden clients, Folders API, Folders, Notifications hub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Folders API | POST /api/folders |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Folders | a new folder |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Bitwarden clients | Folders API | encrypted folder name (POST /api/folders) | chiama | src/api/core/folders.rs:47 | "/folders" |
| 2 | Folders API | Folders | folder | scrive | src/api/core/folders.rs:53 | folder.save(&conn) |
| 3 | Folders API | Notifications hub | folder sync message | chiama | src/api/core/folders.rs:54 | nt.send_folder_update( |

### Organization creation and member invitation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Bitwarden clients, Organizations API, Organization records, Memberships, Collections, Invitations, Users, Mail sender, Token and key handling, Event log API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Organizations API | POST /api/organizations and POST /api/organizations/<org_id>/users/invite |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Memberships | members invited, accepted and confirmed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Bitwarden clients | Organizations API | name, billing email and organization keys | chiama | src/api/core/organizations.rs:205 | "/organizations" |
| 2 | Organizations API | Organization records | organization | scrive | src/api/core/organizations.rs:232 | org.save(&conn) |
| 3 | Organizations API | Memberships | owner membership | scrive | src/api/core/organizations.rs:233 | member.save(&conn) |
| 4 | Organizations API | Collections | first collection | scrive | src/api/core/organizations.rs:234 | collection.save(&conn) |
| 5 | Bitwarden clients | Organizations API | emails, role and collections to invite | chiama | src/api/core/organizations.rs:1181 | /users/invite |
| 6 | Organizations API | Invitations | invitation of an unknown email | scrive | src/api/core/organizations.rs:1240 | Invitation::new(email).save(&conn) |
| 7 | Organizations API | Users | placeholder user for the invited email | scrive | src/api/core/organizations.rs:1244 | new_user.save(&conn) |
| 8 | Organizations API | Memberships | invited membership | scrive | src/api/core/organizations.rs:1273 | new_member.save(&conn) |
| 9 | Organizations API | Mail sender | invitation with a signed token | chiama | src/api/core/organizations.rs:1282 | mail::send_invite( |
| 10 | Organizations API | Event log API | member invited event | chiama | src/api/core/organizations.rs:1302 | log_event( |
| 11 | Bitwarden clients | Organizations API | invitation token | chiama | src/api/core/organizations.rs:1446 | /accept |
| 12 | Organizations API | Token and key handling | invitation token to check | chiama | src/api/core/organizations.rs:1456 | decode_invite(&data.token) |
| 13 | Organizations API | Memberships | confirmed membership with the organization key | scrive | src/api/core/organizations.rs:1632 | member_to_confirm.save(conn) |
| 14 | Organizations API | Mail sender | confirmation email | chiama | src/api/core/organizations.rs:1629 | mail::send_invite_confirmed( |

### Directory import

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, dati |
| nodes | Bitwarden clients, Directory import API, Users, Invitations, Memberships, Groups |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Directory import API | POST /api/public/organization/import with an organization API key token |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Memberships | organization members follow the directory |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Bitwarden clients | Directory import API | members and groups exported from a directory | chiama | src/api/core/public.rs:53 | /public/organization/import |
| 2 | Directory import API | Users | user for a new email | scrive | src/api/core/public.rs:94 | new_user.save(&conn) |
| 3 | Directory import API | Invitations | invitation when mail is off | scrive | src/api/core/public.rs:97 | Invitation::new(&new_user.email) |
| 4 | Directory import API | Memberships | membership with the external id | scrive | src/api/core/public.rs:120 | new_member.save(&conn) |
| 5 | Groups | Directory import API | group with the same external id | legge | src/api/core/public.rs:141 | Group::find_by_external_id_and_org |
| 6 | Directory import API | Groups | group | scrive | src/api/core/public.rs:145 | group.save(&conn) |

### Emergency access request

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Bitwarden clients, Emergency access API, Emergency access records, Invitations, Users, Mail sender, Vault items |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Emergency access API | POST /api/emergency-access/invite |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Emergency access records | access invited, requested, granted or taken over |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Bitwarden clients | Emergency access API | trusted contact email, access type and wait days | chiama | src/api/core/emergency_access.rs:209 | /emergency-access/invite |
| 2 | Emergency access API | Invitations | invitation of an unknown email | scrive | src/api/core/emergency_access.rs:244 | invitation.save(&conn) |
| 3 | Emergency access API | Users | placeholder user for the contact | scrive | src/api/core/emergency_access.rs:248 | user.save(&conn) |
| 4 | Emergency access API | Emergency access records | grantor and grantee pair | scrive | src/api/core/emergency_access.rs:271 | new_emergency_access.save(&conn) |
| 5 | Emergency access API | Mail sender | invitation to the contact | chiama | src/api/core/emergency_access.rs:274 | mail::send_emergency_access_invite( |
| 6 | Bitwarden clients | Emergency access API | access request by the grantee | chiama | src/api/core/emergency_access.rs:454 | /initiate |
| 7 | Emergency access API | Emergency access records | recovery initiated | scrive | src/api/core/emergency_access.rs:491 | emergency_access.save(&conn) |
| 8 | Emergency access API | Mail sender | request notice to the grantor | chiama | src/api/core/emergency_access.rs:494 | mail::send_emergency_access_recovery_initiated( |
| 9 | Vault items | Emergency access API | grantor's items for view access | legge | src/api/core/emergency_access.rs:597 | Cipher::find_owned_by_user |
| 10 | Emergency access API | Users | new master password of the grantor after takeover | scrive | src/api/core/emergency_access.rs:748 | grantor_user.save(&conn) |

### Emergency access timeout

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | operativo |
| nodes | Job scheduler, Emergency request timeout job, Emergency reminder job, Emergency access records, Mail sender |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Job scheduler | EMERGENCY_REQUEST_TIMEOUT_SCHEDULE and EMERGENCY_NOTIFICATION_REMINDER_SCHEDULE |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Emergency access records | requests granted when the wait time passes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Job scheduler | Emergency request timeout job | due schedule | attiva | src/main.rs:702 | emergency_request_timeout_schedule() |
| 2 | Emergency access records | Emergency request timeout job | requests in progress | legge | src/api/core/emergency_access.rs:819 | find_all_recoveries_initiated |
| 3 | Emergency request timeout job | Emergency access records | request granted after the wait time | scrive | src/api/core/emergency_access.rs:858 | update_access_status_and_save( |
| 4 | Emergency request timeout job | Mail sender | timed-out and approved notices | chiama | src/api/core/emergency_access.rs:864 | send_emergency_access_recovery_timed_out( |
| 5 | Job scheduler | Emergency reminder job | due schedule | attiva | src/main.rs:710 | emergency_notification_reminder_schedule() |
| 6 | Emergency access records | Emergency reminder job | requests in progress | legge | src/api/core/emergency_access.rs:893 | find_all_recoveries_initiated |
| 7 | Emergency reminder job | Mail sender | reminder to the grantor | chiama | src/api/core/emergency_access.rs:958 | send_emergency_access_recovery_reminder( |

### Send sharing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Bitwarden clients, Send API, Send records, Send files, Notifications hub, Send recipient, Event log API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Send API | POST /api/sends |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Send records | a Send with its access count |
| shown value | Send recipient | the Send text or file |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Bitwarden clients | Send API | encrypted Send with expiry and options | chiama | src/api/core/sends.rs:210 | "/sends" |
| 2 | Send API | Send records | Send | scrive | src/api/core/sends.rs:220 | send.save(&conn) |
| 3 | Send API | Notifications hub | Send sync message | chiama | src/api/core/sends.rs:221 | nt.send_send_update( |
| 4 | Bitwarden clients | Send API | encrypted file content | chiama | src/api/core/sends.rs:312 | /file/<file_id> |
| 5 | Send API | Send files | encrypted file | scrive | src/api/core/sends.rs:380 | save_temp_file(&PathType::Sends |
| 6 | Send recipient | Send API | access id and optional password | chiama | src/api/core/sends.rs:394 | /sends/access |
| 7 | Send API | Event log API | Send accessed event | chiama | src/api/core/sends.rs:407 | log_send_event(EventType::SendAccessedText |
| 8 | Send files | Send API | location for the download URL | legge | src/api/core/sends.rs:486 | opendal_operator_for_path_type(&PathType::Sends) |
| 9 | Send recipient | Send API | file download with a token | chiama | src/api/core/sends.rs:498 | /sends/<send_id>/<file_id> |

### Website icon fetch

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Bitwarden clients, Icon service, Icon cache, Websites of saved logins, External icon service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Icon service | GET /icons/<host>/icon.png |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Bitwarden clients | site icon next to the item |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Bitwarden clients | Icon service | host of a saved login | chiama | src/api/icons.rs:112 | /<host>/icon.png |
| 2 | Icon cache | Icon service | cached icon or miss marker | legge | src/api/icons.rs:177 | operator.read(path) |
| 3 | Icon service | Websites of saved logins | page and favicon requests | chiama | src/api/icons.rs:397 | CLIENT.get(url) |
| 4 | Icon service | Icon cache | downloaded icon | scrive | src/api/icons.rs:546 | operator.write(path, icon) |
| 5 | Icon service | External icon service | redirect of the client to the service URL | usa | src/api/icons.rs:98 | _icon_service_url() |

### Admin sign-in

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Admin login screen, Admin API, Configuration, Token and key handling, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin login screen | Enter button of the admin token form |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Browser | admin session cookie set for ADMIN_SESSION_LIFETIME minutes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Admin login screen | admin token | attiva | src/static/templates/admin/login.hbs:15 | {{urlpath}}/admin |
| 2 | Admin login screen | Admin API | token form (POST /admin) | chiama | src/api/admin.rs:185 | #[post("/" |
| 3 | Configuration | Admin API | ADMIN_TOKEN, plain or Argon2 PHC | legge | src/api/admin.rs:240 | ADMIN_TOKEN |
| 4 | Admin API | Token and key handling | admin session claims | chiama | src/api/admin.rs:209 | encode_jwt(&claims) |
| 5 | Admin API | Browser | admin session cookie | scrive | src/api/admin.rs:218 | cookies.add(cookie) |

### Admin user management

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Admin users screen, Admin API, Users, Devices, Two-factor records, Notifications hub, Mail sender |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin users screen | Delete, Deauthorize, Remove 2FA and Invite buttons |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Users | users invited, changed or deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Admin users screen | Users menu | attiva | src/static/templates/admin/base.hbs:43 | /admin/users/overview |
| 2 | Users | Admin API | users with organizations and two-step login state | legge | src/api/admin.rs:380 | User::get_all(&conn) |
| 3 | Admin users screen | Admin API | user to delete | chiama | src/static/scripts/admin_users.js:16 | /admin/users/${id}/delete |
| 4 | Admin API | Users | user and their data deleted | scrive | src/api/admin.rs:458 | user.delete(&conn) |
| 5 | Admin API | Notifications hub | logout message | chiama | src/api/admin.rs:461 | nt.send_logout( |
| 6 | Admin API | Devices | all devices removed when deauthorizing | scrive | src/api/admin.rs:519 | Device::delete_all_by_user |
| 7 | Admin API | Two-factor records | second factors removed | scrive | src/api/admin.rs:551 | TwoFactor::delete_all_by_user |
| 8 | Admin users screen | Admin API | email to invite | chiama | src/static/scripts/admin_users.js:137 | /admin/invite |
| 9 | Admin API | Users | invited user | scrive | src/api/admin.rs:338 | user.save(&conn) |
| 10 | Admin API | Mail sender | invitation email | chiama | src/api/admin.rs:323 | mail::send_invite( |

### Admin settings save

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale, operativo |
| nodes | Administrator, Admin settings screen, Admin API, Configuration, Configuration file, Mail sender, Mail server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin settings screen | Save, Reset defaults and Send test email buttons |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Configuration file | config.json saved or removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Admin settings screen | Settings menu | attiva | src/static/templates/admin/base.hbs:40 | Settings |
| 2 | Admin settings screen | Admin API | edited settings | chiama | src/static/scripts/admin_settings.js:47 | /admin/config |
| 3 | Admin API | Configuration | new settings | chiama | src/api/admin.rs:899 | CONFIG.update_config(data, true) |
| 4 | Configuration | Configuration file | config.json | scrive | src/config.rs:1681 | operator.write(&CONFIG_FILENAME, config_str) |
| 5 | Admin settings screen | Admin API | reset of the saved settings | chiama | src/static/scripts/admin_settings.js:63 | /admin/config/delete |
| 6 | Configuration | Configuration file | config.json deleted | scrive | src/config.rs:1753 | operator.delete(&CONFIG_FILENAME) |
| 7 | Admin settings screen | Admin API | address for an SMTP test | chiama | src/static/scripts/admin_settings.js:21 | /admin/test/smtp |
| 8 | Admin API | Mail sender | test email | chiama | src/api/admin.rs:344 | test_smtp |
| 9 | Mail sender | Mail server | test email | trasferisce | src/mail.rs:702 | smtp_transport().send(email) |

### SQLite database backup

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Administrator, Admin settings screen, Admin API, Command line, Database, SQLite |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin settings screen | Backup database button |
| comando | Command line | vaultwarden backup |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | SQLite | a backup file of the database |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Admin settings screen | Backup database button | attiva | src/static/scripts/admin_settings.js:75 | backup_db |
| 2 | Admin settings screen | Admin API | backup request | chiama | src/static/scripts/admin_settings.js:75 | /admin/config/backup_db |
| 3 | Admin API | Database | backup of the SQLite database | chiama | src/api/admin.rs:916 | backup_sqlite() |
| 4 | Command line | Database | backup from `vaultwarden backup` | chiama | src/main.rs:188 | db::backup_sqlite() |
| 5 | Database | SQLite | copy of the database next to it | scrive | src/db/mod.rs:453 | VACUUM INTO ? |

### Admin diagnostics

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Administrator, Admin diagnostics screen, Admin API, GitHub API, Settings and server info API, Notifications hub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin diagnostics screen | Diagnostics menu entry |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Admin diagnostics screen | versions, latest releases and check results |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Admin diagnostics screen | Diagnostics menu | attiva | src/static/templates/admin/base.hbs:49 | /admin/diagnostics |
| 2 | Admin diagnostics screen | Admin API | diagnostics page request | chiama | src/api/admin.rs:813 | /diagnostics |
| 3 | Admin API | GitHub API | reachability check of github.com | chiama | src/api/admin.rs:692 | https://github.com/dani-garcia/vaultwarden |
| 4 | Admin API | GitHub API | latest Vaultwarden release and commit, latest Web Vault build | chiama | src/api/admin.rs:712 | api.github.com |
| 5 | Admin diagnostics screen | Settings and server info API | check of /api/config | chiama | src/static/scripts/admin_diagnostics.js:303 | /api/config |
| 6 | Admin diagnostics screen | Notifications hub | WebSocket connection check | chiama | src/static/scripts/admin_diagnostics.js:395 | /notifications/anonymous-hub |

### Breach report lookup

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Bitwarden clients, Settings and server info API, Configuration, Have I Been Pwned |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Settings and server info API | GET /api/hibp/breach |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Bitwarden clients | breaches of the address |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Bitwarden clients | Settings and server info API | email address to check | chiama | src/api/core/mod.rs:152 | /hibp/breach |
| 2 | Configuration | Settings and server info API | HIBP_API_KEY | legge | src/api/core/mod.rs:160 | api_key |
| 3 | Settings and server info API | Have I Been Pwned | breached account query | chiama | src/api/core/mod.rs:157 | haveibeenpwned.com |

### Server startup

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Container image, Vaultwarden server, Configuration, Configuration file, Token and key handling, RSA key file, Web Vault folder, Database, Job scheduler |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Container image | container start runs /start.sh, which execs /vaultwarden |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Vaultwarden server | server listening with routes mounted and jobs scheduled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Container image | Vaultwarden server | process start from start.sh | attiva | docker/start.sh:29 | exec /vaultwarden |
| 2 | Configuration file | Configuration | saved settings | legge | src/config.rs:276 | operator.read(&CONFIG_FILENAME) |
| 3 | Vaultwarden server | Token and key handling | key initialisation | chiama | src/main.rs:82 | auth::initialize_keys() |
| 4 | RSA key file | Token and key handling | private key | legge | src/auth.rs:84 | operator.read(&rsa_key_filename) |
| 5 | Token and key handling | RSA key file | new key when none exists | scrive | src/auth.rs:96 | operator.write(&rsa_key_filename |
| 6 | Web Vault folder | Vaultwarden server | presence of index.html | legge | src/main.rs:530 | join("index.html") |
| 7 | Vaultwarden server | Database | connection pool and pending migrations | usa | src/main.rs:90 | create_db_pool() |
| 8 | Vaultwarden server | Job scheduler | scheduler thread start | attiva | src/main.rs:91 | schedule_jobs(pool.clone()) |
| 9 | Configuration | Vaultwarden server | settings from the .env file named by ENV_FILE | legge | src/config.rs:227 | get_env("ENV_FILE") |

### Web Vault delivery

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | Container image, Web Vault folder, Browser, Web routes, Web Vault, Identity endpoint |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Web routes | GET / and GET /<p..> when WEB_VAULT_ENABLED |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Web Vault | the web client in the browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Container image | Web Vault folder | Web Vault build copied from the vaultwarden/web-vault image | scrive | docker/Dockerfile.debian:198 | COPY --from=vault /web-vault ./web-vault |
| 2 | Browser | Web routes | page request (GET /) | chiama | src/api/web.rs:150 | #[get("/")] |
| 3 | Web Vault folder | Web routes | index.html and assets | legge | src/api/web.rs:225 | CONFIG.web_vault_folder() |
| 4 | Web routes | Web Vault | application files to the browser | trasferisce | src/api/web.rs:225 | NamedFile::open |
| 5 | Web Vault | Identity endpoint | sign-in of the user | chiama | src/api/identity.rs:60 | /connect/token |

### Scheduled data cleanup

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, dati |
| nodes | Job scheduler, Send purge job, Trash purge job, Auth request purge job, Event cleanup job, Duo context purge job, Incomplete SSO purge job, Send records, Vault items, Auth requests, Event records, Two-factor records, SSO records |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Job scheduler | cron schedules of the jobs group, polled every JOB_POLL_INTERVAL_MS |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Send records | expired rows removed from the tables |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Job scheduler | Send purge job | due schedule | attiva | src/main.rs:678 | send_purge_schedule() |
| 2 | Send records | Send purge job | Sends past their deletion date | legge | src/api/core/sends.rs:63 | Send::find_by_past_deletion_date |
| 3 | Send purge job | Send records | Sends deleted | scrive | src/api/core/sends.rs:64 | send.delete(&conn) |
| 4 | Job scheduler | Trash purge job | due schedule | attiva | src/main.rs:685 | trash_purge_schedule() |
| 5 | Trash purge job | Vault items | trashed items past the retention deleted | scrive | src/api/core/ciphers.rs:115 | Cipher::purge_trash |
| 6 | Job scheduler | Auth request purge job | due schedule | attiva | src/main.rs:716 | auth_request_purge_schedule() |
| 7 | Auth request purge job | Auth requests | expired requests deleted | scrive | src/api/core/accounts.rs:2655 | purge_expired_auth_requests |
| 8 | Job scheduler | Event cleanup job | due schedule when events are enabled | attiva | src/main.rs:730 | org_events_enabled() |
| 9 | Event cleanup job | Event records | old events deleted | scrive | src/api/core/events.rs:446 | Event::clean_events |
| 10 | Job scheduler | Duo context purge job | due schedule when Duo is enabled | attiva | src/main.rs:723 | duo_context_purge_schedule() |
| 11 | Duo context purge job | Two-factor records | expired Duo contexts deleted | scrive | src/api/core/two_factor/duo_oidc.rs:341 | purge_duo_contexts |
| 12 | Job scheduler | Incomplete SSO purge job | due schedule | attiva | src/main.rs:740 | purge_incomplete_sso_auth() |
| 13 | Incomplete SSO purge job | SSO records | expired sign-in states deleted | scrive | src/db/models/sso_auth.rs:142 | delete_expired |

### Incomplete two-step login notice

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Job scheduler, Incomplete two-step login notice job, Two-factor records, Users, Mail sender, Mail server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Job scheduler | INCOMPLETE_2FA_SCHEDULE |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | Mail server | email about an unfinished sign-in |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Job scheduler | Incomplete two-step login notice job | due schedule | attiva | src/main.rs:693 | incomplete_2fa_schedule() |
| 2 | Two-factor records | Incomplete two-step login notice job | sign-ins waiting for a second factor too long | legge | src/api/core/two_factor/mod.rs:236 | TwoFactorIncomplete::find_logins_before |
| 3 | Users | Incomplete two-step login notice job | email of the user | legge | src/api/core/two_factor/mod.rs:238 | User::find_by_uuid |
| 4 | Incomplete two-step login notice job | Mail sender | notice with device, IP and time | chiama | src/api/core/two_factor/mod.rs:246 | mail::send_incomplete_2fa_login( |
| 5 | Mail sender | Mail server | notice email, or through sendmail when USE_SENDMAIL | trasferisce | src/mail.rs:686 | sendmail_transport().send(email) |

### Client event collection

| field | value |
| --- | --- |
| area | amministrazione |
| types | dati |
| nodes | Bitwarden clients, Event log API, Event records |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Event log API | POST /events/collect |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Event records | client events stored when ORG_EVENTS_ENABLED |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Bitwarden clients | Event log API | events recorded by the client | chiama | src/api/core/events.rs:206 | /collect |
| 2 | Event log API | Event records | user and organization events | scrive | src/api/core/events.rs:331 | Event::save_user_event |

### SDK live tests in CI

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, SDK live test runner, Vaultwarden server, Test seeder, Users |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | schedule, workflow_dispatch or pull_request of sdk-live-tests.yml |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Github Actions | live test results and uploaded logs |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | SDK live test runner | nightly, manual or pull request run | attiva | .github/workflows/sdk-live-tests.yml:164 | tools/sdk-live-tests/run.sh |
| 2 | SDK live test runner | Vaultwarden server | debug build with unsafe_test_mode started on 127.0.0.1:8099 | attiva | tools/sdk-live-tests/run.sh:77 | /debug/vaultwarden |
| 3 | SDK live test runner | Test seeder | seeder URL given to the SDK tests | usa | tools/sdk-live-tests/run.sh:106 | BW_LIVE_SEEDER_URL |
| 4 | Test seeder | Users | seeded test accounts | scrive | src/api/test_seeder.rs:366 | user.save(conn) |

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
| cargo-crate | . | Cargo.toml |
| cargo-crate | macros | macros/Cargo.toml |
| npm-package | playwright | playwright/package.json |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| vaultwarden | module | app | web | yes | . | cargo | Cargo.toml | Cargo.lock | rust, sql, handlebars, javascript, css, scss, shell | `[{"tool": "rust", "version": "1.100.0", "declared_in": "rust-toolchain.toml"}, {"tool": "rust", "version": "1.98.1", "declared_in": "Cargo.toml"}]` | rocket, rocket_ws, diesel, diesel_migrations, tokio, lettre, handlebars, reqwest, hickory-resolver, opendal, webauthn-rs, openidconnect, jsonwebtoken, job_scheduler_ng, argon2 | Rust Rocket server that implements the Bitwarden client API, serves the Web Vault and an admin panel, and runs scheduled jobs over SQLite, MySQL or PostgreSQL. |
| macros | module | plugin |  | no | macros | cargo | macros/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "1.100.0", "declared_in": "rust-toolchain.toml"}]` | proc-macro, syn, quote | Procedural macro crate that derives the conversion of UUID and id types from Rocket request parameters, used by the server. |
| scenarios | support | test |  | no | playwright | npm | playwright/package.json | playwright/package-lock.json | typescript, yaml, shell |  | playwright, docker-compose, maildev, keycloak, dotenv | Playwright end-to-end scenarios that drive the Web Vault against the server in a Docker Compose stack with mail, SSO and databases. |

## 7. Edges between modules

| kind | from | to | declared_in | via |
| --- | --- | --- | --- | --- |
| dependency | vaultwarden | macros | Cargo.toml:67 | path-dependency |
| embeds | scenarios | vaultwarden | playwright/docker-compose.yml:7 | builds-image |

## 8. External services and projects

| type | declared_in | registry | used_by |
| --- | --- | --- | --- |
| database | Cargo.toml:35, src/config.rs:561 | sqlite | src/db/mod.rs |
| database | Cargo.toml:32, playwright/docker-compose.yml:80 | mysql | src/db/mod.rs |
| database | playwright/docker-compose.yml:68 | mariadb | playwright/playwright.config.ts |
| database | Cargo.toml:33, playwright/docker-compose.yml:92 | postgresql | src/db/mod.rs |
| database | Cargo.toml:41, src/storage.rs:220 | aws.s3 | src/storage.rs:220 |
| autenticazione | src/config.rs:585, src/config.rs:587, src/config.rs:1517 | bitwarden | src/api/push.rs:62, src/api/push.rs:293 |
| servizio o API | src/api/admin.rs:712 | github | src/api/admin.rs::get_release_info |
| servizio o API | src/config.rs:1518 | duckduckgo-icons | src/api/icons.rs:98 |
| servizio o API | src/config.rs:1519 | google | src/api/icons.rs:98 |
| servizio o API | .github/workflows/build.yml, .github/workflows/release.yml, .github/workflows/sdk-live-tests.yml | github.actions | .github/workflows/build.yml:152 |
| altro | docker/Dockerfile.debian:30, docker/docker-bake.hcl:48 | docker-hub | .github/workflows/release.yml:188 |
| autenticazione | playwright/docker-compose.yml:112 | keycloak | playwright/compose/keycloak/setup.sh |
| servizio o API | playwright/docker-compose.yml:104, playwright/package.json:14 | maildev | playwright/global-utils.ts |

## 9. Entry points

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| vaultwarden | src/main.rs::main | src/main.rs:74 | vaultwarden binary: parses arguments, checks the data and Web Vault folders, opens the database pool, schedules the jobs and launches Rocket on ROCKET_ADDRESS:ROCKET_PORT (8000 by Rocket's default, 80 in the image) |

### command

| name | module | at | how |
| --- | --- | --- | --- |
| hash | vaultwarden | src/main.rs:139 | prompts for a password and prints an Argon2id PHC string for ADMIN_TOKEN; --preset bitwarden or owasp |
| backup | vaultwarden | src/main.rs:187 | backs up the SQLite database next to it |

### scheduled

| module | symbol | at | how |
| --- | --- | --- | --- |
| vaultwarden | src/api/core/sends.rs::purge_sends | src/main.rs:678 | SEND_PURGE_SCHEDULE |
| vaultwarden | src/api/core/ciphers.rs::purge_trashed_ciphers | src/main.rs:685 | TRASH_PURGE_SCHEDULE |
| vaultwarden | src/api/core/two_factor/mod.rs::send_incomplete_2fa_notifications | src/main.rs:693 | INCOMPLETE_2FA_SCHEDULE |
| vaultwarden | src/api/core/emergency_access.rs::emergency_request_timeout_job | src/main.rs:702 | EMERGENCY_REQUEST_TIMEOUT_SCHEDULE |
| vaultwarden | src/api/core/emergency_access.rs::emergency_notification_reminder_job | src/main.rs:710 | EMERGENCY_NOTIFICATION_REMINDER_SCHEDULE |
| vaultwarden | src/api/core/accounts.rs::purge_auth_requests | src/main.rs:716 | AUTH_REQUEST_PURGE_SCHEDULE |
| vaultwarden | src/api/core/two_factor/duo_oidc.rs::purge_duo_contexts | src/main.rs:723 | DUO_CONTEXT_PURGE_SCHEDULE, when Duo is enabled |
| vaultwarden | src/api/core/events.rs::event_cleanup_job | src/main.rs:730 | EVENT_CLEANUP_SCHEDULE, when ORG_EVENTS_ENABLED and EVENTS_DAYS_RETAIN are set |
| vaultwarden | src/db/models/sso_auth.rs::delete_expired | src/main.rs:740 | PURGE_INCOMPLETE_SSO_AUTH |
| vaultwarden | docker/healthcheck.sh | docker/Dockerfile.debian:201 | container HEALTHCHECK every 60 seconds |
|  | .github/workflows/sdk-live-tests.yml | .github/workflows/sdk-live-tests.yml:12 | nightly SDK live tests (cron 15 4 * * *) |
|  | .github/workflows/trivy.yml | .github/workflows/trivy.yml:20 | scheduled Trivy scan |
|  | .github/workflows/releasecache-cleanup.yml | .github/workflows/releasecache-cleanup.yml:16 | scheduled cleanup of build cache images |

### event

| module | symbol | at | how |
| --- | --- | --- | --- |
|  | .github/workflows/build.yml | .github/workflows/build.yml:8 | push and pull request: Rust tests, clippy and rustfmt |
|  | .github/workflows/release.yml | .github/workflows/release.yml:10 | push to main and tags: container images built with buildx bake and pushed |
|  | .github/workflows/sdk-live-tests.yml | .github/workflows/sdk-live-tests.yml:11 | schedule, manual run and pull request: SDK live tests |
|  | .github/workflows/check-templates.yml | .github/workflows/check-templates.yml:8 | push and pull request: Dockerfiles regenerated from the template must not change |
|  | .github/workflows/hadolint.yml | .github/workflows/hadolint.yml:8 | push and pull request: Dockerfile lint |
|  | .github/workflows/trivy.yml | .github/workflows/trivy.yml:8 | push, pull request and schedule: vulnerability scan |
|  | .github/workflows/typos.yml | .github/workflows/typos.yml:8 | push and pull request: spelling check |
|  | .github/workflows/zizmor.yml | .github/workflows/zizmor.yml:8 | push and pull request: workflow security lint |
| vaultwarden | src/main.rs | src/main.rs:610 | SIGUSR1 on unix backs up the SQLite database |

### test

| module | symbol | at | how |
| --- | --- | --- | --- |
| vaultwarden | src/api/admin.rs | src/api/admin.rs:971 | cargo test |
| vaultwarden | src/api/core/accounts.rs | src/api/core/accounts.rs:2665 | cargo test |
| vaultwarden | src/api/core/ciphers.rs | src/api/core/ciphers.rs:2932 | cargo test |
| vaultwarden | src/api/core/organizations.rs | src/api/core/organizations.rs:2181 | cargo test |
| vaultwarden | src/api/core/two_factor/email.rs | src/api/core/two_factor/email.rs:421 | cargo test |
| vaultwarden | src/api/identity.rs | src/api/identity.rs:1539 | cargo test |
| vaultwarden | src/api/test_seeder.rs | src/api/test_seeder.rs:487 | cargo test with the unsafe_test_mode feature |
| vaultwarden | src/auth.rs | src/auth.rs:1608 | cargo test |
| vaultwarden | src/auth/two_factor.rs | src/auth/two_factor.rs:249 | cargo test |
| vaultwarden | src/db/mod.rs | src/db/mod.rs:640 | cargo test |
| vaultwarden | src/db/models/organization.rs | src/db/models/organization.rs:1692 | cargo test |
| vaultwarden | src/db/models/user.rs | src/db/models/user.rs:780 | cargo test |
| vaultwarden | src/db/models/webauthn_credential.rs | src/db/models/webauthn_credential.rs:296 | cargo test |
| vaultwarden | src/http_client.rs | src/http_client.rs:444 | cargo test |
| vaultwarden | src/storage.rs | src/storage.rs:265 | cargo test |
| vaultwarden | src/util.rs | src/util.rs:998 | cargo test |
| scenarios | playwright/tests | playwright/playwright.config.ts:39 | Playwright specs (13 files) run against the compose stack, one project per database and SSO variant |

### page

| module | path | template | rendered_by | at |
| --- | --- | --- | --- | --- |
| vaultwarden | /admin | src/static/templates/admin/login.hbs | src/api/admin.rs::admin_page_login | src/api/admin.rs:294 |
| vaultwarden | /admin | src/static/templates/admin/settings.hbs | src/api/admin.rs::admin_page | src/api/admin.rs:289 |
| vaultwarden | /admin/users/overview | src/static/templates/admin/users.hbs | src/api/admin.rs::users_overview | src/api/admin.rs:378 |
| vaultwarden | /admin/organizations/overview | src/static/templates/admin/organizations.hbs | src/api/admin.rs::organizations_overview | src/api/admin.rs:647 |
| vaultwarden | /admin/diagnostics | src/static/templates/admin/diagnostics.hbs | src/api/admin.rs::diagnostics | src/api/admin.rs:813 |

### route

| module | method | path | handler | at | literal |
| --- | --- | --- | --- | --- | --- |
| vaultwarden | GET | /css/vaultwarden.css | src/api/web.rs::vaultwarden_css | src/api/web.rs:82 |  |
| vaultwarden | GET | / | src/api/web.rs::web_index | src/api/web.rs:150 |  |
| vaultwarden | GET | /index.html | src/api/web.rs::web_index_direct | src/api/web.rs:157 |  |
| vaultwarden | HEAD | / | src/api/web.rs::web_index_head | src/api/web.rs:162 |  |
| vaultwarden | GET | /app-id.json | src/api/web.rs::app_id | src/api/web.rs:173 |  |
| vaultwarden | GET | /.well-known/apple-app-site-association | src/api/web.rs::apple_app_site_association | src/api/web.rs:205 |  |
| vaultwarden | GET | /<p..> | src/api/web.rs::web_files | src/api/web.rs:223 |  |
| vaultwarden | GET | /attachments/<cipher_id>/<file_id> | src/api/web.rs::attachments | src/api/web.rs:228 |  |
| vaultwarden | GET | /alive | src/api/web.rs::alive | src/api/web.rs:241 |  |
| vaultwarden | HEAD | /alive | src/api/web.rs::alive_head | src/api/web.rs:246 |  |
| vaultwarden | GET | /vw_static/<filename> | src/api/web.rs::static_files_dev | src/api/web.rs:258 |  |
| vaultwarden | GET | /vw_static/<filename> | src/api/web.rs::static_files | src/api/web.rs:326 |  |
| vaultwarden | GET | /admin | src/api/admin.rs::admin_disabled | src/api/admin.rs:101 | / |
| vaultwarden | POST | /admin | src/api/admin.rs::post_admin_login | src/api/admin.rs:185 | / |
| vaultwarden | GET | /admin | src/api/admin.rs::admin_page | src/api/admin.rs:289 | / |
| vaultwarden | GET | /admin | src/api/admin.rs::admin_page_login | src/api/admin.rs:294 | / |
| vaultwarden | POST | /admin/invite | src/api/admin.rs::invite_user | src/api/admin.rs:313 | /invite |
| vaultwarden | POST | /admin/test/smtp | src/api/admin.rs::test_smtp | src/api/admin.rs:343 | /test/smtp |
| vaultwarden | GET | /admin/logout | src/api/admin.rs::logout | src/api/admin.rs:354 | /logout |
| vaultwarden | GET | /admin/users | src/api/admin.rs::get_users_json | src/api/admin.rs:360 | /users |
| vaultwarden | GET | /admin/users/overview | src/api/admin.rs::users_overview | src/api/admin.rs:378 | /users/overview |
| vaultwarden | GET | /admin/users/by-mail/<mail> | src/api/admin.rs::get_user_by_mail_json | src/api/admin.rs:430 | /users/by-mail/<mail> |
| vaultwarden | GET | /admin/users/<user_id> | src/api/admin.rs::get_user_json | src/api/admin.rs:442 | /users/<user_id> |
| vaultwarden | POST | /admin/users/<user_id>/delete | src/api/admin.rs::delete_user | src/api/admin.rs:451 | /users/<user_id>/delete |
| vaultwarden | DELETE | /admin/users/<user_id>/sso | src/api/admin.rs::delete_sso_user | src/api/admin.rs:483 | /users/<user_id>/sso |
| vaultwarden | POST | /admin/users/<user_id>/deauth | src/api/admin.rs::deauth_user | src/api/admin.rs:504 | /users/<user_id>/deauth |
| vaultwarden | POST | /admin/users/<user_id>/disable | src/api/admin.rs::disable_user | src/api/admin.rs:525 | /users/<user_id>/disable |
| vaultwarden | POST | /admin/users/<user_id>/enable | src/api/admin.rs::enable_user | src/api/admin.rs:540 | /users/<user_id>/enable |
| vaultwarden | POST | /admin/users/<user_id>/remove-2fa | src/api/admin.rs::remove_2fa | src/api/admin.rs:548 | /users/<user_id>/remove-2fa |
| vaultwarden | POST | /admin/users/<user_id>/invite/resend | src/api/admin.rs::resend_user_invite | src/api/admin.rs:558 | /users/<user_id>/invite/resend |
| vaultwarden | POST | /admin/users/org_type | src/api/admin.rs::update_membership_type | src/api/admin.rs:589 | /users/org_type |
| vaultwarden | POST | /admin/users/update_revision | src/api/admin.rs::update_revision_users | src/api/admin.rs:642 | /users/update_revision |
| vaultwarden | GET | /admin/organizations/overview | src/api/admin.rs::organizations_overview | src/api/admin.rs:647 | /organizations/overview |
| vaultwarden | POST | /admin/organizations/<org_id>/delete | src/api/admin.rs::delete_organization | src/api/admin.rs:667 | /organizations/<org_id>/delete |
| vaultwarden | GET | /admin/diagnostics | src/api/admin.rs::diagnostics | src/api/admin.rs:813 | /diagnostics |
| vaultwarden | GET | /admin/diagnostics/config | src/api/admin.rs::get_diagnostics_config | src/api/admin.rs:885 | /diagnostics/config |
| vaultwarden | GET | /admin/diagnostics/http | src/api/admin.rs::get_diagnostics_http | src/api/admin.rs:891 | /diagnostics/http |
| vaultwarden | POST | /admin/config | src/api/admin.rs::post_config | src/api/admin.rs:896 | /config |
| vaultwarden | POST | /admin/config/delete | src/api/admin.rs::delete_config | src/api/admin.rs:905 | /config/delete |
| vaultwarden | POST | /admin/config/backup_db | src/api/admin.rs::backup_db | src/api/admin.rs:913 | /config/backup_db |
| vaultwarden | POST | /identity/connect/token | src/api/identity.rs::login | src/api/identity.rs:60 | /connect/token |
| vaultwarden | POST | /identity/accounts/prelogin | src/api/identity.rs::post_prelogin | src/api/identity.rs:1183 | /accounts/prelogin |
| vaultwarden | POST | /identity/accounts/prelogin/password | src/api/identity.rs::prelogin_password | src/api/identity.rs:1188 | /accounts/prelogin/password |
| vaultwarden | POST | /identity/accounts/register/send-verification-email | src/api/identity.rs::register_verification_email | src/api/identity.rs:1221 | /accounts/register/send-verification-email |
| vaultwarden | POST | /identity/accounts/register/verification-email-clicked | src/api/identity.rs::register_verification_email_clicked | src/api/identity.rs:1270 | /accounts/register/verification-email-clicked |
| vaultwarden | POST | /identity/accounts/register/finish | src/api/identity.rs::register_finish | src/api/identity.rs:1289 | /accounts/register/finish |
| vaultwarden | GET | /identity/accounts/webauthn/assertion-options | src/api/identity.rs::get_webauthn_login_assertion_options | src/api/identity.rs:1373 | /accounts/webauthn/assertion-options |
| vaultwarden | GET | /identity/sso/prevalidate | src/api/identity.rs::prevalidate | src/api/identity.rs:1383 | /sso/prevalidate |
| vaultwarden | GET | /identity/connect/oidc-signin | src/api/identity.rs::oidcsignin | src/api/identity.rs:1397 | /connect/oidc-signin |
| vaultwarden | GET | /identity/connect/oidc-signin | src/api/identity.rs::oidcsignin_error | src/api/identity.rs:1405 | /connect/oidc-signin |
| vaultwarden | GET | /identity/connect/authorize | src/api/identity.rs::authorize | src/api/identity.rs:1499 | /connect/authorize |
| vaultwarden | GET | /icons/<host>/icon.png | src/api/icons.rs::icon_external | src/api/icons.rs:86 | /<host>/icon.png |
| vaultwarden | GET | /icons/<host>/icon.png | src/api/icons.rs::icon_internal | src/api/icons.rs:112 | /<host>/icon.png |
| vaultwarden | GET | /notifications/hub | src/api/notifications.rs::websockets_hub | src/api/notifications.rs:131 | /hub |
| vaultwarden | GET | /notifications/anonymous-hub | src/api/notifications.rs::anonymous_websockets_hub | src/api/notifications.rs:225 | /anonymous-hub |
| vaultwarden | POST | /test/seeder/seed | src/api/test_seeder.rs::seed | src/api/test_seeder.rs:107 | /seed |
| vaultwarden | DELETE | /test/seeder/seed/<play_id> | src/api/test_seeder.rs::destroy_play | src/api/test_seeder.rs:126 | /seed/<play_id> |
| vaultwarden | GET | /api/settings/domains | src/api/core/mod.rs::get_settings_domains | src/api/core/mod.rs:79 | /settings/domains |
| vaultwarden | POST | /api/settings/domains | src/api/core/mod.rs::post_settings_domains | src/api/core/mod.rs:116 | /settings/domains |
| vaultwarden | PUT | /api/settings/domains | src/api/core/mod.rs::put_settings_domains | src/api/core/mod.rs:142 | /settings/domains |
| vaultwarden | GET | /api/hibp/breach | src/api/core/mod.rs::hibp_breach | src/api/core/mod.rs:152 | /hibp/breach |
| vaultwarden | GET | /api/alive | src/api/core/mod.rs::alive | src/api/core/mod.rs:187 | /alive |
| vaultwarden | GET | /api/now | src/api/core/mod.rs::now | src/api/core/mod.rs:192 | /now |
| vaultwarden | GET | /api/version | src/api/core/mod.rs::version | src/api/core/mod.rs:197 | /version |
| vaultwarden | GET | /api/config | src/api/core/mod.rs::config | src/api/core/mod.rs:202 | /config |
| vaultwarden | GET | /api/organizations/<org_id>/events | src/api/core/events.rs::get_org_events | src/api/core/events.rs:45 | /organizations/<org_id>/events |
| vaultwarden | GET | /api/ciphers/<cipher_id>/events | src/api/core/events.rs::get_cipher_events | src/api/core/events.rs:77 | /ciphers/<cipher_id>/events |
| vaultwarden | GET | /api/organizations/<org_id>/sends/<send_id>/events | src/api/core/events.rs::get_send_events | src/api/core/events.rs:108 | /organizations/<org_id>/sends/<send_id>/events |
| vaultwarden | GET | /api/organizations/<org_id>/users/<member_id>/events | src/api/core/events.rs::get_user_events | src/api/core/events.rs:140 | /organizations/<org_id>/users/<member_id>/events |
| vaultwarden | POST | /events/collect | src/api/core/events.rs::post_events_collect | src/api/core/events.rs:206 | /collect |
| vaultwarden | POST | /api/public/organization/import | src/api/core/public.rs::ldap_import | src/api/core/public.rs:53 | /public/organization/import |
| vaultwarden | GET | /api/folders | src/api/core/folders.rs::get_folders | src/api/core/folders.rs:18 | /folders |
| vaultwarden | GET | /api/folders/<folder_id> | src/api/core/folders.rs::get_folder | src/api/core/folders.rs:30 | /folders/<folder_id> |
| vaultwarden | POST | /api/folders | src/api/core/folders.rs::post_folders | src/api/core/folders.rs:47 | /folders |
| vaultwarden | POST | /api/folders/<folder_id> | src/api/core/folders.rs::post_folder | src/api/core/folders.rs:59 | /folders/<folder_id> |
| vaultwarden | PUT | /api/folders/<folder_id> | src/api/core/folders.rs::put_folder | src/api/core/folders.rs:70 | /folders/<folder_id> |
| vaultwarden | POST | /api/folders/<folder_id>/delete | src/api/core/folders.rs::delete_folder_post | src/api/core/folders.rs:92 | /folders/<folder_id>/delete |
| vaultwarden | DELETE | /api/folders/<folder_id> | src/api/core/folders.rs::delete_folder | src/api/core/folders.rs:97 | /folders/<folder_id> |
| vaultwarden | POST | /api/accounts/set-password | src/api/core/accounts.rs::post_set_password | src/api/core/accounts.rs:729 | /accounts/set-password |
| vaultwarden | GET | /api/accounts/profile | src/api/core/accounts.rs::profile | src/api/core/accounts.rs:810 | /accounts/profile |
| vaultwarden | PUT | /api/accounts/profile | src/api/core/accounts.rs::put_profile | src/api/core/accounts.rs:822 | /accounts/profile |
| vaultwarden | POST | /api/accounts/profile | src/api/core/accounts.rs::post_profile | src/api/core/accounts.rs:827 | /accounts/profile |
| vaultwarden | PUT | /api/accounts/avatar | src/api/core/accounts.rs::put_avatar | src/api/core/accounts.rs:850 | /accounts/avatar |
| vaultwarden | GET | /api/users/<user_id>/public-key | src/api/core/accounts.rs::get_public_keys | src/api/core/accounts.rs:870 | /users/<user_id>/public-key |
| vaultwarden | GET | /api/users/<user_id>/keys | src/api/core/accounts.rs::get_account_public_keys | src/api/core/accounts.rs:885 | /users/<user_id>/keys |
| vaultwarden | GET | /api/accounts/keys | src/api/core/accounts.rs::get_keys | src/api/core/accounts.rs:896 | /accounts/keys |
| vaultwarden | POST | /api/accounts/keys | src/api/core/accounts.rs::post_keys | src/api/core/accounts.rs:927 | /accounts/keys |
| vaultwarden | POST | /api/accounts/password | src/api/core/accounts.rs::post_password | src/api/core/accounts.rs:989 | /accounts/password |
| vaultwarden | POST | /api/accounts/kdf | src/api/core/accounts.rs::post_kdf | src/api/core/accounts.rs:1149 | /accounts/kdf |
| vaultwarden | GET | /api/accounts/key-management/key-rotation-data | src/api/core/accounts.rs::get_key_rotation_data | src/api/core/accounts.rs:1431 | /accounts/key-management/key-rotation-data |
| vaultwarden | POST | /api/accounts/key-management/rotate-user-account-keys | src/api/core/accounts.rs::post_rotatekey | src/api/core/accounts.rs:1590 | /accounts/key-management/rotate-user-account-keys |
| vaultwarden | POST | /api/accounts/key-management/rotate-user-keys | src/api/core/accounts.rs::post_rotate_user_keys | src/api/core/accounts.rs:1813 | /accounts/key-management/rotate-user-keys |
| vaultwarden | POST | /api/accounts/key-management/user-key-id | src/api/core/accounts.rs::post_user_key | src/api/core/accounts.rs:1879 | /accounts/key-management/user-key-id |
| vaultwarden | POST | /api/accounts/security-stamp | src/api/core/accounts.rs::post_sstamp | src/api/core/accounts.rs:1891 | /accounts/security-stamp |
| vaultwarden | POST | /api/accounts/email-token | src/api/core/accounts.rs::post_email_token | src/api/core/accounts.rs:1915 | /accounts/email-token |
| vaultwarden | POST | /api/accounts/email | src/api/core/accounts.rs::post_email | src/api/core/accounts.rs:1981 | /accounts/email |
| vaultwarden | POST | /api/accounts/verify-email | src/api/core/accounts.rs::post_verify_email | src/api/core/accounts.rs:2033 | /accounts/verify-email |
| vaultwarden | POST | /api/accounts/verify-email-token | src/api/core/accounts.rs::post_verify_email_token | src/api/core/accounts.rs:2055 | /accounts/verify-email-token |
| vaultwarden | POST | /api/accounts/delete-recover | src/api/core/accounts.rs::post_delete_recover | src/api/core/accounts.rs:2085 | /accounts/delete-recover |
| vaultwarden | POST | /api/accounts/delete-recover-token | src/api/core/accounts.rs::post_delete_recover_token | src/api/core/accounts.rs:2114 | /accounts/delete-recover-token |
| vaultwarden | POST | /api/accounts/delete | src/api/core/accounts.rs::post_delete_account | src/api/core/accounts.rs:2141 | /accounts/delete |
| vaultwarden | DELETE | /api/accounts | src/api/core/accounts.rs::delete_account | src/api/core/accounts.rs:2151 | /accounts |
| vaultwarden | GET | /api/accounts/revision-date | src/api/core/accounts.rs::revision_date | src/api/core/accounts.rs:2170 | /accounts/revision-date |
| vaultwarden | POST | /api/accounts/password-hint | src/api/core/accounts.rs::password_hint | src/api/core/accounts.rs:2182 | /accounts/password-hint |
| vaultwarden | POST | /api/accounts/verify-password | src/api/core/accounts.rs::verify_password | src/api/core/accounts.rs:2282 | /accounts/verify-password |
| vaultwarden | POST | /api/accounts/api-key | src/api/core/accounts.rs::post_api_key | src/api/core/accounts.rs:2314 | /accounts/api-key |
| vaultwarden | POST | /api/accounts/rotate-api-key | src/api/core/accounts.rs::rotate_api_key | src/api/core/accounts.rs:2319 | /accounts/rotate-api-key |
| vaultwarden | GET | /api/devices/knowndevice | src/api/core/accounts.rs::get_known_device | src/api/core/accounts.rs:2324 | /devices/knowndevice |
| vaultwarden | GET | /api/devices | src/api/core/accounts.rs::get_all_devices | src/api/core/accounts.rs:2376 | /devices |
| vaultwarden | GET | /api/devices/identifier/<device_id> | src/api/core/accounts.rs::get_device | src/api/core/accounts.rs:2388 | /devices/identifier/<device_id> |
| vaultwarden | POST | /api/devices/identifier/<device_id>/token | src/api/core/accounts.rs::post_device_token | src/api/core/accounts.rs:2402 | /devices/identifier/<device_id>/token |
| vaultwarden | PUT | /api/devices/identifier/<device_id>/token | src/api/core/accounts.rs::put_device_token | src/api/core/accounts.rs:2407 | /devices/identifier/<device_id>/token |
| vaultwarden | PUT | /api/devices/identifier/<device_id>/clear-token | src/api/core/accounts.rs::put_clear_device_token | src/api/core/accounts.rs:2434 | /devices/identifier/<device_id>/clear-token |
| vaultwarden | POST | /api/devices/identifier/<device_id>/clear-token | src/api/core/accounts.rs::post_clear_device_token | src/api/core/accounts.rs:2458 | /devices/identifier/<device_id>/clear-token |
| vaultwarden | GET | /api/tasks | src/api/core/accounts.rs::get_tasks | src/api/core/accounts.rs:2463 | /tasks |
| vaultwarden | POST | /api/auth-requests | src/api/core/accounts.rs::post_auth_request | src/api/core/accounts.rs:2483 | /auth-requests |
| vaultwarden | GET | /api/auth-requests/<auth_request_id> | src/api/core/accounts.rs::get_auth_request | src/api/core/accounts.rs:2528 | /auth-requests/<auth_request_id> |
| vaultwarden | PUT | /api/auth-requests/<auth_request_id> | src/api/core/accounts.rs::put_auth_request | src/api/core/accounts.rs:2547 | /auth-requests/<auth_request_id> |
| vaultwarden | GET | /api/auth-requests/<auth_request_id>/response | src/api/core/accounts.rs::get_auth_request_response | src/api/core/accounts.rs:2607 | /auth-requests/<auth_request_id>/response |
| vaultwarden | GET | /api/auth-requests | src/api/core/accounts.rs::get_auth_requests | src/api/core/accounts.rs:2632 | /auth-requests |
| vaultwarden | GET | /api/auth-requests/pending | src/api/core/accounts.rs::get_auth_requests_pending | src/api/core/accounts.rs:2637 | /auth-requests/pending |
| vaultwarden | GET | /api/emergency-access/trusted | src/api/core/emergency_access.rs::get_contacts | src/api/core/emergency_access.rs:53 | /emergency-access/trusted |
| vaultwarden | GET | /api/emergency-access/granted | src/api/core/emergency_access.rs::get_grantees | src/api/core/emergency_access.rs:74 | /emergency-access/granted |
| vaultwarden | GET | /api/emergency-access/<emer_id> | src/api/core/emergency_access.rs::get_emergency_access | src/api/core/emergency_access.rs:93 | /emergency-access/<emer_id> |
| vaultwarden | PUT | /api/emergency-access/<emer_id> | src/api/core/emergency_access.rs::put_emergency_access | src/api/core/emergency_access.rs:120 | /emergency-access/<emer_id> |
| vaultwarden | POST | /api/emergency-access/<emer_id> | src/api/core/emergency_access.rs::post_emergency_access | src/api/core/emergency_access.rs:130 | /emergency-access/<emer_id> |
| vaultwarden | DELETE | /api/emergency-access/<emer_id> | src/api/core/emergency_access.rs::delete_emergency_access | src/api/core/emergency_access.rs:169 | /emergency-access/<emer_id> |
| vaultwarden | POST | /api/emergency-access/<emer_id>/delete | src/api/core/emergency_access.rs::post_delete_emergency_access | src/api/core/emergency_access.rs:192 | /emergency-access/<emer_id>/delete |
| vaultwarden | POST | /api/emergency-access/invite | src/api/core/emergency_access.rs::send_invite | src/api/core/emergency_access.rs:209 | /emergency-access/invite |
| vaultwarden | POST | /api/emergency-access/<emer_id>/reinvite | src/api/core/emergency_access.rs::resend_invite | src/api/core/emergency_access.rs:290 | /emergency-access/<emer_id>/reinvite |
| vaultwarden | POST | /api/emergency-access/<emer_id>/accept | src/api/core/emergency_access.rs::accept_invite | src/api/core/emergency_access.rs:340 | /emergency-access/<emer_id>/accept |
| vaultwarden | POST | /api/emergency-access/<emer_id>/confirm | src/api/core/emergency_access.rs::confirm_emergency_access | src/api/core/emergency_access.rs:401 | /emergency-access/<emer_id>/confirm |
| vaultwarden | POST | /api/emergency-access/<emer_id>/initiate | src/api/core/emergency_access.rs::initiate_emergency_access | src/api/core/emergency_access.rs:454 | /emergency-access/<emer_id>/initiate |
| vaultwarden | POST | /api/emergency-access/<emer_id>/approve | src/api/core/emergency_access.rs::approve_emergency_access | src/api/core/emergency_access.rs:505 | /emergency-access/<emer_id>/approve |
| vaultwarden | POST | /api/emergency-access/<emer_id>/reject | src/api/core/emergency_access.rs::reject_emergency_access | src/api/core/emergency_access.rs:546 | /emergency-access/<emer_id>/reject |
| vaultwarden | POST | /api/emergency-access/<emer_id>/view | src/api/core/emergency_access.rs::view_emergency_access | src/api/core/emergency_access.rs:583 | /emergency-access/<emer_id>/view |
| vaultwarden | GET | /api/emergency-access/<emer_id>/<cipher_id>/attachment/<attachment_id> | src/api/core/emergency_access.rs::get_emergency_access_attachment | src/api/core/emergency_access.rs:625 | /emergency-access/<emer_id>/<cipher_id>/attachment/<attachment_id> |
| vaultwarden | POST | /api/emergency-access/<emer_id>/takeover | src/api/core/emergency_access.rs::takeover_emergency_access | src/api/core/emergency_access.rs:661 | /emergency-access/<emer_id>/takeover |
| vaultwarden | POST | /api/emergency-access/<emer_id>/password | src/api/core/emergency_access.rs::password_emergency_access | src/api/core/emergency_access.rs:705 | /emergency-access/<emer_id>/password |
| vaultwarden | GET | /api/emergency-access/<emer_id>/policies | src/api/core/emergency_access.rs::policies_emergency_access | src/api/core/emergency_access.rs:764 | /emergency-access/<emer_id>/policies |
| vaultwarden | GET | /api/sends | src/api/core/sends.rs::get_sends | src/api/core/sends.rs:189 | /sends |
| vaultwarden | GET | /api/sends/<send_id> | src/api/core/sends.rs::get_send | src/api/core/sends.rs:201 | /sends/<send_id> |
| vaultwarden | POST | /api/sends | src/api/core/sends.rs::post_send | src/api/core/sends.rs:210 | /sends |
| vaultwarden | POST | /api/sends/file/v2 | src/api/core/sends.rs::post_send_file_v2 | src/api/core/sends.rs:240 | /sends/file/v2 |
| vaultwarden | POST | /api/sends/<send_id>/file/<file_id> | src/api/core/sends.rs::post_send_file_v2_data | src/api/core/sends.rs:312 | /sends/<send_id>/file/<file_id> |
| vaultwarden | POST | /api/sends/access | src/api/core/sends.rs::post_access | src/api/core/sends.rs:394 | /sends/access |
| vaultwarden | POST | /api/sends/access/file/<file_id> | src/api/core/sends.rs::post_access_file | src/api/core/sends.rs:425 | /sends/access/file/<file_id> |
| vaultwarden | GET | /api/sends/<send_id>/<file_id> | src/api/core/sends.rs::download_send | src/api/core/sends.rs:498 | /sends/<send_id>/<file_id> |
| vaultwarden | PUT | /api/sends/<send_id> | src/api/core/sends.rs::put_send | src/api/core/sends.rs:508 | /sends/<send_id> |
| vaultwarden | DELETE | /api/sends/<send_id> | src/api/core/sends.rs::delete_send | src/api/core/sends.rs:583 | /sends/<send_id> |
| vaultwarden | PUT | /api/sends/<send_id>/remove-password | src/api/core/sends.rs::put_remove_password | src/api/core/sends.rs:604 | /sends/<send_id>/remove-password |
| vaultwarden | GET | /api/webauthn | src/api/core/webauthn_login.rs::get_api_webauthn | src/api/core/webauthn_login.rs:242 | /webauthn |
| vaultwarden | POST | /api/webauthn/attestation-options | src/api/core/webauthn_login.rs::post_attestation_options | src/api/core/webauthn_login.rs:257 | /webauthn/attestation-options |
| vaultwarden | POST | /api/webauthn/assertion-options | src/api/core/webauthn_login.rs::post_assertion_options | src/api/core/webauthn_login.rs:298 | /webauthn/assertion-options |
| vaultwarden | POST | /api/webauthn | src/api/core/webauthn_login.rs::post_credential | src/api/core/webauthn_login.rs:320 | /webauthn |
| vaultwarden | PUT | /api/webauthn | src/api/core/webauthn_login.rs::put_credential | src/api/core/webauthn_login.rs:377 | /webauthn |
| vaultwarden | POST | /api/webauthn/<id>/delete | src/api/core/webauthn_login.rs::delete_credential | src/api/core/webauthn_login.rs:397 | /webauthn/<id>/delete |
| vaultwarden | GET | /api/two-factor | src/api/core/two_factor/mod.rs::get_twofactor | src/api/core/two_factor/mod.rs:86 | /two-factor |
| vaultwarden | POST | /api/two-factor/get-recover | src/api/core/two_factor/mod.rs::get_recover | src/api/core/two_factor/mod.rs:104 | /two-factor/get-recover |
| vaultwarden | GET | /api/two-factor/get-device-verification-settings | src/api/core/two_factor/mod.rs::get_device_verification_settings | src/api/core/two_factor/mod.rs:276 | /two-factor/get-device-verification-settings |
| vaultwarden | POST | /api/two-factor/get-authenticator | src/api/core/two_factor/authenticator.rs::generate_authenticator | src/api/core/two_factor/authenticator.rs:21 | /two-factor/get-authenticator |
| vaultwarden | POST | /api/two-factor/authenticator | src/api/core/two_factor/authenticator.rs::activate_authenticator | src/api/core/two_factor/authenticator.rs:51 | /two-factor/authenticator |
| vaultwarden | PUT | /api/two-factor/authenticator | src/api/core/two_factor/authenticator.rs::activate_authenticator_put | src/api/core/two_factor/authenticator.rs:87 | /two-factor/authenticator |
| vaultwarden | DELETE | /api/two-factor/authenticator | src/api/core/two_factor/authenticator.rs::disable_authenticator | src/api/core/two_factor/authenticator.rs:179 | /two-factor/authenticator |
| vaultwarden | POST | /api/two-factor/get-duo | src/api/core/two_factor/duo.rs::get_duo | src/api/core/two_factor/duo.rs:43 | /two-factor/get-duo |
| vaultwarden | POST | /api/two-factor/duo | src/api/core/two_factor/duo.rs::activate_duo | src/api/core/two_factor/duo.rs:107 | /two-factor/duo |
| vaultwarden | PUT | /api/two-factor/duo | src/api/core/two_factor/duo.rs::activate_duo_put | src/api/core/two_factor/duo.rs:141 | /two-factor/duo |
| vaultwarden | DELETE | /api/two-factor/duo | src/api/core/two_factor/duo.rs::disable_duo | src/api/core/two_factor/duo.rs:146 | /two-factor/duo |
| vaultwarden | POST | /api/two-factor/send-email-login | src/api/core/two_factor/email.rs::send_email_login | src/api/core/two_factor/email.rs:45 | /two-factor/send-email-login |
| vaultwarden | POST | /api/two-factor/get-email | src/api/core/two_factor/email.rs::get_email | src/api/core/two_factor/email.rs:154 | /two-factor/get-email |
| vaultwarden | POST | /api/two-factor/send-email | src/api/core/two_factor/email.rs::send_email | src/api/core/two_factor/email.rs:187 | /two-factor/send-email |
| vaultwarden | PUT | /api/two-factor/email | src/api/core/two_factor/email.rs::email | src/api/core/two_factor/email.rs:224 | /two-factor/email |
| vaultwarden | DELETE | /api/two-factor/email | src/api/core/two_factor/email.rs::disable_email | src/api/core/two_factor/email.rs:257 | /two-factor/email |
| vaultwarden | POST | /api/accounts/request-otp | src/api/core/two_factor/protected_actions.rs::request_otp | src/api/core/two_factor/protected_actions.rs:64 | /accounts/request-otp |
| vaultwarden | POST | /api/accounts/verify-otp | src/api/core/two_factor/protected_actions.rs::verify_otp | src/api/core/two_factor/protected_actions.rs:105 | /accounts/verify-otp |
| vaultwarden | POST | /api/two-factor/get-webauthn | src/api/core/two_factor/webauthn.rs::get_webauthn | src/api/core/two_factor/webauthn.rs:127 | /two-factor/get-webauthn |
| vaultwarden | POST | /api/two-factor/get-webauthn-challenge | src/api/core/two_factor/webauthn.rs::generate_webauthn_challenge | src/api/core/two_factor/webauthn.rs:151 | /two-factor/get-webauthn-challenge |
| vaultwarden | POST | /api/two-factor/webauthn | src/api/core/two_factor/webauthn.rs::activate_webauthn | src/api/core/two_factor/webauthn.rs:278 | /two-factor/webauthn |
| vaultwarden | PUT | /api/two-factor/webauthn | src/api/core/two_factor/webauthn.rs::activate_webauthn_put | src/api/core/two_factor/webauthn.rs:326 | /two-factor/webauthn |
| vaultwarden | DELETE | /api/two-factor/webauthn | src/api/core/two_factor/webauthn.rs::delete_webauthn | src/api/core/two_factor/webauthn.rs:338 | /two-factor/webauthn |
| vaultwarden | DELETE | /api/two-factor/webauthn/all | src/api/core/two_factor/webauthn.rs::delete_webauthns | src/api/core/two_factor/webauthn.rs:343 | /two-factor/webauthn/all |
| vaultwarden | POST | /api/two-factor/get-yubikey | src/api/core/two_factor/yubikey.rs::generate_yubikey | src/api/core/two_factor/yubikey.rs:119 | /two-factor/get-yubikey |
| vaultwarden | POST | /api/two-factor/yubikey | src/api/core/two_factor/yubikey.rs::activate_yubikey | src/api/core/two_factor/yubikey.rs:148 | /two-factor/yubikey |
| vaultwarden | PUT | /api/two-factor/yubikey | src/api/core/two_factor/yubikey.rs::activate_yubikey_put | src/api/core/two_factor/yubikey.rs:201 | /two-factor/yubikey |
| vaultwarden | DELETE | /api/two-factor/yubikey | src/api/core/two_factor/yubikey.rs::delete_yubikeys | src/api/core/two_factor/yubikey.rs:206 | /two-factor/yubikey |
| vaultwarden | GET | /api/sync | src/api/core/ciphers.rs::sync | src/api/core/ciphers.rs:127 | /sync |
| vaultwarden | GET | /api/ciphers | src/api/core/ciphers.rs::get_ciphers | src/api/core/ciphers.rs:228 | /ciphers |
| vaultwarden | GET | /api/ciphers/<cipher_id> | src/api/core/ciphers.rs::get_cipher | src/api/core/ciphers.rs:247 | /ciphers/<cipher_id> |
| vaultwarden | GET | /api/ciphers/<cipher_id>/admin | src/api/core/ciphers.rs::get_cipher_admin | src/api/core/ciphers.rs:252 | /ciphers/<cipher_id>/admin |
| vaultwarden | GET | /api/ciphers/<cipher_id>/details | src/api/core/ciphers.rs::get_cipher_details | src/api/core/ciphers.rs:257 | /ciphers/<cipher_id>/details |
| vaultwarden | POST | /api/ciphers/admin | src/api/core/ciphers.rs::post_ciphers_admin | src/api/core/ciphers.rs:470 | /ciphers/admin |
| vaultwarden | POST | /api/ciphers/create | src/api/core/ciphers.rs::post_ciphers_create | src/api/core/ciphers.rs:479 | /ciphers/create |
| vaultwarden | POST | /api/ciphers | src/api/core/ciphers.rs::post_ciphers | src/api/core/ciphers.rs:532 | /ciphers |
| vaultwarden | POST | /api/ciphers/import | src/api/core/ciphers.rs::post_ciphers_import | src/api/core/ciphers.rs:923 | /ciphers/import |
| vaultwarden | PUT | /api/ciphers/<cipher_id>/admin | src/api/core/ciphers.rs::put_cipher_admin | src/api/core/ciphers.rs:979 | /ciphers/<cipher_id>/admin |
| vaultwarden | POST | /api/ciphers/<cipher_id>/admin | src/api/core/ciphers.rs::post_cipher_admin | src/api/core/ciphers.rs:995 | /ciphers/<cipher_id>/admin |
| vaultwarden | POST | /api/ciphers/<cipher_id> | src/api/core/ciphers.rs::post_cipher | src/api/core/ciphers.rs:1006 | /ciphers/<cipher_id> |
| vaultwarden | PUT | /api/ciphers/<cipher_id> | src/api/core/ciphers.rs::put_cipher | src/api/core/ciphers.rs:1017 | /ciphers/<cipher_id> |
| vaultwarden | POST | /api/ciphers/<cipher_id>/partial | src/api/core/ciphers.rs::post_cipher_partial | src/api/core/ciphers.rs:1065 | /ciphers/<cipher_id>/partial |
| vaultwarden | PUT | /api/ciphers/<cipher_id>/partial | src/api/core/ciphers.rs::put_cipher_partial | src/api/core/ciphers.rs:1076 | /ciphers/<cipher_id>/partial |
| vaultwarden | PUT | /api/ciphers/<cipher_id>/collections_v2 | src/api/core/ciphers.rs::put_collections2_update | src/api/core/ciphers.rs:1138 | /ciphers/<cipher_id>/collections_v2 |
| vaultwarden | POST | /api/ciphers/<cipher_id>/collections_v2 | src/api/core/ciphers.rs::post_collections2_update | src/api/core/ciphers.rs:1149 | /ciphers/<cipher_id>/collections_v2 |
| vaultwarden | PUT | /api/ciphers/<cipher_id>/collections | src/api/core/ciphers.rs::put_collections_update | src/api/core/ciphers.rs:1165 | /ciphers/<cipher_id>/collections |
| vaultwarden | POST | /api/ciphers/<cipher_id>/collections | src/api/core/ciphers.rs::post_collections_update | src/api/core/ciphers.rs:1176 | /ciphers/<cipher_id>/collections |
| vaultwarden | PUT | /api/ciphers/<cipher_id>/collections-admin | src/api/core/ciphers.rs::put_collections_admin | src/api/core/ciphers.rs:1187 | /ciphers/<cipher_id>/collections-admin |
| vaultwarden | POST | /api/ciphers/<cipher_id>/collections-admin | src/api/core/ciphers.rs::post_collections_admin | src/api/core/ciphers.rs:1198 | /ciphers/<cipher_id>/collections-admin |
| vaultwarden | PUT | /api/ciphers/<cipher_id>/shared-folders_v2 | src/api/core/ciphers.rs::put_shared_folders2_update | src/api/core/ciphers.rs:1212 | /ciphers/<cipher_id>/shared-folders_v2 |
| vaultwarden | PUT | /api/ciphers/<cipher_id>/shared-folders | src/api/core/ciphers.rs::put_shared_folders_update | src/api/core/ciphers.rs:1225 | /ciphers/<cipher_id>/shared-folders |
| vaultwarden | PUT | /api/ciphers/<cipher_id>/shared-folders-admin | src/api/core/ciphers.rs::put_shared_folders_admin | src/api/core/ciphers.rs:1238 | /ciphers/<cipher_id>/shared-folders-admin |
| vaultwarden | POST | /api/ciphers/<cipher_id>/share | src/api/core/ciphers.rs::post_cipher_share | src/api/core/ciphers.rs:1350 | /ciphers/<cipher_id>/share |
| vaultwarden | PUT | /api/ciphers/<cipher_id>/share | src/api/core/ciphers.rs::put_cipher_share | src/api/core/ciphers.rs:1361 | /ciphers/<cipher_id>/share |
| vaultwarden | PUT | /api/ciphers/share | src/api/core/ciphers.rs::put_cipher_share_selected | src/api/core/ciphers.rs:1435 | /ciphers/share |
| vaultwarden | GET | /api/ciphers/<cipher_id>/attachment/<attachment_id> | src/api/core/ciphers.rs::get_attachment | src/api/core/ciphers.rs:1630 | /ciphers/<cipher_id>/attachment/<attachment_id> |
| vaultwarden | GET | /api/ciphers/<cipher_id>/attachment/<attachment_id>/admin | src/api/core/ciphers.rs::get_attachment_admin | src/api/core/ciphers.rs:1640 | /ciphers/<cipher_id>/attachment/<attachment_id>/admin |
| vaultwarden | POST | /api/ciphers/<cipher_id>/attachment/v2 | src/api/core/ciphers.rs::post_attachment_v2 | src/api/core/ciphers.rs:1742 | /ciphers/<cipher_id>/attachment/v2 |
| vaultwarden | POST | /api/ciphers/<cipher_id>/attachment/<attachment_id> | src/api/core/ciphers.rs::post_attachment_v2_data | src/api/core/ciphers.rs:1933 | /ciphers/<cipher_id>/attachment/<attachment_id> |
| vaultwarden | POST | /api/ciphers/<cipher_id>/attachment | src/api/core/ciphers.rs::post_attachment | src/api/core/ciphers.rs:1969 | /ciphers/<cipher_id>/attachment |
| vaultwarden | POST | /api/ciphers/<cipher_id>/attachment-admin | src/api/core/ciphers.rs::post_attachment_admin | src/api/core/ciphers.rs:1980 | /ciphers/<cipher_id>/attachment-admin |
| vaultwarden | POST | /api/ciphers/<cipher_id>/attachment/<attachment_id>/share | src/api/core/ciphers.rs::post_attachment_share | src/api/core/ciphers.rs:2008 | /ciphers/<cipher_id>/attachment/<attachment_id>/share |
| vaultwarden | POST | /api/ciphers/<cipher_id>/attachment/<attachment_id>/delete-admin | src/api/core/ciphers.rs::delete_attachment_post_admin | src/api/core/ciphers.rs:2021 | /ciphers/<cipher_id>/attachment/<attachment_id>/delete-admin |
| vaultwarden | POST | /api/ciphers/<cipher_id>/attachment/<attachment_id>/delete | src/api/core/ciphers.rs::delete_attachment_post | src/api/core/ciphers.rs:2040 | /ciphers/<cipher_id>/attachment/<attachment_id>/delete |
| vaultwarden | DELETE | /api/ciphers/<cipher_id>/attachment/<attachment_id> | src/api/core/ciphers.rs::delete_attachment | src/api/core/ciphers.rs:2051 | /ciphers/<cipher_id>/attachment/<attachment_id> |
| vaultwarden | DELETE | /api/ciphers/<cipher_id>/attachment/<attachment_id>/admin | src/api/core/ciphers.rs::delete_attachment_admin | src/api/core/ciphers.rs:2062 | /ciphers/<cipher_id>/attachment/<attachment_id>/admin |
| vaultwarden | POST | /api/ciphers/<cipher_id>/delete | src/api/core/ciphers.rs::delete_cipher_post | src/api/core/ciphers.rs:2081 | /ciphers/<cipher_id>/delete |
| vaultwarden | POST | /api/ciphers/<cipher_id>/delete-admin | src/api/core/ciphers.rs::delete_cipher_post_admin | src/api/core/ciphers.rs:2088 | /ciphers/<cipher_id>/delete-admin |
| vaultwarden | PUT | /api/ciphers/<cipher_id>/delete | src/api/core/ciphers.rs::delete_cipher_put | src/api/core/ciphers.rs:2102 | /ciphers/<cipher_id>/delete |
| vaultwarden | PUT | /api/ciphers/<cipher_id>/delete-admin | src/api/core/ciphers.rs::delete_cipher_put_admin | src/api/core/ciphers.rs:2109 | /ciphers/<cipher_id>/delete-admin |
| vaultwarden | DELETE | /api/ciphers/<cipher_id> | src/api/core/ciphers.rs::delete_cipher | src/api/core/ciphers.rs:2123 | /ciphers/<cipher_id> |
| vaultwarden | DELETE | /api/ciphers/<cipher_id>/admin | src/api/core/ciphers.rs::delete_cipher_admin | src/api/core/ciphers.rs:2130 | /ciphers/<cipher_id>/admin |
| vaultwarden | DELETE | /api/ciphers | src/api/core/ciphers.rs::delete_cipher_selected | src/api/core/ciphers.rs:2144 | /ciphers |
| vaultwarden | POST | /api/ciphers/delete | src/api/core/ciphers.rs::delete_cipher_selected_post | src/api/core/ciphers.rs:2155 | /ciphers/delete |
| vaultwarden | PUT | /api/ciphers/delete | src/api/core/ciphers.rs::delete_cipher_selected_put | src/api/core/ciphers.rs:2166 | /ciphers/delete |
| vaultwarden | DELETE | /api/ciphers/admin | src/api/core/ciphers.rs::delete_cipher_selected_admin | src/api/core/ciphers.rs:2177 | /ciphers/admin |
| vaultwarden | POST | /api/ciphers/delete-admin | src/api/core/ciphers.rs::delete_cipher_selected_post_admin | src/api/core/ciphers.rs:2196 | /ciphers/delete-admin |
| vaultwarden | PUT | /api/ciphers/delete-admin | src/api/core/ciphers.rs::delete_cipher_selected_put_admin | src/api/core/ciphers.rs:2215 | /ciphers/delete-admin |
| vaultwarden | PUT | /api/ciphers/<cipher_id>/restore | src/api/core/ciphers.rs::restore_cipher_put | src/api/core/ciphers.rs:2234 | /ciphers/<cipher_id>/restore |
| vaultwarden | PUT | /api/ciphers/<cipher_id>/restore-admin | src/api/core/ciphers.rs::restore_cipher_put_admin | src/api/core/ciphers.rs:2239 | /ciphers/<cipher_id>/restore-admin |
| vaultwarden | PUT | /api/ciphers/restore-admin | src/api/core/ciphers.rs::restore_cipher_selected_admin | src/api/core/ciphers.rs:2244 | /ciphers/restore-admin |
| vaultwarden | PUT | /api/ciphers/restore | src/api/core/ciphers.rs::restore_cipher_selected | src/api/core/ciphers.rs:2254 | /ciphers/restore |
| vaultwarden | POST | /api/ciphers/move | src/api/core/ciphers.rs::move_cipher_selected | src/api/core/ciphers.rs:2272 | /ciphers/move |
| vaultwarden | PUT | /api/ciphers/move | src/api/core/ciphers.rs::move_cipher_selected_put | src/api/core/ciphers.rs:2346 | /ciphers/move |
| vaultwarden | POST | /api/ciphers/purge | src/api/core/ciphers.rs::purge_org_vault | src/api/core/ciphers.rs:2365 | /ciphers/purge |
| vaultwarden | POST | /api/ciphers/purge | src/api/core/ciphers.rs::purge_personal_vault | src/api/core/ciphers.rs:2405 | /ciphers/purge |
| vaultwarden | PUT | /api/ciphers/<cipher_id>/archive | src/api/core/ciphers.rs::archive_cipher_put | src/api/core/ciphers.rs:2431 | /ciphers/<cipher_id>/archive |
| vaultwarden | PUT | /api/ciphers/archive | src/api/core/ciphers.rs::archive_cipher_selected | src/api/core/ciphers.rs:2436 | /ciphers/archive |
| vaultwarden | PUT | /api/ciphers/<cipher_id>/unarchive | src/api/core/ciphers.rs::unarchive_cipher_put | src/api/core/ciphers.rs:2446 | /ciphers/<cipher_id>/unarchive |
| vaultwarden | PUT | /api/ciphers/unarchive | src/api/core/ciphers.rs::unarchive_cipher_selected | src/api/core/ciphers.rs:2451 | /ciphers/unarchive |
| vaultwarden | POST | /api/organizations | src/api/core/organizations.rs::create_organization | src/api/core/organizations.rs:205 | /organizations |
| vaultwarden | DELETE | /api/organizations/<org_id> | src/api/core/organizations.rs::delete_organization | src/api/core/organizations.rs:239 | /organizations/<org_id> |
| vaultwarden | POST | /api/organizations/<org_id>/leave | src/api/core/organizations.rs::leave_organization | src/api/core/organizations.rs:261 | /organizations/<org_id>/leave |
| vaultwarden | GET | /api/organizations/<org_id> | src/api/core/organizations.rs::get_organization | src/api/core/organizations.rs:288 | /organizations/<org_id> |
| vaultwarden | PUT | /api/organizations/<org_id> | src/api/core/organizations.rs::put_organization | src/api/core/organizations.rs:300 | /organizations/<org_id> |
| vaultwarden | GET | /api/collections | src/api/core/organizations.rs::get_user_collections | src/api/core/organizations.rs:347 | /collections |
| vaultwarden | GET | /api/organizations/<identifier>/auto-enroll-status | src/api/core/organizations.rs::get_auto_enroll_status | src/api/core/organizations.rs:363 | /organizations/<identifier>/auto-enroll-status |
| vaultwarden | GET | /api/organizations/<org_id>/collections | src/api/core/organizations.rs::get_org_collections | src/api/core/organizations.rs:390 | /organizations/<org_id>/collections |
| vaultwarden | GET | /api/organizations/<org_id>/collections/details | src/api/core/organizations.rs::get_org_collections_details | src/api/core/organizations.rs:419 | /organizations/<org_id>/collections/details |
| vaultwarden | POST | /api/organizations/<org_id>/collections | src/api/core/organizations.rs::post_organization_collections | src/api/core/organizations.rs:526 | /organizations/<org_id>/collections |
| vaultwarden | POST | /api/organizations/<org_id>/collections/bulk-access | src/api/core/organizations.rs::post_bulk_access_collections | src/api/core/organizations.rs:597 | /organizations/<org_id>/collections/bulk-access |
| vaultwarden | PUT | /api/organizations/<org_id>/collections/<col_id> | src/api/core/organizations.rs::put_organization_collection_update | src/api/core/organizations.rs:695 | /organizations/<org_id>/collections/<col_id> |
| vaultwarden | DELETE | /api/organizations/<org_id>/collections/<col_id> | src/api/core/organizations.rs::delete_organization_collection | src/api/core/organizations.rs:783 | /organizations/<org_id>/collections/<col_id> |
| vaultwarden | DELETE | /api/organizations/<org_id>/collections | src/api/core/organizations.rs::bulk_delete_organization_collections | src/api/core/organizations.rs:799 | /organizations/<org_id>/collections |
| vaultwarden | GET | /api/organizations/<org_id>/collections/<col_id>/details | src/api/core/organizations.rs::get_org_collection_detail | src/api/core/organizations.rs:821 | /organizations/<org_id>/collections/<col_id>/details |
| vaultwarden | GET | /api/organizations/<org_id>/collections/<col_id>/users | src/api/core/organizations.rs::get_collection_users | src/api/core/organizations.rs:891 | /organizations/<org_id>/collections/<col_id>/users |
| vaultwarden | GET | /api/ciphers/organization-details | src/api/core/organizations.rs::get_org_details | src/api/core/organizations.rs:925 | /ciphers/organization-details |
| vaultwarden | GET | /api/ciphers/organization-details/assigned | src/api/core/organizations.rs::get_assigned_org_details | src/api/core/organizations.rs:965 | /ciphers/organization-details/assigned |
| vaultwarden | POST | /api/organizations/domain/sso/verified | src/api/core/organizations.rs::get_org_domain_sso_verified | src/api/core/organizations.rs:999 | /organizations/domain/sso/verified |
| vaultwarden | GET | /api/organizations/<org_id>/users | src/api/core/organizations.rs::get_members | src/api/core/organizations.rs:1022 | /organizations/<org_id>/users |
| vaultwarden | POST | /api/organizations/<org_id>/keys | src/api/core/organizations.rs::post_org_keys | src/api/core/organizations.rs:1063 | /organizations/<org_id>/keys |
| vaultwarden | POST | /api/organizations/<org_id>/users/invite | src/api/core/organizations.rs::send_invite | src/api/core/organizations.rs:1181 | /organizations/<org_id>/users/invite |
| vaultwarden | POST | /api/organizations/<org_id>/users/reinvite | src/api/core/organizations.rs::bulk_reinvite_members | src/api/core/organizations.rs:1345 | /organizations/<org_id>/users/reinvite |
| vaultwarden | POST | /api/organizations/<org_id>/users/<member_id>/reinvite | src/api/core/organizations.rs::reinvite_member | src/api/core/organizations.rs:1383 | /organizations/<org_id>/users/<member_id>/reinvite |
| vaultwarden | POST | /api/organizations/<org_id>/users/<member_id>/accept | src/api/core/organizations.rs::accept_invite | src/api/core/organizations.rs:1446 | /organizations/<org_id>/users/<member_id>/accept |
| vaultwarden | POST | /api/organizations/<org_id>/users/confirm | src/api/core/organizations.rs::bulk_confirm_invite | src/api/core/organizations.rs:1514 | /organizations/<org_id>/users/confirm |
| vaultwarden | POST | /api/organizations/<org_id>/users/<member_id>/confirm | src/api/core/organizations.rs::confirm_invite | src/api/core/organizations.rs:1562 | /organizations/<org_id>/users/<member_id>/confirm |
| vaultwarden | GET | /api/organizations/<org_id>/users/mini-details | src/api/core/organizations.rs::get_org_user_mini_details | src/api/core/organizations.rs:1641 | /organizations/<org_id>/users/mini-details |
| vaultwarden | GET | /api/organizations/<org_id>/users/<member_id> | src/api/core/organizations.rs::get_user | src/api/core/organizations.rs:1666 | /organizations/<org_id>/users/<member_id> |
| vaultwarden | PUT | /api/organizations/<org_id>/users/<member_id> | src/api/core/organizations.rs::edit_member | src/api/core/organizations.rs:1699 | /organizations/<org_id>/users/<member_id> |
| vaultwarden | DELETE | /api/organizations/<org_id>/users | src/api/core/organizations.rs::bulk_delete_member | src/api/core/organizations.rs:1835 | /organizations/<org_id>/users |
| vaultwarden | DELETE | /api/organizations/<org_id>/users/<member_id> | src/api/core/organizations.rs::delete_member | src/api/core/organizations.rs:1874 | /organizations/<org_id>/users/<member_id> |
| vaultwarden | POST | /api/organizations/<org_id>/users/public-keys | src/api/core/organizations.rs::bulk_public_keys | src/api/core/organizations.rs:1940 | /organizations/<org_id>/users/public-keys |
| vaultwarden | POST | /api/ciphers/import-organization | src/api/core/organizations.rs::post_org_import | src/api/core/organizations.rs:2071 | /ciphers/import-organization |
| vaultwarden | POST | /api/ciphers/bulk-collections | src/api/core/organizations.rs::post_bulk_collections | src/api/core/organizations.rs:2278 | /ciphers/bulk-collections |
| vaultwarden | POST | /api/ciphers/bulk-shared-folders | src/api/core/organizations.rs::post_bulk_shared_folders | src/api/core/organizations.rs:2347 | /ciphers/bulk-shared-folders |
| vaultwarden | GET | /api/organizations/<org_id>/policies | src/api/core/organizations.rs::list_policies | src/api/core/organizations.rs:2359 | /organizations/<org_id>/policies |
| vaultwarden | GET | /api/organizations/<org_id>/policies/token | src/api/core/organizations.rs::list_policies_token | src/api/core/organizations.rs:2377 | /organizations/<org_id>/policies/token |
| vaultwarden | GET | /api/organizations/00000000-01DC-01DC-01DC-000000000000/policies/master-password | src/api/core/organizations.rs::get_dummy_master_password_policy | src/api/core/organizations.rs:2408 | /organizations/00000000-01DC-01DC-01DC-000000000000/policies/master-password |
| vaultwarden | GET | /api/organizations/<org_id>/policies/master-password | src/api/core/organizations.rs::get_master_password_policy | src/api/core/organizations.rs:2419 | /organizations/<org_id>/policies/master-password |
| vaultwarden | GET | /api/organizations/<org_id>/policies/<pol_type> | src/api/core/organizations.rs::get_policy | src/api/core/organizations.rs:2434 | /organizations/<org_id>/policies/<pol_type> |
| vaultwarden | PUT | /api/organizations/<org_id>/policies/<pol_type> | src/api/core/organizations.rs::put_policy | src/api/core/organizations.rs:2470 | /organizations/<org_id>/policies/<pol_type> |
| vaultwarden | GET | /api/plans | src/api/core/organizations.rs::get_plans | src/api/core/organizations.rs:2656 | /plans |
| vaultwarden | GET | /api/organizations/<_org_id>/billing/vnext/warnings | src/api/core/organizations.rs::get_billing_warnings | src/api/core/organizations.rs:2684 | /organizations/<_org_id>/billing/vnext/warnings |
| vaultwarden | GET | /api/organizations/<_org_id>/billing/vnext/self-host/metadata | src/api/core/organizations.rs::get_self_host_billing_metadata | src/api/core/organizations.rs:2694 | /organizations/<_org_id>/billing/vnext/self-host/metadata |
| vaultwarden | PUT | /api/organizations/<org_id>/users/<member_id>/revoke | src/api/core/organizations.rs::revoke_member | src/api/core/organizations.rs:2709 | /organizations/<org_id>/users/<member_id>/revoke |
| vaultwarden | PUT | /api/organizations/<org_id>/users/revoke | src/api/core/organizations.rs::bulk_revoke_members | src/api/core/organizations.rs:2719 | /organizations/<org_id>/users/revoke |
| vaultwarden | PUT | /api/organizations/<org_id>/users/<member_id>/restore/vnext | src/api/core/organizations.rs::restore_member_vnext | src/api/core/organizations.rs:2808 | /organizations/<org_id>/users/<member_id>/restore/vnext |
| vaultwarden | PUT | /api/organizations/<org_id>/users/<member_id>/restore | src/api/core/organizations.rs::restore_member | src/api/core/organizations.rs:2820 | /organizations/<org_id>/users/<member_id>/restore |
| vaultwarden | PUT | /api/organizations/<org_id>/users/restore | src/api/core/organizations.rs::bulk_restore_members | src/api/core/organizations.rs:2830 | /organizations/<org_id>/users/restore |
| vaultwarden | GET | /api/organizations/<org_id>/groups | src/api/core/organizations.rs::get_groups | src/api/core/organizations.rs:2990 | /organizations/<org_id>/groups |
| vaultwarden | GET | /api/organizations/<org_id>/groups/details | src/api/core/organizations.rs::get_groups_details | src/api/core/organizations.rs:2995 | /organizations/<org_id>/groups/details |
| vaultwarden | POST | /api/organizations/<org_id>/groups | src/api/core/organizations.rs::post_groups | src/api/core/organizations.rs:3065 | /organizations/<org_id>/groups |
| vaultwarden | PUT | /api/organizations/<org_id>/groups/<group_id> | src/api/core/organizations.rs::put_group | src/api/core/organizations.rs:3098 | /organizations/<org_id>/groups/<group_id> |
| vaultwarden | GET | /api/organizations/<org_id>/groups/<group_id>/details | src/api/core/organizations.rs::get_group_details | src/api/core/organizations.rs:3179 | /organizations/<org_id>/groups/<group_id>/details |
| vaultwarden | DELETE | /api/organizations/<org_id>/groups/<group_id> | src/api/core/organizations.rs::delete_group | src/api/core/organizations.rs:3200 | /organizations/<org_id>/groups/<group_id> |
| vaultwarden | DELETE | /api/organizations/<org_id>/groups | src/api/core/organizations.rs::bulk_delete_groups | src/api/core/organizations.rs:3241 | /organizations/<org_id>/groups |
| vaultwarden | GET | /api/organizations/<org_id>/groups/<group_id> | src/api/core/organizations.rs::get_group | src/api/core/organizations.rs:3263 | /organizations/<org_id>/groups/<group_id> |
| vaultwarden | GET | /api/organizations/<org_id>/groups/<group_id>/users | src/api/core/organizations.rs::get_group_members | src/api/core/organizations.rs:3284 | /organizations/<org_id>/groups/<group_id>/users |
| vaultwarden | GET | /api/organizations/<org_id>/public-key | src/api/core/organizations.rs::get_organization_public_key | src/api/core/organizations.rs:3339 | /organizations/<org_id>/public-key |
| vaultwarden | GET | /api/organizations/<org_id>/keys | src/api/core/organizations.rs::get_organization_keys | src/api/core/organizations.rs:3385 | /organizations/<org_id>/keys |
| vaultwarden | PUT | /api/organizations/<org_id>/users/<member_id>/recover-account | src/api/core/organizations.rs::put_recover_account | src/api/core/organizations.rs:3392 | /organizations/<org_id>/users/<member_id>/recover-account |
| vaultwarden | GET | /api/organizations/<org_id>/users/keys/pending-v2-upgrades | src/api/core/organizations.rs::get_pending_v2_upgrades | src/api/core/organizations.rs:3528 | /organizations/<org_id>/users/keys/pending-v2-upgrades |
| vaultwarden | POST | /api/organizations/<org_id>/users/keys/v2-upgrades | src/api/core/organizations.rs::post_v2_upgrades | src/api/core/organizations.rs:3590 | /organizations/<org_id>/users/keys/v2-upgrades |
| vaultwarden | GET | /api/organizations/<org_id>/private-key | src/api/core/organizations.rs::get_organization_private_key | src/api/core/organizations.rs:3664 | /organizations/<org_id>/private-key |
| vaultwarden | GET | /api/organizations/<org_id>/users/<member_id>/reset-password-details | src/api/core/organizations.rs::get_reset_password_details | src/api/core/organizations.rs:3678 | /organizations/<org_id>/users/<member_id>/reset-password-details |
| vaultwarden | PUT | /api/organizations/<org_id>/users/<user_id>/reset-password-enrollment | src/api/core/organizations.rs::put_reset_password_enrollment | src/api/core/organizations.rs:3766 | /organizations/<org_id>/users/<user_id>/reset-password-enrollment |
| vaultwarden | GET | /api/organizations/<org_id>/export | src/api/core/organizations.rs::get_org_export | src/api/core/organizations.rs:3822 | /organizations/<org_id>/export |
| vaultwarden | POST | /api/organizations/<org_id>/api-key | src/api/core/organizations.rs::post_api_key | src/api/core/organizations.rs:3871 | /organizations/<org_id>/api-key |
| vaultwarden | POST | /api/organizations/<org_id>/rotate-api-key | src/api/core/organizations.rs::rotate_api_key | src/api/core/organizations.rs:3881 | /organizations/<org_id>/rotate-api-key |

## 10. Routes and their callers

| module | method | path | caller | handler |
| --- | --- | --- | --- | --- |
| vaultwarden | POST | /admin | src/static/templates/admin/login.hbs:15 | src/api/admin.rs::post_admin_login |
| vaultwarden | GET | /admin/users/overview | src/static/templates/admin/base.hbs:43 | src/api/admin.rs::users_overview |
| vaultwarden | GET | /admin/diagnostics | src/static/templates/admin/base.hbs:49 | src/api/admin.rs::diagnostics |
| vaultwarden | POST | /admin/users/<user_id>/delete | src/static/scripts/admin_users.js:16 | src/api/admin.rs::delete_user |
| vaultwarden | DELETE | /admin/users/<user_id>/sso | src/static/scripts/admin_users.js:38 | src/api/admin.rs::delete_sso_user |
| vaultwarden | POST | /admin/users/<user_id>/remove-2fa | src/static/scripts/admin_users.js:59 | src/api/admin.rs::remove_2fa |
| vaultwarden | POST | /admin/users/<user_id>/deauth | src/static/scripts/admin_users.js:77 | src/api/admin.rs::deauth_user |
| vaultwarden | POST | /admin/users/<user_id>/disable | src/static/scripts/admin_users.js:95 | src/api/admin.rs::disable_user |
| vaultwarden | POST | /admin/users/<user_id>/enable | src/static/scripts/admin_users.js:113 | src/api/admin.rs::enable_user |
| vaultwarden | POST | /admin/users/update_revision | src/static/scripts/admin_users.js:123 | src/api/admin.rs::update_revision_users |
| vaultwarden | POST | /admin/invite | src/static/scripts/admin_users.js:137 | src/api/admin.rs::invite_user |
| vaultwarden | POST | /admin/users/<user_id>/invite/resend | src/static/scripts/admin_users.js:155 | src/api/admin.rs::resend_user_invite |
| vaultwarden | POST | /admin/users/org_type | src/static/scripts/admin_users.js:223 | src/api/admin.rs::update_membership_type |
| vaultwarden | POST | /admin/organizations/<org_id>/delete | src/static/scripts/admin_organizations.js:21 | src/api/admin.rs::delete_organization |
| vaultwarden | POST | /admin/test/smtp | src/static/scripts/admin_settings.js:21 | src/api/admin.rs::test_smtp |
| vaultwarden | POST | /admin/config | src/static/scripts/admin_settings.js:47 | src/api/admin.rs::post_config |
| vaultwarden | POST | /admin/config/delete | src/static/scripts/admin_settings.js:63 | src/api/admin.rs::delete_config |
| vaultwarden | POST | /admin/config/backup_db | src/static/scripts/admin_settings.js:75 | src/api/admin.rs::backup_db |
| vaultwarden | GET | /admin/diagnostics/config | src/static/scripts/admin_diagnostics.js:124 | src/api/admin.rs::get_diagnostics_config |
| vaultwarden | GET | /api/config | src/static/scripts/admin_diagnostics.js:303 | src/api/core/mod.rs::config |
| vaultwarden | GET | /admin/diagnostics/http | src/static/scripts/admin_diagnostics.js:306 | src/api/admin.rs::get_diagnostics_http |
| vaultwarden | GET | /notifications/anonymous-hub | src/static/scripts/admin_diagnostics.js:395 | src/api/notifications.rs::anonymous_websockets_hub |
| vaultwarden | GET | /alive | docker/healthcheck.sh:65 | src/api/web.rs::alive |
| vaultwarden | GET | /alive | tools/sdk-live-tests/run.sh:82 | src/api/web.rs::alive |
| vaultwarden | GET | /alive | tools/sdk-live-tests/run.sh:69 | src/api/web.rs::alive |
| vaultwarden | GET | /admin | src/static/templates/admin/base.hbs:31 | src/api/admin.rs::admin_page |
| vaultwarden | GET | /admin | src/static/templates/admin/base.hbs:40 | src/api/admin.rs::admin_page |
| vaultwarden | GET | /admin/organizations/overview | src/static/templates/admin/base.hbs:46 | src/api/admin.rs::organizations_overview |
| vaultwarden | GET | /admin/logout | src/static/templates/admin/base.hbs:109 | src/api/admin.rs::logout |
| scenarios | GET | /admin | playwright/tests/setups/admin.ts:8 | src/api/admin.rs::admin_page_login |
| scenarios | GET | / | playwright/global-utils.ts:237 | src/api/web.rs::web_index |
| scenarios | GET | / | playwright/tests/sso_login.spec.ts:31 | src/api/web.rs::web_index |
| scenarios | GET | / | playwright/tests/sso_login.spec.ts:60 | src/api/web.rs::web_index |
| scenarios | GET | / | playwright/tests/sso_login.spec.ts:76 | src/api/web.rs::web_index |
| scenarios | GET | / | playwright/tests/sso_organization.spec.ts:67 | src/api/web.rs::web_index |
| vaultwarden | GET | /vw_static/<filename> | src/static/templates/admin/base.hbs:7 | src/api/web.rs::static_files |
| vaultwarden | GET | /vw_static/<filename> | src/static/templates/admin/base.hbs:9 | src/api/web.rs::static_files |
| vaultwarden | GET | /vw_static/<filename> | src/static/templates/admin/base.hbs:10 | src/api/web.rs::static_files |
| vaultwarden | GET | /vw_static/<filename> | src/static/templates/admin/base.hbs:11 | src/api/web.rs::static_files |
| vaultwarden | GET | /vw_static/<filename> | src/static/templates/admin/base.hbs:31 | src/api/web.rs::static_files |
| vaultwarden | GET | /vw_static/<filename> | src/static/templates/admin/base.hbs:119 | src/api/web.rs::static_files |
| vaultwarden | GET | /vw_static/<filename> | src/static/templates/admin/settings.hbs:156 | src/api/web.rs::static_files |
| vaultwarden | GET | /vw_static/<filename> | src/static/templates/admin/diagnostics.hbs:270 | src/api/web.rs::static_files |
| vaultwarden | GET | /vw_static/<filename> | src/static/templates/admin/users.hbs:160 | src/api/web.rs::static_files |
| vaultwarden | GET | /vw_static/<filename> | src/static/templates/admin/users.hbs:161 | src/api/web.rs::static_files |
| vaultwarden | GET | /vw_static/<filename> | src/static/templates/admin/users.hbs:162 | src/api/web.rs::static_files |
| vaultwarden | GET | /vw_static/<filename> | src/static/templates/admin/users.hbs:163 | src/api/web.rs::static_files |
| vaultwarden | GET | /vw_static/<filename> | src/static/templates/admin/organizations.hbs:61 | src/api/web.rs::static_files |
| vaultwarden | GET | /vw_static/<filename> | src/static/templates/admin/organizations.hbs:62 | src/api/web.rs::static_files |
| vaultwarden | GET | /vw_static/<filename> | src/static/templates/admin/organizations.hbs:63 | src/api/web.rs::static_files |
| vaultwarden | GET | /vw_static/<filename> | src/static/templates/admin/organizations.hbs:64 | src/api/web.rs::static_files |
| vaultwarden | GET | /vw_static/<filename> | src/static/templates/404.hbs:7 | src/api/web.rs::static_files |
| vaultwarden | GET | /vw_static/<filename> | src/static/templates/404.hbs:9 | src/api/web.rs::static_files |
| vaultwarden | GET | /vw_static/<filename> | src/static/templates/404.hbs:10 | src/api/web.rs::static_files |
| vaultwarden | GET | /vw_static/<filename> | src/static/templates/404.hbs:17 | src/api/web.rs::static_files |
| vaultwarden | GET | /vw_static/<filename> | src/static/templates/404.hbs:32 | src/api/web.rs::static_files |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| bitwarden | token from the Bitwarden identity service for the push relay | src/api/push.rs:62 |
| bitwarden | push relay device registration | src/api/push.rs:119 |
| bitwarden | push relay device removal | src/api/push.rs:149 |
| bitwarden | push relay notification | src/api/push.rs:293 |
| github | HEAD of the repository page, reachability check | src/api/admin.rs:692 |
| github | latest Vaultwarden release | src/api/admin.rs:712 |
| github | latest commit of main | src/api/admin.rs:719 |
| github | latest Web Vault build release | src/api/admin.rs:731 |
| Have I Been Pwned | breached account lookup | src/api/core/mod.rs:160 |
| Duo Security | Duo API request | src/api/core/two_factor/duo.rs:182 |
| Duo Security | Duo Universal Prompt health check | src/api/core/two_factor/duo_oidc.rs:161 |
| Duo Security | Duo Universal Prompt token exchange | src/api/core/two_factor/duo_oidc.rs:262 |
| YubiCloud | YubiKey OTP validation | src/api/core/two_factor/yubikey.rs:49 |
| OpenID Connect provider | OIDC discovery | src/sso_client.rs:121 |
| OpenID Connect provider | authorization code exchange | src/sso.rs:282 |
| OpenID Connect provider | userinfo request | src/sso.rs:285 |
| Websites of saved logins | page and favicon download | src/api/icons.rs:397 |
| Mail server | SMTP delivery | src/mail.rs:702 |
| Mail server | delivery through the sendmail command | src/mail.rs:686 |
| aws.s3 | S3 operator for s3:// folder settings | src/storage.rs:220 |
| docker-hub | release image build and push with buildx bake | .github/workflows/release.yml:188 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| database/users | SQL table (Diesel) | src/db/schema.rs:190 | entità | src/db/models/user.rs:452, src/api/core/accounts.rs:687, src/api/admin.rs:338, src/api/test_seeder.rs:366 | src/api/identity.rs:414, src/api/admin.rs:380, src/api/core/two_factor/mod.rs:238 |
| database/user_signature_key_pairs | SQL table (Diesel) | src/db/schema.rs:231 | entità | src/db/models/user_signature_key_pair.rs:90 |  |
| database/devices | SQL table (Diesel) | src/db/schema.rs:47 | entità | src/db/models/device.rs:143, src/api/identity.rs:724 |  |
| database/ciphers | SQL table (Diesel) | src/db/schema.rs:12 | entità | src/api/core/ciphers.rs:743, src/api/core/ciphers.rs:115 | src/api/core/ciphers.rs:132, src/api/core/emergency_access.rs:597 |
| database/ciphers_collections | SQL join table | src/db/schema.rs:31 | entità | src/db/models/collection.rs:919 |  |
| database/favorites | SQL join table | src/db/schema.rs:84 | entità | src/db/models/favorite.rs:45 |  |
| database/folders_ciphers | SQL join table | src/db/schema.rs:101 | entità | src/db/models/folder.rs:140 |  |
| database/archives | SQL join table | src/db/schema.rs:377 | entità | src/db/models/archive.rs:45 |  |
| database/attachments | SQL table (Diesel) | src/db/schema.rs:2 | entità | src/api/core/ciphers.rs:1778 |  |
| database/folders | SQL table (Diesel) | src/db/schema.rs:91 | entità | src/db/models/folder.rs:75, src/api/core/folders.rs:53 | src/api/core/ciphers.rs:160 |
| database/collections | SQL table (Diesel) | src/db/schema.rs:38 | entità | src/api/core/organizations.rs:234 | src/api/core/ciphers.rs:153 |
| database/users_collections | SQL join table | src/db/schema.rs:243 | entità | src/db/models/collection.rs:762 |  |
| database/collections_groups | SQL join table | src/db/schema.rs:347 | entità | src/db/models/group.rs:315 |  |
| database/organizations | SQL table (Diesel) | src/db/schema.rs:125 | entità | src/db/models/organization.rs:687, src/api/core/organizations.rs:232 |  |
| database/organization_api_key | SQL table (Diesel) | src/db/schema.rs:279 | entità | src/db/models/organization.rs:1587 |  |
| database/users_organizations | SQL table (Diesel) | src/db/schema.rs:253 | entità | src/db/models/organization.rs:1028, src/api/core/organizations.rs:1273, src/api/core/public.rs:120 |  |
| database/groups | SQL table (Diesel) | src/db/schema.rs:328 | entità | src/db/models/group.rs:161, src/api/core/public.rs:145 | src/api/core/public.rs:141 |
| database/groups_users | SQL join table | src/db/schema.rs:340 | entità | src/db/models/group.rs:467 |  |
| database/org_policies | SQL table (Diesel) | src/db/schema.rs:114 | entità | src/db/models/org_policy.rs:135 | src/api/core/ciphers.rs:166 |
| database/invitations | SQL table (Diesel) | src/db/schema.rs:108 | entità | src/api/core/organizations.rs:1240, src/api/core/emergency_access.rs:244, src/api/core/public.rs:97 | src/api/core/accounts.rs:630 |
| database/sends | SQL table (Diesel) | src/db/schema.rs:135 | entità | src/db/models/send.rs:204, src/api/core/sends.rs:220, src/api/core/sends.rs:64 | src/api/core/ciphers.rs:163, src/api/core/sends.rs:63 |
| database/twofactor | SQL table (Diesel) | src/db/schema.rs:159 | entità | src/api/core/two_factor/authenticator.rs:150, src/api/core/two_factor/email.rs:208, src/api/core/two_factor/duo.rs:125 |  |
| database/twofactor_incomplete | SQL table (Diesel) | src/db/schema.rs:170 | entità | src/api/identity.rs:981 | src/api/core/two_factor/mod.rs:236 |
| database/twofactor_duo_ctx | SQL table (Diesel) | src/db/schema.rs:181 | entità | src/db/models/two_factor_duo_context.rs:38, src/api/core/two_factor/duo_oidc.rs:404, src/api/core/two_factor/duo_oidc.rs:344 |  |
| database/emergency_access | SQL table (Diesel) | src/db/schema.rs:311 | entità | src/db/models/emergency_access.rs:162, src/api/core/emergency_access.rs:271, src/api/core/emergency_access.rs:858 | src/api/core/emergency_access.rs:819, src/api/core/emergency_access.rs:893 |
| database/event | SQL table (Diesel) | src/db/schema.rs:62 | entità | src/db/models/event.rs:229, src/api/core/events.rs:446 |  |
| database/auth_requests | SQL table (Diesel) | src/db/schema.rs:357 | entità | src/db/models/auth_request.rs:104, src/api/core/accounts.rs:2655 |  |
| database/sso_auth | SQL table (Diesel) | src/db/schema.rs:289 | entità | src/db/models/sso_auth.rs:87, src/sso.rs:213 |  |
| database/sso_users | SQL table (Diesel) | src/db/schema.rs:304 | entità | src/sso.rs:342 | src/api/identity.rs:226 |
| database/webauthn_credentials | SQL table (Diesel) | src/db/schema.rs:385 | entità | src/db/models/webauthn_credential.rs:140 |  |
| files/attachments | folder or S3 prefix (opendal) | src/config.rs:565 | filesystem | src/api/core/ciphers.rs:1893 | src/api/web.rs:237 |
| files/sends | folder or S3 prefix (opendal) | src/config.rs:567 | filesystem | src/api/core/sends.rs:380 |  |
| files/icon_cache | cache folder or S3 prefix (opendal) | src/config.rs:563 | filesystem | src/api/icons.rs:546 | src/api/icons.rs:177 |
| files/rsa_key | PEM file (opendal) | src/config.rs:573 | filesystem | src/auth.rs:96 | src/auth.rs:84 |
| files/config.json | JSON file (opendal) | src/config.rs:32 | filesystem | src/config.rs:1681, src/config.rs:1753 | src/config.rs:276 |
| files/web_vault | static files folder | src/config.rs:575, docker/Dockerfile.debian:198 | filesystem |  | src/api/web.rs:225, src/main.rs:530 |
| files/sqlite_backup | SQLite file | src/db/mod.rs:448 | filesystem | src/db/mod.rs:453 |  |
| files/data_folder | folder or S3 prefix (opendal) | src/config.rs:559 | filesystem |  |  |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| src/config.rs:227 | ENV_FILE | src/config.rs:227, docker/healthcheck.sh:7 |
| src/config.rs:559 | DATA_FOLDER | src/config.rs:264, docker/healthcheck.sh:5 |
| src/config.rs:561 | DATABASE_URL | src/config.rs:264 |
| src/config.rs:563 | ICON_CACHE_FOLDER | src/config.rs:264 |
| src/config.rs:565 | ATTACHMENTS_FOLDER | src/config.rs:264 |
| src/config.rs:567 | SENDS_FOLDER | src/config.rs:264 |
| src/config.rs:569 | TMP_FOLDER | src/config.rs:264 |
| src/config.rs:571 | TEMPLATES_FOLDER | src/config.rs:264 |
| src/config.rs:573 | RSA_KEY_FILENAME | src/config.rs:264 |
| src/config.rs:575 | WEB_VAULT_FOLDER | src/config.rs:264 |
| src/config.rs:579 | ENABLE_WEBSOCKET | src/config.rs:264 |
| src/config.rs:583 | PUSH_ENABLED | src/config.rs:264 |
| src/config.rs:585 | PUSH_RELAY_URI | src/config.rs:264 |
| src/config.rs:587 | PUSH_IDENTITY_URI | src/config.rs:264 |
| src/config.rs:589 | PUSH_INSTALLATION_ID | src/config.rs:264 |
| src/config.rs:591 | PUSH_INSTALLATION_KEY | src/config.rs:264 |
| src/config.rs:596 | JOB_POLL_INTERVAL_MS | src/config.rs:264 |
| src/config.rs:599 | SEND_PURGE_SCHEDULE | src/config.rs:264 |
| src/config.rs:602 | TRASH_PURGE_SCHEDULE | src/config.rs:264 |
| src/config.rs:605 | INCOMPLETE_2FA_SCHEDULE | src/config.rs:264 |
| src/config.rs:608 | EMERGENCY_NOTIFICATION_REMINDER_SCHEDULE | src/config.rs:264 |
| src/config.rs:611 | EMERGENCY_REQUEST_TIMEOUT_SCHEDULE | src/config.rs:264 |
| src/config.rs:614 | EVENT_CLEANUP_SCHEDULE | src/config.rs:264 |
| src/config.rs:617 | AUTH_REQUEST_PURGE_SCHEDULE | src/config.rs:264 |
| src/config.rs:620 | DUO_CONTEXT_PURGE_SCHEDULE | src/config.rs:264 |
| src/config.rs:623 | PURGE_INCOMPLETE_SSO_AUTH | src/config.rs:264 |
| src/config.rs:630 | DOMAIN | src/config.rs:264 |
| src/config.rs:632 | DOMAIN_SET | src/config.rs:264 |
| src/config.rs:634 | DOMAIN_ORIGIN | src/config.rs:264 |
| src/config.rs:636 | DOMAIN_PATH | src/config.rs:264 |
| src/config.rs:638 | WEB_VAULT_ENABLED | src/config.rs:264 |
| src/config.rs:642 | SENDS_ALLOWED | src/config.rs:264 |
| src/config.rs:645 | FILL_ASSIST_RULES_URL | src/config.rs:264 |
| src/config.rs:648 | HIBP_API_KEY | src/config.rs:264 |
| src/config.rs:651 | USER_ATTACHMENT_LIMIT | src/config.rs:264 |
| src/config.rs:653 | ORG_ATTACHMENT_LIMIT | src/config.rs:264 |
| src/config.rs:655 | USER_SEND_LIMIT | src/config.rs:264 |
| src/config.rs:660 | TRASH_AUTO_DELETE_DAYS | src/config.rs:264 |
| src/config.rs:667 | INCOMPLETE_2FA_TIME_LIMIT | src/config.rs:264 |
| src/config.rs:673 | DISABLE_ICON_DOWNLOAD | src/config.rs:264 |
| src/config.rs:675 | SIGNUPS_ALLOWED | src/config.rs:264 |
| src/config.rs:678 | SIGNUPS_VERIFY | src/config.rs:264 |
| src/config.rs:680 | SIGNUPS_VERIFY_RESEND_TIME | src/config.rs:264 |
| src/config.rs:682 | SIGNUPS_VERIFY_RESEND_LIMIT | src/config.rs:264 |
| src/config.rs:684 | SIGNUPS_DOMAINS_WHITELIST | src/config.rs:264 |
| src/config.rs:686 | ORG_EVENTS_ENABLED | src/config.rs:264 |
| src/config.rs:689 | ORG_CREATION_USERS | src/config.rs:264 |
| src/config.rs:691 | INVITATIONS_ALLOWED | src/config.rs:264 |
| src/config.rs:694 | INVITATION_EXPIRATION_HOURS | src/config.rs:264 |
| src/config.rs:696 | EMERGENCY_ACCESS_ALLOWED | src/config.rs:264 |
| src/config.rs:698 | EMAIL_CHANGE_ALLOWED | src/config.rs:264 |
| src/config.rs:701 | PASSWORD_ITERATIONS | src/config.rs:264 |
| src/config.rs:703 | PASSWORD_HINTS_ALLOWED | src/config.rs:264 |
| src/config.rs:707 | SHOW_PASSWORD_HINT | src/config.rs:264 |
| src/config.rs:710 | ADMIN_TOKEN | src/config.rs:264 |
| src/config.rs:713 | INVITATION_ORG_NAME | src/config.rs:264 |
| src/config.rs:716 | EVENTS_DAYS_RETAIN | src/config.rs:264 |
| src/config.rs:721 | CLIENT_SUPPRESS_ONBOARDING | src/config.rs:264 |
| src/config.rs:723 | CLIENT_KDF_ITER | src/config.rs:264 |
| src/config.rs:730 | IP_HEADER | src/config.rs:264 |
| src/config.rs:740 | IP_HEADER_TRUSTED_PROXIES | src/config.rs:264 |
| src/config.rs:747 | ICON_SERVICE | src/config.rs:264 |
| src/config.rs:757 | ICON_REDIRECT_CODE | src/config.rs:264 |
| src/config.rs:759 | ICON_CACHE_TTL | src/config.rs:264 |
| src/config.rs:761 | ICON_CACHE_NEGTTL | src/config.rs:264 |
| src/config.rs:763 | ICON_DOWNLOAD_TIMEOUT | src/config.rs:264 |
| src/config.rs:766 | ICON_BLACKLIST_REGEX | src/config.rs:264 |
| src/config.rs:768 | ICON_BLACKLIST_NON_GLOBAL_IPS | src/config.rs:264 |
| src/config.rs:772 | HTTP_REQUEST_BLOCK_REGEX | src/config.rs:264 |
| src/config.rs:776 | HTTP_REQUEST_BLOCK_NON_GLOBAL_IPS | src/config.rs:264 |
| src/config.rs:780 | DISABLE_2FA_REMEMBER | src/config.rs:264 |
| src/config.rs:782 | TWO_FACTOR_REMEMBER_DAYS | src/config.rs:264 |
| src/config.rs:785 | WEBAUTHN_2FA_PREFER_USER_VERIFICATION | src/config.rs:264 |
| src/config.rs:789 | AUTHENTICATOR_DISABLE_TIME_DRIFT | src/config.rs:264 |
| src/config.rs:794 | PASSKEY_LOGIN_EXTRA_ORIGINS | src/config.rs:264 |
| src/config.rs:797 | EXPERIMENTAL_CLIENT_FEATURE_FLAGS | src/config.rs:264 |
| src/config.rs:801 | REQUIRE_DEVICE_EMAIL | src/config.rs:264 |
| src/config.rs:805 | RELOAD_TEMPLATES | src/config.rs:264 |
| src/config.rs:807 | EXTENDED_LOGGING | src/config.rs:264 |
| src/config.rs:809 | LOG_TIMESTAMP_FORMAT | src/config.rs:264 |
| src/config.rs:811 | USE_SYSLOG | src/config.rs:264 |
| src/config.rs:813 | LOG_FILE | src/config.rs:264 |
| src/config.rs:816 | LOG_LEVEL | src/config.rs:264 |
| src/config.rs:820 | ENABLE_DB_WAL | src/config.rs:264 |
| src/config.rs:823 | DB_CONNECTION_RETRIES | src/config.rs:264 |
| src/config.rs:826 | DATABASE_TIMEOUT | src/config.rs:264 |
| src/config.rs:829 | DATABASE_IDLE_TIMEOUT | src/config.rs:264 |
| src/config.rs:832 | DATABASE_MAX_CONNS | src/config.rs:264 |
| src/config.rs:835 | DATABASE_MIN_CONNS | src/config.rs:264 |
| src/config.rs:838 | DATABASE_CONN_INIT | src/config.rs:264 |
| src/config.rs:841 | DISABLE_ADMIN_TOKEN | src/config.rs:264 |
| src/config.rs:844 | ALLOWED_IFRAME_ANCESTORS | src/config.rs:264 |
| src/config.rs:847 | ALLOWED_CONNECT_SRC | src/config.rs:264 |
| src/config.rs:850 | LOGIN_RATELIMIT_SECONDS | src/config.rs:264 |
| src/config.rs:852 | LOGIN_RATELIMIT_MAX_BURST | src/config.rs:264 |
| src/config.rs:855 | UNAUTHENTICATED_RATELIMIT_SECONDS | src/config.rs:264 |
| src/config.rs:857 | UNAUTHENTICATED_RATELIMIT_MAX_BURST | src/config.rs:264 |
| src/config.rs:860 | ADMIN_RATELIMIT_SECONDS | src/config.rs:264 |
| src/config.rs:862 | ADMIN_RATELIMIT_MAX_BURST | src/config.rs:264 |
| src/config.rs:865 | ADMIN_SESSION_LIFETIME | src/config.rs:264 |
| src/config.rs:868 | ORG_GROUPS_ENABLED | src/config.rs:264 |
| src/config.rs:872 | EXPERIMENTAL_CUSTOM_ROLES | src/config.rs:264 |
| src/config.rs:876 | INCREASE_NOTE_SIZE_LIMIT | src/config.rs:264 |
| src/config.rs:883 | ENFORCE_SINGLE_ORG_WITH_RESET_PW_POLICY | src/config.rs:264 |
| src/config.rs:887 | DNS_PREFER_IPV6 | src/config.rs:264, src/http_client.rs:69 |
| src/config.rs:893 | SSO_ENABLED | src/config.rs:264 |
| src/config.rs:895 | SSO_ONLY | src/config.rs:264 |
| src/config.rs:897 | SSO_SIGNUPS_ALLOWED | src/config.rs:264 |
| src/config.rs:899 | SSO_SIGNUPS_MATCH_EMAIL | src/config.rs:264 |
| src/config.rs:901 | SSO_ALLOW_UNKNOWN_EMAIL_VERIFICATION | src/config.rs:264 |
| src/config.rs:903 | SSO_CLIENT_ID | src/config.rs:264 |
| src/config.rs:905 | SSO_CLIENT_SECRET | src/config.rs:264 |
| src/config.rs:907 | SSO_AUTHORITY | src/config.rs:264 |
| src/config.rs:909 | SSO_SCOPES | src/config.rs:264 |
| src/config.rs:911 | SSO_AUTHORIZE_EXTRA_PARAMS | src/config.rs:264 |
| src/config.rs:913 | SSO_PKCE | src/config.rs:264 |
| src/config.rs:915 | SSO_AUDIENCE_TRUSTED | src/config.rs:264 |
| src/config.rs:919 | SSO_MASTER_PASSWORD_POLICY | src/config.rs:264 |
| src/config.rs:921 | SSO_AUTH_ONLY_NOT_SESSION | src/config.rs:264 |
| src/config.rs:923 | SSO_CLIENT_CACHE_EXPIRATION | src/config.rs:264 |
| src/config.rs:925 | SSO_DEBUG_TOKENS | src/config.rs:264 |
| src/config.rs:931 | _ENABLE_YUBICO | src/config.rs:264 |
| src/config.rs:933 | YUBICO_CLIENT_ID | src/config.rs:264 |
| src/config.rs:935 | YUBICO_SECRET_KEY | src/config.rs:264 |
| src/config.rs:937 | YUBICO_SERVER | src/config.rs:264 |
| src/config.rs:943 | _ENABLE_DUO | src/config.rs:264 |
| src/config.rs:945 | DUO_IKEY | src/config.rs:264 |
| src/config.rs:947 | DUO_SKEY | src/config.rs:264 |
| src/config.rs:949 | DUO_HOST | src/config.rs:264 |
| src/config.rs:955 | _ENABLE_SMTP | src/config.rs:264 |
| src/config.rs:957 | USE_SENDMAIL | src/config.rs:264 |
| src/config.rs:959 | SENDMAIL_COMMAND | src/config.rs:264 |
| src/config.rs:961 | SMTP_HOST | src/config.rs:264 |
| src/config.rs:963 | SMTP_SSL | src/config.rs:264 |
| src/config.rs:965 | SMTP_EXPLICIT_TLS | src/config.rs:264 |
| src/config.rs:967 | SMTP_SECURITY | src/config.rs:264 |
| src/config.rs:969 | SMTP_PORT | src/config.rs:264 |
| src/config.rs:971 | SMTP_FROM | src/config.rs:264 |
| src/config.rs:973 | SMTP_FROM_NAME | src/config.rs:264 |
| src/config.rs:975 | SMTP_USERNAME | src/config.rs:264 |
| src/config.rs:977 | SMTP_PASSWORD | src/config.rs:264 |
| src/config.rs:979 | SMTP_AUTH_MECHANISM | src/config.rs:264 |
| src/config.rs:981 | SMTP_TIMEOUT | src/config.rs:264 |
| src/config.rs:983 | HELO_NAME | src/config.rs:264 |
| src/config.rs:985 | SMTP_EMBED_IMAGES | src/config.rs:264 |
| src/config.rs:989 | SMTP_DEBUG | src/config.rs:264 |
| src/config.rs:991 | SMTP_ACCEPT_INVALID_CERTS | src/config.rs:264 |
| src/config.rs:993 | SMTP_ACCEPT_INVALID_HOSTNAMES | src/config.rs:264 |
| src/config.rs:999 | _ENABLE_EMAIL_2FA | src/config.rs:264 |
| src/config.rs:1001 | EMAIL_TOKEN_SIZE | src/config.rs:264 |
| src/config.rs:1003 | EMAIL_EXPIRATION_TIME | src/config.rs:264 |
| src/config.rs:1005 | EMAIL_ATTEMPTS_LIMIT | src/config.rs:264 |
| src/config.rs:1007 | EMAIL_2FA_ENFORCE_ON_VERIFIED_INVITE | src/config.rs:264 |
| src/config.rs:1009 | EMAIL_2FA_AUTO_FALLBACK | src/config.rs:264 |
| src/util.rs:542 | TZ | src/util.rs:542 |
| src/auth.rs:613 | ROCKET_TLS | src/auth.rs:613, src/main.rs:556 |
| docker/Dockerfile.debian:173 | ROCKET_ADDRESS | src/main.rs:556 |
| docker/Dockerfile.debian:174 | ROCKET_PORT | src/main.rs:556, docker/healthcheck.sh:6 |
| docker/Dockerfile.debian:172 | ROCKET_PROFILE | src/main.rs:556 |
| src/main.rs:478 | I_REALLY_WANT_VOLATILE_STORAGE | src/main.rs:478 |
| src/api/test_seeder.rs:70 | TEST_SEEDER_USERNAME | src/api/test_seeder.rs:70 |
| src/api/test_seeder.rs:70 | TEST_SEEDER_PASSWORD | src/api/test_seeder.rs:70 |
| docker/start.sh:3 | UMASK | docker/start.sh:3 |
| src/config.rs:32 | config.json | src/config.rs:276 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | runner | scope | needs | note | in_daodan | shell | port | port_in | configured_in | surface | targets | whole_system | env | from_docs | also_in | interactive |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | vaultwarden |  |  | . | cargo, test, --profile, ci, --features, sqlite,mysql,postgresql,enable_mimalloc,s3,unsafe_test_mode | ci | dichiarato | .github/workflows/build.yml:152 | cargo test --profile ci --features sqlite,mysql,postgresql,enable_mimalloc,s3,unsafe_test_mode | Runs the unit tests with every backend, S3, mimalloc and the test seeder compiled in | cargo test | unit | `{"tools": [{"name": "rust 1.100.0", "at": "rust-toolchain.toml:2"}], "env": [{"name": "RUSTFLAGS", "at": ".github/workflows/build.yml:49"}]}` | The tests are #[cfg(test)] modules inside src/; no database server is started by the job | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | vaultwarden |  |  | . | cargo, test, --profile, ci, --features, sqlite,mysql,postgresql | ci | dichiarato | .github/workflows/build.yml:158 | cargo test --profile ci --features sqlite,mysql,postgresql | Runs the unit tests with the three database backends | cargo test | unit | `{"env": [{"name": "RUSTFLAGS", "at": ".github/workflows/build.yml:49"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | vaultwarden |  |  | . | cargo, test, --profile, ci, --features, sqlite | ci | dichiarato | .github/workflows/build.yml:164 | cargo test --profile ci --features sqlite | Runs the unit tests with SQLite only | cargo test | unit | `{"env": [{"name": "RUSTFLAGS", "at": ".github/workflows/build.yml:49"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | vaultwarden |  |  | . | cargo, test, --profile, ci, --features, mysql | ci | dichiarato | .github/workflows/build.yml:170 | cargo test --profile ci --features mysql | Runs the unit tests with MySQL only | cargo test | unit | `{"env": [{"name": "RUSTFLAGS", "at": ".github/workflows/build.yml:49"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | vaultwarden |  |  | . | cargo, test, --profile, ci, --features, postgresql | ci | dichiarato | .github/workflows/build.yml:176 | cargo test --profile ci --features postgresql | Runs the unit tests with PostgreSQL only | cargo test | unit | `{"env": [{"name": "RUSTFLAGS", "at": ".github/workflows/build.yml:49"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | vaultwarden |  |  | . | tools/sdk-live-tests/run.sh, ${args[@]} | ci | dichiarato | .github/workflows/sdk-live-tests.yml:164 | tools/sdk-live-tests/run.sh "${args[@]}" | Builds the server with unsafe_test_mode, starts it on an empty SQLite database and runs the SDK's live end-to-end tests against it | vitest | integration | `{"tools": [{"name": "node >= 22.12, curl, python3", "at": "tools/sdk-live-tests/run.sh:19"}], "files": [{"name": "a checkout of bitwarden/sdk-internal (--sdk-dir)", "at": "tools/sdk-live-tests/run.sh:4"}], "env": [{"name": "BW_LIVE_CLIENT_VERSION", "at": "tools/sdk-live-tests/run.sh:32"}]}` | The port is chosen inside run.sh at line 26; the tests themselves live in the external sdk-internal repository | not measured | yes | 8099 | tools/sdk-live-tests/run.sh:26 |  |  |  |  |  |  |  |  |
| tests | scenarios | Web Vault |  | playwright | npx, playwright, test | project | dichiarato | playwright/compose/playwright/Dockerfile:37 | ENTRYPOINT ["/usr/local/bin/npx", "playwright"] | Runs the Playwright scenarios in Firefox against the Web Vault and the admin panel, one project per database and SSO variant | playwright | ui | `{"services": [{"name": "Vaultwarden container with a Web Vault", "at": "playwright/docker-compose.yml:14"}, {"name": "Maildev", "at": "playwright/docker-compose.yml:101"}], "env": [{"name": "DOMAIN", "at": "playwright/playwright.config.ts:39"}, {"name": "TEST_USER", "at": "playwright/global-utils.ts:19"}, {"name": "TEST_USER_PASSWORD", "at": "playwright/global-utils.ts:20"}, {"name": "ADMIN_TOKEN", "at": "playwright/tests/setups/admin.ts:9"}]}` | The image's ENTRYPOINT is npx playwright and its CMD is test (Dockerfile:38); the specs also drive the admin panel (tests/setups/admin.ts); Image WORKDIR /playwright (playwright/compose/playwright/Dockerfile:26) | not measured |  |  |  | playwright/playwright.config.ts:39 | web | vaultwarden |  |  |  |  |  |
| tests | scenarios | Admin panel |  | playwright | npx, playwright, test | project | dichiarato | playwright/compose/playwright/Dockerfile:37 | ENTRYPOINT ["/usr/local/bin/npx", "playwright"] | The same Playwright run drives the admin panel (tests/setups/admin.ts, used by sso_login.smtp.spec.ts:52) | playwright | ui | `{"env": [{"name": "ADMIN_TOKEN", "at": "playwright/tests/setups/admin.ts:9"}]}` | One command, listed once per interface it tests; Image WORKDIR /playwright (playwright/compose/playwright/Dockerfile:26) | not measured |  |  |  | playwright/playwright.config.ts:39 | web | vaultwarden |  |  |  |  |  |
| tests |  | Web Vault |  | playwright | docker, compose, --profile, playwright, --env-file, test.env, run, Playwright | project | dichiarato | playwright/README.md:28 | docker compose --profile playwright --env-file test.env run Playwright | Builds the server image from a commit, starts the compose stack (databases, Maildev, Keycloak) and runs every Playwright project | playwright | ui | `{"files": [{"name": "playwright/test.env", "at": "playwright/docker-compose.yml:69"}]}` | README lines 49-60 add --project=mariadb, mysql, postgres, sqlite or sso-sqlite | not measured |  |  |  | playwright/docker-compose.yml:49 | web |  | yes | `{"DOCKER_BUILDKIT": "1"}` | yes |  |  |
| starts | vaultwarden | Web Vault |  | docker | /start.sh | project | dichiarato | docker/Dockerfile.debian:203 | CMD ["/start.sh"] | Starts the container image: the server with the prebuilt Web Vault from the web-vault image, data in /data |  |  | `{"files": [{"name": "/data volume", "at": "docker/Dockerfile.debian:189"}]}` | docker/Dockerfile.alpine is the same template rendered for Alpine; the README publishes 127.0.0.1:8000:80; Image WORKDIR / (docker/Dockerfile.debian:194) | not measured |  | 80 | docker/Dockerfile.debian:174 |  | web |  |  |  |  | docker/Dockerfile.alpine:159 |  |
| starts | vaultwarden | Admin panel | docker/start.sh | docker | /vaultwarden, ${@} | project | dichiarato | docker/start.sh:29 | exec /vaultwarden "${@}" | The line of start.sh that sources /etc/vaultwarden.sh and the /etc/vaultwarden.d scripts, then execs the server binary |  |  | `{"env": [{"name": "UMASK", "at": "docker/start.sh:3"}]}` | start.sh is copied to / of the image (docker/Dockerfile.debian:196) and runs there, image WORKDIR / (docker/Dockerfile.debian:194) | not measured | yes | 80 | docker/Dockerfile.debian:174 |  | web |  |  |  |  |  |  |
| starts | vaultwarden |  | tools/sdk-live-tests/run.sh | . | ${TARGET_DIR}/debug/vaultwarden | project | dichiarato | tools/sdk-live-tests/run.sh:77 | "${TARGET_DIR}/debug/vaultwarden" > "${data_dir}/vaultwarden.log" | Starts the debug build on an empty data folder with signups and the test seeder on, for the SDK live tests |  |  | `{"env": [{"name": "TEST_SEEDER_USERNAME", "at": "tools/sdk-live-tests/run.sh:76"}, {"name": "TEST_SEEDER_PASSWORD", "at": "tools/sdk-live-tests/run.sh:76"}]}` | Environment set in front of the command at run.sh lines 73-76: ENV_FILE, DATA_FOLDER, DATABASE_URL, DOMAIN, ROCKET_ADDRESS, ROCKET_PORT, SIGNUPS_*, LOGIN_RATELIMIT_MAX_BURST | not measured | yes | 8099 | tools/sdk-live-tests/run.sh:26 |  |  |  |  |  |  |  |  |
| starts |  | Web Vault |  | playwright | docker, compose, --profile, playwright, --env-file, test.env, up, Vaultwarden | project | dichiarato | playwright/README.md:94 | docker compose --profile playwright --env-file test.env up Vaultwarden | Starts the test stack's server, built from the checkout with the sqlite, mysql, postgresql and unsafe_test_mode features (playwright/docker-compose.yml:9), with its Web Vault |  |  | `{"files": [{"name": "playwright/test.env", "at": "playwright/docker-compose.yml:25"}]}` |  | not measured |  | 8000 | playwright/README.md:95 | playwright/docker-compose.yml:14 | web |  | yes | `{"DOCKER_BUILDKIT": "1"}` | yes | playwright/README.md:112 |  |
| tests | scenarios | Web Vault |  | playwright | npx, playwright, test, --ui | project | dichiarato | playwright/README.md:39 | npx playwright test --ui | Opens the Playwright UI to run the scenarios one by one outside Docker | playwright | ui |  | README:36 says it does not work in docker; it needs the stack started with up Vaultwarden (README:94) and the steps of README:18-20 | not measured |  |  |  | playwright/playwright.config.ts:39 | web | vaultwarden |  |  | yes |  | yes |
| builds | scenarios |  |  | playwright | docker, compose, --env-file, test.env, build, Playwright | project | dichiarato | playwright/README.md:33 | docker compose --env-file test.env build Playwright | Rebuilds the Playwright runner image after a change to the scenarios |  |  |  |  | not measured |  |  |  | playwright/docker-compose.yml:49 |  |  |  | `{"DOCKER_BUILDKIT": "1"}` | yes |  |  |
| builds | vaultwarden |  |  | playwright | docker, compose, --profile, playwright, --env-file, test.env, build, Vaultwarden | project | dichiarato | playwright/README.md:106 | docker compose --profile playwright --env-file test.env build Vaultwarden | Rebuilds the test stack's server image from the checkout |  |  |  |  | not measured |  |  |  | playwright/docker-compose.yml:14 |  |  |  | `{"DOCKER_BUILDKIT": "1"}` | yes |  |  |
| builds | vaultwarden |  |  | playwright | docker, compose, --profile, vaultwarden, --env-file, .env, build, VaultwardenPrebuild, Vaultwarden | project | dichiarato | playwright/README.md:164 | docker compose --profile vaultwarden --env-file .env build VaultwardenPrebuild Vaultwarden | Rebuilds the server images of the local SSO stack that uses playwright/.env |  |  |  |  | not measured |  |  |  | playwright/docker-compose.yml:14 |  |  |  |  | yes |  |  |
| prepares | scenarios |  |  | playwright/compose/keycloak | /setup.sh | project | dichiarato | playwright/compose/keycloak/Dockerfile:19 | CMD "/setup.sh" | The KeycloakSetup container waits for Keycloak, then creates the test realm, the SSO client and the three test users with kcadm.sh |  |  |  | setup.sh is copied to / of the image (Dockerfile:17); realm at setup.sh:22, client at :23, users at :25, :28 and :31 | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | vaultwarden |  |  | . | cargo, test, --features, sqlite,mysql,postgresql,enable_mimalloc,s3,unsafe_test_mode, -- | project | dichiarato | .pre-commit-config.yaml:39 | entry: cargo test | The cargo-test pre-commit hook: the unit tests with every feature, on a change to a Rust or TOML file | cargo test | unit |  | Arguments at .pre-commit-config.yaml:41 | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | vaultwarden |  |  | docker | xx-cargo, build, --features, ${DB}, --profile, ${CARGO_PROFILE} | project | dichiarato | docker/Dockerfile.debian:115 | xx-cargo build --features ${DB} --profile "${CARGO_PROFILE}" | Builds the release binary inside the image build, cross-compiled with xx |  |  |  | DB defaults to the three backends in the Dockerfile build args; Image WORKDIR /app (docker/Dockerfile.debian:82) | not measured | yes |  |  |  |  |  |  |  |  | docker/Dockerfile.debian:145 |  |
| builds |  |  |  | docker | docker, buildx, bake, --progress, plain, --set, *.context=${BASEDIR}/.., -f, ${BASEDIR}/docker-bake.hcl, $@ | project | dichiarato | docker/bake.sh:15 | docker buildx bake --progress plain | Builds the Debian and Alpine images for the targets of docker-bake.hcl |  |  |  |  | not measured | yes |  |  |  |  |  | yes |  |  |  |  |
| builds | vaultwarden |  | tools/sdk-live-tests/run.sh | . | cargo, build, --features, sqlite,unsafe_test_mode | project | dichiarato | tools/sdk-live-tests/run.sh:56 | cargo build --features sqlite,unsafe_test_mode | Debug build with SQLite and the test seeder, for the SDK live tests |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | vaultwarden |  |  | docker | cargo, build, --features, ${DB}, --profile, ${CARGO_PROFILE}, --target=${CARGO_TARGET} | project | dichiarato | docker/Dockerfile.alpine:105 | cargo build --features ${DB} --profile "${CARGO_PROFILE}" --target="${CARGO_TARGET}" | Builds the static musl binary inside the Alpine image build |  |  |  | Image WORKDIR /app (docker/Dockerfile.alpine:66) | not measured | yes |  |  |  |  |  |  |  |  | docker/Dockerfile.alpine:90 |  |
| builds |  |  |  | docker | podman, buildx, build | project | dichiarato | docker/podman-bake.sh:98 | podman buildx build | Builds the images with podman for the targets of docker-bake.hcl |  |  |  |  | not measured | yes |  |  |  |  |  | yes |  |  |  |  |
| prepares | scenarios |  |  | playwright | npm, ci, --ignore-scripts, --allow-git=none, --allow-remote=none | project | dichiarato | playwright/compose/playwright/Dockerfile:29 | npm ci --ignore-scripts --allow-git=none --allow-remote=none | Installs the scenario dependencies in the Playwright image. |  |  |  | playwright/README.md:18-20 writes the same steps for a run outside Docker; Image WORKDIR /playwright (playwright/compose/playwright/Dockerfile:26) | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | vaultwarden |  |  | docker | ./render_template, Dockerfile.j2, {"base": "debian"} | project | dichiarato | docker/Makefile:2 | ./render_template Dockerfile.j2 | Renders Dockerfile.debian and Dockerfile.alpine from the Jinja template |  |  |  | check-templates.yml runs make and fails when the committed Dockerfiles differ | not measured |  |  |  |  |  |  |  |  |  | docker/Makefile:3, .github/workflows/check-templates.yml:30, .pre-commit-config.yaml:59 |  |
| prepares | scenarios |  |  | playwright | npx, playwright, install-deps | project | dichiarato | playwright/README.md:19 | npx playwright install-deps | Installs the system libraries the Playwright browsers need. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | scenarios |  |  | playwright | npx, playwright, install, firefox | project | dichiarato | playwright/README.md:20 | npx playwright install firefox | Installs the Firefox browser the scenarios run in. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | env | rests_on | before | port | port_in | surface | needs | note | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | vaultwarden | Admin panel | . | cargo, run, --features, sqlite | proposal | proposto | Local start of the server with SQLite in ./data, the API and the admin panel on port 8000 without a Web Vault | The default feature list is empty, so a database backend must be named; the data folder must exist, and without a Web Vault folder the server stops unless WEB_VAULT_ENABLED=false | `{"WEB_VAULT_ENABLED": "false"}` | Cargo.toml:35, Cargo.toml:23, src/main.rs:464, src/main.rs:538, .env.template:732 | `[{"root": ".", "argv": ["mkdir", "data"], "declared_in": "src/main.rs:464"}]` | 8000 | .env.template:732 | web | `{"env": [{"name": "WEB_VAULT_ENABLED", "at": "src/main.rs:538"}, {"name": "ADMIN_TOKEN", "at": "src/config.rs:710"}]}` | Set ADMIN_TOKEN to reach the admin panel; to serve the Web Vault, put a web-vault build in web-vault/ and drop WEB_VAULT_ENABLED | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ENV_FILE | Path of the .env file the server loads before reading its settings | no | vaultwarden | starts, tests | src/config.rs:227, docker/healthcheck.sh:7 | no | src/config.rs:227 | `[{"where": "script", "at": "tools/sdk-live-tests/run.sh:73", "how": "literal"}]` |  |
| DATA_FOLDER | Data folder (or s3:// URL); must exist at start | no | vaultwarden | starts, tests | src/config.rs:264, docker/healthcheck.sh:5 | no | src/config.rs:559 | `[{"where": "script", "at": "tools/sdk-live-tests/run.sh:73", "how": "reference"}]` |  |
| DATABASE_URL | Database URL; its scheme picks SQLite, MySQL or PostgreSQL, defaults to db.sqlite3 in the data folder; may carry a password | yes | vaultwarden | starts, tests | src/config.rs:264 | no | src/config.rs:561 | `[{"where": "script", "at": "tools/sdk-live-tests/run.sh:73", "how": "literal"}]` |  |
| ICON_CACHE_FOLDER | Icon cache folder, icon_cache in the data folder by default | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:563 |  |  |
| ATTACHMENTS_FOLDER | Attachment files folder | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:565 |  |  |
| SENDS_FOLDER | Send files folder | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:567 |  |  |
| TMP_FOLDER | Temporary upload folder | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:569 |  |  |
| TEMPLATES_FOLDER | Folder of custom e-mail and admin templates | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:571 |  |  |
| RSA_KEY_FILENAME | Path of the key that signs session JWTs, rsa_key in the data folder by default | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:573 |  |  |
| WEB_VAULT_FOLDER | Folder of the prebuilt Web Vault | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:575 |  |  |
| ENABLE_WEBSOCKET | Mounts the WebSocket notification hub | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:579 |  | live sync notifications |
| PUSH_ENABLED | Sends push notifications through the Bitwarden relay | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:583 |  | mobile push notifications |
| PUSH_RELAY_URI | Address of the Bitwarden push relay | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:585 |  |  |
| PUSH_IDENTITY_URI | Address of the Bitwarden identity service for the relay token | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:587 |  |  |
| PUSH_INSTALLATION_ID | Installation id issued by Bitwarden for the push relay | yes | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:589 |  | mobile push notifications |
| PUSH_INSTALLATION_KEY | Installation key issued by Bitwarden for the push relay | yes | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:591 |  | mobile push notifications |
| JOB_POLL_INTERVAL_MS | Poll interval of the job scheduler; 0 turns the jobs off | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:596 |  |  |
| SEND_PURGE_SCHEDULE | Cron schedule of the expired Send purge | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:599 |  |  |
| TRASH_PURGE_SCHEDULE | Cron schedule of the trash purge | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:602 |  |  |
| INCOMPLETE_2FA_SCHEDULE | Cron schedule of the incomplete two-step login notice | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:605 |  |  |
| EMERGENCY_NOTIFICATION_REMINDER_SCHEDULE | Cron schedule of the emergency access reminder | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:608 |  |  |
| EMERGENCY_REQUEST_TIMEOUT_SCHEDULE | Cron schedule of the emergency request timeout | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:611 |  |  |
| EVENT_CLEANUP_SCHEDULE | Cron schedule of the event log cleanup | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:614 |  |  |
| AUTH_REQUEST_PURGE_SCHEDULE | Cron schedule of the device login request purge | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:617 |  |  |
| DUO_CONTEXT_PURGE_SCHEDULE | Cron schedule of the Duo context purge | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:620 |  |  |
| PURGE_INCOMPLETE_SSO_AUTH | Cron schedule of the incomplete SSO sign-in purge | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:623 |  |  |
| DOMAIN | Public URL of the instance, with scheme and port; some server functions need it | no | vaultwarden, scenarios | starts, tests | src/config.rs:264, playwright/playwright.config.ts:39, playwright/compose/keycloak/setup.sh:23 | no | src/config.rs:630 | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}, {"where": "script", "at": "tools/sdk-live-tests/run.sh:74", "how": "reference"}, {"where": "docs", "at": "README.md:86", "how": "literal"}, {"where": "template", "at": "playwright/.env.template:51", "how": "literal"}]` |  |
| DOMAIN_SET | Marks DOMAIN as set by the operator | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:632 |  |  |
| DOMAIN_ORIGIN | Origin part of DOMAIN, derived | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:634 |  |  |
| DOMAIN_PATH | Path part of DOMAIN, derived | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:636 |  |  |
| WEB_VAULT_ENABLED | Serves the Web Vault; the server stops at start when it is on and the folder is missing | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:638 |  | Web Vault |
| SENDS_ALLOWED | Allows users to create Sends | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:642 |  |  |
| FILL_ASSIST_RULES_URL | URL of the autofill rules given to clients | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:645 |  |  |
| HIBP_API_KEY | Have I Been Pwned API key | yes | vaultwarden | starts | src/config.rs:264 | no |  |  | breach report |
| USER_ATTACHMENT_LIMIT | Attachment storage limit per user, in KB | no | vaultwarden | starts | src/config.rs:264 | no |  |  |  |
| ORG_ATTACHMENT_LIMIT | Attachment storage limit per organization, in KB | no | vaultwarden | starts | src/config.rs:264 | no |  |  |  |
| USER_SEND_LIMIT | Send file storage limit per user, in KB | no | vaultwarden | starts | src/config.rs:264 | no |  |  |  |
| TRASH_AUTO_DELETE_DAYS | Days after which trashed items are deleted | no | vaultwarden | starts | src/config.rs:264 | no |  |  |  |
| INCOMPLETE_2FA_TIME_LIMIT | Minutes before an unfinished two-step login triggers a notice | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:667 |  |  |
| DISABLE_ICON_DOWNLOAD | Serves only cached icons | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:673 |  |  |
| SIGNUPS_ALLOWED | Lets new users register | no | vaultwarden | starts, tests | src/config.rs:264 | no | src/config.rs:675 | `[{"where": "script", "at": "tools/sdk-live-tests/run.sh:75", "how": "literal"}]` | self registration |
| SIGNUPS_VERIFY | Requires e-mail verification before the first login | no | vaultwarden | starts, tests | src/config.rs:264 | no | src/config.rs:678 | `[{"where": "script", "at": "tools/sdk-live-tests/run.sh:75", "how": "literal"}]` |  |
| SIGNUPS_VERIFY_RESEND_TIME | Seconds between verification e-mail resends | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:680 |  |  |
| SIGNUPS_VERIFY_RESEND_LIMIT | Maximum verification e-mail resends | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:682 |  |  |
| SIGNUPS_DOMAINS_WHITELIST | E-mail domains allowed to register even when signups are off | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:684 |  |  |
| ORG_EVENTS_ENABLED | Records organization events | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:686 |  | organization event log |
| ORG_CREATION_USERS | Users allowed to create organizations | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:689 |  |  |
| INVITATIONS_ALLOWED | Lets organization admins invite non-registered users | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:691 |  |  |
| INVITATION_EXPIRATION_HOURS | Validity of invitation links | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:694 |  |  |
| EMERGENCY_ACCESS_ALLOWED | Enables emergency access | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:696 |  |  |
| EMAIL_CHANGE_ALLOWED | Lets users change their e-mail | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:698 |  |  |
| PASSWORD_ITERATIONS | Server-side hashing iterations of the master password hash | no | vaultwarden | starts, tests | src/config.rs:264 | no | src/config.rs:701 | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}]` |  |
| PASSWORD_HINTS_ALLOWED | Lets users store a password hint | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:703 |  |  |
| SHOW_PASSWORD_HINT | Shows the password hint on the page when SMTP is not configured | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:707 |  |  |
| ADMIN_TOKEN | Admin panel token, plain or an Argon2 PHC string; unset disables the panel | yes | vaultwarden, scenarios | starts, tests | src/config.rs:264, playwright/tests/setups/admin.ts:9 | no |  | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}]` | admin panel |
| INVITATION_ORG_NAME | Organization name in invitation e-mails | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:713 |  |  |
| EVENTS_DAYS_RETAIN | Days events are kept; unset keeps them forever | no | vaultwarden | starts | src/config.rs:264 | no |  |  |  |
| CLIENT_SUPPRESS_ONBOARDING | Hides the clients' onboarding screens | no | vaultwarden | starts, tests | src/config.rs:264 | no | src/config.rs:721 | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}]` |  |
| CLIENT_KDF_ITER | Lowest KDF iteration count a client may set (accounts::post_kdf); only unsafe_test_mode builds let it be changed | no | vaultwarden | starts, tests | src/config.rs:264 | no | src/config.rs:723 | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}]` |  |
| IP_HEADER | Header that carries the client IP behind a proxy | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:730 |  |  |
| IP_HEADER_TRUSTED_PROXIES | Proxies whose IP header is trusted | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:740 |  |  |
| ICON_SERVICE | Icon source: internal, bitwarden, duckduckgo, google or a URL template | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:747 |  |  |
| ICON_REDIRECT_CODE | HTTP redirect code for an external icon service | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:757 |  |  |
| ICON_CACHE_TTL | Seconds an icon stays cached | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:759 |  |  |
| ICON_CACHE_NEGTTL | Seconds a missing icon stays cached | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:761 |  |  |
| ICON_DOWNLOAD_TIMEOUT | Icon download timeout | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:763 |  |  |
| ICON_BLACKLIST_REGEX | Deprecated alias of HTTP_REQUEST_BLOCK_REGEX | no | vaultwarden | starts | src/config.rs:264 | no |  |  |  |
| ICON_BLACKLIST_NON_GLOBAL_IPS | Deprecated alias of HTTP_REQUEST_BLOCK_NON_GLOBAL_IPS | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:768 |  |  |
| HTTP_REQUEST_BLOCK_REGEX | Hosts the server must not contact | no | vaultwarden | starts | src/config.rs:264 | no |  |  |  |
| HTTP_REQUEST_BLOCK_NON_GLOBAL_IPS | Blocks outgoing requests to non-global IPs | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:776 |  |  |
| DISABLE_2FA_REMEMBER | Turns off remember-this-device for two-step login | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:780 |  |  |
| TWO_FACTOR_REMEMBER_DAYS | Days a remembered device skips two-step login | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:782 |  |  |
| WEBAUTHN_2FA_PREFER_USER_VERIFICATION | Asks for user verification in WebAuthn two-step login | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:785 |  |  |
| AUTHENTICATOR_DISABLE_TIME_DRIFT | Refuses TOTP codes from adjacent time steps | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:789 |  |  |
| PASSKEY_LOGIN_EXTRA_ORIGINS | Extra origins accepted for passkey sign-in | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:794 |  |  |
| EXPERIMENTAL_CLIENT_FEATURE_FLAGS | Feature flags sent to clients | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:797 |  |  |
| REQUIRE_DEVICE_EMAIL | Refuses logins when the new-device e-mail cannot be sent | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:801 |  |  |
| RELOAD_TEMPLATES | Reloads templates on every render | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:805 |  |  |
| EXTENDED_LOGGING | Enables extended logging | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:807 |  |  |
| LOG_TIMESTAMP_FORMAT | Timestamp format of the log | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:809 |  |  |
| USE_SYSLOG | Logs to syslog | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:811 |  |  |
| LOG_FILE | Also logs to this file | no | vaultwarden | starts | src/config.rs:264 | no |  |  |  |
| LOG_LEVEL | Log level | no | vaultwarden | starts, tests | src/config.rs:264 | no | src/config.rs:816 | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}, {"where": "template", "at": "playwright/.env.template:52", "how": "literal"}]` |  |
| ENABLE_DB_WAL | SQLite write-ahead log mode | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:820 |  |  |
| DB_CONNECTION_RETRIES | Database connection retries at start | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:823 |  |  |
| DATABASE_TIMEOUT | Seconds to wait for a pool connection | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:826 |  |  |
| DATABASE_IDLE_TIMEOUT | Seconds before an idle connection closes | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:829 |  |  |
| DATABASE_MAX_CONNS | Pool maximum size | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:832 |  |  |
| DATABASE_MIN_CONNS | Pool minimum size | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:835 |  |  |
| DATABASE_CONN_INIT | SQL run on every new connection | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:838 |  |  |
| DISABLE_ADMIN_TOKEN | Opens the admin panel without a token, for use behind an authenticating proxy | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:841 |  |  |
| ALLOWED_IFRAME_ANCESTORS | Origins allowed to frame the Web Vault | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:844 |  |  |
| ALLOWED_CONNECT_SRC | Extra connect-src origins of the CSP | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:847 |  |  |
| LOGIN_RATELIMIT_SECONDS | Login rate limit window | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:850 |  |  |
| LOGIN_RATELIMIT_MAX_BURST | Login attempts allowed per window | no | vaultwarden | starts, tests | src/config.rs:264 | no | src/config.rs:852 | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}, {"where": "script", "at": "tools/sdk-live-tests/run.sh:75", "how": "literal"}]` |  |
| UNAUTHENTICATED_RATELIMIT_SECONDS | Rate limit window of unauthenticated routes | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:855 |  |  |
| UNAUTHENTICATED_RATELIMIT_MAX_BURST | Unauthenticated requests allowed per window | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:857 |  |  |
| ADMIN_RATELIMIT_SECONDS | Admin login rate limit window | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:860 |  |  |
| ADMIN_RATELIMIT_MAX_BURST | Admin login attempts per window | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:862 |  |  |
| ADMIN_SESSION_LIFETIME | Minutes an admin session lasts | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:865 |  |  |
| ORG_GROUPS_ENABLED | Enables organization groups | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:868 |  |  |
| EXPERIMENTAL_CUSTOM_ROLES | Enables custom member roles | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:872 |  |  |
| INCREASE_NOTE_SIZE_LIMIT | Raises the note size limit | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:876 |  |  |
| ENFORCE_SINGLE_ORG_WITH_RESET_PW_POLICY | Requires the single-organization policy with account recovery | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:883 |  |  |
| DNS_PREFER_IPV6 | Prefers IPv6 in DNS lookups | no | vaultwarden | starts | src/config.rs:264, src/http_client.rs:69 | no | src/config.rs:887 |  |  |
| SSO_ENABLED | Enables OpenID Connect sign-in | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:893 | `[{"where": "template", "at": "playwright/.env.template:56", "how": "literal"}]` | single sign-on |
| SSO_ONLY | Allows only SSO sign-in | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:895 | `[{"where": "template", "at": "playwright/.env.template:57", "how": "literal"}]` |  |
| SSO_SIGNUPS_ALLOWED | Creates accounts on first SSO sign-in | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:897 |  |  |
| SSO_SIGNUPS_MATCH_EMAIL | Links an SSO identity to an existing account by e-mail | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:899 |  |  |
| SSO_ALLOW_UNKNOWN_EMAIL_VERIFICATION | Accepts provider e-mails whose verification is unknown | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:901 |  |  |
| SSO_CLIENT_ID | OIDC client id | no | vaultwarden | starts, tests | src/config.rs:264, playwright/compose/keycloak/setup.sh:23 | no | src/config.rs:903 | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}, {"where": "template", "at": "playwright/.env.template:58", "how": "literal"}]` |  |
| SSO_CLIENT_SECRET | OIDC client secret | yes | vaultwarden | starts, tests | src/config.rs:264, playwright/compose/keycloak/setup.sh:23 | no | src/config.rs:905 | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}, {"where": "template", "at": "playwright/.env.template:59", "how": "literal"}]` |  |
| SSO_AUTHORITY | OIDC issuer URL | no | vaultwarden, scenarios | starts, tests | src/config.rs:264, playwright/tests/setups/sso-setup.ts:14 | no | src/config.rs:907 | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}, {"where": "template", "at": "playwright/.env.template:60", "how": "literal"}]` |  |
| SSO_SCOPES | OIDC scopes requested | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:909 |  |  |
| SSO_AUTHORIZE_EXTRA_PARAMS | Extra parameters of the authorize request | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:911 |  |  |
| SSO_PKCE | Uses PKCE in the code flow | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:913 |  |  |
| SSO_AUDIENCE_TRUSTED | Extra token audiences accepted | no | vaultwarden | starts | src/config.rs:264 | no |  |  |  |
| SSO_MASTER_PASSWORD_POLICY | Master password policy applied to SSO users | no | vaultwarden | starts | src/config.rs:264 | no |  |  |  |
| SSO_AUTH_ONLY_NOT_SESSION | Uses the provider only to authenticate, not for session length | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:921 |  |  |
| SSO_CLIENT_CACHE_EXPIRATION | Seconds the discovered OIDC client is cached | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:923 |  |  |
| SSO_DEBUG_TOKENS | Logs the provider tokens | no | vaultwarden | starts, tests | src/config.rs:264 | no | src/config.rs:925 | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}, {"where": "template", "at": "playwright/.env.template:53", "how": "literal"}]` |  |
| _ENABLE_YUBICO | Enables YubiKey OTP two-step login | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:931 |  |  |
| YUBICO_CLIENT_ID | YubiCloud client id | no | vaultwarden | starts | src/config.rs:264 | no |  |  | YubiKey OTP |
| YUBICO_SECRET_KEY | YubiCloud secret key | yes | vaultwarden | starts | src/config.rs:264 | no |  |  | YubiKey OTP |
| YUBICO_SERVER | Validation server other than YubiCloud | no | vaultwarden | starts | src/config.rs:264 | no |  |  |  |
| _ENABLE_DUO | Enables Duo two-step login | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:943 |  |  |
| DUO_IKEY | Duo integration key (client id) | no | vaultwarden | starts | src/config.rs:264 | no |  |  | Duo two-step login |
| DUO_SKEY | Duo secret key | yes | vaultwarden | starts | src/config.rs:264 | no |  |  | Duo two-step login |
| DUO_HOST | Duo API host | no | vaultwarden | starts | src/config.rs:264 | no |  |  | Duo two-step login |
| _ENABLE_SMTP | Enables outgoing e-mail | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:955 |  |  |
| USE_SENDMAIL | Sends e-mail through a sendmail command instead of SMTP | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:957 |  |  |
| SENDMAIL_COMMAND | Path of the sendmail command | no | vaultwarden | starts | src/config.rs:264 | no |  |  |  |
| SMTP_HOST | SMTP server host | no | vaultwarden | starts | src/config.rs:264 | no |  | `[{"where": "template", "at": "playwright/.env.template:62", "how": "literal"}]` | outgoing e-mail |
| SMTP_SSL | Deprecated, replaced by SMTP_SECURITY | no | vaultwarden | starts | src/config.rs:264 | no |  |  |  |
| SMTP_EXPLICIT_TLS | Deprecated, replaced by SMTP_SECURITY | no | vaultwarden | starts | src/config.rs:264 | no |  |  |  |
| SMTP_SECURITY | starttls, force_tls or off | no | vaultwarden | starts, tests | src/config.rs:264 | no | src/config.rs:967 | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}, {"where": "template", "at": "playwright/.env.template:64", "how": "literal"}]` |  |
| SMTP_PORT | SMTP port, derived from SMTP_SECURITY | no | vaultwarden | starts, tests | src/config.rs:264, playwright/docker-compose.yml:106 | no | src/config.rs:969 | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}, {"where": "template", "at": "playwright/.env.template:63", "how": "literal"}]` |  |
| SMTP_FROM | Sender address | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:971 | `[{"where": "template", "at": "playwright/.env.template:66", "how": "literal"}]` |  |
| SMTP_FROM_NAME | Sender name | no | vaultwarden | starts, tests | src/config.rs:264 | no | src/config.rs:973 | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}, {"where": "template", "at": "playwright/.env.template:67", "how": "literal"}]` |  |
| SMTP_USERNAME | SMTP user | no | vaultwarden | starts | src/config.rs:264 | no |  |  |  |
| SMTP_PASSWORD | SMTP password | yes | vaultwarden | starts | src/config.rs:264 | no |  |  |  |
| SMTP_AUTH_MECHANISM | SMTP authentication mechanisms | no | vaultwarden | starts | src/config.rs:264 | no |  |  |  |
| SMTP_TIMEOUT | SMTP timeout in seconds | no | vaultwarden | starts, tests | src/config.rs:264 | no | src/config.rs:981 | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}, {"where": "template", "at": "playwright/.env.template:65", "how": "literal"}]` |  |
| HELO_NAME | Name sent in the SMTP HELO | no | vaultwarden | starts | src/config.rs:264 | no |  |  |  |
| SMTP_EMBED_IMAGES | Embeds the e-mail images instead of linking them | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:985 |  |  |
| SMTP_DEBUG | Logs the SMTP exchange | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:989 |  |  |
| SMTP_ACCEPT_INVALID_CERTS | Accepts invalid SMTP certificates | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:991 |  |  |
| SMTP_ACCEPT_INVALID_HOSTNAMES | Accepts SMTP certificates for other hostnames | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:993 |  |  |
| _ENABLE_EMAIL_2FA | Enables e-mail two-step login, on when SMTP is configured | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:999 |  |  |
| EMAIL_TOKEN_SIZE | Digits of the e-mail code | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:1001 |  |  |
| EMAIL_EXPIRATION_TIME | Seconds an e-mail code stays valid | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:1003 |  |  |
| EMAIL_ATTEMPTS_LIMIT | Wrong e-mail codes allowed | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:1005 |  |  |
| EMAIL_2FA_ENFORCE_ON_VERIFIED_INVITE | Sets up e-mail two-step login at registration regardless of organization policy | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:1007 |  |  |
| EMAIL_2FA_AUTO_FALLBACK | Sets up e-mail two-step login as a fallback provider when needed | no | vaultwarden | starts | src/config.rs:264 | no | src/config.rs:1009 |  |  |
| TZ | Time zone used to format dates | no | vaultwarden | starts | src/util.rs:542, src/api/admin.rs:875 | no |  |  |  |
| ROCKET_TLS | Certificate and key paths for Rocket's own TLS | no | vaultwarden | starts, tests | src/auth.rs:613, src/main.rs:556 | no |  | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}, {"where": "template", "at": "playwright/.env.template:50", "how": "literal"}]` | built-in HTTPS |
| ROCKET_ADDRESS | Address Rocket listens on | no | vaultwarden | starts, tests | src/main.rs:556 | no | docker/Dockerfile.debian:173 | `[{"where": "dockerfile", "at": "docker/Dockerfile.debian:173", "how": "literal"}, {"where": "script", "at": "tools/sdk-live-tests/run.sh:74", "how": "literal"}, {"where": "template", "at": "playwright/.env.template:48", "how": "literal"}]` |  |
| ROCKET_PORT | Port Rocket listens on: 8000 by default, 80 in the image | no | vaultwarden | starts, tests | src/main.rs:556, docker/healthcheck.sh:6 | no | docker/Dockerfile.debian:174 | `[{"where": "dockerfile", "at": "docker/Dockerfile.debian:174", "how": "literal"}, {"where": "script", "at": "tools/sdk-live-tests/run.sh:74", "how": "reference"}, {"where": "env file", "at": "playwright/test.env", "how": "literal"}, {"where": "template", "at": ".env.template:733", "how": "literal"}, {"where": "template", "at": "playwright/.env.template:49", "how": "literal"}]` |  |
| ROCKET_PROFILE | Rocket configuration profile | no | vaultwarden | starts | src/main.rs:556 | no | docker/Dockerfile.debian:172 | `[{"where": "dockerfile", "at": "docker/Dockerfile.debian:172", "how": "literal"}]` |  |
| I_REALLY_WANT_VOLATILE_STORAGE | Lets the container start without a mounted data volume | no | vaultwarden | starts | src/main.rs:478 | no |  | `[{"where": "template", "at": "playwright/.env.template:54", "how": "literal"}]` |  |
| UMASK | File creation mask applied by the container start script | no |  | starts | docker/start.sh:3 | no |  |  |  |
| TEST_SEEDER_USERNAME | User name of the test seeder's basic authentication (unsafe_test_mode builds) | no | vaultwarden | tests | src/api/test_seeder.rs:70 | yes |  | `[{"where": "script", "at": "tools/sdk-live-tests/run.sh:76", "how": "reference"}]` | test seeder |
| TEST_SEEDER_PASSWORD | Password of the test seeder's basic authentication | yes | vaultwarden | tests | src/api/test_seeder.rs:70 | yes |  | `[{"where": "script", "at": "tools/sdk-live-tests/run.sh:76", "how": "reference"}]` | test seeder |
| VW_VERSION | Version string compiled into the binary; falls back to BWRS_VERSION and then git | no | vaultwarden | builds | build.rs:29 | no |  |  |  |
| BWRS_VERSION | Legacy name of VW_VERSION | no | vaultwarden | builds | build.rs:29 | no |  |  |  |
| RUSTFLAGS | Compiler flags of the CI job: warnings are errors | no | vaultwarden | tests | .github/workflows/build.yml:49 | no |  | `[{"where": "ci", "at": ".github/workflows/build.yml:49", "how": "literal"}]` |  |
| MYSQLCLIENT_NO_PKG_CONFIG | Written to GITHUB_ENV so the mysqlclient-sys build script does not look the library up with pkg-config (comment at build.yml:64-68) | no | vaultwarden | tests | .github/workflows/build.yml:72 | no |  | `[{"where": "ci", "at": ".github/workflows/build.yml:72", "how": "literal"}]` |  |
| LIBMARIADB_NO_PKG_CONFIG | Written to GITHUB_ENV with MYSQLCLIENT_NO_PKG_CONFIG for the MariaDB client library | no | vaultwarden | tests | .github/workflows/build.yml:73 | no |  | `[{"where": "ci", "at": ".github/workflows/build.yml:73", "how": "literal"}]` |  |
| MYSQLCLIENT_LIB_DIR | Library folder of the MariaDB client, from pkg-config --variable=libdir (build.yml:69), passed to mysqlclient-sys | no | vaultwarden | tests | .github/workflows/build.yml:74 | no |  | `[{"where": "ci", "at": ".github/workflows/build.yml:74", "how": "reference"}]` |  |
| MYSQLCLIENT_VERSION | Version of the MariaDB client, from pkg-config --modversion (build.yml:70), passed to mysqlclient-sys | no | vaultwarden | tests | .github/workflows/build.yml:75 | no |  | `[{"where": "ci", "at": ".github/workflows/build.yml:75", "how": "reference"}]` |  |
| BW_LIVE_SERVER_URL | Server URL handed to the SDK live tests | no | vaultwarden | tests | tools/sdk-live-tests/run.sh:100 | yes |  | `[{"where": "script", "at": "tools/sdk-live-tests/run.sh:100", "how": "reference"}]` |  |
| BW_LIVE_SEEDER_URL | Test seeder URL for SDK versions that seed their own accounts | no | vaultwarden | tests | tools/sdk-live-tests/run.sh:106 | no |  | `[{"where": "script", "at": "tools/sdk-live-tests/run.sh:106", "how": "reference"}]` |  |
| BW_LIVE_SEEDER_USERNAME | Seeder user name handed to the SDK tests | no | vaultwarden | tests | tools/sdk-live-tests/run.sh:107 | no |  | `[{"where": "script", "at": "tools/sdk-live-tests/run.sh:107", "how": "reference"}]` |  |
| BW_LIVE_SEEDER_PASSWORD | Seeder password handed to the SDK tests, generated by run.sh | yes | vaultwarden | tests | tools/sdk-live-tests/run.sh:107 | no |  | `[{"where": "script", "at": "tools/sdk-live-tests/run.sh:107", "how": "reference"}]` |  |
| BW_LIVE_EMAIL | Account e-mail of one test vector, in vectors mode | no | vaultwarden | tests | tools/sdk-live-tests/run.sh:131 | no |  | `[{"where": "script", "at": "tools/sdk-live-tests/run.sh:131", "how": "reference"}]` |  |
| BW_LIVE_PASSWORD | Account password of one test vector, in vectors mode | yes | vaultwarden | tests | tools/sdk-live-tests/run.sh:132 | no |  | `[{"where": "script", "at": "tools/sdk-live-tests/run.sh:132", "how": "reference"}]` |  |
| BW_LIVE_CLIENT_VERSION | Client version the SDK tests announce | no | vaultwarden | tests | tools/sdk-live-tests/run.sh:32 | no | tools/sdk-live-tests/run.sh:32 | `[{"where": "script", "at": "tools/sdk-live-tests/run.sh:32", "how": "reference"}]` |  |
| ENV | Suffix of the compose image names | no |  | tests | playwright/docker-compose.yml:16 | no | playwright/docker-compose.yml:16 | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}, {"where": "template", "at": "playwright/.env.template:4", "how": "literal"}]` |  |
| DC_ENV_FILE | Env file the compose services load | no |  | tests | playwright/docker-compose.yml:25 | no | playwright/docker-compose.yml:25 | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}, {"where": "template", "at": "playwright/.env.template:5", "how": "literal"}]` |  |
| PW_VW_REPO_URL | Repository of a Web Vault that the test image builds in place of the prebuilt one (playwright/compose/warden/build.sh) | no |  | tests | playwright/docker-compose.yml:23 | no |  |  |  |
| PW_VW_COMMIT_HASH | Commit of that Web Vault repository | no |  | tests | playwright/docker-compose.yml:24 | no |  |  |  |
| PW_KEEP_SERVICE_RUNNING | Keeps the compose services running between test runs | no | scenarios | tests | playwright/global-utils.ts:210 | no |  | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}]` |  |
| PW_SMTP_FROM | Sender address the tests expect in Maildev | no | scenarios | tests | playwright/tests/emergency.spec.ts:21 | no |  | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}]` |  |
| MAILDEV_HTTP_PORT | Maildev web port | no | scenarios | tests | playwright/tests/emergency.spec.ts:14 | no |  | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}]` |  |
| MAILDEV_SMTP_PORT | Maildev SMTP port | no | scenarios | tests | playwright/tests/emergency.spec.ts:13 | no |  | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}]` |  |
| MAILDEV_HOST | Maildev host | no | scenarios | tests | playwright/tests/emergency.spec.ts:20 | no |  | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}]` |  |
| TEST_USER | Name of the first test user | no | scenarios | tests | playwright/global-utils.ts:19, playwright/compose/keycloak/setup.sh:25 | yes |  | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}, {"where": "template", "at": "playwright/.env.template:12", "how": "literal"}]` |  |
| TEST_USER_PASSWORD | Password of the first test user | yes | scenarios | tests | playwright/global-utils.ts:20, playwright/compose/keycloak/setup.sh:26 | yes |  | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}, {"where": "template", "at": "playwright/.env.template:13", "how": "reference"}]` |  |
| TEST_USER_MAIL | E-mail of the first test user | no | scenarios | tests | playwright/global-utils.ts:18, playwright/compose/keycloak/setup.sh:25 | yes |  | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}, {"where": "template", "at": "playwright/.env.template:14", "how": "reference"}]` |  |
| TEST_USER2 | Name of the second test user | no | scenarios | tests | playwright/global-utils.ts:24, playwright/compose/keycloak/setup.sh:28 | yes |  | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}, {"where": "template", "at": "playwright/.env.template:16", "how": "literal"}]` |  |
| TEST_USER2_PASSWORD | Password of the second test user | yes | scenarios | tests | playwright/global-utils.ts:25, playwright/compose/keycloak/setup.sh:29 | yes |  | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}, {"where": "template", "at": "playwright/.env.template:17", "how": "reference"}]` |  |
| TEST_USER2_MAIL | E-mail of the second test user | no | scenarios | tests | playwright/global-utils.ts:23, playwright/compose/keycloak/setup.sh:28 | yes |  | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}, {"where": "template", "at": "playwright/.env.template:18", "how": "reference"}]` |  |
| TEST_USER3 | Name of the third test user | no | scenarios | tests | playwright/global-utils.ts:29, playwright/compose/keycloak/setup.sh:31 | yes |  | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}, {"where": "template", "at": "playwright/.env.template:20", "how": "literal"}]` |  |
| TEST_USER3_PASSWORD | Password of the third test user | yes | scenarios | tests | playwright/global-utils.ts:30, playwright/compose/keycloak/setup.sh:32 | yes |  | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}, {"where": "template", "at": "playwright/.env.template:21", "how": "reference"}]` |  |
| TEST_USER3_MAIL | E-mail of the third test user | no | scenarios | tests | playwright/global-utils.ts:28, playwright/compose/keycloak/setup.sh:31 | yes |  | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}, {"where": "template", "at": "playwright/.env.template:22", "how": "reference"}]` |  |
| KC_BOOTSTRAP_ADMIN_USERNAME | Keycloak bootstrap administrator name | no |  | tests | playwright/compose/keycloak/setup.sh:20 | yes |  | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}, {"where": "template", "at": "playwright/.env.template:35", "how": "literal"}]` |  |
| KC_BOOTSTRAP_ADMIN_PASSWORD | Keycloak bootstrap administrator password | yes |  | tests | playwright/compose/keycloak/setup.sh:20 | yes |  | `[{"where": "env file", "at": "playwright/test.env", "how": "reference"}, {"where": "template", "at": "playwright/.env.template:36", "how": "reference"}]` |  |
| KC_HTTP_HOST | Keycloak host | no |  | tests | playwright/compose/keycloak/setup.sh:20 | yes |  | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}, {"where": "template", "at": "playwright/.env.template:37", "how": "literal"}]` |  |
| KC_HTTP_PORT | Keycloak port | no |  | tests | playwright/compose/keycloak/setup.sh:20 | yes |  | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}, {"where": "template", "at": "playwright/.env.template:38", "how": "literal"}]` |  |
| TEST_REALM | Keycloak realm of the test users | no |  | tests | playwright/compose/keycloak/setup.sh:22 | yes |  | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}, {"where": "template", "at": "playwright/.env.template:41", "how": "literal"}]` |  |
| DUMMY_REALM | Second Keycloak realm used for a wrong-authority test | no |  | tests | playwright/compose/keycloak/setup.sh:35 | no |  | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}, {"where": "template", "at": "playwright/.env.template:42", "how": "literal"}]` |  |
| DUMMY_AUTHORITY | Issuer URL of the dummy realm | no | scenarios | tests | playwright/tests/setups/sso-setup.ts:16, playwright/compose/keycloak/setup.sh:10 | no |  | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}, {"where": "template", "at": "playwright/.env.template:43", "how": "literal"}]` |  |
| MARIADB_PORT | MariaDB port of the test stack | no | scenarios | tests | playwright/global-utils.ts:84, playwright/docker-compose.yml:75 | no |  | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}, {"where": "template", "at": "playwright/.env.template:72", "how": "literal"}]` |  |
| MARIADB_ROOT_PASSWORD | MariaDB root password of the test container | yes |  | tests | playwright/docker-compose.yml:69 | no |  | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}]` |  |
| MARIADB_USER | MariaDB test user | no | scenarios | tests | playwright/global-utils.ts:80 | no |  | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}]` |  |
| MARIADB_PASSWORD | MariaDB test password | yes | scenarios | tests | playwright/global-utils.ts:83 | no |  | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}]` |  |
| MARIADB_DATABASE | MariaDB test database | no | scenarios | tests | playwright/global-utils.ts:82 | no |  | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}]` |  |
| MYSQL_PORT | MySQL port of the test stack | no | scenarios | tests | playwright/global-utils.ts:114, playwright/docker-compose.yml:87 | no |  | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}, {"where": "template", "at": "playwright/.env.template:73", "how": "literal"}]` |  |
| MYSQL_ROOT_PASSWORD | MySQL root password of the test container | yes |  | tests | playwright/docker-compose.yml:81 | no |  | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}]` |  |
| MYSQL_USER | MySQL test user | no | scenarios | tests | playwright/global-utils.ts:110 | no |  | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}]` |  |
| MYSQL_PASSWORD | MySQL test password | yes | scenarios | tests | playwright/global-utils.ts:113 | no |  | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}]` |  |
| MYSQL_DATABASE | MySQL test database | no | scenarios | tests | playwright/global-utils.ts:112 | no |  | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}]` |  |
| POSTGRES_PORT | Postgres port of the test stack | no | scenarios | tests | playwright/global-utils.ts:140, playwright/docker-compose.yml:99 | no |  | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}, {"where": "template", "at": "playwright/.env.template:74", "how": "literal"}]` |  |
| POSTGRES_USER | Postgres test user | no | scenarios | tests | playwright/global-utils.ts:136, playwright/docker-compose.yml:95 | no |  | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}]` |  |
| POSTGRES_PASSWORD | Postgres test password | yes | scenarios | tests | playwright/global-utils.ts:139 | no |  | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}]` |  |
| POSTGRES_DB | Postgres test database | no | scenarios | tests | playwright/global-utils.ts:145, playwright/docker-compose.yml:95 | no |  | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}]` |  |
| COMPOSE_IGNORE_ORPHANS | Docker Compose option read from the env file | no |  | tests | playwright/test.env | no |  | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}, {"where": "template", "at": "playwright/.env.template:6", "how": "literal"}]` |  |
| DOCKER_BUILDKIT | Turns on BuildKit for the compose builds | no |  | tests | playwright/README.md:28 | no |  | `[{"where": "env file", "at": "playwright/test.env", "how": "literal"}, {"where": "docs", "at": "playwright/README.md:28", "how": "literal"}, {"where": "template", "at": "playwright/.env.template:7", "how": "literal"}]` |  |
| CI | Set by CI systems; changes Playwright retries and workers | no | scenarios | tests | playwright/playwright.config.ts:17 | no |  |  |  |
| DOCKERHUB_USERNAME | Docker Hub login of the release job | yes |  | release | .github/workflows/release.yml:111, .github/workflows/release.yml:277 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:111", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release.yml:277", "how": "secret"}]` |  |
| DOCKERHUB_TOKEN | Docker Hub token of the release job | yes |  | release | .github/workflows/release.yml:112, .github/workflows/release.yml:278 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:112", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release.yml:278", "how": "secret"}]` |  |
| GITHUB_TOKEN | Token for the ghcr.io login of the release job | yes |  | release | .github/workflows/release.yml:128, .github/workflows/release.yml:294 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:128", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release.yml:294", "how": "secret"}]` |  |
| QUAY_USERNAME | Quay.io login of the release job | yes |  | release | .github/workflows/release.yml:143, .github/workflows/release.yml:309 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:143", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release.yml:309", "how": "secret"}]` |  |
| QUAY_TOKEN | Quay.io token of the release job | yes |  | release | .github/workflows/release.yml:144, .github/workflows/release.yml:310 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:144", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release.yml:310", "how": "secret"}]` |  |
| DOCKERHUB_REPO | Docker Hub repository the images are pushed to | no |  | release | .github/workflows/release.yml:113, .github/workflows/release.yml:118, .github/workflows/release.yml:279, .github/workflows/release.yml:284 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:113", "how": "variable"}, {"where": "ci", "at": ".github/workflows/release.yml:118", "how": "variable"}, {"where": "ci", "at": ".github/workflows/release.yml:279", "how": "variable"}, {"where": "ci", "at": ".github/workflows/release.yml:284", "how": "variable"}]` |  |
| GHCR_REPO | ghcr.io repository the images are pushed to | no |  | release | .github/workflows/release.yml:129, .github/workflows/release.yml:134, .github/workflows/release.yml:156, .github/workflows/release.yml:295, .github/workflows/release.yml:300 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:129", "how": "variable"}, {"where": "ci", "at": ".github/workflows/release.yml:134", "how": "variable"}, {"where": "ci", "at": ".github/workflows/release.yml:156", "how": "variable"}, {"where": "ci", "at": ".github/workflows/release.yml:295", "how": "variable"}, {"where": "ci", "at": ".github/workflows/release.yml:300", "how": "variable"}]` |  |
| QUAY_REPO | Quay.io repository the images are pushed to | no |  | release | .github/workflows/release.yml:145, .github/workflows/release.yml:150, .github/workflows/release.yml:311, .github/workflows/release.yml:316 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:145", "how": "variable"}, {"where": "ci", "at": ".github/workflows/release.yml:150", "how": "variable"}, {"where": "ci", "at": ".github/workflows/release.yml:311", "how": "variable"}, {"where": "ci", "at": ".github/workflows/release.yml:316", "how": "variable"}]` |  |
| SOURCE_COMMIT | Commit stamped into the release images | no |  | release | .github/workflows/release.yml:52, .github/workflows/release.yml:191 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:52", "how": "reference"}, {"where": "ci", "at": ".github/workflows/release.yml:191", "how": "reference"}]` |  |
| SOURCE_REPOSITORY_URL | Repository URL stamped into the release images | no |  | release | .github/workflows/release.yml:53, .github/workflows/release.yml:193 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:53", "how": "reference"}, {"where": "ci", "at": ".github/workflows/release.yml:193", "how": "reference"}]` |  |
| SOURCE_VERSION | Version stamped into the release images | no |  | release | .github/workflows/release.yml:192 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:192", "how": "reference"}]` |  |
| MATRIX_ARCH | Architecture of the release matrix job | no |  | release | .github/workflows/release.yml:89 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:89", "how": "reference"}]` |  |
| BASE_IMAGE | Base image (debian or alpine) of the release job | no |  | release | .github/workflows/release.yml:157, .github/workflows/release.yml:210 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:157", "how": "reference"}, {"where": "ci", "at": ".github/workflows/release.yml:210", "how": "reference"}]` |  |
| NORMALIZED_ARCH | Architecture name used in artifact names | no |  | release | .github/workflows/release.yml:158, .github/workflows/release.yml:234 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:158", "how": "reference"}, {"where": "ci", "at": ".github/workflows/release.yml:234", "how": "reference"}]` |  |
| CONTAINER_REGISTRIES | Registries the bake targets tag for | no |  | release | .github/workflows/release.yml:174, .github/workflows/release.yml:337 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:174", "how": "reference"}, {"where": "ci", "at": ".github/workflows/release.yml:337", "how": "reference"}]` |  |
| BASE_TAGS | Tags given to the release images | no |  | release | .github/workflows/release.yml:190, .github/workflows/release.yml:336 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:190", "how": "reference"}, {"where": "ci", "at": ".github/workflows/release.yml:336", "how": "reference"}]` |  |
| BAKE_METADATA | Metadata output of the bake step | no |  | release | .github/workflows/release.yml:209 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:209", "how": "reference"}]` |  |
| DIGEST_SHA | Digest of the pushed image | no |  | release | .github/workflows/release.yml:217 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:217", "how": "reference"}]` |  |
| RUNNER_TEMP | Runner temporary folder for the digest files | no |  | release | .github/workflows/release.yml:218 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:218", "how": "reference"}]` |  |
| BASE_IMAGE_TAG | Tag suffix of the base image in the merge job | no |  | release | .github/workflows/release.yml:323 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:323", "how": "reference"}]` |  |
| REF_TYPE | Git ref type (tag or branch) of the release run | no |  | release | .github/workflows/release.yml:324 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:324", "how": "reference"}]` |  |
| CHANNEL | Rust channel of the build matrix | no |  | tests | .github/workflows/build.yml:91, .github/workflows/build.yml:106 | yes |  | `[{"where": "ci", "at": ".github/workflows/build.yml:91", "how": "reference"}, {"where": "ci", "at": ".github/workflows/build.yml:106", "how": "reference"}]` |  |
| RUST_TOOLCHAIN | Toolchain version installed for the CI build | no |  | tests | .github/workflows/build.yml:107 | yes |  | `[{"where": "ci", "at": ".github/workflows/build.yml:107", "how": "reference"}]` |  |
| TEST_DB_M_S3 | Outcome of the all-features test step, for the job summary | no |  | tests | .github/workflows/build.yml:203 | yes |  | `[{"where": "ci", "at": ".github/workflows/build.yml:203", "how": "reference"}]` |  |
| TEST_DB | Outcome of the three-backend test step, for the job summary | no |  | tests | .github/workflows/build.yml:204 | yes |  | `[{"where": "ci", "at": ".github/workflows/build.yml:204", "how": "reference"}]` |  |
| TEST_SQLITE | Outcome of the SQLite test step, for the job summary | no |  | tests | .github/workflows/build.yml:205 | yes |  | `[{"where": "ci", "at": ".github/workflows/build.yml:205", "how": "reference"}]` |  |
| TEST_MYSQL | Outcome of the MySQL test step, for the job summary | no |  | tests | .github/workflows/build.yml:206 | yes |  | `[{"where": "ci", "at": ".github/workflows/build.yml:206", "how": "reference"}]` |  |
| TEST_POSTGRESQL | Outcome of the PostgreSQL test step, for the job summary | no |  | tests | .github/workflows/build.yml:207 | yes |  | `[{"where": "ci", "at": ".github/workflows/build.yml:207", "how": "reference"}]` |  |
| CLIPPY | Outcome of the clippy step, for the job summary | no |  | tests | .github/workflows/build.yml:208 | yes |  | `[{"where": "ci", "at": ".github/workflows/build.yml:208", "how": "reference"}]` |  |
| FMT | Outcome of the rustfmt step, for the job summary | no |  | tests | .github/workflows/build.yml:209 | yes |  | `[{"where": "ci", "at": ".github/workflows/build.yml:209", "how": "reference"}]` |  |
| CARGO_PROFILE_DEV_DEBUG | Debug info level of the debug build for the SDK live tests | no |  | tests | .github/workflows/sdk-live-tests.yml:42 | yes |  | `[{"where": "ci", "at": ".github/workflows/sdk-live-tests.yml:42", "how": "literal"}]` |  |
| NPM_VERSION | SDK npm package version to test against | no |  | tests | .github/workflows/sdk-live-tests.yml:56 | yes |  | `[{"where": "ci", "at": ".github/workflows/sdk-live-tests.yml:56", "how": "reference"}]` |  |
| GIT_REF | sdk-internal git ref to test against | no |  | tests | .github/workflows/sdk-live-tests.yml:57 | yes |  | `[{"where": "ci", "at": ".github/workflows/sdk-live-tests.yml:57", "how": "reference"}]` |  |
| SDK_SOURCE | Where the SDK under test comes from | no |  | tests | .github/workflows/sdk-live-tests.yml:101, .github/workflows/sdk-live-tests.yml:158 | yes |  | `[{"where": "ci", "at": ".github/workflows/sdk-live-tests.yml:101", "how": "reference"}, {"where": "ci", "at": ".github/workflows/sdk-live-tests.yml:158", "how": "reference"}]` |  |
| SDK_VERSION | Resolved SDK version | no |  | tests | .github/workflows/sdk-live-tests.yml:144 | yes |  | `[{"where": "ci", "at": ".github/workflows/sdk-live-tests.yml:144", "how": "reference"}]` |  |
| SDK_COMMIT | Resolved sdk-internal commit | no |  | tests | .github/workflows/sdk-live-tests.yml:145 | yes |  | `[{"where": "ci", "at": ".github/workflows/sdk-live-tests.yml:145", "how": "reference"}]` |  |
| TRIVY_DB_REPOSITORY | Registry of the Trivy vulnerability database | no |  | tests | .github/workflows/trivy.yml:43 | yes |  | `[{"where": "ci", "at": ".github/workflows/trivy.yml:43", "how": "literal"}]` |  |
| TRIVY_JAVA_DB_REPOSITORY | Registry of the Trivy Java database | no |  | tests | .github/workflows/trivy.yml:44 | yes |  | `[{"where": "ci", "at": ".github/workflows/trivy.yml:44", "how": "literal"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | note | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| vaultwarden | Admin panel | form | action="{{urlpath}}/admin" | The admin panel asks for the admin token, plain or an Argon2 PHC string made by vaultwarden hash; without ADMIN_TOKEN the panel is disabled | src/static/templates/admin/login.hbs:15 | src/api/admin.rs:185 | `{"from": "none", "env": ["ADMIN_TOKEN"], "at": "src/config.rs:710"}` | Admin sign-in, Admin user management, Admin settings save, Admin diagnostics | The Playwright stack sets ADMIN_TOKEN in playwright/test.env and reads it in tests/setups/admin.ts:9 |  |
| vaultwarden | Web Vault | form | #[post("/connect/token" | Master password sign-in of the Bitwarden clients (password grant), after an account registers when SIGNUPS_ALLOWED | src/api/identity.rs:60 | src/api/identity.rs:72 | `{"from": "registration", "env": [], "at": "src/api/identity.rs:1289"}` | Password sign-in, Vault sync |  |  |
| vaultwarden | Web Vault | form | #[post("/connect/token" | The Playwright scenarios register and sign in three test users whose names and passwords come from playwright/test.env | src/api/identity.rs:60 | src/api/identity.rs:72 | `{"from": "fixture", "env": ["TEST_USER", "TEST_USER_MAIL", "TEST_USER_PASSWORD"], "at": "playwright/global-utils.ts:18"}` | tests of scenarios |  |  |
| vaultwarden |  | api key | "client_credentials" => | Client credentials grant with a personal API key (CLI) or an organization API key (directory connector), each made by its owner | src/api/identity.rs:84 | src/api/identity.rs:802 | `{"from": "registration", "env": [], "at": "src/api/core/accounts.rs:2314"}` | Directory import |  |  |
|  | Web Vault | external provider | #[get("/connect/authorize | Single sign-on through an OpenID Connect provider when SSO_ENABLED; the account lives at the provider | src/api/identity.rs:1499 | src/api/identity.rs:1397 | `{"from": "external", "env": ["SSO_CLIENT_ID", "SSO_CLIENT_SECRET", "SSO_AUTHORITY"]}` | Single sign-on sign-in |  | OpenID Connect provider |
|  | Web Vault | external provider | #[get("/connect/authorize | The sso-* Playwright projects sign in through a Keycloak realm that the KeycloakSetup container fills with the test users | src/api/identity.rs:1499 | src/api/identity.rs:1397 | `{"from": "fixture", "env": ["TEST_USER", "TEST_USER_PASSWORD", "SSO_CLIENT_ID", "SSO_CLIENT_SECRET"], "at": "playwright/compose/keycloak/setup.sh:25", "user": "$TEST_USER"}` | tests of scenarios |  | OpenID Connect provider |
| vaultwarden |  | basic | #[post("/seed" | Basic authentication of the test seeder routes, built only with unsafe_test_mode; run.sh generates the pair and passes it to the server and the SDK tests | src/api/test_seeder.rs:107 | src/api/test_seeder.rs:77 | `{"from": "fixture", "env": ["TEST_SEEDER_USERNAME", "TEST_SEEDER_PASSWORD"], "at": "tools/sdk-live-tests/run.sh:76"}` | tests of vaultwarden |  |  |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Reverse proxy in front of the server (IP_HEADER, IP_HEADER_TRUSTED_PROXIES at src/config.rs:730, :740) | The configuration expects one for the client IP header and TLS, but no proxy configuration ships in the repository; not modelled as a node. |
| Keycloak, MariaDB, MySQL and Postgres containers and Maildev in playwright/docker-compose.yml | Test-only services of the Playwright stack; the scenarios node stands for them, the runtime database nodes stand for production backends. |
| Syslog and the log file (USE_SYSLOG, LOG_FILE at src/config.rs:811, :813) | Optional log sinks with no data flow back into the system; left as configuration only. |
| The Bitwarden client applications as separate programs | Their source is outside the repository; they appear as one actor, Bitwarden clients, and their calls to /api, /identity, /events and /notifications are not traced. |
| Generated configuration items (_IP_HEADER_ENABLED, _ICON_SERVICE_URL, _ICON_SERVICE_CSP, _MAX_NOTE_SIZE, SSO_CALLBACK_PATH, _SMTP_IMG_SRC) | Computed from other settings and not settable; folded into the Configuration node. |
| .github/ issue templates, resources/ images, README.md, SECURITY.md, THREAT_MODEL.md, LICENSE.txt and rustfmt.toml | Documentation, project chores and artwork: not part of the running system. |
| Migrations under migrations/sqlite, migrations/mysql, migrations/postgresql and migrations/cockroachdb | Embedded at build time and run at startup by diesel_migrations (src/db/mod.rs:511, :530); folded into the Database node rather than modelled as a process. No Cargo feature selects cockroachdb in this commit. |

### Of the graph

| what | class |
| --- | --- |
| Callers of the 317 API routes: the Bitwarden clients (browser extension, desktop, mobile, CLI) and the Web Vault live outside this repository; only the admin panel scripts and templates, the health check, the SDK runner's /alive probes and the Playwright page navigations to / and /admin are joined | no_caller_in_repository |
| Web Vault: a prebuilt bundle copied from the vaultwarden/web-vault image (docker/Dockerfile.debian:30, :198) and served from WEB_VAULT_FOLDER; its source and its calls to /api and /identity are not in the repository | outside_repository |
| Routes mounted only under conditions: web vault routes when WEB_VAULT_ENABLED (src/api/web.rs:33), static_files_dev only in debug builds (src/api/web.rs:45), internal or external icon route by ICON_SERVICE (src/api/icons.rs:33), notifications only with ENABLE_WEBSOCKET, admin_disabled when no admin token, test seeder only with the unsafe_test_mode feature | framework_wiring |
| Database backend chosen at build time by Cargo features (sqlite, mysql, postgresql) and at run time by the DATABASE_URL scheme; the three migration folders are not modelled per backend | note |
| Folder settings accept s3:// URLs with the s3 feature (src/storage.rs:220): attachments, sends, icon cache, RSA key and config.json then live in object storage instead of the data folder | address_from_environment |
| Generated config items (_IP_HEADER_ENABLED, _ICON_SERVICE_URL, _ICON_SERVICE_CSP, _MAX_NOTE_SIZE, SSO_CALLBACK_PATH, _SMTP_IMG_SRC) are derived and not settable; left out of config | generated_code |
| Every macro item can also be read from <NAME>_FILE (src/util.rs:466) and overridden by config.json written from the admin panel; the effective source of a value is known only at run time | note |
| Playwright scenarios and the SDK live tests reach the server through a compose stack and a fetched SDK checkout; apart from the Playwright navigations to / and /admin, their HTTP calls come from the external Web Vault bundle and the SDK and are not joined to routes | large_surface_not_enumerated |
| The 65 files of src/static/templates/email (HTML and text pairs rendered by src/mail.rs) are not listed as email entry points | large_surface_not_enumerated |
| Store writers and readers are listed only where a line was read: each table's model save or insert plus the route or job lines of the system flows; the hundreds of find_*, delete_* and update_* calls from the 317 handlers and the model files under src/db/models are not enumerated | large_surface_not_enumerated |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| macros | The macros crate (macros/src/lib.rs) has no #[test] and no test files | Only the main crate holds #[cfg(test)] modules | no_tests |
| vaultwarden | No debug configuration or attach command for the Rust server | No launch.json, no documented debugger convention; the debug build of run.sh is a start, not a debug session | no_debug |
| scenarios | No debug command for the Playwright scenarios | The README offers npx playwright test --ui (playwright/README.md:39), an interactive runner, not a debugger configuration | no_debug |
| vaultwarden | cargo clippy (.github/workflows/build.yml:185), cargo fmt --all -- --check (:194), hadolint and docker build --check (hadolint.yml), typos (typos.yml), zizmor (zizmor.yml), Trivy (trivy.yml), make plus git diff on the Dockerfiles (check-templates.yml:30), image release with docker/bake-action (release.yml:188) and cache cleanup (releasecache-cleanup.yml); the pre-commit hooks of .pre-commit-config.yaml (check-yaml, check-json, check-toml and the other file checks, typos :23, cargo fmt :31, cargo clippy :47) | Lint, scan, template check and release steps: none of the five kinds | other_kind |
| scenarios | playwright/test.env | A committed file of values for the Playwright stack; its names were read with the name-only command, its values were not | environment_file |
| scenarios | playwright/test.env lines 27, 31, 35, 59, 70, 82, 84, 91, 93 and 101 set the test users' passwords, ADMIN_TOKEN, SSO_CLIENT_SECRET and the MariaDB, MySQL and Postgres passwords to literal values; playwright/.env.template line 59 sets SSO_CLIENT_SECRET to a literal | Test-only values in committed files; the values were not read | secret_in_source |
| vaultwarden | The Web Vault build (vaultwarden/web-vault image, docker/Dockerfile.debian:30) and the SDK live tests (bitwarden/sdk-internal, fetched by sdk-live-tests.yml) | The Web Vault is copied prebuilt into the image and the SDK tests are checked out from another repository; neither is built or declared here | outside_repository |
| scenarios | The Playwright Vaultwarden image (playwright/compose/warden/Dockerfile) takes the server built from the checkout and, when PW_VW_REPO_URL and PW_VW_COMMIT_HASH are set, replaces its Web Vault with one cloned and built with npm (playwright/compose/warden/build.sh) | That Web Vault source lives in another repository given by variables | outside_repository |
| scenarios | playwright/README.md lines 131 and 156, the compose commands that start the local SSO stack with playwright/.env | The lines match the secret-masking pattern and were not read | not_established |
