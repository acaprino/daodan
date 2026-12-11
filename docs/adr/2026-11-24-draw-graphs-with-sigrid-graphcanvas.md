# Draw and navigate graphs with Sigrid's GraphCanvas

- **Status:** Accepted, partially superseded by [Keep node positions across open, close and filter with ELK's
  interactive layout](2026-12-01-keep-node-positions-with-elks-interactive-layout.md)
- **Date:** 2026-11-24

## Context

The explorer drew with React Flow directly and composed Radix Primitives, Lucide, react-resizable-panels and its own
CSS ([Build the codebase explorer as an original read-only viewer on React Flow and ELK](2026-11-07-codebase-explorer.md)). On 2026-11-23 the owner ruled that every app of the suite has one look: only the components of Sigrid, the
suite's design system, inside the Imago shell, with no component, class or stylesheet of the app's own; what is missing
is added to Sigrid or Imago (`AGENTS.md`, «Un solo aspetto per tutta la suite»). Sigrid offers `GraphCanvas`
(`@acaprino/sigrid/graph`), built on React Flow.

## Decision

- The analysis App (`viewer/app`) and the explorer (`viewer/src`) draw and navigate graphs with `GraphCanvas` of
  `@acaprino/sigrid/graph` (`viewer/app/graph-screen.tsx`, `viewer/src/explorer.tsx`); nodes are Sigrid components.
  React Flow reaches the viewer only through Sigrid: `viewer/package.json` does not depend on it.
- In the explorer, ELK keeps computing node positions and edge routes in a Web Worker, also for groups opened in place
  (`viewer/src/layout.worker.ts`, `viewer/src/layoutClient.ts`). In the App, `GraphCanvas` lays the graph out itself.
- What `GraphCanvas` lacks for a function is requested from Sigrid, generic for every app; Daodan does not draw it.

## Alternatives considered

- Keep React Flow directly, with Radix, Lucide, react-resizable-panels and own CSS: rejected by the owner's rule of
  2026-11-23.

## Consequences

- Radix, Lucide, react-resizable-panels and the own stylesheets left the viewer; Verify runs `sigrid-check` (rule
  `own-class`) and `imago-check` on it. The React Flow version follows Sigrid's pin.
- On 2026-12-01 the App moved to the explorer's ELK worker, with incremental layout, so one layout serves both pages
  (`viewer/src/useLayout.ts`, [Keep node positions across open, close and filter with ELK's interactive
  layout](2026-12-01-keep-node-positions-with-elks-interactive-layout.md)); this replaces the App's layout by
  `GraphCanvas`.
- The canvas draws only the nodes in view. Measured on the explorer page on 2026-12-02 with 80,001 entities in the
  envelope: where ELK finishes within its 5,000 ms budget, the first usable drawing takes 1.17-1.30 s and selection p95
  stays at 45-53 ms; on dense views (300-731 nodes, 3,643-4,134 edges) ELK `layered` exceeds the budget on 2 vCPU, the
  worker is terminated and the page offers a recoverable state. The bottleneck is ELK on dense graphs, not the service
  or Sigrid.

## Evidence

- [benchmarks/codebase-explorer](../../benchmarks/codebase-explorer/README.md), section «Pagina con 80.000 nodi in
  archivio» (2026-12-02).

## Related

- [Build the codebase explorer as an original read-only viewer on React Flow and ELK](2026-11-07-codebase-explorer.md) (partially superseded by this decision)
- [Keep node positions across open, close and filter with ELK's interactive layout](2026-12-01-keep-node-positions-with-elks-interactive-layout.md) (partially supersedes this decision)
