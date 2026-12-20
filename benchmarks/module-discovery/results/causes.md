# Causes of the deviations

Every deviation of the `full` mode in [report.md](report.md) has one cause below. For each group of cases an analyst followed Step 4's code from `FindModules` (`daodan/core/pipeline/__init__.py`) through the pre-map's sources to the module graph, with the run outputs and the checkout, and gave each deviation line a cause; for every case the counts of its causes add up to its row of the deviation matrix. Three reviewers then tried to refute each cause: they opened every cited line, recounted, and decided the class from the documented contract. Counts are those of one run: the three runs of each case were identical, except polar, where one run of three finished. Code paths are under `daodan/core/`, test paths under `tests/`. Nothing in `daodan/` was changed.

| Class | Meaning |
| --- | --- |
| defect | Step 4 gives an answer its own documented contract says it should not give |
| docs disagree | Daodan's documents, or a document and a test, say two things; the code follows one |
| by design | code, documents and tests agree; the corpus convention differs |
| outside scope | the expected unit is of a family Step 4 does not claim |

## Ranked by impact

The order of [decision rule 3](../README.md#decision-rule): cases affected, then units lost or added, then internal dependencies lost or added, then files given to the wrong unit. The last column applies rule 2 (at least two cases).

| # | Cause | Class | Cases | Units lost | Units added | Edges lost | Edges added | Files wrong | Rule 2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | [C01](#c01) Compose services are build units | docs disagree | 6 | 0 | 56 | 0 | 22 | 0 | the owner settles the contract first |
| 2 | [C03](#c03) Every manifest a tool accepts is a unit, fixtures and templates included | by design | 4 | 0 | 24 | 0 | 0 | 171 | the owner chooses the contract or the corpus convention |
| 3 | [C02](#c02) npm's model reads neither the members nor the links of a Yarn, Bun or pnpm workspace | docs disagree | 4 | 16 | 0 | 79 | 0 | 2807 | the owner settles the contract first |
| 4 | [C22](#c22) The expected unit is of a family Step 4 does not claim | outside scope | 4 | 6 | 0 | 0 | 0 | 84 | the owner decides the scope |
| 5 | [C05](#c05) A folder with only `requirements*.txt` is no module | docs disagree | 2 | 14 | 0 | 0 | 0 | 146 | the owner settles the contract first |
| 6 | [C06](#c06) A Terraform folder is a unit only when it calls a local module | docs disagree | 2 | 4 | 0 | 0 | 0 | 27 | the owner settles the contract first |
| 7 | [C04](#c04) Any file named `setup.py` is a unit | defect | 2 | 0 | 2 | 0 | 0 | 27 | detector work, each in a change of its own |
| 8 | [C07](#c07) A Terraform module call is also a workspace membership | by design | 2 | 0 | 1 | 0 | 82 | 7 | the owner chooses the contract or the corpus convention |
| 9 | [C08](#c08) A Maven reactor is one flat workspace rooted at its first project | defect | 2 | 0 | 0 | 13 | 13 | 0 | detector work, each in a change of its own |
| 10 | [C16](#c16) uv's tree reader drops a package printed without a version | defect | 2 | 0 | 0 | 3 | 0 | 0 | detector work, each in a change of its own |
| 11 | [C15](#c15) Nx's model never starts: the copy's ownership step fails | defect | 1 | 17 | 0 | 46 | 0 | 201 | stays a gap with its cause |
| 12 | [C13](#c13) Gradle's implicit parent projects are units | docs disagree | 1 | 0 | 9 | 0 | 9 | 0 | the owner settles the contract; a gap meanwhile |
| 13 | [C10](#c10) A `pom.xml` outside every reactor states nothing | docs disagree | 1 | 1 | 0 | 3 | 0 | 4 | the owner settles the contract; a gap meanwhile |
| 14 | [C17](#c17) A uv root without a `[project]` table states no unit | by design | 1 | 1 | 0 | 0 | 0 | 43 | stays as documented |
| 15 | [C20](#c20) `jsr.json` is not read | by design | 1 | 1 | 0 | 0 | 0 | 0 | stays as documented |
| 16 | [C11](#c11) Daodan's Gradle init script breaks Isolated Projects | defect | 1 | 0 | 0 | 135 | 0 | 0 | stays a gap with its cause |
| 17 | [C09](#c09) A Maven `<parent>` is no edge | by design | 1 | 0 | 0 | 21 | 0 | 0 | stays as documented |
| 18 | [C12](#c12) Gradle configuration needs `.git`, which the copy does not carry | by design | 1 | 0 | 0 | 9 | 0 | 0 | stays as documented |
| 19 | [C21](#c21) A Deno import map's local path is no dependency | by design | 1 | 0 | 0 | 2 | 0 | 0 | stays as documented |
| 20 | [C18](#c18) A uv path source is read as a workspace member | defect | 1 | 0 | 0 | 0 | 1 | 0 | stays a gap with its cause |
| 21 | [C14](#c14) Gradle plugins from an included build are no dependency | by design | 0 | 0 | 0 | 0 | 0 | 0 | latent: no deviation of its own in these runs |

## Cause by case

Each cell: units lost (−u) or added (+u), edges lost (−e) or added (+e), files given to the wrong unit (f). mall and pdfsam have no scored deviation.

| Cause | actual | bank-of-anthos | blueprint | bruno | full-stack-fastapi | hono | kotaemon | kuvasz | nowinandroid | nx-examples | polar | reflex-llm-examples | spring-boot-admin |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C01 | +1u |  |  | +1u | +6u +4e |  |  | +23u +4e |  |  | +15u +4e |  | +10u +10e |
| C03 |  |  | +1u 2f | +18u 53f |  |  | +1u 6f |  |  |  | +4u 110f |  |  |
| C02 | −14u −30e 2685f |  |  |  | −2u −2e 122f | −8e |  |  |  |  | −39e |  |  |
| C22 | −1u 10f | −3u 46f |  |  |  |  |  | −1u 25f |  |  | −1u 3f |  |  |
| C05 |  |  |  |  |  |  |  | −1u 52f |  |  |  | −13u 94f |  |
| C06 |  | −1u 10f |  |  |  |  |  |  |  |  | −3u 17f |  |  |
| C04 |  |  |  |  |  |  | +1u 15f |  |  |  | +1u 12f |  |  |
| C07 |  | +1u +2e 7f |  |  |  |  |  |  |  |  | +80e |  |  |
| C08 |  | −4e +4e |  |  |  |  |  |  |  |  |  |  | −9e +9e |
| C16 |  |  |  |  |  |  | −2e |  |  |  | −1e |  |  |
| C15 |  |  |  |  |  |  |  |  |  | −17u −46e 201f |  |  |  |
| C13 |  |  |  |  |  |  |  |  | +9u +9e |  |  |  |  |
| C10 |  |  |  |  |  |  |  |  |  |  |  |  | −1u −3e 4f |
| C17 |  |  |  |  |  |  |  |  |  |  | −1u 43f |  |  |
| C20 |  |  |  |  |  | −1u |  |  |  |  |  |  |  |
| C11 |  |  |  |  |  |  |  |  | −135e |  |  |  |  |
| C09 |  |  |  |  |  |  |  |  |  |  |  |  | −21e |
| C12 |  |  |  |  |  |  |  | −9e |  |  |  |  |  |
| C21 |  |  |  |  |  | −2e |  |  |  |  |  |  |  |
| C18 |  |  |  |  |  |  |  |  |  |  | +1e |  |  |
| C14 |  |  |  |  |  |  |  |  |  |  |  |  |  |

## The causes

### C01

**Compose services are build units.** Docs disagree; cases: actual, bruno, full-stack-fastapi, kuvasz, polar, spring-boot-admin.

The Compose model states one `compose-service` unit per service of each resolved stack, and `enrich_with_premap` makes each one a build module of the `docker-compose` ecosystem, with no folder and no file, and a `declares` edge for each `depends_on`. No reference of the corpus has a Compose unit.

- Code: `premap/compose.py:913-915`; `module_derive.py:62`, `:821-823`, `:866-881`, `:957-974`.
- Contract: [docker-compose.md](../../../docs/reference/build-tools/docker-compose.md):31-32 and `tests/test_codebase_map_modules.py:308-323` make each service a module; [modules.md](../../../docs/concepts/modules.md):69 says a Compose file alone is a runtime file and no build unit.
- Review: The analysts classed bruno as a defect and the other five by design; the reviewer gave all six one class.

### C03

**Every manifest a tool accepts is a unit, fixtures and templates included.** By design; cases: blueprint, bruno, kotaemon, polar.

A nested `package.json` outside the workspace globs is its own npm root and a unit, and so are a test fixture, a code-generation template and a cookiecutter `setup.py`. Each unit then takes its folder's files from the enclosing unit. The corpus treats them as data of the enclosing unit.

- Code: `premap/npm.py:86`, `:217`; `build_units.py:877-880`; `module_derive.py:859-885`.
- Contract: [modules.md](../../../docs/concepts/modules.md):22, :33, :47-50, :114; no doc or test sets fixtures or templates apart.

### C02

**npm's model reads neither the members nor the links of a Yarn, Bun or pnpm workspace.** Docs disagree; cases: actual, full-stack-fastapi, hono, polar.

`package.json` names a unit only through `npm query`, which runs on a copy with nothing installed. Without `package-lock.json` the root answers from its manifest alone: in a Yarn or Bun workspace every member reuses the root's empty answer (`model_failed: npm query returned no local package`); in a pnpm workspace every folder is its own root and gets its unit, but no `workspace:`, `file:` or `link:` dependency becomes an edge. Daodan has no Yarn, Bun or pnpm model. In nx-examples it is a second cause behind C15.

- Code: `build_units.py:894`, `:903`; `container_runner.py:118` (no restore for npm); `premap/npm.py:55`, `:184-195`, `:208-221`, `:239-250`; `module_derive.py:800`.
- Contract: [npm.md](../../../docs/reference/build-tools/npm.md):38 and :57-59, [pnpm.md](../../../docs/reference/build-tools/pnpm.md):23 and [upstream-gaps.md](../../../docs/upstream-gaps.md):31 describe this outcome; [yarn.md](../../../docs/reference/build-tools/yarn.md):24 and [bun.md](../../../docs/reference/build-tools/bun.md):23 promise units from the manifests through `npm query`.
- Review: actual's 30 lost edges are 14 memberships and 16 dependencies; hono's 8 are the adapters (its two Deno import-map edges are C21); polar's 39 are npm (its 40th is C16).

### C22

**The expected unit is of a family Step 4 does not claim.** Outside scope; cases: actual, bank-of-anthos, kuvasz, polar.

CocoaPods (actual), a Dockerfile-only service (bank-of-anthos 3, polar 1) and a Helm chart (kuvasz) are units of the corpus; Step 4 has no reader or model for them, so their files go to the enclosing unit.

- Code: `build_units.py:876-904`; `module_derive.py:52-63`.
- Contract: [modules.md](../../../docs/concepts/modules.md):69; [helm.md](../../../docs/reference/build-tools/helm.md):21 (Helm gives profiles only).
- Review: The 84 files are the report's `wrong_outside_scope`.

### C05

**A folder with only `requirements*.txt` is no module.** Docs disagree; cases: kuvasz, reflex-llm-examples.

The `requirements` reader states the folder as a pre-map unit, and `enrich_with_premap` leaves out every unit known only from requirements files. With no build unit, reflex-llm-examples gets one virtual source tree at `.`; kuvasz's `docs` files go to the Gradle root.

- Code: `module_derive.py:857-859`; `premap/requirements.py:4-5`.
- Contract: [modules.md](../../../docs/concepts/modules.md):69-70 and the ADR of 2026-12-12 (lines 28-31) leave these out; [pip.md](../../../docs/reference/build-tools/pip.md):23 and :28 call such a folder a unit of its own.

### C06

**A Terraform folder is a unit only when it calls a local module.** Docs disagree; cases: bank-of-anthos, polar.

The Terraform reader states a `terraform-root` only for a `.tf` file with a top-level `module` block whose source is `./` or `../`. A root that calls only registry modules, or a child module no root calls, gets no unit.

- Code: `build_units.py:777-787`; pinned by `tests/test_codebase_map_manifest_syntax.py:116`.
- Contract: [modules.md](../../../docs/concepts/modules.md):54 and [build-tools/README.md](../../../docs/reference/build-tools/README.md):155, :170 list `*.tf` as a build-unit manifest with no condition; the code and its test add one.
- Review: The analysts classed it a defect; the reviewer found the condition deliberate and pinned by a test, so docs and code disagree.

### C04

**Any file named `setup.py` is a unit.** Defect; cases: kotaemon, polar.

The reader maps every `setup.py` to a Python unit, even when its syntax tree holds no `setup()` call: kotaemon's Gradio page `ktem/pages/setup.py` and polar's `collectors/setup.py` are ordinary modules. Each unit takes its folder's files.

- Code: `build_units.py:880`, `:355-363`; `python_manifests.py:148` (`setup_keywords` gives `{}`).
- Contract: [modules.md](../../../docs/concepts/modules.md):22 and :33: a unit comes from a manifest a build tool reads; no build tool reads these files.

### C07

**A Terraform module call is also a workspace membership.** By design; cases: bank-of-anthos, polar.

For a local `module` source the reader records both a path dependency (`declares`) and a member (`contains`), and a called folder with no unit of its own becomes a `workspace-member` unit. The corpus writes a module call as a dependency only.

- Code: `build_units.py:785-786`; `module_derive.py:268`, `:537`, `:578`.
- Contract: [04-find-modules.md](../../../docs/architecture/steps/04-find-modules.md):117 and :215; `tests/test_codebase_map_modules_core.py:209-213` expects both edges.
- Review: The corpus is not consistent: polar makes every child module a unit, bank-of-anthos folds `modules/ci-cd-pipeline` into its root. Under polar's convention bank-of-anthos's extra unit would be right. The reference was not changed here, because this was seen in Daodan's output; it needs a review of its own.

### C08

**A Maven reactor is one flat workspace rooted at its first project.** Defect; cases: bank-of-anthos, spring-boot-admin.

`maven.read` roots one workspace at the first project `help:effective-pom` prints and makes every other reactor project its member. When the aggregator is not first (bank-of-anthos, whose root inherits from nothing in the reactor) the root is wrong; a nested aggregator (spring-boot-admin-samples) loses its members to the root.

- Code: `premap/maven.py:184-188`.
- Contract: `premap/maven.py:12-13` (members are the folders the root's modules list); [modules.md](../../../docs/concepts/modules.md):258; no test covers either shape.

### C16

**uv's tree reader drops a package printed without a version.** Defect; cases: kotaemon, polar.

Edges between uv units come from `uv tree`, read with a hand-written expression that needs ` v<version>` after the name. A workspace package with a dynamic version is printed without one, its line is skipped, and the unit gets no `depends_on`, with no gap.

- Code: `premap/uv.py:32-33`, `:45`, `:92-96`.
- Contract: [uv.md](../../../docs/reference/build-tools/uv.md):88-89 (edges are lost only when `uv tree` fails, with a gap); [modules.md](../../../docs/concepts/modules.md):40 (nothing is lost silently).
- Review: The polar edge `polar-sdk-e2e → polar-sdk` was a cause of its own for the analyst; the reviewer traced it to this expression (uv 0.11.28 prints a version only when the lock has one).

### C15

**Nx's model never starts: the copy's ownership step fails.** Defect; cases: nx-examples.

The Nx source restores Node first; the consumer's `own` phase (`chown -R 65532:65532 /work`) exits non-zero in all three runs, so nx, tsc and npm-installed fail with `the copy was not given to 65532:65532`. npm alone gives no Yarn members (C02).

- Code: `container_runner.py:121-123`, `:362`; `node_preparation.py:178`, `:246-256`; `container.py:2262`, `:2688-2692`.
- Contract: [nx.md](../../../docs/reference/build-tools/nx.md):22; [container-and-egress.md](../../../docs/architecture/services/container-and-egress.md):107-109.
- Review: Why `chown` fails is not proven: `own.log` is not kept in the run. Only nx-examples enables Yarn lifecycle scripts (`.yarnrc.yml:4`), but nothing shows that this is the trigger.

### C13

**Gradle's implicit parent projects are units.** Docs disagree; cases: nowinandroid.

`include(":core:analytics")` makes Gradle create `:core`, which has no build file. The model lists it, the pre-map makes it a unit without a manifest, and the module graph a build module with no file and a `contains` edge.

- Code: `premap/gradle_model.gradle:16-17`; `premap/gradle.py:196-204`; `module_derive.py:800`, `:869-875`, `:935-954`.
- Contract: `premap/gradle.py:19-21` and `tests/test_codebase_map_premap_versions.py:318-331` keep projects without a build file; [modules.md](../../../docs/concepts/modules.md):33 and :65 say a grouping folder without a manifest is no module.

### C10

**A `pom.xml` outside every reactor states nothing.** Docs disagree; cases: spring-boot-admin.

Maven runs only in the outermost folders with a `pom.xml`; `sample-servlet-graalvm` is listed by no `<modules>`, so it gets `model_unit_missing` and no unit.

- Code: `premap/maven.py:72`, `:17-18`.
- Contract: [maven.md](../../../docs/reference/build-tools/maven.md):94 documents the limit; `premap/gradle.py:43-44` takes the opposite rule for a Gradle build no settings include.
- Review: With a unit, its two dependencies would still not be edges: Maven resolves `depends_on` only inside one reactor.

### C17

**A uv root without a `[project]` table states no unit.** By design; cases: polar.

polar's `dev/cli` has `pyproject.toml` and `uv.lock` but no project and no dependency group; uv states no package and the reader writes `missing uv project`.

- Code: `build_units.py:316-317`; `premap/uv.py:98`, `:113`.
- Contract: [uv.md](../../../docs/reference/build-tools/uv.md):28-29.

### C20

**`jsr.json` is not read.** By design; cases: hono.

The Deno family is read only from `deno.json` and `deno.jsonc`; hono's root `jsr.json` gives no unit and no gap.

- Code: `build_units.py:878`, `:903`; `premap/module_graph.py:281`.
- Contract: [modules.md](../../../docs/concepts/modules.md):49 does not list `jsr.json`.

### C11

**Daodan's Gradle init script breaks Isolated Projects.** Defect; cases: nowinandroid.

nowinandroid sets `org.gradle.isolated-projects=true`. The init script reads every subproject's extensions through `rootProject.allprojects`, also in the included `build-logic`, and Gradle fails the configuration: the units stay, every project dependency is lost (`model_partial`).

- Code: `premap/gradle_model.gradle:53-56`.
- Contract: [gradle.md](../../../docs/reference/build-tools/gradle.md):23 and :40-41 promise the project dependencies of every build Gradle loads.
- Review: 37 of these 135 edges would stay lost after a fix, by C14.

### C09

**A Maven `<parent>` is no edge.** By design; cases: spring-boot-admin.

The Maven model states as `depends_on` only `<dependency>` entries built by the reactor, never `<parent>`. spring-boot-admin's reference writes 21 child → parent build dependencies.

- Code: `premap/maven.py:142-144`, `:180`.
- Contract: [modules.md](../../../docs/concepts/modules.md):257; `tests/test_codebase_map_modules_core.py:120-126`.
- Review: The corpus is split: mall and pdfsam write no `<parent>` edge.

### C12

**Gradle configuration needs `.git`, which the copy does not carry.** By design; cases: kuvasz.

kuvasz's build calls `gitVersion()`; Daodan's copy has no `.git`, Gradle stops while configuring, the projects stay and the dependencies are lost with `model_partial`.

- Code: `tree_scope.py:226`.
- Contract: [container-and-egress.md](../../../docs/architecture/services/container-and-egress.md):94; [gradle.md](../../../docs/reference/build-tools/gradle.md):102; the ADR of 2026-12-06 (lines 42-43) accepts the gap.

### C21

**A Deno import map's local path is no dependency.** By design; cases: hono.

`"hono": "../../../src/index.ts"` in a test's `deno.json` is an alias, not a dependency, and a path resolves only to a unit root.

- Code: `build_units.py:163`, `:187-188`; `module_derive.py:525`.
- Contract: [04-find-modules.md](../../../docs/architecture/steps/04-find-modules.md):174.
- Review: The corpus itself marks both targets undecidable (two units at `.` own `src/`).

### C18

**A uv path source is read as a workspace member.** Defect; cases: polar.

`uv.read` makes every exported package with a directory a member of a workspace rooted at the queried folder. polar's `sdk/e2e` has no workspace, only a path source, yet gets `contains → polar-sdk`.

- Code: `premap/uv.py:103-105`; `module_derive.py:954`.
- Contract: [modules.md](../../../docs/concepts/modules.md):258 (`contains` comes from a member pattern).

### C14

**Gradle plugins from an included build are no dependency.** By design; cases: none in these runs.

The init script reads only the `ProjectDependency` entries of each project's configurations. A convention plugin applied from `build-logic` and `includeBuild` are no such entry; the corpus writes them as build dependencies.

- Code: `premap/gradle_model.gradle:89-95`; `premap/gradle.py:8`.
- Contract: [modules.md](../../../docs/concepts/modules.md):257; [gradle.md](../../../docs/reference/build-tools/gradle.md):40-41.
- Review: Latent in these runs: C11 already loses every Gradle edge of nowinandroid.

## Not scored

- **Names.** Step 4 names a Maven unit by its artifact id (`maven.py:175`) and a Gradle project by its path without the colons (`module_derive.py:860`: `:core:analytics` becomes `core-analytics`); the corpus writes `groupId:artifactId` and the Gradle path. 93 names differ in 5 cases (kuvasz 4, mall 8, nowinandroid 38, pdfsam 21, spring-boot-admin 22). The dash form of a nested Gradle path is in no document ([modules.md](../../../docs/concepts/modules.md):186 says the manifest's name or the folder's).
- **The scorer.** The analysis found four faults of `compare.py`, fixed before this report and covered by tests: an edge cited in a `.tf` file other than the unit's manifest was not asked (polar: 79 dependencies counted as extra); an edge to an unmatched unit was named by its folders, so the four Compose edges of one run merged into one line counted four times; two Compose services with one name in two files were a duplicate; a wrong file under a unit outside the scope was not told apart.
- **Folder of a Compose service.** A module without a folder (a Compose service) shows `.` in the report (`discovery.py` takes the first directory member); no expected unit is of that family, so no score changes.
