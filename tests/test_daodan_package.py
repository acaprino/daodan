"""The installable application: the wheel built from the checkout holds the command and what its tools read
beside them (the scripts that are not Python, the data, the pages), or `uv tool install` gives a `daodan` that
starts and then finds nothing.

The release runs it on the wheel it built (`DAODAN_WHEEL`, `.github/release.json`). Without one it builds a wheel.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import zipfile
from pathlib import Path

import pytest

from daodan.core import stack_analyser

REPO = Path(__file__).resolve().parents[1]
HELD = ("daodan/__main__.py", "daodan/core/__init__.py", "daodan/core/mcp_server.py", "daodan/core/app.py", "daodan/core/indexers/css_sass.js",
        "daodan/core/premap/dockerfile_stages.go", "daodan/core/premap/go.mod", "daodan/core/premap/go.sum",
        "daodan/core/dynamic/jvm_record/Agent.java",
        "daodan/data/registry-additions.json", "daodan/data/service-registry.json", "daodan/data/mercury.tgz",
        "daodan/data/package-managers.json", "daodan/formats/__init__.py", "daodan/formats/__main__.py",
        "daodan/formats/data/file-formats.json", "daodan/formats/data/linguist-catalog.json",
        "daodan/formats/data/language-rules.toml", "daodan/formats/data/file-criteria.json",
        "daodan/secrets/__init__.py", "daodan/secrets/__main__.py",
        "daodan/secrets/data/secret-files.json", "daodan/assets/app/index.html", "daodan/assets/viewer/index.html",
        "daodan/references/system-map.md", "daodan/core/composition.py", "daodan/core/project_schema.sql", "daodan/review/catalog.toml",
        "daodan/review/roles/premise-auditor.md", "daodan/review/contracts/reviewer-binding.toml",
        "daodan/review/reviewer-common.md")


@pytest.mark.skipif(not os.environ.get("DAODAN_WHEEL") and
                    (not shutil.which("uv") or not (REPO / "pyproject.toml").is_file()),
                    reason="uv builds the wheel from the checkout's pyproject.toml")
def test_the_wheel_holds_the_command_and_what_its_tools_read(tmp_path):
    if artifact := os.environ.get("DAODAN_WHEEL"):
        wheel = Path(artifact).resolve(strict=True)
    else:
        source = tmp_path / "source"  # a copy: the build writes nothing in the checkout
        source.mkdir()
        for name in ("pyproject.toml", "README.md", "LICENSE"):
            shutil.copy(REPO / name, source / name)
        shutil.copytree(REPO / "daodan", source / "daodan", ignore=shutil.ignore_patterns("__pycache__"))
        built = subprocess.run(["uv", "build", "--wheel", "--out-dir", str(tmp_path / "out"), str(source)],
                               capture_output=True, text=True, timeout=600)
        assert built.returncode == 0, built.stderr
        (wheel,) = (tmp_path / "out").glob("daodan-*.whl")
    with zipfile.ZipFile(wheel) as archive:
        names = set(archive.namelist())
        entry = next(name for name in names if name.endswith(".dist-info/entry_points.txt"))
        assert "daodan = daodan.__main__:main" in archive.read(entry).decode("utf-8")
        assert "daodan/core/premap/renovate.py" not in names
        assert "daodan/core/premap/mercury_manifests.py" in names
        assert hashlib.sha256(archive.read("daodan/data/mercury.tgz")).hexdigest() == stack_analyser.SHA256
        versions = json.loads(archive.read("daodan/data/service-registry.json"))["versions"]
        criteria = json.loads(archive.read("daodan/formats/data/file-criteria.json"))
        assert versions["stack-analyser"] == criteria["scanner"] == stack_analyser.VERSION
    assert not [name for name in HELD if name not in names]
    for page in ("app", "viewer"):
        assets = REPO / "daodan" / "assets" / page
        assert {path.relative_to(REPO).as_posix() for path in assets.rglob("*") if path.is_file()} <= names
    assert sum(name.startswith("daodan/data/marks/") for name in names) == len(list((REPO / "daodan/data/marks").iterdir()))
