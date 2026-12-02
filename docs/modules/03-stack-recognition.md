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
| **Outputs** | `stack.json` (`daodan/stack/v1`) containing `found` technologies with evidence signs, `tools` (recognized build tools), `checkers`, and `gaps` |
| **Executes project code** | Never (`EXECUTES = "no"`; reads files only, on Daodan's pinned Node outside the project) |
| **Failure policy** | Non-fatal (`WITHOUT = "the analysis goes on; scan again to recognize the technologies"`): logs cause/remedy and lets downstream steps continue |
| **Freshness** | `RecognizeStack.fresh` checks `stack_recognition.state` against `inventory_digest`, `stack_analyser.VERSION`, and `SHA256`; skips with `step.skipped` when fresh |

## Source modules and data catalogs

| File | Role | Status |
|---|---|---|
| [`daodan/core/stack_recognition.py`](../../daodan/core/stack_recognition.py) | Step owner: builds the tool perimeter (`perimeter`), runs the fork and host-mention scanner (`run`), normalizes evidence into signs (`found`), persists `stack.json` (`ensure`), exports `tools` and `found_ids` for Steps 4–5 | In `daodan/core/` |
| [`daodan/core/stack_analyser.py`](../../daodan/core/stack_analyser.py) | Manages the pinned `acaprino/stack-analyzer-daodan` release (`VERSION`, `URL`, `SHA256`), first-use download/verification into Daodan's shared folder, isolated invocation on Daodan's Node (`cli`, `node`, `run`, `catalogue`) | In `daodan/core/` |
| [`daodan/core/registry_hosts.py`](../../daodan/core/registry_hosts.py) | Scans URLs inside parsed syntax trees against known service hosts (`check_hosts`) and emits `mentioned` signs | In `daodan/core/` |
| [`daodan/core/service_registry.py`](../../daodan/core/service_registry.py) | Pure-data lookup over `service-registry.json` (`load`, `entry_category`), with zero detection rules | In `daodan/core/` |
| [`daodan/core/registry_build.py`](../../daodan/core/registry_build.py) | Generates `service-registry.json` from the fork's catalogue + `registry-additions.json` + marks (Simple Icons / Rune Brands / CNCF Landscape), computes `support` (`full` / `partial` / `none`) and holds `READERS` | In `daodan/core/` |
| [`daodan/core/technologies.py`](../../daodan/core/technologies.py) | Downstream attribution (`technologies.json`, run at the end of Step 4): merges signs by source rules (`merge`) and assigns declared technologies to each module (`derive`, `ensure`) | In `daodan/core/` |
| `daodan/data/service-registry.json`, `registry-additions.json`, `marks/` | Pure-data catalog: canonical ID, name, `kind`, `category` (`framework`/`library`/`tool`/`service`), node type, site, SVG mark, UI `surface` (including `tui`), and computed `support` | Data catalog |

## The expanded `stack-analyser` fork

Daodan never maintains ad-hoc regexes in Python to guess frameworks or libraries. All technology recognition is delegated to [`acaprino/stack-analyzer-daodan`](https://github.com/acaprino/stack-analyzer-daodan), a fork of Specfy's `stack-analyser` expanded with Daodan's additional rules, build-tool coverage, and perimeter controls:

- `stack_analyser.VERSION = "1.27.6-daodan.9"` is pinned and verified by `SHA256` on first download into `<shared_engine_dir>/stack-analyser/<VERSION>/`.
- `package/dist/cli.mjs` runs on Daodan's pinned Node (`runtime.NODE_VERSION = "v22.23.4"`, verified via `SHASUMS256.txt` and requiring ≥ 1 GiB free disk) inside a temporary working directory outside every project, with all `NODE_*` environment variables stripped so caller `NODE_OPTIONS` or `NODE_PATH` cannot inject code.
- Before invoking the fork, `stack_recognition.perimeter` writes a perimeter file listing `skipDirs` (folders containing no snapshot files) and `ignore` (symlinks, Step 1 `excluded` paths, and forbidden/secret files). The fork never opens ignored or secret paths.

## Evidence model (signs)

Every recognized item carries structured provenance:

| Field | Meaning |
|---|---|
| `sign` | Proof kind: `package` (covers dependencies, Docker images, GitHub Actions, Terraform resources via `SIGN_OF`), `file`, `source`, `env`, `host` (`extension` proofs produce no sign) |
| `value` | Exact matched token (package name, image, filename, or URL host) |
| `path` / `line` | Project-relative file and 1-based line (or `null` when file-level) |
| `strength` | `declared` (real evidence) or `mentioned` (`env`/`host` hints, kept in `mentioned` and never promoted to module `technologies` or graph nodes) |
| `source` | `stack-analyser` or `registry_hosts` |
| `scan` | Digest of the scan that produced the sign (used by `technologies.merge` to retain signs from sources that did not run on a subsequent scan) |

## Explicit gaps and edge cases

- If Node or the fork tarball cannot be downloaded or fails SHA-256 verification, the step finishes with `checker_failed`, preserves prior valid signs (`signs_kept`), and remembers the failure in-process (`_remembered`) so subsequent scans do not stall retrying (remedy: restart Daodan once connectivity or disk is restored).
- On a runtime failure (exit error, invalid JSON, or 300 s timeout), the step emits `checker_failed` without remembering it across scans, so changing inputs retries cleanly.
- Malformed evidence items are dropped and counted (`evidence_malformed`) while valid items remain.
- Unregistered technology IDs emit `not_in_registry` until `registry_build.py build` refreshes `service-registry.json`.
- If an `ignore` entry contains a drive letter or `..`, it is omitted with `perimeter_entry_left_out`, and any out-of-snapshot evidence is filtered out afterward.

## Handoffs

- **Upstream:** [01 · File Inventory](01-file-inventory.md).
- **Downstream:**
  - [Dynamic Planner & Router](dynamic-planner.md) feeds `stack.json`'s `tools` and `found_ids` into `CatalogRouter`.
  - [04 · Module Discovery](04-module-discovery.md) uses `tools` (`build-tools.json`) to gate build-tool adapters, then runs `technologies.ensure` to map recognized technologies onto discovered modules.
  - [05 · Entry Points](05-entry-points.md) uses `found_ids` (`registry_build.READERS`) to gate framework introspectors.
