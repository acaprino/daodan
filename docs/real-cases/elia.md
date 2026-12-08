# Elia (`elia`)

Written by `python tests/references/case_pages.py` from the references in `examples/elia/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/darrenburns/elia |
| commit | 3236532d20370317819d7023b832e9064c0e6eb0 |
| licence | Apache-2.0 |
| why | Elia is a single-package Python Textual terminal chat client for large language models (OpenAI, Anthropic, Gemini and any LiteLLM provider) that keeps conversations in a local SQLite database; the case proves a TUI with no tests and no CI, a uv path source outside the repository, a stale lockfile and LLM providers reached only through a library. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 31 |
| flows | 16 |
| flow steps | 73 |
| modules | 1 |
| entry points | 30 |
| routes joined to callers | 0 |
| external calls | 8 |
| stores | 6 |
| declared commands | 6 |
| proposed commands | 2 |
| environment variables | 6 |
| of which secret | 3 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode | where |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Elia | altro |  |  |  | Keyboard-centric terminal chat client for large language models that keeps conversations in a local SQLite database. | . | `[{"at": "pyproject.toml:4", "has": "A powerful terminal user interface for interacting with large language models."}, {"at": "pyproject.toml:26", "has": "elia = \"elia_chat.__main__:cli\""}]` |  |  |  |  |  |  |
| Command line | applicazione |  | Elia | Terminal | The elia Click command group: the default command launches the chat app (full screen or inline, optionally with a prompt and a model), reset wipes the database and import loads a ChatGPT export. | elia_chat/__main__.py | `[{"at": "elia_chat/__main__.py:43", "has": "@click.group(cls=DefaultGroup, default=\"default\", default_if_no_args=True)"}, {"at": "elia_chat/__main__.py:107", "has": "@cli.command(\"import\")"}]` |  |  |  |  |  |  |
| ChatGPT import | funzionalità |  | Command line |  | Reads a ChatGPT conversations.json export and writes its chats and messages into the chat database, with a live progress counter. | elia_chat/database/import_chatgpt.py | `[{"at": "elia_chat/database/import_chatgpt.py:13", "has": "async def import_chatgpt_data(file: Path) -> None:"}]` |  |  |  |  |  |  |
| Config file | filesystem |  | Command line |  | config.toml in the XDG config folder (elia/config.toml): default model, system prompt, theme, code theme and extra models; created empty when missing. | elia_chat/locations.py::config_file, elia_chat/locations.py::config_directory | `[{"at": "elia_chat/locations.py:23", "has": "return config_directory() / \"config.toml\""}, {"at": "elia_chat/__main__.py:33", "has": "tomllib.loads(config.read_text())"}]` |  |  |  |  |  |  |
| Chat TUI | applicazione |  | Elia | Terminal | The Textual application: home screen with the chat list, chat screen streaming model replies, options, details, rename and help modals, themes and the built-in model catalogue. | elia_chat/app.py, elia_chat/screens, elia_chat/widgets, elia_chat/themes.py, elia_chat/elia.scss, elia_chat/models.py, elia_chat/config.py, elia_chat/runtime_config.py, elia_chat/constants.py, elia_chat/time_display.py, elia_chat/launch_args.py, elia_chat/locations.py, elia_chat/chats_manager.py, elia_chat/database/converters.py | `[{"at": "elia_chat/app.py:28", "has": "class Elia(App[None]):"}, {"at": "elia_chat/app.py:30", "has": "CSS_PATH = Path(__file__).parent / \"elia.scss\""}]` |  |  |  |  |  |  |
| Home | schermata |  | Chat TUI | Terminal | First screen: header with the selected model, prompt for a new chat, list of saved chats with archive, and a welcome panel when the list is empty. | elia_chat/screens/home_screen.py, elia_chat/widgets/chat_list.py, elia_chat/widgets/app_header.py, elia_chat/widgets/welcome.py, elia_chat/widgets/prompt_input.py | `[{"at": "elia_chat/screens/home_screen.py:27", "has": "class HomeScreen(Screen[None]):"}, {"at": "elia_chat/widgets/welcome.py:25", "has": "BORDER_TITLE = \"Welcome to Elia!\""}]` |  |  |  |  |  |  |
| Chat screen | schermata |  | Chat TUI | Terminal | One conversation: header with title and model, message boxes with selection and copy, prompt input, and the worker that streams the model's reply. | elia_chat/screens/chat_screen.py, elia_chat/widgets/chat.py, elia_chat/widgets/chatbox.py, elia_chat/widgets/chat_header.py, elia_chat/widgets/agent_is_typing.py | `[{"at": "elia_chat/screens/chat_screen.py:13", "has": "class ChatScreen(Screen[None]):"}, {"at": "elia_chat/widgets/chat.py:157", "has": "async def stream_agent_response(self) -> None:"}]` |  |  |  |  |  |  |
| Session Options | schermata |  | Chat TUI | Terminal | Modal to pick the model and edit the system message for the session, showing where the database, config file and themes folder are. | elia_chat/widgets/chat_options.py | `[{"at": "elia_chat/widgets/chat_options.py:66", "has": "vs.border_title = \"Session Options\""}]` |  |  |  |  |  |  |
| Chat details | schermata |  | Chat TUI | Terminal | Read-only modal with the chat's system prompt, identifier, model information and timestamps. | elia_chat/screens/chat_details.py | `[{"at": "elia_chat/screens/chat_details.py:39", "has": "vs.border_title = \"Chat details\""}]` |  |  |  |  |  |  |
| Rename chat | schermata |  | Chat TUI | Terminal | Modal with one input that returns the new title of the chat. | elia_chat/screens/rename_chat_screen.py | `[{"at": "elia_chat/screens/rename_chat_screen.py:17", "has": "Input(placeholder=\"Enter a title...\")"}]` |  |  |  |  |  |  |
| Help | schermata |  | Chat TUI | Terminal | Modal with the help text: quitting, required API key variables, config and database location, and key bindings. | elia_chat/screens/help_screen.py | `[{"at": "elia_chat/screens/help_screen.py:153", "has": "vertical.border_title = \"Elia Help\""}]` |  |  |  |  |  |  |
| Chat persistence | funzionalità |  | Chat TUI |  | Static access layer that lists, loads, creates, renames and archives chats and appends messages, converting between database rows and the app's chat objects. | elia_chat/chats_manager.py, elia_chat/database/converters.py | `[{"at": "elia_chat/chats_manager.py:20", "has": "class ChatsManager:"}]` |  |  |  |  |  |  |
| Themes directory | filesystem |  | Chat TUI |  | The themes folder under the XDG data folder (elia/themes), whose .yaml or .yml files add user colour themes at start. | elia_chat/locations.py::theme_directory, elia_chat/themes.py::load_user_themes | `[{"at": "elia_chat/locations.py:28", "has": "theme_dir = data_directory() / \"themes\""}, {"at": "elia_chat/themes.py:43", "has": "for path in theme_directory().iterdir():"}]` |  |  |  |  |  |  |
| Chat database | database |  | Elia | SQLite | elia.sqlite in the XDG data folder, opened through an async SQLAlchemy engine; tables created by SQLModel.metadata.create_all, no migrations. | elia_chat/database/database.py, elia_chat/database/models.py | `[{"at": "elia_chat/database/database.py:10", "has": "sqlite_file_name = data_directory() / \"elia.sqlite\""}, {"at": "elia_chat/database/database.py:18", "has": "SQLModel.metadata.create_all"}]` | elia_chat/database/database.py:11 |  |  |  |  |  |
| Chat | entità |  | Chat database | Chat database | A conversation: model, title, start time and archived flag. | elia_chat/database/models.py::ChatDao, store:elia.sqlite/chat | `[{"at": "elia_chat/database/models.py:52", "has": "__tablename__ = \"chat\""}]` |  |  |  |  |  |  |
| Message | entità |  | Chat database | Chat database | One message of a chat: role, content, timestamp, model, metadata and an optional parent message. | elia_chat/database/models.py::MessageDao, store:elia.sqlite/message | `[{"at": "elia_chat/database/models.py:24", "has": "__tablename__ = \"message\""}]` |  |  |  |  |  |  |
| Saved system prompt | entità |  | Chat database | Chat database | Table of titled system prompts, created with the schema but never read or written by the code at this commit. | elia_chat/database/models.py::SystemPromptsDao, store:elia.sqlite/system_prompt | `[{"at": "elia_chat/database/models.py:13", "has": "__tablename__ = \"system_prompt\""}]` |  |  |  |  |  |  |
| Build and tooling configuration | altro |  | Elia |  | Hatchling build of the elia_chat wheel, uv project settings and lockfile, the Python version pin, pre-commit hooks and the editor settings. | pyproject.toml, uv.lock, .pre-commit-config.yaml, .python-version, .vscode/settings.json | `[{"at": "pyproject.toml:30", "has": "build-backend = \"hatchling.build\""}, {"at": ".pre-commit-config.yaml:3", "has": "repos:"}]` |  |  |  |  |  |  |
| User | attore | external |  |  | Person chatting with language models from a terminal. |  | `[{"at": "elia_chat/__main__.py:45", "has": "Interact with large language models using your terminal."}]` | elia_chat/__main__.py:63, elia_chat/screens/home_screen.py:95 |  |  |  |  |  |
| Developer | attore | external |  |  | Maintainer who builds the package and runs the pre-commit hooks. |  | `[{"at": "pyproject.toml:34", "has": "dev-dependencies = ["}]` | pyproject.toml:34, .pre-commit-config.yaml:3 |  |  |  |  |  |
| Terminal | dispositivo | external |  |  | Terminal emulator hosting the Textual screens, full screen or inline under the prompt. |  | `[{"at": "elia_chat/__main__.py:74", "has": "app.run(inline=inline)"}]` | pyproject.toml:4, elia_chat/app.py:28 |  |  |  |  |  |
| SQLite | database | external |  |  | SQLite engine that stores elia.sqlite. |  | `[{"at": "elia_chat/database/database.py:11", "has": "sqlite+aiosqlite:///"}]` | elia_chat/database/database.py:11, pyproject.toml:14 | sqlite | provider | embedded database engine holding the chat history | in-process aiosqlite driver behind an async SQLAlchemy engine |  |
| Openai | servizio o API | external |  |  | OpenAI API serving the built-in GPT models, the default model of Elia. |  | `[{"at": "elia_chat/config.py:48", "has": "def get_builtin_openai_models()"}, {"at": "elia_chat/config.py:159", "has": "default_model: str = Field(default=\"elia-gpt-4o\")"}]` | elia_chat/config.py:48, elia_chat/widgets/chat.py:173 | openai | provider | chat completion models (GPT-3.5 Turbo, GPT-4o, GPT-4 Turbo) | streaming chat completions through litellm, key from OPENAI_API_KEY or the model's api_key |  |
| Anthropic | servizio o API | external |  |  | Anthropic API serving the built-in Claude models. |  | `[{"at": "elia_chat/config.py:80", "has": "def get_builtin_anthropic_models()"}]` | elia_chat/config.py:80, elia_chat/widgets/chat.py:173 | anthropic | provider | chat completion models (Claude 3 and 3.5) | streaming chat completions through litellm, key from ANTHROPIC_API_KEY or the model's api_key |  |
| Gemini AI | servizio o API | external |  |  | Google Gemini API serving the built-in Gemini models. |  | `[{"at": "elia_chat/config.py:124", "has": "elia-gemini/gemini-1.5-pro-latest"}]` | elia_chat/config.py:121, elia_chat/widgets/chat.py:173 | geminiai | provider | chat completion models (Gemini 1.5 Pro and Flash) | streaming chat completions through litellm with gemini/ model names |  |
| Configured model providers | servizio o API | external |  |  | Any other provider LiteLLM supports, reached with the settings of a [[models]] entry of the config file. |  | `[{"at": "elia_chat/config.py:24", "has": "api_base: AnyHttpUrl \| None = None"}]` | elia_chat/config.py:24, elia_chat/widgets/chat.py:180 |  | provider | models the user adds in config.toml (a local Ollama or LocalAI server, Groq, any LiteLLM provider) | streaming chat completions through litellm with the model's api_base, api_key and organization |  |
| System clipboard | altro | external |  |  | Operating system clipboard that receives a message or the selected text. |  | `[{"at": "elia_chat/widgets/chatbox.py:149", "has": "pyperclip.copy(text_to_copy)"}]` | elia_chat/widgets/chatbox.py:149 |  | provider | destination of copied messages | pyperclip copy calls |  |
| ChatGPT export file | filesystem | external |  |  | conversations.json exported from the ChatGPT interface, given as the argument of elia import. |  | `[{"at": "elia_chat/__main__.py:116", "has": "Import ChatGPT Conversations"}]` | elia_chat/__main__.py:110, elia_chat/database/import_chatgpt.py:16 |  |  |  |  |  |
| PyPI | servizio o API | external |  |  | Python Package Index from which every locked dependency except Textual is resolved. |  | `[{"at": "uv.lock:93", "has": "registry = \"https://pypi.org/simple\""}]` | uv.lock:93 |  | provider | package index of the locked dependencies | uv resolution recorded in uv.lock |  |
| GitHub | servizio o API | external |  |  | GitHub repositories pre-commit/pre-commit-hooks and pre-commit/pygrep-hooks. |  | `[{"at": ".pre-commit-config.yaml:4", "has": "https://github.com/pre-commit/pre-commit-hooks"}]` | .pre-commit-config.yaml:4, .pre-commit-config.yaml:20 | github | provider | host of the pre-commit hook repositories | pre-commit clones hook repositories at pinned revisions |  |
| Local Textual checkout | altro | unseen |  |  | Editable Textual source the uv project installs in place of the PyPI release. |  | `[{"at": "pyproject.toml:44", "has": "textual = { path = \"../textual\", editable = true }"}]` |  |  |  |  |  | ../textual, a sibling folder of the checkout named by [tool.uv.sources] |

## 4. Flows

### Application launch

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Command line, Config file, Chat database, Chat TUI, Themes directory, Home |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | User | elia |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Home | home screen shown with the chosen theme and model |
| cambio di stato | Chat database | database file and tables created on first launch |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Command line | elia command with optional prompt, model and inline flag | attiva | elia_chat/__main__.py:63 | def default(prompt |
| 2 | Command line | Chat database | tables created when the database file is missing | scrive | elia_chat/__main__.py:27 | asyncio.run(create_database()) |
| 3 | Config file | Command line | default model, system prompt, theme and extra models | legge | elia_chat/__main__.py:33 | tomllib.loads(config.read_text()) |
| 4 | Command line | Config file | empty config file when missing | scrive | elia_chat/__main__.py:37 | config.touch() |
| 5 | Command line | Chat TUI | launch configuration and startup prompt | attiva | elia_chat/__main__.py:73 | app = Elia(LaunchConfig(**launch_config) |
| 6 | Themes directory | Chat TUI | user colour themes | legge | elia_chat/app.py:40 | load_user_themes() |
| 7 | Chat TUI | Home | runtime configuration signal | attiva | elia_chat/app.py:75 | push_screen(HomeScreen( |

### Chat list

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Home, Chat persistence, Chat, Message |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Home | home screen mounted or resumed |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Home | list of saved chats |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Home | Chat persistence | request for the saved chats | chiama | elia_chat/widgets/chat_list.py:140 | ChatsManager.all_chats() |
| 2 | Chat | Chat persistence | non-archived chats ordered by their latest message | legge | elia_chat/chats_manager.py:23 | ChatDao.all() |
| 3 | Message | Chat persistence | messages of each chat | legge | elia_chat/database/models.py:80 | selectinload(ChatDao.messages) |
| 4 | Chat persistence | Home | chats with titles, previews and times | legge | elia_chat/widgets/chat_list.py:140 | all_chats = await ChatsManager.all_chats() |

### New chat from the home prompt

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Home, Chat persistence, Chat, Message, Chat screen |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | message submitted in the home prompt |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Chat | chat stored |
| cambio di stato | Message | first messages stored |
| valore mostrato | Chat screen | chat opened, waiting for the first reply |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Home | first message, sent with ctrl+j or alt+enter | attiva | elia_chat/screens/home_screen.py:95 | async def create_new_chat |
| 2 | Home | Chat persistence | new chat with the system prompt and the first user message | chiama | elia_chat/screens/home_screen.py:97 | self.elia.launch_chat( |
| 3 | Chat persistence | Chat | chat row with model and start time | scrive | elia_chat/chats_manager.py:75 | session.add(chat) |
| 4 | Chat persistence | Message | system message and first user message | scrive | elia_chat/chats_manager.py:89 | awaitable_attrs.messages).append(new_message) |
| 5 | Home | Chat screen | the new chat | attiva | elia_chat/app.py:112 | push_screen(ChatScreen(chat)) |

### New chat from the command line

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Command line, Chat TUI, Chat persistence, Chat, Message, Chat screen |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | User | elia "prompt" or elia -i "prompt" |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Chat | chat stored |
| cambio di stato | Message | first messages stored |
| valore mostrato | Chat screen | chat opened, full screen or inline |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Command line | prompt words, optional -m model and -i inline flag | attiva | elia_chat/__main__.py:65 | joined_prompt = " ".join(prompt) |
| 2 | Command line | Chat TUI | startup prompt | attiva | elia_chat/__main__.py:73 | startup_prompt=joined_prompt |
| 3 | Chat TUI | Chat persistence | new chat with the system prompt and the startup prompt | chiama | elia_chat/app.py:111 | ChatsManager.create_chat(chat_data=chat) |
| 4 | Chat persistence | Chat | chat row with model and start time | scrive | elia_chat/chats_manager.py:75 | session.add(chat) |
| 5 | Chat persistence | Message | system message and startup prompt | scrive | elia_chat/chats_manager.py:89 | awaitable_attrs.messages).append(new_message) |
| 6 | Chat TUI | Chat screen | the new chat | attiva | elia_chat/app.py:112 | push_screen(ChatScreen(chat)) |

### Model reply

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Chat screen, Chat persistence, Message, Openai, Anthropic, Gemini AI, Configured model providers |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | message submitted in the chat prompt, or a chat opened whose last message has no reply |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Chat screen | reply streamed into the conversation |
| cambio di stato | Message | user message and assistant reply stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Chat screen | message submitted in the chat prompt | attiva | elia_chat/widgets/chat.py:274 | async def user_chat_message_submitted |
| 2 | Chat screen | Chat persistence | user message | chiama | elia_chat/widgets/chat.py:148 | ChatsManager.add_message_to_chat( |
| 3 | Chat persistence | Message | message row | scrive | elia_chat/chats_manager.py:111 | append(message_dao) |
| 4 | Chat screen | Openai | trimmed conversation, model name and temperature | chiama | elia_chat/widgets/chat.py:173 | await acompletion( |
| 5 | Chat screen | Anthropic | trimmed conversation, model name and temperature | chiama | elia_chat/widgets/chat.py:173 | await acompletion( |
| 6 | Chat screen | Gemini AI | trimmed conversation, model name and temperature | chiama | elia_chat/widgets/chat.py:173 | await acompletion( |
| 7 | Chat screen | Configured model providers | trimmed conversation with the model's api_base and api_key | chiama | elia_chat/widgets/chat.py:180 | api_base=model.api_base.unicode_string() |
| 8 | Openai | Chat screen | streamed reply chunks | trasferisce | elia_chat/widgets/chat.py:213 | async for chunk in response: |
| 9 | Anthropic | Chat screen | streamed reply chunks | trasferisce | elia_chat/widgets/chat.py:213 | async for chunk in response: |
| 10 | Gemini AI | Chat screen | streamed reply chunks | trasferisce | elia_chat/widgets/chat.py:213 | async for chunk in response: |
| 11 | Configured model providers | Chat screen | streamed reply chunks | trasferisce | elia_chat/widgets/chat.py:213 | async for chunk in response: |
| 12 | Chat screen | Chat persistence | complete assistant reply | chiama | elia_chat/screens/chat_screen.py:64 | add_message_to_chat( |

### Saved chat opening

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Home, Chat persistence, Chat, Message, Chat screen |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | enter or click on a chat of the list |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Chat screen | conversation shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Home | chat selected in the list | attiva | elia_chat/widgets/chat_list.py:99 | async def post_chat_opened |
| 2 | Home | Chat persistence | chat id | chiama | elia_chat/screens/home_screen.py:87 | get_chat(chat_id) |
| 3 | Chat | Chat persistence | chat row | legge | elia_chat/chats_manager.py:28 | ChatDao.from_id(chat_id) |
| 4 | Message | Chat persistence | messages of the chat | legge | elia_chat/database/models.py:91 | selectinload(ChatDao.messages) |
| 5 | Chat persistence | Home | chat with its messages | legge | elia_chat/screens/home_screen.py:87 | chat = await self.chats_manager.get_chat(chat_id) |
| 6 | Home | Chat screen | the saved chat | attiva | elia_chat/screens/home_screen.py:88 | push_screen(ChatScreen(chat)) |

### Chat rename

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Chat screen, Rename chat, Chat persistence, Chat |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | ctrl+r in a chat |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Chat | chat title updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Chat screen | ctrl+r or a click on the title | attiva | elia_chat/widgets/chat.py:42 | Binding("ctrl+r", "rename" |
| 2 | Chat screen | Rename chat | rename request | attiva | elia_chat/widgets/chat_header.py:49 | push_screen(RenameChat(), callback=self.request_chat_rename) |
| 3 | Rename chat | Chat screen | new title | trasferisce | elia_chat/screens/rename_chat_screen.py:25 | self.dismiss(event.value) |
| 4 | Chat screen | Chat persistence | chat id and new title | chiama | elia_chat/widgets/chat.py:297 | ChatsManager.rename_chat(event.chat_id, event.new_title) |
| 5 | Chat persistence | Chat | new title | scrive | elia_chat/database/models.py:100 | chat.title = new_title |

### Chat archiving

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Home, Chat persistence, Chat |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | key a in the chat list |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Chat | chat archived: hidden from the list and kept in the database |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Home | a on the highlighted chat | attiva | elia_chat/widgets/chat_list.py:70 | "archive_chat" |
| 2 | Home | Chat persistence | chat id | chiama | elia_chat/widgets/chat_list.py:152 | ChatsManager.archive_chat(chat_id) |
| 3 | Chat persistence | Chat | archived flag | scrive | elia_chat/chats_manager.py:101 | chat_dao.archived = True |

### Model and system prompt choice

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Home, Session Options, Chat TUI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | ctrl+o on the home screen |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Home | header shows the selected model; new chats in this session use it and the edited system message |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Home | o or ctrl+o, or a click on the model name | attiva | elia_chat/screens/home_screen.py:47 | "o,ctrl+o" |
| 2 | Home | Session Options | options request | attiva | elia_chat/screens/home_screen.py:111 | await self.app.push_screen( |
| 3 | Session Options | Chat TUI | selected model and system message | chiama | elia_chat/widgets/chat_options.py:118 | self.elia.runtime_config = self.elia.runtime_config.model_copy( |
| 4 | Chat TUI | Home | updated runtime configuration | chiama | elia_chat/app.py:72 | self.runtime_config_signal.publish(self.runtime_config) |

### Chat details view

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Chat screen, Chat details |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | f2 in a chat |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Chat details | system prompt, model and timestamps of the chat |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Chat screen | f2 | attiva | elia_chat/widgets/chat.py:58 | Binding(key="f2", action="details" |
| 2 | Chat screen | Chat details | chat data | attiva | elia_chat/widgets/chat.py:330 | push_screen(ChatDetails(self.chat_data)) |

### Help view

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Chat TUI, Help |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | f1 or ? |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Help | help text |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Chat TUI | f1 or ? | attiva | elia_chat/app.py:33 | Binding("f1,?", "help", "Help") |
| 2 | Chat TUI | Help | help request | attiva | elia_chat/app.py:118 | push_screen(HelpScreen()) |

### Message copy

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Chat screen, System clipboard |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | User | y or c on a message |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | System clipboard | text copied |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Chat screen | y or c on a focused message | attiva | elia_chat/widgets/chatbox.py:224 | key="y,c" |
| 2 | Chat screen | System clipboard | message text or the selected part | scrive | elia_chat/widgets/chatbox.py:149 | pyperclip.copy(text_to_copy) |

### ChatGPT conversation import

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, dati |
| nodes | User, Command line, ChatGPT import, ChatGPT export file, Chat, Message |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | User | elia import path/to/conversations.json |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Chat | imported chats |
| cambio di stato | Message | imported messages |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Command line | elia import with the path of the export | attiva | elia_chat/__main__.py:107 | @cli.command("import") |
| 2 | Command line | ChatGPT import | path of the export file | chiama | elia_chat/__main__.py:121 | import_chatgpt_data(file=file) |
| 3 | ChatGPT export file | ChatGPT import | exported conversations with their message mapping | legge | elia_chat/database/import_chatgpt.py:17 | data = json.load(f) |
| 4 | ChatGPT import | Chat | one chat per conversation | scrive | elia_chat/database/import_chatgpt.py:42 | session.add(chat) |
| 5 | ChatGPT import | Message | messages with role, content, time and model slug | scrive | elia_chat/database/import_chatgpt.py:72 | session.add(message) |

### Database reset

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | User, Command line, Chat database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | User | elia reset |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Chat database | all chats and messages deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Command line | elia reset, confirmed | attiva | elia_chat/__main__.py:102 | click.confirm("Delete all chats?", abort=True) |
| 2 | Command line | Chat database | file deleted and empty tables recreated | scrive | elia_chat/__main__.py:103 | sqlite_file_name.unlink(missing_ok=True) |

### Package build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Build and tooling configuration, PyPI, Local Textual checkout, Chat TUI, Command line |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | a wheel build, or uv sync where the sibling ../textual folder exists |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Chat TUI | elia_chat packaged in the wheel |
| cambio di stato | Command line | elia console script installed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Build and tooling configuration | build or sync of the project | attiva | pyproject.toml:30 | build-backend = "hatchling.build" |
| 2 | PyPI | Build and tooling configuration | locked dependency distributions | trasferisce | uv.lock:93 | registry = "https://pypi.org/simple" |
| 3 | Local Textual checkout | Build and tooling configuration | editable Textual source | trasferisce | pyproject.toml:44 | path = "../textual" |
| 4 | Build and tooling configuration | Chat TUI | elia_chat package files in the wheel | usa | pyproject.toml:53 | packages = ["elia_chat"] |
| 5 | Build and tooling configuration | Command line | elia console script | usa | pyproject.toml:26 | elia = "elia_chat.__main__:cli" |

### Pre-commit checks

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Build and tooling configuration, GitHub, Chat TUI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Developer | git commit |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Chat TUI | staged files checked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Build and tooling configuration | git commit with the hooks installed | attiva | .pre-commit-config.yaml:3 | repos: |
| 2 | GitHub | Build and tooling configuration | hook repositories at pinned revisions | trasferisce | .pre-commit-config.yaml:4 | https://github.com/pre-commit/pre-commit-hooks |
| 3 | Build and tooling configuration | Chat TUI | AST, TOML, whitespace, debug-statement and eval checks of the staged files | usa | .pre-commit-config.yaml:8 | check-ast |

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
| python-project | . | pyproject.toml |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| elia_chat | module | app | tui | yes | . | uv | pyproject.toml | uv.lock | python, css, toml, yaml, json, markdown | `[{"tool": "python", "version": ">= 3.11", "declared_in": "pyproject.toml:23"}, {"tool": "python", "version": "3.11", "declared_in": ".python-version:1"}]` | python, textual, click, click-default-group, rich, sqlmodel, sqlalchemy, aiosqlite, sqlite, greenlet, pydantic, litellm, google-generativeai, humanize, xdg-base-dirs, pyperclip, pyyaml, tiktoken, hatchling, uv, black, mypy, pre-commit, textual-dev, pyinstrument | `{"command": "elia", "declared_in": "pyproject.toml:26", "surface": "tui"}` |  | Textual terminal user interface for chatting with large language models, keeping conversations in a local SQLite database. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
|  | servizio o API | elia_chat/config.py:48, pyproject.toml:19 | openai | elia_chat/widgets/chat.py::Chat.stream_agent_response |
|  | servizio o API | elia_chat/config.py:80, pyproject.toml:19 | anthropic | elia_chat/widgets/chat.py::Chat.stream_agent_response |
|  | servizio o API | elia_chat/config.py:121, pyproject.toml:17 | geminiai | elia_chat/widgets/chat.py::Chat.stream_agent_response |
| Configured model providers | servizio o API | elia_chat/config.py:24, elia_chat/config.py:168 |  | elia_chat/widgets/chat.py::Chat.stream_agent_response |
|  | database | pyproject.toml:14, elia_chat/database/database.py:11 | sqlite | elia_chat/database/database.py::create_database, elia_chat/database/database.py::get_session |
| System clipboard | altro | pyproject.toml:18 |  | elia_chat/widgets/chatbox.py::SelectionTextArea.action_copy_to_clipboard, elia_chat/widgets/chatbox.py::Chatbox.action_copy_to_clipboard |
|  | servizio o API | .pre-commit-config.yaml:4, .pre-commit-config.yaml:20, elia_chat/widgets/welcome.py:33 | github | .pre-commit-config.yaml, elia_chat/widgets/welcome.py::Welcome._action_open_repo, elia_chat/widgets/welcome.py::Welcome._action_open_issues |

## 9. Entry points

### main

| name | kind | module | at | handler |
| --- | --- | --- | --- | --- |
| elia | console_script | elia_chat | pyproject.toml:26 | elia_chat/__main__.py::cli |
| python -m elia_chat | module_main | elia_chat | elia_chat/__main__.py:124 | elia_chat/__main__.py::cli |
| python -m elia_chat.app | module_main | elia_chat | elia_chat/app.py:144 | elia_chat/app.py::Elia |
| python -m elia_chat.database.import_chatgpt | module_main | elia_chat | elia_chat/database/import_chatgpt.py:81 | elia_chat/database/import_chatgpt.py::import_chatgpt_data |

### command

| name | module | at | handler |
| --- | --- | --- | --- |
| elia [default] [PROMPT] -m MODEL -i | elia_chat | elia_chat/__main__.py:47 | elia_chat/__main__.py::default |
| elia reset | elia_chat | elia_chat/__main__.py:76 | elia_chat/__main__.py::reset |
| elia import FILE | elia_chat | elia_chat/__main__.py:107 | elia_chat/__main__.py::import_file_to_db |

### screen

| name | module | at | symbol |
| --- | --- | --- | --- |
| Home | elia_chat | elia_chat/screens/home_screen.py:27 | elia_chat/screens/home_screen.py::HomeScreen |
| Chat screen | elia_chat | elia_chat/screens/chat_screen.py:13 | elia_chat/screens/chat_screen.py::ChatScreen |
| Session Options | elia_chat | elia_chat/widgets/chat_options.py:48 | elia_chat/widgets/chat_options.py::OptionsModal |
| Chat details | elia_chat | elia_chat/screens/chat_details.py:16 | elia_chat/screens/chat_details.py::ChatDetails |
| Rename chat | elia_chat | elia_chat/screens/rename_chat_screen.py:9 | elia_chat/screens/rename_chat_screen.py::RenameChat |
| Help | elia_chat | elia_chat/screens/help_screen.py:8 | elia_chat/screens/help_screen.py::HelpScreen |

### action

| module | label | in | at | handler |
| --- | --- | --- | --- | --- |
| elia_chat | Send message (ctrl+j, alt+enter) | elia_chat/screens/home_screen.py | elia_chat/screens/home_screen.py:39 | elia_chat/screens/home_screen.py::HomeScreen.action_send_message |
| elia_chat | Options (o, ctrl+o) | elia_chat/screens/home_screen.py | elia_chat/screens/home_screen.py:48 | elia_chat/screens/home_screen.py::HomeScreen.action_options |
| elia_chat | New chat from the home prompt | elia_chat/screens/home_screen.py | elia_chat/screens/home_screen.py:94 | elia_chat/screens/home_screen.py::HomeScreen.create_new_chat |
| elia_chat | Open chat | elia_chat/widgets/chat_list.py | elia_chat/widgets/chat_list.py:98 | elia_chat/widgets/chat_list.py::ChatList.post_chat_opened |
| elia_chat | Archive chat (a) | elia_chat/widgets/chat_list.py | elia_chat/widgets/chat_list.py:70 | elia_chat/widgets/chat_list.py::ChatList.action_archive_chat |
| elia_chat | Send message in a chat | elia_chat/widgets/chat.py | elia_chat/widgets/chat.py:273 | elia_chat/widgets/chat.py::Chat.user_chat_message_submitted |
| elia_chat | Rename (ctrl+r) | elia_chat/widgets/chat.py | elia_chat/widgets/chat.py:42 | elia_chat/widgets/chat.py::Chat.action_rename |
| elia_chat | Chat info (f2) | elia_chat/widgets/chat.py | elia_chat/widgets/chat.py:58 | elia_chat/widgets/chat.py::Chat.action_details |
| elia_chat | Copy full message (y, c) | elia_chat/widgets/chatbox.py | elia_chat/widgets/chatbox.py:224 | elia_chat/widgets/chatbox.py::Chatbox.action_copy_to_clipboard |
| elia_chat | Help (f1, ?) | elia_chat/app.py | elia_chat/app.py:33 | elia_chat/app.py::Elia.action_help |
| elia_chat | Model and system message changed | elia_chat/widgets/chat_options.py | elia_chat/widgets/chat_options.py:107 | elia_chat/widgets/chat_options.py::OptionsModal.update_state |

### event

| name | kind | module | at | handler |
| --- | --- | --- | --- | --- |
| Elia.on_mount | textual_lifecycle | elia_chat | elia_chat/app.py:74 | elia_chat/app.py::Elia.on_mount |
| HomeScreen ScreenResume | textual_lifecycle | elia_chat | elia_chat/screens/home_screen.py:77 | elia_chat/screens/home_screen.py::HomeScreen.reload_screen |
| Chat.on_mount | textual_lifecycle | elia_chat | elia_chat/widgets/chat.py:100 | elia_chat/widgets/chat.py::Chat.on_mount |
| Chat.AgentResponseComplete | textual_message | elia_chat | elia_chat/screens/chat_screen.py:52 | elia_chat/screens/chat_screen.py::ChatScreen.agent_response_complete |
| TitleStatic.ChatRenamed | textual_message | elia_chat | elia_chat/widgets/chat.py:291 | elia_chat/widgets/chat.py::Chat.handle_chat_rename |
| runtime-config-updated signal | textual_signal | elia_chat | elia_chat/widgets/app_header.py:39 | elia_chat/widgets/app_header.py::AppHeader.on_mount |

## 10. Routes and their callers

None.

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| openai | streaming chat completion through litellm.acompletion for OpenAI models | elia_chat/widgets/chat.py:173 |
| anthropic | streaming chat completion through litellm.acompletion for Claude models | elia_chat/widgets/chat.py:173 |
| geminiai | streaming chat completion through litellm.acompletion for gemini/ models | elia_chat/widgets/chat.py:173 |
| Configured model providers | streaming chat completion with the api_base and api_key of a model from config.toml | elia_chat/widgets/chat.py:173 |
| System clipboard | copies the selected text or the whole message | elia_chat/widgets/chatbox.py:149 |
| System clipboard | copies the whole message from a message box | elia_chat/widgets/chatbox.py:290 |
| github | opens the repository page in the web browser | elia_chat/widgets/welcome.py:33 |
| github | opens the issues page in the web browser | elia_chat/widgets/welcome.py:38 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | through |
| --- | --- | --- | --- | --- | --- | --- |
| elia.sqlite/chat | SQLite table in xdg_data_home()/elia/elia.sqlite | elia_chat/database/models.py:52, elia_chat/database/database.py:10 | entità | elia_chat/chats_manager.py::ChatsManager.create_chat, elia_chat/chats_manager.py::ChatsManager.archive_chat, elia_chat/database/models.py::ChatDao.rename_chat, elia_chat/database/import_chatgpt.py::import_chatgpt_data | elia_chat/database/models.py::ChatDao.all, elia_chat/database/models.py::ChatDao.from_id, elia_chat/chats_manager.py::ChatsManager.get_messages, elia_chat/chats_manager.py::ChatsManager.add_message_to_chat | `{"writes": ["elia_chat/app.py::Elia.launch_chat", "elia_chat/widgets/chat_list.py::ChatList.action_archive_chat", "elia_chat/widgets/chat.py::Chat.handle_chat_rename", "elia_chat/__main__.py::import_file_to_db"], "reads": ["elia_chat/widgets/chat_list.py::ChatList.load_chats", "elia_chat/screens/home_screen.py::HomeScreen.open_chat_screen"]}` |
| elia.sqlite/message | SQLite table in xdg_data_home()/elia/elia.sqlite | elia_chat/database/models.py:24 | entità | elia_chat/chats_manager.py::ChatsManager.create_chat, elia_chat/chats_manager.py::ChatsManager.add_message_to_chat, elia_chat/database/import_chatgpt.py::import_chatgpt_data | elia_chat/database/models.py::ChatDao.all, elia_chat/database/models.py::ChatDao.from_id, elia_chat/chats_manager.py::ChatsManager.get_messages | `{"writes": ["elia_chat/app.py::Elia.launch_chat", "elia_chat/widgets/chat.py::Chat.new_user_message", "elia_chat/screens/chat_screen.py::ChatScreen.agent_response_complete", "elia_chat/__main__.py::import_file_to_db"], "reads": ["elia_chat/widgets/chat_list.py::ChatList.load_chats", "elia_chat/screens/home_screen.py::HomeScreen.open_chat_screen"]}` |
| elia.sqlite/system_prompt | SQLite table created by create_all, never read or written | elia_chat/database/models.py:13 | entità |  |  |  |
| elia.sqlite | SQLite database file in xdg_data_home()/elia | elia_chat/database/database.py:10 | database | elia_chat/database/database.py::create_database, elia_chat/__main__.py::reset | elia_chat/__main__.py::create_db_if_not_exists |  |
| config/config.toml | TOML file in xdg_config_home()/elia | elia_chat/locations.py:23 | filesystem | elia_chat/__main__.py::load_or_create_config_file | elia_chat/__main__.py::load_or_create_config_file |  |
| data/themes | folder of user theme YAML files in xdg_data_home()/elia/themes | elia_chat/locations.py:28 | filesystem |  | elia_chat/themes.py::load_user_themes |  |

## 13. Configuration

| declared_in | key | reads | note |
| --- | --- | --- | --- |
| elia_chat/config.py:163 | ELIA_SYSTEM_PROMPT | elia_chat/config.py:162 | Default of LaunchConfig.system_prompt, read when the module is imported; the system_prompt key of config.toml overrides it. |
| elia_chat/screens/help_screen.py:25 | OPENAI_API_KEY |  | Read by litellm, not by the project's code; a model's api_key in config.toml replaces it. |
| elia_chat/screens/help_screen.py:26 | ANTHROPIC_API_KEY |  | Read by litellm, not by the project's code. |
| README.md:25 | GEMINI_API_KEY |  | Read by litellm for gemini/ models; only README.md names it. |
| elia_chat/locations.py:14 | XDG_DATA_HOME | elia_chat/locations.py:14 | Read by xdg_base_dirs.xdg_data_home(); places elia.sqlite and the themes folder. |
| elia_chat/locations.py:19 | XDG_CONFIG_HOME | elia_chat/locations.py:19 | Read by xdg_base_dirs.xdg_config_home(); places config.toml. |
| elia_chat/config.py:151 | config.toml | elia_chat/__main__.py:33 | Keys default_model, system_prompt, message_code_theme, theme and [[models]] (name, id, display_name, provider, api_key, api_base, organization, description, product, temperature, max_retries). |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | from_docs | note | in_daodan | needs | interactive | surface | configured_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | elia_chat |  | . | pipx, install, --python, 3.11, elia-chat | project | dichiarato | README.md:22 | pipx install --python 3.11 elia-chat | Installs the published elia-chat release from PyPI with its own environment. | yes | Installs the PyPI release, not this checkout. | not measured |  |  |  |  |
| builds | elia_chat |  | . | uv, build | convention | dichiarato | pyproject.toml:28 | [build-system] | Builds the elia_chat sdist and wheel with the hatchling backend. |  |  | not measured | `{"tools": [{"name": "uv", "at": "pyproject.toml:32"}]}` |  |  |  |
| starts | elia_chat | Chat TUI | . | elia | project | dichiarato | pyproject.toml:26 | elia = "elia_chat.__main__:cli" | Starts the full-screen chat app on the home screen, creating the database and config file on first run. |  | The same console script is the Command line: elia reset and elia import FILE are its other commands. Without OPENAI_API_KEY the app starts but the default model (GPT-4o) cannot reply. | not measured | `{"commands": [{"name": "pip install -e .", "at": "pyproject.toml:28"}], "env": [{"name": "OPENAI_API_KEY", "at": "elia_chat/screens/help_screen.py:25"}]}` | yes | tui |  |
| starts | elia_chat | Chat TUI | . | elia, -i, What is the Zen of Python? | project | dichiarato | README.md:38 | elia -i "What is the Zen of Python?" | Starts the app inline under the shell prompt and opens a new chat with the given prompt. | yes |  | not measured | `{"env": [{"name": "OPENAI_API_KEY", "at": "elia_chat/screens/help_screen.py:25"}]}` | yes | tui | elia_chat/__main__.py:57 |
| starts | elia_chat | Command line | . | elia, import, path/to/conversations.json | project | dichiarato | README.md:155 | elia import 'path/to/conversations.json' | Imports the conversations of a ChatGPT export file into the chat database. | yes | path/to/conversations.json is the README's placeholder; click checks that the file exists (elia_chat/__main__.py:110). | not measured | `{"commands": [{"name": "pip install -e .", "at": "pyproject.toml:28"}], "files": [{"name": "conversations.json exported from ChatGPT", "at": "README.md:152"}]}` |  |  | elia_chat/__main__.py:107 |
| starts | elia_chat | Command line | . | elia, reset | project | dichiarato | README.md:161 | elia reset | Deletes the chat database and recreates it empty, after a confirmation prompt. | yes |  | not measured | `{"commands": [{"name": "pip install -e .", "at": "pyproject.toml:28"}]}` | yes |  | elia_chat/__main__.py:76 |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | rests_on | needs | in_daodan | interactive | surface |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | elia_chat |  | . | pip, install, -e, . | proposal | proposto | Installs the checkout and its runtime dependencies in editable mode. | pip ignores [tool.uv.sources], so it installs the checkout with textual==0.79.1 from PyPI and the elia console script, without the missing ../textual folder. | pyproject.toml:28, pyproject.toml:9, pyproject.toml:26 | `{"tools": [{"name": "python", "at": "pyproject.toml:23"}]}` | not measured |  |  |
| debug | elia_chat | Chat TUI | . | textual, run, --dev, -c, elia | proposal | proposto | Runs elia in Textual development mode, sending its log to a running textual console. | textual-dev is a dev dependency, and its textual run --dev connects the app to the Textual devtools console, the framework's debugging convention. | pyproject.toml:39, pyproject.toml:26 | `{"services": [{"name": "textual console", "at": "pyproject.toml:39"}], "commands": [{"name": "pip install -e .", "at": "pyproject.toml:28"}], "tools": [{"name": "textual-dev", "at": "pyproject.toml:39"}]}` | not measured | yes | tui |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| OPENAI_API_KEY | OpenAI API key; litellm reads it when the model has no api_key in config.toml. | yes | elia_chat | starts | elia_chat/widgets/chat.py:179 | no | replies of OpenAI models, the default model |  | `[{"where": "docs", "at": "README.md:25", "how": "empty"}]` |
| ANTHROPIC_API_KEY | Anthropic API key; litellm reads it when the model has no api_key in config.toml. | yes | elia_chat | starts | elia_chat/widgets/chat.py:179 | no | replies of Claude models |  | `[{"where": "docs", "at": "README.md:25", "how": "empty"}]` |
| GEMINI_API_KEY | Google Gemini API key; litellm reads it for gemini/ models. | yes | elia_chat | starts | elia_chat/widgets/chat.py:179 | no | replies of Gemini models |  | `[{"where": "docs", "at": "README.md:53", "how": "empty"}]` |
| ELIA_SYSTEM_PROMPT | Default system prompt of new chats when config.toml sets none. | no | elia_chat | starts | elia_chat/config.py:162 | no | custom default system prompt | elia_chat/config.py:163 |  |
| XDG_DATA_HOME | Base folder of elia/elia.sqlite and elia/themes, read by xdg_base_dirs. | no | elia_chat | starts | elia_chat/locations.py:14 | no | location of the database and the themes folder |  |  |
| XDG_CONFIG_HOME | Base folder of elia/config.toml, read by xdg_base_dirs. | no | elia_chat | starts | elia_chat/locations.py:19 | no | location of the config file |  |  |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| README.md and LICENSE | documentation, not code |
| tests/ folder | it holds only an empty tests/__init__.py: there are no tests to map |
| how the provider API keys reach the providers | OPENAI_API_KEY, ANTHROPIC_API_KEY and GEMINI_API_KEY are read inside litellm, outside the repository; the code only passes a model's api_key when the config file sets one |
| which hosts the Configured model providers node stands for | it depends on the [[models]] entries a user writes in config.toml; README.md documents Ollama, LocalAI and Groq as examples, the code names none |
| elia_chat/widgets/token_analysis.py, elia_chat/time_display.py, elia_chat/launch_args.py | no other module imports them at this commit; they are members of Chat TUI but take part in no flow |
| links of the welcome panel to the GitHub repository and issues | a webbrowser.open in elia_chat/widgets/welcome.py; not drawn as a flow |
| release to PyPI | no CI or release workflow in the repository; the package is installed from PyPI as elia-chat per README.md, but how it is published is not in the checkout |

### Of the graph

| what | class |
| --- | --- |
| Elia is a terminal TUI and CLI with no HTTP server: routes is empty; flows enter through Click commands, key bindings and Textual messages | no_http_routes |
| The model provider is chosen at run time by litellm from the model name (gpt-*, claude-*, gemini/*, any provider/ prefix written in config.toml); the external calls of chat.py:173 are one call that reaches whichever provider the selected model names | dynamic_dispatch |
| Provider API keys are read inside litellm, outside the repository | outside_repository |
| textual is installed from ../textual by uv ([tool.uv.sources]); the folder is not in the checkout | missing_file |
| uv.lock records elia-chat 1.9.0 while pyproject.toml declares 1.10.0 | stale_lockfile |
| tests/ holds only an empty __init__.py: there are no test entry points | no_tests |
| elia_chat/widgets/token_analysis.py, elia_chat/time_display.py and elia_chat/launch_args.py are imported by no other module | dead_code |
| rich, sqlalchemy, yaml and tiktoken are imported directly but only installed as transitive dependencies | transitive_import |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| elia_chat | Elia has no login or user account | it is a local terminal app; the only credentials are the API keys of the model providers, which litellm sends to them | no_login |
| elia_chat | a model reply needs an account of a provider | the built-in models need OPENAI_API_KEY, ANTHROPIC_API_KEY or GEMINI_API_KEY; only a local model added to config.toml (an Ollama server, per README.md:61) avoids a third-party account | external_account_required |
| elia_chat | no tests | tests/__init__.py is empty and no test runner is configured or declared | no_tests |
| elia_chat | Chat TUI and Command line have no interface tests | there are no tests at all | no_ui_tests |
| elia_chat | uv sync and uv run: the editable textual source ../textual of [tool.uv.sources] | pyproject.toml:44 points uv at a sibling folder that is not in the checkout (uv.lock:1431 records textual from it), so uv sync and uv run cannot run at this commit and are not listed as commands; uv.lock is also stale (elia-chat 1.9.0 at uv.lock:276 against version 1.10.0 at pyproject.toml:3) | outside_repository |
| elia_chat | pre-commit hooks (check-ast, check-toml, end-of-file-fixer, trailing-whitespace, python-no-eval and others) and the black and mypy dev tools | .pre-commit-config.yaml declares the hooks and pyproject.toml has a [tool.mypy] section, but no file declares the command that runs them; they are lint and format, none of the five kinds | other_kind |
| elia_chat | API key variables of other LiteLLM providers (Groq and others) and api_key values written in config.toml | they depend on the models a user adds to config.toml and are read by litellm, outside the repository | not_established |
