# List HTTP client functions in a data table keyed by the analyzer's symbol

- **Status:** Accepted
- **Date:** 2026-11-27 (the entry rule for new clients settled 2026-11-28)

## Context

A static link needs the HTTP calls of the project with their URL and method. Which library function makes an HTTP
request is a fact about the library, not about a project, and the SCIP analyzer already names the function each call
resolves to. Rules in code per client, or per way of writing a call, would be the hand-written shape rules the golden
rule forbids.

## Decision

- The HTTP clients are rows of `daodan/data/http-clients.json`, keyed as the analyzer names the function (package
  manager, package, descriptors without version), with the argument that holds the URL and where the method is read,
  both taken from the signature the package declares. `http_wrappers.CLIENTS` loads it; no client is named in code.
- `flows.link_facts` reads a call the analyzer resolves, at every sure end, to a function of the table as a point that
  asks for a route (`asked`).
- A project function that wraps a client is proved from the analyzer's data and the snapshot alone
  (`http_wrappers.report`); it proposes a `rotta` rule that is applied with no model (`applied`). A wrapper of a wrapper
  is not proved.
- A client enters the table only when at least three corpus projects call it, with its symbol read from an index an
  official analyzer wrote. Today the table holds `fetch` (TypeScript DOM lib and `@types/node`) and `requests`
  (six projects).
- A URL or method that is not a literal is a gap with its cause.

## Alternatives considered

- Calls that ask for a route only from the model's `rotta` rules, as before: dropped; without a model there was no
  HTTP edge. The model's rules now add to the table's calls.
- Add `httpx` and `axios` with `requests`: rejected by the three-project rule (one project each); both stay gaps counted
  in the backlog.

## Consequences

- Calls through `httpx`, `axios` or any other client are not linked until a measurement brings them to three projects.
- A client in another language needs its reader to declare assignment targets and mark what it cannot read, or the
  wrapper proof does not hold.

## Evidence

- [`daodan/data/http-clients.json`](../../daodan/data/http-clients.json) (`about`)
- [`daodan/core/http_wrappers.py`](../../daodan/core/http_wrappers.py) module docstring
- [`docs/backlog.md`](../backlog.md), HTTP wrapper clients under the threshold and the open parts of the wrapper proof
- [`benchmarks/project-model/README.md`](../../benchmarks/project-model/README.md), the framework gaps on the corpus

## Related

- [Find entry points with each framework's own tool first and Noir on every project](2026-11-25-find-entry-points-with-framework-tools-first-and-noir-everywhere.md)
- [Join flow links only on a shared literal key, with one link type](2026-11-27-join-flow-links-only-on-a-shared-literal-key.md)
