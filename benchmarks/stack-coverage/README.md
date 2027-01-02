# D03 · Stack Analyzer coverage, 2026-12-20

## Directory evidence

**Example.** A shop has `.circleci/config.yml`. The scanner reports the directory. An inventory file
proves that directory exists, but an empty file there gives no proof of a functioning CI pipeline.

Run `gh workflow run stack-analyzer.yml --ref develop -f folders=all`. For a missed case replace
`all` with its name. [The comparison](folders.py) uses one real inventory and scan per commit in
`examples/*/source.json`, without a model or running project code. Each `FOLDER_RESULT` gives the
case, commit and technology IDs with directory signs. For each pair, the first value gives its
status without those signs (`absent`, `mentioned` or `declared`). The second says whether the
[independent references](../step4-baseline/README.md) name the ID. Count a pair once per project.
Blocked cases remain separate. Review missing confirmations against the pinned source before
calling them false positives. A repository's host alone does not establish an application integration.
Keep folder-only matches as mentions unless the evidence identifies a declaration in a file.

[30 December 2026](https://github.com/acaprino/daodan/actions/runs/52849554964), Daodan `fd166e539`,
Stack Analyzer `1.27.6-daodan.33` on Node `22.23.4`. All 254 cases completed. 235 projects had a
directory sign. 165 gained at least one previously absent ID. These counts measure placed signs,
not the recall of the scanner.

| Technology | Already declared | Already mentioned | Newly mentioned | New IDs named in the reference |
|---|---:|---:|---:|---:|
| GitHub | 8 | 62 | 163 | 127 |
| CircleCI | 1 | 0 | 3 | 3 |
| SourceHut Builds | 0 | 0 | 1 | 1 |
| SonarLint | 0 | 0 | 1 | 0 |
| Storybook | 9 | 0 | 0 | 0 |
| Total | 18 | 62 | 168 | 131 |

For the other 37 new pairs, inspect the Git tree at each `source.json` commit. Of the 36 GitHub
cases, 34 contain workflow YAML under `.github/workflows/`. `fiber-go-template` and `tap-adql-sandbox`
both contain `.github/FUNDING.yml`. In `quarkus-super-heroes` the
[SonarLint configuration](https://github.com/quarkusio/quarkus-super-heroes/blob/f2404b0510d03d26238f476fe755e297040ba1c2/.sonarlint/connectedMode.json)
names a project key. No new mention was contradicted at the level of repository configuration.
Service usage and actual execution are unverified. Declaring the folders would have promoted 230
pairs, 225 of them GitHub. All projects in this corpus are hosted on GitHub.

The [nested-directory check](https://github.com/acaprino/daodan/actions/runs/52850110955)
on `b5eb114ea` covers two same-named ancestors sharing a file. Keeping their full paths
distinguishes the sites without changing the project and technology counting unit.

## What Daodan's copy loses

**Example.** A shop keeps its code templates in `.hygen/`, and one of them is a `package.json` that names React. The
scanner alone finds React there. Daodan does not enter that folder, because no criterion of
[the register](../../daodan/formats/data/file-criteria.json) names it, so the sign is lost. A Dockerfile in `.docker/` is
read: the module of the Dockerfiles names that folder.

The same command also runs the scanner alone on each checkout. `handoff` counts its signs and declarations, and those
missing from its answer on Daodan's copy, by reason. `uncollected` must be empty: it names a file of a kind the register
lacks, and the case then fails.

[30 December 2026](https://github.com/acaprino/daodan/actions/runs/52863539251), Daodan `64a439dc`, Stack Analyzer
`1.27.6-daodan.34` on Node `22.23.4`, all 254 cases. The third row leaves out the 12 signs `flame` lost in `.docker/`, the
only case that lost any there: [run again](https://github.com/acaprino/daodan/actions/runs/52866272209) on Daodan
`99506ea2`, which enters that folder, it loses none of them.

| Signs and declarations | Count |
|---|---:|
| Given by the scanner alone | 85,693 |
| Lost in documentation and generated files, left out on purpose | 2,984 |
| Lost in 29 folders that start with a dot and no criterion names, in 29 projects | 191 |
| Lost on a folder without a collected file, a committed `dist/`, a link or a binary | 123 |
| Lost because the register lacks the kind of file | 0 |

Of the 191, `.hygen` holds 50 in one project (code templates). `.docker-compose` holds one, in `gin-vue-admin`, and is the
one that says how a project runs.

Since 2 January 2027 the walk also reads pip's requirements files that Git tracks in a dot folder. Two files of `tqdm`, in
`.meta/`, come back. The 191 was not counted again.

## Releases of the lockfiles

**Example.** The shop's `web/yarn.lock` holds `vue` `3.5.22`. Here it counts as one file of `yarn.lock` with one release
and no group. The shop's `package-lock.json` was written by npm 11. It is not counted, because Step 4 reads it.

The table was measured before Mercury. Since `1.27.6-daodan.38` Mercury's own readers take `yarn.lock`, `bun.lock` and
`pnpm-lock.yaml` 9, so a new run counts only the other files. Those readers have their own
[comparison](../dependency-check/lockfiles/README.md).

The same command counts what OSV-SCALIBR's readers give for the
[lockfiles](../../docs/architecture/steps/03-recognize-stack.md#lockfiles). In the `lockfiles` of each `FOLDER_RESULT`,
`names` gives for each name of a file how many there are, their releases, those with a group and the entries left out.
`unread` names the files that were not read whole, with the reason, and `empty` those that gave nothing.

[31 December 2026](https://github.com/acaprino/daodan/actions/runs/52985939914), Daodan `bf072c0c7`, Stack Analyzer
`1.27.6-daodan.36` on Node `22.23.4`, all 254 cases.

| Lockfile | Projects | Files | Releases | With a group | Entries left out |
|---|---:|---:|---:|---:|---:|
| `pnpm-lock.yaml` | 36 | 49 | 46,671 | 46,671 | 14 |
| `Cargo.lock` | 38 | 52 | 22,318 | 0 | 0 |
| `yarn.lock` | 21 | 27 | 22,139 | 0 | 0 |
| `uv.lock` | 28 | 34 | 3,690 | 0 | 0 |
| `bun.lock` | 8 | 11 | 3,190 | 0 | 0 |
| `Gemfile.lock` | 9 | 11 | 1,475 | 0 | 1 |
| `package-lock.json`, format 1 | 1 | 1 | 1,421 | 1,421 | 0 |
| `packages.lock.json` | 3 | 24 | 1,367 | 0 | 47 |
| `composer.lock` | 4 | 4 | 802 | 802 | 0 |
| `pubspec.lock` | 2 | 3 | 455 | 5 | 4 |
| `mix.lock` | 4 | 4 | 433 | 0 | 15 |
| `Podfile.lock` | 5 | 7 | 401 | 0 | 0 |
| `poetry.lock` | 3 | 3 | 215 | 165 | 0 |
| `buildscript-gradle.lockfile` | 1 | 1 | 153 | 0 | 0 |
| `pdm.lock` | 1 | 4 | 115 | 52 | 0 |
| `Package.resolved` | 9 | 11 | 64 | 0 | 6 |
| `pylock.toml` | 1 | 1 | 10 | 0 | 0 |
| `stack.yaml.lock` | 1 | 1 | 10 | 0 | 0 |
| `packages.config` | 1 | 1 | 5 | 0 | 0 |
| Total | 141 | 249 | 104,934 | 49,116 | 87 |

- **Not read whole:** the `pnpm-lock.yaml` of `sveltekit-realworld`, which has the key `devalue@5.8.1` twice (`invalid`).
- **Gave nothing:** the `pnpm-lock.yaml` at the root of `polar`, where only pnpm 11 itself is locked, its
  `dev/cli/uv.lock`, the `cabal.project.freeze` of `postgrest` and one of the two `yarn.lock` of `bootzooka`.
- **Not in these projects:** `Manifest.toml`, `Pipfile.lock`, `conan.lock`, `gems.locked`, `gradle.lockfile`,
  `npm-shrinkwrap.json` of npm 6, `paket.lock`, `rebar.lock`, `renv.lock` and `pylock.<name>.toml`. Only the sample of the
  [reader test](../../mercury/src/lockfiles.test.ts) proves these readers.

The table says how much the readers find. It does not prove that each release is the right one: the samples of the test
do that, one for each file name.

## Catalogue coverage

For D03.2b, see the [four Kiri observations and attribution decisions](ownership.md) and the
[comparison by site](module-comparison.json). The additional 12 controls have a separate denominator.
For D03.2c, see the [image registries in the services list](registries.md).
For D03.2d, see the [build tool sites and negative controls](build-tools.md).
For D03.2f, see the [first five recurring technologies](recurring-1.md),
the [second group and CocoaPods file inventory](recurring-2.md) and the
[last 26 technologies and ten catalog corrections](recurring-rest.md).

Open [matrix.json](matrix.json) at `D03.2` for the ordered shortlist. Look up a key in
`matrix` for projects, sites, reader, limits, official source and a positive and negative example.
The [step 3 contract](../../docs/architecture/steps/03-recognize-stack.md) turns inventoried files into
technology signs. The unit here is one technology in one pinned repository, regardless of workspace size.
The audit covers 238 repositories and 1,880 modules. It measures no throughput.

To read the first five investigations in PowerShell, including their sites and controls, use

```powershell
$audit = Get-Content -Raw -Encoding utf8 benchmarks/stack-coverage/matrix.json | ConvertFrom-Json
$audit.matrix | Where-Object queue -eq 'D03.2' | Select-Object -First 5 | ConvertTo-Json -Depth 8
```

**The published count of 1,337 is a count of registrations.** Ten lack a detector, even though
the registry calls them `full`. By inspection, 41 others have only their own host or environment
signals. Neither the published count nor the 479 historical matches below estimates current accuracy.

## What is covered

| Population | Count | Interpretation |
|---|---:|---|
| [Registry](../../daodan/data/service-registry.json) | 2,685 | 857 IDs have a reference in the corpus. 1,828 have insufficient reference evidence. |
| Registry without a registration | 1,348 | 74 occur in references. 68 have no detector, Compose is partial, four overlap another identity, one is a naming conflict. |
| Registrations | 1,337 | 1,276 direct with a channel beyond mentions, 41 own mention channels only, 8 shared parser outputs, 2 inferred parents and 10 names only. |
| Dedicated readers | 10 | Seven IDs select six entry readers at step 6. Three have style readers at step 5. |
| Historical positive matches | 1,469 pairs, 479 IDs | A reference and an observed ID coincide on the same repository and commit in the older 64-project run. |

The [published catalog](../../docs/reference/stack-catalog.md) gives 212 frameworks and 217 libraries.
Eight frameworks and two libraries get 100%, the other 419 get 50%. The 185 tools and 723 services with a
registration get full support for detection alone. This reproduces the meaning of
[`support`](../../daodan/core/registry_build.py#L101-L109) and the [support guide](../../docs/technology-support.md).
The pages were read manually. No documentation file is input to the generator.

1. **Catalog discrepancy.** [The rule completeness contract](../../stack-analyzer/src/rules/quality.test.ts)
   explicitly sets aside `fabric`, `meilisearchcloud`, `railway.mongodb`, `railway.mysql`, `railway.postgres`,
   `railway.redis`, `replit.postgres`, `typesensecloud`, `apple.maps` and `vialink`. Reconcile the public
   description with these exceptions before claiming detection. PeopleInSpace shows MapKit, which has its own ID.
   The Fabric CMS entry cannot stand for React Native Fabric.
2. **Mention and declaration.** [Step 3 selection](../../daodan/core/stack_recognition.py#L394-L409)
   requires a declared sign from the scanner. Host and environment mentions cannot select a reader.
   A child can also supply evidence to its parent, so `mention_only` describes the ID's own fields.
   The eight shared IDs are `cargo`, `phpcomposer`, `exunit`, `mapkit`, `swiftui`, `uikit`, `winforms` and `wpf`.
   The two parent IDs are `adobe` and `microsoft`.
3. **Ownership.** The current [step 4 routing table](../../daodan/data/build-tools.json) lists 14 IDs and
   16 distinct source names, including `npm-installed`, omitted from the narrative list in
   [step 4](../../docs/architecture/steps/04-find-modules.md). Multiple IDs can select the same source.
   When the scanner fails, all sources remain eligible. An empty successful result leaves ungated sources
   eligible. Noir remains independent at step 6. A missing ID can change step 7 planning without proving a
   failed launch. Step 9 consumes package and version facts separately. A missing product label does not
   establish a missing inventory record or a missed advisory.

### Dedicated readers

| ID | Reader | Projects with reference | Historical .8 matches |
|---|---|---:|---:|
| angular | step 6 templates | 5 | 3 |
| astro | step 6 templates, also step 5 styles | 7 | 1 |
| nextjs | step 6 routes | 17 | 6 |
| nuxtjs | step 6 routes | 3 | 3 |
| reactrouterdom | step 6 routes, shared | 17 | 7 |
| remixrun | step 6 routes, shared | 1 | 0 |
| sveltekit | step 6 routes | 3 | 1 |
| sveltejs | step 5 styles | 5 | 2 |
| tailwind | step 5 utilities | 39 | 16 |
| vue | step 5 styles | 17 | 8 |

The populations differ. For example, Next.js has six matches in six comparable archives and eleven
projects outside that run. Opengist's Vue reference is under `docs/package.json#L16`. Check exclusions
before interpreting that historical absence. The table measures ID matches, never reader success.

### What the six module records show

The [171 labels that name an ID](../stack-review/cases.json) yield 173 literal ID comparisons.
Two labels each allow two technology IDs. A package can also satisfy a label. Read this table as a
comparison of individual ID assignments at step 4, without inferring the accuracy of step 3.

| Expectation in the label | ID assigned to the root | ID absent from the root | Root unavailable |
|---|---:|---:|---:|
| Positive | 59 | 41 | 31 |
| Negative | 2 | 30 | 10 |

The two negative controls with an assigned ID are NormCap (MkDocs) and Paperless (Playwright).
For positive labels, check alternatives and ownership first. Healthchecks label 16 accepts any
one of `postgresql`, `postgresql-cncf` or `docker:postgres`.

## D03.2

[First per-module comparison](modules.md) on six pinned repositories and four controls. The .22 archive
meets 41 of 43 site expectations. One virtual-root control regressed. See the separate assignment counts
before using these results for Step 4. The figures in the original audit below remain pinned to its own revision.

The 126 rows comprise 68 missing detectors on registry entries, 40 proposed identities outside the
registry, 10 partial cases, six inventory gaps, one measured omission and one contradicted assignment.
72 names appear in two or more projects. Leave the other 54 as evidence requests unless independent
projects reproduce the behaviour. The [review data](review.json) records the judgments and publisher links.
Examples in the matrix describe proposed controls. They have not been executed.

| Rank | Projects | Score | First experiment | Nearby negative and effect |
|---:|---:|---:|---|---|
| 1 | 52 | 210 | [Compose](https://docs.docker.com/compose/intro/compose-application-model/) with a service build or [include](https://docs.docker.com/reference/compose-file/include/). See BookStack `docker-compose.yml:7` and Healthchecks `docker/docker-compose.yml:6`. | Dockerfile alone. [The parser](../../stack-analyzer/src/rules/spec/docker/component.ts#L11-L51) already identifies Docker. Preserve that result and measure the separate Compose ID. Its step 4 source runs independently. |
| 2 | 35 | 195 | [uv](https://docs.astral.sh/uv/concepts/projects/layout/#the-lockfile) with `uv.lock` beside `pyproject.toml`. NormCap label 15 and Paperless have the lock. | A generic `pylock.toml`. The [rule](../../stack-analyzer/src/rules/tool/uv.ts) requires the Python distribution. NormCap lacks the assignment but its step 4 uv source ran through Python. |
| 3 | 68 | 140 | [Docker Hub](https://docs.docker.com/reference/cli/docker/image/tag/) with an explicit `docker.io/library/redis:7`. Review Healthchecks label 14 and Actual's publish workflow. | A private mirror. Keep an unqualified image's default separate from proof of contact. |
| 4 | 41 | 122 | [GitHub Container Registry](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry) with `ghcr.io/owner/image:tag`. Compare Opengist release workflow lines 56 and 57. | GitHub checkout alone. Preserve the step 4 image identity without claiming step 7 pulled it. |
| 5 | 27 | 114 | [pip](https://pip.pypa.io/en/stable/reference/requirements-file-format/) invocation linked to the file it consumes. Recheck Bakerydemo and Healthchecks. | A requirements file alone can be read by uv. The [pip rule](../../stack-analyzer/src/rules/tool/pip.ts) matches the distribution itself. Python can select the same sources. |

**Counts are exposure, not failures.** The Compose row has 52 named projects. Separately, 40 projects
cite a service in a default Compose file, including ten outside those 52. 27 of the 35 uv projects have a
recorded uv lock. All 27 pip references lack a more specific label or toolchain site in the extracted
facets. Confirm the command before changing the rule. Docker Hub and GHCR can coexist.

### Controls to keep with the first experiments

1. **Clojure and file admission.** [Three archived real cases](../tool-coverage/results/clojure-stack.json)
   report a missing Clojure ID. They are outside the 238 and are not added to Biff's count. The
   [rule](../../stack-analyzer/src/rules/language/clojure.ts) has only `.clj`, which step 1 did not collect at the
   audited revision. It does [since 30 December 2026](../../daodan/formats/data/file-criteria.json). Biff has `dev/tasks.clj` and
   [`deps.edn`](https://clojure.org/reference/deps_edn). A generic EDN file is the negative. Check
   step 1 before changing step 3. Scala, Lua, Ada, CoffeeScript, GLSL, Haskell and Perl have comparable
   static gaps. The Clojure and sbt models at step 4 can still run.
2. **MkDocs and Zensical.** NormCap's negative label 26 conflicts with a root MkDocs assignment.
   [The filename rule](../../stack-analyzer/src/rules/ssg/mkdocs.ts#L7) also matches a configuration
   [Zensical can use](https://zensical.org/docs/setup/basics/). Compare NormCap label 12 and Paperless
   label 11 with Atuin label 56 for Material. Preserve both IDs if both are declared. The raw sign was
   not retained, so the cause remains a hypothesis.
3. **React Router and Remix.** A declaration of [`@react-router/dev`](https://reactrouter.com/api/other-api/dev)
   or [`@remix-run/dev`](https://v2.remix.run/docs/other-api/dev/) can satisfy the
   [reader](../../daodan/core/entry_points/react_router.py#L35) without selecting it at step 3.
   Compare the [React Router](../../stack-analyzer/src/rules/ui/reactRouterDom.ts) and
   [Remix](../../stack-analyzer/src/rules/framework/remixrun.ts) dependency lists. A local alias of an
   unrelated npm package is a negative. No CLI-only failure rate is available.
4. **Playwright belongs to the project.** Paperless label 47 places it in `src-ui`. Label 37
   contradicts assignment at the root. The CI image in `.github/workflows/ci-frontend.yml` is a
   separate site. Investigate ownership at step 4 before changing detection.
5. **Homonyms.** The language [Swift](https://www.swift.org/about/) links to OpenStack storage in the
   registry. Bluesky's Ozone label points to a different product from its Safelink API. Keep both
   conflicts visible. The Go syntax highlighter Chroma and the Chroma database have separate identities.

## Reproduce the report

Run from the Daodan root with Git history and the already installed Python 3.12+ environment, tree-sitter
0.26.0 and tree-sitter-language-pack 1.13.5. Pass the existing grammar directory containing the Python and
TypeScript parsers. The command only aggregates saved data and rewrites this benchmark's JSON report.

```powershell
.venv/Scripts/python.exe -I -B -X utf8 benchmarks/stack-coverage/audit.py "$env:LOCALAPPDATA/Daodan/grammars/tree-sitter-language-pack/v1.13.5/libs"
```

1. [audit.py](audit.py) reads Git objects at `4b2384202d86de08d56bbcbabdae7ec4b19bf5ab` with
   `git ls-tree` and `git cat-file --batch`. Tree-sitter queries read registrations, nonempty channels,
   literal dependency names, exception groups and `registry_build.READERS`. The CLI catalog omits
   callbacks. A registration in source alone cannot establish that the packaged CLI ran a particular rule.
   Literal matches do not cover expressions, callbacks or aliases. Suffix differences compare lists only.
   A named manifest such as `build.zig` may still enter the inventory.
2. Only [reference cases](../../docs/reference/reference-corpus.md) with `graph.json` count. Join exact IDs,
   reviewed aliases, case-folded IDs and unique names. Preserve explicit external registry IDs.
   Split ambiguous SQLx and WireMock by module tool where possible. A historical result never adds a
   reference. No file in `examples/` was changed. Raw source, credentials and Markdown are not scanned.
3. Match [archived IDs](../../tests/fixtures/benchmarks/project-model/results/daodan_stack.json) to
   [the old fixture pins](https://github.com/acaprino/daodan/tree/3e5513e9d43836af1997fa17a81bd8787339b722/benchmarks/project-model/fixtures)
   by fixture key, then to current cases by exact repository and commit. Of 186 fixtures, 64 match.
   The [historical run](https://github.com/acaprino/daodan/actions/runs/46308385640) used
   `1.27.6-daodan.8` and the derived technologies record. It dropped extension evidence.
   Of 1,673 project/ID pairs, 1,469 align and 204 lack a matching reference. Leave those 204 unjudged.
4. Read [six frozen assignments](../stack-review/inputs/) from `b0399769` with `.18` and
   [independent labels](../stack-review/cases.json). Four projects overlap the 64. There are 66 distinct
   projects with either record and 172 without either. Match technology IDs literally at the physical
   root. Package-only positives supply component evidence. Missing physical owners stay unscored.
   Also use [service sites](../../tests/fixtures/benchmarks/project-model/service-rule-evidence.tsv) for
   corpus slugs and successful frozen Renovate extractions only to corroborate a name in its recorded
   owning manifest. Ignore skipped dependencies and custom registry URLs.
5. Review the current rules and the [official sources and controls](review.json) before updating any pin.
   Keep the historical versions separate. The [report tests](test_audit.py) are for an authorized remote
   Python environment with the benchmark files. No tests, builds, lint, new workflows, live scans,
   model calls or Modal runs were started here.

The packaged analyzer is `1.27.6-daodan.21`, SHA-256
`cbe585e253e978473e9adde54f557be7b0ed307ebd8583917b4104de697b1b75` by `Get-FileHash`.
The [existing CI run](https://github.com/acaprino/daodan/actions/runs/50475967882) covers its packaging.
`git ls-remote` returned `14b97f27855679ec02bfae28ed8aa2af03704547` for both Specfy HEAD and v1.27.6.
No upstream intake, licensing change, new shipped ID, reader, dependency or secret rule is part of this audit.
The [source notices](../../daodan/data/REGISTRY-NOTICES.md) still apply. The rollback set is this directory.

## Matrix fields and ordering

| Field | Reading |
|---|---|
| `key`, `registry`, `support`, `category` | Raw registry fields where present. `candidate:` and `format:` are audit keys only. A null category preserves the raw metadata. |
| `rule`, `literal_rules` | Registration site and channels, or null. A matching literal elsewhere suggests a related ID. Check ecosystem and scope before merging anything. |
| `reader`, `step4`, `independent_step4` | Dedicated reader, gated step 4 sources, and separately reviewed ungated paths relative to `daodan/core`. A missing field implies no documented link here. |
| `evidence`, `projects`, `file_hints` | One locator per project and facet. Module, tool and language point to the owning manifest. External and system fields locate service references. Frameworks, services, formats and chain sites come from expected.json. File hints are separate from named projects and scoring. |
| `anchored_projects` | Projects with a cited system node, external name in the system map, framework, service, chain site, review label, component, service-rule site or matching frozen declaration. No guarantee that the current scanner accepts that file. |
| `hit_08`, `absent_08`, `unlabelled_08` | Match, reference without that ID in the old record, or old output without a reference. An absence can reflect a newer rule, a different perimeter or historical filtering. |
| `assigned_18`, `module_labels_18` | Step 4 assignment, then per-ID controls with zero-based label indices. Null means no physical owner. Multiple acceptable IDs can share an index. |
| `signal`, `review` | Official evidence, proposed positive and nearby negative, plus the downstream concern. `registry_site` preserves the supplied site even when it conflicts. |
| `components`, `package_lookups`, `candidate_lookups`, `project_source` | Recorded coordinates, registry URLs for investigation, search links inferred from a module tool, and a pinned project. Only `signal.official` is a reviewed publisher or specification reference. |

`matrix` is sorted by descending `score = (min(projects, 50) + 10 × impact) × confidence`, then
impact, confidence, projects and ascending key. This is an editorial priority for investigation.
The cap limits domination by ubiquitous tools. Impact 3 means source selection or build context, 2
means tooling, reader, service or launch context, 1 means mainly identification. Confidence 3 means
concrete contradiction or corroborated mechanism, 2 means documented signal with reference evidence,
1 means ambiguous, historical-only or weak evidence, 0 means no reference. Explicit judgments in
`review.json` override defaults. `inventory` has score zero. Counts are by project, never by occurrence.

- `D03.2` contains the candidates for focused measurement. Each has a source and paired examples.
- `other` holds responsibility, metadata and identity overlaps. `verify` separates older absences,
  potential reader-selection failures and names requiring disambiguation.
- `inventory` preserves matches, unmeasured entries, roles, protocols, formats and names without evidence.

The 7,351 rows include 2,685 registry IDs, 117 format labels and 4,549 candidate labels. They are
not 7,351 distinct products. All out-of-registry product candidates with five or more projects have
reviewed sources. The remaining 4,063 unresolved labels occur in one to four projects, including 3,463
singletons. Their names alone cannot establish the publisher. Package lookups, project roles and
unreviewed aliases are leads only. No present-day precision or recall is claimed.

This audit required reproduction on multiple projects. For a new investigation, freeze positive and
negative sites and record the expected ID, path, line, strength, module and downstream reader. A single
project can expose a general mechanism. Compare actual `stack.json` at step 3 separately from step 4
assignments. Follow the [stack-catalog profile](../../.claude/agents/stack-catalog.md) for a future change,
including the dependency and credential reviews. Fresh evidence from real tools requires an explicit owner
request and a [GitHub Actions run](../../docs/development.md#real-proofs).
