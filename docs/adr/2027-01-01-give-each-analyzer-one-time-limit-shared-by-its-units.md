# Give each analyzer one time limit, shared by its units

- **Status:** Accepted
- **Date:** 2027-01-01

## Context

Each phase of a container had a limit of its own: ten minutes for the execution of a JVM build, three hours for
scip-typescript, and for Go and Rust a sum that grows with the modules. An analyzer with twenty units, or one that
repeats a run on another JDK, could add them up without an end. A stage stopped from outside said nothing of the phase
it was in, so the four projects `evidence30` cut at its own 2400 seconds had no cause.

**Example.** The shop has two Python services. The first asks for a package from a host that never answers. Without a
shared limit the second waits for the first one's whole time, and a person who stops the analysis learns only that it
was long.

## Decision

- An analyzer may work four hours in its containers (`engine_pass.TIME_LIMIT`, `container.StageTime`). It is what one
  run of scip-typescript may take, an hour to prepare and three to index. A Go or Rust project of many modules had more
  before, and now has these four hours.
- Where each unit has container runs of its own (Python projects, Java and Kotlin builds), each one still to do gets an
  equal part of what is left. What it does not use goes to the next ones, and its preparation leaves time for its
  execution, up to half of its part.
- Where the units share one run (Go modules, Rust workspaces, .NET solutions, C and C++ builds), they take the time in
  order, and the last ones may not be reached.
- The seconds a connection waits for the person are never the analyzer's.
- A phase that is cut, or that finds no time left, is a `time_limit_reached` gap with the log to read. An indexer that
  reads the sources whatever was installed still runs after a cut preparation (`despite_cut`: Python and TypeScript).
- Every phase writes its name, outcome and seconds to the engine log when it ends, and the report keeps them (`phases`),
  with Daodan's own `graph` and `store`. This survives a stage that is stopped from outside.

## Alternatives considered

- Raise the limits: a program that never ends takes the longer time too.
- A limit for the whole step: the lightest analyzer could leave nothing to the others.
- A limit for each unit alone: with many units the sum has no bound.

## Consequences

- With many units each gets less time than its phases allow, and the last ones can be cut.
- A run that a late approval would repeat is not repeated with less time left than the first one took: the first index
  stays, with an `execution_not_repeated` gap.
- Reading an index and writing the graph on the host are measured and have no limit.
- The four hours are a bound against work without an end, not an estimate. They carry no measurement of a large project.

## Evidence

- [`benchmarks/scip-indexing`](../../benchmarks/scip-indexing/README.md)
- `tests/test_codebase_map_container.py`, `tests/test_codebase_map_resolve_edges.py`

## Related

- [Read an index only when its own indexer ended, and keep every one that did](2027-01-01-read-an-index-only-when-its-own-indexer-ended.md)
- [Say how a long step goes with the figures of its container](2026-12-25-say-how-a-long-step-goes-with-the-figures-of-its-container.md)
- [Scope host decisions and waiting to one analysis](2026-12-22-scope-host-decisions-and-waiting-to-one-analysis.md)
