"""Paid opt-in. Run explicitly with modal run tests/modal_live_llm.py --args "tests/live_pilot.py -v"."""
import os

import pytest

import llm_gateway
from daodan.core import delegated_tasks
from daodan.core.delegated_tasks import commands, module_commands, module_graph


def _reason(gap):
    """Keep the checker's reason on this synthetic project, without logging raw gateway responses."""
    detail = gap.get("detail") or ""
    if gap["kind"] in ("box_commands_dropped", "box_read_dropped"):
        return f"{gap['kind']} ({detail})"
    if gap["kind"] == "box_engine_failed":
        for marker in ("--schema root type", "output limit", "timed out", "rate limit"):
            if marker in detail:
                return f"box_engine_failed ({marker})"
    return gap["kind"]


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
    project = commands.project(root)
    found = module_commands._found({"tests": [{"root": ".", "runner": "pytest", "args": ["-q"],
                                               "declared_in": "pyproject.toml:1"}]})
    suite = module_commands.item("test", ".", runner="pytest", argv=["pytest", "-q"], declared_in="pyproject.toml:1")
    marked, other = module_commands._placed({"base:0": suite}, found)
    assert not other
    module = {"name": "sample", "root": "."}
    evidence = module_commands._evidence({"evidence": [{"path": "pyproject.toml", "line": 1}]}, project.text)
    sizes = {path: (root / path).stat().st_size for path in project.files}
    around = module_commands._around(["."], {".": ["README.md"]}, {}, sizes, project.text, module_commands.CALL_CHARS)
    text, nodes, _ = module_graph.text("sample", module_commands._meta(module, [], {}), evidence, [], marked,
                                       {"nodes": [], "edges": []}, {}, [], module_commands.CALL_CHARS - around["prefix"])
    # As in prepared(), the README is given whole. The manifest has no command nodes and may be requested once.
    manifests = module_commands._manifests(sizes, {"pyproject.toml"}, set())
    assert set(manifests) == {"pyproject.toml"}
    text += "\nMANIFESTS:" + "".join(f"\n {path} {size}" for path, size in manifests.items())
    unit = {"module": module, "prefix": around["prefix"], "roots": ["."], "found": found,
            "readable": dict.fromkeys(manifests, True), "nodes": nodes, "text": around["text"] + text}
    record = delegated_tasks.run(module_commands.TASK, {"modules": {"sample": unit}}, engine, project)
    gaps = [_reason(gap) for gap in record["gaps"]]
    assert record["state"] == "ran", gaps
    plan = record["output"]["modules"]["sample"]["plan"]
    suites = sum(item["type"] == "test" and item["argv"] == ["pytest", "-q"] for item in plan)
    print(f"{profile}: declared suites kept={suites}, gaps={gaps}")
    assert suites and not gaps, gaps
