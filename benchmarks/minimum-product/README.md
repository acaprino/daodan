# Minimum product · W1 scorecard

## Question

Can someone install Daodan, understand a project's structure, run it safely, trace a real action to its effect and
tell what remains unknown on the same pinned corpus?

## Component

[Daodan's supported paths](../../docs/technology-support.md) across the nine steps, the packaged App, CLI and MCP.
The [plan](../../docs/plans/prodotto-minimo/piano.md) defines the five promises and the exit criteria of W0–W5.

## Method

Freeze the selection before reading outcomes. Start with all reference folders at `1f43562d3` with a
`graph.json` and a pinned `source.json`. Include a repository if at least one reference module declares Python,
JavaScript (including JSX), TypeScript (including TSX), Rust, C#, Java, Kotlin, Go, C or C++. Count mixed projects
once. Score only the applicable parts of those projects. Keep unsupported languages, hosts, missing labels and
unavailable runs visible outside the success count.

The static scope includes Android code. For execution limit UI observations to Chromium web, Electron, Tauri Linux,
Tk/ttk, Qt 6 and GTK 3/4 on Linux. Only npm, PyPI and crates.io enter advisory comparisons.

[The case list](cases.tsv) gives one row per reference, its source commit and its eligible languages. A dash
means excluded. Resolve the repository URL from `examples/<case>/source.json` at the pinned Daodan revision.
[The selector](select_cases.py) reads Git objects, without opening a project or running its code.

```sh
python -I -B benchmarks/minimum-product/select_cases.py > benchmarks/minimum-product/cases.tsv
```

## Decision rule

Record numerator, denominator, missing cases with cause, project commit, Daodan commit and run reference for
each measure. Compare revisions on identical cases and settings. Report fast and full scans separately. Use the
fixed subsets below for the expensive paths. A missing run, empty denominator or missing reference stays open.
Freeze numeric thresholds at the end of W1 before correcting each measured baseline. A failed control keeps
its promise open. W5 requires all five promises on the same release candidate.

| Promise | Measure | Expected evidence | Producer | W1 threshold |
| --- | --- | --- | --- | --- |
| Installs | Package versions equal the release version, both downloads open, smoke steps passed / attempted | [Release plan](../../.github/release.json), [Windows smoke](../../tests/test_daodan_desktop.py) | [Release workflow](../../.github/workflows/release.yml), D18.1–3 and D13.3 | |
| Understands structure | Included and excluded paths correct / labelled, full and partial parses with correct causes / labelled | `expected.json` in each selected case plus W1 boundary cases | D01.1, D02.1 | |
| Understands structure | Per-module precision and recall for stack IDs, units, build edges, call targets and entry sites. Record wrong file owners separately | `graph.json`, `expected.json` and independently reviewed positive and negative sites | [Stack coverage](../stack-coverage/README.md), [module discovery](../module-discovery/README.md), D05.1, D06.1 | |
| Runs safely | Required builds, suites and starts completed / requested by kind, failed starts with a cause / failed starts, isolation breaches and unsanctioned network approvals | Pilot references in `commands.json`, stated network policy and isolated controls of D10.1 | [Pilot](../module-runtime/pilot.py) base profile on normcap, healthchecks, paperless-ngx, alacritty, lldap. D07.1 and D10.1 | |
| Shows a real flow | Complete same-run gesture → handler → data effect chains / labelled chains, spurious effects in negative controls | [Robot Shop](../../examples/robot-shop/graph.json) and [Linkding](../../examples/linkding/graph.json), paired fixture states | D08.1–3 and D11.3 in [W4](../../docs/plans/prodotto-minimo/piano.md), [flow extraction](../../daodan/core/flows.py) | |
| States uncertainty | Correct advisory verdicts / labelled component versions by ecosystem, missed and leaked canaries, false masks | D09.1 frozen catalog examples, [secret labels](../secret-detection/labels.json) | D09.1 and D16.1, [secret detection](../secret-detection/README.md) | |
| States uncertainty | Gaps with a cause / gaps, same verdict across App, CLI and MCP / shared requests, open in-scope review findings | [Pipeline contract](../../docs/specs/pipeline-contract.md), saved project histories and [review inventory](findings.md) | D28.2, [project history](../project-history/README.md), D15.2 and D28.5 | |

For precision divide correct predictions by all predictions on adjudicated sites. For recall divide correct
predictions by expected positives at those sites. Report unlabelled predictions separately. A configured
service is a declaration. A process, gesture or data change requires an observation from that same run.

## Result

At `1f43562d3`, **234 of 238** cases qualify. The four without a listed language are ice-macos,
monitorcontrol, wikipedia-ios and zls. Repositories can count in several language columns.

| JavaScript | TypeScript | Python | Go | Rust | C# | Java | Kotlin | C | C++ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 130 | 92 | 66 | 43 | 40 | 26 | 22 | 17 | 12 | 11 |

### W1 measurements on 21 December

The [reader workflow](../../.github/workflows/minimum-product.yml) runs only on pull requests changing
these drivers, their data or the workflow. A successful job means that the comparisons ran and the expected
records were produced. Product misses remain in the measurements. The `w1-readers` artifact contains
`inventory.jsonl`, `reading.jsonl` and `controls.jsonl`.

| Sample | Result | Remaining work |
| --- | --- | --- |
| [D01.1, D02.1](https://github.com/acaprino/daodan/actions/runs/50759480082) at `2e3005453` | 14/14 inventory expectations and 23/23 readings matched | Reuse the same cases for repeatability and incremental scans |
| [D05.1](https://github.com/acaprino/daodan/actions/runs/50759480082) | 10/10 paired omission controls distinguished a missing document from an empty one | 10 direct and 10 dispatch sites need native indexes |
| [D06.1](https://github.com/acaprino/daodan/actions/runs/50759480082) | 0/3 expected Linkding listeners in the syntax results | Investigate the three misses in D06.2. Five routes and three pages need native discovery |
| [D09.1](https://github.com/acaprino/daodan/actions/runs/50758576221) | 9/12 verdicts correct | Three public advisories on private selections. Verify on `develop` pending |
| [D16.1](https://github.com/acaprino/daodan/actions/runs/50758576046) | 2/2 text controls passed, 0/3 binary archives blocked | Three expected failures for D16.2 |

The Step 3 and Step 4 measurements below predate W1. Join by case and exact project commit in
[cases.tsv](cases.tsv). Keep both the original run count and the number of unique projects.
W0 is on hold. No numeric threshold or release verdict has been set.

### D03.1 and D04.1 · Existing structural evidence

The [D03.1 matrix](../stack-coverage/matrix.json) at `4b2384202` contains all 234 selected pins.
Restricting each row's `evidence` to those pins leaves 857 registry IDs with a reference.
All 64 projects with `fixture_08` are in scope. Their `hit_08` lists contain 1,469 project and technology
pairs across 479 distinct IDs. These are historical matches at repository level. Neither per-module accuracy
nor the number of misses can be inferred from this count.

All 15 projects in the [D04.1 report](../module-discovery/results/report.json) at `5c46b2bf` have matching
pins. The table uses `modes.<mode>.totals`, pooling completed runs. For units and edges divide correct by
detected for precision and by expected for recall. File ownership uses correct over listed files.

| Scan | Runs finished | Units correct / detected / expected | Files correct / listed | Edges correct / detected / expected | Identical on all three runs |
| --- | --- | --- | --- | --- | --- |
| Fast | 45 / 45 | 318 / 336 / 963 | 14,787 / 65,394 | 390 / 636 / 2,289 | 15 / 15 |
| Full | 43 / 45 | 627 / 863 / 797 | 43,731 / 53,912 | 1,154 / 1,365 / 2,007 | 14 / 15 |

Polar reached the time limit twice in full mode. Its repeatability is unknown. The two modes therefore
weight Polar differently. No duplicate units were reported. The [comparison tests](../../tests/test_module_discovery_benchmark.py)
and [run instructions](../module-discovery/README.md) accompany the report.

## D01.1 · Inventory boundaries

[Fourteen expectations](inventory.tsv) join to [the pins](cases.tsv) by case. The [driver](inventory.py)
reads the named blobs from Git into disposable repositories. It takes only the relevant ignore line from
NormCap so the build controls can vary the tracked flag independently. It preserves the vendor path in
Linkding and compares a generated GeoLibre file with and without a Git attribute. The changed paths,
translation, fictional environment values and forced read error are fixture inputs. Access failure is
injected at the file read so a privileged runner sees the same denial. No reference checkout is modified.

On an authorized benchmark runner, use an empty checkout directory or the pinned module-discovery checkouts.

```sh
python -I -B benchmarks/minimum-product/inventory.py --checkouts /work/checkouts > /work/inventory.jsonl
```

Compare row presence, language, exclusion reason (including a grouped parent) and gap kind in this order.
A dash means absent. Each of the 14 rows must have one result. Report mismatches by change and path.
The expectations come from the source, Git metadata and the
[Step 1 contract](../../docs/architecture/steps/01-list-files.md).

The first D03.2a fast runs at [`c013256a7`](https://github.com/acaprino/daodan/commit/c013256a764627cf4f88c1d64734d32791317c76)
supply independent observations for the four `original` rows. The three stored manifests report clean trees at
the selected commits. All four agree with the source labels. The later W1 run also confirmed all ten controlled variants.
Read these four rows from an existing module-discovery snapshot directory with
`python -I -B benchmarks/minimum-product/inventory.py --snapshots /work/snapshots`.

| Project | Source | Observed inventory row | Observed exclusion | Read gap |
| --- | --- | --- | --- | --- |
| NormCap | `normcap/__init__.py` | Python | None | None |
| Linkding | `bookmarks/static/vendor/Readability.js` | Absent | Parent `bookmarks/static/vendor/` is vendored | None |
| GeoLibre | `useCommentTool.ts` | TypeScript | None | None |
| GeoLibre | `connect.toml` | Listed without language | None | None |

## D02.1 · Whole and partial readings

[The driver](reading.py) reuses the [nine existing pairs of call sites](../../tests/test_codebase_map_snapshot_partial.py)
at the W1 revision and adds a C++ member pair, Python and SQL. Each source goes alone into an empty tree. The full variant repairs
one expression, or removes the conditional print in C and C++ while preserving line positions. Require a parsed
file, AST facts and a single same-file declaration for each eligible call. For an incomplete tree require the
same surviving bindings, a parse error, partial coverage and the reported unread range. Compare the declaration,
calls and cause separately. The [Step 2 contract](../../docs/architecture/steps/02-read-code.md) gives Python
a different recovery rule.

| Source | Declaration and call lines in the complete case | Incomplete case | Outside the claim |
| --- | --- | --- | --- |
| Python | `ok` at 3 | Unclosed definition at 4. Keep the completed symbol and lexical coverage only | No binding for the incomplete file |
| JS, TS | `ok` at 2, 4 | Missing operand at 3 | Types or inferred value of the expression |
| Go | `ok` at 6, 8 | Missing operand at 7 | Runtime values |
| Rust, Kotlin | `ok` at 3, 5 | Missing operand at 4 | Compiler type inference |
| Java, C# | `ok`, `Ok` respectively at 4, 6 | Missing operand at 5 | Dynamic dispatch |
| C | `helper` at 4, 11 | Preprocessor directive inside the print call from 5 | Macro configuration and external `printf` |
| C++ member | `Reader::helper` at 4, 6 | Missing operand at 5 | Overload resolution |
| C++ free function | Preserve `helper` calls at 4, 11 with reason `included-name-undeclared` | Preprocessor directive inside the print call from 5 | Binding without translation unit evidence |
| SQL | Table `actual` at 2. Reject `phantom` in a comment and `ghost` in a string | Complete control only | Database execution and query plan |

Run with Daodan's reader dependencies and pytest available. No source under analysis is imported or executed.

```sh
python -I -B benchmarks/minimum-product/reading.py > /work/reading.jsonl
```

The [first run](https://github.com/acaprino/daodan/actions/runs/50759039708) on `5c2295145`
matched 19 of 21 initial expectations. Both C++ files retained the calls. The initial expectation
incorrectly required lexical resolution of a free function. The [C++ reader](../../daodan/core/languages/semantic.py)
leaves that lookup open because another declaration in the translation unit can add an overload.
Keep both sites as explicit unresolved controls and require a resolved member call on both sides
of the error in a separate pair. Score all 23 records under this revised rule. Count a row as correct
only when its failures list is empty.

## D05.1 · Call sites

The [30 source labels](calls.tsv) join to [cases.tsv](cases.tsv) by case. Coordinates are one-based and
the named callee disambiguates a line. Each language contributes three independent sites.

- **Direct** requires a confirmed Step 5 target at the named declaration. Lexical resolution alone is insufficient.
- **Dispatch** expects candidates. The listed implementations are source witnesses. Additional plausible
  implementations need review. A resolved interface does not by itself establish the runtime implementation.
- **No document** is a controlled missing-index scenario, distinct from a missing analyzer. The target column
  still gives the source declaration for review. Require a `no-document` hole even if a lexical link survives.
  The source alone cannot establish that an actual SCIP run omitted a file. When the original index covers
  it, reserve that site for a replay with that document withheld from the index before building the graph.

[Compare](calls.py) the [Step 5 view](../../docs/architecture/steps/05-link-calls.md) with
`python -I -B benchmarks/minimum-product/calls.py /work/stores`. Each case directory contains
`manifest.sqlite`, the pre-map and `engine-edges.sqlite` for the pinned clean checkout. Use separate
directories for ordinary and withheld-document material. Score the corresponding rows from each.
Report unsupported analyzers, missing stores, unexercised omissions and other candidates separately.
All ten languages have registered analyzers at the base.

[Static controls](static_controls.py) use each pinned caller file in isolation. For the same snapshot
reference, build a graph first without the document, then with an empty document. Require `no-document`
followed by `no-occurrence`, with no engine destination in either case. These synthetic index states
measure gap handling only. Run together with the event controls using

```sh
python -I -B benchmarks/minimum-product/static_controls.py --checkouts /work/checkouts > /work/controls.jsonl
```

## D06.1 · Routes, pages and event handlers

[The sample](entries.tsv) uses the revisions in [cases.tsv](cases.tsv). The five Robot Shop health routes
have the same method and path in five different modules. Each registration file names one owner here.
Next Subscriptions has page components. The GET in the navigation reference describes the browser request.
The page declaration itself has no method. The Linkding frontend owns the listeners in
`bookmarks/frontend/components/bookmark-page.js` through the root npm package. Propose the three event
rows for [reference intake](../../docs/reference/reference-corpus.md) with their handler definitions at
lines 58, 110 and 114. Their source labels are local to this benchmark.

Run `python -I -B benchmarks/minimum-product/entry_measure.py /work/stores` against each case's existing
snapshot and fresh [Step 6](../../docs/architecture/steps/06-find-entry-points.md) records. For events
use the separately cached syntax candidates. A missing cache is pending. Require a completed Next.js reader
for the page sample and Noir for the route sample. A current record with deferred commands is pending.
Run the [small comparison test](test_entry_measure.py) with
`python -m pytest benchmarks/minimum-product/test_entry_measure.py -q` on a test runner.

Score route identity by file, path and method, a page by file and path, and an event by file, registration
line and event name. Report handler binding independently. Count an unexpected method on a labelled route,
an unexpected page in a labelled file or an unexpected event at a labelled site as nonexistent. Repeated
evidence for one identity counts once. A missing site counts as a false fusion only when it was present
before reconciliation and a peer from a different module survived at that method and path.
Unlabelled files are outside this comparison.

Linkding at `27b7303baf41` had three missing registrations, zero false fusions and zero extra entries
at the labelled sites. The snapshot contains all three calls and handler declarations. Lines 6–8 of the
class reassign the handlers through `.bind(this)`. The [reader](../../daodan/core/entries.py) treats
call results assigned to fields as held values. Compare a synthetic listener before and after binding
its receiver in isolation. Keep those two probes outside the project score. A single project is insufficient
evidence for a general change.

### W1 native measurements still pending

[Preview the selection](native.py) with `python -I -B benchmarks/minimum-product/native.py`.
The [launcher](modal_gate.py) reuses the [Step 4 VM](../module-discovery/modal_discovery.py).
It runs once per project, sequentially, with four CPUs, 16 GiB and a 3,600-second limit per driver.
The 10 projects with call labels stop at Step 5. The other two use discovery through Step 6 without
indexing. Project commands run only in Kiri. The analysis records one-time approvals of public hosts.
No test suites or application starts are requested.

Only after explicit authorization for the paid run, from a clean checkout outside GitHub Actions, use

```sh
uv run --with 'modal[api-proxy-support]' modal run benchmarks/minimum-product/modal_gate.py --out /work/w1
```

Results are saved as `<out>/<Daodan revision>/<case>.json`. Existing files are skipped. To retry a failed
project alone, keep its original record and use `--only <case>` with another output directory. Review every
pending or blocked site separately. A completed VM does not establish a correct target or handler.

## D07.1 · Pilot

The [five project targets](../module-runtime/README.md) separate commands reported by the project,
proposed commands and unlabelled goals. D07.3 needs a separate authorized run.

## D09.1 · Recorded component versions

[The twelve cases](../../tests/test_security.py) use the existing synthetic catalog and recorded selections.
Each ecosystem has an affected version with one expected advisory, a fixed version with no match, the same
name and version with only a private registry declared, and an unavailable catalog. The last two controls
require an explicit gap in coverage. An absent catalog cannot establish that a component is safe.
A private registry alone cannot establish the identity of a public package.

| Ecosystem | Affected | Fixed | Advisory |
| --- | --- | --- | --- |
| npm | 2.1.0 | 2.1.1 | MAL-a |
| PyPI | 1.9 | 1.10 | CVE-2000-0001 |
| crates.io | 1.9.9 | 2.0.0 | RUSTSEC-test |

[Verify on Linux](../../.github/verify.json) includes `test_minimum_product_recorded_selection`.
[First run](https://github.com/acaprino/daodan/actions/runs/50758576221) on `f3a56e103` in [#140](https://github.com/acaprino/daodan/pull/140) showed **9 of 12** outcomes correct.
Each ecosystem matched the affected version, cleared the fixed version and reported missing coverage
without a catalog. All three private-source controls produced the public advisory in the table.
A declared registry applies to the unit or workspace. Its presence does not identify a package's origin
with certainty. D09.2 needs to preserve this uncertainty when the inventory lacks that proof.

Only that exact false match is an expected failure. A different finding, missing component, unexpected
exception or unexpected pass fails Verify. [The rerun](https://github.com/acaprino/daodan/actions/runs/50759039583) reported three expected failures.
Record the run on `develop` before closing D09.1.

## D10.1 · Isolation

The [host program inventory and runtime matrix](isolation.md) identify existing tests and the missing
witnesses to obtain in D10.2. No network setting changes as part of this inventory.

## D16.1 · Five historical masking groups

The [corpus report](../secret-detection/README.md) records 35 of 40 provider groups in its original
comparison. The 17 December replay later found 36 distinct text credentials, including the two corrected
text cases below. One apparent duplicate arose from grouping two presentations of the Kubernetes value.
Use the [five synthetic cases](../../tests/test_secrets_minimum_product.py) to distinguish the historical
baseline from current behavior. No stored value originates in a checkout.

| Source group | Format | Channel and expected behavior |
| --- | --- | --- |
| Documenso | Binary PKCS#12, `.p12` | Block Read before the review prompt |
| EarTrumpet | Binary PKCS#12, `.pfx` | Block Read before the review prompt |
| JHipster | Binary PKCS#12, `.p12` | Block Read before the review prompt |
| Bank of Anthos | Kubernetes Secret in YAML | Mask the entire encoded block in prompt text |
| KotlinConf | XML property list | Mask the value adjacent to the closing tag while preserving MCP line numbers |

The text cases exercise the existing fixes. A key-only binary fixture is created afresh for each test.
Only the specific missing binary refusal is an expected failure. This tests a proposed boundary for D16.2.
File-type labels do not establish that an archive was sent. Logs, reports and exports remain unmeasured
by these five cases. No rule, catalog pin or upstream adapter changed.


[Secret catalog](https://github.com/acaprino/daodan/actions/runs/50758576046) on `f3a56e103` exercised all five cases.
Both text controls passed. The three PKCS#12 archives still reached the read boundary without a refusal.
The synthetic cases measure that decision only. The intake report recorded no added, removed or changed
rules. Both generated files matched the repository.
