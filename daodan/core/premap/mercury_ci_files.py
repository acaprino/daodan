"""Project paths for CI readers and gaps for recognized, unsupported pipelines."""
from __future__ import annotations

from functools import lru_cache
from pathlib import PurePosixPath
import re

from daodan.core.analysis_services import FactContext, FactResult
from daodan.core.premap import compose
from daodan.core.premap.mercury_readers import GITLAB, SOURCEHUT, SOURCEHUT_DIR, WORKFLOW_FOLDERS

NAME, VERSION, RANK = "mercury-ci-files", "daodan/premap/v1", "reader"
CACHE_KEYS = ("ci-pipeline-patterns-v1",)


def _inside(path: str, folder: str) -> bool:
    # not `paths.inside`, which holds every path in '/', a CI step's absolute working-directory
    return folder == "." or path == folder or path.startswith(folder + "/")


def _yaml_of(rel: str, folder: str) -> bool:
    """Whether `rel` is a YAML file directly in `folder`, not in one of its subfolders."""
    path = PurePosixPath(rel)
    return path.parent == PurePosixPath(folder) and path.suffix in (".yml", ".yaml")


def is_sourcehut(rel: str) -> bool:
    """Whether SourceHut Builds reads `rel` as a build manifest (`.build.yml` or `.builds/*.{yml,yaml}`)."""
    return rel == SOURCEHUT or _yaml_of(rel, SOURCEHUT_DIR)


def is_workflow(rel: str) -> bool:
    """Whether GitHub, Forgejo or Gitea Actions reads `rel` as a workflow."""
    return any(_yaml_of(rel, folder) for folder in WORKFLOW_FOLDERS)


def in_workflows(rel: str) -> bool:
    """Whether `rel` lies in a folder of workflows (`WORKFLOW_FOLDERS`): what it states is of the whole project."""
    return any(_inside(rel, folder) for folder in WORKFLOW_FOLDERS)


def ci_file(rel: str) -> bool:
    """Whether Daodan reads `rel` as a pipeline: GitHub, Forgejo or Gitea Actions, GitLab CI or SourceHut Builds."""
    return rel == GITLAB or is_sourcehut(rel) or is_workflow(rel)


# Declarative CI pipeline patterns where generic manager defaults
# are absent, target non-pipeline files (`jenkins` plugin lists, `buildpacks` `project.toml`, `github-actions`
# `action.yml` and `workflow-templates`), duplicate another manager (`gitlabci-include`, `bitbucket-pipelines`
# `*-pipelines.yml`), leave dots or ends unanchored (`azure-pipelines`, `buildkite`, `cloudbuild`, `gitlabci`), or
# anchor to the root only (`travis`, `woodpecker`, `crow`):
# - appveyor: `mercury/src/rules/ci/appveyor.ts` (`.appveyor.{yml,yaml}`) and AppVeyor `appveyor.yml` spec
# - aws-codebuild: AWS CodeBuild build spec reference (`buildspec.yml`, `buildspec.yaml`)
# - azure-pipelines: `mercury/src/rules/ci/azure.ci.ts`, `mercury/src/provider/base.ts`
#   (`.azure-pipelines`), and Azure Pipelines YAML spec (`azure-pipelines*.{yml,yaml}`, `.azuredevops/*.{yml,yaml}`)
# - bitbucket-pipelines: `mercury/src/rules/ci/atlassian.bitbucketpipelines.ts` (`bitbucket-pipelines.{yml,yaml}`)
# - buildkite: Buildkite pipeline spec (`buildkite.{yml,yaml}`, `.buildkite.{yml,yaml}`, `.buildkite/**/*.{yml,yaml}`)
# - buildpacks: Cloud Native Buildpacks `project.toml` is an image descriptor, not a CI pipeline (disabled)
# - circleci: `mercury/src/rules/ci/circleci.ts` (`.circleci/**/*.{yml,yaml}`, `circle.{yml,yaml}`)
# - cirrus: `mercury/src/rules/ci/cirrusci.ts` and Cirrus CI spec (`.cirrus.yml`, `.cirrus.yaml`)
# - cloudbuild: Google Cloud Build config spec (`cloudbuild.yaml`, `cloudbuild.yml`, anchored at filename end)
# - concourse: `mercury/src/rules/ci/concourseci.ts` (`concourse-ci/`) and Concourse YAML pipeline spec
# - crow: Crow CI workflow syntax (`.crow.yml`, `.crow.yaml`, `.crow/**/*.yml`, `.crow/**/*.yaml`)
# - droneci: `mercury/src/rules/ci/droneci.ts` and Drone CI pipeline spec (`.drone.yml`, `.drone.yaml`)
# - github-actions: workflow directories (`WORKFLOW_FOLDERS`; `ci_file` leaves out what Daodan reads), excluding
#   `action.{yml,yaml}`, `.github/actions`, `workflow-templates`. Forgejo and Gitea also run the workflows in subfolders
#   of theirs, which Daodan does not read
# - gitlabci / gitlabci-include: `mercury/src/rules/ci/gitlab.ci.ts` (`.gitlab-ci.{yml,yaml}`, deduplicated)
# - jenkins: `daodan/formats/data/linguist-catalog.json` (`Jenkinsfile`), `mercury/src/rules/ci/jenkins.ts`
#   (`Jenkinsfile`, `.jenkins/`), and Jenkins Pipeline SCM spec (replaces Renovate's `plugins.{txt,yml,yaml}`)
# - semaphore: Semaphore pipeline YAML reference (`.semaphore/semaphore.yml` and pipeline YAMLs in `.semaphore/`)
# - sourcehut: `mercury/src/rules/ci/sourcehut.ts` (`.build.{yml,yaml}`, `.builds/*.{yml,yaml}`; root read by `ci_file`)
# - teamcity: `mercury/src/rules/ci/teamcity.ts` (`.teamcity/`), `linguist-catalog.json` (`(^|/)\.teamcity/`),
#   and TeamCity versioned settings spec (`.teamcity/settings.kts` and XML configs, excluding Maven's `pom.xml`)
# - tekton: Tekton Pipelines-as-Code repository spec (`.tekton/*.yaml`, `.tekton/*.yml`; Renovate's default is empty)
# - travis: `mercury/src/rules/ci/travisci.ts` (`.travis.yml`, `.travis.yaml`, root and nested folders)
# - woodpecker: Woodpecker CI workflow syntax (`.woodpecker.yml`, `.woodpecker.yaml`, `.woodpecker/**/*.{yml,yaml}`)
CI_PIPELINE_PATTERNS: dict[str, tuple[str, ...]] = {
    "appveyor": ("/(^|/)(?i:\\.?appveyor)\\.ya?ml$/",),
    "aws-codebuild": ("/(^|/)buildspec\\.ya?ml$/",),
    "azure-pipelines": (
        "/(^|/)\\.(?:azuredevops|azure-pipelines)/.+\\.ya?ml$/",
        "/(^|/)\\.?azure-pipelines(?:[-.][^/]+)?\\.ya?ml$/",
    ),
    "bitbucket-pipelines": ("/(^|/)bitbucket-pipelines\\.ya?ml$/",),
    "buildkite": ("/(^|/)(?:\\.?buildkite\\.ya?ml|\\.buildkite/.+\\.ya?ml)$/",),
    "bitrise": (r"/(^|/)bitrise\.ya?ml$/",),
    "buildpacks": (),
    "velaci": (r"/(^|/)\.vela\.ya?ml$/",),
    "circleci": ("/(^|/)(?:\\.circleci/.+|circle)\\.ya?ml$/",),
    "cirrus": ("/(^|/)\\.cirrus\\.ya?ml$/",),
    "cloudbuild": ("/(^|/)cloudbuild\\.ya?ml$/",),
    "concourse": ("/(^|/)concourse-ci/.+\\.ya?ml$/",),
    "crow": ("/(^|/)\\.crow(?:/.+)?\\.ya?ml$/",),
    "droneci": ("/(^|/)\\.drone\\.ya?ml$/",),
    "github-actions": ("/(^|/)\\.(?:github/workflows/[^/]+|(?:gitea|forgejo)/workflows/.+)\\.ya?ml$/",),
    "gitlabci": ("/(^|/)\\.gitlab-ci\\.ya?ml$/",),
    "gitlabci-include": (),
    "jenkins": ("/(^|/)Jenkinsfile$/", "/(^|/)\\.jenkins/.+\\.(?:groovy|ya?ml)$/"),
    "semaphore": ("/(^|/)\\.semaphore/.+\\.ya?ml$/",),
    "sourcehut": ("/(^|/)(?:\\.build\\.ya?ml|\\.builds/[^/]+\\.ya?ml)$/",),
    "teamcity": ("/(^|/)\\.teamcity/(?:.+/)?(?!pom\\.xml$)[^/]+\\.(?:kts|xml|ya?ml)$/",),
    "tekton": ("/(^|/)\\.tekton/.+\\.ya?ml$/",),
    "travis": ("/(^|/)\\.travis\\.ya?ml$/",),
    "woodpecker": ("/(^|/)\\.woodpecker(?:/.+)?\\.ya?ml$/",),
}
PROJECT_FILES = {
    **{technology: (f"{folder}/", "action.yml", "action.yaml",
                    r"/(?:^|/)(?:workflow-templates|\.(?:github|gitea|forgejo)/(?:workflows|actions))/.+\.ya?ml$/")
       for technology, folder in zip(("github.actions", "forgejo.actions", "gitea.actions"), WORKFLOW_FOLDERS)},
    "appveyor": CI_PIPELINE_PATTERNS["appveyor"],
    "atlassian.bitbucketpipelines": CI_PIPELINE_PATTERNS["bitbucket-pipelines"],
    "aws.codebuild": CI_PIPELINE_PATTERNS["aws-codebuild"],
    "azure.ci": (".azure-pipelines/", ".azuredevops/", ".pipelines/", *CI_PIPELINE_PATTERNS["azure-pipelines"]),
    "buildkite": (".buildkite/", *CI_PIPELINE_PATTERNS["buildkite"]),
    "circleci": (".circleci/", *CI_PIPELINE_PATTERNS["circleci"]),
    "cirrusci": CI_PIPELINE_PATTERNS["cirrus"],
    "concourseci": CI_PIPELINE_PATTERNS["concourse"],
    "droneci": CI_PIPELINE_PATTERNS["droneci"],
    "gcp.cloudbuild": CI_PIPELINE_PATTERNS["cloudbuild"],
    "gitlab.ci": CI_PIPELINE_PATTERNS["gitlabci"],
    "jenkins": (".jenkins/", *CI_PIPELINE_PATTERNS["jenkins"]),
    "semaphore": (".semaphore/", *CI_PIPELINE_PATTERNS["semaphore"]),
    "sourcehut": (f"{SOURCEHUT_DIR}/", *CI_PIPELINE_PATTERNS["sourcehut"]),
    "teamcity": (".teamcity/", *CI_PIPELINE_PATTERNS["teamcity"]),
    "tekton": (".tekton/", *CI_PIPELINE_PATTERNS["tekton"]),
    "travisci": CI_PIPELINE_PATTERNS["travis"],
    "woodpecker-ci": (".woodpecker/", *CI_PIPELINE_PATTERNS["woodpecker"]),
    None: (".crow/", *CI_PIPELINE_PATTERNS["crow"], "bitrise.yml", "bitrise.yaml", ".vela.yml", ".vela.yaml"),
}


@lru_cache(maxsize=1)
def _ci_patterns() -> dict[str, list[re.Pattern[str]]]:
    return {name: [re.compile(pattern[1:-1]) for pattern in patterns]
            for name, patterns in sorted(CI_PIPELINE_PATTERNS.items()) if patterns}


def matching_ci_managers(rel: str) -> list[str]:
    """The unread CI managers whose pipeline file pattern matches `rel`; empty for pipelines Daodan reads."""
    if ci_file(rel):
        return []
    return [name for name, patterns in _ci_patterns().items() if any(p.search(rel) for p in patterns)]


def unread_ci_file(rel: str) -> bool:
    """Whether `rel` matches a recognized CI pipeline pattern that Daodan does not read."""
    return bool(matching_ci_managers(rel))


def _other_ci(context: FactContext):
    for path in sorted(context.inventory.files):
        if matching := matching_ci_managers(path):
            yield {"kind": "ci_not_read", "path": path,
                   "detail": f"Matches a CI file pattern ({', '.join(matching)}). Check commands and services manually."}


def run(context: FactContext) -> FactResult | None:
    started, unread = compose.scripts(context)
    gaps = [*unread, *_other_ci(context)]
    if started or gaps:
        return {"facts": {"compose": started} if started else {}, "gaps": gaps}
    return None
