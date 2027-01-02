"""Mercury reads workflow YAML and evaluates runner conditions in Kiri.

GitHub Actions, Forgejo and Gitea share the same workflow language. For each job Mercury reports
each declared service, with `host`, where the job's steps reach it (GitHub's rule: localhost on the runner, its name
from a job that runs in a container), and `job_env`, the variables the workflow and the job give the steps. The service
of a job the evaluator does not place on an Ubuntu runner (one in a `container:`, or whose condition or runner it
cannot resolve) is reported all the same, as one of a GitLab job with `rules`, `only`, `except`, a `when` or `tags`:
only a job proven foreign (`_foreign`) is left out, and the job's verdict is the `ci_jobs` facet's;
`compose`, each `docker compose up` a step runs (`_steps`), itself or
in the shell scripts it runs (`compose.started`), which `premap/compose.py` reads with Compose itself. A service whose image is empty does not start, and is none.

The same command reads a regular `.gitlab-ci.yml`. Each service a job runs with
(its own, its templates' through `extends`, else `default:`'s unless it inherits none) is a `services` fact as
GitLab's runner gives it (docs.gitlab.com/ci/services, /ci/yaml): `host` and `aliases`, the names the job reaches
it by (its aliases, then its image without tag and registry port, `/` as `__` and as `-`); `env`, the job's
variables and its own; `job_env`, the job's (the global ones it inherits, its templates', its own), each expanded
once for literal variable references, `computed` naming unknown references or unsupported interpolation;
`entrypoint` and `command` as written; `wait` `ports`, the runner's wait for the ports its image exposes. A service
whose image names a variable the CI gives is none: a `model_partial` gap names it, since its image and names are
unknown. A file the pipeline includes is not read: an `include_not_read` gap names it; a job that runs Docker
Compose, on the Docker the job starts, is a `compose_not_read` one.

A step of a workflow or a line of GitLab's pipeline whose command starts, as its program, a test runner an observer of
the dynamic step declares (`dynamic.observers()`: their `RUNNERS` and `RUNNER`; a package manager runs a package's
scripts, which `npm_tests` reads) and that runs no `tests` entry already stated is a `tests` entry of its own,
`{root, runner, argv, declared_in, source: "ci"}`: the step's folder, the runner, the command's words, the step
(`<workflow>#jobs.<id>.steps.<n>`, `<pipeline>#<job>.<key>.<n>`); one per folder and runner (and per package,
manifest or exclusion target for `cargo test`, and per profile and choice of tests too for `cargo nextest run`), the
first. Its steps before it and its variables are `ci_steps` like those of any entry. Of a step that holds a GitHub
expression, the statements before that one are read (`shell.before_expression`). After the suites written out, the
whole text declares one where every row of the matrix runs the same (`_in_every_row`), whatever the version of the
interpreter that starts it.

GitHub's @actions/expressions evaluates Linux guards on Ubuntu setup steps in Kiri. The Bash grammar gives the
literal APT arguments. Keep their source in `packages` and their order and test association in `ci_steps`.

"""
from __future__ import annotations

from collections import Counter
from functools import lru_cache
import json
from pathlib import PurePosixPath, PureWindowsPath
import posixpath
import re
import shlex  # render argument vectors and check whether a literal needs quoting
from string import Template
from urllib.parse import urlsplit

from daodan.core.analysis_services import CommandResult, FactContext, FactResult, NativeCommand, quoted

from daodan.core import build_units, stack_analyser, test_runners
from daodan.core.preparation import PROJECT_HOSTS, system_packages
from daodan.core.premap import compose, composer_scripts, npm_tests, poe, python_scripts, shell
from daodan.core.premap.mercury_ci_files import _inside, _yaml_of, is_sourcehut, is_workflow
from daodan.core.premap.mercury_readers import (
    CANON, EACH, ENV, GITLAB, SOURCEHUT, SOURCEHUT_DIR, WORKFLOW_FOLDERS, WORKFLOWS, _safe_include, _tool,
)
from daodan.core.premap.module_graph import is_image

NAME, VERSION, RANK = "mercury-ci", stack_analyser.VERSION, "reader"
CACHE_KEYS = (stack_analyser.SHA256, "workflow-declarations-v4")
NESTING = 10  # the references GitLab resolves within one another
CHECKOUT = "actions/checkout"  # the checkout of a job: Daodan's copy of the project
# The tools Daodan prepares for a suite, by the names an action gives them, the Android SDK (`preparation.android`) too.
# mise can install Deno, Helm, Ruby and Swift, but no container of a suite asks for them.
PREPARED = {*PROJECT_HOSTS, *(name for name, tool in CANON.items() if tool in PROJECT_HOSTS),
            "android", "bazelisk"} - {"deno", "helm", "ruby", "swift"}
PACKAGE_MANAGERS = ("npm", "yarn", "pnpm", "bun", "npx")  # programs that run a package's scripts, not tests
# the action's inputs (github.com/docker/build-push-action, action.yml) as the `docker buildx build` options it passes
BUILD_ACTION = ("docker/build-push-action", {"file": "--file", "target": "--target", "build-args": "--build-arg"})
COMPOSE_KEPT = ("up", "down", "pull", "build", "ps", "logs", "config", "stop", "rm")  # what `compose` reads, or none
COMPOSE_RUN_VALUED = {"-e", "--env", "--env-from-file", "--entrypoint", "-l", "--label", "--name", "-p", "--publish",
                      "-u", "--user", "-v", "--volume", "-w", "--workdir", "--pull", "--cap-add", "--cap-drop",
                      "--index"}  # the options of `compose run` and `compose exec` that take a value
SERVICE_KEYS = ("env", "ports", "options", "command", "entrypoint", "volumes")  # what a service's job writes for it
# GitLab's global keywords (docs.gitlab.com/ci/yaml): every other top-level key not starting with `.` is a job
GITLAB_KEYWORDS = {"default", "include", "stages", "variables", "workflow", "image", "services", "cache",
                   "before_script", "after_script", "spec"}


def _holds_yaml(context: FactContext, folder: str) -> bool:
    """Whether the checkout holds a regular YAML file directly in a CI's `folder`, through no link. Hidden directories
    can be outside the code snapshot. Their direct names suffice to select the prepared YAML reader; only that reader
    opens their content in the container."""
    path = context.root / folder
    return any(_yaml_of(rel, folder) for rel in context.inventory.files) or (
        not path.parent.is_symlink() and not path.is_symlink() and path.is_dir()
        and any(_yaml_of(f"{folder}/{one.name}", folder) and not one.is_symlink() and one.is_file()
                for one in path.iterdir()))


def _workflow_location(context: FactContext) -> str | None:
    """The first supported location, also the diagnostic site if the whole command fails."""
    for folder in WORKFLOW_FOLDERS:
        if _holds_yaml(context, folder):
            return folder
    for rel in (GITLAB, SOURCEHUT):
        path = context.root / rel
        if rel in context.inventory.files or (not path.is_symlink() and path.is_file()):
            return rel
    return SOURCEHUT_DIR if _holds_yaml(context, SOURCEHUT_DIR) else None


def commands(context: FactContext) -> list[NativeCommand] | None:
    if _workflow_location(context) is None:
        return None
    return [{"tool": "mercury", "argv": ["sh", "-c", EACH], "cwd": ".", "env": ENV, "phase": "execute"}]


UNRESOLVED = "the Ubuntu job or step condition is unresolved"
UNRESOLVED_JOB = ("Daodan cannot tell that the job runs on its Ubuntu (a condition, a runner or a matrix it does not "
                  "resolve), so it runs none of the job's steps")
UNRESOLVED_STEP = "the Ubuntu condition of the test step is unresolved, so Daodan runs none of the job's steps"
GITLAB_UNRESOLVED = ("Daodan cannot tell that the GitLab job runs on its Ubuntu (a condition or tags it does not "
                     "resolve), so it runs none of the job's lines")


def _applies(item: dict) -> bool:
    """Only an affirmative decision by the Actions evaluator authorizes replay."""
    return item.get("daodanUbuntu") is True


def _unresolved_job(job: dict) -> str:
    """Why Daodan runs none of the steps of a job whose verdict is null: the container it names, else `UNRESOLVED_JOB`."""
    image = job.get("container")
    image = image.get("image") if isinstance(image, dict) else image
    return (f"the job runs in the container `{image}`, which Daodan does not run, so it runs none of the job's steps"
            if isinstance(image, str) and is_image(image) else UNRESOLVED_JOB)


def _foreign(item) -> bool:
    """Only a job or step that the evaluator proves no Ubuntu runs is left out: it is of Windows or macOS
    (`daodanElsewhere` on each such step), or GitHub never runs it. An unresolved one is still the project's: its
    services, tests, Compose and builds stay reported, and only the dynamic step decides what runs."""
    return not isinstance(item, dict) or item.get("daodanUbuntu") is False


def _ci_jobs(rel: str, doc) -> list[dict]:
    """Each job of a workflow with the verdict GitHub's evaluator gives it in the container (`workflow_linux.mjs`,
    `daodanUbuntu`: true Daodan's Ubuntu runs it, false no Ubuntu does, null its condition is unresolved) and
    its steps' verdicts in order, as the `ci_jobs` facet states them: what the model reads beside the job's text."""
    jobs = doc.get("jobs") if isinstance(doc, dict) else None
    return [{"declared_in": f"{rel}#jobs.{job_id}", "ubuntu": job.get("daodanUbuntu"),
             **({"steps": [step.get("daodanUbuntu") if isinstance(step, dict) else None for step in job["steps"]]}
                if isinstance(job.get("steps"), list) else {})}
            for job_id, job in (jobs.items() if isinstance(jobs, dict) else ()) if isinstance(job, dict)]


def _services(rel: str, doc) -> list[dict]:
    """Each service container a job of the workflow `doc` declares, as `rel` writes it (the module's docstring)."""
    jobs = doc.get("jobs") if isinstance(doc, dict) else None
    top = doc.get("env") if isinstance(doc, dict) and isinstance(doc.get("env"), dict) else {}
    found = []
    for job_id, job in (jobs or {}).items() if isinstance(jobs, dict) else ():
        declared = job.get("services") if not _foreign(job) else None
        job_env = {**top, **(job["env"] if isinstance(job, dict) and isinstance(job.get("env"), dict) else {})}
        for name, service in declared.items() if isinstance(declared, dict) else ():
            service = {"image": service} if isinstance(service, str) else service
            if not isinstance(service, dict) or not is_image(image := str(service.get("image") or "")):
                continue
            entry = {"name": str(name), "image": image,
                     "declared_in": f"{rel}#jobs.{job_id}.services.{name}",
                     "host": str(name) if job.get("container") else "localhost",
                     **{key: service[key] for key in SERVICE_KEYS if service.get(key) not in (None, "", [], {})}}
            found.append({**entry, "job_env": job_env} if job_env else entry)
    return found


def _env(item) -> dict:
    return item["env"] if isinstance(item, dict) and isinstance(item.get("env"), dict) else {}


def _directory(item) -> str | None:
    """The `working-directory` a workflow's or a job's `defaults.run` gives its steps."""
    run = item["defaults"].get("run") if isinstance(item.get("defaults"), dict) else None
    return run.get("working-directory") if isinstance(run, dict) else None


def _steps(rel: str, doc, read) -> tuple[list[dict], list[dict]]:
    """Each `docker compose up` a step of the workflow `doc` runs, itself or in the shell scripts of the checkout it
    runs (`compose.started`; `read(rel)` a file's text), as the `compose` facet states it: where GitHub runs the step
    (its `working-directory`, else the job's or the workflow's default), the variables the workflow writes for it
    (`env`; an expression is the CI's, and stays out), the job's (`job_env`, for the tests); a gap for one that runs
    Compose in a way its words do not say."""
    if not isinstance(doc, dict) or not isinstance(doc.get("jobs"), dict):
        return [], []
    found, gaps, top, where = [], [], _env(doc), _directory(doc)
    for job_id, job in doc["jobs"].items():
        if _foreign(job) or not isinstance(job.get("steps"), list):
            continue
        job_env, folder = {**top, **_env(job)}, _directory(job) or where
        for index, step in enumerate(job["steps"]):
            script = step.get("run") if isinstance(step, dict) else None
            if not isinstance(script, str) or _foreign(step):
                continue
            path = f"{rel}#jobs.{job_id}.steps.{index}"
            cwd = posixpath.normpath(str(step.get("working-directory") or folder or "."))
            if "${{" in cwd or cwd.startswith("/") or cwd == ".." or cwd.startswith("../"):  # computed, or outside checkout
                words, unread = compose.invocations(script)
                gaps += [compose.not_read(path, line) for line in [*unread, *map(shlex.join, words)]]
                continue
            resolved = shell.folder(script, cwd) if shell.written("") is not None else cwd
            if resolved is None:
                words, unread = compose.invocations(script)
                gaps += [compose.not_read(path, line) for line in [*unread, *map(shlex.join, words)]]
                if not words and not unread and compose.mentions(script):
                    gaps.append(compose.not_read(path, script.splitlines()[0].strip()))
                continue
            started, said = compose.started(path, script, resolved, read)
            env = {key: _text(value) for key, value in {**job_env, **_env(step)}.items() if "${{" not in _text(value)}
            found, gaps = found + compose.facts(started, resolved, env=env, job_env=job_env), gaps + said
    return found, gaps


def _shell(item) -> str | None:
    """The `shell` a workflow's or a job's `defaults.run` gives its steps."""
    run = item["defaults"].get("run") if isinstance(item.get("defaults"), dict) else None
    return run.get("shell") if isinstance(run, dict) else None


def _npm_script(words: list[str], scripts: dict) -> str | None:
    """The package script a command's `words` run: `npm test`, `npm run <name>`, `yarn|pnpm [run] <name>`, `bun run
    <name>`."""
    return npm_tests.dispatched(words, scripts)[0]


def _composed(command: list[str]) -> tuple[str, list[str]] | None:
    """The service and the command `docker compose run|exec [options] <service> <command…>` runs in that service's
    container; None for any other command."""
    if not compose.is_command(command):
        return None
    _, _, verb, rest = compose._split(command)
    i = 0
    while verb in ("run", "exec") and i < len(rest) and rest[i].startswith("-"):
        i += 2 if rest[i] in COMPOSE_RUN_VALUED else 1
    return (rest[i], rest[i + 1:]) if verb in ("run", "exec") and i < len(rest) else None


def _composed_tests(script: str, tests: list[dict], read) -> list[tuple[dict, str, list[str]]]:
    """The `tests` entries a step's shell `script` runs inside a Compose service's container, each with the service
    and the command: one that starts the words of the entry's package script, or the entry's runner."""
    found = []
    for command in compose.simple_commands(script):
        service, words = _composed(command) or ("", [])
        programs = {word.rsplit("/", 1)[-1] for word in words}
        for entry in tests if words else ():
            rel, _, name = str(entry.get("declared_in") or "").partition("#scripts.")
            text = read.scripts(rel).get(name) if name and posixpath.basename(rel) == "package.json" else None
            try:
                said = shell.commands(text) if isinstance(text, str) else None
                own = said[0][1] if said and len(said) == 1 else []
            except (ValueError, AttributeError):
                own = []
            if (own and words[:len(own)] == own) or (entry.get("runner") not in (None, *PACKAGE_MANAGERS) and
                                                     entry["runner"] in programs):
                found.append((entry, service, command))
    return found


# Gradle, Maven, and pytest CLI options that consume the following word as their value.
GRADLE_VALUED = frozenset({
    "-x", "--exclude-task", "-p", "--project-dir", "-b", "--build-file", "-c", "--settings-file",
    "-I", "--init-script", "-g", "--gradle-user-home", "-D", "--system-prop", "-P", "--project-prop",
    "--max-workers", "--console", "--warning-mode", "--configuration-cache-problems", "--priority",
    "--dependency-verification", "-F",
})
MAVEN_VALUED = frozenset({
    "-P", "--activate-profiles", "-pl", "--projects", "-f", "--file", "-D", "--define",
    "-s", "--settings", "-gs", "--global-settings", "-t", "--toolchains", "-gt", "--global-toolchains",
    "-l", "--log-file", "-rf", "--resume-from", "-T", "--threads", "-b", "--builder",
})
PYTEST_VALUED = frozenset({
    "-k", "-m", "-c", "-o", "--override-ini", "-W", "--pythonwarnings", "-n", "--numprocesses",
    "-p", "--rootdir", "--basetemp", "--confcutdir", "--ignore", "--ignore-glob", "--deselect",
    "--junitxml", "--junit-xml", "--junit-prefix", "--log-level", "--log-format", "--log-date-format",
    "--log-cli-level", "--log-file", "--maxfail", "--tb", "--show-capture", "--color", "--durations",
    "--durations-min", "--cov", "--cov-report", "--cov-config", "--dist", "--tx", "--html", "--timeout",
})


def _runner(command: list[str], runners) -> str | None:
    """Identify a test invocation, never an installer argument or a build that skips tests."""
    from daodan.core.premap import python_tests

    if not command or _composed(command):
        return None
    words = npm_tests._program(command)
    if test_runners.starts_nextest(words):
        return test_runners.NEXTEST_RUNNER if test_runners.nextest_run(words) else None
    python, _ = python_tests.runner(words)
    if python:
        return python
    runner = next((name for name in runners if _starts(words, name)), None)
    if runner in test_runners.JVM_PROGRAMS["gradle"]:
        tasks, excluded, i = [], set(), 1
        while i < len(words):
            word = words[i]
            if word in ("-x", "--exclude-task"):
                if i + 1 < len(words):
                    excluded.add(words[i + 1].rsplit(":", 1)[-1])
                i += 2
            elif word.startswith(("--exclude-task=", "-x=")):
                excluded.add(word.partition("=")[2].rsplit(":", 1)[-1])
                i += 1
            elif word.startswith("-"):
                i += 2 if "=" not in word and word in GRADLE_VALUED else 1
            else:
                tasks.append(word.rsplit(":", 1)[-1])
                i += 1
        if "test" in excluded:
            return None
        if not any(t in ("test", "check", "build")
                   or (t.endswith("Test") and not t.startswith(("assemble", "compile"))) for t in tasks):
            return None
    if runner in test_runners.JVM_PROGRAMS["maven"]:
        goals, skip, i = set(), False, 1
        while i < len(words):
            word = words[i]
            if word in ("-D", "--define"):
                prop = words[i + 1] if i + 1 < len(words) else ""
                if prop.partition("=")[0] in ("skipTests", "maven.test.skip") and prop.partition("=")[2] != "false":
                    skip = True
                i += 2
            elif word.startswith("-"):
                if word.partition("=")[0] in ("-DskipTests", "-Dmaven.test.skip") and word.partition("=")[2] != "false":
                    skip = True
                i += 2 if "=" not in word and word in MAVEN_VALUED else 1
            else:
                goals.add(word)
                i += 1
        if skip or not (goals & {"test", "verify", "package", "install", "integration-test"}):
            return None
    return runner


def _matrix_argument(node, words, matrix, indices):
    """Only a standalone final Actions argument after a simple, literal command.

    Bash leaves the Actions expression as a sibling error node. Require its entire text to
    name a known axis. Persist the expanded row positions, never the substituted values.
    """
    tail = node.next_named_sibling
    if (node.parent.type != "program" or node.parent.child_count != 2 or not tail or tail.type != "ERROR"
            or tail.start_point[0] != node.end_point[0] or tail.start_byte <= node.end_byte
            or any(not word or shlex.quote(word) != word for word in words)):
        return
    names = {axis for index in indices for axis in matrix[str(index)]}
    key = next((name for name in names if name.isascii() and name.replace("-", "_").isidentifier()
                and tail.text == ("${{ matrix." + name + " }}").encode()), None)
    if not key:
        return
    supported, empty = [], []
    for index in indices:
        value = matrix[str(index)].get(key)
        if isinstance(value, str) and (not value or shlex.quote(value) == value):
            supported.append(index)
            if not value:
                empty.append(index)
    if supported:
        return {"axis": key, "rows": supported, "empty": empty}


def _alternatives(job, commands, matrix=None, root_prefix: str | None = None):
    """Retain separate, non-executable sites even when a guard or argument prevents replay.

    A site points into the original script, so no additional shell text or secrets go in the record.
    GitLab shares a working directory between script items. Actions starts a new shell in every step.
    """
    def _mapped(folder: str | None) -> str | None:
        if folder is None or root_prefix is None:
            return folder
        if folder == root_prefix:
            return "."
        return folder.removeprefix(root_prefix + "/") if folder.startswith(root_prefix + "/") else None

    sites, cwd = [], "."
    for place, script, start, indices in commands:
        if start is not None:
            cwd = posixpath.normpath(str(start))
            if (root_prefix is None and cwd.startswith("/")) or cwd.startswith("..") or "$" in cwd:
                cwd = None
        direct = None
        for node, (assigned, words, line, whole) in shell.command_sites(script) or ():
            top = node.parent.type == "program"
            if words[:1] == ["cd"]:
                if direct is None:
                    direct = {part.start_byte for group in shell.direct_commands(script) for part, _ in group}
                cwd = shell.chdir(words, cwd) if node.start_byte in direct else None
                continue
            # An index and never `.row`, here and below: tree-sitter 0.26.0 lends the number of that attribute without a
            # reference, so above 256, where Python keeps no shared one, the read frees it and the process ends later,
            # anywhere (corrected in 0.26.1, `point_get_row`).
            site = {"declared_in": place, "line": node.start_point[0] + 1,
                    "bytes": [node.start_byte, node.end_byte], "cwd": _mapped(cwd)}
            if not whole or "${{" in line or any("$" in w or "`" in w for w in words):
                site["computed"] = True
                if matrix and indices and site["cwd"] and whole and not assigned:
                    if proof := _matrix_argument(node, words, matrix, indices):
                        site["matrix"] = proof
            if not top:
                site["nested"] = True
            sites.append(site)
    if sites:
        job["alternatives"] = sites


def _gitlab_folders(lines):
    cwd = "."
    for _, script in lines:
        cwd = shell.folder(script, cwd) if cwd is not None else None
        yield cwd


def _commands_with_poe(script: str, cwd: str, read) -> list[tuple[str, dict, list[str]]]:
    """Simple commands of `script` (and followed checkout shell scripts), plus commands expanded from Python task
    runners (`poe`, `hatch`, `pdm`, `task` for Taskipy, and `pipenv`) and Composer script invocations
    (`composer test`, `composer run <script>`, `composer run-script <script>`)."""
    base = [(sets, command) for text in (script, *map(read, compose.followed(script, cwd, read)))
            for sets, command in compose.assigned(text or "") if not _composed(command)
            and not system_packages.installer(command) and system_packages.requested(command) is None]
    has_bash = shell.written("") is not None
    expanded: list[tuple[str, dict, list[str]]] = []
    visiting: set[tuple[str, tuple[str, ...]]] = set()

    def walk_command(cur_cwd: str, cur_sets: dict, command: list[str], depth: int) -> None:
        call_key = (cur_cwd, tuple(command))
        sub_runs = (
            (poe.expand(command, cur_cwd, read)
             or python_scripts.expand(command, cur_cwd, read)
             or composer_scripts.expand(command, cur_cwd, read))
            if (depth < 4 and call_key not in visiting)
            else []
        )
        if not sub_runs:
            expanded.append((cur_cwd, cur_sets, command))
            return
        visiting.add(call_key)
        try:
            for sub_cwd, sub_env, sub_script in sub_runs:
                sub_dir = shell.folder(sub_script, sub_cwd) if has_bash else sub_cwd
                if sub_dir is None or sub_dir.startswith(("/", "..")):
                    continue
                for text in (sub_script, *map(read, compose.followed(sub_script, sub_dir, read))):
                    for sub_sets, sub_cmd in compose.assigned(text or ""):
                        if (not _composed(sub_cmd) and not system_packages.installer(sub_cmd)
                                and system_packages.requested(sub_cmd) is None):
                            walk_command(sub_dir, {**cur_sets, **sub_env, **sub_sets}, sub_cmd, depth + 1)
        finally:
            visiting.discard(call_key)

    for sets, command in base:
        walk_command(cwd, sets, command, 0)
    return expanded


def _tests_of(script: str, cwd: str, tests: list[dict], read) -> list[tuple[dict, dict]]:
    """The `tests` entries a step's shell `script` run from `cwd` runs, each with the variables the commands that
    run it set for their program: a package script that starts what an entry's script starts
    (`npm_tests._starts`), a Poe the Poet task chain (`poe.expand`), or an entry's runner as a program, there or in
    the shell scripts of the checkout it runs (`compose.followed`), from a folder inside the entry's or holding it;
    not inside a Compose service's container (`_composed_tests`)."""
    # A runner named as a package (pip install pytest) is not itself a test invocation.
    script = shell.before_expression(script)
    if cwd is None or not script:
        return []
    commands = _commands_with_poe(script, cwd, read)
    invocations = [
        (cmd_cwd, sets, _runner(command, _runners()) or composer_scripts.ci_runner(command, cmd_cwd, read), command)
        for cmd_cwd, sets, command in commands
    ]

    def starts(name: str, scripts: dict, wireit: dict | None = None) -> set:
        text = scripts.get(name)
        return {(where, runner) for where, runner, _, _ in npm_tests._starts(text, scripts, wireit=wireit, name=name)} \
            if isinstance(text, str) else set()

    def manifest_wireit(rel: str) -> dict | None:
        if hasattr(read, "wireit"):
            return read.wireit(rel) or None
        body = read(rel) if callable(read) else None
        if not isinstance(body, str):
            return None
        try:
            doc = json.loads(body)
        except ValueError:
            return None
        raw = doc.get("wireit") if isinstance(doc, dict) else None
        return raw if isinstance(raw, dict) else None

    suite_roots = {posixpath.normpath(entry.get("root") or ".") for entry in tests if entry.get("runner") == "pytest"}
    composer_roots = {
        posixpath.normpath(entry.get("root") or ".")
        for entry in tests
        if entry.get("runner") in test_runners.PHP_RUNNERS
    }

    def pytest_targets(command: list[str], cmd_cwd: str) -> list[str]:
        from daodan.core.premap import python_tests
        name, args = python_tests.runner(npm_tests._program(command))
        if name != "pytest":
            return []
        targets, i, positional_only = [], 0, False
        while i < len(args):
            arg = args[i]
            if not positional_only and arg == "--":
                positional_only = True
                i += 1
                continue
            if not positional_only and arg.startswith("-"):
                i += 2 if "=" not in arg and arg in PYTEST_VALUED else 1
                continue
            path_part = arg.partition("::")[0]
            if path_part:
                norm = posixpath.normpath(posixpath.join(cmd_cwd, path_part))
                if "/" in path_part or path_part.endswith(".py") or norm in suite_roots:
                    targets.append(norm)
            i += 1
        return targets

    found = []
    for entry in tests:
        rel, _, name = str(entry.get("declared_in") or "").partition("#scripts.")
        if name and posixpath.basename(rel) == "package.json":
            scripts = read.scripts(rel)
            wireit = manifest_wireit(rel)
            running = [sets for cmd_cwd, sets, command in commands
                       if posixpath.normpath(posixpath.join(cmd_cwd, "package.json")) == rel
                       for run in [_npm_script(command, scripts)]
                       if run and (run == name or starts(name, scripts, wireit) & starts(run, scripts, wireit))]
        elif entry.get("runner") not in (None, *PACKAGE_MANAGERS):
            root = posixpath.normpath(entry.get("root") or ".")
            running = []
            for cmd_cwd, sets, runner, command in invocations:
                if not (_inside(cmd_cwd, root) or _inside(root, cmd_cwd)):
                    continue
                if entry["runner"] != runner:
                    continue
                if runner in test_runners.PHP_RUNNERS:
                    nearest = max((r for r in composer_roots if _inside(cmd_cwd, r)),
                                  key=lambda r: (r != ".", len(r)), default=None)
                    if nearest is not None and nearest != root:
                        continue
                if _cargo_suite(runner, entry.get("argv") or (), root) != _cargo_suite(runner, command, cmd_cwd):
                    continue
                targets = pytest_targets(command, cmd_cwd) if runner == "pytest" else []
                if not targets or any(_inside(path, root) for path in targets):
                    running.append(sets)
        else:
            running = []
        if running:
            found.append((entry, {key: value for sets in running for key, value in sets.items()}))
    return found


# Stands for a value that changes with the row of the matrix, where a fact names the variable: no row's value is kept.
MATRIX = "${{ matrix }}"


def _in_every_row(step: dict, read) -> list:
    """What `read(script)` finds in a step's shell text as the evaluator writes it for each row of the matrix
    (`daodanRuns`), where every row gives the same answer:
    `php${{ matrix.php }} vendor/bin/phpunit` is one suite on each PHP, and `cargo test ${{ matrix.args }}` is none
    that Daodan can name without choosing a row. A row's text is only read, never run."""
    first, *others = [read(script) for script in step["daodanRuns"]]
    return first if all(other == first for other in others) else []


def _plain_tests(step: dict, cwd: str, tests: list[dict], read) -> list[tuple[dict, dict]]:
    """`_tests_of` of a workflow's step as the project writes it: what stands before its first expression."""
    return _tests_of(step["run"], shell.folder(step["run"], cwd), tests, read)


def _row_tests(step: dict, cwd: str, tests: list[dict], read) -> list[tuple[dict, dict]]:
    """`_tests_of` of a workflow's step, whose rows count as in `_in_every_row`: they run the same entries, and a
    variable their command sets to another value in each is `MATRIX`."""
    rows = [_tests_of(text, shell.folder(text, cwd), tests, read) for text in step.get("daodanRuns") or [step["run"]]]
    if any([entry for entry, _ in row] != [entry for entry, _ in rows[0]] for row in rows):
        return _plain_tests(step, cwd, tests, read)
    return [(runs[0][0], {name: runs[0][1][name] if all(sets.get(name) == runs[0][1].get(name) for _, sets in runs)
                          else MATRIX for name in dict.fromkeys(name for _, sets in runs for name in sets)})
            for runs in zip(*rows)]


def _literal_suites(docs, tests: list[dict], read) -> set:
    """The `tests` entries that a workflow's step Daodan runs starts before any expression in its text (`_plain_tests`):
    their job prepares them, before one whose rows start the same suite (`_ci_steps`)."""
    found = set()
    for rel, doc, _ in docs:
        for job in build_units._table(doc.get("jobs")).values() if is_workflow(rel) and isinstance(doc, dict) else ():
            for step in job.get("steps") or () if isinstance(job, dict) and _applies(job) else ():
                if isinstance(step, dict) and _applies(step) and isinstance(step.get("run"), str):
                    cwd = posixpath.normpath(str(step.get("working-directory") or _directory(job) or _directory(doc) or "."))
                    if "${{" not in cwd and not cwd.startswith(("/", "..")):  # a folder whose steps Daodan can run
                        found |= {entry["declared_in"] for entry, _ in _plain_tests(step, cwd, tests, read)}
    return found


def _any_version(entry: dict) -> dict:
    """A `tests` entry whose command starts an interpreter by its version (`php8.3`, `python3.12`), as any version starts
    it: the version is the row's, and the suite is the same."""
    from daodan.core.premap import python_tests
    program, *arguments = entry["argv"]
    name = PurePosixPath(program).name
    for interpreter, known in (("php", composer_scripts._is_php_program), ("python", python_tests._is_python_program)):
        if known(name):
            return {**entry, "argv": [interpreter, *arguments]}
    return entry


def _starts(command: list[str], runner: str) -> bool:
    """Whether a command's words start `runner` (`go test`, `pytest`) as its program, the program's folder aside."""
    parts = runner.split()
    return bool(command) and [command[0].rsplit("/", 1)[-1], *command[1:len(parts)]] == parts


@lru_cache(maxsize=1)
def _runners() -> tuple[str, ...]:
    """The test runners the dynamic step's observers declare (`test_runners.ALL_OBSERVED_RUNNERS`), the longest first;
    a package manager is none: it runs a package's scripts."""
    from daodan.core import test_runners
    names = set(test_runners.ALL_OBSERVED_RUNNERS)
    return tuple(sorted((name for name in names if name.split()[0] not in PACKAGE_MANAGERS),
                        key=lambda name: (-len(name.split()), name)))


def _cargo_suite(runner: str | None, argv, cwd: str) -> tuple | None:
    """What tells one suite of Cargo from another of the same folder; None for any other runner."""
    if runner == test_runners.NEXTEST_RUNNER:
        return test_runners.nextest_suite(argv, cwd) or tuple(argv)  # its words, behind a program no one reads
    return test_runners.cargo_target(argv, cwd) if runner == test_runners.RUST_RUNNER else None


def _test_slot(cwd: str, runner: str | None, argv=()) -> tuple:
    norm = posixpath.normpath(cwd or ".")
    return norm, runner, _cargo_suite(runner, argv, norm)


def _declared_all(here: str, script: str, cwd: str, tests: list[dict], read, runners: list[str]) -> list[dict]:
    """The `tests` entries a CI step's shell `script` run from `cwd` declares (including via Poe task chains or
    multiple distinct Cargo targets in one step), empty where it runs an entry of `tests` (`_tests_of`), starts no
    runner of `runners` or only slots `tests` already holds."""
    script = shell.before_expression(script)
    if cwd is None or not script:
        return []
    held = {_test_slot(entry.get("root") or ".", entry.get("runner"), entry.get("argv") or ()) for entry in tests}
    candidates: list[tuple[str, str, list[str]]] = []
    for _, command in compose.assigned(script):
        if (poe.invocation(command) is not None
                or python_scripts.has_invocation(command)
                or composer_scripts.invocation(command) is not None):
            sub_commands = _commands_with_poe(shlex.join(command), cwd, read)
        else:
            sub_commands = [(cwd, {}, command)]
        for sub_cwd, _, sub_cmd in sub_commands:
            sub_runner = _runner(sub_cmd, runners) or composer_scripts.ci_runner(sub_cmd, sub_cwd, read)
            if sub_runner is not None:
                slot = _test_slot(sub_cwd, sub_runner, sub_cmd)
                if slot not in held and not _tests_of(shlex.join(sub_cmd), sub_cwd, tests, read):
                    held.add(slot)
                    candidates.append((sub_cwd, sub_runner, sub_cmd))
    if not candidates or (not any(r in (test_runners.RUST_RUNNER, test_runners.NEXTEST_RUNNER) for _, r, _ in candidates)
                          and _tests_of(script, cwd, tests, read)):
        return []
    return [
        {
            "root": target_cwd,
            "runner": runner,
            "argv": command,
            "declared_in": here if index == 0 else f"{here}.{index}",
            "source": "ci",
        }
        for index, (target_cwd, runner, command) in enumerate(candidates)
    ]


def _declared(here: str, script: str, cwd: str, tests: list[dict], read, runners: list[str]) -> dict | None:
    """The first `tests` entry a CI step's shell `script` run from `cwd` declares, or `None`."""
    entries = _declared_all(here, script, cwd, tests, read, runners)
    return entries[0] if entries else None


def _ci_tests(rel: str, doc, tests: list[dict], read, runners: list[str], resolved: bool | None = None,
              rows: bool = False) -> list[dict]:
    """The `tests` entries the steps of the workflow `doc` declare (`_declared_all`), in the folder GitHub runs each
    step in; none for a computed folder or one outside the checkout. `resolved`: only the steps Daodan runs
    (`_applies`), or only those whose job or condition is unresolved; None, both. `rows`: what the rows of the matrix
    alike add to it (`_in_every_row`), numbered after what the step already declares."""
    if not isinstance(doc, dict) or not isinstance(doc.get("jobs"), dict):
        return []
    found, where = [], _directory(doc)
    for job_id, job in doc["jobs"].items():
        if _foreign(job) or not isinstance(job.get("steps"), list):
            continue
        folder = _directory(job) or where
        for index, step in enumerate(job["steps"]):
            script = step.get("run") if isinstance(step, dict) else None
            cwd = posixpath.normpath(str(step.get("working-directory") or folder or ".")) if script else ""
            if not isinstance(script, str) or "${{" in cwd or cwd.startswith(("/", "..")) or _foreign(step):
                continue
            if resolved is not None and (_applies(job) and _applies(step)) != resolved:
                continue
            place, held = f"{rel}#jobs.{job_id}.steps.{index}", [*tests, *found]

            def declared(text):
                entries = _declared_all(place, text, shell.folder(text, cwd), held, read, runners)
                return entries if text == script else [_any_version(entry) for entry in entries]

            if not rows:
                found.extend(declared(script))
            elif step.get("daodanRuns"):
                used = sum(f"{entry['declared_in']}.".startswith(f"{place}.") for entry in held)
                found.extend({**entry, "declared_in": f"{place}.{number}" if number else place}
                             for number, entry in enumerate(_in_every_row(step, declared), used))
    return found


def _docker_commands(path, script, cwd):
    """Describe each Docker invocation separately. Buildx owns the final build decision."""
    if cwd is None:
        return []
    found = []
    # a folder the CI computes, or outside the checkout: Buildx still says which command builds
    unknown = {"folder": cwd} if "${{" in cwd or cwd.startswith(("/", "..")) else {}
    for _sets, words, _line, whole in shell.written(script) or ():
        at = next((at for at in compose.programs(words) if words[at:at + 1] == ["docker"]), None)
        if at is not None and words[at + 1:at + 2] != ["compose"]:
            computed = unknown or not whole or any("$" in word or "`" in word for word in words[at:])
            found.append({"declared_in": path, "cwd": "." if unknown else cwd, "argv": words[at:],
                          **({"computed": True} if computed else {}), **unknown})
    return found


def _action(uses: str) -> str:
    """The action a step's `uses` names, without its ref. Forgejo and Gitea also take the address of its repository
    (`https://code.forgejo.org/actions/checkout@v6`): the same `owner/repo`, on the host it names."""
    try:
        address = urlsplit(uses)
    except ValueError:  # no address: a name as GitHub writes it
        address = None
    return (address.path.strip("/") if address and address.scheme in ("http", "https") else uses).partition("@")[0]


def _sets_up_toolchain(action: str) -> bool:
    """Whether `action` (`_action`) sets up a tool Daodan prepares itself (`PREPARED`). The tool is in its name
    (`actions/setup-node`, `seanmiddleditch/gha-setup-ninja`) or, where that says only `setup`, in its owner's
    (`pnpm/action-setup`). The action's ref identifies the action itself. The input identifies the installed tool."""
    owner, _, name = action.lower().replace("_", "-").rpartition("/")
    words = set(name.split("-"))
    said = owner.replace("/", "-") if words <= {"setup", "action", "actions"} else name
    return "setup" in words and any(f"-{tool}-" in f"-{said}-" for tool in PREPARED)


def _actions(rel: str, doc: dict):
    """Literal external actions and reusable workflows, including those on other forges.

    The ref belongs to the path. Strip credentials, query and fragment before splitting it.
    Local actions stay in the checkout. The stack inventory handles Docker image references.
    """
    seen = set()
    for job in build_units._table(doc.get("jobs")).values():
        if not isinstance(job, dict):
            continue
        steps = job.get("steps")
        for item in (job, *(steps if isinstance(steps, list) else ())):
            uses = build_units._table(item).get("uses")
            if not isinstance(uses, str) or uses.startswith((".", "/", "docker://")) or "$" in uses:
                continue
            if "://" in uses:
                try:
                    address = urlsplit(uses)
                    if address.scheme not in {"https", "http"} or not address.hostname or "@" not in address.path:
                        continue
                except ValueError:
                    continue
                uses = _safe_include(uses).removeprefix("https://github.com/")
            name, _, ref = uses.rpartition("@")
            if not ref or "@" in name or any(ch.isspace() for ch in uses):
                continue
            path = urlsplit(name).path.lstrip("/") if "://" in name else name
            if "/" not in path or any(piece in {"", ".", ".."} for piece in path.split("/")):
                continue
            if (name, ref) not in seen:
                seen.add((name, ref))
                yield {"ecosystem": "github-actions", "name": name, "version": ref, "declared_in": rel}


SETUP_INPUTS = {
    "oven-sh/setup-bun": ("bun", "bun-version"),
    "pnpm/action-setup": ("pnpm", "version"),
    "ruby/setup-ruby": ("ruby", "ruby-version"),
}


def _with_composed(steps):
    """The index of each step of a job with the step, then with those of the composite action of the project it calls, as
    the evaluator read them (`daodanSteps`)."""
    for index, step in enumerate(steps):
        yield index, step
        for inner in build_units._table(step).get("daodanSteps", ()):
            yield index, inner


def _setup_tools(rel, doc, gaps):
    """Each tool a setup action installs at its workflow step, with the literal version of its input, or None where the
    CI computes it (and a gap) or the action takes it from a file or from its own default. `elsewhere` marks a step that
    only Windows or macOS runs, also where the job's condition is unresolved. One that GitHub never runs installs none.
    A version that a composite action writes itself (`daodanGiven` does not name it) is stated there."""
    for name, job in build_units._table(doc.get("jobs")).items():
        if not isinstance(job, dict) or not isinstance(job.get("steps"), list):
            continue
        for index, step in _with_composed(job["steps"]):
            elsewhere = isinstance(step, dict) and step.get("daodanElsewhere") is True
            foreign = _foreign(job) or _foreign(step)
            if foreign and not elsewhere:
                continue
            place = f"{rel}#jobs.{name}.steps.{index}"
            folder = str(step.get("working-directory") or _directory(job) or _directory(doc) or ".")
            windows = PureWindowsPath(folder)  # its anchor is a drive, a share or a root, the root of Linux too
            norm = posixpath.normpath(windows.as_posix() if elsewhere else folder)
            uses = _action(str(step.get("uses") or ""))
            script = step.get("run")
            if not foreign and isinstance(script, str) and ("${{" in script or (
                    shell.written("") is not None and shell.folder(script, norm) is None)):
                gaps.append({"kind": "model_partial", "path": place,
                             "detail": "Computed CI command or directory. Check the resolved workflow step."})
            if uses.startswith("actions/setup-"):
                tool = uses.removeprefix("actions/setup-")
                field = f"{tool}-version"
            elif uses in SETUP_INPUTS:
                tool, field = SETUP_INPUTS[uses]
            else:
                continue
            version = build_units._table(step.get("with")).get(field)
            if version == "":  # the action takes an empty input for a missing one
                version = None
            if field not in step.get("daodanGiven", ()):
                place = step.get("daodanPlace", place)
            text = None if version is None else str(version)
            if text is not None and (
                    not isinstance(version, (str, int, float)) or isinstance(version, bool) or
                    "${{" in text or "\n" in text or "\r" in text or
                    "${{" in norm or windows.anchor or norm == ".." or norm.startswith("../")):
                if not foreign:
                    gaps.append({"kind": "model_partial", "path": f"{rel}#jobs.{name}.steps.{index}",
                                 "detail": "Computed setup version or directory. Check the resolved workflow inputs."})
                text = None
            yield {"tool": _tool(tool), "version": text, "declared_in": place, "root": norm,
                   **({"elsewhere": True} if elsewhere else {})}


def _ci_builds(rel: str, doc) -> list[dict]:
    """Each `docker` command a step of the workflow `doc` runs (Docker Compose's aside), past the variables it sets and
    the programs that run the next word (`compose.programs`), and each step that uses `docker/build-push-action` as the
    `docker buildx build` it runs (`BUILD_ACTION`; its context, else the checkout), as the `ci_builds` facet states
    them: `{declared_in, cwd, argv}`, `cwd` the folder GitHub runs the step in. Which of them builds, and what,
    Buildx's own `build` command reads (`premap/dockerfile.py`). One with a word the shell or the CI computes, or with
    no whole syntax tree, has `computed`; one in a folder the CI computes or outside the checkout has it too, its
    `folder` that one and `cwd` the checkout: `dockerfile` writes a gap for such a build where Buildx does not read it
    as written."""
    if not isinstance(doc, dict) or not isinstance(doc.get("jobs"), dict):
        return []
    found, where = [], _directory(doc)
    for job_id, job in doc["jobs"].items():
        if _foreign(job) or not isinstance(job.get("steps"), list):
            continue
        folder = _directory(job) or where
        for index, step in enumerate(job["steps"]):
            if _foreign(step):
                continue
            path, uses, script = f"{rel}#jobs.{job_id}.steps.{index}", step.get("uses"), step.get("run")
            given = step.get("with") if isinstance(step.get("with"), dict) else {}
            if isinstance(uses, str) and _action(uses) == BUILD_ACTION[0]:
                options = [word for key, flag in BUILD_ACTION[1].items() for value in _text(given.get(key) or "")
                           .splitlines() if value.strip() for word in (flag, value.strip())]
                argv = ["docker", "buildx", "build", *options, _text(given.get("context") or ".")]
                found.append({"declared_in": path, "cwd": ".", "argv": argv,
                              **({"computed": True} if "${{" in " ".join(argv) else {})})
                continue
            if not isinstance(script, str):
                continue
            cwd = posixpath.normpath(str(step.get("working-directory") or folder or "."))
            found.extend(_docker_commands(path, script, shell.folder(script, cwd)))
    return found


COMMANDS = ("run", "daodanRuns", "before_script", "script", "tasks")  # where a pipeline's document holds shell text, of each CI


def _without_nextest(item, command: bool = True):
    """A CI's shell text (`command`), or the texts of its document, with `:` in the place of each command that only
    installs cargo-nextest or starts it without running a test (`test_runners.nextest_setup`): the container has no
    nextest, and `cargo test` runs its suites. Every reader takes the same texts, so they all follow the same folders."""
    if isinstance(item, dict):  # GitHub's `defaults.run` and a job called `run` are no text
        return {key: _without_nextest(value, command or key in COMMANDS and not isinstance(value, dict))
                for key, value in item.items()}
    if isinstance(item, list):
        return [_without_nextest(one, command) for one in item]
    if not command or not isinstance(item, str) or "nextest" not in item:
        return item
    return shell.without(item, lambda words: test_runners.nextest_setup(words[compose._wrapped(words):]))


def _step_fact(path: str, step: dict, cwd: str, env: dict, program: str | None) -> dict | None:
    """A step before a job's tests as the `ci_steps` facet states it: `{declared_in, name, cwd, run, env, shell}`
    as GitHub's runner runs it, or `{declared_in, name, cause}` for one Daodan does not run; None for one that is
    not a step of Daodan's: the checkout (its copy), the setup of a tool Daodan prepares (`_sets_up_toolchain`),
    Docker Compose's `up`, `down` and the like (its services are the `compose` facet's) and one that does nothing
    (`shell.nothing`), as where `_without_nextest` left no command."""
    base = {"declared_in": path, **({"name": str(step["name"])} if step.get("name") else {})}
    uses, script = step.get("uses"), step.get("run")
    if isinstance(uses, str):
        action = _action(uses)
        if action == CHECKOUT or (not action.startswith(".") and _sets_up_toolchain(action)):
            return None
        said = _safe_include(uses) if "://" in uses else uses  # an address can hold credentials
        return {**base, "cause": f"it uses {said}: Daodan runs no action, and the name of this one does "
                                 "not say that it sets up a tool Daodan prepares"}
    if not isinstance(script, str) or shell.nothing(script):
        return None
    commands = compose.simple_commands(script)
    composed = [command for command in commands if compose.is_command(command)]
    other = [command for command in composed if compose._split(command)[2] not in COMPOSE_KEPT]
    if other:
        return {**base, "cause": f"it runs `{shlex.join(other[0])}`, Docker Compose on the services it starts, which "
                                 "needs an engine beside the tests"}
    if commands and len(composed) == len(commands):
        return None
    program = step.get("shell") or program
    env = {key: _text(value) for key, value in env.items()}
    # An unused workflow-level secret must not prevent a literal install. Only discard it
    # when the parsed shell is a sequence of literal install commands, never arbitrary scripts.
    if commands and all(system_packages.literal_install(words) is not None for words in commands):
        env = {key: value for key, value in env.items() if "${{" not in value or "$" in script}
    # A scalar with a possible expression is unsafe to replay. Do not extract or display its contents.
    expression = any("${{" in text for text in (script, cwd, *env.values()))
    cause = (UNRESOLVED if not _applies(step) else
             "it reads a CI expression that Daodan cannot evaluate. Supply literal step inputs." if expression else
             f"it runs in {program}, a shell Daodan does not run" if program not in (None, "bash", "sh") else
             f"its folder {cwd} lies outside the checkout" if cwd.startswith(("/", "..")) else None)
    return {**base, "cause": cause} if cause else {**base, "cwd": cwd, "run": script, **({"env": env} if env else {}),
                                                   **({"shell": program} if program else {})}


def _install_step(step: dict, packages: list[str], remainder: str, target: str | None = None) -> dict:
    """Only package names move to the beginning of the preparation. Preserve the step's source and order. `target`,
    the job's image where it is not Daodan's (`_apt_target`), is said in the name, which a failed step's gap carries:
    dpkg checks each name on the image (`system_packages.checked_install`)."""
    return {**step, "packages": packages, "run": remainder,
            "name": f"{step.get('name') or step['declared_in']} · apt install {' '.join(packages)}{_on_image(target)}"}


def _on_image(target: str | None) -> str:
    """The end of the name of a step whose job installs on another image (`_apt_target`)."""
    return f" · the CI installs on {target}, Daodan on Ubuntu 24.04" if target else ""


def _ubuntu(step: dict, cwd: str, default_shell: str | None):
    """The Actions evaluator in Kiri annotates only run steps, never an action or an arbitrary script to replay."""
    run = step.get("run")
    if (not isinstance(run, str) or step.get("uses") or (step.get("shell") or default_shell) not in (None, "sh", "bash")
            or cwd.startswith(("/", "..")) or "${{" in cwd):
        return [], ""
    return system_packages.extract(run)


# Commands that install the project of their folder before they run (`uv run`, `poetry run`, etc., sync the
# project's environment; `system_packages.installer`'s are installs)
PROJECT_RUNS = (("uv", "run"), ("poetry", "run"), ("pdm", "run"), ("hatch", "run"), ("hatch", "env", "run"),
                ("hatch", "test"), ("pipenv", "run"))


def _installs_project(run: str) -> bool:
    """Whether the step's script installs the project of its folder (`PROJECT_RUNS`, `system_packages.installer`),
    by its direct commands."""
    return any(system_packages.installer(words) or any(tuple(words[:len(one)]) == one for one in PROJECT_RUNS)
               for group in shell.direct_commands(run) for _node, words in group)


def _unlinked(place: str, cwd: str, install: tuple[list[str], str], cause: str | None, tests: str | None = None,
              project: bool = False):
    """Offer literal installations, never selected, when the suite is unknown or the job's condition unresolved
    (`cause`, then said once beside them), each the suite's `tests` names where one does. Never offer the
    surrounding shell text. `project`: the job installs the project of the offer's folder (`_installs_project`), so a
    start there takes its APT packages (`dynamic.variables_of`)."""
    packages, run = install
    said = False
    for words in system_packages.declared({"packages": packages, "run": run}):
        if cause and not said:
            said = True
            # What the CI decides stays said; the image only while the offer it stands beside is there (`_workflows`).
            yield {"declared_in": place, "cause": cause,
                   **({} if cause in (UNRESOLVED, GITLAB_UNRESOLVED) else {"beside": True})}
        if step := system_packages.option(cwd, words, place):
            yield {**step, **({"tests": tests} if tests else {}), **({"unresolved": True} if cause else {}),
                   **({"project": True} if project and step.get("packages") else {})}


def _apt_target(job, gitlab=None) -> str | None:
    """The image a Linux job installs its APT packages on, where its archive is not preparation.IMAGE's (Ubuntu
    Noble); None on that one."""
    if gitlab is None:
        target = job.get("daodanRunner") or job.get("runs-on")
        if not isinstance(target, str) or not target.startswith("ubuntu-") or target in ("ubuntu-latest", "ubuntu-24.04"):
            return None
    else:
        defaults = gitlab.get("default")
        inherited = defaults.get("image") if isinstance(defaults, dict) else None
        target = job.get("image", (inherited or gitlab.get("image")) if _inherits(job, "default", "image") else None)
        if isinstance(target, dict):
            target = target.get("name")
        if not target or target in ("ubuntu:24.04", "ubuntu:noble"):
            return None
    # Keep a simple release label. Never echo an expression or a private registry URL in the diagnostic.
    if not isinstance(target, str) or len(target) > 80 or not all(c.isalnum() or c in "-_.:" for c in target):
        target = "a different or unresolved image"
    return target


def _apt_platform(target: str | None) -> str | None:
    """What is said beside the APT packages a job on another image (`_apt_target`) names and Daodan does not install."""
    return target and f"APT targets {target}, while Daodan prepares Ubuntu 24.04. Check the package names on this image."


def _apt_gap(step, names, target=None):
    """Keep the original site for the suite without moving an install across a job boundary. `target`: the job's image
    where it is not Daodan's (`_apt_target`)."""
    return {**{key: step[key] for key in ("declared_in", "tests", "name") if key in step},
            "cause": f"Cannot prepare APT packages {' '.join(names)} before the restore. "
                     "Another command in the job comes first." + (f" {_apt_platform(target)}" if target else "")}


def _other_commands(script):
    commands = compose.simple_commands(script)
    return not commands or any(system_packages.requested(words) is None and not system_packages.idle(words)
                               for words in commands)


def _inline_setup(place, script, cwd, entry, target=None):
    """The literal installations a test's own shell step begins with prepare that test, whatever comes between them.
    `target`: as `_install_step` takes it."""
    names, commands, ordered = [], [], True
    for node, argv in system_packages.leading(script):
        if argv and argv[:2] == ["apt-get", "install"]:
            ordered = ordered and not commands
            names.extend(argv[2:])
        elif argv:
            commands.append(node.text.decode())
    if not names and not commands:
        return None
    step = {"declared_in": place, "tests": entry["declared_in"], "cwd": cwd, "run": "\n".join(commands) or ":"}
    if not ordered:
        return _apt_gap(step, names, target)
    return _install_step(step, list(dict.fromkeys(names)), step["run"], target) if names else step


def _exports_before(script, entry, cwd, read):
    """What a test's own shell text exports before the command that runs `entry` (`shell.exports`)."""
    return shell.exports(script, lambda words: bool(_tests_of(shlex.join(words), cwd, [entry], read)))


def _row_exports(step, entry, cwd, read):
    """`_exports_before` of a workflow's step, from its own folder `cwd`. A variable that not every row of the matrix
    leaves alike is the CI's to decide (`MATRIX`)."""
    rows = [_exports_before(text, entry, shell.folder(text, cwd), read)
            for text in step.get("daodanRuns") or [step["run"]]]
    found = []
    for name in dict.fromkeys(name for row in rows for name, _, _ in row):
        first, *others = [[said for said in row if said[0] == name] for row in rows]
        found += first if all(other == first for other in others) else [(name, MATRIX, False)]
    return found


def _test_env(given: dict, exported, sets: dict, computed=()) -> dict:
    """`env` and `computed` of a test step's fact: the variables the CI gives it, as what its shell exports before the
    tests (`exported`, `shell.exports`' rows, the last word on a name) and then the tests' own command (`sets`) leave
    them. `computed` names those the CI (`computed`) or the shell decides."""
    left = {}
    for key, value, certain in exported:
        if value is None and not certain:  # an `unset` that may not run leaves what it finds, unsure
            value = left[key][0] if key in left else given.get(key)
        left[key] = value, certain
    left |= {key: (value, "$" not in value and "`" not in value) for key, value in sets.items()}
    env = {key: value for key, value in {**given, **{key: value for key, (value, _) in left.items()}}.items()
           if key not in left or value is not None}
    unsure = [*(key for key in computed if key not in left), *(key for key in left if not left[key][1] and key in env)]
    return {**({"env": env} if env else {}), **({"computed": unsure} if unsure else {})}


def _unread_apt(place, script, take):
    """The system packages of a shell text Daodan does not take (`system_packages.unread`), as `_workflows` tells them."""
    names = system_packages.unread(script, take)
    return [] if names is None else [{"declared_in": place, "unread": names}]


def _job_settings(values: dict, steps: list[dict], folders: list) -> dict:
    """Keep literal job settings only where the Actions evaluator and shell agree on a runnable folder."""
    from daodan.core.commands import _env_name

    literals = {key: value for key, value in values.items() if _env_name(key)
                and isinstance(value, (str, bool, int, float)) and "${{" not in str(value)}
    roots = sorted({folder for step, folder in zip(steps, folders, strict=True)
                    if _applies(step) and folder is not None and "${{" not in folder})
    return {"job_env": literals, "env_roots": roots} if literals and roots else {}


def _ci_steps(rel: str, doc, tests: list[dict], read, claimed: set, literal=frozenset()) -> list[dict]:
    """The steps a job of the workflow `doc` runs before its tests, as the `ci_steps` facet states them: for each
    `tests` entry not in `claimed`, the first job step that runs it (`_tests_of`) is its test step, and each step
    before it that runs no entry is a fact (`_step_fact`) with `tests` the entry's `declared_in`. A step whose text
    holds matrix expressions leaves an entry in `literal` (`_literal_suites`) to the step that writes it out. A test step that
    runs the entry inside a Compose service's container (`_composed_tests`) is a fact with its `cause`, and so is
    each step before it, with its own or that one: Daodan runs no step of that job. The test step itself is a fact
    with `test` and, when it gives the tests variables, `env` (the workflow's, the job's, the step's, those its shell
    exports before the tests and those the commands that run the entry set, `_test_env`), `computed` naming those whose
    value the shell computes. A job
    Daodan runs whose shell steps run no entry is a fact (`wrapped`): what it runs may test with a command no reader
    knows (`cargo llvm-cov`, a wrapper), and the `ci_jobs` facet says so (`tests` false). It offers the APT
    packages it installs by folder (`_unlinked`) and, while the project has tests, names them (`_wrapped`): the tests
    may run without them."""
    if not isinstance(doc, dict) or not isinstance(doc.get("jobs"), dict):
        return []
    facts, top, where, default = [], _env(doc), _directory(doc), _shell(doc)
    for job_id, job in doc["jobs"].items():
        if not isinstance(job, dict) or not isinstance(job.get("steps"), list):
            continue
        if job.get("daodanUbuntu") is False:
            continue
        steps = [step if isinstance(step, dict) and step.get("daodanUbuntu") is not False else {} for step in job["steps"]]
        folder, program = _directory(job) or where, _shell(job) or default
        cwds = [posixpath.normpath(str(step.get("working-directory") or folder or ".")) for step in steps]
        # where each step's own `cd`s leave it, None in a folder Daodan cannot tell
        folders = [shell.folder(step["run"], cwd) if isinstance(step.get("run"), str) else None
                   for step, cwd in zip(steps, cwds)]
        tested = [_row_tests(step, cwd, tests, read) if isinstance(step.get("run"), str) else []
                  for step, cwd in zip(steps, cwds)]
        plain = [{entry["declared_in"] for entry, _ in _plain_tests(step, cwd, tests, read)}
                 if isinstance(step.get("run"), str) else set() for step, cwd in zip(steps, cwds)]
        inside = [_composed_tests(step["run"], tests, read) if isinstance(step.get("run"), str) else []
                  for step in steps]
        installs = [_ubuntu(step, cwd, program) for step, cwd in zip(steps, cwds)]
        target = _apt_target(job)
        platform = _apt_platform(target)  # beside what is offered, never beside what this job runs for its suite
        # A preceding shell step can change the archives, add keys or guard an install.
        first_other = next((i for i, step in enumerate(steps)
                            if isinstance(step.get("run"), str) and _other_commands(step["run"])), len(steps))
        # A wrapper may hide the test command. Offer the installation by folder, without selecting it, and say so.
        last_test = max((i for i, (suite, service) in enumerate(zip(tested, inside)) if suite or service), default=-1)
        unlinked = last_test == -1
        offered = set()  # (step, suite): the step's installations are that suite's offer
        named = set()  # the steps whose installations Daodan does not take are said (`_unread_apt`)
        taken = {}  # suite: the job's step that runs it first
        wanted = sorted({name for step, (names, _) in zip(steps, installs)
                         if _applies(job) and step.get("daodanUbuntu") is True for name in names}) if (
            unlinked and tests) else []
        if unlinked and _applies(job) and any(
                step.get("daodanUbuntu") is True and isinstance(step.get("run"), str) for step in steps):
            facts.append({"declared_in": f"{rel}#jobs.{job_id}", "wrapped": wanted,
                          **_job_settings({**top, **_env(job)}, steps, folders)})
        projects = {cwd for step, cwd in zip(steps, cwds) if isinstance(step.get("run"), str)
                    and step.get("daodanUbuntu") is not False and _installs_project(step["run"])}

        def unread(number, runs=False):
            """Name the installations of a step that Daodan neither runs (`runs`: it does) nor offers, once."""
            run = steps[number].get("run")
            if number in named or not isinstance(run, str) or inside[number]:
                return
            refused = installs[number] == ([], "") or not runs and folders[number] is None  # it takes none of them
            if gap := _unread_apt(f"{rel}#jobs.{job_id}.steps.{number}", run, None if refused else
                                  system_packages.leading if tested[number] else system_packages.literal):
                named.add(number)
                facts.extend(gap)

        def offer(number, suite, cause=None, said=False):
            """Offer a step's installations to a suite, with `cause` beside the APT ones, and name those Daodan cannot
            offer. `said`: a gap has both already."""
            if (number, suite) not in offered and folders[number] is not None:
                offered.add((number, suite))
                facts.extend(row for row in _unlinked(
                    f"{rel}#jobs.{job_id}.steps.{number}", folders[number], installs[number],
                    cause if installs[number][0] and not said else None, suite) if row not in facts)
            if not said:
                unread(number)

        for index in range(len(steps)):
            here = f"{rel}#jobs.{job_id}.steps.{index}"
            # Only the Actions reader can attest to the platform. Older reports carry no assessment.
            eligible = _applies(job) and _applies(steps[index])
            # A step before the tests that Daodan does not run, or cannot tell that it runs, has that gap already.
            if (eligible and (installs[index] != ([], "") or tested[index])
                    or "daodanUbuntu" in steps[index] and index > last_test):
                unread(index, runs=index <= last_test)
            if "daodanUbuntu" in steps[index] and index > last_test:
                reason = (platform if installs[index][0] else None) if eligible else UNRESOLVED
                cwd = folders[index]
                if cwd is not None:
                    facts.extend(_unlinked(here, cwd, installs[index], reason,
                                           project=reason is None and index <= first_other and cwd in projects))
            for entry, service, command, sets in [(entry, None, None, sets) for entry, sets in tested[index]] + [
                    (*item, {}) for item in inside[index]]:
                if entry["declared_in"] in claimed or (
                        "daodanRuns" in steps[index] and entry["declared_in"] in literal - plain[index]):
                    # The test step's own too. One this job runs for the suite is no offer (`installations`), and what
                    # is lost of the steps before the suite's first run has its cause there, also when that run is
                    # a later step of this job, which writes the command out.
                    suite = entry["declared_in"]
                    later = -1 if suite in claimed else next(
                        (n for n in range(index + 1, len(steps)) if _applies(job) and _applies(steps[n])
                         and suite in plain[n]), -1)
                    for number in range(index + 1):
                        offer(number, suite, platform,
                              said=number <= taken.get(suite, -1) or number < later and not tested[number])
                    continue
                if not eligible:
                    # Unresolved is not absent: the job's literal installations up to its test step are offered,
                    # not selected, and the gap names where the job begins, or the test step its own condition.
                    first = here if _applies(job) else f"{rel}#jobs.{job_id}.steps.0"
                    facts.append({"declared_in": first, "tests": entry["declared_in"],
                                  "cause": UNRESOLVED_STEP if _applies(job) else _unresolved_job(job)})
                    for number in range(index + 1):
                        offer(number, entry["declared_in"])
                    continue
                claimed.add(entry["declared_in"])
                taken[entry["declared_in"]] = index
                why = service and (f"the job runs its tests in `{shlex.join(command)}`, inside the container of its "
                                   f"Compose service {service}, which Daodan does not start")
                moves_apt = steps[index].get("daodanUbuntu") is True and any(
                    names and i <= first_other and steps[i].get("daodanUbuntu") is True and not tested[i]
                    for i, (names, _) in enumerate(installs[:index]))
                for number in range(index):
                    # Of a test step with an expression only the start was read: what follows it does not run.
                    fact = None if tested[number] and "${{" not in steps[number]["run"] else _step_fact(
                        f"{rel}#jobs.{job_id}.steps.{number}", steps[number], cwds[number],
                        {**top, **_env(job), **_env(steps[number])}, program)
                    packages, remainder = installs[number]
                    if (fact and not packages and moves_apt and steps[number].get("daodanUbuntu") is True
                            and remainder and "run" in fact):
                        # APT already updates the indexes before installing, even for an update in a separate step.
                        fact["run"] = remainder
                    if fact and packages and not why and number > first_other:
                        fact = _apt_gap(fact, packages, target)
                    elif fact and packages and not why and (steps[number].get("daodanUbuntu") is not True
                                                         or steps[index].get("daodanUbuntu") is not True):
                        # Its literal installations stay an offer beside the cause, never selected.
                        offer(number, entry["declared_in"], platform)
                        fact = {"declared_in": fact["declared_in"], "cause": UNRESOLVED}
                    elif fact and packages and not why:
                        place = fact["declared_in"]
                        if "cause" not in fact:
                            fact = _install_step(fact, packages, remainder, target)
                        else:
                            # Never remove a guard from arbitrary code. Only the literal package names are usable.
                            facts.append({**_install_step({"declared_in": place, "cwd": cwds[number]}, packages, ":",
                                                          target), "tests": entry["declared_in"]})
                            if not any(cmd != [":"] for cmd in compose.simple_commands(remainder)):
                                continue
                            fact = {**fact, "declared_in": place + ".remainder"}
                    if fact and why:  # no step of that job runs
                        fact = {key: fact[key] for key in ("declared_in", "name") if key in fact} | {
                            "cause": fact.get("cause") or f"{why} ({here}): Daodan runs no step of the job"}
                    facts += [{**fact, "tests": entry["declared_in"]}] if fact else []
                name = {"name": str(steps[index]["name"])} if steps[index].get("name") else {}
                if why:
                    facts.append({"declared_in": here, **name, "cause": f"{why}: the tests Daodan runs are not the "
                                  "job's", "tests": entry["declared_in"]})
                    continue
                if steps[index].get("daodanUbuntu") is True and installs[index] != ([], ""):
                    inline = _inline_setup(here, steps[index]["run"], cwds[index], entry, target)
                    if inline and inline.get("packages") and index > first_other:
                        inline = _apt_gap({"declared_in": here, "tests": entry["declared_in"], **name},
                                          inline["packages"], target)
                    if inline:
                        facts.append(inline)
                env = {key: _text(value) for key, value in {**top, **_env(job), **_env(steps[index])}.items()}
                # the test step, with what it gives the tests, which Daodan's own command for them gets too
                facts.append({"declared_in": here, "tests": entry["declared_in"], **name, "test": True, **_test_env(
                    env, _row_exports(steps[index], entry, cwds[index], read), sets)})
    return facts


def _text(value) -> str:
    return json.dumps(value) if isinstance(value, bool) else "" if value is None else str(value)


def _expand(text: str, variables: dict) -> tuple[str, bool]:
    """GitLab's one pass for $NAME, ${NAME} and $. Other runner syntax needs the CI environment."""
    template = Template(text)
    if not template.is_valid():
        return text, True
    keys = template.get_identifiers()
    if any(key not in variables for key in keys):
        return text, True
    return template.substitute({key: _text(variables[key]) for key in keys}), False


def _referenced(doc, value, depth: int = 0):
    """`value` of GitLab's pipeline `doc` (first the whole of it) with each `!reference [path]` (as `REFERENCE` prints
    it) the value at that path, its own references resolved too, as GitLab resolves them when it loads the file, before
    `extends`; one whose path the file does not hold, or that nests more than `NESTING`, stays, with `unresolved` its
    cause."""
    if isinstance(value, dict) and set(value) == {"!reference"} and isinstance(value["!reference"], list):
        path, target = value["!reference"], doc
        if depth >= NESTING:
            return {**value, "unresolved": "nests"}
        for key in path:
            if not isinstance(target, dict) or key not in target:
                return {**value, "unresolved": "missing"}
            target = target[key]
        return _referenced(doc, target, depth + 1)
    if isinstance(value, dict):
        return {key: _referenced(doc, item, depth) for key, item in value.items()}
    if isinstance(value, list):
        return [_referenced(doc, item, depth) for item in value]
    return value


def _unresolved(value) -> dict | None:
    """The first reference `_referenced` left in `value`."""
    if isinstance(value, dict):
        if "unresolved" in value and "!reference" in value:
            return value
        value = list(value.values())
    for item in value if isinstance(value, list) else ():
        if found := _unresolved(item):
            return found
    return None


def _unread(rel: str, doc: dict, job_id: str, found: dict) -> dict:
    """The gap of a job holding a reference `_referenced` could not resolve (`found`)."""
    path = f"[{', '.join(map(str, found['!reference']))}]"
    cause = ("which nests more than ten references: GitLab does not resolve it" if found["unresolved"] == "nests" else
             f"which {rel} does not hold" + (": it may be in a file it includes, which Daodan does not read"
                                              if doc.get("include") else ""))
    return {"kind": "reference_not_found", "path": f"{rel}#{job_id}", "reference": found["!reference"],
            "detail": f"{rel}#{job_id} references {path}, {cause}; Daodan reads nothing of the job"}


def _merged(base: dict, over: dict) -> dict:
    out = dict(base)
    for key, value in over.items():
        out[key] = _merged(out[key], value) if isinstance(out.get(key), dict) and isinstance(value, dict) else value
    return out


def _extended(doc: dict, job: dict, depth: int = 0) -> dict:
    """`job` over the jobs it `extends`, as GitLab merges them: hashes key by key, every other value replaced, the
    later template and then the job itself winning; at most 11 levels."""
    parents, merged = job.get("extends"), {}
    for name in [parents] if isinstance(parents, str) else parents if isinstance(parents, list) else []:
        if isinstance(doc.get(name), dict) and depth < 11:
            merged = _merged(merged, _extended(doc, doc[name], depth + 1))
    return _merged(merged, {key: value for key, value in job.items() if key != "extends"})


def _inherits(job: dict, kind: str, key: str) -> bool:
    """Whether `job` takes `key` of the pipeline's `default:` (`kind` default) or global `variables` (`inherit`)."""
    said = job["inherit"].get(kind, True) if isinstance(job.get("inherit"), dict) else True
    return key in said if isinstance(said, list) else said is not False


def _hosts(image: str, alias) -> list[str]:
    """The names gitlab-runner gives a service: its aliases (spaces or commas between them), then its image
    without tag, digest and registry port, with `/` as `__`, then as `-` (`services.SplitNameAndVersion`)."""
    # The runner's own rule is Go (gitlab-runner's `SplitNameAndVersion`), which the
    # container's helper does not link: this follows it. urlsplit separates the registry authority (and its port)
    # from the path.
    ref = urlsplit("//" + image.partition("@")[0])
    path = ref.path.partition(":")[0]
    if not ref.hostname or not is_image(image):
        raise ValueError("the image is not a valid reference")
    service = (ref.hostname or "") + path
    aliases = str(alias or "").replace(",", " ").split()
    return list(dict.fromkeys([*aliases, service.replace("/", "__"), service.replace("/", "-")]))


def _variables(top: dict, job: dict) -> tuple[dict, list[str], dict]:
    """The variables GitLab's runner gives `job`: the pipeline's it inherits (`top`) and its own, each expanded
    once over them as written (`_expand`; `expand: false` keeps it as written), the names of those that reference
    one the file does not define (the CI's, kept as written), and the values as written."""
    written = {**{key: value for key, value in top.items() if _inherits(job, "variables", key)},
               **(job["variables"] if isinstance(job.get("variables"), dict) else {})}
    given = {key: value.get("value") if isinstance(value, dict) else value for key, value in written.items()}
    variables, computed = {}, []
    for key, value in given.items():
        text, unknown = _expand(value, given) if isinstance(value, str) and not (
            isinstance(written[key], dict) and written[key].get("expand") is False) else (value, False)
        variables[key] = value if unknown else text
        computed += [key] if unknown else []
    return variables, computed, given


def _lines(value) -> list:
    """A `script` as GitLab runs it: its lines, nested lists flattened (each kept at its own index)."""
    return [_flat(item) for item in ([value] if isinstance(value, str) else value if isinstance(value, list) else [])]


def _flat(item) -> list[str]:
    return [item] if isinstance(item, str) else [line for part in item for line in _flat(part)] \
        if isinstance(item, list) else []


def _gitlab_jobs(rel: str, doc):
    """Each job of GitLab's pipeline `doc` with a script, its templates applied (`_extended`), and its lines in the
    order its shell runs them: `(job_id, job, [(declared_in, line)])`."""
    default = doc["default"] if isinstance(doc.get("default"), dict) else {}
    for job_id, job in doc.items():
        if job_id in GITLAB_KEYWORDS or str(job_id).startswith(".") or not isinstance(job, dict):
            continue
        job = _extended(doc, job)
        if "script" not in job or _unresolved(job):  # `_gitlab` says the reference
            continue
        before = job["before_script"] if "before_script" in job else (
            default.get("before_script", doc.get("before_script")) if _inherits(job, "default", "before_script") else None)
        yield job_id, job, [(f"{rel}#{job_id}.{key}.{index}", line) for key, value in (("before_script", before),
                                                                                         ("script", job["script"]))
                            for index, item in enumerate(_lines(value)) for line in item]


def _gitlab_guarded(job: dict) -> bool:
    return any(key in job for key in ("rules", "only", "except")) or job.get("when", "on_success") != "on_success"


def _gitlab_runs(doc: dict, job: dict) -> bool:
    """Whether Daodan runs a GitLab job's lines: no condition guards it (`rules`, `only`, `except`, `when`) and no
    `tags`, its own or `default:`'s, choose a runner Daodan does not know."""
    default = doc["default"] if isinstance(doc.get("default"), dict) else {}
    tagged = job.get("tags") or ("tags" not in job and default.get("tags") and _inherits(job, "default", "tags"))
    return not _gitlab_guarded(job) and not tagged


def _gitlab_job(rel, doc, job_id, job):
    return {"declared_in": f"{rel}#{job_id}", "ubuntu": True if _gitlab_runs(doc, job) else None}


def _gitlab_ci_jobs(rel: str, doc) -> list[dict]:
    """Each job of GitLab's pipeline `doc` with a script as the `ci_jobs` facet states it: true where Daodan runs its
    lines (`_gitlab_runs`), else null."""
    return [_gitlab_job(rel, doc, job_id, job)
            for job_id, job, _lines in _gitlab_jobs(rel, doc)] if isinstance(doc, dict) else []


def _gitlab_tests(rel: str, doc, tests: list[dict], read, runners: list[str], resolved: bool | None = None) -> list[dict]:
    """The `tests` entries the lines of GitLab's pipeline `doc` declare (`_declared`), each in the project's
    folder, where GitLab runs them. `resolved`: only the jobs Daodan runs (`_gitlab_runs`), or only the others;
    None, both."""
    if not isinstance(doc, dict):
        return []
    found = []
    for _job_id, job, lines in _gitlab_jobs(rel, doc):
        if resolved is not None and _gitlab_runs(doc, job) != resolved:
            continue
        for (here, line), cwd in zip(lines, _gitlab_folders(lines)):
            if isinstance(line, str):
                found.extend(_declared_all(here, line, cwd, [*tests, *found], read, runners))
    return found


def _gitlab_setup(lines, name, variables, target=None):
    """Keep one shell for the job, with the original YAML locations of its installations. `target`: as `_install_step`
    takes it."""
    step = {"declared_in": lines[0][0], **name}
    started = next((text for _, text in lines if compose.mentions(text)), None)
    if started:
        return {**step, "cause": f"it runs `{started}`, on the Docker the job starts, which Daodan does not "
                                 "read: Daodan runs no line of the job"}
    script = "\n".join(text for _, text in lines)
    step.update(cwd=".", run=script)
    if variables:
        step["env"] = variables
    if len(lines) > 1:
        sites = [site for site, text in lines for _ in range(text.count("\n") + 1)]
        step["prepares"] = [{"declared_in": sites[node.start_point[0]], "argv": words}
                            for node, words in system_packages.literal(script)]
    packages, remainder = system_packages.extract(script)
    return _install_step(step, packages, remainder, target) if packages else step


def _gitlab_steps(rel: str, doc, tests: list[dict], read, claimed: set) -> list[dict]:
    """The lines a job of GitLab's pipeline `doc` runs before its tests, as the `ci_steps` facet states them.
    GitLab runs a job's `before_script` (its own, or `default:`'s when it inherits it) and `script` lines in one
    shell in the project's folder, stopping at the first that fails: for each `tests` entry not in `claimed`, the
    first line that runs it (`_tests_of`) is the test step, `{declared_in, tests, name, test, env, computed}` with
    the job's variables (`_variables`), those its shell exports before the tests (`shell.exports`) and those it sets for
    the tests' command (`_test_env`); the lines before it are one step `{declared_in, tests, name, cwd, run, env}`
    (`<rel>#<job>.<key>.<index>` of its first line), or `{.., cause}` where one starts Docker Compose, which runs on
    the Docker the job starts: Daodan runs no line of that job. A job Daodan does not run (`_gitlab_runs`) has the
    cause on its first line and its literal installations offered."""
    if not isinstance(doc, dict):
        return []
    top = doc["variables"] if isinstance(doc.get("variables"), dict) else {}
    facts = []
    for job_id, job, lines in _gitlab_jobs(rel, doc):
        variables, computed, _ = _variables(top, job)
        guarded = not _gitlab_runs(doc, job)
        target = _apt_target(job, doc)
        platform = _apt_platform(target)  # beside what is offered, as in a workflow's job (`_ci_steps`)
        folders = list(_gitlab_folders(lines))
        tested = [_tests_of(line, cwd, tests, read) for (_, line), cwd in zip(lines, folders)]
        unlinked = not any(tested)
        offered, taken, guarded_reported = set(), {}, set()  # as in a workflow's job (`_ci_steps`)
        # A wrapper may hide the test command, as in a workflow's job (`_ci_steps`)
        if unlinked and not guarded and lines:
            facts.append({"declared_in": f"{rel}#{job_id}", "wrapped": sorted(
                {name for _, line in lines for name in system_packages.extract(line)[0]}) if tests else []})
        for number, (here, line) in enumerate(lines):
            facts.extend(_unread_apt(here, line, system_packages.leading if tested[number] else system_packages.literal))
            if unlinked and folders[number] is not None:
                install = system_packages.extract(line)
                reason = GITLAB_UNRESOLVED if guarded else (platform if install[0] else None)
                facts.extend(_unlinked(here, folders[number], install, reason))
            for entry, sets in tested[number]:
                if guarded or entry["declared_in"] in claimed:
                    # As on GitHub: the literal installations of a job that is not the suite's are offered, not selected,
                    # and one Daodan cannot tell that it runs has the gap on its first line.
                    if guarded:
                        key = (lines[0][0], entry["declared_in"])
                        if key not in guarded_reported:
                            guarded_reported.add(key)
                            facts.append({"declared_in": lines[0][0], "tests": entry["declared_in"], "name": str(job_id),
                                          "cause": GITLAB_UNRESOLVED})
                    for before in range(taken.get(entry["declared_in"], -1) + 1, number + 1):
                        if (before, entry["declared_in"]) not in offered and folders[before] is not None:
                            offered.add((before, entry["declared_in"]))
                            install = system_packages.extract(lines[before][1])
                            facts.extend(row for row in _unlinked(
                                lines[before][0], folders[before], install,
                                platform if install[0] and not guarded else None, entry["declared_in"]) if row not in facts)
                    continue
                claimed.add(entry["declared_in"])
                taken[entry["declared_in"]] = number
                name = {"tests": entry["declared_in"], "name": str(job_id)}
                prior = [row for i, row in enumerate(lines[:number]) if not tested[i] and not shell.nothing(row[1])]
                setup, late = _gitlab_setup(prior, name, variables, target) if prior else {}, []
                if setup and "cause" not in setup:
                    # A GitLab setup runs in a single shell. APT left in its body followed a different command.
                    late = [pkg for _, words in system_packages.literal(setup["run"])
                            for pkg in system_packages.requested(words) or ()]
                if late and not setup.get("packages"):  # `_install_step` names the image of the names it moves
                    setup["name"] += _on_image(target)
                if setup and number and prior != lines[:number]:
                    setup["declared_in"] = prior[-1][0]
                if setup:
                    facts.append(setup)
                inline = _inline_setup(here, line, folders[number], entry, target)
                if inline and inline.get("packages") and ("cause" in setup
                                                          or any(_other_commands(text) for _, text in prior)):
                    # One gap for the site, with those the lines before it install after another command.
                    inline, late = _apt_gap({**name, "declared_in": here}, [*late, *inline["packages"]], target), []
                if late:
                    # The original shell still owns these lines. Its exit code cannot prove each installation.
                    facts.append(_apt_gap({**name, "declared_in": here}, late, target))
                if inline:
                    if "cause" not in setup or "cause" in inline:  # with a setup that does not run, only what is lost
                        facts.append(inline)
                # what the lines before it export reaches the tests too: one shell runs them all
                exported = [*(one for _, text in prior for one in shell.exports(text)),
                            *_exports_before(line, entry, folders[number], read)]
                facts.append({"declared_in": here, **name, "test": True, **_test_env(variables, exported, sets, computed)})
    return facts


def _gitlab(rel: str, doc) -> tuple[list[dict], list[dict]]:
    """Each service a job of GitLab's pipeline `doc` runs with, as GitLab gives it (the module's docstring), and a
    gap for each file the pipeline includes."""
    if not isinstance(doc, dict):
        return [], []
    include = doc.get("include")
    gaps = [{"kind": "include_not_read", "path": rel, "include": safe,
             "detail": f"{rel} includes {quoted(json.dumps(safe))}: Daodan does not read it, and the services its jobs "
                       "declare do not start"}
            for item in ([include] if isinstance(include, (str, dict)) else include if isinstance(include, list) else [])
            for safe in [_safe_include(item)]]
    default = doc["default"] if isinstance(doc.get("default"), dict) else {}
    top = doc["variables"] if isinstance(doc.get("variables"), dict) else {}
    found = []
    for job_id, job in doc.items():
        if job_id in GITLAB_KEYWORDS or str(job_id).startswith(".") or not isinstance(job, dict):
            continue
        job = _extended(doc, job)
        if unresolved := _unresolved(job):
            gaps.append(_unread(rel, doc, job_id, unresolved))
            continue
        scripts = [job.get("before_script", default.get("before_script") if _inherits(job, "default",
                                                                                        "before_script") else None),
                   job.get("script")]
        gaps += [{"kind": "compose_not_read", "path": f"{rel}#{job_id}",
                  "detail": f"{rel}#{job_id} runs `{line}`: Daodan reads Docker Compose where a GitHub Actions step "
                            "starts it, not in a GitLab job, whose Compose runs on the Docker the job starts"}
                 for lines in scripts for line in _flat(lines) if compose.mentions(line)]
        declared = job["services"] if "services" in job else (
            default.get("services", doc.get("services")) if _inherits(job, "default", "services") else None)
        if "script" not in job or not isinstance(declared, list):
            continue
        variables, computed, given = _variables(top, job)
        for index, service in enumerate(declared):
            service = {"name": service} if isinstance(service, str) else service
            if not isinstance(service, dict) or not service.get("name"):
                continue
            image, unknown = _expand(str(service["name"]), given)
            # a variable the CI gives: the image, and the names the runner derives from it, are unknown
            if unknown and is_image(str(service["name"])):
                gaps.append({"kind": "model_partial", "path": f"{rel}#{job_id}.services.{index}",
                             "detail": f"The GitLab service image {service['name']} uses a variable the CI gives.",
                             "remedy": "Give the service a literal image reference, or check it in the CI."})
                continue
            try:
                hosts = _hosts(image, service.get("alias"))
            except ValueError:
                gaps.append({"kind": "model_partial", "path": f"{rel}#{job_id}.services.{index}",
                             "detail": "The GitLab service image has an unreadable registry address.",
                             "remedy": "Give the service a valid literal image reference."})
                continue
            own = service["variables"] if isinstance(service.get("variables"), dict) else {}
            found.append({"name": hosts[0], "image": image, "declared_in": f"{rel}#{job_id}.services.{index}",
                          "host": hosts[0], **({"aliases": hosts[1:]} if hosts[1:] else {}),
                          **({"env": {**variables, **own}} if variables or own else {}),
                          **{key: service[key] for key in ("entrypoint", "command") if service.get(key)},
                          **({"job_env": variables} if variables else {}),
                          **({"computed": computed} if computed else {}), "wait": "ports"})
    return found, gaps


SOURCEHUT_HOME = "/home/build"
SOURCEHUT_UBUNTU_24 = frozenset({"ubuntu/24.04", "ubuntu/24.04-lts", "ubuntu/noble", "ubuntu/lts",
                                 "ubuntu:24.04", "ubuntu:noble"})
SOURCEHUT_FOREIGN = ("freebsd", "openbsd", "netbsd", "macos", "darwin", "windows")


def _sourcehut_image(doc: dict) -> tuple[bool | None, bool, str | None, str | None]:
    """Return `(ubuntu_verdict, is_linux, apt_target, platform_note)` for a SourceHut Builds manifest."""
    raw = doc.get("image")
    text = raw.strip() if isinstance(raw, str) else ""
    norm = text.lower()
    if not norm:
        return None, False, None, "Manifest declares no image, while Daodan prepares Ubuntu 24.04."
    if norm.startswith(SOURCEHUT_FOREIGN):
        return False, False, None, None
    label = text if len(text) <= 80 and all(c.isalnum() or c in "-_.:/" for c in text) else "a non-Ubuntu image"
    if norm in SOURCEHUT_UBUNTU_24:
        return True, True, None, None
    if norm == "ubuntu" or norm.startswith(("ubuntu/", "ubuntu:")):
        return True, True, label, _apt_platform(label)
    return None, True, None, f"Manifest targets {label}, while Daodan prepares Ubuntu 24.04. Check the Ubuntu package names."


def _sourcehut_clone(doc: dict) -> tuple[str | None, str | None]:
    """Single cloned repository directory name under `/home/build` from `sources:`, or `(None, reason)`."""
    sources = doc.get("sources")
    if not isinstance(sources, list) or not sources:
        return None, "Manifest declares no single repository URL in `sources` to map `/home/build/<repo>` to the checkout."
    names: list[str] = []
    for item in sources:
        if not isinstance(item, str) or not item.strip():
            return None, "Manifest `sources` contains a non-literal entry."
        base = PurePosixPath(urlsplit(item.strip()).path.rstrip("/")).name.removesuffix(".git")
        if not base or base in (".", ".."):
            return None, "Manifest `sources` URL has no repository folder name."
        names.append(base)
    if len(names) != 1:
        return None, "Manifest `sources` clones multiple repositories into `/home/build`; checkout folder is ambiguous."
    return names[0], None


def _sourcehut_tasks(rel: str, doc: dict) -> list[tuple[str, str, str]]:
    """Return `[(declared_in, task_name, script)]` for each mapping entry in SourceHut `tasks:`."""
    raw = doc.get("tasks")
    if not isinstance(raw, list):
        return []
    out: list[tuple[str, str, str]] = []
    for index, item in enumerate(raw):
        if isinstance(item, dict) and len(item) == 1:
            name, script = next(iter(item.items()))
            if isinstance(name, str) and isinstance(script, str):
                out.append((f"{rel}#tasks.{index}", name, script))
    return out


def _sourcehut_task_body(script: str, clone: str | None) -> tuple[str | None, str]:
    """Resolve leading `cd` statements from `/home/build` against `/home/build/<clone>`, replacing consumed leading
    `cd` commands with `:` so the remaining script runs from the checkout-relative directory."""
    if clone is None:
        return None, script
    prefix = f"{SOURCEHUT_HOME}/{clone}"
    if shell.written("") is None:
        return None, script
    target = shell.folder(script, SOURCEHUT_HOME)
    if target is None:
        return None, script
    if target != prefix and not target.startswith(prefix + "/"):
        return target, script
    rel_cwd = "." if target == prefix else target.removeprefix(prefix + "/")

    from daodan.core.languages import _treesitter
    loaded = _treesitter.get_parser("bash")
    if loaded is None:
        return rel_cwd, script
    source = script.encode("utf-8")
    root = loaded[0].parse(source).root_node
    spans: list[tuple[int, int]] = []
    done = False
    for node in root.named_children:
        if done or node.type in shell.SKIPPED_LEADING:
            continue
        if node.type in ("command", "list") and not (node.next_sibling and node.next_sibling.type == "&"):
            chain = shell._and_commands(node)
            if chain is not None:
                for cmd in chain:
                    words = shell._words(cmd, source)
                    if words[0] == "cd":
                        spans.append((cmd.start_byte, cmd.end_byte))
                    elif words[0] in shell.SAFE_LEADING:
                        continue
                    else:
                        done = True
                        break
                continue
        break
    if not spans:
        return rel_cwd, script
    rebuilt = bytearray()
    cursor = 0
    for start_b, end_b in spans:
        rebuilt.extend(source[cursor:start_b])
        rebuilt.extend(b":")
        cursor = end_b
    rebuilt.extend(source[cursor:])
    return rel_cwd, rebuilt.decode("utf-8")


def _sourcehut_packages(doc: dict) -> tuple[list[str], list[str]]:
    """Return `(valid_apt_names, raw_names)` from top-level SourceHut `packages:`."""
    raw = doc.get("packages")
    if not isinstance(raw, list):
        return [], []
    names = [item.strip() for item in raw if isinstance(item, str) and item.strip()]
    if not names:
        return [], []
    extracted, _ = system_packages.extract("apt-get install -y " + " ".join(shlex.quote(p) for p in names))
    return extracted, names


def _sourcehut_tests(rel: str, doc, tests: list[dict], read, runners: list[str], resolved: bool | None = None) -> list[dict]:
    """The `tests` entries a SourceHut Builds manifest declares (`_declared_all`), mapped from `/home/build/<clone>`."""
    if not isinstance(doc, dict):
        return []
    ubuntu, linux, _, _ = _sourcehut_image(doc)
    if not linux or ubuntu is False:
        return []
    if resolved is not None and (ubuntu is True) != resolved:
        return []
    clone, _ = _sourcehut_clone(doc)
    found: list[dict] = []
    for place, _name, script in _sourcehut_tasks(rel, doc):
        cwd, body = _sourcehut_task_body(script, clone)
        if cwd is None or cwd.startswith(("/", "..")):
            continue
        found.extend(_declared_all(place, body, cwd, [*tests, *found], read, runners))
    return found


def _sourcehut_steps(rel: str, doc, tests: list[dict], read, claimed: set) -> tuple[list[dict], list[dict]]:
    """The `ci_steps` facts and gaps of a SourceHut Builds manifest (`man.sr.ht/builds.sr.ht`)."""
    if not isinstance(doc, dict):
        return [], []
    ubuntu, linux, target, platform = _sourcehut_image(doc)
    if not linux or ubuntu is False:
        return [], []
    clone, clone_gap = _sourcehut_clone(doc)
    tasks = _sourcehut_tasks(rel, doc)
    gaps: list[dict] = []
    if clone is None and tasks:
        gaps.append({"kind": "model_partial", "path": rel, "detail": clone_gap})
        return [], gaps

    raw_env = doc.get("environment")
    top_env = {str(k): _text(v) for k, v in (raw_env.items() if isinstance(raw_env, dict) else ())
               if isinstance(k, str) and isinstance(v, (str, int, float, bool))}
    apt_pkgs, raw_pkgs = _sourcehut_packages(doc)
    pkg_site = f"{rel}#packages"

    resolved_tasks = [(place, name, script, *_sourcehut_task_body(script, clone)) for place, name, script in tasks]
    tested = [
        _tests_of(body, cwd, tests, read) if cwd is not None and not cwd.startswith(("/", "..")) else []
        for _place, _name, _script, cwd, body in resolved_tasks
    ]
    unlinked = not any(tested)
    facts: list[dict] = []
    if unlinked:
        if ubuntu is True and tasks:
            facts.append({"declared_in": rel, "wrapped": sorted(set(apt_pkgs)) if tests else []})
        if raw_pkgs:
            if ubuntu is True and apt_pkgs:
                facts.extend(_unlinked(pkg_site, ".", (apt_pkgs, ""), platform))
            elif platform:
                facts.append({"declared_in": pkg_site, "cause": f"Cannot prepare packages {' '.join(raw_pkgs[:12])}: {platform}"})
        return facts, gaps

    eligible = ubuntu is True
    for index, (place, name, _script, cwd, body) in enumerate(resolved_tasks):
        if cwd is None:
            gaps.append({"kind": "model_partial", "path": place,
                         "detail": "Computed directory in SourceHut task. Check this task in the runner."})
            continue
        for entry, sets in tested[index]:
            if entry["declared_in"] in claimed:
                if eligible and apt_pkgs:
                    facts.extend(row for row in _unlinked(pkg_site, ".", (apt_pkgs, ""), platform, entry["declared_in"])
                                 if row not in facts)
                continue
            claimed.add(entry["declared_in"])
            if not eligible:
                why = platform or "Daodan cannot verify that this SourceHut image matches Ubuntu 24.04."
                if raw_pkgs:
                    facts.append({"declared_in": pkg_site, "tests": entry["declared_in"],
                                  "cause": f"Cannot prepare packages {' '.join(raw_pkgs[:12])}: {why}"})
                elif index > 0:
                    facts.append({"declared_in": resolved_tasks[0][0], "tests": entry["declared_in"],
                                  "cause": f"{why} Setup tasks before `{name}` do not run."})
            else:
                if raw_pkgs:
                    pkg_step = {"declared_in": pkg_site, "cwd": ".", "tests": entry["declared_in"], "name": "packages"}
                    if not apt_pkgs:
                        facts.append({**pkg_step, "cause": f"Cannot prepare APT packages {' '.join(raw_pkgs[:12])}."})
                    else:
                        facts.append(_install_step(pkg_step, apt_pkgs, ":", target))
                for prev in range(index):
                    p_place, p_name, _p_orig, p_cwd, p_body = resolved_tasks[prev]
                    if tested[prev] or shell.nothing(p_body):
                        continue
                    base = {"declared_in": p_place, "name": p_name, "tests": entry["declared_in"]}
                    if p_cwd is None:
                        facts.append({**base, "cause": "its working directory is computed"})
                    elif p_cwd.startswith(("/", "..")):
                        facts.append({**base, "cause": f"its folder {p_cwd} lies outside the checkout"})
                    else:
                        step_item = {**base, "cwd": p_cwd, "run": p_body, **({"env": top_env} if top_env else {})}
                        p_pkgs, p_rem = system_packages.extract(p_body)
                        if p_pkgs:
                            facts.append(_install_step(step_item, p_pkgs, p_rem, target))
                        else:
                            facts.append(step_item)
            exported = _exports_before(body, entry, cwd, read)
            facts.append({"declared_in": place, "tests": entry["declared_in"], "name": name, "test": True,
                          **_test_env(top_env, exported, sets)})
    return facts, gaps


def _wrapped(jobs: list[dict], prepares: list[dict]) -> list[dict]:
    """The gap of each job (`wrapped`) that installs APT packages and runs no command Daodan reads as a test runner, for the
    packages no installation bound to a suite chooses (`system_packages.installations`): a wrapper may run the tests,
    and then they run without them."""
    chosen = {name for one in prepares if not one.get("optional") for name in system_packages.requested(one["argv"]) or ()}
    return [{"kind": "model_partial", "path": job["declared_in"], "detail": (
                f"the job installs {', '.join(names)} with APT and runs no command Daodan reads as a test runner: if a "
                "wrapper (make, tox, a script) runs the tests, the installation is offered, not chosen, and the tests "
                "run without it")}
            for job in jobs if (names := [name for name in job["wrapped"] if name not in chosen])]


def _workflows(answer: dict, read, tests: list[dict] = (), where: str = WORKFLOWS) -> tuple[dict, list[dict]]:
    """The services the workflows' jobs declare, the steps that start Docker Compose and each job with Daodan's
    verdict on it (`ci_jobs`; `tests` false on a job Daodan runs whose shell steps run no test it reads, `wrapped`), as
    facets, and a gap for a workflow the library could not read. `where`: the folder a failed answer has its gap on."""
    if answer["returncode"] != 0:
        return {}, [{"kind": "model_failed", "path": where, "detail": f"yaml: {quoted(answer['stderr'])[-400:]}"}]
    lines, errors = answer["stdout"].splitlines(), quoted(answer["stderr"]).splitlines()
    services, steps, triggers, gaps, before, claimed, declared, builds, jobs = [], [], [], [], [], set(), [], [], []
    runners, docs, tools, actions = _runners(), [], [], []
    if len(lines) % 2:
        gaps.append({"kind": "model_failed", "path": where, "detail": "Incomplete workflow reader output."})
    for rel, text in zip(lines[::2], lines[1::2]):
        try:
            doc = json.loads(text)
        except ValueError:
            gaps.append({"kind": "model_failed", "path": rel, "detail": "Invalid JSON from the workflow reader."})
            continue
        if doc is None:  # the library's message is the line that names the error, above Node's stack
            said = [line.removeprefix(f"{rel}: ") for line in errors if line.startswith(f"{rel}: ")]
            if not said:  # valid empty or comment-only YAML file
                continue
            error = next((line for line in said if line.startswith("Error [ERR_")), None)
            if error:
                gaps.append({"kind": "model_failed", "path": rel,
                             "detail": f"Workflow evaluator failed: {error.partition(']')[0]}]. Check the bundled evaluator."})
                continue
            # The YAML tool reports the exception name in an unstructured log.
            said = next((line for line in said if re.match(r"\w+Error: ", line)), said[-1] if said else "")
            gaps.append({"kind": "model_failed", "path": rel,
                         "detail": f"{rel}: Mercury's YAML library does not read it: {said[:400]}"})
        else:
            if shell.written("") is None:
                gaps.append({"kind": "shell_grammar_unavailable", "path": rel,
                             "detail": "Restore the bundled Bash grammar to read the CI commands."})
            written = _referenced(doc, doc) if rel == GITLAB else doc
            docs.append((rel, _without_nextest(written, False), written))
    # The suite of a folder and runner is a job's Daodan runs; one whose condition is unresolved, only where none is.
    for resolved in (True, False):
        for rel, doc, _ in docs:
            reader = _gitlab_tests if rel == GITLAB else _sourcehut_tests if is_sourcehut(rel) else _ci_tests
            declared += reader(rel, doc, [*tests, *declared], read, runners, resolved)
    for resolved in (True, False):  # then what only the rows of a matrix write, never in the place of a written suite
        for rel, doc, _ in docs:
            if is_workflow(rel):
                declared += _ci_tests(rel, doc, [*tests, *declared], read, runners, resolved, rows=True)
    literal = _literal_suites(docs, [*tests, *declared], read)
    for rel, doc, written in docs:  # a site of `_alternatives` points into what the project wrote
        if rel == GITLAB:
            found, said = _gitlab(rel, doc)
            services, gaps = services + found, gaps + said
            before += _gitlab_steps(rel, doc, [*tests, *declared], read, claimed)
            for (job_id, job, lines), (*_, scripts) in zip(_gitlab_jobs(rel, build_units._table(doc)),
                                                           _gitlab_jobs(rel, build_units._table(written))):
                summary = _gitlab_job(rel, doc, job_id, job)
                _alternatives(summary, ((site, script, None, ()) for site, script in scripts))
                jobs.append(summary)
                if not summary["ubuntu"]:
                    gaps.append({"kind": "model_partial", "path": f"{rel}#{job_id}", "detail": GITLAB_UNRESOLVED})
                for (site, script), cwd in zip(lines, _gitlab_folders(lines)):
                    if cwd is None:
                        gaps.append({"kind": "model_partial", "path": site,
                                     "detail": "Computed directory. Check this job in the runner."})
                    builds.extend(_docker_commands(site, script, cwd))
        elif is_sourcehut(rel):
            table = build_units._table(doc)
            ubuntu, _linux, _target, _platform = _sourcehut_image(table)
            sh_steps, sh_gaps = _sourcehut_steps(rel, table, [*tests, *declared], read, claimed)
            before += sh_steps
            gaps += sh_gaps
            clone, _ = _sourcehut_clone(table)
            sh_tasks = _sourcehut_tasks(rel, table)
            summary = {"declared_in": rel, "ubuntu": ubuntu}
            if sh_tasks and ubuntu is not False:
                prefix = f"{SOURCEHUT_HOME}/{clone}" if clone else None
                _alternatives(summary, ((place, script, SOURCEHUT_HOME if prefix else None, ())
                                        for place, _name, script in _sourcehut_tasks(rel, written)), root_prefix=prefix)
                if clone:
                    for place, _name, script in sh_tasks:
                        cwd, body = _sourcehut_task_body(script, clone)
                        if cwd and not cwd.startswith(("/", "..")):
                            builds.extend(_docker_commands(place, body, cwd))
            jobs.append(summary)
        else:
            actions.extend(_actions(rel, build_units._table(written)))
            tools.extend(_setup_tools(rel, build_units._table(doc), gaps))
            triggers.extend(workflow_triggers(rel, doc))
            found, said = _steps(rel, doc, read)
            services, steps, gaps = services + _services(rel, doc), steps + found, gaps + said
            before += _ci_steps(rel, doc, [*tests, *declared], read, claimed, literal)
            builds += _ci_builds(rel, doc)
            for summary in _ci_jobs(rel, doc):
                key = summary["declared_in"].removeprefix(f"{rel}#jobs.")
                job = build_units._table(written["jobs"].get(key))
                folder = _directory(job) or _directory(doc) or "."
                commands = ((f"{summary['declared_in']}.steps.{n}", step["run"],
                             step.get("working-directory") or folder, step.get("daodanRows"))
                            for n, step in enumerate(job.get("steps") or [])
                            if isinstance(step, dict) and isinstance(step.get("run"), str))
                _alternatives(summary, commands, job.get("daodanMatrix"))
                jobs.append(summary)
    # A runner's system does not change the version a project builds with. What only Windows or macOS jobs set up is the
    # one statement of it, where they agree. A job Daodan can run goes before them, also where it computes the version or
    # takes it from a file, and so does what another source states: `elsewhere` tells the join (`premap._ranked`).
    here = [item for item in tools if "elsewhere" not in item]
    away = [item for item in tools if "elsewhere" in item and item["version"] is not None]
    known = {item["tool"] for item in here}
    versions = Counter(tool for tool, _ in {(item["tool"], item["version"]) for item in away})
    tools = [*(item for item in here if item["version"] is not None),
             *(item for item in away if item["tool"] not in known and versions[item["tool"]] == 1)]
    tools = list({tuple(item.values()): item for item in tools}.values())  # jobs that call one composite action state it once
    rows, (before, prepares) = before, system_packages.installations(
        [item for item in before if ("cause" not in item or item.get("tests"))
         and "wrapped" not in item and "unread" not in item], [*tests, *declared])
    offered = {item["site"] for item in before if item.get("optional")}
    # A setup step without a test binding has no observer to report it.
    gaps.extend({"kind": "model_partial", "path": item["declared_in"], "detail": item["cause"]}
                for item in rows if "cause" in item and not item.get("tests")
                and not (item.get("beside") and item["declared_in"] not in offered))
    gaps.extend({"kind": "model_partial", "path": item["declared_in"], "detail": (
                    f"Cannot prepare APT packages {' '.join(item['unread']) or 'of this step'} before the restore. It "
                    "installs them after another command, with a condition, a redirection or a computed word, or in a "
                    "shell or a folder Daodan does not run. Check that they are there when the tests run.")} for item in rows if "unread" in item)
    wrapped = [item for item in rows if "wrapped" in item]
    gaps.extend(_wrapped(wrapped, prepares))
    untested = {item["declared_in"]: {"tests": False, **{key: item[key] for key in ("job_env", "env_roots")
                                                          if key in item}} for item in wrapped}
    jobs = [{**job, **untested.get(job["declared_in"], {})} for job in jobs]
    return {name: facts for name, facts in (("services", services), ("toolchains", tools), ("workflow_triggers", triggers),
                                            ("compose", steps), ("ci_steps", before), ("tests", declared),
                                            ("prepares", prepares), ("packages", [*system_packages.packages(prepares), *actions]),
                                            ("ci_builds", builds), ("ci_jobs", jobs))
            if facts}, gaps


def workflow_triggers(file, document):
    """The YAML document Mercury already read. The path after # names the exact workflow property."""
    on = document.get("on") if isinstance(document, dict) else None
    if isinstance(on, str):
        events = [(on, f"{file}#on", None)]
    elif isinstance(on, list):
        events = [(name, f"{file}#on.{i}", None) for i, name in enumerate(on) if isinstance(name, str)]
    elif isinstance(on, dict):
        events = [(name, f"{file}#on.{name}", value) for name, value in on.items()]
    else:
        return []
    found = []
    for name, site, value in events:
        if name == "schedule" and isinstance(value, list):
            for i, record in enumerate(value):
                if isinstance(record, dict) and isinstance(record.get("cron"), str):
                    found.append({"event": name, "label": record["cron"], "declared_in": f"{site}.{i}.cron"})
        else:
            found.append({"event": name, "label": name, "declared_in": site})
    return found


def read(context: FactContext, commands: list[NativeCommand], results: list[CommandResult]) -> FactResult:
    tests = (getattr(context, "stated", None) or {}).get("tests") or []
    answer = results[0]
    where = _workflow_location(context) if answer["returncode"] else None
    facts, gaps = _workflows(answer, compose.Reader(context), tests, where or WORKFLOWS)
    return {"facts": facts, **({"gaps": gaps} if gaps else {})}
