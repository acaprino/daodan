"""Build units as the build system declares them: one reader per manifest kind,
read programmatically, no heuristics."""
from __future__ import annotations

import ast
import configparser
import json
import re
import tomllib
import xml.etree.ElementTree as ET
from pathlib import PurePosixPath

from daodan.core.module_inventory import EMPTY_DIRECTORY, _Inventory, _dirname, _join, _line_of, _posix


_YAML_LOADER = None


def _yaml(text: str) -> dict:
    """Parse YAML workspace/package manifests with PyYAML (safe, null -> None, all other scalars kept as strings)."""
    global _YAML_LOADER
    import yaml
    if _YAML_LOADER is None:
        class _Loader(yaml.BaseLoader):
            pass
        _Loader.add_constructor("tag:yaml.org,2002:null", lambda _loader, _node: None)
        for first, resolvers in yaml.SafeLoader.yaml_implicit_resolvers.items():
            for tag, pattern in resolvers:
                if tag == "tag:yaml.org,2002:null":
                    _Loader.add_implicit_resolver(tag, pattern, [first] if first is not None else [None])
        _YAML_LOADER = _Loader
    try:
        loaded = yaml.load(text, Loader=_YAML_LOADER)
    except yaml.YAMLError as error:
        raise ValueError(f"invalid YAML: {error}") from error
    return loaded if isinstance(loaded, dict) else {}


def _names(values) -> list[str]:
    if isinstance(values, dict):
        return sorted(k for k in values if isinstance(k, str))
    if isinstance(values, list):
        found = []
        for item in values:
            if isinstance(item, str):
                match = re.match(r"^\s*([A-Za-z0-9][A-Za-z0-9._@/-]*)", item)
                if match:
                    found.append(match.group(1))
        return sorted(set(found))
    return []


# PEP 508: a name, its extras, the version specifier (bare or in parentheses), then the markers after `;`.
REQUIREMENT = re.compile(r"^\s*([A-Za-z0-9][A-Za-z0-9._-]*)\s*(?:\[[^\]]*\])?\s*\(?\s*([<>=!~][^;()@]*?)\s*\)?\s*(?:;|$)")


def requirement_version(text: str) -> str | None:
    """The version specifier of a PEP 508 requirement as written, None when it has none (a bare name, a URL)."""
    match = REQUIREMENT.match(text)
    return match.group(2) if match else None


def _versions(values) -> dict[str, str]:
    """Each dependency's version requirement as the manifest writes it: a list's PEP 508 specifier; a table's string
    value or its `version` (Poetry, Cargo, pubspec, Composer). One with none (a path, a URL, a workspace) is absent."""
    found: dict[str, str] = {}
    if isinstance(values, dict):
        for name, spec in values.items():
            spec = spec.get("version") if isinstance(spec, dict) else spec
            if isinstance(name, str) and isinstance(spec, str) and spec.strip():
                found[name] = spec.strip()
    elif isinstance(values, list):
        for item in values:
            match = REQUIREMENT.match(item) if isinstance(item, str) else None
            if match:
                found.setdefault(match.group(1), match.group(2))
    return found


def pom_version(value: str | None, properties: dict) -> str | None:
    """A pom's `<version>`: the literal, or the value of the property of the same pom it names (`${jackson.version}`);
    None for one the pom does not define (a parent's, the build's)."""
    text = value or ""
    if text.startswith("${") and text.endswith("}") and "}" not in text[2:-1] and len(text) > 3:
        value = properties.get(text[2:-1])
    return value if value and "$" not in value else None


def msbuild_version(node) -> str | None:
    """A `PackageReference`'s or `PackageVersion`'s `VersionOverride` or `Version`, attribute or child element; None
    for none or one naming an MSBuild property, which only MSBuild's evaluation states."""
    for field in ("VersionOverride", "Version"):
        value = node.get(field) or next((c.text for c in node if c.tag.split("}")[-1] == field and c.text), None)
        if value and value.strip():
            return value.strip() if "$(" not in value else None
    return None


def _table(value) -> dict:
    return value if isinstance(value, dict) else {}


def _family(ecosystem: str) -> str:
    return {"pnpm": "npm", "lerna": "npm", "nx": "npm", "angular": "npm", "rubygems": "bundler",
            "melos": "pub", "stack": "cabal"}.get(ecosystem, ecosystem)


def normalize_pypi_name(name: str) -> str:
    """PEP 503 normalizes distribution identifiers. The standalone readers require only the stdlib."""
    return re.sub(r"[-_.]+", "-", str(name)).casefold()


def _dependency_name(name: str, family: str) -> str:
    return normalize_pypi_name(name) if family == "python" else name


def _unit(rel: str, kind: str, name: str | None = None, **fields) -> dict:
    """One build unit as a manifest declares it; `directory` is the unit root; `versions`, a dependency's version
    requirement as the manifest writes it, for those that have one."""
    record = {"path": rel, "directory": _dirname(rel), "kind": kind, "name": name, "aliases": [],
              "description": None, "dependencies": [], "versions": {}, "path_dependencies": [], "members": [],
              "line": None}
    record.update(fields)
    return record


def _described(record: dict, table) -> None:
    value = table.get("description") if isinstance(table, dict) else None
    if isinstance(value, str) and value.strip():
        record["description"] = value.strip()[:200]


def _package_json(inv, rel, text):
    data = json.loads(text)
    if not isinstance(data, dict):
        raise ValueError("not an object")
    unit = _unit(rel, "npm-package", data.get("name") if isinstance(data.get("name"), str) else None)
    _described(unit, data)
    deps = set()
    for key in ("dependencies", "devDependencies", "peerDependencies", "optionalDependencies"):
        deps.update(_names(data.get(key)))
        for dep, spec in _versions(_table(data.get(key))).items():  # a range or a tag; `proto:`, a URL, a path is none
            if ":" not in spec and "/" not in spec:
                unit["versions"].setdefault(dep, spec)
        for dep, spec in _table(data.get(key)).items():
            if isinstance(spec, str) and spec.startswith(("file:", "link:")):
                unit["path_dependencies"].append({"name": dep, "path": _join(unit["directory"], spec.split(":", 1)[1])})
    unit["dependencies"] = sorted(deps)
    workspaces = data.get("workspaces")
    if isinstance(workspaces, dict):
        workspaces = workspaces.get("packages")
    if isinstance(workspaces, list):
        unit["kind"] = "npm-workspace"
        unit["members"] = [w for w in workspaces if isinstance(w, str)]
    return [unit]


def _pnpm_workspace(inv, rel, text):
    data = _yaml(text)
    raw = data.get("packages")
    packages = [p for p in raw if isinstance(p, str)] if isinstance(raw, list) else []
    return [_unit(rel, "pnpm-workspace", None, members=packages)]


def _lerna(inv, rel, text):
    data = json.loads(text)
    if not isinstance(data, dict):
        return [_unit(rel, "lerna-workspace", None, members=[])]
    packages = data.get("packages", ["packages/*"])  # Lerna defaults to `packages/*` when omitted
    return [_unit(rel, "lerna-workspace", None, members=[p for p in packages if isinstance(p, str)]
                  if isinstance(packages, list) else [])]


def _deno(inv, rel, text):
    data = json.loads(text)
    if not isinstance(data, dict):
        raise ValueError("not an object")
    unit = _unit(rel, "deno-package", data.get("name") if isinstance(data.get("name"), str) else None)
    imports = dict(_table(data.get("imports")))
    import_map = _join(unit["directory"], data["importMap"]) if isinstance(data.get("importMap"), str) else None
    if import_map in inv.headers:
        imports.update(_table(_table(json.loads(inv.text(import_map))).get("imports")))
    unit["dependencies"] = sorted(k for k, v in imports.items() if isinstance(v, str) and not v.startswith((".", "/")))
    for alias, specifier in imports.items():  # `npm:` and `jsr:` specifiers: `scheme:[@scope/]name[@version][/path]`
        match = re.match(r"^(?:npm|jsr):(?:@[^/@]+/)?[^/@]+@([^/]+)", specifier) if isinstance(specifier, str) else None
        if match:
            unit["versions"][alias] = match.group(1)
    workspace = data.get("workspace")
    if isinstance(workspace, dict):
        workspace = workspace.get("members")
    if isinstance(workspace, list):
        unit["kind"] = "deno-workspace"
        unit["members"] = [w for w in workspace if isinstance(w, str)]
    return [unit]


def _nx_project(inv, rel, text):
    data = json.loads(text)
    if not isinstance(data, dict) or not isinstance(data.get("name"), str):
        return []
    deps = data.get("implicitDependencies")
    return [_unit(rel, "nx-project", data["name"], dependencies=_names(deps) if isinstance(deps, list) else [])]


def _angular(inv, rel, text):
    projects = {name: spec.get("root") or "." for name, spec in _table(_table(json.loads(text)).get("projects")).items()
                if isinstance(spec, dict)}
    return [_unit(rel, "angular-workspace", None, members=list(projects.values())),
            *(_unit(rel, "angular-project", name, directory=_join(_dirname(rel), root)) for name, root in projects.items())]


def _pyproject(inv, rel, text):
    data = tomllib.loads(text)
    project = data.get("project") if isinstance(data.get("project"), dict) else {}
    tool = data.get("tool") if isinstance(data.get("tool"), dict) else {}
    poetry = tool.get("poetry") if isinstance(tool.get("poetry"), dict) else {}
    uv = tool.get("uv") if isinstance(tool.get("uv"), dict) else {}
    name = project.get("name") or poetry.get("name")
    unit = _unit(rel, "python-package", name if isinstance(name, str) else None)
    _described(unit, project)
    if unit["description"] is None:
        _described(unit, poetry)
    deps = set()
    for group in [project.get("dependencies"), _table(data.get("build-system")).get("requires"),
                  *_table(project.get("optional-dependencies")).values(), poetry.get("dependencies"),
                  *_table(data.get("dependency-groups")).values(),
                  *_table(_table(tool.get("pdm")).get("dev-dependencies")).values(),
                  *(_table(g).get("dependencies") for g in _table(poetry.get("group")).values()),
                  *(_table(e).get("dependencies") for e in _table(_table(tool.get("hatch")).get("envs")).values())]:
        deps.update(_names(group))
        for dep, version in _versions(group).items():
            unit["versions"].setdefault(dep, version)
    if "python" in _table(poetry.get("dependencies")):
        deps.discard("python")  # Poetry's interpreter, not a package
    unit["dependencies"] = sorted(deps)
    workspace = uv.get("workspace") if isinstance(uv.get("workspace"), dict) else {}
    if isinstance(workspace.get("members"), list):
        unit["kind"] = "uv-workspace"
        unit["members"] = [m for m in workspace["members"] if isinstance(m, str)]
        unit["members"].extend("!" + m for m in workspace.get("exclude", []) if isinstance(m, str))
    declared = {_dependency_name(dep, "python") for dep in deps}
    for dep, spec in (uv.get("sources") or {}).items() if isinstance(uv.get("sources"), dict) else []:
        if _dependency_name(dep, "python") not in declared:
            continue
        for source in spec if isinstance(spec, list) else [spec]:
            if not isinstance(source, dict):
                continue
            if isinstance(source.get("path"), str):
                unit["path_dependencies"].append({"name": dep, "path": _join(unit["directory"], source["path"])})
            elif source.get("workspace") is True:
                unit["path_dependencies"].append({"name": dep, "path": None, "workspace": True})
            elif any(source.get(key) for key in ("index", "git", "url")):
                unit["path_dependencies"].append({"name": dep, "path": None, "remote": True})
    for dep, spec in poetry.get("dependencies", {}).items() if isinstance(poetry.get("dependencies"), dict) else []:
        if isinstance(spec, dict) and isinstance(spec.get("path"), str):
            unit["path_dependencies"].append({"name": dep, "path": _join(unit["directory"], spec["path"])})
    return [unit]


def _setup_cfg(inv, rel, text):
    parser = configparser.ConfigParser(interpolation=None)
    parser.read_string(text)
    name = parser.get("metadata", "name", fallback=None)
    requirements = [parser.get("options", "install_requires", fallback="")]
    if parser.has_section("options.extras_require"):
        requirements += [value for _, value in parser.items("options.extras_require")]
    lines = [line for value in requirements for line in value.splitlines()]
    return [_unit(rel, "python-package", name.strip() if name else None, dependencies=_names(lines),
                  versions=_versions(lines))]


def _setup_py(inv, rel, text):
    """Extract the package name from `setup.py` via Python's AST (never executing project code or matching comments)."""
    name = None
    try:
        tree = ast.parse(text, filename=rel)
    except SyntaxError:
        tree = None
    if tree is not None:
        constants: dict[str, str] = {}
        for node in tree.body:
            if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        constants[target.id] = node.value.value
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            callee = node.func.id if isinstance(node.func, ast.Name) else (
                node.func.attr if isinstance(node.func, ast.Attribute) else None)
            if callee != "setup":
                continue
            for kw in node.keywords:
                if kw.arg == "name":
                    if isinstance(kw.value, ast.Constant) and isinstance(kw.value.value, str) and kw.value.value:
                        name = kw.value.value
                        break
                    if isinstance(kw.value, ast.Name) and kw.value.id in constants:
                        name = constants[kw.value.id]
                        break
            if name is not None:
                break
        if name is None and "name" in constants:
            name = constants["name"]
    return [_unit(rel, "python-package", name)]


def _pom(inv, rel, text):
    root = ET.fromstring(text)
    ns = root.tag.split("}")[0] + "}" if root.tag.startswith("{") else ""

    def child(node, name):
        found = node.find(ns + name)
        return found.text.strip() if found is not None and found.text else None

    artifact = child(root, "artifactId")
    group = child(root, "groupId")
    parent = root.find(ns + "parent")
    if group is None and parent is not None:
        group = child(parent, "groupId")
    unit = _unit(rel, "maven-module", artifact)
    _described(unit, {"description": child(root, "description")})
    if group and artifact:
        unit["aliases"] = [f"{group}:{artifact}"]
    deps = set()
    properties = {node.tag.split("}")[-1]: (node.text or "").strip() for node in root.findall(f"{ns}properties/*")}
    plugins = root.findall(f"{ns}build/{ns}plugins/{ns}plugin")
    used = [node for plugin in plugins for tag in ("dependency", "path") for node in plugin.iter(ns + tag)]
    for dep in [*root.findall(f"{ns}dependencies/{ns}dependency"), *plugins, *used]:
        name = child(dep, "artifactId")
        if name:
            dep_group = child(dep, "groupId") or ("org.apache.maven.plugins" if dep in plugins else None)
            if dep_group in ("${project.groupId}", "${pom.groupId}"):
                dep_group = group
            deps.add(f"{dep_group}:{name}" if dep_group else name)
            version = pom_version(child(dep, "version"), properties)
            if version:
                unit["versions"].setdefault(f"{dep_group}:{name}" if dep_group else name, version)
    unit["dependencies"] = sorted(deps)
    members = [m.text.strip() for m in root.findall(f"{ns}modules/{ns}module") if m.text and m.text.strip()]
    if members:
        unit["kind"] = "maven-aggregator"
        unit["members"] = members
    if root.find(ns + "profiles") is not None:
        unit["gaps"] = [{"kind": "profiles_not_evaluated",
                         "detail": "Only unconditional Maven modules and dependencies are read; profiles are not evaluated"}]
    return [unit]


def _gradle_settings(inv, rel, text):
    name = re.search(r"""rootProject\.name\s*=\s*['"]([^'"]+)['"]""", text)
    unit = _unit(rel, "gradle-build", name.group(1) if name else None)
    members = []
    for block in re.findall(r"\binclude\b\s*\(?([^)\n]+)\)?", text):
        for project in re.findall(r"""['"]:?([^'"]+)['"]""", block):
            members.append(project.replace(":", "/"))
    for build in re.findall(r"""includeBuild\s*\(?\s*['"]([^'"]+)['"]""", text):
        members.append(build)
    unit["members"] = members
    return [unit]


def _gradle_build(inv, rel, text):
    unit = _unit(rel, "gradle-project", None)
    for project in re.findall(r"""project\s*\(\s*(?:path\s*[:=]\s*)?['"]:?([^'"]+)['"]""", text):
        unit["path_dependencies"].append({"name": project, "path": project.replace(":", "/")})
    return [unit]


def _slnx(inv, rel, text):
    projects = [_posix(node.get("Path", "")) for node in ET.fromstring(text).iter("Project")]
    return [_unit(rel, "dotnet-solution", PurePosixPath(rel).stem,
                  members=[_dirname(p) for p in projects if p.lower().endswith((".csproj", ".fsproj", ".vbproj"))])]


def _vcxproj(inv, rel, text):
    """One unit per project file: several share a folder, so the file is the unit's `slot`."""
    unit = _unit(rel, "msbuild-project", PurePosixPath(rel).stem, slot=rel)
    for node in ET.fromstring(text).iter():
        if node.tag.endswith("ProjectReference") and node.get("Include"):
            target = _join(unit["directory"], _posix(node.get("Include")))
            unit["path_dependencies"].append({"name": PurePosixPath(target).stem, "path": _dirname(target), "slot": target})
    return [unit]


def _composer(inv, rel, text):
    data = json.loads(text)
    if not isinstance(data, dict):
        raise ValueError("not an object")
    unit = _unit(rel, "composer-package", data.get("name") if isinstance(data.get("name"), str) else None)
    _described(unit, data)
    unit["dependencies"] = sorted(n for n in {*_names(data.get("require")), *_names(data.get("require-dev"))}
                                  if "/" in n)  # `php`, `ext-json`: the platform, not a package
    unit["versions"] = {**_versions(_table(data.get("require-dev"))), **_versions(_table(data.get("require")))}
    for repo in data.get("repositories", []) if isinstance(data.get("repositories"), list) else []:
        if isinstance(repo, dict) and repo.get("type") == "path" and isinstance(repo.get("url"), str):
            unit["members"].append(repo["url"])
    return [unit]


def _manifest_gap(unit, detail, remedy):
    gap = {"kind": "manifest_partial", "detail": detail, "remedy": remedy}
    if gap not in unit.setdefault("gaps", []):
        unit["gaps"].append(gap)


def _literal(node, said, kind, content):
    """Only direct text. Interpolation and escapes require interpretation by the language."""
    if node is not None and node.type == kind and all(child.type == content for child in node.named_children):
        return "".join(said(child) for child in node.named_children)
    return None


def _ruby(unit, text, *, specification=False):
    from daodan.core.manifest_syntax import tree

    root, said, picked = tree("ruby", text)
    receiver = ""
    methods = {"gem"}
    if specification:
        methods = {"add_dependency", "add_runtime_dependency", "add_development_dependency"}
        blocks = [call.child_by_field_name("block") for call in picked(root, ["call"])
                  if said(call.child_by_field_name("receiver")) in ("Gem::Specification", "::Gem::Specification")
                  and said(call.child_by_field_name("method")) == "new"]
        params = blocks[0].child_by_field_name("parameters") if len(blocks) == 1 and blocks[0] else None
        if not params or not params.named_children or params.named_children[0].type != "identifier":
            _manifest_gap(unit, "RubyGems specification block could not be identified.",
                          "Inspect the gemspec with RubyGems in an isolated environment.")
            return [unit]
        root = blocks[0]
        receiver = said(params.named_children[0])
        for assignment in picked(root, ["assignment"]):
            left = assignment.child_by_field_name("left")
            if (left.type == "call" and said(left.child_by_field_name("receiver")) == receiver
                    and said(left.child_by_field_name("method")) == "name"):
                unit["name"] = _literal(assignment.child_by_field_name("right"), said, "string", "string_content")
        if not unit["name"]:
            _manifest_gap(unit, "No literal RubyGems package name.", "Check the name in the specification block.")

    def literal(node, fact):
        value = _literal(node, said, "string", "string_content")
        if not value:
            _manifest_gap(unit, f"Ruby dependency {fact} is not a literal string.",
                          "Check the dependency declaration in the Gemfile or gemspec.")
        return value

    dependencies = set()
    for call in picked(root, ["call"]):
        if (said(call.child_by_field_name("receiver")) != receiver
                or said(call.child_by_field_name("method")) not in methods):
            continue
        arguments = call.child_by_field_name("arguments")
        args = [c for c in arguments.named_children if c.type != "comment"] if arguments else []
        name = literal(args[0] if args else None, "name")
        if not name:
            continue
        dependencies.add(name)
        requirements = []
        for arg in args[1:]:
            if arg.type == "pair":
                if said(arg.child_by_field_name("key")) in ("path", ":path"):
                    path = literal(arg.child_by_field_name("value"), f"path for {name}")
                    if path:
                        unit["path_dependencies"].append({"name": name, "path": _join(unit["directory"], path)})
            else:
                requirements.append(literal(arg, f"requirement for {name}"))
        if requirements and all(requirements):
            unit["versions"].setdefault(name, ", ".join(requirements))
    unit["dependencies"] = sorted(dependencies)
    return [unit]


def _gemspec(inv, rel, text):
    return _ruby(_unit(rel, "ruby-gem"), text, specification=True)


def _gemfile(inv, rel, text):
    return _ruby(_unit(rel, "ruby-bundle"), text)


def _pubspec(inv, rel, text):
    data = _yaml(text)
    unit = _unit(rel, "dart-package", data.get("name") if isinstance(data.get("name"), str) else None)
    _described(unit, data)
    deps, sdks = set(), set()
    for key in ("dependencies", "dev_dependencies"):
        table = data.get(key)
        if isinstance(table, dict):
            for dep, spec in table.items():
                sdk = spec.get("sdk") if isinstance(spec, dict) else None
                if isinstance(sdk, str):  # pub's SDK source (`sdk: flutter`): the SDK is a toolchain of the package
                    sdks.add(sdk)
                    if sdk == dep:  # the SDK itself, `flutter: {sdk: flutter}`, is no package
                        continue
                deps.add(dep)
                if isinstance(spec, dict) and isinstance(spec.get("path"), str):
                    unit["path_dependencies"].append({"name": dep, "path": _join(unit["directory"], spec["path"])})
    unit["dependencies"] = sorted(deps)
    unit["versions"] = {**_versions(_table(data.get("dev_dependencies"))), **_versions(_table(data.get("dependencies")))}
    if sdks:
        unit["sdks"] = sorted(sdks)
    workspace = data.get("workspace")
    if isinstance(workspace, list):
        unit["kind"] = "dart-workspace"
        unit["members"] = [w for w in workspace if isinstance(w, str)]
    return [unit]


def _melos(inv, rel, text):
    data = _yaml(text)
    raw = data.get("packages")
    packages = [p for p in raw if isinstance(p, str)] if isinstance(raw, list) else []
    return [_unit(rel, "melos-workspace", data.get("name") if isinstance(data.get("name"), str) else None,
                  members=packages)]


def _swift_call(node, said):
    """The callee and its own arguments. A leading dot may qualify the call or its callee."""
    prefix = ""
    if node.type == "prefix_expression" and said(node.child_by_field_name("operation")) == ".":
        prefix, node = ".", node.child_by_field_name("target")
    if node.type not in ("call_expression", "constructor_expression"):
        return "", {}
    callee = prefix + said(node.named_children[0])
    suffix = next((c for c in node.named_children if c.type in ("call_suffix", "constructor_suffix")), None)
    args = next((c for c in suffix.named_children if c.type == "value_arguments"), None) if suffix else None
    return callee, ({said(arg.child_by_field_name("name")): arg for arg in args.named_children
                     if arg.type == "value_argument"} if args else {})


def _package_swift(inv, rel, text):
    from daodan.core.manifest_syntax import tree

    root, said, picked = tree("swift", text)
    unit = _unit(rel, "swift-package")
    remedy = "Inspect the package description with SwiftPM in an isolated environment."

    def string(value):
        return _literal(value, said, "line_string_literal", "line_str_text")

    def value(args, key):
        return args[key].child_by_field_name("value") if key in args else None

    packages = [args for call in picked(root, ["call_expression", "constructor_expression"])
                for name, args in [_swift_call(call, said)] if name in ("Package", "PackageDescription.Package")]
    if len(packages) != 1:
        _manifest_gap(unit, "No unambiguous SwiftPM Package declaration.", remedy)
        return [unit]
    package, = packages
    unit["name"] = string(value(package, "name"))
    if not unit["name"]:
        _manifest_gap(unit, "The SwiftPM package name is not a literal.", remedy)
    dependencies = value(package, "dependencies")
    if dependencies is None:
        return [unit]
    if dependencies.type != "array_literal":
        _manifest_gap(unit, "SwiftPM dependencies are computed outside the package declaration.", remedy)
        return [unit]
    names = set()
    for element in dependencies.children_by_field_name("element"):
        callee, args = _swift_call(element, said)
        if callee not in (".package", "Package.Dependency.package"):
            _manifest_gap(unit, "The SwiftPM dependency is not a package declaration.", remedy)
            continue
        path, url = string(value(args, "path")), string(value(args, "url"))
        if path:
            unit["path_dependencies"].append({"name": PurePosixPath(path).name, "path": _join(unit["directory"], path)})
            continue
        if not url:
            _manifest_gap(unit, "The SwiftPM dependency has no literal URL or local path.", remedy)
            continue
        name = PurePosixPath(url).name.removesuffix(".git")
        names.add(name)
        for label, argument in args.items():
            if label in ("name", "url", "branch", "revision"):
                continue
            requirement = value(args, label)
            if requirement is None:
                continue
            method, bounds = _swift_call(requirement, said)
            if method in (".branch", ".revision"):
                continue
            if ((label in ("from", "exact") and string(requirement))
                    or (requirement.type == "range_expression"
                        and all(string(requirement.child_by_field_name(key)) for key in ("start", "end")))
                    or (method in (".exact", ".upToNextMajor", ".upToNextMinor")
                        and bounds and all(string(value(bounds, key)) for key in bounds))):
                unit["versions"][name] = said(argument)
            else:
                _manifest_gap(unit, f"SwiftPM version requirement for {name} is not a literal.", remedy)
    unit["dependencies"] = sorted(names)
    return [unit]


def _mix(inv, rel, text):
    from daodan.core.manifest_syntax import tree

    root, said, picked = tree("elixir", text)
    unit = _unit(rel, "mix-project")
    remedy = "Check the project configuration and dependency list with Mix in an isolated environment."

    def keyword_values(node):
        return {said(pair.child_by_field_name("key")).strip().removesuffix(":"): pair.child_by_field_name("value")
                for group in node.named_children if group.type == "keywords"
                for pair in group.named_children if pair.type == "pair"}

    def atom(node):
        if node is not None and node.type == "atom":
            return said(node).removeprefix(":")
        return _literal(node, said, "quoted_atom", "quoted_content")

    def function_name(node):
        if node.type == "identifier":
            return said(node)
        if node.type == "call" and not any(c.named_children for c in node.named_children if c.type == "arguments"):
            return said(node.child_by_field_name("target"))
        return None

    # A zero-argument function can return a list via a do block or a do: keyword.
    lists = {}
    for call in picked(root, ["call"]):
        if said(call.child_by_field_name("target")) not in ("def", "defp"):
            continue
        args = next((c for c in call.named_children if c.type == "arguments"), None)
        if not args or not args.named_children:
            continue
        name = function_name(args.named_children[0])
        body = next((c for c in call.named_children if c.type == "do_block"), None)
        result = (next((c for c in reversed(body.named_children) if c.type != "comment"), None)
                  if body else keyword_values(args).get("do"))
        if name:
            lists[name] = result if name not in lists and result is not None and result.type == "list" else None
    if not lists.get("project"):
        _manifest_gap(unit, "Mix project/0 does not return an unambiguous literal list.", remedy)
        return [unit]
    project = keyword_values(lists["project"])
    unit["name"] = atom(project.get("app"))
    if "apps_path" in project:
        unit["kind"] = "mix-umbrella"
        path = _literal(project["apps_path"], said, "string", "quoted_content")
        if path:
            unit["members"] = [path.rstrip("/") + "/*"]
        else:
            _manifest_gap(unit, "The Mix apps_path is not a literal.", remedy)
    if not unit["name"] and ("app" in project or "apps_path" not in project):
        _manifest_gap(unit, "No literal Mix application name.", remedy)

    deps = project.get("deps")
    if deps is None:
        return [unit]
    if deps.type != "list":
        deps = lists.get(function_name(deps))
    if deps is None:
        _manifest_gap(unit, "Mix dependencies are not a literal list.", remedy)
        return [unit]
    names = set()
    for entry in deps.named_children:
        if entry.type == "comment":
            continue
        parts = [c for c in entry.named_children if c.type != "comment"] if entry.type == "tuple" else []
        name = atom(parts[0]) if len(parts) in (2, 3) else None
        if not name:
            _manifest_gap(unit, "Mix dependency is not a tuple with a literal name.", remedy)
            continue
        options = keyword_values(parts[-1] if parts[-1].type == "list" else entry)
        if "path" in options:
            path = _literal(options["path"], said, "string", "quoted_content")
            if path:
                unit["path_dependencies"].append({"name": name, "path": _join(unit["directory"], path)})
            else:
                _manifest_gap(unit, f"The path for Mix dependency {name} is not a literal.", remedy)
        elif said(options.get("in_umbrella")) == "true":
            unit["path_dependencies"].append({"name": name, "path": None})
        elif not ({"git", "github"} & options.keys()):
            names.add(name)
        if parts[1].type not in ("keywords", "list"):
            version = _literal(parts[1], said, "string", "quoted_content")
            if version:
                unit["versions"].setdefault(name, version)
            else:
                _manifest_gap(unit, f"The requirement for Mix dependency {name} is not a literal.", remedy)
    unit["dependencies"] = sorted(names)
    return [unit]


def _cmake(inv, rel, text):
    name = re.search(r"\bproject\s*\(\s*([A-Za-z0-9_.-]+)", text)
    unit = _unit(rel, "cmake-project", name.group(1) if name else None)
    unit["members"] = re.findall(r"\badd_subdirectory\s*\(\s*([^\s)]+)", text)
    return [unit]


def _cabal(inv, rel, text):
    unit = _unit(rel, "cabal-package")
    _manifest_gap(unit, "No Cabal model or .cabal grammar is available for the package name and build dependencies.",
                  "Check name and build-depends in the .cabal file, including the component and conditional sections.")
    return [unit]


def _stack(inv, rel, text):
    data = _yaml(text)
    members = []
    raw = data.get("packages")
    for item in raw if isinstance(raw, list) else ():
        if isinstance(item, str):
            members.append(item)
        elif isinstance(item, dict) and isinstance(item.get("location"), str):
            members.append(item["location"])
    return [_unit(rel, "stack-workspace", None, members=members)]


def _sbt(inv, rel, text):
    units = []
    for val, path in re.findall(r"""lazy\s+val\s+(\w+)\s*=\s*(?:\(\s*)?project(?:\s+in\s+file|\.in\s*\(\s*file)\s*\(\s*"([^"]+)"\s*\)""", text):
        unit = _unit(rel, "sbt-project", val, directory=_join(_dirname(rel), path))
        unit["path_dependencies"] = [{"name": dep, "path": None} for dep in re.findall(
            rf"""lazy\s+val\s+{val}\b(?:(?!lazy\s+val)[\s\S])*?dependsOn\s*\(([^)]*)\)""", text) for dep in re.findall(r"\w+", dep)]
        units.append(unit)
    if not units:
        name = re.search(r"""\bname\s*:=\s*"([^"]+)\"""", text)
        units.append(_unit(rel, "sbt-project", name.group(1) if name else None))
    return units


def _terraform(inv, rel, text):
    """Only direct source attributes of top-level module blocks can register local members."""
    from daodan.core.manifest_syntax import tree

    root, said, picked = tree("terraform", text)
    unit = _unit(rel, "terraform-root")
    body = next((child for child in root.named_children if child.type == "body"), None)

    def literal(node):
        if node is not None and node.type == "string_lit":
            value = next((said(child) for child in node.named_children if child.type == "template_literal"), None)
            if value and "\\" not in value:
                return value
        return None

    for block in picked(root, ["block"]):
        if block.parent != body:
            continue
        header = [c for c in block.named_children if c.type in ("identifier", "string_lit")]
        if said(header[0]) != "module":
            continue
        name = None
        if len(header) == 2:
            name = said(header[1]) if header[1].type == "identifier" else literal(header[1])
        sources = [arg for inner in block.named_children if inner.type == "body"
                   for attr in inner.named_children if attr.type == "attribute" and said(attr.named_children[0]) == "source"
                   for arg in attr.named_children if arg.type == "expression"]
        source = None
        if len(sources) == 1:
            values = [c for c in sources[0].named_children if c.type != "comment"]
            if len(values) == 1 and values[0].type == "literal_value":
                source = literal(values[0].named_children[0])
        if not name or not source:
            _manifest_gap(unit, "Terraform module label or source is missing or not literal.",
                          "Check the module block and its source attribute with Terraform.")
        elif source.startswith(("./", "../")):
            unit["path_dependencies"].append({"name": name, "path": _join(unit["directory"], source)})
            unit["members"].append(source)
    return [unit] if unit["members"] or unit.get("gaps") else []


def _zig(inv, rel, text):
    """ZON's anonymous struct is a Zig InitList, including at the file root."""
    from daodan.core.manifest_syntax import tree

    root, said, picked = tree("zig", text)
    unit = _unit(rel, "zig-package")
    remedy = "Check the package name and local dependency paths in build.zig.zon."

    def name(node):
        if node is None:
            return None
        if node.type == "IDENTIFIER":
            if not node.named_children:
                return said(node)
            node = node.named_children[0]  # Zig's @"quoted-identifier"
        if node.type == "STRINGLITERALSINGLE" and not node.named_children:
            return said(node)[1:-1]
        return None

    # Associate each simple expression with the field that owns it, never a containing object.
    expressions = {}
    for value in picked(root, ["SuffixExpr"]):
        parent = value.parent
        owner = parent.parent
        if (parent.type == "ErrorUnionExpr" and owner.type in ("ContainerField", "FieldInit")
                and parent.named_child_count == 1 and value.named_child_count == 1):
            literal = value.named_children[0]
            if literal.type != "IDENTIFIER" or value.child_by_field_name("field_constant") == literal:
                expressions[owner] = literal

    def fields(node):
        if node is None or node.type != "InitList":
            _manifest_gap(unit, "Expected a Zig object literal in build.zig.zon.", remedy)
            return {}
        return {name(c.child_by_field_name("field_member")): expressions.get(c)
                for c in node.named_children if c.type == "FieldInit"}

    objects = [expressions.get(c) for c in root.named_children if c.type == "ContainerField"]
    package = fields(objects[0] if len(objects) == 1 else None)
    unit["name"] = name(package.get("name"))
    if not unit["name"]:
        _manifest_gap(unit, "No literal Zig package name.", remedy)
    if "dependencies" in package:
        for dep, value in fields(package["dependencies"]).items():
            options = fields(value)
            if "path" in options:
                path = options["path"]
                if dep and path and path.type == "STRINGLITERALSINGLE" and name(path):
                    unit["path_dependencies"].append({"name": dep, "path": _join(unit["directory"], name(path))})
                else:
                    _manifest_gap(unit, "Zig path dependency has no literal name or path.", remedy)
    return [unit]


def _julia(inv, rel, text):
    data = tomllib.loads(text)
    unit = _unit(rel, "julia-package", data.get("name") if isinstance(data.get("name"), str) else None)
    unit["dependencies"] = _names(data.get("deps"))
    return [unit]


def _dune(inv, rel, text):
    unit = _unit(rel, "dune-project")
    _manifest_gap(unit, "No Dune model or dune-project grammar is available for the project name.",
                  "Check the top-level name stanza in dune-project.")
    return [unit]


def _buf(inv, rel, text):
    data = _yaml(text)
    modules = [m for m in data.get("modules") or [] if isinstance(m, dict) and isinstance(m.get("path"), str)]
    return [_unit(rel, "buf-module", m.get("name") if isinstance(m.get("name"), str) else None,
                  directory=_join(_dirname(rel), m["path"]), dependencies=_names(data.get("deps")))
            for m in modules or [{"path": ".", "name": data.get("name")}]]


def _daodan_plugin(inv, rel, text):
    data = tomllib.loads(text)
    if data.get("schema") != "daodan/v1":
        return []
    unit = _unit(rel, "daodan-plugin", data.get("name") if isinstance(data.get("name"), str) else None)
    _described(unit, data)
    dependencies = data.get("dependencies") if isinstance(data.get("dependencies"), dict) else {}
    unit["dependencies"] = sorted(set(_names(dependencies.get("required"))) | set(_names(dependencies.get("optional"))))
    return [unit]


READERS: dict[str, tuple[str, object]] = {
    "package.json": ("npm", _package_json), "pnpm-workspace.yaml": ("pnpm", _pnpm_workspace),
    "lerna.json": ("lerna", _lerna), "deno.json": ("deno", _deno), "deno.jsonc": ("deno", _deno),
    "project.json": ("nx", _nx_project), "angular.json": ("angular", _angular), "pyproject.toml": ("python", _pyproject),
    "setup.cfg": ("python", _setup_cfg), "setup.py": ("python", _setup_py),
    "pom.xml": ("maven", _pom),
    "settings.gradle": ("gradle", _gradle_settings), "settings.gradle.kts": ("gradle", _gradle_settings),
    "build.gradle": ("gradle", _gradle_build), "build.gradle.kts": ("gradle", _gradle_build),
    "composer.json": ("composer", _composer), "Gemfile": ("bundler", _gemfile),
    "pubspec.yaml": ("pub", _pubspec), "melos.yaml": ("melos", _melos), "Package.swift": ("swiftpm", _package_swift),
    "mix.exs": ("mix", _mix), "CMakeLists.txt": ("cmake", _cmake), "stack.yaml": ("stack", _stack),
    "build.sbt": ("sbt", _sbt), "build.zig.zon": ("zig", _zig),
    "Project.toml": ("julia", _julia),
    "dune-project": ("dune", _dune), "buf.yaml": ("buf", _buf), "plugin.toml": ("daodan", _daodan_plugin),
}


SUFFIX_READERS = {".slnx": ("dotnet", _slnx),
                  ".vcxproj": ("msbuild", _vcxproj), ".vcproj": ("msbuild", _vcxproj),
                  ".gemspec": ("rubygems", _gemspec), ".cabal": ("cabal", _cabal), ".tf": ("terraform", _terraform)}


# A filename only schedules the model or explains a missing fact. It never names a unit.
MODEL_MANIFESTS = {"deps.edn": "clojure",
                   "go.work": "go", "go.mod": "go",
                   "Cargo.toml": "cargo",
                   ".sln": "dotnet", ".csproj": "dotnet", ".fsproj": "dotnet", ".vbproj": "dotnet"}
ECOSYSTEMS = sorted({eco for eco, _ in [*READERS.values(), *SUFFIX_READERS.values()]} | set(MODEL_MANIFESTS.values()))


def _read_units(inventory: _Inventory) -> tuple[list[dict], list[dict]]:
    units, gaps = [], []
    for rel in inventory.files:
        name = PurePosixPath(rel).name
        reader = READERS.get(name) or SUFFIX_READERS.get(PurePosixPath(rel).suffix.lower())
        if reader is None:
            continue
        ecosystem, read = reader
        text = inventory.text(rel)
        try:
            found = read(inventory, rel, text)
        except (ValueError, TypeError, KeyError, configparser.Error, tomllib.TOMLDecodeError, ET.ParseError) as error:
            gaps.append({"kind": "manifest_unreadable", "path": rel, "cause": type(error).__name__,
                         "detail": f"{type(error).__name__}: {error}",
                         "remedy": "Check the manifest syntax and parser availability, then scan again."})
            continue
        for unit in found:
            gaps.extend({"path": rel, **gap} for gap in unit.pop("gaps", []))
            absence = None if unit["directory"] in inventory.directories else inventory.absence(unit["directory"])
            if absence not in (None, EMPTY_DIRECTORY):  # a folder of files the snapshot does not inventory is still the unit's
                gaps.append({"kind": "directory_missing", "path": rel,
                             "detail": f"{unit['name'] or unit['kind']} at {unit['directory']}: {absence}"})
                continue
            unit["ecosystem"] = ecosystem
            unit["line"] = _line_of(text, unit["name"]) if unit["name"] else None
            units.append(unit)
    return units, gaps
