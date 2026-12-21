# Specialist review conventions

Load once per assignment, including compositions. Roles supply domain checks;
briefs supply target, snapshot, scope, permissions and delivery. Providers receive
these conventions in the brief. Reuse existing contracts and native report formats.

## Establish evidence

- Confirm candidate, required inputs and review basis. Changesets compare base and
  candidate; distinguish introduced, exposed and preexisting defects under the
  caller's policy. Content audits admit evidenced preexisting defects in scope.
  Judge plans/specs/documents against their claims; absent implementation alone
  is not a plan defect.
- Keep conclusions within the assigned perimeter. Read relevant requirements,
  effective configuration, callers, consumers and guards within admitted read/impact
  scope. Request missing scope or inputs; an unknown prerequisite remains a gap,
  never proof of inapplicability.
- For a dependency change, follow the package contract into the unchanged
  consumers in the job's `context_paths`. Check the effective build, defaults
  and failure paths. Cite the controlling change and the consequence at the
  consumer. A missing import can leave a loader or plugin unverified.
- Preserve source and configuration; write only the assigned report. Run checks
  only with permission in the assigned disposable environment. Record actual
  command, candidate and outcome. A tool/input/delivery failure is a review gap,
  not evidence of a product defect.
- Maps, comments, names and searches supply leads. Read source establishing the
  premise; seek guards, alternate paths and configurations that refute it. Check
  multiplicity, ownership and reachable state transitions where relevant.
  Before concluding a value or producer is absent, trace the field's names from
  producer to consumer and search each name plus the literal value.
  Do not consume peer findings before independent delivery. Cite used map anchors
  and preserve causal provenance. A job with `map` reads each listed Codebase Map
  document whole before its `paths` and follows up only what bears on them; lines
  in its `stale` cite changed code and are not used. A premise confirmed from one
  is `shared-context` or `mixed`, with `<document>:<line>` in `evidence`; silence
  there proves nothing. The map is a start, not the scope: report what it does not
  name. A job with `cut_links` owns one end of each: a flow's `edge` (two
  `file::symbol` ends) or a `store` with its `writer_file` and `reader_files`.
  The other end is in `context_paths`: read it at that symbol and check the two
  ends against each other (what one writes, sends or assumes, what the other
  reads, receives or guarantees) before concluding on the end in `paths`. Such a
  premise is `shared-context` or `mixed`. A job with `map_run` may query that
  Codebase Map run, and no other: `codebase_map_graph` for the static links
  around files, `codebase_map_trace` for one flow from a `file::symbol` or a
  store (`direction` `from`, `to` or `through`; `uncertain: true` adds the
  alternatives a trace stops at). Ask only when a check on `paths` depends on
  code the job did not give: who else calls, writes or reads what an assigned
  file relies on. An answer is a lead and never evidence: read the source it
  names, at its `site`, and cite that. A link marked `uncertain` is an
  alternative nobody proved, and an empty or incomplete answer proves nothing.
  An end whose `confidence` is `observed` was executed by a test or an app
  visit of that run. The graph lists it in a call's `observations`, beside the
  proven target where there is one; a trace gives it as a second link, origin
  `osservato`, at the same site. It shows the call reaches that callee, never
  that it reaches only that one, and it holds for the code the run saw. Where
  the candidate changed neither end, name it in `trigger` with its `resolver`.
  A call with no observed end says nothing about execution: it may be
  unexecuted, mocked or not joined.
  Such a premise is `shared-context` or `mixed`.
- Establish a reachable trigger, violated requirement and observable consequence.
  A pattern or missing preferred technique alone proves nothing. Where the
  project configures a linter or formatter, style and formatting are its job,
  not findings; report only what those tools cannot see. Calibrate severity
  to impact: false information shown to the user, or an action the user can no
  longer take, is at least Medium. Invent no percentages, loads, timings, costs, universal thresholds
  or finding quotas. Route overlaps by the violated mechanism or contract.

## Context economy and coverage

Search narrowly; expand reading as evidence requires. Load applicable references
and assigned knowledge through exact catalog bindings, once per distinct binding.
Knowledge is read-only input, not permission to execute workflows. Missing/stale
assigned knowledge fails coverage. Return existing `knowledge_usage` records with
selection, worker/scope, body/reference hashes, loaded/failed status and application;
use `[]` when unassigned. Shared worker identity does not merge assignments/scopes.

Finish assigned checks or name unchecked scope and cause. Read counts, budget
exhaustion and absence of findings never prove completion. Preserve evidence in
one report; the coordinator routes concise cross-reviewer notes after independent
delivery. Static inspection and runtime exercise are distinct coverage facts. A
`complete` trace can have zero observed steps. Check `source_gap_count`, profile
and revision before relying on its scope. A captured request only establishes
sending. Treat a passive ZAP alert as a lead and verify its premise independently.

For each missing check give a `reason` explaining which conclusion remains open,
its `path` when file-specific, and a `remedy` when known. Set `impact` to `required`
when it prevents a mandatory check, or `advisory` for an additional limitation.
Omit `path` for a job-wide gap. Repeat required limitations in the relevant
member's `gaps` and keep the affected files in `partial`. A shared prerequisite
can keep the entire job open. Never report a missing check as a product defect.

## Deliver once

Use the native report and existing reviewer-result envelope: `dimension`,
`reviewer`, `status` (`delivered` or `failed`), `findings`, `gaps`,
`output_path`, `knowledge_usage`. Persist at the assigned path; return that path
and a short result. Without an assigned path, deliver inline.

A job with `paths` concludes on those files and reads whatever else they need.
Its one result is the JSON reviewer-result at `output_path`: the fields above,
the job's `job_id`, `reviewer` (its role), `specialist_ids`, `scope_id`,
`candidate` and `body_sha256`, `member_results` (one row for each of
`specialist_ids`, with exactly the keys `specialist_id`, `status` `delivered` or
`failed`, `coverage` `complete` or `incomplete`, `findings` (its finding IDs) and
`gaps`), `read` and `partial`. In `read` list assigned files and `map` documents
read in full plus the `context_paths` where you checked the required symbols.
Record a missing or incomplete read or check in `partial` with its path and cause. A
file in `partial` neither fails the result nor makes a member incomplete; `failed`
and `incomplete` mean the job or member could not conclude its other assigned
files. Write no second report.

A finding is a hypothesis the verification panel tries to falsify. Each supplies
`file`, `line`, `evidence`, `severity`, numeric `confidence` (0-100: support by
evidence, not impact or measured probability; keep native strength labels
separately), a concrete fix direction and:

- `premise`: the single proposition whose falsity collapses the finding; minimal,
  falsifiable and scoped. Not a paraphrase of the finding ("heartbeat handling is
  incorrect") but a proposition ("no credential-bearing response path exists after
  registration").
- `premise_provenance`: `independent`, `shared-context` or `mixed` by causal
  dependence, not citation. A premise absorbed from Codebase Map output or the
  interconnect map is `shared-context` even without a cited anchor; `mixed` when
  part of it rests on shared context; `independent` only when the whole premise
  was re-derived from code, tests or documents the reviewer read.
- `trigger`: the concrete input, state or timing under which the defect
  manifests; "could fail" without a trigger is not a finding.
- `counterevidence_checked`: what was looked for that would refute the finding
  (guards, validations, callers, tests, configuration) and not found.
- `introduced_by_candidate`: true only when the candidate change causes the
  defect; applies to changeset basis and never excludes an eligible content or
  claims finding.
- `evidence_class`: `reproduced` (a test or run showed it), `tool-reported` (a tool
  in the evidence pack reported it), `measured` or `derived`; source reading proves
  no execution, and a derived number alone cannot justify Critical severity.

Report examined scope, completed applicable checks and gaps compactly. A complete
no-findings result has `findings: []` and that coverage account; silence is missing
delivery. A missing required input or unfinished required check outside `partial` makes the assignment failed (`status: failed`); preserve
partial findings and name the missing evidence/check. The coordinator checks
coverage before acceptance. Apply the working discipline supplied in the required brief. These are agent obligations; only exercised gates
prove mechanical enforcement.
Generate no score, inventory, repeated source listing or action quota unless the
native report requires it.
