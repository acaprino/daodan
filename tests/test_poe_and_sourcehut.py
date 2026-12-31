"""Tests for Poe the Poet (`poethepoet`) task reading/CI unwrapping and SourceHut Builds (`.build.yml`, `.builds/*`)."""
from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from daodan.core import dynamic
from daodan.core.dynamic import rust as rust_observer
from daodan.core.premap import command_nodes, poe, python_tests, mercury_ci
from daodan.core.preparation import python as python_prep
from daodan.security.coverage import coverage_gaps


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
    return mercury_ci._workflows({"returncode": 0, "stdout": stdout, "stderr": ""}, _make_reader(files), list(tests))


def test_command_nodes_reads_poe_tasks_from_pyproject_and_standalone_files_without_executing_host_code() -> None:
    pyproject = """\
[project]
name = "normcap-like"
scripts = { serve = "app.cli:serve" }

[tool.poe]
include = "extra_tasks.toml"

[tool.poe.tasks]
_private = "echo hidden"
serve = "python -m app"
lint = "ruff check ."
test = { cmd = "pytest ${MARK}", cwd = "backend", deps = ["lint"], args = [{ name = "MARK" }] }
cicd-check = ["lint", "test"]
"""
    raw_nodes, _vars, raw_gaps = command_nodes.read("pyproject.toml", pyproject)
    nodes = {node["id"]: node for node in raw_nodes}
    assert "pyproject.toml:_private" not in nodes
    # Entry-point `serve` keeps `pyproject.toml:serve`; colliding Poe task gets `poe:serve`.
    assert nodes["pyproject.toml:serve"]["call"] == ["serve"]
    assert nodes["pyproject.toml:poe:serve"]["call"] == ["poe", "serve"]
    assert nodes["pyproject.toml:cicd-check"]["needs"] == ["lint", "test"]
    test_node = nodes["pyproject.toml:test"]
    assert test_node["dir"] == "backend"
    assert test_node["needs"] == ["lint"]
    assert test_node["params"] == ["MARK"]
    assert test_node["open"] == ["${…}"]
    assert any("include = 'extra_tasks.toml'" in gap for gap in raw_gaps)

    yaml_nodes, _, _ = command_nodes.read(
        "poe_tasks.yaml",
        "tasks:\n  unit:\n    shell: pytest -q\n",
    )
    assert [n["call"] for n in yaml_nodes] == [["poe", "unit"]]

    json_nodes, _, _ = command_nodes.read(
        "poe_tasks.json",
        json.dumps({"tasks": {"check": {"sequence": [{"cmd": "pytest -k fast"}]}}}),
    )
    assert [n["call"] for n in json_nodes] == [["poe", "check"]]

    # Negative: unrelated `[tool.other.tasks]` produces no nodes.
    empty_nodes, _, _ = command_nodes.read(
        "pyproject.toml",
        '[project]\nname = "plain"\n[tool.other.tasks]\ntest = "pytest"\n',
    )
    assert empty_nodes == []


def test_python_tests_discovers_unittest_inside_poe_tasks_and_preparation_routes_poe_to_python() -> None:
    assert python_prep.family({"runner": "poe"}, {}) == "python"
    assert python_prep.family({"runner": "poethepoet"}, {}) == "python"

    inv = _FakeInventory({
        "pyproject.toml": '[project]\nname = "stdlib-app"\n[tool.poe.tasks]\nunit = "python -m unittest discover -s tests"\n',
        "tests/test_core.py": "import unittest\n",
    })
    ctx = SimpleNamespace(inventory=inv, graph={"modules": []})
    result = python_tests.run(ctx)
    assert result == {
        "facts": {
            "tests": [
                {
                    "root": ".",
                    "runner": "unittest",
                    "declared_in": "pyproject.toml",
                    "args": ["discover", "-s", "tests"],
                }
            ]
        },
        "gaps": [],
    }

    # Negative: non-test Poe tasks do not fabricate a Python test suite.
    inv_no_test = _FakeInventory({
        "pyproject.toml": '[project]\nname = "lint-only"\n[tool.poe.tasks]\nlint = "ruff check ."\n',
    })
    assert python_tests.run(SimpleNamespace(inventory=inv_no_test, graph={"modules": []})) is None


@pytest.mark.parametrize(
    ("words", "expected"),
    [
        (["poe", "test"], (None, "test", [])),
        (["uv", "run", "poe", "cicd-check"], (None, "cicd-check", [])),
        (["poetry", "run", "poethepoet", "-C", "backend", "test", "-k", "smoke"], ("backend", "test", ["-k", "smoke"])),
        (["python3", "-m", "poethepoet", "--root=api", "unit"], ("api", "unit", [])),
        (["poe", "--help"], None),
        (["poe", "--version"], None),
        (["poe", "-C", "$DYNAMIC", "test"], None),
        (["ruff", "check", "."], None),
    ],
)
def test_poe_invocation_unwraps_wrappers_and_rejects_non_task_calls(words, expected) -> None:
    assert poe.invocation(words) == expected


def test_poe_expand_merges_includes_and_terminates_on_task_cycles() -> None:
    files = {
        "pyproject.toml": """\
[tool.poe]
env = { BASE_FLAG = "1" }
include = "poe_tasks.toml"

[tool.poe.tasks]
a = [{ ref = "b" }]
b = [{ ref = "a" }, { ref = "included-test" }]
""",
        "poe_tasks.toml": """\
[tasks]
included-test = { cmd = "pytest -q", env = { SUB_FLAG = "2" } }
""",
    }
    expanded = poe.expand(["uv", "run", "poe", "a"], ".", _make_reader(files))
    assert expanded == [(".", {"BASE_FLAG": "1", "SUB_FLAG": "2"}, "pytest -q")]


def test_github_actions_poe_task_chain_binds_apt_packages_and_env_to_pytest_suite() -> None:
    files = {
        "pyproject.toml": """\
[project]
name = "normcap"

[tool.poe]
env = { POE_GLOBAL = "1" }

[tool.poe.tasks]
format = "ruff format --check ."
lint = "ruff check ."
test = [{ cmd = "pytest", env = { QT_QPA_PLATFORM = "offscreen" } }]
cicd-check = ["format", "lint", "test"]
""",
    }
    workflow = {
        "on": "push",
        "jobs": {
            "ubuntu": {
                "runs-on": "ubuntu-24.04",
                "daodanUbuntu": True,
                "steps": [
                    {"name": "Install deps", "daodanUbuntu": True, "run": "sudo apt-get install -y tesseract-ocr xvfb"},
                    {"name": "Run checks", "daodanUbuntu": True, "run": "export DISPLAY=:99\nuv run poe cicd-check"},
                ],
            }
        },
    }
    suite = {"runner": "pytest", "root": ".", "declared_in": "pyproject.toml"}
    facts, gaps = _workflows(files, (".github/workflows/ci.yml", workflow), tests=[suite])
    assert gaps == []
    assert all(job.get("tests") is not False for job in facts["ci_jobs"])
    bound_pkgs = [p["name"] for p in facts.get("packages", ()) if not p.get("optional")]
    assert bound_pkgs == ["tesseract-ocr", "xvfb"]
    test_step = next(step for step in facts["ci_steps"] if step.get("test"))
    assert test_step["tests"] == "pyproject.toml"
    assert test_step["env"] == {"DISPLAY": ":99", "POE_GLOBAL": "1", "QT_QPA_PLATFORM": "offscreen"}

    # CI-only runner wrapped in Poe (`python manage.py test`) is discovered when `tests` starts empty.
    dj_files = {
        "pyproject.toml": '[tool.poe.tasks]\nci-django = "python manage.py test"\n',
    }
    dj_wf = {
        "jobs": {
            "test": {
                "runs-on": "ubuntu-latest",
                "daodanUbuntu": True,
                "steps": [
                    {"daodanUbuntu": True, "run": "sudo apt-get install -y libpq-dev"},
                    {"daodanUbuntu": True, "run": "uv run poe ci-django"},
                ],
            }
        }
    }
    dj_facts, dj_gaps = _workflows(dj_files, (".github/workflows/ci.yml", dj_wf))
    assert dj_gaps == []
    assert [(t["runner"], t["argv"]) for t in dj_facts["tests"]] == [("django test", ["python", "manage.py", "test"])]
    assert [p["name"] for p in dj_facts["packages"] if not p.get("optional")] == ["libpq-dev"]


def test_sourcehut_archlinux_discovers_member_feature_suites_excludes_freebsd_and_flags_non_apt_packages() -> None:
    gh_ci = {
        "jobs": {
            "linux": {
                "runs-on": "ubuntu-latest",
                "daodanUbuntu": True,
                "steps": [
                    {"daodanUbuntu": True, "run": "cargo test"},
                    {"daodanUbuntu": True, "run": "cargo test -p alacritty_terminal --no-default-features"},
                ],
            }
        }
    }
    sh_linux = {
        "image": "archlinux",
        "packages": ["cmake", "freetype2", "fontconfig", "pkgconf", "python", "scdoc", "xcb-util", "libxkbcommon"],
        "sources": ["https://github.com/alacritty/alacritty"],
        "tasks": [
            {"rustup": "curl https://sh.rustup.rs -sSf | sh -s -- -y --default-toolchain stable --profile minimal"},
            {"test": "cd alacritty\ncargo test"},
            {
                "x11_and_wayland": (
                    "cd alacritty/alacritty\n"
                    'RUSTFLAGS="-D warnings" cargo test --no-default-features --features=wayland\n'
                    'RUSTFLAGS="-D warnings" cargo test --no-default-features --features=x11\n'
                )
            },
        ],
    }
    sh_freebsd = {
        "image": "freebsd/latest",
        "packages": ["cmake", "pkgconf", "rust"],
        "sources": ["https://github.com/alacritty/alacritty"],
        "tasks": [
            {"bsd_only": "cd alacritty/alacritty\ncargo test --no-default-features --features=x11 --release"},
        ],
    }
    facts, gaps = _workflows(
        {},
        (".github/workflows/ci.yml", gh_ci),
        (".builds/linux.yml", sh_linux),
        (".builds/freebsd.yml", sh_freebsd),
    )
    assert gaps == []
    jobs = {job["declared_in"]: job["ubuntu"] for job in facts["ci_jobs"]}
    assert jobs[".builds/freebsd.yml"] is False
    assert jobs[".builds/linux.yml"] is None

    # FreeBSD suite is excluded; Arch Linux Wayland & X11 member suites are both discovered.
    discovered = [(t["root"], t["argv"], t["declared_in"]) for t in facts["tests"]]
    assert discovered == [
        (".", ["cargo", "test"], ".github/workflows/ci.yml#jobs.linux.steps.0"),
        (".", ["cargo", "test", "-p", "alacritty_terminal", "--no-default-features"], ".github/workflows/ci.yml#jobs.linux.steps.1"),
        ("alacritty", ["cargo", "test", "--no-default-features", "--features=wayland"], ".builds/linux.yml#tasks.2"),
        ("alacritty", ["cargo", "test", "--no-default-features", "--features=x11"], ".builds/linux.yml#tasks.2.1"),
    ]
    # Non-Ubuntu Arch package names must never enter Ubuntu APT `prepares` or `packages`.
    assert not facts.get("prepares")
    assert not facts.get("packages")

    # Both SourceHut member suites are preselected alongside workspace & `-p` suites in the Rust observer.
    repo_files = {
        "Cargo.toml": "",
        "alacritty/Cargo.toml": "",
        "alacritty/src/main.rs": "#[test]\nfn bin_test() {}\n",
        "alacritty_terminal/Cargo.toml": "",
        "alacritty_terminal/src/lib.rs": "#[test]\nfn term_test() {}\n",
    }
    record = {
        "units": [
            {"root": ".", "kind": "cargo-crate"},
            {"root": "alacritty", "kind": "cargo-crate"},
            {"root": "alacritty_terminal", "kind": "cargo-crate"},
        ],
        "workspace": [{"tool": "cargo", "root": ".", "members": ["alacritty", "alacritty_terminal"]}],
        **facts,
    }
    options = dynamic.offered(rust_observer, record, sorted(repo_files), repo_files.get)
    picks = dynamic.preselected(options)
    assert len(picks) == 4
    planned = rust_observer.plan(dynamic._planned(record, options, picks), sorted(repo_files), repo_files.get)
    assert len(planned["runs"]) == 4

    wayland_run = next(r for r in planned["runs"] if "--features=wayland" in r["argv"])
    x11_run = next(r for r in planned["runs"] if "--features=x11" in r["argv"])
    for run in (wayland_run, x11_run):
        ci_info = dynamic.ci_steps(record, [run])
        assert ci_info["env"] == {"RUSTFLAGS": "-D warnings"}
        assert ci_info["steps"] == []
        assert any(g["kind"] == "ci_step_not_run" and "archlinux" in g["detail"] for g in ci_info["gaps"])


def test_sourcehut_ubuntu_lts_binds_apt_packages_neutralizes_leading_cd_and_keeps_security_coverage_whole(
    tmp_path: Path,
) -> None:
    sh_ubuntu = {
        "image": "ubuntu/lts",
        "packages": ["libpq-dev", "tesseract-ocr"],
        "sources": ["https://git.sr.ht/~owner/shop.git"],
        "environment": {"SHOP_ENV": "ci"},
        "tasks": [
            {"seed": "cd shop\npython scripts/seed.py"},
            {"test": "cd shop\npytest -q"},
        ],
    }
    suite = {"runner": "pytest", "root": ".", "declared_in": "pyproject.toml"}
    facts, gaps = _workflows({}, (".build.yml", sh_ubuntu), tests=[suite])
    assert gaps == []
    assert [p["name"] for p in facts["packages"] if not p.get("optional")] == ["libpq-dev", "tesseract-ocr"]

    ci_info = dynamic.ci_steps(facts, [suite])
    assert ci_info["env"] == {"SHOP_ENV": "ci"}
    assert [s["declared_in"] for s in ci_info["steps"]] == [".build.yml#packages", ".build.yml#tasks.0"]
    seed_step = ci_info["steps"][1]
    assert seed_step["cwd"] == "."
    assert seed_step["run"] == ":\npython scripts/seed.py"

    # Negative: ambiguous multiple `sources` emits `model_partial` without guessing checkout folder,
    # and `security.coverage.coverage_gaps` treats SourceHut `model_partial` as CI partial (not manifest partial).
    ambiguous = {
        "image": "ubuntu/24.04",
        "sources": ["https://git.sr.ht/~owner/a", "https://git.sr.ht/~owner/b"],
        "tasks": [{"test": "cd a\npytest"}],
    }
    _, amb_gaps = _workflows({}, (".builds/multi.yml", ambiguous), tests=[suite])
    assert len(amb_gaps) == 1 and amb_gaps[0]["kind"] == "model_partial"
    tagged = [{**amb_gaps[0], "source": f"{mercury_ci.NAME}@{mercury_ci.VERSION}"}]
    assert list(coverage_gaps({}, {"gaps": tagged})) == []

    # `mercury_ci.commands` selects Mercury’s YAML reader when only `.builds/*.yml` exists.
    (tmp_path / ".builds").mkdir()
    (tmp_path / ".builds" / "linux.yml").write_text("image: ubuntu/lts\n", encoding="utf-8")
    cmds = mercury_ci.commands(SimpleNamespace(root=tmp_path, inventory=SimpleNamespace(files=[], headers={})))
    assert cmds is not None and len(cmds) == 1
    assert cmds[0]["env"] == mercury_ci.ENV
