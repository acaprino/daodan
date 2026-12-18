# Group a review's files by the map's flows and give each job its cut links, by default with a bound map

- **Status:** Accepted
- **Date:** 2026-12-18

## Context

A whole-content review splits its files into groups under a byte budget, one job per group. Packed by path, a group
can separate the two ends of one behaviour: the writer of a store from its readers, a caller from its handler.
`flows.units` already groups a perimeter's files by the flows of its entry points and lists the links its groups cut,
but no step of the review called it, and `composition.bind` kept only each unit's `files` and `context`: the job that
held one end of a cut link did not know the link existed.

Whether flow units find more defects than groups by path is not measured. The `review-recall` benchmark names the
step as its configuration `flow-groups`, to compare with `map-docs` (groups by path) under its decision rule. The first version of this
decision bound the units only on request (`--flow-units`) until that measure. On 18 December 2026 the owner decided
that the units are bound by default, before the measure, and that the measure decides whether they stay.

## Decision

- Flow units are bound whenever a map is bound, unless the review is asked to leave them out (`--no-flow-units`).
  The coordinator writes the output of `daodan flows units <manifest> --perimeter <target> --limit <budget>` to a file and names it
  in `coverage.units` (`plugins/senior-review/skills/review-preparation/references/code-review.md`, step 7). No
  record of it is copied into the bindings.
- `composition.coverage_scope` reads that file's `units` and `cuts`. `coverage.units` still accepts a list of unit
  records or path lists, which carries no cut.
- `composition.coverage_groups` gives each cut link to every job whose files hold one of its ends and not all of
  them, as `cut_links`, in the map's own record: a flow's `edge` of two `file::symbol` ends with its `type` and the
  `entry` it was found from, or a `store` with its `writer_file` and `reader_files`. The files of the other ends,
  inside the perimeter, join the job's `context_paths`. One edge cut in the flows of several entry points is one link.
- The prepared review records the bound file in `coverage.flow_units`.
- The worker reads the other end of each cut link at the named symbol and checks the two ends against each other
  before concluding on its own (`daodan/review/reviewer-common.md`). A premise it confirms so is `shared-context` or
  `mixed`.
- Under `--no-flow-units`, without a bound map, or when the run cannot be queried, the review groups by path.

## Alternatives considered

- Flow units only on request until measured: the first version of this decision, replaced by the owner's on
  18 December 2026. The benchmark's rule now decides whether the default stays, on two cases from different projects;
  configuration `map-docs` withholds the units with `--no-flow-units`.
- The unit and cut records copied into the bindings by the coordinator: rejected. A model copying long JSON lists
  spends tokens and can alter them; a path costs neither.
- The cut links recomputed by `bind` from the map's links against its own groups: not designed. `bind` packs each
  unit under the same budget `flows units` used, so a unit stays whole. A listed link whose ends one job holds is
  left out; a link that only a reviewer's own packing separates is not listed.
- The entry points of each unit on the job: left out. `flow-groups` is the units and their cut links; a further
  field enters with its own measure.
- `account` keeping a job's files open until its result names the other ends as read: left out. The benchmark counts
  the reads from the session's stream (`cut_read_rate`); the benchmark's «Decision rule» says when the account
  takes them in.

## Consequences

- A job with cut links has more `context_paths`. Its `bytes` and the token estimate count only its assigned `paths`,
  so the estimate is low by the other ends the worker reads.
- A stale or foreign units file is not refused: its files outside the inventory are ignored and its cut links reach
  no job. The coordinator writes it from the bound run just before the bind.
- Under `--no-context` no units are bound: the cut links come from the map.
- Every review of a whole content with a map now runs `daodan flows units` and groups by its answer. One such review
  had finished when the default changed, the eighth trial of `review-recall` on `typer`: five groups for each of its
  three roles, where the fourth trial, packed by path, had four for each of two. Its review session cost 20.60
  dollars against 4.43, on another model and gateway whose map session, which the units do not touch, also cost
  twice as much. The figures are no measure of the step; they say the default can cost more.
- Under `--no-map-tools` the worker cannot query the map: a dependency that no cut link names it finds from the
  source or not at all. By default, the benchmark's configuration `map-queries`, the worker may ask the map's run.

## Evidence

- [`benchmarks/review-recall/README.md`](../../benchmarks/review-recall/README.md), «Method» and «Decision rule»
- [`tests/test_senior_review_composition.py`](../../tests/test_senior_review_composition.py),
  `test_flow_units_file_gives_each_cut_link_to_the_jobs_holding_an_end`

## Related

- [Run review jobs in waves on an isolated worker without a shell, and give discovery jobs the gated map documents and two read-only map queries](2026-12-18-run-review-jobs-in-waves-on-an-isolated-worker-with-the-gated-map-documents-and-its-read-only-queries.md)
- [Carry flows as references to map entities, one per entry point](2026-12-12-carry-flows-as-references-to-map-entities-one-per-entry-point.md)
