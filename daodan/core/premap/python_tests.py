"""Source: how a Python project says its tests run, read from its files, never run.

pytest, where the project declares or configures it: a pytest configuration (`pytest.ini`, `.pytest.ini`,
`pytest.toml`, `.pytest.toml`, the `[tool.pytest]` table of `pyproject.toml`, `[pytest]` in `tox.ini`,
`[tool:pytest]` in `setup.cfg`), pytest or one of its plugins (`pytest-*`) among the dependencies a manifest
declares (`pyproject.toml`: the project's, its extras and groups, Poetry's, PDM's, uv's, Hatch's environments; a
requirements file), or a `conftest.py`. A configuration or a manifest gives the folder pytest runs in. A
`conftest.py` under no such folder gives the folder pytest is given (`args`), run from the nearest folder above
it with a Python manifest, else from the project's root: the outermost `conftest.py` only, one entry per folder
it runs from. A requirements file in a dot folder declares no suite, also when it names pytest: it holds what a tool
of the project needs, which can be a project in another language. It gives its packages to the pytest that something
else declares for the folder above the outermost dot folder, as pytest enters none (`norecursedirs`).

unittest, only where a file of the project writes the command: a `python -m unittest ...` line in `tox.ini` or in
a makefile, run in that file's folder with the arguments written (`{posargs}` dropped). A line with a variable or
a substitution states nothing, and so does a folder where pytest is declared: pytest runs unittest's tests too.

Each is a `tests` entry `{root, runner, declared_in, args}`. A project with neither states nothing: the dynamic
step's gap, never a guessed command.

pytest's separate dependencies come from a dependency group, an extra or a requirements file. Only the tox
model supplies a resolved environment's dependencies, extras and groups.
"""
from __future__ import annotations

import configparser
from pathlib import PurePosixPath

from daodan.core.analysis_services import FactContext, FactResult

from daodan.core import python_manifests, test_runners
from daodan.core.build_units import normalize_pypi_name, parse_error
from daodan.core.premap import command_nodes, make, poe, python_scripts, requirements, shell
from daodan.core.paths import inside, outermost

# v11: a requirements file in a dot folder declares no suite, and gives its packages to that of the folder above
NAME, VERSION, RANK = "python-tests", "daodan/premap/v11", "reader"
CONFIGS = ("pytest.ini", ".pytest.ini", "pytest.toml", ".pytest.toml")
MANIFESTS = ("pyproject.toml", "setup.cfg", "Pipfile", *python_scripts.HATCHFILES)
PROJECT_FILES = {"python": "pyproject.toml", "pytest": (*CONFIGS, "conftest.py"), "tox": "tox.ini",
                 "setuptools": ("setup.cfg", "setup.py"), "pip": python_manifests.REQUIREMENTS,
                 "hatch": python_scripts.HATCHFILES, "pipenv": python_scripts.PIPFILES,
                 "poethepoet": poe.POEFILES, "make": make.MAKEFILES}
LISTS = (("dependency-groups.", "groups"), ("project.optional-dependencies.", "extras"))  # installed by their name


def _folder(rel: str) -> str:
    return PurePosixPath(rel).parent.as_posix() if "/" in rel else "."


def _home(rel: str) -> tuple[str, bool]:
    """The folder whose tests a manifest speaks for, and whether the file is a requirements file that a dot folder keeps
    below it: then it is the folder above the outermost one."""
    if not requirements.is_requirements(rel):
        return _folder(rel), False
    folders = rel.split("/")[:-1]
    dot = next((depth for depth, name in enumerate(folders) if name.startswith(".")), None)
    return (python_manifests.requirements_home(rel), False) if dot is None else ("/".join(folders[:dot]) or ".", True)


def _is_pytest(name: str | None) -> bool:
    package = normalize_pypi_name(name or "")
    return package == "pytest" or package.startswith("pytest-")


def _named(data: dict) -> str | None:
    """The first list of a pyproject.toml that names pytest or a plugin."""
    for where, items in python_manifests.lists(data):
        if where == "build-system.requires" or not isinstance(items, list):
            continue
        if any(_is_pytest(req.name) for item in items if (req := python_manifests.requirement(item))):
            return where
    return next((where for where, table in python_manifests.poetry_tables(data) if any(map(_is_pytest, table))), None)


def _pyproject(inventory, rel: str, text: str):
    data = python_manifests.document(inventory, rel, text)
    configured = python_manifests.table(data.get("tool")).get("pytest")
    where = _named(data) or ""
    section = where
    if isinstance(configured, dict):
        section = "tool.pytest.ini_options" if "ini_options" in configured else "tool.pytest"
    listed = next(({"declared_in": f"{rel}#{where}", key: [where[len(prefix):]]} for prefix, key in LISTS
                   if where.startswith(prefix)), None)
    return (f"{rel}#{section}" if section else None), listed


def _section(text: str, name: str) -> bool:
    parser = configparser.ConfigParser(interpolation=None, strict=False)
    parser.read_string(text)
    return parser.has_section(name)


def _pytest(rel: str, text: str) -> str | None:
    """`declared_in` when the file declares pytest, None otherwise."""
    name = PurePosixPath(rel).name
    if name in CONFIGS:
        return rel
    if name in ("tox.ini", "setup.cfg"):
        section = "pytest" if name == "tox.ini" else "tool:pytest"
        return f"{rel}#{section}" if _section(text, section) else None
    if name == "Pipfile":
        import tomllib
        data = tomllib.loads(text)
        for section in ("dev-packages", "packages"):
            tbl = python_manifests.table(data.get(section))
            if any(_is_pytest(pkg) for pkg in tbl):
                return f"{rel}#{section}"
        return None
    if name in python_scripts.HATCHFILES:
        import tomllib
        data = tomllib.loads(text)
        for env_name, env in python_manifests.table(data.get("envs")).items():
            for key in ("dependencies", "extra-dependencies"):
                items = python_manifests.table(env).get(key)
                if isinstance(items, list) and any(
                    _is_pytest(req.name) for item in items if (req := python_manifests.requirement(item))
                ):
                    return f"{rel}#envs.{env_name}.{key}"
        return None
    if requirements.is_requirements(rel) and any(_is_pytest(req.name) for req in requirements.read(text).requirements):
        return rel
    return None


ENV_RUN_VALUED = {
    "uv": frozenset({
        "-p", "--python", "--group", "--only-group", "--no-group", "--extra", "--package",
        "--directory", "--project", "--env-file", "--no-install-package", "--with",
        "--with-editable", "--with-requirements", "--index", "--default-index", "-i",
        "--index-url", "--extra-index-url", "-f", "--find-links", "-c", "--constraint",
        "--override", "--build-constraint",
    }),
    "poetry": frozenset({"-C", "--directory", "-P", "--project"}),
    "pdm": frozenset({"-p", "--project", "-c", "--config", "--venv", "-k", "--skip"}),
    "pipenv": frozenset({"--python", "--pypi-mirror"}),
    "hatch": frozenset({"-e", "--env", "-p", "--project", "--data-dir", "--cache-dir", "--config"}),
}
# Coverage.py's official `coverage run` options taking a separate argument (`coverage/cmdline.py`, `CMDS["run"]`).
COVERAGE_RUN_VALUED = frozenset({
    "--concurrency", "--context", "--data-file", "--debug", "--include",
    "--omit", "--rcfile", "--save-signal", "--source",
})
PYTHON_BOOL_FLAGS = frozenset({
    "-b", "-bb", "-B", "-d", "-E", "-i", "-I", "-O", "-OO", "-P", "-q", "-s", "-S", "-u", "-v", "-x",
})


def _is_python_program(program: str) -> bool:
    version = program.removeprefix("python")
    return program == "python" or (program.startswith("python") and all(v.isdigit() for v in version.split(".")))


def _unwrap_env_run(words: list[str]) -> list[str]:
    """Strip an environment manager's `[global_opts] run [run_opts]` prefix (`uv`, `poetry`, `pdm`, `pipenv`, `hatch`)."""
    if len(words) < 2:
        return words
    program = PurePosixPath(words[0]).name
    valued = ENV_RUN_VALUED.get(program)
    if valued is None:
        return words
    i = 1
    while i < len(words) and words[i].startswith("-"):
        tok = words[i]
        if program == "pdm" and tok in ("-g", "--global"):
            return words
        if "=" in tok:
            i += 1
        elif tok in valued:
            if i + 1 >= len(words):
                return words
            i += 2
        else:
            i += 1
    if i >= len(words) or words[i] != "run":
        return words
    i += 1
    while i < len(words):
        tok = words[i]
        if tok == "--":
            return words[i + 1:]
        if program == "pdm" and tok in ("-g", "--global"):
            return words
        if program == "hatch" and tok.startswith("+") and "=" in tok:
            i += 1
            continue
        if not tok.startswith("-"):
            break
        if "=" in tok:
            i += 1
        elif tok in valued:
            if i + 1 >= len(words):
                return words
            i += 2
        else:
            i += 1
    return words[i:]


def _django_script(words: list[str]) -> tuple[str | None, list[str]]:
    if len(words) >= 2 and PurePosixPath(words[0]).name == "manage.py" and words[1] == "test":
        return test_runners.DJANGO_RUNNER, words[2:]
    return None, []


def _coverage_target(words: list[str]) -> tuple[bool, list[str]]:
    """Split `coverage run [options] (-m <module> ... | <script> ...)` into `(as_module, rest)`."""
    i, as_module = 0, False
    while i < len(words) and words[i].startswith("-"):
        word = words[i]
        if word == "--":
            i += 1
            break
        if word in ("-m", "--module"):
            as_module = True
            i += 1
        elif "=" in word:
            i += 1
        elif word in COVERAGE_RUN_VALUED:
            i += 2
        else:
            i += 1
    return as_module, words[i:]


def _coverage_runner(words: list[str]) -> tuple[str | None, list[str]]:
    """Recognize the target of `coverage run [options] (-m <module> | <path/>manage.py test)`."""
    as_module, rest = _coverage_target(words)
    if not rest:
        return None, []
    if as_module:
        if rest[0] in ("pytest", "unittest"):
            return rest[0], rest[1:]
        if rest[:2] == ["django", "test"]:
            return test_runners.DJANGO_RUNNER, rest[2:]
        return None, []
    return _django_script(rest)


def unwrap_coverage_django(words: list[str]) -> list[str] | None:
    """Strip an outer env-runner and `coverage run [options]` around a Django test invocation, returning the
    interpreter arguments (`['manage.py', 'test', ...]` or `['-m', 'django', 'test', ...]`), or None."""
    words = _unwrap_env_run(list(words))
    if not words:
        return None
    program = PurePosixPath(words[0]).name
    cov_args: list[str] | None = None
    if program == "coverage" and words[1:2] == ["run"]:
        cov_args = words[2:]
    elif _is_python_program(program):
        i = 1
        while i < len(words) and words[i].startswith("-"):
            word = words[i]
            if word == "-m":
                if words[i + 1:i + 3] == ["coverage", "run"]:
                    cov_args = words[i + 3:]
                break
            if word in ("-W", "-X", "--check-hash-based-pycs"):
                i += 2
            elif word.startswith(("-W", "-X", "--check-hash-based-pycs=")) or word in PYTHON_BOOL_FLAGS:
                i += 1
            else:
                break
    if cov_args is None:
        return None
    as_module, rest = _coverage_target(cov_args)
    if as_module:
        return ["-m", "django", "test", *rest[2:]] if rest[:2] == ["django", "test"] else None
    return list(rest) if _django_script(rest)[0] == test_runners.DJANGO_RUNNER else None


def runner(words: list[str]) -> tuple[str | None, list[str]]:
    """Recognize only a command's executable and module arguments, never words inside other arguments."""
    words = _unwrap_env_run(words)
    if not words:
        return None, []
    program = PurePosixPath(words[0]).name
    if program in ("py.test", "pytest"):
        return "pytest", words[1:]
    if program == "django-admin" and words[1:2] == ["test"]:
        return test_runners.DJANGO_RUNNER, words[2:]
    if program == "manage.py" and words[1:2] == ["test"]:
        return test_runners.DJANGO_RUNNER, words[2:]
    if _is_python_program(program):
        i = 1
        while i < len(words) and words[i].startswith("-"):
            word = words[i]
            if word in ("-c", "-", "-V", "--version", "-h", "--help"):
                return None, []
            if word == "-m":
                rest = words[i + 1:]
                if rest[:1] in (["unittest"], ["pytest"]):
                    return rest[0], rest[1:]
                if rest[:2] == ["django", "test"]:
                    return test_runners.DJANGO_RUNNER, rest[2:]
                if rest[:2] == ["coverage", "run"]:
                    return _coverage_runner(rest[2:])
                return None, []
            if word == "--":
                i += 1
                break
            if word in ("-W", "-X", "--check-hash-based-pycs"):
                i += 2
            elif word.startswith(("-W", "-X", "--check-hash-based-pycs=")) or word in PYTHON_BOOL_FLAGS:
                i += 1
            else:
                return None, []
        return _django_script(words[i:])
    if program == "coverage" and words[1:2] == ["run"]:
        return _coverage_runner(words[2:])
    return None, []


def tox_commands(text: str):
    """tox uses argument vectors. A quoted command inside an argument stays a single argument."""
    for line in text.splitlines():
        if line.strip():
            yield shell.argv(line)


def _commands(rel: str, text: str):
    base = PurePosixPath(rel).name
    if base == "tox.ini":
        parser = configparser.ConfigParser(interpolation=None, strict=False, inline_comment_prefixes=("#",))
        parser.read_string(text)
        for section in parser.sections():
            if section == "testenv" or section.startswith("testenv:"):
                yield from tox_commands(parser.get(section, "commands", fallback=""))
        return
    if base in ("pyproject.toml", *poe.POEFILES, *python_scripts.HATCHFILES, *python_scripts.PIPFILES):
        raw_cmds: list[str] = []
        if base == "pyproject.toml" or base in poe.POEFILES:
            tasks, _, _ = poe.parse_config(rel, text)
            raw_cmds.extend(
                payload
                for task in tasks.values()
                for kind, payload, *_ in task["actions"]
                if kind == "cmd" and isinstance(payload, str)
            )
        if base in ("pyproject.toml", *python_scripts.HATCHFILES, *python_scripts.PIPFILES):
            raw_cmds.extend(python_scripts.declared_shell_commands(rel, text))
        for payload in raw_cmds:
            commands = shell.written(payload)
            if commands is None:
                raise ValueError("Install the bash grammar to read Python task commands.")
            for _, words, _, whole in commands:
                if whole:
                    yield words
        return
    recipes = {}
    _, _, errors = command_nodes._make(rel, text, "npm", recipes=recipes)
    for number, line in recipes.items():
        commands = shell.written(line)
        if commands is None:
            raise ValueError("Install the bash grammar to read make recipes.")
        for _, words, _, whole in commands:
            if whole:
                yield words
            else:
                errors.append(f"Invalid shell command at line {number}")
    if errors:
        raise ValueError(f"{errors[0]}. Check the makefile or run its build model.")


class _UnexpandedUnittestError(ValueError):
    """A unittest command line uses shell variables or unexpanded placeholders."""


def _unittest(rel: str, text: str) -> list[str] | None:
    """The arguments of the first literal Python unittest command in a recipe or a tox command setting."""
    saw_unexpanded = False
    for words in _commands(rel, text):
        unwrapped = _unwrap_env_run(words)
        name, args = runner(unwrapped)
        if name != "unittest" or unwrapped[1:3] != ["-m", "unittest"]:
            continue
        if PurePosixPath(rel).name == "tox.ini":
            args = [word for word in args if word != "{posargs}"]
        if any(any(c in word for c in "$`{}") for word in [unwrapped[0], *args]):
            saw_unexpanded = True
            continue
        return args
    if saw_unexpanded:
        raise _UnexpandedUnittestError(
            "The unittest command needs expansion. Supply literal arguments or run its build model."
        )
    return None


def run(context: FactContext) -> FactResult | None:
    inventory = context.inventory
    found: dict[tuple[str, str], dict] = {}
    conftests, manifests = [], set()
    gaps = []
    listed: dict[str, dict] = {}  # folder -> the first list that names pytest
    # a list beside the tests before one a dot folder keeps for them, a compiled list before its source
    for rel in sorted(inventory.files, key=lambda rel: ("/." in f"/{rel.rpartition('/')[0]}", rel.endswith(".in"))):
        name = PurePosixPath(rel).name
        root, kept = _home(rel)
        if (name in MANIFESTS or requirements.is_requirements(rel)) and not kept:
            manifests.add(root)
        if name == "conftest.py":
            conftests.append(_folder(rel))
            continue
        wanted = (name in CONFIGS or name in MANIFESTS or name in ("tox.ini", "setup.py") or name in make.MAKEFILES
                  or name in poe.POEFILES or name in python_scripts.HATCHFILES or requirements.is_requirements(rel))
        if not wanted:
            continue
        try:
            text = inventory.text(rel)
            if name == "setup.py":
                if python_manifests.document(inventory, rel, text) is not None:
                    manifests.add(_folder(rel))
                continue
            if name == "pyproject.toml":
                declared, named = _pyproject(inventory, rel, text)
            else:
                declared = _pytest(rel, text)
                named = ({"declared_in": rel, "requirements": [f"-r {name}"]}
                         if declared and requirements.is_requirements(rel) else None)
        except (ValueError, configparser.Error) as error:
            gaps.append({"kind": "manifest_unreadable", "path": rel, "cause": type(error).__name__,
                         "detail": parse_error(error), "remedy": "Check the test configuration syntax."})
            continue
        args = None
        if (name in ("tox.ini", "pyproject.toml", "Pipfile") or name in make.MAKEFILES
                or name in poe.POEFILES or name in python_scripts.HATCHFILES):
            try:
                args = _unittest(rel, text)
            except _UnexpandedUnittestError as error:
                gaps.append({"kind": "manifest_partial", "path": rel, "cause": "ValueError",
                             "detail": parse_error(error),
                             "remedy": "Check the command syntax and use literal arguments."})
            except (ValueError, configparser.Error, LookupError) as error:
                gaps.append({"kind": "manifest_unreadable", "path": rel, "cause": type(error).__name__,
                             "detail": parse_error(error),
                             "remedy": "Check the command syntax and use literal arguments."})
        if named:
            listed.setdefault(root, named)
        if declared and not kept:
            entry = found.setdefault((root, "pytest"), {"root": root, "runner": "pytest", "declared_in": declared,
                                                         "args": []})
            if "#tool.pytest" in declared or PurePosixPath(declared).name in CONFIGS:
                entry["declared_in"] = declared  # the configuration, before a dependency that names pytest
        if args is not None:
            found.setdefault((root, "unittest"), {"root": root, "runner": "unittest", "declared_in": rel,
                                                  "args": args})
    declared_roots = [root for root, runner in found if runner == "pytest"]
    outer = outermost(sorted(conftests))
    for folder in outer:
        if any(inside(folder, root) for root in declared_roots):
            continue  # that folder's pytest collects it
        above = [root for root in manifests if inside(folder, root)]
        root = max(above, key=lambda r: (r != ".", len(r))) if above else "."
        entry = found.setdefault((root, "pytest"), {"root": root, "runner": "pytest",
                                                     "declared_in": f"{folder}/conftest.py".removeprefix("./"),
                                                     "args": []})
        if folder != root:
            entry["args"].append(folder if root == "." else folder[len(root) + 1:])
    tests = [entry for (root, runner), entry in sorted(found.items())
             if runner == "pytest" or (root, "pytest") not in found]
    for entry in tests:
        if entry["runner"] == "pytest" and entry["root"] in listed:
            entry["deps"] = listed[entry["root"]]
    return {"facts": {"tests": tests} if tests else {}, "gaps": gaps} if tests or gaps else None
