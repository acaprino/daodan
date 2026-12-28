# Ask a model which module each Compose service starts, and draw the answer as a relation

- **Status:** Accepted
- **Date:** 2026-12-28

## Context

Daodan takes its modules from the build tools, and a service of a Compose file is a module of its own. Often the service
only starts another module of the same project, so the person sees one product twice and nothing joins the two. On 249
projects of the corpus, 276 of the 681 entries that are no module of the reference are Compose services.

Compose resolves the image, the build folder and the command of a service. It does not know the modules of the project,
and no official tool joins the two. A project publishes its images under names of its own, and one image can hold several
modules.

The other entries that repeat a module are a target of a project, a file that a make rule writes and the same product under
a second build tool. For nearly all of them the build tool already states the relation.

## Decision

- **Step 4 asks a model, once for the whole project, which module each Compose service starts, or whether the service is
  somebody else's product** (`daodan/core/delegated_tasks/compose_services.py`, `FindModules.TASKS`). The model reads
  names and what Compose resolved, never a source file. A project with no Compose service makes no call.
- **The answer adds a relation and takes nothing away.** `visual.build_envelope` draws `on` (runs on) from the module to
  the service. The relation is `inferred` and says that a model gave it. The list of modules, their classification, the
  commands and the plan stay as they are.
- **What does not fit the input is dropped and told, never mended** (`compose_services.check`): a service or a module that
  is not in the list, a second answer for one service, a module given to somebody else's product. A service left without
  an answer is asked again at the next analysis.
- **The model is asked only what no tool says.** A relation that a build tool states stays in the code.
- **The repository has its name at its origin in the snapshot's Git metadata** (`source_files.repository_name`): the path
  at the host, such as `example/shop`. The host, the user and the password of the address are not kept. The name tells an
  image the project publishes from one made by others.

**Example.** The shop's `compose.yaml` starts `admin` from the image `example/shop-admin` and `db` from `postgres:16`. The
model answers that `admin` starts the module `shop-admin` and that `db` is of others. The map draws a line from
`shop-admin` to `admin`. Both stay on the map, and `db` gets no relation.

## Alternatives considered

- **Let the model check the whole list of modules:** not chosen. In a first trial on 29 projects, of the 158 entries that
  are no module of the reference it was right on 90 and a fixed rule on 109, and it took away 11 good modules of 170. Its
  script and answers are not kept and two of the answers were lost, so it is an indication and no measure.
- **Give a service the nearest module above its Dockerfile, and call every image somebody else's:** right on 146 of 183
  services, against 172, 171 and 168 in three repetitions of the question.
- **Also give an image the module, or the project, that its name bears:** right on 162, the better of
  the two rules without a model. Of the 74 relations it would draw, 19 are wrong.
- **Ask it inside `runnable`:** rejected. The two answers have different evidence, are measured apart and grow stale apart,
  and most projects have no Compose service.
- **Take a service that repeats a module off the list:** rejected. A wrong answer would hide a service, while a wrong
  relation leaves both on the map.

## Consequences

- With an AI profile, a project with Compose services costs one more call: about 4 seconds and 1,050 tokens.
- A relation can be wrong or missing. On the test 11 of the 175 relations drawn in three repetitions were wrong, and 11 of
  the 180 that the sources state were missing.
- A service that starts something of the project which no module of the list holds gets no relation. The record says so
  (`whose: "project"`, `module: null`), and the map does not.
- A value of a tracked environment file stays the name of its variable, so the model can read `${AD_DOCKERFILE}` in the
  place of a path. On the one project of the 62 where this happens the question is still right on 18 services of 20.
- An analysis made before this decision has no record of the question, so its step 4 runs again once.

## Evidence

- [Which module does each service start](../../benchmarks/service-modules/README.md): 22 projects for development, 40 for
  the test, the rule written before the answers
- [`tests/test_box_compose_services.py`](../../tests/test_box_compose_services.py),
  [`tests/test_xray_snapshot.py`](../../tests/test_xray_snapshot.py)
- [04 · `find_modules`](../architecture/steps/04-find-modules.md#which-module-each-compose-service-starts-compose_services)

## Related

- [Run configured AI profiles across non-mechanical pipeline steps](2026-12-28-run-configured-ai-profiles-across-non-mechanical-pipeline-steps.md)
- [Make every edge in deterministic code, mark its generators, and keep it no more certain than its nodes](2026-12-12-make-every-edge-in-deterministic-code-mark-its-generators-and-keep-it-no-more-certain-than-its-nodes.md)
- [Take modules from the build, and use PageRank only as a reading order](2026-12-09-take-modules-from-the-build-and-pagerank-only-as-a-reading-order.md)
- [Preserve technical module identity across nested builds](2026-12-21-preserve-technical-module-identity-across-nested-builds.md)
