# Replay and scope of the real-project measure

## Question

Can the whole measure on real projects be replayed with one set of commands, and which tools are outside it?

## Component

The tests for the four families are listed under
[task runners and containers](task-runners-and-containers.md), [compiled languages](compiled-languages.md),
[JVM and .NET](jvm-and-dotnet.md), [JavaScript and Python](javascript-and-python.md).

## Method

The [historical setup](README.md#shared-corpus-and-reproduction) grouped the cases by prerequisites.
Revision `c3f116eca` preserves the exact selections.

1. The container group covered the four families, excluding the three stack checks below.
2. The [Zig suite](../../tests/test_zig_build_steps.py) used a separate toolchain.
3. Stack recognition covered `real_clojure_stack`, `real_nx_stack` and `real_jvm_stack` without starting a project.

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
folder. Each page links the individual results it reports.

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
