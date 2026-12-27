# What is Daodan

[← Project introduction](../../README.md) · [L1 · Overview 1 of 2](../README.md#l1--overview) · [How Daodan works →](how-daodan-works.md)

Daodan gives you and your coding agent a map of a project. Pick a starting point, follow the connections and
open the source behind each one.

**A customer placed an order. Where would you look if it never appeared?** In our example shop, the web app
forwards the order to a server. The map shows you the function to inspect.

```text
Web app receives the order  →  sends POST /orders  →  server calls create_order
```

The request matches one handler, `create_order`. You can open that function and see the calls it makes to save
the order. Whether this customer's order reached the database is still an open question.

**[How did Daodan find the handler? →](how-daodan-works.md)**

Or [inspect the evidence](#an-example) and [try it on your own project](surfaces.md).

## The problem

Searching for `create_order` finds its definition in Python. The web app is written in TypeScript and only
mentions `/orders`. To find both sides, you need to connect the request the web app sends to the route the
server accepts. That connection matters when you change the route, debug a missing order or review a change.

For an AI agent, the same connection can **save tokens**. It can ask for the lines that send `POST /orders`
and the body of `create_order`, then use the [map](../reference/mcp-tools.md#before-and-after-an-edit)
to find the next caller without reading both files again.

## What Daodan does

Daodan reads the project and connects the parts it can match. Each connection is a **link**. Following links
from a starting point gives you a **flow**. The map cites the file and, when known, the line behind a fact.

If two handlers match equally well and Daodan cannot tell them apart, it records a **gap**. You can inspect
both candidates. The trace stops at that choice and can continue along other branches.

Daodan looks for build, test and start commands in the project and its tools. With AI enabled, the model
can build on those findings. For example, it can pair a launch script with an argument documented only in
the README. You may see fewer commands with AI off.

You can run tests or the app in Daodan's [container](safety-model.md). You choose which AI suggestions
to run. Daodan records what happened, such as whether the intended service answered a request.

The [dependency check](../architecture/steps/09-check-dependencies.md) also works without running tests or the app.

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

Here is the evidence behind the order above. The [shop](how-daodan-works.md#running-example-shop) has a Next.js
front end in `web/`, a FastAPI service in `api/` and a PostgreSQL database declared in `docker-compose.yml`.
Read the first column for the facts and the other two to find out how Daodan established each one.

| Fact | Established by | Step |
|---|---|---|
| `POST /api/orders` enters at `web/app/api/orders/route.ts::POST` | The list of routes `next build` itself starts from, then the binder | 6 |
| At line 11, `POST` calls `fetch("/orders", {method: "POST"})`, an HTTP call | The TypeScript compiler's SCIP indexer, and the table `daodan/data/http-clients.json` | 5 |
| `POST /orders` is answered by `api/orders/service.py::create_order` | OWASP Noir, then the binder | 6 |
| The call and the route form one link, joined on method and path | The link join | 8 |
| `create_order` calls `session.add` and `session.commit` of SQLAlchemy | The Python SCIP indexer | 5 |
| The project uses PostgreSQL | stack-analyser, from `docker-compose.yml` | 3 |
| `pytest` in `api/` and `pnpm run dev` in `web/` can run | The build tools; offered by step 7, not run until asked | 4, 7 |

**Where the evidence ends.** The calls to `session.add` and `session.commit` and the declaration of PostgreSQL
are separate facts. Connecting the function to a particular store takes a [link rule](../concepts/flows-and-links.md#link-rules).
A model supplies the rule and Daodan applies it to the code. Even with that link, checking a particular order
requires evidence of the write for that order.

Continue with [how Daodan analyzes this shop](how-daodan-works.md) or see [how to read the certainty of each
link](../concepts/flows-and-links.md#how-sure-is-this-path).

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
  ([ADR](../adr/2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md)).
- **Not a proof of runtime behavior.** Static analysis does not prove what runs. Observed calls exist only where the
  project's tests or app ran in the container. Code that no test executed keeps its static status: it is not read as
  never called.
- **Not a correctness verdict.** The map describes the code. Judging it is the job of the `senior-review` plugin, whose
  findings each cite a file and line.

---

[Reading guide](../README.md#l1--overview) · [How did Daodan find the handler? →](how-daodan-works.md)
