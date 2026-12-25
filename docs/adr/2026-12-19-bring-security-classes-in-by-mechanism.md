# Bring security classes in by mechanism, as standalone roles required by boundary paths

- **Status:** Accepted
- **Date:** 2026-12-19

## Context

`cloudflare/security-audit-skill` (MIT) lists attack classes that no senior-review role owned. They first entered on
28 November 2026, as eight roles. The skill also brings its own method: phases, a coverage register, an independent
verifier, `needs_validation` and validators. senior-review already has isolated jobs, a verifier, `coverage.json`
with the critic, and declared gaps.

Every member of the `security-auditor` composition joins the body of every `code-auditor` job, because
`security-auditor` is itself a member of the `code-auditor` composition: knowledge added there is paid by every
review. The eight role files together hold about 4,000 words.

Three sources of security checks were read again on 19 December 2026, at the commits pinned in the research note:
Cloudflare's skill, `trailofbits/skills` (CC BY-SA 4.0) and `anthropics/claude-code-security-review` (MIT).

Since the commit adopted in November, Cloudflare's class files gained one class («absent and uneven controls»),
fourteen «more to check» blocks and about 250 named checks. Read against every role and the taxonomy, most of
those checks are forms of a check a Daodan role already states. What the roles did not have is what several
checks share: the mechanism by which a control that exists does not hold. Three mechanisms have no owner because
they belong to no domain: a control present on one path only, a control whose unconfigured or failed state is
permissive, and a legitimate actor who takes value the rules do not grant. Two domains had no owner: the harness
that operates an agent, and the containment of code the program did not write. The taxonomy had no sections for the
classes of the eight roles.

## Decision

- Checks enter as classes of the defect taxonomy and as roles, written in Daodan's form. No text of a source is
  copied, and no source's method is imported. Where an existing role already owns a check, a new role does not repeat
  it and names that owner in «Boundaries».
- Thirteen roles stand alone in `daodan/review/catalog.toml`. They are in no composition, `security-auditor`
  included, so their prompts are not added to every generalist:
  - eight by attack class: `http-framing-auditor`, `identity-transition-auditor`, `client-context-auditor`,
    `build-release-auditor`, `deployment-boundary-auditor`, `message-authority-auditor`, `local-ipc-auditor` and
    `memory-safety-auditor`;
  - three lenses that follow one mechanism across every domain: `control-parity-auditor`,
    `secure-default-auditor`, `value-abuse-auditor`;
  - two domain roles: `agent-harness-auditor`, `execution-containment-auditor`.
- Each of the thirteen has a path rule in `review_roster.BOUNDARIES`, a name of directories and files, never an
  expression over source. A production path that matches requires the role (`specialist_obligations`, source
  `boundary-path`). The obligation survives the coordinator's choice of the team (`composition.apply_selection`),
  and the light review folds it into its single job. The coordinator can still pick a role from its mandate when
  names give no clue.
- The classes are organized by mechanism, not by the source's files. A new reference,
  `defect-taxonomy/references/trust-boundaries.md`, holds nine categories and 55 classes: control parity,
  defaults and failure direction, abuse of value, check and use that disagree, missing binding, authority that
  outlives its reason, authority from position, agent harness, containment of untrusted code. A routing table
  names the owner of each form.
- The three lenses and the two domain roles each load only their category. Six of the eight attack-class roles name
  in one sentence the classes of `trust-boundaries.md` they load.
- Forms whose owner is a member of `security-auditor` enter `security.md`, which those roles already load on
  demand: five classes (injection through names, options and structure; XML external entities; mass assignment
  and over-broad serialization; asymmetric work and amplification; exposure through build and diagnostic
  artifacts) and one line each in cryptographic misuse, deserialization, path traversal and SSRF.
- Existing roles gain one check or one boundary each: `authorization` (derived readers), `capacity-quota` (work done
  before authentication), `ai-boundary` (MCP server identity, dispatchers, delegation and loop bounds, and the
  boundary with `agent-harness`), `build-release` (text reaching the prompt of an AI agent step), `client-context`
  (messages to a browser extension), `memory-safety` (format strings and variadic calls).
- Three problems that had no owner get one: server-side redirect to a destination the caller chooses
  (`untrusted-resource`), account enumeration from sign-in and recovery responses (`identity-transition`),
  server-side prototype pollution (`input-validation`).
- The completeness critic gains one category: siblings of a verified finding that no report examined.

From Trail of Bits enter concepts only: the three readers of an interface and the dangerous default
(`sharp-edges`), the report and skip rule of each kind of insecure default (`insecure-defaults`), the control a
change removes (`differential-review`), the path of outside text into an agent in CI
(`agentic-actions-auditor`), the search for siblings of a confirmed defect (`variant-analysis`). From Anthropic
enter some precedents on what is not a finding, as anti-patterns for the reviewer.

## Alternatives considered

- Make the attack-class roles members of `security-auditor`: rejected. That adds about 4,000 words to every review.
- Import the Cloudflare skill's method: rejected. It duplicates senior-review's own jobs, verifier and coverage
  accounting. Its "wildcard" and "obvious things" agents, its severity grades and its carry-over of findings between
  runs are not imported either.
- Find overlaps by a keyword search over the security roles only: rejected. Every role and the taxonomy are read.
- Follow the source's layout, one section per class file: rejected. It repeats what the roles already state
  and keeps instances where the mechanism generalizes.
- Add the new forms to the members of `security-auditor`, or point those roles to the new reference: rejected
  for the same cost on every review.
- A lens role for each mechanism (check and use, binding, lifetime, position): rejected. Each form of those
  four already has a domain owner; a lens would report the same finding twice.
- A table of framework defaults (`FRAMEWORK-DEFAULTS.md`): not imported. Defaults change with the version;
  `secure-default-auditor` reads the documented default of the installed version instead.
- The exclusions of Anthropic's reviewer for denial of service, rate limits, outdated libraries and memory
  safety: not imported. Daodan has an owner for each.
- Firmware and devices, smart contracts and consensus, kernel, boot and bus interfaces, link-layer pairing and
  field protocols: left out. They are outside the software Daodan reviews.
- Leaving the roles to the coordinator's choice alone: rejected. Selective routing requires an automatic route for
  every atomic role (`test_automatic_routes_reach_all_atomic_catalog_roles`). A lens has no path of its own, so
  `control-parity` and `secure-default` take the places where a shared control or a default is written
  (`middleware/`, `guards/`, `policies/`; `defaults.*`, `fallbacks/`).

## Consequences

- No benchmark with seeded defects and decoys measures these roles, the classes, the added checks or the critic's
  new category; the [review recall trials](../../benchmarks/review-recall/README.md#ethel-app-core) do not. The
  burden of proof stays open in the [backlog](../backlog.md). Reviewers added without a measured value have been
  withdrawn once before.
- The tests prove that the catalogue lists the roles, that their files exist, that every taxonomy reference is named
  by a role and that an automatic route reaches every atomic role. None proves detection.
- The [routing replay](../../benchmarks/review-dependencies/README.md#completeness-replay) selects each of the
  thirteen roles on its synthetic path and on none of its controls. It measures assignment, not detection. How
  often the path rules fire on real projects is not measured: `middleware/` and `defaults.*` are common names.
- A lens and a domain role can report the same cause. Consolidation merges findings with the same root cause
  and trigger; if a measure shows the pair repeating, the second role is narrowed
  ([research note](../research/review-security-classes.md)).

What the five roles and the classes of 19 December cost, and who pays:

| What | Size | Who pays |
|---|---|---|
| Five new roles | 3,045 words | Only a review that changes a matching path, or whose coordinator picks them |
| `trust-boundaries.md` | 34.6 KB, read by category | Only the roles that name a category |
| `security.md` | from 11.2 KB to 17.5 KB | A review whose security roles load it, as before |
| Body of every `code-auditor` job | 17 words more, in `ai-boundary` | Every review |
| Completeness critic | one more category | Every review that runs the critic |

## Evidence

- [`docs/research/review-security-classes.md`](../research/review-security-classes.md)
- [`docs/reference/upstream-repositories.md`](../reference/upstream-repositories.md)
- [`docs/reference/plugins/senior-review-catalog.md`](../reference/plugins/senior-review-catalog.md)
- [`plugins/senior-review/skills/defect-taxonomy/references/trust-boundaries.md`](../../plugins/senior-review/skills/defect-taxonomy/references/trust-boundaries.md)
- [`daodan/review/catalog.toml`](../../daodan/review/catalog.toml),
  [`daodan/core/review_roster.py`](../../daodan/core/review_roster.py),
  [`tests/test_review_dependencies.py`](../../tests/test_review_dependencies.py)
- [`docs/backlog.md`](../backlog.md)
