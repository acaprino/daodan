# Build the codebase explorer as an original read-only viewer on React Flow and ELK

- **Status:** Accepted, partially superseded by [Draw and navigate graphs with Sigrid's GraphCanvas](2026-11-24-draw-graphs-with-sigrid-graphcanvas.md), by [Compute every map view on the service, in one
  place](2026-11-26-compute-every-map-view-on-the-service-in-one-place.md) and by [Serve the map through the MCP server for a harness and
  through the App for the rest](2026-12-12-serve-the-map-through-mcp-for-a-harness-and-through-the-app-for-the-rest.md)
- **Date:** 2026-11-07 (approved 2026-11-08; renderer confirmed by measurement 2026-11-12)

## Context

Codebase Map, Daodan's analysis, records each run as a snapshot, its modules and semantic cards (the model's
explanations, each with a freshness state relative to the snapshot), with no way to explore them visually. The owner
chose an original interface inspired by the exploration ideas of Floorplan, a tool that generates a navigable map of an
app ([research note](../research/context-code-intelligence-tools.md)): progressive navigation, readable names, an
inspector tied to the code, highlighted elements. Floorplan's source had been inspected, so "clean room" here means
independent design and no copying, not a formally separated team.

The requirements ([original functional requirements](https://github.com/acaprino/daodan/blob/2b8fe847a/docs/frd/2026-11-07-codebase-explorer.md))
asked for a logical and a physical view of the same entities; a file that belongs to several modules shown in all of
them, without inventing a single owner; provenance, content status and freshness kept distinct; and no change to
sources, relations or cards from the viewer.

## Decision

- The explorer is Daodan's own interface. Nothing of Floorplan is reused: no code, templates, assets, `graph@1` schema
  or orchestrator.
- Codebase Map exports a run and the viewer consumes the export, never reanalyzing the codebase. The export is the
  envelope `daodan/visual@1` (`visual.SCHEMA`) with `meta`, `entities`, `relations`, `memberships` and `gaps`, built
  by `visual.build_envelope` from Daodan's public APIs (snapshot, modules, cards), with the producers' provenance,
  status and freshness as distinct fields, never promoted. No second database and no AI service.
- A file referenced by several groups becomes one view occurrence per group, all pointing at the same entity. Counts
  and search deduplicate by canonical identity; a group organizes occurrences and does not define who owns the code.
- React Flow (`@xyflow/react`) renders and handles interaction, in exploration mode (no edge creation or deletion).
  ELK (`elkjs`) lays out the visible graph in a Web Worker, within a time budget after which the worker is terminated.
  Radix Primitives, Lucide and react-resizable-panels provide the surrounding controls, with own CSS and system fonts.
  React and TypeScript, built by Vite into local assets: Node builds the viewer, it is not needed to run Daodan or to
  use the prebuilt assets.
- The renderer is gated on a comparison with LikeC4 Model Builder on the same small fixture; LikeC4 would replace React
  Flow if it met the same requirements with a simpler adaptation. The measurement of 2026-11-12 confirmed React Flow and
  ELK.
- A local read-only server: the Python command serves only the selected export and the prebuilt assets on
  `127.0.0.1`, at a free port, with no install or download at run time. Exact file allowlist, no directory listing,
  Host check, no permissive CORS, no link or traversal out of the allowed roots, no API to read arbitrary paths, run
  commands or start agents (`visual.make_server`, `visual.py serve`). Each export is validated before it is published,
  once per run and content digest, under `views/<run>/<digest>/` of the analysis store, and never rewritten
  (`visual.export`).
- Nothing is fetched from outside: no CDN fonts, images or workers. Text is shown as text, never raw HTML; addresses lose
  credentials, query and fragment (`visual.sanitize_address`).

## Alternatives considered

- LikeC4 (React renderer, Model Builder): ready navigation, details and dynamic views, but needs a `Layouted` model and
  the Mantine stack. Rejected after measurement: a node's parent comes from its qualified name, so a file in two groups
  has to be duplicated in the model, with every relation duplicated for each copy.
- Cytoscape.js: graph model, algorithms and compound nodes; nodes with React controls and coordinated panels need a
  different adaptation.
- Sigma.js (WebGL): a candidate only for very dense networks; no second renderer is added in advance.
- Dagre or D3: Dagre has a documented limit for subflows linked outside; D3 needs more composition of the interactions.
  ELK is preferred for hierarchies and routing.

## Consequences

- The prebuilt pages ship in the package (`daodan/assets/viewer`, and the App's in `daodan/assets/app`) with the
  notices of the pinned libraries (`LICENSES.txt`); ELK is taken under its EPL-2.0 option and no React Flow Pro code is
  used.
- The renderer and the control libraries were replaced by Sigrid's `GraphCanvas` under the suite's one-look rule
  ([Draw and navigate graphs with Sigrid's GraphCanvas](2026-11-24-draw-graphs-with-sigrid-graphcanvas.md)). The projection moved from the page to the service, and the page receives only what is open ([Compute every
  map view on the service, in one place](2026-11-26-compute-every-map-view-on-the-service-in-one-place.md)).
- The occurrence rule is not in force in the service's view: `app_view._top` puts a file under the smallest module
  that holds it, so a shared file is drawn once. The envelope still keeps every membership.
- The read-only server is `daodan visual serve` alone: the MCP server and the App serve the live run on the same
  `visual.make_server`, with a token and actions ([Serve the map through the MCP server for a harness and through the
  App for the rest](2026-12-12-serve-the-map-through-mcp-for-a-harness-and-through-the-app-for-the-rest.md)).

## Evidence

- Renderer probe of 2026-11-12, React Flow and ELK against LikeC4 Model Builder on one hand-written `daodan/visual@1`
  fixture (no results file is kept; [benchmarks/codebase-explorer](../../benchmarks/codebase-explorer/README.md) holds
  only the measures at scale): LikeC4 lost 2 of 2 multiple memberships (the shared file appears once); React Flow and
  ELK showed one occurrence per group, distinct state fields, expandable compound groups (`INCLUDE_CHILDREN`), and a
  first ELK layout in 227 ms.

## Related

- [Draw and navigate graphs with Sigrid's GraphCanvas](2026-11-24-draw-graphs-with-sigrid-graphcanvas.md) (partially supersedes this decision)
- [Compute every map view on the service, in one place](2026-11-26-compute-every-map-view-on-the-service-in-one-place.md) (partially supersedes this decision)
- [Serve the map through the MCP server for a harness and through the App for the rest](2026-12-12-serve-the-map-through-mcp-for-a-harness-and-through-the-app-for-the-rest.md) (partially supersedes this decision)
