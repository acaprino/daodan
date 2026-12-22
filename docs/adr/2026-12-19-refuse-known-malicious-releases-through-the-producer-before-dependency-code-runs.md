# Refuse known malicious releases through the producer, before dependency code runs

- **Status:** Accepted
- **Date:** 2026-12-19

## Context

Kiri's Node preparation installs the packages of a root and then runs their lifecycle scripts in a phase of its own.
That code runs in the container before the dependency check of step 9 gives its verdict. A release that a
malicious-package record names should not get that far, so a preventive decision must precede the install it protects.

The preventive check lived in `daodan/security/`: it received the path of the npm lockfile, parsed it and extracted
the locked releases itself. The owner's rule ([Evolve the dependency check with each technology Daodan
recognizes](2026-12-13-evolve-the-dependency-check-with-each-technology-daodan-recognizes.md)) forbids the security
package to read manifests or lockfiles, and a parser per lock format inside it would not extend to other managers.
The check was also silent when it could not decide: without a local catalog it returned nothing, and a stale npm feed
was used as if it were current.

## Decision

The producer that reads the lock extracts the coordinates; the security package decides on them with a pure function
on the local catalog.

- [`refuse(ecosystem, coordinates, *, edition=None)`](../../daodan/security/preflight.py) takes exact
  `(name, release)` pairs and returns one gap or `None`. It reads no project file, manifest or lockfile, uses no
  network and writes nothing. It compares through the central matcher (`matching.affected`, over
  [`daodan/core/versions.py`](../../daodan/core/versions.py)), the same comparison as the final check. A coordinate
  that is not an exact release (a range, a tag, a URL) is never compared.
- Only a matching `MAL` record refuses, for any OSV range form: explicit versions, `introduced`/`fixed`,
  `last_affected`, `limit`. A matching record is positive evidence whatever the feed's age.

  | Feed of the ecosystem | Matching `MAL` record | Outcome | Gap |
  | --- | --- | --- | --- |
  | `ready` | yes | refuse the root | `malicious_dependency_refused` with the record's link (`advisory`) |
  | stale (`stale` or `error`) | yes | refuse the root | `malicious_dependency_refused` with `reason_code: feed_stale` |
  | `ready` | no | proceed | none |
  | stale | no | proceed (fail-open) | `dependency_check_unavailable`, `feed_stale` |
  | `missing`, or no catalog | — | proceed (fail-open) | `dependency_check_unavailable`, `feed_missing` or `catalog_missing` |
  | `ready` | only an uncomparable one | proceed | `dependency_check_unavailable`, `uncomparable_record` |
  | any | only ordinary advisories | proceed, always | none: the final check reports them |

  An unreadable or incomplete catalog is `dependency_check_unavailable` with `catalog_unreadable`, and coordinates
  that name no exact release, when nothing else is refused, with `not_a_release`. Without a match the check never
  reports a release as verified.
- The Node preparation is the producer. For each npm root with an effective lock (`npm_lock.effective_locks`), before
  the install and the rebuild are planned, [`npm_refusal`](../../daodan/core/preparation/node.py) reads the lock and
  passes the releases that `npm_lock.locked(packages, rel, public_only=True)` keeps: entries under `node_modules`
  resolved from the public npm registry, with a name and a version. A refusal removes the root from its own install
  and lifecycle commands, scoped restores included; every other gap keeps the root planned. A lock that cannot be
  read is `dependency_check_unavailable` with `lock_unreadable`; a lock without a `packages` table (npm lockfile v1)
  with `lock_format_unsupported`.
- The gaps go into the preparation's gaps with the lock (`file`) and the root (`path`), and from there to the final
  check, which counts both kinds as gaps that limit coverage (`coverage.INVENTORY_GAPS`).

## Alternatives considered

- Keep the lock parser in `daodan/security/`: it breaks the owner's rule and needs one parser per lock format there.
- Stop the install when the catalog is missing or stale: every analysis without a fresh catalog would lose its
  packages, while the container already confines the code that runs; the gap says the install was not checked.
- Refuse on an ordinary vulnerability: a vulnerable release is not hostile at install time, and the final check
  reports it.
- Refuse on a declared range or a moving tag: a possible overlap is not a selected release.

## Consequences

- Only npm roots are protected. pnpm, Yarn and Bun roots, Python environments and Rust build scripts install without
  the preventive check until their producer extracts exact releases and calls `refuse`; that work is in the
  [engine analysis](../plans/analisi-motore-sca.md).
- Lock entries from a private registry, from Git or without a `resolved` URL are not compared and leave no gap of
  their own; the final check still sees the lock.
- Without a local catalog every npm root whose lock has a public release carries a `catalog_missing` gap, and the
  final check's verdict is unavailable until a catalog is installed.
- A refused member of a legacy Lerna monorepo (Lerna before 7, no workspaces) is still installed when another member
  makes the root run `lerna bootstrap`, which installs every package, and with `hoist` the root's rebuild can
  run its scripts.
  Removing the member from the bootstrap, or the bootstrap itself, is not done yet.
- When the feed is stale and a `MAL` record is also uncomparable, the gap names `feed_stale`.
- The effect in Kiri, that a refused root leaves no trace of its install scripts, is not yet proved by a test with a
  real container.

## Evidence

- [Decision table and guard tests](../../tests/test_security.py) (`test_refuse_stops_only_a_matching_malware_record_and_is_never_silent_without_a_check`,
  `test_refusal_reports_uncomparable_malware_records_but_keeps_checking_other_packages`,
  `test_the_dependency_check_reads_no_lockfile`, `test_npm_refusal_excludes_only_affected_public_roots_before_install_and_rebuild`,
  `test_npm_refusal_uses_the_effective_lock_and_keeps_unverifiable_roots`)
- [Before an npm restore](../architecture/services/security.md#before-an-npm-restore)
- [Test plan of the preventive check](../plans/analisi-motore-sca/12-test-superfici-adr.md) (§12.9)

## Related

- [Run independent checks within the selected analysis steps](2026-12-22-run-independent-checks-within-the-selected-analysis-steps.md)
- [Evolve the dependency check with each technology Daodan recognizes](2026-12-13-evolve-the-dependency-check-with-each-technology-daodan-recognizes.md)
- [Check dependencies against one verified local edition](2026-12-13-check-dependencies-against-one-verified-local-edition.md)
- [Install Node packages without their lifecycle scripts, then run the scripts in a phase of their own](2026-11-28-install-node-packages-without-lifecycle-scripts-then-rebuild.md)
