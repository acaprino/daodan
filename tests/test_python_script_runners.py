"""Tests for static reading and CI expansion of Hatch, PDM, Taskipy and Pipenv scripts (Lotto 2, items 19-22)."""
from __future__ import annotations

import json
from types import SimpleNamespace

import pytest

from daodan.core import ecosystems
from daodan.core.premap import command_nodes, python_scripts, python_tests, renovate
from daodan.core.preparation import python as python_prep, task as task_prep


class _FakeInventory:
    def __init__(self, files: dict[str, str]) -> None:
        self._files = dict(files)
        self.files = sorted(files)
        self.headers = {rel: body[:512] for rel, body in files.items()}
        self._cache: dict = {}

    def text(self, rel: str) -> str:
        return self._files[rel]


def _make_reader(files: dict[str, str]):
    def read(rel: str) -> str | None:
        return files.get(rel)

    read.scripts = lambda rel: (json.loads(files[rel]).get("scripts") or {}) if rel in files else {}
    return read


def _workflows(files: dict[str, str], *documents: tuple[str, dict], tests=()) -> tuple[dict, list[dict]]:
    stdout = "".join(f"{rel}\n{json.dumps(doc)}\n" for rel, doc in documents)
    return renovate._workflows({"returncode": 0, "stdout": stdout, "stderr": ""}, _make_reader(files), list(tests))


# ---------------------------------------------------------------------------
# PDM (corpus pattern: examples/pdm/commands.json)
# ---------------------------------------------------------------------------

PDM_PYPROJECT = """\
[project]
name = "pdm"
scripts = { pdm = "pdm.core:main" }

[tool.pdm.scripts]
_ = { env = { PDM_IGNORE_ACTIVE_VENV = "1" }, env_file = ".env.shared" }
_helper = "echo internal"
pre_release = "python tasks/max_versions.py"
release = "python tasks/release.py"
test = "pytest"
coverage = { shell = "python -m pytest --verbosity=3 --cov=src/pdm --cov-branch --cov-report term-missing tests/" }
tox = "tox"
pre_doc = "python tasks/render_reference_docs.py"
doc = { cmd = "zensical serve", env = { DOCS_ENV = "dev" }, working_dir = "docs" }
post_doc = "echo built"
doc-build = { composite = ["pre_doc", "zensical build"] }
lint = "prek run --all-files"
complete = { call = "tasks.complete:main" }
unit_args = { cmd = ["pytest", "{args:tests/unit}"] }
"""


def test_pdm_command_nodes_reads_corpus_shapes_hooks_env_file_and_keeps_python_call_non_shell() -> None:
    raw_nodes, _vars, raw_gaps = command_nodes.read("pyproject.toml", PDM_PYPROJECT)
    nodes = {node["id"]: node for node in raw_nodes}

    # Shared `_` options table and `_helper` private script are not exposed as public CLI nodes.
    assert "pyproject.toml:_" not in nodes
    assert "pyproject.toml:_helper" not in nodes

    # `[project.scripts]` keeps `pdm`; PDM tasks get exact lines and `["pdm", "run", <name>]`.
    assert nodes["pyproject.toml:pdm"]["call"] == ["pdm"]
    assert nodes["pyproject.toml:test"]["call"] == ["pdm", "run", "test"]
    assert nodes["pyproject.toml:test"]["line"] == 10
    assert nodes["pyproject.toml:test"]["runs"] == [[10, "pytest"]]

    # Pre/post hooks and composite script references populate `needs`.
    assert nodes["pyproject.toml:release"]["needs"] == ["pre_release"]
    assert nodes["pyproject.toml:doc"]["needs"] == ["pre_doc", "post_doc"]
    assert nodes["pyproject.toml:doc"]["dir"] == "docs"
    assert nodes["pyproject.toml:doc-build"]["needs"] == ["pre_doc"]

    # `{args:...}` marks open arguments; shared `env_file` marks `"env_file"` open and reports a static gap.
    assert nodes["pyproject.toml:unit_args"]["params"] == ["args"]
    assert "env_file" in nodes["pyproject.toml:test"]["open"]
    assert any("env_file" in gap and ".env.shared" in gap for gap in raw_gaps)

    # Negative: PDM `{call = "tasks.complete:main"}` creates a declared node, never a shell command.
    complete = nodes["pyproject.toml:complete"]
    assert complete["call"] == ["pdm", "run", "complete"]
    assert complete["runs"] == [[18, "call: tasks.complete:main"]]
    assert python_scripts.expand(["pdm", "run", "complete"], ".", _make_reader({"pyproject.toml": PDM_PYPROJECT})) == []

    # Negative: `{call = "pytest:main"}` is a Python callable reference, not an arbitrary shell `pytest` command.
    callable_pytest = '[project]\nname = "x"\n[tool.pdm.scripts]\ncall_py = { call = "pytest:main" }\n'
    assert python_scripts.expand(["pdm", "run", "call_py"], ".", _make_reader({"pyproject.toml": callable_pytest})) == []


def test_pdm_ci_expansion_unwraps_test_composite_hooks_and_binds_apt_and_env() -> None:
    files = {"pyproject.toml": PDM_PYPROJECT}
    reader = _make_reader(files)

    # Extra CLI args forward onto `test = "pytest"`.
    assert python_scripts.expand(["pdm", "run", "test", "-n", "auto"], ".", reader) == [
        (".", {"PDM_IGNORE_ACTIVE_VENV": "1"}, "pytest -n auto"),
    ]
    # Placeholder `{args:tests/unit}` uses default when omitted and caller args when supplied.
    assert python_scripts.expand(["pdm", "run", "unit_args"], ".", reader) == [
        (".", {"PDM_IGNORE_ACTIVE_VENV": "1"}, "pytest tests/unit"),
    ]
    assert python_scripts.expand(["pdm", "run", "unit_args", "tests/cli"], ".", reader) == [
        (".", {"PDM_IGNORE_ACTIVE_VENV": "1"}, "pytest tests/cli"),
    ]
    # Pre/post hooks and `working_dir` apply in execution order, and `--skip=:pre,:post` suppresses hooks.
    assert python_scripts.expand(["pdm", "run", "doc"], ".", reader) == [
        (".", {"PDM_IGNORE_ACTIVE_VENV": "1"}, "python tasks/render_reference_docs.py"),
        ("docs", {"PDM_IGNORE_ACTIVE_VENV": "1", "DOCS_ENV": "dev"}, "zensical serve"),
        (".", {"PDM_IGNORE_ACTIVE_VENV": "1"}, "echo built"),
    ]
    assert python_scripts.expand(["pdm", "run", "--skip=:pre,:post", "doc"], ".", reader) == [
        ("docs", {"PDM_IGNORE_ACTIVE_VENV": "1", "DOCS_ENV": "dev"}, "zensical serve"),
    ]
    # Composite mixes script reference (`pre_doc`) and inline command (`zensical build`).
    assert python_scripts.expand(["pdm", "run", "doc-build"], ".", reader) == [
        (".", {"PDM_IGNORE_ACTIVE_VENV": "1"}, "python tasks/render_reference_docs.py"),
        (".", {"PDM_IGNORE_ACTIVE_VENV": "1"}, "zensical build"),
    ]

    # GitHub Actions step `pdm run coverage` binds preceding APT packages and merged env to pytest suite.
    workflow = {
        "jobs": {
            "test": {
                "runs-on": "ubuntu-24.04",
                "daodanUbuntu": True,
                "env": {"PYTHONDEVMODE": "1"},
                "steps": [
                    {"daodanUbuntu": True, "run": "sudo apt-get install -y libffi-dev"},
                    {"daodanUbuntu": True, "run": "pdm run coverage"},
                ],
            }
        }
    }
    suite = {"runner": "pytest", "root": ".", "declared_in": "pyproject.toml#tool.pytest.ini_options"}
    facts, gaps = _workflows(files, (".github/workflows/ci.yml", workflow), tests=[suite])
    assert gaps == []
    assert [p["name"] for p in facts["packages"] if not p.get("optional")] == ["libffi-dev"]
    test_step = next(step for step in facts["ci_steps"] if step.get("test"))
    assert test_step["tests"] == suite["declared_in"]
    assert test_step["env"] == {"PYTHONDEVMODE": "1", "PDM_IGNORE_ACTIVE_VENV": "1"}


# ---------------------------------------------------------------------------
# Hatch (corpus pattern: examples/locust/commands.json + hatch.toml)
# ---------------------------------------------------------------------------

LOCUST_PYPROJECT = """\
[project]
name = "locust"

[tool.hatch.envs.default]
env-vars = { LOCUST_BASE = "1" }
scripts = { base_check = "python -m unittest discover -s tests" }

[tool.hatch.envs.hatch-test]
default-args = ["locust/test"]
extra-scripts = { run = [
  "pytest{env:HATCH_TEST_ARGS:} {args}",
  "bash -ec 'PYTHONUNBUFFERED=1 python3 examples/debugging_advanced.py | grep done'",
] }

[[tool.hatch.envs.test.matrix]]
python = ["3.11", "3.12", "3.13", "3.14", "3.15"]

[tool.hatch.envs.test.scripts]
all = [
  "pytest {args:locust/test}",
  "bash -ec 'PYTHONUNBUFFERED=1 python3 examples/debugging_advanced.py | grep done'",
]

[tool.hatch.envs.integration_test_ci]
template = "test"
env-vars = { LOCUST_INTEGRATION = "true" }

[tool.hatch.envs.integration_test_ci.scripts]
fail_fast = "pytest -x {args:locust/test/test_main.py}"
test_pytest = "pytest -H https://www.locust.io examples/test_pytest.py"

[tool.hatch.envs.lint]
detached = true

[tool.hatch.envs.lint.scripts]
types = "mypy locust/"
style = ["ruff check .", "ruff format --check"]
spelling = "typos ."
all = ["- style", "types", "spelling"]
"""

STANDALONE_HATCH_TOML = """\
[envs.default]
env-vars = { HATCH_STANDALONE = "yes" }

[envs.default.scripts]
pytest = "pytest -q"
cov = ["coverage run -m pytest", "- coverage report"]
"""


def test_hatch_command_nodes_inheritance_matrix_and_standalone_hatch_toml() -> None:
    raw_nodes, _vars, raw_gaps = command_nodes.read("pyproject.toml", LOCUST_PYPROJECT)
    assert raw_gaps == []
    nodes = {node["id"]: node for node in raw_nodes}

    assert nodes["pyproject.toml:base_check"]["call"] == ["hatch", "run", "base_check"]
    assert nodes["pyproject.toml:hatch-test:run"]["call"] == ["hatch", "test"]
    assert nodes["pyproject.toml:test:all"]["call"] == ["hatch", "run", "test:all"]
    assert nodes["pyproject.toml:test:all"]["params"] == ["args"]
    assert "{…}" in nodes["pyproject.toml:test:all"]["open"]

    # `- style` strips the ignore-exit-code prefix when linking sibling dependencies in `lint`.
    assert nodes["pyproject.toml:lint:all"]["needs"] == ["lint:style", "lint:types", "lint:spelling"]

    # Parsed config preserves matrix axes and template inheritance (`integration_test_ci` inherits `test` & `default` env-vars).
    envs, _ = python_scripts.parse_hatch("pyproject.toml", LOCUST_PYPROJECT)
    assert envs["test"]["matrix"] == [{"python": ["3.11", "3.12", "3.13", "3.14", "3.15"]}]
    assert envs["integration_test_ci"]["env"] == {"LOCUST_BASE": "1", "LOCUST_INTEGRATION": "true"}
    assert "all" in envs["integration_test_ci"]["scripts"]
    # `lint` is `detached = true`, so it does NOT inherit `default`'s `LOCUST_BASE` or `base_check`.
    assert envs["lint"]["env"] == {}
    assert "base_check" not in envs["lint"]["scripts"]

    # Standalone `hatch.toml` produces command nodes and self-named `pytest = "pytest -q"` does not self-loop.
    h_nodes, _, h_gaps = command_nodes.read("hatch.toml", STANDALONE_HATCH_TOML)
    assert h_gaps == []
    h_by_id = {n["id"]: n for n in h_nodes}
    assert h_by_id["hatch.toml:pytest"]["call"] == ["hatch", "run", "pytest"]
    reader = _make_reader({"hatch.toml": STANDALONE_HATCH_TOML})
    assert python_scripts.expand(["hatch", "run", "pytest"], ".", reader) == [
        (".", {"HATCH_STANDALONE": "yes"}, "pytest -q"),
    ]
    assert python_scripts.expand(["hatch", "run", "cov"], ".", reader) == [
        (".", {"HATCH_STANDALONE": "yes"}, "coverage run -m pytest"),
        (".", {"HATCH_STANDALONE": "yes"}, "coverage report"),
    ]


def test_hatch_locust_unresolved_matrix_stays_conditional_while_literal_calls_resolve_pytest() -> None:
    files = {"pyproject.toml": LOCUST_PYPROJECT}
    suite = {"runner": "pytest", "root": ".", "declared_in": "pyproject.toml#tool.pytest.ini_options"}

    # Negative (Locust tests.yml:272): unresolved `${{ matrix.env }}` keeps matrix/computed status and `model_partial`,
    # never fabricating an unconditional test binding.
    matrix_workflow = {
        "jobs": {
            "tests": {
                "runs-on": "ubuntu-24.04",
                "daodanUbuntu": True,
                "daodanMatrix": {
                    "axes": ["python", "group", "env"],
                    "rows": [
                        {"python": "3.12", "group": "test", "env": "test:all"},
                        {"python": "3.12", "group": "lint", "env": "lint:all"},
                    ],
                },
                "steps": [
                    {
                        "daodanUbuntu": True,
                        "daodanRows": [0, 1],
                        "run": "uv run --group ${{ matrix.group }} hatch run +py=${{ matrix.python }} ${{ matrix.env }}",
                    }
                ],
            }
        }
    }
    m_facts, m_gaps = _workflows(files, (".github/workflows/tests.yml", matrix_workflow), tests=[suite])
    assert any(g["kind"] == "model_partial" and g["path"] == ".github/workflows/tests.yml#jobs.tests.steps.0" for g in m_gaps)
    assert not [s for s in m_facts.get("ci_steps", ()) if s.get("test")]
    job_summary = m_facts["ci_jobs"][0]
    assert job_summary["tests"] is False
    assert job_summary["alternatives"][0]["computed"] is True

    # Positive: literal `uv run --group test hatch run +py=3.12 test:all`, `hatch -e ... run`, `hatch env run` and `hatch test`
    # expand to pytest and bind APT packages and inherited Hatch `env-vars`.
    reader = _make_reader(files)
    assert python_scripts.expand(
        ["uv", "run", "--group", "test", "hatch", "run", "+py=3.12", "test:all"], ".", reader
    )[0] == (".", {"LOCUST_BASE": "1"}, "pytest locust/test")
    assert python_scripts.expand(
        ["hatch", "-e", "integration_test_ci", "run", "fail_fast", "locust/test/test_web.py"], ".", reader
    ) == [(".", {"LOCUST_BASE": "1", "LOCUST_INTEGRATION": "true"}, "pytest -x locust/test/test_web.py")]
    assert python_scripts.expand(["hatch", "env", "run", "-e", "lint", "all"], ".", reader) == [
        (".", {}, "ruff check ."),
        (".", {}, "ruff format --check"),
        (".", {}, "mypy locust/"),
        (".", {}, "typos ."),
    ]
    assert python_scripts.expand(["hatch", "test"], ".", reader)[0] == (
        ".", {"LOCUST_BASE": "1"}, "pytest locust/test"
    )

    literal_workflow = {
        "jobs": {
            "linux": {
                "runs-on": "ubuntu-24.04",
                "daodanUbuntu": True,
                "steps": [
                    {"daodanUbuntu": True, "run": "sudo apt-get install -y libev-dev"},
                    {"daodanUbuntu": True, "run": "uv run --group test hatch run +py=3.12 integration_test_ci:fail_fast"},
                ],
            }
        }
    }
    l_facts, l_gaps = _workflows(files, (".github/workflows/tests.yml", literal_workflow), tests=[suite])
    assert l_gaps == []
    assert [p["name"] for p in l_facts["packages"] if not p.get("optional")] == ["libev-dev"]
    l_step = next(s for s in l_facts["ci_steps"] if s.get("test"))
    assert l_step["env"] == {"LOCUST_BASE": "1", "LOCUST_INTEGRATION": "true"}


# ---------------------------------------------------------------------------
# Taskipy (positive + Go Task negative isolation)
# ---------------------------------------------------------------------------

TASKIPY_PYPROJECT = """\
[project]
name = "shop-api"

[tool.taskipy.settings]
use_vars = true
cwd = "backend"
runner = "poetry run"

[tool.taskipy.variables]
src = "shop"
test_dir = { var = "{src}/tests", recursive = true }

[tool.taskipy.tasks]
pre_test = "ruff check {src}"
test = { cmd = "pytest {test_dir}", env = { TASKIPY_ENV = "1" } }
post_test = "coverage report"
"""


def test_taskipy_reads_variables_settings_hooks_and_never_interferes_with_go_taskfile() -> None:
    raw_nodes, _, raw_gaps = command_nodes.read("pyproject.toml", TASKIPY_PYPROJECT)
    assert raw_gaps == []
    nodes = {n["id"]: n for n in raw_nodes}
    test_node = nodes["pyproject.toml:test"]
    assert test_node["call"] == ["task", "test"]
    assert test_node["dir"] == "backend"
    assert test_node["needs"] == ["pre_test", "post_test"]

    reader = _make_reader({"pyproject.toml": TASKIPY_PYPROJECT})
    for invocation in (
        ["task", "test", "-k", "fast"],
        ["uv", "run", "task", "test", "-k", "fast"],
        ["poetry", "run", "task", "test", "-k", "fast"],
        ["pdm", "run", "task", "test", "-k", "fast"],
        ["pipenv", "run", "task", "test", "-k", "fast"],
        ["python3", "-m", "taskipy.cli", "test", "-k", "fast"],
    ):
        assert python_scripts.expand(invocation, ".", reader) == [
            ("backend", {}, "poetry run ruff check shop"),
            ("backend", {"TASKIPY_ENV": "1"}, "poetry run pytest shop/tests -k fast"),
            ("backend", {}, "poetry run coverage report"),
        ]

    # Negative 1: project with `Taskfile.yml` and `pyproject.toml` WITHOUT `[tool.taskipy.tasks]` never resolves `task` to Taskipy.
    go_task_files = {
        "pyproject.toml": '[project]\nname = "polyglot"\ndependencies = ["fastapi"]\n',
        "Taskfile.yml": 'version: "3"\ntasks:\n  test:\n    cmds:\n      - go test ./...\n',
    }
    assert python_scripts.expand(["task", "test"], ".", _make_reader(go_task_files)) == []

    # Negative 2: in a monorepo with root `[tool.taskipy.tasks]` and subfolder `go-svc/Taskfile.yml` (no `go-svc/pyproject.toml`),
    # running bare `task test` inside `go-svc` yields to the closer `Taskfile.yml` instead of hijacking Go Task.
    mixed_monorepo = {
        "pyproject.toml": TASKIPY_PYPROJECT,
        "go-svc/Taskfile.yml": 'version: "3"\ntasks:\n  test:\n    cmds:\n      - go test ./...\n',
    }
    assert python_scripts.expand(["task", "test"], "go-svc", _make_reader(mixed_monorepo)) == []
    # Explicit `python -m taskipy.cli test` still targets Taskipy unambiguously.
    assert len(python_scripts.expand(["python", "-m", "taskipy.cli", "test"], "go-svc", _make_reader(mixed_monorepo))) == 3


# ---------------------------------------------------------------------------
# Pipenv (`Pipfile` `[scripts]`) + `python_tests` + `renovate`
# ---------------------------------------------------------------------------

PIPFILE = """\
[[source]]
url = "https://pypi.org/simple"
verify_ssl = true
name = "pypi"

[packages]
django = ">=5.0"

[dev-packages]
coverage = "*"

[scripts]
unit = "python -m unittest discover -s tests"
ci-django = "coverage run manage.py test --keepdb"
seed = { call = "shop.seed:run" }
"""


def test_pipenv_pipfile_nodes_python_tests_unittest_and_ci_django_coverage_unwrapping() -> None:
    nodes, _, gaps = command_nodes.read("Pipfile", PIPFILE)
    assert gaps == []
    by_id = {n["id"]: n for n in nodes}
    assert by_id["Pipfile:unit"]["call"] == ["pipenv", "run", "unit"]
    assert by_id["Pipfile:unit"]["line"] == 13
    assert by_id["Pipfile:ci-django"]["call"] == ["pipenv", "run", "ci-django"]
    assert by_id["Pipfile:seed"]["runs"] == [[15, "call: shop.seed:run"]]
    assert python_scripts.expand(["pipenv", "run", "seed"], ".", _make_reader({"Pipfile": PIPFILE})) == []

    # `python_tests` statically discovers literal `unittest` in `Pipfile` `[scripts]` (and Hatch `hatch.toml`).
    for manifest_name, body in (
        ("Pipfile", PIPFILE),
        ("hatch.toml", '[envs.default.scripts]\nunit = "python -m unittest discover -s tests"\n'),
    ):
        inv = _FakeInventory({manifest_name: body, "tests/test_app.py": "import unittest\n"})
        res = python_tests.run(SimpleNamespace(inventory=inv, graph={"modules": []}))
        assert res == {
            "facts": {
                "tests": [
                    {
                        "root": ".",
                        "runner": "unittest",
                        "declared_in": manifest_name,
                        "args": ["discover", "-s", "tests"],
                    }
                ]
            },
            "gaps": [],
        }

    # CI step `pipenv run ci-django` unwraps `coverage run manage.py test --keepdb` -> `django test` and binds APT `libpq-dev`.
    wf = {
        "jobs": {
            "django": {
                "runs-on": "ubuntu-latest",
                "daodanUbuntu": True,
                "steps": [
                    {"daodanUbuntu": True, "run": "sudo apt-get install -y libpq-dev"},
                    {"daodanUbuntu": True, "run": "pipenv run ci-django"},
                ],
            }
        }
    }
    facts, wf_gaps = _workflows({"Pipfile": PIPFILE}, (".github/workflows/ci.yml", wf))
    assert wf_gaps == []
    assert [(t["runner"], t["argv"]) for t in facts["tests"]] == [
        ("django test", ["coverage", "run", "manage.py", "test", "--keepdb"])
    ]
    assert [p["name"] for p in facts["packages"] if not p.get("optional")] == ["libpq-dev"]


# ---------------------------------------------------------------------------
# Cycle termination + preparation & ecosystem routing
# ---------------------------------------------------------------------------

def test_cyclic_references_terminate_across_pdm_composite_taskipy_hooks_and_hatch_scripts_and_templates() -> None:
    pdm_cycle = """\
[tool.pdm.scripts]
pre_a = { composite = ["b"] }
a = { composite = ["b", "pytest -q"] }
b = { composite = ["a"] }
"""
    assert python_scripts.expand(["pdm", "run", "a"], ".", _make_reader({"pyproject.toml": pdm_cycle})) == [
        (".", {}, "pytest -q"),
    ]

    taskipy_cycle = """\
[tool.taskipy.tasks]
pre_a = "task b"
a = "pytest -k unit"
post_a = "task a"
b = "task a"
"""
    assert python_scripts.expand(["task", "a"], ".", _make_reader({"pyproject.toml": taskipy_cycle})) == [
        (".", {}, "pytest -k unit"),
    ]

    hatch_cycle = """\
[tool.hatch.envs.x]
template = "y"
scripts = { a = ["b", "pytest -k hatch"] }

[tool.hatch.envs.y]
template = "x"
scripts = { b = ["a"] }
"""
    assert python_scripts.expand(["hatch", "run", "x:a"], ".", _make_reader({"pyproject.toml": hatch_cycle})) == [
        (".", {}, "pytest -k hatch"),
    ]


def test_preparation_family_and_security_ecosystem_aliases_cover_all_four_runners() -> None:
    for runner in ("hatch", "pdm", "pipenv", "taskipy"):
        assert python_prep.family({"runner": runner}, {}) == "python"
    assert python_prep.family({"runner": "task", "declared_in": "pyproject.toml:14"}, {}) == "python"
    assert python_prep.family({"runner": "task", "declared_in": "Taskfile.yml:4"}, {}) is None

    # Planned `module_commands` / `commands` starts carry `commands-box.json#...`, not `pyproject.toml:14`.
    taskipy_record = {
        "packages": [{"ecosystem": "pypi", "name": "taskipy", "declared_in": "pyproject.toml#L8"}],
        "command_files": [{"path": "pyproject.toml", "nodes": [{"name": "serve", "call": ["task", "serve"]}]}],
    }
    assert python_prep.family(
        {"runner": "task", "root": ".", "declared_in": "commands-box.json#s1"}, taskipy_record
    ) == "python"
    # A closer subfolder `Taskfile.yml` keeps Go Task ownership for `go-svc`.
    mixed_record = {
        **taskipy_record,
        "command_files": [
            *taskipy_record["command_files"],
            {"path": "go-svc/Taskfile.yml", "nodes": [{"name": "serve", "call": ["task", "serve"]}]},
        ],
    }
    assert python_prep.family(
        {"runner": "task", "root": "go-svc", "declared_in": "commands-box.json#s2"}, mixed_record
    ) is None

    # Go Task archive is skipped for Taskipy invocations on Python modules, but unpacked when a Python module's
    # `build` or `verify` step explicitly runs a `Taskfile.yml` target.
    assert task_prep.used({"family": "python", "argv": ["task", "serve"], "declared_in": "pyproject.toml:14"}) is False
    assert task_prep.used({"family": "python", "argv": ["task", "serve"], "declared_in": "commands-box.json#s1"}) is False
    assert task_prep.used({
        "family": "python",
        "argv": ["uvicorn", "app:app"],
        "build": {"runner": "task", "argv": ["task", "codegen"], "declared_in": "Taskfile.yml:4"},
    }) is True
    assert task_prep.used({"family": "task", "argv": ["task", "serve"]}) is True
    assert python_prep.used({"family": "node", "verify": [{"runner": "pdm", "argv": ["pdm", "run", "test"]}]}) is True

    for alias in ("pdm", "pipenv", "hatch"):
        assert ecosystems.canonical(alias) == "pypi"


def test_taskipy_self_recursive_variables_avoid_exponential_blowup_and_preserve_escaped_braces() -> None:
    bomb = """\
[tool.taskipy.settings]
use_vars = true

[tool.taskipy.variables]
a = { var = "{a}{a}{a}{a}{a}{a}{a}{a}{a}{a}", recursive = true }
msg = "literal {{a}}"

[tool.taskipy.tasks]
t = "echo {a} {msg} {{kept}}"
"""
    nodes, _, gaps = command_nodes.read("pyproject.toml", bomb)
    assert gaps == []
    assert len(nodes) == 1
    expanded = python_scripts.expand(["task", "t"], ".", _make_reader({"pyproject.toml": bomb}))
    assert expanded == [(".", {}, "echo {a}{a}{a}{a}{a}{a}{a}{a}{a}{a} literal {{a}} {kept}")]


def test_compound_shell_scripts_and_quoted_sibling_args_expand_via_bash_syntax_tree() -> None:
    taskipy_compound = """\
[tool.taskipy.tasks]
lint = "ruff check ."
test = "pytest tests/api"
ci = "task lint && task test"
"""
    suite = {"runner": "pytest", "root": ".", "declared_in": "pyproject.toml#tool.pytest.ini_options"}
    wf = {
        "jobs": {
            "ci": {
                "runs-on": "ubuntu-24.04",
                "daodanUbuntu": True,
                "steps": [
                    {"daodanUbuntu": True, "run": "sudo apt-get install -y libpq-dev"},
                    {"daodanUbuntu": True, "run": "task ci"},
                ],
            }
        }
    }
    facts, gaps = _workflows({"pyproject.toml": taskipy_compound}, (".github/workflows/ci.yml", wf), tests=[suite])
    assert gaps == []
    assert [p["name"] for p in facts["packages"] if not p.get("optional")] == ["libpq-dev"]

    hatch_quoted = """\
[tool.hatch.envs.default.scripts]
pytest = "pytest {args}"
unit = 'pytest -m "not slow"'
"""
    assert python_scripts.expand(["hatch", "run", "unit"], ".", _make_reader({"pyproject.toml": hatch_quoted})) == [
        (".", {}, "pytest -m 'not slow'"),
    ]


def test_parameterized_hatch_and_pdm_unittest_scripts_do_not_poison_step9_security_coverage() -> None:
    from daodan.security import coverage as sec_coverage

    pyproject = """\
[project]
name = "unit-demo"

[tool.pdm.scripts]
unit = "python -m unittest {args:discover -s tests}"

[tool.hatch.envs.default.scripts]
check = "python -m unittest {args}"
"""
    inv = _FakeInventory({"pyproject.toml": pyproject, "tests/test_u.py": "import unittest\n"})
    res = python_tests.run(SimpleNamespace(inventory=inv, graph={"modules": []}))
    assert res is not None
    assert res["gaps"] == []
    assert res["facts"]["tests"] == [
        {"root": ".", "runner": "unittest", "declared_in": "pyproject.toml", "args": []}
    ]

    pdm_only = '[project]\nname = "u2"\n[tool.pdm.scripts]\nunit = "python -m unittest {args:discover -s tests}"\n'
    pdm_res = python_tests.run(
        SimpleNamespace(inventory=_FakeInventory({"pyproject.toml": pdm_only}), graph={"modules": []})
    )
    assert pdm_res is not None and pdm_res["gaps"] == []
    assert pdm_res["facts"]["tests"] == [
        {"root": ".", "runner": "unittest", "declared_in": "pyproject.toml", "args": ["discover", "-s", "tests"]}
    ]

    # Even an unexpanded shell variable in a test script emits `manifest_partial`, never `manifest_unreadable` in Step 9.
    dyn_inv = _FakeInventory({
        "pyproject.toml": '[project]\nname = "dyn"\n[tool.pdm.scripts]\nunit = "python -m unittest $UNIT_ARGS"\n',
    })
    dyn_res = python_tests.run(SimpleNamespace(inventory=dyn_inv, graph={"modules": []}))
    assert dyn_res is not None
    assert [g["kind"] for g in dyn_res["gaps"]] == ["manifest_partial"]
    tagged_gaps = [{**g, "source": f"{python_tests.NAME}@{python_tests.VERSION}"} for g in dyn_res["gaps"]]
    assert list(sec_coverage.coverage_gaps({}, {"gaps": tagged_gaps})) == []


def test_renovate_suppresses_outer_wrapper_when_pdm_script_named_pytest_changes_cwd_or_runs_linter() -> None:
    monorepo_files = {
        "pyproject.toml": (
            '[project]\nname = "root"\n[tool.pdm.scripts]\n'
            'pytest = { cmd = "pytest", working_dir = "api", env = { API_DB = "1" } }\n'
        ),
        "api/pyproject.toml": '[project]\nname = "api"\n[tool.pytest.ini_options]\n',
        "worker/pyproject.toml": '[project]\nname = "worker"\n[tool.pytest.ini_options]\n',
    }
    suites = [
        {"runner": "pytest", "root": "api", "declared_in": "api/pyproject.toml#tool.pytest.ini_options"},
        {"runner": "pytest", "root": "worker", "declared_in": "worker/pyproject.toml#tool.pytest.ini_options"},
    ]
    wf = {
        "jobs": {
            "api": {
                "runs-on": "ubuntu-24.04",
                "daodanUbuntu": True,
                "steps": [
                    {"daodanUbuntu": True, "run": "sudo apt-get install -y libxml2-dev"},
                    {"daodanUbuntu": True, "run": "pdm run pytest"},
                ],
            }
        }
    }
    facts, gaps = _workflows(monorepo_files, (".github/workflows/ci.yml", wf), tests=suites)
    assert gaps == []
    test_steps = [s for s in facts["ci_steps"] if s.get("test")]
    assert [s["tests"] for s in test_steps] == ["api/pyproject.toml#tool.pytest.ini_options"]
    assert test_steps[0]["env"] == {"API_DB": "1"}

    # A script named `pytest` that runs a linter must not bind as a pytest execution.
    lint_only = {'pyproject.toml': '[project]\nname = "x"\n[tool.pdm.scripts]\npytest = "ruff check ."\n'}
    l_facts, _ = _workflows(lint_only, (".github/workflows/ci.yml", wf), tests=[suites[0]])
    assert [s for s in l_facts.get("ci_steps", ()) if s.get("test")] == []


def test_cli_boolean_flags_multi_row_hatch_matrix_cross_file_inheritance_and_manifest_units(tmp_path) -> None:
    from daodan.core import premap, snapshot
    from daodan.formats import register

    # `Pipfile.lock` is admitted as a manifest for Stack Analyzer input.
    assert "Pipfile.lock" in register.MANIFESTS

    # CLI flags: `hatch test -r` (boolean `--randomize`), `hatch test --cover` (custom `run-cov`),
    # `pipenv --site-packages run`, `pdm -p api run -v pytest`, and `pdm -g run` rejection.
    files = {
        "pyproject.toml": """\
[tool.hatch.envs.default]
env-vars = { BASE_FLAG = "1", UNRESOLVED_ROOT = "{root}/src" }
scripts = { base_lint = "ruff check ." }

[tool.hatch.envs.hatch-test]
extra-scripts = { run-cov = "coverage run --parallel-mode -m pytest {args}" }

[[tool.hatch.envs.ci.matrix]]
python = ["3.11"]
django = ["4.2"]

[[tool.hatch.envs.ci.matrix]]
python = ["3.13"]
django = ["5.1"]

[tool.hatch.envs.ci.scripts]
test = "pytest --ds=settings_{matrix:django}"
""",
        "hatch.toml": """\
[envs.lint.scripts]
check = ["base_lint", "mypy ."]
""",
        "Pipfile": '[scripts]\nunit = ["pytest", "-q"]\n',
        "api/pyproject.toml": '[project]\nname = "api"\n',
    }
    reader = _make_reader(files)
    assert python_scripts.expand(["hatch", "test", "-r", "tests/unit"], ".", reader) == [
        (".", {"BASE_FLAG": "1"}, "pytest tests/unit"),
    ]
    assert python_scripts.expand(["hatch", "test", "--cover", "tests/unit"], ".", reader)[0] == (
        ".", {"BASE_FLAG": "1"}, "coverage run --parallel-mode -m pytest tests/unit"
    )
    # Cross-file inheritance: `hatch.toml` `lint:check` inherits `default` (`BASE_FLAG` & `base_lint`) from `pyproject.toml`.
    assert python_scripts.expand(["hatch", "run", "lint:check"], ".", reader) == [
        (".", {"BASE_FLAG": "1"}, "ruff check ."),
        (".", {"BASE_FLAG": "1"}, "mypy ."),
    ]
    # Multi-row Hatch matrix: unselected `django` stays unresolved `{matrix:django}`; `+py=3.13` selects `"5.1"`.
    assert python_scripts.expand(["hatch", "run", "ci:test"], ".", reader) == [
        (".", {"BASE_FLAG": "1"}, "pytest --ds=settings_{matrix:django}"),
    ]
    assert python_scripts.expand(["hatch", "run", "+py=3.13", "ci:test"], ".", reader) == [
        (".", {"BASE_FLAG": "1"}, "pytest --ds=settings_5.1"),
    ]
    assert python_scripts.expand(["pipenv", "--site-packages", "run", "unit", "tests/a.py"], ".", reader) == [
        (".", {}, "pytest -q tests/a.py"),
    ]
    assert python_scripts.pdm_invocation(["pdm", "-g", "run", "test"]) is None
    assert python_tests.runner(["pdm", "-p", "api", "run", "-v", "pytest", "-q"]) == ("pytest", ["-q"])
    assert python_tests.runner(["hatch", "run", "+py=3.13", "pytest", "-q"]) == ("pytest", ["-q"])

    # Nearest-manifest stop: `api/pyproject.toml` has no `[tool.pdm.scripts]`, so `pdm run` in `api` does not bind root.
    root_with_pdm = {**files, "pyproject.toml": PDM_PYPROJECT}
    assert python_scripts.expand(["pdm", "run", "test"], "api", _make_reader(root_with_pdm)) == []

    # Collision-prefixed `needs`, inherited Hatch `needs`, and PDM `env_file = { default = ".env.def" }`.
    collision_toml = """\
[project]
name = "demo"
scripts = { lint = "demo.cli:lint" }

[tool.pdm.scripts]
lint = { cmd = "ruff check .", env_file = { default = ".env.def" } }
check = { composite = ["lint", "pytest"] }

[tool.hatch.envs.default.scripts]
shared = "ruff format --check"

[tool.hatch.envs.qa.scripts]
verify = ["shared", "pytest"]
"""
    c_nodes, _, c_gaps = command_nodes.read("pyproject.toml", collision_toml)
    c_by_id = {n["id"]: n for n in c_nodes}
    assert c_by_id["pyproject.toml:check"]["needs"] == ["pdm:lint"]
    assert c_by_id["pyproject.toml:qa:verify"]["needs"] == ["shared"]
    assert any(".env.def" in g for g in c_gaps)

    # `build_units.py` extracts standalone `hatch.toml` dependencies and subfolder `Pipfile` units in polyglot repos.
    proj = tmp_path / "poly"
    for rel, body in {
        "package.json": '{"name": "web", "version": "1.0.0"}\n',
        "hatch-svc/hatch.toml": '[envs.default]\ndependencies = ["httpx>=0.27"]\n[envs.lint]\nextra-dependencies = ["ruff>=0.8"]\n',
        "hatch-svc/app.py": "import httpx\n",
        "pipenv-svc/Pipfile": '[packages]\nflask = ">=3.0"\nlocal_lib = { path = "../shared" }\n[dev-packages]\npytest = "*"\n',
        "pipenv-svc/server.py": "import flask\n",
    }.items():
        target = proj / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(body, encoding="utf-8", newline="\n")
    manifest_db = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(proj, manifest_db)
    facts = premap.write(manifest_db, (premap.module_graph, premap.python_build))
    pkg_tuples = {(p["name"], p.get("version"), p["declared_in"].split("#")[0]) for p in facts["packages"]}
    assert ("httpx", ">=0.27", "hatch-svc/hatch.toml") in pkg_tuples
    assert ("ruff", ">=0.8", "hatch-svc/hatch.toml") in pkg_tuples
    assert ("flask", ">=3.0", "pipenv-svc/Pipfile") in pkg_tuples
    assert ("pytest", None, "pipenv-svc/Pipfile") in pkg_tuples
    assert not any(p["name"] == "local_lib" for p in facts["packages"])
