# Serve the map through the MCP server for a harness and through the App for the rest

- **Status:** Accepted
- **Date:** 2026-12-12

## Context

[Build the codebase explorer as an original read-only viewer on React Flow and ELK](2026-11-07-codebase-explorer.md)
describes one local read-only server, with no API to read arbitrary paths, run commands or start agents. The code
has one transport, `visual.make_server`, and three servers built on it:

- `daodan visual serve` (`visual.py serve`) serves one published export: its envelope, its views
  (`visual.export_routes`) and the marks of the registry. No action and no token.
- The MCP server's `codebase_map_ui` serves the live run of the project (`visual.live_routes`, `visual.live_stream`)
  with a token, and two actions (`visual.live_actions`): `/api/requests` records a request for the host session, and
  `/api/runs` creates a run, which starts no model.
- The App (`App.serve` in `daodan/core/app.py`) serves the live routes and its own, with a token, and the actions of
  the whole product: it selects a repository and prepares its checkout, keeps and runs the chosen commands, gives a
  question to the engine, configures the engine, approves hosts, edits, opens, saves and receives the project file.

The owner's choice of 12 December 2026: the map is not served read-only. The MCP server is how a harness works with
Daodan, and the App is the full server for everything else.

## Decision

- One transport, `visual.make_server`, serves the map in three ways, each with only what its use needs:
  - **An export**, `daodan visual serve`: read-only, with no action and no token, for a run published as files.
  - **A harness**, the MCP server: the harness calls Daodan's tools, and `codebase_map_ui` opens the page of the live
    run for the person. The page may ask only for a run and for a request to the host session, which the harness
    takes and closes with its own method (`codebase_map_ui_requests`, `codebase_map_ui_done`). It runs no command and
    asks no model.
  - **Everything else**, the App: every action the product has.
- Every use holds the same protections, written once in `visual.make_server`:
  - it listens on `127.0.0.1` only, refuses a request whose `Host` is not this server, and never allows another origin;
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
  - a question goes to the engine through Mukade, only to a harness that runs with no tool
    ([Give the project's text only to a harness that runs with no tool](2026-12-12-give-the-projects-text-only-to-a-harness-that-runs-with-no-tool.md)).
- A new action goes to the App. When a harness needs it, it is an MCP tool, and the MCP page gets at most a request
  for the host session.

## Alternatives considered

- One read-only server, with every action in a command line: rejected. The App is one window, and the person acts
  from its page.
- The App's actions on the MCP page too: rejected. Under MCP the harness acts, with its own method; the page records
  what the person asks for it.
- A second transport for the servers that act: rejected. One transport keeps the protections in one place, and each
  server adds only its routes and actions.

## Consequences

- The read-only server of the earlier ADR is `daodan visual serve` alone; the rest of that ADR holds.
- An action is reviewed by where it reaches: the snapshot, a `.daodan` file, the container or the engine. An action
  that reaches anything else is a new decision.

## Evidence

- `tests/test_codebase_map_visual_server.py`: listings, traversals, links and other hosts refused; a token guards
  routes and actions; refused posts change nothing; an image takes the token in the query; the serve command answers
  without a token.

## Related

- [Build the codebase explorer as an original read-only viewer on React Flow and ELK](2026-11-07-codebase-explorer.md) (partially superseded by this decision)
- [Give the project's text only to a harness that runs with no tool](2026-12-12-give-the-projects-text-only-to-a-harness-that-runs-with-no-tool.md)
- [Approve other hosts only in the App holding the connection](2026-11-28-approve-other-hosts-only-in-the-app-holding-the-connection.md)
