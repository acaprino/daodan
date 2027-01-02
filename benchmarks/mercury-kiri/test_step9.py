"""The record of step 9 on invented evidence: what it keeps, and that it gives the product's own report.

python -B -m pytest benchmarks/mercury-kiri/test_step9.py -q
"""

from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path[:0] = [str(HERE), str(REPO), str(REPO / "tests")]

import step9  # noqa: E402
from daodan.core import engine_pass, premap, technologies  # noqa: E402
from daodan.security import scan  # noqa: E402
from test_security import _feeds, _update  # noqa: E402

SITE = {"declared_in": "app/pyproject.toml#L4", "sources": ["uv@1"]}
FACTS = {
    "inputs_digest": "facts",
    "starts": [{"command": ["run", "--token", "SECRET-start"]}],
    "units": [
        {
            "name": "app",
            "kind": "python-project",
            "root": "app",
            "manifest": "app/pyproject.toml",
            "config": {"scripts": {"serve": "SECRET-script"}, "requirements": ["app/requirements.txt"]},
        }
    ],
    "packages": [
        {"ecosystem": "pypi", "name": "our-lib", "version": ">=1", **SITE},
        {"ecosystem": "pypi", "name": "tool", "version": "git+https://user:SECRET-url@git.example/tool", **SITE},
        {"ecosystem": "crates", "name": "widget", "version": "^1", "declared_in": "Cargo.toml#L3"},
    ],
    "configured_services": [
        {
            "name": "db",
            "image": "postgres:16",
            "image_line": 3,
            "environment": ["SECRET-env"],
            "declared_in": "compose.yml.services.db",
        }
    ],
    "docker_builds": [
        {
            "dockerfile": "Dockerfile",
            "stages": [
                {
                    "name": "build",
                    "base": "node:24",
                    "line": 1,
                    "commands": [
                        {"kind": "COPY", "line": 2, "from": "registry.example/tool:2", "paths": ["SECRET-path"]},
                        {
                            "kind": "RUN",
                            "line": 3,
                            "cmd": ["SECRET-run"],
                            "mounts": [{"from": "busybox:1", "target": "/x"}],
                        },
                    ],
                }
            ],
        }
    ],
    "toolchains": [{"tool": "python", "version": "3.13.1", "declared_in": ".python-version", "detail": "SECRET-tool"}],
    "gaps": [{"kind": "model_failed", "source": "cargo@1", "path": "Cargo.toml", "detail": "SECRET-stderr"}],
}
STACK = {
    "inputs_digest": "stack",
    "technologies": [{"id": "python", "reason": "SECRET-stack"}],
    "modules": [
        {
            "id": "app",
            "name": "SECRET-module",
            "libraries": [{"ecosystem": "crates", "name": "widget", "version": "^1", "path": "Cargo.toml", "line": 3}],
            "resolved_libraries": [
                {
                    "ecosystem": "crates",
                    "name": "widget",
                    "version": "1.5.0",
                    "direct": True,
                    "path": "Cargo.lock",
                    "declared_in": "Cargo.toml",
                }
            ],
        }
    ],
}
ENVIRONMENT = {"source": "scip-python", "packages": {"app": {"our-lib": "1.9"}}}
REFERENCES = [
    {
        "manager": "npm",
        "package": "@scope/example",
        "version": "2.1.0",
        "path": "web/a.js",
        "source": "scip-typescript",
        "language": "typescript",
    }
]


@pytest.fixture
def side(tmp_path, monkeypatch):
    manifest = tmp_path / "map/manifest.sqlite"
    manifest.parent.mkdir()
    manifest.write_bytes(b"")
    monkeypatch.setattr(premap, "current", lambda _: FACTS)
    monkeypatch.setattr(technologies, "fresh", lambda _, facts: STACK)
    monkeypatch.setattr(engine_pass, "indexed_dependencies", lambda _: (ENVIRONMENT, REFERENCES, True))
    return manifest


def test_a_record_gives_the_report_of_the_product(side, tmp_path):
    catalogue = tmp_path / "advisories.sqlite3"
    _update(catalogue, _feeds())
    product = scan._analyze(catalogue, side, STACK, FACTS)
    assert {row["name"] for row in product["findings"]} == {"our-lib", "widget", "@scope/example"}
    assert step9.replay(step9.inputs(side), REPO, catalogue) == json.loads(json.dumps(product))


def test_a_record_holds_no_command_setting_or_credential(side):
    text = json.dumps(step9.inputs(side))
    assert "SECRET" not in text
    assert "git+https://git.example/tool" in text  # the address stays, without who asks


def test_a_field_the_step_needs_is_never_dropped_in_silence(side, monkeypatch):
    monkeypatch.delitem(step9.FACTS, "packages")
    with pytest.raises(ValueError, match="does not give the report"):
        step9.inputs(side)


def test_evidence_the_product_refuses_has_its_reason_and_the_product_is_left_as_it_was(side, monkeypatch):
    report = scan.report
    monkeypatch.setattr(technologies, "fresh", lambda _, facts: None)
    with pytest.raises(ValueError, match="stale dependency evidence"):
        step9.inputs(side)
    assert scan.report is report


def test_a_frozen_edition_answers_at_its_own_date(side, tmp_path):
    catalogue = tmp_path / "advisories.sqlite3"
    _update(catalogue, _feeds())
    record = step9.inputs(side)
    fresh = step9.replay(record, REPO, catalogue)
    with sqlite3.connect(catalogue) as db:
        db.execute("UPDATE feeds SET checked = checked - 30 * 86400, updated = updated - 30 * 86400")
    db.close()
    later = step9.replay(record, REPO, catalogue)
    assert later["components"] == fresh["components"] and later["findings"] == fresh["findings"]
    assert {row["state"] for row in later["feeds"].values()} == {"ready"}


def test_a_broken_edition_is_an_error_and_never_an_answer_with_no_advisory(side, tmp_path):
    catalogue = tmp_path / "advisories.sqlite3"
    _update(catalogue, _feeds())
    record = step9.inputs(side)
    with sqlite3.connect(catalogue) as db:
        db.execute("DELETE FROM records WHERE feed='crates'")
    db.close()
    with pytest.raises(RuntimeError, match="incomplete local feed: crates"):
        step9.replay(record, REPO, catalogue)
