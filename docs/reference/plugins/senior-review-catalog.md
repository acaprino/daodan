# Senior Review: reviewer catalog

[← Codebase Map](codebase-map.md) · [L4 · Tools and catalogs](../../README.md#tools-and-catalogs) · [Review →](../../architecture/services/review.md)

Level 4 reference for the reviewers of the `senior-review` plugin: every identity of `daodan/review/catalog.toml`,
what it owns and when a review includes it. To run a review read the
[plugin README](../../../plugins/senior-review/README.md); for how rosters, jobs and verification work read
[Review (`senior-review`)](../../architecture/services/review.md). To add a role or change its selection,
follow the [Senior Review maintainer playbook](../../architecture/review-playbook.md).

## Terms

- **Identity** is a name a review can choose, written `senior-review:<name>`.
  The [catalog](../../../daodan/review/catalog.toml) lists the available identities in `[components].roles`.
  Each is either an atomic role or a composition. A review selects a subset based on the change.
- **Atomic role**: an identity backed by one prompt file, `daodan/review/roles/<name>.md`. Its header states the
  defect class it owns, when to trigger it and when not to. The role file is the normative text; this page only
  indexes it.
- **Composition**: an identity with no file of its own. `[reviewers.compositions.<name>]` lists its members, which
  are atomic roles or other compositions. `daodan/core/composition.py` expands it to its leaf roles, each once, so
  a composition is one job made of several role files.
- **Roster**: the identities `daodan/core/review_roster.py` computes for a review from its shape (`light` before a
  commit, `branch` before a merge), its kind (`changeset`, `plan`, `spec`, `doc`), its rigor (`quick`, `standard`,
  `deep`) and the signals it measures on the diff, the paths and the map.

In a branch review the coordinator's choice of reviewers replaces the computed roster, and it may name any identity
of the catalog. The catalog also exports the contracts of `daodan/review/contracts/`, described in
[Review](../../architecture/services/review.md#catalog-roles-and-contracts-daodanreview).

## How the roster picks an identity

| Trigger | Source in `review_roster.py` | Meaning |
|---|---|---|
| Light roster | `LIGHT_ROSTER` | The one reviewer of a light review: `code-auditor` for a changeset, `premise-auditor` for a plan, a specification or a document |
| Standard roster | `STANDARD_ROSTER` | A branch review of a changeset at `quick` or `standard` rigor |
| Deep roster | `DEEP_ROSTER` | A branch review of a changeset at `deep` rigor: requested, or forced by a changed public interface, a sensitive path, a changed manifest or contract file, or a changed symbol with at least `DEEP_CALLERS` callers |
| Kind roster | `KIND_ROSTER` | The fixed set of a plan, a specification or a document under a branch review |
| Signal | `SIGNAL_ROLE` | Added to a branch roster at any rigor when the named signal is present. A content signal is a pattern matched on the changed lines or a changed path (`SIGNAL_PATTERNS`, `SIGNAL_PATHS`) |
| Language | `LANGUAGE_ROLE` | Added for a changeset when a changed production file has that language’s suffix or is a TypeScript compiler configuration |
| Technology | `TECHNOLOGY_ROLE` | Added for a changeset when the map recognizes that technology in the build unit of a changed file |
| [Dependency consumers](../../architecture/services/review.md#dependency-changes) | `dependency_signals` | Apply language, path and unit rules to reached production files. Keep the required members through team selection. Without a usable map pair the owning unit provides a lead with a gap. |
| Boundary path | `BOUNDARIES` | An applicable production path or mapped consumer selects the corresponding standalone specialist. See the [examples](#security). |
| Passive ZAP alert | `passive_signals` | An exact handler in scope on the bound candidate requires the security composition. ZAP supplies evidence and has no separate reviewer identity. |
| Code floor | `CODE_FLOOR` | Required beside `code-auditor` unless preparation excludes it with evidence bound to the candidate and the scope |
| Support | `SUPPORT` | Dispatched by the procedure itself, beside the roster: `premise-auditor`, and the plugin's `isolated-worker` and `isolated-worker-map`, which are not identities of the catalog |

**Example.** The Technology row. The shop's server declares the `stripe` package, and the change touches only
`api/addresses.py`. If the map proves that neither this file nor the code directly linked to it imports the package,
`stripe-auditor` stays out. Without that proof it joins, and a gap says why.

In a light changeset review, the single job retains signal, language, technology and
sensitive-path obligations even when the caller supplied no context. The `trust`
word pattern applies only to claims. Sensitive paths force deep rigor on a branch.
An exact passive alert requires security review without changing the rigor.

## Compositions

| Composition | Members | When the roster picks it |
|---|---|---|
| `code-auditor` | `local-correctness-auditor`, `local-concurrency-auditor`, `input-validation-auditor`, `resource-lifecycle-auditor`, `algorithmic-cost-auditor`, `security-auditor`, `data-integrity-auditor`, `chicken-egg-detector`, `temporal-resilience-auditor`, `distributed-flow-auditor`, `api-contract-auditor`, `logic-integrity-auditor` | Light roster of a changeset; standard and deep roster |
| `security-auditor` | `authorization-auditor`, `session-delegation-auditor`, `secret-exposure-auditor`, `input-validation-auditor`, `untrusted-resource-auditor`, `browser-security-auditor`, `callback-authenticity-auditor`, `ai-boundary-auditor`, `audit-trail-auditor`, `capacity-quota-auditor` | Deep roster; signal `trust`; code floor; member of `code-auditor` |
| `data-integrity-auditor` | `transaction-integrity-auditor`, `schema-coherence-auditor`, `cache-consistency-auditor`, `data-representation-auditor`, `data-retention-auditor` | Deep roster; signal `persistence`; code floor; member of `code-auditor` |
| `distributed-flow-auditor` | `message-delivery-auditor`, `remote-effect-auditor`, `service-resilience-auditor`, `session-delegation-auditor`, `environment-binding-auditor` | Signal `distributed`; code floor; member of `code-auditor` |
| `performance-auditor` | `sql-efficiency-auditor`, `algorithmic-cost-auditor`, `asset-delivery-auditor`, `capacity-quota-auditor`, `runtime-cost-auditor`, `resource-lifecycle-auditor`, `responsiveness-auditor` | Signal `performance` |
| `operability-auditor` | `observability-auditor`, `service-health-auditor`, `release-compatibility-auditor`, `environment-binding-auditor`, `feature-flag-auditor`, `recovery-auditor`, `build-pruning-auditor` | Signal `operability` |
| `accessibility-auditor` | `accessible-navigation-auditor`, `accessible-perception-auditor`, `ui-layering-auditor` | Signal `accessibility`: a changed view or style file (`.html`, `.htm`, `.xhtml`, `.jsx`, `.tsx`, `.vue`, `.svelte`, `.css`, `.scss`, `.less`, also with `.j2`), or a changed line that names a control, the keyboard or the focus |
| `cleanup-auditor` | `application-reachability-auditor`, `dependency-usage-auditor`, `artifact-lifecycle-auditor`, `asset-delivery-auditor`, `secret-exposure-auditor`, `workspace-hygiene-auditor` | Deep roster |
| `dependency-auditor` | `dependency-usage-auditor`, `dependency-provenance-auditor` | Signal `manifest`: a changed manifest or lockfile |
| `tauri-auditor` | `tauri-ipc-auditor`, `tauri-hardening-auditor`, `tauri-sync-auditor`, `tauri-reliability-auditor`, `build-pruning-auditor` | Technology `tauri`; signal `tauri` |

**Example.** You choose `security-auditor` and `cleanup-auditor`. Both contain `secret-exposure-auditor`, the role
that looks for keys left in the code. Only the cleanup job receives it, because that job has fewer roles, so the
same check is not paid for twice.

## Atomic roles

Each row gives the defect class from the role's own header, the compositions that include the role, and the trigger
that selects the role by itself. "Standalone" means no composition includes it. A role with no trigger of its own
enters a review through its compositions or through the coordinator's choice.

### Correctness, logic and architecture

| Role | Owns | Included in | Own trigger |
|---|---|---|---|
| `local-correctness-auditor` | Local values, control flow, state ownership and returned outcomes | `code-auditor` | none |
| `local-concurrency-auditor` | Interleavings and publication of local shared state | `code-auditor` | none |
| `logic-integrity-auditor` | Domain invariants, ordering, idempotency and terminal states across components | `code-auditor` | Deep roster; kind roster of a `spec`; code floor |
| `api-contract-auditor` | Drift and compatibility across declared APIs, runtime validators, clients, message schemas and structured AI outputs | `code-auditor` | Signal `contract` (a changed contract file); code floor; required when the bound map shows a changed interface or changed effects of a symbol |
| `chicken-egg-detector` | Startup cycles, unavailable bootstrap prerequisites and initialization ordering defects | `code-auditor` | Signal `startup`; kind roster of a `plan`; code floor |
| `temporal-resilience-auditor` | Failure over time: stalled jobs, retry amplification, uncleared guards, silent subsystem death and clock hazards | `code-auditor` | Signal `timers`; code floor |
| `irreversible-action-auditor` | Deletions and overwrites that proceed on missing, stale or ambiguous proof | standalone | Signal `irreversible` |
| `boundary-auditor` | Code that crosses an architectural boundary the project has declared | standalone | Deep roster |
| `prior-art-auditor` | New code that re-implements what the codebase already has, knowledge encoded twice, competing owners of one concept, a check repeated along one path, handling for cases no producer writes and stored state that is derivable | standalone | Deep roster |
| `premise-auditor` | Independent derivation of code claims, a standalone premise challenge, and the check of what a plan, record or document claims about the code | standalone | Light roster and kind roster of a `plan`, `spec` or `doc`; deep roster; support |

**Example.** The shop gains a function that rounds prices, and an equal one already exists in another file. Both
give the right result, so this is not a case for `local-correctness-auditor`. `prior-art-auditor` reports the second
copy: one day somebody corrects one and forgets the other.

### Security

| Role | Owns | Included in | Own trigger |
|---|---|---|---|
| `authorization-auditor` | Object, tenant, operation and privilege authorization bypasses | `security-auditor` | none |
| `session-delegation-auditor` | Failures in credential identity, session lifetime and delegated authority | `security-auditor`, `distributed-flow-auditor` | none |
| `secret-exposure-auditor` | Disclosure of usable secrets or internal state; failures of cryptographic confidentiality or key lifetime | `security-auditor`, `cleanup-auditor` | none |
| `input-validation-auditor` | Untrusted values interpreted as executable syntax, or work beyond effective input limits | `security-auditor`, `code-auditor` | Code floor |
| `untrusted-resource-auditor` | File, upload and outbound-request confinement bypasses | `security-auditor` | none |
| `browser-security-auditor` | Browser trust-boundary failures in markup, authenticated mutations and cross-origin access | `security-auditor` | none |
| `callback-authenticity-auditor` | Forged or stale callbacks accepted as authentic events | `security-auditor` | none |
| `ai-boundary-auditor` | Untrusted AI context or model output acquiring unauthorized authority | `security-auditor` | none |
| `audit-trail-auditor` | Missing attribution or tampering in required audit records | `security-auditor` | none |
| `capacity-quota-auditor` | Admission, aggregate limits and backpressure under legitimate or adversarial workloads | `security-auditor`, `performance-auditor` | none |

**Example.** A customer with a valid login changes the number in the address of the order page and reads somebody
else's order. The login is real, so this is not a case for `session-delegation-auditor`. `authorization-auditor`
reports that nobody checks whose order it is.

The eight roles below stay outside `security-auditor`. Their own paths can require
them, including in the single light job. The examples illustrate the path rules.
The coordinator can also choose any of them by mandate when names give no clue.
See the [selection decision](../../adr/2026-11-28-import-security-attack-classes-as-standalone-review-roles.md).

| Role | Owns | Included in | Own trigger |
|---|---|---|---|
| `http-framing-auditor` | One HTTP request, response or cache key read differently by two components, so that it reaches the wrong principal | standalone | `http-framing`, e.g. `http/parser.go` or `reverse-proxy/` |
| `identity-transition-auditor` | Account transitions that bind proof of identity to the wrong account, session or assurance level | standalone | `identity-transition`, e.g. `oauth/`, `mfa/` or `password-reset.ts` |
| `client-context-auditor` | Browser-side trust decisions that take input from another window, tab, origin or account as their own | standalone | `client-context`, e.g. `postMessage.ts` or `webview/` |
| `build-release-auditor` | A lower-trust contributor, job or input reaching trusted build output, release authority or the update channel | standalone | `build-release`, e.g. `.github/workflows/` or `Jenkinsfile` |
| `deployment-boundary-auditor` | Deployment configuration that gives a workload, network peer or tenant authority the application assumes it lacks | standalone | `deployment-boundary`, e.g. `k8s/`, `Dockerfile` or `*.tf` |
| `message-authority-auditor` | Messages and RPC calls acted on with an authority their authenticated sender does not hold | standalone | `message-authority`, e.g. `queues/`, `kafka/` or `pubsub/` |
| `local-ipc-auditor` | Another app, page, local user or process invoking a native app, helper or daemon with the app's own authority | standalone | `local-ipc`, e.g. `ipc/`, `dbus/` or `named-pipe.ts` |
| `memory-safety-auditor` | Untrusted input that breaks a bound, lifetime, type or ABI contract in native code | standalone | `memory-safety`, e.g. `*.c`, `*.cpp` or `ffi/` |

**Example.** A message in the `refunds` queue says which customer gets the money back. It arrives once and intact,
so this is not a case for `message-delivery-auditor`. `message-authority-auditor` reports that the server never
checks whether the sender may ask for that refund.

Five more roles stand outside in the same way, each with its own path rule. The first three are lenses: each
follows one mechanism across every domain instead of owning a domain, so its path names where a shared control,
a default or a price is written. All five load only their category of the taxonomy reference
`trust-boundaries.md`
([ADR](../../adr/2026-12-19-bring-security-classes-in-by-mechanism.md)).

| Role | Owns | Included in | Own trigger |
|---|---|---|---|
| `control-parity-auditor` | A control that holds on one path and is missing on a sibling, on a second route to the same effect or after a change | standalone | `control-parity`, e.g. `middleware/`, `guards/` or `policies/` |
| `secure-default-auditor` | A security control whose unconfigured, degenerate or failed state is the permissive one | standalone | `secure-default`, e.g. `defaults.py`, `fallbacks/` or `first-run/` |
| `value-abuse-auditor` | A legitimate actor obtaining money, goods, credit or paid capacity that the product's rules do not grant | standalone | `value-abuse`, e.g. `checkout/`, `coupons/` or `refunds.ts` |
| `execution-containment-auditor` | Code the program runs without having written it reaching the host, the network or another run beyond its containment | standalone | `execution-containment`, e.g. `sandbox/`, `seccomp/` or `plugin-host/` |
| `agent-harness-auditor` | Text from a workspace, a tool or a model run taking the authority of the person or pipeline that operates an agent | standalone | `agent-harness`, e.g. `mcp/`, `agent-hooks/` or `permission-rules.ts` |

**Example.** The page sends the total together with the order, and a customer changes it to 1 euro. The order is
their own, so this is not a case for `authorization-auditor`. `value-abuse-auditor` reports that the server charges
the number it received instead of working out the price again.

### Data integrity and persistence

| Role | Owns | Included in | Own trigger |
|---|---|---|---|
| `transaction-integrity-auditor` | Persistent invariants broken by transaction boundaries, concurrent writes or replay | `data-integrity-auditor` | none |
| `schema-coherence-auditor` | Disagreement between the representations of one persistent object: applied DDL, ORM declarations, handwritten SQL, procedures, triggers and views | `data-integrity-auditor` | none |
| `cache-consistency-auditor` | Stale or incorrectly scoped derived reads beyond the consistency contract | `data-integrity-auditor` | none |
| `data-representation-auditor` | Meaning lost in persisted values, pagination and data conversions | `data-integrity-auditor` | none |
| `data-retention-auditor` | Deletion and expiry paths that violate approved retention obligations | `data-integrity-auditor` | none |
| `storage-durability-auditor` | File writes that lose or corrupt data on crash, full disk, write error or concurrent access | standalone | Signal `storage` |

**Example.** A customer cancels an order, but the order page still shows it as on its way, because it reads a copy
that nobody renewed. The database is right, so this is not a case for `transaction-integrity-auditor`.
`cache-consistency-auditor` reports the old copy.

### Distributed systems

| Role | Owns | Included in | Own trigger |
|---|---|---|---|
| `message-delivery-auditor` | Broker work lost, duplicated or misordered against its delivery contract | `distributed-flow-auditor` | none |
| `remote-effect-auditor` | Remote effects repeated, falsely acknowledged or left unreconciled after failures | `distributed-flow-auditor` | none |
| `service-resilience-auditor` | Cross-service failures that violate deadlines, retry budgets or recovery isolation | `distributed-flow-auditor` | none |

**Example.** The server asks a payment service for 20 euros, the answer gets lost and the server asks again. The
customer pays twice. `service-resilience-auditor` judges how often and for how long the server may try again.
`remote-effect-auditor` reports that the second request is not recognised as the same payment.

### Performance, resources and cost

| Role | Owns | Included in | Own trigger |
|---|---|---|---|
| `sql-efficiency-auditor` | Database work amplification and effective access paths against the workload | `performance-auditor` | none |
| `algorithmic-cost-auditor` | Input-dependent computation, peak allocation and blocking work | `performance-auditor`, `code-auditor` | Code floor |
| `asset-delivery-auditor` | Redundant asset and bundle delivery on required request paths | `performance-auditor`, `cleanup-auditor` | none |
| `runtime-cost-auditor` | Billable work attribution and enforcement of declared spending limits | `performance-auditor` | none |
| `resource-lifecycle-auditor` | Acquisition, ownership and release across success, error and cancellation, including pools and task lifetimes | `performance-auditor`, `code-auditor` | Signal `resources`; code floor |
| `responsiveness-auditor` | User-facing work that blocks the main or UI thread beyond its declared budget without progress or cancellation | `performance-auditor` | none |

**Example.** A page lists fifty orders and asks the database for the customer of each one, so it makes fifty-one
trips where one or two would do. `sql-efficiency-auditor` counts the trips and reports them.
`algorithmic-cost-auditor` looks at the computation and the memory of the code itself.

### Operability and release

| Role | Owns | Included in | Own trigger |
|---|---|---|---|
| `observability-auditor` | Whether operational failures produce usable signals and reach the intended receiver | `operability-auditor` | none |
| `service-health-auditor` | Steady-state readiness and liveness against useful serving capability | `operability-auditor` | none |
| `release-compatibility-auditor` | Coexistence, continuity and rollback across supported releases | `operability-auditor` | none |
| `environment-binding-auditor` | Resolved environment configuration and routing to the intended resources | `operability-auditor`, `distributed-flow-auditor` | none |
| `feature-flag-auditor` | Flag state transitions, fallback and coexistence across supported configurations | `operability-auditor` | none |
| `recovery-auditor` | Recoverable assets and restoration into usable service after the declared disaster | `operability-auditor` | none |
| `build-pruning-auditor` | Whether what the code reaches only by name survives the optimizer of the shipped build | `operability-auditor`, `tauri-auditor` | none |

**Example.** The database is down, yet the server's health page still answers `ok`, so customers keep arriving and
every order fails. `service-health-auditor` reports that answer. `observability-auditor` asks another question: does
anybody receive an alert when orders fail?

### Frontend, UI and accessibility

| Role | Owns | Included in | Own trigger |
|---|---|---|---|
| `ui-coherence-auditor` | Labels, status and actions that do not match what the system knows and does, traced from backend producers through state models to UI projections and commands | standalone | Signal `ui_coherence`: the `ui` or `tauri` signal, a changed view file (`.html`, `.htm`, `.xhtml`, `.jsx`, `.tsx`, `.vue`, `.svelte`), or a build unit with `react` or `tauri` |
| `ui-layering-auditor` | What the rest of the screen does when an element appears, resizes or leaves: who stands in front, who gives up room and how much is redrawn ([examples](#layers-placement-and-redraw-by-example)) | `accessibility-auditor` | none |
| `ui-race-auditor` | Observable timing failures between asynchronous data, rendering, layout and user interaction | standalone | Signal `ui` |
| `accessible-navigation-auditor` | Semantic and keyboard access to required interactive journeys | `accessibility-auditor` | none |
| `accessible-perception-auditor` | Perceptible information, feedback and effective layout on required UI journeys | `accessibility-auditor` | none |
| `react-auditor` | React render, effect and state defects, including unavailable providers on error and loading paths | standalone | Language `react` (`.tsx`, `.jsx`), technology `react`, affected dependency consumers |

**Example.** The order page says "Paid" while the bank has not answered yet. `ui-coherence-auditor` compares the words
on screen with what the server knows. It reports the label, because the customer believes the payment went through.

**Example.** In the shop, "Added to cart" opens over the products and the whole page moves up to make room for it. The
next press lands on another product. A notice should stand in front of the page, and nothing should move for it.
`ui-layering-auditor` reports the movement, even though every button still works.

**Example.** The customer opens Monday's cart and then Tuesday's. Monday's answer arrives last, and its items replace
Tuesday's. `ui-race-auditor` reports it: the page is right or wrong depending on which answer comes first.

**Example.** On a small phone the total bar always covers "Pay", whatever opens or closes.
`accessible-perception-auditor` reports it: the customer cannot press the button at all.

#### Layers, placement and redraw by example

Movement alone is never a defect. `ui-layering-auditor` asks what the element is for, then judges what the rest of the
screen does:

| In the shop | Reported | Why |
|---|---|---|
| The menu of an order opens and the row below covers half of it | Yes | A menu stands in front of all it covers |
| The first tick brings in a "Send all" bar above the orders, and they all move down | Yes | A tick does not ask for a bar, so the room of the bar must be there beforehand. The second tick lands on another order |
| The cookie banner stands in front of everything, over the "Pay" button | Yes | Nothing moves, yet the banner hides a control the customer needs while it is open |
| Marking one order as sent draws the whole list again, back at the top and without the ticks | Yes | The change concerns one row |
| "Delivery details" opens and pushes down what follows | No | The customer asked for it there |
| The customer presses "Pay" and an error appears at once under the empty address, pushing down the rest of the form | No | It answers there and at once what the customer did. An error that waits for the server, or that moves "Pay" away while it is being pressed, is reported |
| The total bar stays at the foot, in room of its own | No | Nothing moves for it |
| Another category replaces the products | No | The new products take the place of the old ones |
| A dialog opened with `showModal()` has a lower `z-index` than the menu | No | The browser puts that dialog above every `z-index` |
| A sale banner arrives above the products while the customer reads further down | Depends | A browser with scroll anchoring holds the products still when the banner joins the page that scrolls. Nothing holds them at the very top of the page, or when the banner gets its room from a padding. Then the reviewer reports the movement |
| No rule of the shop says whether the filters cover the products or stand beside them | As a gap | Nothing contradicts a role that is open |

The reviewer works inside the job of `accessibility-auditor`, which reads every changed view and style file with one of
the [endings above](#compositions). No word has to give the defect away: a page that moves, or a list drawn again,
has no word of its own. The table says what the computed roster does. A light, code or PR review keeps that roster. In a
team review the choice of the coordinator replaces it.

| What changes | Read | Why |
|---|---|---|
| `Cart.tsx`, `menu.css` or `order.html.j2`, whatever the line | Yes | The file draws the page. If only a colour changes, there is nothing to report |
| `Cart.tsx` and `layers.ts`, which holds only the order of the layers | Yes | `Cart.tsx` brings in the job, and the job reads the whole change |
| Any file, a test too, when a changed line has `<button>`, `aria-hidden` or `preventDefault()` | Yes | The line names a control, the keyboard or the focus |
| `layers.ts` alone, with other lines | No | Nothing says that a plain script draws. The roster answers `unknown`, not `no`, and the review records the gap |
| `menu.css` in `tests/`, with other lines | No | No customer sees it. The roster gives the same answer |
| JSX in `Cart.js`, `cart.astro`, `order.html.erb`, `menu.sass`, a Flutter or SwiftUI view, an Android layout, with other lines | No | The signal does not know the ending of the file. The roster gives the same answer |

The coordinator of a team review can choose `ui-layering-auditor` by name. It then has a job of its own, and the job of
`accessibility-auditor` leaves that check out. To mark `accessibility-auditor` `not-applicable` takes this check away
too. To keep it, mark only the two `accessible-*` reviewers. The
[trials](../../../benchmarks/review-recall/interface-layers.md) say how often it finds a defect and how often it is
wrong.

### Languages, stacks and platforms

| Role | Owns | Included in | Own trigger |
|---|---|---|---|
| `typescript-auditor` | Places where the TypeScript types stop describing the runtime value | standalone | Language `typescript` (`.ts`, `.tsx`, `.mts`, `.cts`, `tsconfig*.json`) |
| `python-auditor` | Python evaluation and control-flow semantics that give a wrong result: defaults, binding, short-circuit, return and exception paths | standalone | Language `python` (`.py`, `.pyi`) |
| `rust-auditor` | Safe Rust whose language semantics give a wrong result: reachable panics, release-mode overflow and casts, drop order and guard scope, discarded results, async cancellation and blocking | standalone | Language `rust` (`.rs`) |
| `stripe-auditor` | Stripe integration code that loses, duplicates or trusts a payment event | standalone | Signal `stripe`; technology `stripe`, dropped when the map proves that no changed file and no one-hop neighbour imports it |
| `tauri-ipc-auditor` | Tauri IPC paths on which a compromised webview reaches the host | `tauri-auditor` | none |
| `tauri-hardening-auditor` | Tauri configuration that widens the boundary beyond what the page needs | `tauri-auditor` | none |
| `tauri-sync-auditor` | Tauri state that diverges between backend, windows and frontend copies | `tauri-auditor` | none |
| `tauri-reliability-auditor` | Tauri paths that freeze, crash, leak or fail on one platform | `tauri-auditor` | none |

**Example.** The page loads a saved cart and writes `as Cart`, which tells TypeScript to trust it. An old cart
without prices passes, and the total becomes `NaN`. `typescript-auditor` reports the type that promises more than
the value holds. No request between two programs is involved, so this is not a case for `api-contract-auditor`.

### Tests, cleanup, dependencies and hygiene

| Role | Owns | Included in | Own trigger |
|---|---|---|---|
| `testing-auditor` | Behavior the change leaves unprotected, and tests that cannot fail, are weakened or are flaky | standalone | Deep roster; signal `testing` (a changed test file) |
| `application-reachability-auditor` | Whether application symbols and assets retain a legitimate consumer | `cleanup-auditor` | none |
| `artifact-lifecycle-auditor` | Documentary and migration artifacts against current intent and lifecycle | `cleanup-auditor` | none |
| `dependency-usage-auditor` | Actual dependency consumers and declaration ownership per package | `dependency-auditor`, `cleanup-auditor` | none |
| `dependency-provenance-auditor` | Installed or declared packages whose origin or version carries a known, reachable risk | `dependency-auditor` | none |
| `workspace-hygiene-auditor` | Tracked files that the build regenerates, ignore rules that hide needed sources, scratch and merge residue, and unintended git state | `cleanup-auditor` | Signal `workspace` |

**Example.** The shop installs `widgett`, whose name is almost that of the known package `widget`. The code uses it,
so this is not a case for `dependency-usage-auditor`. `dependency-provenance-auditor` asks whether it is the package
the team wanted, and marks the name as one to check.
