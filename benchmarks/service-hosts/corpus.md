# Do model reviews help identify dynamic hosts?

## Decision

**Keep the review optional.** The model dropped one incorrect and one correct
hostname. This failed the predeclared requirement to retain every true candidate.
The task can annotate context. The 17 rows lack the bindings needed to verify
dynamic hostnames. No filter, catalogue rule or change to the default model
follows from this sample.

| Evaluated rows | Selection | TP | FP | FN | Precision | Recall |
|---|---|---:|---:|---:|---:|---:|
| All 19 binary | Literal mentions | 5 | 0 | 10 | 100% | 33.3% |
| All 19 binary | Literals and all hints | 13 | 4 | 2 | 76.5% | 86.7% |
| All 19 binary | Literals and retained hints | 12 | 3 | 3 | 80% | 80% |
| 14 dynamic | Literal mentions | 0 | 0 | 10 | — | 0% |
| 14 dynamic | All hints | 8 | 4 | 2 | 66.7% | 80% |
| 14 dynamic | Retained hints | 7 | 3 | 3 | 70% | 70% |

## Protocol fixed before running the scanner

Use [cases.json](cases.json) in list order, one hand-reviewed site per public repository
and commit. This is a challenge set, selected by looking for interpolations of Telegram,
OpenAI, GitHub and Twilio hostnames in GitHub code search. Five literal sites are controls.
None of the data supports an estimate for a random repository.

For each row, inspect `https://github.com/<repo>/blob/<commit>/<path>#L<line>`.
The `proof` line in that file gives the binding or the literal itself. Label an exact
catalogue endpoint `yes`, a different hostname `no` and multiple possible values `mixed`.
These labels concern a specific expression in source. No label establishes runtime use.
Cases 4 and 5 refer to Telegram's short links. Case 6 points at a proxy. Case 7 uses two
authentication subdomains inside a test. Case 8 has Twilio call sites with distinct
subdomains. Exclude it from binary scores and report its disposition separately.

1. On Modal, scan the eligible source and configuration files of each pinned archive once
   with the existing inventory and Stack Analyzer. Never execute the downloaded projects. Require
   each annotated file to be in the inventory. Missing files and failed scans invalidate
   the run. Freeze the sites actually returned before inference.
2. Score three sets on the same coordinates. First take literal mentions alone. Then
   include all dynamic candidates. Finally keep literals and only the candidates retained
   by the delegated task. A retained dynamic proposal counts as a prediction regardless
   of context. An unanswered row is a failed trial. A missing candidate is a miss on a
   positive site even though no model can review it.
3. Compute precision TP/(TP+FP) and recall TP/(TP+FN) for the full labelled set and
   the dynamic subset. Leave empty denominators undefined. Report counts for abstentions
   and the literal controls. Do not equate inferred hosts with mentions in the product.
4. Only use the existing masked site projection in one bounded model request. No source,
   bindings, expected answers, repository identifiers or commits enter that request.
   The inference container never downloads the projects. Record time, payload size,
   number of requests and any provider-reported cost separately from scanner costs.

Recommend automatic filtering only if it removes false candidates without losing a true
candidate on these rows. Recommend broader rollout only with independent validation.
Keep all model output separate from facts regardless of the result.

## Reproduction on Modal

Modal is no longer used: this command waits for its [conversion](../../docs/backlog.md#8-prove-che-aspettano-la-conversione-da-modal):
`python tests/modal_pytest.py benchmarks/service-hosts/corpus.py benchmarks/service-hosts/review.py -s -q`.
The first stage uses the same archive filter as [the original measurement](README.md).
It keeps regular files up to 2,000,000 bytes with the suffixes of the fixtures in
`measure.py` and the listed aliases. The archive sample omits `.pyw`, `.sample` and
`.template`. No annotated site has those suffixes. The normal inventory and exclusions
then apply. Use the first snapshot write, `file_inventory.write`, the input that
`stack_recognition.run` reads. This skips unrelated semantic analysis in the benchmark.
Costs describe these inventories. They exclude archive downloads, inventory creation
and Node installation.

Each `HOST-CASE` line gives repository, inventoried files, scanner time in milliseconds,
peak Node RSS in KiB, total literal mentions, total dynamic candidates and the signal at
the annotated site. A host read error on that file or a malformed evidence contract
invalidates the measurement. Other sites are unlabelled and excluded from scoring.

After validating the scanner results, run `--live-llm benchmarks/service-hosts/review.py -m live_llm -s`
on Modal for the opt-in task. The isolated worker receives the frozen projection of the
verified cases. It checks every masked row against the allowlist before dispatch and
blocks any second request. `HOST-SCORES` gives all binary rows followed by the dynamic
subset. An absent cost field means the model client supplied no dollar amount.

The benchmark reuses the inventory, scanner worker and delegated task. Its extra
code joins a pinned annotation to the scan, scores agreement, restricts the batch
and measures calls. The product lacks labels and never computes these metrics.

## Static comparison on 2026-12-13

The [labels and scoring rule](https://github.com/acaprino/daodan/commit/2e70e0a36)
preceded the first scan. With Stack Analyzer `1.27.6-daodan.15` and Node `22.23.4`,
the [initial run](https://github.com/acaprino/daodan/actions/runs/49154075277)
completed 20 scans. Its initial assertion that every site would be offered failed
for 8, 14 and 15. We kept the original labels and froze those omissions in `MISSED`.

- **8** has a second interpolation before the end of the authority. The fixed text
  cannot establish that the domain ends there. This case is mixed and unscored.
- **14 and 15** each bind a variable to the GitHub API hostname. Stack Analyzer lacks
  a matching dotenv rule for that identifier. Both count as false negatives in all
  three sets. A model restricted to returned sites cannot recover them.
- **4–7** illustrate a limit of inferring an exact hostname from a variable prefix
  or a DNS suffix. These four incorrect suggestions are never literal mentions.

Across 42,210 inventoried files the scanner returned 409 literal sites and 16 hints.
Only 5 literals and 12 hints coincide with the hand-reviewed coordinates. No precision
or recall claim is made for the other 408 results. Each table row below is a single
cold recognition run after inventory creation. Total recognition time was 100.902 s,
median 1.718 s, maximum 28.317 s. Peak Node RSS reached 363,676 KiB. Timings include
staging and normalization, and exclude project downloads and snapshot preparation.
The 1,967.59 s total for the serial pytest run also includes those activities
and building the complete semantic snapshots.

The [inventory replay](https://github.com/acaprino/daodan/actions/runs/49155762854)
checked the scanner contract, the annotated files' inclusion and readability and the
exact returned tuples. Every project matched the first run on inventory size,
mention count, hint count and the signal or absence at its annotated line.
With three pytest workers the median recognition time was 2.013 s
and the peak Node RSS 370,392 KiB. Scheduling and preparation changed, so the two
wall times do not measure a speedup of Stack Analyzer. The run passed 32 tests in 237.55 s
with two live tests skipped. It included the original four samples, the offline task
tests and a masked batch where a simulated model abstained on every row. The original
API and Daodan still agreed on all four sets of literal sites.

## One live batch on 2026-12-13

The [one authorized evaluation](https://github.com/acaprino/daodan/actions/runs/49158122663)
at [c4ba9695f](https://github.com/acaprino/daodan/commit/c4ba9695f) used OpenRouter
`anthropic/claude-sonnet-5.5` for this batch only. The normal benchmark profile was
[restored](https://github.com/acaprino/daodan/commit/6081811c7). The scan had no
model key. The live task used the frozen coordinates and no downloaded projects.

One request with 17 rows (2,115 bytes of masked JSON Lines) returned all 17 reviews.
The task took 4.213 s including masking and validation. The live test passed in 4.28 s
with two offline tests deselected. Mukade reported 1,487 input and 260 output tokens.
At [OpenRouter's published rates](https://openrouter.ai/anthropic/claude-sonnet-5.5)
of $2 and $10 per million respectively this gives **$0.005574 estimated** at standard
rates. No cache counts were reported. The actual bill is unknown.
[Mukade 0.1.6](https://github.com/acaprino/mukade/blob/24d26653725decbd12fb1388b17b84eb5ed5e816/src/ask.rs#L1522-L1537)
leaves the remote dollar amount empty.

The model abstained on 5 (a wrong host) and 12 (a correct host). It retained
4 and 6 as application candidates and 7 as a test. The test context on 7 is
correct and the suggested hostname is wrong. All five literal controls remained
`mentioned`. Only the ten retained dynamic proposals were `inferred`. These scores
evaluate a hypothetical filter on the output of a context task. They say nothing
about installation, configuration, use or execution.

## Per-project observations

Each source link opens the annotated line. Truth applies only to that line. A dash
means the model received no row. Files, duration, peak memory, mentions and hints
cover each original serial inventory. The signal and review describe the annotated site.

| # | Project | Truth | Signal | Review | Files | ms | Node KiB | Mentions | Hints |
|---:|---|---|---|---|---:|---:|---:|---:|---:|
| 1 | [PiniShv/MergeStory](https://github.com/PiniShv/MergeStory/blob/8558dbfc71fcacf16c0bda761240d95f78729a25/packages/engine/src/narration/openai.ts#L10) | yes | variable | candidate | 614 | 1710 | 164316 | 15 | 1 |
| 2 | [teydra/OpenAutark](https://github.com/teydra/OpenAutark/blob/ce4b3938a93333c6c4955317599eb959c04fa332/apps/desktop/src/runtime/bridges/telegram-api.ts#L10) | yes | variable | candidate | 5311 | 12885 | 363676 | 47 | 1 |
| 3 | [rawdash/rawdash](https://github.com/rawdash/rawdash/blob/5391ee01875797b3868261a94364fd014c33bbca/packages/connectors/openai/src/openai.ts#L27) | yes | variable | candidate | 931 | 2417 | 185212 | 30 | 2 |
| 4 | [egornomic/feedfold](https://github.com/egornomic/feedfold/blob/405d6bd910250bdc3771cbd4ba9d3dc042210365/src/server/telegram-feed.ts#L31) | no | variable | candidate | 351 | 1207 | 171100 | 2 | 3 |
| 5 | [diffary/chanel_radar](https://github.com/diffary/chanel_radar/blob/c4440095d56b6fe57f83c786025bf917ab8c6e60/app/scraper.py#L144) | no | variable | unclear | 24 | 494 | 154348 | 0 | 2 |
| 6 | [csjophon/AIi18n](https://github.com/csjophon/AIi18n/blob/c6f72f73036685e7e1729735ee11760c2404f218/app/backend/services/openai.py#L78) | no | variable | candidate | 91 | 629 | 164184 | 0 | 1 |
| 7 | [manusa/electronim](https://github.com/manusa/electronim/blob/83f7ff85fcb65b2a9f0e5c0ba4065458fa7d649e/src/service-manager/__tests__/redirect.test.js#L163) | no | domain | test | 173 | 866 | 159308 | 1 | 1 |
| 8 | [InspectorHub/OpenInspection](https://github.com/InspectorHub/OpenInspection/blob/92262ec3f35f53c12ecda5da4280a82bc4f36074/server/lib/messaging/twilio.ts#L58) | mixed | missing | — | 6026 | 7849 | 248336 | 8 | 0 |
| 9 | [ma2za/telegram-llm-bot](https://github.com/ma2za/telegram-llm-bot/blob/fe2d377276eed06ff1cad9305911cff7b4debad4/src/telegram_llm_bot/app.py#L25) | yes | variable | candidate | 63 | 617 | 155996 | 1 | 1 |
| 10 | [ramseyroot/skeleton-crew](https://github.com/ramseyroot/skeleton-crew/blob/59898825a69bd5192bbfcbd1708074a1407dc174/src/adapters/reporter/telegram/index.ts#L46) | yes | variable | candidate | 810 | 1098 | 164224 | 7 | 1 |
| 11 | [levi-xy/vantage](https://github.com/levi-xy/vantage/blob/30d5c080c7c8df2f6ff1bedad76a7d0e647ce0c8/backend/app/alerts/channels.py#L223) | yes | variable | candidate | 493 | 2450 | 205420 | 1 | 1 |
| 12 | [qertis/telegram-bot-api-express](https://github.com/qertis/telegram-bot-api-express/blob/af008e88bcf5ad1106815ff08e52be77b1ff3b01/index.js#L367) | yes | variable | unclear | 6 | 438 | 160276 | 0 | 1 |
| 13 | [experientiallabs/experiential](https://github.com/experientiallabs/experiential/blob/ff5076f7ad33674dbf2dadc8a539887a04d60b9c/exp/runtime/gateway/batch/providers.py#L308) | yes | variable | candidate | 2723 | 13338 | 219460 | 86 | 1 |
| 14 | [Yeraze/meshmonitor](https://github.com/Yeraze/meshmonitor/blob/06060d04ab3e88baef320cbd5efb913b3aef49bb/src/utils/scriptSource.ts#L80) | yes | missing | — | 7150 | 28317 | 304528 | 11 | 0 |
| 15 | [OpenDigitalProductFactory/opendigitalproductfactory](https://github.com/OpenDigitalProductFactory/opendigitalproductfactory/blob/2d690b901fd3a6e53c4289a1b04f367ba24f372a/apps/web/lib/verify/provider-ancestry.ts#L61) | yes | missing | — | 14641 | 17429 | 236604 | 118 | 0 |
| 16 | [telegraf/telegraf](https://github.com/telegraf/telegraf/blob/4fb0a27b994cdc8e01148c333d772e7c1ced0631/src/core/network/fetch-client.ts#L46) | yes | literal | candidate | 71 | 569 | 165556 | 10 | 0 |
| 17 | [grammyjs/grammY](https://github.com/grammyjs/grammY/blob/7289258184855e5fcd33615a95cae1712b2388d0/src/core/client.ts#L247) | yes | literal | candidate | 52 | 612 | 168020 | 3 | 0 |
| 18 | [openai/openai-node](https://github.com/openai/openai-node/blob/c407729b6b24a1752ff38ab63407c4bd5703be7d/tests/sdk-behavior.test.ts#L24) | yes | literal | test | 1257 | 3221 | 197120 | 41 | 0 |
| 19 | [healthchecks/healthchecks](https://github.com/healthchecks/healthchecks/blob/6c05a7adf266efb70f9517727bef9ea8b2bbf52f/hc/integrations/po/tests/test_notify.py#L12) | yes | literal | test | 707 | 3031 | 281704 | 19 | 0 |
| 20 | [atuinsh/atuin](https://github.com/atuinsh/atuin/blob/fd95859eb5caf78850914493641c56f1f7481312/crates/atuin-client/src/settings.rs#L64) | yes | literal | candidate | 716 | 1725 | 166240 | 9 | 0 |
