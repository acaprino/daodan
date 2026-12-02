# AnythingLLM (`anything-llm`)

Written by `python tests/references/case_pages.py` from the references in `examples/anything-llm/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/Mintplex-Labs/anything-llm |
| commit | b01447009150507ae0cfd1304e3492fcaf2a92d8 |
| licence | MIT |
| why | Multi-service Node.js RAG and AI-agent platform combining an Express/Prisma API server, a React/Vite web UI, a separate Express/Puppeteer document-collector service, Helm and Terraform cloud-deployment definitions, and two Git submodules (embed widget and browser extension). |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 70 |
| flows | 18 |
| flow steps | 117 |
| modules | 6 |
| entry points | 504 |
| routes joined to callers | 241 |
| external calls | 35 |
| stores | 43 |
| declared commands | 0 |
| proposed commands | 0 |
| environment variables | 0 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | where | evidence | routes | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AnythingLLM | altro |  |  |  | Self-hosted document RAG and AI-agent platform combining a React web app, an Express/Prisma API server, a Node.js document collector, embedded SQLite and LanceDB storage, and cloud deployment manifests. | . | `[{"at": "package.json:2", "has": "\"name\": \"anything-llm\""}, {"at": "README.md:1", "has": "AnythingLLM"}]` |  |  |  |  |  |  |  |
| Web app | applicazione |  | AnythingLLM | Browser | React and Vite single-page application for chatting with workspaces, uploading documents, managing AI agents and scheduled jobs, and administering the instance. | frontend | `[{"at": "frontend/package.json:2", "has": "\"name\": \"anything-llm-frontend\""}, {"at": "frontend/vite.config.js:21", "has": "port: 3000"}]` |  |  |  |  |  |  |  |
| API server | servizio o API |  | AnythingLLM |  | Express and Prisma backend on port 3001 exposing the web UI API, SSE chat streaming, agent WebSockets, developer/OpenAI-compatible REST API, embed/extension/mobile APIs, Telegram bot, Web Push, and Bree background workers. | server | `[{"at": "server/package.json:2", "has": "\"name\": \"anything-llm-server\""}, {"at": "server/index.js:198", "has": "process.env.SERVER_PORT \|\| 3001"}]` |  |  |  |  |  |  |  |
| Document collector | servizio o API |  | AnythingLLM |  | Dedicated Express service on port 8888 that parses uploaded files, scrapes web pages via Puppeteer, transcribes audio, and pulls content from external repositories and wikis into server document JSON files. | collector | `[{"at": "collector/package.json:2", "has": "\"name\": \"anything-llm-document-collector\""}, {"at": "collector/utils/http/index.js:4", "has": "DEFAULT_COLLECTOR_PORT = 8888"}]` |  |  |  |  |  |  |  |
| Application database | database |  | AnythingLLM | SQLite | Prisma-managed relational database (SQLite by default at server/storage/anythingllm.db, PostgreSQL optional) storing users, workspaces, documents, chats, embeds, API keys, sync queues, scheduled jobs, memories, and model routers. | server/prisma, server/utils/prisma | `[{"at": "server/prisma/schema.prisma:14", "has": "provider = \"sqlite\""}, {"at": "server/prisma/schema.prisma:15", "has": "file:../storage/anythingllm.db"}]` |  |  |  |  |  |  |  |
| Vector store | database |  | AnythingLLM | LanceDB | Pluggable vector database and embedding layer defaulting to embedded LanceDB under server/storage/lancedb, with 10 optional external vector database providers and 14 embedding engines. | server/utils/vectorDbProviders, server/utils/EmbeddingEngines | `[{"at": "server/utils/vectorDbProviders/lance/index.js:1", "has": "@lancedb/lancedb"}, {"at": "server/.env.example:329", "has": "VECTOR_DB=\"lancedb\""}]` |  |  |  |  |  |  |  |
| Deployment and automation | altro |  | AnythingLLM |  | Multi-arch Docker and Compose definitions, Helm/Terraform/Kubernetes/CloudFormation/GCP/OpenShift/Hugging Face manifests, GitHub Actions CI/CD workflows, VS Code and Dev Container configs, root Jest test config, and maintenance scripts. | docker, cloud-deployments, .github, .devcontainer, .vscode, extras, package.json, jest.config.cjs, eslint.config.js | `[{"at": "docker/docker-compose.yml:8", "has": "anything-llm:"}, {"at": "jest.config.cjs:2", "has": "module.exports = {"}]` |  |  |  |  |  |  |  |
| Embed chat widget | applicazione | unseen | AnythingLLM | Browser | Standalone embeddable chat widget script dropped onto external websites that streams chats against the API server embed endpoints. |  | `[{"at": ".gitmodules:4", "has": "[submodule \"embed\"]"}, {"at": "server/endpoints/embed/index.js:21", "has": "\"/embed/:embedId/stream-chat\""}]` | Git submodule embed -> https://github.com/Mintplex-Labs/anythingllm-embed.git (commit a3a2fea57cfc753698110dd0973a607e3209f634); prebuilt bundle checked into frontend/public/embed/ | .gitmodules:4, frontend/public/embed/anythingllm-chat-widget.min.js |  |  |  |  |  |
| Browser extension | applicazione | unseen | AnythingLLM | Browser | Browser companion extension that captures web pages and embeds them into AnythingLLM workspaces using extension API keys. |  | `[{"at": ".gitmodules:1", "has": "[submodule \"browser-extension\"]"}, {"at": "server/endpoints/browserExtension.js:112", "has": "\"/browser-extension/embed-content\""}]` | Git submodule browser-extension -> https://github.com/Mintplex-Labs/anythingllm-extension.git (commit 385d36c0807221e6674d1325ef06505746c49ceb) | .gitmodules:1, server/endpoints/browserExtension.js:112 |  |  |  |  |  |
| Login and SSO screen | schermata |  | Web app | Browser | Single-user password modal, multi-user username/password login with recovery-code password reset, Simple SSO token passthrough screen, and invite acceptance registration. | frontend/src/pages/Login, frontend/src/pages/Invite, frontend/src/components/Modals/Password | `[{"at": "frontend/src/main.jsx:31", "has": "path: \"/login\""}, {"at": "frontend/src/main.jsx:35", "has": "path: \"/sso/simple\""}]` |  |  | GET /login, GET /sso/simple, GET /accept-invite/:code |  |  |  |  |
| Onboarding wizard | schermata |  | Web app | Browser | First-run setup flow for selecting LLM, embedding, and vector database providers, configuring user mode, and creating the initial workspace. | frontend/src/pages/OnboardingFlow | `[{"at": "frontend/src/main.jsx:342", "has": "path: \"/onboarding\""}]` |  |  | GET /onboarding, GET /onboarding/:step |  |  |  |  |
| Workspace chat | schermata |  | Web app | Browser | Primary chat, thread, AI agent WebSocket, document upload, data connector import, and workspace embedding management workspace view. | frontend/src/pages/Main, frontend/src/pages/WorkspaceChat, frontend/src/components/WorkspaceChat, frontend/src/components/Modals/ManageWorkspace, frontend/src/models/workspace.js, frontend/src/models/workspaceThread.js, frontend/src/models/dataConnector.js, frontend/src/utils/chat/agent.js | `[{"at": "frontend/src/main.jsx:48", "has": "path: \"/workspace/:slug\""}, {"at": "frontend/src/pages/WorkspaceChat/index.jsx:11", "has": "export default function WorkspaceChat()"}]` |  |  | GET /, GET /workspace/:slug, GET /workspace/:slug/t/:threadSlug |  |  |  |  |
| Workspace settings | schermata |  | Web app | Browser | Per-workspace configuration tabs for chat/agent LLM overrides, vector search thresholds, system prompts, members, and memories. | frontend/src/pages/WorkspaceSettings | `[{"at": "frontend/src/main.jsx:39", "has": "path: \"/workspace/:slug/settings/:tab\""}]` |  |  | GET /workspace/:slug/settings/:tab |  |  |  |  |
| Admin and system settings | schermata |  | Web app | Browser | Settings and administration screens for AI providers, vector DBs, users, invites, API keys, embeds, agent skills and flow builder, MCP servers, scheduled jobs, model routers, Community Hub, Telegram, and mobile pairing. | frontend/src/pages/Admin, frontend/src/pages/GeneralSettings, frontend/src/models/admin.js, frontend/src/models/system.js, frontend/src/models/agentFlows.js, frontend/src/models/scheduledJobs.js, frontend/src/models/communityHub.js, frontend/src/models/telegram.js, frontend/src/models/mcpServers.js, frontend/src/models/modelRouter.js, frontend/src/models/mobile.js, frontend/src/models/embed.js | `[{"at": "frontend/src/main.jsx:70", "has": "path: \"/settings/llm-preference\""}, {"at": "frontend/src/main.jsx:325", "has": "path: \"/settings/users\""}]` |  |  | GET /settings/llm-preference, GET /settings/vector-database, GET /settings/users, GET /settings/invites, GET /settings/api-keys, GET /settings/embed-chat-widgets, GET /settings/agents, GET /settings/agents/builder, GET /settings/scheduled-jobs, GET /settings/model-routers, GET /settings/community-hub/trending, GET /settings/external-connections/telegram, GET /settings/mobile-connections |  |  |  |  |
| Browser session storage | entità |  | Web app | Browser | Browser localStorage entries holding the signed JWT session token, user profile JSON, appearance preferences, and UI state. | frontend/src/utils/constants.js, store:localStorage/anythingllm_authToken, store:localStorage/anythingllm_user | `[{"at": "frontend/src/utils/constants.js:5", "has": "AUTH_TOKEN = \"anythingllm_authToken\""}]` |  |  |  |  |  |  |  |
| Push notification service worker | funzionalità |  | Web app | Browser | Browser service worker receiving Web Push payloads from the API server and displaying desktop notifications with click-through navigation. | frontend/public/service-workers/push-notifications.js | `[{"at": "frontend/public/service-workers/push-notifications.js:15", "has": "self.registration.showNotification"}]` |  |  |  |  |  |  |  |
| Auth and system routes | autenticazione |  | API server |  | Authentication, JWT issuance/verification, Simple SSO token exchange, invite registration, system environment management, and production SPA meta-tag rendering. | server/endpoints/system.js, server/endpoints/invite.js, server/utils/middleware/validatedRequest.js, server/utils/middleware/simpleSSOEnabled.js, server/utils/boot | `[{"at": "server/endpoints/system.js:205", "has": "app.post(\"/request-token\""}, {"at": "server/utils/middleware/validatedRequest.js:8", "has": "async function validatedRequest"}]` |  |  | POST /api/request-token, GET /api/request-token/sso/simple, GET /api/system/check-token, POST /api/system/enable-multi-user, POST /api/system/update-env, POST /api/invite/:code |  |  |  |  |
| Workspace and document routes | servizio o API |  | API server |  | Workspace CRUD, document upload/parsing/embedding endpoints, folder management, live document sync toggles, and data connector proxy routes to the document collector. | server/endpoints/workspaces.js, server/endpoints/workspacesParsedFiles.js, server/endpoints/workspaceThreads.js, server/endpoints/document.js, server/endpoints/extensions/index.js, server/endpoints/experimental/liveSync.js | `[{"at": "server/endpoints/workspaces.js:54", "has": "app.post("}, {"at": "server/endpoints/workspaces.js:120", "has": "app.post("}]` |  |  | POST /api/workspace/new, POST /api/workspace/:slug/upload, POST /api/workspace/:slug/upload-link, POST /api/workspace/:slug/update-embeddings, POST /api/ext/:repo_platform/repo, POST /api/ext/confluence, POST /api/ext/youtube/transcript |  |  |  |  |
| Chat and streaming routes | servizio o API |  | API server |  | Server-Sent Events streaming RAG chat endpoints for workspaces and threads, including vector similarity retrieval, prompt assembly, and chat history persistence. | server/endpoints/chat.js, server/utils/chats | `[{"at": "server/endpoints/chat.js:23", "has": "app.post("}, {"at": "server/utils/chats/stream.js:24", "has": "async function streamChatWithWorkspace"}]` |  |  | POST /api/workspace/:slug/stream-chat, POST /api/workspace/:slug/thread/:threadSlug/stream-chat |  |  |  |  |
| AI agent and MCP runtime | servizio o API |  | API server |  | WebSocket AIbitat agent orchestration runtime, no-code agent flow executor, MCP hypervisor for stdio/SSE/HTTP tool servers, and built-in agent skills (web browsing, SQL, file generation, Gmail, Google Calendar, Outlook). | server/endpoints/agentWebsocket.js, server/endpoints/agentFlows.js, server/endpoints/agentSkillWhitelist.js, server/endpoints/agentFileServer.js, server/endpoints/mcpServers.js, server/endpoints/utils/googleAgentSkillEndpoints.js, server/endpoints/utils/outlookAgentUtils.js, server/utils/agents, server/utils/agentFlows, server/utils/MCP | `[{"at": "server/endpoints/agentWebsocket.js:29", "has": "app.ws(\"/agent-invocation/:uuid\""}, {"at": "server/utils/MCP/hypervisor/index.js:486", "has": "new StdioClientTransport"}]` |  |  | WS /api/agent-invocation/:uuid, POST /api/agent-flows/save, GET /api/mcp-servers/list, POST /api/admin/agent-skills/outlook/auth-url, GET /api/agent-skills/outlook/auth-callback |  |  |  |  |
| Admin and governance routes | servizio o API |  | API server |  | Multi-user administration, invites, API key management, Community Hub import/publishing, scheduled job CRUD/triggering, memory management, model routers, and embed management endpoints. | server/endpoints/admin.js, server/endpoints/modelRouter.js, server/endpoints/memory.js, server/endpoints/communityHub.js, server/endpoints/scheduledJobs.js, server/endpoints/embedManagement.js, server/endpoints/themePalettes.js, server/endpoints/utils.js | `[{"at": "server/endpoints/admin.js:53", "has": "\"/admin/users/new\""}, {"at": "server/endpoints/scheduledJobs.js:141", "has": "app.post("}]` |  |  | POST /api/admin/users/new, POST /api/admin/invite/new, POST /api/admin/generate-api-key, GET /api/community-hub/explore, POST /api/community-hub/import, POST /api/scheduled-jobs/new, POST /api/model-routers/new |  |  |  |  |
| Developer and OpenAI API | servizio o API |  | API server |  | Bearer API-key authenticated developer REST API, OpenAI-compatible chat/embeddings/image/vector-store facade, and Swagger OpenAPI documentation UI. | server/endpoints/api, server/swagger, server/utils/middleware/validApiKey.js | `[{"at": "server/endpoints/api/openai/index.js:77", "has": "\"/v1/openai/chat/completions\""}, {"at": "server/utils/middleware/validApiKey.js:4", "has": "async function validApiKey"}]` |  |  | GET /api/v1/auth, POST /api/v1/workspace/:slug/chat, POST /api/v1/workspace/:slug/stream-chat, POST /api/v1/openai/chat/completions, GET /api/v1/openai/models, GET /api/docs |  |  |  |  |
| Embed, extension and mobile APIs | servizio o API |  | API server |  | Public embed chat widget endpoints, browser extension ingestion endpoints authenticated by extension keys, and AnythingLLM Mobile device registration and pairing endpoints. | server/endpoints/embed, server/endpoints/browserExtension.js, server/endpoints/mobile, server/utils/middleware/validBrowserExtensionApiKey.js | `[{"at": "server/endpoints/embed/index.js:21", "has": "\"/embed/:embedId/stream-chat\""}, {"at": "server/endpoints/mobile/index.js:122", "has": "\"/mobile/register\""}]` |  |  | POST /api/embed/:embedId/stream-chat, GET /api/embed/:embedId/:sessionId, POST /api/browser-extension/embed-content, POST /api/mobile/register, GET /api/mobile/connect-info |  |  |  |  |
| Telegram and Web Push gateways | servizio o API |  | API server |  | Long-polling Telegram bot bridge that dispatches incoming messages to isolated agent workers and VAPID Web Push notification publisher. | server/endpoints/telegram.js, server/endpoints/webPush.js, server/utils/telegramBot, server/utils/PushNotifications | `[{"at": "server/utils/telegramBot/index.js:481", "has": "this.#bot.on(\"message\""}, {"at": "server/utils/PushNotifications/index.js:184", "has": ".sendNotification("}]` |  |  | POST /api/telegram/connect, POST /api/telegram/approve-user, POST /api/web-push/subscribe, GET /api/web-push/pubkey |  |  |  |  |
| LLM and audio provider layer | funzionalità |  | API server |  | Unified adapter layer over 40+ cloud and local LLM providers (OpenAI, Anthropic, Ollama, Gemini, Azure OpenAI, Bedrock, Vertex, OpenRouter, etc.), model routing, text-to-speech, and speech-to-text services. | server/utils/AiProviders, server/utils/TextToSpeech, server/utils/SpeechToText | `[{"at": "server/utils/AiProviders/openAi/index.js:26", "has": "require(\"openai\")"}, {"at": "server/utils/TextToSpeech/elevenLabs/index.js:1", "has": "ElevenLabs"}]` |  |  |  |  |  |  |  |
| Collector HTTP client | funzionalità |  | API server |  | Server-side HTTP client calling the document collector on 127.0.0.1:8888 with payloads signed by rolling RSA keys stored in server/storage/comkey. | server/utils/collectorApi, server/utils/comKey | `[{"at": "server/utils/collectorApi/index.js:54", "has": "http://127.0.0.1:${CollectorApi.getCollectorPort()}"}, {"at": "server/utils/comKey/index.js:21", "has": "class CommunicationKey"}]` |  |  |  |  |  |  |  |
| Background worker scheduler | lavoro a orario |  | API server |  | Bree process-based job scheduler and worker pool running orphan cleanup, watched document live sync, automatic memory extraction, user-defined cron agent jobs, Telegram chat workers, and isolated embedding workers. | server/utils/BackgroundWorkers, server/jobs, server/utils/EmbeddingWorkerManager.js | `[{"at": "server/utils/BackgroundWorkers/index.js:125", "has": "this.bree = new Bree("}, {"at": "server/jobs/sync-watched-documents.js:58", "has": "collector.forwardExtensionRequest"}]` |  |  |  |  |  |  |  |
| Telemetry client | funzionalità |  | API server |  | Opt-out anonymous product telemetry client using posthog-node, stubbed in development and disabled via DISABLE_TELEMETRY=true. | server/models/telemetry.js, server/utils/telemetry | `[{"at": "server/models/telemetry.js:51", "has": "require(\"posthog-node\")"}, {"at": "server/utils/telemetry/index.js:27", "has": "Telemetry.sendTelemetry(\"server_boot\""}]` |  |  |  |  |  |  |  |
| Server storage directory | filesystem |  | API server |  | Persistent data directory (STORAGE_DIR in Docker, server/storage locally) storing SQLite database, LanceDB vectors, processed document JSONs, vector cache, generated files/images, MCP server config, and rolling RSA comkey PEM files. | server/storage, server/utils/files | `[{"at": "server/utils/files/index.js:9", "has": "../../storage/documents"}, {"at": "server/utils/comKey/index.js:6", "has": "../../storage/comkey"}]` |  |  |  |  |  |  |  |
| Document processing routes | servizio o API |  | Document collector |  | Signature-verified Express endpoints converting PDF, Office, text, audio (Whisper/ffmpeg), OCR (Tesseract), and scraped web pages (Puppeteer) into normalized JSON documents. | collector/index.js, collector/processSingleFile, collector/processLink, collector/processRawText, collector/convertAudioToWav, collector/middleware, collector/utils/comKey, collector/utils/WhisperProviders | `[{"at": "collector/index.js:45", "has": "app.post("}, {"at": "collector/middleware/verifyIntegrity.js:5", "has": "function verifyPayloadIntegrity"}]` |  |  | POST /process, POST /parse, POST /process-link, POST /process-raw-text, POST /util/get-link, POST /util/convert-audio-to-wav, GET /accepts |  |  |  |  |
| Data connector routes | servizio o API |  | Document collector |  | External data-source ingestion and live re-sync endpoints pulling files and transcripts from GitHub, GitLab, Gitea, Confluence, YouTube, DrupalWiki, Paperless-ngx, Obsidian vaults, and multi-depth web crawls. | collector/extensions, collector/utils/extensions | `[{"at": "collector/extensions/index.js:16", "has": "\"/ext/resync-source-document\""}, {"at": "collector/extensions/index.js:37", "has": "\"/ext/:repo_platform-repo\""}]` |  |  | POST /ext/resync-source-document, POST /ext/:repo_platform-repo, POST /ext/:repo_platform-repo/branches, POST /ext/youtube-transcript, POST /ext/website-depth, POST /ext/confluence, POST /ext/drupalwiki, POST /ext/obsidian/vault, POST /ext/paperless-ngx |  |  |  |  |
| Collector hotdir and scratch storage | filesystem |  | Document collector |  | Shared drop directory (collector/hotdir) where the API server writes uploaded binaries for the collector to parse and then trash, plus temporary collector scratch storage. | collector/hotdir, collector/storage, collector/utils/files | `[{"at": "collector/utils/files/index.js:159", "has": "../../hotdir"}, {"at": "docker/docker-compose.yml:21", "has": "/app/collector/hotdir"}]` |  |  |  |  |  |  |  |
| User | entità |  | Application database | Application database | Multi-user account record with bcrypt password hash, role (admin/manager/default), suspension flag, recovery codes, password reset tokens, and Web Push subscription JSON. | server/models/user.js, server/models/passwordRecovery.js, store:prisma/users, store:prisma/recovery_codes, store:prisma/password_reset_tokens | `[{"at": "server/prisma/schema.prisma:61", "has": "model users {"}]` |  |  |  |  |  |  |  |
| Workspace | entità |  | Application database | Application database | Isolated document and chat container with LLM/agent provider overrides, similarity threshold, system prompt history, and user membership records. | server/models/workspace.js, server/models/workspaceUsers.js, server/models/promptHistory.js, server/models/workspacesSuggestedMessages.js, store:prisma/workspaces | `[{"at": "server/prisma/schema.prisma:121", "has": "model workspaces {"}]` |  |  |  |  |  |  |  |
| Workspace document | entità |  | Application database | Application database | Indexed document references bound to a workspace, vector ID mappings, parsed chat attachments, and watched-document live sync queue records. | server/models/documents.js, server/models/vectors.js, server/models/documentSyncQueue.js, server/models/documentSyncRun.js, server/models/workspaceParsedFiles.js, store:prisma/workspace_documents, store:prisma/document_vectors, store:prisma/document_sync_queues | `[{"at": "server/prisma/schema.prisma:27", "has": "model workspace_documents {"}, {"at": "server/prisma/schema.prisma:294", "has": "model document_sync_queues {"}]` |  |  |  |  |  |  |  |
| Workspace chat and thread | entità |  | Application database | Application database | Conversation turns, named workspace threads, feedback scores, memory-processed flags, and active agent WebSocket invocation records. | server/models/workspaceChats.js, server/models/workspaceThread.js, server/models/workspaceAgentInvocation.js, store:prisma/workspace_chats, store:prisma/workspace_threads, store:prisma/workspace_agent_invocations | `[{"at": "server/prisma/schema.prisma:182", "has": "model workspace_chats {"}, {"at": "server/prisma/schema.prisma:198", "has": "model workspace_agent_invocations {"}]` |  |  |  |  |  |  |  |
| Embed config and chat | entità |  | Application database | Application database | Public embed widget definitions (domain allowlist, rate limits, workspace binding) and anonymous visitor chat transcripts. | server/models/embedConfig.js, server/models/embedChats.js, store:prisma/embed_configs, store:prisma/embed_chats | `[{"at": "server/prisma/schema.prisma:235", "has": "model embed_configs {"}, {"at": "server/prisma/schema.prisma:256", "has": "model embed_chats {"}]` |  |  |  |  |  |  |  |
| Scheduled job and run | entità |  | Application database | Application database | Cron-scheduled autonomous agent prompts, enabled tool lists, and per-run execution status and traces. | server/models/scheduledJob.js, server/models/scheduledJobRun.js, store:prisma/scheduled_jobs, store:prisma/scheduled_job_runs | `[{"at": "server/prisma/schema.prisma:403", "has": "model scheduled_jobs {"}, {"at": "server/prisma/schema.prisma:417", "has": "model scheduled_job_runs {"}]` |  |  |  |  |  |  |  |
| Memory | entità |  | Application database | Application database | User- and workspace-scoped long-term conversational memories extracted asynchronously from chat history or edited manually. | server/models/memory.js, store:prisma/memories | `[{"at": "server/prisma/schema.prisma:431", "has": "model memories {"}]` |  |  |  |  |  |  |  |
| System setting and credential record | entità |  | Application database | Application database | Instance configuration key-values, developer/extension API keys, Simple SSO temporary tokens, invite codes, audit logs, mobile pairings, Telegram connector config, and model routing rules. | server/models/systemSettings.js, server/models/apiKeys.js, server/models/browserExtensionApiKey.js, server/models/temporaryAuthToken.js, server/models/invite.js, server/models/eventLogs.js, server/models/mobileDevice.js, server/models/externalCommunicationConnector.js, server/models/modelRouter.js, server/models/modelRouterRule.js, server/models/slashCommandsPresets.js, server/models/systemPromptVariables.js, server/models/cacheData.js, store:prisma/system_settings, store:prisma/api_keys | `[{"at": "server/prisma/schema.prisma:53", "has": "model system_settings {"}, {"at": "server/prisma/schema.prisma:18", "has": "model api_keys {"}]` |  |  |  |  |  |  |  |
| Document vector | entità |  | Vector store | Vector store | Chunked text embeddings and source metadata stored per workspace namespace in LanceDB (or a configured external vector database) for RAG similarity search. | server/utils/vectorDbProviders/lance/index.js, store:lancedb/namespace | `[{"at": "server/utils/vectorDbProviders/lance/index.js:29", "has": "path.resolve(basePath, \"lancedb\")"}]` |  |  |  |  |  |  |  |
| Docker image and Compose | altro |  | Deployment and automation |  | Multi-stage Ubuntu/Node 24 Dockerfile combining built frontend assets, server, collector, Chromium, and uvx, plus Compose stack, entrypoint, and healthcheck scripts. | docker | `[{"at": "docker/Dockerfile:2", "has": "FROM ubuntu:noble-20251013 AS base"}, {"at": "docker/docker-entrypoint.sh:25", "has": "node /app/server/index.js"}]` |  |  |  |  |  |  |  |
| Cloud deployment manifests | altro |  | Deployment and automation |  | Deployment templates for Kubernetes, Helm, DigitalOcean Terraform, AWS CloudFormation, GCP Deployment Manager, OpenShift, and Hugging Face Spaces. | cloud-deployments | `[{"at": "cloud-deployments/helm/charts/anythingllm/Chart.yaml:2", "has": "name: anythingllm"}, {"at": "cloud-deployments/digitalocean/terraform/main.tf:18", "has": "digitalocean_droplet"}]` |  |  |  |  |  |  |  |
| CI/CD workflows | altro |  | Deployment and automation | Github Actions | GitHub Actions workflows running Jest backend/collector tests, ESLint checks, translation validation, server/collector dependency alignment, and multi-platform Docker image publishing. | .github, extras/scripts/verifyPackageVersions.mjs | `[{"at": ".github/workflows/run-tests.yaml:76", "has": "run: yarn test"}, {"at": ".github/workflows/build-and-push-image.yaml:7", "has": "Publish AnythingLLM Primary Docker image"}]` |  |  |  |  |  |  |  |
| End user | attore | external |  |  | Person signing in, chatting with documents, uploading files, invoking AI agents, or chatting through an embedded widget or Telegram. |  | `[{"at": "frontend/src/pages/WorkspaceChat/index.jsx:11", "has": "export default function WorkspaceChat()"}]` |  | frontend/src/pages/Login/index.jsx:17, frontend/src/pages/WorkspaceChat/index.jsx:11 |  |  |  |  |  |
| Administrator | attore | external |  |  | Instance administrator or manager configuring providers, managing users and invites, issuing API keys, and setting up connectors and scheduled jobs. |  | `[{"at": "server/endpoints/admin.js:39", "has": "\"/admin/users\""}]` |  | frontend/src/main.jsx:70, server/endpoints/admin.js:38 |  |  |  |  |  |
| API client | attore | external |  |  | External script or third-party application calling the AnythingLLM developer API or OpenAI-compatible endpoints with a Bearer API key. |  | `[{"at": "server/endpoints/api/auth/index.js:6", "has": "app.get(\"/v1/auth\""}]` |  | server/endpoints/api/openai/index.js:77, server/endpoints/api/auth/index.js:6 |  |  |  |  |  |
| Developer | attore | external |  |  | Contributor running local setup/dev servers and opening pull requests or publishing releases. |  | `[{"at": "package.json:29", "has": "concurrently"}]` |  | package.json:24, .github/workflows/run-tests.yaml:8 |  |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser running the React SPA, storing JWT sessions in localStorage, hosting the embed widget or browser extension, and displaying Web Push notifications. |  | `[{"at": "frontend/index.html:1", "has": "<!DOCTYPE html>"}]` |  | frontend/index.html:1, frontend/public/service-workers/push-notifications.js:15 |  |  |  |  |  |
| Mobile device | dispositivo | external |  |  | Phone or tablet running AnythingLLM Mobile paired to the server via QR connection token. |  | `[{"at": "server/endpoints/mobile/index.js:122", "has": "\"/mobile/register\""}]` |  | server/endpoints/mobile/index.js:122, server/prisma/schema.prisma:364 |  |  |  |  |  |
| SQLite | database | external |  |  | Embedded SQLite database engine backing the default Prisma datasource at server/storage/anythingllm.db. |  | `[{"at": "server/prisma/schema.prisma:14", "has": "provider = \"sqlite\""}]` |  | server/prisma/schema.prisma:14 |  | sqlite | provider | default embedded relational database engine | local file via Prisma SQLite engine |
| LanceDB | database | external |  |  | Embedded columnar vector database storing workspace document embeddings under server/storage/lancedb. |  | `[{"at": "server/utils/vectorDbProviders/lance/index.js:1", "has": "@lancedb/lancedb"}]` |  | server/utils/vectorDbProviders/lance/index.js:1 |  | lancedb | provider | default embedded vector database engine | in-process Node.js SDK over local storage |
| Postgres | database | external |  |  | Optional PostgreSQL server used as an alternate Prisma backend, PGVector embedding store, or queried by the SQL agent skill. |  | `[{"at": "server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/Postgresql.js:1", "has": "require(\"pg\")"}]` |  | server/prisma/schema.prisma:10, server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/Postgresql.js:1 |  | postgresql | provider | optional relational database, PGVector store, and SQL agent target | PostgreSQL wire protocol via Prisma and pg client |
| Openai | servizio o API | external |  |  | OpenAI API used for chat completions, embeddings, audio transcription, speech synthesis, and image generation (representative of 40+ configurable AI providers). |  | `[{"at": "server/utils/AiProviders/openAi/index.js:26", "has": "require(\"openai\")"}]` |  | server/utils/AiProviders/openAi/index.js:26, collector/utils/WhisperProviders/OpenAiWhisper.js:1 |  | openai | provider | cloud LLM, embedding, Whisper STT, TTS, and image generation provider | HTTPS REST and SSE streaming via openai SDK |
| Anthropic | servizio o API | external |  |  | Anthropic Claude API supporting chat completions, prompt caching, and native tool calling. |  | `[{"at": "server/package.json:23", "has": "\"@anthropic-ai/sdk\""}]` |  | server/utils/AiProviders/anthropic/index.js:1 |  | anthropic | provider | cloud LLM provider | HTTPS REST and SSE streaming via @anthropic-ai/sdk |
| Ollama | servizio o API | external |  |  | Local or networked Ollama inference daemon for private LLM chat, embeddings, and image generation. |  | `[{"at": "server/package.json:81", "has": "\"ollama\""}]` |  | server/utils/AiProviders/ollama/index.js:1 |  | ollama | provider | local self-hosted LLM and embedding server | HTTP REST API via ollama SDK |
| Pinecone | database | external |  |  | Managed external vector database option (alongside ChromaDB, Qdrant, Weaviate, MilvusDB, Zilliz Cloud, Astra DB, and PGVector). |  | `[{"at": "server/package.json:37", "has": "\"@pinecone-database/pinecone\""}]` |  | server/utils/vectorDbProviders/pinecone/index.js:1 |  | pinecone | provider | optional managed external vector database | HTTPS REST API via @pinecone-database/pinecone |
| PostHog | servizio o API | external |  |  | Analytics endpoint receiving opt-out anonymized server boot, login, chat, and document usage counts. |  | `[{"at": "server/models/telemetry.js:51", "has": "require(\"posthog-node\")"}]` |  | server/models/telemetry.js:51 |  | posthog | provider | anonymous product telemetry sink | HTTPS event capture via posthog-node |
| Telegram | servizio o API | external |  |  | Telegram Bot API bridging approved Telegram users directly to AnythingLLM workspaces and agents. |  | `[{"at": "server/utils/telegramBot/index.js:4", "has": "node-telegram-bot-api"}]` |  | server/utils/telegramBot/index.js:4 |  | telegram | piattaforma di integrazione | messaging channel for chat and agent interaction | Bot API long-polling via node-telegram-bot-api |
| GitHub | servizio o API | external |  |  | GitHub API used by the document collector to fetch branches and repository files for indexing and live re-sync. |  | `[{"at": "collector/utils/extensions/RepoLoader/GithubRepo/RepoLoader/index.js:27", "has": "https://api.github.com"}]` |  | collector/utils/extensions/RepoLoader/GithubRepo/RepoLoader/index.js:27 |  | github | piattaforma di integrazione | source repository connector for document ingestion | HTTPS REST API calls from document collector |
| Confluence | servizio o API | external |  |  | Atlassian Confluence spaces loaded into workspace documents and optionally kept in sync. |  | `[{"at": "collector/utils/extensions/Confluence/index.js:52", "has": "ConfluencePagesLoader"}]` |  | collector/utils/extensions/Confluence/index.js:52 |  | atlassian.confluence | piattaforma di integrazione | enterprise wiki connector for document ingestion | HTTPS REST API calls from document collector |
| Youtube | servizio o API | external |  |  | YouTube video metadata and caption transcripts ingested as workspace documents. |  | `[{"at": "collector/utils/extensions/YoutubeTranscript/index.js:101", "has": "loadYouTubeTranscript"}]` |  | collector/utils/extensions/YoutubeTranscript/index.js:101 |  | youtube | piattaforma di integrazione | video transcript source for document ingestion | HTTPS requests via youtubei.js and youtube-transcript-plus |
| Gmail | servizio o API | external |  |  | Gmail API accessed by the AI agent skill to search threads, draft replies, and send emails. |  | `[{"at": "server/utils/agents/aibitat/plugins/gmail/index.js:33", "has": "gmailAgent"}]` |  | server/utils/agents/aibitat/plugins/gmail/index.js:33 |  | google.gmail | piattaforma di integrazione | mailbox integration for AI agent skill | Google API calls from Gmail agent plugin |
| Google Calendar | servizio o API | external |  |  | Google Calendar API accessed by the AI agent skill to inspect schedules and create or update events. |  | `[{"at": "server/utils/agents/aibitat/plugins/google-calendar/index.js:14", "has": "googleCalendarAgent"}]` |  | server/utils/agents/aibitat/plugins/google-calendar/index.js:14 |  | google.calendar | piattaforma di integrazione | calendar integration for AI agent skill | Google API calls from Google Calendar agent plugin |
| Microsoft Outlook | servizio o API | external |  |  | Microsoft Outlook / Microsoft Graph mailbox service linked via OAuth for reading, drafting, and sending email through the AI agent. |  | `[{"at": "server/endpoints/utils/outlookAgentUtils.js:22", "has": "\"/admin/agent-skills/outlook/auth-url\""}]` |  | server/endpoints/utils/outlookAgentUtils.js:22, server/utils/agents/aibitat/plugins/outlook/index.js:17 |  | microsoft.outlook | piattaforma di integrazione | OAuth mailbox integration for AI agent skill | OAuth 2.0 redirect callback and Microsoft Graph API calls |
| AnythingLLM Community Hub | servizio o API | external |  |  | Mintplex Labs Community Hub API from which administrators browse, import, and publish reusable AI assets. |  | `[{"at": "server/models/communityHub.js:11", "has": "https://hub.external.anythingllm.com/v1"}]` |  | server/models/communityHub.js:11 |  |  | piattaforma di integrazione | marketplace for sharing and importing prompts, agent flows, slash commands, and agent plugins | HTTPS JSON API calls to hub.external.anythingllm.com |
| External MCP servers | servizio o API | external |  |  | User-configured Model Context Protocol servers exposed as tools to AnythingLLM agents via MCPHypervisor. |  | `[{"at": "server/utils/MCP/hypervisor/index.js:517", "has": "new StreamableHTTPClientTransport"}]` |  | server/utils/MCP/hypervisor/index.js:486, server/utils/MCP/hypervisor/index.js:517 |  |  | piattaforma di integrazione | pluggable external tool servers for AI agents | Model Context Protocol over stdio, SSE, or Streamable HTTP |
| Github Actions | servizio o API | external |  |  | Runs Jest test suites, ESLint checks, translation/version audits, and multi-arch Docker image builds. |  | `[{"at": ".github/workflows/run-tests.yaml:16", "has": "runs-on: ubuntu-latest"}]` |  | .github/workflows/run-tests.yaml:1, .github/workflows/build-and-push-image.yaml:1 |  | github.actions | provider | CI/CD workflow runner | workflow YAML definitions triggered on PR, push, release, and cron |
| Docker Hub | altro | external |  |  | Provides ubuntu and node base images and hosts official mintplexlabs/anythingllm release images. |  | `[{"at": ".github/workflows/build-and-push-image.yaml:79", "has": "mintplexlabs/anythingllm"}]` |  | docker/Dockerfile:2, .github/workflows/build-and-push-image.yaml:79 |  | docker-hub | provider | container registry for base images and published mintplexlabs/anythingllm releases | image pull and docker/build-push-action push |
| GitHub Container Registry | altro | external |  |  | Hosts ghcr.io multi-platform release images and per-PR QA images. |  | `[{"at": ".github/workflows/build-qa-tag.yaml:51", "has": "registry: ghcr.io"}]` |  | .github/workflows/build-and-push-image.yaml:70, .github/workflows/build-qa-tag.yaml:51 |  |  | provider | container registry for release and PR QA images | docker/build-push-action push to ghcr.io |

## 4. Flows

### User sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | End user, Login and SSO screen, Auth and system routes, User, System setting and credential record, Browser session storage, Workspace chat |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login and SSO screen | Sign-in form submit in single-user or multi-user mode |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Browser session storage | JWT token persisted in localStorage |
| state change | System setting and credential record | login_event written to event_logs |
| shown value | Workspace chat | authenticated workspace screen |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | End user | Login and SSO screen | password or username and password submission | attiva | frontend/src/components/Modals/Password/MultiUserAuth.jsx:200 | System.requestToken(data) |
| 2 | Login and SSO screen | Auth and system routes | credentials payload on POST /api/request-token | chiama | frontend/src/models/system.js:138 | ${API_BASE}/request-token |
| 3 | System setting and credential record | Auth and system routes | multi-user mode flag | legge | server/endpoints/system.js:205 | app.post("/request-token" |
| 4 | User | Auth and system routes | user record and bcrypt password hash | legge | server/endpoints/system.js:228 | failed_login_invalid_username |
| 5 | Auth and system routes | System setting and credential record | login audit event | scrive | server/endpoints/system.js:287 | "login_event" |
| 6 | Auth and system routes | Login and SSO screen | signed JWT session token and user profile | trasferisce | server/endpoints/system.js:297 | makeJWT( |
| 7 | Login and SSO screen | Browser session storage | JWT token and user profile saved to localStorage | scrive | frontend/src/components/Modals/Password/SingleUserAuth.jsx:41 | window.localStorage.setItem(AUTH_TOKEN, token) |
| 8 | Login and SSO screen | Workspace chat | redirect to home workspace view | chiama | frontend/src/components/Modals/Password/SingleUserAuth.jsx:42 | window.location = paths.home() |

### Simple SSO sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | End user, Login and SSO screen, Auth and system routes, System setting and credential record, User, Browser session storage, Workspace chat |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Login and SSO screen | GET /sso/simple?token=... |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Browser session storage | SSO JWT saved in localStorage |
| shown value | Workspace chat | redirected authenticated view |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | End user | Login and SSO screen | navigation to /sso/simple?token=... | attiva | frontend/src/pages/Login/SSO/simple.jsx:16 | query.get("token") |
| 2 | Login and SSO screen | Auth and system routes | temporary auth token on GET /api/request-token/sso/simple | chiama | frontend/src/pages/Login/SSO/simple.jsx:23 | System.simpleSSOLogin |
| 3 | System setting and credential record | Auth and system routes | temporary auth token validation and consumption | legge | server/endpoints/system.js:366 | TemporaryAuthToken.validate |
| 4 | User | Auth and system routes | user account associated with temporary token | legge | server/endpoints/system.js:366 | TemporaryAuthToken.validate |
| 5 | Auth and system routes | Login and SSO screen | session JWT and user profile | trasferisce | server/endpoints/system.js:386 | "login_event" |
| 6 | Login and SSO screen | Browser session storage | JWT token, timestamp, and user stored in localStorage | scrive | frontend/src/pages/Login/SSO/simple.jsx:28 | window.localStorage.setItem(AUTH_TOKEN, res.token) |
| 7 | Login and SSO screen | Workspace chat | redirect to target workspace route | chiama | frontend/src/pages/Login/SSO/simple.jsx:49 | window.location.replace(redirectPath) |

### Document upload and collector parsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | End user, Workspace chat, Workspace and document routes, Collector hotdir and scratch storage, Collector HTTP client, Document processing routes, Server storage directory |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Workspace chat | Document upload dropzone |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Server storage directory | processed document JSON file saved in server/storage/documents |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | End user | Workspace chat | selected file uploaded in workspace document modal | attiva | frontend/src/components/Modals/ManageWorkspace/Documents/UploadFile/FileUploadProgress/index.jsx:56 | Workspace.uploadFile(slug, formData) |
| 2 | Workspace chat | Workspace and document routes | multipart file upload to POST /api/workspace/:slug/upload | chiama | frontend/src/models/workspace.js:296 | ${API_BASE}/workspace/${slug}/upload |
| 3 | Workspace and document routes | Collector hotdir and scratch storage | uploaded file persisted into collector/hotdir via multer | scrive | server/endpoints/workspaces.js:120 | app.post( |
| 4 | Workspace and document routes | Collector HTTP client | hotdir filename and processing options | chiama | server/endpoints/workspaces.js:156 | Collector.processDocument( |
| 5 | Collector HTTP client | Document processing routes | RSA-signed POST /process request to 127.0.0.1:8888 | chiama | server/utils/collectorApi/index.js:126 | ${this.endpoint}/process |
| 6 | Collector hotdir and scratch storage | Document processing routes | raw uploaded file read from hotdir | legge | collector/processSingleFile/index.js:25 | async function processSingleFile |
| 7 | Document processing routes | Server storage directory | normalized extracted document JSON written under server/storage/documents | scrive | collector/utils/files/index.js:120 | function writeToServerDocuments |

### Document embedding into workspace vector store

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | End user, Workspace chat, Workspace and document routes, Background worker scheduler, Server storage directory, Workspace document, Document vector, Vector store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Workspace chat | Save and Embed button in Manage Workspace modal |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Document vector | document chunks embedded in workspace vector namespace |
| state change | Workspace document | document linked to workspace in Prisma database |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | End user | Workspace chat | save and embed documents action | attiva | frontend/src/components/Modals/ManageWorkspace/Documents/index.jsx:89 | Workspace.modifyEmbeddings( |
| 2 | Workspace chat | Workspace and document routes | adds and deletes list on POST /api/workspace/:slug/update-embeddings | chiama | frontend/src/models/workspace.js:44 | ${API_BASE}/workspace/${slug}/update-embeddings |
| 3 | Workspace and document routes | Background worker scheduler | queued document paths dispatched to isolated embedding-worker process | chiama | server/endpoints/workspaces.js:277 | Document.addDocuments( |
| 4 | Server storage directory | Background worker scheduler | processed document text and metadata JSON | legge | server/jobs/embedding-worker.js:26 | fileData |
| 5 | Background worker scheduler | Vector store | chunked document text vectorized and upserted to namespace | chiama | server/models/documents.js:157 | VectorDb.addDocumentToNamespace( |
| 6 | Vector store | Document vector | stored vector embeddings and chunk payloads | scrive | server/utils/vectorDbProviders/lance/index.js:29 | path.resolve(basePath, "lancedb") |
| 7 | Background worker scheduler | Workspace document | workspace_documents and document_vectors rows created | scrive | server/models/documents.js:157 | addDocumentToNamespace( |

### Workspace RAG streaming chat

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | End user, Workspace chat, Chat and streaming routes, Workspace, Document vector, LLM and audio provider layer, Openai, Workspace chat and thread |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Workspace chat | Chat prompt input submit |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Workspace chat and thread | new workspace_chats row recorded |
| shown value | Workspace chat | streamed assistant reply with document citations |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | End user | Workspace chat | chat prompt submission | attiva | frontend/src/components/WorkspaceChat/ChatContainer/index.jsx:100 | const handleSubmit |
| 2 | Workspace chat | Chat and streaming routes | SSE POST /api/workspace/:slug/stream-chat with prompt and attachments | chiama | frontend/src/models/workspace.js:184 | fetchEventSource(`${API_BASE}/workspace/${slug}/stream-chat` |
| 3 | Workspace | Chat and streaming routes | workspace settings, prompt, and chat provider selection | legge | server/endpoints/chat.js:66 | streamChatWithWorkspace( |
| 4 | Document vector | Chat and streaming routes | top-N similar document chunks for RAG context | legge | server/utils/chats/stream.js:196 | VectorDb.performSimilaritySearch( |
| 5 | Chat and streaming routes | LLM and audio provider layer | assembled messages with retrieved context and chat history | chiama | server/utils/chats/stream.js:342 | LLMConnector.streamGetChatCompletion |
| 6 | LLM and audio provider layer | Openai | streaming chat completion request | chiama | server/utils/AiProviders/openAi/index.js:28 | new OpenAIApi( |
| 7 | Chat and streaming routes | Workspace chat and thread | prompt, streamed answer, and source citations saved | scrive | server/utils/chats/stream.js:375 | WorkspaceChats.new(completedChat) |
| 8 | Chat and streaming routes | Workspace chat | Server-Sent Events token chunks and citations | trasferisce | server/endpoints/chat.js:66 | streamChatWithWorkspace( |

### AI agent WebSocket session and tool execution

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | End user, Workspace chat, AI agent and MCP runtime, Workspace chat and thread, LLM and audio provider layer, External MCP servers, Gmail, Google Calendar, Microsoft Outlook |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | AI agent and MCP runtime | WS /api/agent-invocation/:uuid |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Workspace chat | live agent status updates and final synthesized response |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | End user | Workspace chat | @agent prompt invocation | attiva | frontend/src/components/WorkspaceChat/ChatContainer/index.jsx:100 | const handleSubmit |
| 2 | Workspace chat | AI agent and MCP runtime | WebSocket connection to WS /api/agent-invocation/:uuid | chiama | frontend/src/utils/chat/agent.js:107 | VITE_API_BASE |
| 3 | Workspace chat and thread | AI agent and MCP runtime | agent invocation UUID, prompt, and workspace context | legge | server/endpoints/agentWebsocket.js:31 | new AgentHandler( |
| 4 | AI agent and MCP runtime | LLM and audio provider layer | multi-turn tool-calling completions | chiama | server/endpoints/agentWebsocket.js:69 | agentHandler.startAgentCluster() |
| 5 | AI agent and MCP runtime | External MCP servers | MCP tool discovery and invocation over stdio, SSE, or HTTP | chiama | server/utils/MCP/hypervisor/index.js:486 | StdioClientTransport |
| 6 | AI agent and MCP runtime | Gmail | email search, draft, and send actions | chiama | server/utils/agents/aibitat/plugins/gmail/index.js:40 | GmailGetInbox |
| 7 | AI agent and MCP runtime | Google Calendar | calendar list and event creation actions | chiama | server/utils/agents/aibitat/plugins/google-calendar/index.js:21 | GCalListCalendars |
| 8 | AI agent and MCP runtime | Microsoft Outlook | Microsoft Graph inbox search and draft actions | chiama | server/utils/agents/aibitat/plugins/outlook/index.js:24 | OutlookGetInbox |
| 9 | AI agent and MCP runtime | Workspace chat | streamed thought traces, tool approvals, and final response | trasferisce | server/endpoints/agentWebsocket.js:29 | app.ws("/agent-invocation/:uuid" |

### Public embed chat widget conversation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | End user, Embed chat widget, Embed, extension and mobile APIs, Embed config and chat, Document vector, LLM and audio provider layer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Embed, extension and mobile APIs | POST /api/embed/:embedId/stream-chat |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Embed config and chat | embed_chats row created |
| shown value | Embed chat widget | streamed answer in third-party host page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | End user | Embed chat widget | visitor question entered in embedded widget | attiva | frontend/public/embed/anythingllm-chat-widget.min.js:37 | stream-chat |
| 2 | Embed chat widget | Embed, extension and mobile APIs | POST /api/embed/:embedId/stream-chat with sessionId and message | chiama | server/endpoints/embed/index.js:21 | "/embed/:embedId/stream-chat" |
| 3 | Embed config and chat | Embed, extension and mobile APIs | embed allowlist, rate limits, and workspace config | legge | server/endpoints/embed/index.js:21 | validEmbedConfig |
| 4 | Document vector | Embed, extension and mobile APIs | workspace RAG chunks | legge | server/utils/chats/embed.js:118 | VectorDb.performSimilaritySearch( |
| 5 | Embed, extension and mobile APIs | LLM and audio provider layer | embed prompt and retrieved context | chiama | server/utils/chats/embed.js:219 | LLMConnector.streamGetChatCompletion |
| 6 | Embed, extension and mobile APIs | Embed config and chat | embed chat transcript stored | scrive | server/utils/chats/embed.js:232 | EmbedChats.new( |
| 7 | Embed, extension and mobile APIs | Embed chat widget | streamed SSE reply chunks | trasferisce | server/endpoints/embed/index.js:42 | streamChatWithForEmbed( |

### OpenAI-compatible developer API chat

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | API client, Developer and OpenAI API, System setting and credential record, Document vector, LLM and audio provider layer, Workspace chat and thread |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Developer and OpenAI API | POST /api/v1/openai/chat/completions |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Workspace chat and thread | workspace_chats row saved |
| returned value | API client | OpenAI-compatible completion payload |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API client | Developer and OpenAI API | Bearer API key and OpenAI chat payload on POST /api/v1/openai/chat/completions | chiama | server/endpoints/api/openai/index.js:77 | "/v1/openai/chat/completions" |
| 2 | System setting and credential record | Developer and OpenAI API | API key validation against api_keys table | legge | server/utils/middleware/validApiKey.js:17 | ApiKey.get({ secret: bearerKey }) |
| 3 | Document vector | Developer and OpenAI API | workspace similarity search chunks | legge | server/utils/chats/openaiCompatible.js:141 | VectorDb.performSimilaritySearch( |
| 4 | Developer and OpenAI API | LLM and audio provider layer | chat completion request | chiama | server/utils/chats/openaiCompatible.js:222 | LLMConnector.getChatCompletion |
| 5 | Developer and OpenAI API | Workspace chat and thread | API chat record persisted | scrive | server/utils/chats/openaiCompatible.js:243 | WorkspaceChats.new( |
| 6 | Developer and OpenAI API | API client | OpenAI-formatted JSON or SSE completion response | trasferisce | server/endpoints/api/openai/index.js:77 | "/v1/openai/chat/completions" |

### External connector document ingestion

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Administrator, Workspace chat, Workspace and document routes, Collector HTTP client, Data connector routes, GitHub, Confluence, Youtube, Server storage directory |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Workspace and document routes | POST /api/ext/:repo_platform/repo, /api/ext/confluence, /api/ext/youtube/transcript |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Server storage directory | external source documents written to server/storage/documents |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Workspace chat | repository, wiki, or YouTube URL submitted in Data Connectors modal | attiva | frontend/src/models/dataConnector.js:29 | ${API_BASE}/ext/github/repo |
| 2 | Workspace chat | Workspace and document routes | connector request on POST /api/ext/* | chiama | server/endpoints/extensions/index.js:39 | "/ext/:repo_platform/repo" |
| 3 | Workspace and document routes | Collector HTTP client | forwarded connector payload | chiama | server/utils/collectorApi/index.js:265 | forwardExtensionRequest |
| 4 | Collector HTTP client | Data connector routes | RSA-signed POST /ext/* call to collector | chiama | server/utils/collectorApi/index.js:267 | fetch(`${this.endpoint}${endpoint}` |
| 5 | Data connector routes | GitHub | repository tree and file content fetch | chiama | collector/utils/extensions/RepoLoader/GithubRepo/RepoLoader/index.js:27 | https://api.github.com |
| 6 | Data connector routes | Confluence | Confluence space pages fetch | chiama | collector/utils/extensions/Confluence/index.js:52 | ConfluencePagesLoader |
| 7 | Data connector routes | Youtube | YouTube transcript fetch | chiama | collector/utils/extensions/YoutubeTranscript/index.js:101 | loadYouTubeTranscript |
| 8 | Data connector routes | Server storage directory | ingested external documents saved under server/storage/documents | scrive | collector/utils/extensions/RepoLoader/GithubRepo/index.js:74 | writeToServerDocuments( |

### Watched document live re-sync

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | operativo |
| nodes | Background worker scheduler, Workspace document, Collector HTTP client, Data connector routes, Vector store, Document vector |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Background worker scheduler | Hourly Bree sync-watched-documents job |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Document vector | stale workspace vectors replaced with fresh source content |
| state change | Workspace document | sync execution logged and next sync scheduled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Workspace document | Background worker scheduler | stale watched document queue entries due for refresh | legge | server/utils/BackgroundWorkers/index.js:58 | "sync-watched-documents" |
| 2 | Background worker scheduler | Collector HTTP client | resync request with original source metadata | chiama | server/jobs/sync-watched-documents.js:58 | collector.forwardExtensionRequest |
| 3 | Collector HTTP client | Data connector routes | RSA-signed POST /ext/resync-source-document | chiama | collector/extensions/index.js:16 | "/ext/resync-source-document" |
| 4 | Background worker scheduler | Vector store | re-embedded refreshed document content | chiama | server/jobs/sync-watched-documents.js:109 | vectorDatabase.addDocumentToNamespace |
| 5 | Vector store | Document vector | updated chunk vectors in namespace | scrive | server/jobs/sync-watched-documents.js:109 | addDocumentToNamespace( |
| 6 | Background worker scheduler | Workspace document | updated nextSyncAt and document_sync_executions run status | scrive | server/jobs/sync-watched-documents.js:271 | new CollectorApi() |

### Automated chat memory extraction

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | operativo |
| nodes | Background worker scheduler, Workspace chat and thread, Memory, LLM and audio provider layer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Background worker scheduler | Periodic Bree extract-memories job (default every 3hr) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Memory | extracted user/workspace memories stored |
| state change | Workspace chat and thread | processed chat turns flagged |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Workspace chat and thread | Background worker scheduler | unprocessed visible chat turns | legge | server/jobs/extract-memories.js:34 | WorkspaceChats.where( |
| 2 | Memory | Background worker scheduler | existing user and workspace memories for deduplication | legge | server/jobs/extract-memories.js:101 | Memory.forUserWorkspace( |
| 3 | Background worker scheduler | LLM and audio provider layer | conversation summary prompt for memory extraction | chiama | server/utils/BackgroundWorkers/index.js:49 | "extract-memories" |
| 4 | Background worker scheduler | Memory | newly extracted memories persisted | scrive | server/jobs/extract-memories.js:169 | Memory.applyExtractedMemories( |
| 5 | Background worker scheduler | Workspace chat and thread | processed chat turns marked memory_processed | scrive | server/jobs/extract-memories.js:181 | WorkspaceChats.markMemoryProcessed( |

### Telegram bot conversation

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale, operativo |
| nodes | End user, Telegram, Telegram and Web Push gateways, Background worker scheduler, LLM and audio provider layer, Workspace chat and thread |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Telegram and Web Push gateways | Incoming Telegram Bot API message event |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Telegram | reply sent back to approved Telegram user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | End user | Telegram | message sent to configured Telegram bot | attiva | server/utils/telegramBot/index.js:481 | this.#bot.on("message" |
| 2 | Telegram | Telegram and Web Push gateways | long-polled message update | chiama | server/utils/telegramBot/index.js:481 | this.#bot.on("message" |
| 3 | Telegram and Web Push gateways | Background worker scheduler | forked handle-telegram-chat worker process | chiama | server/utils/telegramBot/index.js:504 | handle-telegram-chat.js |
| 4 | Background worker scheduler | LLM and audio provider layer | chat or agent completion | chiama | server/utils/telegramBot/index.js:504 | handle-telegram-chat.js |
| 5 | Background worker scheduler | Workspace chat and thread | conversation turn persisted | scrive | server/utils/telegramBot/index.js:522 | worker.on("message" |
| 6 | Telegram and Web Push gateways | Telegram | formatted bot reply and generated files | chiama | server/utils/telegramBot/index.js:115 | new TelegramBot( |

### Scheduled agent job execution and Web Push alert

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | Background worker scheduler, Scheduled job and run, AI agent and MCP runtime, Telegram and Web Push gateways, Push notification service worker, End user |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Background worker scheduler | Cron timer or manual trigger for scheduled_jobs entry |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Scheduled job and run | scheduled_job_runs record updated with execution trace |
| shown value | End user | Web Push desktop notification |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Scheduled job and run | Background worker scheduler | cron-triggered scheduled job prompt and tool list | legge | server/jobs/run-scheduled-job.js:37 | ScheduledJob.get( |
| 2 | Background worker scheduler | Scheduled job and run | run status transitioned queued to running and completed trace saved | scrive | server/jobs/run-scheduled-job.js:47 | ScheduledJobRun.markRunning |
| 3 | Background worker scheduler | AI agent and MCP runtime | ephemeral agent run of scheduled prompt | chiama | server/jobs/run-scheduled-job.js:62 | new EphemeralAgentHandler( |
| 4 | Background worker scheduler | Telegram and Web Push gateways | completed job summary notification | chiama | server/jobs/run-scheduled-job.js:129 | sendWebPushNotification( |
| 5 | Telegram and Web Push gateways | Push notification service worker | VAPID-signed Web Push notification payload | chiama | server/utils/PushNotifications/index.js:184 | .sendNotification( |
| 6 | Push notification service worker | End user | browser notification banner | trasferisce | frontend/public/service-workers/push-notifications.js:15 | self.registration.showNotification |

### Community Hub item import

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Administrator, Admin and system settings, Admin and governance routes, AnythingLLM Community Hub, System setting and credential record, Server storage directory |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Admin and governance routes | POST /api/community-hub/import |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Server storage directory | Community Hub agent skill or flow installed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Admin and system settings | explore or import item by Community Hub ID | attiva | frontend/src/models/communityHub.js:54 | ${API_BASE}/community-hub/import |
| 2 | Admin and system settings | Admin and governance routes | POST /api/community-hub/import with importId | chiama | server/endpoints/communityHub.js:131 | "/community-hub/import" |
| 3 | System setting and credential record | Admin and governance routes | optional Community Hub connection key | legge | server/models/communityHub.js:78 | SystemSettings.hubSettings() |
| 4 | Admin and governance routes | AnythingLLM Community Hub | GET /v1/explore or /{entityType}/{entityId}/pull | chiama | server/models/communityHub.js:80 | ${this.apiBase}/${entityType}/${entityId}/pull |
| 5 | Admin and governance routes | Server storage directory | imported agent plugin or agent flow bundle written to storage/plugins | scrive | server/endpoints/communityHub.js:140 | CommunityHub. |

### Browser extension and mobile pairing

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | End user, Browser extension, Mobile device, Embed, extension and mobile APIs, System setting and credential record, Collector HTTP client, Document processing routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Embed, extension and mobile APIs | POST /api/browser-extension/embed-content |
| rotta | Embed, extension and mobile APIs | POST /api/mobile/register |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | System setting and credential record | mobile device registered pending approval |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | End user | Browser extension | clip current web page to workspace | attiva | server/endpoints/browserExtension.js:112 | "/browser-extension/embed-content" |
| 2 | Browser extension | Embed, extension and mobile APIs | POST /api/browser-extension/embed-content with extension Bearer key | chiama | server/endpoints/browserExtension.js:112 | "/browser-extension/embed-content" |
| 3 | System setting and credential record | Embed, extension and mobile APIs | extension API key validation | legge | server/utils/middleware/validBrowserExtensionApiKey.js:21 | BrowserExtensionApiKey.validate |
| 4 | Embed, extension and mobile APIs | Collector HTTP client | raw page text forwarded for document conversion | chiama | server/endpoints/browserExtension.js:127 | new CollectorApi() |
| 5 | Collector HTTP client | Document processing routes | RSA-signed POST /process-raw-text | chiama | server/utils/collectorApi/index.js:202 | ${this.endpoint}/process-raw-text |
| 6 | Mobile device | Embed, extension and mobile APIs | device registration on POST /api/mobile/register | chiama | server/endpoints/mobile/index.js:122 | "/mobile/register" |
| 7 | Embed, extension and mobile APIs | System setting and credential record | desktop_mobile_devices pairing entry created | scrive | server/endpoints/mobile/index.js:127 | MobileDevice.create( |

### Administrator user, invite and API key provisioning

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Admin and system settings, Admin and governance routes, User, System setting and credential record |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin and system settings | Admin Users, Invites, or API Keys creation modal |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | user account added |
| state change | System setting and credential record | invite code or developer API key persisted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Admin and system settings | create user, invite, or developer API key | attiva | frontend/src/models/admin.js:19 | ${API_BASE}/admin/users/new |
| 2 | Admin and system settings | Admin and governance routes | admin POST /api/admin/users/new, /invite/new, /generate-api-key | chiama | frontend/src/models/admin.js:209 | ${API_BASE}/admin/generate-api-key |
| 3 | Admin and governance routes | User | new user record persisted | scrive | server/endpoints/admin.js:68 | User.create( |
| 4 | Admin and governance routes | System setting and credential record | invite code or generated API key stored | scrive | server/endpoints/admin.js:536 | ApiKey.create( |

### Server boot, RSA key handshake and anonymous telemetry

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Auth and system routes, Collector HTTP client, Server storage directory, Background worker scheduler, Telegram and Web Push gateways, Telemetry client, PostHog |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Auth and system routes | Express server bootHTTP / bootSSL callback |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Server storage directory | fresh RSA IPC keypair written |
| state change | Background worker scheduler | periodic workers started |
| state change | PostHog | anonymous server_boot event recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Auth and system routes | Collector HTTP client | boot-time generation of rolling RSA IPC keypair | chiama | server/utils/boot/index.js:72 | new CommunicationKey(true) |
| 2 | Collector HTTP client | Server storage directory | ipc-priv.pem and ipc-pub.pem written to storage/comkey | scrive | server/utils/comKey/index.js:41 | crypto.generateKeyPairSync("rsa" |
| 3 | Auth and system routes | Background worker scheduler | Bree scheduler boot for cleanup, sync, memory, and cron jobs | chiama | server/utils/boot/index.js:74 | new BackgroundService().boot() |
| 4 | Auth and system routes | Telegram and Web Push gateways | VAPID Web Push initialization and Telegram bot boot if active | chiama | server/utils/boot/index.js:77 | TelegramBotService.bootIfActive() |
| 5 | Auth and system routes | Telemetry client | server_boot telemetry event with git version | chiama | server/utils/telemetry/index.js:27 | Telemetry.sendTelemetry("server_boot" |
| 6 | Telemetry client | PostHog | anonymized usage event when telemetry enabled in production | chiama | server/models/telemetry.js:52 | new PostHog(this.pubkey) |

### CI verification and multi-platform Docker image release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, CI/CD workflows, Github Actions, Docker image and Compose, Docker Hub, GitHub Container Registry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI/CD workflows | Pull request, push to master, or published release |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Docker Hub | updated multi-arch release image pushed |
| state change | GitHub Container Registry | updated release or pr-N QA image pushed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | CI/CD workflows | pull request, push to master, or GitHub release event | attiva | .github/workflows/run-tests.yaml:8 | pull_request: |
| 2 | CI/CD workflows | Github Actions | test, lint, package-version, translation, and build workflows | chiama | .github/workflows/run-tests.yaml:76 | run: yarn test |
| 3 | Github Actions | Docker image and Compose | multi-platform linux/amd64 and linux/arm64 build from docker/Dockerfile | chiama | .github/workflows/build-and-push-image.yaml:91 | file: ./docker/Dockerfile |
| 4 | Docker image and Compose | Docker Hub | base images pulled and mintplexlabs/anythingllm published | trasferisce | .github/workflows/build-and-push-image.yaml:79 | mintplexlabs/anythingllm |
| 5 | Docker image and Compose | GitHub Container Registry | release and per-PR QA images pushed to ghcr.io | trasferisce | .github/workflows/build-qa-tag.yaml:51 | registry: ghcr.io |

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
| npm-package | server | server/package.json |
| npm-package | frontend | frontend/package.json |
| npm-package | collector | collector/package.json |
| helm-chart | cloud-deployments/helm/charts/anythingllm | cloud-deployments/helm/charts/anythingllm/Chart.yaml |
| terraform-module | cloud-deployments/digitalocean/terraform | cloud-deployments/digitalocean/terraform/main.tf |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| anything-llm | . | yarn | package.json |  | javascript, shell, dockerfile, yaml, markdown | `[{"tool": "node", "version": "v24.22.2", "declared_in": ".nvmrc"}, {"tool": "node", "version": ">=18", "declared_in": "package.json"}, {"tool": "yarn", "version": "1.22.19", "declared_in": "docker/Dockerfile"}, {"tool": "uv", "version": "0.6.10", "declared_in": "docker/Dockerfile"}]` | nodejs, yarn, jest, concurrently, eslint, docker, docker-compose, github-actions | `{"command": "yarn dev", "declared_in": "package.json:29"}` | `{"command": "yarn test", "declared_in": "package.json:21", "runner": "jest", "source": "project"}` |
| anything-llm-server | server | yarn | server/package.json | server/yarn.lock | javascript, sql, prisma, css, html | `[{"tool": "node", "version": "v18.18.0", "declared_in": "server/.nvmrc"}, {"tool": "node", "version": ">=18.12.1", "declared_in": "server/package.json"}]` | nodejs, express, express-ws, prisma, sqlite, postgresql, lancedb, pinecone, chromadb, qdrant, weaviate, milvus, langchain, openai, anthropic, ollama, mcp, bree, jsonwebtoken, bcryptjs, multer, swagger, posthog, telegram, web-push, winston, nodemon, eslint | `{"command": "yarn dev", "declared_in": "server/package.json:13", "port": 3001}` |  |
| anything-llm-frontend | frontend | yarn | frontend/package.json | frontend/yarn.lock | javascript, jsx, html, css | `[{"tool": "node", "version": "v18.18.0", "declared_in": "frontend/.nvmrc"}]` | react, react-router-dom, vite, tailwindcss, postcss, i18next, recharts, tremor, markdown-it, katex, onnxruntime-web, fetch-event-source, eslint | `{"command": "yarn dev", "declared_in": "frontend/package.json:8", "port": 3000}` |  |
| anything-llm-document-collector | collector | yarn | collector/package.json | collector/yarn.lock | javascript | `[{"tool": "node", "version": "v18.18.0", "declared_in": "collector/.nvmrc"}, {"tool": "node", "version": ">=18.12.1", "declared_in": "collector/package.json"}]` | nodejs, express, puppeteer, tesseract.js, pdf-parse, mammoth, officeparser, sharp, langchain, openai, transformers, youtubei.js, winston, nodemon, eslint | `{"command": "yarn dev", "declared_in": "collector/package.json:13", "port": 8888}` |  |
| anythingllm | cloud-deployments/helm/charts/anythingllm | helm | cloud-deployments/helm/charts/anythingllm/Chart.yaml |  | yaml, go template |  | helm, kubernetes |  |  |
|  | cloud-deployments/digitalocean/terraform | terraform | cloud-deployments/digitalocean/terraform/main.tf |  | hcl | `[{"tool": "terraform", "version": ">= 1.0.0", "declared_in": "cloud-deployments/digitalocean/terraform/main.tf"}]` | terraform, digitalocean |  |  |

## 7. Edges between modules

| kind | from | to | declared_in |
| --- | --- | --- | --- |
| orchestrates | anything-llm | anything-llm-server | package.json:26 |
| orchestrates | anything-llm | anything-llm-frontend | package.json:28 |
| orchestrates | anything-llm | anything-llm-document-collector | package.json:27 |
| tests | anything-llm | anything-llm-server | jest.config.cjs:2 |
| tests | anything-llm | anything-llm-document-collector | jest.config.cjs:2 |
| http-and-websocket-client | anything-llm-frontend | anything-llm-server | frontend/src/utils/constants.js:1 |
| build-assets-target | anything-llm-frontend | anything-llm-server | docker/Dockerfile:173 |
| http-client | anything-llm-server | anything-llm-document-collector | server/utils/collectorApi/index.js:54 |
| shared-storage | anything-llm-server | anything-llm-document-collector | server/utils/files/index.js:21 |
| shared-storage | anything-llm-document-collector | anything-llm-server | collector/utils/files/index.js:120 |

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
|  | database | server/prisma/schema.prisma:14 | sqlite | server/utils/prisma/index.js |  |
|  | database | server/package.json:27 | lancedb | server/utils/vectorDbProviders/lance/index.js |  |
|  | database | server/prisma/schema.prisma:10, server/package.json:85 | postgresql | server/utils/vectorDbProviders/pgvector/index.js, server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/Postgresql.js |  |
|  | database | server/package.json:79 | mysql | server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/MySQL.js |  |
|  | database | server/package.json:77 | mssql | server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/MSSQL.js |  |
|  | database | server/package.json:52 | chromadb | server/utils/vectorDbProviders/chroma/index.js |  |
|  | database | server/package.json:37 | pinecone | server/utils/vectorDbProviders/pinecone/index.js |  |
|  | database | server/package.json:39 | qdrant | server/utils/vectorDbProviders/qdrant/index.js |  |
|  | database | server/package.json:99 | weaviate | server/utils/vectorDbProviders/weaviate/index.js |  |
|  | database | server/package.json:42 | milvusdb | server/utils/vectorDbProviders/milvus/index.js, server/utils/vectorDbProviders/zilliz/index.js |  |
|  | database | server/package.json:25 | datastax | server/utils/vectorDbProviders/astra/index.js |  |
|  | servizio o API | server/package.json:82, collector/package.json:38 | openai | server/utils/AiProviders/openAi/index.js, collector/utils/WhisperProviders/OpenAiWhisper.js |  |
|  | servizio o API | server/package.json:23 | anthropic | server/utils/AiProviders/anthropic/index.js |  |
|  | servizio o API | server/utils/AiProviders/gemini/index.js:1 | geminiai | server/utils/AiProviders/gemini/index.js |  |
|  | servizio o API | server/utils/AiProviders/azureOpenAi/index.js:1 | azure.openai | server/utils/AiProviders/azureOpenAi/index.js |  |
|  | servizio o API | server/utils/AiProviders/bedrock/index.js:1 | aws.bedrock | server/utils/AiProviders/bedrock/index.js |  |
|  | servizio o API | server/utils/AiProviders/vertex/index.js:1 | gcp.vertex | server/utils/AiProviders/vertex/index.js |  |
|  | servizio o API | server/package.json:81 | ollama | server/utils/AiProviders/ollama/index.js |  |
|  | servizio o API | server/utils/AiProviders/mistral/index.js:1 | mistralai | server/utils/AiProviders/mistral/index.js |  |
|  | servizio o API | server/utils/AiProviders/cohere/index.js:1 | cohereai | server/utils/AiProviders/cohere/index.js |  |
|  | servizio o API | server/utils/AiProviders/groq/index.js:1 | groq | server/utils/AiProviders/groq/index.js |  |
|  | servizio o API | server/utils/AiProviders/perplexity/index.js:1 | perplexityai | server/utils/AiProviders/perplexity/index.js |  |
|  | servizio o API | server/utils/AiProviders/deepseek/index.js:1 | deepseek | server/utils/AiProviders/deepseek/index.js |  |
|  | servizio o API | server/utils/AiProviders/openRouter/index.js:1 | openrouter | server/utils/AiProviders/openRouter/index.js |  |
|  | servizio o API | server/utils/AiProviders/xai/index.js:1 | xai | server/utils/AiProviders/xai/index.js |  |
|  | servizio o API | server/package.json:59 | elevenlabs | server/utils/TextToSpeech/elevenLabs/index.js |  |
|  | servizio o API | server/utils/SpeechToText/deepgram/index.js:1 | deepgram | server/utils/SpeechToText/deepgram/index.js |  |
|  | servizio o API | server/package.json:88 | posthog | server/models/telemetry.js |  |
|  | servizio o API | server/package.json:80 | telegram | server/utils/telegramBot/index.js |  |
|  | servizio o API | collector/utils/extensions/RepoLoader/GithubRepo/RepoLoader/index.js:27 | github | collector/utils/extensions/RepoLoader/GithubRepo/RepoLoader/index.js |  |
|  | servizio o API | collector/utils/extensions/RepoLoader/GitlabRepo/RepoLoader/index.js:1 | gitlab | collector/utils/extensions/RepoLoader/GitlabRepo/RepoLoader/index.js |  |
|  | servizio o API | collector/utils/extensions/RepoLoader/GiteaRepo/RepoLoader/index.js:1 | gitea | collector/utils/extensions/RepoLoader/GiteaRepo/RepoLoader/index.js |  |
|  | servizio o API | collector/utils/extensions/Confluence/index.js:52 | atlassian.confluence | collector/utils/extensions/Confluence/index.js |  |
|  | servizio o API | collector/package.json:51 | youtube | collector/utils/extensions/YoutubeTranscript/index.js |  |
|  | servizio o API | server/utils/agents/aibitat/plugins/gmail/index.js:33 | google.gmail | server/utils/agents/aibitat/plugins/gmail/index.js |  |
|  | servizio o API | server/utils/agents/aibitat/plugins/google-calendar/index.js:14 | google.calendar | server/utils/agents/aibitat/plugins/google-calendar/index.js |  |
|  | servizio o API | server/endpoints/utils/outlookAgentUtils.js:22 | microsoft.outlook | server/endpoints/utils/outlookAgentUtils.js, server/utils/agents/aibitat/plugins/outlook/index.js |  |
| AnythingLLM Community Hub | servizio o API | server/models/communityHub.js:11 |  | server/models/communityHub.js | https://hub.external.anythingllm.com/v1 |
| External MCP servers | servizio o API | server/package.json:36, server/utils/MCP/hypervisor/index.js:486 |  | server/utils/MCP/hypervisor/index.js |  |
|  | servizio o API | server/utils/agents/aibitat/plugins/web-browsing.js:1819 | firecrawl | server/utils/agents/aibitat/plugins/web-browsing.js |  |
|  | servizio o API | cloud-deployments/huggingface-spaces/Dockerfile:21 | huggingface | cloud-deployments/huggingface-spaces/Dockerfile |  |
|  | servizio o API | cloud-deployments/digitalocean/terraform/main.tf:12 | digitalocean | cloud-deployments/digitalocean/terraform/main.tf |  |
|  | altro | docker/Dockerfile:2, .github/workflows/build-and-push-image.yaml:79 | docker-hub | docker/Dockerfile, .github/workflows/build-and-push-image.yaml |  |
| GitHub Container Registry | altro | .github/workflows/build-and-push-image.yaml:70 |  | .github/workflows/build-and-push-image.yaml, .github/workflows/build-qa-tag.yaml | https://ghcr.io |
|  | servizio o API | .github/workflows/run-tests.yaml:1 | github.actions | .github/workflows/run-tests.yaml, .github/workflows/lint.yaml, .github/workflows/build-and-push-image.yaml |  |

## 9. Entry points

### route

| module | method | path | at | literal | prefix_at |
| --- | --- | --- | --- | --- | --- |
| anything-llm-server | GET | /api/admin/users | server/endpoints/admin.js:39 | /admin/users | server/index.js:98 |
| anything-llm-server | POST | /api/admin/users/new | server/endpoints/admin.js:53 | /admin/users/new | server/index.js:98 |
| anything-llm-server | POST | /api/admin/user/:id | server/endpoints/admin.js:89 | /admin/user/:id | server/index.js:98 |
| anything-llm-server | DELETE | /api/admin/user/:id | server/endpoints/admin.js:136 | /admin/user/:id | server/index.js:98 |
| anything-llm-server | GET | /api/admin/invites | server/endpoints/admin.js:169 | /admin/invites | server/index.js:98 |
| anything-llm-server | POST | /api/admin/invite/new | server/endpoints/admin.js:183 | /admin/invite/new | server/index.js:98 |
| anything-llm-server | DELETE | /api/admin/invite/:id | server/endpoints/admin.js:215 | /admin/invite/:id | server/index.js:98 |
| anything-llm-server | GET | /api/admin/workspaces | server/endpoints/admin.js:235 | /admin/workspaces | server/index.js:98 |
| anything-llm-server | GET | /api/admin/workspaces/:workspaceId/users | server/endpoints/admin.js:249 | /admin/workspaces/:workspaceId/users | server/index.js:98 |
| anything-llm-server | POST | /api/admin/workspaces/new | server/endpoints/admin.js:264 | /admin/workspaces/new | server/index.js:98 |
| anything-llm-server | POST | /api/admin/workspaces/:workspaceId/update-users | server/endpoints/admin.js:283 | /admin/workspaces/:workspaceId/update-users | server/index.js:98 |
| anything-llm-server | DELETE | /api/admin/workspaces/:id | server/endpoints/admin.js:302 | /admin/workspaces/:id | server/index.js:98 |
| anything-llm-server | GET | /api/admin/system-preferences-for | server/endpoints/admin.js:338 | /admin/system-preferences-for | server/index.js:98 |
| anything-llm-server | POST | /api/admin/system-preferences | server/endpoints/admin.js:472 | /admin/system-preferences | server/index.js:98 |
| anything-llm-server | GET | /api/admin/api-keys | server/endpoints/admin.js:510 | /admin/api-keys | server/index.js:98 |
| anything-llm-server | POST | /api/admin/generate-api-key | server/endpoints/admin.js:530 | /admin/generate-api-key | server/index.js:98 |
| anything-llm-server | DELETE | /api/admin/delete-api-key/:id | server/endpoints/admin.js:554 | /admin/delete-api-key/:id | server/index.js:98 |
| anything-llm-server | GET | /api/agent-skills/generated-files/:filename | server/endpoints/agentFileServer.js:25 | /agent-skills/generated-files/:filename | server/index.js:98 |
| anything-llm-server | GET | /api/image-generation/generated-images/:filename | server/endpoints/agentFileServer.js:31 | /image-generation/generated-images/:filename | server/index.js:98 |
| anything-llm-server | POST | /api/agent-flows/save | server/endpoints/agentFlows.js:14 | /agent-flows/save | server/index.js:98 |
| anything-llm-server | GET | /api/agent-flows/list | server/endpoints/agentFlows.js:55 | /agent-flows/list | server/index.js:98 |
| anything-llm-server | GET | /api/agent-flows/:uuid | server/endpoints/agentFlows.js:76 | /agent-flows/:uuid | server/index.js:98 |
| anything-llm-server | POST | /api/agent-flows/:uuid/run | server/endpoints/agentFlows.js:105 | /agent-flows/:uuid/run | server/index.js:98 |
| anything-llm-server | DELETE | /api/agent-flows/:uuid | server/endpoints/agentFlows.js:139 | /agent-flows/:uuid | server/index.js:98 |
| anything-llm-server | POST | /api/agent-flows/:uuid/toggle | server/endpoints/agentFlows.js:168 | /agent-flows/:uuid/toggle | server/index.js:98 |
| anything-llm-server | GET | /api/agent-skills/filesystem-agent/is-available | server/endpoints/agentSkillWhitelist.js:22 | /agent-skills/filesystem-agent/is-available | server/index.js:98 |
| anything-llm-server | GET | /api/agent-skills/create-files-agent/is-available | server/endpoints/agentSkillWhitelist.js:40 | /agent-skills/create-files-agent/is-available | server/index.js:98 |
| anything-llm-server | GET | /api/agent-skills/image-generation/is-available | server/endpoints/agentSkillWhitelist.js:58 | /agent-skills/image-generation/is-available | server/index.js:98 |
| anything-llm-server | GET | /api/agent-skills/custom-skills-and-mcp/is-available | server/endpoints/agentSkillWhitelist.js:75 | /agent-skills/custom-skills-and-mcp/is-available | server/index.js:98 |
| anything-llm-server | POST | /api/agent-skills/whitelist/add | server/endpoints/agentSkillWhitelist.js:92 | /agent-skills/whitelist/add | server/index.js:98 |
| anything-llm-server | WS | /api/agent-invocation/:uuid | server/endpoints/agentWebsocket.js:29 | /agent-invocation/:uuid | server/index.js:98 |
| anything-llm-server | GET | /api/v1/admin/is-multi-user-mode | server/endpoints/api/admin/index.js:15 | /v1/admin/is-multi-user-mode | server/index.js:98 |
| anything-llm-server | GET | /api/v1/admin/users | server/endpoints/api/admin/index.js:41 | /v1/admin/users | server/index.js:98 |
| anything-llm-server | POST | /api/v1/admin/users/new | server/endpoints/api/admin/index.js:85 | /v1/admin/users/new | server/index.js:98 |
| anything-llm-server | POST | /api/v1/admin/users/:id | server/endpoints/api/admin/index.js:143 | /v1/admin/users/:id | server/index.js:98 |
| anything-llm-server | DELETE | /api/v1/admin/users/:id | server/endpoints/api/admin/index.js:221 | /v1/admin/users/:id | server/index.js:98 |
| anything-llm-server | GET | /api/v1/admin/invites | server/endpoints/api/admin/index.js:275 | /v1/admin/invites | server/index.js:98 |
| anything-llm-server | POST | /api/v1/admin/invite/new | server/endpoints/api/admin/index.js:321 | /v1/admin/invite/new | server/index.js:98 |
| anything-llm-server | DELETE | /api/v1/admin/invite/:id | server/endpoints/api/admin/index.js:380 | /v1/admin/invite/:id | server/index.js:98 |
| anything-llm-server | GET | /api/v1/admin/workspaces/:workspaceId/users | server/endpoints/api/admin/index.js:447 | /v1/admin/workspaces/:workspaceId/users | server/index.js:98 |
| anything-llm-server | POST | /api/v1/admin/workspaces/:workspaceId/update-users | server/endpoints/api/admin/index.js:502 | /v1/admin/workspaces/:workspaceId/update-users | server/index.js:98 |
| anything-llm-server | POST | /api/v1/admin/workspaces/:workspaceSlug/manage-users | server/endpoints/api/admin/index.js:569 | /v1/admin/workspaces/:workspaceSlug/manage-users | server/index.js:98 |
| anything-llm-server | POST | /api/v1/admin/workspace-chats | server/endpoints/api/admin/index.js:684 | /v1/admin/workspace-chats | server/index.js:98 |
| anything-llm-server | POST | /api/v1/admin/preferences | server/endpoints/api/admin/index.js:740 | /v1/admin/preferences | server/index.js:98 |
| anything-llm-server | GET | /api/v1/auth | server/endpoints/api/auth/index.js:6 | /v1/auth | server/index.js:98 |
| anything-llm-server | POST | /api/v1/document/upload | server/endpoints/api/document/index.js:53 | /v1/document/upload | server/index.js:98 |
| anything-llm-server | POST | /api/v1/document/upload/:folderName | server/endpoints/api/document/index.js:184 | /v1/document/upload/:folderName | server/index.js:98 |
| anything-llm-server | POST | /api/v1/document/upload-link | server/endpoints/api/document/index.js:339 | /v1/document/upload-link | server/index.js:98 |
| anything-llm-server | POST | /api/v1/document/raw-text | server/endpoints/api/document/index.js:521 | /v1/document/raw-text | server/index.js:98 |
| anything-llm-server | GET | /api/v1/documents | server/endpoints/api/document/index.js:669 | /v1/documents | server/index.js:98 |
| anything-llm-server | GET | /api/v1/documents/folder/:folderName | server/endpoints/api/document/index.js:726 | /v1/documents/folder/:folderName | server/index.js:98 |
| anything-llm-server | GET | /api/v1/document/accepted-file-types | server/endpoints/api/document/index.js:811 | /v1/document/accepted-file-types | server/index.js:98 |
| anything-llm-server | GET | /api/v1/document/metadata-schema | server/endpoints/api/document/index.js:868 | /v1/document/metadata-schema | server/index.js:98 |
| anything-llm-server | GET | /api/v1/document/:docName | server/endpoints/api/document/index.js:919 | /v1/document/:docName | server/index.js:98 |
| anything-llm-server | POST | /api/v1/document/create-folder | server/endpoints/api/document/index.js:975 | /v1/document/create-folder | server/index.js:98 |
| anything-llm-server | DELETE | /api/v1/document/remove-folder | server/endpoints/api/document/index.js:1049 | /v1/document/remove-folder | server/index.js:98 |
| anything-llm-server | POST | /api/v1/document/move-files | server/endpoints/api/document/index.js:1108 | /v1/document/move-files | server/index.js:98 |
| anything-llm-server | GET | /api/v1/document/generated-files/:filename | server/endpoints/api/document/index.js:1220 | /v1/document/generated-files/:filename | server/index.js:98 |
| anything-llm-server | GET | /api/v1/embed | server/endpoints/api/embed/index.js:10 | /v1/embed | server/index.js:98 |
| anything-llm-server | GET | /api/v1/embed/:embedUuid/chats | server/endpoints/api/embed/index.js:79 | /v1/embed/:embedUuid/chats | server/index.js:98 |
| anything-llm-server | GET | /api/v1/embed/:embedUuid/chats/:sessionUuid | server/endpoints/api/embed/index.js:141 | /v1/embed/:embedUuid/chats/:sessionUuid | server/index.js:98 |
| anything-llm-server | POST | /api/v1/embed/new | server/endpoints/api/embed/index.js:201 | /v1/embed/new | server/index.js:98 |
| anything-llm-server | POST | /api/v1/embed/:embedUuid | server/endpoints/api/embed/index.js:287 | /v1/embed/:embedUuid | server/index.js:98 |
| anything-llm-server | DELETE | /api/v1/embed/:embedUuid | server/endpoints/api/embed/index.js:358 | /v1/embed/:embedUuid | server/index.js:98 |
| anything-llm-server | GET | /api/v1/mcp-servers | server/endpoints/api/mcpServers/index.js:8 | /v1/mcp-servers | server/index.js:98 |
| anything-llm-server | POST | /api/v1/mcp-servers/new | server/endpoints/api/mcpServers/index.js:48 | /v1/mcp-servers/new | server/index.js:98 |
| anything-llm-server | POST | /api/v1/mcp-servers/reload | server/endpoints/api/mcpServers/index.js:108 | /v1/mcp-servers/reload | server/index.js:98 |
| anything-llm-server | POST | /api/v1/mcp-servers/:name/update | server/endpoints/api/mcpServers/index.js:139 | /v1/mcp-servers/:name/update | server/index.js:98 |
| anything-llm-server | POST | /api/v1/mcp-servers/:name/toggle | server/endpoints/api/mcpServers/index.js:209 | /v1/mcp-servers/:name/toggle | server/index.js:98 |
| anything-llm-server | POST | /api/v1/mcp-servers/:name/toggle-tool | server/endpoints/api/mcpServers/index.js:252 | /v1/mcp-servers/:name/toggle-tool | server/index.js:98 |
| anything-llm-server | DELETE | /api/v1/mcp-servers/:name | server/endpoints/api/mcpServers/index.js:322 | /v1/mcp-servers/:name | server/index.js:98 |
| anything-llm-server | GET | /api/v1/openai/models | server/endpoints/api/openai/index.js:19 | /v1/openai/models | server/index.js:98 |
| anything-llm-server | POST | /api/v1/openai/chat/completions | server/endpoints/api/openai/index.js:77 | /v1/openai/chat/completions | server/index.js:98 |
| anything-llm-server | POST | /api/v1/openai/images/generations | server/endpoints/api/openai/index.js:196 | /v1/openai/images/generations | server/index.js:98 |
| anything-llm-server | POST | /api/v1/openai/embeddings | server/endpoints/api/openai/index.js:291 | /v1/openai/embeddings | server/index.js:98 |
| anything-llm-server | GET | /api/v1/openai/vector_stores | server/endpoints/api/openai/index.js:358 | /v1/openai/vector_stores | server/index.js:98 |
| anything-llm-server | GET | /api/v1/system/env-dump | server/endpoints/api/system/index.js:18 | /v1/system/env-dump | server/index.js:98 |
| anything-llm-server | GET | /api/v1/system | server/endpoints/api/system/index.js:39 | /v1/system | server/index.js:98 |
| anything-llm-server | GET | /api/v1/system/vector-count | server/endpoints/api/system/index.js:76 | /v1/system/vector-count | server/index.js:98 |
| anything-llm-server | POST | /api/v1/system/update-env | server/endpoints/api/system/index.js:109 | /v1/system/update-env | server/index.js:98 |
| anything-llm-server | GET | /api/v1/system/export-chats | server/endpoints/api/system/index.js:158 | /v1/system/export-chats | server/index.js:98 |
| anything-llm-server | DELETE | /api/v1/system/remove-documents | server/endpoints/api/system/index.js:220 | /v1/system/remove-documents | server/index.js:98 |
| anything-llm-server | GET | /api/v1/users | server/endpoints/api/userManagement/index.js:12 | /v1/users | server/index.js:98 |
| anything-llm-server | GET | /api/v1/users/:id/issue-auth-token | server/endpoints/api/userManagement/index.js:68 | /v1/users/:id/issue-auth-token | server/index.js:98 |
| anything-llm-server | POST | /api/v1/workspace/new | server/endpoints/api/workspace/index.js:28 | /v1/workspace/new | server/index.js:98 |
| anything-llm-server | GET | /api/v1/workspaces | server/endpoints/api/workspace/index.js:109 | /v1/workspaces | server/index.js:98 |
| anything-llm-server | GET | /api/v1/workspace/:slug | server/endpoints/api/workspace/index.js:163 | /v1/workspace/:slug | server/index.js:98 |
| anything-llm-server | DELETE | /api/v1/workspace/:slug | server/endpoints/api/workspace/index.js:229 | /v1/workspace/:slug | server/index.js:98 |
| anything-llm-server | POST | /api/v1/workspace/:slug/update | server/endpoints/api/workspace/index.js:280 | /v1/workspace/:slug/update | server/index.js:98 |
| anything-llm-server | GET | /api/v1/workspace/:slug/chats | server/endpoints/api/workspace/index.js:361 | /v1/workspace/:slug/chats | server/index.js:98 |
| anything-llm-server | POST | /api/v1/workspace/:slug/update-embeddings | server/endpoints/api/workspace/index.js:458 | /v1/workspace/:slug/update-embeddings | server/index.js:98 |
| anything-llm-server | POST | /api/v1/workspace/:slug/update-pin | server/endpoints/api/workspace/index.js:535 | /v1/workspace/:slug/update-pin | server/index.js:98 |
| anything-llm-server | POST | /api/v1/workspace/:slug/chat | server/endpoints/api/workspace/index.js:604 | /v1/workspace/:slug/chat | server/index.js:98 |
| anything-llm-server | POST | /api/v1/workspace/:slug/stream-chat | server/endpoints/api/workspace/index.js:738 | /v1/workspace/:slug/stream-chat | server/index.js:98 |
| anything-llm-server | POST | /api/v1/workspace/:slug/vector-search | server/endpoints/api/workspace/index.js:900 | /v1/workspace/:slug/vector-search | server/index.js:98 |
| anything-llm-server | POST | /api/v1/workspace/:slug/thread/new | server/endpoints/api/workspaceThread/index.js:22 | /v1/workspace/:slug/thread/new | server/index.js:98 |
| anything-llm-server | POST | /api/v1/workspace/:slug/thread/:threadSlug/update | server/endpoints/api/workspaceThread/index.js:112 | /v1/workspace/:slug/thread/:threadSlug/update | server/index.js:98 |
| anything-llm-server | DELETE | /api/v1/workspace/:slug/thread/:threadSlug | server/endpoints/api/workspaceThread/index.js:197 | /v1/workspace/:slug/thread/:threadSlug | server/index.js:98 |
| anything-llm-server | GET | /api/v1/workspace/:slug/thread/:threadSlug/chats | server/endpoints/api/workspaceThread/index.js:246 | /v1/workspace/:slug/thread/:threadSlug/chats | server/index.js:98 |
| anything-llm-server | POST | /api/v1/workspace/:slug/thread/:threadSlug/chat | server/endpoints/api/workspaceThread/index.js:330 | /v1/workspace/:slug/thread/:threadSlug/chat | server/index.js:98 |
| anything-llm-server | POST | /api/v1/workspace/:slug/thread/:threadSlug/stream-chat | server/endpoints/api/workspaceThread/index.js:493 | /v1/workspace/:slug/thread/:threadSlug/stream-chat | server/index.js:98 |
| anything-llm-server | GET | /api/browser-extension/check | server/endpoints/browserExtension.js:50 | /browser-extension/check | server/index.js:98 |
| anything-llm-server | DELETE | /api/browser-extension/disconnect | server/endpoints/browserExtension.js:75 | /browser-extension/disconnect | server/index.js:98 |
| anything-llm-server | GET | /api/browser-extension/workspaces | server/endpoints/browserExtension.js:94 | /browser-extension/workspaces | server/index.js:98 |
| anything-llm-server | POST | /api/browser-extension/embed-content | server/endpoints/browserExtension.js:112 | /browser-extension/embed-content | server/index.js:98 |
| anything-llm-server | POST | /api/browser-extension/upload-content | server/endpoints/browserExtension.js:159 | /browser-extension/upload-content | server/index.js:98 |
| anything-llm-server | POST | /api/browser-extension/threads | server/endpoints/browserExtension.js:187 | /browser-extension/threads | server/index.js:98 |
| anything-llm-server | GET | /api/browser-extension/threads | server/endpoints/browserExtension.js:213 | /browser-extension/threads | server/index.js:98 |
| anything-llm-server | GET | /api/browser-extension/threads/:threadId/chats | server/endpoints/browserExtension.js:240 | /browser-extension/threads/:threadId/chats | server/index.js:98 |
| anything-llm-server | POST | /api/browser-extension/stream-chat | server/endpoints/browserExtension.js:280 | /browser-extension/stream-chat | server/index.js:98 |
| anything-llm-server | POST | /api/browser-extension/agent-reply | server/endpoints/browserExtension.js:382 | /browser-extension/agent-reply | server/index.js:98 |
| anything-llm-server | POST | /api/browser-extension/agent-skills/whitelist | server/endpoints/browserExtension.js:402 | /browser-extension/agent-skills/whitelist | server/index.js:98 |
| anything-llm-server | GET | /api/browser-extension/slash-command-presets | server/endpoints/browserExtension.js:424 | /browser-extension/slash-command-presets | server/index.js:98 |
| anything-llm-server | GET | /api/browser-extension/generated-files/:filename | server/endpoints/browserExtension.js:445 | /browser-extension/generated-files/:filename | server/index.js:98 |
| anything-llm-server | GET | /api/browser-extension/generated-images/:filename | server/endpoints/browserExtension.js:451 | /browser-extension/generated-images/:filename | server/index.js:98 |
| anything-llm-server | GET | /api/browser-extension/api-keys | server/endpoints/browserExtension.js:458 | /browser-extension/api-keys | server/index.js:98 |
| anything-llm-server | POST | /api/browser-extension/api-keys/new | server/endpoints/browserExtension.js:478 | /browser-extension/api-keys/new | server/index.js:98 |
| anything-llm-server | DELETE | /api/browser-extension/api-keys/:id | server/endpoints/browserExtension.js:498 | /browser-extension/api-keys/:id | server/index.js:98 |
| anything-llm-server | POST | /api/workspace/:slug/stream-chat | server/endpoints/chat.js:24 | /workspace/:slug/stream-chat | server/index.js:98 |
| anything-llm-server | POST | /api/workspace/:slug/thread/:threadSlug/stream-chat | server/endpoints/chat.js:111 | /workspace/:slug/thread/:threadSlug/stream-chat | server/index.js:98 |
| anything-llm-server | GET | /api/community-hub/settings | server/endpoints/communityHub.js:20 | /community-hub/settings | server/index.js:98 |
| anything-llm-server | POST | /api/community-hub/settings | server/endpoints/communityHub.js:34 | /community-hub/settings | server/index.js:98 |
| anything-llm-server | GET | /api/community-hub/explore | server/endpoints/communityHub.js:50 | /community-hub/explore | server/index.js:98 |
| anything-llm-server | POST | /api/community-hub/item | server/endpoints/communityHub.js:68 | /community-hub/item | server/index.js:98 |
| anything-llm-server | POST | /api/community-hub/apply | server/endpoints/communityHub.js:92 | /community-hub/apply | server/index.js:98 |
| anything-llm-server | POST | /api/community-hub/import | server/endpoints/communityHub.js:131 | /community-hub/import | server/index.js:98 |
| anything-llm-server | GET | /api/community-hub/items | server/endpoints/communityHub.js:171 | /community-hub/items | server/index.js:98 |
| anything-llm-server | POST | /api/community-hub/:communityHubItemType/create | server/endpoints/communityHub.js:186 | /community-hub/:communityHubItemType/create | server/index.js:98 |
| anything-llm-server | POST | /api/document/create-folder | server/endpoints/document.js:21 | /document/create-folder | server/index.js:98 |
| anything-llm-server | POST | /api/document/move-files | server/endpoints/document.js:59 | /document/move-files | server/index.js:98 |
| anything-llm-server | POST | /api/embed/:embedId/stream-chat | server/endpoints/embed/index.js:21 | /embed/:embedId/stream-chat | server/index.js:98 |
| anything-llm-server | GET | /api/embed/:embedId/:sessionId | server/endpoints/embed/index.js:71 | /embed/:embedId/:sessionId | server/index.js:98 |
| anything-llm-server | DELETE | /api/embed/:embedId/:sessionId | server/endpoints/embed/index.js:94 | /embed/:embedId/:sessionId | server/index.js:98 |
| anything-llm-server | GET | /api/embeds | server/endpoints/embedManagement.js:19 | /embeds | server/index.js:98 |
| anything-llm-server | POST | /api/embeds/new | server/endpoints/embedManagement.js:35 | /embeds/new | server/index.js:98 |
| anything-llm-server | POST | /api/embed/update/:embedId | server/endpoints/embedManagement.js:56 | /embed/update/:embedId | server/index.js:98 |
| anything-llm-server | DELETE | /api/embed/:embedId | server/endpoints/embedManagement.js:74 | /embed/:embedId | server/index.js:98 |
| anything-llm-server | POST | /api/embed/chats | server/endpoints/embedManagement.js:94 | /embed/chats | server/index.js:98 |
| anything-llm-server | DELETE | /api/embed/chats/:chatId | server/endpoints/embedManagement.js:118 | /embed/chats/:chatId | server/index.js:98 |
| anything-llm-server | POST | /api/experimental/agent-plugins/:hubId/toggle | server/endpoints/experimental/imported-agent-plugins.js:13 | /experimental/agent-plugins/:hubId/toggle | server/index.js:98 |
| anything-llm-server | POST | /api/experimental/agent-plugins/:hubId/config | server/endpoints/experimental/imported-agent-plugins.js:31 | /experimental/agent-plugins/:hubId/config | server/index.js:98 |
| anything-llm-server | DELETE | /api/experimental/agent-plugins/:hubId | server/endpoints/experimental/imported-agent-plugins.js:50 | /experimental/agent-plugins/:hubId | server/index.js:98 |
| anything-llm-server | POST | /api/experimental/toggle-live-sync | server/endpoints/experimental/liveSync.js:21 | /experimental/toggle-live-sync | server/index.js:98 |
| anything-llm-server | GET | /api/experimental/live-sync/queues | server/endpoints/experimental/liveSync.js:61 | /experimental/live-sync/queues | server/index.js:98 |
| anything-llm-server | POST | /api/workspace/:slug/update-watch-status | server/endpoints/experimental/liveSync.js:86 | /workspace/:slug/update-watch-status | server/index.js:98 |
| anything-llm-server | POST | /api/ext/:repo_platform/branches | server/endpoints/extensions/index.js:16 | /ext/:repo_platform/branches | server/index.js:98 |
| anything-llm-server | POST | /api/ext/:repo_platform/repo | server/endpoints/extensions/index.js:40 | /ext/:repo_platform/repo | server/index.js:98 |
| anything-llm-server | POST | /api/ext/youtube/transcript | server/endpoints/extensions/index.js:67 | /ext/youtube/transcript | server/index.js:98 |
| anything-llm-server | POST | /api/ext/confluence | server/endpoints/extensions/index.js:89 | /ext/confluence | server/index.js:98 |
| anything-llm-server | POST | /api/ext/website-depth | server/endpoints/extensions/index.js:110 | /ext/website-depth | server/index.js:98 |
| anything-llm-server | POST | /api/ext/drupalwiki | server/endpoints/extensions/index.js:131 | /ext/drupalwiki | server/index.js:98 |
| anything-llm-server | POST | /api/ext/obsidian/vault | server/endpoints/extensions/index.js:153 | /ext/obsidian/vault | server/index.js:98 |
| anything-llm-server | POST | /api/ext/paperless-ngx | server/endpoints/extensions/index.js:175 | /ext/paperless-ngx | server/index.js:98 |
| anything-llm-server | GET | /api/invite/:code | server/endpoints/invite.js:12 | /invite/:code | server/index.js:98 |
| anything-llm-server | POST | /api/invite/:code | server/endpoints/invite.js:51 | /invite/:code | server/index.js:98 |
| anything-llm-server | GET | /api/mcp-servers/force-reload | server/endpoints/mcpServers.js:13 | /mcp-servers/force-reload | server/index.js:98 |
| anything-llm-server | GET | /api/mcp-servers/list | server/endpoints/mcpServers.js:36 | /mcp-servers/list | server/index.js:98 |
| anything-llm-server | POST | /api/mcp-servers/toggle | server/endpoints/mcpServers.js:56 | /mcp-servers/toggle | server/index.js:98 |
| anything-llm-server | POST | /api/mcp-servers/delete | server/endpoints/mcpServers.js:79 | /mcp-servers/delete | server/index.js:98 |
| anything-llm-server | POST | /api/mcp-servers/toggle-tool | server/endpoints/mcpServers.js:100 | /mcp-servers/toggle-tool | server/index.js:98 |
| anything-llm-server | GET | /api/workspaces/:slug/memories | server/endpoints/memory.js:45 | /workspaces/:slug/memories | server/index.js:98 |
| anything-llm-server | POST | /api/workspaces/:slug/memories | server/endpoints/memory.js:72 | /workspaces/:slug/memories | server/index.js:98 |
| anything-llm-server | PUT | /api/memories/:memoryId | server/endpoints/memory.js:101 | /memories/:memoryId | server/index.js:98 |
| anything-llm-server | DELETE | /api/memories/:memoryId | server/endpoints/memory.js:126 | /memories/:memoryId | server/index.js:98 |
| anything-llm-server | POST | /api/memories/:memoryId/promote | server/endpoints/memory.js:146 | /memories/:memoryId/promote | server/index.js:98 |
| anything-llm-server | POST | /api/memories/:memoryId/demote/:slug | server/endpoints/memory.js:168 | /memories/:memoryId/demote/:slug | server/index.js:98 |
| anything-llm-server | GET | /api/mobile/devices | server/endpoints/mobile/index.js:20 | /mobile/devices | server/index.js:98 |
| anything-llm-server | POST | /api/mobile/update/:id | server/endpoints/mobile/index.js:41 | /mobile/update/:id | server/index.js:98 |
| anything-llm-server | DELETE | /api/mobile/:id | server/endpoints/mobile/index.js:66 | /mobile/:id | server/index.js:98 |
| anything-llm-server | GET | /api/mobile/connect-info | server/endpoints/mobile/index.js:85 | /mobile/connect-info | server/index.js:98 |
| anything-llm-server | GET | /api/mobile/auth | server/endpoints/mobile/index.js:103 | /mobile/auth | server/index.js:98 |
| anything-llm-server | POST | /api/mobile/register | server/endpoints/mobile/index.js:122 | /mobile/register | server/index.js:98 |
| anything-llm-server | POST | /api/mobile/send/:command | server/endpoints/mobile/index.js:147 | /mobile/send/:command | server/index.js:98 |
| anything-llm-server | GET | /api/model-routers | server/endpoints/modelRouter.js:16 | /model-routers | server/index.js:98 |
| anything-llm-server | GET | /api/model-routers/:id | server/endpoints/modelRouter.js:30 | /model-routers/:id | server/index.js:98 |
| anything-llm-server | POST | /api/model-routers/new | server/endpoints/modelRouter.js:53 | /model-routers/new | server/index.js:98 |
| anything-llm-server | PUT | /api/model-routers/:id | server/endpoints/modelRouter.js:75 | /model-routers/:id | server/index.js:98 |
| anything-llm-server | DELETE | /api/model-routers/:id | server/endpoints/modelRouter.js:93 | /model-routers/:id | server/index.js:98 |
| anything-llm-server | POST | /api/model-routers/:id/rules/new | server/endpoints/modelRouter.js:113 | /model-routers/:id/rules/new | server/index.js:98 |
| anything-llm-server | PUT | /api/model-routers/:id/rules/reorder | server/endpoints/modelRouter.js:139 | /model-routers/:id/rules/reorder | server/index.js:98 |
| anything-llm-server | PUT | /api/model-routers/:id/rules/:ruleId | server/endpoints/modelRouter.js:163 | /model-routers/:id/rules/:ruleId | server/index.js:98 |
| anything-llm-server | DELETE | /api/model-routers/:id/rules/:ruleId | server/endpoints/modelRouter.js:184 | /model-routers/:id/rules/:ruleId | server/index.js:98 |
| anything-llm-server | GET | /api/scheduled-jobs/available-tools | server/endpoints/scheduledJobs.js:19 | /scheduled-jobs/available-tools | server/index.js:98 |
| anything-llm-server | GET | /api/scheduled-jobs/runs/:runId | server/endpoints/scheduledJobs.js:34 | /scheduled-jobs/runs/:runId | server/index.js:98 |
| anything-llm-server | POST | /api/scheduled-jobs/runs/:runId/:action | server/endpoints/scheduledJobs.js:64 | /scheduled-jobs/runs/:runId/:action | server/index.js:98 |
| anything-llm-server | GET | /api/scheduled-jobs | server/endpoints/scheduledJobs.js:116 | /scheduled-jobs | server/index.js:98 |
| anything-llm-server | POST | /api/scheduled-jobs/new | server/endpoints/scheduledJobs.js:142 | /scheduled-jobs/new | server/index.js:98 |
| anything-llm-server | GET | /api/scheduled-jobs/:id | server/endpoints/scheduledJobs.js:199 | /scheduled-jobs/:id | server/index.js:98 |
| anything-llm-server | PUT | /api/scheduled-jobs/:id | server/endpoints/scheduledJobs.js:221 | /scheduled-jobs/:id | server/index.js:98 |
| anything-llm-server | DELETE | /api/scheduled-jobs/:id | server/endpoints/scheduledJobs.js:277 | /scheduled-jobs/:id | server/index.js:98 |
| anything-llm-server | POST | /api/scheduled-jobs/:id/toggle | server/endpoints/scheduledJobs.js:294 | /scheduled-jobs/:id/toggle | server/index.js:98 |
| anything-llm-server | POST | /api/scheduled-jobs/:id/trigger | server/endpoints/scheduledJobs.js:335 | /scheduled-jobs/:id/trigger | server/index.js:98 |
| anything-llm-server | GET | /api/scheduled-jobs/:id/runs | server/endpoints/scheduledJobs.js:359 | /scheduled-jobs/:id/runs | server/index.js:98 |
| anything-llm-server | GET | /api/ping | server/endpoints/system.js:85 | /ping | server/index.js:98 |
| anything-llm-server | GET | /api/migrate | server/endpoints/system.js:89 | /migrate | server/index.js:98 |
| anything-llm-server | GET | /api/env-dump | server/endpoints/system.js:95 | /env-dump | server/index.js:98 |
| anything-llm-server | GET | /api/onboarding | server/endpoints/system.js:102 | /onboarding | server/index.js:98 |
| anything-llm-server | POST | /api/onboarding | server/endpoints/system.js:112 | /onboarding | server/index.js:98 |
| anything-llm-server | GET | /api/setup-complete | server/endpoints/system.js:125 | /setup-complete | server/index.js:98 |
| anything-llm-server | GET | /api/system/check-token | server/endpoints/system.js:136 | /system/check-token | server/index.js:98 |
| anything-llm-server | GET | /api/system/refresh-user | server/endpoints/system.js:166 | /system/refresh-user | server/index.js:98 |
| anything-llm-server | POST | /api/request-token | server/endpoints/system.js:205 | /request-token | server/index.js:98 |
| anything-llm-server | GET | /api/request-token/sso/simple | server/endpoints/system.js:361 | /request-token/sso/simple | server/index.js:98 |
| anything-llm-server | POST | /api/system/recover-account | server/endpoints/system.js:404 | /system/recover-account | server/index.js:98 |
| anything-llm-server | POST | /api/system/reset-password | server/endpoints/system.js:429 | /system/reset-password | server/index.js:98 |
| anything-llm-server | GET | /api/system/system-vectors | server/endpoints/system.js:453 | /system/system-vectors | server/index.js:98 |
| anything-llm-server | DELETE | /api/system/remove-document | server/endpoints/system.js:471 | /system/remove-document | server/index.js:98 |
| anything-llm-server | DELETE | /api/system/remove-documents | server/endpoints/system.js:486 | /system/remove-documents | server/index.js:98 |
| anything-llm-server | DELETE | /api/system/remove-folder | server/endpoints/system.js:501 | /system/remove-folder | server/index.js:98 |
| anything-llm-server | GET | /api/system/local-files | server/endpoints/system.js:516 | /system/local-files | server/index.js:98 |
| anything-llm-server | GET | /api/system/local-files/search | server/endpoints/system.js:538 | /system/local-files/search | server/index.js:98 |
| anything-llm-server | POST | /api/system/local-files/by-docpaths | server/endpoints/system.js:553 | /system/local-files/by-docpaths | server/index.js:98 |
| anything-llm-server | GET | /api/system/document-processing-status | server/endpoints/system.js:568 | /system/document-processing-status | server/index.js:98 |
| anything-llm-server | GET | /api/system/accepted-document-types | server/endpoints/system.js:582 | /system/accepted-document-types | server/index.js:98 |
| anything-llm-server | POST | /api/system/update-env | server/endpoints/system.js:601 | /system/update-env | server/index.js:98 |
| anything-llm-server | POST | /api/system/update-password | server/endpoints/system.js:620 | /system/update-password | server/index.js:98 |
| anything-llm-server | POST | /api/system/enable-multi-user | server/endpoints/system.js:666 | /system/enable-multi-user | server/index.js:98 |
| anything-llm-server | GET | /api/system/multi-user-mode | server/endpoints/system.js:727 | /system/multi-user-mode | server/index.js:98 |
| anything-llm-server | GET | /api/system/logo | server/endpoints/system.js:737 | /system/logo | server/index.js:98 |
| anything-llm-server | GET | /api/system/footer-data | server/endpoints/system.js:771 | /system/footer-data | server/index.js:98 |
| anything-llm-server | GET | /api/system/support-email | server/endpoints/system.js:783 | /system/support-email | server/index.js:98 |
| anything-llm-server | GET | /api/system/custom-app-name | server/endpoints/system.js:799 | /system/custom-app-name | server/index.js:98 |
| anything-llm-server | GET | /api/system/pfp/:id | server/endpoints/system.js:815 | /system/pfp/:id | server/index.js:98 |
| anything-llm-server | POST | /api/system/upload-pfp | server/endpoints/system.js:844 | /system/upload-pfp | server/index.js:98 |
| anything-llm-server | GET | /api/system/default-system-prompt | server/endpoints/system.js:883 | /system/default-system-prompt | server/index.js:98 |
| anything-llm-server | POST | /api/system/default-system-prompt | server/endpoints/system.js:908 | /system/default-system-prompt | server/index.js:98 |
| anything-llm-server | DELETE | /api/system/remove-pfp | server/endpoints/system.js:935 | /system/remove-pfp | server/index.js:98 |
| anything-llm-server | POST | /api/system/upload-logo | server/endpoints/system.js:971 | /system/upload-logo | server/index.js:98 |
| anything-llm-server | GET | /api/system/is-default-logo | server/endpoints/system.js:1009 | /system/is-default-logo | server/index.js:98 |
| anything-llm-server | GET | /api/system/remove-logo | server/endpoints/system.js:1022 | /system/remove-logo | server/index.js:98 |
| anything-llm-server | GET | /api/system/api-keys | server/endpoints/system.js:1044 | /system/api-keys | server/index.js:98 |
| anything-llm-server | POST | /api/system/generate-api-key | server/endpoints/system.js:1065 | /system/generate-api-key | server/index.js:98 |
| anything-llm-server | DELETE | /api/system/api-key/:id | server/endpoints/system.js:1097 | /system/api-key/:id | server/index.js:98 |
| anything-llm-server | POST | /api/system/custom-models | server/endpoints/system.js:1121 | /system/custom-models | server/index.js:98 |
| anything-llm-server | POST | /api/system/event-logs | server/endpoints/system.js:1149 | /system/event-logs | server/index.js:98 |
| anything-llm-server | DELETE | /api/system/event-logs | server/endpoints/system.js:1171 | /system/event-logs | server/index.js:98 |
| anything-llm-server | POST | /api/system/workspace-chats | server/endpoints/system.js:1190 | /system/workspace-chats | server/index.js:98 |
| anything-llm-server | DELETE | /api/system/workspace-chats/:id | server/endpoints/system.js:1219 | /system/workspace-chats/:id | server/index.js:98 |
| anything-llm-server | GET | /api/system/export-chats | server/endpoints/system.js:1236 | /system/export-chats | server/index.js:98 |
| anything-llm-server | POST | /api/system/user | server/endpoints/system.js:1265 | /system/user | server/index.js:98 |
| anything-llm-server | GET | /api/system/slash-command-presets | server/endpoints/system.js:1302 | /system/slash-command-presets | server/index.js:98 |
| anything-llm-server | POST | /api/system/slash-command-presets | server/endpoints/system.js:1317 | /system/slash-command-presets | server/index.js:98 |
| anything-llm-server | POST | /api/system/slash-command-presets/:slashCommandId | server/endpoints/system.js:1355 | /system/slash-command-presets/:slashCommandId | server/index.js:98 |
| anything-llm-server | DELETE | /api/system/slash-command-presets/:slashCommandId | server/endpoints/system.js:1401 | /system/slash-command-presets/:slashCommandId | server/index.js:98 |
| anything-llm-server | GET | /api/system/prompt-variables | server/endpoints/system.js:1428 | /system/prompt-variables | server/index.js:98 |
| anything-llm-server | POST | /api/system/prompt-variables | server/endpoints/system.js:1446 | /system/prompt-variables | server/index.js:98 |
| anything-llm-server | PUT | /api/system/prompt-variables/:id | server/endpoints/system.js:1482 | /system/prompt-variables/:id | server/index.js:98 |
| anything-llm-server | DELETE | /api/system/prompt-variables/:id | server/endpoints/system.js:1524 | /system/prompt-variables/:id | server/index.js:98 |
| anything-llm-server | POST | /api/system/transcribe-audio | server/endpoints/system.js:1552 | /system/transcribe-audio | server/index.js:98 |
| anything-llm-server | POST | /api/system/validate-sql-connection | server/endpoints/system.js:1589 | /system/validate-sql-connection | server/index.js:98 |
| anything-llm-server | GET | /api/telegram/config | server/endpoints/telegram.js:18 | /telegram/config | server/index.js:98 |
| anything-llm-server | POST | /api/telegram/connect | server/endpoints/telegram.js:76 | /telegram/connect | server/index.js:98 |
| anything-llm-server | POST | /api/telegram/disconnect | server/endpoints/telegram.js:162 | /telegram/disconnect | server/index.js:98 |
| anything-llm-server | GET | /api/telegram/status | server/endpoints/telegram.js:179 | /telegram/status | server/index.js:98 |
| anything-llm-server | GET | /api/telegram/pending-users | server/endpoints/telegram.js:197 | /telegram/pending-users | server/index.js:98 |
| anything-llm-server | GET | /api/telegram/approved-users | server/endpoints/telegram.js:213 | /telegram/approved-users | server/index.js:98 |
| anything-llm-server | POST | /api/telegram/approve-user | server/endpoints/telegram.js:228 | /telegram/approve-user | server/index.js:98 |
| anything-llm-server | POST | /api/telegram/deny-user | server/endpoints/telegram.js:250 | /telegram/deny-user | server/index.js:98 |
| anything-llm-server | POST | /api/telegram/revoke-user | server/endpoints/telegram.js:272 | /telegram/revoke-user | server/index.js:98 |
| anything-llm-server | POST | /api/telegram/update-config | server/endpoints/telegram.js:294 | /telegram/update-config | server/index.js:98 |
| anything-llm-server | GET | /api/system/theme-palettes | server/endpoints/themePalettes.js:9 | /system/theme-palettes | server/index.js:98 |
| anything-llm-server | POST | /api/utils/foundry/capabilities | server/endpoints/utils/foundryUtilsEndpoints.js:13 | /utils/foundry/capabilities | server/index.js:98 |
| anything-llm-server | GET | /api/admin/agent-skills/gmail/status | server/endpoints/utils/googleAgentSkillEndpoints.js:14 | /admin/agent-skills/gmail/status | server/index.js:98 |
| anything-llm-server | GET | /api/admin/agent-skills/google-calendar/status | server/endpoints/utils/googleAgentSkillEndpoints.js:42 | /admin/agent-skills/google-calendar/status | server/index.js:98 |
| anything-llm-server | POST | /api/utils/lemonade/download-model | server/endpoints/utils/lemonadeUtilsEndpoints.js:16 | /utils/lemonade/download-model | server/index.js:98 |
| anything-llm-server | POST | /api/utils/lemonade/delete-model | server/endpoints/utils/lemonadeUtilsEndpoints.js:112 | /utils/lemonade/delete-model | server/index.js:98 |
| anything-llm-server | POST | /api/admin/agent-skills/outlook/auth-url | server/endpoints/utils/outlookAgentUtils.js:22 | /admin/agent-skills/outlook/auth-url | server/index.js:98 |
| anything-llm-server | GET | /api/agent-skills/outlook/auth-callback | server/endpoints/utils/outlookAgentUtils.js:90 | /agent-skills/outlook/auth-callback | server/index.js:98 |
| anything-llm-server | GET | /api/admin/agent-skills/outlook/status | server/endpoints/utils/outlookAgentUtils.js:135 | /admin/agent-skills/outlook/status | server/index.js:98 |
| anything-llm-server | POST | /api/admin/agent-skills/outlook/revoke | server/endpoints/utils/outlookAgentUtils.js:173 | /admin/agent-skills/outlook/revoke | server/index.js:98 |
| anything-llm-server | GET | /api/utils/metrics | server/endpoints/utils.js:16 | /utils/metrics | server/index.js:98 |
| anything-llm-server | POST | /api/export-chat/:type | server/endpoints/utils.js:39 | /export-chat/:type | server/index.js:98 |
| anything-llm-server | POST | /api/web-push/subscribe | server/endpoints/webPush.js:9 | /web-push/subscribe | server/index.js:98 |
| anything-llm-server | GET | /api/web-push/pubkey | server/endpoints/webPush.js:21 | /web-push/pubkey | server/index.js:98 |
| anything-llm-server | POST | /api/workspace/new | server/endpoints/workspaces.js:55 | /workspace/new | server/index.js:98 |
| anything-llm-server | POST | /api/workspace/:slug/update | server/endpoints/workspaces.js:91 | /workspace/:slug/update | server/index.js:98 |
| anything-llm-server | POST | /api/workspace/:slug/upload | server/endpoints/workspaces.js:121 | /workspace/:slug/upload | server/index.js:98 |
| anything-llm-server | POST | /api/workspace/:slug/upload-link | server/endpoints/workspaces.js:191 | /workspace/:slug/upload-link | server/index.js:98 |
| anything-llm-server | POST | /api/workspace/:slug/update-embeddings | server/endpoints/workspaces.js:234 | /workspace/:slug/update-embeddings | server/index.js:98 |
| anything-llm-server | DELETE | /api/workspace/:slug | server/endpoints/workspaces.js:300 | /workspace/:slug | server/index.js:98 |
| anything-llm-server | DELETE | /api/workspace/:slug/reset-vector-db | server/endpoints/workspaces.js:347 | /workspace/:slug/reset-vector-db | server/index.js:98 |
| anything-llm-server | GET | /api/workspaces | server/endpoints/workspaces.js:388 | /workspaces | server/index.js:98 |
| anything-llm-server | GET | /api/workspace/:slug | server/endpoints/workspaces.js:406 | /workspace/:slug | server/index.js:98 |
| anything-llm-server | GET | /api/workspace/:slug/llm-capabilities | server/endpoints/workspaces.js:425 | /workspace/:slug/llm-capabilities | server/index.js:98 |
| anything-llm-server | GET | /api/workspace/:slug/chats | server/endpoints/workspaces.js:451 | /workspace/:slug/chats | server/index.js:98 |
| anything-llm-server | DELETE | /api/workspace/:slug/delete-chats | server/endpoints/workspaces.js:478 | /workspace/:slug/delete-chats | server/index.js:98 |
| anything-llm-server | DELETE | /api/workspace/:slug/delete-edited-chats | server/endpoints/workspaces.js:515 | /workspace/:slug/delete-edited-chats | server/index.js:98 |
| anything-llm-server | POST | /api/workspace/:slug/update-chat | server/endpoints/workspaces.js:545 | /workspace/:slug/update-chat | server/index.js:98 |
| anything-llm-server | POST | /api/workspace/:slug/chat-feedback/:chatId | server/endpoints/workspaces.js:587 | /workspace/:slug/chat-feedback/:chatId | server/index.js:98 |
| anything-llm-server | GET | /api/workspace/:slug/suggested-messages | server/endpoints/workspaces.js:611 | /workspace/:slug/suggested-messages | server/index.js:98 |
| anything-llm-server | POST | /api/workspace/:slug/suggested-messages | server/endpoints/workspaces.js:629 | /workspace/:slug/suggested-messages | server/index.js:98 |
| anything-llm-server | POST | /api/workspace/:slug/update-pin | server/endpoints/workspaces.js:664 | /workspace/:slug/update-pin | server/index.js:98 |
| anything-llm-server | GET | /api/workspace/:slug/tts/:chatId | server/endpoints/workspaces.js:691 | /workspace/:slug/tts/:chatId | server/index.js:98 |
| anything-llm-server | POST | /api/workspace/:slug/thread/fork | server/endpoints/workspaces.js:739 | /workspace/:slug/thread/fork | server/index.js:98 |
| anything-llm-server | PUT | /api/workspace/workspace-chats/:id | server/endpoints/workspaces.js:815 | /workspace/workspace-chats/:id | server/index.js:98 |
| anything-llm-server | POST | /api/workspace/:slug/upload-and-embed | server/endpoints/workspaces.js:841 | /workspace/:slug/upload-and-embed | server/index.js:98 |
| anything-llm-server | DELETE | /api/workspace/:slug/remove-and-unembed | server/endpoints/workspaces.js:922 | /workspace/:slug/remove-and-unembed | server/index.js:98 |
| anything-llm-server | GET | /api/workspace/:slug/prompt-history | server/endpoints/workspaces.js:951 | /workspace/:slug/prompt-history | server/index.js:98 |
| anything-llm-server | DELETE | /api/workspace/:slug/prompt-history | server/endpoints/workspaces.js:972 | /workspace/:slug/prompt-history | server/index.js:98 |
| anything-llm-server | DELETE | /api/workspace/:slug/prompt-history/:id | server/endpoints/workspaces.js:993 | /workspace/:slug/prompt-history/:id | server/index.js:98 |
| anything-llm-server | POST | /api/workspace/search | server/endpoints/workspaces.js:1020 | /workspace/search | server/index.js:98 |
| anything-llm-server | GET | /api/workspace/:slug/embed-progress | server/endpoints/workspaces.js:1039 | /workspace/:slug/embed-progress | server/index.js:98 |
| anything-llm-server | DELETE | /api/workspace/:slug/embed-queue | server/endpoints/workspaces.js:1070 | /workspace/:slug/embed-queue | server/index.js:98 |
| anything-llm-server | GET | /api/workspace/:slug/is-agent-command-available | server/endpoints/workspaces.js:1098 | /workspace/:slug/is-agent-command-available | server/index.js:98 |
| anything-llm-server | GET | /api/workspace/:slug/parsed-files | server/endpoints/workspacesParsedFiles.js:19 | /workspace/:slug/parsed-files | server/index.js:98 |
| anything-llm-server | DELETE | /api/workspace/:slug/delete-parsed-files | server/endpoints/workspacesParsedFiles.js:47 | /workspace/:slug/delete-parsed-files | server/index.js:98 |
| anything-llm-server | POST | /api/workspace/:slug/embed-parsed-file/:fileId | server/endpoints/workspacesParsedFiles.js:71 | /workspace/:slug/embed-parsed-file/:fileId | server/index.js:98 |
| anything-llm-server | POST | /api/workspace/:slug/move-parsed-files | server/endpoints/workspacesParsedFiles.js:122 | /workspace/:slug/move-parsed-files | server/index.js:98 |
| anything-llm-server | POST | /api/workspace/:slug/parse | server/endpoints/workspacesParsedFiles.js:152 | /workspace/:slug/parse | server/index.js:98 |
| anything-llm-server | POST | /api/workspace/:slug/thread/new | server/endpoints/workspaceThreads.js:28 | /workspace/:slug/thread/new | server/index.js:98 |
| anything-llm-server | GET | /api/workspace/:slug/threads | server/endpoints/workspaceThreads.js:67 | /workspace/:slug/threads | server/index.js:98 |
| anything-llm-server | DELETE | /api/workspace/:slug/thread/:threadSlug | server/endpoints/workspaceThreads.js:95 | /workspace/:slug/thread/:threadSlug | server/index.js:98 |
| anything-llm-server | DELETE | /api/workspace/:slug/thread-bulk-delete | server/endpoints/workspaceThreads.js:114 | /workspace/:slug/thread-bulk-delete | server/index.js:98 |
| anything-llm-server | GET | /api/workspace/:slug/thread/:threadSlug/chats | server/endpoints/workspaceThreads.js:137 | /workspace/:slug/thread/:threadSlug/chats | server/index.js:98 |
| anything-llm-server | POST | /api/workspace/:slug/thread/:threadSlug/update | server/endpoints/workspaceThreads.js:169 | /workspace/:slug/thread/:threadSlug/update | server/index.js:98 |
| anything-llm-server | DELETE | /api/workspace/:slug/thread/:threadSlug/delete-edited-chats | server/endpoints/workspaceThreads.js:192 | /workspace/:slug/thread/:threadSlug/delete-edited-chats | server/index.js:98 |
| anything-llm-server | POST | /api/workspace/:slug/thread/:threadSlug/update-chat | server/endpoints/workspaceThreads.js:227 | /workspace/:slug/thread/:threadSlug/update-chat | server/index.js:98 |
| anything-llm-server | GET | /manifest.json | server/index.js:136 |  |  |
| anything-llm-server | GET | /robots.txt | server/index.js:152 |  |  |
| anything-llm-server | POST | /api/v/:command | server/index.js:163 | /v/:command | server/index.js:98 |
| anything-llm-server | ALL | * | server/index.js:192 | * |  |
| anything-llm-document-collector | POST | /process | collector/index.js:46 |  |  |
| anything-llm-document-collector | POST | /parse | collector/index.js:76 |  |  |
| anything-llm-document-collector | POST | /process-link | collector/index.js:110 |  |  |
| anything-llm-document-collector | POST | /util/get-link | collector/index.js:140 |  |  |
| anything-llm-document-collector | POST | /util/convert-audio-to-wav | collector/index.js:164 |  |  |
| anything-llm-document-collector | POST | /process-raw-text | collector/index.js:189 |  |  |
| anything-llm-document-collector | GET | /accepts | collector/index.js:217 |  |  |
| anything-llm-document-collector | ALL | * | collector/index.js:221 | * |  |
| anything-llm-document-collector | POST | /ext/resync-source-document | collector/extensions/index.js:16 |  |  |
| anything-llm-document-collector | POST | /ext/:repo_platform-repo | collector/extensions/index.js:37 |  |  |
| anything-llm-document-collector | POST | /ext/:repo_platform-repo/branches | collector/extensions/index.js:67 |  |  |
| anything-llm-document-collector | POST | /ext/youtube-transcript | collector/extensions/index.js:97 |  |  |
| anything-llm-document-collector | POST | /ext/website-depth | collector/extensions/index.js:124 |  |  |
| anything-llm-document-collector | POST | /ext/confluence | collector/extensions/index.js:148 |  |  |
| anything-llm-document-collector | POST | /ext/drupalwiki | collector/extensions/index.js:174 |  |  |
| anything-llm-document-collector | POST | /ext/obsidian/vault | collector/extensions/index.js:202 |  |  |
| anything-llm-document-collector | POST | /ext/paperless-ngx | collector/extensions/index.js:222 |  |  |

### page

| module | route | at | component |
| --- | --- | --- | --- |
| anything-llm-frontend | / | frontend/src/main.jsx:24 | frontend/src/pages/Main |
| anything-llm-frontend | /login | frontend/src/main.jsx:31 | Login |
| anything-llm-frontend | /sso/simple | frontend/src/main.jsx:35 | SimpleSSOPassthrough |
| anything-llm-frontend | /workspace/:slug/settings/:tab | frontend/src/main.jsx:39 | ManagerRoute |
| anything-llm-frontend | /workspace/:slug | frontend/src/main.jsx:48 | PrivateRoute |
| anything-llm-frontend | t/:threadSlug | frontend/src/main.jsx:59 | frontend/src/pages/Invite |
| anything-llm-frontend | /accept-invite/:code | frontend/src/main.jsx:62 | frontend/src/pages/Invite |
| anything-llm-frontend | /settings/llm-preference | frontend/src/main.jsx:70 | AdminRoute |
| anything-llm-frontend | /settings/transcription-preference | frontend/src/main.jsx:79 | AdminRoute |
| anything-llm-frontend | /settings/audio-preference | frontend/src/main.jsx:90 | AdminRoute |
| anything-llm-frontend | /settings/embedding-preference | frontend/src/main.jsx:101 | AdminRoute |
| anything-llm-frontend | /settings/image-generation-preference | frontend/src/main.jsx:112 | AdminRoute |
| anything-llm-frontend | /settings/text-splitter-preference | frontend/src/main.jsx:123 | AdminRoute |
| anything-llm-frontend | /settings/vector-database | frontend/src/main.jsx:134 | AdminRoute |
| anything-llm-frontend | /settings/agents | frontend/src/main.jsx:145 | frontend/src/pages/Admin/Agents |
| anything-llm-frontend | /settings/agents/builder | frontend/src/main.jsx:152 |  |
| anything-llm-frontend | /settings/agents/builder/:flowId | frontend/src/main.jsx:165 |  |
| anything-llm-frontend | /settings/event-logs | frontend/src/main.jsx:178 | frontend/src/pages/Admin/Logging |
| anything-llm-frontend | /settings/embed-chat-widgets | frontend/src/main.jsx:185 | AdminRoute |
| anything-llm-frontend | /settings/security | frontend/src/main.jsx:195 | ManagerRoute |
| anything-llm-frontend | /settings/privacy | frontend/src/main.jsx:204 | AdminRoute |
| anything-llm-frontend | /settings/interface | frontend/src/main.jsx:213 | ManagerRoute |
| anything-llm-frontend | /settings/branding | frontend/src/main.jsx:222 | ManagerRoute |
| anything-llm-frontend | /settings/default-system-prompt | frontend/src/main.jsx:231 | AdminRoute |
| anything-llm-frontend | /settings/chat | frontend/src/main.jsx:240 | ManagerRoute |
| anything-llm-frontend | /settings/beta-features | frontend/src/main.jsx:249 | AdminRoute |
| anything-llm-frontend | /settings/api-keys | frontend/src/main.jsx:258 | AdminRoute |
| anything-llm-frontend | /settings/model-routers | frontend/src/main.jsx:267 | AdminRoute |
| anything-llm-frontend | /settings/model-routers/:id | frontend/src/main.jsx:276 | AdminRoute |
| anything-llm-frontend | /settings/system-prompt-variables | frontend/src/main.jsx:285 | AdminRoute |
| anything-llm-frontend | /settings/browser-extension | frontend/src/main.jsx:296 | ManagerRoute |
| anything-llm-frontend | /settings/workspace-chats | frontend/src/main.jsx:307 | ManagerRoute |
| anything-llm-frontend | /settings/invites | frontend/src/main.jsx:316 | ManagerRoute |
| anything-llm-frontend | /settings/users | frontend/src/main.jsx:325 | frontend/src/pages/Admin/Users |
| anything-llm-frontend | /settings/workspaces | frontend/src/main.jsx:332 | ManagerRoute |
| anything-llm-frontend | /onboarding | frontend/src/main.jsx:342 | OnboardingFlow |
| anything-llm-frontend | /onboarding/:step | frontend/src/main.jsx:346 | OnboardingFlow |
| anything-llm-frontend | /settings/beta-features/live-document-sync/manage | frontend/src/main.jsx:351 | AdminRoute |
| anything-llm-frontend | /settings/community-hub/trending | frontend/src/main.jsx:362 | AdminRoute |
| anything-llm-frontend | /settings/community-hub/authentication | frontend/src/main.jsx:371 | AdminRoute |
| anything-llm-frontend | /settings/community-hub/import-item | frontend/src/main.jsx:382 | AdminRoute |
| anything-llm-frontend | /settings/mobile-connections | frontend/src/main.jsx:393 | ManagerRoute |
| anything-llm-frontend | /settings/external-connections/telegram | frontend/src/main.jsx:402 | AdminRoute |
| anything-llm-frontend | /settings/scheduled-jobs | frontend/src/main.jsx:411 | SingleUserRoute |
| anything-llm-frontend | /settings/scheduled-jobs/:id/runs | frontend/src/main.jsx:420 | SingleUserRoute |
| anything-llm-frontend | /settings/scheduled-jobs/:id/runs/:runId | frontend/src/main.jsx:429 | SingleUserRoute |
| anything-llm-frontend | * | frontend/src/main.jsx:441 | frontend/src/pages/404 |

### scheduled

| name | module | schedule | at | handler |
| --- | --- | --- | --- | --- |
| cleanup-orphan-documents | anything-llm-server | 12hr | server/utils/BackgroundWorkers/index.js:31 | server/jobs/cleanup-orphan-documents.js |
| cleanup-generated-files | anything-llm-server | 8hr | server/utils/BackgroundWorkers/index.js:36 | server/jobs/cleanup-generated-files.js |
| cleanup-generated-images | anything-llm-server | 9hr | server/utils/BackgroundWorkers/index.js:41 | server/jobs/cleanup-generated-images.js |
| extract-memories | anything-llm-server | MEMORY_EXTRACTION_INTERVAL \|\| 3hr | server/utils/BackgroundWorkers/index.js:49 | server/jobs/extract-memories.js |
| sync-watched-documents | anything-llm-server | 1hr | server/utils/BackgroundWorkers/index.js:58 | server/jobs/sync-watched-documents.js |
| run-scheduled-job | anything-llm-server | cron expressions from scheduled_jobs table | server/jobs/run-scheduled-job.js:23 | server/jobs/run-scheduled-job.js |
| Generate Sponsors README | anything-llm | 0 12 * * 3 | .github/workflows/sponsors.yaml:5 |  |

### event

| name | module | at | handler |
| --- | --- | --- | --- |
| telegram-bot-message | anything-llm-server | server/utils/telegramBot/index.js:481 | server/jobs/handle-telegram-chat.js |
| embedding-worker-ipc | anything-llm-server | server/jobs/embedding-worker.js:23 | server/jobs/embedding-worker.js |
| web-push-notification | anything-llm-frontend | frontend/public/service-workers/push-notifications.js:15 | frontend/public/service-workers/push-notifications.js |
| web-push-notificationclick | anything-llm-frontend | frontend/public/service-workers/push-notifications.js:21 | frontend/public/service-workers/push-notifications.js |

### main

| module | what | at |
| --- | --- | --- |
| anything-llm-server | Express API server entry point (port 3001) | server/index.js:198 |
| anything-llm-document-collector | Express document collector entry point (port 8888) | collector/index.js:226 |
| anything-llm-frontend | React SPA root mount | frontend/src/main.jsx:451 |
| anything-llm-frontend | Post-build script renaming dist/index.html to _index.html | frontend/scripts/postbuild.js:6 |
| anything-llm-server | Prisma seed script | server/prisma/seed.js:24 |
| anything-llm-server | Swagger OpenAPI 3.0 spec generator | server/swagger/init.js:31 |
| anything-llm | CI dependency alignment check across server and collector | extras/scripts/verifyPackageVersions.mjs:1 |
| anything-llm | LLM-assisted locale translation generator | extras/translator/index.mjs:1 |

### test

| module | at | runner |
| --- | --- | --- |
| anything-llm-document-collector | collector/__tests__/extensions/resync/paperless.resync.test.js | jest |
| anything-llm-document-collector | collector/__tests__/processLink/convert/generic.test.js | jest |
| anything-llm-document-collector | collector/__tests__/processLink/helpers/htmlToMarkdown.test.js | jest |
| anything-llm-document-collector | collector/__tests__/processLink/options.test.js | jest |
| anything-llm-document-collector | collector/__tests__/processRawText/index.test.js | jest |
| anything-llm-document-collector | collector/__tests__/utils/OCRLoader/index.test.js | jest |
| anything-llm-document-collector | collector/__tests__/utils/WhisperProviders/ffmpeg/index.test.js | jest |
| anything-llm-document-collector | collector/__tests__/utils/downloadURIToFile/index.test.js | jest |
| anything-llm-document-collector | collector/__tests__/utils/extensions/Confluence/ConfluenceLoader.test.js | jest |
| anything-llm-document-collector | collector/__tests__/utils/extensions/RepoLoader/GiteaRepo.test.js | jest |
| anything-llm-document-collector | collector/__tests__/utils/extensions/RepoLoader/GithubRepo.test.js | jest |
| anything-llm-document-collector | collector/__tests__/utils/extensions/RepoLoader/GitlabRepo.test.js | jest |
| anything-llm-document-collector | collector/__tests__/utils/extensions/WebsiteDepth/index.test.js | jest |
| anything-llm-document-collector | collector/__tests__/utils/puppeteer/index.test.js | jest |
| anything-llm-document-collector | collector/__tests__/utils/url/index.test.js | jest |
| anything-llm-server | server/__tests__/endpoints/agentWebsocket.test.js | jest |
| anything-llm-server | server/__tests__/endpoints/api/mcpServers.test.js | jest |
| anything-llm-server | server/__tests__/endpoints/mobile/utils/index.test.js | jest |
| anything-llm-server | server/__tests__/jobs/sync-watched-documents-queue.test.js | jest |
| anything-llm-server | server/__tests__/jobs/sync-watched-documents.test.js | jest |
| anything-llm-server | server/__tests__/models/documentSyncQueue.test.js | jest |
| anything-llm-server | server/__tests__/models/embedConfig.test.js | jest |
| anything-llm-server | server/__tests__/models/memory.test.js | jest |
| anything-llm-server | server/__tests__/models/modelRouter.test.js | jest |
| anything-llm-server | server/__tests__/models/systemPromptVariables.test.js | jest |
| anything-llm-server | server/__tests__/models/user.test.js | jest |
| anything-llm-server | server/__tests__/models/workspace.test.js | jest |
| anything-llm-server | server/__tests__/utils/AiProviders/embeddedLemonade/agentProvider.test.js | jest |
| anything-llm-server | server/__tests__/utils/AiProviders/embeddedLemonade/config.test.js | jest |
| anything-llm-server | server/__tests__/utils/AiProviders/embeddedLemonade/endpoints.test.js | jest |
| anything-llm-server | server/__tests__/utils/AiProviders/embeddedLemonade/engine.test.js | jest |
| anything-llm-server | server/__tests__/utils/AiProviders/embeddedLemonade/index.test.js | jest |
| anything-llm-server | server/__tests__/utils/AiProviders/embeddedLemonade/recommendations.test.js | jest |
| anything-llm-server | server/__tests__/utils/AiProviders/genericOpenAi/index.test.js | jest |
| anything-llm-server | server/__tests__/utils/AiProviders/lmStudio/reasoningCapabilities.test.js | jest |
| anything-llm-server | server/__tests__/utils/AiProviders/modelRouter/onInferenceComplete.test.js | jest |
| anything-llm-server | server/__tests__/utils/AiProviders/modelRouter/temperature.test.js | jest |
| anything-llm-server | server/__tests__/utils/AiProviders/openRouter/index.test.js | jest |
| anything-llm-server | server/__tests__/utils/AiProviders/reasoningEffort/openRouterRequestBody.test.js | jest |
| anything-llm-server | server/__tests__/utils/AiProviders/reasoningEffort/openaiReasoningStream.test.js | jest |
| anything-llm-server | server/__tests__/utils/AiProviders/reasoningEffort/requestBody.test.js | jest |
| anything-llm-server | server/__tests__/utils/MCP/hypervisor.test.js | jest |
| anything-llm-server | server/__tests__/utils/MCP/identity.test.js | jest |
| anything-llm-server | server/__tests__/utils/MCP/index.test.js | jest |
| anything-llm-server | server/__tests__/utils/SQLConnectors/connectionParser.test.js | jest |
| anything-llm-server | server/__tests__/utils/TextSplitter/index.test.js | jest |
| anything-llm-server | server/__tests__/utils/TextToSpeech/audioFormat.test.js | jest |
| anything-llm-server | server/__tests__/utils/TextToSpeech/messageToSpeech.test.js | jest |
| anything-llm-server | server/__tests__/utils/agentFlows/executor.test.js | jest |
| anything-llm-server | server/__tests__/utils/agentFlows/executors/api-call.test.js | jest |
| anything-llm-server | server/__tests__/utils/agentFlows/index.test.js | jest |
| anything-llm-server | server/__tests__/utils/agents/aibitat/emitter.test.js | jest |
| anything-llm-server | server/__tests__/utils/agents/aibitat/index.test.js | jest |
| anything-llm-server | server/__tests__/utils/agents/aibitat/plugins/create-files/images.test.js | jest |
| anything-llm-server | server/__tests__/utils/agents/aibitat/plugins/create-files/lib.test.js | jest |
| anything-llm-server | server/__tests__/utils/agents/aibitat/plugins/create-files/pptx/deck-builder.test.js | jest |
| anything-llm-server | server/__tests__/utils/agents/aibitat/plugins/create-files/pptx/images.test.js | jest |
| anything-llm-server | server/__tests__/utils/agents/aibitat/plugins/create-files/pptx/previews.test.js | jest |
| anything-llm-server | server/__tests__/utils/agents/aibitat/plugins/create-files/pptx/render.test.js | jest |
| anything-llm-server | server/__tests__/utils/agents/aibitat/plugins/create-files/pptx/slides.test.js | jest |
| anything-llm-server | server/__tests__/utils/agents/aibitat/plugins/create-files/pptx/themes.test.js | jest |
| anything-llm-server | server/__tests__/utils/agents/aibitat/plugins/create-files/xlsx/utils.test.js | jest |
| anything-llm-server | server/__tests__/utils/agents/aibitat/plugins/create-scheduled-job/cronUtils.test.js | jest |
| anything-llm-server | server/__tests__/utils/agents/aibitat/plugins/generate-image.test.js | jest |
| anything-llm-server | server/__tests__/utils/agents/aibitat/plugins/websocket.test.js | jest |
| anything-llm-server | server/__tests__/utils/agents/aibitat/providers/ai-provider.test.js | jest |
| anything-llm-server | server/__tests__/utils/agents/aibitat/providers/helpers/anthropicTooled.test.js | jest |
| anything-llm-server | server/__tests__/utils/agents/aibitat/providers/helpers/dereferenceSchema.test.js | jest |
| anything-llm-server | server/__tests__/utils/agents/aibitat/providers/helpers/responsesTooled.test.js | jest |
| anything-llm-server | server/__tests__/utils/agents/aibitat/providers/helpers/tooled.test.js | jest |
| anything-llm-server | server/__tests__/utils/agents/aibitat/providers/helpers/untooled.test.js | jest |
| anything-llm-server | server/__tests__/utils/agents/defaults.test.js | jest |
| anything-llm-server | server/__tests__/utils/agents/imported.test.js | jest |
| anything-llm-server | server/__tests__/utils/agents/toolReranker.test.js | jest |
| anything-llm-server | server/__tests__/utils/boot/migrateWebBrowsingToDefault.test.js | jest |
| anything-llm-server | server/__tests__/utils/chats/agents.test.js | jest |
| anything-llm-server | server/__tests__/utils/chats/apiChatHandler.test.js | jest |
| anything-llm-server | server/__tests__/utils/chats/chatHistoryReset.test.js | jest |
| anything-llm-server | server/__tests__/utils/chats/embed.test.js | jest |
| anything-llm-server | server/__tests__/utils/chats/index.test.js | jest |
| anything-llm-server | server/__tests__/utils/chats/openaiCompatible.test.js | jest |
| anything-llm-server | server/__tests__/utils/chats/openaiHelpers.test.js | jest |
| anything-llm-server | server/__tests__/utils/files/isWithin.test.js | jest |
| anything-llm-server | server/__tests__/utils/files/moveProcessedDocsToFolder.test.js | jest |
| anything-llm-server | server/__tests__/utils/helpers/agents.test.js | jest |
| anything-llm-server | server/__tests__/utils/helpers/attachments.test.js | jest |
| anything-llm-server | server/__tests__/utils/helpers/azureOpenAiModelPref.test.js | jest |
| anything-llm-server | server/__tests__/utils/helpers/chat/index.test.js | jest |
| anything-llm-server | server/__tests__/utils/helpers/convertTo.test.js | jest |
| anything-llm-server | server/__tests__/utils/helpers/modelPricing/index.test.js | jest |
| anything-llm-server | server/__tests__/utils/helpers/reasoningEffort.test.js | jest |
| anything-llm-server | server/__tests__/utils/helpers/resolveTemperature.test.js | jest |
| anything-llm-server | server/__tests__/utils/helpers/tiktoken.test.js | jest |
| anything-llm-server | server/__tests__/utils/http/toBoundedInt.test.js | jest |
| anything-llm-server | server/__tests__/utils/middleware/workspaceDeletionProtection.test.js | jest |
| anything-llm-server | server/__tests__/utils/safeJSONStringify/safeJSONStringify.test.js | jest |
| anything-llm-server | server/__tests__/utils/telegramBot/agent.test.js | jest |
| anything-llm-server | server/__tests__/utils/telegramBot/commands.test.js | jest |
| anything-llm-server | server/__tests__/utils/telegramBot/format.test.js | jest |
| anything-llm-server | server/__tests__/utils/vectorDbProviders/pgvector/index.test.js | jest |

## 10. Routes and their callers

| module | method | path | caller | caller_module | at |
| --- | --- | --- | --- | --- | --- |
| anything-llm-server | GET | /api/admin/users | frontend/src/models/admin.js:7 | anything-llm-frontend | server/endpoints/admin.js:39 |
| anything-llm-server | POST | /api/admin/users/new | frontend/src/models/admin.js:19 | anything-llm-frontend | server/endpoints/admin.js:53 |
| anything-llm-server | POST | /api/admin/user/:id | frontend/src/models/admin.js:31 | anything-llm-frontend | server/endpoints/admin.js:89 |
| anything-llm-server | DELETE | /api/admin/user/:id | frontend/src/models/admin.js:43 | anything-llm-frontend | server/endpoints/admin.js:136 |
| anything-llm-server | GET | /api/admin/invites | frontend/src/models/admin.js:56 | anything-llm-frontend | server/endpoints/admin.js:169 |
| anything-llm-server | POST | /api/admin/invite/new | frontend/src/models/admin.js:68 | anything-llm-frontend | server/endpoints/admin.js:183 |
| anything-llm-server | DELETE | /api/admin/invite/:id | frontend/src/models/admin.js:83 | anything-llm-frontend | server/endpoints/admin.js:215 |
| anything-llm-server | GET | /api/admin/workspaces | frontend/src/models/admin.js:96 | anything-llm-frontend | server/endpoints/admin.js:235 |
| anything-llm-server | GET | /api/admin/workspaces/:workspaceId/users | frontend/src/models/admin.js:108 | anything-llm-frontend | server/endpoints/admin.js:249 |
| anything-llm-server | POST | /api/admin/workspaces/new | frontend/src/models/admin.js:120 | anything-llm-frontend | server/endpoints/admin.js:264 |
| anything-llm-server | POST | /api/admin/workspaces/:workspaceId/update-users | frontend/src/models/admin.js:133 | anything-llm-frontend | server/endpoints/admin.js:283 |
| anything-llm-server | DELETE | /api/admin/workspaces/:id | frontend/src/models/admin.js:147 | anything-llm-frontend | server/endpoints/admin.js:302 |
| anything-llm-server | GET | /api/admin/system-preferences-for | frontend/src/models/admin.js:166 | anything-llm-frontend | server/endpoints/admin.js:338 |
| anything-llm-server | POST | /api/admin/system-preferences | frontend/src/models/admin.js:179 | anything-llm-frontend | server/endpoints/admin.js:472 |
| anything-llm-server | GET | /api/admin/api-keys | frontend/src/models/admin.js:193 | anything-llm-frontend | server/endpoints/admin.js:510 |
| anything-llm-server | POST | /api/admin/generate-api-key | frontend/src/models/admin.js:209 | anything-llm-frontend | server/endpoints/admin.js:530 |
| anything-llm-server | DELETE | /api/admin/delete-api-key/:id | frontend/src/models/admin.js:226 | anything-llm-frontend | server/endpoints/admin.js:554 |
| anything-llm-server | POST | /api/agent-flows/save | frontend/src/models/agentFlows.js:13 | anything-llm-frontend | server/endpoints/agentFlows.js:14 |
| anything-llm-server | GET | /api/agent-flows/list | frontend/src/models/agentFlows.js:38 | anything-llm-frontend | server/endpoints/agentFlows.js:55 |
| anything-llm-server | GET | /api/agent-flows/:uuid | frontend/src/models/agentFlows.js:56 | anything-llm-frontend | server/endpoints/agentFlows.js:76 |
| anything-llm-server | POST | /api/agent-flows/:uuid/run | frontend/src/models/agentFlows.js:79 | anything-llm-frontend | server/endpoints/agentFlows.js:105 |
| anything-llm-server | DELETE | /api/agent-flows/:uuid | frontend/src/models/agentFlows.js:105 | anything-llm-frontend | server/endpoints/agentFlows.js:139 |
| anything-llm-server | POST | /api/agent-flows/:uuid/toggle | frontend/src/models/agentFlows.js:128 | anything-llm-frontend | server/endpoints/agentFlows.js:168 |
| anything-llm-server | POST | /api/agent-skills/whitelist/add | frontend/src/models/agentSkillWhitelist.js:11 | anything-llm-frontend | server/endpoints/agentSkillWhitelist.js:92 |
| anything-llm-server | GET | /api/browser-extension/api-keys | frontend/src/models/browserExtensionApiKey.js:6 | anything-llm-frontend | server/endpoints/browserExtension.js:458 |
| anything-llm-server | POST | /api/browser-extension/api-keys/new | frontend/src/models/browserExtensionApiKey.js:18 | anything-llm-frontend | server/endpoints/browserExtension.js:478 |
| anything-llm-server | DELETE | /api/browser-extension/api-keys/:id | frontend/src/models/browserExtensionApiKey.js:30 | anything-llm-frontend | server/endpoints/browserExtension.js:498 |
| anything-llm-server | POST | /api/community-hub/item | frontend/src/models/communityHub.js:11 | anything-llm-frontend | server/endpoints/communityHub.js:68 |
| anything-llm-server | POST | /api/community-hub/apply | frontend/src/models/communityHub.js:33 | anything-llm-frontend | server/endpoints/communityHub.js:92 |
| anything-llm-server | POST | /api/community-hub/import | frontend/src/models/communityHub.js:54 | anything-llm-frontend | server/endpoints/communityHub.js:131 |
| anything-llm-server | POST | /api/community-hub/settings | frontend/src/models/communityHub.js:78 | anything-llm-frontend | server/endpoints/communityHub.js:34 |
| anything-llm-server | GET | /api/community-hub/settings | frontend/src/models/communityHub.js:100 | anything-llm-frontend | server/endpoints/communityHub.js:20 |
| anything-llm-server | GET | /api/community-hub/explore | frontend/src/models/communityHub.js:121 | anything-llm-frontend | server/endpoints/communityHub.js:50 |
| anything-llm-server | GET | /api/community-hub/items | frontend/src/models/communityHub.js:141 | anything-llm-frontend | server/endpoints/communityHub.js:171 |
| anything-llm-server | POST | /api/ext/:repo_platform/branches | frontend/src/models/dataConnector.js:8 | anything-llm-frontend | server/endpoints/extensions/index.js:16 |
| anything-llm-server | POST | /api/ext/:repo_platform/repo | frontend/src/models/dataConnector.js:29 | anything-llm-frontend | server/endpoints/extensions/index.js:40 |
| anything-llm-server | POST | /api/ext/:repo_platform/branches | frontend/src/models/dataConnector.js:47 | anything-llm-frontend | server/endpoints/extensions/index.js:16 |
| anything-llm-server | POST | /api/ext/:repo_platform/repo | frontend/src/models/dataConnector.js:68 | anything-llm-frontend | server/endpoints/extensions/index.js:40 |
| anything-llm-server | POST | /api/ext/:repo_platform/branches | frontend/src/models/dataConnector.js:86 | anything-llm-frontend | server/endpoints/extensions/index.js:16 |
| anything-llm-server | POST | /api/ext/:repo_platform/repo | frontend/src/models/dataConnector.js:114 | anything-llm-frontend | server/endpoints/extensions/index.js:40 |
| anything-llm-server | POST | /api/ext/youtube/transcript | frontend/src/models/dataConnector.js:139 | anything-llm-frontend | server/endpoints/extensions/index.js:67 |
| anything-llm-server | POST | /api/ext/website-depth | frontend/src/models/dataConnector.js:157 | anything-llm-frontend | server/endpoints/extensions/index.js:110 |
| anything-llm-server | POST | /api/ext/confluence | frontend/src/models/dataConnector.js:184 | anything-llm-frontend | server/endpoints/extensions/index.js:89 |
| anything-llm-server | POST | /api/ext/drupalwiki | frontend/src/models/dataConnector.js:211 | anything-llm-frontend | server/endpoints/extensions/index.js:131 |
| anything-llm-server | POST | /api/ext/obsidian/vault | frontend/src/models/dataConnector.js:233 | anything-llm-frontend | server/endpoints/extensions/index.js:153 |
| anything-llm-server | POST | /api/ext/paperless-ngx | frontend/src/models/dataConnector.js:254 | anything-llm-frontend | server/endpoints/extensions/index.js:175 |
| anything-llm-server | POST | /api/document/create-folder | frontend/src/models/document.js:6 | anything-llm-frontend | server/endpoints/document.js:21 |
| anything-llm-server | POST | /api/document/move-files | frontend/src/models/document.js:25 | anything-llm-frontend | server/endpoints/document.js:59 |
| anything-llm-server | GET | /api/embeds | frontend/src/models/embed.js:6 | anything-llm-frontend | server/endpoints/embedManagement.js:19 |
| anything-llm-server | POST | /api/embeds/new | frontend/src/models/embed.js:18 | anything-llm-frontend | server/endpoints/embedManagement.js:35 |
| anything-llm-server | POST | /api/embed/update/:embedId | frontend/src/models/embed.js:30 | anything-llm-frontend | server/endpoints/embedManagement.js:56 |
| anything-llm-server | DELETE | /api/embed/:embedId | frontend/src/models/embed.js:42 | anything-llm-frontend | server/endpoints/embedManagement.js:74 |
| anything-llm-server | POST | /api/embed/chats | frontend/src/models/embed.js:56 | anything-llm-frontend | server/endpoints/embedManagement.js:94 |
| anything-llm-server | DELETE | /api/embed/chats/:chatId | frontend/src/models/embed.js:68 | anything-llm-frontend | server/endpoints/embedManagement.js:118 |
| anything-llm-server | POST | /api/experimental/agent-plugins/:hubId/toggle | frontend/src/models/experimental/agentPlugins.js:7 | anything-llm-frontend | server/endpoints/experimental/imported-agent-plugins.js:13 |
| anything-llm-server | POST | /api/experimental/agent-plugins/:hubId/config | frontend/src/models/experimental/agentPlugins.js:25 | anything-llm-frontend | server/endpoints/experimental/imported-agent-plugins.js:31 |
| anything-llm-server | DELETE | /api/experimental/agent-plugins/:hubId | frontend/src/models/experimental/agentPlugins.js:42 | anything-llm-frontend | server/endpoints/experimental/imported-agent-plugins.js:50 |
| anything-llm-server | POST | /api/experimental/toggle-live-sync | frontend/src/models/experimental/liveSync.js:7 | anything-llm-frontend | server/endpoints/experimental/liveSync.js:21 |
| anything-llm-server | GET | /api/experimental/live-sync/queues | frontend/src/models/experimental/liveSync.js:23 | anything-llm-frontend | server/endpoints/experimental/liveSync.js:61 |
| anything-llm-server | POST | /api/workspace/:slug/update-watch-status | frontend/src/models/experimental/liveSync.js:39 | anything-llm-frontend | server/endpoints/experimental/liveSync.js:86 |
| anything-llm-server | GET | /api/agent-skills/generated-files/:filename | frontend/src/models/files.js:12 | anything-llm-frontend | server/endpoints/agentFileServer.js:25 |
| anything-llm-server | GET | /api/image-generation/generated-images/:filename | frontend/src/models/files.js:33 | anything-llm-frontend | server/endpoints/agentFileServer.js:31 |
| anything-llm-server | GET | /api/admin/agent-skills/gmail/status | frontend/src/models/googleAgentSkills.js:11 | anything-llm-frontend | server/endpoints/utils/googleAgentSkillEndpoints.js:14 |
| anything-llm-server | GET | /api/admin/agent-skills/google-calendar/status | frontend/src/models/googleAgentSkills.js:30 | anything-llm-frontend | server/endpoints/utils/googleAgentSkillEndpoints.js:42 |
| anything-llm-server | GET | /api/invite/:code | frontend/src/models/invite.js:5 | anything-llm-frontend | server/endpoints/invite.js:12 |
| anything-llm-server | POST | /api/invite/:code | frontend/src/models/invite.js:15 | anything-llm-frontend | server/endpoints/invite.js:51 |
| anything-llm-server | GET | /api/mcp-servers/force-reload | frontend/src/models/mcpServers.js:10 | anything-llm-frontend | server/endpoints/mcpServers.js:13 |
| anything-llm-server | GET | /api/mcp-servers/list | frontend/src/models/mcpServers.js:27 | anything-llm-frontend | server/endpoints/mcpServers.js:36 |
| anything-llm-server | POST | /api/mcp-servers/toggle | frontend/src/models/mcpServers.js:45 | anything-llm-frontend | server/endpoints/mcpServers.js:56 |
| anything-llm-server | POST | /api/mcp-servers/delete | frontend/src/models/mcpServers.js:63 | anything-llm-frontend | server/endpoints/mcpServers.js:79 |
| anything-llm-server | POST | /api/mcp-servers/toggle-tool | frontend/src/models/mcpServers.js:83 | anything-llm-frontend | server/endpoints/mcpServers.js:100 |
| anything-llm-server | GET | /api/workspaces/:slug/memories | frontend/src/models/memory.js:23 | anything-llm-frontend | server/endpoints/memory.js:45 |
| anything-llm-server | POST | /api/workspaces/:slug/memories | frontend/src/models/memory.js:39 | anything-llm-frontend | server/endpoints/memory.js:72 |
| anything-llm-server | PUT | /api/memories/:memoryId | frontend/src/models/memory.js:55 | anything-llm-frontend | server/endpoints/memory.js:101 |
| anything-llm-server | DELETE | /api/memories/:memoryId | frontend/src/models/memory.js:70 | anything-llm-frontend | server/endpoints/memory.js:126 |
| anything-llm-server | POST | /api/memories/:memoryId/promote | frontend/src/models/memory.js:84 | anything-llm-frontend | server/endpoints/memory.js:146 |
| anything-llm-server | POST | /api/memories/:memoryId/demote/:slug | frontend/src/models/memory.js:99 | anything-llm-frontend | server/endpoints/memory.js:168 |
| anything-llm-server | GET | /api/mobile/connect-info | frontend/src/models/mobile.js:19 | anything-llm-frontend | server/endpoints/mobile/index.js:85 |
| anything-llm-server | GET | /api/mobile/devices | frontend/src/models/mobile.js:31 | anything-llm-frontend | server/endpoints/mobile/index.js:20 |
| anything-llm-server | DELETE | /api/mobile/:id | frontend/src/models/mobile.js:45 | anything-llm-frontend | server/endpoints/mobile/index.js:66 |
| anything-llm-server | POST | /api/mobile/update/:id | frontend/src/models/mobile.js:60 | anything-llm-frontend | server/endpoints/mobile/index.js:41 |
| anything-llm-server | GET | /api/model-routers | frontend/src/models/modelRouter.js:6 | anything-llm-frontend | server/endpoints/modelRouter.js:16 |
| anything-llm-server | GET | /api/model-routers/:id | frontend/src/models/modelRouter.js:19 | anything-llm-frontend | server/endpoints/modelRouter.js:30 |
| anything-llm-server | POST | /api/model-routers/new | frontend/src/models/modelRouter.js:31 | anything-llm-frontend | server/endpoints/modelRouter.js:53 |
| anything-llm-server | PUT | /api/model-routers/:id | frontend/src/models/modelRouter.js:44 | anything-llm-frontend | server/endpoints/modelRouter.js:75 |
| anything-llm-server | DELETE | /api/model-routers/:id | frontend/src/models/modelRouter.js:57 | anything-llm-frontend | server/endpoints/modelRouter.js:93 |
| anything-llm-server | POST | /api/model-routers/:id/rules/new | frontend/src/models/modelRouter.js:69 | anything-llm-frontend | server/endpoints/modelRouter.js:113 |
| anything-llm-server | PUT | /api/model-routers/:id/rules/:ruleId | frontend/src/models/modelRouter.js:83 | anything-llm-frontend | server/endpoints/modelRouter.js:163 |
| anything-llm-server | DELETE | /api/model-routers/:id/rules/:ruleId | frontend/src/models/modelRouter.js:99 | anything-llm-frontend | server/endpoints/modelRouter.js:184 |
| anything-llm-server | PUT | /api/model-routers/:id/rules/reorder | frontend/src/models/modelRouter.js:113 | anything-llm-frontend | server/endpoints/modelRouter.js:139 |
| anything-llm-server | POST | /api/admin/agent-skills/outlook/auth-url | frontend/src/models/outlookAgent.js:20 | anything-llm-frontend | server/endpoints/utils/outlookAgentUtils.js:22 |
| anything-llm-server | GET | /api/admin/agent-skills/outlook/status | frontend/src/models/outlookAgent.js:37 | anything-llm-frontend | server/endpoints/utils/outlookAgentUtils.js:135 |
| anything-llm-server | POST | /api/admin/agent-skills/outlook/revoke | frontend/src/models/outlookAgent.js:53 | anything-llm-frontend | server/endpoints/utils/outlookAgentUtils.js:173 |
| anything-llm-server | GET | /api/workspace/:slug/prompt-history | frontend/src/models/promptHistory.js:23 | anything-llm-frontend | server/endpoints/workspaces.js:951 |
| anything-llm-server | DELETE | /api/workspace/:slug/prompt-history | frontend/src/models/promptHistory.js:49 | anything-llm-frontend | server/endpoints/workspaces.js:972 |
| anything-llm-server | DELETE | /api/workspace/:slug/prompt-history/:id | frontend/src/models/promptHistory.js:69 | anything-llm-frontend | server/endpoints/workspaces.js:993 |
| anything-llm-server | GET | /api/scheduled-jobs | frontend/src/models/scheduledJobs.js:6 | anything-llm-frontend | server/endpoints/scheduledJobs.js:116 |
| anything-llm-server | POST | /api/scheduled-jobs/new | frontend/src/models/scheduledJobs.js:14 | anything-llm-frontend | server/endpoints/scheduledJobs.js:142 |
| anything-llm-server | GET | /api/scheduled-jobs/:id | frontend/src/models/scheduledJobs.js:24 | anything-llm-frontend | server/endpoints/scheduledJobs.js:199 |
| anything-llm-server | PUT | /api/scheduled-jobs/:id | frontend/src/models/scheduledJobs.js:32 | anything-llm-frontend | server/endpoints/scheduledJobs.js:221 |
| anything-llm-server | DELETE | /api/scheduled-jobs/:id | frontend/src/models/scheduledJobs.js:45 | anything-llm-frontend | server/endpoints/scheduledJobs.js:277 |
| anything-llm-server | POST | /api/scheduled-jobs/:id/toggle | frontend/src/models/scheduledJobs.js:54 | anything-llm-frontend | server/endpoints/scheduledJobs.js:294 |
| anything-llm-server | POST | /api/scheduled-jobs/:id/trigger | frontend/src/models/scheduledJobs.js:63 | anything-llm-frontend | server/endpoints/scheduledJobs.js:335 |
| anything-llm-server | GET | /api/scheduled-jobs/:id/runs | frontend/src/models/scheduledJobs.js:72 | anything-llm-frontend | server/endpoints/scheduledJobs.js:359 |
| anything-llm-server | GET | /api/scheduled-jobs/runs/:runId | frontend/src/models/scheduledJobs.js:80 | anything-llm-frontend | server/endpoints/scheduledJobs.js:34 |
| anything-llm-server | POST | /api/scheduled-jobs/runs/:runId/:action | frontend/src/models/scheduledJobs.js:88 | anything-llm-frontend | server/endpoints/scheduledJobs.js:64 |
| anything-llm-server | POST | /api/scheduled-jobs/runs/:runId/:action | frontend/src/models/scheduledJobs.js:97 | anything-llm-frontend | server/endpoints/scheduledJobs.js:64 |
| anything-llm-server | GET | /api/scheduled-jobs/available-tools | frontend/src/models/scheduledJobs.js:110 | anything-llm-frontend | server/endpoints/scheduledJobs.js:19 |
| anything-llm-server | POST | /api/scheduled-jobs/runs/:runId/:action | frontend/src/models/scheduledJobs.js:118 | anything-llm-frontend | server/endpoints/scheduledJobs.js:64 |
| anything-llm-server | GET | /api/ping | frontend/src/models/system.js:17 | anything-llm-frontend | server/endpoints/system.js:85 |
| anything-llm-server | GET | /api/onboarding | frontend/src/models/system.js:41 | anything-llm-frontend | server/endpoints/system.js:102 |
| anything-llm-server | POST | /api/onboarding | frontend/src/models/system.js:54 | anything-llm-frontend | server/endpoints/system.js:112 |
| anything-llm-server | GET | /api/setup-complete | frontend/src/models/system.js:62 | anything-llm-frontend | server/endpoints/system.js:125 |
| anything-llm-server | GET | /api/system/local-files/search | frontend/src/models/system.js:97 | anything-llm-frontend | server/endpoints/system.js:538 |
| anything-llm-server | POST | /api/system/local-files/by-docpaths | frontend/src/models/system.js:108 | anything-llm-frontend | server/endpoints/system.js:553 |
| anything-llm-server | GET | /api/system/check-token | frontend/src/models/system.js:128 | anything-llm-frontend | server/endpoints/system.js:136 |
| anything-llm-server | POST | /api/request-token | frontend/src/models/system.js:138 | anything-llm-frontend | server/endpoints/system.js:205 |
| anything-llm-server | GET | /api/system/refresh-user | frontend/src/models/system.js:156 | anything-llm-frontend | server/endpoints/system.js:166 |
| anything-llm-server | POST | /api/system/recover-account | frontend/src/models/system.js:168 | anything-llm-frontend | server/endpoints/system.js:404 |
| anything-llm-server | POST | /api/system/reset-password | frontend/src/models/system.js:186 | anything-llm-frontend | server/endpoints/system.js:429 |
| anything-llm-server | GET | /api/system/document-processing-status | frontend/src/models/system.js:205 | anything-llm-frontend | server/endpoints/system.js:568 |
| anything-llm-server | GET | /api/system/accepted-document-types | frontend/src/models/system.js:212 | anything-llm-frontend | server/endpoints/system.js:582 |
| anything-llm-server | POST | /api/system/update-env | frontend/src/models/system.js:220 | anything-llm-frontend | server/endpoints/system.js:601 |
| anything-llm-server | POST | /api/system/update-password | frontend/src/models/system.js:232 | anything-llm-frontend | server/endpoints/system.js:620 |
| anything-llm-server | POST | /api/system/enable-multi-user | frontend/src/models/system.js:244 | anything-llm-frontend | server/endpoints/system.js:666 |
| anything-llm-server | GET | /api/system/multi-user-mode | frontend/src/models/system.js:256 | anything-llm-frontend | server/endpoints/system.js:727 |
| anything-llm-server | DELETE | /api/system/remove-document | frontend/src/models/system.js:268 | anything-llm-frontend | server/endpoints/system.js:471 |
| anything-llm-server | DELETE | /api/system/remove-documents | frontend/src/models/system.js:280 | anything-llm-frontend | server/endpoints/system.js:486 |
| anything-llm-server | DELETE | /api/system/remove-folder | frontend/src/models/system.js:292 | anything-llm-frontend | server/endpoints/system.js:501 |
| anything-llm-server | POST | /api/system/upload-pfp | frontend/src/models/system.js:304 | anything-llm-frontend | server/endpoints/system.js:844 |
| anything-llm-server | POST | /api/system/upload-logo | frontend/src/models/system.js:319 | anything-llm-frontend | server/endpoints/system.js:971 |
| anything-llm-server | GET | /api/system/footer-data | frontend/src/models/system.js:343 | anything-llm-frontend | server/endpoints/system.js:771 |
| anything-llm-server | GET | /api/system/support-email | frontend/src/models/system.js:375 | anything-llm-frontend | server/endpoints/system.js:783 |
| anything-llm-server | GET | /api/system/custom-app-name | frontend/src/models/system.js:406 | anything-llm-frontend | server/endpoints/system.js:799 |
| anything-llm-server | GET | /api/system/default-system-prompt | frontend/src/models/system.js:435 | anything-llm-frontend | server/endpoints/system.js:883 |
| anything-llm-server | POST | /api/system/default-system-prompt | frontend/src/models/system.js:451 | anything-llm-frontend | server/endpoints/system.js:908 |
| anything-llm-server | GET | /api/system/pfp/:id | frontend/src/models/system.js:489 | anything-llm-frontend | server/endpoints/system.js:815 |
| anything-llm-server | DELETE | /api/system/remove-pfp | frontend/src/models/system.js:504 | anything-llm-frontend | server/endpoints/system.js:935 |
| anything-llm-server | GET | /api/system/is-default-logo | frontend/src/models/system.js:519 | anything-llm-frontend | server/endpoints/system.js:1009 |
| anything-llm-server | GET | /api/system/remove-logo | frontend/src/models/system.js:534 | anything-llm-frontend | server/endpoints/system.js:1022 |
| anything-llm-server | GET | /api/system/api-keys | frontend/src/models/system.js:547 | anything-llm-frontend | server/endpoints/system.js:1044 |
| anything-llm-server | POST | /api/system/generate-api-key | frontend/src/models/system.js:563 | anything-llm-frontend | server/endpoints/system.js:1065 |
| anything-llm-server | DELETE | /api/system/api-key/:id | frontend/src/models/system.js:580 | anything-llm-frontend | server/endpoints/system.js:1097 |
| anything-llm-server | POST | /api/system/custom-models | frontend/src/models/system.js:604 | anything-llm-frontend | server/endpoints/system.js:1121 |
| anything-llm-server | POST | /api/system/workspace-chats | frontend/src/models/system.js:627 | anything-llm-frontend | server/endpoints/system.js:1190 |
| anything-llm-server | POST | /api/system/event-logs | frontend/src/models/system.js:639 | anything-llm-frontend | server/endpoints/system.js:1149 |
| anything-llm-server | DELETE | /api/system/event-logs | frontend/src/models/system.js:651 | anything-llm-frontend | server/endpoints/system.js:1171 |
| anything-llm-server | DELETE | /api/system/workspace-chats/:id | frontend/src/models/system.js:662 | anything-llm-frontend | server/endpoints/system.js:1219 |
| anything-llm-server | POST | /api/system/user | frontend/src/models/system.js:690 | anything-llm-frontend | server/endpoints/system.js:1265 |
| anything-llm-server | GET | /api/system/slash-command-presets | frontend/src/models/system.js:704 | anything-llm-frontend | server/endpoints/system.js:1302 |
| anything-llm-server | POST | /api/system/slash-command-presets | frontend/src/models/system.js:720 | anything-llm-frontend | server/endpoints/system.js:1317 |
| anything-llm-server | POST | /api/system/slash-command-presets/:slashCommandId | frontend/src/models/system.js:741 | anything-llm-frontend | server/endpoints/system.js:1355 |
| anything-llm-server | DELETE | /api/system/slash-command-presets/:slashCommandId | frontend/src/models/system.js:762 | anything-llm-frontend | server/endpoints/system.js:1401 |
| anything-llm-server | GET | /api/request-token/sso/simple | frontend/src/models/system.js:812 | anything-llm-frontend | server/endpoints/system.js:361 |
| anything-llm-server | GET | /api/utils/metrics | frontend/src/models/system.js:840 | anything-llm-frontend | server/endpoints/utils.js:16 |
| anything-llm-server | POST | /api/system/validate-sql-connection | frontend/src/models/system.js:866 | anything-llm-frontend | server/endpoints/system.js:1589 |
| anything-llm-server | GET | /api/agent-skills/filesystem-agent/is-available | frontend/src/models/system.js:884 | anything-llm-frontend | server/endpoints/agentSkillWhitelist.js:22 |
| anything-llm-server | GET | /api/agent-skills/create-files-agent/is-available | frontend/src/models/system.js:898 | anything-llm-frontend | server/endpoints/agentSkillWhitelist.js:40 |
| anything-llm-server | GET | /api/agent-skills/image-generation/is-available | frontend/src/models/system.js:913 | anything-llm-frontend | server/endpoints/agentSkillWhitelist.js:58 |
| anything-llm-server | GET | /api/agent-skills/custom-skills-and-mcp/is-available | frontend/src/models/system.js:928 | anything-llm-frontend | server/endpoints/agentSkillWhitelist.js:75 |
| anything-llm-server | POST | /api/system/transcribe-audio | frontend/src/models/system.js:949 | anything-llm-frontend | server/endpoints/system.js:1552 |
| anything-llm-server | GET | /api/system/prompt-variables | frontend/src/models/systemPromptVariable.js:20 | anything-llm-frontend | server/endpoints/system.js:1428 |
| anything-llm-server | POST | /api/system/prompt-variables | frontend/src/models/systemPromptVariable.js:42 | anything-llm-frontend | server/endpoints/system.js:1446 |
| anything-llm-server | PUT | /api/system/prompt-variables/:id | frontend/src/models/systemPromptVariable.js:66 | anything-llm-frontend | server/endpoints/system.js:1482 |
| anything-llm-server | DELETE | /api/system/prompt-variables/:id | frontend/src/models/systemPromptVariable.js:90 | anything-llm-frontend | server/endpoints/system.js:1524 |
| anything-llm-server | GET | /api/telegram/config | frontend/src/models/telegram.js:10 | anything-llm-frontend | server/endpoints/telegram.js:18 |
| anything-llm-server | POST | /api/telegram/connect | frontend/src/models/telegram.js:27 | anything-llm-frontend | server/endpoints/telegram.js:76 |
| anything-llm-server | POST | /api/telegram/disconnect | frontend/src/models/telegram.js:47 | anything-llm-frontend | server/endpoints/telegram.js:162 |
| anything-llm-server | GET | /api/telegram/status | frontend/src/models/telegram.js:63 | anything-llm-frontend | server/endpoints/telegram.js:179 |
| anything-llm-server | GET | /api/telegram/pending-users | frontend/src/models/telegram.js:78 | anything-llm-frontend | server/endpoints/telegram.js:197 |
| anything-llm-server | GET | /api/telegram/approved-users | frontend/src/models/telegram.js:93 | anything-llm-frontend | server/endpoints/telegram.js:213 |
| anything-llm-server | POST | /api/telegram/approve-user | frontend/src/models/telegram.js:109 | anything-llm-frontend | server/endpoints/telegram.js:228 |
| anything-llm-server | POST | /api/telegram/deny-user | frontend/src/models/telegram.js:127 | anything-llm-frontend | server/endpoints/telegram.js:250 |
| anything-llm-server | POST | /api/telegram/update-config | frontend/src/models/telegram.js:145 | anything-llm-frontend | server/endpoints/telegram.js:294 |
| anything-llm-server | POST | /api/telegram/revoke-user | frontend/src/models/telegram.js:163 | anything-llm-frontend | server/endpoints/telegram.js:272 |
| anything-llm-server | POST | /api/utils/foundry/capabilities | frontend/src/models/utils/foundryUtils.js:7 | anything-llm-frontend | server/endpoints/utils/foundryUtilsEndpoints.js:13 |
| anything-llm-server | POST | /api/utils/lemonade/download-model | frontend/src/models/utils/lemonadeUtils.js:21 | anything-llm-frontend | server/endpoints/utils/lemonadeUtilsEndpoints.js:16 |
| anything-llm-server | POST | /api/utils/lemonade/delete-model | frontend/src/models/utils/lemonadeUtils.js:87 | anything-llm-frontend | server/endpoints/utils/lemonadeUtilsEndpoints.js:112 |
| anything-llm-server | POST | /api/workspace/new | frontend/src/models/workspace.js:14 | anything-llm-frontend | server/endpoints/workspaces.js:55 |
| anything-llm-server | POST | /api/workspace/:slug/update | frontend/src/models/workspace.js:28 | anything-llm-frontend | server/endpoints/workspaces.js:91 |
| anything-llm-server | POST | /api/workspace/:slug/update-embeddings | frontend/src/models/workspace.js:44 | anything-llm-frontend | server/endpoints/workspaces.js:234 |
| anything-llm-server | DELETE | /api/workspace/:slug/embed-queue | frontend/src/models/workspace.js:59 | anything-llm-frontend | server/endpoints/workspaces.js:1070 |
| anything-llm-server | GET | /api/workspace/:slug/chats | frontend/src/models/workspace.js:68 | anything-llm-frontend | server/endpoints/workspaces.js:451 |
| anything-llm-server | POST | /api/export-chat/:type | frontend/src/models/workspace.js:84 | anything-llm-frontend | server/endpoints/utils.js:39 |
| anything-llm-server | POST | /api/workspace/:slug/chat-feedback/:chatId | frontend/src/models/workspace.js:97 | anything-llm-frontend | server/endpoints/workspaces.js:587 |
| anything-llm-server | DELETE | /api/workspace/:slug/delete-chats | frontend/src/models/workspace.js:110 | anything-llm-frontend | server/endpoints/workspaces.js:478 |
| anything-llm-server | POST | /api/workspace/:slug/stream-chat | frontend/src/models/workspace.js:184 | anything-llm-frontend | server/endpoints/chat.js:24 |
| anything-llm-server | GET | /api/workspaces | frontend/src/models/workspace.js:243 | anything-llm-frontend | server/endpoints/workspaces.js:388 |
| anything-llm-server | GET | /api/workspace/:slug | frontend/src/models/workspace.js:254 | anything-llm-frontend | server/endpoints/workspaces.js:406 |
| anything-llm-server | GET | /api/workspace/:slug/llm-capabilities | frontend/src/models/workspace.js:269 | anything-llm-frontend | server/endpoints/workspaces.js:425 |
| anything-llm-server | DELETE | /api/workspace/:slug | frontend/src/models/workspace.js:278 | anything-llm-frontend | server/endpoints/workspaces.js:300 |
| anything-llm-server | DELETE | /api/workspace/:slug/reset-vector-db | frontend/src/models/workspace.js:288 | anything-llm-frontend | server/endpoints/workspaces.js:347 |
| anything-llm-server | POST | /api/workspace/:slug/upload | frontend/src/models/workspace.js:296 | anything-llm-frontend | server/endpoints/workspaces.js:121 |
| anything-llm-server | POST | /api/workspace/:slug/parse | frontend/src/models/workspace.js:306 | anything-llm-frontend | server/endpoints/workspacesParsedFiles.js:152 |
| anything-llm-server | POST | /api/workspace/:slug/upload-link | frontend/src/models/workspace.js:328 | anything-llm-frontend | server/endpoints/workspaces.js:191 |
| anything-llm-server | GET | /api/workspace/:slug/suggested-messages | frontend/src/models/workspace.js:339 | anything-llm-frontend | server/endpoints/workspaces.js:611 |
| anything-llm-server | POST | /api/workspace/:slug/suggested-messages | frontend/src/models/workspace.js:355 | anything-llm-frontend | server/endpoints/workspaces.js:629 |
| anything-llm-server | POST | /api/workspace/:slug/update-pin | frontend/src/models/workspace.js:374 | anything-llm-frontend | server/endpoints/workspaces.js:664 |
| anything-llm-server | GET | /api/workspace/:slug/tts/:chatId | frontend/src/models/workspace.js:393 | anything-llm-frontend | server/endpoints/workspaces.js:691 |
| anything-llm-server | POST | /api/workspace/:slug/update-chat | frontend/src/models/workspace.js:408 | anything-llm-frontend | server/endpoints/workspaces.js:545 |
| anything-llm-server | DELETE | /api/workspace/:slug/delete-edited-chats | frontend/src/models/workspace.js:423 | anything-llm-frontend | server/endpoints/workspaces.js:515 |
| anything-llm-server | PUT | /api/workspace/workspace-chats/:id | frontend/src/models/workspace.js:438 | anything-llm-frontend | server/endpoints/workspaces.js:815 |
| anything-llm-server | POST | /api/workspace/:slug/thread/fork | frontend/src/models/workspace.js:449 | anything-llm-frontend | server/endpoints/workspaces.js:739 |
| anything-llm-server | POST | /api/workspace/:slug/upload-and-embed | frontend/src/models/workspace.js:472 | anything-llm-frontend | server/endpoints/workspaces.js:841 |
| anything-llm-server | DELETE | /api/workspace/:slug/delete-parsed-files | frontend/src/models/workspace.js:486 | anything-llm-frontend | server/endpoints/workspacesParsedFiles.js:47 |
| anything-llm-server | POST | /api/workspace/:slug/embed-parsed-file/:fileId | frontend/src/models/workspace.js:498 | anything-llm-frontend | server/endpoints/workspacesParsedFiles.js:71 |
| anything-llm-server | POST | /api/workspace/:slug/move-parsed-files | frontend/src/models/workspace.js:516 | anything-llm-frontend | server/endpoints/workspacesParsedFiles.js:122 |
| anything-llm-server | DELETE | /api/workspace/:slug/remove-and-unembed | frontend/src/models/workspace.js:533 | anything-llm-frontend | server/endpoints/workspaces.js:922 |
| anything-llm-server | POST | /api/workspace/search | frontend/src/models/workspace.js:585 | anything-llm-frontend | server/endpoints/workspaces.js:1020 |
| anything-llm-server | GET | /api/workspace/:slug/is-agent-command-available | frontend/src/models/workspace.js:609 | anything-llm-frontend | server/endpoints/workspaces.js:1098 |
| anything-llm-server | GET | /api/workspace/:slug/threads | frontend/src/models/workspaceThread.js:10 | anything-llm-frontend | server/endpoints/workspaceThreads.js:67 |
| anything-llm-server | POST | /api/workspace/:slug/thread/new | frontend/src/models/workspaceThread.js:25 | anything-llm-frontend | server/endpoints/workspaceThreads.js:28 |
| anything-llm-server | POST | /api/workspace/:slug/thread/:threadSlug/update | frontend/src/models/workspaceThread.js:40 | anything-llm-frontend | server/endpoints/workspaceThreads.js:169 |
| anything-llm-server | DELETE | /api/workspace/:slug/thread/:threadSlug | frontend/src/models/workspaceThread.js:56 | anything-llm-frontend | server/endpoints/workspaceThreads.js:95 |
| anything-llm-server | DELETE | /api/workspace/:slug/thread-bulk-delete | frontend/src/models/workspaceThread.js:67 | anything-llm-frontend | server/endpoints/workspaceThreads.js:114 |
| anything-llm-server | GET | /api/workspace/:slug/thread/:threadSlug/chats | frontend/src/models/workspaceThread.js:79 | anything-llm-frontend | server/endpoints/workspaceThreads.js:137 |
| anything-llm-server | POST | /api/workspace/:slug/thread/:threadSlug/stream-chat | frontend/src/models/workspaceThread.js:111 | anything-llm-frontend | server/endpoints/chat.js:111 |
| anything-llm-server | DELETE | /api/workspace/:slug/thread/:threadSlug/delete-edited-chats | frontend/src/models/workspaceThread.js:177 | anything-llm-frontend | server/endpoints/workspaceThreads.js:192 |
| anything-llm-server | POST | /api/workspace/:slug/thread/:threadSlug/update-chat | frontend/src/models/workspaceThread.js:201 | anything-llm-frontend | server/endpoints/workspaceThreads.js:227 |
| anything-llm-document-collector | GET | /accepts | server/utils/collectorApi/index.js:93 | anything-llm-server | collector/index.js:217 |
| anything-llm-document-collector | POST | /process | server/utils/collectorApi/index.js:126 | anything-llm-server | collector/index.js:46 |
| anything-llm-document-collector | POST | /process-link | server/utils/collectorApi/index.js:167 | anything-llm-server | collector/index.js:110 |
| anything-llm-document-collector | POST | /process-raw-text | server/utils/collectorApi/index.js:202 | anything-llm-server | collector/index.js:189 |
| anything-llm-document-collector | POST | /util/convert-audio-to-wav | server/utils/collectorApi/index.js:240 | anything-llm-server | collector/index.js:164 |
| anything-llm-document-collector | POST | /util/get-link | server/utils/collectorApi/index.js:307 | anything-llm-server | collector/index.js:140 |
| anything-llm-document-collector | POST | /parse | server/utils/collectorApi/index.js:350 | anything-llm-server | collector/index.js:76 |
| anything-llm-document-collector | POST | /ext/:repo_platform-repo/branches | server/endpoints/extensions/index.js:27 | anything-llm-server | collector/extensions/index.js:67 |
| anything-llm-document-collector | POST | /ext/:repo_platform-repo | server/endpoints/extensions/index.js:51 | anything-llm-server | collector/extensions/index.js:37 |
| anything-llm-document-collector | POST | /ext/youtube-transcript | server/endpoints/extensions/index.js:73 | anything-llm-server | collector/extensions/index.js:97 |
| anything-llm-document-collector | POST | /ext/confluence | server/endpoints/extensions/index.js:89 | anything-llm-server | collector/extensions/index.js:148 |
| anything-llm-document-collector | POST | /ext/confluence | server/endpoints/extensions/index.js:95 | anything-llm-server | collector/extensions/index.js:148 |
| anything-llm-document-collector | POST | /ext/website-depth | server/endpoints/extensions/index.js:110 | anything-llm-server | collector/extensions/index.js:124 |
| anything-llm-document-collector | POST | /ext/website-depth | server/endpoints/extensions/index.js:116 | anything-llm-server | collector/extensions/index.js:124 |
| anything-llm-document-collector | POST | /ext/drupalwiki | server/endpoints/extensions/index.js:131 | anything-llm-server | collector/extensions/index.js:174 |
| anything-llm-document-collector | POST | /ext/drupalwiki | server/endpoints/extensions/index.js:137 | anything-llm-server | collector/extensions/index.js:174 |
| anything-llm-document-collector | POST | /ext/obsidian/vault | server/endpoints/extensions/index.js:153 | anything-llm-server | collector/extensions/index.js:202 |
| anything-llm-document-collector | POST | /ext/obsidian/vault | server/endpoints/extensions/index.js:159 | anything-llm-server | collector/extensions/index.js:202 |
| anything-llm-document-collector | POST | /ext/paperless-ngx | server/endpoints/extensions/index.js:175 | anything-llm-server | collector/extensions/index.js:222 |
| anything-llm-document-collector | POST | /ext/paperless-ngx | server/endpoints/extensions/index.js:181 | anything-llm-server | collector/extensions/index.js:222 |
| anything-llm-document-collector | POST | /ext/resync-source-document | server/jobs/sync-watched-documents.js:59 | anything-llm-server | collector/extensions/index.js:16 |
| anything-llm-server | GET | /api/ping | docker/docker-healthcheck.sh:5 | anything-llm | server/endpoints/system.js:85 |

## 11. Calls to external services

| method | path | to | what | caller |
| --- | --- | --- | --- | --- |
|  |  | openai | OpenAI chat completions, embeddings, and image generation | server/utils/AiProviders/openAi/index.js:28 |
|  |  | anthropic | Anthropic Claude chat and tool-calling completions | server/utils/AiProviders/anthropic/index.js:1 |
|  |  | ollama | Local Ollama chat and embedding inference | server/utils/AiProviders/ollama/index.js:1 |
|  |  | geminiai | Google Gemini completions and embeddings | server/utils/AiProviders/gemini/index.js:1 |
|  |  | azure.openai | Azure OpenAI chat and embeddings | server/utils/AiProviders/azureOpenAi/index.js:1 |
|  |  | aws.bedrock | AWS Bedrock inference | server/utils/AiProviders/bedrock/index.js:1 |
|  |  | gcp.vertex | Google Cloud Vertex AI inference | server/utils/AiProviders/vertex/index.js:1 |
|  |  | openrouter | OpenRouter multi-model completions | server/utils/AiProviders/openRouter/index.js:1 |
|  |  | elevenlabs | ElevenLabs text-to-speech synthesis | server/utils/TextToSpeech/elevenLabs/index.js:1 |
|  |  | deepgram | Deepgram speech-to-text transcription | server/utils/SpeechToText/deepgram/index.js:1 |
|  |  | lancedb | Embedded LanceDB vector upsert and similarity search | server/utils/vectorDbProviders/lance/index.js:29 |
|  |  | pinecone | Pinecone vector upsert and query | server/utils/vectorDbProviders/pinecone/index.js:1 |
|  |  | chromadb | ChromaDB vector upsert and query | server/utils/vectorDbProviders/chroma/index.js:1 |
|  |  | qdrant | Qdrant vector upsert and query | server/utils/vectorDbProviders/qdrant/index.js:1 |
|  |  | weaviate | Weaviate vector upsert and query | server/utils/vectorDbProviders/weaviate/index.js:1 |
|  |  | milvusdb | Milvus vector insert and search | server/utils/vectorDbProviders/milvus/index.js:1 |
|  |  | datastax | DataStax Astra DB vector operations | server/utils/vectorDbProviders/astra/index.js:1 |
|  |  | postgresql | PGVector embedding storage and cosine similarity queries | server/utils/vectorDbProviders/pgvector/index.js:1 |
|  |  | postgresql | SQL agent queries against external PostgreSQL | server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/Postgresql.js:14 |
|  |  | mysql | SQL agent queries against external MySQL | server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/MySQL.js:25 |
|  |  | mssql | SQL agent queries against external Microsoft SQL Server | server/utils/agents/aibitat/plugins/sql-agent/SQLConnectors/MSSQL.js:1 |
|  |  | posthog | Anonymous product telemetry event capture | server/models/telemetry.js:52 |
|  |  | telegram | Telegram Bot API polling and replies | server/utils/telegramBot/index.js:115 |
|  |  | Browser | VAPID Web Push notifications to subscribed browsers | server/utils/PushNotifications/index.js:184 |
|  |  | External MCP servers | MCP tool calls over stdio, SSE, or Streamable HTTP | server/utils/MCP/hypervisor/index.js:486 |
|  |  | google.gmail | Gmail inbox search, drafts, and send actions | server/utils/agents/aibitat/plugins/gmail/index.js:40 |
|  |  | google.calendar | Google Calendar event list and creation | server/utils/agents/aibitat/plugins/google-calendar/index.js:21 |
|  |  | microsoft.outlook | Microsoft Graph Outlook inbox search, drafts, and send actions | server/utils/agents/aibitat/plugins/outlook/index.js:24 |
| GET | /v1/{entityType}/{entityId}/pull | AnythingLLM Community Hub | Explore, pull, and publish Community Hub items | server/models/communityHub.js:80 |
|  |  | github | Fetch GitHub repo branches and files | collector/utils/extensions/RepoLoader/GithubRepo/RepoLoader/index.js:27 |
|  |  | gitlab | Fetch GitLab repo branches and files | collector/utils/extensions/RepoLoader/GitlabRepo/RepoLoader/index.js:1 |
|  |  | gitea | Fetch Gitea repo branches and files | collector/utils/extensions/RepoLoader/GiteaRepo/RepoLoader/index.js:1 |
|  |  | atlassian.confluence | Fetch Confluence space pages | collector/utils/extensions/Confluence/index.js:52 |
|  |  | youtube | Fetch YouTube transcripts | collector/utils/extensions/YoutubeTranscript/index.js:101 |
|  |  | openai | OpenAI Whisper audio transcription | collector/utils/WhisperProviders/OpenAiWhisper.js:1 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| prisma/api_keys | Prisma SQL table | server/prisma/schema.prisma:18 | entità | server/models/apiKeys.js | server/models/apiKeys.js |
| prisma/workspace_documents | Prisma SQL table | server/prisma/schema.prisma:27 | entità | server/jobs/embedding-worker.js, server/models/documents.js | server/models/documents.js |
| prisma/invites | Prisma SQL table | server/prisma/schema.prisma:42 | entità | server/models/invite.js | server/models/invite.js |
| prisma/system_settings | Prisma SQL table | server/prisma/schema.prisma:53 | entità | server/models/agentSkillWhitelist.js, server/models/systemSettings.js, server/prisma/seed.js | server/models/agentSkillWhitelist.js, server/models/systemSettings.js, server/prisma/seed.js |
| prisma/users | Prisma SQL table | server/prisma/schema.prisma:61 | entità | server/models/user.js | server/models/systemPromptVariables.js, server/models/user.js |
| prisma/recovery_codes | Prisma SQL table | server/prisma/schema.prisma:92 | entità | server/models/passwordRecovery.js | server/models/passwordRecovery.js |
| prisma/password_reset_tokens | Prisma SQL table | server/prisma/schema.prisma:102 | entità | server/models/passwordRecovery.js | server/models/passwordRecovery.js |
| prisma/document_vectors | Prisma SQL table | server/prisma/schema.prisma:113 | entità | server/models/documents.js, server/models/vectors.js | server/models/vectors.js |
| prisma/workspaces | Prisma SQL table | server/prisma/schema.prisma:121 | entità | server/models/modelRouter.js, server/models/workspace.js | server/models/modelRouter.js, server/models/systemPromptVariables.js, server/models/workspace.js, server/models/workspacesSuggestedMessages.js |
| prisma/workspace_threads | Prisma SQL table | server/prisma/schema.prisma:154 | entità | server/models/workspaceThread.js | server/endpoints/mobile/utils/index.js, server/models/workspaceThread.js |
| prisma/workspace_suggested_messages | Prisma SQL table | server/prisma/schema.prisma:170 | entità |  | server/models/workspacesSuggestedMessages.js |
| prisma/workspace_chats | Prisma SQL table | server/prisma/schema.prisma:182 | entità | server/models/user.js, server/models/workspaceChats.js | server/endpoints/mobile/utils/index.js, server/models/workspaceChats.js |
| prisma/workspace_agent_invocations | Prisma SQL table | server/prisma/schema.prisma:198 | entità | server/models/workspaceAgentInvocation.js | server/models/workspaceAgentInvocation.js |
| prisma/workspace_users | Prisma SQL table | server/prisma/schema.prisma:214 | entità | server/models/workspaceUsers.js | server/models/workspaceUsers.js |
| prisma/cache_data | Prisma SQL table | server/prisma/schema.prisma:224 | entità | server/models/cacheData.js | server/models/cacheData.js |
| prisma/embed_configs | Prisma SQL table | server/prisma/schema.prisma:235 | entità | server/models/embedConfig.js | server/models/embedConfig.js |
| prisma/embed_chats | Prisma SQL table | server/prisma/schema.prisma:256 | entità | server/models/embedChats.js | server/models/embedChats.js |
| prisma/event_logs | Prisma SQL table | server/prisma/schema.prisma:270 | entità | server/models/eventLogs.js | server/models/eventLogs.js |
| prisma/slash_command_presets | Prisma SQL table | server/prisma/schema.prisma:280 | entità | server/models/slashCommandsPresets.js | server/models/slashCommandsPresets.js |
| prisma/document_sync_queues | Prisma SQL table | server/prisma/schema.prisma:294 | entità | server/models/documentSyncQueue.js | server/models/documentSyncQueue.js |
| prisma/document_sync_executions | Prisma SQL table | server/prisma/schema.prisma:305 | entità | server/models/documentSyncRun.js | server/models/documentSyncRun.js |
| prisma/browser_extension_api_keys | Prisma SQL table | server/prisma/schema.prisma:314 | entità | server/models/browserExtensionApiKey.js | server/models/browserExtensionApiKey.js |
| prisma/temporary_auth_tokens | Prisma SQL table | server/prisma/schema.prisma:325 | entità | server/models/temporaryAuthToken.js | server/models/temporaryAuthToken.js |
| prisma/system_prompt_variables | Prisma SQL table | server/prisma/schema.prisma:337 | entità | server/models/systemPromptVariables.js | server/models/systemPromptVariables.js |
| prisma/prompt_history | Prisma SQL table | server/prisma/schema.prisma:351 | entità | server/models/promptHistory.js | server/models/promptHistory.js |
| prisma/desktop_mobile_devices | Prisma SQL table | server/prisma/schema.prisma:364 | entità | server/models/mobileDevice.js | server/models/mobileDevice.js |
| prisma/workspace_parsed_files | Prisma SQL table | server/prisma/schema.prisma:377 | entità | server/models/workspaceParsedFiles.js | server/models/workspaceParsedFiles.js |
| prisma/external_communication_connectors | Prisma SQL table | server/prisma/schema.prisma:394 | entità | server/models/externalCommunicationConnector.js | server/models/externalCommunicationConnector.js |
| prisma/scheduled_jobs | Prisma SQL table | server/prisma/schema.prisma:403 | entità | server/models/scheduledJob.js | server/models/scheduledJob.js |
| prisma/scheduled_job_runs | Prisma SQL table | server/prisma/schema.prisma:417 | entità | server/models/scheduledJobRun.js | server/models/scheduledJobRun.js |
| prisma/memories | Prisma SQL table | server/prisma/schema.prisma:431 | entità | server/models/memory.js | server/models/memory.js |
| prisma/model_routers | Prisma SQL table | server/prisma/schema.prisma:448 | entità | server/models/modelRouter.js | server/models/modelRouter.js |
| prisma/model_router_rules | Prisma SQL table | server/prisma/schema.prisma:461 | entità | server/models/modelRouterRule.js | server/models/modelRouterRule.js |
| lancedb/namespace | LanceDB vector namespace table | server/utils/vectorDbProviders/lance/index.js:29 | entità | server/utils/vectorDbProviders/lance/index.js, server/models/documents.js, server/jobs/embedding-worker.js, server/jobs/sync-watched-documents.js | server/utils/vectorDbProviders/lance/index.js, server/utils/chats/stream.js, server/utils/chats/embed.js, server/utils/chats/openaiCompatible.js |
| localStorage/anythingllm_authToken | Browser localStorage JWT token | frontend/src/utils/constants.js:5 | entità | frontend/src/components/Modals/Password/SingleUserAuth.jsx, frontend/src/components/Modals/Password/MultiUserAuth.jsx, frontend/src/pages/Login/SSO/simple.jsx | frontend/src/AuthContext.jsx |
| localStorage/anythingllm_user | Browser localStorage user profile JSON | frontend/src/utils/constants.js:4 | entità | frontend/src/components/Modals/Password/MultiUserAuth.jsx, frontend/src/pages/Login/SSO/simple.jsx, frontend/src/AuthContext.jsx | frontend/src/AuthContext.jsx |
| files/server-storage-sqlite-db | SQLite database file server/storage/anythingllm.db | server/prisma/schema.prisma:15 | filesystem | server/utils/prisma/index.js, server/prisma/seed.js | server/utils/prisma/index.js |
| files/server-storage-documents | Processed document JSON tree under server/storage/documents | server/utils/files/index.js:9, collector/utils/files/index.js:120 | filesystem | collector/utils/files/index.js, server/utils/files/index.js, server/jobs/cleanup-orphan-documents.js | server/utils/files/index.js, server/jobs/embedding-worker.js, server/models/documents.js |
| files/server-storage-comkey | Rolling 2048-bit RSA PEM keypair for server-to-collector signing | server/utils/comKey/index.js:6, collector/utils/comKey/index.js:5 | filesystem | server/utils/comKey/index.js | server/utils/comKey/index.js, collector/utils/comKey/index.js |
| files/server-storage-mcp-config | MCP servers config JSON storage/plugins/anythingllm_mcp_servers.json | server/utils/MCP/hypervisor/index.js:80 | filesystem | server/utils/MCP/hypervisor/index.js | server/utils/MCP/hypervisor/index.js |
| files/server-storage-vector-cache | Cached embedding vectors under server/storage/vector-cache | server/utils/files/index.js:17 | filesystem | server/utils/files/index.js | server/utils/files/index.js |
| files/server-storage-generated-files | Agent-generated files and images under server/storage | server/utils/files/index.js:25, server/endpoints/agentFileServer.js:24 | filesystem | server/jobs/cleanup-generated-files.js, server/jobs/cleanup-generated-images.js | server/endpoints/agentFileServer.js |
| files/collector-hotdir | Shared upload drop directory collector/hotdir | server/utils/files/index.js:21, collector/utils/files/index.js:159 | filesystem | server/endpoints/workspaces.js, collector/utils/files/index.js | collector/processSingleFile/index.js |

## 13. Configuration

| declared_in | key | reads | value |
| --- | --- | --- | --- |
| server/.env.example:1, docker/.env.example:1 | SERVER_PORT | server/index.js:93, server/index.js:198, docker/docker-healthcheck.sh:5 | 3001 |
| collector/.env.example:4, server/.env.example:535 | COLLECTOR_PORT | collector/utils/http/index.js:39, server/utils/collectorApi/index.js:39 | 8888 |
| frontend/.env.example:1 | VITE_API_BASE | frontend/src/utils/constants.js:1, frontend/src/utils/chat/agent.js:107 | /api |
| docker/.env.example:2, server/.env.example:427 | STORAGE_DIR | server/utils/files/index.js:10, server/utils/comKey/index.js:8, server/utils/vectorDbProviders/lance/index.js:26, docker/docker-entrypoint.sh:4 |  |
| server/.env.example:426 | AUTH_TOKEN | server/utils/middleware/validatedRequest.js:18, server/endpoints/system.js:325 |  |
| server/.env.example:2 | JWT_SECRET | server/utils/middleware/validatedRequest.js:19 |  |
| server/.env.example:4 | SIG_KEY | server/utils/EncryptionManager/index.js |  |
| server/.env.example:5 | SIG_SALT | server/utils/EncryptionManager/index.js |  |
| server/.env.example:10 | LLM_PROVIDER | server/models/systemSettings.js |  |
| server/.env.example:329 | VECTOR_DB | server/endpoints/api/openai/index.js:151 | lancedb |
| server/.env.example:211 | EMBEDDING_ENGINE | server/models/systemSettings.js |  |
| server/.env.example:526 | SIMPLE_SSO_ENABLED | server/utils/middleware/simpleSSOEnabled.js |  |
| server/utils/telemetry/index.js:9 | DISABLE_TELEMETRY | server/utils/telemetry/index.js:9, server/models/telemetry.js:50 |  |
| server/.env.example:447 | ENABLE_HTTPS | server/index.js:92, server/index.js:198 |  |

## 14. Commands the project declares

None.

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

None.

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Top-level documentation folders images/ and locales/ and root markdown/dot files | Documentation assets, translated READMEs, and repo metadata with no runtime role |
| Submodules embed/ and browser-extension/ source code | Tracked as Git submodules pointing to separate Mintplex-Labs repositories and absent in a shallow/non-recursive checkout; represented as unseen nodes |
| 40+ pluggable LLM providers, 10 optional external vector databases, 14 embedding engines, 7 TTS/STT providers, 16 web-search engines, and 3 SQL agent database connectors | Modeled via representative external service nodes (Openai, Anthropic, Ollama, Pinecone, Postgres, LanceDB, SQLite) rather than 90+ separate optional provider nodes; full provider catalog is listed in graph.json externals |
| External data connectors GitLab, Gitea, Paperless-ngx, DrupalWiki, and Obsidian Vault | Follow the identical Collector HTTP client -> Data connector routes pattern shown with GitHub, Confluence, and YouTube |
| extras/translator/index.mjs and extras/support/announcements/ | Maintainer-only i18n translation helper script and static in-app announcement JSON/image assets, not part of the core runtime services |
| server/utils/agents/aibitat/example/ | Standalone developer example scripts explicitly excluded from Docker image release triggers in .github/workflows/build-and-push-image.yaml:27 |

### Of the graph

| what | class |
| --- | --- |
| All 317 Express routes in server/endpoints/** are registered on apiRouter mounted at /api in server/index.js:98, so full paths span two lines | prefix_elsewhere |
| Developer API routes (/api/v1/*), public embed routes (/api/embed/:embedId/*), browser extension ingestion routes (/api/browser-extension/*), and mobile device routes (/api/mobile/*) are called by external clients, mobile apps, or absent Git submodules (embed/, browser-extension/) | no_caller_in_repository |
| Server-to-collector extension calls route dynamically through CollectorApi.forwardExtensionRequest at server/utils/collectorApi/index.js:265 | dynamic_url |
| 295 environment variables span 40+ optional LLM providers, 11 vector databases, 14 embedding engines, 7 TTS/STT providers, and 16 web-search engines; config lists core runtime keys while commands.json covers operational/required/security variables and notes the optional provider matrix | dynamic_dispatch |
| AI provider, embedding engine, vector DB, TTS/STT, and agent skill selections resolve dynamically at runtime from process.env and system_settings | dynamic_dispatch |
| Frontend UI action controls across 489 JSX files are not enumerated in entry_points.action; all 47 React Router pages and 241 joined route callers are captured | not_enumerated |
| Git submodules embed/ (a3a2fea57cfc753698110dd0973a607e3209f634) and browser-extension/ (385d36c0807221e6674d1325ef06505746c49ceb) are absent in this checkout; only prebuilt embed widget bundles exist in frontend/public/embed/ | submodule_absent |

### Of the commands

None.
