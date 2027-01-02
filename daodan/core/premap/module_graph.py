"""Source: the build modules of the module graph (`module_derive.build_graph`, in memory), its units as the pre-map names them.

Units, the workspaces that contain them and the declared edges between units (`depends_on`). A module of
several kinds in one folder (`package.json` beside a workspace file) is one unit per kind the pre-map knows.
A workspace member without its own manifest is a member. A unit has no name where no file gives one.
Another entry refers to a unit by `references`: its name, or its root when the name cannot tell it apart. The
graph's gaps are kept. The SDK a pub package's dependency comes from (`sdk: flutter`) is a toolchain of its pubspec;
the SDK itself (`flutter: {sdk: flutter}`) is no package (`build_units`). This is the one conversion of the graph: the benchmark's adapter calls `facts`, which
also gives the names of each unit's external dependencies; the pre-map takes only its structure (`run`).
"""
from __future__ import annotations

from collections import Counter
from importlib import metadata
from pathlib import Path, PurePosixPath
import re

from daodan.core.analysis_services import FactContext, FactResult

from daodan.core import ecosystems, modules, python_manifests
from daodan.core.build_units import MODEL_MANIFESTS, _family, normalize_pypi_name
from daodan.core.module_derive import PREMAP_KIND_ECOSYSTEM
from daodan.core.paths import is_template_path
from daodan.core.premap import compose

try:
    _yaml_version = metadata.version("PyYAML")
except metadata.PackageNotFoundError:
    _yaml_version = "unavailable"
# DOCUMENTED is the identity without the PyYAML the environment installs: what a document can print and stay the same
DOCUMENTED = f"{modules.SCHEMA}+compose.1.pyyaml.{{}}.{modules.UNIT_RESOLUTION}.image.4.sdk.1"
NAME, VERSION, RANK = "modules.py", DOCUMENTED.format(_yaml_version), "reader"
CACHE_KEYS = ("package-ecosystems-v2", "python-setup-call-v1", "image-pull-policy-v1", "maven-projects-v2")
PACKAGE_ECOSYSTEM = {name: ecosystems.canonical(name) for name in (
    "npm", "maven", "gradle", "sbt", "python", "cargo", "go", "dotnet", "composer", "bundler", "rubygems",
    "pub", "melos", "swiftpm", "mix", "terraform", "julia",
)}


DOCKER_HUB_HOSTS = {"docker.io", "index.docker.io", "registry-1.docker.io"}
# The digest of an image, an identifier, by distribution/reference's own pattern (`digestPat`, v0.6.0, which BuildKit links).
IMAGE_DIGEST = re.compile(r"[A-Za-z][A-Za-z0-9]*(?:[-_+.][A-Za-z][A-Za-z0-9]*)*:[0-9A-Fa-f]{32,}")


def is_image(reference: str) -> bool:
    """Whether Docker can take `reference`, as far as its variables let it be read: a digest follows its `@`. In
    `user:password@registry/app` a registry does: Docker refuses it, and its text would take the password into the map."""
    name, at, digest = reference.partition("@")
    unknown = digest.startswith("$") and "/" not in digest  # a variable holds the digest, which has no `/`
    literal = digest.rstrip("}")  # the default of a variable can end with it: `${IMAGE:-app@sha256:…}`
    return bool(name) and (not at or unknown or IMAGE_DIGEST.fullmatch(literal) is not None)


def tag_and_digest(version: str) -> tuple[str, str]:
    """The two parts of what follows an image's name, either of which can be empty: `22-alpine@sha256:…`."""
    tag, _, digest = version.rpartition("@")
    return (tag, digest) if IMAGE_DIGEST.fullmatch(digest) else (version, "")


def normalize_image(reference: str) -> str:
    """Repository identity, dropping the tag, digest and optional Docker Hub spelling."""
    # Docker's rule is distribution/reference (`FamiliarName`), Go, which only the container's helper links; the host
    # reader of a fast scan cannot run it. In a full scan Compose and BuildKit resolve the name first; this keeps only
    # the familiar form of a name already resolved.
    name = reference.split("@", 1)[0].lower()
    if ":" in name.rsplit("/", 1)[-1]:
        name = name.rsplit(":", 1)[0]
    host, slash, path = name.partition("/")
    if slash and host in DOCKER_HUB_HOSTS:
        name = path
    return name.removeprefix("library/") if name.count("/") == 1 else name


def declared_image(reference: str) -> str:
    """The image repository when literal; a variable in only its tag/digest leaves the repository known."""
    if not is_image(reference):
        return ""
    prefix, variable, remainder = reference.partition("$")
    if not variable:
        return normalize_image(reference)
    leaf = prefix.rsplit("/", 1)[-1]
    if "/" in remainder or (":" not in leaf and "@" not in leaf):
        return ""
    return normalize_image(prefix)


KIND = {"python-package": "python-project", "composer-package": "composer-package", "ruby-gem": "gem",
        "ruby-bundle": "bundler-project", "dart-package": "pub-package", "swift-package": "swift-package",
        "mix-project": "mix-project", "mix-umbrella": "mix-project", "deno-package": "deno-project",
        "nx-project": "nx-project", "cabal-package": "cabal-package",
        "dune-project": "dune-project", "zig-package": "zig-package", "julia-package": "julia-package",
        "terraform-root": "terraform-module", "msbuild-project": "msbuild-project", "buf-module": "buf-module"}
ROOT_PACKAGE = {"uv-workspace": "python-project", "dart-workspace": "pub-package", "deno-workspace": "deno-project"}
WORKSPACE = {"pnpm-workspace": "pnpm", "dart-workspace": "pub", "melos-workspace": "melos",
             "stack-workspace": "stack", "uv-workspace": "uv", "deno-workspace": "deno"}
MANIFEST = {"python-project": ("pyproject.toml", "setup.py", "setup.cfg"),
            "composer-package": ("composer.json",), "pub-package": ("pubspec.yaml",),
            "swift-package": ("Package.swift",), "mix-project": ("mix.exs",),
            "bundler-project": ("Gemfile",), "gem": (".gemspec",), "deno-project": ("deno.json", "deno.jsonc"),
            "nx-project": ("project.json",)}
# The Compose files it reads, and the manifests `missing_units` expects a unit of: `.sln` there is a suffix, not a name.
_EXPECTED = {**MODEL_MANIFESTS, "project.json": "nx"}
_TECHNOLOGIES = {"go": "golang", "nx": "nxjs", "lerna": None}  # the service registry's id, where it is another
PROJECT_FILES = {"docker-compose": compose.PROJECT_FILES["docker-compose"], **{
    _TECHNOLOGIES.get(tool, tool): [name if PurePosixPath(name).suffix else f"*{name}"
                                    for name, its in _EXPECTED.items() if its == tool] for tool in _EXPECTED.values()}}


def _manifest(module: dict, kind: str) -> str | None:
    for name in MANIFEST.get(kind, ()):
        for manifest in module["manifests"]:
            if name in (PurePosixPath(manifest).name, PurePosixPath(manifest).suffix.lower()):
                return manifest
    return module["manifests"][0] if module["manifests"] else None


def _root(module: dict) -> str:
    return module["members"][0]["path"]


def _unit_kinds(module: dict) -> list[str]:
    kinds = module["kind"].split("+")
    found = [KIND[k] for k in kinds if k in KIND]
    if module.get("named", True):
        found += [ROOT_PACKAGE[k] for k in kinds if k in ROOT_PACKAGE]
    return list(dict.fromkeys(found))


def _read(graph: dict):
    build = [m for m in graph["modules"] if m["provenance"] == "build"]
    by_id = {m["id"]: m for m in build}
    edges = [e for e in graph.get("edges") or [] if e["source"] in by_id and e["target"] in by_id]
    names = {m["id"]: m["name"] if m.get("named", True) else None for m in build}
    kinds_of = {m["id"]: _unit_kinds(m) for m in build}
    same_name = Counter((names[i], kind) for i, kinds in kinds_of.items() for kind in kinds)
    same_root = Counter((_root(by_id[i]), kind) for i, kinds in kinds_of.items() for kind in kinds)
    # How another entry refers to a unit: its name, or its root when the name is None or a unit of the same kind
    # has it too and the root tells them apart.
    ref = {i: _root(by_id[i]) if n is None or any(same_name[n, k] > 1 and same_root[_root(by_id[i]), k] == 1
                                                   for k in kinds_of[i]) else n for i, n in names.items()}
    return build, by_id, edges, names, kinds_of, ref


def references(graph: dict) -> dict:
    """Module id -> how an edge or a gap names that unit."""
    return _read(graph)[5]


def facts(graph: dict) -> dict:
    return _facts(_read(graph), dependencies=True)


def _facts(parsed, *, dependencies=False) -> dict:
    build, by_id, edges, names, kinds_of, ref = parsed
    units, external = [], []
    declared: dict[str, set[str]] = {}
    for edge in edges:
        if edge["kind"] == "declares":
            declared.setdefault(edge["source"], set()).add(ref[edge["target"]])
    for module in build:
        found = [{"name": names[module["id"]], "kind": kind, "root": _root(module), "manifest": _manifest(module, kind),
                  "depends_on": sorted(declared.get(module["id"], ()))} for kind in kinds_of[module["id"]]]
        units += found
        if dependencies and found:  # once per module; the graph knows the names, the file only when the module has one manifest
            declared_in = module["manifests"][0] if len(module["manifests"]) == 1 else None
            external += [{"unit": ref[module["id"]], "name": name,
                              **({"declared_in": declared_in} if declared_in else {})}
                             for name in module.get("external") or []]
    workspaces: dict[str, dict] = {}
    for edge in edges:
        if edge["kind"] != "contains":
            continue
        parent = by_id[edge["source"]]
        kinds = parent["kind"].split("+")
        tool = next((WORKSPACE[k] for k in WORKSPACE if k in kinds),
                    parent["ecosystems"][0] if parent["ecosystems"] else "")
        entry = workspaces.setdefault(parent["id"], {"tool": tool, "root": _root(parent), "members": []})
        entry["members"].append(_root(by_id[edge["target"]]))
    return {"units": units, "workspace": list(workspaces.values()), "dependencies": external}


def _own(name: str, ecosystem: str) -> str:
    return normalize_pypi_name(name) if ecosystem == "pypi" else name.casefold()


def external_packages(graph: dict, packages: list[dict], units=(), poms=None) -> list[dict]:
    """Discard the signs of the project's own units: a PyPI sign at the pyproject that explicitly resolves it to a local
    workspace member or directory (`graph`), and a sign of any ecosystem at a unit's manifest whose name that unit's
    `depends_on` holds as a unit of the project (`units`: the edges the model sources state, Go's `replace`, Cargo's
    path dependencies, npm's links, the Maven and Gradle reactors; no file is read again), and a BOM that is a unit of the
    project: it has no edge, as Maven's effective pom leaves the import out. A sign of a pom that asks for another pom of
    its reactor (`poms`, `jvm_files.projects`), as its parent too, leaves with or without Maven's model, at the version the
    sources have: Maven takes another one from a registry. An image is never a unit."""
    def namespace(unit):
        family = _family(PREMAP_KIND_ECOSYSTEM.get(unit["kind"], ""))
        return PACKAGE_ECOSYSTEM.get(family, family)

    names = {(namespace(u), _own(u["name"], namespace(u))) for u in units if u.get("name")}
    local = set()
    for unit in units:
        if unit.get("manifest"):
            eco = namespace(unit)
            for dep in unit.get("depends_on") or ():
                if isinstance(dep, str) and (eco, key := _own(dep, eco)) in names:
                    local.add((eco, unit["manifest"], key))

    # A conditional source can name both a directory and an external distribution.
    for module in graph["modules"]:
        if "python" not in module.get("ecosystems", ()):
            continue
        external = {normalize_pypi_name(name) for name in module["external"]}
        for dep in module["path_dependencies"]:
            name = normalize_pypi_name(dep["name"])
            for rel in module["manifests"]:
                if dep.get("remote"):
                    local.discard(("pypi", rel, name))
                elif name not in external and PurePosixPath(rel).name == "pyproject.toml":
                    local.add(("pypi", rel, name))

    def external(package):
        if not isinstance(package.get("name"), str) or package["ecosystem"] == "npm" and package.get("package_name"):
            return True
        file = (package.get("declared_in") or "").partition("#")[0]
        eco, name = package["ecosystem"], _own(package["name"], package["ecosystem"])
        if (eco, file, name) in local:
            return False
        if eco == "maven" and PurePosixPath(file).name == "pom.xml" and (built := (poms or {}).get(file, {}).get(name)):
            return bool(package.get("version")) and None not in built and package["version"] not in built
        return package.get("role") != "bom" or (eco, name) not in names

    return [package for package in packages if external(package)]


def _declared_packages(graph: dict, inventory) -> tuple[list[dict], list[dict], list[dict]]:
    """Declared package and container image signs from manifests, pubspec SDKs and Compose files; a
    manifest's package has the `version` its reader read there (`build_units`), none where it gives none."""
    units = [m for m in graph["modules"] if m["provenance"] == "build"]
    packages = list(graph.get("packages", ()))
    seen: set[tuple[str, str, str]] = set()

    def add(ecosystem: str, name: str, path: str, line: int | None, version: str | None = None) -> None:
        if not name or not path:
            return
        declared_in = f"{path}#L{line}" if line else path
        key = (ecosystem, name.casefold(), path)
        if key not in seen:
            seen.add(key)
            packages.append({"ecosystem": ecosystem, "name": name, "declared_in": declared_in,
                             **({"version": version} if version else {})})

    for unit in units:
        ecosystems = sorted({PACKAGE_ECOSYSTEM[e] for e in unit.get("ecosystems", []) if e in PACKAGE_ECOSYSTEM})
        for ecosystem in ecosystems:
            if ecosystem == "pypi":  # Python declarations keep their own markers and groups before the unit merge.
                continue
            dependencies = unit["external"]
            for path, names in unit.get("declarations", {}).items():
                versions = (unit.get("versions") or {}).get(path, {})
                for name in sorted(set(dependencies).intersection(names)):
                    add(ecosystem, name, path, inventory.line_of(path, name), versions.get(name))

    configured, gaps = [], []
    for rel in inventory.files:
        base = PurePosixPath(rel).name
        if not is_template_path(rel) and compose.is_compose_file(base):
            try:
                declared, unread = compose.file_services(rel, inventory.text(rel))
            except (KeyError, OSError, ValueError) as error:
                gaps.append({"kind": "compose_not_read", "path": rel, "detail": str(error)})
                continue
            configured.extend(declared)
            gaps.extend(unread)
            for service in declared:
                image = declared_image(service.get("image", ""))
                if image:
                    add("docker", image, rel, service["image_line"])
    return packages, configured, gaps


def package_facts(manifest: Path) -> list[dict]:
    """Fast reader-only package signs of `manifest` without running any container command."""
    from daodan.core import premap
    from daodan.core.snapshot_store import open_snapshot
    manifest = Path(manifest).resolve()
    sources = (premap.module_graph, premap.python_build, premap.requirements, premap.npm_lock,
               premap.jvm_files, premap.project_files, premap.vcpkg, premap.stack_packages)
    with open_snapshot(manifest) as store:
        return premap.derive(manifest, store, sources=sources).get("packages", [])


FAILED = ("model_failed", "model_partial", "manifest_unreadable")
REMEDIES = {  # what the person does about a manifest no unit holds, by the state of its source
    "ran": "Read the build tool's output for this file: it ran and stated no unit for it.",
    "not_needed": "Check that the file is in the snapshot: the build tool found nothing to run for it.",
    "not_run": "Complete the scan with the container enabled.",
    "not selected": "Check the stack record: the stack step did not name this build tool for the project.",
}


def missing_units(record: dict, inventory, gaps=(), covers=None) -> list[dict]:
    """Account for each expected model even when stack selection omitted its source. A manifest has no gap here where
    its source named a failure at it or its folder, where its source answers for its folder having no unit (`covers`
    `model_unit_missing`, `premap._covered`), or where its source did not run and any source could not read that very
    file (`manifest_unreadable`): that gap stands for the file, and the source's `model_not_run` gives the tool's
    remedy. When the tool ran, its own answer decides."""
    locked = python_manifests.uv_manifests(inventory)
    labels = {s["source"].partition("@")[0]: s for s in record["sources"]}
    covered = set()
    for fact in [*record["units"], *record.get("workspace", ())]:
        for label in fact.get("sources", ()):
            tool = label.partition("@")[0]
            if fact.get("manifest"):
                covered.add((tool, fact["manifest"]))
            if fact.get("tool") == "go":
                covered.add((tool, (PurePosixPath(fact["root"]) / "go.work").as_posix()))
            if tool != "go" and (fact.get("tool") or fact.get("name") or fact.get("manifest")):
                covered.add((tool, fact["root"]))
    named = {(gap["source"].partition("@")[0], gap["path"]) for gap in gaps  # a failure the source named at a file
             if gap.get("kind") in FAILED and gap.get("source") and gap.get("path")}
    unreadable = {gap.get("path") for gap in gaps if gap.get("kind") == "manifest_unreadable"}  # by any source
    missing = []
    for path in inventory.files:
        file = PurePosixPath(path)
        family = MODEL_MANIFESTS.get(file.name) or MODEL_MANIFESTS.get(file.suffix.lower())
        if path in locked:
            family = "uv"
        if file.name == "project.json" and any((p / "nx.json").as_posix() in inventory.headers for p in file.parents):
            family = "nx"
        if not family:
            continue
        tool = {"angular": "angular-workspace"}.get(family, family)
        if (tool, path) in covered or (file.suffix.lower() not in (".csproj", ".fsproj", ".vbproj", ".sln", ".slnx")
                                      and (tool, file.parent.as_posix()) in covered):
            continue
        if (tool, path) in named or (tool, file.parent.as_posix()) in named:
            continue  # the source's own gap names this file already
        source = labels.get(tool, {})
        if source and (covers or {}).get(("model_unit_missing", file.parent.as_posix())) == source["source"]:
            continue  # the tool answered for this folder: no unit belongs there
        state = source.get("state", "not selected")
        if tool == "cmake" and state == "ran":
            continue  # included scripts can configure without defining a project or target
        if state != "ran" and path in unreadable:
            continue  # no build tool answered for the file and a source could not read it: that gap stands for it
        missing.append({"kind": "model_unit_missing", "path": path, "source": source.get("source", tool),
                        "cause": source.get("reason") or f"{tool}: {state}",
                        "detail": f"{path}: {tool} supplied no unit or workspace ({state})",
                        "remedy": REMEDIES.get(state, "Complete the scan with the container enabled and check the "
                                                      "build tool diagnostics.")})
    return missing


def run(context: FactContext) -> FactResult | None:
    graph = context.graph
    parsed = _read(graph)
    *_, ref = parsed
    gaps = [dict(gap) for gap in graph.get("gaps") or []]
    gaps += [{**gap, "unit": ref[module["id"]]} for module in graph["modules"] if module["provenance"] == "build"
             for gap in module.get("gaps") or []]
    found = _facts(parsed)
    packages, configured, unread = _declared_packages(graph, context.inventory)
    sdks = sorted({(sdk, rel) for module in graph["modules"] for rel, names in (module.get("sdks") or {}).items()
                   for sdk in names})
    out = {"units": found["units"], "workspace": found["workspace"],
           **({"packages": packages} if packages else {}),
           **({"toolchains": [{"tool": sdk, "declared_in": rel} for sdk, rel in sdks]} if sdks else {}),
           **({"configured_services": configured} if configured else {})}
    return {"facts": out, "gaps": gaps + unread}
