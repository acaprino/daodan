# The attack classes of security-audit in the senior-review roles

This note founds eight security roles of senior-review: `http-framing-auditor`, `identity-transition-auditor`,
`client-context-auditor`, `build-release-auditor`, `deployment-boundary-auditor`, `message-authority-auditor`,
`local-ipc-auditor` and `memory-safety-auditor` in `daodan/review/roles/`, listed in `daodan/review/catalog.toml`, and
three checks added to existing roles. The decision is in the ADR
[Import security attack classes as standalone review roles](../adr/2026-11-28-import-security-attack-classes-as-standalone-review-roles.md);
the catalogue of roles is in [senior-review catalog](../reference/plugins/senior-review-catalog.md).

Source: [`cloudflare/security-audit-skill`](https://github.com/cloudflare/security-audit-skill), MIT licence, commit
`c1c8a8c` of 14 September 2026. The roles are written in the form of Daodan's roles; the classes come from the skill,
the text does not.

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
  `standard`, `deep`) do not include them. No signal of `review_roster.py` activates them.
- **Taxonomy:** `defect-taxonomy/references/security.md` has no sections for the classes of the eight roles.
- **`capacity-quota-auditor`** is a member of `security-auditor` with the skeleton and the colour of the performance
  roles.
- **Not imported:** the «wildcard» and «obvious things» agents, the skill's severity grades, the carry-over of
  findings from one run to the next.

## Evidence

No measure: the eight roles and the three added checks have no benchmark with seeded defects and decoys.
`tests/test_senior_review_composition.py` proves only that the catalogue lists the roles and that their files exist.
