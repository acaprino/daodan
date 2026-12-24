"""The measure of a start with a file the person supplies (`benchmarks/start-recipe/supplied.py`). No program runs."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

from daodan.core import commands
from daodan.core.dynamic import app
from test_kubernetes_start import SERVICE, _own_cache, config, deployment_of, read  # noqa: F401

SCRIPT = Path(__file__).resolve().parents[1] / "benchmarks/start-recipe/supplied.py"
spec = importlib.util.spec_from_file_location("start_recipe_supplied", SCRIPT)
supplied = importlib.util.module_from_spec(spec)
spec.loader.exec_module(supplied)


def test_each_try_gets_the_file_and_only_the_second_the_other_values(tmp_path, monkeypatch):
    def manifests(path: str) -> str:
        return deployment_of(
            pod="volumes: [{name: v, secret: {secretName: jwt, items: [{key: pub, path: publickey}]}}]",
            container="volumeMounts: [{name: v, mountPath: /keys}]\n          envFrom: [{configMapRef: {name: page}}]",
        ) + config("page", KEY_PATH=path, TRACING="true") + SERVICE

    record, given = read(tmp_path, manifests("/other/key"), manifests("/keys/publickey")), []

    def observe(project, planned, out):
        [one] = planned["apps"]
        assert planned["explore"] and one["surface"] == "web" and "verify" in one
        given.append((one["image"].get("env"), planned["beside"].get("user_files"), planned["beside"].get("user_vars")))
        return {"state": "ran", "gaps": [], "apps": [{"root": "web", "state": "ready" if len(given) == 2 else "not_started"}]}

    monkeypatch.setattr(app, "observe", observe)
    found = supplied.measured(record, tmp_path, "web", "publickey", b"key-of-the-shop", {"TRACING": "false"}, tmp_path / "out")
    file = [("web", "/keys/publickey", True)]
    assert [(env["KEY_PATH"], files) for env, files, _ in given] == [("/keys/publickey", file)] * 2
    assert given[0][0]["TRACING"] == "true" and "TRACING" not in given[1][0] and given[1][2] == [("web", "TRACING")]
    assert "deployment_file_missing" in json.dumps(found["before"])
    assert all("deployment_file_missing" not in json.dumps(one["predicted"]) for one in found["tries"])
    assert "key-of-the-shop" not in json.dumps(found) and commands.env_values(str(tmp_path))
