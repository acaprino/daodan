"""Source: the build modules of the module graph (`module_derive.build_graph`, in memory), its units as the pre-map names them.

Units, the workspaces that contain them and the declared edges between units (`depends_on`). A module of
several kinds in one folder (settings and build script, `package.json` beside a workspace file) is one unit per
kind the pre-map knows; a
workspace member without its own manifest is a member, not a unit; an included Gradle build is a unit, not a
member. A unit is named as its build tool names it (`_names`), and has no name where no file gives one.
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
import tomllib

from daodan.core import modules
from daodan.core.build_units import MODEL_MANIFESTS, normalize_pypi_name
from daodan.core.premap import compose

try:
    _yaml_version = metadata.version("PyYAML")
except metadata.PackageNotFoundError:
    _yaml_version = "unavailable"
# DOCUMENTED is the identity without the PyYAML the environment installs: what a document can print and stay the same
DOCUMENTED = f"{modules.SCHEMA}+compose.1.pyyaml.{{}}.unit-resolution.17.image.2.sdk.1"
NAME, VERSION, RANK = "modules.py", DOCUMENTED.format(_yaml_version), "reader"
PACKAGE_ECOSYSTEM = {
    "npm": "npm", "pnpm": "npm", "lerna": "npm", "nx": "npm", "angular": "npm", "deno": "npm",
    "python": "pypi", "cargo": "crates", "go": "go", "maven": "maven", "gradle": "maven", "sbt": "maven",
    "dotnet": "nuget", "composer": "composer", "bundler": "rubygems", "rubygems": "rubygems",
    "pub": "pub", "melos": "pub", "swiftpm": "swiftpm", "mix": "hex", "terraform": "terraform",
}
_FROM = re.compile(r"^\s*FROM\s+(?:--\S+\s+)*([^\s#]+)(?:\s+AS\s+([^\s#]+))?", re.I)


def normalize_image(reference: str) -> str:
    """Repository identity, dropping the tag, digest and optional Docker Hub spelling."""
    name = reference.split("@", 1)[0].lower()
    if ":" in name.rsplit("/", 1)[-1]:
        name = name.rsplit(":", 1)[0]
    host, slash, path = name.partition("/")
    if slash and host in {"docker.io", "index.docker.io", "registry-1.docker.io"}:
        name = path
    return name.removeprefix("library/") if name.count("/") == 1 else name


def declared_image(reference: str) -> str:
    """The image repository when literal; a variable in only its tag/digest leaves the repository known."""
    prefix, variable, remainder = reference.partition("$")
    if not variable:
        return normalize_image(reference)
    leaf = prefix.rsplit("/", 1)[-1]
    if "/" in remainder or (":" not in leaf and "@" not in leaf):
        return ""
    return normalize_image(prefix)


KIND = {"npm-package": "npm-package", "python-package": "python-project", "cargo-crate": "cargo-crate",
        "go-module": "go-module", "maven-module": "maven-module", "maven-aggregator": "maven-module",
        "gradle-project": "gradle-project", "gradle-build": "gradle-project", "dotnet-project": "dotnet-project",
        "cmake-project": "cmake-target", "composer-package": "composer-package", "ruby-gem": "gem",
        "ruby-bundle": "bundler-project", "dart-package": "pub-package", "swift-package": "swift-package",
        "mix-project": "mix-project", "mix-umbrella": "mix-project", "deno-package": "deno-project",
        "nx-project": "nx-project", "sbt-project": "sbt-project", "cabal-package": "cabal-package",
        "dune-project": "dune-project", "zig-package": "zig-package", "julia-package": "julia-package",
        "terraform-root": "terraform-module", "angular-project": "angular-project",
        "msbuild-project": "msbuild-project", "buf-module": "buf-module"}
ROOT_PACKAGE = {"uv-workspace": "python-project", "cargo-workspace": "cargo-crate"}  # a unit only when a file names it
WORKSPACE = {"pnpm-workspace": "pnpm", "lerna-workspace": "lerna", "npm-workspace": "npm", "go-workspace": "go",
             "melos-workspace": "melos", "stack-workspace": "stack", "dotnet-solution": "dotnet",
             "uv-workspace": "uv", "angular-workspace": "angular"}
JS_WORKSPACES = {"npm-workspace", "pnpm-workspace", "lerna-workspace"}
MANIFEST = {"npm-package": ("package.json",), "python-project": ("pyproject.toml", "setup.py", "setup.cfg"),
            "cargo-crate": ("Cargo.toml",), "go-module": ("go.mod",), "maven-module": ("pom.xml",),
            "gradle-project": ("build.gradle.kts", "build.gradle", "settings.gradle.kts", "settings.gradle"),
            "composer-package": ("composer.json",), "pub-package": ("pubspec.yaml",),
            "swift-package": ("Package.swift",), "mix-project": ("mix.exs",), "cmake-target": ("CMakeLists.txt",),
            "bundler-project": ("Gemfile",), "gem": ("Gemfile",), "deno-project": ("deno.json", "deno.jsonc"),
            "nx-project": ("project.json",), "angular-project": ("angular.json",)}


def _manifest(module: dict, kind: str) -> str | None:
    for name in MANIFEST.get(kind, ()):
        for manifest in module["manifests"]:
            if PurePosixPath(manifest).name == name:
                return manifest
    return module["manifests"][0] if module["manifests"] else None


def _root(module: dict) -> str:
    return module["members"][0]["path"]


def _included(module: dict) -> bool:
    return "gradle-build" in module["kind"].split("+")


def _names(build: list[dict], holder: dict) -> dict:
    """A unit's name as its build tool writes it: Maven `groupId:artifactId`, the alias the pom gives; Gradle the
    project path, `:` for the root of a build, the build path for an included build and `buildSrc`; None when
    no file names the unit."""
    names = {}
    for module in build:
        name = module["name"] if module.get("named", True) else None
        if "maven" in module["ecosystems"]:
            name = next((alias for alias in module["aliases"] if ":" in alias), name)
        elif "gradle" in module["ecosystems"]:
            parent = holder.get(module["id"])
            if parent is None:
                name = ":buildSrc" if PurePosixPath(_root(module)).name == "buildSrc" else ":"
            elif _included(module):
                name = ":" + module["name"]
            else:
                inside = _root(module) if _root(parent) == "." else _root(module)[len(_root(parent)) + 1:]
                name = ":" + inside.replace("/", ":")
        names[module["id"]] = name
    return names


def _unit_kinds(module: dict) -> list[str]:
    kinds = module["kind"].split("+")
    found = [KIND[k] for k in kinds if k in KIND]
    if module.get("named", True):
        found += [ROOT_PACKAGE[k] for k in kinds if k in ROOT_PACKAGE]
    if any(k in JS_WORKSPACES for k in kinds) and any(PurePosixPath(m).name == "package.json"
                                                      for m in module["manifests"]):
        found = ["npm-package"] + [k for k in found if k != "npm-package"]
    if "angular-project" in kinds and "angular-workspace" not in kinds:  # a library's package.json is its manifest
        found = [k for k in found if k != "npm-package"]
    return list(dict.fromkeys(found))


def _read(graph: dict):
    build = [m for m in graph["modules"] if m["provenance"] == "build"]
    by_id = {m["id"]: m for m in build}
    edges = [e for e in graph.get("edges") or [] if e["source"] in by_id and e["target"] in by_id]
    names = _names(build, {e["target"]: by_id[e["source"]] for e in edges if e["kind"] == "contains"})
    kinds_of = {m["id"]: _unit_kinds(m) for m in build}
    same_name = Counter((names[i], kind) for i, kinds in kinds_of.items() for kind in kinds)
    same_root = Counter((_root(by_id[i]), kind) for i, kinds in kinds_of.items() for kind in kinds)
    # How another entry refers to a unit: its name, or its root when the name is None or a unit of the same kind
    # has it too (three separate Gradle builds are all ":") and the root tells them apart.
    ref = {i: _root(by_id[i]) if n is None or any(same_name[n, k] > 1 and same_root[_root(by_id[i]), k] == 1
                                                   for k in kinds_of[i]) else n for i, n in names.items()}
    return build, by_id, edges, names, kinds_of, ref


def references(graph: dict) -> dict:
    """Module id -> how an edge or a gap names that unit."""
    return _read(graph)[5]


def facts(graph: dict) -> dict:
    build, by_id, edges, names, kinds_of, ref = _read(graph)
    units, dependencies = [], []
    for module in build:
        found = [{"name": names[module["id"]], "kind": kind, "root": _root(module), "manifest": _manifest(module, kind),
                  "depends_on": sorted({ref[e["target"]] for e in edges if e["kind"] == "declares"
                                        and e["source"] == module["id"]})} for kind in kinds_of[module["id"]]]
        units += found
        if found:  # once per module; the graph knows the names, the file only when the module has one manifest
            declared_in = module["manifests"][0] if len(module["manifests"]) == 1 else None
            dependencies += [{"unit": ref[module["id"]], "name": name,
                              **({"declared_in": declared_in} if declared_in else {})}
                             for name in module.get("external") or []]
    workspaces: dict[str, dict] = {}
    for edge in edges:
        if edge["kind"] != "contains" or _included(by_id[edge["target"]]):  # an included build is not a member
            continue
        parent = by_id[edge["source"]]
        kinds = parent["kind"].split("+")
        tool = next((WORKSPACE[k] for k in WORKSPACE if k in kinds),
                    parent["ecosystems"][0] if parent["ecosystems"] else "")
        entry = workspaces.setdefault(parent["id"], {"tool": tool, "root": _root(parent), "members": []})
        entry["members"].append(_root(by_id[edge["target"]]))
    return {"units": units, "workspace": list(workspaces.values()), "dependencies": dependencies}


def _own(name: str, ecosystem: str | None) -> str:
    return normalize_pypi_name(name) if ecosystem in (None, "pypi") else name.casefold()


def external_packages(graph: dict, packages: list[dict], units=()) -> list[dict]:
    """Discard the signs of the project's own units: a PyPI sign at the pyproject that explicitly resolves it to a local
    workspace member or directory (`graph`), and a sign of any ecosystem at a unit's manifest whose name that unit's
    `depends_on` holds as a unit of the project (`units`: the edges the model sources state, Go's `replace`, Cargo's
    path dependencies, npm's links, the Maven and Gradle reactors; no file is read again). An image is never a unit."""
    names = {_own(u["name"], None) for u in units if u.get("name")}
    edges = {(u["manifest"], _own(d, None)) for u in units if u.get("manifest")
             for d in u.get("depends_on") or () if isinstance(d, str) and _own(d, None) in names}
    edges |= {(u["manifest"], d.casefold()) for u in units if u.get("manifest")
              for d in u.get("depends_on") or () if isinstance(d, str) and _own(d, None) in names}
    if edges:
        packages = [p for p in packages if p["ecosystem"] == "docker" or not isinstance(p.get("name"), str)
                    or ((p.get("declared_in") or "").partition("#")[0], _own(p["name"], p["ecosystem"])) not in edges]
    python = {m["id"]: m for m in graph["modules"] if "python" in m.get("ecosystems", ())}

    local = set()
    for edge in graph["edges"]:
        if edge["kind"] != "declares" or edge["source"] not in python or edge["target"] not in python:
            continue
        source, target = python[edge["source"]], python[edge["target"]]
        target_name = normalize_pypi_name(target["name"])
        external = {normalize_pypi_name(name) for name in source["external"]}
        workspace = {_root(source), *source["registered_by"]} & {_root(target), *target["registered_by"]}
        for dep in source["path_dependencies"]:
            name = normalize_pypi_name(dep["name"])
            if name not in external and (dep["path"] == _root(target) or
                                         (dep.get("workspace") and workspace and name == target_name)):
                local.update((rel, name) for rel in source["manifests"] if PurePosixPath(rel).name == "pyproject.toml")
    if not local:
        return packages
    return [p for p in packages if p["ecosystem"] != "pypi" or
            ((p.get("declared_in") or "").partition("#")[0], normalize_pypi_name(p["name"])) not in local]


def _cargo_requirements(text: str):
    """Cargo metadata normalizes version requirements. Preserve their original spelling at each table."""
    data = tomllib.loads(text)
    for holder in [data, data.get("workspace", {}), *data.get("target", {}).values()]:
        for key in ("dependencies", "dev-dependencies", "build-dependencies"):
            for name, spec in holder.get(key, {}).items():
                if isinstance(spec, str):
                    yield name, spec
                elif isinstance(spec, dict) and "path" not in spec:
                    yield spec.get("package", name), spec.get("version")


def _declared_packages(graph: dict, inventory) -> tuple[list[dict], list[dict], list[dict]]:
    """Declared package and container image signs from manifests, pubspec SDKs, Dockerfiles and Compose files; a
    manifest's package has the `version` its reader read there (`build_units`), none where it gives none."""
    units = [m for m in graph["modules"] if m["provenance"] == "build"]
    lines_cache: dict[str, list[str]] = {}

    def lines_of(rel: str) -> list[str]:
        if rel not in lines_cache:
            try:
                lines_cache[rel] = inventory.text(rel).splitlines()
            except (KeyError, OSError, ValueError):
                lines_cache[rel] = []
        return lines_cache[rel]

    packages: list[dict] = []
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
            # Python signs are resolved per declaring manifest by external_packages after joining all readers.
            dependencies = unit["dependencies"] if ecosystem == "pypi" else unit["external"]
            for name in dependencies:
                needle = name.split(":", 1)[-1] if ecosystem == "maven" and ":" in name else name
                path, line = next(
                    ((p, n) for p in unit["manifests"] for n, text in enumerate(lines_of(p), 1)
                     if re.search(rf"""(^|[\s"'/:>]){re.escape(name)}($|[\s"'=<>~^@:,\[/])""", text)
                     or (needle != name and re.search(rf"""(^|[\s"'/:>]){re.escape(needle)}($|[\s"'=<>~^@:,\[/<])""", text))),
                    (unit["manifests"][0] if unit["manifests"] else None, None),
                )
                add(ecosystem, name, path, line, ((unit.get("versions") or {}).get(path) or {}).get(name))

    configured, gaps = [], []
    for rel in inventory.files:
        base = PurePosixPath(rel).name
        if base == "Cargo.toml":
            try:
                for name, requirement in _cargo_requirements(inventory.text(rel)):
                    if isinstance(name, str):
                        add("crates", name, rel, None, requirement if isinstance(requirement, str) else None)
            except (ValueError, AttributeError, TypeError) as error:
                gaps.append({"kind": "manifest_unreadable", "path": rel, "detail": str(error),
                             "remedy": "Check the Cargo dependency tables and retry the scan."})
        elif base == "Dockerfile" or base.endswith(".Dockerfile"):
            stages: set[str] = set()
            for n, text in enumerate(lines_of(rel), 1):
                if match := _FROM.match(text):
                    raw, alias = match.group(1), match.group(2)
                    if raw.lower() != "scratch" and raw.lower() not in stages:
                        add("docker", declared_image(raw), rel, n)
                    if alias:
                        stages.add(alias.lower())
        elif compose.is_compose_file(base):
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
    parts = []
    with open_snapshot(manifest) as store:
        context = premap.Context(manifest, store)
        for source in (premap.module_graph, premap.requirements, premap.jvm_files, premap.project_files):
            result = source.run(context)
            if result and (result.get("facts") or {}).get("packages"):
                parts.append({"source": premap.label(source), "rank": source.RANK,
                              "facts": {"packages": result["facts"]["packages"]}})
        return external_packages(context.graph, premap.join(parts).get("packages", [])) if parts else []


def missing_units(record: dict, inventory) -> list[dict]:
    """Account for each expected model even when stack selection omitted its source."""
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
    gaps = []
    for path in inventory.files:
        file = PurePosixPath(path)
        family = MODEL_MANIFESTS.get(file.name) or MODEL_MANIFESTS.get(file.suffix.lower())
        if not family:
            continue
        tool = {"angular": "angular-workspace"}.get(family, family)
        if (tool, path) in covered or (file.suffix.lower() not in (".csproj", ".fsproj", ".vbproj", ".sln")
                                      and (tool, file.parent.as_posix()) in covered):
            continue
        source = labels.get(tool, {})
        state = source.get("state", "not selected")
        gaps.append({"kind": "model_unit_missing", "path": path, "source": source.get("source", tool),
                     "cause": source.get("reason") or f"{tool}: {state}",
                     "detail": f"{path}: {tool} supplied no unit or workspace ({state})",
                     "remedy": "Complete the scan with the container enabled and check the build tool diagnostics."})
    return gaps


def run(context) -> dict:
    graph = context.graph
    ref = references(graph)
    gaps = [dict(gap) for gap in graph.get("gaps") or []]
    gaps += [{**gap, "unit": ref[module["id"]]} for module in graph["modules"] if module["provenance"] == "build"
             for gap in module.get("gaps") or []]
    found = facts(graph)
    packages, configured, unread = _declared_packages(graph, context.inventory)
    sdks = sorted({(sdk, rel) for module in graph["modules"] for rel, names in (module.get("sdks") or {}).items()
                   for sdk in names})
    out = {"units": found["units"], "workspace": found["workspace"],
           **({"packages": packages} if packages else {}),
           **({"toolchains": [{"tool": sdk, "declared_in": rel} for sdk, rel in sdks]} if sdks else {}),
           **({"configured_services": configured} if configured else {})}
    return {"facts": out, "gaps": gaps + unread}
