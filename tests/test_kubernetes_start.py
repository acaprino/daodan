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

from daodan.core import commands, container, dynamic, premap, secret_mask  # noqa: E402
from daodan.core.dynamic import app, deployment, recipe, runner, start_dialogue  # noqa: E402
from daodan.core.pipeline import plan  # noqa: E402
from daodan.core.premap import compose, profiles  # noqa: E402
from daodan.core.snapshot_store import open_snapshot  # noqa: E402
from test_codebase_map_dynamic_app import Played, explorer, image_start, result as app_result, start  # noqa: E402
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
    """The variables the one start of the run gets: an image in its own container, a process in the run's."""
    planned = app.plan(record, project=project, picked=choices, choices=choices)
    [one] = planned["apps"]
    if not one.get("image"):
        return planned["beside"]["env"]
    assert planned["beside"]["env"] == {}  # Daodan's own tools run there
    return one["image"].get("env") or {}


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


def test_one_dockerfile_over_two_contexts_or_in_two_services_is_two_programs(tmp_path):
    record = read(tmp_path, deployment_of("api") + SERVICE)
    shared = {"dockerfile": "docker/Dockerfile"}
    names = [{**shared, "image": name, "context": name, "declared_in": f"{name}/compose.yml#services.{name}"} for name in ("web", "api")]
    starts = {name: {**WEB, "root": name, "image": {**shared, "context": name}} for name in ("web", "api")}
    record["image_builds"] = names
    assert deployment.containers(record, starts["api"]) and not deployment.containers(record, starts["web"])
    service = {**starts["web"], "declared_in": "web/compose.yml#services.web",
               "image": {**starts["web"]["image"], "compose_service": "web", "compose_file": "web/compose.yml"}}
    record["image_builds"] = [names[0], {**names[1], "context": "web"}]
    assert not deployment.containers(record, service)


def test_only_a_service_of_its_namespace_reaches_a_workload(tmp_path):
    other = SERVICE.replace("{name: web}", "{name: web, namespace: admin}", 1).replace("targetPort: http", "targetPort: 9999")
    web = deployment_of().replace("{name: web}", "{name: web, namespace: shop}", 1)
    assert deployment.port(read(tmp_path / "apart", web + other + SERVICE), WEB) == (8080, "skaffold.yaml")


def test_a_target_that_no_container_declares_leaves_the_port_to_verify(tmp_path):
    beside = "        - {name: proxy, image: envoy}\n"
    one_port = deployment_of().replace("{name: http, containerPort: 8080}, ", "")
    for number, (pod, target) in enumerate(((one_port + beside, "8080"), (deployment_of(), "[http]"), (deployment_of(), "{{ port }}"))):
        record = read(tmp_path / str(number), pod + SERVICE.replace("targetPort: http", f"targetPort: {target}"))
        assert deployment.containers(record, WEB) and ("image_port", "port", None) in reasons(row(record))


def test_what_a_profile_builds_is_known_even_where_its_rendering_fails(tmp_path):
    record = read(tmp_path, None)
    assert [gap["kind"] for gap in record["gaps"]] == ["model_failed"]
    assert {one["image"]: one.get("module") for one in record["image_builds"]} == {
        "web": None, "ledger": "src/ledger", "gradled": None}


def test_a_jib_build_ties_the_manifest_to_the_module_it_names(tmp_path):
    process = start("src/ledger", "start", runner="mvn")
    record = read(tmp_path, deployment_of("ledger", "{name: VERSION, value: v1}"), starts=[process])
    [one] = app.plan(record)["apps"]
    assert "port_declared_in" not in one  # a process shows its own
    assert given(record, tmp_path) == {"VERSION": "v1"}
    assert not deployment.containers(record, start("src/ledger", "start"))  # Jib builds no npm script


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
    assert app.plan(record)["apps"][0]["port"] == 8080 and given(record, tmp_path) == {"DB": "db"}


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


TWO = "{name: LOG, value: info}", "{name: LOG, value: debug}"


def two_files(tmp_path):
    return read(tmp_path, "", files={"k8s/dev.yaml": deployment_of(env=TWO[0]), "k8s/prod.yaml": deployment_of(env=TWO[1])})


def two_containers(tmp_path):
    return read(tmp_path, deployment_of(env=TWO[0]) + f"        - {{name: worker, image: web, env: [{TWO[1]}]}}\n")


def two_namespaces(tmp_path):
    return read(tmp_path, "---\n".join(deployment_of(env=env).replace("{name: web}", f"{{name: web, namespace: {space}}}", 1)
                                       for env, space in zip(TWO, ("dev", "prod"), strict=True)))


@pytest.mark.parametrize("read_two", [two_files, two_containers, two_namespaces])
def test_two_values_wait_for_the_person_wherever_they_stand(tmp_path, read_two):
    record = read_two(tmp_path)
    assert given(record, tmp_path) == {}
    assert ("variable_sources_disagree", "LOG", None) in reasons(row(record))
    [log] = dynamic.variables_of(record, None, "starts", "web")["items"]
    assert [one["value"] for one in log["options"]] == ["info", "debug"]
    if read_two is two_files:
        assert [one["source"] for one in log["options"]] == ["k8s/dev.yaml (k8s)", "k8s/prod.yaml (k8s)"]


@pytest.mark.parametrize("other, gap", [
    ("{name: DB, valueFrom: {secretKeyRef: {name: s, key: k}}}", "manual_secret"),
    ("{name: DB, valueFrom: {fieldRef: {fieldPath: status.podIP}}}", "manual_cluster"), ("", None)])
def test_a_value_one_container_does_not_get_is_offered_and_not_chosen(tmp_path, other, gap):
    record = read(tmp_path, deployment_of(env="{name: DB, value: sqlite}") + SERVICE, deployment_of(env=other) + SERVICE)
    assert given(record, tmp_path) == {}
    assert reasons(row(record)) == {("variable_not_selected", "DB", gap)}
    [item] = dynamic.variables_of(record, None, "starts", "web")["items"]
    assert [one["value"] for one in item["options"]] == ["sqlite"]


def test_two_configmaps_of_one_name_in_a_folder_give_no_value(tmp_path):
    env = "{name: LOG, valueFrom: {configMapKeyRef: {name: c, key: l, optional: true}}}"
    record = read(tmp_path, "", files={f"k8s/{name}.yaml": deployment_of(env=env) + config("c", l=level) + SERVICE
                                       for name, level in (("dev", "debug"), ("prod", "info"))})
    assert given(record, tmp_path) == {}
    assert reasons(row(record)) == {("variable_not_selected", "LOG", "manual_cluster")}


def test_an_optional_reference_that_is_there_replaces_an_earlier_value(tmp_path):
    env = "{name: USER, valueFrom: {secretKeyRef: {name: s, key: u, optional: true}}}"
    secret = "\n---\nkind: Secret\nmetadata: {name: s}\nstringData: {u: x}\n"
    manifest = deployment_of(env=env, container="envFrom: [{configMapRef: {name: c}}]") + config("c", USER="placeholder") + SERVICE
    assert given(read(tmp_path / "absent", manifest), tmp_path) == {"USER": "placeholder"}
    record = read(tmp_path / "there", manifest + secret)
    assert given(record, tmp_path) == {} and reasons(row(record)) == {("variable_not_selected", "USER", "manual_secret")}


def test_a_template_and_the_stand_in_of_an_environment_file_are_no_values(tmp_path):
    stand_in = f"./daodan-dotenv-{b'.env'.hex()}-{b'LOG'.hex()}"
    record = read(tmp_path, deployment_of(env=f"{{name: LOG, value: {stand_in}}}, {{name: LEVEL, value: {{{{ level }}}}}}") + SERVICE)
    assert given(record, tmp_path) == {}
    assert reasons(row(record)) == {("variable_not_selected", name, "manual_cluster") for name in ("LOG", "LEVEL")}


def test_the_values_of_an_image_leave_the_other_starts_beside_it(tmp_path):
    record = read(tmp_path, deployment_of(env="{name: NODE_OPTIONS, value: --require ./tracing.js}") + SERVICE,
                  starts=[start("a", "start"), WEB])
    planned = app.plan(record, project=tmp_path)
    assert "per_app" not in planned["beside"] and planned["beside"]["env"] == {}
    [image] = [one["image"] for one in planned["apps"] if one.get("image")]
    assert runner.image_service(0, {"image": image}, "tag", 8080, {}, [])["env"] == {"NODE_OPTIONS": "--require ./tracing.js"}


def test_each_start_of_a_folder_lists_its_own_variables(tmp_path):
    record = read(tmp_path, deployment_of(env="{name: MODE, value: web}, "
                                          "{name: DB_PASSWORD, valueFrom: {secretKeyRef: {name: s, key: k}}}") + SERVICE,
                  starts=[start("web", "start"), WEB])
    shown = plan._alternatives(dynamic.offered(None, record), (), None)
    listed = plan._listed(shown, None, {"record": record, "project": None, "tracked": {}, "user_values": {}, "examples": {}, "gaps": []})
    native, image = sorted(listed["alternatives"], key=lambda one: one["mode"] == "image")
    assert native["preselected"] and listed["variables"] == [] and "variables" not in native
    assert [(item["name"], item.get("manual"), bool(item["chosen"])) for item in image["variables"]["items"]] == [
        ("DB_PASSWORD", "secret", False), ("MODE", None, True)]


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


def test_a_secret_on_a_line_of_its_own_is_masked_beside_an_address(tmp_path):
    key = "AKIA" + "Z7QXW2MNB4LKJ6HD"
    held = {"DB_URI": "postgresql://shop:Vq7-long-pass@db:5432/shop", "NOTES": f"x\n{key}\n", "GREETING": "hello"}
    record = read(tmp_path, config("demo", **held))
    assert key not in json.dumps(record) and record["profiles"][0]["config"]["configmaps"]["demo"]["GREETING"] == "hello"
    withheld = read(tmp_path / "key", config("demo", **held, **{key: "x"}))
    assert key not in json.dumps(withheld)


def test_the_person_settles_a_manual_variable(tmp_path):
    record = read(tmp_path, deployment_of(env="{name: DB_PASSWORD, valueFrom: {secretKeyRef: {name: db, key: p}}}") + SERVICE)
    choice = {key: value for key, value in dynamic.offered(None, record)[0].items() if key != "deployed"}
    assert reasons(row(record, [{**choice, "env": {"DB_PASSWORD": None}}])) == set()
    assert reasons(row(record, [{**choice, "env": {"DB_PASSWORD": dynamic.USER_ENV}}])) == {("value_missing", "DB_PASSWORD", None)}


def test_before_the_run_the_chat_asks_only_a_secret_for_which_the_manifests_offer_no_value(tmp_path):
    record = read(tmp_path, deployment_of(env="{name: API_KEY, valueFrom: {secretKeyRef: {name: s, key: k}}}, "
                                          "{name: POD_IP, valueFrom: {fieldRef: {fieldPath: status.podIP}}}, "
                                          "{name: MODE, value: web}") + SERVICE)
    needs = recipe.Needs(record, tmp_path)
    assert {item["name"]: item.get("manual") for item in needs.variables("web")["items"]} == {
        "API_KEY": "secret", "MODE": None, "POD_IP": "cluster"}
    assert start_dialogue.missing(needs, WEB) == {"API_KEY": start_dialogue.OF_MANIFESTS}  # no person has a pod's address


def test_a_file_a_secret_mounts_is_said(tmp_path):
    record = read(tmp_path, deployment_of(
        pod="volumes: [{name: keys, secret: {secretName: jwt}}, {name: tmp, emptyDir: {}}]",
        container="volumeMounts: [{name: keys, mountPath: /keys}, {name: tmp, mountPath: /tmp}]") + SERVICE)
    assert reasons(row(record)) == {("deployment_file_missing", "/keys/", None)}  # nobody names its files


@pytest.mark.parametrize("volume, mount, paths", [
    ("secret: {secretName: jwt, items: [{key: jwt.pub, path: public.pem}]}", "mountPath: /keys", ["/keys/public.pem"]),
    ("secret: {secretName: jwt, items: [{key: a, path: a/b.pem}]}", "mountPath: /keys/", ["/keys/a/b.pem"]),
    ("secret: {secretName: held}", "mountPath: /keys", ["/keys/one", "/keys/two"]),
    ("configMap: {name: page}", "mountPath: /srv", ["/srv/index.html"]),
    ("configMap: {name: page}", "mountPath: /srv/home.html, subPath: index.html", ["/srv/home.html"]),
    ("secret: {secretName: jwt}", "mountPath: /srv/key, subPath: key", ["/srv/key"]),
    ("projected: {sources: [{secret: {name: held}}, {configMap: {name: gone}}, {serviceAccountToken: {path: token}}]}",
     "mountPath: /all", ["/all/", "/all/one", "/all/token", "/all/two"]),
    ("secret: {secretName: jwt, items: [{key: a, path: ../../etc/passwd}]}", "mountPath: /keys", []),
    ("persistentVolumeClaim: {claimName: data}", "mountPath: /data", []),
    ("configMap: {name: store}", "mountPath: /cfg", ["/cfg/app.conf", "/cfg/keystore.jks"]),
    ("configMap: {name: page}", "mountPath: /srv/home.html, subPathExpr: $(POD).html", ["/srv/home.html/"]),
    ("secret: {secretName: jwt, optional: true, items: [{key: a, path: a.pem}]}", "mountPath: /keys", []),
    ("secret: {secretName: held, optional: true}", "mountPath: /keys", ["/keys/one", "/keys/two"]),
    ("projected: {sources: [{secret: {name: jwt, optional: true}}, {configMap: {name: page}}]}", "mountPath: /all", ["/all/index.html"]),
])
def test_the_volume_names_the_files_of_a_mount(tmp_path, volume, mount, paths):
    held = ("\n---\napiVersion: v1\nkind: Secret\nmetadata: {name: held}\ndata: {one: eA==}\nstringData: {two: x}\n---\n"
            "apiVersion: v1\nkind: ConfigMap\nmetadata: {name: store}\ndata: {app.conf: x}\nbinaryData: {keystore.jks: eA==}\n")
    record = read(tmp_path, deployment_of(pod=f"volumes: [{{name: v, {volume}}}]",
                                          container=f"volumeMounts: [{{name: v, {mount}}}]")
                  + held + config("page", **{"index.html": "x"}) + SERVICE)
    assert deployment.manual(record, WEB)["files"] == paths


@pytest.mark.parametrize("volume, plain", [
    ("configMap: {name: page}", ["/srv/index.html"]), ("secret: {secretName: page, items: [{key: i, path: index.html}]}", []),
    ("projected: {sources: [{serviceAccountToken: {path: token}}, {configMap: {name: page}}]}", ["/srv/index.html"]),
    ("projected: {sources: [{secret: {name: a, items: [{key: i, path: index.html}]}}, {configMap: {name: page}}]}", [])])
def test_the_plan_says_which_files_take_a_config_map_s_place(tmp_path, volume, plain):
    record = read(tmp_path, deployment_of(pod=f"volumes: [{{name: v, {volume}}}]", container="volumeMounts: [{name: v, mountPath: /srv}]")
                  + config("page", **{"index.html": "x"}) + SERVICE)
    assert deployment.manual(record, WEB)["config_files"] == plain
    commands.set_start_file(str(tmp_path), "web", "/srv/index.html", b"x")
    assert app.plan(record, project=tmp_path)["beside"]["user_files"] == [("web", "/srv/index.html", not plain)]


@pytest.mark.parametrize("mounts", [
    "{name: s, mountPath: /srv/a, subPath: a}, {name: c, mountPath: /srv}", "{name: c, mountPath: /srv}, {name: s, mountPath: /srv/a, subPath: a}",
    "{name: c, mountPath: /srv}, {name: s, mountPath: /srv}"])
def test_a_file_a_secret_can_give_too_is_the_secret_s(tmp_path, mounts):
    record = read(tmp_path, deployment_of(pod="volumes: [{name: c, configMap: {name: page}}, {name: s, secret: {secretName: away}}]",
                                          container=f"volumeMounts: [{mounts}]") + config("page", a="x") + SERVICE)
    found = deployment.manual(record, WEB)
    assert "/srv/a" in found["files"] and found["config_files"] == []


def test_the_keys_of_a_secret_the_project_holds_elsewhere_name_the_files_and_the_variables_and_give_no_value(tmp_path):
    record = read(tmp_path, deployment_of(pod="volumes: [{name: v, secret: {secretName: jwt}}]", container=(
        "volumeMounts: [{name: v, mountPath: /keys}]\n          envFrom: [{secretRef: {name: jwt}}]")) + SERVICE,
                  files={"extras/jwt.yaml": "apiVersion: v1\nkind: Secret\nmetadata: {name: jwt}\ndata: {public.pem: c2VudGluZWw=}\n"})
    assert deployment.manual(record, WEB) == {"variables": {"public.pem": "secret"}, "files": ["/keys/public.pem"],
                                              "config_files": [], "unread": []}
    assert "c2VudGluZWw" not in json.dumps(record)


KEYS = dict(pod="volumes: [{name: keys, secret: {secretName: jwt, items: [{key: k, path: public.pem}]}}]",
            container="volumeMounts: [{name: keys, mountPath: /keys}]")
KEY = b"-----BEGIN PUBLIC KEY-----\nMFkwEwYHKoZIzj0CAQYI\n-----END PUBLIC KEY-----\n"


@pytest.fixture(autouse=True)
def _own_cache(tmp_path_factory, monkeypatch):
    cache = tmp_path_factory.mktemp("cache")
    monkeypatch.setattr(commands, "shared_cache_dir", lambda: cache)


def test_a_supplied_file_settles_the_doubt_and_only_its_name_is_kept(tmp_path):
    record = read(tmp_path, deployment_of(**KEYS) + SERVICE)
    commands.set_start_file(str(tmp_path), "web", "/keys/public.pem", KEY)
    commands.set_start_file(str(tmp_path), "web", "/elsewhere", KEY)  # no manifest names it
    planned = app.plan(record, project=tmp_path)
    assert planned["beside"]["user_files"] == [("web", "/keys/public.pem", True)]
    [attempt] = recipe.recipes(record, planned, tmp_path)
    assert attempt.row["state"] == recipe.READY and attempt.row["reasons"] == []
    assert attempt.row["recipe"]["files"] == [{"path": "/keys/public.pem", "source": "user"}]
    assert [one["files"] for one in dynamic.offered(None, record)] == [["/keys/public.pem"]]
    assert "MFkw" not in json.dumps([planned, attempt.row])
    commands.set_start_file(str(tmp_path), "web", "/keys/public.pem", None)
    assert "user_files" not in app.plan(record, project=tmp_path)["beside"]


def test_a_supplied_file_needs_an_image_apart_from_the_steps_of_the_ci(tmp_path):
    record = read(tmp_path, deployment_of(**KEYS) + SERVICE)
    record |= {"tests": [{"root": "web", "runner": "pytest", "declared_in": "ci.yml#t"}],
               "ci_steps": [{"declared_in": "ci.yml#s", "tests": "ci.yml#t", "cwd": ".", "run": "true"}]}
    commands.set_start_file(str(tmp_path), "web", "/keys/public.pem", KEY)
    [attempt] = recipe.recipes(record, app.plan(record, project=tmp_path), tmp_path)
    assert reasons(attempt.row) == {("private_settings_unavailable", None, None)}


@pytest.mark.parametrize("path", ["keys/public.pem", "/keys/../etc/passwd", "//keys", "", None, 3])
def test_a_supplied_file_has_an_absolute_path(tmp_path, path):
    with pytest.raises(ValueError):
        commands.set_start_file(str(tmp_path), ".", path, KEY)


@pytest.mark.parametrize("data", [b"", b"x" * (commands.MAX_START_FILE + 1)])
def test_a_supplied_file_has_the_size_of_a_secret(tmp_path, data):
    with pytest.raises(ValueError):
        commands.set_start_file(str(tmp_path), ".", "/keys/public.pem", data)


def test_the_run_gives_the_file_to_the_container_of_the_app(tmp_path, monkeypatch):
    """A process: a Jib module links by its folder. The file taken away after the plan stops the run with its cause."""
    played = Played({"app-0.json": app_result()}, {"execute.log": "DAODAN-APP 0 exit 0 4\n"})
    monkeypatch.setattr(container, "run_in_container", played)
    monkeypatch.setattr(container, "free_memory", lambda *_: 64 * 2**30)
    monkeypatch.setattr(runner.preparation, "fetched", lambda url, digest, name: Path(name))
    module = {**start("src/ledger", "start"), "runner": "mvn"}
    record = read(tmp_path, deployment_of("ledger", **KEYS) + SERVICE, starts=[module])
    commands.set_start_file(str(tmp_path), "src/ledger", "/keys/public.pem", KEY)
    planned = app.plan(record, project=tmp_path)
    assert planned["beside"]["user_files"] == [("src/ledger", "/keys/public.pem", True)]
    app.observe(tmp_path, planned, tmp_path / "runs")
    assert (played.given["secret_files"], played.given["config_files"]) == ({"/keys/public.pem": KEY}, ())
    commands.set_start_file(str(tmp_path), "src/ledger", "/keys/public.pem", None)
    seen = app.observe(tmp_path, planned, tmp_path / "runs")
    assert (seen["state"], seen["cause"]) == ("gap", runner.missing_file("src/ledger", "/keys/public.pem"))


def test_another_content_of_the_file_runs_the_start_again(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(app, "observe", explorer(calls))
    record = read(tmp_path, deployment_of("ledger", **KEYS) + SERVICE, starts=[{**start("src/ledger", "start"), "runner": "mvn"}])
    again = []
    for content in (KEY, KEY, KEY + b"other"):
        commands.set_start_file(str(tmp_path), "src/ledger", "/keys/public.pem", content)
        again.append(bool(app.explore(tmp_path / "manifest.sqlite", tmp_path, record, "snapshot", tmp_path / "runs", graphs={}).get("reused")))
    assert again == [False, True, False]


def test_the_plan_offers_the_files_of_a_start_and_says_which_the_person_supplied(tmp_path, monkeypatch):
    from daodan.core import entry_points, stack_recognition
    record = read(tmp_path, deployment_of(**KEYS) + SERVICE)
    monkeypatch.setattr(premap, "state", lambda manifest: {"state": "fresh"})
    monkeypatch.setattr(premap, "load_record", lambda manifest: record)
    monkeypatch.setattr(entry_points, "state", lambda manifest: {"state": "stale"})
    monkeypatch.setattr(stack_recognition, "fresh", lambda manifest: None)

    def offered():
        [action] = plan._found(tmp_path / "m" / "manifest.sqlite", {}, {}, [], lambda tools, hosts=(): None, str(tmp_path))["explore"]
        [one] = action["alternatives"]
        return one["files"], one["readiness"]["state"]

    assert offered() == ([{"path": "/keys/public.pem", "saved": False}], "to_verify")
    commands.set_start_file(str(tmp_path), "web", "/keys/public.pem", KEY)
    assert offered() == ([{"path": "/keys/public.pem", "saved": True}], "ready")


@pytest.mark.parametrize("name, value, withheld", [
    ("POSTGRES_PASSWORD", "a", True), ("PGPASSWORD", "a", True), ("clientSecret", "a", True), ("API_KEY", "a", True),
    ("spring.datasource.password", "a", True), ("DB_URI", "postgresql://u:long-pass@h/d", True),
    ("TOKEN_EXPIRY_SECONDS", "3600", False), ("PUB_KEY_PATH", "/tmp/key", False), ("MAX_OUTPUT_TOKENS", "4096", False),
    ("DB_PASSWORD2", "a", True), ("DB_PASSWORD_1", "a", True), ("OAUTH2", "a", False),
    ("DB_URL", "postgresql://shop:shop@db/shop", True), ("CACHE", "redis://:pw@cache:6379", True),
    ("DB_URL", "jdbc:postgresql://db/a?user=shop&password=shop", True), ("DB", "host=db password=shop", True),
    ("DB", "Server=db;User Id=sa;Password=shop", True), ("JAVA_OPTS", "-Xmx1g -Ddb.password=shop", True),
    ("DB_URL", "jdbc:postgresql://db:5432/shop?ssl=true", False), ("PAGE", "http://[shop", False),
    ("MONKEY", "a", False), ("DB_PASSWORD", "", False), ("RESET_PASSWORD", "true", False), ("DB_PASSWORD", "1", True)])
def test_a_credential_is_known_by_its_shape_or_by_the_last_word_of_its_name(name, value, withheld):
    assert secret_mask.credential(name, value) is withheld


def test_a_credential_among_the_settings_of_a_value_is_read_alone(monkeypatch):
    monkeypatch.setattr(secret_mask, "masked", lambda text, path: {"found": text == "vendor=abc-123\n"})
    assert secret_mask.credential("OPTIONS", "https://h.example/x?a=1&vendor=abc-123&b=2")


def test_plain_manifests_are_read_with_no_tool(tmp_path):
    record = read(tmp_path, "", files={"deploy/web.yaml": deployment_of(env="{name: MODE, value: web}"),
                                       "deploy/service.yaml": SERVICE})
    [one] = app.plan(record)["apps"]
    assert (one["port"], one["port_declared_in"]) == (8080, "deploy/web.yaml")
