# Module discovery against the reference corpus

[W2 results and independent pnpm check](w2/README.md) · [Commands, calls and entries](../minimum-product/w2.md)

**Historical comparison.** The 20–21 December 2026 runs used a two-project threshold for
investigating detector changes. Since 26 December [the project rules](../../AGENTS.md) allow
one case to establish a general mechanism with evidence from the tool or its contract and
positive and negative tests. The original thresholds below explain the decisions made then.

## Question

How reliably does Step 4 (`find_modules`) find the build units of a real project, give each file to the unit that
owns it and state the internal dependencies the build files declare, and does it give the same answer every time?

| Name | Question |
| --- | --- |
| Units | Which expected build units does Step 4 find, which does it miss or state twice, and which of its units does the reference not have? |
| Files | Which files does it give to a unit other than the one whose folder holds them most specifically? |
| Internal dependencies | Which workspace memberships and dependencies declared in build files are missing, extra or of the other relation? |
| Repeatability | Do three runs at the same commits give the same units, the same owner for every file and the same edges? |
| Before the container | What does the map hold when it opens, from the readers alone (the fast scan)? |

## Component

Step 4 as the pipeline runs it (`FindModules` in `daodan/core/pipeline/__init__.py`): the pre-map's sources
(`daodan/core/premap/`), the container runner (`daodan/core/container_runner.py`), and the module graph
(`daodan/core/modules.py`, `module_derive.py`, `build_units.py`). See
[Step 4](../../docs/architecture/steps/04-find-modules.md) and [Modules](../../docs/concepts/modules.md). This
benchmark changes none of it: it calls `snapshot.read_project` and `pipeline.run(..., stop="find_modules")` and reads
`modules.json` and `premap.json`.

## Method

### Technical modules as parents

Use the existing W2 maps and matcher. For each of the 15 projects compare the direct
workspace memberships with the pinned reference. A nested parent is a module that
occurs as both a child and a parent in those memberships. Require both links to be
present in the same map. Report any missing link, extra membership and disagreement
between repetitions. Keep dependencies and path nesting out of this count. Include a
test where an independently usable package is also a parent. Change the detector only
for a defect reproduced on at least two projects. A failed model leaves membership open.

### W2 decision rule for independent Node packages

Score the 15 pinned projects and all three repetitions with the original matcher. Keep every live
result, including failures. Separately replay saved membership evidence on the same pins when the
reader changes. The replay counts only recovered declarations and links. It cannot certify another
tool run. For pnpm, also inspect all root locks labelled by the minimum-product sample and report
the number of single and multi-document files read.

An unlisted package needs its own dependencies and JavaScript or TypeScript source within its own
package boundary. If the manager failed, require an independent lock and a declared script or export
as well. Never upgrade these declarations to membership or resolved links. The first replay excluded
workspace roots and explicit workspace requests from this fallback. Check at least two projects and the negative
controls of an empty package, a nested child supplying all code and a failed workspace.

For the [scope comparison](w2/README.md#local-and-recursive-pnpm-queries), require
the local pnpm query to return exactly its own directory outside a declared workspace.
Inside a workspace keep the recursive query so it can establish membership. Keep roots
with a workspace definition out of the fallback. An unlisted app with a workspace
request also needs a recognised start and a non-empty build script. If a public source
entry is present, require a parseable entry. Keep the manager's gaps in all cases.

### Transfer check outside the W2 sample

Freeze the workspace reader at `0e0305522` first. Use the default-branch tips of Vue core, Vite,
Vitest and Astro, in that order. Keep all four results including missing evidence. Read Git data
only. This isolates the pnpm link reader by supplying the lock's importer paths as the possible
members. It does not measure the CLI's ability to list members. Independently enumerate the
manifests' direct `workspace:` requests by name. Count a supported link only when both the
declaring manifest and the exact local target agree with the resolved path. Count unsupported
links and missing requests separately. Remove the resolution evidence as a negative control.
Do not tune the reader against this check.

The first transfer check is final for that revision. Investigate duplicate names separately in
the original corpus. Compare the package paths grouped by manager root, before consulting
the expected link counts. If independent projects show collisions, require these properties
on synthetic data. Preserve each distinct listed path, make ambiguous names ineligible for
name-based links, retain unrelated links and keep the gaps. A second measurement on the
same four repositories is a regression check only.

Freeze the collision repair before measuring a second, independent cohort. Use the same
protocol for SvelteKit, UnoCSS and TanStack Query. Report requests without support even if
the cause is a missing file or an unaudited alias. Leave the reader frozen for this cohort.

### Independent Python package check

Before expanding the C16 fix, inspect all distinct pinned reference revisions available in
the W2 checkouts and any other reference listing more than one uv unit.
Require at least two projects where a uv path resolves to one of several
local Python packages of the same normalized name. Use tracked TOML files only. Count each
project once. Keep unparseable or missing files separate. Do not select by folder, package
name alone or whether a path looks like a template. A single observed project stays a gap.

### Corpus

The fifteen cases of [`cases.json`](cases.json), each at the commit of its `examples/<case>/source.json`:

| Group | Cases |
| --- | --- |
| Node workspaces | blueprint (pnpm), bruno (npm), nx-examples (Nx, yarn), actual (yarn, with Gradle), hono (pnpm, Deno, Bun, npm) |
| Python | polar (uv and pnpm), kotaemon (uv workspace), full-stack-fastapi (uv and Bun), reflex-llm-examples (pip folders) |
| JVM | mall and pdfsam (Maven reactors), spring-boot-admin (Maven and npm), nowinandroid (Gradle, Android, included build), kuvasz (Gradle and Python) |
| Mixed | bank-of-anthos (Maven, uv, Docker) |

### The expected structure

The expected structure of a case is its `examples/<case>/graph.json`, written from the source at the pinned commit and
never from Daodan's output ([Reference corpus](../../docs/reference/reference-corpus.md)): its `modules` are the
units, its `module_edges` of a build kind (`workspace-member`, `dependency`, `dev-dependency`, `build-dependency`,
`project-reference`) cited in a build file (a manifest of
[The build unit](../../docs/concepts/modules.md#the-build-unit), `*.tf` included, or a workspace file beside it) are the
internal dependencies. An edge the reference took from code (an
import, a client call) is not asked of Step 4, which writes no `imports` or `calls` edges; the report counts them as
`from_code_not_asked`.

Before the measure each case was reviewed twice for this benchmark with the `reference-intake` agent: a first reviewer
derived the units and the declared edges from the source alone, without the case's files and without Daodan; a second
compared that answer with `graph.json`, read the source for every difference and fixed the reference where the source
contradicted it. The differences and their verdicts are in [`results/truth-review.md`](results/truth-review.md).

### Scoring (`compare.py`)

- **Units.** A detected build unit matches an expected one when both have the same folder and the same ecosystem
  family (`module_taxonomy.ecosystem_family`: `npm`, `pnpm`, `yarn` and `bun` are one family, `pip`, `poetry` and
  `uv` another). Among several candidates the same manifest wins, then the same name. A second detected unit for an
  expected unit, or one with the folder, family, name and manifests of another, is a duplicate; any other unmatched
  one is extra (two Compose services named `db` in two Compose files are two units).
  Unit precision is correct over detected build units, recall correct over expected units. Recall in scope counts only
  the expected units of a family Step 4 claims (the ecosystems of `build_units` and of the pre-map's models, read from
  Daodan's code); a Helm chart or a Dockerfile-only service is expected but outside it. Virtual source trees are
  listed, never counted as units. A different name on a matched unit is listed (`renamed`), not counted.
- **Files.** Every file a detected module lists is compared with the expected unit whose folder holds it at the most
  specific path ([File membership](../../docs/concepts/modules.md#file-membership)); a file outside every expected
  unit is right only in a virtual source tree. File accuracy is files right over files listed. A wrong file whose
  expected unit is of a family outside Step 4's scope is counted apart (`wrong_outside_scope`): it can only go to the
  enclosing unit.
- **Internal dependencies.** Step 4's `contains` is a `workspace-member`, its `declares` any of the four dependency
  kinds. An expected edge is found when Step 4 states the same relation between the two matched units, in the same
  direction. A missing edge whose two units were found is told apart from one whose unit is missing (recall with the
  ends found).
- **Repeatability.** Each run gets three digests (units, owners of the files, edges), by folder and never by id: an
  unnamed unit takes its checkout folder's name, which differs between machines.

### Original runs

| Mode | Where | Launcher | Repetitions |
| --- | --- | --- | --- |
| `full` | One VM per run (4 CPUs, 16 GB), with Kiri for every pre-map model source | [Retired launcher](https://github.com/acaprino/daodan/blob/c3f116eca/benchmarks/module-discovery/modal_discovery.py) | 3 |
| `fast` | a cloud session, no container: the readers only, as the map opens before the container pass | `run.py` | 3 |

Each run started from a fresh checkout or snapshot. In `full`, each public host requested by a
model command received one-time approval for that analysis. The `network` record kept the answers.
New full runs need a [GitHub Actions worker](../../docs/development.md#real-proofs) for
[the measurement driver](discovery.py). Keep failed runs and repeat only the affected cases.

### Reading the saved results

[The JSON report](results/report.json) contains both modes, their deviation matrices and
the evidence for each case. To display the same tables as the [original report](https://github.com/acaprino/daodan/blob/c3f116eca/benchmarks/module-discovery/results/report.md)
without running a project, use Daodan's Python environment from this directory.

```sh
python -B -c "import json, compare; print(compare.markdown(json.loads((compare.HERE / 'results/report.json').read_bytes())))"
```

## Decision rule

Written before the results were read:

1. Step 4 is repeatable on a case when its three `full` runs give the same three digests. One part that differs
   makes it not repeatable there, with that part named.
2. In this study, a detector change required the same cause in at least two cases.
   The report recorded isolated cases as gaps.
3. Causes are ranked by impact: first by the number of cases they affect, then by the expected units they lose or
   the units they add, then by the internal dependencies they lose or add, then by the files they misassign.

## Result

Measured on 2026-12-20 with Daodan `5c46b2bf` (nothing in `daodan/` changed) on the corpus as the review left it.
`full`: Modal app `ap-z83FWjuJFcA4x0lE7TOLvs`, 45 runs, 13,520 VM seconds, 7,202 of them polar's two stopped runs; the
model commands asked for 17 public hosts (GitHub, package and release registries), each allowed once for its run (154
answers `once` in the runs' `network`), none added to a list. `fast`: 45 runs in a cloud session. Every deviation is in
[`results/report.json`](results/report.json), its cause in [`results/causes.md`](results/causes.md),
the review of the reference in [`results/truth-review.md`](results/truth-review.md).

### Repeatability (rule 1)

- `full`: on 14 cases the three runs gave the same three digests, so Step 4 is repeatable there. On polar, run 2
  finished in 508 s; runs 1 and 3 were stopped at the 3,600 s limit of one run, with no output (`exit -1`): Step 4 did
  not finish in two runs of three, and where it stopped is not measured. Rule 1 is not decided on polar.
- `fast`: 45 of 45 runs finished; on all 15 cases the three runs gave the same three digests.

### Units, files and internal dependencies, mode `full`

| Case | Runs | Units exp / det | Correct | Missing | Extra | Unit P | Unit R | R in scope | File acc. | Edges exp / det | Edge P | Edge R | Identical runs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| actual | 3/3 | 18 / 4 | 3 | 15 | 1 | 75% | 17% | 18% | 8% | 31 / 1 | 100% | 3% | yes |
| bank-of-anthos | 3/3 | 14 / 11 | 10 | 4 | 1 | 91% | 71% | 91% | 85% | 4 / 6 | 0% | 0% | yes |
| blueprint | 3/3 | 22 / 23 | 22 | 0 | 1 | 96% | 100% | 100% | 100% | 111 / 111 | 100% | 100% | yes |
| bruno | 3/3 | 20 / 39 | 20 | 0 | 19 | 51% | 100% | 100% | 99% | 51 / 51 | 100% | 100% | yes |
| full-stack-fastapi | 3/3 | 5 / 9 | 3 | 2 | 6 | 33% | 60% | 60% | 43% | 3 / 5 | 20% | 33% | yes |
| hono | 3/3 | 20 / 19 | 19 | 1 | 0 | 100% | 95% | 95% | 100% | 18 / 8 | 100% | 44% | yes |
| kotaemon | 3/3 | 3 / 5 | 3 | 0 | 2 | 60% | 100% | 100% | 94% | 4 / 2 | 100% | 50% | yes |
| kuvasz | 3/3 | 8 / 29 | 6 | 2 | 23 | 21% | 75% | 86% | 95% | 13 / 8 | 50% | 31% | yes |
| mall | 3/3 | 8 / 8 | 8 | 0 | 0 | 100% | 100% | 100% | 100% | 15 / 15 | 100% | 100% | yes |
| nowinandroid | 3/3 | 38 / 47 | 38 | 0 | 9 | 81% | 100% | 100% | 100% | 171 / 45 | 80% | 21% | yes |
| nx-examples | 3/3 | 19 / 2 | 2 | 17 | 0 | 100% | 10% | 10% | 7% | 46 / 0 | – | 0% | yes |
| pdfsam | 3/3 | 23 / 23 | 23 | 0 | 0 | 100% | 100% | 100% | 100% | 85 / 85 | 100% | 100% | yes |
| polar | 1/3 | 83 / 98 | 78 | 5 | 20 | 80% | 94% | 95% | 97% | 141 / 186 | 54% | 72% | – |
| reflex-llm-examples | 3/3 | 13 / 0 | 0 | 13 | 0 | – | 0% | 0% | 2% | 0 / 0 | – | – | yes |
| spring-boot-admin | 3/3 | 27 / 36 | 26 | 1 | 10 | 72% | 96% | 96% | 100% | 70 / 56 | 66% | 53% | yes |

No duplicate unit in any run. Pooled over the 43 runs that finished (polar counts once, the other cases three times):

| Group | Runs | Unit P | Unit R | File acc. | Edge P | Edge R |
| --- | --- | --- | --- | --- | --- | --- |
| all | 43 | 73% | 79% | 81% | 84% | 57% |
| jvm | 21 | 72% | 84% | 66% | 82% | 46% |
| monorepo | 19 | 78% | 72% | 75% | 86% | 66% |
| multimodule | 24 | 68% | 86% | 94% | 83% | 50% |
| node | 22 | 74% | 76% | 77% | 82% | 64% |
| python | 16 | 55% | 68% | 90% | 49% | 57% |

The [deviation matrix](#reading-the-saved-results) counts, case by case, the units missing in and
outside Step 4's scope, extra units, files given to the wrong unit and missing, extra or misclassified edges.

### Before the container, mode `fast`

The readers alone: units P 95%, R 33%; files 23%; edges P 61%, R 17%. The map opens with units on blueprint (22 of
22), polar (69 of 83), hono (14 of 20), bank-of-anthos (1 of 14) and kotaemon (2 units, neither of them
expected); the other ten cases open with none, because their units come from the models the container runs.

### D04.2 · Fast scan after the ownership change

On 2026-12-20, `develop` at `d9a5dfe68` matched `5c46b2bf` on all 15 pinned projects. All 45 runs finished
from fresh snapshots. All 135 signatures matched the [D04.1 report](results/report.json), three per run
for units, file owners and internal edges. The deviations and scores also matched case by case.

| Pooled over 45 runs per revision | Correct | Detected | Expected | Precision | Recall |
| --- | ---: | ---: | ---: | ---: | ---: |
| Units | 318 | 336 | 963 | 94.6% | 33.0% |
| Internal edges | 390 | 636 | 2,289 | 61.3% | 17.0% |

Both revisions assigned 14,787 of 65,394 files correctly (22.6%) and reported zero duplicate units.
The rerun used four concurrent batches. On bank-of-anthos, `profiles-files` recorded a `source_unavailable`
gap in each run because the secret check withheld content. This did not change the scored results.
The `full` results above remain those of D04.1. The [ownership tests](../../tests/test_premap_ownership.py)
cover resuming after Step 4.

To reproduce from the repository root, use a new results directory and keep the baseline in place.
The comparison drops only the Daodan revision and elapsed times from the two `fast` reports.

```sh
out=$(mktemp -d)
uv run python benchmarks/module-discovery/run.py --out "$out"
uv run python benchmarks/module-discovery/compare.py --results "$out"
jq -e -s 'map(.modes.fast | del(.cases[].runs[].daodan, .cases[].runs[].seconds)) | .[0] == .[1]' \
  benchmarks/module-discovery/results/report.json "$out/report.json"
```

### Causes (rules 2 and 3)

Every deviation of `full` has one of 21 causes; [`results/causes.md`](results/causes.md) ranks them by rule 3, gives
the code and the contract of each, and the count of each cause by case. Rule 2 gives:

- Detector work, each in a change of its own (a defect in at least two cases): any file named `setup.py` is a unit,
  fixtures included (C04: kotaemon, polar); a Maven reactor is one flat workspace rooted at its first project (C08:
  bank-of-anthos, spring-boot-admin); uv's tree reader drops a package printed without a version (C16: kotaemon,
  polar).
- The owner settles the contract first (Daodan's documents disagree, at least two cases): Compose services as build
  units (C01, 6 cases, 56 units added); npm's model on Yarn, Bun and pnpm workspaces (C02, 4 cases, 16 units, 79 edges
  and 2,807 files); folders with only `requirements*.txt` (C05, 2 cases, 14 units); Terraform roots without a local
  module call (C06, 2 cases, 4 units).
- Code and corpus differ by design (C03: every manifest a tool accepts is a unit, 4 cases; C07: a Terraform module call
  is also a membership, 2 cases) or by scope (C22: CocoaPods, Dockerfile-only and Helm units, 4 cases).
- One case only, a gap with its cause: Nx's model never starts on nx-examples (C15: 17 units and 46 edges lost), and
  Daodan's Gradle init script breaks Isolated Projects on nowinandroid (C11: 135 edges lost), with eight more of one
  case each; one more cause (C14) is latent in these runs.

## Limits

- The expected structure is one reading of the source per case, checked by a second; a convention of the corpus
  (which deploy charts count as units) weighs on recall, and recall in scope shows how much.
- Names are compared and listed, not scored: the corpus writes Maven units as `groupId:artifactId`, Step 4 as the
  artifact id, and a Gradle path with dashes for its colons.
- Step 4 states no code dependency, so the internal dependencies are the declared ones only.
- Polar's two stopped runs left no output. The time limit is known, but where Step 4 stopped is unknown.
- The corpus writes a Terraform module call as a membership on polar and not on bank-of-anthos (C07). It was seen
  through Daodan's output, so this review left it to a case review of its own
  ([Reference corpus](../../docs/reference/reference-corpus.md)).
- Nx's model fails at the ownership step of the copy (C15); why that step fails is not proven.
- A Compose service has no folder and shows `.` in the report; no expected unit is of that family, so no score
  changes.
