# Reviewer selection for dependency changes

## Question

When the only changed file is a dependency manifest, does the specialist for
an unchanged consumer enter the review and receive its source locations?

## Component

`review_roster.compute` selects the reviewers. `review_dependencies.impact`
identifies consumers from the maps. `composition.bind` assigns the work.

## Method

[selection.py](selection.py) projects two units into the smallest candidate
technology records that retain their React declaration. Each gets the same
synthetic sibling declaring Tauri. Use branch shape, default rigor, no compiled
catalog and no pair of maps. This isolates the owning-unit fallback.

- Daodan viewer at `96dd22166`, the [dependency update](https://github.com/acaprino/daodan/commit/96dd221666bc9bf619170467ef9742333f11e673)
  limited to `viewer/package.json`, with the two release URLs shortened to versions.
- Actual at `9f046e7d6`, the component library's [React declaration and use](../stack-review/cases.json)
  with a synthetic version change.

From the repository root with Daodan's Python dependencies, run
`PYTHONPATH=. python -B benchmarks/review-dependencies/selection.py`.
For the baseline use the same script against the Python package at `18c9c40f3`.
The [Python cases](../../tests/test_review_dependencies.py) also exercise paired
SQLite maps, production imports, selection and delivery under both shapes.
All inputs are local. Neither replay needs a container or a model.

## Decision rule

Consider a general change to selection only if the existing selector misses the same
specialist on manifest-only changes in two distinct mapped projects. Count the
initial roster and the obligations separately. Hold the candidate root, target,
build-unit paths and technologies fixed. Change only a dependency in the unit
manifest. A technology declared only by a sibling unit is a negative control.

For the implementation, require a recorded path from a changed dependency to
a production consumer, or an explicit statement of what evidence is missing.
With two comparable maps, a package used only in tests must leave production
specialists out. An unchanged file that imports the package indirectly must
reach the corresponding specialist.
Light keeps a single discovery job. The comparison measures selection only.

## Result

Measured on 2026-12-19 in the Cloud Python session with the two projections.

| Selector | React on roster | React required | UI coherence required | Sibling Tauri selected | Roster size per case |
|---|---:|---:|---:|---:|---:|
| `18c9c40f3` | 0/2 | 0/2 | 0/2 | 0/2 | 10 |
| With dependency selection | 2/2 | 2/2 | 2/2 | 0/2 | 12 |

The original path filter handed an empty production path list to
`unit_technologies`. The two additional reviewers come from the owning unit.
Both runs with the new selector disclose the missing consumer comparison.
In the SQLite cases an unchanged view two imports away reaches the React job
after a coordinator selects only the generalist. The light variant keeps one
job. A separate CLI case with two views delivers both paths.

## Limits

The project projections measure the fallback in isolation. The SQLite examples
use small synthetic projects and controlled scanner or preparation answers.
These numbers say nothing about a reviewer's ability to find a defect, live
review cost or the completeness of any project's map.

## Completeness replay

Decision rule before measurement. Use the same two independent module
projections above. Inject each of eight synthetic production paths, its test
counterpart and a neutral path. A path rule belongs in the selector only when
both projections miss the relevant existing mandate before the change and
both select it afterwards, with no activation for its controls. Measure the
members of the bound job, including the single light job. A code change in
one unit must leave the unrelated Tauri unit out. These probes test routing,
not the actual presence of those eight features in the projects.

Run `PYTHONPATH=. python -B benchmarks/review-dependencies/routing.py` from
the repository root with Daodan's Python dependencies. Use the same script
against the package at `6979c211b` for the baseline.

On 2026-12-19 the same replay produced the following counts. A hit means that
the bound job contains the requested specialist. Controls count activations
of that specialist on the corresponding test and neutral paths.

| Projection | Shape | Hits before | Hits after | Controls before | Controls after |
|---|---|---:|---:|---:|---:|
| Daodan viewer | branch | 0/8 | 8/8 | 0/16 | 0/16 |
| Daodan viewer | light | 0/8 | 8/8 | 0/16 | 0/16 |
| Actual component library | branch | 0/8 | 8/8 | 0/16 | 0/16 |
| Actual component library | light | 0/8 | 8/8 | 0/16 | 0/16 |

The same day five more path rules entered with their roles (`agent-harness`, `execution-containment`,
`control-parity`, `secure-default`, `value-abuse`). Before, no automatic route reached those roles. The replay
with thirteen paths gave 13/13 hits and 0/26 controls on both projections and both shapes.

Across both shapes the sibling never added Tauri. Each light review had
one job. The [regression cases](../../tests/test_review_dependencies.py)
also compare one and 1,000 context paths with unknown sizes. The number
of jobs stays fixed while the estimate grows and the context splits into
read batches. Actual model consumption depends on what each worker reads.

## Interface layers

Question: does a change to layers, placement or reserved room reach
[`ui-layering-auditor`](../../daodan/review/roles/ui-layering-auditor.md), and how often does the reviewer join
without cause?

Decision rule before measurement. The `ui_layering` signal stays only if all four hold:

1. The change that motivated it, room for a notice written as a class in a plain `.ts` module, selects no interface
   reviewer before and selects this one after.
2. In every project at most half of the commits that change an interface file activate it.
3. In every project at most 5 % of the other production commits activate it.
4. In a random sample of 20 activations per project, or all of them when there are fewer, at least 80 % of the matched
   lines set a layer, a position or room that depends on another element.

[layering.py](layering.py) replays every commit with one parent. It leaves out tests, documents and built pages.
From the repository root, with checkouts of the other projects:

`PYTHONPATH=. python -B benchmarks/review-dependencies/layering.py .=origin/develop ../sigrid=origin/develop ../mukade=origin/develop --sample 20`

Measured on 2026-12-22 in a cloud session: Daodan at `d82ba3c8` with the history of a shallow clone, Sigrid at
`d6ac3dbe` and Mukade at `8ae792e` with their whole history.

| Project | Interface commits selected | Other commits selected | Matched lines on purpose |
|---|---:|---:|---:|
| Sigrid | 164/516 (32 %) | 2/99 (2 %) | 17/20 |
| Daodan | 1/40 (3 %) | 0/611 | 1/1 |
| Mukade | 0/2 | 0/7 | no activation |

Rule 1 holds in the [roster test](../../tests/test_senior_review_roster.py): before the signal the same change got the
generalist and the TypeScript reviewer alone. All four rules hold. The first run also matched a script option written
`isolation: 'worktree'`. The pattern now accepts only the value the CSS property takes, and the test keeps that case.
The three Sigrid lines that miss set a transform back to empty or size a control or a sheet from a design token.

Sigrid supplies nearly all the evidence. It is a design system, where layers change more often than in an application,
and the other two projects are built on it. A project without Sigrid has not been measured. The replay measures
selection. It says nothing about whether the reviewer recognises the defect, which needs annotated cases under the
[recall protocol](../review-recall/README.md).
