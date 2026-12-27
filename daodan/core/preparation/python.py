"""Python in a container run: `uv`, `poetry` and `pip` environments, VCS fallbacks, editable installs, and probes."""
from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
import posixpath
import re
import shlex
import tomllib

from packaging.utils import canonicalize_name

from daodan.core import versions
from daodan.core.paths import inside
from daodan.core.python_manifests import is_requirements, requirements_home
from daodan.core.test_runners import PYTHON_RUNNERS

from .base import (
    PreparationPlan,
    STATE,
    T,
    TAR,
    UNPACK_UV,
    UV,
    WITHOUT,
    failure_marker,
    folder,
    folder_key,
    folder_of,
    invocations,
    local_refusals,
    perimeter_files,
    restore_line,
    restore_log,
    restore_manager_folders,
    restores_for,
    sq,
)

PLANNING = {
    # https://docs.astral.sh/uv/concepts/projects/sync/
    "uv": "Restore: uv run --no-sync assumes an environment already synced for the selected project. "
          "Check the declared groups and extras before choosing the restore.",
    # https://docs.pytest.org/en/stable/reference/exit-codes.html
    "pytest": "Tests: keep the configured working directory, paths and selectors. Exit 5 means no tests "
              "collected. Check discovery and selection before changing dependencies.",
    # https://docs.djangoproject.com/en/stable/topics/testing/overview/
    "django": "Tests: confirm the settings and database backend for this suite. Django's test runner normally "
              "creates its own test database. Check access first and never migrate a live database.",
    # https://pip.pypa.io/en/stable/cli/pip_install/
    "pip": "Restore: install the requirements file or the project the module declares. An editable install "
           "of the project itself is what makes its package and console scripts available.",
    # https://python-poetry.org/docs/cli/#install
    "poetry": "Restore: poetry install also installs the project itself unless --no-root. --with, --only and "
              "--extras select groups and extras. Run commands with poetry run in that environment.",
    # https://flask.palletsprojects.com/en/stable/cli/
    "flask": "Start: flask run finds the application from --app or FLASK_APP, else app.py or wsgi.py, as app, "
             "application or a create_app factory. Cite where the project sets it.",
    # https://fastapi.tiangolo.com/fastapi-cli/
    "fastapi": "Start: fastapi dev reloads and listens on 127.0.0.1:8000. fastapi run is production mode on "
               "0.0.0.0. Either needs the module that holds the app. Cite where it is defined.",
    # https://docs.streamlit.io/develop/api-reference/configuration/config.toml
    "streamlit": "Start: streamlit run <script> serves on port 8501. Its first run can prompt for an email "
                 "and wait unless server.headless is set. Check .streamlit/config.toml.",
    # https://gunicorn.org/reference/settings/
    "gunicorn": "Start: gunicorn <module>:<application> binds 127.0.0.1:8000 by default and reads "
                "./gunicorn.conf.py when present. Read that file before choosing a bind or workers.",
    # https://docs.celeryq.dev/en/stable/userguide/workers.html
    "celery": "A Celery worker (celery -A <app> worker) is a background process, not a web start, and needs "
              "its broker reachable. Check which service supplies the broker.",
    # https://alembic.sqlalchemy.org/en/latest/tutorial.html
    "alembic": "alembic upgrade head changes the database that sqlalchemy.url or env.py names. It is a "
               "migration, not a build. Run it only against a service this run created.",
    # https://www.gradio.app/docs/gradio/blocks#launch
    "gradio": "Start: run the script that calls launch(). It blocks and serves on the first free port from "
              "7860, or GRADIO_SERVER_PORT. Read the port it prints.",
}

UV_VERSION = "0.11.28"
POETRY_VERSION = "2.5.0"  # accepts optional groups declared via PEP 735
UV_NEED = {"files": [UV], "setup": [UNPACK_UV], "version": UV_VERSION, "caps": TAR}
POETRY_NEED = {
    "files": [UV],
    "setup": [
        f"{UNPACK_UV} && uv venv -q --python python3 {T}/poetry && uv pip install -q --python {T}/poetry"
        f" poetry=={POETRY_VERSION} && ln -sf {T}/poetry/bin/poetry {T}/bin/poetry"
    ],
    "registries": True,
    "version": POETRY_VERSION,
    "caps": TAR,
}
NEED = None  # `plan` picks `uv` or `poetry` dynamically from the environments present in the checkout
ENV = None
# Python 3.13+ honours PYTHON_CPU_COUNT; earlier os.cpu_count() can report the host machine rather than the step's
# allocation (`container.shape`), so Daodan bounds `PYTHON_CPU_COUNT`, `PYTEST_XDIST_AUTO_NUM_WORKERS` and
# `UV_CONCURRENT_BUILDS` directly. Python task runners (`poe`, `hatch`, `pdm`, `taskipy`, `pipenv`) spawn child Python
# processes without worker pools of their own and inherit these variables. Kiri enforces the container memory ceiling
# via cgroup v2 and surfaces OOM termination to the person as `tests_killed` / `memory_limit_reached`.
WORKERS = ("PYTHON_CPU_COUNT", "PYTEST_XDIST_AUTO_NUM_WORKERS", "UV_CONCURRENT_BUILDS")

# a folder pip installs (a `setup.py` alone too: pip and uv build it with setuptools' legacy backend, PEP 517's
# fallback) or whose requirements it reads
PYTHON = ("pyproject.toml", "requirements.txt", "setup.py")
PIP = (("pip", "install"), ("pip3", "install"), ("python", "-m", "pip", "install"),
       ("python3", "-m", "pip", "install"))
# The Ubuntu packages the source build of a distribution asks, as its own guide lists them: neither has a Linux wheel
# on PyPI (pycairo 1.29.2 has Windows wheels alone, PyGObject 3.58.1 its sdist alone), so a restore that holds one
# builds it (`benchmarks/gui-python/README.md`, «System packages of a toolkit»). Evaluated: PEP 725's `[external]`
# table, where a distribution would state them for a tool to read; it is a draft and pycairo's `pyproject.toml` has
# none, so the guide's line is the source.
# pycairo: https://pycairo.readthedocs.io/en/latest/getting_started.html («Ubuntu/Debian»).
# PyGObject: https://pygobject.gnome.org/getting_started.html («Installing from PyPI with pip», Ubuntu / Debian).
# shortcut: the names the project declares, not the ones a dependency brings; read the lockfiles when a case asks.
SOURCE_BUILDS = {
    "pycairo": ("libcairo2-dev", "pkg-config", "python3-dev"),
    "pygobject": ("libgirepository-2.0-dev", "gcc", "libcairo2-dev", "pkg-config", "python3-dev", "gir1.2-gtk-4.0"),
}
VENVS = f"{STATE}/venvs"


def venv(env: str) -> str:
    """The environment of folder `env` (or of a run of the observer): a leaf of `VENVS` of its own, so that no
    environment lies inside another (the root's, named by its path, would be `VENVS` itself)."""
    return f"{VENVS}/{folder_key(env)[:16]}"


def _venv_line(env: str) -> str:
    """The restore lines' `$v`: the environment of the folder they restore (`base.restore_line`, `each`)."""
    return f"v={shlex.quote(venv(env))}"


UV_ENV = "export UV_PYTHON_DOWNLOADS=never UV_NO_PROGRESS=1"
# uv 0.11.28 rejects --locked with UV_FROZEN. Check the lock in our own syncs
# and keep the caller's setting for project commands (including uv run).
UV_LOCKED_SYNC = "/usr/bin/env -u UV_FROZEN uv sync --locked"
UV_RESTORE = (f'UV_PYTHON_DOWNLOADS=automatic UV_PROJECT_ENVIRONMENT="$v" {UV_LOCKED_SYNC}'
              " --all-packages --no-install-project")
UV_CAUSES = "^ *[×│├╰]|^ *Caused by"
PYTHON_LOCAL = ("pyproject.toml", "uv.lock", "poetry.lock")
# What a folder's pip environment is restored from: `$r`, the first of these it holds, then every other requirements file.
PIP_FILES = (
    'for r in requirements.txt pyproject.toml setup.py *requirements*.txt requirements/*.txt; do [ ! -f "$r" ] || break;'
    ' done; set -- -r "$r"; for x in *requirements*.txt requirements/*.txt; do [ -f "$x" ] && [ "$x" != "$r" ]'
    ' && set -- "$@" -r "$x"; done'
)


# Poetry installs no Python: on a project that admits none of those on the path it stops and names `env use`
# (measured on Gaphor, `>=3.13,<3.16` on the image's 3.12: `benchmarks/gui-python/README.md`). Where uv finds none
# there for the folder's request (`uv python find --no-managed-python`: a version file, else `requires-python`, as
# `uv sync` reads them), Poetry is given the one uv finds among its own, or downloads as it does for pip's environment
# above (`uv venv`, the command of uv 0.11 that follows the project's request when it downloads; `uv python install`
# without a version installs the latest). The test reads the path alone, so Poetry is told of a Python uv holds
# among its own too: whether Poetry would find that one by itself is not measured.
# shortcut: `tool.poetry.dependencies.python` alone is no request uv reads, so such a project keeps Poetry's stop;
# upgrade when a case has it.
POETRY_PYTHON = (
    "{ uv python find --no-managed-python > /dev/null 2>&1 || { { p=$(uv python find 2> /dev/null)"
    ' || { UV_NO_PROGRESS=1 UV_PYTHON_DOWNLOADS=automatic uv venv -q "$(mktemp -d)" && p=$(uv python find); }; }'
    ' && poetry env use "$p"; }; } && '
)


ALONE = "DAODAN-ALONE"  # led by it, the line of a restore's log that says which requirements files are left out


def _pip_restore(make: str) -> str:
    return (
        f'{PIP_FILES}; {make} "$v"'
        ' && { uv pip install -q --python "$v" "$@" || { [ $# -gt 2 ]'
        f' && uv pip install -q --python "$v" -r "$r" && echo "{ALONE} $r is installed alone, these did not install'
        ' together: $*"; }; }'
    )


PROJECT_MANAGERS = frozenset({"uv", "poetry"})
RESTORES = {
    "uv": {
        "marks": PYTHON,
        "family": "python",
        "locks": ("uv.lock",),
        "needs": ["uv"],
        "before": UV_ENV,
        "error": f"^error|needs to be updated|No solution|{UV_CAUSES}",
        "hosts": ("releases.astral.sh",),
        "each": _venv_line,
        "line": UV_RESTORE,
        "without": f"{UV_RESTORE} $(sed 's/ .*//; s/^/--no-install-package /' {WITHOUT})",
    },
    "poetry": {
        "marks": PYTHON,
        "family": "python",
        "locks": ("poetry.lock",),
        "needs": ["poetry"],
        "error": "poetry.lock|Error|error",
        "hosts": (),
        "line": "poetry install --no-root --no-interaction",
        "project_line": POETRY_PYTHON + "poetry install --no-root --no-interaction",
    },
    "pip": {
        "marks": PYTHON,
        "family": "python",
        "alone": ("requirements.txt",),
        "needs": ["uv"],
        "before": UV_ENV,
        "error": f"^error|No solution|not found|{UV_CAUSES}",
        "hosts": (),
        "each": _venv_line,
        "line": _pip_restore("uv venv -q --python python3"),
        "project_line": _pip_restore("UV_PYTHON_DOWNLOADS=automatic uv venv -q --seed"),
        "partial": ALONE,
        "without": f'{PIP_FILES}; uv pip install -q --python "$v" "$@" --overrides {WITHOUT}',
    },
}


PYTHON_TASK_RUNNERS = ("poe", "poethepoet", "hatch", "pdm", "pipenv", "taskipy")
PYTHON_PROGRAMS = (
    "python", "python3", "pip3", "django-admin", *PYTHON_TASK_RUNNERS,
    *(runner for runner in PYTHON_RUNNERS if runner != "tox" and " " not in runner),
)
# The newest final CPython of uv's list on stdin (`uv python list --output-format json`, `PrintData` in uv's
# `crates/uv/src/commands/python/list.rs`), which uv has already filtered by the specifier; none is said as
# `DAODAN-MISSING` with its cause. uv lists pre-releases with every request, so a final release is one whose
# version is its own major, minor and patch.
NEWEST = (
    "import json, subprocess, sys\n"
    "said, spec, *others = sys.argv[1:]\n"
    "listed = json.loads(sys.stdin.read() or '[]')\n"
    "for other in others:\n"
    f"    listed.extend(json.loads(subprocess.check_output(['{T}/bin/uv', 'python', 'list', '--only-downloads', "
    "'--all-versions', '--output-format', 'json', '--no-config', '--offline', other])))\n"
    "final = [d['version_parts'] for d in listed if d['implementation'] == 'cpython'"
    " and d['variant'] == 'default' and d['version'] == '{major}.{minor}.{patch}'.format(**d['version_parts'])]\n"
    "best = max(final, key=lambda p: (p['major'], p['minor'], p['patch']), default=None)\n"
    "if best is None:\n"
    f"    sys.exit('DAODAN-MISSING ' + said + ' uv {UV_VERSION} lists no CPython release for the request '"
    " + spec)\n"
    "print('{major}.{minor}.{patch}'.format(**best))\n"
)


def newest(_tool: str, ranges: list[str], said: str, mise: str, *, named=None) -> tuple[list, str]:
    """`(files, command)`: the command prints the newest CPython release that every PEP 440 specifier of `ranges`
    admits, judged by the pinned uv over the download list built into it (`uv python list`; no network)."""
    # uv accepts PEP 440 intersections. Expand Poetry unions before crossing into Kiri.
    specs = [""]
    for request in ranges:
        try:
            options = versions.python_specs(request, tool=True)
        except (ValueError, TypeError, OverflowError):
            options = (request,)  # let uv report a syntax it alone understands
        if len(specs) * len(options) > 32:
            return [], f"echo {shlex.quote('DAODAN-MISSING ' + said + ' too many version alternatives')} >&2; false"
        specs = [",".join(filter(None, (spec, option))) for spec in specs for option in options]
    specs = [spec or ">=0" for spec in specs]
    resolve = f'channel=$({mise} latest {shlex.quote(f"python@{named}")}) && ' if named else ""
    requests = [shlex.quote(spec) + (',=="$channel"' if named else "") for spec in specs]
    return [UV], (f"{{ {UNPACK_UV}; }} >&2 && {resolve}{T}/bin/uv python list --only-downloads --all-versions"
                  f" --output-format json --no-config --offline {requests[0]}"
                  f" | python3 -I -c {shlex.quote(NEWEST)} {shlex.quote(said)} {' '.join(requests)}")


def _direct(one: dict) -> bool:
    return one.get("family") == "python" or any(invocations(one, name) for name in (*RESTORES, *PYTHON_PROGRAMS))


def _playwright_verify(one: dict) -> bool:
    return not one.get("image") and any(run.get("runner") == "playwright" for run in one.get("verify") or ())


def used(one: dict) -> bool:
    return _direct(one) or _playwright_verify(one)


def _taskipy_owns_task(root: str, record: dict) -> bool:
    """Whether `task <name>` in `root` targets Taskipy rather than Go Task (`Taskfile.*`)."""
    from daodan.core import ecosystems
    from daodan.core.premap import command_nodes

    norm = posixpath.normpath(root or ".")
    taskfile_dirs: list[str] = []
    taskipy_dirs: list[str] = []
    for item in record.get("command_files") or ():
        path = str(item.get("path") or "")
        base = posixpath.basename(path)
        folder = posixpath.dirname(path) or "."
        if not inside(norm, folder):
            continue
        if base in command_nodes.TASKFILES:
            taskfile_dirs.append(folder)
        elif base == "pyproject.toml" and any(
            (node.get("call") or ("",))[0] == "task" for node in item.get("nodes") or ()
        ):
            taskipy_dirs.append(folder)
    for pkg in record.get("packages") or ():
        if (
            ecosystems.canonical(str(pkg.get("ecosystem") or "")) == "pypi"
            and canonicalize_name(str(pkg.get("name") or "")) == "taskipy"
        ):
            decl_file = str(pkg.get("declared_in") or "").split("#", 1)[0]
            folder = posixpath.dirname(decl_file) or "."
            if inside(norm, folder):
                taskipy_dirs.append(folder)
    if not taskipy_dirs:
        return False
    nearest_taskipy = max(taskipy_dirs, key=lambda d: (-1 if d == "." else len(d)))
    nearest_taskfile = max(taskfile_dirs, key=lambda d: (-1 if d == "." else len(d)), default=None)
    if nearest_taskfile is not None:
        tf_depth = -1 if nearest_taskfile == "." else len(nearest_taskfile)
        tp_depth = -1 if nearest_taskipy == "." else len(nearest_taskipy)
        if tf_depth >= tp_depth:
            return False
    return True


def family(entry: dict, record: dict) -> str | None:
    from daodan.core.premap import command_nodes

    runner = entry["runner"]
    if runner in (*RESTORES, "python", "python3", *PYTHON_TASK_RUNNERS):
        return "python"
    if runner == "task":
        declared = str(entry.get("declared_in") or "").split(":", 1)[0].split("#", 1)[0]
        base = posixpath.basename(declared)
        if base == "pyproject.toml":
            return "python"
        if base in command_nodes.TASKFILES:
            return None
        if _taskipy_owns_task(entry.get("root") or ".", record):
            return "python"
    return None


NON_PYTHON_RUNNERS = frozenset({
    "composer", "php", "symfony", "bundle", "bundler", "puma", "rails", "ruby", "rake",
    "java", "mvn", "mvnw", "gradle", "gradlew", "dotnet", "cargo", "go",
})


def fallback_family(entry: dict, record: dict) -> str | None:
    """Classify an arbitrary script command inside a `python-project` folder as Python."""
    from daodan.core import premap

    if entry.get("runner") in NON_PYTHON_RUNNERS:
        return None
    norm = posixpath.normpath(entry.get("root") or ".")
    held = {posixpath.normpath(root or ".") for root in premap.roots(record, ("python-project",))}
    return "python" if any(inside(norm, root) for root in held) else None


def python_locks(files, exists) -> list[str]:
    """Checkout lockfiles sitting beside Python manifests in `files` when `files` comes from the lockless snapshot."""
    locks = {
        posixpath.join(posixpath.dirname(rel), lock)
        for rel in files
        if posixpath.basename(rel) in PYTHON
        for manager in RESTORES.values()
        for lock in manager.get("locks", ())
    }
    return sorted(lock for lock in locks - set(files) if exists(lock))


def python_environments(files) -> dict[str, str]:
    """`{folder: manager}` of the Python virtual environments restored across `files`."""
    return {
        env_folder: manager
        for manager, folders in restores_for(RESTORES, requirements_only(files)).items()
        for env_folder in folders
    }


def requirements_only(files) -> list[str]:
    """`files`; where no folder of theirs has a mark (`PYTHON`), each that a requirements file of another name speaks
    for (`requirements-dev.txt`, `requirements/base.txt`: `python_manifests.requirements_home`) has one too.
    shortcut: a project with one marked folder keeps today's environments; read each folder apart when a case has both."""
    files = list(files)
    if any(posixpath.basename(rel) in PYTHON for rel in files):
        return files
    homes = {requirements_home(rel) for rel in files if rel.endswith(".txt") and is_requirements(rel)}
    return [*files, *(posixpath.normpath(f"{home}/requirements.txt") for home in sorted(homes))]


def python_environment(held, target_folder: str) -> str | None:
    """Nearest restored Python environment folder in `held` at or above `target_folder`, else None."""
    above = [env for env in held if inside(target_folder, env)]
    return max(above, key=lambda env: (env != ".", len(env))) if above else None


def python_interpreter(env: str, manager: str, workdir: str) -> str:
    """Shell expression resolving the Python interpreter binary of `env` restored by `manager`."""
    if manager == "poetry":
        return f'"$(cd {shlex.quote(posixpath.join(workdir, env))} && poetry env info -e)"'
    return shlex.quote(f"{venv(env)}/bin/python")


TOX_ONLY = re.compile(r"\{|^[!\w,.-]+:\s")  # a tox substitution, or a factor's condition: Daodan evaluates neither


def suite_installs(env: str | None, manager: str | None, deps: dict, python: str) -> list[tuple[str, str]]:
    """`(folder, command)` of what installs a run's `deps` in its environment. In a folder uv restores, its
    groups and extras are uv sync's, from the lock and the workspace; the rest is `uv pip install`'s, from the
    folder of the file that declares them, where its relative paths start: an option line split as a shell would,
    a requirement as written, the extras with the project, the groups by name. A line `TOX_ONLY` stays out."""
    found = []
    named = [word for key, flag in (("groups", "--group"), ("extras", "--extra")) for name in deps.get(key, ())
             for word in (flag, name)]
    if manager == "uv" and env is not None and named:
        environment = shlex.quote(venv(env))
        found.append((env, f"UV_PROJECT_ENVIRONMENT={environment} {UV_LOCKED_SYNC} -q --inexact --all-packages"
                           f" --no-install-project {shlex.join(named)}"))
        deps = {"declared_in": deps["declared_in"], "requirements": deps.get("requirements", ())}
    words = [word for line in deps.get("requirements", ()) if not TOX_ONLY.search(line)
             for word in (shlex.split(line) if line.startswith("-") else [line])]
    words += ["-e", f".[{','.join(deps['extras'])}]"] if deps.get("extras") else []
    words += [word for group in deps.get("groups", ()) for word in ("--group", group)]
    if words:
        found.append((posixpath.dirname(deps["declared_in"].split("#", 1)[0]) or ".",
                      f"uv pip install -q --python {python} {shlex.join(words)}"))
    return found


def activate(python: str, directory: str) -> str:
    """Activate the restored interpreter in one process scope. Both arguments are shell words."""
    return (f'_daodan_py={python}\n'
            'export VIRTUAL_ENV="${_daodan_py%/bin/*}"\n'
            'export PATH="$VIRTUAL_ENV/bin:$PATH"\n'
            'export UV_PROJECT_ENVIRONMENT="$VIRTUAL_ENV"\n'
            f'if [ -f {directory}/uv.lock ]; then export UV_FROZEN=1; fi\n')


def pip_prefix(words):
    return next((p for p in PIP if tuple(words[:len(p)]) == p), None)


def _locked_uv(words) -> bool:
    if len(words) < 2 or posixpath.basename(str(words[0])) != "uv":
        return False
    end = words.index("--", 1) if "--" in words[1:] else len(words)
    return "--locked" in words[1:end]


def command_argv(entry: dict) -> list[str] | None:
    """Clear `UV_FROZEN` for explicit `uv ... --locked` invocations (`uv` 0.11.28 rejects both together)."""
    argv = entry.get("argv") or ()
    if _locked_uv(argv):
        return ["/usr/bin/env", "-u", "UV_FROZEN", *argv]
    return None


def _installers(script):
    """Direct pip and uv invocations. Only pip needs its program name rewritten."""
    from daodan.core.premap import shell
    for group in shell.direct_commands(script):
        for node, words in group:
            prefix = pip_prefix(words)
            if prefix or words[:3] == ["uv", "pip", "install"] or words[:2] == ["uv", "sync"]:
                yield node, prefix


def install_steps(steps, interpreters: dict[str, str]) -> list[dict]:
    """Target the interpreter chosen by the restore. Keep the arguments and shell control flow of linked CI steps."""
    from daodan.core.premap import shell

    norm_interpreters = {posixpath.normpath(key or "."): value for key, value in interpreters.items()}
    unique = set(norm_interpreters.values())
    fallback = next(iter(unique)) if len(unique) == 1 else None

    def bind(step):
        script = step.get("run")
        root = posixpath.normpath(step.get("cwd") or ".")
        if not script:
            return step
        commands = list(_installers(script))
        python = norm_interpreters.get(root, fallback if commands else None)
        if not python:
            return step
        edits: list[tuple[int, int, bytes]] = []
        for node, prefix in commands:
            if prefix:
                # Replace through the 'install' argument only. Preserve quotes, expansions and continuations.
                end = node.children_by_field_name("argument")[len(prefix) - 2].end_byte
                edits.append((node.start_byte, end, b"uv pip install"))
        for group in shell.direct_commands(script):
            for node, words in group:
                if _locked_uv(words):
                    edits.append((node.start_byte, node.start_byte, b"/usr/bin/env -u UV_FROZEN "))
        text = script.encode()
        for start, end, replacement in sorted(edits, key=lambda item: item[0], reverse=True):
            text = text[:start] + replacement + text[end:]
        return {**step, "run": activate(python, folder(root)) + text.decode()}

    return [bind(step) for step in steps]


def packaged(project: Path, rel_folder: str) -> bool:
    """Whether `rel_folder` declares a PEP 518 `[build-system]` or `setup.py`."""
    from daodan.core import confinement, source_files

    project_root = Path(project).resolve()
    try:
        setup_py = confinement.safe_subpath(project_root, posixpath.join(rel_folder, "setup.py"))
        if setup_py.is_file():
            return True
    except confinement.ConfinementError:
        pass
    try:
        pyproject = confinement.safe_subpath(project_root, posixpath.join(rel_folder, "pyproject.toml"))
        loaded = confinement.read_source(project_root, pyproject, source_files.MAX_PARSE_BYTES)
        if loaded is None:
            return False
        return "build-system" in tomllib.loads(loaded[1].decode("utf-8"))
    except (OSError, ValueError, confinement.ConfinementError):
        return False


def source_builds(packages) -> list[dict]:
    """`{name, declared_in}` of the declared packages among `packages` (the pre-map's, their names as written) whose
    source build asks system packages (`SOURCE_BUILDS`), by PyPI's normalized name: what `plan` reads as
    `planned["source_builds"]`."""
    return [{"name": name, "declared_in": one["declared_in"]} for one in packages or ()
            if one.get("ecosystem") == "pypi" and one.get("declared_in")
            and (name := canonicalize_name(str(one.get("name") or ""))) in SOURCE_BUILDS]


# A call `gi.require_version(<string>, <string>)`: PyGObject's «Ensures the namespace gets loaded with the given
# version» (https://pygobject.gnome.org/guide/api/api.html). Evaluated: PyGObject resolves a namespace only when the
# line runs, and no tool of PyGObject or of GObject Introspection was found that lists the namespaces a program
# asks, so the calls are read from the syntax tree. The bare name counts too (`from gi import require_version`); it
# is not resolved, so a project's own function of that name counts as well (gtimelog's wraps PyGObject's), and a
# name that is no typelib ends as a line of the log.
# shortcut: two plain strings alone, not `require_versions` or a call through another name; read them when a case
# has one.
REQUIRE_VERSION = "require_version"
TYPELIB_PART = re.compile(r"[A-Za-z0-9_.-]+")  # GI namespace / version identifier (no whitespace or newlines)


def typelibs(project: Path, files) -> list[str]:
    """The typelib files the Python sources among `files` ask of GObject Introspection, by name:
    `gi.require_version("Gtk", "3.0")` is `Gtk-3.0.typelib` (`libraries.TYPELIBS`). A file that cannot be read or
    parsed asks none here: the start then names the typelib it lacks."""
    from daodan.core import confinement, source_files
    from daodan.core.languages._treesitter import get_parser, nodes_of_types

    root = Path(project).resolve()
    asked: set[str] = set()
    for rel in files:
        if not rel.endswith(".py"):
            continue
        try:
            path = confinement.safe_subpath(root, rel)
            read = confinement.read_source(root, path, source_files.MAX_PARSE_BYTES)
        except (OSError, confinement.ConfinementError):
            continue
        if read is None:
            continue
        source = read[1]
        if REQUIRE_VERSION.encode() not in source or (pair := get_parser("python")) is None:
            continue
        for call in nodes_of_types("python", pair[0].parse(source).root_node, ["call"]):
            function, arguments = call.child_by_field_name("function"), call.child_by_field_name("arguments")
            if function is None or arguments is None:
                continue
            named = function
            if function.type == "attribute":  # gi.require_version
                owner, named = function.child_by_field_name("object"), function.child_by_field_name("attribute")
                if owner is None or owner.type != "identifier" or owner.text != b"gi":
                    continue
            if named is None or named.type != "identifier" or named.text != REQUIRE_VERSION.encode():
                continue
            texts = []
            for one in arguments.named_children[:2]:
                if [child.type for child in one.children] != ["string_start", "string_content", "string_end"]:
                    continue
                prefix = (one.children[0].text or b"").decode("ascii", "ignore").lower().rstrip("'\"")
                if "b" in prefix:  # bytes literals are not GI namespace/version strings
                    continue
                value = one.children[1].text.decode("utf-8", "replace")
                if TYPELIB_PART.fullmatch(value):
                    texts.append(value)
            if len(texts) == 2:
                asked.add(f"{texts[0]}-{texts[1]}.typelib")
    return sorted(asked)


def python_vcs(files, read) -> dict:
    """`{names, hosts}` of VCS requirements declared in Python manifests among `files`."""
    from urllib.parse import urlsplit
    from daodan.core.premap.requirements import vcs_requirements

    names, hosts = set(), set()
    for rel in files:
        base = posixpath.basename(rel)
        if base not in ("pyproject.toml", "setup.cfg", "setup.py") and not (
            base.endswith((".txt", ".in")) and "requirements" in rel
        ):
            continue
        for name, url in vcs_requirements(rel, read(rel) or ""):
            names.add(name)
            try:
                hosts.add(urlsplit(url).hostname or "")
            except ValueError:
                continue
    return {"names": sorted(names - {""}), "hosts": sorted(hosts - {""})}


def local_entries(rel: str, text: str) -> list[tuple[str, str, str]]:
    """`(entry, base_folder, path)` tuples of local filesystem dependencies in a Python manifest or lockfile."""
    from daodan.core.premap.requirements import local_requirements

    name, base_folder = posixpath.basename(rel), folder_of(rel)
    if name not in ("uv.lock", "poetry.lock"):
        return [(entry, base_folder, path) for entry, path in local_requirements(rel, text)]
    try:
        data = tomllib.loads(text)
    except tomllib.TOMLDecodeError:
        return []
    found = []
    for package in data.get("package") or [] if isinstance(data.get("package"), list) else []:
        source = package.get("source") if isinstance(package, dict) else None
        if not isinstance(source, dict):
            continue
        if name == "uv.lock":
            found += [
                (f"{package.get('name')}: {key} = {source[key]}", base_folder, source[key])
                for key in ("directory", "editable", "path")
                if isinstance(source.get(key), str)
            ]
        elif source.get("type") in ("directory", "file") and isinstance(source.get("url"), str):
            found.append((f"{package.get('name')}: {source['type']} = {source['url']}", base_folder, source["url"]))
    return found


def is_local_manifest(rel: str) -> bool:
    base = posixpath.basename(rel)
    return base in PYTHON_LOCAL or (base.endswith((".txt", ".in")) and "requirements" in rel)


def local_dependencies(files, read) -> list[dict]:
    return local_refusals(files, read, is_local_manifest, local_entries)


def without(names: list[str]) -> str:
    """Shell line writing `WITHOUT` with impossible platform markers for VCS packages in `names`."""
    return f"printf '%s ; sys_platform == \"never\"\\n' {' '.join(sq(name) for name in names)} > {WITHOUT}"


def _default_restore(manager: str, folders: list[str], unlocked: bool = False, *, scoped: bool = False,
                     project_python: bool = False) -> str:
    return restore_line(RESTORES, manager, folders, unlocked, scoped=scoped, project_python=project_python)


def plan(
    project: Path,
    planned: dict,
    *,
    mised: set[str] | frozenset[str] = frozenset(),
    restore_fn: Callable[..., str] | None = None,
) -> PreparationPlan:
    """Plan Python virtual environments, dependency restores, editable installs, `PATH` prefixes, and checks. A start
    that names extras of its project (`extras`, `script_discovery.launchers`: the one that installs the toolkit it
    shows) gets them, with their dependencies (`uv pip install -e 'folder[extra]'`). An environment whose manifests
    declare a distribution of `SOURCE_BUILDS` (`planned["source_builds"]`) gets that distribution's system packages
    before the restores, from APT as root (`setup`, `keep_root`); one that declares PyGObject also gets the package
    of each typelib its sources ask (`typelibs`, the table of `libraries`)."""
    py_apps = [one for one in planned.get("apps") or () if used(one)]
    if not py_apps:
        return {}
    files = perimeter_files(project)
    held = python_environments(files)
    resolved: list[tuple[dict, str, str | None, bool]] = []
    required: set[tuple[str, str]] = set()
    marked = any(posixpath.basename(rel) in PYTHON for rel in files)
    for one in py_apps:
        root = posixpath.normpath(one.get("root") or ".")
        direct = _direct(one)
        env = python_environment(held, root)
        if not direct:
            if env is None and len(held) == 1:
                env = next(iter(held))
            if env is not None:
                resolved.append((one, env, held[env], False))
            continue
        installs_itself = any((step.get("cwd") or ".") == root and next(_installers(step["run"]), None)
                              for step in (planned.get("beside") or {}).get("steps", ()) if step.get("run"))
        if env is None:
            # A script without a manifest still needs a private environment for selected pip installs.
            if installs_itself:
                resolved.append((one, root, None, True))
            continue
        resolved.append((one, env, held[env], True))
        # With requirements files of other names alone, the project's own step says which of them a suite needs.
        if "verify" in one and (marked or not installs_itself):
            required.add((held[env], env))
    if not resolved:
        return {}

    restores: dict[str, list[str]] = {}
    installs: list[str] = []
    test_setup: list[tuple[str, str | None, str, str]] = []
    checks_map: dict[str, str] = {}
    interpreters: dict[str, str] = {}
    module_setup: dict[str, str] = {}
    aux_roots = {posixpath.normpath(one.get("root") or ".") for one, _, _, direct in resolved if not direct}
    empty = set()
    extras: dict[str, set[str]] = {}
    target_log = restore_log()
    for one, env, manager, direct in resolved:
        raw_root = one["root"]
        norm_root = posixpath.normpath(raw_root or ".")
        python_bin = python_interpreter(env, manager or "pip", "/work")
        setup_cmd = activate(python_bin, folder(env))
        module_setup[raw_root] = setup_cmd
        if norm_root != raw_root:
            module_setup.setdefault(norm_root, setup_cmd)
        if direct:
            interpreters[raw_root] = python_bin
            if norm_root != raw_root:
                interpreters.setdefault(norm_root, python_bin)
            for check in one.get("verify") or ():
                if deps := check.get("deps"):
                    test_setup.extend((env, manager, cwd, cmd) for cwd, cmd in suite_installs(env, manager, deps, python_bin))
            if manager is None:
                empty.add(env)
                checks_map[raw_root] = f"test -x {python_bin}"
                if norm_root != raw_root:
                    checks_map.setdefault(norm_root, checks_map[raw_root])
                continue
            if "verify" in one:
                marker = failure_marker(manager, env)
                checks_map[raw_root] = f"test ! -f {marker} && test -x {python_bin}"
                if norm_root != raw_root:
                    checks_map.setdefault(norm_root, checks_map[raw_root])
            if one.get("extras") and packaged(project, env):
                extras.setdefault(env, set()).update(one["extras"])
        elif env not in aux_roots:
            interpreters.setdefault(env, python_bin)
        folders = restores.setdefault(manager, [])
        if env not in folders:
            folders.append(env)
    for manager, folders in restores.items():
        for env in folders:
            if env in extras or not packaged(project, env):
                continue
            python_bin = python_interpreter(env, manager, "/work")
            mark = f"touch {failure_marker(manager, env)}; " if (manager, env) in required else ""
            installs.append(
                f"uv pip install -q --python {python_bin} --no-deps -e {folder(env)}"
                f" > {target_log} 2>&1 || {{ {mark}printf 'DAODAN-RESTORE-FAILED uv %s\\n'"
                f" {shlex.quote(env)}; tail -n 30 {target_log}; echo DAODAN-RESTORE-END; }} >&2"
            )
    for env, names in sorted(extras.items()):
        manager = held[env]
        python_bin = python_interpreter(env, manager, "/work")
        wanted = shlex.quote(f"{posixpath.normpath(posixpath.join('/work', env))}[{','.join(sorted(names))}]")
        mark = f"touch {failure_marker(manager, env)}; " if (manager, env) in required else ""
        uv_env = "UV_PYTHON_DOWNLOADS=never UV_NO_PROGRESS=1 " if manager == "poetry" else ""
        overrides = f"$([ -s {WITHOUT} ] && printf '%s ' --overrides {WITHOUT})"
        installs.append(f"{uv_env}uv pip install -q --python {python_bin} -e {wanted} {overrides}"
                        f" > {target_log} 2>&1 || {{ {mark}printf 'DAODAN-RESTORE-FAILED uv %s\\n'"
                        f" {shlex.quote(env)}; tail -n 30 {target_log}; echo DAODAN-RESTORE-END; }} >&2")
    build_restore = restore_fn or _default_restore
    restore_lines: list[str] = []
    for manager, folders in restores.items():
        entries = [(env, (manager, env) in required) for env in folders]
        restore_lines.extend(restore_manager_folders(build_restore, manager, entries, project_python=True))
    # A project lock chooses its manager. For plain pip installs uv is Daodan's own helper.
    managers = sorted(restores.keys() & PROJECT_MANAGERS)
    needs = ["uv"] if "uv" not in mised and "uv" not in managers else []
    if empty:
        restore_lines.extend(f"uv venv -q --python python3 {shlex.quote(venv(env))}" for env in sorted(empty))
    seen_test_setup: dict[tuple[str, str], tuple[str, str | None]] = {}
    for env, manager, cwd, command in test_setup:
        seen_test_setup.setdefault((cwd, command), (env, manager))
    for (cwd, command), (env, manager) in seen_test_setup.items():
        mark = f"touch {failure_marker(manager, env)}; " if manager and (manager, env) in required else ""
        restore_lines.append(
            f"( cd {folder(cwd)} && {command} ) > {target_log} 2>&1 || {{"
            f" {mark}printf 'DAODAN-RESTORE-FAILED uv %s\\n' {shlex.quote(cwd)};"
            f" tail -n 30 {target_log}; echo DAODAN-RESTORE-END; }} >&2"
        )
    hosts = (
        *(RESTORES["uv"]["hosts"] if any("project_line" in RESTORES[manager] for manager in restores) else ()),
        *(host for manager in restores for host in RESTORES[manager]["hosts"]),
    )
    declaring: dict[str, set[str]] = {}  # the environments that declare each distribution of SOURCE_BUILDS
    for one in planned.get("source_builds") or ():
        for _, env, _, _ in resolved:
            if inside(folder_of(one["declared_in"].split("#", 1)[0]), env):
                declaring.setdefault(one["name"], set()).add(env)
    built = sorted(declaring)
    system: dict = {}
    if built:
        from . import libraries, system_packages  # system_packages imports this module
        names = list(dict.fromkeys(name for distribution in built for name in SOURCE_BUILDS[distribution]))
        asked = libraries.packages(typelibs(project, [
            rel for rel in files if any(inside(rel, env) for env in declaring.get("pygobject", ()))]))
        names += sorted({owners[0] for owners in asked.values() if len(owners) == 1} - set(names))
        unknown = sorted(name for name, owners in asked.items() if len(owners) != 1)
        system = {"keep_root": True, "setup": [
            *(f"echo {shlex.quote(f'DAODAN-LIBRARIES {name} is in no single package of the table')} >&2"
              for name in unknown),
            f"{{ export DEBIAN_FRONTEND=noninteractive && {system_packages.UPDATE} && {system_packages.checked_install(names)}"
            f" ; }} >&2 || echo 'DAODAN-MISSING {'+'.join(built)}@ubuntu the system packages of its source build did"
            " not install (prepare.log)' >&2"]}
        hosts = (*hosts, *system_packages.ARCHIVES)
    return {
        **system,
        "needs": needs,
        "project_tools": managers,
        "lines": [f"mkdir -p {VENVS}", *restore_lines, *installs],
        "hosts": hosts,
        "module_setup": module_setup,
        "checks": checks_map,
        "interpreters": interpreters,
    }


def checks(one: dict, own: dict | None = None) -> list[str]:
    """Verify that `one`'s Python virtual environment restored cleanly and holds an executable interpreter."""
    checks_map = (own or {}).get("checks") or {}
    check = checks_map.get(one["root"]) or checks_map.get(posixpath.normpath(one.get("root") or "."))
    return [check] if check else []


def version_lines(one: dict, number: int, own: dict) -> list[str]:
    """Emit `DAODAN-VERSION` probes for `python`, `pip`, and `uv` in `one`'s prepared virtual environment."""
    interpreters = own.get("interpreters") or {}
    python_bin = interpreters.get(one["root"]) or interpreters.get(posixpath.normpath(one.get("root") or "."))
    if not python_bin:
        return []
    return [
        f"""v=$({python_bin} -I -c 'import platform; print(platform.python_version())')"""
        f' && printf "DAODAN-VERSION {number} python %s\\n" "$v"',
        f"""v=$({python_bin} -I -c 'from importlib.metadata import version; print(version("pip"))' 2>/dev/null)"""
        f' && printf "DAODAN-VERSION {number} pip %s\\n" "$v"',
        """v=$(uv --version 2>/dev/null | awk '{print $2}')"""
        f' && [ -n "$v" ] && printf "DAODAN-VERSION {number} uv %s\\n" "$v" || true',
    ]
