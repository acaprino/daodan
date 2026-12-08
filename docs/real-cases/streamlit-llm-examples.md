# Streamlit + LLM Examples App (`streamlit-llm-examples`)

Written by `python tests/references/case_pages.py` from the references in `examples/streamlit-llm-examples/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/streamlit/llm-examples |
| commit | 7cf260745675e41f92e7436d3777aafdab9dad9f |
| licence | Apache-2.0 |
| why | Streamlit multipage LLM web app with requirements-only Python layout (no pyproject.toml or lockfile), interactive sidebar API key gates, shared st.session_state across pages, multiple external LLM/search/feedback APIs (OpenAI, Anthropic, DuckDuckGo, Trubrics), and headless Streamlit AppTest tests. |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 25 |
| flows | 10 |
| flow steps | 63 |
| modules | 1 |
| entry points | 26 |
| routes joined to callers | 0 |
| external calls | 17 |
| stores | 3 |
| declared commands | 7 |
| proposed commands | 1 |
| environment variables | 2 |
| of which secret | 1 |
| logins | 2 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Streamlit + LLM Examples App | altro |  |  |  | Multipage Streamlit web application showcasing six LLM examples using OpenAI, Anthropic, LangChain, DuckDuckGo, and Trubrics, together with its AppTest suite, devcontainer, and CI workflow. | . | `[{"at": "README.md:1", "has": "Streamlit + LLM Examples App"}]` |  |  |  |  |  |
| Web app | applicazione |  | Streamlit + LLM Examples App | Browser | Multipage Streamlit web application launched from Chatbot.py that automatically discovers five additional pages under pages/. | Chatbot.py, pages | `[{"at": "Chatbot.py:10", "has": "st.title(\"💬 Chatbot\")"}, {"at": ".devcontainer/devcontainer.json:30", "has": "streamlit run Chatbot.py"}]` |  |  |  |  |  |
| App tests | altro |  | Streamlit + LLM Examples App |  | Headless pytest suite using Streamlit AppTest with mocked OpenAI clients covering Chatbot.py and pages/3_Langchain_Quickstart.py. | app_test.py | `[{"at": "app_test.py:3", "has": "from streamlit.testing.v1 import AppTest"}, {"at": "app_test.py:29", "has": "def test_Chatbot"}]` |  |  |  |  |  |
| Development environment | altro |  | Streamlit + LLM Examples App |  | Devcontainer specification, Python dependency manifests, Git ignore rules, and pre-commit/Ruff configuration. | .devcontainer, .pre-commit-config.yaml, .ruff.toml, requirements.txt, requirements-dev.txt, .gitignore | `[{"at": ".devcontainer/devcontainer.json:4", "has": "mcr.microsoft.com/devcontainers/python:3.11-bullseye"}, {"at": ".pre-commit-config.yaml:11", "has": "id: ruff"}]` |  |  |  |  |  |
| CI workflow | altro |  | Streamlit + LLM Examples App | Github Actions | GitHub Actions App testing workflow running streamlit/streamlit-app-action and publishing pytest JUnit results on push and pull request to main. | .github | `[{"at": ".github/workflows/app-testing.yml:1", "has": "name: App testing"}, {"at": ".github/workflows/app-testing.yml:20", "has": "streamlit/streamlit-app-action@v0.0.3"}]` |  |  |  |  |  |
| Chatbot | schermata |  | Web app | Browser | Main chat screen where the user supplies an OpenAI API key in the sidebar and chats with gpt-3.5-turbo. | Chatbot.py | `[{"at": "Chatbot.py:10", "has": "st.title(\"💬 Chatbot\")"}, {"at": "Chatbot.py:18", "has": "st.chat_input()"}]` |  |  |  |  |  |
| File Q&A with Anthropic | schermata |  | Web app | Browser | Article question-answering screen where the user uploads a .txt or .md file, supplies an Anthropic API key, and queries claude-v1. | pages/1_File_Q&A.py | `[{"at": "pages/1_File_Q&A.py:9", "has": "File Q&A with Anthropic"}, {"at": "pages/1_File_Q&A.py:10", "has": "st.file_uploader"}]` |  |  |  |  |  |
| LangChain - Chat with search | schermata |  | Web app | Browser | Search-augmented chat screen running a LangChain ReAct agent over OpenAI gpt-3.5-turbo and DuckDuckGoSearchRun with streamed agent callbacks. | pages/2_Chat_with_search.py | `[{"at": "pages/2_Chat_with_search.py:16", "has": "LangChain - Chat with search"}, {"at": "pages/2_Chat_with_search.py:41", "has": "initialize_agent"}]` |  |  |  |  |  |
| Langchain Quickstart App | schermata |  | Web app | Browser | Form screen that sends a user text prompt to OpenAI through LangChain's OpenAI LLM wrapper and displays the reply. | pages/3_Langchain_Quickstart.py | `[{"at": "pages/3_Langchain_Quickstart.py:4", "has": "Langchain Quickstart App"}, {"at": "pages/3_Langchain_Quickstart.py:16", "has": "st.form(\"my_form\")"}]` |  |  |  |  |  |
| Langchain - Blog Outline Generator App | schermata |  | Web app | Browser | Form screen that formats a user topic with LangChain PromptTemplate and generates a blog outline via OpenAI text-davinci-003. | pages/4_Langchain_PromptTemplate.py | `[{"at": "pages/4_Langchain_PromptTemplate.py:5", "has": "Langchain - Blog Outline Generator App"}, {"at": "pages/4_Langchain_PromptTemplate.py:15", "has": "PromptTemplate("}]` |  |  |  |  |  |
| Chat with feedback (Trubrics) | schermata |  | Web app | Browser | OpenAI chat screen paired with streamlit-feedback thumbs ratings and optional feedback logging to Trubrics. | pages/5_Chat_with_user_feedback.py | `[{"at": "pages/5_Chat_with_user_feedback.py:12", "has": "Chat with feedback (Trubrics)"}, {"at": "pages/5_Chat_with_user_feedback.py:45", "has": "streamlit_feedback("}]` |  |  |  |  |  |
| Chat history | entità |  | Web app |  | Per-session in-memory list of chat messages in st.session_state['messages'] shared across Chatbot, Chat with search, and Chat with feedback. | store:streamlit-session-state/messages | `[{"at": "Chatbot.py:13", "has": "st.session_state[\"messages\"]"}, {"at": "pages/2_Chat_with_search.py:24", "has": "st.session_state[\"messages\"]"}, {"at": "pages/5_Chat_with_user_feedback.py:20", "has": "st.session_state.messages"}]` |  |  |  |  |  |
| Latest response | entità |  | Web app |  | Per-session in-memory string in st.session_state['response'] holding the latest assistant reply on page 5 to enable feedback submission. | store:streamlit-session-state/response | `[{"at": "pages/5_Chat_with_user_feedback.py:24", "has": "st.session_state[\"response\"] = None"}, {"at": "pages/5_Chat_with_user_feedback.py:39", "has": "st.session_state[\"response\"] = response.choices[0].message.content"}]` |  |  |  |  |  |
| Streamlit secrets file | filesystem |  | Web app |  | Untracked secrets.toml file (or Streamlit Community Cloud secrets store) read via st.secrets for optional Trubrics credentials. | store:streamlit-secrets/secrets.toml | `[{"at": "pages/5_Chat_with_user_feedback.py:53", "has": "st.secrets"}, {"at": ".gitignore:4", "has": "secrets.toml"}]` |  |  |  |  |  |
| User | attore | external |  |  | Person interacting with the six Streamlit screens in a browser, supplying API keys, prompts, uploaded articles, and feedback. |  | `[{"at": "Chatbot.py:18", "has": "st.chat_input()"}, {"at": "pages/1_File_Q&A.py:10", "has": "st.file_uploader"}]` | Chatbot.py:18, pages/1_File_Q&A.py:10, pages/2_Chat_with_search.py:31, pages/3_Langchain_Quickstart.py:17, pages/4_Langchain_PromptTemplate.py:24, pages/5_Chat_with_user_feedback.py:30 |  |  |  |  |
| Developer | attore | external |  |  | Developer who launches the app locally or in a devcontainer, runs pytest, and pushes commits or pull requests to GitHub. |  | `[{"at": "README.md:49", "has": "streamlit run Chatbot.py"}, {"at": ".github/workflows/app-testing.yml:4", "has": "push:"}]` | README.md:49, .devcontainer/devcontainer.json:30, .github/workflows/app-testing.yml:4 |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser displaying the Streamlit multipage interface over HTTP and WebSocket. |  | `[{"at": ".devcontainer/devcontainer.json:35", "has": "\"onAutoForward\": \"openPreview\""}, {"at": "Chatbot.py:10", "has": "st.title("}]` | Chatbot.py:2, .devcontainer/devcontainer.json:35, README.md:22 |  |  |  |  |
| Openai | servizio o API | external |  |  | OpenAI API serving chat completions (gpt-3.5-turbo) and text completions (text-davinci-003 and LangChain default model) using a user-supplied API key. |  | `[{"at": "Chatbot.py:26", "has": "client.chat.completions.create("}, {"at": "pages/4_Langchain_PromptTemplate.py:12", "has": "model_name=\"text-davinci-003\""}]` | Chatbot.py:26, pages/2_Chat_with_search.py:39, pages/3_Langchain_Quickstart.py:12, pages/4_Langchain_PromptTemplate.py:12, pages/5_Chat_with_user_feedback.py:38 | openai | provider | large language model API | HTTPS API calls via OpenAI Python SDK and LangChain wrappers |
| Anthropic | servizio o API | external |  |  | Anthropic API answering questions about uploaded articles via claude-v1 using a user-supplied API key. |  | `[{"at": "pages/1_File_Q&A.py:25", "has": "anthropic.Client(api_key=anthropic_api_key)"}, {"at": "pages/1_File_Q&A.py:26", "has": "client.completions.create("}]` | pages/1_File_Q&A.py:25, pages/1_File_Q&A.py:26 | anthropic | provider | large language model API | HTTPS API calls via Anthropic Python SDK |
| DuckDuckGo | servizio o API | external |  |  | DuckDuckGo search backend queried as a tool by the LangChain ReAct agent on the Chat with search page. |  | `[{"at": "pages/2_Chat_with_search.py:40", "has": "DuckDuckGoSearchRun(name=\"Search\")"}]` | pages/2_Chat_with_search.py:6, pages/2_Chat_with_search.py:40, requirements.txt:4 |  | provider | web search engine for the LangChain agent | HTTPS search queries via duckduckgo-search and LangChain DuckDuckGoSearchRun |
| Trubrics | servizio o API | external |  |  | Trubrics service receiving thumbs ratings, optional user explanations, and chat history metadata when TRUBRICS_EMAIL and TRUBRICS_PASSWORD are set. |  | `[{"at": "pages/5_Chat_with_user_feedback.py:54", "has": "trubrics.init("}, {"at": "pages/5_Chat_with_user_feedback.py:64", "has": "trubrics.save(config, collection)"}]` | pages/5_Chat_with_user_feedback.py:4, pages/5_Chat_with_user_feedback.py:54, pages/5_Chat_with_user_feedback.py:64 |  | provider | LLM user feedback collection backend | HTTPS API calls via Trubrics Python SDK authenticated with st.secrets credentials |
| Github Actions | servizio o API | external |  |  | GitHub Actions runner executing the App testing workflow via streamlit/streamlit-app-action and pmeier/pytest-results-action. |  | `[{"at": ".github/workflows/app-testing.yml:14", "has": "runs-on: ubuntu-latest"}, {"at": ".github/workflows/app-testing.yml:20", "has": "streamlit/streamlit-app-action@v0.0.3"}]` | .github/workflows/app-testing.yml:1, .github/workflows/app-testing.yml:14 | github.actions | provider | CI workflow runner | workflow YAML triggered on push and pull_request to main |
| GitHub | servizio o API | external |  |  | GitHub serving the Codespaces SVG badge image in four page sidebars, source-code and Codespaces links, and pre-commit hook repositories. |  | `[{"at": "Chatbot.py:8", "has": "https://github.com/codespaces/badge.svg"}, {"at": ".pre-commit-config.yaml:2", "has": "https://github.com/pre-commit/pre-commit-hooks"}]` | Chatbot.py:7, Chatbot.py:8, pages/1_File_Q&A.py:6, pages/2_Chat_with_search.py:13, pages/5_Chat_with_user_feedback.py:9, .pre-commit-config.yaml:2 | github | provider | source repository, Codespaces badge image host, and pre-commit hook host | browser image fetches, sidebar hyperlinks, and pre-commit hook fetches |
| Microsoft Container Registry | servizio o API | external |  |  | mcr.microsoft.com container registry serving the python:3.11-bullseye devcontainer image. |  | `[{"at": ".devcontainer/devcontainer.json:4", "has": "mcr.microsoft.com/devcontainers/python:3.11-bullseye"}]` | .devcontainer/devcontainer.json:4 |  | provider | host of the Python devcontainer base image | container image pull during devcontainer creation |
| PyPI | servizio o API | external |  |  | Python Package Index supplying runtime and development packages installed by pip. |  | `[{"at": ".devcontainer/devcontainer.json:26", "has": "pip3 install --user -r requirements.txt"}]` | .devcontainer/devcontainer.json:26, README.md:48 |  | provider | Python package index | pip package installation from requirements.txt and requirements-dev.txt |

## 4. Flows

### OpenAI chat conversation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Chatbot, Chat history, Openai |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Chatbot | Chat input and sidebar OpenAI API Key field |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Chat history | user prompt and assistant reply appended to st.session_state['messages'] |
| shown value | Chatbot | conversation transcript or missing-key info notice |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Chatbot | OpenAI API key and chat prompt | attiva | Chatbot.py:18 | if prompt := st.chat_input(): |
| 2 | Chatbot | Chat history | initial greeting and user prompt | scrive | Chatbot.py:24 | st.session_state.messages.append({"role": "user" |
| 3 | Chat history | Chatbot | accumulated conversation messages | legge | Chatbot.py:26 | messages=st.session_state.messages |
| 4 | Chatbot | Openai | gpt-3.5-turbo chat completion request with API key and message history | chiama | Chatbot.py:26 | client.chat.completions.create( |
| 5 | Openai | Chatbot | assistant reply text | trasferisce | Chatbot.py:27 | response.choices[0].message.content |
| 6 | Chatbot | Chat history | assistant reply appended to messages | scrive | Chatbot.py:28 | st.session_state.messages.append({"role": "assistant" |
| 7 | Chatbot | User | rendered user and assistant chat messages, or missing-key notice | trasferisce | Chatbot.py:29 | st.chat_message("assistant").write(msg) |

### Document question answering

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, File Q&A with Anthropic, Anthropic |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | File Q&A with Anthropic | Article file uploader, question text input, and sidebar Anthropic API Key field |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | File Q&A with Anthropic | Claude answer under Answer heading or missing-key info notice |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | File Q&A with Anthropic | uploaded .txt or .md article, question, and Anthropic API key | attiva | pages/1_File_Q&A.py:10 | st.file_uploader("Upload an article" |
| 2 | File Q&A with Anthropic | Anthropic | claude-v1 completion prompt containing decoded article and question | chiama | pages/1_File_Q&A.py:26 | client.completions.create( |
| 3 | Anthropic | File Q&A with Anthropic | completion text answering the question | trasferisce | pages/1_File_Q&A.py:33 | response.completion |
| 4 | File Q&A with Anthropic | User | rendered Answer heading and completion text, or missing-key notice | trasferisce | pages/1_File_Q&A.py:33 | st.write(response.completion) |

### Search-augmented chat

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, LangChain - Chat with search, Chat history, Openai, DuckDuckGo |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | LangChain - Chat with search | Chat input and sidebar OpenAI API Key field |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Chat history | user prompt and assistant reply appended to st.session_state['messages'] |
| shown value | LangChain - Chat with search | agent reasoning trace and final answer or missing-key info notice |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | LangChain - Chat with search | OpenAI API key and chat question | attiva | pages/2_Chat_with_search.py:31 | if prompt := st.chat_input( |
| 2 | LangChain - Chat with search | Chat history | initial greeting and user question | scrive | pages/2_Chat_with_search.py:32 | st.session_state.messages.append({"role": "user" |
| 3 | Chat history | LangChain - Chat with search | conversation messages passed to the ReAct agent | legge | pages/2_Chat_with_search.py:46 | search_agent.run(st.session_state.messages |
| 4 | LangChain - Chat with search | Openai | streaming gpt-3.5-turbo reasoning and synthesis requests | chiama | pages/2_Chat_with_search.py:39 | ChatOpenAI(model_name="gpt-3.5-turbo" |
| 5 | LangChain - Chat with search | DuckDuckGo | web search query executed by DuckDuckGoSearchRun tool | chiama | pages/2_Chat_with_search.py:40 | DuckDuckGoSearchRun(name="Search") |
| 6 | DuckDuckGo | LangChain - Chat with search | web search result snippets | trasferisce | pages/2_Chat_with_search.py:46 | search_agent.run( |
| 7 | Openai | LangChain - Chat with search | streamed agent thoughts and final assistant answer | trasferisce | pages/2_Chat_with_search.py:46 | callbacks=[st_cb] |
| 8 | LangChain - Chat with search | Chat history | assistant final response appended to messages | scrive | pages/2_Chat_with_search.py:47 | st.session_state.messages.append({"role": "assistant" |
| 9 | LangChain - Chat with search | User | streamed agent steps via StreamlitCallbackHandler and final answer | trasferisce | pages/2_Chat_with_search.py:48 | st.write(response) |

### Quickstart text completion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Langchain Quickstart App, Openai |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Langchain Quickstart App | Submit button on my_form with text area and sidebar OpenAI API Key |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Langchain Quickstart App | OpenAI completion in st.info box or missing-key info notice |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Langchain Quickstart App | OpenAI API key, text prompt, and Submit click | attiva | pages/3_Langchain_Quickstart.py:18 | st.form_submit_button("Submit") |
| 2 | Langchain Quickstart App | Openai | LangChain OpenAI completion request with temperature 0.7 | chiama | pages/3_Langchain_Quickstart.py:12 | OpenAI(temperature=0.7, openai_api_key=openai_api_key) |
| 3 | Openai | Langchain Quickstart App | generated text completion | trasferisce | pages/3_Langchain_Quickstart.py:13 | st.info(llm(input_text)) |
| 4 | Langchain Quickstart App | User | completion rendered in an info box, or missing-key notice | trasferisce | pages/3_Langchain_Quickstart.py:13 | st.info(llm(input_text)) |

### Blog outline generation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Langchain - Blog Outline Generator App, Openai |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Langchain - Blog Outline Generator App | Submit button on myform with topic input and sidebar OpenAI API Key |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Langchain - Blog Outline Generator App | generated blog outline in st.info box or missing-key info notice |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Langchain - Blog Outline Generator App | OpenAI API key, blog topic, and Submit click | attiva | pages/4_Langchain_PromptTemplate.py:25 | st.form_submit_button("Submit") |
| 2 | Langchain - Blog Outline Generator App | Openai | text-davinci-003 completion request with PromptTemplate-formatted topic | chiama | pages/4_Langchain_PromptTemplate.py:18 | response = llm(prompt_query) |
| 3 | Openai | Langchain - Blog Outline Generator App | generated blog outline text | trasferisce | pages/4_Langchain_PromptTemplate.py:18 | response = llm(prompt_query) |
| 4 | Langchain - Blog Outline Generator App | User | blog outline rendered in an info box, or missing-key notice | trasferisce | pages/4_Langchain_PromptTemplate.py:20 | return st.info(response) |

### Feedback-enabled chat conversation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Chat with feedback (Trubrics), Chat history, Latest response, Openai |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Chat with feedback (Trubrics) | Chat input and sidebar OpenAI API Key field |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Chat history | user prompt and assistant reply appended to st.session_state.messages |
| state change | Latest response | st.session_state['response'] populated to enable the feedback widget |
| shown value | Chat with feedback (Trubrics) | assistant reply and thumbs control or missing-key info notice |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Chat with feedback (Trubrics) | OpenAI API key and chat prompt | attiva | pages/5_Chat_with_user_feedback.py:30 | if prompt := st.chat_input( |
| 2 | Chat with feedback (Trubrics) | Chat history | initial greeting and user prompt | scrive | pages/5_Chat_with_user_feedback.py:31 | messages.append({"role": "user" |
| 3 | Chat history | Chat with feedback (Trubrics) | conversation messages sent to OpenAI | legge | pages/5_Chat_with_user_feedback.py:38 | messages=messages |
| 4 | Chat with feedback (Trubrics) | Openai | gpt-3.5-turbo chat completion request | chiama | pages/5_Chat_with_user_feedback.py:38 | client.chat.completions.create( |
| 5 | Openai | Chat with feedback (Trubrics) | assistant reply content | trasferisce | pages/5_Chat_with_user_feedback.py:39 | response.choices[0].message.content |
| 6 | Chat with feedback (Trubrics) | Latest response | most recent assistant reply | scrive | pages/5_Chat_with_user_feedback.py:39 | st.session_state["response"] = |
| 7 | Chat with feedback (Trubrics) | Chat history | assistant reply appended to messages | scrive | pages/5_Chat_with_user_feedback.py:41 | messages.append({"role": "assistant" |
| 8 | Chat with feedback (Trubrics) | User | rendered assistant reply and thumbs feedback widget | trasferisce | pages/5_Chat_with_user_feedback.py:42 | st.write(st.session_state["response"]) |

### User feedback submission to Trubrics

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | User, Chat with feedback (Trubrics), Latest response, Chat history, Streamlit secrets file, Trubrics |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Chat with feedback (Trubrics) | Thumbs feedback widget (streamlit_feedback) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Trubrics | feedback score, comment, and chat transcript stored when TRUBRICS_EMAIL is present in st.secrets |
| shown value | Chat with feedback (Trubrics) | Feedback recorded toast |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Latest response | Chat with feedback (Trubrics) | presence of assistant response gating the feedback widget | legge | pages/5_Chat_with_user_feedback.py:44 | if st.session_state["response"]: |
| 2 | User | Chat with feedback (Trubrics) | thumbs rating and optional text explanation | attiva | pages/5_Chat_with_user_feedback.py:45 | feedback = streamlit_feedback( |
| 3 | Streamlit secrets file | Chat with feedback (Trubrics) | TRUBRICS_EMAIL and TRUBRICS_PASSWORD credentials | legge | pages/5_Chat_with_user_feedback.py:55 | email=st.secrets.TRUBRICS_EMAIL |
| 4 | Chat history | Chat with feedback (Trubrics) | chat transcript attached as feedback metadata | legge | pages/5_Chat_with_user_feedback.py:62 | metadata={"chat": messages} |
| 5 | Chat with feedback (Trubrics) | Trubrics | authenticated Trubrics feedback collection with chat metadata | chiama | pages/5_Chat_with_user_feedback.py:64 | trubrics.save(config, collection) |
| 6 | Chat with feedback (Trubrics) | User | Feedback recorded toast notification | trasferisce | pages/5_Chat_with_user_feedback.py:65 | st.toast("Feedback recorded!" |

### Sidebar badge and repository links loading

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | User, Chatbot, File Q&A with Anthropic, LangChain - Chat with search, Chat with feedback (Trubrics), GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Chatbot | Sidebar render on Chatbot |
| avvio di un processo | File Q&A with Anthropic | Sidebar render on File Q&A with Anthropic |
| avvio di un processo | LangChain - Chat with search | Sidebar render on LangChain - Chat with search |
| avvio di un processo | Chat with feedback (Trubrics) | Sidebar render on Chat with feedback (Trubrics) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Chatbot | sidebar with Codespaces badge image and source link |
| shown value | File Q&A with Anthropic | sidebar with Codespaces badge image and source link |
| shown value | LangChain - Chat with search | sidebar with Codespaces badge image and source link |
| shown value | Chat with feedback (Trubrics) | sidebar with Codespaces badge image and source link |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Chatbot | opening Chatbot page | attiva | Chatbot.py:4 | with st.sidebar: |
| 2 | Chatbot | GitHub | Codespaces badge SVG image and repository links | usa | Chatbot.py:8 | https://github.com/codespaces/badge.svg |
| 3 | User | File Q&A with Anthropic | opening File Q&A page | attiva | pages/1_File_Q&A.py:4 | with st.sidebar: |
| 4 | File Q&A with Anthropic | GitHub | Codespaces badge SVG image and repository links | usa | pages/1_File_Q&A.py:7 | https://github.com/codespaces/badge.svg |
| 5 | User | LangChain - Chat with search | opening Chat with search page | attiva | pages/2_Chat_with_search.py:8 | with st.sidebar: |
| 6 | LangChain - Chat with search | GitHub | Codespaces badge SVG image and repository links | usa | pages/2_Chat_with_search.py:14 | https://github.com/codespaces/badge.svg |
| 7 | User | Chat with feedback (Trubrics) | opening Chat with feedback page | attiva | pages/5_Chat_with_user_feedback.py:6 | with st.sidebar: |
| 8 | Chat with feedback (Trubrics) | GitHub | Codespaces badge SVG image and repository links | usa | pages/5_Chat_with_user_feedback.py:10 | https://github.com/codespaces/badge.svg |

### Devcontainer setup and app startup

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, tecnico |
| nodes | Developer, Development environment, Microsoft Container Registry, PyPI, Web app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Development environment | Devcontainer postCreateCommand and postAttachCommand hooks |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Web app | Streamlit multipage app running and forwarded on port 8501 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Development environment | opening repository in devcontainer or Codespaces | attiva | .devcontainer/devcontainer.json:4 | mcr.microsoft.com/devcontainers/python:3.11-bullseye |
| 2 | Development environment | Microsoft Container Registry | pull of python:3.11-bullseye devcontainer image | chiama | .devcontainer/devcontainer.json:4 | mcr.microsoft.com/devcontainers/python:3.11-bullseye |
| 3 | Microsoft Container Registry | Development environment | python:3.11-bullseye base container image | trasferisce | .devcontainer/devcontainer.json:4 | mcr.microsoft.com/devcontainers/python:3.11-bullseye |
| 4 | Development environment | PyPI | installation of requirements.txt via postCreateCommand | chiama | .devcontainer/devcontainer.json:26 | pip3 install --user -r requirements.txt |
| 5 | PyPI | Development environment | installed Python packages from requirements.txt | trasferisce | .devcontainer/devcontainer.json:26 | pip3 install --user -r requirements.txt |
| 6 | Development environment | Web app | launch of Streamlit server on port 8501 via postAttachCommand | attiva | .devcontainer/devcontainer.json:30 | streamlit run Chatbot.py |

### CI app testing and linting

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, CI workflow, Github Actions, App tests, Chatbot, Langchain Quickstart App |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI workflow | Push or pull request to main |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Chatbot | verified chat transcript and missing-key guard without exceptions |
| returned value | Langchain Quickstart App | verified completion info output and missing-key guard without exceptions |
| shown value | Github Actions | JUnit test summary published by pmeier/pytest-results-action |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | CI workflow | push or pull request targeting main | attiva | .github/workflows/app-testing.yml:4 | push: |
| 2 | CI workflow | Github Actions | streamlit job on ubuntu-latest with Python 3.11 and streamlit-app-action | chiama | .github/workflows/app-testing.yml:20 | streamlit/streamlit-app-action@v0.0.3 |
| 3 | Github Actions | Chatbot | app smoke check of Chatbot.py and Ruff lint check | chiama | .github/workflows/app-testing.yml:22 | app-path: Chatbot.py |
| 4 | Github Actions | App tests | pytest execution with -v --junit-xml=test-results.xml | chiama | .github/workflows/app-testing.yml:24 | pytest-args: -v --junit-xml=test-results.xml |
| 5 | App tests | Chatbot | headless AppTest run of Chatbot.py with mocked OpenAI completion | chiama | app_test.py:30 | AppTest.from_file("Chatbot.py") |
| 6 | App tests | Langchain Quickstart App | headless AppTest run of pages/3_Langchain_Quickstart.py with mocked LangChain OpenAI | chiama | app_test.py:48 | AppTest.from_file("pages/3_Langchain_Quickstart.py") |
| 7 | App tests | Github Actions | JUnit XML test report (test-results.xml) published by pytest-results-action | trasferisce | .github/workflows/app-testing.yml:28 | path: test-results.xml |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | no |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| python-project | . | requirements.txt |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | module | app | web | yes | . | pip | requirements.txt |  | python | `[{"tool": "python", "version": "3.11", "declared_in": ".github/workflows/app-testing.yml:19"}, {"tool": "python", "version": "3.11-bullseye", "declared_in": ".devcontainer/devcontainer.json:4"}]` | python, streamlit, langchain, langchain-community, openai, anthropic, duckduckgo-search, trubrics, streamlit-feedback, pytest, black, mypy, pre-commit, ruff, watchdog, devcontainer, github.actions | `{"command": "streamlit run Chatbot.py --server.enableCORS false --server.enableXsrfProtection false", "declared_in": ".devcontainer/devcontainer.json:30", "port": 8501}` | `{"command": "pytest", "declared_in": "requirements-dev.txt:5", "runner": "pytest", "source": "convention"}` | Streamlit multipage app of LLM examples: a chatbot, file Q&A with Anthropic, chat with web search, LangChain quickstarts and chat with user feedback. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
|  | servizio o API | requirements.txt:3, Chatbot.py:1, pages/2_Chat_with_search.py:5, pages/3_Langchain_Quickstart.py:2, pages/4_Langchain_PromptTemplate.py:2, pages/5_Chat_with_user_feedback.py:1 | openai | Chatbot.py:23, Chatbot.py:26, pages/2_Chat_with_search.py:39, pages/3_Langchain_Quickstart.py::generate_response, pages/4_Langchain_PromptTemplate.py::blog_outline, pages/5_Chat_with_user_feedback.py:37, pages/5_Chat_with_user_feedback.py:38 |  |
|  | servizio o API | requirements.txt:5, pages/1_File_Q&A.py:2 | anthropic | pages/1_File_Q&A.py:25, pages/1_File_Q&A.py:26 |  |
| DuckDuckGo | servizio o API | requirements.txt:4, pages/2_Chat_with_search.py:6 |  | pages/2_Chat_with_search.py:40, pages/2_Chat_with_search.py:46 |  |
| Trubrics | servizio o API | requirements.txt:6, pages/5_Chat_with_user_feedback.py:4 |  | pages/5_Chat_with_user_feedback.py:54, pages/5_Chat_with_user_feedback.py:58, pages/5_Chat_with_user_feedback.py:64 |  |
|  | servizio o API | .github/workflows/app-testing.yml:14 | github.actions | .github/workflows/app-testing.yml:20, .github/workflows/app-testing.yml:26 |  |
|  | servizio o API | Chatbot.py:8, pages/1_File_Q&A.py:7, pages/2_Chat_with_search.py:14, pages/5_Chat_with_user_feedback.py:10, .pre-commit-config.yaml:2, .pre-commit-config.yaml:8 | github | Chatbot.py:7, Chatbot.py:8, pages/1_File_Q&A.py:6, pages/1_File_Q&A.py:7, pages/2_Chat_with_search.py:13, pages/2_Chat_with_search.py:14, pages/5_Chat_with_user_feedback.py:9, pages/5_Chat_with_user_feedback.py:10 | https://github.com |
| Microsoft Container Registry | servizio o API | .devcontainer/devcontainer.json:4 |  | .devcontainer/devcontainer.json:4 | https://mcr.microsoft.com |
| PyPI | servizio o API | .devcontainer/devcontainer.json:26, README.md:48 |  | .devcontainer/devcontainer.json:26, README.md:48 |  |

## 9. Entry points

### main

| kind | module | declared_in | at |
| --- | --- | --- | --- |
| Streamlit multipage entry script | . | .devcontainer/devcontainer.json:30 | Chatbot.py:1 |

### page

| kind | module | at | title | in |
| --- | --- | --- | --- | --- |
| Streamlit main page | . | Chatbot.py:10 | Chatbot | Chatbot.py |
| Streamlit multipage script | . | pages/1_File_Q&A.py:9 | File Q&A with Anthropic | pages/1_File_Q&A.py |
| Streamlit multipage script | . | pages/2_Chat_with_search.py:16 | LangChain - Chat with search | pages/2_Chat_with_search.py |
| Streamlit multipage script | . | pages/3_Langchain_Quickstart.py:4 | Langchain Quickstart App | pages/3_Langchain_Quickstart.py |
| Streamlit multipage script | . | pages/4_Langchain_PromptTemplate.py:5 | Langchain - Blog Outline Generator App | pages/4_Langchain_PromptTemplate.py |
| Streamlit multipage script | . | pages/5_Chat_with_user_feedback.py:12 | Chat with feedback (Trubrics) | pages/5_Chat_with_user_feedback.py |

### action

| label | in | at | does | handler |
| --- | --- | --- | --- | --- |
| OpenAI API Key | Chatbot.py | Chatbot.py:5 | password text_input storing sidebar key under widget key chatbot_api_key |  |
| Chat input | Chatbot.py | Chatbot.py:18 | appends user prompt to st.session_state.messages and calls OpenAI gpt-3.5-turbo |  |
| Anthropic API Key | pages/1_File_Q&A.py | pages/1_File_Q&A.py:5 | password text_input storing sidebar key under widget key file_qa_api_key |  |
| Upload an article | pages/1_File_Q&A.py | pages/1_File_Q&A.py:10 | uploads a .txt or .md file in memory and enables the question input |  |
| Ask something about the article | pages/1_File_Q&A.py | pages/1_File_Q&A.py:11 | triggers Anthropic claude-v1 completion when article, question, and API key are provided |  |
| OpenAI API Key | pages/2_Chat_with_search.py | pages/2_Chat_with_search.py:9 | password text_input storing sidebar key under widget key langchain_search_api_key_openai |  |
| Chat input | pages/2_Chat_with_search.py | pages/2_Chat_with_search.py:31 | runs LangChain ReAct agent with ChatOpenAI and DuckDuckGoSearchRun |  |
| OpenAI API Key | pages/3_Langchain_Quickstart.py | pages/3_Langchain_Quickstart.py:7 | sidebar password text_input supplying the OpenAI API key |  |
| Enter text: | pages/3_Langchain_Quickstart.py | pages/3_Langchain_Quickstart.py:17 | text area inside my_form holding the prompt |  |
| Submit | pages/3_Langchain_Quickstart.py | pages/3_Langchain_Quickstart.py:18 | submits my_form to generate_response | pages/3_Langchain_Quickstart.py::generate_response |
| OpenAI API Key | pages/4_Langchain_PromptTemplate.py | pages/4_Langchain_PromptTemplate.py:7 | sidebar password text_input supplying the OpenAI API key |  |
| Enter prompt: | pages/4_Langchain_PromptTemplate.py | pages/4_Langchain_PromptTemplate.py:24 | text input inside myform holding the blog topic |  |
| Submit | pages/4_Langchain_PromptTemplate.py | pages/4_Langchain_PromptTemplate.py:25 | submits myform to blog_outline | pages/4_Langchain_PromptTemplate.py::blog_outline |
| OpenAI API Key | pages/5_Chat_with_user_feedback.py | pages/5_Chat_with_user_feedback.py:7 | password text_input storing sidebar key under widget key feedback_api_key |  |
| Chat input | pages/5_Chat_with_user_feedback.py | pages/5_Chat_with_user_feedback.py:30 | calls OpenAI gpt-3.5-turbo and stores reply in st.session_state['response'] and messages |  |
| Thumbs feedback | pages/5_Chat_with_user_feedback.py | pages/5_Chat_with_user_feedback.py:45 | collects thumbs rating and optional text via streamlit_feedback and saves to Trubrics if TRUBRICS_EMAIL is in st.secrets |  |

### test

| module | symbol | at | runner | in |
| --- | --- | --- | --- | --- |
| . | app_test.py::test_Chatbot | app_test.py:29 | pytest | app_test.py |
| . | app_test.py::test_Langchain_Quickstart | app_test.py:47 | pytest | app_test.py |

### event

| name | module | at | triggers |
| --- | --- | --- | --- |
| App testing CI workflow | . | .github/workflows/app-testing.yml:13 | push (main), pull_request (main) |

## 10. Routes and their callers

None.

## 11. Calls to external services

| to | what | caller | used_by |
| --- | --- | --- | --- |
| openai | client.chat.completions.create(model='gpt-3.5-turbo', messages=st.session_state.messages) | Chatbot.py:26 |  |
| anthropic | client.completions.create(model='claude-v1', max_tokens_to_sample=100) with uploaded article and question | pages/1_File_Q&A.py:26 |  |
| openai | ChatOpenAI(model_name='gpt-3.5-turbo', streaming=True) invoked by search_agent.run at line 46 | pages/2_Chat_with_search.py:39 | pages/2_Chat_with_search.py:46 |
| DuckDuckGo | DuckDuckGoSearchRun web search tool invoked by search_agent.run at line 46 | pages/2_Chat_with_search.py:40 | pages/2_Chat_with_search.py:46 |
| openai | langchain.llms.OpenAI(temperature=0.7) text completion call inside generate_response | pages/3_Langchain_Quickstart.py:13 | pages/3_Langchain_Quickstart.py:22 |
| openai | langchain.llms.OpenAI(model_name='text-davinci-003') blog outline completion inside blog_outline | pages/4_Langchain_PromptTemplate.py:18 | pages/4_Langchain_PromptTemplate.py:29 |
| openai | client.chat.completions.create(model='gpt-3.5-turbo', messages=messages) | pages/5_Chat_with_user_feedback.py:38 |  |
| Trubrics | trubrics.init authenticating with st.secrets.TRUBRICS_EMAIL and st.secrets.TRUBRICS_PASSWORD | pages/5_Chat_with_user_feedback.py:54 |  |
| Trubrics | trubrics.save persisting thumbs feedback and chat metadata | pages/5_Chat_with_user_feedback.py:64 |  |
| github | Codespaces SVG badge loaded by the browser | Chatbot.py:8 |  |
| github | Codespaces SVG badge loaded by the browser | pages/1_File_Q&A.py:7 |  |
| github | Codespaces SVG badge loaded by the browser | pages/2_Chat_with_search.py:14 |  |
| github | Codespaces SVG badge loaded by the browser | pages/5_Chat_with_user_feedback.py:10 |  |
| Microsoft Container Registry | pulls mcr.microsoft.com/devcontainers/python:3.11-bullseye at devcontainer creation | .devcontainer/devcontainer.json:4 |  |
| PyPI | installs requirements.txt packages via pip3 install --user | .devcontainer/devcontainer.json:26 |  |
| github | fetches pre-commit/pre-commit-hooks v4.4.0 | .pre-commit-config.yaml:2 |  |
| github | fetches astral-sh/ruff-pre-commit v0.1.14 | .pre-commit-config.yaml:8 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| streamlit-session-state/messages | Streamlit per-session in-memory state list shared across three chat pages | Chatbot.py:13, pages/2_Chat_with_search.py:24, pages/5_Chat_with_user_feedback.py:20 | entità | Chatbot.py:13, Chatbot.py:24, Chatbot.py:28, pages/2_Chat_with_search.py:24, pages/2_Chat_with_search.py:32, pages/2_Chat_with_search.py:47, pages/5_Chat_with_user_feedback.py:20, pages/5_Chat_with_user_feedback.py:31, pages/5_Chat_with_user_feedback.py:41 | Chatbot.py:12, Chatbot.py:15, Chatbot.py:26, pages/2_Chat_with_search.py:23, pages/2_Chat_with_search.py:28, pages/2_Chat_with_search.py:46, pages/5_Chat_with_user_feedback.py:19, pages/5_Chat_with_user_feedback.py:26, pages/5_Chat_with_user_feedback.py:38, pages/5_Chat_with_user_feedback.py:48, pages/5_Chat_with_user_feedback.py:62 |
| streamlit-session-state/response | Streamlit per-session in-memory state holding the latest assistant reply on page 5 | pages/5_Chat_with_user_feedback.py:24 | entità | pages/5_Chat_with_user_feedback.py:24, pages/5_Chat_with_user_feedback.py:39 | pages/5_Chat_with_user_feedback.py:23, pages/5_Chat_with_user_feedback.py:41, pages/5_Chat_with_user_feedback.py:42, pages/5_Chat_with_user_feedback.py:44 |
| streamlit-secrets/secrets.toml | Untracked secrets.toml file or Streamlit Community Cloud secrets store read via st.secrets | .gitignore:4, pages/5_Chat_with_user_feedback.py:53 | filesystem |  | pages/5_Chat_with_user_feedback.py:53, pages/5_Chat_with_user_feedback.py:55, pages/5_Chat_with_user_feedback.py:56 |

## 13. Configuration

| kind | declared_in | key | reads | note | value |
| --- | --- | --- | --- | --- | --- |
| Streamlit secret (st.secrets) | pages/5_Chat_with_user_feedback.py:53 | TRUBRICS_EMAIL | pages/5_Chat_with_user_feedback.py:53, pages/5_Chat_with_user_feedback.py:55 |  |  |
| Streamlit secret (st.secrets) | pages/5_Chat_with_user_feedback.py:56 | TRUBRICS_PASSWORD | pages/5_Chat_with_user_feedback.py:56 | read unconditionally whenever TRUBRICS_EMAIL is present in st.secrets |  |
| documented Streamlit Cloud secret, unread by app code | README.md:40 | OPENAI_API_KEY |  | README.md:34-40 instructs setting OPENAI_API_KEY in Streamlit Community Cloud Secrets, but all five OpenAI pages read the key only from sidebar st.text_input widgets |  |
| Ruff setting | .ruff.toml:1 | line-length |  |  | 105 |
| literal model constant | Chatbot.py:26, pages/2_Chat_with_search.py:39, pages/5_Chat_with_user_feedback.py:38 | gpt-3.5-turbo | Chatbot.py:26, pages/2_Chat_with_search.py:39, pages/5_Chat_with_user_feedback.py:38 |  |  |
| literal model constant | pages/1_File_Q&A.py:29 | claude-v1 | pages/1_File_Q&A.py:26 |  |  |
| literal model constant | pages/4_Langchain_PromptTemplate.py:12 | text-davinci-003 | pages/4_Langchain_PromptTemplate.py:18 |  |  |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | runner | scope | configured_in | evidence | before | needs | note | in_daodan | from_docs | port | port_in | surface |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | . |  | . | pytest | convention | dichiarato | requirements-dev.txt:5 | pytest | Runs the headless Streamlit AppTest suite for Chatbot.py and pages/3_Langchain_Quickstart.py with mocked OpenAI calls. | pytest | integration | .github/workflows/app-testing.yml:24 | app_test.py:29, app_test.py:47 | `[{"root": ".", "argv": ["pip", "install", "-r", "requirements.txt"], "declared_in": "README.md:48"}, {"root": ".", "argv": ["pip", "install", "-r", "requirements-dev.txt"], "declared_in": "requirements-dev.txt:1"}]` | `{"files": [{"name": "app_test.py", "at": "app_test.py:1"}], "tools": [{"name": "python", "at": ".github/workflows/app-testing.yml:19"}]}` | CI runs pytest indirectly inside streamlit/streamlit-app-action@v0.0.3 with pytest-args: -v --junit-xml=test-results.xml (.github/workflows/app-testing.yml:20-24). No API keys or external network calls are needed because OpenAI clients are patched. | not measured |  |  |  |  |
| prepares | . |  | . | pip3, install, --user, -r, requirements.txt | project | dichiarato | .devcontainer/devcontainer.json:26 | pip3 install --user -r requirements.txt | Installs runtime Python dependencies inside the devcontainer. |  |  |  |  |  | `{"files": [{"name": "requirements.txt", "at": ".devcontainer/devcontainer.json:26"}], "tools": [{"name": "python", "at": ".devcontainer/devcontainer.json:4"}]}` |  | not measured |  |  |  |  |
| prepares | . |  | . | virtualenv, .venv | project | dichiarato | README.md:46 | virtualenv .venv | Creates a local Python virtual environment as documented in README.md. |  |  |  |  |  | `{"tools": [{"name": "python", "at": ".github/workflows/app-testing.yml:19"}]}` |  | not measured | yes |  |  |  |
| prepares | . |  | . | pip, install, -r, requirements.txt | project | dichiarato | README.md:48 | pip install -r requirements.txt | Installs runtime Python dependencies locally as documented in README.md. |  |  |  |  |  | `{"files": [{"name": "requirements.txt", "at": "README.md:48"}], "tools": [{"name": "python", "at": ".github/workflows/app-testing.yml:19"}]}` |  | not measured | yes |  |  |  |
| prepares | . |  | . | pip, install, -r, requirements-dev.txt | convention | dichiarato | requirements-dev.txt:1 | black==23.3.0 | Installs development and test dependencies (pytest, black, mypy, pre-commit, watchdog). |  |  |  |  |  | `{"files": [{"name": "requirements-dev.txt", "at": "requirements-dev.txt:1"}], "tools": [{"name": "python", "at": ".github/workflows/app-testing.yml:19"}]}` | No file writes this pip command directly; requirements-dev.txt declares pytest and developer tools. | not measured |  |  |  |  |
| starts | . | Web app | . | streamlit, run, Chatbot.py, --server.enableCORS, false, --server.enableXsrfProtection, false | project | dichiarato | .devcontainer/devcontainer.json:30 | streamlit run Chatbot.py --server.enableCORS false --server.enableXsrfProtection false | Starts the multipage Streamlit web application in the devcontainer on port 8501 with CORS and XSRF disabled. |  |  |  |  | `[{"root": ".", "argv": ["pip3", "install", "--user", "-r", "requirements.txt"], "declared_in": ".devcontainer/devcontainer.json:26"}]` | `{"commands": [{"name": "pip3 install --user -r requirements.txt", "at": ".devcontainer/devcontainer.json:26"}], "tools": [{"name": "python", "at": ".devcontainer/devcontainer.json:4"}]}` |  | not measured |  | 8501 | .devcontainer/devcontainer.json:22 | web |
| starts | . | Web app | . | streamlit, run, Chatbot.py | project | dichiarato | README.md:49 | streamlit run Chatbot.py | Starts the multipage Streamlit web application locally as documented in README.md. |  |  |  |  | `[{"root": ".", "argv": ["pip", "install", "-r", "requirements.txt"], "declared_in": "README.md:48"}]` | `{"commands": [{"name": "pip install -r requirements.txt", "at": "README.md:48"}], "tools": [{"name": "python", "at": ".github/workflows/app-testing.yml:19"}]}` | Port 8501 is Streamlit's default and is declared in .devcontainer/devcontainer.json:22. This single process serves the entire system (Chatbot.py plus pages/1_File_Q&A.py through pages/5_Chat_with_user_feedback.py). | not measured | yes | 8501 | .devcontainer/devcontainer.json:22 | web |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | port | port_in | surface | before | needs | rests_on | note | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | . | Web app | . | python, -m, debugpy, --listen, 5678, -m, streamlit, run, Chatbot.py | proposal | proposto | Starts the Streamlit web application under debugpy listening for debugger attachment on port 5678. | No debug configuration is declared; debugpy is the documented Python attach convention wrapping the Streamlit CLI entry module. | 8501 | .devcontainer/devcontainer.json:22 | web | `[{"root": ".", "argv": ["pip", "install", "-r", "requirements.txt"], "declared_in": "README.md:48"}]` | `{"commands": [{"name": "pip install -r requirements.txt", "at": "README.md:48"}], "tools": [{"name": "debugpy", "at": ".devcontainer/devcontainer.json:15"}]}` | Chatbot.py:2, requirements.txt:1, README.md:49, .devcontainer/devcontainer.json:22 | debugpy is not listed in requirements.txt or requirements-dev.txt and must be installed separately. | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TRUBRICS_EMAIL | Trubrics account email read from Streamlit st.secrets (for example .streamlit/secrets.toml) to enable logging thumbs feedback on page 5. | no | . | starts | pages/5_Chat_with_user_feedback.py:53, pages/5_Chat_with_user_feedback.py:55 | no | saving user feedback to Trubrics |  |  |
| TRUBRICS_PASSWORD | Trubrics account password read from Streamlit st.secrets alongside TRUBRICS_EMAIL to authenticate Trubrics feedback saves. | yes | . | starts | pages/5_Chat_with_user_feedback.py:56 | no | saving user feedback to Trubrics (required whenever TRUBRICS_EMAIL is set) |  |  |

## 17. Logins

| unit | interface | method | has | what | external | at | also_in | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | Web app | api key | OpenAI API Key | User-supplied OpenAI API key entered in the sidebar password input on five pages and validated by OpenAI on each request. | Openai | Chatbot.py:5 | pages/2_Chat_with_search.py:9, pages/3_Langchain_Quickstart.py:7, pages/4_Langchain_PromptTemplate.py:7, pages/5_Chat_with_user_feedback.py:7 | `{"from": "external", "env": [], "documented_in": "README.md:28"}` | OpenAI chat conversation, Search-augmented chat, Quickstart text completion, Blog outline generation, Feedback-enabled chat conversation, User feedback submission to Trubrics |
|  | File Q&A with Anthropic | api key | Anthropic API Key | User-supplied Anthropic API key entered in the sidebar password input on File Q&A with Anthropic and validated by Anthropic on completion requests. | Anthropic | pages/1_File_Q&A.py:5 |  | `{"from": "external", "env": []}` | Document question answering |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| README.md and LICENSE files | documentation and Apache-2.0 licence files at the repository root, not runtime components |
| Streamlit Community Cloud deployment (https://llm-examples.streamlit.app/) | README.md:22 links a hosted demo and README.md:32-40 explains configuring OPENAI_API_KEY in Streamlit Community Cloud Secrets, but no deployment manifest exists in the repository and none of the Python files read OPENAI_API_KEY from environment or st.secrets |
| Internal commands of streamlit/streamlit-app-action@v0.0.3 | CI (.github/workflows/app-testing.yml:20) delegates dependency installation, Chatbot.py smoke testing, Ruff linting, and pytest invocation to an external GitHub Action outside this checkout |
| Implicit multipage URL routing and WebSocket transport | Streamlit discovers pages/1_File_Q&A.py through pages/5_Chat_with_user_feedback.py at runtime without explicit HTTP route declarations in Python source |
| Shared st.session_state['messages'] key across chat screens | Chatbot.py:13, pages/2_Chat_with_search.py:24, and pages/5_Chat_with_user_feedback.py:20 all read and write the same 'messages' key, carrying conversation state across page switches |
| Untested pages in app_test.py | app_test.py tests only Chatbot.py and pages/3_Langchain_Quickstart.py with mocked OpenAI clients; pages 1, 2, 4, and 5 have no automated tests |

### Of the graph

| what | class |
| --- | --- |
| Streamlit multipage URLs are derived implicitly from Chatbot.py and pages/*.py filenames with no explicit HTTP route declarations in code; routes is empty | framework_convention |
| Chatbot.py:13, pages/2_Chat_with_search.py:24, and pages/5_Chat_with_user_feedback.py:20 all read and write st.session_state['messages'], sharing chat history across page switches | shared_state |
| README.md:34-40 documents setting OPENAI_API_KEY in Streamlit Community Cloud Secrets, but none of the Python files read OPENAI_API_KEY from os.environ or st.secrets | docs_code_mismatch |
| pages/5_Chat_with_user_feedback.py:53 checks only 'TRUBRICS_EMAIL' in st.secrets before reading st.secrets.TRUBRICS_PASSWORD at line 56 | implicit_config_dependency |
| CI (.github/workflows/app-testing.yml:20) delegates dependency installation, Chatbot.py smoke testing, Ruff linting, and pytest invocation to streamlit/streamlit-app-action@v0.0.3 outside the repository | outside_repository |
| requirements.txt:8 declares langchain-community==0.0.3 without direct imports in project code (runtime dependency used by langchain==0.0.350) | implicit_runtime_dependency |
| app_test.py tests only Chatbot.py and pages/3_Langchain_Quickstart.py with mocked OpenAI calls; live execution of all pages requires real OpenAI, Anthropic, and optional Trubrics accounts plus internet access for DuckDuckGo | needs_live_service |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| . | no browser or end-to-end UI tests drive the running Streamlit web interface on port 8501 | app_test.py uses Streamlit's headless in-process AppTest with mocked OpenAI clients and tests only Chatbot.py and pages/3_Langchain_Quickstart.py | no_ui_tests |
| . | no isolated unit tests exist separately from AppTest page tests | app_test.py runs full Streamlit page scripts through AppTest rather than unit-testing helper functions in isolation | no_unit_tests |
| . | live execution of the five OpenAI pages requires a real OpenAI API key | Chatbot.py:19, pages/2_Chat_with_search.py:35, pages/3_Langchain_Quickstart.py:19, pages/4_Langchain_PromptTemplate.py:26, and pages/5_Chat_with_user_feedback.py:34 block API calls when no sidebar OpenAI API key is entered | external_account_required |
| . | live execution of File Q&A with Anthropic requires a real Anthropic API key | pages/1_File_Q&A.py:17 blocks Claude completion calls when no sidebar Anthropic API key is entered | external_account_required |
| . | persisting user feedback to Trubrics requires a Trubrics account (TRUBRICS_EMAIL and TRUBRICS_PASSWORD in st.secrets) | pages/5_Chat_with_user_feedback.py:53-64 calls trubrics.init and trubrics.save only when TRUBRICS_EMAIL is present in Streamlit secrets | external_account_required |
| . | CI dependency installation, Chatbot.py smoke test, Ruff linting, and pytest invocation live inside streamlit/streamlit-app-action@v0.0.3 | .github/workflows/app-testing.yml:20 delegates execution to an external GitHub Action outside this checkout | outside_repository |
| . | linting, formatting, and type-checking tools declared in .pre-commit-config.yaml:5-12 (check-yaml, end-of-file-fixer, trailing-whitespace, ruff, ruff-format), .ruff.toml, and requirements-dev.txt:1-3 (black, mypy, pre-commit) | linting, formatting, and static type checks are outside the five command kinds | other_kind |
| . | README.md:40 documents setting OPENAI_API_KEY in Streamlit Community Cloud Secrets, but no Python source file reads OPENAI_API_KEY from environment or st.secrets | all five OpenAI pages take the API key solely from sidebar st.text_input widgets and stop when the input is empty | not_established |
