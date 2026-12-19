---
name: review-quality-gates
description: >
  Verification panel, completeness critic, pipeline conventions and shared-context provenance rules for multi-reviewer consolidation.
  TRIGGER WHEN: running a branch/team review through the host entry point or code-review quality gates, or consolidating findings from parallel reviewers.
---

# Review Quality Gates

Shared obligations below; load step-specific procedures only when needed.

## Load map

| Step | Read inside this skill |
|---|---|
| Any review | this file: provenance, conventions, evidence, delivery |
| Shared-context preparation/dispatch | `references/context-sharing.md`: artifacts, metrics, raw mode |
| Consolidation | `references/verification-panel.md`: adversarial verifier, dynamic cost guard, critic |
| Verifier, critic or reviewer briefs | `references/panel-and-critic-prompts.md` |
| code-review dispatch and map injection | `references/code-review-agents.md` |
| code-review output and optional HTML | `references/code-review-output.md` |
| code-review `fix`/`commit` remediation | `references/code-review-fix-loop.md` |

The adversarial verifier, completeness critic and inline briefs use the
isolated-worker binding, `senior-review:isolated-worker`, inheriting the session
model. If the host provides no such binding, declare independent verification
unavailable instead of inventing one.

## Shared-Context Provenance Rule

> **Evidence derived from a shared artifact cannot independently corroborate the claims contained in that same artifact. N reviewers agreeing on a premise they were all given is one observation, not N.**

1. Consuming a Codebase Map or interconnect claim does not verify it. Re-derive
   its support from evidence before basing a finding on it; preserve prior exposure.
2. Agreement on a shared premise is an **echo**, raising neither confidence nor
   severity. Consolidation labels it accordingly.
3. No metric rewards agreement with shared context. Map utilization measures
   consumption, never quality.

## Reviewer Pipeline Conventions

Discovery reviewers read `reviewer-common.md` (in the `root` of `CATALOG.json`) for evidence, coverage,
knowledge accounting and compact delivery; roles own domain methods. Provider
reviewers receive these conventions through their briefs:

- **Scope budget**: complete assigned checks or name unchecked scope and cause.
  Read count and absence of findings never prove irrelevance or completion.
- **No-findings protocol**: "examined X, Y, Z: no issues" is valid Phase 3 input.
- **Cross-Reviewer Notes**: route other dimensions' observations through
  `## Cross-Reviewer Notes` in Phase 3.
- **Context citation**: cite the `01-context.md` reference a finding relies on, if any.
  Quality metrics: `references/context-sharing.md`, `### Metrics`.

## Evidence Classes

Label each finding's decisive evidence, strongest first:

- **`reproduced`**: test/run fails on candidate and passes on base (reverse for a
  fix); record command, scratch path and both outcomes.
- **`tool-reported`**: verbatim evidence-pack tool result; see
  `references/candidate-grounding.md` in `senior-review:review-preparation`.
- **`measured`**: harness, simulation or real logs/metrics; state method. Keep
  temporary harnesses outside the work tree, removing them under the Delivery Gate.
- **`derived`**: inferred from code, not execution; default for unlabeled evidence.

1. A `derived` number alone cannot justify **Critical** severity: measure it or cap at High.
2. Neither a derived number nor "bounded"/"low traffic" alone justifies accepting
   a finding. Establish **what the user or operator sees, and when**.
   "None (silent)" escalates consequential harm; it never mitigates it.
3. The adversarial verifier checks rates/costs against actual deduplication, caps and phase transitions.
4. The reviewed project's code (a test, a harness, a build) runs only in Daodan's
   container, never on the host. Because `isolated-worker` has no `Bash` tool,
   reproduction runs only through the coordinator when a run-owned disposable
   workspace, Daodan's container runner and scratch path are granted.
   Write a minimal test there, run base and candidate, record both outcomes; remove
   it unless adopted as regression protection. Failure to reproduce is
   counterevidence. Without a container the reproduction is a gap with its cause.
   Without the grant, read and reason; retain the reviewer's evidence class.

## Delivery Gate

1. **Every reviewer delivers or declares:** before consolidation, collect each
   spawned reviewer's findings file or explicit no-findings report. Nudge an idle
   reviewer once. Continued silence: salvage partial output as
   `[undelivered -- collected by orchestrator]`, marking the dimension **degraded**
   or **not delivered** when empty, never clean. Missing required deliveries/checks
   remain incomplete regardless of flags. Resolve `impact: required` gaps
   against fresh evidence on the same candidate before `PASS`. Check the
   member and job records even when their declared coverage says `complete`.
2. **The work tree is left as found:** compare complete pre-review and final
   workspace snapshots. New status entries do not prove ownership. Workers record
   created files, original absence and final hashes in an explicit manifest;
   preserve/report foreign or changed files. Keep probes in the owned run root.
   Before removing an unchanged owned temporary artifact, preserve its conditions,
   commands, outcomes, errors and limitations in the native report; verify remaining
   evidence links resolve. Preserve unresolved evidence and resume data. Broad
   cleanup or Git clean is forbidden. Return manifest and report; persistent
   retention belongs to the caller's consolidate path, never status-based deletion.
