# Keep the stack recognizer as a package of Daodan's repository

- **Status:** Proposed
- **Date:** 2026-12-13

## Context

The owner's rule on official tools with a defect allows a fork that is «a branch that starts from the official
release and carries only the correction». `acaprino/stack-analyzer-daodan` no longer fits it. Against Specfy's
`v1.27.6` its `develop` has 85 commits and changes 1,015 files, +38,768 and −9,989 lines: 863 rule files, 39 files of
manifest readers, and 24 files of the program itself (a new CLI, a catalogue export, the payload, the file provider).
Daodan depends on outputs the official program does not have (`evidence`, `declarations`, `--catalogue`, the perimeter
file). It is a product of the owner's, built from Specfy's.

Living apart has a cost. A change that touches both sides needs a fork release, a new `VERSION` and `SHA256` in
`daodan/core/stack_analyser.py`, and two pull requests that depend on each other. Work that removes custom code from
Daodan can do so by moving it to the fork, where the same custom code is then counted as the tool's.

## Decision

The recognizer's source moves into Daodan's repository as a Node package of its own, in its own folder, with its
history. It is not rewritten in Python and it stays a separate program.

- It moves after [addresses and connections leave it](2026-12-13-find-addresses-and-connections-in-daodan-not-in-the-stack-recognizer.md),
  so what moves is the declarations recognizer alone.
- Daodan still starts a built archive, checked by hash, on its own pinned Node, outside every project
  (`daodan/core/stack_analyser.py`). The archive comes from Daodan's release instead of the fork's.
- Its tests run in a workflow of their own, started only by a change in its folder. They do not enter Verify on
  `develop`.
- Specfy's MIT licence and copyright stay with the package, and `REGISTRY-NOTICES.md` keeps naming the source.
- A new rule or fix of Specfy's is taken by hand, on a recorded schedule, from the official release.

## Alternatives considered

- Keep the fork as it is: rejected. It is not a correction branch, and each cross-cutting change is two releases.
- Shrink the fork to corrections and propose the rest to Specfy: the cleanest under the present rule. Not chosen
  because Daodan needs the evidence contract and the catalogue now, and nothing says Specfy wants them.
- Rewrite the rules in Python: rejected. 3,325 tests and the rule set would be written again for no new result.

## Consequences

- `AGENTS.md` changes with this decision: «Strumenti ufficiali con un difetto» forbids a patch in Daodan's repository
  and names this fork as its example, and the golden rule asks for the official tool. Both need the stated exception
  that the recognizer is Daodan's own program.
- The fork's row leaves `docs/upstream-gaps.md`. What replaces it is the schedule for taking Specfy's releases.
- The decision that the fork alone recognizes the stack is rewritten in one ADR with this one when it is accepted.
- The pull requests in flight that depend on a fork release (fork release .17 and the Build Units change in Daodan)
  are merged before the move, or the move waits for them. Moving logic into the fork stops being a way to remove
  custom code.
- To settle before acceptance: where the archive is built and published (Daodan's release, or a workflow artifact
  pinned by hash), and the folder's name.

## Evidence

- `git diff --shortstat v1.27.6 origin/develop` in `acaprino/stack-analyzer-daodan` at `3a950867`, 2026-12-13.
- The owner's statement of 2026-12-13 in the project thread.
