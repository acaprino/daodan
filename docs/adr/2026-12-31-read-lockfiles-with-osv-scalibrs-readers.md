# Read lockfiles with OSV-SCALIBR's readers inside Stack Analyzer

- **Status:** Accepted
- **Date:** 2026-12-31

## Context

A lockfile records the exact release of every package, transitive ones too. Without a container Daodan read only the
npm one of format 2 and 3. For uv, Poetry, Cargo, pnpm and Yarn it waited for the project's own tool in Kiri, and when
that did not run, the dependency check had ranges where the repository already states releases. For RubyGems, Composer,
Pub, Hex, NuGet, Gradle and others no release arrived at all. Nor did a component say whether production needs it: the
section of a manifest says it for the direct dependencies only.

[OSV-SCALIBR](https://github.com/google/osv-scalibr) (Apache-2.0) is the library Google's own OSV scanner is built on.
It reads 26 lockfile formats without running anything, and passes on the groups that a format writes. It is written in
Go and has no package for Node. The owner asked for it among the sources of Stack Analyzer.

## Decision

Stack Analyzer takes the releases of a lockfile from SCALIBR's own reader, compiled to WebAssembly.

- **The readers.** [`scalibr/main.go`](../../stack-analyzer/scalibr/main.go) names the 26 readers and answers one
  question: the name and the text of a file, and back its packages, each with its version and its groups.
  [`src/lockfiles.ts`](../../stack-analyzer/src/lockfiles.ts) loads the module at the first lockfile and gives it no
  argument, variable, folder, connection or process. SCALIBR's messages quote the file, so none comes out.
- **The build.** The [workflow](../../.github/workflows/stack-analyzer.yml) compiles them with
  [`build.sh`](../../stack-analyzer/scalibr/build.sh). The archive Daodan ships holds `readers.wasm.gz` and the licences
  of every Go module linked into it. The revision of SCALIBR is pinned in
  [`go.mod`](../../stack-analyzer/scalibr/go.mod) and [reviewed as Specfy's is](../upstream-gaps.md#updating-the-lockfile-readers-from-osv-scalibr).
- **What counts as a release.** A package of a Git repository, of a folder, of an address or of a registry that the
  lockfile names and is not the public one is counted, not listed. A file SCALIBR cannot read whole keeps the packages
  it gave and is a `lockfile_unreadable` gap.
- **Groups.** Where a format marks what production does not need, a package without a mark has the group `prod`. Where a
  format marks nothing, a package has no group and Daodan does not guess one.
- **The way to the check.** `lockfiles` goes from `stack.json` to the fact of the same name
  ([`stack_packages.py`](../../daodan/core/premap/stack_packages.py)) and to the
  [inventory](../../daodan/security/inventory.py). A lockfile answers the requests of its own manifest and of its
  workspace's members, when exactly one of its releases satisfies the request. A component's `scope` is the list of what
  its evidence proves that it is needed for: `runtime`, `dev`, `build`, `optional`, and `unknown` when something can
  also need it that no file names. A package that production and development both ask for carries both.
- **npm.** [`npm_lock.py`](../../daodan/core/premap/npm_lock.py) goes on reading the lockfiles of npm 7 and later. They
  also say where each package is installed, and SCALIBR does not pass that on.

A lockfile says what a project asks to install. It never proves an installation: resolved, installed and observed
packages keep their own evidence.

## Alternatives considered

- Run the `scalibr` program on the project: one binary for each system, a reader with the whole folder in front of it on
  the host, and an output with much more than lockfiles.
- Translate the readers into TypeScript or Python: 26 formats to follow by hand, against the golden rule.
- Keep only the project's own tools in the container: they stay the source of graphs and installations, and give nothing
  without a container or when a restore fails.
- Take the last release of SCALIBR instead of a commit: its reader of pnpm 9 lockfiles does not say which packages only
  development needs.
- Trust every group SCALIBR gives: it calls a PDM package that production and development share a development one, and
  gives the extras of one `uv.lock` package to the project. `main.go` reads PDM's groups beside it and drops uv's.
- Make `osv-scanner` the engine of the dependency check: a separate question, answered in the
  [analysis of the engine](../plans/analisi-motore-sca/08-architettura-e-servizio.md).

## Consequences

- The archive grows from 8.2 to 12.1 MB. A scan with a lockfile costs about 0.1 s more, and 0.05 to 0.3 s for each
  usual file. SCALIBR searches the lines of `bun.lock`, npm 6 and Composer lockfiles from the top for every package, so
  2 MB take up to 12 s. A lockfile over 4 MiB is a gap.
- A file nested deeply enough stops the module. Its gap has the reason `parser`, and the next lockfile gets a new one.
- Only npm, PyPI and crates.io have advisories. The releases of the other ecosystems are in the inventory as
  `unsupported_ecosystem`, and the [coverage plan](../plans/copertura-dipendenze.md) says what each one lacks.
- Yarn, uv, Cargo, Bun, Bundler and others write no group. There a transitive package has no `scope` until a graph from
  the container relates it to a direct one.
- The members of a workspace are known only once the container ran. Before that a request of a member stays unresolved,
  while the releases of its lockfile are listed and checked.

## Evidence

- [Build, tests on 31 sample lockfiles and packed CLI](https://github.com/acaprino/daodan/actions/runs/52939934788),
  with [the tests](../../stack-analyzer/src/lockfiles.test.ts).
- [Version support of the lockfile readers](../upstream-gaps.md#lockfile-readers) and the SCALIBR rows of the
  [register of gaps](../upstream-gaps.md#register-of-forks-and-gaps).
- `test_real_lockfiles_answer_the_requests_and_say_what_needs_each_release`
  ([declarations](../../tests/test_stack_package_declarations.py)) and the scope tests of
  [the check](../../tests/test_security.py).

## Related

- [Recognize the stack from the inventory with Daodan's internal package](2026-12-14-recognize-the-stack-from-the-inventory-with-daodans-internal-package.md)
- [Evolve the dependency check with each technology Daodan recognizes](2026-12-13-evolve-the-dependency-check-with-each-technology-daodan-recognizes.md)
- [Collect dependencies during module discovery and indexing](2026-12-13-collect-dependencies-during-module-discovery-and-indexing.md)
- [Separate component identity from advisory coverage](2026-12-13-separate-component-identity-from-advisory-coverage.md)
