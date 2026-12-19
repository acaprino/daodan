## Step 4: Consolidate Findings

After all agents complete, run the merge pipeline:

### 4a. Confidence Gating

Apply a three-tier confidence filter to all findings:

| Confidence | Action |
|------------|--------|
| **< 50%** | **Suppress** -- finding is speculative, discard it. Record suppressed count. |
| **50% - 69%** | **Flag** -- include in report but mark as low-confidence |
| **>= 70%** | **Report** -- full confidence, include normally |

### 4b. Deduplication (same-file and cross-file)

When multiple agents flag the same issue, merge them before verification:

1. **Same-location merge:** match findings at `normalize(file) + line_bucket(line, +-3)` with the same root cause and trigger. (Same `file:line` with a different cause or trigger stays separate and is tagged co-located.)
2. **Cross-file merge:** also merge findings in **different files** that share the same root cause and trigger (for example, the same bug or misconfiguration repeated across sibling services or manifests). Keep the primary `file:line` and list all other affected `file:line` locations on the merged finding so adversarial verification checks the root cause once instead of once per copy.
3. When findings merge:
   - Keep the **highest severity**
   - Keep the **highest confidence** with strongest evidence
   - **Union** the evidence, affected `file:line` locations, and agreeing reviewers
   - Weigh the agreement by provenance, per `## Shared-Context Provenance Rule` in the `senior-review:review-quality-gates` skill, instead of just noting which agents flagged it:
     - All agreeing agents report `independent` `premise_provenance`, or their load-bearing premises are disjoint: **corroborated**. Note the agreeing agents; the merge is a likely-real root cause.
     - All agreeing agents share the same `shared-context` premise: **echo**. Note it as `Echo: N agents agreed from the shared premise "[premise text]"`. This raises no confidence and no severity, and it is not evidence the finding is real.
     - Mixed: count only the independent agents toward corroboration.
4. Record the dedup count, split into corroborated merges and echo merges

### 4c. Separate Pre-existing

For changeset basis, separate findings classified `[PRE-EXISTING]` under its base
policy; those excluded by that policy do not count toward the verdict. For content
basis, evidenced defects within the named scope remain eligible even when
preexisting. Claims basis retains its document method. Do not filter a finding
merely because its evidence line is unchanged or `introduced_by_candidate` is false.

### 4d. Sort and preserve evidence

- Sort by severity (Critical first) -> confidence (descending) -> file path -> line number
- Include a score only when the caller requested a defined scoring method and the
  delivered evidence supports it. Otherwise report score as unavailable; do not manufacture one from finding counts.

## Step 4b: Adversarial Verification

Run the single adversarial verifier at the bound roster's verification level. `--fast` omits only optional work; the dynamic cost guard bounds verification to **25% of discovery spend** (minimum floor 10 calls) and excludes `Low` unless `--rigorous` is set. Missing required checks on selected findings leave the review incomplete. Verify findings per `senior-review:review-quality-gates`, `references/verification-panel.md`, section `## Adversarial Verification (Single Verifier)`.

### Selection

- **Rigor scope** (above the 50% confidence floor): `critical` (quick) checks `Critical`; `critical-high` (standard) checks `Critical` and `High`; `all-above-floor` (deep) checks `Critical`, `High`, and `Medium` (`Low` only with `--rigorous`). Findings excluded by rigor are tagged `unverified (rigor)`.
- **Dynamic cost guard (25% of discovery, no `--rigorous`):** exclude `Low` automatically (`unverified (cost-guard)` under `deep`). Rank eligible findings `Critical` → `High` → `Medium`, highest confidence first (corroborated or conflicting severity breaking ties). Budget = **25% of discovery tokens** (floor: 10 calls; fallback when tokens are unavailable: `max(10, discovery_jobs)` calls). Dispatch `Critical`/`High` first: if remaining `Critical`/`High` exceed the budget, pause and ask in interactive runs (or stop at budget in non-interactive runs). Run `Medium` in batches only while budget remains. Tag every omitted finding `unverified (cost-guard)` and disclose the dynamic budget.
- **`--rigorous`:** lifts the 25% dynamic budget and includes `Low`, verifying everything above the 50% floor.

### Verifier

For each selected finding, dispatch **one** fresh `senior-review:isolated-worker` (check `lens: 1`, inheriting the session model) using the Adversarial Verifier prompt in `references/panel-and-critic-prompts.md` Section 2, substituting the finding, hypothesis fields, diff, full file content, and the complete map run the jobs' `map` documents come from. If the host supplies no isolated binding, declare verification unavailable rather than sharing one context. Dispatch in priority waves (`Critical`/`High` first, then `Medium` batches while budget remains).

### Survival rule

- `PREMISE_REFUTED` with a concrete `file:line` counterexample → discard (`filtered: premise-refuted`).
- `FALSE_POSITIVE` with concrete `file:line` evidence → discard (`filtered`).
- `REAL` → survives as `verified`, applying the verifier's calibrated `severity_vote`.
- `UNCERTAIN`, missing/invalid verdict, or `FALSE_POSITIVE`/`PREMISE_REFUTED` without `file:line` → survives as `contested` (fail-open), keeping the reviewer's original severity.

**After verification completes:**
- Drop `filtered` findings; apply calibrated severities; tag `contested` (with the verifier's `blocker`), `unverified (cost-guard)` and `unverified (rigor)` findings.
- Add to the report: `Verification: X of Y, Z false positives, W contested, V premise-refuted{cost_guard_note}`.

## Step 4c: Completeness Critic

Run the critic whenever the bound roster or run requires it. `--fast` may omit only an optional critic; missing required critic delivery remains incomplete. Use the critic defined in the `senior-review:review-quality-gates` skill, file `references/verification-panel.md`, section `## Completeness Critic`.

1. Dispatch one isolated host critic through the host harness with the skill's critic prompt, owned scope, authorization, budget and expected report path. If no isolated binding exists, declare the critic unavailable. Record its delivered or failed outcome before closing the critic phase. Pass verified findings, changed-file scope, agents that ran, reviewer report paths with completed checks/no-findings results/gaps, and admitted Codebase Map context paths (else "none").
2. If the critic names a single high-risk uncovered area under `## Recommended follow-up`, dispatch at most one targeted round through a permitted roster role, scoped to the named files; route findings through deduplication and required verification. A needed role outside the roster remains a selection gap.
3. Cost guard or `--fast` may omit optional follow-up and retain the gap in the report. This cannot satisfy an unmet required check or delivery; affected coverage remains incomplete.
4. Carry the critic's `## Coverage Gaps` list into the Step 5 report.

After the checks close, run `record` once per review; `references/learned-facts.md` holds its command and the `Learned facts` report section, and facts reach discovery jobs only.
