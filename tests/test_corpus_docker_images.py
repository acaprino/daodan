"""Docker Hub aliases and repository identity across the stack's package, Compose and build inputs."""
import json
import sys
from pathlib import Path

CORE = Path(__file__).resolve().parents[1] / "daodan/core"

from daodan.core import premap, service_registry  # noqa: E402
from daodan.core import snapshot  # noqa: E402
from daodan.core import technologies  # noqa: E402
from daodan.core.pipeline import Context, FindModules, RecognizeStack, events  # noqa: E402
from test_codebase_map_stack_recognition import package_signs, recognized  # noqa: E402


def test_dockerfile_and_compose_keep_the_original_registry_and_owning_publisher(real_stack, tmp_path):
    project = tmp_path / "project"
    project.mkdir()
    (project / "compose.yaml").write_text(
        "services:\n"
        "  db:\n"
        "    image: docker.io/library/postgres:16\n"
        "  private:\n"
        "    image: private.example:5000/library/postgres:16\n"
        "  custom:\n"
        "    image: custom/redis:7\n",
        encoding="utf-8",
    )
    (project / "Dockerfile").write_text(
        "FROM registry-1.docker.io/library/redis:${TAG} AS cache\n"
        "FROM mirror.example/redis AS base\n"
        "FROM localhost:5000/playwright AS local\n"
        "FROM mcr.microsoft.com/playwright:v1 AS verified\n",
        encoding="utf-8",
    )
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    context = Context(manifest, events.Bus(), fast_scan=True)
    RecognizeStack.run(context)  # the stack first: its build tools choose the pre-map's sources
    facts = json.loads(Path(FindModules.run(context)["premap"]).read_text(encoding="utf-8"))
    # The static scan already sees the original repositories. BuildKit still owns stage resolution.
    images = [p for p in facts["packages"] if p["ecosystem"] == "docker"]
    assert {p["name"] for p in images if premap._file(p["declared_in"]) == "compose.yaml"} == {
        "postgres", "private.example:5000/library/postgres", "custom/redis"}
    dockerfile = [p for p in images if premap._file(p["declared_in"]) == "Dockerfile"]
    assert {p["name"] for p in dockerfile} == {
        "redis", "mirror.example/redis", "localhost:5000/playwright", "mcr.microsoft.com/playwright"}
    assert len(images) == 7
    # The stack scan alone gives the images of a Dockerfile, and three readers those of a Compose file. Each is named, or
    # the others would hide that one has lost the images.
    readers = {"Dockerfile": {"stack-analyser"}, "compose.yaml": {"mercury-manifests", "modules.py", "stack-analyser"}}
    for image in images:
        assert {source.partition("@")[0] for source in image["sources"]} == readers[premap._file(image["declared_in"])]
    assert any(g["kind"] == "model_not_run" and g["source"].startswith("buildkit@") for g in facts["gaps"])
    stages = [{"line": n, "base": base} for n, base in enumerate((
        "registry-1.docker.io/library/redis:7", "mirror.example/redis", "localhost:5000/playwright",
        "mcr.microsoft.com/playwright:v1"), 1)]

    def replay(commands):
        return [{"returncode": 0, "stdout": json.dumps({"builds": []} if cmd["argv"][0] == "sh" else {"stages": stages}),
                 "stderr": ""} for cmd in commands]

    facts = premap.write(manifest, sources=(premap.module_graph, premap.dockerfile, premap.stack_packages), runner=replay)
    merged = [p for p in facts["packages"] if premap._file(p["declared_in"]) == "Dockerfile"]
    assert len(merged) == 4 and all(len(p["sources"]) == 2 and "#L" in p["declared_in"] for p in merged)
    stack = technologies.ensure(manifest, facts=facts)
    packages = {d["name"] for d in facts["packages"] if d["ecosystem"] == "docker"}
    assert packages == {"postgres", "private.example:5000/library/postgres", "custom/redis",
                        "redis", "mirror.example/redis", "localhost:5000/playwright", "mcr.microsoft.com/playwright"}
    assert {s["image"] for s in facts["configured_services"]} == {
        "docker.io/library/postgres:16", "private.example:5000/library/postgres:16", "custom/redis:7"}
    # the release reads each file by itself (the repository as written), given none of the pre-map's declarations: the
    # line is where the pre-map declares the image (`technologies._placed`)
    signs = {e["id"]: {(s["value"], s["path"], s["line"], s["source"].partition("@")[0])
                       for s in e["signs"] if s["sign"] == "package"} for e in stack["technologies"]}
    assert signs["postgresql"] == {("docker.io/library/postgres", "compose.yaml", 3, "stack-analyser")}
    assert signs["redis"] == {("registry-1.docker.io/library/redis", "Dockerfile", 1, "stack-analyser")}
    assert signs["playwright"] == {("mcr.microsoft.com/playwright", "Dockerfile", 4, "stack-analyser")}


def test_saved_packages_ci_service_images_and_docker_builds_share_exact_match_semantics(real_stack, tmp_path):
    """The catalogue's rule for an image name, whatever file names it: Compose, the services of a CI job or a Dockerfile."""
    leaf = "gcr.io/distroless/nodejs24-debian13"  # otel-demo, src/frontend/Dockerfile
    job = ".github/workflows/job.yaml"
    matches = package_signs(recognized(tmp_path, {
        "compose.yaml": "services:\n"
                        "  db:\n"
                        "    image: index.docker.io/library/postgres:16\n"
                        "  fake:\n"
                        "    image: redis.unrelated.com/redis:7\n",
        job: "on: push\n"
             "jobs:\n"
             "  test:\n"
             "    runs-on: ubuntu-latest\n"
             "    services:\n"
             "      db:\n"
             "        image: registry-1.docker.io/bitnami/postgresql:16\n"
             "      fake:\n"
             "        image: private.test/bitnami/postgresql:16\n"
             "    steps:\n"
             "      - run: 'true'\n",
        "Dockerfile": f"FROM {leaf}@sha256:{'a' * 64} AS app\nFROM registry:5000/{leaf}\n",
    }))
    assert {s[:3] for s in matches if s[0] in {"postgresql", "redis", "nodejs"}} == {
        ("postgresql", "index.docker.io/library/postgres", "compose.yaml"),
        ("postgresql", "registry-1.docker.io/bitnami/postgresql", job),
        ("nodejs", leaf, "Dockerfile"),
    }


def test_an_image_a_file_gives_as_a_package_and_as_a_service_is_one_package():
    leaf = "gcr.io/distroless/nodejs24-debian13"
    facts = {
        "packages": [{"ecosystem": "docker", "name": "index.docker.io/library/postgres", "declared_in": "compose.yaml#L8",
                      "sources": ["mercury-manifests@1"]}],
        "services": [{"name": "db", "declared_in": "compose.yaml.services.db", "image": "postgres:16", "sources": ["compose@1"]},
                     {"name": "fake", "declared_in": "job.yaml.services.fake", "image": "private.test/bitnami/postgresql:16",
                      "sources": ["compose@1"]}],
        "docker_builds": [{"dockerfile": "Dockerfile", "sources": ["buildkit@1"], "stages": [
            {"line": 1, "base": leaf + "@sha256:" + "a"*64}, {"line": 2, "base": "registry:5000/" + leaf}]}],
    }
    assert service_registry.step1_packages(Path("unused"), facts) == [
        ("docker", "index.docker.io/library/postgres", "compose.yaml", 8, None),
        ("docker", "private.test/bitnami/postgresql", "job.yaml", None, None),
        ("docker", leaf, "Dockerfile", 1, None),
        ("docker", "registry:5000/" + leaf, "Dockerfile", 2, None),
    ]


def test_stage_zero_alias_and_scratch_are_not_registry_packages():
    facts = {"packages": [], "docker_builds": [{"dockerfile": "Dockerfile", "stages": [
        {"line": 1, "name": "redis", "base": "node:22"},
        {"line": 2, "base": "redis", "base_stage": 0}, {"line": 3, "base": "SCRATCH"}]}]}
    assert service_registry.step1_packages(Path("unused"), facts) == [("docker", "node", "Dockerfile", 1, None)]
