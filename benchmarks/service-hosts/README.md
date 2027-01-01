# Service host evidence

## Static Step 8 after the SCIP review

**Example.** A shop reads a host name from an environment variable. A service
definition can supply a value for one deployment. Seeing that conditional
host does not prove that the shop contacted it.

The [independent 30-tree check](evidence30.md) used [pinned sources](evidence30.json)
with one reviewed site each, Kiri on Windows, `host_context=off`, `stack_case=off`,
no model, no application start and a 40-minute timeout per case. Run
`benchmarks/service-hosts/evidence30.py::test_protocol` and individual
`benchmarks/service-hosts/evidence30.py::test_evidence[N]` selectors. At `1bda41fe6`,
13 of 14 fresh-index labels and 6 of 11 partial-index labels were complete.
Six were incomplete and five were unmeasured. No wrong attribution was
observed on the 25 measured labels. See the [run evidence](evidence30-results.json).

## Earlier comparisons

The [model comparison](#which-lines-should-accompany-a-call) runs on Windows in GitHub Actions.
The separate scanner benchmark `measure.py` still awaits
[conversion](../../docs/backlog.md#8-prove-che-aspettano-la-conversione-da-modal).
Use the commit in each example's source.json for Atuin, Healthchecks and Caprine.
Extract regular source/config files up to 2 MB, never run them. Compare those projects
and the synthetic sites at the same revisions before and after the Stack Analyzer change.
Only file, line, registered technology and hostname count as a site. Report counts and
digests, never publication of project values. A difference on a real project requires
inspection before treating it as a gain. The synthetic expected sites are the oracle.

Keep a single host detector if it preserves the eleven original grammars, valid JSON and
YAML sites, handles Stack Analyzer's four additional grammars and environment templates, has no
false positives on negative controls, and the same rule works on multiple real projects.
Compare median of three fresh stack runs excluding inventory creation and downloads,
peak RSS for Node and the Python worker separately, candidate files and gaps. No
hardware-independent speed claim or pass/fail based on elapsed time.

## I1 candidate sites

**Example.** A shop builds an address from a variable in a payment function. The reader must
locate the string on the labelled line even when its destination is unknown. A hit shows
where the address is written. It proves neither the service identity nor a connection.

On request, run `gh workflow run stack-analyzer.yml --ref develop -f sites=all`.
The Ubuntu job runs `benchmarks/service-hosts/sites.py` with the shipped CLI in
`DAODAN_STACK_ANALYSER` and the pinned Node on `PATH`. It reads sources as data only.
No project execution or model is needed.

1. For each of the 20 [cases](cases.json), fetch only the cited file at its pinned revision.
   Read the snapshot, write the static pre-map and run `find_entry_points` in fast mode.
   Require a candidate in the verified record whose file and line range cover the label
   for every case, including 8, 14 and 15. Report hits, candidate counts and gaps per file.
2. Separately run the bundled scanner once through Daodan on each [historical sample](measure.py).
   Require the same 23 synthetic sites with no extras and the same three SHA-256 digests of
   sorted service, host, file and line tuples. Report counts and digests only. Inspect
   differences before changing any baseline.

Repeat only a failed case with its pytest selector, e.g. `-f 'sites=test_candidate[8]'`
or `-f 'sites=test_scanner[atuin]'`. A download failure leaves that case unverified.
Use `-f 'sites=unit:oversized_record'` for the route preservation test and `-f sites=registry`
for the scanner integration checks.

### Results on 30 December 2026

The [first reading](https://github.com/acaprino/daodan/actions/runs/52847328720) at `ab98e96ce`
and [the integrated reader](https://github.com/acaprino/daodan/actions/runs/52848250490) at
`9b538ddb4` each covered all 20 labelled lines with zero gaps in every file. The 132 candidates
include other strings in those files. Only the labelled lines were reviewed. This measures
location coverage in one pinned file per project. It gives no precision or network activity estimate.

| Case in [cases.json](cases.json) | Candidates per file in case order |
|---|---|
| 1–5 | 1, 1, 3, 3, 6 |
| 6–10 | 3, 70, 1, 1, 1 |
| 11–15 | 2, 3, 4, 2, 1 |
| 16–20 | 2, 2, 3, 1, 22 |

On 31 December 2026 the reader changed: one site for each address of a string, without the text around it.
`test_candidate` and `test_flow_addresses` ran again on the 20 files in a cloud session, on the code before and after.
Candidates, gaps, evidence and graph grades are the same.

The [scanner before integration](https://github.com/acaprino/daodan/actions/runs/52847286875)
(`ab98e96ce`, 1.27.6-daodan.32) and [the scanner on the updated inventory](https://github.com/acaprino/daodan/actions/runs/52847533725)
(`66f7990a7`, 1.27.6-daodan.33) returned the same sorted rows. Both matched all 23 synthetic
sites with no extras and all three real baselines in [measure.py](measure.py).
The [five registry integration tests](https://github.com/acaprino/daodan/actions/runs/52847646302) passed.

| Sample | Scanner sites | SHA-256 |
|---|---:|---|
| Synthetic | 23 | `851e6403fc70b99e75dfdf757bf6a80349b20eb35286ef18d4afccb057982da6` |
| Atuin | 9 | `68434716e2a15d0d7db638a3e2638099ab5ce330d306e5867ecbfff4e6a8db58` |
| Healthchecks | 19 | `d52542ed4750133c3f3483e710e6e735338e4f8455dee91b7a61b638b5f737b5` |
| Caprine | 0 | `4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945` |

The [initial run](https://github.com/acaprino/daodan/actions/runs/52843940286) passed 71 tests
and failed seven. [Only those seven](https://github.com/acaprino/daodan/actions/runs/52847528725)
ran again at `66f7990a7` and passed. With a 2 KiB test limit, the reader reports the oversized
record without changing a byte of the saved routes. A recorded tool response supplies `POST /pay`.
The [cache regressions](https://github.com/acaprino/daodan/actions/runs/52847985463)
and [unreadable directory](https://github.com/acaprino/daodan/actions/runs/52848092991)
passed [after correction](https://github.com/acaprino/daodan/actions/runs/52848232275) at `9b538ddb4`.
The reader recovers the address when the limit is restored and rejects stale resolver evidence.

### How much evidence does the static reader supply?

**Example.** A payment URL uses a variable declared 40 lines earlier. The address record can
point to that declaration even when the value comes from a parameter. A parameter alone
cannot identify which host each caller supplied.

Run `gh workflow run stack-analyzer.yml --ref develop -f sites=test_candidate` on the same
20 pinned files. Keep the original site check. Score the following separately in [sites.py](sites.py)
after discovery, using [cases.json](cases.json) only for coordinates and scoring.

1. Require one candidate covering the labelled line. Count multiple candidates as ambiguous
   and never select one by its host. A withheld pattern remains unanswered.
2. Compare the public pattern with the existing `flows.Facts.literal` reader on the same
   syntax node. Use the census HTTP(S) hostname parser for both. Score the complete set in
   `proof_hosts` (otherwise `host`). Report exact, unanswered and wrong separately. A single
   host from a two-host reference is wrong. Never log source, values or predictions.
3. Check how often all annotated proof coordinates appear in the string itself or its
   same-file declarations. Compare with the three-line window and the union of both.
   Count case 8 only if both argument lines are present. A coordinate match alone says
   nothing about the value at that location.

Report dynamic sites 1–15 and literal controls 16–20 separately. Keep every case in the
denominator. Consider the flow reader for further study only if it gains exact answers
without losing a control or introducing a wrong answer. Retain the window if it adds any
missing proof lines. This comparison uses no indexer, project execution, model or private
configuration. It cannot measure SCIP's contribution or demonstrate a network call.

For an unanswered dynamic site, inspect the lexical reads inside the interpolation. Log
only declaration kinds and a closed set of resolver outcomes. A missing or ambiguous
binding stays unresolved even when a declaration with the right spelling is nearby.

#### Static results on 30 December 2026

[Scoring controls](https://github.com/acaprino/daodan/actions/runs/52850697892) and
[all 20 files](https://github.com/acaprino/daodan/actions/runs/52850842556) at `d0a4b3092`,
after the protocol in `e269a286d`. All 20 labelled sites were unique and readable.

| What the benchmark recovered | Dynamic (15) | Literal (5) | Total (20) |
|---|---:|---:|---:|
| Exact host set from the public pattern | 0 | 5 | 5 |
| Exact host set from the flow reader | 11 | 5 | 16 |
| All proof lines in the three-line window | 5 | 5 | 10 |
| All proof lines in the site and its declarations | 12 | 5 | 17 |
| All proof lines in the union | 13 | 5 | 18 |

Neither reader returned a wrong set. The flow reader gained cases 1–6, 10–12, 14 and 15.
It warrants further study as a source of static evidence. Keep the nearby lines for case 9.
The benchmark passes a syntax node to the reader directly. It does not show that the
production graph already links those 16 sites, that a service is in use, or that a
destination is internal or external. All 20 references are external by selection.

- In case 7 the callback parameter declaration is on the same line as the test inputs.
  The coordinate matches, but the flow reader cannot enumerate the two hosts.
- In case 8, the two argument lines belong to separate calls. The declaration of the
  parameter does not supply their values. Preserve each caller separately when testing
  whether graph edges can recover those arguments.
- The [case 9](https://github.com/acaprino/daodan/actions/runs/52851156026) and
  [case 13](https://github.com/acaprino/daodan/actions/runs/52851171167) diagnostics
  at `703dcc761` both report `scope-unresolved`. The annotated Python constant is one
  line away in case 9 and 248 lines away in case 13. Check for an unambiguous indexed
  read at the same position before using either declaration.

The [address reader](../../daodan/core/address_sites.py) takes lexical reads from the snapshot.
The [flow graph](../../daodan/core/flows.py) separately uses [indexed or lexical reads](../../daodan/core/edge_view.py)
and [profile configuration](../../daodan/core/profile_flows.py). The [seven configuration
cases](#what-does-the-configuration-value-add) used hand-selected keys and profiles. They do
not measure whether the graph can select the right setting for a caller automatically.

### Can step 5 resolve the four remaining sites?

On request use `gh workflow run windows-containers.yml --ref develop -f tests=benchmarks/service-hosts/indexed.py`.
For one failure append `::test_indexed[9]` with the affected number. Use the same single
public file, snapshot, candidate and scorer before and after the real Kiri indexer.
Indexing runs in isolation without a project launch or an AI task. Compare 7, 8, 9 and 13
only. Require a fresh index and a usable edge view, otherwise report that case as
unmeasured. Count an exact host set as a gain and reject any new wrong answer, including
a single answer for a two-host reference. Count abstentions separately. An indexed
binding alone cannot demonstrate contact or enumerate all arguments at call sites.
For each gain, verify the previously unresolved graph row with the same index. Require
the exact host and the annotated declaration at its original file and line.

**Results on 30 December 2026.** The [first run](https://github.com/acaprino/daodan/actions/runs/52855025395)
at `b5cc90dd4` produced fresh JavaScript and TypeScript indexes for 7 and 8. Both remained
unanswered. Python preparation needed permission to fetch the interpreter. The
[Python cases only](https://github.com/acaprino/daodan/actions/runs/52855928699) at `be3210633`
used the analysis-scoped answer for each requested public host. Both indexes were fresh.
Case 9 remained unanswered. Case 13 gained the exact host through the binding at line 60
used at line 308. All four edge views reported lower-bound coverage. Each input is one file.
No evidence about the execution of the project follows from the downloads or the index.
The [graph check on the gain](https://github.com/acaprino/daodan/actions/runs/52856615070)
at `8b89afacc` confirmed an inferred host and the exact declaration for case 13. Together
with the 16 unindexed matches this gives 17 exact sets using the index only on the four
unresolved cases. A full indexed pass over the 20 projects was not part of this comparison.

### Does the flow graph retain the evidence?

Measure `sites=test_flow_addresses` on all 20 pinned files with no index. Use the exact
file, line and column of the unique I1 candidate. Reject every wrong host or lost literal,
report unanswered cases separately and compare against the isolated reader's 16 exact
sets. For `sites=test_replacement_coverage` compare literal Telegram mentions by file and
line with all 23 synthetic references. Keep the existing scanner unless all 23 are present
without extras, the real digests hold and the memory comparison is complete.

**Results on 30 December 2026.** The [first graph reading](https://github.com/acaprino/daodan/actions/runs/52855842599)
at `0716f611a` retained all 20 coordinates. It recovered nine exact sets, with seven known
bindings blocked by unrelated path variables. The [first synthetic comparison](https://github.com/acaprino/daodan/actions/runs/52855846277)
mistook a computed user name for a literal address after redaction. The
[targeted replay](https://github.com/acaprino/daodan/actions/runs/52856210699) at `7bb7003d3`
covered only the seven misses (4, 5, 10, 11, 12, 14 and 15) and the synthetic comparison.
Multiple affected selectors can share one run, e.g. `-f 'sites=test_flow_addresses[4],test_flow_addresses[5]'`.

| Static graph evidence across the two runs | Cases | Exact sets |
|---|---|---:|
| Literal | 16–20 | 5 |
| Inferred from declarations | 1–6, 10–12, 14–15 | 11 |
| Unresolved | 7, 8, 9, 13 | 0 |

No wrong answers. The original candidate reader matched 12 of 23 synthetic references
without extras. It missed five configuration sites (JSON, YAML and dotenv) and six
source sites (Dart, Elixir, PHP, Ruby, Swift and Vue). Keep Step 3 and the historical
[scanner baselines](#results-on-30-december-2026). This comparison did not measure Node memory.

### Extending Step 6 to the remaining formats

**Example.** A payment address in a public environment example appears on its own line.
The map can show its host and key. The application might use a different value when it starts.

Run `sites=unit:test_address_readers` and `sites=test_replacement_coverage` on GitHub Actions.
Require all 23 annotated file and line pairs with no extras, including both Vue locations.
Check the source grammars on interpolation and comments. For settings require public host evidence
only, provenance for a published example and no exposure from private files or invalid documents.
Compare the 20 real sites and the shipped scanner separately. Keep the existing scanner in place.

On 31 December 2026 the [baseline](https://github.com/acaprino/daodan/actions/runs/52923739158)
matched 12/23. [Six syntax fixtures and the grammar checks](https://github.com/acaprino/daodan/actions/runs/52923988142)
passed at `8298007a2`. The [first settings run](https://github.com/acaprino/daodan/actions/runs/52924177552)
reached 22/23. The secret check withheld an entire HTTP URL with credentials. At `884b0db42` the reader
rechecked the origin alone and [matched all 23](https://github.com/acaprino/daodan/actions/runs/52924716807)
with no extras. [Three targeted checks](https://github.com/acaprino/daodan/actions/runs/52924714196)
covered redaction, YAML aliases and unexpanded variables.

The [real files and scanner](https://github.com/acaprino/daodan/actions/runs/52924839722)
(`sites=test_flow_addresses,test_scanner`, same revision) retained all 20 labelled locations with zero
gaps. Without SCIP the graph returned five literal and eleven inferred exact destinations, no wrong ones
and four unresolved cases (7, 8, 9 and 13). Scanner `1.27.6-daodan.34` matched all 23 sites and all three
digests (Atuin 9, Healthchecks 19, Caprine 0). This run measured neither network activity nor peak memory.

### Configuration and callers in Step 8

**Example.** Checkout and refund pass different hosts to one helper. Checkout's trace must never
show the refund host. A deployment profile can declare the checkout host for the service that
builds the checkout code. The graph must keep the declaration separate from a connection.

Run `sites=unit:test_address_bindings` with recorded index and deployment facts. Require each
caller to keep its own argument and the corresponding profile, service and key. Include a whole
URL passed to an indexed HTTP client. Reject an unrelated service, same-name example, private
environment, reassigned parameter and untraversed calls. Keep the existing edges unchanged.
Repeat `sites=test_flow_addresses,test_replacement_coverage` for the 20 real and 23 synthetic sites.
Require the trace to retain each caller's own file, line and host. Report the unconditional
score separately. Without reviewed call lines, compare only the host set with the supplied
proofs and make no claim about correct attribution.

**Example.** Checkout calls the same helper twice and refund calls it once. Seeing both hosts
still leaves a gap if one checkout call is missing. Swapping the hosts gives two wrong lines.

For a single-file case with one call per reviewed line, label every direct call in
`caller_lines` from the pinned source before inspecting predictions. Score each labelled line
once. Require exactly its host for credit. Count no answer as missing, a conflicting answer
as wrong and a prediction outside the reference as extra. Wrong or extra answers fail the
check. Missing answers remain in the denominator even when the check passes.
Run `sites=test_caller_scoring` for the scoring controls. For case 8, run
`benchmarks/service-hosts/indexed.py::test_indexed[8]` on Windows with Kiri.

The [pinned file](https://github.com/InspectorHub/OpenInspection/blob/92262ec3f35f53c12ecda5da4280a82bc4f36074/server/lib/messaging/twilio.ts#L47-L287)
has 12 calls with three distinct hosts. The original `proof` and `proof_hosts` describe only
the two excerpts at lines 74 and 104. Line 151 supplies a third host. In the
[first indexed run](https://github.com/acaprino/daodan/actions/runs/52940527103) at `fcc256829`
the old comparison failed with five caller functions and three hosts. Those counts alone
cannot establish which calls were correct.

On 31 December 2026 the [scoring controls and case 8 replay](https://github.com/acaprino/daodan/actions/runs/52941015380)
at `e69e8faac` used the same reader. The candidate matched line 58. The TypeScript index
(`scip-typescript@0.6.2`) was fresh with lower-bound coverage. The helper retained no
unconditional host. Five caller functions supplied all three hosts across these results.

| Static attribution | Call lines | Count |
|---|---|---:|
| Correct | 151, 177, 227, 252, 283 | 5 |
| Unanswered | 74, 104, 131, 162, 204, 218, 275 | 7 |
| Wrong or extra | None | 0 |

Both original proof lines were unanswered. Six misses are in properties with repeated names
and line 275 passes a computed path. The measurement did not isolate the causes.

This file informed development. Use it for regression checks only. To assess generalisation,
freeze the reader and scoring rule, hold out whole repositories and review their labels
before running. Include negative and ambiguous cases. Report wrong, extra and unanswered
results alongside correct ones, separately by repository. Never infer network activity.

#### Earlier fixture and unindexed results

On 31 December 2026 the [initial four failures](https://github.com/acaprino/daodan/actions/runs/52931548777)
covered caller isolation, missing whole URLs and cache invalidation. The
[targeted replay](https://github.com/acaprino/daodan/actions/runs/52931873936) passed at `403e4f663`.
The [next four checks](https://github.com/acaprino/daodan/actions/runs/52932208942) at `7c776370c`
covered profile-free Compose, withheld arguments, saved profile selection and a client wrapper with
two variable declarations. The [profile checks](https://github.com/acaprino/daodan/actions/runs/52932468472)
at `07c81f24b` covered an exclusive call and equal paths with different settings.

The [TypeScript method](https://github.com/acaprino/daodan/actions/runs/52932937118) at `3e028294d`
used synthetic index occurrences for its receiver and parameters. Two callers produced separate
hosts and the third supplied an unknown path that left the host unresolved. The
[literal comparison](https://github.com/acaprino/daodan/actions/runs/52932959034) retained 23/23.
A [withheld declaration](https://github.com/acaprino/daodan/actions/runs/52933112011) could still reach
the old constant reader. The [targeted fix](https://github.com/acaprino/daodan/actions/runs/52933266703)
at `1997f0960` closed that path.

The [20 single-file snapshots without SCIP](https://github.com/acaprino/daodan/actions/runs/52933283387)
at `1997f0960` retained all 20 locations, five written and eleven inferred exact destinations, no
wrong ones and four unresolved (7, 8, 9 and 13). No additional caller-specific host was proved
on these snapshots. The positive deployment and method results above apply to fixtures only.

### Independent Step 8 sample

**Example.** A shop passes a region to a helper that builds both a testing URL and a production
URL. One call gives two address and call pairs. Each needs its own host. If the region comes
from an unknown input, the graph should leave both hosts open.

Freeze Daodan at `09320f88a` and [the expected answers](holdout.json) before the first run.
This is a purposive sample of 12 public, non-fork repositories, one pinned file per project.
GitHub code search targeted interpolated authorities in Python, TypeScript and JavaScript
using terms such as `subdomain`, `lang`, `host`, `API_HOST` and standard environment reads.
Review direct callers from the source including defaults and unresolved arguments. Include
literal and constant controls. Exclude repositories already named in Daodan's versioned
benchmark, example or test data, forks, copied sources and files already in Git by blob ID.
No guarantee covers unrecorded experiments. The old 20 projects remain regression cases.

| Case in file order | What the pinned source establishes |
|---|---|
| 1 | Lines 312 and 314 pass different languages to the same helper. |
| 2 | Four method calls omit the subdomain and use the default on line 70. |
| 3 | Two Python calls pass the domain and subdomain by keyword. |
| 4 | Three module-level calls each supply a prefix for three URL expressions. No deployment choice is implied. |
| 5 | Two calls use the default on line 277. The lookup on line 315 depends on the locale. |
| 6 | A literal and a loop over three languages on line 73. |
| 7 | A host derived from the input URL on line 96 and two fixed hosts with dynamic paths. |
| 8–9 | A public environment key is visible at the URL. No deployment value is supplied. |
| 10–11 | Three URLs use constants declared at lines 37 and 6 in their respective files. |
| 12 | A forwarded parameter and an instance property supply no fixed subdomain. |

#### Decision rule before measurement

1. Verify the pinned Git blob and use only that file in a fresh snapshot. No project commands,
   model, deployment inputs or Step 7. Require a fresh index in Kiri and use the cache written
   by `assemble_graph` with enrichment off. Record the assembly state and index coverage.
   A download or index failure is unmeasured. Replay only the affected project.
2. Score all 19 address lines independently of discovery. Require one readable candidate and
   one graph row at the same file, line and column. Missing or ambiguous evidence cannot earn
   credit, even for an expected abstention. Report the three literals, three constants with
   their declaration coordinates, 13 sites with no single host and two configuration keys
   with their read coordinates separately. Keys overlap with two of the 13 sites.
3. For each labelled expression and direct call, compare the traced host at the caller's file
   and line. Require agreement with the graph's argument evidence. There are 23 pairs on
   17 distinct call lines. Of these, 19 have a specific host and four require no fixed answer
   (`null`). An empty answer to a positive is missing. Distinguish an abstention from a
   recovered binding. Reject a conflicting host, a host for an unknown value, an unexpected
   call attribution or a wrong source. Log coordinates and grades only.
4. Report each repository separately. A green safety check permits omissions. Full coverage
   requires every positive, no missing evidence and no mistakes. Do not tune the reader or
   replace a case after seeing results. Retire this sample into regression testing after
   disclosure. These single files cannot establish population accuracy or network activity.

On request, use `gh workflow run windows-containers.yml --ref develop -f host_context=off
-f stack_case=off -f 'tests=benchmarks/service-hosts/holdout.py'`. For one failed project use
its selector, e.g. `tests=benchmarks/service-hosts/holdout.py::test_holdout[3]`. Read the
`INDEX`, `ASSEMBLY` and `HOLDOUT` lines. The last line for each site lists its unconditional
grade followed by separate counts and missing or wrong line numbers for its callers.

#### First measurement on 31 December 2026

The [labels and decision rule](https://github.com/acaprino/daodan/commit/b814778f25da09504f91de6fb63d12ce7d7bee37)
preceded both runs at `ea04f68d4`. Only the benchmark changed. [Python](https://github.com/acaprino/daodan/actions/runs/52960883659)
used `scip-python@0.6.8` and [JavaScript and TypeScript](https://github.com/acaprino/daodan/actions/runs/52960889358)
used `scip-typescript@0.6.2`, both in Kiri 0.3.2. All 12 indexes were fresh with lower-bound
coverage. All 12 assemblies were partial with `model_not_run` and `not-observed` as expected.
Case 8 also reported `routes-not-joined`. Both scoring controls passed.

| Case and source | Result for the reviewed sites |
|---|---|
| 1 · [professorsolderin/project-lighthouse](https://github.com/professorsolderin/project-lighthouse/blob/c65be885c414b02e16ea6bccf7f40cffd8b8a694/src/nam_status.py#L229) | Both hosts correct at 312 and 314 within one function. |
| 2 · [adam-s/traderrrr](https://github.com/adam-s/traderrrr/blob/83b9d9317d32b275f59550bb47b74ee261f68e12/src/content/lib/api/API.ts#L73) | Missing all four default arguments at 87, 101, 125 and 140. |
| 3 · [EshanJayasundara/Stackoverflow-Python-Q-and-A-Extractor](https://github.com/EshanJayasundara/Stackoverflow-Python-Q-and-A-Extractor/blob/fa79f034847e2b7335ffaa869a5448a21fca9a94/api_call.py#L97) | Missing both attributions at 190 and 242. |
| 4 · [Dembrane/echo](https://github.com/Dembrane/echo/blob/595991a45fc5939226557ba6f631366b243d3067/dembrane/frontend/src/config.ts#L95) | Missing all nine pairs across calls 157, 161 and 166. |
| 5 · [yehshune/PoeXD-Extension](https://github.com/yehshune/PoeXD-Extension/blob/317a7fc4eb9cb6c5075ccd19b59b7cf2d9032335/utils/trade-realms.ts#L280) | Missing 306 and 309. No claim at 315. |
| 6 · [lqtue/vietnam-map-archive](https://github.com/lqtue/vietnam-map-archive/blob/9813335805b94144c8f0dac99eedd85b7d67d066/work/proto/fabric/enrich.py#L43) | Literal correct. No single host assigned to the loop. |
| 7 · [beenruuu/Mentha](https://github.com/beenruuu/Mentha/blob/c2cff1b30f3a6c41f98030d34aa03e2913351896/apps/api/src/core/indexing.ts#L28) | Both literals correct. No claim at 97. |
| 8 · [braxex/nuscript-transliterator](https://github.com/braxex/nuscript-transliterator/blob/fac3133ffacb16f8357306495f2cae174eabd9fd/pages/api/words-api/fetch-word-data.js#L3) | Missing the key at 3. No host assigned. |
| 9 · [NITHISH0728/eneeyan](https://github.com/NITHISH0728/eneeyan/blob/978abc1f2a8a36fb58e57490a257241b97ce2f24/backend/worker.py#L12) | Key and read location correct. No host assigned. |
| 10 · [Orkas-AI/Orkas](https://github.com/Orkas-AI/Orkas/blob/a3db9a826830ea37b5bce3caa4e8dd61c07426be/src/main/features/video_polyhaven.ts#L141) | Both constant hosts and declaration locations correct. |
| 11 · [konradflis/Flights](https://github.com/konradflis/Flights/blob/3d821cab385f581d18fd74ec3c5ce59070a9c88e/requests_hist_flights.py#L15) | Constant host and declaration location correct. |
| 12 · [island-is/milli-mala-multi-tenant](https://github.com/island-is/milli-mala-multi-tenant/blob/61d7b19f8ab54e5b7399e614c9e42319bb169a49/src/platform/zendesk.ts#L59) | No claim at 91 or 116. |

All 19 locations reached the graph. The three literal and three constant controls were correct.
All 13 variable sites retained no unconditional host. One of two environment reads was linked.
Only 2 of 19 positive call pairs were recovered. Nine of the 17 omissions come from one
repository. There were no wrong or extra attributions. All four unknown pairs had no host
and no caller evidence, so the test cannot establish that the graph understood the ambiguity.
The sample is now a regression set. No project ran and no deployment or network use was verified.

#### General binding rules

**Example.** A shop uses a default region for checkout. Refund passes a different region by
name. A module also calls the helper with a third region. Each trace should show only its
own argument. Starting at the helper gives no single region.

Before changing the reader, require the following from `mercury.yml` with
`sites=unit:test_address_bindings`. Keep the direct edges unchanged. Check omitted literal
defaults, explicit overrides, Python keyword binding, module calls and indexed Node environment
reads. Reject ambiguous unpacking, conflicting arguments, computed defaults, hidden values,
shadowed objects and dynamic keys. Preserve the deployment and saved-profile checks.
Reject a new wrong host or provenance even if the total improves. Report missing evidence
separately. Compare the gaps in cases 2, 3, 4, 5 and 8 against the frozen labels. Any replay
is a regression check on known files.

#### Targeted replay on 31 December 2026

The [criteria and fixtures](https://github.com/acaprino/daodan/commit/dfa4c230ca91afa74fbab508ef98006415e5c9e5) preceded
the reader changes. The [caller replay](https://github.com/acaprino/daodan/actions/runs/53007611992)
at `0497b98b1` used the same pinned blobs and labels as the first measurement.
The [extended checks](https://github.com/acaprino/daodan/actions/runs/53008901941) at `44af66186`
also cover an argument before a spread, a Python keyword after variadic parameters and
TypeScript's merged declarations.
All 359 tests and 128 subtests passed.

| Case | Previously missing caller and address pairs recovered | Other results |
|---|---:|---|
| 2 | 4/4 | A TypeScript method default applies to each of four calls. |
| 3 | 2/2 | Python binds both host components by keyword at each call. |
| 4 | 9/9 | Three calls from the module each reach three expressions. The deployment remains unknown. |
| 5 | 2/2 | Both omissions use the default. Line 315 still has no host. |

Across these four files, seven address expressions kept their unconditional host empty.
The traces recovered 17 previously missing pairs with zero wrong and zero extra attributions.
Nine pairs share one helper. A pair counts one call location and one expression, so these
counts cannot establish accuracy on new repositories or prove a network request.

Case 8 [initially missed the key](https://github.com/acaprino/daodan/actions/runs/53007807729).
[SCIP reported three declarations](https://github.com/acaprino/daodan/actions/runs/53008368728)
of Node's global at the same position. The [single-file replay](https://github.com/acaprino/daodan/actions/runs/53008897426)
at `44af66186` identified `API_HOST` at line 3 and left its value unknown.

All five indexes were fresh with lower-bound coverage. Assembly stayed partial with
`model_not_run` and `not-observed`. Case 8 also reported `routes-not-joined`.
The other seven files were outside this replay. No project ran.

### Thirty new projects

The [separate Step 8 protocol](blind30.md) gives equal weight to each new project and
reports direct caller pairs separately. Its [labels](blind30.json) are independent of
the earlier twelve files. The [first measurement](blind30.md#results-on-31-december-2026)
matched all criteria in 29 of 30 projects. A Python `os.environ` subscript lost its
key. All 12 positive caller pairs matched. This sample is now reserved for regression tests.

### Reading Python environment mappings

**Example.** A shop reads `os.environ["PAY_HOST"]`. Another client imports that mapping
under a local name and uses `.get("PAY_HOST", fallback)`. Both should identify the
public key and its read site. Neither the fallback nor the runner supplies a host.

Before changing the reader, require a standard-library mapping symbol from the index
and a single literal key. Check direct and aliased reads, a default, a shadowing
parameter, an unrelated package, missing evidence, computed and credential keys,
and the existing profile and caller protections with `sites=unit:test_address_bindings`.
Replay only [case 6](blind30.md#results-by-project) from the previous measurement.
The key and its location must match with the host still open. Keep that result
separate from any first measurement on new projects.

The [first replay](https://github.com/acaprino/daodan/actions/runs/53030873825) missed
the key. The [actual index](https://github.com/acaprino/daodan/actions/runs/53032209386)
identified a different receiver descriptor than the fixture. With that descriptor
in the standard library table, the [targeted replay](https://github.com/acaprino/daodan/actions/runs/53032648585)
at `5e506dc2b` reported `complete grade key` with the host unresolved. The separate
`benchmarks/service-hosts/indexed.py::test_mapping_index` checked direct and aliased
reads and two negative controls. The original thirty-project score is unchanged.

The [complete repository benchmark](repositories.md) checks service assignments,
imported configuration and calls between files. Each reviewed link has to survive
analysis of the entire checkout.

## Dynamic candidates

The [20-project challenge set](corpus.md) measures exact host matches at reviewed dynamic
sites separately from literal controls. Only the optional second stage uses a model.

### Which lines should accompany a call?

**Example.** A shop builds a URL from a variable set forty lines earlier. The nearby lines show
the request but omit its destination. Compare what Janura recovers when given the definition,
and whether it still gets the same hosts after removing the surrounding lines.

Protocol fixed on 27 December 2026 before comparing the [20 labelled sites](cases.json).
On a Windows Actions runner, read the pinned public files once as data. Mask before slicing
and check the final payload again. Keep the [instructions, ordering and scoring](judgement.md)
identical across three independent batches, one Janura request each, without tools or retries.

| Context | Lines sent | Question |
|---|---|---|
| `nearby` | Site and up to three lines on either side, with only visible proof coordinates | What can a window tell us? |
| `full` | The same window plus all annotated proof lines | What does adding distant definitions recover? |
| `focused` | Site and all annotated proof lines alone | Can we omit neighbours? |

Compare exact host sets by case. Record gains **and** losses, extra hosts, nonempty subsets,
explicit empty lists, other unanswered rows, target class, masked bytes, latency, usage and cost
when reported. Cases 4, 5, 7, 8 and 10–15 have distant proof. Cases 1–3, 6 and 9 have nearby
definitions. Cases 16–20 are literal controls. Changes on identical inputs show variability.

Prefer adding distant lines if they recover more exact sets than they lose on the distant group
without introducing new extra hosts. Prefer the smaller focused request if it preserves every
exact host set from the full request, adds no extra-host cases and uses fewer input tokens
(masked bytes if tokens are unavailable). Otherwise report the trade-off by case. The old
20/20 threshold still describes the full challenge. A green run means the comparison ran.
Transport failures leave quality unmeasured.

Use the same inputs and instructions for all three repetitions. Report paired gains and losses for each run,
cases that change, and the median input tokens. Only recommend a reduction that meets the rule
in all three runs. This isolates the source lines to send. Hand-picked proof cannot establish
automatic retrieval, the value of other configuration files, caller attribution or network use.

Run only on the owner's request. For an interrupted comparison select only the missing context.

```sh
gh workflow run windows-containers.yml --ref develop -f host_context=compare
```

The [first Windows attempt](https://github.com/acaprino/daodan/actions/runs/52164631513)
at `5edefd1ff` passed eight offline checks. The first file (case 8 in the reference)
returned an HTTP error before any model request. The status was not recorded. If the raw
download fails, read the same path and commit through GitHub's Contents API. Failure on
both stops the experiment. No case is substituted or removed.

#### Janura on 27 December 2026

Use the call, up to three lines on either side and the declarations or arguments that
supply the missing parts. Ask for **all** supported bare hostnames and the target class,
allowing an empty list when unresolved. The [exact question](judgement.py) was held fixed.
Only the selected lines and their proof coordinates changed.

| Context | Exact host sets out of 20 | Correct target classes | Empty host lists | Bytes | Input tokens | Output tokens | Seconds |
|---|---|---|---|---:|---:|---|---|
| Nearby | 10, 10, 10 | 20, 12, 12 | 10, 10, 10 | 7,968 | 2,483 | 8,876, 5,370, 5,092 | 81.0, 67.1, 66.1 |
| Full | 20, 20, 20 | 20, 20, 20 | 0, 0, 0 | 8,695 | 2,711 | 2,802, 3,841, 2,714 | 29.4, 49.7, 33.0 |
| Focused | 19, 19, 20 | 20, 20, 20 | 1, 1, 0 | 3,500 | 1,362 | 2,324, 2,379, 2,944 | 24.7, 31.0, 34.8 |

Runs in order: [1](https://github.com/acaprino/daodan/actions/runs/52165943447) at `50355a6d0`,
[2](https://github.com/acaprino/daodan/actions/runs/52166475416) and
[3](https://github.com/acaprino/daodan/actions/runs/52166583656) at `1cd87aff9` (same executable
and data). Each passed ten offline checks and three live batches. Input sizes were constant.
No billed cost was reported. Runs 2 and 3 overlapped, so elapsed times are descriptive.

- Full gained the ten distant cases in every run and lost none. All five nearby definitions
  and five literal controls were correct throughout. No variant added a false host or
  returned a partial set. Every exact set also had the correct class.
- Focused saved 1,349 input tokens per batch (49.8%) but lost case 8 twice and gained nothing
  over full. It fails the preservation rule. All destinations are external. Neither the old
  six-field context classifier nor a separate configuration file was tested here.

#### Does the parameter list help when a caller supplies the subdomain?

**Example.** A client builds a URL from a subdomain and a path. Two callers pass different
subdomains as the second argument. The function signature shows which argument supplies the host.

Follow-up specified before its runs. Isolate case 8 at its original revision and site number.
Compare the masked URL expression and both calls (58, 74, 104) with the same three lines
plus the [signature](https://github.com/InspectorHub/OpenInspection/blob/92262ec3f35f53c12ecda5da4280a82bc4f36074/server/lib/messaging/twilio.ts#L47-L52).
Use three pairs of single-site requests on Janura, with the original prompt, mask and rubric.
Only count a gain if adding the signature gets both hosts and the external class three times,
the argument-only control misses at least once, and neither variant adds false hosts.
This tests a selected failure in isolation. It cannot certify a shorter 20-site batch.

```sh
gh workflow run windows-containers.yml --ref develop -f host_context=parameters
```

**Janura, 27 December 2026.** The [isolated comparison](https://github.com/acaprino/daodan/actions/runs/52167292764)
at `e8903fddc` passed 11 offline checks and ran all six single-site requests.

| Lines | Exact host sets | Extra-host cases | Input tokens | Output tokens | Seconds |
|---|---:|---|---:|---|---|
| URL and two callers | 2/3 | Trial 3 | 373 | 1,073, 855, 424 | 13.9, 10.1, 6.1 |
| Same plus signature | 3/3 | None | 447 | 302, 220, 219 | 4.4, 3.4, 3.4 |

Both variants classified the destination as external every time. The signature cost 74 more
input tokens and got the exact set on the trial where the control added an unsupported host.
That error in the control rules out a gain under the predeclared requirement of no extra
hosts in either variant. The result warrants testing parameter names on other sites.
It does not explain the two abstentions in the batch. Keep the full context as the
reference for automatic retrieval.

### What does the configuration value add?

**Example.** A shop uses the same client with a public API in one profile and a mock on
localhost in another. A share button opens a third address in a browser. Ask for the host
and its use separately so the button never counts as a call by the shop.

Protocol for 27 December 2026, before inference. First count the distinct project and
registry pairs in the step 4 baseline's reference graphs citing a `.properties` or
`appsettings*.json` file. Count the subset absent from both baseline stack lists. In those
cited files count literal HTTP(S) destinations, once per project and once globally. A citation
can refer to a technology without any URL. This is a lower bound on file coverage, not an
inventory of every configuration file or an attribution of URLs to services.

Compare B (call, three lines either side, annotated definitions, file and selected key)
with C (same plus the value of that key) on a separate [pinned sample](configuration.py).
Read Java properties with the JDK and app settings with Microsoft's JSON configuration
provider. Pass only reviewed public URLs without query, fragment or credentials, or the
local server field. Never send the other settings. No project code runs.

| Site | Evidence from the pinned project | Expected use |
|---|---|---|
| 1 | Ardalis, conditional DefaultConnection fallback | LocalDB, no hostname |
| 2 | eShopSupport evaluation client, Endpoint | Placeholder in tests |
| 3 | PDFsam news reader | Direct external |
| 4–5 | PDFsam share buttons, Bluesky and Facebook | Browser |
| 6–7 | Quarkus narration, dev/test and openai profiles | Localhost and direct external |

Use three paired batches per variant on Janura, one request per batch. Count exact host
sets, exact use classes and both together by site. Abstention, a missing or duplicate
answer and an unsupported host cannot earn a joint match. Prefer C if it gains more joint
matches than it loses in every pair, with no extra host or false direct external call.
At equal accuracy and errors prefer fewer input tokens. Report changes per site, latency
and tokens. A failed transport leaves the pair unmeasured. These selected cases share code
and are separate from the 20-site comparison. Keys and profiles are chosen by hand.
They establish neither automatic binding nor actual network traffic.

```sh
gh workflow run windows-containers.yml --ref develop -f host_context=configuration
```

#### Janura on 27 December 2026 with selected settings

The [Windows run](https://github.com/acaprino/daodan/actions/runs/52170611171/job/161324653581)
at `533d6a4bc` passed 15 offline checks and ran all six requests.

The [census](config_census.py) matched 254 projects. Of 2,384 project and registry pairs,
25 cited at least one of the two file types. Of the 1,201 pairs missing from the stack
lists, 12 cited one. Across all 25 pairs, 8 of 24 cited files contained HTTP(S) settings
with literal hosts. These yielded 15 project and host pairs, **12 distinct hosts**.
The two counts of 12 measure different things. No link to a calling function follows
from the file counts. Other files, connection strings and computed hosts remain outside
this census.

| Input | Exact host sets | Correct use | Both | Input tokens | Output tokens | Seconds |
|---|---:|---:|---:|---:|---|---|
| B, keys | 1/7 | 2/7 | 0/7 | 2,154 | 1,234, 3,448, 1,498 | 17.9, 49.1, 22.0 |
| C, keys and values | 7/7 | 7/7 | 7/7 | 2,252 | 1,653, 851, 1,168 | 24.0, 12.6, 17.4 |

Scores were identical in all three pairs. B matched only the empty host set of site 1
and recognized the two browser actions at sites 4 and 5. C gained all seven joint
matches in each trial and lost none. Neither variant added a host or misclassified a
non-client as a direct external call. No billed cost was reported.

Keep the selected value when the link from the call to that setting is supported.
It added 336 bytes and 98 input tokens per seven-site batch. The actual hostname was
already visible for each URL in C. The next comparison needs to measure whether the
graph finds the right evidence for each caller without the hand-selected key.

### Judging the labelled sites with their proof, 14 December 2026

**That attempt yielded no accuracy measurement.** [Rule A](candidates.md) offered 20 of 20 labelled lines, including 14 and 15.
The [single live attempt](https://modal.com/apps/alfio-caprino/main/ap-s2POyMJUy71uJDhZ1MxQzb)
at [ac1d33ab3](https://github.com/acaprino/daodan/commit/ac1d33ab3) failed before any judgement
was available. The [protocol and decision rule](judgement.md) were committed at
[38cd01a34](https://github.com/acaprino/daodan/commit/38cd01a34), before inference.

| Sites | Correct | Wrong | Unanswered |
|---|---:|---:|---:|
| Dynamic, catalogue host (1–3, 9–15) | 0 | 0 | 10 |
| Dynamic, other hosts (4–7) | 0 | 0 | 4 |
| Mixed (8) | 0 | 0 | 1 |
| Literal controls (16–20) | 0 | 0 | 5 |
| **All** | **0** | **0** | **20** |

[judgement.py](judgement.py) read the pinned public files as text on Modal. No project ran.
The batch held each site, up to three lines on each side and all labelled proof lines, deduplicated
by line number within each site. Secretlint checked the source before slicing and the task checked
the final payload. The model was asked for all hostnames and the target class without the labels.
The catalogue comparison uses `host` and `truth`. All 20 inspected targets are external, so even
a complete result would leave internal routes untested. Proof retrieval was supplied for this experiment.

At 10:11:47 UTC the guard recorded one Mukade invocation with 20 rows (8,695 masked bytes),
`janura-bench`, tools off. The task returned `box_engine_failed` in 639 ms
with no timeout, retry, token count or provider price. The private task withholds provider messages.
The cause upstream of that error is unknown. The 20 unanswered sites reflect one batch failure.
There is no host, catalogue or target accuracy to report against the 20/20 threshold.

Modal's billing report for the two app IDs showed **$0.00030111** for the live worker
(four checks passed, the live test failed in a 5.70 s pytest run) and **$0.00058493** for
the [earlier offline checks](https://modal.com/apps/alfio-caprino/main/ap-2LUjsEG8SzkL0jwH7rmyMc)
(four passed, two live tests skipped). Total **$0.00088604** on Modal. For comparison, 5.70 s
at two cores and 4 GiB gives about $0.00020 for pytest alone at [Modal rates](https://modal.com/pricing).
The gateway charge cannot be estimated from this response.

For a single replay use the Windows command above with `host_context=full`.

### Scanner controls

Keep the static oracle and per-project digests unchanged. Separately require two distinct
catalogue candidates, one based on a fixed DNS suffix and one based on a variable rule.
Neither may create a literal site. Dynamic userinfo, malformed ports, appended domains
and unrelated variables must add zero candidates. Compare all candidate tuples across
three fresh workers and both Node versions. On real projects report candidates separately.
Their presence cannot establish a true endpoint or count as an improvement in recall.

## Reproduction and decision

- The original [inventory trial](measure.py) awaits [conversion](../../docs/backlog.md#8-prove-che-aspettano-la-conversione-da-modal).
  For the old pin see [b972a8222](https://github.com/acaprino/daodan/actions/runs/49124754904).
  Fetch just the regular files in the sample. No install or command from those projects runs.
- The example revisions are Atuin `fd95859e`, Healthchecks `6c05a7ad`, Caprine `c3cbcf94`.
  The digest covers sorted tuples of technology, hostname, relative path and one-based line.
  Three fresh workers per Node version must return identical tuples. An independent API read of the same files
  checks the projection. These repetitions measure the scanner and are absent from production.
- Cold means a new process with the pinned tools already installed. Record median elapsed ms
  for staging, scanner and normalization, and maximum process RSS in KiB via Linux `getrusage`.
  Python's high water can include memory inherited from the fixture process. Never sum the peaks.
  Count only the files selected for the inventory.

## What changed

Stack Analyzer .12 already indexed rule hosts in `loader.ts`, exported them via `catalogue.ts` and collected
`HostMention` in the recursive payload. But `findings` in `cli.ts` selected only evidence, declarations
and children. Calling the full CLI to recover mentions would have serialized private dependency URLs.
Daodan therefore had two host passes over eligible files, including its own 119-line recognizer.
On failure of Node it could even report new Python-only results from a different read.

In [.14](https://github.com/acaprino/stack-analyzer-daodan/releases/tag/v1.27.6-daodan.14)
one Stack Analyzer invocation and one host pass operate on the hash-verified inventory. A valid cache hit costs
zero invocations. Staging and independent readers of imports and manifests still read files.
The registry contains 40 distinct hosts for 35 ids, all supplied by Stack Analyzer. Daodan verifies each
association and file before keeping the site as `host`, `mentioned`, `stack-analyser@1.27.6-daodan.14`.
It never infers installation, configuration, use or execution from it, even with a declaration elsewhere.
The same input does not create another history observation on a cache hit.

| Concern | Daodan before | Stack Analyzer .12 | Stack Analyzer .14 |
|---|---|---|---|
| Source | 11 Tree-sitter grammars | Regex over comments and strings | 15 bundled [Web Tree-sitter](https://github.com/tree-sitter/tree-sitter/blob/master/lib/binding_web/README.md) grammars |
| Config | PyYAML also accepted non-JSON | YAML with positions, dotenv token matching | JSON.parse validation, YAML document positions and [dotenv.parse](https://www.npmjs.com/package/dotenv) on templates |
| URL | urlsplit, checked port | authority regex, no userinfo | [WHATWG URL](https://nodejs.org/api/url.html#urlhostname), HTTP(S), exact canonical hostname, one terminal dot permitted |
| Deduplication | id, host, file, line | first host per file | id, host, file, line across nested components |
| Perimeter | inventory except known locks and registry metadata | extra directory and test exclusions | explicit inventory wins, standard exclusions for standalone defaults, no live dotenv, no known locks |
| Error | separate host checker, some read failures became empty | 500,000-byte limit and silent omissions | eight concurrent reads of at most 2,000,000 bytes, per-file reason, no parser excerpts |

### Custom code that remains

- Against `82199a43d`, the five Daodan runtime modules for the scanner, recognition, registry,
  host detection and attribution changed by +154/−270 lines including deletion of `registry_hosts.py`.
  Stack Analyzer's two host modules total 298 lines including grammar maps and comments (previously 167).
  Across those seven files the net change is +15 lines. The gain is a single detector. Tree-sitter supplies
  syntax. Selecting literal nodes, Vue script language, Dart delimiters and safe interpolation boundaries
  still requires grammar-specific knowledge. The adapter uses AST positions,
  skips comments and never expands project values. Only a fixed prefix through `/`, `?` or `#` permits
  a dynamic tail. No pattern scans source text for strings.
- JSON.parse has no source positions. YAML provides scalar locations after JSON validation. dotenv
  returns a dictionary without locations, so an assignment must parse identically on its line and in
  the document. Multiline or overridden values in dotenv, composed strings, escaped source schemes
  and generated hostnames are outside this literal-only guarantee. Lines identify scalar starts.
- The URL adapter restricts permissive WHATWG normalization and uses the catalogue to select a service.
  The CLI projection drops legacy tuples and URL-bearing identifiers. These are structural checks.
  Secretlint remains the only secret detector. The full legacy CLI is unsuitable for evidence storage.
- Daodan keeps the inventory boundary, typed projection, deduplication, history, gaps and confidence
  policy. It supplies no URL or literal parser. These checks require the local registry, inventory or
  scan identity. A SHA-256 receipt in the user cache lets Daodan reuse only the exact published bytes of
  each working record, including attribution. Its key covers the path and the scanner's release hash.
  A failed scanner contributes no new signs. Only a prior site for unchanged inputs
  can survive, marked by its original scan and a gap. A completed scan replaces the previous signs.

## Results on 13 December 2026

[Original Stack Analyzer tests](https://github.com/acaprino/stack-analyzer-daodan/actions/runs/49106767499)
passed 3,293 tests. [The .13 suite](https://github.com/acaprino/stack-analyzer-daodan/actions/runs/49126098762)
passed 3,323. A [new regression test](https://github.com/acaprino/stack-analyzer-daodan/actions/runs/49128535794)
reproduced a YAML tag warning that included a source excerpt on stderr. The manifest readers now suppress
those diagnostics and preserve parser errors as failures. [The .14 release](https://github.com/acaprino/stack-analyzer-daodan/actions/runs/49128893475)
passed 3,324 tests, the socket trap, execution canary, isolated missing grammar and packed CLI checks.
The downloaded archive is 6,815,990 bytes at commit `fb86dc0ceb043ea111275423e53f425e2b3a4712`.
Its SHA-256 `3b1bca0ab9bc5bae56c2ecd73194114329e7226d269356264a1d865380d146f6`
matched the workflow and release asset. Verified the package version and 15 WASM grammars before pinning it.
The [subsequent develop build](https://github.com/acaprino/stack-analyzer-daodan/actions/runs/49130310887)
at `a7238947` passed the same 3,324 tests. Comparing the archives found all 3,863 release files byte-for-byte
identical and two additional repository instruction files on develop. The release tag and pin remain unchanged.

### Coverage

The [.12 baseline](https://github.com/acaprino/daodan/actions/runs/49124754904) had 21 expected sites
in its inventory and omitted two files. The [first .13 run](https://github.com/acaprino/daodan/actions/runs/49126438784)
recovered 21/21, including the negative control for invalid JSON. Moving Ruby and Dart into `stack_sources`
then brought both missing files into scope, with no change to symbol extraction. The integration test also covers `.pyw`, `.jsx`, `.mjs`, `.cjs`, `.mts`, `.cts`, `.exs` and `.kts`
for 23 source extensions in total. Template suffixes are `.example`, `.sample` and `.template`. The [expanded run](https://github.com/acaprino/daodan/actions/runs/49127490031)
found all 23 sites with no extra site. The .12 CLI itself emitted zero mentions in every row.

| Fixture sites | Expected | Old Python | .12 raw API | .14 API and Daodan |
|---|---:|---:|---:|---:|
| Python, JavaScript, TypeScript, TSX, C#, Elixir, Go, Java, Kotlin, PHP, Rust, one each | 11 | 11 | 11 | 11 |
| Swift | 1 | 0 | 1 | 1 |
| Vue script and attribute | 2 | 0 | 1 | 2 |
| Ruby, Dart | 2 | outside inventory | outside inventory | 2 |
| JSON with userinfo, mixed case and terminal dot | 1 | 1 | 0 | 1 |
| YAML multi-document and YML | 3 | 3 | 2 | 3 |
| .env.example | 1 | 0 | 1 | 1 |
| Two Python lines under the caller's test perimeter | 2 | 2 | 0 | 2 |
| Invalid JSON, comments, dynamic authority, lockfile | 0 | 1 | 0 | 0 |

Python had 17 true sites, 1 false positive and 4 missed sites on its own perimeter.
The .12 API had 16 true sites and missed 5 there. The two additional omissions were inventory limits.
The 40 catalogue hosts are also exercised with userinfo, a port, path, query and fragment, alongside 40
lookalikes. Tests also cover omitted and malformed fields, partial YAML, unavailable tools and grammar,
duplicate component evidence, a changed source, retry, receipt verification, history and graph edges.

### Real projects

| Project | Inventory | Old Python | .12 raw API | .14 API and Daodan | Delta against Python |
|---|---:|---:|---:|---:|---|
| Atuin | 716 | 9 | 4 | 9 | Identical digest |
| Healthchecks | 707 | 19 | 15 | 19 | Identical digest |
| Caprine | 28 | 0 | 0 | 0 | Identical digest |

The old API lost five Atuin sites on repeated lines and four Healthchecks sites including a test file.
All 28 old Python sites have identical service, host, file and line in the new output. This is a differential
comparison, with no independent ground truth for undiscovered real URLs. All three projects had an existing
`evidence_outside_snapshot` gap on ordinary evidence, with no host gap. The fixture has one expected
`invalid` gap. `measure.py` now requires both identical production/API sites and the recorded real-project digests.

### Elapsed time and memory

The cells give **median milliseconds / peak Node KiB / peak Python worker KiB**. Each pair compares
three independent starts on the same runtime. Use [the original Modal image run](https://github.com/acaprino/daodan/actions/runs/49124754904),
[the product runtime replay](https://github.com/acaprino/daodan/actions/runs/49129962244) at `ff84f1c78` and
[the .14 replay](https://github.com/acaprino/daodan/actions/runs/49129345044) at `517d0031c`.
The original Stack Analyzer plus Python and the new Stack Analyzer see the same real files. The full synthetic set gained
Ruby and Dart. The two Node versions produce exactly the same new sites.

| Sample | .12 on Node 22.23.4 | .14 on Node 22.23.4 | .12 on Node 24.22.3 | .14 on Node 24.22.3 |
|---|---:|---:|---:|---:|
| All grammars | 475 / 129352 / 119136 | 5067 / 442516 / 119032 | 427 / 152764 / 119128 | 1713 / 3421500 / 115996 |
| Atuin | 1710 / 143172 / 264528 | 1909 / 166504 / 264504 | 1550 / 173124 / 264968 | 1735 / 189816 / 264504 |
| Healthchecks | 2364 / 143880 / 264528 | 3471 / 283756 / 264504 | 2182 / 174564 / 264968 | 3361 / 422096 / 264504 |
| Caprine | 407 / 127772 / 264528 | 557 / 165684 / 264504 | 357 / 150804 / 264968 | 448 / 187000 / 264504 |

A single host pass saves a second implementation. It also brings the cost of loading and parsing
with the bundled grammars. The .14 CLI peaked at 432 MiB on the product Node and 3.26 GiB on the
Modal image Node in the multi-language fixture. The same issue was visible on
[.13](https://github.com/acaprino/daodan/actions/runs/49127997940). The 1 GiB old-space limit bounds
only that part of V8's heap. Native and WASM allocations can take the process beyond it. A heap kill, parser failure or timeout
cannot count as proof of absence. On real samples the Node peak rose from 141 to 277 MiB on
the product runtime. Median whole-step time rose by 199 ms for Atuin, 1,107 ms for Healthchecks and
150 ms for Caprine. These are small samples on separate Modal containers. They measure cold starts
and do not isolate the cost of each parser.

### Remote tests

- [Baseline Daodan](https://github.com/acaprino/daodan/actions/runs/49123979232) passed 215 focused tests.
  [The new CLI expectation](https://github.com/acaprino/stack-analyzer-daodan/actions/runs/49124285806)
  and [the new integration expectation](https://github.com/acaprino/daodan/actions/runs/49125222885)
  failed on the old behavior.
- [Full suite at the .14 pin](https://github.com/acaprino/daodan/actions/runs/49129345459) passed
  6,060 tests and 1,613 subtests across 32 groups, with 234 skips, 9 warnings and no failures.
  The execution canary confirmed that the installed CLI read the project and skipped all six traps.
  The [pipeline rebuild](https://github.com/acaprino/daodan/actions/runs/49130269946) used the integrated
  Build Units revision and checked the generated scanner entry against the committed data.
- [Full suite after integrating Build Units](https://github.com/acaprino/daodan/actions/runs/49130217657)
  passed 6,077 tests and 1,613 subtests in 276 s on 32 shards. There were 234 skips, 9 warnings and
  zero failures. A later upstream change to the opt-in Kiri runtime test did not change production code.
  Neither test count includes the separate four-case host benchmark.
- [Focused Python coverage](https://github.com/acaprino/daodan/actions/runs/49130432620) ran 226 tests
  and 28 subtests at `9e2e68728` with pytest-cov in a separate Modal image. The nine test files cover
  1,243 of 1,465 statements (85%) across five modules. Coverage was 96% for `stack_analyser`, 94% for
  `stack_recognition`, 85% for `technologies`, 84% for `service_registry` and 75% for `registry_build`.
  These are statement counts on the focused selection. The Stack Analyzer workflow runs Vitest without coverage.
- [Verify on develop](https://github.com/acaprino/daodan/actions/runs/49130827566) passed on Linux
  and Windows, including 262 viewer checks, 48 taxonomy and reference tests and 132 security
  and version tests with 14 integration cases deselected.

## Optional host review on 13 December 2026

[Release .15](https://github.com/acaprino/stack-analyzer-daodan/actions/runs/49149076907)
at `3a950867fedd0d9fe1fab6196a05c2aaa6bf4692` passed 3,325 tests and the isolated archive
checks. The downloaded package was 6,817,001 bytes. Its tag, CLI, internal version, 15 WASM
grammars and SHA-256 `eec4a33c335e321b4645840533a3131301650e234283ed1824d46fb71292227d`
were verified against the asset and workflow before updating Daodan. The [install and
execution canaries](https://github.com/acaprino/daodan/actions/runs/49149374265) passed all 52 tests.

### Same scan, two separate outputs

The [replay](https://github.com/acaprino/daodan/actions/runs/49149349517) ran three cold workers per
runtime at `6ddfc4919`. Figures give median ms / maximum Node KiB / maximum worker KiB. No model
ran in this measurement. The synthetic set adds two files. All real file sets and site digests
match the baseline, and Daodan agrees with the independent API read on every literal site.

| Sample | Files | Mentions | Candidates | Node 22.23.4 | Node 24.22.3 |
|---|---:|---:|---:|---:|---:|
| Fixture | 25 | 23 | 2 | 4702 / 471856 / 120080 | 1616 / 3398624 / 117044 |
| Atuin | 716 | 9 | 0 | 2099 / 166376 / 264528 | 1981 / 195212 / 264528 |
| Healthchecks | 707 | 19 | 0 | 3384 / 283288 / 264528 | 3347 / 426392 / 264528 |
| Caprine | 28 | 0 | 0 | 547 / 165892 / 264528 | 451 / 187696 / 264528 |

The fixture had 0 missing and 0 extra literal sites. Both expected dynamic candidates and no
others survived. The three real samples contain no qualifying candidates, so there is no
measurement of real dynamic recall or model accuracy from them. Node 24 still uses over 3 GiB
at the mixed-grammar peak. Timings on distinct containers do not predict production latency.

### Why these adapters remain

- Compared with `a7238947`, Stack Analyzer adds 84 lines and removes 12 across five runtime files.
  Tree-sitter identifies an interpolation and its boundaries. A placeholder lets WHATWG validate
  the remaining authority without expansion. Only a unique endpoint from an existing rule or
  fixed DNS suffix can cross the CLI. There is no second parser or separate project walk.
- Compared with `ca66dcc43`, the Daodan runtime change adds 224 lines and removes 35 across ten
  Python files. The 111-line delegated task defines the question, selects
  verified rows and joins the answer to citations. A model cannot supply a host, a file,
  free-form notes or an evidence grade. The shared runner handles masking by Secretlint, schema
  validation, transport via Mukade, cache receipts and withholding private diagnostics.
- The pipeline, attribution, snapshot and read adapters keep proposals out of selectors, graph
  construction and historical signs. Scan identity, setting, task version and a receipt determine reuse.
  The two bases for one site are distinct. Failures stop the batch sequence. A read makes no model call.

### Dynamic coverage and model boundary

[The dynamic replay](https://github.com/acaprino/daodan/actions/runs/49149939082)
exercised the same 23 source extensions and four configuration forms with an unknown label.
The seven grammars returning a candidate were Python (`.py`, `.pyw`), JavaScript (`.js`,
`.jsx`, `.mjs`, `.cjs`), TypeScript (`.ts`, `.mts`, `.cts`), TSX, Vue script, Ruby and
Elixir (`.ex`, `.exs`). The 14 extensions yielded exactly 14 candidates and zero mentions.
C#, Dart, Go, Java, Kotlin including scripts, PHP, Rust and Swift did not expose a supported
identifier in these examples. JSON, YAML/YML and dotenv templates provide scalars, without
a trustworthy expression AST. These cases stay unresolved. No formatting call, environment
lookup, inferred URL, variable value or partial URL goes to the model.

The model task uses the normalized rows only. Its offline checks cover one call across two pipeline
passes, no call when the scanner fails, rejection of invented references and unsafe output,
secret masking unavailable, private provider errors, digest and receipt changes, old signs and abstention.
[The gateway controls](https://github.com/acaprino/daodan/actions/runs/49148738967)
failed on both configured profiles. The separate [HTTP control](https://github.com/acaprino/daodan/actions/runs/49148966188)
timed out connecting to Janura after 120.04 s. The [EU replay](https://github.com/acaprino/daodan/actions/runs/49149435485)
also failed before any model result. These failures establish neither a model judgement nor a measured
quality score.

The [complete suite](https://github.com/acaprino/daodan/actions/runs/49149832419) with the
[rebuilt page](https://github.com/acaprino/daodan/actions/runs/49149370820) at `fc0c9b949`
passed 6,164 tests and 1,620 subtests, with 240 skipped and 9 warnings across 32 groups (177 s).
The earlier suite ran before the page commit and failed only its generated-data comparison.
[Serial coverage](https://github.com/acaprino/daodan/actions/runs/49150094073) passed 110 tests
and skipped one opt-in live test. It exercised 71 of 71 statements in the delegated host task.
The first serial run exposed two tests sharing a writable scanner snapshot. Each now uses its own.
The [final focused replay](https://github.com/acaprino/daodan/actions/runs/49150163878) at
`1dd159687` passed 119 tests with one live test skipped, including the exact dynamic extension
set and the input budget for `hostHints`. These selections overlap with the full suite.

### One authorized synthetic live check

[One Sonnet request through OpenRouter](https://github.com/acaprino/daodan/actions/runs/49150432711)
passed in 6.69 s on Modal. The temporary test at `bc6045f7c` checked the three exact synthetic
rows after masking, prohibited tools and disabled retries. It sent no project data. The literals
in a test and an example retained `mentioned` and received the respective contexts. The domain
hint received `unclear` and generated no proposal. All three citations were answered without
gaps. This checks abstention and the real transport. A positive dynamic proposal is covered
by the controlled engine tests. The standard opt-in live test continues to use Janura.

## Cold Step 8 comparison · 1 January 2027

**Example.** Checkout and refunds share a URL builder. One caller reads a key with two
deployment profiles. The other supplies a literal. The use window belongs to both, but
only checkout should have a configuration line and the two profile references.

Freeze these checks before the first run on top of `b99f013b0`. Run
`gh workflow run mercury.yml --ref <branch> -f sites=all`. No project execution or model.
Read the logs for `CONTEXT`, `ROUTES` and `SUFFIX`. Never print the source or its settings.

1. For each of the 20 unchanged single-file cases, build an empty-cache snapshot as in
   `test_flow_addresses`. Extract only unresolved sites from the links, before consulting
   `proof`. Compare use ±3 by itself and with the graph locations against **all** annotated
   lines per case. Count resolved exclusions, missing packets, missing lines and wrong
   function separately. No judgement accuracy can be measured here. Retain the graph as
   partial evidence if it loses no nearby line and misattributes nothing. Report a miss
   even if the remaining text could suggest a host.
2. On the shop fixture require web.py:4, parameter 3, checkout 7 → declaration and key 6
   (live/test, line 5 in each Compose file), refund 9 alone. Require a separate imported
   definition, no private text or runner values, and no packet on a failed check.
3. On both HTTP fixtures load the saved SCIP index and offer only the router rules. Compare
   (caller, target, site, route) with the hand-written wrapper rules, then disable wrapper
   application and finally the client table too. Require the exact baseline with explicit
   rules, six TypeScript and three Python wrapper caller/handler pairs and no invented edge.
   Check the internal POST /api/orders both directly and via a wrapper, computed URL (gap)
   and GET /api/twin (two candidates, no edge) independently with the recorded Noir routes.
   Keep each reader if dropping it loses a proven edge.
4. Compare a whole fixed suffix following a variable label with catalog hosts. Count one
   unique and one shared catalog hit separately. Require abstention on a non-boundary,
   unknown suffix, extra label, userinfo, bad port and dynamic tail. Reject any promotion
   to a host, service or route. An exact literal remains the control.

### First cold reading · 1 January 2027

Protocol `b71f7ea24`. [Mercury at `052dec992`](https://github.com/acaprino/daodan/actions/runs/53137377177)
passed 378 tests and 128 subtests, 113 registry/stack checks and 51 benchmark cases.
The [pre-change checks](https://github.com/acaprino/daodan/actions/runs/53137210756)
failed on the missing candidate and context fields.

| Fixture | Route edges | Without wrapper proofs | Without either reader | Distinct wrapper pairs | Wrapper report gaps |
|---|---:|---:|---:|---:|---:|
| TypeScript | 7 | 1 | 0 | 6 | 53 |
| Python | 5 | 0 | 0 | 3 | 9 |

The explicit rules reproduced the same 12 edges. Keep both readers. Several calls can reach
one handler. The report counts refusals to prove a wrapper, including rewritten parameters
and computed paths. It does not count lost route edges. Both internal POSTs matched.
The computed path stayed open and the tied GET kept both candidates. Catalog controls
gave 1 unique and 1 shared suffix, 6 abstentions, 1 exact host and 0 promotions.

Without SCIP, 11 inferred and 5 literal sites were outside the cold comparison. All four
unresolved sites yielded packets with the graph owner. Both nearby and graph got **1/4**
complete (9). Missing lines were 158 in 7, 74 and 104 in 8 and 60 in 13. The caller/profile
and imported-definition fixtures passed. This measures line selection alone.

**Follow-up rule before replay.** Step 6 already identifies the lexical declaration of
a parameter even if Step 8 cannot determine its value. Include those coordinates only
for unambiguous public authority holes. Keep the same scorers, annotations and exclusions.
Require no lost nearby proof, no owner change and no changes to any host or edge.

### Lexical replay · 1 January 2027

After merging #315, [Mercury at `781037862`](https://github.com/acaprino/daodan/actions/runs/53137775780)
passed 385 tests and 128 subtests, 113 registry/stack checks and 51 benchmark cases.
Same 16 exclusions, 4 packets, 0 owner changes and 0 lost nearby proofs. Nearby stayed at
1/4. The graph reached **2/4 complete** (7 and 9). The callback parameter at 158 shares
a line with its inputs. This does not resolve either host. Case 8 still lacks caller lines
74 and 104. Case 13 lacks the distant Python binding at 60 without the index. Keep this
as partial evidence. Wrapper, internal route, suffix and exact-host results were unchanged.

## Cited address judgements · decision before execution · 1 January 2027

**Example.** One caller supplies `api`, another supplies `messaging`. A shared
template contains the service domain. A proposed complete host must cite both
parts. An absent caller, a guessed name or a conflicting route stays visible as
missing evidence.

Start with case 8, then score the same 20 pinned sites under the [original rule](judgement.md)
and two synthetic internal requests (POST /api/orders and tied GET /api/twin).
Use the production private task and one Janura draw per arm on Windows Actions.
The reference arm supplies the labelled lines plus the use window. The cold arm
supplies only graph-selected evidence from the single-file snapshot without SCIP.
Give both the same question. Keep case 8's two reference callers separate from
the broader full-file caller census. Do not repair answers or consult labels to
collect cold evidence. Give each line a local number and withhold repository names.
A missing citation, duplicate or unsupported host is unanswered. Keep exact host
sets and target class separate from route method and path. Require all 20 exact and
both internal methods and paths to claim parity. Report missing evidence separately
from wrong answers with evidence, along with run time and available token counts.
A failed transport leaves quality unmeasured. Use the existing automatic masking,
no raw answers or excerpts in the log. Never replace a literal or enable a model by
default. Require the internal tie to retain both candidates without a certain edge.
