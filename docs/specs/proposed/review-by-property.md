# Reviewing by property

[Specifications](../README.md#proposed) · [Flows and links](../../concepts/flows-and-links.md) · [Review service](../../architecture/services/review.md) · [Review recall](../../../benchmarks/review-recall/README.md)

**Status · proposed.** Current discovery jobs assign reviewers to file groups along the map's flows.
Each job receives the links crossing its group. For content coverage, `composition account` checks
current file reads, bound results and [required evidence](../../architecture/review-playbook.md#decide-what-missing-evidence-changes).
A complete read alone cannot close a required check. The benchmark separately measures whether reviewers
read both ends of a relation (`cut_read_rate`, `link_read_rate`, `flow_read_rate`).

What would a reviewer conclude on, if the unit of its work were a relation the map knows instead of a file?

## Example · A date written in UTC and read as local time

```text
property P7 · store orders/created_at
  ├─ writes  srv/orders.py::create
  └─ reads   web/list.ts::render
              srv/report.py::total
verdict      holds | defect (finding F12) | not checked (the reason)
```

A reviewer that covers `srv/orders.py` can close the file without opening `web/list.ts`. With the property on its
job it owes a verdict on the pair: what `create` writes is what `render` and `total` expect, or it is not, or it
could not tell. The review then has a unit that can be checked: one verdict, with the lines read at each end.

## What a property is

- A link the map joins by a key and not by a reference: a store's key with its writers and readers (`scrive`,
  `legge`), a request with the route that answers it (`chiama`, origin `dedotto`), an action with its handler
  (`attiva`). The record is the one `flows.cached_links` already gives. Nothing new is extracted.
- A direct call is no property. The reader of the code follows it by itself, and a project has too many.
- The claim is always the same: the two ends agree on what passes between them (its shape, unit, encoding, order,
  lifetime, and who may send it).

## How it would run

1. `daodan flows units` prints, beside its units and cuts, the properties whose ends are inside the perimeter, each
   with an id.
2. `composition bind` gives a property to the jobs whose files hold one of its ends (`properties`), whether the
   groups cut it or not. The files of the other ends join `context_paths`, as for a cut link today.
3. The worker returns one row for each property (`property_results`): `holds`, `defect` with the finding's id, or
   `not-checked` with the reason.
4. `composition account` counts properties beside files. One is covered when it has a verdict and the result lists
   every end as read. The report names the open ones.

## Choices for the owner

Each is open. None is ranked.

| Choice | Options | What each costs or risks |
| --- | --- | --- |
| Who gives the verdict | Every reviewer whose job holds an end · One generalist reviewer · A reviewer of its own, with one job for each group of properties | The first repeats a property for each reviewer and costs most. The second leaves the stack reviewers on files alone. The third adds jobs and keeps the others as they are |
| What an open property does | It keeps the review from `PASS` · It is a gap the report names | The first resumes workers and raises the cost of every review. The second can leave relations unchecked in a review that passes |
| How many | Every property of the job · A cap for each job, the cut ones first | Without a cap a project with many stores multiplies the work. With one, the properties left out are again unseen relations |

## Decision rule

Written before any measure.

**Whether to build it.** The benchmark gives each missed defect a cause. Properties act on two of them: `use` (the
reviewer had both ends and did not open one) and `interpretation` (it opened both and did not compare them). They
do nothing for `extraction` and `selection`, which are the map's and the grouping's. The work starts when, on two
cases from different projects, a missed defect whose `needs` a link of the map joins has the cause `use` or
`interpretation` in two of the three runs of the default configuration. If the misses are `extraction`, the work
goes to the map's links instead.

**Whether it stays.** It enters as a fifth configuration of the benchmark, `property-units`, after `map-queries`,
and is judged by the same three conditions as every step there, on two cases from different projects.

## Limits

- A verdict is a model's claim. The account can check that both ends were read, not that they were compared.
- A project whose parts meet only through direct calls has no property: `typer`, the benchmark's trial project,
  is one. The measure needs cases with stores or routes.
- The map's links are static. A relation built at run time is no property until the map has it.
