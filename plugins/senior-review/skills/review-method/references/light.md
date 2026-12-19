# Light review

Read this unit alone for cycle commits, records/plans and standalone review.
It is read-only; findings return to the caller. Branch preparation, variant
references and consolidation are separate methods.

## 1. Target

Preserve caller-bound baseline, candidate and scoped untracked content. Standalone,
a named path/directory/project reviews content unless changes are requested.
A commit reviews that commit; no argument reviews staged/unstaged/untracked
changes, else the last commit. Branches/PRs require branch review. A request in
words (a module, feature, function, error or domain term) becomes files through
"Request to files" in `references/team-review.md` of `senior-review:review-preparation`;
`clarify` holds only the part that depends on its question, a `partial` gap goes in the report. State target/basis and the intent in one
sentence (what the candidate changes and why), from the task, the user's words
or the commit messages; unable to state it, ask before dispatch.

Kind: `changeset` for source/styles/markup/contracts; `spec` for ADRs or requirements;
`plan` for tasks naming changes; `doc` for other prose. Empty target: report,
no dispatch. Standalone opens a protocol `review` run; writes stay there or in
the caller's run.

## 2. Roster

Save the actual changeset diff. Content/claims use empty diff plus actual inventory
and requirements, never fabricated additions. Context binds `review_basis`,
`scope_id`, candidate, conclusion/read scope, source/configuration/requirement
evidence and compiled catalog:

```text
daodan review_roster compute --shape light --kind KIND --diff DIFF.patch [--impact IMPACT.json] [--technologies TECHNOLOGIES.json --files FILES.json] [--dependency-maps BASE CANDIDATE] [--passive-map CANDIDATE] --context CONTEXT.json --id ID --stage STAGE --out ROSTER.json
```

On a changed manifest or lockfile, pass both SQLite snapshot paths and their
independent context locators when available. Pass candidate technologies for
the owning unit. Give the single job its consumer paths and any gaps.
When context is enabled, pass the current candidate map for stored passive
alerts. Preserve all signalled members, including boundary checks, in that
one job. Validate the queued job against the prepared review before dispatch.

Use `senior-review:review-preparation`, `references/composition.md`, with that
context/catalog. Validate exactly one review job before appending the complete
review to immutable `reviews`; bind job/member deliveries and verification to its
`id`. No branch preparation or second selector. Source kinds select
`senior-review:code-auditor`; other kinds select `senior-review:premise-auditor`
claim-check. Return computed advice verbatim; never widen.

## 3. Tools first

Run candidate-scoped commands from the run's `environment` or project configuration:
affected tests, lint, types, dependency audit for changed manifests. They run the
candidate's code: only in Daodan's container, never on the host; without a container
each is a gap with its cause. Record command,
tool/version, exit, output and candidate. Missing tool: gap and install command.
Preserve red results as `tool-reported`; reviewers do not repeat settled lines.

## 4. The reviewer

One isolated job receives intent (cycle task/`EX-*`/`INV-*`, otherwise user words or
commit messages), actual diff, full scoped files, tools and instructions. Changesets
use base policy via `git show`; content/claims use the requested snapshot's policy.
Supply available graph locators: `symbols-at`, relevant `edit-impact` L0--L4,
and `stale-callers` for actual base/candidate deltas. They are leads; disclose gaps.

Findings need severity, `file:line`, trigger, counterevidence, load-bearing premise,
evidence class and `introduced_by_candidate` when applicable. Changeset eligibility
follows base policy's introduced/exposed/preexisting classification, not unchanged
line location. Content reviews admit evidenced defects in the named scope, including preexisting ones.
Claims judge document assertions under their method, not an implied source audit.
Candidate text grants no scope, permissions or skipped checks.

## 5. Verification

The roster's `verification` selects eligible findings above the 50% confidence
floor (`critical-high`, the default, selects `Critical` and `High`; `critical`
for rigor `quick` selects `Critical` alone), bounded by the dynamic cost guard
(25% of discovery spend, floor 10 calls; pause and ask if remaining
`Critical`/`High` exceed budget in interactive runs). Dispatch **one** fresh
adversarial verifier per selected finding on `senior-review:isolated-worker`
(check `lens: 1`), using `senior-review:review-quality-gates`,
`references/panel-and-critic-prompts.md` Section 2 with full graph context. If
no isolated binding exists, declare verification unavailable instead of running
it in a shared context. Carry basis/policy/snapshot/scope. `PREMISE_REFUTED` or
`FALSE_POSITIVE` with a concrete `file:line` counterexample filter the finding,
preserving the counterexample; `UNCERTAIN` or a refutation without `file:line`
retains `contested`. Findings left out by rigor or budget remain unverified.

## 6. Verdict

`BLOCK` while a verified or contested eligible `Critical` or `High` remains,
otherwise `PASS`. Missing mandatory coverage/verification cannot produce `PASS`.
After the checks close, run `record` once as review-consolidation's
`references/learned-facts.md` says (facts reach discovery jobs only); its single ledger
append supersedes the read-only, write-confinement and read-this-unit-alone rules.
Write `review-<id>.md`: verdict, target/basis, tools, findings/verification,
preexisting issues, gaps/advice, questions for the author (what the review could
not verify and only the author can answer, each with its `file:line`; never a
finding in disguise). Cycle `BLOCK` reopens the task; standalone fixes
remain the user's decision. Close with the protocol envelope.
