# Detect login walls in the exploration from standard signals, without a model or word lists

- **Status:** Accepted
- **Date:** 2026-11-30

## Context

A page behind a login used to pass in silence: the exploration pressed what it could reach and never said that
what only a signed-in user sees was missing. The owner asked on 2026-11-29 that it be said. The recogniser runs on
every project, so it cannot depend on a framework, a library or the words a page shows.

## Decision

`daodan/core/dynamic/login_wall.cjs` runs in the container on the page Playwright holds. `observe(page, origin)` listens
while the page loads, its `read()` gives the evidence, and `judge(evidence)` is a pure function that returns the
page's `login` record or null. The evidence is only what a standard names:

- HTTP (RFC 9110): a document that answered 401, with its `WWW-Authenticate`, and the addresses that answered 401 or 403
  or did not answer.
- HTML: the visible fields `type=password` and the `autocomplete` tokens `current-password`, `new-password`,
  `one-time-code`, `webauthn` and `username`, judged form by form in every visible frame.
- OAuth 2.0 (`response_type` with `client_id`) and SAML (`SAMLRequest`) on a navigation to another origin.

The record is `login` (`kind` `form`, `http` or `external`, `asks`, `marked`). `marked` is false where one password
field alone cannot be told from another secret. `explore.cjs` counts the pages, redirected routes and controls in the
gap `login_not_passed`. A route that redirects is not pressed: the explorer visits its landing page once. No credential is
given.

## Alternatives considered

- Mozilla Fathom with its login ruleset: a trained model to maintain. Evaluated, and reconsidered only if a measure on
  real projects shows false negatives on pages with no standard attribute.
- OWASP ZAP authentication detection: a proxy in Java.
- `@buttercup/locust` and `credential-field-detector`: lists of words on labels and names.

## Consequences

- Measured on 2026-11-30: 114 of 114 tests passed on Modal. On `memos` in a real container, `/auth` was `marked` (one of
  one real login, no false negative) and the one-password sign-up was the declared uncertain case. On
  `spring-petclinic`, eight pages with forms gave no false positive.
- Declared limits: a sign-in and a sign-up shown together outside any `form` read as one form that sets a password; a
  provider reached through a popup with no standard parameter (Firebase's handler) is not seen.
- Passing the wall with the person's login is another decision ([Ask in the conversation for what a start needs, and give the answer to no model](2026-12-24-ask-in-the-conversation-for-what-a-start-needs.md)). A session from the project's tests and
  the recognition of other barriers are separate proposals ([Reuse the session the project's own tests create before asking for a login](2026-11-29-reuse-the-session-the-projects-tests-create-before-asking-for-a-login.md), [Recognise access barriers only from protocol signals, official parsers and servers' structured logs](2026-12-09-recognize-access-barriers-from-protocol-signals-and-structured-logs.md), [Explore programmatically first, and let a model act only on the gaps through a closed-schema channel](2026-12-09-explore-programmatically-first-and-let-a-model-act-only-on-the-gaps.md)).

## Evidence

- [`daodan/core/dynamic/login_wall.cjs`](../../daodan/core/dynamic/login_wall.cjs) header
- [`tests/login_wall.test.cjs`](../../tests/login_wall.test.cjs),
  [`tests/test_codebase_map_dynamic_explore.py`](../../tests/test_codebase_map_dynamic_explore.py)
- `docs/plans/refactoring.md` (removed from the tree; `git show d83d58e78:docs/plans/refactoring.md`), the login-wall
  step, «Esito (30 novembre 2026)»
- [Access and credentials](../specs/proposed/access-and-credentials.md)
- [AI touchpoints](../architecture/services/ai-touchpoints.md), «Inventory»

## Related

- [Ask in the conversation for what a start needs, and give the answer to no model](2026-12-24-ask-in-the-conversation-for-what-a-start-needs.md)
- [Reuse the session the project's own tests create before asking for a login](2026-11-29-reuse-the-session-the-projects-tests-create-before-asking-for-a-login.md)
- [Recognise access barriers only from protocol signals, official parsers and servers' structured logs](2026-12-09-recognize-access-barriers-from-protocol-signals-and-structured-logs.md)
- [Explore programmatically first, and let a model act only on the gaps through a closed-schema channel](2026-12-09-explore-programmatically-first-and-let-a-model-act-only-on-the-gaps.md)
