"""Tests for T2.F.3: the pre-map `profiles` facet (`compose`, `profiles`, `profiles-files`, `container_runner`)."""
from __future__ import annotations

import json
from pathlib import Path

from daodan.core import container_runner
from daodan.core import premap
from daodan.core import secret_mask
from daodan.core import snapshot
from daodan.core.premap import compose, dockerfile, profiles
from daodan.core.snapshot_store import open_snapshot


def _manifest_of(tmp_path: Path, files: dict[str, str]) -> Path:
    project = tmp_path / "proj"
    for rel, text in files.items():
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text(text, encoding="utf-8", newline="\n")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    return manifest


def test_profiles_source_registered_in_premap_and_container_runner():
    assert "profiles" in premap.IDENTITY
    assert premap.IDENTITY["profiles"] == (("profile", "tool", "declared_in"),)
    assert profiles in premap.SOURCES
    assert profiles.FILES_READER in premap.SOURCES
    spec = container_runner.TOOLS["profiles"]
    assert len(spec["files"]) == 3
    assert all(sha and len(sha) == 64 for _url, sha, _name in spec["files"])
    assert not spec.get("registries")
    assert not spec.get("hosts")


def test_compose_emits_profile_commands_and_reads_profile_facts_with_gap_on_failure(tmp_path):
    manifest = _manifest_of(tmp_path, {
        "docker-compose.yml": (
            "services:\n"
            "  db:\n"
            "    image: postgres:16\n"
            "  seed:\n"
            "    image: app:seed\n"
            "    profiles: [seed]\n"
            "  broken:\n"
            "    image: app:broken\n"
            "    profiles: [broken]\n"
        ),
    })
    with open_snapshot(manifest) as store:
        context = premap.Context(manifest, store)
        cmds = compose.commands(context)
        assert cmds is not None
        assert [c["argv"] for c in cmds] == [
            ["docker-compose", "-f", "docker-compose.yml", "config", "--format", "json"],
            ["docker-compose", "-f", "docker-compose.yml", "--profile", "broken", "config", "--format", "json"],
            ["docker-compose", "-f", "docker-compose.yml", "--profile", "seed", "config", "--format", "json"],
            ["docker-compose", "-f", "docker-compose.yml", "config", *compose.SERVICE_NAMES],
        ]
        results = [
            {"returncode": 0, "stdout": json.dumps({"services": {"db": {"image": "postgres:16"}}}), "stderr": "", "root": "/work"},
            {"returncode": 1, "stdout": "", "stderr": "env file /work/.env not found", "root": "/work"},
            {
                "returncode": 0,
                "stdout": json.dumps({
                    "services": {
                        "db": {"image": "postgres:16"},
                        "seed": {"image": "app:seed", "profiles": ["seed"], "environment": {"SEED_MODE": "demo"}},
                    }
                }),
                "stderr": "",
                "root": "/work",
            },
            {"returncode": 0, "stdout": "db\n", "stderr": "", "root": "/work"},
        ]
        out = compose.read(context, cmds, results)
    assert out["facts"]["profiles"] == [{
        "profile": "seed",
        "declared_in": "docker-compose.yml",
        "tool": "compose",
        "units": ["db", "seed"],
        "config": {
            "images": {"db": "postgres:16", "seed": "app:seed"},
            "only_in_profile": ["seed"],
            "env": {"seed": {"SEED_MODE": "demo"}},
        },
    }]
    assert any(g["kind"] == "model_failed" and "broken" in g["detail"] for g in out["gaps"])


def test_compose_reads_the_one_example_beside_an_env_file_the_project_does_not_hold(tmp_path):
    """An `env_file` the project does not hold is not in the container's copy, and `config` fails without it: with the one
    example the project publishes beside it, a copy of it is made there before Compose reads the files, and the model
    says it read the example; BuildKit's helper reads no env_file (`--no-env-resolution`), and needs no copy. Two
    examples are the project's choice, and a file Compose does not require (`required: false`) or one it interpolates
    is left alone."""
    files = {
        "compose.yaml": "services:\n  web:\n    image: app:1\n    env_file: .env\n  db:\n    image: pg:1\n"
                        "    env_file:\n      - path: db/.env\n      - path: opt.env\n        required: false\n"
                        "      - ${STAGE}.env\n",
        ".env.sample": "PORT=8000\n", "db/.env.example": "A=1\n", "db/.env.dist": "A=2\n",
    }
    project = tmp_path / "proj"
    for rel, text in files.items():
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text(text, encoding="utf-8", newline="\n")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    copy = {"argv": ["cp", ".env.sample", ".env"], "cwd": ".", "env": {}, "phase": "execute",
            "declared_in": "compose.yaml"}
    with open_snapshot(manifest) as store:
        context = premap.Context(manifest, store)
        cmds = compose.commands(context)
        assert cmds[0] == {"tool": compose.NAME, **copy} and not any(c["argv"][0] == "cp" for c in cmds[1:])
        assert not any(c["argv"][0] == "cp" for c in dockerfile.commands(context))
        model = {"services": {"web": {"image": "app:1", "environment": {"PORT": "8000"}}}}
        answer = {"returncode": 0, "stdout": json.dumps(model), "stderr": "", "root": "/work"}
        names = {"returncode": 0, "stdout": "web\n", "stderr": "", "root": "/work"}
        out = compose.read(context, cmds, [{"returncode": 0, "stdout": "", "stderr": ""},
                                           *(names if "--services" in c["argv"] else answer for c in cmds[1:])])
    assert [gap for gap in out.get("gaps", ()) if gap["kind"] == "model_partial"] == [{
        "kind": "model_partial", "path": "compose.yaml",
        "detail": "compose.yaml: .env is not in the project: Compose reads the example .env.sample beside it, which "
                  "the project publishes, in its place"}]
    assert [one["path"] for one in out["facts"]["command_files"]] == ["compose.yaml"]


def test_compose_reads_a_primary_file_with_the_override_compose_merges_into_it(tmp_path):
    """`-f compose.yaml` alone turns off the merge of `compose.override.yaml` that `docker compose up` does: the
    command names both, in Compose's order, and the override is never read alone; a file with another name is."""
    manifest = _manifest_of(tmp_path, {
        "compose.yaml": "services:\n  web:\n    image: app:1\n",
        "compose.override.yaml": "services:\n  web:\n    build: .\n    ports: ['8000:8000']\n"
                                 "  debug:\n    image: app:debug\n    profiles: [debug]\n",
        "compose.prod.yaml": "services:\n  web:\n    profiles: [prod]\n",
        "tools/docker-compose.override.yml": "services:\n  lone:\n    image: a:1\n    profiles: [lone]\n",
    })
    both = ["-f", "compose.yaml", "-f", "compose.override.yaml"]
    with open_snapshot(manifest) as store:
        context = premap.Context(manifest, store)
        cmds = compose.commands(context)
        assert [(c["cwd"], c["argv"]) for c in cmds] == [
            (".", ["docker-compose", *both, "config", "--format", "json"]),
            # a secondary file's profile in both forms of the file: `read` keeps the one `_layer` keeps
            (".", ["docker-compose", "-f", "compose.prod.yaml", "--profile", "prod", "config", "--format", "json"]),
            (".", ["docker-compose", "-f", "compose.yaml", "-f", "compose.prod.yaml", "--profile", "prod", "config",
                   "--format", "json"]),
            (".", ["docker-compose", *both, "--profile", "debug", "config", "--format", "json"]),
            # no primary file beside it: Compose merges it into nothing, it is read as the file it is
            ("tools", ["docker-compose", "-f", "docker-compose.override.yml", "--profile", "lone", "config",
                       "--format", "json"]),
            (".", ["docker-compose", *both, "config", *compose.SERVICE_NAMES]),
            # a file beside the primary: alone, then layered over the primary (`compose._layer`)
            (".", ["docker-compose", "-f", "compose.prod.yaml", "config", "--format", "json"]),
            (".", ["docker-compose", "-f", "compose.yaml", "-f", "compose.prod.yaml", "config", "--format", "json"]),
        ]
        model = {"services": {"web": {"image": "app:1"}, "debug": {"image": "app:debug", "profiles": ["debug"]}}}
        answer = {"returncode": 0, "stdout": json.dumps(model), "stderr": "", "root": "/work"}
        out = compose.read(context, cmds, [answer] * len(cmds))
    assert [(fact["profile"], fact["declared_in"]) for fact in out["facts"]["profiles"]] == [
        ("prod", "compose.prod.yaml"), ("debug", "compose.yaml"), ("lone", "tools/docker-compose.override.yml")]


def test_the_profile_of_an_overlay_is_read_over_its_primary_as_the_overlay_is(tmp_path):
    """`compose.debug.yaml` only changes `web` of `compose.yaml` and adds `debugger` behind a profile: Compose refuses
    it alone (`_layer` reads it after its primary), so its profile is read the same way, and declared in it."""
    manifest = _manifest_of(tmp_path, {
        "compose.yaml": "services:\n  web:\n    build: .\n",
        "compose.debug.yaml": "services:\n  web:\n    environment: {DEBUG: '1'}\n"
                              "  debugger:\n    image: x:1\n    profiles: [debug]\n",
    })
    refused = {"returncode": 1, "stdout": "", "root": "/work",
               "stderr": 'service "web" has neither an image nor a build context specified: invalid compose project'}
    model = {"services": {"web": {"build": {"context": "/work"}, "environment": {"DEBUG": "1"}},
                          "debugger": {"image": "x:1", "profiles": ["debug"]}}}
    with open_snapshot(manifest) as store:
        context = premap.Context(manifest, store)
        cmds = compose.commands(context)
        out = compose.read(context, cmds, [
            refused if c["argv"][1:3] == ["-f", "compose.debug.yaml"] else
            {"returncode": 0, "stdout": "web\n", "stderr": "", "root": "/work"} if "--services" in c["argv"] else
            {"returncode": 0, "stdout": json.dumps(model), "stderr": "", "root": "/work"} for c in cmds])
    assert [(fact["profile"], fact["declared_in"], fact["units"]) for fact in out["facts"]["profiles"]] == [
        ("debug", "compose.debug.yaml", ["debugger", "web"])]
    assert not [gap for gap in out.get("gaps") or () if gap["kind"] == "model_failed"]


def test_profiles_model_commands_cover_skaffold_kustomize_helm_and_quote_profile_names(tmp_path, secretlint_token):
    manifest = _manifest_of(tmp_path, {
        "skaffold.yaml": (
            "apiVersion: skaffold/v4beta11\n"
            "kind: Config\n"
            "profiles:\n"
            "  - name: development\n"
            "  - name: production\n"
            "  - name: \"odd$(id)\"\n"
        ),
        "k8s/components/shared/kustomization.yaml": "apiVersion: kustomize.config.k8s.io/v1alpha1\nkind: Component\n",
        "k8s/overlays/prod/kustomization.yaml": "apiVersion: kustomize.config.k8s.io/v1beta1\nkind: Kustomization\n",
        "charts/app/Chart.yaml": "apiVersion: v2\nname: app\nversion: 0.1.0\n",
        "charts/app/values-native.yaml": "image: app:native\n",
    })
    with open_snapshot(manifest) as store:
        context = premap.Context(manifest, store)
        cmds = profiles.commands(context)
        assert cmds is not None
        assert all(c["tool"] == "profiles" and c["phase"] == "execute" for c in cmds)
        # skaffold's base + 3 profiles + 1 non-Component kustomize overlay + 2 helm (default + values-native)
        assert len(cmds) == 7
        assert [" -p development " in c["argv"][2] for c in cmds[:2]] == [False, True]
        assert " -p " not in cmds[0]["argv"][2] and "skaffold diagnose --yaml-only -f skaffold.yaml 2>" in cmds[0]["argv"][2]
        # Verify shell quoting protects against metacharacter injection in profile names
        odd_cmd = next(c for c in cmds if "odd" in " ".join(c["argv"]))
        assert "'odd$(id)'" in odd_cmd["argv"][2]

        rendered_dev = (
            "apiVersion: apps/v1\nkind: Deployment\nmetadata:\n  name: frontend\n"
            "spec:\n  template:\n    spec:\n      containers:\n        - name: server\n          image: frontend:dev\n"
            "          envFrom:\n            - configMapRef:\n                name: service-api-config\n"
            "---\n"
            "apiVersion: v1\nkind: ConfigMap\nmetadata:\n  name: service-api-config\n"
            "data:\n  TRANSACTIONS_API_ADDR: ledgerwriter:8080\n  DEMO_PASSWORD: secret\n"
        )
        rendered_helm = (
            "apiVersion: apps/v1\nkind: Deployment\nmetadata:\n  name: app\n"
            "spec:\n  template:\n    spec:\n      containers:\n        - name: app\n          image: app:native\n"
            "---\nkind: ConfigMap\nmetadata: {name: settings}\ndata:\n"
            f"  LABEL: '{secretlint_token}'\n"
        )
        results = [
            {"returncode": 0, "stdout": "", "stderr": "", "root": "/work"},  # the base renders nothing
            {"returncode": 0, "stdout": rendered_dev, "stderr": "", "root": "/work"},  # development
            {"returncode": 1, "stdout": "", "stderr": "skaffold failed", "root": "/work"},  # odd$(id)
            {"returncode": 0, "stdout": rendered_dev, "stderr": "", "root": "/work"},  # production
            {"returncode": 0, "stdout": rendered_dev, "stderr": "", "root": "/work"},  # kustomize prod
            {"returncode": 1, "stdout": "", "stderr": "missing values", "root": "/work"},  # helm default
            {"returncode": 0, "stdout": rendered_helm, "stderr": "", "root": "/work"},  # helm values-native
        ]
        out = profiles.read(context, cmds, results)

    got = {(p["tool"], p["profile"]): p for p in out["facts"]["profiles"]}
    assert ("skaffold", "development") in got
    dev = got[("skaffold", "development")]
    assert dev["units"] == ["frontend"]
    assert dev["config"]["configmaps"]["service-api-config"]["TRANSACTIONS_API_ADDR"] == "ledgerwriter:8080"
    assert dev["config"]["configmaps"]["service-api-config"]["DEMO_PASSWORD"] == "secret"
    assert ("kustomize", "prod") in got
    assert ("helm", "app:native") in got
    assert got[("helm", "app:native")]["config"]["images"] == {"app": ["app:native"]}
    assert got[("helm", "app:native")]["config"]["configmaps"]["settings"]["LABEL"] == "*" * len(secretlint_token)
    assert secretlint_token not in json.dumps(out)
    assert len([g for g in out["gaps"] if g["kind"] == "model_failed"]) == 2


def test_manifests_are_read_from_nodes_with_no_value_written_out_that_is_no_scalar_and_aliases_bounded():
    """The YAML is the project's: aliases nested in aliases must not expand on the host, in the reading or in a
    ConfigMap value written out as text."""
    head = "apiVersion: v1\nkind: ConfigMap\nmetadata:\n  name: app\ndata:\n"
    parsed = profiles._parse_k8s_manifests(
        head + "  <<: &base {BASE: one, KEPT: base}\n  KEPT: local\n  NESTED: {a: b}\n  LIST: [1, 2]\n  NONE:\n"
               "  PORT: 8080\n---\nkind: Deployment\nmetadata:\n  name: [web]\n")
    assert parsed == {"units": [], "config": {"configmaps": {"app": {"BASE": "one", "KEPT": "local", "PORT": "8080"}}}}
    def laughs(depth: int) -> str:  # 9 ** (depth + 1) scalars through the aliases
        return "a0: &a0 [lol, lol, lol, lol, lol, lol, lol, lol, lol]\n" + "".join(
            f"a{n}: &a{n} [{', '.join([f'*a{n - 1}'] * 9)}]\n" for n in range(1, depth + 1))

    assert 9**7 > profiles.MAX_YAML_NODES
    assert profiles._parse_k8s_manifests(laughs(6) + head + "  KEY: *a6\n") == {"units": [], "config": {}}
    [within] = profiles._yaml_docs(laughs(2) + head + "  KEY: *a2\n")
    assert within["data"]["KEY"][0][0] == ["lol"] * 9 and within["metadata"] == {"name": "app"}


def test_profiles_rejects_escaping_helm_deps_malformed_k8s_and_invalid_first_skaffold():
    malformed = (
        "kind: Deployment\nmetadata: not-a-dict\nspec: []\n---\n"
        "kind: Deployment\nmetadata:\n  name: web\nspec:\n  template:\n    spec:\n"
        "      containers:\n        - name: app\n          ports:\n            - containerPort: '²'\n"
        "          envFrom:\n            - configMapRef: bad\n"
    )
    assert profiles._parse_k8s_manifests(malformed) == {"units": ["web"], "config": {}}
    assert profiles._local_dependencies(
        "charts/app/Chart.yaml",
        {"charts/app/Chart.yaml"},
        lambda _rel: "dependencies:\n  - name: evil\n    repository: file:///etc\n",
    ) is None
    assert profiles._local_dependencies(
        "charts/app/Chart.yaml",
        {"charts/app/Chart.yaml"},
        lambda _rel: "dependencies:\n  - name: evil\n    repository: file://../../../etc\n",
    ) is None
    skaffold_texts = {
        "a/skaffold-notes.yaml": "note: not skaffold\n",
        "deploy/skaffold.yaml": "apiVersion: skaffold/v4beta6\nkind: Config\n",
    }
    cmds = profiles._skaffold_commands(list(skaffold_texts), skaffold_texts.get)
    assert len(cmds) == 1 and cmds[0]["cwd"] == "deploy"


def test_profiles_files_reader_detects_multi_dir_k8s_configmaps_with_lines_and_unsupported_gaps(tmp_path, secretlint_token):
    manifest = _manifest_of(tmp_path, {
        "kubernetes-manifests/config.yaml": (
            "apiVersion: v1\n"
            "kind: ConfigMap\n"
            "metadata:\n"
            "  name: service-api-config\n"
            "data:\n"
            "  TRANSACTIONS_API_ADDR: \"ledgerwriter:8080\"\n"
            "  BALANCES_API_ADDR: \"balancereader:8080\"\n"
            "  DEMO_PASSWORD: example\n"
            f"  LABEL: '{secretlint_token}'\n"
        ),
        "kubernetes-manifests/frontend.yaml": (
            "apiVersion: apps/v1\nkind: Deployment\nmetadata:\n  name: frontend\n"
            "spec:\n  template:\n    spec:\n      containers:\n        - name: server\n          image: frontend:1\n"
        ),
        "src/ledgermonolith/config.yaml": (
            "apiVersion: v1\n"
            "kind: ConfigMap\n"
            "metadata:\n"
            "  name: service-api-config\n"
            "data:\n"
            "  TRANSACTIONS_API_ADDR: \"ledgermonolith-service:8080\"\n"
            "  BALANCES_API_ADDR: \"ledgermonolith-service:8080\"\n"
        ),
        "iac/main.tf": "variable \"project_id\" {}\n",
        "iac/prod.tfvars": "project_id = \"demo\"\n",
        "src/main/resources/application-prod.yml": "server:\n  port: 8080\n",
    })
    record = premap.write(manifest, sources=(profiles.FILES_READER,))
    by_profile = {p["profile"]: p for p in record.get("profiles", ())}
    assert set(by_profile) == {"kubernetes-manifests", "ledgermonolith"}
    std = by_profile["kubernetes-manifests"]
    mono = by_profile["ledgermonolith"]
    assert std["tool"] == mono["tool"] == "kubernetes"
    assert std["units"] == ["frontend"]
    assert std["config"]["configmaps"]["service-api-config"]["TRANSACTIONS_API_ADDR"] == "ledgerwriter:8080"
    assert std["config"]["config_lines"]["service-api-config.TRANSACTIONS_API_ADDR"] == "kubernetes-manifests/config.yaml:6"
    assert std["config"]["configmaps"]["service-api-config"]["DEMO_PASSWORD"] == "example"
    assert std["config"]["configmaps"]["service-api-config"]["LABEL"] == "*" * len(secretlint_token)
    assert std["config"]["config_lines"]["service-api-config.LABEL"] == "kubernetes-manifests/config.yaml:9"
    assert secretlint_token not in premap.path(manifest).read_text(encoding="utf-8")
    assert mono["config"]["configmaps"]["service-api-config"]["TRANSACTIONS_API_ADDR"] == "ledgermonolith-service:8080"
    assert mono["config"]["config_lines"]["service-api-config.TRANSACTIONS_API_ADDR"] == "src/ledgermonolith/config.yaml:6"

    unsupported = [g for g in record["gaps"] if g["kind"] == "profile_mechanism_not_supported"]
    assert len(unsupported) == 2
    assert any("terraform_tfvars" in g["detail"] for g in unsupported)
    assert any("spring_profiles" in g["detail"] for g in unsupported)


def test_unchecked_overlays_are_withheld_together_without_losing_workloads(tmp_path, monkeypatch):
    head = "apiVersion: v1\nkind: ConfigMap\nmetadata: {name: settings}\ndata:\n"
    manifest = _manifest_of(tmp_path, {
        "dev/settings.yaml": head + "  PASSWORD: private-dev\n---\nkind: Deployment\nmetadata: {name: web}\n",
        "prod/settings.yaml": head + "  PASSWORD: private-prod\n",
    })
    scans = []

    def failed(text, name):
        scans.append(text)
        raise ValueError(text)

    monkeypatch.setattr(secret_mask, "masked", failed)
    record = premap.write(manifest, sources=(profiles.FILES_READER,))
    assert len(scans) == 5 and "private-dev" in scans[0] and "private-prod" in scans[0]  # the overlays together
    assert "private-" not in scans[-1]  # then the source's words, where the pre-map keeps them (`premap._run`)
    assert "private-" not in json.dumps(record)
    assert [item["units"] for item in record["profiles"]] == [["web"], []]
    assert all("configmaps" not in p["config"] and "config_lines" not in p["config"] for p in record["profiles"])
    assert any(gap["detail"] == secret_mask.UNAVAILABLE for gap in record["gaps"])


def test_tfvars_and_the_environment_files_of_any_folder_are_read_as_files_of_the_project(tmp_path):
    from types import SimpleNamespace
    from daodan.core.premap import compose

    manifest = _manifest_of(tmp_path, {
        "main.tf": 'variable "project_id" {}\n',
        "envs/prod.tfvars": 'project_id = "demo"\n',
        "envs/staging.tfvars": 'project_id = "stage"\n',
        "secret_env/.env": "SECRET=1\n",
        "compose.yaml": "services:\n  api:\n    image: alpine\n    env_file:\n      - env/.env\n      - secret_env/.env\n",
        "env/.env.example": "PORT=8000\n",
    })
    record = premap.write(manifest, sources=(profiles.FILES_READER,))
    unsupported = [g for g in record["gaps"] if g["kind"] == "profile_mechanism_not_supported"]
    assert any("terraform_tfvars" in g["detail"] and "envs/prod.tfvars" in g["detail"] for g in unsupported)
    # `profiles.read_files` must not crash when `inventory` is None and `excluded` has entries.
    none_inv = profiles.read_files(SimpleNamespace(inventory=None, store={"excluded": [{"path": "a.tfvars", "why": "generated"}]}))
    assert none_inv is not None and any("terraform_tfvars" in g["detail"] for g in none_inv["gaps"])
    # No file is left out for its name: `secret_env/.env` exists for `compose.env_examples`, `env/.env` does not.
    with open_snapshot(manifest) as store:
        assert [entry for entry in store["excluded"] if entry["why"] == "forbidden"] == []
        cmds, withheld = compose.env_examples(premap.Context(manifest, store))
    assert not withheld and cmds == [{
        "tool": compose.NAME, "argv": ["cp", "env/.env.example", "env/.env"], "cwd": ".", "env": {},
        "phase": "execute", "declared_in": "compose.yaml",
    }]


def test_manifests_give_the_ports_workloads_open_and_the_workloads_each_service_selects():
    parsed = profiles._parse_k8s_manifests(
        "apiVersion: apps/v1\nkind: Deployment\nmetadata:\n  name: frontend\nspec:\n  template:\n"
        "    metadata:\n      labels: {app: frontend, tier: web}\n    spec:\n      containers:\n"
        "        - name: server\n          image: frontend:1\n          ports: [{containerPort: 8080}, {name: x}]\n"
        "---\napiVersion: batch/v1\nkind: CronJob\nmetadata:\n  name: sweep\nspec:\n  jobTemplate:\n    spec:\n"
        "      template:\n        metadata:\n          labels: {app: frontend}\n        spec:\n          containers:\n"
        "            - name: sweep\n              image: sweep:1\n"
        "---\napiVersion: v1\nkind: Service\nmetadata:\n  name: frontend\nspec:\n"
        "  selector: {app: frontend, tier: web}\n  ports: [{name: http, port: 80, targetPort: 8080}]\n"
        "---\napiVersion: v1\nkind: Service\nmetadata:\n  name: nobody\nspec:\n  selector: {app: gone}\n"
        "  ports: [{port: 5432}]\n"
        "---\napiVersion: v1\nkind: Pod\nmetadata:\n  name: lone\n  labels: {app: frontend, tier: web}\nspec:\n"
        "  containers: [{name: app, image: lone:1, ports: [{containerPort: 3000}]}]\n")
    config = parsed["config"]
    assert parsed["units"] == ["frontend", "lone", "sweep"]
    assert config["ports"] == {"frontend": [8080], "lone": [3000]}
    assert config["service_ports"] == {"frontend": [{"port": 80, "target": "8080", "name": "http"}],
                                       "nobody": [{"port": 5432}]}
    assert config["service_targets"] == {"frontend": ["frontend", "lone"]}


def test_skaffold_without_profiles_renders_its_base_and_reads_the_artifacts_diagnose_resolves(tmp_path):
    manifest = _manifest_of(tmp_path, {
        "skaffold.yaml": "apiVersion: skaffold/v4beta11\nkind: Config\nbuild:\n  artifacts:\n"
                         "    - image: skaffold-example\n",
        "Dockerfile": "FROM scratch\n",
    })
    diagnosed = ("apiVersion: skaffold/v4beta11\nkind: Config\nbuild:\n  artifacts:\n"
                 "    - image: skaffold-example\n      context: /work\n      docker:\n        dockerfile: Dockerfile\n"
                 "    - image: api\n      context: /work/src/api/\n      docker: {dockerfile: build/Dockerfile}\n"
                 "    - image: tool\n      context: /work/tools\n      ko: {}\n"
                 "    - image: away\n      context: /elsewhere\n")
    rendered = ("apiVersion: v1\nkind: Pod\nmetadata:\n  name: getting-started\nspec:\n  containers:\n"
                "    - name: app\n      image: skaffold-example\n")
    with open_snapshot(manifest) as store:
        context = premap.Context(manifest, store)
        [cmd] = profiles.commands(context)
        assert " -p " not in cmd["argv"][2]
        out = profiles.read(context, [cmd], [{"returncode": 0, "root": "/work", "stderr": "",
                                              "stdout": rendered + profiles.DIAGNOSED + "\n" + diagnosed}])
    [fact] = out["facts"]["profiles"]
    assert (fact["profile"], fact["tool"], fact["declared_in"]) == ("default", "skaffold", "skaffold.yaml")
    assert fact["config"]["artifacts"] == [
        {"image": "api", "context": "src/api", "dockerfile": "src/api/build/Dockerfile"},
        {"image": "skaffold-example", "context": ".", "dockerfile": "Dockerfile"},
        {"image": "tool", "context": "tools"}]
    assert "skaffold-diagnose" not in json.dumps(fact)


def test_helm_reads_values_folders_and_builds_local_subcharts_offline_in_a_copy(tmp_path):
    manifest = _manifest_of(tmp_path, {
        "charts/hbase/Chart.yaml": "apiVersion: v2\nname: hbase\nversion: 1.0.0\ndependencies:\n"
                                   "  - name: hdfs\n    version: 0.1.0\n    repository: file://../hdfs\n",
        "charts/hbase/values.yaml": "a: 1\n",
        "charts/hbase/values/prod.yaml": "a: 2\n",
        "charts/hbase/environments/stage.yml": "a: 3\n",
        "charts/hbase/templates/values-x.yaml": "kind: ConfigMap\n",
        "charts/hdfs/Chart.yaml": "apiVersion: v2\nname: hdfs\nversion: 0.1.0\n",
        "remote/Chart.yaml": "apiVersion: v2\nname: remote\nversion: 1.0.0\ndependencies:\n"
                             "  - name: redis\n    repository: https://charts.example.com\n"
                             "  - name: local\n    repository: file://./local\n",
    })
    with open_snapshot(manifest) as store:
        context = premap.Context(manifest, store)
        cmds, _ = profiles._helm_commands(sorted(context.inventory.files), context.inventory.text)
    hbase = {c["_profile"]: c["argv"] for c in cmds if c["_declared_in"].startswith("charts/hbase")}
    assert set(hbase) == {"hbase:default", "hbase:prod", "hbase:stage"}
    script = hbase["hbase:prod"][2]
    assert hbase["hbase:prod"][:2] == ["sh", "-c"]
    assert "cp -r charts/hbase /tmp/daodan-helm/charts/hbase" in script
    assert "cp -r charts/hdfs /tmp/daodan-helm/charts/hdfs" in script
    assert "helm dependency build --skip-refresh /tmp/daodan-helm/charts/hbase >&2" in script
    assert script.endswith("helm template daodan /tmp/daodan-helm/charts/hbase -f charts/hbase/values/prod.yaml")
    [remote] = [c["argv"] for c in cmds if c["_declared_in"] == "remote/Chart.yaml"]
    assert remote == ["helm", "template", "daodan", "remote"]
    assert profiles._local_dependencies("charts/hdfs/Chart.yaml", {"charts/hdfs/Chart.yaml"},
                                        lambda rel: "apiVersion: v2\n") is None
    old = {"cni/Chart.yaml": "apiVersion: v1\nname: cni\n",
           "cni/requirements.yaml": "dependencies:\n  - name: partials\n    repository: file://../partials\n"}
    assert profiles._local_dependencies("cni/Chart.yaml", set(old), old.__getitem__) == ["partials"]
