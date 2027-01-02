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
unsupported locks and unresolved dependencies. Equivalent failures may still exist, and a pair in the subset can
still have run a tool at another release: [the same work](#the-same-work) is a narrower question.
[Gap counts](gaps.csv) include partial results and routine limitations on both sides.
[What each pair failed on](outcomes.csv) has one row for each source without a result, major error and partial Node
installation, with the count on both sides. [The rule](kiri_evidence.py) applied to it gives the published subset
again: 205 comparable pairs, 38 with different outcomes and 11 with a missing source
(`python -B -m pytest benchmarks/mercury-kiri/test_kiri_evidence.py -q`).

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
  remain in the corresponding locks. Two overrides illustrate the problem.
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

On 2 January 2027, Mercury `1.27.6-daodan.43` on Daodan base `38fd3703c` and Node 22.23.4
read 109 rules from 14 pairs of manifests and npm v3 lockfiles. All 22,062 lock selections
matched `.42` by location, name and version. The [82 historical associations](npm-overrides.csv)
use the original unit identifiers with a reduced graph built from the file pairs.

| Result | Rows | Evidence |
| --- | ---: | --- |
| Matched | 62 | Same unit, lockfile, package and version |
| Other unit | 17 | The replay excludes a second attribution to Python (13), Ruby (2), Maven (1) or Cargo (1) based on a shared directory |
| Different version | 2 | In `bruno`, the qualifying copies were `brace-expansion` 5.0.12 and `minimatch` 3.1.5. The old rows used 2.1.7 and 5.1.9 respectively |
| Unconfirmed | 1 | In `owncast`, Yarn requests `babel-preset-current-node-syntax` 1.1.1 through `resolutions`. The npm lock contains 1.2.0 |

Two separate pnpm checks preserved all selectors and targets in the workspace files of
`react-email` (8) and `umami` (31). These checks establish neither actual installation nor
the graph Kiri would build. No project ran and no timing was repeated.

To repeat the attribution check, take the revisions in [timing.csv](timing.csv). For every
distinct case and lock path in [npm-overrides.csv](npm-overrides.csv), copy the lock to
`INPUTS/npm/<case>/<lockfile>` and put its
sibling `package.json` beside it. For each pnpm case put `package.json`, `pnpm-workspace.yaml`
and `pnpm-lock.yaml` in `INPUTS/pnpm/<case>/`. Run the [replay](node_overrides.py) from the
repository root with the packaged reader available.

```sh
PYTHONPATH=. python -B benchmarks/mercury-kiri/node_overrides.py INPUTS
```

The replay checks a SHA-256 digest from the `.42` inventory. To reproduce it, collect
`[path, location, name, version]` for every node of `npmLocks` in the 14 pairs, with
paths relative to `INPUTS/npm`. Sort the rows lexicographically and hash the UTF-8 bytes
of Python's `json.dumps(rows, separators=(",", ":"))`.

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

[The driver](capture.py) checks out the two pinned Daodan revisions, warms both
on `python-semver`, then times each full discovery with a fresh snapshot. Each
case uses one source checkout and the packaged Kiri engine under WSL 2. The
workflow's `logs` artifact contains a JSON record named `<case>.log` for each
completed pair. [The comparison](kiri_evidence.py) records timings, counts, source
errors, coverage differences and network decisions with hashed host names.
Check the case commit, order, both pins and the reader states before adding a
row to the report. Keep machine-specific evidence separate even for identical commits.

## Compare a reviewed candidate with .35

**Example.** A shop is analyzed with the old revision and with the next release. The old one finishes, and the
candidate does not end within 65 minutes. The shop's record keeps the old side with its facts, and says
`b timeout: not ended within 3900 s`. The shop stays among the 254 cases as one that is not complete.

[capture.py](capture.py) stays the record of the published comparison: its two revisions are fixed, and running it
from another branch measures the same `.35` and `.37`. [candidate.py](candidate.py) compares the same reference with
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
time. WSL shuts an idle distribution down
[after 15 seconds](https://learn.microsoft.com/windows/wsl/wsl-config#general-wsl-settings), and
[a service does not keep it alive](https://devblogs.microsoft.com/commandline/systemd-support-is-now-available-in-wsl/),
so the list keeps a hidden `wsl.exe`. From PowerShell, each line in a call of its own:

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
`<case>.step9-a.log` and `<case>.step9-b.log` hold what the dependency check reads of each side, or `not_run` for one
that did not get that far.

The first pairs of this driver, on 2 January 2027 with the package of `0a8287e4`, went from 139.922 to 87.646 s on
`commerce`, from 98.943 to 58.863 s on `axum` and from 689.711 to 610.022 s on `hoppscotch` on GitHub Windows, and from
167.339 to 119.880 s on `commerce` and from 147.270 to 86.500 s on `axum` on the AWS machine. The rows of `commerce`
and `axum` were the same on the two machines. They check the driver and are not the comparison of a release.
