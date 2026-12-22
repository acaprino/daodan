# Step 09 · `check_dependencies` — Dependency security

[← Assemble graph](08-assemble-graph.md) · [L3 · Pipeline 9 of 9](../../README.md#l3--architecture) · [Specifications →](../../specs/README.md)

> **Pipeline position** Last selected step of a full or discovery-only analysis  
> **Guide** [How Daodan works](../../overview/how-daodan-works.md#step-9-of-9--check_dependencies--dependency-security) · [Architecture](../README.md)

## Responsibility

Compare the releases collected across the project with a single local catalog edition. A package can be affected
even if no test imports it. The check runs on the host without starting the project, querying a registry,
rebuilding a graph or depending on HTTP routes.

**Example.** You analyse the shop with its tests turned off. Its npm lockfile holds `widget` 2.1.0, and an advisory
names that release. The report has the alert all the same, because this step compares the versions that earlier steps
wrote down and starts nothing.

## Contract

| Property | Behavior |
|---|---|
| Owner | [`CheckDependencies.run`](../../../daodan/core/pipeline/__init__.py) calls [`scan.run`](../../../daodan/security/scan.py) |
| Inputs | The snapshot, step 4's pre-map and module technologies, current distributions and external package references from step 5 and the local catalog |
| Outputs | `security.json` beside the manifest and a summary on the step's journal event |
| Full run | After step 8, including when step 7 was skipped or failed and the graph is static |
| Discovery only | After steps 3, 4 and 6. A subsequent full pass replaces the report using the evidence then available. |
| Explicit range | `start` and `stop` bound the selected steps. `start="check_dependencies"` runs only this check. |
| Freshness | Each selected check reads the current catalog even if the build model came from the cache |
| Failure | The security outcome is independent of graph completeness. An unexpected check failure leaves the graph usable. |

## Evidence

Use the [current inventory and run provenance](../../adr/2026-12-22-retry-observation-failures-caused-by-the-environment.md#what-survives-a-retry).
A suggested package, a successful command or text printed by the application cannot establish
an installed package version.

1. Validate the pre-map binding and the module technology record against the snapshot.
   Keep declarations from bundled libraries even when the path carries a `vendored` label.
   A declaration establishes the request at that site. Installation and execution need independent evidence.
2. Read Python environments and external package coordinates from the snapshot-bound edge store. Check each
   producer and its model options. An obsolete or unreadable index leaves a gap. A partial index can still
   supply usable distributions and references. Keep distinct declarations by site, marker, group and target.
3. Group equivalent selections by ecosystem, normalized name, release identity and origin. Keep their distinct
   evidence sites. A package the recorded origins do not give to the public registry stays in the inventory as
   `unsupported_source` and [gets no public advisory](../services/security.md#packages-from-another-source). A declared range alone can give a possible match. An npm tag observed in Kiri can have a
   different target from the installed copy. Registry-only findings stay with that tag.
4. Read [one verified edition](../../adr/2026-12-13-check-dependencies-against-one-verified-local-edition.md)
   and replace the report atomically. The plan stores gaps, counts, the oldest available feed check and up to
   five alerts. The report retains all matches, unresolved requests, tag targets, source states and gap sites.
   The App can recheck the active snapshot without replacing this report. `components` includes the
   evidence for unchecked ecosystems. The plan stores the [coverage counts](../services/security.md#what-the-inventory-covers)
   while the full inventory stays in the report. An absent catalog still permits inventory of a current snapshot.

`ready` means the check completed for the supported evidence. It can contain findings. `partial` means
coverage has gaps. `unavailable` means the check could not establish a result. An absent catalog replaces
any previous findings with that state. A failed write is reported in the journal and can leave an older
file on disk. A matching advisory establishes neither execution nor exploitation.

**Example.** A small project has only npm packages, all in one npm lockfile, and you refreshed the catalog today. One
advisory names its `widget` 2.1.0. The state is `ready` and there is one finding. `ready` says that the check is
complete, not that all is well.

## Handoffs

- [Module discovery](04-find-modules.md) owns the build model and Node observations. [Call resolution](05-link-calls.md)
  owns the index. If [assembly](08-assemble-graph.md) fails, the selected check still runs before the
  runner returns or raises the assembly error. An interruption or explicit stop at step 8 ends the pass there.
- [Catalog operations](../services/security.md) explains the preventive npm check, coverage by ecosystem,
  updating the catalog and watching a saved snapshot. A watcher can detect a new advisory without rerunning Kiri.
- [Pipeline decision](../../adr/2026-12-22-run-independent-checks-within-the-selected-analysis-steps.md) and
  [tests](../../../tests/test_security.py).

---

[Reading guide](../../README.md#l3--architecture) · [Which contracts define the results? →](../../specs/README.md)
