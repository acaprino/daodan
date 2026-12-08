# Dex (`dex`)

Written by `python tests/references/case_pages.py` from the references in `examples/dex/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/dexidp/dex |
| commit | 5bd1b03ab2efb3ec20607df2b0541d7344ec86fe |
| licence | Apache-2.0 |
| why | Go OpenID Connect identity provider with OIDC/OAuth2 HTTP routes, a gRPC management API, fifteen upstream connector types (OAuth2, OIDC, SAML, LDAP, Keystone, Crowd, authenticating proxy) and five storage backends (SQL, ent, etcd, Kubernetes custom resources, memory) across three Go modules. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 100 |
| flows | 28 |
| flow steps | 230 |
| modules | 3 |
| entry points | 160 |
| routes joined to callers | 52 |
| external calls | 36 |
| stores | 12 |
| declared commands | 50 |
| proposed commands | 2 |
| environment variables | 106 |
| of which secret | 18 |
| logins | 5 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Dex | altro |  |  |  | OpenID Connect identity provider that federates sign-in to upstream identity providers through connectors and issues ID, access and refresh tokens to registered clients. | cmd, server, connector, storage, pkg, web, api, examples, scripts, Dockerfile, config.docker.yaml, config.dev.yaml, Makefile, docker-compose.yaml, .github | `[{"at": "go.mod:1", "has": "module github.com/dexidp/dex"}, {"at": "cmd/dex/serve.go:80", "has": "dex serve config.yaml"}]` |  |  |  |  |  |
| Identity server | servizio o API |  | Dex |  | The dex serve process: OIDC and OAuth2 HTTP(S) routes, the gRPC API, the telemetry server, the token signer, the connectors and the background jobs. | cmd/dex, server, web, pkg, connector | `[{"at": "cmd/dex/serve.go:476", "has": "server.NewServer("}, {"at": "cmd/dex/main.go:18", "has": "rootCmd.AddCommand(commandServe())"}]` |  |  |  |  |  |
| gRPC management API | servizio o API |  | Identity server |  | The Dex gRPC service (api.Dex, 31 methods) that manages clients, static passwords, connectors, refresh tokens, sessions, user identities and MFA credentials. | server/apiserver, api/v2 | `[{"at": "cmd/dex/serve.go:645", "has": "api.RegisterDexServer(grpcSrv"}, {"at": "api/v2/api.proto:538", "has": "service Dex"}]` |  |  |  |  |  |
| Discovery and signing keys endpoints | servizio o API |  | Identity server |  | Serves the OpenID provider metadata and the JSON Web Key Set of the public signing keys. | server/discovery | `[{"at": "server/discovery/discovery.go:52", "has": "/.well-known/openid-configuration"}, {"at": "server/discovery/discovery.go:53", "has": "/keys"}]` |  |  |  |  |  |
| Authorization and login endpoints | servizio o API |  | Identity server |  | The /auth, /auth/{connector}, /auth/{connector}/login and /callback routes: they validate the authorization request, run the chosen connector, finalize the login and redirect back to the client with a code or tokens. | server/authflow | `[{"at": "server/authflow/handler.go:57", "has": "/auth"}, {"at": "server/authflow/handler.go:63", "has": "/callback"}]` |  |  |  |  |  |
| Token endpoint | servizio o API |  | Identity server |  | POST /token: authenticates the client and dispatches to the authorization code, refresh token, password, client credentials, token exchange or device code grant. | server/grants | `[{"at": "server/grants/grants.go:186", "has": "m.HandleCORS(\"/token\", h.handleToken)"}]` |  |  |  |  |  |
| Userinfo endpoint | servizio o API |  | Identity server |  | Returns the claims of a valid access token. | server/userinfo | `[{"at": "server/userinfo/userinfo.go:25", "has": "/userinfo"}]` |  |  |  |  |  |
| Token introspection endpoint | servizio o API |  | Identity server |  | POST /token/introspect: tells an authenticated client whether a token is active and what it carries. | server/introspection | `[{"at": "server/introspection/introspection.go:181", "has": "/token/introspect"}]` |  |  |  |  |  |
| Device authorization endpoints | servizio o API |  | Identity server |  | The OAuth2 device flow: /device/code issues device and user codes, /device and /device/auth/verify_code take the user code, /device/callback completes it. | server/device | `[{"at": "server/device/device.go:61", "has": "/device/code"}, {"at": "server/device/device.go:62", "has": "DeviceCallbackURI"}]` |  |  |  |  |  |
| Logout endpoints | servizio o API |  | Identity server |  | RP-initiated logout at /logout and the return of an upstream logout at /logout/callback. | server/logout | `[{"at": "server/logout/logout.go:60", "has": "/logout"}, {"at": "server/logout/logout.go:61", "has": "/logout/callback"}]` |  |  |  |  |  |
| Back-channel logout notifier | funzionalità |  | Identity server |  | Signs a logout token per client of the ended session and POSTs it to the client's back-channel logout URI. | server/backchannel | `[{"at": "server/backchannel/backchannel.go:135", "has": "client.BackchannelLogoutURI"}]` |  |  |  |  |  |
| Multi-factor authentication endpoints | servizio o API |  | Identity server |  | The /mfa, /mfa/totp and /mfa/webauthn routes that enroll and verify a TOTP secret or a WebAuthn credential after the first factor. | server/mfa | `[{"at": "server/mfa/handler.go:264", "has": "/mfa"}, {"at": "server/mfa/handler.go:266", "has": "/mfa/webauthn"}]` |  |  |  |  |  |
| Consent endpoint | servizio o API |  | Identity server |  | GET and POST /approval: shows the requested scopes and records the user's approval. | server/consent | `[{"at": "server/consent/consent.go:37", "has": "/approval"}]` |  |  |  |  |  |
| Home endpoint | servizio o API |  | Identity server |  | The landing page at the issuer root. | server/home | `[{"at": "server/home/home.go:33", "has": "m.HandleCORS(\"/\", h.handle)"}]` |  |  |  |  |  |
| Telemetry server | servizio o API |  | Identity server |  | The separate HTTP listener with /metrics, /healthz, /healthz/live and /healthz/ready. | cmd/dex/serve.go | `[{"at": "cmd/dex/serve.go:482", "has": "/metrics"}, {"at": "cmd/dex/serve.go:493", "has": "/healthz/ready"}]` |  |  |  |  |  |
| Token issuer | funzionalità |  | Identity server |  | Builds and signs ID and access tokens and stores and rotates refresh tokens. | server/tokens | `[{"at": "server/tokens/issuer.go:105", "has": "func (i *Issuer) SignIDToken("}, {"at": "server/tokens/refresh_store.go:51", "has": "rt.storage.CreateRefresh(ctx, refresh)"}]` |  |  |  |  |  |
| Token signer | funzionalità |  | Identity server |  | Signs JWTs with keys kept in storage (local signer) or with a Vault transit key (vault signer), and publishes the verification keys. | server/signer | `[{"at": "cmd/dex/config.go:571", "has": "\"local\": func() SignerConfig"}, {"at": "cmd/dex/config.go:572", "has": "\"vault\": func() SignerConfig"}]` |  |  |  |  |  |
| Session manager | funzionalità |  | Identity server |  | Keeps the browser auth session (cookie and AuthSession record) when sessions are enabled, for silent re-login and logout. | server/session | `[{"at": "server/server.go:99", "has": "session.Manager"}]` |  |  |  |  |  |
| Connector registry | funzionalità |  | Identity server |  | Maps a connector type to its implementation, opens the connectors stored in the database and caches them by id. | server/connector.go, server/connectors, connector/connector.go | `[{"at": "server/server.go:116", "has": "connectors.NewCache("}, {"at": "server/connector.go:32", "has": "github"}]` |  |  |  |  |  |
| Local password database | autenticazione |  | Connector registry |  | The built-in password connector ("local") that checks an email and password against the bcrypt hashes of the Password records. | server/connectors/password.go | `[{"at": "server/connectors/password.go:42", "has": "func (db passwordDB) Login("}, {"at": "cmd/dex/serve.go:298", "has": "Name: \"Email\""}]` |  |  |  |  |  |
| GitHub connector | autenticazione |  | Connector registry |  | OAuth2 sign-in with GitHub or GitHub Enterprise, with organisations and teams as groups. | connector/github | `[{"at": "connector/github/github.go:27", "has": "https://api.github.com"}]` |  |  |  |  |  |
| GitLab connector | autenticazione |  | Connector registry |  | OAuth2 sign-in with gitlab.com or a GitLab instance, with groups. | connector/gitlab | `[{"at": "connector/gitlab/gitlab.go:82", "has": "https://gitlab.com"}]` |  |  |  |  |  |
| Google connector | autenticazione |  | Connector registry |  | OpenID Connect sign-in with Google, with groups from the Admin Directory API. | connector/google | `[{"at": "connector/google/google.go:28", "has": "https://accounts.google.com"}]` |  |  |  |  |  |
| Microsoft connector | autenticazione |  | Connector registry |  | OAuth2 sign-in with Microsoft Entra ID, with the user and groups read from Microsoft Graph. | connector/microsoft | `[{"at": "connector/microsoft/microsoft.go:109", "has": "https://login.microsoftonline.com"}]` |  |  |  |  |  |
| LinkedIn connector | autenticazione |  | Connector registry |  | OAuth2 sign-in with LinkedIn. | connector/linkedin | `[{"at": "connector/linkedin/linkedin.go:20", "has": "https://www.linkedin.com/oauth/v2/authorization"}]` |  |  |  |  |  |
| Bitbucket Cloud connector | autenticazione |  | Connector registry |  | OAuth2 sign-in with Bitbucket Cloud, with workspaces as groups. | connector/bitbucketcloud | `[{"at": "connector/bitbucketcloud/bitbucketcloud.go:23", "has": "https://api.bitbucket.org/2.0"}]` |  |  |  |  |  |
| Gitea connector | autenticazione |  | Connector registry |  | OAuth2 sign-in with gitea.com or a Gitea instance, with teams as groups. | connector/gitea | `[{"at": "connector/gitea/gitea.go:56", "has": "https://gitea.com"}]` |  |  |  |  |  |
| OpenShift connector | autenticazione |  | Connector registry |  | OAuth2 sign-in with the OAuth server of an OpenShift cluster, with the user's groups. | connector/openshift | `[{"at": "connector/openshift/openshift.go:104", "has": "wellKnownURL"}]` |  |  |  |  |  |
| Atlassian Crowd connector | autenticazione |  | Connector registry |  | Password sign-in checked against the Crowd user management REST API, with groups. | connector/atlassiancrowd | `[{"at": "connector/atlassiancrowd/atlassiancrowd.go:423", "has": "/rest/usermanagement/1"}]` |  |  |  |  |  |
| Keystone connector | autenticazione |  | Connector registry |  | Password sign-in checked against OpenStack Keystone, with the user's groups. | connector/keystone | `[{"at": "connector/keystone/keystone.go:230", "has": "authTokenURL"}]` |  |  |  |  |  |
| LDAP connector | autenticazione |  | Connector registry |  | Password sign-in by an LDAP search and bind, with group search and optional Kerberos SPNEGO. | connector/ldap | `[{"at": "connector/ldap/ldap.go:448", "has": "ldap.DialURL(u.String())"}]` |  |  |  |  |  |
| OpenID Connect connector | autenticazione |  | Connector registry |  | Sign-in with any OpenID Connect provider found by discovery, with refresh, token exchange and upstream logout. | connector/oidc | `[{"at": "connector/oidc/oidc.go:162", "has": "oidc.NewProvider(ctx, issuer)"}]` |  |  |  |  |  |
| OAuth2 connector | autenticazione |  | Connector registry |  | Sign-in with a generic OAuth2 provider and a user info endpoint. | connector/oauth | `[{"at": "connector/oauth/oauth.go:153", "has": "oauth2Config.Exchange(ctx, q.Get(\"code\"))"}]` |  |  |  |  |  |
| SAML connector | autenticazione |  | Connector registry |  | SAML 2.0 sign-in by the POST binding, with signed response validation. | connector/saml | `[{"at": "connector/saml/saml.go:442", "has": "func (p *provider) POSTData("}]` |  |  |  |  |  |
| Authenticating proxy connector | autenticazione |  | Connector registry |  | Trusts the identity an authenticating reverse proxy puts in the X-Remote-User headers. | connector/authproxy | `[{"at": "connector/authproxy/authproxy.go:39", "has": "X-Remote-User"}]` |  |  |  |  |  |
| Mock connectors | autenticazione |  | Connector registry |  | The mockCallback and mockPassword connectors for development and tests. | connector/mock | `[{"at": "server/connector.go:28", "has": "mockCallback"}, {"at": "config.dev.yaml:25", "has": "mockCallback"}]` |  |  |  |  |  |
| Login method page | schermata |  | Identity server | Browser | Lists the connectors a client may use, one button each. | web/templates/login.html | `[{"at": "web/templates/login.html:8", "has": "{{ $c.URL }}"}]` |  |  |  |  |  |
| Password login page | schermata |  | Identity server | Browser | Username and password form of a password connector. | web/templates/password.html | `[{"at": "web/templates/password.html:5", "has": "action=\"{{ .PostURL }}\""}]` |  |  |  |  |  |
| Consent page | schermata |  | Identity server | Browser | Grant access and cancel buttons for the requested scopes. | web/templates/approval.html | `[{"at": "web/templates/approval.html:25", "has": "value=\"approve\""}]` |  |  |  |  |  |
| Device code page | schermata |  | Identity server | Browser | Form where the user types the user code shown by a device, and the success page. | web/templates/device.html, web/templates/device_success.html | `[{"at": "web/templates/device.html:8", "has": "name=\"user_code\""}]` |  |  |  |  |  |
| TOTP verification page | schermata |  | Identity server | Browser | QR code for enrollment and the one-time code form. | web/templates/totp_verify.html | `[{"at": "web/templates/totp_verify.html:19", "has": "name=\"totp\""}]` |  |  |  |  |  |
| WebAuthn verification page | schermata |  | Identity server | Browser | Page whose script registers or asserts a WebAuthn credential through the browser. | web/templates/webauthn_verify.html | `[{"at": "web/templates/webauthn_verify.html:102", "has": "/mfa/webauthn/register/begin"}]` |  |  |  |  |  |
| Logout page | schermata |  | Identity server | Browser | Logout confirmation and logged-out page. | web/templates/logout.html | `[{"at": "web/templates/logout.html:10", "has": "<form method=\"post\""}]` |  |  |  |  |  |
| Home page | schermata |  | Identity server | Browser | Landing page with the signed-in user, a log out button and the discovery link. | web/templates/home.html | `[{"at": "web/templates/home.html:72", "has": "OpenID configuration"}]` |  |  |  |  |  |
| Error and out-of-band code pages | schermata |  | Identity server | Browser | The error page and the page that shows an authorization code for the out-of-band redirect URI. | web/templates/error.html, web/templates/oob.html | `[{"at": "server/templates/templates.go:25", "has": "error.html"}, {"at": "server/templates/templates.go:24", "has": "oob.html"}]` |  |  |  |  |  |
| Expired data garbage collection | lavoro a orario |  | Identity server |  | Every 5 minutes by default deletes expired auth requests, auth codes, device requests, device tokens and auth sessions. | server/server.go::startGarbageCollection | `[{"at": "server/server.go:162", "has": "5*time.Minute"}, {"at": "server/server.go:422", "has": "s.storage.GarbageCollect(ctx, now())"}]` |  |  |  |  |  |
| Signing key rotation | lavoro a orario |  | Token signer |  | Every 30 seconds the local signer checks the keys and rotates them when they are due (every 6 hours by default). | server/signer/rotation.go, server/signer/local.go::Start | `[{"at": "server/signer/local.go:84", "has": "time.After(time.Second * 30)"}, {"at": "cmd/dex/serve.go:373", "has": "6h"}]` |  |  |  |  |  |
| Storage health check | lavoro a orario |  | Telemetry server |  | Every 15 seconds writes and reads a probe record to tell /healthz whether storage works. | cmd/dex/serve.go | `[{"at": "cmd/dex/serve.go:501", "has": "gosundheit.ExecutionPeriod(15*time.Second)"}]` |  |  |  |  |  |
| Storage | database |  | Dex |  | The storage interface behind every record, opened from the storage section of the configuration. | storage/storage.go, storage/health.go | `[{"at": "storage/storage.go:79", "has": "type Storage interface"}, {"at": "cmd/dex/serve.go:217", "has": "c.Storage.Config.Open(logger)"}]` |  |  |  |  |  |
| SQL storage backend | database |  | Storage | SQLite, Postgres, Mysql | database/sql backend for SQLite, PostgreSQL and MySQL with hand-written migrations. | storage/sql | `[{"at": "storage/sql/migrate.go:87", "has": "create table client"}]` |  |  |  |  |  |
| Ent storage backend | database |  | Storage | SQLite, Postgres, Mysql | entgo.io backend for SQLite, PostgreSQL and MySQL, chosen by the ent_enabled feature flag. | storage/ent | `[{"at": "cmd/dex/config.go:503", "has": "new(ent.SQLite3)"}, {"at": "storage/ent/postgres.go:64", "has": "entSQL.Open(\"postgres\""}]` |  |  |  |  |  |
| etcd storage backend | database |  | Storage | etcd | Keeps every record as a key in etcd. | storage/etcd | `[{"at": "storage/etcd/config.go:79", "has": "clientv3.New(cfg)"}]` |  |  |  |  |  |
| Kubernetes storage backend | database |  | Storage | Kubernetes | Keeps every record as a custom resource in the Kubernetes API. | storage/kubernetes, scripts/manifests/crds | `[{"at": "storage/kubernetes/storage.go:105", "has": "newClient(cluster, user, namespace"}]` |  |  |  |  |  |
| In-memory storage backend | database |  | Storage |  | Keeps every record in process memory, lost at restart. | storage/memory | `[{"at": "storage/memory/memory.go:17", "has": "func New(logger *slog.Logger) storage.Storage"}]` |  |  |  |  |  |
| Client | entità |  | Storage | Storage | A registered OAuth2 client: id, secret, redirect URIs, trusted peers, public flag, allowed connectors. | storage/storage.go::Client, store:storage/client | `[{"at": "storage/storage.go:163", "has": "type Client struct"}]` |  |  |  |  |  |
| Auth request | entità |  | Storage | Storage | An authorization request in progress: client, scopes, redirect URI, chosen connector, claims once logged in. | storage/storage.go::AuthRequest, store:storage/auth_request | `[{"at": "storage/storage.go:282", "has": "type AuthRequest struct"}]` |  |  |  |  |  |
| Auth code | entità |  | Storage | Storage | A one-time authorization code with the claims it stands for. | storage/storage.go::AuthCode, store:storage/auth_code | `[{"at": "storage/storage.go:351", "has": "type AuthCode struct"}]` |  |  |  |  |  |
| Refresh token | entità |  | Storage | Storage | A refresh token with its client, claims, connector data and rotation state. | storage/storage.go::RefreshToken, store:storage/refresh_token | `[{"at": "storage/storage.go:395", "has": "type RefreshToken struct"}]` |  |  |  |  |  |
| Password | entità |  | Storage | Storage | An email, bcrypt hash, username and user id for the local password database. | storage/storage.go::Password, store:storage/password | `[{"at": "storage/storage.go:583", "has": "type Password struct"}]` |  |  |  |  |  |
| Offline session | entità |  | Storage | Storage | Per user and connector, the refresh token of each client and the connector data. | storage/storage.go::OfflineSessions, store:storage/offline_session | `[{"at": "storage/storage.go:567", "has": "type OfflineSessions struct"}]` |  |  |  |  |  |
| Connector configuration | entità |  | Storage | Storage | A connector's id, type, name and JSON configuration. | storage/storage.go::Connector, store:storage/connector | `[{"at": "storage/storage.go:621", "has": "type Connector struct"}]` |  |  |  |  |  |
| Signing keys | entità |  | Storage | Storage | The current signing key, the verification keys still published and the next rotation time. | storage/storage.go::Keys, store:storage/keys | `[{"at": "storage/storage.go:652", "has": "type Keys struct"}]` |  |  |  |  |  |
| Device request | entità |  | Storage | Storage | A pending device authorization with its user code and device code. | storage/storage.go::DeviceRequest, store:storage/device_request | `[{"at": "storage/storage.go:686", "has": "type DeviceRequest struct"}]` |  |  |  |  |  |
| Device token | entità |  | Storage | Storage | The status and, once approved, the token response a device polls for. | storage/storage.go::DeviceToken, store:storage/device_token | `[{"at": "storage/storage.go:702", "has": "type DeviceToken struct"}]` |  |  |  |  |  |
| User identity | entità |  | Storage | Storage | Per user and connector: the last claims, the consents given, the TOTP secret and the WebAuthn credentials. | storage/storage.go::UserIdentity, store:storage/user_identity | `[{"at": "storage/storage.go:474", "has": "type UserIdentity struct"}]` |  |  |  |  |  |
| Auth session | entità |  | Storage | Storage | A browser session with the clients it signed into and its logout state. | storage/storage.go::AuthSession, store:storage/auth_session | `[{"at": "storage/storage.go:526", "has": "type AuthSession struct"}]` |  |  |  |  |  |
| Example client app | applicazione |  | Dex | Browser | Web OIDC client for trying dex: sign-in, every grant, token tools, back-channel logout and an admin page over the gRPC API. | examples/example-app | `[{"at": "examples/example-app/main.go:27", "has": "example-app"}, {"at": "examples/example-app/main.go:68", "has": "http://127.0.0.1:5555"}]` |  |  |  |  |  |
| gRPC client example | applicazione |  | Dex |  | Command-line program that creates, lists, verifies and deletes a password and a client over the gRPC API with mutual TLS. | examples/grpc-client | `[{"at": "examples/grpc-client/client.go:189", "has": "newDexClient(\"127.0.0.1:5557\""}]` |  |  |  |  |  |
| Container entrypoint | altro |  | Dex |  | The image's entrypoint: renders the configuration template with gomplate from DEX_* variables, then runs dex serve. | cmd/docker-entrypoint, Dockerfile, config.docker.yaml | `[{"at": "Dockerfile:84", "has": "docker-entrypoint"}, {"at": "cmd/docker-entrypoint/main.go:58", "has": "gomplate"}]` |  |  |  |  |  |
| End user | attore | external |  |  | A person who signs in through dex to a client application. |  | `[{"at": "web/templates/login.html:8", "has": "{{ $c.URL }}"}]` | web/templates/login.html, web/templates/password.html |  |  |  |  |
| Operator | attore | external |  |  | The person who configures and runs dex and administers it over the gRPC API. |  | `[{"at": "cmd/dex/serve.go:80", "has": "dex serve config.yaml"}]` | cmd/dex/serve.go, Dockerfile |  |  |  |  |
| Browser | dispositivo | external |  |  | The user agent that follows dex's redirects and shows its pages. |  | `[{"at": "web/templates/header.html:8", "has": "static/main.css"}]` | web/templates/header.html, web/templates/webauthn_verify.html |  |  |  |  |
| Relying party application | applicazione | external |  |  | Any application registered as a client of dex. |  | `[{"at": "server/authflow/response.go:43", "has": "authReq.RedirectURI"}]` | server/grants/grants.go:186, server/authflow/response.go:114, server/backchannel/backchannel.go:135 | piattaforma di integrazione | OAuth2 and OpenID Connect client that sends users to dex and receives their tokens | browser redirects to /auth and back, server calls to /token, /userinfo and /token/introspect, back-channel logout POSTs from dex |  |
| SQLite | database | external |  |  | The embedded SQLite engine when storage type is sqlite3. |  | `[{"at": "storage/sql/sqlite.go:32", "has": "sql.Open(\"sqlite3\", s.File)"}]` | storage/sql/sqlite.go:32, storage/ent/sqlite.go:29, config.dev.yaml:6, config.docker.yaml:6 | provider | default database, a file | embedded driver, no server | sqlite |
| Postgres | database | external |  |  | A PostgreSQL server when storage type is postgres. |  | `[{"at": "storage/sql/config.go:168", "has": "sql.Open(\"postgres\", dataSourceName)"}]` | storage/sql/config.go:168, storage/ent/postgres.go:64, docker-compose.yaml:30 | provider | database server | database/sql or ent connection | postgresql |
| Mysql | database | external |  |  | A MySQL server when storage type is mysql. |  | `[{"at": "storage/sql/config.go:269", "has": "sql.Open(\"mysql\", cfg.FormatDSN())"}]` | storage/sql/config.go:269, storage/ent/mysql.go:78, docker-compose.yaml:13 | provider | database server | database/sql or ent connection | mysql |
| etcd | database | external |  |  | An etcd cluster when storage type is etcd. |  | `[{"at": "storage/etcd/config.go:79", "has": "clientv3.New(cfg)"}]` | storage/etcd/config.go:79, docker-compose.yaml:37 | provider | key-value store for every record | etcd v3 client | etcd |
| Kubernetes | servizio o API | external |  |  | A Kubernetes cluster when storage type is kubernetes. |  | `[{"at": "storage/kubernetes/storage.go:105", "has": "newClient(cluster, user, namespace"}]` | storage/kubernetes/storage.go:105, storage/kubernetes/client.go, scripts/manifests/crds | provider | API server that holds dex's custom resources | REST calls to the custom resource endpoints, in cluster or from a kubeconfig | kubernetes |
| Vault transit engine | servizio o API | external |  |  | A HashiCorp Vault or OpenBao server with a transit key. |  | `[{"at": "server/signer/vault.go:161", "has": "transit/sign/%s"}]` | server/signer/vault.go:162, server/signer/vault.go:205, docker-compose.yaml:59 | provider | holds the signing key and signs tokens when the signer is vault | transit sign and keys API through the OpenBao client, Vault or OpenBao | hashicorp_vault |
| GitHub OAuth | autenticazione | external |  |  | GitHub or GitHub Enterprise. |  | `[{"at": "connector/github/github.go:190", "has": "/login/oauth/authorize"}]` | connector/github/github.go:190, connector/github/github.go:238, connector/github/github.go:632 | provider | upstream identity provider of the GitHub connector | OAuth2 redirect and code exchange, then REST API reads | github.oauth |
| GitLab OAuth | autenticazione | external |  |  | gitlab.com or a GitLab instance. |  | `[{"at": "connector/gitlab/gitlab.go:325", "has": "/api/v4/user"}]` | connector/gitlab/gitlab.go:196, connector/gitlab/gitlab.go:325 | provider | upstream identity provider of the GitLab connector | OAuth2 redirect and code exchange, then REST API reads | gitlab.oauth |
| Google OAuth | autenticazione | external |  |  | Google accounts. |  | `[{"at": "connector/google/google.go:82", "has": "oidc.NewProvider(ctx, issuerURL)"}]` | connector/google/google.go:82, connector/google/google.go:209 | provider | upstream identity provider of the Google connector | OpenID Connect redirect and code exchange | google.oauth |
| Google Admin Directory API | servizio o API | external |  |  | The Google Workspace Admin SDK Directory API. |  | `[{"at": "connector/google/google.go:19", "has": "google.golang.org/api/admin/directory/v1"}]` | connector/google/google.go:19, connector/google/google.go:314 | provider | source of a Google user's groups | API calls with a service account | google |
| Microsoft Entra ID OAuth | autenticazione | external |  |  | Microsoft Entra ID tenants. |  | `[{"at": "connector/microsoft/microsoft.go:192", "has": "/oauth2/v2.0/authorize"}]` | connector/microsoft/microsoft.go:192, connector/microsoft/microsoft.go:293 | provider | upstream identity provider of the Microsoft connector | OAuth2 redirect and code exchange | microsoft-entra-oauth |
| Microsoft Graph | servizio o API | external |  |  | The Microsoft Graph API. |  | `[{"at": "connector/microsoft/microsoft.go:113", "has": "https://graph.microsoft.com"}]` | connector/microsoft/microsoft.go:501, connector/microsoft/microsoft.go:638 | provider | source of a Microsoft user's profile and groups | REST calls with the user's access token | microsoft |
| Linkedin | autenticazione | external |  |  | LinkedIn accounts. |  | `[{"at": "connector/linkedin/linkedin.go:19", "has": "https://api.linkedin.com/v2"}]` | connector/linkedin/linkedin.go:80, connector/linkedin/linkedin.go:198 | provider | upstream identity provider of the LinkedIn connector | OAuth2 redirect and code exchange, then REST API reads | linkedin |
| Atlassian Bitbucket | autenticazione | external |  |  | Bitbucket Cloud accounts. |  | `[{"at": "connector/bitbucketcloud/bitbucketcloud.go:103", "has": "/site/oauth2/authorize"}]` | connector/bitbucketcloud/bitbucketcloud.go:149, connector/bitbucketcloud/bitbucketcloud.go:302 | provider | upstream identity provider of the Bitbucket Cloud connector | OAuth2 redirect and code exchange, then REST API reads | atlassian.bitbucket |
| Gitea | autenticazione | external |  |  | gitea.com or a Gitea instance. |  | `[{"at": "connector/gitea/gitea.go:396", "has": "/api/v1/user"}]` | connector/gitea/gitea.go:137, connector/gitea/gitea.go:396 | provider | upstream identity provider of the Gitea connector | OAuth2 redirect and code exchange, then REST API reads | gitea |
| Red Hat OpenShift | autenticazione | external |  |  | The OAuth server of an OpenShift cluster. |  | `[{"at": "connector/openshift/openshift.go:197", "has": "oauth2Cfg.Exchange(ctx"}]` | connector/openshift/openshift.go:127, connector/openshift/openshift.go:197, connector/openshift/openshift.go:263 | provider | upstream identity provider of the OpenShift connector | OAuth2 redirect and code exchange, then a user API read | red-hat-openshift |
| Atlassian Crowd | autenticazione | external |  |  | An Atlassian Crowd server. |  | `[{"at": "connector/atlassiancrowd/atlassiancrowd.go:423", "has": "/rest/usermanagement/1"}]` | connector/atlassiancrowd/atlassiancrowd.go:219, connector/atlassiancrowd/atlassiancrowd.go:423 | provider | user directory of the Atlassian Crowd connector | REST calls with the application's credentials | atlassian |
| OpenStack Keystone | autenticazione | external |  |  | An OpenStack Keystone identity service. |  | `[{"at": "connector/keystone/keystone.go:230", "has": "http.NewRequest(\"POST\", authTokenURL"}]` | connector/keystone/keystone.go:230, connector/keystone/keystone.go:260, connector/keystone/keystone.go:294 | provider | identity service of the Keystone connector | REST calls: token request with the user's password, then user and group reads | openstack |
| LDAP directory | autenticazione | external |  |  | An LDAP server such as OpenLDAP or Active Directory. |  | `[{"at": "connector/ldap/ldap.go:585", "has": "conn.Search(req)"}]` | connector/ldap/ldap.go:448, connector/ldap/ldap.go:585, docker-compose.yaml:46 | provider | user and group directory of the LDAP connector | LDAP or LDAPS search and bind |  |
| OpenID Connect provider | autenticazione | external |  |  | Any OpenID Connect provider named by its issuer URL. |  | `[{"at": "connector/oidc/oidc.go:555", "has": "c.oauth2Config.Exchange(ctx, q.Get(\"code\"), opts...)"}]` | connector/oidc/oidc.go:162, connector/oidc/oidc.go:555 | provider | upstream identity provider of the OpenID Connect connector | OpenID Connect discovery, redirect and code exchange |  |
| OAuth2 provider | autenticazione | external |  |  | Any OAuth2 provider named by its endpoints. |  | `[{"at": "connector/oauth/oauth.go:134", "has": "oauth2Config.AuthCodeURL(state)"}]` | connector/oauth/oauth.go:134, connector/oauth/oauth.go:153 | provider | upstream identity provider of the OAuth2 connector | OAuth2 redirect and code exchange, then a user info read |  |
| SAML identity provider | autenticazione | external |  |  | The SAML IdP named by its SSO URL. |  | `[{"at": "connector/saml/saml.go:467", "has": "return p.ssoURL"}]` | connector/saml/saml.go:447, server/authflow/login.go:217 | provider | upstream identity provider of the SAML connector | SAML 2.0 HTTP-POST binding through the browser |  |
| Authenticating proxy | autenticazione | external |  |  | A proxy in front of dex that sets the user headers. |  | `[{"at": "connector/authproxy/authproxy.go:17", "has": "X-Remote-User"}]` | connector/authproxy/authproxy.go:39, server/authflow/handler.go:63 | provider | reverse proxy that authenticates the user before dex | X-Remote-User request headers on /callback/{connector} |  |
| Prometheus | servizio o API | external |  |  | A Prometheus server that scrapes the telemetry server. |  | `[{"at": "cmd/dex/serve.go:482", "has": "promhttp.HandlerFor(prometheusRegistry"}]` | cmd/dex/serve.go:482, config.dev.yaml:12 | piattaforma di integrazione | collector of dex's metrics | scrapes GET /metrics on the telemetry port | prometheus |
| Github Actions | servizio o API | external |  |  | The CI of the project. |  | `[{"at": ".github/workflows/ci.yaml:1", "has": "name: CI"}]` | .github/workflows/ci.yaml, .github/workflows/release.yaml, .github/workflows/artifacts.yaml | provider | continuous integration and release | workflows on pushes, pull requests and version tags | github.actions |
| GitHub Container Registry | servizio o API | external |  |  | ghcr.io/dexidp/dex. |  | `[{"at": ".github/workflows/artifacts.yaml:72", "has": "ghcr.io/"}]` | .github/workflows/artifacts.yaml:72, .github/workflows/artifacts.yaml:114 | provider | registry of the container image | image push from the artifacts workflow |  |
| Docker Hub | servizio o API | external |  |  | docker.io/dexidp/dex. |  | `[{"at": ".github/workflows/artifacts.yaml:80", "has": "'dexidp/dex'"}]` | .github/workflows/artifacts.yaml:80, .github/workflows/artifacts.yaml:120 | provider | registry of the container image | image push from the artifacts workflow | docker-hub |

## 4. Flows

### Upstream OAuth2 and OpenID Connect sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | End user, Login method page, Authorization and login endpoints, Connector registry, Connector configuration, Auth request, GitHub connector, GitLab connector, Google connector, Microsoft connector, LinkedIn connector, Bitbucket Cloud connector, Gitea connector, OpenShift connector, OpenID Connect connector, OAuth2 connector, GitHub OAuth, GitLab OAuth, Google OAuth, Google Admin Directory API, Microsoft Entra ID OAuth, Microsoft Graph, Linkedin, Atlassian Bitbucket, Gitea, Red Hat OpenShift, OpenID Connect provider, OAuth2 provider, Offline session, Session manager, Auth session, Mock connectors |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login method page | button of a connector (GET /auth/{connector}) |
| rotta | Authorization and login endpoints | GET /callback with the upstream code and the state |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Auth request | the identity's claims recorded on the auth request |
| cambio di stato | Offline session | offline session of the user and connector created or updated |
| cambio di stato | Auth session | browser session created or extended when sessions are enabled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | End user | Login method page | choice of an upstream provider | attiva | web/templates/login.html:8 | {{ $c.URL }} |
| 2 | Login method page | Authorization and login endpoints | GET /auth/{connector} with the client's authorization request | chiama | server/authflow/handler.go:58 | "/auth/{connector}" |
| 3 | Authorization and login endpoints | Auth request | new auth request bound to the chosen connector | scrive | server/authflow/login.go:89 | h.Storage.CreateAuthRequest(ctx, *authReq) |
| 4 | Authorization and login endpoints | Connector registry | connector id | chiama | server/authflow/login.go:61 | h.Connectors.Get(ctx, connID) |
| 5 | Connector configuration | Connector registry | type and JSON configuration of the connector | legge | server/connectors/connectors.go:100 | c.storage.GetConnector(ctx, id) |
| 6 | Authorization and login endpoints | GitHub connector | scopes, callback URL and auth request id as state, for the upstream login URL | chiama | server/authflow/login.go:165 | conn.LoginURL(scopes, h.IssuerURL.AbsURL("/callback"), authReq.ID) |
| 7 | Authorization and login endpoints | GitHub connector | upstream callback request with the code | chiama | server/authflow/callback.go:75 | conn.HandleCallback( |
| 8 | Authorization and login endpoints | GitLab connector | upstream callback request with the code | chiama | server/authflow/callback.go:75 | conn.HandleCallback( |
| 9 | Authorization and login endpoints | Google connector | upstream callback request with the code | chiama | server/authflow/callback.go:75 | conn.HandleCallback( |
| 10 | Authorization and login endpoints | Microsoft connector | upstream callback request with the code | chiama | server/authflow/callback.go:75 | conn.HandleCallback( |
| 11 | Authorization and login endpoints | LinkedIn connector | upstream callback request with the code | chiama | server/authflow/callback.go:75 | conn.HandleCallback( |
| 12 | Authorization and login endpoints | Bitbucket Cloud connector | upstream callback request with the code | chiama | server/authflow/callback.go:75 | conn.HandleCallback( |
| 13 | Authorization and login endpoints | Gitea connector | upstream callback request with the code | chiama | server/authflow/callback.go:75 | conn.HandleCallback( |
| 14 | Authorization and login endpoints | OpenShift connector | upstream callback request with the code | chiama | server/authflow/callback.go:75 | conn.HandleCallback( |
| 15 | Authorization and login endpoints | OpenID Connect connector | upstream callback request with the code | chiama | server/authflow/callback.go:75 | conn.HandleCallback( |
| 16 | Authorization and login endpoints | OAuth2 connector | upstream callback request with the code | chiama | server/authflow/callback.go:75 | conn.HandleCallback( |
| 17 | Authorization and login endpoints | Mock connectors | callback request answered with a fixed test identity | chiama | server/authflow/callback.go:75 | conn.HandleCallback( |
| 18 | GitHub connector | GitHub OAuth | authorization code exchanged for an access token | chiama | connector/github/github.go:238 | oauth2Config.Exchange(ctx, q.Get("code")) |
| 19 | GitHub connector | GitHub OAuth | user profile, organisations and teams | chiama | connector/github/github.go:632 | c.apiURL+"/user" |
| 20 | GitLab connector | GitLab OAuth | authorization code exchanged for an access token | chiama | connector/gitlab/gitlab.go:196 | oauth2Config.Exchange(ctx, q.Get("code")) |
| 21 | Google connector | Google OAuth | authorization code exchanged for an ID token | chiama | connector/google/google.go:209 | c.oauth2Config.Exchange(r.Context(), q.Get("code")) |
| 22 | Google connector | Google Admin Directory API | groups of the user's email | chiama | connector/google/google.go:314 | PageToken(groupsList.NextPageToken).Do() |
| 23 | Microsoft connector | Microsoft Entra ID OAuth | authorization code exchanged for an access token | chiama | connector/microsoft/microsoft.go:293 | oauth2Config.Exchange(ctx, q.Get("code")) |
| 24 | Microsoft connector | Microsoft Graph | user profile | chiama | connector/microsoft/microsoft.go:501 | /v1.0/me |
| 25 | LinkedIn connector | Linkedin | authorization code exchanged for an access token | chiama | connector/linkedin/linkedin.go:80 | c.oauth2Config.Exchange(ctx, q.Get("code")) |
| 26 | Bitbucket Cloud connector | Atlassian Bitbucket | authorization code exchanged for an access token | chiama | connector/bitbucketcloud/bitbucketcloud.go:149 | oauth2Config.Exchange(ctx, q.Get("code")) |
| 27 | Gitea connector | Gitea | authorization code exchanged for an access token | chiama | connector/gitea/gitea.go:137 | oauth2Config.Exchange(ctx, q.Get("code")) |
| 28 | OpenShift connector | Red Hat OpenShift | authorization code exchanged for an access token | chiama | connector/openshift/openshift.go:197 | oauth2Cfg.Exchange(ctx, q.Get("code")) |
| 29 | OpenID Connect connector | OpenID Connect provider | authorization code exchanged for an ID token | chiama | connector/oidc/oidc.go:555 | c.oauth2Config.Exchange(ctx, q.Get("code"), opts...) |
| 30 | OAuth2 connector | OAuth2 provider | authorization code exchanged for an access token | chiama | connector/oauth/oauth.go:153 | oauth2Config.Exchange(ctx, q.Get("code")) |
| 31 | Authorization and login endpoints | Auth request | claims of the logged-in identity | scrive | server/authflow/finalize.go:67 | h.Storage.UpdateAuthRequest(ctx, authReq.ID, updater) |
| 32 | Authorization and login endpoints | Offline session | offline session of the user and connector | scrive | server/authflow/finalize.go:108 | h.Storage.CreateOfflineSessions(ctx, offlineSessions) |
| 33 | Authorization and login endpoints | Session manager | logged-in identity for the browser session | chiama | server/authflow/callback.go:109 | h.Sessions.CreateOrUpdateAuthSession( |
| 34 | Session manager | Auth session | new auth session | scrive | server/session/session.go:274 | m.Storage.CreateAuthSession(ctx, newSession) |

### Password sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | End user, Password login page, Authorization and login endpoints, Local password database, Password, LDAP connector, LDAP directory, Keystone connector, OpenStack Keystone, Atlassian Crowd connector, Atlassian Crowd, Auth request |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Password login page | Login button of the password form (POST /auth/{connector}/login) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Auth request | the identity's claims recorded on the auth request |
| valore mostrato | Password login page | the form again with an invalid-credentials message |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Authorization and login endpoints | Password login page | password form of the connector | attiva | server/authflow/password.go:97 | h.Templates.Password( |
| 2 | End user | Password login page | username or email and password | attiva | web/templates/password.html:16 | name="password" |
| 3 | Password login page | Authorization and login endpoints | POST /auth/{connector}/login | chiama | web/templates/password.html:5 | action="{{ .PostURL }}" |
| 4 | Authorization and login endpoints | Local password database | username and password | chiama | server/authflow/password.go:105 | pwConn.Login(r.Context(), scopes, username, password) |
| 5 | Password | Local password database | bcrypt hash and user id of the email | legge | server/connectors/password.go:43 | db.s.GetPassword(ctx, email) |
| 6 | Authorization and login endpoints | LDAP connector | username and password | chiama | server/authflow/password.go:105 | pwConn.Login( |
| 7 | LDAP connector | LDAP directory | search for the user entry | chiama | connector/ldap/ldap.go:585 | conn.Search(req) |
| 8 | LDAP connector | LDAP directory | bind with the user's DN and password | chiama | connector/ldap/ldap.go:631 | conn.Bind(user.DN, password) |
| 9 | Authorization and login endpoints | Keystone connector | username and password | chiama | server/authflow/password.go:105 | pwConn.Login( |
| 10 | Keystone connector | OpenStack Keystone | token request with the user's password | chiama | connector/keystone/keystone.go:230 | http.NewRequest("POST", authTokenURL |
| 11 | Authorization and login endpoints | Atlassian Crowd connector | username and password | chiama | server/authflow/password.go:105 | pwConn.Login( |
| 12 | Atlassian Crowd connector | Atlassian Crowd | user authentication and group requests | chiama | connector/atlassiancrowd/atlassiancrowd.go:423 | /rest/usermanagement/1 |
| 13 | Authorization and login endpoints | Auth request | claims of the identity | scrive | server/authflow/password.go:118 | h.finalizeLogin(r.Context(), identity, authReq, conn.Connector) |

### SAML sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Authorization and login endpoints, SAML connector, Browser, SAML identity provider, Auth request |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Authorization and login endpoints | GET /auth/{connector} for a SAML connector |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Auth request | the asserted identity recorded on the auth request |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Authorization and login endpoints | SAML connector | scopes and auth request id for a signed AuthnRequest | chiama | server/authflow/login.go:202 | conn.POSTData(scopes, authReq.ID) |
| 2 | Authorization and login endpoints | Browser | self-submitting form with SAMLRequest and RelayState | trasferisce | server/authflow/login.go:218 | name="SAMLRequest" |
| 3 | Browser | SAML identity provider | POST of the SAMLRequest to the SSO URL | chiama | server/authflow/login.go:222 | document.forms[0].submit() |
| 4 | SAML identity provider | Authorization and login endpoints | SAMLResponse and RelayState posted to /callback | trasferisce | server/authflow/callback.go:28 | r.PostFormValue("RelayState") |
| 5 | Auth request | Authorization and login endpoints | auth request named by the RelayState | legge | server/authflow/callback.go:37 | h.Storage.GetAuthRequest(ctx, authID) |
| 6 | Authorization and login endpoints | SAML connector | SAMLResponse to validate | chiama | server/authflow/callback.go:82 | conn.HandlePOST( |
| 7 | Authorization and login endpoints | Auth request | claims of the asserted identity | scrive | server/authflow/finalize.go:67 | h.Storage.UpdateAuthRequest(ctx, authReq.ID, updater) |

### Authenticating proxy sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Authenticating proxy, Authorization and login endpoints, Authenticating proxy connector |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Authorization and login endpoints | GET /callback/{connector} behind the proxy |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Authorization and login endpoints | redirect to the next step of the login |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Authenticating proxy | Authorization and login endpoints | request carrying the X-Remote-User headers | trasferisce | server/authflow/handler.go:67 | "/callback/{connector}" |
| 2 | Authorization and login endpoints | Authenticating proxy connector | callback request whose headers name the user | chiama | server/authflow/callback.go:75 | conn.HandleCallback( |

### Authorization response to the client

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Authorization and login endpoints, Auth request, Multi-factor authentication endpoints, Consent endpoint, Auth code, Token issuer, Relying party application, Error and out-of-band code pages |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Authorization and login endpoints | GET /auth?req=... once the login step is done |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Auth code | one-time authorization code stored |
| valore restituito | Relying party application | redirect with the code or, in the implicit and hybrid flows, the tokens |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Auth request | Authorization and login endpoints | auth request with the logged-in claims | legge | server/authflow/dispatch.go:27 | h.Storage.GetAuthRequest(ctx, r.FormValue("req")) |
| 2 | Authorization and login endpoints | Multi-factor authentication endpoints | redirect to the MFA step the client requires | attiva | server/authflow/dispatch.go:79 | h.buildMFAURL(authReq) |
| 3 | Authorization and login endpoints | Consent endpoint | redirect to the approval step | attiva | server/authflow/dispatch.go:91 | h.buildApprovalURL(authReq) |
| 4 | Authorization and login endpoints | Auth request | auth request deleted once answered | scrive | server/authflow/response.go:34 | h.Storage.DeleteAuthRequest(ctx, authReq.ID) |
| 5 | Authorization and login endpoints | Auth code | authorization code with the claims | scrive | server/authflow/response.go:174 | h.Storage.CreateAuthCode(ctx, resp.code) |
| 6 | Authorization and login endpoints | Token issuer | claims for the access and ID tokens of the implicit and hybrid flows | chiama | server/authflow/response.go:222 | h.Issuer.SignIDToken(ctx |
| 7 | Authorization and login endpoints | Error and out-of-band code pages | code shown for the out-of-band redirect URI | attiva | server/authflow/response.go:182 | oauth2.RedirectURIOOB |
| 8 | Authorization and login endpoints | Relying party application | redirect to the client's redirect URI with code, state or tokens | trasferisce | server/authflow/response.go:114 | http.Redirect(w, r, u.String(), http.StatusSeeOther) |

### Authorization code exchange

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Relying party application, Token endpoint, Client, Auth code, Token issuer, Token signer, Signing keys, Vault transit engine, Refresh token, Offline session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Token endpoint | POST /token with grant_type authorization_code |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Relying party application | access token, ID token and, with offline_access, a refresh token |
| cambio di stato | Auth code | the code deleted |
| cambio di stato | Refresh token | a refresh token stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Relying party application | Token endpoint | code, redirect URI, PKCE verifier and client credentials | chiama | server/grants/grants.go:186 | m.HandleCORS("/token", h.handleToken) |
| 2 | Client | Token endpoint | client record and secret to authenticate | legge | server/grants/clientauth.go:36 | s.GetClient(ctx, id) |
| 3 | Auth code | Token endpoint | claims bound to the code | legge | server/grants/authcode.go:51 | g.storage.GetAuthCode(ctx, req.Code) |
| 4 | Token endpoint | Auth code | code deleted after use | scrive | server/grants/authcode.go:87 | s.DeleteAuthCode(ctx, authCode.ID) |
| 5 | Token endpoint | Token issuer | claims to mint the token set | chiama | server/grants/authcode.go:72 | issueTokens(ctx, g.logger, g.issuer, auth, authCode.ID, withRefresh) |
| 6 | Token issuer | Token signer | JWT payload to sign | chiama | server/tokens/issuer.go:201 | i.signer.SignWithType(ctx, payload, typ) |
| 7 | Signing keys | Token signer | current signing key of the local signer | legge | server/signer/local.go:106 | l.storage.GetKeys(ctx) |
| 8 | Token signer | Vault transit engine | hash of the payload to sign with the transit key | chiama | server/signer/vault.go:162 | v.client.Logical().WriteWithContext(ctx, signPath, data) |
| 9 | Token issuer | Refresh token | new refresh token | scrive | server/tokens/refresh_store.go:51 | rt.storage.CreateRefresh(ctx, refresh) |
| 10 | Token issuer | Offline session | refresh token id of the client | scrive | server/tokens/refresh_store.go:83 | rt.storage.CreateOfflineSessions(ctx, offlineSessions) |
| 11 | Token endpoint | Relying party application | token response | trasferisce | server/grants/grants.go:263 | resp.Write(w) |

### Refresh token grant

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Relying party application, Token endpoint, Token issuer, Refresh token, Offline session, User identity, GitHub connector, GitHub OAuth, LDAP connector, LDAP directory, Local password database, Password |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Token endpoint | POST /token with grant_type refresh_token |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Refresh token | the refresh token rotated |
| valore restituito | Relying party application | new access, ID and refresh tokens |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Relying party application | Token endpoint | refresh token and client credentials | chiama | server/grants/grants.go:204 | r.PostFormValue("grant_type") |
| 2 | Refresh token | Token issuer | stored refresh token named by the presented one | legge | server/tokens/refresh_lookup.go:30 | s.GetRefresh(ctx, token.RefreshId) |
| 3 | User identity | Token endpoint | last claims of the user and connector | legge | server/grants/refresh.go:97 | g.storage.GetUserIdentity(ctx, refreshToken.Claims.UserID, refreshToken.ConnectorID) |
| 4 | Offline session | Token endpoint | offline session and connector data | legge | server/grants/refresh.go:195 | g.storage.GetOfflineSessions(ctx, refreshToken.Claims.UserID, refreshToken.ConnectorID) |
| 5 | Token endpoint | GitHub connector | identity to refresh upstream | chiama | server/grants/refresh.go:296 | refreshConn.Refresh( |
| 6 | GitHub connector | GitHub OAuth | user, organisations and teams read again | chiama | connector/github/github.go:393 | c.getGroups(ctx, client, s.Groups, user.Login) |
| 7 | Token endpoint | LDAP connector | identity to refresh upstream | chiama | server/grants/refresh.go:296 | refreshConn.Refresh( |
| 8 | LDAP connector | LDAP directory | user entry searched again | chiama | connector/ldap/ldap.go:830 | conn.Search(req) |
| 9 | Token endpoint | Local password database | identity to refresh | chiama | server/grants/refresh.go:296 | refreshConn.Refresh( |
| 10 | Password | Local password database | current password record of the email | legge | server/connectors/password.go:70 | db.s.GetPassword(ctx, identity.Email) |
| 11 | Token endpoint | Token issuer | refreshed claims to sign | chiama | server/grants/refresh.go:165 | g.issuer.SignAccessToken(ctx, auth) |
| 12 | Token issuer | Refresh token | rotated token and last-used time | scrive | server/tokens/refresh_store.go:210 | rt.storage.UpdateRefreshToken(ctx, storageToken.ID, claim) |
| 13 | Token endpoint | Relying party application | token response | trasferisce | server/grants/grants.go:263 | resp.Write(w) |

### Resource owner password grant

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Relying party application, Token endpoint, Client, Local password database, LDAP connector, LDAP directory, Token issuer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Token endpoint | POST /token with grant_type password |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Relying party application | tokens for the user whose password was checked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Relying party application | Token endpoint | username, password, scopes and client credentials | chiama | server/grants/grants.go:204 | r.PostFormValue("grant_type") |
| 2 | Client | Token endpoint | client record and secret to authenticate | legge | server/grants/clientauth.go:36 | s.GetClient(ctx, id) |
| 3 | Token endpoint | Local password database | username and password | chiama | server/grants/password.go:66 | passwordConnector.Login(ctx |
| 4 | Token endpoint | LDAP connector | username and password | chiama | server/grants/password.go:66 | passwordConnector.Login(ctx |
| 5 | LDAP connector | LDAP directory | bind with the user's DN and password | chiama | connector/ldap/ldap.go:631 | conn.Bind(user.DN, password) |
| 6 | Token endpoint | Token issuer | claims of the identity | chiama | server/grants/password.go:99 | issueTokens(ctx, g.logger, g.issuer |
| 7 | Token endpoint | Relying party application | token response | trasferisce | server/grants/grants.go:263 | resp.Write(w) |

### Client credentials grant

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Relying party application, Token endpoint, Client, Token issuer, Token signer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Token endpoint | POST /token with grant_type client_credentials |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Relying party application | access token whose subject is the client |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Relying party application | Token endpoint | client id, secret and scopes | chiama | server/grants/grants.go:204 | r.PostFormValue("grant_type") |
| 2 | Client | Token endpoint | confidential client record | legge | server/grants/clientauth.go:36 | s.GetClient(ctx, id) |
| 3 | Token endpoint | Token issuer | claims built from the client | chiama | server/grants/clientcredentials.go:81 | issueTokens(ctx, g.logger, g.issuer, auth, "", false) |
| 4 | Token issuer | Token signer | JWT payload to sign | chiama | server/tokens/issuer.go:201 | i.signer.SignWithType(ctx, payload, typ) |
| 5 | Token endpoint | Relying party application | token response | trasferisce | server/grants/grants.go:263 | resp.Write(w) |

### Token exchange grant

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Relying party application, Token endpoint, OpenID Connect connector, GitLab connector, Token issuer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Token endpoint | POST /token with grant_type urn:ietf:params:oauth:grant-type:token-exchange |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Relying party application | a dex ID or access token for an upstream token |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Relying party application | Token endpoint | subject token issued upstream and the connector id | chiama | server/grants/grants.go:204 | r.PostFormValue("grant_type") |
| 2 | Token endpoint | OpenID Connect connector | subject token to verify against the upstream provider | chiama | server/grants/tokenexchange.go:72 | teConn.TokenIdentity( |
| 3 | Token endpoint | GitLab connector | subject token to verify against GitLab, the other connector with TokenIdentity (connector/gitlab/gitlab.go) | chiama | server/grants/tokenexchange.go:72 | teConn.TokenIdentity( |
| 4 | Token endpoint | Token issuer | claims of the verified identity | chiama | server/grants/tokenexchange.go:109 | g.issuer.SignIDToken(ctx, auth, "", "") |
| 5 | Token endpoint | Relying party application | exchanged token | trasferisce | server/grants/grants.go:263 | resp.Write(w) |

### Device authorization

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Relying party application, Device authorization endpoints, Device request, Device token, End user, Device code page, Authorization and login endpoints, Auth code, Token endpoint |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Device authorization endpoints | POST /device/code from a device |
| controllo dell'interfaccia | Device code page | user code form submitted |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Device token | status complete with the token response |
| valore restituito | Relying party application | tokens returned to the polling device |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Relying party application | Device authorization endpoints | client id and scopes | chiama | server/device/device.go:61 | "/device/code" |
| 2 | Device authorization endpoints | Device request | user code, device code, client and scopes | scrive | server/device/device.go:179 | h.Storage.CreateDeviceRequest(ctx |
| 3 | Device authorization endpoints | Device token | pending token record polled by the device | scrive | server/device/device.go:191 | h.Storage.CreateDeviceToken(ctx |
| 4 | End user | Device code page | user code shown on the device | attiva | web/templates/device.html:8 | name="user_code" |
| 5 | Device code page | Device authorization endpoints | POST /device/auth/verify_code | chiama | web/templates/device.html:5 | action="{{ .PostURL }}" |
| 6 | Device request | Device authorization endpoints | device request of the user code | legge | server/device/device.go:279 | h.Storage.GetDeviceRequest(ctx, userCode) |
| 7 | Device authorization endpoints | Authorization and login endpoints | redirect to /auth for the device's client | attiva | server/device/device.go:294 | path.Join(u.Path, "/auth") |
| 8 | Auth code | Device authorization endpoints | code returned to /device/callback | legge | server/device/device.go:352 | h.Storage.GetAuthCode(ctx, code) |
| 9 | Device authorization endpoints | Device token | token response and complete status | scrive | server/device/device.go:432 | h.Storage.UpdateDeviceToken(ctx, deviceReq.DeviceCode, updater) |
| 10 | Relying party application | Token endpoint | poll with the device code | chiama | server/grants/grants.go:204 | r.PostFormValue("grant_type") |
| 11 | Device token | Token endpoint | status and token response | legge | server/grants/devicecode.go:50 | g.storage.GetDeviceToken(ctx, req.DeviceCode) |
| 12 | Token endpoint | Device token | last poll time | scrive | server/grants/devicecode.go:78 | g.storage.UpdateDeviceToken(ctx, req.DeviceCode, updater) |

### Userinfo request

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Relying party application, Userinfo endpoint, Token signer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Userinfo endpoint | GET or POST /userinfo with a bearer access token |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Relying party application | claims of the token |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Relying party application | Userinfo endpoint | bearer access token | chiama | server/userinfo/userinfo.go:25 | m.HandleCORS("/userinfo", h.handle) |
| 2 | Token signer | Userinfo endpoint | validation keys to verify the token | legge | server/userinfo/userinfo.go:40 | signer.KeySet{Signer: h.Signer |
| 3 | Userinfo endpoint | Relying party application | claims of the verified token | trasferisce | server/userinfo/userinfo.go:56 | w.Write(claims) |

### Token introspection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Relying party application, Token introspection endpoint, Client |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Token introspection endpoint | POST /token/introspect |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Relying party application | active flag and claims of the token |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Relying party application | Token introspection endpoint | token and client credentials | chiama | server/introspection/introspection.go:181 | m.HandleCORS("/token/introspect", h.handle) |
| 2 | Client | Token introspection endpoint | client the token was issued to | legge | server/introspection/introspection.go:334 | h.Storage.GetClient(ctx, clientID) |
| 3 | Token introspection endpoint | Relying party application | introspection response | trasferisce | server/introspection/introspection.go:406 | w.Write(rawJSON) |

### Discovery and key publication

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Relying party application, Discovery and signing keys endpoints, Token signer, Signing keys, Vault transit engine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Discovery and signing keys endpoints | GET /.well-known/openid-configuration and GET /keys |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Relying party application | provider metadata and the JSON Web Key Set |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Relying party application | Discovery and signing keys endpoints | metadata and key set requests | chiama | server/discovery/discovery.go:52 | /.well-known/openid-configuration |
| 2 | Token signer | Discovery and signing keys endpoints | public verification keys | legge | server/discovery/discovery.go:92 | h.Signer.ValidationKeys(ctx) |
| 3 | Signing keys | Token signer | stored signing and verification keys | legge | server/signer/local.go:124 | l.storage.GetKeys(ctx) |
| 4 | Vault transit engine | Token signer | public keys of the transit key versions | legge | server/signer/vault.go:205 | v.client.Logical().ReadWithContext(ctx, path) |
| 5 | Discovery and signing keys endpoints | Relying party application | JSON Web Key Set | trasferisce | server/discovery/discovery.go:122 | w.Write(data) |

### Multi-factor authentication

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Authorization and login endpoints, Client, Multi-factor authentication endpoints, User identity, TOTP verification page, WebAuthn verification page, End user, Auth request |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Multi-factor authentication endpoints | GET /mfa?req=... after the first factor |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User identity | TOTP secret confirmed or WebAuthn credential added |
| cambio di stato | Auth request | MFA step marked done |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Client | Authorization and login endpoints | MFA chain the client requires | legge | server/authflow/dispatch.go:104 | h.Storage.GetClient(ctx, clientID) |
| 2 | Authorization and login endpoints | Multi-factor authentication endpoints | redirect to the MFA step | attiva | server/authflow/dispatch.go:79 | h.buildMFAURL(authReq) |
| 3 | User identity | Multi-factor authentication endpoints | enrolled TOTP secret and WebAuthn credentials | legge | server/mfa/handler.go:82 | h.Storage.GetUserIdentity(ctx, authReq.Claims.UserID, authReq.ConnectorID) |
| 4 | Multi-factor authentication endpoints | TOTP verification page | QR code to enroll or the code form | attiva | server/mfa/totp.go:243 | h.Templates.TOTPVerify( |
| 5 | End user | TOTP verification page | one-time code from the authenticator app | attiva | web/templates/totp_verify.html:19 | name="totp" |
| 6 | TOTP verification page | Multi-factor authentication endpoints | POST /mfa/totp | chiama | web/templates/totp_verify.html:14 | action="{{ .PostURL }}" |
| 7 | Multi-factor authentication endpoints | User identity | confirmed TOTP secret | scrive | server/mfa/totp.go:147 | h.Storage.UpdateUserIdentity( |
| 8 | Multi-factor authentication endpoints | WebAuthn verification page | register or login page | attiva | server/mfa/webauthn.go:420 | h.Templates.WebAuthnVerify(r, w, mode, mfa.authenticatorID) |
| 9 | End user | WebAuthn verification page | authenticator gesture | attiva | web/templates/webauthn_verify.html:134 | /mfa/webauthn/login/begin |
| 10 | WebAuthn verification page | Multi-factor authentication endpoints | registration options request and attestation | chiama | web/templates/webauthn_verify.html:102 | /mfa/webauthn/register/begin |
| 11 | WebAuthn verification page | Multi-factor authentication endpoints | login options request and assertion | chiama | web/templates/webauthn_verify.html:153 | /mfa/webauthn/login/finish |
| 12 | Multi-factor authentication endpoints | User identity | new WebAuthn credential | scrive | server/mfa/webauthn.go:199 | h.Storage.UpdateUserIdentity( |
| 13 | Multi-factor authentication endpoints | Auth request | completed MFA step | scrive | server/mfa/handler.go:186 | h.Storage.UpdateAuthRequest(ctx, authReqID |

### Consent to the requested scopes

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Authorization and login endpoints, Consent endpoint, Auth request, Client, Consent page, End user, User identity |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Consent page | Grant Access or Cancel button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User identity | the approved scopes remembered for the client |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Authorization and login endpoints | Consent endpoint | redirect to /approval | attiva | server/authflow/dispatch.go:91 | h.buildApprovalURL(authReq) |
| 2 | Auth request | Consent endpoint | requested scopes and claims | legge | server/consent/consent.go:70 | h.Storage.GetAuthRequest(ctx, r.FormValue("req")) |
| 3 | Client | Consent endpoint | client name | legge | server/consent/consent.go:95 | h.Storage.GetClient(ctx, authReq.ClientID) |
| 4 | Consent endpoint | Consent page | client name, user and scopes | attiva | server/consent/consent.go:101 | h.Templates.Approval( |
| 5 | End user | Consent page | approval or refusal | attiva | web/templates/approval.html:25 | value="approve" |
| 6 | Consent page | Consent endpoint | POST /approval with req and approval | chiama | web/templates/approval.html:23 | <form method="post"> |
| 7 | Consent endpoint | User identity | consented scopes of the client | scrive | server/consent/consent.go:112 | h.Storage.UpdateUserIdentity( |
| 8 | Consent endpoint | Authorization and login endpoints | continue to the authorization response | attiva | server/consent/consent.go:122 | h.buildApprovedURL(authReq) |

### Logout with back-channel notification

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Relying party application, Logout endpoints, Client, Logout page, End user, OpenID Connect connector, OpenID Connect provider, Back-channel logout notifier, Token signer, Auth session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Logout endpoints | GET or POST /logout from a client's end-session redirect |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Auth session | the browser session deleted |
| valore restituito | Relying party application | a logout token POSTed to each client of the session |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Relying party application | Logout endpoints | id_token_hint, post_logout_redirect_uri and state | attiva | server/logout/logout.go:97 | r.FormValue("post_logout_redirect_uri") |
| 2 | Client | Logout endpoints | registered post-logout redirect URIs | legge | server/logout/logout.go:150 | h.Storage.GetClient(ctx, clientID) |
| 3 | Logout endpoints | Logout page | confirmation prompt | attiva | server/logout/logout.go:137 | h.Templates.Logout(r, w, "", false, true) |
| 4 | End user | Logout page | logout confirmation | attiva | web/templates/logout.html:10 | <form method="post" |
| 5 | Logout endpoints | OpenID Connect connector | callback URI for the upstream end-session URL | chiama | server/logout/logout.go:496 | basicConn.LogoutURL(ctx, callbackURI) |
| 6 | Logout endpoints | OpenID Connect provider | redirect to the upstream end-session endpoint | attiva | server/logout/logout.go:182 | http.Redirect(w, r, redirectURL, http.StatusSeeOther) |
| 7 | Logout endpoints | Back-channel logout notifier | ended auth session | chiama | server/logout/logout.go:191 | h.Backchannel.Notify(ctx, authSession) |
| 8 | Back-channel logout notifier | Token signer | logout token claims | chiama | server/backchannel/backchannel.go:184 | n.Signer.Sign(ctx, payload) |
| 9 | Back-channel logout notifier | Relying party application | POST of the logout token to the back-channel logout URI | chiama | server/backchannel/backchannel.go:135 | http.NewRequestWithContext(ctx, http.MethodPost, client.BackchannelLogoutURI |
| 10 | Logout endpoints | Auth session | session deleted | scrive | server/logout/logout.go:539 | h.Storage.DeleteAuthSession(ctx, session.ID) |

### Example client sign-in and back-channel logout

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | End user, Example client app, Authorization and login endpoints, Token endpoint, Back-channel logout notifier |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Example client app | Login button (POST /login) |
| rotta | Example client app | POST /backchannel-logout from dex |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Example client app | the tokens and claims of the signed-in user, cleared on back-channel logout |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | End user | Example client app | scopes and options of the login form | attiva | examples/example-app/server/server.go:200 | "POST /login" |
| 2 | Example client app | Authorization and login endpoints | redirect to /auth with state and PKCE challenge | attiva | examples/example-app/server/authcode.go:162 | AuthCodeURL(pending.State, opts...) |
| 3 | Example client app | Token endpoint | code exchange | chiama | examples/example-app/server/authcode.go:237 | .Exchange(ctx, code, opts...) |
| 4 | Back-channel logout notifier | Example client app | logout token | chiama | examples/example-app/server/backchannel.go:48 | r.PostFormValue("logout_token") |

### Client and password administration over gRPC

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Operator, gRPC client example, Example client app, gRPC management API, Client, Password |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | gRPC management API | RPC /api.Dex/CreateClient, UpdateClient, DeleteClient, ListClients, CreatePassword, VerifyPassword and the other client and password methods |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Client | client created, updated or deleted |
| cambio di stato | Password | password created, updated or deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | gRPC client example | CA certificate, client certificate and key | attiva | examples/grpc-client/client.go:186 | Please provide CA & client certificates and client key |
| 2 | gRPC client example | gRPC management API | CreatePassword request | chiama | examples/grpc-client/client.go:60 | cli.CreatePassword(context.TODO(), createReq) |
| 3 | gRPC client example | gRPC management API | CreateClient, ListClients and DeleteClient requests | chiama | examples/grpc-client/client.go:143 | cli.CreateClient(context.TODO(), createReq) |
| 4 | Operator | Example client app | client form of the admin page | attiva | examples/example-app/server/server.go:242 | "POST /admin/client/create" |
| 5 | Example client app | gRPC management API | CreateClient request | chiama | examples/example-app/server/admin.go:341 | s.admin.api.CreateClient( |
| 6 | gRPC management API | Client | new client | scrive | server/apiserver/clients.go:66 | d.s.CreateClient(ctx, c) |
| 7 | gRPC management API | Client | updated client | scrive | server/apiserver/clients.go:87 | d.s.UpdateClient(ctx, req.Id |
| 8 | gRPC management API | Client | client deleted | scrive | server/apiserver/clients.go:130 | d.s.DeleteClient(ctx, req.Id) |
| 9 | Client | gRPC management API | list of clients | legge | server/apiserver/clients.go:142 | d.s.ListClients(ctx) |
| 10 | gRPC management API | Password | new password with its bcrypt hash | scrive | server/apiserver/passwords.go:49 | d.s.CreatePassword(ctx, p) |
| 11 | Password | gRPC management API | password checked by VerifyPassword | legge | server/apiserver/passwords.go:165 | d.s.GetPassword(ctx, req.Email) |

### Connector administration over gRPC

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Operator, Example client app, gRPC management API, Connector configuration, Connector registry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | gRPC management API | RPC /api.Dex/CreateConnector, UpdateConnector, DeleteConnector and ListConnectors (feature flag api_connectors_crud) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Connector configuration | connector created, updated or deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Example client app | connector form of the admin page | attiva | examples/example-app/server/server.go:249 | "POST /admin/connector/create" |
| 2 | Example client app | gRPC management API | CreateConnector request | chiama | examples/example-app/server/admin.go:611 | s.admin.api.CreateConnector( |
| 3 | gRPC management API | Connector configuration | new connector | scrive | server/apiserver/connectors.go:59 | d.s.CreateConnector(ctx, c) |
| 4 | gRPC management API | Connector configuration | updated connector | scrive | server/apiserver/connectors.go:128 | d.s.UpdateConnector(ctx, req.Id, updater) |
| 5 | gRPC management API | Connector configuration | connector deleted | scrive | server/apiserver/connectors.go:148 | d.s.DeleteConnector(ctx, req.Id) |
| 6 | Connector configuration | Connector registry | connector opened on its next use | legge | server/connectors/connectors.go:100 | c.storage.GetConnector(ctx, id) |

### Session, identity and consent administration over gRPC

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Operator, Example client app, gRPC management API, Auth session, User identity, Refresh token, Offline session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | gRPC management API | RPC /api.Dex/DeleteAuthSession, TerminateSessionsByUser, DeleteUserIdentity, ResetMFA, RevokeConsent, RevokeRefresh and the other session and identity methods |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Auth session | sessions deleted |
| cambio di stato | User identity | identity deleted, MFA reset or consent revoked |
| cambio di stato | Refresh token | refresh token revoked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Example client app | session form of the admin page | attiva | examples/example-app/server/server.go:252 | "POST /admin/session/delete" |
| 2 | Example client app | gRPC management API | DeleteAuthSession request | chiama | examples/example-app/server/admin.go:690 | s.admin.api.DeleteAuthSession( |
| 3 | Example client app | gRPC management API | ResetMFA request | chiama | examples/example-app/server/admin.go:731 | s.admin.api.ResetMFA( |
| 4 | Example client app | gRPC management API | RevokeConsent request | chiama | examples/example-app/server/admindetail.go:189 | s.admin.api.RevokeConsent( |
| 5 | Example client app | gRPC management API | RevokeRefresh request | chiama | examples/example-app/server/admin.go:455 | s.admin.api.RevokeRefresh( |
| 6 | gRPC management API | Auth session | session deleted | scrive | server/apiserver/sessions.go:119 | d.s.DeleteAuthSession(ctx, req.Id) |
| 7 | gRPC management API | User identity | MFA secrets and credentials cleared | scrive | server/apiserver/mfa.go:80 | d.s.UpdateUserIdentity(ctx, req.UserId, req.ConnectorId |
| 8 | gRPC management API | User identity | consent of a client removed | scrive | server/apiserver/sessions.go:214 | d.s.UpdateUserIdentity(ctx, req.UserId, req.ConnectorId |
| 9 | gRPC management API | User identity | identity deleted | scrive | server/apiserver/identities.go:141 | d.s.DeleteUserIdentity(ctx, req.UserId, req.ConnectorId) |
| 10 | gRPC management API | Offline session | refresh token of the client removed from the session | scrive | server/apiserver/refresh.go:72 | d.s.UpdateOfflineSessions(ctx, id.UserId, id.ConnId, updater) |
| 11 | gRPC management API | Refresh token | refresh token deleted | scrive | server/apiserver/refresh.go:88 | d.s.DeleteRefresh(ctx, refreshID) |

### Server start

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Operator, Container entrypoint, Identity server, Storage, Client, Password, Connector configuration, Connector registry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Container entrypoint | container start, or dex serve run by hand |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Identity server | HTTP, HTTPS, gRPC and telemetry listeners open |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Container entrypoint | container start with the DEX_* variables | attiva | Dockerfile:84 | ENTRYPOINT ["/usr/local/bin/docker-entrypoint"] |
| 2 | Container entrypoint | Identity server | dex serve with the configuration rendered by gomplate | attiva | Dockerfile:85 | "dex", "serve" |
| 3 | Identity server | Storage | storage section of the configuration | chiama | cmd/dex/serve.go:217 | c.Storage.Config.Open(logger) |
| 4 | Identity server | Client | static clients of the configuration layered over storage | usa | cmd/dex/serve.go:261 | storage.WithStaticClients(s, clients) |
| 5 | Identity server | Password | static passwords of the configuration layered over storage | usa | cmd/dex/serve.go:268 | storage.WithStaticPasswords(s, passwords, logger) |
| 6 | Identity server | Connector configuration | static connectors and the local connector layered over storage | usa | cmd/dex/serve.go:303 | storage.WithStaticConnectors(s, storageConnectors) |
| 7 | Identity server | Connector registry | every configured connector opened | chiama | server/server.go:192 | s.connectors.Open(conn) |

### Signing key rotation

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Signing key rotation, Signing keys |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Signing key rotation | every 30 seconds |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Signing keys | new signing key, the old one kept as a verification key |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signing keys | Signing key rotation | current keys and next rotation time | legge | server/signer/rotation.go:121 | k.GetKeys(context.Background()) |
| 2 | Signing key rotation | Signing keys | rotated key set | scrive | server/signer/rotation.go:143 | k.Storage.UpdateKeys(context.Background() |

### Expired data garbage collection

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Expired data garbage collection, Storage, SQL storage backend, Auth request, Auth code, Device request, Device token, Auth session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Expired data garbage collection | every 5 minutes unless gcFrequency says otherwise |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Auth request | expired rows deleted |
| cambio di stato | Auth code | expired rows deleted |
| cambio di stato | Auth session | sessions past their absolute or idle expiry deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Expired data garbage collection | Storage | current time | chiama | server/server.go:422 | s.storage.GarbageCollect(ctx, now()) |
| 2 | Storage | SQL storage backend | garbage collection on the configured backend | usa | cmd/dex/config.go:504 | new(sql.Postgres) |
| 3 | SQL storage backend | Auth request | expired auth requests deleted | scrive | storage/sql/crud.go:92 | delete from auth_request where expiry < $1 |
| 4 | SQL storage backend | Auth code | expired auth codes deleted | scrive | storage/sql/crud.go:100 | delete from auth_code where expiry < $1 |
| 5 | SQL storage backend | Device request | expired device requests deleted | scrive | storage/sql/crud.go:108 | delete from device_request where expiry < $1 |
| 6 | SQL storage backend | Device token | expired device tokens deleted | scrive | storage/sql/crud.go:116 | delete from device_token where expiry < $1 |
| 7 | SQL storage backend | Auth session | expired auth sessions deleted | scrive | storage/sql/crud.go:124 | delete from auth_session where absolute_expiry < $1 OR idle_expiry < $2 |

### Health checks and metrics

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Prometheus, Telemetry server, Storage health check, Storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Telemetry server | GET /metrics, /healthz, /healthz/live and /healthz/ready |
| orario | Storage health check | every 15 seconds |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Telemetry server | Prometheus metrics and health status |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Prometheus | Telemetry server | scrape of the metrics | chiama | cmd/dex/serve.go:482 | telemetryRouter.Handle("/metrics" |
| 2 | Storage health check | Storage | probe write and read | chiama | cmd/dex/serve.go:499 | storage.NewCustomHealthCheckFunc(serverConfig.Storage |
| 3 | Storage health check | Telemetry server | result of the storage check | legge | cmd/dex/serve.go:486 | gosundheithttp.HandleHealthJSON(healthChecker) |

### Continuous integration and image release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Identity server, GitHub Container Registry, Docker Hub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push to master or pull request (CI), push of a vX.Y.Z tag (release) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | GitHub Container Registry | multi-architecture image pushed and signed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Identity server | go test with the race detector against the database, LDAP, Keystone, Vault and kind services | attiva | .github/workflows/ci.yaml:131 | make testall |
| 2 | Github Actions | GitHub Container Registry | multi-architecture container image | trasferisce | .github/workflows/artifacts.yaml:128 | docker/build-push-action |
| 3 | Github Actions | Docker Hub | the same image under dexidp/dex | trasferisce | .github/workflows/artifacts.yaml:80 | 'dexidp/dex' |

### Storage backend connection

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Identity server, Storage, SQL storage backend, Ent storage backend, etcd storage backend, Kubernetes storage backend, In-memory storage backend, SQLite, Postgres, Mysql, etcd, Kubernetes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Identity server | dex serve opens the storage of its configuration |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Storage | connection to the chosen backend opened |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Identity server | Storage | storage type and configuration | chiama | cmd/dex/serve.go:217 | c.Storage.Config.Open(logger) |
| 2 | Storage | SQL storage backend | sqlite3, postgres or mysql without the ent flag | usa | cmd/dex/config.go:504 | new(sql.Postgres) |
| 3 | Storage | Ent storage backend | sqlite3, postgres or mysql with the ent flag | usa | cmd/dex/config.go:504 | new(ent.Postgres) |
| 4 | Storage | etcd storage backend | type etcd | usa | cmd/dex/config.go:500 | new(etcd.Etcd) |
| 5 | Storage | Kubernetes storage backend | type kubernetes | usa | cmd/dex/config.go:501 | new(kubernetes.Config) |
| 6 | Storage | In-memory storage backend | type memory | usa | cmd/dex/config.go:502 | new(memory.Config) |
| 7 | SQL storage backend | Postgres | connection with the data source name | chiama | storage/sql/config.go:168 | sql.Open("postgres", dataSourceName) |
| 8 | SQL storage backend | Mysql | connection with the DSN | chiama | storage/sql/config.go:269 | sql.Open("mysql", cfg.FormatDSN()) |
| 9 | SQL storage backend | SQLite | database file opened | chiama | storage/sql/sqlite.go:32 | sql.Open( |
| 10 | Ent storage backend | Postgres | connection | chiama | storage/ent/postgres.go:64 | Open( |
| 11 | Ent storage backend | Mysql | connection | chiama | storage/ent/mysql.go:78 | entSQL.Open("mysql" |
| 12 | Ent storage backend | SQLite | database file opened | chiama | storage/ent/sqlite.go:29 | Open( |
| 13 | etcd storage backend | etcd | client of the endpoints | chiama | storage/etcd/config.go:79 | clientv3.New(cfg) |
| 14 | Kubernetes storage backend | Kubernetes | API client for the dex custom resources | chiama | storage/kubernetes/storage.go:105 | newClient(cluster, user, namespace |

### Home page

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | End user, Home endpoint, Home page, Discovery and signing keys endpoints |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Home endpoint | GET / of the issuer |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Home page | links to the discovery document and to logout |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | End user | Home endpoint | GET of the issuer root | chiama | server/home/home.go:33 | m.HandleCORS("/", h.handle) |
| 2 | Home endpoint | Home page | issuer links | attiva | server/home/home.go:67 | h.Templates.Home(r, w, data) |
| 3 | Home page | Discovery and signing keys endpoints | link to the OpenID configuration | chiama | web/templates/home.html:72 | OpenID configuration |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | yes |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| go-module | . | go.mod |
| go-module | api/v2 | api/v2/go.mod |
| go-module | examples | examples/go.mod |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | build | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/dexidp/dex | module | app | web | yes | . | go | go.mod | go.sum | go, html, css, yaml, protobuf, shell | `[{"tool": "go", "version": "1.27.0", "declared_in": "go.mod:3"}, {"tool": "go", "version": "1.27.4-alpine3.24", "declared_in": "Dockerfile:5"}, {"tool": "go", "version": "1.27", "declared_in": ".github/workflows/ci.yaml:110"}]` | golang, gorilla-mux, grpc, protobuf, cobra, go-oidc, go-jose, go-ldap, gokrb5, goxmldsig, go-webauthn, otp, cel-go, sprig, entgo, sqlite, postgresql, mysql, etcd, openbao, prometheus, go-sundheit, testify, gotestsum, golangci-lint, docker, gomplate | `{"command": "dex serve /etc/dex/config.docker.yaml", "declared_in": "Dockerfile:85", "port": 5556}` | `{"command": "make testall", "declared_in": ".github/workflows/ci.yaml:131", "runner": "go test", "source": "ci"}` | `{"command": "make build", "declared_in": "Makefile:34"}` | Dex, an OpenID Connect identity provider: the dex server with its OAuth2/OIDC endpoints, login, consent and device pages, gRPC management API, upstream connectors and storage backends. |
| github.com/dexidp/dex/api/v2 | module | library |  | no | api/v2 | go | api/v2/go.mod | api/v2/go.sum | go, protobuf | `[{"tool": "go", "version": "1.26.0", "declared_in": "api/v2/go.mod:3"}]` | golang, grpc, protobuf |  |  |  | Generated Go gRPC client and messages of Dex's management API (api.proto). |
| github.com/dexidp/dex/examples | support | example |  | no | examples | go | examples/go.mod | examples/go.sum | go, html, javascript, css, yaml, shell | `[{"tool": "go", "version": "1.26.0", "declared_in": "examples/go.mod:3"}]` | golang, go-oidc, oauth2, grpc, cobra |  |  | `{"command": "make examples", "declared_in": "Makefile:36"}` | Example clients of Dex: an OIDC web app, a gRPC API client, and sample configurations for Kubernetes, LDAP and the OIDC conformance suite. |

## 7. Edges between modules

| kind | from | to | declared_in | via |
| --- | --- | --- | --- | --- |
| dependency | github.com/dexidp/dex | github.com/dexidp/dex/api/v2 | go.mod:154 | local-replace |
| dependency | github.com/dexidp/dex/examples | github.com/dexidp/dex/api/v2 | examples/go.mod:27 | local-replace |

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
|  | database | go.mod:30, cmd/dex/config.go:503, config.dev.yaml:4 | sqlite | storage/sql/sqlite.go::SQLite3, storage/ent/sqlite.go::SQLite3 |
|  | database | go.mod:28, cmd/dex/config.go:504, docker-compose.yaml:30, .github/workflows/ci.yaml:18 | postgresql | storage/sql/config.go::Postgres, storage/ent/postgres.go::Postgres |
|  | database | go.mod:18, cmd/dex/config.go:505, docker-compose.yaml:13, .github/workflows/ci.yaml:34 | mysql | storage/sql/config.go::MySQL, storage/ent/mysql.go::MySQL |
|  | database | go.mod:40, cmd/dex/config.go:500, docker-compose.yaml:37, .github/workflows/ci.yaml:70 | etcd | storage/etcd/config.go::Etcd |
|  | servizio o API | cmd/dex/config.go:501, scripts/manifests/crds/oauth2clients.yaml, .github/workflows/ci.yaml:125 | kubernetes | storage/kubernetes/storage.go::Config, storage/kubernetes/client.go |
|  | servizio o API | cmd/dex/config.go:572, docker-compose.yaml:59, .github/workflows/ci.yaml:86 | hashicorp_vault | server/signer/vault.go::vaultSigner |
|  | servizio o API | go.mod:32, docker-compose.yaml:69, .github/workflows/ci.yaml:95 | openbao | server/signer/vault_integration_test.go |
|  | autenticazione | server/connector.go:32 | github.oauth | connector/github/github.go::githubConnector |
|  | autenticazione | server/connector.go:33 | gitlab.oauth | connector/gitlab/gitlab.go::gitlabConnector |
|  | autenticazione | server/connector.go:34 | google.oauth | connector/google/google.go::googleConnector |
|  | servizio o API | go.mod:45, connector/google/google.go:19 | google | connector/google/google.go::getGroups |
|  | autenticazione | server/connector.go:40 | microsoft-entra-oauth | connector/microsoft/microsoft.go::microsoftConnector |
|  | servizio o API | connector/microsoft/microsoft.go:113 | microsoft | connector/microsoft/microsoft.go::microsoftConnector |
|  | autenticazione | server/connector.go:39 | linkedin | connector/linkedin/linkedin.go::linkedInConnector |
|  | autenticazione | server/connector.go:41 | atlassian.bitbucket | connector/bitbucketcloud/bitbucketcloud.go::bitbucketConnector |
|  | autenticazione | server/connector.go:31 | gitea | connector/gitea/gitea.go::giteaConnector |
|  | autenticazione | server/connector.go:42 | red-hat-openshift | connector/openshift/openshift.go::openshiftConnector |
|  | autenticazione | server/connector.go:43 | atlassian | connector/atlassiancrowd/atlassiancrowd.go::crowdConnector |
|  | autenticazione | server/connector.go:27, .github/workflows/ci.yaml:79 | openstack | connector/keystone/keystone.go::conn |
| LDAP directory | autenticazione | server/connector.go:30, go.mod:17, docker-compose.yaml:46 |  | connector/ldap/ldap.go::ldapConnector |
| OpenID Connect provider | autenticazione | server/connector.go:35, go.mod:12 |  | connector/oidc/oidc.go::oidcConnector |
| OAuth2 provider | autenticazione | server/connector.go:36 |  | connector/oauth/oauth.go::oauthConnector |
| SAML identity provider | autenticazione | server/connector.go:37, go.mod:36 |  | connector/saml/saml.go::provider |
| Authenticating proxy | autenticazione | server/connector.go:38 |  | connector/authproxy/authproxy.go::callback |
|  | servizio o API | go.mod:35, config.dev.yaml:12 | prometheus | cmd/dex/serve.go::runServe |
|  | servizio o API | .github/workflows/ci.yaml:1, .github/workflows/release.yaml:1 | github.actions | .github/workflows/artifacts.yaml |
| GitHub Container Registry | servizio o API | .github/workflows/artifacts.yaml:72, .github/workflows/artifacts.yaml:114 |  | .github/workflows/artifacts.yaml |
|  | servizio o API | .github/workflows/artifacts.yaml:80 | docker-hub | .github/workflows/artifacts.yaml |
|  | altro | Makefile:176, .github/workflows/ci.yaml:125 | kind | storage/kubernetes/storage_test.go |

## 9. Entry points

### route

| module | method | path | handler | at | literal | listener |
| --- | --- | --- | --- | --- | --- | --- |
| github.com/dexidp/dex | * | /.well-known/openid-configuration | server/discovery/discovery.go::serveDocument | server/discovery/discovery.go:52 |  |  |
| github.com/dexidp/dex | * | /keys | server/discovery/discovery.go::Keys | server/discovery/discovery.go:53 |  |  |
| github.com/dexidp/dex | POST | /token | server/grants/grants.go::handleToken | server/grants/grants.go:186 |  |  |
| github.com/dexidp/dex | POST | /token/introspect | server/introspection/introspection.go::handle | server/introspection/introspection.go:181 |  |  |
| github.com/dexidp/dex | * | /userinfo | server/userinfo/userinfo.go::handle | server/userinfo/userinfo.go:25 |  |  |
| github.com/dexidp/dex | * | / | server/home/home.go::handle | server/home/home.go:33 |  |  |
| github.com/dexidp/dex | * | /auth | server/authflow/authorize.go::handleAuthorization | server/authflow/handler.go:57 |  |  |
| github.com/dexidp/dex | GET | /auth/{connector} | server/authflow/login.go::handleConnectorLogin | server/authflow/handler.go:58 |  |  |
| github.com/dexidp/dex | GET | /auth/{connector}/login | server/authflow/password.go::handlePasswordLogin | server/authflow/handler.go:59 |  |  |
| github.com/dexidp/dex | POST | /auth/{connector}/login | server/authflow/password.go::handlePasswordLogin | server/authflow/handler.go:59 |  |  |
| github.com/dexidp/dex | GET | /callback | server/authflow/callback.go::handleConnectorCallback | server/authflow/handler.go:63 |  |  |
| github.com/dexidp/dex | POST | /callback | server/authflow/callback.go::handleConnectorCallback | server/authflow/handler.go:63 |  |  |
| github.com/dexidp/dex | GET | /callback/{connector} | server/authflow/callback.go::handleConnectorCallback | server/authflow/handler.go:67 |  |  |
| github.com/dexidp/dex | POST | /callback/{connector} | server/authflow/callback.go::handleConnectorCallback | server/authflow/handler.go:67 |  |  |
| github.com/dexidp/dex | GET | /approval | server/consent/consent.go::handleApproval | server/consent/consent.go:37 |  |  |
| github.com/dexidp/dex | POST | /approval | server/consent/consent.go::handleApproval | server/consent/consent.go:37 |  |  |
| github.com/dexidp/dex | GET | /device | server/device/device.go::handleDeviceExchange | server/device/device.go:59 |  |  |
| github.com/dexidp/dex | POST | /device/auth/verify_code | server/device/device.go::verifyUserCode | server/device/device.go:60 |  |  |
| github.com/dexidp/dex | POST | /device/code | server/device/device.go::handleDeviceCode | server/device/device.go:61 |  |  |
| github.com/dexidp/dex | GET | /device/callback | server/device/device.go::handleDeviceCallback | server/device/device.go:62 | DeviceCallbackURI |  |
| github.com/dexidp/dex | GET | /logout | server/logout/logout.go::handleLogout | server/logout/logout.go:60 |  |  |
| github.com/dexidp/dex | POST | /logout | server/logout/logout.go::handleLogout | server/logout/logout.go:60 |  |  |
| github.com/dexidp/dex | * | /logout/callback | server/logout/logout.go::handleLogoutCallback | server/logout/logout.go:61 |  |  |
| github.com/dexidp/dex | * | /mfa | server/mfa/handler.go::handleMFA | server/mfa/handler.go:264 |  |  |
| github.com/dexidp/dex | GET | /mfa/totp | server/mfa/totp.go::handleTOTP | server/mfa/handler.go:265 |  |  |
| github.com/dexidp/dex | POST | /mfa/totp | server/mfa/totp.go::handleTOTP | server/mfa/handler.go:265 |  |  |
| github.com/dexidp/dex | GET | /mfa/webauthn | server/mfa/webauthn.go::handleWebAuthn | server/mfa/handler.go:266 |  |  |
| github.com/dexidp/dex | POST | /mfa/webauthn/register/begin | server/mfa/webauthn.go::handleWebAuthnRegisterBegin | server/mfa/handler.go:267 |  |  |
| github.com/dexidp/dex | POST | /mfa/webauthn/register/finish | server/mfa/webauthn.go::handleWebAuthnRegisterFinish | server/mfa/handler.go:268 |  |  |
| github.com/dexidp/dex | POST | /mfa/webauthn/login/begin | server/mfa/webauthn.go::handleWebAuthnLoginBegin | server/mfa/handler.go:269 |  |  |
| github.com/dexidp/dex | POST | /mfa/webauthn/login/finish | server/mfa/webauthn.go::handleWebAuthnLoginFinish | server/mfa/handler.go:270 |  |  |
| github.com/dexidp/dex | * | /healthz | server/server.go | server/server.go:366 |  |  |
| github.com/dexidp/dex | * | /static/* | server/server.go | server/server.go:374 |  |  |
| github.com/dexidp/dex | * | /theme/* | server/server.go | server/server.go:375 |  |  |
| github.com/dexidp/dex | * | /robots.txt | server/server.go | server/server.go:376 |  |  |
| github.com/dexidp/dex | * | /metrics | cmd/dex/serve.go | cmd/dex/serve.go:482 |  | telemetry |
| github.com/dexidp/dex | * | /healthz | cmd/dex/serve.go | cmd/dex/serve.go:487 |  | telemetry |
| github.com/dexidp/dex | * | /healthz/live | cmd/dex/serve.go | cmd/dex/serve.go:490 |  | telemetry |
| github.com/dexidp/dex | * | /healthz/ready | cmd/dex/serve.go | cmd/dex/serve.go:493 |  | telemetry |
| github.com/dexidp/dex | * | /debug/pprof/* | cmd/dex/serve.go::pprofHandler | cmd/dex/serve.go:768 |  | telemetry |
| github.com/dexidp/dex | * | /debug/pprof/cmdline | cmd/dex/serve.go::pprofHandler | cmd/dex/serve.go:769 |  | telemetry |
| github.com/dexidp/dex | * | /debug/pprof/profile | cmd/dex/serve.go::pprofHandler | cmd/dex/serve.go:770 |  | telemetry |
| github.com/dexidp/dex | * | /debug/pprof/symbol | cmd/dex/serve.go::pprofHandler | cmd/dex/serve.go:771 |  | telemetry |
| github.com/dexidp/dex | * | /debug/pprof/trace | cmd/dex/serve.go::pprofHandler | cmd/dex/serve.go:772 |  | telemetry |
| github.com/dexidp/dex | RPC | /api.Dex/GetClient | server/apiserver/clients.go::GetClient | api/v2/api_grpc.pb.go:22 |  |  |
| github.com/dexidp/dex | RPC | /api.Dex/CreateClient | server/apiserver/clients.go::CreateClient | api/v2/api_grpc.pb.go:23 |  |  |
| github.com/dexidp/dex | RPC | /api.Dex/UpdateClient | server/apiserver/clients.go::UpdateClient | api/v2/api_grpc.pb.go:24 |  |  |
| github.com/dexidp/dex | RPC | /api.Dex/DeleteClient | server/apiserver/clients.go::DeleteClient | api/v2/api_grpc.pb.go:25 |  |  |
| github.com/dexidp/dex | RPC | /api.Dex/ListClients | server/apiserver/clients.go::ListClients | api/v2/api_grpc.pb.go:26 |  |  |
| github.com/dexidp/dex | RPC | /api.Dex/CreatePassword | server/apiserver/passwords.go::CreatePassword | api/v2/api_grpc.pb.go:27 |  |  |
| github.com/dexidp/dex | RPC | /api.Dex/UpdatePassword | server/apiserver/passwords.go::UpdatePassword | api/v2/api_grpc.pb.go:28 |  |  |
| github.com/dexidp/dex | RPC | /api.Dex/DeletePassword | server/apiserver/passwords.go::DeletePassword | api/v2/api_grpc.pb.go:29 |  |  |
| github.com/dexidp/dex | RPC | /api.Dex/ListPasswords | server/apiserver/passwords.go::ListPasswords | api/v2/api_grpc.pb.go:30 |  |  |
| github.com/dexidp/dex | RPC | /api.Dex/CreateConnector | server/apiserver/connectors.go::CreateConnector | api/v2/api_grpc.pb.go:31 |  |  |
| github.com/dexidp/dex | RPC | /api.Dex/UpdateConnector | server/apiserver/connectors.go::UpdateConnector | api/v2/api_grpc.pb.go:32 |  |  |
| github.com/dexidp/dex | RPC | /api.Dex/DeleteConnector | server/apiserver/connectors.go::DeleteConnector | api/v2/api_grpc.pb.go:33 |  |  |
| github.com/dexidp/dex | RPC | /api.Dex/ListConnectors | server/apiserver/connectors.go::ListConnectors | api/v2/api_grpc.pb.go:34 |  |  |
| github.com/dexidp/dex | RPC | /api.Dex/GetVersion | server/apiserver/api.go::GetVersion | api/v2/api_grpc.pb.go:35 |  |  |
| github.com/dexidp/dex | RPC | /api.Dex/GetDiscovery | server/apiserver/api.go::GetDiscovery | api/v2/api_grpc.pb.go:36 |  |  |
| github.com/dexidp/dex | RPC | /api.Dex/ListRefresh | server/apiserver/refresh.go::ListRefresh | api/v2/api_grpc.pb.go:37 |  |  |
| github.com/dexidp/dex | RPC | /api.Dex/RevokeRefresh | server/apiserver/refresh.go::RevokeRefresh | api/v2/api_grpc.pb.go:38 |  |  |
| github.com/dexidp/dex | RPC | /api.Dex/VerifyPassword | server/apiserver/passwords.go::VerifyPassword | api/v2/api_grpc.pb.go:39 |  |  |
| github.com/dexidp/dex | RPC | /api.Dex/GetAuthSession | server/apiserver/sessions.go::GetAuthSession | api/v2/api_grpc.pb.go:40 |  |  |
| github.com/dexidp/dex | RPC | /api.Dex/ListAuthSessions | server/apiserver/sessions.go::ListAuthSessions | api/v2/api_grpc.pb.go:41 |  |  |
| github.com/dexidp/dex | RPC | /api.Dex/DeleteAuthSession | server/apiserver/sessions.go::DeleteAuthSession | api/v2/api_grpc.pb.go:42 |  |  |
| github.com/dexidp/dex | RPC | /api.Dex/TerminateSessionsByConnector | server/apiserver/sessions.go::TerminateSessionsByConnector | api/v2/api_grpc.pb.go:43 |  |  |
| github.com/dexidp/dex | RPC | /api.Dex/TerminateSessionsByUser | server/apiserver/sessions.go::TerminateSessionsByUser | api/v2/api_grpc.pb.go:44 |  |  |
| github.com/dexidp/dex | RPC | /api.Dex/GetUserIdentity | server/apiserver/identities.go::GetUserIdentity | api/v2/api_grpc.pb.go:45 |  |  |
| github.com/dexidp/dex | RPC | /api.Dex/ListUserIdentities | server/apiserver/identities.go::ListUserIdentities | api/v2/api_grpc.pb.go:46 |  |  |
| github.com/dexidp/dex | RPC | /api.Dex/DeleteUserIdentity | server/apiserver/identities.go::DeleteUserIdentity | api/v2/api_grpc.pb.go:47 |  |  |
| github.com/dexidp/dex | RPC | /api.Dex/ResetMFA | server/apiserver/mfa.go::ResetMFA | api/v2/api_grpc.pb.go:48 |  |  |
| github.com/dexidp/dex | RPC | /api.Dex/ListMFADevices | server/apiserver/mfa.go::ListMFADevices | api/v2/api_grpc.pb.go:49 |  |  |
| github.com/dexidp/dex | RPC | /api.Dex/DeleteWebAuthnCredential | server/apiserver/mfa.go::DeleteWebAuthnCredential | api/v2/api_grpc.pb.go:50 |  |  |
| github.com/dexidp/dex | RPC | /api.Dex/DeleteMFASecret | server/apiserver/mfa.go::DeleteMFASecret | api/v2/api_grpc.pb.go:51 |  |  |
| github.com/dexidp/dex | RPC | /api.Dex/RevokeConsent | server/apiserver/sessions.go::RevokeConsent | api/v2/api_grpc.pb.go:52 |  |  |
| github.com/dexidp/dex/examples | GET | /static/* | examples/example-app/server/server.go | examples/example-app/server/server.go:197 |  |  |
| github.com/dexidp/dex/examples | GET | / | examples/example-app/server/authcode.go::handleIndex | examples/example-app/server/server.go:199 |  |  |
| github.com/dexidp/dex/examples | POST | /login | examples/example-app/server/authcode.go::handleLogin | examples/example-app/server/server.go:200 |  |  |
| github.com/dexidp/dex/examples | GET | /logout | examples/example-app/server/authcode.go::handleLogout | examples/example-app/server/server.go:201 |  |  |
| github.com/dexidp/dex/examples | POST | /backchannel-logout | examples/example-app/server/backchannel.go::handleBackchannelLogout | examples/example-app/server/server.go:206 |  |  |
| github.com/dexidp/dex/examples | GET | /events | examples/example-app/server/backchannel.go::handleEvents | examples/example-app/server/server.go:207 |  |  |
| github.com/dexidp/dex/examples | GET | /callback | examples/example-app/server/authcode.go::handleAuthCallback | examples/example-app/server/server.go:210 |  |  |
| github.com/dexidp/dex/examples | POST | /device/login | examples/example-app/server/devicecode.go::handleDeviceStart | examples/example-app/server/server.go:216 |  |  |
| github.com/dexidp/dex/examples | GET | /device | examples/example-app/server/devicecode.go::handleDeviceStatus | examples/example-app/server/server.go:217 |  |  |
| github.com/dexidp/dex/examples | POST | /device/poll | examples/example-app/server/devicecode.go::handleDevicePoll | examples/example-app/server/server.go:218 |  |  |
| github.com/dexidp/dex/examples | GET | /device/result | examples/example-app/server/devicecode.go::handleDeviceComplete | examples/example-app/server/server.go:219 |  |  |
| github.com/dexidp/dex/examples | GET | /grant/{grant} | examples/example-app/server/forms.go::handleGrantForm | examples/example-app/server/server.go:223 |  |  |
| github.com/dexidp/dex/examples | POST | /grant/refresh | examples/example-app/server/grants.go::handleRefreshGrant | examples/example-app/server/server.go:224 |  |  |
| github.com/dexidp/dex/examples | POST | /grant/client-credentials | examples/example-app/server/grants.go::handleClientCredentialsGrant | examples/example-app/server/server.go:225 |  |  |
| github.com/dexidp/dex/examples | POST | /grant/password | examples/example-app/server/grants.go::handlePasswordGrant | examples/example-app/server/server.go:226 |  |  |
| github.com/dexidp/dex/examples | POST | /grant/token-exchange | examples/example-app/server/grants.go::handleTokenExchangeGrant | examples/example-app/server/server.go:227 |  |  |
| github.com/dexidp/dex/examples | GET | /tokens | examples/example-app/server/token.go::handleTokens | examples/example-app/server/server.go:229 |  |  |
| github.com/dexidp/dex/examples | GET | /tools | examples/example-app/server/tools.go::handleTools | examples/example-app/server/server.go:232 |  |  |
| github.com/dexidp/dex/examples | GET | /tools/{tool} | examples/example-app/server/forms.go::handleToolForm | examples/example-app/server/server.go:233 |  |  |
| github.com/dexidp/dex/examples | POST | /tools/introspect | examples/example-app/server/tools.go::handleIntrospect | examples/example-app/server/server.go:234 |  |  |
| github.com/dexidp/dex/examples | POST | /tools/verify | examples/example-app/server/tools.go::handleVerify | examples/example-app/server/server.go:235 |  |  |
| github.com/dexidp/dex/examples | POST | /userinfo | examples/example-app/server/tools.go::handleUserInfo | examples/example-app/server/server.go:236 |  |  |
| github.com/dexidp/dex/examples | GET | /admin | examples/example-app/server/admin.go::handleAdmin | examples/example-app/server/server.go:240 |  |  |
| github.com/dexidp/dex/examples | POST | /admin/client/create | examples/example-app/server/admin.go::handleAdminCreateClient | examples/example-app/server/server.go:242 |  |  |
| github.com/dexidp/dex/examples | POST | /admin/client/update | examples/example-app/server/admin.go::handleAdminUpdateClient | examples/example-app/server/server.go:243 |  |  |
| github.com/dexidp/dex/examples | POST | /admin/client/delete | examples/example-app/server/admin.go::handleAdminDeleteClient | examples/example-app/server/server.go:244 |  |  |
| github.com/dexidp/dex/examples | POST | /admin/password/create | examples/example-app/server/admin.go::handleAdminCreatePassword | examples/example-app/server/server.go:245 |  |  |
| github.com/dexidp/dex/examples | POST | /admin/password/update | examples/example-app/server/admin.go::handleAdminUpdatePassword | examples/example-app/server/server.go:246 |  |  |
| github.com/dexidp/dex/examples | POST | /admin/password/verify | examples/example-app/server/admin.go::handleAdminVerifyPassword | examples/example-app/server/server.go:247 |  |  |
| github.com/dexidp/dex/examples | POST | /admin/password/delete | examples/example-app/server/admin.go::handleAdminDeletePassword | examples/example-app/server/server.go:248 |  |  |
| github.com/dexidp/dex/examples | POST | /admin/connector/create | examples/example-app/server/admin.go::handleAdminCreateConnector | examples/example-app/server/server.go:249 |  |  |
| github.com/dexidp/dex/examples | POST | /admin/connector/delete | examples/example-app/server/admin.go::handleAdminDeleteConnector | examples/example-app/server/server.go:250 |  |  |
| github.com/dexidp/dex/examples | POST | /admin/identity/delete | examples/example-app/server/admin.go::handleAdminDeleteIdentity | examples/example-app/server/server.go:251 |  |  |
| github.com/dexidp/dex/examples | POST | /admin/session/delete | examples/example-app/server/admin.go::handleAdminDeleteSession | examples/example-app/server/server.go:252 |  |  |
| github.com/dexidp/dex/examples | POST | /admin/session/terminate | examples/example-app/server/admin.go::handleAdminTerminateSessions | examples/example-app/server/server.go:253 |  |  |
| github.com/dexidp/dex/examples | POST | /admin/session/terminate-connector | examples/example-app/server/admin.go::handleAdminTerminateByConnector | examples/example-app/server/server.go:254 |  |  |
| github.com/dexidp/dex/examples | GET | /admin/client/{id} | examples/example-app/server/admindetail.go::handleAdminClientDetail | examples/example-app/server/server.go:255 |  |  |
| github.com/dexidp/dex/examples | GET | /admin/connector/{id} | examples/example-app/server/admindetail.go::handleAdminConnectorDetail | examples/example-app/server/server.go:256 |  |  |
| github.com/dexidp/dex/examples | GET | /admin/user/{connector}/{user} | examples/example-app/server/admindetail.go::handleAdminUserDetail | examples/example-app/server/server.go:257 |  |  |
| github.com/dexidp/dex/examples | POST | /admin/connector/update | examples/example-app/server/admindetail.go::handleAdminUpdateConnector | examples/example-app/server/server.go:258 |  |  |
| github.com/dexidp/dex/examples | POST | /admin/consent/revoke | examples/example-app/server/admindetail.go::handleAdminRevokeConsent | examples/example-app/server/server.go:259 |  |  |
| github.com/dexidp/dex/examples | POST | /admin/webauthn/delete | examples/example-app/server/admindetail.go::handleAdminDeleteWebAuthn | examples/example-app/server/server.go:260 |  |  |
| github.com/dexidp/dex/examples | POST | /admin/mfa/reset | examples/example-app/server/admin.go::handleAdminResetMFA | examples/example-app/server/server.go:261 |  |  |
| github.com/dexidp/dex/examples | POST | /admin/mfa/secret/delete | examples/example-app/server/admin.go::handleAdminDeleteMFASecret | examples/example-app/server/server.go:262 |  |  |
| github.com/dexidp/dex/examples | POST | /admin/refresh/revoke | examples/example-app/server/admin.go::handleAdminRevokeRefresh | examples/example-app/server/server.go:263 |  |  |

### page

| module | template | rendered_by | at | route |
| --- | --- | --- | --- | --- |
| github.com/dexidp/dex | web/templates/login.html | server/authflow/authorize.go::handleAuthorization | server/authflow/authorize.go:167 | /auth |
| github.com/dexidp/dex | web/templates/password.html | server/authflow/password.go::handlePasswordLogin | server/authflow/password.go:97 | /auth/{connector}/login |
| github.com/dexidp/dex | web/templates/oob.html | server/authflow/response.go | server/authflow/response.go:183 | /auth |
| github.com/dexidp/dex | web/templates/approval.html | server/consent/consent.go::handleApproval | server/consent/consent.go:101 | /approval |
| github.com/dexidp/dex | web/templates/device.html | server/device/device.go::handleDeviceExchange | server/device/device.go:115 | /device |
| github.com/dexidp/dex | web/templates/device_success.html | server/device/device.go::handleDeviceCallback | server/device/device.go:324 | /device/callback |
| github.com/dexidp/dex | web/templates/totp_verify.html | server/mfa/totp.go::handleTOTP | server/mfa/totp.go:243 | /mfa/totp |
| github.com/dexidp/dex | web/templates/webauthn_verify.html | server/mfa/webauthn.go::handleWebAuthn | server/mfa/webauthn.go:420 | /mfa/webauthn |
| github.com/dexidp/dex | web/templates/logout.html | server/logout/logout.go::handleLogout | server/logout/logout.go:137 | /logout |
| github.com/dexidp/dex | web/templates/home.html | server/home/home.go::handle | server/home/home.go:67 | / |

### action

| label | in | at | does |
| --- | --- | --- | --- |
| one link per connector | web/templates/login.html | web/templates/login.html:8 | GET /auth/{connector} |
| login and password form | web/templates/password.html | web/templates/password.html:5 | POST /auth/{connector}/login |
| approve | web/templates/approval.html | web/templates/approval.html:25 | POST /approval with approval=approve |
| reject | web/templates/approval.html | web/templates/approval.html:34 | POST /approval with approval=rejected |
| user code form | web/templates/device.html | web/templates/device.html:5 | POST /device/auth/verify_code |
| TOTP code form | web/templates/totp_verify.html | web/templates/totp_verify.html:14 | POST /mfa/totp |
| register a security key | web/templates/webauthn_verify.html | web/templates/webauthn_verify.html:102 | POST /mfa/webauthn/register/begin, then /mfa/webauthn/register/finish (line 120) |
| sign in with a security key | web/templates/webauthn_verify.html | web/templates/webauthn_verify.html:134 | POST /mfa/webauthn/login/begin, then /mfa/webauthn/login/finish (line 153) |
| logout confirmation | web/templates/logout.html | web/templates/logout.html:10 | POST /logout |
| logout link | web/templates/home.html | web/templates/home.html:60 | GET /logout |
| OpenID configuration link | web/templates/home.html | web/templates/home.html:72 | GET /.well-known/openid-configuration |

### main

| module | symbol | how |
| --- | --- | --- |
| github.com/dexidp/dex | cmd/dex/main.go::main | the dex binary; cobra runs the serve and version subcommands |
| github.com/dexidp/dex/examples | examples/example-app/main.go::main | the example-app binary, an OIDC client and admin console for dex |
| github.com/dexidp/dex/examples | examples/grpc-client/client.go::main | the grpc-client binary, which calls the gRPC API with mutual TLS |

### command

| module | what | command | symbol | at |
| --- | --- | --- | --- | --- |
| github.com/dexidp/dex | starts the HTTP or HTTPS issuer, the gRPC API and the telemetry server | dex serve [config file] | cmd/dex/serve.go::commandServe | cmd/dex/serve.go:78 |
| github.com/dexidp/dex | prints the version | dex version | cmd/dex/version.go::commandVersion | cmd/dex/version.go:14 |
| github.com/dexidp/dex/examples | starts the example client on 127.0.0.1:5555 against the issuer at 127.0.0.1:5556/dex | example-app | examples/example-app/main.go::main | examples/example-app/main.go:27 |

### scheduled

| module | what | symbol | at | every | started_at |
| --- | --- | --- | --- | --- | --- |
| github.com/dexidp/dex | deletion of the expired auth requests, auth codes, device requests, device tokens and auth sessions | server/server.go::startGarbageCollection | server/server.go:422 | gcFrequency, 5 minutes by default | server/server.go:162 |
| github.com/dexidp/dex | rotation of the local signing key | server/signer/local.go::Start | server/signer/local.go:84 | 30 seconds | server/signer/local.go:79 |
| github.com/dexidp/dex | storage health check | cmd/dex/serve.go::runServe | cmd/dex/serve.go:499 | 15 seconds | cmd/dex/serve.go:496 |

### event

| what | at | runs_in |
| --- | --- | --- |
| CI, on a push to master or a pull request | .github/workflows/ci.yaml:3 | Github Actions |
| Release, on a push of a vX.Y.Z tag | .github/workflows/release.yaml:4 | Github Actions |
| Artifacts, a reusable workflow called by Release and by CI on a push | .github/workflows/artifacts.yaml:4 | Github Actions |
| OpenSSF Scorecard, on branch protection changes, a push to main and every Friday at 00:30 | .github/workflows/analysis-scorecard.yaml:3 | Github Actions |
| PR Checks (required labels), on a pull request | .github/workflows/checks.yaml:3 | Github Actions |
| Update Trivy Cache, every day at midnight UTC | .github/workflows/trivydb-cache.yaml:5 | Github Actions |

### test

| module | at | runner |
| --- | --- | --- |
| github.com/dexidp/dex | storage/sql/sql_test.go:5 | go test |
| github.com/dexidp/dex | connector/ldap/ldap_test.go:42 | go test |
| github.com/dexidp/dex | storage/kubernetes/storage_test.go:26 | go test |
| github.com/dexidp/dex/examples | examples/example-app/server/subject_test.go:8 | go test |

## 10. Routes and their callers

| module | method | path | caller | handler |
| --- | --- | --- | --- | --- |
| github.com/dexidp/dex | GET | /auth/{connector} | web/templates/login.html:8 | server/authflow/login.go::handleConnectorLogin |
| github.com/dexidp/dex | POST | /auth/{connector}/login | web/templates/password.html:5 | server/authflow/password.go::handlePasswordLogin |
| github.com/dexidp/dex | POST | /approval | web/templates/approval.html:23 | server/consent/consent.go::handleApproval |
| github.com/dexidp/dex | POST | /device/auth/verify_code | web/templates/device.html:5 | server/device/device.go::verifyUserCode |
| github.com/dexidp/dex | POST | /mfa/totp | web/templates/totp_verify.html:14 | server/mfa/totp.go::handleTOTP |
| github.com/dexidp/dex | POST | /mfa/webauthn/register/begin | web/templates/webauthn_verify.html:102 | server/mfa/webauthn.go::handleWebAuthnRegisterBegin |
| github.com/dexidp/dex | POST | /mfa/webauthn/register/finish | web/templates/webauthn_verify.html:120 | server/mfa/webauthn.go::handleWebAuthnRegisterFinish |
| github.com/dexidp/dex | POST | /mfa/webauthn/login/begin | web/templates/webauthn_verify.html:134 | server/mfa/webauthn.go::handleWebAuthnLoginBegin |
| github.com/dexidp/dex | POST | /mfa/webauthn/login/finish | web/templates/webauthn_verify.html:153 | server/mfa/webauthn.go::handleWebAuthnLoginFinish |
| github.com/dexidp/dex | POST | /logout | web/templates/logout.html:10 | server/logout/logout.go::handleLogout |
| github.com/dexidp/dex | GET | /.well-known/openid-configuration | web/templates/home.html:72 | server/discovery/discovery.go::serveDocument |
| github.com/dexidp/dex | GET | /static/* | web/templates/header.html:8 | server/server.go |
| github.com/dexidp/dex/examples | GET | /auth | examples/example-app/server/authcode.go:162 | server/authflow/authorize.go::handleAuthorization |
| github.com/dexidp/dex/examples | POST | /token | examples/example-app/server/authcode.go:237 | server/grants/grants.go::handleToken |
| github.com/dexidp/dex/examples | POST | /token | examples/example-app/server/grants.go:167 | server/grants/grants.go::handleToken |
| github.com/dexidp/dex/examples | POST | /device/code | examples/example-app/server/devicecode.go:39 | server/device/device.go::handleDeviceCode |
| github.com/dexidp/dex/examples | RPC | /api.Dex/GetVersion | examples/example-app/server/admin.go:145 | server/apiserver/api.go::GetVersion |
| github.com/dexidp/dex/examples | RPC | /api.Dex/GetDiscovery | examples/example-app/server/admin.go:150 | server/apiserver/api.go::GetDiscovery |
| github.com/dexidp/dex/examples | RPC | /api.Dex/ListClients | examples/example-app/server/admin.go:156 | server/apiserver/clients.go::ListClients |
| github.com/dexidp/dex/examples | RPC | /api.Dex/ListPasswords | examples/example-app/server/admin.go:177 | server/apiserver/passwords.go::ListPasswords |
| github.com/dexidp/dex/examples | RPC | /api.Dex/ListConnectors | examples/example-app/server/admin.go:190 | server/apiserver/connectors.go::ListConnectors |
| github.com/dexidp/dex/examples | RPC | /api.Dex/ListUserIdentities | examples/example-app/server/admin.go:201 | server/apiserver/identities.go::ListUserIdentities |
| github.com/dexidp/dex/examples | RPC | /api.Dex/ListAuthSessions | examples/example-app/server/admin.go:234 | server/apiserver/sessions.go::ListAuthSessions |
| github.com/dexidp/dex/examples | RPC | /api.Dex/ListRefresh | examples/example-app/server/admin.go:256 | server/apiserver/refresh.go::ListRefresh |
| github.com/dexidp/dex/examples | RPC | /api.Dex/GetClient | examples/example-app/server/admin.go:273 | server/apiserver/clients.go::GetClient |
| github.com/dexidp/dex/examples | RPC | /api.Dex/CreateClient | examples/example-app/server/admin.go:341 | server/apiserver/clients.go::CreateClient |
| github.com/dexidp/dex/examples | RPC | /api.Dex/DeleteClient | examples/example-app/server/admin.go:363 | server/apiserver/clients.go::DeleteClient |
| github.com/dexidp/dex/examples | RPC | /api.Dex/CreatePassword | examples/example-app/server/admin.go:407 | server/apiserver/passwords.go::CreatePassword |
| github.com/dexidp/dex/examples | RPC | /api.Dex/DeletePassword | examples/example-app/server/admin.go:429 | server/apiserver/passwords.go::DeletePassword |
| github.com/dexidp/dex/examples | RPC | /api.Dex/RevokeRefresh | examples/example-app/server/admin.go:455 | server/apiserver/refresh.go::RevokeRefresh |
| github.com/dexidp/dex/examples | RPC | /api.Dex/UpdateClient | examples/example-app/server/admin.go:516 | server/apiserver/clients.go::UpdateClient |
| github.com/dexidp/dex/examples | RPC | /api.Dex/UpdatePassword | examples/example-app/server/admin.go:561 | server/apiserver/passwords.go::UpdatePassword |
| github.com/dexidp/dex/examples | RPC | /api.Dex/VerifyPassword | examples/example-app/server/admin.go:584 | server/apiserver/passwords.go::VerifyPassword |
| github.com/dexidp/dex/examples | RPC | /api.Dex/CreateConnector | examples/example-app/server/admin.go:611 | server/apiserver/connectors.go::CreateConnector |
| github.com/dexidp/dex/examples | RPC | /api.Dex/DeleteConnector | examples/example-app/server/admin.go:641 | server/apiserver/connectors.go::DeleteConnector |
| github.com/dexidp/dex/examples | RPC | /api.Dex/DeleteUserIdentity | examples/example-app/server/admin.go:664 | server/apiserver/identities.go::DeleteUserIdentity |
| github.com/dexidp/dex/examples | RPC | /api.Dex/DeleteAuthSession | examples/example-app/server/admin.go:690 | server/apiserver/sessions.go::DeleteAuthSession |
| github.com/dexidp/dex/examples | RPC | /api.Dex/TerminateSessionsByUser | examples/example-app/server/admin.go:712 | server/apiserver/sessions.go::TerminateSessionsByUser |
| github.com/dexidp/dex/examples | RPC | /api.Dex/ResetMFA | examples/example-app/server/admin.go:731 | server/apiserver/mfa.go::ResetMFA |
| github.com/dexidp/dex/examples | RPC | /api.Dex/DeleteMFASecret | examples/example-app/server/admin.go:757 | server/apiserver/mfa.go::DeleteMFASecret |
| github.com/dexidp/dex/examples | RPC | /api.Dex/TerminateSessionsByConnector | examples/example-app/server/admin.go:784 | server/apiserver/sessions.go::TerminateSessionsByConnector |
| github.com/dexidp/dex/examples | RPC | /api.Dex/GetUserIdentity | examples/example-app/server/admindetail.go:120 | server/apiserver/identities.go::GetUserIdentity |
| github.com/dexidp/dex/examples | RPC | /api.Dex/RevokeConsent | examples/example-app/server/admindetail.go:189 | server/apiserver/sessions.go::RevokeConsent |
| github.com/dexidp/dex/examples | RPC | /api.Dex/DeleteWebAuthnCredential | examples/example-app/server/admindetail.go:220 | server/apiserver/mfa.go::DeleteWebAuthnCredential |
| github.com/dexidp/dex/examples | RPC | /api.Dex/UpdateConnector | examples/example-app/server/admindetail.go:308 | server/apiserver/connectors.go::UpdateConnector |
| github.com/dexidp/dex/examples | RPC | /api.Dex/CreatePassword | examples/grpc-client/client.go:60 | server/apiserver/passwords.go::CreatePassword |
| github.com/dexidp/dex/examples | RPC | /api.Dex/ListPasswords | examples/grpc-client/client.go:69 | server/apiserver/passwords.go::ListPasswords |
| github.com/dexidp/dex/examples | RPC | /api.Dex/VerifyPassword | examples/grpc-client/client.go:85 | server/apiserver/passwords.go::VerifyPassword |
| github.com/dexidp/dex/examples | RPC | /api.Dex/DeletePassword | examples/grpc-client/client.go:117 | server/apiserver/passwords.go::DeletePassword |
| github.com/dexidp/dex/examples | RPC | /api.Dex/CreateClient | examples/grpc-client/client.go:143 | server/apiserver/clients.go::CreateClient |
| github.com/dexidp/dex/examples | RPC | /api.Dex/ListClients | examples/grpc-client/client.go:153 | server/apiserver/clients.go::ListClients |
| github.com/dexidp/dex/examples | RPC | /api.Dex/DeleteClient | examples/grpc-client/client.go:168 | server/apiserver/clients.go::DeleteClient |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| github.oauth | authorization code exchanged for an access token | connector/github/github.go:238 |
| github.oauth | GET /user of the GitHub API | connector/github/github.go:632 |
| gitlab.oauth | authorization code exchanged for an access token | connector/gitlab/gitlab.go:196 |
| gitlab.oauth | GET /api/v4/user | connector/gitlab/gitlab.go:325 |
| google.oauth | OpenID discovery of accounts.google.com | connector/google/google.go:82 |
| google.oauth | authorization code exchanged for an ID token | connector/google/google.go:209 |
| google | groups of a user from the Admin Directory API | connector/google/google.go:314 |
| microsoft-entra-oauth | authorization code exchanged for an access token | connector/microsoft/microsoft.go:293 |
| microsoft | GET /v1.0/me of Microsoft Graph | connector/microsoft/microsoft.go:501 |
| linkedin | authorization code exchanged for an access token | connector/linkedin/linkedin.go:80 |
| linkedin | GET /me of the LinkedIn API | connector/linkedin/linkedin.go:198 |
| atlassian.bitbucket | authorization code exchanged for an access token | connector/bitbucketcloud/bitbucketcloud.go:149 |
| atlassian.bitbucket | GET /user of the Bitbucket API | connector/bitbucketcloud/bitbucketcloud.go:302 |
| gitea | authorization code exchanged for an access token | connector/gitea/gitea.go:137 |
| gitea | GET /api/v1/user | connector/gitea/gitea.go:396 |
| red-hat-openshift | OAuth server metadata from the well-known URL | connector/openshift/openshift.go:127 |
| red-hat-openshift | authorization code exchanged for an access token | connector/openshift/openshift.go:197 |
| atlassian | authentication and group requests of the Crowd REST API | connector/atlassiancrowd/atlassiancrowd.go:219 |
| openstack | POST of the user's password to the Keystone token URL | connector/keystone/keystone.go:230 |
| LDAP directory | connection to the LDAP server | connector/ldap/ldap.go:448 |
| LDAP directory | bind with the service account | connector/ldap/ldap.go:472 |
| LDAP directory | search of the user entry | connector/ldap/ldap.go:585 |
| LDAP directory | bind with the user's DN and password | connector/ldap/ldap.go:631 |
| OpenID Connect provider | OpenID discovery of the issuer | connector/oidc/oidc.go:162 |
| OpenID Connect provider | authorization code exchanged for an ID token | connector/oidc/oidc.go:555 |
| OAuth2 provider | authorization code exchanged for an access token | connector/oauth/oauth.go:153 |
| hashicorp_vault | transit/sign of the token payload | server/signer/vault.go:162 |
| hashicorp_vault | transit/keys read for the verification keys | server/signer/vault.go:205 |
| sqlite | the database file opened | storage/sql/sqlite.go:32 |
| postgresql | connection opened | storage/sql/config.go:168 |
| mysql | connection opened | storage/sql/config.go:269 |
| sqlite | connection opened by the ent backend | storage/ent/sqlite.go:29 |
| postgresql | connection opened by the ent backend | storage/ent/postgres.go:64 |
| mysql | connection opened by the ent backend | storage/ent/mysql.go:78 |
| etcd | client created | storage/etcd/config.go:79 |
| kubernetes | API client created for the dex custom resources | storage/kubernetes/storage.go:105 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| storage/client | storage entity: SQL table, ent schema, etcd key or Kubernetes custom resource | storage/storage.go:163, storage/sql/migrate.go:87, storage/ent/schema/client.go, scripts/manifests/crds/oauth2clients.yaml | entità | server/apiserver/clients.go:66, server/apiserver/clients.go:87, server/apiserver/clients.go:130 | server/grants/clientauth.go:36, server/authflow/dispatch.go:104, server/consent/consent.go:95, server/logout/logout.go:150, server/introspection/introspection.go:334, server/backchannel/backchannel.go:109, server/tokens/issuer.go:213, server/apiserver/clients.go:142 |
| storage/auth_request | storage entity: SQL table, ent schema, etcd key or Kubernetes custom resource | storage/storage.go:282, storage/sql/migrate.go:97, storage/ent/schema/authrequest.go, scripts/manifests/crds/authrequests.yaml | entità | server/authflow/login.go:89, server/authflow/login.go:176, server/authflow/finalize.go:67, server/authflow/response.go:34, server/mfa/handler.go:186, server/mfa/webauthn.go:340, storage/sql/crud.go:92 | server/authflow/callback.go:37, server/authflow/dispatch.go:27, server/consent/consent.go:70, server/mfa/handler.go:63 |
| storage/auth_code | storage entity: SQL table, ent schema, etcd key or Kubernetes custom resource | storage/storage.go:351, storage/sql/migrate.go:121, storage/ent/schema/authcode.go, scripts/manifests/crds/authcodes.yaml | entità | server/authflow/response.go:174, server/grants/authcode.go:87, storage/sql/crud.go:100 | server/grants/authcode.go:51, server/device/device.go:352 |
| storage/refresh_token | storage entity: SQL table, ent schema, etcd key or Kubernetes custom resource | storage/storage.go:395, storage/sql/migrate.go:140, storage/ent/schema/refreshtoken.go, scripts/manifests/crds/refreshtokens.yaml | entità | server/tokens/refresh_store.go:51, server/tokens/refresh_store.go:210, server/apiserver/refresh.go:88 | server/tokens/refresh_lookup.go:30 |
| storage/password | storage entity: SQL table, ent schema, etcd key or Kubernetes custom resource | storage/storage.go:583, storage/sql/migrate.go:156, storage/ent/schema/password.go, scripts/manifests/crds/passwords.yaml | entità | server/apiserver/passwords.go:49 | server/connectors/password.go:43, server/connectors/password.go:70, server/apiserver/passwords.go:165 |
| storage/offline_session | storage entity: SQL table, ent schema, etcd key or Kubernetes custom resource | storage/storage.go:567, storage/sql/migrate.go:189, storage/ent/schema/offlinesession.go, scripts/manifests/crds/offlinesessionses.yaml | entità | server/authflow/finalize.go:108, server/authflow/finalize.go:114, server/tokens/refresh_store.go:83, server/tokens/refresh_store.go:95, server/apiserver/refresh.go:72 | server/authflow/finalize.go:96, server/grants/refresh.go:195, server/tokens/refresh_store.go:71 |
| storage/connector | storage entity: SQL table, ent schema, etcd key or Kubernetes custom resource | storage/storage.go:621, storage/sql/migrate.go:200, storage/ent/schema/connector.go, scripts/manifests/crds/connectors.yaml | entità | server/apiserver/connectors.go:59, server/apiserver/connectors.go:128, server/apiserver/connectors.go:148 | server/connectors/connectors.go:100 |
| storage/keys | storage entity: SQL table, ent schema, etcd key or Kubernetes custom resource | storage/storage.go:652, storage/sql/migrate.go:164, storage/ent/schema/keys.go, scripts/manifests/crds/signingkeies.yaml | entità | server/signer/rotation.go:143 | server/signer/rotation.go:121, server/signer/local.go:106, server/signer/local.go:124 |
| storage/device_request | storage entity: SQL table, ent schema, etcd key or Kubernetes custom resource | storage/storage.go:686, storage/sql/migrate.go:242, storage/ent/schema/devicerequest.go, scripts/manifests/crds/devicerequests.yaml | entità | server/device/device.go:179, storage/sql/crud.go:108 | server/device/device.go:279, server/device/device.go:362 |
| storage/device_token | storage entity: SQL table, ent schema, etcd key or Kubernetes custom resource | storage/storage.go:702, storage/sql/migrate.go:251, storage/ent/schema/devicetoken.go, scripts/manifests/crds/devicetokens.yaml | entità | server/device/device.go:191, server/device/device.go:432, server/grants/devicecode.go:78, storage/sql/crud.go:116 | server/grants/devicecode.go:50, server/device/device.go:407 |
| storage/user_identity | storage entity: SQL table, ent schema, etcd key or Kubernetes custom resource | storage/storage.go:474, storage/sql/migrate.go:395, storage/ent/schema/useridentity.go, scripts/manifests/crds/useridentities.yaml | entità | server/consent/consent.go:112, server/mfa/totp.go:147, server/mfa/totp.go:193, server/mfa/webauthn.go:199, server/mfa/webauthn.go:276, server/apiserver/mfa.go:80, server/apiserver/sessions.go:214, server/apiserver/identities.go:141 | server/grants/refresh.go:97, server/mfa/handler.go:82 |
| storage/auth_session | storage entity: SQL table, ent schema, etcd key or Kubernetes custom resource | storage/storage.go:526, storage/sql/migrate.go:415, storage/ent/schema/authsession.go, scripts/manifests/crds/authsessions.yaml | entità | server/session/session.go:233, server/session/session.go:274, server/session/session.go:360, server/logout/logout.go:405, server/logout/logout.go:517, server/logout/logout.go:539, server/apiserver/sessions.go:119 | server/logout/logout.go:319 |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| cmd/dex/serve.go:749 | DEX_FRONTEND_DIR | cmd/dex/serve.go:749 |
| server/signer/vault.go:48 | VAULT_ADDR | server/signer/vault.go:48 |
| server/signer/vault.go:54 | VAULT_TOKEN | server/signer/vault.go:54 |
| storage/kubernetes/client.go:41, storage/kubernetes/client.go:42 | KUBERNETES_SERVICE_HOST, KUBERNETES_SERVICE_PORT | storage/kubernetes/client.go:560 |
| storage/kubernetes/client.go:43 | KUBERNETES_POD_NAMESPACE | storage/kubernetes/client.go:524 |
| pkg/featureflags/set.go:6 | DEX_ENT_ENABLED | pkg/featureflags/flag.go:19 |
| pkg/featureflags/set.go:10 | DEX_EXPAND_ENV | pkg/featureflags/flag.go:19 |
| pkg/featureflags/set.go:13 | DEX_API_CONNECTORS_CRUD | pkg/featureflags/flag.go:19 |
| pkg/featureflags/set.go:16 | DEX_CONTINUE_ON_CONNECTOR_FAILURE | pkg/featureflags/flag.go:19 |
| pkg/featureflags/set.go:19 | DEX_CONFIG_DISALLOW_UNKNOWN_FIELDS | pkg/featureflags/flag.go:19 |
| pkg/featureflags/set.go:23 | DEX_CLIENT_CREDENTIAL_GRANT_ENABLED_BY_DEFAULT | pkg/featureflags/flag.go:19 |
| pkg/featureflags/set.go:26 | DEX_SESSIONS_ENABLED | pkg/featureflags/flag.go:19 |
| pkg/featureflags/set.go:29 | DEX_API_SESSIONS_IDENTITIES_CRUD | pkg/featureflags/flag.go:19 |
| config.docker.yaml:3, config.docker.yaml:49 | DEX_ISSUER, DEX_STORAGE_SQLITE3_CONFIG_FILE, DEX_WEB_HTTP, DEX_WEB_HTTPS, DEX_WEB_TLS_CERT, DEX_WEB_TLS_KEY, DEX_TELEMETRY_HTTP, DEX_EXPIRY_*, DEX_SIGNER_LOCAL_ALGORITHM, DEX_LOG_LEVEL, DEX_LOG_FORMAT, DEX_OAUTH2_*, DEX_ENABLE_PASSWORD_DB, DEX_CONNECTORS_ENABLE_MOCK | cmd/docker-entrypoint/main.go:58 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | runner | scope | before | needs | note | in_daodan | evidence | also_in | whole_system | env | surface | port | port_in | ports | from_docs | configured_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | github.com/dexidp/dex |  |  | . | make, testall | ci | dichiarato | .github/workflows/ci.yaml:131 | make testall | Runs every Go test of the root module with the race detector, against the database, LDAP, Keystone, Vault, OpenBao and kind services of the job. | go test | integration | `[{"root": ".", "argv": ["make", "deps"], "declared_in": ".github/workflows/ci.yaml:113"}, {"root": ".", "argv": ["make", "verify"], "declared_in": ".github/workflows/ci.yaml:119"}, {"root": ".", "argv": ["docker", "compose", "-f", "docker-compose.test.yaml", "up", "-d"], "declared_in": ".github/workflows/ci.yaml:122"}]` | `{"services": [{"name": "mysql:5.7 and mysql:8.0", "at": ".github/workflows/ci.yaml:34"}, {"name": "postgres:10.8", "at": ".github/workflows/ci.yaml:18"}, {"name": "etcd v3.5.0", "at": ".github/workflows/ci.yaml:70"}, {"name": "openstack-keystone:rocky", "at": ".github/workflows/ci.yaml:79"}, {"name": "hashicorp/vault:1.21", "at": ".github/workflows/ci.yaml:86"}, {"name": "openbao:2.5", "at": ".github/workflows/ci.yaml:95"}, {"name": "osixia/openldap:1.4.0", "at": "docker-compose.test.yaml:5"}, {"name": "kind cluster", "at": ".github/workflows/ci.yaml:125"}], "env": [{"name": "DEX_POSTGRES_HOST", "at": ".github/workflows/ci.yaml:160"}, {"name": "DEX_MYSQL_HOST", "at": ".github/workflows/ci.yaml:136"}, {"name": "DEX_ETCD_ENDPOINTS", "at": ".github/workflows/ci.yaml:169"}, {"name": "DEX_LDAP_HOST", "at": ".github/workflows/ci.yaml:171"}, {"name": "DEX_KEYSTONE_URL", "at": ".github/workflows/ci.yaml:175"}, {"name": "DEX_VAULT_ADDR", "at": ".github/workflows/ci.yaml:180"}, {"name": "DEX_OPENBAO_ADDR", "at": ".github/workflows/ci.yaml:182"}, {"name": "DEX_KUBERNETES_CONFIG_PATH", "at": ".github/workflows/ci.yaml:185"}], "tools": [{"name": "go 1.27", "at": ".github/workflows/ci.yaml:110"}, {"name": "gotestsum", "at": "Makefile:135"}, {"name": "docker", "at": ".github/workflows/ci.yaml:122"}]}` | Each integration test skips itself when its host variable is not set (storage/etcd/etcd_test.go:62, connector/ldap/ldap_test.go:691, storage/kubernetes/storage_test.go:28). | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/dexidp/dex |  |  | . | make, testall | project | dichiarato | Makefile:149 | testall: testrace | Runs make testrace. | go test | unit |  | `{"tools": [{"name": "go", "at": "go.mod:3"}, {"name": "gotestsum", "at": "Makefile:142"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/dexidp/dex |  |  | . | make, testrace | project | dichiarato | Makefile:142 | testrace: bin/gotestsum | Runs every Go test of the root module with the race detector; the integration tests skip themselves without their services. | go test | unit |  | `{"tools": [{"name": "go", "at": "go.mod:3"}, {"name": "gotestsum", "at": "Makefile:142"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/dexidp/dex |  | Makefile:142 | . | gotestsum, --format, $(GOTESTSUM_FORMAT), --, -v, --race, ./... | project | dichiarato | Makefile:146 | -- -v --race ./... | gotestsum around go test -v --race ./... | go test | unit |  | `{"tools": [{"name": "gotestsum", "at": "Makefile:142"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/dexidp/dex |  |  | . | make, test | project | dichiarato | Makefile:135 | test: bin/gotestsum | Runs every Go test of the root module without the race detector. | go test | unit |  | `{"tools": [{"name": "go", "at": "go.mod:3"}, {"name": "gotestsum", "at": "Makefile:135"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/dexidp/dex |  | Makefile:135 | . | gotestsum, --format, $(GOTESTSUM_FORMAT), --, -v, ./... | project | dichiarato | Makefile:139 | -- -v ./... | gotestsum around go test -v ./... | go test | unit |  | `{"tools": [{"name": "gotestsum", "at": "Makefile:135"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/dexidp/dex |  |  | . | make, kind-tests | project | dichiarato | Makefile:179 | kind-tests: testall | Runs make testall with DEX_KUBERNETES_CONFIG_PATH pointing at the kind cluster, so the Kubernetes storage tests run. | go test | integration | `[{"root": ".", "argv": ["make", "kind-up"], "declared_in": "Makefile:174"}]` | `{"env": [{"name": "DEX_KUBERNETES_CONFIG_PATH", "at": "Makefile:178"}], "tools": [{"name": "kind", "at": "Makefile:176"}, {"name": "docker", "at": "Makefile:176"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/dexidp/dex/examples |  |  | examples | go, test, ./... | convention | dichiarato | examples/go.mod:1 | module github.com/dexidp/dex/examples | Runs the tests of the example app. | go test | unit |  | `{"tools": [{"name": "go", "at": "examples/go.mod:3"}]}` | No Makefile target or CI step tests this module; go test ./... from the root does not enter it. | not measured | examples/example-app/server/subject_test.go:8 |  |  |  |  |  |  |  |  |  |
| prepares | github.com/dexidp/dex |  |  | . | make, deps | project | dichiarato | Makefile:124 | deps: bin/gotestsum bin/golangci-lint | Installs gotestsum, golangci-lint, protoc, protoc-gen-go, protoc-gen-go-grpc and kind under bin. |  |  |  | `{"tools": [{"name": "go", "at": "go.mod:3"}]}` |  | not measured |  | .github/workflows/ci.yaml:113 |  |  |  |  |  |  |  |  |
| prepares | github.com/dexidp/dex |  |  | . | make, generate | project | dichiarato | Makefile:60 | generate: generate-proto generate-proto-internal generate-ent go-mod-tidy | Regenerates the gRPC and internal protobuf code and the ent ORM code, then tidies go.mod. |  |  |  | `{"tools": [{"name": "protoc", "at": "Makefile:124"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/dexidp/dex |  |  | . | make, verify | project | dichiarato | Makefile:103 | verify: generate | Runs make generate and fails when the generated code differs from the committed one. |  |  |  |  |  | not measured |  | .github/workflows/ci.yaml:119 |  |  |  |  |  |  |  |  |
| prepares | github.com/dexidp/dex |  |  | . | go, mod, download | project | dichiarato | Dockerfile:30 | RUN go mod download | Downloads the Go modules of the root module in the image build. |  |  |  |  | builder stage of the image, WORKDIR /usr/local/src/dex (Dockerfile:22) | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares |  |  |  | . | docker, compose, -f, docker-compose.test.yaml, up, -d | ci | dichiarato | .github/workflows/ci.yaml:122 | docker compose -f docker-compose.test.yaml up -d | Starts the LDAP server the tests use. |  |  |  | `{"tools": [{"name": "docker", "at": ".github/workflows/ci.yaml:122"}]}` |  | not measured |  |  | yes |  |  |  |  |  |  |  |
| prepares |  |  |  | . | make, up | project | dichiarato | Makefile:165 | up: docker-compose.override.yaml | Copies docker-compose.override.yaml.dist when missing and starts the development services of docker-compose.yaml (MySQL, Postgres, etcd, OpenLDAP, Vault, OpenBao). |  |  |  | `{"tools": [{"name": "docker-compose", "at": "Makefile:167"}]}` |  | not measured |  |  | yes |  |  |  |  |  |  |  |
| prepares |  |  |  | . | make, kind-up | project | dichiarato | Makefile:174 | kind-up: | Creates the dex-tests kind cluster. |  |  |  | `{"tools": [{"name": "kind", "at": "Makefile:176"}]}` |  | not measured |  |  | yes |  |  |  |  |  |  |  |
| builds | github.com/dexidp/dex |  |  | . | make, build | project | dichiarato | Makefile:34 | build: bin/dex | Builds the dex binary. |  |  |  | `{"tools": [{"name": "go", "at": "go.mod:3"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/dexidp/dex |  | Makefile:44 | . | go, install, -v, -ldflags, $(LD_FLAGS), $(REPO_PATH)/cmd/dex | project | dichiarato | Makefile:46 | go install -v -ldflags $(LD_FLAGS) $(REPO_PATH)/cmd/dex | go install of cmd/dex. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/dexidp/dex |  |  | . | make, release-binary | project | dichiarato | Makefile:40 | release-binary: | Builds static dex and docker-entrypoint binaries into /go/bin for the container image. |  |  |  |  |  | not measured |  | Dockerfile:36 |  |  |  |  |  |  |  |  |
| builds | github.com/dexidp/dex/examples |  |  | . | make, examples | project | dichiarato | Makefile:36 | examples: bin/grpc-client bin/example-app | Builds the grpc-client and example-app binaries. |  |  |  | `{"tools": [{"name": "go", "at": "examples/go.mod:3"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/dexidp/dex/examples |  | Makefile:52 | examples | go, install, -v, -ldflags, $(LD_FLAGS), $(REPO_PATH)/examples/example-app | project | dichiarato | Makefile:54 | go install -v -ldflags $(LD_FLAGS) $(REPO_PATH)/examples/example-app | go install of the example app from the examples module. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/dexidp/dex |  | Makefile:40 | . | go, build, -o, /go/bin/dex, -v, -ldflags, $(LD_FLAGS), $(REPO_PATH)/cmd/dex | project | dichiarato | Makefile:41 | go build -o /go/bin/dex | Static build of dex for the image. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/dexidp/dex |  | Makefile:40 | . | go, build, -o, /go/bin/docker-entrypoint, -v, -ldflags, $(LD_FLAGS), $(REPO_PATH)/cmd/docker-entrypoint | project | dichiarato | Makefile:42 | go build -o /go/bin/docker-entrypoint | Static build of the container entrypoint. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/dexidp/dex |  |  | . | make, release-binary | project | dichiarato | Dockerfile:36 | RUN make release-binary | The image build step that compiles dex and docker-entrypoint. |  |  |  | `{"env": [{"name": "CGO_ENABLED", "at": "Dockerfile:26"}, {"name": "VERSION", "at": "Dockerfile:35"}]}` | The builder stage's WORKDIR is /usr/local/src/dex (Dockerfile:22). | not measured |  |  |  | `{"CGO_ENABLED": "1"}` |  |  |  |  |  |  |
| builds | github.com/dexidp/dex/examples |  | Makefile:48 | examples | go, install, -v, -ldflags, $(LD_FLAGS), $(REPO_PATH)/examples/grpc-client | project | dichiarato | Makefile:50 | go install -v -ldflags $(LD_FLAGS) $(REPO_PATH)/examples/grpc-client | go install of the gRPC client example from the examples module. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares |  |  | Makefile:165 | . | docker-compose, up, -d | project | dichiarato | Makefile:167 | docker-compose up -d | Starts the services of docker-compose.yaml with the override file. |  |  |  |  |  | not measured |  |  | yes |  |  |  |  |  |  |  |
| prepares |  |  | Makefile:174 | . | kind, create, cluster, --image, ${KIND_NODE_IMAGE}, --kubeconfig, ${KIND_TMP_DIR}, --name, dex-tests | project | dichiarato | Makefile:176 | kind create cluster | Creates the kind cluster of the Kubernetes storage tests. |  |  |  |  |  | not measured |  |  | yes |  |  |  |  |  |  |  |
| prepares | github.com/dexidp/dex |  |  | . | make, go-mod-tidy | project | dichiarato | Makefile:75 | go-mod-tidy: | Runs go mod tidy in the root, examples and api/v2 modules. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/dexidp/dex |  |  | . | make, bin/golangci-lint | ci | dichiarato | .github/workflows/ci.yaml:201 | make bin/golangci-lint | Downloads golangci-lint for the Lint job. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/dexidp/dex |  |  | . | make, bin/golangci-lint | project | dichiarato | Makefile:185 | bin/golangci-lint: | Installs golangci-lint with its install script. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| starts | github.com/dexidp/dex | Identity server |  | . | /usr/local/bin/docker-entrypoint, dex, serve, /etc/dex/config.docker.yaml | project | dichiarato | Dockerfile:84 | ENTRYPOINT ["/usr/local/bin/docker-entrypoint"] | The container image: the entrypoint renders config.docker.yaml with gomplate from the DEX_* variables, then runs dex serve. |  |  |  |  |  | not measured |  | Dockerfile:85 |  |  | web | 5556 | config.docker.yaml:16 | `[{"service": "HTTP issuer", "port": 5556, "port_in": "config.docker.yaml:16"}]` |  |  |
| starts | github.com/dexidp/dex | Identity server |  | . | ./bin/dex, serve, config.dev.yaml | project | dichiarato | CONTRIBUTING.md:74 | ./bin/dex serve config.dev.yaml | Starts dex with the development configuration (SQLite storage, a static client, the local password database and a mock connector), after make build. |  |  | `[{"root": ".", "argv": ["make", "build"], "declared_in": "CONTRIBUTING.md:73"}]` | `{"files": [{"name": "var/sqlite/dex.db", "at": "config.dev.yaml:6"}]}` |  | not measured |  |  |  |  | web | 5556 | config.dev.yaml:9 | `[{"service": "HTTP issuer", "port": 5556, "port_in": "config.dev.yaml:9"}, {"service": "telemetry", "port": 5558, "port_in": "config.dev.yaml:12"}, {"service": "gRPC API", "port": 5557, "port_in": "config.dev.yaml:15"}]` | yes | config.dev.yaml:1 |
| starts | github.com/dexidp/dex/examples | Example client app |  | . | ./bin/example-app | project | dichiarato | CONTRIBUTING.md:81 | ./bin/example-app | Starts the example OIDC client against the development issuer, after make examples (CONTRIBUTING.md:77-82). |  |  | `[{"root": ".", "argv": ["make", "examples"], "declared_in": "CONTRIBUTING.md:80"}]` | `{"commands": [{"name": "dex serve config.dev.yaml", "at": "examples/example-app/main.go:56"}]}` |  | not measured |  |  |  |  | web | 5555 | examples/example-app/main.go:68 |  | yes |  |
| starts | github.com/dexidp/dex/examples | Example client app |  | . | go, run, ./examples/example-app | project | dichiarato | examples/example-app/README.md:7 | go run ./examples/example-app | The example app's README start; it expects dex at http://127.0.0.1:5556/dex (examples/example-app/README.md:10). |  |  |  | `{"tools": [{"name": "go", "at": "examples/go.mod:3"}]}` | examples/ is its own Go module (examples/go.mod:1) and the repository has no go.work | not measured |  |  |  |  | web | 5555 | examples/example-app/main.go:68 |  | yes |  |
| tests | github.com/dexidp/dex |  | Makefile:135 | . | gotestsum, --format, $(GOTESTSUM_FORMAT), --format-icons, $(GOTESTSUM_FORMAT_ICONS), --, -v, ./... | project | dichiarato | Makefile:137 | @gotestsum --format $(GOTESTSUM_FORMAT) --format-icons $(GOTESTSUM_FORMAT_ICONS) -- -v ./... | The body of make test outside GitHub Actions, where GOTESTSUM_FORMAT_ICONS is set (Makefile:131). | go test | unit |  | `{"tools": [{"name": "gotestsum", "at": "Makefile:135"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/dexidp/dex |  | Makefile:142 | . | gotestsum, --format, $(GOTESTSUM_FORMAT), --format-icons, $(GOTESTSUM_FORMAT_ICONS), --, -v, --race, ./... | project | dichiarato | Makefile:144 | @gotestsum --format $(GOTESTSUM_FORMAT) --format-icons $(GOTESTSUM_FORMAT_ICONS) -- -v --race ./... | The body of make testrace outside GitHub Actions. | go test | unit |  | `{"tools": [{"name": "gotestsum", "at": "Makefile:142"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/dexidp/dex |  | Makefile:63 | . | go, generate, $(REPO_PATH)/storage/ent/ | project | dichiarato | Makefile:64 | @go generate $(REPO_PATH)/storage/ent/ | Generates the ent ORM code (make generate-ent, part of make generate). |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/dexidp/dex/api/v2 |  | Makefile:67 | . | protoc, --go_out=paths=source_relative:., --go-grpc_out=paths=source_relative:., api/v2/*.proto | project | dichiarato | Makefile:68 | --go-grpc_out=paths=source_relative:. api/v2/*.proto | Generates the Go code of the gRPC API from api/v2/api.proto (make generate-proto). |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/dexidp/dex |  | Makefile:67 | . | protoc, --go_out=paths=source_relative:., --go-grpc_out=paths=source_relative:., api/*.proto | project | dichiarato | Makefile:69 | --go-grpc_out=paths=source_relative:. api/*.proto | Second line of make generate-proto, for the .proto files directly under api/. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/dexidp/dex |  | Makefile:72 | . | protoc, --go_out=paths=source_relative:., server/internal/*.proto | project | dichiarato | Makefile:73 | @protoc --go_out=paths=source_relative:. server/internal/*.proto | Generates the protobuf code of the internal token encoding (make generate-proto-internal). |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/dexidp/dex |  | Makefile:75 | . | go, mod, tidy | project | dichiarato | Makefile:76 | @go mod tidy | Tidies the root module (make go-mod-tidy). |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/dexidp/dex/examples |  | Makefile:75 | examples | go, mod, tidy | project | dichiarato | Makefile:77 | @cd examples/ && go mod tidy | Tidies the examples module. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/dexidp/dex/api/v2 |  | Makefile:75 | api/v2 | go, mod, tidy | project | dichiarato | Makefile:78 | @cd api/v2/ && go mod tidy | Tidies the api/v2 module. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/dexidp/dex |  |  | . | apk, add, --update, --upgrade, alpine-sdk, ca-certificates, openssl, clang, lld | project | dichiarato | Dockerfile:11 | RUN apk add --update --upgrade alpine-sdk ca-certificates openssl clang lld | Installs the build tools of the image's builder stage. |  |  |  |  | builder stage of the image, before its WORKDIR /usr/local/src/dex (Dockerfile:22) | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/dexidp/dex |  |  | . | xx-apk, --update, add, musl-dev, gcc | project | dichiarato | Dockerfile:15 | RUN xx-apk --update add musl-dev gcc | Installs the C toolchain of the target platform for the cgo build. |  |  |  |  | builder stage of the image, before its WORKDIR /usr/local/src/dex (Dockerfile:22) | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/dexidp/dex |  |  | . | xx-go, --wrap | project | dichiarato | Dockerfile:20 | RUN xx-go --wrap | Wraps go for cross-compilation to the target platform. |  |  |  |  | builder stage of the image, before its WORKDIR /usr/local/src/dex (Dockerfile:22) | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/dexidp/dex/examples |  |  | . | ./examples/grpc-client/cert-gen | project | dichiarato | examples/grpc-client/README.md:14 | ./examples/grpc-client/cert-gen | Creates the CA, the server certificate and the client certificate of the gRPC example in the current folder. |  |  |  | `{"env": [{"name": "SAN", "at": "examples/grpc-client/cert-gen:3"}], "tools": [{"name": "openssl", "at": "examples/grpc-client/cert-gen:16"}]}` |  | not measured |  |  |  |  |  |  |  |  | yes | examples/grpc-client/cert-gen:18 |
| starts | github.com/dexidp/dex | gRPC management API |  | . | ./bin/dex, serve, examples/grpc-client/config.yaml | project | dichiarato | examples/grpc-client/README.md:38 | ./bin/dex serve examples/grpc-client/config.yaml | Starts dex with the gRPC API over mutual TLS (server.crt, server.key and ca.crt of cert-gen). |  |  | `[{"root": ".", "argv": ["./examples/grpc-client/cert-gen"], "declared_in": "examples/grpc-client/README.md:14"}]` |  |  | not measured |  |  |  |  |  | 5557 | examples/grpc-client/config.yaml:13 | `[{"service": "HTTP issuer", "port": 5556, "port_in": "examples/grpc-client/config.yaml:10"}, {"service": "gRPC API", "port": 5557, "port_in": "examples/grpc-client/config.yaml:13"}]` | yes | examples/grpc-client/config.yaml:12 |
| starts | github.com/dexidp/dex/examples | gRPC client example |  | . | ./bin/grpc-client, -ca-crt=ca.crt, -client-crt=client.crt, -client-key=client.key | project | dichiarato | examples/grpc-client/README.md:46 | ./bin/grpc-client -ca-crt=ca.crt -client-crt=client.crt -client-key=client.key | Runs the example client's calls against the gRPC API at 127.0.0.1:5557 (examples/grpc-client/client.go:186). |  |  | `[{"root": ".", "argv": ["./bin/dex", "serve", "examples/grpc-client/config.yaml"], "declared_in": "examples/grpc-client/README.md:38"}]` |  |  | not measured |  |  |  |  |  |  |  |  | yes |  |
| starts | github.com/dexidp/dex | Identity server |  | examples/oidc-conformance | ./run.sh | project | dichiarato | examples/oidc-conformance/run.sh:9 | ./run.sh | Starts a built dex binary with a configuration rendered from config.yaml.tmpl and exposes it through a public tunnel (cloudflared by default, ngrok with --tunnel) for the OpenID certification suite. |  |  |  |  |  | not measured |  | examples/oidc-conformance/run.sh:115 |  |  | web | 5556 | examples/oidc-conformance/run.sh:22 |  |  |  |
| starts | github.com/dexidp/dex | Identity server |  | examples/k8s | /usr/local/bin/dex, serve, /etc/dex/cfg/config.yaml | project | dichiarato | examples/k8s/dex.yaml:28 | command: ["/usr/local/bin/dex", "serve", "/etc/dex/cfg/config.yaml"] | The example Kubernetes deployment: dex over HTTPS with Kubernetes storage and a GitHub connector. |  |  |  | `{"env": [{"name": "GITHUB_CLIENT_ID", "at": "examples/k8s/dex.yaml:41"}, {"name": "GITHUB_CLIENT_SECRET", "at": "examples/k8s/dex.yaml:46"}]}` | the container of the example Kubernetes Deployment, image ghcr.io/dexidp/dex:v2.32.0 (examples/k8s/dex.yaml:26) | not measured |  |  |  |  | web | 5556 | examples/k8s/dex.yaml:32 |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | rests_on | surface | port | port_in | in_daodan | whole_system | before |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | github.com/dexidp/dex | Identity server | . | dlv, debug, ./cmd/dex, --, serve, config.dev.yaml | proposal | proposto | Debugs dex with Delve. | The development start is dex serve config.dev.yaml, and Delve builds and debugs the same main package with the same arguments; the project declares no debugger. | cmd/dex/main.go:23, config.dev.yaml:1, go.mod:3 | web | 5556 | config.dev.yaml:9 | not measured |  |  |
| starts |  |  | . | ./bin/example-app | proposal | proposto | The identity server with the example client: sign in at http://127.0.0.1:5555 through dex at 5556. | No file starts dex and the example client together; CONTRIBUTING.md runs dex with config.dev.yaml in one terminal and the example app in another. | CONTRIBUTING.md:68, CONTRIBUTING.md:74, CONTRIBUTING.md:81 | web | 5555 | examples/example-app/main.go:68 | not measured | yes | `[{"root": ".", "argv": ["make", "build"], "declared_in": "CONTRIBUTING.md:73"}, {"root": ".", "argv": ["./bin/dex", "serve", "config.dev.yaml"], "declared_in": "CONTRIBUTING.md:74"}, {"root": ".", "argv": ["make", "examples"], "declared_in": "CONTRIBUTING.md:80"}]` |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DEX_ISSUER | Issuer URL of the container configuration, http://127.0.0.1:5556/dex by default. | no | github.com/dexidp/dex | starts | config.docker.yaml:3 | no | config.docker.yaml:3 |  |  |
| DEX_STORAGE_SQLITE3_CONFIG_FILE | Path of the SQLite database of the container, /var/dex/dex.db by default. | no | github.com/dexidp/dex | starts | config.docker.yaml:8 | no | config.docker.yaml:8 |  |  |
| DEX_WEB_HTTPS | Address of the HTTPS listener; its template default is empty, so without it there is none. | no | github.com/dexidp/dex | starts | config.docker.yaml:11 | no |  |  | HTTPS listener; when set, DEX_WEB_TLS_CERT and DEX_WEB_TLS_KEY are required |
| DEX_WEB_TLS_CERT | Certificate of the HTTPS listener, required when DEX_WEB_HTTPS is set. | no | github.com/dexidp/dex | starts | config.docker.yaml:14 | no |  |  | HTTPS listener |
| DEX_WEB_TLS_KEY | Private key of the HTTPS listener; the template fails without it when DEX_WEB_HTTPS is set. | no | github.com/dexidp/dex | starts | config.docker.yaml:13 | no |  |  | HTTPS listener |
| DEX_WEB_HTTP | Address of the HTTP listener, 0.0.0.0:5556 by default. | no | github.com/dexidp/dex | starts | config.docker.yaml:16 | no | config.docker.yaml:16 |  |  |
| DEX_TELEMETRY_HTTP | Address of the telemetry listener; without it the container has none. | no | github.com/dexidp/dex | starts | config.docker.yaml:18 | no |  |  | telemetry listener with /metrics and /healthz |
| DEX_EXPIRY_DEVICE_REQUESTS | Lifetime of the device requests, 5m by default. | no | github.com/dexidp/dex | starts | config.docker.yaml:24 | no | config.docker.yaml:24 |  |  |
| DEX_EXPIRY_ID_TOKENS | Lifetime of the ID tokens (expiry.idTokens), 24h by default. | no | github.com/dexidp/dex | starts | config.docker.yaml:25 | no | config.docker.yaml:25 |  |  |
| DEX_EXPIRY_AUTH_REQUESTS | Lifetime of the auth requests (expiry.authRequests), 24h by default. | no | github.com/dexidp/dex | starts | config.docker.yaml:26 | no | config.docker.yaml:26 |  |  |
| DEX_EXPIRY_SIGNING_KEYS | Rotation period of the local signer's keys (keysRotationPeriod), 6h by default. | no | github.com/dexidp/dex | starts | config.docker.yaml:31 | no | config.docker.yaml:31 |  |  |
| DEX_SIGNER_LOCAL_ALGORITHM | Signing algorithm of the local signer, RS256 by default. | no | github.com/dexidp/dex | starts | config.docker.yaml:32 | no | config.docker.yaml:32 |  |  |
| DEX_LOG_LEVEL | Log level, info by default. | no | github.com/dexidp/dex | starts | config.docker.yaml:35 | no | config.docker.yaml:35 |  |  |
| DEX_LOG_FORMAT | Log format, text by default. | no | github.com/dexidp/dex | starts | config.docker.yaml:36 | no | config.docker.yaml:36 |  |  |
| DEX_OAUTH2_RESPONSE_TYPES | OAuth2 response types allowed (oauth2.responseTypes), [code] by default. | no | github.com/dexidp/dex | starts | config.docker.yaml:39 | no | config.docker.yaml:39 |  |  |
| DEX_OAUTH2_SKIP_APPROVAL_SCREEN | Skips the consent page (oauth2.skipApprovalScreen), false by default. | no | github.com/dexidp/dex | starts | config.docker.yaml:40 | no | config.docker.yaml:40 |  |  |
| DEX_OAUTH2_ALWAYS_SHOW_LOGIN_SCREEN | Shows the login method page even with one connector (oauth2.alwaysShowLoginScreen), false by default. | no | github.com/dexidp/dex | starts | config.docker.yaml:41 | no | config.docker.yaml:41 |  |  |
| DEX_OAUTH2_PASSWORD_CONNECTOR | Connector of the resource owner password grant (oauth2.passwordConnector, config.docker.yaml:43); unset, the template leaves it out. | no | github.com/dexidp/dex | starts | config.docker.yaml:42 | no |  |  |  |
| DEX_ENABLE_PASSWORD_DB | Turns on the local password database (enablePasswordDB), true by default. | no | github.com/dexidp/dex | starts | config.docker.yaml:46 | no | config.docker.yaml:46 |  |  |
| DEX_CONNECTORS_ENABLE_MOCK | When set, the template adds the mockCallback connector. | no | github.com/dexidp/dex | starts | config.docker.yaml:49 | no |  |  | the Example mock connector in the container configuration |
| DEX_FRONTEND_DIR | Directory of the web templates and static files. | no | github.com/dexidp/dex | starts | cmd/dex/serve.go:749 | no |  |  |  |
| DEX_ENT_ENABLED | Feature flag ent_enabled, false by default. | no | github.com/dexidp/dex | starts | pkg/featureflags/flag.go:19 | no | pkg/featureflags/set.go:6 |  | the ent storage backend in place of the SQL one |
| DEX_EXPAND_ENV | Feature flag expand_env, true by default. | no | github.com/dexidp/dex | starts | pkg/featureflags/flag.go:19 | no | pkg/featureflags/set.go:10 |  |  |
| DEX_API_CONNECTORS_CRUD | Feature flag api_connectors_crud, false by default. | no | github.com/dexidp/dex | starts, tests | pkg/featureflags/flag.go:19 | no | pkg/featureflags/set.go:13 |  | the connector methods of the gRPC API |
| DEX_CONTINUE_ON_CONNECTOR_FAILURE | Feature flag continue_on_connector_failure, true by default. | no | github.com/dexidp/dex | starts | pkg/featureflags/flag.go:19 | no | pkg/featureflags/set.go:16 |  |  |
| DEX_CONFIG_DISALLOW_UNKNOWN_FIELDS | Feature flag config_disallow_unknown_fields, false by default. | no | github.com/dexidp/dex | starts | pkg/featureflags/flag.go:19 | no | pkg/featureflags/set.go:19 |  |  |
| DEX_CLIENT_CREDENTIAL_GRANT_ENABLED_BY_DEFAULT | Feature flag client_credential_grant_enabled_by_default, false by default. | no | github.com/dexidp/dex | starts | pkg/featureflags/flag.go:19 | no | pkg/featureflags/set.go:23 |  | the client_credentials grant without listing it |
| DEX_SESSIONS_ENABLED | Feature flag sessions_enabled, false by default. | no | github.com/dexidp/dex | starts, tests | pkg/featureflags/flag.go:19 | no | pkg/featureflags/set.go:26 |  | browser auth sessions |
| DEX_API_SESSIONS_IDENTITIES_CRUD | Feature flag api_sessions_identities_crud, false by default. | no | github.com/dexidp/dex | starts, tests | pkg/featureflags/flag.go:19 | no | pkg/featureflags/set.go:29 |  | the session and identity methods of the gRPC API |
| VAULT_ADDR | Address of Vault, used when the signer configuration gives none. | no | github.com/dexidp/dex | starts | server/signer/vault.go:48 | no |  |  | the Vault signer |
| VAULT_TOKEN | Vault token, used when the signer configuration gives none. | yes | github.com/dexidp/dex | starts | server/signer/vault.go:54 | no |  |  | the Vault signer |
| KUBERNETES_SERVICE_HOST | API server host given to pods by Kubernetes. | no | github.com/dexidp/dex | starts | storage/kubernetes/client.go:560 | no |  |  | Kubernetes storage in cluster |
| KUBERNETES_SERVICE_PORT | API server port given to pods by Kubernetes. | no | github.com/dexidp/dex | starts | storage/kubernetes/client.go:560 | no |  |  | Kubernetes storage in cluster |
| DEX_KUBERNETES_CONFIG_PATH | Kubeconfig of the test cluster; without it the Kubernetes storage tests skip. | no | github.com/dexidp/dex | tests | storage/kubernetes/storage_test.go:27 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:185", "how": "literal"}, {"where": "script", "at": "Makefile:178", "how": "variable"}]` |  |
| DEX_ETCD_ENDPOINTS | Comma-separated etcd endpoints; without them the etcd tests skip. | no | github.com/dexidp/dex | tests | storage/etcd/etcd_test.go:60 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:169", "how": "reference"}]` |  |
| DEX_LDAP_HOST | Host of the test LDAP server; without it the LDAP tests skip. | no | github.com/dexidp/dex | tests | connector/ldap/ldap_test.go:689 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:171", "how": "literal"}]` |  |
| DEX_LDAP_PORT | LDAP port of the test server, 389 by default. | no | github.com/dexidp/dex | tests | connector/ldap/ldap_test.go:701 | no | connector/ldap/ldap_test.go:701 | `[{"where": "ci", "at": ".github/workflows/ci.yaml:172", "how": "literal"}]` |  |
| DEX_LDAP_TLS_PORT | LDAPS port of the test server, 636 by default. | no | github.com/dexidp/dex | tests | connector/ldap/ldap_test.go:705 | no | connector/ldap/ldap_test.go:705 | `[{"where": "ci", "at": ".github/workflows/ci.yaml:173", "how": "literal"}]` |  |
| DEX_KEYSTONE_URL | URL of the test Keystone. | no | github.com/dexidp/dex | tests | connector/keystone/keystone_test.go:603 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:175", "how": "reference"}]` |  |
| DEX_KEYSTONE_ADMIN_URL | Admin URL of the test Keystone. | no | github.com/dexidp/dex | tests | connector/keystone/keystone_test.go:604 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:176", "how": "reference"}]` |  |
| DEX_KEYSTONE_ADMIN_USER | Admin user of the test Keystone. | no | github.com/dexidp/dex | tests | connector/keystone/keystone_test.go:605 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:177", "how": "literal"}]` |  |
| DEX_KEYSTONE_ADMIN_PASS | Admin password of the test Keystone. | yes | github.com/dexidp/dex | tests | connector/keystone/keystone_test.go:606 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:178", "how": "literal"}]` |  |
| DEX_VAULT_ADDR | Address of the test Vault; without it the Vault signer tests do not run on Vault. | no | github.com/dexidp/dex | tests | server/signer/vault_integration_test.go:45 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:180", "how": "reference"}]` |  |
| DEX_VAULT_TOKEN | Token of the test Vault. | yes | github.com/dexidp/dex | tests | server/signer/vault_integration_test.go:46 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:181", "how": "literal"}]` |  |
| DEX_OPENBAO_ADDR | Address of the test OpenBao. | no | github.com/dexidp/dex | tests | server/signer/vault_integration_test.go:56 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:182", "how": "reference"}]` |  |
| DEX_OPENBAO_TOKEN | Token of the test OpenBao. | yes | github.com/dexidp/dex | tests | server/signer/vault_integration_test.go:57 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:183", "how": "literal"}]` |  |
| DEX_POSTGRES_HOST | Host of the test Postgres; without it the Postgres tests skip (storage/sql/config_test.go:220). | no | github.com/dexidp/dex | tests | storage/sql/config_test.go:95 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:160", "how": "literal"}]` |  |
| DEX_POSTGRES_PORT | Port of the test Postgres, 5432 by default. | no | github.com/dexidp/dex | tests | storage/sql/config_test.go:224 | no | storage/sql/config_test.go:223 | `[{"where": "ci", "at": ".github/workflows/ci.yaml:161", "how": "reference"}]` |  |
| DEX_POSTGRES_DATABASE | Database of the Postgres tests, postgres by default. | no | github.com/dexidp/dex | tests | storage/sql/config_test.go:235 | no | storage/sql/config_test.go:235 | `[{"where": "ci", "at": ".github/workflows/ci.yaml:157", "how": "literal"}]` |  |
| DEX_POSTGRES_USER | User of the Postgres tests, postgres by default. | no | github.com/dexidp/dex | tests | storage/sql/config_test.go:236 | no | storage/sql/config_test.go:236 | `[{"where": "ci", "at": ".github/workflows/ci.yaml:158", "how": "literal"}]` |  |
| DEX_POSTGRES_PASSWORD | Password of the Postgres test user. | yes | github.com/dexidp/dex | tests | storage/sql/config_test.go:237 | no | storage/sql/config_test.go:237 | `[{"where": "ci", "at": ".github/workflows/ci.yaml:159", "how": "literal"}]` |  |
| DOCKER_USERNAME | Docker Hub user of the image push, passed to the Artifacts workflow. | yes | github.com/dexidp/dex | release | .github/workflows/artifacts.yaml:122 | no |  | `[{"where": "ci", "at": ".github/workflows/release.yaml:17", "how": "secret"}, {"where": "ci", "at": ".github/workflows/ci.yaml:212", "how": "secret"}]` | pushing the image to Docker Hub |
| DOCKER_PASSWORD | Docker Hub password of the image push, passed to the Artifacts workflow. | yes | github.com/dexidp/dex | release | .github/workflows/artifacts.yaml:123 | no |  | `[{"where": "ci", "at": ".github/workflows/release.yaml:18", "how": "secret"}, {"where": "ci", "at": ".github/workflows/ci.yaml:213", "how": "secret"}]` | pushing the image to Docker Hub |
| DEX_MYSQL_HOST | Host of the test MySQL 5.7 of the SQL backend. | no | github.com/dexidp/dex | tests | storage/sql/config_test.go:249 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:136", "how": "literal"}]` |  |
| DEX_MYSQL_PORT | Port of the test MySQL 5.7. | no | github.com/dexidp/dex | tests | storage/sql/config_test.go:258 | no | storage/sql/config_test.go:257 | `[{"where": "ci", "at": ".github/workflows/ci.yaml:137", "how": "reference"}]` |  |
| DEX_MYSQL_DATABASE | Database of the MySQL 5.7 tests. | no | github.com/dexidp/dex | tests | storage/sql/config_test.go:269 | no | storage/sql/config_test.go:269 | `[{"where": "ci", "at": ".github/workflows/ci.yaml:133", "how": "literal"}]` |  |
| DEX_MYSQL_USER | User of the MySQL 5.7 tests. | no | github.com/dexidp/dex | tests | storage/sql/config_test.go:270 | no | storage/sql/config_test.go:270 | `[{"where": "ci", "at": ".github/workflows/ci.yaml:134", "how": "literal"}]` |  |
| DEX_MYSQL_PASSWORD | Password of the MySQL 5.7 test user. | yes | github.com/dexidp/dex | tests | storage/sql/config_test.go:271 | no | storage/sql/config_test.go:271 | `[{"where": "ci", "at": ".github/workflows/ci.yaml:135", "how": "literal"}]` |  |
| DEX_MYSQL8_HOST | Host of the test MySQL 8.0 of the SQL backend. | no | github.com/dexidp/dex | tests | storage/sql/config_test.go:286 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:148", "how": "literal"}]` |  |
| DEX_MYSQL8_PORT | Port of the test MySQL 8.0. | no | github.com/dexidp/dex | tests | storage/sql/config_test.go:295 | no | storage/sql/config_test.go:294 | `[{"where": "ci", "at": ".github/workflows/ci.yaml:149", "how": "reference"}]` |  |
| DEX_MYSQL8_DATABASE | Database of the MySQL 8.0 tests. | no | github.com/dexidp/dex | tests | storage/sql/config_test.go:306 | no | storage/sql/config_test.go:306 | `[{"where": "ci", "at": ".github/workflows/ci.yaml:145", "how": "literal"}]` |  |
| DEX_MYSQL8_USER | User of the MySQL 8.0 tests. | no | github.com/dexidp/dex | tests | storage/sql/config_test.go:307 | no | storage/sql/config_test.go:307 | `[{"where": "ci", "at": ".github/workflows/ci.yaml:146", "how": "literal"}]` |  |
| DEX_MYSQL8_PASSWORD | Password of the MySQL 8.0 test user. | yes | github.com/dexidp/dex | tests | storage/sql/config_test.go:308 | no | storage/sql/config_test.go:308 | `[{"where": "ci", "at": ".github/workflows/ci.yaml:147", "how": "literal"}]` |  |
| DEX_MYSQL_ENT_HOST | Host of the test MySQL 5.7 of the ent backend. | no | github.com/dexidp/dex | tests | storage/ent/mysql_test.go:16 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:142", "how": "literal"}]` |  |
| DEX_MYSQL_ENT_PORT | Port of the ent MySQL 5.7. | no | github.com/dexidp/dex | tests | storage/ent/mysql_test.go:17 | no | storage/ent/mysql_test.go:95 | `[{"where": "ci", "at": ".github/workflows/ci.yaml:143", "how": "reference"}]` |  |
| DEX_MYSQL_ENT_DATABASE | Database of the ent MySQL 5.7 tests. | no | github.com/dexidp/dex | tests | storage/ent/mysql_test.go:18 | no | storage/ent/mysql_test.go:32 | `[{"where": "ci", "at": ".github/workflows/ci.yaml:139", "how": "literal"}]` |  |
| DEX_MYSQL_ENT_USER | User of the ent MySQL 5.7 tests. | no | github.com/dexidp/dex | tests | storage/ent/mysql_test.go:19 | no | storage/ent/mysql_test.go:33 | `[{"where": "ci", "at": ".github/workflows/ci.yaml:140", "how": "literal"}]` |  |
| DEX_MYSQL_ENT_PASSWORD | Password of the ent MySQL 5.7 test user. | yes | github.com/dexidp/dex | tests | storage/ent/mysql_test.go:20 | no | storage/ent/mysql_test.go:34 | `[{"where": "ci", "at": ".github/workflows/ci.yaml:141", "how": "literal"}]` |  |
| DEX_MYSQL8_ENT_HOST | Host of the test MySQL 8.0 of the ent backend. | no | github.com/dexidp/dex | tests | storage/ent/mysql_test.go:22 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:154", "how": "literal"}]` |  |
| DEX_MYSQL8_ENT_PORT | Port of the ent MySQL 8.0. | no | github.com/dexidp/dex | tests | storage/ent/mysql_test.go:23 | no | storage/ent/mysql_test.go:121 | `[{"where": "ci", "at": ".github/workflows/ci.yaml:155", "how": "reference"}]` |  |
| DEX_MYSQL8_ENT_DATABASE | Database of the ent MySQL 8.0 tests. | no | github.com/dexidp/dex | tests | storage/ent/mysql_test.go:24 | no | storage/ent/mysql_test.go:52 | `[{"where": "ci", "at": ".github/workflows/ci.yaml:151", "how": "literal"}]` |  |
| DEX_MYSQL8_ENT_USER | User of the ent MySQL 8.0 tests. | no | github.com/dexidp/dex | tests | storage/ent/mysql_test.go:25 | no | storage/ent/mysql_test.go:53 | `[{"where": "ci", "at": ".github/workflows/ci.yaml:152", "how": "literal"}]` |  |
| DEX_MYSQL8_ENT_PASSWORD | Password of the ent MySQL 8.0 test user. | yes | github.com/dexidp/dex | tests | storage/ent/mysql_test.go:26 | no | storage/ent/mysql_test.go:54 | `[{"where": "ci", "at": ".github/workflows/ci.yaml:153", "how": "literal"}]` |  |
| DEX_POSTGRES_ENT_HOST | Host of the test Postgres of the ent backend. | no | github.com/dexidp/dex | tests | storage/ent/postgres_test.go:16 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:166", "how": "literal"}]` |  |
| DEX_POSTGRES_ENT_PORT | Port of the ent Postgres. | no | github.com/dexidp/dex | tests | storage/ent/postgres_test.go:17 | no | storage/ent/postgres_test.go:55 | `[{"where": "ci", "at": ".github/workflows/ci.yaml:167", "how": "reference"}]` |  |
| DEX_POSTGRES_ENT_DATABASE | Database of the ent Postgres tests. | no | github.com/dexidp/dex | tests | storage/ent/postgres_test.go:18 | no | storage/ent/postgres_test.go:26 | `[{"where": "ci", "at": ".github/workflows/ci.yaml:163", "how": "literal"}]` |  |
| DEX_POSTGRES_ENT_USER | User of the ent Postgres tests. | no | github.com/dexidp/dex | tests | storage/ent/postgres_test.go:19 | no | storage/ent/postgres_test.go:27 | `[{"where": "ci", "at": ".github/workflows/ci.yaml:164", "how": "literal"}]` |  |
| DEX_POSTGRES_ENT_PASSWORD | Password of the ent Postgres test user. | yes | github.com/dexidp/dex | tests | storage/ent/postgres_test.go:20 | no | storage/ent/postgres_test.go:28 | `[{"where": "ci", "at": ".github/workflows/ci.yaml:165", "how": "literal"}]` |  |
| KUBERNETES_POD_NAMESPACE | Namespace of the dex pod, read when the in-cluster configuration is used (storage/kubernetes/client.go:572). | no | github.com/dexidp/dex | starts | storage/kubernetes/client.go:524 | no |  |  | Kubernetes storage in cluster |
| CGO_ENABLED | Turns on cgo for the image build (go-sqlite3 needs it). | no | github.com/dexidp/dex | builds | Dockerfile:36 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:26", "how": "literal"}]` |  |
| GOPROXY | Build argument passed to go mod download. | no | github.com/dexidp/dex | builds | Dockerfile:30 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:24", "how": "variable"}]` |  |
| VERSION | Version written into the binary; scripts/git-version gives it when unset. | no | github.com/dexidp/dex | builds | Makefile:13 | no | Makefile:13 | `[{"where": "dockerfile", "at": "Dockerfile:35", "how": "variable"}]` |  |
| BASE_IMAGE | Base of the final image stage, alpine by default. | no | github.com/dexidp/dex | builds | Dockerfile:56 | no | Dockerfile:1 |  |  |
| TZ | set on the postgres and postgres-ent service containers of the CI test job | no | github.com/dexidp/dex | tests | .github/workflows/ci.yaml:20 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:20", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yaml:28", "how": "literal"}]` |  |
| MYSQL_ROOT_PASSWORD | set on the four MySQL service containers of the CI test job and of the development MySQL services | yes | github.com/dexidp/dex | tests | .github/workflows/ci.yaml:36 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:36", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yaml:45", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yaml:54", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yaml:63", "how": "literal"}, {"where": "compose", "at": "docker-compose.yaml:18", "how": "literal"}, {"where": "compose", "at": "docker-compose.yaml:27", "how": "literal"}]` |  |
| MYSQL_DATABASE | set on the four MySQL service containers of the CI test job (dex) and of the development MySQL services | no | github.com/dexidp/dex | tests | .github/workflows/ci.yaml:37 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:37", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yaml:46", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yaml:55", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yaml:64", "how": "literal"}, {"where": "compose", "at": "docker-compose.yaml:15", "how": "literal"}, {"where": "compose", "at": "docker-compose.yaml:24", "how": "literal"}]` |  |
| ETCD_LISTEN_CLIENT_URLS | set on the etcd service container of the CI test job and of the development etcd service | no | github.com/dexidp/dex | tests | .github/workflows/ci.yaml:74 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:74", "how": "literal"}, {"where": "compose", "at": "docker-compose.yaml:39", "how": "literal"}]` |  |
| ETCD_ADVERTISE_CLIENT_URLS | set on the etcd service container of the CI test job and of the development etcd service | no | github.com/dexidp/dex | tests | .github/workflows/ci.yaml:75 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:75", "how": "literal"}, {"where": "compose", "at": "docker-compose.yaml:40", "how": "literal"}]` |  |
| VAULT_DEV_ROOT_TOKEN_ID | set on the vault service container of the CI test job and of the development Vault service | yes | github.com/dexidp/dex | tests | .github/workflows/ci.yaml:90 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:90", "how": "literal"}, {"where": "compose", "at": "docker-compose.yaml:61", "how": "literal"}]` |  |
| VAULT_DEV_LISTEN_ADDRESS | set on the vault service container of the CI test job and of the development Vault service | no | github.com/dexidp/dex | tests | .github/workflows/ci.yaml:91 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:91", "how": "literal"}, {"where": "compose", "at": "docker-compose.yaml:62", "how": "literal"}]` |  |
| BAO_DEV_ROOT_TOKEN_ID | set on the openbao service container of the CI test job and of the development OpenBao service | yes | github.com/dexidp/dex | tests | .github/workflows/ci.yaml:99 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:99", "how": "literal"}, {"where": "compose", "at": "docker-compose.yaml:71", "how": "literal"}]` |  |
| BAO_DEV_LISTEN_ADDRESS | set on the openbao service container of the CI test job and of the development OpenBao service | no | github.com/dexidp/dex | tests | .github/workflows/ci.yaml:100 | no |  | `[{"where": "ci", "at": ".github/workflows/ci.yaml:100", "how": "literal"}, {"where": "compose", "at": "docker-compose.yaml:72", "how": "literal"}]` |  |
| TRIVY_SKIP_DB_UPDATE | set on the Trivy scan step of the image job to the cache-hit output of the Trivy cache step | no | github.com/dexidp/dex | release | .github/workflows/artifacts.yaml:246 | no |  | `[{"where": "ci", "at": ".github/workflows/artifacts.yaml:246", "how": "variable"}]` |  |
| TRIVY_SKIP_JAVA_DB_UPDATE | set on the Trivy scan step of the image job to the cache-hit output of the Trivy cache step | no | github.com/dexidp/dex | release | .github/workflows/artifacts.yaml:247 | no |  | `[{"where": "ci", "at": ".github/workflows/artifacts.yaml:247", "how": "variable"}]` |  |
| SAN | Subject alternative names of the example certificates, e.g. IP.1:127.0.0.1 (examples/grpc-client/README.md:11); cert-gen exits without it. | no | github.com/dexidp/dex/examples | prepares | examples/grpc-client/cert-gen:3 | yes |  |  |  |
| GITHUB_ACTIONS | Set by the GitHub Actions runner; when defined, make test and make testrace use the github-actions gotestsum format (Makefile:128). | no | github.com/dexidp/dex | tests | Makefile:127 | no |  |  |  |
| GITHUB_CLIENT_ID | Client ID of the GitHub OAuth app, from the github-client Kubernetes secret, expanded into the connector configuration. | no | github.com/dexidp/dex | starts | examples/k8s/dex.yaml:89 | no |  | `[{"where": "deployment", "at": "examples/k8s/dex.yaml:41", "how": "reference"}]` | GitHub connector of the Kubernetes example |
| GITHUB_CLIENT_SECRET | Client secret of the GitHub OAuth app, from the github-client Kubernetes secret. | yes | github.com/dexidp/dex | starts | examples/k8s/dex.yaml:90 | no |  | `[{"where": "deployment", "at": "examples/k8s/dex.yaml:46", "how": "reference"}]` | GitHub connector of the Kubernetes example |
| MYSQL_USER | set on the mysql and mysql8 development containers (make up) | no |  | prepares | docker-compose.yaml:16 | no |  | `[{"where": "compose", "at": "docker-compose.yaml:16", "how": "literal"}, {"where": "compose", "at": "docker-compose.yaml:25", "how": "literal"}]` |  |
| MYSQL_PASSWORD | set on the mysql and mysql8 development containers (make up) | yes |  | prepares | docker-compose.yaml:17 | no |  | `[{"where": "compose", "at": "docker-compose.yaml:17", "how": "literal"}, {"where": "compose", "at": "docker-compose.yaml:26", "how": "literal"}]` |  |
| POSTGRES_DB | set on the postgres development container (make up) | no |  | prepares | docker-compose.yaml:32 | no |  | `[{"where": "compose", "at": "docker-compose.yaml:32", "how": "literal"}]` |  |
| POSTGRES_USER | set on the postgres development container (make up) | no |  | prepares | docker-compose.yaml:33 | no |  | `[{"where": "compose", "at": "docker-compose.yaml:33", "how": "literal"}]` |  |
| POSTGRES_PASSWORD | set on the postgres development container (make up) | yes |  | prepares | docker-compose.yaml:34 | no |  | `[{"where": "compose", "at": "docker-compose.yaml:34", "how": "literal"}]` |  |
| LDAP_BASE_DN | set on the OpenLDAP container that the CI test job starts with docker-compose.test.yaml (.github/workflows/ci.yaml:122) and on the development one | no |  | prepares, tests | docker-compose.test.yaml:10 | no |  | `[{"where": "compose", "at": "docker-compose.test.yaml:10", "how": "literal"}, {"where": "compose", "at": "docker-compose.yaml:51", "how": "literal"}]` |  |
| LDAP_TLS | set on the OpenLDAP test and development containers | no |  | prepares, tests | docker-compose.test.yaml:11 | no |  | `[{"where": "compose", "at": "docker-compose.test.yaml:11", "how": "literal"}, {"where": "compose", "at": "docker-compose.yaml:52", "how": "literal"}]` |  |
| LDAP_TLS_VERIFY_CLIENT | set on the OpenLDAP containers; the LDAP example downgrades it to try because dex sends no client certificate (examples/ldap/docker-compose.yaml:16) | no |  | prepares, tests | docker-compose.test.yaml:12 | no |  | `[{"where": "compose", "at": "docker-compose.test.yaml:12", "how": "literal"}, {"where": "compose", "at": "docker-compose.yaml:53", "how": "literal"}, {"where": "compose", "at": "examples/ldap/docker-compose.yaml:17", "how": "literal"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/dexidp/dex | Password login page | form | action="{{ .PostURL }}" | Email and password of a static password of the configuration, or of one created over the gRPC API; config.dev.yaml seeds admin@example.com, whose hash is on a line not read. | web/templates/password.html:5 | server/connectors/password.go:55 | `{"from": "seed", "env": [], "at": "config.dev.yaml:32", "user": "admin@example.com"}` | Password sign-in, Resource owner password grant |
| github.com/dexidp/dex | Login method page | external provider | type: mockCallback | The Example connector of the development configuration answers the callback with a fixed identity, without credentials. | config.dev.yaml:25 | connector/mock/connectortest.go:61 | `{"from": "none", "env": [], "at": "connector/mock/connectortest.go:22", "user": "kilgore@kilgore.trout"}` | Upstream OAuth2 and OpenID Connect sign-in, Authorization response to the client |
| github.com/dexidp/dex | Login method page | external provider | "/auth/{connector}" | An account at the upstream provider of a configured connector (GitHub, GitLab, Google, Microsoft, LinkedIn, Bitbucket, Gitea, OpenShift, OIDC, OAuth2, SAML). | server/authflow/handler.go:58 | server/authflow/callback.go:75 | `{"from": "external", "env": [], "at": "server/connector.go:26", "user": null}` | Upstream OAuth2 and OpenID Connect sign-in, SAML sign-in, Refresh token grant |
| github.com/dexidp/dex | Token endpoint | basic | authenticateClient | Client id and secret of a registered client; config.dev.yaml seeds example-app, whose secret is a literal on line 22. | server/grants/grants.go:230 | server/grants/clientauth.go:36 | `{"from": "seed", "env": [], "at": "config.dev.yaml:18", "user": "example-app"}` | Authorization code exchange, Client credentials grant, Token introspection |
| github.com/dexidp/dex | gRPC management API | certificate | grpc.Dial(hostAndPort, grpc.WithTransportCredentials(creds)) | A client certificate signed by the CA the gRPC server trusts, required only when grpc.tlsClientCA is set (cmd/dex/serve.go:627); examples/grpc-client/cert-gen creates the CA, server and client certificates. | examples/grpc-client/client.go:39 | cmd/dex/serve.go:879 | `{"from": "seed", "env": [], "at": "examples/grpc-client/cert-gen:32", "user": null}` | Client and password administration over gRPC, Connector administration over gRPC, Session, identity and consent administration over gRPC |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| the legacy api/api.proto service (package api, 11 methods) is not a node | no non-generated Go file imports github.com/dexidp/dex/api; the server registers only api/v2 (cmd/dex/serve.go:645) |
| docs/, README.md and the other top-level documents are not node members | documentation |
| examples/k8s, examples/ldap, examples/oidc-conformance and the example configuration files are covered only by the Dex node | sample deployments and configuration, not running parts of dex |

### Of the graph

| what | class |
| --- | --- |
| every HTTP route of the issuer is registered under the issuer's path (router.go joins IssuerPath and the pattern at server/router/router.go:80): the paths above are relative to it, /dex in config.dev.yaml | route_prefix |
| the gRPC routes are the method names of api/v2/api_grpc.pb.go, generated from api/v2/api.proto, served by the server registered at cmd/dex/serve.go:645 on the grpc.addr listener | generated |
| the router does not restrict methods (server/router/router.go:79-100); a method is written where the handler checks it (server/authflow/callback.go:21, login.go:158, password.go:66, device.go:103/223/259/312, mfa/totp.go:126, mfa/webauthn.go:310/402, consent.go:91, logout.go:91, introspection.go:206, grants.go:194), * elsewhere | method_in_handler |
| the example app's callback route is /callback by default; examples/example-app/server/server.go:210-214 replaces it with the path of the app's redirect URI (s.redirectURI) | route_prefix |
| the connector-specific endpoints called through the OAuth2 library (authorize and token URLs of each provider) are configuration of golang.org/x/oauth2, not calls written in dex | library_call |
| the SAML connector makes no server call: the browser posts the SAMLRequest to the SSO URL (connector/saml/saml.go:467, server/authflow/login.go:222) | browser_call |
| the back-channel logout POST goes to each client's BackchannelLogoutURI (server/backchannel/backchannel.go:135), a URL stored per client, not a service declared by the project | dynamic_target |
| client IDs, client secrets and password hashes can be read from environment variables whose names the configuration chooses (IDEnv at cmd/dex/serve.go:240, SecretEnv at 249, HashFromEnv at cmd/dex/config.go:260) | dynamic_name |
| the in-memory backend (storage/memory/memory.go) and the static overlays of storage/static.go keep the same entities without a table or resource | other_store |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| github.com/dexidp/dex/api/v2 | the api/v2 module has no test | no _test.go file under api/v2; it holds the generated gRPC client and messages | no_tests |
| github.com/dexidp/dex | lint: make lint runs golangci-lint (Makefile:152), and the CI Lint job runs it (.github/workflows/ci.yaml:204); make fix formats with golangci-lint fmt (Makefile:159); make kind-down deletes the test cluster (Makefile:182) and make clean deletes bin/ (Makefile:201) | lint, formatting and teardown are not command kinds | other_kind |
| github.com/dexidp/dex/examples | whether go run ./examples/example-app (examples/example-app/README.md:7) runs from the repository root | examples/ is a module of its own (examples/go.mod:1) and no go.work exists; the command was not run | not_established |
| github.com/dexidp/dex | the login, consent, device, MFA and logout pages of web/templates, and the example app's pages | no browser test runner or UI test file is in the repository; the Go tests call the handlers directly | no_ui_tests |
|  | devenv.nix turns on dotenv (devenv.nix:7) | no .env file is in the repository; its variables are not known | environment_file |
| github.com/dexidp/dex | the GitHub, GitLab, Google, Microsoft, LinkedIn, Bitbucket, Gitea, OpenShift, Crowd, Keystone, LDAP, OIDC, OAuth2 and SAML connectors | each needs an application registered at the provider and a user account there | external_account_required |
| github.com/dexidp/dex | config.dev.yaml:22 (secret of the static client example-app) and config.dev.yaml:33 (a line of the static password admin@example.com, filtered as a hash line) | literal values in the development configuration; not read, not copied | secret_in_source |
| github.com/dexidp/dex | .github/workflows/ci.yaml lines 36, 45, 54, 63 (MYSQL_ROOT_PASSWORD), 40, 49, 58, 67 (the root password inline in the MySQL health command), 90 (VAULT_DEV_ROOT_TOKEN_ID), 99 (BAO_DEV_ROOT_TOKEN_ID), 135, 141, 147, 153, 159, 165 (DEX_*_PASSWORD), 178 (DEX_KEYSTONE_ADMIN_PASS), 181 (DEX_VAULT_TOKEN), 183 (DEX_OPENBAO_TOKEN) | literal values of the CI test services; neither a secrets reference nor empty | secret_in_source |
| github.com/dexidp/dex | storage/ent/mysql_test.go:34 and 54, storage/ent/postgres_test.go:28, storage/sql/config_test.go:237, 271 and 308, storage/sql/postgres_test.go:30 | literal default passwords of the SQL and ent storage tests, used when the DEX_*_PASSWORD variable is unset | secret_in_source |
|  | examples/config-dev.yaml:227 and 295, examples/config-ad-kubelogin.yaml:25 and 58, examples/ldap/config-ldap.yaml:34 and 80, examples/k8s/dex.yaml:101 and 107 | literal values of secret or password keys and password hashes in the example configurations; neither a reference nor empty | secret_in_source |
| github.com/dexidp/dex/examples | examples/grpc-client/client.go:50 | a literal bcrypt hash of the example password the client creates | secret_in_source |
| github.com/dexidp/dex | client IDs, client secrets and password hashes read from variables whose names the configuration picks (cmd/dex/serve.go:240, 249; cmd/dex/config.go:260) | the variable names are data of each deployment's configuration | not_established |
|  | docker-compose.yaml lines 7 (a password inline in a commented mysql command), 17, 18, 26, 27 (MySQL passwords), 34 (POSTGRES_PASSWORD), 61 (VAULT_DEV_ROOT_TOKEN_ID), 71 (BAO_DEV_ROOT_TOKEN_ID) | literal values of the development services; neither a reference nor empty | secret_in_source |
|  | the release image is built and pushed by the docker/build-push-action step (.github/workflows/artifacts.yaml:128), and make down (Makefile:170) tears the development services down | an action step without command words, and a teardown, are not command kinds | other_kind |
