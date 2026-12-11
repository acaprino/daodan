# Replay and scope of the real-project measure

## Question

Can the whole measure on real projects be replayed with one set of commands, and which tools are outside it?

## Component

The test launchers `tests/modal_engine_pytest.py` (with Daodan's engine on Modal) and `tests/modal_pytest.py`, and the
test files of the four pages they replay:
[task runners and containers](task-runners-and-containers.md), [compiled languages](compiled-languages.md),
[JVM and .NET](jvm-and-dotnet.md), [JavaScript and Python](javascript-and-python.md).

## Method

```sh
modal run tests/modal_engine_pytest.py --smoke BUILD_TOOLS --args 'tests/test_real_native_task_tools.py tests/test_real_compiled_build_tools.py tests/test_real_jvm_build_tools.py tests/test_real_package_build_tools.py tests/test_real_extra_build_tools.py tests/test_real_monorepo_build_tools.py tests/test_clojure_aliases.py -k "not real_clojure_stack and not real_nx_stack and not real_jvm_stack" -q' --report benchmarks/tool-coverage/results/replay.json
modal run tests/modal_engine_pytest.py --smoke ZIG --args "tests/test_zig_build_steps.py -q" --report benchmarks/tool-coverage/results/zig-replay.json
modal run tests/modal_pytest.py --args 'tests/test_real_jvm_build_tools.py tests/test_real_monorepo_build_tools.py tests/test_clojure_aliases.py -k "real_jvm_stack or real_nx_stack or real_clojure_stack" -q'
```

The first command replays the cases that need the engine, the second the Zig cases, the third the stack-recognition
cases, which need no engine. `--report` writes the results file: repository, commit, folder, command, exit code and
evidence of each case.

## Decision rule

- A case checks one concrete thing: an executable, an artifact, a test result or a port. A started app proves only
  that the named port opened.
- A passing test can also prove that an expected failure is reported as a gap with its cause.
- The targets of the analysed project run only in Daodan's container
  ([ADR](../../docs/adr/2026-12-11-run-project-code-only-in-daodans-container.md)).
- A case that needs a host outside the default policy approves it once, for that checkout only. No host is added to
  a preapproved list to make a case pass.

## Result

No committed results file holds a whole replay: `results/replay.json` and `results/zig-replay.json` are not in the
folder. The current result of each case is in the results file its page names.

One case covers the transport of long commands: a long script is staged as a file verified by SHA-256
([ADR](../../docs/adr/2026-12-11-stage-long-command-scripts-as-sha-256-verified-files.md)), and the Task case runs
through that path ([`results/native-verified-task.json`](results/native-verified-task.json),
[`results/native-real.json`](results/native-real.json)).

## Limits

- Composer, Bundler, Pub and Melos, SwiftPM, Mix, Deno, Cabal and Stack, Dune, Julia and Buf appear in the inventory
  at the level of manifests or stack recognition ([tool-inventory.md](tool-inventory.md)). No case of this folder
  runs them.
- What each tool's automatic test observation and start verification cover differs by tool: the
  [capability matrix](../../docs/reference/build-tools/README.md#capability-matrix) owns that.
- The score of the commands model on the same projects is a separate measure, in
  [`../box-context/`](../box-context/README.md).
