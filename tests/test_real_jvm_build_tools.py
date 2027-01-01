"""Verify JVM and .NET build tools against pinned public projects in Daodan's engine."""
from __future__ import annotations

import os
import re
import shutil

import pytest

from daodan.core import container, container_runner, egress, modules, premap, snapshot, stack_recognition
from daodan.core.premap import ant, dotnet, gradle, maven, sbt
from real_build_tools import checkout, report


CASES = (
    pytest.param(maven, "apache/commons-csv", "e14ef86d34211f9d1b9b6040c5f6dbafc93ba907", ".",
                 "maven-module", "pom.xml", ["mvn", "-B", "-ntp", "test"], "test", id="maven"),
    pytest.param(gradle, "gradle/gradle-build-scan-quickstart", "23910b3662d17ba42b8f1e43b15cf415172462f4", ".",
                 "gradle-project", "build.gradle.kts",
                 ["gradle", "--no-daemon", "--no-scan", "--console=plain", "test"], "test", id="gradle"),
    pytest.param(sbt, "scala/scala-java8-compat", "689ce22553e81f5302c9eb25ee543bc963144d49", ".",
                 "sbt-project", "build.sbt",
                 [*sbt.SBT.split(), "testOnly scala.compat.java8.FutureConvertersTest"], "test", id="sbt"),
    pytest.param(ant, "apache/ant", "4cf0cdeecacdc2c4e7c33a38ed999f299b886a61", ".",
                 "ant-project", "build.xml", ["ant", "jars"], "build", id="ant"),
    pytest.param(dotnet, "dotnet/samples", "3810558800760fc39282cc939bac645735514209",
                 "core/console-apps/HelloMsBuild", "dotnet-project", "Hello.csproj",
                 ["dotnet", "run", "--project", "Hello.csproj", "--no-restore"], "start", id="dotnet"),
)
JVM_CASES = pytest.mark.parametrize(
    ("adapter", "repository", "commit", "subfolder", "kind", "build_file", "argv", "phase"), CASES,
)

# Explicit answers for this ephemeral checkout. These are fixed hosts of the production adapters.
TOOL_HOSTS = {"gradle": ("dl.google.com",), "sbt": ("scala.jfrog.io",)}
DISCOVERY = {
    "maven": ["mvn", "-B", "-ntp", "-q", maven.HELP, "-Dverbose"],
    "gradle": ["gradle", "--no-daemon", "--console=plain", "-q", "--init-script", "gradle_model.gradle", "help"],
    "sbt": [*sbt.SBT.split(), "projects", "show <project>/thisProject"],
}
# The patterns read tool output, not source. They distinguish actual tests/artifacts from a no-op exit 0.
OUTCOME = {
    "maven": r"Tests run: [1-9]\d*, Failures: \d+, Errors: \d+, Skipped: \d+",
    "gradle": r"(?m)^> Task :test\s*$",
    "sbt": r"(?:Passed|Failed): Total [1-9]\d*, Failed \d+, Errors \d+, Passed \d+",
    "ant": r"Building jar: [^\n]*/ant\.jar",
    "dotnet": r"Hello World!",
}


def _snapshot(tmp_path, repository, commit, subfolder):
    source = tmp_path / "source"
    checkout(source, repository, commit)
    project = source
    if subfolder != ".":
        project = shutil.copytree(source / subfolder, tmp_path / "project")
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    return project, manifest


@pytest.mark.skipif(os.environ.get("DAODAN_BUILD_TOOLS_SMOKE") != "1",
                    reason="set DAODAN_BUILD_TOOLS_SMOKE=1 to run a real container")
@JVM_CASES
def test_real_jvm_build_tool(tmp_path, monkeypatch, adapter, repository, commit, subfolder, kind, build_file, argv,
                             phase):
    from test_real_native_task_tools import _approving

    project, manifest = _snapshot(tmp_path, repository, commit, subfolder)
    tool = adapter.NAME
    runner = container_runner.runner(manifest)
    model_commands, model_results = [], []

    def observe(commands, toolchains=(), refused=()):
        model_commands.extend(commands)
        results = runner(commands, toolchains=toolchains, refused=refused)
        model_results.extend(results)
        return results

    # each host a step asks for is answered once on this checkout, as a person would in the app: the toolchain's
    # before the step starts, the others while the run's gateway holds their connection
    with _approving(str(project.resolve()), monkeypatch) as asked:
        hosts = TOOL_HOSTS.get(tool, ())
        for host in hosts:
            egress.respond(host, str(project.resolve()), "once")
        record = premap.write(manifest, sources=(adapter,), runner=observe)
        found = [unit for unit in record["units"] if unit["kind"] == kind and unit.get("manifest") == build_file]
        gaps = [f"{gap.get('path') or '.'}: {gap['detail']}" for gap in record.get("gaps", ())
                if gap.get("source", "").split("@", 1)[0] == tool]
        version = record["sources"][0]["source"] if record.get("sources") else tool
        evidence = f"{version}; " + (f"module {found[0].get('name')} at {build_file}" if found else "no model module")
        if hosts:
            evidence += f"; benchmark-only approval: {', '.join(hosts)}"
        result = model_results[0] if model_results else {}
        discovery = DISCOVERY.get(tool, model_commands[0]["argv"] if model_commands else [])
        gap = " | ".join(gaps) or ("" if found else "the native model returned no matching unit")
        report(tool, repository, commit, "discovery", discovery,
               cwd=subfolder, returncode=result.get("returncode") if found or result.get("returncode") else None,
               evidence=evidence, gap=gap)
        assert found, gap

        graph = modules.sync_with_premap(manifest, record)
        owners = modules.owners_of(graph, build_file)
        assert any(module["id"] in owners and module["provenance"] == "build"
                   and found[0]["name"] in [module["name"], *module["aliases"]]
                   for module in graph["modules"]), build_file
        command = {"tool": tool, "cwd": ".", "argv": argv, "phase": "prepare"}
        commands = [command]
        if adapter is maven:
            # The pinned CSV fixture assumes the JVM's default charset is UTF-8.
            command["env"] = {"LC_ALL": "C.UTF-8"}
        if adapter is ant:
            [target] = [node for file in record["command_files"] for node in file["nodes"]
                        if node["call"] == argv and node["file"] == build_file]
            command.update({"argv": target["call"], "cwd": target["root"], "phase": "execute"})
        if adapter is dotnet:
            [start] = [row for row in record["starts"] if row["declared_in"] == build_file]
            assert argv == [*start["argv"], "--no-restore"]
            command.update({"cwd": start["root"], "phase": "execute", "env": {"DOTNET_ROLL_FORWARD": "Major"}})
            commands.insert(0, {"tool": tool, "cwd": ".", "argv": ["dotnet", "restore", build_file], "phase": "prepare"})
        try:
            answers = runner(commands)
        except (container.Gap, RuntimeError) as error:
            gap = error.cause if isinstance(error, container.Gap) else str(error)
            report(tool, repository, commit, phase, argv, cwd=subfolder, gap=gap)
            pytest.fail(gap)
        assert len(answers) == len(commands)
        for index, (attempt, answer) in enumerate(zip(commands, answers)):
            stdout = answer["stdout"] or ""
            output = stdout + "\n" + (answer["stderr"] or "")
            returncode = answer["returncode"]
            final = index == len(commands) - 1
            observed = re.findall(OUTCOME[tool], stdout) if final else []
            gap = " | ".join(item["detail"] for item in answer.get("gaps", ()))
            evidence = observed[-1].strip() if observed else output.strip()[-900:]
            if attempt.get("env"):
                evidence += "; " + ", ".join(f"{key}={value}" for key, value in attempt["env"].items())
            if final and asked:
                evidence += f"; answered once on this checkout: {', '.join(sorted(asked))}"
            if final and returncode == 0 and not observed:
                report(tool, repository, commit, phase, attempt["argv"], cwd=subfolder,
                       evidence=evidence, gap=gap or "exited without running the expected project work")
            else:
                report(tool, repository, commit, phase if final else "restore", attempt["argv"], cwd=subfolder,
                       returncode=returncode, evidence=evidence, gap=gap)
            assert returncode == 0, output[-6000:]
            if final:
                assert observed, output[-6000:]


@JVM_CASES
def test_real_jvm_stack(tmp_path, real_stack, adapter, repository, commit, subfolder, kind, build_file, argv, phase):
    _, manifest = _snapshot(tmp_path, repository, commit, subfolder)
    tool = adapter.NAME
    stack = stack_recognition.ensure(manifest)
    recorded = stack_recognition.tools(stack)
    command = ["node", "cli.mjs", "<checkout>", "--output", "<output>", "--perimeter", "<perimeter>"]
    if recorded is None:
        report(tool, repository, commit, "stack", command, cwd=subfolder,
               gap=" | ".join(gap["detail"] for gap in stack["gaps"]))
    assert recorded is not None, stack["gaps"]
    record = premap.write(manifest, sources=(adapter,))
    routed = any(source["source"].split("@", 1)[0] == tool and source["state"] == "not_run"
                 for source in record["sources"])
    if tool in recorded:
        report(tool, repository, commit, "stack", command, cwd=subfolder, returncode=0 if routed else 1,
               evidence=f"recognized {tool}; native model selected" if routed else f"recognized {tool}",
               gap="" if routed else "native model filtered out")
    else:
        report(tool, repository, commit, "stack", command, cwd=subfolder,
               evidence=f"{build_file} selects the native model" if routed else "native model filtered out",
               gap=f"stack-analyser emitted no {tool} ID")
        assert adapter is ant, recorded
    assert routed, record["sources"]


# Ant alone, `<junit fork="yes">` in the target `Cryptography`, JUnit 4.13 in jar/, Java 8 sources (rjo1970/dumbster
# needs javax.activation, which left the JDK after 8; hunterhacker/jdom compiles at source 1.5: neither builds on 17)
CRYPTOGRAPHY = ("norkator/cryptography", "d5dd097447f36fc6b17b201b7be05cb739df62ab")


@pytest.mark.skipif(os.environ.get("DAODAN_BUILD_TOOLS_SMOKE") != "1",
                    reason="set DAODAN_BUILD_TOOLS_SMOKE=1 to run a real container")
def test_real_ant_target_that_runs_junit_is_observed_by_the_jvm_recorder(tmp_path):
    """Ant's model names `Cryptography`, whose own tasks run `<junit fork="yes">`; the dynamic step runs
    `ant Cryptography` as written, Ant's forks under the JVM agent, and places the calls its tests made."""
    from daodan.core.dynamic import jvm
    project, manifest = _snapshot(tmp_path, *CRYPTOGRAPHY, ".")
    record = premap.write(manifest, sources=(ant,), runner=container_runner.runner(manifest))
    tests = record.get("tests") or []
    found = [(one["runner"], one["argv"]) for one in tests] == [("ant", ["ant", "Cryptography"])]
    report("ant", *CRYPTOGRAPHY, "discovery", ["java", ant.WRAPPER, "build.xml"], returncode=0 if found else None,
           evidence=f"tests {tests}", gap="" if found else str(record.get("gaps"))[-1500:])
    assert found, (tests, record.get("gaps"))
    files = sorted(path.relative_to(project).as_posix() for path in project.rglob("*")
                   if path.is_file() and ".git" not in path.relative_to(project).parts)
    planned = jvm.plan(record, files, lambda rel: (project / rel).read_text(encoding="utf-8", errors="replace"))
    [run] = planned["runs"]
    observed = jvm.observe(project, planned, tmp_path / "observe")
    [done] = observed.get("runs") or [{}]
    sites = len(observed.get("sites") or ())
    ran = observed.get("state") == "ran" and done.get("state") == "ran" and done.get("tests", 0) > 0 and sites > 0
    report("ant", *CRYPTOGRAPHY, "tests", run["argv"], returncode=done.get("exit_code"), verified=ran,
           evidence=f"{done.get('tests')} JUnit tests ({done.get('failures')} failures, {done.get('errors')} errors) "
                    f"in {done.get('jvms')} JVMs under the agent; {sites} call sites placed" if ran else "",
           gap="" if ran else str({key: observed.get(key) for key in ("state", "cause", "runs", "gaps")})[-2000:])
    assert ran, observed


SCALA_JAVA8 = ("scala/scala-java8-compat", "689ce22553e81f5302c9eb25ee543bc963144d49")


@pytest.mark.skipif(os.environ.get("DAODAN_BUILD_TOOLS_SMOKE") != "1",
                    reason="set DAODAN_BUILD_TOOLS_SMOKE=1 to run a real container")
def test_real_sbt_model_and_jvm_agent_observe(tmp_path):
    """scala/scala-java8-compat: `premap.sbt` emits units, builds, tests and command_files; Step 7 (`dynamic/jvm.py`)
    runs `update Test/compile` in `prepare`, then executes `testOnly scala.compat.java8.FutureConvertersTest` offline
    under the JVM bytecode agent recording real Java call sites."""
    from daodan.core.dynamic import jvm
    project, manifest = _snapshot(tmp_path, *SCALA_JAVA8, ".")
    scope = str(project.resolve())
    with egress.analysis(scope):
        for host in container_runner.TOOLS["sbt"]["hosts"]:
            egress.respond(host, scope, "once")
        record = premap.write(manifest, sources=(sbt,), runner=container_runner.runner(manifest))
        sbt_tests = [t for t in record.get("tests") or () if t.get("runner") == "sbt"]
        nodes = {n["name"]: n for cf in record.get("command_files") or () for n in cf["nodes"]}
        modeled = bool(sbt_tests and record.get("builds") and nodes)
        report("sbt", *SCALA_JAVA8, "model-facets", ["sbt", "projects"],
               returncode=0 if modeled else None, verified=modeled,
               evidence=f"builds={len(record.get('builds') or ())}, tests={len(sbt_tests)}, nodes={len(nodes)}" if modeled else "",
               gap="" if modeled else str(record.get("gaps"))[-1500:])
        assert modeled, (sbt_tests, nodes, record.get("gaps"))

        focused = {**record, "tests": [{
            "root": ".", "runner": "sbt",
            "argv": ["sbt", "-batch", "-no-colors", "testOnly scala.compat.java8.FutureConvertersTest"],
            "declared_in": "build.sbt", "by": "user",
        }]}
        files = sorted(path.relative_to(project).as_posix() for path in project.rglob("*")
                       if path.is_file() and ".git" not in path.relative_to(project).parts)
        planned = jvm.plan(focused, files, lambda rel: (project / rel).read_text(encoding="utf-8", errors="replace"))
        [run] = planned["runs"]
        observed = jvm.observe(project, planned, tmp_path / "sbt-observe")
    [done] = observed.get("runs") or [{}]
    sites = len(observed.get("sites") or ())
    ran = bool(observed.get("state") == "ran" and done.get("state") == "ran"
               and done.get("exit_code") == 0 and done.get("tests", 0) > 0)
    report("sbt", *SCALA_JAVA8, "observe", run["argv"], returncode=done.get("exit_code"), verified=ran,
           evidence=f"tests={done.get('tests')}, jvms={done.get('jvms')}, sites={sites}" if ran else "",
           gap="" if ran else str({k: observed.get(k) for k in ("state", "cause", "runs", "gaps")})[-2000:])
    assert ran, observed
