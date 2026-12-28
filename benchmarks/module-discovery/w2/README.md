# W2 module discovery

21 December 2026 · [PR 155](https://github.com/acaprino/daodan/pull/155) · [CI, calls and entries](../../minimum-product/w2.md)

## Full comparison after the fixes

Use [the 45 original observations](final.jsonl) at `a6e1af6b8` for the W2 verdict.
The earlier comparisons below explain the interventions. Each project counts once,
using its first complete map against the same W1 labels. All completed repeats agree
on units, file owners and links within each project.

| Measure | W1 | W2 |
| --- | ---: | ---: |
| Completed full runs | 43/45 | 44/45 |
| Unit precision | 261/353 | 311/398 |
| Unit recall | 261/321 | 311/321 |
| Link precision | 452/579 | 587/701 |
| Link recall | 452/763 | 587/763 |
| Correct file assignments | 18,281/21,798 | 21,450/21,802 |
| Successful readers | 155 | 157 |
| Reader selections avoided | 150 | 133 |

No matched unit or link was lost. Hono recovered the three previously lost units
and gained eight links. Polar now matches 81 of 83 units, up from 78 in W1. File accuracy,
precision and recall hold or improve in each case with a comparable denominator.
The [path comparison](readers.jsonl) counts 3,168 corrected assignments and no
correct assignment turning wrong among common paths. Six new paths join the file
denominator. Actual's three iOS files are still assigned to the enclosing module.
In Reflex, the README and export workflow leave the ownership count along with
the former virtual source tree. Neither belongs to the 13 apps. The inventory
retains them. The 352 remaining disagreements stay in the score.

Both spurious Python units disappear. In Kotaemon 15 files move from
`libs/ktem/ktem/pages` and in Polar 12 from `server/polar/organization_review/collectors`
to their expected owners. Two local uv links return in Kotaemon and one in Polar.
Four Maven memberships in Bank of Anthos and nine in Spring Boot Admin return,
with the corresponding 13 spurious memberships removed.

W1 saved only exceptional reader states. A [replay](https://modal.com/apps/alfio-caprino/main/ap-bvg4dOegv1WSIkNIZWU2Ut)
at `5c46b2bfe` with the same observation driver and a [Polar retry](https://modal.com/apps/alfio-caprino/main/ap-KMFf8yT1BQlepBHZwxzRl9)
reproduce the original 15 signatures. Of 690 reader/project pairs (46 × 15),
W2 selects 17 more. Two run in Bruno (requirements and uv-pip), 15 report
`not_needed`. No successful reader drops out. Both versions have four failures
(three in Nx Examples and uv-pip in Reflex) and one pending tsc in Polar. These
are reported separately from successful graph production.

The [first](https://modal.com/apps/alfio-caprino/main/ap-WR87Ic0WRqWilhQHAjrgma),
[second](https://modal.com/apps/alfio-caprino/main/ap-sNZXvqOiIOlb038Qx3aD0B)
and [third](https://modal.com/apps/alfio-caprino/main/ap-7kXxqOn1wAzBNd72pNsH0F)
batches used 14,490 VM seconds. The first Polar stream reset at 3,400 seconds.
The separate [retry](https://modal.com/apps/alfio-caprino/main/ap-tk03g1o6o0HgmimeXLXcxX)
also lost its stream at 3,151 seconds. It supplies no map and stays outside
the original 45 attempts. Both successful Polar runs have identical signatures.

Both waves used the W2 [case list](../cases.json) and [driver](../discovery.py) with
the corresponding checkout. The [historical launcher](https://github.com/acaprino/daodan/blob/c3f116eca/benchmarks/module-discovery/modal_discovery.py)
scheduled one W1 replay and three W2 runs with up to four workers. It retried only Polar,
keeping retries separate. Use the original run directories to compare these waves.

```sh
python -I -B benchmarks/module-discovery/compare_waves.py <w2>
python -I -B benchmarks/module-discovery/reader_comparison.py <w1> <w2> --readers 46 --w1-retry <retry1> --w2-retry <retry2>
```

## Earlier full scans

Compare [W1](../results/report.json) at `5c46b2bfe` with `2c0c841a6` using the same
[15 project revisions](../cases.json), reference files and matcher. No edits to labels.
For each project take the first run that produced a map. This weights projects equally
when a run is unavailable. Also compare the **union of misses** across all scored runs
to catch intermittent losses. An extra unit is a disagreement with the reference.
It can be a runnable service that the reference omits.

| Project | Expected units found | Extra units | Expected links found | Files with wrong owner | Readers ran | Skipped | Ran via declaration |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| actual | 3 → 17/18 | 1 → 1 | 1 → 31/31 | 2695 → 13 | 13 | 8 | 0 |
| bank-of-anthos | 10 → 11/14 | 1 → 1 | 0 → 4/4 | 63 → 53 | 12 | 8 | 0 |
| blueprint | 22 → 22/22 | 1 → 0 | 111 → 111/111 | 2 → 0 | 11 | 10 | 0 |
| bruno | 20 → 20/20 | 19 → 19 | 51 → 51/51 | 53 → 53 | 14 | 6 | 2 |
| full-stack-fastapi | 3 → 5/5 | 6 → 6 | 1 → 3/3 | 122 → 0 | 14 | 4 | 0 |
| hono | 19 → 16/20 | 0 → 0 | 8 → 8/18 | 0 → 30 | 9 | 10 | 0 |
| kotaemon | 3 → 3/3 | 2 → 1 | 2 → 4/4 | 21 → 6 | 9 | 10 | 0 |
| kuvasz | 6 → 6/8 | 23 → 23 | 4 → 4/13 | 77 → 77 | 14 | 3 | 0 |
| mall | 8 → 8/8 | 0 → 0 | 15 → 15/15 | 0 → 0 | 7 | 14 | 0 |
| nowinandroid | 38 → 38/38 | 9 → 9 | 36 → 36/171 | 0 → 0 | 5 | 14 | 0 |
| nx-examples | 2 → 19/19 | 0 → 0 | 0 → 43/46 | 201 → 0 | 10 | 10 | 0 |
| pdfsam | 23 → 23/23 | 0 → 0 | 85 → 85/85 | 0 → 0 | 6 | 14 | 0 |
| polar | 78 → 77/83 | 20 → 17 | 101 → 101/141 | 185 → 396 | 16 | 4 | 0 |
| reflex-llm-examples | 0 → 13/13 | 0 → 0 | 0 → 0/0 | 94 → 0 | 4 | 10 | 0 |
| spring-boot-admin | 26 → 26/27 | 10 → 10 | 37 → 46/70 | 4 → 4 | 14 | 8 | 0 |
| **First available map** | **261 → 304/321** | **92 → 87** | **452 → 542/763** | **3517 → 632** | **158** | **133** | **2** |

The denominator for files changed from 21,798 to 21,801. Detected links grew from 579
to 656. No duplicate units were scored. The average improvement cannot clear a per-project
non-regression requirement. In particular Hono and Polar lost previously matched units.

Across the three maps per project, 50 previously missed units and 90 links were
recovered. Seven previously matched units and zero links were lost.
The [45 observations](comparison.jsonl) cover all 15 projects. W1 provided 43 maps.
All three W2 signatures agree within each project for units, ownership and links.
Polar's second observation skipped tsc, so the reader states differ even with the same map.

The run used four concurrent sandboxes at most, four CPUs and 16 GiB each with a one-hour
limit. Two launcher interruptions split the 45 slots across three apps
(`ap-EAg6Jm9AmY7TWbxxJnsT79`, `ap-Xff8brmuUipbSvZXkR4KGd`, `ap-4ozBMw3LNtZ9jXBGIVUu0q`).
No slot was repeated. Four results were reduced from completed sandbox files and four
read from the original processes. VM timings are unavailable on those eight rows.
Use [compare_waves.py](../compare_waves.py) on a results directory with the original
`full/<case>-<run>.json` files to produce the compact records. The published file
keeps counts, signatures, changed matches, reader selections and network decision totals.
It omits raw diagnostics. A profile index is local to one project.

## Fast scans

These [45 fast scans](fast.jsonl) use the W1 project revisions and the W2 reader at
`5ee420301`. They run without a container or a native project model. Reproduce the
comparison with `python benchmarks/module-discovery/compare_waves.py --mode fast <directory>`.
Each project has three results in `fast/`. Select the first for counts and compare all
three for losses and repeatability. Two collection processes overlapped on Polar's last slot. The
first completed observation is included once. The additional read agrees on units,
ownership, links and reader states.

| Fast measure, one vote per project | W1 | W2 |
| --- | ---: | ---: |
| Expected units found out of 321 | 106 | 123 |
| Extra units | 6 | 4 |
| Expected links found out of 763 | 130 | 130 |
| Wrong file assignments | 16,869 / 21,798 | 16,754 / 21,802 |
| Pending model sources | 81 | 82 |

All three W2 signatures agree within every project. No expected unit or link
previously found is lost. Terraform contributes one unit in Bank of Anthos
and three in Polar. The Python examples in Reflex contribute 13. The ordinary
`setup.py` files in Kotaemon and Polar no longer each create an extra unit.

The file denominator also changes. Compared with the pinned W1 inventory, Actual
adds the Xcode project, Podfile and Podfile.lock. Bank of Anthos and Spring Boot
Admin each add Maven wrapper properties. Polar adds `flake.nix`. Reflex retains
all 96 inventoried files. Its README and export workflow are outside the 13 apps
and no longer counted as owned. The remaining 94 assignments agree. Four more
wrong assignments in Actual and Spring Boot Admin concern newly inventoried files.

The one additional pending source is `uv-pip` in Bruno. A pending source is a request
for a future model. The successful full run appears separately in the router counts.
Neither the fast totals nor a declaration replay can close the full comparison.

## Reader selection and dependencies (D04.3, D04.4)

W1 stored only exceptional source states. Historical counts of executed and skipped readers
are unavailable. Holding W2 registry IDs and sources fixed, tool-only selection plus universal
readers would keep 540 reader/project combinations and skip 150. W2 keeps 557 (450 universal,
90 tool, 17 declaration) and skips 133. Of the 557, 395 are unnecessary and four fail
(tsc, npm-installed and Nx in nx-examples, uv-pip in reflex-llm-examples).
Two of the 158 successful readers ran thanks to the declaration route, requirements and uv-pip
in Bruno. The other 156 have a universal or tool route. This comparison describes selection.
It cannot isolate the effect of running a different set of tools on a repository.

[Regression tests](../../../tests/test_w2_modules.py) exercise two different locked resolutions
of one npm package, incomplete versions, private origins and activation with missing tool IDs.
In Bruno (npm) the unit, edge and ownership signatures are unchanged. The perfect recall there
still leaves 18 collection fixtures, one Compose service and 53 disputed file assignments.
No new package registry, version comparator or security feed is required. Step 9 consumes
the existing npm identity and module-specific evidence. A private or missing release stays
uncertain even when the name is known.

## Workspace models (D04.5)

- Actual and nx-examples gain 31 units and 73 links together. The Nx source itself failed.
  Full Stack FastAPI gains two units and two links. Keep the manager selected by the project.
- Hono loses three previously recognised benchmark packages. pnpm omitted two and Corepack
  refused Yarn under the parent's pnpm declaration for the third. The JSR unit was already
  missing in W1.
- Polar adds three Terraform units and loses four Node units. The root group failed.
  The clients model omitted the Nuxt playground and the Better Auth example. The root
  `package.json` states only a manager and privacy. The CLI package has a public export
  but no separate lock. The example requests a workspace dependency without confirmed
  membership. Treat the three cases separately when reviewing the technical unit evidence.

For the seven lost matches, the files are still counted. The assignments below are
from the first full map, compared with the original labels.

| Project and package root | Files | Assigned to | Later reader |
| --- | ---: | --- | --- |
| Hono `benchmarks/fetch` | 7 | hono | Independent declaration |
| Hono `benchmarks/utils` | 3 | hono | Independent declaration |
| Hono `benchmarks/jsx` | 20 | hono | Independent declaration |
| Polar `clients/adapters/nuxt/playground` | 8 | @polar-sh/nuxt | Independent declaration |
| Polar `clients/adapters/better-auth/example` | 17 | @polar-sh/better-auth | Next app with start and build scripts. Workspace request remains unresolved. |
| Polar `sdk/cli-commands` | 134 | Virtual source tree | Generated CLI library with an exported entry. Missing manager model and independent lock. |
| Polar `.` | 91 | Virtual source tree | Review whether this manager declaration alone warrants a technical module. |

The full observations contain manager failures or omissions in Blueprint, Hono and Polar.
Only Polar combines the remaining unresolved cases. A lock establishes resolution evidence.
Its absence alone cannot disprove a library or executable. Look for an independent example
before broadening the fallback. Preserve the distinction between package identity and links.

### Reading saved workspace evidence after the scans

The later reader at `a5a31ffbe` reads pnpm's environment document separately when present.
Of 30 root locks inspected in the minimum-product sample, eight had multiple documents
(including Hono and Polar). All 30 could be read, three older files lacked an importer table.

[Receipts](workspaces.json) preserve the package paths with a manifest and failed groups
from the first full observations. Both receipts agree across all three runs. Reconstruct the pnpm path list from those packages.
Keep failed probes failed. Re-read clean checkouts at the recorded SHAs with
`python -I -B benchmarks/module-discovery/workspace_replay.py <projects> benchmarks/module-discovery/w2/workspaces.json`.
Each checkout is named after its case. Compare with the [saved output](workspace-replay.jsonl).

The reader preserves three independent Hono declarations (fetch, utils, jsx) and one in Polar
(Nuxt playground). Their original gaps remain. The 8 Hono and 36 Polar links match missing
reference dependencies by source package folder and target name, restricting both to the npm
family. Deno and pnpm share two Hono folders. The manager was never rerun. These 44 links
are reader results only. The full graph, file ownership and the three other Polar units remain
unverified on the changed code.

### Three full scans before the scope change

The [targeted Kiri rerun](https://modal.com/apps/alfio-caprino/main/ap-taXrhpUCKeV0kDWWwzbhDR)
at `d6a800ec4` used the same pins, one run each. Counts below compare the first
W2 observation with that rerun. They verify the replay in the full pipeline.

| Case | Expected units found | Expected links found | Files with wrong owner | VM seconds |
| --- | ---: | ---: | ---: | ---: |
| Blueprint | 22 → 22 | 111 → 111 | 0 → 0 | 216 |
| Hono | 16 → 19 | 8 → 16 | 30 → 0 | 142 |
| Polar | 77 → 78 | 101 → 137 | 396 → 388 | 463 |

Polar still lacks the repository root, the CLI library and an adapter example
previously detected in W1. Even with the same unit count as W1, file assignment
is worse there (185 wrong in W1). Check paths and owners again in the shared run.

### Local and recursive pnpm queries

Run the [same two queries](../manager_probe.py) from each selected folder of the
eight pinned projects. The [18 pairs](manager-probes.jsonl) cover two scopes.
A project lookup must include its own folder. A workspace lookup must preserve
the registered siblings. A reply is usable only if the command succeeded and the
returned paths are present in its JSON. Gaps remain separate from package identity.

| Folder | Recursive list | Local list |
| --- | --- | --- |
| Polar root | Exit 1, empty output | The root alone |
| React Native Obytes template root | Exit 0, no usable JSON paths | The root alone |
| GraphiQL and Dokploy workspace roots | 27 and 5 projects | One project each |
| GraphiQL Next.js example and Dokploy email package | The same 27 and 5, omitting the queried folder | The queried folder |
| Polar clients, Hono and Beekeeper Studio roots | 22, 9 and 3 projects | Same counts |
| Remaining nine checks | Each reports its own folder | Same result |

Both roots without a workspace definition in the first two rows need the local
query. A package manager pin applies below the root without making those packages
members. The recursive query is still necessary when the workspace is declared.
The [first four](https://modal.com/apps/alfio-caprino/main/ap-MR82dreK17Eli0nd4Cf8MX)
and [other four](https://modal.com/apps/alfio-caprino/main/ap-ffPaNGAIu5jC6xgefdJn5Z)
ran with Kiri. No network approvals were requested. Run both cohorts together with

```sh
modal run tests/modal_engine_pytest.py --command "python benchmarks/module-discovery/manager_probe.py probes.jsonl" --fetch probes.jsonl
```

[Reader controls](../../../tests/test_w2_modules.py) exercise a standalone root with
a nested workspace and unlisted packages with their own sources. A launch and build
can establish an application even if a workspace dependency is unresolved. A
declared public source must parse when present. The controls retain the manager
gap and reject a template with an invalid entry, a test-only script and a parent
whose child owns all the code. [Scope decision](../../../docs/adr/2026-12-21-query-node-projects-at-their-declared-workspace-scope.md).

The [recorded fixture](../../../tests/fixtures/premap/outputs/local_deps.json) uses
the [Kiri recorder](../../../tests/fixtures/premap/outputs/record.py) for all five Node
commands. In that run Yarn Classic found no workspace. Its failure is retained.

## Earlier fixes and reference review (D04.7, D04.8)

Use the [module definition](../../../docs/concepts/modules.md) and [cause IDs](../results/causes.md).
For the reference-intake review, check the following source evidence independently of the scores.
Keep the reference untouched until that review. The functional view belongs with workflows,
cards and semantic analysis. A one-to-one match with a technical module counts only once here.

| Cause | Full comparison | Evidence to examine |
| --- | --- | --- |
| C01 | 56 extra services → 56 | In Actual, Bruno, Full Stack FastAPI, Kuvasz, Polar and Spring Boot Admin verify independently runnable Compose services, including those using external images. |
| C03 | 24 extra fixtures and templates → 21 | Review Blueprint (1 → 0), Bruno (18 → 18), Kotaemon (1 → 1) and Polar (4 → 2) for independent use or a model-accepted target. Preserve all code and links, including vendored code. |
| C05 | 14 missed Python units → 1 | The 13 Reflex examples have Python sources. Kuvasz docs has a requirements list. Check the latter for a usable target before calling it a module. |
| C06 | 4 missed Terraform units → 0 | Bank of Anthos (1) and Polar (3) have standalone configurations. Retain the labels. |
| C22 | 6 misses → 6 | Verify the CocoaPods target in Actual, Helm distribution in Kuvasz and Docker build targets in Bank of Anthos (3) and Polar (1). The reader lacks direct coverage for these six. |
| C04 | 2 spurious setup units → 0 | Removing the false setup units corrects 15 file assignments in Kotaemon and 12 in Polar. |
| C08 | 13 missing Maven memberships → 0 | Four recovered in Bank of Anthos, nine in Spring Boot Admin. |
| C16 | 3 missing uv links → 1 | Both Kotaemon links recovered. Polar now reports an unresolved dependency from polar-sdk-e2e. The SDK and its generator template have the same package name. Do not select one by name alone. |

### Python path ambiguity

Polar's `sdk/e2e/pyproject.toml` explicitly names `../python` for polar-sdk.
The dependency reaches the graph as a name and has two local candidates.
The [predeclared check](../README.md#independent-python-package-check) covers 75 distinct
reference revisions. Of these, 16 have Python manifests (32 parsed, zero skipped).
Only Elia and Polar declare a uv path. Only Polar has a colliding target name.
This first sample did not meet the study's [historical two-case threshold](../README.md#decision-rule).

The [audit](uv.jsonl) is reproducible with
`python benchmarks/module-discovery/uv_paths.py <directory-of-checkouts>` at the listed
commits. This reads tracked TOML blobs. It cannot certify installation or runtime resolution.

### Local Python targets

The [additional sample](uv-transfer.jsonl) extends the same rule to the 38 remaining
Python-labelled pins from the minimum-product inventory and to 20 public projects
outside that sample. The external revisions were fixed before reading their TOML.
Count all 58, including projects with no uv path. Of 705 parsed manifests, five
projects contributed 1,147 paths. Two template files were unparseable, one each in
FastAPI Forge and AutoGen. The only additional collision was in Dagster.

Use the [audit function](../uv_paths.py) on a Git repository at each recorded
commit. For each of the two collisions, check the frozen tree and export in Kiri
using [the caller's lock and the three original manifests](../../../tests/test_uv_local_paths.py).
Combine the answers with the module and Python build readers, which also know
about the package outside this lock. The test requires both candidates to be
present and checks the exact endpoint. A wrong link fails even when the expected
link is present.

| Project | Caller | Required endpoint | Other package of the same name |
| --- | --- | --- | --- |
| Polar | `sdk/e2e` | `sdk/python` | `sdk/generator/python/template` |
| Dagster | `ty/airflow` | `python_modules/libraries/dagster-airlift/kitchen-sink` | `examples/experimental/dagster-airlift/examples/kitchen-sink` |

Both [original observations](uv-before.jsonl) have the dependency in the uv tree.
Neither has the expected link in the combined graph
([Modal](https://modal.com/apps/alfio-caprino/main/ap-s6s3YOWBBQnYno2r17wVQH)).
The [corrected observations](uv-after.jsonl) have both links, keep Dagster's
unrelated link and select neither namesake
([Modal](https://modal.com/apps/alfio-caprino/main/ap-oWEG5tQXSmvnhfIYtz04aH)).
There were no network decisions in these Kiri runs. These are isolated comparisons.
The 15-project map remains a separate measurement.

New runs of the [local path tests](../../../tests/test_uv_local_paths.py) require
[GitHub Actions with Kiri](../../../docs/development.md#real-proofs).

[Reader controls](../../../tests/test_module_discovery_readers.py) also cover a missing
tree and multiple exported directories in one lock. A [mismatched name and path](../../../tests/test_w2_modules.py)
must leave the edge open. See the [decision](../../../docs/adr/2026-12-21-keep-the-resolved-directory-on-local-dependencies.md).

## Technical parents

The [membership comparison](parents.jsonl) uses the [same 45 observations](comparison.jsonl)
at `2c0c841a6`. Run `python -I -B benchmarks/module-discovery/parents.py <results>` on
the original results directory. Each row keeps the shared observation once when all
three repetitions agree. Matching uses the same units and relations as the full score.

All 198 expected direct memberships were present across 15 projects, counting each
project once. The result was stable over three repetitions. Only Spring Boot Admin
has a reference member that is itself a parent. The root registers the samples
aggregator, which registers nine children. The [controlled case](../../../tests/test_w2_modules.py)
also checks that removing the registrations preserves each package's file ownership.

There are **91 additional memberships**. The Polar reference labels 80 Terraform
relationships and one uv path as dependencies. Ten further memberships involve
unmatched units (one in Bank of Anthos, nine in Now in Android). These differences
remain visible. See [C07](../results/causes.md#c07) for Terraform's dual treatment.

In Polar the 21 expected memberships belong to `clients`. The top-level Nix shell
and Solo configuration describe a development environment and process orchestration.
The [pnpm lock](https://github.com/polarsource/polar/blob/ee8e1c01492eeeb6bd773d35a51a01ed53e613dc/pnpm-lock.yaml#L165-L167)
has an empty project importer at `.` and the manager probe failed. That result cannot
establish which packages belong directly to the repository root. Its technical role
and its membership links require separate evidence.

## Guard against overfitting

Follow the [predeclared method](../README.md#transfer-check-outside-the-w2-sample).
All projects below are outside the 15-case comparison. The first four exposed a fault.
Vite and Vitest had colliding names. With `0e0305522` a single collision invalidated the
entire model. Multiple project paths with the same package name also occur in the initial
corpus. The revised reader keeps distinct paths and blocks ambiguous name-based links.
The second reading of these four projects is regression evidence.

| Cohort | Projects | Supported direct workspace requests | Gaps |
| --- | --- | --- | --- |
| [First reading](transfer-first.jsonl) | Vue core and Astro, Vite and Vitest unavailable | 1,149 verified, 94 unavailable | Two rejected models |
| [After repair](transfer-replay.jsonl) | Same four | 1,243/1,243 | 19 |
| [New after freeze](transfer-new.jsonl) | SvelteKit, UnoCSS, TanStack Query | 92/92 + 204/204 + 101/101 | 2 in SvelteKit |

In the last cohort another 475 resolved local links had a different request form. No
returned link lacked supporting evidence. Removing importer resolutions returned zero
links. This measures the pnpm link reader conditional on supplied candidate paths. It
does not measure membership discovery, all managers, runtime behaviour or arbitrary
technology detection. The sample is small and deliberately contains pnpm workspaces.

To reproduce the last two rows, use [transfer.py](../transfer.py) at `a5a31ffbe`.
For each entry in `PINS`, initialise a bare repository at `<objects>/<owner>` and fetch
the listed commit with `git -C <objects>/<owner> fetch --depth 1 https://github.com/<owner>/<repo>.git <sha>`.
Run `python -I -B benchmarks/module-discovery/transfer.py <objects>` in Daodan's environment.
The first row uses the same four original pins with the reader from `0e0305522`.

## Candidate full comparison at `fa44b825f` on 24 December 2026 (`D28.6`)

[Modal run](https://modal.com/apps/alfio-caprino/main/ap-6YvaKCLZkVIj3srHNz0mUQ) · [15 project records](candidate-final.jsonl) · `8,130` VM seconds (`7,546.9` s inside the 45 passes)

Measured under `DR-D25` against the 24 December `examples/<case>/graph.json` references on all 15 pinned commits (`3` full repeats each, `--parallel 4`):

| Measure | W2 (`a6e1af6b8`, W1 refs) | Candidate (`fa44b825f`, 24 Dec refs) |
| --- | ---: | ---: |
| Completed full runs | 44 / 45 | **45 / 45** (`3/3` on Polar in `360 s`, `402 s`, `513 s`) |
| Projects identical across all 3 runs | 14 / 15 | **15 / 15** |
| Unit precision | 311 / 398 | **317 / 397** (`0` duplicates, `80` extra) |
| Unit recall | 311 / 321 | **317 / 329** |
| Link precision | 587 / 701 | **587 / 700** |
| Link recall | 587 / 763 | **587 / 786** (`+20` expected Maven `<parent>` edges in `pdfsam`, `C09`) |
| Correct file assignments | 21,450 / 21,802 (`352` wrong) | **21,512 / 21,825** (`313` wrong) |
| Structured gaps with a cause (`DR-D26`) | — | **`257 / 257` `module_gaps` and `481 / 481` `premap.gaps`** on the 15 first maps (`2,214 / 2,214` across all 45 runs) |

Fourteen projects preserved every previously matched unit and link. Kuvasz went from
6/8 to 7/8 units and from 77 to 25 wrong file owners. Bruno, Bank of Anthos and Kotaemon
reflect the 23 December reference updates.

**Regression R-0017.** Actual fell from 17/18 to 15/18 units and from 31/31 to 30/31 links.
Wrong file assignments rose from 13 to 35. With JDK 27 selected by `mise` at `2987079d2`,
Gradle rejected class file version 71 for `packages/mobile-client/android`.
The same issue affected JavaPoet and Klaxon on the [call panel](../../minimum-product/w4-calls.md).

**Targeted recheck, 25 December.** [Actual at `7644a8117`](candidate-recheck-2026-12-25-actual.json)
returned to 17/18 units, 31/31 links and 13 wrong file assignments in all three repetitions.
The other 14 projects retain their 24 December results.
