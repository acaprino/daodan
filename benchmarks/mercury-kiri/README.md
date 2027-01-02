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
(`1.27.6-daodan.37` with Mercury). The checks of [Rust](#cargo-minimum-and-workspace-discovery),
[Node](#node-overrides), [Go](#go-indirect-requirements), [NuGet](#nuget-project-sdks) and
[Python](#python-requirements) use later builds.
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
unsupported locks and unresolved dependencies. Equivalent failures may still exist, and a pair in the subset can
still have run a tool at another release: [the same work](#the-same-work) is a narrower question.
[Gap counts](gaps.csv) include partial results and routine limitations on both sides.
[What each pair failed on](outcomes.csv) has one row for each source without a result, major error and partial Node
installation, with the count on both sides. [The rule](kiri_evidence.py) applied to it gives the published subset
again: 205 comparable pairs, 38 with different outcomes and 11 with a missing source
(`python -B -m pytest benchmarks/mercury-kiri/test_kiri_evidence.py -q`).

The rule compares how the sources ended, not the work that they did. Of the 38 pairs, 36 are out only because the two
sides count unreadable manifests or missing toolchains differently: a file that two readers refuse counts twice, and a
toolchain counts once for each declaration. With those 36 the reduction is 26.6% (68,583.7 to 50,363.9 s).

Eleven pairs have a failed, unavailable or unrun source ([why](#the-eleven-pairs-with-a-source-that-did-not-end)).
For example, Gradle failed twice on `nowinandroid`. In `gin-vue-admin`, Compose could not resolve the
environment files and prevented multiple readers from running in both revisions.
The old reader ran on 253 projects. Mercury CI ran on 225 and Mercury Yarn on 19.
A reader can be unnecessary on a project. On `polar` only the older revision
missed the TypeScript run. Its 3,130.084 and 1,394.060 s contribute to the
overall time and are excluded from the comparable subset.

[Reverse-order repeats](repeats.csv) on one AWS engine reproduced a slowdown
only on `semver` (116.831 to 177.247 s). Cargo took 33.7 and 164.7 s in the
repeat: the [Rust that its minimum selected](#cargo-minimum-and-workspace-discovery)
copied the whole index of crates.io. The two other first-run slowdowns, `owncast` and `ctfd`, reversed.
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
old reader also produced runner labels, duplicate aliases and OS packages labelled as images
([counts by rule](#names-and-toolchains-by-rule)).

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
- **Other declarations.** Ten NuGet names come from [project SDKs and a global package](#nuget-project-sdks), and nine
  PyPI names of `tqdm` from [requirements files under `.meta/`](#python-requirements). The imported Quarkus BOM is back
  in the eight POMs of `quarkus-super-heroes`, at its line and with the role `bom`: 3.40.1 in six and 3.40.1.2 in two.
  [The test](native/test_04_maven.py) wants Maven's own answer to prove the release of the 13 imports of that project
  and of `spring-boot-admin`: @@MAVEN_RUN@@. The first [run in
  Kiri](https://github.com/acaprino/daodan/actions/runs/53305849228), on the trial build `61c6e5a4`, proved four: the
  effective POM of the eight modules had no mark of that BOM, and the test did not ask for one. It does not say which
  release a library takes in a module that manages it itself, nor under another profile.
- **Toolchains.** [Each of the 85 and 32 differences has a rule](#names-and-toolchains-by-rule). On `caprine` the
  workflows ask for Node 20 and `.nvmrc` for `lts/hydrogen`, which is Node 18. Every revision installs Node 20, because
  a number wins over a name. The old one then asked for the line too, and the restore did not start. `.37` dropped the
  line, and npm installed the 1,377 additional entries. The line is read again, and
  [the check](../../docs/reference/build-tools/families/node.md#node-choice-and-pin) now asks only for what the choice
  kept: [in Kiri](https://github.com/acaprino/daodan/actions/runs/53322685866), on the trial build `391d43ea` of
  2 January 2027, npm installs 1,377 entries. On `anything-llm` one installed package has another version or folder, and
  the two records keep only counts. Both sides are partial in the same three roots. One item of the
  [coverage proof](native/test_06_copertura.py) exports each row, and it has not run yet. The three Windows and macOS
  workflows of `fluent-m3u8` ask for Python 3.11, as its Linux jobs do: nothing is lost. In eight projects no
  Linux job gives the version of a tool and a Windows or macOS job does. It is read again where nothing else states one: in
  `beekeeper-studio`, `jellyfin-ios`, `peopleinspace` and `sharex`. In `pyfa`, `pot-desktop`, `flow-launcher` and
  `otel-demo` a file of the project states it too, and the map has that one.
- **File discovery.** Mercury adds three Quadlet files in `lldap`, `.scalafmt.conf` in `bootzooka`, `.fvmrc` in
  `localsend` and `WORKSPACE.bzlmod` in `re2`. None of them adds or removes a name: no reader opens the first three
  kinds, and the last holds only comments. Common files have matching hashes. The other 250 pairs have identical
  inventory digests.

## Names and toolchains by rule

**Example.** The old reader listed `ubuntu` among the shop's GitHub Actions, because a job runs on `ubuntu-latest`, and
`curl` among its images, because the Dockerfile installs it. Mercury lists neither. The two differences say nothing about
the packages of the shop.

On 2 January 2027 the old reader (Renovate 44.239.1) and the packaged `.37` read the 254 pinned sources again on files
alone. The differences match [identities.csv](identities.csv) and [coverage.csv](coverage.csv) project by project, so each
name has a cause. A name counts once per project.

| Names only before | Count | What they are |
| --- | ---: | --- |
| `docker` | 927 | Debian and Alpine packages that a `RUN` installs |
| `docker` | 12 | True images that the map leaves out: the program that reads the file (`# syntax=docker/dockerfile`), which BuildKit downloads |
| `docker` | 15 | **Lost images, read again**: twelve that a Dockerfile only copies from or mounts, one named by the default of an `ARG`, two in files such as `dockerfile_agent` |
| `docker` | 2 | **Lost images, read again**: two of one `Earthfile` |
| `docker` | 4 | Targets of that `Earthfile`, which are no image |
| `docker` | 10 | Six placeholders or files of a template, two in folders outside the map, two images the project builds itself |
| `github-actions` | 286 | Labels of `runs-on` |
| `github-actions` | 251 | Tools of a `with` input that are toolchains of the map |
| `github-actions` | 123 | Tools of a `with` input whose version the map does not have: 116 are not in it, such as `golangci-lint`, `uv` and `goreleaser`, and 7 have the version of another file, such as Rust in `axum`. In 48 the file writes a number. **Open** ([what is read](../../docs/reference/tool-playbook.md#ci-evaluation--apt-prerequisites)) |
| `github-actions` | 4 | Tools that a Windows or macOS job sets up and a file of the project states too. The file's version is the one in the map: `flow-launcher`, `gaphor`, `ink-lib` and `otel-demo` |
| `github-actions` | 104 | The repository of an action in a folder (`github/codeql-action` for `github/codeql-action/analyze`) |
| `github-actions` | 70 | 67 images of `container`, `services` or `docker://`, now under `docker`, and three workflows GitHub does not run |
| `swiftpm` | 15 | The same packages, named by owner and repository in place of SwiftPM's identity |
| `rubygems` | 2 | The `ruby` line of a `Gemfile`, which is the language |

The 23 names only after are 13 `jsr` packages that the old reader called npm, and ten actions in a folder. The names of the
other ecosystems belong to the rules of their own sections.

| Tool, version and file only before | Count | What they are |
| --- | ---: | --- |
| Runtimes that the tag of an image names, in files the host's grammar refused or in the forms above | 30 | Read again |
| `typescript` under an npm alias (`npm:@typescript/typescript6@…`) | 24 | Still a package. Whether an alias states the version of a tool is [open](../../docs/backlog.md#5-scelte-aperte-non-bloccanti) |
| `.nvmrc` with a long-term support line | 2 | Read again |
| Windows and macOS jobs of `fluent-m3u8` and `pyfa` | 4 | Nothing lost: the Linux jobs of the first state the same 3.11, and `.python-version` of the second the same 3.14 |
| Five images without a version, a list over several lines that the old reader took for one value, an empty version that is now 10 | 7 | Nothing lost |
| Templates, `.oss-scanner`, a link to a Dockerfile that is read | 5 | Outside the map, or stated at the target |
| The Node that a Feature of a dev container installs | 4 | Two read again from `53b6792e`. The other two write no version |
| Tools that mise installs as packages | 3 | Read again, as packages of npm and PyPI |
| The Python of a composite action and the Rust of an `Earthfile` | 2 | Read again |
| Kotlin and Scala in build scripts | 3 | Open |
| The edition of a crate of `hoppscotch` | 1 | Recovered by the [Cargo minimum](#cargo-minimum-and-workspace-discovery) |

The lost module, test, start and build command are all that crate.

### The eleven pairs with a source that did not end

The record of the run keeps the state of each source, never its first error. In December the same sources had already
failed in ten of the eleven, with the old reader and close to the same seconds: none of them is a regression of Mercury.
In the eleventh, `polar`, `tsc` did not start on the old side alone.

| Source that did not end | Projects | Why |
| --- | --- | --- |
| BuildKit | `wallabag`, `litestar-fullstack`, `microbin`, `plausible` | **A defect of Daodan, open** ([limit](../../docs/reference/build-tools/buildkit.md#limits-and-known-gaps)), reproduced on the host's side and in Kiri. The secret check flags a tracked `.env`, so each of its values is hidden in the answer of the Dockerfile helper, a `0` too, and the whole answer is withheld. Of the 27 projects with a private `.env` where the helper started, these four are the only ones with a flagged file, and the only ones that fail |
| Every source of the container | `gin-vue-admin` | A stop on purpose. Compose refuses `web/.env.development`, whose lines 9 to 11 are comments written with `//`, and no copy enters the container with private values that Daodan could not read |
| Gradle | `nowinandroid` | The 1,800 seconds that the commands of one run have together |
| npm | `eshop` | Two workflows ask for two lines of Node, `20.x` and `lts/*`. The name wins and its release is no 20, so Daodan installs no Node and the restore does not start ([rule](../../docs/reference/build-tools/mise.md#project-toolchains)) |
| `tsc` and the installed packages of npm | `navidrome`, `bootzooka`, `plausible`, `nx-examples` (Nx too) | **A defect of Daodan, open** ([problem](../../docs/reference/tool-playbook.md#how-node-projects-are-composed-and-prepared)). The restore leaves in its home a folder that only its user opens, and the step that hands the copy to the next container cannot read it |
| `tsc`, old side only | `polar` | Not recorded. In a [new pair](https://github.com/acaprino/daodan/actions/runs/53308560047) of 2 January 2027, with the trial build `345d9b70`, the first restore of its packages stopped at Daodan's limit of 1,800 seconds on both sides. The old side ended after 3,210 seconds, and the other was stopped at 3,900 |

[native/test_06_copertura.py](native/test_06_copertura.py) runs each of them alone in Kiri and writes the first line of its
error. On 2 January 2027 nine of the eleven ran again on the trial build `757f4d6e`, and the same sources stopped
([first run](https://github.com/acaprino/daodan/actions/runs/53309781475),
[second run](https://github.com/acaprino/daodan/actions/runs/53309793373)). `nowinandroid` waits for a run, and `polar`
for a pair with [more time](#compare-a-reviewed-candidate-with-35).

The first run also checked what is read again: the images of `beszel`, `full-stack-fastapi`, `litestar-fullstack` and
`opengist`, and the runtimes of `caprine`, `elk`, `full-stack-fastapi`, `pyfa` and `sharex`. All of them are in the map.
It passed on `caprine` although Daodan had refused its restore. The test now asks `caprine` and `elk` for installed packages
too, and [it passes](https://github.com/acaprino/daodan/actions/runs/53322685866) on `391d43ea`: 1,377 in `caprine`, 1,543
in the root of `elk` and 1,280 in its `docs` folder.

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

**The row that was counted twice.** An earlier reading called 20 rows wrong, `esbuild` 0.28.2 among them, because npm's rule
belongs to the npm unit of the same folder. Read again on its own, the row is `missing`: the `pom.xml` of
`spring-boot-admin-server-ui` runs `npm ci` there. Whether that makes the package one of the Maven unit's own is
[still to be decided](../../docs/backlog.md#5-scelte-aperte-non-bloccanti).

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
  The likely cause is [a fault of tree-sitter 0.26.0](../../docs/upstream-gaps.md#register-of-forks-and-gaps) that frees
  memory still in use on a workflow of this project. Daodan avoids it since `d248b6f3`.
- The runs found four Compose services that the recorded analysis did not have. Both revisions have them.

```sh
gh workflow run windows-containers.yml --ref develop -f 'tests=benchmarks/mercury-kiri/capture.py::test_pair[ab-tududi]'
PYTHONPATH=. python -B benchmarks/mercury-kiri/node_overrides.py CHECKOUTS RECORDS
```

`RECORDS` holds the `<case>.log` of each run's `logs` artifact. The script ends with 1 when a run differs from npm, from the
table or from the older revision. `python -B -m pytest benchmarks/mercury-kiri/test_npm_evidence.py` checks the comparison
on an invented shop.

**A second check, made before `.44`.** [native/test_01_npm.py](native/test_01_npm.py) checks the 82 rows on the units that
Daodan finds in Kiri, then runs `npm ci --ignore-scripts` and compares the name and version of every governed slot. On
2 January 2027 the 82 rows agreed with the earlier reading, and 13 projects installed what their lock says in all 99 slots.
npm refuses the lock of `owncast` beside its own `package.json` (`EUSAGE`), so no install speaks of its one row. At that time
Daodan read the rules by itself, without npm's class. Each log lists the answers that the hosts of the scan got, each host
as a digest. Since `cb3b0cc74` it also lists those of `npm ci`, and no run has used that yet. Runs
[53307945117](https://github.com/acaprino/daodan/actions/runs/53307945117),
[53307957340](https://github.com/acaprino/daodan/actions/runs/53307957340) and
[53307976254](https://github.com/acaprino/daodan/actions/runs/53307976254) on the trial build `d7495be0`, and
[53312507492](https://github.com/acaprino/daodan/actions/runs/53312507492) on `391ba7b9` for `primer-react`: its first
run, before [the fix for tree-sitter](../../docs/upstream-gaps.md#register-of-forks-and-gaps), ended Daodan's process.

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

**With the real `go`, 2 January 2027.** [native/test_go_cargo.py](native/test_go_cargo.py) ran in Kiri on the trial build
`61c6e5a4` with a provisional Mercury `.44` that was never published: [eight invented workspaces and five public
ones](https://github.com/acaprino/daodan/actions/runs/53305798865), then [seven projects of this
comparison](https://github.com/acaprino/daodan/actions/runs/53305808670). All 20 cases passed.

| Projects | `go.mod` files | Indirect requests, Go | The same from Mercury | Only Go, in folders the scan leaves out |
| --- | ---: | ---: | ---: | ---: |
| Seven of this comparison | 39 | 472 | 419 | 53 |
| Five public workspaces | 97 | 4,855 | 3,339 | 1,516 |

The fast scan leaves `examples/` out, so only Go declares what its files ask. In every other file the two readers give the
same indirect requests. In `protoactor-go` two workspaces name a folder that the copy lacks, and Go refuses both. Their
modules keep their requests and their link to the library, with Go's reason beside them.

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

## NuGet project SDKs

**Example.** A shop's tests start with `<Project Sdk="Shop.Testing/4.0.2">`. NuGet downloads that package to
build them. Mercury took the name for a sign of .NET and dropped the version, so the package was no longer on
the map.

Mercury `1.27.6-daodan.43` lost ten NuGet names on eight projects. Nine are MSBuild project SDKs, and the
tenth is a `GlobalPackageReference`.

| Case | Name | Version | Form |
| --- | --- | --- | --- |
| `files-winui` | PublishWithSatoriGC | 10.0.15-satori.42242472690.2 | `<Sdk>` in two projects |
| `eshop` | Aspire.AppHost.Sdk | 13.6.0 | `Project Sdk` in five projects |
| `eshop` | MSTest.Sdk | 4.0.2 | `global.json`, five projects |
| `ardalis-cleanarchitecture` | Aspire.AppHost.Sdk | 13.6.5 | `Project Sdk` in one project, `<Sdk>` in two |
| `ardalis-cleanarchitecture` | Microsoft.Build.CentralPackageVersions | 2.1.3 | `<Sdk>` in nine projects |
| `jasontaylor-cleanarchitecture` | Aspire.AppHost.Sdk | 13.6.5 | `Project Sdk` in two projects |
| `winui-gallery` | Microsoft.Build.CentralPackageVersions | 2.0.1 | `<Sdk>` in one project |
| `zlib` | Microsoft.Build.NoTargets | 3.5.6 | `Project Sdk` in one project |
| `devtoys` | MSBuild.Sdk.Extras | 3.0.44 | `global.json`, no project |
| `ilspy` | TomsToolbox.Composition.Analyzer | `$(TomsToolboxVersion)` | `GlobalPackageReference` |

`1.27.6-daodan.45` declares all ten again, with no other name removed or changed. Since `a82a61949` it also lists two
versions of `winui-gallery` that were missing, 0.3.269 of `Microsoft.Windows.CsWin32` and 1.7.260316102 of
`Microsoft.Windows.SDK.BuildTools.MSIX`. The project gives them with `PackageReference Update`, in a group whose
condition is now with them: `'$(IsInWinUIRepo)' != 'true'`.

What MSBuild and NuGet do with the ten names ran in Kiri on 2 January 2027 with the .NET SDK 10.0.404, one case per
item, on the trial builds `61c6e5a4` and `d7495be0`:

| Cases | Run |
| --- | --- |
| `zlib` | [53305858181](https://github.com/acaprino/daodan/actions/runs/53305858181) |
| `eshop` | [53305874000](https://github.com/acaprino/daodan/actions/runs/53305874000) |
| `files-winui`, `winui-gallery` | [53307867945](https://github.com/acaprino/daodan/actions/runs/53307867945) |
| `ardalis-cleanarchitecture`, `jasontaylor-cleanarchitecture` | [53307877858](https://github.com/acaprino/daodan/actions/runs/53307877858) |
| `devtoys`, `ilspy` | [53305890073](https://github.com/acaprino/daodan/actions/runs/53305890073) |

MSBuild imports seven of the nine SDKs at the declared version, in every project that step 4 names. No project of
`devtoys` uses its SDK. The one of `winui-gallery` is not proven: MSBuild stops on its project (MSB4019), probably because
it imports `Common.props` and the file is `common.props`, which Linux tells apart. In `ardalis-cleanarchitecture` three of
the twelve uses are under `sample/`, which the scan leaves out. In `ilspy` the restore of one project selects the
global package, which the map gives to 16 projects at 2.26.1.

These runs prove the rule for the SDKs, not the versions of the packages. The test now compares those with what NuGet
is asked for, in `project.frameworks.<framework>.dependencies` of the `project.assets.json`, and restores one project
with several target frameworks where Linux has them all. No run has done it yet. Four forms have never met a real
MSBuild: a version that changes with the target framework, central versions with conditions, a `GlobalPackageReference`
in an imported file, and a version written for an SDK that the .NET SDK carries. The eight projects have none of them.

Four cases failed in the first two runs and passed once the test was corrected. It counted the projects under `sample/`,
required two restores that do not end on Linux, and let
[NuGet's audit](../../docs/reference/tool-playbook.md#rust-go-net-and-zig) stop the others.

```sh
gh workflow run windows-containers.yml --ref develop \
  -f 'tests=benchmarks/mercury-kiri/native/test_05_nuget.py::test_real_case[files-winui]'
```

`<case>.log` keeps four facts apart: what step 4 declares, the SDKs that MSBuild imports with the packages that it
adds, what a restore selects and what step 9 lists. `files-winui` and `winui-gallery` are programs for Windows, and
`UNPROVED` in [the test](native/test_05_nuget.py) names what the Linux container did not prove of them: both restores,
and the evaluation of the second. Each has the likely cause beside it, as a hypothesis. The log keeps only the codes of
the errors (NETSDK1083 and NETSDK1203 for the first, NU1301 and MSB4019 for the second), so it does not show that Linux
is the cause.

## Python requirements

**Example.** A shop locks `click` in `uv.lock` because Flask needs it. No manifest of the shop names `click`.
The old reader listed it among the declarations. Now the security check lists it with its locked version.

On 2 January 2027 the 295 PyPI names that only the old side had were traced on the pinned sources, steps 1 to 4
with the readers alone and step 9 without a catalogue.

| Project | Names | What they are | Step 9 |
| --- | ---: | --- | --- |
| `harlequin`, `mealie`, `bank-of-anthos` | 128, 85, 45 | Packages of `uv.lock` that no manifest declares | All there, with the locked version |
| `fastapi-forge` | 25 | Declarations of a cookiecutter template, which is no TOML until it is rendered | `manifest_unreadable` gap |
| `tqdm` | 9 | `.meta/requirements-build.txt` and `.meta/requirements-test.txt` | Missing before, there after |
| `pdm` | 2 | `pip` and `test-project`, two Git URLs with `#egg=` in a fixture. The old reader named the second after its repository. pip and the map call it `pep508-package` | Missing before, there after |
| `pdm` | 1 | `extra`, from the text `extra == '{extra}'` in `src/pdm/models/setup.py`: a Python string, no requirement | Rightly gone |

The 295 names match the record of the runs one by one. Without a container the old revision has none of them
either: its own walk left `.meta/` out too. Only its Renovate source, which read the whole checkout in the
container, can have given them.

What uv 0.11.28 and pip 26.3.1 do with them ran in Kiri on 2 January 2027:

- **`tqdm`** ([run 53312517325](https://github.com/acaprino/daodan/actions/runs/53312517325), on the trial build
  `391ba7b9`). pip selects the ten packages of the two files because the files ask for them. Step 9 checks nine at the
  release that uv selects. The tenth, `nbval`, comes from a Git address and stays `unsupported_source`.
- **An invented shop with constraints** ([run 53307893284](https://github.com/acaprino/daodan/actions/runs/53307893284), on
  `d7495be0`). Both select the releases that the constraints fix, and neither selects `certifi`, which only a constraint
  names. The run is red for `tqdm`: its test then compared a package with the row of another file.

```sh
gh workflow run windows-containers.yml --ref develop \
  -f 'tests=benchmarks/mercury-kiri/native/test_03_python.py -k test_real_case'
```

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

This records the input to later security checks. These 254 pairs did not keep what step 9 reads, so their
advisories cannot be compared. The [new driver](#step-9-on-the-same-pairs) keeps it. A fully cold cache and repeated
warm runs across all projects remain outside this comparison.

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
The exact stable Cargo version was not recorded.
[A later run](https://github.com/acaprino/daodan/actions/runs/53305817985) chose
Cargo 1.101.0 and gave the same 2,840 associations. The runs of 1 January took
520.914 and 520.357 seconds. One pair establishes no performance trend.

Repeat the procedure above with [this source record](../../examples/hoppscotch/source.json)
before and after the change. Compare the parent directory of each Cargo manifest
with that of each lock, and require matching package names and versions. Check
`cargo metadata --locked` and the remaining gaps in both runs. An example without
a lock still had partial metadata and the secret check withheld an environment
example. The change left the 80 missing package identities unchanged: 50 npm,
23 Docker, 5 GitHub Actions and 2 Go names. None is a crate.

[Axum 216d1aeb](https://github.com/tokio-rs/axum/tree/216d1aebdd00e94fcd0ca0af8561dcdc42a899de)
lost all 874 library associations and 681 graph selections on Windows with
`.37`. The run installed Rust 1.75, the minimum in `examples/Cargo.toml`. Cargo
reads lock format 4 [from 1.78](https://doc.rust-lang.org/cargo/CHANGELOG.html),
so it refused both locks and 62 module models were partial. The gap
`toolchain_unavailable` named the other minimum, 1.85: a run installs one
version of each tool. A separate
[three-way check on AWS](cargo-axum.csv) reproduced the loss. All three reads
had identical inventory digests. The `.41` run with the Rust fix recovered the
exact original associations and graph selections while retaining all 62 modules.
It still lacked 34 package identities: 32 crates that only files under
`examples/` ask for, and the CI labels `rust` and `ubuntu`. These control runs
do not replace the original pair.

**Each lock beside Cargo, 2 January 2027.** [native/test_go_cargo.py](native/test_go_cargo.py) asks
`cargo metadata --locked` in Kiri about the 22 locks of ten projects
([first](https://github.com/acaprino/daodan/actions/runs/53305817985) and
[second run](https://github.com/acaprino/daodan/actions/runs/53305833698), on the trial build `61c6e5a4`). Cargo 1.97 to
1.101 answered for 20. They hold 9,882 releases from a registry or Git. The graph of the default features has 9,737 of
them, and the other 145 join it with `--all-features`. Cargo selects nothing that a lock lacks.

It refuses two locks by its own rules, and the map keeps its reason. In `atuin`, `vendor/axoasset` lies in a workspace
that neither lists nor excludes it. In `geolibre`, the lock of a vendored plugin lacks two dependencies of its
`Cargo.toml`. The first run failed on these two because the test did not expect a refusal. The corrected test passes on
the answers that run recorded, and has not run again in Kiri.

**Crate names.** Across the corpus 126 crate names are only in the older revision. Cargo builds 69 from a folder of the
project, so they are no package. The other 57 are asked only under `examples/`.

**Why `semver` was slower.** Its `rust-version` is 1.68, and the `.37` run installed that release. Up to 1.69 Cargo copies
the whole index of crates.io as a Git repository. [From 1.70](https://blog.rust-lang.org/2023/06/01/Rust-1.70.0/) it asks
for the crates it needs. The same Cargo step in Kiri, the first time and again on the same engine:

| Rust | Cargo's step, first and again | First `cargo metadata` | Index on disk |
| --- | ---: | ---: | ---: |
| 1.101.0, the latest stable, as Daodan chooses now | 40.5 and 35.8 s | 0.5 and 0.6 s | 5 MiB |
| 1.68.2, as in `.37` | 181.6 and 183.8 s | 155.5 and 157.2 s | 782 MiB |
| 1.68.2 with the [sparse index](https://blog.rust-lang.org/2023/03/09/Rust-1.68.0/) | 32.2 and 29.7 s | 0.6 and 0.6 s | 5 MiB |

A run keeps no index for the next one, so an engine already used saves nothing. With the sparse index the commands take
about one second. The rest of the step is the container and the download of Rust.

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
above use the driver at `c0cb83a0`, and `collect.py --historical` to read their records. Check the case commit, order, both pins and the reader states before adding a
row to the report. Keep machine-specific evidence separate even for identical commits.

## Compare a reviewed candidate with .35

**Example.** A shop is analyzed with the old revision and with the next release. The old one finishes, and the
candidate does not end within 65 minutes. The shop's record keeps the old side with its facts, and says
`b timeout: not ended within 3900 s`. The shop stays among the 254 cases as one that is not complete.

[capture.py](capture.py) stays the driver of the published comparisons: its two revisions are fixed in the file, and
running it from another branch measures the same two. [candidate.py](candidate.py) compares the same reference with
the revision in [candidate.json](candidate.json), which changes only with a commit. No input of a run selects a
revision. Before measuring, both checkouts must have the pinned commit, the `VERSION` and `SHA256` declared in
`daodan/core/stack_analyser.py` and an archive with that digest. A short commit is refused. A pair compares two whole
revisions of Daodan: a difference can come from something else than the dependency readers.

1. Write the candidate in `candidate.json`: the full commit, its `VERSION` and its `SHA256`.
   `git show COMMIT:daodan/data/mercury.tgz | sha256sum` gives the digest of the archive.
2. Push the commit, and start the pairs from it. `ab` runs `.35` first, `ba` the candidate first. Several IDs separated
   by a space share one runner, one warm-up and the same downloads:

   ```sh
   gh workflow run windows-containers.yml --ref develop \
     -f 'tests=benchmarks/mercury-kiri/candidate.py::test_pair[ab-commerce] benchmarks/mercury-kiri/candidate.py::test_pair[ba-axum]'
   ```

   The warm-up is two pairs that are not measured: `python-semver`, and a small project that the driver writes. The
   first takes about 3 minutes, the second about 6 by an estimate from the records of other projects. A measured pair
   then costs its two analyses and a few seconds. A side has 65 minutes. The job has 150, and the driver stops at 135
   to leave its records. Each step of a pair is written at once in `<case>.log`.

   A side of `polar` has 120 minutes, about what a job has left for both after the warm-up: measure `polar` on the
   [AWS machine](#on-the-aws-machine), where no job ends, and in a list of its own.
3. Download each run in a folder of its own, `gh run download RUN --dir logs/RUN`. The artifact lasts 14 days.
4. Put the records together with the register of the 254 cases:

   ```sh
   python -B benchmarks/mercury-kiri/collect.py --register corpus-254.csv --out result logs
   ```

   The exit code is 0 when every case has a complete pair, 1 when some has not and 2 when nothing can be trusted:
   another register, or two records of one case and no choice.

| File | What it holds |
| --- | --- |
| `corpus.csv` | The register, with the columns of the candidate filled in |
| `timing.csv`, `coverage.csv`, `outcomes.csv` | The columns of the tables in this folder |
| `work.csv` | Who took the seconds of each side, whether both did [the same work](#the-same-work) and why not, whether to repeat the pair, and what its first side downloaded for the second |
| `totals.csv` | Sums, saving, medians and p95 of [each part of the time](#what-the-times-hold), for all the pairs, the comparable ones and those with the same work. Rows without a runner take all of them together |
| `differences.csv` | What one side alone has, with who states it |
| `summary.json` | The totals, each case without a complete pair and its cause, the reasons of the pairs left out, the logs that cannot be read and, under `attempts`, each record that no sum has: failed, repeated or rejected, with its cause and times |

[Step 9 on the same pairs](#step-9-on-the-same-pairs) compares the advisories of these records.

To measure one case again, start its ID alone. A case with two records needs the one that counts:
`--main axum=RUN/logs/test_pair_ba_axum_0/axum.log`, the end of its path. Taking the better one would be a selection.

`differences.csv` has one row per key of each kind. The `facts.*` kinds are views of the same data, so one package can
have a row in several of them: do not add them up. `elsewhere` names the lockfile, or the manifest of a native graph,
that still holds a lost package for the candidate. There only the declaration is lost: on `axum` that is true of 281 of
the 285 lost rows of `premap.packages`.

### The same work

**Example.** A shop keeps secret values in its `.env.example`, so Daodan withholds the file on both sides. The old
reader says so once, and each of the candidate's two readers says it again. `comparable` counts one against two and
leaves the shop out. The rows name the same file on both sides: the work was the same, and the shop's times count.

`comparable` stays the rule of the published table. It counts what each side declares, so it also lets in a pair where
a tool ran on one side alone, or at another release. `same_work` is 1 when no source is missing, the same tools ran at
the same releases, the same files could not be read, the same models and restores failed and the same roots have a
partial installation. A file that could not be read is one, whoever names it. The dependency readers are not among the
tools, because they are what the pair compares. A toolchain that was not available is a gap for each declaration that
names it, so the releases that ran are compared instead.

Without its `rows` files or the tools that ran, a record can show a difference and cannot exclude one: `work.csv` calls
it `not decidable from the counts`. So are 242 of the 254 historical pairs. The other 12 did different work: 11 miss a
source, and on `caprine` one side alone had a partial installation. Of the 38 historical pairs with different outcomes,
3 are out for that count alone, the candidate's two readers stating as many files each as the old one: `anything-llm`,
`linkwarden` and `fastapi-forge`. In new pairs of the three the files that could not be read are the same on both sides.

### What the times hold

**Example.** A shop's tools take 370 s on one side and 480 on the other, at the same releases, because the computer was
busy. Its readers saved 60 s, and the pair looks 50 s slower. `repeat` marks it: measure it again, in the other order.

| Part | What it is |
| --- | --- |
| `steps_1_4`, `step3`, `step4` | The clock of the pair, and the two steps that the pipeline's journal times. The rest is steps 1 and 2 |
| `readers` | The dependency readers: Renovate, or those of Mercury |
| `fast` | The sources that send no command to a container. The readers of Mercury that need none are here and in `readers` |
| `same_tools` | The tools that ended the same way on both sides, at the same releases. `repeat` marks a difference of more than 15%, however few the seconds are |
| `step9` | Gathering the input of the dependency check, outside the clock of the pair |

The sources of step 4 run one after the other. In the first 35 pairs the step added from 0.3 to 14.8 s of its own.
Not recorded: the peak memory of a container, the bytes it downloaded (Kiri's record has its time, its exit code and
its limits) and the time of the dependency check, which does not run here. Records made before `programs` was added
have no `fast`.

| What a side needs | First side | Second side |
| --- | --- | --- |
| The files that Daodan downloads once into its shared folder, and the images of its containers | Ready, unless this pair is the first of the session to need one | Ready |
| What a container installs: Renovate and TypeScript from npm, the languages and build tools of the project, its packages | Downloaded again | Downloaded again: nothing installed outlives its analysis |
| Kiri's engine, and the snapshot | Started and written inside the clock | Started and written inside the clock |
| The project's files in the memory of the computer | Not controlled | Not controlled, and the first side has just read them |

`first_downloaded` names what the first side put in the shared folder and the second found: the first one paid for it.
After the warm-up that is what a single kind of project needs, such as the JDK for the first one that uses it.

### On the AWS machine

[wsl.sh](wsl.sh) prepares Ubuntu under WSL 2 as root, in `/root/mercury-kiri`, and measures a list of pairs one at a
time. The list keeps a hidden `wsl.exe`, because
[an idle distribution stops](../../docs/reference/tool-playbook.md#the-tools-daodan-relies-on). From PowerShell, each line
in a call of its own:

```powershell
wsl -u root -e bash -c 'mkdir -p /root/mercury-kiri; curl -fsSLo /root/mercury-kiri/wsl.sh https://raw.githubusercontent.com/acaprino/daodan/COMMIT/benchmarks/mercury-kiri/wsl.sh'
wsl -u root -e bash /root/mercury-kiri/wsl.sh prepare COMMIT
wsl -u root -e bash -c 'echo ab-commerce ba-axum > /root/mercury-kiri/pairs.txt'
Start-Process -WindowStyle Hidden wsl.exe '-u root -e bash /root/mercury-kiri/wsl.sh run /root/mercury-kiri/pairs.txt'
wsl -u root -e bash /root/mercury-kiri/wsl.sh status
```

Ask for `status` more than a minute after the start: the list must still be at work. A second list, or a `prepare`
while a list is at work, ends with code 3 and changes nothing. Start the same list again after a stop, a restart or a
failure. Pairs with a complete record are skipped, and the record of a pair measured again keeps what the earlier
attempt said. `stop` ends the list and the side at work. The records are in `/root/mercury-kiri/out`, in a folder named
by the first 12 digits of the candidate's commit: another candidate is measured from the start.

### What a record holds

**Example.** A shop's analysis stops because no engine answers, and the error names the shop's computer. The record
says `find_modules: error hash:00e7a8e3b659f107: no engine answers …`: the words that Daodan's own code has, and a
digest and an ellipsis for the rest.

| Field | What it says |
| --- | --- |
| `state`, `phase`, `cause` | `complete`, `incomplete`, `not_started`, or `running` with the phase where it was cut. The first cause |
| `class`, `reasons` | `comparable` and `different_outcomes` by the rule of the published subset. `source_missing`: a source of either side failed, was unavailable or did not run, or a dependency reader or the recogniser has no result. `invalid`: the two sides did not read the same files, or are not the pinned versions. The collector rejects it |
| `pins`, `verified`, `driver` | The two revisions expected and found, and the commit of the driver |
| `runner`, `warm_up` | Machine, image, CPUs, memory, Python and its packages. How each pair of the warm-up ended, and its seconds |
| `arms.a`, `arms.b` | For each side: state and cause, start, monotonic start and end, seconds, steps, inventory digest (it covers the folder's path, so it compares the two sides of a pair and never two machines), files and exclusions, shared programs present before it, network answers with the host as a hash |
| `sources`, `causes`, `programs`, `containers` of a side | The state and the seconds of each source, with the cause where it has no result. What Daodan says of each major error. The release of each source that sent commands to a container, and its tools. What each container installed or missed, and its phases |
| `before`, `after`, `totals`, `changes` | The historical outline, counts and keys that only one side has |
| `traced` | The rows of `stack.json`, `premap.json`, `modules.json` and `technologies.json` by key: lost, added, left without a source, or stated by another source. The files and the members of a module are a number and a digest |
| `earlier` | The records of the attempts before this one, on a machine that keeps its folder |

Every cause is written like the one of the example. What the driver itself refuses, such as another commit, it says in
full. Names, versions and paths stay as the project writes them, except an address or a long text, which becomes a
digest. The corpus is public: a private project has no place here.

Beside it, `<case>.rows-a.log` and `<case>.rows-b.log` hold every row of a finished side with its sources.
`<case>.step9-a.log` and `<case>.step9-b.log` hold what [the dependency check](#step-9-on-the-same-pairs) reads of each
side, or `not_run` for one that did not get that far.

The first pairs of this driver, on 2 January 2027 with the package of `0a8287e4`, went from 139.922 to 87.646 s on
`commerce`, from 98.943 to 58.863 s on `axum` and from 689.711 to 610.022 s on `hoppscotch` on GitHub Windows, and from
167.339 to 119.880 s on `commerce` and from 147.270 to 86.500 s on `axum` on the AWS machine. The rows of `commerce`
and `axum` were the same on the two machines. They check the driver and are not the comparison of a release.

## Step 9 on the same pairs

**Example.** A shop pins `affected 2.1.0` in `kiosk/pnpm-lock.yaml`, and an advisory covers every release before
2.5.0. The old revision does not read that file and says that the request `^2.0.0` may be affected. The candidate
reads it and shows the advisory. The possible advisory is gone and nothing was lost: the locked release answers it.

[step9_pairs.py](step9_pairs.py) takes what [step 9](../../docs/architecture/services/security.md) reads of each side
and gives it to the step 9 of both revisions, with one frozen catalogue of advisories. It collects, installs and
resolves nothing again:

```sh
python -B benchmarks/mercury-kiri/step9_pairs.py --a CHECKOUT_35 --b CHECKOUT_CANDIDATE \
  --catalogue advisories.sqlite3 --register result/corpus.csv --out result/step9 logs
```

| Level | First side | Second side | A difference comes from |
| --- | --- | --- | --- |
| `engine` | The record of `.35`, read by its step 9 | The same record, read by the candidate's | Step 9 |
| `collection` | The record of `.35`, read by the candidate's step 9 | The candidate's record, read by the same | Steps 1 to 4 |
| `product` | The record of `.35`, read by its step 9 | The candidate's record, read by its own | Both. It is what a person sees |

`pairs.csv` has the counts of each level and the seconds of step 9 alone. `changes.csv` has one row for each change of
the product, with the package, release or request, files, scope, severity, fixed release and level. `register.csv` is
the register with the digest of the catalogue and the outcome of each case. The exit code is 0 only when every pair was
compared, no change is a doubt and each case of the register has its logs. The command names the cases that fall short.

A change is a doubt in these cases:

- an advisory, or a release asked about, is lost;
- an advisory stays, but one of its files no longer has it, or its severity, fixed release or records change;
- a possible advisory is lost, and no release answers its request in the same file;
- a release that has ended, or that a newer one replaces, is lost from one of its files;
- a package that the first side takes from another source is compared with the public advisories.

A doubt is not yet a defect. The published range and the release that the project selects say which side is right. In
the pairs measured on trial builds on 2 January 2027, each doubt had one of three causes:

- a rule of `overrides` about a package that the lockfile does not install, or replaces with another one. `.35` took the
  rule for a request;
- a request in a cookiecutter template, a file that the candidate [reports as unreadable](#python-requirements);
- the Node that a Feature of a dev container installs, no longer given to that file. It was a true loss, now
  [read again](#names-and-toolchains-by-rule).

**Example.** The shop's `overrides` ask for `paint` 2, and no package of its lockfile uses `paint`. `.35` showed the
advisories of `paint` 2 as possible. The candidate shows none, because npm installs no `paint`.

Zero doubts do not prove where a gained package comes from. When neither side knows that it is private, nothing
contradicts the second. In a project that names a registry of its own, look at each gained package.

**Example.** The shop's `pnpm-workspace.yaml` gives `@shop` the company's registry, in a form that neither side reads.
`.35` knows only the request for `@shop/badge`. The candidate finds 2.1.0 in the lockfile, takes it for the public
package and shows an alert. The exit code is 0.

[catalogue.json](catalogue.json) identifies the edition: the date, count, licences and digest of the rows of each
source. The command refuses any other one and answers at its date, so a pair repeated a week later gives the same rows.
Keep the SQLite file with the logs: the public sources change every day and cannot give it back.

On 2 January 2027 the three pairs of GitHub Actions compared `.35` with
[0a8287e4](https://github.com/acaprino/daodan/commit/0a8287e48e8c679ad12c4c26e15b9e85ef3a1034) (`.43`). `commerce` and `axum`
gave the same rows on AWS. The pairs of the delivered candidate are still to run.

| Case | Releases asked about | Advisories | Their records, before aliases are joined | Possible | Undecided | Doubts |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `commerce` | 73 → 120 | 21 → 21 | 21 → 21 | 0 → 0 | 2 → 2 | 0 |
| `axum` | 219 → 234 | 5 → 5 | 5 → 5 | 0 → 0 | 33 → 19 | 0 |
| `hoppscotch` | 3,955 → 4,227 | 374 → 376 | 457 → 459 | 73 → 39 | 190 → 75 | 0 |

No release asked about and no advisory was lost, and the gain is all at the `collection` level. The two advisories
gained are on `picomatch 4.0.3`, pinned by the `pnpm-lock.yaml` of `tauri-plugin-appload`, which `.35` did not read.
Both cover 4.0.0 up to 4.0.4, excluded.

Go, Maven, NuGet and container images have no source of advisories, so their packages stay undecided on both sides. No
advisory there means no check, not no risk.
