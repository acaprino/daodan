# Mark each edge with its generators and keep it no more certain than its nodes

- **Status:** Accepted
- **Date:** 2026-12-12

## Context

An edge of the map carries how it was found (`origin`) and how far to trust it (`status`). Neither says who produced
it. A link that exists only because a model wrote a rule of `flow-rules.json` has the origin `dedotto` and the status
`confirmed`, exactly as a join that needs no rule: the reader of the map cannot tell the two apart, and the
`.daodan` file does not keep the origin of a relation at all. The decision that a model never writes an edge also
says that nothing a model writes «becomes a proven fact by itself», while a rule's link is drawn as proven.

A second gap is between an edge and its ends. The relation from an application the UI model named to the module
that holds it is `confirmed`, while the application itself is `inferred`: the edge claims more than the node it
starts from.

## Decision

- **A model still never writes an edge by itself.** A rule it writes is checked (`flows.validate_rules`) and applied
  by deterministic code, which joins two ends only on a literal key the two share (`link_types.join`). The link that
  results is `confirmed`, with the origin `dedotto`, and is marked with who generated it.
- **Every edge carries `generators`**, a list of nouns from a closed set (`edge_view.GENERATORS`), in this order:
  - `analysis`: the static analysis of the code, an analyzer's answer, a declaration or a join that needs no rule;
  - `model`: a rule or an answer a model wrote;
  - `run`: a recorded execution in the container, of the tests or of a started app.

  A link only a model's rule gives is `["model"]`; the same link also seen in a run is `["model", "run"]`; a call an
  analyzer resolved is `["analysis"]`; a link both proven and observed is `["analysis", "run"]`.
- **`generators` is derived in one place**, `edge_view.generators`, from facts the edge already carries: `rule`,
  the grades (`grades`, `confidence`, `handler_confidence`, `status`) and the origin `osservato`. `flows.link_facts`
  sets `rule: true` on a link that exists through a rule of `flow-rules.json` or through a classification a model
  supplied (`source: modello`). The file names no author for a link rule, so every rule of the file counts as a
  model's; the routes of the client table and of a proved wrapper (`http_wrappers`) and the registry's
  classifications (`source: registro`) are Daodan's own and are `analysis`. The steps of a flow
  (`visual._flows`) and the relations of the envelope (`visual._finish_relations`, `visual._link_relations`) call
  the same function. A producer states `generators` itself only where the fact is its own: `visual._ui_nodes`, for
  what exists because the UI model, or the run that explored the folder, gave a target.
- **`origin` is unchanged.** It says how (`diretto`, `dedotto`, `dichiarato`, `osservato`); `generators` says who.
- **The `.daodan` file keeps both.** `project_rows.RELATION_ATTRS` and `STEP_FIELDS` hold `origin` and
  `generators` in the edge's attributes; the schema does not change.
- **A relation is never more certain than the weaker of its two nodes.** The statuses have one order, weakest first
  (`node_model.STATUSES`): `uncertain`, `declared`, `observed`, `inferred`, `confirmed`. `declared` and `observed`
  sit under `inferred` because each says less than a proof: a file states the use, a run saw the call once. A node
  with no status, or with a status outside the list (`incomplete`: the node is there, its reading is partial), is as
  certain as `confirmed`. `visual._finish_relations` gives every relation of the envelope the status its producer
  asked or, where a node is weaker, that node's (`node_model.relation_status`); it runs once, over every relation,
  after all nodes are in, because a node's status can come after its relations. In practice only a `confirmed`
  relation changes: towards a technology or a service the registry proposes, or from an application, it is
  `inferred`.
- **The finished map is checked.** `visual.incoherent_relations` reads the envelope before it is returned: a
  relation that names a node the map does not have, or is more certain than its weaker node, is a gap
  `incoherent_relation` with the relation's ref, the cause and a remedy. The relation is not mended and the analysis
  does not fail.

## Alternatives considered

- A fifth origin for a rule's link: rejected; the origin says how a link was found, and a rule's link is found as
  every `dedotto` one is, by a join on a key.
- A weaker status (`inferred`) for a rule's link: rejected; the join is exact and repeatable, and a flow must be able
  to cross it. What differs is who chose where to look, which `generators` says.
- A label written by each producer of an edge: rejected; a second hand-written field drifts from the facts beside
  it.
- Mending an incoherent relation where the check finds it: rejected; it hides the producer's error.
- Failing the analysis on an incoherent relation: rejected; one wrong edge would take the whole map away.

## Consequences

- A reader of the map can set aside what only a model's rule gives, and can ask what a run confirmed.
- The uses of a technology or of a service the registry proposes, and the relations of an application, are drawn
  `inferred`, as the node they reach or leave is; the arrows that sum them in the App are `inferred` too.
- The ref of a relation is not rewritten when its status is lowered: a suffix of the ref names the status its
  producer asked.
- A `.daodan` file written before this decision has no `origin` nor `generators` on its relations until the project
  is analysed again; `project_rows.to_envelope` does not run the check on a file it reads back.
- Who wrote a link rule is not recorded: a rule a person writes by hand in `flow-rules.json` counts as a model's.
- The check does not fire on the relations `visual.build_envelope` finishes itself; it guards a producer that adds
  relations after them.

## Evidence

- [`daodan/core/edge_view.py`](../../daodan/core/edge_view.py) (`GENERATORS`, `generators`);
  [`daodan/core/node_model.py`](../../daodan/core/node_model.py) (`STATUSES`, `relation_status`)
- [`daodan/core/flows.py`](../../daodan/core/flows.py) (`link_facts`, `_by_rule`, `RULE_SOURCES`)
- [`daodan/core/visual.py`](../../daodan/core/visual.py) (`_finish_relations`, `incoherent_relations`,
  `_link_relations`, `_ui_nodes`); [`daodan/core/project_rows.py`](../../daodan/core/project_rows.py)
  (`RELATION_ATTRS`, `STEP_FIELDS`)
- [`docs/reference/gap-kinds.md`](../reference/gap-kinds.md), `incoherent_relation`

## Related

- [Add edges only from analysis or observation, never from a model](2026-12-11-add-edges-only-from-analysis-or-observation-never-from-a-model.md) (partially superseded by this decision)
- [Let code gather the facts, the model judge, and only a person confirm](2026-12-05-let-code-gather-facts-the-model-judge-and-only-a-person-confirm.md)
- [Join flow links only on a shared literal key, with one link type](2026-11-27-join-flow-links-only-on-a-shared-literal-key.md)
- [Keep the `.daodan` format at version 1, without migrations, until the first release](2026-11-28-keep-the-daodan-format-at-version-1-without-migrations-until-the-first-release.md)
