# Module 03 · Stack recognition (`recognize_stack`)

> **Pipeline position:** Step 3 (`recognize_stack`, first step inside `pipeline.STEPS`)  
> **Guide:** [How Daodan Works](../how-daodan-works.md#step-3-of-8--recognize_stack-detect-build-tools-frameworks-and-services) · **Module index:** [`docs/modules/README.md`](README.md)

## Responsibility

Identify every framework, library, build tool, toolchain, and external service evidenced by the project's files, without executing project code or depending on Step 4's pre-map, so downstream steps know which build tools and framework introspectors to activate.

## Contract

| Aspect | Value |
|---|---|
| **Step ID** | `recognize_stack` (`RecognizeStack` in `daodan/core/pipeline/__init__.py`) |
| **Inputs** | Step 1 inventory (`inventory`: files, `excluded`, `perimeter`) |
| **Outputs** | `stack.json` (`daodan/stack/v1`): `found` technologies with evidence signs, `tools` (recognized build tools; `null` when the fork did not run, and then every source of Steps 4 and 5 runs), `ran` (the sources that ran), `checkers`, `gaps`, and the `inputs_digest` and `inventory_digest` it is bound to |
| **Executes project code** | Never (`EXECUTES = "no"`; reads files only, on Daodan's pinned Node outside the project) |
| **Failure policy** | Non-fatal (`WITHOUT = "the analysis goes on; scan again to recognize the technologies"`): logs cause/remedy and lets downstream steps continue |
| **Freshness** | `RecognizeStack.fresh` checks `stack_recognition.state` against the inventory digest, the root, the header's `excluded`, the registry, `stack_analyser.VERSION` and `SHA256`; a record whose fork run failed, or whose missing grammar is now present, is stale too; skips with `step.skipped` when fresh |

## Source modules and data catalogs

| File | Role | Status |
|---|---|---|
| [`daodan/core/stack_recognition.py`](../../daodan/core/stack_recognition.py) | Step owner: builds the tool perimeter (`perimeter`), runs the fork and host-mention scanner (`run`), normalizes evidence into signs (`found`), persists `stack.json` (`ensure`), exports `tools` and `found_ids` for Steps 4–5 | In `daodan/core/` |
| [`daodan/core/stack_analyser.py`](../../daodan/core/stack_analyser.py) | Manages the pinned `acaprino/stack-analyzer-daodan` release (`VERSION`, `URL`, `SHA256`), first-use download/verification into Daodan's shared folder, isolated invocation on Daodan's Node (`cli`, `node`, `run`, `catalogue`) | In `daodan/core/` |
| [`daodan/core/registry_hosts.py`](../../daodan/core/registry_hosts.py) | Matches URL hosts in source string literals (tree-sitter) and in JSON/YAML values (PyYAML composition, lockfiles skipped) against the registry's `hosts` (`check_hosts`); `stack_recognition.run` records them as `mentioned` signs | In `daodan/core/` |
| [`daodan/core/service_registry.py`](../../daodan/core/service_registry.py) | Pure-data lookup over `service-registry.json` (`load`, `entry_category`), with zero detection rules | In `daodan/core/` |
| [`daodan/core/registry_build.py`](../../daodan/core/registry_build.py) | Generates `service-registry.json` from the fork's catalogue, the CNCF Landscape (entries and sites), Simple Icons and Rune Brands (marks) and `registry-additions.json`, computes `support` (`full` / `partial` / `none`) and holds `READERS` | In `daodan/core/` |
| [`daodan/core/technologies.py`](../../daodan/core/technologies.py) | Downstream attribution (`technologies.json`, run at the end of Step 4): merges signs by source rules (`merge`) and assigns declared technologies to each module (`derive`, `ensure`) | In `daodan/core/` |
| `daodan/data/service-registry.json`, `registry-additions.json`, `marks/` | Pure-data catalog: canonical ID, name, `kind`, `category` (`framework`/`library`/`tool`/`service`), node type, site, SVG mark, UI `surface` (including `tui`, only on the entries that decide it), computed `support`, the origin `from` and, where a rule has them, the `hosts` that `registry_hosts` matches | Data catalog |

## The expanded `stack-analyser` fork

Daodan never maintains ad-hoc regexes in Python to guess frameworks or libraries. All technology recognition is delegated to [`acaprino/stack-analyzer-daodan`](https://github.com/acaprino/stack-analyzer-daodan), a fork of Specfy's `stack-analyser` expanded with Daodan's additional rules, build-tool coverage, and perimeter controls:

- `stack_analyser.VERSION = "1.27.6-daodan.9"` is pinned and verified by `SHA256` on first download into `<shared_engine_dir>/stack-analyser/<VERSION>/`.
- `package/dist/cli.mjs` runs on Daodan's pinned Node (`runtime.NODE_VERSION = "v22.23.4"`, verified against the SHA-256 digests pinned in `runtime.NODE_SHA256` and requiring ≥ 1 GiB free disk) inside a temporary working directory outside every project, with the caller's `NODE_*` environment variables stripped so `NODE_OPTIONS` or `NODE_PATH` cannot inject code (Daodan sets only its own cache variables).
- Before invoking the fork, `stack_recognition.perimeter` computes `skipDirs` (folders containing no snapshot files) and `ignore` (symlinks, Step 1 `excluded` paths, and forbidden/secret files); `stack_analyser.run` writes them to `perimeter.json` in its run folder and passes `--perimeter`. The fork never opens ignored or secret paths.

## Evidence model (signs)

Every recognized item carries structured provenance:

| Field | Meaning |
|---|---|
| `sign` | Proof kind: `package` (covers dependencies, Docker images, GitHub Actions, Terraform resources via `SIGN_OF`), `file`, `source`, `env`, `host` (`extension` proofs produce no sign) |
| `value` | Exact matched token (package name, image, filename, or URL host) |
| `path` / `line` | Project-relative file and 1-based line (or `null` when file-level) |
| `strength` | `declared` (real evidence) or `mentioned` (`env`/`host` hints, kept in `mentioned` and never promoted to module `technologies` or graph nodes) |
| `source` | `stack-analyser` or `registry_hosts` |
| `scan` | Only in `technologies.json`, added by `technologies.merge`: the pre-map `inputs_digest` of the scan that produced the sign (it lets a later scan keep the signs of a source that did not run) |

## Explicit gaps and edge cases

- If Node or the fork tarball cannot be downloaded or fails SHA-256 verification, the step finishes with `checker_failed` and `tools: null`, and remembers the failure in-process (`_remembered`) so subsequent scans do not stall retrying (remedy: restart Daodan once connectivity or disk is restored). Step 3 keeps no earlier sign: it is `technologies.merge`, at the end of Step 4, that keeps in `technologies.json` the signs of the source that did not run while their file exists, and says so with `signs_kept`.
- On a runtime failure (exit error, invalid JSON, or 300 s timeout), the step emits `checker_failed` without remembering it across scans, so changing inputs retries cleanly.
- Malformed evidence items are dropped and counted (`evidence_malformed`) while valid items remain.
- Other gap kinds of the step: `evidence_without_technology`, `evidence_outside_snapshot` (count and first paths), `host_values_unreadable`, `source_grammar_unavailable`.
- Unregistered technology IDs emit `not_in_registry` until `registry_build.py build` refreshes `service-registry.json`.
- If an `ignore` entry contains a drive letter or `..`, it is omitted with `perimeter_entry_left_out`, and any out-of-snapshot evidence is filtered out afterward.

## Handoffs

- **Upstream:** [01 · File Inventory](01-file-inventory.md).
- **Downstream:**
  - [Dynamic Planner & Router](dynamic-planner.md) feeds `stack.json`'s `tools` and `found_ids` into `CatalogRouter`.
  - [04 · Module Discovery](04-module-discovery.md) uses `tools` (`build-tools.json`) to gate build-tool adapters, then runs `technologies.ensure` to map recognized technologies onto discovered modules.
  - [05 · Entry Points](05-entry-points.md) uses `found_ids` (`registry_build.READERS`) to gate framework introspectors.
