"""Installations attached to a module. Real project code runs only in Kiri."""
import json
import os
import subprocess
from pathlib import Path

import pytest

from daodan.core import container, container_runner, dynamic, egress, preparation, premap, snapshot
from daodan.core.delegated_tasks import commands
from daodan.core.dynamic import app, recipe
from daodan.core.premap import mercury_ci
from daodan.core.preparation import system_packages

WORKFLOW = ".github/workflows/tests.yml"
TEST = {"runner": "pytest", "root": ".", "declared_in": "pyproject.toml"}


def workflow(steps, *, tests=(TEST,), runs_on="ubuntu-latest"):
    # The fixture stands in for workflow_linux.mjs. A resolved step also needs a resolved job.
    doc = {"jobs": {"check": {"runs-on": runs_on, "daodanUbuntu": True, "steps": steps}}}
    facts, gaps = mercury_ci._workflows({"returncode": 0, "stdout": f"{WORKFLOW}\n{json.dumps(doc)}\n",
                                      "stderr": ""}, lambda _: None, list(tests))
    return {"tests": list(tests), "gaps": gaps, **facts}


def test_mixed_install_before_a_test_reaches_the_start_and_observer_once():
    record = workflow([{"daodanUbuntu": True, "run": "sudo apt-get update -qq\n"
                        "sudo apt-get install -y libcurl4-openssl-dev libpython3-dev libssl-dev\nuv sync"},
                       {"daodanUbuntu": True, "run": "pytest"}])
    [step] = dynamic.ci_steps(record, [TEST])["steps"]
    assert step["packages"] == ["libcurl4-openssl-dev", "libpython3-dev", "libssl-dev"]
    assert step["run"] == ":\n:\nuv sync"
    assert recipe.Needs(record).together([{"root": "."}])["steps"] == [step]
    assert recipe.Needs(record, choices=[{"kind": "starts", "root": ".", "ci_steps": []}]).together([{"root": "."}])["steps"] == []
    assert dynamic.ci_steps(record, [{"declared_in": "other"}])["steps"] == []
    assert "apt-get" not in step["run"]
    assert [entry["argv"] for entry in commands.declared(record)["prepares"]] == [
        ["apt-get", "install", *step["packages"]], ["uv", "sync"]]


def test_a_job_on_another_ubuntu_release_runs_its_whole_step_and_names_the_release():
    """The job runs on `ubuntu-26.04`; one step installs three libraries with APT and the tests' tools with pip.
    Correct: the names go to the preparation, where dpkg checks each on Ubuntu 24.04; the pip lines stay in the step;
    the step's name says the CI's release, so a name the image lacks fails beside it."""
    steps = [{"daodanUbuntu": True, "name": "Install Dependencies", "run": "sudo apt-get update -qq\n"
              "sudo apt-get install -y libcurl4-openssl-dev libpython3-dev libssl-dev\n"
              "pip install -r requirements.txt\npip install coverage coveralls"},
             {"daodanUbuntu": True, "run": "pytest"}]
    record = workflow(steps, runs_on="ubuntu-26.04")
    plan = dynamic.ci_steps(record, [TEST])
    [step] = plan["steps"]
    assert step["packages"] == ["libcurl4-openssl-dev", "libpython3-dev", "libssl-dev"]
    assert step["run"] == ":\n:\npip install -r requirements.txt\npip install coverage coveralls"
    assert "ubuntu-26.04" in step["name"] and record["gaps"] == [] and plan["gaps"] == []
    [failed] = dynamic._step_gaps([{"declared_in": step["declared_in"], "name": step["name"], "outcome": "exited",
                                    "exit_code": 1, "cause": "APT could not install libssl-dev"}])
    assert failed["kind"] == "ci_step_failed" and "ubuntu-26.04" in failed["detail"]
    # the image's own release needs no word
    [same] = dynamic.ci_steps(workflow(steps), [TEST])["steps"]
    assert same["packages"] == step["packages"] and same["run"] == step["run"] and "ubuntu" not in same["name"]


def test_another_ubuntu_release_does_not_lift_an_install_over_the_command_before_it():
    """The order guard is the image's own: a PPA added first may be the only source of the name."""
    record = workflow([{"daodanUbuntu": True, "run": run} for run in (
        "sudo add-apt-repository -y ppa:team/tools", "sudo apt-get install -y custom-tool", "pytest")],
        runs_on="ubuntu-22.04")
    plan = dynamic.ci_steps(record, [TEST])
    assert not any(step.get("packages") for step in plan["steps"])
    [gap] = plan["gaps"]
    assert gap["kind"] == "ci_step_not_run" and "custom-tool" in gap["detail"] and "Another command" in gap["detail"]


def test_the_test_steps_own_install_on_another_ubuntu_release_is_kept():
    record = workflow([{"daodanUbuntu": True, "run": "sudo apt-get install -y liba\npytest"}], runs_on="ubuntu-22.04")
    plan = dynamic.ci_steps(record, [TEST])
    [step] = plan["steps"]
    assert step["packages"] == ["liba"] and "ubuntu-22.04" in step["name"] and plan["gaps"] == []


@pytest.mark.parametrize("steps", [
    # held back after another command, offered at the suite's second run
    [{"run": "pip install -r requirements.txt"}, {"run": "sudo apt-get install -y python3.8-dev"}, {"run": "pytest"}],
    # its condition is the CI's: only offered
    [{"daodanUbuntu": None, "run": "sudo apt-get install -y python3.8-dev"}, {"run": "pytest"}],
    # in the tests' own step, after another command of the job
    [{"run": "pip install tox"}, {"run": "sudo apt-get install -y python3.8-dev\npytest"}],
])
def test_an_install_daodan_does_not_run_says_the_ci_release_once_and_never_that_it_was_installed(steps):
    """The job runs on `ubuntu-20.04` and Daodan does not run its APT line. Correct: a gap names the CI's release,
    since the package may not exist on Ubuntu 24.04, and no text says that Daodan installs it there."""
    record = workflow([{"daodanUbuntu": True, **step} for step in steps], runs_on="ubuntu-20.04")
    plan = dynamic.ci_steps(record, [TEST])
    said = [gap["detail"] for gap in (*record["gaps"], *plan["gaps"])]
    assert sum("APT targets ubuntu-20.04" in detail for detail in said) == 1
    assert not any("the CI installs on" in detail for detail in said)
    assert not any(step.get("packages") for step in plan["steps"])


def test_a_job_whose_packages_another_job_installs_says_nothing_of_its_image():
    """Two `ubuntu-22.04` jobs install the same library, one runs the tests. Correct: the first job's step installs and
    checks it, so the second one has no offer and no sentence about its release. An unresolved condition keeps its own."""
    install = {"daodanUbuntu": True, "run": "sudo apt-get install -y libpq-dev"}

    def record(**second):
        doc = {"jobs": {"unit": {"runs-on": "ubuntu-22.04", "daodanUbuntu": True,
                                 "steps": [install, {"daodanUbuntu": True, "run": "pytest"}]},
                        "lint": {"runs-on": "ubuntu-22.04", "daodanUbuntu": True,
                                 "steps": [{**install, **second}, {"daodanUbuntu": True, "run": "ruff check ."}]}}}
        facts, gaps = mercury_ci._workflows({"returncode": 0, "stdout": f"{WORKFLOW}\n{json.dumps(doc)}\n",
                                          "stderr": ""}, lambda _: None, [TEST])
        return [step for step in facts["ci_steps"] if step.get("optional")], [gap["detail"] for gap in gaps]

    assert record() == ([], [])
    offers, said = record(run="sudo apt-get install -y libxml2-dev")
    assert [offer["packages"] for offer in offers] == [["libxml2-dev"]]
    assert sum("APT targets ubuntu-22.04" in detail for detail in said) == 1
    assert record(daodanUbuntu=None) == ([], [mercury_ci.UNRESOLVED])


def test_a_gitlab_setup_that_installs_after_another_command_names_its_image():
    """The job runs on `python:3.12`; its `before_script` adds an archive, then installs a library and the project.
    Correct: the lines run in their own shell on Ubuntu 24.04, and the step's name says the job's image."""
    lines = ["./add-archive.sh", "apt-get update", "apt-get install -y libasound2", "pip install -r requirements.txt"]
    record = gitlab(unit={"image": "python:3.12", "before_script": lines, "script": ["pytest"]})
    plan = dynamic.ci_steps(record, [TEST])
    [step] = plan["steps"]
    assert step["run"] == "\n".join(lines) and "packages" not in step
    assert "python:3.12" in step["name"]
    [gap] = plan["gaps"]
    assert "libasound2" in gap["detail"] and "APT targets python:3.12" in gap["detail"]
    [same] = dynamic.ci_steps(gitlab(unit={"image": "ubuntu:24.04", "before_script": lines, "script": ["pytest"]}),
                              [TEST])["steps"]
    assert same["name"] == "unit"


def test_a_gap_and_a_step_of_one_ci_line_are_both_kept():
    """The setup installs a library after another command (a gap), and the tests' line installs a tool first (a step),
    both at that line. Correct: the tool is installed and the gap is said; one never hides the other."""
    record = gitlab(unit={"image": "ubuntu:24.04", "before_script": ["./add-archive.sh", "apt-get install -y liba"],
                          "script": ["pip install pytest-cov && pytest"]})
    plan = dynamic.ci_steps(record, [TEST])
    assert [step["run"] for step in plan["steps"]] == ["./add-archive.sh\napt-get install -y liba",
                                                       "pip install pytest-cov"]
    assert [gap["kind"] for gap in plan["gaps"]] == ["ci_step_not_run"] and "liba" in plan["gaps"][0]["detail"]


def test_conditional_install_without_a_matching_runner_needs_a_folder_specific_choice():
    record = workflow([{"daodanUbuntu": True, "if": "startsWith(matrix.os, 'ubuntu')",
                        "run": "sudo apt-get install \\\n tesseract-ocr \\\n tesseract-ocr-eng\necho never"},
                       {"daodanUbuntu": False, "run": "apt install foreign"},
                       {"daodanUbuntu": None, "run": "apt install unknown"},
                       {"daodanUbuntu": True, "run": "uv run poe cicd-check"}])
    fact, unknown = record["ci_steps"]
    # the wrapper (`poe`) runs the tests out of Daodan's sight: the job says the install is offered, not chosen
    assert [gap["path"] for gap in record["gaps"]] == [WORKFLOW + "#jobs.check.steps.2", WORKFLOW + "#jobs.check"]
    assert "tesseract-ocr, tesseract-ocr-eng" in record["gaps"][1]["detail"]
    assert fact["packages"] == ["tesseract-ocr", "tesseract-ocr-eng"] and "run" not in fact
    # An unresolved condition is not an absence (C01.3): its literal installation is offered, never selected.
    assert unknown["packages"] == ["unknown"] and unknown["optional"]
    assert dynamic.ci_steps(record, [TEST])["steps"] == []
    choice = {"kind": "starts", "root": ".", "ci_steps": [fact["declared_in"]]}
    bundle = dynamic.variables_of(record, None, "starts", ".", choice=choice)
    # the job installs the project (`uv run`): a start in its folder takes the packages (the owner's choice,
    # 2026-12-15), the tests are only offered them
    assert bundle["ci_steps"][0]["preselected"] and bundle["ci_steps"][0]["chosen"]
    assert [s["packages"] for s in recipe.Needs(record, project=None, choices=[]).together([{"root": "."}])["steps"]] == [
        fact["packages"]]
    assert not dynamic.variables_of(record, None, "tests", ".", declared_in=TEST["declared_in"])["ci_steps"][0]["chosen"]
    assert dynamic.variables_of(record, None, "starts", "other", choice=choice)["ci_steps"] == []
    [selected] = recipe.Needs(record, choices=[choice]).together([{"root": "."}])["steps"]
    assert selected["packages"] == fact["packages"] and "run" not in selected
    test = {**choice, **TEST, "kind": "tests", "source": "project"}
    app_entry = {"root": ".", "verify": [{"path": TEST["declared_in"]}]}
    assert recipe.Needs(record, choices=[test]).together([app_entry])["steps"] == [selected]
    assert recipe.Needs(record, choices=[test, {**choice, "ci_steps": []}]).together([app_entry])["steps"] == []


def test_the_packages_a_configure_lacked_go_to_each_command_of_its_build_and_to_no_other_folder():
    """`system_packages.lacked`: the starts of a build and its tests take them by themselves, in the folder each has;
    the person can leave them out."""
    declared = {"starts": [{"root": "shop/app", "declared_in": "shop/app/CMakeLists.txt"}], "tests": [
        {"root": "shop", "runner": "ctest", "declared_in": "shop/CMakeLists.txt"}]}
    record = {**declared, **system_packages.lacked("shop", ["qt6-base-dev"], "shop/CMakeLists.txt", "CMake", declared)}
    assert [step["cwd"] for step in record["ci_steps"]] == ["shop", "shop/app"]
    for kind, root, declared_in in (("starts", "shop/app", None), ("tests", "shop", "shop/CMakeLists.txt")):
        [step] = dynamic.variables_of(record, None, kind, root, declared_in=declared_in)["ci_steps"]
        assert step["preselected"] and step["chosen"] and step["packages"] == ["qt6-base-dev"], kind
        [left] = dynamic.variables_of(record, None, kind, root, declared_in=declared_in,
                                      choice={"kind": kind, "root": root, "ci_steps": []})["ci_steps"]
        assert left["preselected"] and not left["chosen"], kind
    assert dynamic.variables_of(record, None, "starts", "docs")["ci_steps"] == []
    # a build at the project's root offers its packages to no other folder either
    top = system_packages.lacked(".", ["qt6-base-dev"], "CMakeLists.txt", "CMake", {})
    assert dynamic.variables_of(top, None, "starts", "docs")["ci_steps"] == []
    needs = recipe.Needs(record, choices=[])
    [step] = needs.together([{"root": "shop/app"}])["steps"]
    assert step["packages"] == ["qt6-base-dev"]
    # one installation for the whole build, so that the starts of two of its folders share a run
    assert needs.of({"root": "shop"})["steps"] == [step] and step["declared_in"] == "shop/CMakeLists.txt"
    # a start on the project's own image: that system has what its Dockerfile installs
    assert needs.of({"root": "shop/app", "image": {"env": {}}})["steps"] == []
    # Daodan makes the list: a longer one is the same installation, which the person has already seen
    longer = system_packages.lacked("shop", ["qt6-base-dev", "gettext"], "shop/CMakeLists.txt", "CMake", declared)
    assert [one["declared_in"] for one in longer["ci_steps"]] == [one["declared_in"] for one in record["ci_steps"]]
    assert not any(package.get("optional") for package in record["packages"])  # facts of the module, as a CI job's are


def test_the_packages_a_configure_lacked_replace_no_step_of_the_ci():
    """A suite and a start whose variables nobody saved run the steps the CI has before the tests: they keep them."""
    from_ci = workflow([{"daodanUbuntu": True, "run": "apt-get install -y liba\n./make-data"},
                        {"daodanUbuntu": True, "run": "pytest"}])
    found = system_packages.lacked(".", ["qt6-base-dev"], "CMakeLists.txt", "CMake", from_ci)
    record = {**from_ci, "ci_steps": [*from_ci["ci_steps"], *found["ci_steps"]]}
    given = [["qt6-base-dev"], ["liba"]]
    for choices in (None, [], [{"kind": "tests", **TEST, "argv": ["pytest"], "env": []}]):
        run = {**TEST, "argv": ["pytest"]}
        assert [step["packages"] for step in dynamic._test_context(record, None, run, choices, {}, {})[0]["steps"]] == given
    assert sorted(step["packages"] for step in recipe.Needs(record, choices=[]).of({"root": "."})["steps"]) == sorted(given)
    left = [{"kind": "tests", **TEST, "argv": ["pytest"], "ci_steps": []}]  # the person left everything out
    assert dynamic._test_context(record, None, {**TEST, "argv": ["pytest"]}, left, {}, {})[0]["steps"] == []


def test_pip_install_in_a_proposal_uses_the_prepared_python_environment():
    from daodan.core.preparation.python import install_steps, venv
    step = system_packages.proposal({"root": "web", "argv": ["python", "-m", "pip", "install", "demo[web]"],
                                     "rests_on": ["web/README.md:4"]})
    assert step["run"] == "uv pip install 'demo[web]'" and step["optional"]
    assert "env" not in step  # the selected test, not the proposal, determines the interpreter
    [bound] = install_steps([step], {"web": f"{venv('.')}/bin/python"})
    assert f"{venv('.')}/bin/python" in bound["run"] and "VIRTUAL_ENV" in bound["run"]
    mixed = {"cwd": "web", "run": 'echo ready && python -m pip install "$DEP"\necho done'}
    [bound] = install_steps([mixed], {"web": f"{venv('.')}/bin/python"})
    assert bound["run"].endswith('echo ready && uv pip install "$DEP"\necho done')


def test_installations_still_reach_the_model_when_starts_fill_the_header():
    record = workflow([{"daodanUbuntu": True, "run": "apt install libssl-dev"}])
    record["starts"] = [{"root": ".", "argv": ["npm", "run", str(i)]} for i in range(commands.HEAD_ITEMS)]
    text = commands.header({"modules": [{"name": "web", "root": "."}], "found": commands.declared(record)}, "web")
    assert "libssl-dev" in text and text.count("FOUND ") == commands.HEAD_ITEMS


def test_node_cannot_reuse_a_restore_that_predates_the_selected_headers():
    from daodan.core import node_preparation
    restored = {"lines": ["npm ci"], "generate": ["npm rebuild"], "hosts": []}
    steps = [{"packages": ["libssl-dev"]}]
    expected = (["npm ci"], {"generate": "npm rebuild"})
    with node_preparation.analysis():
        assert node_preparation.options(restored, steps=steps) == expected
        with container.beside([], {}, steps):
            assert node_preparation.options(restored) == expected


def test_installing_a_runner_does_not_claim_its_suite_or_strip_other_commands():
    record = workflow([{"daodanUbuntu": True, "run": "apt update && apt install -y libssl-dev && pip install pytest"},
                       {"daodanUbuntu": True, "run": "pytest -q"}])
    [step] = dynamic.ci_steps(record, [TEST])["steps"]
    assert step["run"] == ": && : && pip install pytest" and step["packages"] == ["libssl-dev"]
    assert commands.declared(record)["prepares"][-1]["argv"] == ["pip", "install", "pytest"]
    assert record["ci_steps"][-1]["declared_in"].endswith("steps.1")


def test_separate_apt_update_is_not_replayed_after_installation():
    record = workflow([{"daodanUbuntu": True, "run": line}
                       for line in ("sudo apt-get update", "apt install ffmpeg", "pytest")])
    update, install = dynamic.ci_steps(record, [TEST])["steps"]
    assert update["run"] == ":" and install["packages"] == ["ffmpeg"]

    record = workflow([{"daodanUbuntu": True, "run": line}
                       for line in ("sudo apt-get update\necho ready", "apt install ffmpeg", "pytest")])
    plan = dynamic.ci_steps(record, [TEST])
    [update] = plan["steps"]
    assert update["run"].endswith("echo ready") and "ffmpeg" in json.dumps(plan["gaps"])


def test_unresolved_jobs_do_not_replay_language_installs_even_when_the_suite_is_known():
    github = workflow([{"daodanUbuntu": None, "run": "pip install pytest"},
                       {"daodanUbuntu": None, "run": "pytest"}])
    doc = {"unit": {"only": ["tags"], "before_script": ["pip install pytest"], "script": ["pytest"]}}
    gitlab = mercury_ci._gitlab_steps(".gitlab-ci.yml", doc, [TEST], lambda _: None, set())
    for steps in (github["ci_steps"], gitlab):
        setup = dynamic.ci_steps({"ci_steps": steps}, [TEST])
        assert setup["steps"] == [] and setup["gaps"][0]["kind"] == "ci_step_not_run"


def test_gitlab_before_script_keeps_the_rest_and_the_test_binding():
    doc = {"default": {"before_script": ["apt-get update", "apt install -y ffmpeg", "export KEEP=yes"]},
           "unit": {"script": ["pytest"]}}
    facts = mercury_ci._gitlab_steps(".gitlab-ci.yml", doc, [TEST], lambda _: None, set())
    [step] = dynamic.ci_steps({"ci_steps": facts}, [TEST])["steps"]
    assert step["packages"] == ["ffmpeg"] and step["run"].endswith("export KEEP=yes")
    doc["unit"]["rules"] = [{"if": "$CI_PIPELINE_SOURCE"}]
    facts = mercury_ci._gitlab_steps(".gitlab-ci.yml", doc, [TEST], lambda _: None, set())
    assert "cause" in facts[0] and "packages" not in facts[0]


def test_gitlab_without_a_known_test_offers_only_the_installation_and_preserves_its_source():
    doc = {"unit": {"before_script": ["sudo apt-get update && sudo apt install -y ffmpeg libssl-dev"],
                    "script": ["./checks"]}}
    record, gaps = mercury_ci._workflows({"returncode": 0, "stdout": f".gitlab-ci.yml\n{json.dumps(doc)}\n",
                                        "stderr": ""}, lambda _: None)
    assert not gaps
    [fact] = record["ci_steps"]
    assert fact["optional"] and "run" not in fact
    assert commands.declared(record)["prepares"] == [
        {"root": ".", "optional": True, "declared_in": ".gitlab-ci.yml#unit.before_script.0",
         "argv": ["apt-get", "install", "ffmpeg", "libssl-dev"]}]


def test_shared_workflow_reports_packages_only_on_the_module_that_runs_the_suite(tmp_path, real_stack):
    from daodan.core import modules, technologies
    from test_codebase_map_stack_recognition import snapshot_of

    manifest = snapshot_of(tmp_path, {"api/pyproject.toml": '[project]\nname = "api"\n',
                                      "ui/package.json": '{"name":"ui"}', "package.json": '{"name":"root"}',
                                      WORKFLOW: "jobs: {}\n"})
    suite = {**TEST, "root": "api", "declared_in": "api/pyproject.toml"}
    record = workflow([{"daodanUbuntu": True, "run": "apt install graphviz"},
                       {"daodanUbuntu": True, "working-directory": "api", "run": "pytest"}], tests=[suite])
    site = WORKFLOW + "#jobs.check.steps.0"
    facts = premap.join([{"source": premap.label(mercury_ci), "rank": mercury_ci.RANK,
                          "facts": {k: v for k, v in record.items() if k != "gaps"}}])
    facts.update(inputs_digest="scan", sources=[], gaps=[], units=[
        {"kind": "npm-package", "root": ".", "name": "root", "manifest": "package.json"},
        {"kind": "npm-package", "root": "ui", "name": "ui", "manifest": "ui/package.json"},
        {"kind": "python-project", "root": "api", "name": "api", "manifest": "api/pyproject.toml"}])
    [command] = facts["prepares"]
    assert command["argv"] == ["apt-get", "install", "graphviz"] and command["root"] == "api"
    assert command == commands.declared(facts)["prepares"][0]
    assert command["declared_in"] == site and command["cwd"] == "."
    graph = modules.sync_with_premap(manifest, facts)
    stack = technologies.ensure(manifest, facts=facts)
    assert any(c["checker"] == "stack-analyser" and c["state"] == "ran" for c in stack["checkers"])
    given = commands.given(manifest, graph=graph, premap_record=facts)
    assert WORKFLOW in given["evidence"]["api"] and WORKFLOW not in given["evidence"]["ui"]
    assert "graphviz" in commands.header(given, "api") and "graphviz" not in commands.header(given, "ui")
    libraries = {m["paths"][0]: m["libraries"] for m in stack["units"]}
    assert libraries["ui"] == libraries["."] == []
    assert libraries["api"] == [{"ecosystem": "apt", "name": "graphviz", "path": WORKFLOW,
                                 "line": None, "declared_in": site, "sources": [premap.label(mercury_ci)]}]
    assert [m["paths"] for m in graph["modules"] if "graphviz" in m["external"]] == [["api"]]
    assert technologies.state(manifest, facts=facts) == "fresh"
    assert technologies.state(manifest, facts={**facts, "packages": []}) == "stale"


def test_mixed_setup_behind_an_unknown_wrapper_never_offers_arbitrary_script_text():
    record = workflow([{"daodanUbuntu": True, "working-directory": "ui",
                        "run": "apt install ffmpeg\nnpm ci\necho hidden\nnpm install $SECRET\n./check"}], tests=())
    assert [s.get("run") for s in record["ci_steps"]] == [None, "npm ci"]
    assert all(s["cwd"] == "ui" and s["optional"] for s in record["ci_steps"])
    assert dynamic.variables_of(record, None, "starts", ".")["ci_steps"] == []
    # a job that installs its folder's project (here `npm ci`; `uv run` too) gives a start there its APT packages,
    # chosen, and still only offers them to the tests; one that does not, only offers them
    ui = dynamic.variables_of(record, None, "starts", "ui")["ci_steps"]
    assert [(s.get("packages"), s["chosen"]) for s in ui] == [(["ffmpeg"], True), (None, False)]
    assert all(not s["chosen"] for s in dynamic.variables_of(record, None, "tests", "ui")["ci_steps"])
    alone = workflow([{"daodanUbuntu": True, "run": "sudo apt-get install flatpak"},
                      {"daodanUbuntu": True, "run": "./bundle.sh"}], tests=())
    assert recipe.Needs(alone, project=None, choices=[]).together([{"root": "."}])["steps"] == []


@pytest.mark.parametrize("line", [
    "sudo apt install -oAPT::Update::Pre-Invoke=evil libfoo", "apt install ./local.deb",
    "apt-get install libfoo-", "apt install $PKG", "apt install $(echo foo)",
    "if true; then apt install libfoo; fi", "echo 'apt install libfoo'", "false || apt install libfoo",
    "apt-get install --allow-unauthenticated libfoo", "apt-get install bad*", "false && apt install libfoo",
    "apt install libfoo &", "apt install libfoo | cat", "apt install libfoo > file",
])
def test_dynamic_or_unsafe_installs_never_become_system_packages(line):
    assert system_packages.extract(line) == ([], line)
    with pytest.raises(ValueError):
        system_packages.install([line])


def test_apt_uses_the_same_plain_names_for_discovery_and_installation():
    names = ["libstdc++6", "g++", "python3.12-dev", "7z"]
    assert system_packages.requested(["apt", "install", *names]) == names
    assert system_packages.install(names).endswith(" ".join(names))
    for invalid in ("", "a", "+ab", "ab-", "ab.", "a_b", "ab\n", "aB", "aé", "a b", "a/b"):
        assert system_packages.requested(["apt", "install", *names, invalid]) is None
        with pytest.raises(ValueError):
            system_packages.install([*names, invalid])


def test_the_apt_installs_daodan_does_not_take_are_named_and_nothing_else_of_them_is():
    """`unread`: plain package names, never an option's value, an expression, an address or a computed word."""
    unread, leading = system_packages.unread, system_packages.leading
    assert unread("sudo -E apt-get install -y libfoo\npytest") is None and unread("echo 'apt install libfoo'") is None
    assert unread("sudo -E apt-get install -y libfoo && pytest", leading) is None
    assert unread("sudo -E apt-get install -y libfoo && pytest", None) == ["libfoo"]  # Daodan runs nothing of the step
    assert unread("echo ready\napt install libfoo", leading) == ["libfoo"]  # the tests' step: not run again
    for options in ("--default-release noble-backports", "-yt noble-backports", "-c apt.conf", "-qo Debug::NoLocking", "-tbionic"):
        assert unread(f"apt-get install {options} libfoo || true") == ["libfoo"], options
    assert unread("apt-get install -y -t noble-backports libfoo libbar=1.2 $MORE https://key.example/x.deb") == ["libfoo"]
    assert unread("if [ -n \"$CI\" ]; then sudo -u root /usr/bin/apt-get install -y libfoo g++; fi") == ["libfoo", "g++"]
    assert unread("apt install lib${{ matrix.v }}-dev ${{ secrets.NAME }}") == []
    assert unread("apt install libfoo\necho ${{ matrix.v }}\napt install libbar") == ["libbar"]
    [gap] = workflow([{"daodanUbuntu": True, "run": "apt install $PKG"}, {"daodanUbuntu": True, "run": "pytest"}])["gaps"]
    assert gap["path"] == WORKFLOW + "#jobs.check.steps.0" and "$PKG" not in gap["detail"]


@pytest.mark.parametrize("line, named", [
    ("bash -c 'apt-get update && apt-get install -y libfoo'", ["libfoo"]), ('sudo sh -lc "apt install libfoo"', ["libfoo"]),
    ("bash -cex 'apt install libfoo'", ["libfoo"]), ("sudo bash -c -e 'apt install libfoo'", ["libfoo"]),
    ("eval 'apt install libfoo'", ["libfoo"]), ("timeout 60 apt-get install -y libfoo", ["libfoo"]),
    ("travis_retry sudo apt-get install -y libfoo", ["libfoo"]), ("$SUDO apt-get install -y libfoo", ["libfoo"]),
    ("sudo -u root -E apt-get install -y libfoo", ["libfoo"]), ("cat apt.txt | xargs sudo apt-get install -y", []),
    ("echo apt-get install libfoo", None), ("printf '%s' apt install libfoo", None),
    ("docker run ubuntu apt-get install -y libfoo", None), ("sudo docker run ubuntu bash -c 'apt install libfoo'", None),
    ("ssh host apt-get install libfoo", None), ("git commit -m 'apt install libfoo'", None)])
def test_an_apt_install_another_program_runs_is_named_and_one_it_prints_or_runs_elsewhere_is_not(line, named):
    assert system_packages.unread(line) == named


def test_a_shell_text_inside_another_is_read_once():
    """Each level doubled the work: 17 of them took 4.6 s, 60 would never end."""
    assert system_packages.unread('bash -c "$(' * 60 + "apt install libfoo" + ')"' * 60) is not None


def gaps_of(record) -> dict:
    return {gap["path"]: gap["detail"] for gap in record["gaps"]}


@pytest.mark.parametrize("own", [{"shell": "bash -el {0}"}, {"working-directory": "${{ matrix.dir }}"}])
def test_an_apt_install_in_a_step_daodan_does_not_run_is_named(own):
    """A conda job's `bash -el {0}`, or a computed folder: nothing of the step is taken, so its packages are named, in
    a step after the last test as in the test's own. A step before the tests has its `ci_step_not_run` already."""
    step = {"daodanUbuntu": True, "run": "sudo apt-get install -y libgl1", **own}
    assert "libgl1" in gaps_of(workflow([step, {"daodanUbuntu": True, "run": "make check"}]))[f"{WORKFLOW}#jobs.check.steps.0"]
    before = workflow([step, {"daodanUbuntu": True, "run": "pytest"}])
    assert before["gaps"] == [] and [gap["kind"] for gap in dynamic.ci_steps(before, [TEST])["gaps"]] == ["ci_step_not_run"]
    # In another job of a suite that has its own the step has no such gap, so its packages are named.
    second = workflow([{"daodanUbuntu": True, "run": "pytest"}, step, {"daodanUbuntu": True, "run": "pytest"}])
    assert "libgl1" in gaps_of(second)[f"{WORKFLOW}#jobs.check.steps.1"]
    if "shell" in own:
        inline = workflow([{**step, "run": "sudo apt-get install -y libgl1\npytest"}])
        assert "libgl1" in gaps_of(inline)[f"{WORKFLOW}#jobs.check.steps.0"]


def test_an_apt_install_under_an_unresolved_condition_is_named_when_it_is_not_literal():
    """The literal form is offered beside its cause; this one had neither."""
    record = workflow([{"daodanUbuntu": None, "run": "sudo apt-get install -y libgl1 || true"},
                       {"daodanUbuntu": True, "run": "make check"}])
    assert "libgl1" in gaps_of(record)[f"{WORKFLOW}#jobs.check.steps.0"]


def test_an_apt_install_after_a_folder_daodan_cannot_follow_is_named():
    away, test = "cd /tmp\nsudo apt-get install -y libgl1", {"daodanUbuntu": True, "run": "pytest"}
    alone = workflow([{"daodanUbuntu": True, "run": away + "\nmake check"}])
    second = workflow([test, {"daodanUbuntu": True, "run": away}, test])  # neither run nor offered
    assert all(any("libgl1" in gap["detail"] for gap in record["gaps"]) for record in (alone, second))
    first = workflow([{"daodanUbuntu": True, "run": away}, test])  # run with the step, in its folder
    assert first["gaps"] == [] or not any("libgl1" in gap["detail"] for gap in first["gaps"])


GITLAB_DEFAULTS = {"image": "ubuntu:24.04"}


def gitlab(*tests, **jobs):
    doc = {name: {**GITLAB_DEFAULTS, **job} for name, job in jobs.items()}
    facts, gaps = mercury_ci._workflows({"returncode": 0, "stdout": f"{mercury_ci.GITLAB}\n{json.dumps(doc)}\n",
                                       "stderr": ""}, lambda _: None, list(tests or (TEST,)))
    return {"tests": list(tests or (TEST,)), "gaps": gaps, **facts}


def test_the_offers_of_a_suites_other_job_are_in_the_folder_its_shell_is_in():
    web = {**TEST, "root": "web", "declared_in": "web/pyproject.toml"}
    lines = ["cd web", "pip install -r requirements-int.txt", "pytest"]
    github = workflow([{"daodanUbuntu": True, "run": "cd web\npytest"}, {"daodanUbuntu": True, "run": "\n".join(lines)}],
                      tests=[web])
    for record in (github, gitlab(web, a={"script": ["cd web", "pytest"]}, b={"script": lines})):
        [offer] = [step for step in record["ci_steps"] if step.get("optional")]
        assert offer["cwd"] == "web" and offer["run"] == "uv pip install -r requirements-int.txt"


def test_an_install_lost_before_a_suites_first_run_is_still_offered_at_its_second():
    """After another command Daodan does not run it: the person can still choose it."""
    steps = [{"daodanUbuntu": True, "run": run} for run in ("pip install -r requirements.txt", "sudo apt-get install -y libpq-dev",
                                                            "pytest tests/unit", "pytest tests/integration")]
    record = workflow(steps)
    assert [step.get("packages") for step in record["ci_steps"] if step.get("optional")] == [["libpq-dev"]]
    assert [one["name"] for one in record["packages"]] == ["libpq-dev"] and record["gaps"] == []


def test_a_start_keeps_the_packages_of_the_job_that_installs_its_project():
    """The same package is offered to the suite of an earlier job: the offer a start takes by itself stays."""
    install = "sudo apt-get install -y ffmpeg"
    doc = {"jobs": {name: {"runs-on": "ubuntu-latest", "daodanUbuntu": True, "steps": [
        {"daodanUbuntu": True, "run": run} for run in runs]} for name, runs in (
            ("unit", ["pytest"]), ("integration", [f"{install}\npytest tests/integration"]), ("build", [install, "pip install ."]))}}
    facts, _ = mercury_ci._workflows({"returncode": 0, "stdout": f"{WORKFLOW}\n{json.dumps(doc)}\n", "stderr": ""},
                                   lambda _: None, [TEST])
    assert [step.get("project") for step in facts["ci_steps"] if step.get("packages")] == [True]


def test_two_jobs_that_change_to_the_same_folder_give_one_installation():
    web = {**TEST, "root": "web", "declared_in": "web/pyproject.toml"}
    setup = ["cd web", "sudo apt-get install -y libpq-dev", "pip install -r requirements.txt"]
    github = workflow([{"daodanUbuntu": True, "run": "\n".join(lines)} for lines in (setup, ["cd web", "pytest"]) * 2],
                      tests=[web])
    for record in (github, gitlab(web, a={"script": [*setup, "pytest"]}, b={"script": [*setup, "pytest"]})):
        assert not [step for step in record["ci_steps"] if step.get("optional")]


def test_a_suites_run_in_a_compose_service_leaves_the_offers_of_a_later_step_of_its_own():
    record = workflow([{"daodanUbuntu": True, "run": run} for run in (
        "sudo apt-get install -y liba", "docker compose run app pytest", "pytest")])
    assert [step["packages"] for step in record["ci_steps"] if step.get("optional")] == [["liba"]]


def test_a_suites_other_job_on_another_platform_says_it_beside_its_offers():
    record = gitlab(TEST, {**TEST, "declared_in": "tox.ini"}, unit={"script": ["apt-get install -y liba", "pytest"]},
                    old={"image": "debian:12", "script": ["apt-get install -y libb", "pytest"]})
    [said] = [gap["detail"] for gap in record["gaps"] if gap["path"] == f"{mercury_ci.GITLAB}#old.script.0"]
    assert "APT targets debian:12" in said  # once for the two suites
    steps = [{"daodanUbuntu": True, "run": run} for run in ("sudo apt-get install -y libb", "pytest")]
    doc = {"jobs": {"new": {"runs-on": "ubuntu-24.04", "daodanUbuntu": True, "steps": steps},
                    "old": {"runs-on": "ubuntu-20.04", "daodanUbuntu": True, "steps": steps}}}
    causes = [step["cause"] for step in mercury_ci._ci_steps(WORKFLOW, doc, [TEST], lambda _: None, set()) if step.get("cause")]
    assert len(causes) == 1 and "ubuntu-20.04" in causes[0]


def test_an_install_a_job_chooses_is_not_offered_to_the_same_suite_too():
    """A conditional test step before the one that always runs offered it, and the second chose it."""
    record = workflow([{"daodanUbuntu": True, "run": "sudo apt-get install -y liba"},
                       {"daodanUbuntu": None, "run": "pytest -m x"}, {"daodanUbuntu": True, "run": "pytest"}])
    assert [bool(step.get("optional")) for step in record["ci_steps"] if step.get("packages")] == [False]


@pytest.mark.parametrize("empty", [{"variables": {"A": None}}, {"before_script": None}, {"cache": None}])
def test_a_key_without_a_value_does_not_stop_the_reading_of_a_gitlab_pipeline(empty):
    assert any(step.get("test") for step in gitlab(unit={**empty, "script": ["pytest"]})["ci_steps"])


def test_a_second_job_of_a_suite_offers_what_its_test_step_installs_first():
    """Unit and integration jobs that each install and then run pytest: the merged suite runs after the first one's
    installations, and the second one's are offered, on GitHub and on GitLab."""
    def offered(steps):
        return [step["packages"] for step in steps if step.get("optional") and step.get("packages")]

    record = workflow([{"daodanUbuntu": True, "run": f"sudo apt-get install -y {name}\npytest"} for name in ("liba", "libb")])
    assert [step["packages"] for step in dynamic.ci_steps(record, [TEST])["steps"]] == [["liba"]]
    assert offered(record["ci_steps"]) == [["libb"]]
    doc = {name: {"image": "ubuntu:24.04", "before_script": [f"apt-get install -y {package}"],
                  "script": [f"apt-get install -y {package}-dev && pytest"]}
           for name, package in (("unit", "liba"), ("integration", "libb"))}
    steps = mercury_ci._gitlab_steps(".gitlab-ci.yml", doc, [TEST], lambda _: None, set())
    assert offered(steps) == [["libb"], ["libb-dev"]] and sum(bool(step.get("test")) for step in steps) == 1


def test_a_gitlab_test_line_names_its_own_install_when_the_setup_before_it_does_not_run():
    doc = {"unit": {**GITLAB_DEFAULTS, "before_script": ["docker compose up -d"],
                    "script": ["apt-get install -y b1 && pytest"]}}
    causes = [step["cause"] for step in mercury_ci._gitlab_steps(".gitlab-ci.yml", doc, [TEST], lambda _: None, set())
              if step.get("cause")]
    assert len(causes) == 2 and "docker compose" in causes[0] and "b1" in causes[1]
    # A job on another APT image keeps both: each name is checked on Daodan's image, beside the job's.
    doc = {"unit": {"image": "debian:12", "before_script": ["apt-get install -y a1"],
                    "script": ["apt-get install -y b1 && pytest"]}}
    steps = mercury_ci._gitlab_steps(".gitlab-ci.yml", doc, [TEST], lambda _: None, set())
    assert [step["packages"] for step in steps if "packages" in step] == [["a1"], ["b1"]]
    assert not any("cause" in step for step in steps) and all("debian:12" in step["name"] for step in steps[:2])
    # Both lost at the test's own line: one gap for it, as one place has one.
    doc = {"unit": {**GITLAB_DEFAULTS, "before_script": ["echo hi", "apt-get install -y a1"],
                    "script": ["apt-get install -y b1 && pytest"]}}
    [cause] = [step["cause"] for step in mercury_ci._gitlab_steps(".gitlab-ci.yml", doc, [TEST], lambda _: None, set())
               if step.get("cause")]
    assert "a1 b1" in cause


@pytest.mark.skipif(os.name == "nt", reason="a POSIX shell")
@pytest.mark.skipif(not all(map(os.path.exists, ("/usr/bin/dpkg-query", "/usr/bin/dpkg-checkbuilddeps"))),
                    reason="needs dpkg and dpkg-dev, which the preparation image has")
def test_the_check_of_an_install_is_dpkgs_own_on_what_the_image_has(tmp_path):
    """APT reads `curl+` as «install curl» and `g++` as a name, and installs `libssl3t64` for `libssl3`, which Ubuntu
    24.04 renamed. Correct: a name is there when its package, or one that provides it, is installed; one that is
    neither is named. The programs are dpkg's, on a database of three packages."""
    fields = "Status: install ok installed\nArchitecture: amd64\nMaintainer: x\nDescription: x\n"
    (tmp_path / "status").write_text("\n".join(f"Package: {name}\nVersion: 3.0\n{fields}{more}" for name, more in (
        ("curl", ""), ("g++", ""), ("libssl3t64", "Provides: libssl3 (= 3.0)\n"))))

    def checked(*names):
        command = system_packages.checked_install(list(names))
        for program in ("/usr/bin/dpkg-query", "/usr/bin/dpkg-checkbuilddeps"):
            command = command.replace(program, f"{program} --admindir={tmp_path}")
        assert (installed := system_packages.install(list(names))) in command
        return subprocess.run(["sh", "-c", command.replace(installed, "true")], capture_output=True, text=True, timeout=30)

    done = checked("curl+", "g++", "libssl3", "libssl3t64")
    assert done.returncode == 0 and done.stderr == ""
    for name in ("wget+", "libasound2", "clang++"):
        missing = checked("curl", name)
        assert missing.returncode == 1 and missing.stderr == f"Package not installed: {name}\n"


def test_a_github_expression_is_one_word_and_stops_what_is_read_after_it():
    from daodan.core.premap import shell
    script = "apt install libfoo\necho ${{ format('}}', matrix.v) }} é\napt install libbar"
    assert len(shell.masked(script).encode()) == len(script.encode()) and "${{" not in shell.masked(script)
    assert system_packages.extract(script) == (["libfoo"], script.replace("apt install libfoo", ":"))
    assert [argv[2:] for _, argv in system_packages.literal(script)] == [["libfoo"]]
    assert shell.masked("echo ${{ open") == "echo ${{ open"


def test_an_offer_keeps_a_glob_open_and_everything_else_quoted():
    run = lambda *argv: system_packages.option(".", ["pip", "install", *argv], ".gitlab-ci.yml#t.script.0")["run"]  # noqa: E731
    assert run("-r", "requirements/*.txt") == "uv pip install -r requirements/*.txt"
    assert run("django==4.*", "demo[web]") == "uv pip install 'django==4.*' 'demo[web]'"
    assert run("-r", "a b*;id") == "uv pip install -r 'a b'*';id'"


def test_the_exports_of_a_gitlab_job_reach_its_tests_the_last_word_winning():
    doc = {"unit": {"variables": {"MODE": "ci", "LEVEL": "1"}, "script": [
        "export MODE=fast KEEP='a b'", 'export WHERE="$PWD/x"', "if true; then export LEVEL=2; fi", "MODE=now pytest"]}}
    [test] = [step for step in mercury_ci._gitlab_steps(".gitlab-ci.yml", doc, [TEST], lambda _: None, set()) if step.get("test")]
    assert test["env"] == {"MODE": "now", "LEVEL": "2", "KEEP": "a b", "WHERE": "$PWD/x"}
    assert test["computed"] == ["WHERE", "LEVEL"]


def test_an_export_the_shell_decides_is_said_and_an_unset_variable_does_not_reach_the_tests():
    """What bash gives the tests is a home for `~`, `-q -x` for the `+=` and nothing for an `unset` or `export -n`
    name: Daodan gives a value only where it is the one written."""
    doc = {"unit": {"variables": {"PYTEST_ADDOPTS": "-q", "HTTP_PROXY": "http://p:1", "HOLD": "x", "KEPT": "1"}, "script": [
        "export PYTHONPATH=~/lib PYTEST_ADDOPTS+=' -x' \"MODE=ci\" WHERE='~/x' LIST=(a b)", "unset HTTP_PROXY NEVER",
        "export A=1 && export -n A", "if true; then unset HOLD NONE; fi", "export $(cat .env | xargs)", "export B", "pytest"]}}
    steps = mercury_ci._gitlab_steps(".gitlab-ci.yml", doc, [TEST], lambda _: None, set())
    record = {"ci_steps": steps}
    given = dynamic.ci_steps(record, [TEST])
    assert given["env"] == {"KEPT": "1", "MODE": "ci", "WHERE": "~/x"}
    [said] = [gap["detail"] for gap in given["gaps"] if gap["kind"] == "ci_step_incomplete"]
    assert all(f"do not get {name}," in said for name in ("PYTHONPATH", "PYTEST_ADDOPTS", "LIST", "HOLD", "$(cat .env | xargs)"))
    assert "NONE" not in said and "NEVER" not in said and "HTTP_PROXY" not in said


@pytest.mark.parametrize("run", ["export MODE=1 OLD=\nunset GONE\npytest\nexport MODE=2", "export MODE=1 && unset GONE; pytest"])
def test_what_the_tests_own_step_exports_before_them_reaches_them(run):
    """One block holds the export and the tests, on GitHub and on GitLab: the job's value is not the one they get."""
    given = {"MODE": "0", "GONE": "x"}
    record = workflow([{"daodanUbuntu": True, "env": given, "run": run}])
    for steps in (record["ci_steps"], gitlab(unit={"variables": given, "script": [run]})["ci_steps"]):
        [test] = [step for step in steps if step.get("test")]
        assert test["env"]["MODE"] == "1" and "MODE" not in test.get("computed", ())
        assert "GONE" not in test["env"] or "GONE" in test["computed"]


def test_a_tilde_the_shell_leaves_as_it_is_is_part_of_the_value():
    from daodan.core.premap import shell
    said = shell.exports("export V=1.0~rc1 REV=HEAD~1 DOCS=https://x.org/~me HERE=~/x P=/a:~/b W='~/x'")
    assert [name for name, _, certain in said if not certain] == ["HERE", "P"]


def test_a_service_beside_the_tests_does_not_bring_back_what_their_job_changed():
    """The service states its job's variables too: the test step has them as the job's commands leave them."""
    record = gitlab(unit={"services": ["postgres:16"], "variables": {"HTTP_PROXY": "http://p:1", "MODE": "a", "KEPT": "1"},
                          "script": ["unset HTTP_PROXY", "export MODE=$(date)", "pytest"]})
    bundle = dynamic.variables_of(record, None, "tests", ".", "pytest", declared_in=TEST["declared_in"])
    assert {item["name"]: item["chosen"] is not None for item in bundle["items"]}.get("KEPT") is True
    assert not {"HTTP_PROXY", "MODE"} & {item["name"] for item in bundle["items"]}


@pytest.mark.skipif(not os.environ.get("DAODAN_CI_PACKAGES_SMOKE"), reason="set DAODAN_CI_PACKAGES_SMOKE=1 to run a real container")
def test_actions_evaluates_only_known_linux_conditions_in_kiri(tmp_path):
    root = tmp_path / "source"
    workflow_file = root / WORKFLOW
    workflow_file.parent.mkdir(parents=True)
    workflow_file.write_text("""jobs:
  other:
    runs-on: macos-latest
    steps:
      - run: apt install foreign
        daodanUbuntu: true
  smoke:
    runs-on: ${{ matrix.os }}
    strategy:
      matrix:
        os: [windows-latest, ubuntu-latest]
    steps:
      - if: runner.os == 'Windows'
        run: apt install foreign
      - if: ${{ !matrix.unknown }}
        run: apt install unknown
      - if: startsWith(matrix.os, 'ubuntu') && runner.os == 'Linux'
        run: sudo apt-get update && sudo apt install -y daodan-nonexistent-package
""")
    (root / "main.py").write_text("raise RuntimeError('must never run')\n")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(root, manifest)
    with egress.analysis(str(root), allow_all_hosts=True):
        try:
            facts = premap.write(manifest, sources=(mercury_ci,), runner=container_runner.runner(manifest))
            # the unresolved step's literal installation is offered beside its cause (C01.3), never chosen
            unknown, step = sorted(facts["ci_steps"], key=lambda one: one.get("packages") != ["unknown"])
            assert unknown["packages"] == ["unknown"] and unknown["optional"]
            assert step["packages"] == ["daodan-nonexistent-package"] and step["optional"]
            assert any(g.get("path") == WORKFLOW + "#jobs.smoke.steps.1" for g in facts["gaps"])
            with container.beside([], {}, [step]) as said:
                result = container.run_in_container(root, ["true"], image=preparation.IMAGE, out_dir=tmp_path / "failed",
                                                    prepare=["sh", "-c", "echo should-not-run"], env=preparation.ENV)
            # A name APT refuses fails its step only (C02.1): the preparation and the execution go on.
            assert "daodan-nonexistent-package" not in (result.get("cause") or "")
            assert "should-not-run" in (tmp_path / "failed/prepare.log").read_text()
            [gap] = dynamic._step_gaps(said.ci_steps)
            assert gap["kind"] == "ci_step_failed" and gap["exit_code"] == 100
            assert "daodan-nonexistent-package" in gap["detail"]
        finally:
            print("network_decisions", egress.answered(str(root)), flush=True)


@pytest.mark.skipif(not os.environ.get("DAODAN_CI_PACKAGES_SMOKE"), reason="set DAODAN_CI_PACKAGES_SMOKE=1 to run a real container")
@pytest.mark.parametrize("case,required", [
    ("normcap", {"tesseract-ocr", "tesseract-ocr-eng", "tesseract-ocr-jpn", "tesseract-ocr-chi-sim"}),
    ("healthchecks", {"libcurl4-openssl-dev", "libpython3-dev", "libssl-dev"}),
])
def test_real_ubuntu_job_in_kiri(tmp_path, case, required, real_stack):
    from daodan.core import modules, technologies
    from real_build_tools import checkout_source
    source = json.loads((Path(__file__).parents[1] / "examples" / case / "source.json").read_text())
    project, manifest = tmp_path / "source", tmp_path / "out" / "manifest.sqlite"
    checkout_source(project, source)
    snapshot.read_project(project, manifest)
    with egress.analysis(str(project), allow_all_hosts=True):
        try:
            record = premap.write(manifest, sources=(premap.module_graph, premap.requirements, premap.python_tests,
                                                      mercury_ci), runner=container_runner.runner(manifest))
            steps = [step for step in record.get("ci_steps", []) if required <= set(step.get("packages", []))]
            assert steps, record["gaps"][:6]
            picked = steps[0]
            assert required <= {p["name"] for p in record["packages"] if p["ecosystem"] == "apt"}
            assert ["apt-get", "install", *picked["packages"]] in [i["argv"] for i in commands.declared(record)["prepares"]]
            print(case, picked["declared_in"], picked["packages"], flush=True)
            graph = modules.sync_with_premap(manifest, record)
            stack = technologies.ensure(manifest, facts=record)
            site = system_packages.citation(picked)
            owners = [unit["id"] for unit in stack["units"]
                      if required <= {lib["name"] for lib in unit["libraries"] if lib.get("declared_in") == site}]
            print("package owners", owners, "stack checkers", stack["checkers"], flush=True)
            assert any(c["checker"] == "stack-analyser" and c["state"] == "ran" for c in stack["checkers"])
            assert len(owners) == 1, [(m["name"], m["paths"]) for m in stack["units"]]
            external = set(next(m["external"] for m in graph["modules"] if m["id"] == owners[0]))
            if picked.get("optional"):
                assert required.isdisjoint(external)
                assert required <= {lib["name"] for unit in stack["units"] if unit["id"] == owners[0]
                                    for lib in unit["libraries"] if lib.get("optional")}
            else:
                assert required <= external
            choice = {"kind": "starts", "root": ".", "ci_steps": [picked["declared_in"]]}
            cfg = recipe.Needs(record, project=project, choices=[choice]).together([{"root": "."}])
            probe = "dpkg-query -W " + " ".join(sorted(required))
            if case == "normcap":
                probe += " && tesseract --version && tesseract --list-langs"
            with container.beside([], {}, cfg["steps"]):
                result = container.run_in_container(project, ["sh", "-ec", probe], image=preparation.IMAGE,
                    out_dir=tmp_path / "check", prepare=["sh", "-ec", probe], env=preparation.ENV)
            for phase in ("prepare", "execute"):
                log = tmp_path / "check" / f"{phase}.log"
                if log.exists():
                    print(phase, log.read_text(errors="replace")[-1100:], flush=True)
            assert result.get("exit_code") == 0, result
        finally:
            print("network_decisions", egress.answered(str(project)), flush=True)


@pytest.mark.skipif(not (os.environ.get("DAODAN_NORMCAP_SMOKE") or os.environ.get("DAODAN_NORMCAP_DBUS_SMOKE")),
                    reason="full desktop verification in Kiri")
def test_normcap_desktop(tmp_path):
    """Measure the real suite and report readiness separately. Preserve the verification gate on any test failure."""
    from real_build_tools import checkout_source
    source = json.loads((Path(__file__).parents[1] / "examples/normcap/source.json").read_text())
    project, manifest = tmp_path / "source", tmp_path / "out" / "manifest.sqlite"
    checkout_source(project, source)
    snapshot.read_project(project, manifest)
    with egress.analysis(str(project), allow_all_hosts=True):
        try:
            native = premap.write(manifest, runner=container_runner.runner(manifest))
            start = {"kind": "starts", "root": ".", "argv": ["uv", "run", "python", "-m", "normcap"],
                     "surface": "desktop", "declared_in": "README.md:176"}
            proposals = [start]
            if os.environ.get("DAODAN_NORMCAP_DBUS_SMOKE"):
                # Replay a reviewer's proposed dependencies against the actual source, with the usual checks.
                extra = {"kind": "prepares", "source": "proposal", "status": "added", "root": ".", "port": None,
                         "argv": ["apt-get", "install", "dbus-x11", "xdg-desktop-portal-gtk"],
                         "why": "The screenshot tests call the desktop portal over D-Bus.",
                         "rests_on": ["tests/tests_screenshot/test_handlers/test_dbus_portal.py:14"], "declared_in": None}
                checked, gaps = commands.check({"found": commands.declared(native)}, {"commands": [extra]},
                                                commands.project(project))
                assert not gaps
                proposals.extend(checked["commands"])
            record = commands.merged(native, {"state": "ran", "output": {"commands": proposals}})
            picked = next(one for one in dynamic.offered(None, record) if one.get("argv") == start["argv"] and
                          one.get("surface") == "desktop")
            step = next(s for s in record["ci_steps"] if "tesseract-ocr" in s.get("packages", ()))
            choice = {**picked, "ci_steps": [step["declared_in"], *(s["declared_in"] for s in record["ci_steps"]
                                                                   if s.get("proposed_by") == commands.PROPOSED_BY)]}
            [suite] = [test for test in native["tests"] if dynamic.slot(test) == (".", "pytest")]
            check = {**suite, "kind": "tests", "source": dynamic.source(suite)}
            plan = app.plan(record, picked=[picked], project=project, choices=[choice, check], verify=True)
            assert [test["path"] for test in plan["apps"][0]["verify"]] == [suite["declared_in"]]
            print("verification", [one.get("verify") for one in plan["apps"]], plan["gaps"][:2], flush=True)
            assert sorted(s["declared_in"] for s in plan["beside"]["steps"]) == sorted(choice["ci_steps"])
            with egress.asking("app"):
                result = app.observe(project, plan, tmp_path / "runs")
            print("desktop", str(result)[:1600], flush=True)
            [log] = list((tmp_path / "runs").rglob("verify-0-0.log"))
            report = log.read_text(errors="replace")
            print(report[-2200:], flush=True)
            assert "No Tesseract binary found!" not in report and "passed" in report
            [observed] = result["apps"]
            [verified] = observed["tests"]
            assert any(v["voice"] == "start" and v["state"] == "passed" for v in observed["voices"])
            assert observed.get("window") and observed["read"] > 0
            if verified["state"] == "failed":
                assert observed["state"] == "not_verified"
                assert any(g["kind"] == "module_test_failed" for g in result["gaps"])
            else:
                assert verified["state"] == "passed" and observed["state"] == "ready"
        finally:
            print("network_decisions", egress.answered(str(project)), flush=True)


@pytest.mark.skipif(not os.environ.get("DAODAN_CI_PACKAGES_SMOKE"), reason="set DAODAN_CI_PACKAGES_SMOKE=1 to run a real container")
@pytest.mark.parametrize("case", ["baseline", "root", "child", "no_manifest", "linked_pip"])
def test_observed_python_imports_the_selected_installation(tmp_path, case):
    from daodan.core.dynamic import python

    project, out = tmp_path / "source", tmp_path / "observer"
    folder = "web" if case == "child" else "."
    suite = {**TEST, "root": folder, "declared_in": (Path(folder) / "pytest.ini").as_posix()}
    files = {suite["declared_in"]: "[pytest]\n", (Path(folder) / "test_app.py").as_posix():
             "def test_import():\n    import colorama\n    assert colorama.__version__ == '0.4.6'\n"
             if case != "baseline" else "def test_empty(): pass\n"}
    if case != "no_manifest":
        files["requirements.txt"] = "pytest\n"
    for name, value in files.items():
        path = project / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(value)
    record = {"tests": [suite]}
    if case == "linked_pip":
        record = workflow([{"daodanUbuntu": True, "run": line}
                           for line in ("pip install colorama==0.4.6", "pytest")], tests=[suite])
    elif case != "baseline":
        proposal = {"kind": "prepares", "argv": ["uv", "pip", "install", "colorama==0.4.6"], "root": folder,
                    "rests_on": [(Path(folder) / "test_app.py").as_posix() + ":2"], "why": "test_app imports colorama"}
        record = commands.merged(record, {"state": "ran", "output": {"commands": [proposal]}})
    choices = [{**suite, "kind": "tests", "source": "project",
                "ci_steps": [s["declared_in"] for s in record.get("ci_steps", []) if not s.get("test")]}]
    plan = python.plan(record, sorted(files), lambda rel: files.get(rel, ""))
    cfg, _ = dynamic._test_context(record, None, plan["runs"][0], choices, {}, {})
    with egress.analysis(str(project), allow_all_hosts=True):
        try:
            with container.beside([], {}, cfg["steps"]) as said:
                result = python.observe(project, plan, out)
            print(case, said.ci_steps, result["runs"], flush=True)
            assert all(s.get("exit_code") == 0 for s in said.ci_steps)
            assert result["runs"] and result["runs"][0]["exit_code"] == 0, result["gaps"]
        finally:
            print("network_decisions", egress.answered(str(project)), flush=True)


@pytest.mark.parametrize("line", ['apt-get install -y "$SYSTEM_LIB"', 'pip install "$PY_DEP"', 'apt install graphviz'])
def test_guarded_jobs_cannot_claim_a_suite_or_leak_setup_and_variables(line):
    unknown = {"daodanUbuntu": None, "env": {"FROM_RELEASE": "yes"},
               "steps": [{"daodanUbuntu": None, "run": s} for s in (line, "pytest")]}
    known = {"daodanUbuntu": True, "steps": [{"daodanUbuntu": True, "run": s}
                                             for s in ("apt install jq", "pytest")]}
    github = mercury_ci._ci_steps(WORKFLOW, {"jobs": {"release": unknown, "qa": known}}, [TEST], lambda _: None, set())
    pipeline = {"release": {"rules": [{"if": "$CI_COMMIT_TAG"}], "variables": {"FROM_RELEASE": "yes"},
                            "before_script": [line], "script": ["pytest"]},
                "qa": {"script": ["apt install jq", "pytest"]}}
    gitlab = mercury_ci._gitlab_steps(".gitlab-ci.yml", pipeline, [TEST], lambda _: None, set())
    for steps in (github, gitlab):
        cfg = dynamic.ci_steps({"ci_steps": steps}, [TEST])
        assert not cfg["env"] and cfg["gaps"][0]["kind"] == "ci_step_not_run"
        [selected] = cfg["steps"]
        assert selected["packages"] == ["jq"] and "qa" in selected["declared_in"]


def test_directory_and_source_survive_installation_discovery():
    record = workflow([{"daodanUbuntu": True, "run": "npm ci", "working-directory": cwd}
                       for cwd in ("ui", "admin")] + [{"daodanUbuntu": True, "run": "pytest"}])
    assert [(item["root"], item["cwd"], item["argv"]) for item in commands.declared(record)["prepares"]] == [
        (".", "ui", ["npm", "ci"]), (".", "admin", ["npm", "ci"])]
    doc = {"qa": {"before_script": ["echo starting"], "script": ["apt update", "apt install graphviz",
                                                                    "pip install colorama", "pytest"]}}
    facts, _ = mercury_ci._workflows({"returncode": 0, "stdout": f".gitlab-ci.yml\n{json.dumps(doc)}\n",
                                    "stderr": ""}, lambda _: None, [TEST])
    assert facts["packages"][0]["declared_in"] == ".gitlab-ci.yml#qa.script.1"
    assert [s["declared_in"] for s in facts["prepares"]] == [".gitlab-ci.yml#qa.script.1", ".gitlab-ci.yml#qa.script.2"]
    plan = dynamic.ci_steps(facts, [TEST])
    [setup] = plan["steps"]
    assert not setup.get("packages")
    assert setup["run"].index("echo starting") < setup["run"].index("apt install graphviz")
    assert "graphviz" in json.dumps(plan["gaps"])


@pytest.mark.parametrize("script", ["apt install graphviz\npytest", "apt install graphviz && pytest"])
def test_installation_inside_the_test_step_stops_at_the_test(script):
    record = workflow([{"daodanUbuntu": True, "run": script + "\napt install pandoc", "env": {"MODE": "test"}}])
    cfg = dynamic.ci_steps(record, [TEST])
    assert cfg["env"] == {"MODE": "test"}
    assert [step["packages"] for step in cfg["steps"]] == [["graphviz"]]
    assert [p["name"] for p in record["packages"]] == ["graphviz"]
    assert not workflow([{"daodanUbuntu": True, "run": "pytest\napt install pandoc"}]).get("prepares")


def test_selecting_an_extra_install_keeps_a_step_shared_with_another_suite():
    web = {"runner": "jest", "root": "web", "declared_in": "web/package.json"}
    record = workflow([{"daodanUbuntu": True, "run": s} for s in ("apt install graphviz", "pytest", "jest")],
                      tests=(TEST, web))
    extra = {"kind": "prepares", "root": "web", "argv": ["apt-get", "install", "jq"],
             "rests_on": ["web/README.md:4"], "why": "The tests use jq"}
    record = commands.merged(record, {"state": "ran", "output": {"commands": [extra]}})
    bundle = dynamic.variables_of(record, None, "tests", "web", "jest", declared_in=web["declared_in"])
    before, _ = dynamic._test_context(record, None, web, None, {}, {})
    assert dynamic.resolve_env(bundle, record)["steps"] == before["steps"]
    active = [s["declared_in"] for s in bundle["ci_steps"] if s["chosen"] or s.get("by") == "assistant"]
    choice = {**web, "kind": "tests", "source": "project", "ci_steps": active}
    after, _ = dynamic._test_context(record, None, web, [choice], {}, {})
    assert sorted(s["packages"] for s in after["steps"]) == [["graphviz"], ["jq"]]


@pytest.mark.skipif(not os.environ.get("DAODAN_CI_PACKAGES_SMOKE"), reason="set DAODAN_CI_PACKAGES_SMOKE=1 to run a real container")
@pytest.mark.parametrize("events,unresolved", [("push", False), ("[push, release]", True)])
def test_real_actions_conditions_and_stack_scope(tmp_path, real_stack, events, unresolved):
    from daodan.core import modules, technologies
    project, manifest = tmp_path / "source", tmp_path / "out" / "manifest.sqlite"
    workflow_file = project / WORKFLOW
    workflow_file.parent.mkdir(parents=True)
    (project / "pyproject.toml").write_text('[project]\nname="sample"\nversion="1.0"\n[tool.pytest.ini_options]\n')
    (project / "main.py").write_text("raise RuntimeError('must never run')\n")
    workflow_file.write_text(f"""name: CI
on: {events}
jobs:
  publish:
    if: github.event_name == 'release'
    runs-on: ubuntu-latest
    env:
      SYSTEM_LIB: graphviz
    steps:
      - run: apt-get install -y "$SYSTEM_LIB"
      - run: pytest
  check:
    runs-on: ubuntu-latest
    steps:
      - run: apt-get install -y jq
      - run: pytest
  docs:
    runs-on: ubuntu-latest
    steps:
      - run: apt-get install -y pandoc
      - run: make docs
""")
    snapshot.read_project(project, manifest)
    with egress.analysis(str(project), allow_all_hosts=True):
        try:
            record = premap.write(manifest, sources=(premap.module_graph, premap.requirements, premap.python_tests,
                                                      mercury_ci), runner=container_runner.runner(manifest))
            selected = dynamic.ci_steps(record, record["tests"])
            assert [s["packages"] for s in selected["steps"]] == [["jq"]]
            assert not selected["env"]
            assert any("publish" in gap["path"] for gap in selected["gaps"]) is unresolved
            graph = modules.sync_with_premap(manifest, record)
            [module] = graph["modules"]
            assert "jq" in module["external"] and "pandoc" not in module["dependencies"]
            [unit] = technologies.ensure(manifest, facts=record)["units"]
            assert {lib["name"]: bool(lib.get("optional")) for lib in unit["libraries"]
                    if lib["ecosystem"] == "apt"} == {"jq": False, "pandoc": True}
        finally:
            print("network_decisions", egress.answered(str(project)), flush=True)


@pytest.mark.skipif(not os.environ.get("DAODAN_CI_PACKAGES_SMOKE"), reason="set DAODAN_CI_PACKAGES_SMOKE=1 to run a real container")
def test_python_web_start_without_a_manifest_uses_the_selected_install(tmp_path):
    project = tmp_path / "source"
    project.mkdir()
    (project / "web.py").write_text("import colorama\nfrom http.server import HTTPServer, SimpleHTTPRequestHandler\n"
                                    "HTTPServer(('127.0.0.1', 0), SimpleHTTPRequestHandler).serve_forever()\n")
    start = {"root": ".", "mode": "start", "runner": "python3", "argv": ["python3", "web.py"],
             "declared_in": "web.py", "needs_build": False, "port": None, "surface": "web"}
    proposal = {"kind": "prepares", "source": "proposal", "status": "added", "root": ".", "port": None,
                "argv": ["pip", "install", "colorama==0.4.6"], "why": "web.py imports colorama",
                "rests_on": ["web.py:1"], "declared_in": None}
    checked, gaps = commands.check({}, {"commands": [proposal]}, commands.project(project))
    assert not gaps
    record = commands.merged({"starts": [start]}, {"state": "ran", "output": checked})
    assert not app.plan(record, project=project)["beside"]["steps"]
    choice = {**start, "kind": "starts", "source": dynamic.source(start),
              "ci_steps": [record["ci_steps"][0]["declared_in"]]}
    # The app verifies a user-selected start over HTTP, including a port assigned by the kernel.
    plan = app.plan(record, project=project, choices=[choice], verify=True)
    assert len(plan["beside"]["steps"]) == 1
    with egress.analysis(str(project), allow_all_hosts=True):
        try:
            with egress.asking("app"):
                result = app.observe(project, plan, tmp_path / "runs")
            print("web", str(result)[:1000], flush=True)
            assert result["apps"][0]["state"] == "ready" and result["apps"][0]["port_source"] == "process", result
        finally:
            print("network_decisions", egress.answered(str(project)), flush=True)
