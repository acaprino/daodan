# Cross-cutting · Secrets and masking

> **Role:** Single reference for secret and environment file classification, container placeholder rewriting, output masking, and the Secretlint boundary across models, MCP, CLI, and plugins.  
> **Contract:** [`architettura.md`](../../specs/architettura.md#servizi-comuni) · **Index:** [`docs/architecture/README.md`](../README.md) · **Related:** [`daodan.secrets`](../../../daodan/secrets/README.md) · [Container & Egress](container-and-egress.md) · [AI touchpoints](ai-touchpoints.md)

## Responsibility

Define one verifiable chain of custody for secrets across the entire analysis: quarantine secret and environment files at host inventory, strip real `.env` values before container execution and mask known values in kept container outputs, and run Secretlint fail-closed over every guarded text boundary leaving Daodan toward a model, MCP client, or persisted context artifact.

## Source modules and catalogs

| File | Role | Status |
|---|---|---|
| [`daodan/secrets/`](../../../daodan/secrets/README.md) | Single standalone classifier (`secret-files.json`, Linguist `Dotenv` via `daodan.formats`, `ENV_PATTERNS`, `classify`, `is_forbidden`, `is_env_file`, `is_env_example`, `is_secret_for_model`, `filter_env_paths`, `find_env_shell`, local entropy check, unwired `content_scanner` hook). Used by `daodan.core` and `daodan.ui` | Standalone (zero imports from `daodan.core`) |
| [`daodan/core/file_inventory.py`](../../../daodan/core/file_inventory.py), [`source_files.py`](../../../daodan/core/source_files.py) | Applies `daodan.secrets` during Step 1 walk (`iter_walked`), records `forbidden` paths in `excluded`, and expands collapsed forbidden folders (`forbidden_paths`) without crossing symlinks | In `daodan/core/` |
| [`daodan/core/source_reader.py`](../../../daodan/core/source_reader.py), [`store_graph.py`](../../../daodan/core/store_graph.py) | Enforces perimeter, symlink checks (`_no_links` before `is_forbidden`), and Secretlint masking on `source_reader` CLI output (`source_reader.main`) | In `daodan/core/` |
| [`daodan/core/container.py`](../../../daodan/core/container.py) | Filters forbidden files in `copy_perimeter` / `carried`, rewrites tracked `.env` files to placeholders (`dotenv_values`, `_named_copy`, fail-closed `named()`), and masks kept container logs/outputs (`masker`, `scrubbed`, `mask_row`) | In `daodan/core/` |
| [`daodan/core/secret_mask.py`](../../../daodan/core/secret_mask.py), `daodan/data/secretlintrc.json` | Runs SHA-256-pinned Secretlint `14.0.1` (recommended preset, 120 s timeout, directive neutralization via `_neutralize_directives`) fail-closed over prompts, MCP results, persisted context packets, and CLI reads | In `daodan/core/` + data |
| [`daodan/core/review_guard.py`](../../../daodan/core/review_guard.py), [`review_html.py`](../../../daodan/core/review_html.py) | PreToolUse read guard during `senior-review` sessions (`evaluate`, `scan_target`) and Secretlint masking of cited source lines in review HTML | In `daodan/core/` |

## Host classification

1. **Name and path rules (`secrets.classify`):** decides without opening the file.
   - Environment files (`ENV_PATTERNS`): `.env`, `.env.*`, `.env-*`, `.env_*`, `.flaskenv`, `.flaskenv.*`, `*.env` (the last from Linguist's `Dotenv` entry in `daodan/formats/data/linguist-catalog.json`).
   - 36 `secret_files` globs (`credentials.*`, `secrets.*`, `.envrc`, `.envrc.*`, `*.pem`, `*.key`, `*.p12`, `id_rsa*`, `.npmrc`, `.netrc`, `*service-account*.json`, `*service_account*.json`, `*serviceaccount*.json`, `*.tfstate`, `*.tfvars`, `*.tfvars.json`, `*.jks`, …) and 4 `secret_paths` (`.aws/credentials`, `.kube/config`, `.docker/config.json`, `.gem/credentials`, matched only when the input includes a separator). Some ordinary files (`credentials.py`, `secrets.tf`, `id_rsa.pub`) are intentionally caught.
   - **Not caught by name:** uncatalogued config files such as `env.yml`, `env.production`, `dev.env.json`, `application.yml`, `application.properties`, `appsettings*.json`, `settings.xml`, and `.yarnrc.yml`. They are inventoried, copied into containers, and can be sent whole by `box_commands._tracked`, guarded only by Secretlint.
2. **Example environment files (`secrets.is_env_example`, `secrets.is_secret_for_model`):** files whose deciding name segment is `example`, `sample`, `template`, or `dist` stay `forbidden` in the inventory, but Daodan treats their values as public on the strength of the filename. They enter `codebase_map_status` plans with `hidden: False`, are read on the host by `container.parse_dotenv` and `boxes/module_commands.py`, and stay out of container masks unless a value also appears in a real `.env`.
3. **Suspect names (`*secret*`, `*credential*`):** opened on the host and scanned over their first 2 MiB (`secrets.MAX_SCAN_BYTES`). Forbidden only when holding a ≥ 20-character token run with Shannon entropy ≥ 4.5 bits/char (3.0 for all-hex) or when unreadable. Misses 20–22-char non-hex tokens (such as AWS access key IDs), plain passwords, UUID / `0x`-prefixed hex keys, UTF-16 files, bytes past 2 MiB, and ordinary files inside a `secrets/` folder.
4. **Content scanning is unwired:** no production caller passes `content_scanner` to `secrets.classify` (even though its docstring mentions it). Secrets in ordinarily named files (`settings.py`, `config.yml`, Compose `environment:`, Dockerfile `ENV`) are read, hashed, and indexed in full in `manifest.sqlite` and `retrieval.sqlite`.
5. **Label vs. barrier and symlink safety:** `secrets.is_forbidden` is a label; callers decide enforcement. `file_inventory.forbidden_paths(store, root)` expands collapsed `folder/` forbidden entries (names only, never crossing symlinks) for `premap/compose.py` and `premap/profiles.py`. `source_reader` (`_source_path`, `graph_packet`) and `store_graph._preflight` check `_no_links` before calling `is_forbidden(name, path)` so symlinks are never opened for entropy checks; hard links and renamed copies still bypass name checks.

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
| Black-box calls (`commands`, `runnable`, `module_commands`) | Masked (fail-closed) | `boxes._masked` → `secret_mask.tool_result` (`box_prompt_withheld` on failure) |
| MCP server results, errors & `daodan://project/live` | Masked (fail-closed) | `mcp_server._invoke` → `secret_mask.tool_result` (`{status: withheld}` on failure; marks `masked_secrets: <n>`) |
| Persisted context packets & `source_reader` CLI | Masked (fail-closed) | `context_packet.persist_packet` (raises `ValueError`), `source_reader.main` (exits `1` with `{status: withheld}`) |
| `review_html` cited source lines | Masked (partial) | `review_html.source_lines` calls `secret_mask.masked` without `_neutralize_directives`; reviewer fields (`review_html.article`) are unmasked |
| UI detection model (`ui_context.build_packet`) | **Unmasked** | Name-filtered only; keeps Dockerfile `ENV` lines and first 1,600 chars of Compose files; `urllib` honours `http_proxy` and keeps API key across redirects |
| Local embedding encoder (`embedding_worker`) | **Unmasked** | Local CPU ONNX with `HF_HUB_OFFLINE=1`; no Secretlint pass |
| Explorer HTTP routes (`visual.live_routes`) | **Unmasked** | Localhost URL + token returned by `codebase_map_ui`; responses bypass `secret_mask` |
| CLI utility outputs | **Unmasked** | `daodan box <name> --prompt`/`--input`, `daodan snapshot edit-impact`, `daodan modules brief` |
| Unchecked internal file readers | **Unchecked** | `flows.Source.lines` (hash check only), `code_graph.Index.line`/`tree` (no classifier/boundary check), `codebase_map_ui_done` (`MapService._ui_result` opens any project-relative JSON, `credentials.json` included) |
| On-disk journals & `.daodan` export | **Unmasked** | `pipeline-events.jsonl`, `container-runs.jsonl` (at most known `.env` mask; `command` unmasked), `.daodan` & `project_file.copy` (ConfigMap values, argv tokens) |
| External CLIs & assistant direct tools | **Outside Daodan** | `claude`/`codex` CLIs read own config; assistant's Read/Grep/Bash unguarded outside `senior-review` (`codebase-map` `.env` ban is prompt-only, `mechanical_wired = false`). During `senior-review`, `review_guard.evaluate` blocks flagged files instead of masking, never matches Bash, does not re-scan Grep targets changed after guard write, and fails open on non-Gap exceptions |

## Known secret holes

Container and egress isolation holes are tracked in [Container & Egress](container-and-egress.md#isolation-gaps-and-limits).

| Hole | Severity | Where in code | Smallest fix |
|---|---|---|---|
| Content is never scanned at inventory: a secret in an ordinary file is indexed in full and guarded only by Secretlint's preset | high | `source_files.iter_walked`, `secrets.classify`, `retrieval._documents` | Pass a Secretlint `content_scanner` in `iter_walked`, or add a generic key=value rule |
| `dotenv_env` and `secret_env` values still reach every proxied phase as `-e` | medium | `container.py` `run_once`, `exported` | Scope `dotenv_env`/`secret_env` to phases that declare them |
| Uncatalogued config files (`env.yml`, `env.production`, `dev.env.json`, `application.yml`, `appsettings*.json`, `settings.xml`, `.yarnrc.yml`) are not blocked by name | medium | `daodan/secrets/data/secret-files.json`, `secrets.classify`, `box_commands._tracked` | Wire `content_scanner` for non-source config files |
| Example `.env` files are treated as public: values enter plans with `hidden: False` and stay out of container masks | medium | `secrets._is_env_example_lower`, `dynamic._example_files` | Run Secretlint on example values before planning; mask them in containers |
| Service image filled with a tracked `.env` value is pulled outside the proxy, sending the value to that registry | medium | `container.py` `filled`, `pin` | Refuse such images with a gap or check the host with `egress.decide` |
| Container output masks cover only exact strings; booleans, ≤ 5-digit numbers, encoded forms, refused hosts, `command`, and interrupted logs stay unmasked | medium | `container.py` `masker`, `mask_row`, `UNMASKED`; `egress.py` `collect` | Pass refused hosts and `pinned` through `hide`; mask logs in `finally` |
| `.daodan` keeps ConfigMap values and argv tokens unmasked, and export copies it as is | medium | `profile_flows._resolve_by_config_keys`, `project_rows.from_envelope`, `project_file.copy` | Store `host_label(val)` in conditions; run Secretlint over free-text columns on export |
| UI model prompt is unmasked, honours `http_proxy`, and keeps the API key across redirects | medium | `daodan/ui/llama.py` `LlamaServerModel`, `ui_context.build_packet` | `build_opener(ProxyHandler({}), SafeRedirectHandler)`; mask with `secret_mask` |
| Assistant's own tools are unguarded; `review_guard` fails open on non-Gap errors and ignores Bash; `review_html` skips `_neutralize_directives` and prints reviewer fields unmasked | medium | `review_guard.evaluate`, `review_html.source_lines`, `review_html.article`, `plugins/codebase-map/hooks/hooks.json` | Catch all exceptions in the hook and exit 2; apply `secret_mask._neutralize_directives` in `review_html` |
| `daodan-dockerfile` writes every tracked `.env` value to `/daodan/state/dotenv-values.json` in a proxied run | low | `container.py` `named`, `DOTENV_VALUES`; `container_runner.py` `TOOLS` | Run that helper with `--network none` |
| Secret values are readable on the host while a run lives (`-e`, `--opt build-arg` argv, `inspect`); built image history is not verified | low | `container.py` `phase`, `_build_image_once` | Pass `--env-file` via a `0600` temp file |
| `container.named` keeps ≤ 5-digit numbers, so `APP_PORT=8080` from a real `.env` reaches the status plan's `port` | low | `container.named`, `plan._alternatives` | Document that short numeric and boolean values stay unhidden |
| `daodan box commands <input.json> --root DIR` reads and sends any file the input lists, `.env` included | low | `boxes/commands.py` `project` | Filter `project().files` with `secrets.is_forbidden` |
| Paths of forbidden files and variable names of tracked `.env` files are shown (values are not) | low | `file_inventory.excluded`, `container._withheld`, `dynamic.variables_of` | Documented behavior (names/paths shown, values withheld) |
| Classifier tests run only manually on Modal, not in `verify.json` | low | `.github/verify.json` | Add `tests/test_secrets_module.py` and `tests/test_codebase_map_secret_files.py` to `verify.json` |
