# Access barriers, credentials and UI flows

Status: proposed. The code does not implement this page except where the first section says.

This page proposes how Daodan recognises every access barrier a run meets (a login page, an API that asks for a token, a
database that refuses a password, a CI secret that is not given), how it passes the barrier with test credentials, and
how the screens reached behind it enter the map and the flows. It extends the exploration of step 7,
[`run_and_observe`](../../architecture/steps/07-run-and-observe.md). Terms are in the
[glossary](../../concepts/glossary.md).

Decisions this page rests on:

| ADR | Status |
| --- | --- |
| [Detect login walls from standard signals, without a model or word lists](../../adr/2026-11-30-detect-login-walls-from-standard-signals-without-a-model.md) | Accepted |
| [Model UI navigation as `attiva` edges between existing species](../../adr/2026-12-09-model-ui-navigation-as-attiva-edges-between-existing-species.md) | Accepted |
| [Take a flow step's verb from the kind of the edge it crosses](../../adr/2026-12-09-take-a-flow-steps-verb-from-the-kind-of-its-edge.md) | Accepted |
| [Ask in the conversation for what a start needs, and give the answer to no model](../../adr/2026-12-24-ask-in-the-conversation-for-what-a-start-needs.md) | Accepted |
| [Keep what a person gives in one file their password opens](../../adr/2026-12-24-keep-what-a-person-gives-in-one-file-their-password-opens.md) | Accepted |
| [Reuse the session the project's own tests create before asking for a login](../../adr/2026-11-29-reuse-the-session-the-projects-tests-create-before-asking-for-a-login.md) | Proposed |
| [Recognise access barriers only from protocol signals, official parsers and servers' structured logs](../../adr/2026-12-09-recognize-access-barriers-from-protocol-signals-and-structured-logs.md) | Proposed |
| [Explore programmatically first, and let a model act only on the gaps through a closed-schema channel](../../adr/2026-12-09-explore-programmatically-first-and-let-a-model-act-only-on-the-gaps.md) | Proposed |

## Already in the product

Described elsewhere; listed here only to mark the boundary of the proposal.

| Part | Described in |
| --- | --- |
| The ten verbs of a flow step, taken from the kind of the step's edge; `stessa informazione` (same information) is an arrow of the map and never a step's verb | [Map model](../../concepts/map-model.md) |
| The flow type `ui_ux` | [Map model](../../concepts/map-model.md) |
| The family of an edge derived from its kind (`EDGE_FAMILY`) | [Map model](../../concepts/map-model.md) |
| `applicazione` (application) and `schermata` (screen) nodes for each folder the browser explored, the `dispositivo` (device) node of the surface an application runs on, and the observed `attiva` (triggers) edge from a screen to the screen a press navigated to | [Map model](../../concepts/map-model.md) |
| The login wall of a web page read from standard signals, and the gap `login_not_passed` | [Step 7](../../architecture/steps/07-run-and-observe.md) |
| The question to the person for a variable a start lacks and for a web login, the login typed by the browser's driver, the vault that keeps the answers | [Step 7](../../architecture/steps/07-run-and-observe.md), [the vault](../../reference/configuration.md#the-vault) |
| The measure that gates this proposal | [`benchmarks/ui-flows-auth`](../../../benchmarks/ui-flows-auth/README.md) |

## Problem

1. The exploration passes a login only with the person's account, and only when it is one form with one password or the
   login of the HTTP protocol. It fills every other form with one generic value per HTML field type, so a multi-step
   form or a form with domain rules is not passed.
2. An access refused to a test, a backend, a database or a CI job has no record of its own: the cause stays in a log
   line or in a generic gap, and the map has no `autenticazione` (authentication) node for what protects an API or a
   store.
3. A pressed control whose handler was observed gives no edge from its screen to the handler's symbol that names the
   control.
4. Ambiguous evidence (one password field that no `autocomplete` token marks, two pages of one parametric route) has no
   place where it is resolved against the code.

## Goals

1. No silent access barrier: each one produces a record in one contract and a gap with cause, detected protocol and
   remedy, on every layer (UI, API, service, database, CI).
2. Every signal comes from a protocol standard, an official parser, a server's structured log or the egress proxy.
3. The project's own way first: where the project's tests sign in or start an identity service, Daodan reuses that
   session and environment before it asks the person.
4. Observed presses become `attiva` edges; links to `autenticazione` nodes are inferred or declared, never observed.
5. A model acts only on the gaps the programmatic pass leaves, under a fixed budget, and never raises a grade.
6. No secret, token, session cookie or DSN password is written to the `.daodan` file, the manifest, a report, a log or
   a prompt.
7. The commands task also proposes the preparation and the build a start needs.

## Non-goals

- Passing anti-automation measures: CAPTCHA, SMS or email challenges that cannot be read in the container, hardware
  WebAuthn keys.
- Offensive testing: guessing credentials, bypassing authorisation, registering accounts on arbitrary forms.
- Rules for one project or one library: no word lists, no match on a library's exceptions, no framework selectors.
- A new node species, or a new column in `edges`, `steps` or `commands`.
- Running project code on the host.
- Native drivers for Android, Linux desktop and Windows surfaces: they are only bound to the contract below. macOS and
  iOS are out.

## Proposed contract

### `AuthRecord`

Every adapter, static or dynamic, produces the same record. One pure module on the host, `daodan/core/dynamic/auth_judge.py`,
judges the records; it runs no project code.

| Field | Type | Allowed values |
| --- | --- | --- |
| `layer` | string | `ui`, `api`, `service`, `database`, `ci` |
| `kind` | string | `form`, `http`, `external`, `token`, `mtls`, `dsn`, `db_protocol`, `ci_secret` |
| `protocol` | string or null | `http-basic`, `bearer`, `oauth`, `saml`, `oidc`, `grpc`, `tls-client`, `postgres`, `mysql`, `redis`, `mongodb`, `amqp`, `sasl` |
| `target` | string | URL or route without its query, `host:port`, or the name of a service or database |
| `asks` | list of strings | `password`, `username`, `one-time-code`, `webauthn`, `api-key`, `bearer-token`, `client-cert`, `env-secret` |
| `marked` | boolean | `false` where the signal cannot tell an access from another secret |
| `provenance` | string | `static`, `runtime`, `proxy` |
| `evidence.status` | integer | HTTP or gRPC status |
| `evidence.challenge` | string | the `WWW-Authenticate` value, cut to 80 characters |
| `evidence.code` | string | the protocol's own error code, for example `28P01` |
| `evidence.channel` | string | `postgres_jsonlog`, `mongodb_json`, `protocol_stderr`, `http_header`, `egress_proxy`, `ci_ast`, `openapi`, `dsn_uri` |
| `evidence.header_names`, `evidence.env_vars` | lists of strings | names only |
| `evidence.refused`, `evidence.unanswered` | integers | distinct addresses |
| `evidence.declared_in` | string | `path:line` |

No value of a secret, a token, a query parameter or a DSN password enters a record.

### Signal matrix

| Layer | When | Source | Signal | Never |
| --- | --- | --- | --- | --- |
| Web and webview UI | exploration | the page, through Playwright | document `401` with `WWW-Authenticate`; visible `type=password` and `autocomplete` tokens, judged form by form; a navigation to another origin with `response_type` and `client_id`, or `SAMLRequest` | words on labels, framework selectors |
| Other UI surfaces | exploration | Android autofill hints, AT-SPI, Windows UI Automation | fields normalised to `{password, tokens, form}`; `marked: false` without a token | OCR, screen text |
| API, static | step 6 | OpenAPI `securitySchemes` and `security`, gRPC definitions, read with official parsers | scheme, protocol, header or cookie names | patterns on source files |
| API, runtime | tests and exploration | `401`/`403` with `WWW-Authenticate`, gRPC status 16 and 7, TLS `certificate_required` | record with `layer: api`, refusals counted per address | parsing a client library's exceptions |
| Services and identity providers | step 4, then runtime | the service registry's hosts, crossed with the egress proxy's log | which module asked for which identity host | reading encrypted payloads |
| Databases, queues, storage, static | step 4 | URIs in Compose and configuration, parsed as RFC 3986; `environment` keys of pod services | `userinfo` or standard auth parameters; the password is dropped | word lists on variable names |
| Databases, queues, storage, runtime | tests and exploration | PostgreSQL `jsonlog` (`sql_state_code` class `28`), MongoDB JSON log (codes 13 and 18) | record with `kind: db_protocol` and the standard code | free-text messages |
| CI secrets | step 4 | GitHub's `@actions/expressions` parser, GitLab's variable rules | a reference to the `secrets` context; computed values stay plain notes | patterns on workflow YAML |

Where a server has no structured log (MySQL and MariaDB, Redis, AMQP, Kafka with SASL, PostgreSQL before 15), a minimal
reader of the service's output recognises only the protocol's canonical codes (`SQLSTATE 28*`, `ERROR 1044/1045/1698`,
`NOAUTH`, `WRONGPASS`, `ACCESS_REFUSED`, `SASL_AUTHENTICATION_FAILED`), with the evaluated structured sources written
beside it. With no such code the failure stays the generic gap.

### Gaps

| Gap | Layer | Raised when | Remedy | Asks for a credential |
| --- | --- | --- | --- | --- |
| `login_rejected` | UI | a test credential was entered and the page is still a login | correct the value | yes |
| `api_auth_required` | API | an HTTP or gRPC call is refused for lack of a valid credential | a test token, key or certificate | yes |
| `service_auth_failed` | service | the proxy records a refused identity host, or an external service rejects the authentication | approve the host, then a test credential | yes, after the host |
| `db_auth_failed` | database | a database or broker returns a standard authentication code | test credentials of the service | yes |
| `secret_not_given` | CI | a job uses a secret that the environment does not hold | a test value of the variable | yes |
| `session_not_harvested` | UI | the project's end-to-end tests sign in with a runner that has no session hook | a hook for that runner, or a test credential | optional |
| `access_not_readable` | UI | the surface exposes no readable field | none | no |
| `login_not_tested` | UI and tests | the handler observed on the login control is not among the functions the tests ran | a test of the access path | no |

## Credentials flow

### 1. The project's way

- Tests and exploration share one pod with the Compose and CI services, the chosen variables and the CI steps.
- Where the Playwright configuration declares a setup project with `storageState`, that project runs before the
  exploration. A hook on each browser context saves the storage state and a dump of `sessionStorage` per origin, in a
  file that lives only in the run folder, when a page judged a login stops being one on the same origin.
- Each clean context of the exploration loads the saved state. The page is judged again after every press: a press that
  brings the login back is marked `ended_session` and the session is harvested again, at most three times per run.
- A `403` after sign-in is an insufficient role, not a login wall.

### 2. The person

Variables and web logins are [in the product](#already-in-the-product). The rest is proposed:

- The conversation asks for the other accesses too: one question for each gap above that asks for a credential, with the
  cause from the gap and one input typed by `asks`. As today it asks between two runs, says to use test accounts and keys
  only, and keeps the values in the vault.
- The person can say not to be asked again for this project. These answers, without any value, live in a table
  `credential_answers(scope, name, answer, author, answered_at)` of the [project file](../project-file.md).
- The person is asked for a login only when the session of the project's tests does not pass it. After the login the
  page is judged again, and the result is a saved session or `login_rejected`.
- A remote identity host is first approved through the egress request; the credential request names that host.

## Exploration passes

| Pass | Runs | Produces |
| --- | --- | --- |
| 1, programmatic | always, without a model, under the explorer's limits | observed presses, navigations and handlers; the access records of each page |
| 2, model channel | only when an engine is configured and pass 1 left a gap that can be passed (a form refused by a domain rule, a multi-step flow, an unmarked two-step login) | actions executed under the same recorders, so what they reach is observed |

Pass 2 never starts on a CAPTCHA, an SMS challenge, a hardware key or a denied host.

Input of one turn: `app`, `surface`, `url`, `goal`, `known_routes`, `a11y_tree` (entries with `ref`, `role`, `name` and
state), `recent_steps`, `budget_left`. No raw HTML.

Output of one turn:

| Field | Type | Allowed values |
| --- | --- | --- |
| `action` | string | `fill`, `select`, `press`, `back`, `done`, `give_up` |
| `ref` | string | a `ref` of the current turn's `a11y_tree` |
| `value` | string | for `fill` and `select` |
| `reason` | string | |

Limits: 8 turns per gap, 40 actions per application, 12 000 characters of accessibility tree. The pass stops when two
turns in a row change neither the URL nor the tree, and when masking fails.

## Map and flows

- A press with a handler resolved in the snapshot is an observed `attiva` edge from the screen to the handler's symbol,
  keyed like the screen-to-screen edge by control name and event.
- A screen where a record shows an access has an inferred `attiva` edge to an `autenticazione` node. A service, module
  or database behind a barrier has a `uses` edge to it, declared (OpenAPI, Compose, registry) or inferred (runtime).
- A device that starts or receives by itself is an `attore` (actor), not a `dispositivo` (device).
- An edge kind without a family, read from a file, is the gap `unknown_edge_kind`.
- The flow validation channel receives the observed `attiva` edges with their references, the access records (the
  unmarked ones flagged) and the access gaps. It merges parametric screens, resolves unmarked accesses by citing a
  `path:line`, and composes `ui_ux` flows. The machine refuses a step that cites an unknown edge, a grade raised from
  inferred to observed, and an access classification without a valid citation.
- The commands task asks for `prepares` and `builds` beside `starts` and `tests`. A `prepares` command is attached to
  the build or start it precedes and confirmed with it.

## Security requirements

| Threat | Required control |
| --- | --- |
| The analysed code reads the credentials given to its container | Test accounts and keys only; egress stays closed except for approved hosts |
| A credential or token in a log, a record or the observed controls | Each value is a mask before the container starts; queries and DSN `userinfo` are removed before anything is stored |
| A secret in a prompt | Every text input is masked fail-closed: no masking, no call |
| Session state kept too long | Only in the run folder; deleted when the analysis ends |
| Destructive actions on a real remote service | Host approval, an explicit notice, and the policy of open question 1 |
| Prompt injection from the page's accessibility tree | Only schema-valid JSON with a `ref` of the current turn is executed; no text becomes a shell or page script |

## Alternatives considered

| Alternative | Rejected because |
| --- | --- |
| UI actions only as flow steps, without `attiva` edges | No navigation graph exists until a flow is built |
| A node species for controls | Breaks the closed list of species and fills the map with leaves |
| A ninth pipeline step for the exploration | The two actions of step 7 already pause and resume apart and share one pod |
| Dedicated model tasks to validate UI flows and accesses | Duplicates the existing flow validation channel |
| A `steps.verb` column, or control steps without an edge | Changes the file format; the verb is already the edge's kind |
| A model-driven explorer from the start | Spends tokens on what the programmatic pass reaches for nothing; not repeatable |
| A wire-protocol proxy in the pod for database errors | One binary parser per engine; structured logs and canonical codes suffice |
| Mozilla Fathom's login ruleset | A trained model to maintain; considered only if a measure shows relevant misses |
| Word-list field detectors | Hand-written rules on words |
| Credentials from example `.env` files | Placeholders; naming which key is which needs rules on names |
| Automatic sign-up | Arbitrary forms, confirmation emails, unpredictable writes |
| Asking for credentials in the middle of a run | Variables and storage state are injected at process start |
| Parsing HTTP client exceptions | One rule per library and language |

## Open questions

1. With a credential given by the person for a real remote service: one tab with an explicit warning about real
   presses, or read-only navigation?
2. Is `login_not_tested` a finding of the review or only a gap of the dynamic step?
