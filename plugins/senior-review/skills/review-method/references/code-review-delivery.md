## Step 5: Final Review Output

Use the template in `references/code-review-output.md` of the
`senior-review:review-quality-gates` skill. Include actual scope, intent, reviewers,
verification, relevant findings, coverage/gaps, instruction compliance, preexisting
issues and verdict. Write each finding once. Omit empty dimension sections and
an overall score unless the caller requested a defined scoring method.

The verdict is one of **Ready to merge / Ready with fixes / Not ready**, with 1-2 sentences of reasoning and a severity-ordered fix list. Under `--strict`, any Critical finding forces `Not ready`.

## Step 5b: CLAUDE.md Alignment Check

Cross-reference the findings with the project's `CLAUDE.md` (already read in Step 2). If any documented convention, structure, or workflow is stale, add a `### CLAUDE.md Staleness` section to the review output. Details in `references/code-review-output.md`.

Save the finalized native report and apply that reference's optional human-view
hook once before delivery. Its presentation contract belongs to
`senior-review:review-consolidation`; do not ask a worker to generate HTML.
If `.team-review/guard.json` was activated in Step 1, include any Secretlint-flagged
paths (path and rule ID only, never secret values) or Secretlint gap in the report's
coverage/gaps section, and close the guard (`daodan review_guard close --guard .team-review/guard.json`)
before Step 7 so an authorized Fix Loop can edit project files.

## Step 6: Auto-Comment on PR (if --auto-comment)

When reviewing a PR with `--auto-comment`, post the review as inline PR comments with committable suggestions where the fix is small and self-contained. The full comment format, the suggestion inclusion rules, and the `gh api` invocations are in `references/code-review-output.md`; follow them exactly.

## Step 7: Fix Loop (if the run records a `fix` or `commit` grant, or verdict is "Ready with fixes")

**The two grants are distinct contracts.** A `fix` grant means edit and verify: apply the fixes, run the tests, and leave the working tree modified with NO commits, so the user reviews and commits themselves. A `commit` grant implies `fix` and adds the commits: one per fix or batch in 7b, one per phase in 7c. When the loop is entered via the verdict rather than a grant, ask which contract the user wants before touching anything, and record the answer as a grant.

The complete workflow lives in the `senior-review:review-quality-gates` skill, file `references/code-review-fix-loop.md` (read it before entering the loop). In brief:

- **7a Severity acceptance**: one multi-select prompt over the severity levels that have findings.
- **7b Apply fixes**: fix subagents apply the minimal correct fix per finding, run tests, and commit only under a `commit` grant.
- **7c Application cleanup**: load the `senior-review:application-cleanup-method` skill with the accepted findings. It requires commit authorization, completed targeted fixes when applicable, and a clean exclusively owned isolated worktree. The common protocol restores the captured pre-phase state on a failed candidate gate. Under a `fix` grant alone, leave this action open and explain its preconditions. Test-file bulk removal has no method here; leave it as a declared gap unless the host supplies one.

Follow the reference file exactly for 7c's critical rules (clean-tree pre-flight, phase isolation, gate-after-every-phase, grep-before-delete, side-effect protections, vulture approval), the baseline capture, the per-phase template, the docs-phase gating, and the cleanup report.
