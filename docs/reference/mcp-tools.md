# MCP tools reference

[← Configuration](configuration.md) · [L4 · Tools and catalogs](../README.md#tools-and-catalogs) · [Codebase Map →](plugins/codebase-map.md)

The tools and the resource of Daodan's MCP server (`daodan/core/mcp_server.py`; the operations are the methods of
`MapService` in `daodan/core/mcp_service.py`). The server's role among the surfaces is in
[Surfaces](../overview/surfaces.md#mcp-server); terms are in the [glossary](../concepts/glossary.md). The code
registers the tools as one flat list: the sections below follow the six groups of that page. Runs, the analysis
store, the working run and the published run are in the [data model](../concepts/data-model.md); the delivery, the
phases and the cards are in the [Codebase Map plugin](plugins/codebase-map.md).

## Server

| Property | Value |
|---|---|
| Server name | `codebase-map` |
| Transport | stdio |
| Tools | 30 [registered tools](../../daodan/core/mcp_server.py) named `codebase_map_<name>` (17 read-only, 13 writing) |
| Resource | `daodan://project/live` |
| Start | `daodan mcp`; the flags `--project`, `--store`, `--allow-tools` and `--hook` are in the [CLI reference](cli.md#daodan-mcp) |

- **Binding.** One server serves one project folder and one analysis store, fixed when it starts. Every path a tool
  takes is relative: to the project, or to the run or its snapshot folder where the parameter says so. A path outside
  it, or through a link, is refused.
- **`--allow-tools`.** Only the named tools are registered with the client. An empty list or unknown name prevents startup.
- **Read-only or writing.** Each tool carries the MCP annotation `readOnlyHint` (true or false) and
  `openWorldHint` false. "Writing" means that the tool can write to the analysis store or to Daodan's own records; no
  tool writes a source file of the project.
- **Run ids.** `run_id` is lowercase letters, digits and single hyphens, at most 128 characters, and not a Windows
  device name. The run `working` is the working run that follows the published run; it has no analysis documents and
  no phases.
- **Progress.** Each call reports progress 0 when it starts and 1 when it ends without an error.

## Results, masking and errors

**Result.** A tool returns one JSON object: the operation's own record, with no common envelope. Most records carry
`run_id`.

**Refresh gate.** A tool marked *gated* below answers from the snapshot only while the snapshot matches the source.
For the working run and the published run, when it does not, the result is this record in place of the answer (it is
a result, not an error):

| Key | Value |
|---|---|
| `state` | `needs_refresh` |
| `run_id` | the run asked |
| `reason` | why: the files that changed, or the state of the last refresh |
| `action` | what to run, then to query the run `working` |

**Masking.** Every result, every error message and the resource pass through the secret check
([Secrets and masking](../architecture/services/secrets-and-masking.md)).

Source reads apply an earlier check. A private environment file, or an example that fails verification,
returns numbered lines without their text and a note. Allowing a program to read a key in Kiri does not
give the MCP client access to the value. The table describes the final check on the response.

| Case | What the client receives |
|---|---|
| No secret found | The result unchanged |
| A secret found | The same JSON shape with the secret replaced, plus `masked_secrets`: the number found |
| The response cannot be verified or redacted without changing its shape | `{"status": "withheld", "error": "Project content withheld: the secret check could not verify the response."}` |

**Errors.** A failed call is an MCP tool error whose text is the message; the session continues.

| Failure in the operation | Error text |
|---|---|
| An invalid argument, a refused path, a missing run or file, a busy project (`ValueError`, `OSError`, `TypeError`, `KeyError`) | The operation's message, masked |
| Any other failure | `internal error in <operation>: <exception type>` |

Errors common to every tool that takes `run_id`: an invalid id; `run does not exist in the bound project: <id>`; a
run whose state or snapshot does not match the project it is bound to.

## Resource

| URI | Content | Updated |
|---|---|---|
| `daodan://project/live` | JSON `{"events", "next_cursor", "has_more"}`: the first 50 events of the store's live record, from its start (hook refreshes, run events, explorer requests); `{"error"}` when it cannot be read | The server sends a resource-updated notification after `create_run`, `modules`, `index`, `checkpoint`, `publish`, `stop`, `ui_requests` and `ui_done` |

## Runs and their life cycle

When `create_run` or `index` starts a pass, omitting `run_commands` uses saved choices or preselection.
Use [`run_commands="none"`](../overview/safety-model.md#what-runs-by-default) to skip tests and app launches.

The status record, returned by several tools below, has these keys:

| Key | Content |
|---|---|
| `run_id`, `project_root` | The run and the bound project |
| `state` | The run's `state.json` |
| `check` | The delivery check (`missing`, `empty`, `unexpected`, `invalid_inherited`, `stale`, `undocumented_added`, `not_yet_produced`, `coverage_gaps`, `first_incomplete_phase`, `invocation_complete`, `complete`, `may_publish`, `mode`, `run_id`), or null when the run declares no delivery |
| `source_available` | False when the run's target is missing; then `check` is null and `check_unavailable` says why |
| `engine`, `progress`, `plan`, `egress` | Only in the full form: the state and coverage of the background pass, the last count of a step with `within`, what goes on in its container (`phase`, `root`, `at` when it began, and `unit`, `done`, `total` and `moved`, when that count last moved, where the tool says [how far it is](../architecture/analysis-playbook.md#report-the-progress-of-a-tool)), the plan (steps, policy, actions, gaps) and the hosts that wait for an approval |

| Tool | Kind | Parameters (type, default) | Returns | Errors of its own |
|---|---|---|---|---|
| `codebase_map_scope` | read-only | `target` (string, `"."`) | `target`, `files`, `sets`, `languages`, `scope`, `project_root` | A target that does not exist or lies outside the project or inside the analysis store |
| `codebase_map_create_run` | writing | `target` (string, required); `run_id` (string, required); `depth` (`"full"` or `"lite"`, `"full"`); `critical` (boolean, false); `comments` (boolean, false); `docs_only` (boolean, false); `phase` (integer or null, null; 1 to 6); `stop_after` (integer or null, null; 1 to 6); `format` (`"sqlite"` or `"json"`, `"sqlite"`); `engine` (boolean, true); `run_commands` (`"none"`, `"preselected"` or `null`, default `null` for saved choices or preselection) | The full status record | `run already exists…`; `stop_after` with `phase` or `docs_only`; `docs_only` with `phase`; the run id `working` |
| `codebase_map_runs` | read-only | none | `runs`: one status record per run, without the full-form keys, with `readable` true, or `{"run_id", "readable": false, "error"}`; `registry`: the store's registry or null | |
| `codebase_map_status` | read-only | `run_id` (string, required) | The full status record | |
| `codebase_map_checkpoint` | writing | `run_id` (string, required); `phase` (integer, required; 0 to 8); `event` (`"phase_started"`, `"phase_completed"` or `"blocked"`, required); `message` (string, `""`; at most 10000 characters) | The status record without the full-form keys | The run is not in progress; the phase is not selected for this invocation; on `phase_completed`, the phase's declared outputs are missing, empty or stale; the run id `working` |
| `codebase_map_events` | read-only | `run_id` (string, required); `after` (integer, 0); `limit` (integer, 100; 1 to 1000); `pipeline_after` (integer, 0) | `run_id`, `events`, `next_cursor`, `has_more`, and `pipeline`: `{"events", "next_cursor", "has_more"}` of the analysis pipeline's own journal | A cursor ahead of its journal |
| `codebase_map_resume` | writing | `run_id` (string, required); `phase` (integer or null, null; 1 to 7) | The status record without the full-form keys | A published run; a missing target; the run id `working` |
| `codebase_map_stop` | writing | `run_id` (string, required); `reason` (string, required, not blank) | The full status record. The run becomes `partial` and its background pass is ended | A published run; a blank reason; the run id `working` |
| `codebase_map_publish` | writing | `run_id` (string, required) | `published` (true), `run_id`, `mirror` and [`project`](../specs/project-file.md#recording-a-published-run). Check `project.state` before opening `project.path`. A recording failure leaves the run published. | `Publication refused: {…}` with the delivery check; a missing target; the run id `working` |

## Navigate and read

To save tokens, start with `codebase_map_search` for names and line ranges. Follow a connection with
[`codebase_map_trace`](#flows-and-the-system-map), then use `codebase_map_read` for the relevant
symbols or lines. For an edit, [request a context packet](#before-and-after-an-edit) and inspect its
budget and gaps before asking for more code.

| Tool | Kind | Parameters (type, default) | Returns | Errors of its own |
|---|---|---|---|---|
| `codebase_map_security` | read-only, gated | `run_id` (string, required) | `run_id` and the [dependency recheck](../architecture/services/security.md) against the current local catalog. Inspect feed age, package sources and coverage gaps. A version match alone does not establish execution. | |
| `codebase_map_stack` | read-only, gated | `run_id` (string, required); `module` (string or null, null; at most 1000 characters) | Without `module`: `run_id`, `schema`, `technologies`, `modules`, `units`, `configured_services`. With it: `run_id`, `module`, `resolved_technologies` | `unknown module in run <id>: <module>` |
| `codebase_map_outline` | read-only, gated | `run_id` (string, required); `path` (string or null, null); `pattern` (string or null, null; at most 1000 characters); `limit` (integer, 100; 1 to 1000) | `schema`, `root`, `target`, `scope`, `inventory`, `items` (each `path`, `symbol`, `kind`, `start`, `end`, `span_precision`, `language`, `status`, `lines`, `parser_notes`), `matched`, `truncated`, `run_id` | A path that is not in the inventory |
| `codebase_map_graph` | read-only, gated | `run_id` (string, required); `paths` (list of strings or null, null); `hops` (integer, 2; 1 to 3); `limit` (integer, 100; 1 to 1000); `engine_store` (string or null, null: `snapshot/engine-edges.sqlite` of the run) | `schema` (`xray/source-graph/v1`), `root`, `target`, `scope`, `inventory`, `manifest_digest`, `query`, `totals`, `truncated`, `calls`, `declarations`, `imports`, `coverage`, `diagnostics`, `run_id`; for a SQLite snapshot also `edge_view`, `requests`, `notes` | A path that is not in the inventory; an `engine_store` that is not an engine SQLite file inside the run |
| `codebase_map_modules` | writing, gated | `run_id` (string, required); `query` (string or null, null; at most 1000 characters); `refresh` (boolean, false); `brief` (boolean, false); `limit` (integer, 10; 1 to 100); `proposals` (list of objects or null, null); `replace_proposals` (boolean, false) | With no option: `run_id`, `graph_state`, `state`, and for a fresh or stale graph `binding`, `coverage`, `changes`, `modules`, `edges`, `gaps`, `notes`. `query`: the candidates for the name. `brief`: what a model needs before proposing. `proposals` alone: `schema`, `manifest`, `accepted`, `modules`, `graph`, `changes`. Each with `run_id` | An invalid proposal record |
| `codebase_map_search` | read-only, gated | `run_id` (string, required); `query` (string, required; at most 16384 characters); `anchors` (list of objects or null, null; at most 100); `limit` (integer, 20; 1 to 100) | `schema`, `document_digest`, `exact`, `exact_total`, `exact_truncated`, `ambiguous`, `matched`, `returned`, `truncated`, `limit`, `gaps`, `ranking_policy`, `capabilities`, `results` (each `entity_id`, `kind`, `path`, `start_line`, `end_line`, `signatures`, `provenance`, `score`), `run_id`, `index_state`. An index that is not fresh gives no results and a gap that names `codebase_map_index` | |
| `codebase_map_index` | writing | `run_id` (string, required); `check` (boolean, false); `break_lock` (boolean, false); `targets` (list of strings or null, null; 1 to 1000 paths); `run_commands` (`"none"`, `"preselected"` or `null`, default `null` for saved choices or preselection) | The index state (`index`, `manifest`, `state`, `reason` or `documents`, `action`), `engine` (the state of the background pass and its coverage per language), `run_id`, and with `targets` a `targets` list (each `path`, `file`, `language`, `state`, and when fresh `edges` and `holes`) | `targets` on a run other than `working`; `check` with `run_commands="preselected"`; a target outside the run's target |
| `codebase_map_read` | read-only, gated | `run_id` (string, required); `requests` (list of objects, required; 1 to 1000). A request has `path` and any of `symbols`, `ranges`, `full_file`, `context` | `schema`, `root`, `target`, `scope`, `inventory`, `files` (each `path`, `raw_hash`, `hash`, `status`, `parser_profile`, `parser_notes`, `notes`, `blocks`), `metrics`, `run_id` | A source that changed since the snapshot; an unknown symbol; a result over 4000000 characters |
| `codebase_map_artifact` | read-only | `run_id` (string, required); `name` (string, required) | `run_id`, `name`, `content`, `bytes`, `truncated` (true past 2000000 bytes), `sha256` | `artifact is not declared by this run`; `declared artifact has not been delivered`; the run id `working` |

## Flows and the system map

`codebase_map_flows` is writing and gated. It answers one question per call: more than one of `brief`, `map`,
`about`, `start`, `entry_offset`, `shape_offset`, the path parameters, `effect_offset`, `trace_decision` and
`next_question` is an error. The meaning of flows, links and levels is in
[Flows and links](../concepts/flows-and-links.md) and [Map model](../concepts/map-model.md).

| Parameter | Type, default | Meaning |
|---|---|---|
| `run_id` | string, required | The run |
| `rules` | list of objects or null, null | Record the project's link rules |
| `start` | string or null, null | A node: `file::symbol`, `store:name/key` or `module:name`; at most 1000 characters |
| `direction` | string, `"from"` | `from`, `to` or `through` |
| `level` | string, `"codice"` | `codice` (symbols), `moduli` (modules), `dati` (store accesses) or `persone` (user actions) |
| `limit` | integer, 100 | 1 to 1000 |
| `card` | object or null, null | `{name, type, text}`: the card of the flow at `start`; needs `start` and direction `from` or `to` |
| `brief` | boolean, false | Return the system brief, the map format and the areas |
| `map` | object or null, null | Record a system map proposal |
| `about` | string or null, null | An area, a flow or a node of the system map; at most 200 characters |
| `levels` | list of strings or null, null | With `about`: one or more of `persone`, `logico`, `dati`, `codice`, `fisico` |
| `entry_offset` | integer or null, null | Page through the unclassified entry candidates |
| `shape_offset` | integer or null, null | Page through the unknown forms |
| `shape_answers` | object or null, null | Classify the rows of the unknown forms |
| `trace_offset` | integer or null, null | Page through the path cards |
| `trace_id` | string or null, null | Read one path card; 1 to 200 characters |
| `trace_decision` | object or null, null | Record a decision on a path |
| `next_question` | boolean, false | Return the next card to review |
| `effect_offset` | integer or null, null | Page through the writes with no proven path from an entry |

| Call | Returns |
|---|---|
| No recorded rules and none given | `status` `needs_rules`, `run_id`, `shapes`, `format`, and `technologies` (with `technologies_remaining` and `technologies_lookup` when cut, or `technologies_unavailable`). `blocked` when the pre-map is missing, stale or unreadable: its cause and remedy, as no rule could be applied |
| Rules recorded, no `start` | `status` `ok`, `run_id`, `entries`, `entry_count`, `routes`, `stores`, `store_count`, `gaps`, `gap_count`, `undecided_count`, `unmet_rules` (the recorded rules that match nothing in the code, whole, at most `limit`), `unmet_rule_count`, `external`, `source_gaps`. See [A rule that matches nothing](../concepts/flows-and-links.md#a-rule-that-matches-nothing) |
| `start` with `from` or `to` | `status` `ok`, `run_id`, the flow with `edges` and `edge_count`, and `card` (`name`, `type`, `text`, `fresh`, `changed_files`, `evidence_changed`) when one is kept |
| `start` with `through` | `status` `ok`, `run_id`, `entries`, `entries_count`, `incomplete_entries`, `incomplete_entries_count` |
| `brief` | `status` `ok`, `run_id`, `brief`, `truncated`, `steps`, `areas`, `format`. With no recorded rules: the `needs_rules` record above with `brief`, `truncated` and `steps` added |
| `map` | `status` `ok`, `run_id` and the report of the proposal: the evidence accepted and refused, the incomplete flows and the coverage |
| `about` | `status` `ok`, `run_id` and the answer for the name; with `levels`, the flow at those levels. With no recorded map: `status` `no_map` and `reason` |
| The paging and decision parameters | `run_id` and the page or the record |

Errors of its own: an unknown `direction`, `level` or `levels` value; `levels` without `about`; a `card` whose lines
do not cite a step of the flow; rules that do not validate.

`codebase_map_trace` is read-only and gated: one flow from a node, for a reader that records nothing. It follows the
links the recorded rules give, and the snapshot's alone before any rule, so it never answers `needs_rules`.

| Parameter | Type, default | Meaning |
|---|---|---|
| `run_id` | string, required | The run |
| `start` | string, required | A node: `file::symbol`, `store:name/key` or `module:name`; at most 1000 characters |
| `direction` | string, `"from"` | `from`, `to` or `through`; with `uncertain`, `from` or `to` |
| `level` | string, `"codice"` | As for `codebase_map_flows`; with `uncertain`, `codice` |
| `limit` | integer, 100 | 1 to 1000: the links and the gaps listed; with `uncertain`, the links kept, cheapest first, and the gaps listed |
| `uncertain` | boolean, false | Also follow the alternatives a trace stops at ([Investigating uncertain paths](../specs/proposed/uncertain-paths.md)) |

| Call | Returns |
|---|---|
| `from` or `to` | `status` `ok`, `run_id`, the flow with `edges` and `edge_count`, and no card |
| `through` | `status` `ok`, `run_id`, `entries`, `entries_count`, `incomplete_entries`, `incomplete_entries_count` |
| `uncertain` | `status` `ok`, `run_id` and the investigation (`schema` `daodan/investigation/v1`): `nodes`, `edges` each with `uncertain_steps` and, where uncertain, its reason in `uncertain`, `gaps` and `gap_count`, `files`, `outside_boundary`, `stopped`, and `cut` when the limit left links out. It has no `complete` |

Errors of its own: an unknown `direction` or `level`; `uncertain` with `through` or with a level other than `codice`.

The links overview and trace responses include `source_gaps` up to `limit` and the full
`source_gap_count`. Read these separately from the gaps reached on the path. For both tools,
ordinary `from` and `to` traces return [`evidence_summary`](../concepts/gaps.md#reading-a-trace-in-the-app-or-mcp)
before grouping or paging. `complete` concerns the search. Check `observed_steps` separately
and correlate effects before claiming that a request completed.

## Before and after an edit

| Tool | Kind | Parameters (type, default) | Returns | Errors of its own |
|---|---|---|---|---|
| `codebase_map_context` | writing | `run_id` (string, required); `request` (object, required); `recipient` (object, required); `out` (string, `"context"`: a folder beside the snapshot); `cursor` (string or null, null); `base_run_id` (string or null, null); `embedding_result` (string or null, null) | The written packet's `path`, `sha256`, `status`, `counts`, `budget` and `input_digest`, `cursor_path`, `cursor_sha256`, `map_slice_path`, `map_slice_sha256`, `gaps` (a count), `dispatch_gap`, `run_id`, `cursor` (relative to the run) | A `base` in the request without `base_run_id`; an embedding receipt outside the snapshot folder; the run id `working` |
| `codebase_map_edit_impact` | read-only, gated | `run_id` (string, required); `targets` (list of strings, required); `neighbors` (integer, 20; 1 to 200); `history` (integer, 5; 1 to 200); `include_source` (boolean, true); `hops` (integer, 1; 1 or 2); `include_neighbor_source` (boolean, false); `include_slices` (boolean, false); `budget_chars` (integer, 120000; 1000 to 4000000); `engine_store` (string or null, null) | `schema` (`daodan/edit-impact/v2`), `edge_view`, `freshness_basis`, `root`, `target`, `targets`, `unknown_targets`, `truncated_targets`, `disclosure`, `budget`, `bytes`, `run_id`, and `source` and `neighbor_source` when asked | A JSON snapshot; a snapshot with no Meta-Code index; a result over 4000000 characters |
| `codebase_map_symbols_at` | read-only, gated | `run_id` (string, required); `requests` (list of objects or null, null; each `{path, ranges: [{start, end}]}`, at most 100 requests and 100 ranges); `base_run_id` (string or null, null); `diff` (string or null, null; at most 4000000 characters) | Ranges: `schema`, `mode` (`ranges`), `candidate`, `results`, `summary`. Diff: `schema`, `mode` (`diff`), `base`, `candidate`, `hunks`, `summary`. Each with `run_id` | `requests` with `diff`; `diff` without `base_run_id`; `base_run_id` without `diff` |
| `codebase_map_stale_callers` | read-only, gated on the candidate | `run_id` (string, required); `base_run_id` (string, required); `limit` (integer, 100; 1 to 1000); `base_engine_store` (string or null, null); `candidate_engine_store` (string or null, null) | `schema`, `freshness_basis`, `lexical_callee_drift`, `engine_callee_drift`, `edge_views`, `base`, `candidate`, `changed`, `edit_impact`, `validation_impact`, `do_not_touch`, `components`, `incompatible`, `unavailable_edge_kinds`, `summary`, `run_id`, `base_run_id` | A JSON snapshot on either side |
| `codebase_map_meta_query` | read-only | `run_id` (string, required); `paths` (list of strings or null, null); `symbol` (string or null, null); `freshness` (string or null, null: `fresh`, `stale_body`, `stale_interface`, `stale_callee`, `orphan` or `uncovered`); `include_history` (boolean, true); `limit` (integer, 100; 1 to 1000) | `summary`, `symbols`, `orphans`, `changesets`, `run_id` | A JSON snapshot; an unknown `freshness` |
| `codebase_map_diff` | read-only | `run_id` (string, required) | `run_id`, `files` (`added`, `removed`, `modified`), `symbols` (`added`, `removed`, `changed`), `raw_changed`, `parser_changed`, `source_available`, `unchanged` | |

## Commands

| Tool | Kind | Parameters (type, default) | Returns | Errors of its own |
|---|---|---|---|---|
| `codebase_map_set_command` | writing | `run_id` (string, required); `kind` (`"tests"`, `"starts"` or `"builds"`, required); `root` (string, required: a folder from the project's root); `argv` (list of strings, required, not empty); `port` (integer or null, null; 1 to 65535); `surface` (string or null, null: `web`, `webview`, `desktop`, `tui`, `android`, `ios` or `windows`) | `run_id`, `commands`: the project's commands after the change. The command is kept as `proposto` (proposed) | The person already set the command of that kind and folder: the assistant does not replace it |

## Explorer

| Tool | Kind | Parameters (type, default) | Returns | Errors of its own |
|---|---|---|---|---|
| `codebase_map_ui` | writing | none | `url`: the address of the explorer on `127.0.0.1`, with its token. The first call starts the server; later calls return the same address | |
| `codebase_map_ui_requests` | writing | `take` (boolean, false); `release` (list of integers or null, null) | `requests` (each `id`, `kind`: `map` or `review`, `scope`: `global`, `changeset`, `feature` or `prompt`, `text`, `state`: `pending`, `taken` or `done`, `created_at`), `taken`, `released`. `release` runs before `take` | `only a taken request can be released` |
| `codebase_map_ui_done` | writing | `request_id` (integer, required); `results` (list of strings or null, null: project-relative JSON files); `message` (string, `""`) | The closed request, with `state` `done`, `results`, `message`, `done_at` | `only a taken request can be closed`; a result file with no `findings` or `retained_findings` list |
