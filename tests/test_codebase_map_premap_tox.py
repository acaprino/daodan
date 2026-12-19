"""Unit tests for the native tox pre-map model (`premap.tox`) and Step 7 tox execution (`dynamic.python`, `runner`)."""
from __future__ import annotations

import json
from pathlib import Path
from unittest import mock

import pytest

from daodan.core import container, premap, preparation, snapshot
from daodan.core.dynamic import app, python as dynamic_python, runner
from daodan.core.snapshot_store import open_snapshot


def _context(tmp_path: Path, files: dict[str, str]):
    project = tmp_path / "project"
    for rel, text in files.items():
        target = project / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    store = open_snapshot(manifest)
    return premap.Context(manifest, store)


def test_tox_commands_detects_all_four_config_formats(tmp_path):
    ctx = _context(tmp_path, {
        "a/tox.ini": "[tox]\nenv_list = py313\n[testenv]\ncommands = pytest\n",
        "b/tox.toml": 'env_list = ["py313"]\n[env_run_base]\ncommands = [["pytest"]]\n',
        "c/pyproject.toml": '[project]\nname = "c"\n[tool.tox]\nenv_list = ["py313"]\n',
        "d/setup.cfg": "[metadata]\nname = d\n[tox:tox]\nenvlist = py313\n",
        "plain/pyproject.toml": '[project]\nname = "plain"\n',
    })
    cmds = premap.tox.commands(ctx)
    assert cmds is not None
    cwds = sorted({cmd["cwd"] for cmd in cmds})
    assert cwds == ["a", "b", "c", "d"]
    assert all(cmd["needs"] == ["tox"] and cmd["tool"] == "tox" for cmd in cmds)


def test_tox_read_parses_resolved_envs_and_picks_py313_test_env(tmp_path):
    tox_ini = (
        "[tox]\nenv_list = py310, py312, py313, lint\n"
        "[testenv]\ncommands = pytest\n"
        "[testenv:lint]\ncommands = ruff check .\n"
    )
    ctx = _context(tmp_path, {"tox.ini": tox_ini})
    cmds = premap.tox.commands(ctx)
    cfg_stdout = "\n".join([
        "[testenv:py310]",
        "commands = pytest",
        "base_python = py310",
        "[testenv:py312]",
        "commands = pytest",
        "deps =",
        "  pytest>=8",
        "base_python = py312",
        "[testenv:py313]",
        "commands = pytest -q",
        "deps =",
        "  pytest>=8",
        "extras = dev",
        "base_python = py313",
        "[testenv:lint]",
        "commands = ruff check .",
        "base_python = py313",
    ])
    results = [
        {"returncode": 0, "stdout": "py310\npy312\npy313\nlint\n", "stderr": ""},
        {"returncode": 0, "stdout": cfg_stdout, "stderr": ""},
    ]
    out = premap.tox.read(ctx, cmds, results)
    assert not out["gaps"]
    [listing] = out["facts"]["command_files"]
    assert listing["path"] == "tox.ini"
    by_name = {node["name"]: node for node in listing["nodes"]}
    assert set(by_name) == {"py310", "py312", "py313", "lint"}
    assert by_name["py313"]["call"] == ["tox", "run", "-e", "py313"]
    assert by_name["py313"]["by"] == "tool"
    assert by_name["lint"]["line"] == 5

    [test] = out["facts"]["tests"]
    assert test["runner"] == "tox"
    assert test["argv"] == ["tox", "run", "-e", "py313"]
    assert test["declared_in"] == "tox.ini#testenv:py313"
    assert test["deps"] == {"declared_in": "tox.ini#testenv:py313", "requirements": ["pytest>=8"], "extras": ["dev"]}


def test_tox_read_skips_tests_when_only_older_python_envs_exist(tmp_path):
    ctx = _context(tmp_path, {"tox.ini": "[testenv:py310]\ncommands = pytest\n"})
    cmds = premap.tox.commands(ctx)
    results = [
        {"returncode": 0, "stdout": "py310\n", "stderr": ""},
        {"returncode": 0, "stdout": "[testenv:py310]\ncommands = pytest\nbase_python = py310\n", "stderr": ""},
    ]
    out = premap.tox.read(ctx, cmds, results)
    assert "tests" not in out["facts"]
    assert len(out["facts"]["command_files"][0]["nodes"]) == 1


def test_tox_never_picks_an_environment_whose_dotted_python_is_below_3_12(tmp_path):
    ctx = _context(tmp_path, {"tox.ini": "[testenv:unit]\ncommands = pytest\n"})
    cmds = premap.tox.commands(ctx)
    cfg_stdout = ("[testenv:unit]\ncommands = pytest\nbase_python = python3.11\n"
                  "[testenv:legacy]\ncommands = pytest\nbase_python = py3.10\n"
                  "[testenv:modern]\ncommands = pytest\nbase_python = python3.13\n")
    out = premap.tox.read(ctx, cmds, [{"returncode": 0, "stdout": "unit\nlegacy\nmodern\n", "stderr": ""},
                                      {"returncode": 0, "stdout": cfg_stdout, "stderr": ""}])
    [test] = out["facts"]["tests"]
    assert test["argv"] == ["tox", "run", "-e", "modern"]
    # the `base_python` tox 4.67 prints for these names: no 3.12 or later beside them, so no tox test at all
    for env, spec in (("3.11", "3.11"), ("cpython-3.11", "3.11"), ("pypy-3.10", "pypy3.10"), ("pypy310", "pypy310")):
        out = premap.tox.read(ctx, cmds, [{"returncode": 0, "stdout": f"{env}\n", "stderr": ""},
                                          {"returncode": 0, "stdout": f"[testenv:{env}]\ncommands = pytest\n"
                                                                      f"base_python = {spec}\n", "stderr": ""}])
        assert "tests" not in out["facts"], env


def test_tox_output_that_is_no_ini_is_a_gap_by_its_line_never_its_text(tmp_path):
    ctx = _context(tmp_path, {"tox.ini": "[testenv]\nset_env = TOKEN=hunter2-s3cret\ncommands = pytest\n"})
    cmds = premap.tox.commands(ctx)
    cfg_stdout = "[testenv:py313]\ncommands = pytest\nTOKEN hunter2-s3cret\n"
    out = premap.tox.read(ctx, cmds, [{"returncode": 0, "stdout": "py313\n", "stderr": ""},
                                      {"returncode": 0, "stdout": cfg_stdout, "stderr": ""}])
    [gap] = out["gaps"]
    assert (gap["kind"], gap["cause"]) == ("model_failed", "invalid tox output") and "line 3" in gap["detail"]
    assert "hunter2" not in str(gap)


def test_tox_read_records_model_failed_gap(tmp_path):
    ctx = _context(tmp_path, {"tox.toml": 'env_list = ["py313"]\n'})
    cmds = premap.tox.commands(ctx)
    results = [
        {"returncode": 1, "stdout": "", "stderr": "broken"},
        {"returncode": 1, "stdout": "", "stderr": "invalid tox.toml"},
    ]
    out = premap.tox.read(ctx, cmds, results)
    assert not out["facts"]
    assert out["gaps"][0]["kind"] == "model_failed" and out["gaps"][0]["path"] == "tox.toml"


def test_tox_read_says_an_unreadable_config_output_by_its_line_never_its_text(tmp_path):
    """configparser quotes each line it cannot read, and `tox config` prints the resolved `set_env` and `commands`:
    the gap says the line (`build_units.parse_error`), as the other parser-message sites do."""
    from secret_formats import BY_NAME

    token = BY_NAME["github-classic-pat"].value("tox-config")
    ctx = _context(tmp_path, {"tox.ini": "[testenv]\ncommands = pytest\n"})
    cmds = premap.tox.commands(ctx)
    for stdout, line in ((f"[testenv:py313]\nset_env =\n  CI=1\n{token}\ncommands = pytest\n", 4),
                         (f"{token}\n[testenv:py313]\ncommands = pytest\n", 1)):
        results = [{"returncode": 0, "stdout": "py313\n", "stderr": ""},
                   {"returncode": 0, "stdout": stdout, "stderr": ""}]
        out = premap.tox.read(ctx, cmds, results)
        [gap] = out["gaps"]
        assert token not in repr(out)
        assert (gap["kind"], gap["cause"]) == ("model_failed", "invalid tox output")
        assert gap["detail"] == f"tox config output: invalid INI on line {line}"


def test_a_failed_tox_config_s_words_are_checked_where_the_pre_map_keeps_them(tmp_path):
    """`tox config` prints the resolved `set_env`, and a run with no private value brings its streams back as printed
    for the readers (`container.RunOutput`): the end of what it said when it failed reaches the gap, which the pre-map
    checks before it keeps it (`premap._run`), as every source's words and failure."""
    from secret_formats import BY_NAME

    token = BY_NAME["github-classic-pat"].value("tox-config-failed")
    ctx = _context(tmp_path, {"tox.ini": "[testenv]\ncommands = pytest\n"})
    said = f"ERROR: set_env TOKEN={token} could not be resolved\n"

    def runner(commands):
        return [{"returncode": 0, "stdout": "py313\n", "stderr": "", "root": str(tmp_path)},
                {"returncode": 1, "stdout": "", "stderr": said, "root": str(tmp_path)}]

    status, _, gaps = premap._run(premap.tox, ctx, runner)
    [gap] = gaps
    assert token not in repr((status, gaps))
    assert (gap["kind"], gap["cause"], gap["source"]) == ("model_failed", "tox config failed", premap.label(premap.tox))
    assert gap["detail"].startswith("tox config failed (status 1): ERROR: set_env TOKEN=")
    assert gap["detail"].endswith(" could not be resolved") and len(gap["detail"]) == len(
        f"tox config failed (status 1): {said.strip()}")

    def failing(commands):
        raise RuntimeError(f"the tox setup failed: {said}")

    status, _, [gap] = premap._run(premap.tox, ctx, failing)
    assert token not in repr((status, gap))
    assert (status["state"], gap["kind"]) == ("failed", "source_failed")
    assert status["reason"].startswith("RuntimeError: the tox setup failed: ERROR: set_env TOKEN=")


@pytest.mark.parametrize("cut", [1, 4, 20])
def test_a_token_that_the_gap_s_cut_falls_in_is_masked_whole(tmp_path, cut):
    """The gap keeps the last 400 characters of what `tox config` printed. A cut inside a token leaves a part of it that
    no rule reads, so the source checks the whole output before it cuts it (`analysis_services.quoted`)."""
    from secret_formats import BY_NAME

    token = BY_NAME["github-classic-pat"].value(f"tox-cut/{cut}")
    tail = " could not be resolved"
    said = "ERROR: " + "w" * 600 + " TOKEN=" + token + tail + "." * (400 - len(token) + cut - len(tail)) + "\n"
    assert said.strip()[-400:].startswith(token[cut:])
    ctx = _context(tmp_path, {"tox.ini": "[testenv]\ncommands = pytest\n"})

    def runner(commands):
        return [{"returncode": 0, "stdout": "py313\n", "stderr": "", "root": str(tmp_path)},
                {"returncode": 1, "stdout": "", "stderr": said, "root": str(tmp_path)}]

    status, _, [gap] = premap._run(premap.tox, ctx, runner)
    assert token[cut:][:24] not in repr((status, gap)) and token[-12:] not in repr((status, gap))
    assert gap["detail"].startswith("tox config failed (status 1): " + "*" * (len(token) - cut) + tail)


def test_a_tox_config_that_fails_with_no_error_output_never_puts_its_output_in_the_gap(tmp_path):
    """tox printed the sections it resolved, a `set_env` value among them, and no error: the gap counts those lines."""
    ctx = _context(tmp_path, {"tox.ini": "[testenv]\nset_env = TOKEN=hunter2-s3cret\ncommands = pytest\n"})
    cmds = premap.tox.commands(ctx)
    out = premap.tox.read(ctx, cmds, [{"returncode": 0, "stdout": "py313\n", "stderr": ""},
                                      {"returncode": 1, "stdout": "[testenv:py313]\nset_env = TOKEN=hunter2-s3cret\n",
                                       "stderr": ""}])
    [gap] = out["gaps"]
    assert (gap["cause"], gap["detail"]) == ("tox config failed",
                                             "tox config failed (status 1): no error output, 2 lines of output")
    assert "hunter2" not in str(gap)


def test_dynamic_python_plans_and_scripts_tox_runs():
    # Standalone tox entry runs directly with --notest in prepare and pass_env in execute.
    record = {
        "units": [{"root": ".", "kind": "python-project", "name": "demo"}],
        "tests": [{"root": ".", "runner": "tox", "argv": ["tox", "run", "-e", "py313"],
                   "declared_in": "tox.ini#testenv:py313", "args": []}],
        "toolchains": [],
    }
    planned = dynamic_python.plan(record, ["tox.ini", "src/demo.py"], lambda _: "")
    assert len(planned["runs"]) == 1
    assert planned["runs"][0]["runner"] == "tox" and planned["runs"][0]["tox_env"] == "py313"
    assert not planned["gaps"]

    prepare, execute, needs = dynamic_python.scripts(planned)
    assert "tox run --workdir" in prepare and "--notest" in prepare
    assert "toxrun 0 ." in execute and "--skip-pkg-install" in execute
    assert "testenv.pass_env+=PYTHONPATH" in execute and "testenv.pass_env+=DYN_OUT" in execute
    assert "-x testenv.pass_env+=PYTHON_CPU_COUNT,PYTEST_XDIST_AUTO_NUM_WORKERS" in execute  # the run's worker caps
    assert needs["tools"] is not None and any("tox==" in line for line in needs["tools"]["lines"])


def test_dynamic_python_prefers_tox_over_pytest_with_unexpanded_tox_deps():
    record = {
        "units": [{"root": ".", "kind": "python-project", "name": "demo"}],
        "tests": [
            {"root": ".", "runner": "pytest", "declared_in": "tox.ini#pytest", "args": [],
             "deps": {"declared_in": "tox.ini#testenv", "requirements": ["py313: pytest>=8", "{env:EXTRA}"]}},
            {"root": ".", "runner": "tox", "argv": ["tox", "run", "-e", "py313"],
             "declared_in": "tox.ini#testenv:py313", "args": []},
        ],
        "toolchains": [],
    }
    planned = dynamic_python.plan(record, ["tox.ini"], lambda _: "")
    assert [r["runner"] for r in planned["runs"]] == ["tox"]
    assert not any(g["kind"] == "test_dependencies_not_installed" for g in planned["gaps"])


def test_dynamic_runner_supports_tox_starts(tmp_path):
    from test_codebase_map_dynamic_javascript import Played

    project = tmp_path / "proj"
    project.mkdir()
    (project / "tox.ini").write_text("[testenv:serve]\ncommands = python -m http.server 8000\n", encoding="utf-8")
    entry = {"root": ".", "runner": "tox", "argv": ["tox", "run", "-e", "serve"], "declared_in": "tox.ini#testenv:serve",
             "mode": "dev", "port": 8000, "needs_build": False, "surface": "web"}
    assert runner.family(entry, {}) == "tox"
    planned = app.plan({"starts": [entry], "units": [], "toolchains": []}, project=project)
    assert len(planned["apps"]) == 1 and not planned["gaps"]
    own = runner.restored(project, planned)
    assert any("tox==" in line for line in own["setup"])
    assert any("--notest" in line and "-e serve" in line for line in own["lines"])
    _, execute = runner.build_scripts(planned, [], own)
    assert "TOX_WORK_DIR=" in execute and "TOX_SKIP_PKG_INSTALL=1" in execute
    # What tox runs are Python's tools: the module gets Python's worker caps, and tox passes them to its commands.
    assert "TOX_OVERRIDE=testenv.pass_env+=PYTHON_CPU_COUNT,PYTEST_XDIST_AUTO_NUM_WORKERS" in execute
    played = Played({"app-0.json": json.dumps({"state": "ready", "address": "http://localhost:8000/", "port": 8000,
                                               "seconds": 1, "stopped": "term", "left": [], "tail": ""})},
                    {"execute.log": "DAODAN-APP 0 exit 0 4\n"})
    with mock.patch.object(container, "run_in_container", played), \
            mock.patch.object(container, "free_memory", return_value=64 * 2**30), \
            mock.patch.object(preparation, "fetched", lambda url, digest, name: Path(name)):
        app.observe(project, planned, tmp_path / "runs")
    assert {"PYTHON_CPU_COUNT", "PYTEST_XDIST_AUTO_NUM_WORKERS"} <= set(played.given["workers"]["variables"])


def test_tox_needed_only_by_the_tests_is_prepared_per_module(tmp_path):
    from daodan.core.preparation import base, tox

    planned = {"apps": [
        {"root": root, "runner": "node", "family": "node", "argv": ["node", "server.js"],
         "verify": [{"root": root, "runner": "tox", "argv": ["tox", "run", "-e", "unit"], "path": "tox.ini"}]}
        for root in ("api", "ui")
    ]}
    own = runner.restored(tmp_path, planned)
    _, execute = runner.build_scripts(planned, [], own)
    assert any("tox==" in line for line in own["setup"])
    assert tox.workdir("api") != tox.workdir("ui")
    for root in ("api", "ui"):
        assert any(f"--workdir {tox.workdir(root)} -e unit --notest" in line for line in own["lines"])
        assert f"export TOX_WORK_DIR={tox.workdir(root)}" in execute
        marker = base.failure_marker("tox", root)
        assert any(f"touch {marker}" in line for line in own["lines"]) and f"test ! -f {marker}" in execute


def test_resolved_tox_deps_augment_the_direct_runner_only_when_the_command_runs_it(tmp_path):
    ctx = _context(tmp_path, {"tox.ini": "[testenv]\ncommands = pytest\ndeps = {env:LIB}\n",
                              "pytest.ini": "[pytest]\n"})
    ctx.stated = premap.python_tests.run(ctx)["facts"]
    resolved = ("[testenv:py313]\ncommands = echo 'python -m pytest'\ndeps = wrong\n"
                "[testenv:py312]\ncommands = coverage run -m pytest tests\n"
                "deps = pytest-cov\nextras = cli,test\ndependency_groups = dev\n")
    answers = [{"returncode": 0, "stdout": text, "stderr": ""} for text in ("py313\npy312\n", resolved)]
    out = premap.tox.read(ctx, premap.tox.commands(ctx), answers)
    tests = {entry["runner"]: entry for entry in out["facts"]["tests"]}
    assert tests["tox"]["argv"] == ["tox", "run", "-e", "py312"]
    assert tests["pytest"]["deps"] == tests["tox"]["deps"] == {
        "declared_in": "tox.ini#testenv:py312", "requirements": ["pytest-cov"],
        "extras": ["cli", "test"], "groups": ["dev"]}


def test_malformed_tox_commands_explain_why_the_runner_is_unknown(tmp_path):
    ctx = _context(tmp_path, {"tox.ini": "[testenv]\ncommands = pytest\n"})
    answers = [{"returncode": 0, "stdout": text, "stderr": ""}
               for text in ("py313\n", "[testenv:py313]\ncommands = pytest 'missing\n")]
    out = premap.tox.read(ctx, premap.tox.commands(ctx), answers)
    assert "tests" not in out["facts"]
    assert any(gap["kind"] == "model_failed" and gap["cause"] and "command quoting" in gap["remedy"] for gap in out["gaps"])


def test_a_nested_command_is_not_the_tox_runner(tmp_path):
    ctx = _context(tmp_path, {"tox.ini": "[testenv]\ncommands = echo $(pytest)\n"})
    answers = [{"returncode": 0, "stdout": text, "stderr": ""}
               for text in ("py313\n", "[testenv:py313]\ncommands = echo $(pytest)\n")]
    out = premap.tox.read(ctx, premap.tox.commands(ctx), answers)
    assert "tests" not in out["facts"]
    assert any(gap["cause"] == "invalid tox command" and gap["remedy"]
               for gap in out["gaps"] if gap["kind"] == "model_failed")
