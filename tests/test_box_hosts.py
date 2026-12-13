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
