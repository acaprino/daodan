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
| flow steps | 120 |
| modules | 6 |
| entry points | 504 |
| routes joined to callers | 241 |
| external calls | 35 |
| stores | 43 |
| declared commands | 53 |
| proposed commands | 0 |
| environment variables | 308 |
| of which secret | 86 |
| logins | 7 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | where | evidence | routes | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AnythingLLM | altro |  |  |  | Self-hosted document RAG and AI-agent platform combining a React web app, an Express/Prisma API server, a Node.js document collector, embedded SQLite and LanceDB storage, and cloud deployment manifests. | . | `[{"at": "package.json:2", "has": "\"name\": \"anything-llm\""}, {"at": "README.md:1", "has": "AnythingLLM"}]` |  |  |  |  |  |  |  |
| Web app | applicazione |  | AnythingLLM | Browser | React and Vite single-page application for chatting with workspaces, uploading documents, managing AI agents and scheduled jobs, and administering the instance. | frontend | `[{"at": "frontend/package.json:2", "has": "\"name\": \"anything-llm-frontend\""}, {"at": "frontend/vite.config.js:21", "has": "port: 3000"}]` |  |  |  |  |  |  |  |
| API server | servizio o API |  | AnythingLLM |  | Express and Prisma backend on port 3001 exposing the web UI API, SSE chat streaming, agent WebSockets, developer/OpenAI-compatible REST API, embed/extension/mobile APIs, Telegram bot, Web Push, and Bree background workers. | server | `[{"at": "server/package.json:2", "has": "\"name\": \"anything-llm-server\""}, {"at": "server/index.js:198", "has": "process.env.SERVER_PORT \|\| 3001"}]` |  |  |  |  |  |  |  |
| Document collector | servizio o API |  | AnythingLLM |  | Dedicated Express service on port 8888 that parses uploaded files, scrapes web pages via Puppeteer, transcribes audio, and pulls content from external repositories and wikis into server document JSON files. | collector | `[{"at": "collector/package.json:2", "has": "\"name\": \"anything-llm-document-collector\""}, {"at": "collector/utils/http/index.js:4", "has": "DEFAULT_COLLECTOR_PORT = 8888"}]` |  |  |  |  |  |  |  |
| Application database | database |  | AnythingLLM | SQLite | Prisma-managed relational database (SQLite by default at server/storage/anythingllm.db, PostgreSQL optional) storing users, workspaces, documents, chats, embeds, API keys, sync queues, scheduled jobs, memories, and model routers. | server/prisma, server/utils/prisma | `[{"at": "server/prisma/schema.prisma:14", "has": "provider = \"sqlite\""}, {"at": "server/prisma/schema.prisma:15", "has": "file:../storage/anythingllm.db"}]` |  |  |  |  |  |  |  |
| Vector store | database |  | AnythingLLM | LanceDB | Pluggable vector database and embedding layer defaulting to embedded LanceDB under server/storage/lancedb, with 9 optional external vector database providers and 14 embedding engines. | server/utils/vectorDbProviders, server/utils/EmbeddingEngines | `[{"at": "server/utils/vectorDbProviders/lance/index.js:1", "has": "@lancedb/lancedb"}, {"at": "server/.env.example:329", "has": "VECTOR_DB=\"lancedb\""}]` |  |  |  |  |  |  |  |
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
| Gmail | servizio o API | external |  |  | The user's Gmail, reached by the AI agent skill through a Google Apps Script web app the user deploys (script.google.com/macros), to search threads, draft replies, and send emails. |  | `[{"at": "server/utils/agents/aibitat/plugins/gmail/index.js:33", "has": "gmailAgent"}]` |  | server/utils/agents/aibitat/plugins/gmail/index.js:33 |  | google.gmail | piattaforma di integrazione | mailbox integration for AI agent skill | Google API calls from Gmail agent plugin |
| Google Calendar | servizio o API | external |  |  | The user's Google Calendar, reached by the AI agent skill through a Google Apps Script web app the user deploys (script.google.com/macros), to inspect schedules and create or update events. |  | `[{"at": "server/utils/agents/aibitat/plugins/google-calendar/index.js:14", "has": "googleCalendarAgent"}]` |  | server/utils/agents/aibitat/plugins/google-calendar/index.js:14 |  | google.calendar | piattaforma di integrazione | calendar integration for AI agent skill | Google API calls from Google Calendar agent plugin |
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
| 3 | System setting and credential record | Auth and system routes | multi-user mode flag | legge | server/endpoints/system.js:209 | SystemSettings.isMultiUserMode() |
| 4 | User | Auth and system routes | user record and bcrypt password hash | legge | server/endpoints/system.js:222 | User._get({ username |
| 5 | Auth and system routes | System setting and credential record | login audit event | scrive | server/endpoints/system.js:287 | "login_event" |
| 6 | Auth and system routes | Login and SSO screen | signed JWT session token and user profile | trasferisce | server/endpoints/system.js:297 | makeJWT( |
| 7 | Login and SSO screen | Browser session storage | JWT token and user profile saved to localStorage | scrive | frontend/src/components/Modals/Password/MultiUserAuth.jsx:210 | window.localStorage.setItem(AUTH_TOKEN, token) |
| 8 | Login and SSO screen | Workspace chat | redirect to home workspace view | chiama | frontend/src/components/Modals/Password/MultiUserAuth.jsx:211 | window.location = paths.home() |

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
| 5 | Auth and system routes | Login and SSO screen | session JWT and user profile | trasferisce | server/endpoints/system.js:397 | token: sessionToken |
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
| 3 | Workspace and document routes | Collector hotdir and scratch storage | uploaded file persisted into collector/hotdir via multer | scrive | server/utils/files/multer.js:15 | ../../../collector/hotdir |
| 4 | Workspace and document routes | Collector HTTP client | hotdir filename and processing options | chiama | server/endpoints/workspaces.js:156 | Collector.processDocument( |
| 5 | Collector HTTP client | Document processing routes | RSA-signed POST /process request to 127.0.0.1:8888 | chiama | server/utils/collectorApi/index.js:126 | ${this.endpoint}/process |
| 6 | Collector hotdir and scratch storage | Document processing routes | raw uploaded file read from hotdir | legge | collector/processSingleFile/index.js:27 | path.resolve(WATCH_DIRECTORY, targetFilename) |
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
| 3 | Workspace and document routes | Background worker scheduler | queued document paths dispatched to isolated embedding-worker process (native embedder only; other embedders run Document.addDocuments in the request) | chiama | server/endpoints/workspaces.js:262 | await embedFiles( |
| 4 | Server storage directory | Background worker scheduler | processed document text and metadata JSON | legge | server/jobs/embedding-worker.js:78 | await fileData(filePath) |
| 5 | Background worker scheduler | Vector store | chunked document text vectorized and upserted to namespace | chiama | server/jobs/embedding-worker.js:108 | VectorDb.addDocumentToNamespace( |
| 6 | Vector store | Document vector | stored vector embeddings and chunk payloads | scrive | server/utils/vectorDbProviders/lance/index.js:265 | await collection.add(data) |
| 7 | Background worker scheduler | Workspace document | workspace_documents row created | scrive | server/jobs/embedding-worker.js:126 | workspace_documents.create |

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
| 3 | Workspace | Chat and streaming routes | workspace settings, prompt, and chat provider selection | legge | server/endpoints/chat.js:25 | validWorkspaceSlug |
| 4 | Document vector | Chat and streaming routes | top-N similar document chunks for RAG context | legge | server/utils/chats/stream.js:196 | VectorDb.performSimilaritySearch( |
| 5 | Chat and streaming routes | LLM and audio provider layer | assembled messages with retrieved context and chat history | chiama | server/utils/chats/stream.js:342 | LLMConnector.streamGetChatCompletion |
| 6 | LLM and audio provider layer | Openai | streaming Responses API request | chiama | server/utils/AiProviders/openAi/index.js:222 | this.openai.responses.create(body) |
| 7 | Chat and streaming routes | Workspace chat and thread | prompt, streamed answer, and source citations saved | scrive | server/utils/chats/stream.js:375 | WorkspaceChats.new(completedChat) |
| 8 | Chat and streaming routes | Workspace chat | Server-Sent Events token chunks and citations | trasferisce | server/utils/chats/stream.js:377 | writeResponseChunk(response, { |

### AI agent WebSocket session and tool execution

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | End user, Workspace chat, Chat and streaming routes, AI agent and MCP runtime, Workspace chat and thread, LLM and audio provider layer, External MCP servers, Gmail, Google Calendar, Microsoft Outlook |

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
| 2 | Workspace chat | Chat and streaming routes | @agent prompt on SSE POST /api/workspace/:slug/stream-chat | chiama | frontend/src/models/workspace.js:184 | fetchEventSource(`${API_BASE}/workspace/${slug}/stream-chat` |
| 3 | Chat and streaming routes | Workspace chat and thread | agent invocation record with prompt and UUID | scrive | server/utils/chats/agents.js:96 | WorkspaceAgentInvocation.new({ |
| 4 | Workspace chat | AI agent and MCP runtime | WebSocket connection to WS /api/agent-invocation/:uuid | chiama | frontend/src/components/WorkspaceChat/ChatContainer/index.jsx:384 | new WebSocket( |
| 5 | Workspace chat and thread | AI agent and MCP runtime | agent invocation UUID, prompt, and workspace context | legge | server/endpoints/agentWebsocket.js:31 | new AgentHandler( |
| 6 | AI agent and MCP runtime | LLM and audio provider layer | multi-turn tool-calling completions | chiama | server/endpoints/agentWebsocket.js:69 | agentHandler.startAgentCluster() |
| 7 | AI agent and MCP runtime | External MCP servers | MCP tool discovery and invocation over stdio, SSE, or HTTP | chiama | server/utils/MCP/hypervisor/index.js:486 | StdioClientTransport |
| 8 | AI agent and MCP runtime | Gmail | email search, draft, and send actions posted to the user's Google Apps Script web app deployment | chiama | server/utils/agents/aibitat/plugins/gmail/lib.js:349 | fetch(this.#getBaseUrl() |
| 9 | AI agent and MCP runtime | Google Calendar | calendar list and event actions posted to the user's Google Apps Script web app deployment | chiama | server/utils/agents/aibitat/plugins/google-calendar/lib.js:142 | fetch(this.#getBaseUrl() |
| 10 | AI agent and MCP runtime | Microsoft Outlook | Microsoft Graph inbox search and draft actions | chiama | server/utils/agents/aibitat/plugins/outlook/lib.js:970 | fetch(url, { |
| 11 | AI agent and MCP runtime | Workspace chat | streamed thought traces, tool approvals, and final response | trasferisce | server/utils/agents/aibitat/plugins/websocket.js:209 | socket.send( |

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
| 7 | Embed, extension and mobile APIs | Embed chat widget | streamed SSE reply chunks | trasferisce | server/utils/chats/embed.js:220 | LLMConnector.handleStream(response, stream |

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
| 6 | Developer and OpenAI API | API client | OpenAI-formatted JSON or SSE completion response | trasferisce | server/endpoints/api/openai/index.js:158 | response.status(200).json(chatResult) |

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
| 1 | Administrator | Workspace chat | repository, wiki, or YouTube URL submitted in Data Connectors modal | attiva | frontend/src/components/Modals/ManageWorkspace/DataConnectors/Connectors/Github/index.jsx:34 | System.dataConnectors.github.collect |
| 2 | Workspace chat | Workspace and document routes | connector request on POST /api/ext/* | chiama | frontend/src/models/dataConnector.js:29 | ${API_BASE}/ext/github/repo |
| 3 | Workspace and document routes | Collector HTTP client | forwarded connector payload | chiama | server/endpoints/extensions/index.js:50 | forwardExtensionRequest({ |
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
| 1 | Workspace document | Background worker scheduler | stale watched document queue entries due for refresh | legge | server/jobs/sync-watched-documents.js:265 | DocumentSyncQueue.staleDocumentQueues() |
| 2 | Background worker scheduler | Collector HTTP client | resync request with original source metadata | chiama | server/jobs/sync-watched-documents.js:58 | collector.forwardExtensionRequest |
| 3 | Collector HTTP client | Data connector routes | RSA-signed POST /ext/resync-source-document | chiama | collector/extensions/index.js:16 | "/ext/resync-source-document" |
| 4 | Background worker scheduler | Vector store | re-embedded refreshed document content | chiama | server/jobs/sync-watched-documents.js:109 | vectorDatabase.addDocumentToNamespace |
| 5 | Vector store | Document vector | updated chunk vectors in namespace | scrive | server/utils/vectorDbProviders/lance/index.js:265 | await collection.add(data) |
| 6 | Background worker scheduler | Workspace document | updated nextSyncAt and document_sync_executions run status | scrive | server/jobs/sync-watched-documents.js:236 | nextSyncAt: |

### Automated chat memory extraction

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | operativo |
| nodes | Background worker scheduler, Workspace chat and thread, Memory, AI agent and MCP runtime |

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
| 3 | Background worker scheduler | AI agent and MCP runtime | observer prompt over recent chats run through an AIbitat instance on the system LLM provider | chiama | server/jobs/helpers/memory-extraction-utils.js:138 | new AIbitat({ provider, model, maxRounds: 3 }) |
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
| 4 | Background worker scheduler | LLM and audio provider layer | chat or agent completion | chiama | server/utils/telegramBot/chat/stream.js:280 | LLMConnector.streamGetChatCompletion(messages) |
| 5 | Background worker scheduler | Workspace chat and thread | conversation turn persisted | scrive | server/utils/telegramBot/chat/stream.js:333 | WorkspaceChats.new({ |
| 6 | Telegram and Web Push gateways | Telegram | formatted bot reply and generated files | chiama | server/utils/telegramBot/index.js:631 | this.#bot.sendMessage(chatId, messageText |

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
| state change | Server storage directory | Community Hub agent skill installed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Admin and system settings | explore or import item by Community Hub ID | attiva | frontend/src/pages/GeneralSettings/CommunityHub/ImportItem/Steps/PullAndReview/HubItem/AgentSkill.jsx:22 | CommunityHub.importBundleItem(settings.itemId) |
| 2 | Admin and system settings | Admin and governance routes | POST /api/community-hub/import with importId | chiama | frontend/src/models/communityHub.js:54 | ${API_BASE}/community-hub/import |
| 3 | System setting and credential record | Admin and governance routes | optional Community Hub connection key | legge | server/models/communityHub.js:78 | SystemSettings.hubSettings() |
| 4 | Admin and governance routes | AnythingLLM Community Hub | GET /v1/explore or /{entityType}/{entityId}/pull | chiama | server/models/communityHub.js:80 | ${this.apiBase}/${entityType}/${entityId}/pull |
| 5 | Admin and governance routes | Server storage directory | imported agent skill zip extracted into storage/plugins (agent-skill is the only importable bundle type) | scrive | server/endpoints/communityHub.js:140 | CommunityHub. |

### Browser extension and mobile pairing

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | End user, Browser extension, Mobile device, Embed, extension and mobile APIs, System setting and credential record, Collector HTTP client, Document processing routes, Workspace document |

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
| 6 | Embed, extension and mobile APIs | Workspace document | converted page document embedded into the target workspace | scrive | server/endpoints/browserExtension.js:138 | Document.addDocuments( |
| 7 | Mobile device | Embed, extension and mobile APIs | device registration on POST /api/mobile/register | chiama | server/endpoints/mobile/index.js:122 | "/mobile/register" |
| 8 | Embed, extension and mobile APIs | System setting and credential record | desktop_mobile_devices pairing entry created | scrive | server/endpoints/mobile/index.js:127 | MobileDevice.create( |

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
| 1 | Administrator | Admin and system settings | create user, invite, or developer API key | attiva | frontend/src/pages/Admin/Users/NewUserModal/index.jsx:39 | Admin.newUser(data) |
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
| 6 | Telemetry client | PostHog | anonymized usage event when telemetry enabled in production | chiama | server/models/telemetry.js:114 | client.capture({ |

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

| name | type | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| anything-llm |  | . | yarn | package.json |  | javascript, shell, dockerfile, yaml, markdown | `[{"tool": "node", "version": "v24.22.2", "declared_in": ".nvmrc"}, {"tool": "node", "version": ">=18", "declared_in": "package.json"}, {"tool": "yarn", "version": "1.22.19", "declared_in": "docker/Dockerfile"}, {"tool": "uv", "version": "0.6.10", "declared_in": "docker/Dockerfile"}]` | nodejs, yarn, jest, concurrently, eslint, docker, docker-compose, github-actions | `{"command": "yarn dev", "declared_in": "package.json:29"}` | `{"command": "yarn test", "declared_in": "package.json:21", "runner": "jest", "source": "project"}` | no | Root package of AnythingLLM: the scripts that set up, start, test and lint the server, the frontend and the collector, with the Jest tests run from here. |
| anything-llm-server | service | server | yarn | server/package.json | server/yarn.lock | javascript, sql, prisma, css, html | `[{"tool": "node", "version": "v18.18.0", "declared_in": "server/.nvmrc"}, {"tool": "node", "version": ">=18.12.1", "declared_in": "server/package.json"}]` | nodejs, express, express-ws, prisma, sqlite, postgresql, lancedb, pinecone, chromadb, qdrant, weaviate, milvus, astra-db, mysql, mssql, elevenlabs, transformers, langchain, openai, anthropic, ollama, mcp, bree, jsonwebtoken, bcryptjs, multer, swagger, posthog, telegram, web-push, winston, nodemon, eslint | `{"command": "yarn dev", "declared_in": "server/package.json:13", "port": 3001}` |  | yes | Express and Prisma API server of AnythingLLM: endpoints to process or create content for chatting, workspaces, agents and vector storage. |
| anything-llm-frontend | web | frontend | yarn | frontend/package.json | frontend/yarn.lock | javascript, jsx, html, css | `[{"tool": "node", "version": "v18.18.0", "declared_in": "frontend/.nvmrc"}]` | react, react-router-dom, vite, tailwindcss, postcss, i18next, recharts, tremor, markdown-it, katex, onnxruntime-web, fetch-event-source, eslint | `{"command": "yarn dev", "declared_in": "frontend/package.json:8", "port": 3000}` |  | yes | React and Vite web interface of AnythingLLM. |
| anything-llm-document-collector | service | collector | yarn | collector/package.json | collector/yarn.lock | javascript | `[{"tool": "node", "version": "v18.18.0", "declared_in": "collector/.nvmrc"}, {"tool": "node", "version": ">=18.12.1", "declared_in": "collector/package.json"}]` | nodejs, express, puppeteer, tesseract.js, pdf-parse, mammoth, officeparser, sharp, langchain, openai, transformers, youtubei.js, winston, nodemon, eslint | `{"command": "yarn dev", "declared_in": "collector/package.json:13", "port": 8888}` |  | yes | Document collector server: Express endpoints that parse files and links into documents for the server. |
| anythingllm |  | cloud-deployments/helm/charts/anythingllm | helm | cloud-deployments/helm/charts/anythingllm/Chart.yaml |  | yaml, go template |  | helm, kubernetes |  |  | no | Helm chart that deploys the AnythingLLM container on Kubernetes. |
|  |  | cloud-deployments/digitalocean/terraform | terraform | cloud-deployments/digitalocean/terraform/main.tf |  | hcl | `[{"tool": "terraform", "version": ">= 1.0.0", "declared_in": "cloud-deployments/digitalocean/terraform/main.tf"}]` | terraform, digitalocean |  |  | no | Terraform configuration that creates a DigitalOcean droplet running the AnythingLLM container. |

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

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | runner | scope | configured_in | before | needs | note | in_daodan | targets | shell | also_in | env | port | port_in | surface | whole_system | ports | launcher | from_docs | evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | anything-llm |  |  | . | yarn, test | ci | dichiarato | .github/workflows/run-tests.yaml:76 | yarn test | Runs every Jest suite of the repository, server and collector tests included, in CI. | jest | unit | jest.config.cjs:2 | `[{"root": ".", "argv": ["yarn", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/run-tests.yaml:59"}, {"root": ".", "argv": ["cd", "server", "&&", "yarn", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/run-tests.yaml:63"}, {"root": ".", "argv": ["cd", "collector", "&&", "yarn", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/run-tests.yaml:67"}, {"root": ".", "argv": ["yarn", "setup:envs", "&&", "yarn", "prisma:setup"], "declared_in": ".github/workflows/run-tests.yaml:73"}]` | `{"tools": [{"name": "node 24", "at": ".github/workflows/run-tests.yaml:25"}]}` | The root jest configuration only ignores node_modules, so this one run covers server/__tests__ and collector/__tests__. CI runs yarn prisma:setup first; the suites read stub the database (jest.mock of the Prisma client or the models, or jest.spyOn), and whether any suite needs the SQLite file was not established. | not measured | anything-llm-server, anything-llm-document-collector |  |  |  |  |  |  |  |  |  |  |  |
| tests | anything-llm |  |  | . | yarn, test | project | dichiarato | package.json:21 | "test": "jest" | Runs every Jest suite of the repository, server and collector tests included. | jest | unit | jest.config.cjs:2 |  |  | Same run as the CI entry; CI runs yarn prisma:setup before it (run-tests.yaml:73). | not measured | anything-llm-server, anything-llm-document-collector |  |  |  |  |  |  |  |  |  |  |  |
| prepares | anything-llm |  |  | . | yarn, install, --frozen-lockfile | ci | dichiarato | .github/workflows/run-tests.yaml:59 | yarn install --frozen-lockfile | Installs the root dependencies (Jest, concurrently) from the lockfile in CI. |  |  |  |  | `{"tools": [{"name": "node 24", "at": ".github/workflows/run-tests.yaml:25"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | anything-llm-server |  |  | . | cd, server, &&, yarn, install, --frozen-lockfile | ci | dichiarato | .github/workflows/run-tests.yaml:63 | cd server && yarn install --frozen-lockfile | Installs the server dependencies from the lockfile in CI. |  |  |  |  | `{"tools": [{"name": "node 24", "at": ".github/workflows/run-tests.yaml:25"}]}` |  | not measured |  | yes | .github/workflows/lint.yaml:61 |  |  |  |  |  |  |  |  |  |
| prepares | anything-llm-document-collector |  |  | . | cd, collector, &&, yarn, install, --frozen-lockfile | ci | dichiarato | .github/workflows/run-tests.yaml:67 | cd collector && yarn install --frozen-lockfile | Installs the collector dependencies from the lockfile in CI, without the Puppeteer browser download. |  |  |  |  | `{"tools": [{"name": "node 24", "at": ".github/workflows/run-tests.yaml:25"}], "env": [{"name": "PUPPETEER_SKIP_DOWNLOAD", "at": ".github/workflows/run-tests.yaml:69"}, {"name": "SHARP_IGNORE_GLOBAL_LIBVIPS", "at": ".github/workflows/run-tests.yaml:70"}]}` |  | not measured |  | yes | .github/workflows/lint.yaml:97 | `{"PUPPETEER_SKIP_DOWNLOAD": "true", "SHARP_IGNORE_GLOBAL_LIBVIPS": "true"}` |  |  |  |  |  |  |  |  |
| prepares | anything-llm-frontend |  |  | . | cd, frontend, &&, yarn, install, --frozen-lockfile | ci | dichiarato | .github/workflows/lint.yaml:79 | cd frontend && yarn install --frozen-lockfile | Installs the frontend dependencies from the lockfile in the lint workflow. |  |  |  |  | `{"tools": [{"name": "node 24", "at": ".github/workflows/lint.yaml:72"}]}` |  | not measured |  | yes |  |  |  |  |  |  |  |  |  |  |
| prepares | anything-llm |  |  | . | yarn, setup:envs, &&, yarn, prisma:setup | ci | dichiarato | .github/workflows/run-tests.yaml:73 | yarn setup:envs && yarn prisma:setup | Creates the env files and the SQLite database (generate, migrate, seed) before the tests. |  |  |  | `[{"root": ".", "argv": ["yarn", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/run-tests.yaml:59"}, {"root": ".", "argv": ["cd", "server", "&&", "yarn", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/run-tests.yaml:63"}, {"root": ".", "argv": ["cd", "collector", "&&", "yarn", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/run-tests.yaml:67"}]` | `{"tools": [{"name": "node 24", "at": ".github/workflows/run-tests.yaml:25"}]}` |  | not measured | anything-llm-server, anything-llm-frontend, anything-llm-document-collector | yes |  |  |  |  |  |  |  |  |  |  |
| prepares | anything-llm |  |  | . | yarn, setup | project | dichiarato | package.json:24 | "setup": | Installs the dependencies of server, collector and frontend, copies the env templates and creates the database. |  |  |  |  | `{"tools": [{"name": "yarn", "at": "package.json:24"}]}` | CONTRIBUTING.md:76 tells the same command to contributors. | not measured | anything-llm-server, anything-llm-frontend, anything-llm-document-collector |  |  |  |  |  |  |  |  |  |  |  |
| prepares | anything-llm |  |  | . | yarn, setup:envs | project | dichiarato | package.json:25 | "setup:envs": | Copies the .env.example files of frontend, server, collector and docker to their working names without overwriting existing ones. |  |  |  |  | `{"files": [{"name": "server/.env.example", "at": "package.json:25"}, {"name": "frontend/.env.example", "at": "package.json:25"}]}` |  | not measured | anything-llm-server, anything-llm-frontend, anything-llm-document-collector |  |  |  |  |  |  |  |  |  |  |  |
| prepares | anything-llm |  |  | . | yarn, prisma:generate | project | dichiarato | package.json:30 | "prisma:generate": | Generates the Prisma client of the server. |  |  |  |  |  |  | not measured | anything-llm-server |  |  |  |  |  |  |  |  |  |  |  |
| prepares | anything-llm |  |  | . | yarn, prisma:migrate | project | dichiarato | package.json:31 | "prisma:migrate": | Applies the Prisma migrations to the SQLite database of the server in development. |  |  |  |  |  |  | not measured | anything-llm-server |  |  |  |  |  |  |  |  |  |  |  |
| prepares | anything-llm |  |  | . | yarn, prisma:seed | project | dichiarato | package.json:32 | "prisma:seed": | Seeds the database with the default system settings. |  |  |  |  |  |  | not measured | anything-llm-server |  |  |  |  |  |  |  |  |  |  |  |
| prepares | anything-llm |  |  | . | yarn, prisma:setup | project | dichiarato | package.json:33 | "prisma:setup": | Runs prisma generate, migrate and seed in order. |  |  |  |  |  |  | not measured | anything-llm-server |  |  |  |  |  |  |  |  |  |  |  |
| prepares | anything-llm |  |  | . | yarn, prisma:reset | project | dichiarato | package.json:34 | "prisma:reset": | Empties the SQLite database file and migrates it again. |  |  |  |  |  | Destroys the local database content. | not measured | anything-llm-server |  |  |  |  |  |  |  |  |  |  |  |
| starts | anything-llm |  |  | . | yarn, dev:server | project | dichiarato | package.json:26 | "dev:server": | Starts the server in development mode from the root. |  |  |  |  | `{"commands": [{"name": "yarn prisma:setup", "at": "package.json:33"}], "files": [{"name": "server/.env.development", "at": "package.json:25"}]}` |  | not measured | anything-llm-server |  |  |  | 3001 | server/index.js:198 |  |  |  |  |  |  |
| starts | anything-llm |  |  | . | yarn, dev:collector | project | dichiarato | package.json:27 | "dev:collector": | Starts the document collector in development mode from the root. |  |  |  |  |  |  | not measured | anything-llm-document-collector |  |  |  | 8888 | collector/utils/http/index.js:4 |  |  |  |  |  |  |
| starts | anything-llm | Web app |  | . | yarn, dev:frontend | project | dichiarato | package.json:28 | "dev:frontend": | Starts the Vite dev server of the frontend from the root. |  |  |  |  | `{"services": [{"name": "anything-llm-server on port 3001", "at": "frontend/.env.example:1"}]}` |  | not measured | anything-llm-frontend |  |  |  | 3000 | frontend/vite.config.js:21 | web |  |  |  |  |  |
| starts | anything-llm | Web app |  | . | yarn, prod:server | project | dichiarato | package.json:35 | "prod:server": | Starts the server in production mode from the root; it serves the built UI from server/public. |  |  |  |  | `{"env": [{"name": "STORAGE_DIR", "at": "server/utils/files/index.js:10"}], "commands": [{"name": "yarn prod:frontend", "at": "package.json:36"}]}` |  | not measured | anything-llm-server |  |  |  | 3001 | server/index.js:198 | web |  |  |  |  |  |
| builds | anything-llm | Web app |  | . | yarn, prod:frontend | project | dichiarato | package.json:36 | "prod:frontend": | Builds the frontend bundle from the root. |  |  |  |  |  | The build writes frontend/dist; the server serves it from server/public, so BARE_METAL.md:47 copies it there. | not measured | anything-llm-frontend |  |  |  |  |  |  |  |  |  |  |  |
| starts |  | Web app |  | . | yarn, dev | project | dichiarato | package.json:29 | "dev": | Runs server, frontend and collector together in development mode with concurrently. |  |  |  |  | `{"commands": [{"name": "yarn setup", "at": "package.json:24"}]}` | Open http://localhost:3000; the frontend talks to the server at the VITE_API_BASE of frontend/.env. | not measured |  |  |  |  | 3000 | frontend/vite.config.js:21 | web | yes | `[{"service": "frontend", "port": 3000, "port_in": "frontend/vite.config.js:21"}, {"service": "server", "port": 3001, "port_in": "server/index.js:198"}, {"service": "collector", "port": 8888, "port_in": "collector/utils/http/index.js:4"}]` |  |  |  |
| starts | anything-llm-server |  |  | server | yarn, dev | project | dichiarato | server/package.json:13 | "dev": | Starts the Express server under nodemon with NODE_ENV=development. |  |  |  |  | `{"commands": [{"name": "yarn prisma:setup", "at": "package.json:33"}], "files": [{"name": "server/.env.development", "at": "package.json:25"}]}` | In development the server does not serve the UI (server/index.js:132), the Vite dev server of the frontend does. | not measured |  |  |  |  | 3001 | server/index.js:198 |  |  |  |  |  |  |
| starts | anything-llm-server | Web app |  | server | yarn, start | project | dichiarato | server/package.json:14 | "start": | Starts the Express server with NODE_ENV=production; it serves the built UI from server/public. |  |  |  |  | `{"env": [{"name": "STORAGE_DIR", "at": "server/utils/files/index.js:10"}], "commands": [{"name": "yarn build", "at": "frontend/package.json:9"}]}` | The UI only appears after the frontend build was copied to server/public (BARE_METAL.md:47). | not measured |  |  |  |  | 3001 | server/index.js:198 | web |  |  |  |  |  |
| prepares | anything-llm-server |  |  | server | node, prisma/seed.js | project | dichiarato | server/package.json:20 | node prisma/seed.js | Seeds the default system settings; yarn prisma:seed runs it through prisma db seed. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | anything-llm-server |  |  | server | node, ./swagger/init.js | project | dichiarato | server/package.json:17 | ./swagger/init.js | Generates the OpenAPI document of the developer API. |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | anything-llm-server |  |  | server | yarn, swagger | project | dichiarato | server/nodemon.json:3 | yarn swagger | Regenerates the OpenAPI document each time nodemon starts or restarts the server. |  |  |  |  |  |  | not measured |  |  | server/nodemon.json:4 |  |  |  |  |  |  |  |  |  |
| debug | anything-llm-server |  |  | server |  | project | dichiarato | .vscode/launch.json:25 | "Server debug" | Starts index.js under the VS Code Node debugger with NODE_ENV=development. |  |  |  |  |  | The configuration comment says nodemon and yarn are avoided because they break breakpoints. | not measured |  |  |  | `{"NODE_ENV": "development"}` | 3001 | server/index.js:198 |  |  |  | `{"tool": "vscode", "type": "node", "request": "launch", "name": "Server debug", "cwd": "${workspaceFolder}/server", "runtimeArgs": ["index.js"]}` |  |  |
| starts | anything-llm-frontend | Web app |  | frontend | yarn, dev | project | dichiarato | frontend/package.json:8 | "dev": | Starts the Vite dev server on all interfaces with NODE_ENV=development. |  |  |  |  | `{"services": [{"name": "anything-llm-server on port 3001", "at": "frontend/.env.example:1"}], "env": [{"name": "VITE_API_BASE", "at": "frontend/src/utils/constants.js:1"}]}` | Without VITE_API_BASE the frontend calls /api on its own origin, which the dev server does not proxy. | not measured |  |  |  |  | 3000 | frontend/vite.config.js:21 | web |  |  |  |  |  |
| starts | anything-llm-frontend | Web app |  | frontend | yarn, start | project | dichiarato | frontend/package.json:7 | "start": | Starts the Vite dev server and opens the browser. |  |  |  |  |  |  | not measured |  |  |  |  | 3000 | frontend/vite.config.js:21 | web |  |  |  |  |  |
| starts | anything-llm-frontend | Web app |  | frontend | yarn, preview | project | dichiarato | frontend/package.json:12 | "preview": | Serves the built frontend with vite preview. |  |  |  |  |  | No file of the project names the port of vite preview. | not measured |  |  |  |  |  |  | web |  |  |  |  |  |
| builds | anything-llm-frontend | Web app |  | frontend | yarn, build | project | dichiarato | frontend/package.json:9 | "build": | Builds the frontend with vite build and renames dist/index.html to _index.html in the postbuild script. |  |  |  |  |  |  | not measured |  |  | docker/Dockerfile:150 |  |  |  |  |  |  |  |  |  |
| prepares | anything-llm-frontend |  |  | frontend | yarn, install, --network-timeout, 100000, &&, yarn, cache, clean | project | dichiarato | docker/Dockerfile:148 | yarn install --network-timeout 100000 | Installs the frontend dependencies in the frontend-build stage of the Docker image. |  |  |  |  |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |  |  |
| debug | anything-llm-frontend | Web app |  | frontend |  | project | dichiarato | .vscode/launch.json:42 | "Frontend debug" | Starts the Vite dev server under the VS Code Node debugger with NODE_ENV=development. |  |  |  |  |  |  | not measured |  |  |  | `{"NODE_ENV": "development"}` | 3000 | frontend/vite.config.js:21 | web |  |  | `{"tool": "vscode", "type": "node", "request": "launch", "name": "Frontend debug", "cwd": "${workspaceFolder}/frontend", "runtimeExecutable": "${workspaceFolder}/frontend/node_modules/.bin/vite", "runtimeArgs": ["--debug", "--host=0.0.0.0"]}` |  |  |
| debug | anything-llm-frontend | Web app |  | . |  | project | dichiarato | .vscode/launch.json:60 | "Launch Edge" | Opens Edge on http://localhost:3000 under the VS Code browser debugger. |  |  |  |  |  |  | not measured |  |  |  |  | 3000 | .vscode/launch.json:63 | web |  |  | `{"tool": "vscode", "type": "msedge", "request": "launch", "name": "Launch Edge", "url": "http://localhost:3000", "webRoot": "${workspaceFolder}"}` |  |  |
| debug | anything-llm-frontend | Web app |  | . |  | project | dichiarato | .vscode/launch.json:68 | Launch Chrome against localhost | Opens Chrome on http://localhost:3000 under the VS Code browser debugger. |  |  |  |  |  |  | not measured |  |  |  |  | 3000 | .vscode/launch.json:70 | web |  |  | `{"tool": "vscode", "type": "chrome", "request": "launch", "name": "Launch Chrome against localhost", "url": "http://localhost:3000", "webRoot": "${workspaceFolder}"}` |  |  |
| starts | anything-llm-document-collector |  |  | collector | yarn, dev | project | dichiarato | collector/package.json:13 | "dev": | Starts the document collector under nodemon with NODE_ENV=development. |  |  |  |  |  | In development the collector skips the X-Integrity check of the server requests (collector/middleware/verifyIntegrity.js:7). | not measured |  |  |  |  | 8888 | collector/utils/http/index.js:4 |  |  |  |  |  |  |
| starts | anything-llm-document-collector |  |  | collector | yarn, start | project | dichiarato | collector/package.json:14 | "start": | Starts the document collector with NODE_ENV=production. |  |  |  |  |  |  | not measured |  |  |  |  | 8888 | collector/utils/http/index.js:4 |  |  |  |  |  |  |
| prepares | anything-llm-document-collector |  |  | collector | yarn, install, --production, --network-timeout, 100000, &&, yarn, cache, clean | project | dichiarato | docker/Dockerfile:165 | yarn install --production | Installs the production dependencies of the collector in the Docker image. |  |  |  |  | `{"env": [{"name": "PUPPETEER_DOWNLOAD_BASE_URL", "at": "docker/Dockerfile:164"}]}` |  | not measured |  | yes |  | `{"PUPPETEER_DOWNLOAD_BASE_URL": "https://storage.googleapis.com/chrome-for-testing-public"}` |  |  |  |  |  |  |  |  |
| debug | anything-llm-document-collector |  |  | collector |  | project | dichiarato | .vscode/launch.json:8 | "Collector debug" | Starts index.js under the VS Code Node debugger with NODE_ENV=development. |  |  |  |  |  |  | not measured |  |  |  | `{"NODE_ENV": "development"}` | 8888 | collector/utils/http/index.js:4 |  |  |  | `{"tool": "vscode", "type": "node", "request": "launch", "name": "Collector debug", "cwd": "${workspaceFolder}/collector", "runtimeArgs": ["index.js"]}` |  |  |
| prepares | anything-llm-server |  |  | server | yarn, install, --production, --network-timeout, 100000, &&, yarn, cache, clean | project | dichiarato | docker/Dockerfile:158 | yarn install --production | Installs the production dependencies of the server in the Docker image. |  |  |  |  |  |  | not measured |  | yes |  |  |  |  |  |  |  |  |  |  |
| starts |  | Web app |  | . | /bin/bash, /usr/local/bin/docker-entrypoint.sh | project | dichiarato | docker/Dockerfile:186 | ENTRYPOINT | Container entrypoint: prisma generate and migrate deploy, then the server and the collector side by side. |  |  |  |  | `{"env": [{"name": "STORAGE_DIR", "at": "docker/docker-entrypoint.sh:4"}]}` | The script is copied to /usr/local/bin by the Dockerfile; the container runs it as the anythingllm user. | not measured |  |  |  |  | 3001 | docker/docker-compose.yml:25 | web | yes |  |  |  |  |
| prepares | anything-llm-server |  | docker/docker-entrypoint.sh | server | npx, prisma, generate, --schema=./prisma/schema.prisma | project | dichiarato | docker/docker-entrypoint.sh:23 | npx prisma generate | Generates the Prisma client inside the container at every start. |  |  |  |  |  | The script runs it in /app/server, which is the server folder of the repository. | not measured |  |  |  | `{"CHECKPOINT_DISABLE": "1"}` |  |  |  |  |  |  |  |  |
| prepares | anything-llm-server |  | docker/docker-entrypoint.sh | server | npx, prisma, migrate, deploy, --schema=./prisma/schema.prisma | project | dichiarato | docker/docker-entrypoint.sh:24 | npx prisma migrate deploy | Applies the pending migrations to the database inside the container at every start. |  |  |  |  |  |  | not measured |  |  |  | `{"CHECKPOINT_DISABLE": "1"}` |  |  |  |  |  |  |  |  |
| starts | anything-llm-server | Web app | docker/docker-entrypoint.sh | server | node, /app/server/index.js | project | dichiarato | docker/docker-entrypoint.sh:25 | node /app/server/index.js | Starts the server inside the container. |  |  |  |  |  |  | not measured |  |  |  |  | 3001 | docker/docker-compose.yml:25 | web |  |  |  |  |  |
| starts | anything-llm-document-collector |  | docker/docker-entrypoint.sh | . | node, /app/collector/index.js | project | dichiarato | docker/docker-entrypoint.sh:27 | node /app/collector/index.js | Starts the collector inside the container, in the background next to the server. |  |  |  |  |  |  | not measured |  |  |  |  | 8888 | collector/utils/http/index.js:4 |  |  |  |  |  |  |
| starts |  | Web app |  | docker | docker, compose, up | convention | dichiarato | docker/docker-compose.yml:7 | services: | Builds the image from docker/Dockerfile and runs the anything-llm service, which publishes port 3001. |  |  |  |  | `{"files": [{"name": "docker/.env", "at": "docker/docker-compose.yml:26"}], "env": [{"name": "STORAGE_DIR", "at": "docker/docker-entrypoint.sh:4"}]}` | docker/.env is created by yarn setup:envs from docker/.env.example; the compose file mounts it to /app/server/.env. | not measured |  |  |  |  | 3001 | docker/docker-compose.yml:25 | web | yes |  |  |  |  |
| builds |  |  |  | docker | docker, compose, build | convention | dichiarato | docker/docker-compose.yml:10 | build: | Builds the image of the anything-llm service from the repository root with docker/Dockerfile. |  |  |  |  |  | The build arguments ARG_UID and ARG_GID come from the UID and GID variables (docker/docker-compose.yml:14). | not measured |  |  |  |  |  |  |  | yes |  |  |  |  |
| starts |  | Web app |  | . | docker, run, -d, --rm, -p, 3001:3001, --cap-add, SYS_ADMIN, -v, ${STORAGE_LOCATION}:/app/server/storage, -v, ${STORAGE_LOCATION}/.env:/app/server/.env, -e, STORAGE_DIR=/app/server/storage, mintplexlabs/anythingllm | project | dichiarato | docker/HOW_TO_USE_DOCKER.md:58 | docker run -d --rm -p 3001:3001 | Runs the published image with a mounted storage folder. |  |  |  |  | `{"env": [{"name": "STORAGE_DIR", "at": "docker/HOW_TO_USE_DOCKER.md:62"}]}` | The documentation prepares STORAGE_LOCATION and an empty .env file first (lines 55-57). | not measured |  | yes |  |  | 3001 | docker/HOW_TO_USE_DOCKER.md:58 | web | yes |  |  | yes |  |
| prepares | anything-llm-server |  |  | . | cp, -R, frontend/dist, server/public | project | dichiarato | BARE_METAL.md:47 | cp -R frontend/dist server/public | Copies the built frontend into the folder the server serves. |  |  |  |  |  |  | not measured | anything-llm-frontend |  |  |  |  |  |  |  |  |  | yes |  |
| prepares | anything-llm |  |  | . | cd, server, &&, yarn, &&, cd, ../collector, &&, PUPPETEER_DOWNLOAD_BASE_URL=https://storage.googleapis.com/chrome-for-testing-public, yarn, &&, cd, ../frontend, &&, yarn, &&, cd, .., &&, yarn, setup:envs, &&, yarn, prisma:setup | project | dichiarato | .devcontainer/devcontainer.json:82 | updateContentCommand | Dev container: installs the dependencies of server, collector and frontend, then creates the env files and the database. |  |  |  |  | `{"env": [{"name": "PUPPETEER_DOWNLOAD_BASE_URL", "at": ".devcontainer/devcontainer.json:82"}]}` | The command ends with an echo that prints the next steps, left out of argv. | not measured | anything-llm-server, anything-llm-frontend, anything-llm-document-collector | yes |  |  |  |  |  |  |  |  |  |  |
| starts | anythingllm | Web app |  | cloud-deployments/helm/charts | helm, install, my-anythingllm, ./anythingllm, -f, values-secret.yaml | project | dichiarato | cloud-deployments/helm/charts/anythingllm/README.md:82 | helm install my-anythingllm | Installs the chart on a Kubernetes cluster with a user-written values file. |  |  |  |  | `{"tools": [{"name": "helm", "at": "cloud-deployments/helm/charts/anythingllm/README.md:82"}], "files": [{"name": "values-secret.yaml", "at": "cloud-deployments/helm/charts/anythingllm/README.md:82"}]}` | The chart pins the image tag 1.20.0 (values.yaml:11) and the container port comes from service.port. | not measured |  |  |  |  | 3001 | cloud-deployments/helm/charts/anythingllm/values.yaml:143 | web |  |  |  | yes |  |
| tests | anythingllm |  |  | cloud-deployments/helm/charts | helm, test, anythingllm | convention | dichiarato | cloud-deployments/helm/charts/anythingllm/templates/tests/test-connection.yaml:8 | helm.sh/hook | Runs the chart test pod, a curl container that requests the service on its port. | helm test | integration |  | `[{"root": "cloud-deployments/helm/charts", "argv": ["helm", "install", "my-anythingllm", "./anythingllm", "-f", "values-secret.yaml"], "declared_in": "cloud-deployments/helm/charts/anythingllm/README.md:82"}]` |  | helm test takes the release name; the chart name is written here as in the finished helm cases, the README names the release my-anythingllm. | not measured |  |  |  |  |  |  |  |  |  |  |  | cloud-deployments/helm/charts/anythingllm/templates/tests/test-connection.yaml:15 |
| prepares | cloud-deployments/digitalocean/terraform |  |  | cloud-deployments/digitalocean/terraform | terraform, init | project | dichiarato | cloud-deployments/digitalocean/terraform/DEPLOY.md:21 | terraform init | Initializes the DigitalOcean provider of the Terraform module. |  |  |  |  | `{"tools": [{"name": "terraform", "at": "cloud-deployments/digitalocean/terraform/DEPLOY.md:11"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  | yes |  |
| starts | cloud-deployments/digitalocean/terraform | Web app |  | cloud-deployments/digitalocean/terraform | terraform, apply | project | dichiarato | cloud-deployments/digitalocean/terraform/DEPLOY.md:23 | terraform apply | Creates a DigitalOcean droplet that installs Docker and runs the AnythingLLM image on port 3001. |  |  |  | `[{"root": "cloud-deployments/digitalocean/terraform", "argv": ["terraform", "init"], "declared_in": "cloud-deployments/digitalocean/terraform/DEPLOY.md:21"}]` | `{"tools": [{"name": "terraform", "at": "cloud-deployments/digitalocean/terraform/DEPLOY.md:11"}], "files": [{"name": "main.tf provider token", "at": "cloud-deployments/digitalocean/terraform/main.tf:14"}]}` | Needs a DigitalOcean account; the person writes the API token into main.tf by hand (DEPLOY.md:18). | not measured |  |  |  |  | 3001 | cloud-deployments/digitalocean/terraform/user_data.tp1:17 | web |  |  |  | yes |  |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AGENT_ANYSEARCH_API_KEY | Credential of the AnySearch web search agent skill. | yes | anything-llm-server | starts | server/models/systemSettings.js:630 | no | AnySearch web search agent skill | server/utils/agents/aibitat/plugins/web-browsing.js:1735 | `[{"where": "template", "at": "server/.env.example:505", "how": "empty"}, {"where": "template", "at": "docker/.env.example:507", "how": "empty"}]` |
| AGENT_AUTO_APPROVED_SKILLS | Agent skills that run without a confirmation prompt. | no | anything-llm-server | starts | server/utils/helpers/agents.js:13 | no | agent skill auto-approval |  | `[{"where": "template", "at": "server/.env.example:596", "how": "literal"}, {"where": "template", "at": "docker/.env.example:593", "how": "literal"}]` |
| AGENT_BAIDU_SEARCH_API_KEY | Credential of the Baidu web search agent skill. | yes | anything-llm-server | starts | server/models/systemSettings.js:618 | no | Baidu web search agent skill |  | `[{"where": "template", "at": "server/.env.example:476", "how": "empty"}, {"where": "template", "at": "docker/.env.example:478", "how": "empty"}]` |
| AGENT_BING_SEARCH_API_KEY | Credential of the Bing web search agent skill. | yes | anything-llm-server | starts | server/models/systemSettings.js:617 | no | Bing web search agent skill |  | `[{"where": "template", "at": "server/.env.example:473", "how": "empty"}, {"where": "template", "at": "docker/.env.example:475", "how": "empty"}]` |
| AGENT_BRAVE_API_KEY | Credential of the Brave web search agent skill. | yes | anything-llm-server | starts | server/models/systemSettings.js:624 | no | Brave web search agent skill |  |  |
| AGENT_CRW_API_KEY | Credential of the CRW web search agent skill. | yes | anything-llm-server | starts | server/models/systemSettings.js:625 | no | CRW web search agent skill |  | `[{"where": "template", "at": "server/.env.example:494", "how": "empty"}, {"where": "template", "at": "docker/.env.example:496", "how": "empty"}]` |
| AGENT_CRW_API_URL | Base URL of the CRW web search agent skill. | no | anything-llm-server | starts | server/models/systemSettings.js:626 | no | CRW web search agent skill |  | `[{"where": "template", "at": "server/.env.example:495", "how": "empty"}, {"where": "template", "at": "docker/.env.example:497", "how": "empty"}]` |
| AGENT_DEEPSEEK_API_KEY | Credential of the DeepSeek web search agent skill. | yes | anything-llm-server | starts | server/models/systemSettings.js:632 | no | DeepSeek web search agent skill | server/utils/agents/aibitat/plugins/web-browsing.js:1907 | `[{"where": "template", "at": "server/.env.example:511", "how": "empty"}, {"where": "template", "at": "docker/.env.example:513", "how": "empty"}]` |
| AGENT_EXA_API_KEY | Credential of the Exa web search agent skill. | yes | anything-llm-server | starts | server/models/systemSettings.js:622 | no | Exa web search agent skill |  | `[{"where": "template", "at": "server/.env.example:488", "how": "empty"}, {"where": "template", "at": "docker/.env.example:490", "how": "empty"}]` |
| AGENT_FIRECRAWL_API_KEY | Credential of the Firecrawl web search agent skill. | yes | anything-llm-server | starts | server/models/systemSettings.js:631 | no | Firecrawl web search agent skill | server/utils/agents/aibitat/plugins/web-browsing.js:1819 | `[{"where": "template", "at": "server/.env.example:508", "how": "empty"}, {"where": "template", "at": "docker/.env.example:510", "how": "empty"}]` |
| AGENT_KEENABLE_API_KEY | Credential of the Keenable web search agent skill. | yes | anything-llm-server | starts | server/models/systemSettings.js:628 | no | Keenable web search agent skill | server/utils/agents/aibitat/plugins/web-browsing.js:1509 | `[{"where": "template", "at": "server/.env.example:501", "how": "empty"}, {"where": "template", "at": "docker/.env.example:503", "how": "empty"}]` |
| AGENT_KEENABLE_API_URL | Base URL of the Keenable web search agent skill. | no | anything-llm-server | starts | server/models/systemSettings.js:629 | no | Keenable web search agent skill |  | `[{"where": "template", "at": "server/.env.example:502", "how": "empty"}, {"where": "template", "at": "docker/.env.example:504", "how": "empty"}]` |
| AGENT_MAX_TOOL_CALLS | Maximum number of tool calls an agent may make in one run. | no | anything-llm-server | starts | server/utils/agents/aibitat/index.js:89 | no | agent tool-call limit |  | `[{"where": "template", "at": "server/.env.example:572", "how": "literal"}, {"where": "template", "at": "docker/.env.example:569", "how": "literal"}]` |
| AGENT_PERPLEXITY_API_KEY | Credential of the Perplexity web search agent skill. | yes | anything-llm-server | starts | server/models/systemSettings.js:623 | no | Perplexity web search agent skill |  | `[{"where": "template", "at": "server/.env.example:491", "how": "empty"}, {"where": "template", "at": "docker/.env.example:493", "how": "empty"}]` |
| AGENT_SEARCHAPI_API_KEY | Credential of the SearchApi web search agent skill. | yes | anything-llm-server | starts | server/models/systemSettings.js:614 | no | SearchApi web search agent skill |  | `[{"where": "template", "at": "server/.env.example:466", "how": "empty"}, {"where": "template", "at": "docker/.env.example:464", "how": "empty"}]` |
| AGENT_SEARCHAPI_ENGINE | Search engine the SearchApi agent skill queries; google by default. | no | anything-llm-server | starts | server/models/systemSettings.js:615 | no | SearchApi web search agent skill | server/models/systemSettings.js:615 | `[{"where": "template", "at": "server/.env.example:467", "how": "literal"}, {"where": "template", "at": "docker/.env.example:465", "how": "literal"}]` |
| AGENT_SEARXNG_API_URL | Base URL of the SearXNG web search agent skill. | no | anything-llm-server | starts | server/models/systemSettings.js:620 | no | SearXNG web search agent skill |  | `[{"where": "template", "at": "server/.env.example:482", "how": "empty"}, {"where": "template", "at": "docker/.env.example:484", "how": "empty"}]` |
| AGENT_SERPAPI_API_KEY | Credential of the SerpApi web search agent skill. | yes | anything-llm-server | starts | server/models/systemSettings.js:612 | no | SerpApi web search agent skill |  | `[{"where": "template", "at": "server/.env.example:462", "how": "empty"}, {"where": "template", "at": "docker/.env.example:468", "how": "empty"}]` |
| AGENT_SERPAPI_ENGINE | Search engine the SerpApi agent skill queries; google by default. | no | anything-llm-server | starts | server/models/systemSettings.js:613 | no | SerpApi web search agent skill | server/models/systemSettings.js:613 | `[{"where": "template", "at": "server/.env.example:463", "how": "literal"}, {"where": "template", "at": "docker/.env.example:469", "how": "literal"}]` |
| AGENT_SERPER_DEV_KEY | Credential of the Serper web search agent skill. | yes | anything-llm-server | starts | server/models/systemSettings.js:616 | no | Serper web search agent skill |  | `[{"where": "template", "at": "server/.env.example:470", "how": "empty"}, {"where": "template", "at": "docker/.env.example:472", "how": "empty"}]` |
| AGENT_SERPLY_API_KEY | Credential of the Serply web search agent skill. | yes | anything-llm-server | starts | server/models/systemSettings.js:619 | no | Serply web search agent skill |  | `[{"where": "template", "at": "server/.env.example:479", "how": "empty"}, {"where": "template", "at": "docker/.env.example:481", "how": "empty"}]` |
| AGENT_SKILL_RERANKER_ENABLED | Turns the reranking of agent tools off when set to false; it is on otherwise. | no | anything-llm-server | starts | server/utils/agents/aibitat/utils/toolReranker.js:34 | no | agent tool reranker |  | `[{"where": "template", "at": "server/.env.example:579", "how": "literal"}, {"where": "template", "at": "docker/.env.example:576", "how": "literal"}]` |
| AGENT_SKILL_RERANKER_TOP_N | Number of tools the reranker keeps; a built-in default applies when unset or not a positive integer. | no | anything-llm-server | starts | server/utils/agents/aibitat/utils/toolReranker.js:43 | no | agent tool reranker |  | `[{"where": "template", "at": "server/.env.example:580", "how": "literal"}, {"where": "template", "at": "docker/.env.example:577", "how": "literal"}]` |
| AGENT_TAVILY_API_KEY | Credential of the Tavily web search agent skill. | yes | anything-llm-server | starts | server/models/systemSettings.js:621 | no | Tavily web search agent skill |  | `[{"where": "template", "at": "server/.env.example:485", "how": "empty"}, {"where": "template", "at": "docker/.env.example:487", "how": "empty"}]` |
| AGENT_YOU_API_KEY | Credential of the You.com web search agent skill. | yes | anything-llm-server | starts | server/models/systemSettings.js:627 | no | You.com web search agent skill |  | `[{"where": "template", "at": "server/.env.example:498", "how": "empty"}, {"where": "template", "at": "docker/.env.example:500", "how": "empty"}]` |
| ANTHROPIC_API_KEY | Credential of the Anthropic LLM provider. | yes | anything-llm-server | starts | server/models/systemSettings.js:917 | no | Anthropic LLM provider |  | `[{"where": "template", "at": "server/.env.example:26", "how": "literal"}, {"where": "template", "at": "docker/.env.example:29", "how": "literal"}]` |
| ANTHROPIC_CACHE_CONTROL | Prompt-caching mode of the Anthropic provider; none by default. | no | anything-llm-server | starts | server/models/systemSettings.js:920 | no | Anthropic LLM provider | server/models/systemSettings.js:920 | `[{"where": "template", "at": "server/.env.example:28", "how": "literal"}, {"where": "template", "at": "docker/.env.example:31", "how": "literal"}]` |
| ANTHROPIC_MODEL_PREF | Model the Anthropic LLM provider uses. | no | anything-llm-server | starts | server/endpoints/utils.js:152 | no | Anthropic LLM provider | server/models/systemSettings.js:919 | `[{"where": "template", "at": "server/.env.example:27", "how": "literal"}, {"where": "template", "at": "docker/.env.example:30", "how": "literal"}]` |
| ANYTHINGLLM_CHROMIUM_ARGS | Extra launch arguments of the Chromium browser the collector uses; the server passes them to the collector. | no | anything-llm-server | starts | server/utils/collectorApi/index.js:81 | no | collector browser arguments |  | `[{"where": "template", "at": "server/.env.example:545", "how": "literal"}, {"where": "template", "at": "docker/.env.example:547", "how": "literal"}]` |
| ANYTHINGLLM_FETCH_TIMEOUT | Request timeout applied to the LLM SDK clients when the server boots. | no | anything-llm-server | starts | server/utils/boot/patchSdkTimeouts.js:17 | no | SDK request timeout |  |  |
| ANYTHINGLLM_MAX_RETRIES | Maximum retries applied to the LLM SDK clients when the server boots. | no | anything-llm-server | starts | server/utils/boot/patchSdkTimeouts.js:18 | no | SDK retry limit |  |  |
| ANYTHING_LLM_RUNTIME | Set to docker by the image so the server knows it runs in a container. | no | anything-llm-server | starts | server/endpoints/utils.js:102 | no |  |  | `[{"where": "dockerfile", "at": "docker/Dockerfile:177", "how": "literal"}]` |
| APIPIE_LLM_API_KEY | Credential of the APIpie LLM provider. | yes | anything-llm-server | starts | server/models/systemSettings.js:1030 | no | APIpie LLM provider |  | `[{"where": "template", "at": "server/.env.example:138", "how": "literal"}, {"where": "template", "at": "docker/.env.example:136", "how": "literal"}]` |
| APIPIE_LLM_MODEL_PREF | Model the APIpie LLM provider uses. | no | anything-llm-server | starts | server/endpoints/utils.js:204 | no | APIpie LLM provider |  | `[{"where": "template", "at": "server/.env.example:139", "how": "literal"}, {"where": "template", "at": "docker/.env.example:137", "how": "literal"}]` |
| ASTRA_DB_APPLICATION_TOKEN | Credential of the Astra DB vector database. | yes | anything-llm-server | starts | server/utils/vectorDbProviders/astra/index.js:32 | no | Astra DB vector database |  | `[{"where": "template", "at": "server/.env.example:325", "how": "empty"}, {"where": "template", "at": "docker/.env.example:358", "how": "empty"}]` |
| ASTRA_DB_ENDPOINT | Endpoint of the Astra DB vector database. | no | anything-llm-server | starts | server/utils/vectorDbProviders/astra/index.js:33 | no | Astra DB vector database |  | `[{"where": "template", "at": "server/.env.example:326", "how": "empty"}, {"where": "template", "at": "docker/.env.example:359", "how": "empty"}]` |
| AUTH_TOKEN | Password of single-user mode; when set, the UI asks for it at login. | yes | anything-llm-server | starts | server/endpoints/system.js:325 | no | single-user password login |  | `[{"where": "template", "at": "server/.env.example:426", "how": "literal"}, {"where": "template", "at": "docker/.env.example:427", "how": "literal"}]` |
| AWS_REGION | AWS region the Kubernetes manifest passes to the AnythingLLM container from a template reference; no code of the project names it. | no |  | starts | cloud-deployments/k8/manifest.yaml:149 | no |  |  | `[{"where": "deployment", "at": "cloud-deployments/k8/manifest.yaml:150", "how": "reference"}]` |
| AWS_ACCESS_KEY_ID | AWS access key id the Kubernetes manifest passes to the AnythingLLM container from a template reference; no code of the project names it. | yes |  | starts | cloud-deployments/k8/manifest.yaml:151 | no |  |  | `[{"where": "deployment", "at": "cloud-deployments/k8/manifest.yaml:152", "how": "reference"}]` |
| AWS_SECRET_ACCESS_KEY | AWS secret access key the Kubernetes manifest passes to the AnythingLLM container from a template reference; no code of the project names it. | yes |  | starts | cloud-deployments/k8/manifest.yaml:153 | no |  |  | `[{"where": "deployment", "at": "cloud-deployments/k8/manifest.yaml:154", "how": "reference"}]` |
| AWS_BEDROCK_LLM_API_KEY | Credential of the AWS Bedrock LLM provider. | yes | anything-llm-server | starts | server/models/systemSettings.js:1014 | no | AWS Bedrock LLM provider |  | `[{"where": "template", "at": "server/.env.example:119", "how": "literal"}, {"where": "template", "at": "docker/.env.example:113", "how": "literal"}]` |
| AWS_BEDROCK_LLM_CONTROL_ENDPOINT | Endpoint of the AWS Bedrock LLM provider. | no | anything-llm-server | starts | server/utils/AiProviders/bedrock/endpoints.js:100 | no | AWS Bedrock LLM provider |  | `[{"where": "template", "at": "server/.env.example:128", "how": "literal"}, {"where": "template", "at": "docker/.env.example:122", "how": "literal"}]` |
| AWS_BEDROCK_LLM_MANTLE_ENDPOINT | Endpoint of the AWS Bedrock LLM provider. | no | anything-llm-server | starts | server/utils/AiProviders/bedrock/endpoints.js:76 | no | AWS Bedrock LLM provider |  | `[{"where": "template", "at": "server/.env.example:126", "how": "literal"}, {"where": "template", "at": "docker/.env.example:120", "how": "literal"}]` |
| AWS_BEDROCK_LLM_MAX_TOKENS | Maximum number of tokens the AWS Bedrock LLM provider may generate in one answer. | no | anything-llm-server | starts | server/models/systemSettings.js:1019 | no | AWS Bedrock LLM provider | server/models/systemSettings.js:1019 | `[{"where": "template", "at": "server/.env.example:122", "how": "literal"}, {"where": "template", "at": "docker/.env.example:116", "how": "literal"}]` |
| AWS_BEDROCK_LLM_MODEL_PREFERENCE | Model the AWS Bedrock LLM provider uses. | no | anything-llm-server | starts | server/endpoints/utils.js:192 | no | AWS Bedrock LLM provider |  | `[{"where": "template", "at": "server/.env.example:120", "how": "literal"}, {"where": "template", "at": "docker/.env.example:114", "how": "literal"}]` |
| AWS_BEDROCK_LLM_MODEL_TOKEN_LIMIT | Context window, in tokens, of the model of the AWS Bedrock LLM provider. | no | anything-llm-server | starts | server/models/systemSettings.js:1018 | no | AWS Bedrock LLM provider | server/models/systemSettings.js:1018 | `[{"where": "template", "at": "server/.env.example:121", "how": "literal"}, {"where": "template", "at": "docker/.env.example:115", "how": "literal"}]` |
| AWS_BEDROCK_LLM_REGION | Region of the AWS Bedrock LLM provider. | no | anything-llm-server | starts | server/models/systemSettings.js:1015 | no | AWS Bedrock LLM provider | server/utils/helpers/customModels.js:1449 | `[{"where": "template", "at": "server/.env.example:118", "how": "literal"}, {"where": "template", "at": "docker/.env.example:112", "how": "literal"}]` |
| AWS_BEDROCK_LLM_RUNTIME_ENDPOINT | Endpoint of the AWS Bedrock LLM provider. | no | anything-llm-server | starts | server/utils/AiProviders/bedrock/endpoints.js:88 | no | AWS Bedrock LLM provider |  | `[{"where": "template", "at": "server/.env.example:127", "how": "literal"}, {"where": "template", "at": "docker/.env.example:121", "how": "literal"}]` |
| AWS_BEDROCK_STREAMING_DISABLED | Turns streaming of AWS Bedrock responses off when set. | no | anything-llm-server | starts | server/utils/AiProviders/bedrock/index.js:157 | no | AWS Bedrock LLM provider |  | `[{"where": "template", "at": "server/.env.example:123", "how": "literal"}, {"where": "template", "at": "docker/.env.example:117", "how": "literal"}]` |
| AZURE_OPENAI_AGENT_API | API variant the Azure OpenAI provider uses for agents; chat by default. | no | anything-llm-server | starts | server/models/systemSettings.js:914 | no | Azure OpenAI LLM provider | server/models/systemSettings.js:914 | `[{"where": "template", "at": "server/.env.example:22", "how": "literal"}, {"where": "template", "at": "docker/.env.example:25", "how": "literal"}]` |
| AZURE_OPENAI_ENDPOINT | Endpoint of the Azure OpenAI LLM provider. | no | anything-llm-server | starts | server/models/systemSettings.js:907 | no | Azure OpenAI LLM provider |  | `[{"where": "template", "at": "server/.env.example:19", "how": "empty"}, {"where": "template", "at": "docker/.env.example:22", "how": "empty"}]` |
| AZURE_OPENAI_KEY | Credential of the Azure OpenAI LLM provider. | yes | anything-llm-server | starts | server/models/systemSettings.js:908 | no | Azure OpenAI LLM provider |  | `[{"where": "template", "at": "server/.env.example:20", "how": "empty"}, {"where": "template", "at": "docker/.env.example:23", "how": "empty"}]` |
| AZURE_OPENAI_MODEL_PREF | Model the Azure OpenAI LLM provider uses. | no | anything-llm-server | starts | server/endpoints/utils.js:168 | no | Azure OpenAI LLM provider |  | `[{"where": "template", "at": "server/.env.example:21", "how": "literal"}, {"where": "template", "at": "docker/.env.example:24", "how": "literal"}]` |
| AZURE_OPENAI_MODEL_TYPE | Model type of the Azure OpenAI deployment; default by default. | no | anything-llm-server | starts | server/models/systemSettings.js:913 | no | Azure OpenAI LLM provider | server/models/systemSettings.js:913 |  |
| AZURE_OPENAI_TOKEN_LIMIT | Context window, in tokens, of the model of the Azure OpenAI LLM provider. | no | anything-llm-server | starts | server/models/systemSettings.js:912 | no | Azure OpenAI LLM provider | server/models/systemSettings.js:912 |  |
| CEREBRAS_API_KEY | Credential of the Cerebras LLM provider. | yes | anything-llm-server | starts | server/models/systemSettings.js:1090 | no | Cerebras LLM provider |  | `[{"where": "template", "at": "server/.env.example:195", "how": "literal"}, {"where": "template", "at": "docker/.env.example:191", "how": "literal"}]` |
| CEREBRAS_MODEL_PREF | Model the Cerebras LLM provider uses. | no | anything-llm-server | starts | server/endpoints/utils.js:252 | no | Cerebras LLM provider | server/utils/AiProviders/cerebras/index.js:27 | `[{"where": "template", "at": "server/.env.example:196", "how": "literal"}, {"where": "template", "at": "docker/.env.example:192", "how": "literal"}]` |
| CEREBRAS_MODEL_TOKEN_LIMIT | Context window, in tokens, of the model of the Cerebras LLM provider. | no | anything-llm-server | starts | server/utils/AiProviders/cerebras/index.js:100 | no | Cerebras LLM provider |  |  |
| CHECKPOINT_DISABLE | Prisma CLI setting that turns off its telemetry; the container entrypoint exports it. | no |  | starts | docker/docker-entrypoint.sh:22 | no |  |  | `[{"where": "script", "at": "docker/docker-entrypoint.sh:22", "how": "literal"}]` |
| CHROMACLOUD_API_KEY | Credential of the Chroma Cloud vector database. | yes | anything-llm-server | starts | server/models/systemSettings.js:866 | no | Chroma Cloud vector database |  | `[{"where": "template", "at": "server/.env.example:314", "how": "literal"}, {"where": "template", "at": "docker/.env.example:323", "how": "literal"}]` |
| CHROMACLOUD_DATABASE | Database name on Chroma Cloud. | no | anything-llm-server | starts | server/models/systemSettings.js:868 | no | Chroma Cloud vector database |  | `[{"where": "template", "at": "server/.env.example:316", "how": "empty"}, {"where": "template", "at": "docker/.env.example:325", "how": "empty"}]` |
| CHROMACLOUD_TENANT | Tenant name on Chroma Cloud. | no | anything-llm-server | starts | server/models/systemSettings.js:867 | no | Chroma Cloud vector database |  | `[{"where": "template", "at": "server/.env.example:315", "how": "empty"}, {"where": "template", "at": "docker/.env.example:324", "how": "empty"}]` |
| CHROMA_API_HEADER | Name of the HTTP header that carries the Chroma API key; X-Api-Key by default. | no | anything-llm-server | starts | server/models/systemSettings.js:862 | no | Chroma vector database | server/utils/vectorDbProviders/chroma/index.js:77 | `[{"where": "template", "at": "server/.env.example:309", "how": "literal"}, {"where": "template", "at": "docker/.env.example:318", "how": "literal"}]` |
| CHROMA_API_KEY | Credential of the Chroma vector database. | yes | anything-llm-server | starts | server/models/systemSettings.js:863 | no | Chroma vector database |  | `[{"where": "template", "at": "server/.env.example:310", "how": "literal"}, {"where": "template", "at": "docker/.env.example:319", "how": "literal"}]` |
| CHROMA_ENDPOINT | Endpoint of the Chroma vector database. | no | anything-llm-server | starts | server/models/systemSettings.js:861 | no | Chroma vector database |  | `[{"where": "template", "at": "server/.env.example:308", "how": "literal"}, {"where": "template", "at": "docker/.env.example:317", "how": "literal"}]` |
| COHERE_API_KEY | Credential of the Cohere LLM provider. | yes | anything-llm-server | starts | server/models/systemSettings.js:1022 | no | Cohere LLM provider |  | `[{"where": "template", "at": "server/.env.example:109", "how": "empty"}, {"where": "template", "at": "docker/.env.example:108", "how": "empty"}]` |
| COHERE_MODEL_PREF | Model the Cohere LLM provider uses. | no | anything-llm-server | starts | server/endpoints/utils.js:231 | no | Cohere LLM provider | server/utils/agents/aibitat/providers/cohere.js:23 | `[{"where": "template", "at": "server/.env.example:110", "how": "literal"}, {"where": "template", "at": "docker/.env.example:109", "how": "literal"}]` |
| COLLECTOR_ALLOW_ANY_IP | Passed to the collector as allowAnyIp; false by default. | no | anything-llm-server | starts | server/utils/collectorApi/index.js:80 | no | collector address check | server/utils/collectorApi/index.js:80 | `[{"where": "template", "at": "server/.env.example:532", "how": "literal"}, {"where": "template", "at": "docker/.env.example:534", "how": "literal"}]` |
| COLLECTOR_PORT | Port of the document collector; 8888 by default. | no | anything-llm-server, anything-llm-document-collector | starts | server/utils/collectorApi/index.js:41, collector/utils/http/index.js:39 | no |  | collector/utils/http/index.js:4 | `[{"where": "template", "at": "server/.env.example:535", "how": "literal"}, {"where": "template", "at": "docker/.env.example:537", "how": "literal"}, {"where": "template", "at": "collector/.env.example:4", "how": "literal"}]` |
| COMETAPI_LLM_API_KEY | Credential of the CometAPI LLM provider. | yes | anything-llm-server | starts | server/models/systemSettings.js:1047 | no | CometAPI LLM provider |  | `[{"where": "template", "at": "server/.env.example:113", "how": "literal"}, {"where": "template", "at": "docker/.env.example:103", "how": "literal"}]` |
| COMETAPI_LLM_MODEL_PREF | Model the CometAPI LLM provider uses. | no | anything-llm-server | starts | server/models/systemSettings.js:1048 | no | CometAPI LLM provider | server/utils/AiProviders/cometapi/index.js:42 | `[{"where": "template", "at": "server/.env.example:114", "how": "literal"}, {"where": "template", "at": "docker/.env.example:104", "how": "literal"}]` |
| COMETAPI_LLM_TIMEOUT_MS | Request timeout, in milliseconds, of the CometAPI LLM provider. | no | anything-llm-server | starts | server/models/systemSettings.js:1049 | no | CometAPI LLM provider |  | `[{"where": "template", "at": "server/.env.example:115", "how": "literal"}, {"where": "template", "at": "docker/.env.example:105", "how": "literal"}]` |
| COMMUNITY_HUB_BUNDLE_DOWNLOADS_ENABLED | Allows downloads of Community Hub bundles when set to allow_all. | no | anything-llm-server | starts | server/utils/middleware/communityHubDownloadsEnabled.js:36 | no | Community Hub bundle downloads |  |  |
| DEEPSEEK_API_KEY | Credential of the DeepSeek LLM provider. | yes | anything-llm-server | starts | server/models/systemSettings.js:1026 | no | DeepSeek LLM provider |  | `[{"where": "template", "at": "server/.env.example:63", "how": "literal"}, {"where": "template", "at": "docker/.env.example:152", "how": "literal"}]` |
| DEEPSEEK_MAX_TOKENS | Maximum number of tokens the DeepSeek LLM provider may generate in one answer. | no | anything-llm-server | starts | server/utils/agents/aibitat/providers/deepseek.js:30 | no | DeepSeek LLM provider |  |  |
| DEEPSEEK_MODEL_PREF | Model the DeepSeek LLM provider uses. | no | anything-llm-server | starts | server/endpoints/utils.js:198 | no | DeepSeek LLM provider | server/utils/AiProviders/deepseek/index.js:30 | `[{"where": "template", "at": "server/.env.example:64", "how": "literal"}, {"where": "template", "at": "docker/.env.example:153", "how": "literal"}]` |
| DEPLOYMENT_VERSION | Version string of the deployment that the server reports; the Dockerfile sets it. | no | anything-llm-server | starts | server/endpoints/utils.js:277 | no |  |  | `[{"where": "dockerfile", "at": "docker/Dockerfile:178", "how": "literal"}]` |
| DISABLE_METRICS_ENDPOINT | Turns the metrics endpoint off when set to true. | no | anything-llm-server | starts | server/endpoints/utils.js:17 | no | metrics endpoint |  | `[{"where": "template", "at": "server/.env.example:558", "how": "literal"}, {"where": "template", "at": "docker/.env.example:555", "how": "literal"}]` |
| DISABLE_SWAGGER_DOCS | Turns the Swagger API documentation off when set to true. | no | anything-llm-server | starts | server/swagger/utils.js:12 | no | Swagger documentation |  | `[{"where": "template", "at": "server/.env.example:554", "how": "literal"}, {"where": "template", "at": "docker/.env.example:551", "how": "literal"}]` |
| DISABLE_TELEMETRY | Turns anonymous usage telemetry off. | no | anything-llm-server | starts | server/models/systemSettings.js:483 | no | anonymous telemetry | server/models/systemSettings.js:483 | `[{"where": "template", "at": "docker/.env.example:428", "how": "literal"}, {"where": "deployment", "at": "cloud-deployments/helm/charts/anythingllm/values.yaml:118", "how": "literal"}]` |
| DISABLE_VIEW_CHAT_HISTORY | When present at all, chat history cannot be viewed in the UI. | no | anything-llm-server | starts | server/utils/middleware/chatHistoryViewable.js:9 | no | chat history viewing |  | `[{"where": "template", "at": "server/.env.example:519", "how": "literal"}, {"where": "template", "at": "docker/.env.example:521", "how": "literal"}]` |
| DOCUMENT_SYNC_STALE_AFTER_MS | Age in milliseconds after which an entry of the document sync queue counts as stale. | no | anything-llm-server | starts | server/models/documentSyncQueue.js:35 | no | document sync queue |  | `[{"where": "template", "at": "server/.env.example:601", "how": "literal"}, {"where": "template", "at": "docker/.env.example:598", "how": "literal"}]` |
| EMBEDDED_LEMONADE_LLAMACPP_BACKEND | llama.cpp backend that the embedded Lemonade engine uses. | no | anything-llm-server | starts | server/utils/AiProviders/embeddedLemonade/engine.js:263 | no | embedded Lemonade LLM engine |  | `[{"where": "template", "at": "docker/.env.example:205", "how": "literal"}]` |
| EMBEDDED_LEMONADE_MODEL_PREF | Model the embedded Lemonade LLM engine uses. | no | anything-llm-server | starts | server/endpoints/utils.js:246 | no | embedded Lemonade LLM engine |  | `[{"where": "template", "at": "docker/.env.example:203", "how": "literal"}]` |
| EMBEDDED_LEMONADE_MODEL_TOKEN_LIMIT | Context window, in tokens, of the model of the embedded Lemonade LLM engine. | no | anything-llm-server | starts | server/utils/AiProviders/embeddedLemonade/config.js:174 | no | embedded Lemonade LLM engine |  | `[{"where": "template", "at": "docker/.env.example:204", "how": "empty"}]` |
| EMBEDDED_LEMONADE_PORT | Port of the embedded Lemonade engine; 13355 by default. | no | anything-llm-server | starts | server/utils/AiProviders/embeddedLemonade/config.js:89 | no | embedded Lemonade LLM engine | server/utils/AiProviders/embeddedLemonade/config.js:89 |  |
| EMBEDDED_LEMONADE_REGISTRY | Model registry the embedded Lemonade engine uses. | no | anything-llm-server | starts | server/utils/AiProviders/embeddedLemonade/index.js:489 | no | embedded Lemonade LLM engine |  | `[{"where": "template", "at": "docker/.env.example:206", "how": "literal"}]` |
| EMBEDDING_BASE_PATH | Base URL of the embedding engine. | no | anything-llm-server | starts | server/models/systemSettings.js:491 | no | embedding engine |  | `[{"where": "template", "at": "server/.env.example:225", "how": "literal"}, {"where": "template", "at": "docker/.env.example:226", "how": "literal"}]` |
| EMBEDDING_ENGINE | Selects the embedding engine; inherit by default. | no | anything-llm-server | starts | server/endpoints/api/openai/index.js:150 | no |  | server/endpoints/api/openai/index.js:150 | `[{"where": "template", "at": "server/.env.example:211", "how": "literal"}, {"where": "template", "at": "docker/.env.example:212", "how": "literal"}]` |
| EMBEDDING_MODEL_MAX_CHUNK_LENGTH | Maximum chunk length of the embedding model. | no | anything-llm-server | starts | server/models/systemSettings.js:499 | no | embedding chunking | server/utils/EmbeddingEngines/lemonade/index.js:23 | `[{"where": "template", "at": "server/.env.example:227", "how": "literal"}, {"where": "template", "at": "docker/.env.example:228", "how": "literal"}]` |
| EMBEDDING_MODEL_PREF | Model the embedding engine uses. | no | anything-llm-server | starts | server/models/systemSettings.js:495 | no | embedding engine | server/utils/EmbeddingEngines/cohere/index.js:19 | `[{"where": "template", "at": "server/.env.example:23", "how": "literal"}, {"where": "template", "at": "docker/.env.example:26", "how": "literal"}]` |
| EMBEDDING_OUTPUT_DIMENSIONS | Output dimensions of the embedding model. | no | anything-llm-server | starts | server/models/systemSettings.js:497 | no | embedding dimensions |  |  |
| EMBED_REQUIRE_ALLOWLIST | When present at all, an embed with no allowed-domains list denies every request instead of accepting any origin. | no | anything-llm-server | starts | server/utils/middleware/embedMiddleware.js:75 | no | embed widget origin hardening |  | `[{"where": "template", "at": "server/.env.example:610", "how": "literal"}, {"where": "template", "at": "docker/.env.example:607", "how": "literal"}]` |
| ENABLE_BUILT_IN_LLM | Turns the embedded Lemonade engine on; it must be in the container start environment, not in the .env file. | no | anything-llm-server | starts | server/utils/AiProviders/embeddedLemonade/config.js:74 | no | embedded Lemonade LLM engine |  | `[{"where": "template", "at": "docker/.env.example:201", "how": "literal"}]` |
| ENABLE_HTTPS | Makes the server listen over HTTPS with the certificate and key named by HTTPS_CERT_PATH and HTTPS_KEY_PATH. | no | anything-llm-server | starts | server/index.js:92 | no | HTTPS |  | `[{"where": "template", "at": "server/.env.example:447", "how": "literal"}, {"where": "template", "at": "docker/.env.example:449", "how": "literal"}]` |
| ENABLE_HTTP_LOGGER | Logs HTTP requests in development when set. | no | anything-llm-server, anything-llm-document-collector | starts | server/index.js:59, collector/index.js:27 | no | HTTP request log |  | `[{"where": "template", "at": "server/.env.example:548", "how": "empty"}, {"where": "template", "at": "collector/.env.example:7", "how": "empty"}]` |
| ENABLE_HTTP_LOGGER_TIMESTAMPS | Adds timestamps to the HTTP request log. | no | anything-llm-server, anything-llm-document-collector | starts | server/index.js:63, collector/index.js:31 | no | HTTP request log |  | `[{"where": "template", "at": "server/.env.example:550", "how": "empty"}, {"where": "template", "at": "collector/.env.example:9", "how": "empty"}]` |
| FIREWORKS_AI_LLM_API_KEY | Credential of the Fireworks AI LLM provider. | yes | anything-llm-server | starts | server/models/systemSettings.js:959 | no | Fireworks AI LLM provider |  | `[{"where": "template", "at": "server/.env.example:55", "how": "literal"}, {"where": "template", "at": "docker/.env.example:132", "how": "literal"}]` |
| FIREWORKS_AI_LLM_MODEL_PREF | Model the Fireworks AI LLM provider uses. | no | anything-llm-server | starts | server/endpoints/utils.js:195 | no | Fireworks AI LLM provider |  | `[{"where": "template", "at": "server/.env.example:56", "how": "literal"}, {"where": "template", "at": "docker/.env.example:133", "how": "literal"}]` |
| FOUNDRY_BASE_PATH | Base URL of the Foundry Local LLM provider. | no | anything-llm-server | starts | server/endpoints/utils/foundryUtilsEndpoints.js:19 | no | Foundry Local LLM provider |  | `[{"where": "template", "at": "server/.env.example:162", "how": "literal"}, {"where": "template", "at": "docker/.env.example:164", "how": "literal"}]` |
| FOUNDRY_MODEL_PREF | Model the Foundry Local LLM provider uses. | no | anything-llm-server | starts | server/models/systemSettings.js:1011 | no | Foundry Local LLM provider |  | `[{"where": "template", "at": "server/.env.example:163", "how": "literal"}, {"where": "template", "at": "docker/.env.example:165", "how": "literal"}]` |
| FOUNDRY_MODEL_TOKEN_LIMIT | Context window, in tokens, of the model of the Foundry Local LLM provider. | no | anything-llm-server | starts | server/models/systemSettings.js:1012 | no | Foundry Local LLM provider |  | `[{"where": "template", "at": "server/.env.example:164", "how": "literal"}, {"where": "template", "at": "docker/.env.example:166", "how": "literal"}]` |
| GEMINI_API_KEY | Credential of the Google Gemini LLM provider. | yes | anything-llm-server | starts | server/models/systemSettings.js:923 | no | Google Gemini LLM provider |  | `[{"where": "template", "at": "server/.env.example:15", "how": "empty"}, {"where": "template", "at": "docker/.env.example:18", "how": "empty"}]` |
| GEMINI_EMBEDDING_API_KEY | Credential of the Gemini embedding engine. | yes | anything-llm-server | starts | server/models/systemSettings.js:506 | no | Gemini embedding engine |  | `[{"where": "template", "at": "server/.env.example:264", "how": "empty"}, {"where": "template", "at": "docker/.env.example:265", "how": "empty"}]` |
| GEMINI_LLM_MODEL_PREF | Model the Google Gemini LLM provider uses. | no | anything-llm-server | starts | server/endpoints/utils.js:219 | no | Google Gemini LLM provider | server/models/systemSettings.js:925 | `[{"where": "template", "at": "server/.env.example:16", "how": "literal"}, {"where": "template", "at": "docker/.env.example:19", "how": "literal"}]` |
| GEMINI_SAFETY_SETTING | Safety threshold of the Gemini provider; BLOCK_MEDIUM_AND_ABOVE by default. | no | anything-llm-server | starts | server/models/systemSettings.js:927 | no | Google Gemini LLM provider | server/models/systemSettings.js:927 |  |
| GENERIC_OPENAI_STREAMING_DISABLED | Turns streaming of the generic OpenAI-compatible provider off when set to true. | no | anything-llm-server | starts | server/utils/AiProviders/genericOpenAi/index.js:110 | no | generic OpenAI-compatible LLM provider |  |  |
| GENERIC_OPEN_AI_API_KEY | Credential of the generic OpenAI-compatible LLM provider. | yes | anything-llm-server | starts | server/models/systemSettings.js:1006 | no | generic OpenAI-compatible LLM provider |  | `[{"where": "template", "at": "server/.env.example:94", "how": "literal"}, {"where": "template", "at": "docker/.env.example:88", "how": "literal"}]` |
| GENERIC_OPEN_AI_BASE_PATH | Base URL of the generic OpenAI-compatible LLM provider. | no | anything-llm-server | starts | server/models/systemSettings.js:1003 | no | generic OpenAI-compatible LLM provider |  | `[{"where": "template", "at": "server/.env.example:91", "how": "literal"}, {"where": "template", "at": "docker/.env.example:85", "how": "literal"}]` |
| GENERIC_OPEN_AI_CUSTOM_HEADERS | Extra request headers of the generic OpenAI-compatible provider, as comma-separated name:value pairs; they can carry a credential. | yes | anything-llm-server | starts | server/utils/AiProviders/genericOpenAi/index.js:78 | no | generic OpenAI-compatible LLM provider |  | `[{"where": "template", "at": "server/.env.example:95", "how": "literal"}, {"where": "template", "at": "docker/.env.example:89", "how": "literal"}]` |
| GENERIC_OPEN_AI_EMBEDDING_API_DELAY_MS | Delay in milliseconds between calls to the generic embedding API. | no | anything-llm-server | starts | server/utils/EmbeddingEngines/genericOpenAi/index.js:46 | no | generic OpenAI-compatible embedding engine |  | `[{"where": "template", "at": "server/.env.example:259", "how": "literal"}, {"where": "template", "at": "docker/.env.example:260", "how": "literal"}]` |
| GENERIC_OPEN_AI_EMBEDDING_API_KEY | Credential of the generic OpenAI-compatible embedding engine. | yes | anything-llm-server | starts | server/models/systemSettings.js:503 | no | generic OpenAI-compatible embedding engine |  | `[{"where": "template", "at": "server/.env.example:257", "how": "literal"}, {"where": "template", "at": "docker/.env.example:258", "how": "literal"}]` |
| GENERIC_OPEN_AI_EMBEDDING_MAX_CONCURRENT_CHUNKS | Maximum number of chunks the generic embedding engine sends at once; 500 by default. | no | anything-llm-server | starts | server/models/systemSettings.js:505 | no | generic OpenAI-compatible embedding engine | server/models/systemSettings.js:505 | `[{"where": "template", "at": "server/.env.example:258", "how": "literal"}, {"where": "template", "at": "docker/.env.example:259", "how": "literal"}]` |
| GENERIC_OPEN_AI_EMBEDDING_PASSAGE_PREFIX | Text put before each passage the generic embedding engine embeds. | no | anything-llm-server | starts | server/models/systemSettings.js:508 | no | generic OpenAI-compatible embedding engine | server/models/systemSettings.js:508 | `[{"where": "template", "at": "server/.env.example:261", "how": "empty"}, {"where": "template", "at": "docker/.env.example:262", "how": "empty"}]` |
| GENERIC_OPEN_AI_EMBEDDING_QUERY_PREFIX | Text put before each query the generic embedding engine embeds. | no | anything-llm-server | starts | server/models/systemSettings.js:510 | no | generic OpenAI-compatible embedding engine | server/models/systemSettings.js:510 | `[{"where": "template", "at": "server/.env.example:260", "how": "empty"}, {"where": "template", "at": "docker/.env.example:261", "how": "empty"}]` |
| GENERIC_OPEN_AI_MAX_TOKENS | Maximum number of tokens the generic OpenAI-compatible LLM provider may generate in one answer. | no | anything-llm-server | starts | server/models/systemSettings.js:1007 | no | generic OpenAI-compatible LLM provider |  |  |
| GENERIC_OPEN_AI_MODEL_MAX_TOKEN_KEY | Request field name for the output token budget of the generic provider; max_tokens by default. | no | anything-llm-server | starts | server/utils/AiProviders/genericOpenAi/index.js:74 | no | generic OpenAI-compatible LLM provider | server/utils/AiProviders/genericOpenAi/index.js:74 | `[{"where": "template", "at": "server/.env.example:96", "how": "literal"}, {"where": "template", "at": "docker/.env.example:90", "how": "literal"}]` |
| GENERIC_OPEN_AI_MODEL_PREF | Model the generic OpenAI-compatible LLM provider uses. | no | anything-llm-server | starts | server/endpoints/utils.js:183 | no | generic OpenAI-compatible LLM provider |  | `[{"where": "template", "at": "server/.env.example:92", "how": "literal"}, {"where": "template", "at": "docker/.env.example:86", "how": "literal"}]` |
| GENERIC_OPEN_AI_MODEL_TOKEN_LIMIT | Context window, in tokens, of the model of the generic OpenAI-compatible LLM provider. | no | anything-llm-server | starts | server/models/systemSettings.js:1005 | no | generic OpenAI-compatible LLM provider | server/utils/AiProviders/genericOpenAi/index.js:115 | `[{"where": "template", "at": "server/.env.example:93", "how": "literal"}, {"where": "template", "at": "docker/.env.example:87", "how": "literal"}]` |
| GENERIC_OPEN_AI_REPORT_USAGE | Makes the generic provider report token usage when set to true. | no | anything-llm-server | starts | server/utils/AiProviders/genericOpenAi/index.js:231 | no | generic OpenAI-compatible LLM provider |  |  |
| GID | Group id of the container user; 1000 by default. | no |  | starts | docker/docker-compose.yml:15, docker/docker-compose.yml:23 | no |  | docker/docker-compose.yml:15 | `[{"where": "template", "at": "docker/.env.example:4", "how": "literal"}, {"where": "deployment", "at": "cloud-deployments/helm/charts/anythingllm/values.yaml:122", "how": "literal"}]` |
| GITEE_AI_API_KEY | Credential of the Gitee AI LLM provider. | yes | anything-llm-server | starts | server/models/systemSettings.js:1056 | no | Gitee AI LLM provider |  | `[{"where": "template", "at": "server/.env.example:167", "how": "empty"}, {"where": "template", "at": "docker/.env.example:169", "how": "empty"}]` |
| GITEE_AI_MODEL_PREF | Model the Gitee AI LLM provider uses. | no | anything-llm-server | starts | server/endpoints/utils.js:228 | no | Gitee AI LLM provider | server/utils/AiProviders/giteeai/index.js:33 | `[{"where": "template", "at": "server/.env.example:168", "how": "empty"}, {"where": "template", "at": "docker/.env.example:170", "how": "empty"}]` |
| GITEE_AI_MODEL_TOKEN_LIMIT | Context window, in tokens, of the model of the Gitee AI LLM provider. | no | anything-llm-server | starts | server/models/systemSettings.js:1058 | no | Gitee AI LLM provider | server/models/systemSettings.js:1058 | `[{"where": "template", "at": "server/.env.example:169", "how": "empty"}, {"where": "template", "at": "docker/.env.example:171", "how": "empty"}]` |
| GROQ_API_KEY | Credential of the Groq LLM provider. | yes | anything-llm-server | starts | server/models/systemSettings.js:977 | no | Groq LLM provider |  | `[{"where": "template", "at": "server/.env.example:76", "how": "literal"}, {"where": "template", "at": "docker/.env.example:71", "how": "literal"}]` |
| GROQ_MODEL_PREF | Model the Groq LLM provider uses. | no | anything-llm-server | starts | server/endpoints/utils.js:161 | no | Groq LLM provider | server/utils/AiProviders/groq/index.js:25 | `[{"where": "template", "at": "server/.env.example:77", "how": "literal"}, {"where": "template", "at": "docker/.env.example:72", "how": "literal"}]` |
| GROQ_STT_API_KEY | Credential of the Groq speech-to-text. | yes | anything-llm-server | starts | server/utils/helpers/customModels.js:464 | no | Groq speech-to-text |  |  |
| HTTPS_CERT_PATH | Path of the TLS certificate file the server reads when ENABLE_HTTPS is set. | no | anything-llm-server | starts | server/utils/boot/index.js:29 | no | HTTPS |  | `[{"where": "template", "at": "server/.env.example:448", "how": "literal"}, {"where": "template", "at": "docker/.env.example:450", "how": "literal"}]` |
| HTTPS_KEY_PATH | Path of the TLS private key file the server reads when ENABLE_HTTPS is set. | no | anything-llm-server | starts | server/utils/boot/index.js:28 | no | HTTPS |  | `[{"where": "template", "at": "server/.env.example:449", "how": "literal"}, {"where": "template", "at": "docker/.env.example:451", "how": "literal"}]` |
| IMAGE_GEN_GEMINI_API_KEY | Credential of the Gemini image generation. | yes | anything-llm-server | starts | server/models/systemSettings.js:529 | no | Gemini image generation |  | `[{"where": "template", "at": "server/.env.example:290", "how": "literal"}, {"where": "template", "at": "docker/.env.example:291", "how": "literal"}]` |
| IMAGE_GEN_LEMONADE_API_KEY | Credential of the Lemonade image generation. | yes | anything-llm-server | starts | server/models/systemSettings.js:524 | no | Lemonade image generation |  | `[{"where": "template", "at": "server/.env.example:297", "how": "literal"}, {"where": "template", "at": "docker/.env.example:298", "how": "literal"}]` |
| IMAGE_GEN_LEMONADE_BASE_PATH | Base URL of the Lemonade image generation. | no | anything-llm-server | starts | server/models/systemSettings.js:523 | no | Lemonade image generation |  | `[{"where": "template", "at": "server/.env.example:296", "how": "literal"}, {"where": "template", "at": "docker/.env.example:297", "how": "literal"}]` |
| IMAGE_GEN_LLMMAN_AUTH_TOKEN | Credential of the LLMMan image generation. | yes | anything-llm-server | starts | server/models/systemSettings.js:528 | no | LLMMan image generation | server/utils/ImageGenerators/llmman/index.js:14 | `[{"where": "template", "at": "server/.env.example:301", "how": "literal"}, {"where": "template", "at": "docker/.env.example:302", "how": "literal"}]` |
| IMAGE_GEN_LLMMAN_BASE_PATH | Base URL of the LLMMan image generation. | no | anything-llm-server | starts | server/models/systemSettings.js:527 | no | LLMMan image generation |  | `[{"where": "template", "at": "server/.env.example:300", "how": "literal"}, {"where": "template", "at": "docker/.env.example:301", "how": "literal"}]` |
| IMAGE_GEN_LOCALAI_API_KEY | Credential of the LocalAI image generation. | yes | anything-llm-server | starts | server/models/systemSettings.js:526 | no | LocalAI image generation |  | `[{"where": "template", "at": "server/.env.example:299", "how": "literal"}, {"where": "template", "at": "docker/.env.example:300", "how": "literal"}]` |
| IMAGE_GEN_LOCALAI_BASE_PATH | Base URL of the LocalAI image generation. | no | anything-llm-server | starts | server/models/systemSettings.js:525 | no | LocalAI image generation |  | `[{"where": "template", "at": "server/.env.example:298", "how": "literal"}, {"where": "template", "at": "docker/.env.example:299", "how": "literal"}]` |
| IMAGE_GEN_MINIMAX_API_KEY | Credential of the MiniMax image generation. | yes | anything-llm-server | starts | server/models/systemSettings.js:530 | no | MiniMax image generation |  | `[{"where": "template", "at": "server/.env.example:291", "how": "literal"}, {"where": "template", "at": "docker/.env.example:292", "how": "literal"}]` |
| IMAGE_GEN_MINIMAX_PROMPT_ENHANCEMENT | Prompt enhancement flag of MiniMax image generation; false by default. | no | anything-llm-server | starts | server/models/systemSettings.js:534 | no | MiniMax image generation | server/models/systemSettings.js:534 | `[{"where": "template", "at": "server/.env.example:293", "how": "literal"}, {"where": "template", "at": "docker/.env.example:294", "how": "literal"}]` |
| IMAGE_GEN_MINIMAX_RESOLUTION | Resolution of MiniMax image generation; 1K by default. | no | anything-llm-server | starts | server/models/systemSettings.js:532 | no | MiniMax image generation | server/models/systemSettings.js:532 | `[{"where": "template", "at": "server/.env.example:292", "how": "literal"}, {"where": "template", "at": "docker/.env.example:293", "how": "literal"}]` |
| IMAGE_GEN_MODEL_PREF | Model the image generation uses. | no | anything-llm-server | starts | server/models/systemSettings.js:516 | no | image generation | server/utils/ImageGenerators/minimax/index.js:21 | `[{"where": "template", "at": "server/.env.example:284", "how": "literal"}, {"where": "template", "at": "docker/.env.example:285", "how": "literal"}]` |
| IMAGE_GEN_OLLAMA_AUTH_TOKEN | Credential of the Ollama image generation. | yes | anything-llm-server | starts | server/models/systemSettings.js:522 | no | Ollama image generation | server/utils/ImageGenerators/ollama/index.js:16 | `[{"where": "template", "at": "server/.env.example:295", "how": "literal"}, {"where": "template", "at": "docker/.env.example:296", "how": "literal"}]` |
| IMAGE_GEN_OLLAMA_BASE_PATH | Base URL of the Ollama image generation. | no | anything-llm-server | starts | server/models/systemSettings.js:521 | no | Ollama image generation |  | `[{"where": "template", "at": "server/.env.example:294", "how": "literal"}, {"where": "template", "at": "docker/.env.example:295", "how": "literal"}]` |
| IMAGE_GEN_OPENAI_KEY | Credential of the OpenAI image generation. | yes | anything-llm-server | starts | server/models/systemSettings.js:518 | no | OpenAI image generation |  | `[{"where": "template", "at": "server/.env.example:288", "how": "literal"}, {"where": "template", "at": "docker/.env.example:289", "how": "literal"}]` |
| IMAGE_GEN_OPENROUTER_API_KEY | Credential of the OpenRouter image generation. | yes | anything-llm-server | starts | server/models/systemSettings.js:520 | no | OpenRouter image generation |  | `[{"where": "template", "at": "server/.env.example:289", "how": "literal"}, {"where": "template", "at": "docker/.env.example:290", "how": "literal"}]` |
| IMAGE_GEN_PROVIDER | Selects the image generation provider. | no | anything-llm-server | starts | server/endpoints/agentSkillWhitelist.js:64 | no | image generation |  | `[{"where": "template", "at": "server/.env.example:283", "how": "literal"}, {"where": "template", "at": "docker/.env.example:284", "how": "literal"}]` |
| IMAGE_GEN_SIZE_PREF | Size of generated images; 512x512 by default. | no | anything-llm-server | starts | server/models/systemSettings.js:517 | no | image generation | server/models/systemSettings.js:517 | `[{"where": "template", "at": "server/.env.example:285", "how": "literal"}, {"where": "template", "at": "docker/.env.example:286", "how": "literal"}]` |
| JWT_EXPIRY | Lifetime of the session tokens. | no | anything-llm-server | starts | server/endpoints/system.js:299 | no | login sessions |  | `[{"where": "template", "at": "server/.env.example:3", "how": "literal"}, {"where": "template", "at": "docker/.env.example:8", "how": "literal"}]` |
| JWT_SECRET | Secret that signs the session tokens; the server cannot issue a login token without it. | yes | anything-llm-server | starts | server/utils/http/index.js:26 | no | login sessions |  | `[{"where": "template", "at": "server/.env.example:2", "how": "literal"}, {"where": "template", "at": "docker/.env.example:7", "how": "literal"}, {"where": "deployment", "at": "cloud-deployments/k8/manifest.yaml:157", "how": "literal"}]` |
| KOBOLD_CPP_BASE_PATH | Base URL of the KoboldCPP LLM provider. | no | anything-llm-server | starts | server/models/systemSettings.js:982 | no | KoboldCPP LLM provider |  | `[{"where": "template", "at": "server/.env.example:80", "how": "literal"}, {"where": "template", "at": "docker/.env.example:75", "how": "literal"}]` |
| KOBOLD_CPP_MAX_TOKENS | Maximum number of tokens the KoboldCPP LLM provider may generate in one answer. | no | anything-llm-server | starts | server/models/systemSettings.js:984 | no | KoboldCPP LLM provider |  | `[{"where": "template", "at": "server/.env.example:83", "how": "literal"}]` |
| KOBOLD_CPP_MODEL_PREF | Model the KoboldCPP LLM provider uses. | no | anything-llm-server | starts | server/endpoints/utils.js:171 | no | KoboldCPP LLM provider |  | `[{"where": "template", "at": "server/.env.example:81", "how": "literal"}, {"where": "template", "at": "docker/.env.example:76", "how": "literal"}]` |
| KOBOLD_CPP_MODEL_TOKEN_LIMIT | Context window, in tokens, of the model of the KoboldCPP LLM provider. | no | anything-llm-server | starts | server/models/systemSettings.js:983 | no | KoboldCPP LLM provider |  | `[{"where": "template", "at": "server/.env.example:82", "how": "literal"}, {"where": "template", "at": "docker/.env.example:77", "how": "literal"}]` |
| LEMONADE_LLM_API_KEY | Credential of the Lemonade LLM provider. | yes | anything-llm-server | starts | server/endpoints/utils/lemonadeUtilsEndpoints.js:37 | no | Lemonade LLM provider |  | `[{"where": "template", "at": "server/.env.example:188", "how": "empty"}]` |
| LEMONADE_LLM_BASE_PATH | Base URL of the Lemonade LLM provider. | no | anything-llm-server | starts | server/endpoints/utils/lemonadeUtilsEndpoints.js:23 | no | Lemonade LLM provider |  | `[{"where": "template", "at": "server/.env.example:185", "how": "literal"}]` |
| LEMONADE_LLM_MODEL_PREF | Model the Lemonade LLM provider uses. | no | anything-llm-server | starts | server/endpoints/utils.js:243 | no | Lemonade LLM provider |  | `[{"where": "template", "at": "server/.env.example:186", "how": "literal"}]` |
| LEMONADE_LLM_MODEL_TOKEN_LIMIT | Context window, in tokens, of the model of the Lemonade LLM provider. | no | anything-llm-server | starts | server/models/systemSettings.js:1080 | no | Lemonade LLM provider | server/models/systemSettings.js:1080 | `[{"where": "template", "at": "server/.env.example:187", "how": "literal"}]` |
| LITE_LLM_API_KEY | Credential of the LiteLLM provider. | yes | anything-llm-server | starts | server/models/systemSettings.js:995 | no | LiteLLM provider |  | `[{"where": "template", "at": "server/.env.example:102", "how": "literal"}, {"where": "template", "at": "docker/.env.example:96", "how": "literal"}]` |
| LITE_LLM_BASE_PATH | Base URL of the LiteLLM provider. | no | anything-llm-server | starts | server/models/systemSettings.js:994 | no | LiteLLM provider |  | `[{"where": "template", "at": "server/.env.example:101", "how": "literal"}, {"where": "template", "at": "docker/.env.example:95", "how": "literal"}]` |
| LITE_LLM_MODEL_PREF | Model the LiteLLM provider uses. | no | anything-llm-server | starts | server/endpoints/utils.js:201 | no | LiteLLM provider |  | `[{"where": "template", "at": "server/.env.example:99", "how": "literal"}, {"where": "template", "at": "docker/.env.example:93", "how": "literal"}]` |
| LITE_LLM_MODEL_TOKEN_LIMIT | Context window, in tokens, of the model of the LiteLLM provider. | no | anything-llm-server | starts | server/models/systemSettings.js:993 | no | LiteLLM provider | server/utils/AiProviders/liteLLM/index.js:61 | `[{"where": "template", "at": "server/.env.example:100", "how": "literal"}, {"where": "template", "at": "docker/.env.example:94", "how": "literal"}]` |
| LLMMAN_AUTH_TOKEN | Credential of the LLMMan LLM provider. | yes | anything-llm-server | starts | server/models/systemSettings.js:1065 | no | LLMMan LLM provider | server/utils/AiProviders/llmman/index.js:112 |  |
| LLMMAN_BASE_PATH | Base URL of the LLMMan LLM provider. | no | anything-llm-server | starts | server/models/systemSettings.js:1061 | no | LLMMan LLM provider |  | `[{"where": "template", "at": "server/.env.example:172", "how": "literal"}, {"where": "template", "at": "docker/.env.example:174", "how": "literal"}]` |
| LLMMAN_KEEP_ALIVE_TIMEOUT | Keep-alive time in seconds of LLMMan models; 300 by default. | no | anything-llm-server | starts | server/models/systemSettings.js:1064 | no | LLMMan LLM provider | server/models/systemSettings.js:1064 |  |
| LLMMAN_MODEL_PREF | Model the LLMMan LLM provider uses. | no | anything-llm-server | starts | server/endpoints/utils.js:234 | no | LLMMan LLM provider |  | `[{"where": "template", "at": "server/.env.example:173", "how": "literal"}, {"where": "template", "at": "docker/.env.example:175", "how": "literal"}]` |
| LLMMAN_MODEL_TOKEN_LIMIT | Context window, in tokens, of the model of the LLMMan LLM provider. | no | anything-llm-server | starts | server/models/systemSettings.js:1063 | no | LLMMan LLM provider | server/models/systemSettings.js:1063 | `[{"where": "template", "at": "server/.env.example:174", "how": "literal"}, {"where": "template", "at": "docker/.env.example:176", "how": "literal"}]` |
| LLMMAN_RESPONSE_TIMEOUT | Response timeout of the LLMMan provider. | no | anything-llm-server | starts | server/utils/AiProviders/llmman/index.js:205 | no | LLMMan LLM provider |  |  |
| LLM_PROVIDER | Selects the LLM provider of the system. | no | anything-llm-server | starts | server/endpoints/api/openai/index.js:63 | no |  | server/endpoints/api/openai/index.js:149 | `[{"where": "template", "at": "server/.env.example:10", "how": "literal"}, {"where": "template", "at": "docker/.env.example:13", "how": "literal"}]` |
| LMSTUDIO_AUTH_TOKEN | Credential of the LM Studio LLM provider. | yes | anything-llm-server | starts | server/models/systemSettings.js:933 | no | LM Studio LLM provider | server/utils/AiProviders/lmStudio/index.js:70 | `[{"where": "template", "at": "server/.env.example:34", "how": "literal"}, {"where": "template", "at": "docker/.env.example:37", "how": "literal"}]` |
| LMSTUDIO_BASE_PATH | Base URL of the LM Studio LLM provider. | no | anything-llm-server | starts | server/models/systemSettings.js:930 | no | LM Studio LLM provider |  | `[{"where": "template", "at": "server/.env.example:31", "how": "literal"}, {"where": "template", "at": "docker/.env.example:34", "how": "literal"}]` |
| LMSTUDIO_MODEL_PREF | Model the LM Studio LLM provider uses. | no | anything-llm-server | starts | server/endpoints/utils.js:155 | no | LM Studio LLM provider |  | `[{"where": "template", "at": "server/.env.example:32", "how": "literal"}, {"where": "template", "at": "docker/.env.example:35", "how": "literal"}]` |
| LMSTUDIO_MODEL_TOKEN_LIMIT | Context window, in tokens, of the model of the LM Studio LLM provider. | no | anything-llm-server | starts | server/models/systemSettings.js:931 | no | LM Studio LLM provider | server/utils/AiProviders/lmStudio/index.js:126 | `[{"where": "template", "at": "server/.env.example:33", "how": "literal"}, {"where": "template", "at": "docker/.env.example:36", "how": "literal"}]` |
| LOCAL_AI_API_KEY | Credential of the LocalAI LLM provider. | yes | anything-llm-server | starts | server/models/systemSettings.js:936 | no | LocalAI LLM provider | server/utils/AiProviders/localAi/index.js:59 | `[{"where": "template", "at": "server/.env.example:40", "how": "literal"}, {"where": "template", "at": "docker/.env.example:43", "how": "literal"}]` |
| LOCAL_AI_BASE_PATH | Base URL of the LocalAI LLM provider. | no | anything-llm-server | starts | server/models/systemSettings.js:937 | no | LocalAI LLM provider |  | `[{"where": "template", "at": "server/.env.example:37", "how": "literal"}, {"where": "template", "at": "docker/.env.example:40", "how": "literal"}]` |
| LOCAL_AI_MODEL_PREF | Model the LocalAI LLM provider uses. | no | anything-llm-server | starts | server/endpoints/utils.js:174 | no | LocalAI LLM provider |  | `[{"where": "template", "at": "server/.env.example:38", "how": "literal"}, {"where": "template", "at": "docker/.env.example:41", "how": "literal"}]` |
| LOCAL_AI_MODEL_TOKEN_LIMIT | Context window, in tokens, of the model of the LocalAI LLM provider. | no | anything-llm-server | starts | server/models/systemSettings.js:939 | no | LocalAI LLM provider |  | `[{"where": "template", "at": "server/.env.example:39", "how": "literal"}, {"where": "template", "at": "docker/.env.example:42", "how": "literal"}]` |
| MCP_NO_COOLDOWN | When set to any value, turns off the cooldown check for MCP tool calls. | no | anything-llm-server | starts | server/utils/agents/aibitat/providers/helpers/untooled.js:74 | no | MCP tool-call cooldown |  | `[{"where": "template", "at": "server/.env.example:563", "how": "literal"}, {"where": "template", "at": "docker/.env.example:560", "how": "literal"}]` |
| MEMORY_EXTRACTION_INTERVAL | Interval of the background job that extracts memories from chats; 3hr by default. | no | anything-llm-server | starts | server/utils/BackgroundWorkers/index.js:50 | no | chat memory extraction | server/utils/BackgroundWorkers/index.js:50 | `[{"where": "template", "at": "server/.env.example:583", "how": "literal"}, {"where": "template", "at": "docker/.env.example:580", "how": "literal"}]` |
| MEMORY_IDLE_THRESHOLD_MS | Idle time in milliseconds before chat memories are extracted; 20 minutes by default, 0 disables the idle check. | no | anything-llm-server | starts | server/jobs/extract-memories.js:19 | no | chat memory extraction | server/jobs/extract-memories.js:19 | `[{"where": "template", "at": "server/.env.example:584", "how": "literal"}, {"where": "template", "at": "docker/.env.example:581", "how": "literal"}]` |
| MILVUS_ADDRESS | Address of the Milvus server. | no | anything-llm-server | starts | server/models/systemSettings.js:882 | no | Milvus vector database |  | `[{"where": "template", "at": "server/.env.example:351", "how": "literal"}, {"where": "template", "at": "docker/.env.example:347", "how": "literal"}]` |
| MILVUS_PASSWORD | Credential of the Milvus vector database. | yes | anything-llm-server | starts | server/models/systemSettings.js:884 | no | Milvus vector database |  | `[{"where": "template", "at": "server/.env.example:353", "how": "empty"}, {"where": "template", "at": "docker/.env.example:349", "how": "empty"}]` |
| MILVUS_USERNAME | User name of the Milvus vector database. | no | anything-llm-server | starts | server/models/systemSettings.js:883 | no | Milvus vector database |  | `[{"where": "template", "at": "server/.env.example:352", "how": "empty"}, {"where": "template", "at": "docker/.env.example:348", "how": "empty"}]` |
| MINIMAX_API_KEY | Credential of the MiniMax LLM provider. | yes | anything-llm-server | starts | server/models/systemSettings.js:1086 | no | MiniMax LLM provider |  | `[{"where": "template", "at": "server/.env.example:191", "how": "literal"}, {"where": "template", "at": "docker/.env.example:187", "how": "literal"}]` |
| MINIMAX_MODEL_PREF | Model the MiniMax LLM provider uses. | no | anything-llm-server | starts | server/endpoints/utils.js:249 | no | MiniMax LLM provider | server/utils/AiProviders/minimax/index.js:26 | `[{"where": "template", "at": "server/.env.example:192", "how": "literal"}, {"where": "template", "at": "docker/.env.example:188", "how": "literal"}]` |
| MISTRAL_API_KEY | Credential of the Mistral LLM provider. | yes | anything-llm-server | starts | server/models/systemSettings.js:973 | no | Mistral LLM provider |  | `[{"where": "template", "at": "server/.env.example:72", "how": "literal"}, {"where": "template", "at": "docker/.env.example:58", "how": "literal"}]` |
| MISTRAL_MODEL_PREF | Model the Mistral LLM provider uses. | no | anything-llm-server | starts | server/endpoints/utils.js:180 | no | Mistral LLM provider | server/utils/AiProviders/mistral/index.js:32 | `[{"where": "template", "at": "server/.env.example:73", "how": "literal"}, {"where": "template", "at": "docker/.env.example:59", "how": "literal"}]` |
| MODEL_ROUTER_ID | Id of the model router that the system settings report; null when unset. | no | anything-llm-server | starts | server/models/systemSettings.js:547 | no | model router |  | `[{"where": "template", "at": "server/.env.example:205", "how": "literal"}]` |
| MOONSHOT_AI_API_KEY | Credential of the Moonshot AI LLM provider. | yes | anything-llm-server | starts | server/models/systemSettings.js:998 | no | Moonshot AI LLM provider |  | `[{"where": "template", "at": "server/.env.example:158", "how": "literal"}, {"where": "template", "at": "docker/.env.example:160", "how": "literal"}]` |
| MOONSHOT_AI_MODEL_PREF | Model the Moonshot AI LLM provider uses. | no | anything-llm-server | starts | server/endpoints/utils.js:222 | no | Moonshot AI LLM provider | server/models/systemSettings.js:1000 | `[{"where": "template", "at": "server/.env.example:159", "how": "literal"}, {"where": "template", "at": "docker/.env.example:161", "how": "literal"}]` |
| NODE_ENV | Selects development or production behaviour: which env file is loaded, where storage lives and whether the server serves the UI. | no | anything-llm-server, anything-llm-document-collector | starts | server/index.js:132, collector/index.js:1 | no |  |  | `[{"where": "script", "at": "server/package.json:13", "how": "literal"}, {"where": "script", "at": "server/package.json:14", "how": "literal"}, {"where": "script", "at": "collector/package.json:13", "how": "literal"}, {"where": "script", "at": "collector/package.json:14", "how": "literal"}, {"where": "script", "at": "frontend/package.json:8", "how": "literal"}, {"where": "dockerfile", "at": "docker/Dockerfile:176", "how": "literal"}, {"where": "deployment", "at": "cloud-deployments/helm/charts/anythingllm/values.yaml:119", "how": "literal"}]` |
| NOVITA_LLM_API_KEY | Credential of the Novita LLM provider. | yes | anything-llm-server | starts | server/models/systemSettings.js:949 | no | Novita LLM provider |  | `[{"where": "template", "at": "server/.env.example:105", "how": "literal"}, {"where": "template", "at": "docker/.env.example:99", "how": "literal"}]` |
| NOVITA_LLM_MODEL_PREF | Model the Novita LLM provider uses. | no | anything-llm-server | starts | server/endpoints/utils.js:210 | no | Novita LLM provider | server/utils/agents/index.js:382 | `[{"where": "template", "at": "server/.env.example:106", "how": "literal"}, {"where": "template", "at": "docker/.env.example:100", "how": "literal"}]` |
| NOVITA_LLM_TIMEOUT_MS | Request timeout, in milliseconds, of the Novita LLM provider. | no | anything-llm-server | starts | server/models/systemSettings.js:951 | no | Novita LLM provider |  |  |
| NVIDIA_NIM_LLM_BASE_PATH | Base URL of the NVIDIA NIM LLM provider. | no | anything-llm-server | starts | server/models/systemSettings.js:1038 | no | NVIDIA NIM LLM provider |  | `[{"where": "template", "at": "server/.env.example:150", "how": "literal"}, {"where": "template", "at": "docker/.env.example:148", "how": "literal"}]` |
| NVIDIA_NIM_LLM_MODEL_PREF | Model the NVIDIA NIM LLM provider uses. | no | anything-llm-server | starts | server/endpoints/utils.js:213 | no | NVIDIA NIM LLM provider |  | `[{"where": "template", "at": "server/.env.example:151", "how": "literal"}, {"where": "template", "at": "docker/.env.example:149", "how": "literal"}]` |
| NVIDIA_NIM_LLM_MODEL_TOKEN_LIMIT | Context window, in tokens, of the model of the NVIDIA NIM LLM provider. | no | anything-llm-server | starts | server/models/systemSettings.js:1040 | no | NVIDIA NIM LLM provider | server/utils/AiProviders/nvidiaNim/index.js:89 |  |
| OLLAMA_AUTH_TOKEN | Credential of the Ollama LLM provider. | yes | anything-llm-server | starts | server/models/systemSettings.js:942 | no | Ollama LLM provider | server/utils/AiProviders/ollama/index.js:98 | `[{"where": "template", "at": "server/.env.example:46", "how": "literal"}, {"where": "template", "at": "docker/.env.example:49", "how": "literal"}]` |
| OLLAMA_BASE_PATH | Base URL of the Ollama LLM provider. | no | anything-llm-server | starts | server/models/systemSettings.js:943 | no | Ollama LLM provider |  | `[{"where": "template", "at": "server/.env.example:43", "how": "literal"}, {"where": "template", "at": "docker/.env.example:46", "how": "literal"}]` |
| OLLAMA_EMBEDDING_BATCH_SIZE | Batch size of the Ollama embedding requests; 1 by default. | no | anything-llm-server | starts | server/models/systemSettings.js:500 | no | Ollama embedding engine | server/models/systemSettings.js:500 |  |
| OLLAMA_KEEP_ALIVE_TIMEOUT | Keep-alive time in seconds of Ollama models; 300 by default. | no | anything-llm-server | starts | server/models/systemSettings.js:946 | no | Ollama LLM provider | server/models/systemSettings.js:946 |  |
| OLLAMA_MODEL_PREF | Model the Ollama LLM provider uses. | no | anything-llm-server | starts | server/endpoints/utils.js:158 | no | Ollama LLM provider | server/utils/agents/index.js:339 | `[{"where": "template", "at": "server/.env.example:44", "how": "literal"}, {"where": "template", "at": "docker/.env.example:47", "how": "literal"}]` |
| OLLAMA_MODEL_TOKEN_LIMIT | Context window, in tokens, of the model of the Ollama LLM provider. | no | anything-llm-server | starts | server/models/systemSettings.js:945 | no | Ollama LLM provider |  | `[{"where": "template", "at": "server/.env.example:45", "how": "literal"}, {"where": "template", "at": "docker/.env.example:48", "how": "literal"}]` |
| OLLAMA_RESPONSE_TIMEOUT | Response timeout of the Ollama provider. | no | anything-llm-server | starts | server/utils/AiProviders/ollama/index.js:156 | no | Ollama LLM provider |  | `[{"where": "template", "at": "server/.env.example:47", "how": "literal"}, {"where": "template", "at": "docker/.env.example:50", "how": "literal"}]` |
| OMLX_LLM_API_KEY | Credential of the oMLX LLM provider. | yes | anything-llm-server | starts | server/models/systemSettings.js:1102 | no | oMLX LLM provider | server/utils/AiProviders/omlx/index.js:69 | `[{"where": "template", "at": "server/.env.example:202", "how": "empty"}, {"where": "template", "at": "docker/.env.example:198", "how": "empty"}]` |
| OMLX_LLM_BASE_PATH | Base URL of the oMLX LLM provider. | no | anything-llm-server | starts | server/models/systemSettings.js:1101 | no | oMLX LLM provider |  | `[{"where": "template", "at": "server/.env.example:199", "how": "literal"}, {"where": "template", "at": "docker/.env.example:195", "how": "literal"}]` |
| OMLX_LLM_MODEL_PREF | Model the oMLX LLM provider uses. | no | anything-llm-server | starts | server/endpoints/utils.js:255 | no | oMLX LLM provider |  | `[{"where": "template", "at": "server/.env.example:200", "how": "literal"}, {"where": "template", "at": "docker/.env.example:196", "how": "literal"}]` |
| OMLX_LLM_TOKEN_LIMIT | Context window, in tokens, of the model of the oMLX LLM provider. | no | anything-llm-server | starts | server/models/systemSettings.js:1104 | no | oMLX LLM provider |  | `[{"where": "template", "at": "server/.env.example:201", "how": "literal"}, {"where": "template", "at": "docker/.env.example:197", "how": "literal"}]` |
| OPENROUTER_API_KEY | Credential of the OpenRouter LLM provider. | yes | anything-llm-server | starts | server/models/systemSettings.js:967 | no | OpenRouter LLM provider |  | `[{"where": "template", "at": "server/.env.example:67", "how": "literal"}, {"where": "template", "at": "docker/.env.example:66", "how": "literal"}]` |
| OPENROUTER_MODEL_PREF | Model the OpenRouter LLM provider uses. | no | anything-llm-server | starts | server/endpoints/utils.js:177 | no | OpenRouter LLM provider | server/utils/AiProviders/openRouter/index.js:65 | `[{"where": "template", "at": "server/.env.example:68", "how": "literal"}, {"where": "template", "at": "docker/.env.example:67", "how": "literal"}]` |
| OPENROUTER_SERVICE_TIER | Service tier requested from OpenRouter. | no | anything-llm-server | starts | server/models/systemSettings.js:970 | no | OpenRouter LLM provider |  | `[{"where": "template", "at": "server/.env.example:69", "how": "literal"}, {"where": "template", "at": "docker/.env.example:68", "how": "literal"}]` |
| OPENROUTER_TIMEOUT_MS | Request timeout, in milliseconds, of the OpenRouter LLM provider. | no | anything-llm-server | starts | server/models/systemSettings.js:969 | no | OpenRouter LLM provider |  |  |
| OPEN_AI_KEY | Credential of the OpenAI LLM provider. | yes | anything-llm-server | starts | server/models/systemSettings.js:903 | no | OpenAI LLM provider |  | `[{"where": "template", "at": "server/.env.example:11", "how": "empty"}, {"where": "template", "at": "docker/.env.example:14", "how": "empty"}]` |
| OPEN_MODEL_PREF | Model the OpenAI LLM provider uses. | no | anything-llm-server | starts | server/endpoints/utils.js:149 | no | OpenAI LLM provider | server/models/systemSettings.js:904 | `[{"where": "template", "at": "server/.env.example:12", "how": "literal"}, {"where": "template", "at": "docker/.env.example:15", "how": "literal"}]` |
| PASSWORDLOWERCASE | Minimum number of lowercase characters a user password must have; 0 by default. | no | anything-llm-server | starts | server/models/user.js:347 | no | password complexity rules | server/models/user.js:347 | `[{"where": "template", "at": "server/.env.example:436", "how": "literal"}, {"where": "template", "at": "docker/.env.example:438", "how": "literal"}]` |
| PASSWORDMAXCHAR | Maximum length of a user password; 250 by default. | no | anything-llm-server | starts | server/models/user.js:346 | no | password complexity rules | server/models/user.js:346 | `[{"where": "template", "at": "server/.env.example:435", "how": "literal"}, {"where": "template", "at": "docker/.env.example:437", "how": "literal"}]` |
| PASSWORDMINCHAR | Minimum length of a user password; 8 by default. | no | anything-llm-server | starts | server/models/user.js:345 | no | password complexity rules | server/models/user.js:345 | `[{"where": "template", "at": "server/.env.example:434", "how": "literal"}, {"where": "template", "at": "docker/.env.example:436", "how": "literal"}]` |
| PASSWORDNUMERIC | Minimum number of digits a user password must have; 0 by default. | no | anything-llm-server | starts | server/models/user.js:349 | no | password complexity rules | server/models/user.js:349 | `[{"where": "template", "at": "server/.env.example:438", "how": "literal"}, {"where": "template", "at": "docker/.env.example:440", "how": "literal"}]` |
| PASSWORDREQUIREMENTS | Number of the complexity conditions a user password must meet; 0 by default. | no | anything-llm-server | starts | server/models/user.js:352 | no | password complexity rules | server/models/user.js:352 | `[{"where": "template", "at": "server/.env.example:440", "how": "literal"}, {"where": "template", "at": "docker/.env.example:442", "how": "literal"}]` |
| PASSWORDSYMBOL | Minimum number of symbols a user password must have; 0 by default. | no | anything-llm-server | starts | server/models/user.js:350 | no | password complexity rules | server/models/user.js:350 | `[{"where": "template", "at": "server/.env.example:439", "how": "literal"}, {"where": "template", "at": "docker/.env.example:441", "how": "literal"}]` |
| PASSWORDUPPERCASE | Minimum number of uppercase characters a user password must have; 0 by default. | no | anything-llm-server | starts | server/models/user.js:348 | no | password complexity rules | server/models/user.js:348 | `[{"where": "template", "at": "server/.env.example:437", "how": "literal"}, {"where": "template", "at": "docker/.env.example:439", "how": "literal"}]` |
| PERPLEXITY_API_KEY | Credential of the Perplexity LLM provider. | yes | anything-llm-server | starts | server/models/systemSettings.js:963 | no | Perplexity LLM provider |  | `[{"where": "template", "at": "server/.env.example:59", "how": "literal"}, {"where": "template", "at": "docker/.env.example:62", "how": "literal"}]` |
| PERPLEXITY_MODEL_PREF | Model the Perplexity LLM provider uses. | no | anything-llm-server | starts | server/endpoints/utils.js:186 | no | Perplexity LLM provider | server/utils/agents/index.js:362 | `[{"where": "template", "at": "server/.env.example:60", "how": "literal"}, {"where": "template", "at": "docker/.env.example:63", "how": "literal"}]` |
| PGVECTOR_CONNECTION_STRING | Connection string of the PostgreSQL database that has the pgvector extension; it can carry a password. | yes | anything-llm-server | starts | server/utils/helpers/updateENV.js:1523 | no | PGVector vector database |  | `[{"where": "template", "at": "server/.env.example:333", "how": "literal"}, {"where": "template", "at": "docker/.env.example:312", "how": "literal"}]` |
| PGVECTOR_TABLE_NAME | Name of the table that holds the vectors; anythingllm_vectors by default. | no | anything-llm-server | starts | server/utils/vectorDbProviders/pgvector/index.js:49 | no | PGVector vector database | server/utils/vectorDbProviders/pgvector/index.js:49 | `[{"where": "template", "at": "server/.env.example:334", "how": "literal"}, {"where": "template", "at": "docker/.env.example:313", "how": "literal"}]` |
| PINECONE_API_KEY | Credential of the Pinecone vector database. | yes | anything-llm-server | starts | server/models/systemSettings.js:857 | no | Pinecone vector database |  | `[{"where": "template", "at": "server/.env.example:320", "how": "empty"}, {"where": "template", "at": "docker/.env.example:329", "how": "empty"}]` |
| PINECONE_INDEX | Name of the Pinecone index. | no | anything-llm-server | starts | server/models/systemSettings.js:858 | no | Pinecone vector database |  | `[{"where": "template", "at": "server/.env.example:321", "how": "empty"}, {"where": "template", "at": "docker/.env.example:330", "how": "empty"}]` |
| PPIO_API_KEY | Credential of the PPIO LLM provider. | yes | anything-llm-server | starts | server/models/systemSettings.js:1043 | no | PPIO LLM provider |  | `[{"where": "template", "at": "server/.env.example:154", "how": "literal"}, {"where": "template", "at": "docker/.env.example:156", "how": "literal"}]` |
| PPIO_MODEL_PREF | Model the PPIO LLM provider uses. | no | anything-llm-server | starts | server/endpoints/utils.js:216 | no | PPIO LLM provider | server/utils/agents/index.js:386 | `[{"where": "template", "at": "server/.env.example:155", "how": "literal"}, {"where": "template", "at": "docker/.env.example:157", "how": "literal"}]` |
| PRIVATEMODE_LLM_BASE_PATH | Base URL of the PrivateMode LLM provider. | no | anything-llm-server | starts | server/models/systemSettings.js:1068 | no | PrivateMode LLM provider |  | `[{"where": "template", "at": "server/.env.example:177", "how": "literal"}, {"where": "template", "at": "docker/.env.example:179", "how": "literal"}]` |
| PRIVATEMODE_LLM_MODEL_PREF | Model the PrivateMode LLM provider uses. | no | anything-llm-server | starts | server/endpoints/utils.js:237 | no | PrivateMode LLM provider |  | `[{"where": "template", "at": "server/.env.example:178", "how": "literal"}, {"where": "template", "at": "docker/.env.example:180", "how": "literal"}]` |
| PROVIDER_DISABLE_NATIVE_TOOL_CALLING | Turns native tool calling off for the generic OpenAI-compatible provider when its value names it. | no | anything-llm-server | starts | server/utils/AiProviders/genericOpenAi/index.js:459 | no | generic OpenAI-compatible LLM provider |  | `[{"where": "template", "at": "server/.env.example:568", "how": "literal"}, {"where": "template", "at": "docker/.env.example:565", "how": "literal"}]` |
| PROVIDER_SUPPORTS_IMAGE_GENERATION | Declares that the generic OpenAI-compatible provider supports image generation when its value names it. | no | anything-llm-server | starts | server/utils/AiProviders/genericOpenAi/index.js:467 | no | generic OpenAI-compatible LLM provider |  |  |
| PROVIDER_SUPPORTS_REASONING | Declares that the generic OpenAI-compatible provider supports reasoning when its value names it. | no | anything-llm-server | starts | server/utils/AiProviders/genericOpenAi/index.js:463 | no | generic OpenAI-compatible LLM provider |  |  |
| PROVIDER_SUPPORTS_VISION | Declares that the generic OpenAI-compatible provider supports vision when its value names it. | no | anything-llm-server | starts | server/utils/AiProviders/genericOpenAi/index.js:471 | no | generic OpenAI-compatible LLM provider |  |  |
| PUPPETEER_DOWNLOAD_BASE_URL | Mirror from which Puppeteer downloads Chrome; the Dockerfile and the dev container set it. | no | anything-llm-document-collector | prepares | docker/Dockerfile:164 | no |  |  | `[{"where": "dockerfile", "at": "docker/Dockerfile:164", "how": "literal"}, {"where": "script", "at": ".devcontainer/devcontainer.json:82", "how": "literal"}]` |
| PUPPETEER_SKIP_DOWNLOAD | Skips the Chrome download of Puppeteer at install time; CI sets it. | no | anything-llm-document-collector | prepares | .github/workflows/run-tests.yaml:69 | no |  |  | `[{"where": "ci", "at": ".github/workflows/run-tests.yaml:69", "how": "literal"}, {"where": "ci", "at": ".github/workflows/lint.yaml:99", "how": "literal"}]` |
| QDRANT_API_KEY | Credential of the Qdrant vector database. | yes | anything-llm-server | starts | server/models/systemSettings.js:879 | no | Qdrant vector database |  | `[{"where": "template", "at": "server/.env.example:347", "how": "empty"}, {"where": "template", "at": "docker/.env.example:343", "how": "empty"}]` |
| QDRANT_ENDPOINT | Endpoint of the Qdrant vector database. | no | anything-llm-server | starts | server/models/systemSettings.js:878 | no | Qdrant vector database |  | `[{"where": "template", "at": "server/.env.example:346", "how": "literal"}, {"where": "template", "at": "docker/.env.example:342", "how": "literal"}]` |
| SAMBANOVA_LLM_API_KEY | Credential of the SambaNova LLM provider. | yes | anything-llm-server | starts | server/models/systemSettings.js:1072 | no | SambaNova LLM provider |  | `[{"where": "template", "at": "server/.env.example:181", "how": "literal"}, {"where": "template", "at": "docker/.env.example:183", "how": "literal"}]` |
| SAMBANOVA_LLM_MODEL_PREF | Model the SambaNova LLM provider uses. | no | anything-llm-server | starts | server/endpoints/utils.js:240 | no | SambaNova LLM provider |  | `[{"where": "template", "at": "server/.env.example:182", "how": "literal"}, {"where": "template", "at": "docker/.env.example:184", "how": "literal"}]` |
| SCHEDULED_JOB_MAX_CONCURRENT | Maximum number of scheduled agent jobs that run at once; 1 by default. | no | anything-llm-server | starts | server/utils/BackgroundWorkers/index.js:21 | no | scheduled agent jobs | server/utils/BackgroundWorkers/index.js:21 | `[{"where": "template", "at": "server/.env.example:588", "how": "literal"}, {"where": "template", "at": "docker/.env.example:585", "how": "literal"}]` |
| SCHEDULED_JOB_TIMEOUT_MS | Time limit in milliseconds of one scheduled agent job; 5 minutes by default. | no | anything-llm-server | starts | server/jobs/helpers/scheduled-job-helper.js:9 | no | scheduled agent jobs | server/jobs/helpers/scheduled-job-helper.js:9 | `[{"where": "template", "at": "server/.env.example:592", "how": "literal"}, {"where": "template", "at": "docker/.env.example:589", "how": "literal"}]` |
| SERVER_PORT | Port the server listens on; 3001 by default. | no | anything-llm-server | starts | server/index.js:93 | no |  | server/index.js:93 | `[{"where": "template", "at": "server/.env.example:1", "how": "literal"}, {"where": "template", "at": "docker/.env.example:1", "how": "literal"}, {"where": "deployment", "at": "cloud-deployments/k8/manifest.yaml:155", "how": "literal"}]` |
| SHARP_IGNORE_GLOBAL_LIBVIPS | Makes sharp ignore a global libvips at install time; CI sets it. | no | anything-llm-document-collector | prepares | .github/workflows/run-tests.yaml:70 | no |  |  | `[{"where": "ci", "at": ".github/workflows/run-tests.yaml:70", "how": "literal"}, {"where": "ci", "at": ".github/workflows/lint.yaml:100", "how": "literal"}]` |
| SIG_KEY | Passphrase of the AES key that encrypts arbitrary stored data; the server generates one and writes it to the env file when missing. | yes | anything-llm-server | starts | server/utils/EncryptionManager/index.js:38 | no |  |  | `[{"where": "template", "at": "server/.env.example:4", "how": "literal"}, {"where": "template", "at": "docker/.env.example:5", "how": "literal"}]` |
| SIG_SALT | Salt of the AES key that encrypts arbitrary stored data; the server generates one and writes it to the env file when missing. | yes | anything-llm-server | starts | server/utils/EncryptionManager/index.js:38 | no |  |  | `[{"where": "template", "at": "server/.env.example:5", "how": "literal"}, {"where": "template", "at": "docker/.env.example:6", "how": "literal"}]` |
| SIMPLE_SSO_ENABLED | When present at all, turns on simple SSO: temporary login tokens issued by the developer API, in multi-user mode. | no | anything-llm-server | starts | server/utils/middleware/simpleSSOEnabled.js:12 | no | simple SSO |  | `[{"where": "template", "at": "server/.env.example:526", "how": "literal"}, {"where": "template", "at": "docker/.env.example:528", "how": "literal"}]` |
| SIMPLE_SSO_NO_LOGIN | When present together with SIMPLE_SSO_ENABLED, turns the normal login form off. | no | anything-llm-server | starts | server/utils/middleware/simpleSSOEnabled.js:47 | no | simple SSO |  | `[{"where": "template", "at": "server/.env.example:527", "how": "literal"}, {"where": "template", "at": "docker/.env.example:529", "how": "literal"}]` |
| SIMPLE_SSO_NO_LOGIN_REDIRECT | URL the login page redirects to when the normal login form is off. | no | anything-llm-server | starts | server/models/systemSettings.js:1172 | no | simple SSO |  | `[{"where": "template", "at": "server/.env.example:528", "how": "literal"}, {"where": "template", "at": "docker/.env.example:530", "how": "literal"}]` |
| STORAGE_DIR | Folder where the server keeps its database, documents and vector cache; outside development the server cannot resolve its paths without it. | no | anything-llm-server, anything-llm-document-collector | starts | server/utils/files/index.js:10, collector/utils/files/index.js:12 | yes |  |  | `[{"where": "template", "at": "server/.env.example:427", "how": "empty"}, {"where": "template", "at": "docker/.env.example:2", "how": "literal"}, {"where": "deployment", "at": "cloud-deployments/helm/charts/anythingllm/values.yaml:120", "how": "literal"}, {"where": "deployment", "at": "cloud-deployments/k8/manifest.yaml:159", "how": "literal"}]` |
| STT_DEEPGRAM_API_KEY | Credential of the Deepgram speech-to-text. | yes | anything-llm-server | starts | server/models/systemSettings.js:597 | no | Deepgram speech-to-text |  | `[{"where": "template", "at": "server/.env.example:413", "how": "empty"}, {"where": "template", "at": "docker/.env.example:414", "how": "empty"}]` |
| STT_DEEPGRAM_MODEL | Model the Deepgram speech-to-text uses. | no | anything-llm-server | starts | server/models/systemSettings.js:598 | no | Deepgram speech-to-text | server/utils/SpeechToText/deepgram/index.js:7 | `[{"where": "template", "at": "server/.env.example:414", "how": "literal"}, {"where": "template", "at": "docker/.env.example:415", "how": "literal"}]` |
| STT_GROQ_API_KEY | Credential of the Groq speech-to-text. | yes | anything-llm-server | starts | server/models/systemSettings.js:606 | no | Groq speech-to-text |  | `[{"where": "template", "at": "server/.env.example:422", "how": "literal"}, {"where": "template", "at": "docker/.env.example:423", "how": "literal"}]` |
| STT_GROQ_MODEL | Model the Groq speech-to-text uses. | no | anything-llm-server | starts | server/models/systemSettings.js:607 | no | Groq speech-to-text | server/utils/SpeechToText/groq/index.js:10 | `[{"where": "template", "at": "server/.env.example:423", "how": "literal"}, {"where": "template", "at": "docker/.env.example:424", "how": "literal"}]` |
| STT_LEMONADE_BASE_PATH | Base URL of the Lemonade speech-to-text. | no | anything-llm-server | starts | server/models/systemSettings.js:593 | no | Lemonade speech-to-text |  | `[{"where": "template", "at": "server/.env.example:409", "how": "literal"}, {"where": "template", "at": "docker/.env.example:410", "how": "literal"}]` |
| STT_LEMONADE_MODEL_PREF | Model the Lemonade speech-to-text uses. | no | anything-llm-server | starts | server/models/systemSettings.js:594 | no | Lemonade speech-to-text | server/utils/SpeechToText/lemonade/index.js:18 | `[{"where": "template", "at": "server/.env.example:410", "how": "literal"}, {"where": "template", "at": "docker/.env.example:411", "how": "literal"}]` |
| STT_OPEN_AI_COMPATIBLE_ENDPOINT | Endpoint of the OpenAI-compatible speech-to-text. | no | anything-llm-server | starts | server/models/systemSettings.js:603 | no | OpenAI-compatible speech-to-text |  | `[{"where": "template", "at": "server/.env.example:419", "how": "literal"}, {"where": "template", "at": "docker/.env.example:420", "how": "literal"}]` |
| STT_OPEN_AI_COMPATIBLE_KEY | Credential of the OpenAI-compatible speech-to-text. | yes | anything-llm-server | starts | server/models/systemSettings.js:601 | no | OpenAI-compatible speech-to-text |  | `[{"where": "template", "at": "server/.env.example:417", "how": "literal"}, {"where": "template", "at": "docker/.env.example:418", "how": "literal"}]` |
| STT_OPEN_AI_COMPATIBLE_MODEL | Model the OpenAI-compatible speech-to-text uses. | no | anything-llm-server | starts | server/models/systemSettings.js:602 | no | OpenAI-compatible speech-to-text | server/utils/SpeechToText/openAiGeneric/index.js:24 | `[{"where": "template", "at": "server/.env.example:418", "how": "literal"}, {"where": "template", "at": "docker/.env.example:419", "how": "literal"}]` |
| STT_OPEN_AI_MODEL | Model the OpenAI speech-to-text uses. | no | anything-llm-server | starts | server/models/systemSettings.js:590 | no | OpenAI speech-to-text | server/utils/SpeechToText/openAi/index.js:8 | `[{"where": "template", "at": "server/.env.example:405", "how": "literal"}, {"where": "template", "at": "docker/.env.example:406", "how": "literal"}]` |
| STT_PROVIDER | Selects the speech-to-text provider; native by default. | no | anything-llm-server | starts | server/endpoints/system.js:1562 | no |  | server/endpoints/system.js:1562 | `[{"where": "template", "at": "server/.env.example:401", "how": "literal"}, {"where": "template", "at": "docker/.env.example:402", "how": "literal"}]` |
| TARGET_OCR_LANG | OCR language list the server passes to the collector; eng by default. | no | anything-llm-server | starts | server/utils/collectorApi/index.js:77 | no | OCR language | server/utils/collectorApi/index.js:77 | `[{"where": "template", "at": "server/.env.example:540", "how": "literal"}, {"where": "template", "at": "docker/.env.example:542", "how": "literal"}]` |
| TEXT_GEN_WEB_UI_API_KEY | Credential of the Text Generation Web UI LLM provider. | yes | anything-llm-server | starts | server/models/systemSettings.js:989 | no | Text Generation Web UI LLM provider | server/utils/agents/aibitat/providers/ai-provider.js:528 | `[{"where": "template", "at": "server/.env.example:88", "how": "literal"}, {"where": "template", "at": "docker/.env.example:82", "how": "literal"}]` |
| TEXT_GEN_WEB_UI_BASE_PATH | Base URL of the Text Generation Web UI LLM provider. | no | anything-llm-server | starts | server/models/systemSettings.js:987 | no | Text Generation Web UI LLM provider |  | `[{"where": "template", "at": "server/.env.example:86", "how": "literal"}, {"where": "template", "at": "docker/.env.example:80", "how": "literal"}]` |
| TEXT_GEN_WEB_UI_MODEL_TOKEN_LIMIT | Context window, in tokens, of the model of the Text Generation Web UI LLM provider. | no | anything-llm-server | starts | server/models/systemSettings.js:988 | no | Text Generation Web UI LLM provider | server/utils/AiProviders/textGenWebUI/index.js:59 |  |
| TOGETHER_AI_API_KEY | Credential of the Together AI LLM provider. | yes | anything-llm-server | starts | server/models/systemSettings.js:954 | no | Together AI LLM provider |  | `[{"where": "template", "at": "server/.env.example:50", "how": "literal"}, {"where": "template", "at": "docker/.env.example:53", "how": "literal"}]` |
| TOGETHER_AI_MAX_TOKENS | Maximum number of tokens the Together AI LLM provider may generate in one answer. | no | anything-llm-server | starts | server/models/systemSettings.js:956 | no | Together AI LLM provider |  | `[{"where": "template", "at": "server/.env.example:52", "how": "literal"}, {"where": "template", "at": "docker/.env.example:55", "how": "literal"}]` |
| TOGETHER_AI_MODEL_PREF | Model the Together AI LLM provider uses. | no | anything-llm-server | starts | server/endpoints/utils.js:164 | no | Together AI LLM provider |  | `[{"where": "template", "at": "server/.env.example:51", "how": "literal"}, {"where": "template", "at": "docker/.env.example:54", "how": "literal"}]` |
| TOOL_CALL_APPROVAL_TIMEOUT_MS | Time in milliseconds an agent waits for the approval of a tool call. | no | anything-llm-server | starts | server/utils/agents/aibitat/plugins/websocket.js:50 | no | agent tool-call approval |  |  |
| TTS_ELEVEN_LABS_KEY | Credential of the ElevenLabs text-to-speech. | yes | anything-llm-server | starts | server/models/systemSettings.js:571 | no | ElevenLabs text-to-speech |  | `[{"where": "template", "at": "server/.env.example:386", "how": "empty"}, {"where": "template", "at": "docker/.env.example:393", "how": "empty"}]` |
| TTS_ELEVEN_LABS_VOICE_MODEL | Voice the ElevenLabs text-to-speech uses. | no | anything-llm-server | starts | server/models/systemSettings.js:572 | no | ElevenLabs text-to-speech | server/utils/TextToSpeech/elevenLabs/index.js:14 | `[{"where": "template", "at": "server/.env.example:387", "how": "literal"}, {"where": "template", "at": "docker/.env.example:394", "how": "literal"}]` |
| TTS_KOKORO_ENDPOINT | Endpoint of the Kokoro text-to-speech. | no | anything-llm-server | starts | server/models/systemSettings.js:583 | no | Kokoro text-to-speech |  | `[{"where": "template", "at": "server/.env.example:397", "how": "literal"}, {"where": "template", "at": "docker/.env.example:398", "how": "literal"}]` |
| TTS_KOKORO_KEY | Credential of the Kokoro text-to-speech. | yes | anything-llm-server | starts | server/models/systemSettings.js:584 | no | Kokoro text-to-speech |  | `[{"where": "template", "at": "server/.env.example:398", "how": "empty"}, {"where": "template", "at": "docker/.env.example:399", "how": "empty"}]` |
| TTS_KOKORO_VOICE_MODEL | Voice the Kokoro text-to-speech uses. | no | anything-llm-server | starts | server/models/systemSettings.js:585 | no | Kokoro text-to-speech | server/utils/TextToSpeech/kokoro/index.js:17 | `[{"where": "template", "at": "server/.env.example:399", "how": "literal"}, {"where": "template", "at": "docker/.env.example:400", "how": "literal"}]` |
| TTS_OPEN_AI_COMPATIBLE_ENDPOINT | Endpoint of the OpenAI-compatible text-to-speech. | no | anything-llm-server | starts | server/models/systemSettings.js:581 | no | OpenAI-compatible text-to-speech |  | `[{"where": "template", "at": "server/.env.example:393", "how": "literal"}, {"where": "template", "at": "docker/.env.example:390", "how": "literal"}]` |
| TTS_OPEN_AI_COMPATIBLE_KEY | Credential of the OpenAI-compatible text-to-speech. | yes | anything-llm-server | starts | server/models/systemSettings.js:577 | no | OpenAI-compatible text-to-speech |  | `[{"where": "template", "at": "server/.env.example:390", "how": "literal"}, {"where": "template", "at": "docker/.env.example:387", "how": "literal"}]` |
| TTS_OPEN_AI_COMPATIBLE_MODEL | Model the OpenAI-compatible text-to-speech uses. | no | anything-llm-server | starts | server/models/systemSettings.js:578 | no | OpenAI-compatible text-to-speech | server/utils/TextToSpeech/openAiGeneric/index.js:25 | `[{"where": "template", "at": "server/.env.example:391", "how": "literal"}, {"where": "template", "at": "docker/.env.example:388", "how": "literal"}]` |
| TTS_OPEN_AI_COMPATIBLE_VOICE_MODEL | Voice the OpenAI-compatible text-to-speech uses. | no | anything-llm-server | starts | server/models/systemSettings.js:580 | no | OpenAI-compatible text-to-speech | server/utils/TextToSpeech/openAiGeneric/index.js:26 | `[{"where": "template", "at": "server/.env.example:392", "how": "literal"}, {"where": "template", "at": "docker/.env.example:389", "how": "literal"}]` |
| TTS_OPEN_AI_KEY | Credential of the OpenAI text-to-speech. | yes | anything-llm-server | starts | server/models/systemSettings.js:567 | no | OpenAI text-to-speech |  | `[{"where": "template", "at": "server/.env.example:382", "how": "literal"}, {"where": "template", "at": "docker/.env.example:383", "how": "literal"}]` |
| TTS_OPEN_AI_VOICE_MODEL | Voice the OpenAI text-to-speech uses. | no | anything-llm-server | starts | server/models/systemSettings.js:568 | no | OpenAI text-to-speech | server/utils/TextToSpeech/openAi/index.js:9 | `[{"where": "template", "at": "server/.env.example:383", "how": "literal"}, {"where": "template", "at": "docker/.env.example:384", "how": "literal"}]` |
| TTS_PIPER_VOICE_MODEL | Voice the Piper text-to-speech uses. | no | anything-llm-server | starts | server/models/systemSettings.js:575 | no | Piper text-to-speech | server/models/systemSettings.js:575 |  |
| TTS_PROVIDER | Selects the text-to-speech provider; native by default. | no | anything-llm-server | starts | server/endpoints/api/openai/index.js:152 | no |  | server/endpoints/api/openai/index.js:152 | `[{"where": "template", "at": "server/.env.example:379", "how": "literal"}, {"where": "template", "at": "docker/.env.example:380", "how": "literal"}]` |
| UID | User id of the container user; 1000 by default. | no |  | starts | docker/docker-compose.yml:14, docker/docker-compose.yml:23 | no |  | docker/docker-compose.yml:14 | `[{"where": "template", "at": "docker/.env.example:3", "how": "literal"}, {"where": "deployment", "at": "cloud-deployments/helm/charts/anythingllm/values.yaml:121", "how": "literal"}]` |
| VECTOR_DB | Selects the vector database; lancedb by default. | no | anything-llm-server | starts | server/endpoints/api/openai/index.js:151 | no |  | server/endpoints/api/openai/index.js:151 | `[{"where": "template", "at": "server/.env.example:307", "how": "literal"}, {"where": "template", "at": "docker/.env.example:308", "how": "literal"}]` |
| VERTEX_AI_LLM_API_KEY | Credential of the Google Vertex AI LLM provider. | yes | anything-llm-server | starts | server/models/systemSettings.js:1094 | no | Google Vertex AI LLM provider |  | `[{"where": "template", "at": "server/.env.example:131", "how": "literal"}, {"where": "template", "at": "docker/.env.example:125", "how": "literal"}]` |
| VERTEX_AI_LLM_MAX_TOKENS | Maximum number of tokens the Google Vertex AI LLM provider may generate in one answer. | no | anything-llm-server | starts | server/utils/agents/aibitat/providers/vertex.js:36 | no | Google Vertex AI LLM provider |  |  |
| VERTEX_AI_LLM_MODEL_PREF | Model the Google Vertex AI LLM provider uses. | no | anything-llm-server | starts | server/endpoints/utils.js:258 | no | Google Vertex AI LLM provider | server/utils/agents/index.js:414 | `[{"where": "template", "at": "server/.env.example:134", "how": "literal"}, {"where": "template", "at": "docker/.env.example:128", "how": "literal"}]` |
| VERTEX_AI_LLM_MODEL_TOKEN_LIMIT | Context window, in tokens, of the model of the Google Vertex AI LLM provider. | no | anything-llm-server | starts | server/models/systemSettings.js:1098 | no | Google Vertex AI LLM provider |  | `[{"where": "template", "at": "server/.env.example:135", "how": "literal"}, {"where": "template", "at": "docker/.env.example:129", "how": "literal"}]` |
| VERTEX_AI_LLM_PROJECT_ID | Project id of the Google Vertex AI LLM provider. | no | anything-llm-server | starts | server/models/systemSettings.js:1095 | no | Google Vertex AI LLM provider |  | `[{"where": "template", "at": "server/.env.example:132", "how": "literal"}, {"where": "template", "at": "docker/.env.example:126", "how": "literal"}]` |
| VERTEX_AI_LLM_REGION | Region of the Google Vertex AI LLM provider. | no | anything-llm-server | starts | server/models/systemSettings.js:1096 | no | Google Vertex AI LLM provider | server/utils/AiProviders/vertex/index.js:62 | `[{"where": "template", "at": "server/.env.example:133", "how": "literal"}, {"where": "template", "at": "docker/.env.example:127", "how": "literal"}]` |
| VITE_API_BASE | Base URL of the API the frontend calls; /api by default. | no | anything-llm-frontend | starts, builds | frontend/src/utils/constants.js:1 | no |  | frontend/src/utils/constants.js:1 | `[{"where": "template", "at": "frontend/.env.example:1", "how": "literal"}]` |
| VOYAGEAI_API_KEY | Credential of the Voyage AI embedding engine. | yes | anything-llm-server | starts | server/models/systemSettings.js:501 | no | Voyage AI embedding engine |  | `[{"where": "template", "at": "server/.env.example:244", "how": "empty"}, {"where": "template", "at": "docker/.env.example:245", "how": "empty"}]` |
| WEAVIATE_API_KEY | Credential of the Weaviate vector database. | yes | anything-llm-server | starts | server/models/systemSettings.js:872 | no | Weaviate vector database |  | `[{"where": "template", "at": "server/.env.example:339", "how": "empty"}, {"where": "template", "at": "docker/.env.example:335", "how": "empty"}]` |
| WEAVIATE_DEPLOYMENT | Deployment mode of the Weaviate server. | no | anything-llm-server | starts | server/models/systemSettings.js:873 | no | Weaviate vector database |  | `[{"where": "template", "at": "server/.env.example:340", "how": "literal"}, {"where": "template", "at": "docker/.env.example:336", "how": "literal"}]` |
| WEAVIATE_ENDPOINT | Endpoint of the Weaviate vector database. | no | anything-llm-server | starts | server/models/systemSettings.js:871 | no | Weaviate vector database |  | `[{"where": "template", "at": "server/.env.example:338", "how": "literal"}, {"where": "template", "at": "docker/.env.example:334", "how": "literal"}]` |
| WEAVIATE_GRPC_HOST | Host of the Weaviate gRPC endpoint. | no | anything-llm-server | starts | server/models/systemSettings.js:874 | no | Weaviate vector database |  | `[{"where": "template", "at": "server/.env.example:341", "how": "empty"}, {"where": "template", "at": "docker/.env.example:337", "how": "empty"}]` |
| WEAVIATE_GRPC_PORT | Port of the Weaviate gRPC endpoint. | no | anything-llm-server | starts | server/models/systemSettings.js:875 | no | Weaviate vector database |  | `[{"where": "template", "at": "server/.env.example:342", "how": "literal"}, {"where": "template", "at": "docker/.env.example:338", "how": "literal"}]` |
| WHISPER_GENERIC_OPEN_AI_API_KEY | Credential of the OpenAI-compatible Whisper speech-to-text. | yes | anything-llm-server | starts | server/models/systemSettings.js:559 | no | OpenAI-compatible Whisper speech-to-text |  | `[{"where": "template", "at": "server/.env.example:373", "how": "literal"}, {"where": "template", "at": "docker/.env.example:374", "how": "literal"}]` |
| WHISPER_GENERIC_OPEN_AI_BASE_URL | Base URL of the OpenAI-compatible Whisper speech-to-text. | no | anything-llm-server | starts | server/models/systemSettings.js:558 | no | OpenAI-compatible Whisper speech-to-text |  | `[{"where": "template", "at": "server/.env.example:372", "how": "literal"}, {"where": "template", "at": "docker/.env.example:373", "how": "literal"}]` |
| WHISPER_GENERIC_OPEN_AI_MODEL | Model the OpenAI-compatible Whisper speech-to-text uses. | no | anything-llm-server | starts | server/models/systemSettings.js:560 | no | OpenAI-compatible Whisper speech-to-text |  | `[{"where": "template", "at": "server/.env.example:374", "how": "literal"}, {"where": "template", "at": "docker/.env.example:375", "how": "literal"}]` |
| WHISPER_MODEL_PREF | Model of the local Whisper speech-to-text; Xenova/whisper-small by default. | no | anything-llm-server | starts | server/models/systemSettings.js:557 | no | Whisper speech-to-text | server/models/systemSettings.js:557 |  |
| WHISPER_PROVIDER | Selects the Whisper provider; local by default. | no | anything-llm-server | starts | server/models/systemSettings.js:555 | no |  | server/models/systemSettings.js:555 | `[{"where": "template", "at": "server/.env.example:364", "how": "literal"}, {"where": "template", "at": "docker/.env.example:365", "how": "literal"}]` |
| WORKSPACE_DELETION_PROTECTION | When present at all, the routes that delete a workspace answer 403. | no | anything-llm-server | starts | server/utils/middleware/workspaceDeletionProtection.js:9 | no | workspace deletion protection |  | `[{"where": "template", "at": "server/.env.example:522", "how": "literal"}, {"where": "template", "at": "docker/.env.example:524", "how": "literal"}]` |
| XAI_LLM_API_KEY | Credential of the xAI LLM provider. | yes | anything-llm-server | starts | server/models/systemSettings.js:1034 | no | xAI LLM provider |  | `[{"where": "template", "at": "server/.env.example:142", "how": "literal"}, {"where": "template", "at": "docker/.env.example:140", "how": "literal"}]` |
| XAI_LLM_MODEL_PREF | Model the xAI LLM provider uses. | no | anything-llm-server | starts | server/endpoints/utils.js:207 | no | xAI LLM provider | server/utils/AiProviders/xai/index.js:26 | `[{"where": "template", "at": "server/.env.example:143", "how": "literal"}, {"where": "template", "at": "docker/.env.example:141", "how": "literal"}]` |
| ZAI_API_KEY | Credential of the Z.ai LLM provider. | yes | anything-llm-server | starts | server/models/systemSettings.js:1052 | no | Z.ai LLM provider |  | `[{"where": "template", "at": "server/.env.example:146", "how": "literal"}, {"where": "template", "at": "docker/.env.example:144", "how": "literal"}]` |
| ZAI_MODEL_PREF | Model the Z.ai LLM provider uses. | no | anything-llm-server | starts | server/endpoints/utils.js:225 | no | Z.ai LLM provider | server/utils/AiProviders/zai/index.js:24 | `[{"where": "template", "at": "server/.env.example:147", "how": "literal"}, {"where": "template", "at": "docker/.env.example:145", "how": "literal"}]` |
| ZILLIZ_API_TOKEN | Credential of the Zilliz vector database. | yes | anything-llm-server | starts | server/models/systemSettings.js:888 | no | Zilliz vector database |  | `[{"where": "template", "at": "server/.env.example:358", "how": "literal"}, {"where": "template", "at": "docker/.env.example:354", "how": "literal"}]` |
| ZILLIZ_ENDPOINT | Endpoint of the Zilliz vector database. | no | anything-llm-server | starts | server/models/systemSettings.js:887 | no | Zilliz vector database |  | `[{"where": "template", "at": "server/.env.example:357", "how": "literal"}, {"where": "template", "at": "docker/.env.example:353", "how": "literal"}]` |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| anything-llm-server | Web app | form | System.requestToken(data) | Single-user mode: one password form, shown only when both AUTH_TOKEN and JWT_SECRET are set; a fresh install opens without any login (PrivateRoute/index.jsx:35, validatedRequest.js:15-18), and the server passes every request in development. | frontend/src/components/Modals/Password/SingleUserAuth.jsx:34 | server/endpoints/system.js:322 | `{"from": "registration", "env": ["AUTH_TOKEN", "JWT_SECRET"], "at": "server/utils/helpers/updateENV.js:636"}` | User sign-in, yarn dev, yarn start |
| anything-llm-server | Web app | form | System.requestToken(data) | Multi-user mode: username and password form; the first administrator is created when multi-user mode is enabled, the others by invitation. | frontend/src/components/Modals/Password/MultiUserAuth.jsx:200 | server/endpoints/system.js:244 | `{"from": "registration", "env": [], "at": "server/endpoints/system.js:679"}` | User sign-in, Administrator user, invite and API key provisioning |
| anything-llm-server | Web app | token | simpleSSOLogin | Temporary auth token passed in the query string of the login URL; it exists only in multi-user mode with SIMPLE_SSO_ENABLED set. | frontend/src/pages/Login/SSO/simple.jsx:23 | server/endpoints/system.js:361 | `{"from": "none", "env": [], "at": "server/utils/middleware/simpleSSOEnabled.js:12"}` | Simple SSO sign-in |
| anything-llm-server |  | api key | request.header("Authorization") | Developer API: a bearer API key an administrator generates in the settings. | server/utils/middleware/validApiKey.js:8 | server/utils/middleware/validApiKey.js:17 | `{"from": "registration", "env": [], "at": "server/endpoints/system.js:1074"}` | OpenAI-compatible developer API chat, External connector document ingestion |
| anything-llm-server |  | api key | validBrowserExtensionApiKey | Browser extension: a bearer key created by the pairing step in the settings. | server/utils/middleware/validBrowserExtensionApiKey.js:8 | server/utils/middleware/validBrowserExtensionApiKey.js:21 | `{"from": "registration", "env": [], "at": "server/models/browserExtensionApiKey.js:22"}` | Browser extension and mobile pairing |
| anything-llm-server |  | token | request.header("Authorization") | Mobile app: a temporary registration token, consumed on first use, that an administrator creates in the settings. | server/endpoints/mobile/middleware/index.js:54 | server/endpoints/mobile/middleware/index.js:61 | `{"from": "registration", "env": [], "at": "server/endpoints/mobile/middleware/index.js:61"}` | Browser extension and mobile pairing |
| anything-llm-document-collector |  | token | request.header("X-Integrity") | The server signs each request to the collector with the RSA-SHA256 private key it generates at boot (server/utils/comKey/index.js:73); the collector verifies the X-Integrity header with the public key and skips the check when NODE_ENV is development. | collector/middleware/verifyIntegrity.js:14 | collector/middleware/verifyIntegrity.js:20 | `{"from": "none", "env": [], "at": "collector/middleware/verifyIntegrity.js:7"}` | Document upload and collector parsing |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Top-level documentation folders images/ and locales/ and root markdown/dot files | Documentation assets, translated READMEs, and repo metadata with no runtime role |
| Submodules embed/ and browser-extension/ source code | Tracked as Git submodules pointing to separate Mintplex-Labs repositories and absent in a shallow/non-recursive checkout; represented as unseen nodes |
| 39 pluggable LLM provider adapters, 9 optional vector databases besides LanceDB, 14 embedding engines, the TTS/STT providers, the agent web-search engines, and the SQL agent database connectors | Modeled via representative external service nodes (Openai, Anthropic, Ollama, Pinecone, Postgres, LanceDB, SQLite) rather than 90+ separate optional provider nodes; full provider catalog is listed in graph.json externals |
| External data connectors GitLab, Gitea, Paperless-ngx, DrupalWiki, and Obsidian Vault | Follow the identical Collector HTTP client -> Data connector routes pattern shown with GitHub, Confluence, and YouTube |
| extras/translator/index.mjs and extras/support/announcements/ | Maintainer-only i18n translation helper script and static in-app announcement JSON/image assets, not part of the core runtime services |
| server/utils/agents/aibitat/example/ | Standalone developer example scripts explicitly excluded from Docker image release triggers in .github/workflows/build-and-push-image.yaml:27 |

### Of the graph

| what | class |
| --- | --- |
| About 317 Express routes in server/endpoints/** (routes lists only those a caller of the repository reaches) are registered on apiRouter mounted at /api in server/index.js:98, so full paths span two lines | prefix_elsewhere |
| Developer API routes (/api/v1/*), public embed routes (/api/embed/:embedId/*), browser extension ingestion routes (/api/browser-extension/*), and mobile device routes (/api/mobile/*) are called by external clients, mobile apps, or absent Git submodules (embed/, browser-extension/) | no_caller_in_repository |
| Server-to-collector extension calls route dynamically through CollectorApi.forwardExtensionRequest at server/utils/collectorApi/index.js:265 | dynamic_url |
| The environment variables span 39 LLM provider adapters (server/utils/AiProviders), 10 vector databases (LanceDB and 9 optional ones), 14 embedding engines, the TTS/STT providers and the agent web-search engines; config lists the core runtime keys while commands.json lists every variable the code or a deployment file reads, 308 in all | dynamic_dispatch |
| AI provider, embedding engine, vector DB, TTS/STT, and agent skill selections resolve dynamically at runtime from process.env and system_settings | dynamic_dispatch |
| Frontend UI action controls across 489 JSX files are not enumerated in entry_points.action; all 47 React Router pages and 241 joined route callers are captured | not_enumerated |
| Git submodules embed/ (a3a2fea57cfc753698110dd0973a607e3209f634) and browser-extension/ (385d36c0807221e6674d1325ef06505746c49ceb) are absent in this checkout; only prebuilt embed widget bundles exist in frontend/public/embed/ | submodule_absent |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| anything-llm-frontend | The frontend has no test files and no test script. | frontend/package.json declares no test script and the repository has no test file under frontend/. | no_tests |
| anything-llm-frontend | The Web app has no UI tests. | No Playwright, Cypress or similar runner is configured in the repository. | no_ui_tests |
| cloud-deployments/digitalocean/terraform | The Terraform module has no tests. | The folder holds main.tf, outputs.tf, user_data.tp1 and DEPLOY.md only. | no_tests |
| anything-llm | The root module has no debug command of its own. | The VS Code configurations start the server, the collector and the frontend one by one, which are entries of their own modules. | no_debug |
| anythingllm | The Helm chart has no debug command. | A chart is installed, not run under a debugger. | no_debug |
| cloud-deployments/digitalocean/terraform | The Terraform module has no debug command. | Nothing in the folder declares one. | no_debug |
| anything-llm-frontend | No file names the port of yarn preview. | frontend/vite.config.js sets only the dev server port; vite preview uses its own default. | port_not_declared |
| anything-llm | Root scripts and workflows that are none of the five kinds: lint, lint:ci, translations:verify, translations:normalize, translations:prune, translations:create, and the workflows check-package-versions (node verifyPackageVersions.mjs), check-translations (node verifyTranslations.mjs), build-and-push-image, build-and-push-image-semver and build-qa-tag, cleanup-qa-tag (deletes QA image tags from GHCR) and sponsors (regenerates the sponsors README). | Lint, translation checks and image releases are not tests, starts, builds, prepares or debug. | other_kind |
| anything-llm-server | yarn lint and yarn lint:check of the server (server/package.json:15-16). | Linting is none of the five kinds. | other_kind |
| anything-llm-frontend | yarn lint and yarn lint:check of the frontend (frontend/package.json:10-11). | Linting is none of the five kinds. | other_kind |
| anything-llm-document-collector | yarn lint and yarn lint:check of the collector (collector/package.json:15-16). | Linting is none of the five kinds. | other_kind |
| cloud-deployments/digitalocean/terraform | terraform plan (DEPLOY.md:22) and terraform destroy (DEPLOY.md:31). | Reviewing and deleting infrastructure are none of the five kinds. | other_kind |
| anything-llm | The image build of the release workflows uses docker/build-push-action with file ./docker/Dockerfile and platforms linux/amd64,linux/arm64 (build-and-push-image.yaml:91-95). | The action carries no command words, so it cannot be written as an argv; docker compose build is the nearest declared build. | not_established |
| anything-llm | The HEALTHCHECK of the Dockerfile (lines 181-182) runs docker/docker-healthcheck.sh, which curls /api/ping on SERVER_PORT. | A health check is none of the five kinds. | not_established |
| anything-llm | cloud-deployments/aws, gcp, huggingface-spaces, k8 and openshift hold manifests and templates that are not modules of the graph. | They were not modelled as commands. | not_established |
| anything-llm | cloud-deployments/k8/manifest.yaml:158 writes a literal value for JWT_SECRET (named at line 157). | The value line is neither a template reference nor empty; AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY (lines 152 and 154) take references and are not literals. The value was not printed. | secret_in_source |
| cloud-deployments/digitalocean/terraform | cloud-deployments/digitalocean/terraform/main.tf:14 writes a literal value for the DigitalOcean provider token. | The line is neither a variable reference nor empty; DEPLOY.md:18 tells the person to replace it with their own token. The value was not printed. | secret_in_source |
| anything-llm-server | No account can be had without a person: multi-user mode has no seeded user (the first administrator is created in the UI when multi-user mode is enabled, system.js:666-679) and single-user mode needs a person to set AUTH_TOKEN and JWT_SECRET. | server/prisma/seed.js writes system settings only; no fixture or script creates a user. | no_test_account |
| anything-llm | .vscode/tasks.json runs cd collector/ && yarn dev, cd server/ && yarn dev and the frontend equivalent as VS Code tasks. | They repeat the package scripts already written as entries. | not_established |
| anything-llm-server | A chat answer needs an LLM provider chosen by LLM_PROVIDER; hosted providers need an account and a key, local ones (Ollama, LM Studio) need a running service. | server/endpoints/api/openai/index.js:63 reads LLM_PROVIDER and each provider reads its own variables. | external_account_required |
| anything-llm | The embed widget and the browser extension are git submodules whose content is not in the checkout. | .gitmodules names them; their commands cannot be read here. | outside_repository |
