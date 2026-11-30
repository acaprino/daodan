# Opengist (`stack-opengist`)

Written by `python benchmarks/system-map/case_pages.py` from the references in `benchmarks/project-model/fixtures/real-stack-opengist/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/thomiceli/opengist |
| commit | 2acf3dae87f9c3d536e0a870787941bbd06d0b46 |
| licence | AGPL-3.0 |
| why | Echo and GORM Go server with a Vite, Tailwind and htmx front end declared by the root package.json, and a VitePress site in docs/ |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 121 |
| flows | 89 |
| flow steps | 357 |
| modules | 3 |
| entry points | 323 |
| routes joined to callers | 179 |
| external calls | 26 |
| stores | 35 |
| declared commands | 56 |
| proposed commands | 1 |
| environment variables | 93 |
| of which secret | 15 |
| logins | 16 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode | where |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Opengist | altro |  |  |  | A self-hosted pastebin powered by Git: one Go binary that serves a web app, a REST API and Git over HTTP and SSH, with a documentation site beside it. | . | `[{"at": "internal/cli/main.go:69", "has": "A self-hosted pastebin powered by Git."}]` |  |  |  |  |  |  |  |
| Web app | applicazione |  | Opengist | Browser | The server-rendered site a person opens: Go templates, htmx and TypeScript bundled by Vite, served by the Echo server. | templates, public, internal/web/server, internal/web/context, internal/web/handlers/gist, internal/web/handlers/auth, internal/web/handlers/settings, internal/web/handlers/admin, internal/web/handlers/util.go, internal/web/handlers/auth.go, internal/auth, internal/i18n, internal/render, internal/validator | `[{"at": "internal/web/server/router.go:32", "has": "r.GET(\"/\", gist.Create, logged)"}, {"at": "internal/web/server/renderer.go:240", "has": "templates.Files"}]` |  |  |  |  |  |  |  |
| Gists | funzionalità |  | Web app |  | The screens and routes of one gist: creation, view, edit, revisions, likes, forks, settings, embed and raw files. | internal/web/handlers/gist, internal/render, templates/partials/gist.html, templates/partials/gist_header.html, templates/partials/editor.html | `[{"at": "internal/web/server/router.go:194", "has": "r.SubGroup(\"/:user/:gistname\")"}]` |  |  |  |  |  |  |  |
| Create a new gist | schermata |  | Gists | Browser | The home page of a signed-in user: the editor form that creates a gist, with Markdown preview and file upload. | templates/pages/create.html, templates/partials/editor.html, public/ts/editor.ts, internal/web/handlers/gist/create.go, internal/web/handlers/gist/upload.go, internal/web/handlers/gist/gist.go::Preview | `[{"at": "internal/web/handlers/gist/create.go:23", "has": "ctx.Html(\"create.html\")"}]` | GET /, POST /, POST /preview, POST /upload, DELETE /upload/:uuid |  |  |  |  |  |  |
| Gist page | schermata |  | Gists | Browser | The page of one gist: its rendered files at a revision, with the like, fork, clone, embed and download controls. | templates/pages/gist.html, templates/partials/gist_header.html, public/ts/gist-checkbox.ts, internal/web/handlers/gist/gist.go::GistIndex, internal/web/handlers/gist/fork.go::Fork, internal/web/handlers/gist/like.go::Like, internal/web/handlers/gist/edit.go::Checkbox | `[{"at": "internal/web/handlers/gist/gist.go:49", "has": "ctx.Html(\"gist.html\")"}]` | GET /:user/:gistname, GET /:user/:gistname/rev/:revision, POST /:user/:gistname/like, POST /:user/:gistname/fork, PUT /:user/:gistname/checkbox |  |  |  |  |  |  |
| Edit gist | schermata |  | Gists | Browser | The editor of an existing gist's files; saving makes a new commit. | templates/pages/edit.html, internal/web/handlers/gist/edit.go::Edit, internal/web/handlers/gist/create.go::ProcessCreate | `[{"at": "internal/web/handlers/gist/edit.go:22", "has": "ctx.Html(\"edit.html\")"}]` | GET /:user/:gistname/edit, POST /:user/:gistname/edit |  |  |  |  |  |  |
| Revisions | schermata |  | Gists | Browser | The commit history of a gist with the diff of each revision. | templates/pages/revisions.html, internal/web/handlers/gist/revisions.go | `[{"at": "internal/web/handlers/gist/revisions.go:29", "has": "ctx.Html(\"revisions.html\")"}]` | GET /:user/:gistname/revisions |  |  |  |  |  |  |
| Likes | schermata |  | Gists | Browser | The users who liked a gist. | templates/pages/likes.html, internal/web/handlers/gist/like.go::Likes | `[{"at": "internal/web/handlers/gist/like.go:52", "has": "ctx.Html(\"likes.html\")"}]` | GET /:user/:gistname/likes |  |  |  |  |  |  |
| Forks | schermata |  | Gists | Browser | The forks of a gist. | templates/pages/forks.html, internal/web/handlers/gist/fork.go::Forks | `[{"at": "internal/web/handlers/gist/fork.go:88", "has": "ctx.Html(\"forks.html\")"}]` | GET /:user/:gistname/forks |  |  |  |  |  |  |
| Gist settings | schermata |  | Gists | Browser | The owner's page for a gist's title, URL, description, topics, visibility, archive state and deletion. | templates/pages/gist_settings.html, internal/web/handlers/gist/settings.go, internal/web/handlers/gist/edit.go::ToggleArchive, internal/web/handlers/gist/edit.go::EditVisibility, internal/web/handlers/gist/delete.go | `[{"at": "internal/web/handlers/gist/settings.go:18", "has": "ctx.Html(\"gist_settings.html\")"}]` | GET /:user/:gistname/settings, POST /:user/:gistname/metadata, POST /:user/:gistname/visibility, POST /:user/:gistname/archive, POST /:user/:gistname/delete |  |  |  |  |  |  |
| Embedded gist | servizio o API |  | Gists |  | A gist as a script another site includes (name ending in .js) or as JSON (name ending in .json). | internal/web/handlers/gist/gist.go::GistJs, internal/web/handlers/gist/gist.go::GistJson, templates/partials/gist_embed.html, public/ts/embed.ts, public/css/embed.css | `[{"at": "internal/web/handlers/gist/gist.go:183", "has": "gist_embed.html"}, {"at": "internal/web/server/middlewares.go:475", "has": "\".js\""}]` | GET /:user/:gistname |  |  |  |  |  |  |
| Raw files and archives | servizio o API |  | Gists |  | The files of a gist at a revision served raw, as a download, or all together as a zip archive. | internal/web/handlers/gist/download.go | `[{"at": "internal/web/server/router.go:204", "has": "gist.RawFile"}]` | GET /:user/:gistname/raw/:revision/:file, HEAD /:user/:gistname/raw/:revision/:file, GET /:user/:gistname/download/:revision/:file, HEAD /:user/:gistname/download/:revision/:file, GET /:user/:gistname/archive/:revision |  |  |  |  |  |  |
| Explore | funzionalità |  | Web app |  | The lists a person browses: gists of everyone or of one user, search results, topics and users. | internal/web/handlers/gist/all.go, internal/web/handlers/gist/topics.go, internal/web/handlers/gist/users.go, templates/partials/pagination.html, public/ts/gist-filter.ts | `[{"at": "internal/web/server/router.go:176", "has": "gist.AllGists"}]` |  |  |  |  |  |  |  |
| All gists | schermata |  | Explore | Browser | The list of gists in one of its modes: all, recently liked, recently forked, of one user, liked or forked by one user, of one topic; it also answers the search when no index is enabled. | templates/pages/all.html, internal/web/handlers/gist/all.go::AllGists | `[{"at": "internal/web/handlers/gist/all.go:207", "has": "ctx.Html(\"all.html\")"}]` | GET /-/all, GET /-/liked, GET /-/forked, GET /:user, GET /:user/-/liked, GET /:user/-/forked, GET /-/topics/:topic |  |  |  |  |  |  |
| Search results | schermata |  | Explore | Browser | The gists the code index finds for a query, with the languages as facets. | templates/pages/search.html, internal/web/handlers/gist/all.go::Search | `[{"at": "internal/web/handlers/gist/all.go:307", "has": "ctx.Html(\"search.html\")"}]` | GET /-/search |  |  |  |  |  |  |
| Topics | schermata |  | Explore | Browser | The topics with the number of gists of each. | templates/pages/topics.html, internal/web/handlers/gist/topics.go | `[{"at": "internal/web/handlers/gist/topics.go:31", "has": "ctx.Html(\"topics.html\")"}]` | GET /-/topics |  |  |  |  |  |  |
| Users | schermata |  | Explore | Browser | The users of the instance with the number of their gists. | templates/pages/explore_users.html, internal/web/handlers/gist/users.go | `[{"at": "internal/web/handlers/gist/users.go:57", "has": "ctx.Html(\"explore_users.html\")"}]` | GET /-/users |  |  |  |  |  |  |
| Sign-in | autenticazione |  | Web app |  | Everything that signs a person in: password or LDAP, OAuth providers, passkeys and TOTP. | internal/web/handlers/auth, internal/auth | `[{"at": "internal/web/server/router.go:48", "has": "auth.ProcessLogin"}]` |  |  |  |  |  |  |  |
| Login | schermata |  | Sign-in | Browser | The login form with username and password, the passkey button and the buttons of the configured OAuth providers. | templates/pages/auth_form.html, public/ts/webauthn.ts, internal/web/handlers/auth/password.go::Login, internal/web/handlers/auth/password.go::ProcessLogin, internal/web/handlers/auth/password.go::Logout, internal/web/handlers/auth/webauthn.go::BeginWebAuthnLogin, internal/web/handlers/auth/webauthn.go::FinishWebAuthnLogin, internal/auth/try_login.go, internal/auth/ldap, internal/auth/password | `[{"at": "internal/web/handlers/auth/password.go:114", "has": "ctx.Html(\"auth_form.html\")"}]` | GET /-/login, POST /-/login, GET /-/logout, POST /webauthn/login, POST /webauthn/login/finish |  |  |  |  |  |  |
| New account | schermata |  | Sign-in | Browser | The registration form, open or reached with an invitation code; the first account becomes administrator. | templates/pages/auth_form.html, internal/web/handlers/auth/password.go::Register, internal/web/handlers/auth/password.go::ProcessRegister | `[{"at": "internal/web/handlers/auth/password.go:33", "has": "auth.new-account"}]` | GET /-/register, POST /-/register |  |  |  |  |  |  |
| Multi-factor authentication | schermata |  | Sign-in | Browser | The second step of a login: a TOTP or recovery code, or a passkey. | templates/pages/mfa.html, internal/web/handlers/auth/mfa.go, internal/web/handlers/auth/totp.go::AssertTotp, internal/web/handlers/auth/webauthn.go::BeginWebAuthnAssertion, internal/web/handlers/auth/webauthn.go::FinishWebAuthnAssertion | `[{"at": "internal/web/handlers/auth/mfa.go:21", "has": "ctx.Html(\"mfa.html\")"}]` | GET /mfa, POST /mfa/totp/assertion, POST /webauthn/assertion, POST /webauthn/assertion/finish |  |  |  |  |  |  |
| Complete your registration | schermata |  | Sign-in | Browser | The form that creates the account of a person who signed in with an OAuth provider for the first time. | templates/pages/oauth_register.html, internal/web/handlers/auth/oauth.go::OauthRegister, internal/web/handlers/auth/oauth.go::ProcessOauthRegister | `[{"at": "internal/web/handlers/auth/oauth.go:177", "has": "ctx.Html(\"oauth_register.html\")"}]` | GET /oauth/register, POST /oauth/register |  |  |  |  |  |  |
| OAuth sign-in | autenticazione |  | Sign-in |  | The redirect to an OAuth or OpenID Connect provider, its callback, and the link or unlink of a provider account. | internal/web/handlers/auth/oauth.go::Oauth, internal/web/handlers/auth/oauth.go::OauthCallback, internal/web/handlers/auth/oauth.go::OauthUnlink, internal/auth/oauth | `[{"at": "internal/web/server/router.go:53", "has": "auth.OauthCallback"}]` | GET /oauth/:provider, GET /oauth/:provider/callback, GET /oauth/:provider/unlink |  |  |  |  |  |  |
| Settings | funzionalità |  | Web app |  | The pages where a signed-in user manages the account. | internal/web/handlers/settings | `[{"at": "internal/web/server/router.go:64", "has": "r.SubGroup(\"/-/settings\")"}]` |  |  |  |  |  |  |  |
| Account | schermata |  | Settings | Browser | Avatar, username, e-mail and deletion of the account. | templates/pages/settings_account.html, internal/web/handlers/settings/settings.go::UserAccount, internal/web/handlers/settings/account.go, internal/web/handlers/settings/avatar.go | `[{"at": "internal/web/handlers/settings/settings.go:20", "has": "ctx.Html(\"settings_account.html\")"}]` | GET /-/settings, POST /-/settings/email, POST /-/settings/avatar, DELETE /-/settings/avatar, PUT /-/settings/username, DELETE /-/settings/account |  |  |  |  |  |  |
| Authentication | schermata |  | Settings | Browser | Password, TOTP, passkeys and linked OAuth accounts of the user. | templates/pages/settings_authentication.html, templates/pages/totp.html, internal/web/handlers/settings/settings.go::UserAuthentication, internal/web/handlers/settings/auth.go, internal/web/handlers/auth/totp.go::BeginTotp, internal/web/handlers/auth/totp.go::FinishTotp, internal/web/handlers/auth/totp.go::DisableTotp, internal/web/handlers/auth/totp.go::RegenerateTotpRecoveryCodes, internal/web/handlers/auth/webauthn.go::BeginWebAuthnBinding, internal/web/handlers/auth/webauthn.go::FinishWebAuthnBinding | `[{"at": "internal/web/handlers/settings/settings.go:42", "has": "ctx.Html(\"settings_authentication.html\")"}]` | GET /-/settings/authentication, PUT /-/settings/password, DELETE /-/settings/passkeys/:id, GET /-/settings/totp/generate, POST /-/settings/totp/generate, DELETE /-/settings/totp, POST /-/settings/totp/regenerate, POST /webauthn/bind, POST /webauthn/bind/finish |  |  |  |  |  |  |
| SSH keys | schermata |  | Settings | Browser | The public SSH keys the user may use for Git over SSH. | templates/pages/settings_ssh.html, internal/web/handlers/settings/settings.go::UserSSHKeys, internal/web/handlers/settings/sshkey.go | `[{"at": "internal/web/handlers/settings/settings.go:56", "has": "ctx.Html(\"settings_ssh.html\")"}]` | GET /-/settings/ssh, POST /-/settings/ssh-keys, DELETE /-/settings/ssh-keys/:id |  |  |  |  |  |  |
| Access tokens | schermata |  | Settings | Browser | The personal access tokens of the user, with scope and expiry, for the API and for Git over HTTP. | templates/pages/settings_tokens.html, internal/web/handlers/settings/access_token.go | `[{"at": "internal/web/handlers/settings/access_token.go:26", "has": "ctx.Html(\"settings_tokens.html\")"}]` | GET /-/settings/access-tokens, POST /-/settings/access-tokens, DELETE /-/settings/access-tokens/:id |  |  |  |  |  |  |
| Style | schermata |  | Settings | Browser | Theme, editor and list preferences of the user. | templates/pages/settings_style.html, internal/web/handlers/settings/settings.go::UserStyle, internal/web/handlers/settings/settings.go::ProcessUserStyle | `[{"at": "internal/web/handlers/settings/settings.go:63", "has": "ctx.Html(\"settings_style.html\")"}]` | GET /-/settings/style, POST /-/settings/style |  |  |  |  |  |  |
| Admin panel | funzionalità |  | Web app |  | The pages only an administrator opens, under /-/admin-panel. | internal/web/handlers/admin | `[{"at": "internal/web/server/router.go:92", "has": "sB.Use(adminPermission)"}]` |  |  |  |  |  |  |  |
| General | schermata |  | Admin panel | Browser | Versions of Opengist, Go and Git and the counts of users, gists and SSH keys. | templates/pages/admin_index.html, internal/web/handlers/admin/admin.go::AdminIndex | `[{"at": "internal/web/handlers/admin/admin.go:59", "has": "ctx.Html(\"admin_index.html\")"}]` | GET /-/admin-panel |  |  |  |  |  |  |
| Actions - Admin panel | schermata |  | Admin panel | Browser | The maintenance actions with a run button each and their running state, polled every three seconds. | templates/pages/admin_actions.html, internal/web/handlers/admin/actions.go | `[{"at": "internal/web/handlers/admin/actions.go:69", "has": "ctx.Html(\"admin_actions.html\")"}]` | GET /-/admin-panel/actions, POST /-/admin-panel/sync-fs, POST /-/admin-panel/sync-db, POST /-/admin-panel/gc-repos, POST /-/admin-panel/sync-previews, POST /-/admin-panel/reset-hooks, POST /-/admin-panel/index-gists, POST /-/admin-panel/sync-languages, POST /-/admin-panel/delete-expired-gists, POST /-/admin-panel/sync-ssh-keys |  |  |  |  |  |  |
| Users - Admin panel | schermata |  | Admin panel | Browser | All users, with deletion. | templates/pages/admin_users.html, internal/web/handlers/admin/admin.go::AdminUsers, internal/web/handlers/admin/admin.go::AdminUserDelete | `[{"at": "internal/web/handlers/admin/admin.go:79", "has": "ctx.Html(\"admin_users.html\")"}]` | GET /-/admin-panel/users, POST /-/admin-panel/users/:user/delete |  |  |  |  |  |  |
| Gists - Admin panel | schermata |  | Admin panel | Browser | All gists, with deletion. | templates/pages/admin_gists.html, internal/web/handlers/admin/admin.go::AdminGists, internal/web/handlers/admin/admin.go::AdminGistDelete | `[{"at": "internal/web/handlers/admin/admin.go:97", "has": "ctx.Html(\"admin_gists.html\")"}]` | GET /-/admin-panel/gists, POST /-/admin-panel/gists/:gist/delete |  |  |  |  |  |  |
| Invitations - Admin panel | schermata |  | Admin panel | Browser | The invitation codes that let a person register when sign-up is closed. | templates/pages/admin_invitations.html, internal/web/handlers/admin/admin.go::AdminInvitations, internal/web/handlers/admin/admin.go::AdminInvitationsCreate, internal/web/handlers/admin/admin.go::AdminInvitationsDelete | `[{"at": "internal/web/handlers/admin/admin.go:166", "has": "ctx.Html(\"admin_invitations.html\")"}]` | GET /-/admin-panel/invitations, POST /-/admin-panel/invitations, POST /-/admin-panel/invitations/:id/delete |  |  |  |  |  |  |
| Configuration - Admin panel | schermata |  | Admin panel | Browser | The configuration in force and the switches of the instance: sign-up, required login, login form, Gravatar. | templates/pages/admin_config.html, internal/web/handlers/admin/admin.go::AdminConfig, internal/web/handlers/admin/admin.go::AdminSetConfig | `[{"at": "internal/web/handlers/admin/admin.go:139", "has": "ctx.Html(\"admin_config.html\")"}]` | GET /-/admin-panel/configuration, PUT /-/admin-panel/set-config |  |  |  |  |  |  |
| Error page | schermata |  | Web app | Browser | The page of an error or of an address no route serves. | templates/pages/error.html, internal/web/server/middlewares.go::errorHandler, internal/web/server/middlewares.go::noRouteFound | `[{"at": "internal/web/server/middlewares.go:125", "has": "\"error.html\""}, {"at": "internal/web/server/router.go:245", "has": "noRouteFound"}]` | ANY /* |  |  |  |  |  |  |
| Static assets | servizio o API |  | Web app |  | The bundled assets embedded in the binary, the custom assets and custom HTML pages of the data directory and the uploaded avatars. | public/fs_embed.go, public/fs_os.go, public/img | `[{"at": "internal/web/server/router.go:221", "has": "r.GET(\"/assets/*\""}, {"at": "internal/web/server/router.go:43", "has": "r.Static(\"/avatar\""}]` | GET /assets/*, GET /avatar/* |  |  |  |  |  |  |
| REST API | servizio o API |  | Opengist |  | The JSON API under /api, authenticated with personal access tokens. | internal/web/handlers/api | `[{"at": "internal/web/server/router.go:119", "has": "r.SubGroup(\"/api\")"}]` | ANY /api, ANY /api/* |  |  |  |  |  |  |
| Gists API | servizio o API |  | REST API |  | Routes that list, read, create, update, delete, fork and like gists. | internal/web/handlers/api/v1/gist.go, internal/web/handlers/api/v1/gist_commits.go, internal/web/handlers/api/v1/gist_edit.go, internal/web/handlers/api/v1/gist_forks.go, internal/web/handlers/api/v1/gist_like.go, internal/web/handlers/api/v1/gist_list.go, internal/web/handlers/api/v1/gist_raw.go, internal/web/handlers/api/v1/common.go, internal/web/handlers/api/v1/types/gist.go, internal/web/handlers/api/v1/types/gist_commit.go, internal/web/handlers/api/v1/types/gist_content.go, internal/db/gist_api.go | `[{"at": "internal/web/server/router.go:145", "has": "apiv1.CreateGist"}]` | GET /api/gists, POST /api/gists, GET /api/gists/public, GET /api/gists/liked, GET /api/gists/starred, GET /api/gists/forked, GET /api/gists/:uuid, PATCH /api/gists/:uuid, DELETE /api/gists/:uuid, GET /api/gists/:uuid/commits, GET /api/gists/:uuid/:sha, GET /api/gists/:uuid/forks, POST /api/gists/:uuid/forks, GET /api/gists/:uuid/like, GET /api/gists/:uuid/star, PUT /api/gists/:uuid/like, PUT /api/gists/:uuid/star, GET /api/gists/:uuid/files/:sha/:filename |  |  |  |  |  |  |
| Users API | servizio o API |  | REST API |  | Routes that read and update the caller's profile and read other users and their gists. | internal/web/handlers/api/v1/user.go, internal/web/handlers/api/v1/types/user.go, internal/web/handlers/api/v1/types/user_content.go, internal/db/user_api.go | `[{"at": "internal/web/server/router.go:154", "has": "apiv1.GetUser"}]` | GET /api/user, PATCH /api/user, GET /api/user/:id, GET /api/users/:username, GET /api/users/:username/gists, GET /api/users/:username/liked, GET /api/users/:username/starred, GET /api/users/:username/forked |  |  |  |  |  |  |
| OpenAPI specification | servizio o API |  | REST API |  | The OpenAPI description of the API, embedded in the binary and served as YAML. | internal/web/handlers/api/openapi.go, internal/web/handlers/api/openapi.yaml | `[{"at": "internal/web/server/router.go:166", "has": "/api/openapi.yaml"}]` | GET /api/openapi.yaml |  |  |  |  |  |  |
| Git server | servizio o API |  | Opengist |  | Clone, pull and push of gists with a Git client, over HTTP and over SSH, with the server-side hooks. | internal/web/handlers/git, internal/web/handlers/ipc, internal/ssh, internal/hooks, internal/ipc, internal/git, internal/cli/hook.go, internal/cli/keys.go, internal/cli/shell.go, internal/cli/subprocess.go | `[{"at": "internal/web/handlers/git/http.go:40", "has": "func GitHttp"}]` |  |  |  |  |  |  |  |
| Git over HTTP | servizio o API |  | Git server |  | The smart and dumb Git HTTP protocol on a gist's URL, and the /init URL that creates a gist by a push. | internal/web/handlers/git | `[{"at": "internal/web/server/router.go:242", "has": "git.GitHttp, gistSoftInit"}, {"at": "internal/web/handlers/git/http.go:24", "has": "git-upload-pack"}]` | ANY /init/*, ANY /:user/:gistname/* |  |  |  |  |  |  |
| Git over SSH | servizio o API |  | Git server |  | The SSH server built into the binary, on port 2222 by default: it accepts the public keys users registered and runs git-upload-pack and git-receive-pack. | internal/ssh/run.go, internal/ssh/git_ssh.go | `[{"at": "internal/ssh/run.go:53", "has": "Starting SSH server on ssh://"}]` |  |  |  |  |  |  |  |
| OpenSSH integration | servizio o API |  | Git server |  | The hidden commands opengist keys and opengist shell that the host's sshd runs, and the writer of the managed authorized_keys block, for Git over SSH in host mode. | internal/cli/keys.go, internal/cli/shell.go, internal/cli/subprocess.go, internal/ssh/authorized_keys.go, internal/ipc/keys.go, internal/ipc/shell.go | `[{"at": "internal/cli/keys.go:29", "has": "sshd AuthorizedKeysCommand"}, {"at": "internal/cli/shell.go:22", "has": "forced command"}]` |  |  |  |  |  |  |  |
| Git hooks | servizio o API |  | Git server |  | The pre-receive and post-receive hooks of every repository: the hidden command opengist hook, which forwards the push to the running server. | internal/hooks/hook.go, internal/hooks/pre_receive.go::PreReceive, internal/hooks/post_receive.go::PostReceive, internal/cli/hook.go, internal/ipc/hooks.go | `[{"at": "internal/git/commands.go:751", "has": "hook %s"}, {"at": "internal/cli/hook.go:11", "has": "Name:   \"hook\""}]` |  |  |  |  |  |  |  |
| Internal API | servizio o API |  | Git server |  | The routes under /api/ipc that the server's own subprocesses call with a token derived from the secret key. | internal/web/handlers/ipc, internal/ipc/ipc.go, internal/hooks/pre_receive.go::RunPreReceive, internal/hooks/post_receive.go::RunPostReceive | `[{"at": "internal/web/server/router.go:168", "has": "r.SubGroup(\"/api/ipc\", ipcAuth)"}]` | POST /api/ipc/hook/pre-receive, POST /api/ipc/hook/post-receive, POST /api/ipc/ssh/keys, POST /api/ipc/ssh/command |  |  |  |  |  |  |
| Command line | funzionalità |  | Opengist |  | The opengist command: start (the default), admin, version, and the hidden hook, keys and shell. | opengist.go, internal/cli | `[{"at": "internal/cli/main.go:72", "has": "&CmdVersion, &CmdStart, &CmdHook, &CmdAdmin, &CmdKeys, &CmdShell"}]` |  |  |  |  |  |  |  |
| Start command | funzionalità |  | Command line |  | opengist start: loads the configuration, prepares the data directory, opens the database and the index, and starts the HTTP server, the SSH server, the scheduler and the metrics server. | internal/cli/main.go | `[{"at": "internal/cli/main.go:34", "has": "Name:  \"start\""}]` |  |  |  |  |  |  |  |
| Admin commands | funzionalità |  | Command line |  | opengist admin create-user, reset-password and toggle-admin, which write the database directly. | internal/cli/admin.go | `[{"at": "internal/cli/admin.go:41", "has": "Name:  \"admin\""}]` |  |  |  |  |  |  |  |
| Maintenance actions | funzionalità |  | Opengist |  | The nine actions that keep repositories, database, index and SSH keys aligned; an administrator runs any of them and a scheduler runs two. | internal/actions | `[{"at": "internal/actions/actions.go:46", "has": "var registry = map[int]action"}]` |  |  |  |  |  |  |  |
| Expired gists cleanup | lavoro a orario |  | Maintenance actions |  | Every 12 hours deletes the gists whose expiry has passed. | internal/actions/actions.go::deleteExpiredGists, internal/db/gist_expiration.go | `[{"at": "internal/actions/actions.go:54", "has": "@every 12h"}]` |  |  |  |  |  |  |  |
| Authorized keys sync | lavoro a orario |  | Maintenance actions |  | Every 72 hours rewrites the managed block of the authorized_keys file, when SSH is in host mode with a file configured. | internal/actions/actions.go::syncSSHKeys | `[{"at": "internal/actions/actions.go:55", "has": "@every 72h"}]` |  |  |  |  |  |  |  |
| Monitoring endpoints | servizio o API |  | Opengist |  | What a monitor calls: the health check and the Prometheus metrics. | internal/web/handlers/health, internal/web/handlers/metrics | `[{"at": "internal/web/server/router.go:41", "has": "health.Healthcheck"}]` |  |  |  |  |  |  |  |
| Healthcheck | servizio o API |  | Monitoring endpoints |  | Answers whether the server and its database are up. | internal/web/handlers/health/healthcheck.go | `[{"at": "internal/web/handlers/health/healthcheck.go:19", "has": "db.Ping()"}]` | GET /healthcheck, HEAD /healthcheck |  |  |  |  |  |  |
| Metrics server | servizio o API |  | Monitoring endpoints |  | A second HTTP server, on port 6158 by default and off by default, that exposes Prometheus metrics. | internal/web/handlers/metrics | `[{"at": "internal/web/handlers/metrics/server.go:26", "has": "e.GET(\"/metrics\""}]` | GET /metrics |  |  |  |  |  |  |
| Configuration | funzionalità |  | Opengist |  | The settings of the instance, read from a YAML file and from OG_ environment variables, and the secret key. | internal/config, internal/session, config.yml | `[{"at": "internal/config/config.go:40", "has": "env:\"OG_SECRET_KEY\""}]` |  |  |  |  |  |  |  |
| Database | database |  | Opengist | SQLite, Postgres, Mysql | The relational database behind GORM: SQLite by default, PostgreSQL or MySQL by the scheme of db-uri; the schema is migrated at start. | internal/db/db.go, internal/db/migration.go, internal/db/types.go | `[{"at": "internal/db/db.go:169", "has": "db.AutoMigrate("}]` |  |  |  |  |  |  |  |
| User | entità |  | Database | Database | An account: username, password hash, e-mail, administrator flag, provider ids, avatar and style preferences. | internal/db/user.go, store:database/users | `[{"at": "internal/db/user.go:14", "has": "type User struct"}]` |  |  |  |  |  |  |  |
| Gist | entità |  | Database | Database | A gist: its uuid, title, URL, description, visibility, owner, counters, preview, expiry and archive flag; its files live in its Git repository. | internal/db/gist.go, store:database/gists | `[{"at": "internal/db/gist.go:70", "has": "type Gist struct"}]` |  |  |  |  |  |  |  |
| Like | entità |  | Database | Database | A user's like of a gist. | internal/db/gist.go::Like, store:database/likes | `[{"at": "internal/db/gist.go:99", "has": "type Like struct"}]` |  |  |  |  |  |  |  |
| Gist topic | entità |  | Database | Database | A topic given to a gist. | internal/db/gist_topic.go, store:database/gist_topics | `[{"at": "internal/db/gist_topic.go:3", "has": "type GistTopic struct"}]` |  |  |  |  |  |  |  |
| Gist language | entità |  | Database | Database | A programming language found in the files of a gist. | internal/db/gist_language.go, store:database/gist_languages | `[{"at": "internal/db/gist_language.go:3", "has": "type GistLanguage struct"}]` |  |  |  |  |  |  |  |
| Gist init queue entry | entità |  | Database | Database | A gist created by the first request of a push to /init, waiting for the push itself, with its token. | internal/db/gist_init_queue.go, store:database/gist_init_queues | `[{"at": "internal/db/gist_init_queue.go:12", "has": "type GistInitQueue struct"}]` |  |  |  |  |  |  |  |
| SSH key | entità |  | Database | Database | A public SSH key of a user. | internal/db/sshkey.go, store:database/ssh_keys | `[{"at": "internal/db/sshkey.go:11", "has": "type SSHKey struct"}]` |  |  |  |  |  |  |  |
| Access token | entità |  | Database | Database | A personal access token of a user, stored hashed, with scopes and expiry. | internal/db/access_token.go, store:database/access_tokens | `[{"at": "internal/db/access_token.go:21", "has": "type AccessToken struct"}]` |  |  |  |  |  |  |  |
| Passkey | entità |  | Database | Database | A WebAuthn credential of a user. | internal/db/webauth_credential.go, store:database/webauthn | `[{"at": "internal/db/webauth_credential.go:30", "has": "\"webauthn\""}]` |  |  |  |  |  |  |  |
| TOTP secret | entità |  | Database | Database | The encrypted TOTP secret of a user and its recovery codes. | internal/db/totp.go, store:database/totps | `[{"at": "internal/db/totp.go:16", "has": "type TOTP struct"}]` |  |  |  |  |  |  |  |
| Invitation | entità |  | Database | Database | An invitation code with its expiry and its number of uses. | internal/db/invitation.go, store:database/invitations | `[{"at": "internal/db/invitation.go:9", "has": "type Invitation struct"}]` |  |  |  |  |  |  |  |
| Admin setting | entità |  | Database | Database | A switch of the instance an administrator sets from the panel. | internal/db/admin_setting.go, store:database/admin_settings | `[{"at": "internal/db/admin_setting.go:7", "has": "type AdminSetting struct"}]` |  |  |  |  |  |  |  |
| Action lock | entità |  | Database | Database | The lease that lets one replica at a time run a maintenance action. | internal/db/action_lock.go, store:database/action_lock | `[{"at": "internal/db/action_lock.go:24", "has": "\"action_lock\""}]` |  |  |  |  |  |  |  |
| Migration version | entità |  | Database | Database | The version of the hand-written migrations already applied. | internal/db/migration.go::MigrationVersion, store:database/migration_versions | `[{"at": "internal/db/migration.go:10", "has": "type MigrationVersion struct"}]` |  |  |  |  |  |  |  |
| Search index | funzionalità |  | Opengist | Bleve index, Meilisearch | The code search of the gists: a Bleve index on disk by default, or a Meilisearch server, or none. | internal/index | `[{"at": "internal/index/indexer.go:61", "has": "NewBleveIndexer("}]` |  |  |  |  |  |  |  |
| Data directory | filesystem | external | Opengist |  | The folder where the server keeps everything it writes, ~/.opengist unless opengist-home says otherwise. |  | `[{"at": "internal/config/config.go:200", "has": "\".opengist\""}]` |  | internal/config/config.go:200, internal/cli/main.go:86 |  |  |  |  |  |
| Git repositories | filesystem | external | Data directory |  | One bare Git repository per gist under repos/<user>/<uuid>, and the temporary clones under tmp/repos used to commit from the web. |  | `[{"at": "internal/git/commands.go:23", "has": "ReposDirectory = \"repos\""}]` |  | internal/git/commands.go:37, internal/cli/main.go:120, internal/cli/main.go:123 |  |  |  |  |  |
| Sessions | filesystem | external | Data directory |  | The sessions of signed-in users as files under sessions/, with the key that encrypts them. |  | `[{"at": "internal/web/context/store.go:30", "has": "sessions.NewFilesystemStore("}]` |  | internal/web/context/store.go:30, internal/cli/main.go:117 |  |  |  |  |  |
| Uploads | filesystem | external | Data directory |  | The files uploaded in the editor, kept under uploads/ by a UUID until the gist is saved. |  | `[{"at": "internal/web/handlers/gist/upload.go:38", "has": "\"uploads\""}]` |  | internal/web/handlers/gist/upload.go:38 |  |  |  |  |  |
| Avatars | filesystem | external | Data directory |  | The avatar images users uploaded, under avatars/users/. |  | `[{"at": "internal/web/handlers/settings/avatar.go:26", "has": "\"avatars\", \"users\""}]` |  | internal/web/handlers/settings/avatar.go:26 |  |  |  |  |  |
| Custom assets | filesystem | external | Data directory |  | The logo, favicon and static pages the operator puts under custom/. |  | `[{"at": "internal/web/server/router.go:220", "has": "\"custom\""}]` |  | internal/web/server/router.go:220, internal/web/server/renderer.go:252 |  |  |  |  |  |
| Log file | filesystem | external | Data directory |  | opengist.log under log/, or under log-path. |  | `[{"at": "internal/config/config.go:265", "has": "opengist.log"}]` |  | internal/config/config.go:265 |  |  |  |  |  |
| Secret key file | filesystem | external | Data directory |  | opengist-secret.key, generated at the first start when no secret key is configured. |  | `[{"at": "internal/config/config.go:320", "has": "opengist-secret.key"}]` |  | internal/config/config.go:320 |  |  |  |  |  |
| SSH host key | filesystem | external | Data directory |  | The ed25519 host key of the built-in SSH server, under ssh/. |  | `[{"at": "internal/ssh/run.go:132", "has": "opengist-ed25519"}]` |  | internal/ssh/run.go:132 |  |  |  |  |  |
| Bleve index | filesystem | external | Data directory |  | The Bleve index folder opengist.index. |  | `[{"at": "internal/index/indexer.go:61", "has": "opengist.index"}]` |  | internal/index/indexer.go:61 |  |  |  |  |  |
| Symlinks | filesystem | external | Data directory |  | Stable links to the running binary and its configuration file under symlinks/, which the Git hooks and the authorized_keys lines call. |  | `[{"at": "internal/cli/main.go:175", "has": "\"symlinks\", \"opengist\""}]` |  | internal/cli/main.go:175, internal/cli/main.go:191 |  |  |  |  |  |
| Git global configuration | filesystem | external | Git server |  | The global Git configuration of the OS user, to which the server adds safe.directory and receive.advertisePushOptions at start. |  | `[{"at": "internal/git/config.go:35", "has": "\"config\", \"--global\""}]` |  | internal/git/config.go:35, internal/cli/main.go:109 |  |  |  |  |  |
| Configuration file | filesystem | external | Configuration |  | The YAML file given with --config; config.yml in the repository is its template. |  | `[{"at": "internal/config/config.go:331", "has": "os.Open(absolutePath)"}]` |  | internal/config/config.go:331, internal/cli/main.go:60 |  |  |  |  |  |
| HTTP socket and PID file | filesystem | external | Web app |  | The Unix socket the server listens on, and the file with its process id, when http.host is a path. |  | `[{"at": "internal/web/server/server.go:93", "has": "net.Listen(\"unix\", socketPath)"}]` |  | internal/web/server/server.go:93, internal/web/server/server.go:88 |  |  |  |  |  |
| Container secrets file | filesystem | external | Docker image |  | /run/secrets/opengist_secrets, whose variables the entry point exports when it exists. |  | `[{"at": "docker/entrypoint.sh:4", "has": "/run/secrets/opengist_secrets"}]` |  | docker/entrypoint.sh:4 |  |  |  |  |  |
| authorized_keys file | filesystem | external | Git server |  | The authorized_keys file of the host's OpenSSH, at the path of ssh.authorized-keys-file, in which the server keeps a block of its users' keys. |  | `[{"at": "internal/ssh/authorized_keys.go:78", "has": "config.C.SshAuthorizedKeysFile"}]` |  | internal/ssh/authorized_keys.go:78, internal/config/config.go:73 |  |  |  |  |  |
| Docs site | applicazione |  | Opengist | Browser | The documentation site opengist.io, a VitePress site built from Markdown and from the server's OpenAPI file. | docs | `[{"at": "docs/package.json:8", "has": "vitepress dev"}, {"at": "docs/.vitepress/config.mts:116", "has": "https://opengist.io"}]` |  |  |  |  |  |  |  |
| Home | schermata |  | Docs site | Browser | The landing page of the site. | docs/index.md, docs/.vitepress/theme/layouts/Home.vue, docs/.vitepress/theme/components/home | `[{"at": "docs/index.md:2", "has": "layout: home"}]` |  |  |  |  |  |  |  |
| Documentation | schermata |  | Docs site | Browser | The guides: installation, configuration, usage, administration and contributing. | docs/introduction.md, docs/installation.md, docs/installation, docs/update.md, docs/configuration, docs/usage, docs/administration, docs/contributing, docs/.vitepress/theme/components/SectionNav.vue | `[{"at": "docs/.vitepress/config.mts:51", "has": "Introduction"}]` |  |  |  |  |  |  |  |
| API Reference | schermata |  | Docs site | Browser | One page per operation and per schema of the REST API, generated from the server's OpenAPI file. | docs/api.md, docs/api, docs/.vitepress/openapi.ts, docs/.vitepress/openapi.data.ts, docs/.vitepress/theme/components/OpenApiOperation.vue, docs/.vitepress/theme/components/OpenApiSchema.vue, docs/.vitepress/theme/openapi.css | `[{"at": "docs/api.md:5", "has": "Opengist API Reference"}, {"at": "docs/.vitepress/openapi.ts:6", "has": "internal/web/handlers/api/openapi.yaml"}]` |  |  |  |  |  |  |  |
| Changelog | schermata |  | Docs site | Browser | The release notes, included from the repository's CHANGELOG.md. | docs/changelog.md, CHANGELOG.md | `[{"at": "docs/changelog.md:6", "has": "CHANGELOG.md"}]` |  |  |  |  |  |  |  |
| Docker image | altro |  | Opengist |  | The container image of the server (stage prod) and the development image (stage dev). | Dockerfile, docker, .dockerignore | `[{"at": "Dockerfile:71", "has": "ENTRYPOINT [\"./docker/entrypoint.sh\"]"}]` |  |  |  |  |  |  |  |
| Helm chart | altro |  | Opengist | Kubernetes | The chart that installs the server on Kubernetes as a Deployment or a StatefulSet, with optional PostgreSQL and Meilisearch charts. | helm/opengist | `[{"at": "helm/opengist/Chart.yaml:3", "has": "Opengist Helm chart for Kubernetes"}]` |  |  |  |  |  |  |  |
| Visitor | attore | external |  |  | A person who is not signed in: reads public gists unless the instance requires a login. |  | `[{"at": "internal/web/server/router.go:176", "has": "checkRequireLogin"}]` |  | internal/web/server/router.go:176, internal/web/server/middlewares.go:241 |  |  |  |  |  |
| Signed-in user | attore | external |  |  | A person with an account: creates, edits, likes and forks gists and manages the account. |  | `[{"at": "internal/web/server/router.go:66", "has": "sA.Use(logged)"}]` |  | internal/web/server/router.go:66, internal/web/server/middlewares.go:209 |  |  |  |  |  |
| Administrator | attore | external |  |  | A user with the administrator flag: opens the admin panel. |  | `[{"at": "internal/web/server/middlewares.go:202", "has": "user.IsAdmin"}]` |  | internal/web/server/router.go:92, internal/web/server/middlewares.go:199 |  |  |  |  |  |
| Operator | attore | external |  |  | The person who installs and runs the server and uses its command line. |  | `[{"at": "internal/cli/main.go:70", "has": "app.HelpName = \"opengist\""}]` |  | internal/cli/main.go:72, docs/administration/create-user.md |  |  |  |  |  |
| Browser | dispositivo | external |  |  | The web browser that shows the web app and the docs site. |  | `[{"at": "templates/layouts/base.html:53", "has": "ts/main.ts"}]` |  | templates/layouts/base.html:53, public/vite.config.js:21 |  |  |  |  |  |
| Git client | dispositivo | external |  |  | The git program of a person, which clones, pulls and pushes over HTTP or SSH. |  | `[{"at": "internal/web/handlers/git/http.go:112", "has": "\"git/\""}]` |  | internal/web/handlers/git/http.go:112, internal/ssh/run.go:107 |  |  |  |  |  |
| SQLite | database | external |  |  | The embedded SQLite engine that holds the database when db-uri is a file name. |  | `[{"at": "internal/db/db.go:239", "has": "sqlite.Open(dsn)"}]` |  | internal/db/db.go:239, config.yml:27, go.mod:11 | sqlite | provider | default database, a file in the data directory | embedded driver, no server |  |
| Postgres | database | external |  |  | A PostgreSQL server that holds the database when db-uri begins with postgres://. |  | `[{"at": "internal/db/db.go:259", "has": "postgres.Open(dsn)"}]` |  | internal/db/db.go:259, config.yml:25, helm/opengist/Chart.yaml:12, go.mod:40 | postgresql | provider | database server, an alternative to SQLite | database connection from db-uri |  |
| Mysql | database | external |  |  | A MySQL or MariaDB server that holds the database when db-uri begins with mysql://. |  | `[{"at": "internal/db/db.go:277", "has": "mysql.New(mysql.Config{"}]` |  | internal/db/db.go:277, config.yml:26, go.mod:39 | mysql | provider | database server, an alternative to SQLite | database connection from db-uri |  |
| Meilisearch | database | external |  |  | A Meilisearch server that holds the search index when index is meilisearch. |  | `[{"at": "internal/index/meilisearch.go:52", "has": "meilisearch.New(i.host"}]` |  | internal/index/meilisearch.go:52, config.yml:33, helm/opengist/Chart.yaml:16, go.mod:22 | meilisearch | provider | search engine, an alternative to the Bleve index | API calls with an API key |  |
| GitHub OAuth | autenticazione | external |  |  | GitHub as identity provider. |  | `[{"at": "internal/auth/oauth/github.go:23", "has": "github.New("}]` |  | internal/auth/oauth/github.go:23, internal/auth/oauth/github.go:68, config.yml:114 | github.oauth | provider | sign-in with a GitHub account and source of its public SSH keys | OAuth2 redirect and callback, then a public page read |  |
| GitLab OAuth | autenticazione | external |  |  | A GitLab instance as identity provider. |  | `[{"at": "internal/auth/oauth/gitlab.go:26", "has": "gitlab.NewCustomisedURL("}]` |  | internal/auth/oauth/gitlab.go:26, internal/auth/oauth/gitlab.go:74, config.yml:118 | gitlab.oauth | provider | sign-in with an account of a GitLab instance and source of its public SSH keys and avatar | OAuth2 redirect and callback, then public reads |  |
| Gitea | autenticazione | external |  |  | A Gitea instance as identity provider. |  | `[{"at": "internal/auth/oauth/gitea.go:23", "has": "gitea.NewCustomisedURL("}]` |  | internal/auth/oauth/gitea.go:23, internal/auth/oauth/gitea.go:71, config.yml:126 | gitea | provider | sign-in with an account of a Gitea instance and source of its public SSH keys | OAuth2 redirect and callback, then a public page read |  |
| OpenID Connect provider | autenticazione | external |  |  | The OpenID Connect provider whose discovery URL the configuration names. |  | `[{"at": "internal/auth/oauth/openid.go:28", "has": "openidConnect.New("}]` |  | internal/auth/oauth/openid.go:28, config.yml:138 |  | provider | sign-in with any OpenID Connect provider, with an optional administrators group | OpenID Connect with discovery and PKCE |  |
| LDAP directory | autenticazione | external |  |  | The LDAP server whose URL the configuration names. |  | `[{"at": "internal/auth/ldap/ldap.go:24", "has": "ldap.DialURL(config.C.LDAPUrl)"}]` |  | internal/auth/ldap/ldap.go:24, config.yml:146 |  | provider | password check for users without a local password | LDAP bind and search |  |
| Gravatar | servizio o API | external |  |  | Gravatar, unless an administrator disables it. |  | `[{"at": "internal/web/server/renderer.go:92", "has": "https://www.gravatar.com/avatar/"}]` |  | internal/web/server/renderer.go:92, internal/db/admin_setting.go:17 | gravatar | provider | avatar of a user from the hash of the e-mail | image URL the browser loads |  |
| Prometheus | servizio o API | external |  |  | A Prometheus server that scrapes the metrics server. |  | `[{"at": "internal/web/handlers/metrics/server.go:28", "has": "echoprometheus.NewHandler()"}]` |  | internal/web/handlers/metrics/server.go:28, config.yml:72, helm/opengist/templates/servicemonitor.yaml | prometheus | piattaforma di integrazione | collector of the server's metrics | scrapes GET /metrics on the metrics port |  |
| OpenSSH server | servizio o API | external |  |  | The sshd of the host. |  | `[{"at": "internal/cli/keys.go:25", "has": "AuthorizedKeysCommand /usr/local/bin/opengist"}]` |  | internal/cli/keys.go:25, internal/config/config.go:33, docs/administration/openssh.md |  | provider | the host's SSH daemon that carries Git over SSH when ssh.git-enabled is host | runs opengist keys and opengist shell as its commands |  |
| Github Actions | servizio o API | external |  |  | The CI of the project. |  | `[{"at": ".github/workflows/go.yml:1", "has": "Go CI"}]` |  | .github/workflows/go.yml, .github/workflows/release.yml, .github/workflows/docs.yml, .github/workflows/helm.yml | github.actions | provider | continuous integration and release | workflows started by pushes, tags and releases |  |
| GitHub | servizio o API | external |  |  | GitHub, where a published release receives the binaries. |  | `[{"at": ".github/workflows/release.yml:33", "has": "softprops/action-gh-release"}]` |  | .github/workflows/release.yml:33, docs/.vitepress/theme/components/home/Hero.vue:30 | github | provider | hosts the repository and its release assets, and counts its stars for the docs site | release assets uploaded by the CI, one public API call from the docs site |  |
| GitHub Container Registry | servizio o API | external |  |  | ghcr.io/thomiceli/opengist. |  | `[{"at": ".github/workflows/release.yml:56", "has": "ghcr.io/thomiceli/opengist"}]` |  | .github/workflows/release.yml:56, helm/opengist/values.yaml:19 |  | provider | registry of the container image | image push from the CI |  |
| Docker Hub | servizio o API | external |  |  | docker.io/thomiceli/opengist. |  | `[{"at": ".github/workflows/release.yml:57", "has": "docker.io/thomiceli/opengist"}]` |  | .github/workflows/release.yml:57 | docker-hub | provider | registry of the container image | image push from the CI |  |
| Kubernetes | servizio o API | external |  |  | A Kubernetes cluster. |  | `[{"at": "helm/opengist/templates/deployment.yaml:3", "has": "kind: Deployment"}]` |  | helm/opengist/templates/deployment.yaml:3, helm/opengist/templates/statefulset.yaml:69 | kubernetes | provider | cluster the Helm chart installs the server on | manifests rendered by Helm |  |
| Static site repository | altro | unseen |  |  | The repository from which the docs site and the Helm repository are served. |  | `[{"at": ".github/workflows/docs.yml:31", "has": "secrets.STATIC_REPO"}]` |  |  |  |  |  |  | the GitHub repository named by the CI secret STATIC_REPO; it receives the built docs site under srv/opengist and the packaged Helm chart under srv/helm (helm.opengist.io) |

## 4. Flows

### Gist creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, Create a new gist, Git repositories, Git hooks, Internal API, Gist, Gist topic, Gist language, Search index |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Create a new gist | submit of the form of the home page (POST /) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Gist | a new gist row |
| cambio di stato | Git repositories | a repository with its first commit |
| cambio di stato | Search index | the gist is searchable |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Create a new gist | gist form: files, title, visibility, expiry | attiva | templates/pages/create.html:5 | id="create" |
| 2 | Create a new gist | Git repositories | bare repository | scrive | internal/web/handlers/gist/create.go:172 | gist.InitRepository() |
| 3 | Create a new gist | Git repositories | first commit with the files | scrive | internal/web/handlers/gist/create.go:176 | gist.AddAndCommitFiles(&dto.Files) |
| 4 | Git repositories | Git hooks | pre-receive hook run by the push of the temporary clone | attiva | internal/git/commands.go:524 | "push" |
| 5 | Git hooks | Internal API | changed files of the commit | chiama | internal/ipc/hooks.go:30 | /api/ipc/hook/pre-receive |
| 6 | Create a new gist | Gist | gist row | scrive | internal/web/handlers/gist/create.go:181 | gist.Create() |
| 7 | Create a new gist | Gist topic | topics of the form | scrive | internal/db/gist.go:1187 | dto.TopicStrToSlice() |
| 8 | Create a new gist | Search index | gist to index | chiama | internal/web/handlers/gist/create.go:190 | gist.AddInIndex() |
| 9 | Create a new gist | Gist language | languages found in the files | scrive | internal/web/handlers/gist/create.go:191 | gist.UpdateLanguages() |
| 10 | Create a new gist | Gist | preview and number of files | scrive | internal/web/handlers/gist/create.go:192 | gist.UpdatePreviewAndCount(true) |

### File upload for a gist

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, Create a new gist, Uploads, Git repositories |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Create a new gist | a file chosen or dropped in the editor (POST /upload) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Uploads | the file waits under its UUID |
| cambio di stato | Git repositories | the file is committed when the gist is saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Create a new gist | file dropped in the editor | attiva | public/ts/editor.ts:412 | /upload |
| 2 | Create a new gist | Uploads | uploaded file under a UUID | scrive | internal/web/handlers/gist/upload.go:46 | os.Create(filePath) |
| 3 | Uploads | Git repositories | uploaded file moved into the commit | trasferisce | internal/db/gist.go:858 | git.MoveFileToRepository( |

### Gist view

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Gist page, Gist, Git repositories |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Gist page | GET /:user/:gistname |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Gist page | the rendered files of the gist |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Gist page | address of the gist | attiva | internal/web/server/router.go:197 | sC.GET("", gist.GistIndex) |
| 2 | Gist | Gist page | gist by user and name | legge | internal/web/server/middlewares.go:486 | db.GetGist(userName, gistName) |
| 3 | Git repositories | Gist page | files at the revision | legge | internal/web/handlers/gist/gist.go:33 | gist.Files(revision, true) |

### Gist edit

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, Edit gist, Git repositories, Git hooks, Internal API, Gist, Gist language, Search index |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Edit gist | save of the edit form (POST /:user/:gistname/edit) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Git repositories | a new revision |
| cambio di stato | Gist | preview, counters and languages updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Edit gist | changed files | attiva | templates/pages/edit.html:5 | /edit |
| 2 | Edit gist | Git repositories | new commit | scrive | internal/web/handlers/gist/create.go:176 | gist.AddAndCommitFiles(&dto.Files) |
| 3 | Edit gist | Gist | updated gist row | scrive | internal/web/handlers/gist/create.go:185 | gist.Update() |
| 4 | Git repositories | Git hooks | pre-receive hook run by the push of the temporary clone | attiva | internal/git/commands.go:524 | "push" |
| 5 | Git hooks | Internal API | changed files of the commit | chiama | internal/ipc/hooks.go:30 | /api/ipc/hook/pre-receive |
| 6 | Edit gist | Search index | gist to index | chiama | internal/web/handlers/gist/create.go:190 | gist.AddInIndex() |
| 7 | Edit gist | Gist language | languages found in the files | scrive | internal/web/handlers/gist/create.go:191 | gist.UpdateLanguages() |

### Gist metadata update

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, Gist settings, Gist, Gist topic, Search index |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Gist settings | save of the metadata form (POST /:user/:gistname/metadata) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Gist | new title, URL, description and topics |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Gist settings | title, URL, description, topics | attiva | templates/pages/gist_settings.html:13 | /metadata |
| 2 | Gist settings | Gist | updated gist row | scrive | internal/web/handlers/gist/settings.go:36 | gist.Update() |
| 3 | Gist settings | Gist topic | topics replaced | scrive | internal/db/gist.go:612 | Delete(&GistTopic{}) |
| 4 | Gist settings | Search index | gist to index | chiama | internal/web/handlers/gist/settings.go:39 | gist.AddInIndex() |

### Gist visibility change

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, Gist settings, Gist, Search index |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Gist settings | the visibility form (POST /:user/:gistname/visibility) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Gist | the new visibility |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Gist settings | public, unlisted or private | attiva | templates/pages/gist_settings.html:48 | /visibility |
| 2 | Gist settings | Gist | visibility | scrive | internal/web/handlers/gist/edit.go:85 | gist.UpdateNoTimestamps() |
| 3 | Gist settings | Search index | gist to index | chiama | internal/web/handlers/gist/edit.go:89 | gist.AddInIndex() |

### Gist archiving

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, Gist settings, Gist |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Gist settings | the archive button (POST /:user/:gistname/archive) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Gist | the gist is read-only, or writable again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Gist settings | archive or unarchive | attiva | templates/pages/gist_settings.html:70 | /archive |
| 2 | Gist settings | Gist | archived flag | scrive | internal/web/handlers/gist/edit.go:64 | gist.SetArchived(!gist.Archived) |

### Gist deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, Gist settings, Gist, Git repositories, Search index |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Gist settings | the delete button (POST /:user/:gistname/delete) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Gist | the gist is gone |
| cambio di stato | Git repositories | its repository is gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Gist settings | confirmed deletion | attiva | templates/pages/gist_settings.html:90 | /delete |
| 2 | Gist settings | Gist | gist row removed | scrive | internal/web/handlers/gist/delete.go:11 | gist.Delete() |
| 3 | Gist settings | Git repositories | repository removed | scrive | internal/db/gist.go:111 | gist.DeleteRepository() |
| 4 | Gist settings | Search index | gist id to remove | chiama | internal/web/handlers/gist/delete.go:14 | gist.RemoveFromIndex() |

### Gist fork

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, Gist page, Gist, Git repositories |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Gist page | the fork button (POST /:user/:gistname/fork) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Gist | a gist of the user that names its parent |
| cambio di stato | Git repositories | a copy of the repository |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Gist page | fork request | attiva | templates/partials/gist_header.html:40 | /fork |
| 2 | Gist page | Gist | forked gist row | scrive | internal/web/handlers/gist/fork.go:50 | newGist.CreateForked() |
| 3 | Gist page | Gist | fork counter of the parent | scrive | internal/web/handlers/gist/fork.go:57 | gist.IncrementForkCount() |
| 4 | Gist page | Git repositories | bare clone of the repository | scrive | internal/web/handlers/gist/fork.go:54 | gist.ForkClone( |

### Gist like

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, Gist page, Like, Gist |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Gist page | the like button (POST /:user/:gistname/like) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Like | the like exists or is removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Gist page | like or unlike | attiva | templates/partials/gist_header.html:25 | /like |
| 2 | Gist page | Like | like row added or removed | scrive | internal/db/gist.go:645 | Association("Likes").Append(user) |
| 3 | Gist page | Gist | like counter | scrive | internal/db/gist.go:640 | nb_likes |

### Gist list browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, All gists, Gist, Gist language |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | All gists | GET /-/all and the other list addresses |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | All gists | a page of gists with their previews |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | All gists | list mode, filters, sort and page | attiva | templates/pages/all.html:48 | method="GET" |
| 2 | Gist | All gists | gists visible to the reader | legge | internal/web/handlers/gist/all.go:118 | db.GetAllGistsForCurrentUserFiltered( |
| 3 | Gist language | All gists | languages for the filter | legge | internal/web/handlers/gist/all.go:111 | db.GetGistLanguages(currentUserId) |

### Gist search

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Search results, Search index, Bleve index, Meilisearch, Gist |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Search results | the search box of the header (GET /-/search) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Search results | the matching gists and the languages found |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Search results | search query | attiva | templates/layouts/base.html:94 | /-/search |
| 2 | Search results | Search index | query with its fields | chiama | internal/web/handlers/gist/all.go:269 | index.SearchGists( |
| 3 | Bleve index | Search index | search request | legge | internal/index/bleve.go:365 | index.Search(s) |
| 4 | Search index | Meilisearch | search request | chiama | internal/index/meilisearch.go:215 | index.Search(query, searchRequest) |
| 5 | Gist | Search results | gists by the ids found | legge | internal/web/handlers/gist/all.go:285 | db.GetAllGistsByIds(gistsIds) |

### Gist embedding

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Visitor, Embedded gist, Gist, Git repositories |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Embedded gist | GET /:user/:gistname.js, or .json |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Embedded gist | JavaScript that writes the rendered gist, or its JSON |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Embedded gist | script request from the page that embeds the gist | chiama | internal/web/server/middlewares.go:522 | <script src="%s"></script> |
| 2 | Gist | Embedded gist | gist by user and name | legge | internal/web/server/middlewares.go:486 | db.GetGist(userName, gistName) |
| 3 | Git repositories | Embedded gist | files at HEAD | legge | internal/web/handlers/gist/gist.go:171 | gist.Files("HEAD", true) |

### Raw file download

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Gist page, Raw files and archives, Git repositories |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Gist page | the Raw and Download links of a file and the archive button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Raw files and archives | the file, or a zip of the revision |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Gist page | click on Raw, Download or the zip button | attiva | templates/pages/gist.html:33 | /raw/ |
| 2 | Gist page | Raw files and archives | revision and file name | chiama | templates/pages/gist.html:46 | /download/ |
| 3 | Git repositories | Raw files and archives | file content at the revision | legge | internal/web/handlers/gist/download.go:15 | gist.File(ctx.Param("revision") |

### Git clone over HTTP

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Git client, Git over HTTP, Gist, User, Access token, Git repositories |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Git over HTTP | GET /:user/:gistname/info/refs and POST /:user/:gistname/git-upload-pack |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Git over HTTP | the objects of the repository |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Git client | Git over HTTP | info/refs and upload-pack requests | chiama | internal/web/handlers/git/http.go:24 | git-upload-pack |
| 2 | Gist | Git over HTTP | gist by user and name | legge | internal/web/server/middlewares.go:555 | db.GetGist(userName, gistName) |
| 3 | User | Git over HTTP | credentials, for a private gist or when login is required | legge | internal/web/handlers/git/auth.go:28 | auth.TryAuthentication(username, password) |
| 4 | Access token | Git over HTTP | access token given as the password | legge | internal/web/handlers/git/auth.go:39 | auth.TryAuthenticationWithAccessToken( |
| 5 | Git repositories | Git over HTTP | loose objects, packs and refs of the dumb protocol | legge | internal/web/handlers/git/dumb.go:54 | ctx.File(gitFile) |
| 6 | Git repositories | Git over HTTP | pack of the repository | legge | internal/web/handlers/git/pack.go:55 | exec.Command("git", serviceType, "--stateless-rpc" |

### Git push over HTTP

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Git client, Git over HTTP, User, Access token, Git repositories, Git hooks, Internal API, Gist, Search index |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Git over HTTP | POST /:user/:gistname/git-receive-pack |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Git repositories | the new commits |
| cambio di stato | Gist | the gist row follows the push |
| cambio di stato | Search index | the gist is indexed again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Git client | Git over HTTP | receive-pack request with basic credentials | chiama | internal/web/handlers/git/http.go:25 | git-receive-pack |
| 2 | User | Git over HTTP | password of the owner, in the database or in LDAP | legge | internal/web/handlers/git/auth.go:28 | auth.TryAuthentication(username, password) |
| 3 | Access token | Git over HTTP | access token given as the password | legge | internal/web/handlers/git/auth.go:39 | auth.TryAuthenticationWithAccessToken( |
| 4 | Git over HTTP | Git repositories | pushed objects and refs | scrive | internal/web/handlers/git/pack.go:55 | exec.Command("git", serviceType, "--stateless-rpc" |
| 5 | Git repositories | Git hooks | pre-receive and post-receive hook run | attiva | internal/git/commands.go:751 | hook %s |
| 6 | Git hooks | Internal API | changed files of the push, before it is accepted | chiama | internal/ipc/hooks.go:30 | /api/ipc/hook/pre-receive |
| 7 | Git hooks | Internal API | updated refs and push options | chiama | internal/ipc/hooks.go:55 | /api/ipc/hook/post-receive |
| 8 | Internal API | Gist | visibility, title, URL, description, topics and expiry from push options; preview and number of files | scrive | internal/hooks/post_receive.go:149 | gist.UpdatePreviewAndCount(true) |
| 9 | Internal API | Search index | gist to index | chiama | internal/hooks/post_receive.go:153 | gist.AddInIndex() |

### Gist creation by Git push

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Git client, Git over HTTP, User, Gist, Gist init queue entry, Git repositories, Git hooks, Internal API, Search index |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Git over HTTP | GET /init/info/refs, then the redirected receive-pack request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Gist | a gist made from the pushed repository |
| cambio di stato | Git repositories | its repository with the pushed commits |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Git client | Git over HTTP | push to the /init address | chiama | internal/web/server/router.go:116 | r.Any("/init/*", git.GitHttp |
| 2 | User | Git over HTTP | credentials of the pusher | legge | internal/web/handlers/git/init.go:52 | authOrFail(ctx, username, password |
| 3 | Git over HTTP | Git repositories | new bare repository | scrive | internal/web/handlers/git/init.go:149 | gist.InitRepository() |
| 4 | Git over HTTP | Gist | new gist row | scrive | internal/web/handlers/git/init.go:153 | gist.Create() |
| 5 | Git over HTTP | Gist init queue entry | gist, user and one-push token | scrive | internal/web/handlers/git/init.go:91 | db.AddInitGistToQueue(gist.ID, user.ID, token) |
| 6 | Gist init queue entry | Git over HTTP | entry of the token, consumed by the receive-pack request | legge | internal/web/handlers/git/init.go:107 | db.PopInitGistByToken(token) |
| 7 | Git over HTTP | Git repositories | pushed objects and refs | scrive | internal/web/handlers/git/pack.go:55 | exec.Command("git", serviceType, "--stateless-rpc" |
| 8 | Git repositories | Git hooks | pre-receive and post-receive hook run | attiva | internal/git/commands.go:751 | hook %s |
| 9 | Git hooks | Internal API | updated refs and push options | chiama | internal/ipc/hooks.go:55 | /api/ipc/hook/post-receive |
| 10 | Internal API | Gist | metadata from push options, preview and number of files | scrive | internal/hooks/post_receive.go:149 | gist.UpdatePreviewAndCount(true) |
| 11 | Internal API | Search index | gist to index | chiama | internal/hooks/post_receive.go:153 | gist.AddInIndex() |

### Gist creation by push to a new address

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Git client, Git over HTTP, User, Gist, Git repositories |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Git over HTTP | GET /:user/:gistname/info/refs?service=git-receive-pack for an unknown gist |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Gist | a gist named as the pushed address |
| cambio di stato | Git repositories | its repository with the pushed commits |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Git client | Git over HTTP | push to /<user>/<name> of a gist that does not exist | chiama | internal/web/server/router.go:242 | git.GitHttp, gistSoftInit |
| 2 | User | Git over HTTP | credentials of the pusher | legge | internal/web/handlers/git/access.go:60 | authOrFail(ctx, username, password |
| 3 | Git over HTTP | Git repositories | new bare repository | scrive | internal/web/handlers/git/init.go:149 | gist.InitRepository() |
| 4 | Git over HTTP | Gist | new gist row with the name as its URL | scrive | internal/web/handlers/git/access.go:73 | createGist(user, pathParts[1]) |
| 5 | Git over HTTP | Git repositories | pushed objects and refs | scrive | internal/web/handlers/git/pack.go:55 | exec.Command("git", serviceType, "--stateless-rpc" |

### Git clone over SSH

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Git client, Git over SSH, SSH key, Gist, Git repositories |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Git over SSH | an exec request with git-upload-pack on an SSH session of the built-in server |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Git over SSH | the objects of the repository |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Git client | Git over SSH | SSH session with a public key and git-upload-pack | chiama | internal/ssh/run.go:114 | RunGitCommand(ch, ch, ch, payloadCmd, key, ip) |
| 2 | SSH key | Git over SSH | offered public key | legge | internal/ssh/run.go:29 | db.SSHKeyDoesExists(strKey) |
| 3 | Gist | Git over SSH | gist named by the command | legge | internal/ssh/git_ssh.go:41 | db.GetGist(userName, gistName) |
| 4 | SSH key | Git over SSH | key of the user, for a private gist or when login is required | legge | internal/ssh/git_ssh.go:69 | db.SSHKeyExistsForUser(key |
| 5 | Git repositories | Git over SSH | pack of the repository | legge | internal/ssh/git_ssh.go:103 | exec.Command("git", verb, repositoryPath) |

### Git push over SSH

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Git client, Git over SSH, SSH key, Gist, Git repositories, Git hooks, Internal API, Search index |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Git over SSH | an exec request with git-receive-pack on an SSH session of the built-in server |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Git repositories | the new commits |
| cambio di stato | Gist | the gist row follows the push |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Git client | Git over SSH | SSH session with a public key and a git command | chiama | internal/ssh/run.go:114 | RunGitCommand(ch, ch, ch, payloadCmd, key, ip) |
| 2 | SSH key | Git over SSH | offered public key | legge | internal/ssh/run.go:29 | db.SSHKeyDoesExists(strKey) |
| 3 | Gist | Git over SSH | gist named by the command | legge | internal/ssh/git_ssh.go:41 | db.GetGist(userName, gistName) |
| 4 | SSH key | Git over SSH | key of the gist's owner | legge | internal/ssh/git_ssh.go:69 | db.SSHKeyExistsForUser(key |
| 5 | Git over SSH | SSH key | time of the last use | scrive | internal/ssh/git_ssh.go:78 | db.SSHKeyLastUsedNow(pubKey.Content) |
| 6 | Git over SSH | Git repositories | pushed objects and refs | scrive | internal/ssh/git_ssh.go:103 | exec.Command("git", verb, repositoryPath) |
| 7 | Git repositories | Git hooks | pre-receive hook run | attiva | internal/git/commands.go:751 | hook %s |
| 8 | Git hooks | Internal API | changed files of the push, before it is accepted | chiama | internal/ipc/hooks.go:30 | /api/ipc/hook/pre-receive |
| 9 | Git over SSH | Gist | last activity, preview and number of files | scrive | internal/ssh/git_ssh.go:131 | gist.UpdatePreviewAndCount(false) |
| 10 | Git over SSH | Search index | gist to index | chiama | internal/ssh/git_ssh.go:132 | gist.AddInIndex() |

### Git access through OpenSSH

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Git client, OpenSSH server, authorized_keys file, OpenSSH integration, Internal API, SSH key, Gist, Git repositories, Git hooks, Search index |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | OpenSSH integration | opengist keys and opengist shell, run by sshd |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | OpenSSH integration | the objects of the repository, on a clone |
| cambio di stato | Git repositories | the new commits, on a push |
| cambio di stato | Gist | the gist row follows the push |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Git client | OpenSSH server | SSH session with a public key and a git command | chiama | internal/cli/keys.go:25 | AuthorizedKeysCommand |
| 2 | authorized_keys file | OpenSSH server | keys of the managed block, when no AuthorizedKeysCommand is set | legge | docs/administration/openssh.md:91 | authorized_keys |
| 3 | OpenSSH server | OpenSSH integration | type and content of the offered key | attiva | internal/cli/keys.go:28 | Name:   "keys" |
| 4 | OpenSSH integration | Internal API | public key to resolve | chiama | internal/ipc/keys.go:21 | /api/ipc/ssh/keys |
| 5 | SSH key | Internal API | key by its content | legge | internal/web/handlers/ipc/ssh.go:25 | db.GetSSHKeyByContent(req.Key) |
| 6 | OpenSSH server | OpenSSH integration | forced command with the key id and SSH_ORIGINAL_COMMAND | attiva | internal/cli/shell.go:21 | Name:      "shell" |
| 7 | OpenSSH integration | Internal API | key id and git command to authorize | chiama | internal/ipc/shell.go:27 | /api/ipc/ssh/command |
| 8 | Gist | Internal API | gist named by the command and its owner | legge | internal/web/handlers/ipc/ssh.go:50 | ssh.AuthorizeGitCommand(req.Command |
| 9 | OpenSSH integration | Git repositories | pack sent or received | scrive | internal/cli/shell.go:68 | exec.Command("git", resp.Verb, resp.RepoPath) |
| 10 | Git repositories | Git hooks | pre-receive and post-receive hook run on a push | attiva | internal/git/commands.go:751 | hook %s |
| 11 | Git hooks | Internal API | updated refs and push options, for the gist id the shell sets | chiama | internal/cli/shell.go:70 | OPENGIST_REPOSITORY_ID= |
| 12 | Internal API | Gist | metadata from push options, preview and number of files | scrive | internal/hooks/post_receive.go:149 | gist.UpdatePreviewAndCount(true) |
| 13 | Internal API | Search index | gist to index | chiama | internal/hooks/post_receive.go:153 | gist.AddInIndex() |

### Password login

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Login, User, LDAP directory, Passkey, TOTP secret, Sessions, Multi-factor authentication |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login | submit of the login form (POST /-/login) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Sessions | the person is signed in |
| valore mostrato | Multi-factor authentication | the second step, when the user has one |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Login | username and password | attiva | templates/pages/auth_form.html:22 | method="post" |
| 2 | User | Login | user by username and its password hash | legge | internal/auth/try_login.go:23 | db.GetUserByUsername(username) |
| 3 | Login | LDAP directory | bind as the user, when the user has no local password | chiama | internal/auth/try_login.go:85 | ldap.Authenticate(username, password) |
| 4 | Login | User | account created at the first LDAP login | scrive | internal/auth/try_login.go:106 | user.Create() |
| 5 | Passkey | Login | whether the user has a passkey | legge | internal/db/user.go:318 | db.Model(&WebAuthnCredential{}) |
| 6 | TOTP secret | Login | whether the user has TOTP on | legge | internal/db/user.go:323 | db.Model(&TOTP{}) |
| 7 | Login | Multi-factor authentication | pending login of a user with a passkey or TOTP | attiva | internal/web/handlers/auth/password.go:151 | ctx.RedirectTo("/mfa") |
| 8 | Login | Sessions | session of the user, one year | scrive | internal/web/handlers/auth/password.go:156 | ctx.SaveSession(sess) |

### Account registration

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, New account, Invitation, User, Sessions |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | New account | submit of the registration form (POST /-/register) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User | a new account |
| cambio di stato | Sessions | the person is signed in |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | New account | username and password, with an invitation code in the address | attiva | internal/web/server/router.go:46 | auth.ProcessRegister |
| 2 | Invitation | New account | invitation by its code | legge | internal/web/handlers/auth/password.go:44 | db.GetInvitationByCode(code) |
| 3 | New account | Invitation | one more use of the code | scrive | internal/web/handlers/auth/password.go:98 | invitation.Use() |
| 4 | New account | User | new user, administrator when it is the first | scrive | internal/web/handlers/auth/password.go:87 | user.Create() |
| 5 | New account | Sessions | session of the new user | scrive | internal/web/handlers/auth/password.go:104 | ctx.SaveSession(sess) |

### OAuth login

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Login, OAuth sign-in, GitHub OAuth, GitLab OAuth, Gitea, OpenID Connect provider, User, Sessions, Complete your registration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login | a provider button (GET /oauth/:provider) |
| rotta | OAuth sign-in | GET /oauth/:provider/callback, called by the provider's redirect |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Sessions | the person is signed in |
| valore mostrato | Complete your registration | the registration form, at the first sign-in |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Login | click on a provider button | attiva | templates/pages/auth_form.html:62 | /oauth/github |
| 2 | Login | OAuth sign-in | provider chosen | chiama | internal/web/server/router.go:52 | r.GET("/oauth/:provider", auth.Oauth) |
| 3 | OAuth sign-in | GitHub OAuth | authorization request and code exchange | chiama | internal/auth/oauth/github.go:23 | github.New( |
| 4 | OAuth sign-in | GitLab OAuth | authorization request and code exchange | chiama | internal/auth/oauth/gitlab.go:26 | gitlab.NewCustomisedURL( |
| 5 | OAuth sign-in | Gitea | authorization request and code exchange | chiama | internal/auth/oauth/gitea.go:23 | gitea.NewCustomisedURL( |
| 6 | OAuth sign-in | OpenID Connect provider | authorization request with PKCE and code exchange | chiama | internal/auth/oauth/openid.go:28 | openidConnect.New( |
| 7 | GitHub OAuth | OAuth sign-in | redirect with the authorization code | chiama | internal/auth/oauth/github.go:26 | /oauth/github/callback |
| 8 | GitLab OAuth | OAuth sign-in | redirect with the authorization code | chiama | internal/auth/oauth/gitlab.go:29 | /oauth/gitlab/callback |
| 9 | Gitea | OAuth sign-in | redirect with the authorization code | chiama | internal/auth/oauth/gitea.go:26 | /oauth/gitea/callback |
| 10 | OpenID Connect provider | OAuth sign-in | redirect with the authorization code | chiama | internal/auth/oauth/openid.go:31 | /oauth/openid-connect/callback |
| 11 | User | OAuth sign-in | user by provider id | legge | internal/web/handlers/auth/oauth.go:118 | db.GetUserByProvider(user.UserID, provider.GetProvider()) |
| 12 | OAuth sign-in | User | administrator flag, from the OpenID Connect group | scrive | internal/web/handlers/auth/oauth.go:150 | userDB.Update() |
| 13 | OAuth sign-in | Sessions | session of the user | scrive | internal/web/handlers/auth/oauth.go:157 | ctx.SaveSession(sess) |
| 14 | OAuth sign-in | Complete your registration | provider identity of a person without an account | attiva | internal/web/handlers/auth/oauth.go:144 | ctx.RedirectTo("/oauth/register") |

### OAuth account registration

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Complete your registration, Invitation, User, GitHub OAuth, GitLab OAuth, Gitea, SSH key, Sessions |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Complete your registration | submit of the form (POST /oauth/register) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User | a new account linked to the provider |
| cambio di stato | SSH key | the provider's keys are registered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Complete your registration | chosen username and e-mail | attiva | templates/pages/oauth_register.html:14 | method="post" |
| 2 | Invitation | Complete your registration | invitation kept in the session, when sign-up is closed | legge | internal/web/handlers/auth/oauth.go:25 | db.GetInvitationByID(invitationID) |
| 3 | Complete your registration | GitLab OAuth | avatar of the account | chiama | internal/auth/oauth/gitlab.go:90 | /api/v4/avatar |
| 4 | Complete your registration | Invitation | one more use of the code | scrive | internal/web/handlers/auth/oauth.go:273 | invitation.Use() |
| 5 | Complete your registration | User | new user with the provider id | scrive | internal/web/handlers/auth/oauth.go:253 | userDB.Create() |
| 6 | Complete your registration | GitHub OAuth | public SSH keys of the account | chiama | internal/auth/oauth/github.go:68 | .keys |
| 7 | Complete your registration | GitLab OAuth | public SSH keys of the account | chiama | internal/auth/oauth/gitlab.go:74 | .keys |
| 8 | Complete your registration | Gitea | public SSH keys of the account | chiama | internal/auth/oauth/gitea.go:71 | .keys |
| 9 | Complete your registration | SSH key | keys imported from the provider | scrive | internal/web/handlers/auth/oauth.go:289 | sshKey.Create() |
| 10 | Complete your registration | Sessions | session of the new user | scrive | internal/web/handlers/auth/oauth.go:304 | sess.Values["user"] = userDB.ID |

### Multi-factor verification

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Multi-factor authentication, TOTP secret, Passkey, Sessions |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Multi-factor authentication | submit of the code, or the passkey button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Sessions | the person is signed in |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Multi-factor authentication | TOTP or recovery code, or a passkey assertion | attiva | templates/pages/mfa.html:30 | /mfa/totp/assertion |
| 2 | TOTP secret | Multi-factor authentication | secret and recovery codes of the user | legge | internal/web/handlers/auth/totp.go:125 | userTotp.ValidateCode(dto.Code) |
| 3 | Passkey | Multi-factor authentication | credentials of the user | legge | internal/web/handlers/auth/webauthn.go:139 | webauthn.FinishLogin(ogUser, sessionData |
| 4 | Multi-factor authentication | Sessions | session of the user | scrive | internal/web/handlers/auth/totp.go:143 | sess.Values["user"] = userId |

### Passkey login

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Login, Passkey, Sessions |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login | the Login with passkey button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Sessions | the person is signed in |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Login | passkey chosen in the browser | attiva | public/ts/webauthn.ts:102 | /webauthn/${loginMethod} |
| 2 | Passkey | Login | credential and its user | legge | internal/web/handlers/auth/webauthn.go:91 | webauthn.FinishDiscoverableLogin(sessionData |
| 3 | Login | Sessions | session of the user | scrive | internal/web/handlers/auth/webauthn.go:96 | sess.Values["user"] = userID |

### Passkey registration

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Signed-in user, Authentication, Passkey |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Authentication | the Bind passkey button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Passkey | a passkey of the user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Authentication | name of the passkey and the browser's attestation | attiva | public/ts/webauthn.ts:35 | /webauthn/bind |
| 2 | Authentication | Passkey | new credential | scrive | internal/web/handlers/auth/webauthn.go:59 | db.CreateFromCrendential(user.ID, passkeyName, waCredential) |

### TOTP activation

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Signed-in user, Authentication, TOTP secret |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Authentication | submit of the first TOTP code |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | TOTP secret | TOTP is on for the user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Authentication | code read from the authenticator app | attiva | templates/pages/totp.html:32 | /-/settings/totp/generate |
| 2 | Authentication | TOTP secret | encrypted secret and recovery codes | scrive | internal/web/handlers/auth/totp.go:84 | userTotp.Create() |

### SSH key registration

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Signed-in user, SSH keys, SSH key, authorized_keys file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | SSH keys | submit of the key form (POST /-/settings/ssh-keys) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | SSH key | the key may be used for Git over SSH |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | SSH keys | title and public key | attiva | templates/pages/settings_ssh.html:15 | /-/settings/ssh-keys |
| 2 | SSH keys | SSH key | new key | scrive | internal/web/handlers/settings/sshkey.go:45 | key.Create() |
| 3 | SSH keys | authorized_keys file | managed block rewritten | scrive | internal/web/handlers/settings/sshkey.go:48 | SyncAuthorizedKeysLogged() |

### Access token creation

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Signed-in user, Access tokens, Access token |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Access tokens | submit of the token form (POST /-/settings/access-tokens) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Access tokens | the plain token, shown once |
| cambio di stato | Access token | a token of the user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Access tokens | name, scopes and expiry | attiva | templates/pages/settings_tokens.html:27 | /-/settings/access-tokens |
| 2 | Access tokens | Access token | hashed token | scrive | internal/web/handlers/settings/access_token.go:50 | token.Create() |

### Avatar upload

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Signed-in user, Account, Avatars, User, Static assets |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Account | upload of an avatar (POST /-/settings/avatar) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Avatars | the image is stored |
| valore restituito | Static assets | the avatar served under /avatar |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Account | image file | attiva | templates/pages/settings_account.html:23 | /-/settings/avatar |
| 2 | Account | Avatars | image named by the user id | scrive | internal/web/handlers/settings/avatar.go:72 | os.Create(dstPath) |
| 3 | Account | User | avatar file name | scrive | internal/web/handlers/settings/avatar.go:83 | user.Update() |
| 4 | Avatars | Static assets | avatar image | legge | internal/web/server/router.go:43 | settings.AvatarsDir() |

### Username change

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Signed-in user, Account, Git repositories, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Account | submit of the username form (PUT /-/settings/username) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User | the new username |
| cambio di stato | Git repositories | the repositories follow the name |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Account | new username | attiva | templates/pages/settings_account.html:44 | /-/settings/username |
| 2 | Account | Git repositories | folder of the user renamed | scrive | internal/web/handlers/settings/account.go:79 | os.Rename(sourceDir, destinationDir) |
| 3 | Account | User | new username | scrive | internal/web/handlers/settings/account.go:88 | user.Update() |

### Account deletion

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Signed-in user, Account, User, Git repositories, Avatars, authorized_keys file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Account | the delete account button (DELETE /-/settings/account) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User | the account and what it owned are gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account | Avatars | uploaded avatar removed | scrive | internal/db/user.go:104 | os.Remove( |
| 2 | Signed-in user | Account | confirmed deletion | attiva | templates/pages/settings_account.html:82 | /-/settings/account |
| 3 | Account | User | user removed with its keys, passkeys, tokens and gists | scrive | internal/web/handlers/settings/account.go:46 | user.Delete() |
| 4 | Account | Git repositories | folder of the user removed | scrive | internal/db/user.go:98 | git.DeleteUserDirectory(user.Username) |
| 5 | Account | authorized_keys file | managed block rewritten | scrive | internal/web/handlers/settings/account.go:49 | SyncAuthorizedKeysLogged() |

### Markdown preview

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, Create a new gist |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Create a new gist | the preview toggle of a Markdown file (POST /preview) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Create a new gist | the rendered Markdown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Create a new gist | Markdown text of the editor | attiva | public/ts/editor.ts:166 | /preview |

### Uploaded file removal

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, Create a new gist, Uploads |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Create a new gist | the remove button of an uploaded file (DELETE /upload/:uuid) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Uploads | the file is gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Create a new gist | file to drop from the list | attiva | public/ts/editor.ts:468 | /upload/${uuid} |
| 2 | Create a new gist | Uploads | file removed | scrive | internal/web/handlers/gist/upload.go:72 | os.Remove(filePath) |

### Markdown checkbox toggle

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, Gist page, Git repositories, Gist |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Gist page | a task list checkbox of the rendered Markdown (PUT /:user/:gistname/checkbox) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Git repositories | a new revision |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Gist page | file and number of the checkbox | attiva | public/ts/gist-checkbox.ts:40 | /checkbox |
| 2 | Gist page | Git repositories | commit with the checkbox changed | scrive | internal/web/handlers/gist/edit.go:47 | gist.AddAndCommitFile( |
| 3 | Gist page | Gist | preview and number of files | scrive | internal/web/handlers/gist/edit.go:54 | gist.UpdatePreviewAndCount(true) |

### Revision history view

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Revisions, Git repositories, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Revisions | GET /:user/:gistname/revisions |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Revisions | the commits with their changes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Revisions | gist whose history is read | attiva | templates/partials/sidebar.html:79 | /revisions |
| 2 | Git repositories | Revisions | commits with their diffs | legge | internal/db/gist.go:809 | git.GetLog( |
| 3 | User | Revisions | users by the e-mails of the authors | legge | internal/db/gist.go:825 | GetUsersFromEmails(loweredSet) |

### Like list view

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Likes, Like |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Likes | GET /:user/:gistname/likes |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Likes | the users who liked the gist |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Likes | gist whose likes are read | attiva | templates/partials/gist_header.html:36 | /likes |
| 2 | Like | Likes | likes of the gist with their users | legge | internal/db/gist.go:671 | db.Model(&gist) |

### Fork list view

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Forks, Gist |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Forks | GET /:user/:gistname/forks |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Forks | the forks of the gist |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Forks | gist whose forks are read | attiva | templates/partials/gist_header.html:46 | /forks |
| 2 | Gist | Forks | forks visible to the reader | legge | internal/web/handlers/gist/fork.go:76 | gist.GetForks( |

### Topic browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Topics, Gist topic, All gists |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Topics | GET /-/topics |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Topics | the topics in use |
| valore mostrato | All gists | the gists of the topic |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Topics | page of topics | attiva | templates/partials/sidebar.html:197 | /-/topics |
| 2 | Gist topic | Topics | topics with the number of visible gists | legge | internal/web/handlers/gist/topics.go:20 | db.GetTopicsWithCount( |
| 3 | Topics | All gists | topic chosen | attiva | templates/pages/topics.html:20 | /-/topics/ |

### User browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Users, User, Gist, All gists |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Users | GET /-/users |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Users | the users with the number of their gists |
| valore mostrato | All gists | the gists of the user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Users | name searched, sort and page | attiva | templates/pages/explore_users.html:9 | /-/users |
| 2 | User | Users | users of the page | legge | internal/web/handlers/gist/users.go:37 | db.GetUsersWithGistCounts( |
| 3 | Gist | Users | number of visible gists of each user | legge | internal/db/user.go:170 | db.Model(&Gist{}) |
| 4 | Users | All gists | user chosen | attiva | templates/pages/explore_users.html:55 | .Username |

### Custom page view

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Static assets, Custom assets |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Static assets | GET /assets/* |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Static assets | the custom page in the layout of the site, or the custom file |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Static assets | click on a custom link of the sidebar | attiva | templates/partials/sidebar.html:229 | /assets/{{ .Path }} |
| 2 | Custom assets | Static assets | HTML template or file of the operator | legge | internal/web/server/router.go:231 | ctx.Html(ctx.Param("*")) |

### Avatar display

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | Web app, User, Browser, Gravatar |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Web app | any page that shows a user |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Browser | the avatar of the user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Web app | avatar file, provider address or hash of the e-mail | legge | internal/web/server/renderer.go:83 | user.HasUploadedAvatar() |
| 2 | Web app | Browser | address of the image | trasferisce | templates/layouts/base.html:126 | avatarUrl .userLogged |
| 3 | Browser | Gravatar | hash of the e-mail | chiama | internal/web/server/renderer.go:92 | https://www.gravatar.com/avatar/ |

### Logout

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Signed-in user, Login, Sessions |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login | the Logout item of the user menu (GET /-/logout) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Sessions | the person is signed out |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Login | click on Logout | attiva | templates/layouts/base.html:138 | /-/logout |
| 2 | Login | Sessions | session removed | scrive | internal/web/handlers/auth/password.go:163 | ctx.DeleteSession() |

### OAuth account linking

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Signed-in user, Authentication, OAuth sign-in, GitHub OAuth, GitLab OAuth, Gitea, OpenID Connect provider, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Authentication | a link button (GET /oauth/:provider) |
| rotta | OAuth sign-in | GET /oauth/:provider/callback of a signed-in user |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User | the account is linked to the provider |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Authentication | click on the link button of a provider | attiva | templates/pages/settings_authentication.html:116 | /oauth/github |
| 2 | Authentication | OAuth sign-in | provider chosen | chiama | internal/web/server/router.go:52 | r.GET("/oauth/:provider", auth.Oauth) |
| 3 | OAuth sign-in | GitHub OAuth | authorization request and code exchange | chiama | internal/auth/oauth/github.go:23 | github.New( |
| 4 | OAuth sign-in | GitLab OAuth | authorization request and code exchange, then the avatar | chiama | internal/auth/oauth/gitlab.go:26 | gitlab.NewCustomisedURL( |
| 5 | OAuth sign-in | Gitea | authorization request and code exchange | chiama | internal/auth/oauth/gitea.go:23 | gitea.NewCustomisedURL( |
| 6 | OAuth sign-in | OpenID Connect provider | authorization request with PKCE and code exchange | chiama | internal/auth/oauth/openid.go:28 | openidConnect.New( |
| 7 | OAuth sign-in | User | provider id and avatar of the signed-in user | scrive | internal/web/handlers/auth/oauth.go:110 | currUser.Update() |

### OAuth account unlinking

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Signed-in user, Authentication, OAuth sign-in, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Authentication | an unlink button (GET /oauth/:provider/unlink) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User | the account is no longer linked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Authentication | click on the unlink button of a provider | attiva | templates/pages/settings_authentication.html:113 | /oauth/github/unlink |
| 2 | Authentication | OAuth sign-in | provider to unlink | chiama | internal/web/server/router.go:54 | auth.OauthUnlink |
| 3 | OAuth sign-in | User | provider id and provider avatar cleared | scrive | internal/web/handlers/auth/oauth.go:322 | currUser.DeleteProviderID(providerStr) |

### Password change

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Signed-in user, Authentication, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Authentication | submit of the password form (PUT /-/settings/password) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User | the new password holds |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Authentication | new password | attiva | templates/pages/settings_authentication.html:15 | /-/settings/password |
| 2 | Authentication | User | new password hash | scrive | internal/web/handlers/settings/auth.go:55 | user.Update() |

### TOTP deactivation

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Signed-in user, Authentication, TOTP secret |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Authentication | the disable button (DELETE /-/settings/totp) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | TOTP secret | TOTP is off for the user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Authentication | request to disable TOTP | attiva | templates/pages/settings_authentication.html:41 | /-/settings/totp |
| 2 | Authentication | TOTP secret | secret removed | scrive | internal/web/handlers/auth/totp.go:158 | userTotp.Delete() |

### Recovery codes regeneration

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Signed-in user, Authentication, TOTP secret |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Authentication | the regenerate button (POST /-/settings/totp/regenerate) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Authentication | the new codes, shown once |
| cambio di stato | TOTP secret | the old codes no longer hold |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Authentication | request for new codes | attiva | templates/pages/settings_authentication.html:46 | /-/settings/totp/regenerate |
| 2 | Authentication | TOTP secret | hashed recovery codes | scrive | internal/web/handlers/auth/totp.go:173 | userTotp.GenerateRecoveryCodes() |

### Passkey removal

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Signed-in user, Authentication, Passkey |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Authentication | the delete button of a passkey (DELETE /-/settings/passkeys/:id) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Passkey | the passkey is gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Authentication | passkey to remove | attiva | templates/pages/settings_authentication.html:89 | /-/settings/passkeys/ |
| 2 | Authentication | Passkey | credential removed | scrive | internal/web/handlers/settings/auth.go:24 | passkey.Delete() |

### SSH key removal

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Signed-in user, SSH keys, SSH key, authorized_keys file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | SSH keys | the delete button of a key (DELETE /-/settings/ssh-keys/:id) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | SSH key | the key no longer opens Git over SSH |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | SSH keys | key to remove | attiva | templates/pages/settings_ssh.html:48 | /-/settings/ssh-keys/ |
| 2 | SSH keys | SSH key | key removed | scrive | internal/web/handlers/settings/sshkey.go:67 | key.Delete() |
| 3 | SSH keys | authorized_keys file | managed block rewritten | scrive | internal/web/handlers/settings/sshkey.go:70 | SyncAuthorizedKeysLogged() |

### Access token removal

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Signed-in user, Access tokens, Access token |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Access tokens | the delete button of a token (DELETE /-/settings/access-tokens/:id) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Access token | the token no longer holds |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Access tokens | token to remove | attiva | templates/pages/settings_tokens.html:85 | /-/settings/access-tokens/ |
| 2 | Access tokens | Access token | token removed | scrive | internal/web/handlers/settings/access_token.go:72 | token.Delete() |

### Avatar removal

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Signed-in user, Account, Avatars, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Account | the remove button of the avatar (DELETE /-/settings/avatar) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Avatars | the image is gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Account | request to remove the avatar | attiva | templates/pages/settings_account.html:29 | /-/settings/avatar |
| 2 | Account | Avatars | image removed | scrive | internal/web/handlers/settings/avatar.go:113 | os.Remove( |
| 3 | Account | User | avatar cleared | scrive | internal/web/handlers/settings/avatar.go:101 | user.Update() |

### E-mail change

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Signed-in user, Account, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Account | submit of the e-mail form (POST /-/settings/email) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User | the new e-mail |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Account | new e-mail | attiva | templates/pages/settings_account.html:63 | /-/settings/email |
| 2 | Account | User | e-mail and its hash for Gravatar | scrive | internal/web/handlers/settings/account.go:35 | user.Update() |

### Style preferences change

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Signed-in user, Style, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Style | submit of the style form (POST /-/settings/style) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User | the pages follow the preferences |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Style | theme, colours, soft wrap and default sort | attiva | templates/pages/settings_style.html:12 | /-/settings/style |
| 2 | Style | User | preferences as JSON | scrive | internal/web/handlers/settings/settings.go:77 | user.Update() |

### Invitation deletion

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Invitations - Admin panel, Invitation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Invitations - Admin panel | the delete button of an invitation (POST /-/admin-panel/invitations/:id/delete) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Invitation | the code no longer opens registration |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Invitations - Admin panel | invitation to delete | attiva | templates/pages/admin_invitations.html:62 | /delete |
| 2 | Invitations - Admin panel | Invitation | invitation removed | scrive | internal/web/handlers/admin/admin.go:202 | invitation.Delete() |

### Gist update through the API

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Signed-in user, Gists API, Access token, Git repositories, Gist, Gist language |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Gists API | PATCH /api/gists/:uuid |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Gist | the gist is updated |
| valore restituito | Gists API | the gist as JSON |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Gists API | changed title, description, visibility or files with a bearer token | chiama | internal/web/server/router.go:128 | apiv1.UpdateGist |
| 2 | Access token | Gists API | token of the Authorization header | legge | internal/web/server/middlewares.go:603 | db.GetAccessTokenByToken(plain) |
| 3 | Gists API | Git repositories | commit with the merged files | scrive | internal/web/handlers/api/v1/gist_edit.go:201 | g.AddAndCommitFiles(&dto.Files) |
| 4 | Gists API | Gist | updated gist row | scrive | internal/web/handlers/api/v1/gist_edit.go:206 | g.Update() |
| 5 | Gists API | Gist language | languages found in the files | scrive | internal/web/handlers/api/v1/gist_edit.go:209 | g.UpdateLanguages() |

### Gist deletion through the API

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Signed-in user, Gists API, Gist, Git repositories, Search index |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Gists API | DELETE /api/gists/:uuid |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Gist | the gist is gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Gists API | uuid of the gist with a bearer token | chiama | internal/web/server/router.go:129 | apiv1.DeleteGist |
| 2 | Gists API | Gist | gist row removed | scrive | internal/web/handlers/api/v1/gist_edit.go:233 | g.Delete() |
| 3 | Gists API | Git repositories | repository removed | scrive | internal/db/gist.go:111 | gist.DeleteRepository() |
| 4 | Gists API | Search index | gist id to remove | chiama | internal/db/gist.go:112 | gist.RemoveFromIndex() |

### Gist fork through the API

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Signed-in user, Gists API, Gist, Git repositories |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Gists API | POST /api/gists/:uuid/forks |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Gist | a gist of the caller that names its parent |
| valore restituito | Gists API | the fork as JSON |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Gists API | uuid of the parent with a bearer token | chiama | internal/web/server/router.go:133 | apiv1.ForkGist |
| 2 | Gists API | Gist | forked gist row and fork counter | scrive | internal/web/handlers/api/v1/gist_forks.go:165 | newGist.CreateForked() |
| 3 | Gists API | Git repositories | bare clone of the repository | scrive | internal/web/handlers/api/v1/gist_forks.go:168 | parent.ForkClone( |

### Gist like through the API

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Signed-in user, Gists API, Like |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Gists API | PUT /api/gists/:uuid/like |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Like | the like exists or is removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Gists API | uuid of the gist with a bearer token | chiama | internal/web/server/router.go:136 | apiv1.ToggleLike |
| 2 | Gists API | Like | like row added or removed | scrive | internal/web/handlers/api/v1/gist_like.go:67 | g.AppendUserLike(ctx.User) |

### Gist list through the API

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Visitor, Gists API, Gist |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Gists API | GET /api/gists and the other lists of the API |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Gists API | a page of gists with pagination headers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Gists API | page, page size and since | chiama | internal/web/server/router.go:144 | apiv1.ListGists |
| 2 | Gist | Gists API | gists visible to the caller | legge | internal/web/handlers/api/v1/gist_list.go:86 | db.GetAllGistsForCurrentUser(0 |

### Star count display

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Browser, Home, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Home | opening of the landing page of the docs site |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Browser | the number of stars |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Home | GitHub | repository of the project, at most every six hours | chiama | docs/.vitepress/theme/components/home/Hero.vue:30 | https://api.github.com/repos/thomiceli/opengist |
| 2 | Home | Browser | star count kept in localStorage | scrive | docs/.vitepress/theme/components/home/Hero.vue:34 | localStorage.setItem(STARS_KEY |

### Release notes copies

| field | value |
| --- | --- |
| area | esercizio |
| types | dati, devops |
| nodes | Opengist, Changelog |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Opengist | CHANGELOG.md changes |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Changelog | the release notes on the site |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Opengist | Changelog | release notes of CHANGELOG.md, read when the site is built | stessa informazione | docs/changelog.md:6 | CHANGELOG.md |

### Invitation creation

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Invitations - Admin panel, Invitation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Invitations - Admin panel | submit of the invitation form (POST /-/admin-panel/invitations) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Invitation | a code that opens registration |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Invitations - Admin panel | number of uses and expiry | attiva | templates/pages/admin_invitations.html:13 | method="POST" |
| 2 | Invitations - Admin panel | Invitation | new invitation with a generated code | scrive | internal/web/handlers/admin/admin.go:187 | invitation.Create() |

### User deletion by an administrator

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Users - Admin panel, User, Git repositories, authorized_keys file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Users - Admin panel | the delete button of a user (POST /-/admin-panel/users/:user/delete) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User | the account is gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Users - Admin panel | Git repositories | folder of the user removed | scrive | internal/db/user.go:98 | git.DeleteUserDirectory(user.Username) |
| 2 | Administrator | Users - Admin panel | user to delete | attiva | templates/pages/admin_users.html:26 | /delete |
| 3 | Users - Admin panel | User | user removed with what it owned | scrive | internal/web/handlers/admin/admin.go:107 | user.Delete() |
| 4 | Users - Admin panel | authorized_keys file | managed block rewritten | scrive | internal/web/handlers/admin/admin.go:110 | SyncAuthorizedKeysLogged() |

### Gist deletion by an administrator

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Gists - Admin panel, Gist, Git repositories, Search index |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Gists - Admin panel | the delete button of a gist (POST /-/admin-panel/gists/:gist/delete) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Gist | the gist is gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Gists - Admin panel | Git repositories | repository removed | scrive | internal/db/gist.go:111 | gist.DeleteRepository() |
| 2 | Administrator | Gists - Admin panel | gist to delete | attiva | templates/pages/admin_gists.html:34 | /delete |
| 3 | Gists - Admin panel | Gist | gist removed | scrive | internal/web/handlers/admin/admin.go:122 | gist.Delete() |
| 4 | Gists - Admin panel | Search index | gist id to remove | chiama | internal/web/handlers/admin/admin.go:126 | gist.RemoveFromIndex() |

### Instance settings change

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Configuration - Admin panel, Admin setting |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Configuration - Admin panel | a switch of the configuration page (PUT /-/admin-panel/set-config) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Admin setting | the switch holds from the next request |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Configuration - Admin panel | key and value of a switch | attiva | templates/pages/admin_config.html:121 | /-/admin-panel/set-config |
| 2 | Configuration - Admin panel | Admin setting | new value | scrive | internal/web/handlers/admin/admin.go:146 | db.UpdateSetting(key, value) |

### Maintenance action run

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale, tecnico |
| nodes | Administrator, Actions - Admin panel, Maintenance actions, Action lock, Git repositories, Gist, Gist language, Search index |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Actions - Admin panel | the run button of an action (POST /-/admin-panel/<action>) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Git repositories | repositories aligned or collected |
| cambio di stato | Gist | rows aligned with the repositories |
| cambio di stato | Search index | the index rebuilt |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Actions - Admin panel | action to run | attiva | templates/pages/admin_actions.html:36 | method="POST" |
| 2 | Actions - Admin panel | Maintenance actions | action type | chiama | internal/web/handlers/admin/actions.go:109 | go actions.RunOnce(actionType) |
| 3 | Maintenance actions | Action lock | lease of one hour, released at the end | scrive | internal/actions/actions.go:86 | db.AcquireLock(actionType, lockLease) |
| 4 | Maintenance actions | Git repositories | garbage collection, hooks rewritten, repositories without a gist removed | scrive | internal/actions/actions.go:145 | git.GcRepos() |
| 5 | Maintenance actions | Gist | previews and counters recomputed, gists without a repository removed | scrive | internal/actions/actions.go:160 | gist.UpdatePreviewAndCount(false) |
| 6 | Maintenance actions | Gist language | languages recomputed | scrive | internal/actions/actions.go:209 | gist.UpdateLanguages() |
| 7 | Maintenance actions | Search index | index reset and every gist indexed again | chiama | internal/actions/actions.go:193 | index.AddInIndex(indexedGist) |

### Gist creation through the API

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Signed-in user, Gists API, Access token, Git repositories, Gist, Search index |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Gists API | POST /api/gists |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Gist | a new gist |
| valore restituito | Gists API | the gist as JSON |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Gists API | JSON of the gist with a bearer token | chiama | internal/web/server/router.go:145 | multi.POST("/gists", apiv1.CreateGist |
| 2 | Access token | Gists API | token of the Authorization header | legge | internal/web/server/middlewares.go:603 | db.GetAccessTokenByToken(plain) |
| 3 | Gists API | Git repositories | repository and first commit | scrive | internal/web/handlers/api/v1/gist_edit.go:102 | gist.InitRepository() |
| 4 | Gists API | Gist | gist row | scrive | internal/web/handlers/api/v1/gist_edit.go:109 | gist.Create() |
| 5 | Gists API | Search index | gist to index | chiama | internal/web/handlers/api/v1/gist_edit.go:113 | gist.AddInIndex() |

### Gist read through the API

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Visitor, Gists API, Gist, Git repositories |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Gists API | GET /api/gists/:uuid |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Gists API | the gist with its files as JSON |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Gists API | uuid of the gist | chiama | internal/web/server/router.go:127 | single.GET("/gists/:uuid", apiv1.GetGist) |
| 2 | Gist | Gists API | gist by uuid | legge | internal/web/handlers/api/v1/gist.go:25 | db.GetGistByUUID(uuid) |
| 3 | Git repositories | Gists API | files at HEAD or at a commit | legge | internal/web/handlers/api/v1/gist.go:51 | g.ToAPI(apiBaseURL(ctx), "HEAD") |

### Profile update through the API

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Signed-in user, Users API, User, Git repositories |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Users API | PATCH /api/user |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User | the profile is updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Users API | new username or e-mail with a bearer token | chiama | internal/web/server/router.go:155 | multi.PATCH("/user", apiv1.UpdateUser |
| 2 | Users API | Git repositories | folder of the user renamed | scrive | internal/web/handlers/api/v1/user.go:66 | os.Rename(sourceDir, destinationDir) |
| 3 | Users API | User | updated user | scrive | internal/web/handlers/api/v1/user.go:86 | user.Update() |

### User creation from the command line

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Operator, Admin commands, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Admin commands | opengist admin create-user |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User | a seeded account, nothing when it already exists |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Admin commands | username, password, e-mail and the admin flag | attiva | internal/cli/admin.go:67 | "create-user" |
| 2 | Admin commands | User | new user | scrive | internal/cli/admin.go:149 | user.Create() |

### Password reset from the command line

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Operator, Admin commands, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Admin commands | opengist admin reset-password |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User | the user has the new password |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Admin commands | username and new password | attiva | internal/cli/admin.go:193 | "reset-password" |
| 2 | Admin commands | User | new password hash | scrive | internal/cli/admin.go:216 | user.Update() |

### Administrator toggle from the command line

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Operator, Admin commands, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Admin commands | opengist admin toggle-admin |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | User | the user is, or is no longer, an administrator |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Admin commands | username | attiva | internal/cli/admin.go:227 | "toggle-admin" |
| 2 | Admin commands | User | administrator flag inverted | scrive | internal/cli/admin.go:244 | user.Update() |

### Expired gists cleanup

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Expired gists cleanup, Maintenance actions, Action lock, Gist, Git repositories |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Expired gists cleanup | @every 12h |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Gist | expired gists are gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintenance actions | Expired gists cleanup | tick of the schedule | attiva | internal/actions/cron.go:24 | c.AddFunc(a.spec |
| 2 | Expired gists cleanup | Action lock | lease of one hour | scrive | internal/actions/actions.go:86 | db.AcquireLock(actionType, lockLease) |
| 3 | Expired gists cleanup | Gist | gists past their expiry, deleted | scrive | internal/db/gist_expiration.go:91 | db.Delete(&gists) |
| 4 | Expired gists cleanup | Git repositories | repositories of the deleted gists | scrive | internal/db/gist.go:111 | gist.DeleteRepository() |

### Authorized keys file regeneration

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Authorized keys sync, Maintenance actions, SSH key, authorized_keys file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Authorized keys sync | @every 72h |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | authorized_keys file | the block matches the database |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintenance actions | Authorized keys sync | tick of the schedule | attiva | internal/actions/cron.go:24 | c.AddFunc(a.spec |
| 2 | SSH key | Authorized keys sync | every key of every user | legge | internal/ssh/authorized_keys.go:61 | db.GetAllSSHKeys() |
| 3 | Authorized keys sync | authorized_keys file | managed block with one forced-command line per key | scrive | internal/ssh/authorized_keys.go:150 | os.Rename(tmpName, path) |

### Server start

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Operator, Start command, Configuration, Configuration file, Secret key file, Log file, Symlinks, Git global configuration, HTTP socket and PID file, Database, SQLite, Postgres, Mysql, Search index, Bleve index, Meilisearch, Web app, Git over SSH, SSH host key, Maintenance actions, Metrics server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Start command | opengist start, the default command |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Web app | the server answers on its port |
| cambio di stato | Git over SSH | the SSH server listens |
| cambio di stato | Maintenance actions | the scheduler runs |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Start command | opengist, with an optional --config | attiva | internal/cli/main.go:73 | app.DefaultCommand = CmdStart.Name |
| 2 | Start command | Configuration | path of the YAML file | chiama | internal/cli/main.go:83 | config.InitConfig(ctx.String("config") |
| 3 | Configuration file | Configuration | settings in YAML | legge | internal/config/config.go:331 | os.Open(absolutePath) |
| 4 | Start command | Git global configuration | safe.directory and receive.advertisePushOptions | scrive | internal/cli/main.go:109 | git.InitGitConfig() |
| 5 | Configuration | Secret key file | generated secret key, when none is configured | scrive | internal/config/config.go:321 | session.GenerateSecretKey(path) |
| 6 | Configuration | Log file | log lines | scrive | internal/config/config.go:265 | opengist.log |
| 7 | Start command | Symlinks | links to the binary and to the configuration file | scrive | internal/cli/main.go:113 | createSymlink(homePath |
| 8 | Start command | Database | connection, schema migration, default settings | chiama | internal/cli/main.go:131 | db.Setup(config.C.DBUri) |
| 9 | Database | SQLite | connection to the database file | usa | internal/db/db.go:239 | sqlite.Open(dsn) |
| 10 | Database | Postgres | connection | usa | internal/db/db.go:259 | postgres.Open(dsn) |
| 11 | Database | Mysql | connection | usa | internal/db/db.go:277 | mysql.New(mysql.Config{ |
| 12 | Start command | Search index | kind of index | chiama | internal/cli/main.go:141 | index.NewIndexer(index.IndexType()) |
| 13 | Search index | Bleve index | index opened or created | usa | internal/index/bleve.go:51 | bleve.Open(i.path) |
| 14 | Search index | Meilisearch | client and index settings | chiama | internal/index/meilisearch.go:52 | meilisearch.New(i.host |
| 15 | Start command | Web app | HTTP server on http.host and http.port, or on a Unix socket | attiva | internal/cli/main.go:43 | httpServer.Start() |
| 16 | Web app | HTTP socket and PID file | Unix socket and process id, when http.host is a path | scrive | internal/web/server/server.go:93 | net.Listen("unix", socketPath) |
| 17 | Start command | Git over SSH | SSH server, when ssh.git-enabled is builtin | attiva | internal/cli/main.go:44 | ssh.Start() |
| 18 | Git over SSH | SSH host key | host key, generated at the first start | scrive | internal/ssh/run.go:134 | generateHostKey(keyPath) |
| 19 | Start command | Maintenance actions | scheduler of the periodic actions | attiva | internal/cli/main.go:45 | actions.StartCron() |
| 20 | Start command | Metrics server | metrics server, when metrics.enabled | attiva | internal/cli/main.go:50 | metricsServer.Start() |

### Container start

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Operator, Docker image, Container secrets file, Start command |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Docker image | the entry point of the container |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Start command | the server starts in the container |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Docker image | container started with a data volume | attiva | Dockerfile:71 | ENTRYPOINT ["./docker/entrypoint.sh"] |
| 2 | Container secrets file | Docker image | environment variables | legge | docker/entrypoint.sh:6 | /run/secrets/opengist_secrets |
| 3 | Docker image | Start command | opengist with /config.yml, as the user of UID and GID | attiva | docker/entrypoint.sh:27 | /app/opengist/opengist --config /config.yml |

### Health check

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Docker image, Kubernetes, Healthcheck, Database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Healthcheck | GET or HEAD /healthcheck |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Healthcheck | 200 with the state, 503 when the database does not answer |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Kubernetes | Healthcheck | liveness and readiness probes | chiama | helm/opengist/templates/deployment.yaml:97 | path: /healthcheck |
| 2 | Docker image | Healthcheck | probe of the container, every 60 seconds | chiama | Dockerfile:70 | curl -f http://localhost:6157/healthcheck |
| 3 | Database | Healthcheck | ping | legge | internal/web/handlers/health/healthcheck.go:19 | db.Ping() |

### Metrics scrape

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Prometheus, Metrics server, User, Gist, SSH key |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Metrics server | GET /metrics on the metrics port |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Metrics server | request metrics and the three counts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Prometheus | Metrics server | scrape request | chiama | internal/web/handlers/metrics/server.go:26 | e.GET("/metrics" |
| 2 | User | Metrics server | count of users | legge | internal/web/handlers/metrics/metrics.go:51 | db.CountAll(&db.User{}) |
| 3 | Gist | Metrics server | count of gists | legge | internal/web/handlers/metrics/metrics.go:56 | db.CountAll(&db.Gist{}) |
| 4 | SSH key | Metrics server | count of SSH keys | legge | internal/web/handlers/metrics/metrics.go:61 | db.CountAll(&db.SSHKey{}) |

### Gist content copies

| field | value |
| --- | --- |
| area | funzioni principali |
| types | dati |
| nodes | Git repositories, Gist, Bleve index, Meilisearch |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Git repositories | a commit reaches a repository, from the web, the API or a push |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Gist | the preview follows the head commit |
| cambio di stato | Bleve index | the indexed document follows the head commit |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Git repositories | Gist | first ten lines of a file as the preview, and the number of files | stessa informazione | internal/db/gist.go:947 | gist.Preview = strings.Join(split[:10] |
| 2 | Git repositories | Bleve index | content, file names and languages of the head commit | stessa informazione | internal/db/gist.go:1248 | wholeContent |
| 3 | Git repositories | Meilisearch | content, file names and languages of the head commit | stessa informazione | internal/db/gist.go:1248 | wholeContent |

### SSH public key copies

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | SSH key, authorized_keys file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | SSH key | a key is added or removed, or its user is deleted |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | authorized_keys file | one line per key of the database |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | SSH key | authorized_keys file | public key with the forced command that names its id | stessa informazione | internal/ssh/authorized_keys.go:74 | AuthorizedKeysLine(exe, cfg, k.ID, k.Content) |

### OpenAPI specification copies

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | dati, devops |
| nodes | OpenAPI specification, API Reference |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | OpenAPI specification | the OpenAPI file changes in the server's source |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | API Reference | one page per operation and per schema |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | OpenAPI specification | API Reference | operations and schemas of the API, read when the site is built | stessa informazione | docs/.vitepress/openapi.ts:6 | internal/web/handlers/api/openapi.yaml |

### Continuous integration

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Opengist, Postgres, Mysql, Meilisearch |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | a push to master or dev-*, or a pull request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Github Actions | the result of the checks |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Opengist | lint, format and module checks, translation check, tests and build of the checkout | usa | .github/workflows/go.yml:132 | make test TEST_DB_TYPE= |
| 2 | Github Actions | Postgres | service container of the tests | usa | .github/workflows/go.yml:65 | postgres:16 |
| 3 | Github Actions | Mysql | service container of the tests | usa | .github/workflows/go.yml:68 | mysql:8 |
| 4 | Github Actions | Meilisearch | service container of the tests | usa | .github/workflows/go.yml:88 | getmeili/meilisearch |

### Release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Opengist, GitHub, Docker image, GitHub Container Registry, Docker Hub, Helm chart, Static site repository |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | a release is published |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | GitHub | the release has its assets |
| cambio di stato | GitHub Container Registry | the image is published |
| cambio di stato | Docker Hub | the image is published |
| cambio di stato | Static site repository | the Helm repository has the new chart |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Opengist | cross-compiled binaries and the web assets archive | usa | .github/workflows/release.yml:27 | make all_crosscompile |
| 2 | Github Actions | GitHub | archives of the binaries, web assets archive and checksums | trasferisce | .github/workflows/release.yml:33 | softprops/action-gh-release |
| 3 | Github Actions | Docker image | build for linux/amd64 and linux/arm64 | usa | .github/workflows/release.yml:84 | docker/build-push-action |
| 4 | Docker image | GitHub Container Registry | tagged image | trasferisce | .github/workflows/release.yml:56 | ghcr.io/thomiceli/opengist |
| 5 | Docker image | Docker Hub | tagged image | trasferisce | .github/workflows/release.yml:57 | docker.io/thomiceli/opengist |
| 6 | Github Actions | Helm chart | chart packaged with its dependencies | usa | .github/workflows/release.yml:96 | ./.github/workflows/helm.yml |
| 7 | Helm chart | Static site repository | chart archive and repository index | trasferisce | .github/workflows/helm.yml:42 | target-repo/srv/helm/ |

### Docs site deployment

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Docs site, Static site repository |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | a tag v* is pushed, or the workflow is started by hand |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Static site repository | the site under srv/opengist is replaced |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Docs site | dependencies installed and the site built | usa | .github/workflows/docs.yml:26 | npm run build |
| 2 | Docs site | Static site repository | built pages | trasferisce | .github/workflows/docs.yml:34 | docs/.vitepress/dist/* |

### Kubernetes installation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Operator, Helm chart, Kubernetes, GitHub Container Registry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Helm chart | helm install opengist opengist/opengist |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Kubernetes | the server runs in the cluster |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Helm chart | values of the installation | attiva | docs/installation/kubernetes.md:11 | helm install opengist opengist/opengist |
| 2 | Helm chart | Kubernetes | Deployment or StatefulSet, services, volume claims, secret with the configuration | trasferisce | helm/opengist/templates/deployment.yaml:3 | kind: Deployment |
| 3 | GitHub Container Registry | Kubernetes | image of the server | legge | helm/opengist/values.yaml:19 | ghcr.io/thomiceli/opengist |

### Development run

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Operator, Docker image, Web app, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Web app | make watch |
| comando | Docker image | make run_dev_docker |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Browser | the app on http://localhost:6157 with live reload of the assets |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Docker image | development container started | attiva | Makefile:58 | docker run -v .:/opengist |
| 2 | Operator | Web app | Vite dev server and the Go server started on the host | attiva | Makefile:69 | ./scripts/watch.sh |
| 3 | Docker image | Web app | Vite dev server and the Go server restarted on changes | attiva | Dockerfile:41 | CMD ["make", "watch"] |
| 4 | Web app | Browser | pages whose assets point at the Vite dev server | trasferisce | internal/web/server/renderer.go:105 | http://localhost:16157/ |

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
| npm-package | . | package.json |
| npm-package | docs | docs/package.json |
| helm-chart | helm/opengist | helm/opengist/Chart.yaml |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | build | sources |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/thomiceli/opengist | . | go | go.mod | go.sum | go, markup, yaml, shell | `[{"tool": "go", "version": "1.27.2", "declared_in": "go.mod:3"}, {"tool": "go", "version": "1.27.2-alpine3.24", "declared_in": "Dockerfile:11"}, {"tool": "go", "version": "1.27", "declared_in": ".github/workflows/go.yml:61"}]` | golang, echo, gorm, urfave-cli, testify, sqlite, postgresql, mysql, meilisearch, prometheus, docker | `{"command": "go run -ldflags \"-X $(VERSION_PKG)=$(GIT_TAG)\" . --config config.yml", "declared_in": "Makefile:66", "port": 6157}` | `{"command": "OPENGIST_TEST_DB=$(TEST_DB_TYPE) go test ./... -p 1", "declared_in": "Makefile:92"}` | `{"command": "go build -tags fs_embed -ldflags \"-X $(VERSION_PKG)=$(GIT_TAG)\" -o $(BINARY_NAME) .", "declared_in": "Makefile:26"}` |  |
| opengist | . | npm | package.json | package-lock.json | typescript, javascript, css | `[{"tool": "node", "version": "26.5.0-alpine3.24", "declared_in": "Dockerfile:15"}, {"tool": "node", "version": "26", "declared_in": ".github/workflows/go.yml:154"}]` | vite, tailwind, htmx, hyperscript, basecoat, codemirror, dompurify, marked | `{"command": "npx vite -c public/vite.config.js --port 16157 --host", "declared_in": "Makefile:62", "port": 16157}` |  | `{"command": "node_modules/.bin/vite -c public/vite.config.js build", "declared_in": "package.json:6"}` | public (the root option of public/vite.config.js) |
| opengist-docs | docs | npm | docs/package.json | docs/package-lock.json | vue, typescript, css, markdown | `[{"tool": "node", "version": "26", "declared_in": ".github/workflows/docs.yml:19"}]` | vitepress, vuejs, tailwind | `{"command": "vitepress dev", "declared_in": "docs/package.json:8", "port": null}` |  | `{"command": "vitepress build", "declared_in": "docs/package.json:9"}` |  |

## 7. Edges between modules

| kind | from | to | declared_in | at | via |
| --- | --- | --- | --- | --- | --- |
| embeds the build output | github.com/thomiceli/opengist | opengist |  | public/fs_embed.go:7 | go:embed of .vite/manifest.json and assets, with the build tag fs_embed |
| generated manifest | github.com/thomiceli/opengist | opengist |  | internal/web/server/renderer.go:279 | .vite/manifest.json, the entries the templates name |
| http (development) | github.com/thomiceli/opengist | opengist |  | internal/web/server/renderer.go:105 | pages name the Vite dev server http://localhost:16157 when OG_DEV is 1 |
| http | opengist | github.com/thomiceli/opengist | templates/layouts/base.html:20 | public/ts/editor.ts:412 | fetch on window.opengist_base_url, set by the layout |
| reads a file at build | opengist-docs | github.com/thomiceli/opengist |  | docs/.vitepress/openapi.ts:6 | internal/web/handlers/api/openapi.yaml |
| includes a file at build | opengist-docs | github.com/thomiceli/opengist |  | docs/changelog.md:6 | CHANGELOG.md |

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
|  | database | go.mod:11, config.yml:27 | sqlite | internal/db/db.go::setupSQLite |
|  | database | go.mod:40, config.yml:25, helm/opengist/Chart.yaml:12, .github/workflows/go.yml:65 | postgresql | internal/db/db.go::setupPostgres |
|  | database | go.mod:39, config.yml:26, .github/workflows/go.yml:68 | mysql | internal/db/db.go::setupMySQL |
|  | database | go.mod:22, config.yml:33, helm/opengist/Chart.yaml:16, .github/workflows/go.yml:88 | meilisearch | internal/index/meilisearch.go::MeiliIndexer |
|  | servizio o API | go.mod:25, config.yml:72, helm/opengist/templates/servicemonitor.yaml | prometheus | internal/web/handlers/metrics/server.go::NewServer, internal/web/server/middlewares.go:46 |
|  | autenticazione | config.yml:114, go.mod:21 | github.oauth | internal/auth/oauth/github.go::GitHubProvider |
|  | autenticazione | config.yml:118, go.mod:21 | gitlab.oauth | internal/auth/oauth/gitlab.go::GitLabProvider |
|  | autenticazione | config.yml:126, go.mod:21 | gitea | internal/auth/oauth/gitea.go::GiteaProvider |
| OpenID Connect provider | autenticazione | config.yml:138, go.mod:21 |  | internal/auth/oauth/openid.go::OIDCProvider, internal/auth/oauth/pkce.go::enablePKCE |
| LDAP directory | autenticazione | config.yml:146, go.mod:12 |  | internal/auth/ldap/ldap.go::Authenticate |
|  | servizio o API | internal/web/server/renderer.go:92 | gravatar | internal/web/server/renderer.go::setFuncMap |
| OpenSSH server | servizio o API | config.yml:84, docs/administration/openssh.md:68 |  | internal/cli/keys.go::CmdKeys, internal/cli/shell.go::CmdShell, internal/ssh/authorized_keys.go::SyncAuthorizedKeys |
|  | servizio o API | .github/workflows/release.yml:33, docs/.vitepress/theme/components/home/Hero.vue:30 | github | docs/.vitepress/theme/components/home/Hero.vue:30 |
|  | servizio o API | .github/workflows/go.yml, .github/workflows/release.yml, .github/workflows/docs.yml, .github/workflows/helm.yml | github.actions |  |
| GitHub Container Registry | servizio o API | .github/workflows/release.yml:56, helm/opengist/values.yaml:19 |  |  |
|  | servizio o API | .github/workflows/release.yml:57 | docker-hub |  |
|  | servizio o API | helm/opengist/templates/deployment.yaml, helm/opengist/templates/statefulset.yaml | kubernetes |  |

## 9. Entry points

### route

| kind | module | method | path | handler | at | middleware | static | note | literal | mode | also |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | github.com/thomiceli/opengist | GET | / | internal/web/handlers/gist/create.go::Create | internal/web/server/router.go:32 | internal/web/server/middlewares.go::logged |  |  |  |  |  |
|  | github.com/thomiceli/opengist | POST | / | internal/web/handlers/gist/create.go::ProcessCreate | internal/web/server/router.go:33 | internal/web/server/middlewares.go::logged |  |  |  |  |  |
|  | github.com/thomiceli/opengist | POST | /preview | internal/web/handlers/gist/gist.go::Preview | internal/web/server/router.go:34 | internal/web/server/middlewares.go::logged |  |  |  |  |  |
|  | github.com/thomiceli/opengist | POST | /upload | internal/web/handlers/gist/upload.go::Upload | internal/web/server/router.go:35 | internal/web/server/middlewares.go::logged, internal/web/server/middlewares.go::checkFileUploadEnabled |  |  |  |  |  |
|  | github.com/thomiceli/opengist | DELETE | /upload/:uuid | internal/web/handlers/gist/upload.go::DeleteUpload | internal/web/server/router.go:36 | internal/web/server/middlewares.go::logged, internal/web/server/middlewares.go::checkFileUploadEnabled |  |  |  |  |  |
|  | github.com/thomiceli/opengist | HEAD | /healthcheck | internal/web/handlers/health/healthcheck.go::Healthcheck | internal/web/server/router.go:40 |  |  |  |  |  |  |
|  | github.com/thomiceli/opengist | GET | /healthcheck | internal/web/handlers/health/healthcheck.go::Healthcheck | internal/web/server/router.go:41 |  |  |  |  |  |  |
|  | github.com/thomiceli/opengist | GET | /avatar/* |  | internal/web/server/router.go:43 |  | internal/web/handlers/settings/avatar.go::AvatarsDir | Echo static files of the avatars folder of the data directory |  |  |  |
|  | github.com/thomiceli/opengist | GET | /-/register | internal/web/handlers/auth/password.go::Register | internal/web/server/router.go:45 |  |  |  |  |  |  |
|  | github.com/thomiceli/opengist | POST | /-/register | internal/web/handlers/auth/password.go::ProcessRegister | internal/web/server/router.go:46 |  |  |  |  |  |  |
|  | github.com/thomiceli/opengist | GET | /-/login | internal/web/handlers/auth/password.go::Login | internal/web/server/router.go:47 |  |  |  |  |  |  |
|  | github.com/thomiceli/opengist | POST | /-/login | internal/web/handlers/auth/password.go::ProcessLogin | internal/web/server/router.go:48 |  |  |  |  |  |  |
|  | github.com/thomiceli/opengist | GET | /-/logout | internal/web/handlers/auth/password.go::Logout | internal/web/server/router.go:49 |  |  |  |  |  |  |
|  | github.com/thomiceli/opengist | GET | /oauth/register | internal/web/handlers/auth/oauth.go::OauthRegister | internal/web/server/router.go:50 | internal/web/server/middlewares.go::inOAuthRegisterSession |  |  |  |  |  |
|  | github.com/thomiceli/opengist | POST | /oauth/register | internal/web/handlers/auth/oauth.go::ProcessOauthRegister | internal/web/server/router.go:51 | internal/web/server/middlewares.go::inOAuthRegisterSession |  |  |  |  |  |
|  | github.com/thomiceli/opengist | GET | /oauth/:provider | internal/web/handlers/auth/oauth.go::Oauth | internal/web/server/router.go:52 |  |  |  |  |  |  |
|  | github.com/thomiceli/opengist | GET | /oauth/:provider/callback | internal/web/handlers/auth/oauth.go::OauthCallback | internal/web/server/router.go:53 |  |  |  |  |  |  |
|  | github.com/thomiceli/opengist | GET | /oauth/:provider/unlink | internal/web/handlers/auth/oauth.go::OauthUnlink | internal/web/server/router.go:54 | internal/web/server/middlewares.go::logged |  |  |  |  |  |
|  | github.com/thomiceli/opengist | POST | /webauthn/bind | internal/web/handlers/auth/webauthn.go::BeginWebAuthnBinding | internal/web/server/router.go:55 | internal/web/server/middlewares.go::logged |  |  |  |  |  |
|  | github.com/thomiceli/opengist | POST | /webauthn/bind/finish | internal/web/handlers/auth/webauthn.go::FinishWebAuthnBinding | internal/web/server/router.go:56 | internal/web/server/middlewares.go::logged |  |  |  |  |  |
|  | github.com/thomiceli/opengist | POST | /webauthn/login | internal/web/handlers/auth/webauthn.go::BeginWebAuthnLogin | internal/web/server/router.go:57 |  |  |  |  |  |  |
|  | github.com/thomiceli/opengist | POST | /webauthn/login/finish | internal/web/handlers/auth/webauthn.go::FinishWebAuthnLogin | internal/web/server/router.go:58 |  |  |  |  |  |  |
|  | github.com/thomiceli/opengist | POST | /webauthn/assertion | internal/web/handlers/auth/webauthn.go::BeginWebAuthnAssertion | internal/web/server/router.go:59 | internal/web/server/middlewares.go::inMFASession |  |  |  |  |  |
|  | github.com/thomiceli/opengist | POST | /webauthn/assertion/finish | internal/web/handlers/auth/webauthn.go::FinishWebAuthnAssertion | internal/web/server/router.go:60 | internal/web/server/middlewares.go::inMFASession |  |  |  |  |  |
|  | github.com/thomiceli/opengist | GET | /mfa | internal/web/handlers/auth/mfa.go::Mfa | internal/web/server/router.go:61 | internal/web/server/middlewares.go::inMFASession |  |  |  |  |  |
|  | github.com/thomiceli/opengist | POST | /mfa/totp/assertion | internal/web/handlers/auth/totp.go::AssertTotp | internal/web/server/router.go:62 | internal/web/server/middlewares.go::inMFASession |  |  |  |  |  |
|  | github.com/thomiceli/opengist | GET | /-/settings | internal/web/handlers/settings/settings.go::UserAccount | internal/web/server/router.go:67 | internal/web/server/middlewares.go::logged |  |  | settings.UserAccount |  |  |
|  | github.com/thomiceli/opengist | GET | /-/settings/authentication | internal/web/handlers/settings/settings.go::UserAuthentication | internal/web/server/router.go:68 | internal/web/server/middlewares.go::logged |  |  | /authentication |  |  |
|  | github.com/thomiceli/opengist | GET | /-/settings/ssh | internal/web/handlers/settings/settings.go::UserSSHKeys | internal/web/server/router.go:69 | internal/web/server/middlewares.go::logged |  |  | /ssh |  |  |
|  | github.com/thomiceli/opengist | GET | /-/settings/style | internal/web/handlers/settings/settings.go::UserStyle | internal/web/server/router.go:70 | internal/web/server/middlewares.go::logged |  |  | /style |  |  |
|  | github.com/thomiceli/opengist | POST | /-/settings/style | internal/web/handlers/settings/settings.go::ProcessUserStyle | internal/web/server/router.go:71 | internal/web/server/middlewares.go::logged |  |  | /style |  |  |
|  | github.com/thomiceli/opengist | POST | /-/settings/email | internal/web/handlers/settings/account.go::EmailProcess | internal/web/server/router.go:72 | internal/web/server/middlewares.go::logged |  |  | /email |  |  |
|  | github.com/thomiceli/opengist | POST | /-/settings/avatar | internal/web/handlers/settings/avatar.go::AvatarProcess | internal/web/server/router.go:73 | internal/web/server/middlewares.go::logged |  |  | /avatar |  |  |
|  | github.com/thomiceli/opengist | DELETE | /-/settings/avatar | internal/web/handlers/settings/avatar.go::AvatarDelete | internal/web/server/router.go:74 | internal/web/server/middlewares.go::logged |  |  | /avatar |  |  |
|  | github.com/thomiceli/opengist | DELETE | /-/settings/account | internal/web/handlers/settings/account.go::AccountDeleteProcess | internal/web/server/router.go:75 | internal/web/server/middlewares.go::logged |  |  | /account |  |  |
|  | github.com/thomiceli/opengist | POST | /-/settings/ssh-keys | internal/web/handlers/settings/sshkey.go::SshKeysProcess | internal/web/server/router.go:76 | internal/web/server/middlewares.go::logged |  |  | /ssh-keys |  |  |
|  | github.com/thomiceli/opengist | DELETE | /-/settings/ssh-keys/:id | internal/web/handlers/settings/sshkey.go::SshKeysDelete | internal/web/server/router.go:77 | internal/web/server/middlewares.go::logged |  |  | /ssh-keys/:id |  |  |
|  | github.com/thomiceli/opengist | GET | /-/settings/access-tokens | internal/web/handlers/settings/access_token.go::AccessTokens | internal/web/server/router.go:78 | internal/web/server/middlewares.go::logged |  |  | /access-tokens |  |  |
|  | github.com/thomiceli/opengist | POST | /-/settings/access-tokens | internal/web/handlers/settings/access_token.go::AccessTokensProcess | internal/web/server/router.go:79 | internal/web/server/middlewares.go::logged |  |  | /access-tokens |  |  |
|  | github.com/thomiceli/opengist | DELETE | /-/settings/access-tokens/:id | internal/web/handlers/settings/access_token.go::AccessTokensDelete | internal/web/server/router.go:80 | internal/web/server/middlewares.go::logged |  |  | /access-tokens/:id |  |  |
|  | github.com/thomiceli/opengist | DELETE | /-/settings/passkeys/:id | internal/web/handlers/settings/auth.go::PasskeyDelete | internal/web/server/router.go:81 | internal/web/server/middlewares.go::logged |  |  | /passkeys/:id |  |  |
|  | github.com/thomiceli/opengist | PUT | /-/settings/password | internal/web/handlers/settings/auth.go::PasswordProcess | internal/web/server/router.go:82 | internal/web/server/middlewares.go::logged |  |  | /password |  |  |
|  | github.com/thomiceli/opengist | PUT | /-/settings/username | internal/web/handlers/settings/account.go::UsernameProcess | internal/web/server/router.go:83 | internal/web/server/middlewares.go::logged |  |  | /username |  |  |
|  | github.com/thomiceli/opengist | GET | /-/settings/totp/generate | internal/web/handlers/auth/totp.go::BeginTotp | internal/web/server/router.go:84 | internal/web/server/middlewares.go::logged |  |  | /totp/generate |  |  |
|  | github.com/thomiceli/opengist | POST | /-/settings/totp/generate | internal/web/handlers/auth/totp.go::FinishTotp | internal/web/server/router.go:85 | internal/web/server/middlewares.go::logged |  |  | /totp/generate |  |  |
|  | github.com/thomiceli/opengist | DELETE | /-/settings/totp | internal/web/handlers/auth/totp.go::DisableTotp | internal/web/server/router.go:86 | internal/web/server/middlewares.go::logged |  |  | /totp |  |  |
|  | github.com/thomiceli/opengist | POST | /-/settings/totp/regenerate | internal/web/handlers/auth/totp.go::RegenerateTotpRecoveryCodes | internal/web/server/router.go:87 | internal/web/server/middlewares.go::logged |  |  | /totp/regenerate |  |  |
|  | github.com/thomiceli/opengist | GET | /-/admin-panel | internal/web/handlers/admin/admin.go::AdminIndex | internal/web/server/router.go:93 | internal/web/server/middlewares.go::adminPermission |  |  | admin.AdminIndex |  |  |
|  | github.com/thomiceli/opengist | GET | /-/admin-panel/users | internal/web/handlers/admin/admin.go::AdminUsers | internal/web/server/router.go:94 | internal/web/server/middlewares.go::adminPermission |  |  | /users |  |  |
|  | github.com/thomiceli/opengist | POST | /-/admin-panel/users/:user/delete | internal/web/handlers/admin/admin.go::AdminUserDelete | internal/web/server/router.go:95 | internal/web/server/middlewares.go::adminPermission |  |  | /users/:user/delete |  |  |
|  | github.com/thomiceli/opengist | GET | /-/admin-panel/gists | internal/web/handlers/admin/admin.go::AdminGists | internal/web/server/router.go:96 | internal/web/server/middlewares.go::adminPermission |  |  | /gists |  |  |
|  | github.com/thomiceli/opengist | POST | /-/admin-panel/gists/:gist/delete | internal/web/handlers/admin/admin.go::AdminGistDelete | internal/web/server/router.go:97 | internal/web/server/middlewares.go::adminPermission |  |  | /gists/:gist/delete |  |  |
|  | github.com/thomiceli/opengist | GET | /-/admin-panel/invitations | internal/web/handlers/admin/admin.go::AdminInvitations | internal/web/server/router.go:98 | internal/web/server/middlewares.go::adminPermission |  |  | /invitations |  |  |
|  | github.com/thomiceli/opengist | POST | /-/admin-panel/invitations | internal/web/handlers/admin/admin.go::AdminInvitationsCreate | internal/web/server/router.go:99 | internal/web/server/middlewares.go::adminPermission |  |  | /invitations |  |  |
|  | github.com/thomiceli/opengist | POST | /-/admin-panel/invitations/:id/delete | internal/web/handlers/admin/admin.go::AdminInvitationsDelete | internal/web/server/router.go:100 | internal/web/server/middlewares.go::adminPermission |  |  | /invitations/:id/delete |  |  |
|  | github.com/thomiceli/opengist | GET | /-/admin-panel/actions | internal/web/handlers/admin/actions.go::AdminActions | internal/web/server/router.go:101 | internal/web/server/middlewares.go::adminPermission |  |  | /actions |  |  |
|  | github.com/thomiceli/opengist | POST | /-/admin-panel/sync-fs | internal/web/handlers/admin/actions.go::AdminSyncReposFromFS | internal/web/server/router.go:102 | internal/web/server/middlewares.go::adminPermission |  |  | /sync-fs |  |  |
|  | github.com/thomiceli/opengist | POST | /-/admin-panel/sync-db | internal/web/handlers/admin/actions.go::AdminSyncReposFromDB | internal/web/server/router.go:103 | internal/web/server/middlewares.go::adminPermission |  |  | /sync-db |  |  |
|  | github.com/thomiceli/opengist | POST | /-/admin-panel/gc-repos | internal/web/handlers/admin/actions.go::AdminGcRepos | internal/web/server/router.go:104 | internal/web/server/middlewares.go::adminPermission |  |  | /gc-repos |  |  |
|  | github.com/thomiceli/opengist | POST | /-/admin-panel/sync-previews | internal/web/handlers/admin/actions.go::AdminSyncGistPreviews | internal/web/server/router.go:105 | internal/web/server/middlewares.go::adminPermission |  |  | /sync-previews |  |  |
|  | github.com/thomiceli/opengist | POST | /-/admin-panel/reset-hooks | internal/web/handlers/admin/actions.go::AdminResetHooks | internal/web/server/router.go:106 | internal/web/server/middlewares.go::adminPermission |  |  | /reset-hooks |  |  |
|  | github.com/thomiceli/opengist | POST | /-/admin-panel/index-gists | internal/web/handlers/admin/actions.go::AdminIndexGists | internal/web/server/router.go:107 | internal/web/server/middlewares.go::adminPermission |  |  | /index-gists |  |  |
|  | github.com/thomiceli/opengist | POST | /-/admin-panel/sync-languages | internal/web/handlers/admin/actions.go::AdminSyncGistLanguages | internal/web/server/router.go:108 | internal/web/server/middlewares.go::adminPermission |  |  | /sync-languages |  |  |
|  | github.com/thomiceli/opengist | POST | /-/admin-panel/delete-expired-gists | internal/web/handlers/admin/actions.go::AdminDeleteExpiredGists | internal/web/server/router.go:109 | internal/web/server/middlewares.go::adminPermission |  |  | /delete-expired-gists |  |  |
|  | github.com/thomiceli/opengist | POST | /-/admin-panel/sync-ssh-keys | internal/web/handlers/admin/actions.go::AdminSyncSSHKeys | internal/web/server/router.go:110 | internal/web/server/middlewares.go::adminPermission |  |  | /sync-ssh-keys |  |  |
|  | github.com/thomiceli/opengist | GET | /-/admin-panel/configuration | internal/web/handlers/admin/admin.go::AdminConfig | internal/web/server/router.go:111 | internal/web/server/middlewares.go::adminPermission |  |  | /configuration |  |  |
|  | github.com/thomiceli/opengist | PUT | /-/admin-panel/set-config | internal/web/handlers/admin/admin.go::AdminSetConfig | internal/web/server/router.go:112 | internal/web/server/middlewares.go::adminPermission |  |  | /set-config |  |  |
|  | github.com/thomiceli/opengist | ANY | /init/* | internal/web/handlers/git/http.go::GitHttp | internal/web/server/router.go:116 | internal/web/server/middlewares.go::gistNewPushSoftInit |  | only when http.git-enabled |  |  |  |
|  | github.com/thomiceli/opengist | GET | /api/gists/:uuid | internal/web/handlers/api/v1/gist.go::GetGist | internal/web/server/router.go:127 | internal/web/server/middlewares.go::apiBindAuth, internal/web/server/middlewares.go::makeApiCheckRequireLogin |  |  | /gists/:uuid |  |  |
|  | github.com/thomiceli/opengist | PATCH | /api/gists/:uuid | internal/web/handlers/api/v1/gist_edit.go::UpdateGist | internal/web/server/router.go:128 | internal/web/server/middlewares.go::apiBindAuth, internal/web/server/middlewares.go::makeApiCheckRequireLogin, internal/web/server/middlewares.go::apiRequireAuth, internal/web/server/middlewares.go::apiScope |  |  | /gists/:uuid |  |  |
|  | github.com/thomiceli/opengist | DELETE | /api/gists/:uuid | internal/web/handlers/api/v1/gist_edit.go::DeleteGist | internal/web/server/router.go:129 | internal/web/server/middlewares.go::apiBindAuth, internal/web/server/middlewares.go::makeApiCheckRequireLogin, internal/web/server/middlewares.go::apiRequireAuth, internal/web/server/middlewares.go::apiScope |  |  | /gists/:uuid |  |  |
|  | github.com/thomiceli/opengist | GET | /api/gists/:uuid/commits | internal/web/handlers/api/v1/gist_commits.go::ListCommits | internal/web/server/router.go:130 | internal/web/server/middlewares.go::apiBindAuth, internal/web/server/middlewares.go::makeApiCheckRequireLogin |  |  | /gists/:uuid/commits |  |  |
|  | github.com/thomiceli/opengist | GET | /api/gists/:uuid/:sha | internal/web/handlers/api/v1/gist.go::GetGistRevision | internal/web/server/router.go:131 | internal/web/server/middlewares.go::apiBindAuth, internal/web/server/middlewares.go::makeApiCheckRequireLogin |  |  | /gists/:uuid/:sha |  |  |
|  | github.com/thomiceli/opengist | GET | /api/gists/:uuid/forks | internal/web/handlers/api/v1/gist_forks.go::ListForks | internal/web/server/router.go:132 | internal/web/server/middlewares.go::apiBindAuth, internal/web/server/middlewares.go::makeApiCheckRequireLogin |  |  | /gists/:uuid/forks |  |  |
|  | github.com/thomiceli/opengist | POST | /api/gists/:uuid/forks | internal/web/handlers/api/v1/gist_forks.go::ForkGist | internal/web/server/router.go:133 | internal/web/server/middlewares.go::apiBindAuth, internal/web/server/middlewares.go::makeApiCheckRequireLogin, internal/web/server/middlewares.go::apiRequireAuth, internal/web/server/middlewares.go::apiScope |  |  | /gists/:uuid/forks |  |  |
|  | github.com/thomiceli/opengist | GET | /api/gists/:uuid/like | internal/web/handlers/api/v1/gist_like.go::CheckLike | internal/web/server/router.go:134 | internal/web/server/middlewares.go::apiBindAuth, internal/web/server/middlewares.go::makeApiCheckRequireLogin, internal/web/server/middlewares.go::apiRequireAuth |  |  | /gists/:uuid/like |  |  |
|  | github.com/thomiceli/opengist | GET | /api/gists/:uuid/star | internal/web/handlers/api/v1/gist_like.go::CheckLike | internal/web/server/router.go:135 | internal/web/server/middlewares.go::apiBindAuth, internal/web/server/middlewares.go::makeApiCheckRequireLogin, internal/web/server/middlewares.go::apiRequireAuth |  |  | /gists/:uuid/star |  |  |
|  | github.com/thomiceli/opengist | PUT | /api/gists/:uuid/like | internal/web/handlers/api/v1/gist_like.go::ToggleLike | internal/web/server/router.go:136 | internal/web/server/middlewares.go::apiBindAuth, internal/web/server/middlewares.go::makeApiCheckRequireLogin, internal/web/server/middlewares.go::apiRequireAuth, internal/web/server/middlewares.go::apiScope |  |  | /gists/:uuid/like |  |  |
|  | github.com/thomiceli/opengist | PUT | /api/gists/:uuid/star | internal/web/handlers/api/v1/gist_like.go::ToggleLike | internal/web/server/router.go:137 | internal/web/server/middlewares.go::apiBindAuth, internal/web/server/middlewares.go::makeApiCheckRequireLogin, internal/web/server/middlewares.go::apiRequireAuth, internal/web/server/middlewares.go::apiScope |  |  | /gists/:uuid/star |  |  |
|  | github.com/thomiceli/opengist | GET | /api/gists/:uuid/files/:sha/:filename | internal/web/handlers/api/v1/gist_raw.go::RawFile | internal/web/server/router.go:138 | internal/web/server/middlewares.go::apiBindAuth, internal/web/server/middlewares.go::makeApiCheckRequireLogin |  |  | /gists/:uuid/files/:sha/:filename |  |  |
|  | github.com/thomiceli/opengist | GET | /api/gists | internal/web/handlers/api/v1/gist_list.go::ListGists | internal/web/server/router.go:144 | internal/web/server/middlewares.go::apiBindAuth, internal/web/server/middlewares.go::makeApiCheckRequireLogin |  |  | /gists |  |  |
|  | github.com/thomiceli/opengist | POST | /api/gists | internal/web/handlers/api/v1/gist_edit.go::CreateGist | internal/web/server/router.go:145 | internal/web/server/middlewares.go::apiBindAuth, internal/web/server/middlewares.go::makeApiCheckRequireLogin, internal/web/server/middlewares.go::apiRequireAuth, internal/web/server/middlewares.go::apiScope |  |  | /gists |  |  |
|  | github.com/thomiceli/opengist | GET | /api/gists/public | internal/web/handlers/api/v1/gist_list.go::ListPublicGists | internal/web/server/router.go:146 | internal/web/server/middlewares.go::apiBindAuth, internal/web/server/middlewares.go::makeApiCheckRequireLogin |  |  | /gists/public |  |  |
|  | github.com/thomiceli/opengist | GET | /api/gists/liked | internal/web/handlers/api/v1/gist_like.go::ListLikedGists | internal/web/server/router.go:147 | internal/web/server/middlewares.go::apiBindAuth, internal/web/server/middlewares.go::makeApiCheckRequireLogin, internal/web/server/middlewares.go::apiRequireAuth |  |  | /gists/liked |  |  |
|  | github.com/thomiceli/opengist | GET | /api/gists/starred | internal/web/handlers/api/v1/gist_like.go::ListLikedGists | internal/web/server/router.go:151 | internal/web/server/middlewares.go::apiBindAuth, internal/web/server/middlewares.go::makeApiCheckRequireLogin, internal/web/server/middlewares.go::apiRequireAuth |  |  | /gists/starred |  |  |
|  | github.com/thomiceli/opengist | GET | /api/gists/forked | internal/web/handlers/api/v1/gist_forks.go::ListForkedGists | internal/web/server/router.go:152 | internal/web/server/middlewares.go::apiBindAuth, internal/web/server/middlewares.go::makeApiCheckRequireLogin, internal/web/server/middlewares.go::apiRequireAuth |  |  | /gists/forked |  |  |
|  | github.com/thomiceli/opengist | GET | /api/user | internal/web/handlers/api/v1/user.go::GetUser | internal/web/server/router.go:154 | internal/web/server/middlewares.go::apiBindAuth, internal/web/server/middlewares.go::makeApiCheckRequireLogin, internal/web/server/middlewares.go::apiRequireAuth, internal/web/server/middlewares.go::apiScope |  |  | /user |  |  |
|  | github.com/thomiceli/opengist | PATCH | /api/user | internal/web/handlers/api/v1/user.go::UpdateUser | internal/web/server/router.go:155 | internal/web/server/middlewares.go::apiBindAuth, internal/web/server/middlewares.go::makeApiCheckRequireLogin, internal/web/server/middlewares.go::apiRequireAuth, internal/web/server/middlewares.go::apiScope |  |  | /user |  |  |
|  | github.com/thomiceli/opengist | GET | /api/user/:id | internal/web/handlers/api/v1/user.go::GetUserByID | internal/web/server/router.go:156 | internal/web/server/middlewares.go::apiBindAuth, internal/web/server/middlewares.go::makeApiCheckRequireLogin |  |  | /user/:id |  |  |
|  | github.com/thomiceli/opengist | GET | /api/users/:username | internal/web/handlers/api/v1/user.go::GetUserByUsername | internal/web/server/router.go:157 | internal/web/server/middlewares.go::apiBindAuth, internal/web/server/middlewares.go::makeApiCheckRequireLogin |  |  | /users/:username |  |  |
|  | github.com/thomiceli/opengist | GET | /api/users/:username/gists | internal/web/handlers/api/v1/user.go::ListUserGists | internal/web/server/router.go:158 | internal/web/server/middlewares.go::apiBindAuth, internal/web/server/middlewares.go::makeApiCheckRequireLogin |  |  | /users/:username/gists |  |  |
|  | github.com/thomiceli/opengist | GET | /api/users/:username/liked | internal/web/handlers/api/v1/user.go::ListUserLikedGists | internal/web/server/router.go:159 | internal/web/server/middlewares.go::apiBindAuth, internal/web/server/middlewares.go::makeApiCheckRequireLogin |  |  | /users/:username/liked |  |  |
|  | github.com/thomiceli/opengist | GET | /api/users/:username/starred | internal/web/handlers/api/v1/user.go::ListUserLikedGists | internal/web/server/router.go:160 | internal/web/server/middlewares.go::apiBindAuth, internal/web/server/middlewares.go::makeApiCheckRequireLogin |  |  | /users/:username/starred |  |  |
|  | github.com/thomiceli/opengist | GET | /api/users/:username/forked | internal/web/handlers/api/v1/user.go::ListUserForkedGists | internal/web/server/router.go:161 | internal/web/server/middlewares.go::apiBindAuth, internal/web/server/middlewares.go::makeApiCheckRequireLogin |  |  | /users/:username/forked |  |  |
|  | github.com/thomiceli/opengist | ANY | /api | internal/web/server/middlewares.go::noRouteFoundApi | internal/web/server/router.go:164 | internal/web/server/middlewares.go::apiBindAuth |  |  | apiV1.Any |  |  |
|  | github.com/thomiceli/opengist | GET | /api/openapi.yaml | internal/web/handlers/api/openapi.go::OpenAPISpec | internal/web/server/router.go:166 |  |  |  |  |  |  |
|  | github.com/thomiceli/opengist | POST | /api/ipc/hook/pre-receive | internal/web/handlers/ipc/hook.go::PreReceive | internal/web/server/router.go:169 | internal/web/server/middlewares.go::ipcAuth |  |  | /hook/pre-receive |  |  |
|  | github.com/thomiceli/opengist | POST | /api/ipc/hook/post-receive | internal/web/handlers/ipc/hook.go::PostReceive | internal/web/server/router.go:170 | internal/web/server/middlewares.go::ipcAuth |  |  | /hook/post-receive |  |  |
|  | github.com/thomiceli/opengist | POST | /api/ipc/ssh/keys | internal/web/handlers/ipc/ssh.go::SSHKeys | internal/web/server/router.go:171 | internal/web/server/middlewares.go::ipcAuth |  |  | /ssh/keys |  |  |
|  | github.com/thomiceli/opengist | POST | /api/ipc/ssh/command | internal/web/handlers/ipc/ssh.go::SSHCommand | internal/web/server/router.go:172 | internal/web/server/middlewares.go::ipcAuth |  |  | /ssh/command |  |  |
|  | github.com/thomiceli/opengist | ANY | /api/* | internal/web/server/middlewares.go::noRouteFoundApi | internal/web/server/router.go:174 |  |  |  |  |  |  |
|  | github.com/thomiceli/opengist | GET | /-/all | internal/web/handlers/gist/all.go::AllGists | internal/web/server/router.go:176 | internal/web/server/middlewares.go::checkRequireLogin, internal/web/server/middlewares.go::setAllGistsMode |  |  |  | all |  |
|  | github.com/thomiceli/opengist | GET | /-/liked | internal/web/handlers/gist/all.go::AllGists | internal/web/server/router.go:177 | internal/web/server/middlewares.go::checkRequireLogin, internal/web/server/middlewares.go::setAllGistsMode |  |  |  | all-liked |  |
|  | github.com/thomiceli/opengist | GET | /-/forked | internal/web/handlers/gist/all.go::AllGists | internal/web/server/router.go:178 | internal/web/server/middlewares.go::checkRequireLogin, internal/web/server/middlewares.go::setAllGistsMode |  |  |  | all-forked |  |
|  | github.com/thomiceli/opengist | GET | /-/topics | internal/web/handlers/gist/topics.go::Topics | internal/web/server/router.go:179 | internal/web/server/middlewares.go::checkRequireLogin |  |  |  |  |  |
|  | github.com/thomiceli/opengist | GET | /-/users | internal/web/handlers/gist/users.go::Users | internal/web/server/router.go:180 | internal/web/server/middlewares.go::checkRequireLogin |  |  |  |  |  |
|  | github.com/thomiceli/opengist | GET | /-/search | internal/web/handlers/gist/all.go::Search | internal/web/server/router.go:183 | internal/web/server/middlewares.go::checkRequireLogin |  | when an index is enabled |  |  |  |
|  | github.com/thomiceli/opengist | GET | /-/search | internal/web/handlers/gist/all.go::AllGists | internal/web/server/router.go:185 | internal/web/server/middlewares.go::checkRequireLogin, internal/web/server/middlewares.go::setAllGistsMode |  | when no index is enabled |  | search |  |
|  | github.com/thomiceli/opengist | GET | /:user | internal/web/handlers/gist/all.go::AllGists | internal/web/server/router.go:188 | internal/web/server/middlewares.go::checkRequireLogin, internal/web/server/middlewares.go::setAllGistsMode |  |  |  | fromUser |  |
|  | github.com/thomiceli/opengist | GET | /:user/-/liked | internal/web/handlers/gist/all.go::AllGists | internal/web/server/router.go:189 | internal/web/server/middlewares.go::checkRequireLogin, internal/web/server/middlewares.go::setAllGistsMode |  |  |  | liked |  |
|  | github.com/thomiceli/opengist | GET | /:user/-/forked | internal/web/handlers/gist/all.go::AllGists | internal/web/server/router.go:190 | internal/web/server/middlewares.go::checkRequireLogin, internal/web/server/middlewares.go::setAllGistsMode |  |  |  | forked |  |
|  | github.com/thomiceli/opengist | GET | /-/topics/:topic | internal/web/handlers/gist/all.go::AllGists | internal/web/server/router.go:192 | internal/web/server/middlewares.go::checkRequireLogin, internal/web/server/middlewares.go::setAllGistsMode |  |  |  | topics |  |
|  | github.com/thomiceli/opengist | GET | /:user/:gistname | internal/web/handlers/gist/gist.go::GistIndex | internal/web/server/router.go:197 | internal/web/server/middlewares.go::makeCheckRequireLogin, internal/web/server/middlewares.go::gistInit |  | a name that ends in .js or .json is answered by GistJs or GistJson | gist.GistIndex |  |  |
|  | github.com/thomiceli/opengist | GET | /:user/:gistname/rev/:revision | internal/web/handlers/gist/gist.go::GistIndex | internal/web/server/router.go:198 | internal/web/server/middlewares.go::makeCheckRequireLogin, internal/web/server/middlewares.go::gistInit |  |  | /rev/:revision |  |  |
|  | github.com/thomiceli/opengist | GET | /:user/:gistname/revisions | internal/web/handlers/gist/revisions.go::Revisions | internal/web/server/router.go:199 | internal/web/server/middlewares.go::makeCheckRequireLogin, internal/web/server/middlewares.go::gistInit |  |  | /revisions |  |  |
|  | github.com/thomiceli/opengist | GET | /:user/:gistname/archive/:revision | internal/web/handlers/gist/download.go::DownloadZip | internal/web/server/router.go:200 | internal/web/server/middlewares.go::makeCheckRequireLogin, internal/web/server/middlewares.go::gistInit |  |  | /archive/:revision |  |  |
|  | github.com/thomiceli/opengist | POST | /:user/:gistname/visibility | internal/web/handlers/gist/edit.go::EditVisibility | internal/web/server/router.go:201 | internal/web/server/middlewares.go::makeCheckRequireLogin, internal/web/server/middlewares.go::gistInit, internal/web/server/middlewares.go::logged, internal/web/server/middlewares.go::writePermission |  |  | /visibility |  |  |
|  | github.com/thomiceli/opengist | POST | /:user/:gistname/archive | internal/web/handlers/gist/edit.go::ToggleArchive | internal/web/server/router.go:202 | internal/web/server/middlewares.go::makeCheckRequireLogin, internal/web/server/middlewares.go::gistInit, internal/web/server/middlewares.go::logged, internal/web/server/middlewares.go::writePermission |  |  | /archive |  |  |
|  | github.com/thomiceli/opengist | POST | /:user/:gistname/delete | internal/web/handlers/gist/delete.go::DeleteGist | internal/web/server/router.go:203 | internal/web/server/middlewares.go::makeCheckRequireLogin, internal/web/server/middlewares.go::gistInit, internal/web/server/middlewares.go::logged, internal/web/server/middlewares.go::writePermission |  |  | /delete |  |  |
|  | github.com/thomiceli/opengist | GET | /:user/:gistname/raw/:revision/:file | internal/web/handlers/gist/download.go::RawFile | internal/web/server/router.go:204 | internal/web/server/middlewares.go::makeCheckRequireLogin, internal/web/server/middlewares.go::gistInit |  |  | /raw/:revision/:file |  |  |
|  | github.com/thomiceli/opengist | HEAD | /:user/:gistname/raw/:revision/:file | internal/web/handlers/gist/download.go::RawFile | internal/web/server/router.go:205 | internal/web/server/middlewares.go::makeCheckRequireLogin, internal/web/server/middlewares.go::gistInit |  |  | /raw/:revision/:file |  |  |
|  | github.com/thomiceli/opengist | GET | /:user/:gistname/download/:revision/:file | internal/web/handlers/gist/download.go::DownloadFile | internal/web/server/router.go:206 | internal/web/server/middlewares.go::makeCheckRequireLogin, internal/web/server/middlewares.go::gistInit |  |  | /download/:revision/:file |  |  |
|  | github.com/thomiceli/opengist | HEAD | /:user/:gistname/download/:revision/:file | internal/web/handlers/gist/download.go::DownloadFile | internal/web/server/router.go:207 | internal/web/server/middlewares.go::makeCheckRequireLogin, internal/web/server/middlewares.go::gistInit |  |  | /download/:revision/:file |  |  |
|  | github.com/thomiceli/opengist | GET | /:user/:gistname/settings | internal/web/handlers/gist/settings.go::GistSettings | internal/web/server/router.go:208 | internal/web/server/middlewares.go::makeCheckRequireLogin, internal/web/server/middlewares.go::gistInit, internal/web/server/middlewares.go::logged, internal/web/server/middlewares.go::writePermission |  |  | /settings |  |  |
|  | github.com/thomiceli/opengist | POST | /:user/:gistname/metadata | internal/web/handlers/gist/settings.go::EditMetadata | internal/web/server/router.go:209 | internal/web/server/middlewares.go::makeCheckRequireLogin, internal/web/server/middlewares.go::gistInit, internal/web/server/middlewares.go::logged, internal/web/server/middlewares.go::writePermission, internal/web/server/middlewares.go::notArchived |  |  | /metadata |  |  |
|  | github.com/thomiceli/opengist | GET | /:user/:gistname/edit | internal/web/handlers/gist/edit.go::Edit | internal/web/server/router.go:210 | internal/web/server/middlewares.go::makeCheckRequireLogin, internal/web/server/middlewares.go::gistInit, internal/web/server/middlewares.go::logged, internal/web/server/middlewares.go::writePermission, internal/web/server/middlewares.go::notArchived |  |  | /edit |  |  |
|  | github.com/thomiceli/opengist | POST | /:user/:gistname/edit | internal/web/handlers/gist/create.go::ProcessCreate | internal/web/server/router.go:211 | internal/web/server/middlewares.go::makeCheckRequireLogin, internal/web/server/middlewares.go::gistInit, internal/web/server/middlewares.go::logged, internal/web/server/middlewares.go::writePermission, internal/web/server/middlewares.go::notArchived |  |  | /edit |  |  |
|  | github.com/thomiceli/opengist | POST | /:user/:gistname/like | internal/web/handlers/gist/like.go::Like | internal/web/server/router.go:212 | internal/web/server/middlewares.go::makeCheckRequireLogin, internal/web/server/middlewares.go::gistInit, internal/web/server/middlewares.go::logged |  |  | /like |  |  |
|  | github.com/thomiceli/opengist | GET | /:user/:gistname/likes | internal/web/handlers/gist/like.go::Likes | internal/web/server/router.go:213 | internal/web/server/middlewares.go::makeCheckRequireLogin, internal/web/server/middlewares.go::gistInit, internal/web/server/middlewares.go::checkRequireLogin |  |  | /likes |  |  |
|  | github.com/thomiceli/opengist | POST | /:user/:gistname/fork | internal/web/handlers/gist/fork.go::Fork | internal/web/server/router.go:214 | internal/web/server/middlewares.go::makeCheckRequireLogin, internal/web/server/middlewares.go::gistInit, internal/web/server/middlewares.go::logged |  |  | /fork |  |  |
|  | github.com/thomiceli/opengist | GET | /:user/:gistname/forks | internal/web/handlers/gist/fork.go::Forks | internal/web/server/router.go:215 | internal/web/server/middlewares.go::makeCheckRequireLogin, internal/web/server/middlewares.go::gistInit, internal/web/server/middlewares.go::checkRequireLogin |  |  | /forks |  |  |
|  | github.com/thomiceli/opengist | PUT | /:user/:gistname/checkbox | internal/web/handlers/gist/edit.go::Checkbox | internal/web/server/router.go:216 | internal/web/server/middlewares.go::makeCheckRequireLogin, internal/web/server/middlewares.go::gistInit, internal/web/server/middlewares.go::logged, internal/web/server/middlewares.go::writePermission, internal/web/server/middlewares.go::notArchived |  |  | /checkbox |  |  |
|  | github.com/thomiceli/opengist | GET | /assets/* | internal/web/server/router.go:221 | internal/web/server/router.go:221 |  |  | anonymous handler: embedded assets, then a custom HTML template, then the custom folder |  |  |  |
|  | github.com/thomiceli/opengist | ANY | /:user/:gistname/* | internal/web/handlers/git/http.go::GitHttp | internal/web/server/router.go:242 | internal/web/server/middlewares.go::gistSoftInit |  | only when http.git-enabled |  |  |  |
|  | github.com/thomiceli/opengist | ANY | /* | internal/web/server/middlewares.go::noRouteFound | internal/web/server/router.go:245 |  |  |  |  |  |  |
|  | github.com/thomiceli/opengist | GET | /metrics | internal/web/handlers/metrics/server.go:26 | internal/web/handlers/metrics/server.go:26 |  |  | second HTTP server, on metrics.port, only when metrics.enabled; anonymous handler |  |  |  |
| git over HTTP, matched inside GitHttp | github.com/thomiceli/opengist | POST | /:user/:gistname/git-upload-pack | internal/web/handlers/git/pack.go::uploadPack | internal/web/handlers/git/http.go:24 |  |  |  | /git-upload-pack$ |  |  |
| git over HTTP, matched inside GitHttp | github.com/thomiceli/opengist | POST | /:user/:gistname/git-receive-pack | internal/web/handlers/git/pack.go::receivePack | internal/web/handlers/git/http.go:25 |  |  |  | /git-receive-pack$ |  | /init/:token/git-receive-pack and /init/git-receive-pack |
| git over HTTP, matched inside GitHttp | github.com/thomiceli/opengist | GET | /:user/:gistname/info/refs | internal/web/handlers/git/pack.go::infoRefs | internal/web/handlers/git/http.go:26 |  |  |  | /info/refs$ |  | /init/info/refs (creates the gist and redirects) and /init/:token/info/refs |
| git over HTTP, matched inside GitHttp | github.com/thomiceli/opengist | GET | /:user/:gistname/HEAD | internal/web/handlers/git/dumb.go::textFile | internal/web/handlers/git/http.go:27 |  |  |  | /HEAD$ |  |  |
| git over HTTP, matched inside GitHttp | github.com/thomiceli/opengist | GET | /:user/:gistname/objects/info/alternates | internal/web/handlers/git/dumb.go::textFile | internal/web/handlers/git/http.go:28 |  |  |  | /objects/info/alternates$ |  |  |
| git over HTTP, matched inside GitHttp | github.com/thomiceli/opengist | GET | /:user/:gistname/objects/info/http-alternates | internal/web/handlers/git/dumb.go::textFile | internal/web/handlers/git/http.go:29 |  |  |  | /objects/info/http-alternates$ |  |  |
| git over HTTP, matched inside GitHttp | github.com/thomiceli/opengist | GET | /:user/:gistname/objects/info/packs | internal/web/handlers/git/dumb.go::infoPacks | internal/web/handlers/git/http.go:30 |  |  |  | /objects/info/packs$ |  |  |
| git over HTTP, matched inside GitHttp | github.com/thomiceli/opengist | GET | /:user/:gistname/objects/info/{name} | internal/web/handlers/git/dumb.go::textFile | internal/web/handlers/git/http.go:31 |  |  |  | /objects/info/[^/] |  |  |
| git over HTTP, matched inside GitHttp | github.com/thomiceli/opengist | GET | /:user/:gistname/objects/{xx}/{hash} | internal/web/handlers/git/dumb.go::looseObject | internal/web/handlers/git/http.go:32 |  |  |  | /objects/[0-9a-f]{2} |  |  |
| git over HTTP, matched inside GitHttp | github.com/thomiceli/opengist | GET | /:user/:gistname/objects/pack/pack-{hash}.pack | internal/web/handlers/git/dumb.go::packFile | internal/web/handlers/git/http.go:33 |  |  |  | /objects/pack/pack- |  |  |
| git over HTTP, matched inside GitHttp | github.com/thomiceli/opengist | GET | /:user/:gistname/objects/pack/pack-{hash}.idx | internal/web/handlers/git/dumb.go::idxFile | internal/web/handlers/git/http.go:34 |  |  |  | /objects/pack/pack- |  |  |

### page

| module | template | title | rendered_by | at | route | scripts | also | includes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/thomiceli/opengist | templates/pages/create.html | Create a new gist | internal/web/handlers/gist/create.go::Create | internal/web/handlers/gist/create.go:23 | / | public/ts/editor.ts |  |  |
| github.com/thomiceli/opengist | templates/pages/edit.html | Edit gist | internal/web/handlers/gist/edit.go::Edit | internal/web/handlers/gist/edit.go:22 | /:user/:gistname/edit | public/ts/editor.ts |  |  |
| github.com/thomiceli/opengist | templates/pages/gist.html | {gist title} | internal/web/handlers/gist/gist.go::GistIndex | internal/web/handlers/gist/gist.go:49 | /:user/:gistname |  | /:user/:gistname/rev/:revision | templates/partials/gist_header.html |
| github.com/thomiceli/opengist | templates/pages/revisions.html | Revisions | internal/web/handlers/gist/revisions.go::Revisions | internal/web/handlers/gist/revisions.go:29 | /:user/:gistname/revisions |  |  | templates/partials/gist_header.html, templates/partials/pagination.html |
| github.com/thomiceli/opengist | templates/pages/likes.html | Likes | internal/web/handlers/gist/like.go::Likes | internal/web/handlers/gist/like.go:52 | /:user/:gistname/likes |  |  | templates/partials/gist_header.html, templates/partials/pagination.html |
| github.com/thomiceli/opengist | templates/pages/forks.html | Forks | internal/web/handlers/gist/fork.go::Forks | internal/web/handlers/gist/fork.go:88 | /:user/:gistname/forks |  |  | templates/partials/gist_header.html, templates/partials/pagination.html |
| github.com/thomiceli/opengist | templates/pages/gist_settings.html | Settings of a gist | internal/web/handlers/gist/settings.go::GistSettings | internal/web/handlers/gist/settings.go:18 | /:user/:gistname/settings |  |  |  |
| github.com/thomiceli/opengist | templates/pages/all.html | All gists | internal/web/handlers/gist/all.go::AllGists | internal/web/handlers/gist/all.go:207 | /-/all |  | /-/liked, /-/forked, /:user, /:user/-/liked, /:user/-/forked, /-/topics/:topic, and /-/search without an index | templates/partials/gist.html, templates/partials/pagination.html |
| github.com/thomiceli/opengist | templates/pages/search.html | Search results | internal/web/handlers/gist/all.go::Search | internal/web/handlers/gist/all.go:307 | /-/search |  |  | templates/partials/gist.html, templates/partials/pagination.html |
| github.com/thomiceli/opengist | templates/pages/topics.html | Topics | internal/web/handlers/gist/topics.go::Topics | internal/web/handlers/gist/topics.go:31 | /-/topics |  |  | templates/partials/pagination.html |
| github.com/thomiceli/opengist | templates/pages/explore_users.html | Users | internal/web/handlers/gist/users.go::Users | internal/web/handlers/gist/users.go:57 | /-/users |  |  | templates/partials/pagination.html |
| github.com/thomiceli/opengist | templates/pages/auth_form.html | Login | internal/web/handlers/auth/password.go::Login | internal/web/handlers/auth/password.go:114 | /-/login | public/ts/webauthn.ts |  |  |
| github.com/thomiceli/opengist | templates/pages/auth_form.html | New account | internal/web/handlers/auth/password.go::Register | internal/web/handlers/auth/password.go:37 | /-/register | public/ts/webauthn.ts |  |  |
| github.com/thomiceli/opengist | templates/pages/oauth_register.html | Complete your registration | internal/web/handlers/auth/oauth.go::OauthRegister | internal/web/handlers/auth/oauth.go:177 | /oauth/register |  |  |  |
| github.com/thomiceli/opengist | templates/pages/mfa.html | Multi-factor authentication | internal/web/handlers/auth/mfa.go::Mfa | internal/web/handlers/auth/mfa.go:21 | /mfa | public/ts/webauthn.ts |  |  |
| github.com/thomiceli/opengist | templates/pages/settings_account.html | Account | internal/web/handlers/settings/settings.go::UserAccount | internal/web/handlers/settings/settings.go:20 | /-/settings |  |  |  |
| github.com/thomiceli/opengist | templates/pages/settings_authentication.html | Authentication | internal/web/handlers/settings/settings.go::UserAuthentication | internal/web/handlers/settings/settings.go:42 | /-/settings/authentication | public/ts/webauthn.ts |  |  |
| github.com/thomiceli/opengist | templates/pages/totp.html | Time based one-time password (TOTP) | internal/web/handlers/auth/totp.go::BeginTotp | internal/web/handlers/auth/totp.go:41 | /-/settings/totp/generate |  | rendered by POST /-/settings/totp/generate and POST /-/settings/totp/regenerate with the recovery codes |  |
| github.com/thomiceli/opengist | templates/pages/settings_ssh.html | SSH | internal/web/handlers/settings/settings.go::UserSSHKeys | internal/web/handlers/settings/settings.go:56 | /-/settings/ssh |  |  |  |
| github.com/thomiceli/opengist | templates/pages/settings_style.html | Style | internal/web/handlers/settings/settings.go::UserStyle | internal/web/handlers/settings/settings.go:63 | /-/settings/style |  |  |  |
| github.com/thomiceli/opengist | templates/pages/settings_tokens.html | Access tokens | internal/web/handlers/settings/access_token.go::AccessTokens | internal/web/handlers/settings/access_token.go:26 | /-/settings/access-tokens |  |  |  |
| github.com/thomiceli/opengist | templates/pages/admin_index.html | General | internal/web/handlers/admin/admin.go::AdminIndex | internal/web/handlers/admin/admin.go:59 | /-/admin-panel |  |  |  |
| github.com/thomiceli/opengist | templates/pages/admin_actions.html | Actions | internal/web/handlers/admin/actions.go::AdminActions | internal/web/handlers/admin/actions.go:69 | /-/admin-panel/actions |  |  |  |
| github.com/thomiceli/opengist | templates/pages/admin_users.html | Users | internal/web/handlers/admin/admin.go::AdminUsers | internal/web/handlers/admin/admin.go:79 | /-/admin-panel/users |  |  | templates/partials/pagination.html |
| github.com/thomiceli/opengist | templates/pages/admin_gists.html | Gists | internal/web/handlers/admin/admin.go::AdminGists | internal/web/handlers/admin/admin.go:97 | /-/admin-panel/gists |  |  | templates/partials/pagination.html |
| github.com/thomiceli/opengist | templates/pages/admin_invitations.html | Invitations | internal/web/handlers/admin/admin.go::AdminInvitations | internal/web/handlers/admin/admin.go:166 | /-/admin-panel/invitations |  |  |  |
| github.com/thomiceli/opengist | templates/pages/admin_config.html | Configuration | internal/web/handlers/admin/admin.go::AdminConfig | internal/web/handlers/admin/admin.go:139 | /-/admin-panel/configuration |  |  |  |
| github.com/thomiceli/opengist | templates/pages/error.html | {error} | internal/web/server/middlewares.go::errorHandler | internal/web/server/middlewares.go:125 | any address that fails |  |  |  |
| github.com/thomiceli/opengist | templates/partials/gist_embed.html | embedded gist | internal/web/handlers/gist/gist.go::GistJs | internal/web/handlers/gist/gist.go:183 | /:user/:gistname.js |  | /:user/:gistname.json |  |
| opengist-docs | docs/.vitepress/theme/layouts/Home.vue | Opengist — self-hosted pastebin powered by Git | docs/index.md | docs/index.md:2 | / |  |  |  |
| opengist-docs | docs/changelog.md |  | docs/changelog.md | docs/changelog.md:6 | /changelog |  |  |  |
| opengist-docs | docs/api/[operation].md |  | docs/api/[operation].paths.ts | docs/api/[operation].paths.ts:6 | /docs/api/{operation} |  |  |  |
| opengist-docs | docs/api/schemas/[schema].md |  | docs/api/schemas/[schema].paths.ts | docs/api/schemas/[schema].paths.ts | /docs/api/schemas/{schema} |  |  |  |
| opengist-docs | docs/api.md | Opengist API Reference | docs/api.md | docs/api.md:5 | /docs/api |  |  |  |

### action

| label | in | at | does | handler |
| --- | --- | --- | --- | --- |
| Create public gist / Create unlisted gist / Create private gist | templates/pages/create.html | templates/pages/create.html:5 | POST / (form #create; public/ts/editor.ts fills the file contents at submit) |  |
| Preview | public/ts/editor.ts | public/ts/editor.ts:166 | POST /preview |  |
| file chosen or dropped in the upload zone | public/ts/editor.ts | public/ts/editor.ts:412 | POST /upload |  |
| remove an uploaded file | public/ts/editor.ts | public/ts/editor.ts:468 | DELETE /upload/:uuid |  |
| Save | templates/pages/edit.html | templates/pages/edit.html:5 | POST /:user/:gistname/edit |  |
| task list checkbox | public/ts/gist-checkbox.ts | public/ts/gist-checkbox.ts:40 | PUT /:user/:gistname/checkbox |  |
| Like / Unlike | templates/partials/gist_header.html | templates/partials/gist_header.html:25 | POST /:user/:gistname/like |  |
| Fork | templates/partials/gist_header.html | templates/partials/gist_header.html:40 | POST /:user/:gistname/fork |  |
| Archive / Unarchive (menu) | templates/partials/gist_header.html | templates/partials/gist_header.html:137 | POST /:user/:gistname/archive |  |
| Delete (menu) | templates/partials/gist_header.html | templates/partials/gist_header.html:145 | POST /:user/:gistname/delete |  |
| Download ZIP | templates/partials/gist_header.html | templates/partials/gist_header.html:115 | GET /:user/:gistname/archive/:revision |  |
| Raw | templates/pages/gist.html | templates/pages/gist.html:33 | GET /:user/:gistname/raw/:revision/:file |  |
| download of a file | templates/pages/gist.html | templates/pages/gist.html:46 | GET /:user/:gistname/download/:revision/:file |  |
| metadata form | templates/pages/gist_settings.html | templates/pages/gist_settings.html:13 | POST /:user/:gistname/metadata |  |
| visibility form | templates/pages/gist_settings.html | templates/pages/gist_settings.html:48 | POST /:user/:gistname/visibility |  |
| Archive / Unarchive | templates/pages/gist_settings.html | templates/pages/gist_settings.html:70 | POST /:user/:gistname/archive |  |
| Delete this gist | templates/pages/gist_settings.html | templates/pages/gist_settings.html:90 | POST /:user/:gistname/delete |  |
| search box of the header | templates/layouts/base.html | templates/layouts/base.html:94 | GET /-/search?q= |  |
| gist filters | templates/pages/all.html | templates/pages/all.html:48 | GET /-/all, /:user or /-/topics/:topic with title, language, visibility and topics |  |
| Search users | templates/pages/explore_users.html | templates/pages/explore_users.html:9 | GET /-/users?q= |  |
| Login / Register | templates/pages/auth_form.html | templates/pages/auth_form.html:22 | POST /-/login or POST /-/register (the form has no action: it posts to its own address, with the invitation code of the query) |  |
| Login with passkey | public/ts/webauthn.ts | public/ts/webauthn.ts:102 | POST /webauthn/login, then POST /webauthn/login/finish |  |
| Continue with GitHub account | templates/pages/auth_form.html | templates/pages/auth_form.html:62 | GET /oauth/github |  |
| Continue with GitLab account | templates/pages/auth_form.html | templates/pages/auth_form.html:65 | GET /oauth/gitlab |  |
| Continue with Gitea account | templates/pages/auth_form.html | templates/pages/auth_form.html:68 | GET /oauth/gitea |  |
| Continue with OpenID account | templates/pages/auth_form.html | templates/pages/auth_form.html:71 | GET /oauth/openid-connect |  |
| Create account | templates/pages/oauth_register.html | templates/pages/oauth_register.html:14 | POST /oauth/register (the form has no action) |  |
| Use passkey | public/ts/webauthn.ts | public/ts/webauthn.ts:175 | POST /webauthn/assertion, then POST /webauthn/assertion/finish, on the /mfa page |  |
| Submit (TOTP code) | templates/pages/mfa.html | templates/pages/mfa.html:30 | POST /mfa/totp/assertion |  |
| Logout | templates/layouts/base.html | templates/layouts/base.html:138 | GET /-/logout |  |
| avatar file | templates/pages/settings_account.html | templates/pages/settings_account.html:23 | POST /-/settings/avatar |  |
| Remove avatar | templates/pages/settings_account.html | templates/pages/settings_account.html:29 | DELETE /-/settings/avatar (POST with _method) |  |
| Change username | templates/pages/settings_account.html | templates/pages/settings_account.html:44 | PUT /-/settings/username (POST with _method) |  |
| Set email | templates/pages/settings_account.html | templates/pages/settings_account.html:63 | POST /-/settings/email |  |
| Delete account | templates/pages/settings_account.html | templates/pages/settings_account.html:82 | DELETE /-/settings/account (POST with _method) |  |
| Change password / Create password | templates/pages/settings_authentication.html | templates/pages/settings_authentication.html:15 | PUT /-/settings/password (POST with _method) |  |
| Disable TOTP | templates/pages/settings_authentication.html | templates/pages/settings_authentication.html:41 | DELETE /-/settings/totp (POST with _method) |  |
| Regenerate recovery codes | templates/pages/settings_authentication.html | templates/pages/settings_authentication.html:46 | POST /-/settings/totp/regenerate |  |
| Use TOTP | templates/pages/settings_authentication.html | templates/pages/settings_authentication.html:51 | GET /-/settings/totp/generate |  |
| Submit (first TOTP code) | templates/pages/totp.html | templates/pages/totp.html:32 | POST /-/settings/totp/generate |  |
| Bind passkey | public/ts/webauthn.ts | public/ts/webauthn.ts:35 | POST /webauthn/bind, then POST /webauthn/bind/finish |  |
| Delete (passkey) | templates/pages/settings_authentication.html | templates/pages/settings_authentication.html:89 | DELETE /-/settings/passkeys/:id (POST with _method) |  |
| Link / Unlink GitHub account | templates/pages/settings_authentication.html | templates/pages/settings_authentication.html:116 | GET /oauth/github, or GET /oauth/github/unlink (line 113) |  |
| Link / Unlink GitLab account | templates/pages/settings_authentication.html | templates/pages/settings_authentication.html:128 | GET /oauth/gitlab, or GET /oauth/gitlab/unlink (line 125) |  |
| Link / Unlink Gitea account | templates/pages/settings_authentication.html | templates/pages/settings_authentication.html:140 | GET /oauth/gitea, or GET /oauth/gitea/unlink (line 137) |  |
| Link / Unlink OpenID account | templates/pages/settings_authentication.html | templates/pages/settings_authentication.html:152 | GET /oauth/openid-connect, or GET /oauth/openid-connect/unlink (line 149) |  |
| Add SSH key | templates/pages/settings_ssh.html | templates/pages/settings_ssh.html:15 | POST /-/settings/ssh-keys |  |
| Delete (SSH key) | templates/pages/settings_ssh.html | templates/pages/settings_ssh.html:48 | DELETE /-/settings/ssh-keys/:id (POST with _method) |  |
| Create access token | templates/pages/settings_tokens.html | templates/pages/settings_tokens.html:27 | POST /-/settings/access-tokens |  |
| Delete (access token) | templates/pages/settings_tokens.html | templates/pages/settings_tokens.html:85 | DELETE /-/settings/access-tokens/:id (POST with _method) |  |
| Save style | templates/pages/settings_style.html | templates/pages/settings_style.html:12 | POST /-/settings/style |  |
| Run (a maintenance action) | templates/pages/admin_actions.html | templates/pages/admin_actions.html:36 | POST /-/admin-panel/{action}, the nine paths of adminActions | internal/web/handlers/admin/actions.go::adminActions |
| list of running actions, polled | templates/pages/admin_actions.html | templates/pages/admin_actions.html:12 | GET /-/admin-panel/actions every 3 seconds (htmx), while an action runs |  |
| Delete (user) | templates/pages/admin_users.html | templates/pages/admin_users.html:26 | POST /-/admin-panel/users/:user/delete |  |
| Delete (gist) | templates/pages/admin_gists.html | templates/pages/admin_gists.html:34 | POST /-/admin-panel/gists/:gist/delete |  |
| Create invitation | templates/pages/admin_invitations.html | templates/pages/admin_invitations.html:13 | POST /-/admin-panel/invitations (the form has no action) |  |
| Delete (invitation) | templates/pages/admin_invitations.html | templates/pages/admin_invitations.html:62 | POST /-/admin-panel/invitations/:id/delete |  |
| switch of a setting | templates/pages/admin_config.html | templates/pages/admin_config.html:121 | PUT /-/admin-panel/set-config (htmx) |  |

### main

| module | symbol | how |
| --- | --- | --- |
| github.com/thomiceli/opengist | opengist.go::main | the binary; cli.App runs the subcommands |
| opengist | public/ts/main.ts::init | Vite input of every page |
| opengist | public/ts/editor.ts::initEditorPage | Vite input of the create and edit pages |
| opengist | public/ts/webauthn.ts::initWebauthn | Vite input of the login, MFA and authentication pages |
| opengist | public/ts/embed.ts | Vite input that carries the styles of the embedded gist |
| opengist | public/vite.config.js:20 | the seven Vite inputs; auto.ts, light.ts and dark.ts are empty and carry only the styles |
| opengist-docs | docs/.vitepress/config.mts:119 | VitePress site configuration |
| opengist-docs | docs/.vitepress/theme/index.ts::enhanceApp | VitePress theme |

### command

| module | what | command | symbol | at | started_by |
| --- | --- | --- | --- | --- | --- |
| github.com/thomiceli/opengist | default command: starts the HTTP, SSH and metrics servers and the scheduler | opengist start | internal/cli/main.go::CmdStart | internal/cli/main.go:34 |  |
| github.com/thomiceli/opengist | prints the version | opengist version | internal/cli/main.go::CmdVersion | internal/cli/main.go:25 |  |
| github.com/thomiceli/opengist | creates a user | opengist admin create-user | internal/cli/admin.go::CmdAdminCreateUser | internal/cli/admin.go:67 |  |
| github.com/thomiceli/opengist | sets the password of a user | opengist admin reset-password | internal/cli/admin.go::CmdAdminResetPassword | internal/cli/admin.go:193 |  |
| github.com/thomiceli/opengist | inverts the administrator flag of a user | opengist admin toggle-admin | internal/cli/admin.go::CmdAdminToggleAdmin | internal/cli/admin.go:227 |  |
| github.com/thomiceli/opengist | hidden; Git runs it from the hook file of every repository | opengist hook pre-receive | internal/cli/hook.go::CmdHookPreReceive | internal/cli/hook.go:21 | internal/git/commands.go:751 |
| github.com/thomiceli/opengist | hidden; Git runs it from the hook file of every repository | opengist hook post-receive | internal/cli/hook.go::CmdHookPostReceive | internal/cli/hook.go:33 | internal/git/commands.go:751 |
| github.com/thomiceli/opengist | hidden; sshd runs it as AuthorizedKeysCommand | opengist keys | internal/cli/keys.go::CmdKeys | internal/cli/keys.go:28 |  |
| github.com/thomiceli/opengist | hidden; the forced command of an authorized_keys line | opengist shell | internal/cli/shell.go::CmdShell | internal/cli/shell.go:21 | internal/ssh/authorized_keys.go:46 |

### ssh

| module | what | request | symbol | at |
| --- | --- | --- | --- | --- |
| github.com/thomiceli/opengist | clone or pull on the built-in SSH server, port 2222 by default | exec git-upload-pack | internal/ssh/git_ssh.go::RunGitCommand | internal/ssh/run.go:107 |
| github.com/thomiceli/opengist | push on the built-in SSH server | exec git-receive-pack | internal/ssh/git_ssh.go::RunGitCommand | internal/ssh/run.go:107 |
| github.com/thomiceli/opengist | a greeting, then the session ends | shell | internal/ssh/run.go::handleConnexion | internal/ssh/run.go:103 |

### scheduled

| module | what | symbol | at | every | started_at |
| --- | --- | --- | --- | --- | --- |
| github.com/thomiceli/opengist | deletion of the expired gists | internal/actions/actions.go::deleteExpiredGists | internal/actions/actions.go:54 | @every 12h | internal/actions/cron.go:24 |
| github.com/thomiceli/opengist | regeneration of the managed authorized_keys block | internal/actions/actions.go::syncSSHKeys | internal/actions/actions.go:55 | @every 72h | internal/actions/cron.go:24 |

### event

| what | at | runs_in |
| --- | --- | --- |
| Go CI, on a push to master or dev-*, by hand, or on a pull request that touches more than yml, yaml and md files | .github/workflows/go.yml:2 | Github Actions |
| Release, when a release is published | .github/workflows/release.yml:4 | Github Actions |
| Build / Deploy docs, on a tag v* or by hand | .github/workflows/docs.yml:4 | Github Actions |
| Build / Deploy Helm Chart, by hand or called by the release | .github/workflows/helm.yml:4 | Github Actions |
| gist deleted: its repository and index entry are removed and the fork counter of the parent decremented (GORM BeforeDelete) | internal/db/gist.go:110 | github.com/thomiceli/opengist |
| user deleted: counters, keys, passkeys, tokens, gists and folder removed (GORM BeforeDelete) | internal/db/user.go:42 | github.com/thomiceli/opengist |
| gist saved: the URL is normalized (GORM BeforeSave) | internal/db/gist.go:105 | github.com/thomiceli/opengist |
| user saved: the username is normalized (GORM BeforeSave) | internal/db/user.go:37 | github.com/thomiceli/opengist |
| SSH key created: its fingerprint is computed (GORM BeforeCreate) | internal/db/sshkey.go:22 | github.com/thomiceli/opengist |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| github.com/thomiceli/opengist | internal/web/server/middlewares.go::dataInit | internal/web/server/middlewares.go:43 | on every request: settings, OAuth flags and base URL |
| github.com/thomiceli/opengist | internal/web/server/middlewares.go::locale | internal/web/server/middlewares.go:44 | on every request: language from ?lang, the lang cookie or Accept-Language |
| github.com/thomiceli/opengist | internal/web/server/form.go::methodFromForm | internal/web/server/middlewares.go:50 | before routing: the field _method of a POST form is the method |
| github.com/thomiceli/opengist | internal/web/server/middlewares.go::sessionInit | internal/web/server/middlewares.go:69 | on every request: user of the session |
| github.com/thomiceli/opengist | internal/web/server/form.go::gistFormSize | internal/web/server/middlewares.go:70 | on every request: 413 for a gist form over 10 MiB |
| github.com/thomiceli/opengist | internal/web/server/middlewares.go:71 | internal/web/server/middlewares.go:71 | CSRF check, skipped for /api/, .js embeds and the two git pack requests |
| github.com/thomiceli/opengist | internal/web/server/middlewares.go::csrfInit | internal/web/server/middlewares.go:94 | on every request: CSRF field for the templates |

### test

| module | at | runner | note |
| --- | --- | --- | --- |
| github.com/thomiceli/opengist | internal/auth/password/argon2id_test.go:9 | go test |  |
| github.com/thomiceli/opengist | internal/auth/password/password_test.go:8 | go test |  |
| github.com/thomiceli/opengist | internal/auth/totp/aes_test.go:9 | go test |  |
| github.com/thomiceli/opengist | internal/auth/totp/totp_test.go:13 | go test |  |
| github.com/thomiceli/opengist | internal/cli/admin_test.go:42 | go test |  |
| github.com/thomiceli/opengist | internal/config/config_test.go:5 | go test |  |
| github.com/thomiceli/opengist | internal/db/access_token_test.go:10 | go test |  |
| github.com/thomiceli/opengist | internal/db/db_internal_test.go:9 | go test |  |
| github.com/thomiceli/opengist | internal/git/commands_test.go:15 | go test |  |
| github.com/thomiceli/opengist | internal/hooks/pre_receive_test.go:12 | go test |  |
| github.com/thomiceli/opengist | internal/index/bleve_test.go:41 | go test |  |
| github.com/thomiceli/opengist | internal/index/meilisearch_test.go:78 | go test |  |
| github.com/thomiceli/opengist | internal/render/apex_test.go:8 | go test |  |
| github.com/thomiceli/opengist | internal/render/markdown_test.go:13 | go test |  |
| github.com/thomiceli/opengist | internal/validator/validator_test.go:9 | go test |  |
| github.com/thomiceli/opengist | internal/web/context/store_test.go:12 | go test |  |
| github.com/thomiceli/opengist | internal/web/handlers/admin/admin_test.go:18 | go test |  |
| github.com/thomiceli/opengist | internal/web/handlers/api/openapi_test.go:10 | go test |  |
| github.com/thomiceli/opengist | internal/web/handlers/api/v1/common_test.go:79 | go test |  |
| github.com/thomiceli/opengist | internal/web/handlers/api/v1/gist_commits_test.go:32 | go test |  |
| github.com/thomiceli/opengist | internal/web/handlers/api/v1/gist_edit_test.go:39 | go test |  |
| github.com/thomiceli/opengist | internal/web/handlers/api/v1/gist_forks_test.go:40 | go test |  |
| github.com/thomiceli/opengist | internal/web/handlers/api/v1/gist_like_test.go:58 | go test |  |
| github.com/thomiceli/opengist | internal/web/handlers/api/v1/gist_list_test.go:68 | go test |  |
| github.com/thomiceli/opengist | internal/web/handlers/api/v1/gist_test.go:75 | go test |  |
| github.com/thomiceli/opengist | internal/web/handlers/api/v1/middleware_test.go:22 | go test |  |
| github.com/thomiceli/opengist | internal/web/handlers/api/v1/user_test.go:43 | go test |  |
| github.com/thomiceli/opengist | internal/web/handlers/auth/oauth_test.go:38 | go test |  |
| github.com/thomiceli/opengist | internal/web/handlers/auth/password_test.go:13 | go test |  |
| github.com/thomiceli/opengist | internal/web/handlers/gist/create_test.go:42 | go test |  |
| github.com/thomiceli/opengist | internal/web/handlers/gist/delete_test.go:12 | go test |  |
| github.com/thomiceli/opengist | internal/web/handlers/gist/download_test.go:13 | go test |  |
| github.com/thomiceli/opengist | internal/web/handlers/gist/edit_test.go:12 | go test |  |
| github.com/thomiceli/opengist | internal/web/handlers/gist/fork_test.go:11 | go test |  |
| github.com/thomiceli/opengist | internal/web/handlers/gist/gist_test.go:16 | go test |  |
| github.com/thomiceli/opengist | internal/web/handlers/gist/like_test.go:11 | go test |  |
| github.com/thomiceli/opengist | internal/web/handlers/gist/revision_test.go:12 | go test |  |
| github.com/thomiceli/opengist | internal/web/handlers/gist/revisions_test.go:13 | go test |  |
| github.com/thomiceli/opengist | internal/web/handlers/gist/upload_test.go:33 | go test |  |
| github.com/thomiceli/opengist | internal/web/handlers/git/dumb_private_test.go:62 | go test |  |
| github.com/thomiceli/opengist | internal/web/handlers/git/http_test.go:38 | go test |  |
| github.com/thomiceli/opengist | internal/web/handlers/health/healthcheck_test.go:12 | go test |  |
| github.com/thomiceli/opengist | internal/web/handlers/metrics/metrics_test.go:16 | go test |  |
| github.com/thomiceli/opengist | internal/web/handlers/settings/access_token_test.go:13 | go test |  |
| github.com/thomiceli/opengist | internal/web/server/dataunavailable_test.go:15 | go test |  |
|  | helm/opengist/templates/tests/test-connection.yaml:8 | helm test | a pod of the chart that asks the HTTP service; the chart is not a module here |

## 10. Routes and their callers

| module | method | path | from | caller | handler | address | sent_at | note | also |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/thomiceli/opengist | POST | /preview | opengist | public/ts/editor.ts:166 | internal/web/handlers/gist/gist.go::Preview |  |  |  |  |
| github.com/thomiceli/opengist | POST | /upload | opengist | public/ts/editor.ts:412 | internal/web/handlers/gist/upload.go::Upload |  |  |  |  |
| github.com/thomiceli/opengist | DELETE | /upload/:uuid | opengist | public/ts/editor.ts:468 | internal/web/handlers/gist/upload.go::DeleteUpload |  |  |  |  |
| github.com/thomiceli/opengist | PUT | /:user/:gistname/checkbox | opengist | public/ts/gist-checkbox.ts:40 | internal/web/handlers/gist/edit.go::Checkbox | the address of the page + /checkbox |  |  |  |
| github.com/thomiceli/opengist | POST | /webauthn/bind | opengist | public/ts/webauthn.ts:35 | internal/web/handlers/auth/webauthn.go::BeginWebAuthnBinding |  |  |  |  |
| github.com/thomiceli/opengist | POST | /webauthn/bind/finish | opengist | public/ts/webauthn.ts:60 | internal/web/handlers/auth/webauthn.go::FinishWebAuthnBinding |  |  |  |  |
| github.com/thomiceli/opengist | POST | /webauthn/login | opengist | public/ts/webauthn.ts:102 | internal/web/handlers/auth/webauthn.go::BeginWebAuthnLogin | /webauthn/${loginMethod}, login outside /mfa |  |  |  |
| github.com/thomiceli/opengist | POST | /webauthn/assertion | opengist | public/ts/webauthn.ts:102 | internal/web/handlers/auth/webauthn.go::BeginWebAuthnAssertion | /webauthn/${loginMethod}, assertion on /mfa |  |  |  |
| github.com/thomiceli/opengist | POST | /webauthn/login/finish | opengist | public/ts/webauthn.ts:129 | internal/web/handlers/auth/webauthn.go::FinishWebAuthnLogin | /webauthn/${loginMethod}/finish |  |  |  |
| github.com/thomiceli/opengist | POST | /webauthn/assertion/finish | opengist | public/ts/webauthn.ts:129 | internal/web/handlers/auth/webauthn.go::FinishWebAuthnAssertion | /webauthn/${loginMethod}/finish |  |  |  |
| github.com/thomiceli/opengist | POST | /api/ipc/hook/pre-receive | github.com/thomiceli/opengist | internal/ipc/hooks.go:30 | internal/web/handlers/ipc/hook.go::PreReceive |  | internal/ipc/ipc.go:79 |  |  |
| github.com/thomiceli/opengist | POST | /api/ipc/hook/post-receive | github.com/thomiceli/opengist | internal/ipc/hooks.go:55 | internal/web/handlers/ipc/hook.go::PostReceive |  | internal/ipc/ipc.go:79 |  |  |
| github.com/thomiceli/opengist | POST | /api/ipc/ssh/keys | github.com/thomiceli/opengist | internal/ipc/keys.go:21 | internal/web/handlers/ipc/ssh.go::SSHKeys |  | internal/ipc/ipc.go:79 |  |  |
| github.com/thomiceli/opengist | POST | /api/ipc/ssh/command | github.com/thomiceli/opengist | internal/ipc/shell.go:27 | internal/web/handlers/ipc/ssh.go::SSHCommand |  | internal/ipc/ipc.go:79 |  |  |
| github.com/thomiceli/opengist | GET | /healthcheck | container health check | Dockerfile:70 | internal/web/handlers/health/healthcheck.go::Healthcheck |  |  |  |  |
| github.com/thomiceli/opengist | GET | /healthcheck | Kubernetes liveness probe | helm/opengist/templates/deployment.yaml:97 | internal/web/handlers/health/healthcheck.go::Healthcheck |  |  |  |  |
| github.com/thomiceli/opengist | GET | /healthcheck | Kubernetes readiness probe | helm/opengist/templates/deployment.yaml:104 | internal/web/handlers/health/healthcheck.go::Healthcheck |  |  |  |  |
| github.com/thomiceli/opengist | GET | /metrics | Prometheus service monitor | helm/opengist/templates/servicemonitor.yaml:25 | internal/web/handlers/metrics/server.go:26 |  |  |  |  |
| github.com/thomiceli/opengist | GET | /oauth/:provider/callback | GitHub, by the redirect URL | internal/auth/oauth/github.go:26 | internal/web/handlers/auth/oauth.go::OauthCallback |  |  |  |  |
| github.com/thomiceli/opengist | GET | /oauth/:provider/callback | GitLab, by the redirect URL | internal/auth/oauth/gitlab.go:29 | internal/web/handlers/auth/oauth.go::OauthCallback |  |  |  |  |
| github.com/thomiceli/opengist | GET | /oauth/:provider/callback | Gitea, by the redirect URL | internal/auth/oauth/gitea.go:26 | internal/web/handlers/auth/oauth.go::OauthCallback |  |  |  |  |
| github.com/thomiceli/opengist | GET | /oauth/:provider/callback | OpenID Connect provider, by the redirect URL | internal/auth/oauth/openid.go:31 | internal/web/handlers/auth/oauth.go::OauthCallback |  |  |  |  |
| github.com/thomiceli/opengist | GET | /-/search |  | templates/layouts/base.html:94 | internal/web/handlers/gist/all.go::Search |  |  |  |  |
| github.com/thomiceli/opengist | GET | / |  | templates/layouts/base.html:117 | internal/web/handlers/gist/create.go::Create |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user |  | templates/layouts/base.html:135 | internal/web/handlers/gist/all.go::AllGists |  |  |  |  |
| github.com/thomiceli/opengist | GET | /-/settings |  | templates/layouts/base.html:136 | internal/web/handlers/settings/settings.go::UserAccount |  |  |  |  |
| github.com/thomiceli/opengist | GET | /-/logout |  | templates/layouts/base.html:138 | internal/web/handlers/auth/password.go::Logout |  |  |  |  |
| github.com/thomiceli/opengist | GET | /-/login |  | templates/layouts/base.html:143 | internal/web/handlers/auth/password.go::Login |  |  |  |  |
| github.com/thomiceli/opengist | GET | /-/register |  | templates/layouts/base.html:145 | internal/web/handlers/auth/password.go::Register |  |  |  |  |
| github.com/thomiceli/opengist | POST | / |  | templates/pages/create.html:5 | internal/web/handlers/gist/create.go::ProcessCreate |  |  |  |  |
| github.com/thomiceli/opengist | POST | /:user/:gistname/edit |  | templates/pages/edit.html:5 | internal/web/handlers/gist/create.go::ProcessCreate |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user/:gistname |  | templates/pages/edit.html:41 | internal/web/handlers/gist/gist.go::GistIndex |  |  |  |  |
| github.com/thomiceli/opengist | GET | / |  | templates/pages/error.html:15 | internal/web/handlers/gist/create.go::Create |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user/:gistname/raw/:revision/:file |  | templates/pages/gist.html:33 | internal/web/handlers/gist/download.go::RawFile |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user/:gistname/download/:revision/:file |  | templates/pages/gist.html:46 | internal/web/handlers/gist/download.go::DownloadFile |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user/:gistname/raw/:revision/:file |  | templates/pages/gist.html:53 | internal/web/handlers/gist/download.go::RawFile |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user/:gistname/raw/:revision/:file |  | templates/pages/gist.html:56 | internal/web/handlers/gist/download.go::RawFile |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user/:gistname/raw/:revision/:file |  | templates/pages/gist.html:96 | internal/web/handlers/gist/download.go::RawFile |  |  | image source |  |
| github.com/thomiceli/opengist | GET | /:user/:gistname/raw/:revision/:file |  | templates/pages/gist.html:98 | internal/web/handlers/gist/download.go::RawFile |  |  | audio source |  |
| github.com/thomiceli/opengist | GET | /:user/:gistname/raw/:revision/:file |  | templates/pages/gist.html:100 | internal/web/handlers/gist/download.go::RawFile |  |  | video source |  |
| github.com/thomiceli/opengist | GET | /:user/:gistname/raw/:revision/:file |  | templates/pages/gist.html:102 | internal/web/handlers/gist/download.go::RawFile |  |  | PDF, embedded by public/ts/pdf.ts |  |
| github.com/thomiceli/opengist | POST | /:user/:gistname/metadata |  | templates/pages/gist_settings.html:13 | internal/web/handlers/gist/settings.go::EditMetadata |  |  |  |  |
| github.com/thomiceli/opengist | POST | /:user/:gistname/visibility |  | templates/pages/gist_settings.html:48 | internal/web/handlers/gist/edit.go::EditVisibility |  |  |  |  |
| github.com/thomiceli/opengist | POST | /:user/:gistname/archive |  | templates/pages/gist_settings.html:70 | internal/web/handlers/gist/edit.go::ToggleArchive |  |  |  |  |
| github.com/thomiceli/opengist | POST | /:user/:gistname/delete |  | templates/pages/gist_settings.html:90 | internal/web/handlers/gist/delete.go::DeleteGist |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user/:gistname |  | templates/pages/gist_settings.html:6 | internal/web/handlers/gist/gist.go::GistIndex |  |  |  |  |
| github.com/thomiceli/opengist | POST | /:user/:gistname/like |  | templates/partials/gist_header.html:25 | internal/web/handlers/gist/like.go::Like |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user/:gistname/likes |  | templates/partials/gist_header.html:36 | internal/web/handlers/gist/like.go::Likes |  |  |  |  |
| github.com/thomiceli/opengist | POST | /:user/:gistname/fork |  | templates/partials/gist_header.html:40 | internal/web/handlers/gist/fork.go::Fork |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user/:gistname/forks |  | templates/partials/gist_header.html:46 | internal/web/handlers/gist/fork.go::Forks |  |  |  |  |
| github.com/thomiceli/opengist | GET | /-/login |  | templates/partials/gist_header.html:51 | internal/web/handlers/auth/password.go::Login |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user/:gistname/archive/:revision |  | templates/partials/gist_header.html:115 | internal/web/handlers/gist/download.go::DownloadZip |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user/:gistname/edit |  | templates/partials/gist_header.html:132 | internal/web/handlers/gist/edit.go::Edit |  |  |  |  |
| github.com/thomiceli/opengist | POST | /:user/:gistname/archive |  | templates/partials/gist_header.html:137 | internal/web/handlers/gist/edit.go::ToggleArchive |  |  |  |  |
| github.com/thomiceli/opengist | POST | /:user/:gistname/delete |  | templates/partials/gist_header.html:145 | internal/web/handlers/gist/delete.go::DeleteGist |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user |  | templates/partials/gist_header.html:5 | internal/web/handlers/gist/all.go::AllGists |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user |  | templates/partials/gist_header.html:14 | internal/web/handlers/gist/all.go::AllGists |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user/:gistname |  | templates/partials/gist_header.html:16 | internal/web/handlers/gist/gist.go::GistIndex |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user/:gistname |  | templates/partials/gist_header.html:162 | internal/web/handlers/gist/gist.go::GistIndex |  |  | the forked gist |  |
| github.com/thomiceli/opengist | GET | /-/topics/:topic |  | templates/partials/gist_header.html:173 | internal/web/handlers/gist/all.go::AllGists |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user |  | templates/partials/gist.html:4 | internal/web/handlers/gist/all.go::AllGists |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user |  | templates/partials/gist.html:15 | internal/web/handlers/gist/all.go::AllGists |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user/:gistname |  | templates/partials/gist.html:17 | internal/web/handlers/gist/gist.go::GistIndex |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user/:gistname |  | templates/partials/gist.html:27 | internal/web/handlers/gist/gist.go::GistIndex |  |  | the forked gist |  |
| github.com/thomiceli/opengist | GET | /-/topics/:topic |  | templates/partials/gist.html:31 | internal/web/handlers/gist/all.go::AllGists |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user/:gistname |  | templates/partials/gist.html:54 | internal/web/handlers/gist/gist.go::GistIndex |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user/:gistname/raw/:revision/:file |  | templates/partials/gist.html:59 | internal/web/handlers/gist/download.go::RawFile |  |  | image source |  |
| github.com/thomiceli/opengist | GET | /:user/:gistname/raw/:revision/:file |  | templates/partials/gist.html:61 | internal/web/handlers/gist/download.go::RawFile |  |  | audio source |  |
| github.com/thomiceli/opengist | GET | /:user/:gistname/raw/:revision/:file |  | templates/partials/gist.html:63 | internal/web/handlers/gist/download.go::RawFile |  |  | video source |  |
| github.com/thomiceli/opengist | GET | /:user/:gistname/raw/:revision/:file |  | templates/partials/gist.html:65 | internal/web/handlers/gist/download.go::RawFile |  |  | PDF, embedded by public/ts/pdf.ts |  |
| github.com/thomiceli/opengist | GET | /:user/:gistname | another site | templates/partials/gist_embed.html:6 | internal/web/handlers/gist/gist.go::GistIndex |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user/:gistname/raw/:revision/:file | another site | templates/partials/gist_embed.html:12 | internal/web/handlers/gist/download.go::RawFile |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user/:gistname/raw/:revision/:file | another site | templates/partials/gist_embed.html:17 | internal/web/handlers/gist/download.go::RawFile |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user/:gistname/raw/:revision/:file | another site | templates/partials/gist_embed.html:61 | internal/web/handlers/gist/download.go::RawFile |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user/:gistname/raw/:revision/:file | another site | templates/partials/gist_embed.html:66 | internal/web/handlers/gist/download.go::RawFile |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user/:gistname/raw/:revision/:file | another site | templates/partials/gist_embed.html:72 | internal/web/handlers/gist/download.go::RawFile |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user/:gistname/raw/:revision/:file | another site | templates/partials/gist_embed.html:76 | internal/web/handlers/gist/download.go::RawFile |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user/:gistname | another site, by the embed script | internal/web/server/middlewares.go:522 | internal/web/handlers/gist/gist.go::GistJs | {base}/{user}/{gist}.js |  |  |  |
| github.com/thomiceli/opengist | GET | /:user |  | templates/pages/all.html:31 | internal/web/handlers/gist/all.go::AllGists |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user/-/liked |  | templates/pages/all.html:32 | internal/web/handlers/gist/all.go::AllGists |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user/-/forked |  | templates/pages/all.html:33 | internal/web/handlers/gist/all.go::AllGists |  |  |  |  |
| github.com/thomiceli/opengist | GET | /-/all |  | templates/pages/all.html:38 | internal/web/handlers/gist/all.go::AllGists |  |  |  |  |
| github.com/thomiceli/opengist | GET | /-/liked |  | templates/pages/all.html:39 | internal/web/handlers/gist/all.go::AllGists |  |  |  |  |
| github.com/thomiceli/opengist | GET | /-/forked |  | templates/pages/all.html:40 | internal/web/handlers/gist/all.go::AllGists |  |  |  |  |
| github.com/thomiceli/opengist | GET | /-/all |  | templates/pages/all.html:48 | internal/web/handlers/gist/all.go::AllGists |  |  |  | /:user and /-/topics/:topic, by the mode of the page |
| github.com/thomiceli/opengist | GET | /-/search |  | templates/pages/search.html:32 | internal/web/handlers/gist/all.go::Search |  |  |  |  |
| github.com/thomiceli/opengist | GET | /-/topics/:topic |  | templates/pages/topics.html:20 | internal/web/handlers/gist/all.go::AllGists |  |  |  |  |
| github.com/thomiceli/opengist | GET | /-/users |  | templates/pages/explore_users.html:9 | internal/web/handlers/gist/users.go::Users |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user |  | templates/pages/explore_users.html:55 | internal/web/handlers/gist/all.go::AllGists |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user/:gistname |  | templates/pages/forks.html:10 | internal/web/handlers/gist/gist.go::GistIndex |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user |  | templates/pages/likes.html:10 | internal/web/handlers/gist/all.go::AllGists |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user |  | templates/pages/revisions.html:17 | internal/web/handlers/gist/all.go::AllGists |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user/:gistname/rev/:revision |  | templates/pages/revisions.html:20 | internal/web/handlers/gist/gist.go::GistIndex |  |  |  |  |
| github.com/thomiceli/opengist | POST | /-/login |  | templates/pages/auth_form.html:22 | internal/web/handlers/auth/password.go::ProcessLogin |  |  | form without an action, on the login page |  |
| github.com/thomiceli/opengist | POST | /-/register |  | templates/pages/auth_form.html:22 | internal/web/handlers/auth/password.go::ProcessRegister |  |  | form without an action, on the registration page |  |
| github.com/thomiceli/opengist | GET | /oauth/:provider |  | templates/pages/auth_form.html:62 | internal/web/handlers/auth/oauth.go::Oauth |  |  |  |  |
| github.com/thomiceli/opengist | GET | /oauth/:provider |  | templates/pages/auth_form.html:65 | internal/web/handlers/auth/oauth.go::Oauth |  |  |  |  |
| github.com/thomiceli/opengist | GET | /oauth/:provider |  | templates/pages/auth_form.html:68 | internal/web/handlers/auth/oauth.go::Oauth |  |  |  |  |
| github.com/thomiceli/opengist | GET | /oauth/:provider |  | templates/pages/auth_form.html:71 | internal/web/handlers/auth/oauth.go::Oauth |  |  |  |  |
| github.com/thomiceli/opengist | GET | /-/register |  | templates/pages/auth_form.html:82 | internal/web/handlers/auth/password.go::Register |  |  |  |  |
| github.com/thomiceli/opengist | GET | /-/login |  | templates/pages/auth_form.html:85 | internal/web/handlers/auth/password.go::Login |  |  |  |  |
| github.com/thomiceli/opengist | POST | /oauth/register |  | templates/pages/oauth_register.html:14 | internal/web/handlers/auth/oauth.go::ProcessOauthRegister |  |  | form without an action |  |
| github.com/thomiceli/opengist | GET | /-/login |  | templates/pages/oauth_register.html:40 | internal/web/handlers/auth/password.go::Login |  |  |  |  |
| github.com/thomiceli/opengist | GET | /-/login |  | templates/pages/oauth_register.html:45 | internal/web/handlers/auth/password.go::Login |  |  |  |  |
| github.com/thomiceli/opengist | POST | /mfa/totp/assertion |  | templates/pages/mfa.html:30 | internal/web/handlers/auth/totp.go::AssertTotp |  |  |  |  |
| github.com/thomiceli/opengist | POST | /-/settings/avatar |  | templates/pages/settings_account.html:23 | internal/web/handlers/settings/avatar.go::AvatarProcess |  |  |  |  |
| github.com/thomiceli/opengist | DELETE | /-/settings/avatar |  | templates/pages/settings_account.html:29 | internal/web/handlers/settings/avatar.go::AvatarDelete |  |  | POST with _method DELETE |  |
| github.com/thomiceli/opengist | PUT | /-/settings/username |  | templates/pages/settings_account.html:44 | internal/web/handlers/settings/account.go::UsernameProcess |  |  | POST with _method PUT |  |
| github.com/thomiceli/opengist | POST | /-/settings/email |  | templates/pages/settings_account.html:63 | internal/web/handlers/settings/account.go::EmailProcess |  |  |  |  |
| github.com/thomiceli/opengist | DELETE | /-/settings/account |  | templates/pages/settings_account.html:82 | internal/web/handlers/settings/account.go::AccountDeleteProcess |  |  | POST with _method DELETE |  |
| github.com/thomiceli/opengist | PUT | /-/settings/password |  | templates/pages/settings_authentication.html:15 | internal/web/handlers/settings/auth.go::PasswordProcess |  |  | POST with _method PUT |  |
| github.com/thomiceli/opengist | DELETE | /-/settings/totp |  | templates/pages/settings_authentication.html:41 | internal/web/handlers/auth/totp.go::DisableTotp |  |  | POST with _method DELETE |  |
| github.com/thomiceli/opengist | POST | /-/settings/totp/regenerate |  | templates/pages/settings_authentication.html:46 | internal/web/handlers/auth/totp.go::RegenerateTotpRecoveryCodes |  |  |  |  |
| github.com/thomiceli/opengist | GET | /-/settings/totp/generate |  | templates/pages/settings_authentication.html:51 | internal/web/handlers/auth/totp.go::BeginTotp |  |  |  |  |
| github.com/thomiceli/opengist | DELETE | /-/settings/passkeys/:id |  | templates/pages/settings_authentication.html:89 | internal/web/handlers/settings/auth.go::PasskeyDelete |  |  | POST with _method DELETE |  |
| github.com/thomiceli/opengist | GET | /oauth/:provider/unlink |  | templates/pages/settings_authentication.html:113 | internal/web/handlers/auth/oauth.go::OauthUnlink |  |  |  |  |
| github.com/thomiceli/opengist | GET | /oauth/:provider |  | templates/pages/settings_authentication.html:116 | internal/web/handlers/auth/oauth.go::Oauth |  |  |  |  |
| github.com/thomiceli/opengist | GET | /oauth/:provider/unlink |  | templates/pages/settings_authentication.html:125 | internal/web/handlers/auth/oauth.go::OauthUnlink |  |  |  |  |
| github.com/thomiceli/opengist | GET | /oauth/:provider |  | templates/pages/settings_authentication.html:128 | internal/web/handlers/auth/oauth.go::Oauth |  |  |  |  |
| github.com/thomiceli/opengist | GET | /oauth/:provider/unlink |  | templates/pages/settings_authentication.html:137 | internal/web/handlers/auth/oauth.go::OauthUnlink |  |  |  |  |
| github.com/thomiceli/opengist | GET | /oauth/:provider |  | templates/pages/settings_authentication.html:140 | internal/web/handlers/auth/oauth.go::Oauth |  |  |  |  |
| github.com/thomiceli/opengist | GET | /oauth/:provider/unlink |  | templates/pages/settings_authentication.html:149 | internal/web/handlers/auth/oauth.go::OauthUnlink |  |  |  |  |
| github.com/thomiceli/opengist | GET | /oauth/:provider |  | templates/pages/settings_authentication.html:152 | internal/web/handlers/auth/oauth.go::Oauth |  |  |  |  |
| github.com/thomiceli/opengist | GET | /-/settings/authentication |  | templates/pages/totp.html:18 | internal/web/handlers/settings/settings.go::UserAuthentication |  |  |  |  |
| github.com/thomiceli/opengist | POST | /-/settings/totp/generate |  | templates/pages/totp.html:32 | internal/web/handlers/auth/totp.go::FinishTotp |  |  |  |  |
| github.com/thomiceli/opengist | POST | /-/settings/ssh-keys |  | templates/pages/settings_ssh.html:15 | internal/web/handlers/settings/sshkey.go::SshKeysProcess |  |  |  |  |
| github.com/thomiceli/opengist | DELETE | /-/settings/ssh-keys/:id |  | templates/pages/settings_ssh.html:48 | internal/web/handlers/settings/sshkey.go::SshKeysDelete |  |  | POST with _method DELETE |  |
| github.com/thomiceli/opengist | POST | /-/settings/style |  | templates/pages/settings_style.html:12 | internal/web/handlers/settings/settings.go::ProcessUserStyle |  |  |  |  |
| github.com/thomiceli/opengist | GET | /-/admin-panel/configuration |  | templates/pages/settings_tokens.html:14 | internal/web/handlers/admin/admin.go::AdminConfig |  |  |  |  |
| github.com/thomiceli/opengist | POST | /-/settings/access-tokens |  | templates/pages/settings_tokens.html:27 | internal/web/handlers/settings/access_token.go::AccessTokensProcess |  |  |  |  |
| github.com/thomiceli/opengist | DELETE | /-/settings/access-tokens/:id |  | templates/pages/settings_tokens.html:85 | internal/web/handlers/settings/access_token.go::AccessTokensDelete |  |  | POST with _method DELETE |  |
| github.com/thomiceli/opengist | GET | /-/admin-panel/actions |  | templates/pages/admin_actions.html:12 | internal/web/handlers/admin/actions.go::AdminActions |  |  | htmx, every 3 seconds |  |
| github.com/thomiceli/opengist | POST | /-/admin-panel/sync-fs |  | templates/pages/admin_actions.html:36 | internal/web/handlers/admin/actions.go::AdminSyncReposFromFS | /-/admin-panel/{Path}, the paths of adminActions |  |  |  |
| github.com/thomiceli/opengist | POST | /-/admin-panel/sync-db |  | templates/pages/admin_actions.html:36 | internal/web/handlers/admin/actions.go::AdminSyncReposFromDB | /-/admin-panel/{Path}, the paths of adminActions |  |  |  |
| github.com/thomiceli/opengist | POST | /-/admin-panel/gc-repos |  | templates/pages/admin_actions.html:36 | internal/web/handlers/admin/actions.go::AdminGcRepos | /-/admin-panel/{Path}, the paths of adminActions |  |  |  |
| github.com/thomiceli/opengist | POST | /-/admin-panel/sync-previews |  | templates/pages/admin_actions.html:36 | internal/web/handlers/admin/actions.go::AdminSyncGistPreviews | /-/admin-panel/{Path}, the paths of adminActions |  |  |  |
| github.com/thomiceli/opengist | POST | /-/admin-panel/reset-hooks |  | templates/pages/admin_actions.html:36 | internal/web/handlers/admin/actions.go::AdminResetHooks | /-/admin-panel/{Path}, the paths of adminActions |  |  |  |
| github.com/thomiceli/opengist | POST | /-/admin-panel/index-gists |  | templates/pages/admin_actions.html:36 | internal/web/handlers/admin/actions.go::AdminIndexGists | /-/admin-panel/{Path}, the paths of adminActions |  |  |  |
| github.com/thomiceli/opengist | POST | /-/admin-panel/sync-languages |  | templates/pages/admin_actions.html:36 | internal/web/handlers/admin/actions.go::AdminSyncGistLanguages | /-/admin-panel/{Path}, the paths of adminActions |  |  |  |
| github.com/thomiceli/opengist | POST | /-/admin-panel/delete-expired-gists |  | templates/pages/admin_actions.html:36 | internal/web/handlers/admin/actions.go::AdminDeleteExpiredGists | /-/admin-panel/{Path}, the paths of adminActions |  |  |  |
| github.com/thomiceli/opengist | POST | /-/admin-panel/sync-ssh-keys |  | templates/pages/admin_actions.html:36 | internal/web/handlers/admin/actions.go::AdminSyncSSHKeys | /-/admin-panel/{Path}, the paths of adminActions |  |  |  |
| github.com/thomiceli/opengist | GET | /:user |  | templates/pages/admin_users.html:23 | internal/web/handlers/gist/all.go::AllGists |  |  |  |  |
| github.com/thomiceli/opengist | POST | /-/admin-panel/users/:user/delete |  | templates/pages/admin_users.html:26 | internal/web/handlers/admin/admin.go::AdminUserDelete |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user/:gistname |  | templates/pages/admin_gists.html:27 | internal/web/handlers/gist/gist.go::GistIndex |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user |  | templates/pages/admin_gists.html:28 | internal/web/handlers/gist/all.go::AllGists |  |  |  |  |
| github.com/thomiceli/opengist | POST | /-/admin-panel/gists/:gist/delete |  | templates/pages/admin_gists.html:34 | internal/web/handlers/admin/admin.go::AdminGistDelete |  |  |  |  |
| github.com/thomiceli/opengist | POST | /-/admin-panel/invitations |  | templates/pages/admin_invitations.html:13 | internal/web/handlers/admin/admin.go::AdminInvitationsCreate |  |  | form without an action |  |
| github.com/thomiceli/opengist | POST | /-/admin-panel/invitations/:id/delete |  | templates/pages/admin_invitations.html:62 | internal/web/handlers/admin/admin.go::AdminInvitationsDelete |  |  |  |  |
| github.com/thomiceli/opengist | PUT | /-/admin-panel/set-config |  | templates/pages/admin_config.html:121 | internal/web/handlers/admin/admin.go::AdminSetConfig |  |  | htmx |  |
| github.com/thomiceli/opengist | GET | / |  | templates/partials/sidebar.html:5 | internal/web/handlers/gist/create.go::Create |  |  |  |  |
| github.com/thomiceli/opengist | GET | /-/all |  | templates/partials/sidebar.html:18 | internal/web/handlers/gist/all.go::AllGists |  |  |  | /:user of a signed-in user |
| github.com/thomiceli/opengist | GET | /-/settings |  | templates/partials/sidebar.html:29 | internal/web/handlers/settings/settings.go::UserAccount |  |  |  |  |
| github.com/thomiceli/opengist | GET | /-/settings/authentication |  | templates/partials/sidebar.html:36 | internal/web/handlers/settings/settings.go::UserAuthentication |  |  |  |  |
| github.com/thomiceli/opengist | GET | /-/settings/ssh |  | templates/partials/sidebar.html:43 | internal/web/handlers/settings/settings.go::UserSSHKeys |  |  |  |  |
| github.com/thomiceli/opengist | GET | /-/settings/access-tokens |  | templates/partials/sidebar.html:50 | internal/web/handlers/settings/access_token.go::AccessTokens |  |  |  |  |
| github.com/thomiceli/opengist | GET | /-/settings/style |  | templates/partials/sidebar.html:57 | internal/web/handlers/settings/settings.go::UserStyle |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user/:gistname |  | templates/partials/sidebar.html:72 | internal/web/handlers/gist/gist.go::GistIndex |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user/:gistname/revisions |  | templates/partials/sidebar.html:79 | internal/web/handlers/gist/revisions.go::Revisions |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user/:gistname/likes |  | templates/partials/sidebar.html:87 | internal/web/handlers/gist/like.go::Likes |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user/:gistname/forks |  | templates/partials/sidebar.html:95 | internal/web/handlers/gist/fork.go::Forks |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user/:gistname/edit |  | templates/partials/sidebar.html:106 | internal/web/handlers/gist/edit.go::Edit |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user/:gistname/settings |  | templates/partials/sidebar.html:114 | internal/web/handlers/gist/settings.go::GistSettings |  |  |  |  |
| github.com/thomiceli/opengist | GET | /-/admin-panel |  | templates/partials/sidebar.html:130 | internal/web/handlers/admin/admin.go::AdminIndex |  |  |  |  |
| github.com/thomiceli/opengist | GET | /-/admin-panel/actions |  | templates/partials/sidebar.html:137 | internal/web/handlers/admin/actions.go::AdminActions |  |  |  |  |
| github.com/thomiceli/opengist | GET | /-/admin-panel/users |  | templates/partials/sidebar.html:144 | internal/web/handlers/admin/admin.go::AdminUsers |  |  |  |  |
| github.com/thomiceli/opengist | GET | /-/admin-panel/gists |  | templates/partials/sidebar.html:151 | internal/web/handlers/admin/admin.go::AdminGists |  |  |  |  |
| github.com/thomiceli/opengist | GET | /-/admin-panel/invitations |  | templates/partials/sidebar.html:158 | internal/web/handlers/admin/admin.go::AdminInvitations |  |  |  |  |
| github.com/thomiceli/opengist | GET | /-/admin-panel/configuration |  | templates/partials/sidebar.html:165 | internal/web/handlers/admin/admin.go::AdminConfig |  |  |  |  |
| github.com/thomiceli/opengist | GET | /:user |  | templates/partials/sidebar.html:180 | internal/web/handlers/gist/all.go::AllGists |  |  |  |  |
| github.com/thomiceli/opengist | GET | /-/all |  | templates/partials/sidebar.html:189 | internal/web/handlers/gist/all.go::AllGists |  |  |  |  |
| github.com/thomiceli/opengist | GET | /-/topics |  | templates/partials/sidebar.html:197 | internal/web/handlers/gist/topics.go::Topics |  |  |  |  |
| github.com/thomiceli/opengist | GET | /-/users |  | templates/partials/sidebar.html:208 | internal/web/handlers/gist/users.go::Users |  |  |  |  |
| github.com/thomiceli/opengist | GET | /-/admin-panel |  | templates/partials/sidebar.html:222 | internal/web/handlers/admin/admin.go::AdminIndex |  |  |  |  |
| github.com/thomiceli/opengist | GET | /assets/* |  | templates/partials/sidebar.html:229 | internal/web/server/router.go:221 |  |  | custom link to a file of the custom folder |  |
| github.com/thomiceli/opengist | GET | /assets/* |  | internal/web/server/renderer.go:107 | internal/web/server/router.go:221 |  |  | template function asset: the scripts and images of the Vite manifest |  |
| github.com/thomiceli/opengist | GET | /assets/* |  | internal/web/server/renderer.go:113 | internal/web/server/router.go:221 |  |  | template function assetCss |  |
| github.com/thomiceli/opengist | GET | /assets/* |  | internal/web/server/renderer.go:120 | internal/web/server/router.go:221 |  |  | template function custom: logo and favicon |  |
| github.com/thomiceli/opengist | GET | /avatar/* |  | internal/web/server/renderer.go:84 |  |  |  | template function avatarUrl: uploaded avatars |  |
| github.com/thomiceli/opengist | GET | /avatar/* |  | internal/db/user_api.go:19 |  |  |  | avatar address the API answers |  |

## 11. Calls to external services

| method | path | to | what | caller |
| --- | --- | --- | --- | --- |
|  |  | sqlite | connection to the database file | internal/db/db.go:239 |
|  |  | postgresql | connection from db-uri | internal/db/db.go:259 |
|  |  | mysql | connection from db-uri | internal/db/db.go:277 |
|  |  | meilisearch | the index opengist, read at start | internal/index/meilisearch.go:53 |
|  |  | meilisearch | the index created when missing | internal/index/meilisearch.go:56 |
|  |  | meilisearch | settings of the index | internal/index/meilisearch.go:65 |
|  |  | meilisearch | the index deleted, on a rebuild | internal/index/meilisearch.go:81 |
|  |  | meilisearch | a gist added | internal/index/meilisearch.go:116 |
|  |  | meilisearch | a gist removed | internal/index/meilisearch.go:121 |
|  |  | meilisearch | search | internal/index/meilisearch.go:215 |
|  |  | github.oauth | redirect to the authorization page (goth) | internal/auth/oauth/github.go:37 |
|  |  | gitlab.oauth | redirect to the authorization page (goth) | internal/auth/oauth/gitlab.go:43 |
|  |  | gitea | redirect to the authorization page (goth) | internal/auth/oauth/gitea.go:40 |
|  |  | OpenID Connect provider | discovery document | internal/auth/oauth/openid.go:28 |
|  |  | OpenID Connect provider | redirect to the authorization page (goth), with PKCE | internal/auth/oauth/openid.go:52 |
|  |  | github.oauth | code exchange and user of the provider (goth); the same call serves gitlab.oauth, gitea and the OpenID Connect provider | internal/auth/oauth/provider.go:57 |
| GET | /{nickname}.keys | github.oauth | public SSH keys of the account | internal/auth/oauth/github.go:68 |
| GET | /{nickname}.keys | gitlab.oauth | public SSH keys of the account | internal/auth/oauth/gitlab.go:74 |
| GET | /api/v4/avatar | gitlab.oauth | avatar of the account | internal/auth/oauth/gitlab.go:90 |
| GET | /{nickname}.keys | gitea | public SSH keys of the account | internal/auth/oauth/gitea.go:71 |
|  |  | LDAP directory | connection | internal/auth/ldap/ldap.go:24 |
|  |  | LDAP directory | bind of the service account | internal/auth/ldap/ldap.go:19 |
|  |  | LDAP directory | search of the user | internal/auth/ldap/ldap.go:51 |
|  |  | LDAP directory | bind of the user, which checks the password | internal/auth/ldap/ldap.go:61 |
|  |  | gravatar | image address the browser loads | internal/web/server/renderer.go:92 |
| GET | /repos/thomiceli/opengist | github | number of stars, from the browser | docs/.vitepress/theme/components/home/Hero.vue:30 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | note |
| --- | --- | --- | --- | --- | --- | --- |
| database/users | GORM table | internal/db/user.go:14, internal/db/db.go:169 | entità | internal/db/user.go::User.Create, internal/db/user.go::User.Update, internal/db/user.go::User.Delete, internal/db/user.go::User.SetAdmin, internal/db/user.go::User.DeleteProviderID, internal/db/migration.go::v2_lowercaseEmails, internal/db/migration.go::v3_normalizedColumns | internal/db/user.go::UserExists, internal/db/user.go::GetAllUsers, internal/db/user.go::GetUsersWithGistCounts, internal/db/user.go::GetUserByUsername, internal/db/user.go::GetUserById, internal/db/user.go::GetUsersFromEmails, internal/db/user.go::GetUserFromSSHKey, internal/db/user.go::GetUserByProvider, internal/db/gist.go::GetGist |  |
| database/gists | GORM table | internal/db/gist.go:70, internal/db/db.go:169 | entità | internal/db/gist.go::Gist.Create, internal/db/gist.go::Gist.CreateForked, internal/db/gist.go::Gist.Update, internal/db/gist.go::Gist.UpdateNoTimestamps, internal/db/gist.go::Gist.Delete, internal/db/gist.go::Gist.SetArchived, internal/db/gist.go::Gist.SetLastActiveNow, internal/db/gist.go::Gist.AppendUserLike, internal/db/gist.go::Gist.RemoveUserLike, internal/db/gist.go::Gist.IncrementForkCount, internal/db/gist.go::Gist.BeforeDelete, internal/db/gist_expiration.go::DeleteExpiredGists, internal/db/user.go::User.BeforeDelete, internal/db/migration.go::v3_normalizedColumns | internal/db/gist.go::GetGist, internal/db/gist.go::GetGistByUUID, internal/db/gist.go::GetGistByID, internal/db/gist.go::GetAllGistsForCurrentUser, internal/db/gist.go::GetAllGistsForCurrentUserFiltered, internal/db/gist.go::GetAllGistsByTopicFiltered, internal/db/gist.go::GetAllGists, internal/db/gist.go::GetAllGistsFromSearch, internal/db/gist.go::GetAllGistsFromUser, internal/db/gist.go::GetAllGistsLikedByUser, internal/db/gist.go::GetAllGistsForkedByUser, internal/db/gist.go::GetAllGistsRows, internal/db/gist.go::GetAllGistsByIds, internal/db/gist.go::Gist.GetForks, internal/db/gist_expiration.go::DeleteExpiredGists | the other Count and GetAll helpers of internal/db/gist.go read it too |
| database/likes | GORM join table | internal/db/gist.go:99, internal/db/db.go:155 | entità | internal/db/gist.go::Gist.AppendUserLike, internal/db/gist.go::Gist.RemoveUserLike | internal/db/gist.go::Gist.GetUsersLikes, internal/db/gist.go::likedStatement, internal/db/gist.go::likedAllStatement, internal/db/user.go::User.HasLiked, internal/db/user.go::User.BeforeDelete |  |
| database/gist_topics | GORM table | internal/db/gist_topic.go:3, internal/db/db.go:169 | entità | internal/db/gist.go::Gist.Create, internal/db/gist.go::Gist.CreateForked, internal/db/gist.go::Gist.Update, internal/db/gist.go::Gist.UpdateNoTimestamps | internal/db/gist_topic.go::GetTopicsWithCount, internal/db/gist.go::Gist.GetTopics, internal/db/gist.go::GetAllGistsByTopicFiltered |  |
| database/gist_languages | GORM table | internal/db/gist_language.go:3, internal/db/db.go:169 | entità | internal/db/gist.go::Gist.UpdateLanguages | internal/db/gist_language.go::GetGistLanguagesForUser, internal/db/gist_language.go::GetGistLanguages, internal/db/gist_language.go::GetGistLanguagesByTopic |  |
| database/gist_init_queues | GORM table, emptied at start | internal/db/gist_init_queue.go:12, internal/db/db.go:169 | entità | internal/db/gist_init_queue.go::AddInitGistToQueue, internal/db/gist_init_queue.go::PopInitGistByToken, internal/db/gist_init_queue.go::PopInitGistForUser, internal/db/db.go::Setup | internal/db/gist_init_queue.go::GetInitGistByToken, internal/db/gist_init_queue.go::PopInitGistByToken, internal/db/gist_init_queue.go::PopInitGistForUser |  |
| database/ssh_keys | GORM table | internal/db/sshkey.go:11, internal/db/db.go:169 | entità | internal/db/sshkey.go::SSHKey.Create, internal/db/sshkey.go::SSHKey.Delete, internal/db/sshkey.go::SSHKeyLastUsedNow, internal/db/user.go::User.BeforeDelete, internal/db/migration.go::v1_modifyConstraintToSSHKeys | internal/db/sshkey.go::GetSSHKeysByUserID, internal/db/sshkey.go::GetSSHKeyByID, internal/db/sshkey.go::GetAllSSHKeys, internal/db/sshkey.go::GetSSHKeyByContent, internal/db/sshkey.go::SSHKeyDoesExists, internal/db/user.go::SSHKeyExistsForUser, internal/db/user.go::GetUserFromSSHKey |  |
| database/access_tokens | GORM table, the token hashed with SHA-256 | internal/db/access_token.go:21, internal/db/db.go:169 | entità | internal/db/access_token.go::AccessToken.Create, internal/db/access_token.go::AccessToken.Delete, internal/db/access_token.go::AccessToken.UpdateLastUsed, internal/db/user.go::User.BeforeDelete | internal/db/access_token.go::GetAccessTokenByID, internal/db/access_token.go::GetAccessTokenByToken, internal/db/access_token.go::GetAccessTokensByUserID |  |
| database/webauthn | GORM table | internal/db/webauth_credential.go:10, internal/db/webauth_credential.go:30 | entità | internal/db/webauth_credential.go::CreateFromCrendential, internal/db/webauth_credential.go::WebAuthnCredential.UpdateSignCount, internal/db/webauth_credential.go::WebAuthnCredential.UpdateLastUsedAt, internal/db/webauth_credential.go::WebAuthnCredential.Delete, internal/db/user.go::User.BeforeDelete | internal/db/webauth_credential.go::GetAllWACredentialsForUser, internal/db/webauth_credential.go::GetAllCredentialsForUser, internal/db/webauth_credential.go::GetUserByCredentialID, internal/db/webauth_credential.go::GetCredentialByIDDB, internal/db/webauth_credential.go::GetCredentialByID, internal/db/user.go::User.HasMFA |  |
| database/totps | GORM table, the secret encrypted with AES | internal/db/totp.go:16, internal/db/db.go:169 | entità | internal/db/totp.go::TOTP.Create, internal/db/totp.go::TOTP.Delete, internal/db/totp.go::TOTP.GenerateRecoveryCodes, internal/db/totp.go::TOTP.ValidateRecoveryCode | internal/db/totp.go::GetTOTPByUserID, internal/db/user.go::User.HasMFA |  |
| database/invitations | GORM table | internal/db/invitation.go:9, internal/db/db.go:169 | entità | internal/db/invitation.go::Invitation.Create, internal/db/invitation.go::Invitation.Update, internal/db/invitation.go::Invitation.Delete | internal/db/invitation.go::GetAllInvitations, internal/db/invitation.go::GetInvitationByID, internal/db/invitation.go::GetInvitationByCode, internal/db/invitation.go::InvitationCodeExists |  |
| database/admin_settings | GORM table | internal/db/admin_setting.go:7, internal/db/db.go:169 | entità | internal/db/admin_setting.go::UpdateSetting, internal/db/admin_setting.go::setSetting | internal/db/admin_setting.go::GetSetting, internal/db/admin_setting.go::GetSettings |  |
| database/action_lock | GORM table | internal/db/action_lock.go:13, internal/db/action_lock.go:24 | entità | internal/db/action_lock.go::AcquireLock, internal/db/action_lock.go::ReleaseLock | internal/db/action_lock.go::AcquireLock |  |
| database/migration_versions | GORM table | internal/db/migration.go:10, internal/db/migration.go:24 | entità | internal/db/migration.go::applyAllMigrations | internal/db/migration.go::applyAllMigrations |  |
| files/repos | one bare Git repository per gist, repos/<user>/<uuid> | internal/git/commands.go:23 | filesystem | internal/git/commands.go::InitRepository, internal/git/commands.go::ForkClone, internal/git/commands.go::Push, internal/git/commands.go::DeleteRepository, internal/git/commands.go::DeleteUserDirectory, internal/git/commands.go::UpdateServerInfo, internal/git/commands.go::GcRepos, internal/git/commands.go::ResetHooks, internal/git/commands.go::CreateDotGitFiles, internal/web/handlers/git/pack.go::pack, internal/ssh/git_ssh.go::RunGitCommand, internal/cli/shell.go::runShell, internal/hooks/post_receive.go::setSymbolicRef, internal/web/handlers/settings/account.go::UsernameProcess, internal/web/handlers/api/v1/user.go::UpdateUser | internal/git/commands.go::CountCommits, internal/git/commands.go::GetFilesOfRepository, internal/git/commands.go::CatFileBatch, internal/git/commands.go::GetFileContent, internal/git/commands.go::GetFileSize, internal/git/commands.go::GetLog, internal/git/commands.go::CloneTmp, internal/git/commands.go::RPC, internal/git/commands.go::HasNoCommits, internal/web/handlers/git/dumb.go::sendFile, internal/web/handlers/git/pack.go::pack, internal/ssh/git_ssh.go::RunGitCommand, internal/cli/shell.go::runShell, internal/actions/actions.go::syncReposFromFS, internal/actions/actions.go::syncReposFromDB |  |
| files/tmp/repos | temporary clones used to commit from the web and the API | internal/git/commands.go:67 | filesystem | internal/git/commands.go::CloneTmp, internal/git/commands.go::SetFileContent, internal/git/commands.go::MoveFileToRepository, internal/git/commands.go::AddAll, internal/git/commands.go::CommitRepository, internal/git/commands.go::DeleteTmpRepository | internal/git/commands.go::Push |  |
| files/sessions | session files of gorilla/sessions and their encryption key | internal/web/context/store.go:30 | filesystem | internal/web/context/context.go::Context.SaveSession, internal/web/context/context.go::Context.DeleteSession, internal/web/context/store.go::NewStore | internal/web/context/context.go::Context.GetSession, internal/web/server/middlewares.go::sessionInit |  |
| cookies/session | browser cookie with the session id | internal/web/context/context.go:124 | entità | internal/web/context/context.go::Context.SaveSession | internal/web/context/context.go::Context.GetSession |  |
| cookies/flash | browser cookie with the messages of the next page | internal/web/context/store.go:27 | entità | internal/web/context/context.go::Context.AddFlash | internal/web/context/context.go::Context.setErrorFlashes |  |
| cookies/_csrf | browser cookie of Echo's CSRF middleware | internal/web/server/middlewares.go:71 | entità | internal/web/context/context.go::Context.DeleteCsrfCookie | internal/web/server/middlewares.go::csrfInit |  |
| cookies/lang | browser cookie with the language | internal/web/server/middlewares.go:338 | entità | internal/web/server/middlewares.go::locale | internal/web/server/middlewares.go::locale |  |
| localStorage/sidebar-collapsed | browser local storage | public/ts/main.ts:45 | entità | public/ts/main.ts:45 | templates/layouts/base.html |  |
| localStorage/og-gh-stars | browser local storage, six hours | docs/.vitepress/theme/components/home/Hero.vue:17 | entità | docs/.vitepress/theme/components/home/Hero.vue:34 | docs/.vitepress/theme/components/home/Hero.vue:22 |  |
| files/uploads | uploaded files under a UUID | internal/web/handlers/gist/upload.go:38 | filesystem | internal/web/handlers/gist/upload.go::Upload, internal/web/handlers/gist/upload.go::DeleteUpload | internal/web/handlers/gist/create.go::ProcessCreate, internal/git/commands.go::MoveFileToRepository |  |
| files/avatars/users | uploaded avatars | internal/web/handlers/settings/avatar.go:26 | filesystem | internal/web/handlers/settings/avatar.go::AvatarProcess, internal/web/handlers/settings/avatar.go::removeAvatarFile, internal/db/user.go::User.BeforeDelete | internal/web/server/router.go:43 |  |
| files/custom | files and HTML templates of the operator | internal/web/server/router.go:220 | filesystem |  | internal/web/server/router.go:237, internal/web/server/renderer.go:258 |  |
| files/log/opengist.log | log file | internal/config/config.go:265 | filesystem | internal/config/config.go::InitLog |  |  |
| files/secret-key-file | generated secret key, when none is configured | internal/config/config.go:320 | filesystem | internal/session/session.go::GenerateSecretKey, internal/config/migrate.go::v1_8_0 | internal/session/session.go::GenerateSecretKey |  |
| files/ssh-host-key | host key of the built-in SSH server | internal/ssh/run.go:132 | filesystem | internal/ssh/run.go::generateHostKey | internal/ssh/run.go::setupHostKey |  |
| files/opengist.index | Bleve index | internal/index/indexer.go:61 | filesystem | internal/index/bleve.go::BleveIndexer.Add, internal/index/bleve.go::BleveIndexer.Remove, internal/index/bleve.go::BleveIndexer.Reset | internal/index/bleve.go::BleveIndexer.Search |  |
| meilisearch/opengist | Meilisearch index | internal/index/indexer.go:63 | database | internal/index/meilisearch.go::MeiliIndexer.Add, internal/index/meilisearch.go::MeiliIndexer.Remove, internal/index/meilisearch.go::MeiliIndexer.Reset | internal/index/meilisearch.go::MeiliIndexer.Search |  |
| files/symlinks | links to the binary and to the configuration file | internal/cli/main.go:175, internal/cli/main.go:191 | filesystem | internal/cli/main.go::createSymlink | internal/git/commands.go:751, internal/ssh/authorized_keys.go::SyncAuthorizedKeys |  |
| files/authorized_keys | managed block of the host's authorized_keys | internal/config/config.go:73 | filesystem | internal/ssh/authorized_keys.go::writeAuthorizedKeysFile | internal/ssh/authorized_keys.go::writeAuthorizedKeysFile |  |
| files/git-global-configuration | global Git configuration of the OS user | internal/git/config.go:14 | filesystem | internal/git/config.go::setGitConfig, internal/git/config.go::addGitConfig | internal/git/config.go::getGitConfig |  |
| files/http-socket | Unix socket and PID file, when http.host is a path | internal/web/server/server.go:88 | filesystem | internal/web/server/server.go::Server.startUnixSocket, internal/web/server/server.go::Server.createPidFile | internal/ipc/ipc.go::client |  |

## 13. Configuration

| declared_in | key | also | reads |
| --- | --- | --- | --- |
| internal/config/config.go:40, config.yml:21 | OG_SECRET_KEY | secret-key | internal/config/config.go:319 |
| internal/config/config.go:42, config.yml:6 | OG_LOG_LEVEL | log-level | internal/config/config.go:229 |
| internal/config/config.go:43, config.yml:9 | OG_LOG_OUTPUT | log-output | internal/config/config.go:235 |
| internal/config/config.go:44, config.yml:12 | OG_LOG_PATH | log-path | internal/config/config.go:224, internal/config/config.go:265 |
| internal/config/config.go:45, config.yml:15 | OG_EXTERNAL_URL | external-url | internal/cli/main.go:135, internal/web/server/middlewares.go:163, internal/git/commands.go:52, internal/web/handlers/auth/oauth.go:64 |
| internal/config/config.go:46, config.yml:18, Dockerfile:66 | OG_OPENGIST_HOME | opengist-home | internal/config/config.go:314 |
| internal/config/config.go:48, config.yml:27 | OG_DB_URI | db-uri | internal/cli/main.go:131, internal/cli/admin.go:35 |
| internal/config/config.go:49 | OG_DB_FILENAME | db-filename, deprecated | internal/db/db.go:294 |
| internal/config/config.go:51 | OG_INDEX_ENABLED | index.enabled, deprecated: only a warning | internal/index/indexer.go:146 |
| internal/config/config.go:52, config.yml:30 | OG_INDEX | index | internal/index/indexer.go:32, internal/index/indexer.go:43, internal/index/indexer.go:150 |
| internal/config/config.go:53 | OG_INDEX_DIRNAME | index.dirname, deprecated: only a warning | internal/index/indexer.go:154 |
| internal/config/config.go:54, config.yml:33 | OG_MEILI_HOST | index.meili.host | internal/index/indexer.go:63 |
| internal/config/config.go:55, config.yml:36 | OG_MEILI_API_KEY | index.meili.api-key | internal/index/indexer.go:63 |
| internal/config/config.go:56, config.yml:40 | OG_SEARCH_DEFAULT | search.default | internal/index/bleve.go:331, internal/index/meilisearch.go:163 |
| internal/config/config.go:58, config.yml:44 | OG_GIT_DEFAULT_BRANCH | git.default-branch | internal/git/commands.go:75 |
| internal/config/config.go:60, config.yml:49 | OG_SQLITE_JOURNAL_MODE | sqlite.journal-mode | internal/db/db.go:217 |
| internal/config/config.go:62, config.yml:54 | OG_HTTP_HOST | http.host | internal/web/server/server.go:57, internal/web/server/server.go:65, internal/ipc/ipc.go:49 |
| internal/config/config.go:63, config.yml:57 | OG_HTTP_PORT | http.port | internal/web/server/server.go:65, internal/ipc/ipc.go:50, internal/auth/webauthn/webauthn.go:24 |
| internal/config/config.go:64, config.yml:60 | OG_HTTP_GIT_ENABLED | http.git-enabled | internal/web/server/router.go:115, internal/web/server/router.go:241, internal/db/gist.go:983 |
| internal/config/config.go:66, config.yml:63 | OG_API_ENABLED | api.enabled | internal/web/server/middlewares.go:585 |
| internal/config/config.go:68, config.yml:66 | OG_DISABLE_FILE_UPLOAD | disable-file-upload | internal/web/server/middlewares.go:271, internal/web/handlers/gist/create.go:73, templates/pages/create.html:28 |
| internal/config/config.go:70, config.yml:69 | OG_UNIX_SOCKET_PERMISSIONS | unix-socket-permissions | internal/web/server/server.go:99 |
| internal/config/config.go:72, config.yml:84 | OG_SSH_GIT_ENABLED | ssh.git-enabled | internal/config/config.go:122, internal/config/config.go:127, internal/config/config.go:133 |
| internal/config/config.go:73, config.yml:108 | OG_SSH_AUTHORIZED_KEYS_FILE | ssh.authorized-keys-file | internal/ssh/authorized_keys.go:78, internal/config/config.go:133 |
| internal/config/config.go:74, config.yml:88 | OG_SSH_HOST | ssh.host | internal/ssh/run.go:52 |
| internal/config/config.go:75, config.yml:95 | OG_SSH_PORT | ssh.port | internal/ssh/run.go:52, internal/db/gist.go:1006 |
| internal/config/config.go:76, config.yml:103 | OG_SSH_EXTERNAL_DOMAIN | ssh.external-domain | internal/db/gist.go:997 |
| internal/config/config.go:77, config.yml:99 | OG_SSH_USERNAME | ssh.username | internal/db/gist.go:1002 |
| internal/config/config.go:79, config.yml:114 | OG_GITHUB_CLIENT_KEY | github.client-key | internal/auth/oauth/github.go:24, internal/web/server/middlewares.go:150 |
| internal/config/config.go:80, config.yml:115 | OG_GITHUB_SECRET | github.secret | internal/auth/oauth/github.go:25, internal/web/server/middlewares.go:150 |
| internal/config/config.go:82, config.yml:118 | OG_GITLAB_CLIENT_KEY | gitlab.client-key | internal/auth/oauth/gitlab.go:27, internal/web/server/middlewares.go:151 |
| internal/config/config.go:83, config.yml:119 | OG_GITLAB_SECRET | gitlab.secret | internal/auth/oauth/gitlab.go:28, internal/web/server/middlewares.go:151 |
| internal/config/config.go:84, config.yml:121 | OG_GITLAB_URL | gitlab.url | internal/auth/oauth/gitlab.go:30, internal/auth/oauth/gitlab.go:74, internal/auth/oauth/gitlab.go:90 |
| internal/config/config.go:85, config.yml:123 | OG_GITLAB_NAME | gitlab.name | templates/pages/auth_form.html:65 |
| internal/config/config.go:87, config.yml:126 | OG_GITEA_CLIENT_KEY | gitea.client-key | internal/auth/oauth/gitea.go:24, internal/web/server/middlewares.go:152 |
| internal/config/config.go:88, config.yml:127 | OG_GITEA_SECRET | gitea.secret | internal/auth/oauth/gitea.go:25, internal/web/server/middlewares.go:152 |
| internal/config/config.go:89, config.yml:129 | OG_GITEA_URL | gitea.url | internal/auth/oauth/gitea.go:27, internal/auth/oauth/gitea.go:71 |
| internal/config/config.go:90, config.yml:131 | OG_GITEA_NAME | gitea.name | templates/pages/auth_form.html:68 |
| internal/config/config.go:92, config.yml:134 | OG_OIDC_PROVIDER_NAME | oidc.provider-name | internal/web/handlers/auth/oauth.go:99, templates/pages/auth_form.html:72 |
| internal/config/config.go:93, config.yml:135 | OG_OIDC_CLIENT_KEY | oidc.client-key | internal/auth/oauth/openid.go:29, internal/web/server/middlewares.go:153 |
| internal/config/config.go:94, config.yml:136 | OG_OIDC_SECRET | oidc.secret | internal/auth/oauth/openid.go:30, internal/web/server/middlewares.go:153 |
| internal/config/config.go:95, config.yml:138 | OG_OIDC_DISCOVERY_URL | oidc.discovery-url | internal/auth/oauth/openid.go:32, internal/web/server/middlewares.go:153 |
| internal/config/config.go:96, config.yml:140 | OG_OIDC_GROUP_CLAIM_NAME | oidc.group-claim-name | internal/auth/oauth/openid.go:24, internal/auth/oauth/openid.go:96 |
| internal/config/config.go:97, config.yml:142 | OG_OIDC_ADMIN_GROUP | oidc.admin-group | internal/auth/oauth/openid.go:92, internal/web/handlers/auth/oauth.go:262 |
| internal/config/config.go:99, config.yml:72 | OG_METRICS_ENABLED | metrics.enabled | internal/cli/main.go:48, internal/web/server/middlewares.go:45 |
| internal/config/config.go:100, config.yml:75 | OG_METRICS_HOST | metrics.host | internal/web/handlers/metrics/server.go:35 |
| internal/config/config.go:101, config.yml:78 | OG_METRICS_PORT | metrics.port | internal/web/handlers/metrics/server.go:35 |
| internal/config/config.go:103, config.yml:146 | OG_LDAP_URL | ldap.url | internal/auth/ldap/ldap.go:10, internal/auth/ldap/ldap.go:24 |
| internal/config/config.go:104, config.yml:149 | OG_LDAP_BIND_DN | ldap.bind-dn | internal/auth/ldap/ldap.go:16 |
| internal/config/config.go:105, config.yml:151 | OG_LDAP_BIND_CREDENTIALS | ldap.bind-credentials | internal/auth/ldap/ldap.go:19 |
| internal/config/config.go:106, config.yml:153 | OG_LDAP_SEARCH_BASE | ldap.search-base | internal/auth/ldap/ldap.go:40 |
| internal/config/config.go:107, config.yml:155 | OG_LDAP_SEARCH_FILTER | ldap.search-filter | internal/auth/ldap/ldap.go:38 |
| internal/config/config.go:109, config.yml:159 | OG_CUSTOM_NAME | custom.name | templates/layouts/base.html:73 |
| internal/config/config.go:110, config.yml:163 | OG_CUSTOM_LOGO | custom.logo | templates/pages/auth_form.html:4 |
| internal/config/config.go:111, config.yml:164 | OG_CUSTOM_FAVICON | custom.favicon | templates/layouts/base.html:39 |
| internal/config/config.go:112, config.yml:168 | OG_CUSTOM_STATIC_LINK_{n}_NAME, OG_CUSTOM_STATIC_LINK_{n}_PATH | custom.static-links | templates/partials/sidebar.html:228 |
| Makefile:66 | OG_DEV |  | internal/cli/main.go:42, internal/web/handlers/gist/gist.go:326 |
| internal/config/config.go:217 | OG_OPENGIST_HOME_INTERNAL |  | internal/git/commands.go:751 |
| internal/web/handlers/git/pack.go:62, internal/cli/shell.go:70 | OPENGIST_REPOSITORY_ID |  | internal/hooks/post_receive.go:26 |
| internal/web/handlers/git/pack.go:61 | OPENGIST_REPOSITORY_URL_INTERNAL |  | internal/hooks/post_receive.go:47 |
| internal/git/test_funcs.go:16, internal/web/test/server.go:228 | OPENGIST_SKIP_GIT_HOOKS |  | internal/git/commands.go:660 |
| Makefile:92 | OPENGIST_TEST_DB |  | internal/web/test/server.go:260 |
| .github/workflows/go.yml:111 | OG_TEST_MEILI_HOST |  | internal/index/meilisearch_test.go:48 |
| internal/index/meilisearch_test.go:52 | OG_TEST_MEILI_API_KEY |  | internal/index/meilisearch_test.go:52 |
| internal/hooks/hook.go:14 | GIT_PUSH_OPTION_COUNT, GIT_PUSH_OPTION_{n} |  | internal/hooks/hook.go:14, internal/hooks/hook.go:16 |
| internal/cli/shell.go:47 | SSH_ORIGINAL_COMMAND |  | internal/cli/shell.go:47 |
| internal/cli/shell.go:88 | SSH_CONNECTION |  | internal/cli/shell.go:88 |
| docker/entrypoint.sh:17, docker/entrypoint.sh:18 | UID, GID |  | docker/entrypoint.sh:19, docker/entrypoint.sh:20 |
| Makefile:8 | TEST_DB_TYPE |  | Makefile:92 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | shell | runner | scope | needs | note | in_daodan | env | targets | also_in | from_docs | configured_in | before | whole_system | surface | port | port_in | ports |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | github.com/thomiceli/opengist |  |  | . | make, test, TEST_DB_TYPE=${{ matrix.database }} | ci | dichiarato | .github/workflows/go.yml:109 | make test TEST_DB_TYPE=${{ matrix.database }} | Runs every Go test against PostgreSQL and against MySQL, with a Meilisearch server. | yes | go test | integration | `{"services": [{"name": "postgres:16 or mysql:8", "at": ".github/workflows/go.yml:74"}, {"name": "getmeili/meilisearch", "at": ".github/workflows/go.yml:88"}], "env": [{"name": "OG_TEST_MEILI_HOST", "at": ".github/workflows/go.yml:111"}], "tools": [{"name": "go 1.27", "at": ".github/workflows/go.yml:104"}, {"name": "git", "at": "internal/web/test/server.go:252"}]}` | Matrix of postgres and mysql; the address of the test database is fixed in internal/web/test/server.go. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/thomiceli/opengist |  |  | . | make, test, TEST_DB_TYPE=${{ matrix.database }} | ci | dichiarato | .github/workflows/go.yml:132 | make test TEST_DB_TYPE=${{ matrix.database }} | Runs every Go test on SQLite, on Ubuntu and macOS. | yes | go test | unit | `{"tools": [{"name": "go 1.27", "at": ".github/workflows/go.yml:127"}, {"name": "git", "at": "internal/web/test/server.go:252"}]}` | The handler tests of the same run are integration tests (real Git repositories and a SQLite file); the Meilisearch tests skip themselves when no server answers. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/thomiceli/opengist |  |  | . | make, test | project | dichiarato | Makefile:91 | test: | Runs every Go test, on SQLite unless TEST_DB_TYPE says otherwise. |  | go test | unit | `{"tools": [{"name": "go", "at": "go.mod:3"}, {"name": "git", "at": "internal/web/test/server.go:252"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/thomiceli/opengist |  | Makefile:91 | . | go, test, ./..., -p, 1 | project | dichiarato | Makefile:92 | go test ./... -p 1 | Runs the tests of every package, one package at a time. |  | go test | unit | `{"env": [{"name": "OPENGIST_TEST_DB", "at": "Makefile:92"}], "tools": [{"name": "go", "at": "go.mod:3"}, {"name": "git", "at": "internal/web/test/server.go:252"}]}` |  | not measured | `{"OPENGIST_TEST_DB": "$(TEST_DB_TYPE)"}` |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/thomiceli/opengist |  |  | . | make, install | project | dichiarato | Makefile:14 | install: | Installs the npm packages and downloads the Go modules. |  |  |  | `{"tools": [{"name": "go", "at": "go.mod:3"}, {"name": "node", "at": "Dockerfile:15"}]}` |  | not measured |  | github.com/thomiceli/opengist, opengist | Dockerfile:37 |  |  |  |  |  |  |  |  |
| prepares | opengist |  | Makefile:14 | . | npm, ci | project | dichiarato | Makefile:16 | npm ci | Installs the npm packages of the lock file. |  |  |  | `{"files": [{"name": "package-lock.json", "at": "package-lock.json"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/thomiceli/opengist |  | Makefile:14 | . | go, mod, download | project | dichiarato | Makefile:18 | go mod download | Downloads the Go modules. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | opengist-docs |  |  | docs | npm, install | ci | dichiarato | .github/workflows/docs.yml:22 | npm install | Installs the npm packages of the docs site. |  |  |  | `{"tools": [{"name": "node 26", "at": ".github/workflows/docs.yml:19"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/thomiceli/opengist |  | Dockerfile:3 | . | apk, add, --no-cache, make, gcc, git, musl-dev, libstdc++ | project | dichiarato | Dockerfile:4 | apk add --no-cache | Installs the build tools in the base stage of the image. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/thomiceli/opengist |  |  | . | apk, add, --no-cache, openssl, openssh-server, curl, wget, git, gnupg, xz | project | dichiarato | Dockerfile:25 | RUN apk add --no-cache | Installs the tools of the development image. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/thomiceli/opengist |  |  | . | git, config, --global, --add, safe.directory, /opengist | project | dichiarato | Dockerfile:36 | git config --global --add safe.directory /opengist | Lets Git read the mounted checkout in the development image. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/thomiceli/opengist |  |  | . | printf, '%s', "$OPENGIST_ADMIN_PASSWORD", \|, ./opengist, admin, create-user, --username, admin, --password-stdin, --admin | project | dichiarato | docs/administration/create-user.md:31 | ./opengist admin create-user --username admin --password-stdin --admin | Creates an administrator in the database, once. | yes |  |  | `{"env": [{"name": "OPENGIST_ADMIN_PASSWORD", "at": "docs/administration/create-user.md:31"}], "commands": [{"name": "make build_backend", "at": "Makefile:24"}]}` | Without --config it reads the default data directory, so it needs the same configuration as the server. | not measured |  |  |  | yes | internal/cli/admin.go:67 |  |  |  |  |  |  |
| builds | github.com/thomiceli/opengist |  |  | . | make | ci | dichiarato | .github/workflows/go.yml:158 | run: make | Cleans, installs the dependencies and builds the front end and the binary, on three operating systems. |  |  |  | `{"tools": [{"name": "go 1.27", "at": ".github/workflows/go.yml:149"}, {"name": "node 26", "at": ".github/workflows/go.yml:154"}]}` |  | not measured |  | github.com/thomiceli/opengist, opengist |  |  |  |  |  |  |  |  |  |
| builds | github.com/thomiceli/opengist |  |  | . | make, all_crosscompile | ci | dichiarato | .github/workflows/release.yml:27 | make all_crosscompile | Builds the front end and the release archives of eight targets. |  |  |  | `{"tools": [{"name": "go 1.27", "at": ".github/workflows/release.yml:19"}, {"name": "node 26", "at": ".github/workflows/release.yml:24"}]}` |  | not measured |  | github.com/thomiceli/opengist, opengist |  |  |  |  |  |  |  |  |  |
| builds | github.com/thomiceli/opengist |  |  | . | make | project | dichiarato | Makefile:10 | all: clean install build | Cleans, installs the dependencies and builds the front end and the binary (default target all). |  |  |  |  |  | not measured |  | github.com/thomiceli/opengist, opengist | Dockerfile:46 |  |  |  |  |  |  |  |  |
| builds | github.com/thomiceli/opengist |  |  | . | make, all_crosscompile | project | dichiarato | Makefile:12 | all_crosscompile: clean install build_frontend build_crosscompile | Cleans, installs the dependencies, builds the front end and the binaries of eight targets. |  |  |  |  |  | not measured |  | github.com/thomiceli/opengist, opengist |  |  |  |  |  |  |  |  |  |
| builds | github.com/thomiceli/opengist |  |  | . | make, build | project | dichiarato | Makefile:28 | build: build_frontend build_backend | Builds the front end, then the binary that embeds it. |  |  |  |  |  | not measured |  | github.com/thomiceli/opengist, opengist |  |  |  | `[{"root": ".", "argv": ["make", "install"], "declared_in": "Makefile:14"}]` |  |  |  |  |  |
| builds | opengist |  |  | . | make, build_frontend | project | dichiarato | Makefile:20 | build_frontend: | Builds the front-end assets into public. |  |  |  |  |  | not measured |  |  |  |  |  | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": "Makefile:16"}]` |  |  |  |  |  |
| builds | opengist |  | Makefile:20 | . | npx, vite, -c, public/vite.config.js, build | project | dichiarato | Makefile:22 | npx vite -c public/vite.config.js build | Vite build of the seven inputs of public/vite.config.js. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | opengist |  |  | . | npm, run, build | project | dichiarato | package.json:6 | "build": | Runs the build script of package.json. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | opengist |  | package.json:6 | . | node_modules/.bin/vite, -c, public/vite.config.js, build | project | dichiarato | package.json:6 | node_modules/.bin/vite -c public/vite.config.js build | Vite build of the front end. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/thomiceli/opengist |  |  | . | make, build_backend | project | dichiarato | Makefile:24 | build_backend: | Builds the binary opengist. |  |  |  | `{"commands": [{"name": "make build_frontend", "at": "public/fs_embed.go:7"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/thomiceli/opengist |  | Makefile:24 | . | go, build, -tags, fs_embed, -ldflags, "-X $(VERSION_PKG)=$(GIT_TAG)", -o, $(BINARY_NAME), . | project | dichiarato | Makefile:26 | go build -tags fs_embed | Go build with the embedded front end and the version of the Git tag. |  |  |  | `{"commands": [{"name": "make build_frontend", "at": "public/fs_embed.go:7"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/thomiceli/opengist |  |  | . | make, build_crosscompile | project | dichiarato | Makefile:30 | build_crosscompile: | Builds and archives the binaries of eight targets. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/thomiceli/opengist |  | Makefile:30 | . | bash, ./scripts/build-all.sh | project | dichiarato | Makefile:31 | bash ./scripts/build-all.sh | Script of the cross-compiled build. |  |  |  | `{"tools": [{"name": "zip", "at": "scripts/build-all.sh:56"}, {"name": "git tags", "at": "scripts/build-all.sh:6"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/thomiceli/opengist |  | scripts/build-all.sh:14 | . | env, GOOS=$GOOS, GOARCH=$GOARCH, GOARM=$GOARM, CGO_ENABLED=0, go, build, -tags, fs_embed, -ldflags, "-X $VERSION_PKG=v$VERSION", -o, $OUTPUT_FILE | project | dichiarato | scripts/build-all.sh:42 | CGO_ENABLED=0 go build -tags fs_embed | Go build of one target. | yes |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/thomiceli/opengist |  |  | . | make, build_docker | project | dichiarato | Makefile:49 | build_docker: | Builds the container image of the server. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/thomiceli/opengist |  | Makefile:49 | . | docker, build, -t, $(BINARY_NAME):latest, . | project | dichiarato | Makefile:51 | docker build -t $(BINARY_NAME):latest . | Docker build of the stage prod. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/thomiceli/opengist |  |  | . | make, build_dev_docker | project | dichiarato | Makefile:53 | build_dev_docker: | Builds the development image. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/thomiceli/opengist |  | Makefile:53 | . | docker, build, -t, $(BINARY_NAME)-dev:latest, --target, dev, . | project | dichiarato | Makefile:55 | --target dev . | Docker build of the stage dev. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | opengist |  |  | . | make, build_webdist | project | dichiarato | Makefile:37 | build_webdist: build_frontend package_webdist | Builds the front end and packages it into an archive. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | opengist-docs |  |  | docs | npm, run, build | ci | dichiarato | .github/workflows/docs.yml:26 | npm run build | Builds the docs site. |  |  |  | `{"files": [{"name": "internal/web/handlers/api/openapi.yaml", "at": "docs/.vitepress/openapi.ts:6"}], "tools": [{"name": "node 26", "at": ".github/workflows/docs.yml:19"}]}` |  | not measured |  |  |  |  |  | `[{"root": "docs", "argv": ["npm", "install"], "declared_in": ".github/workflows/docs.yml:22"}]` |  |  |  |  |  |
| builds | opengist-docs |  |  | docs | npm, run, build | project | dichiarato | docs/package.json:9 | "build": | Runs the build script of the docs site. |  |  |  | `{"files": [{"name": "internal/web/handlers/api/openapi.yaml", "at": "docs/.vitepress/openapi.ts:6"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | opengist-docs |  | docs/package.json:9 | docs | vitepress, build | project | dichiarato | docs/package.json:9 | vitepress build | VitePress build. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts |  | Web app |  | . | make, watch | project | dichiarato | Makefile:68 | watch: | Starts the Vite dev server and the Go server, which restarts on changes. |  |  |  | `{"tools": [{"name": "git", "at": "internal/cli/main.go:94"}, {"name": "go", "at": "go.mod:3"}, {"name": "node", "at": "docs/contributing/development.md:29"}]}` |  | not measured |  |  | Dockerfile:41 |  |  | `[{"root": ".", "argv": ["make", "install"], "declared_in": "Makefile:14"}]` | yes | web | 6157 | config.yml:57 | `[{"service": "HTTP server", "port": 6157, "port_in": "config.yml:57"}, {"service": "Vite dev server", "port": 16157, "port_in": "Makefile:62"}, {"service": "SSH server", "port": 2222, "port_in": "config.yml:95"}]` |
| starts |  | Web app | Makefile:68 | . | sh, ./scripts/watch.sh | project | dichiarato | Makefile:69 | sh ./scripts/watch.sh | Runs make watch_frontend and make watch_backend together. |  |  |  |  |  | not measured |  |  |  |  |  |  | yes | web | 6157 | config.yml:57 | `[{"service": "HTTP server", "port": 6157, "port_in": "config.yml:57"}, {"service": "Vite dev server", "port": 16157, "port_in": "Makefile:62"}]` |
| starts | opengist |  |  | . | make, watch_frontend | project | dichiarato | Makefile:60 | watch_frontend: | Starts the Vite dev server of the front end. |  |  |  |  |  | not measured |  |  | scripts/watch.sh:5 |  |  | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": "Makefile:16"}]` |  |  | 16157 | Makefile:62 |  |
| starts | opengist |  | Makefile:60 | . | npx, vite, -c, public/vite.config.js, --port, 16157, --host | project | dichiarato | Makefile:62 | npx vite -c public/vite.config.js --port 16157 --host | Vite dev server on the port the Go pages name. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  | 16157 | Makefile:62 |  |
| starts | opengist |  |  | . | npm, run, dev | project | dichiarato | package.json:5 | "dev": | Runs the dev script of package.json. |  |  |  |  | Without --port the pages of the Go server do not find the assets: they name port 16157 (internal/web/server/renderer.go:105). | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | opengist |  | package.json:5 | . | node_modules/.bin/vite, -c, public/vite.config.js | project | dichiarato | package.json:5 | node_modules/.bin/vite -c public/vite.config.js | Vite dev server on its default port. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | opengist |  |  | . | npm, run, preview | project | dichiarato | package.json:7 | "preview": | Runs the preview script of package.json, which serves the built assets. |  |  |  |  |  | not measured |  |  |  |  |  | `[{"root": ".", "argv": ["npm", "run", "build"], "declared_in": "package.json:6"}]` |  |  |  |  |  |
| starts | opengist |  | package.json:7 | . | node_modules/.bin/vite, -c, public/vite.config.js, preview | project | dichiarato | package.json:7 | node_modules/.bin/vite -c public/vite.config.js preview | Vite preview server. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | github.com/thomiceli/opengist | Web app |  | . | make, watch_backend | project | dichiarato | Makefile:64 | watch_backend: | Starts the Go server in development mode and restarts it on changes. |  |  |  | `{"commands": [{"name": "make watch_frontend", "at": "internal/web/server/renderer.go:105"}], "files": [{"name": "config.yml", "at": "Makefile:66"}], "tools": [{"name": "git", "at": "internal/cli/main.go:94"}, {"name": "go", "at": "go.mod:3"}]}` |  | not measured |  |  | scripts/watch.sh:8 |  |  | `[{"root": ".", "argv": ["make", "install"], "declared_in": "Makefile:14"}]` |  | web | 6157 | config.yml:57 |  |
| starts | github.com/thomiceli/opengist | Web app | Makefile:64 | . | npx, nodemon, --watch, '**/*', -e, html,yml,go,js, --signal, SIGTERM, --exec, 'go run -ldflags "-X $(VERSION_PKG)=$(GIT_TAG)" . --config config.yml' | project | dichiarato | Makefile:66 | npx nodemon --watch | nodemon around go run with config.yml. | yes |  |  | `{"env": [{"name": "OG_DEV", "at": "Makefile:66"}], "files": [{"name": "config.yml", "at": "Makefile:66"}]}` |  | not measured | `{"OG_DEV": "1"}` |  |  |  |  |  |  | web | 6157 | config.yml:57 |  |
| starts | github.com/thomiceli/opengist | Web app |  | . | ./opengist | project | dichiarato | docs/installation/source.md:16 | ./opengist | Starts the built server with the default configuration. |  |  |  | `{"tools": [{"name": "git", "at": "internal/cli/main.go:94"}]}` |  | not measured |  |  | README.md:98 | yes | internal/cli/main.go:73 | `[{"root": ".", "argv": ["make"], "declared_in": "Makefile:10"}]` |  | web | 6157 | internal/config/config.go:151 |  |
| starts | github.com/thomiceli/opengist | Web app |  | . | ./docker/entrypoint.sh | project | dichiarato | Dockerfile:71 | ENTRYPOINT ["./docker/entrypoint.sh"] | Entry point of the container image. |  |  |  |  |  | not measured |  |  |  |  |  |  |  | web | 6157 | Dockerfile:68 | `[{"service": "HTTP server", "port": 6157, "port_in": "Dockerfile:68"}, {"service": "metrics server", "port": 6158, "port_in": "Dockerfile:68"}, {"service": "SSH server", "port": 2222, "port_in": "Dockerfile:68"}]` |
| starts | github.com/thomiceli/opengist | Web app | docker/entrypoint.sh:11 | . | /app/opengist/opengist, --config, /config.yml | project | dichiarato | docker/entrypoint.sh:13 | /app/opengist/opengist --config /config.yml | The server in a container started as a user other than root. |  |  |  |  |  | not measured | `{"HOME": "/opengist", "OG_OPENGIST_HOME": "/opengist"}` |  |  |  |  |  |  | web | 6157 | config.yml:57 |  |
| starts | github.com/thomiceli/opengist | Web app | Dockerfile:71 | . | su, $USER, -c, "OG_OPENGIST_HOME=/opengist /app/opengist/opengist --config /config.yml" | project | dichiarato | docker/entrypoint.sh:27 | su $USER -c | The server in a container started as root, run as the user of UID and GID. | yes |  |  |  |  | not measured |  |  |  |  |  |  |  | web | 6157 | config.yml:57 |  |
| starts |  | Web app |  | . | make, run_dev_docker | project | dichiarato | Makefile:57 | run_dev_docker: | Starts the development container on the checkout. |  |  |  | `{"tools": [{"name": "docker", "at": "Makefile:58"}]}` |  | not measured |  |  |  |  |  | `[{"root": ".", "argv": ["make", "build_dev_docker"], "declared_in": "Makefile:53"}]` | yes | web | 6157 | Makefile:58 | `[{"service": "HTTP server", "port": 6157, "port_in": "Makefile:58"}, {"service": "Vite dev server", "port": 16157, "port_in": "Makefile:58"}, {"service": "SSH server", "port": 2222, "port_in": "Makefile:58"}]` |
| starts |  | Web app | Makefile:57 | . | docker, run, -v, .:/opengist, -v, /opengist/node_modules, -p, 6157:6157, -p, 16157:16157, -p, 2222:2222, -v, $(HOME)/.opengist-dev:/root/.opengist, --rm, $(BINARY_NAME)-dev:latest | project | dichiarato | Makefile:58 | docker run -v .:/opengist | Docker run of the development image, whose command is make watch. |  |  |  | `{"env": [{"name": "HOME", "at": "Makefile:58"}]}` |  | not measured |  |  |  |  |  |  | yes | web | 6157 | Makefile:58 | `[{"service": "HTTP server", "port": 6157, "port_in": "Makefile:58"}, {"service": "Vite dev server", "port": 16157, "port_in": "Makefile:58"}, {"service": "SSH server", "port": 2222, "port_in": "Makefile:58"}]` |
| starts |  | Web app |  | . | docker, run, -p, 6157:6157, -v, "$HOME/.opengist:/opengist", ghcr.io/thomiceli/opengist:1.15 | project | dichiarato | docs/.vitepress/theme/components/home/Hero.vue:5 | docker run -p 6157:6157 | Starts the published image. |  |  |  | `{"env": [{"name": "HOME", "at": "docs/.vitepress/theme/components/home/Hero.vue:5"}], "tools": [{"name": "docker", "at": "docs/.vitepress/theme/components/home/Hero.vue:5"}]}` |  | not measured |  |  |  | yes | Dockerfile:71 |  | yes | web | 6157 | docs/.vitepress/theme/components/home/Hero.vue:5 |  |
| starts |  | Web app |  | . | helm, install, opengist, opengist/opengist | project | dichiarato | docs/installation/kubernetes.md:11 | helm install opengist opengist/opengist | Installs the published chart on a cluster. |  |  |  | `{"services": [{"name": "Kubernetes cluster", "at": "docs/installation/kubernetes.md:3"}], "tools": [{"name": "helm", "at": "docs/installation/kubernetes.md:3"}]}` | The chart comes from helm.opengist.io, not from the checkout; helm repo add opengist is the line before. | not measured |  |  |  | yes | helm/opengist/Chart.yaml:2 |  | yes | web | 6157 | helm/opengist/values.yaml:87 | `[{"service": "http", "port": 6157, "port_in": "helm/opengist/values.yaml:87"}, {"service": "ssh", "port": 2222, "port_in": "helm/opengist/values.yaml:100"}]` |
| starts | opengist-docs | Docs site |  | docs | npm, run, dev | project | dichiarato | docs/package.json:8 | "dev": | Runs the dev script of the docs site. |  |  |  | `{"files": [{"name": "internal/web/handlers/api/openapi.yaml", "at": "docs/.vitepress/openapi.ts:6"}]}` |  | not measured |  |  |  |  |  | `[{"root": "docs", "argv": ["npm", "install"], "declared_in": ".github/workflows/docs.yml:22"}]` |  | web |  |  |  |
| starts | opengist-docs | Docs site | docs/package.json:8 | docs | vitepress, dev | project | dichiarato | docs/package.json:8 | vitepress dev | VitePress dev server. |  |  |  |  |  | not measured |  |  |  |  |  |  |  | web |  |  |  |
| starts | opengist-docs | Docs site |  | docs | npm, run, preview | project | dichiarato | docs/package.json:10 | "preview": | Runs the preview script, which serves the built docs site. |  |  |  |  |  | not measured |  |  |  |  |  | `[{"root": "docs", "argv": ["npm", "run", "build"], "declared_in": "docs/package.json:9"}]` |  | web |  |  |  |
| starts | opengist-docs | Docs site | docs/package.json:10 | docs | vitepress, preview | project | dichiarato | docs/package.json:10 | vitepress preview | VitePress preview server. |  |  |  |  |  | not measured |  |  |  |  |  |  |  | web |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | env | surface | port | port_in | before | needs | rests_on | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | github.com/thomiceli/opengist | Web app | . | dlv, debug, ., --, --config, config.yml | proposal | proposto | Debugs the Go server with Delve. | The development start is go run . --config config.yml with OG_DEV=1, and Delve builds and debugs the same main package with the same arguments. | `{"OG_DEV": "1"}` | web | 6157 | config.yml:57 | `[{"root": ".", "argv": ["make", "install"], "declared_in": "Makefile:14"}, {"root": ".", "argv": ["make", "watch_frontend"], "declared_in": "Makefile:60"}]` | `{"env": [{"name": "OG_DEV", "at": "Makefile:66"}], "tools": [{"name": "git", "at": "internal/cli/main.go:94"}]}` | Makefile:66, opengist.go:8, go.mod:3 | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| OG_SECRET_KEY | Key of the sessions, of the encrypted TOTP secrets and of the internal API token. | yes | github.com/thomiceli/opengist | starts | internal/config/config.go:40 | no | a fixed secret key; without it one is generated in the data directory | internal/config/config.go:320 |  |
| OG_LOG_LEVEL | Log level. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:42 | no |  | internal/config/config.go:141 | `[{"where": "docs", "at": "docs/configuration/configure.md:47", "how": "literal"}]` |
| OG_LOG_OUTPUT | Where the log goes: stdout, file or both. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:43 | no |  | internal/config/config.go:142 |  |
| OG_LOG_PATH | Folder of the log file. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:44 | no |  | internal/config/config.go:210 |  |
| OG_EXTERNAL_URL | Public address of the instance. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:45 | no | passkeys and fixed links on a public address |  |  |
| OG_OPENGIST_HOME | Data directory. | no | github.com/thomiceli/opengist | starts, tests, prepares | internal/config/config.go:46 | no |  | internal/config/config.go:200 | `[{"where": "dockerfile", "at": "Dockerfile:66", "how": "literal"}, {"where": "script", "at": "docker/entrypoint.sh:13", "how": "literal"}, {"where": "script", "at": "internal/cli/admin_test.go:25", "how": "reference"}]` |
| OG_DB_URI | Address of the database, with its user and password for a server. | yes | github.com/thomiceli/opengist | starts, prepares | internal/config/config.go:48 | no | PostgreSQL or MySQL instead of SQLite | internal/config/config.go:144 | `[{"where": "docs", "at": "docs/configuration/databases/postgresql.md:16", "how": "literal"}, {"where": "docs", "at": "docs/configuration/databases/mysql.md:16", "how": "literal"}, {"where": "docs", "at": "docs/configuration/databases/sqlite.md:25", "how": "literal"}]` |
| OG_DB_FILENAME | Deprecated name of the SQLite file. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:49 | no |  |  |  |
| OG_INDEX_ENABLED | Deprecated; a warning is logged when it is true. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:51 | no |  |  |  |
| OG_INDEX | Search index: bleve or meilisearch; an unknown value means none. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:52 | no |  | internal/config/config.go:145 |  |
| OG_INDEX_DIRNAME | Deprecated; a warning is logged when it is set. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:53 | no |  |  |  |
| OG_MEILI_HOST | Address of the Meilisearch server. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:54 | no | search on Meilisearch |  |  |
| OG_MEILI_API_KEY | API key of Meilisearch. | yes | github.com/thomiceli/opengist | starts | internal/config/config.go:55 | no | search on a protected Meilisearch |  |  |
| OG_SEARCH_DEFAULT | Fields searched by a query without a field. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:56 | no |  | internal/config/config.go:146 |  |
| OG_GIT_DEFAULT_BRANCH | Default branch of new repositories. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:58 | no |  |  |  |
| OG_SQLITE_JOURNAL_MODE | Journal mode of SQLite. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:60 | no |  | internal/config/config.go:148 | `[{"where": "docs", "at": "docs/configuration/databases/sqlite.md:26", "how": "literal"}]` |
| OG_HTTP_HOST | Address or Unix socket the HTTP server binds. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:62 | no |  | internal/config/config.go:150 |  |
| OG_HTTP_PORT | Port of the HTTP server. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:63 | no |  | internal/config/config.go:151 |  |
| OG_HTTP_GIT_ENABLED | Whether Git over HTTP is served. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:64 | no |  | internal/config/config.go:152 |  |
| OG_API_ENABLED | Whether the REST API answers. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:66 | no |  | internal/config/config.go:154 | `[{"where": "docs", "at": "docs/api.md:109", "how": "literal"}]` |
| OG_DISABLE_FILE_UPLOAD | Whether the upload of files is off. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:68 | no |  |  |  |
| OG_UNIX_SOCKET_PERMISSIONS | Permissions of the Unix socket. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:70 | no |  | internal/config/config.go:156 |  |
| OG_SSH_GIT_ENABLED | SSH server mode: builtin, host or disabled. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:72 | no |  | internal/config/config.go:158 |  |
| OG_SSH_AUTHORIZED_KEYS_FILE | Path of the authorized_keys file the server keeps in host mode. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:73 | no | the managed authorized_keys file |  |  |
| OG_SSH_HOST | Address the built-in SSH server binds. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:74 | no |  | internal/config/config.go:159 |  |
| OG_SSH_PORT | Port of SSH. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:75 | no |  | internal/config/config.go:160 |  |
| OG_SSH_EXTERNAL_DOMAIN | Domain shown in the SSH clone addresses. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:76 | no |  |  |  |
| OG_SSH_USERNAME | User shown in the SSH clone addresses. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:77 | no |  |  |  |
| OG_GITHUB_CLIENT_KEY | Client id of the GitHub OAuth application. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:79 | no | sign-in with GitHub |  | `[{"where": "docs", "at": "docs/configuration/oauth-providers.md:15", "how": "empty"}]` |
| OG_GITHUB_SECRET | Client secret of the GitHub OAuth application. | yes | github.com/thomiceli/opengist | starts | internal/config/config.go:80 | no | sign-in with GitHub |  | `[{"where": "docs", "at": "docs/configuration/oauth-providers.md:16", "how": "empty"}]` |
| OG_GITLAB_CLIENT_KEY | Client id of the GitLab application. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:82 | no | sign-in with GitLab |  | `[{"where": "docs", "at": "docs/configuration/oauth-providers.md:32", "how": "empty"}]` |
| OG_GITLAB_SECRET | Client secret of the GitLab application. | yes | github.com/thomiceli/opengist | starts | internal/config/config.go:83 | no | sign-in with GitLab |  | `[{"where": "docs", "at": "docs/configuration/oauth-providers.md:33", "how": "empty"}]` |
| OG_GITLAB_URL | Address of the GitLab instance; the code has no default, config.yml has. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:84 | no | sign-in with GitLab | config.yml:121 | `[{"where": "docs", "at": "docs/configuration/oauth-providers.md:35", "how": "literal"}]` |
| OG_GITLAB_NAME | Name of GitLab on the login button. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:85 | no |  | internal/config/config.go:162 |  |
| OG_GITEA_CLIENT_KEY | Client id of the Gitea application. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:87 | no | sign-in with Gitea |  | `[{"where": "docs", "at": "docs/configuration/oauth-providers.md:52", "how": "empty"}]` |
| OG_GITEA_SECRET | Client secret of the Gitea application. | yes | github.com/thomiceli/opengist | starts | internal/config/config.go:88 | no | sign-in with Gitea |  | `[{"where": "docs", "at": "docs/configuration/oauth-providers.md:53", "how": "empty"}]` |
| OG_GITEA_URL | Address of the Gitea instance. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:89 | no |  | internal/config/config.go:164 | `[{"where": "docs", "at": "docs/configuration/oauth-providers.md:55", "how": "literal"}]` |
| OG_GITEA_NAME | Name of Gitea on the login button. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:90 | no |  | internal/config/config.go:165 |  |
| OG_OIDC_PROVIDER_NAME | Name of the OpenID Connect provider on the login button. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:92 | no |  |  | `[{"where": "docs", "at": "docs/configuration/oauth-providers.md:73", "how": "empty"}]` |
| OG_OIDC_CLIENT_KEY | Client id at the OpenID Connect provider. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:93 | no | sign-in with OpenID Connect |  | `[{"where": "docs", "at": "docs/configuration/oauth-providers.md:74", "how": "empty"}]` |
| OG_OIDC_SECRET | Client secret at the OpenID Connect provider. | yes | github.com/thomiceli/opengist | starts | internal/config/config.go:94 | no | sign-in with OpenID Connect |  | `[{"where": "docs", "at": "docs/configuration/oauth-providers.md:75", "how": "empty"}]` |
| OG_OIDC_DISCOVERY_URL | Discovery address of the OpenID Connect provider. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:95 | no | sign-in with OpenID Connect |  | `[{"where": "docs", "at": "docs/configuration/oauth-providers.md:77", "how": "literal"}]` |
| OG_OIDC_GROUP_CLAIM_NAME | Claim that holds the groups. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:96 | no | administrators from an OpenID Connect group |  | `[{"where": "docs", "at": "docs/configuration/oauth-providers.md:88", "how": "literal"}]` |
| OG_OIDC_ADMIN_GROUP | Group whose members are administrators. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:97 | no | administrators from an OpenID Connect group |  | `[{"where": "docs", "at": "docs/configuration/oauth-providers.md:89", "how": "literal"}]` |
| OG_METRICS_ENABLED | Whether the metrics server starts. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:99 | no | Prometheus metrics | internal/config/config.go:167 | `[{"where": "docs", "at": "docs/configuration/metrics.md:16", "how": "literal"}]` |
| OG_METRICS_HOST | Address the metrics server binds. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:100 | no |  | internal/config/config.go:168 |  |
| OG_METRICS_PORT | Port of the metrics server. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:101 | no |  | internal/config/config.go:169 |  |
| OG_LDAP_URL | Address of the LDAP server. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:103 | no | LDAP login |  |  |
| OG_LDAP_BIND_DN | Service account of LDAP. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:104 | no | LDAP login with a service account |  |  |
| OG_LDAP_BIND_CREDENTIALS | Password of the LDAP service account. | yes | github.com/thomiceli/opengist | starts | internal/config/config.go:105 | no | LDAP login with a service account; the start fails without it when the URL and the bind DN are set |  |  |
| OG_LDAP_SEARCH_BASE | Base of the LDAP search. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:106 | no | LDAP login |  |  |
| OG_LDAP_SEARCH_FILTER | Filter of the LDAP search. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:107 | no | LDAP login |  |  |
| OG_CUSTOM_NAME | Name of the instance. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:109 | no |  |  |  |
| OG_CUSTOM_LOGO | Logo file in the custom folder. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:110 | no |  |  |  |
| OG_CUSTOM_FAVICON | Favicon file in the custom folder. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:111 | no |  |  |  |
| OG_CUSTOM_STATIC_LINK_{n}_NAME | Name of the custom link number n. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:394 | no | custom links of the sidebar |  | `[{"where": "docs", "at": "docs/configuration/custom-links.md:21", "how": "literal"}]` |
| OG_CUSTOM_STATIC_LINK_{n}_PATH | Address or file of the custom link number n. | no | github.com/thomiceli/opengist | starts | internal/config/config.go:394 | no | custom links of the sidebar |  | `[{"where": "docs", "at": "docs/configuration/custom-links.md:22", "how": "literal"}]` |
| OG_DEV | 1 starts the server in development mode. | no | github.com/thomiceli/opengist | starts, debug | internal/cli/main.go:42 | no | development mode: assets from the Vite dev server and no strict content policy |  | `[{"where": "script", "at": "Makefile:66", "how": "literal"}]` |
| HOME | Home of the user: default place of the data directory, and of the development data volume (Makefile:58). | no | github.com/thomiceli/opengist | starts | internal/config/config.go:195 | no |  |  | `[{"where": "script", "at": "docker/entrypoint.sh:13", "how": "literal"}]` |
| UID | User id the container runs the server as. | no | github.com/thomiceli/opengist | starts | docker/entrypoint.sh:17 | no |  | docker/entrypoint.sh:17 | `[{"where": "docs", "at": "docs/installation/docker.md:39", "how": "literal"}]` |
| GID | Group id the container runs the server as. | no | github.com/thomiceli/opengist | starts | docker/entrypoint.sh:18 | no |  | docker/entrypoint.sh:18 | `[{"where": "docs", "at": "docs/installation/docker.md:40", "how": "literal"}]` |
| USER | User of the container, set by the entry point itself. | no | github.com/thomiceli/opengist | starts | docker/entrypoint.sh:19 | yes |  |  | `[{"where": "script", "at": "docker/entrypoint.sh:16", "how": "literal"}]` |
| OG_OPENGIST_HOME_INTERNAL | Data directory, set by the server for the Git hooks it starts. | no | github.com/thomiceli/opengist | starts | internal/git/commands.go:751 | yes |  |  | `[{"where": "script", "at": "internal/config/config.go:217", "how": "reference"}]` |
| OPENGIST_REPOSITORY_ID | Id of the pushed gist, set by the server for the hook. | no | github.com/thomiceli/opengist | starts | internal/hooks/post_receive.go:26 | no | the update of the gist after a push over HTTP or OpenSSH |  | `[{"where": "script", "at": "internal/web/handlers/git/pack.go:62", "how": "reference"}, {"where": "script", "at": "internal/cli/shell.go:70", "how": "reference"}]` |
| OPENGIST_REPOSITORY_URL_INTERNAL | Address of the pushed gist, set by the server for the hook. | no | github.com/thomiceli/opengist | starts | internal/hooks/post_receive.go:47 | no |  |  | `[{"where": "script", "at": "internal/web/handlers/git/pack.go:61", "how": "reference"}]` |
| GIT_PUSH_OPTION_COUNT | Number of push options, set by Git for the hook. | no | github.com/thomiceli/opengist | starts | internal/hooks/hook.go:14 | no | push options |  |  |
| GIT_PUSH_OPTION_{n} | One push option, set by Git for the hook. | no | github.com/thomiceli/opengist | starts | internal/hooks/hook.go:16 | no | push options |  |  |
| SSH_ORIGINAL_COMMAND | Command of the SSH client, set by sshd. | no | github.com/thomiceli/opengist | starts | internal/cli/shell.go:47 | no | Git over the host's OpenSSH |  |  |
| SSH_CONNECTION | Addresses of the SSH connection, set by sshd; only for the log. | no | github.com/thomiceli/opengist | starts | internal/cli/shell.go:88 | no |  |  |  |
| OPENGIST_SKIP_GIT_HOOKS | 1 writes no hook into a repository; the tests set it themselves. | no | github.com/thomiceli/opengist | tests | internal/git/commands.go:660 | no |  |  | `[{"where": "script", "at": "internal/git/test_funcs.go:16", "how": "literal"}, {"where": "script", "at": "internal/web/test/server.go:228", "how": "literal"}]` |
| GIT_CONFIG_GLOBAL | Global Git configuration of a test, set by the tests and read by git. | no | github.com/thomiceli/opengist | tests | internal/web/test/server.go:250 | no |  |  | `[{"where": "script", "at": "internal/web/test/server.go:250", "how": "reference"}]` |
| OPENGIST_TEST_DB | Database of the tests: postgres, mysql, or SQLite for any other value. | no | github.com/thomiceli/opengist | tests | internal/web/test/server.go:260 | no |  | Makefile:8 | `[{"where": "script", "at": "Makefile:92", "how": "reference"}]` |
| TEST_DB_TYPE | Variable of the Makefile that gives OPENGIST_TEST_DB. | no | github.com/thomiceli/opengist | tests | Makefile:92 | no |  | Makefile:8 | `[{"where": "ci", "at": ".github/workflows/go.yml:109", "how": "reference"}, {"where": "ci", "at": ".github/workflows/go.yml:132", "how": "reference"}]` |
| OG_TEST_MEILI_HOST | Address of the Meilisearch server of the tests, which skip themselves without one. | no | github.com/thomiceli/opengist | tests | internal/index/meilisearch_test.go:48 | no |  | internal/index/meilisearch_test.go:50 | `[{"where": "ci", "at": ".github/workflows/go.yml:111", "how": "literal"}]` |
| OG_TEST_MEILI_API_KEY | API key of the Meilisearch server of the tests. | yes | github.com/thomiceli/opengist | tests | internal/index/meilisearch_test.go:52 | no |  |  |  |
| POSTGRES_PASSWORD | Password of the PostgreSQL service container. | yes |  | tests | .github/workflows/go.yml:78 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/go.yml:78", "how": "literal"}]` |
| POSTGRES_DB | Database of the PostgreSQL service container. | no |  | tests | .github/workflows/go.yml:79 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/go.yml:79", "how": "literal"}]` |
| MYSQL_ROOT_PASSWORD | Password of the MySQL service container. | yes |  | tests | .github/workflows/go.yml:80 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/go.yml:80", "how": "literal"}]` |
| MYSQL_DATABASE | Database of the MySQL service container. | no |  | tests | .github/workflows/go.yml:81 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/go.yml:81", "how": "literal"}]` |
| MEILI_NO_ANALYTICS | Turns off the analytics of the Meilisearch service container. | no |  | tests | .github/workflows/go.yml:92 | no |  |  | `[{"where": "ci", "at": ".github/workflows/go.yml:92", "how": "literal"}]` |
| MEILI_ENV | Mode of the Meilisearch service container, which needs no key in development. | no |  | tests | .github/workflows/go.yml:93 | no |  |  | `[{"where": "ci", "at": ".github/workflows/go.yml:93", "how": "literal"}]` |
| GOOS | Operating system of the target, set by the script. | no | github.com/thomiceli/opengist | builds | scripts/build-all.sh:42 | yes |  |  | `[{"where": "script", "at": "scripts/build-all.sh:15", "how": "reference"}]` |
| GOARCH | Architecture of the target, set by the script. | no | github.com/thomiceli/opengist | builds | scripts/build-all.sh:42 | yes |  |  | `[{"where": "script", "at": "scripts/build-all.sh:16", "how": "reference"}]` |
| GOARM | ARM version of the target, set by the script. | no | github.com/thomiceli/opengist | builds | scripts/build-all.sh:42 | no |  |  | `[{"where": "script", "at": "scripts/build-all.sh:21", "how": "literal"}]` |
| CGO_ENABLED | Builds without C. | no | github.com/thomiceli/opengist | builds | scripts/build-all.sh:42 | no |  |  | `[{"where": "script", "at": "scripts/build-all.sh:42", "how": "literal"}, {"where": "dockerfile", "at": "Dockerfile:13", "how": "literal"}]` |
| NODE_PATH | Folder of the global npm modules in the image. | no | opengist | builds, starts | Dockerfile:16 | no |  |  | `[{"where": "dockerfile", "at": "Dockerfile:16", "how": "literal"}]` |
| PATH | Search path extended with Go and Node in the image. | no | github.com/thomiceli/opengist, opengist | builds, starts | Dockerfile:12 | yes |  |  | `[{"where": "dockerfile", "at": "Dockerfile:12", "how": "reference"}, {"where": "dockerfile", "at": "Dockerfile:17", "how": "reference"}]` |
| OPENGIST_ADMIN_PASSWORD | Password of the administrator seeded by the documented command; the program does not read it. | yes | github.com/thomiceli/opengist | prepares | docs/administration/create-user.md:31 | yes |  |  |  |
| STATIC_REPO | Name of the repository of the static site, kept as a CI secret. | no | opengist-docs | release | .github/workflows/docs.yml:31 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/docs.yml:31", "how": "secret"}, {"where": "ci", "at": ".github/workflows/helm.yml:40", "how": "secret"}]` |
| STATIC_REPO_TOKEN | Token that pushes to the repository of the static site. | yes | opengist-docs | release | .github/workflows/docs.yml:31 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/docs.yml:31", "how": "secret"}, {"where": "ci", "at": ".github/workflows/helm.yml:40", "how": "secret"}]` |
| GITHUB_TOKEN | Token of the workflow: release assets and the GitHub container registry. | yes | github.com/thomiceli/opengist | release | .github/workflows/release.yml:40 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:40", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release.yml:75", "how": "secret"}]` |
| DOCKERHUB_USERNAME | User of Docker Hub, kept as a CI secret. | no | github.com/thomiceli/opengist | release | .github/workflows/release.yml:80 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:80", "how": "secret"}]` |
| DOCKERHUB_TOKEN | Token of Docker Hub. | yes | github.com/thomiceli/opengist | release | .github/workflows/release.yml:81 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release.yml:81", "how": "secret"}]` |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/thomiceli/opengist | Web app | form | method="post" | Username and password of an account a person registers at /-/register; the first account is the administrator. | templates/pages/auth_form.html:22 | internal/auth/try_login.go:73 | `{"from": "registration", "env": [], "at": "internal/web/handlers/auth/password.go:87", "user": null}` | Gist creation, Gist edit, SSH key registration, Access token creation, Maintenance action run |  |
| github.com/thomiceli/opengist | Web app | form | method="post" | Username and password of an administrator the command admin create-user seeds. | templates/pages/auth_form.html:22 | internal/auth/try_login.go:73 | `{"from": "seed", "env": ["OPENGIST_ADMIN_PASSWORD"], "at": "internal/cli/admin.go:149", "user": "admin", "documented_in": "docs/administration/create-user.md:31"}` | Gist creation, Maintenance action run, Instance settings change, Invitation creation |  |
| github.com/thomiceli/opengist | Web app | form | /-/login | Account the tests register and sign in on a fresh database. | internal/web/test/server.go:162 | internal/auth/try_login.go:73 | `{"from": "fixture", "env": [], "at": "internal/web/test/server.go:158", "user": "thomas"}` | tests of github.com/thomiceli/opengist |  |
| github.com/thomiceli/opengist | Web app | form | method="post" | Username and password checked by the LDAP server, for a user without a local password; the account is created at the first login. | templates/pages/auth_form.html:22 | internal/auth/ldap/ldap.go:61 | `{"from": "external", "env": [], "at": "internal/auth/try_login.go:106"}` | Password login | LDAP directory |
| github.com/thomiceli/opengist | Web app | form | /mfa/totp/assertion | TOTP or recovery code, the second step of the form login for a user who turned it on. | templates/pages/mfa.html:30 | internal/web/handlers/auth/totp.go:125 | `{"from": "registration", "env": [], "at": "internal/web/handlers/auth/totp.go:84"}` | Multi-factor verification |  |
| github.com/thomiceli/opengist | Web app | certificate | /webauthn/${loginMethod} | Passkey (WebAuthn key pair) a signed-in user bound before; the closest of the listed methods. | public/ts/webauthn.ts:102 | internal/auth/webauthn/webauthn.go:89 | `{"from": "registration", "env": [], "at": "internal/web/handlers/auth/webauthn.go:59"}` | Passkey login |  |
| github.com/thomiceli/opengist | Web app | external provider | /oauth/github | Sign-in with a GitHub account, when the client id and secret are configured. | templates/pages/auth_form.html:62 | internal/auth/oauth/provider.go:57 | `{"from": "external", "env": [], "at": "internal/web/handlers/auth/oauth.go:253"}` | OAuth login, OAuth account registration, OAuth account linking | GitHub OAuth |
| github.com/thomiceli/opengist | Web app | external provider | /oauth/gitlab | Sign-in with an account of a GitLab instance, when the client id and secret are configured. | templates/pages/auth_form.html:65 | internal/auth/oauth/provider.go:57 | `{"from": "external", "env": [], "at": "internal/web/handlers/auth/oauth.go:253"}` | OAuth login, OAuth account registration, OAuth account linking | GitLab OAuth |
| github.com/thomiceli/opengist | Web app | external provider | /oauth/gitea | Sign-in with an account of a Gitea instance, when the client id and secret are configured. | templates/pages/auth_form.html:68 | internal/auth/oauth/provider.go:57 | `{"from": "external", "env": [], "at": "internal/web/handlers/auth/oauth.go:253"}` | OAuth login, OAuth account registration, OAuth account linking | Gitea |
| github.com/thomiceli/opengist | Web app | external provider | /oauth/openid-connect | Sign-in with an OpenID Connect provider, when the client id, the secret and the discovery address are configured. | templates/pages/auth_form.html:71 | internal/auth/oauth/provider.go:57 | `{"from": "external", "env": [], "at": "internal/web/handlers/auth/oauth.go:253"}` | OAuth login, OAuth account registration, OAuth account linking | OpenID Connect provider |
| github.com/thomiceli/opengist | Web app | external provider | mockoidc.Run() | OpenID Connect sign-in of the tests, against a mock provider they start. | internal/web/handlers/auth/oauth_test.go:39 | internal/auth/oauth/provider.go:57 | `{"from": "fixture", "env": [], "at": "internal/web/handlers/auth/oauth_test.go:57"}` | tests of github.com/thomiceli/opengist | OpenID Connect provider |
| github.com/thomiceli/opengist |  | token | "Bearer " | Personal access token of a user in the Authorization header of the REST API, with scopes and expiry. | internal/web/server/middlewares.go:595 | internal/web/server/middlewares.go:603 | `{"from": "registration", "env": [], "at": "internal/web/handlers/settings/access_token.go:50"}` | Gist creation through the API, Gist update through the API, Profile update through the API |  |
| github.com/thomiceli/opengist |  | token | "Token " | Personal access token in the Authorization header of a gist's own addresses, for a private gist or an instance that requires a login. | internal/web/server/middlewares.go:443 | internal/web/server/middlewares.go:449 | `{"from": "registration", "env": [], "at": "internal/web/handlers/settings/access_token.go:50"}` | Gist view, Raw file download |  |
| github.com/thomiceli/opengist |  | basic | Basic realm | Basic credentials of a Git client: the account's password, or an access token in its place. | internal/web/handlers/git/auth.go:50 | internal/web/handlers/git/auth.go:28 | `{"from": "registration", "env": [], "at": "internal/web/handlers/auth/password.go:87"}` | Git push over HTTP, Gist creation by Git push |  |
| github.com/thomiceli/opengist |  | certificate | PublicKeyCallback | SSH key pair whose public key a user registered; the closest of the listed methods. | internal/ssh/run.go:27 | internal/ssh/run.go:29 | `{"from": "registration", "env": [], "at": "internal/web/handlers/settings/sshkey.go:45"}` | Git push over SSH, Git clone over SSH, Git access through OpenSSH |  |
| github.com/thomiceli/opengist |  | token | ipcAuth | Token of the internal API, which the program derives from its own secret key; no person holds it. | internal/web/server/router.go:168 | internal/web/server/middlewares.go:644 | `{"from": "none", "env": ["OG_SECRET_KEY"], "at": "internal/ipc/ipc.go:40"}` | Git push over HTTP, Git access through OpenSSH |  |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| the table names access_tokens, totps, invitations, admin_settings, gist_init_queues and migration_versions are GORM's default naming of the struct names and are written nowhere in the project (users, gists, likes, ssh_keys, gist_topics and gist_languages are written in SQL, webauthn and action_lock by TableName) | GORM derives them when it runs; only a run against a database shows them |
| the arrow of Expired gists cleanup to Git repositories rests on GORM running the BeforeDelete hook of each gist of the slice passed to db.Delete(&gists) | it is GORM's behaviour for a slice, not a line of the project, and no test of the project covers it |
| the expiry a person types for an invitation is not read: the form sends expiresAt (templates/pages/admin_invitations.html:22) and the handler reads expiredAtUnix (internal/web/handlers/admin/admin.go:176), so the default of one week holds | no template and no script of the project writes a field expiredAtUnix; only the tests send it |
| an update through the API (PATCH /api/gists/:uuid), a checkbox toggle and a fork write no arrow to the search index | their handlers do not call AddInIndex (internal/web/handlers/api/v1/gist_edit.go:206, internal/web/handlers/gist/edit.go:54, internal/web/handlers/gist/fork.go:50) |
| deleting a user writes no arrow to the search index | User.BeforeDelete deletes the gists with SkipHooks (internal/db/user.go:92), so no gist leaves the index |
| the address and the name of the static-site repository that receives the docs site and the Helm repository | it is the CI secret STATIC_REPO; only the paths srv/opengist and srv/helm inside it are written |
| which reverse proxy, if any, sits in front of the server | nginx, Traefik, fail2ban and systemd appear only in docs/administration as guides; no configuration of the project binds to them |
| the arrow from an API client to the REST API is drawn from the actors Visitor and Signed-in user | the project has no client of its own API: no file of ROOT calls /api/gists or /api/user |
| the top-level folders scripts and .github and the Makefile are owned by no node but the whole system | tooling: build, watch and translation-check scripts and the CI workflows |
| internal/web/test and internal/git/test_funcs.go are owned by no node but the whole system | test harness used only by the Go tests |
| the built front-end assets (public/assets, public/.vite/manifest.json) that the binary embeds are not in the checkout | generated by the Vite build and ignored by git |

### Of the graph

| what | class |
| --- | --- |
| the environment variables OG_* are read by reflection over the struct tags of config.go (os.Getenv of the tag at internal/config/config.go:365): no line names a variable in a call | reflection |
| the routes of settings, admin panel, API, IPC and one gist are registered on sub-groups: the full path is the prefix of SubGroup plus the literal of the line; the prefixes "" of single and multi add nothing | route_prefix |
| a form posts with the method POST and reaches a PUT or DELETE route through the field _method, read before routing by methodFromForm (internal/web/server/form.go:28): the join needs the hidden field of the form | method_override |
| four forms have no action and post to the address of their page: auth_form.html:22 (login and registration), oauth_register.html:14, admin_invitations.html:13 | address_of_the_page |
| the addresses of the links are built by the Go templates from .c.ExternalUrl, a user name and a gist identifier (/{user}/{gist}), and the same address is matched by /:user/:gistname only by its shape | path_parameter |
| htmx boosts every link and form of the pages (hx-boost on body, templates/layouts/base.html:75): the request is the same, made by fetch and swapped into the body | framework_behaviour |
| links of pagination, of the sort menus (explore_users.html:33-36, all.html:90-93) and to anchors, 12 in all, are not joined: their address is a template value (.urlPage, .pagination) or the page itself | computed_address |
| navigation links are listed in routes and not repeated as actions; actions holds the forms, the script calls, the htmx requests and the links that start an operation | not_enumerated |
| the Git routes are eleven regular expressions tried inside GitHttp under /init/* and /:user/:gistname/*, only for a User-Agent that begins with git/; their callers are Git clients outside the project | external_caller |
| the REST API (26 routes under /api/gists, /api/user and /api/users, and /api/openapi.yaml) has no caller in the project | external_caller |
| the handlers of /assets/* and /metrics are anonymous functions: the route binds to the line | anonymous_handler |
| the Git hooks reach the server through a shell script written at run time into each repository (hookTemplate), so the call from git to opengist hook is in no source file but the template | generated_code |
| the OAuth requests (authorization page, token, user) are made inside goth; only GitLab and Gitea addresses are written in the project | library_call |
| the Vite manifest and the bundled assets are build output and not in the checkout; the templates name the entries by their source path (ts/main.ts) | generated_code |
| the Helm chart helm/opengist is not a module here: expected.json has no unit for it and its name, opengist, is the name of the npm package; it is in the packages of system.json | modelling |
| the routes of the VitePress site are files and the rewrites of docs/.vitepress/config.mts; the Markdown pages of the guides are not listed one by one | file_based_routing |
| the form that creates an invitation sends expiresAt, which no handler reads; the handler reads expiredAtUnix, which no form sends | unmatched_field |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| opengist | the front end has no test | no test file under public and no test script or runner in package.json | no_tests |
| opengist-docs | the docs site has no test | no test file under docs and no test script in docs/package.json | no_tests |
| github.com/thomiceli/opengist | no test drives the Web app in a browser | the handler tests call the server in process (internal/web/test/server.go:93); no browser driver is declared | no_ui_tests |
| opengist-docs | no test drives the Docs site in a browser | no test and no browser driver under docs | no_ui_tests |
| opengist | no debug command of the front end | none is declared, and the module runs in the browser: the Vite dev server is not the program to attach to | no_debug |
| opengist-docs | no debug command of the docs site | none is declared, and the pages run in the browser | no_debug |
| opengist | npm run dev and npm run preview name no port | package.json and public/vite.config.js set none; only the Makefile passes --port 16157 | port_not_declared |
| opengist-docs | npm run dev and npm run preview of the docs name no port | docs/package.json and docs/.vitepress/config.mts set none | port_not_declared |
| github.com/thomiceli/opengist | make fmt, make check_changes, make go_mod, make check-tr, make clean, make clean_docker, make update_js_deps, make update_go_deps and make package_webdist (Makefile), golangci-lint (.github/workflows/go.yml:29) and the image build and push of the release (.github/workflows/release.yml:84) | format, lint, checks, cleaning, dependency updates and release steps | other_kind |
|  | helm dependency update and helm package ./opengist of the Helm chart (.github/workflows/helm.yml:22 and 27), and the pushes of the docs and of the chart to the static-site repository | release steps; the chart is not a module of graph.json | other_kind |
|  | docker compose up -d (docs/installation/docker.md:12) runs a docker-compose.yml that a person writes from the documentation | no compose file is in the checkout | outside_repository |
| opengist-docs | the repository that receives the docs site and the Helm repository | it is the CI secret STATIC_REPO | outside_repository |
|  | a helm test command for the pod of helm/opengist/templates/tests/test-connection.yaml | no file writes it, and the pod names .Values.service.port, which helm/opengist/values.yaml does not define (the port is service.http.port) | not_established |
| github.com/thomiceli/opengist | the variables and secrets a Helm installation gives the server | deployment.env and deployment.envFromSecrets of the chart are free lists (helm/opengist/templates/deployment.yaml:72 and 75) and the Secret template was not opened | not_established |
| github.com/thomiceli/opengist | the variables of the container secrets file | docker/entrypoint.sh:6 sources /run/secrets/opengist_secrets, which lives outside the repository | not_established |
| github.com/thomiceli/opengist | passwords of the test databases at internal/web/test/server.go:263 and internal/web/test/server.go:265 | the addresses of the PostgreSQL and MySQL test databases are literals | secret_in_source |
| github.com/thomiceli/opengist | passwords of the CI database services at .github/workflows/go.yml:78 and .github/workflows/go.yml:80 | literals of the workflow, for throw-away containers | secret_in_source |
| github.com/thomiceli/opengist | the key of the flash cookies at internal/web/context/store.go:27 | a constant of the code, not a variable | secret_in_source |
| github.com/thomiceli/opengist | example passwords in docs/administration/create-user.md:24 and 40, docs/configuration/databases/mysql.md and docs/configuration/databases/postgresql.md | values written in the documentation as examples | secret_in_source |
| github.com/thomiceli/opengist | the password of the test account at internal/web/test/server.go:170 | the tests register an account with a literal password | secret_in_source |
| github.com/thomiceli/opengist | sign-in with GitHub, GitLab, Gitea, an OpenID Connect provider or an LDAP server needs an application or an account there | the providers check the identity; only OpenID Connect has a mock, in the tests | external_account_required |
| github.com/thomiceli/opengist | the start of each of the screens of system.json on its own | the screens have no start: they open with the Web app or the Docs site, the two interfaces that carry starts, debug and test entries | not_established |
