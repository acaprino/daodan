# Evolve the dependency check with each technology Daodan recognizes

- **Status:** Accepted
- **Date:** 2026-12-13

## Context

The dependency check of step 9 compares components with a local advisory catalog. Its coverage can only be as wide
as the inventory the earlier steps record. Adding a reader, a manifest parser or a resolver inside `daodan/security/`
would duplicate the analyzers that own those facts, run a second interpretation of the same files and drift from
the versions Kiri actually installed. A new technology added without a look at its security coverage leaves its
dependencies silently outside the check.

## Decision

The dependency check is a consumer of the inventory recorded by the earlier steps and of the local catalog.

- It never scans the repository, reads manifests or lockfiles, installs packages, resolves versions again, runs a
  build tool or starts the project. Declarations and locks come from steps 3–4, restored and installed releases from
  Kiri's preparation, package references from the step 5 indexes and observed use from step 7.
  [`scan.run`](../../daodan/security/scan.py) reads only the snapshot-bound records
  (`premap.load_record`, `technologies.recorded`, `engine_pass.indexed_dependencies`).
- Versions are compared only through [`daodan/core/versions.py`](../../daodan/core/versions.py), the engine shared
  with installation, preparation and discovery.
- Introducing or extending a language, framework, package manager, build tool, runtime, SCIP indexer, dynamic
  observer, external program, native library, operating system or distribution format records its security
  coverage as a completion criterion: which dependencies become identifiable, which inventory fields and evidence
  it adds, whether [the ecosystem registry](../../daodan/core/ecosystems.py) already has the identity, whether
  `versions.py` supports the version scheme, which advisory source covers it and under which licence, and which
  catalog adapter, tests, App views and documents change. An ecosystem already covered is reused without changing
  step 9. Missing support stays visible as `unsupported_ecosystem` and gets a row in the
  [coverage plan](../plans/copertura-dipendenze.md). The rule is written in [`AGENTS.md`](../../AGENTS.md).

## Alternatives considered

- Let step 9 read lockfiles or call package managers for ecosystems the analyzers do not cover yet: a second reader
  per format, versions that can differ from what Kiri installed, and package managers run outside the preparation.
- Run an external all-in-one scanner over the repository in step 9: it would rediscover the inventory with its own
  rules and hide which Daodan step owns each fact.

## Consequences

The coverage of the check grows only with the analyzers. A technology Daodan cannot yet read shows its components
as unsupported or not at all, and the gap names the missing reader. The preventive check before an npm restore
follows the same split: the Node preparation reads the lock and passes exact releases to
[`refuse`](../../daodan/security/preflight.py), which reads no file
([Refuse known malicious releases through the producer, before dependency code runs](2026-12-19-refuse-known-malicious-releases-through-the-producer-before-dependency-code-runs.md)).

## Evidence

- [Dependency security analysis and extension plan](../plans/analisi-motore-sca.md)
- [Coverage plan](../plans/copertura-dipendenze.md)

## Related

- [Run independent checks within the selected analysis steps](2026-12-22-run-independent-checks-within-the-selected-analysis-steps.md)
- [Collect dependencies during module discovery and indexing](2026-12-13-collect-dependencies-during-module-discovery-and-indexing.md)
- [Check dependencies against one verified local edition](2026-12-13-check-dependencies-against-one-verified-local-edition.md)
- [Separate component identity from advisory coverage](2026-12-13-separate-component-identity-from-advisory-coverage.md)
- [Refuse known malicious releases through the producer, before dependency code runs](2026-12-19-refuse-known-malicious-releases-through-the-producer-before-dependency-code-runs.md)
