# Keep one flow per entry point and leave grouping by outcome to a model

- **Status:** Accepted
- **Date:** 2026-12-12

## Context

[Carry flows as references to existing map entities, with variants inside one flow](2026-11-18-carry-flows-as-references-to-existing-map-entities.md)
decided that two entry points with the same outcome are two variants of one flow, and recorded that the code does
not do it: `visual._flows` makes one flow per entry point.

On 12 December 2026 three rules that code could apply were measured on the flows of the reference corpus
(`examples/`, 238 projects, 6,159 reference flows), each written before the measure. Every one merged operations
with opposite outcomes:

| Rule | Flows → groups | A wrong merge, checked on the project's source |
|---|---|---|
| Same writers, sites and written keys | 65 → 30 | Bank of Anthos: payment and deposit |
| Same written keys | 625 → 220 | Epic Stack: login and logout |
| Same written keys, or the same terminal steps where nothing is written | 1,010 → 359 | zlib: compression and decompression |

The counts are candidate merges over the reference flows, not the output of `_flows`. The wrong merges do not
depend on that: where two operations write is a fact of structure, and what they mean is not.

## Decision

- Daodan's code never merges flows by outcome. `visual._flows` gives one flow per entry point, and its variants
  come only from deployment profiles.
- Grouping flows by outcome is a judgement, so it belongs to a model, in an optional pass over the flows the code
  gave: the model proposes that some flows are variants of one. Code checks only the shape of the proposal (each
  variant names a flow that exists) and marks it as a model's; a person confirms it
  ([Let code gather the facts, the model judge, and only a person confirm](2026-12-05-let-code-gather-facts-the-model-judge-and-only-a-person-confirm.md)).
- Without an engine, or where the pass was not run, the map shows one flow per entry point and declares nothing
  missing.

## Alternatives considered

- One of the three rules above in `_flows`: rejected. Each one puts a wrong merge in the map as a fact.
- A stricter rule still: rejected. It would merge almost nothing and still could not tell a payment from a deposit.

## Consequences

- Two entry points that do the same thing are two flows in the map until a model groups them.
- Not in code yet: no model pass groups flows. The places where a model already reads flows are the system map,
  the event-path decisions and the flow cards ([AI touchpoints](../architecture/services/ai-touchpoints.md)).
- The identity of a flow stays its entry point (`flow:<entry id>`), and the project file needs no change.

## Evidence

- [`daodan/core/visual.py`](../../daodan/core/visual.py), `_flows`
- The reference cases under [`examples/`](../../examples/), among them `bank-of-anthos/system.json`

## Related

- [Carry flows as references to existing map entities, with variants inside one flow](2026-11-18-carry-flows-as-references-to-existing-map-entities.md)
- [Mark each edge with its generators and keep it no more certain than its nodes](2026-12-12-mark-each-edge-with-its-generators-and-keep-it-no-more-certain-than-its-nodes.md)
