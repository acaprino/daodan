# Step 03 · `recognize_stack` — Stack recognition

[← Read code](02-read-code.md) · [L3 · Pipeline 3 of 9](../../README.md#l3--architecture) · [Find modules →](04-find-modules.md)

> **Pipeline position:** Step 3 (`recognize_stack`, first step inside `pipeline.STEPS`)  
> **Guide:** [How Daodan Works](../../overview/how-daodan-works.md#step-3-of-9--recognize_stack-detect-build-tools-frameworks-and-services) · **Index:** [`docs/architecture/README.md`](../README.md)

## Responsibility

Name every framework, library, build tool and external service that the project's files show, each with the file and
line that shows it, from the inventory alone and without executing project code. Later steps use the answer to choose
which build-tool sources and framework readers to run
([decision on Daodan's internal package](../../adr/2026-12-14-recognize-the-stack-from-the-inventory-with-daodans-internal-package.md)).

**Example.** The shop's `docker-compose.yml` starts the image `postgres:17`, so Daodan lists PostgreSQL and the file
that shows it. The README says that the shop may move to MySQL one day, and MySQL is not listed. A plan written in a
sentence is not a technology in use.

Look up a technology in the [Mercury catalog](../../reference/stack-catalog.md).
The [support guide](../../technology-support.md) explains what Daodan can do once it recognizes that stack.

## Mercury inventory

**Example.** A workspace contains `package.json`, `.node-version` and `pnpm-lock.yaml`.
Mercury records the requested packages, the Node constraint and the selected lock versions independently.
The graph can identify development-only selections without starting the workspace.

Alongside the technology records, optional `manager_files` lists candidates. `packages`, `toolchains`
and `node_lockfiles` carry the declarations and selections. An unsupported or partial lock adds a gap.
The [adapter](../../../daodan/core/premap/stack_packages.py) requires a successful run and the current
package version. See [the decision](../../adr/2026-12-31-maintain-mercury-manager-and-reader-sources.md).

## Contract

| Aspect | Value |
|---|---|
| **Step ID** | `recognize_stack` (`RecognizeStack` in `daodan/core/pipeline/__init__.py`) |
| **Reads** | `inventory`: the listed files with their `raw_hash` and `language`, the `root`, the header's `excluded` |
| **Writes** | `stack.json` (`daodan/stack/v3`) beside the snapshot: `found` (technologies with their signs), `tools` (the recognized build tools; `null` when the scanner did not run), `packages` (the requests of the manifests), `lockfiles` (the releases of the [lockfiles](#lockfiles)), `ran` (the sources that ran), `checkers`, `gaps`, `inputs_digest`, `inventory_digest` |
| **Executes project code** | Never (`EXECUTES = "no"`): the scanner reads files, on Daodan's pinned Node, outside the project |
| **Failure policy** | Non-fatal (`WITHOUT`): the analysis goes on without technologies. A scanner failure is a `checker_failed` gap in the record. Only a snapshot store that cannot be read stops the run here |
| **Freshness** | `stack_recognition.state`: the record's `inputs_digest` covers the inventory digest, the root, the header's `excluded`, the registry, the record's schema and `stack_analyser.VERSION` and `SHA256`. A fresh record needs a matching receipt. Missing contracts, malformed evidence, transient file and parser gaps and checker failures trigger a retry on the next analysis. A failed install waits for a new process |

With `tools: null` every source of Steps 4 and 6 runs.

**Example.** The scanner stops with an error, so Daodan does not know whether the shop uses npm, Gradle or Cargo.
`null` means not known, which is not the same as none. Steps 4 and 6 then try every reader they have, so no module or
route is missing just because the scanner failed.

The working cache reuses `stack.json` and derived `technologies.json` only when their SHA-256 matches
a receipt outside the snapshot, keyed by file location and the release hash. A missing or mismatched
receipt requires recomputation. If the cache directory is unavailable, the receipt lasts for this
process. This protects reuse across scans from edits in the snapshot. It assumes a trusted user cache.
Reading a historical snapshot as recorded does not turn it into a valid working cache.

### Contract departures

None: the step matches [`pipeline-contract.md`](../../specs/pipeline-contract.md#the-nine-steps).

## Mechanics

| Module | Role |
|---|---|
| [`daodan/core/stack_recognition.py`](../../../daodan/core/stack_recognition.py) | Stages the inventoried files, runs the scanner once, turns evidence into signs, writes `stack.json`; `tools`, `named`, `found_ids` and `imports` serve the later steps |
| [`daodan/core/stack_analyser.py`](../../../daodan/core/stack_analyser.py) | Installs the bundled scanner (`VERSION`, `ARCHIVE`, `SHA256`), runs it in isolation (`run`) and reads its rule catalogue (`catalogue`) |
| [`daodan/core/service_registry.py`](../../../daodan/core/service_registry.py) | Lookup over `daodan/data/service-registry.json` (`load`, `entry_category`); it holds no detection rule |
| [`daodan/core/registry_build.py`](../../../daodan/core/registry_build.py) | Generates the registry from the scanner's catalogue, the CNCF Landscape, Simple Icons, Rune Brands and `registry-additions.json`; computes each entry's `support` (`full`, `partial`, `none`); holds `READERS` and `SURFACES`. `check` refuses a sign in an entry or an addition ([ADR](../../adr/2026-12-12-keep-the-service-registry-as-daodans-own-data-built-from-pinned-public-catalogs.md)) |

### The scanner

Daodan's [Mercury module](../../../mercury/) recognizes technologies. The registry supplies
metadata and validates service and host pairs. See the [Specfy sources and update procedure](../../upstream-gaps.md#updating-the-stack-recognizer-from-specfy).

The scanner sends declarations with their file and optional line through `--evidence-only`. The
[shared version engine](../../../daodan/core/versions.py) normalizes library requests and matches them to
resolver and installation evidence by ecosystem, package, conditions and owning manifest. A declaration
such as `^3` alone never proves that a release is installed. A conflicting lock entry stays separate.
The [lockfiles](#lockfiles) give the exact releases.

The [build tool comparison](../../../benchmarks/stack-coverage/build-tools.md) separates four
new tool identities from the package facts already read. An Xcode project bundle, an MSBuild XML
root, a SwiftPM directive with its import, and Nix flake bindings identify build context.
An explicit pip requirements install can also supply a sign in a Dockerfile or a GitHub Actions
step. None of these signs is a request to execute the tool or to add a dependency version.

The [first recurring group](../../../benchmarks/stack-coverage/recurring-1.md) uses exact
npm targets for Sass, PostCSS and the public Radix primitives. One manifest can supply several
distinct pieces of evidence for the same UI library. The Python reader can identify PyPI from
the registry of a package in a paired uv lock. A shell instruction to install FFmpeg identifies a
tool requirement. Network contacts and executed versions require their own evidence.

The [second group](../../../benchmarks/stack-coverage/recurring-2.md) uses existing package
readers for jsdom, Uvicorn and reqwest. A Podfile and its sibling lockfile with a CocoaPods
version identify the tool. This leaves the installed pods unresolved. An HTML stylesheet
link to the Google Fonts CSS API with a family identifies a declared service. Evidence keeps
the host, file and line and drops the query. A preconnect hint alone is insufficient.

The [remaining groups](../../../benchmarks/stack-coverage/recurring-rest.md) reuse package
identities and source parsers. Cargo lock sources and Maven wrapper downloads identify registries.
The Sonatype publishing plugin identifies a configured publisher. HTML script and stylesheet
resources can identify jsDelivr. A Jina Reader URL is a host mention. None proves a network request.
The same source pass locates Node test imports and structured declarations in Buildkite,
Mergify and Istio YAML. A pair of iPhone build settings in a single Xcode configuration
identifies an iOS target. No Apple toolchain runs here.

**Example.** `web/package.json` holds `"pretty": "npm:widget@^2"`, so npm installs the package `widget` and the code
imports it as `pretty`. Daodan keeps both names: `pretty` to find the imports, `widget` to look for the technology and
for security notices. Notices about `pretty` would speak of another package.

For `"pretty": "npm:@scope/real@^2"`, [npm-package-arg](../../../mercury/src/rules/spec/nodejs/component.ts)
identifies the registry package and the request. Daodan records `name=pretty` for the import and lock location,
`package_name=@scope/real` for technology and advisory lookup, and `version=^2`. A match requires both the
requested package and a compatible release. The [manifest reader](../../../daodan/core/premap/npm_lock.py)
reuses the scan by file, section and import name. It sends remaining aliases together to the same parser
with `--npm-aliases`, without scanning the project again. The manifest reader also takes the aliases that
stand in a pnpm, Yarn or Bun catalog. Each use retains the member manifest and the catalog that supplied the range. An
invalid or unreadable alias, such as Yarn's `npm:^2.1.0` without a name, produces a `dependency_unresolved` gap. A lock
entry remains independent evidence. The dependency check uses the registry name for the existing npm PURL and OSV lookup
and keeps `pretty` as the alias in the evidence. The shared [version engine](../../../daodan/core/versions.py) compares the
range.

#### Lockfiles

Mercury's own readers give `npm_selections`, from the lockfiles of npm 7 and later, and `node_lockfiles`, from
`pnpm-lock.yaml` 9, `yarn.lock` and `bun.lock`. `node_overrides` holds the rules of `overrides` and `resolutions`, each
with the file that declares it and, where the lockfile proves them, the `locations` of the releases it asked for
([how each package manager is read](../../upstream-gaps.md#node-override-selectors)).
[OSV-SCALIBR's readers](../../adr/2026-12-31-read-lockfiles-with-osv-scalibrs-readers.md), compiled to WebAssembly, read
24 other lockfile names, `pylock.*.toml` and what those refuse, such as a `pnpm-lock.yaml` of pnpm 8. For each file they
read, `lockfiles` holds the `path`, the `ecosystem` and the `packages`, each `[name, version, group, …]`. `origins` says
which packages come from each place, in `Cargo.lock`, `Pipfile.lock`, `pdm.lock`, `pylock.toml` and `pylock.*.toml`:
Step 4 joins it to the origins that it reads itself. `ignored` counts the entries that the reader gives and Daodan does
not list, such as one without an exact version.

The groups say who needs a package: `prod`, `dev`, `optional`, or the name the format writes. Mercury supplies the
edges and roots for [Step 4](04-find-modules.md) to trace Yarn, Bun, uv, Cargo and Bundler groups.
Yarn and Bun use Node keys. For the other three, edges are pairs of indices into the same file's sorted
`packages`. A root pairs an index with a uv group, a local Cargo package or a direct Bundler gem.
For uv, extra vertices follow the releases. A `conditional` link gives its source (a root group or a
vertex), destination and index in the file's `markers` table. An empty marker stands for an unreadable
condition. Step 4 keeps the graph of conditional locks for the [target check](../services/security.md).
An unresolved link makes the graph partial. npm 7 and later get their groups from Step 4's
[npm reader](../../../daodan/core/premap/npm_lock.py). The [table of the readers](../../upstream-gaps.md#lockfile-readers)
has the formats, the groups and the limits of each one.

**Example.** The shop's `poetry.lock` holds `requests 2.32.5` in the groups `main` and `dev`, and `pytest 8.4.2` in `dev`.
Daodan writes `requests` with `dev` and `prod`, and `pytest` with `dev`. Nothing was installed, and the map does not say
that it was.

A lockfile is read at the versions of its format that its own tool reads, less four that no reader here knows yet
([table](../../upstream-gaps.md#versions-of-each-format)). At any other version its releases stay, without groups and
links, and `model_partial` names the file.

**Example.** The shop's `uv.lock` says `version = 2`, which uv 0.14 refuses. Daodan lists its releases and does not say
which of them are only for development. The dependency check compares them and says that it is incomplete.

**Example.** The shop's `yarn.lock` takes `@shop/ui 2.1.0` from `https://npm.shop.example/@shop/ui/-/ui-2.1.0.tgz`.
Daodan writes the release, and `https://npm.shop.example` as its origin. The dependency check then never takes it for a
package of the same name on npm.

#### How a scan runs

1. **Install.** `stack_analyser.cli` verifies the SHA-256 of `daodan/data/mercury.tgz` and unpacks it
   once into `engines/stack-analyser/<VERSION>-<digest prefix>/` in the shared folder. `stack_analyser.node` installs Daodan's
   pinned Node (`runtime.NODE_VERSION`, checked against `runtime.NODE_SHA256`; nothing is downloaded with less than
   1 GiB free, `runtime.MIN_DISK`).
2. **Perimeter.** `stack_recognition.perimeter` writes what the scanner must not enter, passed as `perimeter.json`
   with `--perimeter`. `skipDirs` names the folders that hold no inventoried file; the scanner skips them by name at
   every depth. A folder of that kind that shares its name with a folder holding inventoried files goes by path to
   `ignore`, as do links and the paths selected by `stack_recognition._left_out`. A `vendored` label alone
   leaves inventoried files available, and so does a `generated` one on a lockfile, which a package manager always
   writes. Steps 3 and 9 use the same selection for dependency evidence.
3. **Private copy.** `_scanner_input` copies the inventoried files into a temporary folder, each checked against its
   inventory hash, within `MAX_STACK_COPY_BYTES` (512 MiB). A file with no hash, with changed bytes, unreadable or
   over the budget stops the scanner run.

   The scanner sees nothing else, so a rule fires only on a file the inventory holds. Step 1 therefore
   [collects every file a rule matches or a reader opens](01-list-files.md#mechanics): the release prints them with
   `--inventory`, and they are criteria of the
   [one register](../../../daodan/formats/data/file-criteria.json), under the consumer `stack-analyzer`. The
   [Mercury workflow](../../../.github/workflows/mercury.yml) compares the register with the CLI it builds,
   and `tests/test_codebase_map_stack_recognition.py` runs the release on one file per criterion
   ([ADR](../../adr/2026-12-30-collect-files-from-one-register-its-consumers-declare.md)).

   **Example.** The shop is written in Haskell and its only sign of the language is `src/Orders.hs`. Daodan has no
   reader of Haskell, and the scanner's Haskell rule asks for `*.hs`: step 1 gives the file a row, the scanner receives it and
   Haskell is in the stack, placed on `src/Orders.hs`. Before 30 December 2026 the file had no row and the stack
   named no language at all.

   **Example.** The shop has `.circleci/config.yml`. Mercury receives that file and reports `.circleci`.
   Step 3 lists CircleCI as a mention on that file. A folder name alone gives the shop no CI service
   node. A file under `.circleci-old/` cannot support the mention.

   **Example.** The shop keeps `main.tf` beside the `.terraform/` folder that Terraform writes, and Git does not exclude
   the folder. Mercury reports `main.tf`, and Step 3 declares Terraform on it. The folder is reported only
   when the rule matches no file beside it.

   A name such as `Dockerfile.dev` selects a file for reading. The scanner decides which technologies its contents
   establish: the technology a criterion names in the register says why the file is collected, and nothing more.

   What the scanner says less on the copy than on the project itself is known and named by the test: signs of files the walk
   leaves out on purpose, such as an image in a dot folder nobody names.
4. **Run.** `package/dist/cli.mjs` runs on the pinned Node in a temporary working folder outside every project, with
   the caller's `NODE_*` variables removed, for at most `TIMEOUT` (300 s). V8 old space has a 1,024 MiB limit.
   The reply is bounded at 16 MiB, 100,000 items and 200,000 rows of lockfiles. Each normalized record is bounded at 64 MiB.

   The readers of the lockfiles run in the same process. Their module gets the name and the text of one file, and no
   argument, variable, folder or connection. It stops when it takes more than 512 MiB. They do not read a file over 4 MiB
   (1 MiB for `Pipfile.lock`). Mercury reads by itself npm from format 2, pnpm 9, Yarn and Bun, up to the
   [20 MB of any file](01-list-files.md). All the lockfiles together have 200,000 rows and 12 MiB, whoever reads them. A row
   is a package, a link between two packages, a root or another element of their lists. One that does not fit is left out
   whole. The reason of both is `too-large`, and the next lockfiles are read.

   The rules of `overrides`, `pnpm.overrides` and `resolutions` are rows too. A manifest whose rules do not fit gives none
   of them, and `override_unresolved` names it. The same gap names a `package.json` with `overrides` whose npm lockfile was
   left out for its size.

   **Example.** Each of the shop's 60 services has a `Cargo.lock` of 1,200 packages and 3,600 links. The map has the
   packages of the first 41, and `lockfile_unreadable` names the other 19. The technologies and the rest of the
   dependencies are all there, and the dependency check says that it is incomplete.
5. **Signs.** `_signs` keeps each evidence item once and places it on an inventoried file. An `extension` item is
   bound to the first inventoried file with that suffix, in the folder or file the item cites, whose language is the
   suffix's own
   ([ADR](../../adr/2026-12-06-stack-and-manifests.md)). The scanner also reports a directory as `file`.
   An exact file wins. For a [directory match](../../adr/2026-12-30-keep-folder-matches-as-stack-mentions.md)
   the first eligible descendant in lexical order anchors the mention. Two identically named directories
   can share a file and still have distinct paths in `value`.
6. **Host mentions.** `--evidence-only` includes `mentions` at each component and `hostGaps` at the root.
   Each mention has exactly `tech`, `host`, `path`, `line`. Keep the site once per service and exact catalogue
   hostname on an inventoried file, with a positive line. Only the scanner parses URLs. See the [measurements and
   parser limits](../../../benchmarks/service-hosts/README.md).
   Optional root `hostHints` adds a `basis` of `domain` or `variable` to those four fields for a
   possible dynamic endpoint. The same catalogue, file, line and exclusion checks apply. Distinct
   bases survive deduplication. Only `host_hints` carries these rows to the
   [Step 4 review](04-find-modules.md). They never enter `found`, signs or tool selection.
   The static step neither calls the model nor resolves an interpolated value.
7. **Record.** `found` joins the signs with the registry entry (`name`, `kind`, `category`, `type`, `site`, `mark`).
   `tools` is the ids of `category` `tool` that the scanner itself found.

### Signs

| Field | Meaning |
|---|---|
| `sign` | `package` (a dependency, a Docker image, a GitHub Action, a Terraform resource), `file`, `folder`, `source`, `env`, `host`, or `extension` |
| `value` | The matched token, or the project-relative directory path for `folder` |
| `path`, `line` | Project-relative file and 1-based line; `line` is `null` for a file-level sign |
| `strength` | `declared`, or `mentioned` for `env`, `host` and `folder` signs |
| `source` | `stack-analyser`, with `@<version>` appended for host mentions |

A technology with only `mentioned` signs is no module's technology and no node of the map: see the
[map model](../../concepts/map-model.md). For example, a `pom.xml` that declares
`org.springframework.boot:spring-boot-starter-web` gives the entry `spring-boot` a `declared` `package` sign at that
file and line.

**Example.** `settings.yaml` holds the address of a chat service that Daodan knows. This proves that the address is
written there, not that the shop uses the service. Daodan keeps the service as `mentioned`, with the file and the
line, gives it to no module and draws no node for it on the map.

## Gaps

The gaps are in `stack.json` under `gaps`, and the step emits each as a `gap` event; the record of a gap is in
[Gaps](../../concepts/gaps.md).

| Kind | Cause |
|---|---|
| `checker_failed` | The scanner could not install Node or verify and unpack the bundled archive, stage a file, or return a JSON object in time. `tools` is `null` and there are no new host observations |
| `perimeter_entry_left_out` | An `ignore` entry the scanner would refuse (a drive letter, a `..` segment) is not passed: the scanner enters that path and its evidence is dropped afterwards |
| `evidence_malformed` | Evidence items or components of the wrong shape, counted and dropped |
| `evidence_without_technology` | Evidence items that name no technology, counted |
| `evidence_outside_snapshot` | Evidence without an inventoried site, including a reported directory without an eligible descendant. The gap gives the count and the first five paths |
| `not_in_registry` | The scanner named an id the registry lacks: the entry keeps its id as its name until `registry_build.py build` adds it |
| `host_values_unreadable` | One file and a reason from the scanner (`invalid`, `parser`, `too-large`, `unreadable`). Valid sites from the other documents survive |
| `host_contract_missing` | Missing root `mentions` or `hostGaps`. Retain valid evidence and retry the incomplete projection |
| `lockfile_unreadable` | One lockfile and a reason: `invalid` when its reader refuses it or a merge left its marks there, `parser` when it ends the module, `too-large`, `unreadable`. The releases it gave stay, and the other lockfiles are read |
| `model_partial` | One manifest or lockfile that Mercury did not read whole, with the reason in `detail`: `invalid-or-unsupported` for a damaged file or a version that no reader knows, `binary-lock` for `bun.lockb`, `partial-lock`, `unreadable`, or packages that come from Git. What was read stays |
| `lock_format_unsupported` | A `pnpm-lock.yaml` or a `bun.lock` in a newer format. Its releases are listed, without what asks for them |
| `override_unresolved`, `override_inactive` | A rule of `overrides` or `resolutions` that no release is linked to, and one that changes nothing. `detail` has the cause |

[Gap kinds](../../reference/gap-kinds.md#recognize_stack) has the example of a scanner that fails after an earlier
scan worked.

A failed install (Node or the release) is remembered by the process (`stack_analyser._remembered`): later scans return
the same gap without retrying, and its remedy says to restart Daodan. A run-time failure is not remembered: the next
scan runs the scanner again.

## Handoffs

- Steps 4 and 6 pass the record's `tools` (`premap._chosen`) and `found_ids` (`entry_points._chosen`) to
  `CatalogRouter`, described in
  [Pipeline orchestration](../services/pipeline-orchestration.md#gating-the-sources-of-steps-4-and-6-catalogrouter).
- [04 · `find_modules`](04-find-modules.md) runs the pre-map sources that `daodan/data/build-tools.json` names only
  for the tools declared (`stack_recognition.named`), then `technologies.ensure` writes `technologies.json`: it merges the
  signs (`technologies.merge`) and gives each module the technologies its files declare.
- The source `stack-analyser` of Step 4 ([`stack_packages.py`](../../../daodan/core/premap/stack_packages.py)) takes
  `packages` and `lockfiles` into the pre-map, where [Step 9](09-check-dependencies.md) finds them.
- [06 · `find_entry_points`](06-find-entry-points.md) chooses the framework readers from `found_ids`
  (`registry_build.READERS`).
- [07 · `run_and_observe`](07-run-and-observe.md): the `commands` delegated task reads the imports of the
  technologies the registry puts on the `desktop` surface (`stack_recognition.imports`). They say what a file uses,
  never that it starts anything.

---

[Reading guide](../../README.md#l3--architecture) · [How are the modules identified? →](04-find-modules.md)
