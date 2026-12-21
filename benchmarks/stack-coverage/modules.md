# D03.2a · Recognition by site and module

## Decision rule

Freeze [the expected sites](module-cases.json) before the fast scan. Record the inventory, declared sign at the cited
file, module assignment and source selection separately. A missing physical unit in fast mode leaves its final
assignment pending. Record virtual recipients as observed. Do not count an absent module as a passing control.
For a control module, inspect the whole assignment, including signs from outside its folder. Change a rule only
for a scanner defect reproduced in at least two independent projects. Preserve the controls and keep routing in D04.4.

- [uv](https://docs.astral.sh/uv/concepts/projects/layout/) creates a lock beside the project file. The locked
  local package has the manifest name and source directory `.` in each pair. A [standard Python lock](https://packaging.python.org/en/latest/specifications/pylock-toml/)
  alone cannot identify uv. NormCap cases 15 and 26 are historical comparisons only.
- [Compose](https://docs.docker.com/compose/intro/compose-application-model/) declares services. Require the Compose
  and Docker signs at the same file. Linkding's two test stacks have their own files in addition to the root stack.
  The isolated Dockerfile should declare Docker alone.
- [MkDocs](https://www.mkdocs.org/user-guide/configuration/) and [Zensical](https://zensical.org/docs/setup/basics/)
  both accept `mkdocs.yml`. NormCap and GeoLibre declare and invoke Zensical. Paperless uses its TOML configuration.
  Atuin declares [Material](https://squidfunk.github.io/mkdocs-material/getting-started/), locks MkDocs and runs
  `mike deploy` in `docs`. Its Cargo root must not inherit the documentation stack.

The first scan found Atuin's three documentation files in the inventory, marked as documentation and withheld
from the recognizer. Before editing its rules, add two isolated controls with identical configuration. Only one
declares `mkdocs-material`. Require both MkDocs and Material there, neither on the configuration alone.

## Question and component

At which boundary do the source expectations disappear between the inventory, Stack Analyzer, module ownership
and source selection? [Step 3](../../docs/architecture/steps/03-recognize-stack.md) and
[Step 4](../../docs/architecture/steps/04-find-modules.md) have separate observations for each case.

## Method

The [D03.1 audit](matrix.json) at `4b2384202d86de08d56bbcbabdae7ec4b19bf5ab` is historical. Its .21
digest starts with `cbe585e2`. This comparison starts from `develop` at `1f43562d3`, including
`6eefc390` for pre-map start commands. The [before](module-before.json) and [after](module-after.json)
records pin the exact Daodan commits, archive versions and SHA-256 digests, expectation checksum, and each
project URL and commit or control file checksum. Join rows on project, root, technology and sites. Site
lines come from source review. A sign with a null line attests to a file only.

With the Daodan dependencies available, use a checkout at each named commit and a fresh work directory outside
Git. The second pass can reuse the first pass's checkout and snapshot in place if they remain untouched.
The reader materializes all records through `find_modules` with `fast_scan=True`. No project scripts run.

```sh
# At b59dfe4b8
DAODAN_CONTAINER=off python -I -B benchmarks/stack-coverage/module_scan.py --work /work/d03 --out /work/before.json
# At efcc06ae4
DAODAN_CONTAINER=off python -I -B benchmarks/stack-coverage/module_scan.py --work /work/d03 --out /work/after.json
```

For each case `inventory` says which cited files entered Step 1. `excluded` gives the reasons for withholding
admitted files. `rows` preserves the expected sign, observed declared signs, matching recipients and independent
verdicts. `modules` includes other recipients with evidence paths. `tools` is copied from `stack.json`.
Null would mean no usable recognition. An empty list means no tools recognized, including for the shared
configuration control. A framework can still have a sign with an empty tool list. For each relevant
`premap.json` source, `ran` denotes a reader that ran, `not_run` with a command count denotes a **selected**
native source withheld in fast mode, and `not_needed` means no invocation required.

## Result on 21 December 2026

| Layer | Before .21 | After .22 |
| --- | --- | --- |
| Declared sign at source, including expected absences | 27 confirmed, 16 contradicted | 41 confirmed, 2 contradicted |
| Assignment at the requested root | 15 confirmed, 10 contradicted, 18 pending | 24 confirmed, 1 contradicted, 18 pending |

All cited files entered the inventory. All ten checker runs per pass succeeded. The two contradicted signs
come from a single excluded directory. Fourteen site expectations improved. No confirmed site was lost.
The assignment control at GeoLibre's root regressed. Do not combine the two measures.

| Project | Evidence before → after | Assignment and work for D04.4 |
| --- | --- | --- |
| NormCap | No uv → `uv.lock`. MkDocs from `mkdocs.yml` → Zensical from `pyproject.toml` | Both new signs reach the virtual root. Python already selected uv, two commands in both passes |
| GeoLibre | Missing uv → backend lock. Docker → Docker and Compose. MkDocs → Zensical from `requirements-docs.txt` | The virtual root receives the backend lock as well as root signs. The physical backend and desktop roots are absent. uv 2, Compose 2, four configured services |
| CTFd | No uv → root lock. Docker → Docker and Compose | Virtual root. The theme is absent. uv 2, Compose 2, five configured services |
| Linkding | Docker → Docker and Compose at the root and in both test files | Root receives its own sign. The two test folders lack dedicated units. Six service declarations, one at root, three in Authelia and two in Postgres. uv 2, Compose 7 |
| Paperless-ngx | Missing Zensical → `pyproject.toml`. No MkDocs | Virtual root. The physical `src-ui` control stays clear. uv 2, Compose not needed |
| Atuin | Neither MkDocs nor Material in either record | Cargo root stays clear. The three `docs/` inputs are marked documentation. uv 2, Compose not needed |
| Material | MkDocs from filename → from distribution. Material retained | Both at the virtual root. No Zensical |
| Configuration only | MkDocs → no generator | No owning module. No tools |
| Generic Python lock | No uv in either record | No owning module. No tools |
| Dockerfile | Docker alone in both records | Virtual root. No Compose |

Tool lists additionally gain uv on Linkding and Paperless and Compose on Paperless, outside the labelled
sites. No source state or selected command count changed in the recorded projection.
`premap/module_graph.py` already calls `compose.file_services` without invoking the native model.
The service sites and pre-map counts for configured services, CI services, starts, builds and Compose
invocations are unchanged. Each total equals the number of distinct identity keys. This comparison does
not attest to command execution or successful starts.

## Limits and handoff to D03.2b

- **One control regression.** `backend/geolibre_server/uv.lock` is the correct Step 3 sign. The virtual
  `geolibre-70348afb` tree owns it in `technologies.json` because fast discovery produced no separate backend
  unit. This contradicts the root control. A virtual tree is insufficient evidence of assignment to the
  physical Node module. Compare `technologies.owned_files` with the full graph before changing attribution.
- **Fourteen pending assignments** need a full Step 4 model for GeoLibre (5), CTFd (2), Linkding (4)
  and Atuin (3). For Atuin first resolve the Step 1 documentation classification passed into
  `stack_recognition.perimeter`. A full build alone cannot restore those signs. The remaining four checks
  are scanner-only controls without any unit (configuration and generic lock). No native run can prove
  assignment to a unit that does not exist. The isolated Material case demonstrates the package rule.
- The cases do not justify a general change to exclusion, ownership or tool selection. A second independent
  reproduction is required for a product change. Keep D03.2 open. For an authorized Kiri run use the
  [full discovery procedure](../module-discovery/README.md) on the same pins. For the dedicated install
  and integration proof use [the Stack Analyzer procedure](../../docs/upstream-gaps.md#updating-the-stack-recognizer-from-specfy).
  Neither ran in this comparison.

## Catalog review

Specfy [v1.27.6](https://github.com/specfy/stack-analyser/tree/14b97f27855679ec02bfae28ed8aa2af03704547)
and HEAD were identical on 21 December 2026. No upstream change was available. Reuse the TOML and YAML
readers and the project's Python distribution matcher. Running generators or the Compose CLI would require a
container and cannot replace offline Step 3. The [package workflow](https://github.com/acaprino/daodan/actions/runs/50752218658)
passed all 3,391 tests and verified the packed CLI. Its version check correctly stopped at .21 before
the archive refresh. The downloaded .22 digest matched the job log.

Two new rule IDs, none removed. `docker-compose` joins the existing CNCF entry as a tool. The new
[Zensical](https://zensical.org/) framework has a Simple Icons mark. Rules rise from 1,337 to 1,339 and
registry entries from 2,685 to 2,686. The [Material distribution](https://pypi.org/pypi/mkdocs-material/9.8.3/json)
requires MkDocs. One declaration supplies two technology signs and one dependency tuple.
[Compose secrets](https://docs.docker.com/compose/how-tos/use-secrets/) are supplied by the application.
Compose and Zensical are consumers in [the review](../secret-detection/stack-review.json). No new credential
format or probe coverage is claimed.

Step 9 still sees declared Python package names, constraints and file evidence. Reuse PyPI identities,
`pkg:pypi`, the shared version engine and the existing OSV catalog and license policy. No package or
version is inferred from a lock name, Compose file, or implicit framework. Image references retain their
existing coverage limits. No advisory adapter, permission, credential rule or additional App control is needed.
Roll back rules and snapshots, both package files, archive and launcher pins, registry inputs and outputs,
mark, published catalog, pipeline data and consumer review as one change.
