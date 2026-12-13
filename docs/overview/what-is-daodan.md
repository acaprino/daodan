# What is Daodan

Daodan builds a verifiable map of a codebase for the people and the LLM coding agents who work on it. This page covers
the problem it solves, who uses it, what it produces and what it is not. To install it, read
[Getting started](getting-started.md).

## The problem

To change or review code you did not write, you need to know which parts exist, where a request enters, which function
a call reaches and what touches a database. A person learns this by reading files. A coding agent does the same with a
search tool and a limited context. It keeps no record of what it has read, so it cannot tell a call it missed from a
call that does not exist. Text search does not follow a call through a framework, a build tool or a language
boundary.

## What Daodan does

Daodan analyzes a repository in nine fixed steps ([How Daodan works](how-daodan-works.md)). Each step uses the
official tool for what it reads:

- tree-sitter grammars for source code;
- a fork of Specfy's stack-analyser for the technologies;
- the build tools' own commands for modules;
- the frameworks' tools and OWASP Noir for routes;
- the compilers' SCIP indexers for calls;
- only when asked, the project's own tests and app, run under call recorders.

The final [dependency check](../architecture/steps/09-check-dependencies.md) also runs on static analyses.

Every fact keeps the file, and where known the line, that it comes from. Whatever no tool could establish is written as
a *gap*, with its cause and, where there is one, a remedy. Terms are defined in the
[glossary](../concepts/glossary.md). Build tools, tests and the app run only in Daodan's disposable container, never
directly on the host ([Safety model](safety-model.md)).

## Who uses it

| Who | For what | Through |
|---|---|---|
| A developer, architect or reviewer new to a codebase | Reading its modules, entry points, calls and flows, and asking questions about it | The App: Daodan's window on Windows, or `daodan app` in a browser |
| A coding agent, and the person directing it | Finding the code a task touches, reading it, checking what an edit affects, refreshing the map after each edit | The MCP server `daodan mcp`, through the Codebase Map plugin in Claude Code or any MCP client |
| A person reviewing a change with an agent | Findings that cite a file and line and face a verifier | The `senior-review` plugin |
| A script | A map of a local folder, without a server | `daodan snapshot write` |

[Surfaces](surfaces.md) describes each surface.

## What you get

**The map.** An analysis records:

- the files and their languages, and what the perimeter left out;
- the symbols, imports and call sites of each file;
- the technologies: build tools, frameworks, libraries and external services;
- the modules the build tools declare, with their test and start commands;
- the entry points, such as routes and UI handlers, each bound to its function;
- the calls resolved to their targets, `confirmed` or `uncertain`, and the call sites no analyzer resolved (*holes*);
- the links between modules and from HTTP calls to the routes that answer them. With link rules (see the example
  below), it also links the code that writes a store to the code that reads it. Flows follow these links from an
  entry point;
- the system map: named applications, screens, services and stores, proposed by a model (the App's engine, or a coding
  agent through the Codebase Map plugin) and checked against the snapshot;
- the gaps.

**Queries.** A coding agent queries the map instead of reading the tree, through up to 28 `codebase_map_*` MCP tools.
For example, `codebase_map_search` ranks symbols and files for a query. `codebase_map_read` returns source blocks
checked against the snapshot's hashes. `codebase_map_edit_impact` gives what to know before editing a symbol: its
callers, its callees and its verified source. In the App, a person asks questions in plain words to a model they have
configured. The model reads the project only through Daodan's operations.

**Review.** The `senior-review` plugin reviews files, a diff, a pull request, a document or a request in plain words. It
needs a finished map of the whole project. It composes reviewers for the object under review and anchors each finding
to a file and line. One fresh adversarial verifier checks each eligible finding, within a cost guard. The report
separates verified, contested and unverified findings and lists coverage gaps
([senior-review](../../plugins/senior-review/README.md)).

## An example

Take the small `shop/` project that [How Daodan works](how-daodan-works.md#running-example-shop) follows. It has a
Next.js front end in `web/`, a FastAPI service in `api/` and a PostgreSQL database declared in `docker-compose.yml`. To
the question "what happens when a customer places an order?", the map answers with a chain of facts. Each fact has its
source and the step that established it:

| Fact | Established by | Step |
|---|---|---|
| `POST /api/orders` enters at `web/app/api/orders/route.ts::POST` | Next.js's own `next typegen`, then the binder | 5 |
| At line 11, `POST` calls `fetch("/orders", {method: "POST"})`, an HTTP call | The TypeScript compiler's SCIP indexer, and the table `daodan/data/http-clients.json` | 6 |
| `POST /orders` is answered by `api/orders/service.py::create_order` | OWASP Noir, then the binder | 5 |
| The call and the route form one link, joined on method and path | The link join | 8 |
| `create_order` calls `session.add` and `session.commit` of SQLAlchemy | The Python SCIP indexer | 6 |
| The project uses PostgreSQL | stack-analyser, from `docker-compose.yml` | 3 |
| `pytest` in `api/` and `pnpm run dev` in `web/` can run | The build tools; offered by step 7, not run until asked | 4, 7 |

The map does not say that `create_order` writes to the database. That link needs a link rule. A model writes the
rule (the App's engine, or a coding agent over MCP), and Daodan applies it to the snapshot. Without the rule there is
no link.

For real projects, the [reference corpus](../real-cases/README.md) in `examples/` holds, for each public repository,
the map a correct analysis should give, written by hand from the source. Every node cites a line of the project. These
maps are the yardstick for Daodan's output, not Daodan's output. For example, `bank-of-anthos` has Python and Java
services that call each other over HTTP with a signed token, two databases and a load generator.

## What Daodan is not

- **Not a hosted service.** Daodan runs on your machine. The App serves its page on `127.0.0.1` with an access token,
  and the records stay on disk ([where results live](getting-started.md#where-results-live)). Daodan goes online for
  four things: to clone a public GitHub repository for the App, to download its pinned tools and images, to let a
  container step reach package registries and the hosts you approve, and to reach a model endpoint once you
  configure one.
- **Not a way to run your project on the host.** Project code runs only in Daodan's container
  ([ADR](../adr/2026-12-11-run-project-code-only-in-daodans-container.md)). On a platform without the container, the
  steps that need it end in gaps ([Getting started](getting-started.md#platforms)).
- **Not a model's guess at the architecture.** Facts come from tools. A model is used only when you configure one, and
  it writes link rules, names, descriptions and proposed commands. Daodan checks each of these before it stores them.
  A model writes no edge directly
  ([ADR](../adr/2026-12-12-make-every-edge-in-deterministic-code-mark-its-generators-and-keep-it-no-more-certain-than-its-nodes.md); the two cases where
  its output decides an edge, and how the edge says so, are in the [safety model](safety-model.md)). A command a model
  proposes runs only after a person confirms it
  ([ADR](../adr/2026-12-05-let-code-gather-facts-the-model-judge-and-only-a-person-confirm.md)).
- **Not a proof of runtime behavior.** Static analysis does not prove what runs. Observed calls exist only where the
  project's tests or app ran in the container. Code that no test executed keeps its static status: it is not read as
  never called.
- **Not a correctness verdict.** The map describes the code. Judging it is the job of the `senior-review` plugin, whose
  findings each cite a file and line.
