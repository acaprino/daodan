# Recognize the stack only with the pinned stack-analyser fork, first, from the inventory alone

- **Status:** Accepted
- **Date:** 2026-11-27

## Context

Knowledge of technologies lived in two places: the rules of stack-analyser (Specfy's Node program that recognizes
frameworks, libraries, tools and services from a project's files; the owner keeps a fork) and Daodan's service
registry, which Daodan matched in Python against what its readers found; the fork never ran during an analysis. The
owner asked for "confinement of responsibility, cleanliness, order and a single point of analysis". Running the fork
means a Node runtime and, when measured, about 3.3 s just to load its rules, and the fast scan (run at every change,
without a container) has to recognize as well as the full one.

The fork was first fed the pre-map's declarations (packages, images, Dockerfile bases), so `find_modules` ran before
the stack. The stack then depended on `find_modules`, against the pipeline rule that a step knows only what earlier
owners wrote, and could not choose which `find_modules` sources to run. Measured on the corpus (184 of 186 fixtures),
the fork without declarations lost 88 technology entries in 39 fixtures and did not name build tools the sources
found: CMake 10, .NET 9, Mix 4, autotools 1, sbt 1. The owner accepted that loss until the fork's own rules covered it.

## Decision

- One recognizer: the owner's fork `acaprino/stack-analyzer-daodan`. It recognizes what the project's files declare;
  what the code uses without declaring it (an HTTP call to a service with no SDK) is left to the flow analysis. No
  second recognizer is in the product: the registry (`daodan/data/service-registry.json`) names technologies (name,
  category, type, site, mark, hosts) and validates host pairs against the pinned catalogue.
- `recognize_stack` runs before `find_modules` and reads only the inventory of `list_files` (`RecognizeStack`,
  `INPUTS = ("inventory",)`, in `daodan/core/pipeline/__init__.py`). The fork runs at most once per analysis, the
  same in the fast scan (`fast_scan`) and the full one. It receives a temporary copy of the inventoried files, each checked
  against its inventory hash (`stack_recognition._scanner_input`), and a perimeter taken from the inventory
  (`stack_recognition.perimeter`: the header's `excluded`, links, and folders that hold no inventoried file). It never
  receives declarations (`stack_recognition.run`).
- Daodan runs a pinned release of the fork (`VERSION`, `URL`, `SHA256` in `daodan/core/stack_analyser.py`),
  downloaded on first use into Daodan's shared tool folder, checked against its SHA-256, unpacked and run with no
  package install (`stack_analyser.cli`). It runs on the host, on Daodan's own pinned Node (`stack_analyser.node`,
  `NODE_VERSION` in `daodan/core/indexers/runtime.py`), installed on first use so no Node is asked of the user, in a
  temporary folder of its own outside every project and without the caller's `NODE_*` variables (`stack_analyser.run`,
  `_environment`). It reads files and executes nothing of the project (`RecognizeStack.EXECUTES = "no"`).
- Every sign keeps its source, its file and its line when known (`stack_recognition._signs`). The fork's evidence is
  `declared`, except an environment variable (`env`), which is `mentioned`; image, action and Terraform evidence is a
  `package` sign (`stack_recognition.SIGN_OF`). A URL host from the fork's separate `mentions` array is always
  `mentioned`. The [December 13 comparison](../../benchmarks/service-hosts/README.md) retires the second Python pass. A technology with only `mentioned` signs is no module's
  technology and no graph node (`technologies.derive`).
- The build tools the fork names (`stack_recognition.tools`: the ids of `category` `tool` with a declared `stack-analyser`
  sign) choose the sources of `find_modules` through `daodan/data/build-tools.json` (`{registry id: [source NAME,
  ...]}`, loaded as `premap.BUILD_TOOLS`, applied by `premap._chosen` with a `CatalogRouter`). A listed source runs
  only when a named tool lists it; a source not in the file always runs; with no stack record of this inventory, or
  when the fork did not run (`tools` is `null`), every source runs.
- After `find_modules`, `technologies.ensure` gives each module the technologies its files declare. A completed scan replaces
  all signs. On failure `technologies.merge` can retain earlier signs with their scan id while their file exists.
  For hosts the inventory, registry and scanner inputs must also match. A retained sign stays a mention.
- What the fork misses becomes a rule of the fork, never code in Daodan: the rule goes into the fork, then
  `stack_analyser.VERSION` is raised.

## Alternatives considered

- Keep the stack after the pre-map, fed with its declarations: rejected; the stack would depend on `find_modules` and
  could not route its sources.
- Run the fork a second time after `find_modules`: rejected; one run, on the inventory.
- Run the fork in the container: rejected; the fast scan has no container, so technologies would vanish at every
  change.
- Apply the fork's rules in Python: milliseconds and no new requirement; rejected by the owner, because the fork always
  recognizes.

## Consequences

- The registry holds no recognition signs: `registry_build.check` refuses `signs` in an entry and `signs` or
  `wrong_signs` in an addition. It is built from the fork's catalogue (`stack_analyser.catalogue`) among other
  sources; an id the fork names and the registry lacks keeps its id as its name, with a `not_in_registry` gap
  (`stack_recognition.found`).
- The build tools lost without declarations are rules of the fork: `cmake`, `autotools`, `dotnet`, `mix` and `sbt`
  are registry entries of `category` `tool` that come from `stack-analyser`.
- Raising `stack_analyser.VERSION` or `SHA256` derives every stack record again (`stack_recognition._inputs`).
- `stack_analyser.run` still accepts `declarations` (`--declarations`); `stack_recognition.run` passes none.
- As a program Daodan starts on the host, the fork has the test the container rule asks for: a project that sets
  traps which, if executed, leave a mark (`tests/test_codebase_map_host_programs.py`,
  `test_the_real_stack_analyser_runs_nothing_of_the_project`, run on Modal by `.github/workflows/modal.yml`).
- An install that fails (no network, no disk) is remembered for the life of the process (`stack_analyser._remembered`):
  later scans return the same gap, whose remedy says to restart Daodan. A failed run (an error exit, an output that is
  not a JSON object, `stack_analyser.TIMEOUT`) is a `checker_failed` gap. No second detector runs. The
  next `recognize_stack` runs the fork again (`stack_recognition._read`, `retry_failed`).

## Evidence

- [The approved spec of 2026-11-21](https://github.com/acaprino/daodan/blob/96d4dc12c/docs/specs/2026-11-21-stack-dal-fork.md)
  («Decisioni del proprietario», «Strade considerate», «Scelte di chi scrive»).
- [The stack-build-tools benchmark](https://github.com/acaprino/daodan/blob/0baef85/benchmarks/stack-build-tools/README.md)
  (2026-11-27, removed from the tree since): the fork with and without the pre-map's declarations.
- [docs/research/stack-project-model-tools.md](../research/stack-project-model-tools.md): stack-analyser against the
  other tools that read project files.
- [docs/upstream-gaps.md](../upstream-gaps.md): the row of the stack-analyser fork.
- [Step 03 · `recognize_stack`](../architecture/steps/03-recognize-stack.md)
- [`tests/test_codebase_map_stack_analyser.py`](../../tests/test_codebase_map_stack_analyser.py),
  [`tests/test_codebase_map_host_programs.py`](../../tests/test_codebase_map_host_programs.py)

## Related

- [Bind extension evidence to inventoried files and read every inventoried manifest](2026-12-06-stack-and-manifests.md)
- [Collect dependencies during module discovery and indexing](2026-12-13-collect-dependencies-during-module-discovery-and-indexing.md)
- [Run the analysis as eight steps with one owner per fact](2026-12-12-run-the-analysis-as-eight-steps-with-one-owner-per-fact.md)
- [Keep the service registry as Daodan's own data, built from pinned public catalogs and its own additions](2026-12-12-keep-the-service-registry-as-daodans-own-data-built-from-pinned-public-catalogs.md)
- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
