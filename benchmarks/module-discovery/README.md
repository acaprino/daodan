# Module discovery against the reference corpus

## Question

How reliably does Step 4 (`find_modules`) find the build units of a real project, give each file to the unit that
owns it and state the internal dependencies the build files declare, and does it give the same answer every time?

| Name | Question |
| --- | --- |
| Units | Which expected build units does Step 4 find, which does it miss or state twice, and which of its units does the reference not have? |
| Files | Which files does it give to a unit other than the one whose folder holds them most specifically? |
| Internal dependencies | Which workspace memberships and dependencies declared in build files are missing, extra or of the other relation? |
| Repeatability | Do three runs at the same commits give the same units, the same owner for every file and the same edges? |
| Before the container | What does the map hold when it opens, from the readers alone (the fast scan)? |

## Component

Step 4 as the pipeline runs it (`FindModules` in `daodan/core/pipeline/__init__.py`): the pre-map's sources
(`daodan/core/premap/`), the container runner (`daodan/core/container_runner.py`), and the module graph
(`daodan/core/modules.py`, `module_derive.py`, `build_units.py`). See
[Step 4](../../docs/architecture/steps/04-find-modules.md) and [Modules](../../docs/concepts/modules.md). This
benchmark changes none of it: it calls `snapshot.read_project` and `pipeline.run(..., stop="find_modules")` and reads
`modules.json` and `premap.json`.

## Method

### Corpus

The fifteen cases of [`cases.json`](cases.json), each at the commit of its `examples/<case>/source.json`:

| Group | Cases |
| --- | --- |
| Node workspaces | blueprint (pnpm), bruno (npm), nx-examples (Nx, yarn), actual (yarn, with Gradle), hono (pnpm, Deno, Bun, npm) |
| Python | polar (uv and pnpm), kotaemon (uv workspace), full-stack-fastapi (uv and Bun), reflex-llm-examples (pip folders) |
| JVM | mall and pdfsam (Maven reactors), spring-boot-admin (Maven and npm), nowinandroid (Gradle, Android, included build), kuvasz (Gradle and Python) |
| Mixed | bank-of-anthos (Maven, uv, Docker) |

### The expected structure

The expected structure of a case is its `examples/<case>/graph.json`, written from the source at the pinned commit and
never from Daodan's output ([Reference corpus](../../docs/reference/reference-corpus.md)): its `modules` are the
units, its `module_edges` of a build kind (`workspace-member`, `dependency`, `dev-dependency`, `build-dependency`,
`project-reference`) cited in a build file are the internal dependencies. An edge the reference took from code (an
import, a client call) is not asked of Step 4, which writes no `imports` or `calls` edges; the report counts them as
`from_code_not_asked`.

Before the measure each case was reviewed twice for this benchmark with the `reference-intake` agent: a first reviewer
derived the units and the declared edges from the source alone, without the case's files and without Daodan; a second
compared that answer with `graph.json`, read the source for every difference and fixed the reference where the source
contradicted it. The differences and their verdicts are in [`results/truth-review.md`](results/truth-review.md).

### Scoring (`compare.py`)

- **Units.** A detected build unit matches an expected one when both have the same folder and the same ecosystem
  family (`module_taxonomy.ecosystem_family`: `npm`, `pnpm`, `yarn` and `bun` are one family, `pip`, `poetry` and
  `uv` another). Among several candidates the same manifest wins, then the same name. A second detected unit for an
  expected unit, or one with the folder, family and name of another, is a duplicate; any other unmatched one is extra.
  Unit precision is correct over detected build units, recall correct over expected units. Recall in scope counts only
  the expected units of a family Step 4 claims (the ecosystems of `build_units` and of the pre-map's models, read from
  Daodan's code); a Helm chart or a Dockerfile-only service is expected but outside it. Virtual source trees are
  listed, never counted as units. A different name on a matched unit is listed (`renamed`), not counted.
- **Files.** Every file a detected module lists is compared with the expected unit whose folder holds it at the most
  specific path ([File membership](../../docs/concepts/modules.md#file-membership)); a file outside every expected
  unit is right only in a virtual source tree. File accuracy is files right over files listed.
- **Internal dependencies.** Step 4's `contains` is a `workspace-member`, its `declares` any of the four dependency
  kinds. An expected edge is found when Step 4 states the same relation between the two matched units, in the same
  direction. A missing edge whose two units were found is told apart from one whose unit is missing (recall with the
  ends found).
- **Repeatability.** Each run gets three digests (units, owners of the files, edges), by folder and never by id: an
  unnamed unit takes its checkout folder's name, which differs between machines.

### Runs

| Mode | Where | Launcher | Repetitions |
| --- | --- | --- | --- |
| `full` | one Modal VM per run (4 CPUs, 16 GB), Kiri inside: every model source of the pre-map runs | `modal_discovery.py` | 3 |
| `fast` | a cloud session, no container: the readers only, as the map opens before the container pass | `run.py` | 3 |

Every run starts from a fresh checkout or snapshot and no record of an earlier run. In `full`, every public host a
model command asks for is allowed once for that run's analysis (`pipeline.run(allow_all_hosts=True)`) and the answers
are kept in the run's `network`; no host is added to any preapproved list.

```sh
uv run --with 'modal[api-proxy-support]' modal run benchmarks/module-discovery/modal_discovery.py --out <folder>
uv run python benchmarks/module-discovery/run.py --out <folder>
uv run python benchmarks/module-discovery/compare.py --results <folder> --out benchmarks/module-discovery/results
```

A run that failed is kept with its state and cause; to run it again, delete its `<mode>/<case>-<run>.json` and launch
the same command, which runs only the missing ones. The Modal run costs money and starts only when the owner asks
for it.

## Decision rule

Written before the results were read:

1. Step 4 is repeatable on a case when its three `full` runs give the same three digests. One part that differs
   makes it not repeatable there, with that part named.
2. A cause of deviation gets work on the detector, in a change of its own, only if it recurs in at least two cases.
   A cause seen in one case stays a gap with its cause (AGENTS.md, «Niente overfitting»).
3. Causes are ranked by impact: first by the number of cases they affect, then by the expected units they lose or
   the units they add, then by the internal dependencies they lose or add, then by the files they misassign.

## Result

Not measured yet.

## Limits

- The expected structure is one reading of the source per case, checked by a second; a convention of the corpus
  (which deploy charts count as units) weighs on recall, and recall in scope shows how much.
- Names are compared and listed, not scored: the corpus writes Maven units as `groupId:artifactId`, Step 4 as the
  artifact id.
- Step 4 states no code dependency, so the internal dependencies are the declared ones only.
