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

## D10.2 results on Linux

On 21 December 2026 the following checks ran from the changes on top of
`a6e1af6b8`. The [host policy](../../docs/adr/2026-12-11-keep-git-and-host-programs-from-running-code-the-checkout-names.md)
and [Kiri boundary](../../docs/adr/2026-12-07-use-only-daodans-own-kiri-as-the-container-engine.md)
still apply. No host joined an allow list.

| Test group | Positive control | Result |
| --- | --- | --- |
| Git, inventory, copy and history | A real local clone and the selected Git program's recorded commands | Clone, saved runs and review use the absolute executable with hooks and fsmonitor disabled. No project marker. |
| Parser, stack, search and helper programs | Real Stack Analyzer, parser workers, search and controlled stand-ins | No project marker. The model CLI tests use stand-ins. They send no data to an LLM. |
| npm, uv and Compose | A pinned local npm package, a uv invocation, generated Compose configuration and staged data | npm ignores the checkout's configuration, uv runs from its cache with configuration disabled and Compose reads only staged inputs. |
| App, MCP and Python children | Server help, a snapshot inventory, two stage reports and the embedding worker's missing model error | The selected children answer without importing the project's Python files. The managed UI server starts outside the checkout. |
| Library table maintenance | Refuse an unqualified Docker command before launch. Then select a known program or report absence | [Failed before the fix](https://modal.com/apps/alfio-caprino/main/ap-vxdC6XP4OFpo7cqxa2VfVz). The weekly rebuild now uses the shared program resolver. Ordinary scans read the shipped tables. |
| Missing Kiri | Disable the engine before making the fixture | The dynamic step records the exact cause and remedy. Graph assembly continues without observed edges. |
| Network policy | Deny, allow once and persist an owner decision, then change analysis, project or owner | The host policy tests preserve scope and precedence. The real container also reports a refused destination and a successful permitted request. |
| Stop during active preparation | See the marker in the log and observe both a shell and its background job in the VM before the five-second deadline | The run reports a preparation timeout. No execution phase, project processes, additional receipts or host marker remain. The next analysis on the same lease asks again and starts with a clean copy. |

### Replay

[Host suite](https://modal.com/apps/alfio-caprino/main/ap-oBnXLyxSSiLAYgkUuMdhjh)
with 251 passes, 50 passing subtests, two diagnostic warnings from the Stack Analyzer
test and one Windows junction check skipped. [Linux VM](https://modal.com/apps/alfio-caprino/main/ap-1XhXXb8CCncdMcmvKbV16p)
with seven passes and two Windows-only checks skipped.

```sh
modal run tests/modal_pytest.py --args "tests/test_codebase_map_host_programs.py tests/test_codebase_map_host_tools.py tests/test_codebase_map_egress.py tests/test_codebase_map_kiri_linux.py tests/test_codebase_map_python_newer.py tests/test_codebase_map_dynamic.py::test_without_a_container_engine_the_step_states_the_gap_and_the_pipeline_goes_on tests/test_codebase_map_premap_react_router.py::test_no_engine_carries_the_reason_and_nothing_of_the_project_runs_on_this_machine tests/test_xray_snapshot.py tests/test_senior_review_guard.py tests/test_codebase_map_docker_build.py tests/test_codebase_map_app.py::test_a_checkout_runs_nothing_the_user_s_configuration_or_the_repository_names tests/test_codebase_map_app.py::test_the_mcp_command_imports_nothing_from_the_folder_it_is_started_in tests/test_ui_pipeline_and_runner.py::test_ui_runtime_downloads_verified_binary_and_gguf_and_runs_managed_server tests/test_ui_pipeline_and_runner.py::test_ui_runtime_pins_official_llama_assets_and_never_runs_project_trap -q --tb=short -rs"
modal run tests/modal_engine_pytest.py --smoke CONTAINER --args "tests/test_codebase_map_container.py -k RealEngineSmokeTest -q --tb=short -rs"
```

(`D28.3` removed the unused host `npm_*` helpers from `indexers/runtime.py` and their standalone suite `tests/test_codebase_map_indexers_install.py`: Daodan no longer launches `npm` on the host.)

The [host tests](../../tests/test_codebase_map_host_programs.py) include controlled
executables. The [real lifecycle test](../../tests/test_codebase_map_container.py)
observes the marked processes on Linux. A preparation deadline exercises a live
stop, without simulating a host crash.

## D10.2 results on Windows

On 22 December 2026 the same proofs ran on a hosted `windows-2025` runner with WSL 3.0.5.0, kernel 6.18.58.1-1.
Modal has no Windows. Where a stand-in for Git, Docker, npm or WSL is needed the tests make a real `.exe`, because
Windows does not start a script by name.

| Test group | Positive control | Result |
| --- | --- | --- |
| Git, inventory, copy, history and junctions | Git asked plainly runs the project's hook, filter and monitor and leaves their marks | No project marker with Daodan's options. A junction is recorded as a link. |
| Host programs, npm, newer Python, App and MCP | The same npm without `--prefix` reads the project's `.npmrc`. The project's file, run on purpose, leaves its mark | No project marker. |
| Daodan's Kiri in WSL 2, with a Debian distribution of the user's | See the marked shell and its background job in the VM before the deadline | The active preparation is stopped. No project process, receipt, execution phase or host marker remains and Daodan's distribution is stopped. The user's distribution, network and environment are as they were. |

Two defects of Daodan came out and were corrected. The review guard looked for `rg` with `shutil.which`, so the
project's own `rg` could run on the host where the PATH holds the current folder. Windows looks there first. Checking
out a commit already there left the clone's read-only packs behind on Windows.

### Replay on Windows

[The run at 8f59dd5d](https://github.com/acaprino/daodan/actions/runs/51054975982) passed 221 host tests with 50
subtests and five skips, then eight engine tests with two Linux-only skips. [The first run](https://github.com/acaprino/daodan/actions/runs/51050342903)
stopped the same preparation with no distribution of the user's on the machine. The owner approved these runs once.
[Their workflow](https://github.com/acaprino/daodan/blob/8f59dd5d/.github/workflows/windows-isolation.yml) holds the
list of the host tests and does not stay in the repository. On a Windows machine with WSL 2 and a distribution, the
engine tests are:

```powershell
$env:DAODAN_CONTAINER_SMOKE = '1'
python -B -m pytest tests/test_codebase_map_container.py -k RealEngineSmokeTest -q --tb=short -rs
```

Not run on Windows: the real Stack Analyzer in the trap project, the fake Vago and Mukade that answer with POSIX
paths, and the memory probe, which wraps a process on POSIX only. The runner is Windows Server 2025, not Windows 11.

## Refusals, masked probes and temporary images

Count a refusal only from the proxy's report. A canonical host and a host approved
in this analysis must both keep the refusal, without a second approval request.
A declaration, preflight check or pending answer alone supplies no such evidence.
For a run spanning preparation, generation and CI, check which committed image
each container used and that cleanup removes both names. In the private-settings
fixture, check two real starts after their selected tests. A masked HTTP status
leaves a partial observation with no claim about the response code.

* [Proxy, container, runner and selection tests](https://modal.com/apps/alfio-caprino/main/ap-35qaqgMg2Y7uQWe71w7oMC)
  passed 763 tests and 65 subtests, with 58 skips and six expected failures in F5 and F6.
  The image lifecycle check uses the fake engine.
* [Kiri settings and process outcomes](https://modal.com/apps/alfio-caprino/main/ap-Hp6M4pJTuNgmVAiSs2WLZo)
  passed 19 tests with two skips and three expected failures. This run preceded
  the change to image naming. Neither run supplies Windows or WSL evidence.

## D28.6 · Candidate repeat on the transparent gateway at `fa44b825f` (24 December 2026)

Per `DR-D28`, both isolation suites ran on frozen candidate commit `fa44b825fc433c6ef55349ce79f1f63f29440716`
after PR #221 replaced explicit proxy variables with the run's zero-whitelist transparent gateway:

- **[Real Kiri container and transparent gateway (`RealEngineSmokeTest`)](https://modal.com/apps/alfio-caprino/main/ap-8BnXtkxGq8L6PZIntR0gZK) (`43.89 s`):**
  **`10 passed, 3 subtests passed, 2 skipped (Windows-only), 0 failed`**, confirming active preparation timeout and cleanup,
  zero host markers, port-80 denial (`HTTP/1.1 403 Forbidden` on `wget http://pypi.org`), and approved TLS relay on Kiri `0.3.2`.
- **[Host launchers and proxy policy suite](https://modal.com/apps/alfio-caprino/main/ap-fvnTZCiHzAnAM78M9rsp6l) (`136.83 s`):**
  **`354 passed, 50 subtests passed, 2 skipped, 13 failed`**. Every real host trap test across `test_codebase_map_host_programs.py`,
  `test_codebase_map_host_tools.py`, `test_codebase_map_egress.py`, `test_egress_proxy.py`, `test_codebase_map_kiri_linux.py`,
  `test_xray_snapshot.py`, `test_senior_review_guard.py` and `test_ui_pipeline_and_runner.py` passed with **zero host markers or
  isolation breaches**. The 13 failures are unit-test mock/unpack mismatches in three files (`11` in `test_codebase_map_docker_build.py:75`
  unpacking 2 values from `PHASE_REPORT.get()` instead of 3, `1` in `test_codebase_map_python_newer.py:88` `refused(python, names)`
  taking 2 args after `D28.3`, and `1` in `test_codebase_map_app.py:620` `App.__new__` missing `_wake` after PR #229; tracked as `R-0020`).
