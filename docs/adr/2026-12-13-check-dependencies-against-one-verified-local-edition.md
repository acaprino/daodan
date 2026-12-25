# Check dependencies against one verified local edition

- **Status:** Accepted
- **Date:** 2026-12-13

## Context

A project can contain several versions of a dependency across workspaces, build targets and platforms.
An indexer can identify a package that a manifest omits. A registry tag can move after installation.
Source data changes independently of a project, sometimes during a transfer. A missing catalog row can
turn a genuine warning into a clean result if the reader trusts only a timestamp.

## Decision

The scanner joins the recorded evidence to a single local SQLite read transaction. The same check serves
the analysis, the App, the CLI and MCP. Only the pipeline writes the report for the pass.

- `daodan/security/inventory.py` preserves declarations, resolutions, locks, installations and referenced
  packages with their sites. `engine_pass.indexed_dependencies` checks the snapshot binding, producer
  and model options. An ambiguous reference cannot establish a package version.
- A public advisory is matched only where the recorded origin can be the public registry. Step 4 records the origins,
  and the inventory keeps a package from [another source](../architecture/services/security.md#packages-from-another-source)
  with its cause. The same coordinate from two origins is two components.
- `daodan/core/versions.py` owns comparisons. A declaration can yield a possible match. A release
  selected by a tool or identified by the index can yield a finding. A registry tag has a separate target
  and observation time. Kiri resolves named runtimes and checks their constraints before a restore.
- `catalog.edition` checks SQLite and source counts on first use and after the database or transaction
  files change. An invalid edition makes a scan unavailable. Partial evidence, missing sources and stale
  sources remain visible even when the scanner can check other packages.
- `distribution.publish` signs a manifest that commits to compressed feed digests. The publisher keeps
  current and previous content addresses. `distribution.sync` checks the pinned key, timestamps, digests
  and counts before committing a complete transfer. A failed transfer preserves the last usable replica.
- Only the independent updater or subscriber performs catalog HTTP requests. Project evidence stays local.
  The loopback publisher may check time-limited bearer grants. An external proxy owns remote TLS.

## Alternatives considered

- A registry query for every package during a scan would disclose the inventory and prevent offline checks.
- A single mutable feed path can serve a different generation between reading the index and the last download.
- [Offline OSV-Scanner with a generated inventory](../../benchmarks/minimum-product/README.md#dr-d17--offline-comparison)
  would add another database format and version matcher while leaving origin checks to Daodan.
- Recording a moving tag as installed would attribute a registry change to an unchanged deployment.

## Consequences

The first read of a changed edition costs a database check. These checks detect structural damage and
missing rows. They do not authenticate a local database against deliberate changes by its owner.
The publisher can hold two generations of changed feeds. A subscriber that falls further behind can
restart once with a newly authenticated index. Updating a catalog leaves project evidence unchanged.
A release match establishes neither execution nor exploitation.

## Evidence

- [Catalog operations and limits](../architecture/services/security.md)
- [Inventory, integrity, replication and recovery tests](../../tests/test_security.py)
- [Version comparisons against npm](../../tests/test_versions.py)
- [Kiri restore and tag tests](../../tests/test_codebase_map_container_runner.py)

## Related

- [Collect dependencies during module discovery and indexing](2026-12-13-collect-dependencies-during-module-discovery-and-indexing.md)
- [Run independent checks within the selected analysis steps](2026-12-22-run-independent-checks-within-the-selected-analysis-steps.md)
- [Evolve the dependency check with each technology Daodan recognizes](2026-12-13-evolve-the-dependency-check-with-each-technology-daodan-recognizes.md)
