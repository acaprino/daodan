# The attack classes of security-audit in the senior-review roles

This note founds eight security roles of senior-review: `http-framing-auditor`, `identity-transition-auditor`,
`client-context-auditor`, `build-release-auditor`, `deployment-boundary-auditor`, `message-authority-auditor`,
`local-ipc-auditor` and `memory-safety-auditor` in `daodan/review/roles/`, listed in `daodan/review/catalog.toml`, and
three checks added to existing roles. The decision is in the ADR
[Bring security classes in by mechanism, as standalone roles required by boundary paths](../adr/2026-12-19-bring-security-classes-in-by-mechanism.md);
the catalogue of roles is in [senior-review catalog](../reference/plugins/senior-review-catalog.md).

Source: [`cloudflare/security-audit-skill`](https://github.com/cloudflare/security-audit-skill), MIT licence, commit
`c1c8a8c` of 14 September 2026. The roles are written in the form of Daodan's roles; the classes come from the skill,
the text does not.

The sources were read again on 19 December 2026, together with two more: see [The reading of 19 December 2026](#the-reading-of-19-december-2026).
A checklist of twenty attacks was compared on 21 December 2026: see [The reading of 21 December 2026](#the-reading-of-21-december-2026).

## What entered

The attack classes that no role owned. Where an existing role already owns a part, the new role sends that part to it
(section «Overlaps»). The skill's method (phases, coverage register, independent verifier, `needs_validation`,
validators) did not enter: senior-review already has isolated jobs, lenses, `coverage.json` with the critic, and
gaps.

| File of the skill | Who owns it in Daodan | Status |
|---|---|---|
| `ATTACK-CLASSES.md` | `input-validation`, `authorization`, `untrusted-resource`, `secret-exposure`, `logic-integrity`, `transaction-integrity` | already covered; one more check in `authorization`: the derived readers (search, counts, aggregates) |
| `WEB-PROTOCOL-AND-AUTH.md`, framing and cache | `http-framing-auditor` | new role |
| `WEB-PROTOCOL-AND-AUTH.md`, federated identity, MFA, passkeys, account linking and recovery | `identity-transition-auditor` | new role |
| `WEB-PROTOCOL-AND-AUTH.md`, sessions, JWT, mTLS, CSRF, cookies | `session-delegation`, `browser-security` | already covered |
| `CLIENT-SIDE.md` | `client-context-auditor`; DOM XSS, CORS and clickjacking stay with `browser-security` | new role |
| `AI-AND-LLM.md` | `ai-boundary` | one more check: identity of MCP servers, dispatchers, delegation, loops |
| `SUPPLY-CHAIN-AND-RELEASE.md` | `build-release-auditor`; the origin of packages stays with `dependency-provenance` | new role |
| `CLOUD-AND-DEPLOYMENT.md` | `deployment-boundary-auditor` | new role |
| `PROTOCOLS-RPC-AND-MESSAGING.md` | `message-authority-auditor`; delivery, order and duplicates stay with `message-delivery` and `remote-effect`, enums and defaults with `api-contract` | new role |
| `RESOURCE-EXHAUSTION-AND-AVAILABILITY.md` | `capacity-quota`, `input-validation`, `algorithmic-cost`, `service-resilience`, `resource-lifecycle` | already covered; one more check in `capacity-quota`: the work done before authentication |
| `DATA-ISOLATION-AND-LIFECYCLE.md` | `authorization`, `cache-consistency`, `data-retention`, `recovery` | already covered, with the check added in `authorization` |
| `DESKTOP-MOBILE-AND-LOCAL-IPC.md` | `local-ipc-auditor`; Tauri stays with the `tauri-*` roles | new role |
| `MEMORY-SAFETY-AND-BINARY.md` | `memory-safety-auditor`, with `defect-taxonomy/references/memory-resources.md` | new role |

## Overlaps

The owner of each check is found by reading every role and the taxonomy, not by a word search over the security roles
alone. These checks have an owner elsewhere and are not in the eight roles, which name that owner in «Boundaries»:

| Check left out | Owner |
|---|---|
| use after release, double release | `resource-lifecycle` |
| races on counters and locks, TOCTOU on files | `local-concurrency` |
| IAM grants wider than the operation | `authorization` |
| mTLS identity across proxies and meshes, signed URLs | `session-delegation` |
| events signed by the provider | `callback-authenticity` |
| secrets in artifacts, layers and logs, credentials that expire | `secret-exposure` |
| mutable references of packages | `dependency-provenance` |
| randomness of recovery tokens | `session-delegation` |
| work that goes on after cancellation | `resource-lifecycle` |
| composite keys, API keys with parameters that widen them | `cache-consistency`, `authorization` |
| origin of the WebSocket upgrade with ambient cookies | `browser-security`, with CSRF |
| binding of state, session and account of a callback to a native app | `identity-transition` |

Some stay close without being the same check: the key of the HTTP cache in `http-framing` and the dimensions of the
key in `cache-consistency`; the authority of messages in `message-authority` and the alternative paths in
`authorization`; the arithmetic of bounds in `memory-safety` and overflow and narrowing in `local-correctness`. If a
measure shows the same finding from two roles, the second is narrowed.

Three further problems have an owner: the server-side redirect to a destination the caller chooses
(`untrusted-resource`), the enumeration of accounts from sign-in and recovery responses (`identity-transition`),
server-side prototype pollution (`input-validation`).

## Open choices

- **The eight roles stand alone in the catalogue, outside `security-auditor`.** A member of `security-auditor`
  enters the body of every `code-auditor` job: eight roles are about 4,000 more words in every review. So the
  coordinator of the branch review picks them by reading their mandates; the automatic rosters (light, `quick`,
  `standard`, `deep`) do not include them. Since 19 December 2026 a production path that matches a rule of
  `review_roster.BOUNDARIES` requires the role; the coordinator can still pick one by mandate.
- **Taxonomy:** closed on 19 December 2026. Six of the eight roles name the classes of
  `defect-taxonomy/references/trust-boundaries.md` they load.
- **`capacity-quota-auditor`** is a member of `security-auditor` with the skeleton and the colour of the performance
  roles.
- **Not imported:** the «wildcard» and «obvious things» agents, the skill's severity grades, the carry-over of
  findings from one run to the next.

## Evidence

No measure: the eight roles and the three added checks have no benchmark with seeded defects and decoys.
`tests/test_senior_review_composition.py` proves only that the catalogue lists the roles and that their files exist.

## The reading of 19 December 2026

Decision: [Bring security classes in by mechanism, as standalone roles required by boundary paths](../adr/2026-12-19-bring-security-classes-in-by-mechanism.md).

| Source | Licence | Commit read | What entered |
|---|---|---|---|
| [`cloudflare/security-audit-skill`](https://github.com/cloudflare/security-audit-skill/tree/ff8913ca900023b4b50b7d0db54fb9c321d7d29f/skills/security-audit) | MIT | `ff8913c` of 17 December 2026; the difference from `c1c8a8c` | Classes and checks, rewritten |
| [`trailofbits/skills`](https://github.com/trailofbits/skills/tree/c8b882174a4a67ef0ff56ea9eb1f02fd62e764e5) | CC BY-SA 4.0 | `c8b8821` of 10 December 2026 | Concepts only |
| [`anthropics/claude-code-security-review`](https://github.com/anthropics/claude-code-security-review/tree/0c6a49f1fa56a1d472575da86a94dbc1edb78eda) | MIT | `0c6a49f` of 11 February 2026 | Some precedents on what is not a finding |

### The rule, written before the comparison

1. A check enters only if a Daodan role can own it for the software Daodan reviews: web applications, APIs,
   backend services, command-line and desktop programs.
2. A check that a role already states, read in the role's text, adds nothing.
3. A form of a class a role owns becomes a class of the taxonomy, which costs nothing until a role loads it.
4. A theme with no owner becomes a role outside every composition and roster, as in November.
5. A member of `code-auditor` does not grow.

### What the comparison showed

Cloudflare's class files gained about 250 named checks. Most are forms of a check a role already states: the
roles are written by causal check, the skill by instance. What the roles lacked is the mechanism several
instances share. So the classes enter by mechanism, in
[`trust-boundaries.md`](../../plugins/senior-review/skills/defect-taxonomy/references/trust-boundaries.md)
(categories T1 to T9), and the forms that belong to a sink enter `security.md` (6.7 to 6.10, 6.17 to 6.21).

| Part of the skill | Already stated by | Class | Role or check |
|---|---|---|---|
| Class «absent and uneven controls»: siblings, every path to one effect, an option on every path, helpers for trusted input, a filtered property reached indirectly | `authorization` for alternative entry points, `logic-integrity` for domain rules | T1 | `control-parity-auditor`, new |
| Same class: failure paths, setup and first-run paths | `irreversible-action` for the gates of deletions | T2.3, T2.4 | `secure-default-auditor`, new |
| Same class: state that outlives its request, authority given to a callee, check and use on one form, names that reach an interpreter | `http-framing`, `message-authority`, `input-validation` | T6.4, T7.4, T4.1 to T4.3, `security.md` 6.17 | none |
| «Plan and entitlement», «business rules and abuse of value» | `stripe`, `transaction-integrity` and `logic-integrity` for parts | T3 | `value-abuse-auditor`, new |
| «Values that a trusted hop sets» | `http-framing`, `deployment-boundary` | T7.2 | none |
| «API styles», «authorization and isolation», «exposure of data» | `authorization`: field permissions and derived readers | `security.md` 6.19, T5.3 | none |
| «Authentication and identity» | `input-validation` for canonical identity, `untrusted-resource` for redirects | `security.md` 6.10, T4.4 | none |
| «Cryptography, secrets and certificates» | `secret-exposure`, `session-delegation` | `security.md` 6.7, T5.2, T4.2 | none |
| «Deployment and exposed services»: retired routes, sample content, mode flags | `deployment-boundary` | T1.2, T2.1, T2.6 | the two lenses above |
| «Files, parsers and serialization» | `untrusted-resource`, `input-validation` | `security.md` 6.8, 6.9, 6.18, T4.3 | none |
| «Interpreters and injection» | `input-validation`, `audit-trail` for forged records | `security.md` 6.17 | none |
| «Outbound requests» | `untrusted-resource` | `security.md` 6.10, T4.4 | none |
| «Protocols and messaging»: TLS identity, resolved names | `session-delegation` for mTLS identity | T5.5 | none |
| «Sandboxes and untrusted code» | nobody | T9 | `execution-containment-auditor`, new |
| `WEB-PROTOCOL-AND-AUTH.md` | `http-framing`, `identity-transition`, `session-delegation`, `browser-security` | T4.5, T5.1, T6.2 to T6.4, T7.3 | the classes named in `http-framing` and `identity-transition` |
| `CLIENT-SIDE.md` | `client-context`, `browser-security` | T4.3, `security.md` 6.21 | one sentence in `client-context`: messages to a browser extension |
| `AI-AND-LLM.md` | `ai-boundary` | T8 | `agent-harness-auditor`, new |
| `SUPPLY-CHAIN-AND-RELEASE.md` | `build-release`, `dependency-provenance`, `secret-exposure` | T5.4, T5.5, T6.5 | the classes named in `build-release` |
| `CLOUD-AND-DEPLOYMENT.md` | `deployment-boundary` | T6.2, T6.4, T7; T9 for the launch, capabilities and egress of a sandbox | the classes named in `deployment-boundary` |
| `PROTOCOLS-RPC-AND-MESSAGING.md` | `message-authority`, `callback-authenticity` | T4.2, T5.3, T7.4 | the classes named in `message-authority` |
| `RESOURCE-EXHAUSTION-AND-AVAILABILITY.md` | `capacity-quota`, `runtime-cost`, `service-resilience`, `temporal-resilience` | `security.md` 6.20, T9.6 | none |
| `DATA-ISOLATION-AND-LIFECYCLE.md` | `authorization`, `cache-consistency`, `data-retention` | T5.3, T6.1, T6.4, T6.6, `security.md` 6.21 | none |
| `DESKTOP-MOBILE-AND-LOCAL-IPC.md` | `local-ipc` | T5.1, T6.5, T7.1 | the classes named in `local-ipc` |
| `MEMORY-SAFETY-AND-BINARY.md` | `memory-safety`, `resource-lifecycle` for double release | T9.5 | one check in `memory-safety`: format strings and variadic calls |

| Skill of Trail of Bits | Concept | Where it went |
|---|---|---|
| `sharp-edges` | Read an interface as three callers; the dangerous default; an algorithm the caller chooses; values that disable a limit | T2.5, `secure-default-auditor` |
| `insecure-defaults` | Six kinds of insecure default, each with what to report and what to skip | T2.1, T2.2, T2.6 and the anti-patterns of the reference |
| `differential-review` | A control that a change removes; a fix that a change undoes | T1.7, `control-parity-auditor` |
| `agentic-actions-auditor` | The paths of outside text into an agent that runs in CI | T8.3, `agent-harness-auditor`, one clause in `build-release` |
| `variant-analysis` | After a confirmed defect, look for its siblings | Category 6 of the completeness critic |
| `fp-check` | Restate the claim before verifying it | Nothing: the `premise` of a finding and the adversarial verifier already do it |
| `supply-chain-risk-auditor` | Data that is missing is not evidence | Nothing: `reviewer-common.md` already calls a missing input a gap |
| `rust-review` | Not read in full | Nothing |

From Anthropic's reviewer enter four precedents, as anti-patterns of the reference: a value only the operator
sets is not attacker input; a check missing in client code is no finding when the server decides; a default that
lives only in tests or documentation is not the product's; a missing hardening layer is not a finding by itself.

### The five roles

| Role | Kind | Its question | Nearest owners, named in its «Boundaries» |
|---|---|---|---|
| `control-parity-auditor` | lens | Which path reaches the same effect without the control? | `authorization`, `message-authority`, `logic-integrity`, `http-framing` |
| `secure-default-auditor` | lens | What does the control do when unconfigured or when it fails? | `environment-binding`, `feature-flag`, `secret-exposure`, `irreversible-action` |
| `value-abuse-auditor` | lens | What does a legitimate actor get that the rules do not grant? | `transaction-integrity`, `stripe`, `capacity-quota`, `runtime-cost`, `logic-integrity` |
| `agent-harness-auditor` | domain | Whose text takes the operator's authority? | `ai-boundary`, `build-release`, `execution-containment` |
| `execution-containment-auditor` | domain | What does code the program did not write reach? | `deployment-boundary`, `memory-safety`, `untrusted-resource` |

### Left out

- Firmware and devices, smart contracts and consensus, kernel, boot and bus interfaces, link-layer pairing, field
  protocols: outside the software Daodan reviews.
- `FRAMEWORK-DEFAULTS.md`, a table of defaults by framework: it ages with every version. The role reads the
  documented default of the installed version.
- The skill's method, signals, baseline and threat model: as in November.
- Anthropic's exclusions of denial of service, rate limits, outdated libraries and memory safety: Daodan has an
  owner for each.
- Any text of Trail of Bits: the licence is CC BY-SA 4.0 and the role files are not.

### Open choices and evidence

- **Detection.** The [Ethel trials](../../benchmarks/review-recall/README.md#ethel-app-core) did not isolate
  whether a lens finds defects the domain roles miss or repeats their findings.
- **A lens next to a domain role** can report one cause twice. Consolidation merges by root cause and trigger.
- **Path rules.** Each of the five roles has a rule in `review_roster.BOUNDARIES`, added when the work met
  the selective routing of `develop`, which requires an automatic route for every atomic role. The routing
  replay selects each role on its path and on no control. How often the rules fire on real projects is not
  measured.
- **Size:** the five roles hold 3,045 words; `trust-boundaries.md` is 34.6 KB, read by category; `security.md`
  went from 11.2 KB to 17.5 KB; the body of a `code-auditor` job gains 17 words.
- `tests/test_senior_review_composition.py` proves that the catalogue lists 84 identities, that the role files
  exist and that a role names every taxonomy reference.

## The reading of 21 December 2026

[The PATCH Guide](https://chiefagent-guides.vercel.app/g/patch-mj0okl) by chiefagent.ai (16 November 2026)
lists twenty web attacks. We checked the original page after an initial summary and applied the
[19 December rule](#the-rule-written-before-the-comparison). We used the mechanisms only. The guide states
no licence. We did not independently verify every incident or affected version.

The table compares the instructions at `8d5826e2d` with this revision. “Existing” means a reviewer already
had the stated check. It promises neither automatic assignment nor detection. Section numbers refer to
[`security.md`](../../plugins/senior-review/skills/defect-taxonomy/references/security.md) and T numbers to
[`trust-boundaries.md`](../../plugins/senior-review/skills/defect-taxonomy/references/trust-boundaries.md).

| # | Failure | Owner and previous check | Change |
|---|---|---|---|
| 1 | HTTP/2 Rapid Reset | `capacity-quota` checks per-frame work (6.20), `dependency-provenance` checks effective versions | Existing |
| 2 | Truncated credential input | `session-delegation` checks password storage. T6.3 compares different transformations | 6.7 follows required bytes through verification and cache hits even with identical transformations. [An API may reject oversize input](https://pypi.org/project/bcrypt/5.0.0/#changelog) |
| 3 | SAML response forgery | `identity-transition` checks which signed element supplies identity, `dependency-provenance` checks versions | Existing |
| 4 | Sign-in by a mutable claim | `identity-transition` checks token bindings and identifier reuse (T6.2) | Check the local account key and proof of ownership. [OIDC issuer and subject](https://openid.net/specs/openid-connect-core-1_0.html#ClaimStability) and [Entra tenant and object IDs](https://learn.microsoft.com/en-us/entra/identity-platform/claims-validation#validate-the-subject) illustrate stable keys |
| 5 | Multiple GraphQL attempts | `capacity-quota` checks aliases and batches (6.20) | Compare per-account charges with actual attempts, including concurrent batches |
| 6 | TOTP reuse | `identity-transition` checked each challenge once and its context (T5.1) | Check [single use after success](https://www.rfc-editor.org/rfc/rfc6238#section-5.2) across distinct challenges and concurrent verifiers |
| 7 | Regular expression denial of service | `input-validation` checks work and bounds (6.15) | Existing |
| 8 | JWT algorithm confusion | `session-delegation` checks allowed algorithms and key selection (6.6, 6.7) | Existing |
| 9 | Request smuggling | `http-framing` compares parsers (T4.1) | Existing |
| 10 | Cache poisoning through a forwarded host | `http-framing` compares response inputs with the cache key | Existing |
| 11 | Caller-supplied client address | `http-framing` checks the trusted hop (T7.2), `capacity-quota` checks quota identity | Existing |
| 12 | View bypassing row-level security | `authorization` checks the effective execution role | Existing |
| 13 | Predictable secret | `session-delegation` checks token randomness (6.7) | Existing |
| 14 | Secret comparison timing | `secret-exposure` checks observable timing (6.11) | Existing |
| 15 | Padding oracle | `secret-exposure` checks authenticated encryption and distinct failures (6.7) | Existing |
| 16 | Prototype pollution | `input-validation` follows a written property to its reader | Existing |
| 17 | Server-side template injection | `input-validation` checks which inputs become template source (6.5) | Existing |
| 18 | XML external entities | `untrusted-resource` and `input-validation` check resolution and parser settings (6.18) | Existing |
| 19 | Cross-site WebSocket hijacking | `browser-security` required a state change for CSRF including upgrades | Check whether an [untrusted origin](https://www.rfc-editor.org/rfc/rfc6455#section-10.2) can also receive private messages on a read-only channel |
| 20 | Username collisions | `input-validation` compared canonical storage and lookup | Include uniqueness and [changes on repeated normalization](https://engineering.atspotify.com/2013/06/creative-usernames) |

### Assignment and cost

The six changes affect discovery. For a fixed selection, job counts, members and context paths stay the same.
The three edited members of the default `code-auditor` composition shrink by 298 bytes in total.
`identity-transition-auditor` grows by 370 bytes. A branch assigns it a separate job when selected.
In [light mode](../../daodan/core/composition.py#L656-L664) it joins the single job, so a job with all four
edited roles grows by 72 bytes. At four bytes per token these deltas are about −75, +93 and +18 initial
tokens respectively. The on-demand reference grows by 694 bytes. Actual reads and token use are unmeasured.

### Regression cases

The [six public fixtures](../../tests/fixtures/review-security.json) each contain four independent observations.
For a manual replay, give the named reviewer one observation and its path at a time, withholding its label
and the other observations. Require a consequence and supporting facts for `trigger` and `regression`,
the effective safeguard for `control`, and the missing fact for `gap`. Record each decision before comparing
it with the label. These cases are separate from the [blind recall corpus](../../benchmarks/review-recall/README.md).

[`BindTest`](../../tests/test_senior_review_composition.py) replays the paths with automatic and explicit
branch selection and in light mode. It checks which job receives the role. Detection on these cases remains
unmeasured.
