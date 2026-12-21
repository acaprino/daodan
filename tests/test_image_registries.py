"""Registry evidence belongs to preparation. It cannot confirm network or application activity."""
from daodan.core import app_view, service_registry, technologies
from daodan.core.premap import compose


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
