# Step 03 · `recognize_stack` — Stack recognition

> **Pipeline position:** Step 3 (`recognize_stack`, first step inside `pipeline.STEPS`)  
> **Guide:** [How Daodan Works](../../overview/how-daodan-works.md#step-3-of-8--recognize_stack-detect-build-tools-frameworks-and-services) · **Index:** [`docs/architecture/README.md`](../README.md)

## Responsibility

Identify every framework, library, build tool, toolchain, and external service evidenced by the project's files, without executing project code or depending on Step 4's pre-map, so downstream steps know which build tools and framework introspectors to activate.

## Contract

| Aspect | Value |
|---|---|
| **Step ID** | `recognize_stack` (`RecognizeStack` in `daodan/core/pipeline/__init__.py`) |
| **Inputs** | Step 1 inventory (`inventory`: the listed files with their `raw_hash` and `language`, the `root`, and the header's `excluded`) |
| **Outputs** | `stack.json` (`daodan/stack/v2`): `found` technologies with evidence signs, `tools` (recognized build tools; `null` when the fork did not run, and then every source of Steps 4 and 5 runs), `ran` (the sources that ran), `checkers`, `gaps`, and the `inputs_digest` and `inventory_digest` it is bound to |
| **Executes project code** | Never (`EXECUTES = "no"`; reads files only, on Daodan's pinned Node outside the project) |
| **Failure policy** | Non-fatal (`WITHOUT = "the analysis goes on; scan again to recognize the technologies"`): an error the step does not foresee is logged with cause/remedy and downstream steps continue; a failure of the fork is a `checker_failed` gap in the record. Only a snapshot store that cannot be read stops the run here (`StepFailed`, `step.failed`) |
| **Freshness** | `RecognizeStack.fresh` checks `stack_recognition.state` against the inventory digest, the root, the header's `excluded`, the registry, the record's schema, `stack_analyser.VERSION` and `SHA256`; a record whose fork run failed (unless this process remembers a failed install), or whose missing grammar is available, is stale too; skips with `step.skipped` when fresh |

## Source modules and catalogs

| File | Role | Status |
|---|---|---|
| [`daodan/core/stack_recognition.py`](../../../daodan/core/stack_recognition.py) | Stages verified inventory files, runs the scanner and host-mention check, records evidence and gaps in `stack.json`, and exposes `tools` and `found_ids` to Steps 4–5 | In `daodan/core/` |
| [`daodan/core/stack_analyser.py`](../../../daodan/core/stack_analyser.py) | Manages the pinned `acaprino/stack-analyzer-daodan` release (`VERSION`, `URL`, `SHA256`), first-use download/verification into Daodan's shared folder, isolated invocation on Daodan's Node (`cli`, `node`, `run`, `catalogue`) | In `daodan/core/` |
| [`daodan/core/registry_hosts.py`](../../../daodan/core/registry_hosts.py) | Matches URL hosts in source string literals (tree-sitter) and in JSON/YAML values (PyYAML composition; the `LOCKFILES` names are skipped) against the registry's `hosts` (`check_hosts`); `stack_recognition.run` records them as `mentioned` signs | In `daodan/core/` |
| [`daodan/core/service_registry.py`](../../../daodan/core/service_registry.py) | Pure-data lookup over `service-registry.json` (`load`, `entry_category`), with zero detection rules | In `daodan/core/` |
| [`daodan/core/registry_build.py`](../../../daodan/core/registry_build.py) | Generates `service-registry.json` from the fork's catalogue, the CNCF Landscape (entries and sites), Simple Icons (marks), Rune Brands (sites and marks) and `registry-additions.json`, computes `support` (`full` / `partial` / `none`) and holds `READERS`; `check` refuses signs in an entry or an addition, since the rules are the fork's | In `daodan/core/` |
| [`daodan/core/technologies.py`](../../../daodan/core/technologies.py) | Downstream attribution (`technologies.json`, run in Step 4): merges signs by source rules (`merge`) and assigns declared technologies to each module (`derive`, `ensure`) | In `daodan/core/` |
| `daodan/data/service-registry.json`, `registry-additions.json`, `marks/` | Pure-data catalog: canonical ID, name, `kind`, `category` (`framework`/`library`/`tool`/`service`), node type, site, SVG mark, UI `surface` (including `tui`, only on the entries that decide it), computed `support`, the origin `from` and, where a rule has them, the `hosts` that `registry_hosts` matches. The registry only names: it holds no detection rule. `registry-additions.json` adds entries and their names, kinds, types, sites, categories, surfaces and marks, never signs | Data catalog |

## Mechanics

### The `stack-analyser` fork

Only [`acaprino/stack-analyzer-daodan`](https://github.com/acaprino/stack-analyzer-daodan) recognizes frameworks, libraries, build tools and services, in the fast scan (`fast_scan`: no container commands) and the full scan alike; `registry_hosts` adds only `mentioned` signs ([Recognize technologies only with the pinned stack-analyser fork](../../adr/2026-11-21-recognize-technologies-only-with-the-stack-analyser-fork.md), [Recognize the stack first, from the inventory alone](../../adr/2026-11-27-recognize-the-stack-first-from-the-inventory-alone.md)). It is a fork of Specfy's open-source `stack-analyser` with Daodan's additional rules; what it adds to the upstream tool is registered in [`docs/upstream-gaps.md`](../../upstream-gaps.md).

- Daodan pins the fork release `stack_analyser.VERSION` and verifies its SHA-256 (`stack_analyser.SHA256`) on first download into `engines/stack-analyser/<VERSION>/` of Daodan's shared folder (`engine_tools.shared_engine_dir`: `DAODAN_SHARED_DIR`, or `Daodan` in the per-user cache folder, `daodan` outside Windows).
- `package/dist/cli.mjs` runs on Daodan's pinned Node (`runtime.NODE_VERSION = "v22.23.4"`, verified against the SHA-256 digests pinned in `runtime.NODE_SHA256` and requiring ≥ 1 GiB free disk) inside a temporary working directory outside every project, with the caller's `NODE_*` environment variables stripped so `NODE_OPTIONS` or `NODE_PATH` cannot inject code (Daodan sets only its own cache variables).
- What the fork skips reaches it as `perimeter.json`, passed with `--perimeter` (`stack_recognition.perimeter`). `skipDirs` names the folders that hold no inventoried file, which the fork skips by name at every depth; such a folder that shares its name with a folder holding inventoried files goes by path to `ignore` instead, as do every link and every path the inventory header's `excluded` names. An `ignore` entry the fork would refuse (a drive letter or a `..` segment) is left out and recorded as `perimeter_entry_left_out`: the fork enters that path, and the evidence outside the inventory is dropped afterwards.
- The fork reads a private temporary copy of the inventoried files, each checked against its inventory hash. A file that cannot be staged (no hash, bytes changed since the inventory, unreadable, over `source_files.MAX_FILE_BYTES`, or past the copy's 512 MiB budget, `MAX_STACK_COPY_BYTES`) stops the whole fork run: the record gets `checker_failed` and `tools: null`, and the host-mention check still runs.

### Evidence model (signs)

Every recognized item carries structured provenance:

| Field | Meaning |
|---|---|
| `sign` | `package` (dependencies, Docker images, GitHub Actions and Terraform resources), `file`, `source`, `env`, `host`, or `extension` with a matching file in the inventory |
| `value` | Exact matched token (package name, image, filename, or URL host) |
| `path` / `line` | Project-relative file and 1-based line (or `null` when file-level) |
| `strength` | `declared` (real evidence) or `mentioned` (`env`/`host` hints, kept in `mentioned` and never promoted to module `technologies` or graph nodes) |
| `source` | `stack-analyser` or `registry_hosts` |
| `scan` | Only in `technologies.json`, added by `technologies.merge`: the pre-map `inputs_digest` of the scan that produced the sign; a sign kept from an earlier scan, because its source did not run, keeps its own, and `signs_kept` lists those `scans` |

For example, a Maven module whose `pom.xml` declares `org.springframework.boot:spring-boot-starter-web` gives the entry `spring-boot` a `declared` sign at that file and line, and Step 4 attributes Spring Boot to that module only; the same artifact under another group gives no `spring-boot` sign.

## Explicit gaps and edge cases

- If Node or the fork tarball cannot be downloaded or fails SHA-256 verification, the step finishes with `checker_failed` and `tools: null`, and remembers the failure in-process (`_remembered`) so subsequent scans do not stall retrying (remedy: restart Daodan once connectivity or disk is restored). Step 3 keeps no earlier sign: it is `technologies.merge`, in Step 4, that keeps in `technologies.json` the signs of the source that did not run while their file exists and the pre-map does not leave it out, and says so with `signs_kept`.
- On a runtime failure (exit error, invalid JSON, or 300 s timeout), the step emits `checker_failed` without remembering it across scans, so the next scan runs the fork again.
- Malformed evidence items are dropped and counted (`evidence_malformed`) while valid items remain.
- Other gap kinds of the step: `evidence_without_technology`, `evidence_outside_snapshot` (count and first paths), `host_values_unreadable`, `source_grammar_unavailable`, `perimeter_entry_left_out`.
- Unregistered technology IDs emit `not_in_registry` until `registry_build.py build` refreshes `service-registry.json`.

## Handoffs

- **Upstream:** [01 · `list_files`](01-list-files.md).
- **Downstream:**
  - [Pipeline orchestration](../services/pipeline-orchestration.md) feeds `stack.json`'s `tools` and the ids of `stack_recognition.found_ids` into `CatalogRouter`.
  - [04 · `find_modules`](04-find-modules.md) uses `tools` (`build-tools.json`) to gate build-tool adapters, then runs `technologies.ensure` to map recognized technologies onto discovered modules.
  - [05 · `find_entry_points`](05-find-entry-points.md) uses `found_ids` (`registry_build.READERS`) to gate framework introspectors.
  - [07 · `run_and_observe`](07-run-and-observe.md) passes Python desktop toolkit evidence to the configured `commands` delegate. For example, `from tkinter import ttk` in `viewer.py` records Tkinter use at that line even in a project without packaging metadata. The delegate examines the project evidence to identify a launcher, which may be in a different file.
