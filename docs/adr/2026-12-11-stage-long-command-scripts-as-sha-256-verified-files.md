# Stage long command scripts as files verified by SHA-256

- **Status:** Accepted
- **Date:** 2026-12-11 (recorded; the sources state no decision date)

## Context

`container.run_commands` hands each phase its commands as one `sh -c` script, on the engine's command line. The
Windows command line and Linux's limit per argument cap the size of that script. A longer script has to reach the
container as a file. The preparation runs project code and can write the state volume, which the execution reads.

## Decision

- A phase script larger than `container.SCRIPT_ARG_CAP` (8 KiB) is written to a file outside the project. The run's
  inputs carry that file to `/daodan/state/commands/<uuid>/` (`container.run_commands`).
- The phase's command is `sh -c SCRIPT_VERIFY sh <path> <sha256>`, with the hash in the command line itself.
- The shell reads the file once and hashes the bytes it holds with the image's `sha256sum` (`PATH=/usr/bin:/bin`). It
  runs those bytes only when the hash matches. Otherwise it exits with `SCRIPT_REFUSED` (125), and a refused
  execution script ends the run as `failed` with that cause.

## Alternatives considered

None recorded.

## Consequences

- A preparation that changes the staged execution script stops the execution instead of running its code
  (`test_preparation_cannot_change_a_staged_execute_script`).
- The check relies on the image's own `cat` and `sha256sum`, not on the project's tool path.

## Evidence

- [Replay and scope of the real-project measure](../../benchmarks/tool-coverage/replay-and-scope.md), result
- [Container isolation and egress firewall](../architecture/services/container-and-egress.md)
- [`tests/test_codebase_map_container.py`](../../tests/test_codebase_map_container.py)

## Related

- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
- [Accept hardening gaps inside the container perimeter, never at the host boundary](2026-12-09-accept-hardening-gaps-inside-the-perimeter-never-at-the-host-boundary.md)
