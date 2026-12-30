# Recognize the stack from the inventory with Daodan's internal package

- **Status:** Accepted
- **Date:** 2026-12-14

## Context

The fast scan and the full analysis need the same account of the technologies a project's files declare.
Maintaining recognition rules in both a Node program and a Python registry gave the same fact two owners.
Feeding the recognizer declarations from module discovery also prevented it from choosing which discovery
tools to run. In the original comparison on 184 of 186 fixtures, removing that input cost 88 technology
entries in 39 fixtures. The missing build tools included CMake in 10 cases, .NET in 9, Mix in 4, autotools
in one and sbt in one.

Daodan needs extensions to Specfy's stack-analyser, including evidence with a source location, manifest
declarations, a catalogue export and an explicit scan perimeter. Maintaining those extensions in a separate
repository required two coordinated changes and a separate release whenever the interface changed.

## Decision

### One recognizer, owned by Daodan

Keep the TypeScript sources, tests, benchmarks, Git history and [Specfy MIT license](../../stack-analyzer/LICENSE)
in [`stack-analyzer/`](../../stack-analyzer/README.md). Add missing recognition rules there. The Python
registry supplies names, categories, types, sites, marks and known hosts. It validates host pairs against the
catalogue. Only the Node module recognizes technologies.

The [dedicated GitHub Actions workflow](../../.github/workflows/stack-analyzer.yml) builds and tests the package,
exercises the packed CLI outside the checkout and uploads `stack-analyzer.tgz` as the `stack-analyzer` artifact.
It compares the rebuilt CLI, runtime dependencies and package version with the archive Daodan ships.
The [wheel](../../pyproject.toml) includes `daodan/data/stack-analyzer.tgz`.

On first installation, [`stack_analyser.cli`](../../daodan/core/stack_analyser.py) verifies the bundled
`ARCHIVE` against `SHA256`, unpacks it in Daodan's shared tool directory and checks for `package/dist/cli.mjs`.
[Modal](../../tests/modal_pytest.py) uses the same installer. The recognizer needs neither a separate release
download nor a package installation from npm. Daodan installs its [pinned Node runtime](../../daodan/core/indexers/runtime.py)
on first use. The CLI runs on the host in its own temporary directory without the caller's `NODE_*` environment
variables. Project files are data. The recognizer never executes project code.

### One pass over verified inputs

- [`RecognizeStack`](../../daodan/core/pipeline/__init__.py) runs before `find_modules` with
  `INPUTS = ("inventory",)` and `EXECUTES = "no"`. Both scans run the recognizer at most once per analysis.
  [`stack_recognition.run`](../../daodan/core/stack_recognition.py) stages only inventoried files, checking each
  against its recorded hash in `_scanner_input`. The perimeter accounts for exclusions, links and directories
  without inventoried files. The CLI supports `--declarations`, but this step supplies none.
- The launcher requests `--evidence-only`. Each sign keeps its source, file and line when known. In `_signs`, image,
  action and Terraform signs count as packages. Environment variables, hostnames and
  [directory matches](2026-12-30-keep-folder-matches-as-stack-mentions.md) are `mentioned`. Other signs are
  `declared`. A hint is only a candidate. A mention alone creates no module technology
  or graph node. Whether the code calls a service belongs to flow analysis.
- [`premap.stack_packages`](../../daodan/core/premap/stack_packages.py) reuses the explicit declarations
  from that scan. The Node module records manifest constraints and their sites. Daodan keeps requests,
  resolved releases and observed installations distinct. [`versions.py`](../../daodan/core/versions.py)
  interprets library constraints and compares releases according to their ecosystem.
- `stack_recognition.tools` returns the IDs of tools with declared `stack-analyser` evidence.
  [`premap._chosen`](../../daodan/core/premap/__init__.py) uses [`build-tools.json`](../../daodan/data/build-tools.json)
  to select a listed source when a detected tool requires it. Unlisted sources always run. If recognition
  did not run, `tools` is `null` and every source runs.
- After module discovery, [`technologies.derive`](../../daodan/core/technologies.py) assigns declarations to
  the modules that own the files. A completed scan replaces previous signs. On failure, `technologies.merge`
  can keep an earlier sign with its scan ID while the file exists, as a mention only. Host signs also require
  matching inventory, registry and scanner inputs.

## Alternatives considered

- Run recognition after module discovery or repeat it with more input. Both choices defeat the single pass
  that selects the discovery tools.
- Run recognition only in a container. The fast scan has no container.
- Duplicate the rules in Python or port the entire recognizer. The first would split ownership again.
  The second would require porting the readers and their test suite.
- Keep a separate fork or wait for Specfy to adopt every extension. The first retains the extra release
  dependency. The second leaves Daodan without an assured evidence contract.

## Consequences

- Review upstream changes using [the Specfy update procedure](../upstream-gaps.md#updating-the-stack-recognizer-from-specfy).
  Changes to `VERSION` or `SHA256` invalidate cached stack records through `stack_recognition._inputs`.
  The package workflow stays separate from Verify on `develop`.
- [`registry_build.check`](../../daodan/core/registry_build.py) rejects recognition signs in the registry
  and its additions. The registry uses `stack_analyser.catalogue` and keeps the [source notices](../../daodan/data/REGISTRY-NOTICES.md).
  Unknown IDs keep their ID as the name and cause a `not_in_registry` gap. Rules for `cmake`, `dotnet`,
  `mix`, `autotools` and `sbt` let the inventory alone identify those build tools.
- An installation failure is remembered for the process lifetime (`stack_analyser._remembered`).
  A timeout, nonzero exit or invalid response causes a `checker_failed` gap. The next recognition request
  can retry a failed scan (`stack_recognition._read`, `retry_failed`). No second detector runs.
- The recognizer still supplies `mentions`, `hostHints` and `hostGaps`. Moving address and connection
  analysis to a separate owner remains a [proposal](2026-12-13-find-addresses-and-connections-in-daodan-not-in-the-stack-recognizer.md).

## Evidence

- [Original specification](https://github.com/acaprino/daodan/blob/96d4dc12c/docs/specs/2026-11-21-stack-dal-fork.md)
  and [the comparison with and without module declarations](https://github.com/acaprino/daodan/blob/0baef85/benchmarks/stack-build-tools/README.md).
- [Project model tools](../research/stack-project-model-tools.md), [host detection benchmark](../../benchmarks/service-hosts/README.md)
  and [recognition in the pipeline](../architecture/steps/03-recognize-stack.md).
- Git subtree import `57562a157` preserves the history of `1.27.6-daodan.17`
  (`4b78036b1189604d7572662242ae41774a66ff9e`) as its second parent.
  Relative to Specfy's [`v1.27.6`](https://github.com/specfy/stack-analyser/tree/v1.27.6), the import includes
  138 additional commits and changes 1,016 files (`git diff --shortstat 14b97f27 4b78036b`).
- [Launcher tests](../../tests/test_codebase_map_stack_analyser.py), [declaration tests](../../tests/test_stack_package_declarations.py)
  and [the host execution test](../../tests/test_codebase_map_host_programs.py).
  `test_the_real_stack_analyser_runs_nothing_of_the_project` gives the real CLI files that would leave a mark if executed.

## Related

- [Bind extension evidence to inventoried files and read every inventoried manifest](2026-12-06-stack-and-manifests.md)
- [Collect dependencies during module discovery and indexing](2026-12-13-collect-dependencies-during-module-discovery-and-indexing.md)
- [Run independent checks within the selected analysis steps](2026-12-22-run-independent-checks-within-the-selected-analysis-steps.md)
- [Keep the service registry as Daodan's own data, built from pinned public catalogs and its own additions](2026-12-12-keep-the-service-registry-as-daodans-own-data-built-from-pinned-public-catalogs.md)
- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
