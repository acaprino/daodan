# Cross-cutting · Secrets and masking

> **Role:** Single reference for secret and environment file classification, container placeholder rewriting, output masking, and the Secretlint boundary across models, MCP, CLI, and plugins.  
> **Contract:** [Pipeline contract](../../specs/pipeline-contract.md#common-services) · **Index:** [`docs/architecture/README.md`](../README.md) · **Related:** [`daodan.secrets`](../../../daodan/secrets/README.md) · [Container & Egress](container-and-egress.md) · [AI touchpoints](ai-touchpoints.md)

## Responsibility

Define one verifiable chain of custody for secrets across the entire analysis: leave no file of the project out for its name (owner's rule, 10 December 2026), strip real `.env` values before container execution and mask known values in kept container outputs, and run Secretlint fail-closed over every guarded text boundary leaving Daodan toward a model, MCP client, or persisted context artifact.

## Source modules and catalogs

| File | Role | Status |
|---|---|---|
| [`daodan/secrets/`](../../../daodan/secrets/README.md) | Says by name alone which files are environment files and which are published examples (`secret-files.json`, Linguist `Dotenv` via `daodan.formats`, `ENV_PATTERNS`, `classify`, `is_env_file`, `is_env_example`, `filter_env_paths`, `find_env_shell`). Opens no file and forbids none | Standalone (zero imports from `daodan.core`) |
| [`daodan/core/file_inventory.py`](../../../daodan/core/file_inventory.py), [`source_files.py`](../../../daodan/core/source_files.py) | Step 1 walk (`iter_walked`): every file of the perimeter, none left out for its name; `excluded` holds no `forbidden` entry | In `daodan/core/` |
| [`daodan/core/source_reader.py`](../../../daodan/core/source_reader.py), [`store_graph.py`](../../../daodan/core/store_graph.py) | Enforces perimeter and symlink checks (`_no_links`), and Secretlint masking on `source_reader` CLI output (`source_reader.main`) | In `daodan/core/` |
| [`daodan/core/container.py`](../../../daodan/core/container.py) | Copies every file of the perimeter (`copy_perimeter` / `carried`), rewrites `.env` files to placeholders (`dotenv_values`, `_named_copy`, fail-closed `named()`), and masks kept container logs/outputs (`masker`, `scrubbed`, `mask_row`) | In `daodan/core/` |
| [`daodan/core/secret_mask.py`](../../../daodan/core/secret_mask.py), `daodan/data/secretlintrc.json` | Runs SHA-256-pinned Secretlint `14.0.1` (recommended preset, 120 s timeout, directive neutralization via `_neutralize_directives`) fail-closed over prompts, MCP results, persisted context packets, and CLI reads | In `daodan/core/` + data |
| [`daodan/core/review_guard.py`](../../../daodan/core/review_guard.py), [`review_html.py`](../../../daodan/core/review_html.py) | PreToolUse read guard during `senior-review` sessions (`evaluate`, `scan_target`: the files Secretlint flags, none by name) and Secretlint masking of cited source lines in review HTML | In `daodan/core/` |

## Host classification

1. **No file is left out for its name or content (owner's rule, 10 December 2026):** what is in the project is in the project. The walk, the snapshot, the stack tool's perimeter, the source reader, the boxes and the review guard treat `secrets.rs`, `credentials.json`, `*.pem`, `.npmrc`, `*.tfvars` and `.env` as any other file. Whether the snapshot records a file is its kind (`source_files.is_inventory_path`), never a secret-sounding name; an environment file is recorded by its name, as a file with no language.
2. **Secretlint is the one detector:** a secret is masked where a text leaves for a model, an MCP client or a persisted context artifact (`secret_mask`, below). What its preset does not recognise (a password the project chose, such as `POSTGRES_PASSWORD=changethis`) passes unmasked.
3. **Environment files by name (`secrets.is_env_file`, `is_env_example`):** `.env`, `.env.*`, `.env-*`, `.env_*`, `.flaskenv`, `.flaskenv.*`, `*.env` (the last from Linguist's `Dotenv` entry in `daodan/formats/data/linguist-catalog.json`); an example is one whose deciding name segment is `example`, `sample`, `template` or `dist`. The name decides that the snapshot records the file, what the container does with its values (below) and which file `compose.env_examples` copies, never whether the host reads it.
4. **Texts are not scanned before the graph:** a file's text is read, hashed and indexed in full in `manifest.sqlite` and `retrieval.sqlite`; Secretlint runs where a text leaves. Running it before a text enters the graph is the owner's requirement of 10 December 2026, not built yet: its cost on a whole repository is not measured.

## Container environment protection and output masking

1. **Copy perimeter (`container.copy_perimeter`, `carried`):** the copy leaves no file out for its name or content (owner's rule, 10 December 2026: what is in the project is in the copy; a secret is masked where a text leaves for a model, `secret_mask`). A module named `secrets.rs`, a test's `*.pem`, an `.npmrc` and every `.env` file the perimeter walks are in it; what Git ignores, or a pruned dot-folder holds untracked, is not. The `.env` files feed the reader below.
2. **Placeholder rewrite (`dotenv_values`, `_named_copy`, `named()`):**
   - A dedicated reader container (`PROXY_IMAGE`, `--network none`, uid `65532`, no capabilities, 64 MiB, 16 PIDs) parses tracked `.env` files via `RESOLVE`. `dotenv_answer`, `_named_answer`, and `published` fail closed (`RuntimeError`) on non-zero exit or malformed/wrong-type JSON before any project phase starts.
   - For default runs (`real_env=False`) and BuildKit image builds (`_build_image_once`), `_named_copy` rewrites tracked non-example `.env` files in `copy-named.tar` to `./daodan-dotenv-<file_hex>-<name_hex>` placeholders before any project container starts. Empty values, boolean words, numbers of up to 5 digits (`UNMASKED`), comments, and published example files stay as written.
   - Blind `run_commands` runs rewrite tracked `.env` files via fail-closed `named()` (`-exec sh -c` over `secrets.find_env_shell`, handling escaped and multiline quotes); blind outputs are not masked. Only `run_commands(..., values=True)` (`daodan-dockerfile`, which runs no project code) opts in with `real_env=True` and writes `/daodan/state/dotenv-values.json` inside a proxied container.
3. **Output masking (`container.masker`, `scrubbed`, `mask_row`):** replaces known tracked `.env` values and user-typed `secret_env` values with `[<file>:<name>]` as exact strings across kept logs, text/JSON outputs, `cause`, and `commit_failed`. Artifacts (such as indexes) still containing raw secret bytes are discarded (`output_withheld`) rather than patched.
   - Values shorter than 4 characters mask only as whole words; booleans and ≤ 5-digit numbers are never masked (`mask_partial` names those variables).
   - **Not masked:** encoded or split forms, values also present in another tracked file, refused host names, the row's `command` field, `pinned` in `unstarted()`, gap rows from `container.declared`, and logs of interrupted runs.
4. **Environment and service-image caveats:** explicit `dotenv_env` and user-typed `secret_env` reach every proxied phase as `-e` arguments (and remain visible on the host in argv/`inspect` while the container lives). Service images containing `${NAME}` are filled from tracked `.env` values (`container.filled`) and pulled by the engine outside the proxy (`container.pin`), exposing the value to that registry.

## Secretlint boundary (models, MCP, CLI, and plugins)

Secretlint `14.0.1` (`secret_mask.VERSION`, SHA-256 verified on first use per process, `daodan/data/secretlintrc.json` recommended preset, 120 s timeout) runs fail-closed: when masking cannot run or would break JSON, nothing is sent or written.

- **Preset scope:** masks only formats the recommended preset recognizes (verified on Modal only for RSA private keys and `ghp_` tokens in `tests/test_codebase_map_host_programs.py`; plain passwords like `DB_PASSWORD=hunter2`, custom tokens, and secrets truncated by a range/size cap can pass).
- **Directive hardening:** `secret_mask.tool_result` and `review_guard` neutralize `secretlint-disable` directives before scanning (`_neutralize_directives`).

| Boundary | Status | Mechanism / details |
|---|---|---|
| App prompts & OpenAI tool results | Masked (fail-closed) | `llm_orchestrator.mask_prompt`, `App._tools` → `secret_mask.tool_result` |
| Black-box calls (`commands`, `runnable`, `module_commands`) | Masked (fail-closed) | `delegated_tasks._masked` → `secret_mask.tool_result` (`box_prompt_withheld` on failure) |
| MCP server results, errors & `daodan://project/live` | Masked (fail-closed) | `mcp_server._invoke` → `secret_mask.tool_result` (`{status: withheld}` on failure; marks `masked_secrets: <n>`) |
| Persisted context packets & `source_reader` CLI | Masked (fail-closed) | `context_packet.persist_packet` (raises `ValueError`), `source_reader.main` (exits `1` with `{status: withheld}`) |
| `review_html` cited source lines | Masked (partial) | `review_html.source_lines` calls `secret_mask.masked` without `_neutralize_directives`; reviewer fields (`review_html.article`) are unmasked |
| UI detection model (`ui_context._EngineUIModel`) | Masked (fail-closed); standalone `daodan ui detect` **unmasked** | `llm_orchestrator.mask_prompt` over `compact_prompt` of the `ui_context.build_packet` packet (keeps Dockerfile `ENV` lines and first `MAX_COMPOSE_CHARS` of Compose files; `ui_model_error` gap on failure); `daodan ui detect` (`daodan.ui.main` → `LlamaServerModel`) sends the packet unmasked through `mukade ask remote`, to a loopback endpoint unless `allow_remote` |
| Local embedding encoder (`embedding_worker`) | **Unmasked** | Local CPU ONNX with `HF_HUB_OFFLINE=1`; no Secretlint pass |
| Explorer HTTP routes (`visual.live_routes`) | **Unmasked** | Localhost URL + token returned by `codebase_map_ui`; responses bypass `secret_mask` |
| CLI utility outputs | **Unmasked** | `daodan delegate <name> --prompt`/`--input`, `daodan snapshot edit-impact`, `daodan modules brief` |
| Unchecked internal file readers | **Unchecked** | `flows.Source.lines` (hash check only), `code_graph.Index.line`/`tree` (no classifier/boundary check), `codebase_map_ui_done` (`MapService._ui_result` opens any project-relative JSON, `credentials.json` included) |
| On-disk journals & `.daodan` export | **Unmasked** | `pipeline-events.jsonl`, `container-runs.jsonl` (at most known `.env` mask; `command` unmasked), `.daodan` & `project_file.copy` (ConfigMap values, argv tokens) |
| External CLIs & assistant direct tools | **Outside Daodan** | `claude`/`codex` CLIs read own config; assistant's Read/Grep/Bash unguarded outside `senior-review` (`codebase-map` `.env` ban is prompt-only, `mechanical_wired = false`). During `senior-review`, `review_guard.evaluate` blocks flagged files instead of masking, never matches Bash, does not re-scan Grep targets changed after guard write, and fails open on non-Gap exceptions |

## Known secret holes

Container and egress isolation holes are tracked in [Container & Egress](container-and-egress.md#isolation-gaps-and-limits).

| Hole | Severity | Where in code | Smallest fix |
|---|---|---|---|
| Content is never scanned at inventory: a secret in any file is indexed in full and guarded only by Secretlint's preset where a text leaves | high | `source_files.iter_walked`, `confinement.read_source`, `retrieval._documents` | Run Secretlint before a text enters the graph (owner's requirement, 10 December 2026), after measuring its cost on a whole repository |
| `dotenv_env` and `secret_env` values still reach every proxied phase as `-e` | medium | `container.py` `run_once`, `exported` | Scope `dotenv_env`/`secret_env` to phases that declare them |
| A password the project chose (`POSTGRES_PASSWORD=changethis` in `.env`, `.netrc`, `.pgpass`, `*.tfvars`, `application.yml`) is no known token format: Secretlint's preset does not mask it and it can reach a model | medium | `daodan/data/secretlintrc.json`, `delegated_tasks.commands._tracked` | A Secretlint rule for generic `key=value` passwords |
| Example `.env` files are treated as public: values enter plans with `hidden: False` and stay out of container masks | medium | `secrets._is_env_example_lower`, `dynamic._example_files` | Run Secretlint on example values before planning; mask them in containers |
| Service image filled with a tracked `.env` value is pulled outside the proxy, sending the value to that registry | medium | `container.py` `filled`, `pin` | Refuse such images with a gap or check the host with `egress.decide` |
| Container output masks cover only exact strings; booleans, ≤ 5-digit numbers, encoded forms, refused hosts, `command`, and interrupted logs stay unmasked | medium | `container.py` `masker`, `mask_row`, `UNMASKED`; `egress.py` `collect` | Pass refused hosts and `pinned` through `hide`; mask logs in `finally` |
| `.daodan` keeps ConfigMap values and argv tokens unmasked, and export copies it as is | medium | `profile_flows._resolve_by_config_keys`, `project_rows.from_envelope`, `project_file.copy` | Store `host_label(val)` in conditions; run Secretlint over free-text columns on export |
| Standalone `daodan ui detect` sends the packet unmasked (the pipeline path masks it) | medium | `daodan/ui/__init__.py` `main`, `daodan/ui/llama.py` `LlamaServerModel.__call__` | Run `daodan ui detect` through `ui_context._EngineUIModel` (Secretlint fail-closed), since `daodan.ui` imports nothing from `daodan.core` |
| Assistant's own tools are unguarded; `review_guard` fails open on non-Gap errors and ignores Bash; `review_html` skips `_neutralize_directives` and prints reviewer fields unmasked | medium | `review_guard.evaluate`, `review_html.source_lines`, `review_html.article`, `plugins/codebase-map/hooks/hooks.json` | Catch all exceptions in the hook and exit 2; apply `secret_mask._neutralize_directives` in `review_html` |
| `daodan-dockerfile` writes every tracked `.env` value to `/daodan/state/dotenv-values.json` in a proxied run | low | `container.py` `named`, `DOTENV_VALUES`; `container_runner.py` `TOOLS` | Run that helper with `--network none` |
| Secret values are readable on the host while a run lives (`-e`, `--opt build-arg` argv, `inspect`); built image history is not verified | low | `container.py` `phase`, `_build_image_once` | Pass `--env-file` via a `0600` temp file |
| `container.named` keeps ≤ 5-digit numbers, so `APP_PORT=8080` from a real `.env` reaches the status plan's `port` | low | `container.named`, `plan._alternatives` | Document that short numeric and boolean values stay unhidden |
| Variable names of `.env` files are shown (values are not) | low | `dynamic.variables_of` | Documented behavior (names shown, values withheld) |
| Classifier tests run only manually on Modal, not in `verify.json` | low | `.github/verify.json` | Add `tests/test_secrets_module.py` and `tests/test_codebase_map_secret_files.py` to `verify.json` |
