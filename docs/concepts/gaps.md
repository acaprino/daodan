# Gaps

[← Flows and links](flows-and-links.md) · [L2 · Concepts 3 of 5](../README.md#l2--concepts) · [Modules →](modules.md)

A **gap** tells you what Daodan could not establish, why, and what might help. A missing link in the map
can mean that Daodan lacked evidence. The application may still work.

Suppose the trace of the [order request](flows-and-links.md#how-sure-is-this-path) stops before the server.
Read the reason at the call site.

- **`no handler`** means Daodan found no matching route. Compare the method and path in the request with
  the routes the analysis found.
- **`several handlers`** means more than one route matched equally well. Inspect the candidates and check
  which service the deployment uses.

In both cases you can still inspect the steps leading up to the request.

## What can I conclude?

Check three things independently before relying on a path.

1. **Scope.** Check the snapshot, profile and entry. A saved map describes that revision. Refresh it
   after a source or configuration change. Missing entry sources limit claims about *all* entry points.
2. **Search.** A `complete` trace exhausted the reachable links under its rules. A conflict, missing
   destination, boundary or budget limits the conclusion to the part reached. A gap on one branch
   leaves independently supported branches usable.
3. **Observation.** A `confirmed` link can come entirely from source. Count observed steps separately.
   A captured request shows that the client sent it. Even observations on every step can come from
   different runs. To claim an end-to-end execution, correlate the request and its effects in one run.

For example, after a dependency update, a reviewer can establish from source that a fallback renders
outside a provider. To establish a regression, check the installed version's default behaviour and
the fallback's actual imports. To claim the fallback worked in a run, exercise that error path in the
container on the same revision. A successful visit to the ordinary screen leaves that question open.

In Senior Review, leave a required check open when its evidence is missing. Name the affected
file or job, the conclusion that must wait and the evidence that would close it. A limitation outside
that check stays visible without reopening unrelated work. A filtered finding and a coverage total
are accounting information. Neither adds a gap.

## Why gaps exist

A missing tool, a refused network request or a value computed at runtime can each leave a question open.
Three design decisions explain when Daodan records a gap.

- Project code runs only in Daodan's container. Without a container, the step is a gap with its cause, never a run on
  the host ([ADR](../adr/2026-12-11-run-project-code-only-in-daodans-container.md)).
- A link joins two ends only on a shared literal key. A computed key is a gap, never a guess
  ([ADR](../adr/2026-11-27-join-flow-links-only-on-a-shared-literal-key.md)).
- An official tool with a measured defect is not rebuilt by hand: the missing fact is declared
  ([ADR](../adr/2026-11-16-declare-the-scip-clang-extern-c-gap-instead-of-building-a-patched-indexer.md)).

The other decisions are in the [ADR index](../adr/README.md).

## The record of a gap

Each producer keeps its native evidence. The map and its readers share a
[projection](../../daodan/core/flow_evidence.py) for module, entry-source and link gaps.
`reason` explains the gap, `cause` records a distinct underlying cause and `remedy` gives the next
check when one is known. `scope` identifies the affected part of the analysis. Keep the producer's
`kind`, `source`, site and alternatives when supplied. A missing remedy means the next check is unknown.

**In a step's record.** Each step writes the gaps it met into its own record, as a list `gaps`. A gap there has:

| Field | Meaning |
| --- | --- |
| `kind` | the identifier of the gap, from the code, such as `host_denied` or `tests_timeout` |
| `detail` | one sentence to read: what happened and, often, what to do |
| `remedy` | what makes the step possible, where the code knows one |
| subject fields | what the gap is about: `path`, `language`, `files`, `host`, `hosts`, `source`, `checker`, `manager` |

Only `kind` is always there. For example, a host the person refused:

```json
{"kind": "host_denied", "host": "example.org", "port": "443", "declared_in": ["package.json"],
 "detail": "example.org:443 was refused: the user blocked it or said no to it"}
```

A flow link gap can have just `site`, `symbol` and `reason`. A missing route has
`kind: unmatched_route` and a suggested check. A route call that several routes answer adds `key`, `candidates` and
`offered`. A call whose destination the analysis leaves open adds `candidates`, the `resolver` and
`confidence: uncertain`. See [Flows and links](flows-and-links.md).

**When no container can run.** The cause and the remedy travel together as the exception `container.Gap(cause,
remedy)`: for example "WSL is not installed" with the command that enables it. The plan shows the same pair under
`policy.container`.

**In the map.** The [envelope](../specs/visual-envelope.md#gaps) attaches `refs` to each project gap.
A flow and each deployment variant carry the gaps reached from that entry, with the site when known.
The same unresolved call can affect several flows. Adding those lists together would overcount it.

**In a saved project.** [Gap rows](../specs/project-file.md#gaps) retain their subject, description,
cause and remedy. Reopening restores typed context, route candidates, sites, mixed grades and profile
coverage where stored. An older file can only return what its writer kept. Analyse the revision again
to recover missing evidence.

### Reading a trace in the App or MCP

The App shows search completion and observed steps separately. In `codebase_map_trace` and
`codebase_map_flows` with a start and direction `from` or `to`, read `evidence_summary` before
interpreting the returned page.

| Field | How to read it |
| --- | --- |
| `steps` | Original steps reached before grouping or paging, including barriers |
| `observed_steps` | Steps with run evidence and no unresolved destination |
| `observed_requests` | Observed steps involving a route. Several steps can refer to one request |
| `uncertain_steps` | Steps shown as barriers. Unresolved calls without an edge appear only in the gaps |
| `gap_count` | Gap records on this trace. `gaps` lists the first ones up to `limit`. Check `stopped` and `outside_boundary` separately |

For example, `complete: true` with 4 steps and 0 observed steps means that all four links were
searched and none carries an observation. `complete` also does not count a [hole](#gap-and-hole): a call no
analyzer answers gives no gap on the trace, and only the coverage of its language shows it. A call that builds a Python
or TypeScript class ends at the class: the trace does not enter its `__init__` or `constructor`. `edge_count` is the size of the selected view before
paging. When the list is cut, the budget stop and the conflicts come first. In the links overview, compare
`gap_count` and `source_gap_count` with the respective lists to detect omitted rows. `source_gap_count` covers entry
sources, including browser data excluded because the snapshot or resolved dependencies changed. `undecided_count` counts
the calls the analysis leaves open, listed only in the traces that reach them. A complete trace of one entry cannot
prove that every entry was discovered. `through` lists entries. With `uncertain: true` the
investigation returns alternatives for inspection and makes no completeness claim.

### Where gaps are stored

| Place | What it holds |
| --- | --- |
| The manifest's metadata | files the inventory left out (`file_too_large`, `file_unreadable`) |
| `stack.json`, `premap.json`, `entry-points.json` | the `gaps` list of steps 3, 4 and 6 |
| the results of the analyzers (step 5) and of the observers (step 7) | each one's `gaps` list |
| `pipeline-events.jsonl` | each gap a step emits, as an event of kind `gap` with its step |
| `flow-links.json` | the gaps of the links, the calls left open (`undecided`), and `source_gaps` of the entry sources |
| the envelope and the `.daodan` file | the gaps of the map |

The run folder and its files are described in the [data model](data-model.md).

## Classes of gap

The identifiers below are the code's. They are representative; the full list, by step, is in
[Gap kinds](../reference/gap-kinds.md).

### No container

The container engine cannot run here, so every step that would execute project code ends without running it.
`container.unavailable` says why before anything starts: the engine is switched off, the system is one where Daodan's
engine does not run, or Linux without root. Other causes come up while starting: the engine cannot be downloaded,
the disk or the memory is too small, the engine is busy. Tests that start their own services as containers do not
run, because a run is given no container engine: `tests_need_container_engine`.

### Network refusals

The container reaches the network only through the egress proxy.

- `approval_required`: a host nobody has decided about, where no person can answer (MCP, the command line). The step
  does not start and the request stays pending. In the App the run waits for the answer instead. An analysis started
  with `--dangerously-allow-all-hosts` does not record it: the flag answers each request.
- `host_denied`: a host the person refused, or an allowed host asked at a port the proxy does not open.
- `host_unreachable`: a host the preparation was allowed to open and could not reach.
- `proxy_connections_full`: the proxy closed connections beyond its limit, so a download may be incomplete.
- `download_size_unknown`: stated by every plan; no source gives a run's download size in advance.

See [Container and egress](../architecture/services/container-and-egress.md).

### A tool missing or failed

- No tool for the language: `no-analyzer` (no call-resolution engine lists it), `no-observer` (no observer runs its
  tests).
- A tool that did not answer: `checker_failed` (stack recognition), `noir_unavailable`, `source_failed`,
  `model_failed` and `model_partial` (a build tool's or framework's model command failed, wholly or in part).
- The environment could not be prepared: `toolchain_unavailable`, `toolchain_undeclared`, `restore_failed`.
- The run started and the recorder did not hold: `recorder_failed`, `app_not_started`, `explore_failed`.

### Unresolved references

The tools ran and one fact could not be tied to another.

- A link with no single other end: the link gaps of `flow-links.json`, summed by step 8 as `routes-not-joined`.
- Two languages indexed apart whose calls are not joined: `not-joined`.
- A dependency or reference that names nothing known: `dependency_unresolved`, `reference_not_found`.
- A call site no engine answers: a *hole*, below.

### Not run because not asked or not declared

- `model_not_run`: a source's command waits for a runner and has not run.
- `no_test_command`, `no_start_command`: the project declares no command to run.
- `lifecycle_scripts_not_run`: the packages' install scripts did not run (Bun has no rebuild command).
- `ui_model_unavailable`: UI detection is a stub until a person configures an engine
  ([ADR](../adr/2026-12-11-leave-ui-detection-a-stub-until-a-person-configures-an-engine.md)).

### Limits and timeouts

- `tests_timeout`, `tests_killed`, `memory_limit_reached`: a run stopped at its time or memory limit; what ran until
  then is kept.
- `file_too_large`: a file over the inventory's size limit has no row.
- `limit`: an answer was cut at its limit and says how much was omitted.

### Perimeter and safety

- `link_outside`: a symbolic link that points outside the project, or a path that passes through a link, is left
  out of the copy the container gets.
- `output_withheld` means Daodan could not verify the text or safely remove a secret. The affected content
  stays out of the results. Check the command's exit code separately.

### Coverage of the observation

Step 8 states, per language, what the run did not show: `no-graph`, `files-missing`, `tests-not-run`,
`files-not-executed`, `not-observed`, and `observed-conflict` where an observed edge contradicts a proven one. The
last four are the runtime coverage (`RUNTIME_GAPS`).

## Gap and hole

A hole is the narrower record of step 5. It is one reference of the code, a call or a read, that the index of a
call-resolution engine does not answer. Holes are rows of the `holes` table of `engine-edges.sqlite`, each with its
file, position, `class` and `reason`. The classes are listed in `code_graph.HOLES`, such as `no-occurrence`,
`computed-callee` or `dynamic-import`; an engine's adapter may name its own cause for a position it does not answer.

| | Gap | Hole |
| --- | --- | --- |
| About | a step, a tool, a host, a file, a link | one reference at one position |
| Written by | every step | step 5 only |
| Kept in | the steps' records, the journal, the envelope, the `.daodan` file | `engine-edges.sqlite` |
| Closed by | the remedy, then a new analysis | an edge observed in a run at that site |

Holes are counted, not listed one by one as gaps: each language satisfies `sites = answered + holes`, and its coverage
is `complete` only with no hole left, otherwise `lower-bound`. A hole is no answer; it never means "this call goes
nowhere". See [05 · Call resolution](../architecture/steps/05-link-calls.md).

## How a gap reaches the person

- **The App.** The overview counts the gaps of the map as missing information. The calls screen
  lists the link gaps with site, function and reason. The plan shows each action that cannot run as `not_possible` or
  `awaiting_approval`, with the gap, its cause and its remedy; hosts are answered only here.
- **MCP.** The tools return gaps beside their answers: the plan and the engine pass's per-language coverage in the
  run's status, `gaps`, `gap_count` and `source_gaps` in `codebase_map_flows`, the module graph's gaps and each
  module's gap count in `codebase_map_modules`. A search on an index that is not fresh answers with a gap that names
  the tool to run.
- **The command line.** `daodan snapshot plan MANIFEST` prints the plan with its gaps; `daodan snapshot runtime
  RUN_DIR` prints what the dynamic step observed and its gaps.
- **The system brief.** The brief a model reads includes what a run observed, from the same runtime report
  (`pipeline.runtime`), and the `source_gaps` of the links.
- **Requests from the explorer.** The results of the requests a person sends from the explorer come back as findings
  and gaps (`ui_findings`); a result that cannot be read is a gap.

See [Surfaces](../overview/surfaces.md).

---

[Reading guide](../README.md#l2--concepts) · [Which files belong to each module? →](modules.md)
