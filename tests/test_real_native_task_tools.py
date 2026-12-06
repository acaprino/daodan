"""Verify build tools on pinned upstream checkouts through Daodan's engine on Modal."""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil

import pytest

from daodan.core import container, container_runner, egress, modules, premap, preparation, snapshot
from daodan.core.dynamic import app
from daodan.core.premap import task_commands
from daodan.core.snapshot_store import open_snapshot
from real_build_tools import checkout, report


pytestmark = pytest.mark.skipif(
    os.environ.get("DAODAN_BUILD_TOOLS_SMOKE") != "1", reason="requires Daodan's container engine on Modal",
)

TASK_CASES = (
    pytest.param(premap.make, "antirez/kilo", "323d93b29bd89a2cb446de90c4ed4fea1764176e",
                 "Makefile", "kilo", [], [], {}, ["test", "-x", "kilo"], "", id="make"),
    pytest.param(task_commands.just, "casey/just", "2638e9c0941edb1f409da7426fa7842887656973",
                 "justfile", "quine", [], [], {}, [], "It was a quine!", id="just"),
    pytest.param(task_commands.task, "go-task/task", "19bf8757e1f557c36fe074eb947b44d443af3016",
                 "Taskfile.yml", "sleepit:run", ["--", "version"], ["go"], {}, [],
                 "sleepit version", id="task"),
    pytest.param(task_commands.task, "CircleCI-Public/chunk-cli", "c2df69bfa0e81b05ea75bff29421d859d2315983",
                 "Taskfile.yml", "build", [], ["go"], {}, ["test", "-x", "dist/chunk"], "", id="task-chunk"),
    pytest.param(task_commands.mise, "alexrios/uuid", "ac4752a42b01a798e87a4e21c7feb32c2f425dc0",
                 ".mise.toml", "test", [], ["zig"], {
                     "PATH": f"{preparation.T}/zig:{preparation.PATH}",
                     "MISE_TRUSTED_CONFIG_PATHS": container.WORKDIR,
                     "MISE_TASK_RUN_AUTO_INSTALL": "false",
                 }, [], "", id="mise"),
)
COMPOSE_REPOSITORY = "docker/awesome-compose"
COMPOSE_COMMIT = "2fee7d3e736cd8a6576bdbc8ac8b85508b5f5959"
OTEL_DEMO = ("open-telemetry/opentelemetry-demo", "b825c7c257268081dcfeff52d0f053fce1ef2561")
LINKDING = ("sissbruecker/linkding", "27b7303baf41bb28babc610ac8eaa486e1ddfab5")
# Public image origins documented at https://docs.docker.com/desktop/enterprise/allow-list/.
DOCKER_HUB = ("registry-1.docker.io", "auth.docker.io", "production.cloudfront.docker.com")


def _queries(source, manifest: Path) -> list[dict]:
    with open_snapshot(manifest) as store:
        return source.commands(premap.Context(manifest, store))


def _find_target(record: dict, file: str, name: str) -> dict | None:
    return next((node for listing in record.get("command_files", ()) if listing["path"] == file
                 for node in listing["nodes"] if node["name"] == name and node["by"] == "tool"), None)


@pytest.mark.parametrize(("source", "repository", "commit", "file", "target", "args", "needs",
                          "env", "verify", "expected"), TASK_CASES)
def test_real_task_target_runs_in_daodan(tmp_path, source, repository, commit, file, target, args, needs, env,
                                         verify, expected):
    project = tmp_path / "project"
    checkout(project, repository, commit)
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    run = container_runner.runner(manifest)
    queries = _queries(source, manifest)
    query = next((query["argv"] for query in queries if query["cwd"] == "."), [])
    record = premap.write(manifest, sources=(source,), runner=run)
    node = _find_target(record, file, target)
    if node is None:
        report(source.NAME, repository, commit, "discovery", query, gap=str(record["gaps"]))
        pytest.fail(f"{file}:{target} was not discovered")
    report(source.NAME, repository, commit, "discovery", query, cwd=node["root"], returncode=0,
           evidence=f"{node['file']}:{node['line']} → {' '.join(node['call'])}")

    argv = [*node["call"], *args]
    commands = [{"tool": source.NAME, "cwd": node["root"], "argv": argv, "needs": needs, "env": env}]
    if verify:
        commands.append({"tool": source.NAME, "cwd": node["root"], "argv": verify})
    try:
        result, *checks = run(commands)
    except (container.Gap, RuntimeError) as error:
        log = manifest.parent / "premap-runs" / source.NAME / "prepare.log"
        detail = log.read_text(encoding="utf-8", errors="replace")[-1800:] if log.is_file() else ""
        report(source.NAME, repository, commit, "target", argv, cwd=node["root"], evidence=detail, gap=str(error))
        raise
    outcomes = [result, *checks]
    code = next((item["returncode"] for item in outcomes if item["returncode"] != 0), 0)
    matched = expected in result["stdout"]
    evidence = (result["stdout"] + result["stderr"])[-1200:]
    if verify and code == 0:
        evidence += f"Verified: {' '.join(verify)}"
    report(source.NAME, repository, commit, "target", argv, cwd=node["root"],
           returncode=code if matched or code else None, evidence=evidence,
           gap=f"expected output: {expected!r}" if not matched else "")
    assert code == 0 and matched, outcomes


def test_real_compose_service_built_and_started_with_daodan(tmp_path):
    checkout_root = tmp_path / "checkout"
    checkout(checkout_root, COMPOSE_REPOSITORY, COMPOSE_COMMIT)
    # Snapshot treats a Git worktree as one project. Copy this unmodified, self-contained example in isolation.
    project = tmp_path / "flask"
    shutil.copytree(checkout_root / "flask", project)
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest, sources=(premap.compose, premap.dockerfile),
                          runner=container_runner.runner(manifest))
    for source, field in ((premap.compose, "command_files"), (premap.dockerfile, "docker_builds")):
        commands = _queries(source, manifest)
        query = next((command["argv"] for command in commands if command["cwd"] == "."), [])
        found = record.get(field, ())
        if not found:
            report(source.NAME, COMPOSE_REPOSITORY, COMPOSE_COMMIT, "discovery", query,
                   cwd="flask", gap=str(record["gaps"]))
        else:
            report(source.NAME, COMPOSE_REPOSITORY, COMPOSE_COMMIT, "discovery", query,
                   cwd="flask", returncode=0, evidence=f"{len(found)} {field} entries")
    node = _find_target(record, "compose.yaml", "web")
    build = next((entry for entry in record.get("docker_builds", ()) if entry["dockerfile"] == "app/Dockerfile"), None)
    assert node and node["call"] == ["docker", "compose", "up", "web"], record
    assert build and build["context"] == "app" and [stage["name"] for stage in build["stages"]][:1] == ["builder"]
    planned = app.plan(record, project=project)
    assert any(item["image"].get("compose_service") == "web" for item in planned["apps"]), planned
    out = tmp_path / "observe"
    name = egress.name(project)
    with egress.analysis(name):
        for host in DOCKER_HUB:
            egress.respond(host, name, "once")
        observed = app.observe(project, planned, out)
    ready = any(item["state"] == "ready" and item["port"] == 8000 for item in observed.get("apps", ()))
    receipt = out / container.RECORD_NAME
    rows = (json.loads(row) for row in receipt.read_text(encoding="utf-8").splitlines()) if receipt.is_file() else ()
    image = next((row for row in rows if row["phase"] == "image_build"), {})
    built = image.get("outcome") == "built"
    approval = f"on this temporary checkout only: {', '.join(DOCKER_HUB)}"
    report("buildkit", COMPOSE_REPOSITORY, COMPOSE_COMMIT, "image", ["buildctl", "build", "--opt", "target=builder"],
           cwd="flask", returncode=0 if built else None, evidence=f"Build and image import; {approval}",
           gap="" if built else str(image.get("cause") or observed.get("gaps"))[-2000:])
    # Daodan runs the service with its own container runner from the Compose model.
    report("compose", COMPOSE_REPOSITORY, COMPOSE_COMMIT, "service", node["call"], cwd="flask",
           returncode=0 if ready else None, evidence="Daodan checks web readiness on port 8000",
           gap="" if ready else str(observed)[-1800:])
    assert built, (image, observed)
    assert ready, observed


@pytest.mark.parametrize(("case", "compose_file", "service"), [
    (OTEL_DEMO, "compose.yaml", "cart"),
    (LINKDING, "docker-compose.yml", "linkding"),
])
def test_real_compose_lists_services_without_resolving_environment(tmp_path, case, compose_file, service):
    """Names are usable when the official CLI lists them without required values or files."""
    project = tmp_path / "project"
    checkout(project, *case)
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    queries = _queries(premap.compose, manifest)
    argv = next(query["argv"] for query in queries if "--services" in query["argv"] and query["argv"][2] == compose_file)
    record = premap.write(manifest, sources=(premap.compose,), runner=container_runner.runner(manifest))
    partial = any(one["path"] == compose_file and one["partial"] for one in record.get("command_files", ()))
    node = _find_target(record, compose_file, service)
    model_gap = next((gap["detail"] for gap in record["gaps"]
                      if gap["kind"] == "model_failed" and gap["path"] == compose_file), "")
    verified = bool(node and partial and model_gap)
    report("compose", *case, "discovery", argv, returncode=0 if verified else None,
           evidence=" ".join(node["call"]) if node else "", gap=model_gap)
    assert verified, record["gaps"]
    assert node["root"] == "." and node["call"] == ["docker", "compose", "up", service]
    assert not any(one["declared_in"].startswith(f"{compose_file}#") for one in record.get("starts", ()))


def test_real_otel_cart_build_is_owned_by_the_cart_module(tmp_path):
    project = tmp_path / "project"
    checkout(project, *OTEL_DEMO)
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest, sources=(premap.compose, premap.dockerfile),
                          runner=container_runner.runner(manifest))
    graph = modules.write_graph(manifest, edges=False)
    dockerfile = "src/cart/src/Dockerfile"
    owners = modules.owners_of(graph, dockerfile)
    cart = next((module for module in graph["modules"] if module["id"] in owners
                 and module["name"] == "cart"), None)
    start = _find_target(record, "compose.yaml", "cart")
    builds = [one for one in record.get("docker_builds", ()) if one["dockerfile"] == dockerfile]
    verified = cart is not None and any(build["context"] == "." for build in builds)
    report("buildkit", *OTEL_DEMO, "module", ["daodan-dockerfile", "--compose", "compose.yaml"],
           returncode=0 if verified else None,
           evidence=f"cart owns {dockerfile}; build context: ." if verified else "",
           gap="" if verified else str(record["gaps"])[:1500])
    assert cart, owners
    assert any(build["context"] == "." for build in builds), builds
    assert start and start["call"] == ["docker", "compose", "up", "cart"], record["gaps"]


def test_real_otel_cart_runs_its_own_tests(tmp_path):
    project = tmp_path / "project"
    checkout(project, *OTEL_DEMO)
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    # Cart's Dockerfile tests this csproj. It also resolves the protobuf files from the original checkout.
    cwd = "src/cart"
    csproj = "./tests/cart.tests.csproj"
    restore = ["dotnet", "restore", csproj]
    tests = ["dotnet", "test", csproj, "--no-restore", "--configuration", "Release"]
    results = container_runner.runner(manifest)([
        {"tool": "dotnet", "argv": restore, "cwd": cwd, "phase": "prepare"},
        {"tool": "dotnet", "argv": tests, "cwd": cwd, "phase": "execute"},
    ])
    for phase, argv, result in zip(("restore", "test"), (restore, tests), results):
        said = result["stdout"] + "\n" + result["stderr"]
        verified = phase == "restore" or "Passed!" in said
        report("dotnet", *OTEL_DEMO, phase, argv, cwd=cwd, returncode=result["returncode"],
               verified=verified, evidence=said.strip()[-1800:])
        assert result["returncode"] == 0 and verified, said
