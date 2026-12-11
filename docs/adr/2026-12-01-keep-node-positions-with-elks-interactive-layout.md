# Keep node positions across open, close and filter with ELK's interactive layout

- **Status:** Accepted
- **Date:** 2026-12-01

## Context

Opening, closing or filtering must update the drawing that is there, moving the nodes that stay no more than needed
(Dogrusoz et al., 2018, cited in the spec). The explorer laid out with ELK in a worker but redrew from scratch at every
opening; the App let `GraphCanvas` lay out with dagre, which also redrew from scratch. Writing a placement rule by hand
would contradict the official-tool rule, and asking Sigrid for an incremental layout would add a generic component
only if ELK could not do it.

## Decision

- One layout serves both pages: ELK in the explorer's Web Worker (`viewer/src/layout.worker.ts`,
  `viewer/src/layoutClient.ts`, `viewer/src/useLayout.ts`), which the App uses too (`viewer/app/graph-screen.tsx`).
- The layout is incremental with ELK's own options: `elkGraphOf` (`viewer/src/elkGraph.ts`) gives the nodes that stay
  their previous `elk.position`, turns on the `INTERACTIVE` cycle breaking and layering of `layered` and its
  semi-interactive crossing minimisation, and turns component repacking off during an update.
- No placement rule of Daodan's own. Had ELK not met the criterion, the incremental layout would have been a generic
  request to Sigrid's `GraphCanvas`.

## Alternatives considered

- Redrawing from scratch at every change (explorer before, dagre inside `GraphCanvas` in the App): rejected; the nodes
  that stay jump.
- A hand-written placement rule: rejected by the official-tool rule.
- An incremental layout in Sigrid: not needed; ELK met the criterion.

## Consequences

- Measured with real ELK in `viewer/test/elkGraph.test.ts`: 0 px for an edge on the border, at most 6 px across the
  hierarchy with an exact return on closing, and a measured rigid shift without overlaps when room is needed.
- On dense views (300-731 nodes, about 3,600-4,100 edges) ELK `layered` exceeds its 5,000 ms budget on 2 vCPU; the
  worker is stopped and the page offers a recoverable state ([Draw and navigate graphs with Sigrid's GraphCanvas](2026-11-24-draw-graphs-with-sigrid-graphcanvas.md)).

## Evidence

- [`benchmarks/codebase-explorer/README.md`](../../benchmarks/codebase-explorer/README.md), «Pagina con 80.000 nodi in
  archivio» (2026-12-02)
- [`docs/concepts/map-model.md`](../concepts/map-model.md#depth-opening-and-closing), «Depth: opening and closing»

## Related

- [Draw and navigate graphs with Sigrid's GraphCanvas](2026-11-24-draw-graphs-with-sigrid-graphcanvas.md) (partially superseded by this decision)
