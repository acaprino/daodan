# Configuration

[← Command line](cli.md) · [L4 · Tools and catalogs](../README.md#tools-and-catalogs) · [MCP tools →](mcp-tools.md)

Daodan has its own settings for tools and models. The [project running in Kiri](#project-settings-in-kiri)
gets its settings separately. See [Surfaces](../overview/surfaces.md) and [Command line](cli.md) for entry points.

## Project settings in Kiri

Choose the input the program actually reads. If it opens `api/.env` directly, setting a variable in the
process may have no effect. If it reads only the process environment, changing the file alone will not help.

| What the command reads | Field in its local choice | What Kiri supplies |
|---|---|---|
| The file | `"file_env": {"api/.env": ["DATABASE_URL"]}` | Only that assignment in the private copy of `api/.env`. No process variable is added. |
| The process | `"env": {"DATABASE_URL": "dotenv:api/.env"}` | The resolved value in the process. The private file keeps placeholders. |
| Both | Both fields above | Both inputs. The project's loader decides which wins. |

The table shows the fields to add to a command choice. The App's graphical selector edits process variables
only. The local App API accepts `file_env` on a start or test in `choices` at `/api/app/run`, and at `/api/app/foresee`,
which says what each start lacks with those choices and keeps nothing.
With `enabled: true`, submit the complete selection, keeping each chosen command's identity and arguments.
The [project file](../specs/project-file.md#command_choice) stores the selection. A copied project needs
local confirmation.

Paths start at the project root. The private file must be in [Kiri's copy](../architecture/services/container-and-egress.md).
An untracked `.env` ignored by Git stays out. Select each key by name, including any file keys needed for
interpolation. For example, if `DATABASE_URL` depends on `DB_HOST` in the same file, select both keys.

For a file-only key, Daodan skips automatic process defaults from CI and example files. To supply a different
process value, select its source explicitly. A typed value uses `"env": {"DATABASE_URL": "user"}` in the choice.
The value itself goes in `env_values`, and Daodan keeps it in [the vault](#the-vault). Keep literal credentials out of
the choice.

Each service receives its own declared inputs. Neither network approval nor a successful secret check
grants access to a private key. If a key is missing or Kiri cannot isolate it, Daodan stops the affected
operation and explains why. See [delivery and limits](../architecture/services/secrets-and-masking.md#reading-a-private-file-at-start).

If a program prints the selected URL, the log shows `[api/.env:DATABASE_URL]`. A typed value appears as
`[user:DATABASE_URL]`. These labels grant no access. Daodan checks the text before publishing it. If the
check fails, the result reports `output_withheld`. The program can still have run successfully. If a
network approval would display a private value, the connection stays closed and no prompt appears.

## Precedence

One rule holds for the engine (the model that answers questions and tasks), and it is `engines.setting`
(`daodan/core/engines.py`). Each part of the setting is taken from the first source that has it:

1. Daodan's environment variables (`DAODAN_ENGINE`, `DAODAN_API_*`).
2. The saved setting: `settings.sqlite` in the work folder, with the key from the deposit of secrets.
3. `OPENAI_API_KEY`, for the key alone, and only when the base address is `https://api.openai.com`.
4. The defaults in the tables below.

An environment variable is never written to the store. Every other variable on this page has two levels only: the
variable, then its default.

## Environment variables a person sets

### Engine of the App

Read by `daodan/core/engines.py` (`_asked`, `setting`) when the App starts (`daodan/core/app.py`, `App.__init__`).

| Variable | Meaning | Values and default |
| --- | --- | --- |
| `DAODAN_ENGINE` | The engine | `remote`, `claude_code`, `codex`, `opencode`, `pi`, `hermes`, `deepseek_harness`, `antigravity`. Default: none, and a question is refused until one is chosen |
| `DAODAN_API_ENDPOINT` | The name of a Mukade endpoint profile, for `remote` | A name of 1 to 32 characters among `a-z`, `0-9`, `_`, `-`, starting with a letter or a digit, never `all`. Default: empty. With it and no `DAODAN_API_BASE_URL`, the saved base address and key are dropped and no key is passed: the profile holds its own |
| `DAODAN_API_BASE_URL` | The base address of an OpenAI-compatible or Anthropic API, for `remote` | A URL. Default: `https://api.openai.com/v1`, empty when an endpoint profile is named. With it and no `DAODAN_API_ENDPOINT`, the saved profile is dropped |
| `DAODAN_API_MODEL` | The model's name | Text. Default: empty |
| `DAODAN_API_PROTOCOL` | The protocol of the API | `openai-chat` (default), `openai-responses`, `anthropic` |
| `DAODAN_API_KEY` | The API key | Text. Default: the saved key, then `OPENAI_API_KEY` as in [Precedence](#precedence) |
| `OPENAI_API_KEY` | The person's key for OpenAI | Used only for the origin `https://api.openai.com`, so that another address never receives it |

The reasoning effort and the harness's executable, root and target have no variable: they are saved settings only.

### Delegated tasks

A delegated task is a question Daodan asks a model: `runnable` and `compose_services` in `find_modules`, `commands` at
the start of `run_and_observe`, `hosts` and `stack_review` only on request (`daodan delegate`)
(`TASKS` in `daodan/core/delegated_tasks/__init__.py`). See [AI touchpoints](../architecture/services/ai-touchpoints.md).

| Variable | Meaning | Values and default |
| --- | --- | --- |
| `DAODAN_TASK_<NAME>` | The engine of one task: `DAODAN_TASK_COMMANDS`, `DAODAN_TASK_RUNNABLE`, `DAODAN_TASK_COMPOSE_SERVICES`, `DAODAN_TASK_HOSTS`, `DAODAN_TASK_STACK_REVIEW` (the last two only for `daodan delegate`) | A JSON object with `engine` and the fields of an engine setting (`base_url`, `model`, `endpoint`, `protocol`, `effort`). `api_key_env` names the variable that holds the key: the key itself is never in the object |
| `DAODAN_TASK` | The engine of every task that has no setting of its own | The same JSON object |

Read by `delegated_tasks.raw_setting` in this order: `DAODAN_TASK_<NAME>`, `DAODAN_TASK`. With none, the task's
record is a stub with the gap `box_engine_unavailable`; a value that is not such an object gives
`box_setting_invalid` ([Gap kinds](gap-kinds.md)).

### The UI model

The model that names the interfaces of a project and their start commands (`daodan/ui`, `daodan/core/ui_context.py`,
`daodan/core/ui_runtime.py`). The first of the three groups that is set is used; with none, detection is a stub with
the gap `ui_model_unavailable`.

| Variable | Read by | Meaning | Values and default |
| --- | --- | --- | --- |
| `DAODAN_UI_ENGINE` | `daodan/core/ui_context.py` | An engine for UI detection | The JSON object of a delegated task, with `api_key_env` |
| `DAODAN_UI_MODEL_URL` | `daodan/ui/remote_model.py` | The address of a running local OpenAI-compatible server (`llama-server`, Ollama) | A URL. Default: unset |
| `DAODAN_UI_MODEL_NAME` | `daodan/ui/remote_model.py` | The model's name at that address | Default: `daodan-ui` |
| `DAODAN_UI_MODEL_API_KEY` | `daodan/ui/remote_model.py` | The key for that address | Default: none |
| `DAODAN_UI_GGUF_PATH` | `daodan/core/ui_runtime.py` | A GGUF model file for a `llama-server` Daodan starts itself | A path to an existing file |
| `DAODAN_UI_GGUF_URL` | `daodan/core/ui_runtime.py` | Where to download the GGUF model | A URL; refused without `DAODAN_UI_GGUF_SHA256` |
| `DAODAN_UI_GGUF_SHA256` | `daodan/core/ui_runtime.py` | The SHA-256 of the GGUF model | 64 hexadecimal characters. Required with the URL, optional check with the path |
| `DAODAN_UI_LLAMA_BIN` | `daodan/core/ui_runtime.py` | A `llama-server` executable to use | A path to an existing file. Default: the pinned release for the platform, downloaded and verified into the shared folder |
| `DAODAN_UI_LLAMA_URL` | `daodan/core/ui_runtime.py` | Where to download `llama-server` instead of the pinned release | A URL; refused without `DAODAN_UI_LLAMA_SHA256` |
| `DAODAN_UI_LLAMA_SHA256` | `daodan/core/ui_runtime.py` | The SHA-256 of the executable or of the download | 64 hexadecimal characters. Required with the URL, optional check with `DAODAN_UI_LLAMA_BIN` |

`llama-server` is resolved in this order: `DAODAN_UI_LLAMA_BIN`, `DAODAN_UI_LLAMA_URL`, the pinned release.

### Tools, folders and the container

| Variable | Read by | Meaning | Values and default |
| --- | --- | --- | --- |
| `DAODAN_MUKADE` | `daodan/core/engines.py`, `daodan/ui/remote_model.py` | The `mukade` executable | An absolute path; a relative one is not used. Default: see below |
| `DAODAN_VAGO` | `daodan/core/engines.py` | The `vago` executable, which lists the installed harnesses | An absolute path. Default: see below |
| `DAODAN_TOOLS_DIR` | `daodan/core/engines.py`, `daodan/ui/remote_model.py` | A folder that holds `mukade` and `vago` | An absolute path. The window sets it to the `tools` folder beside its executable |
| `MUKADE_DATA_DIR` | `daodan/core/engines.py`, `daodan/ui/remote_model.py` | Mukade's data folder, passed on to `mukade` | An absolute path. Unset or relative: a temporary folder for each call. The window sets it to `mukade` in its data folder |
| `MUKADE_INTENT_DIR` | `daodan/core/engines.py`, `daodan/ui/remote_model.py` | Mukade's folder of intent prompts, passed on to `mukade` | As above. The window sets it to `mukade/intent-prompts` in its data folder |
| `DAODAN_SHARED_DIR` | `daodan/core/embedding_worker.py` (`shared_cache_dir`) | The per-user folder shared across projects | An absolute path; a relative one is an error. Default: `%LOCALAPPDATA%\Daodan` on Windows, `$XDG_CACHE_HOME/daodan` or `~/.cache/daodan` elsewhere |
| `DAODAN_CONTAINER` | `daodan/core/container.py` (`unavailable`), `daodan/core/premap/__init__.py` | Switches the container engine off | `off`: every run that needs a container is a gap with the remedy "unset DAODAN_CONTAINER to run in a container". Any other value, or unset: the engine is used |
| `DAODAN_REVIEW_GUARD` | `daodan/core/review_guard.py` | The guard file of a review | A path. Default: the nearest `.team-review/guard.json` at or above the current folder, then at or above `CLAUDE_PROJECT_DIR` |
| `CLAUDE_PROJECT_DIR` | `daodan/core/mcp_service.py` (`launch_project`), `daodan/core/review_guard.py` | The project folder, set by the host that starts the MCP server | A path. `daodan mcp --project DIR` takes precedence. With neither, the server refuses to start: the folder it starts in is never taken for the project |

`mukade` and `vago` are resolved by `engines.tool_executable` in this order: the tool's own variable, the folder
`DAODAN_TOOLS_DIR` names, the `tools` folder beside the runtime of a window bundle, then the absolute entries of
`PATH`. The current folder and relative `PATH` entries are never searched.

The shared folder holds `engines/` (tools installed on first use), `models/`, `grammars/`, `runtime/`, `python/`,
`uv/`, `coursier/`, `container-volumes/`, `passes/`, `explorer/`, and two per-user files: `secrets.daodan-vault`
([the vault](#the-vault)) and `run-memory.json` (the memory a project's runs may take, written by
`daodan/core/commands.py`).

### Variables of the system

Daodan also reads `PATH` (to find programs), `LOCALAPPDATA` and `XDG_CACHE_HOME` (the default shared folder),
`SystemRoot` (to find `wsl.exe` on Windows) and `PROCESSOR_ARCHITECTURE` (the platform on Windows).

## Variables Daodan sets for its own processes

These are not configuration: Daodan sets them when it starts a process and reads them back there.

| Variable | Set by | Read by | Meaning |
| --- | --- | --- | --- |
| `DAODAN_ANSWERS` | `daodan/core/app.py` (`main`), value `app` | `daodan/core/egress.py` (`answerable`) | A person answers network requests in this process, so a run waits instead of ending with `approval_required`. It answers nothing by itself; no variable sets `--dangerously-allow-all-hosts` ([CLI](cli.md#--dangerously-allow-all-hosts)) |
| `DAODAN_VAULT_KEY` | `daodan/core/app.py`, for each analysis it starts while the vault is open | `daodan/core/vault.py` (`take`), in that analysis, before it starts any other process | The key of [the vault](#the-vault), never its password. It is removed from the environment as it is read |
| `DAODAN_LOGIN_USER`, `DAODAN_LOGIN_PASSWORD` | `daodan/core/dynamic/start_dialogue.py`, with what the person answers | `daodan/core/dynamic/explore.cjs` | What the driver types in the login of an app. The app never has them in its environment |
| `DAODAN_NODE_PREPARATION` | `daodan/core/node_preparation.py` (`child_environment`) | the same module, in a child process | The folder through which a child process reuses the parent's container engine |
| `DAODAN_MUKADE_API_KEY` | `daodan/core/engines.py` | `mukade`, through `--key-env` | Carries the API key to Mukade; a value inherited from the environment is removed first |
| `DAODAN_ASK` | `daodan/core/container.py` | `daodan/core/egress_proxy.py` | The folder where the egress proxy reads the answers for the connections it holds. Without it the proxy holds none and refuses at once |
| `DAODAN_PUBLIC` | `daodan/core/container.py` | the helper script of the same module | Seconds allowed to the lookup of public values in a helper container |
| `DAODAN_CPUS` | `daodan/core/dynamic/runner.py` | the modules' script in the container | The CPUs of the run |
| `DAODAN_APP_ENV`, `DAODAN_VERIFY_HTTP`, `DAODAN_READY_WINDOW` | `daodan/core/dynamic/app.py`, `daodan/core/dynamic/runner.py` | `daodan/core/dynamic/app.cjs` | The recorder's variables for the started app, and which readiness check to use |
| `DAODAN_PLAYWRIGHT` | `daodan/core/dynamic/app.py` | `daodan/core/dynamic/explore.cjs` | Where `playwright-core` is installed in the container |
| `DAODAN_BROWSER_PLAN`, `DAODAN_BROWSER_PROJECTS`, `DAODAN_BROWSER_HEADED` | `daodan/core/dynamic/playwright_prepare.cjs` | the same script, in the process it starts | Which browsers a Playwright configuration needs |
| `DAODAN_GO_RECORD` | `daodan/core/dynamic/go.py` | `daodan/core/dynamic/go_record.go` | The file the Go recorder appends calls to |
| `DAODAN_RECORD`, `DAODAN_RECORD_TABLE` | `daodan/core/dynamic/dotnet.py` | `daodan/core/dynamic/dotnet_record/record/Record.cs` | The folder and the table of the .NET recorder |
| `DAODAN_TESTS` | `daodan/core/dynamic/jvm.py` | `daodan/core/dynamic/jvm_record/tests.gradle` | The file that receives the Gradle test tasks to run |
| `DAODAN_RAISE`, `DAODAN_TOOL`, `DAODAN_MODULES` | `daodan/core/indexers/jvm.py` | the JVM index scripts (`indexers/jvm.py`, `java.py`, `kotlin.py`), `daodan/core/dynamic/jvm.py` | Whether language levels may be raised, the build tool, and the modules with their source folders |
| `DAODAN_JDK`, `DAODAN_JAVA`, `DAODAN_JAVA_EXACT`, `DAODAN_ROOT`, `DAODAN_OUT` | `daodan/core/preparation/jvm.py` | the JVM phase script of the same module, `indexers/clang.py` (`DAODAN_ROOT`) | The JDK, the folder of the build, and where a phase writes |
| `DAODAN_RUN` | `daodan/core/preparation/jvm.py`, `daodan/core/dynamic/jvm.py` | the JVM phase script of the former (`step`) | The number of the module or of the run the script builds. Unset, it is `0` |
| `DAODAN_PROGRESS` | `daodan/core/tool_progress.py`, in a container and only while a tool that is watched runs | `daodan/core/dynamic/python_progress.py`, `javascript_progress.cjs`, the Gradle init script of `daodan/core/preparation/jvm.py`, the classes of `daodan/core/preparation/jvm_progress/`, the logger of `daodan/core/preparation/dotnet_progress/` | The file where a reader beside the tool writes [how far it is](../architecture/analysis-playbook.md#report-the-progress-of-a-tool). Unset, the reader does nothing |
| `DAODAN_WORK` | nothing in the product: only the readers exist | the JVM and C# phase scripts (`preparation/jvm.py`, `indexers/csharp.py`) | Where a phase finds the checkout. Unset, it is `/work` |
| `DAODAN_RESTORE_FAILURE` | `daodan/core/preparation/base.py`, `daodan/core/preparation/node.py` | the restore command lines | The marker file a failed restore touches |
| `DAODAN_COPY` | nothing in the product: only the reader exists | `daodan/core/premap/dockerfile_stages.go` | The folder of the checkout's copy that the Dockerfile reader reads. Unset, it is `/work` |
| `DYN_ROOT`, `DYN_OUT`, `DYN_INTERVAL_DIR`, `DYN_BABEL`, `DYN_TEST_INSPECTOR`, `DYN_CONTROLS_OUT` | `daodan/core/dynamic/python.py`, `javascript.py`, `app.py` | the recorders `python_record.py`, `javascript_record.js`, `javascript_record_bun.cjs`, `playwright_controls.cjs` | The checkout's root, where a recorder writes, the `@babel/core` it uses, and whether it opens the inspector |
| `DAODAN_AWK`, `DAODAN_RESOLVE` | `daodan/core/container.py` | the shell lines of the same module | Carry a script's text into a container command |

Words such as `DAODAN_STEP`, `DAODAN_PEAK`, `DAODAN_PYTHON`, `DAODAN_UNBOUND`, `DAODAN_PATCHED`, `DAODAN_RAISED`,
`DAODAN_MAXRSS_KB`, `DAODAN_TIMEOUT` and `DAODAN_RECORD_ERROR` are marks a script prints in its log for Daodan to
read back, not variables. `DAODAN_FETCH_LOG` is a CMake cache variable (`daodan/core/indexers/clang_run.py`).

## The settings store

`settings.sqlite` is the saved engine setting. Both functions are in `daodan/core/engines.py`.

| | |
| --- | --- |
| Where | The App's work folder (below) |
| Format | SQLite, one table: `setting (name TEXT PRIMARY KEY, value TEXT)` |
| Keys | `engine`, `endpoint`, `base_url`, `model`, `protocol`, `effort`, `harness_exe`, `harness_root`, `harness_target` |
| Written by | `engines.kept`, called by `App.configure` when a person saves the engine in the App. The file is written whole as `settings.sqlite.new` and put in place of the old one |
| Read by | `engines.recalled`, when the App starts |

An unset `engine` is stored as null, an unset `protocol` as `openai-chat`, every other unset key as an empty string. A
saved `engine` that is not one of the engines is read as none. A file that cannot be read does not stop the start: the
setting carries the cause (`unread`), and saving a setting replaces the file. The key is never in this file.

## The deposit of secrets

The API key is kept by the operating system through `keyring`: the credential manager on Windows, Secret Service or
KWallet on Linux.

| | |
| --- | --- |
| Service name | `daodan` |
| Entry | `openai-api-key`, one for every address |
| Written by | `engines.kept`: a key given in the App replaces the one kept; an empty key removes it; no key leaves it |
| Read by | `engines.recalled` |

The key kept is removed when the base address is saved with another origin and no new key. A deposit that fails does
not stop the start or the save: the setting carries the cause (`unkept`) and the key lives in the process only.

The App never shows a key. `engines.described` reports `api_key` as `set` or `missing`, and `unkept` as the reason
why something a person saved is not kept, or null.

## The vault

One file keeps what a person gives to the commands of their projects: the values of variables, the user and the password
of a login, the files of a start. A password the person chooses encrypts it. The
[decision](../adr/2026-12-24-keep-what-a-person-gives-in-one-file-their-password-opens.md) has the reasons, the limits and an example with two computers.

| | |
| --- | --- |
| Where | `secrets.daodan-vault` in the shared folder (`DAODAN_SHARED_DIR` above). «Cassaforte…», in the palette of the App, shows its path |
| Format | JSON with `schema` (`daodan.vault/1`), `scrypt` (the cost and the salt of the key) and `content`, sealed with Fernet (`daodan/core/sealing.py`) |
| Content | The values and the files by project, then by the folder of the command. A checkout of the App is known by its repository (`owner/name`, in lower case: `Acme/Shop` and `acme/shop` find the same values), every other project by its folder |
| Opened by | The App: at its start, in the window «Cassaforte», or when an analysis asks for the password in the conversation. It closes with the App |
| Read and written by | `daodan/core/commands.py`, through `daodan/core/vault.py` |

- **Another computer.** Copy the file to the path that the App of the other computer shows under «Hai già una cassaforte
  su un altro PC?», and type the same password there.
- **A forgotten password.** «Password dimenticata» starts from an empty vault. The old file stays in the same folder with a
  name that ends in `.old`. If the password is found, give the file its name back.
- **A closed vault, or a file that cannot be read.** The starts run without the values and the files it holds, and the App
  says so. A start whose choice names a value of the person then stops with the cause `missing selected value for` and
  the name of the variable; an app with a login is explored as a visitor. MCP and the command line never open the vault.
  In the App's conversation an analysis asks for the password before a value the vault may hold. A vault that stays
  closed, or can no longer be written, is said once («La cassaforte resta chiusa: i valori che dai valgono solo per
  questa analisi.») and the analysis goes on with the values in memory.
- **«Più tardi».** The window «Cassaforte» that opens with the App can be put off. It then stays closed for that run
  of the App, also after a reload or a return from the map. The palette and whatever needs the vault still open it.
- **The fields.** Every field that hides a value is `autocomplete="new-password"`, so a browser offers none of its saved
  passwords there; the vault's own password alone is `current-password`. A paste that goes on after a line break is not
  taken: the field says that a value of several lines goes in a file of the start.
- **Before the vault.** `command-env-values.json` and `start-files.json` held the same things in the clear. Until the
  vault opens they are still read, under what the vault keeps. Their content moves into the vault the first time it
  opens, and they are deleted. They kept the values by checkout and without a date. Of several checkouts of one
  repository the value of the checkout written last moves. A value the vault already has stays, unless the plain file
  was written after the vault (an older Daodan used again): then the plain value takes its place.

  **Example.** The shop was analysed at two commits, and `SHOP_API_KEY` was renewed in December for the second. When
  the vault opens for the first time, the shop gets December's key: the first commit's checkout is the older folder.

## Per-surface configuration

| Surface | What it reads |
| --- | --- |
| The App (`daodan app`) | The work folder: `--work DIR`, default `.daodan/app` in the home folder. It holds `settings.sqlite`, the folders `repositories/`, `opened/` (a copy of the `.daodan` file opened last, still sealed if a password protects it), `uploads/` and `engine/` (where an engine is probed and asked). `--port N` names the port on `127.0.0.1`, default a free one |
| The window | Its application data folder holds `server.log`, `server-port` (the port kept between starts) and `mukade/`. It starts, in that folder, `daodan app --desktop --port N` with its own Python (`-I`), removes `PYTHONHOME` and `PYTHONPATH`, and sets `PYTHONNOUSERSITE=1`, `DAODAN_TOOLS_DIR`, `MUKADE_DATA_DIR` and `MUKADE_INTENT_DIR` (`apps/desktop/src-tauri/src/life.rs`) |
| The MCP server (`daodan mcp`) | `--project DIR`, else `CLAUDE_PROJECT_DIR` |
| The `codebase-map` plugin | `plugins/codebase-map/.mcp.json` and the `[[mcp.servers]]` entry of `plugins/codebase-map/plugin.toml` both declare the server `codebase-map` as the command `daodan` with the arguments `mcp --project ${CLAUDE_PROJECT_DIR}`; the host fills the variable |
| A review | `.team-review/guard.json`, found as `DAODAN_REVIEW_GUARD` says above |

## Variables of the tests and of CI

None of these is read by the product. Each is read under `tests/` or `.github/`.

| Variable | Read by | Meaning |
| --- | --- | --- |
| `MODAL_TASK_ID` | many tests under `tests/` | Set by Modal, which is no longer used, inside its containers: the tests that wait for it are skipped until their [conversion](../backlog.md#8-prove-che-aspettano-la-conversione-da-modal) |
| `DAODAN_CONTAINER_SMOKE`, `DAODAN_PREMAP_SMOKE`, `DAODAN_BUILD_TOOLS_SMOKE`, `DAODAN_MODULE_RUNTIME_SMOKE`, `DAODAN_INDEXER_SMOKE`, `DAODAN_JVM_SMOKE`, `DAODAN_CLANG_SMOKE`, `DAODAN_ZIG_SMOKE` | tests under `tests/` | `1` runs the tests that start a real container engine or a real indexer. In a [real proof](../development.md#real-proofs) every one is set |
| `DAODAN_LIVE_LLM` | `tests/llm_gateway.py`, `tests/test_llm_gateway.py` | `1`, with `JANURA_LLM_API_KEY` and a real `mukade`, runs the tests that call a model |
| `DAODAN_LIVE_LLAMA_TEST` | `tests/test_ui_pipeline_and_runner.py` | `1` runs the download of the pinned `llama-server` |
| `DAODAN_WHEEL` | `tests/test_daodan_package.py`, set in `.github/release.json` | The wheel the package test installs |
| `DAODAN_STACK_ANALYSER` | `tests/conftest.py`, `tests/test_codebase_map_host_programs.py`, `tests/test_codebase_map_dynamic_app.py` | The real stack-analyser release to test against: the path that `python -B -c "from daodan.core.stack_analyser import cli; print(cli())"` installs and prints |
| `DAODAN_ASM_JAR` | `tests/test_codebase_map_dynamic_jvm.py` | The ASM jar of the JVM recorder's test |
| `DAODAN_TEST_BABEL` | `tests/test_codebase_map_dynamic_javascript.py` | The folder of a `@babel/core` for the recorder's test |
| `DAODAN_FOLDER`, `DAODAN_SCRIPTS` | `tests/fixtures/benchmarks/project-model/` | A local folder to add as a case, and the scripts a benchmark round uploads |
| `DAODAN_BUN_PROBE_TARGET` | `tests/fixtures/dynamic/bun-inspector/` | The branch a fixture test takes |
| `FAKE_STACK_ANALYSER` | `tests/fake_stack_analyser.py` | `fail`, `garbage` or `sleep`: how the stand-in for stack-analyser misbehaves |
| `GH_TOKEN`, `GITHUB_TOKEN` | `tests/llm_gateway.py` | A token to download a Mukade release |
| `PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH` | `viewer/test/browser.mjs` | The Chromium the viewer's browser test starts |
