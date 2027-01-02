"""Build units as the build system declares them: one reader per manifest kind,
read programmatically, no heuristics."""
from __future__ import annotations

import configparser
import json
import re
import tomllib
import xml.etree.ElementTree as ET
from pathlib import PurePosixPath
from urllib.parse import urlsplit

from packaging.utils import canonicalize_name

from daodan.core import python_manifests
from daodan.core.python_manifests import table as _table
from daodan.core.module_inventory import EMPTY_DIRECTORY, _Inventory, _dirname, _join, _posix


_YAML_LOADER = None


def parse_error(error: BaseException) -> str:
    """`error`'s message without the manifest lines a parser quotes in it, which can hold a credential: PyYAML repeats
    the lines around its mark (`Mark.get_snippet`) and configparser's `ParsingError` each line it cannot read, so both
    are said by their line number; any other message is kept."""
    if isinstance(error, configparser.ParsingError):  # also its MissingSectionHeaderError, which has `lineno` only
        lines = [number for number, _line in getattr(error, "errors", ())] or [getattr(error, "lineno", None)]
        return f"invalid INI on line {', '.join(map(str, lines))}"
    if hasattr(error, "problem_mark"):  # PyYAML's MarkedYAMLError
        mark = error.problem_mark or getattr(error, "context_mark", None)
        return f"invalid YAML on line {mark.line + 1}" if mark else "invalid YAML"
    return str(error)


def _yaml_loader():
    """Safe manifest loader. Keep every non-null scalar as text, using libyaml when available."""
    global _YAML_LOADER
    import yaml
    if _YAML_LOADER is None:
        class _Loader(getattr(yaml, "CBaseLoader", yaml.BaseLoader)):
            pass
        _Loader.add_constructor("tag:yaml.org,2002:null", lambda _loader, _node: None)
        for first, resolvers in yaml.SafeLoader.yaml_implicit_resolvers.items():
            for tag, pattern in resolvers:
                if tag == "tag:yaml.org,2002:null":
                    _Loader.add_implicit_resolver(tag, pattern, [first] if first is not None else [None])
        _YAML_LOADER = _Loader
    return _YAML_LOADER


def _yaml(text: str) -> dict:
    import yaml
    try:
        loaded = yaml.load(text, Loader=_yaml_loader())
    except yaml.YAMLError as error:
        raise ValueError(parse_error(error)) from None
    return loaded if isinstance(loaded, dict) else {}


def _names(values) -> list[str]:
    if isinstance(values, dict):
        return sorted(k for k in values if isinstance(k, str))
    if isinstance(values, list):
        return sorted({item for item in values if isinstance(item, str) and item})
    return []


def _versions(values) -> dict[str, str]:
    """The version strings in a table, directly or under each entry's version key."""
    found: dict[str, str] = {}
    for name, spec in _table(values).items():
        spec = spec.get("version") if isinstance(spec, dict) else spec
        if isinstance(name, str) and isinstance(spec, str) and spec.strip():
            found[name] = spec.strip()
    return found


# An expression inside a value: plain text, once the XML is read. Maven's interpolator (plexus-interpolation) is a Java library.
_POM_EXPRESSION = re.compile(r"\$\{([^{}]+)\}")
TEXT_LIMIT = 1024  # the characters of a pom's text that a value, a row or a gap holds, as in Mercury's reader (`maven.ts`)


def pom_value(value: str | None, properties: dict) -> str | None:
    """A text of a pom with the value of each property it names in its place, which can name others, as Maven
    interpolates it; None for one that names a property the pom does not define (a parent's, the build's) or is longer than
    `TEXT_LIMIT`. Properties that name each other end there or at the last pass."""
    def held(name) -> str:
        found = properties.get(name[1], name[0])
        return found if len(found) <= TEXT_LIMIT else name[0]

    text = value or ""
    for _ in range(16):
        if "$" not in text or len(text) > TEXT_LIMIT:
            break
        text = _POM_EXPRESSION.sub(held, text)
    return text if text and "$" not in text and len(text) <= TEXT_LIMIT else None


def msbuild_version(node) -> str | None:
    """A `PackageReference`'s or `PackageVersion`'s `VersionOverride` or `Version` as the file writes it: one naming an
    MSBuild property (`$(`) has the value that only MSBuild's evaluation states. MSBuild reads the attribute, then the child
    elements, and the last one holds. None for none, or where an element's own condition chooses it."""
    for field in ("VersionOverride", "Version"):
        children = [child for child in node if child.tag.split("}")[-1] == field]
        if any(child.get("Condition") for child in children):
            return None
        value = children[-1].text if children else node.get(field)
        if value and value.strip():
            return value.strip()
    return None


def _family(ecosystem: str) -> str:
    return {"pnpm": "npm", "yarn": "npm", "bun": "npm", "lerna": "npm", "nx": "npm", "angular": "npm", "rubygems": "bundler",
            "melos": "pub", "stack": "cabal", "msbuild": "dotnet"}.get(ecosystem, ecosystem)


def normalize_pypi_name(name: str) -> str:
    """Use the same distribution identifiers as pip."""
    return canonicalize_name(str(name))


def _dependency_name(name: str, family: str) -> str:
    return normalize_pypi_name(name) if family == "python" else name


def _unit(rel: str, kind: str, name: str | None = None, **fields) -> dict:
    """One build unit as a manifest declares it; `directory` is the unit root; `versions`, a dependency's version
    requirement (canonical for PEP 508), for those that have one."""
    record = {"path": rel, "directory": _dirname(rel), "kind": kind, "name": name, "aliases": [],
              "description": None, "dependencies": [], "versions": {}, "path_dependencies": [], "members": [],
              "line": None}
    record.update(fields)
    return record


def _described(record: dict, table) -> None:
    value = table.get("description") if isinstance(table, dict) else None
    if isinstance(value, str) and value.strip():
        record["description"] = value.strip()[:200]


def _yaml_workspace(inv, rel, text):
    tool = READERS[PurePosixPath(rel).name][0]
    data = _yaml(text)
    raw = data.get("packages")
    members = []
    for item in raw if isinstance(raw, list) else ():
        if tool == "stack" and isinstance(item, dict):
            item = item.get("location")
        if isinstance(item, str):
            members.append(item)
    name = data.get("name") if tool == "melos" else None
    return [_unit(rel, tool + "-workspace", name if isinstance(name, str) else None, members=members)]


def jsonc(text: str) -> dict:
    """JSON with comments and trailing commas (Deno and Bun). Only syntax nodes are removed.

    The JSON grammar rejects trailing commas. Its JavaScript counterpart parses these two extensions,
    and json.loads checks the remaining text, rejecting JavaScript expressions without evaluating anything.
    """
    from daodan.core.manifest_syntax import tree
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        expression = f"({text}\n)"
        root, _, pick = tree("javascript", expression)
        raw = bytearray(expression.encode())
        for node in pick(root, ("comment", "object", "array")):
            if node.type == "comment":
                raw[node.start_byte:node.end_byte] = b" " * (node.end_byte - node.start_byte)
            else:
                last = next((child for child in reversed(node.children[:-1]) if child.type != "comment"), None)
                if last is not None and last.type == ",":
                    raw[last.start_byte] = ord(" ")
        data = json.loads(raw[1:-2])
    if not isinstance(data, dict):
        raise ValueError("not an object")
    return data


def _deno(inv, rel, text):
    # Evaluated: Deno reads its specifiers itself (`deno info --json`), running Deno and fetching them; no pre-map
    # source does. JSON gives the aliases, and each specifier stays a gap (the register's «Manifest coverage»).
    data = jsonc(text)
    unit = _unit(rel, "deno-package", data.get("name") if isinstance(data.get("name"), str) else None)
    imports = dict(_table(data.get("imports")))
    external = {}
    requested = data.get("importMap")
    if isinstance(requested, str) and (requested.startswith("/") or ":" in requested):
        unit.setdefault("gaps", []).append({"kind": "manifest_unreadable", "path": rel,
                                            "detail": "Deno import map outside the snapshot.",
                                            "remedy": "Supply a local JSON import map."})
        requested = None
    import_map = _join(unit["directory"], requested) if isinstance(requested, str) else None
    if import_map is not None:
        try:
            if import_map not in inv.headers:
                raise ValueError("outside the snapshot")
            external = _table(jsonc(inv.text(import_map)).get("imports"))
            imports.update(external)
        except ValueError as error:
            unit.setdefault("gaps", []).append({"kind": "manifest_unreadable", "path": import_map,
                                                "detail": f"Deno import map: {error}",
                                                "remedy": "Supply a local JSON import map."})
    # A key is an alias, never a package name. A value is a path (./, /) or names its package in Deno's specifier
    # syntax (npm:, jsr:, https:), which JSON does not read; Deno rejects any other address.
    for path in sorted({import_map if key in external else rel for key, value in imports.items()
                        if isinstance(value, str) and value.startswith(("npm:", "jsr:", "http:", "https:"))}):
        unit.setdefault("gaps", []).append({
            "kind": "deno_specifier_unread", "path": path, "cause": "Deno specifier parser unavailable",
            "detail": "JSON gives the import aliases but has no Deno specifier parser: "
                      "the packages of npm:, jsr: and URL imports and their versions are not stated.",
            "remedy": "Check the npm:, jsr: and URL packages and versions in the imports or import map."})
    workspace = data.get("workspace")
    if isinstance(workspace, dict):
        workspace = workspace.get("members")
    if isinstance(workspace, list):
        unit["kind"] = "deno-workspace"
        unit["members"] = [w for w in workspace if isinstance(w, str)]
    return [unit]


def _nx_project(inv, rel, text):
    # Nx computes its project graph for each nx.json. Only standalone declarations have no Nx workspace to ask.
    if any((path / "nx.json").as_posix() in inv.headers for path in PurePosixPath(rel).parents):
        return []
    data = json.loads(text)
    if not isinstance(data, dict) or not isinstance(data.get("name"), str):
        return []
    deps = data.get("implicitDependencies")
    return [_unit(rel, "nx-project", data["name"],
                  dependencies=sorted({d for d in deps if isinstance(d, str)}) if isinstance(deps, list) else [])]


def _python_requirements(groups, inv, rel: str) -> tuple[list[dict], list[dict], set[str]]:
    # packaging supplies both parts. A name -> version table loses conditional alternatives.
    packages, gaps, remote = [], [], set()
    for where, items in groups:
        if items is None:
            if where.startswith("setup."):
                gaps.append({"kind": "not_executed", "cause": "computed requirements",
                             "detail": f"{where} has no literal requirements.",
                             "remedy": "Declare literal requirements or move them to pyproject.toml."})
            continue
        if not isinstance(items, list):
            gaps.append({"kind": "manifest_unreadable", "cause": "invalid dependency list",
                         "detail": f"{where} must be a list of PEP 508 requirements",
                         "remedy": "Declare each dependency as a string in an array."})
            continue
        for index, value in enumerate(items):
            if (where.startswith("dependency-groups.") and isinstance(value, dict)
                    and set(value) == {"include-group"} and isinstance(value["include-group"], str)):
                continue
            req = python_manifests.requirement(value)
            if req is None and where.startswith("options.") and isinstance(value, str) and value.startswith("file:"):
                # setuptools reads the requirements of a setup.cfg option from the files this directive names
                gaps.append({"kind": "manifest_partial", "cause": "requirements in another file",
                             "detail": f"{where}[{index}] takes its requirements from {value.partition(':')[2].strip()}.",
                             "remedy": "Check the named requirements files."})
                continue
            if req is None:
                gaps.append({"kind": "manifest_unreadable", "cause": "invalid requirement",
                             "detail": f"{where}[{index}] is not a valid PEP 508 requirement.",
                             "remedy": "Supply a complete requirement with a package name."})
                continue
            line = inv.line_of(rel, value) if inv is not None else None
            packages.append({"ecosystem": "pypi", "name": req.name, "group": where,
                             "declared_in": f"{rel}#L{line}" if line else rel,
                             **({"marker": str(req.marker)} if req.marker else {}),
                             **({"version": str(req.specifier)} if req.specifier else {})})
            if req.url:
                try:
                    if urlsplit(req.url).scheme not in ("", "file"):
                        remote.add(req.name)
                except ValueError:
                    gaps.append({"kind": "manifest_unreadable", "cause": "invalid requirement URL",
                                 "detail": f"{where}[{index}] has an invalid URL.",
                                 "remedy": "Correct the direct reference URL in the requirement."})
                    remote.add(req.name)  # a broken URL does not license a match by name
    return packages, gaps, remote


def python_dependencies(data: dict, inv, rel: str) -> tuple[list[dict], list[dict], set[str]]:
    """Declared dependencies, independent of the installed packages uv or Poetry resolves."""
    packages, gaps, remote = _python_requirements(python_manifests.lists(data), inv, rel)
    dynamic = _table(data.get("project")).get("dynamic")
    for field in ("dependencies", "optional-dependencies"):
        if isinstance(dynamic, list) and field in dynamic:  # PEP 621: the build backend supplies the field
            gaps.append({"kind": "not_executed", "cause": "dynamic metadata",
                         "detail": f"project.{field} is dynamic: the build backend computes it.",
                         "remedy": f"Declare project.{field} statically, or check the build backend's configuration."})
    for where, group in python_manifests.poetry_tables(data):
        for name, specs in group.items():
            if name == "python" and where == "tool.poetry.dependencies":
                continue
            line = inv.line_of(rel, name) if inv is not None else None
            alternatives = specs if isinstance(specs, list) else [specs]
            local = any(isinstance(_table(spec).get("path"), str) for spec in alternatives)
            for spec in alternatives:
                table = _table(spec)
                if isinstance(table.get("path"), str):
                    continue  # Local declarations belong to path_dependencies, even alongside a registry alternative.
                version = spec if isinstance(spec, str) else table.get("version")
                marker = ""
                conditions = {k: table[k] for k in ("markers", "python", "platform") if k in table}
                if conditions:
                    # Poetry combines all three conditions. Never pass it paths, URLs or project configuration.
                    from poetry.core.factory import Factory
                    from lark.exceptions import LarkError  # imported from poetry-core's vendor directory
                    try:
                        marker = str(Factory.create_dependency(name, conditions).marker)
                    except (ValueError, TypeError, AttributeError, LarkError) as error:
                        gaps.append({"kind": "manifest_unreadable", "cause": "invalid Poetry constraint",
                                     "detail": f"{type(error).__name__} in {where}.{name}.",
                                     "remedy": "Correct the Poetry marker, Python or platform constraint."})
                        continue
                if local:
                    remote.add(name)  # a registry alternative alongside a path
                packages.append({"ecosystem": "pypi", "name": name, "group": where,
                                 "declared_in": f"{rel}#L{line}" if line else rel,
                                 **({"version": version} if isinstance(version, str) and version else {}),
                                 **({"marker": marker} if marker else {})})
    return packages, gaps, remote


def _python_unit(rel, name, parsed):
    packages, gaps, remote = parsed
    return _unit(rel, "python-package", name if isinstance(name, str) and name else None,
                 dependencies=sorted({p["name"] for p in packages}), packages=packages, gaps=gaps,
                 path_dependencies=[{"name": dep, "path": None, "remote": True} for dep in sorted(remote)])


def _pyproject(inv, rel, text):
    if rel in python_manifests.uv_manifests(inv):
        return []  # python_build reports the declarations. uv owns units, members and local edges.
    data = python_manifests.document(inv, rel, text)
    project, tool = _table(data.get("project")), _table(data.get("tool"))
    poetry, uv = _table(tool.get("poetry")), _table(tool.get("uv"))
    name = project.get("name") or poetry.get("name")
    unit = _python_unit(rel, name, python_dependencies(data, inv, rel))
    _described(unit, project)
    if unit["description"] is None:
        _described(unit, poetry)
    workspace = uv.get("workspace") if isinstance(uv.get("workspace"), dict) else {}
    if isinstance(workspace.get("members"), list):
        unit["kind"] = "uv-workspace"
        unit["members"] = [m for m in workspace["members"] if isinstance(m, str)]
        unit["members"].extend("!" + m for m in workspace.get("exclude", []) if isinstance(m, str))
    declared = {_dependency_name(dep, "python") for dep in unit["dependencies"]}
    for where, dep, source in python_manifests.sources(data):
        if _dependency_name(dep, "python") not in declared:
            if where == "tool.uv.sources" or not isinstance(source.get("path"), str):
                continue
            unit["dependencies"].append(dep)
            declared.add(_dependency_name(dep, "python"))
        if isinstance(source.get("path"), str):
            unit["path_dependencies"].append({"name": dep, "path": _join(unit["directory"], source["path"])})
        elif where == "tool.uv.sources" and source.get("workspace") is True:
            unit["path_dependencies"].append({"name": dep, "path": None, "workspace": True})
        elif source.get("git") or source.get("url") or (where == "tool.uv.sources" and source.get("index")):
            unit["path_dependencies"].append({"name": dep, "path": None, "remote": True})
    return [unit]


def _setup_cfg(inv, rel, text):
    if _join(_dirname(rel), "pyproject.toml") in python_manifests.uv_manifests(inv):
        return []
    parser, groups = python_manifests.document(inv, rel, text)
    name = parser.get("metadata", "name", fallback=None)
    return [_python_unit(rel, name.strip() if name else None, _python_requirements(groups, inv, rel))]


def _setup_py(inv, rel, text):
    if _join(_dirname(rel), "pyproject.toml") in python_manifests.uv_manifests(inv):
        return []
    values = python_manifests.document(inv, rel, text)
    if values is None:
        return []
    unit = _python_unit(rel, values.get("name"), _python_requirements(python_manifests.setup_groups(values), inv, rel))
    if not unit["name"]:
        unit["gaps"].append({"kind": "not_executed", "cause": "no static name",
                             "detail": "No single setup() call supplies a literal package name.",
                             "remedy": "Declare a name in pyproject.toml or setup.cfg, or supply a literal setup(name=...)."})
    return [unit]


def hatch_toml_dependencies(data: dict, inv, rel: str) -> tuple[list[dict], list[dict], set[str]]:
    return _python_requirements(python_manifests.hatch_toml_lists(data), inv, rel)


def _hatch_toml(inv, rel, text):
    if _join(_dirname(rel), "pyproject.toml") in python_manifests.uv_manifests(inv):
        return []
    data = python_manifests.document(inv, rel, text)
    return [_python_unit(rel, None, hatch_toml_dependencies(data, inv, rel))]


def pipfile_dependencies(data: dict, inv, rel: str) -> tuple[list[dict], list[dict], set[str], list[dict]]:
    from packaging.markers import InvalidMarker, Marker

    packages: list[dict] = []
    gaps: list[dict] = []
    remote: set[str] = set()
    local_paths: list[dict] = []
    unit_dir = _dirname(rel)
    for section in ("packages", "dev-packages"):
        tbl = data.get(section)
        if tbl is None:
            continue
        if not isinstance(tbl, dict):
            gaps.append({"kind": "manifest_unreadable", "cause": "invalid Pipfile table",
                         "detail": f"{section} in Pipfile must be a TOML table.",
                         "remedy": "Declare each dependency under [packages] or [dev-packages] as a string or table."})
            continue
        for name, spec in tbl.items():
            if not isinstance(name, str) or not name:
                continue
            line = inv.line_of(rel, name) if inv is not None else None
            if isinstance(spec, str):
                ver = spec.strip()
                packages.append({"ecosystem": "pypi", "name": name, "group": section,
                                 "declared_in": f"{rel}#L{line}" if line else rel,
                                 **({"version": ver} if ver and ver != "*" else {})})
            elif isinstance(spec, dict):
                if isinstance(spec.get("path"), str):
                    local_paths.append({"name": name, "path": _join(unit_dir, spec["path"])})
                    continue
                if "file" in spec:
                    file_val = spec.get("file")
                    if not isinstance(file_val, str) or not file_val.strip():
                        gaps.append({"kind": "manifest_unreadable", "cause": "invalid Pipfile file reference",
                                     "detail": f"{section}.{name}.file must be a non-empty path or URL.",
                                     "remedy": "Supply a valid local path or HTTP(S) archive URL."})
                        continue
                    parsed_url = urlsplit(file_val.strip())
                    if parsed_url.scheme in ("", "file"):
                        local_paths.append({"name": name, "path": _join(unit_dir, parsed_url.path or file_val.strip())})
                        continue
                    remote.add(name)
                if spec.get("git"):
                    remote.add(name)
                marker = ""
                if "markers" in spec:
                    raw_m = spec.get("markers")
                    if not isinstance(raw_m, str):
                        gaps.append({"kind": "manifest_unreadable", "cause": "invalid Pipfile marker",
                                     "detail": f"{section}.{name}.markers must be a PEP 508 marker string.",
                                     "remedy": "Write a valid PEP 508 environment marker string."})
                        continue
                    try:
                        marker = str(Marker(raw_m)) if raw_m.strip() else ""
                    except InvalidMarker:
                        gaps.append({"kind": "manifest_unreadable", "cause": "invalid Pipfile marker",
                                     "detail": f"InvalidMarker in {section}.{name}.",
                                     "remedy": "Correct the PEP 508 environment marker in Pipfile."})
                        continue
                raw_v = spec.get("version")
                ver = raw_v.strip() if isinstance(raw_v, str) else ""
                packages.append({"ecosystem": "pypi", "name": name, "group": section,
                                 "declared_in": f"{rel}#L{line}" if line else rel,
                                 **({"version": ver} if ver and ver != "*" else {}),
                                 **({"marker": marker} if marker else {})})
    return packages, gaps, remote, local_paths


def _pipfile(inv, rel, text):
    if _join(_dirname(rel), "pyproject.toml") in python_manifests.uv_manifests(inv):
        return []
    data = python_manifests.document(inv, rel, text)
    packages, gaps, remote, local_paths = pipfile_dependencies(data, inv, rel)
    unit = _python_unit(rel, None, (packages, gaps, remote))
    for item in local_paths:
        if _dependency_name(item["name"], "python") not in {_dependency_name(d, "python") for d in unit["dependencies"]}:
            unit["dependencies"].append(item["name"])
        unit["path_dependencies"].append(item)
    unit["dependencies"] = sorted(unit["dependencies"])
    return [unit]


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
    gap = {"kind": "manifest_partial", "cause": detail, "detail": detail, "remedy": remedy}
    if gap not in unit.setdefault("gaps", []):
        unit["gaps"].append(gap)


def _literal(node, said, kind, content):
    """Only direct text. Interpolation and escapes require interpretation by the language."""
    if node is not None and node.type == kind and all(child.type == content for child in node.named_children):
        return "".join(said(child) for child in node.named_children)
    return None


# Branches and loops of the Ruby grammar: a declaration under one depends on evaluating the file.
RUBY_BRANCHES = {"if", "unless", "elsif", "else", "case", "case_match", "when", "in_clause", "if_modifier",
                 "unless_modifier", "conditional", "while", "until", "while_modifier", "until_modifier", "for",
                 "rescue", "rescue_modifier", "ensure"}


def _ruby(inv, rel, text):
    from daodan.core.manifest_syntax import tree

    specification = PurePosixPath(rel).name != "Gemfile"
    unit = _unit(rel, "ruby-gem" if specification else "ruby-bundle")
    root, said, picked = tree("ruby", text)
    branches = [(node.start_byte, node.end_byte) for node in picked(root, sorted(RUBY_BRANCHES))]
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

    def conditional(node):
        return any(start <= node.start_byte and node.end_byte <= end for start, end in branches)

    dependencies, requirements_of = set(), {}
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
                key = said(arg.child_by_field_name("key")).removeprefix(":").removesuffix(":")
                if key == "path":
                    path = literal(arg.child_by_field_name("value"), f"path for {name}")
                    if path:
                        unit["path_dependencies"].append({"name": name, "path": _join(unit["directory"], path)})
                elif key in ("git", "github", "gist", "bitbucket"):  # Bundler's git sources
                    unit["path_dependencies"].append({"name": name, "path": None, "remote": True})
            else:
                requirements.append(literal(arg, f"requirement for {name}"))
        if conditional(call):
            _manifest_gap(unit, f"Ruby dependency {name} is declared under a condition, a loop or a rescue: only Ruby "
                                "can tell whether it applies and with which requirement.",
                          "Check the conditional declarations in the Gemfile or gemspec.")
            requirements_of.setdefault(name, set()).add(None)
        elif requirements:  # a requirement that is no literal leaves its gap and no version
            requirements_of.setdefault(name, set()).add(", ".join(requirements) if all(requirements) else None)
    for name, said_requirements in requirements_of.items():
        if len(said_requirements) == 1 and None not in said_requirements:
            unit["versions"][name] = next(iter(said_requirements))
        elif None not in said_requirements:
            _manifest_gap(unit, f"Ruby dependency {name} is declared with different requirements.",
                          "Check the declarations of the dependency in the Gemfile or gemspec.")
    unit["dependencies"] = sorted(dependencies)
    return [unit]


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
                elif isinstance(spec, dict) and ("git" in spec or "hosted" in spec):
                    unit["path_dependencies"].append({"name": dep, "path": None, "remote": True})
    unit["dependencies"] = sorted(deps)
    unit["versions"] = {**_versions(_table(data.get("dev_dependencies"))), **_versions(_table(data.get("dependencies")))}
    if sdks:
        unit["sdks"] = sorted(sdks)
    workspace = data.get("workspace")
    if isinstance(workspace, list):
        unit["kind"] = "dart-workspace"
        unit["members"] = [w for w in workspace if isinstance(w, str)]
    return [unit]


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


def _swift_requirement(label, requirement, method, bounds, string, said) -> str | None:
    """A literal SwiftPM requirement as its kind and bounds: `from 1.2.3`, `exact 3.0.0`, `1.0.0..<2.0.0`."""
    if label in ("from", "exact"):
        literal = string(requirement)
        return f"{label} {literal}" if literal else None
    if requirement.type == "range_expression":
        start, end = (string(requirement.child_by_field_name(key)) for key in ("start", "end"))
        operator = requirement.child_by_field_name("op")
        return f"{start}{said(operator)}{end}" if start and end and operator is not None else None
    if method in (".exact", ".upToNextMajor", ".upToNextMinor") and len(bounds) == 1:
        literal = string(next(iter(bounds.values())).child_by_field_name("value"))
        return f"{method.removeprefix('.')} {literal}" if literal else None
    return None


def _package_swift(inv, rel, text):
    from daodan.core.manifest_syntax import tree

    root, said, picked = tree("swift", text)
    unit = _unit(rel, "swift-package")
    remedy = "Inspect the package description with SwiftPM in an isolated environment."

    def string(value):
        return _literal(value, said, "line_string_literal", "line_str_text")

    def value(args, key):
        return args[key].child_by_field_name("value") if key in args else None

    packages = [(call, args) for call in picked(root, ["call_expression", "constructor_expression"])
                for name, args in [_swift_call(call, said)] if name in ("Package", "PackageDescription.Package")]
    if len(packages) != 1:
        _manifest_gap(unit, "No unambiguous SwiftPM Package declaration.", remedy)
        return [unit]
    (declaration, package), = packages
    unit["name"] = string(value(package, "name"))
    bound = {said(binding.child_by_field_name("name")).strip() for binding in picked(root, ["property_declaration"])
             if binding.child_by_field_name("name") is not None
             and binding.start_byte <= declaration.start_byte < binding.end_byte}
    # `package.dependencies += [...]` or `.append(...)` after the declaration: only evaluating the file tells them.
    # Where the variable the declaration is bound to cannot be read, any change of a `dependencies` counts.
    def changed(node):
        target, suffix = node.child_by_field_name("target"), node.child_by_field_name("suffix")
        member = suffix.child_by_field_name("suffix") if suffix is not None else None
        return (member is not None and said(member) == "dependencies"
                and not declaration.start_byte <= node.start_byte < declaration.end_byte
                and (len(bound) != 1 or (target is not None and said(target).strip() in bound)))

    if any(changed(node) for node in picked(root, ["navigation_expression"])):
        _manifest_gap(unit, "SwiftPM dependencies are changed outside the package declaration.", remedy)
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
        unit["path_dependencies"].append({"name": name, "path": None, "remote": True})
        for label in ("from", "exact", ""):  # the labels SwiftPM takes a version requirement under
            requirement = value(args, label)
            if requirement is None:
                continue
            method, bounds = _swift_call(requirement, said)
            if method in (".branch", ".revision"):
                continue
            said_requirement = _swift_requirement(label, requirement, method, bounds, string, said)
            if said_requirement:
                unit["versions"][name] = said_requirement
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
        else:
            names.add(name)
            if {"git", "github"} & options.keys():  # fetched from a repository: no unit of the project takes the name
                unit["path_dependencies"].append({"name": name, "path": None, "remote": True})
        if parts[1].type not in ("keywords", "list"):
            version = _literal(parts[1], said, "string", "quoted_content")
            if version:
                unit["versions"].setdefault(name, version)
            else:
                _manifest_gap(unit, f"The requirement for Mix dependency {name} is not a literal.", remedy)
    unit["dependencies"] = sorted(names)
    return [unit]


def _registration(inv, rel, text):
    # Cabal and dune describe need GHC / OCaml and the pinned grammar pack supplies neither grammar.
    if PurePosixPath(rel).name == "dune-project":
        unit = _unit(rel, "dune-project")
        _manifest_gap(unit, "No Dune model or dune-project grammar is available for the project name.",
                      "Check the top-level name stanza in dune-project.")
    else:
        unit = _unit(rel, "cabal-package")
        _manifest_gap(unit, "No Cabal model or .cabal grammar is available for the package name and build dependencies.",
                      "Check name and build-depends in the .cabal file, including the component and conditional sections.")
    return [unit]


TERRAFORM_BLOCKS = {"terraform", "provider", "resource", "data", "variable", "locals", "output", "module",
                    "moved", "import", "removed", "check", "ephemeral", "action"}


def _hcl_modules(text):
    """Only direct source attributes of top-level module blocks can register local members."""
    from daodan.core.manifest_syntax import tree

    root, said, picked = tree("terraform", text)
    body = next((child for child in root.named_children if child.type == "body"), None)

    def literal(node):
        if node is None or node.type != "string_lit" or node.has_error:
            return None
        parts = [child for child in node.named_children
                 if child.type not in ("quoted_template_start", "quoted_template_end")]
        if parts and all(child.type == "template_literal" for child in parts):
            value = "".join(said(child) for child in parts)
            if value and "\\" not in value and "${" not in value and "%{" not in value:
                return value
        return None

    for block in picked(root, ["block"]):
        if block.parent != body:
            continue
        header = [c for c in block.named_children if c.type in ("identifier", "string_lit")]
        kind = said(header[0])
        if kind != "module":
            if kind in TERRAFORM_BLOCKS:
                yield kind, None, None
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
            if len(values) == 1 and values[0].type == "literal_value" and values[0].named_children:
                source = literal(values[0].named_children[0])
        yield kind, name, source


def _json_modules(text):
    """Terraform's JSON syntax: the same top-level module blocks, as objects; `${` starts an interpolation."""
    data = json.loads(text) if text.strip() else {}
    if not isinstance(data, dict):
        raise ValueError("not an object")
    for kind in (data.keys() & TERRAFORM_BLOCKS) - {"module"}:
        if isinstance(data[kind], (dict, list)):
            yield kind, None, None
    blocks = data.get("module")
    for group in blocks if isinstance(blocks, list) else [blocks] if blocks is not None else []:
        for name, body in group.items() if isinstance(group, dict) else [(None, None)]:
            if name == "//":
                continue  # Terraform's JSON syntax keeps comments under this key
            source = body.get("source") if isinstance(body, dict) else None
            yield "module", name, source if isinstance(source, str) and "${" not in source else None


def _terraform(inv, rel, text):
    unit = _unit(rel, "terraform-root")
    blocks = _json_modules if rel.lower().endswith(".tf.json") else _hcl_modules
    configured = False
    for kind, name, source in blocks(text):
        configured = True
        if kind != "module":
            continue
        if not name or not source:
            _manifest_gap(unit, "Terraform module label or source is missing or not literal.",
                          "Check the module block and its source attribute with Terraform.")
        elif source.startswith(("./", "../")):
            unit["path_dependencies"].append({"name": name, "path": _join(unit["directory"], source)})
            unit["members"].append(source)
    return [unit] if configured else []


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
            elif "url" in options and dep:  # fetched by the Zig build from its URL
                unit["dependencies"].append(dep)
                unit["path_dependencies"].append({"name": dep, "path": None, "remote": True})
            else:
                _manifest_gap(unit, "Zig dependency has no literal name, path or URL.", remedy)
    unit["dependencies"] = sorted(set(unit["dependencies"]))
    return [unit]


def _julia(inv, rel, text):
    data = tomllib.loads(text)
    unit = _unit(rel, "julia-package", data.get("name") if isinstance(data.get("name"), str) else None)
    unit["dependencies"] = _names(data.get("deps"))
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
    "pnpm-workspace.yaml": ("pnpm", _yaml_workspace),
    "deno.json": ("deno", _deno), "deno.jsonc": ("deno", _deno),
    "project.json": ("nx", _nx_project), "pyproject.toml": ("python", _pyproject),
    "hatch.toml": ("python", _hatch_toml), "Pipfile": ("python", _pipfile),
    "setup.cfg": ("python", _setup_cfg), "setup.py": ("python", _setup_py),
    "composer.json": ("composer", _composer), "Gemfile": ("bundler", _ruby),
    "pubspec.yaml": ("pub", _pubspec), "melos.yaml": ("melos", _yaml_workspace), "Package.swift": ("swiftpm", _package_swift),
    "mix.exs": ("mix", _mix), "stack.yaml": ("stack", _yaml_workspace),
    "build.zig.zon": ("zig", _zig),
    "Project.toml": ("julia", _julia),
    "dune-project": ("dune", _registration), "buf.yaml": ("buf", _buf), "plugin.toml": ("daodan", _daodan_plugin),
}


SUFFIX_READERS = {".vcxproj": ("msbuild", _vcxproj), ".vcproj": ("msbuild", _vcxproj),
                  ".gemspec": ("rubygems", _ruby), ".cabal": ("cabal", _registration), ".tf": ("terraform", _terraform)}


# A filename only schedules the model or explains a missing fact. It never names a unit.
MODEL_MANIFESTS = {"deps.edn": "clojure",
                   "go.work": "go", "go.mod": "go",
                   "Cargo.toml": "cargo",
                   ".sln": "dotnet", ".slnx": "dotnet", ".csproj": "dotnet", ".fsproj": "dotnet", ".vbproj": "dotnet",
                   "build.sbt": "sbt",
                   "build.gradle": "gradle", "build.gradle.kts": "gradle", "settings.gradle": "gradle", "settings.gradle.kts": "gradle",
                   "pom.xml": "maven",
                   "CMakeLists.txt": "cmake",
                   "package.json": "npm", "lerna.json": "lerna", "nx.json": "nx", "angular.json": "angular", ".angular.json": "angular"}
ECOSYSTEMS = sorted({eco for eco, _ in [*READERS.values(), *SUFFIX_READERS.values()]} | set(MODEL_MANIFESTS.values()))
# Each ecosystem with another id in the service registry, or with none.
_TECHNOLOGIES = {"nx": "nxjs", "composer": "phpcomposer", "pub": "dart", "melos": None, "stack": "haskell",
                 "julia": None, "dune": None, "buf": None, "daodan": None, "rubygems": "ruby", "cabal": "haskell",
                 "go": "golang", "lerna": None}
PROJECT_FILES: dict[str | None, list[str]] = {}
for _name, _ecosystem in (*((name, eco) for name, (eco, _) in READERS.items()), ("*.tf.json", "terraform"),
                          *((f"*{suffix}", eco) for suffix, (eco, _) in SUFFIX_READERS.items()),
                          *((f"*{name}" if eco == "dotnet" else name, eco) for name, eco in MODEL_MANIFESTS.items())):
    PROJECT_FILES.setdefault(_TECHNOLOGIES.get(_ecosystem, _ecosystem), []).append(_name)


def _read_units(inventory: _Inventory) -> tuple[list[dict], list[dict]]:
    units, gaps = [], []
    for rel in inventory.files:
        name = PurePosixPath(rel).name
        reader = (READERS.get(name) or SUFFIX_READERS.get(PurePosixPath(rel).suffix.lower())
                  or (SUFFIX_READERS[".tf"] if name.lower().endswith(".tf.json") else None))
        if reader is None:
            continue
        ecosystem, read = reader
        text = inventory.text(rel)
        try:
            found = read(inventory, rel, text)
        except (ValueError, TypeError, LookupError, AttributeError, RecursionError, configparser.Error,
                ET.ParseError) as error:  # a shape a grammar or format reader did not expect is that file's gap
            gaps.append({"kind": "manifest_unreadable", "path": rel, "cause": type(error).__name__,
                         "detail": f"{type(error).__name__}: {parse_error(error)}",
                         "remedy": "Check the manifest syntax and parser availability, then scan again."})
            continue
        for unit in found:
            gaps.extend({"path": rel, "cause": gap["detail"], **gap} for gap in unit.pop("gaps", []))
            absence = None if unit["directory"] in inventory.directories else inventory.absence(unit["directory"])
            if absence not in (None, EMPTY_DIRECTORY):  # a folder of files the snapshot does not inventory is still the unit's
                gaps.append({"kind": "directory_missing", "path": rel,
                             "detail": f"{unit['name'] or unit['kind']} at {unit['directory']}: {absence}"})
                continue
            unit["ecosystem"] = ecosystem
            if unit.get("line") is None and unit["name"]:
                unit["line"] = inventory.line_of(rel, unit["name"])
            units.append(unit)
    return units, gaps
