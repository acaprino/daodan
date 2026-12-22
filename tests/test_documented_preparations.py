"""Local setup scripts mentioned in documentation are offers for a single folder."""
from pathlib import Path

from daodan.core import dynamic, premap, snapshot
from daodan.core.dynamic import runner


def read(folder: Path, script="python -m example.download\n"):
    project = folder / "project"
    files = {
        "README.md": "# Setup\n\n    sh scripts/fetch.sh\n",
        "scripts/fetch.sh": script,
        "client/Readme.md": "Prepare fixtures\n\n```bash\nbash ./tools/prepare.sh\n```\n",
        "client/tools/prepare.sh": "node tools/prepare.js\n",
        "client/tools/prepare.js": "console.log('example')\n",
        "client/package.json": '{"name":"web", "scripts":{"start":"node app.js"}}',
        "client/app.js": "",
        "pytest.ini": "[pytest]\n",
        "test_sample.py": "def test_one(): pass\n",
        "other/README.md": ("sh local.sh\n\n    sh ../scripts/fetch.sh\n\n"
                            "Text\n\n    sh missing.sh\n\nText\n\n    sh local.sh && echo other\n\n"
                            "Text\n\n    sh $FILE\n\nText\n\n    sh /local.sh\n\n"
                            "Text\n\n    sh -c 'sh local.sh'\n\nText\n\n    sh local.sh > output\n\n"
                            "Text\n\n    sh local.sh\n    echo next\n\nText\n\n    sh -option.sh\n\n"
                            "Text\n\n    sh local.sh | grep status\n\nText\n\n    sh $(echo local.sh)\n"),
        "other/-option.sh": "#!/bin/sh\n",
        "other/local.sh": "echo test\n",
    }
    for place, content in files.items():
        path = project / place
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    manifest = folder / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    return premap.write(manifest)


def test_only_literal_local_scripts_in_code_blocks_are_offered(tmp_path):
    record = read(tmp_path)
    offers = {step["cwd"]: step for step in record.get("ci_steps", [])}
    assert set(offers) == {".", "client"}
    assert offers["."]["run"] == "sh scripts/fetch.sh" and offers["."]["site"] == "README.md:3"
    assert offers["client"]["run"] == "bash ./tools/prepare.sh" and offers["client"]["site"] == "client/Readme.md:4"
    assert len(record["ci_steps"]) == len(record["prepares"]) == 2
    assert all(one["optional"] for one in record["prepares"])
    for root, step in offers.items():
        assert step["optional"]
        for kind in ("starts", "tests"):
            [option] = dynamic.variables_of(record, None, kind, root)["ci_steps"]
            assert not option["preselected"] and not option["chosen"]
    assert dynamic.ci_steps(record, record["tests"])["steps"] == []


def test_changing_the_script_invalidates_its_selection(tmp_path):
    first = read(tmp_path / "one")
    changed = read(tmp_path / "two", "python -m different.prepare\n")
    [site] = [s["declared_in"] for s in first.get("ci_steps", []) if s["cwd"] == "."]
    app = {"root": "."}
    selected = [{"kind": "starts", "root": ".", "ci_steps": [site]}]
    assert not runner.beside(first, [app])["steps"]
    assert [step["run"] for step in runner.beside(first, [app], choices=selected)["steps"]] == ["sh scripts/fetch.sh"]
    assert not runner.beside(changed, [app], choices=selected)["steps"]
    assert not runner.beside(first, [{"root": "client"}], choices=selected)["steps"]


def test_a_link_outside_the_snapshot_is_not_a_local_script(tmp_path):
    project = tmp_path / "project"
    project.mkdir()
    (project / "README.md").write_text("# Setup\n\n    bash setup.sh\n")
    target = tmp_path / "outside.sh"
    target.write_text("echo outside\n")
    try:
        (project / "setup.sh").symlink_to(target)
    except OSError:
        import pytest
        pytest.skip("symlinks unavailable")
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest)
    assert not record.get("ci_steps") and not record.get("prepares")
