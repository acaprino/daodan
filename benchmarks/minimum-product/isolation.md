# D10.1 · Host isolation and permission checks

## Decision rule

At `1f43562d3` the [boundary](../../docs/architecture/services/container-and-egress.md) applies to every
analysis. Reject any project-created marker on the host. A missing marker proves nothing unless the test
also establishes that its input reached the intended tool. Keep a clean positive control for each tool.
A missing tool, skipped platform or unavailable container is a gap. Do not retry by launching project code
on the host. A project script may run only in the disposable Kiri copy with the authorized network policy.

## Host programs

Source inspection of process launchers and their command builders. Group repeat invocations of the same
executable by trust boundary. Paths in the evidence column are relative to [tests](../../tests/) at the
pinned revision. A line anchors a test, not a result. **D10.2** marks a missing or incomplete witness.
The language indexers, native build tools, framework CLIs and UI probes run in the container. A Python
string that constructs a script for a container does not imply a host process.

| Host tool and call site | Existing marker evidence or D10.2 work |
| --- | --- |
| Git, inventory and copy, `tree_scope`, `source_files`, `container` | `test_xray_snapshot.py` 675, 707, 731, 750, 770 for config, filters, hooks, submodules and diff drivers. `test_codebase_map_docker_build.py` 427 for the copy |
| Git, clone, saved runs and review history, `repository`, `run_store`, `review_experience` | D10.2 repeat the Git witness at each of these entry points. The inventory test covers only the shared options |
| Python parser worker, `languages/python_newer` | `test_codebase_map_python_newer.py` 98 with an interpreter for the requested grammar |
| Bundled Node and Stack Analyzer, `stack_analyser` | `test_codebase_map_host_programs.py` 760, 785, 828 separate marker construction, fixture placement and the real CLI |
| Bundled Node and npm preparing Daodan tools, `indexers/runtime`, and uv for Daodan tools in `engine_tools` | D10.2 verify isolated working directories and that the project package and local configuration have no effect on tool setup |
| Docker Compose reading environment values only, `compose_env` | D10.2 prove that only Daodan's generated configuration and staged data are read. The real model tests cover container execution |
| `rg` and `grep` in `usage_finder`, `rg` in `review_guard` | `test_codebase_map_host_programs.py` 167 and `test_senior_review_guard.py` 312 |
| Daodan Python child for CLI, MCP, detached passes, index stages and embedding worker | D10.2 cover each child with an import marker. `test_codebase_map_host_programs.py` 83 covers the memory probe alone |
| `taskkill`, `wsl.exe`, `unshare`, `nsenter` | `test_codebase_map_host_programs.py` 124, 140, 152 covers program selection, including absence. D10.2 add real platform lifecycle checks |
| Private engine daemon, client and network helper, `container` and `kiri_linux` | `test_codebase_map_kiri_linux.py` 281 and `test_codebase_map_container.py` 2035 cover lifecycle. D10.2 require the project marker on each actual platform |
| Docker CLI for library metadata, `preparation/libraries` | D10.2 cover the maintenance command separately from a normal project analysis |
| Claude, Codex, Ollama and configured MCP command, `engines` and App help | `test_codebase_map_host_programs.py` 181, 237. D10.2 exercise the actual App help and configured MCP child |
| Vago and Mukade | `test_codebase_map_host_programs.py` 253, 315, 540 for executable resolution, fake CLI and refusal |
| UI model runtime and server, `ui/remote_model`, `ui/server` | `test_ui_pipeline_and_runner.py` 76, 1169. D10.2 repeat for the server child |
| In-process masking, formatter and platform detection | `test_codebase_map_host_programs.py` 58, 571 and `test_codebase_map_host_tools.py` 38 check absence of a process or loaded project code |

## Runtime matrix for D10.2

Use harmless, per-case empty marker files and a controlled network responder. Never add a host to a
preapproved list. Inspect both the disposable copy and the original directory. Save only case ID, decision,
phase and outcome. Keep project contents and credentials out of evidence.

| Case | Expected host | Expected Kiri | Network decision | Persistent evidence and witness |
| --- | --- | --- | --- | --- |
| Inert file and authorized program | File read as data, no marker on host | Only the authorized program creates its marker in the copy | No external request | Record tool, phase and two marker observations. D10.2 pair each witness above with the positive control |
| Missing Kiri | No fallback, analysis continues where possible | No run | No connection | Record cause and skipped step. `test_codebase_map_dynamic.py` 406 and `test_codebase_map_premap_react_router.py` 524 |
| Denied host | No direct fallback | No successful connection | Explicit block wins | Retain denial and source in gaps, never add an allow entry. `test_codebase_map_egress.py` 143, 287, 328 |
| Allow once | No project-file change | First analysis may reach the approved destination. Second must ask again | Expires with analysis | Session decision, then new request. `test_codebase_map_egress.py` 77, 134 |
| Saved owner answer | Only that owner's answer in that project | Same project may reuse the choice. Other projects ask | Persist allow or block, last answer wins | Project file records author and instant. `test_codebase_map_egress.py` 61, 101, 152 |
| Stop during preparation | No running child or host marker | Stop preparation, release the lease, no test or start marker | Close proxy and expire session decisions | Preserve last phase, stop reason and cleanup. `test_codebase_map_container.py` 1399 covers failure only. D10.2 must interrupt an active preparation and verify cleanup |

This is a test inventory. None of the marker, container or network cases was run for D10.1.
