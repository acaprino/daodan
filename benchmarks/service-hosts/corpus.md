# Do model reviews help identify dynamic hosts?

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
   with the existing inventory and fork. Never execute the downloaded projects. Require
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

Use the named-tests option of `modal.yml` with
`benchmarks/service-hosts/corpus.py benchmarks/service-hosts/review.py -s`.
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
