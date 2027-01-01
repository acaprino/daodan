# Mercury in Kiri · interim comparison

**148 of 254 projects, 1 January 2027 at 13:55 UTC.** Steps 1–4 took 27.5% less time
across these pairs. Mercury was faster in 147 cases. **Declaration parity failed.** The measurements
cover the migration from [Daodan 22ec9e842](https://github.com/acaprino/daodan/tree/22ec9e842f4d2cc70a8eaa97b824e7ce779dd5fb)
(`1.27.6-daodan.35` with Renovate 44.239.1) to
[Daodan c13de38e5](https://github.com/acaprino/daodan/tree/c13de38e55565b183f27598d615e9c4711e316aa)
(`1.27.6-daodan.37` with Mercury). The [separate Rust check](#cargo-minimum-and-workspace-discovery) uses `.40` and is excluded from these totals.

## Time

| Elapsed seconds | Before | Mercury |
| --- | ---: | ---: |
| Steps 1–4, total | 42,645.451 | 30,917.608 |
| Step 3, recognize stack | 345.900 | 360.369 |
| Step 4, find modules | 39,366.769 | 27,601.435 |
| Steps 1–4, median per project | 257.466 | 173.142 |
| Steps 1–4, nearest-rank p95 | 768.586 | 684.005 |

The total saving was 3 h 15 min 28 s. Only `owncast` was slower (943.940 to 979.339 s).
The step 4 saving includes the cost of setting up
the old external reader inside Kiri. Timing includes network waits and tool setup.
Each pair ran once. The first nine cases were selected for variety, followed by a
shuffled order. Project size, caches and network conditions can move the totals.
This checkpoint cannot predict the final percentage or the cost of a full security scan.

[Timing by project and source commit](timing.csv) records seconds in execution order.
Use `1 − sum(mercury_s) / sum(old_s)` for the overall reduction. On the 118 pairs with
`comparable=1`, times went from 30,851.967 to 21,389.076 s (30.7% less). This filter
requires a completed old reader, no failed, unavailable or unrun sources, matching
counts of major errors per source and the same roots with partial Node installations.
Major errors cover models, restores, toolchain availability, unreadable manifests,
unsupported locks and unresolved dependencies. Equivalent failures may still exist.
[Gap counts](gaps.csv) include partial results and routine limitations on both sides.

## Coverage

**Example.** A shop pins a transitive package through an override. The lock still
selects the same version after migration. If the override disappears, a unit can lose
the link to that version even though installation succeeds.

| Distinct facts summed across projects | Before | Mercury | Only before | Only Mercury |
| --- | ---: | ---: | ---: | ---: |
| Ecosystem and package name | 16,531 | 13,274 | 3,268 | 11 |
| Name, ecosystem, requested version and file | 24,681 | 19,802 | 5,057 | 178 |
| Resolved libraries per unit, version and file | 59,036 | 56,680 | 2,356 | 0 |
| npm lock selections by location | 39,825 | 39,825 | 0 | 0 |
| Installed npm entries by root and location | 94,576 | 95,953 | 0 | 1,377 |
| Build and virtual modules | 1,716 | 1,715 | 1 | 0 |
| Tool, version and file | 1,377 | 1,336 | 62 | 21 |
| Test / start / build commands | 395 / 793 / 544 | 394 / 792 / 543 | 1 / 1 / 1 | 0 / 0 / 0 |

[Coverage by project](coverage.csv) reports set differences within each case.
[Identities by ecosystem](identities.csv) lists the nonzero identity differences.
The same fact can contribute to several views. A missing key requires review because the
old reader also produced runner labels, duplicate aliases and OS packages labelled as images.

### Findings to reproduce

- **Rust.** All 2,281 missing Cargo library associations, the missing module and
  the three missing commands belong to `hoppscotch`. The [targeted check](#cargo-minimum-and-workspace-discovery)
  recovered them. The original measurements above stay unchanged.
- **Go.** Of 1,674 missing Go identities, 1,670 match a `require` name and version marked
  `// indirect` in the pinned `go.mod` files across 22 projects. Count each name once per
  project. Keep local `replace` paths separate. Compare the [Go reader](https://github.com/acaprino/daodan/blob/c13de38e55565b183f27598d615e9c4711e316aa/daodan/core/premap/go.py#L173)
  with [k9s](https://github.com/derailed/k9s/blob/a54dd89573168e82e0746048ffbce06221941f49/go.mod).
- **Node.** The remaining 75 missing associations are npm packages. Each name and
  version is still present in the same lockfile. Two overrides illustrate the problem.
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
  Three non-Linux workflows in `fluent-m3u8` lose the declaration of Python 3.11.
- **File discovery.** Mercury adds three Quadlet files in `lldap`, `.scalafmt.conf` in
  `bootzooka`, `.fvmrc` in `localsend` and `WORKSPACE.bzlmod` in `re2`. Common files
  have matching hashes. The other 144 pairs have identical inventory digests.
  File discovery alone does not establish package extraction.

## Repeat a pair

Use the two pinned trees with their packaged analyzers, Python 3.13 and Kiri 0.3.2.
The runner was one AWS Windows Server 2025 VM with Ubuntu in WSL2, 4 vCPUs and
7.6 GiB of Linux memory. Run one analysis at a time. The engine and grammar cache
are shared. Use fresh snapshots and separate project state. The initial warm-up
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
counts, a fully cold cache and repeated warm runs remain outside this checkpoint.

## Cargo minimum and workspace discovery

**Example.** A shop has two independent Rust workspaces. One crate supports Rust 1.77.2,
the other uses edition 2024. Installing Cargo 1.77.2 for both prevents the second
workspace from reporting its build, test and start commands.

On 1 January 2027, the same AWS runner checked
[Hoppscotch 55908a76](https://github.com/hoppscotch/hoppscotch/tree/55908a76a1d0555c9bbb5d74244c14173df95b06)
with [Daodan 632806394](https://github.com/acaprino/daodan/tree/632806394ce03e086d53b36a192c69422def23ce)
and again with the [Rust selection change](https://github.com/acaprino/daodan/commit/a70bd82f35085caa830785f884207d0aecae10bd). Both runs used the identical
Mercury `1.27.6-daodan.40` archive and matching project inventories. The `.35` values
in [the comparison](cargo-minimum.csv) are from the original pair included in the 148 cases above.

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
