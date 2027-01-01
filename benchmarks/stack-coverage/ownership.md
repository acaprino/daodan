# D03.2b · File evidence and module ownership

## Decision rule

Keep the [43 original expectations](module-cases.json) and their pinned revisions. Score the
14 assignments missing a unit separately from the four scanner-only controls. Inspect the GeoLibre
root control separately. A virtual tree can hold a file without proving that a build unit owns it.
Require an actual unit at the expected root for a verdict about that unit. An excluded declaration
or an unavailable model leaves its assignment open. A passing negative needs a unit to inspect.

Use [two additional projects](module-boundaries.json) as independent checks. Bottom and Kuvasz declare
MkDocs and Material in their documentation dependencies. Kuvasz also has a nested uv project and
a Gradle root. A root must not inherit a tool solely from a nested build. Compare the inventory,
files offered to the scanner, declared signs and actual recipients separately.

Change a product rule only if the same loss occurs on at least two independent projects. Preserve
explicit exclusions, negative controls and unrelated module assignments. Leave tool selection to D04.4.
Count a change of recipient only when the evidence file is known. A comparison of fast scans cannot
establish what a missing build model would return.

## What the four models showed on 21 December 2026

The [single Kiri run](https://modal.com/apps/alfio-caprino/main/ap-GK4cB2EBKgzT8rofe5aiTJ) used
`b71c08538` before the correction. All four analyses reached Step 4. Partial and failed sources are
recorded under `native.source_gaps` in the [comparison](module-comparison.json). None of these runs
started the application. VM times include setup and are unsuitable for comparing scanner performance.

| Project | VM seconds | Pending in D03.2a | What the model established |
|---|---:|---:|---|
| GeoLibre | 463 | 5 | `geolibre-server` owns the Python manifest and lock. `geolibre-desktop` has none of uv, Docker Compose, MkDocs or Zensical. |
| CTFd | 241 | 2 | The theme is `core-beta`. Neither uv nor Docker Compose appears on it. |
| Linkding | 185 | 4 | Docker and Docker Compose reach three services at the Authelia site and two at the Postgres site. |
| Atuin | 208 | 3 | uv produces `atuin-cli-docs` and separates it from the Cargo workspace. The scanner received none of the three documentation inputs. |

Eleven of the fourteen assignments are confirmed in the saved models. Atuin's two missing declarations
contradict its scanner expectations. All three native assignments remain open in that observation, including
the negative for Zensical. A missing input cannot support a negative. The four isolated scanner controls
(`config-only` and `pylock-only`) have no module and stay outside the fourteen.

GeoLibre's separate negative control also passes in the full model. The real Node root `geolibre@.`
has no uv evidence. The fast scan's virtual tree had received the backend lock. Kuvasz independently
reproduces the same mistake with `benchmark/uv.lock`. The fix retains project-level signs and withdraws
the nested Python declarations from the fallback tree until there is an owner. The pre-map already supplies
the requirements groups and the pair of files that selects a frozen uv model.

For Linkding, looking up only a directory misses every Compose service. Each service has an empty
`paths` list. Match the unit's root and manifest, the service's owned file and the actual evidence path.
The test files are also in the enclosing application modules. No claim of exclusive file ownership or
service startup follows. GeoLibre's root Docker evidence cites a workflow, so its native Docker row
does not independently confirm the specific Compose file as the chosen evidence.

## Correction and handoff to D04.4

| Fast scan | Site checks confirmed | Assignment checks confirmed | Contradicted | No matching module |
|---|---:|---:|---:|---:|
| [D03.2a before](module-before.json), scanner .21 | 27/43 | 15 | 10 | 18 |
| [D03.2a after](module-after.json), scanner .22 | 41/43 | 24 | 1 | 18 |
| Baseline `8d5826e2d`, scanner .22 | 41/43 | 24 | 1 | 18 |
| Correction `67aeaa7a0`, scanner .22 | 43/43 | 25 | 0 | 18 |
| Additional controls `4836ad1ae` | 8/12 | 4 | 1 | 7 |
| Additional controls `67aeaa7a0` | 12/12 | 5 | 0 | 7 |

These are site and module expectations, including negatives. The fast assignment column preserves
D03.2a's definition, which includes virtual trees. The native column uses build units only. Across
the four projects the original full pass confirms 23 of 27 assignment checks, with the three Atuin
rows and the GeoLibre Docker evidence site pending. Keep the two modes separate.

Atuin's `docs/pyproject.toml:7` declares Material. Bottom and Kuvasz declare their dependencies
in `docs/requirements.txt`. A path-only documentation classification had removed the inputs in
all three. The new fast scans recognize MkDocs and Material in each file and leave Zensical absent.
The YAML alone stays excluded in Atuin. The [CI replay](test_module_comparison.py) feeds the measured
signs before and after the change into `technologies.derive` with the saved Atuin file owners.
It checks the two positive assignments and the Zensical control while keeping the Cargo root clear.
It cannot establish whether a new model run would return the same owners.

- Between D03.2a and the new baseline, GeoLibre gained Swift, eight build records instead of seven,
  and 12 planned Cargo commands instead of eight. Atuin gained CSS and 30 planned Cargo commands
  instead of 28. These differences predate this correction.
- From baseline to correction, `tools` gains `mkdocs-material` on all three documentation projects
  and `uv` on Atuin. Python already selected uv there. None of the recorded fast source states,
  planned command counts or service and build counts changed. No selection policy changed.
- `sources` records uv, Compose, the module graph, Python build metadata, requirements, npm and Cargo
  where available. Full observations record which sources ran. An omitted command count is unknown.
  The scanner kept the same archive throughout D03.2b.

## Reproduce the comparison

Use the Daodan dependencies and the pinned scanner, with a fresh work directory outside Git for each
revision. Run the two commands at the baseline and again at the correction, with `out` set to the
corresponding directory. The revisions and input checksums are in `inputs`. The two baseline commits
have identical product code. Unchanged inventories can be reused at the same absolute checkout path.
Refresh the snapshot for projects with documentation manifests when changing the inventory rule.

```sh
bench=benchmarks/stack-coverage
python -I -B "$bench/module_scan.py" --work "$out" --out "$out/fast.json"
python -I -B "$bench/module_scan.py" --work "$out" --cases "$bench/module-boundaries.json" --out "$out/extra.json"
```

With the current comparison script, reuse the saved Kiri data offline. Set `base` and `fixed` to the two
output directories. Each row keeps the scanner and assignment verdicts for .21 and .22, the two fast
observations and, where available, Kiri's evidence. `fixed_changes` contains only fields that differ
from `base`. The raw Kiri rows keep the original directory-only lookup for comparison with the service join.

```sh
python -I -B "$bench/module_comparison.py" --base "$base/fast.json" --extra-base "$base/extra.json" \
  --fixed "$fixed/fast.json" --extra-fixed "$fixed/extra.json" \
  --native "$bench/module-comparison.json" --out "$fixed/module-comparison.json"
```

The [retired launcher at `c3f116eca`](https://github.com/acaprino/daodan/blob/c3f116eca/benchmarks/stack-coverage/modal_owners.py)
ran [the Kiri driver](module_owners.py) in a separate VM for each of the four projects with 4 CPUs,
16 GiB and a one-hour limit. For a fresh measurement, the driver needs a GitHub Actions workflow
and an explicit owner request. The comparison accepts a directory of per-project results as
`--native`. The public host approvals under `network` apply once to the analysis and prove no
application traffic.
