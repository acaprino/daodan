# Mercury in Kiri · 254 paired projects

**Steps 1–4 took 26.7% less time. Declaration parity failed.** Of 254 paired
projects, 251 ran faster with Mercury. On the 205 pairs with comparable
reader outcomes, elapsed time fell by 28.6%. The original run missed
2,444 indirect Go requirements across 41 projects, counted once per name
and project. An absent declaration alone cannot tell us whether an advisory
would be missed.

The run ended on 1 January 2027. It compares
[Daodan 22ec9e842](https://github.com/acaprino/daodan/tree/22ec9e842f4d2cc70a8eaa97b824e7ce779dd5fb)
(`1.27.6-daodan.35` with Renovate 44.239.1) with
[Daodan c13de38e5](https://github.com/acaprino/daodan/tree/c13de38e55565b183f27598d615e9c4711e316aa)
(`1.27.6-daodan.37` with Mercury). The [Rust checks](#cargo-minimum-and-workspace-discovery),
[Node replay](#node-overrides) and [Go replay](#go-indirect-requirements) use later builds.
The corpus totals preserve the original comparison.

## Time

| Elapsed seconds | Before | Mercury |
| --- | ---: | ---: |
| Steps 1–4, total | 77,164.402 | 56,535.803 |
| Step 3, recognize stack | 633.961 | 672.036 |
| Step 4, find modules | 71,885.789 | 51,158.102 |
| Steps 1–4, median per project | 257.014 | 176.402 |
| Steps 1–4, nearest-rank p95 | 777.844 | 690.808 |

The saving was 5 h 43 min 49 s of cumulative analysis time. Step 4 includes
setting up the external reader in the old revision. Step 3 took 38 s longer
across the corpus. Project size, public network waits, caches and available
resources affect these measurements.

| Runner | Projects | Before, s | Mercury, s | Reduction | Faster |
| --- | ---: | ---: | ---: | ---: | ---: |
| AWS, one engine | 151 | 43,324.660 | 31,417.843 | 27.5% | 150 |
| AWS, two isolated engines | 62 | 17,897.458 | 12,997.263 | 27.4% | 60 |
| GitHub Actions, Windows | 41 | 15,942.284 | 12,120.697 | 24.0% | 41 |

[Timing by project and source commit](timing.csv) contains one complete pair
per project. The order column is the corpus index. Both revisions ran in sequence
on the same runner, alternating which went first. Concurrent projects overlap in
wall time. Different runners handled different projects, so these rows cannot measure
the speedup from parallel execution.

Use `1 − sum(mercury_s) / sum(old_s)` for the overall reduction. On the 205 pairs
with `comparable=1`, times went from 53,724.738 to 38,350.123 s. This filter
requires a completed old reader, no failed, unavailable or unrun sources, matching
counts of major errors per source and the same roots with partial Node installations.
Major errors cover models, restores, toolchain availability, unreadable manifests,
unsupported locks and unresolved dependencies. Equivalent failures may still exist.
[Gap counts](gaps.csv) include partial results and routine limitations on both sides.

Eleven pairs have a failed, unavailable or unrun source. For example, Gradle
failed twice on `nowinandroid`. In `gin-vue-admin`, Compose could not resolve the
environment files and prevented multiple readers from running in both revisions.
The old reader ran on 253 projects. Mercury CI ran on 225 and Mercury Yarn on 19.
A reader can be unnecessary on a project. On `polar` only the older revision
missed the TypeScript run. Its 3,130.084 and 1,394.060 s contribute to the
overall time and are excluded from the comparable subset.

[Reverse-order repeats](repeats.csv) on one AWS engine reproduced a slowdown
only on `semver` (116.831 to 177.247 s). Cargo took 33.7 and 164.7 s in the
repeat. The two other first-run slowdowns, `owncast` and `ctfd`, reversed.
These checks are excluded from the main totals.

## Coverage

**Example.** A shop pins a transitive package through an override. The lock still
selects the same version after migration. If the override disappears, a unit can lose
the link to that version even though installation succeeds.

| Distinct facts summed across projects | Before | Mercury | Only before | Only Mercury |
| --- | ---: | ---: | ---: | ---: |
| Ecosystem and package name | 25,777 | 20,683 | 5,117 | 23 |
| Name, ecosystem, requested version and file | 37,867 | 29,865 | 8,267 | 265 |
| Resolved library names by ecosystem | 19,549 | 19,051 | 498 | 0 |
| Resolved libraries per unit, version and file | 73,862 | 70,625 | 3,237 | 0 |
| npm lock selections by location | 50,831 | 50,831 | 0 | 0 |
| Installed npm entries by root and location | 135,621 | 136,998 | 1 | 1,378 |
| Build and virtual modules | 2,568 | 2,567 | 1 | 0 |
| Tool, version and file | 2,182 | 2,129 | 85 | 32 |
| Test / start / build commands | 586 / 1,330 / 777 | 585 / 1,329 / 776 | 1 / 1 / 1 | 0 / 0 / 0 |

[Coverage by project](coverage.csv) reports set differences within each case.
[Identities by ecosystem](identities.csv) lists the nonzero identity differences.
The same fact can contribute to several views. A missing key requires review because the
old reader also produced runner labels, duplicate aliases and OS packages labelled as images.

### Findings to reproduce

- **Rust.** The 3,155 missing Cargo associations come from `hoppscotch` (2,281)
  and `axum` (874). The missing module and the three missing commands belong
  to `hoppscotch`. The [targeted checks](#cargo-minimum-and-workspace-discovery)
  recovered them all.
- **Go.** Of 2,452 missing Go identities, 2,444 match a `require` name and version marked
  `// indirect` in the pinned `go.mod` files across 41 projects. Count each name once per
  project. Keep local `replace` paths separate. Compare the [Go reader](https://github.com/acaprino/daodan/blob/c13de38e55565b183f27598d615e9c4711e316aa/daodan/core/premap/go.py#L173)
  with [k9s](https://github.com/derailed/k9s/blob/a54dd89573168e82e0746048ffbce06221941f49/go.mod).
- **Node.** Across 14 projects, the remaining 82 missing associations are npm
  packages. All 65 distinct project, name, version and lockfile combinations
  remain in the corresponding locks ([each one explained](#node-overrides)). Two overrides illustrate the problem.
  [postcss 8.5.23](https://github.com/open-telemetry/opentelemetry-demo/blob/b825c7c257268081dcfeff52d0f053fce1ef2561/src/react-native-app/package.json#L55-L56)
  disappears from two units in `otel-demo`. The [rollup alias](https://github.com/navidrome/navidrome/blob/498fb5e14acff9122c723e3791c24ff2784e704a/ui/package.json#L84-L87)
  loses `@rollup/wasm-node 4.60.1` in one unit. Both selections survive in their locks.
  Navidrome's `tsc` and `npm-installed` sources failed on both sides. Check pnpm override
  selectors separately in `react-email` and `umami`.
- **Other declarations.** Check nine build and test requirements under `.meta/` in
  `tqdm`, the imported Quarkus BOM in eight POMs of `quarkus-super-heroes` and the
  `PublishWithSatoriGC` SDK in two project files of `files-winui`.
- **Toolchains.** The previous restore failed on `caprine`. Mercury drops the
  `.nvmrc` constraint `lts/hydrogen` and the restore succeeds. This single case explains
  all 1,377 additional installed npm entries. Treat the gain as unconfirmed.
  One installed row also changes on `anything-llm`, where both revisions report
  partial installations in the same three roots. The aggregate record does not
  identify which installed row changed.
  Three non-Linux workflows in `fluent-m3u8` lose the declaration of Python 3.11.
- **File discovery.** Mercury adds three Quadlet files in `lldap`, `.scalafmt.conf` in
  `bootzooka`, `.fvmrc` in `localsend` and `WORKSPACE.bzlmod` in `re2`. Common files
  have matching hashes. The other 250 pairs have identical inventory digests.
  File discovery alone does not establish package extraction.

## Node overrides

**Example.** A shop tells npm to use `color` 2 under `paint`. The lock contains a nested
copy at 2.1 and another at 1.5 in the root. Only the copy reached from `paint` qualifies.
A Python project in the same folder gains no npm dependency from this rule.

On 2 January 2027 Mercury `1.27.6-daodan.44` on Daodan base `10cd33a70` and Node 22.23.4 read the manifests and
the lockfiles of the 254 projects at their recorded commits. The [replay](node_overrides.py) takes the
units of every kind from the recorded Kiri analysis and the expected places from
[npm's published class](../../mercury/benchmarks/npm-pairs.mjs), which also takes `legacy-peer-deps` from `.npmrc`. No
project ran.

| Measure | Result |
| --- | ---: |
| npm lock selections in the corpus | 50,831, as in the original comparison |
| npm lock selections in the 14 projects below | 22,062, the same location, name and version as in `.42` |
| Projects where npm is the package manager in use | 47 |
| Pairs of a rule and a place, as npm gives them | 117 |
| Pairs or unit links that differ from npm | 0 |
| Gaps | 27 `override_unresolved`, 3 `override_inactive` |

The [82 associations](npm-overrides.csv) that the migration had lost, each with the unit, the rule and the release that
npm puts there:

| Result | Rows | Evidence |
| --- | ---: | --- |
| `recovered` | 62 | Same unit, lockfile, package and version |
| `wrong-attribution` | 17 | The old row gave an npm package to a Python (13), Ruby (2) or Cargo (1) unit for sharing the folder, with no recorded relation between the two. In `owncast` npm governs the project and does not read `resolutions`: its `babel-preset-current-node-syntax` 1.2.0 is an ordinary transitive package |
| `wrong-version` | 2 | In `bruno` the old rows name the copies at the top of `node_modules`, `brace-expansion` 2.1.7 and `minimatch` 5.1.9. No rule governs them. Those of the rules are `brace-expansion` 5.0.12, and `minimatch` 3.1.5 under `jshint` and 10.2.6 for the requests of 10 |
| `missing` | 1 | The Maven unit of `spring-boot-admin` runs npm in its folder through `frontend-maven-plugin`, and uses `esbuild` 0.28.2. No step records that relation |

A row is `missing` when the build of the unit itself runs npm in that folder. In `yaak` the relation goes the other way:
npm starts the Tauri command, which builds the Cargo workspace, and `cargo build` runs no npm. Its `@vitest/mocker` serves
the tests of the JavaScript code.

The pnpm rules were compared with the files that declare them. All 8 of `react-email` and 31 of `umami` keep their
selector and target, and so do those of 9 other projects. In `beekeeper-studio` and `heroui` one rule each has no row: its
value is `-`, which removes the dependency. In `koel` the two `catalog:` values come out as releases, and their keys
without the `@*` that changes nothing.

To repeat, check out each project at the `meta.commit` of its [case](../step4-baseline/cases/) in `CHECKOUTS/<case>`, run
`npm ci --ignore-scripts` in `mercury/`, and then from the repository root:

```sh
PYTHONPATH=. python -B benchmarks/mercury-kiri/node_overrides.py CHECKOUTS
```

The script reads only the files named above, writes the table again and ends with 1 when a pair or a link differs from
npm's. It needs the 14 projects of the table and takes as many more as the folder holds. A SHA-256 digest from `.42` checks
the selections of the 14.

### Node overrides in Kiri

**Example.** The shop's rule puts `color` 2.1 under `paint`. Kiri builds the map of the modules and runs npm. The unit of
the shop has that release, the Python project beside it has none, and npm has installed 2.1 at that place.

On 2 January 2027 the 14 projects ran again in Kiri 0.3.2 on GitHub's Windows runners, with the revision that had Renovate
and with [Daodan 318b3337](https://github.com/acaprino/daodan/tree/318b333762e0e28c4c4106e0869eccb12ab57611), which holds
`.44`. Nothing of the replay above is used except npm's own class. [One row per project](npm-kiri.csv) has the run.

| Measure, on the 14 projects | Result |
| --- | ---: |
| Associations of the table that the older revision gives again | 82 of 82 |
| Associations with the result of the table on the real graph | 82 of 82: 62 `recovered`, 17 `wrong-attribution`, 2 `wrong-version`, 1 `missing` |
| Pairs or unit links that differ from npm | 0 |
| Places of a rule, and those where npm installed the release of the lockfile | 109, 74 |
| Places where npm installed another release | 0 |
| Places without an installation to compare | 35 |
| npm releases of a unit that only the older revision had | 20, all in the table |
| npm releases of a unit that only `.44` has | 9, all from an override |
| Complete pairs of runs, and those where `.44` was faster | 27, 27 |
| Elapsed time of steps 1–4, all pairs | 16,610 s before, 14,948 s with `.44` (10.0% less) |

- **No installation at 35 places.** npm installs nothing in `geolibre` (15), `uptime-kuma` (4), `primer-react` (2) and the
  `web` folder of `owncast` (1). In `navidrome` (1) the reader of the installed packages fails with both revisions.
- **`bruno`, 30 places.** In the run listed in the file the same reader failed with `.44`, so its row shows none. An earlier
  run of that day, `53337562763`, has 18 of them, all with the release of the lockfile, such as `minimatch` 10.2.6 and
  `brace-expansion` 5.0.12. Its driver did not look for the other 12, which count among the 35 and include `minimatch`
  3.1.5. The reader also failed once with the older revision, in `otel-demo`. The cause is not known.
- **`primer-react` needed 11 runs.** In ten of them Python ended with an access violation on the Windows runner while it read
  the snapshot, four times with the older revision and six with `.44` ([seen before](../step4-baseline/README.md#limits)).
- The runs found four Compose services that the recorded analysis did not have. Both revisions have them.

```sh
gh workflow run windows-containers.yml --ref develop -f 'tests=benchmarks/mercury-kiri/capture.py::test_pair[ab-tududi]'
PYTHONPATH=. python -B benchmarks/mercury-kiri/node_overrides.py CHECKOUTS RECORDS
```

`RECORDS` holds the `<case>.log` of each run's `logs` artifact. The script ends with 1 when a run differs from npm, from the
table or from the older revision. `python -B -m pytest benchmarks/mercury-kiri/test_npm_evidence.py` checks the comparison
on an invented shop.

### Dependency check

**Example.** The shop has the rule `**/old/color: 1.0` in its `resolutions`, and nothing in `old` asks for `color`. Yarn 1
writes `color` 1.0 in the lockfile all the same and never installs it. An alert on that release would be false.

Step 9 read the same 254 projects with `.43` at `10cd33a70` and with `.44`, on one edition of the advisories built on
2 January 2027.

| Measure | `.43` | `.44` |
| --- | ---: | ---: |
| Findings | 16,085 | 16,084 |
| Components | 146,171 | 146,095 |
| Requests without a release | 4,119 | 4,039 |

- The finding that is gone is `form-data` 3.0.4 in `anything-llm`, the case of the example.
- The other 75 components are requests without a release. 80 of these, 49 of them in `full-stack-fastapi` and the others in
  nine projects, now have the release that stands at their place.
- 7,190 components say who needs them where they said nothing or less. 6,059 of them were without a group and are
  needed for development alone. An independent reading of five Yarn lockfiles gives the same 5,472 development releases.
- No finding was added or lost apart from that one.

```sh
PYTHONPATH=<daodan> python -B benchmarks/mercury-kiri/dependency_check.py run CHECKOUTS ADVISORIES BEFORE
PYTHONPATH=. python -B benchmarks/mercury-kiri/dependency_check.py run CHECKOUTS ADVISORIES AFTER
PYTHONPATH=. python -B benchmarks/mercury-kiri/dependency_check.py compare BEFORE AFTER
```

`ADVISORIES` is the `security/advisories.sqlite3` that `daodan security update` writes in the shared folder. A later
edition changes the totals, not the differences.

### Time and memory of the reading

The best of two runs of the packaged command on each of the 254 projects, with two projects at a time on 4 CPUs of a cloud
session, in alternate order:

| Measure | `.43` | `.44` |
| --- | ---: | ---: |
| Elapsed, total | 107.2 s | 117.7 s |
| Elapsed, median and p95 | 0.364 and 0.896 s | 0.392 and 1.014 s |
| CPU, total | 152.6 s | 166.2 s |
| Peak memory, median and highest | 140 and 266 MiB | 155 and 273 MiB |

npm's tree adds from 0.05 to 0.45 s for a lockfile with overrides, and nothing for the others. A lockfile without a `peer`
mark takes two trees, to tell whether npm ran with `--legacy-peer-deps`. The largest growth of a project is 1.00 s and
65 MiB. Of the 151,345 releases of the lockfiles one is no longer listed, the `form-data` above.

## Go indirect requirements

**Example.** A shop requests a module directly in its API and indirectly in a generator.
Recovering the second declaration adds one site. The project already had the module's name.

On 2 January 2027 the packaged Mercury `1.27.6-daodan.42` read [79 saved manifests](go-indirect.csv)
from 41 projects on Node 22.23.4. The comparison used Daodan `2038f676b` with its original
`.41` package and with the Go change. Both runs saw just the saved `go.mod` files.

| Static measure | Result |
| --- | ---: |
| Original declarations preserved, including file and version | 1,068 of 1,068 |
| Indirect requests recovered by file, name and version | 2,814 of 2,814 |
| Indirect requests retained as declared evidence in step 9 | 2,814 |
| Distinct project and module pairs among those requests | 2,493 |
| Of those, already declared directly elsewhere in the project | 49 |
| Previously missing indirect project and module pairs recovered | 2,444 of 2,444 |

Technology evidence was identical across the component trees. The other eight old Go identities were
seven project and path pairs and one module named by a replacement without a matching requirement.
The [reader tests](../../mercury/src/rules/spec/readerEvidence.test.ts) exercise membership and
replacement rules separately. This replay excludes `go.work`, native model execution and installation.
Step 9 used no advisory database. Go requests remain `unsupported_ecosystem`.

**Example.** The workspace in `team/go.work` includes `./app` and `../lib`. The app sees
the library as a local member even though the library cannot find this workspace by walking
up from its own folder. A module left out of the workspace still counts as external.

The `.43` reader and simulated Go model cover this sibling case separately. Repeating the
79-file check on `.43` preserved all 3,882 requirements, including the 2,814 indirect ones.

As an independent check, copy Daodan's [pre-map manifest](../../daodan/core/premap/go.mod)
and [Mercury's parser manifest](../../mercury/scalibr/go.mod) from this change into an empty tree.
The `gomod` grammar in [manifest_syntax](../../daodan/core/manifest_syntax.py) finds 237
`require_spec` nodes with a `// indirect` comment. Mercury reported exactly those 237 file, name
and version combinations. Neither file contributed to the original comparison.

Two wider checks failed on both the base revision and the change in Cloud. The Cargo desktop
test in `tests/test_codebase_map_premap.py` expected an unset surface and got `desktop`. The
memory exhaustion test in `mercury/src/lockfiles.test.ts` exceeded 10 seconds on a nested
`pdm.lock` in isolation on each revision. A separate check of the shipped reader confirmed that
it reported a parser failure and then read `dplyr` 1.1.4 from the next `renv.lock`.

To repeat, use the commits in [timing.csv](timing.csv) and copy only each listed file to
`<root>/<case>/<path>`. Check the file bytes against `file_sha256`. Call
`daodan.core.stack_analyser.run(root)` with empty exclusions on this copy for each release.
Collect declarations across the component tree. Compare the original rows with the new ones
outside `group=indirect`. For each file, sort the expected indirect pairs by name and version.
`requests_sha256` hashes the concatenated UTF-8 lines `name@version`, each ending in LF.
Check the count and hash both in Mercury and after `stack_recognition.found`, `premap.join`
and `scan.report`, using each declared evidence path and its component's requirement.

## Repeat a pair

Use the two pinned trees with their packaged analyzers, Python 3.13 and Kiri 0.3.2.
The AWS Windows Server 2025 VM ran Ubuntu in WSL2 with 4 vCPUs and
7.6 GiB of Linux memory. In the parallel group two systemd services used
separate delegated cgroup namespaces and separate Daodan shared directories,
each limited to 2 vCPUs and 3.75 GiB. Keep each pair on one engine with its own
shared grammar cache. The last column of `timing.csv` gives the AWS worker
number for these pairs or the GitHub run ID for [Windows](#split-a-run-across-github-actions-and-aws).
Use fresh snapshots and separate project state. The initial warm-up
on `python-semver` is excluded. Its subsequent measured pair is included.

1. Choose a row from `timing.csv`. Check out its pinned source once with
   [checkout_source](../../tests/real_build_tools.py) using the corresponding
   [source record](../../examples/). Keep the same path for both revisions.
2. In each Daodan revision, follow the order in the row. Use
   [baseline.require_kiri and baseline.no_model](../step4-baseline/baseline.py)
   around [discovery.measure(project, snapshot, fast_scan=False)](../module-discovery/discovery.py).
   All project execution stays inside Kiri. Allow each requested public host for that
   analysis only and retain the network decisions. Exclude checkout from the clock.
3. Time the measurement with a monotonic clock. Use `step.started` and `step.finished`
   in the pipeline journal for step durations. Check the no-model stubs, the Kiri and
   analyzer versions, the old reader's presence on the first revision only, and the
   inventory digests. If digests differ, verify the scope, file lists and hashes of
   all common files before accepting a pair.
4. Compare `premap.json` for packages, toolchains, Node selections, installations
   and commands. Drop line fragments when comparing declaration files. For commands
   compare root, runner, declaration site and arguments. Compare `technologies.json`
   for resolved libraries by unit, ecosystem, name, version and path. In `modules.json`
   compare build and virtual modules by kind, name, provenance and manifests.
   Verify absent declarations against the pinned source before calling them losses.

This records the input to later security checks. Advisory matching, actual vulnerability
counts, a fully cold cache and repeated warm runs across all projects remain outside this comparison.

## Cargo minimum and workspace discovery

**Example.** A shop has two independent Rust workspaces. One crate supports Rust 1.77.2,
the other uses edition 2024. Installing Cargo 1.77.2 for both prevents the second
workspace from reporting its build, test and start commands.

On 1 January 2027, the same AWS runner checked
[Hoppscotch 55908a76](https://github.com/hoppscotch/hoppscotch/tree/55908a76a1d0555c9bbb5d74244c14173df95b06)
with [Daodan 632806394](https://github.com/acaprino/daodan/tree/632806394ce03e086d53b36a192c69422def23ce)
and again with the [Rust selection change](https://github.com/acaprino/daodan/commit/a70bd82f35085caa830785f884207d0aecae10bd). Both runs used the identical
Mercury `1.27.6-daodan.40` archive and matching project inventories. The `.35` values
in [the comparison](cargo-minimum.csv) are from the original pair in the corpus.

The two `rust-version` minima were 1.77.2 and 1.85. The first became an installation
request for the whole run. Cargo 1.77.2 rejected format 4 locks and the edition 2024
manifest of `webapp-bundler`. Mercury's static lockfile records already contained
all 2,840 of the original directory, name and version keys. The native graphs
contained only 559. After excluding minima from version requests, the stable default
recovered all 2,840, the 25th module and one command each for build, test and start.
The exact stable Cargo version was not recorded. The two runs took 520.914 and
520.357 seconds. One pair establishes no performance trend.

Repeat the procedure above with [this source record](../../examples/hoppscotch/source.json)
before and after the change. Compare the parent directory of each Cargo manifest
with that of each lock, and require matching package names and versions. Check
`cargo metadata --locked` and the remaining gaps in both runs. An example without
a lock still had partial metadata and the secret check withheld an environment
example. The change left the 80 missing package identities unchanged.

[Axum 216d1aeb](https://github.com/tokio-rs/axum/tree/216d1aebdd00e94fcd0ca0af8561dcdc42a899de)
lost all 874 library associations and 681 graph selections on Windows with
`.37`. Cargo was unavailable and 62 module models were partial. A separate
[three-way check on AWS](cargo-axum.csv) reproduced the loss. All three reads
had identical inventory digests. The `.41` run with the Rust fix recovered the
exact original associations and graph selections while retaining all 62 modules.
It still lacked 34 package identities from the declarations. These control runs
do not replace the original pair.

## Split a run across GitHub Actions and AWS

**Example.** A shop uses npm on Windows. The same lock can give different
installation results on Linux. Run both revisions on one machine and report times
by runner. In a combined corpus count the project only once.

Select explicit pairs on the manual [Windows containers workflow](../../.github/workflows/windows-containers.yml).
Use `ab` for the older revision first and `ba` for Mercury first. Pass several
space-separated test IDs to keep them on one runner. Retry a failed case by itself.
Allow up to 65 minutes per analysis and 140 minutes for the pair including setup.
The Windows job ends after 150 minutes shared by all requested pairs. A timeout
leaves earlier completed records intact and contributes no time for the unfinished pair.

```sh
gh workflow run windows-containers.yml --ref develop -f 'tests=benchmarks/mercury-kiri/capture.py::test_pair[ab-koa]'
```

[The driver](capture.py) checks out the two Daodan revisions of its `PINS`, warms both
on `python-semver`, then times each full discovery with a fresh snapshot. Each
case uses one source checkout and the packaged Kiri engine under WSL 2. The
workflow's `logs` artifact contains a JSON record named `<case>.log` for each
completed pair, or for the revision that finished when the other broke. [The comparison](kiri_evidence.py) records timings, counts, source
errors, coverage differences and network decisions with hashed host names.
The newer pin is now the revision of the [Node runs](#node-overrides-in-kiri). For the 254 pairs
above use the driver at `c0cb83a0`. Check the case commit, order, both pins and the reader states before adding a
row to the report. Keep machine-specific evidence separate even for identical commits.
