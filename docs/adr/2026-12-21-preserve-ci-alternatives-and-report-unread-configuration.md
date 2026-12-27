# Preserve CI alternatives and report unread configuration

- **Status:** Accepted
- **Date:** 2026-12-21

## Context

A CI job can declare several builds, switch directories or depend on a matrix.
GitLab pipelines can import templates from another project. Repositories also
declare pipelines in CI systems Daodan does not parse yet, including extensionless
manifests (`Jenkinsfile`), hidden CI folders (`.circleci/`, `.tekton/`,
`.semaphore/`, `.teamcity/`, `.azuredevops/`, `.jenkins/`,
`.woodpecker/`, `.crow/`) and Kotlin DSL settings (`.teamcity/settings.kts`), both
with and without a Git work tree. Renovate's default `ci` manager patterns omit
several CI pipelines (`tekton`, AppVeyor, AWS CodeBuild, Cirrus CI, Semaphore,
Concourse, TeamCity), anchor `travis`, `woodpecker` and `crow` to the repository
root only, and match Jenkins plugin lists (`plugins.txt`, `plugins.yml`,
`plugins.yaml`) instead of `Jenkinsfile`. Selecting one build or silently dropping
unread pipelines changes what the project appears to do.

## Decision

**Example.** The shop runs `pytest` from a `Jenkinsfile` and keeps an unrelated
`plugins.txt` at the root. Daodan inventories `Jenkinsfile` in the snapshot and in
the `commands` evidence index even without Git, emits one `ci_not_read` gap on
`Jenkinsfile`, and emits none on `plugins.txt` or `.github/workflows/ci.yml`.

Preserve each command site and report the evidence available for it.
`daodan/core/premap/renovate.py` uses `_workflows` to collect workflow facts for
GitHub Actions (`.github/workflows/*.{yml,yaml}`), Forgejo Actions
(`.forgejo/workflows/*.{yml,yaml}`), Gitea Actions (`.gitea/workflows/*.{yml,yaml}`),
GitLab CI (`.gitlab-ci.yml`) and SourceHut Builds (`.build.yml`, `.builds/*.{yml,yaml}`).
`_gitlab_jobs` reads local job definitions. `_alternatives` preserves separate
sites with their working directories and source positions where available.
A literal command, a conditional alternative and an observed execution answer
different questions. Only supported command forms supply typed facts.

Forgejo and Gitea run GitHub's workflow language, so one reader serves the three
folders (27 December 2026). Each forge runs only the first folder it finds and the
checkout does not say which forge runs it: Daodan reads them all. A plain `ubuntu-*`
label counts as Ubuntu. Any other label a runner's administrator defines (`docker`,
`self-hosted`, one that carries its image after `:`) leaves the job unresolved: its
suites, services and Compose commands stay declared and none of its steps is replayed.

Of a step whose text holds a matrix expression, the statements before it declare their
suites as written. The rest declares one only where every row of the matrix gives the
same, and after the suites that any job writes out. No row's value is chosen or kept: the interpreter's
version leaves the recorded command, and a variable that changes with the row is
`computed`. Where another job runs the same suite with no expression in its command,
that job prepares it.

**Example.** `php${{ matrix.php }} ./vendor/bin/phpunit` on PHP 8.3 and 8.4 is one
PHPUnit suite. `cargo test ${{ matrix.args }}` with `--lib` in one row and
`--no-default-features` in the other is two, so Daodan names neither.

Inventory extensionless CI manifests (`Jenkinsfile` in `manifests`), Jenkins Groovy
pipeline scripts (`.groovy` in `documents`) and CI dot directories (`.azure-pipelines`,
`.azuredevops`, `.buildkite`, `.builds`, `.circleci`, `.crow`, `.forgejo`, `.gitea`,
`.github`, `.jenkins`, `.pipelines`, `.semaphore`, `.teamcity`, `.tekton`,
`.woodpecker` in `read_dot_directories`) in `daodan/formats/data/file-formats.json`,
keeping `daodan/formats/data/linguist-catalog.json` aligned
(`daodan.formats.catalog.check`). Record files under `.teamcity/` as file-level
entries (`language` `None` in `daodan/core/file_inventory.py`, matching Linguist's
`(^|/)\.teamcity/` exclusion) so TeamCity Kotlin DSL settings do not classify non-JVM
projects as Kotlin modules or schedule `scip-kotlin`. Include inventoried files matched
by `renovate.unread_ci_file` in both `daodan/core/delegated_tasks/commands.py`
(`_evidence`) and `daodan/core/delegated_tasks/module_commands.py`
(`_operational_files` across shared root CI directories and workspace roots), while
preserving `tree_scope.Perimeter` exclusions (`dependency_directories`, `.git`,
`.daodan`, `.gitignore`, symbolic links and junctions).

Report an unread include with `include_not_read`. For `ci_not_read`, `_other_ci`
confines any scoped target inside the project root via `confinement.safe_subpath`,
walks the project perimeter (`source_files.iter_walked`) and snapshot inventory,
skips pipelines Daodan reads (`ci_file`), and matches each remaining path once
through `matching_ci_managers` (`_ci_patterns`). `_ci_patterns` merges the pinned
Renovate manager defaults from `daodan/data/ci-managers.json`
(`benchmarks/minimum-product/ci_managers.py`) with `CI_PIPELINE_PATTERNS` in
`daodan/core/premap/renovate.py`, where every override or addition comes from an
official CI specification or pinned catalog without generic YAML heuristics:

- `appveyor` (`/(^|/)(?i:\.?appveyor)\.ya?ml$/`): `stack-analyzer/src/rules/ci/appveyor.ts` and AppVeyor `appveyor.yml` specification.
- `aws-codebuild` (`/(^|/)buildspec\.ya?ml$/`): AWS CodeBuild build spec reference (`buildspec.yml`, `buildspec.yaml`).
- `azure-pipelines` (`/(^|/)\.(?:azuredevops|azure-pipelines)/.+\.ya?ml$/`, `/(^|/)\.?azure-pipelines(?:[-.][^/]+)?\.ya?ml$/`): `stack-analyzer/src/rules/ci/azure.ci.ts`, `stack-analyzer/src/provider/base.ts` (`.azure-pipelines`), and Azure Pipelines YAML specification.
- `bitbucket-pipelines` (`/(^|/)bitbucket-pipelines\.ya?ml$/`): `stack-analyzer/src/rules/ci/atlassian.bitbucketpipelines.ts` (replaces Renovate's overly broad `**/*-pipelines.yml`).
- `buildkite` (`/(^|/)(?:\.?buildkite\.ya?ml|\.buildkite/.+\.ya?ml)$/`): Buildkite pipeline specification, anchored to filename boundaries.
- `buildpacks` (`()`): Cloud Native Buildpacks `project.toml` is an image descriptor rather than a CI pipeline, so it is excluded from `ci_not_read`.
- `circleci` (`/(^|/)(?:\.circleci/.+|circle)\.ya?ml$/`): `stack-analyzer/src/rules/ci/circleci.ts` (`.circleci/` and `circle.{yml,yaml}`).
- `cirrus` (`/(^|/)\.cirrus\.ya?ml$/`): `stack-analyzer/src/rules/ci/cirrusci.ts` and Cirrus CI configuration specification.
- `cloudbuild` (`/(^|/)cloudbuild\.ya?ml$/`): Google Cloud Build configuration specification, anchored at filename end.
- `concourse` (`/(^|/)concourse-ci/.+\.ya?ml$/`): `stack-analyzer/src/rules/ci/concourseci.ts` (`concourse-ci/`) and Concourse YAML pipeline specification.
- `crow` (`/(^|/)\.crow(?:/.+)?\.ya?ml$/`): Crow CI workflow syntax (`.crow.{yml,yaml}`, `.crow/**/*.{yml,yaml}`, root and nested directories).
- `droneci` (`/(^|/)\.drone\.ya?ml$/`): `stack-analyzer/src/rules/ci/droneci.ts` and Drone CI pipeline specification (`.drone.yml`, `.drone.yaml`).
- `github-actions` (`/(^|/)\.(?:github/workflows/[^/]+|(?:gitea|forgejo)/workflows/.+)\.ya?ml$/`): workflows not read by `ci_file` (those of a nested folder, and those in a subfolder of `.forgejo/workflows` or `.gitea/workflows`, which both servers run: `ListEntriesRecursiveFast` in their `modules/actions/workflows.go`), excluding `action.{yml,yaml}`, `.github/actions` and `workflow-templates`.
- `gitlabci` (`/(^|/)\.gitlab-ci\.ya?ml$/`) and `gitlabci-include` (`()`): `stack-analyzer/src/rules/ci/gitlab.ci.ts`, anchored and deduplicated for unread nested or `.yaml` pipelines.
- `jenkins` (`/(^|/)Jenkinsfile$/`, `/(^|/)\.jenkins/.+\.(?:groovy|ya?ml)$/`): `daodan/formats/data/linguist-catalog.json` (`Jenkinsfile`), `stack-analyzer/src/rules/ci/jenkins.ts` (`Jenkinsfile`, `.jenkins/`), and Jenkins Pipeline SCM specification, replacing Renovate's `plugins.{txt,yml,yaml}` plugin-list pattern.
- `semaphore` (`/(^|/)\.semaphore/.+\.ya?ml$/`): Semaphore pipeline YAML specification (`.semaphore/semaphore.yml` and pipeline YAMLs under `.semaphore/`).
- `sourcehut` (`/(^|/)(?:\.build\.ya?ml|\.builds/[^/]+\.ya?ml)$/`): `stack-analyzer/src/rules/ci/sourcehut.ts` for nested or `.build.yaml` manifests outside root `ci_file`.
- `teamcity` (`/(^|/)\.teamcity/(?:.+/)?(?!pom\.xml$)[^/]+\.(?:kts|xml|ya?ml)$/`): `stack-analyzer/src/rules/ci/teamcity.ts` (`.teamcity/`), `linguist-catalog.json` (`(^|/)\.teamcity/`), and TeamCity versioned settings specification (`.teamcity/settings.kts` and XML configs, excluding Maven's `pom.xml`).
- `tekton` (`/(^|/)\.tekton/.+\.ya?ml$/`): Tekton Pipelines-as-Code `.tekton/` repository specification (Renovate's default pattern list is empty).
- `travis` (`/(^|/)\.travis\.ya?ml$/`): `stack-analyzer/src/rules/ci/travisci.ts` (`.travis.yml`, `.travis.yaml`, root and nested directories).
- `woodpecker` (`/(^|/)\.woodpecker(?:/.+)?\.ya?ml$/`): Woodpecker CI workflow syntax (`.woodpecker.{yml,yaml}`, `.woodpecker/**/*.{yml,yaml}`, root and nested directories).

Evaluate support on multiple projects. Record unresolved conditions, computed
arguments, unsupported sites and unlabelled commands separately.

## Alternatives considered

- Pick one preferred build. Separate alternatives can have different outputs.
- Infer remote jobs from a template name. The name cannot establish its contents.
- Score a matrix expression as one fixed invocation. Selecting a value requires evidence.
- Keep Renovate's raw `ci-managers.json` alone for `ci_not_read`. It flags generic `plugins.txt` files while leaving eight CI services silent and missing `Jenkinsfile` and hidden CI folders without Git.
- Match generic YAML names such as `pipeline.yaml` anywhere in the tree. That produces false positives on Kubernetes, Helm and Compose manifests.

## Consequences

A job can have a recorded site without a runnable command. A job that ran does
not establish which tests executed. Every recognized unread CI pipeline file
enters the snapshot and `commands` evidence index with or without Git and emits
at most one `ci_not_read` gap, without implying programmatic command extraction
for those CI tools. Report lost matches alongside additions. Missing labels alone
cannot prove a command was invented. The GitLab comparison distinguishes separate
local builds in OpenGym and unread external templates in Apache Answer.

## Evidence

- [Command comparison and remaining gaps](../../benchmarks/minimum-product/w2.md#ci-declarations-d046)
- [Replay of pinned workflow data](../../benchmarks/minimum-product/ci_replay.py)
- [Matrix evidence and limits](../../benchmarks/minimum-product/w2.md#matrix-comparison)
- [Conditional argument and runner controls](../../tests/test_findings_ci_conditions.py)
- [CI visibility, `ci_not_read` matrix and cache invalidation tests](../../tests/test_findings_ci.py)
- [Forgejo and Gitea Actions through the container's command](../../tests/test_forgejo_gitea_actions.py)
- [CI reader](../../daodan/core/premap/renovate.py)

## Related

- [Take programmatic commands from four sources](2026-12-18-take-programmatic-commands-from-four-sources.md)
- [Take command nodes from the build tool first](2026-12-05-take-command-nodes-from-the-build-tool-first-and-read-files-statically-as-a-fallback.md)
