# Minimum product · W1 scorecard

[W0 package checks](w0.md) · [W2 follow-up on commands, calls and entries](w2.md) · [W2 module comparison](../module-discovery/w2/README.md)
· [W3 interface controls](w3.md) · [Five-project pilot and 20 call scenarios](pilot.md)
· [W4 calls in the graph](w4.md)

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

[The case list](cases.tsv) freezes the W1 eligibility slice and commit pins at `1f43562d3`: one row per
reference, its source commit and its eligible languages. A dash means excluded from MVP scoring (kept visible
for corpus-wide checks). Resolve the repository URL from `examples/<case>/source.json` at the pinned Daodan
revision. [The selector](select_cases.py) reads Git objects, without opening a project or running its code.

Permanent W1/W2 measurement drivers share `_meter.py` (`select_cases.py`, `inventory.py`, `reading.py`,
`calls.py`, `entry_measure.py`, `static_controls.py`, `native.py`, `edited_calls.py`, `observed_calls.py`,
`graph_calls.py`, `reference_graphs.py`, `modal_gate.py`, `ci_replay.py`, `ci_matrix.py`). One-off diagnostic
scripts kept for archived W2–W4 evidence (`bundled.py`, `ci_managers.py`, `apt_declarations.py`,
`python_library_sources.py`, `web_starts.py`, `flow_probe.py`) stay separate from the core meter.

```sh
python -I -B benchmarks/minimum-product/select_cases.py > benchmarks/minimum-product/cases.tsv
```

## Decision rule

Record numerator, denominator, missing cases with cause, project commit, Daodan commit and run reference for
each measure. Compare revisions on identical cases and settings. Report fast and full scans separately. Use the
fixed subsets below for the expensive paths. A missing run, empty denominator or missing reference stays open.
W1 closed on 21 December with the thresholds below. The measurements establish the starting point.
A failed control keeps its promise open. W5 requires all five promises on the same release candidate.

| Promise | Measure | Expected evidence | Producer | Required result |
| --- | --- | --- | --- | --- |
| Installs | Package versions equal the release version, both downloads open, smoke steps passed / attempted | [Release plan](../../.github/release.json), [Windows smoke](../../tests/test_daodan_desktop.py) | [Release workflow](../../.github/workflows/release.yml), D18.1–3 and D13.3 | 2/2 downloads usable at the release version, all required smoke steps pass |
| Understands structure | Included and excluded paths correct / labelled, full and partial parses with correct causes / labelled | `expected.json` in each selected case plus W1 boundary cases and [DR-D8](https://github.com/acaprino/daodan/pull/143) | D01.1–2, D02.1–2 | 15/15 inventory checks under DR-D8 and 23/23 readings. Zero unexplained differences on repeat and incremental scans |
| Understands structure | Per-module precision and recall for stack IDs, units, build edges, call targets and entry sites. Record wrong file owners separately | `graph.json`, `expected.json` and independently reviewed positive and negative sites | [Stack coverage](../stack-coverage/README.md), [module discovery](../module-discovery/README.md), D05.1, D06.1 | [W2 thresholds](#w2-thresholds) for each family |
| States uncertainty | Sites with unsupported claims and sites with evidence, reported separately | [Same 20 calls across W2–W4](#same-20-calls-across-w2-w4) | D05.2, D07.3–4, D08.2–3 | 20/20 sites assessed in each wave, zero false certainties |
| Runs safely | Required builds, suites and starts completed / requested by kind, failed starts with a cause / failed starts, isolation breaches and unsanctioned network approvals | Pilot references in `commands.json`, stated network policy and isolated controls of D10.1 | [Pilot](../module-runtime/pilot.py) base profile on normcap, healthchecks, paperless-ngx, alacritty, lldap. D07.1 and D10.1 | 5/5 projects meet the applicable [pilot objectives](../module-runtime/README.md#d071--base-pilot-targets-before-execution). Every failed start explained, zero isolation breaches or unauthorized approvals |
| Shows a real flow | Complete same-run gesture → handler → data effect chains / labelled chains, spurious effects in negative controls | [Labelled steps](flows.tsv) of [Robot Shop and Linkding](#d081--two-flows-from-the-gesture-to-the-effect), with a negative control for each | D08.1–3 and D11.3 in [W4](../../docs/plans/prodotto-minimo/piano.md), [flow extraction](../../daodan/core/flows.py) | 2/2 complete flows, zero spurious effects in paired controls |
| States uncertainty | Correct advisory verdicts / labelled component versions by ecosystem, missed and leaked canaries, false masks | D09.1 frozen catalog examples, [secret labels](../secret-detection/labels.json) | D09.1 and D16.1–4, [secret detection](../secret-detection/README.md), [channel and vault tests](#d164--values-given-in-the-conversation-across-the-protected-channels) | 12/12 verdicts, 5/5 masking and refusal controls including 3/3 binary refusals. Zero exposed canaries or false masks on labelled negatives and conversation inputs |
| States uncertainty | Gaps with a cause / gaps, same verdict across App, CLI and MCP / shared requests, open in-scope review findings | [Pipeline contract](../../docs/specs/pipeline-contract.md), saved project histories and [review inventory](findings.md) | D28.2, [project history](../project-history/README.md), D15.2 and D28.5 | 100% of gaps explained, 100% agreement on shared requests, zero open in-scope findings |

For precision divide correct predictions by all predictions on adjudicated sites. For recall divide correct
predictions by expected positives at those sites. Report unlabelled predictions separately. A configured
service is a declaration. A process, gesture or data change requires an observation from that same run.

### W2 thresholds

Retain every previously correct labelled outcome on the same inputs. Score new cases separately.
A changed reference needs a recorded decision and a comparison of both revisions against that reference.
A missing rerun keeps the comparison open. No gain in another family can offset a loss.

| Family | Required comparison |
| --- | --- |
| Inventory | Keep the 13 unchanged W1 cases. DR-D8 requires bundled JavaScript to stay visible. Preserve the `vendored` label on Linkding's revised case and on Chalk's added case. Compare both revisions against these same [15 controls](https://github.com/acaprino/daodan/blob/aba7f165a/benchmarks/minimum-product/inventory.tsv). |
| Stack | Keep all 234 pinned projects in scope. Preserve 100% of reviewed correct matches. For each new rule require a positive and a negative control. Report precision and recall on reviewed module labels separately from the 1,469 historical repository matches. |
| Modules | Compare [fast and full](#d031-and-d041--existing-structural-evidence) separately on paired completed runs. For each mode require zero decrease in unit and edge precision and recall, file ownership accuracy and repeatability. Keep at least 45/45 fast and 43/45 full runs on the full panel. Track the two Polar timeouts separately. |
| D04.7 | On kotaemon and polar remove the 2 spurious Python units, correct the owners of the 27 affected files and recover 3 uv edges. On bank-of-anthos and spring-boot-admin recover 13 Maven edges and remove 13 spurious edges. Use the [per-case counts](../module-discovery/results/causes.md) once per project. |
| Calls | Preserve the same 9 confirmed direct calls out of 10 and 10/10 paired omission controls. Review all 10 dispatch sites individually under the rule below. |
| Entries | Keep 5/5 distinct routes, zero false fusions or extras and agreement between Step 6 and the graph. For all 3 pages and all 3 listeners document a recovery or an evidenced gap. Count only recoveries as detections. |

W2 also requires F3, F7 and dedicated F12 and F13 tests passing without expected failures.
[The review inventory](findings.md) assigns the remaining findings to their waves.

The [CI comparison](w2.md#matrix-comparison) keeps the 197 previous command declarations.
On the same 1,864 in-scope eligible labels, 1,299 have a typed match or a literal site with its
directory. A final matrix argument explains a further 14 labels across the pinned workflows.
Keep this evidence separate from the runnable command count.

On the [D01.2 and D02.2 branch](https://github.com/acaprino/daodan/pull/143), the
[run at `6141eb2c5`](https://github.com/acaprino/daodan/actions/runs/50791953549) matched 15/15 inventory
expectations and 23/23 reader expectations. Each of 24 incremental sequences matched a clean read after an
edit, a rename and a deletion (72/72 comparisons). All three interruptions preserved the published snapshot.
The [Linux and Windows checks](https://github.com/acaprino/daodan/actions/runs/50791953415) passed on that revision.

### Same 20 calls across W2–W4

Use the `direct` and `dispatch` rows of [calls.tsv](calls.tsv) at the [pinned revisions](cases.tsv).
Keep the ten `no-document` simulations and the eleven [entry labels](entries.tsv) separate. Join stages by
project, project commit, file, line of the called name, name and scenario. Preserve the Daodan revision
and evidence reference for each stage. A retry replaces only the lost observation. Keep its original record.

| Wave | Record for each site | Coverage numerator |
| --- | --- | --- |
| W2 · D05.2 | Declaration, confirmed target if any, candidates, analyzer state and reason for gaps | Sites with an independently supported concrete target. Report sites with candidates only separately |
| W3 · D07.3–4 | Exercise, observer, run ID and trace to the implementation, or reason the observation is missing | Sites with at least one traced call to an identified target in that run |
| W4 · D08.2–3 | Final edges with the source, status and evidence of each. Preserve conflicts and unobserved candidates | Sites where the graph retains at least one supported concrete target and its evidence |

Use 20 as the denominator at every stage, split into two groups of 10. Count each site once per measure.
Also report how many sites without a proven concrete target in W2 acquired a trace in W3, divided by the
number of such sites in W2. If there are none, mark that ratio inapplicable. Show W3 results for the
eligible scenarios separately from the five-project launch pilot. The two W4 end-to-end flows keep their
own scores. Include a row for every site even if a run was blocked, instrumentation was unavailable or a
valid trace never reached the site. Without a working observer, reachability stays unknown.

**Zero false certainties per wave.** Count a site once if any claim of certainty at that stage is wrong
or lacks supporting evidence. A valid interface declaration proves a static link to that declaration.
It cannot establish which concrete implementation ran. A trace proves the observed target for that
execution only. A missing candidate is a coverage gap. An extra candidate calls for review. Neither
alone establishes a false certainty. An unevaluated claim, a missing comparison or an empty evidence
set leaves the gate open. Keep the nine confirmed direct sites and five distinct Robot Shop routes as
regression controls. Preserve the existing coverage requirements and negative controls.

The [W1 observations](results/native.jsonl) establish the starting counts. They do not measure runtime
coverage or establish that the new certainty threshold has been met.

## Result

At `1f43562d3`, **234 of 238** cases qualify. The four without a listed language are ice-macos,
monitorcontrol, wikipedia-ios and zls. Repositories can count in several language columns.

| JavaScript | TypeScript | Python | Go | Rust | C# | Java | Kotlin | C | C++ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 130 | 92 | 66 | 43 | 40 | 26 | 22 | 17 | 12 | 11 |

### W1 measurements on 21 December

The W1/W2 reader scripts (`inventory.py`, `reading.py`, `static_controls.py`) and offline test suites are
run on demand rather than as a PR GitHub Actions workflow (`minimum-product.yml` was removed to keep
`develop` checks minimal). W1 recorded differences; W2 requires all inventory expectations to match.

| Sample | Result | Remaining work |
| --- | --- | --- |
| [D01.1, D02.1](https://github.com/acaprino/daodan/actions/runs/50759480082) at `2e3005453` | 14/14 inventory expectations and 23/23 readings matched | Reuse the same cases for repeatability and incremental scans |
| [D05.1](results/native.jsonl) | 9/10 direct calls confirmed and [10/10 omission pairs](https://github.com/acaprino/daodan/actions/runs/50768329243) distinguished | One ambiguous direct call. Eight dispatch sites lack alternatives and two require review in D05.2 |
| [D06.1](results/native.jsonl) | 5/5 routes, 0/3 pages and [0/3 listeners](https://github.com/acaprino/daodan/actions/runs/50759992311) found. No false fusions or extras at labelled sites | D06.2 needs to address the six missing sites |
| [D09.1](https://github.com/acaprino/daodan/actions/runs/50758576221) | 9/12 verdicts correct | Three public advisories on private selections confirmed by [Verify on `develop`](https://github.com/acaprino/daodan/actions/runs/50785960942). [D09.2](#d091--recorded-component-versions) corrects them: 12/12 |
| [D16.1](https://github.com/acaprino/daodan/actions/runs/50758576046) | 2/2 text controls passed, 0/3 binary archives blocked | Three expected failures for D16.2 |

The Step 3 and Step 4 measurements below predate W1. Join by case and exact project commit in
[cases.tsv](cases.tsv). Keep both the original run count and the number of unique projects.
[W0 passed for 0.0.7](w0.md) on 24 December. [W2 passed its preservation checks](w2.md#w2-verdict) on 22 December.
[W3](w3.md#exit-check-on-23-december-2026) and the W5 minimum product release remain open.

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

[W1's fourteen expectations](https://github.com/acaprino/daodan/blob/82dcf0e05/benchmarks/minimum-product/inventory.tsv)
join to [the pins](cases.tsv) by case. The [driver](inventory.py)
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
A dash means absent. Each reference row must have one result. Report mismatches by change and path.
The expectations come from the source, Git metadata and the
[Step 1 contract](../../docs/architecture/steps/01-list-files.md).

The first D03.2a fast runs at [`c013256a7`](https://github.com/acaprino/daodan/commit/c013256a764627cf4f88c1d64734d32791317c76)
supply independent observations for the four `original` rows. The three stored manifests report clean trees at
the selected commits. All four agree with the source labels. The later W1 run also confirmed all ten controlled variants.
The following command reads the original sites for the checked-out revision. The W2 reference adds Chalk.
`python -I -B benchmarks/minimum-product/inventory.py --snapshots /work/snapshots`.

| Project | Source | Observed inventory row | Observed exclusion | Read gap |
| --- | --- | --- | --- | --- |
| NormCap | `normcap/__init__.py` | Python | None | None |
| Linkding | `bookmarks/static/vendor/Readability.js` | Absent | Parent `bookmarks/static/vendor/` is vendored | None |
| GeoLibre | `useCommentTool.ts` | TypeScript | None | None |
| GeoLibre | `connect.toml` | Listed without language | None | None |

## D01.2 · Bundled sources and repeatability

On 21 December DR-D8 required keeping relevant libraries, JavaScript and CSS under `vendor/` and
`cache/`. The [W2 reference](inventory.tsv) preserves 13 controls, changes the expected outcome for
Linkding's `Readability.js` to listed JavaScript and adds Chalk's `supports-color/index.js`.
Both keep the `vendored` label. The original W1 score above used the earlier rule.

| Same 15 source extracts and controls | Unchanged | Linkding | Chalk | Total |
| --- | --- | --- | --- | --- |
| [Before, aba7f165a](https://github.com/acaprino/daodan/actions/runs/50790535609) | 13/13 | 0/1 | 0/1 | 13/15 |
| [After, 05fad9a4d](https://github.com/acaprino/daodan/actions/runs/50790876741) | 13/13 | 1/1 | 1/1 | 15/15 |

[Separate tests](../../tests/test_findings_perimeter.py) compare two walks and a rename, examine the
verified copy sent to the scanner and check declared dependencies without assuming installation.
The JavaScript extracts are pinned. The stylesheet and cache manifest are synthetic. These checks
establish what the readers can see. They do not measure runtime use or identify every bundled library.

### DR-D8 · Links through bundled files

Compare the stylesheet strategy's actual inputs with all eligible files in the eight saved Step 3
checkouts from [the module comparison](../stack-coverage/module-comparison.json), excluding its
four synthetic controls. Measure the same paths before and after the change, separately for scripts,
markup and sheets. Require evidence in at least two projects that the label alone removes files.
Count admission separately from resolving a reference. A path says nothing about authorship.

Use the recorded CSS parsers to check both ends of a link. Require the same sites when the file using a
class is labelled vendored. Keep package evidence on a copied sheet even if it is also a source of
links. An unreferenced file must never manufacture a use. A local copy alone cannot prove installation,
third-party ownership or execution. Leave the normal inventory exclusions in place.

Run `python -I -B benchmarks/minimum-product/bundled.py <work>/snapshots` on the snapshots
saved by [module_scan.py](../stack-coverage/module_scan.py) for the original and additional cases.
Keep the pinned checkouts in place. The script opens the snapshot with the stage's source checks and
calls the registered strategy. It launches neither a parser nor a build. Use the same script and inputs
on both revisions.

| Project | Offered at `8e6d6b3ca` | Scripts missing | Sheets missing | Offered at `0410a4dcb` | Eligible |
|---|---:|---:|---:|---:|---:|
| Atuin | 15 | 0 | 1 | 16 | 16 |
| Bottom | 2 | 0 | 0 | 2 | 2 |
| CTFd | 386 | 12 | 5 | 403 | 403 |
| GeoLibre | 3329 | 21 | 0 | 3350 | 3350 |
| Kuvasz | 7 | 7 | 4 | 18 | 18 |
| Linkding | 112 | 1 | 0 | 113 | 113 |
| NormCap | 1 | 0 | 0 | 1 | 1 |
| Paperless-ngx | 692 | 1 | 1 | 694 | 694 |
| Total | 4544 | 42 | 11 | 4597 | 4597 |

No markup input was missing. The fixed strategy has no missing or extra paths. These counts measure
the file list only. The [stage regressions](../../tests/test_codebase_map_css_stage.py) compare the
links using recorded parser responses. The Icons Kit recording is reused in the initial batch after
checking its source against the recorded text. Application execution and native link counts on the eight
projects remain unmeasured.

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

## D02.2 · Incremental readings

[The incremental comparison](test_incremental.py) places each of the 23 D02.1 texts and a stylesheet
under `vendor/`. An unchanged Python file with an import and a call in `internal/cache/` must produce a
cache hit. Edit the bundled file, rename it and delete it. Compare each published snapshot with a clean
read of the same tree. Require identical entries, inventory, exclusions, gaps and available call bindings
at all 72 checkpoints. Separately interrupt reading, parsing and validation. In all three cases the last
published database must remain byte-identical and readable. The suite reports one test per sequence
and one per interruption.

## D05.1 · Call sites

The [30 source labels](calls.tsv) join to [cases.tsv](cases.tsv) by case. Use the one-based line of
the called name, as in [Snapshot.callee](../../daodan/core/code_graph.py). The name disambiguates
calls on the same line. Each language contributes three independent sites.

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
call results assigned to fields as held values. The [paired controls](https://github.com/acaprino/daodan/actions/runs/50759992311)
found the direct handler and lost it after binding the receiver. Both probes stay outside the project score.

On the [native sample](results/native.jsonl), Noir preserved all five `GET /health` routes in Robot Shop
with their handlers. The three Node handlers have synthetic route names. The other two matched the labelled
function names. Neither native project had a false fusion or an extra entry at the labelled sites.

Next Subscriptions yielded no page at `/`, `/account` or `/signin`. The [lockfile](https://github.com/vercel/nextjs-subscription-payments/blob/bdd0813206e47e6b218d42f15a7976c8a0d3c3eb/pnpm-lock.yaml#L32-L34)
pins Next.js 14.2.3. The [reader](../../daodan/core/entry_points/nextjs.py) requests `next typegen`.
The [14.2.3 CLI](https://github.com/vercel/next.js/blob/v14.2.3/packages/next/src/bin/next.ts)
lacks that command. The [15.5.0 CLI](https://github.com/vercel/next.js/blob/v15.5.0/packages/next/src/bin/next.ts#L387)
includes it. The saved source state `ran` establishes that the reader ran. The record lacks the command's
exit status and diagnostic, so the precise failure in this run remains unverified. Since 26 December 2026 the
reader finds all three ([later result](w2.md#entries-d062)).

### W1 native measurements

The [records](results/native.jsonl) include each source revision, analyzer states, per-site outcomes,
network decisions and elapsed time. The first 12 records are the original sample at `534f7f00d`,
ordered by case. [Chi](https://modal.com/apps/alfio-caprino/main/ap-thIfQthStDkdeLwpotTiQQ)
ran first, then [the other 11 projects](https://modal.com/apps/alfio-caprino/main/ap-IsoZLYpY92lRbPxd0mCFT0).
All 12 drivers completed. The driver reported 3,821 seconds including setup, with 40 one-time network
approvals and one denial. GeoLibre's TypeScript index was fresh. Its Python and Kotlin analyses failed.
Atuin and Linkding had partial Python indexes outside their labelled calls.

The original comparison found nine direct matches. It missed Ardalis `AddLoggerConfigs` because
the expression starts on line 5 and the name is on line 6. [W1 measurements](https://github.com/acaprino/daodan/actions/runs/50768329243)
at `1a56a1828` located 20/20 labels in the pinned caller files. Only this call crossed lines.
The labels and product are unchanged. The last record is the [Ardalis retry](https://modal.com/apps/alfio-caprino/main/ap-uANuc3T8URhIYx0HajCRi4).
Use only its direct site to replace the lost observation. Count its dispatch site once, from the original run.
The retry took 182 seconds and repeated the same dispatch result. Across the 13 executions, 56 network
requests were allowed once and both requests to the link-local address were denied.

**9/10 direct calls** have the expected confirmed target. With partial C# coverage, the corrected
comparison found the expected `LoggerConfigs.cs` and the namesake under `MinimalClean` as candidates.
Neither was confirmed. NormCap's Python coverage was also partial, but its labelled direct call
was confirmed. The other eight labelled languages had fresh indexes.

| Project | Labelled language | Dispatch evidence |
| --- | --- | --- |
| Ardalis Clean Architecture | C# | Ten candidates for `SendEmailAsync`. Two expected implementations, their interface, and seven declarations from the separate MinimalClean and SampleToDo projects |
| Atuin | Rust | Only the `Importer.entries` trait declaration |
| chi | Go | Four `ServeHTTP` candidates. Both expected methods plus an example handler and a test middleware |
| cJSON | C | No target or candidates for the `allocate` function pointer |
| GeoLibre | TypeScript | Only the `MapEngine.fitBounds` interface declaration |
| JavaPoet | Java | Only the base `TypeName.emit` method |
| Klaxon | Kotlin | Only the `Converter.canConvert` interface declaration |
| Linkding | JavaScript | Only the empty base `init` method |
| NormCap | Python | Only the `HandlerProtocol.copy` declaration |
| tinyxml2 | C++ | Only the pure virtual `XMLNode.Accept` declaration |

Eight sites lack a candidate set. The other two retain `review-other-implementations`.
In chi the example registers its handler directly. The test passes a handler to middleware.
In Ardalis, lookalike methods in other namespaces need scope checks. No extra method is assumed
reachable solely because its signature matches. Keep both cases open for D05.2.

[Preview the selection](native.py) with `python -I -B benchmarks/minimum-product/native.py`.
The [launcher](modal_gate.py) reuses the [Step 4 VM](../module-discovery/modal_discovery.py).
It runs once per project, sequentially, with four CPUs, 16 GiB and a 3,600-second limit per driver.
The 10 projects with call labels stop at Step 5. The other two use discovery through Step 6 without
indexing. Project commands run only in Kiri. The analysis records one-time approvals of public hosts.
No test suites or application starts are requested.

The launcher starts Modal, which is no longer used: this command, from a clean checkout, waits for its
[conversion](../../docs/backlog.md#8-prove-che-aspettano-la-conversione-da-modal).

```sh
uv run --no-project --no-build --with 'modal[api-proxy-support]' modal run benchmarks/minimum-product/modal_gate.py --out /work/w1
```

If the Cloud proxy signs the connection, set `MODAL_EXTRA_CA_CERT_FILE` to its supplied CA file
(`$CODEX_PROXY_CERT` in this session). Keep certificate verification enabled.
Results are saved as `<out>/<Daodan revision>/<case>.json`. Existing files are skipped. To retry a failed
project alone, keep its original record and use `--only <case>` with another output directory. Review every
pending or blocked site separately. A completed VM does not establish a correct target or handler.

### W2 native call comparison

Freeze the same ten pins, twenty call labels and admissible targets as W1. The clean baseline
is the original run with the single C# direct-site correction described above. In a disposable
checkout, check the Git blob and prepend one newline to each distinct caller file. Shift
caller and target labels only in those files. Collect a new native index through Step 5
once per project. Keep the nine confirmed direct targets, report every lost or missing
one, and review the ten dispatch claims separately. A declaration does not prove which
body ran. Keep the ten absent-document probes outside the score.

Record actual analyzer states and gap kinds. Also read the same native edges and holes
in a separate store with the labelled language's coverage lowered to partial. This control
exercises the reader in isolation. It cannot demonstrate a failed dependency restore.
The [driver](edited_calls.py) records hashes of the modified files and separate control results.
The [fixture](test_edited_calls.py) verifies the shift and the two independent stores.

The comparison uses the same launcher and waits with it.

```sh
uv run --no-project --no-build --with 'modal[api-proxy-support]' modal run benchmarks/minimum-product/modal_gate.py --edited --out /work/w2-calls
```

Four VMs at most run concurrently, each with four CPUs, 16 GiB and a total timeout of one
hour including the two-minute shutdown margin. Each project reserves a marker before VM
creation under `<out>/<Daodan revision>/edited`. Keep that directory for the entire comparison.
An interrupted or failed observation keeps its slot. Never repeat a paid slot automatically.
When the original client stops, [check its live process](../module-runtime/README.md#recovering-a-live-benchmark)
with the IDs in the private launcher log.

The [ten results](results/native-edited.jsonl) retain both views and the network decisions.
The [interface check](results/native-interfaces.jsonl) uses a separate output directory
and adds `--only klaxon,javapoet,ardalis-cleanarchitecture` after correcting the reader.
[Compare the results](w2.md#native-indexes-after-the-edit) by pinned call, including
the line shifts for declarations and candidate implementations.

### Declaration controls

On the same pins as the call comparison, check the [four declarations](interfaces.tsv)
at their source locations. Require the bodyless interface method and a method with a body
to have distinct target kinds in each of two projects. Check the original parser before
changing the shared semantic reader. Recheck the three direct targets from [calls.tsv](calls.tsv)
in C#, Java and Kotlin. Keep this source-only comparison separate from native index generation
and observed dispatch.

## D07.1 · Pilot

The [five project targets](../module-runtime/README.md#d071--base-pilot-targets-before-execution)
separate commands reported by the project, proposed commands and unlabelled goals.
The [pilot](pilot.md) keeps the original runs and the comparisons. In the
[additional desktop check](pilot.md#reading-and-using-a-desktop-window-on-23-december-2026),
enable exploration and check each window separately. Two windows returned zero controls,
two visits stopped when another window appeared, and one visit recorded a press despite a failing suite.

## D08.1 · Two flows from the gesture to the effect

[The steps](flows.tsv) follow one write per project from the gesture to the stored data. They were read from
the source at the [pinned commits](cases.tsv) before any run. The `flow` column holds the flow's name in
`examples/<case>/system.json`.

| Project | Gesture | Call | Handler | Confirmation | Effect |
| --- | --- | --- | --- | --- | --- |
| Robot Shop | **Add to cart** on Stan, twice | `GET /api/cart/add/{cart}/STAN-1/1` | `cart/server.js:139` | Added to cart | Cart in Redis and total in the menu, €67.00 and then €134.00 |
| Linkding | **Save and close** in the new bookmark form | `POST /bookmarks/new` | `bookmarks/views/bookmarks.py:222` | You can now close this window. | One row in `bookmarks_bookmark`, shown in the list |

Every row cites a line (`site`), the text on it (`has`) and the `condition` for success. The other columns
are what a later run compares.

| Column | Meaning |
| --- | --- |
| `turn` | `0` prepares the run, `1` and `2` are the gestures, `-` holds for every gesture |
| `proof` | `source` when the line settles the step for any run that reaches it. `browser`, `service` or `store` when a run has to observe it there |
| `observe`, `expected` | What the run reads and the value it must find. Page readings use a CSS selector, trimmed. Requests give the address and then the fields of the answer |
| `control` | The same reading in the negative control. `=` means as expected and `-` means nothing to read. A `fault` row serves the control alone. It holds the command to send, or the reading that shows the fault took hold |

Read `{cart}` at step 3. Pick a new `{run}` for each run, then use `https://bookmark.invalid/{run}` as `{url}` and
`Flow {run}` as `{title}`. Sign in to Linkding with a test account. Never record its password, cookie or form token.

**Where the total comes from.** The catalogue's seed gives Stan a price of 67 (`mongo/catalogue.js:15`). The cart
service copies that price (`cart/server.js:187`), multiplies it by the quantity on the article's one row (line 338)
and sums the rows (line 349). Two additions make 134, so the amounts in the original card agree with the source.
The 20% tax is already inside the total, 11.17 and then 22.33. Shipping is added at a later step. The page adds
the euro sign and the decimals.

### Decision rule for the flows

- A flow is verified when a run on the pinned commit observes every value of `expected`, in step order. Values
  from two runs never add up.
- A missing observation leaves the flow open at that step. A confirmation never stands in for an effect.
- A control counts only when its `setup` and `fault` rows hold and the confirmation appears. Its effects must then
  read as in `control`, and Daodan must keep the gap and not call the flow verified.
- Require 2/2 flows and 2/2 controls.

### Negative controls

Each control repeats the gestures in a separate run with new data. The project's code stays unchanged.

- **Robot Shop loses an update.** On the product page turn the browser's cache off, send Redis `CLIENT PAUSE 5000`
  and press the button twice without waiting. Redis [answers the queued reads](https://redis.io/docs/latest/commands/client-pause/)
  when the pause ends, so both additions start from the same empty cart and each writes 67. Both gestures are
  confirmed. The menu and Redis hold one article instead of two. With its cache on, Chromium
  [keeps the second request waiting](https://www.chromium.org/developers/design-documents/network-stack/http-cache/)
  for the first, and the total would reach 134.
- **Linkding loses the row.** After the migrations add the trigger of step 4 to the test database. SQLite
  [returns the new id](https://www.sqlite.org/lang_returning.html) whatever the trigger does next. The second save
  finds no row and [inserts again](https://github.com/django/django/blob/6.0.7/django/db/models/base.py#L1127),
  with the same end. The view still redirects to the closing page. The list and the table never show the bookmark.

### Before a run

Robot Shop loads AngularJS from `ajax.googleapis.com` (`web/static/index.html:66`), so allow that host once. Start
from `/`, because nginx answers a direct visit to `/product/STAN-1` with 404 and a reload starts another cart.
On Linkding keep the default SQLite database and avoid the `linkding-plus` image, which turns snapshots on.
The form looks up the address when it opens. The reserved `.invalid` domain never resolves, and the title is
already filled in.

[D11.3 and D08.3 results](web-flows.md) · 22 December 2026. Both guided paths reached their stored effect.
Both negative controls displayed the confirmation while losing the effect. The first attempt to trigger the
cart race did not overlap the reads. The record preserves it alongside the successful retry.
The [20-call comparison](w4-calls.md) uses the separate W2 and W3 panel.

[Static controls](static_controls.py) require every cited line to hold its text. The
[test](test_flows.py) checks that each control keeps the confirmation and loses the effect, and tries the trigger
on an empty table.

```sh
python -m pytest --noconftest benchmarks/minimum-product/test_flows.py -q
```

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
with certainty, and D09.2 keeps this uncertainty where the inventory lacks that proof.

Until D09.2 only that exact false match was an expected failure. [The rerun](https://github.com/acaprino/daodan/actions/runs/50759039583) reported three expected failures.
[Verify on `develop`](https://github.com/acaprino/daodan/actions/runs/50785960942) at `82dcf0e05` passed on Linux
and Windows. The Linux group including these cases reported 234 passed, 23 deselected and 3 expected
failures. This closes the D09.1 measurement at 9/12.

D09.2 passes all 12 without expected failures. The three private selections stay in the inventory as
`unsupported_source`, with their registry, and get no public advisory. The other nine verdicts are the same.

### DR-D17 · Offline comparison

We checked the published interfaces against the twelve cases above. This is a design comparison.
We did not run a second scanner or measure its accuracy or speed.

OSV-Scanner can take a [custom lockfile](https://github.com/google/osv-scanner/blob/6f4e47f5c69ad0a59eb54a1a500ee6266390ceeb/docs/supported_languages_and_lockfiles.md#custom-lockfiles)
made from an existing inventory. Its [offline mode](https://github.com/google/osv-scanner/blob/6f4e47f5c69ad0a59eb54a1a500ee6266390ceeb/docs/offline-mode.md)
can use preloaded per-ecosystem archives without sending package details to a service.
This avoids a second checkout scan. The archives would need to agree with the edition
used for the rest of the report. The tool would also make its own range comparisons.

For each ecosystem above, project the affected and private controls onto the documented
package tuple of ecosystem, name and version. Both inputs in each pair are identical.
No matcher given just those inputs and the same catalog can distinguish their origins.
An adapter would still have to check origin evidence before export, keep the skipped
sites, and join results back to the correct modules.

Keep the [shared matcher and catalog](../../docs/adr/2026-12-13-check-dependencies-against-one-verified-local-edition.md).
For D09.2, test the same public and private coordinate in different modules together.
Withhold the public verdict where the recorded origin is insufficient and keep the reason.
`test_one_release_from_two_sources_is_checked_only_where_it_is_the_public_one` does it for the three ecosystems.
Revisit the alternative if it can use the same edition and comparison rules while preserving
site evidence. The twelve baseline verdicts remain unchanged by this decision.

## D10.1 · Isolation

The [host program inventory and runtime matrix](isolation.md) identify existing tests and the missing
witnesses to obtain in D10.2. No network setting changes as part of this inventory.
The [Linux replay and Kiri interruption](isolation.md#d102-results-on-linux) cover
the host launch paths and active preparation. Windows lifecycle checks remain open.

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
In D16.1 the missing binary refusal was an expected failure. File-type labels do not establish that an archive
was sent. Logs, reports and exports were unmeasured by these five cases. No rule, catalog pin or upstream
adapter changed.

[Secret catalog](https://github.com/acaprino/daodan/actions/runs/50758576046) on `f3a56e103` exercised all five cases.
Both text controls passed. The three PKCS#12 archives still reached the read boundary without a refusal.
The synthetic cases measure that decision only. The intake report recorded no added, removed or changed
rules. Both generated files matched the repository.

### D16.2 · The same formats at every channel

The guard now refuses the three archives, and the review page shows no line of one. The
[channel tests](../../tests/test_secrets_channels.py) follow each format through prompts, MCP source, logs, the
review page, the project file and its exports. The
[results and the formats still uncovered](../secret-detection/README.md#each-format-at-each-channel-21-december-2026)
are in the secret detection benchmark.

### D16.3 · Repeat on the labelled projects

[Across the same 80 projects](../secret-detection/README.md#d163--detection-after-the-key-store-change-22-december-2026)
Daodan found 39 of 40 provider groups, up from 36, with zero detections among 159 non-secrets.
All three gains were PKCS#12 stores. The remaining group duplicates a text credential under another span.

### D16.4 · Values given in the conversation across the protected channels

**Example.** Ada types her test database password in the App conversation so a module can start in Kiri. Daodan stores the secret encrypted in her password-locked vault, masks it as `[user:<VARIABLE>]` in container logs and gaps, and leaves zero clear-text bytes in `attempts.jsonl`, prompts, HTML reports, `.daodan` files or password-protected copies.

The [channel suite](../../tests/test_secrets_channels.py) (`test_a_value_given_in_the_conversation_never_leaves_any_channel_or_sealed_file_in_clear`) follows both D16.2 text canaries and an opaque conversation-only value from [`start_dialogue.explore`](../../daodan/core/dynamic/start_dialogue.py) through the sealed vault, `ui-dialogue.json`, container `execute.log`, run records, [`attempts.jsonl`](../../daodan/core/dynamic/recipe.py), model prompts, HTML review reports, `.daodan` files, plain copies, visual exports and password-protected `.daodan` copies. In [Verify on Linux](../../.github/verify.json) it runs alongside the four dedicated component suites:

- [`tests/test_vault.py`](../../tests/test_vault.py) — scrypt + AES-GCM vault sealing, password unlocking across machines and migration from legacy plain files.
- [`tests/test_app_dialogue.py`](../../tests/test_app_dialogue.py) — App HTTP dialogue routes, masked secret replies and vault unlock during an active analysis.
- [`tests/test_start_dialogue.py`](../../tests/test_start_dialogue.py) — pre-start and post-stop variable prompts, login retry bounds and no clear-text leak in `ui-dialogue.json` or outcomes.
- [`tests/test_protected_copy.py`](../../tests/test_protected_copy.py) — password-protected `.daodan` copies (`project_save` / `project_unlock`), no clear-text scratch copy on disk and desktop restart re-lock.

## D28.6 · Single candidate measurement at `fa44b825f` (24 December 2026)

**Example.** Ada runs every promise of the minimum-product scorecard on one frozen commit of `develop` instead of combining historical commits. Six rows hold, while three uncover a Java 27 pre-map defect, an `lldap` 1,800-second timeout, and two `F8` / `system_map` regressions, so the release stops before `D28.5` with each defect routed under `DR-D28`.

Frozen candidate commit: [`fa44b825fc433c6ef55349ce79f1f63f29440716`](https://github.com/acaprino/daodan/commit/fa44b825fc433c6ef55349ce79f1f63f29440716) (`fa44b825f`), with [Verify on `develop`](https://github.com/acaprino/daodan/actions/runs/51672056225) green (`plan`, `linux`, `windows`) before the paid runs started. Every row below carries numerator, denominator, stated limit (`DR-D26`), candidate commit and run reference on that single revision. No product or test code was modified during `D28.6`.

### Candidate scorecard at `fa44b825f`

| Promise | Measure | Candidate result (`num / den`) | Stated limit (`DR-D26`) | Commit | Run reference | Status |
| --- | --- | --- | --- | --- | --- | --- |
| 1 · Installs | Wheel and portable Windows zip at the release version, automated WebView2 window recovery driver | `0 / 2` candidate packages built (`2 / 2` W0 `0.0.7` baseline; `window-recovery.mjs` restored in `release.yml`) | Candidate pre-release `dev-<commit>` not started in `D28.5` while W2, W3 and W4 gates have open `DR-D28` regressions | `fa44b825f` | [Verify `51672056225`](https://github.com/acaprino/daodan/actions/runs/51672056225) · [W0 `0.0.7`](w0.md) | Pending `D28.5` |
| 2 · Understands structure | Inventory (`DR-D8`), whole/partial readings, incremental checkpoints and interrupted snapshots | `15 / 15` inventory · `23 / 23` readings · `72 / 72` incremental · `3 / 3` interruptions | Synthetic and pinned source extracts; 1 unit test added in `e7bbd476e` (`SnapshotSplitTests.test_meta_changeset_records_git_head_from_git_commit`) fails outside Verify (`R-0023`) | `fa44b825f` | [`ap-GxbmNKm7prgDh9SeYUaHHo`](https://modal.com/apps/alfio-caprino/main/ap-GxbmNKm7prgDh9SeYUaHHo) · [`ap-01RilqIsf9VYtNX3OhHQCj`](https://modal.com/apps/alfio-caprino/main/ap-01RilqIsf9VYtNX3OhHQCj) | Green (meter) / `R-0023` |
| 2 · Understands structure | Stack pins, 45 full module maps against today's `examples/` (`DR-D25`), file ownership and entry sites | `234 / 234` stack pins (`14 / 14` module P, `14 / 26` R) · `45 / 45` full runs (`15 / 15` identical) · `317 / 397` unit P · `317 / 329` unit R · `587 / 700` link P · `587 / 786` link R · `21,512 / 21,825` files · `5 / 5` routes · `3 / 3` listeners · `0 / 3` Next `14.2.3` pages | Next `< 15.5.0` lacks `next typegen` (`0/3` pages); 25 module stack labels pending; **`actual` lost 2 Android Gradle units (`17/18 -> 15/18`), 1 edge (`31/31 -> 30/31`) and 22 file owners (`13 -> 35`)** due to `container_runner.py` running Gradle on `mise` `java@latest` (JDK 27, class file `71`, `R-0017`) | `fa44b825f` | [`ap-6YvaKCLZkVIj3srHNz0mUQ`](https://modal.com/apps/alfio-caprino/main/ap-6YvaKCLZkVIj3srHNz0mUQ) · [`candidate-final.jsonl`](../module-discovery/w2/candidate-final.jsonl) · [`ap-01RilqIsf9VYtNX3OhHQCj`](https://modal.com/apps/alfio-caprino/main/ap-01RilqIsf9VYtNX3OhHQCj) | **Red (`R-0017`, W2 non-regression)** |
| 5 · States uncertainty | Same 20 calls across W2–W4, omission controls, interface controls and false certainties | `20 / 20` assessed · **`0 / 20` false certainties** in W2, W3 and W4 · `10 / 10` omissions · `7 / 7` interfaces · static concrete `7 / 20` (`7/10` direct) · dynamic `4 / 20` (`2/10` direct, `2/10` dispatch) · W4 union `9 / 20` (`7/10` direct, `2/10` dispatch) | `atuin` and `geolibre` dynamic runs stay declared gaps at `3,480 s` (`DR-D25`); **`javapoet` and `klaxon` lost 4 static and 4 dynamic sites** to the same `container_runner.py` JDK 27 pre-map failure (`R-0017`), and `ardalis-cleanarchitecture` `FunctionalTests` stayed `not_started` (`1` dynamic site) | `fa44b825f` | [`ap-rRQSiJVDi3cKntwg5uUI5y`](https://modal.com/apps/alfio-caprino/main/ap-rRQSiJVDi3cKntwg5uUI5y) · [`ap-FTAqkBKjqSZYF6IcvzSsZL`](https://modal.com/apps/alfio-caprino/main/ap-FTAqkBKjqSZYF6IcvzSsZL) · [`ap-GxbmNKm7prgDh9SeYUaHHo`](https://modal.com/apps/alfio-caprino/main/ap-GxbmNKm7prgDh9SeYUaHHo) | **Red (`R-0017`, preservation)** |
| 3 · Runs safely | Five-project `base-1` pilot, separate active desktop visit, and D10.1/D10.2 host & Kiri transparent-gateway isolation | `3 / 15` suites passed · `1 / 6` launch verified (`4 / 6` observed; `1` active press on NormCap) · `10 / 10` Kiri smoke (`0` breaches, `0` unauthorized approvals) · `354 / 354` real host trap checks (`0` host markers) | Automatic `base-1` runs without model, user secrets or exploration; **`lldap` hit the `1,800.6 s` Kiri timeout (`exit -1`) twice (`R-0018`)** vs `1,062.0 s` `ran` at `6b2966fe0`, and `paperless-ngx` backend pytest (`T3`) still picked Python `3.15.3` (`exit 4`, `R-0019`) | `fa44b825f` | [`ap-8jkHCuz83HZz0McciItcKH`](https://modal.com/apps/alfio-caprino/main/ap-8jkHCuz83HZz0McciItcKH) · [`ap-HZvzNoI5K5iz1uXHXhEj7i`](https://modal.com/apps/alfio-caprino/main/ap-HZvzNoI5K5iz1uXHXhEj7i) · [`ap-sxlcwutkMZQisEsPwr9CaD`](https://modal.com/apps/alfio-caprino/main/ap-sxlcwutkMZQisEsPwr9CaD) · [`ap-8BnXtkxGq8L6PZIntR0gZK`](https://modal.com/apps/alfio-caprino/main/ap-8BnXtkxGq8L6PZIntR0gZK) · [`ap-fvnTZCiHzAnAM78M9rsp6l`](https://modal.com/apps/alfio-caprino/main/ap-fvnTZCiHzAnAM78M9rsp6l) | **Red (`R-0018`, `R-0019`)** |
| 4 · Shows a real flow | Guided gesture → handler → stored effect chains and paired negative controls (`DR-D26`) | `2 / 2` complete guided flows (`linkding`, `robot-shop`) · `2 / 2` negative controls (`0 / 2` spurious effects) | **Guided proof (`DR-D26`):** starts, sign-in, gestures, fault injection and storage checks come from the benchmark driver; ordinary unguided exploration does not reach these two gestures | `fa44b825f` | [`ap-3gGbUQk1Bx0DADW5Yx7mCn`](https://modal.com/apps/alfio-caprino/main/ap-3gGbUQk1Bx0DADW5Yx7mCn) · [`ap-yMCRiOyNJ3aJl3SvB1sHUh`](https://modal.com/apps/alfio-caprino/main/ap-yMCRiOyNJ3aJl3SvB1sHUh) · [`web-flows.jsonl`](results/web-flows.jsonl) | Green |
| 5 · States uncertainty | Advisory verdicts (npm, PyPI, crates.io), historical secret masking/refusals, labelled corpus and conversation values (`D16.4`) | `12 / 12` advisory verdicts · `5 / 5` masking & refusal controls (`3 / 3` binary PKCS#12 refusals) · `39 / 40` corpus provider groups (`0 / 159` false positives) · `11 / 11` conversation channel & sealed-file controls with `0 / 11` clear-text leaks (`D16.4`) | Only npm, PyPI and crates.io enter advisory checks (private registries withheld as `unsupported_source`); corpus recall is `44 / 116` individual secrets across `39 / 40` provider groups; 23–24 Dec AI/recipe/vault/protected-copy features remain unmeasured outside `D16.4` (`DR-D27`) | `fa44b825f` | [`ap-01RilqIsf9VYtNX3OhHQCj`](https://modal.com/apps/alfio-caprino/main/ap-01RilqIsf9VYtNX3OhHQCj) · [Verify `51672056225`](https://github.com/acaprino/daodan/actions/runs/51672056225) | Green |
| 5 · States uncertainty | Gaps with a cause (`DR-D26`), App / CLI / MCP agreement on shared requests, and in-scope review findings (`D28.2` + 24 Dec deep review) | `827 / 827` (`100%`) structured gaps explained (`738` on the 15 first module maps [`257` `module_gaps` + `481` `premap.gaps`], `74` on `pilot-base` [`4` + `59` + `11`] and `15` on `pilot-desktop` [`2` + `11` + `2`]; `2,214 / 2,214` across all 45 module runs; `246 / 246` typed call-panel gap counts [`224` edited + `22` observed]) · `6 / 6` (`100%`) App/CLI/MCP parity checks on shared requests (`D15.2`) · `79 / 89` in-scope `D28.2` markers green (`3 / 3` W7 `F10` `xfail`) · `111 / 115` 24-Dec review tests green | App-only actions (vault unlock, conversation dialogue, window recovery) stay outside shared CLI/MCP parity (`DR-D26`); `lldap`'s two `1,800 s` VM timeouts (`exit -1: `, `R-0018`) terminate before emitting structured gaps; **open regressions and stale fixtures outside Verify:** `F8` host-review loop (`R-0021`), `system_map._reachable` `KeyError` (`5` tests in `test_map_refused_answers.py`, `R-0022`), `4` 24-Dec review unit tests (`R-0023`), and `Kiri` / mock fixtures not updated for PR #221, PR #229 and `D28.3` (`R-0020`) | `fa44b825f` | [`ap-0hdZCQNDFnpf8Dte1FL4Rt`](https://modal.com/apps/alfio-caprino/main/ap-0hdZCQNDFnpf8Dte1FL4Rt) · [`ap-01RilqIsf9VYtNX3OhHQCj`](https://modal.com/apps/alfio-caprino/main/ap-01RilqIsf9VYtNX3OhHQCj) · [`ap-Xt41O43zW7Qg1ieg8SfaCl`](https://modal.com/apps/alfio-caprino/main/ap-Xt41O43zW7Qg1ieg8SfaCl) · [`ap-d05ErfVZwXOhrXgfM2jqCq`](https://modal.com/apps/alfio-caprino/main/ap-d05ErfVZwXOhrXgfM2jqCq) · [findings.md](findings.md#d286--candidate-execution-of-d282-and-24-december-review-tests-at-fa44b825f) | **Red (`R-0020`–`R-0023`)** |

### Non-Kiri findings execution time (criterion 3, for `Verify`)

Running all ten non-Kiri `tests/test_findings_*.py` files (`test_findings_perimeter.py`, `test_findings_premap.py`,
`test_findings_ci.py`, `test_findings_ci_conditions.py`, `test_findings_system_packages.py`,
`test_findings_environment.py`, `test_findings_outcomes.py`, `test_findings_reuse.py`,
`test_findings_selection.py`, `test_findings_pipeline.py` with `-k 'not real_kiri' -q --durations=0`) on a single
Modal Linux container ([`ap-0hdZCQNDFnpf8Dte1FL4Rt`](https://modal.com/apps/alfio-caprino/main/ap-0hdZCQNDFnpf8Dte1FL4Rt))
executed **273 tests in `24.72 s` of pytest time** (`271 passed, 2 failed, 12 deselected`). Adding
`tests/test_findings_model_tasks.py` (`45` tests including the `3` W7 `F10` `xfail`) brings the complete 11-file
non-Kiri `test_findings_*.py` set to ~`28 s` on Linux (`< 10 s` with `-n auto`), light enough to enter `.github/verify.json`
`linux` once the two stale test doubles and `F8` regression are fixed under `DR-D28`.

### Full cost of `D28.6` (criterion 4)

All runs executed on 24 December 2026 against frozen commit `fa44b825fc433c6ef55349ce79f1f63f29440716`, with zero LLM calls:

| Launch | Modal run | Kind | VM / container seconds | Inner Kiri seconds (minutes) |
| --- | --- | --- | ---: | ---: |
| 45 full module maps (`15 × 3`, `--parallel 4`) | [`ap-6YvaKCLZkVIj3srHNz0mUQ`](https://modal.com/apps/alfio-caprino/main/ap-6YvaKCLZkVIj3srHNz0mUQ) | Kiri VMs (45) | `8,130.00` | `7,546.90` (`125.78` min) |
| Five-project automatic pilot (`base-1`) | [`ap-8jkHCuz83HZz0McciItcKH`](https://modal.com/apps/alfio-caprino/main/ap-8jkHCuz83HZz0McciItcKH) | Kiri VMs (5) | `3,503.80` | `3,318.60` (`55.31` min) |
| Single-case retry `--only lldap` (`base-1`) | [`ap-HZvzNoI5K5iz1uXHXhEj7i`](https://modal.com/apps/alfio-caprino/main/ap-HZvzNoI5K5iz1uXHXhEj7i) | Kiri VM (1) | `1,815.30` | `1,800.60` (`30.01` min) |
| Separate active desktop pilot (`alacritty,normcap`, `KIRI_EXPLORE=1`) | [`ap-sxlcwutkMZQisEsPwr9CaD`](https://modal.com/apps/alfio-caprino/main/ap-sxlcwutkMZQisEsPwr9CaD) | Kiri VMs (2) | `761.80` | `761.80` (`12.70` min) |
| 20 calls · edited native indexes (`10` projects) | [`ap-rRQSiJVDi3cKntwg5uUI5y`](https://modal.com/apps/alfio-caprino/main/ap-rRQSiJVDi3cKntwg5uUI5y) | Kiri VMs (10) | `3,517.00` | `3,517.00` (`58.62` min) |
| 20 calls · observed suites (`8` projects; `atuin` & `geolibre` omitted per `DR-D25`) | [`ap-FTAqkBKjqSZYF6IcvzSsZL`](https://modal.com/apps/alfio-caprino/main/ap-FTAqkBKjqSZYF6IcvzSsZL) | Kiri VMs (8) | `967.00` | `967.00` (`16.12` min) |
| W4 guided web flow + control · `linkding` | [`ap-3gGbUQk1Bx0DADW5Yx7mCn`](https://modal.com/apps/alfio-caprino/main/ap-3gGbUQk1Bx0DADW5Yx7mCn) | Kiri VM (1) | `77.93` | `77.00` (`1.28` min) |
| W4 guided web flow + control · `robot-shop` | [`ap-yMCRiOyNJ3aJl3SvB1sHUh`](https://modal.com/apps/alfio-caprino/main/ap-yMCRiOyNJ3aJl3SvB1sHUh) | Kiri VM (1) | `95.56` | `94.00` (`1.57` min) |
| D10.2 Kiri & transparent-gateway smoke (`CONTAINER`) | [`ap-8BnXtkxGq8L6PZIntR0gZK`](https://modal.com/apps/alfio-caprino/main/ap-8BnXtkxGq8L6PZIntR0gZK) | Kiri VM (1) | `43.89` | `43.89` (`0.73` min) |
| W3 Kiri findings · `CI_PACKAGES` (`normcap`, `healthchecks`) | [`ap-lkPnBwET84EVbiZ7lQb5pR`](https://modal.com/apps/alfio-caprino/main/ap-lkPnBwET84EVbiZ7lQb5pR) | Kiri VM (1) | `206.65` | `206.65` (`3.44` min) |
| W3 Kiri findings · `DOTENV` | [`ap-3eBLtHl454JORZeM0JJnb1`](https://modal.com/apps/alfio-caprino/main/ap-3eBLtHl454JORZeM0JJnb1) | Kiri VM (1) | `59.50` | `59.50` (`0.99` min) |
| W3 Kiri findings · `MODULE_RUNTIME` (`ci`, `execution`, `requirements`, `selection`, `w3_controls`) | [`ap-d05ErfVZwXOhrXgfM2jqCq`](https://modal.com/apps/alfio-caprino/main/ap-d05ErfVZwXOhrXgfM2jqCq) | Kiri VM (1) | `1,166.50` | `1,166.50` (`19.44` min) |
| **Subtotal · Kiri VM sandboxes** | **12 runs (77 VMs)** | **4 CPU, 16 GiB VM** | **`20,344.93` s (`339.08` min)** | **`19,559.44` s (`325.99` min)** |
| W1/W2 static meters (`reading`, `inventory`, `static_controls`, `registry_build`) | [`ap-GxbmNKm7prgDh9SeYUaHHo`](https://modal.com/apps/alfio-caprino/main/ap-GxbmNKm7prgDh9SeYUaHHo) | Regular container | `65.00` (`103.2` wall) | — |
| D10.1/D10.2 host isolation & proxy suites | [`ap-fvnTZCiHzAnAM78M9rsp6l`](https://modal.com/apps/alfio-caprino/main/ap-fvnTZCiHzAnAM78M9rsp6l) | Regular container | `136.83` | — |
| Non-Kiri findings (`10` files, `--durations=0`) | [`ap-0hdZCQNDFnpf8Dte1FL4Rt`](https://modal.com/apps/alfio-caprino/main/ap-0hdZCQNDFnpf8Dte1FL4Rt) | Regular container | `24.72` | — |
| Scorecard & 24-Dec review suites (part 1) | [`ap-01RilqIsf9VYtNX3OhHQCj`](https://modal.com/apps/alfio-caprino/main/ap-01RilqIsf9VYtNX3OhHQCj) | Regular container | `211.22` | — |
| Remaining 24-Dec review & W4 map suites (part 2) | [`ap-Xt41O43zW7Qg1ieg8SfaCl`](https://modal.com/apps/alfio-caprino/main/ap-Xt41O43zW7Qg1ieg8SfaCl) | Regular container | `268.92` | — |
| **Total · All `D28.6` Modal runs** | **17 runs** | **VM + regular** | **`21,051.62` s (`350.86` min)** | **`19,559.44` s (`325.99` min; pilot `base-1` + retry `85.32` min)** |

### DR-D28 targeted recheck at `b01b7dc80` (25 December 2026)

All seven candidate findings (`R-0017`–`R-0023`) were fixed under `DR-D28` in PR [#236](https://github.com/acaprino/daodan/pull/236) (`0be3b798f`) and PR [#237](https://github.com/acaprino/daodan/pull/237) (`b01b7dc80`), verified on Ubuntu/Windows CI ([`51753086182`](https://github.com/acaprino/daodan/actions/runs/51753086182) `503/503` across all 18 touched non-Kiri suites, [`51754452913`](https://github.com/acaprino/daodan/actions/runs/51754452913), [`51770510967`](https://github.com/acaprino/daodan/actions/runs/51770510967)), and re-measured only on the affected Modal cases (original `fa44b825f` records preserved alongside the new `2026-12-25-dr-d28` receipts):

| Finding | Updated candidate measure | Commit / PR | Verification reference | Status |
| --- | --- | --- | --- | --- |
| `R-0017` · Modules (`actual`) | `3 / 3` identical runs (`18 / 18` units, `100%` in-scope recall, `31 / 31` edges, `0` wrong in-scope files; `132 / 132` gaps explained) -> 45-run panel restored to `319 / 399` unit P, `319 / 329` unit R, `588 / 701` link P, `588 / 786` link R, `21,534 / 21,825` files | `7644a8117` (PR #236) | [`ap-USwujhjMlwymCuMqP4rXZf`](https://modal.com/apps/alfio-caprino/main/ap-USwujhjMlwymCuMqP4rXZf) · [`candidate-recheck-2026-12-25-actual.json`](../module-discovery/w2/candidate-recheck-2026-12-25-actual.json) | **Closed (Green)** |
| `R-0017` · 20 calls (`javapoet`, `klaxon`) | Static `fresh` on both (`9 / 10` direct confirmed concrete, `0 / 20` false certainties); dynamic `confirmed` on both (`6,026` sites on `javapoet`, `1,779` on `klaxon` -> `8 / 20` dynamic [`4/10` direct, `4/10` dispatch], W4 union `13 / 20` [`9/10` direct, `4/10` dispatch]) | `7644a8117`, `6c9ade980` -> `b01b7dc80` (PR #236, #237) | [`ap-vhO4NgP8r3eoEzRAzI7uen`](https://modal.com/apps/alfio-caprino/main/ap-vhO4NgP8r3eoEzRAzI7uen) · [`ap-a0QJEUizYT7a2KBPDjKdbL`](https://modal.com/apps/alfio-caprino/main/ap-a0QJEUizYT7a2KBPDjKdbL) · [`native-edited-2026-12-25-dr-d28.jsonl`](results/native-edited-2026-12-25-dr-d28.jsonl) · [`observed-calls-2026-12-25-dr-d28.jsonl`](results/observed-calls-2026-12-25-dr-d28.jsonl) | **Closed (Green)** |
| `R-0018` · Pilot `lldap` | `state: ran` in `1,939.8 s` (`dynamic-callgrind-rust` `170 passed / 5 failed` on `rustc 1.91.0`, `4 / 4` starts accounted, `36 / 36` gaps explained) | `7644a8117` (PR #236) | [`ap-pNwRSOIL6PHkAJuvcoPvup`](https://modal.com/apps/alfio-caprino/main/ap-pNwRSOIL6PHkAJuvcoPvup) · [`pilot-2026-12-25-dr-d28.jsonl`](results/pilot-2026-12-25-dr-d28.jsonl) | **Closed (Green)** |
| `R-0019` · Pilot `paperless-ngx` | `state: ran` in `1,160.9 s` (`src-ui ready` + `3 / 3` UI suites passed; backend `dynamic-record-python` `state: ran` on Python `3.14.6` with `3,996 passed, 141 failed, 13 skipped`; `40 / 40` gaps explained) | `7644a8117` (PR #236) | [`ap-pNwRSOIL6PHkAJuvcoPvup`](https://modal.com/apps/alfio-caprino/main/ap-pNwRSOIL6PHkAJuvcoPvup) · [`pilot-2026-12-25-dr-d28.jsonl`](results/pilot-2026-12-25-dr-d28.jsonl) | **Closed (Green)** |
| `R-0020` · Stale Kiri & unit fixtures | `503 / 503` across all 18 touched non-Kiri suites on Ubuntu CI; `6 / 6` `test_kiri_dotenv.py` (`86.6 s`); `46 / 46` `test_findings_execution.py` + `test_findings_selection.py` (`45/46` + `1/1` dialog fix `62.4 s`) | `0be3b798f`, `b01b7dc80` (PR #236, #237) | [Verify `51753086182`](https://github.com/acaprino/daodan/actions/runs/51753086182) · [`ap-i7w9buzwWVmXgFi8kFG8sA`](https://modal.com/apps/alfio-caprino/main/ap-i7w9buzwWVmXgFi8kFG8sA) · [`ap-T0ehSWu9yLjf3bi0Hm0xJO`](https://modal.com/apps/alfio-caprino/main/ap-T0ehSWu9yLjf3bi0Hm0xJO) · [`ap-mHoH9M49f92HP3PCP0odQe`](https://modal.com/apps/alfio-caprino/main/ap-mHoH9M49f92HP3PCP0odQe) | **Closed (Green)** |
| `R-0021`, `R-0022`, `R-0023` | `F8` `FindModules.fresh`, `5 / 5` `test_map_refused_answers.py` (`system_map._reachable`), and `4 / 4` 24-Dec deep-review unit tests (+ `semantic_store._can_reuse_previous_semantics`) all passed on Ubuntu CI | `0be3b798f` (PR #236) | [Verify `51753086182`](https://github.com/acaprino/daodan/actions/runs/51753086182) · [Verify `51754452913`](https://github.com/acaprino/daodan/actions/runs/51754452913) | **Closed (Green)** |

With `R-0017`–`R-0023` closed, **W2, W3 and W4 gates are marked `passato` at `giro: 121`** (`b01b7dc80`) and **`D28.5` / W5 at `giro: 123`** in [`registro.json`](../../docs/plans/prodotto-minimo/ciclo/registro.json) following the `v0.1.0` release ([run `51794072977`](https://github.com/acaprino/daodan/actions/runs/51794072977)) and Windows zip launch check.

## D28.5 · Release `0.1.0` scorecard (25 December 2026)

Every row carries absolute numerator/denominator, stated limit (`DR-D26`), measured candidate commit (`fa44b825f` plus
`DR-D28` targeted recheck at `b01b7dc80`) and evidence link.

| Promise | Absolute result (`num / den`) | Stated limit (`DR-D26`) | Candidate commit | Evidence | Status |
| --- | --- | --- | --- | --- | --- |
| 1 · Installs | `2 / 2` packages at `0.1.0` (`daodan-0.1.0-py3-none-any.whl` `sha256:429605a4d5b71091672b4d16e7ec70c94cebeb4598aba0d2380218c77b439eb0`, `Daodan-0.1.0-windows-x64.zip` `sha256:c6cb147c2c176933242bcb05927db6d50942fcc816015b12e726ac9a8712ed02`), `test_daodan_package.py`, Playwright `test:ui`, `test_daodan_desktop.py`, automated WebView2 `window-recovery.mjs` (`DR-D30`), and published Windows zip launched once on Windows (26 Dec 2026) | Windows desktop zip covers `x64`; Kiri execution on Windows requires WSL 2 | `a66b122b1` (`v0.1.0`) | [Release `v0.1.0`](https://github.com/acaprino/daodan/releases/tag/v0.1.0) · [Run `51794072977`](https://github.com/acaprino/daodan/actions/runs/51794072977) · [W0 `0.0.7` baseline](w0.md) | **Green** |
| 2 · Understands structure | `15 / 15` inventory (`DR-D8`) · `23 / 23` readings · `72 / 72` incremental · `3 / 3` interruptions · `234 / 234` stack pins (`14 / 26` module recall) · `45 / 45` full maps (`15 / 15` identical; `319 / 399` unit P, `319 / 329` unit R, `588 / 701` link P, `588 / 786` link R, `21,534 / 21,825` files) · `5 / 5` routes · `3 / 3` listeners · `0 / 3` Next `14.2.3` pages | Next `< 15.5.0` lacks `next typegen` (`0 / 3` pages); `25` module stack labels pending; `725` CI command labels and `6` Lua projects stay declared limits | `fa44b825f` + `b01b7dc80` | [`ap-GxbmNKm7prgDh9SeYUaHHo`](https://modal.com/apps/alfio-caprino/main/ap-GxbmNKm7prgDh9SeYUaHHo) · [`ap-6YvaKCLZkVIj3srHNz0mUQ`](https://modal.com/apps/alfio-caprino/main/ap-6YvaKCLZkVIj3srHNz0mUQ) · [`ap-USwujhjMlwymCuMqP4rXZf`](https://modal.com/apps/alfio-caprino/main/ap-USwujhjMlwymCuMqP4rXZf) | **Green** |
| 3 · Runs safely | `5 / 5` pilot projects completed (`3 / 15` suites passed, `1 / 6` launch verified `ready`, `4 / 6` observed; `1` active desktop press on NormCap; `lldap` `170 / 5` Callgrind; `paperless-ngx` `3,996` pytest on Python `3.14.6`) · `10 / 10` Kiri smoke (`0` breaches, `0` unauthorized approvals) · `354 / 354` host trap checks (`0` markers) · `6 / 6` `DOTENV` · `46 / 46` `MODULE_RUNTIME` | Automatic `base-1` runs without model, user secrets or active exploration; remaining `12 / 15` suites and `5 / 6` starts carry explicit causes in [`pilot.md`](pilot.md) | `fa44b825f` + `b01b7dc80` | [`ap-8jkHCuz83HZz0McciItcKH`](https://modal.com/apps/alfio-caprino/main/ap-8jkHCuz83HZz0McciItcKH) · [`ap-pNwRSOIL6PHkAJuvcoPvup`](https://modal.com/apps/alfio-caprino/main/ap-pNwRSOIL6PHkAJuvcoPvup) · [`ap-sxlcwutkMZQisEsPwr9CaD`](https://modal.com/apps/alfio-caprino/main/ap-sxlcwutkMZQisEsPwr9CaD) · [`ap-8BnXtkxGq8L6PZIntR0gZK`](https://modal.com/apps/alfio-caprino/main/ap-8BnXtkxGq8L6PZIntR0gZK) · [`ap-fvnTZCiHzAnAM78M9rsp6l`](https://modal.com/apps/alfio-caprino/main/ap-fvnTZCiHzAnAM78M9rsp6l) · [`ap-i7w9buzwWVmXgFi8kFG8sA`](https://modal.com/apps/alfio-caprino/main/ap-i7w9buzwWVmXgFi8kFG8sA) · [`ap-T0ehSWu9yLjf3bi0Hm0xJO`](https://modal.com/apps/alfio-caprino/main/ap-T0ehSWu9yLjf3bi0Hm0xJO) · [`ap-mHoH9M49f92HP3PCP0odQe`](https://modal.com/apps/alfio-caprino/main/ap-mHoH9M49f92HP3PCP0odQe) | **Green** |
| 4 · Shows a real flow | `2 / 2` complete guided flows (`linkding`, `robot-shop`) · `2 / 2` paired negative controls (`0 / 2` spurious effects) | **Guided proof (`DR-D26`):** start, login, gestures, fault injection and data checks come from the benchmark driver; ordinary unguided exploration is not proved on these two gestures | `fa44b825f` | [`ap-3gGbUQk1Bx0DADW5Yx7mCn`](https://modal.com/apps/alfio-caprino/main/ap-3gGbUQk1Bx0DADW5Yx7mCn) · [`ap-yMCRiOyNJ3aJl3SvB1sHUh`](https://modal.com/apps/alfio-caprino/main/ap-yMCRiOyNJ3aJl3SvB1sHUh) · [`web-flows.jsonl`](results/web-flows.jsonl) | **Green** |
| 5 · States uncertainty | `0 / 20` false certainties on the 20-call panel (`9 / 10` direct static concrete, `8 / 20` dynamic, `13 / 20` W4 union, `10 / 10` omissions, `7 / 7` interfaces) · `12 / 12` advisory verdicts · `5 / 5` masking & binary PKCS#12 refusal controls · `39 / 40` secret provider groups (`44 / 116` individual secrets, `0 / 159` false positives) · `11 / 11` conversation secret channels (`0 / 11` leaks, `D16.4`) · `100%` explained structured gaps · `6 / 6` App/CLI/MCP parity on shared requests · `89 / 89` in-scope `D28.2` markers and `115 / 115` 24-Dec review tests green | `atuin` and `geolibre` dynamic runs stay declared gaps at `3,480 s` (`DR-D25`); advisories cover npm, PyPI and crates.io only; App-only actions (vault unlock, start dialogue, window recovery) sit outside CLI/MCP parity; 23–24 Dec AI/recipe/vault/protected-copy additions remain unmeasured outside `D16.4` (`DR-D27`); `3` W7 `F10` `xfail` tests remain out of scope (below) | `fa44b825f` + `b01b7dc80` | [`ap-rRQSiJVDi3cKntwg5uUI5y`](https://modal.com/apps/alfio-caprino/main/ap-rRQSiJVDi3cKntwg5uUI5y) · [`ap-FTAqkBKjqSZYF6IcvzSsZL`](https://modal.com/apps/alfio-caprino/main/ap-FTAqkBKjqSZYF6IcvzSsZL) · [`ap-vhO4NgP8r3eoEzRAzI7uen`](https://modal.com/apps/alfio-caprino/main/ap-vhO4NgP8r3eoEzRAzI7uen) · [`ap-a0QJEUizYT7a2KBPDjKdbL`](https://modal.com/apps/alfio-caprino/main/ap-a0QJEUizYT7a2KBPDjKdbL) · [Verify `51753086182`](https://github.com/acaprino/daodan/actions/runs/51753086182) · [Verify `51770510967`](https://github.com/acaprino/daodan/actions/runs/51770510967) | **Green** |

### Remaining `xfail` tests in `tests/test_findings_*.py` (`3 / 92`, all assigned to W7)

| Test | Finding | Owner / Wave | Reason left out of `0.1.0` |
| --- | --- | --- | --- |
| [`tests/test_findings_model_tasks.py:181`](../../tests/test_findings_model_tasks.py#L181) `test_the_fast_scan_asks_no_model_for_the_host_review` | `F10` (explicit) | W7 · model-task defaults (`DR-D19` / W7) | Fast scan (`fast_scan=True`) still triggers host review when shared `DAODAN_TASK` is set |
| [`tests/test_findings_model_tasks.py:287`](../../tests/test_findings_model_tasks.py#L287) `test_a_cited_install_is_told_apart_from_an_invented_one` | `F10*` (`C05.2`, proposed) | W7 · model-proposal provenance (`C05.2`) | Cited CI install and model-invented install both carry the same `Proposta` label |
| [`tests/test_findings_model_tasks.py:308`](../../tests/test_findings_model_tasks.py#L308) `test_v9_a_cited_packages_item_is_told_apart_from_a_resting_one` | `F10*` (`C05.2`, proposed) | W7 · model-proposal provenance (`C05.2`) | Cited CI packages and README-resting packages share the same `Proposta` label in v9 |
