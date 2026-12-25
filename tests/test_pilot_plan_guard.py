"""Offline static guard for the five pilot projects and recurring toolchain/suite regressions (< 2 s in Verify).

Catches dropped portable pilot suites, wrong uv/Python version selection (R-0019), JVM pre-map/Gradle wrapper
default regressions (R-0017), Django `coverage run` unwrapping, and pilot profile/label drift before Modal
minutes are spent.
"""
from __future__ import annotations

import csv
import importlib.util
import json
import sys
from pathlib import Path

from daodan.core import container_runner, preparation
from daodan.core.dynamic import module_runtime, python as python_observer, rust as rust_observer
from daodan.core.preparation import jvm

ROOT = Path(__file__).resolve().parents[1]
RUNTIME_BENCH = ROOT / "benchmarks" / "module-runtime"


def _load_module(name: str, path: Path):
    """Load a benchmark script without polluting `sys.path` permanently."""
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(path.parent))
    try:
        spec.loader.exec_module(module)
    finally:
        if sys.path and sys.path[0] == str(path.parent):
            sys.path.pop(0)
    return module


def test_all_five_pilot_targets_resolve_uniquely_against_pinned_examples() -> None:
    """Every frozen pilot label resolves 1-to-1 against `examples/<case>/commands.json` at the pinned revision."""
    pilot_targets = _load_module("daodan_guard_pilot_targets", RUNTIME_BENCH / "pilot_targets.py")
    with (ROOT / "benchmarks" / "minimum-product" / "cases.tsv").open(encoding="utf-8") as handle:
        pins = {row["case"]: row["commit"] for row in csv.DictReader(handle, delimiter="\t")}

    assert set(pilot_targets.PROJECTS) == {"normcap", "healthchecks", "paperless-ngx", "alacritty", "lldap"}
    for case in pilot_targets.PROJECTS:
        folder = ROOT / "examples" / case
        source = json.loads((folder / "source.json").read_text(encoding="utf-8"))
        commands = json.loads((folder / "commands.json").read_text(encoding="utf-8"))
        assert source["commit"] == pins[case], f"{case}: source.json pin drifted from cases.tsv"
        resolved = pilot_targets.resolve(case, source["commit"], commands)
        assert resolved, f"{case}: no frozen pilot labels resolved"
        assert len(resolved) == len(set(resolved.values())), f"{case}: duplicate command match"


def test_pilot_base_profile_keeps_llm_and_planner_disabled() -> None:
    """The `base-1` automatic pilot profile must never enable paid LLM discovery, planner, or correction rounds."""
    pilot = _load_module("daodan_guard_pilot", RUNTIME_BENCH / "pilot.py")
    assert set(pilot.PROJECTS.split(",")) == {"normcap", "healthchecks", "paperless-ngx", "alacritty", "lldap"}
    env = pilot.environment("base-1", "both", "3", 5)
    assert env["KIRI_CORPUS_LLM"] == "0"
    assert env["KIRI_PLANNER"] == "0"
    assert env["KIRI_SKILLS"] == "off"
    assert env["KIRI_CORRECT"] == "0"
    assert env["KIRI_VERIFY"] == "1"
    assert env["KIRI_AUTO_APPROVE"] == "1"


def test_cargo_workspace_plan_keeps_portable_member_suites_beside_workspace_run() -> None:
    """Cargo workspace planning keeps portable package-targeted suites (e.g. `alacritty_terminal`) alongside the
    workspace run instead of silently dropping them."""
    record = {
        "units": [
            {"root": ".", "kind": "cargo-crate"},
            {"root": "alacritty", "kind": "cargo-crate"},
            {"root": "alacritty_terminal", "kind": "cargo-crate"},
        ],
        "workspace": [{"tool": "cargo", "root": ".", "members": ["alacritty", "alacritty_terminal"]}],
        "tests": [
            {
                "root": ".",
                "runner": "cargo test",
                "argv": ["cargo", "test", "--release"],
                "declared_in": ".github/workflows/release.yml#jobs.test.steps.2",
            },
            {
                "root": ".",
                "runner": "cargo test",
                "argv": ["cargo", "test", "-p", "alacritty_terminal", "--no-default-features"],
                "declared_in": ".github/workflows/ci.yml#jobs.test.steps.4",
            },
        ],
    }
    files = ["Cargo.toml", "alacritty/src/main.rs", "alacritty_terminal/src/lib.rs"]
    sources = {"alacritty_terminal/src/lib.rs": "#[test]\nfn portable_unit() {}\n"}

    planned = rust_observer.plan(record, files, lambda rel: sources.get(rel, ""))
    argvs = [run["argv"] for run in planned["runs"]]
    assert ["cargo", "test", "--release"] in argvs, argvs
    assert ["cargo", "test", "-p", "alacritty_terminal", "--no-default-features"] in argvs, argvs
    assert planned["gaps"] == []


def test_uv_lock_python_range_is_honored_and_never_falls_back_to_unbounded_latest() -> None:
    """R-0019 guard: a `uv.lock` Python constraint (e.g. `paperless-ngx` `>=3.10, <3.15`) keeps its range in the
    Python observer plan and preparation script, never falling back to `python@latest`."""
    record = {
        "tests": [{"root": ".", "runner": "pytest", "declared_in": "pyproject.toml#tool.pytest.ini_options", "args": []}],
        "toolchains": [{"tool": "python", "version": ">=3.10", "declared_in": "pyproject.toml"}],
    }
    texts = {
        "pyproject.toml": '[project]\nname = "paperless"\nrequires-python = ">=3.10"\n',
        "uv.lock": 'version = 1\nrequires-python = ">=3.10, <3.15"\n',
    }
    planned = python_observer.plan(record, ["pyproject.toml", "uv.lock", "tests/test_api.py"], lambda rel: texts.get(rel, ""))
    prepare, _execute, _meta = python_observer.scripts(planned)

    assert planned["gaps"] == []
    [run] = planned["runs"]
    assert run["manager"] == "uv"
    assert [item["version"] for item in run.get("toolchains", ())] == [">=3.10, <3.15"]
    assert "DAODAN-MISSING python@latest" not in prepare


def test_django_coverage_and_plain_manage_py_suites_stay_planned_and_unwrapped() -> None:
    """Healthchecks / 32bf9b06f guard: `coverage run ... manage.py test` unwraps cleanly to `manage.py test`
    under the module Python in both the Python observer and module_runtime verify gate."""
    cov_test = {
        "root": ".",
        "runner": "django test",
        "argv": ["coverage", "run", "--omit=*/tests/*,*/migrations/*", "--source=hc", "manage.py", "test"],
        "declared_in": ".github/workflows/coverage.yml#jobs.test.steps.3",
        "source": "ci",
    }
    plain_test = {
        "root": ".",
        "runner": "django test",
        "argv": ["python", "manage.py", "test"],
        "declared_in": ".github/workflows/tests.yml#jobs.test.steps.5",
        "source": "ci",
    }

    assert python_observer.invocation(cov_test) == {"argv": ["manage.py", "test"]}
    assert python_observer.invocation(plain_test) == {"argv": ["python", "manage.py", "test"], "script": True}
    verify_runs = module_runtime.tests({"tests": [cov_test]}, {"root": ".", "family": "python"})
    assert [row["argv"] for row in verify_runs] == [["python3", "manage.py", "test"]]


def test_premap_and_gradle_wrapper_keep_bundled_temurin_17_instead_of_java_latest() -> None:
    """R-0017 guard: Gradle/Maven pre-map without an explicit `java` toolchain unpacks bundled Temurin 17
    rather than `mise latest java`, and pinned Gradle wrappers stay on bundled Temurin 17 without leaking
    into sibling Maven builds."""
    for tool in ("gradle", "maven"):
        first, files, _hosts, gaps, _tools = container_runner.plan(
            tool, [{"tool": tool, "argv": [tool, "--version"], "cwd": "."}], stated=[]
        )
        setup_script = first["argv"][2]
        assert preparation.UNPACK_JDK in setup_script, tool
        assert "latest java" not in setup_script, tool
        assert any(item[2] == container_runner.JDK[2] for item in files), tool
        assert gaps == []

    gradle_wrapper = [
        {"tool": "gradle", "version": "9.5.0", "declared_in": "gradle/wrapper/gradle-wrapper.properties#distributionUrl"}
    ]
    assert jvm.default_java(gradle_wrapper) == "bundled"
    assert "latest java" not in "\n".join(jvm.jdks(None, gradle_wrapper)["lines"])
    assert jvm.for_tool(gradle_wrapper, "maven") == []
