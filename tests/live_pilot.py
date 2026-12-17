"""Paid opt-in. Run explicitly with modal run tests/modal_live_llm.py --args "tests/live_pilot.py -v"."""
import os

import pytest

import llm_gateway
from daodan.core import delegated_tasks
from daodan.core.delegated_tasks import commands, module_commands


@pytest.mark.live_llm
@pytest.mark.parametrize("profile", ["openrouter-qwen-9b", "openrouter-qwen-27b"])
def test_pilot_planner_keeps_the_declared_suite(profile, tmp_path):
    """Run the actual planner and checker on a small in-memory plan. No project command is executed."""
    assert os.environ.get("DAODAN_LIVE_LLM") == "1"
    assert os.environ.get("OPENROUTER_API_KEY")
    engine = llm_gateway.remote_engine(profile, seconds=300, data_dir=tmp_path / "config",
                                       mukade_path=os.environ["DAODAN_MUKADE"])
    root = tmp_path / "sample"
    root.mkdir()
    (root / "README.md").write_text("Run the required test suite with pytest -q\n", encoding="utf-8")
    (root / "pyproject.toml").write_text('[tool.pytest.ini_options]\naddopts = "-q"\n', encoding="utf-8")
    found = module_commands._found({"tests": [{"root": ".", "runner": "pytest", "args": ["-q"],
                                               "declared_in": "pyproject.toml:1"}]})
    unit = {
        "module": {"root": "."}, "prefix": 0, "roots": ["."], "found": found, "readable": {},
        "nodes": {"tests:0": {"root": ".", "call": ["pytest", "-q"], "premap": "tests:0",
                              "declared_in": "pyproject.toml:1"}},
        "text": ('=== README.md ===\n1| Run the required test suite with pytest -q\n'
                 'UNIT: {"name":"sample","root":"."}\npyproject.toml:1| [tool.pytest.ini_options]\n'
                 'FOUND:\ntests:0 | pytest -q | . | pyproject.toml:1 | base\n'),
    }
    record = delegated_tasks.run(module_commands.TASK, {"modules": {"sample": unit}}, engine, commands.project(root))
    gaps = [gap["kind"] for gap in record["gaps"]]
    assert record["state"] == "ran" and not gaps, gaps
    plan = record["output"]["modules"]["sample"]["plan"]
    assert any(item["type"] == "test" and item["argv"] == ["pytest", "-q"] for item in plan)
