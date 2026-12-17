"""Paid opt-in. Run explicitly with modal run tests/modal_live_llm.py --args "tests/live_pilot.py -v"."""
import os

import pytest

import llm_gateway
from daodan.core import delegated_tasks
from daodan.core.delegated_tasks import module_commands


@pytest.mark.live_llm
@pytest.mark.parametrize("profile", ["openrouter-qwen-9b", "openrouter-qwen-27b"])
def test_pilot_planner_schema(profile, tmp_path):
    assert os.environ.get("DAODAN_LIVE_LLM") == "1"
    assert os.environ.get("OPENROUTER_API_KEY")
    engine = llm_gateway.remote_engine(profile, seconds=300, data_dir=tmp_path / "config",
                                       mukade_path=os.environ["DAODAN_MUKADE"])
    result = engine.run({"system": module_commands.SYSTEM, "schema": module_commands.OUTPUT,
                         "schema_name": "commands", "prompt": 'UNIT: {"root":"."}\nEmpty module. No files.'})
    assert result["state"] == "done", result.get("cause")
    valid, reason = delegated_tasks.well_formed(delegated_tasks.answer_of(result["text"]), module_commands.OUTPUT)
    assert valid is not None and not reason, reason
