# Apache Answer (`apache-answer`)

Written by `python tests/references/case_pages.py` from the references in `examples/apache-answer/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/apache/answer |
| commit | 9e6ca4a01d2462491323dbe04cd14ec34303e503 |
| licence | Apache-2.0 (ui/package.json declares MIT) |
| why | Open-source Q&A community platform combining a Go backend (Gin, XORM, Cobra CLI, Wire DI, robfig/cron, in-process queues, MCP SSE server, compile-time plugin system, SQLite/MySQL/PostgreSQL, OpenAI-compatible AI assistant) with a React/TypeScript/Vite pnpm frontend embedded via go:embed, plus a Kubernetes Helm chart and Makefile-driven code generation (swag, wire, mockgen). |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 74 |
| flows | 23 |
| flow steps | 134 |
| modules | 3 |
| entry points | 101 |
| routes joined to callers | 53 |
| external calls | 14 |
| stores | 40 |
| declared commands | 31 |
| proposed commands | 4 |
| environment variables | 45 |
| of which secret | 5 |
| logins | 5 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Apache Answer | altro |  |  |  | Open-source Q&A community platform combining a Go backend server, embedded React/TypeScript SPA, installation server, Cobra CLI, background queues, scheduled jobs, MCP server, and Kubernetes Helm packaging. | cmd, configs, i18n, internal, pkg, plugin, script, ui, charts, Makefile, Dockerfile, docker-compose.yaml, go.mod | `[{"at": "go.mod:18", "has": "module github.com/apache/answer"}, {"at": "cmd/command.go:95", "has": "Use:   \"answer\""}]` |  |  |  |  |  |  |
| Web UI | applicazione |  | Apache Answer | Browser | React 18, TypeScript, and Vite single-page application for Q&A browsing, posting, moderation, AI chat, installation, and administration, built into ui/build and embedded into the Go binary. | ui/src, ui/index.html, ui/public, ui/package.json, ui/vite.config.mts, ui/scripts | `[{"at": "ui/package.json:2", "has": "\"name\": \"answer-static\""}, {"at": "ui/vite.config.mts:84", "has": "outDir: 'build'"}]` |  |  |  |  |  |  |
| Backend server | servizio o API |  | Apache Answer |  | Gin-based HTTP server wired via Google Wire that exposes REST v1 and admin APIs, MCP SSE endpoints, SSR SEO HTML templates, embedded SPA assets, uploaded media, background queues, and cron jobs. | cmd/answer/main.go, cmd/main.go, cmd/wire.go, cmd/wire_gen.go, configs, i18n, internal/base, internal/controller, internal/controller_admin, internal/router, internal/schema, internal/service, pkg, plugin, ui/static.go, ui/template | `[{"at": "cmd/main.go:97", "has": "func newApplication("}, {"at": "internal/base/server/http.go:37", "has": "func NewHTTPServer("}]` |  |  |  |  |  |  |
| Installation server | servizio o API |  | Apache Answer |  | Dedicated Gin HTTP server started by `answer init` (plus headless AUTO_INSTALL mode) to validate DB settings, write config.yaml, run initial schema migrations, and create the first administrator. | internal/install | `[{"at": "internal/install/install_server.go:50", "has": "func NewInstallHTTPServer()"}, {"at": "internal/install/install_main.go:41", "has": "func Run(configPath string)"}]` |  |  |  |  |  |  |
| CLI tools | funzionalità |  | Apache Answer |  | Cobra CLI subcommands (init, run, upgrade, check, dump, build, plugin, config, i18n, passwd) and helper shell scripts for plugin builds, container startup, and API doc generation. | cmd/command.go, internal/cli, script | `[{"at": "cmd/command.go:88", "has": "initCmd, checkCmd, runCmd, dumpCmd, upgradeCmd, buildCmd, pluginCmd, configCmd, i18nCmd, resetPasswordCmd"}, {"at": "script/entrypoint.sh:21", "has": "/usr/bin/answer run -C /data/"}]` |  |  |  |  |  |  |
| Relational database | database |  | Apache Answer | SQLite, MySQL, Postgres | Primary relational data store accessed via XORM supporting SQLite (default), MySQL, and PostgreSQL across 35 tables managed by versioned migrations. | internal/base/data/data.go, internal/base/data/config.go, internal/entity, internal/migrations, internal/repo | `[{"at": "internal/base/data/data.go:56", "has": "func NewDB(debug bool, dataConf *Database)"}, {"at": "configs/config.yaml:23", "has": "driver: \"sqlite3\""}]` |  |  |  |  |  |  |
| Cache store | database |  | Apache Answer | Cache file | In-memory cache periodically persisted to disk (or delegated to a cache plugin) storing user access tokens, verification codes, captchas, rate limits, and notification red-dot counters. | internal/base/data/data.go, internal/repo/auth/auth.go, internal/repo/captcha/captcha.go, internal/repo/export/email_repo.go, internal/repo/limit/limit.go | `[{"at": "internal/base/data/data.go:98", "has": "func NewCache(c *CacheConf)"}, {"at": "configs/config.yaml:26", "has": "file_path: \"/data/cache/cache.db\""}]` |  |  |  |  |  |  |
| Helm chart and container packaging | funzionalità |  | Apache Answer |  | Build, containerization, Kubernetes Helm chart, GoReleaser archive configuration, and GitHub Actions workflows for linting, binary releases, and multi-arch Docker images. | charts, Dockerfile, docker-compose.yaml, Makefile, .goreleaser.yaml, .github/workflows, .gitlab-ci.yml | `[{"at": "Dockerfile:18", "has": "FROM golang:1.25-alpine AS golang-builder"}, {"at": "charts/Chart.yaml:19", "has": "name: answer"}]` |  |  |  |  |  |  |
| Sign-in and registration screens | schermata |  | Web UI | Browser | Authentication screens for email/password sign-in, account registration, email activation, password recovery, OAuth binding, and User Center callbacks. | ui/src/pages/Users/Login, ui/src/pages/Users/Register, ui/src/pages/Users/AccountForgot, ui/src/pages/Users/PasswordReset, ui/src/pages/Users/ActiveEmail, ui/src/pages/Users/ActivationResult, ui/src/pages/Users/AuthCallback, ui/src/pages/Users/OauthBindEmail, ui/src/pages/UserCenter | `[{"at": "ui/src/router/routes.ts:252", "has": "path: 'users/login'"}, {"at": "ui/src/router/routes.ts:264", "has": "path: 'users/register'"}]` |  |  |  |  |  |  |
| Questions feed and detail screens | schermata |  | Web UI | Browser | Core Q&A screens for listing questions, asking or editing questions, reading question threads, writing/editing/accepting answers, commenting, voting, uploading media, and viewing timelines. | ui/src/pages/Questions, ui/src/pages/Timeline, ui/src/components/Actions, ui/src/components/Comment, ui/src/components/Editor | `[{"at": "ui/src/router/routes.ts:72", "has": "path: 'questions'"}, {"at": "ui/src/router/routes.ts:76", "has": "path: 'questions/ask'"}]` |  |  |  |  |  |  |
| Search screen | schermata |  | Web UI | Browser | Full-text and filtered search interface for questions and answers with optional AI summary card. | ui/src/pages/Search | `[{"at": "ui/src/router/routes.ts:131", "has": "path: '/search'"}, {"at": "ui/src/pages/Search/index.tsx:75", "has": "getSearchResult(params)"}]` |  |  |  |  |  |  |
| Tags and badges screens | schermata |  | Web UI | Browser | Screens for browsing, creating, editing, merging, and following tags, and viewing community badges and recipients. | ui/src/pages/Tags, ui/src/pages/Badges | `[{"at": "ui/src/router/routes.ts:136", "has": "path: 'tags'"}, {"at": "ui/src/router/routes.ts:242", "has": "path: '/badges'"}]` |  |  |  |  |  |  |
| User profile, settings, and notifications screens | schermata |  | Web UI | Browser | User directory, personal activity/reputation profiles, account/profile/interface/notification settings, and inbox/achievement notifications. | ui/src/pages/Users/Personal, ui/src/pages/Users/Settings, ui/src/pages/Users/Notifications, ui/src/pages/Users/ChangeEmail, ui/src/pages/Users/ConfirmNewEmail, ui/src/pages/Users/Unsubscribe, ui/src/pages/Users/index.tsx, ui/src/pages/Users/Logout, ui/src/pages/Users/Suspended | `[{"at": "ui/src/router/routes.ts:171", "has": "path: 'users/:username'"}, {"at": "ui/src/router/routes.ts:212", "has": "path: 'users/notifications/:type/:subType?'"}]` |  |  |  |  |  |  |
| Moderation review screen | schermata |  | Web UI | Browser | Moderator queue screen for approving or rejecting queued posts, flagged content reports, and suggested edits. | ui/src/pages/Review | `[{"at": "ui/src/router/routes.ts:238", "has": "path: 'review'"}, {"at": "ui/src/pages/Review/components/QueuedContent/index.tsx:106", "has": "putPendingReviewAction({"}]` |  |  |  |  |  |  |
| AI assistant chat screen | schermata |  | Web UI | Browser | Streaming conversational AI assistant interface for signed-in users with conversation history and helpfulness voting. | ui/src/pages/AiAssistant, ui/src/components/BubbleAi | `[{"at": "ui/src/router/routes.ts:491", "has": "path: '/ai-assistant'"}, {"at": "ui/src/pages/AiAssistant/index.tsx:154", "has": "await requestAi('/answer/api/v1/chat/completions', {"}]` |  |  |  |  |  |  |
| Administration console | schermata |  | Web UI | Browser | Administrator panel covering dashboard statistics, Q&A and user moderation, general/SMTP/SEO/login/security/branding/theme settings, plugins, badges, API keys, MCP, and AI configuration. | ui/src/pages/Admin | `[{"at": "ui/src/router/routes.ts:342", "has": "path: 'admin'"}, {"at": "ui/src/pages/Admin/Smtp/index.tsx:174", "has": "updateSmtpSetting(reqParams)"}]` |  |  |  |  |  |  |
| Installation wizard | schermata |  | Web UI | Browser | Multi-step browser setup wizard for language selection, database connection verification, config.yaml initialization, and site/admin creation. | ui/src/pages/Install | `[{"at": "ui/src/router/routes.ts:545", "has": "path: '/install'"}, {"at": "ui/src/pages/Install/index.tsx:279", "has": "installBaseInfo(params)"}]` |  |  |  |  |  |  |
| Frontend API client | funzionalità |  | Web UI |  | Axios/SWR/Fetch API service layer, Zustand client stores, route guards, i18n loader, and built-in UI plugin hooks connecting screens to backend endpoints. | ui/src/services, ui/src/utils, ui/src/stores, ui/src/router, ui/src/hooks, ui/src/common, ui/src/plugins | `[{"at": "ui/src/utils/request.ts:39", "has": "baseURL: import.meta.env.DEV ? '' : import.meta.env.REACT_APP_API_URL"}, {"at": "ui/src/services/common.ts:126", "has": "'/answer/api/v1/user/login/email'"}]` |  |  |  |  |  |  |
| Authentication and authorization middleware | autenticazione |  | Backend server |  | Gin authentication and RBAC middleware verifying cached bearer session tokens, API keys, MCP feature enablement, private-mode access, and admin/moderator roles. | internal/base/middleware/auth.go, internal/base/middleware/api_key_auth.go, internal/base/middleware/mcp_auth.go, internal/base/middleware/user_center_plugin_auth.go, internal/base/middleware/visit_img_auth.go, internal/service/auth, internal/service/apikey, internal/service/role, internal/service/permission | `[{"at": "internal/base/middleware/auth.go:60", "has": "func (am *AuthUserMiddleware) Auth() gin.HandlerFunc"}, {"at": "internal/base/middleware/api_key_auth.go:30", "has": "func (am *AuthUserMiddleware) AuthAPIKey() gin.HandlerFunc"}]` |  |  |  |  |  |  |
| User and account API | servizio o API |  | Backend server |  | Endpoints for email login, registration, email verification, password reset, profile updates, notification preferences, OAuth connector dispatch, and User Center callbacks. | internal/controller/user_controller.go, internal/controller/connector_controller.go, internal/controller/plugin_user_center_controller.go, internal/controller/user_plugin_controller.go, internal/service/content/user_service.go, internal/service/user_common, internal/service/user_external_login, internal/service/action, internal/service/user_notification_config | `[{"at": "internal/router/answer_api_router.go:156", "has": "routerGroup.POST(\"/user/login/email\", a.userController.UserEmailLogin)"}, {"at": "internal/router/plugin_api_router.go:57", "has": "r.GET(controller.ConnectorLoginRouterPrefix+\":name\", connectorController.ConnectorLoginDispatcher)"}]` | POST /answer/api/v1/user/login/email, POST /answer/api/v1/user/register/email, POST /answer/api/v1/user/email/verification, POST /answer/api/v1/user/password/reset, POST /answer/api/v1/user/password/replacement, GET /answer/api/v1/user/logout, GET /answer/api/v1/connector/login/:name, GET /answer/api/v1/connector/redirect/:name |  |  |  |  |  |
| Questions, answers, and comments API | servizio o API |  | Backend server |  | Core Q&A REST endpoints and domain services handling question/answer/comment lifecycle, voting, reputation, bookmarks, reactions, follows, and timelines. | internal/controller/question_controller.go, internal/controller/answer_controller.go, internal/controller/comment_controller.go, internal/controller/vote_controller.go, internal/controller/collection_controller.go, internal/controller/follow_controller.go, internal/controller/meta_controller.go, internal/controller/activity_controller.go, internal/controller/rank_controller.go, internal/service/content/question_service.go, internal/service/content/answer_service.go, internal/service/content/vote_service.go, internal/service/question_common, internal/service/answer_common, internal/service/comment, internal/service/comment_common, internal/service/collection, internal/service/collection_common, internal/service/follow, internal/service/meta, internal/service/meta_common, internal/service/activity, internal/service/activity_common, internal/service/activity_type, internal/service/rank, internal/service/object_info, internal/service/unique | `[{"at": "internal/router/answer_api_router.go:269", "has": "r.POST(\"/question\", a.questionController.AddQuestion)"}, {"at": "internal/router/answer_api_router.go:281", "has": "r.POST(\"/answer\", a.answerController.AddAnswer)"}]` | GET /answer/api/v1/question/page, POST /answer/api/v1/question, POST /answer/api/v1/answer, POST /answer/api/v1/answer/acceptance, POST /answer/api/v1/comment, POST /answer/api/v1/vote/up, POST /answer/api/v1/vote/down, POST /answer/api/v1/collection/switch |  |  |  |  |  |
| Tags, search, and badges API | servizio o API |  | Backend server |  | Endpoints and services for tag taxonomy, synonyms, merging, full-text and plugin/vector search, and badge catalogs/awards. | internal/controller/tag_controller.go, internal/controller/search_controller.go, internal/controller/badge_controller.go, internal/service/tag, internal/service/tag_common, internal/service/content/search_service.go, internal/service/search_common, internal/service/search_parser, internal/service/badge, internal/service/embedding | `[{"at": "internal/router/answer_api_router.go:202", "has": "r.GET(\"/search\", a.searchController.Search)"}, {"at": "internal/router/answer_api_router.go:216", "has": "r.GET(\"/badges\", a.badgeController.GetBadgeList)"}]` | GET /answer/api/v1/search, GET /answer/api/v1/tags/page, POST /answer/api/v1/tag, POST /answer/api/v1/tag/merge, GET /answer/api/v1/badges, GET /answer/api/v1/badge/awards/page |  |  |  |  |  |
| Moderation, review, and revision API | servizio o API |  | Backend server |  | Moderation endpoints managing queued posts, user flags/reports, edit revision history, and suggested-edit audits. | internal/controller/review_controller.go, internal/controller/report_controller.go, internal/controller/revision_controller.go, internal/controller/reason_controller.go, internal/service/review, internal/service/report, internal/service/report_common, internal/service/report_handle, internal/service/revision, internal/service/revision_common, internal/service/content/revision_service.go, internal/service/reason, internal/service/reason_common | `[{"at": "internal/router/answer_api_router.go:241", "has": "r.PUT(\"/report/review\", a.reportController.ReviewReport)"}, {"at": "internal/router/answer_api_router.go:245", "has": "r.PUT(\"/review/pending/post\", a.reviewController.UpdateReview)"}]` | POST /answer/api/v1/report, PUT /answer/api/v1/report/review, GET /answer/api/v1/review/pending/post/page, PUT /answer/api/v1/review/pending/post, PUT /answer/api/v1/revisions/audit |  |  |  |  |  |
| Notifications and email service | servizio o API |  | Backend server |  | In-app inbox/achievement notification API and SMTP email rendering and delivery service via gomail. | internal/controller/notification_controller.go, internal/service/notification, internal/service/notification_common, internal/service/export/email_service.go | `[{"at": "internal/router/answer_api_router.go:307", "has": "r.GET(\"/notification/page\", a.notificationController.GetList)"}, {"at": "internal/service/export/email_service.go:123", "has": "func (es *EmailService) Send("}]` | GET /answer/api/v1/notification/status, GET /answer/api/v1/notification/page, PUT /answer/api/v1/notification/read/state, PUT /answer/api/v1/notification/read/state/all |  |  |  |  |  |
| File upload and static media service | servizio o API |  | Backend server |  | Handles image/avatar/attachment uploads (stripping EXIF and storing locally or via storage plugin), thumbnail serving, and attachment downloads. | internal/controller/upload_controller.go, internal/router/static_router.go, internal/base/middleware/avatar.go, internal/service/uploader, internal/service/file_record | `[{"at": "internal/router/answer_api_router.go:312", "has": "r.POST(\"/file\", a.uploadController.UploadFile)"}, {"at": "internal/router/static_router.go:46", "has": "func (a *StaticRouter) RegisterStaticRouter(r *gin.RouterGroup)"}]` | POST /answer/api/v1/file, POST /answer/api/v1/post/render, GET /uploads/files/post/*filepath |  |  |  |  |  |
| AI assistant API | servizio o API |  | Backend server |  | SSE chat completions endpoint integrating OpenAI-compatible LLM providers with internal MCP knowledge tools and persistent conversation history. | internal/controller/ai_controller.go, internal/controller/ai_conversation_controller.go, internal/service/ai_conversation | `[{"at": "internal/router/answer_api_router.go:328", "has": "r.POST(\"/chat/completions\", a.aiController.ChatCompletions)"}, {"at": "internal/controller/ai_controller.go:503", "has": "stream, err := client.CreateChatCompletionStream("}]` | POST /answer/api/v1/chat/completions, GET /answer/api/v1/ai/conversation/page, GET /answer/api/v1/ai/conversation, POST /answer/api/v1/ai/conversation/vote |  |  |  |  |  |
| MCP server endpoints | servizio o API |  | Backend server |  | Model Context Protocol SSE server exposing community questions, answers, comments, tags, and user tools to API-key authenticated external agents. | internal/router/mcp_router.go, internal/controller/mcp_controller.go, internal/schema/mcp_tools | `[{"at": "internal/router/mcp_router.go:29", "has": "server.NewMCPServer(\"Answer Enterprise MCP Server\", \"1.0.0\")"}, {"at": "internal/router/mcp_router.go:42", "has": "r.GET(\"/mcp/sse\", gin.WrapH(sseServer.SSEHandler()))"}]` | GET /answer/api/v1/mcp/sse, POST /answer/api/v1/mcp/message |  |  |  |  |  |
| Administration API | servizio o API |  | Backend server |  | Administrator REST API for dashboard metrics, site/SMTP/SEO/AI/MCP/plugin settings, user role/status management, API keys, and remote version checks. | internal/controller_admin, internal/controller/dashboard_controller.go, internal/controller/siteinfo_controller.go, internal/controller/lang_controller.go, internal/service/dashboard, internal/service/siteinfo, internal/service/siteinfo_common, internal/service/user_admin, internal/service/plugin_common, internal/service/config, internal/service/feature_toggle | `[{"at": "internal/router/answer_api_router.go:404", "has": "r.GET(\"/dashboard\", a.dashboardController.DashboardInfo)"}, {"at": "internal/router/answer_api_router.go:427", "has": "r.PUT(\"/ai-config\", a.adminSiteInfoController.UpdateAIConfig)"}]` | GET /answer/admin/api/dashboard, PUT /answer/admin/api/setting/smtp, PUT /answer/admin/api/ai-config, POST /answer/admin/api/ai-models, POST /answer/admin/api/api-key, PUT /answer/admin/api/mcp-config, PUT /answer/admin/api/user/status, PUT /answer/admin/api/plugin/status |  |  |  |  |  |
| SSR SEO template and SPA router | servizio o API |  | Backend server |  | Serves embedded React SPA index/static bundles, server-rendered HTML templates for crawlers and social cards, XML sitemaps, OpenSearch, robots.txt, and Swagger UI. | internal/router/template_router.go, internal/router/ui.go, internal/router/swagger_router.go, internal/controller/template_controller.go, internal/controller/template_render, ui/static.go, ui/template | `[{"at": "internal/router/template_router.go:55", "has": "seoNoAuth.GET(\"/sitemap.xml\", a.templateController.Sitemap)"}, {"at": "internal/router/ui.go:97", "has": "r.StaticFS(baseURLPath+\"/static\", http.FS(&_resource{"}]` | GET /, GET /questions, GET /questions/:id, GET /tags, GET /users/:username, GET /sitemap.xml, GET /opensearch.xml, GET /robots.txt, GET /swagger/*any |  |  |  |  |  |
| Plugin extension runtime | funzionalità |  | Backend server |  | Compile-time Go plugin registry and extension hooks for connectors, user centers, object storage, search, vector search, cache, captcha, notifications, CDN, reviewers, and importers. | plugin, internal/router/plugin_api_router.go, internal/controller/plugin_captcha_controller.go, internal/controller/plugin_sidebar_controller.go, internal/controller/embed_controller.go, internal/controller/render_controller.go, internal/service/importer | `[{"at": "plugin/plugin.go:26", "has": "\"github.com/segmentfault/pacman/cache\""}, {"at": "internal/router/plugin_api_router.go:54", "has": "func (pr *PluginAPIRouter) RegisterUnAuthConnectorRouter(r *gin.RouterGroup)"}]` |  |  |  |  |  |  |
| Notification queue | coda |  | Backend server |  | In-process buffered Go channel queue (capacity 128) dispatching in-app inbox and achievement notification writes. | internal/service/noticequeue/notice_queue.go, internal/base/queue/queue.go | `[{"at": "internal/service/noticequeue/notice_queue.go:30", "has": "return queue.New[*schema.NotificationMsg](\"notification\", 128)"}]` |  |  |  |  |  |  |
| External notification queue and email worker | coda |  | Backend server |  | In-process queue and rate-limited worker dispatching outgoing email and external-plugin notifications for new questions, answers, comments, and invitations. | internal/service/noticequeue/notice_queue.go, internal/service/notification/external_notification.go, internal/service/notification/new_question_email_worker.go, internal/service/notification/new_question_notification_interval.go | `[{"at": "internal/service/noticequeue/notice_queue.go:36", "has": "return queue.New[*schema.ExternalNotificationMsg](\"external_notification\", 128)"}, {"at": "internal/service/notification/new_question_email_worker.go:70", "has": "func newQuestionEmailWorkerWithDefaults("}]` |  |  |  |  |  |  |
| Activity queue | coda |  | Backend server |  | In-process buffered queue (capacity 128) recording question, answer, and revision timeline activity rows. | internal/service/activityqueue/activity_queue.go | `[{"at": "internal/service/activityqueue/activity_queue.go:30", "has": "return queue.New[*schema.ActivityMsg](\"activity\", 128)"}]` |  |  |  |  |  |  |
| Event queue | coda |  | Backend server |  | In-process buffered queue (capacity 128) evaluating community events against badge rules and issuing badge awards. | internal/service/eventqueue/event_queue.go, internal/service/badge/badge_event_handler.go | `[{"at": "internal/service/eventqueue/event_queue.go:30", "has": "return queue.New[*schema.EventMsg](\"event\", 128)"}, {"at": "internal/service/badge/badge_event_handler.go:60", "has": "eventQueueService.RegisterHandler(n.Handler)"}]` |  |  |  |  |  |  |
| Vector sync queue | coda |  | Backend server |  | In-process buffered queue (capacity 128) synchronizing created, updated, or deleted questions and answers into an active vector search plugin. | internal/service/vector_sync/vector_sync.go, internal/repo/vector_search_sync/syncer.go | `[{"at": "internal/service/vector_sync/vector_sync.go:52", "has": "q := queue.New[*Task](\"vector_sync\", 128)"}]` |  |  |  |  |  |  |
| Sitemap generation job | lavoro a orario |  | Backend server |  | Hourly scheduled job (also run at startup) regenerating cached sitemap question lists. | internal/base/cron/cron.go, internal/service/question_common/question.go | `[{"at": "internal/base/cron/cron.go:67", "has": "c.AddFunc(\"0 */1 * * *\", func() {"}, {"at": "internal/base/cron/cron.go:70", "has": "s.questionService.SitemapCron(ctx)"}]` |  |  |  |  |  |  |
| Hottest questions refresh job | lavoro a orario |  | Backend server |  | Hourly scheduled job recomputing hot scores for questions in the relational database. | internal/base/cron/cron.go, internal/service/content/question_hottest_service.go | `[{"at": "internal/base/cron/cron.go:76", "has": "c.AddFunc(\"0 */1 * * *\", func() {"}, {"at": "internal/base/cron/cron.go:79", "has": "s.questionService.RefreshHottestCron(ctx)"}]` |  |  |  |  |  |  |
| Expired user unsuspension job | lavoro a orario |  | Backend server |  | Scheduled job running every 10 minutes to automatically reinstate users whose temporary suspension expired. | internal/base/cron/cron.go, internal/service/user_admin/user_backyard.go | `[{"at": "internal/base/cron/cron.go:86", "has": "c.AddFunc(\"*/10 * * * *\", func() {"}, {"at": "internal/base/cron/cron.go:89", "has": "s.userAdminService.CheckAndUnsuspendExpiredUsers(ctx)"}]` |  |  |  |  |  |  |
| Orphan upload cleanup and purge jobs | lavoro a orario |  | Backend server |  | Periodic scheduled jobs (every 48h and 30d by default) moving unreferenced uploads to a deleted folder and purging expired deleted files. | internal/base/cron/cron.go, internal/service/file_record/file_record_service.go | `[{"at": "internal/base/cron/cron.go:104", "has": "s.fileRecordService.CleanOrphanUploadFiles(context.Background())"}, {"at": "internal/base/cron/cron.go:112", "has": "s.fileRecordService.PurgeDeletedFiles(context.Background())"}]` |  |  |  |  |  |  |
| Uploads directory | filesystem |  | Backend server |  | Local filesystem storage under /data/uploads (avatars, post images, branding, attachments, deleted files) when no external storage plugin is active. | internal/service/uploader/upload.go, internal/router/static_router.go, configs/config.yaml | `[{"at": "configs/config.yaml:35", "has": "upload_path: \"/data/uploads\""}, {"at": "internal/service/file_record/file_record_service.go:168", "has": "err := os.RemoveAll(deletedPath)"}]` |  |  |  |  |  |  |
| Cache file | filesystem |  | Backend server |  | Disk snapshot file (/data/cache/cache.db) loaded at startup and persisted every minute and on shutdown for the built-in memory cache. | internal/base/data/data.go, configs/config.yaml | `[{"at": "configs/config.yaml:26", "has": "file_path: \"/data/cache/cache.db\""}, {"at": "internal/base/data/data.go:125", "has": "memory.Save(memCache, c.FilePath)"}]` |  |  |  |  |  |  |
| Configuration and i18n files | filesystem |  | Backend server |  | Runtime YAML configuration (/data/conf/config.yaml) and translation bundle directory (/data/i18n) read at startup and written during installation. | internal/base/conf/conf.go, configs/config.yaml, i18n | `[{"at": "internal/base/conf/conf.go:99", "has": "func ReadConfig(configFilePath string)"}, {"at": "internal/base/conf/conf.go:117", "has": "func RewriteConfig(configFilePath string, allConfig *AllConfig)"}]` |  |  |  |  |  |  |
| User | entità |  | Relational database | Relational database | User accounts, bcrypt password hashes, suspension/status flags, reputation rank, external login bindings, and RBAC roles/permissions. | internal/entity/user_entity.go, internal/entity/user_external_login_entity.go, internal/entity/user_role_rel_entity.go, internal/entity/role_entity.go, internal/entity/power_entity.go, internal/entity/role_power_rel_entity.go, store:db/user, store:db/user_external_login, store:db/user_role_rel, store:db/role, store:db/power, store:db/role_power_rel | `[{"at": "internal/entity/user_entity.go:76", "has": "func (User) TableName() string"}, {"at": "internal/entity/user_external_login_entity.go:36", "has": "func (UserExternalLogin) TableName() string"}]` |  |  |  |  |  |  |
| Question | entità |  | Relational database | Relational database | Community questions, Markdown/HTML content, vote/view/answer counters, hot score, pin/show/status flags, and cross-question links. | internal/entity/question_entity.go, internal/entity/question_link_entity.go, store:db/question, store:db/question_link | `[{"at": "internal/entity/question_entity.go:80", "has": "func (Question) TableName() string"}, {"at": "internal/entity/question_link_entity.go:42", "has": "func (QuestionLink) TableName() string"}]` |  |  |  |  |  |  |
| Answer | entità |  | Relational database | Relational database | Answers linked to questions including Markdown/HTML bodies, vote counts, acceptance state, and moderation status. | internal/entity/answer_entity.go, store:db/answer | `[{"at": "internal/entity/answer_entity.go:77", "has": "func (Answer) TableName() string"}]` |  |  |  |  |  |  |
| Comment | entità |  | Relational database | Relational database | Threaded comments attached to questions or answers with vote counts and status. | internal/entity/comment_entity.go, store:db/comment | `[{"at": "internal/entity/comment_entity.go:53", "has": "func (c *Comment) TableName() string"}]` |  |  |  |  |  |  |
| Tag | entità |  | Relational database | Relational database | Topic tags, synonym mappings, reserved/recommended flags, question counts, and question-tag relations. | internal/entity/tag_entity.go, internal/entity/tag_rel_entity.go, store:db/tag, store:db/tag_rel | `[{"at": "internal/entity/tag_entity.go:55", "has": "func (Tag) TableName() string"}, {"at": "internal/entity/tag_rel_entity.go:41", "has": "func (TagRel) TableName() string"}]` |  |  |  |  |  |  |
| Activity and collection | entità |  | Relational database | Relational database | Votes, follows, reputation ledger entries, user bookmarks/collections, and post reaction metadata. | internal/entity/activity_entity.go, internal/entity/collection_entity.go, internal/entity/collection_group_entity.go, internal/entity/meta_entity.go, store:db/activity, store:db/collection, store:db/collection_group, store:db/meta | `[{"at": "internal/entity/activity_entity.go:61", "has": "func (Activity) TableName() string"}, {"at": "internal/entity/collection_entity.go:41", "has": "func (Collection) TableName() string"}]` |  |  |  |  |  |  |
| Moderation review and report | entità |  | Relational database | Relational database | Pending moderation reviews, user abuse/close reports, and versioned edit revisions for questions, answers, and tags. | internal/entity/review_entity.go, internal/entity/report_entity.go, internal/entity/revision_entity.go, store:db/review, store:db/report, store:db/revision | `[{"at": "internal/entity/review_entity.go:45", "has": "func (Review) TableName() string"}, {"at": "internal/entity/report_entity.go:56", "has": "func (Report) TableName() string"}]` |  |  |  |  |  |  |
| Notification | entità |  | Relational database | Relational database | Inbox and achievement notification records and per-user email/external notification channel preferences. | internal/entity/notification_entity.go, internal/entity/user_notification_config_entity.go, store:db/notification, store:db/user_notification_config | `[{"at": "internal/entity/notification_entity.go:39", "has": "func (Notification) TableName() string"}, {"at": "internal/entity/user_notification_config_entity.go:36", "has": "func (UserNotificationConfig) TableName() string"}]` |  |  |  |  |  |  |
| Badge | entità |  | Relational database | Relational database | Community badge definitions, badge groups, and awarded badge instances per user. | internal/entity/badge_entity.go, internal/entity/badge_award_entity.go, internal/entity/badge_group_entity.go, store:db/badge, store:db/badge_award, store:db/badge_group | `[{"at": "internal/entity/badge_entity.go:62", "has": "func (b *Badge) TableName() string"}, {"at": "internal/entity/badge_award_entity.go:44", "has": "func (BadgeAward) TableName() string"}]` |  |  |  |  |  |  |
| AI conversation | entità |  | Relational database | Relational database | AI assistant conversation threads, question/answer turns, and helpfulness feedback votes. | internal/entity/ai_conversation.go, internal/entity/ai_conversation_record.go, store:db/ai_conversation, store:db/ai_conversation_record | `[{"at": "internal/entity/ai_conversation.go:35", "has": "func (AIConversation) TableName() string"}, {"at": "internal/entity/ai_conversation_record.go:39", "has": "func (AIConversationRecord) TableName() string"}]` |  |  |  |  |  |  |
| Site configuration and API key | entità |  | Relational database | Relational database | Database-backed site settings (general, SMTP, AI, MCP, SEO, login, branding), API keys, plugin configurations/KV storage, schema version, and ID allocator. | internal/entity/site_info.go, internal/entity/config_entity.go, internal/entity/api_key_entity.go, internal/entity/plugin_config_entity.go, internal/entity/plugin_user_config_entity.go, internal/entity/plugin_kv_storage_entity.go, internal/entity/version_entity.go, internal/entity/uniqid_entity.go, store:db/site_info, store:db/config, store:db/api_key, store:db/plugin_config, store:db/plugin_user_config, store:db/plugin_kv_storage, store:db/version, store:db/uniqid | `[{"at": "internal/entity/site_info.go:35", "has": "func (*SiteInfo) TableName() string"}, {"at": "internal/entity/api_key_entity.go:40", "has": "func (c *APIKey) TableName() string"}]` |  |  |  |  |  |  |
| File record | entità |  | Relational database | Relational database | Metadata tracking uploaded files, owning users/objects, URLs, and deletion status for orphan cleanup. | internal/entity/file_record_entity.go, store:db/file_record | `[{"at": "internal/entity/file_record_entity.go:43", "has": "func (FileRecord) TableName() string"}]` |  |  |  |  |  |  |
| User session and verification cache | entità |  | Cache store | Cache store | Cached bearer access/visit tokens, email verification and password reset codes, OAuth state tokens, captchas, and notification red-dot counters. | internal/entity/auth_user_entity.go, internal/entity/captcha_entity.go, internal/repo/auth/auth.go, internal/repo/export/email_repo.go, store:cache/user_token, store:cache/email_code | `[{"at": "internal/repo/auth/auth.go:50", "has": "ar.data.Cache.GetString(ctx, constant.UserTokenCacheKey+accessToken)"}, {"at": "internal/repo/auth/auth.go:70", "has": "ar.data.Cache.SetString(ctx, constant.UserTokenCacheKey+accessToken"}]` |  |  |  |  |  |  |
| Community member | attore | external |  |  | Signed-in community user who asks and answers questions, comments, votes, uploads media, manages profile settings, and chats with the AI assistant. |  | `[{"at": "ui/src/pages/Questions/Ask/index.tsx:358", "has": "saveQuestion(params)"}]` |  | ui/src/pages/Questions/Ask/index.tsx:358, ui/src/pages/Users/Login/index.tsx:131 |  |  |  |  |
| Visitor | attore | external |  |  | Unauthenticated person or search crawler browsing public Q&A pages, registering a new account, or resetting a forgotten password. |  | `[{"at": "ui/src/pages/Users/Register/components/SignUpForm/index.tsx:141", "has": "register(reqParams)"}]` |  | ui/src/pages/Users/Register/components/SignUpForm/index.tsx:141, internal/router/template_router.go:67 |  |  |  |  |
| Moderator | attore | external |  |  | Trusted community moderator reviewing queued posts, flagged reports, and suggested edits. |  | `[{"at": "ui/src/pages/Review/components/QueuedContent/index.tsx:106", "has": "putPendingReviewAction({"}]` |  | ui/src/pages/Review/components/QueuedContent/index.tsx:106, ui/src/pages/Review/components/FlagContent/index.tsx:100 |  |  |  |  |
| Administrator | attore | external |  |  | Site administrator who installs Apache Answer, configures SMTP, AI, MCP, plugins, API keys, and branding, and manages users and roles. |  | `[{"at": "ui/src/pages/Admin/Smtp/index.tsx:174", "has": "updateSmtpSetting(reqParams)"}]` |  | ui/src/pages/Admin/Smtp/index.tsx:174, ui/src/pages/Install/index.tsx:279 |  |  |  |  |
| Developer | attore | external |  |  | Contributor or release engineer pushing code and version tags to build, lint, package, and release binaries and container images. |  | `[{"at": "Makefile:22", "has": "build: generate"}]` |  | Makefile:22, .github/workflows/build-binary-for-release.yml:22 |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser running the React SPA and rendering server-side SEO templates. |  | `[{"at": "ui/package.json:42", "has": "\"react\": \"^18.2.0\""}]` |  | ui/index.html:1, ui/package.json:42 |  |  |  |  |
| SQLite | database | external |  |  | Pure-Go embedded SQLite database engine used by default at /data/sqlite3/answer.db. |  | `[{"at": "internal/base/data/data.go:33", "has": "\"modernc.org/sqlite\""}]` |  | configs/config.yaml:23, internal/base/data/data.go:33 | sqlite | provider | default embedded relational database | in-process SQL driver via modernc.org/sqlite and XORM |
| MySQL | database | external |  |  | Optional external MySQL/MariaDB server supported as the primary relational store. |  | `[{"at": "internal/base/data/data.go:28", "has": "\"github.com/go-sql-driver/mysql\""}]` |  | internal/base/data/data.go:28, internal/base/data/data.go:58 | mysql | provider | optional relational database server | TCP SQL protocol via go-sql-driver/mysql and XORM |
| Postgres | database | external |  |  | Optional external PostgreSQL server supported as the primary relational store. |  | `[{"at": "internal/base/data/data.go:29", "has": "\"github.com/lib/pq\""}]` |  | internal/base/data/data.go:29, internal/repo/repo_test/repo_main_test.go:65 | postgresql | provider | optional relational database server | TCP SQL protocol via lib/pq and XORM |
| SMTP mail server | servizio o API | external |  |  | Admin-configured external SMTP server delivering verification, password reset, and Q&A notification emails. |  | `[{"at": "internal/service/export/email_service.go:142", "has": "gomail.NewDialer("}]` |  | internal/service/export/email_service.go:142, internal/service/export/email_service.go:152 |  | provider | outgoing transactional and notification email | SMTP/STARTTLS/SSL protocol via gomail |
| OpenAI API | servizio o API | external |  |  | OpenAI (and OpenAI-compatible custom host) API powering the AI assistant streaming chat, model discovery, and optional vector embeddings. |  | `[{"at": "internal/controller/ai_controller.go:286", "has": "openai.NewClientWithConfig(config)"}]` |  | internal/controller/ai_controller.go:286, internal/migrations/init_data.go:356, plugin/vector_search.go:166 | openai | provider | LLM chat completions and embeddings provider | HTTPS streaming chat completions and model listing REST API via go-openai and resty |
| Gemini AI | servizio o API | external |  |  | Google Gemini API seeded as a built-in AI provider option (generativelanguage.googleapis.com). |  | `[{"at": "internal/migrations/init_data.go:356", "has": "generativelanguage.googleapis.com"}]` |  | internal/migrations/init_data.go:356, internal/service/siteinfo/siteinfo_service.go:740 | geminiai | provider | alternative built-in LLM provider | OpenAI-compatible HTTPS API configured in admin AI settings |
| Anthropic | servizio o API | external |  |  | Anthropic API seeded as a built-in AI provider option (api.anthropic.com). |  | `[{"at": "internal/migrations/init_data.go:356", "has": "api.anthropic.com"}]` |  | internal/migrations/init_data.go:356, internal/service/siteinfo/siteinfo_service.go:740 | anthropic | provider | alternative built-in LLM provider | OpenAI-compatible HTTPS API configured in admin AI settings |
| Gravatar | servizio o API | external |  |  | Gravatar service providing default user avatar URLs when no custom avatar is uploaded. |  | `[{"at": "internal/base/constant/site_info.go:23", "has": "https://www.gravatar.com/avatar/"}]` |  | internal/base/constant/site_info.go:23, pkg/gravatar/gravatar.go:31 | gravatar | provider | default user avatar image hosting | HTTPS avatar URL generation from hashed user email |
| Apache Answer release service | servizio o API | external |  |  | Project-hosted release JSON endpoint queried by the admin dashboard to check for newer Apache Answer versions. |  | `[{"at": "internal/service/dashboard/dashboard_service.go:267", "has": "https://answer.apache.org/data/latest.json?from_version="}]` |  | internal/service/dashboard/dashboard_service.go:267 |  | provider | remote latest-version metadata endpoint | HTTPS GET to answer.apache.org/data/latest.json |
| External OAuth and User Center providers | autenticazione | external |  |  | Pluggable external OAuth2/OIDC identity providers and enterprise User Center systems integrated through Go connector/user-center plugins. |  | `[{"at": "internal/controller/connector_controller.go:133", "has": "connector.ConnectorSender(ctx, receiverURL)"}]` |  | internal/controller/connector_controller.go:133, internal/router/plugin_api_router.go:67 |  | piattaforma di integrazione | third-party single sign-on and external user directory | OAuth redirect/callback and plugin adapter calls |
| External MCP client | servizio o API | external |  |  | External Model Context Protocol clients (IDE agents, assistants) querying questions, answers, comments, tags, and users. |  | `[{"at": "internal/router/mcp_router.go:42", "has": "r.GET(\"/mcp/sse\", gin.WrapH(sseServer.SSEHandler()))"}]` |  | internal/router/mcp_router.go:42, internal/base/server/http.go:123 |  | piattaforma di integrazione | AI agent consuming community Q&A tools over MCP | SSE and HTTP POST JSON-RPC with API key header |
| GitHub | servizio o API | external |  |  | GitHub Actions CI/CD pipelines and GitHub Releases publishing cross-platform Apache Answer archives. |  | `[{"at": ".github/workflows/build-binary-for-release.yml:54", "has": "goreleaser\" release --clean"}]` |  | .github/workflows/lint.yml:29, .github/workflows/build-binary-for-release.yml:54 | github | provider | CI automation and binary release hosting | GitHub Actions workflows and GoReleaser GitHub Releases API |
| Docker Hub | servizio o API | external |  |  | Container registry hosting published multi-architecture apache/answer Docker images. |  | `[{"at": ".github/workflows/build-image-for-release.yml:59", "has": "--tag \"apache/answer:${IMAGE_TAG#v}\""}]` |  | .github/workflows/build-image-for-release.yml:59, docker-compose.yaml:21 |  | provider | container image registry | Docker Buildx push from GitHub Actions workflows |

## 4. Flows

### Email and password sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Community member, Sign-in and registration screens, Frontend API client, User and account API, User, User session and verification cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign-in and registration screens | Login form submission on /users/login |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User session and verification cache | User access token and visit token persisted in cache |
| state change | User | Last login date updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Community member | Sign-in and registration screens | email address and password credentials | attiva | ui/src/pages/Users/Login/index.tsx:131 | login(params) |
| 2 | Sign-in and registration screens | Frontend API client | login request payload | chiama | ui/src/pages/Users/Login/index.tsx:131 | login(params) |
| 3 | Frontend API client | User and account API | POST /answer/api/v1/user/login/email | chiama | ui/src/services/common.ts:126 | '/answer/api/v1/user/login/email' |
| 4 | User | User and account API | user account record and bcrypt password hash | legge | internal/service/content/user_service.go:165 | us.userRepo.GetByEmail(ctx, req.Email) |
| 5 | User and account API | User | updated last login timestamp | scrive | internal/service/content/user_service.go:183 | us.userRepo.UpdateLastLoginDate(ctx, userInfo.ID) |
| 6 | User and account API | User session and verification cache | bearer access token and visit token mapping | scrive | internal/service/content/user_service.go:203 | us.authService.SetUserCacheInfo(ctx, userCacheInfo) |

### User registration and email verification

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Sign-in and registration screens, Frontend API client, User and account API, User, Notifications and email service, User session and verification cache, SMTP mail server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign-in and registration screens | Sign-up form submission on /users/register |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | New user account persisted |
| state change | User session and verification cache | Email activation code cached |
| external message | SMTP mail server | Account verification email sent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Sign-in and registration screens | display name, email, and password | attiva | ui/src/pages/Users/Register/components/SignUpForm/index.tsx:141 | register(reqParams) |
| 2 | Sign-in and registration screens | Frontend API client | registration form payload | chiama | ui/src/pages/Users/Register/components/SignUpForm/index.tsx:141 | register(reqParams) |
| 3 | Frontend API client | User and account API | POST /answer/api/v1/user/register/email | chiama | ui/src/services/common.ts:133 | '/answer/api/v1/user/register/email' |
| 4 | User and account API | User | new user account row | scrive | internal/service/content/user_service.go:525 | us.userRepo.AddUser(ctx, userInfo) |
| 5 | User and account API | Notifications and email service | verification code and email template request | chiama | internal/service/export/email_service.go:102 | func (es *EmailService) SendAndSaveCode( |
| 6 | Notifications and email service | User session and verification cache | email activation verification code | scrive | internal/service/export/email_service.go:103 | es.emailRepo.SetCode(ctx, userID, code, codeContent |
| 7 | Notifications and email service | SMTP mail server | HTML account activation email | chiama | internal/service/export/email_service.go:152 | d.DialAndSend(m) |

### Password recovery and reset

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Sign-in and registration screens, Frontend API client, User and account API, User, Notifications and email service, User session and verification cache, SMTP mail server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign-in and registration screens | Account recovery form on /users/account-recovery |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User session and verification cache | One-time password reset token cached |
| external message | SMTP mail server | Password reset email dispatched |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Sign-in and registration screens | account recovery email address | attiva | ui/src/pages/Users/AccountForgot/components/sendEmail.tsx:87 | resetPassword(params) |
| 2 | Sign-in and registration screens | Frontend API client | password reset request | chiama | ui/src/pages/Users/AccountForgot/components/sendEmail.tsx:87 | resetPassword(params) |
| 3 | Frontend API client | User and account API | POST /answer/api/v1/user/password/reset | chiama | ui/src/services/common.ts:170 | '/answer/api/v1/user/password/reset' |
| 4 | User | User and account API | matching user account by email | legge | internal/service/content/user_service.go:220 | us.userRepo.GetByEmail(ctx, req.Email) |
| 5 | User and account API | Notifications and email service | password reset token and email payload | chiama | internal/service/content/user_service.go:240 | go us.emailService.SendAndSaveCode( |
| 6 | Notifications and email service | User session and verification cache | password reset verification code | scrive | internal/service/export/email_service.go:103 | es.emailRepo.SetCode(ctx, userID, code, codeContent |
| 7 | Notifications and email service | SMTP mail server | password reset email link | chiama | internal/service/export/email_service.go:152 | d.DialAndSend(m) |

### External OAuth connector sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Sign-in and registration screens, User and account API, Plugin extension runtime, User session and verification cache, External OAuth and User Center providers, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign-in and registration screens | Connector login button redirecting to /answer/api/v1/connector/login/:name |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User session and verification cache | OAuth state validated and session token issued |
| state change | User | External login binding persisted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Sign-in and registration screens | third-party connector login selection | attiva | ui/src/pages/Users/Login/index.tsx:40 | PluginType |
| 2 | Sign-in and registration screens | User and account API | GET /answer/api/v1/connector/login/:name | chiama | internal/router/plugin_api_router.go:57 | connectorController.ConnectorLoginDispatcher |
| 3 | User and account API | Plugin extension runtime | connector slug lookup | chiama | internal/controller/connector_controller.go:70 | plugin.CallConnector( |
| 4 | User and account API | User session and verification cache | generated OAuth CSRF state token | scrive | internal/controller/connector_controller.go:119 | cc.userExternalService.GenerateOAuthState( |
| 5 | User and account API | External OAuth and User Center providers | OAuth authorization redirect with callback URL | chiama | internal/controller/connector_controller.go:133 | connector.ConnectorSender(ctx, receiverURL) |
| 6 | External OAuth and User Center providers | User and account API | OAuth callback authorization code | chiama | internal/router/plugin_api_router.go:58 | connectorController.ConnectorRedirectDispatcher |
| 7 | User and account API | User | bound external user account record | scrive | internal/controller/connector_controller.go:187 | cc.userExternalService.ExternalLogin(ctx, u) |

### API key authentication for MCP clients

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale, tecnico |
| nodes | External MCP client, Authentication and authorization middleware, Site configuration and API key, MCP server endpoints |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | External MCP client | GET /answer/api/v1/mcp/sse or POST /answer/api/v1/mcp/message with API key |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | MCP server endpoints | Authorized MCP client session established |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | External MCP client | Authentication and authorization middleware | Authorization header carrying API key | chiama | internal/base/server/http.go:123 | authUserMiddleware.AuthMcpEnable(), authUserMiddleware.AuthAPIKey() |
| 2 | Site configuration and API key | Authentication and authorization middleware | stored API key scope and MCP enablement flag | legge | internal/base/middleware/api_key_auth.go:38 | am.authService.AuthAPIKey(ctx |
| 3 | Authentication and authorization middleware | MCP server endpoints | authenticated MCP SSE or JSON-RPC message request | chiama | internal/router/mcp_router.go:42 | r.GET("/mcp/sse", gin.WrapH(sseServer.SSEHandler())) |

### Question publication

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Community member, Questions feed and detail screens, Frontend API client, Questions, answers, and comments API, Question, Tag, Moderation review and report, Activity queue, External notification queue and email worker, Event queue, Vector sync queue |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Questions feed and detail screens | Post question form submission on /questions/ask |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Question | Question persisted with tags and initial revision |
| state change | Tag | Tag relations and counts updated |
| state change | Moderation review and report | Revision recorded and review queued if required |
| state change | Activity queue | Activity message enqueued |
| state change | External notification queue and email worker | Follower notification enqueued |
| state change | Event queue | Badge event enqueued |
| state change | Vector sync queue | Vector upsert task enqueued |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Community member | Questions feed and detail screens | question title, Markdown body, and tags | attiva | ui/src/pages/Questions/Ask/index.tsx:358 | saveQuestion(params) |
| 2 | Questions feed and detail screens | Frontend API client | new question payload | chiama | ui/src/pages/Questions/Ask/index.tsx:358 | saveQuestion(params) |
| 3 | Frontend API client | Questions, answers, and comments API | POST /answer/api/v1/question | chiama | ui/src/services/common.ts:195 | request.post('/answer/api/v1/question', params) |
| 4 | Questions, answers, and comments API | Question | new question row and parsed HTML links | scrive | internal/service/content/question_service.go:389 | qs.questionRepo.AddQuestion(ctx, question) |
| 5 | Questions, answers, and comments API | Moderation review and report | initial revision and optional pending review entry | scrive | internal/service/content/question_service.go:393 | qs.reviewService.AddQuestionReview( |
| 6 | Questions, answers, and comments API | Tag | question-tag relations and tag counts | scrive | internal/service/content/question_service.go:411 | qs.ChangeTag(ctx, &objectTagData) |
| 7 | Questions, answers, and comments API | Activity queue | question-asked timeline activity event | scrive | internal/service/content/question_service.go:442 | qs.activityQueueService.Send(ctx |
| 8 | Questions, answers, and comments API | External notification queue and email worker | new-question follower notification message | scrive | internal/service/content/question_service.go:457 | qs.externalNotificationQueueService.Send(ctx |
| 9 | Questions, answers, and comments API | Event queue | question-created badge evaluation event | scrive | internal/service/content/question_service.go:461 | qs.eventQueueService.Send(ctx |
| 10 | Questions, answers, and comments API | Vector sync queue | question upsert task for semantic index | scrive | internal/service/content/question_service.go:464 | qs.vectorSyncService.Send(ctx |

### Answer publication and acceptance

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Community member, Questions feed and detail screens, Frontend API client, Questions, answers, and comments API, Question, Answer, Moderation review and report, Activity queue, Event queue, Vector sync queue |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Questions feed and detail screens | Write Answer form and Accept button on /questions/:qid |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Answer | Answer saved and optionally marked accepted |
| state change | Question | Question answer count and last answer updated |
| state change | Moderation review and report | Revision and review status persisted |
| state change | Activity queue | Answer activity enqueued |
| state change | Event queue | Badge event enqueued |
| state change | Vector sync queue | Vector sync tasks enqueued |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Community member | Questions feed and detail screens | answer Markdown body or acceptance click | attiva | ui/src/pages/Questions/Detail/components/WriteAnswer/index.tsx:171 | postAnswer(params) |
| 2 | Questions feed and detail screens | Frontend API client | answer submission or acceptance payload | chiama | ui/src/pages/Questions/Detail/components/Answer/index.tsx:65 | acceptanceAnswer({ |
| 3 | Frontend API client | Questions, answers, and comments API | POST /answer/api/v1/answer and POST /answer/api/v1/answer/acceptance | chiama | ui/src/services/common.ts:229 | request.post('/answer/api/v1/answer', params) |
| 4 | Question | Questions, answers, and comments API | target question visibility and status | legge | internal/service/content/answer_service.go:254 | as.questionRepo.GetQuestion(ctx, req.QuestionID) |
| 5 | Questions, answers, and comments API | Answer | new answer row and acceptance state | scrive | internal/service/content/answer_service.go:283 | as.answerRepo.AddAnswer(ctx, insertData) |
| 6 | Questions, answers, and comments API | Question | incremented answer count and last answer ID | scrive | internal/service/content/answer_service.go:299 | as.questionCommon.UpdateAnswerCount(ctx, req.QuestionID) |
| 7 | Questions, answers, and comments API | Moderation review and report | answer review record and revision snapshot | scrive | internal/service/content/answer_service.go:286 | as.reviewService.AddAnswerReview( |
| 8 | Questions, answers, and comments API | Activity queue | answer-created timeline activity messages | scrive | internal/service/content/answer_service.go:336 | as.activityQueueService.Send(ctx |
| 9 | Questions, answers, and comments API | Event queue | answer-created badge event | scrive | internal/service/content/answer_service.go:349 | as.eventQueueService.Send(ctx |
| 10 | Questions, answers, and comments API | Vector sync queue | answer and question upsert tasks | scrive | internal/service/content/answer_service.go:352 | as.vectorSyncService.Send(ctx |

### Voting and reputation update

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Community member, Questions feed and detail screens, Frontend API client, Questions, answers, and comments API, Activity and collection, User, Event queue |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Questions feed and detail screens | Vote up/down buttons on questions, answers, and comments |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Activity and collection | Vote activity recorded |
| state change | User | Author reputation adjusted |
| state change | Event queue | Vote badge event enqueued |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Community member | Questions feed and detail screens | upvote or downvote click on post or comment | attiva | ui/src/components/Actions/index.tsx:82 | postVote( |
| 2 | Questions feed and detail screens | Frontend API client | vote direction and target object ID | chiama | ui/src/components/Actions/index.tsx:82 | postVote( |
| 3 | Frontend API client | Questions, answers, and comments API | POST /answer/api/v1/vote/up or /vote/down | chiama | ui/src/services/common.ts:244 | request.post(`/answer/api/v1/vote/${type}`, params) |
| 4 | Questions, answers, and comments API | Activity and collection | vote activity ledger row | scrive | internal/service/content/vote_service.go:89 | func (vs *VoteService) VoteUp( |
| 5 | Questions, answers, and comments API | User | updated author reputation rank | scrive | internal/repo/activity/vote_repo.go:109 | vr.changeUserRank(ctx, session, op, userInfoMapping) |
| 6 | Questions, answers, and comments API | Event queue | vote event for badge rule evaluation | scrive | internal/service/content/vote_service.go:325 | vs.eventQueueService.Send(ctx, event) |

### Community search

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Search screen, Frontend API client, Tags, search, and badges API, Question, Answer, Plugin extension runtime |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Search screen | Search bar submission on /search |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Tags, search, and badges API | Ranked matching questions and answers returned |
| shown value | Plugin extension runtime | External search engine hits returned when plugin active |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Search screen | search query string and filter options | attiva | ui/src/pages/Search/index.tsx:75 | getSearchResult(params) |
| 2 | Search screen | Frontend API client | paginated search parameters | chiama | ui/src/pages/Search/index.tsx:75 | getSearchResult(params) |
| 3 | Frontend API client | Tags, search, and badges API | GET /answer/api/v1/search | chiama | ui/src/services/client/search.ts:24 | const apiUrl = '/answer/api/v1/search'; |
| 4 | Question | Tags, search, and badges API | matching question rows from SQL search | legge | internal/service/content/search_service.go:74 | ss.searchRepo.SearchContents( |
| 5 | Answer | Tags, search, and badges API | matching answer rows from SQL search | legge | internal/service/content/search_service.go:74 | ss.searchRepo.SearchContents( |
| 6 | Tags, search, and badges API | Plugin extension runtime | optional external search plugin query | chiama | internal/service/content/search_service.go:92 | finder.SearchContents(ctx |

### AI assistant streaming conversation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Community member, AI assistant chat screen, AI assistant API, Site configuration and API key, MCP server endpoints, OpenAI API, AI conversation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | AI assistant chat screen | Chat prompt submit on /ai-assistant |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | OpenAI API | LLM completion tokens streamed |
| state change | AI conversation | Conversation turn persisted in database |
| shown value | MCP server endpoints | Community knowledge retrieved for grounding |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Community member | AI assistant chat screen | natural-language question prompt | attiva | ui/src/pages/AiAssistant/index.tsx:154 | await requestAi('/answer/api/v1/chat/completions', { |
| 2 | AI assistant chat screen | AI assistant API | POST /answer/api/v1/chat/completions SSE request | chiama | ui/src/pages/AiAssistant/index.tsx:154 | await requestAi('/answer/api/v1/chat/completions', { |
| 3 | Site configuration and API key | AI assistant API | enabled AI provider host, model, and API key | legge | internal/controller/ai_controller.go:283 | c.siteInfoService.GetSiteAI(context.Background()) |
| 4 | AI assistant API | MCP server endpoints | internal community Q&A tool calls during reasoning | chiama | internal/controller/ai_controller.go:348 | c.mcpController.SemanticSearchAvailable() |
| 5 | AI assistant API | OpenAI API | streaming chat completion request with system prompt | chiama | internal/controller/ai_controller.go:503 | stream, err := client.CreateChatCompletionStream( |
| 6 | AI assistant API | AI conversation | persisted conversation thread and assistant answer record | scrive | internal/controller/ai_controller.go:269 | c.saveConversationRecord(ctx, chatcmplID, conversationCtx) |

### Post image and attachment upload

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Community member, Questions feed and detail screens, Frontend API client, File upload and static media service, Plugin extension runtime, Uploads directory, File record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Questions feed and detail screens | Editor image/attachment upload button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Uploads directory | Uploaded file saved on local disk |
| state change | File record | File metadata tracked for orphan cleanup |
| external message | Plugin extension runtime | Uploaded via storage plugin when enabled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Community member | Questions feed and detail screens | selected image or attachment file | attiva | ui/src/components/Editor/ToolBars/file.tsx:98 | uploadImage({ file: e.target.files[0], type: 'post_attachment' }) |
| 2 | Questions feed and detail screens | Frontend API client | multipart file and upload type | chiama | ui/src/components/Editor/ToolBars/file.tsx:98 | uploadImage({ file: e.target.files[0], type: 'post_attachment' }) |
| 3 | Frontend API client | File upload and static media service | POST /answer/api/v1/file multipart upload | chiama | ui/src/services/common.ts:30 | return request.post('/answer/api/v1/file', form); |
| 4 | File upload and static media service | Plugin extension runtime | optional external object storage plugin upload | chiama | internal/service/uploader/upload.go:196 | us.tryToUploadByPlugin(ctx, plugin.UserPost) |
| 5 | File upload and static media service | Uploads directory | EXIF-stripped image or attachment file bytes | scrive | internal/service/uploader/upload.go:224 | us.uploadImageFile(ctx, fileHeader, avatarFilePath) |
| 6 | File upload and static media service | File record | file ownership and URL metadata row | scrive | internal/service/uploader/upload.go:228 | us.fileRecordService.AddFileRecord(ctx, userID, avatarFilePath |

### Server-rendered SEO page and sitemap serving

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | Visitor, SSR SEO template and SPA router, Question, Tag, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Visitor | GET /questions/:id, /tags, /users/:username, or /sitemap.xml |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | SSR SEO template and SPA router | Server-rendered HTML or XML sitemap served to browser or crawler |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | SSR SEO template and SPA router | HTTP GET for /, /questions/:id, /tags, /users/:username, or /sitemap.xml | chiama | internal/router/template_router.go:67 | seo.GET("/", a.templateController.Index) |
| 2 | Question | SSR SEO template and SPA router | question list, detail, and sitemap entries | legge | internal/controller/template_controller.go:343 | func (tc *TemplateController) QuestionInfo(ctx *gin.Context) |
| 3 | Tag | SSR SEO template and SPA router | tag list and tag detail metadata | legge | internal/router/template_router.go:72 | seo.GET("/tags", a.templateController.TagList) |
| 4 | User | SSR SEO template and SPA router | public profile summary for SEO HTML | legge | internal/router/template_router.go:74 | seo.GET("/users/:username", a.templateController.UserInfo) |

### Moderation review and report handling

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Moderator, Moderation review screen, Frontend API client, Moderation, review, and revision API, Moderation review and report, Notification queue, External notification queue and email worker |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Moderation review screen | Approve/Reject controls on /review |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Moderation review and report | Review or report closed |
| state change | Notification queue | In-app notification enqueued |
| state change | External notification queue and email worker | External notification enqueued |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Moderator | Moderation review screen | approve, reject, or close decision on queued or flagged post | attiva | ui/src/pages/Review/components/QueuedContent/index.tsx:106 | putPendingReviewAction({ |
| 2 | Moderation review screen | Frontend API client | review or flag resolution payload | chiama | ui/src/pages/Review/components/FlagContent/index.tsx:100 | putFlagReviewAction({ |
| 3 | Frontend API client | Moderation, review, and revision API | PUT /answer/api/v1/review/pending/post or /report/review | chiama | ui/src/services/client/review.ts:53 | return request.put('/answer/api/v1/review/pending/post', params); |
| 4 | Moderation, review, and revision API | Moderation review and report | updated review or report status | scrive | internal/service/review/review_service.go:246 | func (cs *ReviewService) UpdateReview(ctx context.Context, req *schema.UpdateReviewReq) |
| 5 | Moderation, review, and revision API | Notification queue | author notification of review outcome | scrive | internal/service/review/review_service.go:406 | cs.notificationQueueService.Send(ctx, msg) |
| 6 | Moderation, review, and revision API | External notification queue and email worker | external notification after post approval | scrive | internal/service/review/review_service.go:435 | cs.externalNotificationQueueService.Send(ctx, externalNotificationMsg) |

### Initial installation setup

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Installation wizard, Frontend API client, Installation server, Configuration and i18n files, Relational database, User, Site configuration and API key |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Installation wizard | Setup wizard steps on /install (or AUTO_INSTALL env) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Configuration and i18n files | config.yaml written to data directory |
| state change | Relational database | Database tables created and seeded |
| state change | User | Administrator account created |
| state change | Site configuration and API key | Base site configuration stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Installation wizard | database credentials, site metadata, and initial admin account | attiva | ui/src/pages/Install/index.tsx:279 | installBaseInfo(params) |
| 2 | Installation wizard | Frontend API client | DB check, init, and base-info payloads | chiama | ui/src/pages/Install/index.tsx:257 | dbCheck(params) |
| 3 | Frontend API client | Installation server | POST /installation/db/check, /installation/init, /installation/base-info | chiama | ui/src/services/install/index.ts:31 | return request.post('/installation/init', params); |
| 4 | Installation server | Configuration and i18n files | generated /data/conf/config.yaml | scrive | internal/install/install_controller.go:194 | conf.RewriteConfig(confPath, c) |
| 5 | Installation server | Relational database | initial schema tables and seed data | scrive | internal/install/install_controller.go:239 | migrations.NewMentor(ctx, engine, inputData).InitDB() |
| 6 | Installation server | User | first administrator account row | scrive | internal/install/install_controller.go:211 | func InitBaseInfo(ctx *gin.Context) |
| 7 | Installation server | Site configuration and API key | initial site title, URL, language, and security defaults | scrive | internal/install/install_controller.go:211 | func InitBaseInfo(ctx *gin.Context) |

### Admin site, SMTP, AI, and API key configuration

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Administration console, Frontend API client, Administration API, Site configuration and API key, OpenAI API, Gemini AI, Anthropic |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Administration console | Admin forms under /admin/smtp, /admin/ai-settings, /admin/apikeys, /admin/mcp |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Site configuration and API key | Admin settings and API keys updated in database |
| shown value | OpenAI API | Available LLM models fetched |
| shown value | Gemini AI | Gemini provider models fetched when configured |
| shown value | Anthropic | Anthropic provider models fetched when configured |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Administration console | SMTP settings, AI provider key/model, MCP toggle, or new API key | attiva | ui/src/pages/Admin/AiSettings/index.tsx:231 | saveAiConfig(params) |
| 2 | Administration console | Frontend API client | admin configuration mutation request | chiama | ui/src/pages/Admin/Apikeys/components/AddOrEditModal/index.tsx:66 | addApiKey({ |
| 3 | Frontend API client | Administration API | PUT /answer/admin/api/setting/smtp, /ai-config, POST /ai-models, /api-key | chiama | ui/src/services/admin/ai.ts:45 | return request.post('/answer/admin/api/ai-models', params); |
| 4 | Administration API | Site configuration and API key | persisted SMTP, AI, MCP, site_info, and api_key records | scrive | internal/service/apikey/apikey_service.go:101 | err = s.apiKeyRepo.AddAPIKey(ctx, apiKey) |
| 5 | Administration API | OpenAI API | GET /v1/models discovery request | chiama | internal/service/siteinfo/siteinfo_service.go:740 | respBody, err := r.R().Get(req.APIHost + "/v1/models") |
| 6 | Administration API | Gemini AI | GET /v1/models when Gemini provider selected | chiama | internal/migrations/init_data.go:356 | generativelanguage.googleapis.com |
| 7 | Administration API | Anthropic | GET /v1/models when Anthropic provider selected | chiama | internal/migrations/init_data.go:356 | api.anthropic.com |

### Admin dashboard version check

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Administrator, Administration console, Frontend API client, Administration API, Apache Answer release service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Administration console | GET /answer/admin/api/dashboard on /admin/dashboard |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Apache Answer release service | Latest release version compared against running version |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Administration console | open admin dashboard | attiva | ui/src/router/routes.ts:358 | page: 'pages/Admin/Dashboard' |
| 2 | Administration console | Frontend API client | dashboard metrics request | chiama | ui/src/services/admin/dashboard.ts:26 | const apiUrl = `/answer/admin/api/dashboard`; |
| 3 | Frontend API client | Administration API | GET /answer/admin/api/dashboard | chiama | ui/src/services/admin/dashboard.ts:26 | const apiUrl = `/answer/admin/api/dashboard`; |
| 4 | Administration API | Apache Answer release service | HTTPS GET /data/latest.json with current version | chiama | internal/service/dashboard/dashboard_service.go:267 | https://answer.apache.org/data/latest.json?from_version= |

### External MCP knowledge query

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | External MCP client, MCP server endpoints, Question, Answer, Comment, Tag, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | External MCP client | POST /answer/api/v1/mcp/message tool invocation |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | MCP server endpoints | Structured Q&A tool results returned to MCP client |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | External MCP client | MCP server endpoints | MCP tool call over SSE and POST /answer/api/v1/mcp/message | chiama | internal/router/mcp_router.go:43 | r.POST("/mcp/message", gin.WrapH(sseServer.MessageHandler())) |
| 2 | Question | MCP server endpoints | matching community questions | legge | internal/router/mcp_router.go:31 | s.AddTool(mcp_tools.NewQuestionsTool(), a.mcpController.MCPQuestionsHandler()) |
| 3 | Answer | MCP server endpoints | answers for requested question | legge | internal/router/mcp_router.go:32 | s.AddTool(mcp_tools.NewAnswersTool(), a.mcpController.MCPAnswersHandler()) |
| 4 | Comment | MCP server endpoints | comments for requested post | legge | internal/router/mcp_router.go:33 | s.AddTool(mcp_tools.NewCommentsTool(), a.mcpController.MCPCommentsHandler()) |
| 5 | Tag | MCP server endpoints | tag list and tag detail metadata | legge | internal/router/mcp_router.go:34 | s.AddTool(mcp_tools.NewTagsTool(), a.mcpController.MCPTagsHandler()) |
| 6 | User | MCP server endpoints | public user profile details | legge | internal/router/mcp_router.go:36 | s.AddTool(mcp_tools.NewUserTool(), a.mcpController.MCPUserDetailsHandler()) |

### User avatar resolution via Gravatar

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | tecnico |
| nodes | User, User and account API, Gravatar |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | User | User profile or login response avatar formatting |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Gravatar | Gravatar avatar URL generated for client rendering |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | User and account API | user email and avatar preference | legge | internal/service/content/user_service.go:195 | us.siteInfoService.FormatAvatar(ctx, userInfo.Avatar, userInfo.EMail |
| 2 | User and account API | Gravatar | SHA256-hashed email Gravatar avatar URL | usa | pkg/gravatar/gravatar.go:31 | func GetAvatarURL(baseURL, email string) string |

### Async notification and email delivery

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Notification queue, External notification queue and email worker, Notifications and email service, Notification, User session and verification cache, SMTP mail server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Notification queue | Notification message enqueued |
| messaggio | External notification queue and email worker | External notification message enqueued |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Notification | In-app notification stored |
| state change | User session and verification cache | Unsubscribe code cached |
| external message | SMTP mail server | Notification email delivered via SMTP |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Notification queue | Notifications and email service | dequeued in-app notification message | attiva | internal/service/notification_common/notification.go:96 | notificationQueueService.RegisterHandler(notification.AddNotification) |
| 2 | Notifications and email service | Notification | persisted inbox or achievement notification row | scrive | internal/service/notification_common/notification.go:199 | err = ns.notificationRepo.AddNotification(ctx, info) |
| 3 | External notification queue and email worker | Notifications and email service | rate-limited external email notification task | attiva | internal/service/notification/external_notification.go:75 | notificationQueueService.RegisterHandler(n.Handler) |
| 4 | Notifications and email service | User session and verification cache | unsubscribe verification token | scrive | internal/service/notification/new_question_notification.go:212 | ns.emailService.SendAndSaveCodeWithTime( |
| 5 | Notifications and email service | SMTP mail server | rendered HTML notification email | chiama | internal/service/export/email_service.go:152 | d.DialAndSend(m) |

### Async badge award evaluation

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Event queue, Tags, search, and badges API, Badge, Activity queue, Activity and collection, Vector sync queue, Plugin extension runtime |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Event queue | Event message enqueued |
| messaggio | Activity queue | Activity message enqueued |
| messaggio | Vector sync queue | Vector sync task enqueued |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Badge | Badge awarded to user |
| state change | Activity and collection | Activity timeline row inserted |
| external message | Plugin extension runtime | Vector search index synchronized when plugin active |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Event queue | Tags, search, and badges API | community activity event message | attiva | internal/service/badge/badge_event_handler.go:60 | eventQueueService.RegisterHandler(n.Handler) |
| 2 | Tags, search, and badges API | Badge | new badge award row when rule threshold met | scrive | internal/service/badge/badge_event_handler.go:71 | ns.badgeAwardService.Award(ctx, award.BadgeID |
| 3 | Activity queue | Activity and collection | recorded question/answer timeline activity row | scrive | internal/service/activity_common/activity.go:87 | ac.activityRepo.AddActivity(ctx, act) |
| 4 | Vector sync queue | Plugin extension runtime | upserted or deleted question/answer vector document | chiama | internal/service/vector_sync/vector_sync.go:114 | return vectorSearch.UpdateContent(ctx, content) |

### Scheduled sitemap, hottest ranking, unsuspension, and upload cleanup

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Sitemap generation job, Hottest questions refresh job, Expired user unsuspension job, Orphan upload cleanup and purge jobs, Question, User, File record, Uploads directory |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Sitemap generation job | Hourly cron 0 */1 * * * and startup |
| orario | Hottest questions refresh job | Hourly cron 0 */1 * * * |
| orario | Expired user unsuspension job | Every 10 minutes cron */10 * * * * |
| orario | Orphan upload cleanup and purge jobs | Periodic upload cleanup (48h) and purge (30d) cron |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Sitemap generation job | Sitemap cache refreshed |
| state change | Question | Question hot scores updated |
| state change | User | Expired suspended users unsuspended |
| state change | File record | Orphan file records deleted |
| state change | Uploads directory | Expired deleted upload files removed from disk |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Question | Sitemap generation job | published questions for hourly sitemap refresh | legge | internal/service/question_common/question.go:601 | func (qs *QuestionCommon) SitemapCron(ctx context.Context) |
| 2 | Question | Hottest questions refresh job | question activity metrics | legge | internal/service/content/question_hottest_service.go:39 | q.questionRepo.GetQuestionPage( |
| 3 | Hottest questions refresh job | Question | recomputed hot scores | scrive | internal/base/cron/cron.go:79 | s.questionService.RefreshHottestCron(ctx) |
| 4 | Expired user unsuspension job | User | restored normal user status for expired suspensions | scrive | internal/service/user_admin/user_backyard.go:657 | func (us *UserAdminService) CheckAndUnsuspendExpiredUsers(ctx context.Context) error |
| 5 | File record | Orphan upload cleanup and purge jobs | unreferenced upload records older than 48 hours | legge | internal/service/file_record/file_record_service.go:98 | fs.fileRecordRepo.GetFileRecordPage( |
| 6 | Orphan upload cleanup and purge jobs | File record | deleted orphan file records | scrive | internal/service/file_record/file_record_service.go:181 | fs.fileRecordRepo.DeleteFileRecord(ctx, fileRecord.ID) |
| 7 | Orphan upload cleanup and purge jobs | Uploads directory | moved orphan files and purged deleted folder | scrive | internal/service/file_record/file_record_service.go:168 | err := os.RemoveAll(deletedPath) |

### Cache persistence to disk

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Cache store, Cache file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Cache file | Server startup load and 1-minute ticker / shutdown cleanup |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Cache file | In-memory cache persisted to /data/cache/cache.db |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cache file | Cache store | cached entries loaded at server startup | legge | internal/base/data/data.go:119 | memory.Load(memCache, c.FilePath) |
| 2 | Cache store | Cache file | minute-interval and graceful-shutdown cache snapshot | scrive | internal/base/data/data.go:125 | memory.Save(memCache, c.FilePath) |

### Frontend build, Go embedding, and container release pipeline

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Helm chart and container packaging, Web UI, Backend server, GitHub, Docker Hub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Developer | Push to main/test or v* release tag |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Backend server | Self-contained Go binary with embedded UI built |
| external message | GitHub | Draft GitHub Release archives published |
| external message | Docker Hub | Multi-arch container image pushed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Helm chart and container packaging | git push or version tag triggering Makefile and GitHub Actions | attiva | .github/workflows/build-binary-for-release.yml:22 | tags: |
| 2 | Helm chart and container packaging | Web UI | make install-ui-packages ui building static assets into ui/build | chiama | Makefile:60 | cd ui && pnpm pre-install && pnpm build && cd - |
| 3 | Web UI | Backend server | compiled ui/build bundle embedded via go:embed | trasferisce | ui/static.go:26 | //go:embed build |
| 4 | Helm chart and container packaging | Backend server | go generate (wire, swag, mockgen) and static Go binary build | chiama | Makefile:23 | $(GO) build $(GO_FLAGS) -o $(BIN) $(DIR_SRC) |
| 5 | Helm chart and container packaging | GitHub | GoReleaser cross-platform binary archives and checksums | trasferisce | .github/workflows/build-binary-for-release.yml:54 | goreleaser" release --clean |
| 6 | Helm chart and container packaging | Docker Hub | multi-arch linux/amd64 and linux/arm64 apache/answer Docker images | trasferisce | .github/workflows/build-image-for-release.yml:59 | --tag "apache/answer:${IMAGE_TAG#v}" |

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
| npm-package | ui | ui/package.json |
| helm-chart | charts | charts/Chart.yaml |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/apache/answer | . | go | go.mod | go.sum | go, yaml, json, html, xml, shell, makefile, dockerfile | `[{"tool": "go", "version": "1.25.0", "declared_in": "go.mod"}, {"tool": "go", "version": "1.25", "declared_in": "Dockerfile"}, {"tool": "go", "version": "1.23", "declared_in": ".github/workflows/lint.yml"}, {"tool": "go", "version": "1.23", "declared_in": ".github/workflows/build-binary-for-release.yml"}]` | go, gin, xorm, cobra, google-wire, pacman, viper, zap, sqlite, mysql, postgresql, robfig-cron, mcp-go, go-openai, gomail, resty, goldmark, bluemonday, swaggo, testify, dockertest, gomock, godotenv, snowflake, docker | `{"command": "/usr/bin/answer run -C /data/", "declared_in": "script/entrypoint.sh:21", "port": 80}` | `{"command": "go test ./internal/repo/repo_test", "declared_in": "Makefile:48", "runner": "go test", "source": "project"}` |
| answer-static | ui | pnpm | ui/package.json | ui/pnpm-lock.yaml | typescript, javascript, scss, css, html, yaml, json | `[{"tool": "node", "version": "^20.19.0 \|\| >=22.12.0", "declared_in": "ui/package.json"}, {"tool": "node", "version": "20.19.0", "declared_in": ".github/workflows/build-binary-for-release.yml"}, {"tool": "pnpm", "version": "9.7.0", "declared_in": "ui/package.json"}, {"tool": "pnpm", "version": ">=9", "declared_in": "ui/package.json"}, {"tool": "pnpm", "version": "9.7.0", "declared_in": "Makefile"}, {"tool": "pnpm", "version": "9.7.0", "declared_in": "Dockerfile"}]` | typescript, react, react-router, vite, pnpm, bootstrap, react-bootstrap, sass, zustand, swr, axios, i18next, codemirror, marked, dayjs, lodash, eslint, prettier, husky | `{"command": "vite", "declared_in": "ui/package.json:7", "port": 3000}` |  |
| answer | charts | helm | charts/Chart.yaml |  | yaml |  | helm, kubernetes |  |  |

## 7. Edges between modules

| kind | from | to | declared_in |
| --- | --- | --- | --- |
| http-client | answer-static | github.com/apache/answer | ui/vite.config.mts:110 |
| embedded-assets | github.com/apache/answer | answer-static | ui/static.go:26 |
| build-config-read | answer-static | github.com/apache/answer | ui/scripts/env.js:24 |
| deployment-chart | answer | github.com/apache/answer | charts/Chart.yaml:19 |

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
|  | database | go.mod:72, configs/config.yaml:23, internal/base/data/data.go:33 | sqlite | internal/base/data/data.go::NewDB, internal/repo/repo_test/repo_main_test.go::TestMain |
|  | database | go.mod:34, internal/base/data/data.go:28 | mysql | internal/base/data/data.go::NewDB, internal/install/install_controller.go::CheckDatabase |
|  | database | go.mod:42, internal/base/data/data.go:29 | postgresql | internal/base/data/data.go::NewDB, internal/install/install_controller.go::CheckDatabase |
| smtp | servizio o API | go.mod:70, internal/service/export/email_service.go:44 |  | internal/service/export/email_service.go::EmailService.Send |
|  | servizio o API | go.mod:49, internal/controller/ai_controller.go:286, plugin/vector_search.go:166 | openai | internal/controller/ai_controller.go::AIController.ChatCompletions, internal/service/siteinfo/siteinfo_service.go::SiteInfoService.GetAIModels, plugin/vector_search.go |
|  | servizio o API | internal/migrations/init_data.go:356, internal/migrations/v31.go:64 | geminiai | internal/controller/ai_controller.go::AIController.ChatCompletions, internal/service/siteinfo/siteinfo_service.go::SiteInfoService.GetAIModels |
|  | servizio o API | internal/migrations/init_data.go:356, internal/migrations/v31.go:64 | anthropic | internal/controller/ai_controller.go::AIController.ChatCompletions, internal/service/siteinfo/siteinfo_service.go::SiteInfoService.GetAIModels |
|  | servizio o API | internal/base/constant/site_info.go:23, pkg/gravatar/gravatar.go:31 | gravatar | internal/service/siteinfo_common/siteinfo_service.go::siteInfoCommonService.FormatAvatar |
| apache-answer-release | servizio o API | internal/service/dashboard/dashboard_service.go:267 |  | internal/service/dashboard/dashboard_service.go::dashboardService.remoteVersion |
| external-oauth | autenticazione | plugin/connector.go, internal/controller/connector_controller.go:133 |  | internal/controller/connector_controller.go::ConnectorController.ConnectorLogin, internal/controller/plugin_user_center_controller.go |
|  | servizio o API | .github/workflows/build-binary-for-release.yml:54, .github/workflows/lint.yml:29 | github | .github/workflows/build-binary-for-release.yml, .goreleaser.yaml |
| docker-hub | servizio o API | .github/workflows/build-image-for-release.yml:59, docker-compose.yaml:21 |  | .github/workflows/build-image-for-release.yml, .github/workflows/build-image-for-test.yml |

## 9. Entry points

### route

| module | method | path | literal | handler | at | auth |
| --- | --- | --- | --- | --- | --- | --- |
| github.com/apache/answer | GET | /healthz | /healthz | internal/base/server/http.go::NewHTTPServer | internal/base/server/http.go:65 |  |
| github.com/apache/answer | GET | /swagger/*any | /swagger/*any | internal/router/swagger_router.go::SwaggerRouter.Register | internal/router/swagger_router.go:48 |  |
| github.com/apache/answer | GET | /answer/api/v1/siteinfo | /siteinfo | internal/controller/siteinfo_controller.go::SiteInfoController.GetSiteInfo | internal/router/answer_api_router.go:149 |  |
| github.com/apache/answer | GET | /answer/api/v1/user/info | /user/info | internal/controller/user_controller.go::UserController.GetUserInfoByUserID | internal/router/answer_api_router.go:153 |  |
| github.com/apache/answer | POST | /answer/api/v1/user/login/email | /user/login/email | internal/controller/user_controller.go::UserController.UserEmailLogin | internal/router/answer_api_router.go:156 |  |
| github.com/apache/answer | POST | /answer/api/v1/user/register/email | /user/register/email | internal/controller/user_controller.go::UserController.UserRegisterByEmail | internal/router/answer_api_router.go:157 |  |
| github.com/apache/answer | POST | /answer/api/v1/user/email/verification | /user/email/verification | internal/controller/user_controller.go::UserController.UserVerifyEmail | internal/router/answer_api_router.go:158 |  |
| github.com/apache/answer | POST | /answer/api/v1/user/password/reset | /user/password/reset | internal/controller/user_controller.go::UserController.RetrievePassWord | internal/router/answer_api_router.go:160 |  |
| github.com/apache/answer | POST | /answer/api/v1/user/password/replacement | /user/password/replacement | internal/controller/user_controller.go::UserController.UseRePassWord | internal/router/answer_api_router.go:161 |  |
| github.com/apache/answer | GET | /answer/api/v1/question/info | /question/info | internal/controller/question_controller.go::QuestionController.GetQuestion | internal/router/answer_api_router.go:180 |  |
| github.com/apache/answer | GET | /answer/api/v1/question/page | /question/page | internal/controller/question_controller.go::QuestionController.QuestionPage | internal/router/answer_api_router.go:182 |  |
| github.com/apache/answer | GET | /answer/api/v1/answer/page | /answer/page | internal/controller/answer_controller.go::AnswerController.AnswerList | internal/router/answer_api_router.go:176 |  |
| github.com/apache/answer | GET | /answer/api/v1/comment/page | /comment/page | internal/controller/comment_controller.go::CommentController.GetCommentWithPage | internal/router/answer_api_router.go:190 |  |
| github.com/apache/answer | GET | /answer/api/v1/tags/page | /tags/page | internal/controller/tag_controller.go::TagController.GetTagWithPage | internal/router/answer_api_router.go:195 |  |
| github.com/apache/answer | GET | /answer/api/v1/search | /search | internal/controller/search_controller.go::SearchController.Search | internal/router/answer_api_router.go:202 |  |
| github.com/apache/answer | GET | /answer/api/v1/badges | /badges | internal/controller/badge_controller.go::BadgeController.GetBadgeList | internal/router/answer_api_router.go:216 |  |
| github.com/apache/answer | GET | /answer/api/v1/user/logout | /user/logout | internal/controller/user_controller.go::UserController.UserLogout | internal/router/answer_api_router.go:220 | Bearer |
| github.com/apache/answer | POST | /answer/api/v1/comment | /comment | internal/controller/comment_controller.go::CommentController.AddComment | internal/router/answer_api_router.go:234 | Bearer |
| github.com/apache/answer | POST | /answer/api/v1/report | /report | internal/controller/report_controller.go::ReportController.AddReport | internal/router/answer_api_router.go:239 | Bearer |
| github.com/apache/answer | PUT | /answer/api/v1/report/review | /report/review | internal/controller/report_controller.go::ReportController.ReviewReport | internal/router/answer_api_router.go:241 | Bearer |
| github.com/apache/answer | PUT | /answer/api/v1/review/pending/post | /review/pending/post | internal/controller/review_controller.go::ReviewController.UpdateReview | internal/router/answer_api_router.go:245 | Bearer |
| github.com/apache/answer | POST | /answer/api/v1/vote/up | /vote/up | internal/controller/vote_controller.go::VoteController.VoteUp | internal/router/answer_api_router.go:248 | Bearer |
| github.com/apache/answer | POST | /answer/api/v1/vote/down | /vote/down | internal/controller/vote_controller.go::VoteController.VoteDown | internal/router/answer_api_router.go:249 | Bearer |
| github.com/apache/answer | POST | /answer/api/v1/follow | /follow | internal/controller/follow_controller.go::FollowController.Follow | internal/router/answer_api_router.go:252 | Bearer |
| github.com/apache/answer | POST | /answer/api/v1/collection/switch | /collection/switch | internal/controller/collection_controller.go::CollectionController.CollectionSwitch | internal/router/answer_api_router.go:265 | Bearer |
| github.com/apache/answer | POST | /answer/api/v1/question | /question | internal/controller/question_controller.go::QuestionController.AddQuestion | internal/router/answer_api_router.go:269 | Bearer |
| github.com/apache/answer | PUT | /answer/api/v1/question | /question | internal/controller/question_controller.go::QuestionController.UpdateQuestion | internal/router/answer_api_router.go:271 | Bearer |
| github.com/apache/answer | DELETE | /answer/api/v1/question | /question | internal/controller/question_controller.go::QuestionController.RemoveQuestion | internal/router/answer_api_router.go:273 | Bearer |
| github.com/apache/answer | POST | /answer/api/v1/answer | /answer | internal/controller/answer_controller.go::AnswerController.AddAnswer | internal/router/answer_api_router.go:281 | Bearer |
| github.com/apache/answer | POST | /answer/api/v1/answer/acceptance | /answer/acceptance | internal/controller/answer_controller.go::AnswerController.AcceptAnswer | internal/router/answer_api_router.go:283 | Bearer |
| github.com/apache/answer | GET | /answer/api/v1/notification/page | /notification/page | internal/controller/notification_controller.go::NotificationController.GetList | internal/router/answer_api_router.go:307 | Bearer |
| github.com/apache/answer | POST | /answer/api/v1/file | /file | internal/controller/upload_controller.go::UploadController.UploadFile | internal/router/answer_api_router.go:312 | Bearer |
| github.com/apache/answer | POST | /answer/api/v1/chat/completions | /chat/completions | internal/controller/ai_controller.go::AIController.ChatCompletions | internal/router/answer_api_router.go:328 | Bearer |
| github.com/apache/answer | GET | /answer/api/v1/ai/conversation/page | /ai/conversation/page | internal/controller/ai_conversation_controller.go::AIConversationController.GetConversationList | internal/router/answer_api_router.go:331 | Bearer |
| github.com/apache/answer | GET | /answer/admin/api/dashboard | /dashboard | internal/controller/dashboard_controller.go::DashboardController.DashboardInfo | internal/router/answer_api_router.go:404 | Admin |
| github.com/apache/answer | PUT | /answer/admin/api/setting/smtp | /setting/smtp | internal/controller_admin/siteinfo_controller.go::SiteInfoController.UpdateSMTPConfig | internal/router/answer_api_router.go:399 | Admin |
| github.com/apache/answer | PUT | /answer/admin/api/ai-config | /ai-config | internal/controller_admin/siteinfo_controller.go::SiteInfoController.UpdateAIConfig | internal/router/answer_api_router.go:427 | Admin |
| github.com/apache/answer | POST | /answer/admin/api/ai-models | /ai-models | internal/controller_admin/siteinfo_controller.go::SiteInfoController.RequestAIModels | internal/router/answer_api_router.go:429 | Admin |
| github.com/apache/answer | POST | /answer/admin/api/api-key | /api-key | internal/controller_admin/e_api_key_controller.go::AdminAPIKeyController.AddAPIKey | internal/router/answer_api_router.go:421 | Admin |
| github.com/apache/answer | PUT | /answer/admin/api/mcp-config | /mcp-config | internal/controller_admin/siteinfo_controller.go::SiteInfoController.UpdateMCPConfig | internal/router/answer_api_router.go:433 | Admin |
| github.com/apache/answer | PUT | /answer/admin/api/plugin/status | /plugin/status | internal/controller_admin/plugin_controller.go::PluginController.UpdatePluginStatus | internal/router/answer_api_router.go:411 | Admin |
| github.com/apache/answer | PUT | /answer/admin/api/user/status | /user/status | internal/controller_admin/user_backyard_controller.go::UserAdminController.UpdateUserStatus | internal/router/answer_api_router.go:344 | Admin |
| github.com/apache/answer | GET | /answer/api/v1/connector/login/:name | ConnectorLoginRouterPrefix | internal/controller/connector_controller.go::ConnectorController.ConnectorLoginDispatcher | internal/router/plugin_api_router.go:57 |  |
| github.com/apache/answer | GET | /answer/api/v1/connector/redirect/:name | ConnectorRedirectRouterPrefix | internal/controller/connector_controller.go::ConnectorController.ConnectorRedirectDispatcher | internal/router/plugin_api_router.go:58 |  |
| github.com/apache/answer | GET | /answer/api/v1/user-center/login/callback | /user-center/login/callback | internal/controller/plugin_user_center_controller.go::UserCenterController.UserCenterLoginCallback | internal/router/plugin_api_router.go:67 |  |
| github.com/apache/answer | GET | /answer/api/v1/mcp/sse | /mcp/sse | internal/router/mcp_router.go::AnswerAPIRouter.RegisterMCPRouter | internal/router/mcp_router.go:42 | APIKey |
| github.com/apache/answer | POST | /answer/api/v1/mcp/message | /mcp/message | internal/router/mcp_router.go::AnswerAPIRouter.RegisterMCPRouter | internal/router/mcp_router.go:43 | APIKey |
| github.com/apache/answer | GET | /sitemap.xml | /sitemap.xml | internal/controller/template_controller.go::TemplateController.Sitemap | internal/router/template_router.go:55 |  |
| github.com/apache/answer | GET | /robots.txt | /robots.txt | internal/controller_admin/siteinfo_controller.go::SiteInfoController.GetRobots | internal/router/template_router.go:58 |  |
| github.com/apache/answer | GET | /opensearch.xml | /opensearch.xml | internal/controller/template_controller.go::TemplateController.OpenSearch | internal/router/template_router.go:63 |  |
| github.com/apache/answer | GET | /questions/:id | /questions/:id | internal/controller/template_controller.go::TemplateController.QuestionInfo | internal/router/template_router.go:69 |  |
| github.com/apache/answer | GET | /uploads/files/post/*filepath | FilesPostSubPath | internal/router/static_router.go::StaticRouter.RegisterStaticRouter | internal/router/static_router.go:51 |  |
| github.com/apache/answer | POST | /installation/db/check | /installation/db/check | internal/install/install_controller.go::CheckDatabase | internal/install/install_server.go:69 |  |
| github.com/apache/answer | POST | /installation/init | /installation/init | internal/install/install_controller.go::InitEnvironment | internal/install/install_server.go:71 |  |
| github.com/apache/answer | POST | /installation/base-info | /installation/base-info | internal/install/install_controller.go::InitBaseInfo | internal/install/install_server.go:72 |  |

### page

| module | template | route | at | rendered_by |
| --- | --- | --- | --- | --- |
| answer-static | ui/src/pages/Questions/index.tsx | /questions | ui/src/router/routes.ts:72 |  |
| answer-static | ui/src/pages/Questions/Ask/index.tsx | /questions/ask | ui/src/router/routes.ts:76 |  |
| answer-static | ui/src/pages/Questions/Detail/index.tsx | /questions/:qid | ui/src/router/routes.ts:108 |  |
| answer-static | ui/src/pages/Search/index.tsx | /search | ui/src/router/routes.ts:131 |  |
| answer-static | ui/src/pages/Tags/index.tsx | /tags | ui/src/router/routes.ts:136 |  |
| answer-static | ui/src/pages/Badges/index.tsx | /badges | ui/src/router/routes.ts:242 |  |
| answer-static | ui/src/pages/Review/index.tsx | /review | ui/src/router/routes.ts:238 |  |
| answer-static | ui/src/pages/Users/Login/index.tsx | /users/login | ui/src/router/routes.ts:252 |  |
| answer-static | ui/src/pages/Users/Register/index.tsx | /users/register | ui/src/router/routes.ts:264 |  |
| answer-static | ui/src/pages/Users/Personal/index.tsx | /users/:username | ui/src/router/routes.ts:171 |  |
| answer-static | ui/src/pages/Users/Settings/index.tsx | /users/settings | ui/src/router/routes.ts:179 |  |
| answer-static | ui/src/pages/Users/Notifications/index.tsx | /users/notifications/:type/:subType? | ui/src/router/routes.ts:212 |  |
| answer-static | ui/src/pages/AiAssistant/index.tsx | /ai-assistant | ui/src/router/routes.ts:491 |  |
| answer-static | ui/src/pages/Admin/Dashboard/index.tsx | /admin/dashboard | ui/src/router/routes.ts:357 |  |
| answer-static | ui/src/pages/Admin/Smtp/index.tsx | /admin/smtp | ui/src/router/routes.ts:409 |  |
| answer-static | ui/src/pages/Admin/AiSettings/index.tsx | /admin/ai-settings | ui/src/router/routes.ts:453 |  |
| answer-static | ui/src/pages/Admin/Apikeys/index.tsx | /admin/apikeys | ui/src/router/routes.ts:457 |  |
| answer-static | ui/src/pages/Admin/Mcp/index.tsx | /admin/mcp | ui/src/router/routes.ts:461 |  |
| answer-static | ui/src/pages/Install/index.tsx | /install | ui/src/router/routes.ts:545 |  |
| github.com/apache/answer | ui/template/question-detail.html | /questions/:id | internal/router/template_router.go:69 | internal/controller/template_controller.go::TemplateController.QuestionInfo |

### main

| module | symbol | at |
| --- | --- | --- |
| github.com/apache/answer | cmd/answer/main.go::main | cmd/answer/main.go:35 |
| github.com/apache/answer | cmd/command.go::runCmd | cmd/command.go:103 |
| github.com/apache/answer | cmd/command.go::initCmd | cmd/command.go:115 |
| github.com/apache/answer | cmd/command.go::upgradeCmd | cmd/command.go:144 |
| github.com/apache/answer | cmd/command.go::dumpCmd | cmd/command.go:165 |
| github.com/apache/answer | cmd/command.go::checkCmd | cmd/command.go:186 |
| github.com/apache/answer | cmd/command.go::buildCmd | cmd/command.go:220 |
| github.com/apache/answer | cmd/command.go::pluginCmd | cmd/command.go:240 |
| github.com/apache/answer | cmd/command.go::configCmd | cmd/command.go:253 |
| github.com/apache/answer | cmd/command.go::i18nCmd | cmd/command.go:289 |
| github.com/apache/answer | cmd/command.go::resetPasswordCmd | cmd/command.go:310 |

### scheduled

| name | module | schedule | handler | at |
| --- | --- | --- | --- | --- |
| sitemap_cron | github.com/apache/answer | 0 */1 * * * | internal/service/question_common/question.go::QuestionCommon.SitemapCron | internal/base/cron/cron.go:67 |
| refresh_hottest_cron | github.com/apache/answer | 0 */1 * * * | internal/service/content/question_hottest_service.go::QuestionService.RefreshHottestCron | internal/base/cron/cron.go:76 |
| check_expired_user_suspensions | github.com/apache/answer | */10 * * * * | internal/service/user_admin/user_backyard.go::UserAdminService.CheckAndUnsuspendExpiredUsers | internal/base/cron/cron.go:86 |
| clean_orphan_upload_files | github.com/apache/answer | 0 */48 * * * | internal/service/file_record/file_record_service.go::FileRecordService.CleanOrphanUploadFiles | internal/base/cron/cron.go:102 |
| purge_deleted_files | github.com/apache/answer | 0 0 */30 * * | internal/service/file_record/file_record_service.go::FileRecordService.PurgeDeletedFiles | internal/base/cron/cron.go:110 |
| cache_file_persistence | github.com/apache/answer | every 1m | internal/base/data/data.go::NewCache | internal/base/data/data.go:123 |

### event

| name | module | handler | at |
| --- | --- | --- | --- |
| notification_queue | github.com/apache/answer | internal/service/notification_common/notification.go::NotificationCommon.AddNotification | internal/service/notification_common/notification.go:96 |
| external_notification_queue | github.com/apache/answer | internal/service/notification/external_notification.go::ExternalNotificationService.Handler | internal/service/notification/external_notification.go:75 |
| activity_queue | github.com/apache/answer | internal/service/activity_common/activity.go::ActivityCommon.HandleActivity | internal/service/activity_common/activity.go:64 |
| event_queue | github.com/apache/answer | internal/service/badge/badge_event_handler.go::BadgeEventService.Handler | internal/service/badge/badge_event_handler.go:60 |
| vector_sync_queue | github.com/apache/answer | internal/service/vector_sync/vector_sync.go::handle | internal/service/vector_sync/vector_sync.go:53 |

### test

| module | in | symbol | at |
| --- | --- | --- | --- |
| github.com/apache/answer | internal/repo/repo_test/repo_main_test.go | internal/repo/repo_test/repo_main_test.go::TestMain | internal/repo/repo_test/repo_main_test.go:73 |
| github.com/apache/answer | plugin/plugin_test/plugin_main_test.go | plugin/plugin_test/plugin_main_test.go::TestMain | plugin/plugin_test/plugin_main_test.go:74 |
| github.com/apache/answer | internal/controller/mcp_controller_test.go |  | internal/controller/mcp_controller_test.go:1 |
| github.com/apache/answer | internal/service/notification/new_question_email_worker_test.go |  | internal/service/notification/new_question_email_worker_test.go:1 |

## 10. Routes and their callers

| module | method | path | caller | handler |
| --- | --- | --- | --- | --- |
| github.com/apache/answer | POST | /answer/api/v1/user/login/email | ui/src/services/common.ts:126 | internal/controller/user_controller.go::UserController.UserEmailLogin |
| github.com/apache/answer | POST | /answer/api/v1/user/register/email | ui/src/services/common.ts:133 | internal/controller/user_controller.go::UserController.UserRegisterByEmail |
| github.com/apache/answer | GET | /answer/api/v1/user/logout | ui/src/services/common.ts:139 | internal/controller/user_controller.go::UserController.UserLogout |
| github.com/apache/answer | POST | /answer/api/v1/user/email/verification/send | ui/src/services/common.ts:148 | internal/controller/user_controller.go::UserController.UserVerifyEmailSend |
| github.com/apache/answer | GET | /answer/api/v1/user/info | ui/src/services/common.ts:158 | internal/controller/user_controller.go::UserController.GetUserInfoByUserID |
| github.com/apache/answer | PUT | /answer/api/v1/user/info | ui/src/services/common.ts:162 | internal/controller/user_controller.go::UserController.UserUpdateInfo |
| github.com/apache/answer | PUT | /answer/api/v1/user/password | ui/src/services/common.ts:166 | internal/controller/user_controller.go::UserController.UserModifyPassWord |
| github.com/apache/answer | POST | /answer/api/v1/user/password/reset | ui/src/services/common.ts:170 | internal/controller/user_controller.go::UserController.RetrievePassWord |
| github.com/apache/answer | POST | /answer/api/v1/user/password/replacement | ui/src/services/common.ts:174 | internal/controller/user_controller.go::UserController.UseRePassWord |
| github.com/apache/answer | POST | /answer/api/v1/user/email/verification | ui/src/services/common.ts:178 | internal/controller/user_controller.go::UserController.UserVerifyEmail |
| github.com/apache/answer | POST | /answer/api/v1/file | ui/src/services/common.ts:30 | internal/controller/upload_controller.go::UploadController.UploadFile |
| github.com/apache/answer | GET | /answer/api/v1/question/similar | ui/src/services/common.ts:34 | internal/controller/question_controller.go::QuestionController.GetSimilarQuestions |
| github.com/apache/answer | GET | /answer/api/v1/tags/page | ui/src/services/common.ts:38 | internal/controller/tag_controller.go::TagController.GetTagWithPage |
| github.com/apache/answer | GET | /answer/api/v1/comment/page | ui/src/services/common.ts:69 | internal/controller/comment_controller.go::CommentController.GetCommentWithPage |
| github.com/apache/answer | POST | /answer/api/v1/comment | ui/src/services/common.ts:88 | internal/controller/comment_controller.go::CommentController.AddComment |
| github.com/apache/answer | PUT | /answer/api/v1/meta/reaction | ui/src/services/common.ts:92 | internal/controller/meta_controller.go::MetaController.AddOrUpdateReaction |
| github.com/apache/answer | POST | /answer/api/v1/question | ui/src/services/common.ts:195 | internal/controller/question_controller.go::QuestionController.AddQuestion |
| github.com/apache/answer | PUT | /answer/api/v1/question | ui/src/services/common.ts:117 | internal/controller/question_controller.go::QuestionController.UpdateQuestion |
| github.com/apache/answer | DELETE | /answer/api/v1/question | ui/src/services/common.ts:292 | internal/controller/question_controller.go::QuestionController.RemoveQuestion |
| github.com/apache/answer | GET | /answer/api/v1/question/info | ui/src/services/common.ts:200 | internal/controller/question_controller.go::QuestionController.GetQuestion |
| github.com/apache/answer | GET | /answer/api/v1/question/page | ui/src/services/client/question.ts:27 | internal/controller/question_controller.go::QuestionController.QuestionPage |
| github.com/apache/answer | GET | /answer/api/v1/answer/page | ui/src/services/common.ts:224 | internal/controller/answer_controller.go::AnswerController.AnswerList |
| github.com/apache/answer | POST | /answer/api/v1/answer | ui/src/services/common.ts:229 | internal/controller/answer_controller.go::AnswerController.AddAnswer |
| github.com/apache/answer | POST | /answer/api/v1/answer/acceptance | ui/src/services/common.ts:261 | internal/controller/answer_controller.go::AnswerController.AcceptAnswer |
| github.com/apache/answer | POST | /answer/api/v1/collection/switch | ui/src/services/common.ts:237 | internal/controller/collection_controller.go::CollectionController.CollectionSwitch |
| github.com/apache/answer | POST | /answer/api/v1/vote/up | ui/src/services/common.ts:244 | internal/controller/vote_controller.go::VoteController.VoteUp |
| github.com/apache/answer | POST | /answer/api/v1/vote/down | ui/src/services/common.ts:244 | internal/controller/vote_controller.go::VoteController.VoteDown |
| github.com/apache/answer | POST | /answer/api/v1/follow | ui/src/services/common.ts:252 | internal/controller/follow_controller.go::FollowController.Follow |
| github.com/apache/answer | POST | /answer/api/v1/report | ui/src/services/common.ts:284 | internal/controller/report_controller.go::ReportController.AddReport |
| github.com/apache/answer | GET | /answer/api/v1/siteinfo | ui/src/services/common.ts:320 | internal/controller/siteinfo_controller.go::SiteInfoController.GetSiteInfo |
| github.com/apache/answer | PUT | /answer/api/v1/user/notification/unsubscribe | ui/src/services/common.ts:328 | internal/controller/user_controller.go::UserController.UserUnsubscribeNotification |
| github.com/apache/answer | GET | /answer/api/v1/search | ui/src/services/client/search.ts:24 | internal/controller/search_controller.go::SearchController.Search |
| github.com/apache/answer | GET | /answer/api/v1/badges | ui/src/services/client/badges.ts:27 | internal/controller/badge_controller.go::BadgeController.GetBadgeList |
| github.com/apache/answer | GET | /answer/api/v1/notification/page | ui/src/services/client/notification.ts:28 | internal/controller/notification_controller.go::NotificationController.GetList |
| github.com/apache/answer | GET | /answer/api/v1/notification/status | ui/src/services/client/notification.ts:52 | internal/controller/notification_controller.go::NotificationController.GetRedDot |
| github.com/apache/answer | PUT | /answer/api/v1/report/review | ui/src/services/client/review.ts:40 | internal/controller/report_controller.go::ReportController.ReviewReport |
| github.com/apache/answer | PUT | /answer/api/v1/review/pending/post | ui/src/services/client/review.ts:53 | internal/controller/review_controller.go::ReviewController.UpdateReview |
| github.com/apache/answer | PUT | /answer/api/v1/revisions/audit | ui/src/services/client/revision.ts:30 | internal/controller/revision_controller.go::RevisionController.RevisionAudit |
| github.com/apache/answer | POST | /answer/api/v1/chat/completions | ui/src/pages/AiAssistant/index.tsx:154 | internal/controller/ai_controller.go::AIController.ChatCompletions |
| github.com/apache/answer | GET | /answer/api/v1/ai/conversation/page | ui/src/services/client/ai.ts:27 | internal/controller/ai_conversation_controller.go::AIConversationController.GetConversationList |
| github.com/apache/answer | POST | /answer/api/v1/ai/conversation/vote | ui/src/services/client/ai.ts:39 | internal/controller/ai_conversation_controller.go::AIConversationController.VoteRecord |
| github.com/apache/answer | POST | /answer/api/v1/connector/binding/email | ui/src/services/client/Oauth.ts:26 | internal/controller/connector_controller.go::ConnectorController.ExternalLoginBindingUserSendEmail |
| github.com/apache/answer | GET | /answer/api/v1/user-center/agent | ui/src/services/user-center/index.ts:69 | internal/controller/plugin_user_center_controller.go::UserCenterController.UserCenterAgent |
| github.com/apache/answer | GET | /answer/admin/api/dashboard | ui/src/services/admin/dashboard.ts:26 | internal/controller/dashboard_controller.go::DashboardController.DashboardInfo |
| github.com/apache/answer | PUT | /answer/admin/api/setting/smtp | ui/src/services/admin/settings.ts:108 | internal/controller_admin/siteinfo_controller.go::SiteInfoController.UpdateSMTPConfig |
| github.com/apache/answer | POST | /answer/admin/api/ai-models | ui/src/services/admin/ai.ts:45 | internal/controller_admin/siteinfo_controller.go::SiteInfoController.RequestAIModels |
| github.com/apache/answer | PUT | /answer/admin/api/ai-config | ui/src/services/admin/ai.ts:49 | internal/controller_admin/siteinfo_controller.go::SiteInfoController.UpdateAIConfig |
| github.com/apache/answer | POST | /answer/admin/api/api-key | ui/src/services/admin/apikeys.ts:40 | internal/controller_admin/e_api_key_controller.go::AdminAPIKeyController.AddAPIKey |
| github.com/apache/answer | PUT | /answer/admin/api/mcp-config | ui/src/services/admin/mcp.ts:34 | internal/controller_admin/siteinfo_controller.go::SiteInfoController.UpdateMCPConfig |
| github.com/apache/answer | PUT | /answer/admin/api/plugin/status | ui/src/services/admin/plugins.ts:63 | internal/controller_admin/plugin_controller.go::PluginController.UpdatePluginStatus |
| github.com/apache/answer | POST | /installation/db/check | ui/src/services/install/index.ts:27 | internal/install/install_controller.go::CheckDatabase |
| github.com/apache/answer | POST | /installation/init | ui/src/services/install/index.ts:31 | internal/install/install_controller.go::InitEnvironment |
| github.com/apache/answer | POST | /installation/base-info | ui/src/services/install/index.ts:35 | internal/install/install_controller.go::InitBaseInfo |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| sqlite | XORM connection to default embedded SQLite database | internal/base/data/data.go:69 |
| mysql | XORM connection to optional external MySQL database | internal/base/data/data.go:69 |
| postgresql | XORM connection to optional external PostgreSQL database | internal/base/data/data.go:69 |
| smtp | Send HTML verification, password reset, and notification emails via gomail | internal/service/export/email_service.go:152 |
| openai | Stream LLM chat completions via go-openai client | internal/controller/ai_controller.go:503 |
| openai | List available models from configured OpenAI-compatible AI provider | internal/service/siteinfo/siteinfo_service.go:740 |
| openai | Generate vector embeddings via OpenAI-compatible client | plugin/vector_search.go:166 |
| geminiai | List or query models when Gemini AI provider is configured | internal/service/siteinfo/siteinfo_service.go:740 |
| anthropic | List or query models when Anthropic provider is configured | internal/service/siteinfo/siteinfo_service.go:740 |
| gravatar | Compute Gravatar avatar URLs from hashed user email addresses | pkg/gravatar/gravatar.go:31 |
| apache-answer-release | Fetch latest Apache Answer release version from answer.apache.org/data/latest.json | internal/service/dashboard/dashboard_service.go:267 |
| external-oauth | Redirect user to pluggable external OAuth/OIDC provider | internal/controller/connector_controller.go:133 |
| github | Publish GoReleaser cross-platform binary archives to GitHub Releases | .github/workflows/build-binary-for-release.yml:54 |
| docker-hub | Push multi-arch apache/answer container images via docker buildx | .github/workflows/build-image-for-release.yml:59 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| db/user | SQL table (XORM) | internal/entity/user_entity.go:76 | entità | internal/repo/user/user_repo.go::userRepo, internal/repo/user/user_backyard_repo.go::userAdminRepo | internal/repo/user/user_repo.go::userRepo, internal/repo/user/user_backyard_repo.go::userAdminRepo |
| db/user_external_login | SQL table (XORM) | internal/entity/user_external_login_entity.go:36 | entità | internal/repo/user_external_login/user_external_login_repo.go::userExternalLoginRepo | internal/repo/user_external_login/user_external_login_repo.go::userExternalLoginRepo |
| db/user_role_rel | SQL table (XORM) | internal/entity/user_role_rel_entity.go:34 | entità | internal/repo/role/user_role_rel_repo.go::userRoleRelRepo | internal/repo/role/user_role_rel_repo.go::userRoleRelRepo |
| db/role | SQL table (XORM) | internal/entity/role_entity.go:34 | entità | internal/migrations/init.go | internal/repo/role/role_repo.go::roleRepo |
| db/power | SQL table (XORM) | internal/entity/power_entity.go:35 | entità | internal/migrations/init.go | internal/repo/role/power_repo.go::powerRepo |
| db/role_power_rel | SQL table (XORM) | internal/entity/role_power_rel_entity.go:34 | entità | internal/migrations/init.go | internal/repo/role/role_power_rel_repo.go::rolePowerRelRepo |
| db/question | SQL table (XORM) | internal/entity/question_entity.go:80 | entità | internal/repo/question/question_repo.go::questionRepo | internal/repo/question/question_repo.go::questionRepo, internal/repo/search_common/search_repo.go::searchRepo |
| db/question_link | SQL table (XORM) | internal/entity/question_link_entity.go:42 | entità | internal/repo/question/question_repo.go::questionRepo | internal/repo/question/question_repo.go::questionRepo |
| db/answer | SQL table (XORM) | internal/entity/answer_entity.go:77 | entità | internal/repo/answer/answer_repo.go::answerRepo | internal/repo/answer/answer_repo.go::answerRepo, internal/repo/search_common/search_repo.go::searchRepo |
| db/comment | SQL table (XORM) | internal/entity/comment_entity.go:53 | entità | internal/repo/comment/comment_repo.go::commentRepo | internal/repo/comment/comment_repo.go::commentRepo |
| db/tag | SQL table (XORM) | internal/entity/tag_entity.go:55 | entità | internal/repo/tag/tag_repo.go::tagRepo, internal/repo/tag_common/tag_common_repo.go::tagCommonRepo | internal/repo/tag/tag_repo.go::tagRepo, internal/repo/tag_common/tag_common_repo.go::tagCommonRepo |
| db/tag_rel | SQL table (XORM) | internal/entity/tag_rel_entity.go:41 | entità | internal/repo/tag/tag_rel_repo.go::tagRelRepo | internal/repo/tag/tag_rel_repo.go::tagRelRepo |
| db/activity | SQL table (XORM) | internal/entity/activity_entity.go:61 | entità | internal/repo/activity_common/activity_repo.go::ActivityRepo, internal/repo/activity/vote_repo.go::VoteRepo, internal/repo/activity/follow_repo.go::FollowRepo | internal/repo/activity/activity_repo.go::activityRepo, internal/repo/activity_common/vote.go::VoteRepo, internal/repo/rank/user_rank_repo.go::UserRankRepo |
| db/collection | SQL table (XORM) | internal/entity/collection_entity.go:41 | entità | internal/repo/collection/collection_repo.go::collectionRepo | internal/repo/collection/collection_repo.go::collectionRepo |
| db/collection_group | SQL table (XORM) | internal/entity/collection_group_entity.go:35 | entità | internal/repo/collection/collection_group_repo.go::collectionGroupRepo | internal/repo/collection/collection_group_repo.go::collectionGroupRepo |
| db/meta | SQL table (XORM) | internal/entity/meta_entity.go:43 | entità | internal/repo/meta/meta_repo.go::metaRepo | internal/repo/meta/meta_repo.go::metaRepo |
| db/review | SQL table (XORM) | internal/entity/review_entity.go:45 | entità | internal/repo/review/review_repo.go::reviewRepo | internal/repo/review/review_repo.go::reviewRepo |
| db/report | SQL table (XORM) | internal/entity/report_entity.go:56 | entità | internal/repo/report/report_repo.go::reportRepo | internal/repo/report/report_repo.go::reportRepo |
| db/revision | SQL table (XORM) | internal/entity/revision_entity.go:53 | entità | internal/repo/revision/revision_repo.go::revisionRepo | internal/repo/revision/revision_repo.go::revisionRepo |
| db/notification | SQL table (XORM) | internal/entity/notification_entity.go:39 | entità | internal/repo/notification/notification_repo.go::notificationRepo | internal/repo/notification/notification_repo.go::notificationRepo |
| db/user_notification_config | SQL table (XORM) | internal/entity/user_notification_config_entity.go:36 | entità | internal/repo/user_notification_config/user_notification_config_repo.go::userNotificationConfigRepo | internal/repo/user_notification_config/user_notification_config_repo.go::userNotificationConfigRepo |
| db/badge | SQL table (XORM) | internal/entity/badge_entity.go:62 | entità | internal/repo/badge/badge_repo.go::badgeRepo | internal/repo/badge/badge_repo.go::badgeRepo |
| db/badge_award | SQL table (XORM) | internal/entity/badge_award_entity.go:44 | entità | internal/repo/badge_award/badge_award_repo.go::badgeAwardRepo | internal/repo/badge_award/badge_award_repo.go::badgeAwardRepo |
| db/badge_group | SQL table (XORM) | internal/entity/badge_group_entity.go:33 | entità | internal/migrations/init.go | internal/repo/badge_group/badge_group_repo.go::badgeGroupRepo |
| db/ai_conversation | SQL table (XORM) | internal/entity/ai_conversation.go:35 | entità | internal/repo/ai_conversation/ai_conversation_repo.go::aiConversationRepo | internal/repo/ai_conversation/ai_conversation_repo.go::aiConversationRepo |
| db/ai_conversation_record | SQL table (XORM) | internal/entity/ai_conversation_record.go:39 | entità | internal/repo/ai_conversation/ai_conversation_repo.go::aiConversationRepo | internal/repo/ai_conversation/ai_conversation_repo.go::aiConversationRepo |
| db/site_info | SQL table (XORM) | internal/entity/site_info.go:35 | entità | internal/repo/site_info/siteinfo_repo.go::siteInfoRepo | internal/repo/site_info/siteinfo_repo.go::siteInfoRepo |
| db/config | SQL table (XORM) | internal/entity/config_entity.go:38 | entità | internal/repo/config/config_repo.go::configRepo | internal/repo/config/config_repo.go::configRepo, internal/repo/reason/reason_repo.go::reasonRepo |
| db/api_key | SQL table (XORM) | internal/entity/api_key_entity.go:40 | entità | internal/repo/api_key/api_key_repo.go::apiKeyRepo | internal/repo/api_key/api_key_repo.go::apiKeyRepo |
| db/plugin_config | SQL table (XORM) | internal/entity/plugin_config_entity.go:30 | entità | internal/repo/plugin_config/plugin_config_repo.go::pluginConfigRepo | internal/repo/plugin_config/plugin_config_repo.go::pluginConfigRepo |
| db/plugin_user_config | SQL table (XORM) | internal/entity/plugin_user_config_entity.go:31 | entità | internal/repo/plugin_config/plugin_user_config_repo.go::pluginUserConfigRepo | internal/repo/plugin_config/plugin_user_config_repo.go::pluginUserConfigRepo |
| db/plugin_kv_storage | SQL table (XORM) | internal/entity/plugin_kv_storage_entity.go:30 | entità | plugin/kv_storage.go | plugin/kv_storage.go |
| db/file_record | SQL table (XORM) | internal/entity/file_record_entity.go:43 | entità | internal/repo/file_record/file_record_repo.go::fileRecordRepo | internal/repo/file_record/file_record_repo.go::fileRecordRepo |
| db/uniqid | SQL table (XORM) | internal/entity/uniqid_entity.go:29 | entità | internal/repo/unique/uniqid_repo.go::uniqueIDRepo | internal/repo/unique/uniqid_repo.go::uniqueIDRepo |
| db/version | SQL table (XORM) | internal/entity/version_entity.go:29 | entità | internal/migrations/migrations.go | internal/migrations/migrations.go |
| cache/user_token | in-memory/file cache key | internal/repo/auth/auth.go:50 | entità | internal/repo/auth/auth.go::authRepo.SetUserCacheInfo | internal/repo/auth/auth.go::authRepo.GetUserCacheInfo |
| cache/email_code | in-memory/file cache key | internal/repo/export/email_repo.go:36 | entità | internal/repo/export/email_repo.go::emailRepo | internal/repo/export/email_repo.go::emailRepo |
| fs/uploads | local uploads directory | configs/config.yaml:35 | filesystem | internal/service/uploader/upload.go::uploaderService.UploadPostFile, internal/service/file_record/file_record_service.go::FileRecordService.PurgeDeletedFiles | internal/router/static_router.go::StaticRouter.RegisterStaticRouter |
| fs/cache_db | serialized cache file | configs/config.yaml:26 | filesystem | internal/base/data/data.go::NewCache | internal/base/data/data.go::NewCache |
| fs/config_yaml | runtime YAML configuration | configs/config.yaml:18 | filesystem | internal/base/conf/conf.go::RewriteConfig | internal/base/conf/conf.go::ReadConfig |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| .env.example:35, cmd/main.go:60 | LOG_LEVEL | cmd/main.go:60 |
| .env.example:36, cmd/main.go:62 | LOG_PATH | cmd/main.go:62 |
| .env.example:32, internal/base/conf/conf.go:59 | SITE_ADDR | internal/base/conf/conf.go:59 |
| .env.example:28, internal/base/conf/conf.go:57 | SWAGGER_HOST | internal/base/conf/conf.go:57 |
| .env.example:29, internal/base/conf/conf.go:58 | SWAGGER_ADDRESS_PORT | internal/base/conf/conf.go:58 |
| .env.example:2, internal/install/install_main.go:38 | INSTALL_PORT | internal/install/install_main.go:38 |
| .env.example:3, internal/install/install_from_env.go:66 | AUTO_INSTALL | internal/install/install_from_env.go:66 |
| .env.example:6, internal/install/install_from_env.go:67 | DB_TYPE | internal/install/install_from_env.go:67 |
| .env.example:7, internal/install/install_from_env.go:68 | DB_USERNAME | internal/install/install_from_env.go:68 |
| .env.example:8, internal/install/install_from_env.go:69 | DB_PASSWORD | internal/install/install_from_env.go:69 |
| .env.example:9, internal/install/install_from_env.go:70 | DB_HOST | internal/install/install_from_env.go:70 |
| .env.example:10, internal/install/install_from_env.go:71 | DB_NAME | internal/install/install_from_env.go:71 |
| .env.example:11, internal/install/install_from_env.go:72 | DB_FILE | internal/install/install_from_env.go:72 |
| .env.example:20, internal/install/install_from_env.go:77 | ADMIN_NAME | internal/install/install_from_env.go:77 |
| .env.example:21, internal/install/install_from_env.go:78 | ADMIN_PASSWORD | internal/install/install_from_env.go:78 |
| .env.example:22, internal/install/install_from_env.go:79 | ADMIN_EMAIL | internal/install/install_from_env.go:79 |
| internal/router/ui.go:74 | ANSWER_STATIC_PATH | internal/router/ui.go:74 |
| internal/base/server/http.go:67 | ANSWER_TEMPLATE_PATH | internal/base/server/http.go:67 |
| internal/base/middleware/visit_img_auth.go:34 | SKIP_FILE_ACCESS_VERIFY | internal/base/middleware/visit_img_auth.go:34 |
| internal/service/export/email_service.go:149 | SKIP_SMTP_TLS_VERIFY | internal/service/export/email_service.go:149 |
| internal/cli/install.go:80 | SKIP_REPLACE_I18N | internal/cli/install.go:80 |
| Dockerfile:29, internal/cli/build.go:109 | ANSWER_MODULE | internal/cli/build.go:109 |
| internal/repo/repo_test/repo_main_test.go:74, plugin/plugin_test/plugin_main_test.go:75 | TEST_DB_DRIVER | internal/repo/repo_test/repo_main_test.go:74 |
| internal/service/notification/new_question_email_worker.go:39 | NEW_QUESTION_NOTIFICATION_EMAIL_QUEUE_SIZE | internal/service/notification/new_question_email_worker.go:83 |
| internal/service/notification/new_question_notification_interval.go:32 | NEW_QUESTION_NOTIFICATION_EMAIL_SEND_INTERVAL_SECONDS | internal/service/notification/new_question_notification_interval.go:41 |
| ui/vite.config.mts:111, ui/src/utils/request.ts:39 | REACT_APP_API_URL | ui/vite.config.mts:111, ui/src/utils/request.ts:39 |
| ui/vite.config.mts:47 | REACT_APP_PUBLIC_URL | ui/vite.config.mts:47 |
| ui/src/App.tsx:34, ui/src/router/alias.ts:20 | REACT_APP_BASE_URL | ui/src/App.tsx:34, ui/src/router/alias.ts:20 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | needs | in_daodan | env | note | targets | shell | surface | port | port_in | before | configured_in | also_in | runner | scope | evidence | whole_system |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | github.com/apache/answer |  |  | . | go, mod, tidy | ci | dichiarato | .github/workflows/lint.yml:49 | run: go mod tidy | Tidies Go module requirements and checksums in CI before linting. | `{"files": [{"name": "go.mod", "at": "go.mod:18"}], "tools": [{"name": "go", "at": ".github/workflows/lint.yml:45"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/apache/answer |  |  | . | make, generate | project | dichiarato | Makefile:32 | generate: | Installs swag, wire, and mockgen and runs go generate ./... and go mod tidy to regenerate Swagger docs, Wire DI wiring, and test mocks. | `{"files": [{"name": "go.mod", "at": "go.mod:18"}], "tools": [{"name": "go", "at": "Makefile:11"}, {"name": "make", "at": "Makefile:1"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/apache/answer |  | Makefile:32 | . | go, generate, ./... | project | dichiarato | Makefile:39 | $(GO) generate ./... | Executes go:generate directives for Swagger docs, Wire DI (cmd/wire_gen.go), and gomock mocks. | `{"env": [{"name": "CGO_ENABLED", "at": "Makefile:8"}, {"name": "GO111MODULE", "at": "Makefile:8"}], "tools": [{"name": "swag", "at": "Makefile:36"}, {"name": "wire", "at": "Makefile:37"}, {"name": "mockgen", "at": "Makefile:38"}]}` | not measured | `{"CGO_ENABLED": "0", "GO111MODULE": "on"}` |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/apache/answer |  |  | . | swag, init, --generalInfo, ./cmd/answer/main.go | project | dichiarato | script/gen-api.sh:20 | swag init --generalInfo ./cmd/answer/main.go | Regenerates OpenAPI/Swagger Go and JSON/YAML documentation from controller annotations. | `{"tools": [{"name": "swag", "at": "script/gen-api.sh:20"}]}` | not measured |  | script/gen-api.sh:19 runs `cd ../` before invoking swag so ./cmd/answer/main.go resolves from the repository root. |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/apache/answer |  |  | . | make, install-ui-packages | ci | dichiarato | .github/workflows/build-binary-for-release.yml:42 | run: make install-ui-packages ui | Enables Corepack and activates pnpm 9.7.0 in CI before building the frontend. | `{"tools": [{"name": "node", "at": ".github/workflows/build-binary-for-release.yml:39"}, {"name": "corepack", "at": "Makefile:56"}]}` | not measured |  |  | answer-static |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/apache/answer |  |  | . | make, install-ui-packages | project | dichiarato | Makefile:55 | install-ui-packages: | Enables Corepack and activates pnpm@9.7.0 for the UI workspace. | `{"tools": [{"name": "corepack", "at": "Makefile:56"}]}` | not measured |  |  | answer-static |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/apache/answer |  |  | . | go, install, github.com/goreleaser/goreleaser/v2@latest | ci | dichiarato | .github/workflows/build-binary-for-release.yml:50 | run: go install github.com/goreleaser/goreleaser/v2@latest | Installs GoReleaser v2 in the release workflow. | `{"tools": [{"name": "go", "at": ".github/workflows/build-binary-for-release.yml:47"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/apache/answer |  |  | . | apk, --no-cache, add, build-base, git, bash, nodejs, npm, &&, npm, install, -g, pnpm@9.7.0 | project | dichiarato | Dockerfile:37 | apk --no-cache add build-base git bash nodejs npm && npm install -g pnpm@9.7.0 | Installs build toolchain, Node.js, and pnpm 9.7.0 inside the Docker builder image. | `{"tools": [{"name": "apk", "at": "Dockerfile:37"}]}` | not measured |  | Runs in Dockerfile builder stage WORKDIR ${BUILD_DIR}. | github.com/apache/answer, answer-static | yes |  |  |  |  |  |  |  |  |  |  |
| starts | github.com/apache/answer | Installation wizard |  | . | /usr/bin/answer, init | project | dichiarato | script/entrypoint.sh:19 | /usr/bin/answer init | Starts the installation web server (/install) on INSTALL_PORT (default 80) when unconfigured, or runs headless AUTO_INSTALL and exits if already initialized. | `{"env": [{"name": "INSTALL_PORT", "at": "internal/install/install_main.go:38"}, {"name": "AUTO_INSTALL", "at": "internal/install/install_from_env.go:66"}]}` | not measured |  | Also initializes /data folders and config.yaml; exits immediately when config and DB tables already exist. |  |  | web | 80 | internal/install/install_main.go:56 |  |  |  |  |  |  |  |
| prepares | github.com/apache/answer |  |  | . | /usr/bin/answer, upgrade | project | dichiarato | script/entrypoint.sh:20 | /usr/bin/answer upgrade | Refreshes i18n bundles and applies pending XORM database schema migrations before server startup. | `{"files": [{"name": "configs/config.yaml", "at": "cmd/command.go:152"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/apache/answer |  |  | . | make, build | project | dichiarato | Makefile:22 | build: generate | Runs code generation and compiles the static Go answer binary from ./cmd/answer with embedded UI assets. | `{"env": [{"name": "CGO_ENABLED", "at": "Makefile:8"}, {"name": "GO111MODULE", "at": "Makefile:8"}], "tools": [{"name": "go", "at": "Makefile:11"}, {"name": "make", "at": "Makefile:1"}]}` | not measured |  |  |  |  |  |  |  | `[{"root": ".", "argv": ["make", "generate"], "declared_in": "Makefile:32"}]` |  |  |  |  |  |  |
| builds | github.com/apache/answer |  |  | . | make, clean, build | project | dichiarato | Dockerfile:38 | && make clean build | Cleans previous outputs and builds the answer binary inside the Docker builder image. | `{"env": [{"name": "GOPROXY", "at": "Dockerfile:21"}, {"name": "TAGS", "at": "Dockerfile:32"}, {"name": "CGO_EXTRA_CFLAGS", "at": "Dockerfile:33"}], "tools": [{"name": "go", "at": "Dockerfile:18"}, {"name": "make", "at": "Dockerfile:38"}]}` | not measured |  | Runs inside Dockerfile WORKDIR ${BUILD_DIR}. |  |  |  |  |  | `[{"root": ".", "argv": ["apk", "--no-cache", "add", "build-base", "git", "bash", "nodejs", "npm", "&&", "npm", "install", "-g", "pnpm@9.7.0"], "declared_in": "Dockerfile:37"}]` |  |  |  |  |  |  |
| builds | github.com/apache/answer |  |  | . | make, universal | project | dichiarato | Makefile:26 | universal: generate | Cross-compiles amd64 and arm64 macOS binaries and merges them into a universal binary with lipo. | `{"tools": [{"name": "go", "at": "Makefile:11"}, {"name": "lipo", "at": "Makefile:29"}]}` | not measured |  |  |  |  |  |  |  | `[{"root": ".", "argv": ["make", "generate"], "declared_in": "Makefile:32"}]` |  |  |  |  |  |  |
| builds | github.com/apache/answer |  |  | . | /bin/bash, -c, script/build_plugin.sh | project | dichiarato | Dockerfile:41 | RUN ["/bin/bash","-c","script/build_plugin.sh"] | Rebuilds the answer binary with every plugin listed in script/plugin_list during Docker image creation. | `{"env": [{"name": "ANSWER_MODULE", "at": "Dockerfile:29"}], "files": [{"name": "script/plugin_list", "at": "script/build_plugin.sh:21"}]}` | not measured |  | Runs inside Dockerfile WORKDIR ${BUILD_DIR}. |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/apache/answer |  | Dockerfile:41 | . | ./answer, build, --with, $repo | project | dichiarato | script/build_plugin.sh:28 | cmd="./answer build " | Invokes the answer CLI plugin builder to compile a custom binary bundling external Go/UI plugins. | `{"env": [{"name": "ANSWER_MODULE", "at": "internal/cli/build.go:109"}], "files": [{"name": "script/plugin_list", "at": "script/build_plugin.sh:21"}]}` | not measured |  |  |  | yes |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/apache/answer |  |  | . | make, ui | ci | dichiarato | .github/workflows/build-binary-for-release.yml:42 | run: make install-ui-packages ui | Installs UI packages and compiles the React SPA into ui/build for Go embedding in the release workflow. | `{"tools": [{"name": "node", "at": ".github/workflows/build-binary-for-release.yml:39"}, {"name": "pnpm", "at": "Makefile:57"}]}` | not measured |  |  |  |  |  |  |  | `[{"root": ".", "argv": ["make", "install-ui-packages"], "declared_in": ".github/workflows/build-binary-for-release.yml:42"}]` |  |  |  |  |  |  |
| builds | github.com/apache/answer |  |  | . | make, ui | project | dichiarato | Makefile:59 | ui: | Runs pnpm pre-install and pnpm build in ui/ to populate ui/build for go:embed. | `{"tools": [{"name": "pnpm", "at": "Makefile:60"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/apache/answer |  |  | . | goreleaser, release, --clean, --skip=validate | ci | dichiarato | .github/workflows/build-binary-for-release.yml:54 | goreleaser" release --clean --skip=validate | Cross-compiles Linux, macOS, and Windows binaries and publishes draft release archives via GoReleaser. | `{"env": [{"name": "GITHUB_TOKEN", "at": ".github/workflows/build-binary-for-release.yml:56"}], "tools": [{"name": "go", "at": ".github/workflows/build-binary-for-release.yml:47"}, {"name": "goreleaser", "at": ".github/workflows/build-binary-for-release.yml:50"}]}` | not measured |  |  |  | yes |  |  |  | `[{"root": ".", "argv": ["make", "install-ui-packages", "ui"], "declared_in": ".github/workflows/build-binary-for-release.yml:42"}, {"root": ".", "argv": ["go", "install", "github.com/goreleaser/goreleaser/v2@latest"], "declared_in": ".github/workflows/build-binary-for-release.yml:50"}]` | .goreleaser.yaml:33 |  |  |  |  |  |
| builds | github.com/apache/answer |  |  | . | docker, buildx, build, --file, ./Dockerfile, --platform, linux/amd64,linux/arm64, --push, --tag, apache/answer:${IMAGE_TAG#v}, . | ci | dichiarato | .github/workflows/build-image-for-release.yml:55 | docker buildx build \ | Builds and pushes multi-architecture (linux/amd64, linux/arm64) apache/answer Docker images to Docker Hub. | `{"env": [{"name": "IMAGE_TAG", "at": ".github/workflows/build-image-for-release.yml:52"}, {"name": "DOCKERHUB_USER", "at": ".github/workflows/build-image-for-release.yml:48"}, {"name": "DOCKERHUB_TOKEN", "at": ".github/workflows/build-image-for-release.yml:48"}], "files": [{"name": "Dockerfile", "at": "Dockerfile:18"}], "tools": [{"name": "docker", "at": ".github/workflows/build-image-for-release.yml:44"}]}` | not measured |  |  |  | yes |  |  |  |  |  | .github/workflows/build-image-for-test.yml:44, .github/workflows/build-image-for-latest-release.yml:54, .github/workflows/build-image-for-manual.yml:52 |  |  |  |  |
| tests | github.com/apache/answer |  |  | . | make, test | project | dichiarato | Makefile:47 | test: | Runs the repository integration test suite (./internal/repo/repo_test) against SQLite by default or MySQL/PostgreSQL via dockertest. | `{"env": [{"name": "TEST_DB_DRIVER", "at": "internal/repo/repo_test/repo_main_test.go:74"}], "tools": [{"name": "go", "at": "Makefile:11"}]}` | not measured |  |  |  |  |  |  |  |  |  |  | go test | integration |  |  |
| tests | github.com/apache/answer |  | Makefile:47 | . | go, test, ./internal/repo/repo_test | project | dichiarato | Makefile:48 | $(GO) test ./internal/repo/repo_test | Executes XORM repository integration tests using SQLite (default) or Dockerized MySQL/PostgreSQL when TEST_DB_DRIVER is set. | `{"env": [{"name": "CGO_ENABLED", "at": "Makefile:8"}, {"name": "GO111MODULE", "at": "Makefile:8"}, {"name": "TEST_DB_DRIVER", "at": "internal/repo/repo_test/repo_main_test.go:74"}], "tools": [{"name": "go", "at": "Makefile:11"}]}` | not measured | `{"CGO_ENABLED": "0", "GO111MODULE": "on"}` |  |  |  |  |  |  |  |  |  | go test | integration |  |  |
| tests | github.com/apache/answer |  |  | . | go, test, ./... | convention | dichiarato | go.mod:18 | module github.com/apache/answer | Runs all 57 Go unit and integration test files across internal/, pkg/, and plugin/. | `{"env": [{"name": "TEST_DB_DRIVER", "at": "internal/repo/repo_test/repo_main_test.go:74"}], "tools": [{"name": "go", "at": "go.mod:20"}]}` | not measured |  |  |  |  |  |  |  |  |  |  | go test | unit | internal/controller/mcp_controller_test.go |  |
| starts | github.com/apache/answer | Web UI |  | . | /usr/bin/answer, run, -C, /data/ | project | dichiarato | script/entrypoint.sh:21 | /usr/bin/answer run -C /data/ | Starts the combined Apache Answer HTTP server (REST API, MCP server, SSR templates, and embedded Web UI) reading configuration and data from /data/. | `{"env": [{"name": "SITE_ADDR", "at": "internal/base/conf/conf.go:59"}, {"name": "LOG_LEVEL", "at": "cmd/main.go:60"}, {"name": "LOG_PATH", "at": "cmd/main.go:62"}], "files": [{"name": "configs/config.yaml", "at": "configs/config.yaml:18"}]}` | not measured |  |  |  |  | web | 80 | configs/config.yaml:20 | `[{"root": ".", "argv": ["/usr/bin/answer", "init"], "declared_in": "script/entrypoint.sh:19"}, {"root": ".", "argv": ["/usr/bin/answer", "upgrade"], "declared_in": "script/entrypoint.sh:20"}]` |  |  |  |  |  |  |
| starts | github.com/apache/answer | Web UI |  | . | /entrypoint.sh | project | dichiarato | Dockerfile:74 | ENTRYPOINT ["/entrypoint.sh"] | Container entrypoint initializing, upgrading, and launching the Apache Answer server on port 80. | `{"env": [{"name": "TIMEZONE", "at": "Dockerfile:51"}], "files": [{"name": "script/entrypoint.sh", "at": "Dockerfile:69"}]}` | not measured |  | Runs in the Alpine runtime stage with /data volume mounted. |  |  | web | 80 | Dockerfile:73 |  |  |  |  |  |  |  |
| prepares | answer-static |  |  | ui | pnpm, pre-install | project | dichiarato | ui/package.json:10 | "pre-install": "node ./scripts/importPlugins.js && pnpm install && node ./scripts/preinstall.js " | Syncs external UI plugin workspace entries into package.json, installs pnpm dependencies, and verifies pnpm usage. | `{"files": [{"name": "ui/pnpm-lock.yaml", "at": "ui/pnpm-lock.yaml:1"}], "tools": [{"name": "node", "at": "ui/package.json:91"}, {"name": "pnpm", "at": "ui/package.json:89"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | answer-static |  | ui/package.json:10 | ui | pnpm, install | project | dichiarato | ui/package.json:10 | && pnpm install && | Installs frontend dependencies from ui/pnpm-lock.yaml and triggers the prepare lifecycle script. | `{"files": [{"name": "ui/pnpm-lock.yaml", "at": "ui/pnpm-lock.yaml:1"}], "tools": [{"name": "pnpm", "at": "ui/package.json:89"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | answer-static |  |  | ui | pnpm, build:packages | project | dichiarato | ui/package.json:11 | "prepare": "pnpm build:packages" | Builds any external UI plugin packages present under ui/src/plugins/*. | `{"tools": [{"name": "pnpm", "at": "ui/package.json:89"}]}` | not measured |  |  |  |  |  |  |  |  |  | ui/package.json:12 |  |  |  |  |
| builds | answer-static |  |  | ui | pnpm, build | project | dichiarato | ui/package.json:8 | "build": "node ./scripts/env.js && tsc --noEmit && vite build" | Generates ui/.env.production from configs/config.yaml, type-checks with tsc, and builds the Vite production bundle into ui/build. | `{"files": [{"name": "configs/config.yaml", "at": "ui/scripts/env.js:24"}], "env": [{"name": "REACT_APP_PUBLIC_URL", "at": "ui/vite.config.mts:47"}], "tools": [{"name": "node", "at": "ui/package.json:91"}, {"name": "pnpm", "at": "ui/package.json:89"}]}` | not measured |  |  |  |  |  |  |  | `[{"root": "ui", "argv": ["pnpm", "pre-install"], "declared_in": "ui/package.json:10"}]` |  |  |  |  |  |  |
| starts | answer-static | Web UI |  | ui | pnpm, start | project | dichiarato | ui/package.json:7 | "start": "vite" | Starts the Vite development server on port 3000 proxying /answer, /installation, and /custom.css to REACT_APP_API_URL. | `{"env": [{"name": "REACT_APP_API_URL", "at": "ui/vite.config.mts:111"}], "tools": [{"name": "node", "at": "ui/package.json:91"}, {"name": "pnpm", "at": "ui/package.json:89"}]}` | not measured |  |  |  |  | web | 3000 | ui/vite.config.mts:108 | `[{"root": "ui", "argv": ["pnpm", "pre-install"], "declared_in": "ui/package.json:10"}]` | ui/vite.config.mts:107 |  |  |  |  |  |
| starts | answer-static | Web UI |  | ui | pnpm, preview | project | dichiarato | ui/package.json:9 | "preview": "vite preview" | Serves the built ui/build production bundle locally via Vite preview. | `{"tools": [{"name": "node", "at": "ui/package.json:91"}, {"name": "pnpm", "at": "ui/package.json:89"}]}` | not measured |  |  |  |  | web |  |  | `[{"root": "ui", "argv": ["pnpm", "build"], "declared_in": "ui/package.json:8"}]` |  |  |  |  |  |  |
| starts |  | Web UI |  | . | docker, compose, up | project | dichiarato | docker-compose.yaml:19 | services: | Starts the containerized Apache Answer stack (backend server + embedded Web UI + persistent /data volume) exposed on host port 9080. | `{"tools": [{"name": "docker", "at": "docker-compose.yaml:21"}]}` | not measured |  |  |  |  | web | 9080 | docker-compose.yaml:23 |  |  |  |  |  |  | yes |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | surface | port | port_in | before | rests_on | needs | in_daodan | env | whole_system |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | github.com/apache/answer | Web UI | . | go, run, ./cmd/answer, run, -C, ./answer-data | proposal | proposto | Starts the Apache Answer Go server locally from source after initializing ./answer-data. | No local go run script is declared; cmd/answer/main.go runs the Cobra CLI where `init` prepares data/config and `run` starts the HTTP server on configs/config.yaml addr (overridable via SITE_ADDR). | web | 80 | configs/config.yaml:20 | `[{"root": ".", "argv": ["go", "run", "./cmd/answer", "init", "-C", "./answer-data"], "declared_in": null, "rests_on": ["cmd/answer/main.go:35", "cmd/command.go:115"]}]` | cmd/answer/main.go:35, cmd/command.go:104, configs/config.yaml:20, internal/base/conf/conf.go:59 | `{"env": [{"name": "SITE_ADDR", "at": "internal/base/conf/conf.go:59"}], "tools": [{"name": "go", "at": "go.mod:20"}]}` | not measured |  |  |
| debug | github.com/apache/answer |  | . | dlv, debug, ./cmd/answer, --, run, -C, ./answer-data | proposal | proposto | Launches the Go backend server under the Delve debugger. | No debugger configuration exists in .vscode/; Delve (dlv) is the standard Go debugger for attaching to ./cmd/answer. |  | 80 | configs/config.yaml:20 |  | cmd/answer/main.go:35, cmd/command.go:104, configs/config.yaml:20 | `{"tools": [{"name": "dlv", "at": "go.mod:20"}]}` | not measured |  |  |
| debug | answer-static | Web UI | ui | pnpm, start | proposal | proposto | Starts the Vite dev server with Node.js inspector debugging enabled. | No debug launcher is declared for the frontend; NODE_OPTIONS=--inspect enables the Node.js inspector for Vite. | web | 3000 | ui/vite.config.mts:108 |  | ui/package.json:7, ui/vite.config.mts:108 | `{"tools": [{"name": "node", "at": "ui/package.json:91"}, {"name": "pnpm", "at": "ui/package.json:89"}]}` | not measured | `{"NODE_OPTIONS": "--inspect"}` |  |
| starts |  | Web UI | ui | pnpm, start | proposal | proposto | Starts both the Go backend server from source and the Vite frontend dev server on port 3000 for full-stack local development. | docker-compose.yaml pulls the prebuilt image; for local source development, initialize and run the Go backend first and then start the Vite dev server which proxies API traffic via REACT_APP_API_URL. | web | 3000 | ui/vite.config.mts:108 | `[{"root": ".", "argv": ["go", "run", "./cmd/answer", "init", "-C", "./answer-data"], "declared_in": null, "rests_on": ["cmd/answer/main.go:35", "cmd/command.go:115"]}, {"root": ".", "argv": ["go", "run", "./cmd/answer", "run", "-C", "./answer-data"], "declared_in": null, "rests_on": ["cmd/answer/main.go:35", "cmd/command.go:104", "configs/config.yaml:20"]}, {"root": "ui", "argv": ["pnpm", "pre-install"], "declared_in": "ui/package.json:10"}]` | cmd/answer/main.go:35, cmd/command.go:104, ui/package.json:7, ui/vite.config.mts:108, ui/vite.config.mts:111 | `{"env": [{"name": "SITE_ADDR", "at": "internal/base/conf/conf.go:59"}, {"name": "REACT_APP_API_URL", "at": "ui/vite.config.mts:111"}], "tools": [{"name": "go", "at": "go.mod:20"}, {"name": "pnpm", "at": "ui/package.json:89"}]}` | not measured |  | yes |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| INSTALL_PORT | HTTP port listened on by the interactive installation server (defaults to 80). | no | github.com/apache/answer | starts, prepares | internal/install/install_main.go:38 | no | internal/install/install_main.go:56 | `[{"where": "template", "at": ".env.example:2", "how": "literal"}]` |  |
| AUTO_INSTALL | Enables non-interactive installation from environment variables when non-empty. | no | github.com/apache/answer | starts, prepares | internal/install/install_from_env.go:66 | no |  | `[{"where": "template", "at": ".env.example:3", "how": "literal"}]` | headless environment-driven installation |
| DB_TYPE | Database driver (sqlite3, mysql, postgres) used during AUTO_INSTALL. | no | github.com/apache/answer | prepares | internal/install/install_from_env.go:67 | no |  | `[{"where": "template", "at": ".env.example:6", "how": "empty"}]` | headless installation database selection |
| DB_USERNAME | Database username used during AUTO_INSTALL for MySQL or PostgreSQL. | no | github.com/apache/answer | prepares | internal/install/install_from_env.go:68 | no |  | `[{"where": "template", "at": ".env.example:7", "how": "empty"}]` | headless installation database credentials |
| DB_PASSWORD | Database password used during AUTO_INSTALL for MySQL or PostgreSQL. | yes | github.com/apache/answer | prepares | internal/install/install_from_env.go:69 | no |  | `[{"where": "template", "at": ".env.example:8", "how": "empty"}]` | headless installation database credentials |
| DB_HOST | Database host and port used during AUTO_INSTALL. | no | github.com/apache/answer | prepares | internal/install/install_from_env.go:70 | no |  | `[{"where": "template", "at": ".env.example:9", "how": "empty"}]` | headless installation external database |
| DB_NAME | Database name used during AUTO_INSTALL. | no | github.com/apache/answer | prepares | internal/install/install_from_env.go:71 | no |  | `[{"where": "template", "at": ".env.example:10", "how": "empty"}]` | headless installation external database |
| DB_FILE | SQLite file path used during AUTO_INSTALL. | no | github.com/apache/answer | prepares | internal/install/install_from_env.go:72 | no |  | `[{"where": "template", "at": ".env.example:11", "how": "empty"}]` | headless SQLite database path |
| LANGUAGE | Default site language code configured during AUTO_INSTALL. | no | github.com/apache/answer | prepares | internal/install/install_from_env.go:73 | no |  | `[{"where": "template", "at": ".env.example:14", "how": "literal"}]` | headless installation default language |
| SITE_NAME | Site display name configured during AUTO_INSTALL. | no | github.com/apache/answer | prepares | internal/install/install_from_env.go:74 | no |  | `[{"where": "template", "at": ".env.example:15", "how": "literal"}]` | headless installation site name |
| SITE_URL | Public base URL of the site configured during AUTO_INSTALL. | no | github.com/apache/answer | prepares | internal/install/install_from_env.go:75 | no |  | `[{"where": "template", "at": ".env.example:16", "how": "empty"}]` | headless installation site URL |
| CONTACT_EMAIL | Site contact email address configured during AUTO_INSTALL. | no | github.com/apache/answer | prepares | internal/install/install_from_env.go:76 | no |  | `[{"where": "template", "at": ".env.example:17", "how": "empty"}]` | headless installation contact email |
| ADMIN_NAME | Initial administrator display name created during AUTO_INSTALL. | no | github.com/apache/answer | prepares | internal/install/install_from_env.go:77 | no |  | `[{"where": "template", "at": ".env.example:20", "how": "empty"}]` | headless installation admin account |
| ADMIN_PASSWORD | Initial administrator password created during AUTO_INSTALL. | yes | github.com/apache/answer | prepares | internal/install/install_from_env.go:78 | no |  | `[{"where": "template", "at": ".env.example:21", "how": "empty"}]` | headless installation admin account |
| ADMIN_EMAIL | Initial administrator email address created during AUTO_INSTALL. | no | github.com/apache/answer | prepares | internal/install/install_from_env.go:79 | no |  | `[{"where": "template", "at": ".env.example:22", "how": "empty"}]` | headless installation admin account |
| EXTERNAL_CONTENT_DISPLAY | External media display policy set during AUTO_INSTALL. | no | github.com/apache/answer | prepares | internal/install/install_from_env.go:80 | no |  | `[{"where": "template", "at": ".env.example:25", "how": "literal"}]` | headless installation external media policy |
| SWAGGER_HOST | Overrides the Swagger UI host address from config.yaml. | no | github.com/apache/answer | starts | internal/base/conf/conf.go:57 | no | configs/config.yaml:32 | `[{"where": "template", "at": ".env.example:28", "how": "empty"}]` |  |
| SWAGGER_ADDRESS_PORT | Overrides the Swagger UI port suffix from config.yaml. | no | github.com/apache/answer | starts | internal/base/conf/conf.go:58 | no | configs/config.yaml:33 | `[{"where": "template", "at": ".env.example:29", "how": "empty"}]` |  |
| SITE_ADDR | Overrides the HTTP listen address (server.http.addr) from config.yaml. | no | github.com/apache/answer | starts | internal/base/conf/conf.go:59 | no | configs/config.yaml:20 | `[{"where": "template", "at": ".env.example:32", "how": "literal"}]` |  |
| LOG_LEVEL | Zap logger verbosity level for the answer binary. | no | github.com/apache/answer | starts, prepares | cmd/main.go:60 | no |  | `[{"where": "template", "at": ".env.example:35", "how": "literal"}]` |  |
| LOG_PATH | Directory path for Zap log output files. | no | github.com/apache/answer | starts, prepares | cmd/main.go:62 | no |  | `[{"where": "template", "at": ".env.example:36", "how": "empty"}]` |  |
| ANSWER_STATIC_PATH | Filesystem directory overriding embedded ui/build SPA assets. | no | github.com/apache/answer | starts | internal/router/ui.go:74 | no |  |  | serving external UI static directory instead of embedded assets |
| ANSWER_TEMPLATE_PATH | Glob path overriding embedded ui/template HTML files. | no | github.com/apache/answer | starts | internal/base/server/http.go:67 | no |  |  | serving external HTML SEO templates |
| SKIP_FILE_ACCESS_VERIFY | Disables visit token verification on uploaded media when non-empty. | no | github.com/apache/answer | starts | internal/base/middleware/visit_img_auth.go:34 | no |  |  | bypassing private-mode image visit token check |
| SKIP_SMTP_TLS_VERIFY | Sets InsecureSkipVerify on outgoing gomail SMTP connections when non-empty. | no | github.com/apache/answer | starts | internal/service/export/email_service.go:149 | no |  |  | skipping SMTP TLS certificate verification |
| SKIP_REPLACE_I18N | Prevents `answer init` / `answer upgrade` from overwriting existing /data/i18n YAML files. | no | github.com/apache/answer | prepares | internal/cli/install.go:80 | no |  |  | preserving customized i18n files on upgrade |
| ANSWER_MODULE | Local module path used by `answer build` to replace github.com/apache/answer in plugin builds. | no | github.com/apache/answer | builds | internal/cli/build.go:109 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:29", "how": "reference"}]` | local module replacement during plugin builds |
| TEST_DB_DRIVER | Selects SQLite (default), mysql, or postgres (via dockertest) for repository and plugin integration tests. | no | github.com/apache/answer | tests | internal/repo/repo_test/repo_main_test.go:74, plugin/plugin_test/plugin_main_test.go:75 | no | internal/repo/repo_test/repo_main_test.go:77 |  |  |
| NEW_QUESTION_NOTIFICATION_EMAIL_QUEUE_SIZE | Buffer size (default 1024, max 65536) of the async new-question email worker queue. | no | github.com/apache/answer | starts | internal/service/notification/new_question_email_worker.go:83 | no | internal/service/notification/new_question_email_worker.go:35 |  |  |
| NEW_QUESTION_NOTIFICATION_EMAIL_SEND_INTERVAL_SECONDS | Minimum delay in seconds (default 0, max 300) between outgoing new-question notification emails. | no | github.com/apache/answer | starts | internal/service/notification/new_question_notification_interval.go:41 | no | internal/service/notification/new_question_notification_interval.go:47 |  |  |
| REACT_APP_API_URL | Backend API target URL proxied by Vite in development and used as Axios baseURL in production. | no | answer-static | starts, builds | ui/vite.config.mts:111, ui/src/utils/request.ts:39 | no | configs/config.yaml:41 | `[{"where": "env file", "at": "ui/.env.development", "how": "literal"}, {"where": "env file", "at": "ui/.env.production", "how": "literal"}]` |  |
| REACT_APP_PUBLIC_URL | Public asset base URL passed to Vite base config (generated from configs/config.yaml ui.public_url). | no | answer-static | starts, builds | ui/vite.config.mts:47 | no | ui/vite.config.mts:47 | `[{"where": "env file", "at": "ui/.env.production", "how": "literal"}]` |  |
| REACT_APP_BASE_URL | React Router basename path prefix for sub-path deployments. | no | answer-static | starts, builds | ui/src/App.tsx:34, ui/src/router/alias.ts:20 | no | ui/src/router/alias.ts:20 | `[{"where": "env file", "at": "ui/.env.production", "how": "literal"}]` |  |
| REACT_APP_API_BASE_URL | Optional API base path prefix generated into ui/.env.production from configs/config.yaml ui.api_base_url. | no | answer-static | builds | ui/scripts/env.js:34 | no | configs/config.yaml:43 | `[{"where": "env file", "at": "ui/.env.production", "how": "literal"}]` |  |
| CGO_ENABLED | Disables CGO (0) for static Go builds and test runs. | no | github.com/apache/answer | builds, tests, prepares | Makefile:8, .goreleaser.yaml:24 | no | Makefile:8 | `[{"where": "script", "at": "Makefile:8", "how": "literal"}]` |  |
| GO111MODULE | Forces Go module mode (on) during Makefile and GoReleaser runs. | no | github.com/apache/answer | builds, tests, prepares | Makefile:8, .goreleaser.yaml:22 | no | Makefile:8 | `[{"where": "script", "at": "Makefile:8", "how": "literal"}]` |  |
| GOPROXY | Optional Go module proxy URL passed as Docker build arg or GoReleaser env. | no | github.com/apache/answer | builds | Dockerfile:21, .goreleaser.yaml:23 | no | .goreleaser.yaml:23 | `[{"where": "dockerfile", "at": "Dockerfile:21", "how": "empty"}]` |  |
| TAGS | Go build tags configured in the Docker builder stage. | no | github.com/apache/answer | builds | Dockerfile:32 | no | Dockerfile:31 | `[{"where": "dockerfile", "at": "Dockerfile:32", "how": "literal"}]` |  |
| CGO_EXTRA_CFLAGS | Optional extra C compiler flags build argument in Dockerfile. | no | github.com/apache/answer | builds | Dockerfile:33 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:33", "how": "empty"}]` |  |
| TIMEZONE | Container OS timezone configured in the Alpine runtime stage (default Asia/Shanghai). | no | github.com/apache/answer | builds, starts | Dockerfile:51 | no | Dockerfile:51 | `[{"where": "dockerfile", "at": "Dockerfile:51", "how": "literal"}]` |  |
| GOLANGCI_VERSION | Version of golangci-lint downloaded by Makefile lint targets (default v2.6.2). | no | github.com/apache/answer | prepares | Makefile:13 | no | Makefile:13 | `[{"where": "script", "at": "Makefile:13", "how": "literal"}]` |  |
| GITHUB_TOKEN | GitHub Actions token used by GoReleaser to upload release archives to GitHub Releases. | yes |  | builds, release | .github/workflows/build-binary-for-release.yml:56 | yes |  | `[{"where": "ci", "at": ".github/workflows/build-binary-for-release.yml:56", "how": "secret"}]` |  |
| DOCKERHUB_USER | Docker Hub username secret used by image build workflows before pushing images. | yes |  | builds, release | .github/workflows/build-image-for-release.yml:48, .github/workflows/build-image-for-test.yml:34, .github/workflows/build-image-for-latest-release.yml:49, .github/workflows/build-image-for-manual.yml:47 | yes |  | `[{"where": "ci", "at": ".github/workflows/build-image-for-release.yml:48", "how": "secret"}]` |  |
| DOCKERHUB_TOKEN | Docker Hub access token secret used by image build workflows to push apache/answer images. | yes |  | builds, release | .github/workflows/build-image-for-release.yml:48, .github/workflows/build-image-for-test.yml:34, .github/workflows/build-image-for-latest-release.yml:49, .github/workflows/build-image-for-manual.yml:47 | yes |  | `[{"where": "ci", "at": ".github/workflows/build-image-for-release.yml:48", "how": "secret"}]` |  |
| IMAGE_TAG | Git tag name (github.ref_name) formatted as the Docker image version tag in release workflows. | no |  | builds, release | .github/workflows/build-image-for-release.yml:52 | no | .github/workflows/build-image-for-release.yml:52 | `[{"where": "ci", "at": ".github/workflows/build-image-for-release.yml:52", "how": "reference"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/apache/answer | Web UI | form | login(params) | Administrator email and password login created during interactive installation (/install) or headless AUTO_INSTALL using ADMIN_EMAIL and ADMIN_PASSWORD. | ui/src/pages/Users/Login/index.tsx:131 | internal/service/content/user_service.go:172 | `{"from": "seed", "env": ["ADMIN_EMAIL", "ADMIN_PASSWORD"], "at": "internal/install/install_from_env.go:123"}` | Email and password sign-in, Admin site, SMTP, AI, and API key configuration, Admin dashboard version check, Moderation review and report handling |  |
| github.com/apache/answer | Web UI | form | login(params) | Standard community member email and password sign-in using an account created via /users/register. | ui/src/pages/Users/Login/index.tsx:131 | internal/service/content/user_service.go:172 | `{"from": "registration", "env": [], "at": "ui/src/pages/Users/Register/components/SignUpForm/index.tsx:141"}` | Email and password sign-in, Question publication, Answer publication and acceptance, Voting and reputation update, AI assistant streaming conversation, Post image and attachment upload |  |
| github.com/apache/answer | Web UI | form | login(params) | Seeded administrator test fixture initialized by TestMain in repository and plugin integration tests. | ui/src/pages/Users/Login/index.tsx:131 | internal/service/content/user_service.go:172 | `{"from": "fixture", "env": [], "at": "internal/repo/repo_test/repo_main_test.go:193", "user": "admin"}` | tests of github.com/apache/answer |  |
| github.com/apache/answer | Web UI | external provider | connectorController.ConnectorLoginDispatcher | Optional third-party OAuth/OIDC or User Center single sign-on provided by compile-time Go connector plugins. | internal/router/plugin_api_router.go:57 | internal/controller/connector_controller.go:140 | `{"from": "external", "env": [], "at": "internal/controller/connector_controller.go:133"}` | External OAuth connector sign-in | External OAuth and User Center providers |
| github.com/apache/answer |  | api key | authUserMiddleware.AuthMcpEnable(), authUserMiddleware.AuthAPIKey() | Bearer/Authorization API key created in the admin console (/admin/apikeys) for authenticating headless REST API and MCP SSE clients. | internal/base/server/http.go:123 | internal/base/middleware/api_key_auth.go:38 | `{"from": "none", "env": [], "at": "internal/service/apikey/apikey_service.go:92"}` | API key authentication for MCP clients, External MCP knowledge query |  |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Top-level docs/ and build/ folders are not owned by runtime nodes | docs/ holds generated Swagger files (docs/docs.go, swagger.json, swagger.yaml), release license notices, and screenshots; build/ holds only build/README.md. |
| Top-level .vaunt/, .vscode/, crowdin.yml, .golangci.yaml, .asf.yaml, licenserc.toml, .editorconfig, .gitignore, .env.example, README.md, AGENTS.md, DESIGN.md, LICENSE, and NOTICE are not owned by runtime nodes | Repository documentation, legal notices, linter/formatter/editor configuration, Crowdin i18n sync config, and developer tooling metadata. |
| Concrete third-party Go plugins (OAuth connectors, S3/OSS storage, Redis cache, Meilisearch/Elasticsearch, vector stores, notification bots) are not present in this repository | Apache Answer compiles external plugins from separate repositories (e.g., apache/answer-plugins) via `answer build --with`; only the plugin interfaces and runtime registry live in plugin/. |

### Of the graph

| what | class |
| --- | --- |
| internal/router/answer_api_router.go registers 185 REST routes across 5 Gin groups (plus 18 plugin routes, 14 template/SEO routes, 5 static upload routes, 2 MCP routes, and 11 install routes); entry_points.route and routes enumerate the 55 primary endpoints and 53 joined UI-to-API callers rather than all secondary CRUD/admin settings sub-routes. | large_surface_not_enumerated |
| 57 Go *_test.go files under internal/, pkg/, and plugin/ are represented by their main suites and representative unit test files in entry_points.test rather than enumerating every Test* function. | large_surface_not_enumerated |
| ui/src/router/routes.ts defines 88 React Router path routes (96 page entries, including nested admin/settings/auth sub-pages) and ui/template/ holds 17 template files (14 HTML + 3 XML); entry_points.page lists the 20 primary screen and SSR entry points. | large_surface_not_enumerated |
| Compile-time Go plugins implementing plugin.Agent or plugin.Connector can register additional HTTP routes dynamically at runtime (internal/base/server/http.go:114-119) outside this repository. | dynamic_plugin_routes |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| answer-static | answer-static has no unit or component test suite | ui/package.json declares no test script or test runner (Vitest/Jest/Testing Library), and ui/ contains zero *.test.* or *.spec.* files. | no_tests |
| answer-static | Web UI has no browser-driven end-to-end tests | No Playwright, Cypress, or Selenium test configuration or specs exist in the repository. | no_ui_tests |
| answer | Helm chart in charts/ has no chart tests | charts/templates/ contains no Helm test hook manifests and no ct/helm-unittest configuration exists. | no_tests |
| answer | Helm chart in charts/ is deployment packaging, not a locally started service | charts/Chart.yaml defines Kubernetes deployment templates applied to a cluster rather than a local runnable process. | not_started |
| answer | Helm chart in charts/ has no debug command | charts/ is static Kubernetes YAML templates with no runtime debugger. | no_debug |
| answer-static | Port for `pnpm preview` (vite preview) is not declared in project files | ui/vite.config.mts sets server.port: 3000 for dev mode but does not configure preview.port (Vite defaults to 4173). | port_not_declared |
| answer-static | Tracked env files ui/.env.development and ui/.env.production | Only variable names (REACT_APP_API_URL, REACT_APP_PUBLIC_URL, REACT_APP_BASE_URL, REACT_APP_API_BASE_URL) were extracted; file values were not opened or read. | environment_file |
| github.com/apache/answer | Hardcoded test database and admin credentials in integration test setup | internal/repo/repo_test/repo_main_test.go (lines 46, 48, 54, 56, 194) and plugin/plugin_test/plugin_main_test.go (lines 46, 48, 54, 56, 193) contain literal test database credentials and AdminPassword; lines were masked and values never read. | secret_in_source |
| github.com/apache/answer | Non-lifecycle commands in Makefile, CI workflows, and Cobra CLI | Makefile declares clean, check, lint, lint-fix, and all; CI runs check-asf-header.yml and lint.yml; the answer CLI also provides check, dump, plugin, config, i18n, and passwd operational subcommands. | other_kind |
| answer-static | Lint, formatting, cleanup, and bundle analysis scripts in ui/package.json | ui/package.json declares clean, analyze, setup-lint, lint, prettier, and lint-staged, which are outside the five command kinds. | other_kind |
| github.com/apache/answer | GitLab CI Helm deployment template and external Go/UI plugin repositories | .gitlab-ci.yml includes .deploy-helm.yml from external project segmentfault/devops/templates, and script/build_plugin.sh builds external plugins referenced via `answer build --with` outside this repository. | outside_repository |
| github.com/apache/answer | External credentials required for SMTP email, AI assistant LLM calls, and OAuth connector login | Outgoing email requires an external SMTP server configured in /admin/smtp, AI chat requires an OpenAI/Gemini/Anthropic API key in /admin/ai-settings, and external SSO requires a compiled connector plugin with provider OAuth credentials. | external_account_required |
