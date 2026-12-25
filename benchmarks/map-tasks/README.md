# The same tasks with and without the map

## Status

Prepared, not measured. The tasks, their reference solutions, the judge and the decision rule were written on
21 December 2026, before any run with a model. The comparison is activity D15.3 of the
[plan](../../docs/plans/prodotto-minimo/piano.md).

## Question

Does an agent that can ask Daodan's map solve the same task as well as an agent that can only search and read files,
and with how many fewer tokens, once the first indexing is counted?

[context-retrieval](../context-retrieval/README.md) compared ways to search with one another. Here the map is
compared with its absence.

## Component

| Part | Code |
| --- | --- |
| The tools the agent may ask | `daodan/core/mcp_server.py`, started with `--allow-tools`: `codebase_map_search`, `codebase_map_outline`, `codebase_map_graph`, `codebase_map_trace`, `codebase_map_edit_impact`, `codebase_map_read` |
| Their answers | `daodan/core/mcp_service.py`, `daodan/core/retrieval.py` |
| The first indexing | `MapService.create_run` and `daodan/core/pipeline/` (`run`, with `run_commands="none"`) |

## Tasks

The project is `linkding` (MIT) at `27b7303baf41bb28babc610ac8eaa486e1ddfab5`, the commit of `examples/linkding`: 442
files, a Django application. [`tasks.json`](tasks.json) holds the exact requests. The reference solutions are in
[`reference.json`](reference.json), with the line of each call, and in [`edit.patch`](edit.patch). They were written
from the source, never from an answer of Daodan.

| Task | Request | Reference | What a wrong answer misses or adds |
| --- | --- | --- | --- |
| `callers` | Who calls `query_shared_bookmarks` directly | 6 functions in 4 files | Four feeds override `get_query_set`, and only two of them call it. A method that calls `query_shared_bookmark_tags` is not a direct caller. A comment names the function |
| `impact` | Who can reach `get_tags` of the automatic tagging | 10 functions in 5 files, up to 4 calls away | The views reach it through `form.save()`, one of many `save` in the project. The importer also creates bookmarks and does not reach it |
| `edit` | Rename `create_html_snapshot` of the background tasks | 16 lines in 5 files | A view and a form field have the same name and must keep it. Four tests patch the function by a string, which a search for calls does not show |

### Correctness

[`check.py`](check.py) decides. A run is solved or not solved, with no partial credit and no person.

- `callers` and `impact`: the names in `answer.json` are exactly those of the reference. The verdict lists the missing
  and the extra ones.
- `edit`: the copy the agent leaves is the same project as the one the reference patch leaves. Every Python file has
  the same syntax tree and every other file the same bytes, so layout and comments are free. The request fixes
  everything else, therefore only one result is right. The verdict lists the files that differ.
- An answer that is absent, cannot be read or does not apply is not solved, with its cause.

```sh
python benchmarks/map-tasks/check.py callers ANSWER.json
python benchmarks/map-tasks/check.py edit ANSWER.patch --project CLONE
uv run --no-project --with pytest --with jedi==0.20.2 python -m pytest benchmarks/map-tasks -q
```

The tests judge the references, empty answers and wrong ones. They also derive the references a second time with
Jedi, which reads the source without running it: its callers are those of `reference.json`, call by call, and its
rename is `edit.patch` without the four strings. None of this runs the project.

**Left for Kiri.** The project's own tests have not run on the reference edit. In the VM that builds the index, and
before any session, `uv run pytest bookmarks/tests/test_bookmarks_tasks.py bookmarks/tests/test_bookmarks_service.py
bookmarks/tests/test_bookmark_action_view.py` runs in Daodan's container on the pinned commit, then with `edit.patch`
applied. Both must pass with the same number of tests, otherwise the task is rewritten before any measure. One run is
enough: a solved answer is the same program as the reference.

## Method

Two arms, and one difference between them.

| | `plain` | `map` |
| --- | --- | --- |
| Folder | A fresh copy of the checkout, with no `.daodan/` | A fresh copy of the checkout with the indexed run `tasks` |
| Prompt | `context`, the task, `answer` | `context`, `map`, the task, `answer` |
| Tools | Read, Grep, Glob, Edit, Write | The same, and the six map tools above |

Every copy, of both arms, stands at the absolute path where the index was built: a run of Daodan is bound to that
folder, and in any other every map tool answers `snapshot and state target bindings differ`. So the copies replace
one another at that path, or each session has a machine of its own.

The prompt joins those texts of `tasks.json` with an empty line between them. `edit` has no `answer`: its answer is
the diff of the copy. The launcher makes it after the session with `git add -A -- . ':(exclude).daodan'` and
`git diff --cached --binary COMMIT`.

Fixed for every run:

| Parameter | Value |
| --- | --- |
| Models | The Janura model (`janura-bench`) and Sonnet (`openrouter-sonnet`), profiles of `.mukade/endpoints.json`: the two models to test on (the owner, 18 and 22 December 2026) |
| Context limit | 131,072 tokens for both models, the smaller of the two windows, and 16,384 tokens of output for each request |
| Agent | Claude Code at the version `review-recall/modal_review.py` pins, one `claude -p` session, no subagent, no shell, no web, no settings or plugin of the project |
| Limits of a run | 60 turns and 1,500 seconds, as in the end-to-end gate of `context-retrieval` |
| Runs | Three for each model, task and arm, 36 in all, the two arms alternating. On Janura the six runs of a task stay in one day, inside the [gateway's hours](../../.mukade/README.md) |
| Daodan | One commit for all the runs, written in each record |

The agent has no shell, so no code of the project runs outside Daodan's container. This folder never enters the
machine of the sessions: it receives the checkout, the index and the prompt. The index is built once, in a VM with
Kiri, and serves every `map` run. Before each `map` session `codebase_map_index` with `check=true` must say `fresh`
in its copy, for the search index and for the calls. The map is not indexed again during a run.

No launcher exists yet. D15.3 writes it and tries each profile with one request before it pays for the index. A model
that does not answer there is not measured, and no other takes its place.

### What is counted

Every count comes from the session's `stream-json` events or from the pipeline, never from what the agent says.

| Count | How |
| --- | --- |
| First indexing | Seconds from `create_run` to the end of the pipeline, and for each step. Size of the run's folder. Price of the VM for those seconds. It spends no model token |
| Requests | The distinct `message.id` of the `assistant` events |
| Tokens | `modelUsage` of the last `result` event: input, cache read, cache creation and output, apart and summed. The answers of the tools are inside the input of the next request. A run stopped by its time has no `result`: the sum of its requests' `usage`, a lower bound |
| Reads | The `tool_use` blocks for each tool name, files and map apart, with the characters of their `tool_result` |
| Failed attempts | Calls whose `tool_result` has `is_error`. Map answers that are a gap or ask for a refresh. Runs not solved, with the cause and the tokens they spent |
| Time and cost | Seconds of the session. The four token counts at the endpoint's list price of the day, written in the record. Janura has no list price: its runs have tokens and seconds, and no cost. The cost Claude Code prints is not used: it prices a model it does not know as Opus |

A run is invalid when the gateway failed, another model answered, the tools of the `init` event are not those of its
arm, the map's server did not connect, or the map refused its own run (`fresh` was not said, or a tool answered that
the bindings differ). It is repeated alone and stays in the report with its cause and cost. The
third invalid run closes that cell as not measured. A run refused outside the gateway's hours is started again inside
them and is not one of the three.

## Decision rule

Written on 21 December 2026, before any measure. It follows the
[method of the product brief](../../docs/product-brief.md#come-misurare-il-risparmio-di-token). Each pair of a model
and a task gets one outcome from its three runs in each arm:

| Outcome | When |
| --- | --- |
| Saves | All six runs are solved, every `map` run used fewer tokens in total than every `plain` run, and the median cost of `map` is not higher. On Janura, which has no list price, the tokens decide alone |
| Costs more | All six runs are solved and every `map` run used more tokens than every `plain` run |
| No difference shown | All six runs are solved, and neither of the two above |
| Solves more, or less | One arm solved its three runs and the other none |
| Not comparable | Anything else. Solved runs and tokens are reported, and no saving |

If the arms were equal, chance alone would give each of the outcomes «saves», «costs more», «solves more» and «solves
less» at most once in 20.

Daodan may say that the map saves tokens on these tasks when, with both models, at least two of the three pairs save
and none costs more or solves less. Otherwise it does not say so, and the outcomes are reported as they are.

The sentence must carry the first indexing: after how many tasks on the same commit the saving repays it, in money and
in seconds (the cost of the index divided by the median saving of a task), or that it never does. For
Janura it is said in seconds only. It holds for this
project. A general one needs the same outcome on a second project.

## Result

No run with a model. On 21 December 2026 the 19 offline tests pass (CPython 3.13.18, Jedi 0.20.2): the judge accepts
the three references and refuses every empty or wrong answer tried.

## Limits

- One Python project and three tasks. A search by name goes a long way in 442 files, so a small difference here says
  little about a large repository.
- The rename has one right result, which is what lets a program judge it. It does not measure a change that needs a
  design choice.
- The task and its answers are public. A model trained after this date may know them.
- Three runs show only a large difference.
- The model behind Janura can change from one day to the next, and nothing in an answer says so. The six runs of a
  task stay in one day for this reason, with the arms alternating. Two tasks may still have met two models.
- `impact` follows the calls written in the source. A framework's own calls are outside it, and the request says so.

## D15.2 · Common data across surfaces

On a published Python snapshot, change one function signature, refresh
and compare the shared fields on the resulting revision. Change it again
without refreshing. A current query must then ask for a refresh and return
no impact from the previous snapshot. The historical base remains usable
in a comparison. For a constrained packet, require the included evidence
and the identity and reason for each deferred item.

[The initial check](https://modal.com/apps/alfio-caprino/main/ap-KVTIod2YczVgXDDQ5rhMO4)
returned a caller comparison after an edit. Both adapters now use the same
candidate freshness check. [Six focused checks](https://modal.com/apps/alfio-caprino/main/ap-sONeq5leW2PwnZt3SfNEyf)
and [the broader suite](https://modal.com/apps/alfio-caprino/main/ap-n5Lmc5WtdB95xAQIW9y1zq)
passed (277 tests and 110 subtests, 5 skipped).

- [Search](../../tests/test_codebase_map_working_run.py) agrees in the CLI,
  MCP service and the App's actual search tool. File and symbol differences,
  symbols by range, callers and edit impact agree between CLI and MCP.
  The App uses the same service. It exposes no separate button for each query.
- [Packet limits](../../tests/test_codebase_map_context_packet.py) preserve
  the deferred block and its reason without including its content.
- [Discovery](../../tests/test_codebase_map_pipeline.py) defers the build
  and route commands to the background pass for the default CLI write, as
  on the other surfaces. A standalone CLI write retains its foreground tools.

These checks require no model. The comparison of model quality and cost
on Linkding remains a separate experiment.
