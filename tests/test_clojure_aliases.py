"""Measure project aliases using the pinned official Clojure CLI in Daodan's engine.

Decision rule, set before measurement: the alias listing alone cannot authorize a command.
The official project-only model must expose a main namespace via -m/--main or an explicit
exec function before offering -M or -X respectively. An alias for classpath changes alone
must be excluded, including one named :test. Callability and cwd are confirmed by a real
test result from each selected checkout. The model does not assign application roles or
validate required arguments, so those remain separate questions.

Official model: https://clojure.github.io/tools.deps.cli/clojure.tools.deps.cli.api-api.html
"""
from __future__ import annotations

import json
import os
import posixpath
import re

import pytest

from daodan.core import container, container_runner, egress, modules, premap, preparation, snapshot, stack_analyser, stack_recognition
from daodan.core.delegated_tasks import commands as command_box, runnable
from daodan.core.premap import clojure
from real_build_tools import checkout, report


ALIASES = ["clojure", "-Srepro", "-X:deps", "aliases", ":root", "nil", ":user", "nil"]
# Project data comes entirely from tools.deps. Print an EDN projection of its official model.
MODEL = """(require '[clojure.tools.deps :as deps])
(let [aliases (get-in (deps/create-edn-maps {:root nil :user nil}) [:project :aliases])]
  (prn (into (sorted-map)
             (for [[alias data] aliases]
               [alias (when (map? data) (select-keys data [:main-opts :exec-fn :ns-default]))]))))"""
MODEL_ARGV = ["clojure", "-Srepro", "-M:deps", "-e", MODEL]
TEST_RESULT = re.compile(r"(?m)^Ran [1-9]\d* tests? containing [1-9]\d* assertions?\.")  # CLI output


NEEDS_ENGINE = pytest.mark.skipif(os.environ.get("DAODAN_BUILD_TOOLS_SMOKE") != "1",
                                 reason="set DAODAN_BUILD_TOOLS_SMOKE=1 to run a real container")
CASES = pytest.mark.parametrize(("repository", "commit", "cwd", "call", "expected_model", "hosts"), (
    pytest.param("cognitect-labs/test-runner", "3f288f1f16d167723ad87cc35b1dfee3c1681e10", ".", "-M:test",
                 ':main-opts ["-m" "cognitect.test-runner"]', (), id="clojure-main-alias"),
    pytest.param("clojure/tools.namespace", "28d3f5713c441bc25bed98162c1b6f15428209cd", "modules/namespace",
                 "-X:test", ":exec-fn cognitect.test-runner.api/test", ("github.com",), id="clojure-exec-alias"),
    pytest.param("clojure/tools.deps", "7f0f8ac91d69103130e4a89a34a80a9ebdf0526b", ".",
                 None, ":test {}", (), id="clojure-classpath-alias"),
))


@NEEDS_ENGINE
@CASES
def test_official_clojure_cli_alias_models(tmp_path, repository, commit, cwd, call, expected_model, hosts):
    project = tmp_path / "project"
    checkout(project / cwd, repository, commit)
    install = f"{preparation.UNPACK_JDK}{clojure.SETUP}"
    queries = [ALIASES, MODEL_ARGV]
    if call:
        queries.append(["clojure", "-Srepro", call])
    commands = [{"argv": ["sh", "-ec", install], "phase": "prepare"},
                *({"argv": ["sh", "-c", f'{preparation.JAVA_USER_HOME}; exec "$@"', "clojure", *query],
                   "cwd": cwd, "phase": "prepare"} for query in queries)]
    scope = egress.name(project)
    with egress.analysis(scope):
        for host in hosts:
            egress.respond(host, scope, "once")
        run = container.run_commands(
            project, commands, image=preparation.IMAGE, out_dir=tmp_path / "out", env=preparation.ENV,
            inputs=lambda: {preparation.JDK_IN: preparation.fetched(*preparation.TEMURIN, "temurin-17.tar.gz"),
                            f"{preparation.IN}/{clojure.DOWNLOAD[2]}": preparation.fetched(*clojure.DOWNLOAD)},
        )
    setup, listed, model, *runtime = run["results"]
    assert setup["returncode"] == 0, (run, setup["stderr"])
    for phase, argv, result, witness in (("alias-list", ALIASES, listed, ":test (project)"),
                                          ("alias-model", MODEL_ARGV, model, expected_model)):
        evidence = result["stdout"].strip()
        report("clojure-cli", repository, commit, phase, argv, cwd=cwd,
               returncode=result["returncode"], verified=witness in evidence, evidence=evidence,
               gap="" if witness in evidence else result["stderr"][-1600:])
        assert result["returncode"] == 0 and witness in evidence, result
    if runtime:
        result, = runtime
        summary = TEST_RESULT.search(result["stdout"])
        report("clojure-cli", repository, commit, "test", queries[-1], cwd=cwd,
               returncode=result["returncode"], verified=summary is not None,
               evidence=summary.group() if summary else result["stdout"][-1600:],
               gap="" if summary else result["stderr"][-1600:])
        assert result["returncode"] == 0 and summary, result


@NEEDS_ENGINE
@CASES
def test_clojure_alias_integration(tmp_path, repository, commit, cwd, call, expected_model, hosts):
    project = tmp_path / "project"
    checkout(project / cwd, repository, commit)
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    run = container_runner.runner(manifest)
    scope = egress.name(project)
    with egress.analysis(scope):
        for host in hosts:
            egress.respond(host, scope, "once")
        record = premap.write(manifest, sources=(premap.module_graph, clojure), runner=run)
        path = posixpath.normpath(posixpath.join(cwd, clojure.MANIFEST))
        listings = [item for item in record.get("command_files", ()) if item["path"] == path]
        if not listings:
            report("clojure-cli", repository, commit, "adapter", clojure.LIST, cwd=cwd, gap=str(record["gaps"]))
        [listing] = listings
        nodes = {node["name"]: node for node in listing["nodes"]}
        assert not listing["partial"]
        assert all((node["root"], node["file"], node["line"], node["by"]) == (cwd, path, None, "tool")
                   for node in nodes.values())
        expected = ({"-M:test", "-X:test"} if call == "-M:test" else
                    {"-X:test"} if call == "-X:test" else {"-M:cve", "-M:lint", "-M:outdated"})
        assert set(nodes) == expected, nodes
        assert not record.get("starts") and not record.get("tests")
        graph = modules.sync_with_premap(manifest, record)
        owners = modules.owners_of(graph, path)
        [owner] = [module["id"] for module in graph["modules"] if module["id"] in owners
                   and module["kind"] == "clojure-project" and path in module["manifests"]]
        unit = command_box._units(graph)[owner]
        given = command_box.given(manifest, graph=graph, premap_record=record)
        calls = given["calls"][unit]
        assert {tuple(row["argv"]) for row in calls if row["root"] == cwd and row["declared_in"] == path} == {
            tuple(node["call"]) for node in nodes.values()}
        [row] = [row for row in runnable.given(manifest, graph=graph, premap_record=record)["modules"]
                 if row["unit"] == unit]
        assert row["root"] == cwd and set(row["commands"]) == expected, row
        report("clojure-cli", repository, commit, "adapter", clojure.LIST, cwd=cwd, returncode=0,
               evidence=f"{path} owned by {unit}. Command box carries {', '.join(sorted(expected))}.")
        if not call:
            return
        argv = nodes[call]["call"]
        result, = run([{"tool": clojure.NAME, "cwd": nodes[call]["root"], "argv": argv, "phase": "prepare"}])
        summary = TEST_RESULT.search(result["stdout"])
        report("clojure-cli", repository, commit, "test", argv, cwd=cwd,
               returncode=result["returncode"], verified=summary is not None,
               evidence=summary.group() if summary else result["stdout"][-1600:],
               gap="" if summary else result["stderr"][-1600:])
        assert result["returncode"] == 0 and summary, result


@CASES
def test_real_clojure_stack(tmp_path, monkeypatch, real_stack, repository, commit, cwd, call, expected_model, hosts):
    project = tmp_path / "project"
    checkout(project / cwd, repository, commit)
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    raw_signs = []
    scan = stack_analyser.run

    def observe(*args, **kwargs):
        payload = scan(*args, **kwargs)
        pending = [payload]
        while pending:
            component = pending.pop()
            pending.extend(component.get("childs") or ())
            raw_signs.extend(sign for sign in component.get("evidence") or ()
                             if sign.get("tech") == "clojure" or sign.get("value") == ".clj")
        return payload

    monkeypatch.setattr(stack_analyser, "run", observe)
    stack = stack_recognition.ensure(manifest)
    ids = stack_recognition.ids(stack)
    assert ids is not None, stack["gaps"]
    recognized = "clojure" in ids
    report("clojure-cli", repository, commit, "stack", ["stack-analyser"], cwd=cwd,
           returncode=0 if recognized else None,
           evidence=f"Recognized IDs: {ids}. Raw Clojure or .clj evidence: {raw_signs[:6]}. Stack gaps: {stack['gaps'][:6]}",
           gap="" if recognized else "the stack step recorded no Clojure ID")
    record = premap.write(manifest, sources=(clojure,))
    assert any(source["source"].startswith("clojure@") and source["state"] == "not_run"
               for source in record["sources"]), record["sources"]


def test_unreadable_clojure_model_leaves_a_gap_without_command_nodes(tmp_path):
    project = tmp_path / "project"
    project.mkdir()
    (project / "deps.edn").write_text("{:aliases {", encoding="utf-8")
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest, sources=(clojure,), runner=lambda commands: [
        {"returncode": 1, "stdout": f"{clojure.HEADER}\n-X:invented\n", "stderr": "invalid EDN"} for _ in commands])
    assert not record.get("command_files")
    assert any(gap["kind"] == "model_failed" and gap["path"] == "deps.edn" and "invalid EDN" in gap["detail"]
               for gap in record["gaps"])


def test_colocated_command_evidence_prefers_the_manifest_owner_and_keeps_shared_files(tmp_path):
    project = tmp_path / "project"
    project.mkdir()
    for path, body in (("pom.xml", "<project/>"), ("deps.edn", "{}"), ("README.md", "# Mixed build")):
        (project / path).write_text(body, encoding="utf-8")
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    graph = {"modules": [{"id": name, "name": name, "paths": ["."], "excluded": [], "provenance": "build",
                          "manifests": [path]}
                         for name, path in (("maven", "pom.xml"), ("clojure", "deps.edn"))]}
    given = command_box.given(manifest, graph=graph, premap_record={})
    assert set(given["evidence"]["maven"]) == {"pom.xml", "README.md"}
    assert set(given["evidence"]["clojure"]) == {"deps.edn"}


def test_clojure_unit_waits_for_the_model_restore_and_runner_family(tmp_path):
    from daodan.core import build_units
    from daodan.core.dynamic import runner as dynamic_runner

    project = tmp_path / "project"
    project.mkdir()
    (project / "deps.edn").write_text("{:deps {}}\n", encoding="utf-8")
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    sources = (premap.module_graph, clojure)
    pending = premap.write(manifest, sources=sources)
    assert "deps.edn" not in build_units.READERS and not pending.get("units")
    assert any(g["kind"] == "model_not_run" and g["source"] == premap.label(clojure) for g in pending["gaps"])
    [gap] = [g for g in pending["gaps"] if g["kind"] == "model_unit_missing"]
    assert gap["path"] == "deps.edn" and gap["cause"] and gap["remedy"]
    record = premap.write(manifest, sources=sources, runner=lambda commands: [
        {"returncode": 0, "stdout": clojure.HEADER, "stderr": ""} for _ in commands])
    [unit] = record["units"]
    assert (unit["kind"], unit["manifest"], unit["sources"]) == ("clojure-project", "deps.edn", [premap.label(clojure)])
    graph = modules.sync_with_premap(manifest, record)
    assert any(m["kind"] == "clojure-project" and "deps.edn" in m["manifests"] for m in graph["modules"])
    assert preparation.restores(["deps.edn"]) == {"clojure": ["."]}
    assert dynamic_runner.family({"runner": "clojure"}, {}) == "clojure"
    own = dynamic_runner.restored(project, {"apps": [{"root": ".", "family": "clojure", "runner": "clojure",
                                                      "argv": ["clojure", "-Srepro", "-M:test"]}]})
    assert any("clojure -Srepro -P -M:test" in line for line in own["lines"])


@NEEDS_ENGINE
def test_real_clojure_unit_and_runner_offline_execute(tmp_path):
    """The CLI reads the test-runner unit in the container. The runner prepares its alias and executes offline."""
    from daodan.core.dynamic import app as dynamic_app

    repository, commit = "cognitect-labs/test-runner", "3f288f1f16d167723ad87cc35b1dfee3c1681e10"
    project = tmp_path / "project"
    checkout(project, repository, commit)
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest, sources=(clojure,), runner=container_runner.runner(manifest))
    assert any(u["kind"] == "clojure-project" and u["manifest"] == "deps.edn" for u in record["units"])

    start = {"root": ".", "mode": "run", "runner": "clojure", "argv": ["clojure", "-Srepro", "-M:test"],
             "declared_in": "deps.edn", "port": None, "needs_build": False}
    planned = dynamic_app.plan({**record, "starts": [start]}, project=project)
    assert [one["family"] for one in planned["apps"]] == ["clojure"], planned
    scope = egress.name(project)
    with egress.analysis(scope):
        egress.respond("repo.clojars.org", scope, "once")
        observed = dynamic_app.observe(project, planned, tmp_path / "clj-observe")
    said = json.dumps(observed.get("gaps") or [])
    ran = bool(observed.get("apps")) and "exited with code 0" in said and "DAODAN-RESTORE-FAILED" not in said
    report("clojure-cli", repository, commit, "runner", start["argv"],
           returncode=0 if ran else None, verified=ran,
           evidence="tools.deps unit + family=clojure prepared -P and ran -M:test offline (exit 0)" if ran else "",
           gap="" if ran else said[-1500:])
    assert ran, observed
