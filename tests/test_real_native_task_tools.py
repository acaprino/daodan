"""Verify build tools on pinned upstream checkouts through Daodan's engine."""
from __future__ import annotations

from contextlib import contextmanager
import contextvars
import json
import posixpath
import os
from pathlib import Path
import re
import shutil
from threading import Event, Thread

import pytest

from daodan.core import container, container_runner, dynamic, egress, modules, premap, preparation, snapshot
from daodan.core.delegated_tasks import commands, module_commands
from daodan.core.dynamic import app, runner as app_runner
from daodan.core.premap import task_commands
from daodan.core.snapshot_store import open_snapshot
from real_build_tools import checkout, report


pytestmark = pytest.mark.skipif(
    os.environ.get("DAODAN_BUILD_TOOLS_SMOKE") != "1", reason="set DAODAN_BUILD_TOOLS_SMOKE=1 to run a real container",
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
MONGOOSE = ("cesanta/mongoose", "c80fbf29c820418b070e803fbcc57e68a385085f")  # 7.20
ZLIB = ("madler/zlib", "51b7f2abdade71cd9bb0e7a373ef2610ec6f9daf")  # v1.3.1: a configure of its own, Makefile.in
# mise.toml's own tasks: brunost's zig 0.16.0 builds the interpreter (`build`) and serves its demo (`demo:start`, 8765);
# the outage checker's `serve` serves docs/ with the image's Python (8000, its usage flag's default)
BRUNOST = ("atomfinger/brunost", "648174e1ef3d2a7453adf47d31e8ecd547489875")
OUTAGES = ("NeckBeardPrince/nes-outage-status-checker", "c1b92f9542e27df7ef8f352d089a084b3009164c")
STARTPAGE = ("pivoshenko/catppuccin-startpage", "9beb2f4518c76b1845eb9a3516e63452029feb8a")  # just: python3 http.server
PIPELY = ("thechangelog/pipely", "1b0c914fe7e81ec07177b2de3827a98c4dd1b62d")  # imports just/*.just, which import more
INK = ("RemyVim/ink-if-story-template", "ec38b1d8190777232f0861d91b16465b204fae8c")  # task serve: python3 http.server
FRONTPAGE = ("koaning/arxiv-frontpage", "96c7e55517e16c25959fdf6c8cce11d1752c2c9e")  # a lower-case taskfile.yml
COMPOSE_REPOSITORY = "docker/awesome-compose"
COMPOSE_COMMIT = "2fee7d3e736cd8a6576bdbc8ac8b85508b5f5959"
OTEL_DEMO = ("open-telemetry/opentelemetry-demo", "b825c7c257268081dcfeff52d0f053fce1ef2561")
LINKDING = ("sissbruecker/linkding", "27b7303baf41bb28babc610ac8eaa486e1ddfab5")
TUDUDI = ("chrisvel/tududi", "71da9d7b34dfd1600657e9c5ddf40420206fd263")
# a stage a CI step builds by name: `docker build --target test .` in a step, and build-push-action's `target: test`
# (znapzend's CPAN over plain HTTP and gitopscli's bind of `.git` are the limits buildkit.md names)
COVID_SIM = ("mrc-ide/covid-sim", "b719de9df5909f8fc47753dd1d2baf89fc415943")
DOCKER_CI = ("BretFisher/docker-ci-automation", "0608ac3f115b2ed4905bf1ae9a9fb168aad6c798")
XANDIKOS = ("jelmer/xandikos", "2e5e3c583558506beafdbbfcd3c265f7d0430181")  # a `Containerfile` alone, no Compose
# Public image origins documented at https://docs.docker.com/desktop/enterprise/allow-list/, and the S3 bucket the
# registry redirected the blobs to on Modal (6 December 2026, compose-runtime.json's first run).
DOCKER_HUB = ("registry-1.docker.io", "auth.docker.io", "production.cloudfront.docker.com",
              "docker-images-prod.s3.dualstack.us-east-1.amazonaws.com")


def _queries(source, manifest: Path) -> list[dict]:
    with open_snapshot(manifest) as store:
        return source.commands(premap.Context(manifest, store))


def _find_target(record: dict, file: str, name: str) -> dict | None:
    return next((node for listing in record.get("command_files", ()) if listing["path"] == file
                 for node in listing["nodes"] if node["name"] == name and node["by"] == "tool"), None)


def _assert_compose_v6_pair(manifest, graph, record, owner, service, *, start_line, build_line, sibling=None):
    """The plan of the service's unit names its Compose nodes: a command item for `build`, then a start item for
    `up`, each with the node's folder, words and place. Gives the kept start and build."""
    unit = commands._units(graph)[owner]
    with module_commands.prepared(manifest, graph=graph, premap_record=record, units=[unit]) as (given, project):
        prepared = given["modules"][unit]
        plan = []
        for kind, action, line in (("command", "build", build_line), ("start", "up", start_line)):
            argv = ["docker", "compose", action, service]
            location = f"compose.yaml:{line}"
            [ident] = [ident for ident in prepared["shown"] if prepared["nodes"][ident]["call"] == argv]
            evidence = prepared["nodes"][ident]
            assert (evidence["root"], evidence["declared_in"]) == (".", location), evidence
            plan.append({"type": kind, "node": ident, "args": None, "root": ".", "argv": None, "names": None,
                         "runner": None, "surface": None, "port": None, "declared_in": None, "has": None,
                         "rests_on": None, "why": None})
        assert f"docker compose build {service}" in prepared["text"]
        if sibling:
            calls = {tuple(node["call"]) for node in prepared["nodes"].values()}
            assert calls.isdisjoint(("docker", "compose", action, sibling) for action in ("build", "up"))
        checked, gaps = module_commands.check(given, {"modules": {unit: {"plan": plan, "set_aside": []}}}, project)
    kept = checked["modules"][unit]["plan"]
    assert [one["type"] for one in kept] == ["command", "start"], gaps
    build, start = kept
    assert (start["argv"], start["root"], start["declared_in"]) == (
        ["docker", "compose", "up", service], ".", f"compose.yaml:{start_line}",
    )
    assert (build["argv"], build["root"], build["declared_in"]) == (
        ["docker", "compose", "build", service], ".", f"compose.yaml:{build_line}",
    )
    return start, build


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
    graph = modules.write_graph(manifest, edges=False)
    [owner] = modules.owners_of(graph, "app/Dockerfile")
    _start, build = _assert_compose_v6_pair(manifest, graph, record, owner, "web", start_line=2, build_line=3)
    report("compose", COMPOSE_REPOSITORY, COMPOSE_COMMIT, "v6-pair", build["argv"], cwd="flask",
           returncode=0, evidence="v6 uses project root . for build at compose.yaml:3 and up at compose.yaml:2")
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


def test_real_containerfile_alone_is_built_and_started_with_daodan(tmp_path):
    project = tmp_path / "project"
    checkout(project, *XANDIKOS)
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest, sources=(premap.dockerfile,), runner=container_runner.runner(manifest))
    build = next((entry for entry in record.get("docker_builds", ()) if entry["dockerfile"] == "Containerfile"), None)
    starts = [item for item in record.get("starts", ()) if item.get("declared_in") == "Containerfile"]
    report("buildkit", *XANDIKOS, "discovery", ["daodan-dockerfile", "Containerfile", "{}"],
           returncode=0 if build and starts else None, evidence="Containerfile read as `docker build -f Containerfile .`",
           gap="" if build and starts else str(record.get("gaps"))[-2000:])
    assert build and build["context"] == "." and len(starts) == 1, record.get("gaps")
    planned = app.plan({**record, "starts": starts}, project=project)
    assert [item["image"]["dockerfile"] for item in planned["apps"]] == ["Containerfile"], planned
    out = tmp_path / "observe"
    name = egress.name(project)
    # its base image's registry, and the hosts its RUN reaches: Debian's archive (apt) and PyPI (pip)
    hosts = (*DOCKER_HUB, "deb.debian.org", "pypi.org", "files.pythonhosted.org")
    with egress.analysis(name):
        for host in hosts:
            egress.respond(host, name, "once")
        observed = app.observe(project, planned, out)
    ready = next((item for item in observed.get("apps", ()) if item["state"] == "ready"), None)
    report("buildkit", *XANDIKOS, "image-start", ["buildctl", "build", "--opt", "filename=Containerfile"],
           returncode=0 if ready else None, verified=bool(ready),
           evidence=f"Built, imported and started; port {ready['port']} answered; on this checkout only: "
                    f"{', '.join(hosts)}" if ready else "",
           gap="" if ready else str(observed)[-2400:])
    assert ready and ready["port"] == 8000, observed


@contextmanager
def _approving(name, monkeypatch):
    """Each host the build asks for, approved once on this temporary checkout: the hosts are the report's."""
    stopped, asked = Event(), set()

    def answer():
        while not stopped.wait(egress.POLL):
            for request in egress.pending(name):
                asked.add(request["host"])
                egress.respond(request["host"], name, "once")

    with egress.analysis(name), monkeypatch.context() as settings:
        settings.setenv(egress.ANSWERS, "app")
        # in a copy of this context: the analysis's identifier, under which its requests are kept, is a context
        # variable, and a thread starts without it
        responder = Thread(target=contextvars.copy_context().run, args=(answer,), daemon=True)
        responder.start()
        try:
            yield asked
        finally:
            stopped.set()
            responder.join()


@pytest.mark.parametrize("case", [COVID_SIM, DOCKER_CI], ids=["covid-sim-run", "docker-ci-action"])
def test_real_stage_a_ci_step_builds_by_name_is_built_as_its_tests(tmp_path, monkeypatch, case):
    project = tmp_path / "project"
    checkout(project, *case)
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest, sources=(premap.mercury_manifests, premap.dockerfile),
                          runner=container_runner.runner(manifest))
    entries = [test for test in record.get("tests", ()) if test.get("runner") == "buildkit"
               and test["image"].get("target") == "test"]
    report("buildkit", *case, "ci-stage", ["daodan-dockerfile", "--cli", "docker", "build", "--target", "test", "."],
           returncode=0 if entries else None, evidence=f"{entries[0]['declared_in']} builds the stage test, as "
                                                       f"Buildx reads the step" if entries else "",
           gap="" if entries else str([gap for gap in record.get("gaps", ()) if "buildkit" in str(gap)])[-2000:])
    assert len(entries) == 1, record.get("gaps")
    with _approving(egress.name(project), monkeypatch) as asked:
        seen = app_runner.stage_tests(project, {"tests": entries}, tmp_path / "observe")
    [run] = seen["runs"]
    report("buildkit", *case, "stage-tests", ["buildctl", "build", "--opt", "target=test"],
           returncode=0 if run["state"] == "passed" else None if run["state"] == "not_started" else 1,
           evidence=f"{run['declared_in']}: stage test built, its RUN instructions passed; approved once on this "
                    f"checkout: {', '.join(sorted(asked))}" if run["state"] == "passed" else "",
           gap="" if run["state"] == "passed" else str(seen["gaps"])[-2400:])
    assert run["state"] == "passed", seen


@pytest.mark.parametrize(("case", "compose_file", "service", "dockerfile", "key", "value"), [
    (("fastapi/full-stack-fastapi-template", "aabb90126964a164e02aff39e7c385bb0598236d"),
     "compose.yml", "playwright", "frontend/Dockerfile.playwright", "NODE_ENV", "production"),
    (("pocket-id/pocket-id", "6f00a50bc603812d68d9e44ceed7ccd17fae9028"),
     "packages/tests/setup/docker-compose.yml", "pocket-id", "docker/Dockerfile", "BUILD_TAGS", "e2etest"),
])
def test_real_compose_list_args_reach_buildkit(tmp_path, case, compose_file, service, dockerfile, key, value):
    """Keep the service's build and its declared argument through both Compose models."""
    project = tmp_path / "project"
    checkout(project, *case)
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest, sources=(premap.compose, premap.dockerfile),
                          runner=container_runner.runner(manifest))
    site = f"{compose_file}#services.{service}.build"
    builds = [b for b in record.get("docker_builds", ()) if b.get("declared_in") == site]
    errors = [g["detail"] for g in record["gaps"] if g["kind"] == "model_failed" and g["path"] == compose_file]
    assert not errors, errors
    [build] = builds
    assert build["dockerfile"] == dockerfile and build["args"].get(key) == value and build["stages"]
    report("buildkit", *case, "compose-args", ["daodan-dockerfile", "--compose", posixpath.basename(compose_file)],
           cwd=posixpath.dirname(compose_file) or ".", returncode=0,
           evidence=f"{site} uses {dockerfile} with {key}={value}, {len(build['stages'])} stages")


@pytest.mark.parametrize(("case", "compose_file", "service"), [
    (TUDUDI, "docker-compose.yml", "tududi"),  # `${DB_PASSWORD:?}`: its example leaves it to set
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


@pytest.mark.parametrize(("case", "compose_file", "service", "example"), [
    (OTEL_DEMO, "compose.yaml", "cart", None),  # ports a tracked .env names
    (LINKDING, "docker-compose.yml", "linkding", ".env.sample"),  # an env_file Git does not track
])
def test_real_compose_resolves_the_model_the_env_files_give(tmp_path, case, compose_file, service, example):
    """Compose's full model where the project's .env files hold ports, or where an `env_file` it requires is not in
    the project but its one example is beside it: no `model_failed`, the service's node from the resolved model, and
    for a service Compose builds a start with the conditions it waits for on what it depends on."""
    project = tmp_path / "project"
    checkout(project, *case)
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    queries = _queries(premap.compose, manifest)
    argv = next(query["argv"] for query in queries if query["argv"][:3] == ["docker-compose", "-f", compose_file])
    record = premap.write(manifest, sources=(premap.compose,), runner=container_runner.runner(manifest))
    failed = [gap["detail"] for gap in record["gaps"] if gap["kind"] == "model_failed" and gap["path"] == compose_file]
    read = [gap["detail"] for gap in record["gaps"] if gap["kind"] == "model_partial" and example
            and f"the example {example}" in gap["detail"]]
    node = _find_target(record, compose_file, service)
    listing = next((one for one in record.get("command_files", ()) if one["path"] == compose_file), {})
    start = next((one for one in record.get("starts", ()) if one["declared_in"] == f"{compose_file}#services.{service}"),
                 None)
    verified = bool(not failed and node and not listing.get("partial") and (read or not example))
    report("compose", *case, "model", argv, returncode=0 if verified else None,
           evidence=" ".join(node["call"]) + (f"; {read[0]}" if read else "") + (
               f"; start after {start['image'].get('after')}" if start else "") if node else "",
           gap="; ".join(failed)[-1500:])
    assert verified, record["gaps"]
    if example is None:
        assert start and start["port"] == 7070 and {"flagd", "valkey-cart"} <= set(start["image"]["after"]), start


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
    checkout_build = _find_target(record, "compose.yaml", "build:checkout")
    assert checkout_build and checkout_build.get("owner_file"), record["gaps"]
    checkout_owners = modules.owners_of(graph, checkout_build["owner_file"])
    assert checkout_owners and cart["id"] not in checkout_owners, checkout_owners
    assert _find_target(record, "compose.yaml", "checkout")
    _start, build = _assert_compose_v6_pair(manifest, graph, record, cart["id"], "cart", start_line=80,
                                            build_line=83, sibling="checkout")
    report("compose", *OTEL_DEMO, "v6-pair", build["argv"], returncode=0,
           evidence="v6 uses root . for build at compose.yaml:83 and up at compose.yaml:80. "
                    "Sibling checkout commands are not citable for cart.")


@contextmanager
def _cart_registries(name, monkeypatch):
    # MCR redirects blobs to changing regions under *.data.mcr.microsoft.com (Microsoft's AKS egress docs).
    stopped, redirects = Event(), set()

    def answer():
        while not stopped.wait(egress.POLL):
            for request in egress.pending(name):
                host = request["host"]
                allowed = host.endswith(".data.mcr.microsoft.com")
                egress.respond(host, name, "once" if allowed else "no")
                if allowed:
                    redirects.add(host)

    with egress.analysis(name), monkeypatch.context() as settings:
        settings.setenv(egress.ANSWERS, "app")
        for host in ("mcr.microsoft.com", "ghcr.io", "pkg-containers.githubusercontent.com"):
            egress.respond(host, name, "once")
        responder = Thread(target=contextvars.copy_context().run, args=(answer,), daemon=True)  # see `_approving`
        responder.start()
        try:
            yield redirects
        finally:
            stopped.set()
            responder.join()


def test_real_otel_cart_builds_and_answers_grpc(tmp_path, monkeypatch):
    project = tmp_path / "project"
    checkout(project, *OTEL_DEMO)
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest, sources=(premap.compose, premap.dockerfile),
                          runner=container_runner.runner(manifest))
    starts = [item for item in record["starts"] if (item.get("image") or {}).get("compose_service") == "cart"]
    planned = app.plan({**record, "starts": starts}, project=project)
    assert len(planned["apps"]) == 1, (planned["gaps"], record["gaps"])
    [cart] = planned["apps"]
    assert cart["image"]["dockerfile"] == "src/cart/src/Dockerfile", cart
    native_gap = next((gap["detail"] for gap in record["gaps"]
                       if gap.get("path") == "compose.yaml" and gap["kind"] == "model_failed"), "")
    # Everything below comes from the plan: Compose's model (env, depends_on, siblings, the images and values its
    # .env names) and BuildKit's reading of the same build. No wiring of the test.
    planned_siblings = dynamic.services({"services": cart["image"].get("services") or []})
    siblings = planned_siblings["services"]
    names = sorted(item["name"] for item in siblings)
    report("compose", *OTEL_DEMO, "cart-native-plan", ["docker-compose", "-f", "compose.yaml", "config"],
           returncode=None if native_gap else 0, gap=native_gap,
           evidence=f"Compose config resolved; siblings {', '.join(names)}; after {cart['image'].get('after')}"
           if not native_gap else "")
    assert not native_gap and {"flagd", "valkey-cart"} <= set(names), (native_gap, planned_siblings["gaps"])
    probe = ["/bin/grpc_health_probe", "-addr=127.0.0.1:7070", "-service=oteldemo.CartService", "-rpc-timeout=5s"]
    out = tmp_path / "observe"
    name = egress.name(project)
    with _cart_registries(name, monkeypatch) as redirects, container.lease() as engine:
        built = container.build_image(project, cart["image"], out_dir=out, engine=engine, keep_engine=True)
        ok = built["state"] == "built"
        refused = sorted({item["host"] for item in built.get("refused", ()) if item.get("host")})
        # BuildKit's log may print a registry's signed blob URL. Keep the error without its query string.
        cause = re.sub(r'(https?://[^\s"?]+)\?[^\s"]+', r'\1', str(built.get("cause") or ""))
        report("buildkit", *OTEL_DEMO, "cart-image", ["buildctl", "build"], returncode=0 if ok else None,
               evidence=f"Built and imported Cart's final stage. MCR redirects: {', '.join(sorted(redirects))}"
                        if ok else "",
               gap="" if ok else f"{cause}; refused hosts: {', '.join(refused)}")
        assert ok, cause
        try:
            assert 7070 in built["exposed_ports"], built
            service = app_runner.image_service(0, cart, built["image"], 7070, {}, names)
            # Run the bundled client from a separate container in Daodan's service pod.
            with container.beside([*siblings, service], {}) as said:
                result = container.run_in_container(project, probe[1:], entrypoint=probe[0], image=built["image"],
                                                    timeout=60, out_dir=out, engine=engine, keep_engine=True)
        finally:
            container.remove_image(engine, built["image"], built.get("registry_entry"))
    ready = {item["name"]: item["outcome"] for item in said.services}
    output = (out / "execute.log").read_text(encoding="utf-8", errors="replace") if (out / "execute.log").is_file() else ""
    needed = ("flagd", "valkey-cart", service["name"])  # the collector's telemetry is not what Cart answers with
    passed = "status: SERVING" in output and all(ready.get(name) == "ready" for name in needed)
    state = ", ".join(f"{item['name']} {ready.get(item['name'], 'missing')}" for item in siblings)
    report("grpc-health-probe", *OTEL_DEMO, "cart-grpc", probe, returncode=result["exit_code"], verified=passed,
           evidence=f"{output.strip()[-1000:]}\nDependencies: {state}",
           gap="" if passed else str(said.services)[-2400:])
    assert result["exit_code"] == 0 and passed, (result, said.services, output)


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


def test_real_make_goal_is_built_and_started_by_the_dynamic_step(tmp_path):
    """Mongoose's REST server tutorial: GNU Make's own database gives the goals; the dynamic step builds the program
    with `make example` and starts it with `make all` (the goal that runs it), in the make family, until port 8000
    answers. The tutorial's links to the library are copied as files: the folder alone is the project."""
    checkout_root = tmp_path / "checkout"
    checkout(checkout_root, *MONGOOSE)
    project = tmp_path / "server"
    shutil.copytree(checkout_root / "tutorials/http/http-restful-server", project, symlinks=False)
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest, sources=(premap.make,), runner=container_runner.runner(manifest))
    run, build = _find_target(record, "Makefile", "all"), _find_target(record, "Makefile", "example")
    report("make", *MONGOOSE, "discovery", premap.make.DRY_RUN, cwd="tutorials/http/http-restful-server",
           returncode=0 if run and build else None,
           evidence=f"all at Makefile:{run['line']}, example at Makefile:{build['line']}" if run and build else "",
           gap="" if run and build else str(record.get("gaps"))[-2000:])
    assert run and build, record.get("gaps")
    start = {"root": ".", "mode": "start", "runner": "make", "argv": run["call"], "port": 8000,
             "declared_in": f"Makefile:{run['line']}", "needs_build": True}
    made = {"root": ".", "runner": "make", "argv": build["call"], "declared_in": f"Makefile:{build['line']}"}
    planned = app.plan({**record, "starts": [start], "builds": [made]}, project=project)
    assert [(one["family"], one["build"]["argv"]) for one in planned["apps"]] == [("make", ["make", "example"])], planned
    observed = app.observe(project, planned, tmp_path / "observe")
    ready = next((one for one in observed.get("apps") or () if one["state"] == "ready"), None)
    report("make", *MONGOOSE, "start", ["make", "example", "&&", "make", "all"], cwd="tutorials/http/http-restful-server",
           returncode=0 if ready else None, verified=bool(ready),
           evidence=f"make family: built with make example, started with make all; port {ready['port']} answered"
           if ready else "", gap="" if ready else str(observed)[-2400:])
    assert ready and ready["port"] == 8000, observed


def test_real_make_check_runs_under_callgrind_after_the_projects_own_configure(tmp_path):
    """zlib: its configure writes the Makefile from Makefile.in, whose goals are the listing's nodes (no
    `command_origin_missing`); the C observer runs `make check` there, after the configure, under Callgrind, and the
    calls of zlib's own test programs come back as sites."""
    from daodan.core.dynamic import clang as observer
    project = tmp_path / "checkout"
    checkout(project, *ZLIB)
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest, sources=(premap.make,), runner=container_runner.runner(manifest))
    origin = [gap for gap in record["gaps"] if gap["kind"] == "command_origin_missing"]
    check = _find_target(record, "Makefile.in", "check")
    report("make", *ZLIB, "discovery", ["sh", "-c", f"{premap.make.CONFIGURE} && make -pnk"],
           returncode=0 if check and not origin else None,
           evidence=f"check at Makefile.in:{check['line']}; no command_origin_missing" if check and not origin else "",
           gap="" if check and not origin else str(origin or record["gaps"])[-2000:])
    assert check and not origin, record["gaps"]
    files = sorted(path.relative_to(project).as_posix() for path in project.rglob("*")
                   if path.is_file() and ".git" not in path.relative_to(project).parts)
    planned = observer.plan(record, files, lambda rel: (project / rel).read_text(encoding="utf-8", errors="replace"))
    root = [run for run in planned["runs"] if run["root"] == "."]  # contrib/'s own makefiles have their test goals
    assert [(run["argv"], run.get("configure")) for run in root] == [(["make", "check"], True)], planned
    planned = {**planned, "runs": root}
    observed = observer.observe(project, planned, tmp_path / "observe")
    [run] = observed.get("runs") or [None]
    sited = sorted({site["file"] for site in observed.get("sites") or ()})
    ran = bool(run) and run["state"] == "ran" and run["exit_code"] == 0 and bool(sited)
    report("make", *ZLIB, "tests", ["valgrind", "--tool=callgrind", "make", "check"], returncode=0 if ran else None,
           verified=ran, evidence=f"./configure then make check under Callgrind: exit 0, {len(observed['sites'])} "
                                  f"call sites in {', '.join(sited[:6])}" if ran else "",
           gap="" if ran else json.dumps(observed.get("gaps") or [])[-2400:])
    assert ran, observed


@pytest.mark.parametrize(("case", "start", "build", "port"), [
    (BRUNOST, "demo:start", "build", 8765),
    (OUTAGES, "serve", None, 8000),
], ids=["brunost", "outages"])
def test_real_mise_task_is_built_and_started_by_the_dynamic_step(tmp_path, case, start, build, port):
    """mise's own listing gives the tasks, Mercury the toolchains mise.toml states; the dynamic step
    installs the exact ones with mise in the preparation, then runs `mise run <build>` and `mise run <start>` in the
    mise family, offline and with no install, until the port answers."""
    project = tmp_path / "project"
    checkout(project, *case)
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest, sources=(premap.mercury_manifests, task_commands.mise),
                          runner=container_runner.runner(manifest))
    run = _find_target(record, "mise.toml", start)
    made = _find_target(record, "mise.toml", build) if build else None
    found = bool(run and (made or not build))
    report("mise", *case, "discovery", ["mise", "tasks", "ls", "--json", "--hidden"], returncode=0 if found else None,
           evidence=f"{start} at mise.toml:{run['line']}" + (f", {build} at mise.toml:{made['line']}" if made else "")
           if found else "", gap="" if found else str(record.get("gaps"))[-2000:])
    assert found, record.get("gaps")
    entry = {"root": ".", "mode": "start", "runner": "mise", "argv": run["call"], "port": port,
             "declared_in": f"mise.toml:{run['line']}", "needs_build": bool(made)}
    builds = [{"root": ".", "runner": "mise", "argv": made["call"], "declared_in": f"mise.toml:{made['line']}"}] \
        if made else []
    planned = app.plan({**record, "starts": [entry], "builds": builds}, project=project)
    assert [one["family"] for one in planned["apps"]] == ["mise"], planned
    observed = app.observe(project, planned, tmp_path / "observe")
    ready = next((one for one in observed.get("apps") or () if one["state"] == "ready"), None)
    words = [*(made["call"] + ["&&"] if made else []), *run["call"]]
    installed = ", ".join(f"{item['tool']} {item['version']}" for item in planned["toolchains"]) or "none"
    report("mise", *case, "start", words, returncode=0 if ready else None, verified=bool(ready),
           evidence=f"mise family, toolchains installed by mise: {installed}; port {ready['port']} answered"
           if ready else "", gap="" if ready else str(observed)[-2400:])
    assert ready and ready["port"] == port, observed


@pytest.mark.parametrize(("source", "case", "file", "start", "port"), [
    (task_commands.just, STARTPAGE, "justfile", "run-dev-server", 8000),
    (task_commands.task, INK, "Taskfile.yml", "serve", 8000),
], ids=["just", "task"])
def test_real_task_runner_recipe_is_started_by_the_dynamic_step(tmp_path, source, case, file, start, port):
    """The runner's own listing gives the recipe; the dynamic step runs `<runner> <recipe>` in the runner's family,
    the runner at Daodan's pin (`preparation.NEEDS`), until the port answers."""
    project = tmp_path / "project"
    checkout(project, *case)
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest, sources=(source,), runner=container_runner.runner(manifest))
    run = _find_target(record, file, start)
    report(source.NAME, *case, "discovery", [source.NAME, *source.listing], returncode=0 if run else None,
           evidence=f"{start} at {file}:{run['line']}" if run else "",
           gap="" if run else str(record.get("gaps"))[-2000:])
    assert run, record.get("gaps")
    entry = {"root": ".", "mode": "start", "runner": source.NAME, "argv": run["call"], "port": port,
             "declared_in": f"{file}:{run['line']}", "needs_build": False}
    planned = app.plan({**record, "starts": [entry], "builds": []}, project=project)
    assert [one["family"] for one in planned["apps"]] == [source.NAME], planned
    observed = app.observe(project, planned, tmp_path / "observe")
    ready = next((one for one in observed.get("apps") or () if one["state"] == "ready"), None)
    report(source.NAME, *case, "start", run["call"], returncode=0 if ready else None, verified=bool(ready),
           evidence=f"{source.NAME} family at {source.VERSION}; port {ready['port']} answered" if ready else "",
           gap="" if ready else str(observed)[-2400:])
    assert ready and ready["port"] == port, observed


def test_real_just_recipe_a_justfile_imports_is_cited_in_the_imported_file(tmp_path):
    """pipely: `fly.io/cdn-2025-12-06/justfile` imports `../../just/fly.just`, which imports `flyctl.just`, which
    imports `op.just`; `just --dump` flattens their recipes into the justfile's module, and the pre-map cites each in
    the file that declares it, found through the imports in breadth. The tree-sitter grammar of Just (the language
    pack's) reads no attribute before an assignment (`[private]` over a variable): the recipes of such a file stay
    `command_origin_missing`, the listing partial."""
    project = tmp_path / "project"
    checkout(project, *PIPELY)
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest, sources=(task_commands.just,), runner=container_runner.runner(manifest))
    entry = "fly.io/cdn-2025-12-06/justfile"
    [listing] = [one for one in record.get("command_files", ()) if one["path"] == entry]
    imported = {node["name"]: f"{node['file']}:{node['line']}" for node in listing["nodes"] if node["file"] != entry}
    missing = [gap for gap in record.get("gaps", ()) if gap["kind"] == "command_origin_missing"
               and gap["path"] == entry]
    found = imported.get("deploy") == "just/fly.just:5" and all(at.startswith("just/fly.just:")
                                                                 for at in imported.values())
    report("just", *PIPELY, "discovery", ["just", *task_commands.just.listing], cwd=posixpath.dirname(entry),
           returncode=0 if found else None, verified=found,
           evidence=f"{len(imported)} recipes of ../../just/fly.just cited there, deploy at {imported.get('deploy')}"
           if found else "",
           gap=f"{len(missing)} recipes of flyctl.just and op.just uncited: the grammar reads no [private] over a "
               "variable" if found else json.dumps(missing or imported)[-2000:])
    assert found and listing["partial"] and missing, (imported, missing)


def test_real_task_reads_a_lower_case_taskfile(tmp_path):
    """arxiv-frontpage keeps a `taskfile.yml`, one of the names Task reads (`command_nodes.TASKFILES`): Task's own
    listing gives its tasks, each at its line."""
    project = tmp_path / "project"
    checkout(project, *FRONTPAGE)
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest, sources=(task_commands.task,), runner=container_runner.runner(manifest))
    found = _find_target(record, "taskfile.yml", "index")
    report("task", *FRONTPAGE, "discovery", ["task", *task_commands.task.listing], returncode=0 if found else None,
           verified=bool(found), evidence=f"index at taskfile.yml:{found['line']}" if found else "",
           gap="" if found else str(record.get("gaps"))[-2000:])
    assert found and found["line"] == 4, record.get("gaps")
