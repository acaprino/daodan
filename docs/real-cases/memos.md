# Memos (`memos`)

Written by `python tests/references/case_pages.py` from the references in `examples/memos/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/usememos/memos |
| commit | 509e41bd1a1b2882404ad804ce2f2954cfad236a |
| licence | MIT |
| why | Go back end and React TypeScript front end joined only by a buf module that generates Go and TypeScript Connect clients, and by a front-end build embedded into the Go binary |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 90 |
| flows | 51 |
| flow steps | 168 |
| modules | 3 |
| entry points | 273 |
| routes joined to callers | 114 |
| external calls | 34 |
| stores | 30 |
| declared commands | 29 |
| proposed commands | 2 |
| environment variables | 31 |
| of which secret | 4 |
| logins | 3 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Memos | altro |  |  |  | The self-hosted note-taking application: a Go server that serves the embedded React web app, the API and the files, on top of a database. | . | `[{"at": "cmd/memos/main.go:216", "has": "Memos %s started successfully"}]` |  |  |  |  |  |  |
| Web app | applicazione |  | Memos | Browser | The single-page React app the user opens in the browser: screens, memo editor and API client. | web | `[{"at": "web/index.html:22", "has": "src=\"/src/main.tsx\""}, {"at": "web/package.json:9", "has": "\"dev\": \"vite\""}]` |  |  |  |  |  |  |
| Server | servizio o API |  | Memos |  | The Go process: command line, HTTP server with the Connect and REST API, files, events, MCP and the embedded web app. | cmd/memos, server, core, internal, markdown, filter, provider, go.mod | `[{"at": "server/server.go:59", "has": "func NewServer("}, {"at": "server/server.go:86", "has": "mux.Handle(\"/healthz\""}]` | GET /healthz |  |  |  |  |  |
| Database | database |  | Memos | SQLite, Postgres, MySQL | The relational database behind the Store facade: three drivers (SQLite, MySQL, PostgreSQL), the schema and the migrations. | store | `[{"at": "store/db/db.go:20", "has": "sqlite.NewDB(profile)"}, {"at": "store/migration/sqlite/LATEST.sql:55", "has": "CREATE TABLE memo ("}]` |  |  |  |  |  |  |
| Protobuf definitions | altro |  | Memos |  | The buf module with the contracts of the public API and of the stored messages; the Go code, the REST gateway, the OpenAPI document and the TypeScript clients are generated from it. | proto/api, proto/store, proto/buf.yaml, proto/buf.gen.yaml, proto/buf.lock | `[{"at": "proto/buf.gen.yaml:17", "has": "buf.build/connectrpc/go"}, {"at": "proto/buf.gen.yaml:26", "has": "buf.build/bufbuild/es"}]` |  |  |  |  |  |  |
| CI and release | altro |  | Memos | GitHub Actions | The GitHub Actions workflows and the scripts that test, build, package and release: Docker image, binaries, installer. | .github/workflows, .github/actions, scripts | `[{"at": ".github/workflows/backend-tests.yml:1", "has": "name: Backend Tests"}, {"at": "scripts/Dockerfile:57", "has": "ENTRYPOINT [\"/usr/local/memos/entrypoint.sh\""}]` |  |  |  |  |  |  |
| Sign in | schermata |  | Web app | Browser | The sign-in page: form with username and password, buttons of the SSO providers, bot check; the /auth/admin variant is for the administrator. | web/src/pages/SignIn.tsx, web/src/pages/AdminSignIn.tsx, web/src/components/PasswordSignInForm.tsx, web/src/components/IdentityProviderButtons.tsx, web/src/components/ChallengeWidget.tsx, web/src/utils/sso.ts, web/src/utils/oauth.ts | `[{"at": "web/src/router/index.tsx:82", "has": "element: <SignIn />"}, {"at": "web/src/locales/it.json:107", "has": "\"sign-in\": \"Accedi\""}]` |  |  |  |  |  |  |
| Sign up | schermata |  | Web app | Browser | The page where a new account is registered. | web/src/pages/SignUp.tsx | `[{"at": "web/src/router/index.tsx:84", "has": "element: <SignUp />"}, {"at": "web/src/locales/it.json:109", "has": "\"sign-up\": \"Registrati\""}]` |  |  |  |  |  |  |
| SSO callback | schermata |  | Web app | Browser | The /auth/callback page the OAuth2 provider sends the browser back to: it consumes the state and completes the sign-in or links the identity. | web/src/pages/AuthCallback.tsx | `[{"at": "web/src/router/index.tsx:75", "has": "element: <AuthCallback />"}]` |  |  |  |  |  |  |
| Home | schermata |  | Web app | Browser | The list of memos with the editor on top: one's own (Home) or those of every readable author (Explore), also inside a space. | web/src/pages/Home.tsx, web/src/components/PagedMemoList, web/src/components/MemoView, web/src/components/MemoReactionListView, web/src/components/MemoFilters.tsx | `[{"at": "web/src/router/index.tsx:99", "has": "element: <HomeRoute />"}, {"at": "web/src/locales/it.json:79", "has": "\"home\": \"Home\""}]` |  |  |  |  |  |  |
| Memo detail | schermata |  | Web app | Browser | The page of one memo, also opened from a share link: content, comments, relations and the share panel. | web/src/pages/MemoDetail.tsx, web/src/components/MemoDetailSidebar, web/src/components/MemoCommentSection.tsx | `[{"at": "web/src/router/index.tsx:120", "has": "path: \"memos/:uid\""}]` |  |  |  |  |  |  |
| Calendar | schermata |  | Web app | Browser | The memos of a month and of a day on a calendar grid. | web/src/pages/Calendar.tsx, web/src/components/CalendarView | `[{"at": "web/src/router/index.tsx:106", "has": "element: <Calendar />"}, {"at": "web/src/locales/it.json:54", "has": "\"calendar\": \"Calendario\""}]` |  |  |  |  |  |  |
| Map | schermata |  | Web app | Browser | The memos that have a location on a map, and the location picker of the editor. | web/src/pages/Map.tsx, web/src/components/MapView, web/src/components/map | `[{"at": "web/src/router/index.tsx:124", "has": "element: <MemoMap />"}, {"at": "web/src/locales/it.json:87", "has": "\"map\": \"Mappa\""}]` |  |  |  |  |  |  |
| Attachments | schermata |  | Web app | Browser | The user's attachment library: media, audio, documents and unlinked uploads. | web/src/pages/Attachments.tsx, web/src/components/AttachmentLibrary | `[{"at": "web/src/router/index.tsx:153", "has": "element: <Attachments />"}, {"at": "web/src/locales/it.json:50", "has": "\"attachments\": \"Allegati\""}]` |  |  |  |  |  |  |
| Inbox | schermata |  | Web app | Browser | The user's inbox: comments, mentions and space invitations. | web/src/pages/Inboxes.tsx, web/src/components/Inbox | `[{"at": "web/src/router/index.tsx:154", "has": "element: <Inboxes />"}, {"at": "web/src/locales/it.json:81", "has": "\"inbox\": \"Notifiche\""}]` |  |  |  |  |  |  |
| Archived | schermata |  | Web app | Browser | The list of archived memos. | web/src/pages/Archived.tsx | `[{"at": "web/src/router/index.tsx:111", "has": "element: <Archived />"}, {"at": "web/src/locales/it.json:49", "has": "\"archived\": \"Archiviati\""}]` |  |  |  |  |  |  |
| Views | schermata |  | Web app | Browser | The user's saved views: filters with a name and an icon. | web/src/pages/MemoViews.tsx | `[{"at": "web/src/router/index.tsx:114", "has": "element: <MemoViews />"}, {"at": "web/src/locales/it.json:122", "has": "\"views\": \"Viste\""}]` |  |  |  |  |  |  |
| Settings | schermata |  | Web app | Browser | The settings sections: account, spaces, access tokens, preferences, webhooks, export and, for the administrator, members, instance, storage, notifications, SSO, AI, usage limits and configuration. | web/src/pages/Setting.tsx, web/src/components/Settings, web/src/components/CreateAccessTokenDialog.tsx, web/src/components/CreateIdentityProviderDialog.tsx, web/src/components/CreateUserDialog.tsx, web/src/components/CreateWebhookDialog.tsx, web/src/lib/memo-export.ts | `[{"at": "web/src/router/index.tsx:155", "has": "element: <Setting />"}, {"at": "web/src/locales/it.json:105", "has": "\"settings\": \"Impostazioni\""}]` |  |  |  |  |  |  |
| About | schermata |  | Web app | Browser | The page with the version, the commit and the links of the project. | web/src/pages/About.tsx | `[{"at": "web/src/router/index.tsx:102", "has": "element: <About />"}, {"at": "web/src/locales/it.json:44", "has": "\"about\": \"Informazioni\""}]` |  |  |  |  |  |  |
| Memo editor | funzionalità |  | Web app |  | The component that shows, edits and composes a memo: Markdown text, attachments, relations, location, audio transcription. | web/src/components/MemoEditor | `[{"at": "web/src/components/MemoEditor/edit/EditSession.tsx:321", "has": "const handleSave = useMemoSave({"}]` |  |  |  |  |  |  |
| API client | funzionalità |  | Web app |  | The data layer of the app: the generated Connect clients, the token state, the React Query hooks and the contexts that use them. | web/src/connect.ts, web/src/auth-state.ts, web/src/hooks, web/src/contexts, web/src/lib/query-client.ts | `[{"at": "web/src/connect.ts:197", "has": "createClient(MemoService, transport)"}]` |  |  |  |  |  |  |
| Live refresh | funzionalità |  | API client |  | The hook that keeps the server's event stream open and invalidates the cached lists when a memo or a space changes. | web/src/hooks/useLiveMemoRefresh.ts | `[{"at": "web/src/hooks/useLiveMemoRefresh.ts:402", "has": "fetch(\"/api/sse\""}, {"at": "web/src/main.tsx:49", "has": "useLiveMemoRefresh();"}]` |  |  |  |  |  |  |
| Command line | funzionalità |  | Server |  | The memos command (Cobra and Viper): reads options and MEMOS_* variables, builds the instance profile and starts the server. | cmd/memos/main.go, cmd/memos/log.go, internal/profile, internal/version | `[{"at": "cmd/memos/main.go:119", "has": "func runServer() error"}]` |  |  |  |  |  |  |
| Memo API | servizio o API |  | Server |  | MemoService: memos, comments, a memo's attachments and relations, reactions, share links. | server/api/memo_service.go, server/api/memo_service_comments.go, server/api/memo_service_converter.go, server/api/memo_service_query.go, server/api/memo_attachment_service.go, server/api/memo_relation_service.go, server/api/memo_share_service.go, server/api/reaction_service.go, server/api/memo_create_helpers.go, server/api/memo_update_helpers.go, server/api/memo_mention_helpers.go, server/api/memo_batch_helpers.go, server/api/memo_access.go, core/access | `[{"at": "server/api/memo_service.go:25", "has": "func (s *APIService) CreateMemo"}, {"at": "server/api/connect_handler.go:41", "has": "apiconnect.NewMemoServiceHandler"}]` | POST /memos.api.MemoService/ListMemos, POST /memos.api.MemoService/GetMemo, POST /memos.api.MemoService/CreateMemo, POST /memos.api.MemoService/UpdateMemo, POST /memos.api.MemoService/DeleteMemo, POST /memos.api.MemoService/ListMemoAttachments, POST /memos.api.MemoService/SetMemoAttachments, POST /memos.api.MemoService/ListMemoRelations, POST /memos.api.MemoService/SetMemoRelations, POST /memos.api.MemoService/ListMemoComments, POST /memos.api.MemoService/CreateMemoComment, POST /memos.api.MemoService/ListMemoReactions, POST /memos.api.MemoService/DeleteMemoReaction, POST /memos.api.MemoService/UpsertMemoReaction, POST /memos.api.MemoService/ListMemoShares, POST /memos.api.MemoService/CreateMemoShare, POST /memos.api.MemoService/DeleteMemoShare, POST /memos.api.MemoService/GetSharedMemo, GET /api/memos, GET /api/{name=memos/*}, POST /api/memos, PATCH /api/{memo.name=memos/*}, DELETE /api/{name=memos/*}, GET /api/{parent=memos/*}/attachments, PATCH /api/{name=memos/*}/attachments, GET /api/{parent=memos/*}/relations, PATCH /api/{name=memos/*}/relations, GET /api/{parent=memos/*}/comments, POST /api/{parent=memos/*}/comments, GET /api/{parent=memos/*}/reactions, DELETE /api/{name=memos/*/reactions/*}, POST /api/{parent=memos/*}/reactions, GET /api/{parent=memos/*}/shares, POST /api/{parent=memos/*}/shares, DELETE /api/{name=memos/*/shares/*}, GET /api/shares/{share_token}/memo |  |  |  |  |  |
| User API | servizio o API |  | Server |  | UserService: users, settings, statistics, saved views, notifications, webhooks, linked identities, personal access tokens. | server/api/user_service.go, server/api/user_service_access_tokens.go, server/api/user_service_identities.go, server/api/user_service_memo_views.go, server/api/user_service_notifications.go, server/api/user_service_settings.go, server/api/user_service_stats.go, server/api/user_service_usage.go, server/api/user_service_webhooks.go, server/api/user_service_converters.go, server/api/user_service_filter.go, core/user | `[{"at": "server/api/user_service.go:202", "has": "func (s *APIService) CreateUser"}, {"at": "server/api/connect_handler.go:40", "has": "apiconnect.NewUserServiceHandler"}]` | POST /memos.api.UserService/ListUsers, POST /memos.api.UserService/GetUser, POST /memos.api.UserService/BatchGetUsers, POST /memos.api.UserService/CreateUser, POST /memos.api.UserService/UpdateUser, POST /memos.api.UserService/DeleteUser, POST /memos.api.UserService/ListUserSettings, POST /memos.api.UserService/GetUserSetting, POST /memos.api.UserService/UpdateUserSetting, POST /memos.api.UserService/ListUserStats, POST /memos.api.UserService/GetUserStats, POST /memos.api.UserService/GetUserUsage, POST /memos.api.UserService/ListMemoViews, POST /memos.api.UserService/GetMemoView, POST /memos.api.UserService/CreateMemoView, POST /memos.api.UserService/UpdateMemoView, POST /memos.api.UserService/DeleteMemoView, POST /memos.api.UserService/ListUserNotifications, POST /memos.api.UserService/UpdateUserNotification, POST /memos.api.UserService/DeleteUserNotification, POST /memos.api.UserService/ListUserWebhooks, POST /memos.api.UserService/CreateUserWebhook, POST /memos.api.UserService/UpdateUserWebhook, POST /memos.api.UserService/DeleteUserWebhook, POST /memos.api.UserService/GetUserWebhookSigningSecret, POST /memos.api.UserService/ListLinkedIdentities, POST /memos.api.UserService/GetLinkedIdentity, POST /memos.api.UserService/CreateLinkedIdentity, POST /memos.api.UserService/DeleteLinkedIdentity, POST /memos.api.UserService/ListPersonalAccessTokens, POST /memos.api.UserService/CreatePersonalAccessToken, POST /memos.api.UserService/DeletePersonalAccessToken, GET /api/users, GET /api/{name=users/*}, POST /api/users:batchGet, POST /api/users, PATCH /api/{user.name=users/*}, DELETE /api/{name=users/*}, GET /api/{parent=users/*}/settings, GET /api/{name=users/*/settings/*}, PATCH /api/{user_setting.name=users/*/settings/*}, GET /api/{parent=users/*}/stats, GET /api/{name=users/*}:getStats, GET /api/{name=users/*/usage}, GET /api/{parent=users/*}/views, GET /api/{name=users/*/views/*}, POST /api/{parent=users/*}/views, PATCH /api/{memo_view.name=users/*/views/*}, DELETE /api/{name=users/*/views/*}, GET /api/{parent=users/*}/notifications, PATCH /api/{notification.name=users/*/notifications/*}, DELETE /api/{name=users/*/notifications/*}, GET /api/{parent=users/*}/webhooks, POST /api/{parent=users/*}/webhooks, PATCH /api/{webhook.name=users/*/webhooks/*}, DELETE /api/{name=users/*/webhooks/*}, GET /api/{name=users/*/webhooks/*}:getSigningSecret, GET /api/{parent=users/*}/linkedIdentities, GET /api/{name=users/*/linkedIdentities/*}, POST /api/{parent=users/*}/linkedIdentities, DELETE /api/{name=users/*/linkedIdentities/*}, GET /api/{parent=users/*}/personalAccessTokens, POST /api/{parent=users/*}/personalAccessTokens, DELETE /api/{name=users/*/personalAccessTokens/*} |  |  |  |  |  |
| Auth API | servizio o API |  | Server |  | AuthService: sign-in with a password or SSO, token refresh, current user, sign-out. | server/api/auth_service.go, server/api/auth_service_session.go, server/api/auth_service_sso.go, server/api/sso_username.go | `[{"at": "server/api/auth_service.go:53", "has": "func (s *APIService) SignIn"}, {"at": "server/api/connect_handler.go:39", "has": "apiconnect.NewAuthServiceHandler"}]` | POST /memos.api.AuthService/SignIn, POST /memos.api.AuthService/RefreshToken, POST /memos.api.AuthService/GetCurrentUser, POST /memos.api.AuthService/SignOut, POST /api/auth/signin, POST /api/auth/refresh, GET /api/auth/me, POST /api/auth/signout |  |  |  |  |  |
| Instance API | servizio o API |  | Server |  | InstanceService: instance profile, settings, e-mail test, statistics and status of the declarative configuration. | server/api/instance_service.go, server/api/instance_service_configuration.go, server/api/instance_service_converters.go, server/api/instance_service_usage_limits.go, server/api/instance_service_validation.go, server/api/instance_stats.go, core/instancesetting | `[{"at": "server/api/instance_service.go:43", "has": "func (s *APIService) GetInstanceProfile"}, {"at": "server/api/connect_handler.go:38", "has": "apiconnect.NewInstanceServiceHandler"}]` | POST /memos.api.InstanceService/GetInstanceProfile, POST /memos.api.InstanceService/GetInstanceSetting, POST /memos.api.InstanceService/BatchGetInstanceSettings, POST /memos.api.InstanceService/UpdateInstanceSetting, POST /memos.api.InstanceService/TestInstanceEmailSetting, POST /memos.api.InstanceService/GetInstanceStats, POST /memos.api.InstanceService/GetConfigurationStatus, GET /api/instance/profile, GET /api/{name=instance/settings/*}, POST /api/instance/settings:batchGet, PATCH /api/{instance_setting.name=instance/settings/*}, POST /api/instance/settings/notification:testEmail, GET /api/instance/stats, GET /api/instance/configuration |  |  |  |  |  |
| Space API | servizio o API |  | Server |  | SpaceService: shared spaces, members and invitations. | server/api/space_service.go, server/api/space_service_converters.go, server/api/space_service_notifications.go | `[{"at": "server/api/space_service.go:87", "has": "func (s *APIService) CreateSpace"}, {"at": "server/api/connect_handler.go:42", "has": "apiconnect.NewSpaceServiceHandler"}]` | POST /memos.api.SpaceService/ListSpaces, POST /memos.api.SpaceService/GetSpace, POST /memos.api.SpaceService/CreateSpace, POST /memos.api.SpaceService/UpdateSpace, POST /memos.api.SpaceService/DeleteSpace, POST /memos.api.SpaceService/ListSpaceMembers, POST /memos.api.SpaceService/GetSpaceMember, POST /memos.api.SpaceService/UpdateSpaceMember, POST /memos.api.SpaceService/DeleteSpaceMember, POST /memos.api.SpaceService/ListSpaceInvitations, POST /memos.api.SpaceService/ListUserSpaceInvitations, POST /memos.api.SpaceService/GetSpaceInvitation, POST /memos.api.SpaceService/CreateSpaceInvitation, POST /memos.api.SpaceService/DeleteSpaceInvitation, POST /memos.api.SpaceService/AcceptSpaceInvitation, POST /memos.api.SpaceService/DeclineSpaceInvitation, GET /api/spaces, GET /api/{name=spaces/*}, POST /api/spaces, PATCH /api/{space.name=spaces/*}, DELETE /api/{name=spaces/*}, GET /api/{parent=spaces/*}/members, GET /api/{name=spaces/*/members/*}, PATCH /api/{space_member.name=spaces/*/members/*}, DELETE /api/{name=spaces/*/members/*}, GET /api/{parent=spaces/*}/invitations, GET /api/{parent=users/*}/spaceInvitations, GET /api/{name=spaces/*/invitations/*}, POST /api/{parent=spaces/*}/invitations, DELETE /api/{name=spaces/*/invitations/*}, POST /api/{name=spaces/*/invitations/*}:accept, POST /api/{name=spaces/*/invitations/*}:decline |  |  |  |  |  |
| Attachment API | servizio o API |  | Server |  | AttachmentService: list, creation in one call or in chunks, update and deletion of attachments. | server/api/attachment_service.go, server/api/attachment_upload.go, server/api/attachment_service_image.go, server/api/attachment_service_replace.go, server/api/attachment_media_metadata.go, server/api/attachment_motion.go | `[{"at": "server/api/attachment_service.go:163", "has": "func (s *APIService) CreateAttachment"}, {"at": "server/api/connect_handler.go:43", "has": "apiconnect.NewAttachmentServiceHandler"}]` | POST /memos.api.AttachmentService/ListAttachments, POST /memos.api.AttachmentService/GetAttachment, POST /memos.api.AttachmentService/CreateAttachment, POST /memos.api.AttachmentService/UpdateAttachment, POST /memos.api.AttachmentService/DeleteAttachment, POST /memos.api.AttachmentService/BatchDeleteAttachments, POST /memos.api.AttachmentService/UploadAttachment, GET /api/attachments, GET /api/{name=attachments/*}, POST /api/attachments, PATCH /api/{attachment.name=attachments/*}, DELETE /api/{name=attachments/*}, POST /api/attachments:batchDelete, POST /api/attachments:upload |  |  |  |  |  |
| Transcription API | servizio o API |  | Server |  | AIService: transcribes an audio with the AI provider the administrator configured. | server/api/ai_service.go, provider/ai | `[{"at": "server/api/ai_service.go:49", "has": "func (s *APIService) Transcribe"}, {"at": "server/api/connect_handler.go:44", "has": "apiconnect.NewAIServiceHandler"}]` | POST /memos.api.AIService/Transcribe, POST /api/ai:transcribe |  |  |  |  |  |
| Identity provider API | servizio o API |  | Server |  | IdentityProviderService: the SSO providers configured for the instance. | server/api/idp_service.go, core/identityprovider, provider/idp | `[{"at": "server/api/idp_service.go:19", "has": "func (s *APIService) CreateIdentityProvider"}, {"at": "server/api/connect_handler.go:45", "has": "apiconnect.NewIdentityProviderServiceHandler"}]` | POST /memos.api.IdentityProviderService/ListIdentityProviders, POST /memos.api.IdentityProviderService/GetIdentityProvider, POST /memos.api.IdentityProviderService/CreateIdentityProvider, POST /memos.api.IdentityProviderService/UpdateIdentityProvider, POST /memos.api.IdentityProviderService/DeleteIdentityProvider, GET /api/identity-providers, GET /api/{name=identity-providers/*}, POST /api/identity-providers, PATCH /api/{identity_provider.name=identity-providers/*}, DELETE /api/{name=identity-providers/*} |  |  |  |  |  |
| Live events | servizio o API |  | Server |  | The SSE stream /api/sse and its hub: it tells the connected clients when a memo or a space changes. | server/api/sse_handler.go, server/api/sse_hub.go | `[{"at": "server/api/sse_handler.go:24", "has": "mux.Handle(\"/api/sse\""}]` | GET /api/sse |  |  |  |  |  |
| File server | servizio o API |  | Server |  | The /file routes: attachment content with thumbnails, byte ranges and motion-photo clips, user avatars. | server/fileserver | `[{"at": "server/fileserver/fileserver.go:139", "has": "mux.Handle(\"/file/attachments/{uid}\""}]` | GET /file/attachments/{uid}, GET /file/attachments/{uid}/{filename}, GET /file/users/{identifier}/avatar |  |  |  |  |  |
| MCP server | servizio o API |  | Server |  | The Model Context Protocol endpoint /mcp: it offers the operations of the generated OpenAPI document as tools and runs them by calling the REST routes inside the process. | server/mcp, proto/openapi_embed.go | `[{"at": "server/mcp/service.go:153", "has": "mux.HandleFunc(\"/mcp\""}, {"at": "proto/openapi_embed.go:5", "has": "//go:embed gen/openapi.yaml"}]` | * /mcp |  |  |  |  |  |
| Web app serving | servizio o API |  | Server |  | Serves the files of the web app embedded in the binary, falling back to index.html for the app's routes, plus robots.txt and sitemap.xml. | server/frontend | `[{"at": "server/frontend/frontend.go:20", "has": "//go:embed dist/*"}, {"at": "server/frontend/frontend.go:44", "has": "mux.Handle(\"/\", s.Handler(fallback))"}]` | * /, GET /robots.txt, GET /sitemap.xml |  |  |  |  |  |
| Authentication | autenticazione |  | Server |  | JWT access tokens, refresh tokens and personal tokens; the interceptor and the list of public procedures that decide who may call. | server/auth, server/api/authz.go, server/api/acl_config.go, server/api/connect_interceptors.go | `[{"at": "server/auth/authenticator.go:243", "has": "func (a *Authenticator) Authenticate("}, {"at": "server/api/connect_interceptors.go:223", "has": "in.authorizer.Authenticate(ctx, authHeader)"}]` |  |  |  |  |  |  |
| Rate limiting | funzionalità |  | Server |  | The in-memory rate limits per caller and per scope, and the bot check on sign-in and sign-up. | internal/ratelimit, server/api/ratelimit.go | `[{"at": "server/api/api.go:293", "has": "ratelimit.NewMemoryLimiter(ratelimit.DefaultPolicy())"}]` |  |  |  |  |  |  |
| Attachment storage | funzionalità |  | Server |  | Saves and reads back the content of an attachment in the storage the instance chose: data directory, S3 or a database column. | server/api/attachment_service_storage.go, provider/storage | `[{"at": "server/api/attachment_service_storage.go:69", "has": "func saveAttachmentContent("}, {"at": "provider/storage/driver.go:45", "has": "s3.NewDriver(ctx, configuredStorage.GetS3Config())"}]` |  |  |  |  |  |  |
| Outgoing webhooks | funzionalità |  | Server |  | Sends the events of a user's memos, signed, to the addresses that user registered, with protection of private networks. | internal/webhook, server/api/memo_service_webhooks.go | `[{"at": "internal/webhook/webhook.go:205", "has": "func PostAsync("}, {"at": "server/api/memo_service_webhooks.go:100", "has": "webhook.PostAsync("}]` |  |  |  |  |  |  |
| Email notifications | funzionalità |  | Server |  | Writes the notification into the inbox and, if the instance has e-mail configured, composes the message and sends it through SMTP. | core/notification, internal/email, server/api/notification_email.go | `[{"at": "core/notification/email.go:40", "has": "func (d *EmailDispatcher) DispatchInboxEmail"}, {"at": "server/api/notification_email.go:22", "has": "dispatcher.DispatchInboxEmail(ctx, inbox)"}]` |  |  |  |  |  |  |
| Link preview | funzionalità |  | Server |  | Downloads the page of a link and extracts its title, description and image, with a cache and a block on internal addresses. | internal/linkmeta, server/api/memo_service_link_metadata.go | `[{"at": "internal/linkmeta/html_meta.go:190", "has": "func (f *HTMLMetaFetcher) Get("}, {"at": "server/api/memo_service_link_metadata.go:66", "has": "s.linkMetadataFetcher.Get(ctx, url)"}]` | POST /memos.api.MemoService/GetLinkMetadata, POST /memos.api.MemoService/BatchGetLinkMetadata, GET /api/memos/-/linkMetadata, POST /api/memos/-/linkMetadata:batchGet |  |  |  |  |  |
| Memo export and import | funzionalità |  | Server |  | Writes the zip archive of a user's memos and reads it back to import it, with a chunked upload and a plan of the conflicts. | core/memoexport, server/api/user_service_memo_export.go, server/api/user_service_memo_import.go, server/api/user_service_memo_transfer.go, server/fileserver/memo_export.go | `[{"at": "server/fileserver/memo_export.go:22", "has": "memoExportRoute = \"/file/users/{identifier}/export\""}, {"at": "server/api/user_service_memo_export.go:51", "has": "memoexport.NewWriter(w, exportTime)"}]` | GET /file/users/{identifier}/export, POST /memos.api.UserService/ImportMemos, POST /api/{name=users/*}:importMemos |  |  |  |  |  |
| Declarative configuration | funzionalità |  | Server |  | Reads the JSON files of a directory and applies them to the instance in one transaction (settings, identity providers, users); the memos config command validates, plans and applies it and shows its state. | core/configuration, cmd/memos/config.go | `[{"at": "core/configuration/apply.go:38", "has": "func Apply("}, {"at": "cmd/memos/config.go:61", "has": "configApplyCmd = &cobra.Command{"}]` |  |  |  |  |  |  |
| Database migration | funzionalità |  | Server |  | At start it brings the schema to the current version: the whole schema on an empty database, incremental migrations otherwise; in demo mode it loads the sample data. | store/migrator.go, store/schema_version.go, store/migration, store/seed | `[{"at": "store/migrator.go:98", "has": "func (s *Store) Migrate("}, {"at": "store/migrator.go:45", "has": "//go:embed migration"}]` |  |  |  |  |  |  |
| Markdown engine | funzionalità |  | Server |  | The Markdown parser with the Memos extensions (tags, mentions): it extracts a memo's derived data from its text. | markdown | `[{"at": "markdown/markdown.go:94", "has": "func NewService("}, {"at": "server/api/api.go:101", "has": "markdown.NewService("}]` |  |  |  |  |  |  |
| Memo filters | funzionalità |  | Server |  | The compiler of CEL filters: from the search expression to the SQL conditions of each driver. | filter, server/api/memo_service_filter.go | `[{"at": "store/db/sqlite/memo.go:125", "has": "filter.AppendConditions("}]` |  |  |  |  |  |  |
| Memo payload rebuild | funzionalità |  | Server |  | The startup job that recomputes the derived data of the memos (tags, properties) when the payload version changes. | core/memopayload | `[{"at": "core/memopayload/runner.go:47", "has": "func (r *Runner) Backfill("}, {"at": "server/server.go:172", "has": "memopayload.NewRunner("}]` |  |  |  |  |  |  |
| Expired upload cleanup | lavoro a orario |  | Server |  | Every minute it drops the expired upload sessions and their temporary files left in the data directory. | server/api/upload_session.go | `[{"at": "server/api/upload_session.go:108", "has": "time.NewTicker(time.Minute)"}]` |  |  |  |  |  |  |
| Cache cleanup | lavoro a orario |  | Database |  | At intervals it drops the expired entries of the in-memory caches of settings and users. | store/cache | `[{"at": "store/cache/cache.go:222", "has": "time.NewTicker(c.config.CleanupInterval)"}]` |  |  |  |  |  |  |
| Memo | entità |  | Database | Database | A note or a comment: Markdown text, visibility, status, space, derived data. | store/memo.go, store:database/memo | `[{"at": "store/migration/sqlite/LATEST.sql:55", "has": "CREATE TABLE memo ("}]` |  |  |  |  |  |  |
| Memo relation | entità |  | Database | Database | The link between two memos: reference or comment. | store/memo_relation.go, store:database/memo_relation | `[{"at": "store/migration/sqlite/LATEST.sql:73", "has": "CREATE TABLE memo_relation ("}]` |  |  |  |  |  |  |
| Attachment | entità |  | Database | Database | An uploaded file: name, type, size, the memo it is linked to and where its content is. | store/attachment.go, store:database/attachment | `[{"at": "store/migration/sqlite/LATEST.sql:84", "has": "CREATE TABLE attachment ("}]` |  |  |  |  |  |  |
| User account | entità |  | Database | Database | A user of the instance: username, role, e-mail, password hash, avatar. | store/user.go, store:database/user | `[{"at": "store/migration/sqlite/LATEST.sql:10", "has": "CREATE TABLE user ("}]` |  |  |  |  |  |  |
| User setting | entità |  | Database | Database | The settings per user and key: preferences, refresh tokens, personal tokens, webhooks, saved views. | store/user_setting.go, store:database/user_setting | `[{"at": "store/migration/sqlite/LATEST.sql:27", "has": "CREATE TABLE user_setting ("}, {"at": "store/user_setting.go:169", "has": "func (s *Store) AddUserRefreshToken("}]` |  |  |  |  |  |  |
| Space | entità |  | Database | Database | A shared space in which several users keep memos. | store/space.go, store:database/space | `[{"at": "store/migration/sqlite/LATEST.sql:35", "has": "CREATE TABLE space ("}]` |  |  |  |  |  |  |
| Space member | entità |  | Database | Database | A user's membership of a space, with role and status: a pending invitation is also a row of this table. | store/space.go::SpaceMember, store:database/space_member | `[{"at": "store/migration/sqlite/LATEST.sql:44", "has": "CREATE TABLE space_member ("}, {"at": "store/db/sqlite/space.go:52", "has": "INSERT INTO space_member (space_id, user_id, status, role)"}]` |  |  |  |  |  |  |
| Reaction | entità |  | Database | Database | The emoji with which a user reacts to a memo. | store/reaction.go, store:database/reaction | `[{"at": "store/migration/sqlite/LATEST.sql:123", "has": "CREATE TABLE reaction ("}]` |  |  |  |  |  |  |
| Memo share | entità |  | Database | Database | A share link of a memo, with its token and its expiry. | store/memo_share.go, store:database/memo_share | `[{"at": "store/migration/sqlite/LATEST.sql:133", "has": "CREATE TABLE memo_share ("}]` |  |  |  |  |  |  |
| Notification | entità |  | Database | Database | A message in a user's inbox: comment, mention, space invitation. | store/inbox.go, store:database/inbox | `[{"at": "store/migration/sqlite/LATEST.sql:113", "has": "CREATE TABLE inbox ("}]` |  |  |  |  |  |  |
| Identity provider | entità |  | Database | Database | An SSO provider configured for the instance, with its OAuth2 configuration. | store/idp.go, store:database/idp | `[{"at": "store/migration/sqlite/LATEST.sql:103", "has": "CREATE TABLE idp ("}]` |  |  |  |  |  |  |
| Linked identity | entità |  | Database | Database | The link between a user and their identity at an SSO provider. | store/user_identity.go, store:database/user_identity | `[{"at": "store/migration/sqlite/LATEST.sql:146", "has": "CREATE TABLE user_identity ("}]` |  |  |  |  |  |  |
| Instance setting | entità |  | Database | Database | The settings of the instance by key: general, access, storage, notifications, AI, usage limits, configuration state. | store/instance_setting.go, store:database/system_setting | `[{"at": "store/migration/sqlite/LATEST.sql:2", "has": "CREATE TABLE system_setting ("}]` |  |  |  |  |  |  |
| User | attore | external |  |  | Someone who has an account and is signed in: writes, searches and shares memos. |  | `[{"at": "web/src/router/index.tsx:109", "has": "element: <RequireAuthRoute />"}]` |  | web/src/router/index.tsx:109 |  |  |  |  |
| Visitor | attore | external |  |  | Someone who is not signed in: sees Explore, the public memos and those opened from a share link, if the instance allows it. |  | `[{"at": "web/src/router/index.tsx:41", "has": "pathname: ROUTES.EXPLORE"}, {"at": "server/api/acl_config.go:11", "has": "var PublicMethods"}]` |  | web/src/router/index.tsx:41, server/api/acl_config.go:11 |  |  |  |  |
| Administrator | attore | external |  |  | The user with the administrator role of the instance: members, settings, storage, SSO, AI, configuration. |  | `[{"at": "web/src/components/AppSidebar/AppSidebar.tsx:223", "has": "isHost && <SidebarSection label={t(\"common.admin\")}>"}]` |  | web/src/components/AppSidebar/AppSidebar.tsx:223 |  |  |  |  |
| Browser | dispositivo | external |  |  | The browser the web app runs in. |  | `[{"at": "web/index.html:22", "has": "<script type=\"module\" src=\"/src/main.tsx\">"}]` |  | web/index.html, web/vite.config.mts |  |  |  |  |
| MCP client | servizio o API | external |  |  | An assistant or a program of others that speaks the Model Context Protocol with the server. |  | `[{"at": "server/mcp/service.go:77", "has": "sdkmcp.NewStreamableHTTPHandler("}]` |  | server/mcp/service.go:77, server/mcp/service.go:153 | piattaforma di integrazione | AI assistant that reads and writes memos on behalf of a user | MCP calls over HTTP to the /mcp endpoint, with a token of the user |  |
| SQLite | database | external |  | Data directory | The default engine: a file in the data directory. |  | `[{"at": "store/db/sqlite/sqlite.go:61", "has": "sql.Open(\"sqlite\", profile.DSN"}, {"at": "internal/profile/profile.go:119", "has": "memos_%s.db"}]` |  | store/db/sqlite/sqlite.go:61, go.mod:48 | provider | default database engine | file memos_<mode>.db in the data directory, through database/sql | sqlite |
| Postgres | database | external |  |  | The PostgreSQL server the instance uses when the chosen driver is postgres. |  | `[{"at": "store/db/postgres/postgres.go:27", "has": "sql.Open(\"postgres\", profile.DSN)"}]` |  | store/db/postgres/postgres.go:27, go.mod:21 | provider | alternative database engine | database/sql connection with the DSN given at start (postgres driver) | postgresql |
| MySQL | database | external |  |  | The MySQL server the instance uses when the chosen driver is mysql. |  | `[{"at": "store/db/mysql/mysql.go:35", "has": "sql.Open(\"mysql\", dsn)"}]` |  | store/db/mysql/mysql.go:35, go.mod:14 | provider | alternative database engine | database/sql connection with the DSN given at start (mysql driver) | mysql |
| AWS S3 | servizio o API | external |  |  | The S3 bucket, or a compatible one, in which the instance can keep the content of the attachments. |  | `[{"at": "provider/storage/s3/s3.go:78", "has": "s3.NewFromConfig(cfg"}]` |  | provider/storage/s3/s3.go:78, provider/storage/driver.go:45 | provider | object storage of the attachment content | S3 API calls (also to a compatible service) with the endpoint, bucket and keys of the instance settings | aws.s3 |
| OpenAI | servizio o API | external |  |  | The OpenAI API, or a compatible one, used to transcribe an audio. |  | `[{"at": "provider/ai/stt/openai/openai.go:71", "has": "t.client.Audio.Transcriptions.New(ctx, params)"}]` |  | provider/ai/stt/openai/openai.go:20, provider/ai/stt/openai/openai.go:71 | provider | audio transcription | API calls with the key and the endpoint of the instance AI settings | openai |
| Gemini AI | servizio o API | external |  |  | The Gemini API used to get the text out of an audio. |  | `[{"at": "provider/ai/audiollm/gemini/gemini.go:120", "has": "m.client.Models.GenerateContent("}]` |  | provider/ai/audiollm/gemini/gemini.go:22, provider/ai/audiollm/gemini/gemini.go:120 | provider | audio transcription with a multimodal model | API calls with the key and the endpoint of the instance AI settings | geminiai |
| OAuth2 provider | autenticazione | external |  |  | Any OAuth2 identity provider the administrator configures; the app offers the templates of GitHub, GitLab and Google. |  | `[{"at": "provider/idp/oauth2/oauth2.go:68", "has": "conf.Exchange(ctx, code, opts...)"}]` |  | provider/idp/oauth2/oauth2.go:68, web/src/utils/sso.ts:39, web/src/components/CreateIdentityProviderDialog.tsx:35 | provider | sign-in with an external identity (SSO) | OAuth2 authorization code flow with PKCE: browser redirect, then code exchange and profile read from the server |  |
| SMTP server | servizio o API | external |  |  | The outgoing mail server the administrator configures. |  | `[{"at": "internal/email/client.go:95", "has": "smtp.NewClient(conn, c.config.SMTPHost)"}]` |  | internal/email/client.go:95 | provider | outgoing notification e-mail | SMTP mail protocol with STARTTLS or TLS, with the host and credentials of the instance settings |  |
| Webhook destination | servizio o API | external |  |  | The HTTP address a user registers to receive the events of their memos. |  | `[{"at": "internal/webhook/webhook.go:147", "has": "http.NewRequest(\"POST\", requestPayload.URL"}]` |  | internal/webhook/webhook.go:147 | piattaforma di integrazione | system of others that receives the memo events | signed POST requests to the address the user registered |  |
| Linked web pages | servizio o API | external |  |  | The sites of others that the links in the memos point to. |  | `[{"at": "internal/linkmeta/html_meta.go:239", "has": "http.NewRequestWithContext(ctx, http.MethodGet, urlStr, nil)"}]` |  | internal/linkmeta/html_meta.go:239 | piattaforma di integrazione | source of the previews of the links written in memos | GET request of the page and of its oEmbed, one per link |  |
| OpenFreeMap | servizio o API | external |  |  | The tile service the map is drawn on. |  | `[{"at": "web/src/components/map/BasemapLayer.tsx:11", "has": "https://tiles.openfreemap.org/styles/"}]` |  | web/src/components/map/BasemapLayer.tsx:11 | provider | vector tiles of the map | style and tiles downloaded by the browser |  |
| OpenStreetMap | servizio o API | external |  |  | The public services of OpenStreetMap: tiles and reverse geocoding. |  | `[{"at": "web/src/components/map/map-utils.tsx:5", "has": "https://tile.openstreetmap.org/{z}/{x}/{y}.png"}, {"at": "web/src/components/map/useReverseGeocoding.ts:4", "has": "https://nominatim.openstreetmap.org/reverse"}]` |  | web/src/components/map/map-utils.tsx:5, web/src/components/map/useReverseGeocoding.ts:4 | provider | raster tiles of the map and the place name of a coordinate (Nominatim) | browser requests to tile.openstreetmap.org and to nominatim.openstreetmap.org |  |
| Cloudflare Turnstile | servizio o API | external |  |  | One of the two check services the app can show, when the instance profile names its provider; no file of the repository configures it on the server. |  | `[{"at": "web/src/components/ChallengeWidget.tsx:21", "has": "https://challenges.cloudflare.com/turnstile/v0/api.js"}]` |  | web/src/components/ChallengeWidget.tsx:21 | provider | bot check on sign-in and sign-up | widget script loaded by the browser | cloudflare.turnstile |
| hCaptcha | servizio o API | external |  |  | The other check service the app can show, under the same conditions. |  | `[{"at": "web/src/components/ChallengeWidget.tsx:22", "has": "https://js.hcaptcha.com/1/api.js"}]` |  | web/src/components/ChallengeWidget.tsx:22 | provider | bot check on sign-in and sign-up | widget script loaded by the browser | hcaptcha |
| GitHub Actions | servizio o API | external |  |  | The service that runs the workflows of the repository. |  | `[{"at": ".github/workflows/backend-tests.yml:23", "has": "runs-on: ubuntu-latest"}]` |  | .github/workflows/backend-tests.yml, .github/workflows/release.yml | provider | running of tests, builds and releases | workflows started by a push, a pull request, a tag, a schedule or by hand | github.actions |
| Docker Hub | servizio o API | external |  |  | The registry the Memos image is pulled from. |  | `[{"at": ".github/workflows/build-canary-image.yml:92", "has": "name=neosmemo/memos"}, {"at": "scripts/compose.yaml:3", "has": "image: neosmemo/memos:stable"}]` |  | .github/workflows/build-canary-image.yml:92, scripts/compose.yaml:3 | provider | public registry of the neosmemo/memos image | image push from the workflows | docker-hub |
| GitHub Container Registry | servizio o API | external |  |  | GitHub's container registry. |  | `[{"at": ".github/workflows/build-canary-image.yml:76", "has": "registry: ghcr.io"}]` |  | .github/workflows/build-canary-image.yml:76 | provider | second registry of the image (ghcr.io/usememos/memos) | image push from the workflows |  |
| GitHub Releases | servizio o API | external |  |  | The release pages of the repository with the binaries for each platform. |  | `[{"at": ".github/workflows/release.yml:218", "has": "softprops/action-gh-release@v2"}, {"at": "scripts/install.sh:269", "has": "releases/download/${tag}"}]` |  | .github/workflows/release.yml:218, scripts/install.sh:269 | provider | distribution of the binaries and checksums of a version | publication from the release workflow, download from the install script |  |
| Render | servizio o API | external |  |  | The platform the demo runs on. |  | `[{"at": ".github/workflows/demo-deploy.yml:10", "has": "Trigger Render Deploy"}]` |  | .github/workflows/demo-deploy.yml:12 | provider | hosting of the demo instance | deploy hook called by a workflow started by hand | render |
| Buf Schema Registry | servizio o API | external |  |  | Buf's registry, from which the plugins that generate the code come. |  | `[{"at": "proto/buf.gen.yaml:11", "has": "remote: buf.build/protocolbuffers/go"}, {"at": "proto/buf.yaml:3", "has": "buf.build/googleapis/googleapis"}]` |  | proto/buf.gen.yaml:11, proto/buf.yaml:3 | provider | remote generation plugins and the googleapis dependency | buf generate and buf lint download plugins and modules from buf.build |  |
| Codecov | servizio o API | external |  |  | The service that receives the coverage of the back-end tests. |  | `[{"at": ".github/workflows/backend-tests.yml:84", "has": "codecov/codecov-action@v5"}]` |  | .github/workflows/backend-tests.yml:84 | provider | collection of the test coverage | upload of the coverage file from the test workflow, on pushes to main | codecov |
| Data directory | filesystem | external |  |  | The directory of the instance (--data, /var/opt/memos in the container): the SQLite file, the attachments saved locally, the caches of thumbnails and clips, the temporary files of the uploads. |  | `[{"at": "internal/profile/profile.go:120", "has": "p.DSN = filepath.Join(dataDir, dbFile)"}, {"at": "server/fileserver/fileserver.go:498", "has": "filepath.Join(s.Profile.Data, thumbnailCacheFolder)"}]` |  | internal/profile/profile.go:120, server/api/attachment_service_storage.go:98, server/fileserver/fileserver.go:498, server/api/attachment_upload.go:165 |  |  |  |  |
| Configuration directory | filesystem | external |  |  | The directory of the JSON files of the declarative configuration (--config-dir, /etc/memos/config). |  | `[{"at": "core/configuration/configuration.go:26", "has": "DefaultDir = \"/etc/memos/config\""}]` |  | core/configuration/configuration.go:26, core/configuration/configuration.go:82 |  |  |  |  |

## 4. Flows

### Password sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Sign in, Auth API, User account, Authentication, User setting |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign in | submit of the sign-in form |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User setting | refresh token recorded |
| returned value | Authentication | access token and refresh cookie |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Sign in | username and password | attiva | web/src/components/PasswordSignInForm.tsx:87 | onSubmit={handleFormSubmit} |
| 2 | Sign in | Auth API | credentials | chiama | web/src/components/PasswordSignInForm.tsx:52 | authServiceClient.signIn |
| 3 | User account | Auth API | user looked up by name | legge | server/api/auth_service.go:73 | s.Store.GetUser(ctx, &store.FindUser{ |
| 4 | Auth API | Authentication | signed access token | usa | server/api/auth_service_session.go:52 | auth.GenerateAccessTokenV2( |
| 5 | Auth API | User setting | refresh token of the session | scrive | server/api/auth_service_session.go:41 | s.Store.AddUserRefreshToken( |

### SSO sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | User, Sign in, OAuth2 provider, SSO callback, Auth API, Identity provider, Linked identity, User account |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign in | button of an SSO provider |
| rotta | SSO callback | /auth/callback opened by the provider |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User account | user recognised or created |
| returned value | Linked identity | identity found |
| returned value | Identity provider | configuration read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Sign in | chosen provider | attiva | web/src/components/IdentityProviderButtons.tsx:89 | handleSignInWithIdentityProvider(identityProvider) |
| 2 | Sign in | OAuth2 provider | authorization request with state and PKCE | trasferisce | web/src/utils/sso.ts:39 | window.location.assign( |
| 3 | OAuth2 provider | SSO callback | authorization code | trasferisce | web/src/utils/sso.ts:27 | absolutifyLink(ROUTES.AUTH_CALLBACK) |
| 4 | SSO callback | Auth API | code, redirect address and verifier | chiama | web/src/pages/AuthCallback.tsx:102 | authServiceClient.signIn |
| 5 | Identity provider | Auth API | configuration of the provider | legge | server/api/auth_service_sso.go:193 | s.Store.GetIdentityProvider( |
| 6 | Auth API | OAuth2 provider | code exchange and user profile | chiama | server/api/auth_service_sso.go:210 | oauth2IdentityProvider.ExchangeToken( |
| 7 | Linked identity | Auth API | external identity already linked | legge | server/api/auth_service_sso.go:235 | s.Store.GetUserIdentity( |
| 8 | Auth API | User account | new user with its identity | scrive | server/api/auth_service_sso.go:120 | s.Store.CreateUserWithIdentity( |

### Account registration

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Sign up, User API, User account, Auth API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign up | submit of the sign-up form |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User account | user created |
| returned value | Auth API | session opened |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Sign up | username and password | attiva | web/src/pages/SignUp.tsx:114 | onSubmit={handleFormSubmit} |
| 2 | Sign up | User API | new user | chiama | web/src/pages/SignUp.tsx:69 | userServiceClient.createUser |
| 3 | User API | User account | user | scrive | server/api/user_service.go:325 | s.Store.CreateUser(ctx, &store.User{ |
| 4 | Sign up | Auth API | credentials just chosen | chiama | web/src/pages/SignUp.tsx:70 | authServiceClient.signIn |

### Access token refresh

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | API client, Auth API, Authentication, User setting |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | API client | the tab becomes visible again, or the token is expired or refused before a request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User setting | old token removed, new one recorded |
| returned value | Authentication | new access token |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | Auth API | refresh token cookie | chiama | web/src/connect.ts:75 | refreshAuthClient.refreshToken({}) |
| 2 | Auth API | Authentication | new refresh token and access token | usa | server/api/auth_service_session.go:138 | auth.GenerateRefreshToken(user.ID, newTokenID |
| 3 | Auth API | User setting | rotated refresh token | scrive | server/api/auth_service_session.go:151 | s.Store.AddUserRefreshToken(ctx, user.ID, newRefreshTokenRecord) |

### Personal access token creation

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Settings, User API, User setting |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | token creation dialog |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User setting | token recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Settings | User API | description and expiry of the token | chiama | web/src/components/CreateAccessTokenDialog.tsx:73 | userServiceClient.createPersonalAccessToken |
| 2 | User API | User setting | personal token | scrive | server/api/user_service_access_tokens.go:101 | s.Store.AddUserPersonalAccessToken( |

### Bot check at sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale, tecnico |
| nodes | Sign in, Cloudflare Turnstile, hCaptcha, Auth API, Rate limiting |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign in | check widget in the sign-in form |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Rate limiting | sign-in admitted or refused |
| shown value | Cloudflare Turnstile | widget shown |
| shown value | hCaptcha | widget shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Sign in | Cloudflare Turnstile | check widget | usa | web/src/components/ChallengeWidget.tsx:21 | challenges.cloudflare.com/turnstile |
| 2 | Sign in | hCaptcha | check widget | usa | web/src/components/ChallengeWidget.tsx:22 | js.hcaptcha.com |
| 3 | Sign in | Auth API | token of the check in the Challenge-Token header | chiama | web/src/components/PasswordSignInForm.tsx:59 | CHALLENGE_TOKEN_HEADER |
| 4 | Auth API | Rate limiting | token to verify | usa | server/api/auth_service.go:69 | s.requireChallenge(ctx, ratelimit.ScopeSignInIP) |

### Memo creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Memo editor, API client, Memo API, Memo, Outgoing webhooks, Live events |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Memo editor | Save button or submit of the editor |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Memo | memo saved |
| emitted event | Live events | memo.changed to the connected clients |
| emitted event | Outgoing webhooks | memos.memo.created to the author's webhooks |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Memo editor | text, visibility, attachments | attiva | web/src/components/MemoEditor/edit/EditSession.tsx:379 | onSubmit={handleSave} |
| 2 | Memo editor | API client | memo to save | usa | web/src/components/MemoEditor/edit/hooks/useMemoSave.ts:51 | useCreateMemo() |
| 3 | API client | Memo API | memo | chiama | web/src/hooks/useMemoQueries.ts:324 | memoServiceClient.createMemo({ memo }) |
| 4 | Memo API | Memo | memo with attachments and relations | scrive | server/api/memo_attachment_service.go:179 | s.Store.ApplyMemoMutation( |
| 5 | Memo API | Outgoing webhooks | created memo | chiama | server/api/memo_service.go:74 | s.DispatchMemoCreatedWebhook(ctx, memoMessage) |
| 6 | Memo API | Live events | notice of a changed memo | attiva | server/api/memo_service.go:78 | s.SSEHub.publishMemoChanged() |

### Memo search

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Home, API client, Memo API, Memo filters, Memo |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Home | opening of the list, quick find, filter or view |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Memo | page of memos in the list |
| returned value | Memo filters | SQL conditions of the filter |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Home | API client | filter, order and page | usa | web/src/components/PagedMemoList/PagedMemoList.tsx:167 | useInfiniteMemos( |
| 2 | API client | Memo API | CEL filter, order and page | chiama | web/src/hooks/useMemoQueries.ts:269 | memoServiceClient.listMemos |
| 3 | Memo API | Memo filters | filter expression | usa | server/api/memo_service.go:127 | memoFind.Filters = append(memoFind.Filters, request.Filter) |
| 4 | Memo | Memo API | memos the caller may read | legge | server/api/memo_service.go:145 | s.Store.ListMemos(ctx, memoFind) |

### Memo comment

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Memo detail, Memo editor, API client, Memo API, Memo, Email notifications, Notification, Outgoing webhooks |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Memo detail | comment editor under the memo |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Memo | comment saved |
| state change | Notification | notification in the author's inbox |
| emitted event | Outgoing webhooks | memos.memo.comment.created |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Memo detail | Memo editor | memo being answered | usa | web/src/components/MemoCommentSection.tsx:105 | <MemoEditor |
| 2 | Memo editor | API client | comment to save | usa | web/src/components/MemoEditor/edit/hooks/useMemoSave.ts:51 | useCreateMemo() |
| 3 | API client | Memo API | comment and parent memo | chiama | web/src/hooks/useMemoQueries.ts:324 | memoServiceClient.createMemoComment({ parent, comment: memo }) |
| 4 | Memo API | Memo | comment with the relation to the parent memo | scrive | server/api/memo_service_comments.go:68 | s.createMemoWithMutation(ctx, user, prepared.memo, &relatedMemo.ID |
| 5 | Memo API | Email notifications | notification for the author of the memo | chiama | server/api/memo_service_comments.go:116 | s.createInboxWithEmailNotification( |
| 6 | Email notifications | Notification | comment notification | scrive | server/api/notification_email.go:12 | s.Store.CreateInbox(ctx, inbox) |
| 7 | Memo API | Outgoing webhooks | created comment | chiama | server/api/memo_service_comments.go:87 | s.DispatchMemoCommentCreatedWebhook( |

### Memo reaction

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Home, API client, Memo API, Reaction |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Home | reaction selector under a memo |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Reaction | reaction saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Home | API client | chosen emoji | usa | web/src/components/MemoReactionListView/hooks.ts:39 | useToggleReaction(memo, currentUser?.name) |
| 2 | API client | Memo API | reaction to add or remove | chiama | web/src/hooks/useReactionQueries.ts:24 | memoServiceClient.upsertMemoReaction |
| 3 | Memo API | Reaction | reaction | scrive | server/api/reaction_service.go:84 | s.Store.UpsertReaction( |

### Share link creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Memo detail, API client, Memo API, Memo share |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Memo detail | share panel of the memo |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Memo share | share link created |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Memo detail | API client | memo and expiry of the link | usa | web/src/components/MemoDetailSidebar/MemoSharePanel.tsx:105 | useCreateMemoShare() |
| 2 | API client | Memo API | request of the link | chiama | web/src/hooks/useMemoShareQueries.ts:43 | memoServiceClient.createMemoShare |
| 3 | Memo API | Memo share | link with token and expiry | scrive | server/api/memo_share_service.go:69 | s.Store.CreateMemoShare( |

### Shared memo opening

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Memo detail, API client, Memo API, Memo share, Memo |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Memo detail | /memos/shares/:token opened by whoever has the link |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Memo share | share link checked for validity and expiry |
| shown value | Memo | memo shown to whoever has the link, unless it expired |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Memo detail | API client | token of the link | usa | web/src/pages/MemoDetail.tsx:118 | useSharedMemo(shareToken |
| 2 | API client | Memo API | token of the link | chiama | web/src/hooks/useMemoShareQueries.ts:71 | memoServiceClient.getSharedMemo |
| 3 | Memo share | Memo API | link looked up by token | legge | server/api/memo_share_service.go:222 | s.Store.GetMemoShare(ctx, &store.FindMemoShare{UID: &shareID}) |
| 4 | Memo | Memo API | shared memo looked up by ID | legge | server/api/memo_share_service.go:178 | s.Store.GetMemo(ctx, &store.FindMemo{ID: &ms.MemoID}) |

### Attachment upload

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Memo editor, Attachment API, Attachment storage, Data directory, AWS S3, Attachment |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Memo editor | file chosen, dropped or pasted into the editor |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Attachment | attachment recorded |
| state change | Data directory | file saved locally |
| state change | AWS S3 | object uploaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Memo editor | Attachment API | file in chunks | chiama | web/src/components/MemoEditor/edit/services/uploadService.ts:28 | attachmentServiceClient.uploadAttachment |
| 2 | Attachment API | Data directory | chunks in the temporary file of the upload | scrive | server/api/attachment_upload.go:165 | s.attachmentUploads.create(s.Profile.Data, attachmentUploadTempPrefix |
| 3 | Attachment API | Attachment storage | whole content | chiama | server/api/attachment_service.go:253 | saveAttachmentContent(ctx, s.Profile, s.Store, create |
| 4 | Attachment storage | Data directory | file of the attachment | scrive | server/api/attachment_service_storage.go:130 | os.Rename(file.Name(), osPath) |
| 5 | Attachment storage | AWS S3 | object of the attachment | scrive | server/api/attachment_service_storage.go:154 | driver.UploadObject(ctx, objectKey, create.Type, content) |
| 6 | Attachment API | Attachment | row of the attachment (with the content, when the storage is the database) | scrive | server/api/attachment_service.go:260 | s.Store.CreateAttachment(ctx, create) |

### Attachment display

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Web app, File server, Attachment, Data directory, AWS S3 |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | File server | GET /file/attachments/{uid}/{filename} |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Data directory | content of the file and cached thumbnail |
| returned value | AWS S3 | content of the object |
| returned value | Attachment | metadata of the attachment |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Web app | File server | request of the file, the thumbnail or the clip | chiama | web/src/utils/attachment.ts:8 | /file/${attachment.name}/${encodeURIComponent(attachment.filename)} |
| 2 | Attachment | File server | attachment looked up by UID | legge | server/fileserver/fileserver.go:162 | s.Store.GetAttachment(ctx, &store.FindAttachment{UID: &uid}) |
| 3 | Data directory | File server | file of the attachment | legge | server/fileserver/fileserver.go:331 | os.Open(s.resolveLocalPath(attachment.Reference)) |
| 4 | AWS S3 | File server | object of the attachment, also by byte range | legge | server/fileserver/fileserver.go:395 | driver.GetObjectStream(ctx, s3Object.Key, singleRangeHeader(r.Header)) |
| 5 | File server | Data directory | cached thumbnail | scrive | server/fileserver/fileserver.go:598 | os.WriteFile(thumbnailPath, buf.Bytes(), 0644) |

### Audio transcription

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Memo editor, Transcription API, Instance setting, OpenAI, Gemini AI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Memo editor | transcription of a recording or of an audio attachment |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | OpenAI | transcribed text |
| returned value | Gemini AI | transcribed text |
| returned value | Instance setting | chosen provider |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Memo editor | Transcription API | recorded or attached audio | chiama | web/src/components/MemoEditor/edit/services/transcriptionService.ts:18 | aiServiceClient.transcribe |
| 2 | Instance setting | Transcription API | configured AI provider | legge | server/api/ai_service.go:86 | s.Store.GetInstanceAISetting(ctx) |
| 3 | Transcription API | OpenAI | audio to transcribe | chiama | server/api/ai_service.go:140 | transcriber.Transcribe(ctx, stt.Request{ |
| 4 | Transcription API | Gemini AI | audio and instructions | chiama | server/api/ai_service.go:167 | m.GenerateFromAudio(ctx, audiollm.Request{ |

### Link preview fetch

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Memo editor, API client, Link preview, Linked web pages |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Memo editor | a memo with a link comes into view |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Linked web pages | title, description and image in the link card |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Memo editor | API client | address of the link | usa | web/src/components/MemoEditor/view/LinkMetadataCard.tsx:22 | useLinkMetadata(url, { enabled }) |
| 2 | API client | Link preview | address of the link | chiama | web/src/hooks/useMemoQueries.ts:309 | memoServiceClient.getLinkMetadata |
| 3 | Link preview | Linked web pages | request of the page | chiama | internal/linkmeta/html_meta.go:245 | f.client.Do(request) |

### Live memo refresh

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | Live refresh, Live events, Authentication, API client |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Live refresh | the app starts with a signed-in user |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | API client | memo lists reloaded |
| returned value | Authentication | user of the stream recognised |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Live refresh | Live events | request of the event stream with the token | chiama | web/src/hooks/useLiveMemoRefresh.ts:402 | fetch("/api/sse" |
| 2 | Live events | Authentication | Bearer token | usa | server/api/sse_handler.go:34 | authenticator.Authenticate(r.Context(), authHeader) |
| 3 | Live events | Live refresh | event of a changed memo or space | trasferisce | server/api/sse_hub.go:81 | func (h *SSEHub) publishMemoChanged() |
| 4 | Live refresh | API client | invalidation of the cached lists | attiva | web/src/hooks/useLiveMemoRefresh.ts:481 | queryClient.invalidateQueries({ queryKey: memoKeys.all |

### Memos on the map

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Map, API client, Memo API, OpenFreeMap, OpenStreetMap |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Map | opening of the map or of the location picker |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Memo API | memos as points on the map |
| shown value | OpenFreeMap | background map |
| shown value | OpenStreetMap | tiles and place name |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Map | API client | filter of the memos with a location | usa | web/src/components/MapView/useMapMemos.ts:20 | useInfiniteMemos( |
| 2 | API client | Memo API | filter and page | chiama | web/src/hooks/useMemoQueries.ts:269 | memoServiceClient.listMemos |
| 3 | OpenFreeMap | Map | style and tiles of the map | legge | web/src/components/map/BasemapLayer.tsx:11 | https://tiles.openfreemap.org/styles/ |
| 4 | OpenStreetMap | Map | raster tiles | legge | web/src/components/map/map-utils.tsx:10 | <TileLayer url={OPENSTREETMAP_TILE_URL} |
| 5 | Map | OpenStreetMap | coordinate whose place name is asked | chiama | web/src/components/map/useReverseGeocoding.ts:18 | await fetch(url, { |

### Space invitation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Settings, API client, Space API, Space member, Email notifications, Notification |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | invitation dialog in the Spaces section |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Space member | invitation recorded |
| state change | Notification | notification in the invited user's inbox |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Settings | API client | user to invite and role | usa | web/src/components/Settings/InviteSpaceMemberDialog.tsx:29 | useCreateSpaceInvitation(viewerName) |
| 2 | API client | Space API | invitation | chiama | web/src/hooks/useSpaceQueries.ts:267 | spaceServiceClient.createSpaceInvitation |
| 3 | Space API | Space member | pending invitation | scrive | server/api/space_service.go:300 | s.Store.CreateSpaceInvitation( |
| 4 | Space API | Email notifications | notification for the invited user | chiama | server/api/space_service_notifications.go:19 | s.createInboxWithEmailNotification( |
| 5 | Email notifications | Notification | invitation notification | scrive | server/api/notification_email.go:12 | s.Store.CreateInbox(ctx, inbox) |

### Memo export

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Settings, Memo export and import, Memo, Attachment |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | export button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Memo | zip archive downloaded by the browser |
| returned value | Attachment | attachment files in the archive |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Settings | Memo export and import | request of the user's archive | chiama | web/src/lib/memo-export.ts:38 | fetch(url, { method: "HEAD", credentials: "same-origin" }) |
| 2 | Memo | Memo export and import | all the memos of the user | legge | server/api/user_service_memo_export.go:77 | s.Store.ListMemos(ctx, &store.FindMemo{CreatorID: &user.ID}) |
| 3 | Attachment | Memo export and import | attachments of the memos | legge | server/api/user_service_memo_export.go:109 | s.Store.ListAttachments(ctx, &store.FindAttachment{MemoIDList: chunk}) |

### Memo import

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Settings, Memo export and import, Memo, Attachment |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | export file chosen and import confirmed |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Memo | memos imported |
| state change | Attachment | attachments imported |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Settings | Memo export and import | archive in chunks, then confirmation with the conflict rule | chiama | web/src/lib/memo-export.ts:66 | userServiceClient.importMemos( |
| 2 | Memo export and import | Memo | memos of the archive | scrive | server/api/user_service_memo_import.go:240 | i.service.createMemoWithMutation( |
| 3 | Memo export and import | Attachment | attachments of the archive | scrive | server/api/user_service_memo_import.go:485 | i.service.Store.CreateAttachment( |

### Webhook delivery

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Outgoing webhooks, User setting, Webhook destination |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Outgoing webhooks | a memo created, updated, deleted or commented |

**Effects**

| kind | node | what |
| --- | --- | --- |
| emitted event | Webhook destination | POST request with the event |
| returned value | User setting | list of the webhooks |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User setting | Outgoing webhooks | webhooks registered by the author of the memo | legge | server/api/memo_service_webhooks.go:95 | s.Store.GetUserWebhooks(ctx, creatorID) |
| 2 | Outgoing webhooks | Webhook destination | signed event of the memo | chiama | internal/webhook/webhook.go:173 | safeClient.Do(req) |

### Webhook registration

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Settings, User API, User setting |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | webhook creation dialog |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User setting | webhook recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Settings | User API | name and address of the webhook | chiama | web/src/components/CreateWebhookDialog.tsx:138 | userServiceClient.createUserWebhook |
| 2 | User API | User setting | webhook with its signing secret | scrive | server/api/user_service_webhooks.go:102 | s.Store.AddUserWebhook(ctx, userID, webhook) |

### MCP tool call

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, operativo |
| nodes | MCP client, MCP server, Memo API, Space API, Attachment API, User API, Auth API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | MCP server | /mcp called by an MCP client |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Memo API | result of the operation as the answer of the tool |
| returned value | Space API | result of the space operation |
| returned value | Attachment API | result of the attachment operation |
| returned value | User API | saved views of the user |
| returned value | Auth API | user of the token |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | MCP client | MCP server | MCP request with the user's token | chiama | server/mcp/service.go:153 | mux.HandleFunc("/mcp" |
| 2 | MCP server | Memo API | REST request built from the arguments of the tool, inside the process | chiama | server/mcp/adapter.go:36 | a.handler.ServeHTTP(recorder, req) |
| 3 | MCP server | Space API | space operations offered as tools | chiama | server/mcp/catalog.go:38 | SpaceService_ListSpaces |
| 4 | MCP server | Attachment API | attachment operations offered as tools | chiama | server/mcp/catalog.go:27 | AttachmentService_ListAttachments |
| 5 | MCP server | User API | list of the saved views | chiama | server/mcp/catalog.go:31 | UserService_ListMemoViews |
| 6 | MCP server | Auth API | current user | chiama | server/mcp/catalog.go:34 | AuthService_GetCurrentUser |

### Email notification

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Email notifications, Instance setting, SMTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Email notifications | a notification just written into the inbox (comment, mention, invitation) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| emitted event | SMTP server | e-mail sent |
| returned value | Instance setting | e-mail on or off |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Instance setting | Email notifications | e-mail settings of the instance | legge | core/notification/email.go:45 | d.store.GetInstanceNotificationSetting(ctx) |
| 2 | Email notifications | SMTP server | message for the receiver of the notification | chiama | internal/email/client.go:147 | client.Mail(c.config.FromEmail) |

### In-app notifications

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Inbox, API client, User API, Notification |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Inbox | opening of the Inbox page |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Notification | list of the notifications |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Inbox | API client | request of the notifications | usa | web/src/pages/Inboxes.tsx:18 | useNotifications() |
| 2 | API client | User API | user whose notifications are asked | chiama | web/src/hooks/useUserQueries.ts:123 | userServiceClient.listUserNotifications |
| 3 | Notification | User API | notifications of the user | legge | server/api/user_service_notifications.go:41 | s.Store.ListInboxes(ctx, &store.FindInbox{ |

### Instance email test

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Settings, Instance API, Email notifications, SMTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | test button in the Notifications section |

**Effects**

| kind | node | what |
| --- | --- | --- |
| emitted event | SMTP server | test e-mail sent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Settings | Instance API | SMTP settings to try and the receiver | chiama | web/src/components/Settings/NotificationSection.tsx:169 | instanceServiceClient.testInstanceEmailSetting |
| 2 | Instance API | Email notifications | settings and receiver | chiama | server/api/instance_service.go:367 | notification.SendTestEmail(emailSetting, recipientEmail) |
| 3 | Email notifications | SMTP server | test message | chiama | core/notification/email.go:133 | email.Send(EmailConfigFromInstanceSetting(setting) |

### Instance settings update

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Settings, API client, Instance API, Instance setting |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | save of an administration section |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Instance setting | setting saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Settings | values of the administration sections | attiva | web/src/components/AppSidebar/AppSidebar.tsx:223 | renderSections(admin) |
| 2 | Settings | API client | changed setting | usa | web/src/components/Settings/useInstanceSettingUpdater.ts:24 | await updateSetting(setting) |
| 3 | API client | Instance API | setting and field mask | chiama | web/src/contexts/InstanceContext.tsx:213 | instanceServiceClient.updateInstanceSetting |
| 4 | Instance API | Instance setting | setting | scrive | server/api/instance_service.go:278 | s.Store.UpsertInstanceSetting(ctx, updateSetting) |

### Identity provider setup

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Settings, Identity provider API, Identity provider |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | provider creation dialog in the SSO section |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Identity provider | provider saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Settings | Identity provider API | name and OAuth2 configuration | chiama | web/src/components/CreateIdentityProviderDialog.tsx:334 | identityProviderServiceClient.createIdentityProvider |
| 2 | Identity provider API | Identity provider | provider | scrive | server/api/idp_service.go:47 | s.Store.CreateIdentityProvider(ctx, storeIdp) |

### User creation by the administrator

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Settings, User API, User account |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | creation dialog in the Members section |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User account | user created |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Settings | User API | username, password and role | chiama | web/src/components/CreateUserDialog.tsx:61 | userServiceClient.createUser |
| 2 | User API | User account | user | scrive | server/api/user_service.go:325 | s.Store.CreateUser(ctx, &store.User{ |

### Declarative configuration apply

| field | value |
| --- | --- |
| area | amministrazione |
| types | operativo |
| nodes | Command line, Declarative configuration, Configuration directory, Instance setting, Identity provider, User account, Linked identity |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Command line | server start with --config-apply=startup |
| comando | Declarative configuration | memos config apply |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Instance setting | settings and configuration state written |
| state change | Identity provider | providers aligned |
| state change | User account | users aligned |
| state change | Linked identity | linked identities aligned |
| returned value | Configuration directory | desired configuration |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Command line | Declarative configuration | configuration read from the directory | chiama | cmd/memos/main.go:281 | configuration.Apply(ctx, desired, storeInstance, configMetadata("startup")) |
| 2 | Configuration directory | Declarative configuration | JSON files of the configuration | legge | core/configuration/configuration.go:82 | os.ReadDir(dir) |
| 3 | Declarative configuration | Instance setting | declared settings and state of the apply | scrive | core/configuration/apply.go:104 | tx.UpsertInstanceSetting(ctx, op.setting) |
| 4 | Declarative configuration | Identity provider | declared providers | scrive | core/configuration/apply.go:100 | tx.CreateIdentityProvider(ctx, op.provider) |
| 5 | Declarative configuration | User account | declared users | scrive | core/configuration/apply.go:174 | tx.CreateUser(ctx, &store.User{ |
| 6 | Declarative configuration | Linked identity | declared linked identities | scrive | core/configuration/apply.go:148 | tx.CreateUserIdentity(ctx, &store.UserIdentity{ |

### Server startup

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Command line, Database, Database migration, Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Command line | memos command |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Server | server listening on the port or on the socket |
| state change | Database | schema at the current version |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Command line | Database | driver and DSN of the profile | usa | cmd/memos/main.go:150 | db.NewDBDriver(instanceProfile) |
| 2 | Command line | Database migration | request to bring the schema to the current version | chiama | cmd/memos/main.go:164 | storeInstance.Migrate(ctx) |
| 3 | Database migration | Database | schema and migrations | scrive | store/migrator.go:249 | s.execute(ctx, tx, string(bytes)) |
| 4 | Command line | Server | profile and store | chiama | cmd/memos/main.go:184 | server.NewServer(ctx, instanceProfile, storeInstance) |

### Memo payload backfill

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Server, Memo payload rebuild, Markdown engine, Memo |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Server | the server has started listening |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Memo | payloads of the memos updated |
| returned value | Markdown engine | extracted tags and properties |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Server | Memo payload rebuild | start of the background job | attiva | server/server.go:174 | runner.Backfill(ctx) |
| 2 | Memo | Memo payload rebuild | memos in batches | legge | core/memopayload/runner.go:96 | r.Store.ListMemos(ctx, &store.FindMemo{IDList: ids[start:end]}) |
| 3 | Memo payload rebuild | Markdown engine | text of the memo | usa | core/memopayload/runner.go:101 | r.MarkdownService.ExtractAll([]byte(memo.Content)) |
| 4 | Memo payload rebuild | Memo | recomputed derived data | scrive | core/memopayload/runner.go:107 | r.Store.RefreshMemoDerivedPayload( |

### Cleanup of expired uploads

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Expired upload cleanup, Data directory |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Expired upload cleanup | every minute, from the first upload |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Data directory | expired temporary files removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Expired upload cleanup | Data directory | leftover temporary files to remove | scrive | server/api/upload_session.go:162 | os.Remove(path) |

### Cleanup of the caches

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Database, Cache cleanup |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Cache cleanup | at every cleanup interval of the cache |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Cache cleanup | expired entries dropped from memory |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Database | Cache cleanup | caches of settings and users with their interval | attiva | store/store.go:52 | cache.New(cacheConfig) |

### Health check

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Server, Database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Server | GET /healthz |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Database | ready, or database unreachable |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Database | Server | ping with a timeout | legge | server/server.go:89 | s.Store.GetDriver().GetDB().PingContext(pingCtx) |

### Request rate limiting

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Server, Memo API, Rate limiting |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Server | every request to the API |
| rotta | Memo API | every write of a memo |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Rate limiting | request admitted or refused with the waiting times |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Server | Rate limiting | procedure and caller of every REST request | usa | server/api/api.go:174 | authorizer.Throttle(ctx, procedure, result) |
| 2 | Memo API | Rate limiting | write to charge to the user | usa | server/api/memo_service.go:33 | s.throttleAndCharge(ratelimit.ScopeWriteUser |

### Code generation from the Protobuf definitions

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Protobuf definitions, Buf Schema Registry, Server, Web app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Protobuf definitions | buf generate in the proto folder |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Server | proto/gen regenerated |
| state change | Web app | web/src/types/proto regenerated |
| returned value | Buf Schema Registry | code generated by the plugins |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Protobuf definitions | Buf Schema Registry | proto files to the remote plugins | usa | proto/buf.gen.yaml:11 | remote: buf.build/protocolbuffers/go |
| 2 | Protobuf definitions | Server | Go code, REST gateway, Connect handlers and OpenAPI in proto/gen | trasferisce | proto/buf.gen.yaml:18 | out: gen |
| 3 | Protobuf definitions | Web app | TypeScript types and services in web/src/types/proto | trasferisce | proto/buf.gen.yaml:27 | out: ../web/src/types/proto |

### Web app embedding in the binary

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Web app, Web app serving |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Web app | pnpm release |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Web app serving | dist filled, then embedded with go:embed at compile time |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Web app | Web app serving | static files built into server/frontend/dist | trasferisce | web/package.json:11 | --outDir=../server/frontend/dist |

### Back-end tests in CI

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub Actions, CI and release, Server, Database, Codecov |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI and release | push to main or pull request towards main |

**Effects**

| kind | node | what |
| --- | --- | --- |
| emitted event | Codecov | coverage uploaded, on pushes to main |
| returned value | Server | outcome of the tests |
| returned value | Database | outcome of the store tests |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub Actions | CI and release | push to main or pull request that touches the Go code | attiva | .github/workflows/backend-tests.yml:6 | pull_request: |
| 2 | CI and release | Server | go test of the server packages | chiama | .github/workflows/backend-tests.yml:69 | go test -v -race -coverprofile=coverage.out -covermode=atomic ./server/... |
| 3 | CI and release | Database | go test of the store | chiama | .github/workflows/backend-tests.yml:64 | go test -v -coverprofile=coverage.out -covermode=atomic ./store/... |
| 4 | CI and release | Codecov | coverage file | trasferisce | .github/workflows/backend-tests.yml:84 | codecov/codecov-action@v5 |

### Front-end tests in CI

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub Actions, CI and release, Web app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI and release | push to main or pull request towards main |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Web app | outcome of lint, tests and build |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub Actions | CI and release | push to main or pull request that touches web | attiva | .github/workflows/frontend-tests.yml:6 | pull_request: |
| 2 | CI and release | Web app | lint, tests and build | chiama | .github/workflows/frontend-tests.yml:34 | run: pnpm test |

### Protobuf definitions lint in CI

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub Actions, CI and release, Protobuf definitions |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI and release | push to main or pull request towards main |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Protobuf definitions | outcome of the lint |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub Actions | CI and release | push to main or pull request that touches proto | attiva | .github/workflows/proto-linter.yml:6 | pull_request: |
| 2 | CI and release | Protobuf definitions | buf lint and format check | chiama | .github/workflows/proto-linter.yml:29 | bufbuild/buf-lint-action@v1 |

### Canary image publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub Actions, CI and release, Web app, Docker Hub, GitHub Container Registry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI and release | push to main |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Docker Hub | neosmemo/memos:canary |
| state change | GitHub Container Registry | ghcr.io/usememos/memos:canary |
| returned value | Web app | dist built |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub Actions | CI and release | push to main | attiva | .github/workflows/build-canary-image.yml:5 | branches: [main] |
| 2 | CI and release | Web app | release build of the front end | chiama | .github/workflows/build-canary-image.yml:24 | run: pnpm release |
| 3 | CI and release | Docker Hub | image for amd64 and arm64 | trasferisce | .github/workflows/build-canary-image.yml:92 | name=neosmemo/memos,push-by-digest=true |
| 4 | CI and release | GitHub Container Registry | canary tag of the image | trasferisce | .github/workflows/build-canary-image.yml:131 | ghcr.io/usememos/memos |

### Version release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub Actions, CI and release, Web app, Server, GitHub Releases, Docker Hub, GitHub Container Registry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI and release | push of a version tag |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub Releases | release published with the binaries |
| state change | Docker Hub | image of the version published |
| state change | GitHub Container Registry | ghcr.io/usememos/memos tags of the version published |
| returned value | Server | binaries built |
| returned value | Web app | dist built |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub Actions | CI and release | calendar tag YY.MM.N | attiva | .github/workflows/release.yml:5 | tags: |
| 2 | CI and release | Web app | release build of the front end | chiama | .github/workflows/release.yml:78 | run: pnpm release |
| 3 | CI and release | Server | compilation of the binaries for each platform | chiama | .github/workflows/release.yml:135 | go build |
| 4 | CI and release | GitHub Releases | packaged binaries and checksums | trasferisce | .github/workflows/release.yml:218 | softprops/action-gh-release@v2 |
| 5 | CI and release | Docker Hub | image of the version | trasferisce | .github/workflows/release.yml:284 | name=neosmemo/memos,push-by-digest=true |
| 6 | CI and release | GitHub Container Registry | release tags of the image | trasferisce | .github/workflows/release.yml:341 | ghcr.io/usememos/memos:${tag} |

### Upgrade check from the stable version

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub Actions, CI and release, Database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI and release | pull request towards main or the release workflow |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Database | outcome of the upgrade on SQLite, MySQL and PostgreSQL |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub Actions | CI and release | pull request that touches store, migrations or image, or a call from the release | attiva | .github/workflows/upgrade-smoke.yml:12 | workflow_call: |
| 2 | CI and release | Database | migration and upgrade tests on the three drivers | chiama | .github/workflows/upgrade-smoke.yml:64 | go test -v -timeout 30m -run 'TestMigration\|TestUpgrade\|TestFreshInstall' ./store/test/... |

### Demo deployment

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | CI and release, Render |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI and release | workflow started by hand (workflow_dispatch) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Render | deploy of the demo started |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CI and release | Render | request to the deploy hook | chiama | .github/workflows/demo-deploy.yml:12 | curl -X POST |

### Installation from a release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | CI and release, GitHub Releases |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CI and release | scripts/install.sh on the machine of whoever installs |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | GitHub Releases | binary verified and installed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub Releases | CI and release | binary of the platform and checksums | legge | scripts/install.sh:269 | releases/download/${tag} |

### API contract between server and web app

| field | value |
| --- | --- |
| area | esercizio |
| types | dati |
| nodes | Protobuf definitions, Server, API client |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Protobuf definitions | a proto file changes and the code is regenerated |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Server | Go copy of the contract |
| state change | API client | TypeScript copy of the contract |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Protobuf definitions | Server | services and messages of the API, as generated Go code | stessa informazione | server/api/connect_handler.go:41 | apiconnect.NewMemoServiceHandler |
| 2 | Protobuf definitions | API client | services and messages of the API, as generated TypeScript | stessa informazione | web/src/connect.ts:10 | ./types/proto/api/memo_service_pb |

### Default endpoints of the AI providers

| field | value |
| --- | --- |
| area | amministrazione |
| types | dati |
| nodes | Instance API, Transcription API, Settings |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Instance API | the default value written in core/instancesetting (DefaultOpenAIEndpoint, DefaultGeminiEndpoint) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Transcription API | copy in the client of the provider |
| shown value | Settings | copy shown in the AI section |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Instance API | Transcription API | default endpoint of OpenAI | stessa informazione | provider/ai/stt/openai/openai.go:20 | defaultEndpoint = "https://api.openai.com/v1" |
| 2 | Instance API | Settings | default endpoints of OpenAI and Gemini | stessa informazione | web/src/components/Settings/AISection.tsx:577 | https://api.openai.com/v1 |

### Size limit of the audio to transcribe

| field | value |
| --- | --- |
| area | funzioni principali |
| types | dati |
| nodes | Transcription API, Memo editor |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Transcription API | the server constant maxTranscriptionAudioSizeBytes |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Memo editor | an audio that is too large is refused before it is sent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Transcription API | Memo editor | 25 MiB limit of the audio | stessa informazione | web/src/components/MemoEditor/edit/services/transcriptionService.ts:8 | Mirrors maxTranscriptionAudioSizeBytes in server/api/ai_service.go |

### Server port in development

| field | value |
| --- | --- |
| area | esercizio |
| types | dati |
| nodes | Command line, Web app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Command line | the default port of the memos command (viper.SetDefault port 8081) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Web app | dev proxy pointed at the same port |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Command line | Web app | port 8081 to which the Vite dev server forwards API and files | stessa informazione | web/vite.config.mts:7 | devProxyServer = "http://localhost:8081" |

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
| go-module | . | go.mod |
| npm-package | web | web/package.json |
| buf-module | proto | proto/buf.yaml |

## 6. Modules

| name | kind | type | root | tool | manifest | lockfile | languages | toolchains | technologies | entry | embeds | start | start_in_image | test | lint | build | runnable | description | out_dir | generates |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/usememos/memos | go-module | service | . | go | go.mod | go.sum | go, sql, shell | `[{"tool": "go", "version": "1.27.2", "declared_in": "go.mod:3"}, {"tool": "go", "version": "1.27.2", "declared_in": "scripts/Dockerfile:1"}, {"tool": "golangci-lint", "version": "v2.14.0", "declared_in": ".github/workflows/backend-tests.yml:42"}]` | go, connect, grpc-gateway, grpc, protobuf, cobra, viper, sqlite, postgres, mysql, aws-sdk-go-v2, openai, genai, mcp-go-sdk, goldmark, cel-go, golang-jwt, oauth2, bcrypt, imaging, yaml, ebml-go, opus, godotenv, gofakes3, testify, testcontainers, golangci-lint, docker, docker-compose, github-actions | cmd/memos/main.go | server/frontend/dist, proto/gen/openapi.yaml, store/migration, store/seed | `{"command": "go run -buildvcs=true ./cmd/memos --port 8081", "declared_in": "AGENTS.md:39", "from_docs": true, "port": 8081}` | `{"command": "/usr/local/memos/entrypoint.sh /usr/local/memos/memos", "declared_in": "scripts/Dockerfile:57", "port": 5230}` | `{"command": "go test -v -race -coverprofile=coverage.out -covermode=atomic ./server/...", "declared_in": ".github/workflows/backend-tests.yml:69", "groups": ["store", "server", "internal", "other"]}` | `{"command": "golangci-lint run", "declared_in": "AGENTS.md:49", "from_docs": true, "in_ci": {"action": "golangci/golangci-lint-action@v9", "version": "v2.14.0", "args": "--timeout=3m", "declared_in": ".github/workflows/backend-tests.yml:40"}}` | `{"command": "go build -o \"$OUTPUT\" ./cmd/memos", "declared_in": "scripts/build.sh:28"}` | yes | Go back end of Memos, a self-hosted note-taking app: the Connect and gRPC-gateway API, the stores and the embedded front-end build, in one binary. |  |  |
| memos | npm-package | web | web | pnpm | web/package.json | web/pnpm-lock.yaml | typescript, tsx, css, markup | `[{"tool": "pnpm", "version": "11.0.1", "declared_in": "web/package.json:4"}, {"tool": "node", "version": ">=24", "declared_in": "web/package.json:6"}, {"tool": "node", "version": "24", "declared_in": ".github/actions/setup-web/action.yml:16"}]` | react, react-compiler, vite, vitest, tailwindcss, base-ui, react-router, connect, connect-web, protobuf, tanstack-query, i18next, react-i18next, leaflet, maplibre-gl, katex, dompurify, lucide-react, class-variance-authority, clsx, tailwind-merge, dayjs, lodash-es, exifr, html-to-image, @usememos/ui, @usememos/editor, @usememos/canvas, biome, typescript, testing-library, jsdom, pnpm | web/src/main.tsx |  | `{"command": "vite", "declared_in": "web/package.json:9", "port": 3001, "port_in": "web/vite.config.mts:18"}` |  | `{"command": "vitest run", "declared_in": "web/package.json:15"}` | `{"command": "tsc --noEmit --skipLibCheck && biome check src tests", "declared_in": "web/package.json:12"}` | `{"command": "vite build --mode release --outDir=../server/frontend/dist --emptyOutDir", "declared_in": "web/package.json:11"}` | yes | React and TypeScript web app of Memos, built with Vite. | server/frontend/dist |  |
|  | buf-module | library | proto | buf | proto/buf.yaml | proto/buf.lock | protobuf |  | buf, protobuf, protobuf-es, grpc, connect, grpc-gateway, openapi |  |  |  |  |  | `{"command": "buf lint", "declared_in": ".github/workflows/proto-linter.yml:29"}` |  | no | Buf module of the protobuf API and store definitions, from which the Go, TypeScript and OpenAPI code is generated. |  | `[{"plugin": "buf.build/protocolbuffers/go", "out": "proto/gen", "declared_in": "proto/buf.gen.yaml:11"}, {"plugin": "buf.build/grpc/go", "out": "proto/gen", "declared_in": "proto/buf.gen.yaml:14"}, {"plugin": "buf.build/connectrpc/go:v1.20.0", "out": "proto/gen", "declared_in": "proto/buf.gen.yaml:17"}, {"plugin": "buf.build/grpc-ecosystem/gateway", "out": "proto/gen", "declared_in": "proto/buf.gen.yaml:20"}, {"plugin": "buf.build/community/google-gnostic-openapi", "out": "proto/gen", "declared_in": "proto/buf.gen.yaml:23"}, {"plugin": "buf.build/bufbuild/es:v2.12.1", "out": "web/src/types/proto", "declared_in": "proto/buf.gen.yaml:26"}]` |

## 7. Edges between modules

| kind | from | to | declared_in | at | via |
| --- | --- | --- | --- | --- | --- |
| connect | memos | github.com/usememos/memos | web/vite.config.mts:30, web/vite.config.mts:7 | web/src/connect.ts:184 | same origin (window.location.origin); in development the Vite proxy sends /memos.api to http://localhost:8081 |
| http | memos | github.com/usememos/memos | web/vite.config.mts:20, web/vite.config.mts:34 | web/src/hooks/useLiveMemoRefresh.ts:402 | relative URLs /api/sse and /file/...; in development the Vite proxy sends /api and /file to http://localhost:8081 |
| embedded build | memos | github.com/usememos/memos | server/frontend/frontend.go:20 | web/package.json:11 | pnpm release writes the SPA into server/frontend/dist, which go:embed bakes into the binary |
| generates | proto | github.com/usememos/memos | proto/buf.gen.yaml:9 | proto/buf.gen.yaml:12 | Go messages, gRPC stubs, Connect handlers, gateway and OpenAPI into proto/gen (checked in) |
| generates | proto | memos | proto/buf.gen.yaml:26 | proto/buf.gen.yaml:27 | TypeScript messages and service descriptors into web/src/types/proto (checked in) |

## 8. External services and projects

| name | type | declared_in | registry | used_by | url | when |
| --- | --- | --- | --- | --- | --- | --- |
|  | database | go.mod:48, store/db/sqlite/sqlite.go:61 | sqlite | store/db/sqlite/sqlite.go::NewDB |  |  |
|  | database | go.mod:21, store/db/postgres/postgres.go:27 | postgresql | store/db/postgres/postgres.go::NewDB |  |  |
|  | database | go.mod:14, store/db/mysql/mysql.go:35 | mysql | store/db/mysql/mysql.go::NewDB |  |  |
|  | servizio o API | go.mod, provider/storage/s3/s3.go:78 | aws.s3 | provider/storage/s3/s3.go::Driver.UploadObject, provider/storage/s3/s3.go::Driver.GetObjectStream, provider/storage/s3/s3.go::Driver.DeleteObject, server/api/attachment_service_storage.go::saveAttachmentContent, server/fileserver/fileserver.go::FileServerService.streamS3Object |  |  |
|  | servizio o API | go.mod, provider/ai/stt/openai/openai.go:20, core/instancesetting/instancesetting.go:28 | openai | provider/ai/stt/openai/openai.go::Transcriber.Transcribe, server/api/ai_service.go::APIService.Transcribe |  |  |
| Gemini AI | servizio o API | go.mod, provider/ai/audiollm/gemini/gemini.go:22, core/instancesetting/instancesetting.go:29 | geminiai | provider/ai/audiollm/gemini/gemini.go::New, server/api/ai_service.go::APIService.Transcribe | https://generativelanguage.googleapis.com/v1beta |  |
| OAuth2 provider | autenticazione | go.mod, provider/idp/oauth2/oauth2.go:48, web/src/components/CreateIdentityProviderDialog.tsx:35 |  | provider/idp/oauth2/oauth2.go::IdentityProvider.ExchangeToken, provider/idp/oauth2/oauth2.go::IdentityProvider.UserInfo, server/api/auth_service_sso.go::APIService.resolveSSOIdentity, web/src/utils/sso.ts::signInWithSSO |  |  |
| SMTP server | servizio o API | internal/email/config.go:12, internal/email/client.go:95 |  | internal/email/client.go::Client.Send, core/notification/email.go::EmailDispatcher.DispatchInboxEmail, core/notification/email.go::SendTestEmail |  |  |
| Webhook destination | servizio o API | internal/webhook/webhook.go:147 |  | internal/webhook/webhook.go::Post, server/api/memo_service_webhooks.go::APIService.dispatchMemoRelatedWebhook, server/api/memo_service_webhooks.go::APIService.DispatchMemoCommentCreatedWebhook |  |  |
| Linked web pages | servizio o API | internal/linkmeta/html_meta.go:239 |  | internal/linkmeta/html_meta.go::HTMLMetaFetcher.fetch, internal/linkmeta/html_meta.go::HTMLMetaFetcher.fetchOEmbed, server/api/memo_service_link_metadata.go::APIService.buildLinkMetadata |  |  |
| OpenFreeMap | servizio o API | web/src/components/map/BasemapLayer.tsx:11 |  | web/src/components/map/BasemapLayer.tsx::basemapStyle | https://tiles.openfreemap.org |  |
| OpenStreetMap | servizio o API | web/src/components/map/map-utils.tsx:5, web/src/components/map/useReverseGeocoding.ts:4 |  | web/src/components/map/map-utils.tsx:10, web/src/components/map/useReverseGeocoding.ts::useReverseGeocoding | https://tile.openstreetmap.org and https://nominatim.openstreetmap.org |  |
| Cloudflare Turnstile | servizio o API | web/src/components/ChallengeWidget.tsx:21 | cloudflare.turnstile | web/src/components/ChallengeWidget.tsx::loadProvider | https://challenges.cloudflare.com/turnstile/v0/api.js |  |
| hCaptcha | servizio o API | web/src/components/ChallengeWidget.tsx:22 | hcaptcha | web/src/components/ChallengeWidget.tsx::loadProvider | https://js.hcaptcha.com/1/api.js |  |
|  | servizio o API | .github/workflows, .github/actions | github.actions |  |  |  |
| Docker Hub | servizio o API | .github/workflows/build-canary-image.yml:92, .github/workflows/release.yml:284, scripts/compose.yaml:3 | docker-hub |  |  |  |
| GitHub Container Registry | servizio o API | .github/workflows/build-canary-image.yml:76, .github/workflows/build-canary-image.yml:131, .github/workflows/release.yml:341 |  |  |  |  |
| GitHub Releases | servizio o API | .github/workflows/release.yml:218, scripts/install.sh:52, scripts/install.sh:269 |  |  |  |  |
|  | servizio o API | .github/workflows/demo-deploy.yml:12 | render |  |  |  |
|  | servizio o API | .github/workflows/backend-tests.yml:84 | codecov |  |  |  |
| Buf Schema Registry | servizio o API | proto/buf.gen.yaml:11, proto/buf.yaml:3, proto/buf.lock |  |  | https://buf.build |  |
| unicode.org | servizio o API | markdown/parser/tagdata/main.go:27, web/scripts/generate-tag-unicode-data.mjs:7 |  | markdown/parser/tagdata/main.go::fetch, web/scripts/generate-tag-unicode-data.mjs::fetchText | https://www.unicode.org/Public/ | development time only: the generators of the tag Unicode tables |

## 9. Entry points

### route

| kind | module | method | path | transport | rpc | public | handler | delegates_to | at | literal | registered_at | also |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | github.com/usememos/memos | POST | /memos.api.InstanceService/GetInstanceProfile | connect | memos.api.InstanceService.GetInstanceProfile | yes | server/api/connect_services.go::ConnectServiceHandler.GetInstanceProfile | server/api/instance_service.go::APIService.GetInstanceProfile | proto/api/instance_service.proto:20 | rpc GetInstanceProfile( |  |  |
|  | github.com/usememos/memos | GET | /api/instance/profile | grpc-gateway | memos.api.InstanceService.GetInstanceProfile | yes | server/api/instance_service.go::APIService.GetInstanceProfile |  | proto/api/instance_service.proto:21 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.InstanceService/GetInstanceSetting | connect | memos.api.InstanceService.GetInstanceSetting | yes | server/api/connect_services.go::ConnectServiceHandler.GetInstanceSetting | server/api/instance_service.go::APIService.GetInstanceSetting | proto/api/instance_service.proto:26 | rpc GetInstanceSetting( |  |  |
|  | github.com/usememos/memos | GET | /api/{name=instance/settings/*} | grpc-gateway | memos.api.InstanceService.GetInstanceSetting | yes | server/api/instance_service.go::APIService.GetInstanceSetting |  | proto/api/instance_service.proto:27 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.InstanceService/BatchGetInstanceSettings | connect | memos.api.InstanceService.BatchGetInstanceSettings | yes | server/api/connect_services.go::ConnectServiceHandler.BatchGetInstanceSettings | server/api/instance_service.go::APIService.BatchGetInstanceSettings | proto/api/instance_service.proto:33 | rpc BatchGetInstanceSettings( |  |  |
|  | github.com/usememos/memos | POST | /api/instance/settings:batchGet | grpc-gateway | memos.api.InstanceService.BatchGetInstanceSettings | yes | server/api/instance_service.go::APIService.BatchGetInstanceSettings |  | proto/api/instance_service.proto:35 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.InstanceService/UpdateInstanceSetting | connect | memos.api.InstanceService.UpdateInstanceSetting |  | server/api/connect_services.go::ConnectServiceHandler.UpdateInstanceSetting | server/api/instance_service.go::APIService.UpdateInstanceSetting | proto/api/instance_service.proto:42 | rpc UpdateInstanceSetting( |  |  |
|  | github.com/usememos/memos | PATCH | /api/{instance_setting.name=instance/settings/*} | grpc-gateway | memos.api.InstanceService.UpdateInstanceSetting |  | server/api/instance_service.go::APIService.UpdateInstanceSetting |  | proto/api/instance_service.proto:44 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.InstanceService/TestInstanceEmailSetting | connect | memos.api.InstanceService.TestInstanceEmailSetting |  | server/api/connect_services.go::ConnectServiceHandler.TestInstanceEmailSetting | server/api/instance_service.go::APIService.TestInstanceEmailSetting | proto/api/instance_service.proto:51 | rpc TestInstanceEmailSetting( |  |  |
|  | github.com/usememos/memos | POST | /api/instance/settings/notification:testEmail | grpc-gateway | memos.api.InstanceService.TestInstanceEmailSetting |  | server/api/instance_service.go::APIService.TestInstanceEmailSetting |  | proto/api/instance_service.proto:53 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.InstanceService/GetInstanceStats | connect | memos.api.InstanceService.GetInstanceStats |  | server/api/connect_services.go::ConnectServiceHandler.GetInstanceStats | server/api/instance_stats.go::APIService.GetInstanceStats | proto/api/instance_service.proto:59 | rpc GetInstanceStats( |  |  |
|  | github.com/usememos/memos | GET | /api/instance/stats | grpc-gateway | memos.api.InstanceService.GetInstanceStats |  | server/api/instance_stats.go::APIService.GetInstanceStats |  | proto/api/instance_service.proto:60 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.InstanceService/GetConfigurationStatus | connect | memos.api.InstanceService.GetConfigurationStatus |  | server/api/connect_services.go::ConnectServiceHandler.GetConfigurationStatus | server/api/instance_service_configuration.go::APIService.GetConfigurationStatus | proto/api/instance_service.proto:65 | rpc GetConfigurationStatus( |  |  |
|  | github.com/usememos/memos | GET | /api/instance/configuration | grpc-gateway | memos.api.InstanceService.GetConfigurationStatus |  | server/api/instance_service_configuration.go::APIService.GetConfigurationStatus |  | proto/api/instance_service.proto:66 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.AuthService/SignIn | connect | memos.api.AuthService.SignIn | yes | server/api/connect_services.go::ConnectServiceHandler.SignIn | server/api/auth_service.go::APIService.SignIn | proto/api/auth_service.proto:19 | rpc SignIn( |  |  |
|  | github.com/usememos/memos | POST | /api/auth/signin | grpc-gateway | memos.api.AuthService.SignIn | yes | server/api/auth_service.go::APIService.SignIn |  | proto/api/auth_service.proto:21 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.AuthService/RefreshToken | connect | memos.api.AuthService.RefreshToken | yes | server/api/connect_services.go::ConnectServiceHandler.RefreshToken | server/api/auth_service_session.go::APIService.RefreshToken | proto/api/auth_service.proto:30 | rpc RefreshToken( |  |  |
|  | github.com/usememos/memos | POST | /api/auth/refresh | grpc-gateway | memos.api.AuthService.RefreshToken | yes | server/api/auth_service_session.go::APIService.RefreshToken |  | proto/api/auth_service.proto:32 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.AuthService/GetCurrentUser | connect | memos.api.AuthService.GetCurrentUser |  | server/api/connect_services.go::ConnectServiceHandler.GetCurrentUser | server/api/auth_service.go::APIService.GetCurrentUser | proto/api/auth_service.proto:40 | rpc GetCurrentUser( |  |  |
|  | github.com/usememos/memos | GET | /api/auth/me | grpc-gateway | memos.api.AuthService.GetCurrentUser |  | server/api/auth_service.go::APIService.GetCurrentUser |  | proto/api/auth_service.proto:41 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.AuthService/SignOut | connect | memos.api.AuthService.SignOut |  | server/api/connect_services.go::ConnectServiceHandler.SignOut | server/api/auth_service_session.go::APIService.SignOut | proto/api/auth_service.proto:46 | rpc SignOut( |  |  |
|  | github.com/usememos/memos | POST | /api/auth/signout | grpc-gateway | memos.api.AuthService.SignOut |  | server/api/auth_service_session.go::APIService.SignOut |  | proto/api/auth_service.proto:47 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.UserService/ListUsers | connect | memos.api.UserService.ListUsers |  | server/api/connect_services.go::ConnectServiceHandler.ListUsers | server/api/user_service.go::APIService.ListUsers | proto/api/user_service.proto:23 | rpc ListUsers( |  |  |
|  | github.com/usememos/memos | GET | /api/users | grpc-gateway | memos.api.UserService.ListUsers |  | server/api/user_service.go::APIService.ListUsers |  | proto/api/user_service.proto:24 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.UserService/GetUser | connect | memos.api.UserService.GetUser | yes | server/api/connect_services.go::ConnectServiceHandler.GetUser | server/api/user_service.go::APIService.GetUser | proto/api/user_service.proto:28 | rpc GetUser( |  |  |
|  | github.com/usememos/memos | GET | /api/{name=users/*} | grpc-gateway | memos.api.UserService.GetUser | yes | server/api/user_service.go::APIService.GetUser |  | proto/api/user_service.proto:29 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.UserService/BatchGetUsers | connect | memos.api.UserService.BatchGetUsers | yes | server/api/connect_services.go::ConnectServiceHandler.BatchGetUsers | server/api/user_service.go::APIService.BatchGetUsers | proto/api/user_service.proto:35 | rpc BatchGetUsers( |  |  |
|  | github.com/usememos/memos | POST | /api/users:batchGet | grpc-gateway | memos.api.UserService.BatchGetUsers | yes | server/api/user_service.go::APIService.BatchGetUsers |  | proto/api/user_service.proto:37 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.UserService/CreateUser | connect | memos.api.UserService.CreateUser | yes | server/api/connect_services.go::ConnectServiceHandler.CreateUser | server/api/user_service.go::APIService.CreateUser | proto/api/user_service.proto:45 | rpc CreateUser( |  |  |
|  | github.com/usememos/memos | POST | /api/users | grpc-gateway | memos.api.UserService.CreateUser | yes | server/api/user_service.go::APIService.CreateUser |  | proto/api/user_service.proto:47 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.UserService/UpdateUser | connect | memos.api.UserService.UpdateUser |  | server/api/connect_services.go::ConnectServiceHandler.UpdateUser | server/api/user_service.go::APIService.UpdateUser | proto/api/user_service.proto:55 | rpc UpdateUser( |  |  |
|  | github.com/usememos/memos | PATCH | /api/{user.name=users/*} | grpc-gateway | memos.api.UserService.UpdateUser |  | server/api/user_service.go::APIService.UpdateUser |  | proto/api/user_service.proto:57 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.UserService/DeleteUser | connect | memos.api.UserService.DeleteUser |  | server/api/connect_services.go::ConnectServiceHandler.DeleteUser | server/api/user_service.go::APIService.DeleteUser | proto/api/user_service.proto:65 | rpc DeleteUser( |  |  |
|  | github.com/usememos/memos | DELETE | /api/{name=users/*} | grpc-gateway | memos.api.UserService.DeleteUser |  | server/api/user_service.go::APIService.DeleteUser |  | proto/api/user_service.proto:66 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.UserService/ListUserSettings | connect | memos.api.UserService.ListUserSettings |  | server/api/connect_services.go::ConnectServiceHandler.ListUserSettings | server/api/user_service_settings.go::APIService.ListUserSettings | proto/api/user_service.proto:73 | rpc ListUserSettings( |  |  |
|  | github.com/usememos/memos | GET | /api/{parent=users/*}/settings | grpc-gateway | memos.api.UserService.ListUserSettings |  | server/api/user_service_settings.go::APIService.ListUserSettings |  | proto/api/user_service.proto:74 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.UserService/GetUserSetting | connect | memos.api.UserService.GetUserSetting |  | server/api/connect_services.go::ConnectServiceHandler.GetUserSetting | server/api/user_service_settings.go::APIService.GetUserSetting | proto/api/user_service.proto:79 | rpc GetUserSetting( |  |  |
|  | github.com/usememos/memos | GET | /api/{name=users/*/settings/*} | grpc-gateway | memos.api.UserService.GetUserSetting |  | server/api/user_service_settings.go::APIService.GetUserSetting |  | proto/api/user_service.proto:80 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.UserService/UpdateUserSetting | connect | memos.api.UserService.UpdateUserSetting |  | server/api/connect_services.go::ConnectServiceHandler.UpdateUserSetting | server/api/user_service_settings.go::APIService.UpdateUserSetting | proto/api/user_service.proto:86 | rpc UpdateUserSetting( |  |  |
|  | github.com/usememos/memos | PATCH | /api/{user_setting.name=users/*/settings/*} | grpc-gateway | memos.api.UserService.UpdateUserSetting |  | server/api/user_service_settings.go::APIService.UpdateUserSetting |  | proto/api/user_service.proto:88 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.UserService/ListUserStats | connect | memos.api.UserService.ListUserStats | yes | server/api/connect_services.go::ConnectServiceHandler.ListUserStats | server/api/user_service_stats.go::APIService.ListUserStats | proto/api/user_service.proto:97 | rpc ListUserStats( |  |  |
|  | github.com/usememos/memos | GET | /api/{parent=users/*}/stats | grpc-gateway | memos.api.UserService.ListUserStats | yes | server/api/user_service_stats.go::APIService.ListUserStats |  | proto/api/user_service.proto:98 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.UserService/GetUserStats | connect | memos.api.UserService.GetUserStats | yes | server/api/connect_services.go::ConnectServiceHandler.GetUserStats | server/api/user_service_stats.go::APIService.GetUserStats | proto/api/user_service.proto:104 | rpc GetUserStats( |  |  |
|  | github.com/usememos/memos | GET | /api/{name=users/*}:getStats | grpc-gateway | memos.api.UserService.GetUserStats | yes | server/api/user_service_stats.go::APIService.GetUserStats |  | proto/api/user_service.proto:105 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.UserService/GetUserUsage | connect | memos.api.UserService.GetUserUsage |  | server/api/connect_services.go::ConnectServiceHandler.GetUserUsage | server/api/user_service_usage.go::APIService.GetUserUsage | proto/api/user_service.proto:111 | rpc GetUserUsage( |  |  |
|  | github.com/usememos/memos | GET | /api/{name=users/*/usage} | grpc-gateway | memos.api.UserService.GetUserUsage |  | server/api/user_service_usage.go::APIService.GetUserUsage |  | proto/api/user_service.proto:112 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.UserService/ListMemoViews | connect | memos.api.UserService.ListMemoViews |  | server/api/connect_services.go::ConnectServiceHandler.ListMemoViews | server/api/user_service_memo_views.go::APIService.ListMemoViews | proto/api/user_service.proto:119 | rpc ListMemoViews( |  |  |
|  | github.com/usememos/memos | GET | /api/{parent=users/*}/views | grpc-gateway | memos.api.UserService.ListMemoViews |  | server/api/user_service_memo_views.go::APIService.ListMemoViews |  | proto/api/user_service.proto:120 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.UserService/GetMemoView | connect | memos.api.UserService.GetMemoView |  | server/api/connect_services.go::ConnectServiceHandler.GetMemoView | server/api/user_service_memo_views.go::APIService.GetMemoView | proto/api/user_service.proto:125 | rpc GetMemoView( |  |  |
|  | github.com/usememos/memos | GET | /api/{name=users/*/views/*} | grpc-gateway | memos.api.UserService.GetMemoView |  | server/api/user_service_memo_views.go::APIService.GetMemoView |  | proto/api/user_service.proto:126 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.UserService/CreateMemoView | connect | memos.api.UserService.CreateMemoView |  | server/api/connect_services.go::ConnectServiceHandler.CreateMemoView | server/api/user_service_memo_views.go::APIService.CreateMemoView | proto/api/user_service.proto:131 | rpc CreateMemoView( |  |  |
|  | github.com/usememos/memos | POST | /api/{parent=users/*}/views | grpc-gateway | memos.api.UserService.CreateMemoView |  | server/api/user_service_memo_views.go::APIService.CreateMemoView |  | proto/api/user_service.proto:133 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.UserService/UpdateMemoView | connect | memos.api.UserService.UpdateMemoView |  | server/api/connect_services.go::ConnectServiceHandler.UpdateMemoView | server/api/user_service_memo_views.go::APIService.UpdateMemoView | proto/api/user_service.proto:140 | rpc UpdateMemoView( |  |  |
|  | github.com/usememos/memos | PATCH | /api/{memo_view.name=users/*/views/*} | grpc-gateway | memos.api.UserService.UpdateMemoView |  | server/api/user_service_memo_views.go::APIService.UpdateMemoView |  | proto/api/user_service.proto:142 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.UserService/DeleteMemoView | connect | memos.api.UserService.DeleteMemoView |  | server/api/connect_services.go::ConnectServiceHandler.DeleteMemoView | server/api/user_service_memo_views.go::APIService.DeleteMemoView | proto/api/user_service.proto:149 | rpc DeleteMemoView( |  |  |
|  | github.com/usememos/memos | DELETE | /api/{name=users/*/views/*} | grpc-gateway | memos.api.UserService.DeleteMemoView |  | server/api/user_service_memo_views.go::APIService.DeleteMemoView |  | proto/api/user_service.proto:150 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.UserService/ListUserNotifications | connect | memos.api.UserService.ListUserNotifications |  | server/api/connect_services.go::ConnectServiceHandler.ListUserNotifications | server/api/user_service_notifications.go::APIService.ListUserNotifications | proto/api/user_service.proto:157 | rpc ListUserNotifications( |  |  |
|  | github.com/usememos/memos | GET | /api/{parent=users/*}/notifications | grpc-gateway | memos.api.UserService.ListUserNotifications |  | server/api/user_service_notifications.go::APIService.ListUserNotifications |  | proto/api/user_service.proto:158 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.UserService/UpdateUserNotification | connect | memos.api.UserService.UpdateUserNotification |  | server/api/connect_services.go::ConnectServiceHandler.UpdateUserNotification | server/api/user_service_notifications.go::APIService.UpdateUserNotification | proto/api/user_service.proto:164 | rpc UpdateUserNotification( |  |  |
|  | github.com/usememos/memos | PATCH | /api/{notification.name=users/*/notifications/*} | grpc-gateway | memos.api.UserService.UpdateUserNotification |  | server/api/user_service_notifications.go::APIService.UpdateUserNotification |  | proto/api/user_service.proto:166 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.UserService/DeleteUserNotification | connect | memos.api.UserService.DeleteUserNotification |  | server/api/connect_services.go::ConnectServiceHandler.DeleteUserNotification | server/api/user_service_notifications.go::APIService.DeleteUserNotification | proto/api/user_service.proto:174 | rpc DeleteUserNotification( |  |  |
|  | github.com/usememos/memos | DELETE | /api/{name=users/*/notifications/*} | grpc-gateway | memos.api.UserService.DeleteUserNotification |  | server/api/user_service_notifications.go::APIService.DeleteUserNotification |  | proto/api/user_service.proto:175 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.UserService/ListUserWebhooks | connect | memos.api.UserService.ListUserWebhooks |  | server/api/connect_services.go::ConnectServiceHandler.ListUserWebhooks | server/api/user_service_webhooks.go::APIService.ListUserWebhooks | proto/api/user_service.proto:180 | rpc ListUserWebhooks( |  |  |
|  | github.com/usememos/memos | GET | /api/{parent=users/*}/webhooks | grpc-gateway | memos.api.UserService.ListUserWebhooks |  | server/api/user_service_webhooks.go::APIService.ListUserWebhooks |  | proto/api/user_service.proto:181 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.UserService/CreateUserWebhook | connect | memos.api.UserService.CreateUserWebhook |  | server/api/connect_services.go::ConnectServiceHandler.CreateUserWebhook | server/api/user_service_webhooks.go::APIService.CreateUserWebhook | proto/api/user_service.proto:187 | rpc CreateUserWebhook( |  |  |
|  | github.com/usememos/memos | POST | /api/{parent=users/*}/webhooks | grpc-gateway | memos.api.UserService.CreateUserWebhook |  | server/api/user_service_webhooks.go::APIService.CreateUserWebhook |  | proto/api/user_service.proto:189 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.UserService/UpdateUserWebhook | connect | memos.api.UserService.UpdateUserWebhook |  | server/api/connect_services.go::ConnectServiceHandler.UpdateUserWebhook | server/api/user_service_webhooks.go::APIService.UpdateUserWebhook | proto/api/user_service.proto:196 | rpc UpdateUserWebhook( |  |  |
|  | github.com/usememos/memos | PATCH | /api/{webhook.name=users/*/webhooks/*} | grpc-gateway | memos.api.UserService.UpdateUserWebhook |  | server/api/user_service_webhooks.go::APIService.UpdateUserWebhook |  | proto/api/user_service.proto:198 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.UserService/DeleteUserWebhook | connect | memos.api.UserService.DeleteUserWebhook |  | server/api/connect_services.go::ConnectServiceHandler.DeleteUserWebhook | server/api/user_service_webhooks.go::APIService.DeleteUserWebhook | proto/api/user_service.proto:205 | rpc DeleteUserWebhook( |  |  |
|  | github.com/usememos/memos | DELETE | /api/{name=users/*/webhooks/*} | grpc-gateway | memos.api.UserService.DeleteUserWebhook |  | server/api/user_service_webhooks.go::APIService.DeleteUserWebhook |  | proto/api/user_service.proto:206 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.UserService/GetUserWebhookSigningSecret | connect | memos.api.UserService.GetUserWebhookSigningSecret |  | server/api/connect_services.go::ConnectServiceHandler.GetUserWebhookSigningSecret | server/api/user_service_webhooks.go::APIService.GetUserWebhookSigningSecret | proto/api/user_service.proto:213 | rpc GetUserWebhookSigningSecret( |  |  |
|  | github.com/usememos/memos | GET | /api/{name=users/*/webhooks/*}:getSigningSecret | grpc-gateway | memos.api.UserService.GetUserWebhookSigningSecret |  | server/api/user_service_webhooks.go::APIService.GetUserWebhookSigningSecret |  | proto/api/user_service.proto:214 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.UserService/ListLinkedIdentities | connect | memos.api.UserService.ListLinkedIdentities |  | server/api/connect_services.go::ConnectServiceHandler.ListLinkedIdentities | server/api/user_service_identities.go::APIService.ListLinkedIdentities | proto/api/user_service.proto:220 | rpc ListLinkedIdentities( |  |  |
|  | github.com/usememos/memos | GET | /api/{parent=users/*}/linkedIdentities | grpc-gateway | memos.api.UserService.ListLinkedIdentities |  | server/api/user_service_identities.go::APIService.ListLinkedIdentities |  | proto/api/user_service.proto:221 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.UserService/GetLinkedIdentity | connect | memos.api.UserService.GetLinkedIdentity |  | server/api/connect_services.go::ConnectServiceHandler.GetLinkedIdentity | server/api/user_service_identities.go::APIService.GetLinkedIdentity | proto/api/user_service.proto:227 | rpc GetLinkedIdentity( |  |  |
|  | github.com/usememos/memos | GET | /api/{name=users/*/linkedIdentities/*} | grpc-gateway | memos.api.UserService.GetLinkedIdentity |  | server/api/user_service_identities.go::APIService.GetLinkedIdentity |  | proto/api/user_service.proto:228 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.UserService/CreateLinkedIdentity | connect | memos.api.UserService.CreateLinkedIdentity |  | server/api/connect_services.go::ConnectServiceHandler.CreateLinkedIdentity | server/api/user_service_identities.go::APIService.CreateLinkedIdentity | proto/api/user_service.proto:234 | rpc CreateLinkedIdentity( |  |  |
|  | github.com/usememos/memos | POST | /api/{parent=users/*}/linkedIdentities | grpc-gateway | memos.api.UserService.CreateLinkedIdentity |  | server/api/user_service_identities.go::APIService.CreateLinkedIdentity |  | proto/api/user_service.proto:236 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.UserService/DeleteLinkedIdentity | connect | memos.api.UserService.DeleteLinkedIdentity |  | server/api/connect_services.go::ConnectServiceHandler.DeleteLinkedIdentity | server/api/user_service_identities.go::APIService.DeleteLinkedIdentity | proto/api/user_service.proto:244 | rpc DeleteLinkedIdentity( |  |  |
|  | github.com/usememos/memos | DELETE | /api/{name=users/*/linkedIdentities/*} | grpc-gateway | memos.api.UserService.DeleteLinkedIdentity |  | server/api/user_service_identities.go::APIService.DeleteLinkedIdentity |  | proto/api/user_service.proto:245 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.UserService/ListPersonalAccessTokens | connect | memos.api.UserService.ListPersonalAccessTokens |  | server/api/connect_services.go::ConnectServiceHandler.ListPersonalAccessTokens | server/api/user_service_access_tokens.go::APIService.ListPersonalAccessTokens | proto/api/user_service.proto:253 | rpc ListPersonalAccessTokens( |  |  |
|  | github.com/usememos/memos | GET | /api/{parent=users/*}/personalAccessTokens | grpc-gateway | memos.api.UserService.ListPersonalAccessTokens |  | server/api/user_service_access_tokens.go::APIService.ListPersonalAccessTokens |  | proto/api/user_service.proto:254 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.UserService/CreatePersonalAccessToken | connect | memos.api.UserService.CreatePersonalAccessToken |  | server/api/connect_services.go::ConnectServiceHandler.CreatePersonalAccessToken | server/api/user_service_access_tokens.go::APIService.CreatePersonalAccessToken | proto/api/user_service.proto:261 | rpc CreatePersonalAccessToken( |  |  |
|  | github.com/usememos/memos | POST | /api/{parent=users/*}/personalAccessTokens | grpc-gateway | memos.api.UserService.CreatePersonalAccessToken |  | server/api/user_service_access_tokens.go::APIService.CreatePersonalAccessToken |  | proto/api/user_service.proto:263 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.UserService/DeletePersonalAccessToken | connect | memos.api.UserService.DeletePersonalAccessToken |  | server/api/connect_services.go::ConnectServiceHandler.DeletePersonalAccessToken | server/api/user_service_access_tokens.go::APIService.DeletePersonalAccessToken | proto/api/user_service.proto:270 | rpc DeletePersonalAccessToken( |  |  |
|  | github.com/usememos/memos | DELETE | /api/{name=users/*/personalAccessTokens/*} | grpc-gateway | memos.api.UserService.DeletePersonalAccessToken |  | server/api/user_service_access_tokens.go::APIService.DeletePersonalAccessToken |  | proto/api/user_service.proto:271 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.UserService/ImportMemos | connect | memos.api.UserService.ImportMemos |  | server/api/connect_services.go::ConnectServiceHandler.ImportMemos | server/api/user_service_memo_transfer.go::APIService.ImportMemos | proto/api/user_service.proto:282 | rpc ImportMemos( |  |  |
|  | github.com/usememos/memos | POST | /api/{name=users/*}:importMemos | grpc-gateway | memos.api.UserService.ImportMemos |  | server/api/user_service_memo_transfer.go::APIService.ImportMemos |  | proto/api/user_service.proto:284 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.MemoService/ListMemos | connect | memos.api.MemoService.ListMemos | yes | server/api/connect_services.go::ConnectServiceHandler.ListMemos | server/api/memo_service.go::APIService.ListMemos | proto/api/memo_service.proto:22 | rpc ListMemos( |  |  |
|  | github.com/usememos/memos | GET | /api/memos | grpc-gateway | memos.api.MemoService.ListMemos | yes | server/api/memo_service.go::APIService.ListMemos |  | proto/api/memo_service.proto:23 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.MemoService/GetMemo | connect | memos.api.MemoService.GetMemo | yes | server/api/connect_services.go::ConnectServiceHandler.GetMemo | server/api/memo_service.go::APIService.GetMemo | proto/api/memo_service.proto:28 | rpc GetMemo( |  |  |
|  | github.com/usememos/memos | GET | /api/{name=memos/*} | grpc-gateway | memos.api.MemoService.GetMemo | yes | server/api/memo_service.go::APIService.GetMemo |  | proto/api/memo_service.proto:29 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.MemoService/CreateMemo | connect | memos.api.MemoService.CreateMemo |  | server/api/connect_services.go::ConnectServiceHandler.CreateMemo | server/api/memo_service.go::APIService.CreateMemo | proto/api/memo_service.proto:36 | rpc CreateMemo( |  |  |
|  | github.com/usememos/memos | POST | /api/memos | grpc-gateway | memos.api.MemoService.CreateMemo |  | server/api/memo_service.go::APIService.CreateMemo |  | proto/api/memo_service.proto:38 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.MemoService/UpdateMemo | connect | memos.api.MemoService.UpdateMemo |  | server/api/connect_services.go::ConnectServiceHandler.UpdateMemo | server/api/memo_service.go::APIService.UpdateMemo | proto/api/memo_service.proto:46 | rpc UpdateMemo( |  |  |
|  | github.com/usememos/memos | PATCH | /api/{memo.name=memos/*} | grpc-gateway | memos.api.MemoService.UpdateMemo |  | server/api/memo_service.go::APIService.UpdateMemo |  | proto/api/memo_service.proto:48 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.MemoService/DeleteMemo | connect | memos.api.MemoService.DeleteMemo |  | server/api/connect_services.go::ConnectServiceHandler.DeleteMemo | server/api/memo_service.go::APIService.DeleteMemo | proto/api/memo_service.proto:57 | rpc DeleteMemo( |  |  |
|  | github.com/usememos/memos | DELETE | /api/{name=memos/*} | grpc-gateway | memos.api.MemoService.DeleteMemo |  | server/api/memo_service.go::APIService.DeleteMemo |  | proto/api/memo_service.proto:58 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.MemoService/ListMemoAttachments | connect | memos.api.MemoService.ListMemoAttachments | yes | server/api/connect_services.go::ConnectServiceHandler.ListMemoAttachments | server/api/memo_attachment_service.go::APIService.ListMemoAttachments | proto/api/memo_service.proto:64 | rpc ListMemoAttachments( |  |  |
|  | github.com/usememos/memos | GET | /api/{parent=memos/*}/attachments | grpc-gateway | memos.api.MemoService.ListMemoAttachments | yes | server/api/memo_attachment_service.go::APIService.ListMemoAttachments |  | proto/api/memo_service.proto:65 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.MemoService/SetMemoAttachments | connect | memos.api.MemoService.SetMemoAttachments |  | server/api/connect_services.go::ConnectServiceHandler.SetMemoAttachments | server/api/memo_attachment_service.go::APIService.SetMemoAttachments | proto/api/memo_service.proto:73 | rpc SetMemoAttachments( |  |  |
|  | github.com/usememos/memos | PATCH | /api/{name=memos/*}/attachments | grpc-gateway | memos.api.MemoService.SetMemoAttachments |  | server/api/memo_attachment_service.go::APIService.SetMemoAttachments |  | proto/api/memo_service.proto:75 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.MemoService/ListMemoRelations | connect | memos.api.MemoService.ListMemoRelations | yes | server/api/connect_services.go::ConnectServiceHandler.ListMemoRelations | server/api/memo_relation_service.go::APIService.ListMemoRelations | proto/api/memo_service.proto:83 | rpc ListMemoRelations( |  |  |
|  | github.com/usememos/memos | GET | /api/{parent=memos/*}/relations | grpc-gateway | memos.api.MemoService.ListMemoRelations | yes | server/api/memo_relation_service.go::APIService.ListMemoRelations |  | proto/api/memo_service.proto:84 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.MemoService/SetMemoRelations | connect | memos.api.MemoService.SetMemoRelations |  | server/api/connect_services.go::ConnectServiceHandler.SetMemoRelations | server/api/memo_relation_service.go::APIService.SetMemoRelations | proto/api/memo_service.proto:92 | rpc SetMemoRelations( |  |  |
|  | github.com/usememos/memos | PATCH | /api/{name=memos/*}/relations | grpc-gateway | memos.api.MemoService.SetMemoRelations |  | server/api/memo_relation_service.go::APIService.SetMemoRelations |  | proto/api/memo_service.proto:94 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.MemoService/ListMemoComments | connect | memos.api.MemoService.ListMemoComments | yes | server/api/connect_services.go::ConnectServiceHandler.ListMemoComments | server/api/memo_service_comments.go::APIService.ListMemoComments | proto/api/memo_service.proto:102 | rpc ListMemoComments( |  |  |
|  | github.com/usememos/memos | GET | /api/{parent=memos/*}/comments | grpc-gateway | memos.api.MemoService.ListMemoComments | yes | server/api/memo_service_comments.go::APIService.ListMemoComments |  | proto/api/memo_service.proto:103 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.MemoService/CreateMemoComment | connect | memos.api.MemoService.CreateMemoComment |  | server/api/connect_services.go::ConnectServiceHandler.CreateMemoComment | server/api/memo_service_comments.go::APIService.CreateMemoComment | proto/api/memo_service.proto:111 | rpc CreateMemoComment( |  |  |
|  | github.com/usememos/memos | POST | /api/{parent=memos/*}/comments | grpc-gateway | memos.api.MemoService.CreateMemoComment |  | server/api/memo_service_comments.go::APIService.CreateMemoComment |  | proto/api/memo_service.proto:113 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.MemoService/ListMemoReactions | connect | memos.api.MemoService.ListMemoReactions | yes | server/api/connect_services.go::ConnectServiceHandler.ListMemoReactions | server/api/reaction_service.go::APIService.ListMemoReactions | proto/api/memo_service.proto:121 | rpc ListMemoReactions( |  |  |
|  | github.com/usememos/memos | GET | /api/{parent=memos/*}/reactions | grpc-gateway | memos.api.MemoService.ListMemoReactions | yes | server/api/reaction_service.go::APIService.ListMemoReactions |  | proto/api/memo_service.proto:122 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.MemoService/DeleteMemoReaction | connect | memos.api.MemoService.DeleteMemoReaction |  | server/api/connect_services.go::ConnectServiceHandler.DeleteMemoReaction | server/api/reaction_service.go::APIService.DeleteMemoReaction | proto/api/memo_service.proto:128 | rpc DeleteMemoReaction( |  |  |
|  | github.com/usememos/memos | DELETE | /api/{name=memos/*/reactions/*} | grpc-gateway | memos.api.MemoService.DeleteMemoReaction |  | server/api/reaction_service.go::APIService.DeleteMemoReaction |  | proto/api/memo_service.proto:129 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.MemoService/UpsertMemoReaction | connect | memos.api.MemoService.UpsertMemoReaction |  | server/api/connect_services.go::ConnectServiceHandler.UpsertMemoReaction | server/api/reaction_service.go::APIService.UpsertMemoReaction | proto/api/memo_service.proto:135 | rpc UpsertMemoReaction( |  |  |
|  | github.com/usememos/memos | POST | /api/{parent=memos/*}/reactions | grpc-gateway | memos.api.MemoService.UpsertMemoReaction |  | server/api/reaction_service.go::APIService.UpsertMemoReaction |  | proto/api/memo_service.proto:137 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.MemoService/ListMemoShares | connect | memos.api.MemoService.ListMemoShares |  | server/api/connect_services.go::ConnectServiceHandler.ListMemoShares | server/api/memo_share_service.go::APIService.ListMemoShares | proto/api/memo_service.proto:145 | rpc ListMemoShares( |  |  |
|  | github.com/usememos/memos | GET | /api/{parent=memos/*}/shares | grpc-gateway | memos.api.MemoService.ListMemoShares |  | server/api/memo_share_service.go::APIService.ListMemoShares |  | proto/api/memo_service.proto:146 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.MemoService/CreateMemoShare | connect | memos.api.MemoService.CreateMemoShare |  | server/api/connect_services.go::ConnectServiceHandler.CreateMemoShare | server/api/memo_share_service.go::APIService.CreateMemoShare | proto/api/memo_service.proto:153 | rpc CreateMemoShare( |  |  |
|  | github.com/usememos/memos | POST | /api/{parent=memos/*}/shares | grpc-gateway | memos.api.MemoService.CreateMemoShare |  | server/api/memo_share_service.go::APIService.CreateMemoShare |  | proto/api/memo_service.proto:155 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.MemoService/DeleteMemoShare | connect | memos.api.MemoService.DeleteMemoShare |  | server/api/connect_services.go::ConnectServiceHandler.DeleteMemoShare | server/api/memo_share_service.go::APIService.DeleteMemoShare | proto/api/memo_service.proto:163 | rpc DeleteMemoShare( |  |  |
|  | github.com/usememos/memos | DELETE | /api/{name=memos/*/shares/*} | grpc-gateway | memos.api.MemoService.DeleteMemoShare |  | server/api/memo_share_service.go::APIService.DeleteMemoShare |  | proto/api/memo_service.proto:164 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.MemoService/GetSharedMemo | connect | memos.api.MemoService.GetSharedMemo | yes | server/api/connect_services.go::ConnectServiceHandler.GetSharedMemo | server/api/memo_share_service.go::APIService.GetSharedMemo | proto/api/memo_service.proto:170 | rpc GetSharedMemo( |  |  |
|  | github.com/usememos/memos | GET | /api/shares/{share_token}/memo | grpc-gateway | memos.api.MemoService.GetSharedMemo | yes | server/api/memo_share_service.go::APIService.GetSharedMemo |  | proto/api/memo_service.proto:171 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.MemoService/GetLinkMetadata | connect | memos.api.MemoService.GetLinkMetadata | yes | server/api/connect_services.go::ConnectServiceHandler.GetLinkMetadata | server/api/memo_service_link_metadata.go::APIService.GetLinkMetadata | proto/api/memo_service.proto:175 | rpc GetLinkMetadata( |  |  |
|  | github.com/usememos/memos | GET | /api/memos/-/linkMetadata | grpc-gateway | memos.api.MemoService.GetLinkMetadata | yes | server/api/memo_service_link_metadata.go::APIService.GetLinkMetadata |  | proto/api/memo_service.proto:176 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.MemoService/BatchGetLinkMetadata | connect | memos.api.MemoService.BatchGetLinkMetadata | yes | server/api/connect_services.go::ConnectServiceHandler.BatchGetLinkMetadata | server/api/memo_service_link_metadata.go::APIService.BatchGetLinkMetadata | proto/api/memo_service.proto:180 | rpc BatchGetLinkMetadata( |  |  |
|  | github.com/usememos/memos | POST | /api/memos/-/linkMetadata:batchGet | grpc-gateway | memos.api.MemoService.BatchGetLinkMetadata | yes | server/api/memo_service_link_metadata.go::APIService.BatchGetLinkMetadata |  | proto/api/memo_service.proto:182 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.SpaceService/ListSpaces | connect | memos.api.SpaceService.ListSpaces |  | server/api/connect_services.go::ConnectServiceHandler.ListSpaces | server/api/space_service.go::APIService.ListSpaces | proto/api/space_service.proto:17 | rpc ListSpaces( |  |  |
|  | github.com/usememos/memos | GET | /api/spaces | grpc-gateway | memos.api.SpaceService.ListSpaces |  | server/api/space_service.go::APIService.ListSpaces |  | proto/api/space_service.proto:18 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.SpaceService/GetSpace | connect | memos.api.SpaceService.GetSpace |  | server/api/connect_services.go::ConnectServiceHandler.GetSpace | server/api/space_service.go::APIService.GetSpace | proto/api/space_service.proto:24 | rpc GetSpace( |  |  |
|  | github.com/usememos/memos | GET | /api/{name=spaces/*} | grpc-gateway | memos.api.SpaceService.GetSpace |  | server/api/space_service.go::APIService.GetSpace |  | proto/api/space_service.proto:25 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.SpaceService/CreateSpace | connect | memos.api.SpaceService.CreateSpace |  | server/api/connect_services.go::ConnectServiceHandler.CreateSpace | server/api/space_service.go::APIService.CreateSpace | proto/api/space_service.proto:31 | rpc CreateSpace( |  |  |
|  | github.com/usememos/memos | POST | /api/spaces | grpc-gateway | memos.api.SpaceService.CreateSpace |  | server/api/space_service.go::APIService.CreateSpace |  | proto/api/space_service.proto:33 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.SpaceService/UpdateSpace | connect | memos.api.SpaceService.UpdateSpace |  | server/api/connect_services.go::ConnectServiceHandler.UpdateSpace | server/api/space_service.go::APIService.UpdateSpace | proto/api/space_service.proto:41 | rpc UpdateSpace( |  |  |
|  | github.com/usememos/memos | PATCH | /api/{space.name=spaces/*} | grpc-gateway | memos.api.SpaceService.UpdateSpace |  | server/api/space_service.go::APIService.UpdateSpace |  | proto/api/space_service.proto:43 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.SpaceService/DeleteSpace | connect | memos.api.SpaceService.DeleteSpace |  | server/api/connect_services.go::ConnectServiceHandler.DeleteSpace | server/api/space_service.go::APIService.DeleteSpace | proto/api/space_service.proto:52 | rpc DeleteSpace( |  |  |
|  | github.com/usememos/memos | DELETE | /api/{name=spaces/*} | grpc-gateway | memos.api.SpaceService.DeleteSpace |  | server/api/space_service.go::APIService.DeleteSpace |  | proto/api/space_service.proto:53 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.SpaceService/ListSpaceMembers | connect | memos.api.SpaceService.ListSpaceMembers |  | server/api/connect_services.go::ConnectServiceHandler.ListSpaceMembers | server/api/space_service.go::APIService.ListSpaceMembers | proto/api/space_service.proto:59 | rpc ListSpaceMembers( |  |  |
|  | github.com/usememos/memos | GET | /api/{parent=spaces/*}/members | grpc-gateway | memos.api.SpaceService.ListSpaceMembers |  | server/api/space_service.go::APIService.ListSpaceMembers |  | proto/api/space_service.proto:60 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.SpaceService/GetSpaceMember | connect | memos.api.SpaceService.GetSpaceMember |  | server/api/connect_services.go::ConnectServiceHandler.GetSpaceMember | server/api/space_service.go::APIService.GetSpaceMember | proto/api/space_service.proto:66 | rpc GetSpaceMember( |  |  |
|  | github.com/usememos/memos | GET | /api/{name=spaces/*/members/*} | grpc-gateway | memos.api.SpaceService.GetSpaceMember |  | server/api/space_service.go::APIService.GetSpaceMember |  | proto/api/space_service.proto:67 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.SpaceService/UpdateSpaceMember | connect | memos.api.SpaceService.UpdateSpaceMember |  | server/api/connect_services.go::ConnectServiceHandler.UpdateSpaceMember | server/api/space_service.go::APIService.UpdateSpaceMember | proto/api/space_service.proto:73 | rpc UpdateSpaceMember( |  |  |
|  | github.com/usememos/memos | PATCH | /api/{space_member.name=spaces/*/members/*} | grpc-gateway | memos.api.SpaceService.UpdateSpaceMember |  | server/api/space_service.go::APIService.UpdateSpaceMember |  | proto/api/space_service.proto:75 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.SpaceService/DeleteSpaceMember | connect | memos.api.SpaceService.DeleteSpaceMember |  | server/api/connect_services.go::ConnectServiceHandler.DeleteSpaceMember | server/api/space_service.go::APIService.DeleteSpaceMember | proto/api/space_service.proto:84 | rpc DeleteSpaceMember( |  |  |
|  | github.com/usememos/memos | DELETE | /api/{name=spaces/*/members/*} | grpc-gateway | memos.api.SpaceService.DeleteSpaceMember |  | server/api/space_service.go::APIService.DeleteSpaceMember |  | proto/api/space_service.proto:85 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.SpaceService/ListSpaceInvitations | connect | memos.api.SpaceService.ListSpaceInvitations |  | server/api/connect_services.go::ConnectServiceHandler.ListSpaceInvitations | server/api/space_service.go::APIService.ListSpaceInvitations | proto/api/space_service.proto:91 | rpc ListSpaceInvitations( |  |  |
|  | github.com/usememos/memos | GET | /api/{parent=spaces/*}/invitations | grpc-gateway | memos.api.SpaceService.ListSpaceInvitations |  | server/api/space_service.go::APIService.ListSpaceInvitations |  | proto/api/space_service.proto:92 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.SpaceService/ListUserSpaceInvitations | connect | memos.api.SpaceService.ListUserSpaceInvitations |  | server/api/connect_services.go::ConnectServiceHandler.ListUserSpaceInvitations | server/api/space_service.go::APIService.ListUserSpaceInvitations | proto/api/space_service.proto:98 | rpc ListUserSpaceInvitations( |  |  |
|  | github.com/usememos/memos | GET | /api/{parent=users/*}/spaceInvitations | grpc-gateway | memos.api.SpaceService.ListUserSpaceInvitations |  | server/api/space_service.go::APIService.ListUserSpaceInvitations |  | proto/api/space_service.proto:99 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.SpaceService/GetSpaceInvitation | connect | memos.api.SpaceService.GetSpaceInvitation |  | server/api/connect_services.go::ConnectServiceHandler.GetSpaceInvitation | server/api/space_service.go::APIService.GetSpaceInvitation | proto/api/space_service.proto:105 | rpc GetSpaceInvitation( |  |  |
|  | github.com/usememos/memos | GET | /api/{name=spaces/*/invitations/*} | grpc-gateway | memos.api.SpaceService.GetSpaceInvitation |  | server/api/space_service.go::APIService.GetSpaceInvitation |  | proto/api/space_service.proto:106 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.SpaceService/CreateSpaceInvitation | connect | memos.api.SpaceService.CreateSpaceInvitation |  | server/api/connect_services.go::ConnectServiceHandler.CreateSpaceInvitation | server/api/space_service.go::APIService.CreateSpaceInvitation | proto/api/space_service.proto:113 | rpc CreateSpaceInvitation( |  |  |
|  | github.com/usememos/memos | POST | /api/{parent=spaces/*}/invitations | grpc-gateway | memos.api.SpaceService.CreateSpaceInvitation |  | server/api/space_service.go::APIService.CreateSpaceInvitation |  | proto/api/space_service.proto:115 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.SpaceService/DeleteSpaceInvitation | connect | memos.api.SpaceService.DeleteSpaceInvitation |  | server/api/connect_services.go::ConnectServiceHandler.DeleteSpaceInvitation | server/api/space_service.go::APIService.DeleteSpaceInvitation | proto/api/space_service.proto:123 | rpc DeleteSpaceInvitation( |  |  |
|  | github.com/usememos/memos | DELETE | /api/{name=spaces/*/invitations/*} | grpc-gateway | memos.api.SpaceService.DeleteSpaceInvitation |  | server/api/space_service.go::APIService.DeleteSpaceInvitation |  | proto/api/space_service.proto:124 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.SpaceService/AcceptSpaceInvitation | connect | memos.api.SpaceService.AcceptSpaceInvitation |  | server/api/connect_services.go::ConnectServiceHandler.AcceptSpaceInvitation | server/api/space_service.go::APIService.AcceptSpaceInvitation | proto/api/space_service.proto:130 | rpc AcceptSpaceInvitation( |  |  |
|  | github.com/usememos/memos | POST | /api/{name=spaces/*/invitations/*}:accept | grpc-gateway | memos.api.SpaceService.AcceptSpaceInvitation |  | server/api/space_service.go::APIService.AcceptSpaceInvitation |  | proto/api/space_service.proto:132 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.SpaceService/DeclineSpaceInvitation | connect | memos.api.SpaceService.DeclineSpaceInvitation |  | server/api/connect_services.go::ConnectServiceHandler.DeclineSpaceInvitation | server/api/space_service.go::APIService.DeclineSpaceInvitation | proto/api/space_service.proto:140 | rpc DeclineSpaceInvitation( |  |  |
|  | github.com/usememos/memos | POST | /api/{name=spaces/*/invitations/*}:decline | grpc-gateway | memos.api.SpaceService.DeclineSpaceInvitation |  | server/api/space_service.go::APIService.DeclineSpaceInvitation |  | proto/api/space_service.proto:142 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.AttachmentService/ListAttachments | connect | memos.api.AttachmentService.ListAttachments |  | server/api/connect_services.go::ConnectServiceHandler.ListAttachments | server/api/attachment_service.go::APIService.ListAttachments | proto/api/attachment_service.proto:18 | rpc ListAttachments( |  |  |
|  | github.com/usememos/memos | GET | /api/attachments | grpc-gateway | memos.api.AttachmentService.ListAttachments |  | server/api/attachment_service.go::APIService.ListAttachments |  | proto/api/attachment_service.proto:19 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.AttachmentService/GetAttachment | connect | memos.api.AttachmentService.GetAttachment | yes | server/api/connect_services.go::ConnectServiceHandler.GetAttachment | server/api/attachment_service.go::APIService.GetAttachment | proto/api/attachment_service.proto:24 | rpc GetAttachment( |  |  |
|  | github.com/usememos/memos | GET | /api/{name=attachments/*} | grpc-gateway | memos.api.AttachmentService.GetAttachment | yes | server/api/attachment_service.go::APIService.GetAttachment |  | proto/api/attachment_service.proto:25 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.AttachmentService/CreateAttachment | connect | memos.api.AttachmentService.CreateAttachment |  | server/api/connect_services.go::ConnectServiceHandler.CreateAttachment | server/api/attachment_service.go::APIService.CreateAttachment | proto/api/attachment_service.proto:30 | rpc CreateAttachment( |  |  |
|  | github.com/usememos/memos | POST | /api/attachments | grpc-gateway | memos.api.AttachmentService.CreateAttachment |  | server/api/attachment_service.go::APIService.CreateAttachment |  | proto/api/attachment_service.proto:32 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.AttachmentService/UpdateAttachment | connect | memos.api.AttachmentService.UpdateAttachment |  | server/api/connect_services.go::ConnectServiceHandler.UpdateAttachment | server/api/attachment_service.go::APIService.UpdateAttachment | proto/api/attachment_service.proto:40 | rpc UpdateAttachment( |  |  |
|  | github.com/usememos/memos | PATCH | /api/{attachment.name=attachments/*} | grpc-gateway | memos.api.AttachmentService.UpdateAttachment |  | server/api/attachment_service.go::APIService.UpdateAttachment |  | proto/api/attachment_service.proto:42 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.AttachmentService/DeleteAttachment | connect | memos.api.AttachmentService.DeleteAttachment |  | server/api/connect_services.go::ConnectServiceHandler.DeleteAttachment | server/api/attachment_service.go::APIService.DeleteAttachment | proto/api/attachment_service.proto:49 | rpc DeleteAttachment( |  |  |
|  | github.com/usememos/memos | DELETE | /api/{name=attachments/*} | grpc-gateway | memos.api.AttachmentService.DeleteAttachment |  | server/api/attachment_service.go::APIService.DeleteAttachment |  | proto/api/attachment_service.proto:50 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.AttachmentService/BatchDeleteAttachments | connect | memos.api.AttachmentService.BatchDeleteAttachments |  | server/api/connect_services.go::ConnectServiceHandler.BatchDeleteAttachments | server/api/attachment_service.go::APIService.BatchDeleteAttachments | proto/api/attachment_service.proto:56 | rpc BatchDeleteAttachments( |  |  |
|  | github.com/usememos/memos | POST | /api/attachments:batchDelete | grpc-gateway | memos.api.AttachmentService.BatchDeleteAttachments |  | server/api/attachment_service.go::APIService.BatchDeleteAttachments |  | proto/api/attachment_service.proto:58 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.AttachmentService/UploadAttachment | connect | memos.api.AttachmentService.UploadAttachment |  | server/api/connect_services.go::ConnectServiceHandler.UploadAttachment | server/api/attachment_upload.go::APIService.UploadAttachment | proto/api/attachment_service.proto:66 | rpc UploadAttachment( |  |  |
|  | github.com/usememos/memos | POST | /api/attachments:upload | grpc-gateway | memos.api.AttachmentService.UploadAttachment |  | server/api/attachment_upload.go::APIService.UploadAttachment |  | proto/api/attachment_service.proto:68 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.AIService/Transcribe | connect | memos.api.AIService.Transcribe |  | server/api/connect_services.go::ConnectServiceHandler.Transcribe | server/api/ai_service.go::APIService.Transcribe | proto/api/ai_service.proto:15 | rpc Transcribe( |  |  |
|  | github.com/usememos/memos | POST | /api/ai:transcribe | grpc-gateway | memos.api.AIService.Transcribe |  | server/api/ai_service.go::APIService.Transcribe |  | proto/api/ai_service.proto:17 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.IdentityProviderService/ListIdentityProviders | connect | memos.api.IdentityProviderService.ListIdentityProviders | yes | server/api/connect_services.go::ConnectServiceHandler.ListIdentityProviders | server/api/idp_service.go::APIService.ListIdentityProviders | proto/api/idp_service.proto:18 | rpc ListIdentityProviders( |  |  |
|  | github.com/usememos/memos | GET | /api/identity-providers | grpc-gateway | memos.api.IdentityProviderService.ListIdentityProviders | yes | server/api/idp_service.go::APIService.ListIdentityProviders |  | proto/api/idp_service.proto:19 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.IdentityProviderService/GetIdentityProvider | connect | memos.api.IdentityProviderService.GetIdentityProvider |  | server/api/connect_services.go::ConnectServiceHandler.GetIdentityProvider | server/api/idp_service.go::APIService.GetIdentityProvider | proto/api/idp_service.proto:24 | rpc GetIdentityProvider( |  |  |
|  | github.com/usememos/memos | GET | /api/{name=identity-providers/*} | grpc-gateway | memos.api.IdentityProviderService.GetIdentityProvider |  | server/api/idp_service.go::APIService.GetIdentityProvider |  | proto/api/idp_service.proto:25 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.IdentityProviderService/CreateIdentityProvider | connect | memos.api.IdentityProviderService.CreateIdentityProvider |  | server/api/connect_services.go::ConnectServiceHandler.CreateIdentityProvider | server/api/idp_service.go::APIService.CreateIdentityProvider | proto/api/idp_service.proto:32 | rpc CreateIdentityProvider( |  |  |
|  | github.com/usememos/memos | POST | /api/identity-providers | grpc-gateway | memos.api.IdentityProviderService.CreateIdentityProvider |  | server/api/idp_service.go::APIService.CreateIdentityProvider |  | proto/api/idp_service.proto:34 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.IdentityProviderService/UpdateIdentityProvider | connect | memos.api.IdentityProviderService.UpdateIdentityProvider |  | server/api/connect_services.go::ConnectServiceHandler.UpdateIdentityProvider | server/api/idp_service.go::APIService.UpdateIdentityProvider | proto/api/idp_service.proto:42 | rpc UpdateIdentityProvider( |  |  |
|  | github.com/usememos/memos | PATCH | /api/{identity_provider.name=identity-providers/*} | grpc-gateway | memos.api.IdentityProviderService.UpdateIdentityProvider |  | server/api/idp_service.go::APIService.UpdateIdentityProvider |  | proto/api/idp_service.proto:44 |  |  |  |
|  | github.com/usememos/memos | POST | /memos.api.IdentityProviderService/DeleteIdentityProvider | connect | memos.api.IdentityProviderService.DeleteIdentityProvider |  | server/api/connect_services.go::ConnectServiceHandler.DeleteIdentityProvider | server/api/idp_service.go::APIService.DeleteIdentityProvider | proto/api/idp_service.proto:53 | rpc DeleteIdentityProvider( |  |  |
|  | github.com/usememos/memos | DELETE | /api/{name=identity-providers/*} | grpc-gateway | memos.api.IdentityProviderService.DeleteIdentityProvider |  | server/api/idp_service.go::APIService.DeleteIdentityProvider |  | proto/api/idp_service.proto:54 |  |  |  |
| server-sent events | github.com/usememos/memos | GET | /api/sse | http |  |  | server/api/sse_handler.go::handleSSE |  | server/api/sse_handler.go:24 |  |  |  |
|  | github.com/usememos/memos | GET | /file/attachments/{uid} | http |  |  | server/fileserver/fileserver.go::FileServerService.serveAttachmentFile |  | server/fileserver/fileserver.go:139 |  |  |  |
|  | github.com/usememos/memos | GET | /file/attachments/{uid}/{filename} | http |  |  | server/fileserver/fileserver.go::FileServerService.serveAttachmentFile |  | server/fileserver/fileserver.go:140 |  |  |  |
|  | github.com/usememos/memos | GET | /file/users/{identifier}/avatar | http |  |  | server/fileserver/fileserver.go::FileServerService.serveUserAvatar |  | server/fileserver/fileserver.go:141 |  |  |  |
|  | github.com/usememos/memos | GET | /file/users/{identifier}/export | http |  |  | server/fileserver/memo_export.go::FileServerService.serveMemoExport |  | server/fileserver/memo_export.go:22 |  | server/fileserver/fileserver.go:144 | HEAD, which net/http's ServeMux matches on a GET pattern: the handler runs its checks and skips the body |
|  | github.com/usememos/memos | GET | /healthz | http |  | yes | server/server.go::NewServer |  | server/server.go:86 |  |  |  |
| Model Context Protocol, streamable HTTP | github.com/usememos/memos | * | /mcp | http |  |  | server/mcp/service.go::MCPService.RegisterRoutes |  | server/mcp/service.go:153 |  |  |  |
|  | github.com/usememos/memos | GET | /robots.txt | http |  |  | server/frontend/frontend.go::FrontendService.getRobotsTXT |  | server/frontend/frontend.go:42 |  |  |  |
|  | github.com/usememos/memos | GET | /sitemap.xml | http |  |  | server/frontend/frontend.go::FrontendService.getSitemapXML |  | server/frontend/frontend.go:43 |  |  |  |
| embedded SPA: a static file of dist, or index.html for an app route | github.com/usememos/memos | * | / | http |  |  | server/frontend/frontend.go::FrontendService.Handler |  | server/frontend/frontend.go:44 | mux.Handle("/" |  |  |
| removed API version: answers 410 Gone | github.com/usememos/memos | * | /api/v1/* | http |  |  | server/api/api.go::removedAPIVersionHandler |  | server/api/api.go:249 |  |  |  |
| removed API version: answers 410 Gone | github.com/usememos/memos | * | /memos.api.v1.* | http |  |  | server/api/api.go::removedAPIVersionHandler |  | server/api/api.go:251 |  |  |  |

### page

| kind | module | template | route | title | rendered_by | at | guards | also |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | memos | web/src/pages/SignIn.tsx | /auth | Sign in | web/src/router/index.tsx::routeConfig | web/src/router/index.tsx:82 | RequireInstanceInitializationRoute, RequireGuestRoute |  |
|  | memos | web/src/pages/AdminSignIn.tsx | /auth/admin |  | web/src/router/index.tsx::routeConfig | web/src/router/index.tsx:83 | RequireInstanceInitializationRoute, RequireGuestRoute |  |
|  | memos | web/src/pages/SignUp.tsx | /auth/signup | Sign up | web/src/router/index.tsx::routeConfig | web/src/router/index.tsx:84 | RequireInstanceInitializationRoute, RequireGuestRoute |  |
|  | memos | web/src/pages/AuthCallback.tsx | /auth/callback |  | web/src/router/index.tsx::routeConfig | web/src/router/index.tsx:75 |  |  |
|  | memos | web/src/pages/Home.tsx | / | Home | web/src/router/index.tsx::HomeRoute | web/src/router/index.tsx:99 |  | /home redirects here (line 92); a guest without a creator filter is sent to /explore |
|  | memos | web/src/pages/Home.tsx | /explore | Explore | web/src/router/index.tsx::ExploreRoute | web/src/router/index.tsx:104 |  |  |
|  | memos | web/src/pages/About.tsx | /about | About | web/src/router/index.tsx::routeConfig | web/src/router/index.tsx:102 | RequireInstanceInitializationRoute |  |
|  | memos | web/src/pages/Calendar.tsx | /calendar/:year?/:month?/:day? | Calendar | web/src/router/index.tsx::routeConfig | web/src/router/index.tsx:106 |  |  |
| redirect | memos | web/src/router/LegacyProfileRedirect.tsx | /u/:username |  | web/src/router/index.tsx::routeConfig | web/src/router/index.tsx:107 |  |  |
|  | memos | web/src/pages/Archived.tsx | /archived | Archived | web/src/router/index.tsx::routeConfig | web/src/router/index.tsx:111 | RequireAuthRoute |  |
|  | memos | web/src/pages/MemoViews.tsx | /views | Views | web/src/router/index.tsx::routeConfig | web/src/router/index.tsx:114 | RequireAuthRoute, RequireFullInitializationRoute |  |
|  | memos | web/src/pages/MemoDetail.tsx | /memos/:uid |  | web/src/router/index.tsx::routeConfig | web/src/router/index.tsx:120 |  |  |
|  | memos | web/src/pages/MemoDetail.tsx | /memos/shares/:token |  | web/src/router/index.tsx::routeConfig | web/src/router/index.tsx:121 |  |  |
|  | memos | web/src/pages/Map.tsx | /map | Map | web/src/router/index.tsx::routeConfig | web/src/router/index.tsx:124 | RequireFullInitializationRoute |  |
|  | memos | web/src/pages/Home.tsx | /spaces/:spaceUid |  | web/src/router/index.tsx::HomeRoute | web/src/router/index.tsx:141 | RequireAuthRoute, RequireFullInitializationRoute, SpaceRoute |  |
|  | memos | web/src/pages/Home.tsx | /spaces/:spaceUid/explore |  | web/src/router/index.tsx::ExploreRoute | web/src/router/index.tsx:142 | RequireAuthRoute, RequireFullInitializationRoute, SpaceRoute |  |
|  | memos | web/src/pages/Calendar.tsx | /spaces/:spaceUid/calendar/:year?/:month?/:day? |  | web/src/router/index.tsx::routeConfig | web/src/router/index.tsx:143 | RequireAuthRoute, RequireFullInitializationRoute, SpaceRoute |  |
|  | memos | web/src/pages/Attachments.tsx | /spaces/:spaceUid/attachments |  | web/src/router/index.tsx::routeConfig | web/src/router/index.tsx:146 | RequireAuthRoute, RequireFullInitializationRoute, SpaceRoute |  |
|  | memos | web/src/pages/Map.tsx | /spaces/:spaceUid/map |  | web/src/router/index.tsx::routeConfig | web/src/router/index.tsx:147 | RequireAuthRoute, RequireFullInitializationRoute, SpaceRoute |  |
|  | memos | web/src/pages/Attachments.tsx | /attachments | Attachments | web/src/router/index.tsx::routeConfig | web/src/router/index.tsx:153 | RequireAuthRoute, RequireFullInitializationRoute |  |
|  | memos | web/src/pages/Inboxes.tsx | /inbox | Inbox | web/src/router/index.tsx::routeConfig | web/src/router/index.tsx:154 | RequireAuthRoute, RequireFullInitializationRoute |  |
|  | memos | web/src/pages/Setting.tsx | /setting | Settings | web/src/router/index.tsx::routeConfig | web/src/router/index.tsx:155 | RequireAuthRoute, RequireFullInitializationRoute |  |
|  | memos | web/src/pages/PermissionDenied.tsx | /403 |  | web/src/router/index.tsx::routeConfig | web/src/router/index.tsx:160 |  |  |
|  | memos | web/src/pages/NotFound.tsx | /404 |  | web/src/router/index.tsx::routeConfig | web/src/router/index.tsx:161 |  | the catch-all * (line 162) and /spaces/:spaceUid/* (line 150) |

### action

| label | in | at | does | handler |
| --- | --- | --- | --- | --- |
| sign-in form (username and password) | web/src/components/PasswordSignInForm.tsx | web/src/components/PasswordSignInForm.tsx:87 | POST /memos.api.AuthService/SignIn | web/src/components/PasswordSignInForm.tsx:38 |
| identity provider button | web/src/components/IdentityProviderButtons.tsx | web/src/components/IdentityProviderButtons.tsx:89 | stores the OAuth state and PKCE verifier in sessionStorage, then sends the browser to the provider's authUrl | web/src/components/IdentityProviderButtons.tsx:24 |
| sign-up form | web/src/pages/SignUp.tsx | web/src/pages/SignUp.tsx:114 | POST /memos.api.UserService/CreateUser, then POST /memos.api.AuthService/SignIn | web/src/pages/SignUp.tsx:47 |
| memo editor save | web/src/components/MemoEditor/edit/EditSession.tsx | web/src/components/MemoEditor/edit/EditSession.tsx:379 | POST /memos.api.MemoService/CreateMemo, CreateMemoComment (with a parent) or UpdateMemo (an existing memo) | web/src/components/MemoEditor/edit/EditSession.tsx:321 |
| reaction selector | web/src/components/MemoReactionListView/hooks.ts | web/src/components/MemoReactionListView/hooks.ts:39 | POST /memos.api.MemoService/UpsertMemoReaction or DeleteMemoReaction | web/src/hooks/useReactionQueries.ts:10 |
| create share link | web/src/components/MemoDetailSidebar/MemoSharePanel.tsx | web/src/components/MemoDetailSidebar/MemoSharePanel.tsx:105 | POST /memos.api.MemoService/CreateMemoShare | web/src/hooks/useMemoShareQueries.ts:36 |
| invite a space member | web/src/components/Settings/InviteSpaceMemberDialog.tsx | web/src/components/Settings/InviteSpaceMemberDialog.tsx:29 | POST /memos.api.SpaceService/CreateSpaceInvitation | web/src/hooks/useSpaceQueries.ts:262 |
| create personal access token | web/src/components/CreateAccessTokenDialog.tsx | web/src/components/CreateAccessTokenDialog.tsx:73 | POST /memos.api.UserService/CreatePersonalAccessToken |  |
| create webhook | web/src/components/CreateWebhookDialog.tsx | web/src/components/CreateWebhookDialog.tsx:138 | POST /memos.api.UserService/CreateUserWebhook, then GetUserWebhookSigningSecret |  |
| create identity provider | web/src/components/CreateIdentityProviderDialog.tsx | web/src/components/CreateIdentityProviderDialog.tsx:334 | POST /memos.api.IdentityProviderService/CreateIdentityProvider |  |
| create user (admin) | web/src/components/CreateUserDialog.tsx | web/src/components/CreateUserDialog.tsx:61 | POST /memos.api.UserService/CreateUser |  |
| send test email | web/src/components/Settings/NotificationSection.tsx | web/src/components/Settings/NotificationSection.tsx:169 | POST /memos.api.InstanceService/TestInstanceEmailSetting |  |
| export memos | web/src/components/Settings/MemoExportSection.tsx | web/src/components/Settings/MemoExportSection.tsx:109 | HEAD /file/users/{username}/export, then a browser download of the same URL | web/src/lib/memo-export.ts:36 |
| export a member's memos (admin) | web/src/components/Settings/MemberSection.tsx | web/src/components/Settings/MemberSection.tsx:177 | HEAD /file/users/{username}/export, then a browser download of the same URL | web/src/lib/memo-export.ts:36 |
| import memos (file chosen) | web/src/components/Settings/MemoExportSection.tsx | web/src/components/Settings/MemoExportSection.tsx:71 | POST /memos.api.UserService/ImportMemos, once per chunk, then with validate_only | web/src/lib/memo-export.ts:64 |
| delete my account | web/src/components/Settings/MyAccountSection.tsx | web/src/components/Settings/MyAccountSection.tsx:37 | POST /memos.api.UserService/DeleteUser |  |
| sign out | web/src/components/UserMenu.tsx | web/src/components/UserMenu.tsx:163 | POST /memos.api.AuthService/SignOut | web/src/contexts/AuthContext.tsx:159 |

### main

| module | symbol | how |
| --- | --- | --- |
| github.com/usememos/memos | cmd/memos/main.go::main | go run ./cmd/memos, or the built binary; the root Cobra command runs runServer |
| memos | web/src/main.tsx::Main | web/index.html loads /src/main.tsx as a module; createRoot renders the router |

### command

| module | what | command | symbol | at |
| --- | --- | --- | --- | --- |
| github.com/usememos/memos | starts the server | memos | cmd/memos/main.go::runServer | cmd/memos/main.go:38 |
| github.com/usememos/memos | prints the version | memos version | cmd/memos/main.go::versionCmd | cmd/memos/main.go:46 |
| github.com/usememos/memos | checks the configuration files without a database | memos config validate | cmd/memos/config.go::runConfigValidate | cmd/memos/config.go:37 |
| github.com/usememos/memos | shows what applying would change | memos config plan | cmd/memos/config.go::runConfigPlan | cmd/memos/config.go:45 |
| github.com/usememos/memos | migrates, then applies the configuration files in one transaction | memos config apply | cmd/memos/config.go::runConfigApply | cmd/memos/config.go:61 |
| github.com/usememos/memos | shows the state record | memos config state | cmd/memos/config.go::runConfigState | cmd/memos/config.go:77 |
| github.com/usememos/memos | development-time generator of the tag Unicode tables | go run ./markdown/parser/tagdata | markdown/parser/tagdata/main.go::fetch | markdown/parser/tagdata/main.go:27 |

### scheduled

| module | what | symbol | at | every | started_at |
| --- | --- | --- | --- | --- | --- |
| github.com/usememos/memos | sweep of expired upload sessions and orphaned temp files in the data directory | server/api/upload_session.go::uploadSessions.startLocked | server/api/upload_session.go:108 | 1 minute, from the first upload of the process |  |
| github.com/usememos/memos | cleanup of expired entries of the in-memory caches (instance settings, users, user settings) | store/cache/cache.go::Cache.cleanupLoop | store/cache/cache.go:222 | CleanupInterval of the cache configuration | store/cache/cache.go:88 |
| github.com/usememos/memos | memo payload backfill | core/memopayload/runner.go::Runner.Backfill | server/server.go:174 | once, in the background after the server starts listening |  |
| github.com/usememos/memos | SSE heartbeat comment on an idle connection | server/api/sse_handler.go::handleSSE | server/api/sse_handler.go:78 | 30 seconds without an event, per connection |  |
| memos | access token refresh when the tab becomes visible | web/src/hooks/useTokenRefreshOnFocus.ts::useTokenRefreshOnFocus | web/src/hooks/useTokenRefreshOnFocus.ts:43 | on each visibilitychange, when the token is near expiry |  |

### event

| what | at | runs_in |
| --- | --- | --- |
| Backend Tests, on a push to main or a pull request that touches Go files | .github/workflows/backend-tests.yml:3 | GitHub Actions |
| Frontend Tests, on a push to main or a pull request that touches web/ | .github/workflows/frontend-tests.yml:3 | GitHub Actions |
| Proto Linter, on a push to main or a pull request that touches proto/ | .github/workflows/proto-linter.yml:3 | GitHub Actions |
| Build Canary Image, on a push to main | .github/workflows/build-canary-image.yml:3 | GitHub Actions |
| Release, on a push of a calendar tag or by hand | .github/workflows/release.yml:3 | GitHub Actions |
| Upgrade Smoke, called by Release, by hand, or on a pull request that touches store, migrations or the image | .github/workflows/upgrade-smoke.yml:11 | GitHub Actions |
| Demo Deploy, by hand | .github/workflows/demo-deploy.yml:4 | GitHub Actions |
| Manage Stale Issues and Pull Requests, daily at 02:17 UTC or by hand | .github/workflows/stale.yml:6 | GitHub Actions |

### test

| module | at | runner | files | needs | note | environment | setup |
| --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/usememos/memos | store/test | go test | 48 | DRIVER selects the database; mysql and postgres start containers through testcontainers |  |  |  |
| github.com/usememos/memos | store | go test | 20 |  | store/*_test.go, store/cache and store/db; counted without store/test |  |  |
| github.com/usememos/memos | server/api | go test | 75 |  |  |  |  |
| github.com/usememos/memos | server | go test | 17 |  | server/*_test.go, server/auth, server/fileserver, server/frontend, server/mcp, server/test; counted without server/api |  |  |
| github.com/usememos/memos | internal | go test | 16 |  |  |  |  |
| github.com/usememos/memos | core | go test | 14 |  |  |  |  |
| github.com/usememos/memos | markdown | go test | 8 |  |  |  |  |
| github.com/usememos/memos | filter | go test | 4 |  |  |  |  |
| github.com/usememos/memos | provider | go test | 6 |  |  |  |  |
| github.com/usememos/memos | cmd/memos | go test | 3 |  |  |  |  |
| github.com/usememos/memos | scripts | go test | 3 |  | Go tests that drive the shell scripts (entrypoint, install, release version) |  |  |
| memos | web/tests | vitest | 202 |  |  | jsdom | web/tests/setup.ts |

## 10. Routes and their callers

| module | method | path | from | caller | client | handler | call_spans_lines | note | sent_method | built_at |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/usememos/memos | POST | /memos.api.AuthService/RefreshToken | memos | web/src/connect.ts:75 | refreshAuthClient.refreshToken | server/api/connect_services.go::ConnectServiceHandler.RefreshToken |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.AuthService/SignIn | memos | web/src/components/PasswordSignInForm.tsx:52 | authServiceClient.signIn | server/api/connect_services.go::ConnectServiceHandler.SignIn |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.AuthService/SignIn | memos | web/src/pages/AuthCallback.tsx:102 | authServiceClient.signIn | server/api/connect_services.go::ConnectServiceHandler.SignIn |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.AuthService/SignIn | memos | web/src/pages/SignUp.tsx:70 | authServiceClient.signIn | server/api/connect_services.go::ConnectServiceHandler.SignIn |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.AuthService/GetCurrentUser | memos | web/src/contexts/AuthContext.tsx:121 | authServiceClient.getCurrentUser | server/api/connect_services.go::ConnectServiceHandler.GetCurrentUser |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.AuthService/SignOut | memos | web/src/contexts/AuthContext.tsx:159 | authServiceClient.signOut | server/api/connect_services.go::ConnectServiceHandler.SignOut |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.InstanceService/GetInstanceProfile | memos | web/src/contexts/InstanceContext.tsx:114 | instanceServiceClient.getInstanceProfile | server/api/connect_services.go::ConnectServiceHandler.GetInstanceProfile | yes |  |  |  |
| github.com/usememos/memos | POST | /memos.api.InstanceService/GetInstanceProfile | memos | web/src/hooks/useInstanceQueries.ts:35 | instanceServiceClient.getInstanceProfile | server/api/connect_services.go::ConnectServiceHandler.GetInstanceProfile |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.InstanceService/BatchGetInstanceSettings | memos | web/src/contexts/InstanceContext.tsx:133 | instanceServiceClient.batchGetInstanceSettings | server/api/connect_services.go::ConnectServiceHandler.BatchGetInstanceSettings | yes |  |  |  |
| github.com/usememos/memos | POST | /memos.api.InstanceService/BatchGetInstanceSettings | memos | web/src/contexts/InstanceContext.tsx:171 | instanceServiceClient.batchGetInstanceSettings | server/api/connect_services.go::ConnectServiceHandler.BatchGetInstanceSettings |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.InstanceService/BatchGetInstanceSettings | memos | web/src/hooks/useInstanceQueries.ts:61 | instanceServiceClient.batchGetInstanceSettings | server/api/connect_services.go::ConnectServiceHandler.BatchGetInstanceSettings |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.InstanceService/GetInstanceSetting | memos | web/src/contexts/InstanceContext.tsx:197 | instanceServiceClient.getInstanceSetting | server/api/connect_services.go::ConnectServiceHandler.GetInstanceSetting |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.InstanceService/GetInstanceSetting | memos | web/src/hooks/useInstanceQueries.ts:47 | instanceServiceClient.getInstanceSetting | server/api/connect_services.go::ConnectServiceHandler.GetInstanceSetting |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.InstanceService/UpdateInstanceSetting | memos | web/src/contexts/InstanceContext.tsx:213 | instanceServiceClient.updateInstanceSetting | server/api/connect_services.go::ConnectServiceHandler.UpdateInstanceSetting |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.InstanceService/UpdateInstanceSetting | memos | web/src/hooks/useInstanceQueries.ts:75 | instanceServiceClient.updateInstanceSetting | server/api/connect_services.go::ConnectServiceHandler.UpdateInstanceSetting |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.InstanceService/TestInstanceEmailSetting | memos | web/src/components/Settings/NotificationSection.tsx:169 | instanceServiceClient.testInstanceEmailSetting | server/api/connect_services.go::ConnectServiceHandler.TestInstanceEmailSetting |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.InstanceService/GetInstanceStats | memos | web/src/hooks/useInstanceQueries.ts:25 | instanceServiceClient.getInstanceStats | server/api/connect_services.go::ConnectServiceHandler.GetInstanceStats |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.InstanceService/GetConfigurationStatus | memos | web/src/hooks/useConfigurationQueries.ts:17 | instanceServiceClient.getConfigurationStatus | server/api/connect_services.go::ConnectServiceHandler.GetConfigurationStatus |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/ListUsers | memos | web/src/hooks/useUserQueries.ts:276 | userServiceClient.listUsers | server/api/connect_services.go::ConnectServiceHandler.ListUsers |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/GetUser | memos | web/src/hooks/useUserQueries.ts:50 | userServiceClient.getUser | server/api/connect_services.go::ConnectServiceHandler.GetUser |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/BatchGetUsers | memos | web/src/hooks/useUserQueries.ts:401 | userServiceClient.batchGetUsers | server/api/connect_services.go::ConnectServiceHandler.BatchGetUsers |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/CreateUser | memos | web/src/pages/SignUp.tsx:69 | userServiceClient.createUser | server/api/connect_services.go::ConnectServiceHandler.CreateUser |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/CreateUser | memos | web/src/components/CreateUserDialog.tsx:61 | userServiceClient.createUser | server/api/connect_services.go::ConnectServiceHandler.CreateUser |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/UpdateUser | memos | web/src/components/CreateUserDialog.tsx:75 | userServiceClient.updateUser | server/api/connect_services.go::ConnectServiceHandler.UpdateUser |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/UpdateUser | memos | web/src/components/Settings/MemberSection.tsx:60 | userServiceClient.updateUser | server/api/connect_services.go::ConnectServiceHandler.UpdateUser |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/UpdateUser | memos | web/src/components/Settings/MemberSection.tsx:78 | userServiceClient.updateUser | server/api/connect_services.go::ConnectServiceHandler.UpdateUser |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/UpdateUser | memos | web/src/hooks/useUserQueries.ts:209 | userServiceClient.updateUser | server/api/connect_services.go::ConnectServiceHandler.UpdateUser |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/DeleteUser | memos | web/src/components/Settings/MyAccountSection.tsx:37 | userServiceClient.deleteUser | server/api/connect_services.go::ConnectServiceHandler.DeleteUser |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/DeleteUser | memos | web/src/hooks/useUserQueries.ts:227 | userServiceClient.deleteUser | server/api/connect_services.go::ConnectServiceHandler.DeleteUser |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/ListUserSettings | memos | web/src/contexts/AuthContext.tsx:68 | userServiceClient.listUserSettings | server/api/connect_services.go::ConnectServiceHandler.ListUserSettings |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/ListUserSettings | memos | web/src/hooks/useUserQueries.ts:243 | userServiceClient.listUserSettings | server/api/connect_services.go::ConnectServiceHandler.ListUserSettings |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/UpdateUserSetting | memos | web/src/hooks/useUserQueries.ts:256 | userServiceClient.updateUserSetting | server/api/connect_services.go::ConnectServiceHandler.UpdateUserSetting |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/UpdateUserSetting | memos | web/src/hooks/useUserQueries.ts:304 | userServiceClient.updateUserSetting | server/api/connect_services.go::ConnectServiceHandler.UpdateUserSetting |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/UpdateUserSetting | memos | web/src/hooks/useUserQueries.ts:330 | userServiceClient.updateUserSetting | server/api/connect_services.go::ConnectServiceHandler.UpdateUserSetting |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/ListUserStats | memos | web/src/hooks/useUserQueries.ts:93 | userServiceClient.listUserStats | server/api/connect_services.go::ConnectServiceHandler.ListUserStats |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/ListUserStats | memos | web/src/hooks/useUserQueries.ts:187 | userServiceClient.listUserStats | server/api/connect_services.go::ConnectServiceHandler.ListUserStats |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/GetUserStats | memos | web/src/hooks/useUserQueries.ts:68 | userServiceClient.getUserStats | server/api/connect_services.go::ConnectServiceHandler.GetUserStats |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/GetUserStats | memos | web/src/hooks/useUserQueries.ts:184 | userServiceClient.getUserStats | server/api/connect_services.go::ConnectServiceHandler.GetUserStats |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/GetUserUsage | memos | web/src/hooks/useUserQueries.ts:83 | userServiceClient.getUserUsage | server/api/connect_services.go::ConnectServiceHandler.GetUserUsage |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/ListMemoViews | memos | web/src/hooks/useUserQueries.ts:107 | userServiceClient.listMemoViews | server/api/connect_services.go::ConnectServiceHandler.ListMemoViews |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/CreateMemoView | memos | web/src/pages/MemoViews.tsx:399 | userServiceClient.createMemoView | server/api/connect_services.go::ConnectServiceHandler.CreateMemoView |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/CreateMemoView | memos | web/src/pages/MemoViews.tsx:428 | userServiceClient.createMemoView | server/api/connect_services.go::ConnectServiceHandler.CreateMemoView |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/UpdateMemoView | memos | web/src/pages/MemoViews.tsx:453 | userServiceClient.updateMemoView | server/api/connect_services.go::ConnectServiceHandler.UpdateMemoView |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/DeleteMemoView | memos | web/src/pages/MemoViews.tsx:483 | userServiceClient.deleteMemoView | server/api/connect_services.go::ConnectServiceHandler.DeleteMemoView |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/DeleteMemoView | memos | web/src/components/AppSidebar/ViewsSection.tsx:62 | userServiceClient.deleteMemoView | server/api/connect_services.go::ConnectServiceHandler.DeleteMemoView |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/ListUserNotifications | memos | web/src/hooks/useUserQueries.ts:123 | userServiceClient.listUserNotifications | server/api/connect_services.go::ConnectServiceHandler.ListUserNotifications |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/UpdateUserNotification | memos | web/src/hooks/useUserQueries.ts:143 | userServiceClient.updateUserNotification | server/api/connect_services.go::ConnectServiceHandler.UpdateUserNotification |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/DeleteUserNotification | memos | web/src/hooks/useUserQueries.ts:161 | userServiceClient.deleteUserNotification | server/api/connect_services.go::ConnectServiceHandler.DeleteUserNotification |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/ListUserWebhooks | memos | web/src/components/CreateWebhookDialog.tsx:42 | userServiceClient.listUserWebhooks | server/api/connect_services.go::ConnectServiceHandler.ListUserWebhooks | yes |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/ListUserWebhooks | memos | web/src/components/Settings/WebhookSection.tsx:25 | userServiceClient.listUserWebhooks | server/api/connect_services.go::ConnectServiceHandler.ListUserWebhooks |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/CreateUserWebhook | memos | web/src/components/CreateWebhookDialog.tsx:138 | userServiceClient.createUserWebhook | server/api/connect_services.go::ConnectServiceHandler.CreateUserWebhook |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/UpdateUserWebhook | memos | web/src/components/CreateWebhookDialog.tsx:102 | userServiceClient.updateUserWebhook | server/api/connect_services.go::ConnectServiceHandler.UpdateUserWebhook |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/UpdateUserWebhook | memos | web/src/components/CreateWebhookDialog.tsx:159 | userServiceClient.updateUserWebhook | server/api/connect_services.go::ConnectServiceHandler.UpdateUserWebhook |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/DeleteUserWebhook | memos | web/src/components/Settings/WebhookSection.tsx:59 | userServiceClient.deleteUserWebhook | server/api/connect_services.go::ConnectServiceHandler.DeleteUserWebhook |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/GetUserWebhookSigningSecret | memos | web/src/components/CreateWebhookDialog.tsx:86 | userServiceClient.getUserWebhookSigningSecret | server/api/connect_services.go::ConnectServiceHandler.GetUserWebhookSigningSecret |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/GetUserWebhookSigningSecret | memos | web/src/components/CreateWebhookDialog.tsx:144 | userServiceClient.getUserWebhookSigningSecret | server/api/connect_services.go::ConnectServiceHandler.GetUserWebhookSigningSecret |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/ListLinkedIdentities | memos | web/src/components/Settings/LinkedIdentitySection.tsx:43 | userServiceClient.listLinkedIdentities | server/api/connect_services.go::ConnectServiceHandler.ListLinkedIdentities |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/CreateLinkedIdentity | memos | web/src/pages/AuthCallback.tsx:94 | userServiceClient.createLinkedIdentity | server/api/connect_services.go::ConnectServiceHandler.CreateLinkedIdentity |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/DeleteLinkedIdentity | memos | web/src/components/Settings/LinkedIdentitySection.tsx:132 | userServiceClient.deleteLinkedIdentity | server/api/connect_services.go::ConnectServiceHandler.DeleteLinkedIdentity |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/ListPersonalAccessTokens | memos | web/src/components/Settings/AccessTokenSection.tsx:72 | userServiceClient.listPersonalAccessTokens | server/api/connect_services.go::ConnectServiceHandler.ListPersonalAccessTokens |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/CreatePersonalAccessToken | memos | web/src/components/CreateAccessTokenDialog.tsx:73 | userServiceClient.createPersonalAccessToken | server/api/connect_services.go::ConnectServiceHandler.CreatePersonalAccessToken |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/DeletePersonalAccessToken | memos | web/src/components/Settings/AccessTokenSection.tsx:254 | userServiceClient.deletePersonalAccessToken | server/api/connect_services.go::ConnectServiceHandler.DeletePersonalAccessToken |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/ImportMemos | memos | web/src/lib/memo-export.ts:55 | userServiceClient.importMemos | server/api/connect_services.go::ConnectServiceHandler.ImportMemos |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/ImportMemos | memos | web/src/lib/memo-export.ts:66 | userServiceClient.importMemos | server/api/connect_services.go::ConnectServiceHandler.ImportMemos |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.UserService/ImportMemos | memos | web/src/lib/memo-export.ts:102 | userServiceClient.importMemos | server/api/connect_services.go::ConnectServiceHandler.ImportMemos |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.MemoService/ListMemos | memos | web/src/hooks/useMemoQueries.ts:259 | memoServiceClient.listMemos | server/api/connect_services.go::ConnectServiceHandler.ListMemos |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.MemoService/ListMemos | memos | web/src/hooks/useMemoQueries.ts:269 | memoServiceClient.listMemos | server/api/connect_services.go::ConnectServiceHandler.ListMemos |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.MemoService/ListMemos | memos | web/src/components/CalendarView/useMonthMemos.ts:29 | memoServiceClient.listMemos | server/api/connect_services.go::ConnectServiceHandler.ListMemos |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.MemoService/ListMemos | memos | web/src/components/MemoEditor/edit/hooks/useLinkMemo.ts:55 | memoServiceClient.listMemos | server/api/connect_services.go::ConnectServiceHandler.ListMemos |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.MemoService/GetMemo | memos | web/src/hooks/useMemoQueries.ts:41 | memoServiceClient.getMemo | server/api/connect_services.go::ConnectServiceHandler.GetMemo |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.MemoService/CreateMemo | memos | web/src/hooks/useMemoQueries.ts:324 | memoServiceClient.createMemo | server/api/connect_services.go::ConnectServiceHandler.CreateMemo |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.MemoService/CreateMemoComment | memos | web/src/hooks/useMemoQueries.ts:324 | memoServiceClient.createMemoComment | server/api/connect_services.go::ConnectServiceHandler.CreateMemoComment |  | the same line: a ternary picks createMemoComment when a parent is given |  |  |
| github.com/usememos/memos | POST | /memos.api.MemoService/UpdateMemo | memos | web/src/hooks/useMemoQueries.ts:398 | memoServiceClient.updateMemo | server/api/connect_services.go::ConnectServiceHandler.UpdateMemo |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.MemoService/DeleteMemo | memos | web/src/hooks/useMemoQueries.ts:471 | memoServiceClient.deleteMemo | server/api/connect_services.go::ConnectServiceHandler.DeleteMemo |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.MemoService/ListMemoComments | memos | web/src/hooks/useMemoQueries.ts:491 | memoServiceClient.listMemoComments | server/api/connect_services.go::ConnectServiceHandler.ListMemoComments |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.MemoService/ListMemoComments | memos | web/src/hooks/useMemoQueries.ts:511 | memoServiceClient.listMemoComments | server/api/connect_services.go::ConnectServiceHandler.ListMemoComments |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.MemoService/DeleteMemoReaction | memos | web/src/hooks/useReactionQueries.ts:21 | memoServiceClient.deleteMemoReaction | server/api/connect_services.go::ConnectServiceHandler.DeleteMemoReaction |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.MemoService/UpsertMemoReaction | memos | web/src/hooks/useReactionQueries.ts:24 | memoServiceClient.upsertMemoReaction | server/api/connect_services.go::ConnectServiceHandler.UpsertMemoReaction |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.MemoService/ListMemoShares | memos | web/src/hooks/useMemoShareQueries.ts:28 | memoServiceClient.listMemoShares | server/api/connect_services.go::ConnectServiceHandler.ListMemoShares |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.MemoService/CreateMemoShare | memos | web/src/hooks/useMemoShareQueries.ts:43 | memoServiceClient.createMemoShare | server/api/connect_services.go::ConnectServiceHandler.CreateMemoShare |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.MemoService/DeleteMemoShare | memos | web/src/hooks/useMemoShareQueries.ts:57 | memoServiceClient.deleteMemoShare | server/api/connect_services.go::ConnectServiceHandler.DeleteMemoShare |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.MemoService/GetSharedMemo | memos | web/src/hooks/useMemoShareQueries.ts:71 | memoServiceClient.getSharedMemo | server/api/connect_services.go::ConnectServiceHandler.GetSharedMemo |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.MemoService/GetLinkMetadata | memos | web/src/hooks/useMemoQueries.ts:309 | memoServiceClient.getLinkMetadata | server/api/connect_services.go::ConnectServiceHandler.GetLinkMetadata |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.SpaceService/ListSpaces | memos | web/src/hooks/useSpaceQueries.ts:112 | spaceServiceClient.listSpaces | server/api/connect_services.go::ConnectServiceHandler.ListSpaces |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.SpaceService/GetSpace | memos | web/src/hooks/useSpaceQueries.ts:136 | spaceServiceClient.getSpace | server/api/connect_services.go::ConnectServiceHandler.GetSpace |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.SpaceService/ListSpaceMembers | memos | web/src/hooks/useSpaceQueries.ts:154 | spaceServiceClient.listSpaceMembers | server/api/connect_services.go::ConnectServiceHandler.ListSpaceMembers |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.SpaceService/ListSpaceInvitations | memos | web/src/hooks/useSpaceQueries.ts:177 | spaceServiceClient.listSpaceInvitations | server/api/connect_services.go::ConnectServiceHandler.ListSpaceInvitations |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.SpaceService/ListUserSpaceInvitations | memos | web/src/hooks/useSpaceQueries.ts:200 | spaceServiceClient.listUserSpaceInvitations | server/api/connect_services.go::ConnectServiceHandler.ListUserSpaceInvitations |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.SpaceService/CreateSpace | memos | web/src/hooks/useSpaceQueries.ts:220 | spaceServiceClient.createSpace | server/api/connect_services.go::ConnectServiceHandler.CreateSpace |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.SpaceService/UpdateSpace | memos | web/src/hooks/useSpaceQueries.ts:236 | spaceServiceClient.updateSpace | server/api/connect_services.go::ConnectServiceHandler.UpdateSpace |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.SpaceService/DeleteSpace | memos | web/src/hooks/useSpaceQueries.ts:252 | spaceServiceClient.deleteSpace | server/api/connect_services.go::ConnectServiceHandler.DeleteSpace |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.SpaceService/CreateSpaceInvitation | memos | web/src/hooks/useSpaceQueries.ts:267 | spaceServiceClient.createSpaceInvitation | server/api/connect_services.go::ConnectServiceHandler.CreateSpaceInvitation |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.SpaceService/DeleteSpaceInvitation | memos | web/src/hooks/useSpaceQueries.ts:284 | spaceServiceClient.deleteSpaceInvitation | server/api/connect_services.go::ConnectServiceHandler.DeleteSpaceInvitation |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.SpaceService/AcceptSpaceInvitation | memos | web/src/hooks/useSpaceQueries.ts:305 | spaceServiceClient.acceptSpaceInvitation | server/api/connect_services.go::ConnectServiceHandler.AcceptSpaceInvitation |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.SpaceService/DeclineSpaceInvitation | memos | web/src/hooks/useSpaceQueries.ts:333 | spaceServiceClient.declineSpaceInvitation | server/api/connect_services.go::ConnectServiceHandler.DeclineSpaceInvitation |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.SpaceService/UpdateSpaceMember | memos | web/src/hooks/useSpaceQueries.ts:357 | spaceServiceClient.updateSpaceMember | server/api/connect_services.go::ConnectServiceHandler.UpdateSpaceMember |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.SpaceService/DeleteSpaceMember | memos | web/src/hooks/useSpaceQueries.ts:379 | spaceServiceClient.deleteSpaceMember | server/api/connect_services.go::ConnectServiceHandler.DeleteSpaceMember |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.AttachmentService/ListAttachments | memos | web/src/hooks/useAttachmentQueries.ts:25 | attachmentServiceClient.listAttachments | server/api/connect_services.go::ConnectServiceHandler.ListAttachments |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.AttachmentService/ListAttachments | memos | web/src/hooks/useAttachmentQueries.ts:35 | attachmentServiceClient.listAttachments | server/api/connect_services.go::ConnectServiceHandler.ListAttachments |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.AttachmentService/ListAttachments | memos | web/src/pages/Attachments.tsx:53 | attachmentServiceClient.listAttachments | server/api/connect_services.go::ConnectServiceHandler.ListAttachments |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.AttachmentService/BatchDeleteAttachments | memos | web/src/hooks/useAttachmentQueries.ts:56 | attachmentServiceClient.batchDeleteAttachments | server/api/connect_services.go::ConnectServiceHandler.BatchDeleteAttachments |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.AttachmentService/UploadAttachment | memos | web/src/components/MemoEditor/edit/services/uploadService.ts:28 | attachmentServiceClient.uploadAttachment | server/api/connect_services.go::ConnectServiceHandler.UploadAttachment |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.AttachmentService/UploadAttachment | memos | web/src/components/MemoEditor/edit/services/uploadService.ts:47 | attachmentServiceClient.uploadAttachment | server/api/connect_services.go::ConnectServiceHandler.UploadAttachment |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.AIService/Transcribe | memos | web/src/components/MemoEditor/edit/services/transcriptionService.ts:18 | aiServiceClient.transcribe | server/api/connect_services.go::ConnectServiceHandler.Transcribe |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.IdentityProviderService/ListIdentityProviders | memos | web/src/components/Settings/InstanceSection.tsx:53 | identityProviderServiceClient.listIdentityProviders | server/api/connect_services.go::ConnectServiceHandler.ListIdentityProviders |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.IdentityProviderService/ListIdentityProviders | memos | web/src/components/Settings/LinkedIdentitySection.tsx:42 | identityProviderServiceClient.listIdentityProviders | server/api/connect_services.go::ConnectServiceHandler.ListIdentityProviders |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.IdentityProviderService/ListIdentityProviders | memos | web/src/components/Settings/SSOSection.tsx:44 | identityProviderServiceClient.listIdentityProviders | server/api/connect_services.go::ConnectServiceHandler.ListIdentityProviders |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.IdentityProviderService/ListIdentityProviders | memos | web/src/hooks/useIdentityProviderQueries.ts:18 | identityProviderServiceClient.listIdentityProviders | server/api/connect_services.go::ConnectServiceHandler.ListIdentityProviders |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.IdentityProviderService/CreateIdentityProvider | memos | web/src/components/CreateIdentityProviderDialog.tsx:334 | identityProviderServiceClient.createIdentityProvider | server/api/connect_services.go::ConnectServiceHandler.CreateIdentityProvider |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.IdentityProviderService/UpdateIdentityProvider | memos | web/src/components/CreateIdentityProviderDialog.tsx:353 | identityProviderServiceClient.updateIdentityProvider | server/api/connect_services.go::ConnectServiceHandler.UpdateIdentityProvider |  |  |  |  |
| github.com/usememos/memos | POST | /memos.api.IdentityProviderService/DeleteIdentityProvider | memos | web/src/components/Settings/SSOSection.tsx:77 | identityProviderServiceClient.deleteIdentityProvider | server/api/connect_services.go::ConnectServiceHandler.DeleteIdentityProvider |  |  |  |  |
| github.com/usememos/memos | GET | /api/sse | memos | web/src/hooks/useLiveMemoRefresh.ts:402 | fetch | server/api/sse_handler.go::handleSSE |  |  |  |  |
| github.com/usememos/memos | GET | /file/users/{identifier}/export | memos | web/src/lib/memo-export.ts:38 | fetch | server/fileserver/memo_export.go::FileServerService.serveMemoExport |  | a HEAD preflight to the GET route; the download itself is a browser navigation to the same URL (line 42) | HEAD | web/src/lib/memo-export.ts:19 |
| github.com/usememos/memos | GET | /file/attachments/{uid}/{filename} | memos | web/src/utils/attachment.ts:16 | fetch | server/fileserver/fileserver.go::FileServerService.serveAttachmentFile |  | the path is /file/${attachment.name}/${filename}, where attachment.name is attachments/{uid}; the same URL, with ?thumbnail=true or ?motion=true, is the src of images and media (lines 40 and 49) |  | web/src/utils/attachment.ts:8 |

## 11. Calls to external services

| method | path | to | what | caller | through |
| --- | --- | --- | --- | --- | --- |
|  |  | openai | audio transcription through the OpenAI SDK (Audio.Transcriptions.New), at the endpoint and with the key of the instance AI setting | provider/ai/stt/openai/openai.go:71 | server/api/ai_service.go:140 |
|  |  | geminiai | GenerateContent with the audio bytes and the instructions, through the genai SDK | provider/ai/audiollm/gemini/gemini.go:120 | server/api/ai_service.go:167 |
|  |  | OAuth2 provider | browser navigation to the provider's authUrl with client_id, redirect_uri, state, scope and the PKCE challenge | web/src/utils/sso.ts:39 |  |
| POST |  | OAuth2 provider | token exchange at the provider's tokenUrl (golang.org/x/oauth2 Exchange) | provider/idp/oauth2/oauth2.go:68 | server/api/auth_service_sso.go:210 |
| GET |  | OAuth2 provider | user info at the provider's userInfoUrl, with the access token | provider/idp/oauth2/oauth2.go:91 | server/api/auth_service_sso.go:214 |
|  |  | SMTP server | SMTP with STARTTLS: connect, authenticate, send the message | internal/email/client.go:95 |  |
|  |  | SMTP server | SMTP over TLS (SSL): connect, authenticate, send the message | internal/email/client.go:130 |  |
| POST |  | Webhook destination | the memo event as JSON, signed, to the URL the user registered; private addresses refused unless allow-listed | internal/webhook/webhook.go:173 |  |
| GET |  | Linked web pages | the page of a link, to read its title, description and image | internal/linkmeta/html_meta.go:245 |  |
| GET |  | Linked web pages | the oEmbed endpoint the page declares | internal/linkmeta/html_meta.go:321 |  |
|  |  | aws.s3 | PutObject of an attachment | provider/storage/s3/s3.go:150 | server/api/attachment_service_storage.go:154 |
|  |  | aws.s3 | GetObject of an attachment, also by byte range | provider/storage/s3/s3.go:182 | server/fileserver/fileserver.go:395 |
|  |  | aws.s3 | HeadObject, to answer an unsatisfiable range with the object size | provider/storage/s3/s3.go:192 |  |
|  |  | aws.s3 | DeleteObject of a deleted attachment | provider/storage/s3/s3.go:219 |  |
|  |  | sqlite | opens the database file with WAL, a busy timeout and immediate transactions | store/db/sqlite/sqlite.go:61 |  |
|  |  | postgresql | opens the connection pool with the DSN | store/db/postgres/postgres.go:27 |  |
|  |  | mysql | opens the connection pool with the DSN | store/db/mysql/mysql.go:35 |  |
| GET |  | OpenFreeMap | the vector style (positron or dark) and its tiles, loaded by MapLibre | web/src/components/map/BasemapLayer.tsx:11 |  |
| GET | /{z}/{x}/{y}.png | OpenStreetMap | raster tiles of tile.openstreetmap.org, loaded by Leaflet | web/src/components/map/map-utils.tsx:10 |  |
| GET | /reverse | OpenStreetMap | Nominatim reverse geocoding: lat, lon, format=json | web/src/components/map/useReverseGeocoding.ts:18 |  |
| GET |  | cloudflare.turnstile | the widget script, when the instance profile names the turnstile provider | web/src/components/ChallengeWidget.tsx:21 |  |
| GET |  | hcaptcha | the widget script, when the instance profile names the hcaptcha provider | web/src/components/ChallengeWidget.tsx:22 |  |
| GET |  | unicode.org | Unicode data files, at development time only | markdown/parser/tagdata/main.go:88 |  |
| GET |  | unicode.org | Unicode data files for the web tag grammar, at development time only | web/scripts/generate-tag-unicode-data.mjs:13 |  |
|  |  | codecov | coverage upload, on pushes to main | .github/workflows/backend-tests.yml:84 |  |
|  |  | docker-hub | image push by digest, then the canary tag for Docker Hub | .github/workflows/build-canary-image.yml:82 |  |
|  |  | GitHub Container Registry | canary image manifest push to ghcr.io/usememos/memos | .github/workflows/build-canary-image.yml:131 |  |
|  |  | docker-hub | image push of a release | .github/workflows/release.yml:274 |  |
|  |  | GitHub Container Registry | release image manifest tags pushed to ghcr.io/usememos/memos | .github/workflows/release.yml:341 |  |
|  |  | GitHub Releases | release assets: packaged binaries and checksums | .github/workflows/release.yml:218 |  |
| GET |  | GitHub Releases | latest release tag from api.github.com | scripts/install.sh:52 |  |
| GET |  | GitHub Releases | binary archive and checksums.txt of the chosen tag | scripts/install.sh:269 |  |
| POST |  | render | the deploy hook held in a repository secret | .github/workflows/demo-deploy.yml:12 |  |
|  |  | Buf Schema Registry | remote plugins of buf generate and the googleapis dependency | proto/buf.gen.yaml:11 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | through |
| --- | --- | --- | --- | --- | --- | --- |
| database/memo | table (sqlite, postgres, mysql) | store/migration/sqlite/LATEST.sql:55, store/migration/postgres/LATEST.sql:54, store/migration/mysql/LATEST.sql:54 | entità | store/db/sqlite/memo.go::DB.CreateMemo, store/db/sqlite/memo.go::DB.UpdateMemo, store/db/sqlite/memo.go::DB.DeleteMemo, store/db/sqlite/memo.go::DB.RefreshMemoDerivedPayload, store/db/sqlite/memo_attachment.go::DB.ApplyMemoMutation, store/db/sqlite/memo_delete_policy.go::DB.DeleteMemoWithPolicy | store/db/sqlite/memo.go::DB.ListMemos, store/db/sqlite/memo.go::DB.CountUserMemos | `{"writes": ["server/api/memo_service.go::APIService.CreateMemo", "server/api/memo_service_comments.go::APIService.CreateMemoComment", "core/memopayload/runner.go::Runner.RunOnce"], "reads": ["server/api/memo_service.go::APIService.ListMemos", "server/frontend/frontend.go::FrontendService.getSitemapXML", "server/api/user_service_memo_export.go::APIService.WriteMemoExport"]}` |
| database/memo_relation | table | store/migration/sqlite/LATEST.sql:73, store/migration/postgres/LATEST.sql:72, store/migration/mysql/LATEST.sql:72 | entità | store/db/sqlite/memo_relation.go::DB.UpsertMemoRelation, store/db/sqlite/memo_relation.go::DB.DeleteMemoRelation, store/db/sqlite/memo_attachment.go::DB.ApplyMemoMutation | store/db/sqlite/memo_relation.go::DB.ListMemoRelations |  |
| database/attachment | table; the blob column holds the content when the storage type is the database | store/migration/sqlite/LATEST.sql:84, store/migration/postgres/LATEST.sql:83, store/migration/mysql/LATEST.sql:83 | entità | store/db/sqlite/attachment.go::DB.CreateAttachment, store/db/sqlite/attachment.go::DB.UpdateAttachment, store/db/sqlite/attachment.go::DB.DeleteAttachment, store/db/sqlite/attachment.go::DB.DeleteAttachments, store/db/sqlite/attachment_delete.go::DB.DeleteAttachmentsWithPolicy, store/db/sqlite/memo_attachment.go::DB.ApplyMemoMutation | store/db/sqlite/attachment.go::DB.ListAttachments, store/db/sqlite/attachment.go::DB.GetAttachmentStorageUsage | `{"writes": ["server/api/attachment_service.go::APIService.persistAttachment"], "reads": ["server/fileserver/fileserver.go::FileServerService.serveAttachmentFile"]}` |
| database/user | table | store/migration/sqlite/LATEST.sql:10, store/migration/postgres/LATEST.sql:9, store/migration/mysql/LATEST.sql:9 | entità | store/db/sqlite/user.go::DB.CreateUser, store/db/sqlite/user.go::DB.UpdateUser, store/db/sqlite/user_delete.go::DB.DeleteUser, store/db/sqlite/user_identity.go::DB.CreateUserWithIdentity | store/db/sqlite/user.go::DB.ListUsers | `{"writes": ["server/api/user_service.go::APIService.CreateUser", "server/api/auth_service_sso.go::APIService.createSSOUser", "core/configuration/apply.go::applyUser"], "reads": ["server/api/auth_service.go::APIService.SignIn"]}` |
| database/user_setting | table, one row per user and key: general, refresh tokens, personal access tokens, webhooks and other settings | store/migration/sqlite/LATEST.sql:27, store/migration/postgres/LATEST.sql:26, store/migration/mysql/LATEST.sql:26 | entità | store/db/sqlite/user_setting.go::DB.UpsertUserSetting, store/db/sqlite/user_setting.go::DB.DeleteUserSettings | store/db/sqlite/user_setting.go::DB.ListUserSettings, store/db/sqlite/user_setting.go::DB.GetUserByPATHash | `{"writes": ["store/user_setting.go::Store.AddUserRefreshToken", "store/user_setting.go::Store.AddUserPersonalAccessToken", "store/user_setting.go::Store.AddUserWebhook"], "reads": ["store/user_setting.go::Store.GetUserWebhooks"]}` |
| database/space | table | store/migration/sqlite/LATEST.sql:35, store/migration/postgres/LATEST.sql:34, store/migration/mysql/LATEST.sql:34 | entità | store/db/sqlite/space.go::DB.CreateSpace, store/db/sqlite/space.go::DB.UpdateSpace, store/db/sqlite/space_delete.go::DB.DeleteSpace | store/db/sqlite/space.go::DB.ListSpaces |  |
| database/space_member | table; a pending invitation is a row with its own status | store/migration/sqlite/LATEST.sql:44, store/migration/postgres/LATEST.sql:43, store/migration/mysql/LATEST.sql:43 | entità | store/db/sqlite/space.go::DB.CreateSpace, store/db/sqlite/space.go::DB.CreateSpaceInvitation, store/db/sqlite/space.go::DB.AcceptSpaceInvitation, store/db/sqlite/space.go::DB.DeclineSpaceInvitation, store/db/sqlite/space.go::DB.RevokeSpaceInvitation, store/db/sqlite/space.go::DB.UpdateSpaceMember, store/db/sqlite/space.go::DB.DeleteSpaceMember | store/db/sqlite/space.go::DB.ListSpaceMembers, store/db/sqlite/space.go::DB.ListSpaceInvitations |  |
| database/reaction | table | store/migration/sqlite/LATEST.sql:123, store/migration/postgres/LATEST.sql:122, store/migration/mysql/LATEST.sql:122 | entità | store/db/sqlite/reaction.go::DB.UpsertReaction, store/db/sqlite/reaction.go::DB.DeleteReaction | store/db/sqlite/reaction.go::DB.ListReactions, store/db/sqlite/reaction.go::DB.GetReaction |  |
| database/memo_share | table | store/migration/sqlite/LATEST.sql:133, store/migration/postgres/LATEST.sql:132, store/migration/mysql/LATEST.sql:132 | entità | store/db/sqlite/memo_share.go::DB.CreateMemoShare, store/db/sqlite/memo_share.go::DB.DeleteMemoShare | store/db/sqlite/memo_share.go::DB.ListMemoShares, store/db/sqlite/memo_share.go::DB.GetMemoShare |  |
| database/inbox | table | store/migration/sqlite/LATEST.sql:113, store/migration/postgres/LATEST.sql:112, store/migration/mysql/LATEST.sql:112 | entità | store/db/sqlite/inbox.go::DB.CreateInbox, store/db/sqlite/inbox.go::DB.UpdateInbox, store/db/sqlite/inbox.go::DB.DeleteInbox | store/db/sqlite/inbox.go::DB.ListInboxes | `{"writes": ["server/api/notification_email.go::APIService.createInboxWithEmailNotification"], "reads": ["server/api/user_service_notifications.go::APIService.ListUserNotifications"]}` |
| database/idp | table | store/migration/sqlite/LATEST.sql:103, store/migration/postgres/LATEST.sql:102, store/migration/mysql/LATEST.sql:102 | entità | store/db/sqlite/idp.go::DB.CreateIdentityProvider, store/db/sqlite/idp.go::DB.UpdateIdentityProvider, store/db/sqlite/idp.go::DB.DeleteIdentityProvider | store/db/sqlite/idp.go::DB.ListIdentityProviders |  |
| database/user_identity | table | store/migration/sqlite/LATEST.sql:146, store/migration/postgres/LATEST.sql:145, store/migration/mysql/LATEST.sql:145 | entità | store/db/sqlite/user_identity.go::DB.CreateUserIdentity, store/db/sqlite/user_identity.go::DB.CreateUserWithIdentity, store/db/sqlite/user_identity.go::DB.DeleteUserIdentities | store/db/sqlite/user_identity.go::DB.ListUserIdentities |  |
| database/system_setting | table of instance settings by name, holding also the schema version and the secret key of the tokens (basic setting) and the configuration state | store/migration/sqlite/LATEST.sql:2, store/migration/postgres/LATEST.sql:2, store/migration/mysql/LATEST.sql:2 | entità | store/db/sqlite/instance_setting.go::DB.UpsertInstanceSetting, store/db/sqlite/instance_setting.go::DB.CreateInstanceSettingIfNotExists, store/db/sqlite/instance_setting.go::DB.UpdateInstanceSettingIfUnchanged, store/db/sqlite/instance_setting.go::DB.DeleteInstanceSetting | store/db/sqlite/instance_setting.go::DB.ListInstanceSettings | `{"writes": ["server/api/instance_service.go::APIService.UpdateInstanceSetting", "server/server.go::Server.getOrUpsertInstanceBasicSetting", "core/configuration/apply.go::applyOperation"], "reads": ["server/api/ai_service.go::APIService.Transcribe", "core/notification/email.go::EmailDispatcher.DispatchInboxEmail"]}` |
| data directory/attachments | files under the data directory, by the path template assets/{timestamp}_{uuid}_{filename} unless the instance sets its own | server/api/attachment_service_storage.go:83 | filesystem | server/api/attachment_service_storage.go::saveAttachmentContent, store/attachment.go:294 | server/api/attachment_service_storage.go::APIService.openAttachmentContent, server/fileserver/fileserver.go::FileServerService.getAttachmentReader |  |
| data directory/.thumbnail_cache | cache of generated thumbnails, with a marker file for a failed one | server/fileserver/fileserver.go:38 | filesystem | server/fileserver/fileserver.go::FileServerService.generateThumbnail, store/attachment.go:410 | server/fileserver/fileserver.go::FileServerService.getOrGenerateThumbnail |  |
| data directory/.motion_cache | cache of the video clips extracted from motion photos | server/fileserver/fileserver.go:41 | filesystem | server/fileserver/fileserver.go::FileServerService.getOrExtractMotionClip, store/attachment.go:410 | server/fileserver/fileserver.go::FileServerService.getOrExtractMotionClip |  |
| data directory/upload temp files | one temp file per chunked upload (attachment or memo import), removed on completion or after 30 minutes | server/api/upload_session.go:183, server/api/upload_session.go:20 | filesystem | server/api/upload_session.go::uploadSessions.create, server/api/upload_session.go:162 | server/api/attachment_upload.go::APIService.finishAttachmentUpload, server/api/user_service_memo_transfer.go::APIService.ImportMemos |  |
| data directory/memos_<mode>.db | the SQLite database file, when the driver is sqlite and no DSN is given | internal/profile/profile.go:119 | filesystem | store/db/sqlite/sqlite.go::NewDB | store/db/sqlite/sqlite.go::NewDB |  |
| configuration directory/*.json | declarative configuration files, with ${env:NAME} and ${file:PATH} references | core/configuration/configuration.go:26 | filesystem |  | core/configuration/configuration.go::Load |  |
| s3 bucket/attachment objects | objects of the configured S3 storage, keyed by the path template | server/api/attachment_service_storage.go:154 | servizio o API | provider/storage/s3/s3.go::Driver.UploadObject, provider/storage/s3/s3.go::Driver.DeleteObject | provider/storage/s3/s3.go::Driver.GetObjectStream |  |
| memory/store caches | in-memory caches of instance settings, users and user settings, with a periodic cleanup | store/store.go:52, store/store.go:53, store/store.go:54 | entità | store/cache.go | store/cache.go |  |
| memory/sse clients | the subscribers of the SSE hub, one buffered channel per connection | server/api/sse_hub.go:26 | coda | server/api/sse_hub.go::SSEHub.Subscribe, server/api/sse_hub.go::SSEHub.publish | server/api/sse_handler.go::handleSSE |  |
| memory/rate limiter | in-memory counters per scope and caller; lost at restart, not shared between replicas | server/api/api.go:293 | entità | server/api/ratelimit.go | server/api/ratelimit.go |  |
| memory/link metadata cache | in-memory cache of fetched link metadata | internal/linkmeta/html_meta.go:180 | entità | internal/linkmeta/html_meta.go::HTMLMetaFetcher.setCached | internal/linkmeta/html_meta.go::HTMLMetaFetcher.getCached |  |
| cookies/memos_refresh | browser cookie with the refresh token, set by the server | server/auth/token.go:50 | entità | server/api/auth_service_session.go::APIService.buildRefreshTokenCookie, server/api/auth_service_session.go::APIService.clearAuthCookies | server/auth/extract.go:28 |  |
| localStorage/memos_access_token | browser localStorage: the access token, with memos_token_expires_at beside it | web/src/auth-state.ts:6, web/src/auth-state.ts:7 | entità | web/src/auth-state.ts:84, web/src/auth-state.ts:90 | web/src/auth-state.ts:55, web/src/auth-state.ts:112 |  |
| sessionStorage/oauth_state | browser sessionStorage: the OAuth state, the PKCE verifier and the return target of one SSO attempt | web/src/utils/oauth.ts:1 | entità | web/src/utils/oauth.ts:91, web/src/utils/oauth.ts:117 | web/src/utils/oauth.ts:106, web/src/utils/oauth.ts:147 |  |
| localStorage/memo drafts | browser localStorage: one draft per editor key | web/src/components/MemoEditor/edit/draftKey.ts | entità | web/src/components/MemoEditor/edit/services/cacheService.ts:94, web/src/components/MemoEditor/edit/services/cacheService.ts:158 | web/src/components/MemoEditor/edit/services/cacheService.ts:132 |  |
| localStorage/device preferences | browser localStorage: memos-device-preferences, memos-view-setting, memos-locale, memos-theme, the sidebar width and the dismissed welcome guide | web/src/hooks/useDevicePreferences.ts:15, web/src/contexts/ViewContext.tsx:32, web/src/utils/i18n.ts:6, web/src/utils/theme.ts:21 | entità | web/src/hooks/useDevicePreferences.ts:72, web/src/contexts/ViewContext.tsx:67, web/src/utils/i18n.ts:44, web/src/utils/theme.ts:102, web/src/components/AppSidebar/useSidebarWidth.ts:66, web/src/components/WelcomeGuide/useWelcomeGuide.ts:21 | web/src/hooks/useDevicePreferences.ts:44, web/src/contexts/ViewContext.tsx:39, web/src/utils/i18n.ts:35, web/src/utils/theme.ts:90, web/src/components/AppSidebar/useSidebarWidth.ts:34, web/src/components/WelcomeGuide/useWelcomeGuide.ts:13 |  |
| react-query cache | in-memory cache of server data in the browser, invalidated by mutations and by SSE events | web/src/lib/query-client.ts | entità | web/src/hooks/useLiveMemoRefresh.ts:481 | web/src/hooks/useMemoQueries.ts:265 |  |

## 13. Configuration

| kind | declared_in | key | default | reads | note |
| --- | --- | --- | --- | --- | --- |
| Viper key port: flag, or environment with the MEMOS_ prefix | cmd/memos/main.go:65, cmd/memos/main.go:61, scripts/Dockerfile:53 | MEMOS_PORT / --port | 8081 | cmd/memos/main.go:123 | the image sets MEMOS_PORT=5230 |
| Viper key addr | cmd/memos/main.go:64 | MEMOS_ADDR / --addr |  | cmd/memos/main.go:122 |  |
| Viper key unix-sock; overrides addr and port | cmd/memos/main.go:66 | MEMOS_UNIX_SOCK / --unix-sock |  | cmd/memos/main.go:124 |  |
| Viper key data: the data directory | cmd/memos/main.go:67, cmd/memos/config.go:99 | MEMOS_DATA / --data |  | cmd/memos/main.go:125, cmd/memos/config.go:213, internal/profile/profile.go:76 |  |
| Viper key driver: sqlite, mysql or postgres | cmd/memos/main.go:68, cmd/memos/main.go:60, cmd/memos/config.go:100 | MEMOS_DRIVER / --driver | sqlite | cmd/memos/main.go:126, cmd/memos/config.go:214, store/db/db.go:19 |  |
| Viper key dsn; in the image MEMOS_DSN_FILE names a file that holds it | cmd/memos/main.go:69, cmd/memos/config.go:101, scripts/entrypoint.sh:50 | MEMOS_DSN / --dsn |  | cmd/memos/main.go:127, cmd/memos/config.go:215, store/db/postgres/postgres.go:27 |  |
| Viper key demo: demo mode, seeds the sample data | cmd/memos/main.go:63 | MEMOS_DEMO / --demo | no | cmd/memos/main.go:121, cmd/memos/main.go:173 |  |
| Viper key instance-url: the canonical external URL | cmd/memos/main.go:70 | MEMOS_INSTANCE_URL / --instance-url |  | cmd/memos/main.go:128 |  |
| Viper key rate-limit | cmd/memos/main.go:74 | MEMOS_RATE_LIMIT / --rate-limit | yes | cmd/memos/main.go:129, server/api/api.go:290 |  |
| Viper key trusted-proxies | cmd/memos/main.go:77 | MEMOS_TRUSTED_PROXIES / --trusted-proxies | private | cmd/memos/main.go:130, server/server.go:68 |  |
| Viper key log-level | cmd/memos/main.go:73 | MEMOS_LOG_LEVEL / --log-level | info | cmd/memos/main.go:30 |  |
| Viper key config-dir: the directory of declarative configuration files | cmd/memos/main.go:75, core/configuration/configuration.go:26, cmd/memos/config.go:98 | MEMOS_CONFIG_DIR / --config-dir | /etc/memos/config | cmd/memos/main.go:273, cmd/memos/config.go:42 |  |
| Viper key config-apply: startup or off | cmd/memos/main.go:76 | MEMOS_CONFIG_APPLY / --config-apply | startup | cmd/memos/main.go:266 |  |
| Viper key webhook-private-network-allowlist | cmd/memos/main.go:72 | MEMOS_WEBHOOK_PRIVATE_NETWORK_ALLOWLIST / --webhook-private-network-allowlist |  | cmd/memos/main.go:205 |  |
| Viper key allow-private-webhooks, deprecated | cmd/memos/main.go:71 | MEMOS_ALLOW_PRIVATE_WEBHOOKS / --allow-private-webhooks | no | cmd/memos/main.go:135 |  |
| environment of the image's entrypoint: the user the process drops to | scripts/entrypoint.sh:5, scripts/entrypoint.sh:6 | MEMOS_UID, MEMOS_GID | 10001 | scripts/entrypoint.sh:20 |  |
| environment of the Vite dev server: where /api, /memos.api and /file are proxied | web/vite.config.mts:7 | DEV_PROXY_SERVER | http://localhost:8081 | web/vite.config.mts:8 |  |
| environment of the store tests: the database to test; empty in the store group of CI, which then tests all three | .github/workflows/backend-tests.yml:80, .github/workflows/backend-tests.yml:64, .github/workflows/upgrade-smoke.yml:66 | DRIVER |  | store/test/store.go:122, store/test/main_test.go:14 |  |
| build arguments of the image, injected into internal/version with -ldflags | scripts/Dockerfile:17 | VERSION, COMMIT |  | scripts/Dockerfile:24 |  |
| Windows environment: the default data directory is %ProgramData%\memos | internal/profile/profile.go:78 | ProgramData |  | internal/profile/profile.go:78 |  |
| environment names referenced from the declarative configuration; the names are in the operator's files, not in the repository | core/configuration/configuration.go:47 | ${env:NAME} in configuration files |  | core/configuration/decode.go:176 |  |
| not environment: storage, email, AI providers, access mode and usage limits are rows of system_setting, edited in the app or declared in the configuration directory | proto/store/instance_setting.proto | instance settings |  | store/instance_setting.go |  |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | env | runner | scope | needs | in_daodan | note | shell | before | from_docs | port | port_in | surface | targets | also_in | configured_in | interactive | whole_system |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | github.com/usememos/memos |  |  | . | go, test, -v, -coverprofile=coverage.out, -covermode=atomic, ./store/... | ci | dichiarato | .github/workflows/backend-tests.yml:64 | DRIVER= go test -v -coverprofile=coverage.out -covermode=atomic ./store/... | Tests the store on all three drivers: the line empties DRIVER, so the tests run on SQLite and then on MySQL and PostgreSQL in containers started by testcontainers. | `{"DRIVER": ""}` | go test | integration | `{"services": [{"name": "mysql", "at": "store/test/containers.go:103"}, {"name": "postgres", "at": "store/test/containers.go:205"}], "tools": [{"name": "go", "at": ".github/workflows/backend-tests.yml:57"}, {"name": "docker", "at": "store/test/containers.go:88"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/usememos/memos |  |  | . | go, test, -v, -race, -coverprofile=coverage.out, -covermode=atomic, ./server/... | ci | dichiarato | .github/workflows/backend-tests.yml:69 | go test -v -race -coverprofile=coverage.out -covermode=atomic ./server/... | Tests the server packages with the race detector: unit tests beside the code and service tests that boot the real server on SQLite (server/api/test, server/test). |  | go test |  | `{"env": [{"name": "DRIVER", "at": ".github/workflows/backend-tests.yml:80"}], "tools": [{"name": "go", "at": ".github/workflows/backend-tests.yml:57"}]}` | not measured | scope is omitted: the command runs unit and integration tests together. |  |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/usememos/memos |  |  | . | go, test, -v, -race, -coverprofile=coverage.out, -covermode=atomic, ./internal/... | ci | dichiarato | .github/workflows/backend-tests.yml:72 | go test -v -race -coverprofile=coverage.out -covermode=atomic ./internal/... | Tests the internal packages with the race detector: no test opens a database or a container (one, internal/webhook, uses a fake HTTP server inside the process). |  | go test | unit | `{"tools": [{"name": "go", "at": ".github/workflows/backend-tests.yml:57"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/usememos/memos |  |  | . | go, test, -v, -race, -coverprofile=coverage.out, -covermode=atomic, ./cmd/..., ./core/..., ./markdown/..., ./filter/..., ./provider/..., ./proto/... | ci | dichiarato | .github/workflows/backend-tests.yml:76 | ./cmd/... ./core/... ./markdown/... ./filter/... ./provider/... ./proto/... | Tests the other packages (cmd, core, markdown, filter, provider, proto) with the race detector. |  | go test |  | `{"tools": [{"name": "go", "at": ".github/workflows/backend-tests.yml:57"}]}` | not measured | The command is on two lines of the workflow (75 and 76). scope is omitted: beside the unit tests some open a real SQLite store (cmd/memos/config_test.go, core/configuration/apply_test.go, core/memopayload/runner_test.go). |  |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/usememos/memos |  |  | . | go, test, -v, ./scripts/... | ci | dichiarato | .github/workflows/upgrade-smoke.yml:58 | go test -v ./scripts/... | Tests the release, install and entrypoint scripts: the Go tests run them as processes, with fake commands on the PATH. |  | go test | integration | `{"tools": [{"name": "go", "at": ".github/workflows/upgrade-smoke.yml:55"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/usememos/memos |  |  | . | go, test, -v, -timeout, 30m, -run, 'TestMigration\|TestUpgrade\|TestFreshInstall', ./store/test/... | ci | dichiarato | .github/workflows/upgrade-smoke.yml:64 | go test -v -timeout 30m -run 'TestMigration\|TestUpgrade\|TestFreshInstall' ./store/test/... | Tests migration, upgrade from the stable version and fresh install, once per driver (the matrix gives DRIVER: sqlite, mysql, postgres); testcontainers starts the containers. |  | go test | integration | `{"services": [{"name": "mysql", "at": "store/test/containers.go:103"}, {"name": "postgres", "at": "store/test/containers.go:205"}], "env": [{"name": "DRIVER", "at": ".github/workflows/upgrade-smoke.yml:66"}], "tools": [{"name": "go", "at": ".github/workflows/upgrade-smoke.yml:55"}, {"name": "docker", "at": "store/test/containers.go:88"}]}` | not measured |  | yes | `[{"root": ".", "argv": ["go", "test", "-v", "./scripts/..."], "declared_in": ".github/workflows/upgrade-smoke.yml:58"}]` |  |  |  |  |  |  |  |  |  |
| tests | github.com/usememos/memos |  |  | . | ./scripts/release_smoke_test.sh | ci | dichiarato | .github/workflows/upgrade-smoke.yml:83 | run: ./scripts/release_smoke_test.sh | Tests the whole release: builds the front end and the candidate image, then checks a fresh install and the upgrade from the stable version through /healthz. |  | sh | integration | `{"tools": [{"name": "docker", "at": "scripts/release_smoke_test.sh:170"}, {"name": "pnpm", "at": ".github/workflows/upgrade-smoke.yml:80"}]}` | not measured | It wants the full git history with the tags (fetch-depth: 0 at line 77 of the workflow), from which it derives the previous stable version. |  |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/usememos/memos |  |  | . | ./scripts/entrypoint_test.sh | ci | dichiarato | .github/workflows/upgrade-smoke.yml:93 | run: ./scripts/entrypoint_test.sh | Tests how the image's entrypoint treats MEMOS_DSN and MEMOS_DSN_FILE. |  | sh | integration |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/usememos/memos |  |  | . | go, test, ./... | project | dichiarato | AGENTS.md:41 | go test ./... | Runs all the Go tests of the module. |  | go test |  |  | not measured | Only the repository's guide writes it; CI declares narrower commands, per group. scope is omitted: all the tests together, unit and integration. |  |  | yes |  |  |  |  |  |  |  |  |
| prepares | github.com/usememos/memos |  |  | . | go, mod, download | project | dichiarato | scripts/Dockerfile:10 | go mod download | Downloads the Go dependencies inside the build image, before the source is copied. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | github.com/usememos/memos | Web app |  | . | go, run, -buildvcs=true, ./cmd/memos, --port, 8081 | project | dichiarato | AGENTS.md:39 | go run -buildvcs=true ./cmd/memos --port 8081 | Starts the server from source on port 8081, with SQLite in the data directory; it also serves the web app, but only the one built into server/frontend/dist. |  |  |  | `{"commands": [{"name": "prepares of memos", "at": "scripts/Dockerfile:15"}], "files": [{"name": "server/frontend/dist", "at": "server/frontend/frontend.go:20"}]}` | not measured | In the repository server/frontend/dist holds a placeholder: without the release build of the front end the server answers but the web app is not there. The database migration runs by itself at start. |  |  | yes | 8081 | AGENTS.md:39 | web |  |  |  |  |  |
| starts | github.com/usememos/memos | Web app |  | . | /usr/local/memos/entrypoint.sh, /usr/local/memos/memos | project | dichiarato | scripts/Dockerfile:57 | ENTRYPOINT ["/usr/local/memos/entrypoint.sh", "/usr/local/memos/memos"] | Starts the binary inside the image: the entrypoint fixes the permissions of the data directory, drops to the non-root user and launches memos on port 5230. |  |  |  | `{"commands": [{"name": "builds of github.com/usememos/memos", "at": "scripts/Dockerfile:22"}, {"name": "prepares of memos", "at": "scripts/Dockerfile:15"}], "tools": [{"name": "docker", "at": "scripts/Dockerfile:1"}]}` | not measured | It runs inside the image built from scripts/Dockerfile, with working directory /var/opt/memos: root is not a folder of the project. |  |  |  | 5230 | scripts/Dockerfile:53 | web |  |  |  |  |  |
| builds | github.com/usememos/memos |  |  | . | go, build, -o, "$OUTPUT", ./cmd/memos | project | dichiarato | scripts/build.sh:28 | go build -o "$OUTPUT" ./cmd/memos | Compiles the binary into build/memos (or memos.exe). |  |  |  |  | not measured | It is a line of scripts/build.sh, which first moves to the root and prepares the caches; no file declares the command that launches the script. | yes |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/usememos/memos |  |  | . | go, build, -trimpath, -ldflags="-s -w -X github.com/usememos/memos/internal/version.Version=${VERSION} -X github.com/usememos/memos/internal/version.Commit=${COMMIT} -extldflags '-static'", -tags, netgo,osusergo, -o, memos, ./cmd/memos | project | dichiarato | scripts/Dockerfile:25 | -tags netgo,osusergo | Compiles the static binary inside the image. | `{"CGO_ENABLED": "0", "GOOS": "$TARGETOS", "GOARCH": "$TARGETARCH"}` |  |  | `{"env": [{"name": "VERSION", "at": "scripts/Dockerfile:20"}, {"name": "COMMIT", "at": "scripts/Dockerfile:17"}], "commands": [{"name": "prepares of memos", "at": "scripts/Dockerfile:15"}, {"name": "prepares of github.com/usememos/memos", "at": "scripts/Dockerfile:10"}]}` | not measured | The command is on several lines of one RUN (20 to 27); VERSION and COMMIT are build arguments of the image, BuildKit gives TARGETOS and TARGETARCH. | yes |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/usememos/memos |  |  | . | go, build, -trimpath, -ldflags="-s -w -X github.com/usememos/memos/internal/version.Version=${{ needs.prepare.outputs.version }} -X github.com/usememos/memos/internal/version.Commit=${{ github.sha }} -extldflags '-static'", -tags, netgo,osusergo, -o, "build/${output_name}", ./cmd/memos | ci | dichiarato | .github/workflows/release.yml:138 | -tags netgo,osusergo | Compiles the binary of one platform in the release workflow, after downloading the built front end. |  |  |  | `{"commands": [{"name": "prepares of memos", "at": ".github/workflows/release.yml:78"}], "tools": [{"name": "go", "at": ".github/workflows/release.yml:113"}], "files": [{"name": "server/frontend/dist", "at": ".github/workflows/release.yml:116"}]}` | not measured | The step sets GOOS, GOARCH, GOARM and CGO_ENABLED from the matrix (lines 123 to 126). | yes |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/usememos/memos |  | scripts/release_smoke_test.sh | . | docker, build, --file, "$REPO_ROOT/scripts/Dockerfile", --build-arg, VERSION="$build_version", --build-arg, COMMIT="$commit_sha", --tag, "$image_tag", "$REPO_ROOT" | project | dichiarato | scripts/release_smoke_test.sh:172 | --build-arg VERSION="$build_version" | Builds the candidate image from scripts/Dockerfile, inside the release test. |  |  |  | `{"commands": [{"name": "prepares of memos", "at": "scripts/release_smoke_test.sh:166"}], "tools": [{"name": "docker", "at": "scripts/release_smoke_test.sh:170"}]}` | not measured |  | yes |  |  |  |  |  |  |  |  |  |  |
| prepares | memos |  |  | web | pnpm, install, --frozen-lockfile | ci | dichiarato | .github/actions/setup-web/action.yml:23 | run: pnpm install --frozen-lockfile | Installs the dependencies of the web app from the lockfile; it is the step of the composite action every front-end workflow uses. |  |  |  | `{"tools": [{"name": "pnpm", "at": ".github/actions/setup-web/action.yml:8"}, {"name": "node", "at": ".github/actions/setup-web/action.yml:14"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | memos |  |  | web | vite, build, --mode, release, --outDir=../server/frontend/dist, --emptyOutDir | project | dichiarato | web/package.json:11 | "release": "vite build --mode release --outDir=../server/frontend/dist --emptyOutDir" | The release script: builds the web app into server/frontend/dist, from which the Go binary embeds it. |  |  |  | `{"commands": [{"name": "prepares of memos", "at": ".github/actions/setup-web/action.yml:23"}]}` | not measured |  |  |  |  |  |  |  | github.com/usememos/memos |  |  |  |  |
| prepares | memos |  |  | web | pnpm, release | ci | dichiarato | .github/workflows/build-canary-image.yml:24 | run: pnpm release | The release build of the front end in CI, for the canary image and for the release: it fills server/frontend/dist, then handed as an artifact to whoever compiles the server. |  |  |  | `{"tools": [{"name": "pnpm", "at": ".github/workflows/build-canary-image.yml:21"}]}` | not measured |  |  | `[{"root": "web", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/actions/setup-web/action.yml:23"}]` |  |  |  |  | github.com/usememos/memos | .github/workflows/release.yml:78 |  |  |  |
| prepares | memos |  | scripts/release_smoke_test.sh | web | pnpm, release | project | dichiarato | scripts/release_smoke_test.sh:166 | pnpm release | The release build of the front end inside the release test, before the candidate image is built. |  |  |  |  | not measured |  |  |  |  |  |  |  | github.com/usememos/memos |  |  |  |  |
| tests | memos |  |  | web | pnpm, test | ci | dichiarato | .github/workflows/frontend-tests.yml:34 | run: pnpm test | Runs the Vitest tests of the web app in jsdom, after the install and the lint. |  | vitest | unit | `{"tools": [{"name": "pnpm", "at": ".github/workflows/frontend-tests.yml:26"}]}` | not measured |  |  | `[{"root": "web", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/actions/setup-web/action.yml:23"}, {"root": "web", "argv": ["pnpm", "lint"], "declared_in": ".github/workflows/frontend-tests.yml:30"}]` |  |  |  |  |  |  |  |  |  |
| tests | memos |  |  | web | vitest, run | project | dichiarato | web/package.json:15 | "test": "vitest run" | The test script: one run of the Vitest tests (tests/**/*.test.ts and .tsx, jsdom environment). |  | vitest | unit | `{"commands": [{"name": "prepares of memos", "at": ".github/actions/setup-web/action.yml:23"}]}` | not measured |  |  |  |  |  |  |  |  |  | web/vitest.config.mts:17 |  |  |
| tests | memos |  |  | web | vitest | project | dichiarato | web/package.json:16 | "test:watch": "vitest" | The test:watch script: the Vitest tests watching for changes, until a person stops it. |  | vitest | unit |  | not measured |  |  |  |  |  |  |  |  |  | web/vitest.config.mts:17 | yes |  |
| tests | memos |  |  | web | vitest, run, --coverage | project | dichiarato | web/package.json:17 | "test:coverage": "vitest run --coverage" | The test:coverage script: the Vitest tests with coverage. |  | vitest | unit |  | not measured | No Vitest coverage provider is among the dependencies of web/package.json. |  |  |  |  |  |  |  |  | web/vitest.config.mts:17 |  |  |
| starts | memos | Web app |  | web | vite | project | dichiarato | web/package.json:9 | "dev": "vite" | The Vite dev server on port 3001: it serves the web app and forwards /api, /memos.api and /file to the server on localhost:8081 (or to DEV_PROXY_SERVER). |  |  |  | `{"commands": [{"name": "starts of github.com/usememos/memos", "at": "web/vite.config.mts:7"}, {"name": "prepares of memos", "at": ".github/actions/setup-web/action.yml:23"}]}` | not measured |  |  |  |  | 3001 | web/vite.config.mts:18 | web |  |  |  |  |  |
| builds | memos |  |  | web | vite, build | project | dichiarato | web/package.json:10 | "build": "vite build" | The build script: the production build into web/dist. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | memos |  |  | web | pnpm, build | ci | dichiarato | .github/workflows/frontend-tests.yml:48 | run: pnpm build | The production build in the workflow of the front-end tests. |  |  |  | `{"tools": [{"name": "pnpm", "at": ".github/workflows/frontend-tests.yml:44"}]}` | not measured |  |  | `[{"root": "web", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/actions/setup-web/action.yml:23"}]` |  |  |  |  |  |  |  |  |  |
| builds | proto |  |  | proto | buf, generate | project | dichiarato | AGENTS.md:61 | cd proto && buf generate | Regenerates from the definitions the Go code, the gateway and the OpenAPI document in proto/gen and the TypeScript in web/src/types/proto. |  |  |  | `{"services": [{"name": "buf.build", "at": "proto/buf.gen.yaml:11"}], "tools": [{"name": "buf", "at": "AGENTS.md:61"}]}` | not measured | The plugins are remote: it needs the network towards Buf's registry. The generated code is already in the repository, so it is needed only after a change to the proto files. |  |  | yes |  |  |  | github.com/usememos/memos, memos |  | proto/buf.gen.yaml:1 |  |  |
| starts |  | Web app |  | scripts | docker, compose, up | convention | dichiarato | scripts/compose.yaml:2 | memos: | Starts the whole of Memos from the compose file, with the folder ~/.memos as its data. |  |  |  | `{"tools": [{"name": "docker", "at": "scripts/compose.yaml:3"}]}` | not measured | It starts the published image neosmemo/memos:stable, not this source. The file has no command of its own: docker compose up is the tool's command for a compose file. |  |  |  | 5230 | scripts/compose.yaml:8 | web |  |  |  |  | yes |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | port | rests_on | in_daodan | whole_system | port_in | surface | before |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | github.com/usememos/memos |  | . | dlv, debug, ./cmd/memos, --, --port, 8081 | proposal | proposto | Starts the server under the Delve debugger on port 8081. | The project declares no debugger: Delve is the debugger of Go, and the package to start and the port are those of the start command. | 8081 | AGENTS.md:39, cmd/memos/main.go:246, cmd/memos/main.go:61, go.mod:3 | not measured |  |  |  |  |
| starts |  | Web app | . | go, run, -buildvcs=true, ./cmd/memos, --port, 8081 | proposal | proposto | Starts the whole of Memos from this source: installs and builds the web app into the server, then starts the server on port 8081. | No file starts everything from source: the system is one process, because the Go binary embeds and serves the web app, so it is enough to build the front end into server/frontend/dist first and then start the server. | 8081 | AGENTS.md:39, web/package.json:11, server/frontend/frontend.go:20, cmd/memos/main.go:61, scripts/Dockerfile:15 | not measured | yes | AGENTS.md:39 | web | `[{"root": "web", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/actions/setup-web/action.yml:23"}, {"root": "web", "argv": ["pnpm", "release"], "declared_in": "web/package.json:11"}]` |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MEMOS_PORT | The port the server listens on (also --port); 8081 from the code, 5230 in the image. | no | github.com/usememos/memos | starts | cmd/memos/main.go:123 | no | cmd/memos/main.go:61 | `[{"where": "dockerfile", "at": "scripts/Dockerfile:53", "how": "literal"}]` |  |
| MEMOS_ADDR | The address the server listens on (also --addr); empty, every interface. | no | github.com/usememos/memos | starts | cmd/memos/main.go:122 | no | cmd/memos/main.go:64 |  |  |
| MEMOS_UNIX_SOCK | The Unix socket to listen on instead of address and port (also --unix-sock). | no | github.com/usememos/memos | starts | cmd/memos/main.go:124 | no | cmd/memos/main.go:66 |  |  |
| MEMOS_DATA | The data directory of the instance (also --data): SQLite database, attachments, caches; without it the profile chooses one. | no | github.com/usememos/memos | starts | cmd/memos/main.go:125, cmd/memos/config.go:213 | no | internal/profile/profile.go:76 |  |  |
| MEMOS_DRIVER | The database driver (also --driver): sqlite, mysql or postgres. | no | github.com/usememos/memos | starts | cmd/memos/main.go:126, cmd/memos/config.go:214 | no | cmd/memos/main.go:60 |  |  |
| MEMOS_DSN | The connection string of the database (also --dsn), with the credentials for MySQL and PostgreSQL; without it, the SQLite file in the data directory. | yes | github.com/usememos/memos | starts | cmd/memos/main.go:127, cmd/memos/config.go:215 | no | internal/profile/profile.go:120 | `[{"where": "script", "at": "scripts/entrypoint.sh:50", "how": "reference"}]` |  |
| MEMOS_DSN_FILE | In the image, the path of a file that holds the connection string: the entrypoint reads it and sets MEMOS_DSN. | no | github.com/usememos/memos | starts | scripts/entrypoint.sh:50 | no |  |  |  |
| MEMOS_UID | In the image, the user the entrypoint drops to before it starts the server. | no | github.com/usememos/memos | starts | scripts/entrypoint.sh:5 | no | scripts/entrypoint.sh:5 |  |  |
| MEMOS_GID | In the image, the group the entrypoint drops to before it starts the server. | no | github.com/usememos/memos | starts | scripts/entrypoint.sh:6 | no | scripts/entrypoint.sh:6 |  |  |
| MEMOS_DEMO | Demo mode (also --demo): loads the sample content on SQLite and uses a fixed key for the tokens. | no | github.com/usememos/memos | starts | cmd/memos/main.go:121 | no | cmd/memos/main.go:59 |  |  |
| MEMOS_INSTANCE_URL | The public address of the instance (also --instance-url). | no | github.com/usememos/memos | starts | cmd/memos/main.go:128 | no | cmd/memos/main.go:70 | `[{"where": "script", "at": "scripts/release_smoke_test.sh:241", "how": "literal"}]` | robots.txt, sitemap.xml and absolute links |
| MEMOS_RATE_LIMIT | Turns the request rate limits on or off (also --rate-limit). | no | github.com/usememos/memos | starts | cmd/memos/main.go:129 | no | cmd/memos/main.go:74 |  |  |
| MEMOS_TRUSTED_PROXIES | The proxies whose headers with the client's address the server accepts (also --trusted-proxies). | no | github.com/usememos/memos | starts | cmd/memos/main.go:130 | no | cmd/memos/main.go:77 |  |  |
| MEMOS_LOG_LEVEL | The log level (also --log-level). | no | github.com/usememos/memos | starts | cmd/memos/main.go:30 | no | cmd/memos/main.go:73 |  |  |
| MEMOS_CONFIG_DIR | The directory of the declarative configuration files (also --config-dir). | no | github.com/usememos/memos | starts, prepares | cmd/memos/main.go:273, cmd/memos/config.go:42 | no | core/configuration/configuration.go:26 |  |  |
| MEMOS_CONFIG_APPLY | When to apply the declarative configuration: startup or off (also --config-apply). | no | github.com/usememos/memos | starts | cmd/memos/main.go:266 | no | cmd/memos/main.go:76 |  |  |
| MEMOS_WEBHOOK_PRIVATE_NETWORK_ALLOWLIST | The private destinations webhooks may reach (also --webhook-private-network-allowlist). | no | github.com/usememos/memos | starts | cmd/memos/main.go:205 | no | cmd/memos/main.go:72 |  | webhooks towards private networks |
| MEMOS_ALLOW_PRIVATE_WEBHOOKS | Deprecated option that removes the private-network protection of webhooks (also --allow-private-webhooks). | no | github.com/usememos/memos | starts | cmd/memos/main.go:135 | no | cmd/memos/main.go:71 |  |  |
| ProgramData | On Windows, the system folder under which the server puts its data when MEMOS_DATA is missing. | no | github.com/usememos/memos | starts | internal/profile/profile.go:78 | no |  |  |  |
| DEV_PROXY_SERVER | The address of the server to which the Vite dev server forwards /api, /memos.api and /file; without it, http://localhost:8081. | no | memos | starts | web/vite.config.mts:8 | no | web/vite.config.mts:7 |  |  |
| DRIVER | The database the store tests run on: sqlite, mysql or postgres; empty, all three for the store/test package. | no | github.com/usememos/memos | tests | store/test/store.go:122, store/test/main_test.go:14 | no | store/test/store.go:124 | `[{"where": "ci", "at": ".github/workflows/backend-tests.yml:64", "how": "empty"}, {"where": "ci", "at": ".github/workflows/backend-tests.yml:80", "how": "literal"}, {"where": "ci", "at": ".github/workflows/upgrade-smoke.yml:66", "how": "reference"}]` |  |
| SKIP_CONTAINER_TESTS | At 1, skips the store tests that want a container. | no | github.com/usememos/memos | tests | store/test/containers.go:85 | no |  |  |  |
| MEMOS_TEST_IMAGE_BUILT | At 1, tells the upgrade tests that the local image memos-test:local is already built. | no | github.com/usememos/memos | tests | store/test/containers.go:330 | no |  |  |  |
| MEMOS_SMOKE_CANDIDATE_IMAGE | An already built candidate image to try in the release test; without it the script builds one. | no | github.com/usememos/memos | tests | scripts/release_smoke_test.sh:13 | no | scripts/release_smoke_test.sh:13 |  |  |
| MEMOS_SMOKE_PREVIOUS_IMAGE | The image of the stable version to try the upgrade from; without it the script derives it from the tags. | no | github.com/usememos/memos | tests | scripts/release_smoke_test.sh:14 | no | scripts/release_smoke_test.sh:14 |  |  |
| MEMOS_SMOKE_KEEP_RESOURCES | At 1, leaves the containers and volumes of the release test after the run. | no | github.com/usememos/memos | tests | scripts/release_smoke_test.sh:15 | no | scripts/release_smoke_test.sh:15 |  |  |
| VERSION | Build argument of the image: the version written into the binary; without it the image build stops. | no | github.com/usememos/memos | builds, release | scripts/Dockerfile:20 | yes |  | `[{"where": "ci", "at": ".github/workflows/build-canary-image.yml:88", "how": "reference"}, {"where": "ci", "at": ".github/workflows/release.yml:144", "how": "reference"}, {"where": "ci", "at": ".github/workflows/release.yml:280", "how": "reference"}, {"where": "script", "at": "scripts/release_smoke_test.sh:172", "how": "reference"}]` |  |
| COMMIT | Build argument of the image: the commit written into the binary. | no | github.com/usememos/memos | builds, release | scripts/Dockerfile:24 | no | scripts/Dockerfile:17 | `[{"where": "ci", "at": ".github/workflows/build-canary-image.yml:89", "how": "reference"}, {"where": "ci", "at": ".github/workflows/release.yml:281", "how": "reference"}, {"where": "script", "at": "scripts/release_smoke_test.sh:173", "how": "reference"}]` |  |
| DOCKER_HUB_USERNAME | The name of the Docker Hub account with which the workflows publish the image. | yes |  | release | .github/workflows/build-canary-image.yml:70, .github/workflows/build-canary-image.yml:140, .github/workflows/release.yml:262, .github/workflows/release.yml:325 | yes |  | `[{"where": "ci", "at": ".github/workflows/build-canary-image.yml:70", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-canary-image.yml:140", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release.yml:262", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release.yml:325", "how": "secret"}]` |  |
| DOCKER_HUB_TOKEN | The Docker Hub token with which the workflows publish the image. | yes |  | release | .github/workflows/build-canary-image.yml:71, .github/workflows/build-canary-image.yml:141, .github/workflows/release.yml:263, .github/workflows/release.yml:326 | yes |  | `[{"where": "ci", "at": ".github/workflows/build-canary-image.yml:71", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-canary-image.yml:141", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release.yml:263", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release.yml:326", "how": "secret"}]` |  |
| RENDER_DEPLOY_HOOK | The address of the Render hook that starts the deploy of the demo. | yes |  | release | .github/workflows/demo-deploy.yml:12 | yes |  | `[{"where": "ci", "at": ".github/workflows/demo-deploy.yml:12", "how": "secret"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/usememos/memos | Web app | form | onSubmit={handleFormSubmit} | Username and password in the form of /auth; on a new instance the first user who registers (/auth/signup) becomes the administrator. | web/src/components/PasswordSignInForm.tsx:87 | server/api/auth_service.go:84 | `{"from": "registration", "env": [], "at": "server/api/user_service.go:236"}` | Access token refresh, Personal access token creation, Memo creation, Memo comment, Memo reaction, Share link creation, Attachment upload, Audio transcription, Live memo refresh, Space invitation, Memo export, Memo import, Webhook registration, In-app notifications, Instance email test, Instance settings update, Identity provider setup, User creation by the administrator |  |
| github.com/usememos/memos | Web app | external provider | handleSignInWithIdentityProvider(identityProvider) | Sign-in with an OAuth2 provider the administrator configured: the button is there only after that configuration, and the account belongs to the provider. | web/src/components/IdentityProviderButtons.tsx:89 | server/api/auth_service_sso.go:210 | `{"from": "external", "env": []}` | SSO sign-in | OAuth2 provider |
| github.com/usememos/memos |  | token | r.Header.Get("Authorization") | Personal token (prefix memos_pat_) in the Authorization header, for the REST API and for /mcp: a signed-in user creates it from the settings. | server/api/api.go:162 | server/auth/authenticator.go:134 | `{"from": "registration", "env": [], "at": "server/api/user_service_access_tokens.go:101"}` | MCP tool call |  |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| proto/gen and web/src/types/proto have no node of their own | generated by buf from the Protobuf definitions and kept in the repository: they are code of the Server and of the Web app, not a part a person names |
| docs, web/docs, .agents and the READMEs of the packages are in no node | documentation |
| server/frontend/dist/index.html is a placeholder | the real web app enters that folder only with pnpm release; the file kept in the repository lets go:embed compile |
| who verifies the Turnstile or hCaptcha token on the server | APIService.Challenge is an interface (internal/ratelimit) that no file of the repository implements or assigns: NewAPIService leaves it nil, so the arrow from the server to the check service cannot be cited |
| which client uses the REST /api/... besides the MCP server | no caller in the repository: the web app uses Connect only; the REST is for clients of others with a personal token |
| the arrows from the MCP server to the services cite the catalog, not a call | every tool re-enters the server's HTTP handler from one point (server/mcp/adapter.go:36); which service it reaches is said by the operation id in the curated catalog (server/mcp/catalog.go): memos, spaces, attachments, saved views and current user |
| the flow 'Email notification' starts from a call, not from an observer of the data | createInboxWithEmailNotification writes the notification and at once calls the dispatcher: the entry kind 'cambio di un dato' is the nearest reading among the allowed kinds |
| where the instance runs in production | the repository gives the Docker image and a sample compose file that uses the published image; no file declares an infrastructure, except the Render hook for the demo |
| store/test, server/api/test, server/test, web/tests and internal/testutil have no node | they are tests and their helpers: they belong to the parts they test |
| markdown/parser/tagdata and web/scripts/generate-tag-unicode-data.mjs | development-time generators of the Unicode tables of the tags (they download from unicode.org): not modelled as a flow |
| the drafts, the preferences and the OAuth state kept in the browser (localStorage, sessionStorage) | they are stores of the browser with no file in the project: they are in graph.json and have no node in the map |
| deletion of users, memos, spaces and attachments, archiving and pinning of memos, saved views, statistics, usage limits | functions present in the API and in the screens that are not drawn as flows: they follow the same path (screen, client, API, entity) as the drawn flows |

### Of the graph

| what | class |
| --- | --- |
| a Connect call site holds no path: memoServiceClient.createMemo(...) is a method of a client built by createClient(MemoService, transport); the path /memos.api.MemoService/CreateMemo exists only in the generated descriptor (web/src/types/proto/api/memo_service_pb.ts) and in the generated Go constants, so the join needs the service descriptor, not a string of the caller | generated_client |
| the base URL of every call is window.location.origin, and the fetch calls use relative paths: the server is the same origin in production (the SPA is embedded) and the Vite proxy in development (web/vite.config.mts), where DEV_PROXY_SERVER can point elsewhere | address_from_environment |
| every Connect procedure is served by a method of ConnectServiceHandler (server/api/connect_services.go) that only delegates to the APIService method of the same name; the REST gateway registers APIService directly, so one RPC has two handlers and two routes | wrapper_handler |
| the REST paths are google.api.http options of the proto files with resource-name templates ({name=memos/*}); the gateway code is generated, no Go line of the project writes them, and /api/... and /file/... are dispatched together to the gateway mux by prefix (server/api/api.go:256) while /file/... is registered first on the outer mux | routes_from_schema |
| the REST gateway routes have no caller in the repository: the web app uses Connect only; the MCP server calls them in-process (server/mcp/adapter.go:36 builds an http.Request and hands it to the server's own handler), so those calls are not network calls and carry no literal path: the path comes from the embedded OpenAPI document | in_process_call |
| /mcp is registered without a method and its tools are built at start from proto/gen/openapi.yaml filtered by server/mcp/catalog.go: the list of tools is data, not code | dynamic_registration |
| web/src/lib/memo-export.ts:38 sends HEAD to a route registered as GET /file/users/{identifier}/export: net/http matches HEAD on a GET pattern, a join by exact method misses it | method_mismatch |
| attachment URLs are built from the resource name (/file/${attachment.name}/...), where the name is attachments/{uid}: the literal of the caller is /file/, the rest is data | path_parameter |
| the database driver is chosen at start from the profile (store/db/db.go:19): the same Store method reaches one of three implementations (sqlite, mysql, postgres), each with its own SQL; writers and readers are listed for the sqlite driver, the other two have the same functions | driver_from_configuration |
| the store of an attachment's content is chosen from the instance storage setting at the time of the upload (local file, S3 object or database blob) and recorded per attachment, so which store a read reaches is known only from the row | store_from_data |
| server/frontend/dist holds a placeholder index.html: the pages the server serves are the output of pnpm release, absent from the repository; the routes of the SPA are client-side (react-router) and reach the server only as the fallback to index.html | generated_file |
| user webhooks, link previews, the OAuth2 provider, the SMTP server, the S3 endpoint and the AI endpoints are addresses stored in the database or typed by a user: no host of theirs is in the code, except the default AI endpoints and the three OAuth2 templates of the web app | address_from_data |
| the server-side verifier of the challenge token is the interface ratelimit.Challenge, which no file of the repository implements or assigns (APIService.Challenge stays nil): the calls to Turnstile or hCaptcha from the server cannot be found | missing_implementation |
| actions lists the controls that start the flows of the system map, not every control of the app: the screens are built from the @usememos/ui components and their labels are i18n keys resolved at run time (web/src/locales), so an exhaustive list needs the rendered app | actions_not_enumerated |
| the buf module has no name in proto/buf.yaml: it is called proto here, by its root; it lies inside the root of the Go module, whose packages proto, proto/gen/api and proto/gen/store are in the same folder | nested_modules |
| tests are listed by folder with their number of files, not one entry per test file (214 Go test files and 202 Vitest files) | tests_by_folder |
| public is true on the 21 procedures of PublicMethods (server/api/acl_config.go:11), on both their transports, and on /healthz: there no authentication is asked; what an anonymous caller may read is then decided inside each handler and by the instance access mode. The /file routes, /mcp, robots.txt and sitemap.xml check access in their own handlers and carry no flag | access_policy |
| through of the stores lists only the handlers read in the code for this reference; the other RPCs reach the same tables through Store methods not followed one by one | partial |

### Of the commands

| unit | interface | what | why | class |
| --- | --- | --- | --- | --- |
| proto |  | the buf module has no tests | it holds only .proto definitions and their configuration; in CI it has a lint (buf lint) and a format check, which are not tests | no_tests |
| proto |  | the buf module is not started | it is a schema from which code is generated | not_started |
| memos | Web app | no test drives the web app in a browser | the 202 tests are Vitest in jsdom with Testing Library (web/vitest.config.mts:18): no Playwright, Cypress or the like among the dependencies of web/package.json | no_ui_tests |
| memos | Web app | no debug command for the web app, declared or proposed | there is no .vscode/launch.json and no script with --inspect; a React app in the browser is debugged with the browser's tools connected to the dev server, which is not a command to attach to | no_debug |
| github.com/usememos/memos |  | the key that signs the tokens in demo mode is written in the code | server/server.go:78 assigns a fixed string as the signing secret when the profile is in demo mode; outside demo mode the key is generated at first start and kept in the instance settings | secret_in_source |
| github.com/usememos/memos | Web app | no ready account for a local run | the repository creates no user: the first one is registered by hand at /auth/signup (and becomes the administrator); the demo content (store/seed) attaches to users declared in a configuration directory the repository does not give | no_test_account |
| github.com/usememos/memos |  | omitted scope on three Go test commands: ./server/..., the other group and go test ./... | each command runs unit tests together with tests that open a real store or boot the server; the closed list of scope (unit, integration, ui) has no value for a mixed command | not_established |
| github.com/usememos/memos |  | how scripts/build.sh is launched | no file declares the command that runs the script (no Makefile or task runner): the builds entry cites the go build line inside the script, without inside because no entry calls it | not_established |
| github.com/usememos/memos |  | the build of the Docker image in CI is not a command | build-canary-image.yml:82 and release.yml:274 use the action docker/build-push-action with file ./scripts/Dockerfile: no line writes docker build, except scripts/release_smoke_test.sh:170 for the test image | not_established |
| github.com/usememos/memos |  | declared commands of the back end that are none of the five kinds | lint and checks: go mod tidy with git diff --exit-code (backend-tests.yml:33), go fix -diff ./... (backend-tests.yml:37), golangci-lint through an action (backend-tests.yml:40); release: scripts/release_version.sh (build-canary-image.yml:52, release.yml:59), sha256sum of the binaries (release.yml:187), docker buildx imagetools for the tags (build-canary-image.yml:153), curl to the Render hook (demo-deploy.yml:12), scripts/install.sh for whoever installs | other_kind |
| memos |  | declared commands of the front end that are none of the five kinds | lint and format: the scripts lint, lint:fix and format (web/package.json:12, 13, 14) and pnpm lint in CI (frontend-tests.yml:30) | other_kind |
| proto |  | declared commands of the buf module that are none of the five kinds | lint and format: buf lint through an action (proto-linter.yml:29) and buf format -d (proto-linter.yml:35) | other_kind |
| github.com/usememos/memos |  | what the server needs when started with mysql or postgres | the driver and the DSN are options of the start (--driver, --dsn): no file of the project declares a database beside the server, except the containers of the tests | not_established |
|  |  | the development start with two processes (server on 8081 and Vite on 3001) as one command | no file starts them together: they are the two starts entries of the modules, with the front end's dependency on the server written in web/vite.config.mts:7 | not_established |
| github.com/usememos/memos |  | the names of the MEMOS_* variables are derived, not written | the server reads them with Viper (prefix memos, dash to underscore: cmd/memos/main.go:104-106): the code writes only the keys (port, dsn, ...); MEMOS_PORT and MEMOS_DSN appear in full in scripts/Dockerfile:53 and scripts/entrypoint.sh:50, the other names follow the same rule | not_established |
| github.com/usememos/memos |  | variables and credentials that are not in environment | the declarative configuration files may name any variable with ${env:NAME} (core/configuration/decode.go:176): the names are in the operator's files, not in the repository; the credentials of SMTP, S3, the AI providers and the OAuth2 providers are not variables but instance settings in the database; the variables of scripts/install.sh serve whoever installs a release, not testing, starting or building the project | not_established |
