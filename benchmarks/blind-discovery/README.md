# Blind discovery of the system map

## Status

Stopped. `modal_blind.py` exits before it creates a sandbox (`STOPPED`). The last measure ran one case,
`bank-of-anthos` with the model `gemini-4-hydrogen`, on Docker 29.10.0 in a Modal VM Sandbox. Docker is not Daodan's
engine ([Use only Daodan's own pinned Kiri as the container engine](../../docs/adr/2026-12-07-use-only-daodans-own-kiri-as-the-container-engine.md)),
so the figures below describe a run the product cannot make, and the scripts still install and start Docker. No ADR
decides on the result itself.

What it measured is in the product: the two prompts (`llm_orchestrator.LINKS`, `llm_orchestrator.MAP`) are the ones
the App sends (`daodan/core/app.py`), the role file `plugins/codebase-map/roles/system-mapper.md` exists, and
`codebase_map_flows` is a tool of the MCP server.

## Question

Given only a repository at a pinned commit, how much of a hand-written reference map (`examples/<case>/system.json`)
does a model recover when it can use nothing but Daodan's MCP server?

## Component

| Part | Code |
| --- | --- |
| The pipeline that prepares the run | `daodan/core/pipeline/__init__.py` (`run`, with `run_commands="preselected"`) |
| The prompts of the two sessions | `daodan/core/llm_orchestrator.py` (`SYSTEM`, `LINKS`, `ROUNDS`, `MAP`) |
| The role of the mapping session | `plugins/codebase-map/roles/system-mapper.md` |
| The tools the model calls | `daodan/core/mcp_server.py` (`codebase_map_flows` and the reading tools), `daodan/core/mcp_service.py` |
| The check of link rules | `daodan/core/flows.py` (`load_rules`, `validate_rules`) |

## Method

- **Corpus.** One project of `examples/`, at the commit of its `source.json`. Only `source.json` enters the sandbox;
  `system.json`, `graph.json`, `commands.json` and the `.daodan` file stay on the launching machine.
- **Run.** `blind_driver.py` clones the project, runs the pipeline once, then for each model restores a clean copy of
  the run and starts two separate headless sessions of `@google/gemini-cli` as the unprivileged user `runner`, in an
  empty folder, with the built-in tools excluded and only the MCP server `daodan` enabled:
  1. link rules (`LINKS`), at most `session_timeout` seconds (default 1200);
  2. the whole-system map (the role file and `MAP`).
- **Score.** `score_blind.py` compares the recorded map with `system.json` on the launching machine. Names never
  count. An internal node matches at a Jaccard similarity of at least 0.5 over its files, symbols and stores; an
  external node matches by registry id, or by position and evidence files. A flow matches by shape when at least two
  thirds of the reference nodes are present and at least half of the proposed nodes match, and as a directed flow
  when a path over proved or declared arrows joins a matched entry to a matched effect over two thirds of the
  reference nodes.
- **Parameters.** `--case`, `--models`, `--engine` and `--endpoint` (default `remote`, `janura-bench`), `--commit`,
  `--run-commands` (default `preselected`), `--session-timeout`, `--out`. On `remote` the system prompt (`SYSTEM`, the
  role file) reaches the model as Mukade's own (`--system-file`), as the App sends it; `@google/gemini-cli`, which
  Mukade does not run, gets it ahead of the prompt, as in the result below.
- **Rerun.** Not possible while `STOPPED` stands. The command was:

  ```sh
  modal run benchmarks/blind-discovery/modal_blind.py --case bank-of-anthos --models gemini-4-hydrogen \
      --out benchmarks/blind-discovery/results/bank-of-anthos-hydrogen.json
  ```

  The Gemini sessions need the Modal secret `gemini-cli` with `GEMINI_API_KEY`.

## Decision rule

None is written. The benchmark reports the scores against the reference and decides nothing.

## Result

Provenance: `bank-of-anthos` at `db35fea9`, model `gemini-4-hydrogen`, Docker 29.10.0, pipeline started
2026-12-01; file [`results/bank-of-anthos-hydrogen.json`](results/bank-of-anthos-hydrogen.json). The Modal run id
`ap-53UFwiMDqGTlpn1wDpGen5` is not in that file. The file does not record Daodan's commit.

| Part | Figures |
| --- | --- |
| Pipeline | 387.3 s, 402 files in the snapshot, 0 pipeline errors; `scip-java@0.14.2`, `scip-python@0.6.8`, `scip-typescript@0.6.2` and `stylesheet@964d8a304562` all `fresh`; Java: 1,865 sites, no holes, 0 uncertain |
| Session 1, link rules | 960.8 s, `success`, 275 tool calls (203 `read`, 43 `flows`, 12 `search`), 14.92 M tokens (1.68 M cached); 50 rules recorded: 30 `ingresso` (entry), 12 `legge` (reads), 4 `scrive` (writes), 3 `rotta` (route), 1 `attiva` (triggers) |
| Session 2, map | 670.8 s, `success`, 272 tool calls (239 `flows`, 23 `read`, 8 `search`, 2 `modules`), 8.79 M tokens (5.06 M cached); 38 nodes, 10 flows, 27 arrows; 4 flows with `reachability` `verified` |
| Whole run | 2,020.8 s |

| Score against `examples/bank-of-anthos/system.json` | `gemini-4-hydrogen` |
| --- | --- |
| Nodes found | 9 of 47 (depth 0-1: 0 of 20; depth 2: 9 of 27) |
| Nodes outside the register (`apart`) | 4 of 8 |
| Node precision | 13 of 38 (0.342) |
| Parts of depth 0-1 reached (`reach`) | 11 of 20 |
| Right node type | 7 of 13 (0.538) |
| `inside` hierarchy kept | 0 of 0 found (39 expected) |
| Flows found, directed and by nodes | 0 of 26 and 0 of 26 |
| Mean flow likeness at depth 1 (`flows_depth_1`) | 0.299 |
| Arrows proved, declared, refused | 7, 20, 0 (`proved_share` 0.259) |

## Limits

- One case and one model: no figure says how the score varies across projects or models.
- The run used Docker, not Daodan's Kiri.
- The reference map is hand-written; a node the model cuts differently (a few files of a service in place of its
  folder) scores as not found.
