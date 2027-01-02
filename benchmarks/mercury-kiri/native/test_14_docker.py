"""One shop that names its images in the forms that once divided the two readers: Mercury, which every scan runs, and the
frontend of BuildKit with Compose, which need Daodan's container.

Both state each image once, and neither keeps an address that Docker refuses, because it can hold a password. The frontend
alone expands the shell operator in `jobs/Dockerfile`, so its runtime is known only with a container. The values below come
from the rules of BuildKit v0.35.1 and were written before the first run in Kiri.

Without `SMOKE` only the scan runs, with the Mercury of this tree or the build that `DAODAN_STACK_ANALYSER` names.
`windows-containers.yml` sets the variable:

    gh workflow run windows-containers.yml --ref develop -f 'tests=benchmarks/mercury-kiri/native/test_14_docker.py'
"""
from __future__ import annotations

import json
import os
import shutil
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "benchmarks" / "module-discovery")]
import discovery  # noqa: E402
from daodan.core import stack_analyser  # noqa: E402

SMOKE = "DAODAN_DOCKER_IMAGES_SMOKE"
API, DB = ("sha256:" + letter * 64 for letter in "ab")
WORD = "weak-word"  # made up, where a person would write a password
FILES = {
    "Dockerfile": """\
ARG NODE=22.1.0
ARG BASE=${IMAGE:-node:${NODE}-alpine}
FROM ${BASE} AS build
COPY --from=node:16 /usr/local/bin/node /old/node
COPY --from=redis:7 /usr/local/bin/redis-cli /usr/local/bin/
RUN --mount=type=bind,"from=golang:1.27",target=/go true
FROM ${BASE}
COPY --from=build /old/node /old/node
""",
    "api/Dockerfile-py3.12": f"FROM python:3.12-slim@{API}\nCOPY app.py /\n",
    "api/app.py": "print('shop')\n",
    "jobs/Dockerfile": "ARG GO=go1.24.3\nFROM golang:${GO#go}\n",
    "old/Dockerfile": "FROM ruby:3.4 build\n",  # a stage's name needs its AS: no build takes this file
    "compose.yaml": f"""\
services:
  api:
    build: {{context: api, dockerfile: Dockerfile-py3.12}}
  db:
    image: postgres:17@{DB}
  jobs:
    image: shop/jobs:1
""",
    "compose.override.yaml": "services:\n  jobs:\n    image: !reset null\n    build: jobs\n",
    "mail/compose.yaml": f"services:\n  mail:\n    image: shop:{WORD}@registry.example.test/mail:1\n",
}
IMAGES = [  # file, name, tag and digest
    ("Dockerfile", "golang", "1.27", ""), ("Dockerfile", "node", "16", ""), ("Dockerfile", "node", "22.1.0-alpine", ""),
    ("Dockerfile", "redis", "7", ""), ("api/Dockerfile-py3.12", "python", "3.12-slim", API),
    ("compose.yaml", "postgres", "17", DB), ("compose.yaml", "shop/jobs", "1", ""), ("jobs/Dockerfile", "golang", "", ""),
]
RUNTIMES = {("go", "1.27", "Dockerfile"), ("node", "22.1.0", "Dockerfile"), ("python", "3.12", "api/Dockerfile-py3.12")}
EXPANDED = {("go", "1.24.3", "jobs/Dockerfile")}


def file_of(row: dict) -> str:
    return str(row.get("declared_in") or "").partition("#")[0]  # BuildKit adds the line


def outline(folder: Path) -> dict:
    """What the map in `folder` says of the images: each row, so that an image stated twice is seen."""
    facts, stack = (json.loads((folder / name).read_text(encoding="utf-8")) for name in ("premap.json", "technologies.json"))
    rows = [row for row in facts.get("packages", ()) if row["ecosystem"] == "docker"]
    states = {row["source"].partition("@")[0]: row["state"] for row in facts["sources"]}
    return {"images": sorted((file_of(row), row["name"], row.get("version", ""), row.get("digest", "")) for row in rows),
            "conflicts": [row for row in rows if row.get("conflicts")],
            "runtimes": sorted({(row["tool"], row["version"], file_of(row)) for row in facts.get("toolchains", ())}),
            "refused": sorted({gap["path"] for gap in facts["gaps"] if gap["kind"] in ("manifest_unreadable", "model_failed")}),
            "services": sorted(row["id"] for row in stack["technologies"] if row.get("category") == "service"),
            "leaks": sorted(path.name for path in folder.rglob("*.json") if WORD in path.read_text(encoding="utf-8")),
            "models": {name: states[name] for name in ("buildkit", "compose")}}


@pytest.fixture(autouse=True)
def mercury(monkeypatch):
    if release := os.environ.get("DAODAN_STACK_ANALYSER"):
        monkeypatch.setattr(stack_analyser, "cli", lambda: Path(release))
        monkeypatch.setattr(stack_analyser, "node", lambda project: Path(shutil.which("node")))


@pytest.mark.parametrize("container", [False, pytest.param(True, marks=pytest.mark.skipif(
    os.environ.get(SMOKE) != "1", reason=f"set {SMOKE}=1 to run a real container"))], ids=["scan", "container"])
def test_the_two_readers_state_each_image_once(tmp_path, container):
    project, folder = tmp_path / "project", tmp_path / "map"
    for rel, text in FILES.items():
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text(text, encoding="utf-8", newline="\n")
    measured = discovery.measure(project, folder, fast_scan=not container)
    assert measured["state"] == "ran", measured.get("failed")
    said = outline(folder)
    (tmp_path / "shop.log").write_text(json.dumps(said, indent=1), encoding="utf-8")
    assert set(said["models"].values()) == {"ran" if container else "not_run"}
    assert said["images"] == IMAGES and not said["conflicts"]
    assert set(said["runtimes"]) == RUNTIMES | (EXPANDED if container else set())
    assert said["refused"] == ["old/Dockerfile"] and not said["leaks"]
    assert said["services"] == ["postgresql"]  # the client that the build copies from Redis makes no service of it
