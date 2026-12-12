# Show frameworks and tools as technology nodes, and libraries as tiles of their module

- **Status:** Accepted
- **Date:** 2026-11-26

## Context

Only registry entries of kind `service` were nodes: frameworks and libraries appeared as tiles on the module, and tools
not at all. Two modules could not be reached through a framework or tool they share, and a type for a module could only
have come from one of its frameworks. The first graph also had to stay simple on projects with dozens of dependencies.
The owner's choice of 2026-11-26 put libraries under «Tecnologie» too; the rule in force keeps them as tiles, and the
sources state no date for that change.

## Decision

- A module takes no type from its framework. Each framework or tool the stack recognises is one node per project,
  `technology:<id>`: concrete, external, with the type and logo of its registry entry (`visual.build_envelope`,
  `visual.TECHNOLOGY_CATEGORIES`). Each module that declares it has a `uses` edge to it, citing the declaring file.
- Technology nodes sit under one abstract group, «Tecnologie» (`group:technologies`, `visual.TECHNOLOGIES`), which
  opens like any group and does not decide how the first graph is grouped. External services stay in view beside the
  modules that use them.
- Libraries are not nodes. A library of the registry stays in its module's stack as a tile (`app_view.TILES`); a
  package outside the registry is counted on the module. A technology only mentioned is not a node.
- The graph reads technologies from the registry (`daodan/data/service-registry.json`) and names none in code.
- A technology node stays in the map even when no flow uses it.

## Alternatives considered

- Typing a module by its framework: rejected; the type belongs to catalog entries, and a module composed of several
  technologies has no single one.
- Only services as nodes, everything else as tiles: rejected; frameworks and tools shared by modules need a node to be
  reached from all of them.
- A node for every library: rejected; the first graph would grow with every dependency.

## Consequences

- The logo on a module stays as the closed form of its `uses` edges; the module's stack shows frameworks and registry
  libraries.
- The code graph of the App shows modules, «Tecnologie» and external services; entities, features and actors stay in
  the system map and its flows. Where `ui.json` or the exploration gives them, the view also shows devices,
  applications and their screens while `persone` is among the natures in view (`app_view.UI_TOP_KINDS`).

## Evidence

- [`docs/concepts/map-model.md`](../concepts/map-model.md#technologies-as-nodes), «Technologies as nodes»
- [`daodan/core/visual.py`](../../daodan/core/visual.py) (`TECHNOLOGY_CATEGORIES`, `build_envelope`),
  [`daodan/core/app_view.py`](../../daodan/core/app_view.py) (`TILES`)

## Related

- [Recognize the stack only with the pinned stack-analyser fork, first, from the inventory alone](2026-11-27-recognize-the-stack-only-with-the-stack-analyser-fork-from-the-inventory-alone.md)
- [Keep the service registry as Daodan's own data, built from pinned public catalogs and its own additions](2026-12-12-keep-the-service-registry-as-daodans-own-data-built-from-pinned-public-catalogs.md)
