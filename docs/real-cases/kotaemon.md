# Kotaemon (`kotaemon`)

Written by `python tests/references/case_pages.py` from the references in `examples/kotaemon/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/Cinnamon/kotaemon |
| commit | 9ad3e4e49aa35b8acddd235918a5d9753c1cfdf9 |
| licence | Apache-2.0 |
| why | Python uv workspace for a Gradio document-chat app, with core retrieval and model components, a ktem UI package, local SQLite, LanceDB and Chroma stores, and native Python installation plus optional Docker variants. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 12 |
| flows | 4 |
| flow steps | 13 |
| modules | 3 |
| entry points | 5 |
| routes joined to callers | 0 |
| external calls | 1 |
| stores | 3 |
| declared commands | 12 |
| proposed commands | 0 |
| environment variables | 4 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | what | members | proof | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Kotaemon | altro |  |  | Open-source RAG web UI and indexing framework for chatting with documents. | . | `[{"at": "app.py:18", "has": "demo.queue().launch"}]` |  |  |  |  |
| Kotaemon web app | applicazione |  | Kotaemon | Starts the Gradio application with queued requests. | app.py, flowsettings.py, libs/ktem/ktem/main.py | `[{"at": "app.py:18", "has": "demo.queue().launch"}]` |  |  |  |  |
| Chat and file screens | schermata |  | Kotaemon | Collects user questions and document uploads, and streams results. | libs/ktem/ktem/pages/chat, libs/ktem/ktem/index/file/ui.py | `[{"at": "libs/ktem/ktem/pages/chat/chat_panel.py:27", "has": "gr.Chatbot("}]` |  |  |  |  |
| Document indexing | funzionalità |  | Kotaemon | Builds document indexing pipelines and persists document chunks and vectors. | libs/ktem/ktem/index, libs/kotaemon/kotaemon/indices | `[{"at": "libs/kotaemon/kotaemon/indices/vectorindex.py:90", "has": "self.vector_store.add"}]` |  |  |  |  |
| Retrieval and answer orchestration | funzionalità |  | Kotaemon | Retrieves evidence and streams an answer through a configured model pipeline. | libs/ktem/ktem/reasoning, libs/kotaemon/kotaemon/llms | `[{"at": "libs/ktem/ktem/reasoning/simple.py:308", "has": "self.answering_pipeline.stream"}]` |  |  |  |  |
| LanceDB document store | database |  | Kotaemon | Default local store for extracted document chunks. | libs/kotaemon/kotaemon/storages/docstores/lancedb.py | `[{"at": "flowsettings.py:95", "has": "LanceDBDocumentStore"}]` |  |  |  |  |
| Chroma vector store | database |  | Kotaemon | Default persistent local vector store. | libs/kotaemon/kotaemon/storages/vectorstores/chroma.py | `[{"at": "libs/kotaemon/kotaemon/storages/vectorstores/chroma.py:43", "has": "chromadb.PersistentClient"}]` |  |  |  |  |
| SQLite app metadata | database |  | Kotaemon | Default relational database for local app records. | libs/ktem/ktem/db | `[{"at": "flowsettings.py:85", "has": "sqlite:///"}]` |  |  |  |  |
| Build and test automation | altro |  | Kotaemon | Runs library tests and builds Docker variants. | .github/workflows, Dockerfile, launch.sh | `[{"at": ".github/workflows/unit-test.yaml:114", "has": "pytest"}]` |  |  |  |  |
| Chat user | attore | external |  | Uploads documents and chats about indexed content. |  | `[{"at": "libs/ktem/ktem/main.py:61", "has": "ChatPage(self)"}]` |  |  |  |  |
| Configured language model | servizio o API | external |  | Model used by the selected reasoning path; runtime and source of models are installation-dependent. |  | `[{"at": "libs/ktem/ktem/reasoning/simple.py:308", "has": "self.answering_pipeline.stream"}]` | provider | Answer generation or reasoning | Configured model adapter |  |
| Github Actions | servizio o API | external |  | Runs unit tests and container build workflows. |  | `[{"at": ".github/workflows/unit-test.yaml:1", "has": "name: unit-test"}]` | provider | Build and test automation | GitHub Actions workflow | github.actions |

## 4. Flows

### Start the Gradio interface

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Chat user, Kotaemon web app, Chat and file screens |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Chat user | Start the local web app |

**Effects**

| node | what |
| --- | --- |
| Chat and file screens | Chat UI is ready |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Chat user | Kotaemon web app | Launch the Gradio app with its request queue | attiva | app.py:18 | demo.queue().launch |
| 2 | Kotaemon web app | Chat and file screens | Create the chat page | chiama | libs/ktem/ktem/main.py:61 | ChatPage(self) |

### Index uploaded documents

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Chat user, Chat and file screens, Document indexing, LanceDB document store, Chroma vector store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Chat user | Upload and index documents |

**Effects**

| node | what |
| --- | --- |
| Chroma vector store | Indexed embeddings are available for retrieval |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Chat user | Chat and file screens | Submit documents from the file screen | attiva | libs/ktem/ktem/index/file/ui.py:1210 | def index_fn |
| 2 | Chat and file screens | Document indexing | Stream documents through the indexing pipeline | chiama | libs/ktem/ktem/index/file/ui.py:1248 | indexing_pipeline.stream |
| 3 | Document indexing | LanceDB document store | Store processed chunks | scrive | libs/kotaemon/kotaemon/indices/vectorindex.py:82 | self.doc_store.add |
| 4 | Document indexing | Chroma vector store | Store embeddings and associated chunk IDs | scrive | libs/kotaemon/kotaemon/indices/vectorindex.py:90 | self.vector_store.add |

### Retrieve context and stream a chat answer

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Chat user, Chat and file screens, Retrieval and answer orchestration, Chroma vector store, LanceDB document store, Configured language model |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Chat user | Ask a question about selected documents |

**Effects**

| node | what |
| --- | --- |
| Chat and file screens | Streams an answer for display |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Chat user | Chat and file screens | Submit a question to the chat UI | attiva | libs/ktem/ktem/pages/chat/__init__.py:1296 | def chat_fn |
| 2 | Chat and file screens | Retrieval and answer orchestration | Create the reasoning pipeline and stream its output | chiama | libs/ktem/ktem/pages/chat/__init__.py:1357 | pipeline.stream |
| 3 | Chroma vector store | Retrieval and answer orchestration | Query vector matches for the retrieval path | legge | libs/kotaemon/kotaemon/indices/vectorindex.py:170 | self.vector_store.query |
| 4 | LanceDB document store | Retrieval and answer orchestration | Fetch the matching documents | legge | libs/kotaemon/kotaemon/indices/vectorindex.py:182 | self.doc_store.query |
| 5 | Retrieval and answer orchestration | Configured language model | Pass question, history and retrieved evidence to the answering pipeline | chiama | libs/ktem/ktem/reasoning/simple.py:308 | self.answering_pipeline.stream |

### Validate the core package in CI

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Build and test automation, Document indexing |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | Run CI on a repository event |

**Effects**

| node | what |
| --- | --- |
| Build and test automation | Core test result produced |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Build and test automation | Synchronize the workspace from its lock | attiva | .github/workflows/unit-test.yaml:93 | uv sync --frozen --no-cache |
| 2 | Build and test automation | Document indexing | Run the core library test suite | chiama | .github/workflows/unit-test.yaml:114 | pytest |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | no |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| python-project | . | pyproject.toml |
| python-project | libs/kotaemon | libs/kotaemon/pyproject.toml |
| python-project | libs/ktem | libs/ktem/pyproject.toml |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| kotaemon-app | module | app | web | yes | . | uv | pyproject.toml | uv.lock | python | python, uv, setuptools | Root app whose app.py launches the kotaemon Gradio document-chat web UI built from the ktem package. |
| kotaemon | module | app | web | yes | libs/kotaemon | uv | libs/kotaemon/pyproject.toml | uv.lock | python | python, uv, setuptools | Core RAG library of LLM, embedding, retrieval, indexing and agent components, with a kotaemon console script for prompt-engineering utilities. |
| ktem | module | library |  | no | libs/ktem | uv | libs/ktem/pyproject.toml | uv.lock | python | python, uv, setuptools, gradio, sqlalchemy | Gradio application package (pages, indices, reasoning pipelines, SQL storage) that the root app instantiates and launches. |

## 7. Edges between modules

| kind | from | to | at | via |
| --- | --- | --- | --- | --- |
| dependency | kotaemon-app | kotaemon | pyproject.toml:21 | uv-workspace-dependency |
| dependency | kotaemon-app | ktem | pyproject.toml:22 | uv-workspace-dependency |
| dependency | ktem | kotaemon | libs/ktem/ktem/reasoning/simple.py:34 | imports |

## 8. External services and projects

| name | type | used_by | registry |
| --- | --- | --- | --- |
| Configured language model | servizio o API | libs/ktem/ktem/reasoning/simple.py:308 |  |
| Github Actions | servizio o API | .github/workflows/unit-test.yaml:1, .github/workflows/build-push-docker.yaml:18 | github.actions |

## 9. Entry points

### main

| module | at | symbol |
| --- | --- | --- |
| kotaemon-app | app.py:18 |  |
| kotaemon | libs/kotaemon/kotaemon/cli.py:20 | libs/kotaemon/kotaemon/cli.py::main |

### page

| name | module | at |
| --- | --- | --- |
| Chat | ktem | libs/ktem/ktem/main.py:61 |
| Files | ktem | libs/ktem/ktem/main.py:79 |

### test

| module | at |
| --- | --- |
| kotaemon | libs/kotaemon/tests/test_indexing_retrieval.py |

## 10. Routes and their callers

None.

## 11. Calls to external services

| kind | to | caller | operation |
| --- | --- | --- | --- |
| configured pipeline | Configured language model | libs/ktem/ktem/reasoning/simple.py:308 | Stream an answer using retrieved evidence |

## 12. Stores

| store | kind | declared_in | reads | writes |
| --- | --- | --- | --- | --- |
| sqlite | sqlite | flowsettings.py:85 | libs/ktem/ktem/db/engine.py:4 |  |
| docstore | LanceDB | flowsettings.py:95 | libs/kotaemon/kotaemon/indices/vectorindex.py:182 | libs/kotaemon/kotaemon/indices/vectorindex.py:82 |
| vectorstore | Chroma | flowsettings.py:100 | libs/kotaemon/kotaemon/indices/vectorindex.py:170 | libs/kotaemon/kotaemon/indices/vectorindex.py:90 |

## 13. Configuration

| name | at |
| --- | --- |
| Gradio launch and temporary path | app.py:18 |
| Docker server port | launch.sh:7 |
| SQLite, LanceDB and Chroma local defaults | flowsettings.py:85 |
| uv workspace members | pyproject.toml:41 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | in_daodan | whole_system | needs | note | before | surface | also_in | port | port_in | launcher | runner | env | scope | evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares |  |  | . | uv, sync, --python, 3.10 | project | dichiarato | README.md:157 | uv sync --python 3.10 | Create and synchronize the native Python workspace. | not measured | yes | `{"tools": [{"name": "Python 3.10 or later", "at": "README.md:93"}, {"name": "uv for recommended workspace install", "at": "README.md:154"}]}` | For the documented next command activate .venv in the current shell. |  |  |  |  |  |  |  |  |  |  |
| prepares |  |  | . | conda, create, -n, kotaemon, python=3.10 | project | dichiarato | README.md:164 | conda create -n kotaemon python=3.10 | Create the optional Conda environment for the editable pip installation. | not measured | yes | `{"tools": [{"name": "Conda", "at": "README.md:161"}]}` | Activate the environment in the current shell before the documented editable installs. |  |  |  |  |  |  |  |  |  |  |
| prepares | kotaemon |  | . | pip, install, -e, libs/kotaemon[all] | project | dichiarato | README.md:167 | pip install -e "libs/kotaemon[all]" | Install the core library and its all extra into the active environment. | not measured |  |  | Conda activation and pip installation must run in the same shell. | `[{"root": ".", "argv": ["conda", "create", "-n", "kotaemon", "python=3.10"], "declared_in": "README.md:164"}, {"root": ".", "argv": ["conda", "activate", "kotaemon"], "declared_in": "README.md:165", "shell": true}]` |  |  |  |  |  |  |  |  |  |
| prepares | ktem |  | . | pip, install, -e, libs/ktem | project | dichiarato | README.md:168 | pip install -e "libs/ktem" | Install the Gradio application package in the active environment. | not measured |  |  | Conda activation and pip installation must run in the same shell. | `[{"root": ".", "argv": ["conda", "create", "-n", "kotaemon", "python=3.10"], "declared_in": "README.md:164"}, {"root": ".", "argv": ["conda", "activate", "kotaemon"], "declared_in": "README.md:165", "shell": true}, {"root": ".", "argv": ["pip", "install", "-e", "libs/kotaemon[all]"], "declared_in": "README.md:167"}]` |  |  |  |  |  |  |  |  |  |
| prepares |  |  | . | uv, sync, --frozen, --no-cache | ci | dichiarato | .github/workflows/unit-test.yaml:93 | uv sync --frozen --no-cache | Install the pinned workspace dependencies for the Python 3.10 and 3.11 CI tests. | not measured | yes | `{"tools": [{"name": "uv and matrix Python", "at": ".github/workflows/unit-test.yaml:59"}]}` |  |  |  |  |  |  |  |  |  |  |  |
| starts | kotaemon-app | Kotaemon web app | . | python, app.py | project | dichiarato | README.md:182 | python app.py | Launch the Gradio server and open the UI in a browser. | not measured |  | `{"tools": [{"name": "Python 3.10 or later", "at": "README.md:93"}, {"name": "uv for recommended workspace install", "at": "README.md:154"}], "files": [{"name": "Local .env based on the documented template for first-run settings", "at": "README.md:171"}]}` | Run activation and python in the same shell. The documented Conda install path is an alternative. | `[{"root": ".", "argv": ["uv", "sync", "--python", "3.10"], "declared_in": "README.md:157"}, {"root": ".", "argv": ["source", ".venv/bin/activate"], "declared_in": "README.md:158", "shell": true}]` | web | launch.sh:21 |  |  |  |  |  |  |  |
| starts | kotaemon-app | Kotaemon web app | . | docker, run, -e, GRADIO_SERVER_NAME=0.0.0.0, -e, GRADIO_SERVER_PORT=7860, -v, ./ktem_app_data:/app/ktem_app_data, -p, 7860:7860, -it, --rm, ghcr.io/cinnamon/kotaemon:main-full | project | dichiarato | README.md:104 | docker run | Launch the published full Docker image and persist application data in the mounted directory. | not measured |  | `{"tools": [{"name": "Docker", "at": "README.md:94"}]}` | The main-full tag tracks the upstream branch. |  | web |  | 7860 | README.md:106 |  |  |  |  |  |
| starts | kotaemon-app | Kotaemon web app | . | docker, run, -e, GRADIO_SERVER_NAME=0.0.0.0, -e, GRADIO_SERVER_PORT=7860, -v, ./ktem_app_data:/app/ktem_app_data, -p, 7860:7860, -it, --rm, --platform, linux/arm64, ghcr.io/cinnamon/kotaemon:main-lite | project | dichiarato | README.md:130 | docker run | Launch the published lite Docker image for linux/arm64. | not measured |  | `{"tools": [{"name": "Docker", "at": "README.md:94"}]}` | The main-lite tag tracks the upstream branch. |  | web |  | 7860 | README.md:132 |  |  |  |  |  |
| builds |  | Kotaemon web app | . |  | ci | dichiarato | .github/workflows/build-push-docker.yaml:95 | docker/build-push-action@v6 | Build lite, full and Ollama container variants for amd64 and arm64. | not measured | yes | `{"tools": [{"name": "Docker Buildx", "at": ".github/workflows/build-push-docker.yaml:68"}, {"name": "QEMU for cross-platform builds", "at": ".github/workflows/build-push-docker.yaml:61"}]}` | This CI step also publishes its output when the workflow runs with registry authorization. |  |  |  |  |  | `{"tool": "docker/build-push-action@v6", "workflow": ".github/workflows/build-push-docker.yaml", "target": "${{ matrix.target }}", "platforms": ["linux/amd64", "linux/arm64"], "file": "Dockerfile"}` |  |  |  |  |
| tests | kotaemon |  | libs/kotaemon | pytest | ci | dichiarato | .github/workflows/unit-test.yaml:114 | pytest | Run the core pytest suite from libs/kotaemon using the workspace's activated environment. | not measured |  | `{"tools": [{"name": "Poppler utilities and development headers, Tesseract", "at": ".github/workflows/unit-test.yaml:107"}]}` |  | `[{"root": ".", "argv": ["uv", "sync", "--frozen", "--no-cache"], "declared_in": ".github/workflows/unit-test.yaml:93"}]` |  | .github/workflows/unit-test.yaml:111, .github/workflows/unit-test.yaml:113 |  |  |  | pytest | `{"THEFLOW_TEMP_PATH": "./tmp"}` | unit |  |
| starts | kotaemon |  | . | kotaemon, promptui, run, <path/to/config/file.yml> | project | dichiarato | docs/development/utilities.md:141 | $ kotaemon promptui run | Runs the package's kotaemon console script to spin up the Gradio prompt-engineering UI for an exported pipeline config. | not measured |  |  |  |  | web |  | 7860 | libs/kotaemon/kotaemon/cli.py:119 |  |  |  |  |  |
| tests | ktem |  | libs/ktem | pytest | convention | dichiarato | pyproject.toml:50 | "pytest", | Runs the pytest tests in ktem_tests of the ktem package. | not measured |  |  |  |  |  |  |  |  |  | pytest |  | unit | libs/ktem/ktem_tests/test_conversation.py:51 |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | required | read_in | default_in | units | used_for |
| --- | --- | --- | --- | --- | --- | --- | --- |
| THEFLOW_TEMP_PATH | Test temporary path used by the CI workflow. | no | no | .github/workflows/unit-test.yaml:114 | .github/workflows/unit-test.yaml:10 | kotaemon | tests |
| GRADIO_SERVER_NAME | Gradio server bind address, set explicitly in the Docker examples. | no | no | launch.sh:3 | launch.sh:4 | kotaemon-app | starts |
| GRADIO_SERVER_PORT | Gradio server port used by Docker; documented as 7860. | no | no | launch.sh:6 | launch.sh:7 | kotaemon-app | starts |
| GRADIO_TEMP_DIR | Directory made available for Gradio temporary files. | no | no | app.py:7 | app.py:10 | kotaemon-app | starts |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Production account and provider configuration | This case covers conventional local setup and configurable retrieval/model interfaces. Optional SSO and hosted vendor setup are outside these flows. |
| Optional indexing and deployment variants | Graph retrieval, remote search, optional OCR and SSO are enabled or configured separately. The map shows the default local store topology. |

### Of the graph

| what | why |
| --- | --- |
| Gradio-generated API and optional SSO | The ordinary app has Gradio components, not handwritten endpoint declarations. Optional standalone wrappers contain separate auth routes. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| kotaemon-app | No standalone debugger configuration is declared. | The README describes Python and Docker startup. CI invokes pytest for the core package. | no_debug |
|  | Optional external model and SSO accounts are configured separately. | The native launch may start before providers are configured. The command inventory represents the documented default web startup. | outside_repository |
| kotaemon-app | Root app has no tests of its own | No test file at the root beside app.py; CI runs pytest only in libs/kotaemon. | no_tests |
