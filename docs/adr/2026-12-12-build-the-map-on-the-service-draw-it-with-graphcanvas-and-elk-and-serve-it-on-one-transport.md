# Build the map and its views on the service, draw them with Sigrid's GraphCanvas and ELK, and serve them on one local transport

- **Status:** Accepted
- **Date:** 2026-12-12

## Context

- Codebase Map records each run as a snapshot, its modules, its stack and semantic cards (the model's explanations,
  each with a freshness state relative to the snapshot), and a person needs to explore them visually. The owner chose
  an original interface inspired by the exploration ideas of Floorplan, a tool that generates a navigable map of an app
  ([research note](../research/context-code-intelligence-tools.md)): progressive navigation, readable names, an
  inspector tied to the code, highlighted elements. Floorplan's source had been inspected, so "clean room" means
  independent design and no copying, not a formally separated team.
- The requirements asked for a logical and a physical view of the same entities; a file that several modules hold,
  without inventing a single owner; provenance, content status and freshness kept distinct.
- The map has no node limit: 2 or 80,000. When the explorer computed its projection over the whole envelope in the
  page and the App filtered the service's graph again in the page, opening, closing and filtering applied one after
  another by different parts gave inconsistent views ([CMGV](https://doi.org/10.1177/14738716251383173)), and a page
  that receives the whole graph does not scale.
- Opening, closing or filtering must update the drawing that is there, moving the nodes that stay no more than needed
  (Dogrusoz et al., 2018). A layout from scratch at every change made them jump.
- On 2026-11-23 the owner ruled that every app of the suite has one look: only the components of Sigrid, the suite's
  design system, inside its desktop shell, with no component, class or stylesheet of the app's own; what is missing is
  added to Sigrid (`AGENTS.md`, «Un solo aspetto per tutta la suite»). Sigrid offers `GraphCanvas`
  (`@acaprino/sigrid/graph`), built on React Flow.
- The owner's choice of 12 December 2026: the map is not served read-only. The MCP server is how a harness works with
  Daodan, and the App is the full server for everything else.

## Decision

**The envelope.**

- The map of a run is the envelope `daodan/visual@1` (`visual.SCHEMA`), with `meta`, `entities`, `relations`,
  `memberships`, `gaps`, `flows` and `technologies`, built by `visual.build_envelope` from the run's records
  (snapshot, module graph, stack, cards, flows). It calls no model: provenance, status and card freshness are the
  producers' values, in distinct fields, never promoted; a relation is at most as certain as the weaker of its two
  nodes (`node_model.relation_status`).
- A file belongs to every module that holds it (`memberships`, in the views `logical` and `physical`); a file that
  several modules hold is a `shared_member` gap, and no single owner is written.
- An address loses credentials, query and fragment, and text that carries a secret outside a URL is dropped
  (`visual.sanitize_address`).
- `visual.export` publishes an envelope once per run and content digest, under `views/<run>/<digest>/` of the
  analysis store, only after `visual.validate_envelope`, and never rewrites it. A snapshot written by another parser
  identity, or a card store that changes while the envelope is built, publishes nothing.

**The views.**

- One function computes a view: `app_view.view` applies the open groups, the levels, the nature filter (`natures`,
  `mode` `highlight` or `hide`), the profile and the blocks in one computation. A flow in the view is computed beside
  it (`app_view.flow`, its list `app_view.flows_list`), and a file's symbols for the inspector by `app_view.symbols`.
- Every server answers from those functions: the explorer asks `/api/view` and `/api/flow` (`visual.live_routes`,
  `visual.export_routes`), the App `/api/app/graph` and `/api/app/flow` (`App.graph`, `App.flow` in
  `daodan/core/app.py`), and the App answers the explorer's routes for its active run with the same methods.
  `view_cache.ViewCache` keeps the envelope without symbols for one state of a run's data (`visual.inputs_stamp`) or
  of an opened `.daodan` (`ViewCache.for_project_file`), and up to `view_cache.LEVELS` (64) answers.
- For the graph, the pages ask only for views (`viewer/src/model.ts`, `viewer/app/model.ts`): they receive the open
  nodes in view and their edges, never the whole envelope.
- The filter never opens a group. `highlight` keeps every node, dims the others and lights a closed group with the
  number of matching nodes inside. `hide` contracts edges through hidden nodes, keeping the steps and their evidence
  per compatible profile. It keeps [dense junctions](2026-12-13-project-simple-paths-by-hidden-component.md)
  dim to avoid multiplying edges. A nature that no node has or holds is reported `absent`.
- A group with more children than `app_view.BLOCK` (300) opens in blocks: the first 300 by name and a node «altri N»
  that holds the rest and opens into the next block in its place (`app_view._block`). No child is lost.
- Every computation limit produces a gap that says what was left out, including symbols beyond `visual.LIMIT`.
- A file that several modules hold is drawn once, under the smallest of them (`app_view._top`).

**The drawing.**

- The pages are Daodan's own. Nothing of Floorplan is reused: no code, templates, assets, `graph@1` schema or
  orchestrator.
- The explorer (`viewer/src`) and the App (`viewer/app`) draw and navigate graphs with `GraphCanvas` of
  `@acaprino/sigrid/graph` (`viewer/src/explorer.tsx`, `viewer/app/graph-screen.tsx`) and Sigrid's other components,
  inside Sigrid's desktop shell (`@acaprino/sigrid/shell`: `defineApp` in `viewer/src/page.ts`, `startApp` in each
  page's `main.tsx`). React Flow reaches the viewer only through Sigrid: `viewer/package.json` does not depend on it.
  The canvas creates and deletes no edge (no `editable`). The pages take their styles from Sigrid alone: `systemStyles`
  in `viewer/vite.config.ts` stops the build on any other stylesheet. What `GraphCanvas` lacks for a function is
  requested from Sigrid, generic for every app; Daodan does not draw it.
- The map's graph, in the explorer and in the App's graph screen, is laid out by ELK (`elkjs`), node positions and
  edge routes, in a Web Worker (`viewer/src/layout.worker.ts`, through `viewer/src/useLayout.ts`). A layout that takes
  more than 5,000 ms ends its worker, and the page offers a recoverable state (`createLayoutClient` in
  `viewer/src/layoutClient.ts`). A layout asked while another runs ends that worker too. The App's preview of the graph while it takes shape (`viewer/app/preview.tsx`),
  which opens no group, lets `GraphCanvas` lay it out. The same worker lays out the App's graph of the plan
  (`viewer/app/plan-graph-screen.tsx`), anew at every change of its nodes or lines. Where the worker fails,
  `GraphCanvas` lays that graph out.
- From that state the person goes on without reloading: «Mostra una parte del grafo» («Show a part of the graph») draws
  what is nearest to the thing they look at (`partAround` in `viewer/src/part.ts`), at most 150 nodes and open groups
  and 350 arrows. The part follows what they choose, open or close, says how many nodes it leaves out and ends with
  «Azzera filtri» («Clear filters»). With a direction chosen in the App it follows the arrows that way alone. It takes nodes and arrows out of the view and computes none: an arrow keeps its
  id, grade and evidence, and one that would pass through a node left out is not drawn. The 5,000 ms stay.
- The layout is incremental with ELK's own options: `elkGraphOf` (`viewer/src/elkGraph.ts`) gives the nodes that stay
  their previous `elk.position`, turns on the `INTERACTIVE` cycle breaking and layering of `layered` and its
  semi-interactive crossing minimisation, and turns component repacking off during an update; nested groups are laid
  out with `INCLUDE_CHILDREN`. Daodan has no placement rule of its own.
- Text is shown as text, never as raw HTML. The pages fetch nothing from outside: no CDN fonts, images or workers, and
  every answer but a stream carries the content security policy `visual._POLICY` (`default-src 'self'`).
- The pages are React and TypeScript, built by Vite into `daodan/assets/viewer` and `daodan/assets/app`, which ship
  in the package with the notices of the libraries they bundle (`LICENSES.txt`). Node builds them; it is not needed
  to run Daodan. ELK is taken under its EPL-2.0 option.

**Serving.**

- One transport, `visual.make_server`, serves the map in three ways, each with only what its use needs:
  - **An export**, `daodan visual serve` (`visual.py serve`): one published export, its views
    (`visual.export_routes`) and the marks of the registry (`visual.mark_files`), with no action and no token.
  - **A harness**, the MCP server: the harness calls Daodan's tools, and `codebase_map_ui` opens the page of the live
    run for the person (`visual.live_routes`, `visual.live_stream`). The page may ask only for a run and for a
    request to the host session (`visual.live_actions`), which the harness takes and closes with its own method
    (`codebase_map_ui_requests`, `codebase_map_ui_done`). A run it creates runs no project command (`run_commands`
    `none`) and asks a model only where the person configured one: a delegated task (`delegated_tasks.ensure`) or UI
    detection (`ui_context.ensure`).
  - **Everything else**, the App (`App.serve` in `daodan/core/app.py`): every action the product has.
- Every use holds the same protections, written once in `visual.make_server`:
  - it listens on `127.0.0.1` only, at a free port unless one is asked, refuses a request whose `Host` is not this
    server, and never allows another origin;
  - paths are matched exactly against a list fixed at start: no directory is listed and no link is served;
  - an action takes only a same-origin JSON body of at most 16 KiB, and an upload only a same-origin
    `application/octet-stream` body of at most 64 MiB (`MAX_UPLOAD`);
  - with a token, every route, action and upload needs the `X-Daodan-Token` header; the stream and the files, which a
    browser asks without headers, take it in the query. The MCP server and the App always start with a token, which
    only the page's address carries.
- A page reaches the project only through Daodan's operations, never through a path of its own:
  - the text of a file comes from the snapshot, verified against it (`/api/app/source`, `MapService.read`);
  - a path the person types is opened or saved only as a `.daodan` project file, recognised by `project_file`, with
    links refused (`/api/app/project/open`, `/api/app/project/save`);
  - the analysed project's commands run only in Daodan's container (`/api/app/run`);
  - a question goes through Mukade to the selected engine with access only to the task's Daodan tools.
- A new action goes to the App. When a harness needs it, it is an MCP tool, and the MCP page gets at most a request
  for the host session.

## Alternatives considered

- LikeC4 Model Builder (ready navigation, details and dynamic views, but a `Layouted` model and the Mantine stack):
  rejected after measurement; a node's parent comes from its qualified name, so a file in two groups has to be
  duplicated in the model, with every relation duplicated for each copy.
- Cytoscape.js: nodes with React controls and coordinated panels need a different adaptation.
- Sigma.js (WebGL): a candidate only for very dense networks; no second renderer is added in advance.
- D3: needs more composition of the interactions.
- Dagre, which `GraphCanvas` uses when it lays out by itself: it lays out from scratch, so the nodes that stay jump,
  and has a documented limit for subflows linked outside. ELK is preferred for hierarchies and routing.
- React Flow directly, with Radix Primitives, Lucide, react-resizable-panels and own CSS: rejected by the one-look
  rule.
- A hand-written placement rule: rejected by the official-tool rule. An incremental layout in Sigrid: not needed; ELK
  met the criterion.
- Computing the projection in the page: rejected; it is a second computation of the view and needs the whole graph in
  the page.
- For a view past the layout limit: a longer limit, or a second layout engine. Rejected; the densest view needs about a
  minute, and two engines would place the same graph in two ways.
- Drawing the part by itself when a layout runs out of time: rejected; the person would read a part as the whole.
- Applying open, close and filter in separate places: rejected; the order of commands would change the result.
- One read-only server, with every action in a command line: rejected. The App is one window, and the person acts from
  its page.
- The App's actions on the MCP page too: rejected. Under MCP the harness acts, with its own method; the page records
  what the person asks for it.
- A second transport for the servers that act: rejected. One transport keeps the protections in one place, and each
  server adds only its routes and actions.

## Consequences

- A view is a function of the set of open groups (`view_cache.opened` sorts them and keeps each once), the levels,
  the natures, the mode and the profile: the order of commands cannot change its nodes, edges, grades, counts or
  evidence.
- Measured on a synthetic envelope of 80,001 entities: every view costs one pass over the envelope, about 0.3 s,
  whatever it shows; the weight follows the edges (1.3 MB for 300 nodes and 3,643 edges). A view's cost does not yet
  grow only with what it shows, and no real run was measured.
- Measured with real ELK in `viewer/test/elkGraph.test.ts`: 0 px for an edge on the border, at most 6 px across the
  hierarchy with an exact return on closing, and a measured rigid shift without overlaps when room is needed.
- On dense views (300-731 nodes, 3,643-4,134 edges) ELK `layered` exceeds its 5,000 ms budget on 2 vCPU: the worker
  is stopped and the page shows the recoverable state. Where ELK ends within the budget (33 nodes), the first usable
  drawing takes 1.25-1.30 s and selection p95 is 48-50 ms. The bottleneck is ELK on dense graphs, not the service.
  The canvas draws only the nodes in sight.
- On five views past the limit (300-600 nodes, 851-3,997 edges) ELK places each of 40 parts in at most 0.9 s. The parts
  are measured without the page.
- A file that several modules hold is not drawn once per module: the view puts it under one, and the envelope keeps
  every membership and the `shared_member` gap.
- Verify runs `sigrid-check` (rule `own-class`) on the viewer. The React Flow version follows
  Sigrid's pin.
- The whole envelope stays at `/data/visual.json`, behind the token where there is one; the pages do not ask for it.
- An action is reviewed by where it reaches: the snapshot, a `.daodan` file, the container or the engine. An action
  that reaches anything else is a new decision.

## Evidence

- [`benchmarks/codebase-explorer/README.md`](../../benchmarks/codebase-explorer/README.md), «Result», «Service view»
  and «Page».
- [`docs/concepts/map-model.md`](../concepts/map-model.md), «Depth: opening and closing», «Nature filter», «No limit».
- [Views and the project file](../architecture/services/views-and-project-file.md) and the
  [visual envelope](../specs/visual-envelope.md).
- `tests/test_codebase_map_app.py`: `test_opening_closing_and_filtering_in_any_order_give_the_same_view`, the
  `hide` and `highlight` filters, `test_a_large_group_opens_in_blocks_with_a_node_for_the_others_and_loses_no_child`.
- `tests/test_codebase_map_visual_server.py`: listings, traversals, links and other hosts refused; a token guards
  routes and actions; refused posts change nothing; an image takes the token in the query; the serve command answers
  without a token; the shipped viewer loads nothing remote; the view and flow routes match `app_view`.
- `viewer/test/elkGraph.test.ts`, `viewer/test/layoutClient.test.ts`, `viewer/test/part.test.ts`,
  `viewer/test/app-plan-graph.test.ts`.
- Renderer probe of 2026-11-12 on one hand-written `daodan/visual@1` fixture (no results file is kept): LikeC4 Model
  Builder lost 2 of 2 multiple memberships; ELK laid out expandable compound groups (`INCLUDE_CHILDREN`), the first
  layout in 227 ms.

## Related

- [Give each map node a species from a closed list, and derive its natures](2026-11-26-give-each-map-node-a-closed-species-and-derive-its-natures.md)
- [Carry flows as references to map entities, one per entry point, and leave grouping by outcome to a model](2026-12-12-carry-flows-as-references-to-map-entities-one-per-entry-point.md)
- [Version in the `.daodan` the envelope the App shows, without symbols](2026-11-28-version-the-envelope-the-app-shows-without-symbols.md)
- [Write manual edits only to the `.daodan`, never to the analysed project](2026-11-28-write-manual-edits-only-to-the-daodan-file.md)
- [Run independent checks within the selected analysis steps](2026-12-22-run-independent-checks-within-the-selected-analysis-steps.md)
- [Run a selected Codex in a read-only sandbox](2026-12-14-run-a-selected-codex-in-a-read-only-sandbox.md)
- [Scope host decisions and waiting to one analysis](2026-12-22-scope-host-decisions-and-waiting-to-one-analysis.md)
