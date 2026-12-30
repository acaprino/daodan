# Step 01 · `list_files` — File inventory

[← Architecture](../README.md) · [L3 · Pipeline 1 of 9](../../README.md#l3--architecture) · [Read code →](02-read-code.md)

> **Pipeline position:** Step 1 (`list_files`, runs before `pipeline.STEPS` via `snapshot.read_project`)  
> **Guide:** [How Daodan Works](../../overview/how-daodan-works.md#step-1-of-9--list_files-list-and-classify-project-files) · **Index:** [`docs/architecture/README.md`](../README.md) · **Related:** [`daodan.formats`](../../../daodan/formats/README.md) · [`daodan.secrets`](../../../daodan/secrets/README.md) · [Secrets & Masking](../services/secrets-and-masking.md)

## Responsibility

Walk the target once on the host, inside the project [perimeter](../../concepts/glossary.md), and write the
inventory: one row per file with its size, hash and language, and a header that says what the walk left out and
which files are not the project's own code. Every later step reads this inventory instead of walking the tree or
detecting a language again. What the inventory is and who reads it is in the
[data model](../../concepts/data-model.md).

The inventory includes `.nix` and `.pbxproj` as file-level documents.
Step 3 reads [build tool evidence](../../../benchmarks/stack-coverage/build-tools.md)
from these files. Step 2 does not extract code symbols from them.

## Contract

| Aspect | Value |
|---|---|
| **Step ID** | `list_files` (`file_inventory.write`) |
| **Reads** | The target directory, or a single file; optionally `parse_results` (content the caller supplies) and the `progress` and `capture` callbacks |
| **Writes** | A SQLite store with inventory rows `{path, size, mtime, raw_hash, language}` in walk order and no file entries. Header: `schema` (`file_inventory.SCHEMA = 1`), `target`, `root`, `git`, `metrics`, `scope`, `unread`, `excluded`, `reading: "not-started"` and, when there is something to say, `excluded_unknown` and `gaps` |
| **Executes project code** | Never. Git runs on the host with `tree_scope.GIT_OPTIONS` ([ADR](../../adr/2026-12-11-keep-git-and-host-programs-from-running-code-the-checkout-names.md)) |
| **Failure policy** | Fatal: a target that does not exist, or a store that cannot be written, stops the run. One file that cannot be read is a gap, not a failure |
| **Atomicity** | The store is written beside `out` and published with `os.replace`. Inside `snapshot.read_project` the inventory is a staged temporary file, removed at the end: only the reading publishes ([ADR](../../adr/2026-12-11-publish-the-snapshot-once-after-two-staged-writes.md)) |
| **Fingerprint** | `snapshot_store.inventory_digest`, computed on demand: the header's `schema`, `root`, `target` and `scope`, and each file's path, `raw_hash` and `language`. `excluded` is not part of it |

### Contract departures

None: the step matches [`pipeline-contract.md`](../../specs/pipeline-contract.md#the-nine-steps).

## Mechanics

| Module | Role |
|---|---|
| [`daodan/core/file_inventory.py`](../../../daodan/core/file_inventory.py) | The single walk (`write`), the reasons a file is not the project's own code (`excluded`, `grouped`), the header |
| [`daodan/core/tree_scope.py`](../../../daodan/core/tree_scope.py) | The perimeter (`Perimeter`), `GIT_OPTIONS`, `program()` |
| [`daodan/core/source_files.py`](../../../daodan/core/source_files.py) | The walk iterator (`iter_walked`), the kinds of file recorded (`is_inventory_path`), `MAX_FILE_BYTES`, the Git queries (`git_attributes`, `git_binary`, `git_info`), `scope_record` |
| [`daodan/formats/`](../../../daodan/formats/README.md) | The format register (`file-formats.json`), the file names Stack Analyzer's rules give (`stack-analyzer-files.json`), the static Linguist catalog (`linguist-catalog.json`), language detection (`language-rules.toml`, `rules/`). It imports nothing from `daodan.core` ([ADR](../../adr/2026-12-11-keep-the-file-format-register-independent-of-daodan-core.md)) |
| [`daodan/secrets/`](../../../daodan/secrets/README.md) | Says by name which files are environment files (`is_env_file`); it forbids none |

1. **Host programs.** `tree_scope.program()` resolves `git`, `docker` and `uv` only from absolute `PATH` entries, never
   from a bare name or the working directory. Every Git command line starts with
   `GIT_OPTIONS = ("-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null")`.
2. **Perimeter.** `Perimeter.walk` never descends into:
   - a path Git ignores. Git is asked (`git ls-files --others --ignored --exclude-standard --directory`), never
     imitated, and only when a work tree holds the target and does not itself ignore it; otherwise
     `scope.git_ignore` is `unavailable` and no ignore rule applies;
   - a dot directory outside `READ_DOT_DIRECTORIES`. This set combines the configuration folders in the format
     register with the folder names the scanner exports. Git exclusions and link checks still apply.
   - a dependency or build folder in `_PRUNABLE_DIRS` (`__pycache__`, `build`, `dist`, `node_modules`, `target`,
     `venv`), unless Git answered, tracks a file in it and Linguist does not call it vendored
     (`Perimeter._committed`). The walk includes a committed `src/build/` or `build/package/` in that case.
     The project's `.gitattributes` can set or unset the label with
     `linguist-vendored`. Otherwise Linguist's expressions apply from the work tree's top. Without Git the
     name prunes. The walk allows `vendor/` even without Git so bundled sources can supply evidence.
     The format register still identifies it as a dependency location for attribution.

     **Example.** The project commits `src/build/pack.py`, a script its authors wrote, so Daodan lists it and later
     steps read it. The `build/` folder at the top holds compiled output that nobody committed, and its files are left
     out. If the name alone decided, the script would vanish from the map with them.

   - a symbolic link or a Windows junction, whether or not its target exists.

     **Example.** The shop commits `.storybook/main.ts` and `docs/orders.py`, a link to `api/orders.py`.
     The scanner names `.storybook/`, so Daodan records `main.ts`. The header lists the link as skipped.

   `source_files.scope_record` writes what was pruned into the header's `scope`: the dot directories, the dependency
   and build folders Git does not ignore, the links and the count of ignored paths.
3. **Which files get a row.** `source_files.is_inventory_path` accepts a file by its kind: a source extension, a
   document, a presentation file, a stack source, a build file or manifest, a file without extension in a build
   folder, a file a rule or reader of Stack Analyzer names, and an environment file by its name (`secrets.ENV_PATTERNS`: `.env`, `.env.*`, `.env-*`, `.env_*`, `.flaskenv`,
   `.flaskenv.*`, and Linguist's `*.env`). A name that suggests a secret does not exclude a file.
   The manifest list includes the exact names `Podfile` and `Podfile.lock` for CocoaPods.
   Both remain file-level inputs. Inventory reads the files without evaluating Ruby, declaring a
   build unit or resolving any pod versions. Another lockfile gets a row when the register or a rule of
   Stack Analyzer names it.
   The [content checks](../services/secrets-and-masking.md#environment-files-by-name) apply when the
   source reader, command discovery or Kiri uses it.

   A file a rule of Stack Analyzer matches by its name gets a row too (`source_files.is_stack_file`), whatever
   the register says of its kind: one of the rules' exact file names (`nginx.conf`, `Rakefile`), a last suffix or
   a compound one among their extensions, with its case (`.hs`, `.rs.in`), or one of their file-name
   expressions (`shop.Caddyfile`). The names are data,
   [`stack-analyzer-files.json`](../../../daodan/formats/data/stack-analyzer-files.json), written by
   `daodan formats scanner` from the release's `--inventory` export
   ([ADR](../../adr/2026-12-30-take-inventory-inputs-from-stack-analyzer-rules-and-readers.md)). The row has `language: null`
   unless a reader of Daodan's reads that kind. The release tests some expressions on the path from the
   project's root; step 1 tries each on the name and on every trailing part of the path, so it can record a file
   the rule then does not match, and never leaves out one it does.

   **Example.** The shop keeps `docker/nginx.conf` and `docker/redis.conf`. The register holds no `.conf`. nginx's
   rule names `nginx.conf`, so that file gets a row, step 3 hands it to Stack Analyzer and nginx is in the stack.
   No rule names `redis.conf`: it gets no row, and the header counts it under `unread`.

   **Example.** The shop has `api/Dockerfile.dev` with `FROM redis:7` and a separate `Gemfile.lock`.
   The readers select both files, so the inventory records their hashes. Stack Analyzer can now read the image
   and the locked gems. A backup called `Gemfile.lock.bak` stays outside this selection.
4. **Row.** The file is read once through `confinement.read_source` (a regular file only, up to `MAX_FILE_BYTES`),
   hashed with SHA-256, and its language detected on the decoded text with line ends normalized to `\n`.
5. **Language.** `daodan.formats.detect_language` applies, in order, the literal rules of `language-rules.toml` (a
   `.ts` file that starts as XML is a Qt translation, not TypeScript; Oracle keywords make a `.sql` file PL/SQL), the
   structured rules of `formats/rules/` (`sql_rowtype.py` for `%TYPE` and `%ROWTYPE`; `header.py`, which reads a `.h`
   file with the C and C++ tree-sitter grammars and Objective-C directives), then the extension's own language:
   63 extensions over 17 languages (`SOURCES`). A row with `language: null` is hashed and never parsed.

   **Example.** `web/shop_it.ts` has the ending of a TypeScript file, and it holds the shop's Italian texts in XML.
   Daodan looks at how the file begins, gives it no language and does not parse it. Going by the ending alone, you
   would read about a broken TypeScript file that is not TypeScript at all.

6. **`excluded`.** `file_inventory.excluded` gives each walked path the first applicable reason in the order
   `binary`, `generated`, `documentation`, `vendored`. A reason holds when `.gitattributes` sets `linguist-vendored`,
   `linguist-generated` or `linguist-documentation` (`git check-attr`), or when Linguist's static path expressions
   match; an attribute can also unset a reason. Expressions that match a folder of `READ_DOT_DIRECTORIES` are left
   out, so CI files under `.github/` stay the project's own. A generated file is known only from `.gitattributes`
   ([ADR](../../adr/2026-11-27-detect-generated-files-only-from-gitattributes.md),
   [ADR](../../adr/2026-11-27-use-github-linguist-only-as-pinned-static-data.md)). `binary` is what `git grep -I`
   tells. A dependency folder the walk pruned and Git does not ignore is named by the same rules. A folder whose
   files all share one reason collapses into one `folder/` entry (`grouped`).

   **Example.** A comment at the top of `api/orders_pb2.py` says that a tool wrote it, and Daodan still counts it as
   the project's own code. `web/client.ts` counts as generated, because `.gitattributes` says so. To give the first
   file the same label, mark it there too.

   The path-based documentation label exempts Python dependency inputs directly under a top-level
   `doc/`, `docs/` or `documentation/` folder. This covers `pyproject.toml`, `uv.lock` and pip requirements
   files. Explicit attributes and binary detection still apply. Prose and examples below the folder
   keep their labels. See the [three documentation projects](../../../benchmarks/stack-coverage/ownership.md).
7. **`unread`.** The header counts, by Linguist name and type, the walked files no language reader reads: files of a
   kind the snapshot does not record, and inventoried files with `language: null`. A suffix that several languages
   list stays under the suffix with its `candidates`.
8. **`git`.** `source_files.git_info` records commit, branch, `dirty` and `repository`, the repository's name at its
   origin. Where a tracked file declares a Git filter, or Git does not say, `git status` is not run and `dirty` is `null`
   with `dirty_unknown`.

   **Example.** The shop was cloned from `https://jane:word@host.example/example/shop.git`. The header says
   `example/shop`. The host, the user and the password are left out. A clone of a folder of this machine has no name.

Step 2 reads every inventoried file. A `vendored` label affects language statistics and records a dependency's
origin in [the stylesheet graph](05-link-calls.md). The file still supplies declarations and references.
Steps 3 and 9 retain evidence from these files, including JavaScript and CSS in `vendor/` and manifests under
`cache/`. The usual ignore, link, format, size and readability checks still apply.

**Example.** The shop keeps a copy of a library in `vendor/widget/widget.js`. The label `vendored` says that somebody
else wrote it. The label hides nothing: Daodan still reads the function `draw` in that file, so a call from the shop
into the copy has somewhere to arrive.

Every reader that holds the inventory against the tree (`snapshot.compare_files`, the lexical index, scope selection,
the semantic map, the scope confirmation) asks `file_inventory.inventoried_paths`: the walk less what this step leaves
out as a gap. A file over the size limit is a gap, never a change of the tree.

## Gaps

The gaps are in the header's `gaps`; the record of a gap is described in [Gaps](../../concepts/gaps.md).

| Kind | Cause |
|---|---|
| `file_too_large` | The file exceeds `MAX_FILE_BYTES` (20,000,000 bytes): no row |
| `file_unreadable` | The file could not be read, or is not a regular file: no row |
| `file_name_not_utf8` | The file's name is not UTF-8: no row, the name is written with escapes |
| `directory_unreadable` | A directory could not be listed: its files are not inventoried |

[Gap kinds](../../reference/gap-kinds.md#before-the-pipeline-list_files-and-read_code) has the example of a file over
the size limit.

Not a gap record, but said in the header: `excluded_unknown` gives the cause when Git could not read the attributes or
tell binary files apart.

## Handoffs

- [02 · `read_code`](02-read-code.md) reads the inventory's files in its order and language, and copies its header
  fields, `gaps` included, into the snapshot.
- [03 · `recognize_stack`](03-recognize-stack.md) reads the rows and `excluded` to build the scanner's perimeter.
- [04 · `find_modules`](04-find-modules.md) binds `premap.json` to `inventory_digest`, folds it into the inputs digest
  of `modules.json`, and restates the header's `excluded`, `excluded_unknown` and `gaps` in the pre-map.
- The callers are the CLI (`daodan snapshot write`), MCP and the App: see
  [Pipeline orchestration](../services/pipeline-orchestration.md).

---

[Reading guide](../../README.md#l3--architecture) · [How does Daodan read the files? →](02-read-code.md)
