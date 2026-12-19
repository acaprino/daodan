# Compute a review's flow units in the bind and give each job its cut links, by default with a bound map

- **Status:** Accepted
- **Date:** 2026-12-19

## Context

A whole-content review splits its files into groups under a byte budget, one job per group. Packed by path, a group
can separate the two ends of one behaviour: the writer of a store from its readers, a caller from its handler.
`flows.units` already groups a perimeter's files by the flows of its entry points and lists the links its groups cut,
but no step of the review called it, and `composition.bind` kept only each unit's `files` and `context`: the job that
held one end of a cut link did not know the link existed.

Whether flow units find more defects than groups by path is not measured. The `review-recall` benchmark names the
step as its configuration `flow-groups`, to compare with `map-docs` (groups by path) under its decision rule. On
18 December 2026 the owner decided that the units are bound by default, before the measure, and that the measure
decides whether they stay.

The units were then a step of the coordinator: run `daodan flows units`, write its output to a file, name the file in
`coverage.units`. The tenth trial of `review-recall` on `typer`, a `flow-groups` run, skipped it: the review session
wrote bindings with no `units`, the bind grouped its eight jobs by path, and the run was `invalid` after 21.19
dollars. A default that rests on a step a model can skip is not a default.

## Decision

- `composition.bind` computes the flow units whenever a map is bound: `composition.flow_units` reads the links of
  the bound run (`flows.cached_links`, with the link rules recorded beside the snapshot) and calls `flows.units` on
  the resolved perimeter (`grounding.conclusion_paths`) under `coverage.budget`. It is what
  `daodan flows units <manifest> --perimeter <target> --limit <budget>` prints. The coordinator runs no command and
  copies no record.
- Binding `flow_units: false` groups by path; the review's `--no-flow-units` binds it
  (`plugins/senior-review/skills/review-preparation/references/code-review.md`, step 7). `true` is accepted only with
  a bound map.
- A run that cannot be queried (`snapshot.query_gate`), or whose links cannot be read, is the gap
  `flow units withheld: <reason>` of the prepared review, and its files are grouped by path.
- `coverage.units` stays for a caller that brings its own units: a list of unit records or path lists, which carries
  no cut, or the path of a file holding what `flows units` prints. Units bound so are not recomputed.
- `composition.coverage_groups` gives each cut link to every job whose files hold one of its ends and not all of
  them, as `cut_links`, in the map's own record: a flow's `edge` of two `file::symbol` ends with its `type` and the
  `entry` it was found from, or a `store` with its `writer_file` and `reader_files`. The files of the other ends,
  inside the perimeter, join the job's `context_paths`. One edge cut in the flows of several entry points is one link.
- The prepared review records in `coverage.flow_units` the manifest the units were computed from, or the file the
  caller bound.
- The worker reads the other end of each cut link at the named symbol and checks the two ends against each other
  before concluding on its own (`daodan/review/reviewer-common.md`). A premise it confirms so is `shared-context` or
  `mixed`.

## Alternatives considered

- Flow units only on request until measured: rejected by the owner on 18 December 2026. The benchmark's rule
  decides whether the default stays, on two cases from different projects; configuration `map-docs` withholds the
  units with `--no-flow-units`.
- The units as a command the coordinator runs before the bind, its output named in `coverage.units`: rejected after
  the skipped step above. The bind already holds the run, the perimeter and the budget the command needs.
- The unit and cut records copied into the bindings by the coordinator: rejected. A model copying long JSON lists
  spends tokens and can alter them.
- The bind refusing when the units cannot be computed: rejected. A review grouped by path still reviews every file;
  the gap says which grouping it had, and the benchmark calls such a run `invalid` for `flow-groups`.
- The cut links recomputed from the map's links against the bind's own groups: not designed. `bind` packs each
  unit under the budget `flows.units` used, so a unit stays whole. A listed link whose ends one job holds is
  left out; a link that only a reviewer's own packing separates is not listed.
- The entry points of each unit on the job: left out. `flow-groups` is the units and their cut links; a further
  field enters with its own measure.
- `account` keeping a job's files open until its result names the other ends as read: left out. The benchmark counts
  the reads from the session's stream (`cut_read_rate`); the benchmark's «Decision rule» says when the account
  takes them in.

## Consequences

- A job with cut links has more `context_paths`. Its `bytes` and the token estimate count only its assigned `paths`,
  so the estimate is low by the other ends the worker reads.
- The units come from the run the map was bound to, the one the freshness gate accepted: they cannot be stale or
  foreign. A units file a caller binds in `coverage.units` is not checked so: its files outside the inventory are
  ignored and its cut links reach no job.
- Under `--no-context` no units are computed: the cut links come from the map.
- The bind of a review with a map reads the run's links (`flows.cached_links`). The analysis caches them beside the
  snapshot; a bind that finds none current computes them, one pass over the run's references, and caches them.
- A review that omits `flow_units: false` under `--no-flow-units` is grouped by flows. The benchmark calls such a
  `map-docs` run `invalid`.
- One review with flow units had finished when this was decided, the eighth trial of `review-recall` on `typer`:
  five groups for each of its three roles, where the fourth trial, packed by path, had four for each of two. Its
  review session cost 20.60 dollars against 4.43, on another model and gateway whose map session, which the units do
  not touch, also cost twice as much. The figures are no measure of the step; they say the default can cost more.
- Under `--no-map-tools` the worker cannot query the map: a dependency that no cut link names it finds from the
  source or not at all. By default, the benchmark's configuration `map-queries`, the worker may ask the map's run.

## Evidence

- [`benchmarks/review-recall/README.md`](../../benchmarks/review-recall/README.md), «Method» and «Decision rule»
- [`tests/test_senior_review_composition.py`](../../tests/test_senior_review_composition.py),
  `test_a_bound_map_groups_by_its_flows_without_a_step_of_the_coordinator_unless_flow_units_is_false`,
  `test_the_units_are_the_ones_flows_units_prints_for_the_run_and_a_run_not_to_query_is_refused` and
  `test_flow_units_file_gives_each_cut_link_to_the_jobs_holding_an_end`

## Related

- [Run review jobs in waves on an isolated worker without a shell, and give discovery jobs the gated map documents and two read-only map queries](2026-12-18-run-review-jobs-in-waves-on-an-isolated-worker-with-the-gated-map-documents-and-its-read-only-queries.md)
- [Carry flows as references to map entities, one per entry point](2026-12-12-carry-flows-as-references-to-map-entities-one-per-entry-point.md)
