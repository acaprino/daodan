# Keep bundled sources and their links in the analysis

- **Status:** Accepted
- **Date:** 2026-12-21

## Context

Repositories ship JavaScript, CSS and libraries inside directories such as
`vendor/` and `cache/`. Some are maintained by another team, some are modules
from the same organisation. Dropping these files can hide a dependency and break
the graph in both directions.

## Decision

Keep eligible bundled sources in the inventory regardless of authorship.
`daodan/core/tree_scope.py` applies the normal perimeter in
`Perimeter._skips_directory`. A directory called `vendor` or `cache` alone gives
no reason to exclude its contents. Git exclusions, symlink handling and the rules
for installed dependency and build trees still apply.

Keep the `vendored` label where supported. Pass eligible files to the relevant
readers. For stylesheets, `daodan/core/analyzer_strategy.py` supplies the file set
through the CSS adapter's `snapshot_options`. The stylesheet reader in
`daodan/core/indexers/css.py` can follow references into a bundled file and from
that file to another source. Keep a package's identity when linking its code.

## Alternatives considered

- Exclude every directory with a conventional dependency name. The same names also
  contain source that ships with the product.
- Keep a dependency only as a boundary node. This hides references within the supplied code.
- Treat a bundled path as proof of use. An unreferenced file gives no call or runtime evidence.

## Consequences

The inventory and the set of files offered to readers can grow. A package can be
external to the consumer and still participate in the graph. Reading a file proves
neither its author nor its installation, use at runtime or complete advisory coverage.

## Evidence

- [Inventory controls and links through bundled files](../../benchmarks/minimum-product/README.md#dr-d8--links-through-bundled-files)
- [Perimeter and source controls](../../tests/test_findings_perimeter.py)
- [Inventory perimeter](../../daodan/core/tree_scope.py)

## Related

- [Preserve technical module identity across nested builds](2026-12-21-preserve-technical-module-identity-across-nested-builds.md)
- [Bind extension evidence to inventoried files and read every inventoried manifest](2026-12-06-stack-and-manifests.md)
