# Minimum product · release 0.1.0

## Status

The [release](https://github.com/acaprino/daodan/releases/tag/v0.1.0) closed W5. The team measured the
candidate on 24 December 2026, repeated the affected cases after fixes on 25 December and opened the published
Windows zip on 26 December. The [release scorecard](#d285--release-010-scorecard-25-december-2026)
includes the limits. These results belong to those revisions.

[W0 packages](w0.md) · [W2 commands and calls](w2.md) · [W2 modules](../module-discovery/w2/README.md)
· [W3 controls](w3.md) · [Pilot](pilot.md) · [W4 graph](w4.md) · [Findings](findings.md)

## Question

Can someone install Daodan, understand a project's structure, run it safely, trace a real action to its
effect and tell what remains unknown?

## Component

The nine analysis steps, the packaged App, CLI and MCP. The [plan](../../docs/plans/prodotto-minimo/piano.md)
defines the five promises. The [original report](https://github.com/acaprino/daodan/blob/0e922179d9ba5f96e31ce4891ebbf1fc3c9edede/benchmarks/minimum-product/README.md)
keeps the intermediate comparisons, run identifiers, package hashes and timing breakdown.

## Method

[select_cases.py](select_cases.py) froze [the cases](cases.tsv) from `1f43562d3`. The file includes
excluded projects with a dash. Each eligible case had a `graph.json`, a pinned `source.json`
and at least one module in a language listed in [Result](#result). Mixed projects
count once. Android enters static coverage. Execution covers Chromium web, Electron, Tauri Linux,
Tk/ttk, Qt 6 and GTK 3/4 on Linux. Advisory checks cover npm, PyPI and crates.io.

The drivers below share [_meter.py](_meter.py) for the main comparisons. The [results](results/)
preserve the original records and targeted retries. For a new run follow
[Real proofs](../../docs/development.md#real-proofs). The [retired VM launcher](https://github.com/acaprino/daodan/blob/c3f116eca/benchmarks/minimum-product/modal_gate.py)
scheduled [native](native.py), [edited](edited_calls.py) and [observed](observed_calls.py) cases.
A case without a GitHub Actions runner awaits [conversion](../../docs/backlog.md#8-prove-che-aspettano-la-conversione-da-modal).

The thresholds in the wave reports describe the release decisions. Since 26 December 2026,
one project can demonstrate a general mechanism when the official tool or contract supports it
and positive and negative tests distinguish the cases. See [the project rules](../../AGENTS.md).

## Decision rule

Freeze pins, labels and settings before measuring. Record each numerator, denominator, missing case,
cause, revision and run. Separate fast from full scans. A missing run or label leaves the comparison open.
A retry replaces only the lost observation. W5 required all five promises on the candidate, with
[DR-D28](#dr-d28-targeted-recheck-at-b01b7dc80-25-december-2026) covering the affected cases after fixes.

| Promise | Required evidence |
| --- | --- |
| Installs | Both downloads match the release version, open and pass the required smoke checks. |
| Understands structure | Preserve inventory, readings, module, call and entry results on paired cases under the W2 thresholds. |
| Runs safely | All five projects meet their [pilot objectives](../module-runtime/README.md#d071--base-pilot-targets-before-execution). Explain every failed start. No isolation breach or unauthorized approval. |
| Shows a real flow | Both guided actions reach their effect in a single run each. Neither paired negative control produces the effect. |
| States uncertainty | Assess all 20 calls in each wave with zero false certainties. Pass 12/12 advisory and 5/5 masking controls, with no leaks or false masks on the controls. Explain all gaps, agree on shared App/CLI/MCP requests and close all in-scope findings. |

### W2 thresholds

Preserve reviewed correct outcomes. Compare both revisions on any revised reference. Score new cases
separately. A gain in one family cannot compensate for a loss elsewhere.

- Inventory and reading require 15/15 paths and 23/23 readings, including vendored Linkding and Chalk,
  and zero unexplained differences in repeat and incremental scans.
- Stack keeps all 234 pins and requires a positive and negative control per rule. Keep module-level
  precision and recall separate from historical repository matches.
- Modules require at least 45/45 fast and 43/45 full runs with no loss of repeatability, ownership,
  unit or edge precision and recall. D04.7 targets two spurious Python units, 27 file owners, three
  uv edges and 13 missing plus 13 spurious Maven edges in [four projects](../module-discovery/results/causes.md).
- Calls retain nine confirmed direct targets and ten omission pairs. Review each dispatch site.
  Keep all five routes without false fusions or extras. For the three pages and three listeners, record
  a recovery or an evidenced gap. Only recoveries count.
- F3, F7, F12 and F13 must pass without expected failures. See the [CI comparison](w2.md#matrix-comparison)
  for command declarations and labels.

### Same 20 calls across W2–W4

Join [ten direct and ten dispatch sites](calls.tsv) by case, revision, file, line of the called name,
name and scenario. Count each site once per wave. Keep missing or blocked sites in the denominator
and the ten omitted documents outside it.

| Wave | What counts |
| --- | --- |
| W2 | An independently supported concrete declaration. Keep candidates separate. |
| W3 | A trace to an identified target in that execution. Also report traces on sites unresolved in W2. |
| W4 | At least one supported concrete target and its evidence in the graph. Keep conflicts and unobserved candidates. |

**Example.** A payment method is declared on an interface. Daodan can confirm that declaration.
Without evidence of the implementation, naming one as certain fails the check. A missing candidate
is a coverage gap.

## Result

At `1f43562d3`, **234 of 238** cases qualified. The four outside the language scope were ice-macos,
monitorcontrol, wikipedia-ios and zls. Language counts overlap.

| JavaScript | TypeScript | Python | Go | Rust | C# | Java | Kotlin | C | C++ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 130 | 92 | 66 | 43 | 40 | 26 | 22 | 17 | 12 | 11 |

### W1 measurements on 21 December

The first [inventory and reading checks](https://github.com/acaprino/daodan/actions/runs/50759480082)
matched 14/14 and 23/23. [Native results](results/native.jsonl) gave 9/10 direct calls, 5/5 routes,
0/3 pages and 0/3 listeners. [Advisory verdicts](https://github.com/acaprino/daodan/actions/runs/50758576221)
were correct in 9/12 cases. [Masking](https://github.com/acaprino/daodan/actions/runs/50758576046)
passed 2/2 text controls and blocked 0/3 binary archives. The later comparisons follow.

### D03.1 and D04.1 · Existing structural evidence

The [matrix](../stack-coverage/matrix.json) at `4b2384202` covered 234 pins and 857 registry IDs.
The 64 `fixture_08` projects yielded 1,469 historical repository matches across 479 IDs.
The [module report](../module-discovery/results/report.json) at `5c46b2bf` pooled completed runs.
Divide correct by detected for precision, by expected for recall. Two Polar timeouts changed its weight.

| Scan | Finished | Units correct / detected / expected | Files correct / listed | Edges correct / detected / expected | Three identical runs |
| --- | --- | --- | --- | --- | --- |
| Fast | 45/45 | 318 / 336 / 963 | 14,787 / 65,394 | 390 / 636 / 2,289 | 15/15 |
| Full | 43/45 | 627 / 863 / 797 | 43,731 / 53,912 | 1,154 / 1,365 / 2,007 | 14/15 |

## D01.1 · Inventory boundaries

[inventory.py](inventory.py) reads pinned Git blobs into disposable repositories. It varies tracking,
ignore rules, vendor paths and Git attributes, and injects read failures. Compare presence, language,
exclusion and gap against [the original fourteen labels](https://github.com/acaprino/daodan/blob/82dcf0e05/benchmarks/minimum-product/inventory.tsv).
Use `--checkouts /work/checkouts` for fixtures or `--snapshots /work/snapshots` for original sites.

## D01.2 · Bundled sources and repeatability

DR-D8 retained 13 controls, included Linkding's `Readability.js` and added Chalk's `supports-color/index.js`.
Both new expectations require the `vendored` label. The [15 controls](inventory.tsv) went from
[13/15](https://github.com/acaprino/daodan/actions/runs/50790535609) to
[15/15](https://github.com/acaprino/daodan/actions/runs/50790876741).

### DR-D8 · Links through bundled files

[bundled.py](bundled.py) compared CSS strategy inputs on the same eight [snapshots](../stack-coverage/module-comparison.json).
The working rule required a loss in at least two projects. At `8e6d6b3ca` 42 scripts and 11 sheets were
missing. At `0410a4dcb` all 4,597 eligible paths were offered. The [parser tests](../../tests/test_codebase_map_css_stage.py)
cover links separately. This count establishes neither installation nor execution.

## D02.1 · Whole and partial readings

[reading.py](reading.py) checks complete and damaged source pairs plus a complete SQL control. Require
the surviving declarations, coverage, bindings and error ranges defined by [step 2](../../docs/architecture/steps/02-read-code.md).
Python retains lexical coverage. SQL must ignore a table in a comment or string. The
[first 19/21 result](https://github.com/acaprino/daodan/actions/runs/50759039708) exposed a mistaken
expectation. A free C++ call may have another overload. Keep it unresolved and test a separate member pair.

## D02.2 · Incremental readings

[test_incremental.py](test_incremental.py) compares a clean read with edits, renames and deletions
of each of the 23 texts and a stylesheet. Interrupt reading, parsing and validation independently.
At [`6141eb2c5`](https://github.com/acaprino/daodan/actions/runs/50791953549), 72/72 checkpoints
matched and 3/3 interruptions kept the previous database byte-identical and readable.

## D05.1 · Call sites

[calls.py](calls.py) reads each snapshot, pre-map and native index from the case directory.
[static_controls.py](static_controls.py) compares the same caller with an absent and an empty index
document. All [10/10 omission pairs](https://github.com/acaprino/daodan/actions/runs/50768329243)
distinguished `no-document` from `no-occurrence` without an engine destination.

## D06.1 · Routes, pages and event handlers

[entry_measure.py](entry_measure.py) matches [labels](entries.tsv) by file and path plus method for
routes, and file, line and name for events. Score handler binding separately. The five Robot Shop
`GET /health` routes belong to different modules. [The Linkding controls](https://github.com/acaprino/daodan/actions/runs/50759992311)
isolated lost listeners after `.bind(this)`. Next.js 14.2.3 lacked `next typegen`. The release found
zero of three pages. [The 26 December result](w2.md#entries-d062) found all three.

### W1 native measurements

[native.py](native.py) covered twelve projects at `534f7f00d` with four CPUs, 16 GiB and 3,600 seconds
per driver. The [records](results/native.jsonl) include case revisions and approvals. The Ardalis
retry replaces only the direct call missed because its name was on the following line. It remained
ambiguous. Eight dispatch sites lacked alternatives and two needed review.

### W2 native call comparison

[edited_calls.py](edited_calls.py) prepends a newline in each distinct caller and shifts only affected
labels. Keep the native index and the simulated partial coverage in separate stores.
[Edited results](results/native-edited.jsonl) · [Interface rerun](results/native-interfaces.jsonl)
· [Case comparison](w2.md#native-indexes-after-the-edit).

### Declaration controls

Check [four declarations](interfaces.tsv) in two projects. Distinguish a bodyless method from one
with a body and recheck direct targets in C#, Java and Kotlin. Execution requires independent evidence.

## D07.1 · Pilot

The [five project targets](../module-runtime/README.md#d071--base-pilot-targets-before-execution)
distinguish declared commands, proposals and unlabelled goals. The [pilot](pilot.md) separates
the automatic `base-1` run from active desktop exploration.

## D08.1 · Two flows from the gesture to the effect

**Example.** Robot Shop confirms two additions of Stan. The displayed total and the Redis cart
must both reach €134. A confirmation alone can hide a lost update.

[flows.tsv](flows.tsv) pins gestures, source sites, handlers, expected values and controls.
[static_controls.py](static_controls.py) checks the source lines. [test_flows.py](test_flows.py)
covers the controls. The [driver](flow_probe.py) followed each write in a single run.

### Decision rule for the flows

Require 2/2 complete flows in order and 2/2 paired controls with a visible confirmation and a missing
effect. A missing observation leaves the flow open. No result can combine observations across runs.

### Negative controls

- Robot Shop normally moves from €67 to €134. With browser caching disabled, a five-second Redis pause
  lets both additions read the empty cart. Both succeed on screen but the cart holds one article.
- Linkding normally saves one bookmark. A trigger removes the row. The closing page appears but neither
  the list nor `bookmarks_bookmark` contains the new bookmark.

### Before a run

Use separate data for each run. Start Robot Shop at `/` and approve the AngularJS host once if requested.
Use default SQLite for Linkding, a unique `https://bookmark.invalid/{run}` and a test login. Keep credentials,
cookies and form tokens out of the evidence. [The measured flows](web-flows.md) retain the failed
attempt to overlap cart reads as well as the retry.

## D09.1 · Recorded component versions

[The twelve cases](../../tests/test_security.py) use one synthetic advisory each for npm (2.1.0 → 2.1.1),
PyPI (1.9 → 1.10) and crates.io (1.9.9 → 2.0.0). Each checks an affected version, a fix, a private source
and a missing catalog. The initial 9/12 became 12/12 in D09.2 when all three private selections
remained visible as `unsupported_source` without a public advisory.

### DR-D17 · Offline comparison

The affected and private controls have identical ecosystem, name and version. Exporting only those
fields to a second scanner would lose the distinction. The [shared matcher](../../docs/adr/2026-12-13-check-dependencies-against-one-verified-local-edition.md)
retains the source evidence. No second scanner ran.

## D10.1 · Isolation

[Host and runtime checks](isolation.md) and [Linux replay](isolation.md#d102-results-on-linux)
cover host launch paths and interrupted preparation. Windows lifecycle checks have separate scope.

## D16.1 · Five historical masking groups

[Five synthetic cases](../../tests/test_secrets_minimum_product.py) covered a Kubernetes Secret,
an XML property list and three binary PKCS#12 archives (`.p12` and `.pfx`). The first run masked
both text controls but failed to refuse all three archives.

### D16.2 · The same formats at every channel

[Channel tests](../../tests/test_secrets_channels.py) include the archive refusals.
[Results by format](../secret-detection/README.md#each-format-at-each-channel-21-december-2026).

### D16.3 · Repeat on the labelled projects

[Across 80 projects](../secret-detection/README.md#d163--detection-after-the-key-store-change-22-december-2026),
the three archive gains brought detection from 36 to 39 of 40 provider groups. One group duplicates
a credential under a different span.

### D16.4 · Values given in the conversation across the protected channels

**Example.** Ada supplies a test database password in the App conversation. The vault encrypts it.
The log shows a masked value and no protected channel carries its plaintext.

[The channel suite](../../tests/test_secrets_channels.py) follows two text controls and one conversation
value through dialogue, vault, container logs, prompts, reports, project files and copies.

## D28.6 · Single candidate measurement at `fa44b825f` (24 December 2026)

### Candidate scorecard at `fa44b825f`

[Verify](https://github.com/acaprino/daodan/actions/runs/51672056225) passed before the candidate runs.
The release stopped on seven findings. The records cover the [45 module runs](../module-discovery/w2/candidate-final.jsonl),
[static calls](results/native-edited-2026-12-24-candidate.jsonl), [observed calls](results/observed-calls-2026-12-24-candidate.jsonl),
[pilot](results/pilot-2026-12-24-candidate.jsonl) and [review tests](findings.md).

### Non-Kiri findings execution time (criterion 3, for `Verify`)

The ten files ran in 24.72 seconds on Linux, with 271 passes, two failures and 12 deselections.
The [current Verify configuration](../../.github/verify.json) defines the actual checks.

### Full cost of `D28.6` (criterion 4)

The 17 historical runs consumed 21,051.62 seconds of compute, including 19,559.44 seconds in Kiri.
No model calls ran. See the [breakdown](https://github.com/acaprino/daodan/blob/0e922179d9ba5f96e31ce4891ebbf1fc3c9edede/benchmarks/minimum-product/README.md#full-cost-of-d286-criterion-4).

### DR-D28 targeted recheck at `b01b7dc80` (25 December 2026)

[PR 236](https://github.com/acaprino/daodan/pull/236) and [PR 237](https://github.com/acaprino/daodan/pull/237)
closed R-0017 through R-0023. Keep the original rows for unaffected cases.

- R-0017 fixed the JDK 27 failure. [Actual](../module-discovery/w2/candidate-recheck-2026-12-25-actual.json)
  regained two units, one edge and 22 owners. JavaPoet and Klaxon regained
  [static](results/native-edited-2026-12-25-dr-d28.jsonl) and [observed](results/observed-calls-2026-12-25-dr-d28.jsonl) calls.
- R-0018 and R-0019 [ran both blocked pilots](results/pilot-2026-12-25-dr-d28.jsonl).
  LLDAP had 170 passes and five failures. Paperless-ngx had three passing UI suites and 3,996 passes,
  141 failures and 13 skips on Python 3.14.6.
- R-0020 through R-0023 covered stale fixtures, the module refresh loop, refused maps and review tests.
  [503/503 checks](https://github.com/acaprino/daodan/actions/runs/51753086182) ·
  [Map checks](https://github.com/acaprino/daodan/actions/runs/51754452913) ·
  [Candidate recheck](https://github.com/acaprino/daodan/actions/runs/51770510967).

## D28.5 · Release `0.1.0` scorecard (25 December 2026)

The [release run](https://github.com/acaprino/daodan/actions/runs/51794072977) published `a66b122b1`.
The [decision log](../../docs/plans/prodotto-minimo/ciclo/registro.json) closed W2–W4 at round 121
and W5 at round 123. The other rows use `fa44b825f` with the targeted recheck above.

| Promise | Measured result | Limit |
| --- | --- | --- |
| Installs | 2/2 packages, wheel and Windows zip. Published zip launched on Windows on 26 December. | Windows x64, WSL 2 for Kiri. |
| Understands structure | 15/15 paths, 23/23 readings, 72/72 edits, 3/3 interruptions, 234/234 pins. 45/45 maps, repeatable on 15/15 projects. Units 319/399 precision and 319/329 recall, edges 588/701 and 588/786, files 21,534/21,825. | Module stack recall 14/26. Routes 5/5, listeners 3/3, Next.js pages 0/3. Pending at release were 25 module labels, 725 CI labels and six Lua projects. |
| Runs safely | 5/5 pilots accounted for, 10/10 Kiri checks, 354/354 host traps, 6/6 environment and 46/46 runtime checks. Zero breaches or unauthorized approvals. | 3/15 suites passed, 4/6 starts observed and 1/6 verified ready. One separate active desktop press on NormCap. |
| Shows a real flow | [2/2 flows](results/web-flows.jsonl), 2/2 controls, zero spurious effects. | Guided setup, gestures and storage checks. Unguided exploration remains unproven. |
| States uncertainty | [0/20 false certainties](w4-calls.md), 10/10 omissions, 7/7 interfaces, 12/12 advisory verdicts, 5/5 masking controls, 11/11 protected channels. All structured gaps explained, 6/6 shared requests agreed, 89/89 scoped findings and 115/115 review tests passed. | 9/10 static direct, 8/20 observed, 13/20 combined. Atuin and GeoLibre stayed gaps. Detection covered 44/116 secrets in 39/40 groups, with 0/159 false positives. |

### Remaining `xfail` tests in `tests/test_findings_*.py` (`3 / 92`, all assigned to W7)

At release, [three tests](../../tests/test_findings_model_tasks.py) lay outside the score.
One covered fast-scan host review and two covered the provenance of model proposals.
App-only actions were outside the CLI/MCP comparison. Of the 23–24 December changes to model
tasks, recipes, vault and protected copies, the score covers only D16.4.
