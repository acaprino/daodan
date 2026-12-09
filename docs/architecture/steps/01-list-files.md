# Step 01 · `list_files` — File inventory

> **Pipeline position:** Step 1 (`list_files`, runs before `pipeline.STEPS` via `snapshot.read_project`)  
> **Guide:** [How Daodan Works](../../how-daodan-works.md#step-1-of-8--list_files-list-and-classify-project-files) · **Index:** [`docs/architecture/README.md`](../README.md) · **Related:** [`daodan.formats`](../../../daodan/formats/README.md) · [`daodan.secrets`](../../../daodan/secrets/README.md) · [Secrets & Masking](../services/secrets-and-masking.md)

## Responsibility

Walk the target repository once on the host, enforce the project perimeter and secret quarantine, classify each file's language and exclusion reason, and write an inventory-only SQLite store. Downstream modules read this inventory instead of walking the filesystem or guessing languages again.

## Contract

| Aspect | Value |
|---|---|
| **Step ID** | `list_files` |
| **Inputs** | Target directory (or single file) path; optionally `parse_results` (content the caller supplies) and the `progress` and `capture` callbacks |
| **Outputs** | Inventory rows `{path, size, mtime, raw_hash, language}` in SQLite (`reading: "not-started"`), plus header fields `schema`, `target`, `root`, `git`, `metrics`, `scope`, `unread`, `excluded` and, when there is something to say, `excluded_unknown` and `gaps`. Inside `snapshot.read_project` this inventory is a staged temporary file: Step 2 copies its header fields, `gaps` included, and (in a SQLite snapshot) its rows into the published snapshot (`snapshot._reading_of`, `snapshot._read_into`) |
| **Executes project code** | Never (host only; Git runs with `core.fsmonitor=false` and `core.hooksPath=/dev/null`) |
| **Failure policy** | Fatal: stops the run |
| **Downstream fingerprint** | `snapshot_store.inventory_digest`, computed on demand: the header's `schema`, `root`, `target` and `scope` plus every file's path, `raw_hash` and `language` (not `excluded`). A record that binds to it stores it (`premap.json`, the entry points record, the stack record) or folds it into its own inputs digest (`modules.json`: `modules._inputs_digest`) |

## Source modules and catalogs

| File | Role | Status |
|---|---|---|
| [`daodan/core/file_inventory.py`](../../../daodan/core/file_inventory.py) | Orchestrates the single walk (`write`), groups exclusions (`grouped`, `excluded`), expands collapsed forbidden folders (`forbidden_paths`), writes the inventory header (`SCHEMA = 1`) | In `daodan/core/` |
| [`daodan/core/tree_scope.py`](../../../daodan/core/tree_scope.py) | Single owner of the walk perimeter (`Perimeter`, `GIT_OPTIONS`, `DEPENDENCY_DIRS`, `READ_DOT_DIRECTORIES`, `program()`) | In `daodan/core/` |
| [`daodan/core/source_files.py`](../../../daodan/core/source_files.py) | Walk iterator (`iter_walked`), thin aliases to `daodan.secrets` (`is_forbidden`, `SECRET_NAME_GLOBS`), `MAX_FILE_BYTES`, Git attribute/binary queries (`git_attributes`, `git_binary`, `git_info`) | In `daodan/core/` |
| [`daodan/formats/`](../../../daodan/formats/README.md) | Format registry (`file-formats.json`), static YAML-only GitHub Linguist catalog (`linguist-catalog.json`), content-based disambiguation (`language-rules.toml`, `rules/header.py`, `rules/sql_rowtype.py`) | Standalone module (zero imports from `daodan.core`) |
| [`daodan/secrets/`](../../../daodan/secrets/README.md) | Single secret and environment file classifier (`secret-files.json`, Linguist `Dotenv`, entropy check for suspect names, optional content scanner hook) | Standalone module (zero imports from `daodan.core`) |

## Mechanics

1. `tree_scope.program()` resolves executables (`git`, `docker`, `uv`) only from absolute `PATH` entries, never from bare names or the current working directory (on Windows, `CreateProcess` searches the analyzed repo's CWD first). Every `git` invocation prepends `GIT_OPTIONS = ("-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null")` so repo-local Git configs cannot execute hooks or monitors on the host.
2. Below the target root, `tree_scope.Perimeter` never descends into:
   - paths ignored by Git (when inside a work tree that does not ignore the target itself);
   - dot-directories except project config folders listed in `READ_DOT_DIRECTORIES` of `daodan.formats` (`.config`, `.github`, `.maestro`, `.mise`);
   - dependency and build folders (`node_modules`, `dist`, `build`, `target`, `vendor`, `venv`, `__pycache__`: the whole list, owned by `daodan/formats/data/file-formats.json`);
   - symlinks and Windows junctions (never followed, whether the target exists or not).
3. Secret and environment quarantine delegates exclusively to [`daodan.secrets`](../../../daodan/secrets/README.md) (full classification rules, limits, and holes are in [Secrets & Masking](../services/secrets-and-masking.md)):
   - Files matching `.env`/credential patterns are classified as `forbidden` from their path alone and are never opened on the host.
   - Suspect names (`SECRET_NAME_GLOBS`: `*secret*`, `*credential*`) have their first 2 MiB (`secrets.MAX_SCAN_BYTES`) checked for high-entropy runs (≥ 20 chars) and become `forbidden` on hit or read error.
   - `file_inventory.forbidden_paths(store, root)` expands collapsed `folder/` forbidden entries (names only, no symlink crossed) for downstream readers such as Compose and profile discovery.
4. `daodan.formats.detect_language` delegates format lookup and content disambiguation to [`daodan/formats/`](../../../daodan/formats/README.md):
   - literal rules in `language-rules.toml` (e.g. `.ts` starting with XML → Qt translation, not TypeScript; Oracle keywords in `.sql` → PL/SQL);
   - structured rules in `formats/rules/` (`sql_rowtype.py` for `%TYPE`/`%ROWTYPE`; `header.py`, which uses the C/C++ tree-sitter AST and Objective-C directives to disambiguate `.h` files);
   - extension fallback across 17 parsed languages and 63 extensions: the extension's own language (`SOURCES` of `daodan.formats`, from the `languages` of `file-formats.json`).
5. `file_inventory.excluded` gives each walked path the first reason that holds of `vendored > generated > documentation`, else `binary`; a forbidden file, which the walk never yields, is always `forbidden`.

   `file_inventory.excluded` combines `.gitattributes` (`git check-attr`) with static Linguist path regexes, skipping `READ_DOT_DIRECTORIES` so `.github/` CI files stay visible; an attribute can also unset a reason (`-linguist-vendored`). Folders whose files share one reason collapse into a single `folder/` entry (`grouped`).
6. `unread` counts, by Linguist name and type, two groups of walked files no language reader reads:
   - files of a kind the snapshot does not record (`git grep -I` opens them to tell binary files, `source_files.git_binary`; Daodan itself reads only the first 2 MiB of one whose name speaks of secrets, `SECRET_NAME_GLOBS`);
   - inventoried files with `language: null` (documents, manifests, languages without a reader: hashed, not parsed).

   A file of a recorded kind that is left out as a gap is listed in `gaps` and is not counted in `unread`.
7. An inventory row is written only for the kinds `source_files.is_inventory_path` accepts.

## Explicit gaps and edge cases

- Oversized (`> MAX_FILE_BYTES`, 20,000,000 bytes) or unreadable files get no inventory row; `file_inventory.write` lists them as `file_too_large` / `file_unreadable` under `gaps` in the inventory header, which Step 2 copies into the published snapshot.
- If `git` cannot read `.gitattributes` or identify binary files, `excluded_unknown` explains why.
- A generated file is detected only via `.gitattributes` (`linguist-generated`): Linguist's Ruby `generated.rb` code is never executed.
- `excluded` is metadata for downstream consumers (such as `recognize_stack` and the UI): Step 2 still reads files in the inventory unless forbidden.

## Handoffs

- **Upstream:** Local repository path from CLI (`daodan snapshot write`), MCP (`codebase_map_create_run`), or App (`App._prepare`).
- **Downstream:**
  - [02 · `read_code`](02-read-code.md) reads the inventory's files in its order and language (C and C++ files are deferred until the others are read, for their include context: `_SnapshotPass.c_family`).
  - [03 · `recognize_stack`](03-recognize-stack.md) reads the inventory and exclusion perimeter (`stack_recognition.perimeter`).
  - [04 · `find_modules`](04-find-modules.md) binds `premap.json` and `modules.json` to `inventory_digest`.
