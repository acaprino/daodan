# Bring security classes in by mechanism, with lens roles outside the rosters

- **Status:** Accepted
- **Date:** 2026-12-19

## Context

Three sources of security checks were read again on 19 December 2026, at the commits pinned in the research note:
`cloudflare/security-audit-skill` (MIT), whose classes entered once on 28 November; `trailofbits/skills`
(CC BY-SA 4.0); `anthropics/claude-code-security-review` (MIT).

Since the commit adopted in November, Cloudflare's class files gained one class («absent and uneven controls»),
fourteen «more to check» blocks and about 250 named checks. Read against every role and the taxonomy, most of
those checks are forms of a check a Daodan role already states. What the roles did not have is what several
checks share: the mechanism by which a control that exists does not hold. Three mechanisms have no owner because
they belong to no domain: a control present on one path only, a control whose unconfigured or failed state is
permissive, and a legitimate actor who takes value the rules do not grant. Two domains had no owner: the harness
that operates an agent, and the containment of code the program did not write.

The November decision stands: a member of `security-auditor` enters the body of every `code-auditor` job, so
knowledge added there is paid by every review. Its record also left one consequence open: the taxonomy had no
sections for the classes of the new roles.

## Decision

- Checks enter as classes of the defect taxonomy and as roles, written in Daodan's form. No text of a source is
  copied.
- The classes are organized by mechanism, not by the source's files. A new reference,
  `defect-taxonomy/references/trust-boundaries.md`, holds nine categories and 55 classes: control parity,
  defaults and failure direction, abuse of value, check and use that disagree, missing binding, authority that
  outlives its reason, authority from position, agent harness, containment of untrusted code. A routing table
  names the owner of each form.
- Five roles enter the catalogue, each loading only its category:
  - three lenses that follow one mechanism across every domain: `control-parity-auditor`,
    `secure-default-auditor`, `value-abuse-auditor`;
  - two domain roles: `agent-harness-auditor`, `execution-containment-auditor`.

  Like the eight roles of November they are in no composition, so their prompts are not added to every
  generalist. Each has a path rule in `review_roster.BOUNDARIES`, as the
  [amendment of the same day](2026-11-28-import-security-attack-classes-as-standalone-review-roles.md#amendment-of-2026-12-19)
  gave the eight: a production path that matches requires the role, also in the single light job. The
  coordinator can still pick a role from its mandate when names give no clue.
- Six of the eight November roles gain one sentence that names the classes of `trust-boundaries.md` they load.
  This closes the consequence left open in November.
- Forms whose owner is a member of `security-auditor` enter `security.md`, which those roles already load on
  demand: five classes (injection through names, options and structure; XML external entities; mass assignment
  and over-broad serialization; asymmetric work and amplification; exposure through build and diagnostic
  artifacts) and one line each in cryptographic misuse, deserialization, path traversal and SSRF.
- Four existing roles gain one check or one boundary: `build-release` (text reaching the prompt of an AI agent
  step), `client-context` (messages to a browser extension), `memory-safety` (format strings and variadic calls),
  `ai-boundary` (the boundary with `agent-harness`).
- The completeness critic gains one category: siblings of a verified finding that no report examined.

From Trail of Bits enter concepts only: the three readers of an interface and the dangerous default
(`sharp-edges`), the report and skip rule of each kind of insecure default (`insecure-defaults`), the control a
change removes (`differential-review`), the path of outside text into an agent in CI
(`agentic-actions-auditor`), the search for siblings of a confirmed defect (`variant-analysis`). From Anthropic
enter some precedents on what is not a finding, as anti-patterns for the reviewer.

## Cost

| What | Size | Who pays |
|---|---|---|
| Five new roles | 3,045 words | Only a review that changes a matching path, or whose coordinator picks them |
| `trust-boundaries.md` | 34.6 KB, read by category | Only the roles that name a category |
| `security.md` | from 11.2 KB to 17.5 KB | A review whose security roles load it, as before |
| Body of every `code-auditor` job | 17 words more, in `ai-boundary` | Every review |
| Completeness critic | one more category | Every review that runs the critic |

## Alternatives considered

- Follow the source's layout, one section per class file: rejected. It repeats what the roles already state
  and keeps instances where the mechanism generalizes.
- Add the new forms to the members of `security-auditor`, or point those roles to the new reference: rejected
  for the cost on every review that November already refused.
- A lens role for each mechanism (check and use, binding, lifetime, position): rejected. Each form of those
  four already has a domain owner; a lens would report the same finding twice.
- A table of framework defaults (`FRAMEWORK-DEFAULTS.md`): not imported. Defaults change with the version;
  `secure-default-auditor` reads the documented default of the installed version instead.
- The exclusions of Anthropic's reviewer for denial of service, rate limits, outdated libraries and memory
  safety: not imported. Daodan has an owner for each.
- Firmware and devices, smart contracts and consensus, kernel, boot and bus interfaces, link-layer pairing and
  field protocols: left out. They are outside the software Daodan reviews.
- Leaving the five roles to the coordinator's choice alone: rejected when the work met `develop`. Selective
  routing, decided the same day, requires an automatic route for every atomic role
  (`test_automatic_routes_reach_all_atomic_catalog_roles`). The path rules are narrow names of directories and
  files; a lens has no path of its own, so `control-parity` and `secure-default` take the places where a shared
  control or a default is written (`middleware/`, `guards/`, `policies/`; `defaults.*`, `fallbacks/`).

## Consequences

- Nothing here is measured. `benchmarks/review-recall` has never run, and no case with seeded defects and decoys
  covers the new roles, classes or the critic's new category. Reviewers added without a measured value have
  been withdrawn once before.
- The tests prove only that the catalogue lists the roles, that their files exist and that every taxonomy
  reference is named by a role.
- The catalogue has 84 identities.
- The [routing replay](../../benchmarks/review-dependencies/README.md#completeness-replay) selects each of the
  five roles on its synthetic path and on none of its controls. It measures assignment, not detection. How
  often the path rules fire on real projects is not measured: `middleware/` and `defaults.*` are common names.
- A lens and a domain role can report the same cause. Consolidation merges findings with the same root cause
  and trigger; if a measure shows the pair repeating, the second role is narrowed, as decided in November.

## Evidence

- [`docs/research/review-security-classes.md`](../research/review-security-classes.md)
- [`docs/reference/upstream-repositories.md`](../reference/upstream-repositories.md)
- [`docs/reference/plugins/senior-review-catalog.md`](../reference/plugins/senior-review-catalog.md)
- [`plugins/senior-review/skills/defect-taxonomy/references/trust-boundaries.md`](../../plugins/senior-review/skills/defect-taxonomy/references/trust-boundaries.md)
- [`daodan/review/catalog.toml`](../../daodan/review/catalog.toml)
