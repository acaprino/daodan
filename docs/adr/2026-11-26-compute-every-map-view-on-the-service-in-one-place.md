# Compute every map view on the service, in one place

- **Status:** Accepted
- **Date:** 2026-11-26

## Context

The map has no node limit: 2 or 80,000. The explorer loaded the whole envelope and computed its projection in the page,
while the App asked the service for a graph and filtered it again in the page. Opening, closing and filtering applied
one after another by different parts give inconsistent views (CMGV, cited in the spec), and a page that receives the
whole graph does not scale.

## Decision

- One function computes a view: `app_view.view` applies open groups, the nature filter (`natures`, `mode`
  `highlight` or `hide`), the profile and blocks together. A flow in the view is computed beside it (`app_view.flow`).
- Both pages ask the service for it: the App through `/api/app/graph` and `/api/app/flow`, the explorer through
  `/api/view` and `/api/flow` (`visual.live_routes`, `daodan/core/app.py`). The page never receives the whole graph,
  only the open nodes in view and their edges; `daodan/core/view_cache.py` keeps views for both servers.
- The filter never opens a group. `highlight` keeps every node, dims the others and lights a closed group with the
  number of matching nodes inside; `hide` keeps only the chosen natures and contracts edges through hidden nodes,
  keeping the steps and their evidence (`system_levels._contract`). A nature without nodes is reported absent.
- A group with more children than a view holds opens in blocks of `app_view.BLOCK` (300) with a synthetic «altri N»
  node.
- A computation cap is a gap with the count of what stays out, never a silent cut.

## Alternatives considered

- Computing the projection in the page: rejected; it is a second computation of the view and needs the whole graph in
  the page.
- Applying open, close and filter in separate places: rejected; the order of commands would change the result.

## Consequences

- Reversing the order of commands gives the same nodes, edges, grades, counts and evidence for the same revision,
  profile, open groups, natures and mode (the spec's acceptance criteria).
- Measured on a synthetic envelope of 80,001 entities: every view costs one pass over the envelope, about 0.3 s, whatever
  it shows; the weight follows the edges (1.3 MB for 300 nodes and 3,643 edges). A view's cost does not yet grow only
  with what it shows, and no real run was measured.

## Evidence

- [`benchmarks/codebase-explorer/README.md`](../../benchmarks/codebase-explorer/README.md), «Vista dal servizio»
  (2026-11-28)
- [`docs/specs/architettura.md`](../specs/architettura.md), «Aprire, chiudere e filtrare senza disorientare», «Nessun
  limite»

## Related

- [Draw and navigate graphs with Sigrid's GraphCanvas](2026-11-24-draw-graphs-with-sigrid-graphcanvas.md)
- [Build the codebase explorer as an original read-only viewer on React Flow and ELK](2026-11-07-codebase-explorer.md) (partially superseded by this decision)
