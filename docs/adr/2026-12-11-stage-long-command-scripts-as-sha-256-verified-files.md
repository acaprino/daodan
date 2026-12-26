# Stage long command scripts as files verified by SHA-256

- **Status:** Accepted
- **Date:** 2026-12-11 (recorded; the sources state no decision date)

## Context

A phase of a run is one `sh -c` script on the engine's command line: the commands of `container.run_commands`, or the
preparation and the tests that an analyzer and step 7 write. The Windows command line and Linux's limit per argument cap
the size of that script: the one that prepares four modules on the JVM does not fit in a Windows command line. A longer
script has to reach the container as a file. The preparation runs project code and can write the state volume, which the
execution reads.

## Decision

- In every run, a script of the preparation, of the checks before the start or of the execution larger than
  `container.SCRIPT_ARG_CAP` (8 KiB) is written to a file outside the project. The run's inputs carry that file to
  `/daodan/state/commands/<sha256>.sh` (`container.staged`, called by `container.run_once`).
- The phase's command is `sh -c SCRIPT_VERIFY sh <path> <sha256>`, or the same with `bash`, with the hash in the command
  line itself.
- The shell reads the file once and hashes the bytes it holds with the image's `sha256sum` (`PATH=/usr/bin:/bin`). It
  runs those bytes only when the hash matches. Otherwise it exits with `SCRIPT_REFUSED` (125), and a refused script of
  the execution or of its checks ends the run as `failed` with that cause.

## Alternatives considered

None recorded.

## Consequences

- A preparation that changes the staged execution script stops the execution instead of running its code
  (`test_preparation_cannot_change_a_staged_execute_script`, `test_a_script_the_preparation_changed_ends_the_run_with_its_cause`).
- The command line of these three phases does not grow with the modules
  (`test_no_script_of_a_run_is_longer_than_a_command_line_takes`). The other phases keep their script on it: the tools'
  recipes, the CI's steps, the packages' lifecycle scripts and the shared Node restore. The last two grow with the Node
  folders, which is [open](../../benchmarks/module-runtime/priorities.md#open-after-later-runs).
- The record of a phase (`container-runs.jsonl`) has the hash of a staged script, not its text.
- The check relies on the image's own `cat` and `sha256sum`, not on the project's tool path.

## Evidence

- [Replay and scope of the real-project measure](../../benchmarks/tool-coverage/replay-and-scope.md), result
- [Container isolation and egress firewall](../architecture/services/container-and-egress.md)
- [`tests/test_codebase_map_container.py`](../../tests/test_codebase_map_container.py)

## Related

- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
- [Accept hardening gaps inside the container perimeter, never at the host boundary](2026-12-09-accept-hardening-gaps-inside-the-perimeter-never-at-the-host-boundary.md)
