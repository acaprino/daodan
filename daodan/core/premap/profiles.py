"""Source: deployment and runtime profiles read by their official tools (Skaffold, Kustomize, Helm) and
multi-directory Kubernetes ConfigMap overlays.

Measured on Modal in `benchmarks/project-model/profile-mechanisms.md` and `profile-tools.md`:
- `profiles` (rank `model`): runs pinned static Linux amd64 binaries (`kustomize` 5.8.3, `skaffold` 2.25.0,
  `helm` 4.3.2) inside Daodan's container with no network (`phase: "execute"`) and parses their YAML output into
  `profiles` facts `{profile, declared_in, tool, units, config}`. Every command failure becomes a `model_failed` gap.
- `FILES_READER` (`profiles-files`, rank `reader`): reads tracked Kubernetes `ConfigMap` YAML files as data
  (PyYAML `yaml.compose` with line numbers) to record multi-directory `ConfigMap` overrides (same `metadata.name`,
  differing `data` across distinct non-Kustomize manifest folders) as `tool: "kubernetes"` profile facts, and emits
  explicit `profile_mechanism_not_supported` gaps for profile mechanisms below corpus threshold or outside deployment
  scope (`*.tfvars`, `CMakePresets.json`, Spring `application-*.{yml,yaml,properties}`).

Zero regular expressions (`tests/test_codebase_map_patterns.py`).
"""
from __future__ import annotations

import functools
import posixpath
import shlex
from collections import defaultdict
from collections.abc import Iterable
from pathlib import PurePosixPath
from typing import Any

from daodan.core import build_units
from daodan.core.analysis_services import CommandResult, FactContext, FactResult, NativeCommand, quoted
from daodan.core.paths import inside
from daodan.core.premap.module_graph import is_image

NAME, VERSION, RANK = "profiles", "daodan/premap/v4", "model"  # v4: no image that Docker refuses

# Official static Linux amd64 releases verified in `benchmarks/project-model/profile-tools.md` (`results/profile-tools-probe.json`).
KUSTOMIZE = (
    "https://github.com/kubernetes-sigs/kustomize/releases/download/kustomize/v5.8.3/kustomize_v5.8.3_linux_amd64.tar.gz",
    "cb9e31198d3f63b44848bd0afc4c8efc56e6cfef9c93a4a39a211940e6decd61",
)
SKAFFOLD = (
    "https://github.com/GoogleContainerTools/skaffold/releases/download/v2.25.0/skaffold-linux-amd64",
    "42b9e2e3246c19b78fcc53dd60cc7ded1da8704293886b909a2a02b9bef34d20",
)
HELM = (
    "https://get.helm.sh/helm-v4.3.2-linux-amd64.tar.gz",
    "d1c0278d46beab79582d7e50f5b3dc206944ba8e577cde618513fd07daa53983",
)

KUSTOMIZE_NAMES = frozenset({"kustomization.yaml", "kustomization.yml", "Kustomization"})
# A Kubernetes manifest has no name of its own: `apiVersion` and `kind` tell it.
PROJECT_FILES = {"kubernetes": (*KUSTOMIZE_NAMES, "*.yaml", "*.yml"), "skaffold": ("skaffold*.yaml", "skaffold*.yml"),
                 "helm": ("Chart.yaml", "requirements.yaml", "values-*.yaml", "values-*.yml"),
                 "terraform": ("*.tfvars", "*.tfvars.json"), "cmake": "CMakePresets.json",
                 "spring-boot": ("application-*.yaml", "application-*.yml", "application-*.properties")}
WORKLOAD_KINDS = frozenset({"Deployment", "StatefulSet", "DaemonSet", "Job", "CronJob", "Pod"})
MAX_KUSTOMIZE = 30
MAX_HELM_VALUES = 30


MAX_YAML_NODES = 1_000_000  # what one text may expand to through its aliases and merge keys


def _yaml_docs_checked(text: str) -> tuple[list[dict[str, Any]], str | None]:
    """The mapping documents of `text` as plain data, read from PyYAML's nodes as `premap/compose.py` reads its
    own (the text is the project's): nothing tagged is constructed, a scalar is its text (None for a null), and
    every node is counted each time an alias or a merge key repeats it, returning an error string on parse failure."""
    try:
        import yaml
    except ImportError:
        return [], None
    left = [MAX_YAML_NODES]

    def plain(node):
        left[0] -= 1
        if left[0] < 0:
            raise ValueError("the YAML expands past the bound")
        if isinstance(node, yaml.ScalarNode):
            return None if node.tag == "tag:yaml.org,2002:null" else node.value
        if isinstance(node, yaml.SequenceNode):
            return [plain(item) for item in node.value]
        held, inherited = {}, []
        for key, value in node.value:
            if key.tag == "tag:yaml.org,2002:merge":
                inherited += value.value if isinstance(value, yaml.SequenceNode) else [value]
            elif isinstance(key, yaml.ScalarNode):
                held[key.value] = plain(value)
        for merged in inherited:  # local keys win, then the first mapping of a merge sequence (YAML 1.1)
            if isinstance(merged, yaml.MappingNode):
                for key, value in plain(merged).items():
                    held.setdefault(key, value)
        return held

    try:
        nodes = yaml.compose_all(text, Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader))
        return [plain(node) for node in nodes if isinstance(node, yaml.MappingNode)], None
    except (yaml.YAMLError, RecursionError, ValueError) as error:
        return [], f"{type(error).__name__}: {build_units.parse_error(error)}"[:200]


def _yaml_docs(text: str) -> list[dict[str, Any]]:
    return _yaml_docs_checked(text)[0]


def _text(value) -> str:
    """A scalar's text, '' for a mapping, a sequence or a null: a value that is no scalar is never written out."""
    return value if isinstance(value, str) else ""


def _mapping(value) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _ascii_int(value) -> int | None:
    text = _text(value)
    return int(text) if text.isascii() and text.isdigit() else None


def _template(doc: dict[str, Any]) -> dict[str, Any]:
    """The pod template of a workload; a Pod is its own."""
    if _text(doc.get("kind")) == "Pod":
        return doc
    spec = _mapping(doc.get("spec"))
    return _mapping(spec.get("template")) or _mapping(_mapping(_mapping(spec.get("jobTemplate")).get("spec")).get("template"))


def _items(value) -> list[dict[str, Any]]:
    return [item for item in value if isinstance(item, dict)] if isinstance(value, list) else []


SECRET, CLUSTER = "secret", "cluster"  # why a variable's value is left to the person


def _configmaps(docs: Iterable[dict[str, Any]]) -> dict[str, dict[str, str | None]]:
    """The ConfigMaps of `docs` by name. A key to which two of one name give two values has None."""
    found: dict[str, dict[str, str | None]] = {}
    for doc in docs:
        name = _text(_mapping(doc.get("metadata")).get("name"))
        if _text(doc.get("kind")) != "ConfigMap" or not name:
            continue
        held = found.setdefault(name, {})
        for key, value in _mapping(doc.get("data")).items():
            if isinstance(value, str):
                held[key] = value if held.get(key, value) == value else None
    return found


def _held_keys(docs: Iterable[dict[str, Any]]) -> dict[str, dict[str, set[str]]]:
    """The keys of the ConfigMaps and of the Secrets of `docs`, by kind and name: a volume makes a file of each."""
    found: dict[str, dict[str, set[str]]] = {"ConfigMap": {}, "Secret": {}}
    for doc in docs:
        kind, name = _text(doc.get("kind")), _text(_mapping(doc.get("metadata")).get("name"))
        if kind in found and name:
            found[kind].setdefault(name, set()).update(
                key for part in ("data", "stringData" if kind == "Secret" else "binaryData") for key in _mapping(doc.get(part)))
    return found


def _project_objects(files: list[str], read_text) -> tuple[dict[str, dict[str, str | None]], dict[str, dict[str, set[str]]]]:
    """The ConfigMaps of the project's manifests by name, and the keys of its ConfigMaps and Secrets, for a reference
    its own rendering does not hold."""
    texts = (read_text(rel) for rel in files if PurePosixPath(rel).suffix.lower() in (".yaml", ".yml"))
    docs = [doc for text in texts if "ConfigMap" in text or "Secret" in text for doc in _yaml_docs(text)]
    return _configmaps(docs), _held_keys(docs)


def _container_env(container: dict[str, Any], own: dict[str, dict[str, str | None]], elsewhere, keys) -> dict[str, Any]:
    """`{env, manual, unread}`: the literal values a container gets, the names whose value the person has to write with
    the reason (`SECRET`, `CLUSTER`), and what `envFrom` names that the project does not hold. Kubernetes' order:
    `envFrom` first, the last of two with one name, then `env`. `keys(kind, name)`: `_file_names`."""
    from daodan.core import secret_mask  # its container runner imports this source
    from daodan.core.premap.compose import PLACEHOLDER
    env: dict[str, str | None] = {}
    manual: dict[str, str] = {}
    unread = []

    def data(name: str) -> dict[str, str | None] | None:
        return own[name] if name in own else elsewhere()[0].get(name)

    def give(name: str, value: str | None, why: str = CLUSTER) -> None:
        env.pop(name, None)
        manual.pop(name, None)
        # `$(NAME)` is Kubernetes' own expansion; a tracked .env file's value never leaves the container that reads it
        if value is None or "$(" in value or PLACEHOLDER.search(value):
            manual[name] = why
        elif secret_mask.credential(name, value):
            manual[name] = SECRET
        else:
            env[name] = value

    for source in _items(container.get("envFrom")):
        prefix = _text(source.get("prefix"))
        config, secret = _mapping(source.get("configMapRef")), _mapping(source.get("secretRef"))
        name = _text(config.get("name")) or _text(secret.get("name"))
        held = data(name) if config else None if (names := keys("Secret", name)) is None else dict.fromkeys(names)
        if held is not None:
            for key, value in held.items():
                give(prefix + key, value, CLUSTER if config else SECRET)
        elif name and _text((config or secret).get("optional")) != "true":
            unread.append(name)
    for item in _items(container.get("env")):
        name, source = _text(item.get("name")), _mapping(item.get("valueFrom"))
        if not name:
            continue
        config, secret = _mapping(source.get("configMapKeyRef")), _mapping(source.get("secretKeyRef"))
        if asked := config or secret:
            of, key = _text(asked.get("name")), _text(asked.get("key"))
            held = (data(of) if config else keys("Secret", of)) or {}
            if key not in held and _text(asked.get("optional")) == "true":
                continue
            give(name, held.get(key) if config else None, CLUSTER if config else SECRET)
        else:  # a template's expression reads as a mapping, and is no value
            given = item.get("value")
            give(name, None if source or isinstance(given, (dict, list)) else _text(given))
    return {"env": dict(sorted(env.items())), "manual": dict(sorted(manual.items())), "unread": sorted(set(unread))}


def _opened(container: dict[str, Any]) -> list[tuple[str, int]]:
    """The TCP ports a container declares, each with its name or ''."""
    return [(_text(port.get("name")), number) for port in _items(container.get("ports"))
            if _text(port.get("protocol")) in ("", "TCP") and (number := _ascii_int(port.get("containerPort"))) is not None]


def _file_names(volume: dict[str, Any], keys) -> dict[str, bool] | None:
    """The names of the files a volume takes from a Secret, a ConfigMap or the sources of a projected one, '' for those
    nobody names, each with whether its content is private; None for a volume of another kind. `keys(kind, name)` are the keys of one, None where the project does
    not hold it: an optional one is then left out, as Kubernetes does."""
    projected = _mapping(volume.get("projected"))
    if not projected:
        secret, config = _mapping(volume.get("secret")), _mapping(volume.get("configMap"))
        if not (secret or config):
            return None
        # a volume says `secretName`, a source of a projected one `name`
        held = (keys("Secret", _text(secret.get("secretName")) or _text(secret.get("name"))) if secret
                else keys("ConfigMap", _text(config.get("name"))))
        if held is None and _text((secret or config).get("optional")) == "true":
            return {}
        named = [_text(item.get("path")) for item in _items((secret or config).get("items"))]
        return dict.fromkeys(named or held or [""], bool(secret))
    names: dict[str, bool] = {}
    for source in _items(projected.get("sources")):
        if token := _mapping(source.get("serviceAccountToken")):
            found = {_text(token.get("path")): True}
        elif items := _items(_mapping(source.get("downwardAPI")).get("items")):
            found = {_text(item.get("path")): False for item in items}
        elif (found := _file_names(source, keys)) is None:
            found = {"": True}
        names |= {name: private or names.get(name, False) for name, private in found.items()}
    return names


def _mounted(mount: dict[str, Any], names: dict[str, bool]) -> dict[str, bool]:
    """The paths in the container of the files `names` of a volume, over one of its mounts, each as private as its file.
    A folder whose files nobody names ends with `/`. With `subPath` the mount is one file of the volume, or one folder of
    it; only the cluster expands a `subPathExpr`."""
    at, part = _text(mount.get("mountPath")).strip("/"), _text(mount.get("subPath")).strip("/")
    if not at or not names:
        return {}
    at = posixpath.normpath(f"/{at}")
    if _text(mount.get("subPathExpr")):
        return {f"{at}/": True}
    held = {name: private for name, private in names.items() if not part or name == part or name.startswith(part + "/")}
    paths: dict[str, bool] = {}
    for name, private in (held or {part: any(names.values())}).items():
        path = f"{at}/" if not name else at if name == part else posixpath.normpath(f"{at}/{name[len(part):]}")
        if inside(path, at):
            paths[path] = private or paths.get(path, False)
    return paths


def _containers(held: list[tuple[str, dict[str, Any]]], elsewhere, where: dict[str, str],
                gaps: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Each container of the workloads in `held`, `(declared_in, document)` each, with the ports it answers on, its
    variables and the files mounted from a Secret or a ConfigMap (`workload_containers`; `config_files` are those with
    nothing from a Secret), at `where` (`profile`, `tool`). A Service's `targetPort` is the port that counts; `containerPort` is only informative in Kubernetes, and
    used where no Service selects the workload or its target is another container's."""
    docs = [doc for _, doc in held]
    own, held_keys = _configmaps(docs), _held_keys(docs)

    def keys(kind: str, name: str) -> set[str] | None:
        return held_keys[kind][name] if name in held_keys[kind] else elsewhere()[1][kind].get(name)

    services = [(_text(_mapping(doc.get("metadata")).get("namespace")), spec) for doc in docs
                if _text(doc.get("kind")) == "Service" and (spec := _mapping(doc.get("spec")))
                and _mapping(spec.get("selector"))]
    found = []
    for declared_in, doc in held:
        workload = _text(_mapping(doc.get("metadata")).get("name"))
        namespace = _text(_mapping(doc.get("metadata")).get("namespace"))
        if _text(doc.get("kind")) not in WORKLOAD_KINDS or not workload:
            continue
        template = _template(doc)
        pod, labels = _mapping(template.get("spec")), _mapping(_mapping(template.get("metadata")).get("labels"))
        # one namespace is often written on some objects of an application and left out of the others
        targets = [_text(item.get("port") if item.get("targetPort") is None else item["targetPort"])
                   for space, spec in services if not (space and namespace) or space == namespace
                   if all(labels.get(key) == value for key, value in spec["selector"].items())
                   for item in _items(spec.get("ports")) if _text(item.get("protocol")) in ("", "TCP")]
        mounted = {_text(volume.get("name")): names for volume in _items(pod.get("volumes"))
                   if (names := _file_names(volume, keys)) is not None}
        containers = _items(pod.get("containers"))
        known = {text for container in containers for name, number in _opened(container) for text in (name, str(number))}
        alone = len(containers) == 1
        # a target no container declares: which one answers there is not said
        lost = any(target not in known and not (alone and _ascii_int(target) is not None) for target in targets)
        for container in containers:
            if not is_image(image := _text(container.get("image"))):
                if image:
                    gaps.append({"kind": "model_partial", "path": declared_in,
                                 "detail": f"{declared_in} ({where['tool']} profile {where['profile']}): the image of the "
                                           f"container {_text(container.get('name'))} ({doc['kind']} {workload}) is not "
                                           "a valid reference.",
                                 "remedy": "Write a valid image reference, without a user or a password."})
                continue
            opened = dict(_opened(container))
            declared = {number for _, number in _opened(container)}
            reached = {number for target in targets if (number := opened.get(target) or _ascii_int(target)) is not None
                       and (alone or number in declared)}
            files: dict[str, bool] = {}
            for mount in _items(container.get("volumeMounts")):
                for path, private in _mounted(mount, mounted.get(_text(mount.get("name")), {})).items():
                    files[path] = private or files.get(path, False)
            found.append({**where, "declared_in": declared_in, "kind": doc["kind"], "workload": workload,
                          **({"namespace": namespace} if namespace else {}), "container": _text(container.get("name")),
                          "image": image, "ports": sorted(reached or (() if lost else declared)), "files": sorted(files),
                          "config_files": sorted(path for path, private in files.items() if not private),
                          **_container_env(container, own, elsewhere, keys)})
    return found


def _parse_k8s_manifests(text: str, docs: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    """Extract workloads (`units`), services, images, env refs and ConfigMaps from rendered Kubernetes YAML."""
    units: set[str] = set()
    services: set[str] = set()
    images: dict[str, list[str]] = {}
    env_from: dict[str, list[str]] = {}
    env_keys: dict[str, list[str]] = {}
    configmaps: dict[str, dict[str, str]] = {}
    ports: dict[str, list[int]] = {}
    labels: dict[str, dict] = {}  # a workload's pod labels, which a Service's selector picks
    selectors: dict[str, dict] = {}
    service_ports: dict[str, list[dict[str, Any]]] = {}

    for doc in (_yaml_docs(text) if docs is None else docs):
        kind = _text(doc.get("kind"))
        name = _text(_mapping(doc.get("metadata")).get("name"))
        if not name:
            continue
        if kind in WORKLOAD_KINDS:
            units.add(name)
            template = _template(doc)
            pod_spec = _mapping(template.get("spec"))
            held = _mapping(_mapping(template.get("metadata")).get("labels"))
            labels[name] = held
            containers = [c for c in (pod_spec.get("containers") or ()) if isinstance(c, dict)]
            imgs = [c["image"] for c in containers if is_image(_text(c.get("image")))]
            if imgs:
                images[name] = imgs
            opened = sorted({parsed for c in containers for port in (c.get("ports") or ())
                             if isinstance(port, dict) and (parsed := _ascii_int(port.get("containerPort"))) is not None})
            if opened:
                ports[name] = opened
            refs = sorted({
                _text(_mapping(ef.get("configMapRef")).get("name") or _mapping(ef.get("secretRef")).get("name"))
                for c in containers
                for ef in (c.get("envFrom") or ())
                if isinstance(ef, dict)
            } - {""})
            if refs:
                env_from[name] = refs
            keys = sorted({
                e["name"]
                for c in containers
                for e in (c.get("env") or ())
                if isinstance(e, dict) and _text(e.get("name"))
            })
            if keys:
                env_keys[name] = keys
        elif kind == "Service":
            services.add(name)
            spec = _mapping(doc.get("spec"))
            chosen = spec.get("selector")
            selectors[name] = chosen if isinstance(chosen, dict) and chosen else {}
            listed = [{"port": parsed,
                       **({"target": _text(item.get("targetPort"))} if _text(item.get("targetPort")) else {}),
                       **({"name": _text(item.get("name"))} if _text(item.get("name")) else {})}
                      for item in (spec.get("ports") or ()) if isinstance(item, dict)
                      and (parsed := _ascii_int(item.get("port"))) is not None]
            if listed:
                service_ports[name] = listed
        elif kind == "ConfigMap":
            data = doc.get("data")
            if isinstance(data, dict):
                configmaps[name] = {
                    k: v for k, v in sorted(data.items())
                    if isinstance(v, str)  # a value that is no scalar is none of a ConfigMap's
                }

    # A Service exposes the workloads whose pod labels hold its whole selector (Kubernetes' own rule).
    targets = {svc: sorted(work for work, held in labels.items() if all(held.get(k) == v for k, v in chosen.items()))
               for svc, chosen in selectors.items() if chosen}
    targets = {svc: works for svc, works in targets.items() if works}
    return {
        "units": sorted(units),
        "config": {
            **({"images": dict(sorted(images.items()))} if images else {}),
            **({"services": sorted(services)} if services else {}),
            **({"ports": dict(sorted(ports.items()))} if ports else {}),
            **({"service_ports": dict(sorted(service_ports.items()))} if service_ports else {}),
            **({"service_targets": dict(sorted(targets.items()))} if targets else {}),
            **({"configmaps": dict(sorted(configmaps.items()))} if configmaps else {}),
            **({"env_from": dict(sorted(env_from.items()))} if env_from else {}),
            **({"env_keys": dict(sorted(env_keys.items()))} if env_keys else {}),
        },
    }


DIAGNOSED = "\x1eskaffold-diagnose"  # the line before `skaffold diagnose`'s answer in a Skaffold command's output


def _skaffold_commands(files: list[str], read_text) -> list[dict[str, Any]]:
    """The base configuration (`skaffold render` with no `-p`) and each profile, each rendered offline and then
    described by `skaffold diagnose --yaml-only`, the effective configuration Skaffold resolves (its artifacts with
    their contexts as absolute paths)."""
    skaffold_files = [
        rel for rel in files
        if PurePosixPath(rel).name.lower().startswith("skaffold")
        and PurePosixPath(rel).suffix.lower() in (".yaml", ".yml")
    ]
    if not skaffold_files:
        return []

    root_files: list[str] = []
    valid_files: list[str] = []
    all_profiles: set[str] = set()
    for rel in skaffold_files:
        docs = _yaml_docs(read_text(rel))
        if not any(_text(d.get("apiVersion")).startswith("skaffold/") for d in docs):
            continue
        valid_files.append(rel)
        if "/" not in rel:
            root_files.append(rel)
        for doc in docs:
            for item in doc.get("profiles") or ():
                if isinstance(item, dict) and _text(item.get("name")):
                    all_profiles.add(item["name"])

    if not valid_files:
        return []
    entry_file = "skaffold.yaml" if "skaffold.yaml" in root_files else (
        root_files[0] if root_files else valid_files[0]
    )
    cwd = posixpath.dirname(entry_file) or "."
    fname = posixpath.basename(entry_file)
    base_env = {"SKAFFOLD_UPDATE_CHECK": "false", "SKAFFOLD_COLLECT_METRICS": "false"}
    out: list[dict[str, Any]] = []
    for prof in [None, *sorted(all_profiles)]:
        chosen = f" -p {shlex.quote(prof)}" if prof else ""
        # Checked in `T2.F.2`: `--output=<tmp> >/dev/null && cat <tmp>` strips Skaffold's stdout banner.
        script = (
            "skaffold render --verbosity=error --offline=true --digest-source=none "
            f"-f {shlex.quote(fname)}{chosen} "
            "--output=/tmp/daodan-skaffold.yaml >/dev/null && cat /tmp/daodan-skaffold.yaml; code=$?"
            "; printf '\\036skaffold-diagnose\\n'"  # `DIAGNOSED`: what is built is said even where the rendering fails
            f"; skaffold diagnose --yaml-only -f {shlex.quote(fname)}{chosen} 2>/dev/null; exit $code"
        )
        out.append({
            "tool": NAME,
            "argv": ["sh", "-c", script],
            "cwd": cwd,
            "env": base_env,
            "phase": "execute",
            "_kind": "skaffold",
            "_profile": prof or "default",
            "_declared_in": entry_file,
        })
    return out


def _artifacts(text: str) -> list[dict[str, str]]:
    """The artifacts of `skaffold diagnose --yaml-only`: each image with its context (from the project's root; Skaffold
    writes it absolute, under the container's checkout) and, for a Docker build, its Dockerfile from that root."""
    from daodan.core.container import WORKDIR
    found: dict[str, dict[str, str]] = {}
    for doc in _yaml_docs(text):
        build = doc.get("build")
        for item in (build.get("artifacts") or ()) if isinstance(build, dict) else ():
            if not isinstance(item, dict) or not is_image(_text(item.get("image"))):
                continue
            context = posixpath.normpath(_text(item.get("context")) or WORKDIR)
            if context != WORKDIR and not context.startswith(WORKDIR + "/"):
                continue
            rel = context[len(WORKDIR) + 1:] or "."
            docker, jib = item.get("docker"), item.get("jib")
            dockerfile = (_text(docker.get("dockerfile")) or "Dockerfile") if isinstance(docker, dict) else ""
            target = _text(docker.get("target")) if isinstance(docker, dict) else ""
            # `jib.project`: the module of a build of several, a path for Maven and `:name` for Gradle, which is no path
            project = _text(jib.get("project")) if isinstance(jib, dict) else ""
            module = posixpath.normpath(posixpath.join(rel, project)) if isinstance(jib, dict) and ":" not in project else ""
            found.setdefault(item["image"], {
                "image": item["image"], "context": rel,
                **({"dockerfile": posixpath.normpath(posixpath.join(rel, dockerfile))} if dockerfile else {}),
                **({"target": target} if target else {}), **({"module": module} if module else {})})
    return [found[image] for image in sorted(found)]


def _kustomize_commands(files: list[str], read_text) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    candidates: list[tuple[int, str]] = []
    for rel in files:
        if PurePosixPath(rel).name not in KUSTOMIZE_NAMES:
            continue
        docs = _yaml_docs(read_text(rel))
        if docs and _text(docs[0].get("kind")) == "Component":
            continue
        parts = PurePosixPath(rel).parts
        # Prioritize overlays over base directories so capped repos always keep their profile overlays first.
        priority = 0 if "overlays" in parts else 1
        candidates.append((priority, rel))

    candidates.sort()
    gaps: list[dict[str, Any]] = []
    if len(candidates) > MAX_KUSTOMIZE:
        skipped = len(candidates) - MAX_KUSTOMIZE
        gaps.append({
            "kind": "model_partial",
            "path": ".",
            "detail": f"kustomize: {len(candidates)} kustomizations found; capped at {MAX_KUSTOMIZE} ({skipped} skipped)",
        })
        candidates = candidates[:MAX_KUSTOMIZE]

    out: list[dict[str, Any]] = []
    for _, rel in candidates:
        folder = posixpath.dirname(rel) or "."
        profile_name = PurePosixPath(folder).name if folder != "." else "default"
        out.append({
            "tool": NAME,
            "argv": ["kustomize", "build", folder],
            "cwd": ".",
            "env": {},
            "phase": "execute",
            "_kind": "kustomize",
            "_profile": profile_name,
            "_declared_in": rel,
        })
    return out, gaps


VALUES_FOLDERS = ("values", "env", "environments")  # a chart's folders of values files, beside `values-*.yaml`
HELM_COPY = "/tmp/daodan-helm"  # where a chart with local subcharts is copied to build them (the checkout stays)


def _local_dependencies(chart: str, files: set[str], read_text) -> list[str] | None:
    """The folders of the subcharts a chart takes from the project (`repository: file://`), from the root, as Helm
    reads them: `dependencies` of Chart.yaml and, for an `apiVersion: v1` chart, of its `requirements.yaml`. None
    when it has none or another repository serves one (that one needs the network, the render a gap)."""
    folder = posixpath.dirname(chart) or "."
    wanted = []
    for rel in (chart, posixpath.normpath(posixpath.join(folder, "requirements.yaml"))):
        docs = _yaml_docs(read_text(rel)) if rel in files else []
        listed = docs[0].get("dependencies") if docs else None
        wanted += [item for item in listed or () if isinstance(item, dict)] if isinstance(listed, list) else []
    places = [_text(item.get("repository")) for item in wanted]
    if not wanted or not all(place.startswith("file://") for place in places):
        return None
    resolved = [posixpath.normpath(posixpath.join(folder, place[len("file://"):])) for place in places]
    if any(posixpath.isabs(path) or path == ".." or path.startswith("../") for path in resolved):
        return None
    return resolved


def _helm_template(chart_dir: str, local: list[str] | None, extra: list[str]) -> list[str]:
    """`helm template` of a chart; one with local subcharts is copied with them, their layout kept, to `HELM_COPY`,
    where `helm dependency build --skip-refresh` packs them offline into its `charts/`."""
    if not local:
        return ["helm", "template", "daodan", chart_dir, *extra]
    copies = " && ".join(f"mkdir -p {shlex.quote(posixpath.dirname(posixpath.join(HELM_COPY, path)))}"
                         f" && cp -r {shlex.quote(path)} {shlex.quote(posixpath.join(HELM_COPY, path))}"
                         for path in dict.fromkeys([chart_dir, *local]))
    copied = shlex.quote(posixpath.join(HELM_COPY, chart_dir))
    return ["sh", "-c", f"rm -rf {HELM_COPY} && {copies} && helm dependency build --skip-refresh {copied} >&2"
                        f" && helm template daodan {copied} {shlex.join(extra)}".rstrip()]


def _helm_commands(files: list[str], read_text) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    charts = sorted(rel for rel in files if PurePosixPath(rel).name == "Chart.yaml")
    if not charts:
        return [], []
    known = set(files)
    out: list[dict[str, Any]] = []
    gaps: list[dict[str, Any]] = []
    for chart in charts:
        chart_dir = posixpath.dirname(chart) or "."
        chart_label = PurePosixPath(chart_dir).name if chart_dir != "." else "default"
        local = _local_dependencies(chart, known, read_text)
        out.append({
            "tool": NAME,
            "argv": _helm_template(chart_dir, local, []),
            "cwd": ".",
            "env": {},
            "phase": "execute",
            "_kind": "helm",
            "_profile": f"{chart_label}:default",
            "_declared_in": chart,
        })
        prefix = "" if chart_dir == "." else chart_dir + "/"
        overlays = sorted(
            rel for rel in files
            if rel.startswith(prefix)
            and PurePosixPath(rel).suffix.lower() in (".yaml", ".yml")
            and (("/" not in rel[len(prefix):] and PurePosixPath(rel).name.lower().startswith("values-"))
                 or posixpath.dirname(rel[len(prefix):]) in VALUES_FOLDERS)
        )
        for ov in overlays:
            stem = PurePosixPath(ov).stem
            val_name = stem[len("values-"):] if stem.lower().startswith("values-") else stem
            out.append({
                "tool": NAME,
                "argv": _helm_template(chart_dir, local, ["-f", ov]),
                "cwd": ".",
                "env": {},
                "phase": "execute",
                "_kind": "helm",
                "_profile": f"{chart_label}:{val_name}",
                "_declared_in": ov,
            })
    if len(out) > MAX_HELM_VALUES:
        skipped = len(out) - MAX_HELM_VALUES
        gaps.append({
            "kind": "model_partial",
            "path": ".",
            "detail": f"helm: {len(out)} chart/value combinations found; capped at {MAX_HELM_VALUES} ({skipped} skipped)",
        })
        out = out[:MAX_HELM_VALUES]
    return out, gaps


def commands(context: FactContext) -> list[NativeCommand] | None:
    """Return official offline CLI commands (`skaffold`, `kustomize`, `helm`) to execute in Daodan's container."""
    files = sorted(getattr(getattr(context, "inventory", None), "files", None) or ())
    if not files:
        return None
    read_text = context.inventory.text
    sk_cmds = _skaffold_commands(files, read_text)
    ku_cmds, _ = _kustomize_commands(files, read_text)
    hm_cmds, _ = _helm_commands(files, read_text)
    all_cmds = [*sk_cmds, *ku_cmds, *hm_cmds]
    if not all_cmds:
        return None
    return [{k: v for k, v in cmd.items() if not k.startswith("_")} for cmd in all_cmds]


def read(context: FactContext, described: list[NativeCommand], results: list[CommandResult]) -> FactResult | None:
    """Parse container CLI responses into `profiles` facts and `model_failed`/`model_partial` gaps."""
    files = sorted(getattr(getattr(context, "inventory", None), "files", None) or ())
    read_text = context.inventory.text
    sk_cmds = _skaffold_commands(files, read_text)
    ku_cmds, ku_gaps = _kustomize_commands(files, read_text)
    hm_cmds, hm_gaps = _helm_commands(files, read_text)
    meta = [*sk_cmds, *ku_cmds, *hm_cmds]

    facts: list[dict[str, Any]] = []
    builds: list[dict[str, Any]] = []
    containers: list[dict[str, Any]] = []
    elsewhere = functools.cache(lambda: _project_objects(files, read_text))
    gaps: list[dict[str, Any]] = [*ku_gaps, *hm_gaps]
    for cmd_meta, res in zip(meta, results):
        tool = cmd_meta["_kind"]
        prof = cmd_meta["_profile"]
        declared_in = cmd_meta["_declared_in"]
        rendered, _, described = (res.get("stdout") or "").partition(DIAGNOSED + "\n")
        artifacts = _artifacts(described) if tool == "skaffold" and not res.get("truncated") else []
        builds += [{**item, "declared_in": declared_in} for item in artifacts]
        if res.get("returncode", 1) != 0:
            detail = quoted(res.get("stderr"))[-400:] or f"exit {res.get('returncode')}"
            gaps.append({
                "kind": "model_failed",
                "path": declared_in,
                "detail": f"{declared_in} ({tool} profile {prof}): {detail}",
            })
            continue
        if res.get("truncated"):
            gaps.append({
                "kind": "model_failed",
                "path": declared_in,
                "detail": f"{declared_in} ({tool} profile {prof}): rendered output truncated",
            })
            continue
        docs, yaml_error = _yaml_docs_checked(rendered)
        if yaml_error:
            gaps.append({
                "kind": "model_failed",
                "path": declared_in,
                "detail": f"{declared_in} ({tool} profile {prof}): {yaml_error}",
            })
            continue
        parsed = _parse_k8s_manifests(rendered, docs=docs)
        containers += _containers([(declared_in, doc) for doc in docs], elsewhere, {"profile": prof, "tool": tool}, gaps)
        if artifacts:
            parsed["config"]["artifacts"] = [{key: item[key] for key in ("image", "context", "dockerfile") if key in item}
                                             for item in artifacts]
        if not parsed["units"] and not parsed["config"]:
            continue
        facts.append({
            "profile": prof,
            "declared_in": declared_in,
            "tool": tool,
            "units": parsed["units"],
            "config": parsed["config"],
        })

    return _result(facts, gaps, builds, containers)


MASKED = "<masked>"


def _checked(maps: list[dict[str, dict[str, str]]]) -> list[dict[str, dict[str, str]]] | None:
    """The ConfigMaps with their secrets masked, checked at once. Where a match runs past the end of its value, as an
    address with a password does in JSON, no part can be masked in place: each value is checked alone, and `MASKED` whole
    where that is not enough. None where the check still finds one, as in a key, or fails."""
    from daodan.core import secret_mask  # its container runner imports this source
    checked = secret_mask.tool_result({"configmaps": maps})
    if "configmaps" in checked:
        return checked["configmaps"]
    kept = [{name: {key: secret_mask.tool_result({"value": {key: value}}).get("value", {}).get(key, MASKED)
                    for key, value in data.items()} for name, data in held.items()} for held in maps]
    return secret_mask.tool_result({"configmaps": kept}).get("configmaps")


def _result(facts: list[dict], gaps: list[dict], builds: list[dict] = (), containers: list[dict] = ()) -> dict[str, Any]:
    """Compare the original overlays first, then check all published ConfigMaps for secrets at once."""
    configs = [fact["config"] for fact in facts if fact["config"].get("configmaps")]
    if configs:
        checked = _checked([config["configmaps"] for config in configs])
        if checked is not None:
            for config, maps in zip(configs, checked, strict=True):
                config["configmaps"] = maps
        else:
            from daodan.core import secret_mask
            for config in configs:
                del config["configmaps"]
                config.pop("config_lines", None)
            gaps.append({"kind": "source_unavailable", "detail": secret_mask.UNAVAILABLE})
    found = {"profiles": facts, "image_builds": [one for at, one in enumerate(builds) if one not in builds[:at]],
             "workload_containers": list(containers)}
    return {"facts": {facet: rows for facet, rows in found.items() if rows}, **({"gaps": gaps} if gaps else {})}


def _compose_configmaps_with_lines(text: str) -> list[tuple[str, dict[str, str], dict[str, int]]]:
    """Parse `kind: ConfigMap` YAML documents preserving 1-based line numbers of every `data` key."""
    try:
        import yaml
    except ImportError:
        return []
    loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
    out: list[tuple[str, dict[str, str], dict[str, int]]] = []
    try:
        nodes = list(yaml.compose_all(text, Loader=loader))
    except (yaml.YAMLError, RecursionError, ValueError):
        return []
    for node in nodes:
        if not isinstance(node, yaml.MappingNode):
            continue
        mapping = {k.value: v for k, v in node.value if isinstance(k, yaml.ScalarNode)}
        kind_node = mapping.get("kind")
        if not (isinstance(kind_node, yaml.ScalarNode) and kind_node.value == "ConfigMap"):
            continue
        meta_node = mapping.get("metadata")
        if not isinstance(meta_node, yaml.MappingNode):
            continue
        meta = {k.value: v for k, v in meta_node.value if isinstance(k, yaml.ScalarNode)}
        name_node = meta.get("name")
        if not (isinstance(name_node, yaml.ScalarNode) and name_node.value):
            continue
        data_node = mapping.get("data")
        if not isinstance(data_node, yaml.MappingNode):
            continue
        values: dict[str, str] = {}
        lines: dict[str, int] = {}
        for k_node, v_node in data_node.value:
            if isinstance(k_node, yaml.ScalarNode) and isinstance(v_node, yaml.ScalarNode):
                key = str(k_node.value)
                values[key] = str(v_node.value)
                lines[key] = k_node.start_mark.line + 1
        if values:
            out.append((str(name_node.value), values, lines))
    return out


def _is_kustomize_or_helm_folder(folder: str, kustomize_dirs: set[str], helm_dirs: set[str]) -> bool:
    if folder in kustomize_dirs:
        return True
    parts = PurePosixPath(folder).parts if folder != "." else ()
    if "templates" in parts:
        return True
    return any(inside(folder, hd) for hd in helm_dirs)


def read_files(context) -> dict[str, Any] | None:
    """Reader source (`profiles-files`): multi-directory Kubernetes ConfigMap overlays and unsupported-mechanism gaps."""
    files = sorted(getattr(getattr(context, "inventory", None), "files", None) or ())
    store = getattr(context, "store", None) or {}
    excluded_paths = sorted({
        entry["path"] for entry in (store.get("excluded") or ())
        if isinstance(entry, dict) and isinstance(entry.get("path"), str) and not entry["path"].endswith("/")})
    if not files and not excluded_paths:
        return None
    read_text = getattr(getattr(context, "inventory", None), "text", None)

    kustomize_dirs = {posixpath.dirname(f) or "." for f in files if PurePosixPath(f).name in KUSTOMIZE_NAMES}
    helm_dirs = {posixpath.dirname(f) or "." for f in files if PurePosixPath(f).name == "Chart.yaml"}

    by_cm_name: dict[str, list[dict[str, Any]]] = defaultdict(list)
    dir_workloads: dict[str, set[str]] = defaultdict(set)
    dir_services: dict[str, set[str]] = defaultdict(set)
    dir_images: dict[str, dict[str, list[str]]] = defaultdict(dict)
    dir_docs: dict[str, list[tuple[str, dict[str, Any]]]] = defaultdict(list)

    containers: list[dict[str, Any]] = []
    elsewhere = functools.cache(lambda: _project_objects(files, read_text))

    tfvars: list[str] = [
        rel for rel in excluded_paths
        if PurePosixPath(rel).name.lower().endswith((".tfvars", ".tfvars.json"))
    ]
    cmake_presets: list[str] = []
    spring_files: list[str] = []

    for rel in files:
        name = PurePosixPath(rel).name
        low = name.lower()
        suffix = PurePosixPath(rel).suffix.lower()
        if low.endswith((".tfvars", ".tfvars.json")):
            if rel not in tfvars:
                tfvars.append(rel)
            continue
        if name == "CMakePresets.json":
            cmake_presets.append(rel)
            continue
        if low.startswith("application-") and suffix in (".yml", ".yaml", ".properties"):
            spring_files.append(rel)
            continue
        if suffix not in (".yaml", ".yml") or name in KUSTOMIZE_NAMES or low.startswith("skaffold"):
            continue
        folder = posixpath.dirname(rel) or "."
        if _is_kustomize_or_helm_folder(folder, kustomize_dirs, helm_dirs):
            continue
        text = read_text(rel)
        if "apiVersion:" not in text or "kind:" not in text:
            continue
        docs = _yaml_docs(text)
        parsed = _parse_k8s_manifests(text, docs=docs)
        dir_docs[folder] += [(rel, doc) for doc in docs]
        dir_workloads[folder].update(parsed["units"])
        dir_services[folder].update(parsed["config"].get("services") or ())
        for wname, imgs in (parsed["config"].get("images") or {}).items():
            dir_images[folder][wname] = imgs
        for cm_name, values, lines in _compose_configmaps_with_lines(text):
            by_cm_name[cm_name].append({
                "folder": folder,
                "path": rel,
                "values": values,
                "lines": lines,
            })

    # Emit Kubernetes ConfigMap profile facts wherever the same ConfigMap name carries differing values across dirs.
    profiles_by_dir: dict[str, dict[str, Any]] = {}
    for cm_name, entries in sorted(by_cm_name.items()):
        folders = {e["folder"] for e in entries}
        if len(folders) < 2:
            continue
        signatures = {tuple(sorted(e["values"].items())) for e in entries}
        if len(signatures) < 2:
            continue
        for entry in entries:
            folder = entry["folder"]
            prof_name = PurePosixPath(folder).name if folder != "." else "default"
            slot = profiles_by_dir.setdefault(folder, {
                "profile": prof_name,
                "declared_in": entry["path"],
                "tool": "kubernetes",
                "units": sorted(dir_workloads.get(folder, ())),
                "config": {
                    "configmaps": {},
                    "config_lines": {},
                    **({"services": sorted(dir_services[folder])} if dir_services.get(folder) else {}),
                    **({"images": dict(sorted(dir_images[folder].items()))} if dir_images.get(folder) else {}),
                },
            })
            slot["config"]["configmaps"][cm_name] = entry["values"]
            for k, line in entry["lines"].items():
                slot["config"]["config_lines"][f"{cm_name}.{k}"] = f"{entry['path']}:{line}"

    facts = [profiles_by_dir[folder] for folder in sorted(profiles_by_dir)]
    gaps: list[dict[str, Any]] = []
    for kind_label, found in (
        ("terraform_tfvars", tfvars),
        ("cmake_presets", cmake_presets),
        ("spring_profiles", spring_files),
    ):
        if found:
            gaps.append({
                "kind": "profile_mechanism_not_supported",
                "path": found[0],
                "detail": (
                    f"{kind_label}: {len(found)} file(s) declared ({', '.join(found[:5])}); "
                    "not evaluated as deployment profiles (T2.F.1)"
                ),
            })

    for folder, held in sorted(dir_docs.items()):  # a folder is what `kubectl apply -f` takes at once
        containers += _containers(held, elsewhere, {"profile": PurePosixPath(folder).name or "default", "tool": "kubernetes"},
                                  gaps)
    if not facts and not gaps and not containers:
        return None
    return _result(facts, gaps, containers=containers)


class _FilesReader:
    __name__ = __name__
    NAME = "profiles-files"
    VERSION = VERSION
    RANK = "reader"

    @staticmethod
    def run(context: FactContext) -> FactResult | None:
        return read_files(context)


FILES_READER = _FilesReader()
