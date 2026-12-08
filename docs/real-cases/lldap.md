# LLDAP (`lldap`)

Written by `python tests/references/case_pages.py` from the references in `examples/lldap/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/lldap/lldap |
| commit | 99c510a7a603df1cdaca00a9ffff95ec73b296eb |
| licence | GPL-3.0 |
| why | Cargo workspace of sixteen crates where the Actix server, the Yew WebAssembly front end and the GraphQL and ORM crates each carry their own frameworks, mostly through workspace = true |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 90 |
| flows | 63 |
| flow steps | 497 |
| modules | 17 |
| entry points | 172 |
| routes joined to callers | 100 |
| external calls | 34 |
| stores | 25 |
| declared commands | 72 |
| proposed commands | 1 |
| environment variables | 98 |
| of which secret | 15 |
| logins | 11 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LLDAP | altro |  |  |  | A light LDAP server for authentication: one binary that answers LDAP, an HTTP authentication API and a GraphQL API over one SQL database, with a WebAssembly administration interface and two command-line tools. | . | `[{"at": "server/Cargo.toml:4", "has": "Super-simple and lightweight LDAP server"}, {"at": "Cargo.toml:9", "has": "default-members"}]` |  |  |  |  |  |  |
| Server | servizio o API |  | LLDAP |  | The lldap binary: it binds the LDAP port and the HTTP port in one process and serves the directory from the database. | server, crates/ldap, crates/graphql-server, crates/sql-backend-handler, crates/access-control, crates/domain-handlers, crates/opaque-handler, crates/domain, crates/auth, crates/validation, crates/frontend-options, crates/test-utils | `[{"at": "server/src/main.rs:308", "has": "run_server_command(opts)"}, {"at": "server/src/main.rs:214", "has": "tcp_server::build_tcp_server"}]` |  |  |  |  |  |  |
| Web interface | applicazione |  | LLDAP | Browser | The administration interface, a Yew application compiled to WebAssembly that the server hands to the browser; administrators manage users, groups and attribute schemas, users edit their own details and password. | app | `[{"at": "app/src/lib.rs:14", "has": "yew::start_app"}, {"at": "app/index.html:6", "has": "LLDAP Administration"}]` |  |  |  |  |  |  |
| Database | database |  | LLDAP | SQLite, Postgres, Mysql | The SQL database of the directory, reached through SeaORM at database_url: a SQLite file by default, PostgreSQL or MySQL by configuration. The server creates and upgrades its tables at start. | crates/domain-model, crates/sql-backend-handler/src/sql_migrations.rs, crates/sql-backend-handler/src/sql_tables.rs, server/src/jwt_sql_tables.rs, server/src/database_string.rs | `[{"at": "server/src/main.rs:117", "has": "Database::connect(sql_opt)"}, {"at": "server/src/configuration.rs:130", "has": "sqlite://users.db?mode=rwc"}]` |  |  |  |  |  |  |
| Migration tool | applicazione |  | LLDAP |  | An interactive command-line program (lldap_migration_tool) that copies users, groups and memberships from another LDAP server into LLDAP through its HTTP API. | migration-tool | `[{"at": "migration-tool/src/main.rs:189", "has": "The migration tool requires access to both the original LDAP"}]` |  |  |  |  |  |  |
| Password tool | applicazione |  | LLDAP |  | A command-line program (lldap_set_password) that sets the password of one user through the server's HTTP API. | set-password | `[{"at": "set-password/src/main.rs:9", "has": "Set the password for a user in LLDAP"}]` |  |  |  |  |  |  |
| Bootstrap script | altro |  | LLDAP |  | A shell script shipped in the image that creates or updates users, groups and attribute schemas from JSON files, through the GraphQL API and the password tool. | scripts/bootstrap.sh | `[{"at": "scripts/bootstrap.sh:111", "has": "$LLDAP_URL/api/graphql"}, {"at": "Dockerfile:83", "has": "scripts/bootstrap.sh"}]` |  |  |  |  |  |  |
| Docker image | altro |  | LLDAP |  | The container image of the server with the web files and the two tools: its entrypoint copies the configuration template into /data and starts lldap run. | Dockerfile, docker-entrypoint.sh, docker-entrypoint-rootless.sh, .dockerignore, .github/workflows/Dockerfile.ci.alpine, .github/workflows/Dockerfile.ci.alpine-base, .github/workflows/Dockerfile.ci.alpine-rootless, .github/workflows/Dockerfile.ci.debian, .github/workflows/Dockerfile.ci.debian-base, .github/workflows/Dockerfile.ci.debian-rootless | `[{"at": "Dockerfile:96", "has": "docker-entrypoint.sh"}, {"at": "docker-entrypoint.sh:31", "has": "/app/lldap"}]` |  |  |  |  |  |  |
| Continuous integration | altro |  | LLDAP | Github Actions | The two workflows and the scripts they call: tests, lints and coverage on every push, then the static binaries, the web build, the database tests, the images and the release archives. | .github/workflows/rust.yml, .github/workflows/docker-build-static.yml, .github/workflows/Dockerfile.dev, .github/codecov.yml, .github/dependabot.yml, Makefile, prepare-release.sh, export_schema.sh, app/build.sh, scripts/sqlite_dump_commands.sh | `[{"at": ".github/workflows/rust.yml:47", "has": "test --verbose --workspace"}, {"at": ".github/workflows/docker-build-static.yml:158", "has": "-p lldap -p lldap_migration_tool -p lldap_set_password"}]` |  |  |  |  |  |  |
| LDAP server | servizio o API |  | Server |  | The LDAP listener (port 3890, LDAPS on 6360 when enabled): one session per connection, each message handed to the handler of its operation. | server/src/ldap_server.rs, crates/ldap, server/src/tls.rs | `[{"at": "server/src/ldap_server.rs:162", "has": ".bind(\"ldap\""}, {"at": "crates/ldap/src/handler.rs:298", "has": "handle_ldap_message"}]` |  |  |  |  |  |  |
| LDAP bind | autenticazione |  | LDAP server |  | The bind and unbind operations: a simple bind checks the password and keeps the user's permissions for the session. | crates/ldap/src/handler.rs::do_bind, crates/ldap/src/password.rs::do_bind | `[{"at": "crates/ldap/src/handler.rs:300", "has": "LdapOp::BindRequest"}, {"at": "crates/ldap/src/handler.rs:305", "has": "LdapOp::UnbindRequest"}]` |  |  |  |  |  |  |
| LDAP search and compare | servizio o API |  | LDAP server |  | The search and compare operations over users and groups, with the root DSE and the subschema entry. | crates/ldap/src/search.rs, crates/ldap/src/compare.rs, crates/ldap/src/core, crates/ldap/src/handler.rs::do_search_or_dse, crates/ldap/src/handler.rs::do_compare | `[{"at": "crates/ldap/src/handler.rs:301", "has": "LdapOp::SearchRequest"}, {"at": "crates/ldap/src/handler.rs:327", "has": "LdapOp::CompareRequest"}]` |  |  |  |  |  |  |
| LDAP add and delete | servizio o API |  | LDAP server |  | The add and delete operations: an administrator creates or removes a user or a group by its DN. | crates/ldap/src/create.rs, crates/ldap/src/delete.rs, crates/ldap/src/handler.rs::create_user_or_group, crates/ldap/src/handler.rs::delete_user_or_group | `[{"at": "crates/ldap/src/handler.rs:319", "has": "LdapOp::AddRequest"}, {"at": "crates/ldap/src/handler.rs:323", "has": "LdapOp::DelRequest"}]` |  |  |  |  |  |  |
| LDAP password change | autenticazione |  | LDAP server |  | The modify operation on userPassword and the password-modify extended operation; the same dispatcher answers Who am I. | crates/ldap/src/modify.rs, crates/ldap/src/password.rs::do_password_modification, crates/ldap/src/password.rs::change_password, crates/ldap/src/handler.rs::do_extended_request, crates/ldap/src/handler.rs::do_modify_request | `[{"at": "crates/ldap/src/handler.rs:317", "has": "LdapOp::ModifyRequest"}, {"at": "crates/ldap/src/handler.rs:196", "has": "OID_PASSWORD_MODIFY"}]` |  |  |  |  |  |  |
| Authentication API | autenticazione |  | Server |  | The HTTP routes under /auth: login, token refresh, logout, password registration and password reset, with the signed tokens they issue and check. | server/src/auth_service.rs | `[{"at": "server/src/tcp_server.rs:141", "has": "web::scope(\"/auth\")"}, {"at": "server/src/auth_service.rs:626", "has": "configure_server"}]` | POST /auth/opaque/login/start, POST /auth/opaque/login/finish, POST /auth/simple/login, GET /auth/refresh, GET /auth/logout, POST /auth/opaque/register/start, POST /auth/opaque/register/finish, POST /auth/reset/step1/{user_id}, GET /auth/reset/step2/{token} |  |  |  |  |  |
| Login routes | autenticazione |  | Authentication API |  | Login with the OPAQUE exchange or with a plain password, refresh of the token from the refresh token, and logout. | server/src/auth_service.rs::opaque_login_start, server/src/auth_service.rs::opaque_login_finish, server/src/auth_service.rs::simple_login, server/src/auth_service.rs::get_refresh, server/src/auth_service.rs::get_logout, server/src/auth_service.rs::get_login_successful_response, server/src/auth_service.rs::create_jwt | `[{"at": "server/src/auth_service.rs:631", "has": "/opaque/login/start"}, {"at": "server/src/auth_service.rs:637", "has": "/simple/login"}]` | POST /auth/opaque/login/start, POST /auth/opaque/login/finish, POST /auth/simple/login, GET /auth/refresh, GET /auth/logout |  |  |  |  |  |
| Password registration routes | autenticazione |  | Authentication API |  | The two steps that set a user's password with OPAQUE, allowed to the user, a password manager or an administrator. | server/src/auth_service.rs::opaque_register_start, server/src/auth_service.rs::opaque_register_finish | `[{"at": "server/src/auth_service.rs:641", "has": "web::scope(\"/opaque/register\")"}]` | POST /auth/opaque/register/start, POST /auth/opaque/register/finish |  |  |  |  |  |
| Password reset routes | autenticazione |  | Authentication API |  | Step 1 makes a reset token and mails its link; step 2 trades the token for a short-lived session that may only set the password. Offered only when password reset is enabled. | server/src/auth_service.rs::get_password_reset_step1, server/src/auth_service.rs::get_password_reset_step2 | `[{"at": "server/src/auth_service.rs:654", "has": "/reset/step1/{user_id}"}, {"at": "server/src/auth_service.rs:658", "has": "/reset/step2/{token}"}]` | POST /auth/reset/step1/{user_id}, GET /auth/reset/step2/{token} |  |  |  |  |  |
| Token validation | autenticazione |  | Authentication API |  | The check of a bearer token (signature, expiry, logged-out list) and the middleware that turns the token cookie into the Authorization header. | server/src/auth_service.rs::check_if_token_is_valid, server/src/auth_service.rs::CookieToHeaderTranslator | `[{"at": "server/src/auth_service.rs:597", "has": "check_if_token_is_valid"}, {"at": "server/src/tcp_server.rs:147", "has": "CookieToHeaderTranslatorFactory"}]` |  |  |  |  |  |  |
| GraphQL API | servizio o API |  | Server |  | The GraphQL endpoint of the directory under /api, a Juniper schema of queries and mutations behind a bearer token. | server/src/graphql_server.rs, crates/graphql-server, schema.graphql | `[{"at": "server/src/graphql_server.rs:162", "has": "web::resource(\"/graphql\")"}, {"at": "server/src/tcp_server.rs:146", "has": "web::scope(\"/api\")"}]` | POST /api/graphql, GET /api/graphql |  |  |  |  |  |
| Queries | servizio o API |  | GraphQL API |  | The read side of the schema: apiVersion, user, users, groups, group and schema. | crates/graphql-server/src/query | `[{"at": "crates/graphql-server/src/query/mod.rs:73", "has": "async fn users("}, {"at": "schema.graphql:186", "has": "type Query"}]` |  |  |  |  |  |  |
| Mutations | servizio o API |  | GraphQL API |  | The write side of the schema: users, groups, memberships, custom attributes and object classes. | crates/graphql-server/src/mutation | `[{"at": "crates/graphql-server/src/mutation/mod.rs:50", "has": "async fn create_user("}, {"at": "schema.graphql:161", "has": "type Mutation"}]` |  |  |  |  |  |  |
| GraphQL Playground | schermata |  | GraphQL API | Browser | The GraphQL Playground page the server offers to try queries. | server/src/graphql_server.rs::playground_route | `[{"at": "server/src/graphql_server.rs:166", "has": "/graphql/playground"}]` | GET /api/graphql/playground |  |  |  |  |  |
| GraphiQL | schermata |  | GraphQL API | Browser | The GraphiQL page the server offers to try queries. | server/src/graphql_server.rs::graphiql_route | `[{"at": "server/src/graphql_server.rs:167", "has": "/graphql/graphiql"}]` | GET /api/graphql/graphiql |  |  |  |  |  |
| Front-end file routes | servizio o API |  | Server |  | The routes that hand the web interface to the browser: the WebAssembly package, the static files, and index.html for every other GET. | server/src/tcp_server.rs::index, server/src/tcp_server.rs::main_js_handler, server/src/tcp_server.rs::wasm_handler, server/src/tcp_server.rs::wasm_handler_compressed | `[{"at": "server/src/tcp_server.rs:168", "has": "default_service"}, {"at": "server/src/tcp_server.rs:159", "has": "Files::new(\"/pkg\""}]` | GET /pkg/lldap_app_bg.wasm.gz, GET /pkg/lldap_app_bg.wasm, GET /static/main.js, GET /pkg/*, GET /static/*, GET /static/fonts/*, GET /* |  |  |  |  |  |
| Health and settings routes | servizio o API |  | Server |  | GET /health answers that the HTTP server is up; GET /settings tells the web interface whether password reset is enabled. | server/src/tcp_server.rs::get_settings, server/src/tcp_server.rs::http_config, crates/frontend-options | `[{"at": "server/src/tcp_server.rs:136", "has": "\"/health\""}, {"at": "server/src/tcp_server.rs:139", "has": "\"/settings\""}]` | GET /health, GET /settings |  |  |  |  |  |
| Access control | funzionalità |  | Server |  | The permission levels (administrator, password manager, strict read-only, regular user) worked out from a user's groups, and the restricted handlers each level may use. | crates/access-control, crates/auth/src/access_control.rs | `[{"at": "crates/access-control/src/lib.rs:158", "has": "AccessControlledBackendHandler"}, {"at": "crates/auth/src/access_control.rs:5", "has": "pub enum Permission"}]` |  |  |  |  |  |  |
| OPAQUE password authentication | autenticazione |  | Server |  | The password check and the password registration with the OPAQUE protocol: the server keeps a password file per user, never the password. | crates/auth/src/opaque.rs, crates/opaque-handler, crates/sql-backend-handler/src/sql_opaque_handler.rs | `[{"at": "crates/sql-backend-handler/src/sql_opaque_handler.rs:98", "has": "impl OpaqueHandler for SqlOpaqueHandler"}, {"at": "crates/sql-backend-handler/src/sql_opaque_handler.rs:68", "has": "async fn bind"}]` |  |  |  |  |  |  |
| SQL backend | funzionalità |  | Server |  | The handler every entry point shares: it turns requests on users, groups, schemas and tokens into SeaORM queries on the database. | crates/sql-backend-handler, crates/domain-handlers, server/src/sql_tcp_backend_handler.rs, server/src/tcp_backend_handler.rs | `[{"at": "crates/sql-backend-handler/src/sql_backend_handler.rs:26", "has": "impl BackendHandler for SqlBackendHandler"}, {"at": "server/src/sql_tcp_backend_handler.rs:28", "has": "impl TcpBackendHandler for SqlBackendHandler"}]` |  |  |  |  |  |  |
| Token cleanup | lavoro a orario |  | Server |  | An hourly job inside the server that deletes expired refresh tokens, login tokens and password reset tokens. | server/src/db_cleaner.rs | `[{"at": "server/src/main.rs:218", "has": "Scheduler::new(\"0 0 * * * * *\""}, {"at": "server/src/db_cleaner.rs:50", "has": "cleanup_db"}]` |  |  |  |  |  |  |
| Mail sender | funzionalità |  | Server |  | The composition and sending of the password reset e-mail and of the test e-mail through the configured SMTP server. | server/src/mail.rs | `[{"at": "server/src/mail.rs:62", "has": "mailer.port(options.port).build().send(email)"}]` |  |  |  |  |  |  |
| Configuration | funzionalità |  | Server |  | The settings of the server, merged from the defaults, the TOML file, the LLDAP_ environment variables and the command-line options; it also loads or creates the server key. | server/src/configuration.rs | `[{"at": "server/src/configuration.rs:645", "has": "Env::prefixed(\"LLDAP_\")"}, {"at": "server/src/configuration.rs:634", "has": "pub fn init"}]` |  |  |  |  |  |  |
| Command line | funzionalità |  | Server |  | The subcommands of the binary: run, healthcheck, send_test_email, create_schema and export_graphql_schema. run prepares the database, the three built-in groups and the administrator, then starts both listeners and the cleanup job. | server/src/main.rs, server/src/cli.rs | `[{"at": "server/src/cli.rs:92", "has": "#[clap(name = \"run\")]"}, {"at": "server/src/main.rs:304", "has": "match cli_opts.command"}]` |  |  |  |  |  |  |
| Health check | funzionalità |  | Server |  | The healthcheck subcommand: it asks the running server for its root DSE over LDAP and LDAPS and for /health over HTTP. | server/src/healthcheck.rs | `[{"at": "server/src/main.rs:261", "has": "healthcheck::check_ldap"}, {"at": "server/src/healthcheck.rs:190", "has": "/health"}]` |  |  |  |  |  |  |
| Configuration file | filesystem |  | Server |  | The TOML file of settings the server reads at start (lldap_config.toml, or the path of --config-file); in the image it is copied from the template into /data. | store:filesystem/lldap_config.toml, lldap_config.docker_template.toml | `[{"at": "server/src/cli.rs:111", "has": "lldap_config.toml"}, {"at": "server/src/configuration.rs:650", "has": "Toml::file"}]` |  |  |  |  |  |  |
| Server key file | filesystem |  | Server |  | The file of the server's private OPAQUE key (server_key by default): read at start, created read-only when missing, unused when a key seed is set. | store:filesystem/server_key, server/src/configuration.rs::get_server_setup | `[{"at": "server/src/configuration.rs:138", "has": "server_key"}, {"at": "server/src/configuration.rs:402", "has": "write_to_readonly_file"}]` |  |  |  |  |  |  |
| LDAPS certificate and key | filesystem |  | Server |  | The PEM certificate and private key files the LDAPS listener and the health check read when LDAPS is enabled. | store:filesystem/cert.pem and key.pem, server/src/tls.rs::load_certificates, server/src/tls.rs::load_private_key | `[{"at": "server/src/ldap_server.rs:106", "has": "tls::load_certificates"}, {"at": "server/src/configuration.rs:74", "has": "cert.pem"}]` |  |  |  |  |  |  |
| Front-end assets folder | filesystem |  | Server |  | The folder (./app by default) the server reads index.html, the static files and the compiled WebAssembly package from at every request. | store:filesystem/assets_path, app/index.html, app/index_local.html, app/static | `[{"at": "server/src/tcp_server.rs:25", "has": "assets_path.join(\"index.html\")"}, {"at": "server/src/configuration.rs:144", "has": "./app"}]` |  |  |  |  |  |  |
| Login | schermata |  | Web interface | Browser | The login form at /login, with the link to the password reset when it is enabled. | app/src/components/login.rs | `[{"at": "app/src/components/router.rs:5", "has": "/login"}, {"at": "app/src/components/app.rs:204", "has": "<LoginForm"}]` |  |  |  |  |  |  |
| Password reset request | schermata |  | Web interface | Browser | The form at /reset-password/step1 where a user gives a user name or an e-mail address to receive a reset link. | app/src/components/reset_password_step1.rs | `[{"at": "app/src/components/router.rs:7", "has": "/reset-password/step1"}, {"at": "app/src/components/reset_password_step1.rs:122", "has": "Reset password"}]` |  |  |  |  |  |  |
| Reset your password | schermata |  | Web interface | Browser | The page at /reset-password/step2/:token that validates the e-mailed token and takes the new password. | app/src/components/reset_password_step2.rs | `[{"at": "app/src/components/router.rs:9", "has": "/reset-password/step2/:token"}, {"at": "app/src/components/reset_password_step2.rs:172", "has": "Reset your password"}]` |  |  |  |  |  |  |
| Users | schermata |  | Web interface | Browser | The table of users at /users and at /, with the delete button of each row and the link to create a user. | app/src/components/user_table.rs, app/src/components/delete_user.rs | `[{"at": "app/src/components/router.rs:13", "has": "/users"}, {"at": "app/src/components/banner.rs:34", "has": "Users"}]` |  |  |  |  |  |  |
| Create a user | schermata |  | Web interface | Browser | The form at /users/create: user name, the attributes of the schema and an optional password. | app/src/components/create_user.rs | `[{"at": "app/src/components/router.rs:11", "has": "/users/create"}, {"at": "app/src/components/app.rs:214", "has": "Create a user"}]` |  |  |  |  |  |  |
| User details | schermata |  | Web interface | Browser | The page of one user at /user/:user_id: the attributes form, the group memberships and the link to change the password. | app/src/components/user_details.rs, app/src/components/user_details_form.rs, app/src/components/add_user_to_group.rs, app/src/components/remove_user_from_group.rs | `[{"at": "app/src/components/router.rs:17", "has": "/user/:user_id"}, {"at": "app/src/components/user_details.rs:228", "has": "User details"}]` |  |  |  |  |  |  |
| Change password | schermata |  | Web interface | Browser | The form at /user/:user_id/password: the current password (not asked of an administrator) and the new one. | app/src/components/change_password.rs | `[{"at": "app/src/components/router.rs:15", "has": "/user/:user_id/password"}, {"at": "app/src/components/change_password.rs:217", "has": "Change password"}]` |  |  |  |  |  |  |
| Groups | schermata |  | Web interface | Browser | The table of groups at /groups, with the delete button of each row and the link to create a group. | app/src/components/group_table.rs, app/src/components/delete_group.rs | `[{"at": "app/src/components/router.rs:21", "has": "/groups"}, {"at": "app/src/components/banner.rs:42", "has": "Groups"}]` |  |  |  |  |  |  |
| Create a group | schermata |  | Web interface | Browser | The form at /groups/create: the group name and the attributes of the schema. | app/src/components/create_group.rs | `[{"at": "app/src/components/router.rs:19", "has": "/groups/create"}, {"at": "app/src/components/create_group.rs:181", "has": "Create a group"}]` |  |  |  |  |  |  |
| Group details | schermata |  | Web interface | Browser | The page of one group at /group/:group_id: the attributes form and the members, with the controls to add and remove a member. | app/src/components/group_details.rs, app/src/components/group_details_form.rs, app/src/components/add_group_member.rs | `[{"at": "app/src/components/router.rs:23", "has": "/group/:group_id"}, {"at": "app/src/components/group_details.rs:132", "has": "Members"}]` |  |  |  |  |  |  |
| User schema | schermata |  | Web interface | Browser | The list of user attributes at /user-attributes, hardcoded and user-defined, with the delete button of the user-defined ones. | app/src/components/user_schema_table.rs, app/src/components/delete_user_attribute.rs | `[{"at": "app/src/components/router.rs:25", "has": "/user-attributes"}, {"at": "app/src/components/banner.rs:50", "has": "User schema"}]` |  |  |  |  |  |  |
| Create a user attribute | schermata |  | Web interface | Browser | The form at /user-attributes/create: name, type, list, visible and editable. | app/src/components/create_user_attribute.rs | `[{"at": "app/src/components/router.rs:27", "has": "/user-attributes/create"}, {"at": "app/src/components/create_user_attribute.rs:134", "has": "Create a user attribute"}]` |  |  |  |  |  |  |
| Group schema | schermata |  | Web interface | Browser | The list of group attributes at /group-attributes, with the delete button of the user-defined ones. | app/src/components/group_schema_table.rs, app/src/components/delete_group_attribute.rs | `[{"at": "app/src/components/router.rs:29", "has": "/group-attributes"}, {"at": "app/src/components/banner.rs:58", "has": "Group schema"}]` |  |  |  |  |  |  |
| Create a group attribute | schermata |  | Web interface | Browser | The form at /group-attributes/create: name, type, list and visible. | app/src/components/create_group_attribute.rs | `[{"at": "app/src/components/router.rs:31", "has": "/group-attributes/create"}, {"at": "app/src/components/create_group_attribute.rs:132", "has": "Create a group attribute"}]` |  |  |  |  |  |  |
| Navigation bar | schermata |  | Web interface | Browser | The banner on every page: the links to users, groups and the two schemas for an administrator, the user menu with View details and Logout, and the dark mode switch. | app/src/components/banner.rs, app/src/components/logout.rs, app/src/components/avatar.rs | `[{"at": "app/src/components/app.rs:122", "has": "<Banner"}, {"at": "app/src/components/logout.rs:68", "has": "Logout"}]` |  |  |  |  |  |  |
| Server client | funzionalità |  | Web interface |  | The one place the web interface calls the server from: the authentication routes, the settings and the GraphQL documents of app/queries, typed against schema.graphql at build time. | app/src/infra/api.rs, app/src/infra/common_component.rs, app/src/infra/functional.rs, app/src/infra/graphql.rs, app/queries | `[{"at": "app/src/infra/api.rs:112", "has": "/api/graphql"}, {"at": "app/src/infra/api.rs:12", "has": "pub struct HostService"}]` |  |  |  |  |  |  |
| Session cookies | entità |  | Web interface | Browser | The session in the browser: the token and refresh_token cookies the server sets (HTTP only), and the user_id and is_admin cookies the web interface writes from the token's claims. | store:cookies/token, store:cookies/refresh_token, store:cookies/user_id, store:cookies/is_admin, app/src/infra/cookies.rs | `[{"at": "server/src/auth_service.rs:376", "has": "Cookie::build(\"token\""}, {"at": "app/src/infra/api.rs:83", "has": "set_cookie(\"user_id\""}]` |  |  |  |  |  |  |
| User | entità |  | Database | Database | A user of the directory: id, e-mail, display name, uuid, dates and the OPAQUE password file. | crates/domain-model/src/model/users.rs, store:database/users | `[{"at": "crates/domain-model/src/model/users.rs:12", "has": "table_name = \"users\""}]` |  |  |  |  |  |  |
| Group | entità |  | Database | Database | A group of users; lldap_admin, lldap_password_manager and lldap_strict_readonly carry the permissions. | crates/domain-model/src/model/groups.rs, store:database/groups | `[{"at": "crates/domain-model/src/model/groups.rs:9", "has": "table_name = \"groups\""}]` |  |  |  |  |  |  |
| Membership | entità |  | Database | Database | The membership of a user in a group. | crates/domain-model/src/model/memberships.rs, store:database/memberships | `[{"at": "crates/domain-model/src/model/memberships.rs:9", "has": "table_name = \"memberships\""}]` |  |  |  |  |  |  |
| User attribute | entità |  | Database | Database | The value of one attribute of a user (first name, last name, avatar and the custom ones). | crates/domain-model/src/model/user_attributes.rs, store:database/user_attributes | `[{"at": "crates/domain-model/src/model/user_attributes.rs:7", "has": "table_name = \"user_attributes\""}]` |  |  |  |  |  |  |
| Group attribute | entità |  | Database | Database | The value of one custom attribute of a group. | crates/domain-model/src/model/group_attributes.rs, store:database/group_attributes | `[{"at": "crates/domain-model/src/model/group_attributes.rs:7", "has": "table_name = \"group_attributes\""}]` |  |  |  |  |  |  |
| User attribute schema | entità |  | Database | Database | The definition of a user attribute: name, type, list, visible, editable, hardcoded. | crates/domain-model/src/model/user_attribute_schema.rs, store:database/user_attribute_schema | `[{"at": "crates/domain-model/src/model/user_attribute_schema.rs:10", "has": "table_name = \"user_attribute_schema\""}]` |  |  |  |  |  |  |
| Group attribute schema | entità |  | Database | Database | The definition of a group attribute. | crates/domain-model/src/model/group_attribute_schema.rs, store:database/group_attribute_schema | `[{"at": "crates/domain-model/src/model/group_attribute_schema.rs:10", "has": "table_name = \"group_attribute_schema\""}]` |  |  |  |  |  |  |
| Object class | entità |  | Database | Database | An extra LDAP object class the directory reports for every user or for every group. | crates/domain-model/src/model/user_object_classes.rs, crates/domain-model/src/model/group_object_classes.rs, store:database/user_object_classes, store:database/group_object_classes | `[{"at": "crates/domain-model/src/model/user_object_classes.rs:7", "has": "table_name = \"user_object_classes\""}, {"at": "crates/domain-model/src/model/group_object_classes.rs:7", "has": "table_name = \"group_object_classes\""}]` |  |  |  |  |  |  |
| Refresh token | entità |  | Database | Database | The hash of a refresh token of a user, valid thirty days. | crates/domain-model/src/model/jwt_refresh_storage.rs, server/src/jwt_sql_tables.rs::JwtRefreshStorage, store:database/jwt_refresh_storage | `[{"at": "crates/domain-model/src/model/jwt_refresh_storage.rs:9", "has": "table_name = \"jwt_refresh_storage\""}]` |  |  |  |  |  |  |
| Login token | entità |  | Database | Database | The hash of every signed token issued and not yet expired, with the flag that a logout sets to refuse it. | crates/domain-model/src/model/jwt_storage.rs, server/src/jwt_sql_tables.rs::JwtStorage, store:database/jwt_storage | `[{"at": "crates/domain-model/src/model/jwt_storage.rs:9", "has": "table_name = \"jwt_storage\""}]` |  |  |  |  |  |  |
| Password reset token | entità |  | Database | Database | The one-time token mailed to reset a password, valid ten minutes. | crates/domain-model/src/model/password_reset_tokens.rs, server/src/jwt_sql_tables.rs::PasswordResetTokens, store:database/password_reset_tokens | `[{"at": "crates/domain-model/src/model/password_reset_tokens.rs:9", "has": "table_name = \"password_reset_tokens\""}]` |  |  |  |  |  |  |
| Database metadata | entità |  | Database | Database | The single row that holds the version of the schema and the hash and origin of the server's private key. | crates/sql-backend-handler/src/sql_migrations.rs::Metadata, store:database/metadata | `[{"at": "crates/sql-backend-handler/src/sql_migrations.rs:108", "has": "enum Metadata"}, {"at": "crates/sql-backend-handler/src/sql_tables.rs:12", "has": "LAST_SCHEMA_VERSION"}]` |  |  |  |  |  |  |
| Bootstrap files | filesystem |  | Bootstrap script |  | The folders of JSON files the bootstrap script reads: users, groups and the attribute schemas of both. | store:filesystem/bootstrap | `[{"at": "scripts/bootstrap.sh:11", "has": "/bootstrap/user-configs"}, {"at": "scripts/bootstrap.sh:9", "has": "/bootstrap/user-schemas"}]` |  |  |  |  |  |  |
| Administrator | attore | external |  |  | A member of lldap_admin: manages users, groups and schemas from the web interface, the API and LDAP. |  | `[{"at": "server/src/main.rs:162", "has": "lldap_admin"}, {"at": "app/src/components/banner.rs:27", "has": "props.is_admin"}]` |  | server/src/main.rs:173, app/src/components/banner.rs:27 |  |  |  |  |
| Directory user | attore | external |  |  | A person with an account in the directory: logs in to the web interface to see and edit their own details and password. |  | `[{"at": "app/src/components/app.rs:94", "has": "AppRoute::UserDetails"}]` |  | app/src/components/app.rs:94 |  |  |  |  |
| Operator | attore | external |  |  | The person who installs and runs the server: starts it, uses its subcommands, the two tools and the bootstrap script, and packs a release by hand. |  | `[{"at": "server/src/cli.rs:92", "has": "#[clap(name = \"run\")]"}, {"at": "set-password/src/main.rs:9", "has": "Set the password for a user in LLDAP"}]` |  | server/src/cli.rs:86, example_configs/lldap.service:14, scripts/bootstrap.sh:598 |  |  |  |  |
| Browser | dispositivo | external |  |  | The web browser that loads index.html and runs the WebAssembly interface. |  | `[{"at": "app/build.sh:15", "has": "wasm-pack build --target web"}, {"at": "app/index.html:55", "has": "WebAssembly"}]` |  | app/build.sh:15, app/index.html |  |  |  |  |
| LDAP clients | servizio o API | external |  |  | The other applications of a deployment (the example configurations name about ninety) that bind and search over LDAP. |  | `[{"at": "server/src/ldap_server.rs:160", "has": "Starting the LDAP server on port"}]` |  | server/src/ldap_server.rs:162, example_configs | piattaforma di integrazione | applications and services that authenticate and look up their users in the directory | LDAP protocol on the server's own port, LDAPS when enabled |  |
| Source LDAP server | servizio o API | external |  |  | The existing LDAP server the migration tool reads users, groups and memberships from. |  | `[{"at": "migration-tool/src/ldap.rs:71", "has": "ldap3::LdapConn::new(&url)"}]` |  | migration-tool/src/ldap.rs:71 | piattaforma di integrazione | source of the users and groups to import | one-off import over LDAP |  |
| SMTP server | servizio o API | external |  |  | The mail server of smtp_options that delivers the password reset e-mail and the test e-mail. |  | `[{"at": "server/src/mail.rs:49", "has": "AsyncSmtpTransport::<Tokio1Executor>::relay"}, {"at": "lldap_config.docker_template.toml:133", "has": "[smtp_options]"}]` |  | server/src/mail.rs:49, lldap_config.docker_template.toml:133 | provider | outgoing e-mail | mail protocol |  |
| jsDelivr | servizio o API | external |  |  | The CDN index.html takes Bootstrap, its dark theme and Bootstrap Icons from; the image downloads the same files at build time and serves them itself. |  | `[{"at": "app/index.html:10", "has": "cdn.jsdelivr.net"}]` |  | app/index.html:10, app/static/libraries.txt | provider | CDN of the Bootstrap styles, scripts and icons of the web interface | link and script tags the browser loads |  |
| cdnjs | servizio o API | external |  |  | The CDN index.html takes the Font Awesome stylesheet from. |  | `[{"at": "app/index.html:30", "has": "cdnjs.cloudflare.com"}]` |  | app/index.html:30 | provider | CDN of the Font Awesome stylesheet | link tag the browser loads |  |
| Google Fonts | servizio o API | external |  |  | The service index.html takes the Bebas Neue font from. |  | `[{"at": "app/index.html:34", "has": "fonts.googleapis.com"}]` |  | app/index.html:34 | provider | web font of the interface | link tag the browser loads |  |
| SQLite | database | external |  |  | The engine of the default database_url: one file (users.db) opened with a single connection. |  | `[{"at": "server/src/configuration.rs:130", "has": "sqlite://users.db"}, {"at": "server/src/main.rs:107", "has": "\"sqlite\""}]` |  | server/src/configuration.rs:130, lldap_config.docker_template.toml:104 | provider | default database engine, a file on disk | embedded library through SeaORM and sqlx | sqlite |
| Postgres | database | external |  |  | A PostgreSQL server chosen with a postgres:// database_url; the pipeline starts the server against one. |  | `[{"at": "lldap_config.docker_template.toml:100", "has": "postgres://"}, {"at": ".github/workflows/docker-build-static.yml:196", "has": "image: postgres:latest"}]` |  | lldap_config.docker_template.toml:100, .github/workflows/docker-build-static.yml:196 | provider | alternative database engine | database connection through SeaORM and sqlx | postgresql |
| Mysql | database | external |  |  | A MySQL or MariaDB server chosen with a mysql:// database_url; the pipeline starts the server against both. |  | `[{"at": "lldap_config.docker_template.toml:101", "has": "mysql://"}, {"at": ".github/workflows/docker-build-static.yml:298", "has": "image: mysql:latest"}]` |  | lldap_config.docker_template.toml:101, .github/workflows/docker-build-static.yml:298 | provider | alternative database engine | database connection through SeaORM and sqlx | mysql |
| Github Actions | servizio o API | external |  |  | The service that runs the two workflows and keeps the artifacts their jobs exchange. |  | `[{"at": ".github/workflows/rust.yml:16", "has": "runs-on: ubuntu-latest"}]` |  | .github/workflows/rust.yml, .github/workflows/docker-build-static.yml | provider | runner of the tests, the builds and the releases | workflow files started by repository events | github.actions |
| Docker Hub | servizio o API | external |  |  | The registry the images lldap/lldap and nitnelave/lldap are pushed to. |  | `[{"at": ".github/workflows/docker-build-static.yml:625", "has": "Docker Hub"}, {"at": ".github/workflows/docker-build-static.yml:598", "has": "lldap/lldap"}]` |  | .github/workflows/docker-build-static.yml:625 | provider | registry of the published images | image push from the workflow | docker-hub |
| GitHub Container Registry | servizio o API | external |  |  | The registry the image ghcr.io/lldap/lldap is pushed to. |  | `[{"at": ".github/workflows/docker-build-static.yml:636", "has": "registry: ghcr.io"}]` |  | .github/workflows/docker-build-static.yml:636 | provider | second registry of the published images | image push from the workflow |  |
| Codecov | servizio o API | external |  |  | The service the coverage of the workspace is uploaded to after the tests. |  | `[{"at": ".github/workflows/rust.yml:111", "has": "codecov/codecov-action"}]` |  | .github/workflows/rust.yml:111, .github/codecov.yml | provider | test coverage reports | report upload from the workflow | codecov |
| Dependabot | servizio o API | external |  |  | The service that proposes new versions of the GitHub Actions every weekday. |  | `[{"at": ".github/dependabot.yml:6", "has": "github-actions"}]` |  | .github/dependabot.yml:6 | provider | updates of the actions the workflows use | configuration file read by the service | dependabot |
| GitHub | servizio o API | external |  |  | The host of the repository: its published releases start the release job, which uploads the archives to them. |  | `[{"at": ".github/workflows/docker-build-static.yml:10", "has": "release:"}, {"at": ".github/workflows/docker-build-static.yml:759", "has": "ncipollo/release-action"}]` |  | .github/workflows/docker-build-static.yml:759 | provider | host of the repository and of the release archives | release upload from the workflow | github |
| CodeRabbit | servizio o API | external |  |  | The service that reviews the pull requests of the repository. |  | `[{"at": ".coderabbit.yml:1", "has": "docs.coderabbit.ai"}, {"at": ".coderabbit.yml:19", "has": "auto_review:"}]` |  | .coderabbit.yml:19 | provider | automated review of the pull requests | configuration file read by the service |  |
| Gravatar | servizio o API | external |  |  | The service the bootstrap script downloads the avatar of a user from, when the user's file asks for it. |  | `[{"at": "scripts/bootstrap.sh:521", "has": "https://gravatar.com/avatar/"}]` |  | scripts/bootstrap.sh:521 | provider | source of avatars by e-mail address | image download | gravatar |
| wsrv.nl | servizio o API | external |  |  | The image proxy the bootstrap script can download an avatar through, so that it comes as JPEG. |  | `[{"at": "scripts/bootstrap.sh:529", "has": "https://wsrv.nl/"}]` |  | scripts/bootstrap.sh:529 | provider | conversion of avatars to JPEG | image download |  |

## 4. Flows

### Login to the web interface

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Directory user, Administrator, Login, Server client, Login routes, OPAQUE password authentication, User, SQL backend, Membership, Refresh token, Login token, Session cookies, Users, User details |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login | the Login button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Session cookies | the session is open |
| valore mostrato | Users | the list of users, for an administrator |
| valore mostrato | User details | the user's own page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Directory user | Login | user name and password | attiva | app/src/components/login.rs:197 | Msg::Submit |
| 2 | Administrator | Login | user name and password | attiva | app/src/components/login.rs:197 | Msg::Submit |
| 3 | Login | Server client | first OPAQUE login message | chiama | app/src/components/login.rs:76 | HostService::login_start(req) |
| 4 | Server client | Login routes | first OPAQUE login message | chiama | app/src/infra/api.rs:124 | /auth/opaque/login/start |
| 5 | Login routes | OPAQUE password authentication | user name and first OPAQUE message | chiama | server/src/auth_service.rs:350 | .login_start(request.into_inner()) |
| 6 | User | OPAQUE password authentication | password file | legge | crates/sql-backend-handler/src/sql_opaque_handler.rs:55 | model::User::find_by_id(user_id) |
| 7 | Login | Server client | final OPAQUE login message | chiama | app/src/components/login.rs:101 | HostService::login_finish(req) |
| 8 | Server client | Login routes | final OPAQUE login message | chiama | app/src/infra/api.rs:133 | /auth/opaque/login/finish |
| 9 | Login routes | OPAQUE password authentication | final OPAQUE login message | chiama | server/src/auth_service.rs:407 | .login_finish(request.into_inner()) |
| 10 | Login routes | SQL backend | user whose groups and refresh token are asked | chiama | server/src/auth_service.rs:367 | create_refresh_token(name) |
| 11 | Membership | SQL backend | groups of the user | legge | crates/sql-backend-handler/src/sql_user_backend_handler.rs:327 | memberships::UserToGroup |
| 12 | SQL backend | Refresh token | hash of the refresh token | scrive | server/src/sql_tcp_backend_handler.rs:62 | new_token.insert(self.pool()) |
| 13 | SQL backend | Login token | hash of the signed token | scrive | server/src/sql_tcp_backend_handler.rs:81 | new_token.insert(self.pool()) |
| 14 | Login routes | Session cookies | token and refresh token | scrive | server/src/auth_service.rs:376 | Cookie::build("token", token.as_str()) |
| 15 | Server client | Session cookies | user id and administrator flag | scrive | app/src/infra/api.rs:83 | set_cookie("user_id" |
| 16 | Login | Users | opening of the list for an administrator | attiva | app/src/components/app.rs:92 | AppRoute::ListUsers |
| 17 | Login | User details | opening of the user's own page | attiva | app/src/components/app.rs:94 | AppRoute::UserDetails |

### Session refresh

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | Login, Server client, Login routes, Session cookies, SQL backend, Refresh token, Membership, Login token |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login | the opening of the login page |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Session cookies | a new token, without asking the password again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Login | Server client | request for a new token, sent when the page opens | chiama | app/src/components/login.rs:139 | HostService::refresh() |
| 2 | Server client | Login routes | request for a new token | chiama | app/src/infra/api.rs:174 | /auth/refresh |
| 3 | Session cookies | Login routes | refresh token | legge | server/src/auth_service.rs:89 | request.cookie("refresh_token") |
| 4 | Login routes | SQL backend | hash of the refresh token and user | chiama | server/src/auth_service.rs:112 | .check_token(refresh_token_hash, &user) |
| 5 | Refresh token | SQL backend | stored hash of the user | legge | server/src/sql_tcp_backend_handler.rs:89 | model::JwtRefreshStorage::find_by_id |
| 6 | Membership | SQL backend | groups of the user | legge | crates/sql-backend-handler/src/sql_user_backend_handler.rs:327 | memberships::UserToGroup |
| 7 | SQL backend | Login token | hash of the new signed token | scrive | server/src/sql_tcp_backend_handler.rs:81 | new_token.insert(self.pool()) |
| 8 | Login routes | Session cookies | new token | scrive | server/src/auth_service.rs:127 | Cookie::build("token", token.as_str()) |
| 9 | Server client | Session cookies | user id and administrator flag | scrive | app/src/infra/api.rs:83 | set_cookie("user_id" |

### Logout

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Directory user, Navigation bar, Server client, Login routes, SQL backend, Refresh token, Login token, Token validation, Session cookies, Login |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Navigation bar | Logout in the user menu |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Session cookies | the session is closed |
| cambio di stato | Token validation | the user's tokens are refused |
| valore mostrato | Login | the login page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Directory user | Navigation bar | click on Logout | attiva | app/src/components/logout.rs:67 | Msg::LogoutRequested |
| 2 | Navigation bar | Server client | logout request | chiama | app/src/components/logout.rs:32 | HostService::logout() |
| 3 | Server client | Login routes | logout request | chiama | app/src/infra/api.rs:185 | /auth/logout |
| 4 | Session cookies | Login routes | refresh token | legge | server/src/auth_service.rs:89 | request.cookie("refresh_token") |
| 5 | Login routes | SQL backend | hash of the refresh token and user | chiama | server/src/auth_service.rs:292 | .delete_refresh_token(refresh_token_hash) |
| 6 | SQL backend | Refresh token | removal of the hash | scrive | server/src/sql_tcp_backend_handler.rs:124 | model::JwtRefreshStorage::delete_by_id |
| 7 | Login token | SQL backend | active token hashes of the user | legge | server/src/sql_tcp_backend_handler.rs:100 | model::JwtStorage::find() |
| 8 | SQL backend | Login token | refused flag on every token of the user | scrive | server/src/sql_tcp_backend_handler.rs:115 | JwtStorageColumn::Blacklisted, Expr::value(true) |
| 9 | Login routes | Token validation | hashes of the refused tokens, kept in memory | scrive | server/src/auth_service.rs:297 | jwt_blacklist.insert(jwt_hash) |
| 10 | Login routes | Session cookies | removal of token and refresh token | scrive | server/src/auth_service.rs:305 | Cookie::build("token", "") |
| 11 | Navigation bar | Session cookies | removal of the user id | scrive | app/src/components/logout.rs:36 | delete_cookie("user_id") |
| 12 | Navigation bar | Login | opening of the login page | attiva | app/src/components/app.rs:103 | history.push(AppRoute::Login) |

### Password reset request

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Directory user, Login, Password reset request, Server client, Password reset routes, SQL backend, User, Password reset token, Mail sender, SMTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Password reset request | the Reset password button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | SMTP server | the reset e-mail is sent |
| cambio di stato | Password reset token | a reset token is stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Directory user | Login | click on Forgot your password? | attiva | app/src/components/login.rs:204 | Forgot your password? |
| 2 | Login | Password reset request | opening of the form | attiva | app/src/components/login.rs:203 | AppRoute::StartResetPassword |
| 3 | Directory user | Password reset request | user name or e-mail address | attiva | app/src/components/reset_password_step1.rs:120 | Msg::Submit |
| 4 | Password reset request | Server client | user name or e-mail address | chiama | app/src/components/reset_password_step1.rs:48 | HostService::reset_password_step1(username) |
| 5 | Server client | Password reset routes | user name or e-mail address | chiama | app/src/infra/api.rs:195 | /auth/reset/step1/ |
| 6 | Password reset routes | SQL backend | user whose reset starts | chiama | server/src/auth_service.rs:184 | .start_password_reset(&user.user_id) |
| 7 | User | SQL backend | user with that name or e-mail | legge | crates/sql-backend-handler/src/sql_user_backend_handler.rs:140 | model::User::find() |
| 8 | SQL backend | Password reset token | new token valid ten minutes | scrive | server/src/sql_tcp_backend_handler.rs:151 | new_token.insert(self.pool()) |
| 9 | Password reset routes | Mail sender | user, address and token | chiama | server/src/auth_service.rs:190 | send_password_reset_email( |
| 10 | Mail sender | SMTP server | e-mail with the reset link | trasferisce | server/src/mail.rs:62 | .send(email) |

### Password reset completion

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Directory user, Reset your password, Server client, Password reset routes, SQL backend, Password reset token, Login token, Session cookies, Password registration routes, Token validation, Membership, OPAQUE password authentication, User, Login |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Reset your password | the e-mailed link opened, then the submit button of the form |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User | the new password is stored |
| valore mostrato | Login | the login page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reset your password | Server client | token of the e-mailed link, checked when the page opens | chiama | app/src/components/reset_password_step2.rs:135 | HostService::reset_password_step2(token) |
| 2 | Server client | Password reset routes | reset token | chiama | app/src/infra/api.rs:209 | /auth/reset/step2/ |
| 3 | Password reset routes | SQL backend | reset token | chiama | server/src/auth_service.rs:238 | .get_user_id_for_password_reset_token(token) |
| 4 | Password reset token | SQL backend | user of a token not expired | legge | server/src/sql_tcp_backend_handler.rs:157 | model::PasswordResetTokens::find_by_id |
| 5 | SQL backend | Password reset token | removal of the used token | scrive | server/src/sql_tcp_backend_handler.rs:167 | model::PasswordResetTokens::delete_by_id |
| 6 | SQL backend | Login token | hash of the new token | scrive | server/src/sql_tcp_backend_handler.rs:81 | new_token.insert(self.pool()) |
| 7 | Password reset routes | Session cookies | token valid five minutes for /auth only | scrive | server/src/auth_service.rs:256 | Cookie::build("token", token.as_str()) |
| 8 | Directory user | Reset your password | new password | attiva | app/src/components/reset_password_step2.rs:192 | Msg::Submit |
| 9 | Reset your password | Server client | first OPAQUE registration message | chiama | app/src/components/reset_password_step2.rs:80 | HostService::register_start(req) |
| 10 | Server client | Password registration routes | first OPAQUE registration message | chiama | app/src/infra/api.rs:154 | /auth/opaque/register/start |
| 11 | Session cookies | Token validation | short-lived token cookie, turned into the Authorization header | legge | server/src/auth_service.rs:577 | req.cookie("token") |
| 12 | Password registration routes | Token validation | bearer token | chiama | server/src/auth_service.rs:470 | check_if_token_is_valid(&data, bearer.token()) |
| 13 | Password registration routes | SQL backend | user whose groups are asked | chiama | server/src/auth_service.rs:485 | .get_user_groups(user_id) |
| 14 | Membership | SQL backend | groups of the user | legge | crates/sql-backend-handler/src/sql_user_backend_handler.rs:327 | memberships::UserToGroup |
| 15 | Password registration routes | OPAQUE password authentication | first OPAQUE registration message | chiama | server/src/auth_service.rs:496 | .registration_start(registration_start_request) |
| 16 | Reset your password | Server client | final OPAQUE registration message | chiama | app/src/components/reset_password_step2.rs:101 | HostService::register_finish(req) |
| 17 | Server client | Password registration routes | final OPAQUE registration message | chiama | app/src/infra/api.rs:165 | /auth/opaque/register/finish |
| 18 | Password registration routes | OPAQUE password authentication | final OPAQUE registration message | chiama | server/src/auth_service.rs:523 | .registration_finish(request.into_inner()) |
| 19 | OPAQUE password authentication | User | new password file | scrive | crates/sql-backend-handler/src/sql_opaque_handler.rs:208 | user_update.update(&self.sql_pool) |
| 20 | Reset your password | Login | opening of the login page | attiva | app/src/components/reset_password_step2.rs:108 | AppRoute::Login |

### Password change

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Directory user, Administrator, User details, Change password, Server client, Login routes, Password registration routes, Session cookies, Token validation, SQL backend, Membership, OPAQUE password authentication, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Change password | the submit button of the form |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User | the new password is stored |
| valore mostrato | User details | the user's page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User details | Change password | opening of the form with Modify password | attiva | app/src/components/user_details.rs:221 | AppRoute::ChangePassword |
| 2 | Directory user | Change password | current and new password | attiva | app/src/components/change_password.rs:258 | Msg::Submit |
| 3 | Administrator | Change password | new password | attiva | app/src/components/change_password.rs:90 | ctx.props().is_admin |
| 4 | Change password | Server client | OPAQUE login message of the current password, not for an administrator | chiama | app/src/components/change_password.rs:108 | HostService::login_start(req) |
| 5 | Server client | Login routes | OPAQUE login message of the current password | chiama | app/src/infra/api.rs:124 | /auth/opaque/login/start |
| 6 | Login routes | OPAQUE password authentication | OPAQUE login message of the current password | chiama | server/src/auth_service.rs:350 | .login_start(request.into_inner()) |
| 7 | User | OPAQUE password authentication | current password file | legge | crates/sql-backend-handler/src/sql_opaque_handler.rs:55 | model::User::find_by_id(user_id) |
| 8 | Change password | Server client | first OPAQUE registration message | chiama | app/src/components/change_password.rs:146 | HostService::register_start(req) |
| 9 | Server client | Password registration routes | first OPAQUE registration message | chiama | app/src/infra/api.rs:154 | /auth/opaque/register/start |
| 10 | Session cookies | Token validation | token cookie, turned into the Authorization header | legge | server/src/auth_service.rs:577 | req.cookie("token") |
| 11 | Password registration routes | Token validation | bearer token | chiama | server/src/auth_service.rs:470 | check_if_token_is_valid(&data, bearer.token()) |
| 12 | Password registration routes | SQL backend | user whose groups are asked | chiama | server/src/auth_service.rs:485 | .get_user_groups(user_id) |
| 13 | Membership | SQL backend | groups of the user | legge | crates/sql-backend-handler/src/sql_user_backend_handler.rs:327 | memberships::UserToGroup |
| 14 | Password registration routes | OPAQUE password authentication | first OPAQUE registration message | chiama | server/src/auth_service.rs:496 | .registration_start(registration_start_request) |
| 15 | Change password | Server client | final OPAQUE registration message | chiama | app/src/components/change_password.rs:169 | HostService::register_finish(req) |
| 16 | Server client | Password registration routes | final OPAQUE registration message | chiama | app/src/infra/api.rs:165 | /auth/opaque/register/finish |
| 17 | Password registration routes | OPAQUE password authentication | final OPAQUE registration message | chiama | server/src/auth_service.rs:523 | .registration_finish(request.into_inner()) |
| 18 | OPAQUE password authentication | User | new password file | scrive | crates/sql-backend-handler/src/sql_opaque_handler.rs:208 | user_update.update(&self.sql_pool) |
| 19 | Change password | User details | return to the user's page | attiva | app/src/components/change_password.rs:179 | AppRoute::UserDetails |

### API request authorization

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | GraphQL API, Token validation, Session cookies, Access control, Queries, Mutations |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | GraphQL API | POST or GET /api/graphql |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Access control | the handler the user's permission allows, or a refusal |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Session cookies | Token validation | token cookie, turned into the Authorization header | legge | server/src/auth_service.rs:577 | req.cookie("token") |
| 2 | GraphQL API | Token validation | bearer token | chiama | server/src/graphql_server.rs:129 | check_if_token_is_valid(&data, bearer.token()) |
| 3 | Token validation | Access control | user and groups of the token | chiama | server/src/auth_service.rs:616 | get_permissions_from_groups( |
| 4 | GraphQL API | Queries | document and permissions | chiama | crates/graphql-server/src/api.rs:67 | Query::<Handler>::new() |
| 5 | GraphQL API | Mutations | document and permissions | chiama | crates/graphql-server/src/api.rs:68 | Mutation::<Handler>::new() |
| 6 | Queries | Access control | permissions, for a handler that may read | chiama | crates/graphql-server/src/query/mod.rs:83 | .get_readonly_handler() |
| 7 | Mutations | Access control | permissions, for a handler that may write | chiama | crates/graphql-server/src/mutation/mod.rs:59 | .get_admin_handler() |

### LDAP authentication

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | LDAP clients, LDAP server, LDAP bind, OPAQUE password authentication, User, Access control, SQL backend, Membership |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | LDAP server | a bind request on the LDAP or LDAPS port |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | LDAP clients | success, or invalid credentials |
| cambio di stato | LDAP bind | the session keeps the user's permissions |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | LDAP clients | LDAP server | bind request with DN and password | chiama | server/src/ldap_server.rs:93 | requests.next().await |
| 2 | LDAP server | LDAP bind | bind request | chiama | crates/ldap/src/handler.rs:300 | LdapOp::BindRequest(request) |
| 3 | LDAP bind | OPAQUE password authentication | user name and password | chiama | crates/ldap/src/password.rs:51 | .bind(BindRequest |
| 4 | User | OPAQUE password authentication | password file | legge | crates/sql-backend-handler/src/sql_opaque_handler.rs:55 | model::User::find_by_id(user_id) |
| 5 | LDAP bind | Access control | user of the session | chiama | crates/ldap/src/handler.rs:174 | .get_permissions_for_user(user_id) |
| 6 | Access control | SQL backend | user whose groups are asked | chiama | crates/access-control/src/lib.rs:236 | self.handler.get_user_groups(&user_id) |
| 7 | Membership | SQL backend | groups of the user | legge | crates/sql-backend-handler/src/sql_user_backend_handler.rs:327 | memberships::UserToGroup |
| 8 | LDAP server | LDAP clients | bind response | trasferisce | server/src/ldap_server.rs:53 | resp.send(LdapMsg |

### LDAP password change

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | LDAP clients, LDAP server, LDAP password change, Access control, SQL backend, Membership, OPAQUE password authentication, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | LDAP server | a modify request or the password-modify extended request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User | the new password is stored |
| valore restituito | LDAP clients | the result of the change |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | LDAP clients | LDAP server | modify of userPassword, or password-modify extended request | chiama | server/src/ldap_server.rs:93 | requests.next().await |
| 2 | LDAP server | LDAP password change | modify or extended request | chiama | crates/ldap/src/handler.rs:317 | LdapOp::ModifyRequest(request) |
| 3 | LDAP password change | Access control | permissions of the bound user | chiama | crates/ldap/src/handler.rs:248 | .get_readable_handler(credentials, &user_id) |
| 4 | LDAP password change | SQL backend | target user whose groups are checked | chiama | crates/ldap/src/modify.rs:93 | .get_user_groups(&uid) |
| 5 | Membership | SQL backend | groups of the target user | legge | crates/sql-backend-handler/src/sql_user_backend_handler.rs:327 | memberships::UserToGroup |
| 6 | LDAP password change | OPAQUE password authentication | OPAQUE registration made by the server from the new password | chiama | crates/ldap/src/password.rs:88 | registration_finish(req) |
| 7 | OPAQUE password authentication | User | new password file | scrive | crates/sql-backend-handler/src/sql_opaque_handler.rs:208 | user_update.update(&self.sql_pool) |
| 8 | LDAP server | LDAP clients | modify or extended response | trasferisce | server/src/ldap_server.rs:53 | resp.send(LdapMsg |

### Password setting from the command line

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Operator, Password tool, Login routes, OPAQUE password authentication, Password registration routes, Token validation, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Password tool | lldap_set_password |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User | the new password is stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Password tool | server address, administrator credentials or token, user and new password | attiva | set-password/src/main.rs:104 | CliOpts::parse() |
| 2 | Password tool | Login routes | administrator name and password, when no token is given | chiama | set-password/src/main.rs:50 | auth/simple/login |
| 3 | Login routes | OPAQUE password authentication | user name and password | chiama | server/src/auth_service.rs:440 | .bind(bind_request) |
| 4 | User | OPAQUE password authentication | administrator password file | legge | crates/sql-backend-handler/src/sql_opaque_handler.rs:55 | model::User::find_by_id(user_id) |
| 5 | Password tool | Password registration routes | first OPAQUE registration message with the token | chiama | set-password/src/main.rs:82 | auth/opaque/register/start |
| 6 | Password registration routes | Token validation | bearer token | chiama | server/src/auth_service.rs:470 | check_if_token_is_valid(&data, bearer.token()) |
| 7 | Password registration routes | OPAQUE password authentication | first OPAQUE registration message | chiama | server/src/auth_service.rs:496 | .registration_start(registration_start_request) |
| 8 | Password tool | Password registration routes | final OPAQUE registration message | chiama | set-password/src/main.rs:96 | auth/opaque/register/finish |
| 9 | Password registration routes | OPAQUE password authentication | final OPAQUE registration message | chiama | server/src/auth_service.rs:523 | .registration_finish(request.into_inner()) |
| 10 | OPAQUE password authentication | User | new password file | scrive | crates/sql-backend-handler/src/sql_opaque_handler.rs:208 | user_update.update(&self.sql_pool) |

### User list

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Administrator, Navigation bar, Users, Server client, GraphQL API, Queries, SQL backend, User, User attribute |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Navigation bar | Users in the navigation bar |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Users | the table of users |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Navigation bar | click on Users | attiva | app/src/components/banner.rs:34 | Users |
| 2 | Navigation bar | Users | opening of the list | attiva | app/src/components/banner.rs:32 | AppRoute::ListUsers |
| 3 | Users | Server client | query of the users | chiama | app/src/components/user_table.rs:59 | call_graphql::<ListUsersQuery, _> |
| 4 | Server client | GraphQL API | query of the users | chiama | app/src/infra/api.rs:112 | /api/graphql |
| 5 | GraphQL API | Queries | query of the users | chiama | crates/graphql-server/src/api.rs:67 | Query::<Handler>::new() |
| 6 | Queries | SQL backend | filter of the users | chiama | crates/graphql-server/src/query/mod.rs:90 | .list_users( |
| 7 | User | SQL backend | users | legge | crates/sql-backend-handler/src/sql_user_backend_handler.rs:140 | model::User::find() |
| 8 | User attribute | SQL backend | attribute values of the users | legge | crates/sql-backend-handler/src/sql_user_backend_handler.rs:157 | model::UserAttributes::find() |
| 9 | Server client | Users | users | trasferisce | app/src/components/user_table.rs:39 | Msg::ListUsersResponse(users) |

### User creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Administrator, Users, Create a user, Server client, GraphQL API, Queries, User attribute schema, Mutations, SQL backend, User, User attribute, Password registration routes, OPAQUE password authentication |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Create a user | the submit button of the form |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User | the user is stored, with a password when one is given |
| valore mostrato | Users | the list of users |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Users | Create a user | opening of the form | attiva | app/src/components/app.rs:212 | AppRoute::CreateUser |
| 2 | Create a user | Server client | query of the user attributes to ask | chiama | app/src/components/create_user.rs:241 | call_graphql::<GetUserAttributesSchema, _> |
| 3 | GraphQL API | Queries | query of the schema | chiama | crates/graphql-server/src/api.rs:67 | Query::<Handler>::new() |
| 4 | Queries | SQL backend | request of the schema | chiama | crates/graphql-server/src/query/mod.rs:159 | .get_schema() |
| 5 | User attribute schema | SQL backend | definitions of the attributes | legge | crates/sql-backend-handler/src/sql_schema_backend_handler.rs:177 | model::UserAttributeSchema::find() |
| 6 | Administrator | Create a user | user name, attributes and optional password | attiva | app/src/components/create_user.rs:290 | Msg::SubmitForm |
| 7 | Create a user | Server client | new user | chiama | app/src/components/create_user.rs:153 | call_graphql::<CreateUser, _> |
| 8 | Server client | GraphQL API | createUser mutation | chiama | app/src/infra/api.rs:112 | /api/graphql |
| 9 | GraphQL API | Mutations | createUser mutation | chiama | crates/graphql-server/src/api.rs:68 | Mutation::<Handler>::new() |
| 10 | Mutations | SQL backend | new user | chiama | crates/graphql-server/src/mutation/mod.rs:75 | .create_user(CreateUserRequest |
| 11 | SQL backend | User | new user | scrive | crates/sql-backend-handler/src/sql_user_backend_handler.rs:375 | new_user.insert(transaction) |
| 12 | SQL backend | User attribute | attribute values | scrive | crates/sql-backend-handler/src/sql_user_backend_handler.rs:377 | model::UserAttributes::insert_many |
| 13 | Create a user | Server client | OPAQUE registration messages, when a password is given | chiama | app/src/components/create_user.rs:187 | HostService::register_start(req) |
| 14 | Server client | Password registration routes | OPAQUE registration messages | chiama | app/src/infra/api.rs:154 | /auth/opaque/register/start |
| 15 | Password registration routes | OPAQUE password authentication | OPAQUE registration messages | chiama | server/src/auth_service.rs:523 | .registration_finish(request.into_inner()) |
| 16 | OPAQUE password authentication | User | password file | scrive | crates/sql-backend-handler/src/sql_opaque_handler.rs:208 | user_update.update(&self.sql_pool) |
| 17 | Create a user | Users | return to the list | attiva | app/src/components/create_user.rs:219 | AppRoute::ListUsers |

### User details display

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Directory user, Administrator, Users, Navigation bar, User details, Server client, GraphQL API, Queries, SQL backend, User, User attribute, Membership, User attribute schema |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Navigation bar | View details in the user menu |
| controllo dell'interfaccia | Users | the link of a user in the list |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | User details | the user's attributes and groups |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Directory user | Navigation bar | click on View details | attiva | app/src/components/banner.rs:101 | View details |
| 2 | Navigation bar | User details | opening of the user's own page | attiva | app/src/components/banner.rs:100 | AppRoute::UserDetails |
| 3 | Administrator | Users | click on a user id | attiva | app/src/components/user_table.rs:129 | AppRoute::UserDetails |
| 4 | Users | User details | opening of the user's page | attiva | app/src/components/user_table.rs:129 | AppRoute::UserDetails |
| 5 | User details | Server client | query of the user | chiama | app/src/components/user_details.rs:103 | call_graphql::<GetUserDetails, _> |
| 6 | Server client | GraphQL API | query of the user | chiama | app/src/infra/api.rs:112 | /api/graphql |
| 7 | GraphQL API | Queries | query of the user | chiama | crates/graphql-server/src/api.rs:67 | Query::<Handler>::new() |
| 8 | Queries | SQL backend | user id | chiama | crates/graphql-server/src/query/mod.rs:69 | handler.get_user_details(&user_id) |
| 9 | User | SQL backend | user | legge | crates/sql-backend-handler/src/sql_user_backend_handler.rs:296 | model::User::find_by_id |
| 10 | User attribute | SQL backend | attribute values | legge | crates/sql-backend-handler/src/sql_user_backend_handler.rs:301 | model::UserAttributes::find() |
| 11 | Membership | SQL backend | groups of the user | legge | crates/sql-backend-handler/src/sql_user_backend_handler.rs:327 | memberships::UserToGroup |
| 12 | User attribute schema | SQL backend | definitions of the attributes | legge | crates/sql-backend-handler/src/sql_schema_backend_handler.rs:177 | model::UserAttributeSchema::find() |
| 13 | Server client | User details | user, groups and schema | trasferisce | app/src/components/user_details.rs:76 | Msg::UserDetailsResponse(response) |

### User update

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Directory user, Administrator, User details, Server client, GraphQL API, Mutations, Access control, SQL backend, User, User attribute |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User details | Save changes |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User | the user is changed |
| cambio di stato | User attribute | the attribute values are changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Directory user | User details | new values of the editable attributes | attiva | app/src/components/user_details_form.rs:140 | Msg::SubmitClicked |
| 2 | Administrator | User details | new values of the attributes | attiva | app/src/components/user_details_form.rs:140 | Msg::SubmitClicked |
| 3 | User details | Server client | changed attributes | chiama | app/src/components/user_details_form.rs:278 | call_graphql::<UpdateUser, _> |
| 4 | Server client | GraphQL API | updateUser mutation | chiama | app/src/infra/api.rs:112 | /api/graphql |
| 5 | GraphQL API | Mutations | updateUser mutation | chiama | crates/graphql-server/src/api.rs:68 | Mutation::<Handler>::new() |
| 6 | Mutations | Access control | permissions and user to change | chiama | crates/graphql-server/src/mutation/mod.rs:130 | .get_writeable_handler(&user_id) |
| 7 | Mutations | SQL backend | changed attributes | chiama | crates/graphql-server/src/mutation/mod.rs:163 | .update_user(UpdateUserRequest |
| 8 | SQL backend | User | e-mail, display name and date of the change | scrive | crates/sql-backend-handler/src/sql_user_backend_handler.rs:266 | update_user.update(transaction) |
| 9 | SQL backend | User attribute | new and removed values | scrive | crates/sql-backend-handler/src/sql_user_backend_handler.rs:275 | model::UserAttributes::insert_many |

### User deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Administrator, Users, Server client, GraphQL API, Mutations, SQL backend, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Users | Yes, I'm sure in the Delete user? dialog |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User | the user is removed, and by cascade its attributes, memberships and tokens |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Users | confirmation of the deletion | attiva | app/src/components/delete_user.rs:162 | Msg::ConfirmDeleteUser |
| 2 | Users | Server client | user id | chiama | app/src/components/delete_user.rs:50 | call_graphql::<DeleteUserQuery, _> |
| 3 | Server client | GraphQL API | deleteUser mutation | chiama | app/src/infra/api.rs:112 | /api/graphql |
| 4 | GraphQL API | Mutations | deleteUser mutation | chiama | crates/graphql-server/src/api.rs:68 | Mutation::<Handler>::new() |
| 5 | Mutations | SQL backend | user id | chiama | crates/graphql-server/src/mutation/mod.rs:289 | handler.delete_user(&user_id) |
| 6 | SQL backend | User | removal of the user | scrive | crates/sql-backend-handler/src/sql_user_backend_handler.rs:402 | model::User::delete_by_id |

### Group list

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Administrator, Navigation bar, Groups, Server client, GraphQL API, Queries, SQL backend, Group |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Navigation bar | Groups in the navigation bar |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Groups | the table of groups |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Navigation bar | click on Groups | attiva | app/src/components/banner.rs:42 | Groups |
| 2 | Navigation bar | Groups | opening of the list | attiva | app/src/components/banner.rs:40 | AppRoute::ListGroups |
| 3 | Groups | Server client | query of the groups | chiama | app/src/components/group_table.rs:66 | call_graphql::<GetGroupList, _> |
| 4 | Server client | GraphQL API | query of the groups | chiama | app/src/infra/api.rs:112 | /api/graphql |
| 5 | GraphQL API | Queries | query of the groups | chiama | crates/graphql-server/src/api.rs:67 | Query::<Handler>::new() |
| 6 | Queries | SQL backend | request of all groups | chiama | crates/graphql-server/src/query/mod.rs:113 | handler.list_groups(None) |
| 7 | Group | SQL backend | groups | legge | crates/sql-backend-handler/src/sql_group_backend_handler.rs:108 | model::Group::find() |
| 8 | Server client | Groups | groups | trasferisce | app/src/components/group_table.rs:39 | Msg::ListGroupsResponse(groups) |

### Group creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Administrator, Groups, Create a group, Server client, GraphQL API, Queries, Group attribute schema, Mutations, SQL backend, Group, Group attribute |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Create a group | the submit button of the form |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Group | the group is stored |
| valore mostrato | Groups | the list of groups |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Groups | Create a group | opening of the form | attiva | app/src/components/app.rs:238 | AppRoute::CreateGroup |
| 2 | Create a group | Server client | query of the group attributes to ask | chiama | app/src/components/create_group.rs:161 | call_graphql::<GetGroupAttributesSchema, _> |
| 3 | GraphQL API | Queries | query of the schema | chiama | crates/graphql-server/src/api.rs:67 | Query::<Handler>::new() |
| 4 | Queries | SQL backend | request of the schema | chiama | crates/graphql-server/src/query/mod.rs:159 | .get_schema() |
| 5 | Group attribute schema | SQL backend | definitions of the attributes | legge | crates/sql-backend-handler/src/sql_schema_backend_handler.rs:189 | model::GroupAttributeSchema::find() |
| 6 | Administrator | Create a group | group name and attributes | attiva | app/src/components/create_group.rs:199 | Msg::SubmitForm |
| 7 | Create a group | Server client | new group | chiama | app/src/components/create_group.rs:119 | call_graphql::<CreateGroup, _> |
| 8 | Server client | GraphQL API | createGroupWithDetails mutation | chiama | app/src/infra/api.rs:112 | /api/graphql |
| 9 | GraphQL API | Mutations | createGroupWithDetails mutation | chiama | crates/graphql-server/src/api.rs:68 | Mutation::<Handler>::new() |
| 10 | Mutations | SQL backend | new group | chiama | crates/graphql-server/src/mutation/helpers.rs:122 | handler.create_group(request) |
| 11 | SQL backend | Group | new group | scrive | crates/sql-backend-handler/src/sql_group_backend_handler.rs:217 | new_group.insert(transaction) |
| 12 | SQL backend | Group attribute | attribute values | scrive | crates/sql-backend-handler/src/sql_group_backend_handler.rs:239 | model::GroupAttributes::insert_many |
| 13 | Create a group | Groups | return to the list | attiva | app/src/components/create_group.rs:132 | AppRoute::ListGroups |

### Group details display

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Administrator, Groups, Group details, Server client, GraphQL API, Queries, SQL backend, Group, Group attribute, User, Group attribute schema |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Groups | the link of a group in the list |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Group details | the group's attributes and members |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Groups | click on a group name | attiva | app/src/components/group_table.rs:120 | AppRoute::GroupDetails |
| 2 | Groups | Group details | opening of the group's page | attiva | app/src/components/group_table.rs:120 | AppRoute::GroupDetails |
| 3 | Group details | Server client | query of the group | chiama | app/src/components/group_details.rs:71 | call_graphql::<GetGroupDetails, _> |
| 4 | Server client | GraphQL API | query of the group | chiama | app/src/infra/api.rs:112 | /api/graphql |
| 5 | GraphQL API | Queries | query of the group | chiama | crates/graphql-server/src/api.rs:67 | Query::<Handler>::new() |
| 6 | Queries | SQL backend | group id, and the request of its members | chiama | crates/graphql-server/src/query/mod.rs:137 | .get_group_details(GroupId(group_id)) |
| 7 | Group | SQL backend | group | legge | crates/sql-backend-handler/src/sql_group_backend_handler.rs:163 | model::Group::find_by_id(group_id) |
| 8 | Group attribute | SQL backend | attribute values | legge | crates/sql-backend-handler/src/sql_group_backend_handler.rs:168 | model::GroupAttributes::find() |
| 9 | User | SQL backend | members of the group | legge | crates/sql-backend-handler/src/sql_user_backend_handler.rs:140 | model::User::find() |
| 10 | Group attribute schema | SQL backend | definitions of the attributes | legge | crates/sql-backend-handler/src/sql_schema_backend_handler.rs:189 | model::GroupAttributeSchema::find() |
| 11 | Server client | Group details | group, members and schema | trasferisce | app/src/components/group_details.rs:187 | Msg::GroupDetailsResponse(response) |

### Group update

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Administrator, Group details, Server client, GraphQL API, Mutations, SQL backend, Group, Group attribute |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Group details | Save changes |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Group | the group is changed |
| cambio di stato | Group attribute | the attribute values are changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Group details | new values of the attributes | attiva | app/src/components/group_details_form.rs:144 | Msg::SubmitClicked |
| 2 | Group details | Server client | changed attributes | chiama | app/src/components/group_details_form.rs:263 | call_graphql::<UpdateGroup, _> |
| 3 | Server client | GraphQL API | updateGroup mutation | chiama | app/src/infra/api.rs:112 | /api/graphql |
| 4 | GraphQL API | Mutations | updateGroup mutation | chiama | crates/graphql-server/src/api.rs:68 | Mutation::<Handler>::new() |
| 5 | Mutations | SQL backend | changed attributes | chiama | crates/graphql-server/src/mutation/mod.rs:210 | .update_group(UpdateGroupRequest |
| 6 | SQL backend | Group | name and date of the change | scrive | crates/sql-backend-handler/src/sql_group_backend_handler.rs:280 | update_group.update(transaction) |
| 7 | SQL backend | Group attribute | new and removed values | scrive | crates/sql-backend-handler/src/sql_group_backend_handler.rs:323 | model::GroupAttributes::insert_many |

### Group deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Administrator, Groups, Server client, GraphQL API, Mutations, SQL backend, Group |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Groups | Yes, I'm sure in the Delete group? dialog |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Group | the group is removed, and by cascade its attributes and memberships |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Groups | confirmation of the deletion | attiva | app/src/components/delete_group.rs:162 | Msg::ConfirmDeleteGroup |
| 2 | Groups | Server client | group id | chiama | app/src/components/delete_group.rs:53 | call_graphql::<DeleteGroupQuery, _> |
| 3 | Server client | GraphQL API | deleteGroup mutation | chiama | app/src/infra/api.rs:112 | /api/graphql |
| 4 | GraphQL API | Mutations | deleteGroup mutation | chiama | crates/graphql-server/src/api.rs:68 | Mutation::<Handler>::new() |
| 5 | Mutations | SQL backend | group id | chiama | crates/graphql-server/src/mutation/mod.rs:306 | .delete_group(GroupId(group_id)) |
| 6 | SQL backend | Group | removal of the group | scrive | crates/sql-backend-handler/src/sql_group_backend_handler.rs:251 | model::Group::delete_by_id(group_id) |

### Membership addition

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Administrator, User details, Group details, Server client, GraphQL API, Mutations, SQL backend, Membership, Group |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User details | Add to group on the user's page |
| controllo dell'interfaccia | Group details | Add to group on the group's page |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Membership | the user is a member of the group |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | User details | group to add the user to | attiva | app/src/components/add_user_to_group.rs:191 | Msg::SubmitAddGroup |
| 2 | Administrator | Group details | user to add to the group | attiva | app/src/components/add_group_member.rs:183 | Msg::SubmitAddMember |
| 3 | User details | Server client | user and group | chiama | app/src/components/add_user_to_group.rs:121 | call_graphql::<AddUserToGroup, _> |
| 4 | Group details | Server client | user and group | chiama | app/src/components/add_group_member.rs:107 | call_graphql::<AddUserToGroup, _> |
| 5 | Server client | GraphQL API | addUserToGroup mutation | chiama | app/src/infra/api.rs:112 | /api/graphql |
| 6 | GraphQL API | Mutations | addUserToGroup mutation | chiama | crates/graphql-server/src/api.rs:68 | Mutation::<Handler>::new() |
| 7 | Mutations | SQL backend | user and group | chiama | crates/graphql-server/src/mutation/mod.rs:243 | .add_user_to_group(&UserId::new(&user_id), GroupId(group_id)) |
| 8 | SQL backend | Membership | new membership | scrive | crates/sql-backend-handler/src/sql_user_backend_handler.rs:423 | new_membership.insert(transaction) |
| 9 | SQL backend | Group | date of the change | scrive | crates/sql-backend-handler/src/sql_user_backend_handler.rs:432 | update_group.update(transaction) |

### Membership removal

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Administrator, User details, Group details, Server client, GraphQL API, Mutations, SQL backend, Membership, Group |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User details | the remove button of a group on the user's page |
| controllo dell'interfaccia | Group details | the remove button of a member on the group's page |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Membership | the user is no longer a member of the group |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | User details | click on the remove button of a group | attiva | app/src/components/user_details.rs:139 | <RemoveUserFromGroupComponent |
| 2 | Administrator | Group details | click on the remove button of a member | attiva | app/src/components/group_details.rs:124 | on_user_removed_from_group |
| 3 | User details | Server client | user and group | chiama | app/src/components/remove_user_from_group.rs:58 | call_graphql::<RemoveUserFromGroup, _> |
| 4 | Group details | Server client | user and group | chiama | app/src/components/remove_user_from_group.rs:58 | call_graphql::<RemoveUserFromGroup, _> |
| 5 | Server client | GraphQL API | removeUserFromGroup mutation | chiama | app/src/infra/api.rs:112 | /api/graphql |
| 6 | GraphQL API | Mutations | removeUserFromGroup mutation | chiama | crates/graphql-server/src/api.rs:68 | Mutation::<Handler>::new() |
| 7 | Mutations | SQL backend | user and group | chiama | crates/graphql-server/src/mutation/mod.rs:270 | .remove_user_from_group(&user_id, GroupId(group_id)) |
| 8 | SQL backend | Membership | removal of the membership | scrive | crates/sql-backend-handler/src/sql_user_backend_handler.rs:447 | model::Membership::delete_by_id |
| 9 | SQL backend | Group | date of the change | scrive | crates/sql-backend-handler/src/sql_user_backend_handler.rs:463 | update_group.update(transaction) |

### LDAP directory search

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | LDAP clients, LDAP server, LDAP search and compare, Access control, SQL backend, User, User attribute, Group, Group attribute, Membership, User attribute schema, Group attribute schema |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | LDAP server | a search request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | LDAP clients | the users and groups found |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | LDAP clients | LDAP server | search request with base, scope, filter and attributes | chiama | server/src/ldap_server.rs:93 | requests.next().await |
| 2 | LDAP server | LDAP search and compare | search request | chiama | crates/ldap/src/handler.rs:301 | LdapOp::SearchRequest(request) |
| 3 | LDAP search and compare | Access control | permissions of the bound user and filters | chiama | crates/ldap/src/handler.rs:163 | .get_user_restricted_lister_handler(user_info) |
| 4 | Access control | SQL backend | filters, limited to the user when it may not read all | chiama | crates/access-control/src/lib.rs:306 | self.handler.list_users(filters, get_groups) |
| 5 | Access control | SQL backend | filters of the groups, limited to the user's own when it may not read all | chiama | crates/access-control/src/lib.rs:325 | self.handler.list_groups(filters) |
| 6 | User | SQL backend | users that match | legge | crates/sql-backend-handler/src/sql_user_backend_handler.rs:140 | model::User::find() |
| 7 | User attribute | SQL backend | attribute values of the users | legge | crates/sql-backend-handler/src/sql_user_backend_handler.rs:157 | model::UserAttributes::find() |
| 8 | Group | SQL backend | groups that match | legge | crates/sql-backend-handler/src/sql_group_backend_handler.rs:108 | model::Group::find() |
| 9 | Membership | SQL backend | members of the groups | legge | crates/sql-backend-handler/src/sql_group_backend_handler.rs:110 | find_with_related(model::Membership) |
| 10 | Group attribute | SQL backend | attribute values of the groups | legge | crates/sql-backend-handler/src/sql_group_backend_handler.rs:126 | model::GroupAttributes::find() |
| 11 | User attribute schema | SQL backend | definitions of the user attributes | legge | crates/sql-backend-handler/src/sql_schema_backend_handler.rs:177 | model::UserAttributeSchema::find() |
| 12 | Group attribute schema | SQL backend | definitions of the group attributes | legge | crates/sql-backend-handler/src/sql_schema_backend_handler.rs:189 | model::GroupAttributeSchema::find() |
| 13 | LDAP server | LDAP clients | entries found and end of the search | trasferisce | server/src/ldap_server.rs:53 | resp.send(LdapMsg |

### LDAP attribute comparison

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | LDAP clients, LDAP server, LDAP search and compare, Access control, SQL backend, User, Group |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | LDAP server | a compare request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | LDAP clients | the result of the comparison |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | LDAP clients | LDAP server | compare request with DN, attribute and value | chiama | server/src/ldap_server.rs:93 | requests.next().await |
| 2 | LDAP server | LDAP search and compare | compare request | chiama | crates/ldap/src/handler.rs:327 | LdapOp::CompareRequest(request) |
| 3 | LDAP search and compare | Access control | permissions of the bound user and a search by DN | chiama | crates/ldap/src/handler.rs:293 | self.do_search(&req) |
| 4 | Access control | SQL backend | filters of the search | chiama | crates/access-control/src/lib.rs:306 | self.handler.list_users(filters, get_groups) |
| 5 | User | SQL backend | user with that DN | legge | crates/sql-backend-handler/src/sql_user_backend_handler.rs:140 | model::User::find() |
| 6 | Group | SQL backend | group with that DN | legge | crates/sql-backend-handler/src/sql_group_backend_handler.rs:108 | model::Group::find() |
| 7 | LDAP server | LDAP clients | true, false or no such object | trasferisce | server/src/ldap_server.rs:53 | resp.send(LdapMsg |

### LDAP schema discovery

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | LDAP clients, LDAP server, LDAP search and compare, Access control, SQL backend, User attribute schema, Group attribute schema, Object class |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | LDAP server | a base search of cn=Subschema |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | LDAP clients | the attribute types and object classes of the directory |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | LDAP clients | LDAP server | search of cn=Subschema | chiama | server/src/ldap_server.rs:93 | requests.next().await |
| 2 | LDAP server | LDAP search and compare | search of the subschema entry | chiama | crates/ldap/src/handler.rs:131 | is_subschema_entry_request(request) |
| 3 | LDAP search and compare | Access control | permissions of the bound user | chiama | crates/ldap/src/handler.rs:137 | get_schema_only_handler(u) |
| 4 | LDAP search and compare | SQL backend | request of the schema | chiama | crates/ldap/src/handler.rs:143 | backend_handler.get_schema() |
| 5 | User attribute schema | SQL backend | definitions of the user attributes | legge | crates/sql-backend-handler/src/sql_schema_backend_handler.rs:177 | model::UserAttributeSchema::find() |
| 6 | Group attribute schema | SQL backend | definitions of the group attributes | legge | crates/sql-backend-handler/src/sql_schema_backend_handler.rs:189 | model::GroupAttributeSchema::find() |
| 7 | Object class | SQL backend | extra object classes | legge | crates/sql-backend-handler/src/sql_schema_backend_handler.rs:201 | model::UserObjectClasses::find() |
| 8 | LDAP server | LDAP clients | subschema entry | trasferisce | server/src/ldap_server.rs:53 | resp.send(LdapMsg |

### LDAP identity question

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | LDAP clients, LDAP server, LDAP password change |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | LDAP server | the Who am I extended request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | LDAP clients | the DN of the bound user, or nothing |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | LDAP clients | LDAP server | Who am I extended request | chiama | server/src/ldap_server.rs:93 | requests.next().await |
| 2 | LDAP server | LDAP password change | extended request, to the dispatcher of the extended operations | chiama | crates/ldap/src/handler.rs:318 | LdapOp::ExtendedRequest(request) |
| 3 | LDAP server | LDAP clients | DN of the bound user | trasferisce | server/src/ldap_server.rs:53 | resp.send(LdapMsg |

### LDAP entry creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | LDAP clients, LDAP server, LDAP add and delete, Access control, SQL backend, User, User attribute, Group |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | LDAP server | an add request of a bound administrator |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User | the user is stored |
| cambio di stato | Group | the group is stored |
| valore restituito | LDAP clients | the result of the creation |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | LDAP clients | LDAP server | add request with DN and attributes | chiama | server/src/ldap_server.rs:93 | requests.next().await |
| 2 | LDAP server | LDAP add and delete | add request | chiama | crates/ldap/src/handler.rs:319 | LdapOp::AddRequest(request) |
| 3 | LDAP add and delete | Access control | permissions of the bound user | chiama | crates/ldap/src/handler.rs:263 | self.backend_handler.get_admin_handler(u) |
| 4 | LDAP add and delete | SQL backend | new user | chiama | crates/ldap/src/create.rs:225 | .create_user(CreateUserRequest |
| 5 | LDAP add and delete | SQL backend | new group | chiama | crates/ldap/src/create.rs:249 | .create_group(CreateGroupRequest |
| 6 | SQL backend | User | new user | scrive | crates/sql-backend-handler/src/sql_user_backend_handler.rs:375 | new_user.insert(transaction) |
| 7 | SQL backend | User attribute | attribute values | scrive | crates/sql-backend-handler/src/sql_user_backend_handler.rs:377 | model::UserAttributes::insert_many |
| 8 | SQL backend | Group | new group | scrive | crates/sql-backend-handler/src/sql_group_backend_handler.rs:217 | new_group.insert(transaction) |
| 9 | LDAP server | LDAP clients | add response | trasferisce | server/src/ldap_server.rs:53 | resp.send(LdapMsg |

### LDAP entry deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | LDAP clients, LDAP server, LDAP add and delete, Access control, SQL backend, User, Group |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | LDAP server | a delete request of a bound administrator |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User | the user is removed |
| cambio di stato | Group | the group is removed |
| valore restituito | LDAP clients | the result of the deletion |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | LDAP clients | LDAP server | delete request with the DN | chiama | server/src/ldap_server.rs:93 | requests.next().await |
| 2 | LDAP server | LDAP add and delete | delete request | chiama | crates/ldap/src/handler.rs:323 | LdapOp::DelRequest(request) |
| 3 | LDAP add and delete | Access control | permissions of the bound user | chiama | crates/ldap/src/handler.rs:276 | self.backend_handler.get_admin_handler(u) |
| 4 | LDAP add and delete | SQL backend | user id | chiama | crates/ldap/src/delete.rs:57 | .delete_user(&user_id) |
| 5 | LDAP add and delete | SQL backend | group id | chiama | crates/ldap/src/delete.rs:90 | .delete_group(group_id) |
| 6 | SQL backend | User | removal of the user | scrive | crates/sql-backend-handler/src/sql_user_backend_handler.rs:402 | model::User::delete_by_id |
| 7 | SQL backend | Group | removal of the group | scrive | crates/sql-backend-handler/src/sql_group_backend_handler.rs:251 | model::Group::delete_by_id(group_id) |
| 8 | LDAP server | LDAP clients | delete response | trasferisce | server/src/ldap_server.rs:53 | resp.send(LdapMsg |

### User schema display

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Navigation bar, User schema, Server client, GraphQL API, Queries, Access control, SQL backend, User attribute schema |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Navigation bar | User schema in the navigation bar |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | User schema | the hardcoded and the user-defined attributes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Navigation bar | click on User schema | attiva | app/src/components/banner.rs:50 | User schema |
| 2 | Navigation bar | User schema | opening of the list | attiva | app/src/components/banner.rs:48 | AppRoute::ListUserSchema |
| 3 | User schema | Server client | query of the user attributes | chiama | app/src/components/user_schema_table.rs:88 | call_graphql::<GetUserAttributesSchema, _> |
| 4 | Server client | GraphQL API | query of the schema | chiama | app/src/infra/api.rs:112 | /api/graphql |
| 5 | GraphQL API | Queries | query of the schema | chiama | crates/graphql-server/src/api.rs:67 | Query::<Handler>::new() |
| 6 | Queries | Access control | permissions of the user | chiama | crates/graphql-server/src/query/mod.rs:157 | .get_user_restricted_lister_handler |
| 7 | Access control | SQL backend | request of the schema | chiama | crates/access-control/src/lib.rs:275 | self.handler.get_schema() |
| 8 | User attribute schema | SQL backend | definitions of the attributes | legge | crates/sql-backend-handler/src/sql_schema_backend_handler.rs:177 | model::UserAttributeSchema::find() |
| 9 | Server client | User schema | definitions of the attributes | trasferisce | app/src/components/user_schema_table.rs:51 | Msg::ListAttributesResponse(schema) |

### Group schema display

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Navigation bar, Group schema, Server client, GraphQL API, Queries, Access control, SQL backend, Group attribute schema |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Navigation bar | Group schema in the navigation bar |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Group schema | the hardcoded and the user-defined attributes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Navigation bar | click on Group schema | attiva | app/src/components/banner.rs:58 | Group schema |
| 2 | Navigation bar | Group schema | opening of the list | attiva | app/src/components/banner.rs:56 | AppRoute::ListGroupSchema |
| 3 | Group schema | Server client | query of the group attributes | chiama | app/src/components/group_schema_table.rs:90 | call_graphql::<GetGroupAttributesSchema, _> |
| 4 | Server client | GraphQL API | query of the schema | chiama | app/src/infra/api.rs:112 | /api/graphql |
| 5 | GraphQL API | Queries | query of the schema | chiama | crates/graphql-server/src/api.rs:67 | Query::<Handler>::new() |
| 6 | Queries | Access control | permissions of the user | chiama | crates/graphql-server/src/query/mod.rs:157 | .get_user_restricted_lister_handler |
| 7 | Access control | SQL backend | request of the schema | chiama | crates/access-control/src/lib.rs:275 | self.handler.get_schema() |
| 8 | Group attribute schema | SQL backend | definitions of the attributes | legge | crates/sql-backend-handler/src/sql_schema_backend_handler.rs:189 | model::GroupAttributeSchema::find() |
| 9 | Server client | Group schema | definitions of the attributes | trasferisce | app/src/components/group_schema_table.rs:52 | Msg::ListAttributesResponse(schema) |

### User attribute definition

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, User schema, Create a user attribute, Server client, GraphQL API, Mutations, SQL backend, User attribute schema |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Create a user attribute | the submit button of the form |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User attribute schema | the attribute is defined |
| valore mostrato | User schema | the list of attributes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User schema | Create a user attribute | opening of the form | attiva | app/src/components/user_schema_table.rs:193 | AppRoute::CreateUserAttribute |
| 2 | Administrator | Create a user attribute | name, type, list, visible and editable | attiva | app/src/components/create_user_attribute.rs:169 | Msg::SubmitForm |
| 3 | Create a user attribute | Server client | new attribute | chiama | app/src/components/create_user_attribute.rs:84 | call_graphql::<CreateUserAttribute, _> |
| 4 | Server client | GraphQL API | addUserAttribute mutation | chiama | app/src/infra/api.rs:112 | /api/graphql |
| 5 | GraphQL API | Mutations | addUserAttribute mutation | chiama | crates/graphql-server/src/api.rs:68 | Mutation::<Handler>::new() |
| 6 | Mutations | SQL backend | new attribute | chiama | crates/graphql-server/src/mutation/mod.rs:347 | .add_user_attribute(CreateAttributeRequest |
| 7 | SQL backend | User attribute schema | new definition | scrive | crates/sql-backend-handler/src/sql_schema_backend_handler.rs:60 | new_attribute.insert(transaction) |
| 8 | Create a user attribute | User schema | return to the list | attiva | app/src/components/create_user_attribute.rs:99 | AppRoute::ListUserSchema |

### Group attribute definition

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Group schema, Create a group attribute, Server client, GraphQL API, Mutations, SQL backend, Group attribute schema |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Create a group attribute | the submit button of the form |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Group attribute schema | the attribute is defined |
| valore mostrato | Group schema | the list of attributes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Group schema | Create a group attribute | opening of the form | attiva | app/src/components/group_schema_table.rs:193 | AppRoute::CreateGroupAttribute |
| 2 | Administrator | Create a group attribute | name, type, list and visible | attiva | app/src/components/create_group_attribute.rs:162 | Msg::SubmitForm |
| 3 | Create a group attribute | Server client | new attribute | chiama | app/src/components/create_group_attribute.rs:79 | call_graphql::<CreateGroupAttribute, _> |
| 4 | Server client | GraphQL API | addGroupAttribute mutation | chiama | app/src/infra/api.rs:112 | /api/graphql |
| 5 | GraphQL API | Mutations | addGroupAttribute mutation | chiama | crates/graphql-server/src/api.rs:68 | Mutation::<Handler>::new() |
| 6 | Mutations | SQL backend | new attribute | chiama | crates/graphql-server/src/mutation/mod.rs:392 | .add_group_attribute(CreateAttributeRequest |
| 7 | SQL backend | Group attribute schema | new definition | scrive | crates/sql-backend-handler/src/sql_schema_backend_handler.rs:97 | new_attribute.insert(transaction) |
| 8 | Create a group attribute | Group schema | return to the list | attiva | app/src/components/create_group_attribute.rs:97 | AppRoute::ListGroupSchema |

### User attribute removal

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, User schema, Server client, GraphQL API, Mutations, SQL backend, User attribute schema |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User schema | Yes, I'm sure in the Delete user attribute? dialog |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User attribute schema | the definition is removed, and by cascade the values of the users |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | User schema | confirmation of the deletion | attiva | app/src/components/delete_user_attribute.rs:161 | Msg::ConfirmDeleteUserAttribute |
| 2 | User schema | Server client | attribute name | chiama | app/src/components/delete_user_attribute.rs:50 | call_graphql::<DeleteUserAttributeQuery, _> |
| 3 | Server client | GraphQL API | deleteUserAttribute mutation | chiama | app/src/infra/api.rs:112 | /api/graphql |
| 4 | GraphQL API | Mutations | deleteUserAttribute mutation | chiama | crates/graphql-server/src/api.rs:68 | Mutation::<Handler>::new() |
| 5 | Mutations | SQL backend | attribute name, when it is not hardcoded | chiama | crates/graphql-server/src/mutation/mod.rs:429 | .delete_user_attribute(&name) |
| 6 | SQL backend | User attribute schema | removal of the definition | scrive | crates/sql-backend-handler/src/sql_schema_backend_handler.rs:106 | model::UserAttributeSchema::delete_by_id |

### Group attribute removal

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Group schema, Server client, GraphQL API, Mutations, SQL backend, Group attribute schema |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Group schema | Yes, I'm sure in the Delete group attribute? dialog |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Group attribute schema | the definition is removed, and by cascade the values of the groups |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Group schema | confirmation of the deletion | attiva | app/src/components/delete_group_attribute.rs:161 | Msg::ConfirmDeleteGroupAttribute |
| 2 | Group schema | Server client | attribute name | chiama | app/src/components/delete_group_attribute.rs:50 | call_graphql::<DeleteGroupAttributeQuery, _> |
| 3 | Server client | GraphQL API | deleteGroupAttribute mutation | chiama | app/src/infra/api.rs:112 | /api/graphql |
| 4 | GraphQL API | Mutations | deleteGroupAttribute mutation | chiama | crates/graphql-server/src/api.rs:68 | Mutation::<Handler>::new() |
| 5 | Mutations | SQL backend | attribute name, when it is not hardcoded | chiama | crates/graphql-server/src/mutation/mod.rs:460 | .delete_group_attribute(&name) |
| 6 | SQL backend | Group attribute schema | removal of the definition | scrive | crates/sql-backend-handler/src/sql_schema_backend_handler.rs:113 | model::GroupAttributeSchema::delete_by_id |

### Object class addition

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | GraphQL API, Mutations, SQL backend, Object class |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | GraphQL API | POST /api/graphql with addUserObjectClass or addGroupObjectClass |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Object class | the object class is reported for every user or group |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GraphQL API | Mutations | addUserObjectClass or addGroupObjectClass mutation | chiama | crates/graphql-server/src/api.rs:68 | Mutation::<Handler>::new() |
| 2 | Mutations | SQL backend | object class of the users | chiama | crates/graphql-server/src/mutation/mod.rs:481 | .add_user_object_class( |
| 3 | Mutations | SQL backend | object class of the groups | chiama | crates/graphql-server/src/mutation/mod.rs:502 | .add_group_object_class( |
| 4 | SQL backend | Object class | new object class | scrive | crates/sql-backend-handler/src/sql_schema_backend_handler.rs:126 | .insert(&self.sql_pool) |

### Object class removal

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | GraphQL API, Mutations, SQL backend, Object class |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | GraphQL API | POST /api/graphql with deleteUserObjectClass or deleteGroupObjectClass |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Object class | the object class is no longer reported |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GraphQL API | Mutations | deleteUserObjectClass or deleteGroupObjectClass mutation | chiama | crates/graphql-server/src/api.rs:68 | Mutation::<Handler>::new() |
| 2 | Mutations | SQL backend | object class of the users | chiama | crates/graphql-server/src/mutation/mod.rs:523 | .delete_user_object_class( |
| 3 | Mutations | SQL backend | object class of the groups | chiama | crates/graphql-server/src/mutation/mod.rs:544 | .delete_group_object_class( |
| 4 | SQL backend | Object class | removal of the object class | scrive | crates/sql-backend-handler/src/sql_schema_backend_handler.rs:144 | model::UserObjectClasses::delete_by_id |

### First administrator creation

| field | value |
| --- | --- |
| area | amministrazione |
| types | operativo |
| nodes | Command line, Configuration, SQL backend, Group, User, Membership, OPAQUE password authentication |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Command line | the start of the server on a database without an administrator |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User | the administrator account exists |
| cambio di stato | Membership | the administrator is in lldap_admin |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Configuration | Command line | administrator name, e-mail and password | legge | server/src/main.rs:52 | .ldap_user_pass |
| 2 | Command line | SQL backend | the built-in groups that are missing | chiama | server/src/main.rs:95 | .create_group(CreateGroupRequest |
| 3 | SQL backend | Group | lldap_admin, lldap_password_manager and lldap_strict_readonly | scrive | crates/sql-backend-handler/src/sql_group_backend_handler.rs:217 | new_group.insert(transaction) |
| 4 | Command line | SQL backend | the administrator, when lldap_admin has no member | chiama | server/src/main.rs:62 | .create_user(CreateUserRequest |
| 5 | SQL backend | User | the administrator | scrive | crates/sql-backend-handler/src/sql_user_backend_handler.rs:375 | new_user.insert(transaction) |
| 6 | Command line | OPAQUE password authentication | administrator's password | chiama | server/src/main.rs:69 | register_password( |
| 7 | OPAQUE password authentication | User | password file | scrive | crates/sql-backend-handler/src/sql_opaque_handler.rs:208 | user_update.update(&self.sql_pool) |
| 8 | Command line | SQL backend | the administrator and lldap_admin | chiama | server/src/main.rs:82 | .add_user_to_group(&config.ldap_user_dn, groups[0].id) |
| 9 | SQL backend | Membership | membership of the administrator | scrive | crates/sql-backend-handler/src/sql_user_backend_handler.rs:423 | new_membership.insert(transaction) |

### Forced reset of the administrator password

| field | value |
| --- | --- |
| area | amministrazione |
| types | operativo |
| nodes | Operator, Command line, Configuration, OPAQUE password authentication, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Command line | the start of the server with force_ldap_user_pass_reset true or always |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User | the administrator's password is the configured one |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Command line | start with force_ldap_user_pass_reset | attiva | server/src/cli.rs:165 | LLDAP_FORCE_LDAP_USER_PASS_RESET |
| 2 | Configuration | Command line | reset option and administrator's password | legge | server/src/main.rs:179 | config.force_ldap_user_pass_reset.is_positive() |
| 3 | Command line | OPAQUE password authentication | administrator's password | chiama | server/src/main.rs:188 | register_password( |
| 4 | OPAQUE password authentication | User | new password file | scrive | crates/sql-backend-handler/src/sql_opaque_handler.rs:208 | user_update.update(&self.sql_pool) |

### Directory bootstrap from files

| field | value |
| --- | --- |
| area | amministrazione |
| types | operativo |
| nodes | Operator, Bootstrap script, Bootstrap files, Login routes, OPAQUE password authentication, GraphQL API, Queries, Mutations, SQL backend, Group attribute schema, User attribute schema, Group, User, Membership, Gravatar, wsrv.nl, Password tool, Password registration routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Bootstrap script | bootstrap.sh |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User | the users of the files exist |
| cambio di stato | Group | the groups of the files exist; with DO_CLEANUP the others are removed |
| cambio di stato | Membership | the memberships of the files exist |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Bootstrap script | server address, administrator credentials and folders | attiva | scripts/bootstrap.sh:771 | main "$@" |
| 2 | Bootstrap files | Bootstrap script | users, groups and schemas to have | legge | scripts/bootstrap.sh:609 | USER_CONFIGS_DIR |
| 3 | Bootstrap script | Login routes | administrator name and password | chiama | scripts/bootstrap.sh:100 | /auth/simple/login |
| 4 | Login routes | OPAQUE password authentication | user name and password | chiama | server/src/auth_service.rs:440 | .bind(bind_request) |
| 5 | Bootstrap script | GraphQL API | queries and mutations with the token | chiama | scripts/bootstrap.sh:111 | $LLDAP_URL/api/graphql |
| 6 | GraphQL API | Queries | queries of users, groups and schemas | chiama | crates/graphql-server/src/api.rs:67 | Query::<Handler>::new() |
| 7 | GraphQL API | Mutations | mutations of attributes, groups, users and memberships | chiama | crates/graphql-server/src/api.rs:68 | Mutation::<Handler>::new() |
| 8 | Queries | SQL backend | filter of the users | chiama | crates/graphql-server/src/query/mod.rs:90 | .list_users( |
| 9 | Mutations | SQL backend | new attributes, groups, users and memberships | chiama | crates/graphql-server/src/mutation/mod.rs:75 | .create_user(CreateUserRequest |
| 10 | SQL backend | Group attribute schema | new definitions | scrive | crates/sql-backend-handler/src/sql_schema_backend_handler.rs:97 | new_attribute.insert(transaction) |
| 11 | SQL backend | User attribute schema | new definitions | scrive | crates/sql-backend-handler/src/sql_schema_backend_handler.rs:60 | new_attribute.insert(transaction) |
| 12 | SQL backend | Group | new groups | scrive | crates/sql-backend-handler/src/sql_group_backend_handler.rs:217 | new_group.insert(transaction) |
| 13 | Gravatar | Bootstrap script | address of the avatar of an e-mail | legge | scripts/bootstrap.sh:521 | https://gravatar.com/avatar/ |
| 14 | wsrv.nl | Bootstrap script | address of an avatar to convert to JPEG | legge | scripts/bootstrap.sh:529 | https://wsrv.nl/ |
| 15 | SQL backend | User | new and changed users | scrive | crates/sql-backend-handler/src/sql_user_backend_handler.rs:375 | new_user.insert(transaction) |
| 16 | Bootstrap script | Password tool | user, token and password | chiama | scripts/bootstrap.sh:717 | $LLDAP_SET_PASSWORD_PATH |
| 17 | Password tool | Password registration routes | OPAQUE registration messages | chiama | set-password/src/main.rs:82 | auth/opaque/register/start |
| 18 | Password registration routes | OPAQUE password authentication | OPAQUE registration messages | chiama | server/src/auth_service.rs:523 | .registration_finish(request.into_inner()) |
| 19 | OPAQUE password authentication | User | password file | scrive | crates/sql-backend-handler/src/sql_opaque_handler.rs:208 | user_update.update(&self.sql_pool) |
| 20 | SQL backend | Membership | memberships | scrive | crates/sql-backend-handler/src/sql_user_backend_handler.rs:423 | new_membership.insert(transaction) |

### Directory import from another LDAP server

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Operator, Migration tool, Source LDAP server, Login routes, OPAQUE password authentication, GraphQL API, Queries, Mutations, SQL backend, User, Group, Membership |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Migration tool | lldap_migration_tool |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User | the users of the other server exist |
| cambio di stato | Group | its groups exist |
| cambio di stato | Membership | its memberships exist |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Migration tool | addresses, credentials and confirmations | attiva | migration-tool/src/main.rs:192 | Are you ready to start? |
| 2 | Migration tool | Source LDAP server | bind DN and password | chiama | migration-tool/src/ldap.rs:133 | .simple_bind(&binddn, &password) |
| 3 | Migration tool | Login routes | OPAQUE login messages of the administrator | chiama | migration-tool/src/lldap.rs:143 | /auth/opaque/login/start |
| 4 | Login routes | OPAQUE password authentication | OPAQUE login messages | chiama | server/src/auth_service.rs:407 | .login_finish(request.into_inner()) |
| 5 | Source LDAP server | Migration tool | users | legge | migration-tool/src/ldap.rs:295 | objectClass=inetOrgPerson |
| 6 | Source LDAP server | Migration tool | groups and their members | legge | migration-tool/src/ldap.rs:407 | objectClass=groupOfNames |
| 7 | Migration tool | GraphQL API | queries and mutations with the token | chiama | migration-tool/src/lldap.rs:47 | .post(&self.url) |
| 8 | GraphQL API | Queries | queries of the existing users and groups | chiama | crates/graphql-server/src/api.rs:67 | Query::<Handler>::new() |
| 9 | GraphQL API | Mutations | createUser, createGroup and addUserToGroup mutations | chiama | crates/graphql-server/src/api.rs:68 | Mutation::<Handler>::new() |
| 10 | Queries | SQL backend | filter of the users | chiama | crates/graphql-server/src/query/mod.rs:90 | .list_users( |
| 11 | Mutations | SQL backend | new users | chiama | crates/graphql-server/src/mutation/mod.rs:75 | .create_user(CreateUserRequest |
| 12 | Mutations | SQL backend | new groups | chiama | crates/graphql-server/src/mutation/helpers.rs:122 | handler.create_group(request) |
| 13 | Mutations | SQL backend | new memberships | chiama | crates/graphql-server/src/mutation/mod.rs:243 | .add_user_to_group( |
| 14 | SQL backend | User | new users, without a password | scrive | crates/sql-backend-handler/src/sql_user_backend_handler.rs:375 | new_user.insert(transaction) |
| 15 | SQL backend | Group | new groups | scrive | crates/sql-backend-handler/src/sql_group_backend_handler.rs:217 | new_group.insert(transaction) |
| 16 | SQL backend | Membership | new memberships | scrive | crates/sql-backend-handler/src/sql_user_backend_handler.rs:423 | new_membership.insert(transaction) |

### Test e-mail

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Operator, Command line, Configuration, Mail sender, SMTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Command line | lldap send_test_email |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | SMTP server | the test e-mail is sent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Command line | address to write to | attiva | server/src/cli.rs:98 | send_test_email |
| 2 | Configuration | Command line | SMTP settings | legge | server/src/main.rs:241 | configuration::init(opts) |
| 3 | Command line | Mail sender | address and SMTP settings | chiama | server/src/main.rs:244 | mail::send_test_email(to, &config.smtp_options) |
| 4 | Mail sender | SMTP server | test e-mail | trasferisce | server/src/mail.rs:62 | .send(email) |

### Server start

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Operator, Command line, Configuration, Configuration file, Server key file, Database, Database metadata, SQL backend, Login token, LDAP server, LDAPS certificate and key, Authentication API, GraphQL API, Front-end file routes, Token cleanup |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Command line | lldap run |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | LDAP server | the LDAP port answers |
| cambio di stato | Authentication API | the HTTP port answers |
| cambio di stato | Database | the schema is the last one |
| cambio di stato | Token cleanup | the hourly job is scheduled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Command line | run subcommand | attiva | server/src/cli.rs:92 | #[clap(name = "run")] |
| 2 | Command line | Configuration | command-line options | chiama | server/src/main.rs:226 | configuration::init(opts) |
| 3 | Configuration file | Configuration | settings | legge | server/src/configuration.rs:650 | Toml::file |
| 4 | Server key file | Configuration | private key | legge | server/src/configuration.rs:393 | read(file_path) |
| 5 | Configuration | Server key file | new private key, when there is none | scrive | server/src/configuration.rs:402 | write_to_readonly_file(path |
| 6 | Command line | Database | connection at database_url | chiama | server/src/main.rs:117 | Database::connect(sql_opt) |
| 7 | Command line | Database | tables created or upgraded to the last schema | scrive | server/src/main.rs:119 | sql_tables::init_table(&sql_pool) |
| 8 | Database metadata | Command line | hash of the private key of the last start | legge | server/src/main.rs:137 | get_private_key_info(&sql_pool) |
| 9 | Command line | Database metadata | hash and origin of the private key | scrive | server/src/main.rs:148 | set_private_key_info(&sql_pool, private_key_info) |
| 10 | Command line | LDAP server | settings and SQL backend | chiama | server/src/main.rs:208 | ldap_server::build_ldap_server( |
| 11 | LDAPS certificate and key | LDAP server | certificate and key, when LDAPS is enabled | legge | server/src/ldap_server.rs:106 | tls::load_certificates |
| 12 | Command line | SQL backend | request of the refused tokens | chiama | server/src/tcp_server.rs:211 | .get_jwt_blacklist() |
| 13 | Login token | SQL backend | hashes of the refused tokens | legge | server/src/sql_tcp_backend_handler.rs:34 | JwtStorageColumn::Blacklisted.eq(true) |
| 14 | Command line | Authentication API | routes under /auth | attiva | server/src/tcp_server.rs:142 | auth_service::configure_server |
| 15 | Command line | GraphQL API | routes under /api | attiva | server/src/tcp_server.rs:148 | graphql_server::configure_endpoint |
| 16 | Command line | Front-end file routes | routes of the web files | attiva | server/src/tcp_server.rs:168 | default_service |
| 17 | Command line | Token cleanup | hourly schedule | attiva | server/src/main.rs:219 | scheduler.start() |

### Container start

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Docker image, Configuration file, Command line |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Docker image | the start of the container |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Command line | lldap run is started as the configured user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Docker image | Configuration file | template copied into /data, when there is no file | scrive | docker-entrypoint.sh:16 | lldap_config.docker_template.toml $CONFIG_FILE |
| 2 | Docker image | Command line | run --config-file /data/lldap_config.toml | attiva | docker-entrypoint.sh:31 | /app/lldap "$@" |

### Database schema creation

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Operator, Command line, Configuration, Database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Command line | lldap create_schema |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Database | the tables exist, and the server is not started |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Command line | create_schema subcommand | attiva | server/src/cli.rs:101 | create_schema |
| 2 | Configuration | Command line | database address | legge | server/src/main.rs:291 | configuration::init(opts) |
| 3 | Command line | Database | tables of the last schema | scrive | server/src/main.rs:293 | setup_sql_tables(&config.database_url) |

### Expired token removal

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Token cleanup, Refresh token, Login token, Password reset token |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Token cleanup | every hour, on the hour (0 0 * * * * *) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Refresh token | no expired refresh token |
| cambio di stato | Login token | no expired login token |
| cambio di stato | Password reset token | no expired reset token |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Token cleanup | Refresh token | removal of the expired ones | scrive | server/src/db_cleaner.rs:51 | model::JwtRefreshStorage::delete_many() |
| 2 | Token cleanup | Login token | removal of the expired ones | scrive | server/src/db_cleaner.rs:58 | model::JwtStorage::delete_many() |
| 3 | Token cleanup | Password reset token | removal of the expired ones | scrive | server/src/db_cleaner.rs:65 | model::PasswordResetTokens::delete_many() |

### Health check of the server

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Docker image, Operator, Health check, Configuration, LDAP server, LDAPS certificate and key, LDAP search and compare, Health and settings routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Health check | lldap healthcheck |
| orario | Docker image | the periodic health check of the container |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Health check | success, or Healthcheck failed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Docker image | Health check | healthcheck subcommand | attiva | Dockerfile:98 | HEALTHCHECK CMD |
| 2 | Operator | Health check | healthcheck subcommand | attiva | server/src/cli.rs:95 | healthcheck |
| 3 | Configuration | Health check | ports and hosts to ask | legge | server/src/main.rs:251 | configuration::init(opts) |
| 4 | Health check | LDAP server | search of the root DSE | chiama | server/src/healthcheck.rs:30 | resp.send(LdapMsg |
| 5 | LDAPS certificate and key | Health check | certificate to expect, when LDAPS is enabled | legge | server/src/healthcheck.rs:83 | tls::load_certificates |
| 6 | LDAP server | LDAP search and compare | search of the root DSE | chiama | crates/ldap/src/handler.rs:125 | is_root_dse_request(request) |
| 7 | LDAP server | Health check | root DSE entry | trasferisce | server/src/ldap_server.rs:53 | resp.send(LdapMsg |
| 8 | Health check | Health and settings routes | GET /health | chiama | server/src/healthcheck.rs:190 | /health |

### Web interface delivery

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Browser, Front-end file routes, Front-end assets folder, jsDelivr, cdnjs, Google Fonts, Web interface |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Front-end file routes | any GET that no other route answers |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Web interface | the interface runs in the browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Front-end file routes | request of any page | chiama | server/src/tcp_server.rs:168 | default_service |
| 2 | Front-end assets folder | Front-end file routes | index.html | legge | server/src/tcp_server.rs:25 | assets_path.join("index.html") |
| 3 | jsDelivr | Browser | Bootstrap styles, scripts and icons | legge | app/index.html:10 | cdn.jsdelivr.net |
| 4 | cdnjs | Browser | Font Awesome stylesheet | legge | app/index.html:30 | cdnjs.cloudflare.com |
| 5 | Google Fonts | Browser | Bebas Neue font | legge | app/index.html:34 | fonts.googleapis.com |
| 6 | Browser | Front-end file routes | request of the compiled package | chiama | app/static/main.js:6 | /pkg/lldap_app_bg.wasm.gz |
| 7 | Front-end assets folder | Front-end file routes | compressed WebAssembly package | legge | server/src/tcp_server.rs:101 | pkg/lldap_app_bg.wasm.gz |
| 8 | Browser | Web interface | start of the application | attiva | app/static/main.js:8 | run_app() |

### Password reset availability

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Web interface, Server client, Health and settings routes, Login |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Web interface | the start of the interface in the browser |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Login | the link to the password reset, when it is enabled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Web interface | Server client | request of the settings, at start | chiama | app/src/components/app.rs:80 | HostService::get_settings() |
| 2 | Server client | Health and settings routes | GET /settings | chiama | app/src/infra/api.rs:143 | /settings |
| 3 | Server client | Web interface | whether password reset is enabled | trasferisce | app/src/components/app.rs:105 | Msg::SettingsReceived(Ok(settings)) |
| 4 | Web interface | Login | whether password reset is enabled | trasferisce | app/src/components/app.rs:204 | password_reset_enabled |

### GraphQL query trial

| field | value |
| --- | --- |
| area | amministrazione |
| types | tecnico |
| nodes | Administrator, GraphQL Playground, GraphiQL, GraphQL API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | GraphQL Playground | GET /api/graphql/playground |
| rotta | GraphiQL | GET /api/graphql/graphiql |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | GraphQL API | the answer to the query |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | GraphQL Playground | query to try | attiva | server/src/graphql_server.rs:166 | /graphql/playground |
| 2 | Administrator | GraphiQL | query to try | attiva | server/src/graphql_server.rs:167 | /graphql/graphiql |
| 3 | GraphQL Playground | GraphQL API | query | chiama | server/src/graphql_server.rs:24 | playground_source("/api/graphql", None) |
| 4 | GraphiQL | GraphQL API | query | chiama | server/src/graphql_server.rs:18 | graphiql_source("/api/graphql", None) |

### Copies of the administrator status

| field | value |
| --- | --- |
| area | accesso e identità |
| types | dati |
| nodes | Membership, Session cookies, Access control |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Membership | the groups of a user |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Access control | the permission of the user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Membership | Session cookies | group names, copied into the claims of the signed token | stessa informazione | server/src/auth_service.rs:62 | groups: groups |
| 2 | Membership | Session cookies | membership of lldap_admin, copied into the is_admin cookie | stessa informazione | app/src/infra/api.rs:82 | lldap_admin |
| 3 | Session cookies | Access control | group names of the token, from which the permission comes until the token expires | stessa informazione | server/src/auth_service.rs:616 | get_permissions_from_groups( |

### Copies of the GraphQL schema

| field | value |
| --- | --- |
| area | esercizio |
| types | dati |
| nodes | Queries, Mutations, GraphQL API, Server client, Migration tool |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Queries | a change of the query types |
| cambio di un dato | Mutations | a change of the mutation types |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Server client | the documents of the interface are checked against the schema |
| cambio di stato | Migration tool | the documents of the tool are checked against the schema |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Queries | GraphQL API | query types, exported to schema.graphql | stessa informazione | export_schema.sh:5 | export_graphql_schema -o schema.graphql |
| 2 | Mutations | GraphQL API | mutation types, exported to schema.graphql | stessa informazione | export_schema.sh:5 | export_graphql_schema -o schema.graphql |
| 3 | GraphQL API | Server client | schema.graphql, read when the interface is compiled | stessa informazione | app/src/components/user_table.rs:14 | ../schema.graphql |
| 4 | GraphQL API | Migration tool | schema.graphql, read when the tool is compiled | stessa informazione | migration-tool/src/lldap.rs:87 | ../schema.graphql |

### Test and coverage run

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Continuous integration, Server, Command line, GraphQL API, Codecov |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Continuous integration | a push to main, or a pull request opened, reopened or synchronized |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | Codecov | the coverage is uploaded |
| valore restituito | Continuous integration | the result of the checks |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Continuous integration | push to main or pull request | attiva | .github/workflows/rust.yml:4 | push: |
| 2 | Continuous integration | Server | build, tests, clippy and format of the workspace | usa | .github/workflows/rust.yml:47 | test --verbose --workspace |
| 3 | Continuous integration | Command line | export_graphql_schema subcommand | chiama | .github/workflows/rust.yml:49 | export_graphql_schema |
| 4 | Command line | GraphQL API | request of the schema, compared with schema.graphql | chiama | server/src/main.rs:306 | lldap_graphql_server::api::export_schema |
| 5 | Continuous integration | Codecov | coverage report | trasferisce | .github/workflows/rust.yml:111 | codecov/codecov-action |

### GraphQL schema export

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Continuous integration, Command line, GraphQL API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Continuous integration | ./export_schema.sh |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | GraphQL API | schema.graphql holds the schema of the code |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Continuous integration | Command line | export_graphql_schema subcommand, from export_schema.sh | chiama | export_schema.sh:5 | export_graphql_schema |
| 2 | Command line | GraphQL API | path of the file | chiama | server/src/main.rs:306 | lldap_graphql_server::api::export_schema |
| 3 | GraphQL API | GraphQL API | schema.graphql | scrive | crates/graphql-server/src/api.rs:86 | file.write_all(output.as_bytes()) |

### Binary and web build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Continuous integration, Web interface, Server, Migration tool, Password tool |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Continuous integration | a push to main, a pull request, a published release or a manual start |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | Github Actions | the artifacts the next jobs use |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Continuous integration | push to main, pull request, published release or manual start | attiva | .github/workflows/docker-build-static.yml:4 | push: |
| 2 | Continuous integration | Web interface | WebAssembly build | usa | .github/workflows/docker-build-static.yml:113 | ./app/build.sh |
| 3 | Continuous integration | Server | static build for three targets | usa | .github/workflows/docker-build-static.yml:158 | -p lldap -p lldap_migration_tool |
| 4 | Continuous integration | Migration tool | static build for three targets | usa | .github/workflows/docker-build-static.yml:158 | -p lldap_migration_tool |
| 5 | Continuous integration | Password tool | static build for three targets | usa | .github/workflows/docker-build-static.yml:158 | -p lldap_set_password |
| 6 | Continuous integration | Github Actions | artifacts of the interface and of the binaries | trasferisce | .github/workflows/docker-build-static.yml:117 | actions/upload-artifact |

### Database start test

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Continuous integration, Command line, Database, Postgres, Mysql, SQLite, Health check |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Continuous integration | the end of the build jobs |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Health check | the server answers on the three engines |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Continuous integration | Command line | run subcommand with each database address | attiva | .github/workflows/docker-build-static.yml:222 | bin/lldap run & |
| 2 | Command line | Database | connection at database_url | chiama | server/src/main.rs:117 | Database::connect(sql_opt) |
| 3 | Database | Postgres | tables and queries, in the first step | usa | .github/workflows/docker-build-static.yml:226 | LLDAP_database_url: postgres |
| 4 | Database | Mysql | tables and queries, on MariaDB, in the second step | usa | .github/workflows/docker-build-static.yml:239 | LLDAP_database_url: mysql |
| 5 | Database | SQLite | tables and queries, in the third step | usa | .github/workflows/docker-build-static.yml:252 | LLDAP_database_url: sqlite |
| 6 | Continuous integration | Health check | healthcheck subcommand | attiva | .github/workflows/docker-build-static.yml:224 | bin/lldap healthcheck |

### Database engine change test

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Continuous integration, Command line, Login routes, GraphQL API, Password tool, SQLite, Postgres, Mysql, LDAP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Continuous integration | the end of the build jobs |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | LDAP server | the dummy user is found on the three engines after the import |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Continuous integration | Command line | run subcommand on SQLite | attiva | .github/workflows/docker-build-static.yml:339 | bin/lldap run & |
| 2 | Continuous integration | Login routes | administrator's login | chiama | .github/workflows/docker-build-static.yml:351 | /auth/simple/login |
| 3 | Continuous integration | GraphQL API | createUser mutation of a dummy user | chiama | .github/workflows/docker-build-static.yml:353 | http://localhost:17170/api/graphql |
| 4 | Continuous integration | Password tool | password of the dummy user | chiama | .github/workflows/docker-build-static.yml:354 | bin/lldap_set_password --base-url |
| 5 | SQLite | Continuous integration | dump of the tables | legge | .github/workflows/docker-build-static.yml:365 | sqlite_dump_commands.sh \| sqlite3 ./users.db |
| 6 | Continuous integration | Command line | create_schema subcommand on each engine | attiva | .github/workflows/docker-build-static.yml:373 | bin/lldap create_schema |
| 7 | Continuous integration | Postgres | converted dump | scrive | .github/workflows/docker-build-static.yml:378 | docker exec postgresql |
| 8 | Continuous integration | Mysql | converted dump, on MariaDB and MySQL | scrive | .github/workflows/docker-build-static.yml:417 | docker exec mysql |
| 9 | Continuous integration | LDAP server | bind and search of the dummy user on each engine | chiama | .github/workflows/docker-build-static.yml:455 | ldapsearch -H ldap://localhost:3891 |

### Image publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Continuous integration, Docker image, Docker Hub, GitHub Container Registry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Continuous integration | the end of the build jobs, outside a pull request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | Docker Hub | the images are published |
| evento emesso | GitHub Container Registry | the images are published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Continuous integration | artifacts of the interface and of the binaries | trasferisce | .github/workflows/docker-build-static.yml:512 | actions/download-artifact |
| 2 | Continuous integration | Docker image | build of the Alpine and Debian variants, with a rootless one each | usa | .github/workflows/docker-build-static.yml:660 | Dockerfile.ci. |
| 3 | Continuous integration | Docker Hub | images and repository description | trasferisce | .github/workflows/docker-build-static.yml:658 | push: ${{ github.event_name != 'pull_request' }} |
| 4 | Continuous integration | GitHub Container Registry | images | trasferisce | .github/workflows/docker-build-static.yml:600 | ghcr.io/lldap/lldap |

### Web library download

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Docker image, jsDelivr, cdnjs, Google Fonts, Front-end assets folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Docker image | the build of the image |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Front-end assets folder | the image serves the libraries itself |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | jsDelivr | Docker image | Bootstrap styles, scripts and icons | legge | app/static/libraries.txt:1 | cdn.jsdelivr.net |
| 2 | cdnjs | Docker image | Font Awesome stylesheet | legge | app/static/libraries.txt:5 | cdnjs.cloudflare.com |
| 3 | Google Fonts | Docker image | Bebas Neue font files | legge | app/static/fonts/fonts.txt:2 | fonts.gstatic.com |
| 4 | Docker image | Front-end assets folder | downloaded files, served locally with index_local.html | scrive | Dockerfile:87 | wget -P app/static |

### Release publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub, Continuous integration, jsDelivr, cdnjs, Google Fonts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Continuous integration | a published release |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | GitHub | the archives are on the release |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Continuous integration | published release | attiva | .github/workflows/docker-build-static.yml:10 | release: |
| 2 | jsDelivr | Continuous integration | Bootstrap styles, scripts and icons | legge | .github/workflows/docker-build-static.yml:726 | app/static/libraries.txt |
| 3 | cdnjs | Continuous integration | Font Awesome stylesheet | legge | .github/workflows/docker-build-static.yml:726 | app/static/libraries.txt |
| 4 | Google Fonts | Continuous integration | Bebas Neue font files | legge | .github/workflows/docker-build-static.yml:727 | app/static/fonts/fonts.txt |
| 5 | Continuous integration | GitHub | archives of the server, the interface and the tools for three platforms | trasferisce | .github/workflows/docker-build-static.yml:759 | ncipollo/release-action |

### Release packing by hand

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Operator, Continuous integration, Server, Web interface |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Continuous integration | make prepare-release |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Continuous integration | two archives, on paper: the script copies app/main.js, which is not there |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Continuous integration | make prepare-release | attiva | Makefile:5 | ./prepare-release.sh |
| 2 | Continuous integration | Server | release build for x86_64 and armv7 | usa | prepare-release.sh:7 | cargo build --release -p lldap |
| 3 | Continuous integration | Web interface | WebAssembly build | usa | prepare-release.sh:13 | ./app/build.sh |

### Build image publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Operator, Continuous integration, Docker Hub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Continuous integration | make build-dev-container |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | Docker Hub | the build image is published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Continuous integration | make build-dev-container | attiva | Makefile:1 | build-dev-container: |
| 2 | Continuous integration | Docker Hub | the lldap/rust-dev image the build jobs run in | trasferisce | Makefile:2 | --tag lldap/rust-dev |

### Workflow action updates

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Dependabot, Continuous integration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Dependabot | every weekday |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Continuous integration | a pull request with the new versions |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Dependabot | Continuous integration | new versions of the actions | scrive | .github/dependabot.yml:6 | github-actions |

### Automated pull request review

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub, CodeRabbit |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub | a pull request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | CodeRabbit | the review of the pull request |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | CodeRabbit | pull request to review | attiva | .coderabbit.yml:19 | auto_review: |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | no |
| integrazioni esterne | yes |
| comunicazioni | yes |
| amministrazione | yes |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| cargo-workspace | . | Cargo.toml |
| cargo-crate | server | server/Cargo.toml |
| cargo-crate | app | app/Cargo.toml |
| cargo-crate | migration-tool | migration-tool/Cargo.toml |
| cargo-crate | set-password | set-password/Cargo.toml |
| cargo-crate | crates/access-control | crates/access-control/Cargo.toml |
| cargo-crate | crates/auth | crates/auth/Cargo.toml |
| cargo-crate | crates/domain | crates/domain/Cargo.toml |
| cargo-crate | crates/domain-handlers | crates/domain-handlers/Cargo.toml |
| cargo-crate | crates/domain-model | crates/domain-model/Cargo.toml |
| cargo-crate | crates/frontend-options | crates/frontend-options/Cargo.toml |
| cargo-crate | crates/graphql-server | crates/graphql-server/Cargo.toml |
| cargo-crate | crates/ldap | crates/ldap/Cargo.toml |
| cargo-crate | crates/opaque-handler | crates/opaque-handler/Cargo.toml |
| cargo-crate | crates/sql-backend-handler | crates/sql-backend-handler/Cargo.toml |
| cargo-crate | crates/test-utils | crates/test-utils/Cargo.toml |
| cargo-crate | crates/validation | crates/validation/Cargo.toml |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | packaging | aggregates | default_members | languages | toolchains | technologies | start | test | build | lint | description | aggregator |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | support | workspace |  | no | . | cargo | Cargo.toml | Cargo.lock | virtual workspace | lldap, lldap_app, lldap_migration_tool, lldap_set_password, lldap_access_control, lldap_auth, lldap_domain, lldap_domain_handlers, lldap_domain_model, lldap_frontend_options, lldap_graphql_server, lldap_ldap, lldap_opaque_handler, lldap_sql_backend_handler, lldap_test_utils, lldap_validation | lldap | shell, graphql, nix | `[{"tool": "rust", "version": "1.91.0", "declared_in": "rust-toolchain.toml"}, {"tool": "rust", "version": "1.91.0", "declared_in": "Cargo.toml"}, {"tool": "rust", "version": "1.91.0", "declared_in": ".github/workflows/rust.yml"}, {"tool": "rust", "version": "1.91.0", "declared_in": "flake.nix"}, {"tool": "rust", "version": "1.91-slim-bookworm", "declared_in": ".github/workflows/Dockerfile.dev"}, {"tool": "rust", "version": "1.89", "declared_in": ".devcontainer/Dockerfile"}, {"tool": "rust", "version": "alpine3.21", "declared_in": "Dockerfile"}, {"tool": "nix", "version": "nixos-unstable", "declared_in": "flake.nix"}]` | rust, cargo, bash, docker, podman, nix, make, cargo-nextest, graphql |  | `{"command": "cargo test --verbose --workspace", "declared_in": ".github/workflows/rust.yml"}` | `{"command": "cargo build --verbose --workspace", "declared_in": ".github/workflows/rust.yml"}` | `{"command": "cargo clippy --tests --workspace -- -D warnings", "declared_in": ".github/workflows/rust.yml"}` | Virtual root of the Cargo workspace that groups the server, the web front end, the tools and the library crates of LLDAP. |  |
| lldap | module | app | web | yes | server | cargo | server/Cargo.toml | Cargo.lock |  |  |  | rust, graphql | `[{"tool": "rust", "version": "1.91.0", "declared_in": "rust-toolchain.toml"}]` | rust, cargo, actixweb, actix, juniper, sea-orm, sqlx-rust, sqlite, postgresql, mysql, serde, serde-json, clap, tokio, lettre, rustls, figment, opaque-ke, jwt, ldap3_proto, ldap3, reqwest, tracing, cron, graphql, graphql-client-rust, mockall, bootstrap, bootstrapicons, fontawesome | `{"command": "/app/lldap run --config-file /data/lldap_config.toml", "declared_in": "Dockerfile", "port": 17170, "ports": {"http": 17170, "ldap": 3890, "ldaps": 6360}}` | `{"command": "cargo test --verbose --workspace", "declared_in": ".github/workflows/rust.yml"}` |  |  | LLDAP server: a light LDAP server with an Actix HTTP server that serves the web administration interface and the GraphQL API. | Cargo.toml |
| lldap_app | module | app | web | yes | app | cargo | app/Cargo.toml | Cargo.lock |  |  |  | rust, graphql, markup, css, javascript, shell | `[{"tool": "rust", "version": "1.91.0", "declared_in": "rust-toolchain.toml"}, {"tool": "rust target", "version": "wasm32-unknown-unknown", "declared_in": "Dockerfile"}]` | rust, cargo, yew, yew-router, yew_form, gloo-net, web-sys, graphql, graphql-client-rust, jwt, validator, serde, serde-json, webassembly, wasm-bindgen, wasm-pack, bootstrap, bootstrapicons, fontawesome |  | `{"command": "cargo test --verbose --workspace", "declared_in": ".github/workflows/rust.yml"}` | `{"command": "wasm-pack build --target web --release", "declared_in": "app/build.sh"}` |  | Yew WebAssembly front end of LLDAP that administers users and groups in the browser, served by the server. | Cargo.toml |
| lldap_migration_tool | module | cli |  | yes | migration-tool | cargo | migration-tool/Cargo.toml | Cargo.lock |  |  |  | rust, graphql | `[{"tool": "rust", "version": "1.91.0", "declared_in": "rust-toolchain.toml"}]` | rust, cargo, ldap3, reqwest, requestty, graphql, graphql-client-rust, serde, serde-json |  |  |  |  | Interactive command line tool that migrates users and groups from another LDAP server into LLDAP through its GraphQL API. | Cargo.toml |
| lldap_set_password | module | cli |  | yes | set-password | cargo | set-password/Cargo.toml | Cargo.lock |  |  |  | rust | `[{"tool": "rust", "version": "1.91.0", "declared_in": "rust-toolchain.toml"}]` | rust, cargo, clap, reqwest, serde, serde-json | `{"command": "\"$LLDAP_SET_PASSWORD_PATH\" --base-url \"$LLDAP_URL\" --token \"$TOKEN\" --username \"$id\"", "declared_in": "scripts/bootstrap.sh"}` |  |  |  | Command line tool that sets the password of an LLDAP user through the OPAQUE protocol of the server. | Cargo.toml |
| lldap_access_control | module | library |  | no | crates/access-control | cargo | crates/access-control/Cargo.toml | Cargo.lock |  |  |  | rust | `[{"tool": "rust", "version": "1.91.0", "declared_in": "rust-toolchain.toml"}]` | rust, cargo, async-trait, tracing |  |  |  |  | Access control layer that restricts the backend handlers according to the permissions of the caller. | Cargo.toml |
| lldap_auth | module | library |  | no | crates/auth | cargo | crates/auth/Cargo.toml | Cargo.lock |  |  |  | rust | `[{"tool": "rust", "version": "1.91.0", "declared_in": "rust-toolchain.toml"}]` | rust, cargo, opaque-ke, rust-argon2, curve25519-dalek, sea-orm, serde |  |  |  |  | Authentication types and OPAQUE protocol helpers shared by the server, the front end and the tools. | Cargo.toml |
| lldap_domain | module | library |  | no | crates/domain | cargo | crates/domain/Cargo.toml | Cargo.lock |  |  |  | rust | `[{"tool": "rust", "version": "1.91.0", "declared_in": "rust-toolchain.toml"}]` | rust, cargo, juniper, sea-orm, serde, bincode, image |  | `{"command": "cargo test --verbose --workspace", "declared_in": ".github/workflows/rust.yml"}` |  |  | Domain types of LLDAP: users, groups, attributes and schema. | Cargo.toml |
| lldap_domain_handlers | module | library |  | no | crates/domain-handlers | cargo | crates/domain-handlers/Cargo.toml | Cargo.lock |  |  |  | rust | `[{"tool": "rust", "version": "1.91.0", "declared_in": "rust-toolchain.toml"}]` | rust, cargo, async-trait, ldap3_proto, serde |  | `{"command": "cargo test --verbose --workspace", "declared_in": ".github/workflows/rust.yml"}` |  |  | Traits of the backend handlers that read and change users, groups and the schema. | Cargo.toml |
| lldap_domain_model | module | library |  | no | crates/domain-model | cargo | crates/domain-model/Cargo.toml | Cargo.lock |  |  |  | rust | `[{"tool": "rust", "version": "1.91.0", "declared_in": "rust-toolchain.toml"}]` | rust, cargo, sea-orm, serde, orion, bincode |  |  |  |  | SeaORM entities and model types of the LLDAP database. | Cargo.toml |
| lldap_frontend_options | module | library |  | no | crates/frontend-options | cargo | crates/frontend-options/Cargo.toml | Cargo.lock |  |  |  | rust | `[{"tool": "rust", "version": "1.91.0", "declared_in": "rust-toolchain.toml"}]` | rust, cargo, serde |  |  |  |  | Options that the server passes to the web front end. | Cargo.toml |
| lldap_graphql_server | module | library |  | no | crates/graphql-server | cargo | crates/graphql-server/Cargo.toml | Cargo.lock |  |  |  | rust | `[{"tool": "rust", "version": "1.91.0", "declared_in": "rust-toolchain.toml"}]` | rust, cargo, juniper, graphql, serde, serde-json, tracing, tokio, mockall |  | `{"command": "cargo test --verbose --workspace", "declared_in": ".github/workflows/rust.yml"}` |  |  | Juniper GraphQL schema, queries and mutations of the LLDAP API. | Cargo.toml |
| lldap_ldap | module | library |  | no | crates/ldap | cargo | crates/ldap/Cargo.toml | Cargo.lock |  |  |  | rust | `[{"tool": "rust", "version": "1.91.0", "declared_in": "rust-toolchain.toml"}]` | rust, cargo, ldap3_proto, tracing, tokio, mockall |  | `{"command": "cargo test --verbose --workspace", "declared_in": ".github/workflows/rust.yml"}` |  |  | LDAP protocol handler of LLDAP: binds, searches and changes over ldap3_proto. | Cargo.toml |
| lldap_opaque_handler | module | library |  | no | crates/opaque-handler | cargo | crates/opaque-handler/Cargo.toml | Cargo.lock |  |  |  | rust | `[{"tool": "rust", "version": "1.91.0", "declared_in": "rust-toolchain.toml"}]` | rust, cargo, async-trait, mockall |  |  |  |  | Traits of the OPAQUE login and registration handlers. | Cargo.toml |
| lldap_sql_backend_handler | module | library |  | no | crates/sql-backend-handler | cargo | crates/sql-backend-handler/Cargo.toml | Cargo.lock |  |  |  | rust | `[{"tool": "rust", "version": "1.91.0", "declared_in": "rust-toolchain.toml"}]` | rust, cargo, sea-orm, sqlx-rust, sqlite, orion, ldap3_proto, serde, serde-json, tracing, tokio, mockall |  | `{"command": "cargo test --verbose --workspace", "declared_in": ".github/workflows/rust.yml"}` |  |  | SQL backend of LLDAP over SeaORM: the handlers, the migrations and the OPAQUE storage. | Cargo.toml |
| lldap_test_utils | support | test |  | no | crates/test-utils | cargo | crates/test-utils/Cargo.toml | Cargo.lock |  |  |  | rust | `[{"tool": "rust", "version": "1.91.0", "declared_in": "rust-toolchain.toml"}]` | rust, cargo, async-trait, ldap3_proto, tracing, mockall |  |  |  |  | Mocks and helpers used by the tests of the other crates. | Cargo.toml |
| lldap_validation | module | library |  | no | crates/validation | cargo | crates/validation/Cargo.toml | Cargo.lock |  |  |  | rust | `[{"tool": "rust", "version": "1.91.0", "declared_in": "rust-toolchain.toml"}]` | rust, cargo |  | `{"command": "cargo test --verbose --workspace", "declared_in": ".github/workflows/rust.yml"}` |  |  | Validation helpers of attribute names and values. | Cargo.toml |

## 7. Edges between modules

| kind | from | to | at | via |
| --- | --- | --- | --- | --- |
| dependency | lldap | lldap_access_control | server/Cargo.toml:85 | path dependency |
| dependency | lldap | lldap_auth | server/Cargo.toml:88 | path dependency |
| dependency | lldap | lldap_domain | server/Cargo.toml:92 | path dependency |
| dependency | lldap | lldap_domain_model | server/Cargo.toml:99 | path dependency |
| dependency | lldap | lldap_domain_handlers | server/Cargo.toml:102 | path dependency |
| dependency | lldap | lldap_frontend_options | server/Cargo.toml:105 | path dependency |
| dependency | lldap | lldap_graphql_server | server/Cargo.toml:108 | path dependency |
| dependency | lldap | lldap_ldap | server/Cargo.toml:111 | path dependency |
| dependency | lldap | lldap_sql_backend_handler | server/Cargo.toml:114 | path dependency |
| dependency | lldap | lldap_opaque_handler | server/Cargo.toml:117 | path dependency |
| dependency | lldap | lldap_validation | server/Cargo.toml:120 | path dependency |
| dev-dependency | lldap | lldap_test_utils | server/Cargo.toml:157 | path dependency (dev) |
| dependency | lldap_app | lldap_auth | app/Cargo.toml:60 | path dependency |
| dependency | lldap_app | lldap_frontend_options | app/Cargo.toml:64 | path dependency |
| dependency | lldap_app | lldap_validation | app/Cargo.toml:67 | path dependency |
| dependency | lldap_migration_tool | lldap_auth | migration-tool/Cargo.toml:22 | path dependency |
| dependency | lldap_set_password | lldap_auth | set-password/Cargo.toml:22 | path dependency |
| dependency | lldap_access_control | lldap_auth | crates/access-control/Cargo.toml:16 | path dependency |
| dependency | lldap_access_control | lldap_domain | crates/access-control/Cargo.toml:20 | path dependency |
| dependency | lldap_access_control | lldap_domain_handlers | crates/access-control/Cargo.toml:23 | path dependency |
| dependency | lldap_access_control | lldap_domain_model | crates/access-control/Cargo.toml:26 | path dependency |
| dependency | lldap_domain_handlers | lldap_auth | crates/domain-handlers/Cargo.toml:27 | path dependency |
| dependency | lldap_domain_handlers | lldap_domain | crates/domain-handlers/Cargo.toml:31 | path dependency |
| dependency | lldap_domain_handlers | lldap_domain_model | crates/domain-handlers/Cargo.toml:34 | path dependency |
| dependency | lldap_domain_model | lldap_auth | crates/domain-model/Cargo.toml:29 | path dependency |
| dependency | lldap_domain_model | lldap_domain | crates/domain-model/Cargo.toml:33 | path dependency |
| dependency | lldap_domain | lldap_auth | crates/domain/Cargo.toml:32 | path dependency |
| dependency | lldap_graphql_server | lldap_access_control | crates/graphql-server/Cargo.toml:22 | path dependency |
| dependency | lldap_graphql_server | lldap_auth | crates/graphql-server/Cargo.toml:25 | path dependency |
| dependency | lldap_graphql_server | lldap_domain | crates/graphql-server/Cargo.toml:29 | path dependency |
| dependency | lldap_graphql_server | lldap_domain_model | crates/graphql-server/Cargo.toml:32 | path dependency |
| dependency | lldap_graphql_server | lldap_domain_handlers | crates/graphql-server/Cargo.toml:35 | path dependency |
| dependency | lldap_graphql_server | lldap_ldap | crates/graphql-server/Cargo.toml:38 | path dependency |
| dependency | lldap_graphql_server | lldap_sql_backend_handler | crates/graphql-server/Cargo.toml:41 | path dependency |
| dependency | lldap_graphql_server | lldap_validation | crates/graphql-server/Cargo.toml:44 | path dependency |
| dev-dependency | lldap_graphql_server | lldap_test_utils | crates/graphql-server/Cargo.toml:60 | path dependency (dev) |
| dependency | lldap_ldap | lldap_access_control | crates/ldap/Cargo.toml:27 | path dependency |
| dependency | lldap_ldap | lldap_auth | crates/ldap/Cargo.toml:30 | path dependency |
| dependency | lldap_ldap | lldap_domain | crates/ldap/Cargo.toml:34 | path dependency |
| dependency | lldap_ldap | lldap_domain_handlers | crates/ldap/Cargo.toml:37 | path dependency |
| dependency | lldap_ldap | lldap_domain_model | crates/ldap/Cargo.toml:40 | path dependency |
| dependency | lldap_ldap | lldap_opaque_handler | crates/ldap/Cargo.toml:43 | path dependency |
| dev-dependency | lldap_ldap | lldap_test_utils | crates/ldap/Cargo.toml:46 | path dependency (dev) |
| dependency | lldap_opaque_handler | lldap_auth | crates/opaque-handler/Cargo.toml:18 | path dependency |
| dependency | lldap_opaque_handler | lldap_domain | crates/opaque-handler/Cargo.toml:22 | path dependency |
| dependency | lldap_opaque_handler | lldap_domain_model | crates/opaque-handler/Cargo.toml:25 | path dependency |
| dependency | lldap_sql_backend_handler | lldap_access_control | crates/sql-backend-handler/Cargo.toml:41 | path dependency |
| dependency | lldap_sql_backend_handler | lldap_auth | crates/sql-backend-handler/Cargo.toml:44 | path dependency |
| dependency | lldap_sql_backend_handler | lldap_domain | crates/sql-backend-handler/Cargo.toml:48 | path dependency |
| dependency | lldap_sql_backend_handler | lldap_domain_handlers | crates/sql-backend-handler/Cargo.toml:51 | path dependency |
| dependency | lldap_sql_backend_handler | lldap_domain_model | crates/sql-backend-handler/Cargo.toml:54 | path dependency |
| dependency | lldap_sql_backend_handler | lldap_opaque_handler | crates/sql-backend-handler/Cargo.toml:57 | path dependency |
| dev-dependency | lldap_sql_backend_handler | lldap_test_utils | crates/sql-backend-handler/Cargo.toml:64 | path dependency (dev) |
| dependency | lldap_test_utils | lldap_access_control | crates/test-utils/Cargo.toml:20 | path dependency |
| dependency | lldap_test_utils | lldap_domain | crates/test-utils/Cargo.toml:23 | path dependency |
| dependency | lldap_test_utils | lldap_domain_handlers | crates/test-utils/Cargo.toml:26 | path dependency |
| dependency | lldap_test_utils | lldap_domain_model | crates/test-utils/Cargo.toml:29 | path dependency |
| dependency | lldap_test_utils | lldap_opaque_handler | crates/test-utils/Cargo.toml:32 | path dependency |
| http | lldap_app | lldap | app/src/infra/api.rs:36 | same origin, the base URL of the page (yew_router::utils::base_url) |
| assets | lldap | lldap_app | server/src/tcp_server.rs:159 | assets_path (./app): index.html, pkg and static |
| http | lldap_migration_tool | lldap | migration-tool/src/lldap.rs:47 | the address the person types (LLDAP_URL prompt) |
| http | lldap_set_password | lldap | set-password/src/main.rs:67 | --base-url |
| http | . | lldap | scripts/bootstrap.sh:111 | LLDAP_URL |
| launches | . | lldap_set_password | scripts/bootstrap.sh:717 | LLDAP_SET_PASSWORD_PATH |
| build-dependency | lldap_app | . | app/src/components/user_table.rs:14 | ../schema.graphql, read by graphql_client |
| build-dependency | lldap_migration_tool | . | migration-tool/src/lldap.rs:87 | ../schema.graphql, read by graphql_client |
| tests | lldap | . | server/tests/common/graphql.rs:12 | ../schema.graphql, read by graphql_client |

## 8. External services and projects

| name | type | declared_in | registry | used_by | note |
| --- | --- | --- | --- | --- | --- |
|  | database | server/src/configuration.rs:130, lldap_config.docker_template.toml:104, Cargo.toml:107 | sqlite | server/src/main.rs::setup_sql_tables |  |
|  | database | lldap_config.docker_template.toml:100, .github/workflows/docker-build-static.yml:196, example_configs/podman-quadlets/lldap-db.container, Cargo.toml:107 | postgresql | server/src/main.rs::setup_sql_tables |  |
|  | database | lldap_config.docker_template.toml:101, .github/workflows/docker-build-static.yml:298, Cargo.toml:107 | mysql | server/src/main.rs::setup_sql_tables |  |
|  | database | .github/workflows/docker-build-static.yml:183 | mariadb |  | only in the pipeline, through the mysql scheme |
| SMTP server | servizio o API | lldap_config.docker_template.toml:133, server/Cargo.toml:80 |  | server/src/mail.rs::send_email |  |
| LDAP clients | servizio o API | example_configs, server/src/ldap_server.rs:162 |  |  | they call the server |
| Source LDAP server | servizio o API | migration-tool/Cargo.toml:15 |  | migration-tool/src/ldap.rs::get_ldap_connection, migration-tool/src/ldap.rs::get_users, migration-tool/src/ldap.rs::get_groups |  |
| jsDelivr | servizio o API | app/index.html:10, app/index.html:16, app/index.html:20, app/index.html:25, app/static/libraries.txt:1, app/static/fonts/fonts.txt:1 |  | app/index.html, Dockerfile:87 |  |
| cdnjs | servizio o API | app/index.html:30, app/static/libraries.txt:5 |  | app/index.html, Dockerfile:87 |  |
| Google Fonts | servizio o API | app/index.html:34, app/static/fonts/fonts.txt:2 |  | app/index.html, Dockerfile:88 |  |
|  | servizio o API | scripts/bootstrap.sh:521 | gravatar | scripts/bootstrap.sh::__common_user_mutation_query |  |
| wsrv.nl | servizio o API | scripts/bootstrap.sh:529 |  | scripts/bootstrap.sh::__common_user_mutation_query |  |
|  | servizio o API | .github/workflows/rust.yml, .github/workflows/docker-build-static.yml | github.actions |  |  |
|  | servizio o API | .github/workflows/docker-build-static.yml:759, app/Cargo.toml:71, Dockerfile:57 | github |  | release archives; git dependency yew_form; the gosu program of the images |
|  | servizio o API | .github/workflows/docker-build-static.yml:625, Makefile:2 | docker-hub |  |  |
| GitHub Container Registry | servizio o API | .github/workflows/docker-build-static.yml:636 |  |  |  |
|  | servizio o API | .github/workflows/rust.yml:111, .github/codecov.yml | codecov |  |  |
|  | servizio o API | .github/dependabot.yml:6 | dependabot |  |  |
| CodeRabbit | servizio o API | .coderabbit.yml:19 |  |  |  |
| musl.cc | servizio o API | .github/workflows/Dockerfile.dev:24 |  |  | cross compilers, downloaded when the build image is built |

## 9. Entry points

### route

| kind | module | method | path | handler | at | literal | scope | middleware | condition |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | lldap | GET | /health | server/src/tcp_server.rs::http_config | server/src/tcp_server.rs:136 |  |  |  |  |
|  | lldap | GET | /settings | server/src/tcp_server.rs::get_settings | server/src/tcp_server.rs:139 |  |  |  |  |
|  | lldap | POST | /auth/opaque/login/start | server/src/auth_service.rs::opaque_login_start | server/src/auth_service.rs:631 | /opaque/login/start | /auth at server/src/tcp_server.rs:141 |  |  |
|  | lldap | POST | /auth/opaque/login/finish | server/src/auth_service.rs::opaque_login_finish_handler | server/src/auth_service.rs:634 | /opaque/login/finish | /auth at server/src/tcp_server.rs:141 |  |  |
|  | lldap | POST | /auth/simple/login | server/src/auth_service.rs::simple_login_handler | server/src/auth_service.rs:637 | /simple/login | /auth at server/src/tcp_server.rs:141 |  |  |
|  | lldap | GET | /auth/refresh | server/src/auth_service.rs::get_refresh_handler | server/src/auth_service.rs:638 | /refresh | /auth at server/src/tcp_server.rs:141 |  |  |
|  | lldap | GET | /auth/logout | server/src/auth_service.rs::get_logout_handler | server/src/auth_service.rs:639 | /logout | /auth at server/src/tcp_server.rs:141 |  |  |
|  | lldap | POST | /auth/opaque/register/start | server/src/auth_service.rs::opaque_register_start_handler | server/src/auth_service.rs:644 | /start | /auth at server/src/tcp_server.rs:141, /opaque/register at server/src/auth_service.rs:641 | server/src/auth_service.rs::CookieToHeaderTranslatorFactory |  |
|  | lldap | POST | /auth/opaque/register/finish | server/src/auth_service.rs::opaque_register_finish_handler | server/src/auth_service.rs:648 | /finish | /auth at server/src/tcp_server.rs:141, /opaque/register at server/src/auth_service.rs:641 | server/src/auth_service.rs::CookieToHeaderTranslatorFactory |  |
|  | lldap | POST | /auth/reset/step1/{user_id} | server/src/auth_service.rs::get_password_reset_step1_handler | server/src/auth_service.rs:654 | /reset/step1/{user_id} | /auth at server/src/tcp_server.rs:141 |  | smtp_options.enable_password_reset; otherwise the same path answers 404 (server/src/auth_service.rs:663) |
|  | lldap | GET | /auth/reset/step2/{token} | server/src/auth_service.rs::get_password_reset_step2_handler | server/src/auth_service.rs:658 | /reset/step2/{token} | /auth at server/src/tcp_server.rs:141 |  | smtp_options.enable_password_reset |
|  | lldap | POST | /api/graphql | server/src/graphql_server.rs::graphql_route | server/src/graphql_server.rs:162 | /graphql | /api at server/src/tcp_server.rs:146 | server/src/auth_service.rs::CookieToHeaderTranslatorFactory |  |
|  | lldap | GET | /api/graphql | server/src/graphql_server.rs::graphql_route | server/src/graphql_server.rs:162 | /graphql | /api at server/src/tcp_server.rs:146 | server/src/auth_service.rs::CookieToHeaderTranslatorFactory |  |
|  | lldap | GET | /api/graphql/playground | server/src/graphql_server.rs::playground_route | server/src/graphql_server.rs:166 | /graphql/playground | /api at server/src/tcp_server.rs:146 | server/src/auth_service.rs::CookieToHeaderTranslatorFactory |  |
|  | lldap | GET | /api/graphql/graphiql | server/src/graphql_server.rs::graphiql_route | server/src/graphql_server.rs:167 | /graphql/graphiql | /api at server/src/tcp_server.rs:146 | server/src/auth_service.rs::CookieToHeaderTranslatorFactory |  |
|  | lldap | ANY | /pkg/lldap_app_bg.wasm.gz | server/src/tcp_server.rs::wasm_handler_compressed | server/src/tcp_server.rs:151 |  |  |  |  |
|  | lldap | ANY | /pkg/lldap_app_bg.wasm | server/src/tcp_server.rs::wasm_handler | server/src/tcp_server.rs:155 |  |  |  |  |
|  | lldap | ANY | /static/main.js | server/src/tcp_server.rs::main_js_handler | server/src/tcp_server.rs:157 |  |  |  |  |
| static files | lldap | GET | /pkg/* | server/src/tcp_server.rs::http_config | server/src/tcp_server.rs:159 |  |  |  |  |
| static files | lldap | GET | /static/* | server/src/tcp_server.rs::http_config | server/src/tcp_server.rs:161 |  |  |  |  |
| static files | lldap | GET | /static/fonts/* | server/src/tcp_server.rs::http_config | server/src/tcp_server.rs:164 |  |  |  |  |
| default route | lldap | GET | /* | server/src/tcp_server.rs::index | server/src/tcp_server.rs:168 | default_service |  |  |  |

### graphql

| module | type | field | handler | at | permission |
| --- | --- | --- | --- | --- | --- |
| lldap_graphql_server | Query | apiVersion | crates/graphql-server/src/query/mod.rs::Query.api_version | crates/graphql-server/src/query/mod.rs:46 |  |
| lldap_graphql_server | Query | user | crates/graphql-server/src/query/mod.rs::Query.user | crates/graphql-server/src/query/mod.rs:50 | the user, or may read all |
| lldap_graphql_server | Query | users | crates/graphql-server/src/query/mod.rs::Query.users | crates/graphql-server/src/query/mod.rs:73 | may read all |
| lldap_graphql_server | Query | groups | crates/graphql-server/src/query/mod.rs::Query.groups | crates/graphql-server/src/query/mod.rs:104 | may read all |
| lldap_graphql_server | Query | group | crates/graphql-server/src/query/mod.rs::Query.group | crates/graphql-server/src/query/mod.rs:120 | may read all |
| lldap_graphql_server | Query | schema | crates/graphql-server/src/query/mod.rs::Query.schema | crates/graphql-server/src/query/mod.rs:143 | any user, only visible attributes when it may not read all |
| lldap_graphql_server | Mutation | createUser | crates/graphql-server/src/mutation/mod.rs::Mutation.create_user | crates/graphql-server/src/mutation/mod.rs:50 | administrator |
| lldap_graphql_server | Mutation | createGroup | crates/graphql-server/src/mutation/mod.rs::Mutation.create_group | crates/graphql-server/src/mutation/mod.rs:91 | administrator |
| lldap_graphql_server | Mutation | createGroupWithDetails | crates/graphql-server/src/mutation/mod.rs::Mutation.create_group_with_details | crates/graphql-server/src/mutation/mod.rs:109 | administrator |
| lldap_graphql_server | Mutation | updateUser | crates/graphql-server/src/mutation/mod.rs::Mutation.update_user | crates/graphql-server/src/mutation/mod.rs:120 | the user, or administrator |
| lldap_graphql_server | Mutation | updateGroup | crates/graphql-server/src/mutation/mod.rs::Mutation.update_group | crates/graphql-server/src/mutation/mod.rs:179 | administrator |
| lldap_graphql_server | Mutation | addUserToGroup | crates/graphql-server/src/mutation/mod.rs::Mutation.add_user_to_group | crates/graphql-server/src/mutation/mod.rs:227 | administrator |
| lldap_graphql_server | Mutation | removeUserFromGroup | crates/graphql-server/src/mutation/mod.rs::Mutation.remove_user_from_group | crates/graphql-server/src/mutation/mod.rs:249 | administrator |
| lldap_graphql_server | Mutation | deleteUser | crates/graphql-server/src/mutation/mod.rs::Mutation.delete_user | crates/graphql-server/src/mutation/mod.rs:276 | administrator |
| lldap_graphql_server | Mutation | deleteGroup | crates/graphql-server/src/mutation/mod.rs::Mutation.delete_group | crates/graphql-server/src/mutation/mod.rs:293 | administrator |
| lldap_graphql_server | Mutation | addUserAttribute | crates/graphql-server/src/mutation/mod.rs::Mutation.add_user_attribute | crates/graphql-server/src/mutation/mod.rs:312 | administrator |
| lldap_graphql_server | Mutation | addGroupAttribute | crates/graphql-server/src/mutation/mod.rs::Mutation.add_group_attribute | crates/graphql-server/src/mutation/mod.rs:359 | administrator |
| lldap_graphql_server | Mutation | deleteUserAttribute | crates/graphql-server/src/mutation/mod.rs::Mutation.delete_user_attribute | crates/graphql-server/src/mutation/mod.rs:404 | administrator |
| lldap_graphql_server | Mutation | deleteGroupAttribute | crates/graphql-server/src/mutation/mod.rs::Mutation.delete_group_attribute | crates/graphql-server/src/mutation/mod.rs:435 | administrator |
| lldap_graphql_server | Mutation | addUserObjectClass | crates/graphql-server/src/mutation/mod.rs::Mutation.add_user_object_class | crates/graphql-server/src/mutation/mod.rs:466 | administrator |
| lldap_graphql_server | Mutation | addGroupObjectClass | crates/graphql-server/src/mutation/mod.rs::Mutation.add_group_object_class | crates/graphql-server/src/mutation/mod.rs:487 | administrator |
| lldap_graphql_server | Mutation | deleteUserObjectClass | crates/graphql-server/src/mutation/mod.rs::Mutation.delete_user_object_class | crates/graphql-server/src/mutation/mod.rs:508 | administrator |
| lldap_graphql_server | Mutation | deleteGroupObjectClass | crates/graphql-server/src/mutation/mod.rs::Mutation.delete_group_object_class | crates/graphql-server/src/mutation/mod.rs:529 | administrator |

### ldap

| module | operation | handler | at | note | permission |
| --- | --- | --- | --- | --- | --- |
| lldap_ldap | BindRequest | crates/ldap/src/handler.rs::LdapHandler.do_bind | crates/ldap/src/handler.rs:300 |  |  |
| lldap_ldap | SearchRequest | crates/ldap/src/handler.rs::LdapHandler.do_search_or_dse | crates/ldap/src/handler.rs:301 | the root DSE needs no bind; the subschema entry and the directory do |  |
| lldap_ldap | UnbindRequest | crates/ldap/src/handler.rs::LdapHandler.handle_ldap_message | crates/ldap/src/handler.rs:305 |  |  |
| lldap_ldap | ModifyRequest | crates/ldap/src/handler.rs::LdapHandler.do_modify_request | crates/ldap/src/handler.rs:317 | only a replace of userPassword |  |
| lldap_ldap | ExtendedRequest: password modify | crates/ldap/src/password.rs::do_password_modification | crates/ldap/src/handler.rs:196 |  |  |
| lldap_ldap | ExtendedRequest: Who am I | crates/ldap/src/handler.rs::LdapHandler.do_extended_request | crates/ldap/src/handler.rs:217 |  |  |
| lldap_ldap | AddRequest | crates/ldap/src/create.rs::create_user_or_group | crates/ldap/src/handler.rs:319 |  | administrator |
| lldap_ldap | DelRequest | crates/ldap/src/delete.rs::delete_user_or_group | crates/ldap/src/handler.rs:323 |  | administrator |
| lldap_ldap | CompareRequest | crates/ldap/src/handler.rs::LdapHandler.do_compare | crates/ldap/src/handler.rs:327 |  |  |
| lldap | LDAP listener, port 3890 | server/src/ldap_server.rs::handle_ldap_stream | server/src/ldap_server.rs:162 |  |  |
| lldap | LDAPS listener, port 6360, when enabled | server/src/ldap_server.rs::handle_ldap_stream | server/src/ldap_server.rs:189 |  |  |

### page

| module | template | title | rendered_by | route | at | also |
| --- | --- | --- | --- | --- | --- | --- |
| lldap_app | app/src/components/login.rs | Login | app/src/components/app.rs::App.dispatch_route | /login | app/src/components/router.rs:5 |  |
| lldap_app | app/src/components/reset_password_step1.rs | Reset password | app/src/components/app.rs::App.dispatch_route | /reset-password/step1 | app/src/components/router.rs:7 |  |
| lldap_app | app/src/components/reset_password_step2.rs | Reset your password | app/src/components/app.rs::App.dispatch_route | /reset-password/step2/:token | app/src/components/router.rs:9 |  |
| lldap_app | app/src/components/create_user.rs | Create a user | app/src/components/app.rs::App.dispatch_route | /users/create | app/src/components/router.rs:11 |  |
| lldap_app | app/src/components/user_table.rs | Users | app/src/components/app.rs::App.dispatch_route | /users | app/src/components/router.rs:13 | / |
| lldap_app | app/src/components/change_password.rs | Change password | app/src/components/app.rs::App.dispatch_route | /user/:user_id/password | app/src/components/router.rs:15 |  |
| lldap_app | app/src/components/user_details.rs | User details | app/src/components/app.rs::App.dispatch_route | /user/:user_id | app/src/components/router.rs:17 |  |
| lldap_app | app/src/components/create_group.rs | Create a group | app/src/components/app.rs::App.dispatch_route | /groups/create | app/src/components/router.rs:19 |  |
| lldap_app | app/src/components/group_table.rs | Groups | app/src/components/app.rs::App.dispatch_route | /groups | app/src/components/router.rs:21 |  |
| lldap_app | app/src/components/group_details.rs | Group details (the group's name) | app/src/components/app.rs::App.dispatch_route | /group/:group_id | app/src/components/router.rs:23 |  |
| lldap_app | app/src/components/user_schema_table.rs | User schema | app/src/components/app.rs::App.dispatch_route | /user-attributes | app/src/components/router.rs:25 |  |
| lldap_app | app/src/components/create_user_attribute.rs | Create a user attribute | app/src/components/app.rs::App.dispatch_route | /user-attributes/create | app/src/components/router.rs:27 |  |
| lldap_app | app/src/components/group_schema_table.rs | Group schema | app/src/components/app.rs::App.dispatch_route | /group-attributes | app/src/components/router.rs:29 |  |
| lldap_app | app/src/components/create_group_attribute.rs | Create a group attribute | app/src/components/app.rs::App.dispatch_route | /group-attributes/create | app/src/components/router.rs:31 |  |
| lldap_app | app/index.html | LLDAP Administration | server/src/tcp_server.rs::index | /* (the document of every page, from the CDNs) | app/index.html:6 |  |
| lldap_app | app/index_local.html | LLDAP Administration | server/src/tcp_server.rs::index | /* (the document of every page in the images, with local files) | app/index_local.html:6 |  |
| lldap |  | GraphQL Playground | server/src/graphql_server.rs::playground_route | /api/graphql/playground | server/src/graphql_server.rs:24 |  |
| lldap |  | GraphiQL | server/src/graphql_server.rs::graphiql_route | /api/graphql/graphiql | server/src/graphql_server.rs:18 |  |

### action

| module | label | in | at | does | handler |
| --- | --- | --- | --- | --- | --- |
| lldap_app | LLDAP (title) | app/src/components/banner.rs | app/src/components/banner.rs:22 | opens the base URL |  |
| lldap_app | Users | app/src/components/banner.rs | app/src/components/banner.rs:32 | opens /users |  |
| lldap_app | Groups | app/src/components/banner.rs | app/src/components/banner.rs:40 | opens /groups |  |
| lldap_app | User schema | app/src/components/banner.rs | app/src/components/banner.rs:48 | opens /user-attributes |  |
| lldap_app | Group schema | app/src/components/banner.rs | app/src/components/banner.rs:56 | opens /group-attributes |  |
| lldap_app | View details | app/src/components/banner.rs | app/src/components/banner.rs:100 | opens /user/:user_id of the person logged in |  |
| lldap_app | Dark mode | app/src/components/banner.rs | app/src/components/banner.rs:128 | darkmode.toggleDarkMode(true), in the browser |  |
| lldap_app | Logout | app/src/components/logout.rs | app/src/components/logout.rs:67 | GET /auth/logout, then /login | app/src/components/logout.rs::LogoutButton.handle_msg |
| lldap_app | Login | app/src/components/login.rs | app/src/components/login.rs:197 | POST /auth/opaque/login/start and /finish | app/src/components/login.rs::LoginForm.handle_msg |
| lldap_app | Forgot your password? | app/src/components/login.rs | app/src/components/login.rs:203 | opens /reset-password/step1; shown when password reset is enabled |  |
| lldap_app | Reset password | app/src/components/reset_password_step1.rs | app/src/components/reset_password_step1.rs:120 | POST /auth/reset/step1/{user_id} | app/src/components/reset_password_step1.rs::ResetPasswordStep1Form.handle_msg |
| lldap_app | Back | app/src/components/reset_password_step1.rs | app/src/components/reset_password_step1.rs:127 | opens /login |  |
| lldap_app | Submit | app/src/components/reset_password_step2.rs | app/src/components/reset_password_step2.rs:192 | POST /auth/opaque/register/start and /finish, then /login | app/src/components/reset_password_step2.rs::ResetPasswordStep2Form.handle_msg |
| lldap_app | Back | app/src/components/reset_password_step2.rs | app/src/components/reset_password_step2.rs:162 | opens /login |  |
| lldap_app | Create a user | app/src/components/app.rs | app/src/components/app.rs:212 | opens /users/create |  |
| lldap_app | {user.id} | app/src/components/user_table.rs | app/src/components/user_table.rs:129 | opens /user/:user_id |  |
| lldap_app | Delete user | app/src/components/delete_user.rs | app/src/components/delete_user.rs:115 | opens the dialog Delete user? |  |
| lldap_app | Yes, I'm sure | app/src/components/delete_user.rs | app/src/components/delete_user.rs:162 | deleteUser | app/src/components/delete_user.rs::DeleteUser.handle_msg |
| lldap_app | Cancel | app/src/components/delete_user.rs | app/src/components/delete_user.rs:156 | closes the dialog |  |
| lldap_app | Submit | app/src/components/create_user.rs | app/src/components/create_user.rs:290 | createUser, then POST /auth/opaque/register/start and /finish when a password is given | app/src/components/create_user.rs::CreateUserForm.handle_msg |
| lldap_app | Modify password | app/src/components/user_details.rs | app/src/components/user_details.rs:221 | opens /user/:user_id/password |  |
| lldap_app | {group.display_name} | app/src/components/user_details.rs | app/src/components/user_details.rs:134 | opens /group/:group_id; for an administrator |  |
| lldap_app | Save changes | app/src/components/user_details_form.rs | app/src/components/user_details_form.rs:140 | updateUser | app/src/components/user_details_form.rs::UserDetailsForm.handle_msg |
| lldap_app | Add to group | app/src/components/add_user_to_group.rs | app/src/components/add_user_to_group.rs:191 | addUserToGroup | app/src/components/add_user_to_group.rs::AddUserToGroupComponent.handle_msg |
| lldap_app | Remove user from group | app/src/components/remove_user_from_group.rs | app/src/components/remove_user_from_group.rs:95 | removeUserFromGroup; on the user's and on the group's page | app/src/components/remove_user_from_group.rs::RemoveUserFromGroupComponent.handle_msg |
| lldap_app | Save changes | app/src/components/change_password.rs | app/src/components/change_password.rs:258 | POST /auth/opaque/login/start (not for an administrator), then /auth/opaque/register/start and /finish | app/src/components/change_password.rs::ChangePasswordForm.handle_msg |
| lldap_app | Back | app/src/components/change_password.rs | app/src/components/change_password.rs:262 | opens /user/:user_id |  |
| lldap_app | Create a group | app/src/components/app.rs | app/src/components/app.rs:238 | opens /groups/create |  |
| lldap_app | {group.display_name} | app/src/components/group_table.rs | app/src/components/group_table.rs:120 | opens /group/:group_id |  |
| lldap_app | Delete group | app/src/components/delete_group.rs | app/src/components/delete_group.rs:116 | opens the dialog Delete group? |  |
| lldap_app | Yes, I'm sure | app/src/components/delete_group.rs | app/src/components/delete_group.rs:162 | deleteGroup | app/src/components/delete_group.rs::DeleteGroup.handle_msg |
| lldap_app | Cancel | app/src/components/delete_group.rs | app/src/components/delete_group.rs:156 | closes the dialog |  |
| lldap_app | Submit | app/src/components/create_group.rs | app/src/components/create_group.rs:199 | createGroupWithDetails | app/src/components/create_group.rs::CreateGroupForm.handle_msg |
| lldap_app | {user_id} | app/src/components/group_details.rs | app/src/components/group_details.rs:115 | opens /user/:user_id |  |
| lldap_app | Save changes | app/src/components/group_details_form.rs | app/src/components/group_details_form.rs:144 | updateGroup | app/src/components/group_details_form.rs::GroupDetailsForm.handle_msg |
| lldap_app | Add to group | app/src/components/add_group_member.rs | app/src/components/add_group_member.rs:183 | addUserToGroup | app/src/components/add_group_member.rs::AddGroupMemberComponent.handle_msg |
| lldap_app | Create an attribute | app/src/components/user_schema_table.rs | app/src/components/user_schema_table.rs:193 | opens /user-attributes/create |  |
| lldap_app | Delete user attribute | app/src/components/delete_user_attribute.rs | app/src/components/delete_user_attribute.rs:115 | opens the dialog Delete user attribute? |  |
| lldap_app | Yes, I'm sure | app/src/components/delete_user_attribute.rs | app/src/components/delete_user_attribute.rs:161 | deleteUserAttribute | app/src/components/delete_user_attribute.rs::DeleteUserAttribute.handle_msg |
| lldap_app | Cancel | app/src/components/delete_user_attribute.rs | app/src/components/delete_user_attribute.rs:155 | closes the dialog |  |
| lldap_app | Submit | app/src/components/create_user_attribute.rs | app/src/components/create_user_attribute.rs:169 | addUserAttribute | app/src/components/create_user_attribute.rs::CreateUserAttributeForm.handle_msg |
| lldap_app | Create an attribute | app/src/components/group_schema_table.rs | app/src/components/group_schema_table.rs:193 | opens /group-attributes/create |  |
| lldap_app | Delete group attribute | app/src/components/delete_group_attribute.rs | app/src/components/delete_group_attribute.rs:115 | opens the dialog Delete group attribute? |  |
| lldap_app | Yes, I'm sure | app/src/components/delete_group_attribute.rs | app/src/components/delete_group_attribute.rs:161 | deleteGroupAttribute | app/src/components/delete_group_attribute.rs::DeleteGroupAttribute.handle_msg |
| lldap_app | Cancel | app/src/components/delete_group_attribute.rs | app/src/components/delete_group_attribute.rs:155 | closes the dialog |  |
| lldap_app | Submit | app/src/components/create_group_attribute.rs | app/src/components/create_group_attribute.rs:162 | addGroupAttribute | app/src/components/create_group_attribute.rs::CreateGroupAttributeForm.handle_msg |
| lldap_app | Add value | app/src/components/form/attribute_input.rs | app/src/components/form/attribute_input.rs:190 | adds an input to a list attribute, in the browser |  |
| lldap_app | remove a value | app/src/components/form/attribute_input.rs | app/src/components/form/attribute_input.rs:182 | removes an input of a list attribute, in the browser |  |
| lldap_app | Clear | app/src/components/form/file_input.rs | app/src/components/form/file_input.rs:200 | clears the chosen image, in the browser |  |
| lldap_app | GitHub, Discord and Twitter icons, GNU GPL | app/src/components/app.rs | app/src/components/app.rs:298 | opens an outside page |  |

### main

| module | symbol | how |
| --- | --- | --- |
| lldap | server/src/main.rs::main | binary; #[actix::main], dispatches the clap subcommand |
| lldap_app | app/src/lib.rs::run_app | exported to JavaScript with wasm_bindgen, called by app/static/main.js |
| lldap_migration_tool | migration-tool/src/main.rs::main | interactive binary |
| lldap_set_password | set-password/src/main.rs::main | command-line binary |
| . | scripts/bootstrap.sh::main | shell script, shipped in the image as /app/bootstrap.sh |
| . | docker-entrypoint.sh | entrypoint of the image, starts lldap with gosu |
| . | docker-entrypoint-rootless.sh | entrypoint of the rootless images |

### command

| name | module | handler | at |
| --- | --- | --- | --- |
| run | lldap | server/src/main.rs::run_server_command | server/src/cli.rs:92 |
| healthcheck | lldap | server/src/main.rs::run_healthcheck | server/src/cli.rs:95 |
| send_test_email | lldap | server/src/main.rs::send_test_email_command | server/src/cli.rs:98 |
| create_schema | lldap | server/src/main.rs::create_schema_command | server/src/cli.rs:101 |
| export_graphql_schema | lldap | crates/graphql-server/src/api.rs::export_schema | server/src/cli.rs:89 |

### scheduled

| module | what | symbol | at | every | started_at | runs_in |
| --- | --- | --- | --- | --- | --- | --- |
| lldap | token cleanup: expired refresh tokens, login tokens and password reset tokens | server/src/db_cleaner.rs::Scheduler.cleanup_db | server/src/main.rs:218 | hour (cron expression 0 0 * * * * *) | server/src/main.rs:219 |  |
|  | health check of the container |  | Dockerfile:98 |  |  | Docker |
|  | Dependabot updates of the GitHub Actions |  | .github/dependabot.yml:10 |  |  | Dependabot |

### event

| what | at | runs_in |
| --- | --- | --- |
| Rust workflow, on a push to main or a pull request opened, reopened or synchronized | .github/workflows/rust.yml:4 | Github Actions |
| Docker Static workflow, on a push to main or a pull request to main that touches more than docs and example_configs | .github/workflows/docker-build-static.yml:4 | Github Actions |
| Docker Static workflow, on a published release (with the release archives) | .github/workflows/docker-build-static.yml:10 | Github Actions |
| Docker Static workflow, started by hand | .github/workflows/docker-build-static.yml:19 | Github Actions |

### test

| module | what | at | runner | tests | scope |
| --- | --- | --- | --- | --- | --- |
| lldap |  | server/src/configuration.rs:688 | cargo test | 9 |  |
| lldap |  | server/src/database_string.rs:43 | cargo test | 1 |  |
| lldap |  | server/tests/graphql.rs:12 | cargo test | 2 | integration: starts the binary |
| lldap |  | server/tests/integrations.rs:11 | cargo test | 1 | integration: starts the binary |
| lldap |  | server/tests/ldap.rs:11 | cargo test | 2 | integration: starts the binary |
| lldap_app |  | app/src/infra/schema.rs:28 | cargo test | 1 |  |
| lldap_domain |  | crates/domain/src/types.rs:676 | cargo test | 2 |  |
| lldap_domain_handlers |  | crates/domain-handlers/src/handler.rs:196 | cargo test | 2 |  |
| lldap_graphql_server |  | crates/graphql-server/src/mutation/mod.rs:575 | cargo test | 7 |  |
| lldap_graphql_server |  | crates/graphql-server/src/query/mod.rs:198 | cargo test | 4 |  |
| lldap_ldap |  | crates/ldap/src/compare.rs:65 | cargo test | 5 |  |
| lldap_ldap |  | crates/ldap/src/core/group.rs:418 | cargo test | 8 |  |
| lldap_ldap |  | crates/ldap/src/core/user.rs:466 | cargo test | 9 |  |
| lldap_ldap |  | crates/ldap/src/core/utils.rs:513 | cargo test | 3 |  |
| lldap_ldap |  | crates/ldap/src/create.rs:301 | cargo test | 6 |  |
| lldap_ldap |  | crates/ldap/src/delete.rs:116 | cargo test | 8 |  |
| lldap_ldap |  | crates/ldap/src/handler.rs:423 | cargo test | 2 |  |
| lldap_ldap |  | crates/ldap/src/modify.rs:199 | cargo test | 7 |  |
| lldap_ldap |  | crates/ldap/src/password.rs:227 | cargo test | 10 |  |
| lldap_ldap |  | crates/ldap/src/search.rs:486 | cargo test | 22 |  |
| lldap_sql_backend_handler |  | crates/sql-backend-handler/src/sql_backend_handler.rs:166 | cargo test | 1 |  |
| lldap_sql_backend_handler |  | crates/sql-backend-handler/src/sql_group_backend_handler.rs:376 | cargo test | 12 |  |
| lldap_sql_backend_handler |  | crates/sql-backend-handler/src/sql_opaque_handler.rs:280 | cargo test | 3 |  |
| lldap_sql_backend_handler |  | crates/sql-backend-handler/src/sql_schema_backend_handler.rs:233 | cargo test | 5 |  |
| lldap_sql_backend_handler |  | crates/sql-backend-handler/src/sql_tables.rs:142 | cargo test | 8 |  |
| lldap_sql_backend_handler |  | crates/sql-backend-handler/src/sql_user_backend_handler.rs:493 | cargo test | 33 |  |
| lldap_validation |  | crates/validation/src/attributes.rs:18 | cargo test | 2 |  |
|  | start of the server on PostgreSQL, MariaDB and SQLite with a health check | .github/workflows/docker-build-static.yml:220 | workflow steps |  |  |
|  | move of the data from SQLite to PostgreSQL, MariaDB and MySQL, checked with ldapsearch | .github/workflows/docker-build-static.yml:337 | workflow steps |  |  |

## 10. Routes and their callers

| module | method | path | from | caller | handler | built_at | sent_at | address | note | page | field | document | through | also |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| lldap | POST | /auth/opaque/login/start | lldap_app | app/src/components/login.rs:76 | server/src/auth_service.rs::opaque_login_start | app/src/infra/api.rs:124 | app/src/infra/api.rs:46 |  |  |  |  |  |  |  |
| lldap | POST | /auth/opaque/login/start | lldap_app | app/src/components/change_password.rs:108 | server/src/auth_service.rs::opaque_login_start | app/src/infra/api.rs:124 | app/src/infra/api.rs:46 |  |  |  |  |  |  |  |
| lldap | POST | /auth/opaque/login/start | lldap_migration_tool | migration-tool/src/lldap.rs:143 | server/src/auth_service.rs::opaque_login_start |  |  |  |  |  |  |  |  |  |
| lldap | POST | /auth/opaque/login/finish | lldap_app | app/src/components/login.rs:101 | server/src/auth_service.rs::opaque_login_finish_handler | app/src/infra/api.rs:133 | app/src/infra/api.rs:46 |  |  |  |  |  |  |  |
| lldap | POST | /auth/opaque/login/finish | lldap_migration_tool | migration-tool/src/lldap.rs:160 | server/src/auth_service.rs::opaque_login_finish_handler |  |  |  |  |  |  |  |  |  |
| lldap | POST | /auth/simple/login | lldap_set_password | set-password/src/main.rs:50 | server/src/auth_service.rs::simple_login_handler |  |  |  |  |  |  |  |  |  |
| lldap | POST | /auth/simple/login | . | scripts/bootstrap.sh:100 | server/src/auth_service.rs::simple_login_handler |  |  |  |  |  |  |  |  |  |
| lldap | POST | /auth/simple/login | lldap (tests) | server/tests/common/auth.rs:9 | server/src/auth_service.rs::simple_login_handler |  |  |  |  |  |  |  |  |  |
| lldap | POST | /auth/simple/login | workflow | .github/workflows/docker-build-static.yml:351 | server/src/auth_service.rs::simple_login_handler |  |  |  |  |  |  |  |  |  |
| lldap | POST | /auth/simple/login | example for Home Assistant | example_configs/lldap-ha-auth.sh:39 | server/src/auth_service.rs::simple_login_handler |  |  |  |  |  |  |  |  |  |
| lldap | GET | /auth/refresh | lldap_app | app/src/components/login.rs:139 | server/src/auth_service.rs::get_refresh_handler | app/src/infra/api.rs:174 | app/src/infra/api.rs:46 |  |  |  |  |  |  |  |
| lldap | GET | /auth/logout | lldap_app | app/src/components/logout.rs:32 | server/src/auth_service.rs::get_logout_handler | app/src/infra/api.rs:185 | app/src/infra/api.rs:46 |  |  |  |  |  |  |  |
| lldap | POST | /auth/opaque/register/start | lldap_app | app/src/components/create_user.rs:187 | server/src/auth_service.rs::opaque_register_start_handler | app/src/infra/api.rs:154 | app/src/infra/api.rs:46 |  |  |  |  |  |  |  |
| lldap | POST | /auth/opaque/register/start | lldap_app | app/src/components/change_password.rs:146 | server/src/auth_service.rs::opaque_register_start_handler | app/src/infra/api.rs:154 | app/src/infra/api.rs:46 |  |  |  |  |  |  |  |
| lldap | POST | /auth/opaque/register/start | lldap_app | app/src/components/reset_password_step2.rs:80 | server/src/auth_service.rs::opaque_register_start_handler | app/src/infra/api.rs:154 | app/src/infra/api.rs:46 |  |  |  |  |  |  |  |
| lldap | POST | /auth/opaque/register/start | lldap_set_password | set-password/src/main.rs:82 | server/src/auth_service.rs::opaque_register_start_handler |  | set-password/src/main.rs:71 |  |  |  |  |  |  |  |
| lldap | POST | /auth/opaque/register/finish | lldap_app | app/src/components/create_user.rs:209 | server/src/auth_service.rs::opaque_register_finish_handler | app/src/infra/api.rs:165 | app/src/infra/api.rs:46 |  |  |  |  |  |  |  |
| lldap | POST | /auth/opaque/register/finish | lldap_app | app/src/components/change_password.rs:169 | server/src/auth_service.rs::opaque_register_finish_handler | app/src/infra/api.rs:165 | app/src/infra/api.rs:46 |  |  |  |  |  |  |  |
| lldap | POST | /auth/opaque/register/finish | lldap_app | app/src/components/reset_password_step2.rs:101 | server/src/auth_service.rs::opaque_register_finish_handler | app/src/infra/api.rs:165 | app/src/infra/api.rs:46 |  |  |  |  |  |  |  |
| lldap | POST | /auth/opaque/register/finish | lldap_set_password | set-password/src/main.rs:96 | server/src/auth_service.rs::opaque_register_finish_handler |  | set-password/src/main.rs:71 |  |  |  |  |  |  |  |
| lldap | POST | /auth/reset/step1/{user_id} | lldap_app | app/src/components/reset_password_step1.rs:48 | server/src/auth_service.rs::get_password_reset_step1_handler | app/src/infra/api.rs:195 | app/src/infra/api.rs:46 |  |  |  |  |  |  |  |
| lldap | GET | /auth/reset/step2/{token} | lldap_app | app/src/components/reset_password_step2.rs:135 | server/src/auth_service.rs::get_password_reset_step2_handler | app/src/infra/api.rs:209 | app/src/infra/api.rs:46 |  |  |  |  |  |  |  |
| lldap | GET | /settings | lldap_app | app/src/components/app.rs:80 | server/src/tcp_server.rs::get_settings | app/src/infra/api.rs:143 | app/src/infra/api.rs:46 |  |  |  |  |  |  |  |
| lldap | GET | /health | lldap | server/src/healthcheck.rs:190 | server/src/tcp_server.rs::http_config |  |  | http://{host}:{port}/health |  |  |  |  |  |  |
| lldap | GET | /api/graphql | lldap_migration_tool | migration-tool/src/lldap.rs:475 | server/src/graphql_server.rs::graphql_route |  |  |  | a probe of the address: it expects 401 |  |  |  |  |  |
| lldap | POST | /api/graphql | the GraphQL Playground page | server/src/graphql_server.rs:24 | server/src/graphql_server.rs::graphql_route |  |  |  |  |  |  |  |  |  |
| lldap | POST | /api/graphql | the GraphiQL page | server/src/graphql_server.rs:18 | server/src/graphql_server.rs::graphql_route |  |  |  |  |  |  |  |  |  |
| lldap | GET | /static/main.js | lldap_app | app/index.html:8 | server/src/tcp_server.rs::main_js_handler |  |  |  |  |  |  |  |  |  |
| lldap | GET | /static/main.js | lldap_app | app/index_local.html:8 | server/src/tcp_server.rs::main_js_handler |  |  |  |  |  |  |  |  |  |
| lldap | GET | /static/* | lldap_app | app/index.html:37 | server/src/tcp_server.rs::http_config |  |  | static/style.css |  |  |  |  |  |  |
| lldap | GET | /static/* | lldap_app | app/index_local.html:10 | server/src/tcp_server.rs::http_config |  |  | static/bootstrap-nightshade.min.css, and the other local libraries of lines 15 to 34 |  |  |  |  |  |  |
| lldap | GET | /static/fonts/* | lldap_app | app/static/fonts.css | server/src/tcp_server.rs::http_config |  |  | the local font files |  |  |  |  |  |  |
| lldap | GET | /pkg/* | lldap_app | app/static/main.js:1 | server/src/tcp_server.rs::http_config |  |  | /pkg/lldap_app.js |  |  |  |  |  |  |
| lldap | GET | /pkg/lldap_app_bg.wasm | lldap_app | app/static/main.js:4 | server/src/tcp_server.rs::wasm_handler |  |  |  | when the browser is AppleWebKit |  |  |  |  |  |
| lldap | GET | /pkg/lldap_app_bg.wasm.gz | lldap_app | app/static/main.js:6 | server/src/tcp_server.rs::wasm_handler_compressed |  |  |  |  |  |  |  |  |  |
| lldap | GET | /* | lldap | server/src/mail.rs:95 | server/src/tcp_server.rs::index |  |  | {http_url}/reset-password/step2/{token}, the link of the e-mail |  | /reset-password/step2/:token |  |  |  |  |
| lldap | GET | /* | . | scripts/bootstrap.sh:627 | server/src/tcp_server.rs::index |  |  | $LLDAP_URL, until it answers |  |  |  |  |  |  |
| lldap | POST | /api/graphql | lldap_app | app/src/components/user_table.rs:59 | crates/graphql-server/src/query/mod.rs::Query.users | app/src/infra/api.rs:112 | app/src/infra/api.rs:46 |  |  |  | Query.users | app/queries/list_users.graphql (ListUsersQuery) |  |  |
| lldap | POST | /api/graphql | lldap_app | app/src/components/add_group_member.rs:94 | crates/graphql-server/src/query/mod.rs::Query.users | app/src/infra/api.rs:112 | app/src/infra/api.rs:46 |  |  |  | Query.users | app/queries/list_users.graphql (ListUserNames) |  |  |
| lldap | POST | /api/graphql | lldap_app | app/src/components/user_details.rs:103 | crates/graphql-server/src/query/mod.rs::Query.user | app/src/infra/api.rs:112 | app/src/infra/api.rs:46 |  |  |  | Query.user and Query.schema | app/queries/get_user_details.graphql |  |  |
| lldap | POST | /api/graphql | lldap_app | app/src/components/avatar.rs:26 | crates/graphql-server/src/query/mod.rs::Query.user | app/src/infra/api.rs:112 | app/src/infra/api.rs:46 |  |  |  | Query.user and Query.schema | app/queries/get_user_details.graphql | app/src/infra/functional.rs:43 |  |
| lldap | POST | /api/graphql | lldap_app | app/src/components/group_table.rs:66 | crates/graphql-server/src/query/mod.rs::Query.groups | app/src/infra/api.rs:112 | app/src/infra/api.rs:46 |  |  |  | Query.groups | app/queries/get_group_list.graphql |  |  |
| lldap | POST | /api/graphql | lldap_app | app/src/components/add_user_to_group.rs:108 | crates/graphql-server/src/query/mod.rs::Query.groups | app/src/infra/api.rs:112 | app/src/infra/api.rs:46 |  |  |  | Query.groups | app/queries/get_group_list.graphql |  |  |
| lldap | POST | /api/graphql | lldap_app | app/src/components/group_details.rs:71 | crates/graphql-server/src/query/mod.rs::Query.group | app/src/infra/api.rs:112 | app/src/infra/api.rs:46 |  |  |  | Query.group and Query.schema | app/queries/get_group_details.graphql |  |  |
| lldap | POST | /api/graphql | lldap_app | app/src/components/create_user.rs:241 | crates/graphql-server/src/query/mod.rs::Query.schema | app/src/infra/api.rs:112 | app/src/infra/api.rs:46 |  |  |  | Query.schema | app/queries/get_user_attributes_schema.graphql |  |  |
| lldap | POST | /api/graphql | lldap_app | app/src/components/user_schema_table.rs:88 | crates/graphql-server/src/query/mod.rs::Query.schema | app/src/infra/api.rs:112 | app/src/infra/api.rs:46 |  |  |  | Query.schema | app/queries/get_user_attributes_schema.graphql |  |  |
| lldap | POST | /api/graphql | lldap_app | app/src/components/create_group.rs:161 | crates/graphql-server/src/query/mod.rs::Query.schema | app/src/infra/api.rs:112 | app/src/infra/api.rs:46 |  |  |  | Query.schema | app/queries/get_group_attributes_schema.graphql |  |  |
| lldap | POST | /api/graphql | lldap_app | app/src/components/group_schema_table.rs:90 | crates/graphql-server/src/query/mod.rs::Query.schema | app/src/infra/api.rs:112 | app/src/infra/api.rs:46 |  |  |  | Query.schema | app/queries/get_group_attributes_schema.graphql |  |  |
| lldap | POST | /api/graphql | lldap_app | app/src/components/create_user.rs:153 | crates/graphql-server/src/mutation/mod.rs::Mutation.create_user | app/src/infra/api.rs:112 | app/src/infra/api.rs:46 |  |  |  | Mutation.createUser | app/queries/create_user.graphql |  |  |
| lldap | POST | /api/graphql | lldap_app | app/src/components/create_group.rs:119 | crates/graphql-server/src/mutation/mod.rs::Mutation.create_group_with_details | app/src/infra/api.rs:112 | app/src/infra/api.rs:46 |  |  |  | Mutation.createGroupWithDetails | app/queries/create_group.graphql |  |  |
| lldap | POST | /api/graphql | lldap_app | app/src/components/user_details_form.rs:278 | crates/graphql-server/src/mutation/mod.rs::Mutation.update_user | app/src/infra/api.rs:112 | app/src/infra/api.rs:46 |  |  |  | Mutation.updateUser | app/queries/update_user.graphql |  |  |
| lldap | POST | /api/graphql | lldap_app | app/src/components/group_details_form.rs:263 | crates/graphql-server/src/mutation/mod.rs::Mutation.update_group | app/src/infra/api.rs:112 | app/src/infra/api.rs:46 |  |  |  | Mutation.updateGroup | app/queries/update_group.graphql |  |  |
| lldap | POST | /api/graphql | lldap_app | app/src/components/add_user_to_group.rs:121 | crates/graphql-server/src/mutation/mod.rs::Mutation.add_user_to_group | app/src/infra/api.rs:112 | app/src/infra/api.rs:46 |  |  |  | Mutation.addUserToGroup | app/queries/add_user_to_group.graphql |  |  |
| lldap | POST | /api/graphql | lldap_app | app/src/components/add_group_member.rs:107 | crates/graphql-server/src/mutation/mod.rs::Mutation.add_user_to_group | app/src/infra/api.rs:112 | app/src/infra/api.rs:46 |  |  |  | Mutation.addUserToGroup | app/queries/add_user_to_group.graphql |  |  |
| lldap | POST | /api/graphql | lldap_app | app/src/components/remove_user_from_group.rs:58 | crates/graphql-server/src/mutation/mod.rs::Mutation.remove_user_from_group | app/src/infra/api.rs:112 | app/src/infra/api.rs:46 |  |  |  | Mutation.removeUserFromGroup | app/queries/remove_user_from_group.graphql |  |  |
| lldap | POST | /api/graphql | lldap_app | app/src/components/delete_user.rs:50 | crates/graphql-server/src/mutation/mod.rs::Mutation.delete_user | app/src/infra/api.rs:112 | app/src/infra/api.rs:46 |  |  |  | Mutation.deleteUser | app/queries/delete_user.graphql |  |  |
| lldap | POST | /api/graphql | lldap_app | app/src/components/delete_group.rs:53 | crates/graphql-server/src/mutation/mod.rs::Mutation.delete_group | app/src/infra/api.rs:112 | app/src/infra/api.rs:46 |  |  |  | Mutation.deleteGroup | app/queries/delete_group.graphql |  |  |
| lldap | POST | /api/graphql | lldap_app | app/src/components/create_user_attribute.rs:84 | crates/graphql-server/src/mutation/mod.rs::Mutation.add_user_attribute | app/src/infra/api.rs:112 | app/src/infra/api.rs:46 |  |  |  | Mutation.addUserAttribute | app/queries/create_user_attribute.graphql |  |  |
| lldap | POST | /api/graphql | lldap_app | app/src/components/create_group_attribute.rs:79 | crates/graphql-server/src/mutation/mod.rs::Mutation.add_group_attribute | app/src/infra/api.rs:112 | app/src/infra/api.rs:46 |  |  |  | Mutation.addGroupAttribute | app/queries/create_group_attribute.graphql |  |  |
| lldap | POST | /api/graphql | lldap_app | app/src/components/delete_user_attribute.rs:50 | crates/graphql-server/src/mutation/mod.rs::Mutation.delete_user_attribute | app/src/infra/api.rs:112 | app/src/infra/api.rs:46 |  |  |  | Mutation.deleteUserAttribute | app/queries/delete_user_attribute.graphql |  |  |
| lldap | POST | /api/graphql | lldap_app | app/src/components/delete_group_attribute.rs:50 | crates/graphql-server/src/mutation/mod.rs::Mutation.delete_group_attribute | app/src/infra/api.rs:112 | app/src/infra/api.rs:46 |  |  |  | Mutation.deleteGroupAttribute | app/queries/delete_group_attribute.graphql |  |  |
| lldap | POST | /api/graphql | lldap_migration_tool | migration-tool/src/lldap.rs:348 | crates/graphql-server/src/query/mod.rs::Query.users |  | migration-tool/src/lldap.rs:47 |  |  |  | Query.users | migration-tool/queries/list_users.graphql |  |  |
| lldap | POST | /api/graphql | lldap_migration_tool | migration-tool/src/lldap.rs:357 | crates/graphql-server/src/query/mod.rs::Query.groups |  | migration-tool/src/lldap.rs:47 |  |  |  | Query.groups | migration-tool/queries/list_groups.graphql |  |  |
| lldap | POST | /api/graphql | lldap_migration_tool | migration-tool/src/lldap.rs:242 | crates/graphql-server/src/mutation/mod.rs::Mutation.create_user |  | migration-tool/src/lldap.rs:47 |  |  |  | Mutation.createUser | migration-tool/queries/create_user.graphql |  |  |
| lldap | POST | /api/graphql | lldap_migration_tool | migration-tool/src/lldap.rs:302 | crates/graphql-server/src/mutation/mod.rs::Mutation.create_group |  | migration-tool/src/lldap.rs:47 |  |  |  | Mutation.createGroup | migration-tool/queries/create_group.graphql |  |  |
| lldap | POST | /api/graphql | lldap_migration_tool | migration-tool/src/lldap.rs:406 | crates/graphql-server/src/mutation/mod.rs::Mutation.add_user_to_group |  | migration-tool/src/lldap.rs:47 |  |  |  | Mutation.addUserToGroup | migration-tool/queries/add_user_to_group.graphql |  |  |
| lldap | POST | /api/graphql | . | scripts/bootstrap.sh:118 | crates/graphql-server/src/query/mod.rs::Query.groups |  | scripts/bootstrap.sh:110 |  |  |  | Query.groups |  |  |  |
| lldap | POST | /api/graphql | . | scripts/bootstrap.sh:186 | crates/graphql-server/src/query/mod.rs::Query.user |  | scripts/bootstrap.sh:110 |  |  |  | Query.user |  |  |  |
| lldap | POST | /api/graphql | . | scripts/bootstrap.sh:263 | crates/graphql-server/src/query/mod.rs::Query.users |  | scripts/bootstrap.sh:110 |  |  |  | Query.users |  |  |  |
| lldap | POST | /api/graphql | . | scripts/bootstrap.sh:297 | crates/graphql-server/src/query/mod.rs::Query.schema |  | scripts/bootstrap.sh:110 |  |  |  | Query.schema |  |  |  |
| lldap | POST | /api/graphql | . | scripts/bootstrap.sh:334 | crates/graphql-server/src/query/mod.rs::Query.schema |  | scripts/bootstrap.sh:110 |  |  |  | Query.schema |  |  |  |
| lldap | POST | /api/graphql | . | scripts/bootstrap.sh:147 | crates/graphql-server/src/mutation/mod.rs::Mutation.create_group |  | scripts/bootstrap.sh:110 |  |  |  | Mutation.createGroup |  |  |  |
| lldap | POST | /api/graphql | . | scripts/bootstrap.sh:170 | crates/graphql-server/src/mutation/mod.rs::Mutation.delete_group |  | scripts/bootstrap.sh:110 |  |  |  | Mutation.deleteGroup |  |  |  |
| lldap | POST | /api/graphql | . | scripts/bootstrap.sh:226 | crates/graphql-server/src/mutation/mod.rs::Mutation.add_user_to_group |  | scripts/bootstrap.sh:110 |  |  |  | Mutation.addUserToGroup |  |  |  |
| lldap | POST | /api/graphql | . | scripts/bootstrap.sh:249 | crates/graphql-server/src/mutation/mod.rs::Mutation.remove_user_from_group |  | scripts/bootstrap.sh:110 |  |  |  | Mutation.removeUserFromGroup |  |  |  |
| lldap | POST | /api/graphql | . | scripts/bootstrap.sh:284 | crates/graphql-server/src/mutation/mod.rs::Mutation.delete_user |  | scripts/bootstrap.sh:110 |  |  |  | Mutation.deleteUser |  |  |  |
| lldap | POST | /api/graphql | . | scripts/bootstrap.sh:321 | crates/graphql-server/src/mutation/mod.rs::Mutation.add_group_attribute |  | scripts/bootstrap.sh:110 |  |  |  | Mutation.addGroupAttribute |  |  |  |
| lldap | POST | /api/graphql | . | scripts/bootstrap.sh:358 | crates/graphql-server/src/mutation/mod.rs::Mutation.add_user_attribute |  | scripts/bootstrap.sh:110 |  |  |  | Mutation.addUserAttribute |  |  |  |
| lldap | POST | /api/graphql | . | scripts/bootstrap.sh:380 | crates/graphql-server/src/mutation/mod.rs::Mutation.update_group |  | scripts/bootstrap.sh:392 |  |  |  | Mutation.updateGroup |  |  |  |
| lldap | POST | /api/graphql | . | scripts/bootstrap.sh:415 | crates/graphql-server/src/mutation/mod.rs::Mutation.update_user |  | scripts/bootstrap.sh:427 |  |  |  | Mutation.updateUser (custom attributes) |  |  |  |
| lldap | POST | /api/graphql | . | scripts/bootstrap.sh:555 | crates/graphql-server/src/mutation/mod.rs::Mutation.create_user |  | scripts/bootstrap.sh:110 |  |  |  | Mutation.createUser |  |  |  |
| lldap | POST | /api/graphql | . | scripts/bootstrap.sh:576 | crates/graphql-server/src/mutation/mod.rs::Mutation.update_user |  | scripts/bootstrap.sh:110 |  |  |  | Mutation.updateUser |  |  |  |
| lldap | POST | /api/graphql | lldap (tests) | server/tests/common/fixture.rs:99 | crates/graphql-server/src/mutation/mod.rs::Mutation.create_user |  | server/tests/common/graphql.rs:110 |  |  |  | Mutation.createUser | server/tests/queries/create_user.graphql |  |  |
| lldap | POST | /api/graphql | lldap (tests) | server/tests/common/fixture.rs:119 | crates/graphql-server/src/mutation/mod.rs::Mutation.create_group |  | server/tests/common/graphql.rs:110 |  |  |  | Mutation.createGroup | server/tests/queries/create_group.graphql |  |  |
| lldap | POST | /api/graphql | lldap (tests) | server/tests/common/fixture.rs:133 | crates/graphql-server/src/mutation/mod.rs::Mutation.delete_user |  | server/tests/common/graphql.rs:110 |  |  |  | Mutation.deleteUser | server/tests/queries/delete_user.graphql |  |  |
| lldap | POST | /api/graphql | lldap (tests) | server/tests/common/fixture.rs:144 | crates/graphql-server/src/mutation/mod.rs::Mutation.delete_group |  | server/tests/common/graphql.rs:110 |  |  |  | Mutation.deleteGroup | server/tests/queries/delete_group.graphql |  |  |
| lldap | POST | /api/graphql | lldap (tests) | server/tests/common/fixture.rs:157 | crates/graphql-server/src/mutation/mod.rs::Mutation.add_user_to_group |  | server/tests/common/graphql.rs:110 |  |  |  | Mutation.addUserToGroup | server/tests/queries/add_user_to_group.graphql |  |  |
| lldap | POST | /api/graphql | lldap (tests) | server/tests/graphql.rs:37 | crates/graphql-server/src/query/mod.rs::Query.users |  | server/tests/common/graphql.rs:110 |  |  |  | Query.users | server/tests/queries/list_users.graphql |  |  |
| lldap | POST | /api/graphql | lldap (tests) | server/tests/graphql.rs:57 | crates/graphql-server/src/query/mod.rs::Query.user |  | server/tests/common/graphql.rs:110 |  |  |  | Query.user | server/tests/queries/get_user_details.graphql |  |  |
| lldap | POST | /api/graphql | workflow | .github/workflows/docker-build-static.yml:353 | crates/graphql-server/src/mutation/mod.rs::Mutation.create_user |  |  |  |  |  | Mutation.createUser |  |  |  |
| lldap | POST | /api/graphql | example for Home Assistant | example_configs/lldap-ha-auth.sh:50 | crates/graphql-server/src/query/mod.rs::Query.user |  |  |  |  |  | Query.user |  |  |  |
| lldap_ldap | LDAP | SearchRequest (root DSE) | lldap | server/src/healthcheck.rs:30 | crates/ldap/src/handler.rs::LdapHandler.do_search_or_dse |  |  |  |  |  |  |  |  |  |
| lldap_ldap | LDAP | BindRequest | lldap (tests) | server/tests/ldap.rs:32 | crates/ldap/src/handler.rs::LdapHandler.do_bind |  |  |  |  |  |  |  |  |  |
| lldap_ldap | LDAP | SearchRequest | lldap (tests) | server/tests/ldap.rs:37 | crates/ldap/src/handler.rs::LdapHandler.do_search_or_dse |  |  |  |  |  |  |  |  |  |
| lldap_ldap | LDAP | BindRequest | lldap (tests) | server/tests/ldap.rs:79 | crates/ldap/src/handler.rs::LdapHandler.do_bind |  |  |  |  |  |  |  |  |  |
| lldap_ldap | LDAP | SearchRequest | lldap (tests) | server/tests/ldap.rs:86 | crates/ldap/src/handler.rs::LdapHandler.do_search_or_dse |  |  |  |  |  |  |  |  |  |
| lldap_ldap | LDAP | BindRequest | lldap (tests) | server/tests/integrations.rs:31 | crates/ldap/src/handler.rs::LdapHandler.do_bind |  |  |  |  |  |  |  |  |  |
| lldap_ldap | LDAP | SearchRequest | lldap (tests) | server/tests/integrations.rs:37 | crates/ldap/src/handler.rs::LdapHandler.do_search_or_dse |  |  |  |  |  |  |  |  |  |
| lldap_ldap | LDAP | BindRequest and SearchRequest | workflow (ldapsearch) | .github/workflows/docker-build-static.yml:358 | crates/ldap/src/handler.rs::LdapHandler.handle_ldap_message |  |  |  |  |  |  |  |  |  |
| lldap_ldap | LDAP | BindRequest and SearchRequest | workflow (ldapsearch) | .github/workflows/docker-build-static.yml:455 | crates/ldap/src/handler.rs::LdapHandler.handle_ldap_message |  |  |  |  |  |  |  |  | lines 457 and 459, on the other engines |

## 11. Calls to external services

| from | to | what | caller | also |
| --- | --- | --- | --- | --- |
|  | SMTP server | password reset e-mail or test e-mail, over SMTP with TLS, STARTTLS or no encryption | server/src/mail.rs:62 |  |
|  | sqlite | connection at database_url through SeaORM; postgresql and mysql by the scheme of the address | server/src/main.rs:117 |  |
|  | Source LDAP server | try of the address the person types | migration-tool/src/ldap.rs:71 |  |
|  | Source LDAP server | connection | migration-tool/src/ldap.rs:428 |  |
|  | Source LDAP server | simple bind | migration-tool/src/ldap.rs:133 |  |
|  | Source LDAP server | search of the organizational units | migration-tool/src/ldap.rs:218 |  |
|  | Source LDAP server | search of the users | migration-tool/src/ldap.rs:292 |  |
|  | Source LDAP server | search of the groups | migration-tool/src/ldap.rs:404 |  |
|  | gravatar | GET of an avatar; the address is built at line 521 | scripts/bootstrap.sh:531 | any avatar_url of a user's file |
|  | wsrv.nl | GET of an avatar converted to JPEG; the address is built at line 529 | scripts/bootstrap.sh:531 |  |
| the browser | jsDelivr | bootstrap-dark-5 1.1.3 stylesheet | app/index.html:10 |  |
| the browser | jsDelivr | bootstrap 5.1.1 script | app/index.html:16 |  |
| the browser | jsDelivr | bootstrap-dark-5 1.1.3 darkmode script | app/index.html:20 |  |
| the browser | jsDelivr | bootstrap-icons 1.5.0 stylesheet | app/index.html:25 |  |
| the browser | cdnjs | font-awesome 4.7.0 stylesheet | app/index.html:30 |  |
| the browser | Google Fonts | Bebas Neue font | app/index.html:34 |  |
|  | jsDelivr | the files of app/static/libraries.txt, at the build of the image; cdnjs for the last one | Dockerfile:87 |  |
|  | Google Fonts | the files of app/static/fonts/fonts.txt, at the build of the image; jsDelivr for the first one | Dockerfile:88 |  |
|  | github | the gosu program, at the build of the image | Dockerfile:57 |  |
|  | jsDelivr | the web libraries of libraries.txt, at the build of the published image; cdnjs for the last one | .github/workflows/Dockerfile.ci.alpine-base:61 |  |
|  | cdnjs | font-awesome from libraries.txt, at the build of the published image | .github/workflows/Dockerfile.ci.alpine-base:61 |  |
|  | Google Fonts | the font files of fonts.txt, at the build of the published image; jsDelivr for the first one | .github/workflows/Dockerfile.ci.alpine-base:62 |  |
|  | jsDelivr | the web libraries of libraries.txt, at the build of the published image; cdnjs for the last one | .github/workflows/Dockerfile.ci.debian-base:62 |  |
|  | cdnjs | font-awesome from libraries.txt, at the build of the published image | .github/workflows/Dockerfile.ci.debian-base:62 |  |
|  | Google Fonts | the font files of fonts.txt, at the build of the published image; jsDelivr for the first one | .github/workflows/Dockerfile.ci.debian-base:63 |  |
|  | jsDelivr | the web libraries of libraries.txt, when packing release archives | .github/workflows/docker-build-static.yml:726 |  |
|  | cdnjs | font-awesome from libraries.txt, when packing release archives | .github/workflows/docker-build-static.yml:726 |  |
|  | Google Fonts | the font files of fonts.txt, when packing release archives; jsDelivr for the first one | .github/workflows/docker-build-static.yml:727 |  |
|  | musl.cc | cross compilers, at the build of the build image | .github/workflows/Dockerfile.dev:24 |  |
|  | docker-hub | build and push of the lldap/rust-dev build image | Makefile:2 |  |
|  | docker-hub | login and push of nitnelave/lldap and lldap/lldap | .github/workflows/docker-build-static.yml:625 |  |
|  | GitHub Container Registry | login and push of ghcr.io/lldap/lldap | .github/workflows/docker-build-static.yml:632 |  |
|  | github | upload of the three release archives | .github/workflows/docker-build-static.yml:759 |  |
|  | codecov | upload of lcov.info | .github/workflows/rust.yml:111 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| database/users | SQL table (SeaORM entity) | crates/domain-model/src/model/users.rs:12, crates/sql-backend-handler/src/sql_migrations.rs:16 | entità | crates/sql-backend-handler/src/sql_user_backend_handler.rs::SqlBackendHandler.create_user, crates/sql-backend-handler/src/sql_user_backend_handler.rs::SqlBackendHandler.update_user_with_transaction, crates/sql-backend-handler/src/sql_user_backend_handler.rs::SqlBackendHandler.delete_user, crates/sql-backend-handler/src/sql_opaque_handler.rs::SqlBackendHandler.registration_finish | crates/sql-backend-handler/src/sql_user_backend_handler.rs::SqlBackendHandler.list_users, crates/sql-backend-handler/src/sql_user_backend_handler.rs::SqlBackendHandler.get_user_details, crates/sql-backend-handler/src/sql_user_backend_handler.rs::SqlBackendHandler.get_user_groups, crates/sql-backend-handler/src/sql_opaque_handler.rs::SqlBackendHandler.get_password_file_for_user, server/src/sql_tcp_backend_handler.rs::SqlBackendHandler.start_password_reset |
| database/groups | SQL table (SeaORM entity) | crates/domain-model/src/model/groups.rs:9 | entità | crates/sql-backend-handler/src/sql_group_backend_handler.rs::SqlBackendHandler.create_group, crates/sql-backend-handler/src/sql_group_backend_handler.rs::SqlBackendHandler.update_group_with_transaction, crates/sql-backend-handler/src/sql_group_backend_handler.rs::SqlBackendHandler.delete_group, crates/sql-backend-handler/src/sql_user_backend_handler.rs::SqlBackendHandler.add_user_to_group, crates/sql-backend-handler/src/sql_user_backend_handler.rs::SqlBackendHandler.remove_user_from_group | crates/sql-backend-handler/src/sql_group_backend_handler.rs::SqlBackendHandler.list_groups, crates/sql-backend-handler/src/sql_group_backend_handler.rs::SqlBackendHandler.get_group_details, crates/sql-backend-handler/src/sql_user_backend_handler.rs::SqlBackendHandler.get_user_groups, crates/sql-backend-handler/src/sql_user_backend_handler.rs::SqlBackendHandler.list_users |
| database/memberships | SQL table (SeaORM entity), removed by cascade with its user or group | crates/domain-model/src/model/memberships.rs:9 | entità | crates/sql-backend-handler/src/sql_user_backend_handler.rs::SqlBackendHandler.add_user_to_group, crates/sql-backend-handler/src/sql_user_backend_handler.rs::SqlBackendHandler.remove_user_from_group, crates/sql-backend-handler/src/sql_migrations.rs::migrate_to_v8 | crates/sql-backend-handler/src/sql_user_backend_handler.rs::SqlBackendHandler.list_users, crates/sql-backend-handler/src/sql_user_backend_handler.rs::SqlBackendHandler.get_user_groups, crates/sql-backend-handler/src/sql_group_backend_handler.rs::SqlBackendHandler.list_groups |
| database/user_attributes | SQL table (SeaORM entity) | crates/domain-model/src/model/user_attributes.rs:7 | entità | crates/sql-backend-handler/src/sql_user_backend_handler.rs::SqlBackendHandler.create_user, crates/sql-backend-handler/src/sql_user_backend_handler.rs::SqlBackendHandler.update_user_with_transaction, crates/sql-backend-handler/src/sql_migrations.rs::migrate_to_v5 | crates/sql-backend-handler/src/sql_user_backend_handler.rs::SqlBackendHandler.list_users, crates/sql-backend-handler/src/sql_user_backend_handler.rs::SqlBackendHandler.get_user_details |
| database/group_attributes | SQL table (SeaORM entity) | crates/domain-model/src/model/group_attributes.rs:7 | entità | crates/sql-backend-handler/src/sql_group_backend_handler.rs::SqlBackendHandler.create_group, crates/sql-backend-handler/src/sql_group_backend_handler.rs::SqlBackendHandler.update_group_with_transaction | crates/sql-backend-handler/src/sql_group_backend_handler.rs::SqlBackendHandler.list_groups, crates/sql-backend-handler/src/sql_group_backend_handler.rs::SqlBackendHandler.get_group_details |
| database/user_attribute_schema | SQL table (SeaORM entity) | crates/domain-model/src/model/user_attribute_schema.rs:10 | entità | crates/sql-backend-handler/src/sql_schema_backend_handler.rs::SqlBackendHandler.add_user_attribute, crates/sql-backend-handler/src/sql_schema_backend_handler.rs::SqlBackendHandler.delete_user_attribute, crates/sql-backend-handler/src/sql_migrations.rs::migrate_to_v5 | crates/sql-backend-handler/src/sql_schema_backend_handler.rs::SqlBackendHandler.get_user_attributes |
| database/group_attribute_schema | SQL table (SeaORM entity) | crates/domain-model/src/model/group_attribute_schema.rs:10 | entità | crates/sql-backend-handler/src/sql_schema_backend_handler.rs::SqlBackendHandler.add_group_attribute, crates/sql-backend-handler/src/sql_schema_backend_handler.rs::SqlBackendHandler.delete_group_attribute | crates/sql-backend-handler/src/sql_schema_backend_handler.rs::SqlBackendHandler.get_group_attributes |
| database/user_object_classes | SQL table (SeaORM entity) | crates/domain-model/src/model/user_object_classes.rs:7 | entità | crates/sql-backend-handler/src/sql_schema_backend_handler.rs::SqlBackendHandler.add_user_object_class, crates/sql-backend-handler/src/sql_schema_backend_handler.rs::SqlBackendHandler.delete_user_object_class | crates/sql-backend-handler/src/sql_schema_backend_handler.rs::SqlBackendHandler.get_user_object_classes |
| database/group_object_classes | SQL table (SeaORM entity) | crates/domain-model/src/model/group_object_classes.rs:7 | entità | crates/sql-backend-handler/src/sql_schema_backend_handler.rs::SqlBackendHandler.add_group_object_class, crates/sql-backend-handler/src/sql_schema_backend_handler.rs::SqlBackendHandler.delete_group_object_class | crates/sql-backend-handler/src/sql_schema_backend_handler.rs::SqlBackendHandler.get_group_object_classes |
| database/jwt_refresh_storage | SQL table (SeaORM entity), hash of the refresh token | crates/domain-model/src/model/jwt_refresh_storage.rs:9, server/src/jwt_sql_tables.rs:43 | entità | server/src/sql_tcp_backend_handler.rs::SqlBackendHandler.create_refresh_token, server/src/sql_tcp_backend_handler.rs::SqlBackendHandler.delete_refresh_token, server/src/db_cleaner.rs::Scheduler.cleanup_db | server/src/sql_tcp_backend_handler.rs::SqlBackendHandler.check_token |
| database/jwt_storage | SQL table (SeaORM entity), hash of the signed token and refused flag | crates/domain-model/src/model/jwt_storage.rs:9, server/src/jwt_sql_tables.rs:76 | entità | server/src/sql_tcp_backend_handler.rs::SqlBackendHandler.register_jwt, server/src/sql_tcp_backend_handler.rs::SqlBackendHandler.blacklist_jwts, server/src/db_cleaner.rs::Scheduler.cleanup_db | server/src/sql_tcp_backend_handler.rs::SqlBackendHandler.get_jwt_blacklist, server/src/sql_tcp_backend_handler.rs::SqlBackendHandler.blacklist_jwts |
| database/password_reset_tokens | SQL table (SeaORM entity) | crates/domain-model/src/model/password_reset_tokens.rs:9, server/src/jwt_sql_tables.rs:115 | entità | server/src/sql_tcp_backend_handler.rs::SqlBackendHandler.start_password_reset, server/src/sql_tcp_backend_handler.rs::SqlBackendHandler.delete_password_reset_token, server/src/db_cleaner.rs::Scheduler.cleanup_db | server/src/sql_tcp_backend_handler.rs::SqlBackendHandler.get_user_id_for_password_reset_token |
| database/metadata | SQL table of one row | crates/sql-backend-handler/src/sql_migrations.rs:108, crates/sql-backend-handler/src/sql_migrations.rs:381 | entità | crates/sql-backend-handler/src/sql_migrations.rs::upgrade_to_v1, crates/sql-backend-handler/src/sql_migrations.rs::migrate_from_version, crates/sql-backend-handler/src/sql_tables.rs::set_private_key_info | crates/sql-backend-handler/src/sql_migrations.rs::get_schema_version, crates/sql-backend-handler/src/sql_tables.rs::get_private_key_info |
| memory/jwt_blacklist | in-memory set of the hashes of refused tokens, filled from jwt_storage at start | server/src/tcp_server.rs:174 | entità | server/src/tcp_server.rs::build_tcp_server, server/src/auth_service.rs::get_logout | server/src/auth_service.rs::check_if_token_is_valid |
| cookies/token | browser cookie, HTTP only, one day (five minutes and path auth after a reset) | server/src/auth_service.rs:376 | entità | server/src/auth_service.rs::get_login_successful_response, server/src/auth_service.rs::get_refresh, server/src/auth_service.rs::get_password_reset_step2, server/src/auth_service.rs::get_logout | server/src/auth_service.rs::CookieToHeaderTranslator.call |
| cookies/refresh_token | browser cookie, HTTP only, path auth, thirty days | server/src/auth_service.rs:384 | entità | server/src/auth_service.rs::get_login_successful_response, server/src/auth_service.rs::get_logout | server/src/auth_service.rs::get_refresh_token |
| cookies/user_id | browser cookie, readable by the page | app/src/infra/api.rs:83 | entità | app/src/infra/api.rs::set_cookies_from_jwt, app/src/components/logout.rs::LogoutButton.handle_msg | app/src/components/app.rs::App.create |
| cookies/is_admin | browser cookie, readable by the page; a logout does not remove it | app/src/infra/api.rs:84 | entità | app/src/infra/api.rs::set_cookies_from_jwt | app/src/components/app.rs::App.create |
| filesystem/lldap_config.toml | TOML file of settings | server/src/cli.rs:111 | filesystem | docker-entrypoint.sh, docker-entrypoint-rootless.sh | server/src/configuration.rs::init |
| filesystem/server_key | private OPAQUE key of the server | server/src/configuration.rs:138 | filesystem | server/src/configuration.rs::write_to_readonly_file | server/src/configuration.rs::get_server_setup |
| filesystem/cert.pem and key.pem | certificate and private key of LDAPS | server/src/configuration.rs:74, server/src/configuration.rs:76 | filesystem |  | server/src/ldap_server.rs::get_tls_acceptor, server/src/healthcheck.rs::get_tls_connector |
| filesystem/assets_path | folder of the front-end files | server/src/configuration.rs:144 | filesystem | app/build.sh | server/src/tcp_server.rs::index, server/src/tcp_server.rs::main_js_handler, server/src/tcp_server.rs::wasm_handler, server/src/tcp_server.rs::wasm_handler_compressed, server/src/tcp_server.rs::http_config |
| filesystem/users.db | SQLite database file, the default database_url | server/src/configuration.rs:130, lldap_config.docker_template.toml:104 | filesystem | server/src/main.rs::setup_sql_tables | server/src/main.rs::setup_sql_tables, scripts/sqlite_dump_commands.sh |
| filesystem/bootstrap | folders of JSON files: user-configs, group-configs, user-schemas, group-schemas | scripts/bootstrap.sh:9 | filesystem |  | scripts/bootstrap.sh::main |
| filesystem/schema.graphql | exported GraphQL schema, committed | export_schema.sh:5 | filesystem | crates/graphql-server/src/api.rs::export_schema | app/src/components/user_table.rs::ListUsersQuery, migration-tool/src/lldap.rs::CreateUser, server/tests/common/graphql.rs::CreateUser |

## 13. Configuration

| kind | declared_in | key | env | reads |
| --- | --- | --- | --- | --- |
|  | server/src/cli.rs:112 | config_file | LLDAP_CONFIG_FILE | server/src/configuration.rs:650 |
|  | server/src/configuration.rs:137 | verbose | LLDAP_VERBOSE | server/src/tcp_server.rs:217, server/src/logging.rs:40 |
|  | server/src/configuration.rs:109 | ldap_host | LLDAP_LDAP_HOST | server/src/ldap_server.rs:162 |
|  | server/src/configuration.rs:111 | ldap_port | LLDAP_LDAP_PORT | server/src/ldap_server.rs:162 |
|  | server/src/configuration.rs:113 | http_host | LLDAP_HTTP_HOST | server/src/tcp_server.rs:228 |
|  | server/src/configuration.rs:115 | http_port | LLDAP_HTTP_PORT | server/src/tcp_server.rs:228 |
|  | server/src/configuration.rs:151 | http_url | LLDAP_HTTP_URL | server/src/tcp_server.rs:214 |
|  | server/src/configuration.rs:117 | jwt_secret | LLDAP_JWT_SECRET | server/src/tcp_server.rs:209, server/src/configuration.rs:670 |
|  | server/src/configuration.rs:119 | ldap_base_dn | LLDAP_LDAP_BASE_DN | server/src/ldap_server.rs:133 |
|  | server/src/configuration.rs:121 | ldap_user_dn | LLDAP_LDAP_USER_DN | server/src/main.rs:63 |
|  | server/src/configuration.rs:123 | ldap_user_email | LLDAP_LDAP_USER_EMAIL | server/src/main.rs:64 |
|  | server/src/configuration.rs:125 | ldap_user_pass | LLDAP_LDAP_USER_PASS | server/src/main.rs:52, server/src/main.rs:192 |
|  | server/src/configuration.rs:127 | force_ldap_user_pass_reset | LLDAP_FORCE_LDAP_USER_PASS_RESET | server/src/main.rs:179 |
|  | server/src/configuration.rs:129 | force_update_private_key | LLDAP_FORCE_UPDATE_PRIVATE_KEY | server/src/main.rs:134 |
|  | server/src/configuration.rs:131, lldap_config.docker_template.toml:104 | database_url | LLDAP_DATABASE_URL | server/src/main.rs:132, server/src/main.rs:293 |
|  | server/src/configuration.rs:133 | ignored_user_attributes | LLDAP_IGNORED_USER_ATTRIBUTES | server/src/ldap_server.rs:134 |
|  | server/src/configuration.rs:135 | ignored_group_attributes | LLDAP_IGNORED_GROUP_ATTRIBUTES | server/src/ldap_server.rs:135 |
|  | server/src/configuration.rs:139, server/src/cli.rs:130 | key_file | LLDAP_KEY_FILE, or LLDAP_SERVER_KEY_FILE through the command line | server/src/configuration.rs:661 |
|  | server/src/configuration.rs:143, server/src/cli.rs:135, lldap_config.docker_template.toml:120 | key_seed | LLDAP_KEY_SEED, or LLDAP_SERVER_KEY_SEED through the command line | server/src/configuration.rs:663 |
|  | server/src/configuration.rs:145 | assets_path | LLDAP_ASSETS_PATH | server/src/tcp_server.rs:215 |
|  | server/src/configuration.rs:147, server/src/cli.rs:226 | smtp_options | LLDAP_SMTP_OPTIONS__*: ENABLE_PASSWORD_RESET, FROM, REPLY_TO (TO on the command line), SERVER, PORT, USER, PASSWORD, SMTP_ENCRYPTION, TLS_REQUIRED (deprecated) | server/src/tcp_server.rs:216, server/src/mail.rs:45 |
|  | server/src/configuration.rs:149, server/src/cli.rs:197 | ldaps_options | LLDAP_LDAPS_OPTIONS__*: ENABLED, PORT, CERT_FILE, KEY_FILE | server/src/ldap_server.rs:164, server/src/healthcheck.rs:161 |
|  | server/src/configuration.rs:157, server/src/cli.rs:272 | healthcheck_options | LLDAP_HEALTHCHECK_OPTIONS__*: HTTP_HOST, LDAP_HOST | server/src/main.rs:261, server/src/main.rs:269 |
|  | server/src/cli.rs:188 | to | LLDAP_TEST_EMAIL_TO | server/src/main.rs:240 |
| environment variable of tracing-subscriber (EnvFilter::try_from_default_env) |  | RUST_LOG |  | server/src/logging.rs:39 |
| environment variable |  | LLDAP_RAW_LOG |  | server/src/logging.rs:49 |
| environment variable | scripts/bootstrap.sh:717 | LLDAP_USER_PASSWORD |  | set-password/src/main.rs:108 |
| environment variable of the bootstrap script | scripts/bootstrap.sh:6 | LLDAP_URL |  | scripts/bootstrap.sh:111 |
| environment variables of the bootstrap script | scripts/bootstrap.sh:7, scripts/bootstrap.sh:8 | LLDAP_ADMIN_USERNAME, LLDAP_ADMIN_PASSWORD |  | scripts/bootstrap.sh:632 |
| environment variables of the bootstrap script | scripts/bootstrap.sh:9 | USER_SCHEMAS_DIR, GROUP_SCHEMAS_DIR, USER_CONFIGS_DIR, GROUP_CONFIGS_DIR |  | scripts/bootstrap.sh:609 |
| environment variable of the bootstrap script | scripts/bootstrap.sh:13 | LLDAP_SET_PASSWORD_PATH |  | scripts/bootstrap.sh:717 |
| environment variables of the bootstrap script | scripts/bootstrap.sh:14 | DO_CLEANUP, DO_CLEANUP_USERS, DO_CLEANUP_GROUP_MEMBERSHIP, DO_CLEANUP_GROUPS |  | scripts/bootstrap.sh:689, scripts/bootstrap.sh:744, scripts/bootstrap.sh:761 |
| environment variables of the container entrypoint | .github/workflows/Dockerfile.ci.alpine-base:67, .github/workflows/Dockerfile.ci.alpine-base:68 | UID, GID |  | docker-entrypoint.sh:25, docker-entrypoint.sh:26, docker-entrypoint.sh:31 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | shell | runner | scope | before | needs | note | in_daodan | from_docs | also_in | evidence | port | port_in | ports | surface | configured_in | targets | whole_system | interactive | env |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | . |  |  | . | cargo, +${{steps.toolchain.outputs.name}}, test, --verbose, --workspace | ci | dichiarato | .github/workflows/rust.yml:47 | test --verbose --workspace | Runs every unit and integration test of the sixteen crates. | yes | cargo test | integration | `[{"root": ".", "argv": ["cargo", "+${{steps.toolchain.outputs.name}}", "build", "--verbose", "--workspace"], "declared_in": ".github/workflows/rust.yml:45"}]` | `{"tools": [{"name": "Rust 1.91.0", "at": ".github/workflows/rust.yml:40"}]}` | The integration tests of the server start its binary on ports 3890 and 17170. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | . |  |  | . | cargo, llvm-cov, --workspace, --no-report | ci | dichiarato | .github/workflows/rust.yml:107 | cargo llvm-cov  --workspace --no-report | Runs every test of the workspace with coverage. |  | cargo llvm-cov | integration | `[{"root": ".", "argv": ["rustup", "toolchain", "install", "nightly", "--component", "llvm-tools-preview", "&&", "rustup", "component", "add", "llvm-tools-preview", "--toolchain", "stable-x86_64-unknown-linux-gnu"], "declared_in": ".github/workflows/rust.yml:100"}]` | `{"tools": [{"name": "cargo-llvm-cov", "at": ".github/workflows/rust.yml:102"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | . |  |  | . | cargo, test, --workspace | project | dichiarato | .github/copilot-instructions.md:18 | cargo test --workspace | Runs every test of the workspace, as a developer does. |  | cargo test | integration |  |  |  | not measured | yes | docs/nix-development.md:24, flake.nix:98 |  |  |  |  |  |  |  |  |  |  |
| tests | lldap |  |  | . | cargo, test, -p, lldap | convention | dichiarato | server/Cargo.toml:2 | name = "lldap" | Runs the ten unit tests of the server and its five integration tests, which start the binary and call it over HTTP and LDAP. |  | cargo test | integration |  | `{"tools": [{"name": "a Unix system (the fixture uses nix and /dev/null)", "at": "server/Cargo.toml:145"}]}` | The fixture sets the database address, the secrets and the administrator's password itself; the tests run one at a time (file_serial). | not measured |  |  | server/tests/ldap.rs:11, server/src/configuration.rs:688 | 17170 | server/tests/common/env.rs:22 |  |  |  |  |  |  |  |
| tests | lldap_app |  |  | . | cargo, test, -p, lldap_app | convention | dichiarato | app/Cargo.toml:2 | name = "lldap_app" | Runs the one unit test of the interface, on the host target. |  | cargo test | unit |  |  |  | not measured |  |  | app/src/infra/schema.rs:28 |  |  |  |  |  |  |  |  |  |
| tests | lldap_domain |  |  | . | cargo, test, -p, lldap_domain | convention | dichiarato | crates/domain/Cargo.toml:2 | name = "lldap_domain" | Runs the two unit tests of the domain types. |  | cargo test | unit |  |  |  | not measured |  |  | crates/domain/src/types.rs:676 |  |  |  |  |  |  |  |  |  |
| tests | lldap_domain_handlers |  |  | . | cargo, test, -p, lldap_domain_handlers | convention | dichiarato | crates/domain-handlers/Cargo.toml:2 | name = "lldap_domain_handlers" | Runs the two unit tests of the handler traits. |  | cargo test | unit |  |  |  | not measured |  |  | crates/domain-handlers/src/handler.rs:196 |  |  |  |  |  |  |  |  |  |
| tests | lldap_graphql_server |  |  | . | cargo, test, -p, lldap_graphql_server | convention | dichiarato | crates/graphql-server/Cargo.toml:2 | name = "lldap_graphql_server" | Runs the eleven unit tests of the GraphQL schema, on a mocked backend. |  | cargo test | unit |  |  |  | not measured |  |  | crates/graphql-server/src/mutation/mod.rs:575, crates/graphql-server/src/query/mod.rs:198 |  |  |  |  |  |  |  |  |  |
| tests | lldap_ldap |  |  | . | cargo, test, -p, lldap_ldap | convention | dichiarato | crates/ldap/Cargo.toml:2 | name = "lldap_ldap" | Runs the unit tests of the LDAP operations, on a mocked backend. |  | cargo test | unit |  |  |  | not measured |  |  | crates/ldap/src/search.rs:486, crates/ldap/src/password.rs:227 |  |  |  |  |  |  |  |  |  |
| tests | lldap_sql_backend_handler |  |  | . | cargo, test, -p, lldap_sql_backend_handler | convention | dichiarato | crates/sql-backend-handler/Cargo.toml:2 | name = "lldap_sql_backend_handler" | Runs the tests of the SQL backend, on a SQLite database in memory. |  | cargo test | integration |  |  |  | not measured |  |  | crates/sql-backend-handler/src/sql_user_backend_handler.rs:493, crates/sql-backend-handler/src/sql_backend_handler.rs:166 |  |  |  |  |  |  |  |  |  |
| tests | lldap_validation |  |  | . | cargo, test, -p, lldap_validation | convention | dichiarato | crates/validation/Cargo.toml:2 | name = "lldap_validation" | Runs the two unit tests of the attribute name rules. |  | cargo test | unit |  |  |  | not measured |  |  | crates/validation/src/attributes.rs:18 |  |  |  |  |  |  |  |  |  |
| tests | lldap |  |  | . | bin/lldap, healthcheck | ci | dichiarato | .github/workflows/docker-build-static.yml:224 | bin/lldap healthcheck | Checks that the server started on each database engine answers over LDAP and HTTP. |  | lldap healthcheck | integration | `[{"root": ".", "argv": ["bin/lldap", "run", "&"], "declared_in": ".github/workflows/docker-build-static.yml:222"}, {"root": ".", "argv": ["sleep", "10s"], "declared_in": ".github/workflows/docker-build-static.yml:223"}]` | `{"services": [{"name": "mariadb", "at": ".github/workflows/docker-build-static.yml:182"}, {"name": "postgresql", "at": ".github/workflows/docker-build-static.yml:195"}], "env": [{"name": "LLDAP_DATABASE_URL", "at": ".github/workflows/docker-build-static.yml:226"}, {"name": "LLDAP_LDAP_PORT", "at": ".github/workflows/docker-build-static.yml:227"}, {"name": "LLDAP_HTTP_PORT", "at": ".github/workflows/docker-build-static.yml:228"}, {"name": "LLDAP_JWT_SECRET", "at": ".github/workflows/docker-build-static.yml:229"}, {"name": "LLDAP_LDAP_USER_PASS", "at": ".github/workflows/docker-build-static.yml:230"}], "files": [{"name": "bin/lldap, the artifact of the build job", "at": ".github/workflows/docker-build-static.yml:214"}]}` |  | not measured |  | .github/workflows/docker-build-static.yml:237, .github/workflows/docker-build-static.yml:250, .github/workflows/docker-build-static.yml:341, .github/workflows/docker-build-static.yml:425, .github/workflows/docker-build-static.yml:436, .github/workflows/docker-build-static.yml:447 |  |  |  |  |  |  |  |  |  |  |
| tests | lldap |  |  | . | ldapsearch, -H, ldap://localhost:3890, -LLL, -D, uid=dummyuser,ou=people,dc=example,dc=com, -w, $LDAP_BIND_PASSWORD, -s, One, -b, ou=people,dc=example,dc=com | ci | dichiarato | .github/workflows/docker-build-static.yml:358 | ldapsearch -H ldap://localhost:3890 -LLL | Binds as the dummy user and searches the directory on SQLite. |  | ldapsearch | integration |  | `{"commands": [{"name": "bin/lldap run on SQLite, and the dummy user", "at": ".github/workflows/docker-build-static.yml:339"}], "tools": [{"name": "ldap-utils", "at": ".github/workflows/docker-build-static.yml:335"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | lldap |  |  | . | ldapsearch, -H, ldap://localhost:3891, -LLL, -D, uid=dummyuser,ou=people,dc=example,dc=com, -w, $LDAP_BIND_PASSWORD, -s, One, -b, ou=people,dc=example,dc=com | ci | dichiarato | .github/workflows/docker-build-static.yml:455 | ldapsearch -H ldap://localhost:3891 -LLL | Finds the dummy user after the move to PostgreSQL. |  | ldapsearch | integration |  | `{"commands": [{"name": "bin/lldap run on PostgreSQL, after the import", "at": ".github/workflows/docker-build-static.yml:423"}], "services": [{"name": "postgresql", "at": ".github/workflows/docker-build-static.yml:268"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | lldap |  |  | . | ldapsearch, -H, ldap://localhost:3892, -LLL, -D, uid=dummyuser,ou=people,dc=example,dc=com, -w, $LDAP_BIND_PASSWORD, -s, One, -b, ou=people,dc=example,dc=com | ci | dichiarato | .github/workflows/docker-build-static.yml:457 | ldapsearch -H ldap://localhost:3892 -LLL | Finds the dummy user after the move to MariaDB. |  | ldapsearch | integration |  | `{"commands": [{"name": "bin/lldap run on MariaDB, after the import", "at": ".github/workflows/docker-build-static.yml:434"}], "services": [{"name": "mariadb", "at": ".github/workflows/docker-build-static.yml:283"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | lldap |  |  | . | ldapsearch, -H, ldap://localhost:3893, -LLL, -D, uid=dummyuser,ou=people,dc=example,dc=com, -w, $LDAP_BIND_PASSWORD, -s, One, -b, ou=people,dc=example,dc=com | ci | dichiarato | .github/workflows/docker-build-static.yml:459 | ldapsearch -H ldap://localhost:3893 -LLL | Finds the dummy user after the move to MySQL. |  | ldapsearch | integration |  | `{"commands": [{"name": "bin/lldap run on MySQL, after the import", "at": ".github/workflows/docker-build-static.yml:445"}], "services": [{"name": "mysql", "at": ".github/workflows/docker-build-static.yml:297"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | lldap |  |  | . | bin/lldap, run, & | ci | dichiarato | .github/workflows/docker-build-static.yml:222 | bin/lldap run & | Starts the released binary on each database engine, without the front-end files. | yes |  |  | `[{"root": ".", "argv": ["chmod", "+x", "bin/lldap"], "declared_in": ".github/workflows/docker-build-static.yml:218"}]` | `{"env": [{"name": "LLDAP_DATABASE_URL", "at": ".github/workflows/docker-build-static.yml:226"}, {"name": "LLDAP_JWT_SECRET", "at": ".github/workflows/docker-build-static.yml:229"}, {"name": "LLDAP_LDAP_USER_PASS", "at": ".github/workflows/docker-build-static.yml:230"}], "services": [{"name": "postgresql", "at": ".github/workflows/docker-build-static.yml:195"}, {"name": "mariadb", "at": ".github/workflows/docker-build-static.yml:182"}]}` | The other steps use ports 17171 to 17173 and 3891 to 3893. | not measured |  | .github/workflows/docker-build-static.yml:235, .github/workflows/docker-build-static.yml:248, .github/workflows/docker-build-static.yml:339, .github/workflows/docker-build-static.yml:423, .github/workflows/docker-build-static.yml:434, .github/workflows/docker-build-static.yml:445 |  | 17170 | .github/workflows/docker-build-static.yml:228 | `[{"service": "http", "port": 17170, "port_in": ".github/workflows/docker-build-static.yml:228"}, {"service": "ldap", "port": 3890, "port_in": ".github/workflows/docker-build-static.yml:227"}]` |  |  |  |  |  |  |
| starts | lldap | Web interface |  | . | cargo, run, --, run | project | dichiarato | docs/install.md:389 | cargo run -- run | Compiles and starts the server on a SQLite file, which also serves the web interface. |  |  |  | `[{"root": ".", "argv": ["./app/build.sh"], "declared_in": "docs/install.md:399"}]` | `{"env": [{"name": "LLDAP_JWT_SECRET", "at": "server/src/configuration.rs:670"}, {"name": "LLDAP_LDAP_USER_PASS", "at": "server/src/main.rs:54"}], "files": [{"name": "app/pkg, the compiled interface", "at": "server/src/tcp_server.rs:159"}]}` | Run from the root, assets_path ./app is the source folder: index.html then loads Bootstrap from the CDNs. The server starts without app/pkg, and the interface does not. | not measured | yes |  |  | 17170 | server/src/configuration.rs:114 | `[{"service": "http", "port": 17170, "port_in": "server/src/configuration.rs:114"}, {"service": "ldap", "port": 3890, "port_in": "server/src/configuration.rs:110"}]` | web | Cargo.toml:9 | lldap_app |  |  |  |
| starts | lldap | GraphQL Playground |  | . | cargo, run, --, run | project | dichiarato | docs/install.md:389 | cargo run -- run | Starts the server, which offers the Playground at /api/graphql/playground. |  |  |  |  | `{"env": [{"name": "LLDAP_JWT_SECRET", "at": "server/src/configuration.rs:670"}, {"name": "LLDAP_LDAP_USER_PASS", "at": "server/src/main.rs:54"}]}` | The page opens without a login; its queries need the token cookie of the web interface. | not measured | yes |  |  | 17170 | server/src/configuration.rs:114 |  | web | server/src/graphql_server.rs:166 |  |  |  |  |
| starts | lldap | GraphiQL |  | . | cargo, run, --, run | project | dichiarato | docs/install.md:389 | cargo run -- run | Starts the server, which offers GraphiQL at /api/graphql/graphiql. |  |  |  |  | `{"env": [{"name": "LLDAP_JWT_SECRET", "at": "server/src/configuration.rs:670"}, {"name": "LLDAP_LDAP_USER_PASS", "at": "server/src/main.rs:54"}]}` | The page opens without a login; its queries need the token cookie of the web interface. | not measured | yes |  |  | 17170 | server/src/configuration.rs:114 |  | web | server/src/graphql_server.rs:167 |  |  |  |  |
| starts | lldap | Web interface |  | . | cargo, run, --, run, --config-file, lldap_config.docker_template.toml | project | dichiarato | docs/nix-development.md:37 | cargo run -- run --config-file lldap_config.docker_template.toml | Compiles and starts the server with the container's configuration template. |  |  |  | `[{"root": ".", "argv": ["./app/build.sh"], "declared_in": "docs/nix-development.md:31"}]` | `{"env": [{"name": "LLDAP_JWT_SECRET", "at": "server/src/configuration.rs:670"}, {"name": "LLDAP_LDAP_USER_PASS", "at": "server/src/main.rs:54"}], "files": [{"name": "/data, a folder the template's database address names", "at": "lldap_config.docker_template.toml:104"}]}` | The template has no jwt_secret and no ldap_user_pass (both commented), and its database is in /data. | not measured | yes |  |  | 17170 | server/src/configuration.rs:114 |  | web | lldap_config.docker_template.toml:104 | lldap_app |  |  |  |
| starts | lldap |  |  | . | cargo, run, --, run, --config-file, <config_file> | project | dichiarato | .github/copilot-instructions.md:25 | cargo run -- run --config-file <config_file> | Compiles and starts the server with a configuration file of one's own. |  |  |  |  |  |  | not measured | yes |  |  | 17170 | .github/copilot-instructions.md:30 |  |  | server/src/cli.rs:111 |  |  |  |  |
| starts | lldap | Web interface |  | . | /app/docker-entrypoint.sh, run, --config-file, /data/lldap_config.toml | project | dichiarato | Dockerfile:96 | ENTRYPOINT ["/app/docker-entrypoint.sh"] | Starts the image built from the root Dockerfile (entrypoint and CMD). |  |  |  |  | `{"env": [{"name": "UID", "at": "docker-entrypoint.sh:25"}, {"name": "GID", "at": "docker-entrypoint.sh:25"}, {"name": "LLDAP_JWT_SECRET", "at": "server/src/configuration.rs:670"}, {"name": "LLDAP_LDAP_USER_PASS", "at": "server/src/main.rs:54"}], "files": [{"name": "/data, a writable volume", "at": "docker-entrypoint.sh:6"}]}` | The words of the CMD are at Dockerfile:97. This image sets no GID, and the entrypoint runs with set -u: GID must be given. | not measured |  |  |  | 17170 | Dockerfile:92 | `[{"service": "http", "port": 17170, "port_in": "Dockerfile:92"}, {"service": "ldap", "port": 3890, "port_in": "Dockerfile:91"}]` | web |  |  |  |  |  |
| starts | lldap |  | docker-entrypoint.sh | . | gosu, $UID:$GID, /app/lldap, $@ | project | dichiarato | docker-entrypoint.sh:31 | exec gosu "$UID:$GID" /app/lldap "$@" | Starts the server in the container as the configured user. | yes |  |  |  | `{"env": [{"name": "UID", "at": "docker-entrypoint.sh:31"}, {"name": "GID", "at": "docker-entrypoint.sh:31"}, {"name": "LLDAP_JWT_SECRET", "at": "server/src/configuration.rs:670"}, {"name": "LLDAP_LDAP_USER_PASS", "at": "server/src/main.rs:54"}]}` |  | not measured |  |  |  | 17170 | Dockerfile:92 |  |  |  |  |  |  |  |
| starts | lldap |  | docker-entrypoint-rootless.sh | . | /app/lldap, $@ | project | dichiarato | docker-entrypoint-rootless.sh:19 | exec /app/lldap "$@" | Starts the server in the rootless container. | yes |  |  |  | `{"env": [{"name": "LLDAP_JWT_SECRET", "at": "server/src/configuration.rs:670"}, {"name": "LLDAP_LDAP_USER_PASS", "at": "server/src/main.rs:54"}]}` |  | not measured |  |  |  | 17170 | server/src/configuration.rs:114 |  |  |  |  |  |  |  |
| starts | lldap | Web interface |  | . | tini, --, /docker-entrypoint.sh, run, --config-file, /data/lldap_config.toml | project | dichiarato | .github/workflows/Dockerfile.ci.alpine-base:87 | ENTRYPOINT ["tini", "--", "/docker-entrypoint.sh"] | Starts the published images (entrypoint and CMD). |  |  |  |  | `{"env": [{"name": "LLDAP_JWT_SECRET", "at": "server/src/configuration.rs:670"}, {"name": "LLDAP_LDAP_USER_PASS", "at": "server/src/main.rs:54"}]}` | The words of the CMD are in the next line of each file; the rootless images replace /docker-entrypoint.sh. | not measured |  | .github/workflows/Dockerfile.ci.debian-base:82 |  | 17170 | server/src/configuration.rs:114 |  | web |  |  |  |  |  |
| starts | lldap |  |  | . | /opt/nitnelave/lldap, run | project | dichiarato | example_configs/lldap.service:14 | ExecStart=/opt/nitnelave/lldap | Starts an installed server as a systemd unit, an example. |  |  |  |  |  |  | not measured |  |  |  | 17170 | server/src/configuration.rs:114 |  |  |  |  |  |  |  |
| starts | lldap |  |  | . | /usr/sbin/daemon, -u, ldap, -o, ${logfile}, -t, ${name}, /usr/local/lldap_server/lldap, run | project | dichiarato | example_configs/freebsd/rc.d_lldap:25 | /usr/local/lldap_server/lldap run | Starts an installed server as a FreeBSD service, an example. | yes |  |  |  |  |  | not measured |  |  |  | 17170 | server/src/configuration.rs:114 |  |  |  |  |  |  |  |
| starts | lldap |  |  | . | nix, run | project | dichiarato | docs/nix-development.md:49 | nix run | Builds and starts the server with Nix. |  |  |  |  |  | As written it runs the binary without a subcommand, and clap requires one. | not measured | yes |  |  | 17170 | server/src/configuration.rs:114 |  |  | flake.nix:157 |  |  |  |  |
| starts |  |  |  | . | systemctl, --user, start, lldap | project | dichiarato | example_configs/podman-quadlets/readme.md:35 | systemctl --user start lldap | Starts the published image and its PostgreSQL with Podman, from the example quadlets. |  |  |  | `[{"root": ".", "argv": ["systemctl", "--user", "daemon-reload"], "declared_in": "example_configs/podman-quadlets/readme.md:34"}]` | `{"tools": [{"name": "Podman quadlets", "at": "example_configs/podman-quadlets/lldap.container:2"}], "files": [{"name": "the secrets lldap-jwt-secret, lldap-key-seed and lldap-ldap-user-pass", "at": "example_configs/podman-quadlets/readme.md:23"}]}` | No port is published to the host; the cited line is a commented label that names the port. | not measured | yes |  |  | 17170 | example_configs/podman-quadlets/lldap.container:47 |  |  | example_configs/podman-quadlets/lldap.container:9 |  | yes |  |  |
| starts | lldap_set_password |  |  | . | bin/lldap_set_password, --base-url, http://localhost:17170, --admin-username, admin, --admin-password, $LLDAP_LDAP_USER_PASS, --token, $TOKEN, --username, dummyuser, --password, $LLDAP_USER_PASSWORD | ci | dichiarato | .github/workflows/docker-build-static.yml:354 | bin/lldap_set_password --base-url http://localhost:17170 | Sets the password of the dummy user of the database tests. | yes |  |  |  | `{"commands": [{"name": "bin/lldap run", "at": ".github/workflows/docker-build-static.yml:339"}], "files": [{"name": "bin/lldap_set_password, the artifact of the build job", "at": ".github/workflows/docker-build-static.yml:326"}]}` | The two passwords are literals in the workflow. | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | lldap_set_password |  | scripts/bootstrap.sh | . | $LLDAP_SET_PASSWORD_PATH, --base-url, $LLDAP_URL, --token, $TOKEN, --username, $id | project | dichiarato | scripts/bootstrap.sh:717 | "$LLDAP_SET_PASSWORD_PATH" --base-url "$LLDAP_URL" | Sets the password of a user of the bootstrap files. | yes |  |  |  | `{"env": [{"name": "LLDAP_USER_PASSWORD", "at": "scripts/bootstrap.sh:717"}, {"name": "LLDAP_SET_PASSWORD_PATH", "at": "scripts/bootstrap.sh:13"}, {"name": "LLDAP_URL", "at": "scripts/bootstrap.sh:6"}], "commands": [{"name": "the server", "at": "scripts/bootstrap.sh:627"}]}` |  | not measured |  | scripts/bootstrap.sh:715 |  |  |  |  |  |  |  |  |  |  |
| starts | lldap_migration_tool | Migration tool |  | . | cargo, run, -p, lldap_migration_tool | convention | dichiarato | migration-tool/Cargo.toml:2 | name = "lldap_migration_tool" | Starts the interactive import from another LDAP server. |  |  |  |  | `{"commands": [{"name": "the server", "at": "migration-tool/src/main.rs:190"}], "services": [{"name": "the LDAP server to import from", "at": "migration-tool/src/main.rs:189"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  | yes |  |
| builds | . |  |  | . | cargo, +${{steps.toolchain.outputs.name}}, build, --verbose, --workspace | ci | dichiarato | .github/workflows/rust.yml:45 | build --verbose --workspace | Builds every crate for the host. | yes |  |  |  | `{"tools": [{"name": "Rust 1.91.0", "at": ".github/workflows/rust.yml:40"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | . |  |  | . | cargo, build, --workspace | project | dichiarato | .github/copilot-instructions.md:13 | cargo build --workspace | Builds every crate, as a developer does. |  |  |  |  |  |  | not measured | yes | docs/nix-development.md:21, flake.nix:97 |  |  |  |  |  |  |  |  |  |  |
| builds | . |  |  | . | cargo, build, --target=${{ matrix.target }}, --release, -p, lldap, -p, lldap_migration_tool, -p, lldap_set_password | ci | dichiarato | .github/workflows/docker-build-static.yml:158 | cargo build --target=${{ matrix.target }} --release | Builds the static binaries of the server and of the two tools for three targets. | yes |  |  |  | `{"env": [{"name": "RUSTFLAGS", "at": ".github/workflows/docker-build-static.yml:135"}], "tools": [{"name": "the lldap/rust-dev image", "at": ".github/workflows/docker-build-static.yml:132"}, {"name": "Rust 1.91.0 with the target", "at": ".github/workflows/docker-build-static.yml:142"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | . |  |  | . | cargo, build, --release, -p, lldap, -p, lldap_migration_tool, -p, lldap_set_password | project | dichiarato | Dockerfile:39 | RUN cargo build --release -p lldap -p lldap_migration_tool -p lldap_set_password | Builds the three binaries in the image. |  |  |  | `[{"root": ".", "argv": ["cargo", "chef", "cook", "--release", "-p", "lldap"], "declared_in": "Dockerfile:33"}]` |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | . |  |  | . | cargo, build, --release, -p, lldap, -p, lldap_migration_tool | project | dichiarato | docs/install.md:385 | cargo build --release -p lldap -p lldap_migration_tool | Builds the release binaries of the server and of the migration tool. |  |  |  |  |  |  | not measured | yes |  |  |  |  |  |  | Cargo.toml:21 |  |  |  |  |
| builds | lldap |  | prepare-release.sh | . | cargo, build, --release, -p, lldap | project | dichiarato | prepare-release.sh:7 | cargo build --release -p lldap | Builds the release binary of the server for the host. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | lldap |  | prepare-release.sh | . | cross, build, --target=armv7-unknown-linux-musleabihf, -p, lldap, --release | project | dichiarato | prepare-release.sh:10 | cross build --target=armv7-unknown-linux-musleabihf | Builds the release binary of the server for armv7. |  |  |  | `[{"root": ".", "argv": ["cargo", "install", "cross"], "declared_in": "prepare-release.sh:9"}]` |  |  | not measured |  | docs/install.md:422 |  |  |  |  |  |  |  |  |  |  |
| builds | lldap |  |  | . | nix, build | project | dichiarato | docs/nix-development.md:46 | nix build | Builds the server with Nix. |  |  |  |  |  |  | not measured | yes |  |  |  |  |  |  | flake.nix:131 |  |  |  |  |
| builds | . |  |  | . | make, prepare-release | project | dichiarato | Makefile:4 | prepare-release: | Runs prepare-release.sh: the two server builds, the web build and the two archives. |  |  |  |  |  | The script copies app/main.js, which is not in the repository, and stops there (set -e). | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | . |  | Makefile | . | docker, buildx, build, --tag, lldap/rust-dev, --file, .github/workflows/Dockerfile.dev, --push, .github/workflows | project | dichiarato | Makefile:2 | docker buildx build --tag lldap/rust-dev | Builds and pushes the image the build jobs run in (make build-dev-container). |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | lldap_app |  |  | . | ./app/build.sh | ci | dichiarato | .github/workflows/docker-build-static.yml:113 | run: ./app/build.sh | Builds the web interface to WebAssembly. |  |  |  | `[{"root": ".", "argv": ["cargo", "install", "--locked", "wasm-pack", "\|\|", "true"], "declared_in": ".github/workflows/docker-build-static.yml:109"}]` | `{"tools": [{"name": "Rust 1.91.0 with wasm32-unknown-unknown", "at": ".github/workflows/docker-build-static.yml:96"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | lldap_app |  |  | . | ./app/build.sh | project | dichiarato | Dockerfile:41 | ./app/build.sh | Builds the web interface to WebAssembly. |  |  |  |  | `{"tools": [{"name": "wasm-pack", "at": "app/build.sh:4"}, {"name": "gzip", "at": "app/build.sh:9"}]}` |  | not measured |  | prepare-release.sh:13, docs/install.md:399, docs/nix-development.md:31, .github/copilot-instructions.md:15 |  |  |  |  |  |  |  |  |  |  |
| builds | lldap_app |  | app/build.sh | app | wasm-pack, build, --target, web, --release | project | dichiarato | app/build.sh:15 | wasm-pack build --target web --release | Compiles the interface into app/pkg. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | lldap_app |  | app/build.sh | app | gzip, -9, -k, -f, pkg/lldap_app_bg.wasm | project | dichiarato | app/build.sh:17 | gzip -9 -k -f pkg/lldap_app_bg.wasm | Compresses the package the server offers as .wasm.gz. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | lldap_app |  |  | . | cargo, install, --locked, wasm-pack, \|\|, true | ci | dichiarato | .github/workflows/docker-build-static.yml:109 | cargo install --locked wasm-pack | Installs wasm-pack for the web build. | yes |  |  |  | `{"env": [{"name": "RUSTFLAGS", "at": ".github/workflows/docker-build-static.yml:111"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | lldap_app |  |  | . | cargo, install, wasm-pack | project | dichiarato | docs/install.md:394 | cargo install wasm-pack | Installs wasm-pack for the web build. |  |  |  |  |  |  | not measured | yes | .github/copilot-instructions.md:12, .github/copilot-setup-steps.yml:19 |  |  |  |  |  | app/build.sh:6 |  |  |  |  |
| prepares | lldap_app |  |  | . | cargo, install, wasm-pack | project | dichiarato | .devcontainer/Dockerfile:21 | cargo install wasm-pack | Installs wasm-pack in the development container. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  | `{"RUSTFLAGS": "-Ctarget-feature=-crt-static"}` |
| prepares | . |  |  | . | cargo, install, wasm-pack, cargo-chef | project | dichiarato | Dockerfile:21 | cargo install wasm-pack cargo-chef | Installs the build tools in the image. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  | lldap, lldap_app, lldap_migration_tool, lldap_set_password |  |  | `{"RUSTFLAGS": "-Ctarget-feature=-crt-static"}` |
| prepares | lldap_app |  |  | . | rustup, target, add, wasm32-unknown-unknown | project | dichiarato | Dockerfile:22 | rustup target add wasm32-unknown-unknown | Installs the WebAssembly target. |  |  |  |  |  |  | not measured |  | .devcontainer/Dockerfile:22 |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | cargo, chef, prepare, --recipe-path, /tmp/recipe.json | project | dichiarato | Dockerfile:27 | cargo chef prepare --recipe-path /tmp/recipe.json | Writes the list of dependencies to build first in the image. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  | lldap, lldap_app, lldap_migration_tool, lldap_set_password |  |  |  |
| prepares | lldap_app |  |  | . | cargo, chef, cook, --release, -p, lldap_app, --target, wasm32-unknown-unknown | project | dichiarato | Dockerfile:32 | cargo chef cook --release -p lldap_app | Builds the dependencies of the interface in the image. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | lldap |  |  | . | cargo, chef, cook, --release, -p, lldap | project | dichiarato | Dockerfile:33 | cargo chef cook --release -p lldap | Builds the dependencies of the server in the image. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | lldap_migration_tool |  |  | . | cargo, chef, cook, --release, -p, lldap_migration_tool | project | dichiarato | Dockerfile:34 | cargo chef cook --release -p lldap_migration_tool | Builds the dependencies of the migration tool in the image. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | lldap_set_password |  |  | . | cargo, chef, cook, --release, -p, lldap_set_password | project | dichiarato | Dockerfile:35 | cargo chef cook --release -p lldap_set_password | Builds the dependencies of the password tool in the image. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | lldap_app |  |  | . | for, file, in, $(cat app/static/libraries.txt);, do, wget, -P, app/static, "$file";, done | project | dichiarato | Dockerfile:87 | $(cat app/static/libraries.txt) | Downloads the web libraries that index_local.html names. | yes |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | lldap_app |  |  | . | for, file, in, $(cat app/static/fonts/fonts.txt);, do, wget, -P, app/static/fonts, "$file";, done | project | dichiarato | Dockerfile:88 | $(cat app/static/fonts/fonts.txt) | Downloads the fonts that fonts.css names. | yes |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | lldap_app |  |  | . | for, file, in, $(cat /lldap/app/static/libraries.txt);, do, wget, -P, app/static, "$file";, done | project | dichiarato | .github/workflows/Dockerfile.ci.alpine-base:61 | $(cat /lldap/app/static/libraries.txt) | Downloads the web libraries in the published images. | yes |  |  |  |  | Runs under WORKDIR /lldap in the Dockerfile. | not measured |  | .github/workflows/Dockerfile.ci.debian-base:62 |  |  |  |  |  |  |  |  |  |  |
| prepares | lldap_app |  |  | . | for, file, in, $(cat /lldap/app/static/fonts/fonts.txt);, do, wget, -P, app/static/fonts, "$file";, done | project | dichiarato | .github/workflows/Dockerfile.ci.alpine-base:62 | $(cat /lldap/app/static/fonts/fonts.txt) | Downloads the fonts in the published images. | yes |  |  |  |  | Runs under WORKDIR /lldap in the Dockerfile. | not measured |  | .github/workflows/Dockerfile.ci.debian-base:63 |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | rustup, toolchain, install, nightly, --component, llvm-tools-preview, &&, rustup, component, add, llvm-tools-preview, --toolchain, stable-x86_64-unknown-linux-gnu | ci | dichiarato | .github/workflows/rust.yml:100 | rustup toolchain install nightly | Installs the toolchain of the coverage run. | yes |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | sudo, apt, update, &&, sudo, apt, install, -y, sqlite3, ldap-utils | ci | dichiarato | .github/workflows/docker-build-static.yml:335 | sudo apt install -y sqlite3 ldap-utils | Installs the programs of the database change test. | yes |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  | lldap |  |  |  |
| prepares | . |  |  | . | sudo, apt-get, install, -y, curl, gzip, binaryen, build-essential | project | dichiarato | .github/copilot-setup-steps.yml:8 | sudo apt-get install -y curl gzip binaryen build-essential | Installs the system packages of a development machine, for a coding agent. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | sudo, apt, install, curl, gzip | project | dichiarato | docs/install.md:379 | sudo apt install curl gzip | Installs the system packages a build from source needs. |  |  |  |  |  |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | nix, develop | project | dichiarato | docs/nix-development.md:18 | nix develop | Opens a shell with the toolchain and the build tools. |  |  |  |  |  |  | not measured | yes |  |  |  |  |  |  | flake.nix:89 |  |  | yes |  |
| prepares | . |  |  | . | ./generate_secrets.sh | project | dichiarato | docs/install.md:42 | ./generate_secrets.sh | Prints random values for LLDAP_JWT_SECRET and LLDAP_KEY_SEED. |  |  |  |  |  |  | not measured | yes |  |  |  |  |  |  | generate_secrets.sh:7 | lldap |  |  |  |
| prepares | . |  |  | . | ./export_schema.sh | project | dichiarato | docs/nix-development.md:34 | ./export_schema.sh | Writes schema.graphql, which the interface, the migration tool and the server's tests are compiled against. |  |  |  |  |  |  | not measured | yes | .github/copilot-instructions.md:21, README.md:218 |  |  |  |  |  | export_schema.sh:5 | lldap, lldap_app, lldap_migration_tool |  |  |  |
| prepares | lldap |  | export_schema.sh | . | cargo, run, --, export_graphql_schema, -o, schema.graphql | project | dichiarato | export_schema.sh:5 | cargo run -- export_graphql_schema -o schema.graphql | Exports the GraphQL schema of the code to schema.graphql. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  | lldap, lldap_app, lldap_migration_tool |  |  |  |
| prepares | lldap |  |  | . | bin/lldap, create_schema | ci | dichiarato | .github/workflows/docker-build-static.yml:373 | bin/lldap create_schema | Creates the tables on an empty database, before the import of the data. |  |  |  |  | `{"env": [{"name": "LLDAP_DATABASE_URL", "at": ".github/workflows/docker-build-static.yml:370"}, {"name": "LLDAP_JWT_SECRET", "at": ".github/workflows/docker-build-static.yml:371"}], "services": [{"name": "postgresql", "at": ".github/workflows/docker-build-static.yml:268"}, {"name": "mariadb", "at": ".github/workflows/docker-build-static.yml:283"}, {"name": "mysql", "at": ".github/workflows/docker-build-static.yml:297"}]}` |  | not measured |  | .github/workflows/docker-build-static.yml:393, .github/workflows/docker-build-static.yml:412 |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | ./bootstrap.sh | project | dichiarato | example_configs/bootstrap/bootstrap.md:161 | ./bootstrap.sh | Creates the users, groups and attributes of a folder of JSON files in a running server. |  |  |  |  | `{"env": [{"name": "LLDAP_URL", "at": "scripts/bootstrap.sh:6"}, {"name": "LLDAP_ADMIN_USERNAME", "at": "scripts/bootstrap.sh:7"}, {"name": "LLDAP_ADMIN_PASSWORD", "at": "scripts/bootstrap.sh:8"}], "commands": [{"name": "the server", "at": "scripts/bootstrap.sh:627"}], "files": [{"name": "the folders of JSON files", "at": "scripts/bootstrap.sh:11"}], "tools": [{"name": "curl, jq and jo", "at": "scripts/bootstrap.sh:28"}]}` |  | not measured | yes |  |  |  |  |  |  | scripts/bootstrap.sh:598 | lldap |  |  |  |
| prepares | . |  |  | . | docker, compose, exec, lldap, /bootstrap/bootstrap.sh | project | dichiarato | example_configs/bootstrap/bootstrap.md:229 | docker compose exec lldap /bootstrap/bootstrap.sh | Runs the bootstrap script in a running container. |  |  |  |  |  | The compose file is a snippet of the same document. | not measured | yes |  |  |  |  |  |  |  | lldap |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | whole_system | surface | rests_on | before | port | port_in | ports | needs | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts |  | Web interface | . | cargo, run, --, run | proposal | proposto | Builds the interface and starts the server, without containers and without another database. | The server is the only process of the system: it serves the interface from ./app and keeps its data in a SQLite file, so the compiled interface and one start are the whole system. | yes | web | Cargo.toml:9, server/src/cli.rs:92, server/src/configuration.rs:130, server/src/configuration.rs:144, app/build.sh:15 | `[{"root": ".", "argv": ["./app/build.sh"], "declared_in": "docs/install.md:399"}]` | 17170 | server/src/configuration.rs:114 | `[{"service": "http", "port": 17170, "port_in": "server/src/configuration.rs:114"}, {"service": "ldap", "port": 3890, "port_in": "server/src/configuration.rs:110"}]` | `{"env": [{"name": "LLDAP_JWT_SECRET", "at": "server/src/configuration.rs:670"}, {"name": "LLDAP_LDAP_USER_PASS", "at": "server/src/main.rs:54"}]}` | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LLDAP_CONFIG_FILE | Path of the configuration file. | no | lldap | starts | server/src/cli.rs:112 | no | server/src/cli.rs:111 |  |  |
| LLDAP_VERBOSE | Verbose log. | no | lldap | starts | server/src/configuration.rs:137 | no | server/src/configuration.rs:136 |  |  |
| LLDAP_LDAP_HOST | Address the LDAP port is bound to. | no | lldap | starts | server/src/configuration.rs:109, server/src/cli.rs:139 | no | server/src/configuration.rs:108 |  |  |
| LLDAP_LDAP_PORT | LDAP port; the integration tests read it too (server/tests/common/env.rs). | no | lldap | starts, tests | server/src/configuration.rs:111, server/src/cli.rs:143, server/tests/common/env.rs:15 | no | server/src/configuration.rs:110 | `[{"where": "ci", "at": ".github/workflows/docker-build-static.yml:227", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:240", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:253", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:344", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:428", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:439", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:450", "how": "literal"}]` |  |
| LLDAP_HTTP_HOST | Address the HTTP port is bound to. | no | lldap | starts | server/src/configuration.rs:113, server/src/cli.rs:147 | no | server/src/configuration.rs:112 |  |  |
| LLDAP_HTTP_PORT | HTTP port; the integration tests read it too (server/tests/common/env.rs). | no | lldap | starts, tests | server/src/configuration.rs:115, server/src/cli.rs:151, server/tests/common/env.rs:21 | no | server/src/configuration.rs:114 | `[{"where": "ci", "at": ".github/workflows/docker-build-static.yml:228", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:241", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:254", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:345", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:429", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:440", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:451", "how": "literal"}]` |  |
| LLDAP_HTTP_URL | Public address of the server. | no | lldap | starts | server/src/configuration.rs:151, server/src/cli.rs:155 | no | server/src/configuration.rs:150 | `[{"where": "docs", "at": "docs/install.md:89", "how": "literal"}]` | links of the reset e-mails, and a base path other than / |
| LLDAP_JWT_SECRET | Secret the tokens are signed with; the configuration file can give it as jwt_secret. | yes | lldap | starts, tests, prepares | server/src/configuration.rs:117 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker-build-static.yml:229", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:242", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:255", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:347", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:371", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:392", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:411", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:430", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:441", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:452", "how": "literal"}, {"where": "script", "at": "server/tests/common/fixture.rs:236", "how": "literal"}, {"where": "docs", "at": "docs/install.md:69", "how": "empty"}]` |  |
| LLDAP_JWT_SECRET_FILE | Path of a file that holds the signing secret. | no | lldap | starts | server/src/configuration.rs:645 | no |  | `[{"where": "deployment", "at": "example_configs/podman-quadlets/lldap.container:32", "how": "literal"}]` |  |
| LLDAP_LDAP_BASE_DN | Base DN of the directory; the integration tests read it too. | no | lldap | starts, tests | server/src/configuration.rs:119, server/tests/common/env.rs:37 | no | server/src/configuration.rs:118 | `[{"where": "deployment", "at": "example_configs/podman-quadlets/lldap.container:26", "how": "literal"}, {"where": "docs", "at": "docs/install.md:71", "how": "literal"}, {"where": "docs", "at": "example_configs/bootstrap/bootstrap.md:216", "how": "literal"}]` |  |
| LLDAP_LDAP_USER_DN | Name of the administrator created at the first start; the integration tests read it too. | no | lldap | starts, tests | server/src/configuration.rs:121, server/tests/common/env.rs:27 | no | server/src/configuration.rs:120 |  |  |
| LLDAP_LDAP_USER_EMAIL | E-mail of the administrator created at the first start. | no | lldap | starts | server/src/configuration.rs:123 | no | server/src/configuration.rs:122 | `[{"where": "deployment", "at": "example_configs/podman-quadlets/lldap.container:28", "how": "literal"}, {"where": "docs", "at": "example_configs/bootstrap/bootstrap.md:214", "how": "literal"}]` |  |
| LLDAP_LDAP_USER_PASS | Password of the administrator, at least eight characters; needed while no administrator exists. The integration tests read it too, with a default. | yes | lldap | starts, tests | server/src/configuration.rs:125, server/tests/common/env.rs:32 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker-build-static.yml:230", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:243", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:256", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:346", "how": "literal"}, {"where": "script", "at": "server/tests/common/fixture.rs:237", "how": "literal"}, {"where": "docs", "at": "docs/install.md:72", "how": "empty"}, {"where": "docs", "at": "example_configs/bootstrap/bootstrap.md:215", "how": "literal"}]` |  |
| LLDAP_LDAP_USER_PASS_FILE | Path of a file that holds the administrator's password. | no | lldap | starts | server/src/configuration.rs:645 | no |  | `[{"where": "deployment", "at": "example_configs/podman-quadlets/lldap.container:33", "how": "literal"}]` |  |
| LLDAP_FORCE_LDAP_USER_PASS_RESET | Resets the administrator's password to the configured one: true, false or always. | no | lldap | starts | server/src/cli.rs:165, server/src/configuration.rs:127 | no | server/src/configuration.rs:126 |  | reset of the administrator's password at start |
| LLDAP_FORCE_UPDATE_PRIVATE_KEY | Accepts a changed private key, which invalidates every password. | no | lldap | starts | server/src/cli.rs:169, server/src/configuration.rs:129 | no | server/src/configuration.rs:128 |  | acceptance of a new server key |
| LLDAP_DATABASE_URL | Address of the database, with the user and the password; the first job writes it as LLDAP_database_url, which figment reads without regard to case. | yes | lldap | starts, tests, prepares | server/src/cli.rs:159, server/src/configuration.rs:131, server/tests/common/env.rs:10 | no | server/src/configuration.rs:130 | `[{"where": "ci", "at": ".github/workflows/docker-build-static.yml:226", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:239", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:252", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:343", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:370", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:391", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:410", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:427", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:438", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:449", "how": "literal"}, {"where": "deployment", "at": "example_configs/podman-quadlets/lldap.container:27", "how": "literal"}, {"where": "script", "at": "server/tests/common/fixture.rs:234", "how": "reference"}, {"where": "docs", "at": "docs/install.md:78", "how": "literal"}, {"where": "docs", "at": "docs/install.md:79", "how": "literal"}]` |  |
| LLDAP_IGNORED_USER_ATTRIBUTES | User attributes not to warn about when a client asks for them. | no | lldap | starts | server/src/configuration.rs:133 | no | server/src/configuration.rs:132 |  |  |
| LLDAP_IGNORED_GROUP_ATTRIBUTES | Group attributes not to warn about when a client asks for them. | no | lldap | starts | server/src/configuration.rs:135 | no | server/src/configuration.rs:134 |  |  |
| LLDAP_KEY_FILE | Path of the private key file of the server, created when it is missing. | no | lldap | starts | server/src/configuration.rs:139 | no | server/src/configuration.rs:138 |  |  |
| LLDAP_SERVER_KEY_FILE | Path of the private key file, the spelling of the command line. | no | lldap | starts | server/src/cli.rs:130 | no |  |  |  |
| LLDAP_KEY_SEED | Seed of the private key; without it the key file is used. The container's template sets key_seed. | yes | lldap | starts, tests | server/src/configuration.rs:143 | no |  | `[{"where": "script", "at": "server/tests/common/fixture.rs:235", "how": "literal"}, {"where": "docs", "at": "docs/install.md:70", "how": "empty"}]` |  |
| LLDAP_KEY_SEED_FILE | Path of a file that holds the key seed. | no | lldap | starts | server/src/configuration.rs:645 | no |  | `[{"where": "deployment", "at": "example_configs/podman-quadlets/lldap.container:31", "how": "literal"}]` |  |
| LLDAP_SERVER_KEY_SEED | Seed of the private key, the spelling of the command line. | yes | lldap | starts | server/src/cli.rs:135 | no |  |  |  |
| LLDAP_ASSETS_PATH | Folder of the front-end files. | no | lldap | starts | server/src/configuration.rs:145 | no | server/src/configuration.rs:144 |  |  |
| LLDAP_SMTP_OPTIONS__ENABLE_PASSWORD_RESET | Enables the password reset by e-mail. | no | lldap | starts | server/src/cli.rs:228, server/src/configuration.rs:39 | no | server/src/configuration.rs:38 | `[{"where": "docs", "at": "docs/install.md:81", "how": "literal"}]` | password reset by e-mail |
| LLDAP_SMTP_OPTIONS__FROM | Sender of the e-mails. | no | lldap | starts | server/src/cli.rs:232, server/src/configuration.rs:41 | no | server/src/mail.rs:21 | `[{"where": "docs", "at": "docs/install.md:87", "how": "literal"}]` | outgoing e-mail |
| LLDAP_SMTP_OPTIONS__TO | Reply-to address of the e-mails, the spelling of the command line. | no | lldap | starts | server/src/cli.rs:236 | no |  | `[{"where": "docs", "at": "docs/install.md:88", "how": "literal"}]` | outgoing e-mail |
| LLDAP_SMTP_OPTIONS__REPLY_TO | Reply-to address of the e-mails, the name of the setting. | no | lldap | starts | server/src/configuration.rs:43 | no | server/src/configuration.rs:42 |  | outgoing e-mail |
| LLDAP_SMTP_OPTIONS__SERVER | Host of the SMTP server. | no | lldap | starts | server/src/cli.rs:240, server/src/configuration.rs:45 | no | server/src/configuration.rs:44 | `[{"where": "docs", "at": "docs/install.md:82", "how": "literal"}]` | outgoing e-mail |
| LLDAP_SMTP_OPTIONS__PORT | Port of the SMTP server. | no | lldap | starts | server/src/cli.rs:244, server/src/configuration.rs:47 | no | server/src/configuration.rs:46 | `[{"where": "docs", "at": "docs/install.md:83", "how": "literal"}]` | outgoing e-mail |
| LLDAP_SMTP_OPTIONS__USER | User of the SMTP server; empty, no credentials are sent. | no | lldap | starts | server/src/cli.rs:248, server/src/configuration.rs:49 | no | server/src/configuration.rs:48 | `[{"where": "docs", "at": "docs/install.md:85", "how": "literal"}]` | outgoing e-mail |
| LLDAP_SMTP_OPTIONS__PASSWORD | Password of the SMTP server. | yes | lldap | starts | server/src/cli.rs:252, server/src/configuration.rs:51 | no | server/src/configuration.rs:50 | `[{"where": "docs", "at": "docs/install.md:86", "how": "literal"}]` | outgoing e-mail |
| LLDAP_SMTP_OPTIONS__SMTP_ENCRYPTION | Encryption of the SMTP connection: NONE, TLS or STARTTLS. | no | lldap | starts | server/src/cli.rs:259, server/src/configuration.rs:53 | no | server/src/configuration.rs:52 | `[{"where": "docs", "at": "docs/install.md:84", "how": "literal"}]` | outgoing e-mail |
| LLDAP_SMTP_OPTIONS__TLS_REQUIRED | Deprecated; it only prints a notice. | no | lldap | starts | server/src/cli.rs:256 | no | server/src/configuration.rs:57 |  |  |
| LLDAP_LDAPS_OPTIONS__ENABLED | Enables the LDAPS port. | no | lldap | starts | server/src/cli.rs:199, server/src/configuration.rs:71 | no | server/src/configuration.rs:70 | `[{"where": "docs", "at": "docs/install.md:74", "how": "literal"}]` | LDAPS |
| LLDAP_LDAPS_OPTIONS__PORT | LDAPS port. | no | lldap | starts | server/src/cli.rs:203, server/src/configuration.rs:73 | no | server/src/configuration.rs:72 |  | LDAPS |
| LLDAP_LDAPS_OPTIONS__CERT_FILE | Path of the LDAPS certificate. | no | lldap | starts | server/src/cli.rs:207, server/src/configuration.rs:75 | no | server/src/configuration.rs:74 | `[{"where": "docs", "at": "docs/install.md:75", "how": "literal"}]` | LDAPS |
| LLDAP_LDAPS_OPTIONS__KEY_FILE | Path of the LDAPS private key. | no | lldap | starts | server/src/cli.rs:211, server/src/configuration.rs:77 | no | server/src/configuration.rs:76 | `[{"where": "docs", "at": "docs/install.md:76", "how": "literal"}]` | LDAPS |
| LLDAP_HEALTHCHECK_OPTIONS__HTTP_HOST | Host the health check asks over HTTP. | no | lldap | tests | server/src/configuration.rs:90, server/src/cli.rs:274 | no | server/src/configuration.rs:89 |  |  |
| LLDAP_HEALTHCHECK_OPTIONS__LDAP_HOST | Host the health check asks over LDAP. | no | lldap | tests | server/src/configuration.rs:92, server/src/cli.rs:278 | no | server/src/configuration.rs:91 |  |  |
| LLDAP_TEST_EMAIL_TO | Address of the test e-mail. | no | lldap | starts | server/src/cli.rs:188 | no |  |  | the send_test_email subcommand |
| LLDAP_RAW_LOG | When set, the raw log lines are written too. | no | lldap | starts | server/src/logging.rs:49 | no |  |  |  |
| RUST_LOG | Log filter, read by tracing-subscriber. | no | lldap | starts | server/src/logging.rs:39 | no | server/src/logging.rs:43 |  |  |
| LLDAP_USER_PASSWORD | New password, when --password is not given. | yes | lldap_set_password | starts | set-password/src/main.rs:108 | no |  | `[{"where": "script", "at": "scripts/bootstrap.sh:715", "how": "reference"}, {"where": "script", "at": "scripts/bootstrap.sh:717", "how": "reference"}]` |  |
| LLDAP_URL | Address of the server, for the bootstrap script. | no | . | prepares | scripts/bootstrap.sh:6 | no | scripts/bootstrap.sh:6 | `[{"where": "deployment", "at": "example_configs/podman-quadlets/lldap.container:63", "how": "literal"}, {"where": "docs", "at": "example_configs/bootstrap/bootstrap.md:152", "how": "literal"}, {"where": "docs", "at": "example_configs/bootstrap/bootstrap.md:219", "how": "literal"}, {"where": "docs", "at": "example_configs/bootstrap/bootstrap.md:256", "how": "literal"}]` |  |
| LLDAP_URL_FILE | Path of a file that holds the address of the server. | no | . | prepares | scripts/bootstrap.sh:63 | no |  |  |  |
| LLDAP_ADMIN_USERNAME | Administrator the bootstrap script logs in as. | no | . | prepares | scripts/bootstrap.sh:7 | no | scripts/bootstrap.sh:7 | `[{"where": "deployment", "at": "example_configs/podman-quadlets/lldap.container:64", "how": "literal"}, {"where": "docs", "at": "example_configs/bootstrap/bootstrap.md:153", "how": "literal"}, {"where": "docs", "at": "example_configs/bootstrap/bootstrap.md:220", "how": "literal"}, {"where": "docs", "at": "example_configs/bootstrap/bootstrap.md:259", "how": "secret"}]` |  |
| LLDAP_ADMIN_USERNAME_FILE | Path of a file that holds the administrator's name. | no | . | prepares | scripts/bootstrap.sh:63 | no |  |  |  |
| LLDAP_ADMIN_PASSWORD | Password of the administrator the bootstrap script logs in as. | yes | . | prepares | scripts/bootstrap.sh:8 | no | scripts/bootstrap.sh:8 | `[{"where": "docs", "at": "example_configs/bootstrap/bootstrap.md:154", "how": "literal"}, {"where": "docs", "at": "example_configs/bootstrap/bootstrap.md:221", "how": "literal"}, {"where": "docs", "at": "example_configs/bootstrap/bootstrap.md:262", "how": "secret"}]` |  |
| LLDAP_ADMIN_PASSWORD_FILE | Path of a file that holds the administrator's password. | no | . | prepares | scripts/bootstrap.sh:63 | no |  | `[{"where": "deployment", "at": "example_configs/podman-quadlets/lldap.container:65", "how": "literal"}, {"where": "docs", "at": "example_configs/bootstrap/bootstrap.md:169", "how": "literal"}]` |  |
| USER_SCHEMAS_DIR | Folder of the user attribute files. | no | . | prepares | scripts/bootstrap.sh:9 | no | scripts/bootstrap.sh:9 | `[{"where": "docs", "at": "example_configs/bootstrap/bootstrap.md:157", "how": "literal"}, {"where": "docs", "at": "example_configs/bootstrap/bootstrap.md:224", "how": "literal"}]` |  |
| GROUP_SCHEMAS_DIR | Folder of the group attribute files. | no | . | prepares | scripts/bootstrap.sh:10 | no | scripts/bootstrap.sh:10 | `[{"where": "docs", "at": "example_configs/bootstrap/bootstrap.md:158", "how": "literal"}, {"where": "docs", "at": "example_configs/bootstrap/bootstrap.md:225", "how": "literal"}]` |  |
| USER_CONFIGS_DIR | Folder of the user files. | no | . | prepares | scripts/bootstrap.sh:11 | no | scripts/bootstrap.sh:11 | `[{"where": "docs", "at": "example_configs/bootstrap/bootstrap.md:155", "how": "literal"}, {"where": "docs", "at": "example_configs/bootstrap/bootstrap.md:222", "how": "literal"}]` |  |
| GROUP_CONFIGS_DIR | Folder of the group files. | no | . | prepares | scripts/bootstrap.sh:12 | no | scripts/bootstrap.sh:12 | `[{"where": "docs", "at": "example_configs/bootstrap/bootstrap.md:156", "how": "literal"}, {"where": "docs", "at": "example_configs/bootstrap/bootstrap.md:223", "how": "literal"}]` |  |
| LLDAP_SET_PASSWORD_PATH | Path of the password tool. | no | . | prepares | scripts/bootstrap.sh:13 | no | scripts/bootstrap.sh:13 | `[{"where": "docs", "at": "example_configs/bootstrap/bootstrap.md:159", "how": "literal"}]` |  |
| DO_CLEANUP | Removes what the files do not declare. | no | . | prepares | scripts/bootstrap.sh:14 | no | scripts/bootstrap.sh:14 | `[{"where": "docs", "at": "example_configs/bootstrap/bootstrap.md:160", "how": "literal"}, {"where": "docs", "at": "example_configs/bootstrap/bootstrap.md:226", "how": "literal"}, {"where": "docs", "at": "example_configs/bootstrap/bootstrap.md:265", "how": "literal"}]` |  |
| DO_CLEANUP_USERS | Removes the users the files do not declare. | no | . | prepares | scripts/bootstrap.sh:15 | no | scripts/bootstrap.sh:15 |  |  |
| DO_CLEANUP_GROUP_MEMBERSHIP | Removes the memberships the files do not declare. | no | . | prepares | scripts/bootstrap.sh:16 | no | scripts/bootstrap.sh:16 |  |  |
| DO_CLEANUP_GROUPS | Removes the groups the files do not declare. | no | . | prepares | scripts/bootstrap.sh:17 | no | scripts/bootstrap.sh:17 |  |  |
| UID | User the server runs as in the container; in bash it always has a value. | no | lldap | starts | docker-entrypoint.sh:25 | no | .github/workflows/Dockerfile.ci.alpine-base:67 | `[{"where": "dockerfile", "at": ".github/workflows/Dockerfile.ci.alpine-base:67", "how": "literal"}, {"where": "dockerfile", "at": ".github/workflows/Dockerfile.ci.debian-base:67", "how": "literal"}, {"where": "deployment", "at": "example_configs/podman-quadlets/lldap.container:24", "how": "literal"}, {"where": "docs", "at": "docs/install.md:66", "how": "empty"}]` |  |
| GID | Group the server runs as in the container; the published images set it, the root Dockerfile does not. | no | lldap | starts | docker-entrypoint.sh:25 | yes | .github/workflows/Dockerfile.ci.alpine-base:68 | `[{"where": "dockerfile", "at": ".github/workflows/Dockerfile.ci.alpine-base:68", "how": "literal"}, {"where": "dockerfile", "at": ".github/workflows/Dockerfile.ci.debian-base:68", "how": "literal"}, {"where": "deployment", "at": "example_configs/podman-quadlets/lldap.container:25", "how": "literal"}, {"where": "docs", "at": "docs/install.md:67", "how": "empty"}]` |  |
| TZ | Time zone of the container, read by the system library (tzdata is installed). | no | lldap | starts | docs/install.md:68 | no |  | `[{"where": "docs", "at": "docs/install.md:68", "how": "empty"}]` |  |
| LDAP_PORT | LDAP port the image exposes; the server does not read it. | no | lldap | builds | Dockerfile:94 | no | Dockerfile:91 | `[{"where": "dockerfile", "at": "Dockerfile:91", "how": "literal"}]` |  |
| HTTP_PORT | HTTP port the image exposes; the server does not read it. | no | lldap | builds | Dockerfile:94 | no | Dockerfile:92 | `[{"where": "dockerfile", "at": "Dockerfile:92", "how": "literal"}]` |  |
| GOSU_VERSION | Version of gosu in the images. | no | lldap | builds | Dockerfile:57 | no | Dockerfile:46 | `[{"where": "dockerfile", "at": "Dockerfile:46", "how": "literal"}, {"where": "dockerfile", "at": ".github/workflows/Dockerfile.ci.alpine:3", "how": "literal"}, {"where": "dockerfile", "at": ".github/workflows/Dockerfile.ci.debian:3", "how": "literal"}]` |  |
| USER | Name of the user of the published images. | no | lldap | builds | .github/workflows/Dockerfile.ci.alpine-base:82 | no | .github/workflows/Dockerfile.ci.alpine-base:69 | `[{"where": "dockerfile", "at": ".github/workflows/Dockerfile.ci.alpine-base:69", "how": "literal"}, {"where": "dockerfile", "at": ".github/workflows/Dockerfile.ci.debian-base:69", "how": "literal"}]` |  |
| TARGETPLATFORM | Build argument that buildx gives: the platform whose binaries go in the image. | no | lldap | builds | .github/workflows/Dockerfile.ci.alpine-base:15 | yes |  |  |  |
| DEBIAN_FRONTEND | Build argument that keeps apt from asking. | no | lldap | builds | .github/workflows/Dockerfile.ci.alpine-base:2 | no | .github/workflows/Dockerfile.ci.alpine-base:2 | `[{"where": "dockerfile", "at": ".github/workflows/Dockerfile.ci.alpine-base:2", "how": "literal"}, {"where": "dockerfile", "at": ".github/workflows/Dockerfile.ci.debian-base:2", "how": "literal"}]` |  |
| MSRV | Rust version the workflows install. | no | . | tests, builds | .github/workflows/rust.yml:42 | no | .github/workflows/rust.yml:11 | `[{"where": "ci", "at": ".github/workflows/rust.yml:11", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:27", "how": "literal"}]` |  |
| CARGO_TERM_COLOR | Colours of cargo's output. | no | . | tests, builds | .github/workflows/rust.yml:10 | no |  | `[{"where": "ci", "at": ".github/workflows/rust.yml:10", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:26", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:134", "how": "literal"}, {"where": "script", "at": "flake.nix:74", "how": "literal"}]` |  |
| RUSTFLAGS | Compiler flags: a static C runtime for the released binaries, a dynamic one for the tools. cargo reads them; the config.toml of the root is not in .cargo. | no | . | builds, prepares | .github/workflows/docker-build-static.yml:135 | no | config.toml:2 | `[{"where": "ci", "at": ".github/workflows/docker-build-static.yml:135", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:111", "how": "empty"}, {"where": "dockerfile", "at": "Dockerfile:21", "how": "literal"}, {"where": "dockerfile", "at": ".devcontainer/Dockerfile:21", "how": "literal"}]` |  |
| CARGO_HOME | Folder of cargo's registry and programs. | no | . | builds | .github/workflows/docker-build-static.yml:136 | no |  | `[{"where": "ci", "at": ".github/workflows/docker-build-static.yml:136", "how": "reference"}, {"where": "dockerfile", "at": ".devcontainer/Dockerfile:25", "how": "literal"}]` |  |
| RUST_BACKTRACE | Backtraces in the Nix shells, read by the Rust runtime. | no | . | tests, starts | flake.nix:75 | no |  | `[{"where": "script", "at": "flake.nix:75", "how": "literal"}]` |  |
| CARGO_TARGET_X86_64_UNKNOWN_LINUX_MUSL_LINKER | Linker of the x86_64 static build. | no | . | builds | .github/workflows/Dockerfile.dev:12 | no |  | `[{"where": "dockerfile", "at": ".github/workflows/Dockerfile.dev:12", "how": "literal"}, {"where": "script", "at": "flake.nix:78", "how": "reference"}]` |  |
| CARGO_TARGET_AARCH64_UNKNOWN_LINUX_MUSL_LINKER | Linker of the aarch64 static build. | no | . | builds | .github/workflows/Dockerfile.dev:11 | no |  | `[{"where": "dockerfile", "at": ".github/workflows/Dockerfile.dev:11", "how": "literal"}, {"where": "script", "at": "flake.nix:79", "how": "reference"}]` |  |
| CARGO_TARGET_ARMV7_UNKNOWN_LINUX_MUSLEABIHF_LINKER | Linker of the armv7 static build. | no | . | builds | .github/workflows/Dockerfile.dev:10 | no |  | `[{"where": "dockerfile", "at": ".github/workflows/Dockerfile.dev:10", "how": "literal"}, {"where": "script", "at": "flake.nix:80", "how": "reference"}]` |  |
| CC_armv7_unknown_linux_musleabihf | C compiler of the armv7 build. | no | . | builds | .github/workflows/Dockerfile.dev:13 | no |  | `[{"where": "dockerfile", "at": ".github/workflows/Dockerfile.dev:13", "how": "literal"}]` |  |
| CC_x86_64_unknown_linux_musl | C compiler of the x86_64 build. | no | . | builds | .github/workflows/Dockerfile.dev:14 | no |  | `[{"where": "dockerfile", "at": ".github/workflows/Dockerfile.dev:14", "how": "literal"}]` |  |
| CC_aarch64_unknown_linux_musl | C compiler of the aarch64 build. | no | . | builds | .github/workflows/Dockerfile.dev:15 | no |  | `[{"where": "dockerfile", "at": ".github/workflows/Dockerfile.dev:15", "how": "literal"}]` |  |
| CARGO_REGISTRIES_CRATES_IO_PROTOCOL | Protocol of the crates.io index in the build image. | no | . | builds | .github/workflows/Dockerfile.dev:8 | no |  | `[{"where": "dockerfile", "at": ".github/workflows/Dockerfile.dev:8", "how": "literal"}]` |  |
| CARGO_NET_GIT_FETCH_WITH_CLI | Makes cargo fetch git dependencies with the git program. | no | . | builds | .github/workflows/Dockerfile.dev:9 | no |  | `[{"where": "dockerfile", "at": ".github/workflows/Dockerfile.dev:9", "how": "literal"}]` |  |
| POSTGRES_USER | User of the PostgreSQL container. | no |  | tests | .github/workflows/docker-build-static.yml:200 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker-build-static.yml:200", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:273", "how": "literal"}, {"where": "deployment", "at": "example_configs/podman-quadlets/lldap-db.container:33", "how": "literal"}]` |  |
| POSTGRES_PASSWORD | Password of the PostgreSQL container. | yes |  | tests | .github/workflows/docker-build-static.yml:201 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker-build-static.yml:201", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:274", "how": "literal"}, {"where": "deployment", "at": "example_configs/podman-quadlets/lldap-db.container:32", "how": "literal"}]` |  |
| POSTGRES_DB | Database of the PostgreSQL container. | no |  | tests | .github/workflows/docker-build-static.yml:202 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker-build-static.yml:202", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:275", "how": "literal"}, {"where": "deployment", "at": "example_configs/podman-quadlets/lldap-db.container:31", "how": "literal"}]` |  |
| MARIADB_USER | User of the MariaDB container. | no |  | tests | .github/workflows/docker-build-static.yml:187 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker-build-static.yml:187", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:288", "how": "literal"}]` |  |
| MARIADB_PASSWORD | Password of the MariaDB container. | yes |  | tests | .github/workflows/docker-build-static.yml:188 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker-build-static.yml:188", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:289", "how": "literal"}]` |  |
| MARIADB_DATABASE | Database of the MariaDB container. | no |  | tests | .github/workflows/docker-build-static.yml:189 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker-build-static.yml:189", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:290", "how": "literal"}]` |  |
| MARIADB_ALLOW_EMPTY_ROOT_PASSWORD | Lets the root user of the MariaDB container have no password. | no |  | tests | .github/workflows/docker-build-static.yml:190 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker-build-static.yml:190", "how": "literal"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:291", "how": "literal"}]` |  |
| MYSQL_USER | User of the MySQL container. | no |  | tests | .github/workflows/docker-build-static.yml:302 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker-build-static.yml:302", "how": "literal"}]` |  |
| MYSQL_PASSWORD | Password of the MySQL container. | yes |  | tests | .github/workflows/docker-build-static.yml:303 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker-build-static.yml:303", "how": "literal"}]` |  |
| MYSQL_DATABASE | Database of the MySQL container. | no |  | tests | .github/workflows/docker-build-static.yml:304 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker-build-static.yml:304", "how": "literal"}]` |  |
| MYSQL_ALLOW_EMPTY_PASSWORD | Lets the root user of the MySQL container have no password. | no |  | tests | .github/workflows/docker-build-static.yml:305 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker-build-static.yml:305", "how": "literal"}]` |  |
| DOCKERHUB_USERNAME | Docker Hub account the images are pushed with. | no | . | release | .github/workflows/docker-build-static.yml:629, .github/workflows/docker-build-static.yml:671, .github/workflows/docker-build-static.yml:679 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker-build-static.yml:629", "how": "secret"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:671", "how": "secret"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:679", "how": "secret"}]` |  |
| DOCKERHUB_TOKEN | Token of the Docker Hub account. | yes | . | release | .github/workflows/docker-build-static.yml:630 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker-build-static.yml:630", "how": "secret"}]` |  |
| DOCKERHUB_PASSWORD | Password of the Docker Hub account, to update the descriptions. | yes | . | release | .github/workflows/docker-build-static.yml:672, .github/workflows/docker-build-static.yml:680 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker-build-static.yml:672", "how": "secret"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:680", "how": "secret"}]` |  |
| GITHUB_TOKEN | Token of the workflow, for the container registry and the release. | yes | . | release | .github/workflows/docker-build-static.yml:638, .github/workflows/docker-build-static.yml:771 | yes |  | `[{"where": "ci", "at": ".github/workflows/docker-build-static.yml:638", "how": "secret"}, {"where": "ci", "at": ".github/workflows/docker-build-static.yml:771", "how": "secret"}]` |  |
| CODECOV_TOKEN | Token of the coverage upload, which fails the job when it fails. | yes | . | tests | .github/workflows/rust.yml:116 | yes |  | `[{"where": "ci", "at": ".github/workflows/rust.yml:116", "how": "secret"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| lldap | Login | form | Msg::Submit | The login form of the web interface, with the administrator the server creates at its first start. | app/src/components/login.rs:197 | crates/sql-backend-handler/src/sql_opaque_handler.rs:150 | `{"from": "seed", "env": ["LLDAP_LDAP_USER_DN", "LLDAP_LDAP_USER_PASS"], "at": "server/src/main.rs:62", "user": "admin", "documented_in": "docs/install.md:28"}` | Login to the web interface, Session refresh, Logout, Password change, User list, User creation, User details display, User update, User deletion, Group list, Group creation, Group details display, Group update, Group deletion, Membership addition, Membership removal, User schema display, Group schema display, User attribute definition, Group attribute definition, User attribute removal, Group attribute removal |  |
| lldap | Login | form | Msg::Submit | The same form with a user who is not an administrator: there is no registration, so an administrator, the API or the bootstrap script creates the account. | app/src/components/login.rs:197 | crates/sql-backend-handler/src/sql_opaque_handler.rs:150 | `{"from": "seed", "env": [], "at": "scripts/bootstrap.sh:717"}` | Login to the web interface, Session refresh, Logout, User details display, User update, Password change |  |
| lldap |  | token | BearerAuth::from_request | The bearer token of the GraphQL API, also taken from the token cookie; it comes from the login routes. | server/src/graphql_server.rs:128 | server/src/auth_service.rs:601 | `{"from": "seed", "env": ["LLDAP_LDAP_USER_DN", "LLDAP_LDAP_USER_PASS"], "at": "server/src/main.rs:62", "user": "admin"}` | API request authorization, GraphQL query trial, Object class addition, Object class removal, Directory bootstrap from files, Directory import from another LDAP server |  |
| lldap |  | form | /simple/login | The plain login of the HTTP API, as the integration tests use it: their fixture starts the server with the administrator's password, and the client reads the two variables with its own defaults. | server/src/auth_service.rs:637 | server/src/auth_service.rs:440 | `{"from": "fixture", "env": ["LLDAP_LDAP_USER_DN", "LLDAP_LDAP_USER_PASS"], "at": "server/tests/common/fixture.rs:237", "user": "admin"}` | tests of lldap |  |
| lldap_ldap |  | basic | LdapBindCred::Simple | The simple bind of the LDAP port, with the administrator; anonymous and SASL binds are refused. | crates/ldap/src/password.rs:42 | crates/sql-backend-handler/src/sql_opaque_handler.rs:74 | `{"from": "seed", "env": ["LLDAP_LDAP_USER_DN", "LLDAP_LDAP_USER_PASS", "LLDAP_LDAP_BASE_DN"], "at": "server/src/main.rs:62", "user": "uid=admin,ou=people,dc=example,dc=com"}` | LDAP authentication, LDAP directory search, LDAP attribute comparison, LDAP schema discovery, LDAP entry creation, LDAP entry deletion, LDAP password change, tests of lldap |  |
| lldap_ldap |  | basic | ldapsearch -H ldap://localhost:3890 -LLL | The LDAP bind of the dummy user the pipeline creates and gives a password to. | .github/workflows/docker-build-static.yml:358 | crates/sql-backend-handler/src/sql_opaque_handler.rs:74 | `{"from": "fixture", "env": [], "at": ".github/workflows/docker-build-static.yml:353", "user": "dummyuser"}` | Database engine change test |  |
| lldap | Reset your password | token | /reset/step2/{token} | The token of the e-mailed link, valid ten minutes; when the e-mail cannot be sent the server logs it. | server/src/auth_service.rs:658 | server/src/auth_service.rs:238 | `{"from": "none", "env": [], "at": "server/src/sql_tcp_backend_handler.rs:142"}` | Password reset completion |  |
| lldap | Password tool | form | auth/simple/login | The administrator's name and password on the command line, or a token instead. | set-password/src/main.rs:50 | server/src/auth_service.rs:440 | `{"from": "seed", "env": ["LLDAP_LDAP_USER_DN", "LLDAP_LDAP_USER_PASS"], "at": "server/src/main.rs:62", "user": "admin"}` | Password setting from the command line |  |
| lldap | Bootstrap script | form | /auth/simple/login | The login of the bootstrap script, with the administrator of the server. | scripts/bootstrap.sh:100 | server/src/auth_service.rs:440 | `{"from": "seed", "env": ["LLDAP_ADMIN_USERNAME", "LLDAP_ADMIN_PASSWORD"], "at": "server/src/main.rs:62", "user": "admin", "documented_in": "example_configs/bootstrap/bootstrap.md:32"}` | Directory bootstrap from files |  |
| lldap | Migration tool | form | LLDAP_USERNAME | The prompts of the migration tool for the administrator of the target server. | migration-tool/src/lldap.rs:181 | crates/sql-backend-handler/src/sql_opaque_handler.rs:150 | `{"from": "seed", "env": ["LLDAP_LDAP_USER_DN", "LLDAP_LDAP_USER_PASS"], "at": "server/src/main.rs:62", "user": "admin"}` | Directory import from another LDAP server |  |
|  | Migration tool | basic | .simple_bind(&binddn, &password) | The bind DN and password of the LDAP server to import from, typed by the person. | migration-tool/src/ldap.rs:133 |  | `{"from": "external", "env": [], "at": "migration-tool/src/ldap.rs:95"}` | Directory import from another LDAP server | Source LDAP server |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| example_configs and docs are owned by no node, except as evidence | they are documentation: how other software is configured against the directory. example_configs/lldap-ha-auth.sh is a client of POST /auth/simple/login and POST /api/graphql that runs on a Home Assistant host, outside the system |
| flake.nix, flake.lock, .envrc, .devcontainer, config.toml, rust-toolchain.toml, .config, generate_secrets.sh, .github/copilot-setup-steps.yml and .github/copilot-instructions.md are owned by no node | development tooling: shells, toolchain, test runner settings, a generator of random secrets and instructions for a coding agent; .envrc was not opened |
| crates/test-utils, server/tests and the mocks of crates/opaque-handler take no part in a flow | test code: the integration tests start the compiled server and call it over HTTP and LDAP |
| no flow for the members of lldap_password_manager and lldap_strict_readonly | the permissions exist (crates/auth/src/access_control.rs) and are checked by the routes and the LDAP handlers, but no screen or tool is made for them: the interface only knows administrators and the others |
| the fields apiVersion and createGroup and the four object class mutations have no caller in the web interface | createGroup is called by the migration tool, the bootstrap script and the tests; the object class mutations and apiVersion are called by nothing in the repository |
| which database engine a deployment uses | database_url is a setting: SQLite is the default, PostgreSQL and MySQL are commented example addresses and the subject of the pipeline's tests |
| server/src/schema.rs is an empty file and server/src/mod.rs is included by nothing | main.rs declares its own modules; neither file is part of the program |
| prepare-release.sh copies app/main.js, which is not in the repository (the file is app/static/main.js) | read in the script: with set -e it stops there, so the flow «Release packing by hand» does not reach its archives as written |
| the passwords read by the migration tool are never sent to the server | migration-tool/src/ldap.rs reads userPassword and the tool prints whether a user has one, but insert_users_into_lldap sends only the user input |
| the deployment for Kubernetes is outside the repository | docs/install.md names another repository (Evantage-WS/lldap-kubernetes) |

### Of the graph

| what | class |
| --- | --- |
| the routes under /auth and /api are written without their prefix: the scope is in tcp_server.rs, the resource in auth_service.rs or graphql_server.rs, and /opaque/register is a second scope | nested_scope |
| /health is a closure inside http_config, and /pkg, /static and /static/fonts are static-file services: none of them has a handler function of its own | anonymous_handler |
| the three routes of main.js and of the two WebAssembly files accept any method: actix's web::route() without a guard | any_method |
| every GraphQL call of the interface is a generic call_graphql::<Document, _> whose document is a file named in a derive attribute, and one HTTP request in app/src/infra/api.rs sends them all: the join of a component to a resolver goes by the document's fields, camelCase in the document and snake_case in Rust | indirect_call |
| a web route and a page share a path space: the default route answers index.html for every unknown GET, and the fifteen routes of the yew router exist only in the browser | client_side_routing |
| the LDAP operations have no route text: the entry is a match on the variants of LdapOp, read by the ldap3_proto codec | protocol_without_routes |
| the handlers reach the database through traits with one generic implementation (AccessControlledBackendHandler<SqlBackendHandler>): the concrete function is found only by resolving the trait of the method | trait_dispatch |
| clients of the LDAP port and of the HTTP API outside the repository cannot be listed; example_configs names about ninety of them | external_callers |
| apiVersion and the four object class mutations have no caller in the repository | route_without_caller |
| the login page asks for spinner.gif with a relative address, which no static route answers (the file is served under /static): the default route gives index.html instead (app/src/components/login.rs, the image shown while the session is refreshed) | unmatched_request |
| prepare-release.sh copies app/main.js, which is not in the repository (it is app/static/main.js) | missing_file |
| app/pkg, target and the fetched libraries are built files, not in the repository: app/static/main.js imports /pkg/lldap_app.js | generated_code |
| the variables of the server are not read by name: figment maps every LLDAP_ variable on a field of Configuration (and _FILE variables through figment_file_provider_adapter); clap reads a second set with the same or other names, and ldap_host, http_host and healthcheck options of the command line are parsed but never copied into the configuration | dynamic_configuration |
| the database engine is chosen by the scheme of database_url at run time | address_from_environment |
| the hidden fields and controls of the attribute forms depend on the attribute schema stored in the database | dynamic_form |
| tests: 175 tests of cargo were counted by their attributes, and only the first line of each file is listed | enumeration |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| lldap_migration_tool | no tests | no file of migration-tool has a test attribute | no_tests |
| lldap_set_password | no tests | no file of set-password has a test attribute; the pipeline runs the binary once in the database change test | no_tests |
| lldap_access_control | no tests | no file of the crate has a test attribute | no_tests |
| lldap_auth | no tests | no file of the crate has a test attribute | no_tests |
| lldap_domain_model | no tests | no file of the crate has a test attribute | no_tests |
| lldap_frontend_options | no tests | no file of the crate has a test attribute | no_tests |
| lldap_opaque_handler | no tests | the crate only has a mock under cfg(test) | no_tests |
| lldap_app | no test drives the web interface (its screens included), the GraphQL Playground or GraphiQL | CONTRIBUTING.md says frontend changes have no test infrastructure; the only test of the crate is a unit test | no_ui_tests |
| lldap | no debug command | no launch configuration, and attaching to a Rust binary has no port convention; verbose and RUST_LOG are the declared means | no_debug |
| lldap_migration_tool | no debug command | as for the server | no_debug |
| lldap_set_password | no debug command | as for the server | no_debug |
| . | clippy (.github/workflows/rust.yml:69), fmt (.github/workflows/rust.yml:86), the coverage report cargo llvm-cov --no-run --lcov (.github/workflows/rust.yml:109), the images built by docker/build-push-action and the release archives (.github/workflows/docker-build-static.yml) | lint, format, report and release | other_kind |
| lldap | the check of schema.graphql in the pipeline (cargo run -- export_graphql_schema -o generated_schema.graphql, then diff, .github/workflows/rust.yml:49 and 51), the HEALTHCHECK of the images (Dockerfile:98), the healthcheck and send_test_email subcommands, and the conversion of the SQLite dump (.github/workflows/docker-build-static.yml:365, 384 and 404) | a check of a generated file, a probe of the container, operation of a running server and a move of data | other_kind |
| lldap | the signing secrets, the administrator's password, the database addresses with their passwords and the passwords of the dummy user are literals of the pipeline: .github/workflows/docker-build-static.yml:226, 229, 230, 239, 242, 243, 255, 256, 346, 347, 351, 354, 358, 370, 371, 378, 391, 392, 398, 410, 411, 417, 427, 430, 438, 441, 449, 452, 455, 457 and 459 | test values of service containers that live for one job; the argv of the commands replace them | secret_in_source |
|  | the passwords of the database containers: .github/workflows/docker-build-static.yml:188, 201, 274, 289 and 303, example_configs/podman-quadlets/lldap-db.container:32 and lldap.container:27 | test and example values | secret_in_source |
| lldap | lldap_config.docker_template.toml:120 gives key_seed a value, which a container started without LLDAP_KEY_SEED uses | a default of the template, the same for everyone who does not change it | secret_in_source |
| lldap | the integration tests write the seed, the secret and the administrator's password in server/tests/common/fixture.rs:235, 236 and 237, and a default password in server/tests/common/env.rs:33 | test values | secret_in_source |
| . | scripts/bootstrap.sh:8 gives the administrator's password a default | it stands where the variable is not set | secret_in_source |
| lldap | the default administrator's password that docs/install.md:28 and 141 and .github/copilot-instructions.md:52 name | the code has no such default: ldap_user_pass is empty and the first start stops without it (server/src/main.rs:54), and the template's line is commented. A distribution's package can set it | not_established |
| lldap_app | which wasm-opt wasm-pack uses | app/Cargo.toml passes it flags and names no version; .github/copilot-setup-steps.yml installs binaryen | not_established |
| . | whether cargo reads config.toml of the root | cargo reads .cargo/config.toml; the file asks for the lld linker and is in the root | not_established |
|  | the Kubernetes deployment and the packages of the distributions | docs/install.md names other repositories; the pipeline's lldap/rust-dev image is taken from Docker Hub | outside_repository |
