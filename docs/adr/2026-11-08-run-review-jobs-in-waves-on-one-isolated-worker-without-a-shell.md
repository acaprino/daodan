# Run review jobs in waves on one isolated worker without a shell

- **Status:** Accepted
- **Date:** 2026-11-08

## Context

What a review costs depends mostly on two things: the initial context every helper rereads each turn, and the number
of coordinator turns. Reviews used the host's generic helper, which starts with about 128,000 tokens. The coordinator
dispatched one worker per turn and waited for it. A generic helper with a shell also makes reads hard to trace: it can
loop, truncate with `head`, write temporary files or run code.

The change was measured on 2026-11-08, with Sonnet 5.5 on the `app/` fixture of the `whole-source-coverage`
benchmark, before the single verifier existed. Both setups found the same defects:

| Measure | Generic helper | Isolated worker |
|---|---|---|
| Initial context (tokens) | 128,300 | 20,400 |
| Cost (USD) | 13.42 | 6.49 (−52%) |
| Time (s) | 2,817 | 909 (−68%) |

## Decision

- The plugin registers one agent, `senior-review:isolated-worker` (`plugins/senior-review/roles/isolated-worker.md`).
  It has the tools `Read`, `Write`, `Glob` and `Grep`, no `Bash`, and `model: inherit`. It writes only its assigned
  output path.
- Discovery jobs, adversarial verifiers and the completeness critic all run on this worker. Catalog roles are files it
  loads, not separate agents.
- All discovery jobs start together in one wave. Each job is blind to the others and to the map's conclusions.
  Verification runs in severity waves.
- The worker reads files in parallel with `Read`, so per-file coverage stays verifiable.
- Actions that need a shell or a container stay with the coordinator: `git`, reproductions in Daodan's container,
  fixes.
- There is no fallback. If the host has no isolated binding, the review declares jobs, verification and critic
  unavailable and stays incomplete. A verification check counts only when this worker delivered it
  (`review_experience.lens_check`).

## Alternatives considered

- The host's generic helper: rejected. Its initial context is about six times larger, and its shell makes its reads
  hard to trace.
- A worker with `Bash`: rejected. Its reads could not be traced, and it could run code or write to `/tmp`.
- One worker per coordinator turn: rejected. It needs dozens of turns.

## Consequences

- Token estimates start from `composition.WORKER_BASE_TOKENS = 20_000`.
- On a host without an isolated binding, a review is incomplete by design.
- The `PreToolUse` guard (`daodan/core/review_guard.py`, `evaluate`) applies to every call this worker makes, even
  outside an active review. Without an active guard that names writable roots, its writes are confined to
  `.team-review/` and `.daodan/` under the working directory.
- The measurement predates the single verifier. The benchmark that holds it is no longer in the repository, so the
  figures above are its record.

## Evidence

- [`plugins/senior-review/README.md`](../../plugins/senior-review/README.md), «Execution: one isolated worker, waves and
  mechanical blocks»
- [`tests/test_senior_review_worker.py`](../../tests/test_senior_review_worker.py)

## Related

- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
- [Leave no project file out for its name; mask secrets with Secretlint, and environment values by one name rule](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md)
- [Anchor review findings to file and line and verify them in isolation](2026-12-11-anchor-review-findings-to-file-and-line-and-verify-them-in-isolation.md)
