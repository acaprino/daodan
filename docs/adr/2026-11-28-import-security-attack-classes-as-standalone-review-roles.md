# Import security attack classes as standalone review roles

- **Status:** Accepted
- **Date:** 2026-11-28

## Amendment of 2026-12-19

Selective routing supersedes the manual-only selection below. Keep all eight
roles standalone to avoid adding their prompts to every generalist. A production
path matching a [boundary](../reference/plugins/senior-review-catalog.md#security)
now supplies an obligation that survives team selection. Light folds it into the
single job. A coordinator can still require the role from other evidence.
The [replay](../../benchmarks/review-dependencies/README.md#completeness-replay)
measures assignment on synthetic paths. Defect detection remains unmeasured.

## Context

`cloudflare/security-audit-skill` (MIT, the revision of 2026-09-14 pinned in the research note) lists attack classes
that no senior-review role owned. The skill also brings its own method: phases, a coverage register, an independent verifier,
`needs_validation` and validators. senior-review already has isolated jobs, a verifier, `coverage.json` with the
critic, and declared gaps.

Every member of the `security-auditor` composition joins the body of every `code-auditor` job, because
`security-auditor` is itself a member of the `code-auditor` composition. The eight new role files together hold
about 4,000 words (4,149 when measured).

## Decision

- Only the attack classes enter. Each is written in the form of Daodan's roles, never copied from the skill's text.
- Where an existing role already owns a check, the new role does not repeat it and names that owner in «Boundaries».
- There are eight new roles: `http-framing-auditor`, `identity-transition-auditor`, `client-context-auditor`,
  `build-release-auditor`, `deployment-boundary-auditor`, `message-authority-auditor`, `local-ipc-auditor` and
  `memory-safety-auditor`.
- They stand alone in `daodan/review/catalog.toml`:
  - they are not in the `security-auditor` composition;
  - they are not in any automatic roster (light, `quick`, `standard`, `deep`);
  - no signal in `review_roster.py` activates them.

  The branch-review coordinator picks them in Phase 1 from their mandates.
- Existing roles gain three checks:
  - derived readers in `authorization`;
  - work done before authentication in `capacity-quota`;
  - MCP server identity, dispatchers, delegation and loop bounds in `ai-boundary`.
- Three problems that had no owner get one:
  - server-side redirect to a destination the caller chooses: `untrusted-resource`;
  - account enumeration from sign-in and recovery responses: `identity-transition`;
  - server-side prototype pollution: `input-validation`.

## Alternatives considered

- Make the eight roles members of `security-auditor`: rejected. That adds about 4,000 words to every review.
- Import the skill's method: rejected. It duplicates senior-review's own jobs, verifier and coverage accounting.
- The skill's "wildcard" and "obvious things" agents, its severity grades, and its carry-over of findings between runs:
  not imported.
- Find overlaps by keyword search over the security roles only: replaced by reading every role and the taxonomy.

## Consequences

- No benchmark with seeded defects and decoys measures the new roles or the added checks. The burden of proof stays
  open in the backlog. Reviewers added without a measured value have been withdrawn once before.
- The tests prove only that the catalog lists the roles and that their files exist.
- `defect-taxonomy/references/security.md` has no section for the new roles' classes.

## Evidence

- [`docs/research/review-security-classes.md`](../research/review-security-classes.md)
- [`docs/reference/plugins/senior-review-catalog.md`](../reference/plugins/senior-review-catalog.md)
- [`daodan/review/catalog.toml`](../../daodan/review/catalog.toml)
- [`docs/backlog.md`](../backlog.md)
