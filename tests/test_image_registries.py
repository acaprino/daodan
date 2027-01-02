"""Registry evidence belongs to preparation. It cannot confirm network or application activity."""
import json

import pytest

from daodan.core import app_view, premap, service_registry, system_brief, technologies
from daodan.core.premap import compose, mercury_ci, mercury_manifests, module_graph, profiles
from test_security_sources import record

DIGEST = "sha256:" + "a" * 64
REFUSED = "shop:weak-word@registry.example.test/shop/api:1.0"  # Docker refuses it as a reference, and nobody can pull it


def test_registry_service_uses_the_declaring_module_and_the_image_line(tmp_path):
    rows, gaps = compose.file_services("api/compose.yml", """services:
  db:
    image: postgres:16
  app: {image: ghcr.io/org/api:latest}
  built: {image: demo:test, build: .}
  disabled: {image: corp.invalid/disabled:v1, pull_policy: never}
  forced: {image: registry.example:5000/repo/x, build: ., pull_policy: always}
  local: {image: example/published, pull_policy: build}
""")
    assert not gaps
    facts = {"configured_services": rows, "packages": []}
    owner = {"id": "api", "name": "api", "paths": ["api"], "files": ["api/compose.yml"],
             "kind": "npm-package", "provenance": "build"}
    recognized = {"found": [], "ran": ["stack-analyser"], "inputs_digest": "stack", "gaps": [], "checkers": []}
    record = technologies.derive(tmp_path / "manifest.sqlite", {"entries": []}, facts,
                                 recognized=recognized, inputs=("digest", "project", ".", {"modules": [owner]}))
    assert [(r["host"], r["basis"], r["line"]) for r in record["image_registries"]] == [
        ("docker.io", "default", 3), ("ghcr.io", "explicit", 4), ("registry.example:5000", "explicit", 7)]
    services = [r for r in app_view.premap(record, {}, {})["technologies"] if r["category"] == "service"]
    assert [(r["name"], r["unit"], r["state"]) for r in services] == [
        ("Docker Hub", "api", "configured"), ("GitHub Container Registry", "api", "configured"),
        ("registry.example:5000", "api", "configured")]
    assert "api/compose.yml:3" in services[0]["source"] and "predefinito" in services[0]["source"]
    assert "esplicito" in services[1]["source"]
    assert not technologies.externals({"modules": []}, record)
    assert record["configured_services"][0]["image"] == "postgres:16"


def test_private_and_unresolved_references_and_exclusions():
    images = ["docker.io/library/postgres:16", "registry-1.docker.io/library/alpine:latest",
              "localhost:5050/team/repo:2", "acme/api:${TAG:-v1}", "${REGISTRY}/org/app",
              "registry:${PORT}/org/app", "https://example.invalid/x", "bad:port/x", "user:secret@host.test/x",
              "bad name", "///invalid", "sha256:012345"]
    rows = [{"name": str(i), "image": image, "declared_in": f"compose.yml#L{i + 1}"} for i, image in enumerate(images)]
    rows.append({"name": "example", "image": "example.org/doc", "declared_in": "docs/compose.yml#L2"})
    sites = service_registry.image_registries({"configured_services": rows}, ("docs/",))
    assert [(r["host"], r["basis"]) for r in sites] == [
        ("docker.io", "explicit"), ("registry-1.docker.io", "explicit"), ("localhost:5050", "explicit"),
        ("docker.io", "default")]


def test_buildkit_stages_and_ci_services_do_not_become_runtime_contacts():
    build = {"dockerfile": "api/Dockerfile", "stages": [
        {"base": "ghcr.io/org/builder:1", "line": 2}, {"base": "builder", "base_stage": 0, "line": 5},
        {"base": "scratch", "line": 6}]}
    facts = {"docker_builds": [build, build], "services": [
        {"name": "db", "image": "postgres:16", "declared_in": "ci.yml#job.services.db", "env": {"TOKEN": "private"}}]}
    registries = service_registry.image_registries(facts, ())
    assert len(registries) == 2
    assert registries[0]["host"] == "docker.io" and registries[0]["path"] == "ci.yml"
    assert registries[1] == {"host": "ghcr.io", "path": "api/Dockerfile", "line": 2, "basis": "explicit"}
    assert "private" not in str(registries)


def test_localhost_case_null_build_port_zero_and_compose_service_dedup():
    facts = {
        "configured_services": [
            {"name": "local", "image": "LOCALHOST/org/app:1", "declared_in": "compose.yml#L2", "image_line": 3},
            {"name": "nobuild", "image": "ghcr.io/org/app:1", "build": None, "declared_in": "compose.yml#L5", "image_line": 6},
            {"name": "falsebuild", "image": "quay.io/org/app:1", "build": False, "declared_in": "compose.yml#L8", "image_line": 9},
            {"name": "zero", "image": "registry.example:0/org/app:1", "declared_in": "compose.yml#L11", "image_line": 12},
            {"name": "db", "image": "postgres:16", "declared_in": "compose.yml#L14", "image_line": 15},
        ],
        "services": [
            {"name": "db", "image": "postgres:16", "declared_in": "compose.yml.services.db"},
        ],
    }
    sites = service_registry.image_registries(facts, ())
    assert [(r["host"], r["basis"], r.get("service"), r.get("line")) for r in sites] == [
        ("localhost", "explicit", "local", 3),
        ("ghcr.io", "explicit", "nobuild", 6),
        ("quay.io", "explicit", "falsebuild", 9),
        ("docker.io", "default", "db", 15),
    ]


@pytest.mark.parametrize("reference", [
    "registry.example.test:5000/shop/api:1.0", "${REGISTRY}/shop/api:1.0", f"shop/api:1.0@{DIGEST}", "shop/api@${DIGEST}",
    "shop/api:1.0${PINNED:+@$DIGEST}", f"${{IMAGE:-shop/api@{DIGEST}}}"])
def test_what_follows_the_at_of_an_image_is_a_digest(reference):
    assert module_graph.is_image(reference)


@pytest.mark.parametrize("reference", [
    REFUSED, "shop:weak-word@registry.example.test:5000", "shop:${WORD}@registry.example.test/shop/api:1.0",
    "shop:weak-word@${REGISTRY}/shop/api:1.0", "${REGISTRY:-shop:weak-word@registry.example.test}/shop/api:1.0",
    f"shop:weak-word@registry.example.test/shop/api@{DIGEST}", "shop/api@sha256:abc", "@" + DIGEST, ""])
def test_a_registry_with_its_user_and_password_is_no_image(reference):
    assert not module_graph.is_image(reference) and not module_graph.declared_image(reference)


def test_the_brief_writes_no_base_image_that_docker_refuses(tmp_path, monkeypatch):
    manifest, facts = record(tmp_path, {"Dockerfile": "FROM node:22\n"}, (module_graph,))
    stages = [{"base": REFUSED, "line": 1}, {"base": "node:22", "line": 4}, {"base": "${BASE}", "line": 7}]
    monkeypatch.setattr(premap, "current", lambda _: {**facts, "docker_builds": [{"dockerfile": "Dockerfile", "stages": stages}]})
    declared = system_brief.brief(manifest, [])["declared"]
    assert [(row["name"], row["line"]) for row in declared] == [("node", 4), ("${BASE}", 7)]


def workload(name, image):
    return json.dumps({"apiVersion": "apps/v1", "kind": "Deployment", "metadata": {"name": name}, "spec": {"template": {
        "spec": {"containers": [{"name": name, "image": image, "ports": [{"containerPort": 80}]}]}}}})


def test_the_password_in_front_of_a_registry_reaches_no_file_of_the_map(tmp_path):
    settings = "apiVersion: v1\nkind: ConfigMap\nmetadata: {name: settings}\ndata: {MODE: %s}\n---\n"
    manifest, facts = record(tmp_path, {
        "compose.yml": f"services:\n  api:\n    image: {REFUSED}\n  db:\n    image: postgres:16@{DIGEST}\n",
        "dev/shop.yaml": settings % "dev" + workload("api", REFUSED) + "\n---\n" + workload("db", "postgres:16"),
        "live/shop.yaml": settings % "live" + workload("api", REFUSED) + "\n---\n" + workload("db", "postgres:16"),
    }, (module_graph, mercury_manifests, profiles.FILES_READER))
    technologies.ensure(manifest, facts=facts)
    written = [path for path in manifest.parent.rglob("*.json") if "postgres" in path.read_text(encoding="utf-8")]
    assert {path.name for path in written} >= {"premap.json", "technologies.json"}
    assert not [path.name for path in written if "weak-word" in path.read_text(encoding="utf-8")]
    assert {row["name"] for row in facts["packages"]} == {"postgres"}
    assert [(row["name"], row.get("image")) for row in facts["configured_services"]] == [
        ("api", None), ("db", f"postgres:16@{DIGEST}")]
    assert {row["container"] for row in facts["workload_containers"]} == {"db"}
    assert [row["config"]["images"] for row in facts["profiles"]] == [{"db": ["postgres:16"]}] * 2
    assert [gap["path"] for gap in facts["gaps"] if "valid reference" in gap["detail"]] == [
        "compose.yml", "dev/shop.yaml", "live/shop.yaml"]


def test_the_password_in_front_of_a_registry_leaves_the_answers_of_the_tools(tmp_path):
    """Compose and Skaffold repeat it in the container. The service keeps what it has beside the image."""
    model = {"services": {"api": {"image": REFUSED, "build": {"context": "/work"}, "environment": {"MODE": "live"}},
                          "db": {"image": "postgres:16"}, "seed": {"image": REFUSED, "profiles": ["seed"]}}}
    artifacts = {"build": {"artifacts": [{"image": REFUSED, "context": "/work/api"}, {"image": "shop", "context": "/work"}]}}

    def runner(commands):
        def answer(argv):
            if "--services" in argv:
                return "api\ndb\nseed\n"
            return json.dumps(model) if "config" in argv else (
                f"{workload('api', REFUSED)}\n---\n{workload('db', 'postgres:16')}\n{profiles.DIAGNOSED}\n{json.dumps(artifacts)}")
        return [{"returncode": 0, "stdout": answer(command["argv"]), "stderr": "", "root": "/work"} for command in commands]

    _, facts = record(tmp_path, {
        "compose.yml": json.dumps(model), "skaffold.yaml": "apiVersion: skaffold/v4beta11\nkind: Config\n",
    }, (compose, profiles), runner)
    assert "weak-word" not in json.dumps(facts)
    assert {(row["ecosystem"], row["name"]) for row in facts["packages"]} == {("docker", "postgres")}
    assert {(row["name"], row.get("image")) for row in facts["units"]} == {("api", None), ("db", "postgres:16"), ("seed", None)}
    assert [row["image"] for row in facts["image_builds"]] == ["shop"]
    assert [row["container"] for row in facts["workload_containers"]] == ["db"]
    assert facts["starts"][0]["image"]["env"] == {"MODE": "live"}
    assert {gap["path"] for gap in facts["gaps"] if "valid reference" in gap["detail"]} == {"skaffold.yaml"}


def test_a_pipeline_starts_no_service_from_an_image_that_docker_refuses():
    job = {"container": REFUSED, "services": {"api": {"image": REFUSED}, "db": {"image": "postgres:${{ matrix.version }}"}}}
    assert [row["name"] for row in mercury_ci._services("ci.yml", {"jobs": {"test": job}})] == ["db"]
    assert mercury_ci._unresolved_job(job) == mercury_ci.UNRESOLVED_JOB
    services, gaps = mercury_ci._gitlab(".gitlab-ci.yml", {"test": {"script": ["make"], "services": [
        REFUSED, "shop:weak-word@$REGISTRY/shop/api:1.0", "postgres:16"]}})
    assert [row["name"] for row in services] == ["postgres"]
    assert [gap["path"] for gap in gaps] == [f".gitlab-ci.yml#test.services.{index}" for index in (0, 1)]
    assert "weak-word" not in json.dumps([services, gaps])
