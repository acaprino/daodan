# Keep the destinations a call leaves open beside the links

- **Status:** Accepted
- **Date:** 2026-12-21

## Context

At a call of a contract with several implementations, or of a name several functions answer, the resolver names the
possible destinations and chooses none. The flow links kept only what was chosen. The link to the contract's
declaration was `confirmed`, an ambiguous call gave no link at all, and in both cases the candidates were lost. A trace
could then end with `complete: true` at a declaration that runs nothing. Once a run had seen one implementation, the
map showed that one alone, as if the static analysis had known no other.

## Decision

- **A candidate is not a link.** `edge_view.undecided` reads what the static analysis leaves open at a call: the
  destinations it names, the reason and the tool. `flows.link_facts` keeps one record per call in `undecided`, beside
  `edges` and `gaps`, with `confidence: "uncertain"` and the `candidates`. A contract with no known implementation has a
  record with no candidates, also when only the lexical resolver read the call. The link to the declaration stays,
  because it is proved. A contract of a package gives no link, and the one project implementation the analyzer names is
  a candidate: the body that runs can be the package's own.
- **With no implementation known, a call is open only where the declaration leaves the body to another.** That is any
  declaration without a body (a method of an interface or a trait, an abstract or a native method, a C prototype, a Go
  function written in assembly), a function of a Python stub, a Python abstract method, and a method of a
  `typing.Protocol` whose body mypy calls trivial (a docstring, `pass`, `...` or `raise NotImplementedError`). The names
  `Protocol` and `abstractmethod` count when the file's imports lead to `typing` or `abc`, so a class of another library
  called `Protocol` does not. A call that builds a class or an enum variant reaches the thing it builds.
- **Any other method with a body is a definition**, whatever its class derives from. A call of it is open only where the
  analyzer names an override. A `super()` call of a Python abstract method that has a body stays open, although it runs
  that body.
- **A path that meets an open call says so.** `flows.trace`, `flows.investigate` and the path cards read the gaps and
  the open calls together (`flows.open_links`). A trace lists the call among its gaps, is not `complete` and does not
  enter a candidate. An investigation follows each candidate at the cost of one uncertain step.
- **A run closes nothing.** An observed destination is a link of its own, with the origin `osservato`. The open record
  stays as the static analysis left it, with the observed candidate still in it. A call only runs answer has no static
  alternative and no record.
- **The project's gap list does not repeat them.** An open call appears in the flows that reach it, and the links
  overview counts them (`undecided_count`).
- **A write below an open call names it.** The list of writes with no proved entry gives the open call as the place
  where the path stops, instead of saying that no path has evidence. Below several open calls it names the first.

## Alternatives considered

- One `uncertain` link per candidate: rejected. A method with many implementations would add as many links for one
  call, test doubles included, and a reader could count them as calls.
- The same records in the project's `gaps`: rejected. Every call of an interface would become missing information of the
  whole project and hide the few gaps a person can act on.
- Remove the candidates other than the one a run saw: rejected. A run documents one path and says nothing of the others.

## Consequences

More traces are incomplete than before, wherever they pass through a contract. That is what the evidence supports. An
open call no entry reaches stays in `flow-links.json` and in the edge view, and the map does not show it. A tool cuts
the gaps of a trace at its `limit`, as it cuts the links: the budget stop and the conflicts stay, and `gap_count` counts
all of them.

Each flow carries its own copy of the open calls it reaches, so the envelope grows where many entries share a hub of
open calls. On the one [prepared run](../../benchmarks/minimum-product/w4.md#one-prepared-run) measured, with the indexes
of the real analyzers, it did not grow. Sharing the records between flows waits for a project that needs it.

A call no analyzer answers at all, such as a function held in a variable, is a hole and not an open call. It gives no
record here, and a trace that passes it can still be `complete`. The coverage of the language counts it.

## Evidence

- [A small graph with one call of each kind](../../tests/test_codebase_map_graph_observations.py)
- [The twenty labelled calls in the graph](../../benchmarks/minimum-product/w4.md)

## Related

- [Separate call declarations from implementation evidence](2026-12-21-separate-call-declarations-from-implementation-evidence.md)
- [Make every edge in deterministic code, mark its generators, and keep it no more certain than its nodes](2026-12-12-make-every-edge-in-deterministic-code-mark-its-generators-and-keep-it-no-more-certain-than-its-nodes.md)
- [Cite observed links as evidence that a call happens](2026-12-19-cite-observed-links-as-evidence-that-a-call-happens.md)
