# Follow a line shift only when one correspondence is possible

- **Status:** Accepted
- **Date:** 2026-12-21

## Context

Three things are identified by a line: a call by its site, a flow by the place that binds its entry
(`flow_paths.entry_id`), and a function with no name of its own by the place it is called after
(`function@<line>:<column>`). An edit above them moves the line and changes nothing else. Only calls followed it.
Between two real revisions of Actual, of Linkding and of Daodan's viewer every flow whose binding had moved came back as
a new object, and with it all its steps, although its calls kept their ids. A person's name for the flow and its history
stayed on an object that looked removed.

## Decision

An analysis compares the exact identity first. What is left is compared once more by everything but the line, within its
kind and its file. One old and one new candidate are the same object. Two candidates on either side are ambiguous: every
one of them gets a new id, and none is guessed. An exact match of the same group between the two lines stops the pair
too: two rows shifted by the distance between them leave the first of the old and the last of the new, which are not the
same object. An object that stays in the file only for a person's choices, because an analysis no longer finds it, is no
candidate. `project_rows.reconcile` (`follow`) carries the one rule for the three.

| Object | What it is compared by, besides the file |
| --- | --- |
| Function called after its place | the rest of its name, its column included |
| Flow | the function it enters, and the column, event and shape of its binding |
| Call | both ends, the kind, the profile, the route and the condition |

The functions come first, because a flow enters one and a call joins two. The name and the entry kind of a flow stay out
of the comparison, because a person can write them. The new version holds the new line and the one before keeps the old.

## Alternatives considered

- Leave the line out of the key of a flow: rejected; two controls bound to one function in one file would be one flow.
- Settle an ambiguous group by the order of its lines, or by the shift of its neighbours: rejected; it is a guess when a
  call was added or removed, and the file keeps no source to check it against.
- Ask Git for the line mapping: rejected; a project may have no Git, and the previous checkout may be gone.
- Leave the functions called after their place without a match: rejected; a handler written in place is the entry of its
  flow, so the flow and its calls would be lost with it.

## Consequences

- An ambiguous call, flow or function is one object removed and another added, and its history stops there.
- An exact line comes first. When a shift equals the distance between two candidates, one lands on the line the other
  had and takes its id, and a person's name for the other goes to a conflict instead of moving to a wrong object.
- An object can have had two keys, one for each line. When both come back it takes the last, and the other line gets a
  new object.
- A binding that changes column with its line, as when its block is indented once more, is a new flow. One of 70 flows of
  the recorded Actual pair is such a case, and one project is no ground for a looser comparison.
- A deleted function called after its place and another one written at the same column of the same file are taken for
  one, when nothing else in the file was left unmatched.
- A site holds its path, so the calls and the flows of a renamed file still get new ids.
- The format does not change. Files written before this rule read as they are, and the next analysis applies it.

## Evidence

- [Real revisions of Actual and Linkding](../../benchmarks/project-history/README.md#real-revisions)
- [`docs/specs/project-file.md`](../specs/project-file.md#recognising-the-same-node-at-re-analysis), «Recognising the
  same node at re-analysis»
- [`tests/test_codebase_map_project_revisions.py`](../../tests/test_codebase_map_project_revisions.py) and
  [`tests/test_codebase_map_project_file.py`](../../tests/test_codebase_map_project_file.py)

## Related

- [Give a node or a flow that comes again the id it had](2026-12-12-give-a-node-or-flow-that-comes-again-the-id-it-had.md)
- [Keep an edge the same edge when its grade changes](2026-12-12-keep-an-edge-the-same-edge-when-its-grade-changes.md)
