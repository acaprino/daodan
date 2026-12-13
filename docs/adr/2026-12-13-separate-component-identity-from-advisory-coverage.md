# Separate component identity from advisory coverage

- **Status:** Accepted
- **Date:** 2026-12-13

## Context

A build can identify a native library even when no trusted feed covers its port or revision.
An APT request can name an executable without determining its installed version.
Counting advisory lookups alone conceals both cases.

## Decision

[The ecosystem registry](../../daodan/core/ecosystems.py) associates package manager aliases with a
namespace and a category. Each namespace can independently enable an advisory archive. Enabling one
requires an appropriate version comparator and a reviewed source. An unknown namespace keeps its name.

[The inventory](../../daodan/security/inventory.py) groups selected releases and outstanding requests
separately. Evidence belongs to the sites that supplied it. The dependency check records one coverage
state per component and counts advisory matches independently. When the catalog is absent the inventory
remains available for a current snapshot. The App, MCP and CLI share the result.

## Alternatives considered

- Dropping uncheckable packages hides dependencies and inflates apparent coverage.
- Matching on names across namespaces confuses an executable, a binding and an unrelated package.
- Applying SemVer to distribution versions loses epochs, vendor patches and port revisions.

## Consequences

The report grows with the number of components and evidence sites. The plan carries only the counts
and its existing bounded alert preview. Missing readers remain separate gaps because they may hide an
unknown number of components. A positive match from stale data stays visible with incomplete coverage.

## Evidence

- [Component, source freshness and inventory tests](../../tests/test_security.py)
- [App inventory tests](../../viewer/test/app-security.test.ts)
- [Coverage semantics](../architecture/services/security.md#what-the-inventory-covers)
- [Verified local edition](2026-12-13-check-dependencies-against-one-verified-local-edition.md)

## Related

- [Evolve the dependency check with each technology Daodan recognizes](2026-12-13-evolve-the-dependency-check-with-each-technology-daodan-recognizes.md)
