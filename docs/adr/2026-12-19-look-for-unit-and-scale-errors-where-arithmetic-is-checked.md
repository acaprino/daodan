# Look for unit and scale errors where arithmetic is checked

- **Status:** Accepted
- **Date:** 2026-12-19

## Context

`trailofbits/skills` has a plugin, `dimensional-analysis` (read at `c8b8821`), that gives every quantity a
unit and a scale and looks for twelve ways arithmetic breaks them. Its patterns were compared with what the
roles of the senior reviewer already check:

| Pattern of the source | Where Daodan had it |
|---|---|
| Unit mismatch, time unit confusion | `local-correctness` ("units"); interface mismatch in `distributed-integration.md` (ms vs s) |
| An assumption about units across components | `api-contract` (unit conventions across operations), `data-representation` (unit of a stored value) |
| Overflow from a wrong precision, implicit truncation | `logic-types.md` 4.2 and 4.3; `rust-auditor` for wrapping in release |
| A fee or rate applied to the wrong base | `logic-integrity`, domain rules on money |
| Money in binary floating point | `security.md` 6.16 |
| Adding quantities of different scales; a scaling factor missing, applied twice or inverted; return paths with different units; division before multiplication | nowhere by name |

The last row is one mechanism: an operand whose unit or scale is not the one the expression needs.

## Decision

- No new role. `local-correctness-auditor` already checks precision, units and overflow on local values; its
  causal check now says how: give each operand its unit and scale from its producer and show the value for
  which a factor is missing, doubled or inverted, an integer division runs before the multiplication it feeds,
  or two return paths give different units.
- One class, `4.8 Unit and Scale Errors`, in `logic-types.md`, the reference that role loads, with the
  boundary towards `logic-integrity`, `data-representation` and the API contract.
- No text of the source is copied (CC BY-SA 4.0).

## Alternatives considered

- A role of its own with the source's four steps (annotate, propagate, validate): rejected. It would read the
  same expressions as `local-correctness` under a second name, and a role per mechanism already covered is
  cost on every review that selects it.
- The source's vocabulary of units for one domain (token amounts, shares, prices of on-chain protocols): not
  taken. It belongs to one kind of project.

## Consequences

- Nothing is measured: no case shows a finding of this class produced by the changed check.
- The check is one sentence longer on every job of `local-correctness-auditor`, which runs in the light
  review.

## Evidence

- [`local-correctness-auditor.md`](../../daodan/review/roles/local-correctness-auditor.md), causal checks.
- [`logic-types.md`](../../plugins/senior-review/skills/defect-taxonomy/references/logic-types.md), 4.8.
- [Register of upstream repositories](../reference/upstream-repositories.md), area Review.
