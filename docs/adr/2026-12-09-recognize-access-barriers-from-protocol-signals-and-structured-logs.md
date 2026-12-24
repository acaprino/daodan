# Recognise access barriers only from protocol signals, official parsers and servers' structured logs

- **Status:** Proposed
- **Date:** 2026-12-09

## Context

When tests or a backend in the container fail for a missing Bearer token, API key, mTLS certificate, database
credential or CI secret, the cause stays in raw log lines or a generic note. Only web pages have a recogniser today
(`daodan/core/dynamic/login_wall.cjs`, the gap `login_not_passed`). Recognition must follow the official-tool rule:
no word lists, no rule per library or framework.

## Decision

Proposed, not implemented:

- Every adapter, static or dynamic, writes the same record (`AuthRecord`: layer, kind, protocol, target, what it asks,
  `marked`, provenance, evidence), judged by one pure host-side module (`daodan/core/dynamic/auth_judge.py`, new) that
  never runs project code. Secret values, tokens and query parameters never enter it; where a signal cannot tell an
  access from another secret, `marked` stays false.
- Signals come only from standards and official parsers: HTTP `401`/`403` with `WWW-Authenticate` and gRPC codes `16`
  and `7` at runtime; OpenAPI `securitySchemes` and gRPC metadata statically; RFC 3986 parsing of DSNs; CI secrets from
  GitHub's `@actions/expressions` parser; identity hosts from the `egress` proxy's log crossed with the service
  registry; HTML, ARIA and platform accessibility attributes for forms.
- Database authentication failures come from the servers' native structured logs in the pod: PostgreSQL 15+
  `jsonlog` (SQLSTATE class `28`) and MongoDB 4.4+ JSON logs (codes 13, 18). Where a server has no JSON output (MySQL,
  MariaDB, Redis, AMQP, Kafka SASL, PostgreSQL before 15), a minimal reader matches only the canonical protocol codes,
  with the evaluated structured sources written beside it; without a code the failure stays a generic gap.
- New gap kinds (`api_auth_required`, `service_auth_failed`, `db_auth_failed`, `secret_not_given`, ...) enter only
  when `benchmarks/ui-flows-auth` finds the cause expected and missing in at least two access projects.

## Alternatives considered

- An L4 wire-protocol proxy on the pod's loopback: rejected; one binary protocol parser per database, rewritten
  endpoints and TLS risks, while two major servers already log JSON.
- Parsing exceptions of HTTP client libraries (`requests`, `httpx`, `axios`): rejected; one rule per library per
  language.
- Mozilla Fathom: rejected for now; a trained model to maintain, reconsidered only if a measurement shows relevant false
  negatives with standard attributes.
- OWASP ZAP authentication detection: rejected as a dependency; a heavy Java proxy for this purpose.
- `@buttercup/locust`, `credential-field-detector`: rejected; word lists on labels and names.

## Consequences

- The measurement's rule today admits only `secret_not_given`; database and API recognisers wait for a measurement that
  asks for them.
- A database without a canonical code in its output stays `service_unavailable` or `tests_not_started`.

## Evidence

- [`docs/specs/proposed/access-and-credentials.md`](../specs/proposed/access-and-credentials.md), «Proposed contract»,
  «Alternatives considered»
- [`benchmarks/ui-flows-auth/README.md`](../../benchmarks/ui-flows-auth/README.md), rule 5

## Related

- [Detect login walls in the exploration from standard signals, without a model or word lists](2026-11-30-detect-login-walls-from-standard-signals-without-a-model.md)
- [Leave no project file out for its name; mask secrets with Secretlint, and environment values by one name rule](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md)
- [Use Daodan's own egress proxy, and fetch for clients that open no tunnel](2026-12-24-use-daodans-own-egress-proxy-and-fetch-for-clients-that-open-no-tunnel.md)
