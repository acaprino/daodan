# Make every edge in deterministic code, mark its generators, and keep it no more certain than its nodes

- **Status:** Accepted
- **Date:** 2026-12-12

## Context

The graph is trusted only as far as each edge can be traced to a proof: an analyzer's resolution, a declaration, a
shared key, a recorded call. Research on repository graphs for language models shows that a model can select and
explain evidence, and propose specifications for an analyzer, but that a better answer from a model does not prove a
path exists, and that a query cannot recover a chain the graph does not hold. Research on graph construction shows
that absence from a trace says nothing: even an extended test base covers 12% to 81% of the methods.

A model's output still decides some edges: a link rule of `flow-rules.json`, a target of the UI model. An edge's
`origin` says how it was found and its `status` how far to trust it; neither said who produced it. A link that
existed only through a model's rule read as `dedotto` and `confirmed`, exactly as a join that needs no rule, and the
`.daodan` file did not keep a relation's origin. The relation from an application the UI model named to its module
was `confirmed` while the application was `inferred`: the edge claimed more than the node it starts from.

## Decision

- **A model never writes an edge; Daodan's deterministic code makes every edge.** A model may write link rules
  (`flow-rules.json`, checked by `flows.load_rules` and `flows.validate_rules`), classifications (`source: modello`),
  UI targets (`ui.json`: each a `daodan.ui.UITarget` of a closed kind and surface, its start command checked by
  `daodan/ui/validate.py`), the module a Compose service starts (`compose-services-box.json`, checked by
  `compose_services.check`), names, labels and descriptions; each is checked before it is stored. `flows.link_facts`
  applies the rules, so the same snapshot and rules always give the same links; a route or a store access meets its other end only on a literal key the two share (`link_types.join` for routes). A
  link a rule gives is `confirmed`, with the origin `dedotto`, and says that a model generated it.
- **Every link carries its `origin`**, how it was found: `diretto` (a call the analyzer resolved), `dedotto` (a join
  on a shared key, or a binding a rule or an adapter makes), `dichiarato` (a use or a route a file of the project
  declares), `osservato` (a call or a request a run recorded). It is on every edge of `flow-links.json`
  (`flows.link_facts`), on every step of a flow (`visual._flows`) and on every link relation of the envelope
  (`visual._link_relations`).
- **Every relation and every flow step of the map carries `generators`**, who generated it: a list from the closed
  set `edge_view.GENERATORS`, in this order:
  - `analysis`: the static analysis of the code, an analyzer's answer, a declaration or a join that needs no rule;
  - `model`: a rule or an answer a model wrote;
  - `run`: a recorded execution in the container, of the tests or of a started app.

  A link only a model's rule gives is `["model"]`; the same link also seen in a run is `["model", "run"]`; a call an
  analyzer resolved is `["analysis"]`; a link both proven and observed is `["analysis", "run"]`.
- **`generators` is derived in one place**, `edge_view.generators`, from facts the edge already carries: `rule`,
  the grades (`grades`, `confidence`, `handler_confidence`, `status`) and the origin `osservato`. `flows.link_facts`
  sets `rule: true` on a link that exists through a rule of `flow-rules.json` or through a classification a model
  supplied (`flows.RULE_SOURCES`, `flows._by_rule`). The file names no author for a link rule, so every rule of the
  file counts as a model's; the routes of the client table and of a proved wrapper (`http_wrappers`) and the
  registry's classifications (`source: registro`) are Daodan's own and are `analysis`. The steps of a flow
  (`visual._flows`) and the relations of the envelope (`visual._finish_relations`, `visual._link_relations`) call
  the same function. A producer states `generators` itself only where the fact is its own: `visual._ui_nodes`, for
  what exists because the UI model, or the run that explored the folder, gave a target, and `visual.build_envelope`,
  for the relation of a module to the Compose service that a model says starts it.
- **An observed edge adds and never removes a static one.** An end seen in a run answers only a call that neither a
  proven row nor the lexical resolver answers (`edge_view.load_edge_view`). Where a run's edge contradicts a proven
  edge at the same call, both are kept and `assemble_graph` reports `observed-conflict`
  (`pipeline.AssembleGraph.observed`). An observed request that matches a proven route link stays one edge with both
  grades; one that matches none is a new edge with the origin `osservato` (`flows._join_observed_routes`).
- **An uncertain edge is a barrier**: a trace does not cross it (`flows._bfs_trace`, at an edge
  `edge_view.uncertainty` names).
- **A relation is never more certain than the weaker of its two nodes.** The statuses have one order, weakest first
  (`node_model.STATUSES`): `uncertain`, `declared`, `observed`, `inferred`, `confirmed`. `declared` and `observed`
  sit under `inferred` because each says less than a proof: a file states the use, a run saw the call once. A node
  with no status, or with a status outside the list (`incomplete`: the node is there, its reading is partial), is as
  certain as `confirmed` (`node_model.certainty`). `visual._finish_relations` gives every relation of the envelope
  the status its producer asked or, where a node is weaker, that node's (`node_model.relation_status`); it runs once,
  over every relation, after all nodes are in, because a node's status can come after its relations.
- **The `.daodan` file keeps `origin` and `generators`** in the edge's attributes, with no column of their own
  (`project_rows.RELATION_ATTRS`, `STEP_FIELDS`).
- **The finished map is checked.** `visual.incoherent_relations` reads the envelope before `visual.build_envelope`
  returns it: a relation that names a node the map does not have, or is more certain than its weaker node, is a gap
  `incoherent_relation` with the relation's ref, the cause and a remedy. The relation is not mended and the analysis
  does not fail.

## Alternatives considered

- A call graph asked of a language model: rejected; it loses to a static tool on completeness and correctness (C2).
- A learned pruner of call edges: rejected; it trades recall for precision and needs data one project lacks (C7).
- A fifth origin for a rule's link: rejected; the origin says how a link was found, and a rule's link is found as
  every `dedotto` one is, by a join on a key.
- A weaker status (`inferred`) for a rule's link: rejected; the join is exact and repeatable, and a flow must be able
  to cross it. What differs is who chose where to look, which `generators` says.
- A label written by each producer of an edge: rejected; a second hand-written field drifts from the facts beside
  it.
- Mending an incoherent relation where the check finds it: rejected; it hides the producer's error.
- Failing the analysis on an incoherent relation: rejected; one wrong edge would take the whole map away.

## Consequences

- Code no test executed keeps its static status (`files-not-executed`); missing observation is never read as absence
  of a call.
- A reader of the map can set aside what only a model's rule gives, and can ask what a run confirmed.
- The uses of a technology or of a service the registry proposes, and the relations of an application, are drawn
  `inferred`, as the node they reach or leave is; the arrows that sum them in the App are `inferred` too.
- The ref of a relation is not rewritten when its status is lowered: where the ref carries a status (` observed`,
  ` uncertain`, ` declared`), it names the one its producer asked.
- A `.daodan` file written by an earlier version has no `origin` nor `generators` on its relations until the project
  is analysed again; `project_rows.to_envelope` does not run the check on a file it reads back.
- A rule a person writes by hand in `flow-rules.json` counts as a model's. Since 27 December 2026 the file keeps the
  rules the analysis asked for (`model_rules`) apart from the supplied ones (`rules`), but a supplied rule can still
  come from a person or an assistant, so `generators` does not change.
- The check finds nothing on the relations `visual.build_envelope` finishes itself: `_finish_relations` lowers every
  status to its weaker node's, and each producer there joins nodes the map has. It guards a producer that adds
  relations after `_finish_relations`.

## Evidence

- [`docs/research/graph-construction-literature.md`](../research/graph-construction-literature.md), «An observed edge
  is added, it does not delete a static one» and the rejected options (C2, C5, C7)
- [`docs/research/flow-reconstruction-literature.md`](../research/flow-reconstruction-literature.md), §10 and §12
- [`docs/architecture/services/ai-touchpoints.md`](../architecture/services/ai-touchpoints.md)
- [`docs/reference/gap-kinds.md`](../reference/gap-kinds.md), `incoherent_relation`
- [`daodan/core/edge_view.py`](../../daodan/core/edge_view.py) (`GENERATORS`, `generators`, `uncertainty`,
  `load_edge_view`); [`daodan/core/node_model.py`](../../daodan/core/node_model.py) (`STATUSES`, `certainty`,
  `relation_status`)
- [`daodan/core/flows.py`](../../daodan/core/flows.py) (`link_facts`, `_by_rule`, `RULE_SOURCES`,
  `_join_observed_routes`, `_bfs_trace`); [`daodan/core/pipeline/__init__.py`](../../daodan/core/pipeline/__init__.py)
  (`AssembleGraph.observed`)
- [`daodan/core/visual.py`](../../daodan/core/visual.py) (`_finish_relations`, `incoherent_relations`,
  `_link_relations`, `_flows`, `_ui_nodes`); [`daodan/core/project_rows.py`](../../daodan/core/project_rows.py)
  (`RELATION_ATTRS`, `STEP_FIELDS`)

## Related

- [Resolve calls through one evidence model over SCIP indexes from the official compilers](2026-11-27-resolve-calls-through-one-evidence-model-over-scip-indexes.md)
- [Observe calls with exact recorders injected through the command's environment](2026-11-28-observe-calls-with-exact-recorders-injected-through-the-environment.md)
- [Run independent checks within the selected analysis steps](2026-12-22-run-independent-checks-within-the-selected-analysis-steps.md)
- [Separate a model proposal from permission to run it](2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md)
- [Join flow links only on a shared literal key, with one link type](2026-11-27-join-flow-links-only-on-a-shared-literal-key.md)
- [Change the `.daodan` format in place, without migrations, and raise its version at each change](2026-12-12-change-the-daodan-format-in-place-without-migrations-and-raise-its-version-at-each-change.md)
