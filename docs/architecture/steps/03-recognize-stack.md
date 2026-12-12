# Step 03 · `recognize_stack` — Stack recognition

> **Pipeline position:** Step 3 (`recognize_stack`, first step inside `pipeline.STEPS`)  
> **Guide:** [How Daodan Works](../../overview/how-daodan-works.md#step-3-of-8--recognize_stack-detect-build-tools-frameworks-and-services) · **Index:** [`docs/architecture/README.md`](../README.md)

## Responsibility

Name every framework, library, build tool and external service that the project's files show, each with the file and
line that shows it, from the inventory alone and without executing project code. Later steps use the answer to choose
which build-tool sources and framework readers to run
([Recognize the stack only with the pinned stack-analyser fork, first, from the inventory alone](../../adr/2026-11-27-recognize-the-stack-only-with-the-stack-analyser-fork-from-the-inventory-alone.md)).

## Contract

| Aspect | Value |
|---|---|
| **Step ID** | `recognize_stack` (`RecognizeStack` in `daodan/core/pipeline/__init__.py`) |
| **Reads** | `inventory`: the listed files with their `raw_hash` and `language`, the `root`, the header's `excluded` |
| **Writes** | `stack.json` (`daodan/stack/v2`) beside the snapshot: `found` (technologies with their signs), `tools` (the recognized build tools; `null` when the scanner did not run), `ran` (the sources that ran), `checkers`, `gaps`, `inputs_digest`, `inventory_digest` |
| **Executes project code** | Never (`EXECUTES = "no"`): the scanner reads files, on Daodan's pinned Node, outside the project |
| **Failure policy** | Non-fatal (`WITHOUT`): the analysis goes on without technologies. A scanner failure is a `checker_failed` gap in the record. Only a snapshot store that cannot be read stops the run here |
| **Freshness** | `stack_recognition.state`: the record's `inputs_digest` covers the inventory digest, the root, the header's `excluded`, the registry, the record's schema and `stack_analyser.VERSION` and `SHA256`. A record with a scanner `checker_failed` gap is stale, so the step runs the scanner again, unless this process remembers a failed install (`stack_analyser._failed`); so is one whose missing grammar has become available. A fresh record is skipped |

With `tools: null` every source of Steps 4 and 5 runs.

### Contract departures

None: the step matches [`pipeline-contract.md`](../../specs/pipeline-contract.md#the-eight-steps).

## Mechanics

| Module | Role |
|---|---|
| [`daodan/core/stack_recognition.py`](../../../daodan/core/stack_recognition.py) | Stages the inventoried files, runs the scanner and the host check, turns evidence into signs, writes `stack.json`; `tools`, `named`, `found_ids` and `imports` serve the later steps |
| [`daodan/core/stack_analyser.py`](../../../daodan/core/stack_analyser.py) | The pinned scanner release (`VERSION`, `URL`, `SHA256`): install on first use, isolated run (`run`), its rule catalogue (`catalogue`) |
| [`daodan/core/registry_hosts.py`](../../../daodan/core/registry_hosts.py) | Matches URL hosts in source string literals (tree-sitter) and in JSON and YAML values against the registry's `hosts` (`check_hosts`); the files named in `LOCKFILES` are skipped |
| [`daodan/core/service_registry.py`](../../../daodan/core/service_registry.py) | Lookup over `daodan/data/service-registry.json` (`load`, `entry_category`); it holds no detection rule |
| [`daodan/core/registry_build.py`](../../../daodan/core/registry_build.py) | Generates the registry from the scanner's catalogue, the CNCF Landscape, Simple Icons, Rune Brands and `registry-additions.json`; computes each entry's `support` (`full`, `partial`, `none`); holds `READERS` and `SURFACES`. `check` refuses a sign in an entry or an addition ([ADR](../../adr/2026-12-12-keep-the-service-registry-as-daodans-own-data-built-from-pinned-public-catalogs.md)) |

### The scanner

Only [`acaprino/stack-analyzer-daodan`](https://github.com/acaprino/stack-analyzer-daodan), a fork of Specfy's
`stack-analyser` with Daodan's additional rules, recognizes technologies
([ADR](../../adr/2026-11-27-recognize-the-stack-only-with-the-stack-analyser-fork-from-the-inventory-alone.md)). What the fork adds to the
upstream tool is registered in [`docs/upstream-gaps.md`](../../upstream-gaps.md). `registry_hosts` adds only
`mentioned` signs. The registry names technologies; it detects none.

1. **Install.** `stack_analyser.cli` downloads the release once into `engines/stack-analyser/<VERSION>/` of Daodan's
   shared folder (`engine_tools.shared_engine_dir`) and checks its SHA-256. `stack_analyser.node` installs Daodan's
   pinned Node (`runtime.NODE_VERSION`, checked against `runtime.NODE_SHA256`; nothing is downloaded with less than
   1 GiB free, `runtime.MIN_DISK`).
2. **Perimeter.** `stack_recognition.perimeter` writes what the scanner must not enter, passed as `perimeter.json`
   with `--perimeter`. `skipDirs` names the folders that hold no inventoried file; the scanner skips them by name at
   every depth. A folder of that kind that shares its name with a folder holding inventoried files goes by path to
   `ignore`, as do every link and every path the header's `excluded` names.
3. **Private copy.** `_scanner_input` copies the inventoried files into a temporary folder, each checked against its
   inventory hash, within `MAX_STACK_COPY_BYTES` (512 MiB). A file with no hash, with changed bytes, unreadable or
   over the budget stops the scanner run.
4. **Run.** `package/dist/cli.mjs` runs on the pinned Node in a temporary working folder outside every project, with
   the caller's `NODE_*` variables removed, for at most `TIMEOUT` (300 s).
5. **Signs.** `_signs` keeps each evidence item once and places it on an inventoried file. An `extension` item is
   bound to the first inventoried file with that suffix, in the folder or file the item cites, whose language is the
   suffix's own
   ([ADR](../../adr/2026-12-06-stack-and-manifests.md)).
6. **Host mentions.** `registry_hosts.check_hosts` runs whether or not the scanner did.
7. **Record.** `found` joins the signs with the registry entry (`name`, `kind`, `category`, `type`, `site`, `mark`).
   `tools` is the ids of `category` `tool` that the scanner itself found.

### Signs

| Field | Meaning |
|---|---|
| `sign` | `package` (a dependency, a Docker image, a GitHub Action, a Terraform resource), `file`, `source`, `env`, `host`, or `extension` |
| `value` | The matched token: package name, image, file name, import, URL host |
| `path`, `line` | Project-relative file and 1-based line; `line` is `null` for a file-level sign |
| `strength` | `declared`, or `mentioned` for `env` and `host` signs |
| `source` | `stack-analyser` or `registry_hosts` |

A technology with only `mentioned` signs is no module's technology and no node of the map: see the
[map model](../../concepts/map-model.md). For example, a `pom.xml` that declares
`org.springframework.boot:spring-boot-starter-web` gives the entry `spring-boot` a `declared` `package` sign at that
file and line.

## Gaps

The gaps are in `stack.json` under `gaps`, and the step emits each as a `gap` event; the record of a gap is in
[Gaps](../../concepts/gaps.md).

| Kind | Cause |
|---|---|
| `checker_failed` | The scanner (`checker: "stack-analyser"`) or the host check (`checker: "host"`) did not finish: Node or the release could not be downloaded or verified, a file could not be staged, the run exited with an error, timed out or answered no JSON object. For the scanner `tools` is `null`; the host mentions stay |
| `perimeter_entry_left_out` | An `ignore` entry the scanner would refuse (a drive letter, a `..` segment) is not passed: the scanner enters that path and its evidence is dropped afterwards |
| `evidence_malformed` | Evidence items or components of the wrong shape, counted and dropped |
| `evidence_without_technology` | Evidence items that name no technology, counted |
| `evidence_outside_snapshot` | Evidence on paths the inventory does not hold: the count and the first five paths |
| `not_in_registry` | The scanner named an id the registry lacks: the entry keeps its id as its name until `registry_build.py build` adds it |
| `host_values_unreadable` | A file whose values the host check could not read (over the parse size limit, or not parseable) |
| `source_grammar_unavailable` | The tree-sitter grammar of a source file is not installed: its string literals are not checked for hosts |

A failed install (Node or the release) is remembered by the process (`stack_analyser._remembered`): later scans return
the same gap without retrying, and its remedy says to restart Daodan. A run-time failure is not remembered: the next
scan runs the scanner again.

## Handoffs

- Steps 4 and 5 pass the record's `tools` (`premap._chosen`) and `found_ids` (`entry_points._chosen`) to
  `CatalogRouter`, described in
  [Pipeline orchestration](../services/pipeline-orchestration.md#gating-the-sources-of-steps-4-and-5-catalogrouter).
- [04 · `find_modules`](04-find-modules.md) runs the pre-map sources that `daodan/data/build-tools.json` names only
  for the tools found (`stack_recognition.named`), then `technologies.ensure` writes `technologies.json`: it merges the
  signs (`technologies.merge`) and gives each module the technologies its files declare.
- [05 · `find_entry_points`](05-find-entry-points.md) chooses the framework readers from `found_ids`
  (`registry_build.READERS`).
- [07 · `run_and_observe`](07-run-and-observe.md): the `commands` delegated task reads the imports of the
  technologies the registry puts on the `desktop` surface (`stack_recognition.imports`). They say what a file uses,
  never that it starts anything.
