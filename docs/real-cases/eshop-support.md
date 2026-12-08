# eShopSupport (`eshop-support`)

Written by `python tests/references/case_pages.py` from the references in `examples/eshop-support/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/dotnet/eShopSupport |
| commit | 1a772ff84f750167c020fc8b678b7433290ba783 |
| licence | MIT |
| why | Multi-language .NET 8 Aspire AI customer-support application combining an AppHost orchestrator, ASP.NET Core Minimal API backend, two Blazor web UIs (CustomerWebUI SSR and StaffWebUI Interactive Server), Duende IdentityServer, a FastAPI/PyTorch PythonInference service, offline data generation/ingestion/evaluation CLIs, and Playwright E2E and AI evaluation test suites. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 69 |
| flows | 23 |
| flow steps | 151 |
| modules | 12 |
| entry points | 63 |
| routes joined to callers | 21 |
| external calls | 19 |
| stores | 11 |
| declared commands | 28 |
| proposed commands | 0 |
| environment variables | 25 |
| of which secret | 6 |
| logins | 5 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode | routes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| eShopSupport | altro |  |  |  | AI-assisted e-commerce customer support system orchestrated with .NET Aspire, combining a C# Minimal API backend, Customer and Staff Blazor web UIs, Duende IdentityServer, a Python FastAPI inference service, offline seed data pipelines, and E2E/evaluation test suites. | src, seeddata, test, eShopSupport.sln, Directory.Build.props, Directory.Packages.props, nuget.config, .config/dotnet-tools.json | `[{"at": "eShopSupport.sln:8", "has": "src\\Backend\\Backend.csproj"}, {"at": "src/AppHost/Program.cs:5", "has": "DistributedApplication.CreateBuilder(args)"}]` |  |  |  |  |  |  |
| Customer | attore | external |  |  | Authenticated e-commerce customer creating, viewing, replying to, and closing their own support requests. |  | `[{"at": "src/CustomerWebUI/Components/Pages/Support/TicketCreate.razor:14", "has": "FormName=\"support\""}, {"at": "src/IdentityServer/Pages/TestUsers.cs:31", "has": "Username = \"alice\""}]` | src/CustomerWebUI/Components/Pages/Support/TicketCreate.razor:14, src/IdentityServer/Pages/TestUsers.cs:31 |  |  |  |  |  |
| Support agent | attore | external |  |  | Customer support staff member with the staff role triaging tickets, editing metadata, replying to customers, and consulting the AI assistant and product manuals. |  | `[{"at": "src/StaffWebUI/Components/Pages/Tickets/Tickets.razor:11", "has": "<Title>Tickets</Title>"}, {"at": "src/IdentityServer/Pages/TestUsers.cs:58", "has": "new Claim(JwtClaimTypes.Role, \"staff\")"}]` | src/StaffWebUI/Components/Pages/Tickets/Tickets.razor:1, src/IdentityServer/Pages/TestUsers.cs:58 |  |  |  |  |  |
| Developer | attore | external |  |  | Developer running the Aspire local stack, generating or ingesting synthetic seed data, and executing E2E and AI evaluation suites. |  | `[{"at": "README.md:80", "has": "dotnet run --project src/AppHost"}, {"at": "src/DataIngestor/Program.cs:26", "has": "Usage: DataIngestor [path_to_generated_data]"}]` | README.md:80, src/DataIngestor/Program.cs:26, src/Evaluator/Program.cs:29 |  |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser rendering the Customer Web UI, Staff Web UI, Identity Server Razor Pages, PDF.js manual viewer, and Aspire Dashboard. |  | `[{"at": "src/CustomerWebUI/Properties/launchSettings.json:7", "has": "\"launchBrowser\": true"}, {"at": "src/StaffWebUI/Properties/launchSettings.json:7", "has": "\"launchBrowser\": true"}]` | src/CustomerWebUI/Properties/launchSettings.json:7, src/StaffWebUI/Properties/launchSettings.json:7, src/AppHost/Properties/launchSettings.json:7 |  |  |  |  |  |
| Developer workstation | dispositivo | external |  |  | Local host machine running .NET 8 processes, Python 3.12 Uvicorn inference (with CUDA GPU), and Docker Desktop. |  | `[{"at": "README.md:30", "has": "A device with an Nvidia GPU"}, {"at": "src/PythonInference/routers/classifier.py:6", "has": "device='cuda'"}]` | README.md:30, README.md:80 |  |  |  |  |  |
| Docker | altro | external |  |  | Local Docker container engine running PostgreSQL, Qdrant, Redis, Azurite, and Ollama containers provisioned by Aspire AppHost. |  | `[{"at": "src/AppHost/Ollama/OllamaResourceExtensions.cs:27", "has": ".WithImage(\"ollama/ollama\", tag: \"0.6.5\")"}, {"at": "README.md:32", "has": "Install & start Docker Desktop"}]` | src/AppHost/Program.cs:13, src/AppHost/Ollama/OllamaResourceExtensions.cs:27, README.md:32 | docker | provider | local container runtime hosting Aspire infrastructure containers | container orchestration managed by .NET Aspire AppHost |  |
| Postgres | database | external |  | Docker | PostgreSQL database server provisioned by Aspire as eshopsupport-postgres hosting backenddb. |  | `[{"at": "src/AppHost/Program.cs:13", "has": ".AddPostgres(\"eshopsupport-postgres\", password: dbPassword)"}, {"at": "src/Backend/Program.cs:16", "has": "builder.AddNpgsqlDbContext<AppDbContext>(\"backenddb\")"}]` | src/AppHost/Program.cs:13, src/Backend/Program.cs:16 | postgresql | provider | relational database server for support tickets, messages, customers, and catalog | Npgsql TCP wire protocol via Entity Framework Core |  |
| Qdrant | database | external |  | Docker | Qdrant vector database container provisioned by Aspire as vector-db holding products and manuals collections. |  | `[{"at": "src/AppHost/Program.cs:18", "has": ".AddQdrant(\"vector-db\")"}, {"at": "src/Backend/Services/ProductManualSemanticSearch.cs:29", "has": "collections/{ManualCollectionName}/points/search"}]` | src/AppHost/Program.cs:18, src/Backend/Services/ProductManualSemanticSearch.cs:29 | qdrant | provider | vector database for semantic search over product names and manual chunks | HTTP REST API with api-key header and Semantic Kernel QdrantMemoryStore |  |
| Redis | coda | external |  | Docker | Redis server container provisioned by Aspire for pub/sub notifications on ticket:* channels. |  | `[{"at": "src/AppHost/Program.cs:49", "has": "builder.AddRedis(\"redis\")"}, {"at": "src/Backend/Api/TicketApi.cs:150", "has": "redisConnection.GetSubscriber().PublishAsync"}]` | src/AppHost/Program.cs:49, src/Backend/Api/TicketApi.cs:150, src/StaffWebUI/Components/Pages/RedisSubscribingComponent.cs:43 | redis | provider | pub/sub broker broadcasting ticket update notifications to staff UI circuits | StackExchange.Redis pub/sub protocol |  |
| Azure Blob Storage | servizio o API | external |  | Docker | Azure Blob Storage service (running locally in the Azurite emulator in Development) storing product manual PDFs under the manuals container. |  | `[{"at": "src/AppHost/Program.cs:44", "has": "storage.AddBlobs(\"eshopsupport-blobs\")"}, {"at": "src/Backend/Api/CatalogApi.cs:72", "has": "GetBlobContainerClient(\"manuals\")"}]` | src/AppHost/Program.cs:32, src/Backend/Api/CatalogApi.cs:72 | azure.blobstorage | provider | object storage for product manual PDF files (emulated locally by Azurite) | Azure Blob Storage REST API via Azure.Storage.Blobs SDK |  |
| Ollama | servizio o API | external |  | Docker | Local Ollama LLM server container (ollama/ollama:0.6.5) serving llama3.1 for tool-enabled assistant chat and ticket summarization. |  | `[{"at": "src/AppHost/Program.cs:27", "has": "builder.AddOllama(\"chatcompletion\")"}, {"at": "src/ServiceDefaults/Clients/ChatCompletion/ServiceCollectionChatClientExtensions.cs:42", "has": "new OllamaChatClient(uri, modelName, httpClient)"}]` | src/AppHost/Program.cs:27, src/AppHost/Ollama/OllamaResourceExtensions.cs:27, src/ServiceDefaults/Clients/ChatCompletion/ServiceCollectionChatClientExtensions.cs:42 | ollama | provider | default local LLM runtime for AI assistant chat and ticket summarization | HTTP API on port 11434 for model tags/pull and chat completion |  |
| OpenAI | servizio o API | external |  |  | Optional OpenAI API backend selectable via the chatcompletion connection string when no custom Azure endpoint is configured. |  | `[{"at": "src/ServiceDefaults/Clients/ChatCompletion/ServiceCollectionChatClientExtensions.cs:88", "has": "new OpenAIClient(apiKey)"}]` | src/ServiceDefaults/Clients/ChatCompletion/ServiceCollectionChatClientExtensions.cs:88, src/AppHost/Program.cs:29 | openai | provider | optional cloud LLM chat completion provider | HTTPS REST API via OpenAI .NET SDK |  |
| Azure OpenAI | servizio o API | external |  |  | Azure OpenAI service used optionally by Backend chat completion and directly by DataGenerator, Evaluator, and EvaluationTests. |  | `[{"at": "src/ServiceDefaults/Clients/ChatCompletion/ServiceCollectionChatClientExtensions.cs:89", "has": "new AzureOpenAIClient(endpoint, new ApiKeyCredential(apiKey))"}, {"at": "test/EvaluationTests/EvaluationTests.cs:31", "has": "new AzureOpenAIClient(new Uri(Settings.Current.Endpoint), new DefaultAzureCredential())"}]` | src/ServiceDefaults/Clients/ChatCompletion/ServiceCollectionChatClientExtensions.cs:89, seeddata/DataGenerator/ChatCompletionServiceExtensions.cs:29, src/Evaluator/Program.cs:205, test/EvaluationTests/EvaluationTests.cs:31 | azure.openai | provider | cloud LLM provider for optional chat completion, synthetic data generation, and answer evaluation | HTTPS REST API via Azure.AI.OpenAI SDK with API key or DefaultAzureCredential |  |
| Hugging Face | servizio o API | external |  |  | Hugging Face model repository from which PythonInference downloads cross-encoder/nli-MiniLM2-L6-H768 and sentence-transformers/all-MiniLM-L6-v2. |  | `[{"at": "src/PythonInference/routers/classifier.py:6", "has": "model='cross-encoder/nli-MiniLM2-L6-H768'"}, {"at": "src/PythonInference/routers/embedder.py:6", "has": "SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')"}]` | src/PythonInference/routers/classifier.py:6, src/PythonInference/routers/embedder.py:6 | huggingface | provider | model hub supplying zero-shot classification and sentence embedding weights | HTTPS model download on PythonInference startup via transformers and sentence-transformers |  |
| Aspire AppHost | applicazione |  | eShopSupport | Developer workstation | .NET Aspire distributed application host wiring PostgreSQL, Qdrant, Redis, Azurite/Azure Storage, Ollama, PythonInference, IdentityServer, Backend, StaffWebUI, and CustomerWebUI. | src/AppHost | `[{"at": "src/AppHost/AppHost.csproj:8", "has": "<IsAspireHost>true</IsAspireHost>"}, {"at": "src/AppHost/Program.cs:82", "has": "builder.Build().Run()"}]` |  |  |  |  |  |  |
| Backend API | servizio o API |  | eShopSupport | Developer workstation | ASP.NET Core 8 Minimal API service implementing ticket workflows, messaging, product/category/manual catalog lookup, AI assistant streaming chat, background summarization, and startup data seeding. | src/Backend | `[{"at": "src/Backend/Program.cs:52", "has": "app.MapAssistantApiEndpoints()"}, {"at": "src/Backend/Program.cs:57", "has": "app.Run()"}]` |  |  |  |  |  |  |
| Customer Web UI | applicazione |  | eShopSupport | Browser | ASP.NET Core 8 server-rendered Blazor web application for AdventureWorks customers to submit, track, reply to, and close support requests. | src/CustomerWebUI | `[{"at": "src/CustomerWebUI/Program.cs:16", "has": "builder.Services.AddRazorComponents()"}, {"at": "src/CustomerWebUI/Program.cs:63", "has": "app.MapRazorComponents<App>()"}]` |  |  |  |  |  |  |
| Staff Web UI | applicazione |  | eShopSupport | Browser | ASP.NET Core 8 Interactive Server Blazor and Fluent UI web application for support staff with real-time Redis updates, AI assistant sidebar, and PDF.js manual viewer. | src/StaffWebUI | `[{"at": "src/StaffWebUI/Program.cs:15", "has": "builder.Services.AddRazorComponents()"}, {"at": "src/StaffWebUI/Program.cs:18", "has": "builder.Services.AddFluentUIComponents()"}]` |  |  |  |  |  |  |
| Identity Server | autenticazione |  | eShopSupport | Developer workstation | Duende IdentityServer 7 OpenID Connect and OAuth 2.0 identity provider issuing tokens for CustomerWebUI, StaffWebUI, and dev/test tools. | src/IdentityServer | `[{"at": "src/IdentityServer/HostingExtensions.cs:11", "has": "builder.Services.AddIdentityServer"}, {"at": "src/IdentityServer/HostingExtensions.cs:40", "has": "app.UseIdentityServer()"}]` |  |  |  |  |  |  |
| Python Inference | servizio o API |  | eShopSupport | Developer workstation | Python FastAPI/Uvicorn microservice hosting local PyTorch/Transformers zero-shot classification and SentenceTransformers embedding models. | src/PythonInference | `[{"at": "src/PythonInference/main.py:4", "has": "app = FastAPI()"}, {"at": "src/AppHost/Program.cs:46", "has": "AddPythonUvicornApp(\"python-inference\""}]` |  |  |  |  |  |  |
| Service Defaults | altro |  | eShopSupport |  | Shared .NET Aspire class library providing OpenTelemetry, health checks, service discovery, resilience, typed HTTP clients, and the chat completion pipeline. | src/ServiceDefaults | `[{"at": "src/ServiceDefaults/ServiceDefaults.csproj:7", "has": "<IsAspireSharedProject>true</IsAspireSharedProject>"}, {"at": "src/ServiceDefaults/Extensions.cs:14", "has": "public static IHostApplicationBuilder AddServiceDefaults"}]` |  |  |  |  |  |  |
| Support database | database |  | eShopSupport | Postgres | EF Core relational database backenddb storing customers, tickets, messages, product categories, and products. | src/Backend/Data/AppDbContext.cs, src/Backend/Data/Customer.cs, src/Backend/Data/Ticket.cs, src/Backend/Data/Message.cs, src/Backend/Data/ProductCategory.cs, src/Backend/Data/Product.cs | `[{"at": "src/Backend/Data/AppDbContext.cs:8", "has": "public class AppDbContext : DbContext"}, {"at": "src/AppHost/Program.cs:15", "has": ".AddDatabase(\"backenddb\")"}]` |  |  |  |  |  |  |
| Vector store | database |  | eShopSupport | Qdrant | Qdrant vector database collections storing 384-dimensional local embeddings for product names and product manual paragraphs. | src/Backend/Services/ProductSemanticSearch.cs, src/Backend/Services/ProductManualSemanticSearch.cs, src/Backend/Data/ManualChunk.cs, src/ServiceDefaults/Clients/QdrantHttpClientExtensions.cs | `[{"at": "src/Backend/Program.cs:19", "has": "new QdrantMemoryStore("}, {"at": "src/Backend/Services/ProductManualSemanticSearch.cs:13", "has": "ManualCollectionName = \"manuals\""}]` |  |  |  |  |  |  |
| Manual blob container | filesystem |  | eShopSupport | Azure Blob Storage | Azure Blob Storage container named manuals holding PDF product manuals uploaded at startup and streamed to the staff manual viewer. | src/Backend/Api/CatalogApi.cs, src/Backend/Services/ProductManualSemanticSearch.cs, store:azure.blobstorage/manuals | `[{"at": "src/Backend/Services/ProductManualSemanticSearch.cs:59", "has": "GetBlobContainerClient(\"manuals\")"}, {"at": "src/Backend/Api/CatalogApi.cs:72", "has": "GetBlobContainerClient(\"manuals\")"}]` |  |  |  |  |  |  |
| Ticket update channel | coda |  | eShopSupport | Redis | Redis pub/sub channels named ticket:{ticketId} carrying ticket update notifications from Backend to StaffWebUI. | src/Backend/Api/TicketApi.cs, src/Backend/Services/TicketSummarizer.cs, src/StaffWebUI/Components/Pages/RedisSubscribingComponent.cs, store:redis/ticket:* | `[{"at": "src/Backend/Services/TicketSummarizer.cs:126", "has": "RedisChannel.Literal($\"ticket:{ticketId}\")"}, {"at": "src/StaffWebUI/Components/Pages/Tickets/Tickets.razor:68", "has": "RedisChannel.Pattern(\"ticket:*\")"}]` |  |  |  |  |  |  |
| Seed data files | filesystem |  | eShopSupport | Developer workstation | Pre-ingested JSON datasets and manual PDF archives under seeddata/dev and seeddata/test imported by Backend on first startup and read by evaluation tools. | seeddata/dev, seeddata/test | `[{"at": "src/AppHost/Program.cs:59", "has": "ImportInitialDataDir"}, {"at": "src/Backend/Data/AppDbContext.cs:52", "has": "customers.json"}]` |  |  |  |  |  |  |
| Data Generator | altro |  | eShopSupport | Developer workstation | Offline .NET console application calling Azure OpenAI and Markdown2Pdf to synthesize categories, products, manual PDFs, tickets, threads, summaries, and evaluation Q&A pairs. | seeddata/DataGenerator | `[{"at": "seeddata/DataGenerator/Program.cs:9", "has": "builder.AddOpenAIChatCompletion(\"chatcompletion\")"}, {"at": "seeddata/DataGenerator/Program.cs:25", "has": "new ManualPdfConverter(products, manuals)"}]` |  |  |  |  |  |  |
| Data Ingestor | altro |  | eShopSupport | Developer workstation | Offline .NET console tool parsing generated PDFs with PdfPig, chunking text, computing local embeddings, and writing seeddata/dev JSON files and manuals.zip. | src/DataIngestor | `[{"at": "src/DataIngestor/Program.cs:40", "has": "await new TicketIngestor().RunAsync"}, {"at": "src/DataIngestor/ManualIngestor.cs:30", "has": "PdfDocument.Open(file)"}]` |  |  |  |  |  |  |
| Assistant Evaluator | altro |  | eShopSupport | Developer workstation | Standalone .NET console tool benchmarking Backend /api/assistant/chat against dev evaluation questions and grading responses with Azure OpenAI. | src/Evaluator | `[{"at": "src/Evaluator/Program.cs:29", "has": "DevToolBackendClient.GetDevToolStaffBackendClientAsync"}, {"at": "src/Evaluator/Program.cs:154", "has": "backend.AssistantChatAsync"}]` |  |  |  |  |  |  |
| Test suites | altro |  | eShopSupport | Developer workstation | xUnit test projects covering Playwright browser E2E flows against Aspire AppHost and Microsoft.Extensions.AI.Evaluation quality assessments. | test/E2ETest, test/EvaluationTests | `[{"at": "test/E2ETest/E2ETest.csproj:10", "has": "<IsTestProject>true</IsTestProject>"}, {"at": "test/EvaluationTests/EvaluationTests.csproj:9", "has": "<IsTestProject>true</IsTestProject>"}]` |  |  |  |  |  |  |
| Aspire Dashboard | schermata |  | Aspire AppHost | Browser | Browser-based .NET Aspire dashboard displaying running resources, container/process logs, and OpenTelemetry traces and metrics. | src/AppHost/Properties/launchSettings.json, src/AppHost/Program.cs | `[{"at": "src/AppHost/Properties/launchSettings.json:8", "has": "https://localhost:17191;http://localhost:15202"}, {"at": "src/AppHost/Properties/launchSettings.json:12", "has": "DOTNET_DASHBOARD_OTLP_ENDPOINT_URL"}]` |  |  |  |  |  |  |
| Ollama model downloader | funzionalità |  | Aspire AppHost |  | Aspire lifecycle hook inspecting Ollama /api/tags after endpoint allocation and pulling missing models via /api/pull. | src/AppHost/Ollama/OllamaResourceExtensions.cs, src/AppHost/Ollama/OllamaResource.cs | `[{"at": "src/AppHost/Ollama/OllamaResourceExtensions.cs:98", "has": "{httpEndpoint.Url}/api/tags"}, {"at": "src/AppHost/Ollama/OllamaResourceExtensions.cs:142", "has": "{httpEndpoint.Url}/api/pull"}]` |  |  |  |  |  |  |
| Python Uvicorn host | funzionalità |  | Aspire AppHost |  | Custom Aspire executable resource launching PythonInference via python -m uvicorn main:app with UVICORN_PORT. | src/AppHost/Python/PythonUvicornAppResourceBuilderExtensions.cs | `[{"at": "src/AppHost/Python/PythonUvicornAppResourceBuilderExtensions.cs:8", "has": ".WithArgs(\"-m\", \"uvicorn\", \"main:app\")"}, {"at": "src/AppHost/Python/PythonUvicornAppResourceBuilderExtensions.cs:9", "has": "env: \"UVICORN_PORT\""}]` |  |  |  |  |  |  |
| Ticket API | servizio o API |  | Backend API |  | Minimal API endpoints for listing, inspecting, creating, classifying, updating, and closing customer and staff tickets. | src/Backend/Api/TicketApi.cs, src/Backend/HttpContextUserIdentityExtensions.cs | `[{"at": "src/Backend/Api/TicketApi.cs:17", "has": "app.MapPost(\"/tickets\", ListTicketsAsync)"}, {"at": "src/Backend/Api/TicketApi.cs:32", "has": "app.MapPost(\"/customer/tickets/create\", CreateTicketAsync)"}]` |  |  |  |  |  | POST /tickets, GET /tickets/{ticketId:int}, PUT /api/ticket/{ticketId:int}, GET /customer/tickets, GET /customer/tickets/{ticketId:int}, POST /customer/tickets/create, PUT /api/customer/ticket/{ticketId:int}/close |
| Ticket messaging API | servizio o API |  | Backend API |  | Minimal API endpoints appending customer or staff messages to a ticket and triggering background summarization. | src/Backend/Api/TicketMessagingApi.cs | `[{"at": "src/Backend/Api/TicketMessagingApi.cs:12", "has": "app.MapPost(\"/api/ticket/{ticketId}/message\""}, {"at": "src/Backend/Api/TicketMessagingApi.cs:18", "has": "app.MapPost(\"/api/customer/ticket/{ticketId}/message\""}]` |  |  |  |  |  | POST /api/ticket/{ticketId}/message, POST /api/customer/ticket/{ticketId}/message |
| Assistant API | servizio o API |  | Backend API |  | Streaming Minimal API endpoint running the tool-enabled AI assistant with manual search citations and customer-reply classification. | src/Backend/Api/AssistantApi.cs | `[{"at": "src/Backend/Api/AssistantApi.cs:17", "has": "app.MapPost(\"/api/assistant/chat\", GetStreamingChatResponseAsync)"}, {"at": "src/Backend/Api/AssistantApi.cs:59", "has": "chatClient.GetStreamingResponseAsync"}]` |  |  |  |  |  | POST /api/assistant/chat |
| Catalog API | servizio o API |  | Backend API |  | Minimal API endpoints serving semantic category lookup, semantic product search, and manual PDF downloads from Blob Storage. | src/Backend/Api/CatalogApi.cs | `[{"at": "src/Backend/Api/CatalogApi.cs:16", "has": "app.MapGet(\"/manual\", GetManualPdfAsync)"}, {"at": "src/Backend/Api/CatalogApi.cs:22", "has": "app.MapGet(\"/api/customer/products\", SearchProductsAsync)"}]` |  |  |  |  |  | GET /manual, GET /api/categories, GET /api/products, GET /api/customer/products |
| Ticket summarizer | funzionalità |  | Backend API |  | Rate-limited background service generating short/long ticket summaries and customer satisfaction scores via LLM and publishing updates to Redis. | src/Backend/Services/TicketSummarizer.cs | `[{"at": "src/Backend/Services/TicketSummarizer.cs:27", "has": "public void UpdateSummary(int ticketId, bool enforceRateLimit)"}, {"at": "src/Backend/Services/TicketSummarizer.cs:106", "has": "chatClient.GetResponseAsync<Response>(prompt)"}]` |  |  |  |  |  |  |
| Semantic search services | funzionalità |  | Backend API |  | Embedding and Qdrant similarity search services finding matching products and product manual chunks. | src/Backend/Services/ProductSemanticSearch.cs, src/Backend/Services/ProductManualSemanticSearch.cs | `[{"at": "src/Backend/Services/ProductSemanticSearch.cs:15", "has": "semanticTextMemory.SearchAsync(ProductCollectionName"}, {"at": "src/Backend/Services/ProductManualSemanticSearch.cs:15", "has": "public async Task<IReadOnlyList<MemoryQueryResult>> SearchAsync"}]` |  |  |  |  |  |  |
| JWT bearer authentication | autenticazione |  | Backend API |  | JWT bearer validation against IdentityServer enforcing the StaffApi fallback policy and CustomerApi authenticated-user policy with sub-claim scoping. | src/Backend/Program.cs, src/Backend/HttpContextUserIdentityExtensions.cs | `[{"at": "src/Backend/Program.cs:36", "has": "AddAuthentication().AddJwtBearer"}, {"at": "src/Backend/Program.cs:43", "has": "AddFallbackPolicy(\"StaffApi\""}]` |  |  |  |  |  |  |
| Seed data importer | funzionalità |  | Backend API |  | Startup bootstrap routines creating backenddb, populating PostgreSQL tables, upserting Qdrant collections, and uploading manual PDFs from ImportInitialDataDir. | src/Backend/Program.cs, src/Backend/Data/AppDbContext.cs, src/Backend/Services/ProductSemanticSearch.cs, src/Backend/Services/ProductManualSemanticSearch.cs | `[{"at": "src/Backend/Program.cs:48", "has": "AppDbContext.EnsureDbCreatedAsync"}, {"at": "src/Backend/Program.cs:50", "has": "ProductManualSemanticSearch.EnsureSeedDataImportedAsync"}]` |  |  |  |  |  |  |
| Customer support list | schermata |  | Customer Web UI | Browser | Customer landing and ticket list screen redirecting / to /support and streaming the logged-in customer's support requests. | src/CustomerWebUI/Components/Pages/Support/TicketList.razor, src/CustomerWebUI/Components/Pages/Home.razor | `[{"at": "src/CustomerWebUI/Components/Pages/Support/TicketList.razor:1", "has": "@page \"/support\""}, {"at": "src/CustomerWebUI/Components/Pages/Home.razor:6", "has": "Nav.NavigateTo(\"support\")"}]` |  |  |  |  |  | GET /, GET /support |
| New support request | schermata |  | Customer Web UI | Browser | Customer ticket submission form with SmartComboBox semantic product search and message validation. | src/CustomerWebUI/Components/Pages/Support/TicketCreate.razor | `[{"at": "src/CustomerWebUI/Components/Pages/Support/TicketCreate.razor:1", "has": "@page \"/support/new\""}, {"at": "src/CustomerWebUI/Components/Pages/Support/TicketCreate.razor:38", "has": "<SmartComboBox Url=\"api/product-search\""}]` |  |  |  |  |  | GET /support/new |
| Customer ticket detail | schermata |  | Customer Web UI | Browser | Customer ticket conversation view allowing the customer to post follow-up messages or close an open ticket. | src/CustomerWebUI/Components/Pages/Support/Ticket.razor | `[{"at": "src/CustomerWebUI/Components/Pages/Support/Ticket.razor:1", "has": "@page \"/support/tickets/{TicketId:int}\""}, {"at": "src/CustomerWebUI/Components/Pages/Support/Ticket.razor:104", "has": "Backend.SendTicketMessageAsync"}]` |  |  |  |  |  | GET /support/tickets/{TicketId:int} |
| Customer web endpoints | servizio o API |  | Customer Web UI |  | CustomerWebUI HTTP endpoints serving SmartComboBox product autocomplete and antiforgery-protected OIDC sign-out. | src/CustomerWebUI/Program.cs, src/CustomerWebUI/Components/Layout/UserMenu.razor | `[{"at": "src/CustomerWebUI/Program.cs:65", "has": "app.MapSmartComboBox(\"api/product-search\""}, {"at": "src/CustomerWebUI/Program.cs:72", "has": "app.MapPost(\"/user/signout\""}]` |  |  |  |  |  | POST /api/product-search, POST /user/signout |
| Staff tickets list | schermata |  | Staff Web UI | Browser | Virtualized QuickGrid inbox of open and closed support tickets with semantic category filter, satisfaction indicator, and live Redis refresh. | src/StaffWebUI/Components/Pages/Tickets/Tickets.razor, src/StaffWebUI/Components/Pages/Tickets/TicketsFilter.razor, src/StaffWebUI/Components/Pages/Tickets/SatisfactionIndicator.razor, src/StaffWebUI/Components/Pages/Tickets/Columns | `[{"at": "src/StaffWebUI/Components/Pages/Tickets/Tickets.razor:15", "has": "<QuickGrid @ref=\"ticketsGrid\""}, {"at": "src/StaffWebUI/Components/Pages/Tickets/TicketsFilter.razor:85", "has": "Backend.FindCategoriesAsync"}]` |  |  |  |  |  | GET / |
| Staff ticket workspace | schermata |  | Staff Web UI | Browser | Staff ticket detail screen showing AI summary, message history, editable ticket metadata, reply composer, and live Redis subscription. | src/StaffWebUI/Components/Pages/Ticket/Ticket.razor, src/StaffWebUI/Components/Pages/Ticket/TicketDetails.razor, src/StaffWebUI/Components/Pages/Ticket/TicketMessages.razor | `[{"at": "src/StaffWebUI/Components/Pages/Ticket/Ticket.razor:1", "has": "@page \"/ticket/{ticketId:int}\""}, {"at": "src/StaffWebUI/Components/Pages/Ticket/TicketDetails.razor:79", "has": "Backend.UpdateTicketDetailsAsync"}]` |  |  |  |  |  | GET /ticket/{ticketId:int} |
| Staff AI assistant panel | schermata |  | Staff Web UI | Browser | Interactive AI chat sidebar streaming answers from Assistant API, rendering manual citation links, and offering one-click suggested customer replies. | src/StaffWebUI/Components/Pages/Ticket/TicketAssistant.razor, src/StaffWebUI/Components/Pages/Ticket/TicketAssistantMessage.razor, src/StaffWebUI/Components/Pages/Ticket/TicketAssistant.razor.js, src/StaffWebUI/Components/Pages/Ticket/TicketAssistantMessage.razor.js | `[{"at": "src/StaffWebUI/Components/Pages/Ticket/TicketAssistant.razor:86", "has": "Backend.AssistantChatAsync"}, {"at": "src/StaffWebUI/Components/Pages/Ticket/TicketAssistantMessage.razor:131", "has": "manual.html?file="}]` |  |  |  |  |  |  |
| Manual PDF viewer | schermata |  | Staff Web UI | Browser | Static PDF.js viewer page and StaffWebUI /manual proxy endpoint displaying cited manual PDF pages with highlighted search phrases. | src/StaffWebUI/wwwroot/manual.html, src/StaffWebUI/Program.cs | `[{"at": "src/StaffWebUI/wwwroot/manual.html:14", "has": "pdfjs-4.2.67-dist/web/viewer.html"}, {"at": "src/StaffWebUI/Program.cs:74", "has": "app.MapGet(\"/manual\""}]` |  |  |  |  |  | GET /manual |
| Staff sign-out and access denied | schermata |  | Staff Web UI | Browser | Staff navigation login display, /Account/AccessDenied page for non-staff users, and /user/signout endpoint. | src/StaffWebUI/Components/Layout/LoginDisplay.razor, src/StaffWebUI/Components/Pages/Account/AccessDenied.razor, src/StaffWebUI/Program.cs | `[{"at": "src/StaffWebUI/Components/Pages/Account/AccessDenied.razor:1", "has": "@page \"/Account/AccessDenied\""}, {"at": "src/StaffWebUI/Program.cs:80", "has": "app.MapGet(\"/user/signout\""}]` |  |  |  |  |  | GET /user/signout, GET /Account/AccessDenied |
| Login screen | schermata |  | Identity Server | Browser | IdentityServer Razor Page authenticating local test accounts (alice and bob) via username and password form. | src/IdentityServer/Pages/Account/Login | `[{"at": "src/IdentityServer/Pages/Account/Login/Index.cshtml:23", "has": "<form asp-page=\"/Account/Login/Index\">"}, {"at": "src/IdentityServer/Pages/Account/Login/Index.cshtml.cs:99", "has": "_users.ValidateCredentials"}]` |  |  |  |  |  | GET /Account/Login, POST /Account/Login |
| Logout and consent screens | schermata |  | Identity Server | Browser | IdentityServer Razor Pages handling OIDC sign-out confirmation, consent, grant revocation, and quickstart account pages. | src/IdentityServer/Pages/Account/Logout, src/IdentityServer/Pages/Consent, src/IdentityServer/Pages/Grants, src/IdentityServer/Pages/Account/Create | `[{"at": "src/IdentityServer/Pages/Account/Logout/Index.cshtml.cs:72", "has": "await HttpContext.SignOutAsync()"}]` |  |  |  |  |  | GET /Account/Logout, POST /Account/Logout |
| OIDC token service | servizio o API |  | Identity Server |  | Duende IdentityServer OIDC/OAuth2 protocol endpoints configured with in-memory identity resources, staff-api scope, and three clients (customer-webui, staff-webui, dev-and-test-tools). | src/IdentityServer/Config.cs, src/IdentityServer/HostingExtensions.cs, src/IdentityServer/Pages/TestUsers.cs | `[{"at": "src/IdentityServer/Config.cs:25", "has": "ClientId = \"dev-and-test-tools\""}, {"at": "src/IdentityServer/Config.cs:50", "has": "ClientId = \"staff-webui\""}]` |  |  |  |  |  | GET /.well-known/openid-configuration, GET /connect/authorize, POST /connect/token, GET /connect/userinfo, GET /connect/endsession |
| Ticket classifier endpoint | servizio o API |  | Python Inference |  | FastAPI router running CUDA zero-shot text classification (cross-encoder/nli-MiniLM2-L6-H768) to infer new ticket types. | src/PythonInference/routers/classifier.py, src/PythonInference/main.py | `[{"at": "src/PythonInference/routers/classifier.py:13", "has": "@router.post(\"/classify\")"}, {"at": "src/PythonInference/routers/classifier.py:15", "has": "classifier(item.text, item.candidate_labels)"}]` |  |  |  |  |  | POST /classify |
| Text embedder endpoint | servizio o API |  | Python Inference |  | FastAPI router encoding sentences into embeddings with SentenceTransformer (all-MiniLM-L6-v2); exposed but currently uncalled by the C# backend. | src/PythonInference/routers/embedder.py, src/PythonInference/main.py | `[{"at": "src/PythonInference/routers/embedder.py:11", "has": "@router.post(\"/embed\")"}, {"at": "src/PythonInference/routers/embedder.py:13", "has": "model.encode(req.sentences)"}]` |  |  |  |  |  | POST /embed |
| Backend and inference HTTP clients | funzionalità |  | Service Defaults |  | Typed HTTP clients (CustomerBackendClient, StaffBackendClient, DevToolBackendClient, PythonInferenceClient) and bearer token forwarding handler. | src/ServiceDefaults/Clients/Backend, src/ServiceDefaults/Clients/PythonInference, src/ServiceDefaults/Clients/HttpClientExtensions.cs | `[{"at": "src/ServiceDefaults/Clients/Backend/CustomerBackendClient.cs:6", "has": "public class CustomerBackendClient"}, {"at": "src/ServiceDefaults/Clients/Backend/StaffBackendClient.cs:8", "has": "public class StaffBackendClient"}]` |  |  |  |  |  |  |
| Chat completion client pipeline | funzionalità |  | Service Defaults |  | Microsoft.Extensions.AI IChatClient builder selecting Ollama, OpenAI, or Azure OpenAI with function invocation, OpenTelemetry, and optional E2E disk caching. | src/ServiceDefaults/Clients/ChatCompletion | `[{"at": "src/ServiceDefaults/Clients/ChatCompletion/ChatCompletionServiceExtensions.cs:7", "has": "public static void AddChatCompletionService"}, {"at": "src/ServiceDefaults/Clients/ChatCompletion/TestCachingChatClientBuilderExtensions.cs:35", "has": "E2E_TEST_CHAT_COMPLETION_CACHE_DIR"}]` |  |  |  |  |  |  |
| OpenTelemetry and health defaults | funzionalità |  | Service Defaults |  | Shared Aspire service defaults registering OpenTelemetry logging/metrics/tracing, OTLP export, service discovery, HTTP resilience, and /health and /alive probes. | src/ServiceDefaults/Extensions.cs | `[{"at": "src/ServiceDefaults/Extensions.cs:66", "has": "OTEL_EXPORTER_OTLP_ENDPOINT"}, {"at": "src/ServiceDefaults/Extensions.cs:106", "has": "app.MapHealthChecks(\"/health\")"}]` |  |  |  |  |  | GET /health, GET /alive |
| Ticket | entità |  | Support database | Support database | Support ticket record storing customer, optional product, inferred type, open/closed status, AI summaries, and satisfaction score. | src/Backend/Data/Ticket.cs, store:postgresql/Tickets | `[{"at": "src/Backend/Data/Ticket.cs:6", "has": "public class Ticket"}, {"at": "src/Backend/Data/AppDbContext.cs:16", "has": "DbSet<Ticket> Tickets"}]` |  |  |  |  |  |  |
| Message | entità |  | Support database | Support database | Individual customer or support agent message attached to a ticket. | src/Backend/Data/Message.cs, store:postgresql/Messages | `[{"at": "src/Backend/Data/Message.cs:3", "has": "public class Message"}, {"at": "src/Backend/Data/AppDbContext.cs:18", "has": "DbSet<Message> Messages"}]` |  |  |  |  |  |  |
| Customer profile | entità |  | Support database | Support database | Customer profile record linked by CustomerId to IdentityServer subject IDs and support tickets. | src/Backend/Data/Customer.cs, store:postgresql/Customers | `[{"at": "src/Backend/Data/Customer.cs:3", "has": "public class Customer"}, {"at": "src/Backend/Data/AppDbContext.cs:14", "has": "DbSet<Customer> Customers"}]` |  |  |  |  |  |  |
| Product | entità |  | Support database | Support database | Catalog product record with brand, model, category link, and precomputed embedding metadata. | src/Backend/Data/Product.cs, store:postgresql/Products | `[{"at": "src/Backend/Data/Product.cs:8", "has": "public class Product"}, {"at": "src/Backend/Data/AppDbContext.cs:22", "has": "DbSet<Product> Products"}]` |  |  |  |  |  |  |
| Product category | entità |  | Support database | Support database | Product category record storing category name and base64-encoded embedding vector for in-process semantic filtering. | src/Backend/Data/ProductCategory.cs, store:postgresql/ProductCategories | `[{"at": "src/Backend/Data/ProductCategory.cs:5", "has": "public class ProductCategory"}, {"at": "src/Backend/Data/AppDbContext.cs:20", "has": "DbSet<ProductCategory> ProductCategories"}]` |  |  |  |  |  |  |
| Product embedding | entità |  | Vector store | Vector store | Qdrant vector records in the products collection indexing product ID, brand, and model embeddings. | src/Backend/Services/ProductSemanticSearch.cs, store:qdrant/products | `[{"at": "src/Backend/Services/ProductSemanticSearch.cs:10", "has": "ProductCollectionName = \"products\""}]` |  |  |  |  |  |  |
| Manual chunk | entità |  | Vector store | Vector store | Qdrant vector records in the manuals collection indexing PDF manual paragraph text, product ID, and page number. | src/Backend/Data/ManualChunk.cs, src/Backend/Services/ProductManualSemanticSearch.cs, store:qdrant/manuals | `[{"at": "src/Backend/Data/ManualChunk.cs:3", "has": "public class ManualChunk"}, {"at": "src/Backend/Services/ProductManualSemanticSearch.cs:13", "has": "ManualCollectionName = \"manuals\""}]` |  |  |  |  |  |  |
| Playwright E2E tests | funzionalità |  | Test suites | Browser | xUnit and Playwright Chromium end-to-end test suite launching AppHost via Aspire.Hosting.Testing and exercising StaffWebUI ticket listing and AI assistant flows. | test/E2ETest/TicketsListTest.cs, test/E2ETest/TicketAssistantTest.cs, test/E2ETest/Infrastructure | `[{"at": "test/E2ETest/Infrastructure/AppHostFixture.cs:25", "has": "DistributedApplicationTestingBuilder.CreateAsync<Projects.AppHost>()"}, {"at": "test/E2ETest/TicketAssistantTest.cs:41", "has": "CanSearchManualToGetAnswer"}]` |  |  |  |  |  |  |
| Chat completion test cache | filesystem |  | Test suites | Developer workstation | Committed disk cache of serialized LLM responses replayed during E2E tests when E2E_TEST_CHAT_COMPLETION_CACHE_DIR is set. | test/E2ETest/ChatCompletionCache, src/ServiceDefaults/Clients/ChatCompletion/TestCachingChatClientBuilderExtensions.cs | `[{"at": "test/E2ETest/Infrastructure/AppHostFixture.cs:23", "has": "E2E_TEST_CHAT_COMPLETION_CACHE_DIR"}, {"at": "src/ServiceDefaults/Clients/ChatCompletion/TestCachingChatClientBuilderExtensions.cs:38", "has": "new DiskCache(cacheDir)"}]` |  |  |  |  |  |  |
| AI evaluation tests | funzionalità |  | Test suites |  | xUnit evaluation test suite calling Backend /api/assistant/chat and scoring answers via Microsoft.Extensions.AI.Evaluation and Azure OpenAI. | test/EvaluationTests | `[{"at": "test/EvaluationTests/EvaluationTests.cs:28", "has": "DevToolBackendClient.GetDevToolStaffBackendClientAsync"}, {"at": "test/EvaluationTests/EvaluationTests.cs:67", "has": "DiskBasedReportingConfiguration.Create"}]` |  |  |  |  |  |  |

## 4. Flows

### Customer sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Customer, Customer support list, Login screen, OIDC token service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Customer support list | GET /support triggering OIDC challenge |
| controllo dell'interfaccia | Login screen | Login form submission on /Account/Login |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Customer support list | Authenticated customer session cookie saved and redirected to /support |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer | Customer support list | request to open /support | attiva | src/CustomerWebUI/Components/Pages/Support/TicketList.razor:1 | @page "/support" |
| 2 | Customer support list | OIDC token service | OpenID Connect authorization code challenge for customer-webui | chiama | src/CustomerWebUI/Program.cs:37 | options.ClientId = "customer-webui" |
| 3 | Customer | Login screen | username and password form submission | attiva | src/IdentityServer/Pages/Account/Login/Index.cshtml:23 | <form asp-page="/Account/Login/Index"> |
| 4 | Login screen | OIDC token service | credential check against TestUsers and IdentityServer cookie sign-in | chiama | src/IdentityServer/Pages/Account/Login/Index.cshtml.cs:99 | _users.ValidateCredentials(Input.Username, Input.Password) |
| 5 | OIDC token service | Customer support list | authorization code callback to /signin-oidc with ID and access tokens | trasferisce | src/IdentityServer/Config.cs:39 | /signin-oidc |

### Staff sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Support agent, Staff tickets list, Login screen, OIDC token service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Staff tickets list | GET / protected by Authorize(Roles = staff) |
| controllo dell'interfaccia | Login screen | Login form submission on /Account/Login |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Staff tickets list | Staff user authenticated with staff role and redirected to ticket inbox |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Support agent | Staff tickets list | request to open staff inbox / | attiva | src/StaffWebUI/Components/Pages/Tickets/Tickets.razor:1 | @page "/" |
| 2 | Staff tickets list | OIDC token service | OpenID Connect challenge requesting staff-api and role scopes | chiama | src/StaffWebUI/Program.cs:35 | options.ClientId = "staff-webui" |
| 3 | Support agent | Login screen | staff username and password submission | attiva | src/IdentityServer/Pages/Account/Login/Index.cshtml:23 | <form asp-page="/Account/Login/Index"> |
| 4 | Login screen | OIDC token service | credential verification and role claim issuance | chiama | src/IdentityServer/Pages/TestUsers.cs:58 | new Claim(JwtClaimTypes.Role, "staff") |
| 5 | OIDC token service | Staff tickets list | OIDC authorization callback to /signin-oidc with staff role token | trasferisce | src/IdentityServer/Config.cs:55 | /signin-oidc |

### User sign-out

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Customer, Support agent, Customer web endpoints, Staff sign-out and access denied, Logout and consent screens, OIDC token service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Customer web endpoints | POST /user/signout from CustomerWebUI user menu |
| rotta | Staff sign-out and access denied | GET /user/signout from StaffWebUI header |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Logout and consent screens | Local application and IdentityServer authentication cookies cleared |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer | Customer web endpoints | POST /user/signout form submission with antiforgery token | attiva | src/CustomerWebUI/Components/Layout/UserMenu.razor:11 | action="user/signout" |
| 2 | Support agent | Staff sign-out and access denied | click on Log out link to /user/signout | attiva | src/StaffWebUI/Components/Layout/LoginDisplay.razor:12 | <a href="user/signout">Log out</a> |
| 3 | Customer web endpoints | OIDC token service | cookie and OIDC end-session sign-out request | chiama | src/CustomerWebUI/Program.cs:76 | SignOutAsync(OpenIdConnectDefaults.AuthenticationScheme) |
| 4 | Staff sign-out and access denied | OIDC token service | cookie and OIDC end-session sign-out request | chiama | src/StaffWebUI/Program.cs:83 | SignOutAsync(OpenIdConnectDefaults.AuthenticationScheme) |
| 5 | OIDC token service | Logout and consent screens | logout session termination and sign-out cookie removal | chiama | src/IdentityServer/Pages/Account/Logout/Index.cshtml.cs:72 | await HttpContext.SignOutAsync() |

### Developer tool token acquisition

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | Assistant Evaluator, AI evaluation tests, Playwright E2E tests, Backend and inference HTTP clients, OIDC token service, JWT bearer authentication |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Assistant Evaluator | Evaluator startup acquiring staff-api token |
| avvio di un processo | AI evaluation tests | EvaluationTests.InitializeAsync acquiring staff-api token |
| avvio di un processo | Playwright E2E tests | AppHostFixture readiness probe acquiring staff-api token |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | JWT bearer authentication | Dev and test tool HTTP requests authorized for staff Backend endpoints |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Assistant Evaluator | Backend and inference HTTP clients | request for pre-authenticated StaffBackendClient | chiama | src/Evaluator/Program.cs:29 | DevToolBackendClient.GetDevToolStaffBackendClientAsync |
| 2 | AI evaluation tests | Backend and inference HTTP clients | request for pre-authenticated StaffBackendClient | chiama | test/EvaluationTests/EvaluationTests.cs:28 | DevToolBackendClient.GetDevToolStaffBackendClientAsync |
| 3 | Playwright E2E tests | Backend and inference HTTP clients | request for pre-authenticated StaffBackendClient during fixture readiness check | chiama | test/E2ETest/Infrastructure/AppHostFixture.cs:30 | DevToolBackendClient.GetDevToolStaffBackendClientAsync |
| 4 | Backend and inference HTTP clients | OIDC token service | OAuth2 client_credentials token request for dev-and-test-tools with staff-api scope | chiama | src/ServiceDefaults/Clients/Backend/DevToolBackendClient.cs:19 | RequestClientCredentialsTokenAsync |
| 5 | Backend and inference HTTP clients | JWT bearer authentication | bearer access token attached to Backend API HTTP requests | chiama | src/ServiceDefaults/Clients/Backend/DevToolBackendClient.cs:27 | backendHttpClient.SetBearerToken |

### Customer ticket creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Customer, New support request, Customer web endpoints, Backend and inference HTTP clients, Catalog API, Semantic search services, Product embedding, Ticket API, Ticket classifier endpoint, Product, Ticket, Message, Ticket summarizer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | New support request | Support request form submit on /support/new |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Ticket | New open ticket persisted with classified TicketType |
| state change | Message | Initial customer message persisted |
| background trigger | Ticket summarizer | Asynchronous LLM summary and sentiment update scheduled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer | New support request | product query and support message submission | attiva | src/CustomerWebUI/Components/Pages/Support/TicketCreate.razor:14 | OnValidSubmit="@HandleSubmitAsync" |
| 2 | New support request | Customer web endpoints | SmartComboBox search query to api/product-search | chiama | src/CustomerWebUI/Components/Pages/Support/TicketCreate.razor:38 | <SmartComboBox Url="api/product-search" |
| 3 | Customer web endpoints | Backend and inference HTTP clients | product autocomplete lookup | chiama | src/CustomerWebUI/Program.cs:68 | backend.FindProductsAsync(request.Query.SearchText) |
| 4 | Backend and inference HTTP clients | Catalog API | GET /api/customer/products?searchText=... | chiama | src/ServiceDefaults/Clients/Backend/CustomerBackendClient.cs:24 | /api/customer/products?searchText= |
| 5 | Catalog API | Semantic search services | semantic product search query | chiama | src/Backend/Api/CatalogApi.cs:68 | productSemanticSearch.FindProductsAsync(searchText) |
| 6 | Product embedding | Semantic search services | top matching product vectors from Qdrant products collection | legge | src/Backend/Services/ProductSemanticSearch.cs:15 | semanticTextMemory.SearchAsync(ProductCollectionName |
| 7 | New support request | Backend and inference HTTP clients | CreateTicketRequest with optional product name and message | chiama | src/CustomerWebUI/Components/Pages/Support/TicketCreate.razor:79 | Backend.CreateTicketAsync |
| 8 | Backend and inference HTTP clients | Ticket API | POST /customer/tickets/create with bearer token | chiama | src/ServiceDefaults/Clients/Backend/CustomerBackendClient.cs:9 | /customer/tickets/create |
| 9 | Ticket API | Ticket classifier endpoint | message text and TicketType candidate labels | chiama | src/Backend/Api/TicketApi.cs:176 | pythonInference.ClassifyTextAsync |
| 10 | Product | Ticket API | matched product record by brand and model | legge | src/Backend/Api/TicketApi.cs:195 | dbContext.Products.FirstOrDefaultAsync |
| 11 | Ticket API | Ticket | new open ticket with inferred type and customer ID | scrive | src/Backend/Api/TicketApi.cs:206 | dbContext.Tickets.Add(ticket) |
| 12 | Ticket API | Message | initial customer message attached to ticket | scrive | src/Backend/Api/TicketApi.cs:199 | ticket.Messages.Add(new Message |
| 13 | Ticket API | Ticket summarizer | rate-limited asynchronous summary trigger for new ticket ID | attiva | src/Backend/Api/TicketApi.cs:209 | summarizer.UpdateSummary(ticket.TicketId, enforceRateLimit: true) |

### Customer ticket listing and viewing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Customer, Customer support list, Customer ticket detail, Backend and inference HTTP clients, JWT bearer authentication, Ticket API, Ticket, Message, Product |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Customer support list | GET /support |
| rotta | Customer ticket detail | GET /support/tickets/{TicketId:int} |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Customer support list | Customer's support ticket table rendered |
| shown value | Customer ticket detail | Ticket message thread and open/closed status rendered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer | Customer support list | navigation to / or /support | attiva | src/CustomerWebUI/Components/Pages/Support/TicketList.razor:66 | OnInitializedAsync |
| 2 | Customer support list | Backend and inference HTTP clients | request to list authenticated customer's tickets | chiama | src/CustomerWebUI/Components/Pages/Support/TicketList.razor:68 | Backend.ListTicketsAsync() |
| 3 | Customer | Customer ticket detail | navigation to /support/tickets/{TicketId} | attiva | src/CustomerWebUI/Components/Pages/Support/Ticket.razor:81 | OnInitializedAsync |
| 4 | Customer ticket detail | Backend and inference HTTP clients | request for single ticket details by TicketId | chiama | src/CustomerWebUI/Components/Pages/Support/Ticket.razor:83 | Backend.GetTicketDetailsAsync(TicketId) |
| 5 | Backend and inference HTTP clients | JWT bearer authentication | GET /customer/tickets and GET /customer/tickets/{ticketId} with bearer token | chiama | src/ServiceDefaults/Clients/Backend/CustomerBackendClient.cs:12 | /customer/tickets |
| 6 | JWT bearer authentication | Ticket API | validated customer sub claim restricting queries to own tickets | chiama | src/Backend/Api/TicketApi.cs:25 | httpContext.GetRequiredCustomerId() |
| 7 | Ticket | Ticket API | customer's tickets filtered by CustomerId | legge | src/Backend/Api/TicketApi.cs:59 | t.CustomerId == customerId |
| 8 | Message | Ticket API | ordered conversation messages for ticket | legge | src/Backend/Api/TicketApi.cs:116 | .Include(t => t.Messages) |
| 9 | Product | Ticket API | associated product brand and model | legge | src/Backend/Api/TicketApi.cs:117 | .Include(t => t.Product) |

### Customer ticket reply and closure

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Customer, Customer ticket detail, Backend and inference HTTP clients, Ticket messaging API, Ticket API, Ticket, Message, Ticket summarizer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Customer ticket detail | Send or Close submit button on /support/tickets/{TicketId} |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Message | Customer reply appended to ticket thread |
| state change | Ticket | Ticket marked Closed when requested |
| background trigger | Ticket summarizer | Asynchronous summary and satisfaction score refreshed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Customer | Customer ticket detail | reply text and Send or Close form submission | attiva | src/CustomerWebUI/Components/Pages/Support/Ticket.razor:46 | OnValidSubmit="@SubmitAsync" |
| 2 | Customer ticket detail | Backend and inference HTTP clients | follow-up message and optional close command | chiama | src/CustomerWebUI/Components/Pages/Support/Ticket.razor:104 | Backend.SendTicketMessageAsync(ticketId, new(NewMessage)) |
| 3 | Backend and inference HTTP clients | Ticket messaging API | POST /api/customer/ticket/{ticketId}/message | chiama | src/ServiceDefaults/Clients/Backend/CustomerBackendClient.cs:18 | /api/customer/ticket/{ticketId}/message |
| 4 | Ticket | Ticket messaging API | ticket ownership check by CustomerId | legge | src/Backend/Api/TicketMessagingApi.cs:21 | dbContext.Tickets.FindAsync(ticketId) |
| 5 | Ticket messaging API | Message | new customer message row | scrive | src/Backend/Api/TicketMessagingApi.cs:34 | dbContext.Messages.Add(new Message |
| 6 | Ticket messaging API | Ticket summarizer | rate-limited summary recalculation trigger | attiva | src/Backend/Api/TicketMessagingApi.cs:44 | summarizer.UpdateSummary(ticketId, enforceRateLimit: isCustomerMessage) |
| 7 | Backend and inference HTTP clients | Ticket API | PUT /api/customer/ticket/{ticketId}/close when Close is clicked | chiama | src/ServiceDefaults/Clients/Backend/CustomerBackendClient.cs:21 | /api/customer/ticket/{ticketId}/close |
| 8 | Ticket API | Ticket | ticket status updated to Closed | scrive | src/Backend/Api/TicketApi.cs:167 | ticket.TicketStatus = TicketStatus.Closed |

### Staff ticket browsing and filtering

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Support agent, Staff tickets list, Backend and inference HTTP clients, Catalog API, Product category, Ticket API, Ticket, Product, Customer profile |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Staff tickets list | GET / with optional status and categories query parameters |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Staff tickets list | Virtualized ticket QuickGrid and open/closed counts rendered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Support agent | Staff tickets list | status tab, sort order, and category filter selection | attiva | src/StaffWebUI/Components/Pages/Tickets/Tickets.razor:14 | <TicketsFilter @bind-Filter="@filter" |
| 2 | Staff tickets list | Backend and inference HTTP clients | category semantic search and paginated ticket list query | chiama | src/StaffWebUI/Components/Pages/Tickets/Tickets.razor:51 | Backend.ListTicketsAsync |
| 3 | Backend and inference HTTP clients | Catalog API | GET /api/categories?searchText=... or ?ids=... | chiama | src/ServiceDefaults/Clients/Backend/StaffBackendClient.cs:55 | /api/categories?searchText= |
| 4 | Product category | Catalog API | categories and base64 embeddings for prefix and cosine similarity ranking | legge | src/Backend/Api/CatalogApi.cs:28 | dbContext.ProductCategories |
| 5 | Backend and inference HTTP clients | Ticket API | POST /tickets with status, category IDs, paging, and sort column | chiama | src/ServiceDefaults/Clients/Backend/StaffBackendClient.cs:12 | PostAsJsonAsync("/tickets", request) |
| 6 | Ticket | Ticket API | filtered and sorted tickets with open/closed counts | legge | src/Backend/Api/TicketApi.cs:47 | dbContext.Tickets |
| 7 | Product | Ticket API | product category and model joined to tickets | legge | src/Backend/Api/TicketApi.cs:48 | .Include(t => t.Product) |
| 8 | Customer profile | Ticket API | customer full name projected into ticket grid rows | legge | src/Backend/Api/TicketApi.cs:107 | t.Customer.FullName |

### Staff ticket inspection and update

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Support agent, Staff ticket workspace, Backend and inference HTTP clients, Catalog API, Semantic search services, Product embedding, Ticket API, Ticket, Message, Ticket update channel |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Staff ticket workspace | GET /ticket/{ticketId:int} |
| controllo dell'interfaccia | Staff ticket workspace | Save changes form submission in TicketDetails |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Ticket | Ticket metadata saved in backenddb |
| message published | Ticket update channel | Updated event broadcast on Redis ticket:{ticketId} |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Support agent | Staff ticket workspace | open ticket and edit type, status, or product | attiva | src/StaffWebUI/Components/Pages/Ticket/TicketDetails.razor:4 | OnValidSubmit="@SaveChangesAsync" |
| 2 | Staff ticket workspace | Backend and inference HTTP clients | ticket detail fetch, product search, and metadata update | chiama | src/StaffWebUI/Components/Pages/Ticket/TicketDetails.razor:79 | Backend.UpdateTicketDetailsAsync |
| 3 | Backend and inference HTTP clients | Catalog API | GET /api/products?searchText=... | chiama | src/ServiceDefaults/Clients/Backend/StaffBackendClient.cs:65 | /api/products?searchText= |
| 4 | Catalog API | Semantic search services | semantic product autocomplete lookup | chiama | src/Backend/Api/CatalogApi.cs:68 | productSemanticSearch.FindProductsAsync(searchText) |
| 5 | Product embedding | Semantic search services | matching products from Qdrant products collection | legge | src/Backend/Services/ProductSemanticSearch.cs:15 | semanticTextMemory.SearchAsync(ProductCollectionName |
| 6 | Backend and inference HTTP clients | Ticket API | GET /tickets/{ticketId} and PUT /api/ticket/{ticketId} | chiama | src/ServiceDefaults/Clients/Backend/StaffBackendClient.cs:50 | /api/ticket/{ticketId} |
| 7 | Ticket | Ticket API | ticket header, summaries, and status loaded for workspace | legge | src/Backend/Api/TicketApi.cs:114 | dbContext.Tickets |
| 8 | Message | Ticket API | ticket messages loaded for workspace | legge | src/Backend/Api/TicketApi.cs:116 | .Include(t => t.Messages) |
| 9 | Ticket API | Ticket | updated ProductId, TicketType, and TicketStatus | scrive | src/Backend/Api/TicketApi.cs:148 | await dbContext.SaveChangesAsync() |
| 10 | Ticket API | Ticket update channel | Updated notification published to ticket:{ticketId} | scrive | src/Backend/Api/TicketApi.cs:151 | RedisChannel.Literal($"ticket:{ticketId}") |

### Staff ticket reply

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Support agent, Staff ticket workspace, Backend and inference HTTP clients, Ticket messaging API, Message, Ticket summarizer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Staff ticket workspace | Send button on /ticket/{ticketId} |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Message | Support agent reply persisted in Messages table |
| background trigger | Ticket summarizer | Ticket summary and sentiment score updated asynchronously |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Support agent | Staff ticket workspace | support reply text submission (typed or accepted from AI assistant) | attiva | src/StaffWebUI/Components/Pages/Ticket/Ticket.razor:23 | OnValidSubmit="@SendReplyAsync" |
| 2 | Staff ticket workspace | Backend and inference HTTP clients | SendTicketMessageRequest for TicketId | chiama | src/StaffWebUI/Components/Pages/Ticket/Ticket.razor:82 | Backend.SendTicketMessageAsync(TicketId, new(replyText)) |
| 3 | Backend and inference HTTP clients | Ticket messaging API | POST /api/ticket/{ticketId}/message | chiama | src/ServiceDefaults/Clients/Backend/StaffBackendClient.cs:45 | /api/ticket/{ticketId}/message |
| 4 | Ticket messaging API | Message | support agent message row (IsCustomerMessage = false) | scrive | src/Backend/Api/TicketMessagingApi.cs:34 | dbContext.Messages.Add(new Message |
| 5 | Ticket messaging API | Ticket summarizer | unthrottled summary update trigger for ticket ID | attiva | src/Backend/Api/TicketMessagingApi.cs:44 | summarizer.UpdateSummary(ticketId, enforceRateLimit: isCustomerMessage) |

### AI assistant manual search and chat

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Support agent, Staff AI assistant panel, Staff ticket workspace, Backend and inference HTTP clients, Assistant API, Product, Chat completion client pipeline, Semantic search services, Manual chunk |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Staff AI assistant panel | Assistant prompt submission or suggestion click |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Staff AI assistant panel | Streamed answer with manual citation link and optional Use as reply button |
| shown value | Staff ticket workspace | Suggested reply populated into agent reply textarea when accepted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Support agent | Staff AI assistant panel | question or quick suggestion click in assistant sidebar | attiva | src/StaffWebUI/Components/Pages/Ticket/TicketAssistant.razor:31 | @onsubmit="@SendMessage" |
| 2 | Staff AI assistant panel | Backend and inference HTTP clients | AssistantChatRequest with product ID, summary, customer message, and chat history | chiama | src/StaffWebUI/Components/Pages/Ticket/TicketAssistant.razor:86 | Backend.AssistantChatAsync(request, cancellationToken) |
| 3 | Backend and inference HTTP clients | Assistant API | streaming POST /api/assistant/chat request | chiama | src/ServiceDefaults/Clients/Backend/StaffBackendClient.cs:21 | /api/assistant/chat |
| 4 | Product | Assistant API | product model name injected into system prompt | legge | src/Backend/Api/AssistantApi.cs:23 | dbContext.Products.FindAsync(request.ProductId.Value) |
| 5 | Assistant API | Chat completion client pipeline | streaming chat completion with SearchManual tool and reply classification | chiama | src/Backend/Api/AssistantApi.cs:59 | chatClient.GetStreamingResponseAsync |
| 6 | Assistant API | Semantic search services | SearchManual tool invocation with productId and searchPhrase | chiama | src/Backend/Api/AssistantApi.cs:108 | manualSearch.SearchAsync(productId, searchPhrase) |
| 7 | Manual chunk | Semantic search services | top 3 matching manual paragraphs and page numbers from Qdrant manuals collection | legge | src/Backend/Services/ProductManualSemanticSearch.cs:29 | collections/{ManualCollectionName}/points/search |
| 8 | Assistant API | Staff AI assistant panel | streamed JSON array of Search, SearchResult, AnswerChunk, and IsAddressedToCustomer items | trasferisce | src/Backend/Api/AssistantApi.cs:66 | AssistantChatReplyItemType.AnswerChunk |
| 9 | Staff AI assistant panel | Staff ticket workspace | accepted suggested reply text copied into reply composer | trasferisce | src/StaffWebUI/Components/Pages/Ticket/TicketAssistantMessage.razor:141 | OnSuggestedReply.InvokeAsync(State.Message.Text) |

### Manual citation PDF viewing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Support agent, Staff AI assistant panel, Manual PDF viewer, Backend and inference HTTP clients, Catalog API, Manual blob container, Azure Blob Storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Staff AI assistant panel | Citation link in TicketAssistantMessage |
| rotta | Manual PDF viewer | GET /manual?file={productId}.pdf |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Manual PDF viewer | Product manual PDF opened at exact page with highlighted quote |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Support agent | Staff AI assistant panel | click on assistant manual citation link | attiva | src/StaffWebUI/Components/Pages/Ticket/TicketAssistantMessage.razor:44 | href="@citationUrl" |
| 2 | Staff AI assistant panel | Manual PDF viewer | manual.html query with product PDF filename, page number, and quoted phrase | chiama | src/StaffWebUI/Components/Pages/Ticket/TicketAssistantMessage.razor:131 | manual.html?file= |
| 3 | Manual PDF viewer | Backend and inference HTTP clients | GET /manual?file=... proxied by StaffWebUI | chiama | src/StaffWebUI/Program.cs:76 | backend.ReadManualAsync(file, cancellationToken) |
| 4 | Backend and inference HTTP clients | Catalog API | GET /manual?file=... with staff bearer token | chiama | src/ServiceDefaults/Clients/Backend/StaffBackendClient.cs:38 | /manual?file= |
| 5 | Azure Blob Storage | Manual blob container | stored PDF blob stream from Azurite or Azure Storage | legge | src/Backend/Api/CatalogApi.cs:78 | blobClient.DownloadStreamingAsync() |
| 6 | Manual blob container | Catalog API | application/pdf file stream from manuals container | legge | src/Backend/Api/CatalogApi.cs:72 | GetBlobContainerClient("manuals").GetBlobClient(file) |
| 7 | Catalog API | Manual PDF viewer | streamed PDF bytes rendered in PDF.js iframe at cited page | trasferisce | src/StaffWebUI/wwwroot/manual.html:14 | pdfjs-4.2.67-dist/web/viewer.html |

### LLM chat completion routing

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | Chat completion client pipeline, Ollama, OpenAI, Azure OpenAI, Chat completion test cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Chat completion client pipeline | Backend AddChatCompletionService configuring IChatClient pipeline |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external request | Ollama | Local LLM inference executed on Ollama by default |
| external request | OpenAI | Cloud LLM inference executed on OpenAI when configured |
| external request | Azure OpenAI | Cloud LLM inference executed on Azure OpenAI when configured |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Chat completion client pipeline | Ollama | chat completion requests when chatcompletion:Type is ollama | chiama | src/ServiceDefaults/Clients/ChatCompletion/ChatCompletionServiceExtensions.cs:10 | builder.AddOllamaChatClient(serviceName) |
| 2 | Chat completion client pipeline | OpenAI | chat completion requests when chatcompletion connection string omits endpoint | chiama | src/ServiceDefaults/Clients/ChatCompletion/ServiceCollectionChatClientExtensions.cs:88 | new OpenAIClient(apiKey) |
| 3 | Chat completion client pipeline | Azure OpenAI | chat completion requests when chatcompletion connection string includes Azure endpoint | chiama | src/ServiceDefaults/Clients/ChatCompletion/ServiceCollectionChatClientExtensions.cs:89 | new AzureOpenAIClient(endpoint, new ApiKeyCredential(apiKey)) |
| 4 | Chat completion test cache | Chat completion client pipeline | cached serialized LLM responses replayed during E2E tests | legge | src/ServiceDefaults/Clients/ChatCompletion/TestCachingChatClientBuilderExtensions.cs:58 | File.ReadAllBytesAsync(path, token) |
| 5 | Chat completion client pipeline | Chat completion test cache | serialized LLM response saved to disk cache on cache miss | scrive | src/ServiceDefaults/Clients/ChatCompletion/TestCachingChatClientBuilderExtensions.cs:88 | File.WriteAllBytesAsync(path, value, token) |

### Zero-shot ticket classification

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Ticket API, Backend and inference HTTP clients, Ticket classifier endpoint, Hugging Face |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Ticket classifier endpoint | POST /classify invoked on customer ticket creation |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Ticket classifier endpoint | Highest-scoring TicketType label returned to Backend |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Hugging Face | Ticket classifier endpoint | cross-encoder/nli-MiniLM2-L6-H768 model weights loaded on startup | legge | src/PythonInference/routers/classifier.py:6 | model='cross-encoder/nli-MiniLM2-L6-H768' |
| 2 | Ticket API | Backend and inference HTTP clients | new ticket message and candidate TicketType labels | chiama | src/Backend/Api/TicketApi.cs:176 | pythonInference.ClassifyTextAsync |
| 3 | Backend and inference HTTP clients | Ticket classifier endpoint | POST /classify JSON payload over Aspire service discovery | chiama | src/ServiceDefaults/Clients/PythonInference/PythonInferenceClient.cs:9 | PostAsJsonAsync("/classify" |

### Python text embedding model loading

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Python Inference, Text embedder endpoint, Hugging Face |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Python Inference | Uvicorn loading main:app and importing routers.embedder |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Text embedder endpoint | POST /embed endpoint ready to encode sentence vectors |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Python Inference | Text embedder endpoint | FastAPI embedder router registration on startup | attiva | src/PythonInference/main.py:6 | app.include_router(embedder.router) |
| 2 | Hugging Face | Text embedder endpoint | sentence-transformers/all-MiniLM-L6-v2 weights downloaded at module import | legge | src/PythonInference/routers/embedder.py:6 | SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2') |

### Real-time ticket update broadcast

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo, tecnico |
| nodes | Ticket API, Ticket summarizer, Ticket update channel, Redis, Staff tickets list, Staff ticket workspace |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Ticket API | Ticket metadata update saved |
| cambio di un dato | Ticket summarizer | Ticket summary and satisfaction score updated |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Staff tickets list | Open staff ticket grids refresh live over Blazor Server circuit |
| shown value | Staff ticket workspace | Open staff ticket detail view reloads updated summary and fields |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Ticket API | Ticket update channel | Updated message published after staff metadata save | scrive | src/Backend/Api/TicketApi.cs:150 | PublishAsync( |
| 2 | Ticket summarizer | Ticket update channel | Updated message published after AI summary recalculation | scrive | src/Backend/Services/TicketSummarizer.cs:125 | PublishAsync( |
| 3 | Ticket update channel | Redis | pub/sub notification on literal channel ticket:{ticketId} | trasferisce | src/Backend/Services/TicketSummarizer.cs:126 | RedisChannel.Literal($"ticket:{ticketId}") |
| 4 | Redis | Staff tickets list | pattern ticket:* update triggering QuickGrid refresh | attiva | src/StaffWebUI/Components/Pages/Tickets/Tickets.razor:68 | RedisChannel.Pattern("ticket:*") |
| 5 | Redis | Staff ticket workspace | ticket:{TicketId} update triggering detail reload | attiva | src/StaffWebUI/Components/Pages/Ticket/Ticket.razor:64 | RedisChannel.Literal($"ticket:{TicketId}") |

### Aspire local stack startup and model pull

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, devops |
| nodes | Developer, Aspire AppHost, Docker, Aspire Dashboard, Ollama model downloader, Ollama, Python Uvicorn host, Python Inference |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Aspire AppHost | dotnet run --project src/AppHost |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Aspire Dashboard | Aspire Dashboard live on localhost:17191 / 15202 |
| state change | Ollama | Configured llama3.1 model pulled into Ollama volume |
| state change | Python Inference | FastAPI Uvicorn inference server listening on port 62394 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Aspire AppHost | dotnet run --project src/AppHost startup command | attiva | README.md:80 | dotnet run --project src/AppHost |
| 2 | Aspire AppHost | Docker | container startup for PostgreSQL, Qdrant, Redis, Azurite, and Ollama | chiama | src/AppHost/Program.cs:13 | .AddPostgres("eshopsupport-postgres" |
| 3 | Aspire AppHost | Aspire Dashboard | local dashboard HTTP/HTTPS endpoints and OTLP receiver startup | attiva | src/AppHost/Properties/launchSettings.json:8 | https://localhost:17191;http://localhost:15202 |
| 4 | Aspire AppHost | Ollama model downloader | AfterEndpointsAllocatedAsync lifecycle hook | attiva | src/AppHost/Ollama/OllamaResourceExtensions.cs:34 | TryAddLifecycleHook<OllamaEnsureModelAvailableHook>() |
| 5 | Ollama model downloader | Ollama | GET /api/tags check and POST /api/pull for configured OllamaModel (llama3.1) | chiama | src/AppHost/Ollama/OllamaResourceExtensions.cs:142 | {httpEndpoint.Url}/api/pull |
| 6 | Aspire AppHost | Python Uvicorn host | AddPythonUvicornApp resource registration on port 62394 | attiva | src/AppHost/Program.cs:46 | AddPythonUvicornApp("python-inference" |
| 7 | Python Uvicorn host | Python Inference | python -m uvicorn main:app process launch with UVICORN_PORT | attiva | src/AppHost/Python/PythonUvicornAppResourceBuilderExtensions.cs:8 | .WithArgs("-m", "uvicorn", "main:app") |

### Initial seed data import

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Backend API, Seed data importer, Seed data files, Customer profile, Product category, Product, Ticket, Message, Product embedding, Manual chunk, Manual blob container, Azure Blob Storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Backend API | Backend startup when database, Qdrant collections, or manuals container are empty |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Ticket | PostgreSQL backenddb populated with dev or test seed records |
| state change | Manual chunk | Qdrant products and manuals collections populated |
| state change | Azure Blob Storage | PDF manuals uploaded to manuals blob container |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Backend API | Seed data importer | ImportInitialDataDir startup bootstrap invocation | attiva | src/Backend/Program.cs:48 | AppDbContext.EnsureDbCreatedAsync |
| 2 | Seed data files | Seed data importer | customers.json, categories.json, products.json, tickets.json, manual-chunks.json, and manuals.zip | legge | src/Backend/Data/AppDbContext.cs:52 | File.ReadAllText(Path.Combine(dirPath, "customers.json")) |
| 3 | Seed data importer | Customer profile | Alice Smith, Bob Smith, and seed customer records | scrive | src/Backend/Data/AppDbContext.cs:81 | FullName = "Alice Smith" |
| 4 | Seed data importer | Product category | seeded categories with base64 name embeddings | scrive | src/Backend/Data/AppDbContext.cs:85 | dbContext.ProductCategories.AddRangeAsync(categories) |
| 5 | Seed data importer | Product | seeded products with brand and model metadata | scrive | src/Backend/Data/AppDbContext.cs:86 | dbContext.Products.AddRangeAsync(products) |
| 6 | Seed data importer | Ticket | seeded support tickets | scrive | src/Backend/Data/AppDbContext.cs:87 | dbContext.Tickets.AddRangeAsync(tickets) |
| 7 | Seed data importer | Message | seeded conversation messages cascaded with tickets | scrive | src/Backend/Data/AppDbContext.cs:69 | foreach (var message in ticket.Messages) |
| 8 | Seed data importer | Product embedding | product vector records upserted into Qdrant products collection | scrive | src/Backend/Services/ProductSemanticSearch.cs:51 | semanticMemory.UpsertBatchAsync(ProductCollectionName |
| 9 | Seed data importer | Manual chunk | manual paragraph embeddings upserted in batches into Qdrant manuals collection | scrive | src/Backend/Services/ProductManualSemanticSearch.cs:97 | semanticMemory.UpsertBatchAsync(ManualCollectionName |
| 10 | Seed data importer | Manual blob container | extracted PDF manual files uploaded from manuals.zip | scrive | src/Backend/Services/ProductManualSemanticSearch.cs:72 | blobClient.UploadBlobAsync(file.FullName, fileStream) |
| 11 | Manual blob container | Azure Blob Storage | PDF blobs persisted in manuals container | scrive | src/Backend/Services/ProductManualSemanticSearch.cs:65 | blobClient.CreateIfNotExistsAsync() |

### Background ticket summarization and sentiment scoring

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Ticket summarizer, Ticket, Message, Product, Chat completion client pipeline, Ticket update channel |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Ticket summarizer | UpdateSummary triggered after ticket creation or message post |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Ticket | ShortSummary, LongSummary, and CustomerSatisfaction updated in PostgreSQL |
| message published | Ticket update channel | Live UI update broadcast on ticket:{ticketId} |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Ticket | Ticket summarizer | ticket context loaded in background DI scope | legge | src/Backend/Services/TicketSummarizer.cs:52 | db.Tickets |
| 2 | Product | Ticket summarizer | product brand and model included in prompt | legge | src/Backend/Services/TicketSummarizer.cs:53 | .Include(t => t.Product) |
| 3 | Message | Ticket summarizer | full customer and support message log formatted for LLM | legge | src/Backend/Services/TicketSummarizer.cs:54 | .Include(t => t.Messages) |
| 4 | Ticket summarizer | Chat completion client pipeline | structured JSON summarization and satisfaction prompt | chiama | src/Backend/Services/TicketSummarizer.cs:106 | chatClient.GetResponseAsync<Response>(prompt) |
| 5 | Ticket summarizer | Ticket | updated ShortSummary, LongSummary, and CustomerSatisfaction columns | scrive | src/Backend/Services/TicketSummarizer.cs:120 | ExecuteUpdateAsync |
| 6 | Ticket summarizer | Ticket update channel | Updated event published to Redis channel ticket:{ticketId} | scrive | src/Backend/Services/TicketSummarizer.cs:125 | PublishAsync( |

### OpenTelemetry telemetry export

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Backend API, Customer Web UI, Staff Web UI, Identity Server, OpenTelemetry and health defaults, Aspire Dashboard |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | OpenTelemetry and health defaults | AddServiceDefaults invoked by Backend, CustomerWebUI, StaffWebUI, and IdentityServer |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Aspire Dashboard | Structured logs, distributed traces, and AI/HTTP metrics visible in Aspire Dashboard |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Backend API | OpenTelemetry and health defaults | ASP.NET Core, HTTP, runtime, and AI telemetry registration | chiama | src/Backend/Program.cs:14 | builder.AddServiceDefaults() |
| 2 | Customer Web UI | OpenTelemetry and health defaults | ASP.NET Core, HTTP, and runtime telemetry registration | chiama | src/CustomerWebUI/Program.cs:15 | builder.AddServiceDefaults() |
| 3 | Staff Web UI | OpenTelemetry and health defaults | ASP.NET Core, HTTP, and runtime telemetry registration | chiama | src/StaffWebUI/Program.cs:12 | builder.AddServiceDefaults() |
| 4 | Identity Server | OpenTelemetry and health defaults | ASP.NET Core, HTTP, and runtime telemetry registration | chiama | src/IdentityServer/Program.cs:14 | builder.AddServiceDefaults() |
| 5 | OpenTelemetry and health defaults | Aspire Dashboard | OTLP logs, traces, and metrics exported when OTEL_EXPORTER_OTLP_ENDPOINT is set | trasferisce | src/ServiceDefaults/Extensions.cs:70 | UseOtlpExporter() |

### Synthetic dataset generation and ingestion

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Data Generator, Azure OpenAI, Data Ingestor, Seed data files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Data Generator | dotnet run in seeddata/DataGenerator |
| comando | Data Ingestor | dotnet run -- <generatedDataPath> in src/DataIngestor |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Seed data files | Updated seeddata/dev JSON datasets and manuals.zip ready for Backend import |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Data Generator | offline synthetic data generation run | attiva | seeddata/DataGenerator/Program.cs:13 | new CategoryGenerator(services).GenerateAsync() |
| 2 | Data Generator | Azure OpenAI | prompts generating categories, products, manual TOCs/text, tickets, threads, summaries, and Q&A | chiama | seeddata/DataGenerator/ChatCompletionServiceExtensions.cs:29 | new AzureOpenAIClient( |
| 3 | Developer | Data Ingestor | DataIngestor run pointing to generated output folder | attiva | src/DataIngestor/Program.cs:23 | var generatedDataPath = args.Length > 0 ? args[0] : null |
| 4 | Data Ingestor | Seed data files | ingested JSON files with local embeddings and manuals.zip written to seeddata/dev | scrive | src/DataIngestor/ManualIngestor.cs:55 | manual-chunks.json |

### End-to-end Playwright test execution

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Playwright E2E tests, Aspire AppHost, Chat completion test cache, Staff tickets list, Staff AI assistant panel |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Playwright E2E tests | dotnet test test/E2ETest |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Playwright E2E tests | xUnit pass/fail verdict for StaffWebUI listing and AI assistant flows |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Playwright E2E tests | dotnet test execution of E2ETest xUnit suite | attiva | test/E2ETest/TicketsListTest.cs:12 | [Fact] |
| 2 | Playwright E2E tests | Aspire AppHost | DistributedApplicationTestingBuilder launch with E2E_TEST=true | chiama | test/E2ETest/Infrastructure/AppHostFixture.cs:25 | DistributedApplicationTestingBuilder.CreateAsync<Projects.AppHost>() |
| 3 | Playwright E2E tests | Chat completion test cache | E2E_TEST_CHAT_COMPLETION_CACHE_DIR pointing to test/E2ETest/ChatCompletionCache | usa | test/E2ETest/Infrastructure/AppHostFixture.cs:23 | E2E_TEST_CHAT_COMPLETION_CACHE_DIR |
| 4 | Playwright E2E tests | Staff tickets list | headless Chromium login as bob and ticket filter assertions | chiama | test/E2ETest/TicketsListTest.cs:15 | app.StaffWebUI.ResolveUrlAsync("/") |
| 5 | Playwright E2E tests | Staff AI assistant panel | assistant prompt submission and manual citation link verification on /ticket/1 | chiama | test/E2ETest/TicketAssistantTest.cs:43 | app.StaffWebUI.ResolveUrlAsync("/ticket/1") |

### AI assistant quality evaluation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Assistant Evaluator, AI evaluation tests, Seed data files, Backend and inference HTTP clients, Assistant API, Azure OpenAI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Assistant Evaluator | dotnet run --project src/Evaluator |
| comando | AI evaluation tests | dotnet test test/EvaluationTests |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Assistant Evaluator | Scores and durations written to log.txt and console |
| state change | AI evaluation tests | Evaluation results written to disk reporting cache for dotnet aieval report |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Assistant Evaluator | standalone evaluation CLI run | attiva | src/Evaluator/Program.cs:33 | LoadEvaluationQuestions() |
| 2 | Developer | AI evaluation tests | dotnet test test/EvaluationTests run | attiva | test/EvaluationTests/README.md:7 | dotnet test |
| 3 | Seed data files | Assistant Evaluator | grounded dev evaluation questions from seeddata/dev/evalquestions.json | legge | src/Evaluator/Program.cs:142 | File.ReadAllText(questionDataPath) |
| 4 | Seed data files | AI evaluation tests | grounded test evaluation questions from seeddata/test/evalquestions.json | legge | test/EvaluationTests/EvaluationTests.cs:46 | File.ReadAllText(questionDataPath) |
| 5 | Assistant Evaluator | Backend and inference HTTP clients | batch assistant questions sent via StaffBackendClient | chiama | src/Evaluator/Program.cs:154 | backend.AssistantChatAsync |
| 6 | AI evaluation tests | Backend and inference HTTP clients | evaluation scenario questions sent via StaffBackendClient | chiama | test/EvaluationTests/EvaluationTests.cs:156 | backend!.AssistantChatAsync |
| 7 | Backend and inference HTTP clients | Assistant API | POST /api/assistant/chat requests to running Backend | chiama | src/ServiceDefaults/Clients/Backend/StaffBackendClient.cs:21 | /api/assistant/chat |
| 8 | Assistant Evaluator | Azure OpenAI | LLM-as-a-judge batch scoring prompt | chiama | src/Evaluator/Program.cs:117 | chatCompletion.GetResponseAsync(prompt |
| 9 | AI evaluation tests | Azure OpenAI | Microsoft.Extensions.AI.Evaluation quality metrics (coherence, fluency, groundedness, RTC, answer score) | chiama | test/EvaluationTests/EvaluationTests.cs:175 | scenario.EvaluateAsync |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | no |
| integrazioni esterne | yes |
| comunicazioni | yes |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| dotnet-project | src/AppHost | src/AppHost/AppHost.csproj |
| dotnet-project | src/Backend | src/Backend/Backend.csproj |
| dotnet-project | src/CustomerWebUI | src/CustomerWebUI/CustomerWebUI.csproj |
| dotnet-project | src/StaffWebUI | src/StaffWebUI/StaffWebUI.csproj |
| dotnet-project | src/IdentityServer | src/IdentityServer/IdentityServer.csproj |
| dotnet-project | src/ServiceDefaults | src/ServiceDefaults/ServiceDefaults.csproj |
| dotnet-project | src/DataIngestor | src/DataIngestor/DataIngestor.csproj |
| dotnet-project | src/Evaluator | src/Evaluator/Evaluator.csproj |
| python-project | src/PythonInference | src/PythonInference/requirements.txt |
| dotnet-project | seeddata/DataGenerator | seeddata/DataGenerator/DataGenerator.csproj |
| dotnet-project | test/E2ETest | test/E2ETest/E2ETest.csproj |
| dotnet-project | test/EvaluationTests | test/EvaluationTests/EvaluationTests.csproj |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | description | test |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AppHost | module | service |  | yes | src/AppHost | dotnet | src/AppHost/AppHost.csproj |  | csharp, json | `[{"tool": "dotnet", "version": "net8.0", "declared_in": "src/AppHost/AppHost.csproj:5"}]` | csharp, dotnet, aspire, docker, postgresql, qdrant, redis, azure-blob-storage, azurite, ollama, uvicorn | `{"command": "dotnet run --project src/AppHost", "declared_in": "README.md:80", "port": 17191}` | The .NET Aspire AppHost that starts the whole system: PostgreSQL, Qdrant, Redis, Ollama, Azurite, the Python inference service, the backend, the identity server and both web UIs. |  |
| Backend | module | service |  | yes | src/Backend | dotnet | src/Backend/Backend.csproj |  | csharp, json | `[{"tool": "dotnet", "version": "net8.0", "declared_in": "src/Backend/Backend.csproj:4"}]` | csharp, dotnet, aspnetcore, efcore, npgsql, postgresql, qdrant, redis, azure-blob-storage, semantic-kernel, smart-components, jwt-bearer, microsoft-extensions-ai, polly | `{"command": "dotnet run", "declared_in": "src/Backend/Properties/launchSettings.json:25", "port": 7223}` | ASP.NET Core minimal API that serves tickets, products, manuals and the AI support assistant. |  |
| CustomerWebUI | module | app | web | yes | src/CustomerWebUI | dotnet | src/CustomerWebUI/CustomerWebUI.csproj |  | csharp, razor, css, json | `[{"tool": "dotnet", "version": "net8.0", "declared_in": "src/CustomerWebUI/CustomerWebUI.csproj:4"}]` | csharp, dotnet, aspnetcore, blazor, smart-components, openid-connect | `{"command": "dotnet run", "declared_in": "src/CustomerWebUI/Properties/launchSettings.json:8", "port": 7220}` | Blazor server-rendered site where customers open and follow support tickets. |  |
| StaffWebUI | module | app | web | yes | src/StaffWebUI | dotnet | src/StaffWebUI/StaffWebUI.csproj |  | csharp, razor, javascript, html, css, json | `[{"tool": "dotnet", "version": "net8.0", "declared_in": "src/StaffWebUI/StaffWebUI.csproj:4"}]` | csharp, dotnet, aspnetcore, blazor, fluentui-blazor, quickgrid, stateful-reconnection, redis, openid-connect, pdfjs | `{"command": "dotnet run", "declared_in": "src/StaffWebUI/Properties/launchSettings.json:8", "port": 7273}` | Interactive Blazor app where support staff triage tickets with the AI assistant. |  |
| IdentityServer | module | app | web | yes | src/IdentityServer | dotnet | src/IdentityServer/IdentityServer.csproj |  | csharp, razor, javascript, css, scss, json | `[{"tool": "dotnet", "version": "net8.0", "declared_in": "src/IdentityServer/IdentityServer.csproj:4"}]` | csharp, dotnet, aspnetcore, razor-pages, duende-identityserver, openid-connect, oauth2, serilog | `{"command": "dotnet run", "declared_in": "src/IdentityServer/Properties/launchSettings.json:9", "port": 7275}` | Duende IdentityServer that signs in customers and staff through OpenID Connect. |  |
| ServiceDefaults | module | library |  | no | src/ServiceDefaults | dotnet | src/ServiceDefaults/ServiceDefaults.csproj |  | csharp | `[{"tool": "dotnet", "version": "net8.0", "declared_in": "src/ServiceDefaults/ServiceDefaults.csproj:4"}]` | csharp, dotnet, aspire, opentelemetry, microsoft-extensions-ai, ollama, openai, azure-openai, identitymodel, service-discovery, http-resilience |  | Shared Aspire service defaults, telemetry, AI client setup and typed backend clients. |  |
| DataIngestor | support | tooling |  | no | src/DataIngestor | dotnet | src/DataIngestor/DataIngestor.csproj |  | csharp | `[{"tool": "dotnet", "version": "net8.0", "declared_in": "src/DataIngestor/DataIngestor.csproj:5"}]` | csharp, dotnet, pdfpig, semantic-kernel, smart-components, aspire |  | Offline pipeline that turns the generated sample data into the seed JSON files the backend imports. |  |
| Evaluator | support | benchmark |  | no | src/Evaluator | dotnet | src/Evaluator/Evaluator.csproj |  | csharp, json | `[{"tool": "dotnet", "version": "net8.0", "declared_in": "src/Evaluator/Evaluator.csproj:5"}]` | csharp, dotnet, azure-openai, microsoft-extensions-ai |  | Console program that scores the AI assistant's answers against evaluation questions. |  |
| PythonInference | module | service |  | yes | src/PythonInference | pip | src/PythonInference/requirements.txt |  | python | `[{"tool": "python", "version": "3.12.5", "declared_in": "README.md:33"}]` | python, fastapi, uvicorn, pydantic, pytorch, transformers, sentence-transformers, huggingface | `{"command": "python -m uvicorn main:app", "declared_in": "src/AppHost/Python/PythonUvicornAppResourceBuilderExtensions.cs:8", "port": 62394}` | FastAPI service that runs the classification and embedding models used by the backend. |  |
| DataGenerator | support | tooling |  | no | seeddata/DataGenerator | dotnet | seeddata/DataGenerator/DataGenerator.csproj |  | csharp, json | `[{"tool": "dotnet", "version": "net8.0", "declared_in": "seeddata/DataGenerator/DataGenerator.csproj:5"}]` | csharp, dotnet, azure-openai, microsoft-extensions-ai, markdown2pdf, smart-components |  | Console program that generates the fictional sample products, manuals, customers and tickets with an LLM. |  |
| E2ETest | support | test |  | no | test/E2ETest | dotnet | test/E2ETest/E2ETest.csproj |  | csharp, json | `[{"tool": "dotnet", "version": "net8.0", "declared_in": "test/E2ETest/E2ETest.csproj:5"}]` | csharp, dotnet, xunit, playwright, aspire-testing |  | Playwright end-to-end tests that start the system through the AppHost and drive the staff web UI. | `{"command": "dotnet test", "declared_in": "test/E2ETest/E2ETest.csproj:10", "runner": "xunit", "source": "convention"}` |
| EvaluationTests | support | test |  | no | test/EvaluationTests | dotnet | test/EvaluationTests/EvaluationTests.csproj |  | csharp, json | `[{"tool": "dotnet", "version": "net8.0", "declared_in": "test/EvaluationTests/EvaluationTests.csproj:4"}]` | csharp, dotnet, xunit, azure-openai, azure-identity, microsoft-extensions-ai-evaluation |  | xUnit tests that evaluate the backend assistant's answers with Microsoft.Extensions.AI.Evaluation. | `{"command": "dotnet test", "declared_in": "test/EvaluationTests/README.md:7", "runner": "xunit", "source": "project"}` |

## 7. Edges between modules

| kind | from | to | declared_in | via |
| --- | --- | --- | --- | --- |
| project-reference | AppHost | Backend | src/AppHost/AppHost.csproj:21 |  |
| project-reference | AppHost | CustomerWebUI | src/AppHost/AppHost.csproj:22 |  |
| project-reference | AppHost | IdentityServer | src/AppHost/AppHost.csproj:23 |  |
| project-reference | AppHost | StaffWebUI | src/AppHost/AppHost.csproj:24 |  |
| dependency | AppHost | PythonInference | src/AppHost/Program.cs:46 | aspire-resource |
| project-reference | Backend | ServiceDefaults | src/Backend/Backend.csproj:21 |  |
| project-reference | CustomerWebUI | Backend | src/CustomerWebUI/CustomerWebUI.csproj:15 |  |
| project-reference | CustomerWebUI | ServiceDefaults | src/CustomerWebUI/CustomerWebUI.csproj:16 |  |
| project-reference | StaffWebUI | ServiceDefaults | src/StaffWebUI/StaffWebUI.csproj:21 |  |
| project-reference | IdentityServer | ServiceDefaults | src/IdentityServer/IdentityServer.csproj:15 |  |
| project-reference | DataIngestor | Backend | src/DataIngestor/DataIngestor.csproj:15 |  |
| project-reference | DataIngestor | Evaluator | src/DataIngestor/DataIngestor.csproj:16 |  |
| project-reference | Evaluator | Backend | src/Evaluator/Evaluator.csproj:12 |  |
| project-reference | Evaluator | ServiceDefaults | src/Evaluator/Evaluator.csproj:13 |  |
| project-reference | E2ETest | AppHost | test/E2ETest/E2ETest.csproj:25 |  |
| project-reference | E2ETest | ServiceDefaults | test/E2ETest/E2ETest.csproj:26 |  |
| project-reference | EvaluationTests | Backend | test/EvaluationTests/EvaluationTests.csproj:13 |  |
| project-reference | EvaluationTests | ServiceDefaults | test/EvaluationTests/EvaluationTests.csproj:14 |  |

## 8. External services and projects

| type | declared_in | registry | used_by |
| --- | --- | --- | --- |
| database | src/AppHost/Program.cs:13, src/Backend/Program.cs:16 | postgresql | src/Backend/Data/AppDbContext.cs::AppDbContext, src/Backend/Api/TicketApi.cs::TicketApi, src/Backend/Api/TicketMessagingApi.cs::TicketMessagingApi, src/Backend/Api/AssistantApi.cs::AssistantApi, src/Backend/Api/CatalogApi.cs::CatalogApi, src/Backend/Services/TicketSummarizer.cs::TicketSummarizer |
| database | src/AppHost/Program.cs:18, src/Backend/Program.cs:18, src/ServiceDefaults/Clients/QdrantHttpClientExtensions.cs:16 | qdrant | src/Backend/Services/ProductSemanticSearch.cs::ProductSemanticSearch, src/Backend/Services/ProductManualSemanticSearch.cs::ProductManualSemanticSearch |
| coda | src/AppHost/Program.cs:49, src/Backend/Program.cs:32, src/StaffWebUI/Program.cs:51 | redis | src/Backend/Api/TicketApi.cs::UpdateTicketAsync, src/Backend/Services/TicketSummarizer.cs::UpdateSummaryAsync, src/StaffWebUI/Components/Pages/RedisSubscribingComponent.cs::RedisSubscribingComponent |
| servizio o API | src/AppHost/Program.cs:32, src/Backend/Program.cs:29 | azure.blobstorage | src/Backend/Api/CatalogApi.cs::GetManualPdfAsync, src/Backend/Services/ProductManualSemanticSearch.cs::ImportManualFilesSeedDataAsync |
| servizio o API | src/AppHost/Program.cs:27, src/AppHost/Ollama/OllamaResourceExtensions.cs:27, src/ServiceDefaults/Clients/ChatCompletion/ServiceCollectionChatClientExtensions.cs:42 | ollama | src/AppHost/Ollama/OllamaResourceExtensions.cs::OllamaEnsureModelAvailableHook, src/ServiceDefaults/Clients/ChatCompletion/ServiceCollectionChatClientExtensions.cs::AddOllamaChatClient, src/Backend/Api/AssistantApi.cs::GetStreamingChatResponseAsync, src/Backend/Services/TicketSummarizer.cs::UpdateSummaryAsync |
| servizio o API | src/ServiceDefaults/Clients/ChatCompletion/ServiceCollectionChatClientExtensions.cs:88 | openai | src/ServiceDefaults/Clients/ChatCompletion/ServiceCollectionChatClientExtensions.cs::AddOpenAIChatClient |
| servizio o API | src/ServiceDefaults/Clients/ChatCompletion/ServiceCollectionChatClientExtensions.cs:89, seeddata/DataGenerator/ChatCompletionServiceExtensions.cs:29, src/Evaluator/Program.cs:205, test/EvaluationTests/EvaluationTests.cs:31 | azure.openai | src/ServiceDefaults/Clients/ChatCompletion/ServiceCollectionChatClientExtensions.cs::AddOpenAIChatClient, seeddata/DataGenerator/ChatCompletionServiceExtensions.cs::AddOpenAIChatCompletion, src/Evaluator/Program.cs::GetChatCompletionService, test/EvaluationTests/EvaluationTests.cs::EvaluationTests |
| servizio o API | src/PythonInference/routers/classifier.py:6, src/PythonInference/routers/embedder.py:6 | huggingface | src/PythonInference/routers/classifier.py::classify_text, src/PythonInference/routers/embedder.py::embed_sentences |
| altro | src/AppHost/Program.cs:13, src/AppHost/Ollama/OllamaResourceExtensions.cs:27, README.md:32 | docker | src/AppHost/Program.cs, src/AppHost/Ollama/OllamaResourceExtensions.cs::AddOllama |

## 9. Entry points

### route

| module | method | path | handler | at | auth | literal |
| --- | --- | --- | --- | --- | --- | --- |
| Backend | POST | /api/assistant/chat | src/Backend/Api/AssistantApi.cs::GetStreamingChatResponseAsync | src/Backend/Api/AssistantApi.cs:17 | StaffApi |  |
| Backend | GET | /manual | src/Backend/Api/CatalogApi.cs::GetManualPdfAsync | src/Backend/Api/CatalogApi.cs:16 | StaffApi |  |
| Backend | GET | /api/categories | src/Backend/Api/CatalogApi.cs::SearchCategoriesAsync | src/Backend/Api/CatalogApi.cs:17 | StaffApi |  |
| Backend | GET | /api/products | src/Backend/Api/CatalogApi.cs::SearchProductsAsync | src/Backend/Api/CatalogApi.cs:18 | StaffApi |  |
| Backend | GET | /api/customer/products | src/Backend/Api/CatalogApi.cs::SearchProductsAsync | src/Backend/Api/CatalogApi.cs:22 | CustomerApi |  |
| Backend | POST | /tickets | src/Backend/Api/TicketApi.cs::ListTicketsAsync | src/Backend/Api/TicketApi.cs:17 | StaffApi |  |
| Backend | GET | /tickets/{ticketId:int} | src/Backend/Api/TicketApi.cs::GetTicketAsync | src/Backend/Api/TicketApi.cs:18 | StaffApi |  |
| Backend | PUT | /api/ticket/{ticketId:int} | src/Backend/Api/TicketApi.cs::UpdateTicketAsync | src/Backend/Api/TicketApi.cs:19 | StaffApi |  |
| Backend | GET | /customer/tickets | src/Backend/Api/TicketApi.cs::ListTicketsAsync | src/Backend/Api/TicketApi.cs:24 | CustomerApi |  |
| Backend | GET | /customer/tickets/{ticketId:int} | src/Backend/Api/TicketApi.cs::GetTicketAsync | src/Backend/Api/TicketApi.cs:28 | CustomerApi |  |
| Backend | POST | /customer/tickets/create | src/Backend/Api/TicketApi.cs::CreateTicketAsync | src/Backend/Api/TicketApi.cs:32 | CustomerApi |  |
| Backend | PUT | /api/customer/ticket/{ticketId:int}/close | src/Backend/Api/TicketApi.cs::CloseTicketAsync | src/Backend/Api/TicketApi.cs:35 | CustomerApi |  |
| Backend | POST | /api/ticket/{ticketId}/message | src/Backend/Api/TicketMessagingApi.cs::PostMessageAsync | src/Backend/Api/TicketMessagingApi.cs:12 | StaffApi |  |
| Backend | POST | /api/customer/ticket/{ticketId}/message | src/Backend/Api/TicketMessagingApi.cs::PostMessageAsync | src/Backend/Api/TicketMessagingApi.cs:18 | CustomerApi |  |
| CustomerWebUI | POST | /api/product-search | src/CustomerWebUI/Program.cs | src/CustomerWebUI/Program.cs:65 |  | api/product-search |
| CustomerWebUI | POST | /user/signout | src/CustomerWebUI/Program.cs | src/CustomerWebUI/Program.cs:72 |  |  |
| StaffWebUI | GET | /manual | src/StaffWebUI/Program.cs | src/StaffWebUI/Program.cs:74 |  |  |
| StaffWebUI | GET | /user/signout | src/StaffWebUI/Program.cs | src/StaffWebUI/Program.cs:80 |  |  |
| PythonInference | POST | /classify | src/PythonInference/routers/classifier.py::classify_text | src/PythonInference/routers/classifier.py:13 |  |  |
| PythonInference | POST | /embed | src/PythonInference/routers/embedder.py::embed_sentences | src/PythonInference/routers/embedder.py:11 |  |  |
| ServiceDefaults | GET | /health | src/ServiceDefaults/Extensions.cs::MapDefaultEndpoints | src/ServiceDefaults/Extensions.cs:106 |  |  |
| ServiceDefaults | GET | /alive | src/ServiceDefaults/Extensions.cs::MapDefaultEndpoints | src/ServiceDefaults/Extensions.cs:109 |  |  |

### page

| module | template | route | at | static | rendered_by |
| --- | --- | --- | --- | --- | --- |
| CustomerWebUI | src/CustomerWebUI/Components/Pages/Home.razor | / | src/CustomerWebUI/Components/Pages/Home.razor:1 |  |  |
| CustomerWebUI | src/CustomerWebUI/Components/Pages/Support/TicketList.razor | /support | src/CustomerWebUI/Components/Pages/Support/TicketList.razor:1 |  |  |
| CustomerWebUI | src/CustomerWebUI/Components/Pages/Support/TicketCreate.razor | /support/new | src/CustomerWebUI/Components/Pages/Support/TicketCreate.razor:1 |  |  |
| CustomerWebUI | src/CustomerWebUI/Components/Pages/Support/Ticket.razor | /support/tickets/{TicketId:int} | src/CustomerWebUI/Components/Pages/Support/Ticket.razor:1 |  |  |
| CustomerWebUI | src/CustomerWebUI/Components/Pages/Error.razor | /Error | src/CustomerWebUI/Components/Pages/Error.razor:1 |  |  |
| StaffWebUI | src/StaffWebUI/Components/Pages/Tickets/Tickets.razor | / | src/StaffWebUI/Components/Pages/Tickets/Tickets.razor:1 |  |  |
| StaffWebUI | src/StaffWebUI/Components/Pages/Ticket/Ticket.razor | /ticket/{ticketId:int} | src/StaffWebUI/Components/Pages/Ticket/Ticket.razor:1 |  |  |
| StaffWebUI | src/StaffWebUI/Components/Pages/Account/AccessDenied.razor | /Account/AccessDenied | src/StaffWebUI/Components/Pages/Account/AccessDenied.razor:1 |  |  |
| StaffWebUI | src/StaffWebUI/Components/Pages/Error.razor | /Error | src/StaffWebUI/Components/Pages/Error.razor:1 |  |  |
| StaffWebUI |  | /manual.html | src/StaffWebUI/wwwroot/manual.html:1 | src/StaffWebUI/wwwroot/manual.html |  |
| IdentityServer | src/IdentityServer/Pages/Account/Login/Index.cshtml | /Account/Login | src/IdentityServer/Pages/Account/Login/Index.cshtml:1 |  | src/IdentityServer/Pages/Account/Login/Index.cshtml.cs::Index |
| IdentityServer | src/IdentityServer/Pages/Account/Logout/Index.cshtml | /Account/Logout | src/IdentityServer/Pages/Account/Logout/Index.cshtml:1 |  | src/IdentityServer/Pages/Account/Logout/Index.cshtml.cs::Index |
| IdentityServer | src/IdentityServer/Pages/Account/Logout/LoggedOut.cshtml | /Account/Logout/LoggedOut | src/IdentityServer/Pages/Account/Logout/LoggedOut.cshtml:1 |  | src/IdentityServer/Pages/Account/Logout/LoggedOut.cshtml.cs::LoggedOut |
| IdentityServer | src/IdentityServer/Pages/Account/AccessDenied.cshtml | /Account/AccessDenied | src/IdentityServer/Pages/Account/AccessDenied.cshtml:1 |  | src/IdentityServer/Pages/Account/AccessDenied.cshtml.cs::AccessDeniedModel |
| IdentityServer | src/IdentityServer/Pages/Account/Create/Index.cshtml | /Account/Create | src/IdentityServer/Pages/Account/Create/Index.cshtml:1 |  | src/IdentityServer/Pages/Account/Create/Index.cshtml.cs::Index |
| IdentityServer | src/IdentityServer/Pages/Consent/Index.cshtml | /Consent | src/IdentityServer/Pages/Consent/Index.cshtml:1 |  | src/IdentityServer/Pages/Consent/Index.cshtml.cs::Index |
| IdentityServer | src/IdentityServer/Pages/Grants/Index.cshtml | /Grants | src/IdentityServer/Pages/Grants/Index.cshtml:1 |  | src/IdentityServer/Pages/Grants/Index.cshtml.cs::Index |
| IdentityServer | src/IdentityServer/Pages/Index.cshtml | / | src/IdentityServer/Pages/Index.cshtml:1 |  | src/IdentityServer/Pages/Index.cshtml.cs::Index |

### main

| module | at |
| --- | --- |
| AppHost | src/AppHost/Program.cs:5 |
| Backend | src/Backend/Program.cs:11 |
| CustomerWebUI | src/CustomerWebUI/Program.cs:12 |
| StaffWebUI | src/StaffWebUI/Program.cs:9 |
| IdentityServer | src/IdentityServer/Program.cs:12 |
| PythonInference | src/PythonInference/main.py:4 |
| DataIngestor | src/DataIngestor/Program.cs:23 |
| Evaluator | src/Evaluator/Program.cs:28 |
| DataGenerator | seeddata/DataGenerator/Program.cs:6 |

### event

| module | channel | handler | at | event |
| --- | --- | --- | --- | --- |
| StaffWebUI | ticket:* | src/StaffWebUI/Components/Pages/Tickets/Tickets.razor::OnRedisNotificationAsync | src/StaffWebUI/Components/Pages/Tickets/Tickets.razor:68 |  |
| StaffWebUI | ticket:{TicketId} | src/StaffWebUI/Components/Pages/Ticket/Ticket.razor::OnRedisNotificationAsync | src/StaffWebUI/Components/Pages/Ticket/Ticket.razor:64 |  |
| AppHost |  | src/AppHost/Ollama/OllamaResourceExtensions.cs::AfterEndpointsAllocatedAsync | src/AppHost/Ollama/OllamaResourceExtensions.cs:78 | AfterEndpointsAllocatedAsync |

### test

| module | symbol | at |
| --- | --- | --- |
| E2ETest | test/E2ETest/TicketsListTest.cs::HasPageTitle | test/E2ETest/TicketsListTest.cs:13 |
| E2ETest | test/E2ETest/TicketsListTest.cs::ShowsOpenTicketsButNotClosedOnes | test/E2ETest/TicketsListTest.cs:21 |
| E2ETest | test/E2ETest/TicketsListTest.cs::CanSwitchToShowClosedTickets | test/E2ETest/TicketsListTest.cs:31 |
| E2ETest | test/E2ETest/TicketAssistantTest.cs::OffersOptionsToCheckManualAndWriteReply | test/E2ETest/TicketAssistantTest.cs:19 |
| E2ETest | test/E2ETest/TicketAssistantTest.cs::CanAnswerQuestionAboutTicket | test/E2ETest/TicketAssistantTest.cs:30 |
| E2ETest | test/E2ETest/TicketAssistantTest.cs::CanSearchManualToGetAnswer | test/E2ETest/TicketAssistantTest.cs:41 |
| EvaluationTests | test/EvaluationTests/EvaluationTests.cs::EvaluateQuestionsInALoop | test/EvaluationTests/EvaluationTests.cs:80 |
| EvaluationTests | test/EvaluationTests/EvaluationTests.cs::EvaluateQuestionsWithMemberData | test/EvaluationTests/EvaluationTests.cs:100 |
| EvaluationTests | test/EvaluationTests/EvaluationTests.cs::EvaluateQuestion_HowToAccessEssentials | test/EvaluationTests/EvaluationTests.cs:110 |
| EvaluationTests | test/EvaluationTests/EvaluationTests.cs::EvaluateQuestion_WhatAreTheOverheatingPrecautions | test/EvaluationTests/EvaluationTests.cs:124 |
| EvaluationTests | test/EvaluationTests/EvaluationTests.cs::EvaluateQuestion_Summit3000TrekkingBackpackStrapAdjustment | test/EvaluationTests/EvaluationTests.cs:139 |

## 10. Routes and their callers

| module | method | path | caller | handler |
| --- | --- | --- | --- | --- |
| Backend | POST | /customer/tickets/create | src/ServiceDefaults/Clients/Backend/CustomerBackendClient.cs:9 | src/Backend/Api/TicketApi.cs::CreateTicketAsync |
| Backend | GET | /customer/tickets | src/ServiceDefaults/Clients/Backend/CustomerBackendClient.cs:12 | src/Backend/Api/TicketApi.cs::ListTicketsAsync |
| Backend | GET | /customer/tickets/{ticketId:int} | src/ServiceDefaults/Clients/Backend/CustomerBackendClient.cs:15 | src/Backend/Api/TicketApi.cs::GetTicketAsync |
| Backend | POST | /api/customer/ticket/{ticketId}/message | src/ServiceDefaults/Clients/Backend/CustomerBackendClient.cs:18 | src/Backend/Api/TicketMessagingApi.cs::PostMessageAsync |
| Backend | PUT | /api/customer/ticket/{ticketId:int}/close | src/ServiceDefaults/Clients/Backend/CustomerBackendClient.cs:21 | src/Backend/Api/TicketApi.cs::CloseTicketAsync |
| Backend | GET | /api/customer/products | src/ServiceDefaults/Clients/Backend/CustomerBackendClient.cs:24 | src/Backend/Api/CatalogApi.cs::SearchProductsAsync |
| Backend | POST | /tickets | src/ServiceDefaults/Clients/Backend/StaffBackendClient.cs:12 | src/Backend/Api/TicketApi.cs::ListTicketsAsync |
| Backend | GET | /tickets/{ticketId:int} | src/ServiceDefaults/Clients/Backend/StaffBackendClient.cs:17 | src/Backend/Api/TicketApi.cs::GetTicketAsync |
| Backend | POST | /api/assistant/chat | src/ServiceDefaults/Clients/Backend/StaffBackendClient.cs:21 | src/Backend/Api/AssistantApi.cs::GetStreamingChatResponseAsync |
| Backend | GET | /manual | src/ServiceDefaults/Clients/Backend/StaffBackendClient.cs:38 | src/Backend/Api/CatalogApi.cs::GetManualPdfAsync |
| Backend | POST | /api/ticket/{ticketId}/message | src/ServiceDefaults/Clients/Backend/StaffBackendClient.cs:45 | src/Backend/Api/TicketMessagingApi.cs::PostMessageAsync |
| Backend | PUT | /api/ticket/{ticketId:int} | src/ServiceDefaults/Clients/Backend/StaffBackendClient.cs:50 | src/Backend/Api/TicketApi.cs::UpdateTicketAsync |
| Backend | GET | /api/categories | src/ServiceDefaults/Clients/Backend/StaffBackendClient.cs:55 | src/Backend/Api/CatalogApi.cs::SearchCategoriesAsync |
| Backend | GET | /api/categories | src/ServiceDefaults/Clients/Backend/StaffBackendClient.cs:60 | src/Backend/Api/CatalogApi.cs::SearchCategoriesAsync |
| Backend | GET | /api/products | src/ServiceDefaults/Clients/Backend/StaffBackendClient.cs:65 | src/Backend/Api/CatalogApi.cs::SearchProductsAsync |
| PythonInference | POST | /classify | src/ServiceDefaults/Clients/PythonInference/PythonInferenceClient.cs:9 | src/PythonInference/routers/classifier.py::classify_text |
| CustomerWebUI | POST | /api/product-search | src/CustomerWebUI/Components/Pages/Support/TicketCreate.razor:38 | src/CustomerWebUI/Program.cs |
| CustomerWebUI | POST | /user/signout | src/CustomerWebUI/Components/Layout/UserMenu.razor:11 | src/CustomerWebUI/Program.cs |
| StaffWebUI | GET | /manual | src/StaffWebUI/wwwroot/manual.html:12 | src/StaffWebUI/Program.cs |
| StaffWebUI | GET | /user/signout | src/StaffWebUI/Components/Layout/LoginDisplay.razor:12 | src/StaffWebUI/Program.cs |
| StaffWebUI | GET | /user/signout | src/StaffWebUI/Components/Pages/Account/AccessDenied.razor:9 | src/StaffWebUI/Program.cs |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| postgresql | EF Core Npgsql connection to backenddb | src/Backend/Program.cs:16 |
| qdrant | Semantic Kernel vector search over products collection | src/Backend/Services/ProductSemanticSearch.cs:15 |
| qdrant | Direct HTTP POST collections/manuals/points/search with productId payload filter | src/Backend/Services/ProductManualSemanticSearch.cs:29 |
| qdrant | Batch upsert of manual chunk vectors at startup | src/Backend/Services/ProductManualSemanticSearch.cs:97 |
| azure.blobstorage | Stream manual PDF blob from manuals container | src/Backend/Api/CatalogApi.cs:78 |
| azure.blobstorage | Upload extracted PDF manuals from manuals.zip at startup | src/Backend/Services/ProductManualSemanticSearch.cs:72 |
| redis | Publish Updated notification to ticket:{ticketId} | src/Backend/Api/TicketApi.cs:150 |
| redis | Publish Updated notification after summary refresh | src/Backend/Services/TicketSummarizer.cs:125 |
| redis | Subscribe to ticket:* and ticket:{TicketId} pub/sub notifications | src/StaffWebUI/Components/Pages/RedisSubscribingComponent.cs:43 |
| ollama | GET /api/tags to inspect locally installed Ollama models | src/AppHost/Ollama/OllamaResourceExtensions.cs:98 |
| ollama | POST /api/pull to download missing Ollama model | src/AppHost/Ollama/OllamaResourceExtensions.cs:142 |
| ollama | OllamaChatClient LLM completion requests | src/ServiceDefaults/Clients/ChatCompletion/ServiceCollectionChatClientExtensions.cs:42 |
| openai | OpenAIClient optional chat completion requests | src/ServiceDefaults/Clients/ChatCompletion/ServiceCollectionChatClientExtensions.cs:88 |
| azure.openai | AzureOpenAIClient optional chat completion requests | src/ServiceDefaults/Clients/ChatCompletion/ServiceCollectionChatClientExtensions.cs:89 |
| azure.openai | AzureOpenAIClient synthetic dataset generation | seeddata/DataGenerator/ChatCompletionServiceExtensions.cs:29 |
| azure.openai | AzureOpenAIClient answer grading in Evaluator CLI | src/Evaluator/Program.cs:205 |
| azure.openai | AzureOpenAIClient with DefaultAzureCredential for quality evaluation | test/EvaluationTests/EvaluationTests.cs:31 |
| huggingface | Download cross-encoder/nli-MiniLM2-L6-H768 zero-shot classifier | src/PythonInference/routers/classifier.py:6 |
| huggingface | Download sentence-transformers/all-MiniLM-L6-v2 embedder | src/PythonInference/routers/embedder.py:6 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| postgresql/Customers | PostgreSQL table (EF Core) | src/Backend/Data/AppDbContext.cs:14, src/Backend/Data/Customer.cs:3 | entità | src/Backend/Data/AppDbContext.cs::ImportInitialData | src/Backend/Api/TicketApi.cs::ListTicketsAsync, src/Backend/Api/TicketApi.cs::GetTicketAsync |
| postgresql/Tickets | PostgreSQL table (EF Core) | src/Backend/Data/AppDbContext.cs:16, src/Backend/Data/Ticket.cs:6 | entità | src/Backend/Data/AppDbContext.cs::ImportInitialData, src/Backend/Api/TicketApi.cs::CreateTicketAsync, src/Backend/Api/TicketApi.cs::UpdateTicketAsync, src/Backend/Api/TicketApi.cs::CloseTicketAsync, src/Backend/Services/TicketSummarizer.cs::UpdateSummaryAsync | src/Backend/Api/TicketApi.cs::ListTicketsAsync, src/Backend/Api/TicketApi.cs::GetTicketAsync, src/Backend/Api/TicketMessagingApi.cs::MapTicketMessagingApiEndpoints, src/Backend/Services/TicketSummarizer.cs::UpdateSummaryAsync |
| postgresql/Messages | PostgreSQL table (EF Core) | src/Backend/Data/AppDbContext.cs:18, src/Backend/Data/Message.cs:3 | entità | src/Backend/Data/AppDbContext.cs::ImportInitialData, src/Backend/Api/TicketApi.cs::CreateTicketAsync, src/Backend/Api/TicketMessagingApi.cs::PostMessageAsync | src/Backend/Api/TicketApi.cs::ListTicketsAsync, src/Backend/Api/TicketApi.cs::GetTicketAsync, src/Backend/Services/TicketSummarizer.cs::UpdateSummaryAsync |
| postgresql/ProductCategories | PostgreSQL table (EF Core) | src/Backend/Data/AppDbContext.cs:20, src/Backend/Data/ProductCategory.cs:5 | entità | src/Backend/Data/AppDbContext.cs::ImportInitialData | src/Backend/Api/CatalogApi.cs::SearchCategoriesAsync |
| postgresql/Products | PostgreSQL table (EF Core) | src/Backend/Data/AppDbContext.cs:22, src/Backend/Data/Product.cs:8 | entità | src/Backend/Data/AppDbContext.cs::ImportInitialData | src/Backend/Api/TicketApi.cs::ListTicketsAsync, src/Backend/Api/TicketApi.cs::GetTicketAsync, src/Backend/Api/TicketApi.cs::CreateTicketAsync, src/Backend/Api/AssistantApi.cs::GetStreamingChatResponseAsync, src/Backend/Services/TicketSummarizer.cs::UpdateSummaryAsync |
| qdrant/products | Qdrant vector collection | src/Backend/Services/ProductSemanticSearch.cs:10 | entità | src/Backend/Services/ProductSemanticSearch.cs::ImportProductSeedDataAsync | src/Backend/Services/ProductSemanticSearch.cs::FindProductsAsync |
| qdrant/manuals | Qdrant vector collection | src/Backend/Services/ProductManualSemanticSearch.cs:13, src/Backend/Data/ManualChunk.cs:3 | entità | src/Backend/Services/ProductManualSemanticSearch.cs::ImportManualChunkSeedDataAsync | src/Backend/Services/ProductManualSemanticSearch.cs::SearchAsync |
| azure.blobstorage/manuals | Azure Blob Storage container | src/Backend/Services/ProductManualSemanticSearch.cs:59, src/Backend/Api/CatalogApi.cs:72 | filesystem | src/Backend/Services/ProductManualSemanticSearch.cs::ImportManualFilesSeedDataAsync | src/Backend/Api/CatalogApi.cs::GetManualPdfAsync |
| redis/ticket:* | Redis pub/sub channel family | src/Backend/Api/TicketApi.cs:151, src/Backend/Services/TicketSummarizer.cs:126, src/StaffWebUI/Components/Pages/Tickets/Tickets.razor:68 | coda | src/Backend/Api/TicketApi.cs::UpdateTicketAsync, src/Backend/Services/TicketSummarizer.cs::UpdateSummaryAsync | src/StaffWebUI/Components/Pages/Tickets/Tickets.razor::OnRedisNotificationAsync, src/StaffWebUI/Components/Pages/Ticket/Ticket.razor::OnRedisNotificationAsync |
| filesystem/seeddata | Seed JSON files and manuals.zip | seeddata/dev/tickets.json, seeddata/test/tickets.json | filesystem | src/DataIngestor/Program.cs, src/DataIngestor/ManualIngestor.cs::RunAsync | src/Backend/Data/AppDbContext.cs::ImportInitialData, src/Backend/Services/ProductSemanticSearch.cs::ImportProductSeedDataAsync, src/Backend/Services/ProductManualSemanticSearch.cs::ImportManualFilesSeedDataAsync, src/Backend/Services/ProductManualSemanticSearch.cs::ImportManualChunkSeedDataAsync, src/Evaluator/Program.cs::LoadEvaluationQuestions, test/EvaluationTests/EvaluationTests.cs::LoadEvaluationQuestions |
| filesystem/chat_completion_cache | JSON disk cache for E2E LLM responses | src/ServiceDefaults/Clients/ChatCompletion/TestCachingChatClientBuilderExtensions.cs:35, test/E2ETest/Infrastructure/AppHostFixture.cs:23 | filesystem | src/ServiceDefaults/Clients/ChatCompletion/TestCachingChatClientBuilderExtensions.cs::SetAsync | src/ServiceDefaults/Clients/ChatCompletion/TestCachingChatClientBuilderExtensions.cs::GetAsync |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| src/AppHost/Program.cs:8, test/E2ETest/Infrastructure/AppHostFixture.cs:22 | E2E_TEST | src/AppHost/Program.cs:8 |
| src/AppHost/Program.cs:10, src/AppHost/appsettings.json:9 | Parameters:PostgresPassword | src/AppHost/Program.cs:10 |
| src/AppHost/Ollama/OllamaResourceExtensions.cs:12, src/AppHost/appsettings.Development.json:14 | OllamaModel | src/AppHost/Ollama/OllamaResourceExtensions.cs:13 |
| src/AppHost/Program.cs:58, src/AppHost/Program.cs:65, src/AppHost/Program.cs:69 | IdentityUrl | src/Backend/Program.cs:38, src/CustomerWebUI/Program.cs:36, src/StaffWebUI/Program.cs:34 |
| src/AppHost/Program.cs:59 | ImportInitialDataDir | src/Backend/Program.cs:47 |
| src/AppHost/Program.cs:73 | CustomerWebUIEndpoint | src/IdentityServer/Config.cs:39, src/IdentityServer/Config.cs:40 |
| src/AppHost/Program.cs:74 | StaffWebUIEndpoint | src/IdentityServer/Config.cs:55, src/IdentityServer/Config.cs:56 |
| src/AppHost/Python/PythonUvicornAppResourceBuilderExtensions.cs:9 | UVICORN_PORT | src/AppHost/Python/PythonUvicornAppResourceBuilderExtensions.cs:9 |
| src/AppHost/Ollama/OllamaResourceExtensions.cs:59 | chatcompletion:Type | src/ServiceDefaults/Clients/ChatCompletion/ChatCompletionServiceExtensions.cs:9 |
| src/AppHost/Ollama/OllamaResourceExtensions.cs:60 | chatcompletion:LlmModelName | src/ServiceDefaults/Clients/ChatCompletion/ServiceCollectionChatClientExtensions.cs:21 |
| src/ServiceDefaults/Clients/ChatCompletion/ServiceCollectionChatClientExtensions.cs:59, src/Evaluator/Program.cs:193, seeddata/DataGenerator/ChatCompletionServiceExtensions.cs:17 | ConnectionStrings:chatcompletion | src/ServiceDefaults/Clients/ChatCompletion/ServiceCollectionChatClientExtensions.cs:59, src/Evaluator/Program.cs:193, seeddata/DataGenerator/ChatCompletionServiceExtensions.cs:17 |
| src/ServiceDefaults/Clients/QdrantHttpClientExtensions.cs:18 | ConnectionStrings:vector-db_http | src/ServiceDefaults/Clients/QdrantHttpClientExtensions.cs:18 |
| test/E2ETest/Infrastructure/AppHostFixture.cs:23 | E2E_TEST_CHAT_COMPLETION_CACHE_DIR | src/ServiceDefaults/Clients/ChatCompletion/TestCachingChatClientBuilderExtensions.cs:35 |
| src/ServiceDefaults/Extensions.cs:66 | OTEL_EXPORTER_OTLP_ENDPOINT | src/ServiceDefaults/Extensions.cs:66 |
| test/EvaluationTests/appsettings.json:2 | DeploymentName | test/EvaluationTests/Settings.cs:20 |
| test/EvaluationTests/appsettings.json:3 | ModelName | test/EvaluationTests/Settings.cs:21 |
| test/EvaluationTests/appsettings.json:4 | Endpoint | test/EvaluationTests/Settings.cs:22 |
| test/EvaluationTests/appsettings.json:5 | StorageRootPath | test/EvaluationTests/Settings.cs:23 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | whole_system | targets | from_docs | needs | in_daodan | before | note | shell | surface | configured_in | port | port_in | ports | runner | scope | evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares |  |  | . | dotnet, workload, update | project | dichiarato | README.md:47 | dotnet workload update | Updates installed .NET SDK workloads before installing the .NET Aspire workload. | yes | AppHost, Backend, CustomerWebUI, StaffWebUI, IdentityServer, ServiceDefaults, DataIngestor, Evaluator, DataGenerator, E2ETest, EvaluationTests | yes | `{"tools": [{"name": "dotnet", "at": "README.md:43"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares |  |  | . | dotnet, workload, install, aspire | project | dichiarato | README.md:48 | dotnet workload install aspire | Installs the .NET Aspire SDK workload required to build and launch AppHost. | yes | AppHost, DataIngestor | yes | `{"tools": [{"name": "dotnet", "at": "README.md:43"}]}` | not measured | `[{"root": ".", "argv": ["dotnet", "workload", "update"], "declared_in": "README.md:47"}]` |  |  |  |  |  |  |  |  |  |  |
| prepares |  |  | . | dotnet, restore, eShopSupport.sln | project | dichiarato | README.md:49 | dotnet restore eShopSupport.sln | Restores NuGet packages for all .NET projects in eShopSupport.sln. | yes | AppHost, Backend, CustomerWebUI, StaffWebUI, IdentityServer, ServiceDefaults, DataIngestor, Evaluator, DataGenerator, E2ETest, EvaluationTests | yes | `{"files": [{"name": "eShopSupport.sln", "at": "eShopSupport.sln:2"}, {"name": "Directory.Packages.props", "at": "Directory.Packages.props:3"}, {"name": "nuget.config", "at": "nuget.config:2"}], "tools": [{"name": "dotnet", "at": "README.md:43"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | PythonInference |  | . | pip, install, -r, src/PythonInference/requirements.txt | project | dichiarato | README.md:58 | pip install -r src/PythonInference/requirements.txt | Installs Python dependencies (FastAPI, Uvicorn, PyTorch CUDA 11.8, Transformers, SentenceTransformers) for PythonInference. |  |  | yes | `{"files": [{"name": "src/PythonInference/requirements.txt", "at": "src/PythonInference/requirements.txt:1"}], "tools": [{"name": "python", "at": "README.md:33"}]}` | not measured |  | README.md:64 lists `py -m pip install -r src/PythonInference/requirements.txt` as a Windows fallback. |  |  |  |  |  |  |  |  |  |
| prepares | EvaluationTests |  | . | dotnet, tool, restore | project | dichiarato | test/EvaluationTests/README.md:13 | dotnet tool restore | Restores the local microsoft.extensions.ai.evaluation.console (aieval) dotnet CLI tool. |  |  | yes | `{"files": [{"name": ".config/dotnet-tools.json", "at": ".config/dotnet-tools.json:5"}], "tools": [{"name": "dotnet", "at": "README.md:43"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | E2ETest |  | test/E2ETest | pwsh, -NoProfile, -NoLogo, -NonInteractive, -ExecutionPolicy, Unrestricted, -Command, $(_PlaywrightScript) install chromium --with-deps | project | dichiarato | test/E2ETest/E2ETest.csproj:35 | $(_PlaywrightScript) install chromium --with-deps | Installs Chromium and OS dependencies required by Playwright during E2ETest CoreBuild. |  |  |  | `{"tools": [{"name": "pwsh", "at": "test/E2ETest/E2ETest.csproj:31"}]}` | not measured |  | MSBuild target InstallPlaywrightDeps runs this automatically before CoreBuild using powershell on Windows and pwsh elsewhere. | yes |  |  |  |  |  |  |  |  |
| starts |  | Aspire Dashboard | . | dotnet, run, --project, src/AppHost | project | dichiarato | README.md:80 | dotnet run --project src/AppHost | Starts the entire eShopSupport distributed application and Aspire Dashboard, launching containers and all web/API/Python services. | yes |  | yes | `{"services": [{"name": "docker", "at": "README.md:32"}, {"name": "postgresql", "at": "src/AppHost/Program.cs:13"}, {"name": "qdrant", "at": "src/AppHost/Program.cs:18"}, {"name": "redis", "at": "src/AppHost/Program.cs:49"}, {"name": "azure.blobstorage", "at": "src/AppHost/Program.cs:32"}, {"name": "ollama", "at": "src/AppHost/Program.cs:27"}], "env": [{"name": "Parameters__PostgresPassword", "at": "src/AppHost/Program.cs:10"}, {"name": "OllamaModel", "at": "src/AppHost/Ollama/OllamaResourceExtensions.cs:13"}], "tools": [{"name": "dotnet", "at": "README.md:43"}, {"name": "python", "at": "README.md:33"}, {"name": "docker", "at": "README.md:32"}]}` | not measured | `[{"root": ".", "argv": ["dotnet", "workload", "install", "aspire"], "declared_in": "README.md:48"}, {"root": ".", "argv": ["dotnet", "restore", "eShopSupport.sln"], "declared_in": "README.md:49"}, {"root": ".", "argv": ["pip", "install", "-r", "src/PythonInference/requirements.txt"], "declared_in": "README.md:58"}]` |  |  | web | src/AppHost/Properties/launchSettings.json:8 | 17191 | src/AppHost/Properties/launchSettings.json:8 | `[{"service": "Aspire Dashboard (HTTPS)", "port": 17191, "port_in": "src/AppHost/Properties/launchSettings.json:8"}, {"service": "Aspire Dashboard (HTTP)", "port": 15202, "port_in": "src/AppHost/Properties/launchSettings.json:8"}, {"service": "Backend", "port": 7223, "port_in": "src/Backend/Properties/launchSettings.json:25"}, {"service": "CustomerWebUI", "port": 7220, "port_in": "src/CustomerWebUI/Properties/launchSettings.json:8"}, {"service": "StaffWebUI", "port": 7273, "port_in": "src/StaffWebUI/Properties/launchSettings.json:8"}, {"service": "IdentityServer", "port": 7275, "port_in": "src/IdentityServer/Properties/launchSettings.json:9"}, {"service": "PythonInference", "port": 62394, "port_in": "src/AppHost/Program.cs:47"}, {"service": "Ollama", "port": 11434, "port_in": "src/AppHost/Ollama/OllamaResourceExtensions.cs:26"}]` |  |  |  |
| starts | AppHost | Aspire Dashboard | src/AppHost | dotnet, run | convention | dichiarato | src/AppHost/AppHost.csproj:4 | <OutputType>Exe</OutputType> | Runs the Aspire AppHost project directly from src/AppHost using the https launchSettings profile. |  |  |  | `{"services": [{"name": "docker", "at": "README.md:32"}], "env": [{"name": "Parameters__PostgresPassword", "at": "src/AppHost/Program.cs:10"}, {"name": "OllamaModel", "at": "src/AppHost/Ollama/OllamaResourceExtensions.cs:13"}]}` | not measured |  |  |  | web | src/AppHost/Properties/launchSettings.json:8 | 17191 | src/AppHost/Properties/launchSettings.json:8 |  |  |  |  |
| starts | Backend |  | src/Backend | dotnet, run | convention | dichiarato | src/Backend/Backend.csproj:1 | Sdk="Microsoft.NET.Sdk.Web" | Starts the ASP.NET Core Backend Minimal API standalone on HTTP 5165, its first launch profile (normally launched by AppHost). |  |  |  | `{"services": [{"name": "postgresql", "at": "src/Backend/Program.cs:16"}, {"name": "qdrant", "at": "src/Backend/Program.cs:18"}, {"name": "azure.blobstorage", "at": "src/Backend/Program.cs:29"}, {"name": "redis", "at": "src/Backend/Program.cs:32"}], "env": [{"name": "ConnectionStrings__backenddb", "at": "src/Backend/Program.cs:16"}, {"name": "ConnectionStrings__vector-db_http", "at": "src/ServiceDefaults/Clients/QdrantHttpClientExtensions.cs:18"}, {"name": "ConnectionStrings__eshopsupport-blobs", "at": "src/Backend/Program.cs:29"}, {"name": "ConnectionStrings__redis", "at": "src/Backend/Program.cs:32"}, {"name": "IdentityUrl", "at": "src/Backend/Program.cs:38"}]}` | not measured |  | Requires either chatcompletion__Type=ollama with chatcompletion__LlmModelName (AppHost default) or ConnectionStrings__chatcompletion (OpenAI/Azure OpenAI), otherwise AddChatCompletionService (src/Backend/Program.cs:31) throws InvalidOperationException on startup. |  |  | src/Backend/Properties/launchSettings.json:16 | 5165 | src/Backend/Properties/launchSettings.json:16 |  |  |  |  |
| starts | CustomerWebUI | Customer Web UI | src/CustomerWebUI | dotnet, run | convention | dichiarato | src/CustomerWebUI/CustomerWebUI.csproj:1 | Sdk="Microsoft.NET.Sdk.Web" | Starts the CustomerWebUI Blazor web application standalone on HTTPS 7220 (normally launched by AppHost). |  |  |  | `{"env": [{"name": "IdentityUrl", "at": "src/CustomerWebUI/Program.cs:36"}]}` | not measured |  |  |  | web | src/CustomerWebUI/Properties/launchSettings.json:8 | 7220 | src/CustomerWebUI/Properties/launchSettings.json:8 |  |  |  |  |
| starts | StaffWebUI | Staff Web UI | src/StaffWebUI | dotnet, run | convention | dichiarato | src/StaffWebUI/StaffWebUI.csproj:1 | Sdk="Microsoft.NET.Sdk.Web" | Starts the StaffWebUI Interactive Blazor Server application standalone on HTTPS 7273 (normally launched by AppHost). |  |  |  | `{"services": [{"name": "redis", "at": "src/StaffWebUI/Program.cs:51"}], "env": [{"name": "IdentityUrl", "at": "src/StaffWebUI/Program.cs:34"}, {"name": "ConnectionStrings__redis", "at": "src/StaffWebUI/Program.cs:51"}]}` | not measured |  |  |  | web | src/StaffWebUI/Properties/launchSettings.json:8 | 7273 | src/StaffWebUI/Properties/launchSettings.json:8 |  |  |  |  |
| starts | IdentityServer | Login screen | src/IdentityServer | dotnet, run | convention | dichiarato | src/IdentityServer/IdentityServer.csproj:1 | Sdk="Microsoft.NET.Sdk.Web" | Starts the Duende IdentityServer host and login Razor Pages standalone on HTTPS 7275 (normally launched by AppHost). |  |  |  | `{"env": [{"name": "CustomerWebUIEndpoint", "at": "src/IdentityServer/Config.cs:39"}, {"name": "StaffWebUIEndpoint", "at": "src/IdentityServer/Config.cs:55"}]}` | not measured |  |  |  | web | src/IdentityServer/Properties/launchSettings.json:9 | 7275 | src/IdentityServer/Properties/launchSettings.json:9 |  |  |  |  |
| starts | PythonInference |  | src/PythonInference | python, -m, uvicorn, main:app | project | dichiarato | src/AppHost/Python/PythonUvicornAppResourceBuilderExtensions.cs:8 | .WithArgs("-m", "uvicorn", "main:app") | Starts the Python FastAPI/Uvicorn zero-shot classifier and embedder service (launched by AppHost on port 62394). |  |  |  | `{"env": [{"name": "UVICORN_PORT", "at": "src/AppHost/Python/PythonUvicornAppResourceBuilderExtensions.cs:9"}], "tools": [{"name": "python", "at": "README.md:33"}]}` | not measured |  |  |  |  |  | 62394 | src/AppHost/Program.cs:47 |  |  |  |  |
| starts | DataIngestor |  | src/DataIngestor | dotnet, run, --, ../../seeddata/DataGenerator/output | project | dichiarato | src/DataIngestor/DataIngestor.csproj:9 | <StartArguments>$(SolutionDir)\seeddata\DataGenerator\output</StartArguments> | Runs the offline DataIngestor CLI to chunk generated manual PDFs, compute local embeddings, and write seeddata/dev files. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | Evaluator |  | src/Evaluator | dotnet, run | convention | dichiarato | src/Evaluator/Evaluator.csproj:4 | <OutputType>Exe</OutputType> | Runs the standalone Evaluator CLI against a running IdentityServer (7275) and Backend (7223), grading answers with Azure OpenAI. |  |  |  | `{"services": [{"name": "azure.openai", "at": "src/Evaluator/Program.cs:205"}], "env": [{"name": "ConnectionStrings__chatcompletion", "at": "src/Evaluator/Program.cs:193"}]}` | not measured |  | src/Evaluator/Program.cs:188-190 builds a bare ConfigurationManager that loads only appsettings.json and appsettings.Local.json (not environment variables), so ConnectionStrings:chatcompletion must be set in one of those JSON files. |  |  |  |  |  |  |  |  |  |
| starts | DataGenerator |  | seeddata/DataGenerator | dotnet, run | convention | dichiarato | seeddata/DataGenerator/DataGenerator.csproj:4 | <OutputType>Exe</OutputType> | Runs the offline DataGenerator CLI to synthesize categories, products, manual PDFs, tickets, and evaluation questions using Azure OpenAI. |  |  |  | `{"services": [{"name": "azure.openai", "at": "seeddata/DataGenerator/ChatCompletionServiceExtensions.cs:29"}], "env": [{"name": "ConnectionStrings__chatcompletion", "at": "seeddata/DataGenerator/ChatCompletionServiceExtensions.cs:17"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds |  |  | . | dotnet, build, eShopSupport.sln | convention | dichiarato | eShopSupport.sln:2 | Microsoft Visual Studio Solution File | Builds all .NET projects declared in eShopSupport.sln. | yes |  |  |  | not measured |  | Building E2ETest triggers MSBuild target InstallPlaywrightDeps which installs Chromium via playwright.ps1. |  |  |  |  |  |  |  |  |  |
| builds | AppHost |  | src/AppHost | dotnet, build | convention | dichiarato | src/AppHost/AppHost.csproj:1 | <Project Sdk="Microsoft.NET.Sdk"> | Builds the AppHost .NET Aspire project. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | Backend |  | src/Backend | dotnet, build | convention | dichiarato | src/Backend/Backend.csproj:1 | <Project Sdk="Microsoft.NET.Sdk.Web"> | Builds the Backend ASP.NET Core project. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | CustomerWebUI |  | src/CustomerWebUI | dotnet, build | convention | dichiarato | src/CustomerWebUI/CustomerWebUI.csproj:1 | <Project Sdk="Microsoft.NET.Sdk.Web"> | Builds the CustomerWebUI Blazor project. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | StaffWebUI |  | src/StaffWebUI | dotnet, build | convention | dichiarato | src/StaffWebUI/StaffWebUI.csproj:1 | <Project Sdk="Microsoft.NET.Sdk.Web"> | Builds the StaffWebUI Blazor project. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | IdentityServer |  | src/IdentityServer | dotnet, build | convention | dichiarato | src/IdentityServer/IdentityServer.csproj:1 | <Project Sdk="Microsoft.NET.Sdk.Web"> | Builds the Duende IdentityServer project. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | ServiceDefaults |  | src/ServiceDefaults | dotnet, build | convention | dichiarato | src/ServiceDefaults/ServiceDefaults.csproj:1 | <Project Sdk="Microsoft.NET.Sdk"> | Builds the ServiceDefaults shared class library. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | DataIngestor |  | src/DataIngestor | dotnet, build | convention | dichiarato | src/DataIngestor/DataIngestor.csproj:1 | <Project Sdk="Microsoft.NET.Sdk"> | Builds the DataIngestor console project. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | Evaluator |  | src/Evaluator | dotnet, build | convention | dichiarato | src/Evaluator/Evaluator.csproj:1 | <Project Sdk="Microsoft.NET.Sdk"> | Builds the Evaluator console project. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | DataGenerator |  | seeddata/DataGenerator | dotnet, build | convention | dichiarato | seeddata/DataGenerator/DataGenerator.csproj:1 | <Project Sdk="Microsoft.NET.Sdk"> | Builds the DataGenerator console project. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | E2ETest | Staff Web UI | test/E2ETest | dotnet, test | convention | dichiarato | test/E2ETest/E2ETest.csproj:10 | <IsTestProject>true</IsTestProject> | Runs the xUnit + Playwright Chromium E2E test suite launching AppHost via Aspire.Hosting.Testing against cached LLM responses. |  | AppHost, StaffWebUI, Backend |  | `{"services": [{"name": "docker", "at": "README.md:32"}], "env": [{"name": "E2E_TEST", "at": "test/E2ETest/Infrastructure/AppHostFixture.cs:22"}, {"name": "E2E_TEST_CHAT_COMPLETION_CACHE_DIR", "at": "test/E2ETest/Infrastructure/AppHostFixture.cs:23"}], "tools": [{"name": "dotnet", "at": "README.md:43"}, {"name": "python", "at": "README.md:33"}, {"name": "docker", "at": "README.md:32"}]}` | not measured |  |  |  | web |  | 7273 | src/StaffWebUI/Properties/launchSettings.json:8 |  | xunit | ui | test/E2ETest/TicketsListTest.cs:13, test/E2ETest/TicketAssistantTest.cs:19 |
| tests | EvaluationTests |  | test/EvaluationTests | dotnet, test | project | dichiarato | test/EvaluationTests/README.md:7 | dotnet test | Runs the xUnit AI evaluation test suite against a running eShopSupport stack and Azure OpenAI. |  | Backend | yes | `{"services": [{"name": "azure.openai", "at": "test/EvaluationTests/EvaluationTests.cs:31"}], "env": [{"name": "DeploymentName", "at": "test/EvaluationTests/Settings.cs:20"}, {"name": "ModelName", "at": "test/EvaluationTests/Settings.cs:21"}, {"name": "Endpoint", "at": "test/EvaluationTests/Settings.cs:22"}, {"name": "StorageRootPath", "at": "test/EvaluationTests/Settings.cs:23"}], "tools": [{"name": "dotnet", "at": "README.md:43"}]}` | not measured |  |  |  |  | test/EvaluationTests/appsettings.json:1 |  |  |  | xunit | integration |  |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Parameters__PostgresPassword | Password passed to the Aspire PostgreSQL container (eshopsupport-postgres). | yes | AppHost | starts, tests | src/AppHost/Program.cs:10 | yes | src/AppHost/appsettings.json:10 | `[{"where": "script", "at": "src/AppHost/appsettings.json:10", "how": "literal"}]` |  |
| OllamaModel | Default Ollama model tag pulled and served by the local chatcompletion container (llama3.1). | no | AppHost | starts, tests | src/AppHost/Ollama/OllamaResourceExtensions.cs:13 | yes | src/AppHost/appsettings.Development.json:14 | `[{"where": "script", "at": "src/AppHost/appsettings.Development.json:14", "how": "literal"}]` |  |
| E2E_TEST | Switches AppHost to test seed data and disables persistent data volumes when set to true. | no | AppHost | starts, tests | src/AppHost/Program.cs:8 | no |  | `[{"where": "script", "at": "test/E2ETest/Infrastructure/AppHostFixture.cs:22", "how": "literal"}]` | E2E test mode (ephemeral volumes and seeddata/test dataset) |
| IdentityUrl | Base HTTPS authority URL of IdentityServer used for JWT bearer validation and OIDC login. | no | Backend, CustomerWebUI, StaffWebUI | starts, tests | src/Backend/Program.cs:38, src/CustomerWebUI/Program.cs:36, src/StaffWebUI/Program.cs:34 | yes |  | `[{"where": "script", "at": "src/AppHost/Program.cs:58", "how": "reference"}, {"where": "script", "at": "src/AppHost/Program.cs:65", "how": "reference"}, {"where": "script", "at": "src/AppHost/Program.cs:69", "how": "reference"}]` |  |
| ImportInitialDataDir | Directory containing seeddata JSON files and manuals.zip imported by Backend on startup. | no | Backend | starts, tests | src/Backend/Program.cs:47 | no |  | `[{"where": "script", "at": "src/AppHost/Program.cs:59", "how": "reference"}]` | automatic seed data import on first startup |
| CustomerWebUIEndpoint | HTTPS base URL of CustomerWebUI used to build OIDC redirect and post-logout redirect URIs. | no | IdentityServer | starts, tests | src/IdentityServer/Config.cs:39, src/IdentityServer/Config.cs:40 | yes |  | `[{"where": "script", "at": "src/AppHost/Program.cs:73", "how": "reference"}]` |  |
| StaffWebUIEndpoint | HTTPS base URL of StaffWebUI used to build OIDC redirect and post-logout redirect URIs. | no | IdentityServer | starts, tests | src/IdentityServer/Config.cs:55, src/IdentityServer/Config.cs:56 | yes |  | `[{"where": "script", "at": "src/AppHost/Program.cs:74", "how": "reference"}]` |  |
| UVICORN_PORT | TCP port injected into the Python Uvicorn inference server (62394 in AppHost). | no | PythonInference | starts, tests | src/AppHost/Python/PythonUvicornAppResourceBuilderExtensions.cs:9 | no | src/AppHost/Program.cs:47 | `[{"where": "script", "at": "src/AppHost/Program.cs:47", "how": "literal"}]` |  |
| chatcompletion__Type | Selects the Ollama chat client when set to ollama; otherwise falls back to OpenAI/Azure OpenAI. | no | Backend, ServiceDefaults | starts, tests | src/ServiceDefaults/Clients/ChatCompletion/ChatCompletionServiceExtensions.cs:9 | no |  | `[{"where": "script", "at": "src/AppHost/Ollama/OllamaResourceExtensions.cs:59", "how": "literal"}]` | selecting Ollama instead of OpenAI/Azure OpenAI |
| chatcompletion__LlmModelName | Model name passed to OllamaChatClient by Backend. | no | Backend, ServiceDefaults | starts, tests | src/ServiceDefaults/Clients/ChatCompletion/ServiceCollectionChatClientExtensions.cs:21 | no |  | `[{"where": "script", "at": "src/AppHost/Ollama/OllamaResourceExtensions.cs:60", "how": "reference"}]` | Ollama LLM model selection |
| ConnectionStrings__chatcompletion | Connection string containing API Key, Model/Deployment, and optional Azure Endpoint for OpenAI/Azure OpenAI. | yes | Backend, ServiceDefaults, Evaluator, DataGenerator | starts | src/ServiceDefaults/Clients/ChatCompletion/ServiceCollectionChatClientExtensions.cs:59, src/Evaluator/Program.cs:193, seeddata/DataGenerator/ChatCompletionServiceExtensions.cs:17 | no |  |  | OpenAI or Azure OpenAI chat completion, Evaluator scoring, and DataGenerator |
| ConnectionStrings__backenddb | PostgreSQL connection string for backenddb injected by Aspire WithReference(backendDb). | yes | Backend | starts, tests | src/Backend/Program.cs:16 | yes |  | `[{"where": "script", "at": "src/AppHost/Program.cs:52", "how": "reference"}]` |  |
| ConnectionStrings__vector-db_http | Qdrant HTTP endpoint and api-key connection string injected by Aspire WithReference(vectorDb). | yes | Backend, ServiceDefaults | starts, tests | src/ServiceDefaults/Clients/QdrantHttpClientExtensions.cs:18 | yes |  | `[{"where": "script", "at": "src/AppHost/Program.cs:55", "how": "reference"}]` |  |
| ConnectionStrings__eshopsupport-blobs | Azure Blob Storage / Azurite connection string injected by Aspire WithReference(blobStorage). | yes | Backend | starts, tests | src/Backend/Program.cs:29 | yes |  | `[{"where": "script", "at": "src/AppHost/Program.cs:54", "how": "reference"}]` |  |
| ConnectionStrings__redis | Redis connection string injected by Aspire WithReference(redis). | yes | Backend, StaffWebUI | starts, tests | src/Backend/Program.cs:32, src/StaffWebUI/Program.cs:51 | yes |  | `[{"where": "script", "at": "src/AppHost/Program.cs:57", "how": "reference"}, {"where": "script", "at": "src/AppHost/Program.cs:64", "how": "reference"}]` |  |
| E2E_TEST_CHAT_COMPLETION_CACHE_DIR | Directory holding cached JSON LLM responses used by TestCachingChatClientBuilderExtensions. | no | Backend, ServiceDefaults, E2ETest | tests | src/ServiceDefaults/Clients/ChatCompletion/TestCachingChatClientBuilderExtensions.cs:35 | no |  | `[{"where": "script", "at": "test/E2ETest/Infrastructure/AppHostFixture.cs:23", "how": "literal"}]` | deterministic disk replay of LLM responses during E2E tests |
| OTEL_EXPORTER_OTLP_ENDPOINT | OTLP receiver URL enabling OpenTelemetry log, trace, and metric export when non-empty. | no | ServiceDefaults, Backend, CustomerWebUI, StaffWebUI, IdentityServer | starts | src/ServiceDefaults/Extensions.cs:66 | no |  |  | OpenTelemetry OTLP export to Aspire Dashboard |
| ASPNETCORE_ENVIRONMENT | ASP.NET Core hosting environment controlling developer exception pages, HSTS, and dev health endpoints. | no | AppHost, Backend, CustomerWebUI, StaffWebUI, IdentityServer, ServiceDefaults | starts | src/CustomerWebUI/Program.cs:52, src/StaffWebUI/Program.cs:56, src/IdentityServer/HostingExtensions.cs:32, src/ServiceDefaults/Extensions.cs:103 | no | src/AppHost/Properties/launchSettings.json:10 | `[{"where": "script", "at": "src/AppHost/Properties/launchSettings.json:10", "how": "literal"}, {"where": "script", "at": "src/Backend/Properties/launchSettings.json:18", "how": "literal"}, {"where": "script", "at": "src/CustomerWebUI/Properties/launchSettings.json:10", "how": "literal"}, {"where": "script", "at": "src/StaffWebUI/Properties/launchSettings.json:10", "how": "literal"}, {"where": "script", "at": "src/IdentityServer/Properties/launchSettings.json:7", "how": "literal"}]` |  |
| DOTNET_ENVIRONMENT | Controls whether Aspire runs Azure Storage as a local Azurite emulator in Development. | no | AppHost | starts | src/AppHost/Program.cs:33 | no | src/AppHost/Properties/launchSettings.json:11 | `[{"where": "script", "at": "src/AppHost/Properties/launchSettings.json:11", "how": "literal"}]` |  |
| DOTNET_DASHBOARD_OTLP_ENDPOINT_URL | OTLP endpoint URL exposed by the .NET Aspire Dashboard. | no | AppHost | starts | src/AppHost/Properties/launchSettings.json:12 | no | src/AppHost/Properties/launchSettings.json:12 | `[{"where": "script", "at": "src/AppHost/Properties/launchSettings.json:12", "how": "literal"}]` |  |
| DOTNET_RESOURCE_SERVICE_ENDPOINT_URL | Resource service endpoint URL used internally by the .NET Aspire Dashboard. | no | AppHost | starts | src/AppHost/Properties/launchSettings.json:13 | no | src/AppHost/Properties/launchSettings.json:13 | `[{"where": "script", "at": "src/AppHost/Properties/launchSettings.json:13", "how": "literal"}]` |  |
| DeploymentName | Azure OpenAI deployment name used by EvaluationTests. | no | EvaluationTests | tests | test/EvaluationTests/Settings.cs:20 | yes | test/EvaluationTests/appsettings.json:2 | `[{"where": "script", "at": "test/EvaluationTests/appsettings.json:2", "how": "literal"}]` |  |
| ModelName | Azure OpenAI model name configured in EvaluationTests. | no | EvaluationTests | tests | test/EvaluationTests/Settings.cs:21 | yes | test/EvaluationTests/appsettings.json:3 | `[{"where": "script", "at": "test/EvaluationTests/appsettings.json:3", "how": "literal"}]` |  |
| Endpoint | Azure OpenAI service endpoint URI used by EvaluationTests with DefaultAzureCredential. | no | EvaluationTests | tests | test/EvaluationTests/Settings.cs:22 | yes | test/EvaluationTests/appsettings.json:4 | `[{"where": "script", "at": "test/EvaluationTests/appsettings.json:4", "how": "literal"}]` |  |
| StorageRootPath | Local filesystem root directory where EvaluationTests stores evaluation result caches for aieval report. | no | EvaluationTests | tests | test/EvaluationTests/Settings.cs:23 | yes | test/EvaluationTests/appsettings.json:5 | `[{"where": "script", "at": "test/EvaluationTests/appsettings.json:5", "how": "literal"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| IdentityServer | Customer Web UI | form | <form asp-page="/Account/Login/Index"> | OIDC login via IdentityServer form using seeded customer test account alice (SubjectId 10000, available in DEBUG builds). | src/IdentityServer/Pages/Account/Login/Index.cshtml:23 | src/IdentityServer/Pages/Account/Login/Index.cshtml.cs:99 | `{"from": "seed", "env": [], "at": "src/IdentityServer/Pages/TestUsers.cs:31", "user": "alice"}` | Customer sign-in, Customer ticket creation, Customer ticket listing and viewing, Customer ticket reply and closure |
| IdentityServer | Staff Web UI | form | <form asp-page="/Account/Login/Index"> | OIDC login via IdentityServer form using seeded staff test account bob (SubjectId 10001 with staff role claim, available in DEBUG builds). | src/IdentityServer/Pages/Account/Login/Index.cshtml:23 | src/IdentityServer/Pages/Account/Login/Index.cshtml.cs:99 | `{"from": "seed", "env": [], "at": "src/IdentityServer/Pages/TestUsers.cs:47", "user": "bob"}` | Staff sign-in, Staff ticket browsing and filtering, Staff ticket inspection and update, Staff ticket reply, AI assistant manual search and chat, Manual citation PDF viewing |
| IdentityServer | Staff Web UI | form | userNameInput.FillAsync("bob") | Automated Playwright login filling the IdentityServer login form with the seeded bob staff account. | test/E2ETest/Infrastructure/LoginExtensions.cs:16 | src/IdentityServer/Pages/Account/Login/Index.cshtml.cs:99 | `{"from": "seed", "env": [], "at": "src/IdentityServer/Pages/TestUsers.cs:47", "user": "bob"}` | tests of E2ETest, End-to-end Playwright test execution |
| IdentityServer |  | token | RequestClientCredentialsTokenAsync | OAuth 2.0 client_credentials token exchange for the dev-and-test-tools client with staff-api scope used by Evaluator, EvaluationTests, and E2ETest. | src/ServiceDefaults/Clients/Backend/DevToolBackendClient.cs:19 | src/Backend/Program.cs:36 | `{"from": "seed", "env": [], "at": "src/IdentityServer/Config.cs:25", "user": "dev-and-test-tools"}` | Developer tool token acquisition, AI assistant quality evaluation, tests of E2ETest, tests of EvaluationTests |
| AppHost | Aspire Dashboard | token | http://localhost:17191/login?t= | One-time browser login token generated at runtime by .NET Aspire Dashboard and printed to AppHost console output. | README.md:86 |  | `{"from": "none", "env": [], "documented_in": "README.md:86"}` | Aspire local stack startup and model pull |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Top-level documentation and repository metadata files (docs/Architecture.pptx, README.md, LICENSE, CODE_OF_CONDUCT.md, SECURITY.md, .editorconfig, .gitignore) are not runtime node members | Documentation, binary presentation deck, legal notices, and editor/git configuration outside runtime execution. |
| Vendored client-side libraries under src/StaffWebUI/wwwroot/pdfjs-4.2.67-dist/ and src/IdentityServer/wwwroot/lib/ are excluded from code modeling | Third-party prebuilt distributions (PDF.js 4.2.67, Bootstrap, jQuery, Glyphicons) served as static assets. |
| PythonInference POST /embed endpoint (src/PythonInference/routers/embedder.py) has no caller in the C# backend | Backend and DataIngestor compute embeddings in-process using SmartComponents.LocalEmbeddings; /embed is registered on FastAPI but uninvoked. |
| ServiceDefaults.MapDefaultEndpoints (/health and /alive) is defined in src/ServiceDefaults/Extensions.cs:96 but not explicitly called by Backend, CustomerWebUI, StaffWebUI, or IdentityServer | Each web project calls builder.AddServiceDefaults() without calling app.MapDefaultEndpoints(), so health probe routes exist in library code only. |

### Of the graph

| what | class |
| --- | --- |
| Duende IdentityServer registers OIDC/OAuth2 protocol endpoints (/.well-known/openid-configuration, /connect/authorize, /connect/token, /connect/userinfo, /connect/endsession) inside app.UseIdentityServer() (src/IdentityServer/HostingExtensions.cs:40) rather than explicit route declarations | framework_routing |
| PythonInference exposes POST /embed (src/PythonInference/routers/embedder.py:11), which has no caller in the repository | uncalled_route |
| ServiceDefaults.MapDefaultEndpoints defines /health and /alive (src/ServiceDefaults/Extensions.cs:106-109), but none of the web hosts invoke app.MapDefaultEndpoints() | uncalled_route |
| Additional Duende quickstart Razor Pages under src/IdentityServer/Pages/ (Ciba, Device, Diagnostics, ExternalLogin, Home/Error, Redirect, ServerSideSessions) are part of the scaffolded UI template and not individually listed in entry_points.page | quickstart_scaffold |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| AppHost | PostgreSQL password literal is committed in src/AppHost/appsettings.json:10 | Hardcoded development password under Parameters:PostgresPassword instead of environment-only injection. | secret_in_source |
| CustomerWebUI | OIDC ClientSecret literal is committed in src/CustomerWebUI/Program.cs:38 | Development OIDC client secret hardcoded directly in AddOpenIdConnect options. | secret_in_source |
| StaffWebUI | OIDC ClientSecret literal is committed in src/StaffWebUI/Program.cs:36 | Development OIDC client secret hardcoded directly in AddOpenIdConnect options. | secret_in_source |
| ServiceDefaults | OAuth2 dev-and-test-tools ClientSecret literal is committed in src/ServiceDefaults/Clients/Backend/DevToolBackendClient.cs:23 | Development client_credentials secret hardcoded in helper class. | secret_in_source |
| IdentityServer | In-memory OIDC client secrets (src/IdentityServer/Config.cs:26, 35, 51) and test user passwords (src/IdentityServer/Pages/TestUsers.cs:32, 48 and src/IdentityServer/Pages/Account/Login/Index.cshtml:53-54) are committed in source | Sample development IdentityServer configuration embeds static client secrets and test account passwords. | secret_in_source |
| E2ETest | Test account password literal is committed in test/E2ETest/Infrastructure/LoginExtensions.cs:17 | Playwright login helper fills a hardcoded password for test user bob. | secret_in_source |
| EvaluationTests | Azure OpenAI deployment and Azure credentials (DefaultAzureCredential) are required to run EvaluationTests | test/EvaluationTests/EvaluationTests.cs:31 connects to Azure OpenAI using Settings.Current.Endpoint and DefaultAzureCredential. | external_account_required |
| Evaluator | Azure OpenAI endpoint and API key in ConnectionStrings:chatcompletion are required to run Evaluator | src/Evaluator/Program.cs:193-205 requires Deployment, Endpoint, and Key in appsettings.json or appsettings.Local.json. | external_account_required |
| DataGenerator | Azure OpenAI endpoint and API key in ConnectionStrings:chatcompletion are required to run DataGenerator | seeddata/DataGenerator/ChatCompletionServiceExtensions.cs:17-30 requires Deployment, Endpoint, and Key. | external_account_required |
| CustomerWebUI | Customer Web UI has no automated UI tests | test/E2ETest exercises only StaffWebUI (via AppHostFixture.StaffWebUI). | no_ui_tests |
| AppHost | No CLI debug command or .vscode/launch.json is committed for the .NET projects | Debugging is performed via Visual Studio or C# Dev Kit IDE integration using Properties/launchSettings.json rather than a standalone CLI debugger wrapper. | no_debug |
| EvaluationTests | Report generation command `dotnet aieval report --path /path/to/your/cache --output ./report.html` (test/EvaluationTests/README.md:17) | Generates an HTML evaluation report from cached test results rather than running tests, starts, builds, prepares, or debug. | other_kind |
| CustomerWebUI | Customer Web UI has no tests | Only test/E2ETest and test/EvaluationTests exist; E2ETest drives only the staff web UI (test/E2ETest/Infrastructure/AppHostFixture.cs:16). | no_tests |
| IdentityServer | IdentityServer has no tests of its own | No test project references src/IdentityServer; the end-to-end tests only sign in through it. | no_tests |
| PythonInference | PythonInference has no tests | No test file under src/PythonInference and no test project for it. | no_tests |
| PythonInference | No debug command for the inference service. | No launch configuration and no debugger among src/PythonInference/requirements.txt. | no_debug |
