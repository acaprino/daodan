# Read lockfiles with OSV-SCALIBR's readers inside Mercury

- **Status:** Accepted
- **Date:** 2026-12-31

## Context

A lockfile records the exact release of every package, transitive ones too. Without a container Daodan read only the
npm one of format 2 and 3. For uv, Poetry, Cargo, pnpm and Yarn it waited for the project's own tool in Kiri, and when
that did not run, the dependency check had ranges where the repository already states releases. For RubyGems, Composer,
Pub, Hex, NuGet, Gradle and others no release arrived at all. Nor did a component say whether production needs it: the
section of a manifest says it for the direct dependencies only.

[OSV-SCALIBR](https://github.com/google/osv-scalibr) (Apache-2.0) is the library Google's own OSV scanner is built on.
It reads the lockfiles of more than twenty tools without running anything, and passes on most of the groups that they
write. It is written in Go and has no package for Node. The owner asked for it among the sources of the stack
recognizer, which became [Mercury](2026-12-31-maintain-mercury-manager-and-reader-sources.md) on the same day.

## Decision

Mercury takes the releases of a lockfile that it has no reader for from SCALIBR's own reader, compiled to WebAssembly.

- **Who reads which file.** [Mercury's own readers](../../mercury/src/rules/spec/nodejs/lockfiles.ts) come first: npm 7 and
  later, pnpm 9, Yarn and Bun. They keep where npm puts each package and the graphs of pnpm, Yarn and Bun.
  SCALIBR's readers take every other format, and what those refuse, such as the files of npm 6 and pnpm 8. The releases of
  a file come from one of the two, never from both.
- **The readers.** [`scalibr/main.go`](../../mercury/scalibr/main.go) names 25 readers of SCALIBR and answers one
  question: the name and the text of a file, and back its packages, each with its version, its groups and where it comes
  from. [`src/lockfiles.ts`](../../mercury/src/lockfiles.ts) loads the module at the first lockfile and gives it
  no argument, variable, folder, connection or process. SCALIBR's messages quote the file, so none comes out.
- **`yarn.lock`.** It never goes to SCALIBR, whose reader of this file drops where each package comes from, takes a tag for a
  name and loses an entry whose key is longer than 1,024 characters. Mercury reads it with Yarn's own parser.
- **The build.** The [workflow](../../.github/workflows/mercury.yml) compiles the module with
  [`build.sh`](../../mercury/scalibr/build.sh). The archive Daodan ships holds `readers.wasm.gz` and the licences
  of every Go module linked into it. The revision of SCALIBR is pinned in
  [`go.mod`](../../mercury/scalibr/go.mod) and [reviewed as Specfy's is](../upstream-gaps.md#updating-the-lockfile-readers-from-osv-scalibr).
- **Where a package comes from.** A private package must never pass for the public one with the same name. The packages of
  `Cargo.lock`, `Pipfile.lock`, `pdm.lock`, `pylock.toml` and `pylock.*.toml` are listed with their origin: the
  scheme and the host of an address, or `file:` for a folder. The whole address can hold a credential and stays in the
  scanner. Step 4 joins these origins to those that Mercury's own readers give and to the ones it reads itself, in the
  manifests and in the lockfiles of npm, pnpm, Bun, uv and Poetry. A package without an address has the registry of the settings, unless another lockfile of the folder
  holds it too and writes its address. The dependency check compares no package of another origin with the advisories. In
  the other ecosystems SCALIBR marks some of the entries that no registry gives, and those are counted, not listed. It
  passes over others, such as the packages of `renv.lock` outside CRAN, and nothing counts them. The rest, such as a gem
  of a private server, are listed without an origin: no advisory is compared with them.
- **The project's own packages.** `uv.lock`, `poetry.lock` and `bun.lock` hold them beside the others. They are neither
  listed nor counted.
- **A damaged file.** A file that its reader cannot read whole keeps the packages it gave and is a `lockfile_unreadable`
  gap. So is a file with the marks of an unfinished merge, which the readers of plain text would take for packages. Other
  damage does not show in plain text (`Gemfile.lock`, `mix.lock`, `gradle.lockfile`): its lines are left out in silence.
- **A version that nobody knows.** SCALIBR reads a file of any version as if it were of one that it knows, and does not say
  so. [`lockfileFormats.ts`](../../mercury/src/lockfileFormats.ts) holds the versions of each format in one table, with the
  rule that its own tool follows and where that rule is written. A file of another version keeps its releases and has a
  `model_partial` gap. Its groups and the links between its packages are dropped. A file without a version is what its tool
  takes it for: an older file for Cargo, Conan, Julia, npm and Rebar, an error for the others. `yarn.lock` and
  `Pipfile.lock` are not in the table, because Yarn 2 and later and Pipenv refuse no version.
- **Groups.** Where a format marks what production does not need, a package without a mark has the group `prod`. Two
  files mark only some packages, and there one without a mark has no group: `pubspec.lock`, which marks the direct ones,
  and `poetry.lock` from Poetry 1.5 to 1.8, which marks the optional ones. A package that production and development
  share keeps both groups in `poetry.lock`, `pdm.lock` and `Pipfile.lock`.
- **Groups from paths.** For Yarn, Bun, uv, Cargo and Bundler, Mercury joins lockfile edges to known roots.
  [Step 4](../architecture/steps/04-find-modules.md) follows the graph by group. It keeps both uses of a
  shared release, and leaves an unreachable release without a group. The dependency check consumes this evidence.
  In `uv.lock`, an explicit extra has a separate vertex reached from the request that names it. A marker
  makes the path conditional. [The inventory](../architecture/services/security.md) keeps the release even
  when the file alone cannot prove its group.
  For an indexed Python environment, the same graph supplies groups for that target. The Python adapter
  records the interpreter facts by lock path. A missing fact stays unknown and Daodan never substitutes
  the host's platform. Without an index the existing cross-platform view remains available.
- **A lockfile marked as generated.** `linguist-generated` in `.gitattributes` folds a file in a diff. A package manager
  writes every lockfile, so the mark leaves none out of steps 3 and 9. In a folder of generated files it stays out with
  them.
- **The way to the check.** `lockfiles` and Mercury's `node_lockfiles` go from `stack.json` to the facts of the same names
  ([`stack_packages.py`](../../daodan/core/premap/stack_packages.py)) and to the
  [inventory](../../daodan/security/inventory.py). The graph of pnpm 9, the folders of npm and Yarn's exact descriptors
  identify the release for each direct request. For pnpm 5 and 6, [step 4](../../daodan/core/premap/npm_lock.py)
  uses the same YAML document as for origins to join importer keys to SCALIBR releases. A missing or stale importer
  entry or a missing Yarn descriptor leaves the request open.
  For the others, the lockfiles of npm, Bun, Cargo, uv, Poetry, PDM and
  Pipenv answer the requests of the manifest beside them and of the members of its workspace, when together they give one
  release alone that satisfies the request. Two that disagree leave it open: one of them was left behind, and nothing says
  which. `pylock.toml` can be an export of one of them, and answers only where Daodan read none of them. An installed
  release answers before a locked one, but not a request with a marker or a platform. Only pnpm gives a member a lockfile
  of its own.
- **What needs a component.** A component's `scope` is the list of what its evidence proves that it is needed for:
  `runtime`, `dev`, `build`, `optional`, and `unknown` when something can also need it that no file names. A direct
  package that production and development both ask for carries both. So does a transitive one, where its lockfile keeps
  both groups. A lockfile speaks for its own project alone: a release that another project installs too, without a lockfile
  that holds it, has `unknown` as well.
- **npm.** Mercury gives the releases of npm 7 and later with the folder of each one.
  [`npm_lock.py`](../../daodan/core/premap/npm_lock.py) adds the groups.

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
- Keep SCALIBR's reader of `yarn.lock` and read the addresses beside it: a second reader of the same file, written by hand.
- Count a package of a private registry and do not list it: the inventory would lose a package that the project uses.
- Trust every group SCALIBR gives: of a package with two groups it keeps one, `dev` for PDM and `prod` for Poetry and
  Pipenv, and it gives the extras of one `uv.lock` package to the project. `main.go` reads these groups beside it, with
  the parser that SCALIBR uses, and drops uv's.
- Refuse a file of an unknown version whole: it would lose the releases that a person can check today.
- Keep the groups of such a file: SCALIBR says `prod` of whatever it finds no mark on, also of what a new format writes for
  development.
- Make `osv-scanner` the engine of the dependency check: a separate question, answered in the
  [analysis of the engine](../plans/analisi-motore-sca/08-architettura-e-servizio.md).

## Consequences

- The archive grows by about 4 MB. A scan with a lockfile costs about 0.1 s more, and 0.05 to 0.3 s for each
  usual file.
- A lockfile over 4 MiB that SCALIBR reads is a gap. Mercury reads those of npm 7 and later, pnpm 9, Yarn and Bun up to the
  20 MB of any file. All the lockfiles of a project, whoever reads them, share 200,000 rows and 12 MiB of the answer. A row
  is a package, a link between two packages, a root or another element of their lists. One that does not fit is left out
  whole, and the next ones are read. The rules of
  [`overrides`, `pnpm.overrides` and `resolutions`](2027-01-02-relate-overrides-with-the-package-managers-own-readers.md)
  take their rows there too: a manifest whose rules do not fit gives none.
- An ordinary file of 4 MiB takes from half a second to about 45 seconds. The slowest are those where SCALIBR looks for the
  line of each package from the top: npm 6 and a `bun.lock` of an unknown version, then `pubspec.lock`. `Pipfile.lock` would
  take two minutes, so its limit is 1 MiB.
- A reader that takes more than 512 MiB stops, and so does one of a file nested deeply enough. The gap has the reason
  `parser`, and the next lockfile gets a new module.
- Only npm, PyPI and crates.io have advisories. The releases of the other ecosystems are in the inventory as
  `unsupported_ecosystem`, without the registry they come from, and the
  [coverage plan](../plans/copertura-dipendenze.md) says what each one lacks. Their requests keep a row of their own.
- When a lockfile does not identify a target uniquely, its edge cannot prove a group. An incomplete graph
  cannot establish exclusive development use. Direct requests keep their own evidence.
- Native workspace membership for npm, Yarn, Bun, Cargo or uv needs the container. A Berry lockfile can already
  identify a member’s manifest and select a release for its descriptor without confirming the installed workspace.
  pnpm's members come from `pnpm-workspace.yaml`.
- Origins go by the name of a package. A name that one lockfile takes both from a repository and from the public registry
  is listed, and neither of its releases is compared with the advisories.

## Evidence

- [Build, tests on a sample of each lockfile and packed CLI](https://github.com/acaprino/daodan/actions/runs/52995660856),
  with [the tests](../../mercury/src/lockfiles.test.ts). This run and the next one are from before Mercury.
- [The lockfiles of the 254 pinned projects](../../benchmarks/stack-coverage/README.md#releases-of-the-lockfiles).
- [Version support of the lockfile readers](../upstream-gaps.md#lockfile-readers) and the SCALIBR rows of the
  [register of gaps](../upstream-gaps.md#register-of-forks-and-gaps).
- `test_real_lockfiles_answer_the_requests_and_say_what_needs_each_release`
  ([declarations](../../tests/test_stack_package_declarations.py)) and the lockfile and scope tests of
  [the check](../../tests/test_security.py).

## Related

- [Recognize the stack from the inventory with Daodan's internal package](2026-12-14-recognize-the-stack-from-the-inventory-with-daodans-internal-package.md)
- [Evolve the dependency check with each technology Daodan recognizes](2026-12-13-evolve-the-dependency-check-with-each-technology-daodan-recognizes.md)
- [Collect dependencies during module discovery and indexing](2026-12-13-collect-dependencies-during-module-discovery-and-indexing.md)
- [Separate component identity from advisory coverage](2026-12-13-separate-component-identity-from-advisory-coverage.md)
- [Detect generated files only from `.gitattributes`](2026-11-27-detect-generated-files-only-from-gitattributes.md)
