# Reflex LLM Examples (`reflex-llm-examples`)

Written by `python tests/references/case_pages.py` from the references in `examples/reflex-llm-examples/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/reflex-dev/reflex-llm-examples |
| commit | 0aa66e0026785cf26c5218c30b428df7681a5fe1 |
| licence | MIT |
| why | Collection of 13 independent Python Reflex LLM web applications run with reflex run, spanning Gemini, Ollama, Agno, Phidata, EmbedChain, LlamaIndex, OpenAI Swarm, Browser Use, Docling, and pgvector, with a matrix GitHub Actions export workflow. |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 69 |
| flows | 21 |
| flow steps | 115 |
| modules | 13 |
| entry points | 67 |
| routes joined to callers | 13 |
| external calls | 34 |
| stores | 13 |
| declared commands | 47 |
| proposed commands | 1 |
| environment variables | 10 |
| of which secret | 5 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode | routes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Reflex LLM Examples | altro |  |  |  | The whole system: a collection of 13 independent Python Reflex LLM web applications and their matrix GitHub Actions export workflow. | . | `[{"at": "README.md:1", "has": "Advanced LLM Applications Collection"}, {"at": ".github/workflows/export.yml:22", "has": "find . -maxdepth 2 -type f -name \"rxconfig.py\""}]` |  |  |  |  |  |  |
| User | attore | external |  |  | A person opening any of the 13 Reflex web applications in a browser to upload files, configure a profile, or send prompts to LLM agents. |  | `[{"at": "agentic_rag/chat/components/chat.py:422", "has": "Ask the Agent..."}]` | agentic_rag/chat/components/chat.py:422, open_deep_researcher/researcher/researcher.py:323 |  |  |  |  |  |
| Developer | attore | external |  |  | A developer who installs dependencies, starts local services, runs reflex run, or pushes commits and pull requests. |  | `[{"at": ".github/workflows/export.yml:6", "has": "push:"}]` | .github/workflows/export.yml:6, agentic_rag/README.md:86 |  |  |  |  |  |
| Browser | dispositivo | external |  |  | The web browser that renders each Reflex frontend and sends UI events and uploads to the Reflex backend. |  | `[{"at": "agentic_rag/rxconfig.py:4", "has": "rx.Config("}]` | agentic_rag/rxconfig.py:4, deepseek_r1_chatui/chat/chat.py:23 |  |  |  |  |  |
| Playwright browser | dispositivo | external |  |  | The local browser instance launched and driven by browser-use through Playwright to automate web browsing tasks. |  | `[{"at": "browser_use_locally/browser_agent/browser_agent.py:30", "has": "agent = Agent("}]` | browser_use_locally/browser_agent/browser_agent.py:30, browser_use_locally/requirements.txt:5 |  |  |  |  |  |
| Gemini AI | servizio o API | external |  |  | Google Gemini API used by six apps for chat, RAG embeddings, video analysis, medical image analysis, and research synthesis. |  | `[{"at": "rag_app/rag_app/rag/state.py:18", "has": "genai.GenerativeModel("}]` | agentic_rag/chat/components/chat.py:37, ai_stock_analyst_agent/agent/agent.py:89, multi_modal_ai_agent/multi_modal_agent/multi_modal_agent.py:69, multi_modal_medical_agent/agent/agent.py:88, open_deep_researcher/researcher/researcher.py:25, rag_app/rag_app/rag/state.py:18 | geminiai | provider | LLM inference, multimodal image and video understanding, and text embeddings | HTTPS API calls via google-generativeai, google-genai, Agno, and Phidata with an API key |  |
| Ollama | servizio o API | external |  |  | Local Ollama server hosting DeepSeek-R1, Llama 3.2, Llama 3, and Qwen 2.5 models for seven apps. |  | `[{"at": "chat_with_pdf_locally/chat/components/chat.py:89", "has": "http://localhost:11434"}]` | browser_use_locally/browser_agent/browser_agent.py:32, chat_with_github/chat/chat.py:74, chat_with_pdf_locally/chat/components/chat.py:89, deepseek_r1_chatui/chat/state.py:7, deepseek_r1_rag/chat/components/chat.py:90, news_agent/news_agent/news_agent.py:13, rag_with_docling/chat/chat.py:97 | ollama | provider | local open-source LLM inference and embedding generation | HTTP API calls on localhost:11434 via ollama, langchain-ollama, EmbedChain, LlamaIndex, and OpenAI-compatible Swarm client |  |
| Postgres | database | external |  |  | External PostgreSQL 16 + pgvector database container storing PDF embeddings, chat sessions, and agent memory for Agentic RAG. |  | `[{"at": "agentic_rag/chat/components/chat.py:25", "has": "postgresql+psycopg://"}]` | agentic_rag/chat/components/chat.py:25, agentic_rag/README.md:52 | postgresql | provider | PostgreSQL server with pgvector for Agentic RAG vectors, sessions, and memory | SQL and pgvector connections over psycopg to localhost:5532 |  |
| DuckDuckGo | servizio o API | external |  |  | DuckDuckGo search engine queried for web context in Agentic RAG, medical literature in Multimodal Medical Agent, and news in News Agent. |  | `[{"at": "news_agent/news_agent/news_agent.py:22", "has": "with DDGS() as search_engine:"}]` | agentic_rag/chat/components/chat.py:102, multi_modal_medical_agent/agent/agent.py:89, news_agent/news_agent/news_agent.py:22 |  | piattaforma di integrazione | live web and news search fallback for AI agents | search queries through duckduckgo-search, Agno DuckDuckGoTools, and Phidata DuckDuckGo |  |
| Yahoo Finance | servizio o API | external |  |  | Yahoo Finance market data endpoints queried by AI Stock Analyst Agent. |  | `[{"at": "ai_stock_analyst_agent/agent/agent.py:91", "has": "YFinanceTools("}]` | ai_stock_analyst_agent/agent/agent.py:91 |  | piattaforma di integrazione | stock prices, fundamentals, historical data, analyst recommendations, and company news | HTTP requests via yfinance and Agno YFinanceTools |  |
| GitHub | servizio o API | external |  |  | GitHub platform queried at runtime by Chat with GitHub and accessed during dependency install and CI triggers. |  | `[{"at": "chat_with_github/chat/chat.py:90", "has": "GithubLoader("}]` | chat_with_github/chat/chat.py:90, news_agent/requirements.txt:2, .github/workflows/export.yml:6 | github | piattaforma di integrazione | source of repository documents for Chat with GitHub, Git dependency hosting for Swarm, and repository events for CI | authenticated GitHub API requests via EmbedChain GithubLoader and git clone during pip/uv install |  |
| Hugging Face | servizio o API | external |  |  | Hugging Face Hub from which DeepSeek-R1 RAG and RAG with Docling download the BGE embedding model. |  | `[{"at": "deepseek_r1_rag/chat/components/chat.py:94", "has": "BAAI/bge-large-en-v1.5"}]` | deepseek_r1_rag/chat/components/chat.py:93, rag_with_docling/chat/chat.py:129 | huggingface | provider | distribution of the BAAI/bge-large-en-v1.5 embedding model weights | model downloads via llama-index-embeddings-huggingface |  |
| SerpApi | servizio o API | external |  |  | SerpApi search endpoint queried by Open Deep Researcher to find candidate research links. |  | `[{"at": "open_deep_researcher/researcher/researcher.py:15", "has": "https://serpapi.com/search"}]` | open_deep_researcher/researcher/researcher.py:15, open_deep_researcher/researcher/researcher.py:66 |  | provider | Google organic web search results for Open Deep Researcher | async HTTP GET requests to https://serpapi.com/search with API key |  |
| Jina Reader | servizio o API | external |  |  | Jina Reader API used by Open Deep Researcher to fetch readable page text for each discovered link. |  | `[{"at": "open_deep_researcher/researcher/researcher.py:16", "has": "https://r.jina.ai/"}]` | open_deep_researcher/researcher/researcher.py:16, open_deep_researcher/researcher/researcher.py:84 | jina-reader | provider | extraction of clean text from research web pages | async HTTP GET requests to https://r.jina.ai/ with bearer token |  |
| External websites | servizio o API | external |  |  | External web sites visited by Browser Use Locally according to the user's task description. |  | `[{"at": "browser_use_locally/browser_agent/browser_agent.py:38", "has": "result = await agent.run()"}]` | browser_use_locally/browser_agent/browser_agent.py:30, browser_use_locally/README.md:60 |  | piattaforma di integrazione | arbitrary public web pages navigated to complete user browsing tasks | interactive page navigation driven by Playwright via browser-use |  |
| Github Actions | servizio o API | external |  |  | GitHub Actions service running the matrix export workflow on push and pull request. |  | `[{"at": ".github/workflows/export.yml:31", "has": "runs-on: ubuntu-latest"}]` | .github/workflows/export.yml:1 | github.actions | provider | continuous integration runner checking Reflex export for every app | GitHub-hosted ubuntu-latest workflow execution |  |
| PyPI | servizio o API | external |  |  | Python Package Index used during dependency installation in CI and local setup. |  | `[{"at": ".github/workflows/export.yml:40", "has": "uv pip install -r requirements.txt"}]` | .github/workflows/export.yml:40 |  | provider | source of Python dependencies declared in each app's requirements.txt | package downloads by uv pip and pip |  |
| Agentic RAG | applicazione |  | Reflex LLM Examples | Browser | Reflex web app combining PDF RAG in PostgreSQL pgvector, persistent chat memory, Gemini 2.0 Flash, and DuckDuckGo search fallback. | agentic_rag | `[{"at": "agentic_rag/chat/chat.py:12", "has": "Agentic RAG using Gemini 2.0 Flash"}]` |  |  |  |  |  |  |
| Agentic RAG database | database |  | Reflex LLM Examples | Postgres | PostgreSQL + pgvector database holding uploaded PDF embeddings, agent sessions, and chat memory for Agentic RAG. | agentic_rag/chat/components/chat.py::get_agentic_rag_agent | `[{"at": "agentic_rag/chat/components/chat.py:48", "has": "vector_db=PgVector("}]` |  |  |  |  |  |  |
| AI Stock Analyst Agent | applicazione |  | Reflex LLM Examples | Browser | Reflex web app for stock market analysis and watchlist tracking using Agno, Gemini 2.0 Flash, and Yahoo Finance. | ai_stock_analyst_agent | `[{"at": "ai_stock_analyst_agent/agent/agent.py:350", "has": "AI Finance Agent"}]` |  |  |  |  |  |  |
| Browser Use Locally | applicazione |  | Reflex LLM Examples | Browser | Reflex web app automating local Playwright browser tasks with browser-use and Ollama Qwen 2.5. | browser_use_locally | `[{"at": "browser_use_locally/browser_agent/browser_agent.py:48", "has": "Open Source Operator using Browser Use"}]` |  |  |  |  |  |  |
| Chat with GitHub | applicazione |  | Reflex LLM Examples | Browser | Reflex web app indexing GitHub repositories into a local Chroma store via EmbedChain and answering questions with Ollama. | chat_with_github | `[{"at": "chat_with_github/chat/chat.py:364", "has": "GitHub Repository Chat"}]` |  |  |  |  |  |  |
| Chat with PDF Locally | applicazione |  | Reflex LLM Examples | Browser | Reflex web app uploading PDFs into a local EmbedChain Chroma vector store and chatting locally via Ollama Llama 3.2. | chat_with_pdf_locally | `[{"at": "chat_with_pdf_locally/chat/chat.py:12", "has": "Chat with PDF using Llama 3.2"}]` |  |  |  |  |  |  |
| DeepSeek-R1 Chat UI | applicazione |  | Reflex LLM Examples | Browser | Reflex multi-thread chat interface streaming responses from local Ollama DeepSeek-R1 1.5B with LangChain prompt formatting. | deepseek_r1_chatui | `[{"at": "deepseek_r1_chatui/chat/components/navbar.py:91", "has": "Chat with DeepSeek-r1 Locally"}]` |  |  |  |  |  |  |
| DeepSeek-R1 RAG | applicazione |  | Reflex LLM Examples | Browser | Reflex PDF RAG web app indexing PDFs with LlamaIndex and Hugging Face BGE embeddings and answering via Ollama DeepSeek-R1. | deepseek_r1_rag | `[{"at": "deepseek_r1_rag/chat/chat.py:12", "has": "Chat with DeepSeek-R1"}]` |  |  |  |  |  |  |
| Multimodal AI Agent | applicazione |  | Reflex LLM Examples | Browser | Reflex video upload and analysis web app targeting Gemini 2.0 Flash, plus an unreferenced Agno variant script. | multi_modal_ai_agent | `[{"at": "multi_modal_ai_agent/multi_modal_agent/multi_modal_agent.py:93", "has": "Multimodal AI Agent"}]` |  |  |  |  |  |  |
| Multimodal Medical Agent | applicazione |  | Reflex LLM Examples | Browser | Reflex medical image upload and diagnostic analysis web app using Phidata, Pillow, Gemini 2.0 Flash, and DuckDuckGo. | multi_modal_medical_agent | `[{"at": "multi_modal_medical_agent/agent/agent.py:137", "has": "Medical Imaging Analysis Agent"}]` |  |  |  |  |  |  |
| News Agent | applicazione |  | Reflex LLM Examples | Browser | Reflex two-agent news research and synthesis web app built with OpenAI Swarm, DuckDuckGo search, and local Ollama Llama 3.2. | news_agent | `[{"at": "news_agent/news_agent/news_agent.py:141", "has": "AI News Agent"}]` |  |  |  |  |  |  |
| Open Deep Researcher | applicazione |  | Reflex LLM Examples | Browser | Reflex iterative deep research web app coordinating Google Gemini 1.5 Flash, SerpApi web search, and Jina Reader page extraction. | open_deep_researcher | `[{"at": "open_deep_researcher/researcher/researcher.py:392", "has": "Research Assistant"}]` |  |  |  |  |  |  |
| Fitness RAG App | applicazione |  | Reflex LLM Examples | Browser | Reflex two-tab personal fitness profile and Gemini 1.5 Flash chat app injecting profile data into chat history. | rag_app | `[{"at": "rag_app/rag_app/rag/main.py:10", "has": "User Profile Data"}]` |  |  |  |  |  |  |
| RAG with Docling | applicazione |  | Reflex LLM Examples | Browser | Reflex Excel spreadsheet RAG web app parsing .xlsx files with Docling and LlamaIndex, embedding via Hugging Face, and querying Ollama DeepSeek-R1. | rag_with_docling | `[{"at": "rag_with_docling/chat/chat.py:387", "has": "Chat with Excel using DeepSeek-R1"}]` |  |  |  |  |  |  |
| CI export pipeline | altro |  | Reflex LLM Examples | Github Actions | Matrix GitHub Actions workflow discovering every folder with rxconfig.py, installing requirements with uv, and running reflex export. | .github/workflows/export.yml | `[{"at": ".github/workflows/export.yml:1", "has": "name: Check Export"}]` |  |  |  |  |  |  |
| Agentic RAG page | schermata |  | Agentic RAG | Browser | Single-page chat and PDF upload sidebar with PDF preview, knowledge base reset, and New Chat controls. | agentic_rag/chat/chat.py, agentic_rag/chat/components/chat.py::sidebar, agentic_rag/chat/components/chat.py::chat, agentic_rag/chat/components/chat.py::action_bar, agentic_rag/chat/components/chat.py::pdf_preview | `[{"at": "agentic_rag/chat/chat.py:36", "has": "app.add_page(index)"}]` |  |  |  |  |  | GET / |
| Agentic RAG state | funzionalità |  | Agentic RAG |  | Reflex state and Agno agent factory handling PDF ingestion, streaming RAG answers, memory, and knowledge base deletion. | agentic_rag/chat/components/chat.py::State, agentic_rag/chat/components/chat.py::get_agentic_rag_agent | `[{"at": "agentic_rag/chat/components/chat.py:171", "has": "class State(rx.State):"}]` |  |  |  |  |  |  |
| Agentic RAG temp files | filesystem |  | Agentic RAG |  | Per-session temporary directory storing uploaded PDF files before PDFReader parses them. | agentic_rag/chat/components/chat.py::State.handle_upload, store:files/agentic_rag_temp | `[{"at": "agentic_rag/chat/components/chat.py:228", "has": "tempfile.mkdtemp()"}]` |  |  |  |  |  |  |
| PDF document chunk | entità |  | Agentic RAG database | Agentic RAG database | Chunked PDF text and Gemini vector embeddings stored in PostgreSQL table ai.pdf_documents_v2. | agentic_rag/chat/components/chat.py::get_agentic_rag_agent, store:postgres/ai.pdf_documents_v2 | `[{"at": "agentic_rag/chat/components/chat.py:50", "has": "table_name=\"pdf_documents_v2\""}]` |  |  |  |  |  |  |
| Agent session | entità |  | Agentic RAG database | Agentic RAG database | Agno agent session state persisted in PostgreSQL table pdf_agent_sessions. | agentic_rag/chat/components/chat.py::get_agentic_rag_agent, store:postgres/pdf_agent_sessions | `[{"at": "agentic_rag/chat/components/chat.py:66", "has": "table_name=\"pdf_agent_sessions\""}]` |  |  |  |  |  |  |
| Agent memory | entità |  | Agentic RAG database | Agentic RAG database | Persistent chat history memory stored in PostgreSQL table pdf_agent_memory. | agentic_rag/chat/components/chat.py::get_agentic_rag_agent, store:postgres/pdf_agent_memory | `[{"at": "agentic_rag/chat/components/chat.py:41", "has": "table_name=\"pdf_agent_memory\""}]` |  |  |  |  |  |  |
| AI Finance Agent page | schermata |  | AI Stock Analyst Agent | Browser | Stock analysis chat page with a sidebar watchlist supporting symbol addition, removal, and one-click analysis. | ai_stock_analyst_agent/agent/agent.py::index, ai_stock_analyst_agent/agent/agent.py::sidebar, ai_stock_analyst_agent/agent/agent.py::chat, ai_stock_analyst_agent/agent/agent.py::action_bar | `[{"at": "ai_stock_analyst_agent/agent/agent.py:374", "has": "app.add_page(index)"}]` |  |  |  |  |  | GET / |
| Stock analyst state | funzionalità |  | AI Stock Analyst Agent |  | Reflex state managing chat threads, watchlist symbols, and streaming Agno financial analysis with YFinanceTools. | ai_stock_analyst_agent/agent/agent.py::State | `[{"at": "ai_stock_analyst_agent/agent/agent.py:78", "has": "class State(rx.State):"}]` |  |  |  |  |  |  |
| Browser Operator page | schermata |  | Browser Use Locally | Browser | Task description input form, Run Task trigger, and result display for local browser automation. | browser_use_locally/browser_agent/browser_agent.py::index, browser_use_locally/assets/chakra_color_mode_provider.js | `[{"at": "browser_use_locally/browser_agent/browser_agent.py:90", "has": "app.add_page(index)"}]` |  |  |  |  |  | GET / |
| Browser automation state | funzionalità |  | Browser Use Locally | Playwright browser | Reflex background event handler running browser_use.Agent with ChatOllama Qwen 2.5 to execute browsing tasks. | browser_use_locally/browser_agent/browser_agent.py::State | `[{"at": "browser_use_locally/browser_agent/browser_agent.py:8", "has": "class State(rx.State):"}]` |  |  |  |  |  |  |
| GitHub Repository Chat page | schermata |  | Chat with GitHub | Browser | Page with repository input, Process button, theme toggle, conversation transcript, and question form. | chat_with_github/chat/chat.py::index, chat_with_github/chat/chat.py::chat, chat_with_github/chat/chat.py::action_bar | `[{"at": "chat_with_github/chat/chat.py:362", "has": "app.add_page("}]` |  |  |  |  |  | GET / |
| GitHub RAG state | funzionalità |  | Chat with GitHub |  | Reflex state coordinating EmbedChain GithubLoader repository ingestion and Ollama question answering. | chat_with_github/chat/chat.py::State | `[{"at": "chat_with_github/chat/chat.py:49", "has": "class State(rx.State):"}]` |  |  |  |  |  |  |
| GitHub Chroma store | filesystem |  | Chat with GitHub |  | Local temporary directory holding EmbedChain's embedded Chroma vector store for indexed GitHub repository chunks. | chat_with_github/chat/chat.py::State.get_app, store:chroma/chat_with_github | `[{"at": "chat_with_github/chat/chat.py:77", "has": "\"provider\": \"chroma\""}]` |  |  |  |  |  |  |
| PDF Chat page | schermata |  | Chat with PDF Locally | Browser | PDF upload sidebar with base64 preview, New Chat control, and chat panel for local PDF Q&A. | chat_with_pdf_locally/chat/chat.py, chat_with_pdf_locally/chat/components/chat.py::sidebar, chat_with_pdf_locally/chat/components/chat.py::chat, chat_with_pdf_locally/chat/components/chat.py::action_bar, chat_with_pdf_locally/chat/components/chat.py::pdf_preview, chat_with_pdf_locally/assets/chakra_color_mode_provider.js | `[{"at": "chat_with_pdf_locally/chat/chat.py:36", "has": "app.add_page(index)"}]` |  |  |  |  |  | GET / |
| PDF RAG state | funzionalità |  | Chat with PDF Locally |  | Reflex state handling PDF uploads, EmbedChain indexing into local Chroma, and Ollama Llama 3.2 chat. | chat_with_pdf_locally/chat/components/chat.py::State | `[{"at": "chat_with_pdf_locally/chat/components/chat.py:66", "has": "class State(rx.State):"}]` |  |  |  |  |  |  |
| PDF uploaded files | filesystem |  | Chat with PDF Locally |  | Reflex upload directory storing uploaded PDF files before EmbedChain reads them. | chat_with_pdf_locally/chat/components/chat.py::State.handle_upload, store:files/chat_with_pdf_locally_uploads | `[{"at": "chat_with_pdf_locally/chat/components/chat.py:139", "has": "rx.get_upload_dir()"}]` |  |  |  |  |  |  |
| PDF Chroma store | filesystem |  | Chat with PDF Locally |  | Local temporary directory storing EmbedChain's embedded Chroma vector store for uploaded PDF chunks. | chat_with_pdf_locally/chat/components/chat.py::State.get_app, store:chroma/chat_with_pdf_locally | `[{"at": "chat_with_pdf_locally/chat/components/chat.py:92", "has": "\"provider\": \"chroma\""}]` |  |  |  |  |  |  |
| DeepSeek-R1 Chat page | schermata |  | DeepSeek-R1 Chat UI | Browser | Dark-themed multi-chat UI with navbar, chat history drawer, new-chat dialog, and streaming chat transcript. | deepseek_r1_chatui/chat/chat.py, deepseek_r1_chatui/chat/components | `[{"at": "deepseek_r1_chatui/chat/chat.py:29", "has": "app.add_page(index)"}]` |  |  |  |  |  | GET / |
| DeepSeek-R1 Chat state | funzionalità |  | DeepSeek-R1 Chat UI |  | Reflex state managing named chat sessions, LangChain prompt construction, and async Ollama streaming. | deepseek_r1_chatui/chat/state.py | `[{"at": "deepseek_r1_chatui/chat/state.py:22", "has": "class State(rx.State):"}]` |  |  |  |  |  |  |
| DeepSeek-R1 RAG page | schermata |  | DeepSeek-R1 RAG | Browser | PDF upload sidebar with preview and streaming Q&A chat panel powered by DeepSeek-R1 and LlamaIndex. | deepseek_r1_rag/chat/chat.py, deepseek_r1_rag/chat/components/chat.py::sidebar, deepseek_r1_rag/chat/components/chat.py::chat, deepseek_r1_rag/chat/components/chat.py::action_bar, deepseek_r1_rag/chat/components/chat.py::pdf_preview, deepseek_r1_rag/assets/chakra_color_mode_provider.js | `[{"at": "deepseek_r1_rag/chat/chat.py:36", "has": "app.add_page(index)"}]` |  |  |  |  |  | GET / |
| DeepSeek-R1 RAG state | funzionalità |  | DeepSeek-R1 RAG |  | Reflex state building an in-memory LlamaIndex VectorStoreIndex with Hugging Face BGE embeddings and querying Ollama DeepSeek-R1. | deepseek_r1_rag/chat/components/chat.py::State | `[{"at": "deepseek_r1_rag/chat/components/chat.py:70", "has": "class State(rx.State):"}]` |  |  |  |  |  |  |
| DeepSeek-R1 temp PDFs | filesystem |  | DeepSeek-R1 RAG |  | Temporary directory holding uploaded PDFs read by LlamaIndex SimpleDirectoryReader. | deepseek_r1_rag/chat/components/chat.py::State.handle_upload, store:files/deepseek_r1_rag_temp | `[{"at": "deepseek_r1_rag/chat/components/chat.py:172", "has": "tempfile.mkdtemp()"}]` |  |  |  |  |  |  |
| Multimodal AI Agent page | schermata |  | Multimodal AI Agent | Browser | Video uploader, video preview player, question textarea, and agent response view styled with Tailwind classes. | multi_modal_ai_agent/multi_modal_agent/multi_modal_agent.py::index | `[{"at": "multi_modal_ai_agent/multi_modal_agent/multi_modal_agent.py:179", "has": "app.add_page(index)"}]` |  |  |  |  |  | GET / |
| Video analysis state | funzionalità |  | Multimodal AI Agent |  | Reflex state saving uploaded videos and submitting them to Gemini 2.0 Flash for video analysis. | multi_modal_ai_agent/multi_modal_agent/multi_modal_agent.py::State | `[{"at": "multi_modal_ai_agent/multi_modal_agent/multi_modal_agent.py:6", "has": "class State(rx.State):"}]` |  |  |  |  |  |  |
| Uploaded videos | filesystem |  | Multimodal AI Agent |  | Reflex upload directory storing uploaded video files for browser playback and Gemini upload. | multi_modal_ai_agent/multi_modal_agent/multi_modal_agent.py::State.handle_upload, store:files/multi_modal_ai_agent_uploads | `[{"at": "multi_modal_ai_agent/multi_modal_agent/multi_modal_agent.py:28", "has": "rx.get_upload_dir()"}]` |  |  |  |  |  |  |
| Medical Imaging Analysis page | schermata |  | Multimodal Medical Agent | Browser | Medical image uploader, image preview, Analyze Image trigger, and markdown diagnostic report view. | multi_modal_medical_agent/agent/agent.py::index, multi_modal_medical_agent/agent/agent.py::medical_header, multi_modal_medical_agent/agent/agent.py::upload_section, multi_modal_medical_agent/agent/agent.py::analysis_section | `[{"at": "multi_modal_medical_agent/agent/agent.py:262", "has": "app.add_page(index)"}]` |  |  |  |  |  | GET / |
| Medical analysis state | funzionalità |  | Multimodal Medical Agent |  | Reflex state resizing uploaded medical images with Pillow and running a Phidata Gemini + DuckDuckGo agent. | multi_modal_medical_agent/agent/agent.py::MedicalState | `[{"at": "multi_modal_medical_agent/agent/agent.py:13", "has": "class MedicalState(rx.State):"}]` |  |  |  |  |  |  |
| Medical uploaded images | filesystem |  | Multimodal Medical Agent |  | Reflex upload directory holding uploaded medical images during preview and Pillow resizing, deleted after analysis. | multi_modal_medical_agent/agent/agent.py::MedicalState.handle_upload, multi_modal_medical_agent/agent/agent.py::MedicalState.analyze_image, store:files/multi_modal_medical_agent_uploads | `[{"at": "multi_modal_medical_agent/agent/agent.py:71", "has": "rx.get_upload_dir()"}]` |  |  |  |  |  |  |
| AI News Agent page | schermata |  | News Agent | Browser | News topic input, Process News trigger, markdown summary display, and Copy the Summary action. | news_agent/news_agent/news_agent.py::news_page | `[{"at": "news_agent/news_agent/news_agent.py:184", "has": "app.add_page(news_page, route=\"/\")"}]` |  |  |  |  |  | GET / |
| News Swarm agents | funzionalità |  | News Agent |  | Reflex state and two OpenAI Swarm agents (News Searcher using DuckDuckGo and Comprehensive News Synthesizer) running on Ollama Llama 3.2. | news_agent/news_agent/news_agent.py::State, news_agent/news_agent/news_agent.py::fetch_latest_news, news_agent/news_agent/news_agent.py::search_agent, news_agent/news_agent/news_agent.py::summary_agent | `[{"at": "news_agent/news_agent/news_agent.py:36", "has": "search_agent = Agent("}]` |  |  |  |  |  |  |
| Research Assistant page | schermata |  | Open Deep Researcher | Browser | Research query input, Start Research button, Final Report markdown panel, and timestamped Process Logs panel. | open_deep_researcher/researcher/researcher.py::index | `[{"at": "open_deep_researcher/researcher/researcher.py:392", "has": "app.add_page(index, title=\"Research Assistant\")"}]` |  |  |  |  |  | GET / |
| Research workflow | funzionalità |  | Open Deep Researcher |  | Iterative research state orchestrating Gemini query generation, SerpApi searches, Jina Reader extraction, relevance filtering, and report writing. | open_deep_researcher/researcher/researcher.py::ResearchState, open_deep_researcher/researcher/researcher.py::call_google_gemini, open_deep_researcher/researcher/researcher.py::perform_search_async, open_deep_researcher/researcher/researcher.py::fetch_webpage_text_async | `[{"at": "open_deep_researcher/researcher/researcher.py:182", "has": "class ResearchState(rx.State):"}]` |  |  |  |  |  |  |
| Fitness profile and chat page | schermata |  | Fitness RAG App | Browser | Two-tab UI with a User Profile Data form (units, height, weight, age, activity, goals, diet) and a gemini-1.5-flash chat tab. | rag_app/rag_app/rag_app.py, rag_app/rag_app/rag/main.py, rag_app/rag_app/rag/shared, rag_app/rag_app/rag/wrappers, rag_app/rag_app/rag/style.py | `[{"at": "rag_app/rag_app/rag_app.py:12", "has": "app.add_page(index)"}]` |  |  |  |  |  | GET / |
| Fitness chat state | funzionalità |  | Fitness RAG App |  | Reflex state storing user profile metrics, injecting them at the head of a shared Gemini chat session, and streaming responses. | rag_app/rag_app/rag/state.py | `[{"at": "rag_app/rag_app/rag/state.py:26", "has": "class State(rx.State):"}]` |  |  |  |  |  |  |
| Excel RAG page | schermata |  | RAG with Docling | Browser | Excel file upload sidebar, New Chat button, and streaming Q&A chat panel for querying spreadsheets. | rag_with_docling/chat/chat.py::index, rag_with_docling/chat/chat.py::sidebar, rag_with_docling/chat/chat.py::chat, rag_with_docling/chat/chat.py::action_bar | `[{"at": "rag_with_docling/chat/chat.py:412", "has": "app.add_page(index)"}]` |  |  |  |  |  | GET / |
| Excel RAG state | funzionalità |  | RAG with Docling |  | Reflex state parsing Excel files with DoclingReader and pandas, indexing via LlamaIndex and Hugging Face embeddings, and querying Ollama DeepSeek-R1. | rag_with_docling/chat/chat.py::State | `[{"at": "rag_with_docling/chat/chat.py:82", "has": "class State(rx.State):"}]` |  |  |  |  |  |  |
| Excel temp files | filesystem |  | RAG with Docling |  | Temporary directory holding an uploaded Excel workbook while DoclingReader and pandas read it. | rag_with_docling/chat/chat.py::State.handle_upload, store:files/rag_with_docling_temp | `[{"at": "rag_with_docling/chat/chat.py:113", "has": "tempfile.TemporaryDirectory()"}]` |  |  |  |  |  |  |

## 4. Flows

### PDF ingestion into Agentic RAG

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | User, Agentic RAG page, Agentic RAG state, Agentic RAG temp files, Gemini AI, PDF document chunk |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Agentic RAG page | Add to Knowledge Base button |

**Effects**

| node | what |
| --- | --- |
| PDF document chunk | PDF chunks and embeddings are stored in PostgreSQL pgvector |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Agentic RAG page | selected PDF and click on Add to Knowledge Base | attiva | agentic_rag/chat/components/chat.py:488 | Add to Knowledge Base |
| 2 | Agentic RAG page | Agentic RAG state | uploaded PDF file bytes | chiama | agentic_rag/chat/components/chat.py:489 | State.handle_upload(rx.upload_files()) |
| 3 | Agentic RAG state | Agentic RAG temp files | PDF file written to temp directory | scrive | agentic_rag/chat/components/chat.py:240 | f.write(upload_data) |
| 4 | Agentic RAG temp files | Agentic RAG state | extracted PDF document chunks | legge | agentic_rag/chat/components/chat.py:246 | docs = reader.read(outfile) |
| 5 | Agentic RAG state | Gemini AI | chunk text for embedding generation | chiama | agentic_rag/chat/components/chat.py:52 | embedder=GeminiEmbedder() |
| 6 | Agentic RAG state | PDF document chunk | upserted chunks and vector embeddings | scrive | agentic_rag/chat/components/chat.py:247 | agent.knowledge.load_documents(docs, upsert=True) |
| 7 | Agentic RAG state | Agentic RAG page | base64 PDF preview and upload status | trasferisce | agentic_rag/chat/components/chat.py:256 | self.base64_pdf = base64_pdf |

### Agentic RAG question answering

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Agentic RAG page, Agentic RAG state, PDF document chunk, Agent memory, Agent session, Gemini AI, DuckDuckGo |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Agentic RAG page | Question form Send button |

**Effects**

| node | what |
| --- | --- |
| Agentic RAG page | streamed RAG answer is rendered in the chat thread |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Agentic RAG page | question and Send submission | attiva | agentic_rag/chat/components/chat.py:445 | on_submit=State.process_question |
| 2 | Agentic RAG page | Agentic RAG state | question form payload | chiama | agentic_rag/chat/components/chat.py:267 | async def process_question |
| 3 | PDF document chunk | Agentic RAG state | matching PDF passages via vector search | legge | agentic_rag/chat/components/chat.py:100 | search_knowledge=True |
| 4 | Agent memory | Agentic RAG state | prior conversation turns | legge | agentic_rag/chat/components/chat.py:105 | add_history_to_messages=True |
| 5 | Agentic RAG state | DuckDuckGo | web fallback query when PDF context is insufficient | chiama | agentic_rag/chat/components/chat.py:102 | tools=[DuckDuckGoTools()] |
| 6 | Agentic RAG state | Gemini AI | prompt, retrieved chunks, and tool outputs for streaming answer | chiama | agentic_rag/chat/components/chat.py:288 | agent.run(question, stream=True) |
| 7 | Agentic RAG state | Agent memory | updated conversation memory | scrive | agentic_rag/chat/components/chat.py:41 | PgMemoryDb(table_name="pdf_agent_memory" |
| 8 | Agentic RAG state | Agent session | saved session record | scrive | agentic_rag/chat/components/chat.py:66 | PostgresAgentStorage(table_name="pdf_agent_sessions" |
| 9 | Agentic RAG state | Agentic RAG page | streamed markdown answer chunks | trasferisce | agentic_rag/chat/components/chat.py:313 | self.chats[self.current_chat][-1].answer = answer_content |

### Agentic RAG knowledge base reset

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, Agentic RAG page, Agentic RAG state, PDF document chunk |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Agentic RAG page | Clear Knowledge Base button |

**Effects**

| node | what |
| --- | --- |
| PDF document chunk | stored PDF embeddings are deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Agentic RAG page | click on Clear Knowledge Base | attiva | agentic_rag/chat/components/chat.py:494 | Clear Knowledge Base |
| 2 | Agentic RAG page | Agentic RAG state | clear request | chiama | agentic_rag/chat/components/chat.py:495 | State.clear_knowledge_base |
| 3 | Agentic RAG state | PDF document chunk | deletion of vector table records | scrive | agentic_rag/chat/components/chat.py:334 | agent.knowledge.vector_db.delete() |
| 4 | Agentic RAG state | Agentic RAG page | cleared file list and confirmation text | trasferisce | agentic_rag/chat/components/chat.py:342 | Knowledge base cleared |

### Stock market analysis

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, AI Finance Agent page, Stock analyst state, Yahoo Finance, Gemini AI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | AI Finance Agent page | Analyze form submit or watchlist Analyze button |

**Effects**

| node | what |
| --- | --- |
| AI Finance Agent page | financial analysis report is streamed to the chat view |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | AI Finance Agent page | stock question or click on watchlist Analyze | attiva | ai_stock_analyst_agent/agent/agent.py:267 | on_submit=State.process_question |
| 2 | AI Finance Agent page | Stock analyst state | financial query payload | chiama | ai_stock_analyst_agent/agent/agent.py:139 | async def process_question |
| 3 | Stock analyst state | Yahoo Finance | ticker lookups for price, fundamentals, ratings, and news | chiama | ai_stock_analyst_agent/agent/agent.py:91 | YFinanceTools( |
| 4 | Stock analyst state | Gemini AI | analyst prompt and market data for streaming report | chiama | ai_stock_analyst_agent/agent/agent.py:153 | agent.run(question, stream=True) |
| 5 | Stock analyst state | AI Finance Agent page | streamed markdown financial report | trasferisce | ai_stock_analyst_agent/agent/agent.py:166 | self.chats[self.current_chat][-1].answer = answer_content |

### Watchlist update

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, AI Finance Agent page, Stock analyst state |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | AI Finance Agent page | Add button or remove icon on sidebar watchlist |

**Effects**

| node | what |
| --- | --- |
| AI Finance Agent page | sidebar watchlist displays the updated ticker list |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | AI Finance Agent page | ticker symbol submission or remove click | attiva | ai_stock_analyst_agent/agent/agent.py:332 | on_submit=State.add_to_watchlist() |
| 2 | AI Finance Agent page | Stock analyst state | add or remove ticker event | chiama | ai_stock_analyst_agent/agent/agent.py:180 | def add_to_watchlist |
| 3 | Stock analyst state | AI Finance Agent page | updated watchlist symbols | trasferisce | ai_stock_analyst_agent/agent/agent.py:298 | State.watchlist |

### Automated browser task execution

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, hardware |
| nodes | User, Browser Operator page, Browser automation state, Ollama, Playwright browser, External websites |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Browser Operator page | Run Task button |

**Effects**

| node | what |
| --- | --- |
| Browser Operator page | final browser automation result is displayed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Browser Operator page | task description and click on Run Task | attiva | browser_use_locally/browser_agent/browser_agent.py:59 | Run Task |
| 2 | Browser Operator page | Browser automation state | task execution event | chiama | browser_use_locally/browser_agent/browser_agent.py:60 | on_click=State.execute_task |
| 3 | Browser automation state | Ollama | browsing plan and action prompts for qwen2.5:latest | chiama | browser_use_locally/browser_agent/browser_agent.py:32 | ChatOllama( |
| 4 | Browser automation state | Playwright browser | automated browser navigation and DOM actions | attiva | browser_use_locally/browser_agent/browser_agent.py:38 | result = await agent.run() |
| 5 | Playwright browser | External websites | HTTP navigation and page interactions | chiama | browser_use_locally/browser_agent/browser_agent.py:38 | result = await agent.run() |
| 6 | Browser automation state | Browser Operator page | final extracted task output | trasferisce | browser_use_locally/browser_agent/browser_agent.py:24 | self.output = result.final_result() |

### GitHub repository indexing

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, dati |
| nodes | User, GitHub Repository Chat page, GitHub RAG state, GitHub, Ollama, GitHub Chroma store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | GitHub Repository Chat page | Process button |

**Effects**

| node | what |
| --- | --- |
| GitHub Chroma store | GitHub repository content is indexed in local Chroma |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | GitHub Repository Chat page | owner/repo name and click on Process | attiva | chat_with_github/chat/chat.py:337 | Process |
| 2 | GitHub Repository Chat page | GitHub RAG state | repository load request | chiama | chat_with_github/chat/chat.py:338 | on_click=State.handle_repo_input |
| 3 | GitHub RAG state | GitHub | authenticated repository content request via GithubLoader | chiama | chat_with_github/chat/chat.py:130 | app.add(f"repo:{self.repo} type:repo" |
| 4 | GitHub RAG state | Ollama | repository text chunks for llama3:instruct embeddings | chiama | chat_with_github/chat/chat.py:78 | "embedder": |
| 5 | GitHub RAG state | GitHub Chroma store | embedded repository vectors written to temp Chroma dir | scrive | chat_with_github/chat/chat.py:77 | "provider": "chroma" |
| 6 | GitHub RAG state | GitHub Repository Chat page | knowledge base indexing status message | trasferisce | chat_with_github/chat/chat.py:133 | Added {self.repo} to knowledge base! |

### GitHub repository question answering

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, GitHub Repository Chat page, GitHub RAG state, GitHub Chroma store, Ollama |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | GitHub Repository Chat page | Send button |

**Effects**

| node | what |
| --- | --- |
| GitHub Repository Chat page | repository answer is displayed in the chat view |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | GitHub Repository Chat page | question about the repository | attiva | chat_with_github/chat/chat.py:220 | on_submit=State.process_question |
| 2 | GitHub Repository Chat page | GitHub RAG state | question form payload | chiama | chat_with_github/chat/chat.py:93 | async def process_question |
| 3 | GitHub Chroma store | GitHub RAG state | relevant indexed repository chunks | legge | chat_with_github/chat/chat.py:107 | answer = app.chat(question) |
| 4 | GitHub RAG state | Ollama | question and retrieved repository context to llama3:instruct | chiama | chat_with_github/chat/chat.py:107 | answer = app.chat(question) |
| 5 | GitHub RAG state | GitHub Repository Chat page | generated answer appended to chat | trasferisce | chat_with_github/chat/chat.py:110 | self.chats[self.current_chat][-1].answer = answer |

### Local PDF upload and indexing

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | User, PDF Chat page, PDF RAG state, PDF uploaded files, Ollama, PDF Chroma store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | PDF Chat page | Add to Knowledge Base button |

**Effects**

| node | what |
| --- | --- |
| PDF Chroma store | PDF content is indexed in local Chroma |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | PDF Chat page | selected PDF and click on Add to Knowledge Base | attiva | chat_with_pdf_locally/chat/components/chat.py:305 | Add to Knowledge Base |
| 2 | PDF Chat page | PDF RAG state | uploaded PDF bytes | chiama | chat_with_pdf_locally/chat/components/chat.py:306 | State.handle_upload(rx.upload_files()) |
| 3 | PDF RAG state | PDF uploaded files | PDF saved to Reflex upload directory | scrive | chat_with_pdf_locally/chat/components/chat.py:143 | file_object.write(upload_data) |
| 4 | PDF uploaded files | PDF RAG state | PDF path read by EmbedChain | legge | chat_with_pdf_locally/chat/components/chat.py:151 | app.add(str(outfile), data_type="pdf_file") |
| 5 | PDF RAG state | Ollama | PDF chunks embedded with llama3.2:latest | chiama | chat_with_pdf_locally/chat/components/chat.py:93 | "embedder": |
| 6 | PDF RAG state | PDF Chroma store | indexed PDF embeddings stored in Chroma | scrive | chat_with_pdf_locally/chat/components/chat.py:92 | "provider": "chroma" |
| 7 | PDF RAG state | PDF Chat page | base64 PDF preview and upload status | trasferisce | chat_with_pdf_locally/chat/components/chat.py:148 | self.base64_pdf = base64_pdf |

### Local PDF question answering

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, PDF Chat page, PDF RAG state, PDF Chroma store, Ollama |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | PDF Chat page | Send button |

**Effects**

| node | what |
| --- | --- |
| PDF Chat page | answer from Llama 3.2 is rendered in the conversation |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | PDF Chat page | question about the uploaded PDF | attiva | chat_with_pdf_locally/chat/components/chat.py:261 | on_submit=State.process_question |
| 2 | PDF Chat page | PDF RAG state | question form payload | chiama | chat_with_pdf_locally/chat/components/chat.py:104 | async def process_question |
| 3 | PDF Chroma store | PDF RAG state | matching PDF passages from local Chroma | legge | chat_with_pdf_locally/chat/components/chat.py:118 | answer = app.chat(question) |
| 4 | PDF RAG state | Ollama | question and PDF context sent to llama3.2:latest | chiama | chat_with_pdf_locally/chat/components/chat.py:118 | answer = app.chat(question) |
| 5 | PDF RAG state | PDF Chat page | answer rendered in chat history | trasferisce | chat_with_pdf_locally/chat/components/chat.py:121 | self.chats[self.current_chat][-1].answer = answer |

### DeepSeek-R1 local conversation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, DeepSeek-R1 Chat page, DeepSeek-R1 Chat state, Ollama |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | DeepSeek-R1 Chat page | Send button |

**Effects**

| node | what |
| --- | --- |
| DeepSeek-R1 Chat page | streamed DeepSeek-R1 reply appears in the active chat |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | DeepSeek-R1 Chat page | prompt submitted in chat bar | attiva | deepseek_r1_chatui/chat/components/chat.py:94 | on_submit=State.process_question |
| 2 | DeepSeek-R1 Chat page | DeepSeek-R1 Chat state | question form data | chiama | deepseek_r1_chatui/chat/state.py:62 | async def process_question |
| 3 | DeepSeek-R1 Chat state | Ollama | formatted chat history and question streamed to deepseek-r1:1.5b | chiama | deepseek_r1_chatui/chat/state.py:97 | ollama_client.chat( |
| 4 | DeepSeek-R1 Chat state | DeepSeek-R1 Chat page | streamed assistant tokens | trasferisce | deepseek_r1_chatui/chat/state.py:104 | self.chats[self.current_chat][-1].answer += |

### DeepSeek-R1 PDF indexing

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | User, DeepSeek-R1 RAG page, DeepSeek-R1 RAG state, DeepSeek-R1 temp PDFs, Hugging Face |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | DeepSeek-R1 RAG page | Add to Knowledge Base button |

**Effects**

| node | what |
| --- | --- |
| DeepSeek-R1 RAG state | in-memory LlamaIndex VectorStoreIndex is initialized for queries |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | DeepSeek-R1 RAG page | selected PDF and click on Add to Knowledge Base | attiva | deepseek_r1_rag/chat/components/chat.py:340 | Add to Knowledge Base |
| 2 | DeepSeek-R1 RAG page | DeepSeek-R1 RAG state | uploaded PDF file bytes | chiama | deepseek_r1_rag/chat/components/chat.py:341 | State.handle_upload(rx.upload_files()) |
| 3 | DeepSeek-R1 RAG state | DeepSeek-R1 temp PDFs | PDF written to temporary directory | scrive | deepseek_r1_rag/chat/components/chat.py:178 | file_object.write(upload_data) |
| 4 | DeepSeek-R1 temp PDFs | DeepSeek-R1 RAG state | PDF documents loaded by SimpleDirectoryReader | legge | deepseek_r1_rag/chat/components/chat.py:105 | docs = loader.load_data() |
| 5 | DeepSeek-R1 RAG state | Hugging Face | download of BAAI/bge-large-en-v1.5 embedding weights | chiama | deepseek_r1_rag/chat/components/chat.py:93 | HuggingFaceEmbedding( |
| 6 | DeepSeek-R1 RAG state | DeepSeek-R1 RAG page | base64 preview and indexing status | trasferisce | deepseek_r1_rag/chat/components/chat.py:188 | Added {self.pdf_filename} to knowledge base |

### DeepSeek-R1 PDF question answering

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, DeepSeek-R1 RAG page, DeepSeek-R1 RAG state, Ollama |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | DeepSeek-R1 RAG page | Send button |

**Effects**

| node | what |
| --- | --- |
| DeepSeek-R1 RAG page | streamed RAG answer appears in chat |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | DeepSeek-R1 RAG page | question about the indexed PDF | attiva | deepseek_r1_rag/chat/components/chat.py:296 | on_submit=State.process_question |
| 2 | DeepSeek-R1 RAG page | DeepSeek-R1 RAG state | question form payload | chiama | deepseek_r1_rag/chat/components/chat.py:128 | async def process_question |
| 3 | DeepSeek-R1 RAG state | Ollama | retrieved PDF context and query streamed to deepseek-r1:1.5b | chiama | deepseek_r1_rag/chat/components/chat.py:142 | self._query_engine.query(question) |
| 4 | DeepSeek-R1 RAG state | DeepSeek-R1 RAG page | streamed answer text | trasferisce | deepseek_r1_rag/chat/components/chat.py:149 | self.chats[self.current_chat][-1].answer = answer |

### Video upload and analysis

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | User, Multimodal AI Agent page, Video analysis state, Uploaded videos, Gemini AI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Multimodal AI Agent page | Upload button |
| controllo dell'interfaccia | Multimodal AI Agent page | Analyze & Research button |

**Effects**

| node | what |
| --- | --- |
| Multimodal AI Agent page | generated video description is displayed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Multimodal AI Agent page | video file upload and click on Analyze & Research | attiva | multi_modal_ai_agent/multi_modal_agent/multi_modal_agent.py:125 | Upload |
| 2 | Multimodal AI Agent page | Video analysis state | uploaded video bytes and analysis trigger | chiama | multi_modal_ai_agent/multi_modal_agent/multi_modal_agent.py:152 | on_click=State.analyze_video |
| 3 | Video analysis state | Uploaded videos | video saved in Reflex upload directory | scrive | multi_modal_ai_agent/multi_modal_agent/multi_modal_agent.py:32 | file_object.write(upload_data) |
| 4 | Uploaded videos | Video analysis state | stored video path read for Gemini upload | legge | multi_modal_ai_agent/multi_modal_agent/multi_modal_agent.py:63 | client.files.upload(file=str(self.video)) |
| 5 | Video analysis state | Gemini AI | uploaded video and description prompt for gemini-2.0-flash | chiama | multi_modal_ai_agent/multi_modal_agent/multi_modal_agent.py:69 | client.models.generate_content( |
| 6 | Video analysis state | Multimodal AI Agent page | markdown analysis response | trasferisce | multi_modal_ai_agent/multi_modal_agent/multi_modal_agent.py:78 | self.result = response.text |

### Medical image upload and diagnosis

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | User, Medical Imaging Analysis page, Medical analysis state, Medical uploaded images, Gemini AI, DuckDuckGo |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Medical Imaging Analysis page | Upload Image button |
| controllo dell'interfaccia | Medical Imaging Analysis page | Analyze Image button |

**Effects**

| node | what |
| --- | --- |
| Medical Imaging Analysis page | diagnostic markdown report is rendered |
| Medical uploaded images | temporary uploaded image file is removed from disk |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Medical Imaging Analysis page | medical image upload and click on Analyze Image | attiva | multi_modal_medical_agent/agent/agent.py:185 | Upload Image |
| 2 | Medical Imaging Analysis page | Medical analysis state | image file bytes and analysis trigger | chiama | multi_modal_medical_agent/agent/agent.py:224 | on_click=MedicalState.analyze_image |
| 3 | Medical analysis state | Medical uploaded images | uploaded and Pillow-resized image file | scrive | multi_modal_medical_agent/agent/agent.py:75 | file_object.write(upload_data) |
| 4 | Medical uploaded images | Medical analysis state | resized image file for diagnosis | legge | multi_modal_medical_agent/agent/agent.py:109 | Image.open(self._temp_image_path) |
| 5 | Medical analysis state | Gemini AI | radiology prompt and medical image via Phidata Agent | chiama | multi_modal_medical_agent/agent/agent.py:118 | self.medical_agent.run(self.query, images= |
| 6 | Medical analysis state | DuckDuckGo | medical literature and protocol search | chiama | multi_modal_medical_agent/agent/agent.py:89 | tools=[DuckDuckGo()] |
| 7 | Medical analysis state | Medical uploaded images | temporary image removal in finally block | scrive | multi_modal_medical_agent/agent/agent.py:130 | os.remove(self._temp_image_path) |
| 8 | Medical analysis state | Medical Imaging Analysis page | structured diagnostic markdown report | trasferisce | multi_modal_medical_agent/agent/agent.py:121 | self.analysis_result = result.content |

### AI news search and synthesis

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, AI News Agent page, News Swarm agents, DuckDuckGo, Ollama |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | AI News Agent page | Process News button |

**Effects**

| node | what |
| --- | --- |
| AI News Agent page | synthesized news summary is displayed with a copy action |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | AI News Agent page | news topic and click on Process News | attiva | news_agent/news_agent/news_agent.py:149 | Process News |
| 2 | AI News Agent page | News Swarm agents | topic research trigger | chiama | news_agent/news_agent/news_agent.py:150 | on_click=State.process_news |
| 3 | News Swarm agents | DuckDuckGo | recent news text query via fetch_latest_news tool | chiama | news_agent/news_agent/news_agent.py:23 | search_engine.text(query, max_results=3) |
| 4 | News Swarm agents | Ollama | search_agent and summary_agent Swarm calls on llama3.2 | chiama | news_agent/news_agent/news_agent.py:113 | summary_response = client.run( |
| 5 | News Swarm agents | AI News Agent page | synthesized markdown news summary | trasferisce | news_agent/news_agent/news_agent.py:124 | self.final_summary = summary_response.messages[-1]["content"] |

### Iterative deep web research

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | User, Research Assistant page, Research workflow, Gemini AI, SerpApi, Jina Reader |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Research Assistant page | Start Research button |

**Effects**

| node | what |
| --- | --- |
| Research Assistant page | final research report and process logs are displayed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Research Assistant page | research query and click on Start Research | attiva | open_deep_researcher/researcher/researcher.py:334 | Start Research |
| 2 | Research Assistant page | Research workflow | research query submission | chiama | open_deep_researcher/researcher/researcher.py:335 | on_click=ResearchState.handle_submit |
| 3 | Research workflow | Gemini AI | query generation, usefulness checks, context extraction, and final report synthesis | chiama | open_deep_researcher/researcher/researcher.py:28 | model.generate_content(prompt) |
| 4 | Research workflow | SerpApi | Google search queries returning organic result URLs | chiama | open_deep_researcher/researcher/researcher.py:66 | session.get(SERPAPI_URL, params=params) |
| 5 | Research workflow | Jina Reader | target URLs fetched as extracted webpage text | chiama | open_deep_researcher/researcher/researcher.py:84 | session.get(full_url, headers=headers) |
| 6 | Research workflow | Research Assistant page | streaming progress logs and final markdown report | trasferisce | open_deep_researcher/researcher/researcher.py:302 | self.final_report = await generate_final_report_async( |

### Fitness profile context injection and chat

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | User, Fitness profile and chat page, Fitness chat state, Gemini AI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Fitness profile and chat page | Profile form inputs and dropdowns |
| controllo dell'interfaccia | Fitness profile and chat page | Chat send button |

**Effects**

| node | what |
| --- | --- |
| Fitness profile and chat page | profile-aware Gemini response is streamed to the chat tab |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Fitness profile and chat page | profile metrics selection and chat prompt submission | attiva | rag_app/rag_app/rag/shared/chat.py:41 | on_click=State.send_prompt |
| 2 | Fitness profile and chat page | Fitness chat state | profile updates and user prompt | chiama | rag_app/rag_app/rag/state.py:49 | async def set_profile_stats |
| 3 | Fitness chat state | Gemini AI | profile-seeded chat history and user message | chiama | rag_app/rag_app/rag/state.py:100 | chat_session.send_message(message) |
| 4 | Fitness chat state | Fitness profile and chat page | word-by-word streamed Gemini response | trasferisce | rag_app/rag_app/rag/state.py:91 | self.chat_history[-1]["message"] += |

### Excel spreadsheet ingestion with Docling

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | User, Excel RAG page, Excel RAG state, Excel temp files, Hugging Face |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Excel RAG page | Add to Knowledge Base button |

**Effects**

| node | what |
| --- | --- |
| Excel RAG state | in-memory Docling VectorStoreIndex is cached in State.file_cache |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Excel RAG page | selected Excel workbook and click on Add to Knowledge Base | attiva | rag_with_docling/chat/chat.py:352 | Add to Knowledge Base |
| 2 | Excel RAG page | Excel RAG state | uploaded spreadsheet bytes | chiama | rag_with_docling/chat/chat.py:353 | State.handle_upload(rx.upload_files()) |
| 3 | Excel RAG state | Excel temp files | Excel workbook written to temporary directory | scrive | rag_with_docling/chat/chat.py:116 | f.write(upload_data) |
| 4 | Excel temp files | Excel RAG state | parsed workbook documents and DataFrame rows | legge | rag_with_docling/chat/chat.py:126 | docs = loader.load_data() |
| 5 | Excel RAG state | Hugging Face | download of BAAI/bge-large-en-v1.5 embedding model | chiama | rag_with_docling/chat/chat.py:129 | HuggingFaceEmbedding( |
| 6 | Excel RAG state | Excel RAG page | upload confirmation message | trasferisce | rag_with_docling/chat/chat.py:167 | Uploaded {file_name} successfully |

### Excel spreadsheet question answering

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Excel RAG page, Excel RAG state, Ollama |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Excel RAG page | Process form submit button |

**Effects**

| node | what |
| --- | --- |
| Excel RAG page | streamed answer about the Excel data is displayed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Excel RAG page | question about the uploaded spreadsheet | attiva | rag_with_docling/chat/chat.py:304 | on_submit=State.process_query |
| 2 | Excel RAG page | Excel RAG state | question form payload | chiama | rag_with_docling/chat/chat.py:190 | async def process_query |
| 3 | Excel RAG state | Ollama | retrieved Excel chunks and question streamed to deepseek-r1:1.5b | chiama | rag_with_docling/chat/chat.py:205 | self._query_engine.query(question) |
| 4 | Excel RAG state | Excel RAG page | streamed answer tokens | trasferisce | rag_with_docling/chat/chat.py:211 | self.chats[self.current_chat][-1].answer = answer |

### CI Reflex export check

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | Developer, GitHub, Github Actions, CI export pipeline, PyPI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub | push to main or pull request to main |

**Effects**

| node | what |
| --- | --- |
| CI export pipeline | uv run reflex export validates frontend and backend compilation for all 13 apps |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | GitHub | push to main or pull request | attiva | .github/workflows/export.yml:7 | branches: [main] |
| 2 | GitHub | Github Actions | workflow trigger for Check Export | attiva | .github/workflows/export.yml:1 | name: Check Export |
| 3 | Github Actions | CI export pipeline | matrix execution across all 13 rxconfig.py folders | chiama | .github/workflows/export.yml:30 | folder: ${{ fromJson(needs.find-folders.outputs.folders) }} |
| 4 | CI export pipeline | PyPI | uv pip install -r requirements.txt for each app | chiama | .github/workflows/export.yml:40 | uv pip install -r requirements.txt |
| 5 | CI export pipeline | GitHub | git clone of openai/swarm during news_agent install | chiama | news_agent/requirements.txt:2 | git+https://github.com/openai/swarm.git |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| python-project | agentic_rag | agentic_rag/requirements.txt |
| python-project | ai_stock_analyst_agent | ai_stock_analyst_agent/requirements.txt |
| python-project | browser_use_locally | browser_use_locally/requirements.txt |
| python-project | chat_with_github | chat_with_github/requirements.txt |
| python-project | chat_with_pdf_locally | chat_with_pdf_locally/requirements.txt |
| python-project | deepseek_r1_chatui | deepseek_r1_chatui/requirements.txt |
| python-project | deepseek_r1_rag | deepseek_r1_rag/requirements.txt |
| python-project | multi_modal_ai_agent | multi_modal_ai_agent/requirements.txt |
| python-project | multi_modal_medical_agent | multi_modal_medical_agent/requirements.txt |
| python-project | news_agent | news_agent/requirements.txt |
| python-project | open_deep_researcher | open_deep_researcher/requirements.txt |
| python-project | rag_app | rag_app/requirements.txt |
| python-project | rag_with_docling | rag_with_docling/requirements.txt |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | build | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | module | app | web | yes | agentic_rag | pip | agentic_rag/requirements.txt |  | python | `[{"tool": "python", "version": "3.12", "declared_in": ".github/workflows/export.yml:36"}]` | python, reflex, agno, google-genai, google-generativeai, pgvector, postgresql, psycopg, sqlalchemy, pypdf, duckduckgo-search, qdrant-client, beautifulsoup4, react-loading-icons, uv, docker | `{"command": "reflex run", "declared_in": "agentic_rag/README.md:86", "port": null}` | `{"command": "uv run reflex export", "declared_in": ".github/workflows/export.yml:43"}` | Reflex web app that answers questions on an uploaded PDF with an agentic RAG on Gemini, pgvector and web search. |
|  | module | app | web | yes | ai_stock_analyst_agent | pip | ai_stock_analyst_agent/requirements.txt |  | python | `[{"tool": "python", "version": "3.12", "declared_in": ".github/workflows/export.yml:36"}]` | python, reflex, agno, google-genai, google-generativeai, yfinance, duckduckgo-search, react-loading-icons, uv | `{"command": "reflex run", "declared_in": "ai_stock_analyst_agent/README.md:46", "port": null}` | `{"command": "uv run reflex export", "declared_in": ".github/workflows/export.yml:43"}` | Reflex web app with an Agno agent on Gemini that analyses stocks from Yahoo Finance data and web search. |
|  | module | app | web | yes | browser_use_locally | pip | browser_use_locally/requirements.txt |  | python, javascript | `[{"tool": "python", "version": "3.12", "declared_in": ".github/workflows/export.yml:36"}]` | python, reflex, browser-use, langchain-ollama, ollama, playwright, react, chakra-ui, next-themes, uv | `{"command": "reflex run", "declared_in": "browser_use_locally/README.md:44", "port": null}` | `{"command": "uv run reflex export", "declared_in": ".github/workflows/export.yml:43"}` | Reflex web app that automates a browser task described in text with Browser Use and a local Ollama model. |
|  | module | app | web | yes | chat_with_github | pip | chat_with_github/requirements.txt |  | python | `[{"tool": "python", "version": "3.12", "declared_in": ".github/workflows/export.yml:36"}]` | python, reflex, embedchain, ollama, chromadb, react-loading-icons, uv | `{"command": "reflex run", "declared_in": "chat_with_github/README.md:34", "port": null}` | `{"command": "uv run reflex export", "declared_in": ".github/workflows/export.yml:43"}` | Reflex web app that answers questions on a GitHub repository with an EmbedChain RAG on a local Ollama model. |
|  | module | app | web | yes | chat_with_pdf_locally | pip | chat_with_pdf_locally/requirements.txt |  | python, javascript | `[{"tool": "python", "version": "3.12", "declared_in": ".github/workflows/export.yml:36"}]` | python, reflex, embedchain, ollama, chromadb, react, chakra-ui, next-themes, react-loading-icons, uv | `{"command": "reflex run", "declared_in": "chat_with_pdf_locally/README.md:38", "port": null}` | `{"command": "uv run reflex export", "declared_in": ".github/workflows/export.yml:43"}` | Reflex web app that answers questions on an uploaded PDF with an EmbedChain RAG on a local Llama 3.2. |
|  | module | app | web | yes | deepseek_r1_chatui | pip | deepseek_r1_chatui/requirements.txt |  | python | `[{"tool": "python", "version": "3.12", "declared_in": ".github/workflows/export.yml:36"}]` | python, reflex, langchain, ollama, react-loading-icons, uv | `{"command": "reflex run", "declared_in": "deepseek_r1_chatui/README.md:31", "port": null}` | `{"command": "uv run reflex export", "declared_in": ".github/workflows/export.yml:43"}` | Reflex ChatGPT-style web chat with DeepSeek-r1 running locally through Ollama. |
|  | module | app | web | yes | deepseek_r1_rag | pip | deepseek_r1_rag/requirements.txt |  | python, javascript | `[{"tool": "python", "version": "3.12", "declared_in": ".github/workflows/export.yml:36"}]` | python, reflex, ollama, llamaindex, huggingface, react, chakra-ui, next-themes, react-loading-icons, uv | `{"command": "reflex run", "declared_in": "deepseek_r1_rag/README.md:38", "port": null}` | `{"command": "uv run reflex export", "declared_in": ".github/workflows/export.yml:43"}` | Reflex web app that answers questions on an uploaded PDF with a LlamaIndex RAG on a local DeepSeek-r1. |
|  | module | app | web | yes | multi_modal_ai_agent | pip | multi_modal_ai_agent/requirements.txt |  | python | `[{"tool": "python", "version": "3.12", "declared_in": ".github/workflows/export.yml:36"}]` | python, reflex, google-generativeai, phidata, duckduckgo-search, agno, tailwind, uv | `{"command": "reflex run", "declared_in": "multi_modal_ai_agent/README.md:41", "port": null}` | `{"command": "uv run reflex export", "declared_in": ".github/workflows/export.yml:43"}` | Reflex web app that answers questions on an uploaded video with a Gemini agent that also searches the web. |
|  | module | app | web | yes | multi_modal_medical_agent | pip | multi_modal_medical_agent/requirements.txt |  | python | `[{"tool": "python", "version": "3.12", "declared_in": ".github/workflows/export.yml:36"}]` | python, reflex, phidata, agno, google-generativeai, duckduckgo-search, pillow, tailwind, uv | `{"command": "reflex run", "declared_in": "multi_modal_medical_agent/README.md:46", "port": null}` | `{"command": "uv run reflex export", "declared_in": ".github/workflows/export.yml:43"}` | Reflex web app that analyses an uploaded medical image with a Gemini agent and web search. |
|  | module | app | web | yes | news_agent | pip | news_agent/requirements.txt |  | python | `[{"tool": "python", "version": "3.12", "declared_in": ".github/workflows/export.yml:36"}]` | python, reflex, openai-swarm, duckduckgo-search, python-dotenv, ollama, uv | `{"command": "reflex run", "declared_in": "news_agent/README.md:40", "port": null}` | `{"command": "uv run reflex export", "declared_in": ".github/workflows/export.yml:43"}` | Reflex web app where OpenAI Swarm agents on a local Llama 3.2 research news on a topic and write a summary. |
|  | module | app | web | yes | open_deep_researcher | pip | open_deep_researcher/requirements.txt |  | python | `[{"tool": "python", "version": "3.12", "declared_in": ".github/workflows/export.yml:36"}]` | python, reflex, google-generativeai, aiohttp, uv | `{"command": "reflex run", "declared_in": "open_deep_researcher/README.md:74", "port": null}` | `{"command": "uv run reflex export", "declared_in": ".github/workflows/export.yml:43"}` | Reflex web app of an iterative research agent on Gemini, SerpApi and Jina that writes a report on a query. |
|  | module | app | web | yes | rag_app | pip | rag_app/requirements.txt |  | python | `[{"tool": "python", "version": "3.12", "declared_in": ".github/workflows/export.yml:36"}]` | python, reflex, google-generativeai, uv | `{"command": "reflex run", "declared_in": null, "port": null}` | `{"command": "uv run reflex export", "declared_in": ".github/workflows/export.yml:43"}` | Reflex chat web app on Google Gemini. |
|  | module | app | web | yes | rag_with_docling | pip | rag_with_docling/requirements.txt |  | python | `[{"tool": "python", "version": "3.12", "declared_in": ".github/workflows/export.yml:36"}]` | python, reflex, agno, llamaindex, docling, ollama, huggingface, pandas, react-loading-icons, uv | `{"command": "reflex run", "declared_in": "rag_with_docling/README.md:38", "port": null}` | `{"command": "uv run reflex export", "declared_in": ".github/workflows/export.yml:43"}` | Reflex web app that answers questions on an uploaded Excel file with Docling and a local DeepSeek-r1. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
|  | servizio o API | agentic_rag/requirements.txt:11, ai_stock_analyst_agent/requirements.txt:6, multi_modal_ai_agent/requirements.txt:3, multi_modal_medical_agent/requirements.txt:3, open_deep_researcher/requirements.txt:2, rag_app/requirements.txt:2 | geminiai | agentic_rag/chat/components/chat.py::get_agentic_rag_agent, ai_stock_analyst_agent/agent/agent.py::State._create_agent, multi_modal_ai_agent/multi_modal_agent/multi_modal_agent.py::State.analyze_video, multi_modal_ai_agent/multi_modal_agent/multi_modal_agent_agno.py::State.analyze_video, multi_modal_medical_agent/agent/agent.py::MedicalState.medical_agent, open_deep_researcher/researcher/researcher.py::call_google_gemini, rag_app/rag_app/rag/state.py::State.send_message_to_chat |  |
|  | servizio o API | browser_use_locally/requirements.txt:4, chat_with_github/requirements.txt:3, chat_with_pdf_locally/requirements.txt:3, deepseek_r1_chatui/requirements.txt:3, deepseek_r1_rag/requirements.txt:2, news_agent/README.md:34, rag_with_docling/requirements.txt:4 | ollama | browser_use_locally/browser_agent/browser_agent.py::State.run_search, chat_with_github/chat/chat.py::State.get_app, chat_with_pdf_locally/chat/components/chat.py::State.get_app, deepseek_r1_chatui/chat/state.py::State.process_question, deepseek_r1_rag/chat/components/chat.py::State.setup_llamaindex, news_agent/news_agent/news_agent.py::State.process_news, rag_with_docling/chat/chat.py::State.load_llm |  |
|  | database | agentic_rag/chat/components/chat.py:25, agentic_rag/requirements.txt:7, agentic_rag/requirements.txt:8 | postgresql | agentic_rag/chat/components/chat.py::get_agentic_rag_agent, agentic_rag/chat/components/chat.py::State.handle_upload, agentic_rag/chat/components/chat.py::State.process_question, agentic_rag/chat/components/chat.py::State.clear_knowledge_base |  |
| DuckDuckGo | servizio o API | agentic_rag/requirements.txt:5, multi_modal_ai_agent/requirements.txt:4, multi_modal_medical_agent/requirements.txt:4, news_agent/requirements.txt:3 |  | agentic_rag/chat/components/chat.py::get_agentic_rag_agent, multi_modal_ai_agent/multi_modal_agent/multi_modal_agent_agno.py::State.analyze_video, multi_modal_medical_agent/agent/agent.py::MedicalState.medical_agent, news_agent/news_agent/news_agent.py::fetch_latest_news |  |
| Yahoo Finance | servizio o API | ai_stock_analyst_agent/requirements.txt:5 |  | ai_stock_analyst_agent/agent/agent.py::State._create_agent |  |
|  | servizio o API | chat_with_github/chat/chat.py:8, news_agent/requirements.txt:2, .github/workflows/export.yml:6 | github | chat_with_github/chat/chat.py::State.get_loader, chat_with_github/chat/chat.py::State.handle_repo_input |  |
|  | servizio o API | deepseek_r1_rag/requirements.txt:4, rag_with_docling/requirements.txt:5 | huggingface | deepseek_r1_rag/chat/components/chat.py::State.setup_llamaindex, rag_with_docling/chat/chat.py::State.handle_upload |  |
| SerpApi | servizio o API | open_deep_researcher/researcher/researcher.py:15 |  | open_deep_researcher/researcher/researcher.py::perform_search_async | https://serpapi.com/search |
|  | servizio o API | open_deep_researcher/researcher/researcher.py:16 | jina-reader | open_deep_researcher/researcher/researcher.py::fetch_webpage_text_async | https://r.jina.ai/ |
| External websites | servizio o API | browser_use_locally/browser_agent/browser_agent.py:30 |  | browser_use_locally/browser_agent/browser_agent.py::State.run_search |  |
|  | servizio o API | .github/workflows/export.yml:1 | github.actions | .github/workflows/export.yml |  |
| PyPI | servizio o API | .github/workflows/export.yml:40 |  | .github/workflows/export.yml |  |
|  | servizio o API | agentic_rag/README.md:52 | docker-hub | agentic_rag/README.md |  |

## 9. Entry points

### route

| module | method | path | literal | handler | at |
| --- | --- | --- | --- | --- | --- |
| agentic_rag | GET | / | app.add_page(index) | agentic_rag/chat/chat.py::index | agentic_rag/chat/chat.py:36 |
| ai_stock_analyst_agent | GET | / | app.add_page(index) | ai_stock_analyst_agent/agent/agent.py::index | ai_stock_analyst_agent/agent/agent.py:374 |
| browser_use_locally | GET | / | app.add_page(index) | browser_use_locally/browser_agent/browser_agent.py::index | browser_use_locally/browser_agent/browser_agent.py:90 |
| chat_with_github | GET | / | route="/" | chat_with_github/chat/chat.py::index | chat_with_github/chat/chat.py:366 |
| chat_with_pdf_locally | GET | / | app.add_page(index) | chat_with_pdf_locally/chat/chat.py::index | chat_with_pdf_locally/chat/chat.py:36 |
| deepseek_r1_chatui | GET | / | app.add_page(index) | deepseek_r1_chatui/chat/chat.py::index | deepseek_r1_chatui/chat/chat.py:29 |
| deepseek_r1_rag | GET | / | app.add_page(index) | deepseek_r1_rag/chat/chat.py::index | deepseek_r1_rag/chat/chat.py:36 |
| multi_modal_ai_agent | GET | / | app.add_page(index) | multi_modal_ai_agent/multi_modal_agent/multi_modal_agent.py::index | multi_modal_ai_agent/multi_modal_agent/multi_modal_agent.py:179 |
| multi_modal_medical_agent | GET | / | app.add_page(index) | multi_modal_medical_agent/agent/agent.py::index | multi_modal_medical_agent/agent/agent.py:262 |
| news_agent | GET | / | route="/" | news_agent/news_agent/news_agent.py::news_page | news_agent/news_agent/news_agent.py:184 |
| open_deep_researcher | GET | / | app.add_page(index | open_deep_researcher/researcher/researcher.py::index | open_deep_researcher/researcher/researcher.py:392 |
| rag_app | GET | / | app.add_page(index) | rag_app/rag_app/rag_app.py::index | rag_app/rag_app/rag_app.py:12 |
| rag_with_docling | GET | / | app.add_page(index) | rag_with_docling/chat/chat.py::index | rag_with_docling/chat/chat.py:412 |

### page

| module | title | rendered_by | at | route |
| --- | --- | --- | --- | --- |
| agentic_rag | Agentic RAG using Gemini 2.0 Flash | agentic_rag/chat/chat.py::index | agentic_rag/chat/chat.py:5 | / |
| ai_stock_analyst_agent | AI Finance Agent | ai_stock_analyst_agent/agent/agent.py::index | ai_stock_analyst_agent/agent/agent.py:343 | / |
| browser_use_locally | Open Source Operator using Browser Use | browser_use_locally/browser_agent/browser_agent.py::index | browser_use_locally/browser_agent/browser_agent.py:45 | / |
| chat_with_github | GitHub Repository Chat | chat_with_github/chat/chat.py::index | chat_with_github/chat/chat.py:272 | / |
| chat_with_pdf_locally | Chat with PDF using Llama 3.2 | chat_with_pdf_locally/chat/chat.py::index | chat_with_pdf_locally/chat/chat.py:5 | / |
| deepseek_r1_chatui | Chat with DeepSeek-r1 Locally | deepseek_r1_chatui/chat/chat.py::index | deepseek_r1_chatui/chat/chat.py:8 | / |
| deepseek_r1_rag | Chat with DeepSeek-R1 | deepseek_r1_rag/chat/chat.py::index | deepseek_r1_rag/chat/chat.py:5 | / |
| multi_modal_ai_agent | Multimodal AI Agent | multi_modal_ai_agent/multi_modal_agent/multi_modal_agent.py::index | multi_modal_ai_agent/multi_modal_agent/multi_modal_agent.py:87 | / |
| multi_modal_medical_agent | Medical Imaging Analysis Agent | multi_modal_medical_agent/agent/agent.py::index | multi_modal_medical_agent/agent/agent.py:246 | / |
| news_agent | AI News Agent | news_agent/news_agent/news_agent.py::news_page | news_agent/news_agent/news_agent.py:137 | / |
| open_deep_researcher | Research Assistant | open_deep_researcher/researcher/researcher.py::index | open_deep_researcher/researcher/researcher.py:314 | / |
| rag_app | User Profile Data / gemini-1.5-flash | rag_app/rag_app/rag_app.py::index | rag_app/rag_app/rag_app.py:7 | / |
| rag_with_docling | Chat with Excel using DeepSeek-R1 | rag_with_docling/chat/chat.py::index | rag_with_docling/chat/chat.py:379 | / |

### action

| module | label | in | at | handler | does |
| --- | --- | --- | --- | --- | --- |
| agentic_rag | New Chat | agentic_rag/chat/chat.py | agentic_rag/chat/chat.py:15 | agentic_rag/chat/components/chat.py::State.create_new_chat | creates a new chat thread |
| agentic_rag | Add to Knowledge Base | agentic_rag/chat/components/chat.py | agentic_rag/chat/components/chat.py:489 | agentic_rag/chat/components/chat.py::State.handle_upload | uploads a PDF and indexes it into PostgreSQL pgvector |
| agentic_rag | Clear Knowledge Base | agentic_rag/chat/components/chat.py | agentic_rag/chat/components/chat.py:495 | agentic_rag/chat/components/chat.py::State.clear_knowledge_base | deletes all vectors from pgvector and clears state |
| agentic_rag | Send | agentic_rag/chat/components/chat.py | agentic_rag/chat/components/chat.py:445 | agentic_rag/chat/components/chat.py::State.process_question | streams an Agentic RAG answer using Gemini and DuckDuckGo |
| ai_stock_analyst_agent | New Chat | ai_stock_analyst_agent/agent/agent.py | ai_stock_analyst_agent/agent/agent.py:353 | ai_stock_analyst_agent/agent/agent.py::State.create_new_chat | starts a new chat thread |
| ai_stock_analyst_agent | Analyze (form) | ai_stock_analyst_agent/agent/agent.py | ai_stock_analyst_agent/agent/agent.py:267 | ai_stock_analyst_agent/agent/agent.py::State.process_question | streams a financial report for the submitted stock question |
| ai_stock_analyst_agent | Analyze (watchlist) | ai_stock_analyst_agent/agent/agent.py | ai_stock_analyst_agent/agent/agent.py:308 | ai_stock_analyst_agent/agent/agent.py::State.process_question | analyzes a specific watchlist ticker symbol |
| ai_stock_analyst_agent | Remove watchlist ticker | ai_stock_analyst_agent/agent/agent.py | ai_stock_analyst_agent/agent/agent.py:302 | ai_stock_analyst_agent/agent/agent.py::State.remove_from_watchlist | removes a ticker symbol from the watchlist |
| ai_stock_analyst_agent | Add | ai_stock_analyst_agent/agent/agent.py | ai_stock_analyst_agent/agent/agent.py:332 | ai_stock_analyst_agent/agent/agent.py::State.add_to_watchlist | adds a ticker symbol to the sidebar watchlist |
| browser_use_locally | Task description | browser_use_locally/browser_agent/browser_agent.py | browser_use_locally/browser_agent/browser_agent.py:53 | browser_use_locally/browser_agent/browser_agent.py::State | updates task_description via Reflex auto-setter |
| browser_use_locally | Run Task | browser_use_locally/browser_agent/browser_agent.py | browser_use_locally/browser_agent/browser_agent.py:60 | browser_use_locally/browser_agent/browser_agent.py::State.execute_task | executes browser automation with Ollama Qwen 2.5 and Playwright |
| chat_with_github | Theme toggle | chat_with_github/chat/chat.py | chat_with_github/chat/chat.py:267 |  | toggles light and dark color mode on the client |
| chat_with_github | Github Repo input | chat_with_github/chat/chat.py | chat_with_github/chat/chat.py:325 | chat_with_github/chat/chat.py::State.update_repo | updates target GitHub repository name |
| chat_with_github | Process | chat_with_github/chat/chat.py | chat_with_github/chat/chat.py:338 | chat_with_github/chat/chat.py::State.handle_repo_input | loads and embeds the GitHub repository into Chroma |
| chat_with_github | Send | chat_with_github/chat/chat.py | chat_with_github/chat/chat.py:220 | chat_with_github/chat/chat.py::State.process_question | answers a question about the indexed repository |
| chat_with_pdf_locally | New Chat | chat_with_pdf_locally/chat/chat.py | chat_with_pdf_locally/chat/chat.py:15 | chat_with_pdf_locally/chat/components/chat.py::State.create_new_chat | creates a new chat thread |
| chat_with_pdf_locally | Add to Knowledge Base | chat_with_pdf_locally/chat/components/chat.py | chat_with_pdf_locally/chat/components/chat.py:306 | chat_with_pdf_locally/chat/components/chat.py::State.handle_upload | saves PDF and indexes it into local Chroma with Ollama embeddings |
| chat_with_pdf_locally | Send | chat_with_pdf_locally/chat/components/chat.py | chat_with_pdf_locally/chat/components/chat.py:261 | chat_with_pdf_locally/chat/components/chat.py::State.process_question | answers a question using Chroma retrieval and Ollama Llama 3.2 |
| deepseek_r1_chatui | Create chat | deepseek_r1_chatui/chat/components/navbar.py | deepseek_r1_chatui/chat/components/navbar.py:75 | deepseek_r1_chatui/chat/state.py::State.create_chat | creates and selects a named chat thread |
| deepseek_r1_chatui | Select chat | deepseek_r1_chatui/chat/components/navbar.py | deepseek_r1_chatui/chat/components/navbar.py:15 | deepseek_r1_chatui/chat/state.py::State.set_chat | switches active chat thread |
| deepseek_r1_chatui | Delete chat | deepseek_r1_chatui/chat/components/navbar.py | deepseek_r1_chatui/chat/components/navbar.py:22 | deepseek_r1_chatui/chat/state.py::State.delete_chat | deletes the active chat thread |
| deepseek_r1_chatui | Send | deepseek_r1_chatui/chat/components/chat.py | deepseek_r1_chatui/chat/components/chat.py:94 | deepseek_r1_chatui/chat/state.py::State.process_question | streams a reply from Ollama DeepSeek-R1 |
| deepseek_r1_rag | New Chat | deepseek_r1_rag/chat/chat.py | deepseek_r1_rag/chat/chat.py:15 | deepseek_r1_rag/chat/components/chat.py::State.create_new_chat | creates a new chat thread |
| deepseek_r1_rag | Add to Knowledge Base | deepseek_r1_rag/chat/components/chat.py | deepseek_r1_rag/chat/components/chat.py:341 | deepseek_r1_rag/chat/components/chat.py::State.handle_upload | uploads PDF and initializes LlamaIndex with Hugging Face embeddings |
| deepseek_r1_rag | Send | deepseek_r1_rag/chat/components/chat.py | deepseek_r1_rag/chat/components/chat.py:296 | deepseek_r1_rag/chat/components/chat.py::State.process_question | queries the LlamaIndex engine with Ollama DeepSeek-R1 |
| multi_modal_ai_agent | Upload | multi_modal_ai_agent/multi_modal_agent/multi_modal_agent.py | multi_modal_ai_agent/multi_modal_agent/multi_modal_agent.py:126 | multi_modal_ai_agent/multi_modal_agent/multi_modal_agent.py::State.handle_upload | saves an uploaded video file to Reflex upload storage |
| multi_modal_ai_agent | Analyze & Research | multi_modal_ai_agent/multi_modal_agent/multi_modal_agent.py | multi_modal_ai_agent/multi_modal_agent/multi_modal_agent.py:152 | multi_modal_ai_agent/multi_modal_agent/multi_modal_agent.py::State.analyze_video | uploads the video to Gemini and requests a description |
| multi_modal_medical_agent | Upload Image | multi_modal_medical_agent/agent/agent.py | multi_modal_medical_agent/agent/agent.py:186 | multi_modal_medical_agent/agent/agent.py::MedicalState.handle_upload | saves an uploaded medical image to Reflex upload storage |
| multi_modal_medical_agent | Analyze Image | multi_modal_medical_agent/agent/agent.py | multi_modal_medical_agent/agent/agent.py:224 | multi_modal_medical_agent/agent/agent.py::MedicalState.analyze_image | resizes the image, runs Gemini + DuckDuckGo analysis, and deletes the file |
| news_agent | Topic input | news_agent/news_agent/news_agent.py | news_agent/news_agent/news_agent.py:145 | news_agent/news_agent/news_agent.py::State.update_topic | updates the news search topic |
| news_agent | Process News | news_agent/news_agent/news_agent.py | news_agent/news_agent/news_agent.py:150 | news_agent/news_agent/news_agent.py::State.process_news | runs the Swarm news search and synthesis workflow |
| news_agent | Copy the Summary | news_agent/news_agent/news_agent.py | news_agent/news_agent/news_agent.py:167 |  | copies the generated news summary to the browser clipboard |
| open_deep_researcher | Research Query/Topic | open_deep_researcher/researcher/researcher.py | open_deep_researcher/researcher/researcher.py:330 | open_deep_researcher/researcher/researcher.py::ResearchState | updates user_query via Reflex auto-setter |
| open_deep_researcher | Start Research | open_deep_researcher/researcher/researcher.py | open_deep_researcher/researcher/researcher.py:335 | open_deep_researcher/researcher/researcher.py::ResearchState.handle_submit | runs iterative Gemini, SerpApi, and Jina Reader research |
| rag_app | Unit radio | rag_app/rag_app/rag/shared/profile_components.py | rag_app/rag_app/rag/shared/profile_components.py:14 | rag_app/rag_app/rag/state.py::State.set_units | switches metric and imperial profile units |
| rag_app | Profile dropdowns | rag_app/rag_app/rag/shared/profile_components.py | rag_app/rag_app/rag/shared/profile_components.py:44 | rag_app/rag_app/rag/state.py::State.set_profile_stats | stores physical stats and lifestyle selections into State.data |
| rag_app | send | rag_app/rag_app/rag/shared/chat.py | rag_app/rag_app/rag/shared/chat.py:41 | rag_app/rag_app/rag/state.py::State.send_prompt | sends the prompt to the Gemini 1.5 Flash chat session |
| rag_with_docling | New Chat | rag_with_docling/chat/chat.py | rag_with_docling/chat/chat.py:391 | rag_with_docling/chat/chat.py::State.create_new_chat | creates a new chat thread |
| rag_with_docling | Add to Knowledge Base | rag_with_docling/chat/chat.py | rag_with_docling/chat/chat.py:353 | rag_with_docling/chat/chat.py::State.handle_upload | parses the uploaded Excel file with Docling and builds a LlamaIndex index |
| rag_with_docling | Process | rag_with_docling/chat/chat.py | rag_with_docling/chat/chat.py:304 | rag_with_docling/chat/chat.py::State.process_query | streams an Ollama DeepSeek-R1 answer grounded in the Excel index |

### workflow

| name | module | at | triggers |
| --- | --- | --- | --- |
| Check Export |  | .github/workflows/export.yml:1 | push (main), pull_request (main) |

## 10. Routes and their callers

| module | method | path | handler | at | callers |
| --- | --- | --- | --- | --- | --- |
| agentic_rag | GET | / | agentic_rag/chat/chat.py::index | agentic_rag/chat/chat.py:36 |  |
| ai_stock_analyst_agent | GET | / | ai_stock_analyst_agent/agent/agent.py::index | ai_stock_analyst_agent/agent/agent.py:374 |  |
| browser_use_locally | GET | / | browser_use_locally/browser_agent/browser_agent.py::index | browser_use_locally/browser_agent/browser_agent.py:90 |  |
| chat_with_github | GET | / | chat_with_github/chat/chat.py::index | chat_with_github/chat/chat.py:366 |  |
| chat_with_pdf_locally | GET | / | chat_with_pdf_locally/chat/chat.py::index | chat_with_pdf_locally/chat/chat.py:36 |  |
| deepseek_r1_chatui | GET | / | deepseek_r1_chatui/chat/chat.py::index | deepseek_r1_chatui/chat/chat.py:29 |  |
| deepseek_r1_rag | GET | / | deepseek_r1_rag/chat/chat.py::index | deepseek_r1_rag/chat/chat.py:36 |  |
| multi_modal_ai_agent | GET | / | multi_modal_ai_agent/multi_modal_agent/multi_modal_agent.py::index | multi_modal_ai_agent/multi_modal_agent/multi_modal_agent.py:179 |  |
| multi_modal_medical_agent | GET | / | multi_modal_medical_agent/agent/agent.py::index | multi_modal_medical_agent/agent/agent.py:262 |  |
| news_agent | GET | / | news_agent/news_agent/news_agent.py::news_page | news_agent/news_agent/news_agent.py:184 |  |
| open_deep_researcher | GET | / | open_deep_researcher/researcher/researcher.py::index | open_deep_researcher/researcher/researcher.py:392 |  |
| rag_app | GET | / | rag_app/rag_app/rag_app.py::index | rag_app/rag_app/rag_app.py:12 |  |
| rag_with_docling | GET | / | rag_with_docling/chat/chat.py::index | rag_with_docling/chat/chat.py:412 |  |

## 11. Calls to external services

| to | what | caller | used_by |
| --- | --- | --- | --- |
| geminiai | GeminiEmbedder generates embeddings for PDF chunks | agentic_rag/chat/components/chat.py:52 | agentic_rag/chat/components/chat.py::State.handle_upload |
| geminiai | Agno Agent streams answers from gemini-2.0-flash | agentic_rag/chat/components/chat.py:288 | agentic_rag/chat/components/chat.py::State.process_question |
| postgresql | PgVector upserts PDF chunks and embeddings into ai.pdf_documents_v2 | agentic_rag/chat/components/chat.py:247 |  |
| postgresql | Agno queries ai.pdf_documents_v2 and reads/writes pdf_agent_memory and pdf_agent_sessions | agentic_rag/chat/components/chat.py:288 |  |
| postgresql | PgVector deletes all vectors in ai.pdf_documents_v2 | agentic_rag/chat/components/chat.py:334 |  |
| DuckDuckGo | Agno DuckDuckGoTools fallback web search during agent.run | agentic_rag/chat/components/chat.py:102 | agentic_rag/chat/components/chat.py::State.process_question |
| geminiai | Agno Agent streams stock analysis from gemini-2.0-flash-exp | ai_stock_analyst_agent/agent/agent.py:153 |  |
| Yahoo Finance | YFinanceTools fetches live stock prices, fundamentals, history, ratings, and news | ai_stock_analyst_agent/agent/agent.py:91 | ai_stock_analyst_agent/agent/agent.py::State.process_question |
| ollama | ChatOllama drives browser_use Agent with qwen2.5:latest | browser_use_locally/browser_agent/browser_agent.py:32 | browser_use_locally/browser_agent/browser_agent.py::State.execute_task |
| External websites | browser_use Agent navigates arbitrary websites via local Playwright browser | browser_use_locally/browser_agent/browser_agent.py:38 | browser_use_locally/browser_agent/browser_agent.py::State.execute_task |
| github | EmbedChain GithubLoader fetches repository contents using GITHUB_TOKEN | chat_with_github/chat/chat.py:130 |  |
| ollama | EmbedChain requests llama3:instruct embeddings from http://localhost:11434 | chat_with_github/chat/chat.py:130 |  |
| ollama | EmbedChain sends RAG prompt to llama3:instruct at http://localhost:11434 | chat_with_github/chat/chat.py:107 |  |
| ollama | EmbedChain requests llama3.2:latest embeddings from http://localhost:11434 | chat_with_pdf_locally/chat/components/chat.py:151 |  |
| ollama | EmbedChain sends PDF RAG query to llama3.2:latest at http://localhost:11434 | chat_with_pdf_locally/chat/components/chat.py:118 |  |
| ollama | ollama.AsyncClient streams chat responses from deepseek-r1:1.5b | deepseek_r1_chatui/chat/state.py:97 |  |
| huggingface | HuggingFaceEmbedding downloads BAAI/bge-large-en-v1.5 weights | deepseek_r1_rag/chat/components/chat.py:93 | deepseek_r1_rag/chat/components/chat.py::State.handle_upload |
| ollama | LlamaIndex streams RAG query responses from deepseek-r1:1.5b | deepseek_r1_rag/chat/components/chat.py:142 |  |
| geminiai | Uploads video file to Gemini Files API and polls status | multi_modal_ai_agent/multi_modal_agent/multi_modal_agent.py:63 |  |
| geminiai | Generates video description with gemini-2.0-flash | multi_modal_ai_agent/multi_modal_agent/multi_modal_agent.py:69 |  |
| geminiai | Phidata Agent sends resized medical image and radiology prompt to gemini-2.0-flash-exp | multi_modal_medical_agent/agent/agent.py:118 |  |
| DuckDuckGo | Phidata DuckDuckGo tool searches medical literature and protocols | multi_modal_medical_agent/agent/agent.py:89 | multi_modal_medical_agent/agent/agent.py::MedicalState.analyze_image |
| DuckDuckGo | DDGS().text retrieves up to 3 recent news articles for the topic | news_agent/news_agent/news_agent.py:23 | news_agent/news_agent/news_agent.py::State.process_news |
| ollama | OpenAI Swarm search_agent runs against llama3.2 via OPENAI_BASE_URL | news_agent/news_agent/news_agent.py:103 |  |
| ollama | OpenAI Swarm summary_agent synthesizes collected news via llama3.2 | news_agent/news_agent/news_agent.py:113 |  |
| geminiai | gemini-1.5-flash generates queries, evaluates usefulness, extracts context, and writes final report | open_deep_researcher/researcher/researcher.py:28 | open_deep_researcher/researcher/researcher.py::ResearchState.handle_submit |
| SerpApi | GET https://serpapi.com/search retrieves Google organic result links | open_deep_researcher/researcher/researcher.py:66 | open_deep_researcher/researcher/researcher.py::ResearchState.handle_submit |
| jina-reader | GET https://r.jina.ai/{url} fetches extracted text of each candidate webpage | open_deep_researcher/researcher/researcher.py:84 | open_deep_researcher/researcher/researcher.py::ResearchState.process_link |
| geminiai | Gemini 1.5 Flash chat_session.send_message answers with injected user profile context | rag_app/rag_app/rag/state.py:100 | rag_app/rag_app/rag/state.py::State.send_prompt |
| huggingface | HuggingFaceEmbedding downloads BAAI/bge-large-en-v1.5 weights | rag_with_docling/chat/chat.py:129 | rag_with_docling/chat/chat.py::State.handle_upload |
| ollama | LlamaIndex query engine streams spreadsheet answers from deepseek-r1:1.5b | rag_with_docling/chat/chat.py:205 |  |
| PyPI | uv pip install -r requirements.txt installs Python packages for each app in CI | .github/workflows/export.yml:40 |  |
| github | pip/uv clones openai/swarm from GitHub during news_agent dependency installation | news_agent/requirements.txt:2 |  |
| docker-hub | documented docker run pulls agnohq/pgvector:16 container image | agentic_rag/README.md:52 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| postgres/ai.pdf_documents_v2 | PostgreSQL pgvector table | agentic_rag/chat/components/chat.py:48, agentic_rag/README.md:71 | entità | agentic_rag/chat/components/chat.py::State.handle_upload, agentic_rag/chat/components/chat.py::State.clear_knowledge_base | agentic_rag/chat/components/chat.py::State.process_question |
| postgres/pdf_agent_memory | PostgreSQL table (Agno PgMemoryDb) | agentic_rag/chat/components/chat.py:41 | entità | agentic_rag/chat/components/chat.py::State.process_question | agentic_rag/chat/components/chat.py::State.process_question |
| postgres/pdf_agent_sessions | PostgreSQL table (Agno PostgresAgentStorage) | agentic_rag/chat/components/chat.py:66 | entità | agentic_rag/chat/components/chat.py::State.process_question | agentic_rag/chat/components/chat.py::State.process_question |
| files/agentic_rag_temp | temporary directory storing uploaded PDF files | agentic_rag/chat/components/chat.py:228 | filesystem | agentic_rag/chat/components/chat.py::State.handle_upload | agentic_rag/chat/components/chat.py::State.handle_upload |
| chroma/chat_with_github | embedded ChromaDB vector store in temporary directory | chat_with_github/chat/chat.py:55, chat_with_github/chat/chat.py:77 | filesystem | chat_with_github/chat/chat.py::State.handle_repo_input | chat_with_github/chat/chat.py::State.process_question |
| files/chat_with_pdf_locally_uploads | Reflex upload directory storing uploaded PDFs | chat_with_pdf_locally/chat/components/chat.py:139 | filesystem | chat_with_pdf_locally/chat/components/chat.py::State.handle_upload | chat_with_pdf_locally/chat/components/chat.py::State.handle_upload |
| chroma/chat_with_pdf_locally | embedded ChromaDB vector store in temporary directory | chat_with_pdf_locally/chat/components/chat.py:74, chat_with_pdf_locally/chat/components/chat.py:92 | filesystem | chat_with_pdf_locally/chat/components/chat.py::State.handle_upload | chat_with_pdf_locally/chat/components/chat.py::State.process_question |
| files/deepseek_r1_rag_temp | temporary directory storing uploaded PDFs for SimpleDirectoryReader | deepseek_r1_rag/chat/components/chat.py:172 | filesystem | deepseek_r1_rag/chat/components/chat.py::State.handle_upload | deepseek_r1_rag/chat/components/chat.py::State.setup_llamaindex |
| files/multi_modal_ai_agent_uploads | Reflex upload directory storing uploaded videos | multi_modal_ai_agent/multi_modal_agent/multi_modal_agent.py:28 | filesystem | multi_modal_ai_agent/multi_modal_agent/multi_modal_agent.py::State.handle_upload | multi_modal_ai_agent/multi_modal_agent/multi_modal_agent.py::State.analyze_video, multi_modal_ai_agent/multi_modal_agent/multi_modal_agent.py::index |
| files/multi_modal_medical_agent_uploads | Reflex upload directory storing uploaded and resized medical images until deleted | multi_modal_medical_agent/agent/agent.py:71 | filesystem | multi_modal_medical_agent/agent/agent.py::MedicalState.handle_upload, multi_modal_medical_agent/agent/agent.py::MedicalState.analyze_image | multi_modal_medical_agent/agent/agent.py::MedicalState.analyze_image, multi_modal_medical_agent/agent/agent.py::analysis_section |
| files/rag_with_docling_temp | temporary directory storing uploaded Excel spreadsheets during indexing | rag_with_docling/chat/chat.py:113 | filesystem | rag_with_docling/chat/chat.py::State.handle_upload | rag_with_docling/chat/chat.py::State.handle_upload |
| memory/rag_app_chat_session | module-global Gemini chat_session shared across Reflex sessions | rag_app/rag_app/rag/state.py:23 | entità | rag_app/rag_app/rag/state.py::State.track_profil_stat_changes, rag_app/rag_app/rag/state.py::State.send_message_to_chat | rag_app/rag_app/rag/state.py::State.track_profil_stat_changes, rag_app/rag_app/rag/state.py::State.send_message_to_chat |
| memory/rag_with_docling_file_cache | in-memory dict caching LlamaIndex query engines by session and filename | rag_with_docling/chat/chat.py:88 | entità | rag_with_docling/chat/chat.py::State.handle_upload | rag_with_docling/chat/chat.py::State.handle_upload |

## 13. Configuration

| kind | declared_in | key | reads | value | note |
| --- | --- | --- | --- | --- | --- |
|  | .github/workflows/export.yml:4 | TELEMETRY_ENABLED |  | no | disables Reflex telemetry in CI |
|  | multi_modal_medical_agent/agent/agent.py:10, agentic_rag/README.md:35, ai_stock_analyst_agent/README.md:40, multi_modal_ai_agent/README.md:35, multi_modal_medical_agent/README.md:40 | GOOGLE_API_KEY | multi_modal_medical_agent/agent/agent.py:86, multi_modal_medical_agent/agent/agent.py:88 |  | also read implicitly inside google-genai, google-generativeai, and Agno Gemini clients |
|  | chat_with_github/chat/chat.py:10 | GITHUB_TOKEN | chat_with_github/chat/chat.py:90 |  |  |
|  | rag_app/rag_app/rag/state.py:7 | KEY | rag_app/rag_app/rag/state.py:8 |  | Gemini API key name specific to rag_app |
|  | news_agent/news_agent/news_agent.py:9 | OPENAI_BASE_URL | news_agent/news_agent/news_agent.py:14 |  | defined in tracked news_agent/.env (values not read) and loaded by load_dotenv for OpenAI Swarm |
|  | news_agent/news_agent/news_agent.py:9 | OPENAI_API_KEY | news_agent/news_agent/news_agent.py:14 |  | defined in tracked news_agent/.env (values not read) and loaded by load_dotenv for OpenAI Swarm |
| literal constant with hardcoded database credentials | agentic_rag/chat/components/chat.py:25 | db_url | agentic_rag/chat/components/chat.py:41, agentic_rag/chat/components/chat.py:49, agentic_rag/chat/components/chat.py:66 |  |  |
| hardcoded placeholder constant | open_deep_researcher/researcher/researcher.py:11 | GEMINI_API_KEY | open_deep_researcher/researcher/researcher.py:18 |  |  |
| hardcoded placeholder constant | open_deep_researcher/researcher/researcher.py:12 | SERPAPI_API_KEY | open_deep_researcher/researcher/researcher.py:64 |  |  |
| hardcoded placeholder constant | open_deep_researcher/researcher/researcher.py:13 | JINA_API_KEY | open_deep_researcher/researcher/researcher.py:82 |  |  |
| literal constant | open_deep_researcher/researcher/researcher.py:15 | SERPAPI_URL | open_deep_researcher/researcher/researcher.py:66 | https://serpapi.com/search |  |
| literal constant | open_deep_researcher/researcher/researcher.py:16 | JINA_BASE_URL | open_deep_researcher/researcher/researcher.py:81 | https://r.jina.ai/ |  |
| literal constant | news_agent/news_agent/news_agent.py:13 | MODEL | news_agent/news_agent/news_agent.py:45, news_agent/news_agent/news_agent.py:75 | llama3.2 |  |
| Reflex config constant | browser_use_locally/rxconfig.py:4 | state_manager_mode |  | StateManagerMode.MEMORY |  |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | needs | in_daodan | from_docs | note | env | configured_in | before | port | surface |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | agentic_rag |  | agentic_rag | uv, pip, install, -r, requirements.txt | ci | dichiarato | .github/workflows/export.yml:40 | uv pip install -r requirements.txt | Installs Python dependencies for agentic_rag in CI. | `{"files": [{"name": "agentic_rag/requirements.txt", "at": "agentic_rag/requirements.txt:1"}], "tools": [{"name": "uv", "at": ".github/workflows/export.yml:34"}, {"name": "python 3.12", "at": ".github/workflows/export.yml:36"}]}` | not measured |  |  |  |  |  |  |  |
| prepares | agentic_rag |  | agentic_rag | docker, run, -d, -e, POSTGRES_DB=ai, -e, POSTGRES_USER=ai, -e, POSTGRES_PASSWORD=$POSTGRES_PASSWORD, -e, PGDATA=/var/lib/postgresql/data/pgdata, -v, pgvolume:/var/lib/postgresql/data, -p, 5532:5432, --name, pgvector, agnohq/pgvector:16 | project | dichiarato | agentic_rag/README.md:44 | docker run -d | Starts the local PostgreSQL 16 + pgvector container on port 5532 for agentic_rag. | `{"env": [{"name": "POSTGRES_DB", "at": "agentic_rag/README.md:45"}, {"name": "POSTGRES_USER", "at": "agentic_rag/README.md:46"}, {"name": "POSTGRES_PASSWORD", "at": "agentic_rag/README.md:47"}, {"name": "PGDATA", "at": "agentic_rag/README.md:48"}], "tools": [{"name": "docker", "at": "agentic_rag/README.md:44"}]}` | not measured | yes | The password literal in agentic_rag/README.md:47 is replaced with $POSTGRES_PASSWORD here; the README also documents creating table pdf_documents_v2 via psql (agentic_rag/README.md:65,71). |  |  |  |  |  |
| builds | agentic_rag |  | agentic_rag | uv, run, reflex, export | ci | dichiarato | .github/workflows/export.yml:43 | uv run reflex export | Builds and exports the agentic_rag Reflex frontend and backend bundles in CI. | `{"env": [{"name": "TELEMETRY_ENABLED", "at": ".github/workflows/export.yml:4"}], "tools": [{"name": "uv", "at": ".github/workflows/export.yml:34"}, {"name": "python 3.12", "at": ".github/workflows/export.yml:36"}]}` | not measured |  |  | `{"TELEMETRY_ENABLED": "false"}` | agentic_rag/rxconfig.py:4 | `[{"root": "agentic_rag", "argv": ["uv", "pip", "install", "-r", "requirements.txt"], "declared_in": ".github/workflows/export.yml:40"}]` |  |  |
| starts | agentic_rag | Agentic RAG | agentic_rag | reflex, run | project | dichiarato | agentic_rag/README.md:86 | reflex run | Starts the Agentic RAG Reflex web application locally. | `{"services": [{"name": "postgresql", "at": "agentic_rag/chat/components/chat.py:25"}], "env": [{"name": "GOOGLE_API_KEY", "at": "agentic_rag/README.md:35"}]}` | not measured | yes |  |  | agentic_rag/rxconfig.py:4 | `[{"root": "agentic_rag", "argv": ["uv", "pip", "install", "-r", "requirements.txt"], "declared_in": ".github/workflows/export.yml:40"}, {"root": "agentic_rag", "argv": ["docker", "run", "-d", "-e", "POSTGRES_DB=ai", "-e", "POSTGRES_USER=ai", "-e", "POSTGRES_PASSWORD=$POSTGRES_PASSWORD", "-e", "PGDATA=/var/lib/postgresql/data/pgdata", "-v", "pgvolume:/var/lib/postgresql/data", "-p", "5532:5432", "--name", "pgvector", "agnohq/pgvector:16"], "declared_in": "agentic_rag/README.md:44"}]` |  | web |
| prepares | ai_stock_analyst_agent |  | ai_stock_analyst_agent | uv, pip, install, -r, requirements.txt | ci | dichiarato | .github/workflows/export.yml:40 | uv pip install -r requirements.txt | Installs Python dependencies for ai_stock_analyst_agent in CI. | `{"files": [{"name": "ai_stock_analyst_agent/requirements.txt", "at": "ai_stock_analyst_agent/requirements.txt:1"}], "tools": [{"name": "uv", "at": ".github/workflows/export.yml:34"}, {"name": "python 3.12", "at": ".github/workflows/export.yml:36"}]}` | not measured |  |  |  |  |  |  |  |
| builds | ai_stock_analyst_agent |  | ai_stock_analyst_agent | uv, run, reflex, export | ci | dichiarato | .github/workflows/export.yml:43 | uv run reflex export | Builds and exports the ai_stock_analyst_agent Reflex app in CI. | `{"env": [{"name": "TELEMETRY_ENABLED", "at": ".github/workflows/export.yml:4"}], "tools": [{"name": "uv", "at": ".github/workflows/export.yml:34"}, {"name": "python 3.12", "at": ".github/workflows/export.yml:36"}]}` | not measured |  |  | `{"TELEMETRY_ENABLED": "false"}` | ai_stock_analyst_agent/rxconfig.py:4 | `[{"root": "ai_stock_analyst_agent", "argv": ["uv", "pip", "install", "-r", "requirements.txt"], "declared_in": ".github/workflows/export.yml:40"}]` |  |  |
| starts | ai_stock_analyst_agent | AI Stock Analyst Agent | ai_stock_analyst_agent | reflex, run | project | dichiarato | ai_stock_analyst_agent/README.md:46 | reflex run | Starts the AI Stock Analyst Agent Reflex web application locally. | `{"env": [{"name": "GOOGLE_API_KEY", "at": "ai_stock_analyst_agent/README.md:40"}]}` | not measured | yes |  |  | ai_stock_analyst_agent/rxconfig.py:4 | `[{"root": "ai_stock_analyst_agent", "argv": ["uv", "pip", "install", "-r", "requirements.txt"], "declared_in": ".github/workflows/export.yml:40"}]` |  | web |
| prepares | browser_use_locally |  | browser_use_locally | uv, pip, install, -r, requirements.txt | ci | dichiarato | .github/workflows/export.yml:40 | uv pip install -r requirements.txt | Installs Python dependencies for browser_use_locally in CI. | `{"files": [{"name": "browser_use_locally/requirements.txt", "at": "browser_use_locally/requirements.txt:1"}], "tools": [{"name": "uv", "at": ".github/workflows/export.yml:34"}, {"name": "python 3.12", "at": ".github/workflows/export.yml:36"}]}` | not measured |  |  |  |  |  |  |  |
| prepares | browser_use_locally |  | browser_use_locally | python, -m, playwright, install | project | dichiarato | browser_use_locally/README.md:32 | python -m playwright install | Downloads Playwright browser binaries required by browser-use. | `{"commands": [{"name": "uv pip install -r requirements.txt", "at": ".github/workflows/export.yml:40"}]}` | not measured | yes |  |  |  |  |  |  |
| prepares | browser_use_locally |  | browser_use_locally | ollama, pull, qwen2.5:latest | project | dichiarato | browser_use_locally/README.md:38 | ollama pull qwen2.5:latest | Pulls the qwen2.5:latest model into the local Ollama server. | `{"services": [{"name": "ollama", "at": "browser_use_locally/browser_agent/browser_agent.py:32"}], "tools": [{"name": "ollama", "at": "browser_use_locally/README.md:38"}]}` | not measured | yes |  |  |  |  |  |  |
| builds | browser_use_locally |  | browser_use_locally | uv, run, reflex, export | ci | dichiarato | .github/workflows/export.yml:43 | uv run reflex export | Builds and exports the browser_use_locally Reflex app in CI. | `{"env": [{"name": "TELEMETRY_ENABLED", "at": ".github/workflows/export.yml:4"}], "tools": [{"name": "uv", "at": ".github/workflows/export.yml:34"}, {"name": "python 3.12", "at": ".github/workflows/export.yml:36"}]}` | not measured |  |  | `{"TELEMETRY_ENABLED": "false"}` | browser_use_locally/rxconfig.py:3 | `[{"root": "browser_use_locally", "argv": ["uv", "pip", "install", "-r", "requirements.txt"], "declared_in": ".github/workflows/export.yml:40"}]` |  |  |
| starts | browser_use_locally | Browser Use Locally | browser_use_locally | reflex, run | project | dichiarato | browser_use_locally/README.md:44 | reflex run | Starts the Browser Use Locally Reflex web application. | `{"services": [{"name": "ollama", "at": "browser_use_locally/browser_agent/browser_agent.py:32"}]}` | not measured | yes |  |  | browser_use_locally/rxconfig.py:3 | `[{"root": "browser_use_locally", "argv": ["uv", "pip", "install", "-r", "requirements.txt"], "declared_in": ".github/workflows/export.yml:40"}, {"root": "browser_use_locally", "argv": ["python", "-m", "playwright", "install"], "declared_in": "browser_use_locally/README.md:32"}, {"root": "browser_use_locally", "argv": ["ollama", "pull", "qwen2.5:latest"], "declared_in": "browser_use_locally/README.md:38"}]` |  | web |
| prepares | chat_with_github |  | chat_with_github | uv, pip, install, -r, requirements.txt | ci | dichiarato | .github/workflows/export.yml:40 | uv pip install -r requirements.txt | Installs Python dependencies for chat_with_github in CI. | `{"files": [{"name": "chat_with_github/requirements.txt", "at": "chat_with_github/requirements.txt:1"}], "tools": [{"name": "uv", "at": ".github/workflows/export.yml:34"}, {"name": "python 3.12", "at": ".github/workflows/export.yml:36"}]}` | not measured |  |  |  |  |  |  |  |
| prepares | chat_with_github |  | chat_with_github | ollama, pull, llama3.2 | project | dichiarato | chat_with_github/README.md:28 | ollama pull llama3.2 | Pulls the Llama 3.2 model documented in chat_with_github/README.md. | `{"services": [{"name": "ollama", "at": "chat_with_github/chat/chat.py:74"}], "tools": [{"name": "ollama", "at": "chat_with_github/README.md:28"}]}` | not measured | yes | chat_with_github/chat/chat.py:70,81 actually configures Ollama model llama3:instruct rather than llama3.2. |  |  |  |  |  |
| builds | chat_with_github |  | chat_with_github | uv, run, reflex, export | ci | dichiarato | .github/workflows/export.yml:43 | uv run reflex export | Builds and exports the chat_with_github Reflex app in CI. | `{"env": [{"name": "TELEMETRY_ENABLED", "at": ".github/workflows/export.yml:4"}], "tools": [{"name": "uv", "at": ".github/workflows/export.yml:34"}, {"name": "python 3.12", "at": ".github/workflows/export.yml:36"}]}` | not measured |  |  | `{"TELEMETRY_ENABLED": "false"}` | chat_with_github/rxconfig.py:4 | `[{"root": "chat_with_github", "argv": ["uv", "pip", "install", "-r", "requirements.txt"], "declared_in": ".github/workflows/export.yml:40"}]` |  |  |
| starts | chat_with_github | Chat with GitHub | chat_with_github | reflex, run | project | dichiarato | chat_with_github/README.md:34 | reflex run | Starts the Chat with GitHub Reflex web application locally. | `{"services": [{"name": "ollama", "at": "chat_with_github/chat/chat.py:74"}], "env": [{"name": "GITHUB_TOKEN", "at": "chat_with_github/chat/chat.py:10"}]}` | not measured | yes |  |  | chat_with_github/rxconfig.py:4 | `[{"root": "chat_with_github", "argv": ["uv", "pip", "install", "-r", "requirements.txt"], "declared_in": ".github/workflows/export.yml:40"}, {"root": "chat_with_github", "argv": ["ollama", "pull", "llama3.2"], "declared_in": "chat_with_github/README.md:28"}]` |  | web |
| prepares | chat_with_pdf_locally |  | chat_with_pdf_locally | uv, pip, install, -r, requirements.txt | ci | dichiarato | .github/workflows/export.yml:40 | uv pip install -r requirements.txt | Installs Python dependencies for chat_with_pdf_locally in CI. | `{"files": [{"name": "chat_with_pdf_locally/requirements.txt", "at": "chat_with_pdf_locally/requirements.txt:1"}], "tools": [{"name": "uv", "at": ".github/workflows/export.yml:34"}, {"name": "python 3.12", "at": ".github/workflows/export.yml:36"}]}` | not measured |  |  |  |  |  |  |  |
| prepares | chat_with_pdf_locally |  | chat_with_pdf_locally | ollama, pull, llama3.2 | project | dichiarato | chat_with_pdf_locally/README.md:32 | ollama pull llama3.2 | Pulls the llama3.2 model into the local Ollama server. | `{"services": [{"name": "ollama", "at": "chat_with_pdf_locally/chat/components/chat.py:89"}], "tools": [{"name": "ollama", "at": "chat_with_pdf_locally/README.md:32"}]}` | not measured | yes |  |  |  |  |  |  |
| builds | chat_with_pdf_locally |  | chat_with_pdf_locally | uv, run, reflex, export | ci | dichiarato | .github/workflows/export.yml:43 | uv run reflex export | Builds and exports the chat_with_pdf_locally Reflex app in CI. | `{"env": [{"name": "TELEMETRY_ENABLED", "at": ".github/workflows/export.yml:4"}], "tools": [{"name": "uv", "at": ".github/workflows/export.yml:34"}, {"name": "python 3.12", "at": ".github/workflows/export.yml:36"}]}` | not measured |  |  | `{"TELEMETRY_ENABLED": "false"}` | chat_with_pdf_locally/rxconfig.py:4 | `[{"root": "chat_with_pdf_locally", "argv": ["uv", "pip", "install", "-r", "requirements.txt"], "declared_in": ".github/workflows/export.yml:40"}]` |  |  |
| starts | chat_with_pdf_locally | Chat with PDF Locally | chat_with_pdf_locally | reflex, run | project | dichiarato | chat_with_pdf_locally/README.md:38 | reflex run | Starts the Chat with PDF Locally Reflex web application. | `{"services": [{"name": "ollama", "at": "chat_with_pdf_locally/chat/components/chat.py:89"}]}` | not measured | yes |  |  | chat_with_pdf_locally/rxconfig.py:4 | `[{"root": "chat_with_pdf_locally", "argv": ["uv", "pip", "install", "-r", "requirements.txt"], "declared_in": ".github/workflows/export.yml:40"}, {"root": "chat_with_pdf_locally", "argv": ["ollama", "pull", "llama3.2"], "declared_in": "chat_with_pdf_locally/README.md:32"}]` |  | web |
| prepares | deepseek_r1_chatui |  | deepseek_r1_chatui | uv, pip, install, -r, requirements.txt | ci | dichiarato | .github/workflows/export.yml:40 | uv pip install -r requirements.txt | Installs Python dependencies for deepseek_r1_chatui in CI. | `{"files": [{"name": "deepseek_r1_chatui/requirements.txt", "at": "deepseek_r1_chatui/requirements.txt:1"}], "tools": [{"name": "uv", "at": ".github/workflows/export.yml:34"}, {"name": "python 3.12", "at": ".github/workflows/export.yml:36"}]}` | not measured |  |  |  |  |  |  |  |
| prepares | deepseek_r1_chatui |  | deepseek_r1_chatui | ollama, pull, deepseek-r1:1.5b | project | dichiarato | deepseek_r1_chatui/README.md:25 | ollama pull deepseek-r1:1.5b | Pulls the deepseek-r1:1.5b model into the local Ollama server. | `{"services": [{"name": "ollama", "at": "deepseek_r1_chatui/chat/state.py:7"}], "tools": [{"name": "ollama", "at": "deepseek_r1_chatui/README.md:25"}]}` | not measured | yes |  |  |  |  |  |  |
| builds | deepseek_r1_chatui |  | deepseek_r1_chatui | uv, run, reflex, export | ci | dichiarato | .github/workflows/export.yml:43 | uv run reflex export | Builds and exports the deepseek_r1_chatui Reflex app in CI. | `{"env": [{"name": "TELEMETRY_ENABLED", "at": ".github/workflows/export.yml:4"}], "tools": [{"name": "uv", "at": ".github/workflows/export.yml:34"}, {"name": "python 3.12", "at": ".github/workflows/export.yml:36"}]}` | not measured |  |  | `{"TELEMETRY_ENABLED": "false"}` | deepseek_r1_chatui/rxconfig.py:4 | `[{"root": "deepseek_r1_chatui", "argv": ["uv", "pip", "install", "-r", "requirements.txt"], "declared_in": ".github/workflows/export.yml:40"}]` |  |  |
| starts | deepseek_r1_chatui | DeepSeek-R1 Chat UI | deepseek_r1_chatui | reflex, run | project | dichiarato | deepseek_r1_chatui/README.md:31 | reflex run | Starts the DeepSeek-R1 Chat UI Reflex web application locally. | `{"services": [{"name": "ollama", "at": "deepseek_r1_chatui/chat/state.py:7"}]}` | not measured | yes |  |  | deepseek_r1_chatui/rxconfig.py:4 | `[{"root": "deepseek_r1_chatui", "argv": ["uv", "pip", "install", "-r", "requirements.txt"], "declared_in": ".github/workflows/export.yml:40"}, {"root": "deepseek_r1_chatui", "argv": ["ollama", "pull", "deepseek-r1:1.5b"], "declared_in": "deepseek_r1_chatui/README.md:25"}]` |  | web |
| prepares | deepseek_r1_rag |  | deepseek_r1_rag | uv, pip, install, -r, requirements.txt | ci | dichiarato | .github/workflows/export.yml:40 | uv pip install -r requirements.txt | Installs Python dependencies for deepseek_r1_rag in CI. | `{"files": [{"name": "deepseek_r1_rag/requirements.txt", "at": "deepseek_r1_rag/requirements.txt:1"}], "tools": [{"name": "uv", "at": ".github/workflows/export.yml:34"}, {"name": "python 3.12", "at": ".github/workflows/export.yml:36"}]}` | not measured |  |  |  |  |  |  |  |
| prepares | deepseek_r1_rag |  | deepseek_r1_rag | ollama, pull, deepseek-r1:1.5b | project | dichiarato | deepseek_r1_rag/README.md:32 | ollama pull deepseek-r1:1.5b | Pulls the deepseek-r1:1.5b model into the local Ollama server. | `{"services": [{"name": "ollama", "at": "deepseek_r1_rag/chat/components/chat.py:90"}], "tools": [{"name": "ollama", "at": "deepseek_r1_rag/README.md:32"}]}` | not measured | yes |  |  |  |  |  |  |
| builds | deepseek_r1_rag |  | deepseek_r1_rag | uv, run, reflex, export | ci | dichiarato | .github/workflows/export.yml:43 | uv run reflex export | Builds and exports the deepseek_r1_rag Reflex app in CI. | `{"env": [{"name": "TELEMETRY_ENABLED", "at": ".github/workflows/export.yml:4"}], "tools": [{"name": "uv", "at": ".github/workflows/export.yml:34"}, {"name": "python 3.12", "at": ".github/workflows/export.yml:36"}]}` | not measured |  |  | `{"TELEMETRY_ENABLED": "false"}` | deepseek_r1_rag/rxconfig.py:4 | `[{"root": "deepseek_r1_rag", "argv": ["uv", "pip", "install", "-r", "requirements.txt"], "declared_in": ".github/workflows/export.yml:40"}]` |  |  |
| starts | deepseek_r1_rag | DeepSeek-R1 RAG | deepseek_r1_rag | reflex, run | project | dichiarato | deepseek_r1_rag/README.md:38 | reflex run | Starts the DeepSeek-R1 RAG Reflex web application locally. | `{"services": [{"name": "ollama", "at": "deepseek_r1_rag/chat/components/chat.py:90"}]}` | not measured | yes |  |  | deepseek_r1_rag/rxconfig.py:4 | `[{"root": "deepseek_r1_rag", "argv": ["uv", "pip", "install", "-r", "requirements.txt"], "declared_in": ".github/workflows/export.yml:40"}, {"root": "deepseek_r1_rag", "argv": ["ollama", "pull", "deepseek-r1:1.5b"], "declared_in": "deepseek_r1_rag/README.md:32"}]` |  | web |
| prepares | multi_modal_ai_agent |  | multi_modal_ai_agent | uv, pip, install, -r, requirements.txt | ci | dichiarato | .github/workflows/export.yml:40 | uv pip install -r requirements.txt | Installs Python dependencies for multi_modal_ai_agent in CI. | `{"files": [{"name": "multi_modal_ai_agent/requirements.txt", "at": "multi_modal_ai_agent/requirements.txt:1"}], "tools": [{"name": "uv", "at": ".github/workflows/export.yml:34"}, {"name": "python 3.12", "at": ".github/workflows/export.yml:36"}]}` | not measured |  |  |  |  |  |  |  |
| builds | multi_modal_ai_agent |  | multi_modal_ai_agent | uv, run, reflex, export | ci | dichiarato | .github/workflows/export.yml:43 | uv run reflex export | Builds and exports the multi_modal_ai_agent Reflex app in CI. | `{"env": [{"name": "TELEMETRY_ENABLED", "at": ".github/workflows/export.yml:4"}], "tools": [{"name": "uv", "at": ".github/workflows/export.yml:34"}, {"name": "python 3.12", "at": ".github/workflows/export.yml:36"}]}` | not measured |  |  | `{"TELEMETRY_ENABLED": "false"}` | multi_modal_ai_agent/rxconfig.py:3 | `[{"root": "multi_modal_ai_agent", "argv": ["uv", "pip", "install", "-r", "requirements.txt"], "declared_in": ".github/workflows/export.yml:40"}]` |  |  |
| starts | multi_modal_ai_agent | Multimodal AI Agent | multi_modal_ai_agent | reflex, run | project | dichiarato | multi_modal_ai_agent/README.md:41 | reflex run | Starts the Multimodal AI Agent Reflex web application locally. | `{"env": [{"name": "GOOGLE_API_KEY", "at": "multi_modal_ai_agent/README.md:35"}]}` | not measured | yes |  |  | multi_modal_ai_agent/rxconfig.py:3 | `[{"root": "multi_modal_ai_agent", "argv": ["uv", "pip", "install", "-r", "requirements.txt"], "declared_in": ".github/workflows/export.yml:40"}]` |  | web |
| prepares | multi_modal_medical_agent |  | multi_modal_medical_agent | uv, pip, install, -r, requirements.txt | ci | dichiarato | .github/workflows/export.yml:40 | uv pip install -r requirements.txt | Installs Python dependencies for multi_modal_medical_agent in CI. | `{"files": [{"name": "multi_modal_medical_agent/requirements.txt", "at": "multi_modal_medical_agent/requirements.txt:1"}], "tools": [{"name": "uv", "at": ".github/workflows/export.yml:34"}, {"name": "python 3.12", "at": ".github/workflows/export.yml:36"}]}` | not measured |  |  |  |  |  |  |  |
| builds | multi_modal_medical_agent |  | multi_modal_medical_agent | uv, run, reflex, export | ci | dichiarato | .github/workflows/export.yml:43 | uv run reflex export | Builds and exports the multi_modal_medical_agent Reflex app in CI. | `{"env": [{"name": "TELEMETRY_ENABLED", "at": ".github/workflows/export.yml:4"}], "tools": [{"name": "uv", "at": ".github/workflows/export.yml:34"}, {"name": "python 3.12", "at": ".github/workflows/export.yml:36"}]}` | not measured |  |  | `{"TELEMETRY_ENABLED": "false"}` | multi_modal_medical_agent/rxconfig.py:4 | `[{"root": "multi_modal_medical_agent", "argv": ["uv", "pip", "install", "-r", "requirements.txt"], "declared_in": ".github/workflows/export.yml:40"}]` |  |  |
| starts | multi_modal_medical_agent | Multimodal Medical Agent | multi_modal_medical_agent | reflex, run | project | dichiarato | multi_modal_medical_agent/README.md:46 | reflex run | Starts the Multimodal Medical Agent Reflex web application locally. | `{"env": [{"name": "GOOGLE_API_KEY", "at": "multi_modal_medical_agent/agent/agent.py:10"}]}` | not measured | yes |  |  | multi_modal_medical_agent/rxconfig.py:4 | `[{"root": "multi_modal_medical_agent", "argv": ["uv", "pip", "install", "-r", "requirements.txt"], "declared_in": ".github/workflows/export.yml:40"}]` |  | web |
| prepares | news_agent |  | news_agent | uv, pip, install, -r, requirements.txt | ci | dichiarato | .github/workflows/export.yml:40 | uv pip install -r requirements.txt | Installs Python dependencies for news_agent including openai/swarm from GitHub. | `{"files": [{"name": "news_agent/requirements.txt", "at": "news_agent/requirements.txt:1"}], "tools": [{"name": "uv", "at": ".github/workflows/export.yml:34"}, {"name": "python 3.12", "at": ".github/workflows/export.yml:36"}, {"name": "git", "at": "news_agent/requirements.txt:2"}]}` | not measured |  |  |  |  |  |  |  |
| prepares | news_agent |  | news_agent | ollama, pull, llama3.2 | project | dichiarato | news_agent/README.md:34 | ollama pull llama3.2 | Pulls the llama3.2 model into the local Ollama server for news_agent. | `{"services": [{"name": "ollama", "at": "news_agent/README.md:34"}], "tools": [{"name": "ollama", "at": "news_agent/README.md:34"}]}` | not measured | yes |  |  |  |  |  |  |
| builds | news_agent |  | news_agent | uv, run, reflex, export | ci | dichiarato | .github/workflows/export.yml:43 | uv run reflex export | Builds and exports the news_agent Reflex app in CI. | `{"env": [{"name": "TELEMETRY_ENABLED", "at": ".github/workflows/export.yml:4"}], "tools": [{"name": "uv", "at": ".github/workflows/export.yml:34"}, {"name": "python 3.12", "at": ".github/workflows/export.yml:36"}]}` | not measured |  |  | `{"TELEMETRY_ENABLED": "false"}` | news_agent/rxconfig.py:4 | `[{"root": "news_agent", "argv": ["uv", "pip", "install", "-r", "requirements.txt"], "declared_in": ".github/workflows/export.yml:40"}]` |  |  |
| starts | news_agent | News Agent | news_agent | reflex, run | project | dichiarato | news_agent/README.md:40 | reflex run | Starts the News Agent Reflex web application locally. | `{"services": [{"name": "ollama", "at": "news_agent/README.md:34"}], "env": [{"name": "OPENAI_BASE_URL", "at": "news_agent/news_agent/news_agent.py:9"}, {"name": "OPENAI_API_KEY", "at": "news_agent/news_agent/news_agent.py:9"}]}` | not measured | yes |  |  | news_agent/rxconfig.py:4 | `[{"root": "news_agent", "argv": ["uv", "pip", "install", "-r", "requirements.txt"], "declared_in": ".github/workflows/export.yml:40"}, {"root": "news_agent", "argv": ["ollama", "pull", "llama3.2"], "declared_in": "news_agent/README.md:34"}]` |  | web |
| prepares | open_deep_researcher |  | open_deep_researcher | uv, pip, install, -r, requirements.txt | ci | dichiarato | .github/workflows/export.yml:40 | uv pip install -r requirements.txt | Installs Python dependencies for open_deep_researcher in CI. | `{"files": [{"name": "open_deep_researcher/requirements.txt", "at": "open_deep_researcher/requirements.txt:1"}], "tools": [{"name": "uv", "at": ".github/workflows/export.yml:34"}, {"name": "python 3.12", "at": ".github/workflows/export.yml:36"}]}` | not measured |  |  |  |  |  |  |  |
| builds | open_deep_researcher |  | open_deep_researcher | uv, run, reflex, export | ci | dichiarato | .github/workflows/export.yml:43 | uv run reflex export | Builds and exports the open_deep_researcher Reflex app in CI. | `{"env": [{"name": "TELEMETRY_ENABLED", "at": ".github/workflows/export.yml:4"}], "tools": [{"name": "uv", "at": ".github/workflows/export.yml:34"}, {"name": "python 3.12", "at": ".github/workflows/export.yml:36"}]}` | not measured |  |  | `{"TELEMETRY_ENABLED": "false"}` | open_deep_researcher/rxconfig.py:4 | `[{"root": "open_deep_researcher", "argv": ["uv", "pip", "install", "-r", "requirements.txt"], "declared_in": ".github/workflows/export.yml:40"}]` |  |  |
| starts | open_deep_researcher | Open Deep Researcher | open_deep_researcher | reflex, run | project | dichiarato | open_deep_researcher/README.md:74 | reflex run | Starts the Open Deep Researcher Reflex web application locally. |  | not measured | yes | open_deep_researcher/researcher/researcher.py:11-13 defines hardcoded placeholder API key constants instead of reading environment variables, so real research calls fail until those constants are replaced or wired to environment variables. |  | open_deep_researcher/rxconfig.py:4 | `[{"root": "open_deep_researcher", "argv": ["uv", "pip", "install", "-r", "requirements.txt"], "declared_in": ".github/workflows/export.yml:40"}]` |  | web |
| prepares | rag_app |  | rag_app | uv, pip, install, -r, requirements.txt | ci | dichiarato | .github/workflows/export.yml:40 | uv pip install -r requirements.txt | Installs Python dependencies for rag_app in CI. | `{"files": [{"name": "rag_app/requirements.txt", "at": "rag_app/requirements.txt:1"}], "tools": [{"name": "uv", "at": ".github/workflows/export.yml:34"}, {"name": "python 3.12", "at": ".github/workflows/export.yml:36"}]}` | not measured |  |  |  |  |  |  |  |
| builds | rag_app |  | rag_app | uv, run, reflex, export | ci | dichiarato | .github/workflows/export.yml:43 | uv run reflex export | Builds and exports the rag_app Reflex app in CI. | `{"env": [{"name": "TELEMETRY_ENABLED", "at": ".github/workflows/export.yml:4"}], "tools": [{"name": "uv", "at": ".github/workflows/export.yml:34"}, {"name": "python 3.12", "at": ".github/workflows/export.yml:36"}]}` | not measured |  |  | `{"TELEMETRY_ENABLED": "false"}` | rag_app/rxconfig.py:3 | `[{"root": "rag_app", "argv": ["uv", "pip", "install", "-r", "requirements.txt"], "declared_in": ".github/workflows/export.yml:40"}]` |  |  |
| prepares | rag_with_docling |  | rag_with_docling | uv, pip, install, -r, requirements.txt | ci | dichiarato | .github/workflows/export.yml:40 | uv pip install -r requirements.txt | Installs Python dependencies for rag_with_docling in CI. | `{"files": [{"name": "rag_with_docling/requirements.txt", "at": "rag_with_docling/requirements.txt:1"}], "tools": [{"name": "uv", "at": ".github/workflows/export.yml:34"}, {"name": "python 3.12", "at": ".github/workflows/export.yml:36"}]}` | not measured |  |  |  |  |  |  |  |
| prepares | rag_with_docling |  | rag_with_docling | ollama, pull, deepseek-r1:1.5b | project | dichiarato | rag_with_docling/README.md:32 | ollama pull deepseek-r1:1.5b | Pulls the deepseek-r1:1.5b model into the local Ollama server for rag_with_docling. | `{"services": [{"name": "ollama", "at": "rag_with_docling/chat/chat.py:97"}], "tools": [{"name": "ollama", "at": "rag_with_docling/README.md:32"}]}` | not measured | yes |  |  |  |  |  |  |
| builds | rag_with_docling |  | rag_with_docling | uv, run, reflex, export | ci | dichiarato | .github/workflows/export.yml:43 | uv run reflex export | Builds and exports the rag_with_docling Reflex app in CI. | `{"env": [{"name": "TELEMETRY_ENABLED", "at": ".github/workflows/export.yml:4"}], "tools": [{"name": "uv", "at": ".github/workflows/export.yml:34"}, {"name": "python 3.12", "at": ".github/workflows/export.yml:36"}]}` | not measured |  |  | `{"TELEMETRY_ENABLED": "false"}` | rag_with_docling/rxconfig.py:4 | `[{"root": "rag_with_docling", "argv": ["uv", "pip", "install", "-r", "requirements.txt"], "declared_in": ".github/workflows/export.yml:40"}]` |  |  |
| starts | rag_with_docling | RAG with Docling | rag_with_docling | reflex, run | project | dichiarato | rag_with_docling/README.md:38 | reflex run | Starts the RAG with Docling Reflex web application locally. | `{"services": [{"name": "ollama", "at": "rag_with_docling/chat/chat.py:97"}]}` | not measured | yes |  |  | rag_with_docling/rxconfig.py:4 | `[{"root": "rag_with_docling", "argv": ["uv", "pip", "install", "-r", "requirements.txt"], "declared_in": ".github/workflows/export.yml:40"}, {"root": "rag_with_docling", "argv": ["ollama", "pull", "deepseek-r1:1.5b"], "declared_in": "rag_with_docling/README.md:32"}]` |  | web |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | port | surface | before | needs | rests_on | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | rag_app | Fitness RAG App | rag_app | reflex, run | proposal | proposto | Starts the Fitness RAG App Reflex web application locally. | rag_app has no README or script declaring a start command, and it is a standard Reflex app with rxconfig.py and reflex==0.7.11, so reflex run is its local start. |  | web | `[{"root": "rag_app", "argv": ["uv", "pip", "install", "-r", "requirements.txt"], "declared_in": ".github/workflows/export.yml:40"}]` | `{"env": [{"name": "KEY", "at": "rag_app/rag_app/rag/state.py:7"}]}` | rag_app/rxconfig.py:3, rag_app/rag_app/rag_app.py:11, rag_app/requirements.txt:1 | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TELEMETRY_ENABLED | Controls whether Reflex CLI sends usage telemetry during export in CI. | no |  | builds | .github/workflows/export.yml:4 | no | disabling Reflex CLI telemetry during CI export | .github/workflows/export.yml:4 | `[{"where": "ci", "at": ".github/workflows/export.yml:4", "how": "literal"}]` |
| GOOGLE_API_KEY | Google Gemini API key authenticating model and embedding requests across four Gemini apps. | yes | agentic_rag, ai_stock_analyst_agent, multi_modal_ai_agent, multi_modal_medical_agent | starts | multi_modal_medical_agent/agent/agent.py:10, agentic_rag/chat/components/chat.py:37, ai_stock_analyst_agent/agent/agent.py:89, multi_modal_ai_agent/multi_modal_agent/multi_modal_agent.py:61 | yes |  |  | `[{"where": "docs", "at": "agentic_rag/README.md:35", "how": "empty"}, {"where": "docs", "at": "ai_stock_analyst_agent/README.md:40", "how": "empty"}, {"where": "docs", "at": "multi_modal_ai_agent/README.md:35", "how": "empty"}, {"where": "docs", "at": "multi_modal_medical_agent/README.md:40", "how": "empty"}]` |
| GITHUB_TOKEN | GitHub personal access token passed to EmbedChain GithubLoader to index repositories. | yes | chat_with_github | starts | chat_with_github/chat/chat.py:10 | yes |  |  |  |
| OPENAI_BASE_URL | Base URL loaded from news_agent/.env for the OpenAI Swarm client. | no | news_agent | starts | news_agent/news_agent/news_agent.py:9 | no | routing OpenAI Swarm client requests to a local Ollama OpenAI-compatible server |  | `[{"where": "env file", "at": "news_agent/.env", "how": "literal"}]` |
| OPENAI_API_KEY | API key loaded from news_agent/.env for the OpenAI Swarm client. | yes | news_agent | starts | news_agent/news_agent/news_agent.py:9 | yes |  |  | `[{"where": "env file", "at": "news_agent/.env", "how": "literal"}]` |
| KEY | Google Gemini API key read by rag_app to configure google.generativeai. | yes | rag_app | starts | rag_app/rag_app/rag/state.py:7 | yes |  |  |  |
| POSTGRES_DB | Database name created inside the agnohq/pgvector:16 container. | no | agentic_rag | prepares | agentic_rag/README.md:45 | yes |  | agentic_rag/README.md:45 | `[{"where": "docs", "at": "agentic_rag/README.md:45", "how": "literal"}]` |
| POSTGRES_USER | Database username created inside the agnohq/pgvector:16 container. | no | agentic_rag | prepares | agentic_rag/README.md:46 | yes |  | agentic_rag/README.md:46 | `[{"where": "docs", "at": "agentic_rag/README.md:46", "how": "literal"}]` |
| POSTGRES_PASSWORD | Database password configured on the agnohq/pgvector:16 container. | yes | agentic_rag | prepares | agentic_rag/README.md:47 | yes |  | agentic_rag/README.md:47 | `[{"where": "docs", "at": "agentic_rag/README.md:47", "how": "literal"}]` |
| PGDATA | PostgreSQL data directory path inside the pgvector container. | no | agentic_rag | prepares | agentic_rag/README.md:48 | no |  | agentic_rag/README.md:48 | `[{"where": "docs", "at": "agentic_rag/README.md:48", "how": "literal"}]` |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| news_agent/.env values | Tracked .env file was not opened; only its variable names (OPENAI_BASE_URL, OPENAI_API_KEY) were extracted. Whether Swarm connects to local Ollama or OpenAI cloud depends on the unread OPENAI_BASE_URL value, while news_agent/README.md and MODEL='llama3.2' indicate local Ollama. |
| nested repository_dispatch.yml workflows in chat_with_pdf_locally and deepseek_r1_chatui | Both workflows reside in app subdirectories rather than root .github/workflows/, so GitHub Actions does not run them from this repository; they appear to be leftover hosting dispatch templates targeting reflex-dev/reflex-hosting. |
| unused code modules and components | multi_modal_ai_agent/multi_modal_agent/multi_modal_agent_agno.py, deepseek_r1_chatui/chat/components/modal.py, rag_app/rag_app/rag/shared/navigation.py, and excel_preview/reset_chat in rag_with_docling/chat/chat.py are never imported or rendered by the active apps. |
| committed binary artifacts and bytecode | agentic_rag/db/ holds leftover ChromaDB binary files unused by the pgvector implementation; multi_modal_ai_agent commits __pycache__/*.pyc and .DS_Store; news_agent commits .DS_Store; browser_use_locally, chat_with_pdf_locally, deepseek_r1_rag, and multi_modal_medical_agent commit sample uploaded files. |
| hardcoded placeholder API keys in open_deep_researcher | open_deep_researcher/researcher/researcher.py lines 11-13 assign string placeholders to GEMINI_API_KEY, SERPAPI_API_KEY, and JINA_API_KEY instead of reading environment variables as documented in open_deep_researcher/README.md. |
| SDK mismatch in multi_modal_ai_agent | multi_modal_ai_agent/multi_modal_agent/multi_modal_agent.py imports google.generativeai as genai but invokes genai.Client(), which is the API of google-genai rather than google-generativeai. |
| Docker Hub pull for Agentic RAG pgvector container | Only documented in agentic_rag/README.md (docker run ... agnohq/pgvector:16); no Dockerfile or compose file exists in the repository. |

### Of the graph

| what | class |
| --- | --- |
| Reflex compiles UI components and State event handlers into a generated Next.js/Vite frontend talking to built-in /_event WebSocket and /_upload HTTP endpoints; none of the 13 apps declares explicit custom REST routes or frontend HTTP callers, so GET / routes have no static callers in the repo | framework_callback |
| none of the 13 apps contains any automated unit, integration, or UI test files | no_tests |
| values of news_agent/.env were not read, only its variable names OPENAI_BASE_URL and OPENAI_API_KEY | environment_file |
| agentic_rag/chat/components/chat.py:25 embeds default PostgreSQL credentials in db_url instead of reading an environment variable | secret_in_source |
| open_deep_researcher/researcher/researcher.py:11-13 hardcodes placeholder constants for GEMINI_API_KEY, SERPAPI_API_KEY, and JINA_API_KEY instead of calling os.getenv, contradicting open_deep_researcher/README.md:56,62,68 | secret_in_source |
| chat_with_github/chat/chat.py:70,81 configures Ollama model llama3:instruct while chat_with_github/README.md:28 instructs ollama pull llama3.2 | note |
| multi_modal_ai_agent/multi_modal_agent/multi_modal_agent.py:2,61 imports google.generativeai as genai but calls genai.Client() from google-genai and ignores self.question in the prompt at line 73 | note |
| dead code never imported or rendered: deepseek_r1_chatui/chat/components/modal.py, rag_app/rag_app/rag/shared/navigation.py, multi_modal_ai_agent/multi_modal_agent/multi_modal_agent_agno.py, and excel_preview/reset_chat in rag_with_docling/chat/chat.py:185,228 | no_caller_in_repository |
| chat_with_pdf_locally/.github/workflows/repository_dispatch.yml and deepseek_r1_chatui/.github/workflows/repository_dispatch.yml live in app subdirectories, so GitHub Actions ignores them in this repository | note |
| unused manifest dependencies (qdrant-client, bs4 in agentic_rag; duckduckgo-search in ai_stock_analyst_agent; phidata, duckduckgo-search in multi_modal_ai_agent; agno in multi_modal_medical_agent and rag_with_docling) and undeclared direct imports (pandas in rag_with_docling/chat/chat.py:5; agno in multi_modal_ai_agent/multi_modal_agent/multi_modal_agent_agno.py:3) | dependency_outside_manifest |
| six apps declare a custom Reflex component LoadingIcon referencing the npm package react-loading-icons without any package.json in the repository | dependency_outside_manifest |
| agentic_rag/db/ commits leftover ChromaDB binary files unused by the PostgreSQL pgvector code, and deepseek_r1_rag/chat/components/chat.py:78 creates an unused db_path temp directory | note |
| running the apps end-to-end requires live external APIs (Gemini AI, GitHub, SerpApi, Jina Reader, DuckDuckGo, Yahoo Finance) and local services (Ollama with pulled models, PostgreSQL+pgvector container, Playwright browser binaries) | needs_live_service |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | none of the 13 Reflex apps implements user login or authentication | every app serves its UI directly on / without sessions, login pages, or auth middleware; credentials are only server-side external API keys | no_login |
| news_agent | news_agent/.env sets OPENAI_BASE_URL and OPENAI_API_KEY | tracked .env file: only its variable names were extracted, its values were not read | environment_file |
| agentic_rag | PostgreSQL credentials hardcoded in db_url at agentic_rag/chat/components/chat.py:25 and in docker run at agentic_rag/README.md:47 | default database password is written inline instead of coming from an environment variable; value replaced by $POSTGRES_PASSWORD in commands | secret_in_source |
| open_deep_researcher | GEMINI_API_KEY, SERPAPI_API_KEY, and JINA_API_KEY at open_deep_researcher/researcher/researcher.py:11-13 | code assigns hardcoded placeholder string constants rather than reading environment variables as documented in open_deep_researcher/README.md:56,62,68 | secret_in_source |
| agentic_rag | Google Gemini API key (GOOGLE_API_KEY) for LLM and embeddings | requires an external Google AI Studio account | external_account_required |
| ai_stock_analyst_agent | Google Gemini API key (GOOGLE_API_KEY) | requires an external Google AI Studio account | external_account_required |
| chat_with_github | GitHub personal access token (GITHUB_TOKEN) | requires a GitHub account token to load repositories via GithubLoader | external_account_required |
| multi_modal_ai_agent | Google Gemini API key (GOOGLE_API_KEY) | requires an external Google AI Studio account | external_account_required |
| multi_modal_medical_agent | Google Gemini API key (GOOGLE_API_KEY) | requires an external Google AI Studio account | external_account_required |
| open_deep_researcher | Gemini, SerpApi, and Jina AI API keys | requires external accounts and API keys for all three services | external_account_required |
| rag_app | Google Gemini API key (KEY) | requires an external Google AI Studio account | external_account_required |
|  | ports for all 13 reflex run commands | no rxconfig.py, script, or README declares frontend_port or backend_port; Reflex uses its tool defaults (3000 and 8000) | port_not_declared |
| agentic_rag | no automated tests in agentic_rag | no test files or test runner exist in the module | no_tests |
| ai_stock_analyst_agent | no automated tests in ai_stock_analyst_agent | no test files or test runner exist in the module | no_tests |
| browser_use_locally | no automated tests in browser_use_locally | no test files or test runner exist in the module | no_tests |
| chat_with_github | no automated tests in chat_with_github | no test files or test runner exist in the module | no_tests |
| chat_with_pdf_locally | no automated tests in chat_with_pdf_locally | no test files or test runner exist in the module | no_tests |
| deepseek_r1_chatui | no automated tests in deepseek_r1_chatui | no test files or test runner exist in the module | no_tests |
| deepseek_r1_rag | no automated tests in deepseek_r1_rag | no test files or test runner exist in the module | no_tests |
| multi_modal_ai_agent | no automated tests in multi_modal_ai_agent | no test files or test runner exist in the module | no_tests |
| multi_modal_medical_agent | no automated tests in multi_modal_medical_agent | no test files or test runner exist in the module | no_tests |
| news_agent | no automated tests in news_agent | no test files or test runner exist in the module | no_tests |
| open_deep_researcher | no automated tests in open_deep_researcher | no test files or test runner exist in the module | no_tests |
| rag_app | no automated tests in rag_app | no test files or test runner exist in the module | no_tests |
| rag_with_docling | no automated tests in rag_with_docling | no test files or test runner exist in the module | no_tests |
|  | none of the 13 Reflex web interfaces has browser or UI tests | no Playwright, Cypress, or Reflex testing harness exists in the repository (Playwright in browser_use_locally is an application runtime dependency, not a test suite) | no_ui_tests |
|  | no debug command declared or proposed for the 13 Reflex apps | no debug configuration exists, and reflex run spawns separate frontend bundler and reloading backend child processes so wrapping it with debugpy is not a plain single-process convention | no_debug |
| chat_with_pdf_locally | inactive nested workflow chat_with_pdf_locally/.github/workflows/repository_dispatch.yml targeting reflex-dev/reflex-hosting | deployment dispatch workflow rather than one of the five command kinds, and ignored by GitHub Actions because it is inside a subfolder | other_kind |
| deepseek_r1_chatui | inactive nested workflow deepseek_r1_chatui/.github/workflows/repository_dispatch.yml targeting reflex-dev/reflex-hosting | deployment dispatch workflow rather than one of the five command kinds, and ignored by GitHub Actions because it is inside a subfolder | other_kind |
|  | no whole-system start command runs all 13 apps simultaneously | the 13 directories are independent standalone Reflex examples that share Reflex's default ports; each app is started individually from its own folder | not_established |
| chat_with_github | Ollama model name mismatch between README and code | chat_with_github/README.md:28 runs ollama pull llama3.2 while chat_with_github/chat/chat.py:70,81 configures llama3:instruct | not_established |
| open_deep_researcher | environment variables GOOGLE_API_KEY, SERPAPI_API_KEY, and JINA_API_KEY documented in README are not read by code | open_deep_researcher/README.md:56,62,68 instructs exporting those variables, but open_deep_researcher/researcher/researcher.py never calls os.getenv and instead reads hardcoded constants | not_established |
