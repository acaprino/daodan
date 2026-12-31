# Mercury in Kiri · interim comparison

**38 of 254 projects, 31 December 2026 at 20:49 UTC.** Steps 1–4 took 28.1% less time
in these 38 pairs. All 38 were faster. **Declaration parity failed.** The measurements
cover the migration from [Daodan 22ec9e842](https://github.com/acaprino/daodan/tree/22ec9e842f4d2cc70a8eaa97b824e7ce779dd5fb)
(`1.27.6-daodan.35` with Renovate 44.239.1) to
[Daodan c13de38e5](https://github.com/acaprino/daodan/tree/c13de38e55565b183f27598d615e9c4711e316aa)
(`1.27.6-daodan.37` with Mercury). Later packages, including `.39`, need their own measurements.

## Time

| Elapsed seconds | Before | Mercury |
| --- | ---: | ---: |
| Steps 1–4, total | 9,127.626 | 6,559.020 |
| Step 3, recognize stack | 68.891 | 68.885 |
| Step 4, find modules | 8,571.106 | 6,003.392 |
| Steps 1–4, median per project | 244.315 | 159.775 |
| Steps 1–4, nearest-rank p95 | 418.082 | 364.606 |

The total saving was 42 min 49 s. The step 4 saving includes the cost of setting up
the old external reader inside Kiri. Timing includes network waits and tool setup.
Each pair ran once. The first nine cases were selected for variety, followed by a
shuffled order. Project size, caches and network conditions can move the totals.
This checkpoint cannot predict the final percentage or the cost of a full security scan.

[Timing by project and source commit](timing.csv) records seconds in execution order.
Use `1 − sum(mercury_s) / sum(old_s)` for the overall reduction. On the 31 pairs with
`comparable=1`, times went from 6,770.118 to 4,624.143 s (31.7% less). This filter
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
| Ecosystem and package name | 3,904 | 2,872 | 1,033 | 1 |
| Name, ecosystem, requested version and file | 6,208 | 4,694 | 1,538 | 24 |
| Resolved libraries per unit, version and file | 17,905 | 17,902 | 3 | 0 |
| npm lock selections by location | 7,328 | 7,328 | 0 | 0 |
| Installed npm entries by root and location | 18,828 | 20,205 | 0 | 1,377 |
| Build and virtual modules | 415 | 415 | 0 | 0 |
| Tool, version and file | 340 | 309 | 32 | 1 |
| Test / start / build commands | 119 / 213 / 162 | 119 / 213 / 162 | 0 | 0 |

[Coverage by project](coverage.csv) reports set differences within each case.
[Identities by ecosystem](identities.csv) lists the nonzero identity differences.
The same fact can contribute to several views. A missing key requires review because the
old reader also produced runner labels, duplicate aliases and OS packages labelled as images.

### Findings to reproduce

- **Go.** Of 687 missing Go identities, 686 match a `require` name and version marked
  `// indirect` in the pinned `go.mod` files across seven projects. The remaining name
  is a local `replace` path in Navidrome. Compare the [Go reader](https://github.com/acaprino/daodan/blob/c13de38e55565b183f27598d615e9c4711e316aa/daodan/core/premap/go.py#L173)
  with [k9s](https://github.com/derailed/k9s/blob/a54dd89573168e82e0746048ffbce06221941f49/go.mod).
- **Node.** The three missing resolved rows involve two npm overrides.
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
- **File discovery.** Mercury includes three extra Quadlet files in `lldap`.
  Repeating both inventory reads reproduced the difference on identical inputs.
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
