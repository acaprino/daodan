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
