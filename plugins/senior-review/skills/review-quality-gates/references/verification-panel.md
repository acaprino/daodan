# Adversarial verification and completeness critic

Consolidation unit of `senior-review:review-quality-gates`; account for every
selected reviewer first. Briefs: `references/panel-and-critic-prompts.md`.

Roster/run requirements set the base verification level and critic obligations.
`--fast` reduces optional work only; the dynamic cost guard bounds verification
spend to **25% of discovery** unless `--rigorous` is set. `--no-context` changes
inputs, never roster, blind derivation or actual provenance. Missing required
evidence or delivery on selected findings leaves the run incomplete.

## Adversarial Verification (Single Verifier)

For each selected deduplicated finding, dispatch **one** fresh isolated worker
through the host binding `senior-review:isolated-worker`, inheriting the session
model (never sharing context with discovery or other findings). Dispatch in
priority waves (`Critical` and `High` first, then `Medium` in batches while
budget remains). If no isolated binding exists, declare independent verification
unavailable instead of running in a shared context. Ledger delivered/failed
outcomes for every dispatched worker.

### What the single verifier checks (one pass on the source)

Each verifier opens the relevant source once and runs three checks in order:

1. **Premise & reachability:** confirm the `file:line` citation, challenge the
   load-bearing premise across callers and alternate paths (especially when
   `premise_provenance` is `shared-context`/`mixed` or carries universal/negative
   quantifiers like `no`, `never`, `cannot`, `always`, `only`), and confirm the
   buggy path is reachable. A link the trigger cites as `observed` was executed
   in a recorded run of the map; a link no run observed proves nothing about
   execution. When a container reproduction grant is active, the
   coordinator runs the reproduction test inside Daodan's container and records
   `reproduced`.
2. **False-positive refutation:** actively try to refute the finding as a false
   premise, a code misread, a framework convention or behaviour a named
   specification requires, an intentional/documented design choice (including
   declared dev/demo defaults), preexisting code excluded by a changeset base
   policy, or a trigger only an actor who already holds the authority for the
   same consequence can cause. Check rates/costs against actual deduplication,
   caps and phase transitions.
3. **Severity calibration (only if `REAL`):** calibrate `Critical`, `High`,
   `Medium`, or `Low` against the consequence the evidence shows, not the worst
   it suggests (`derived` numbers alone cannot justify `Critical`).

### Evidence and survival rule

- **`PREMISE_REFUTED`** (requires a concrete `file:line` counterexample falsifying
  the load-bearing `PREMISE`, or `SUPPORT` on `shared-context`): discard and
  record `filtered: premise-refuted`. If a `mixed`-provenance finding only has
  shared `SUPPORT` refuted, restate from independent evidence and judge the
  finding on that basis.
- **`FALSE_POSITIVE`** (requires concrete `file:line` evidence showing the code
  misread, unreachable path, convention or required behaviour, intentional design,
  or redundant authority): discard and
  record `filtered`.
- **`REAL`:** survives as `verified`, using the verifier's calibrated
  `severity_vote`.
- **`UNCERTAIN`**, missing/invalid verdict, or `FALSE_POSITIVE`/`PREMISE_REFUTED`
  **without a `file:line` counterexample**: survives as `contested` (fail-open),
  retaining the reviewer's original severity. Record `premise_form: non-compliant`
  whenever the declared premise was a paraphrase rather than a falsifiable
  proposition. An `UNCERTAIN` verdict names its `blocker`, the one fact that
  would decide the finding and where it can be observed; the report shows it
  beside the contested finding.

Universal absence claims over shared/multi-instance state follow the same
counterexample rule: a located counterexample becomes a contested coverage gap,
never an opposite defect without its own verification.

### Selection and Dynamic Cost Guard

The roster's `verification` sets which severities above the 50% confidence floor
are eligible:

| `verification` | Rigor | Eligible findings (`confidence >= 50%`) | Verifier |
|---|---|---|---|
| `critical` | quick | `Critical` | 1 adversarial verifier per finding |
| `critical-high` | standard, light's default | `Critical` and `High` | 1 adversarial verifier per finding |
| `all-above-floor` | deep | `Critical`, `High`, and `Medium` (`Low` only with `--rigorous`) | 1 adversarial verifier per finding |

Findings left out by rigor are reported `unverified (rigor)`.

- **Never verify `Low` automatically:** unless `--rigorous` is set, `Low`
  findings stay in the report labeled `unverified (cost-guard)` (under `deep`)
  or `unverified (rigor)` (under `quick`/`standard`), spending zero verification
  tokens.
- **Priority order:** rank eligible findings strictly by severity (`Critical` →
  `High` → `Medium`), then highest `confidence` first (corroborated findings or
  conflicting reviewer severity break ties, then `file`, `line`).
- **Dynamic budget (25% of discovery, minimum floor of 10 calls):**
  - When the host exposes worker tokens (e.g., `usage` / `task_notification`),
    set the verification budget to **25% of total discovery tokens**, with a
    minimum floor of **10 verifier calls** so small PRs still verify their core
    findings.
  - When the host does not expose worker tokens, fall back to
    `max(10, discovery_jobs)` verifier calls.
- **Wave execution and pause on severe overflow:**
  - **Wave 1 (`Critical` and `High`):** always prioritized first, never cut off
    at a fixed count. If remaining `Critical`/`High` findings would exceed the
    25% budget:
    - In an **interactive session**, pause after reaching the budget and ask the
      user whether to verify the remaining `N` `Critical`/`High` findings or
      leave them `unverified (cost-guard)`.
    - In a **non-interactive / unattended run**, stop at the budget boundary and
      label the remaining findings `unverified (cost-guard)`.
  - **Wave 2+ (`Medium`, under `deep`):** run in small batches using only the
    budget left over after `Critical`/`High`. Stop automatically once the budget
    is reached; keep omitted findings in the report labeled
    `unverified (cost-guard)` and disclose the dynamic budget.
- **`--rigorous`:** lifts the 25% dynamic budget and includes `Low`, verifying
  every deduplicated finding above the 50% confidence floor at any rigor.
- **`--fast`:** omits optional critic or follow-up only; never waives the
  roster's verification level on findings within budget.

## Completeness Critic

When required or included optionally in preparation, one isolated host worker
runs after verification through the same host binding. If the host supplies no
isolated-worker binding, declare the completeness critic unavailable.
Prompt: `references/panel-and-critic-prompts.md`, Section 3.
Emit `## Coverage Gaps` for:
1. Warranted dimensions not run.
2. Unexamined scoped files; no citation alone does not prove omission.
3. Hypotheses of `01-context.md` left unverified.
4. Unexamined high-risk scoped files; zero findings alone is not a gap.
5. Findings accepted on derived metrics alone or without user-visible consequences.
6. Siblings of a verified finding left unexamined: other in-scope places with the same helper, missing check or assumption.

For high-risk uncovered scope, allow one targeted follow-up round with an
already-permitted reviewer; deduplicate and verify its findings. Cost guard/`--fast`
suppress optional follow-up only. Required coverage remains incomplete; an
unlisted role is a selection gap, never dispatch authorization.
