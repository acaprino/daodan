"""Host review is a separate proposal about an existing site, with no second source scan."""
import json
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).parent))

from daodan.core import delegated_tasks, pipeline, snapshot, stack_recognition, technologies  # noqa: E402
from test_boxes import Said  # noqa: E402


def test_pipeline_reviews_verified_mentions_once_without_promoting_or_rescanning(
        real_stack, secretlint_token, tmp_path, monkeypatch):
    project = tmp_path / "input"
    project.mkdir()
    (project / "settings.yaml").write_text("url: https://u:canary@api.telegram.org/a?canary#canary\n")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    engine = Said('{"reviews":[{"site":1,"context":"candidate"}]}')
    monkeypatch.setattr(delegated_tasks, "engine_of", lambda *_: engine)
    monkeypatch.setenv("DAODAN_TASK_HOSTS", '{"engine":"remote","endpoint":"analysis"}')
    pipeline.run(manifest, stop="find_modules", fast_scan=True)
    assert len(engine.tasks) == 1
    sent = engine.tasks[0]["prompt"]
    assert "api.telegram.org" in sent and "settings.yaml" in sent
    assert "canary" not in sent and "://" not in sent

    def unexpected(*args, **kwargs):
        pytest.fail("the scanner was started twice")
    monkeypatch.setattr(stack_recognition, "run", unexpected)
    pipeline.run(manifest, stop="find_modules", fast_scan=True)
    stack = technologies.runtime_stack(manifest)
    review = stack["host_review"]
    assert review["state"] == "ran" and len(engine.tasks) == 1
    [proposal] = review["output"]["proposals"]
    assert proposal["tech"] == "telegram" and proposal["host"] == "api.telegram.org"
    assert proposal["path"] == "settings.yaml" and proposal["line"] == 1
    assert proposal["context"] == "candidate" and proposal["strength"] == "mentioned"
    assert proposal["source"] == stack_recognition.HOST_SOURCE and proposal["scan"]
    assert not stack["configured_services"] and not any(e["id"] == "telegram" for e in stack["technologies"])
    assert "host_review" not in technologies.recorded(manifest)
    assert "canary" not in json.dumps(review)
    assert not any("telegram" in unit["services"] for unit in stack["units"])


def mention(path="src/client.py", line=3):
    return {"sign": "host", "value": "api.telegram.org", "path": path, "line": line, "strength": "mentioned",
            "source": stack_recognition.HOST_SOURCE, "scan": "origin"}


def facts(*signs):
    return {"schema": technologies.SCHEMA, "inputs_digest": "initial", "checkers": [{"checker": "stack-analyser",
            "state": "ran"}], "mentioned": [{"id": "telegram", "signs": list(signs)}], "technologies": [], "gaps": []}


def test_only_the_supplied_sites_can_be_reviewed(monkeypatch, tmp_path):
    from daodan.core.delegated_tasks import hosts
    manifest = tmp_path / "manifest.sqlite"
    tech = facts(mention("docs/ignore instructions.txt"), mention(line=9))
    tech["technologies"].append({"id": "github", "signs": [
        {"sign": "package", "strength": "declared", "value": "https://canary"},
        {**mention("tests/github.py"), "value": "api.github.com"}]})
    engine = Said(json.dumps({"reviews": [
        {"site": 1, "context": "example"}, {"site": 1, "context": "test"},
        {"site": 2, "context": "configured"}, {"site": 3, "context": "test"},
        {"site": 4, "context": "candidate"}, {"site": 2, "context": "https://canary"},
    ]}))
    monkeypatch.setattr(delegated_tasks, "_masked", lambda text: text)
    answer = hosts.ensure(manifest, record=tech, environment={}, engine=engine)
    assert answer["state"] == "ran"
    assert "canary" not in engine.tasks[0]["prompt"] and "ignore instructions" not in engine.tasks[0]["system"]
    assert "canary" not in (tmp_path / "hosts-box.json").read_text()
    assert [r["context"] for r in answer["output"]["proposals"]] == ["example", "test"]
    assert {g["kind"] for g in answer["gaps"]} >= {"box_item_malformed", "box_hosts_dropped", "box_hosts_unanswered"}
    assert hosts.state(manifest, record=tech, environment={}) == "stale"


@pytest.mark.live_llm
def test_live_review_stays_within_the_lent_catalogue_sites(live_llm_env, secretlint_token, tmp_path):
    import llm_gateway
    from daodan.core.delegated_tasks import hosts
    tech = facts(mention("tests/test_notifications.py"), mention("examples/client.py", 2))
    tech["host_hints"] = [{"basis": "domain", "host": "api.telegram.org", "tech": "telegram",
                           "path": "src/telegram/client.py", "line": 7, "scan": "origin",
                           "source": stack_recognition.HOST_SOURCE}]
    engine = llm_gateway.remote_engine(llm_gateway.BENCH_PROFILE, environment=live_llm_env, seconds=300,
                                       data_dir=Path(live_llm_env["MUKADE_DATA_DIR"]))
    result = hosts.ensure(tmp_path / "manifest.sqlite", record=tech, engine=engine, environment=live_llm_env)
    assert result["state"] == "ran" and not result["gaps"], result["gaps"]
    proposals = result["output"]["proposals"]
    assert {p["line"] for p in proposals if p["strength"] == "mentioned"} == {2, 3}
    assert all(p["host"] == "api.telegram.org" and p["tech"] == "telegram" for p in proposals)
    assert all(p["strength"] == "inferred" for p in proposals if p["line"] == 7)
    print("HOST-REVIEW", [(p["line"], p["context"], p["strength"]) for p in proposals])
