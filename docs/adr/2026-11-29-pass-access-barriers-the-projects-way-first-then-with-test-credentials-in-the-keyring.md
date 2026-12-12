# Pass access barriers the project's way first, then with test credentials kept in the system keyring

- **Status:** Proposed
- **Date:** 2026-11-29

## Context

On real projects the explorer sees only the login page, and tests or services started in the container stop on a
missing token, API key, client certificate, database password or CI secret. The rule in force allows only data and test
credentials that the project's CI already prepares; a page that shows an access is the gap `login_not_passed`
(`daodan/core/dynamic/login_wall.cjs`). The owner asked on 2026-11-29 for access and credentials for every adapter: the
project's way first, then precise gaps, then a window in the App for what the project does not give.

## Decision

Proposed, not implemented:

- **Priority 1, the project's way, with no human input.** `observe` and `explore` share one pod with the services, the
  chosen variables and the CI steps (migrations, seed users). The session a Playwright `setup` project creates is
  harvested (`storageState` with IndexedDB, plus `sessionStorage`) into a short-lived file of the run, loaded by every
  clean exploration context, and harvested again when a press logs out or the session expires, up to a cap per run.
- **Priority 2, the person, only for remaining gaps.** At the end of `observe` or `explore`, never mid-run, the action
  goes to `awaiting_credential` with the names and causes of the missing accesses; the App shows a window that asks for
  test values only. On MCP and the command line, where nobody answers, the request stays a gap.
- **Values live only in the system keyring**, keyed by repository and name, like the engine key; never in the
  `.daodan`, the manifest, logs, reports or prompts. Each value joins `secret_mask`'s masks before the container starts.
  Only the answer «do not ask again», without any value, is kept per project in a `.daodan` table beside
  `network_answers`.
- Values are injected only into the container of the module that is run again; UI credentials replace the generic form
  filling only in the fields the access names, and a page that stays a login is `login_rejected`.

## Alternatives considered

- The person tests the interface in the host's browser: rejected by the owner; Daodan explores in the container.
- Registering a new account automatically: rejected; arbitrary forms, confirmation emails and side effects in the app's
  database.
- Credentials read from sample `.env` files: rejected; they are placeholders, and telling user from password needs rules
  on names.
- Pausing mid-run to ask, like the network popup: rejected; variables and session state must exist before the process
  starts, and re-running the stopped module is cheaper.

## Consequences

- Open questions for the owner: the policy on remote services with a person's credential (one tab with a warning, or
  read-only navigation); formally changing the credentials rule of the architecture; how long the keyring keeps values;
  whether `login_not_tested` is a review finding or only a gap.
- The new `.daodan` table changes the DDL, so existing files are refused until regenerated ([Change the `.daodan` format in place, without migrations, and raise its version at each change](2026-12-12-change-the-daodan-format-in-place-without-migrations-and-raise-its-version-at-each-change.md)).
- Whatever the person enters reaches the project's code in the container: the window states «test accounts and keys
  only».

## Evidence

- [`docs/specs/proposed/access-and-credentials.md`](../specs/proposed/access-and-credentials.md), «Credentials flow»,
  «Open questions», «Alternatives considered»
- [`benchmarks/ui-flows-auth/README.md`](../../benchmarks/ui-flows-auth/README.md), rules 4-6

## Related

- [Detect login walls in the exploration from standard signals, without a model or word lists](2026-11-30-detect-login-walls-from-standard-signals-without-a-model.md)
- [Leave no project file out for its name; mask secrets with Secretlint, and environment values by one name rule](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md)
- [Keep each repository's map and its history in one SQLite `.daodan` file, outside the checkout](2026-11-28-keep-each-repositorys-map-and-history-in-one-sqlite-daodan-file.md)
- [Change the `.daodan` format in place, without migrations, and raise its version at each change](2026-12-12-change-the-daodan-format-in-place-without-migrations-and-raise-its-version-at-each-change.md)
- [Approve every other host in the App, holding the connection, or for one analysis by an explicit command-line flag](2026-12-12-approve-other-hosts-in-the-app-holding-the-connection-or-for-one-analysis-by-a-flag.md)
- [Keep network answers as a log in the project's `.daodan`, applied only where the person approved them](2026-12-12-keep-network-answers-as-a-log-in-the-daodan-applied-only-where-the-person-approved-them.md)
