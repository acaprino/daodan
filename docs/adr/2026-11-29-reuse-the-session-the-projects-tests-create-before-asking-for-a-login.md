# Reuse the session the project's own tests create before asking for a login

- **Status:** Proposed
- **Date:** 2026-11-29

## Context

Tests or services started in the container stop on a missing token, API key, client certificate, database password or CI
secret, and the explorer sees only the login page. The owner asked on 2026-11-29 for access and credentials for every
adapter: the project's way first, then precise gaps, then the person for what the project does not give. The last part is
[in the product](2026-12-24-ask-in-the-conversation-for-what-a-start-needs.md). The first is not.

## Decision

Proposed, not implemented:

- **The project's way, with no human input.** `observe` and `explore` share one pod with the services, the chosen
  variables and the CI steps (migrations, seed users). The session a Playwright `setup` project creates is harvested
  (`storageState` with IndexedDB, plus `sessionStorage`) into a short-lived file of the run, loaded by every clean
  exploration context, and harvested again when a press logs out or the session expires, up to a cap per run.
- **The person only for what is left.** The conversation asks for a login the harvested session does not pass.
- **An answer «do not ask again».** Without any value, it is kept per project in a `.daodan` table beside
  `network_answers`.

## Alternatives considered

- The person tests the interface in the host's browser: rejected by the owner; Daodan explores in the container.

## Consequences

- Open questions for the owner: the policy on remote services with a person's credential (one tab with a warning, or
  read-only navigation); whether `login_not_tested` is a review finding or only a gap.
- The new `.daodan` table changes the DDL, so existing files are refused until regenerated ([Change the `.daodan` format in place, without migrations, and raise its version at each change](2026-12-12-change-the-daodan-format-in-place-without-migrations-and-raise-its-version-at-each-change.md)).

## Evidence

- [`docs/specs/proposed/access-and-credentials.md`](../specs/proposed/access-and-credentials.md), «Credentials flow»,
  «Open questions», «Alternatives considered»
- [`benchmarks/ui-flows-auth/README.md`](../../benchmarks/ui-flows-auth/README.md), rules 4-6

## Related

- [Detect login walls in the exploration from standard signals, without a model or word lists](2026-11-30-detect-login-walls-from-standard-signals-without-a-model.md)
- [Keep each repository's map and its history in one SQLite `.daodan` file, outside the checkout](2026-11-28-keep-each-repositorys-map-and-history-in-one-sqlite-daodan-file.md)
- [Approve every other host in the App, holding the connection, or for one analysis by an explicit command-line flag](2026-12-22-scope-host-decisions-and-waiting-to-one-analysis.md)
- [Keep network answers as a log in the project's `.daodan`, applied only where the person approved them](2026-12-12-keep-network-answers-as-a-log-in-the-daodan-applied-only-where-the-person-approved-them.md)
