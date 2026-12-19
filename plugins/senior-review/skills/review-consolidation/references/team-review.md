## Phase 4: Consolidation

Read each job's findings and gaps from its one result at `job.output_path` (JSON for a job with paths), then apply these deduplication and calibration rules:

1. **Deduplicate (same-file and cross-file)**: merge findings whenever they have the same root cause and the same triggering situation (`trigger`), **even across different files** (for example, the same bug or misconfiguration repeated across sibling services or manifests). Keep the primary `file:line`, list every other affected `file:line` on the merged finding, and credit all reviewers so verification checks the root cause once instead of once per copy. When raw findings are too large for one pass, partition by **defect class / specialist** (never by file alone) or run a second cross-partition pass over finding summaries so cross-file duplicates merge before Phase 4b.
2. **Co-locate**: same `file:line` but a different cause or trigger -> keep separate findings in the report, tag as co-located.
3. **Resolve severity conflicts**: use the higher rating.
4. **Cross-reference, weighted by provenance.** Per `## Shared-Context Provenance Rule` in the `senior-review:review-quality-gates` skill, agreement is only corroboration when the agreeing findings did not inherit the same premise.
   - Findings that agree and are all `independent`, or whose load-bearing premises are disjoint: **corroborated**. Report as a likely-real root cause.
   - Findings that agree and share the same `shared-context` premise: **echo**. Report under the finding as `Echo: N dimensions agreed from the shared premise "[premise text]"`. This raises no confidence and no severity, and it is not evidence that the finding is real.
   - Mixed sets: corroboration counts only the independent members.
5. **Collect `[MAP-GAP]` findings**: any logic-integrity finding carrying the `[MAP-GAP]` marker is also listed in the report as a context coverage gap, so what `01-context.md` missed is recorded alongside the defect it hid.
6. **Organize by severity**: Critical, High, Medium, Low.

Write `.team-review/99-consolidated.md`. Mark `phase_3_consolidation` complete.

## Phase 4b: Adversarial Verification

Run the single adversarial verifier at the bound roster's verification level. `--fast` reduces only optional work; the dynamic cost guard bounds verification to **25% of discovery spend** (minimum floor 10 calls) and excludes `Low` unless `--rigorous` is set. Missing required checks on selected findings leave the review incomplete. Drive verification per `senior-review:review-quality-gates`, `references/verification-panel.md`, section `## Adversarial Verification (Single Verifier)`.

1. Apply the confidence floor: select consolidated findings with confidence `>= 50%`. team-review reviewers emit confidence in their findings; if a finding lacks a score, treat it as 60% (in-band) so it is not silently skipped.
2. Apply the roster's `verification` level and dynamic cost guard from `### Selection and Dynamic Cost Guard` in `references/verification-panel.md`:
   - `critical` (quick): `Critical` only. `critical-high` (standard): `Critical` and `High`. `all-above-floor` (deep): `Critical`, `High`, and `Medium` (`Low` only with `--rigorous`). Findings excluded by rigor are tagged `unverified (rigor)`; `Low` skipped without `--rigorous` under `deep` is tagged `unverified (cost-guard)`.
   - Rank eligible findings by severity (`Critical` → `High` → `Medium`), then highest confidence first (corroborated or conflicting reviewer severity breaking ties, then `file`, `line`).
   - Compute the dynamic verification budget: **25% of total discovery tokens** (floor: 10 calls; fallback when tokens are unavailable: `max(10, discovery_jobs)` calls), unless `--rigorous` lifts the budget.
3. Dispatch **one** fresh `senior-review:isolated-worker` per selected finding (check `lens: 1`, inheriting the session model, using Section 2 of `references/panel-and-critic-prompts.md` with finding, diff, full file content, context and Codebase Map). If no isolated binding exists, declare verification unavailable instead of sharing context.
   - **Wave 1 (`Critical` and `High`):** prioritize all `Critical`/`High` first. If remaining `Critical`/`High` exceed the 25% budget, pause and ask the user in interactive sessions (or stop at the budget in non-interactive runs) and tag skipped findings `unverified (cost-guard)`.
   - **Wave 2+ (`Medium`, under `deep`):** dispatch in batches using only the remaining budget, stopping once the 25% budget is reached; tag omitted findings `unverified (cost-guard)`.
4. Apply the evidence & survival rule from `references/verification-panel.md`:
   - `PREMISE_REFUTED` with a concrete `file:line` counterexample → discard (`filtered: premise-refuted`).
   - `FALSE_POSITIVE` with concrete `file:line` evidence → discard (`filtered`).
   - `REAL` → survives as `verified` with the verifier's calibrated `severity_vote`.
   - `UNCERTAIN`, missing/invalid verdict, or `FALSE_POSITIVE`/`PREMISE_REFUTED` without `file:line` → survives as `contested` (fail-open), retaining the reviewer's original severity.
5. Write `.team-review/98-verification.md`: one row per verified finding with verdict, `counterexample`, `blocker`, `premise_form`, calibrated severity, and flag (`verified` / `contested` / `filtered: premise-refuted` / `filtered`), plus trailing counts of `unverified (cost-guard)` and `unverified (rigor)`.
6. Update `99-consolidated.md` to drop `filtered` findings, apply calibrated severities, and tag `contested` (with the verifier's `blocker`), `unverified (cost-guard)` and `unverified (rigor)` findings.
7. Mark `phase_4b_verification` complete.

## Phase 4c: Completeness Critic

Run the critic whenever the bound roster or run requires it. Mark this phase skipped only when it is optional and omitted by the prepared plan or `--fast`. An unavailable required critic remains incomplete. Drive the critic per the `senior-review:review-quality-gates` skill, file `references/verification-panel.md`, section `## Completeness Critic`.

1. Dispatch one isolated host critic through the host harness with the skill's critic prompt, owned scope, authorization, budget and expected report path. If no isolated binding exists, declare the critic unavailable. Record its delivered or failed outcome before closing the critic phase. Pass the verified findings (post-4b), `.team-review/00-scope.md`, the dimensions that ran, and only the actual bound context paths admitted to that task. Record missing context and prior worker exposure; `--no-context` does not relabel findings as independent.
2. Supply reviewer report paths with completed checks, no-findings results and gaps, and with cells the summary `account` printed. Write the critic output to `.team-review/97-coverage-gaps.md`.
3. If the critic names a single high-risk uncovered area under `## Recommended follow-up`, dispatch at most one targeted round through a permitted roster role, scoped to the named files. Route its findings through Phase 4 (dedup) and required Phase 4b verification. A needed role outside the roster is a selection gap, not an implicit dispatch authorization.
4. Cost guard or `--fast` may omit optional follow-up: preserve `97-coverage-gaps.md` and note that omission. Report-only handling does not satisfy an unmet required check or delivery; keep that coverage incomplete.
5. Mark `phase_4c_critic` complete.

## Phase 5: Report and Cleanup

After the checks close, run `record` once per review; `references/learned-facts.md` holds its command and the `Learned facts` report section, and facts reach discovery jobs only.

Save this complete native final report to the caller's declared report path, or
`report.md` in the prepared owned output root. Keep the consolidated, verification
and worker files as native evidence and link their details rather than generating
parallel presentation content. After saving, apply this skill's `Optional human
view` contract: Markdown remains authoritative and HTML comes only from that
contract's renderer. Preserve all fields,
provenance, filtered and contested results, coverage gaps, degraded dimensions and
unknown values. An explicitly requested HTML delivery must be accounted for before
declaring the requested output complete.

1. Present the consolidated report to the user:

   ```
   ## Code Review Report: {target}

   Session: .team-review/
   Context: Codebase Map run {run id}; review object in 01-context.md, selected reviewers in 02-selection.md
   Reviewed by: {dimensions} ({N} reviewers)
   Files reviewed: {count}
   Verification: {verified} verified, {filtered} false positives, {contested} contested, {premise_refuted} premise-refuted, {unverified_rigor} unverified (rigor){cost_guard_note}

   ### Critical ({count})
   [findings with file:line + category]

   ### High ({count})
   [findings...]

   ### Medium ({count})
   [findings...]

   ### Low ({count})
   [findings...]

   ### Summary
   Total findings: {count} (Critical: N, High: N, Medium: N, Low: N)
   Coverage gaps: see .team-review/97-coverage-gaps.md ({gap_count} gaps, {followup} follow-up round)
   Independent premise reconstruction: {ipr_count} findings ({ipr_pct}%)
   Verification coverage: {verified_checked} findings checked by adversarial verifier ({budget_note})
   Corroborated findings: {n_corroborated} (independent agreement)
   Echoes: {n_echo} (agreement inherited from a shared premise, not corroboration)
   Pipeline time: Phase 1: {t1}, Phase 2: {t2}, total: {total}

   ### Examined coverage
   [with cells: covered / open / not-applicable per reviewer from `account`, the first 20 open cells with their reason, and .team-review/coverage.json for the rest. Covered means the check concluded, not that the file is free of defects]

   ### Coverage Gaps
   [paste the ## Coverage Gaps list from .team-review/97-coverage-gaps.md]

   ### Questions for the author ({count})
   [what reviewers could not verify and only the author can answer: unknown intent, a contested premise, a choice no comment explains. Each names the file:line it concerns. Never a finding in disguise]
   ```

   Where `{cost_guard_note}` is `, dynamic budget 25% of discovery (N unverified)` when the cost guard stopped verification or skipped `Low`/overflow findings, else empty.

2. **Workspace hygiene check**: follow `senior-review:review-quality-gates` section
   `## Delivery Gate`. Compare the recorded snapshot and owned artifact manifest,
   preserving foreign/changed files, resume data and unresolved evidence. Preserve
   experiment results before any permitted temporary cleanup. Return persistent
   retention candidates to consolidate; status alone never grants ownership.
3. End the run. Every dispatched reviewer has been recorded `delivered` or `failed` by now, no reviewer may still be writing after the report is presented, and the harness owns whatever cleanup its workers need.
4. Close the mechanical review guard (`daodan review_guard close --guard .team-review/guard.json`) and close the native report stages in `state.json`. The common run can be complete
   only when the protocol's delivery and gate rules pass. A failed or missing
   reviewer remains explicit degraded coverage; a finished report does not turn
   that failed delivery into success.
5. Inform the user that detailed findings and context are preserved in `.team-review/` for future reference (do not auto-delete).
