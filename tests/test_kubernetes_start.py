"""What a start takes from the project's Kubernetes manifests (`dynamic/deployment.py`, `premap/profiles.py`): over an
exact image name alone, and never a credential. Skaffold's answers are written here: no tool runs.

    python -B -m pytest -q -p no:cacheprovider tests/test_kubernetes_start.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from daodan.core import commands, dynamic, premap, secret_mask  # noqa: E402
from daodan.core.dynamic import app, deployment, recipe  # noqa: E402
from daodan.core.premap import compose, profiles  # noqa: E402
from daodan.core.snapshot_store import open_snapshot  # noqa: E402
from test_codebase_map_dynamic_app import image_start, start  # noqa: E402
from test_codebase_map_premap_profiles import _manifest_of  # noqa: E402

WEB = image_start("web", service=None, port=None)
SENTINEL = "shop-weak"
DIAGNOSED = """apiVersion: skaffold/v4beta11
kind: Config
build:
  artifacts:
    - {image: web, context: /work/web, docker: {dockerfile: Dockerfile}}
    - {image: ledger, context: /work, jib: {project: src/ledger}}
    - {image: gradled, context: /work, jib: {project: ':gradled'}}
"""
SERVICE = """
---
apiVersion: v1
kind: Service
metadata: {name: web}
spec:
  selector: {app: web}
  ports: [{port: 80, targetPort: http}]
"""


def deployment_of(image: str = "web", env: str = "", port: int = 8080, pod: str = "", container: str = "") -> str:
    return f"""apiVersion: apps/v1
kind: Deployment
metadata: {{name: web}}
spec:
  template:
    metadata: {{labels: {{app: web}}}}
    spec:
      {pod}
      containers:
        - name: main
          image: {image}
          ports: [{{name: http, containerPort: {port}}}, {{name: metrics, containerPort: 9100}}]
          {container}
          env: [{env}]
"""


def config(name: str, **data: str) -> str:
    return f"\n---\napiVersion: v1\nkind: ConfigMap\nmetadata: {{name: {name}}}\ndata: {json.dumps(data)}\n"


def read(tmp_path: Path, *rendered: str | None, starts: list[dict] = (WEB,), files: dict[str, str] | None = None) -> dict:
    """The record of a project whose Skaffold renders `rendered`, one per profile (None: the rendering fails)."""
    named = "".join(f"  - name: p{number}\n" for number in range(1, len(rendered)))
    manifest = _manifest_of(tmp_path, {
        "skaffold.yaml": "apiVersion: skaffold/v4beta11\nkind: Config\n" + (f"profiles:\n{named}" if named else ""),
        **(files or {})})
    with open_snapshot(manifest) as store:
        context = premap.Context(manifest, store)
        asked = profiles.commands(context)
        told = profiles.read(context, asked, [
            {"returncode": int(text is None), "stderr": "", "root": "/work",
             "stdout": f"{text or ''}{profiles.DIAGNOSED}\n{DIAGNOSED}"} for text in rendered])
        plain = profiles.read_files(context) or {}
    parts = [{"source": name, "rank": rank, "facts": out.get("facts") or {}, "covers": {}}
             for name, rank, out in (("profiles", "model", told), ("profiles-files", "reader", plain))]
    return {**premap.join(parts), "starts": list(starts), "gaps": told.get("gaps") or []}


def given(record: dict, project: Path, choices: list[dict] | None = None) -> dict:
    """The variables the run gets."""
    return app.plan(record, project=project, picked=choices, choices=choices)["beside"]["env"]


def row(record: dict, choices: list[dict] | None = None) -> dict:
    planned = app.plan(record, choices=choices)
    [attempt] = recipe.recipes(record, planned, None, None if choices is None else dynamic.picked(
        dynamic.offered(None, record), choices), choices)
    return attempt.row


def reasons(found: dict) -> set[tuple]:
    return {(one["kind"], one.get("about"), one.get("gap")) for one in found["reasons"]}


def sources(found: dict) -> dict:
    return {one["name"]: one["source"] for one in found["recipe"]["variables"]}


# --- the link and the port ------------------------------------------------------------------------------------------

def test_an_image_without_a_port_takes_the_one_the_service_of_its_manifest_reaches(tmp_path):
    record = read(tmp_path, deployment_of() + SERVICE)
    [one] = app.plan(record)["apps"]
    assert (one["port"], one["port_declared_in"]) == (8080, "skaffold.yaml")  # not 9100: no Service reaches it
    assert row(record)["state"] == recipe.READY
    [offer] = dynamic.offered(None, record)
    assert offer["port"] is None and offer["deployed"] == {"port": 8080, "declared_in": "skaffold.yaml"}


def test_the_person_and_the_declaration_come_before_the_manifest(tmp_path):
    record = read(tmp_path, deployment_of() + SERVICE)
    choice = {**{key: value for key, value in dynamic.offered(None, record)[0].items() if key != "deployed"}, "port": 7000}
    [one] = app.plan(record, picked=[choice], choices=[choice])["apps"]
    assert one["port"] == 7000 and "port_declared_in" not in one
    [declared] = app.plan({**record, "starts": [{**WEB, "port": 3000}]})["apps"]
    assert declared["port"] == 3000


@pytest.mark.parametrize("image, linked", [
    ("web", True), ("web:1.2", True), ("web@sha256:" + "0" * 64, True),
    ("registry.example.com/shop/web", False), ("localhost:5000/web", False), ("shop-web", False)])
def test_only_the_exact_name_of_the_build_links(tmp_path, image, linked):
    assert bool(deployment.containers(read(tmp_path, deployment_of(image)), WEB)) is linked


def test_two_ports_stay_to_verify(tmp_path):
    for record in (read(tmp_path / "profiles", deployment_of() + SERVICE, deployment_of(port=9090) + SERVICE),
                   read(tmp_path / "unselected", deployment_of())):  # with no Service, two declared ports
        assert ("image_port", "port", None) in reasons(row(record))


def test_a_name_that_does_not_say_what_it_is_built_from_links_nothing(tmp_path):
    record = read(tmp_path, deployment_of() + SERVICE)
    web = next(one for one in record["image_builds"] if one["image"] == "web")
    two_places = {**record, "image_builds": [web, {**web, "dockerfile": "other/Dockerfile"}]}
    two_names = {**record, "image_builds": [web, {**web, "image": "web-admin"}]}
    other_stage = {**record, "image_builds": [{**web, "target": "debug"}]}
    assert deployment.containers(record, WEB)
    assert not any(deployment.containers(one, WEB) for one in (two_places, two_names, other_stage))


def test_what_a_profile_builds_is_known_even_where_its_rendering_fails(tmp_path):
    record = read(tmp_path, None)
    assert [gap["kind"] for gap in record["gaps"]] == ["model_failed"]
    assert {one["image"]: one.get("module") for one in record["image_builds"]} == {
        "web": None, "ledger": "src/ledger", "gradled": None}


def test_a_jib_build_ties_the_manifest_to_the_module_it_names(tmp_path):
    process = start("src/ledger", "start")
    record = read(tmp_path, deployment_of("ledger", "{name: VERSION, value: v1}"), starts=[process])
    [one] = app.plan(record)["apps"]
    assert "port_declared_in" not in one  # a process shows its own
    assert given(record, tmp_path) == {"VERSION": "v1"}


def test_compose_names_the_image_of_its_build_and_keeps_its_own_surroundings(tmp_path):
    manifest = _manifest_of(tmp_path, {"docker-compose.yml": "services: {}\n"})
    with open_snapshot(manifest) as store:
        context = premap.Context(manifest, store)
        asked = compose.commands(context)
        served = {"web": {"build": {"context": "/work/web", "dockerfile": "Dockerfile"}, "image": "shop/web:2",
                          "environment": {"DB": "db"}}}
        facts = compose.read(context, asked, [
            {"returncode": 0, "stderr": "", "root": "/work",
             "stdout": "web\n" if "--services" in one["argv"] else json.dumps({"services": served})} for one in asked])["facts"]
    record = {**read(tmp_path / "k8s", deployment_of("shop/web:latest", "{name: DB, value: postgres.shop}") + SERVICE),
              "image_builds": facts["image_builds"], "starts": facts["starts"]}
    assert app.plan(record)["apps"][0]["port"] == 8080 and given(record, tmp_path) == {}


# --- the variables --------------------------------------------------------------------------------------------------

def test_a_value_every_profile_gives_is_chosen_and_two_values_wait_for_the_person(tmp_path):
    record = read(tmp_path, *(deployment_of(env=f"{{name: MODE, value: web}}, {{name: LOG, value: {level}}}") + SERVICE
                              for level in ("info", "debug")))
    found = row(record)
    assert given(record, tmp_path) == {"MODE": "web"}
    assert reasons(found) == {("variable_sources_disagree", "LOG", None)}
    bundle = dynamic.variables_of(record, None, "starts", "web")
    assert bundle["profiles"] == ["kubernetes"] == [bundle["default_profile"]]
    [log] = [item for item in bundle["items"] if item["name"] == "LOG"]
    assert [(one["value"], one["source"]) for one in log["options"]] == [
        ("info", "skaffold.yaml (default)"), ("debug", "skaffold.yaml (p1)")]
    [offer] = dynamic.offered(None, record)
    choice = {key: value for key, value in offer.items() if key != "deployed"} | {"env": {"LOG": log["options"][1]["id"]}}
    assert given(record, tmp_path, [choice]) == {"MODE": "web", "LOG": "debug"}


def test_the_example_files_stay_the_default_where_they_give_a_value(tmp_path):
    (tmp_path / "proj" / "web").mkdir(parents=True)
    record = read(tmp_path, deployment_of(env="{name: MODE, value: web}") + SERVICE)
    ci = {"declared_in": "ci.yml#jobs.a.services.db", "job_env": {"MODE": "ci"}, "tests": None}
    bundle = dynamic.variables_of({**record, "services": [ci], "starts": [{**WEB, "root": "."}], "image_builds": [
        {**one, "dockerfile": WEB["image"]["dockerfile"]} for one in record["image_builds"] if one["image"] == "web"]},
        None, "starts", ".")
    assert bundle["profiles"] == ["ci", "kubernetes"] and bundle["default_profile"] == "ci"
    commands._choice(str(tmp_path), {"kind": "starts", "root": ".", "source": "project", "env_profile": "kubernetes"})


def test_a_configmap_is_followed_in_its_rendering_then_in_the_project(tmp_path):
    refs = ("{name: A, valueFrom: {configMapKeyRef: {name: near, key: a}}}, "
            "{name: B, valueFrom: {configMapKeyRef: {name: far, key: b}}}, "
            "{name: C, valueFrom: {configMapKeyRef: {name: far, key: c}}}, "
            "{name: D, valueFrom: {configMapKeyRef: {name: gone, key: d}}}, "
            "{name: E, valueFrom: {configMapKeyRef: {name: gone, key: d, optional: 'true'}}}, "
            "{name: F, valueFrom: {fieldRef: {fieldPath: status.podIP}}}, {name: G, value: 'http://$(F)'}, {name: ALL, value: own}")
    record = read(tmp_path, deployment_of(env=refs, container="envFrom: [{configMapRef: {name: bulk}}, "
                                          "{configMapRef: {name: lost}}, {secretRef: {name: keys}}]")
                  + config("near", a="1") + config("bulk", ALL="bulk", MORE="x") + SERVICE,
                  files={"k8s/one.yaml": config("far", b="2", c="3"), "k8s/two.yaml": config("far", b="2", c="4")})
    assert given(record, tmp_path) == {"A": "1", "B": "2", "ALL": "own", "MORE": "x"}
    assert reasons(row(record)) == {
        *(("variable_not_selected", name, "manual_cluster") for name in "CDFG"),
        ("deployment_config_missing", "lost", None), ("deployment_config_missing", "keys", None)}


# --- what stays with the person -------------------------------------------------------------------------------------

def test_a_credential_of_a_manifest_is_named_and_never_kept(tmp_path):
    env = ("{name: DB_PASSWORD, valueFrom: {secretKeyRef: {name: db, key: password}}}, "
           f"{{name: ADMIN_PASSWORD, value: {SENTINEL}}}, "
           f"{{name: DB_URI, value: 'postgresql://shop:{SENTINEL}@db:5432/shop'}}, {{name: KEY_PATH, value: /keys/public}}")
    record = read(tmp_path, deployment_of(env=env, container="envFrom: [{configMapRef: {name: demo}}]")
                  + config("demo", DEMO_TOKEN=SENTINEL, GREETING="hello") + SERVICE)
    assert SENTINEL not in json.dumps(record["workload_containers"])
    assert given(record, tmp_path) == {"KEY_PATH": "/keys/public", "GREETING": "hello"}
    assert reasons(row(record)) == {("variable_not_selected", name, "manual_secret")
                                    for name in ("DB_PASSWORD", "ADMIN_PASSWORD", "DB_URI", "DEMO_TOKEN")}


def test_one_address_with_a_password_does_not_take_the_other_values_from_the_map(tmp_path):
    uri = "postgresql://shop:Vq7-long-pass@db:5432/shop"
    record = read(tmp_path, config("demo", DB_URI=uri, GREETING="hello"))
    assert record["gaps"] == []
    assert record["profiles"][0]["config"]["configmaps"]["demo"] == {"DB_URI": profiles.MASKED, "GREETING": "hello"}


def test_the_person_settles_a_manual_variable(tmp_path):
    record = read(tmp_path, deployment_of(env="{name: DB_PASSWORD, valueFrom: {secretKeyRef: {name: db, key: p}}}") + SERVICE)
    choice = {key: value for key, value in dynamic.offered(None, record)[0].items() if key != "deployed"}
    assert reasons(row(record, [{**choice, "env": {"DB_PASSWORD": None}}])) == set()
    assert reasons(row(record, [{**choice, "env": {"DB_PASSWORD": dynamic.USER_ENV}}])) == {("value_missing", "DB_PASSWORD", None)}


def test_a_file_a_secret_mounts_is_said(tmp_path):
    record = read(tmp_path, deployment_of(
        pod="volumes: [{name: keys, secret: {secretName: jwt}}, {name: tmp, emptyDir: {}}]",
        container="volumeMounts: [{name: keys, mountPath: /keys}, {name: tmp, mountPath: /tmp}]") + SERVICE)
    assert reasons(row(record)) == {("deployment_file_missing", "/keys", None)}


@pytest.mark.parametrize("name, value, withheld", [
    ("POSTGRES_PASSWORD", "a", True), ("PGPASSWORD", "a", True), ("clientSecret", "a", True), ("API_KEY", "a", True),
    ("spring.datasource.password", "a", True), ("DB_URI", "postgresql://u:long-pass@h/d", True),
    ("TOKEN_EXPIRY_SECONDS", "3600", False), ("PUB_KEY_PATH", "/tmp/key", False), ("MAX_OUTPUT_TOKENS", "4096", False),
    ("MONKEY", "a", False), ("DB_PASSWORD", "", False), ("RESET_PASSWORD", "true", False), ("DB_PASSWORD", "1", True)])
def test_a_credential_is_known_by_its_shape_or_by_the_last_word_of_its_name(name, value, withheld):
    assert secret_mask.credential(name, value) is withheld


def test_plain_manifests_are_read_with_no_tool(tmp_path):
    record = read(tmp_path, "", files={"deploy/web.yaml": deployment_of(env="{name: MODE, value: web}"),
                                       "deploy/service.yaml": SERVICE})
    [one] = app.plan(record)["apps"]
    assert (one["port"], one["port_declared_in"]) == (8080, "deploy/web.yaml")
