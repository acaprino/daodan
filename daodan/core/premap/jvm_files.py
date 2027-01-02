"""Source: what the files of a Gradle build or a Maven project declare about the tools it asks for, never run.

The wrapper (`gradle/wrapper/gradle-wrapper.properties`, `.mvn/wrapper/maven-wrapper.properties`): the unit's
`config.wrapper` and the build tool's version in the distribution's file name. A pom: the Java release it asks
for (`maven.compiler.release`, `source` and `target` properties, `java.version`, `kotlin.compiler.jvmTarget`, the
`maven-compiler-plugin`'s `release`, `source` and `target`) and the version of the `kotlin-maven-plugin`, each a
property of the same pom or a literal, its field the path in the pom with the plugin by its artifactId (`properties.java.version`,
`maven-compiler-plugin.configuration.source`). A value naming a property the pom does not define, and a Gradle
build's Java version, which lives in build scripts only Gradle runs, are `toolchain_undeclared` gaps, unless the
build's `gradle/gradle-daemon-jvm.properties` states it: its `toolchainVersion` and `toolchainVendor`; Gradle's model
closes the build's gap where it configures the build (`premap.gradle`, `covers`). A `libs.*` accessor in a build
script is the package `gradle/libs.versions.toml` of its build names: the catalog declares it, the script's line uses
it (`used_in`). A plugin is the package of its id's artifact (`_marker`). Every script of the project is read, one that
another applies and an init script too: one of these with an error of syntax is a gap where it names what declares
something (`gradle_syntax.can_declare`). What a script leaves to Gradle is a `manifest_partial` gap by its cause, with the
lines (`LEFT`): a dependency that is no literal coordinate, no use of the `libs` catalog and no project or file
dependency (a map, an interpolated group or name, another catalog, a helper such as `kotlin("test")`), one in a
condition, a loop or a function, where a coordinate written in full is a package all the same, and a script it applies
that the project does not hold: of these Gradle's model states only the platforms. The group, the
artifact and the version of a pom's dependency can name a property of the same pom, its coordinates or its parent's. The
ones that are a module of the project leave where its units do (`module_graph.external_packages`, `projects`). A BOM
that `dependencyManagement` imports, in a profile too, is a package with `role` `bom`, never one for a library it manages,
and `expression`, what the pom writes, where that names a property. One whose group or artifact the pom does not define is
a `manifest_partial` gap that quotes it: Maven's model closes it where it imports it (`premap.maven`, `covers`). The
Gradle and Maven models attach wrapper configuration to their own units.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from pathlib import PurePosixPath
import posixpath
import re
from urllib.parse import urlsplit
from xml.parsers import expat

from daodan.core.analysis_services import FactContext, FactResult

from daodan.core.build_units import TEXT_LIMIT, parse_error, pom_value
from daodan.core import confinement, graph_algorithms
from daodan.core.manifest_syntax import xml
from daodan.core.module_inventory import _dirname, _join
from daodan.core.paths import inside
from daodan.core.premap import command_nodes, gradle, gradle_syntax
from daodan.core.preparation.jvm import DAEMON, parse_properties

NAME, VERSION, RANK = "jvm-files", "daodan/premap/v15", "reader"
# The only patterns here match archive file names, plain text after URL and properties parsing.
WRAPPERS = {"gradle": ("gradle/wrapper/gradle-wrapper.properties", r"gradle-([0-9][^-/]*)-(?:bin|all)\.zip$"),
            "maven": (".mvn/wrapper/maven-wrapper.properties", r"apache-maven-([0-9][^-/]*)-bin\.zip$")}
JAVA_PROPERTIES = ("maven.compiler.release", "maven.compiler.source", "maven.compiler.target", "java.version",
                   "kotlin.compiler.jvmTarget")  # the last: the bytecode level kotlin-maven-plugin writes
COMPILER_FIELDS = ("release", "source", "target")
CATALOG, CATALOGS = "gradle/libs.versions.toml", ".versions.toml"  # the one `libs` names, and the suffix of any
POM, MANAGED = "pom.xml", "dependencyManagement/dependencies/dependency"
PROFILED = f"profiles/profile/{MANAGED}"
SCRIPTS = (".gradle", ".gradle.kts")
PROJECT_FILES = {"gradle": (*(f"*{suffix}" for suffix in SCRIPTS), WRAPPERS["gradle"][0], DAEMON, f"*{CATALOGS}"),
                 "maven": (POM, WRAPPERS["maven"][0])}

# What a script leaves to Gradle, by cause: the detail, with its lines, and the remedy.
LEFT = {
    gradle_syntax.UNREAD: (
        "Dependencies at lines {} are not a literal coordinate or a use of the libs catalog: Gradle alone resolves them.",
        "Declare the dependency as a literal coordinate or a libs catalog entry."),
    gradle_syntax.CONDITIONAL: (
        "Dependencies at lines {} are inside a condition, a loop or a function: Gradle alone knows whether they apply.",
        "Declare the dependency outside it, or check that it applies to the build you analyze."),
    gradle_syntax.APPLIED: (
        "Scripts applied at lines {} are not among the project's: what they declare is missing.",
        "Add the script to the project or declare its dependencies in a build script."),
}


def _marker(plugin: str) -> str | None:
    """The coordinate by which Gradle finds a plugin in a repository from its id («Plugin Marker Artifacts»,
    https://docs.gradle.org/current/userguide/plugins.html), as Mercury names it (`gradle.ts`). None for a plugin of
    Gradle's own distribution: a simple name, alone or under `org.gradle`."""
    return f"{plugin}:{plugin}.gradle.plugin" if "." in plugin.removeprefix("org.gradle.") else None


def _catalog(data: dict, lines: dict, add) -> dict[str, list[tuple[str, str | None]]]:
    """A version catalog's accessors (`junit.jupiter`, `plugins.spring.boot`, `bundles.web`) -> the coordinates they
    stand for, each with its version: Gradle turns `-`, `_` and `.` of an alias into the accessor's
    dots; an entry's version is its `version` or the `[versions]` entry its `version.ref` names, a string (a rich
    version, `{ strictly = ... }`, is several constraints, not one)."""
    key = lambda alias: alias.replace("-", ".").replace("_", ".")  # noqa: E731
    versions = data.get("versions") if isinstance(data.get("versions"), dict) else {}

    def version(value: dict):
        found = value.get("version")
        if isinstance(found, dict) and isinstance(found.get("ref"), str):  # `version.ref = "x"`
            found = versions.get(found["ref"])
        return found if isinstance(found, str) else None

    libraries = {}
    for alias, value in command_nodes._table(data, "libraries").items():
        if isinstance(value, str):  # `group:name:version`
            coord, pinned = ":".join(value.split(":")[:2]), (value.split(":")[2:3] or [None])[0]
        elif isinstance(value, dict):
            coord = value.get("module") or (value.get("group") and value.get("name")
                                            and f"{value['group']}:{value['name']}")
            pinned = version(value)
        else:
            continue
        if isinstance(coord, str) and ":" in coord:
            add(coord, lines.get(("libraries", alias)), pinned)
            libraries[key(alias)] = [(coord, pinned)]
    out = dict(libraries)
    for alias, value in command_nodes._table(data, "plugins").items():
        if not isinstance(value, (str, dict)):
            continue
        plugin, pinned = ((value.split(":", 1) + [None])[:2] if isinstance(value, str)
                          else (value.get("id"), version(value)))
        if isinstance(plugin, str) and (name := _marker(plugin)):
            add(name, lines.get(("plugins", alias)), pinned)
            out[f"plugins.{key(alias)}"] = [(name, pinned)]
    for alias, members in command_nodes._table(data, "bundles").items():
        if not isinstance(members, list):
            continue
        out[f"bundles.{key(alias)}"] = [c for m in members if isinstance(m, str) for c in libraries.get(key(m), [])]
    return out


def _unread(rel, error):
    return {"kind": "manifest_unreadable", "path": rel, "cause": type(error).__name__, "detail": parse_error(error),
            "remedy": "Check the file syntax and the installed grammar, then scan again."}


def _properties_at(context, rel, gaps):
    """The keys and values of a `.properties` file with their lines, as the JVM preparation reads them."""
    if not getattr(context, "root", None):
        return {}, {}
    path = context.root / rel
    text = context.inventory.text(rel) if rel in getattr(context.inventory, "headers", {}) else None
    try:
        if text is None:  # The snapshot leaves out a file Git ignores.
            confinement.reject_link_chain(path)
            if not path.is_file():
                return {}, {}
            text = path.read_text(encoding="utf-8", errors="replace")
        values, lines, unread = parse_properties(text)
    except (OSError, ValueError) as error:
        gaps.append(_unread(rel, error))
        return {}, {}
    if unread:  # the entries the grammar read stand, as `Properties.load` reads them
        gaps.append(_unread(rel, ValueError(f"properties: {unread}")))
    return values, lines


def wrapper(context, tool, folder, gaps, toolchains=None):
    """Only a model unit can own the wrapper. Its toolchain is also available on a fast scan."""
    wrapper_rel, pattern = WRAPPERS[tool]
    rel = wrapper_rel if folder == "." else f"{folder}/{wrapper_rel}"
    values, lines = _properties_at(context, rel, gaps)
    if not values:
        return {}
    url = values.get("distributionUrl")
    if toolchains is not None and url:
        try:
            version = re.fullmatch(pattern, PurePosixPath(urlsplit(url).path).name)
        except ValueError as error:
            gaps.append(_unread(rel, error))
        else:
            if version:
                toolchains.append({"tool": tool, "version": version.group(1),
                                   "declared_in": f"{rel}#distributionUrl", "line": lines["distributionUrl"]})
    return {"config": {"wrapper": {"file": rel, "distribution_url": url,
                                   "distribution_sha256": values.get("distributionSha256Sum")}}}


def _daemon(context, folder: str, toolchains: list, gaps: list) -> bool:
    """The JDK the Gradle build in `folder` says its daemon runs on, in the `gradle-daemon-jvm.properties` that
    `updateDaemonJvm` writes: `toolchainVersion`, and `toolchainVendor` (a name of Gradle's `JvmVendorSpec`) when
    the build names one, stated as a Java toolchain on the line of the version. The `toolchainUrl` lines, where
    Gradle would download it, are not read: Daodan installs through mise only. True when a version was stated."""
    rel = DAEMON if folder == "." else f"{folder}/{DAEMON}"
    values, lines = _properties_at(context, rel, gaps)
    if not values.get("toolchainVersion"):
        return False
    toolchains.append({"tool": "java", "version": values["toolchainVersion"],
                       **({"vendor": values["toolchainVendor"]} if values.get("toolchainVendor") else {}),
                       "declared_in": f"{rel}#toolchainVersion", "line": lines["toolchainVersion"]})
    return True


def values(properties: dict, project: list[str], parent: list[str] = ()) -> dict:
    """What the texts of a pom can name, each name with the value where Maven looks first
    (`AbstractStringBasedModelInterpolator.createValueSources`): the group, the artifact and the version of the project and
    of its parent under `project.` or `pom.`, the pom's `properties`, then those coordinates with no prefix."""
    model = {f"{of}{tag}": value for of, written in (("", project), ("parent.", parent))
             for tag, value in zip(("groupId", "artifactId", "version"), written)}
    return {**model, **properties,
            **{f"{prefix}{name}": value for prefix in ("project.", "pom.") for name, value in model.items()}}


def _imports(node) -> bool:
    """What Maven imports from a `dependencyManagement` (`DefaultModelBuilder.importDependencyManagement`)."""
    return (node.findtext("type") or "").strip() == "pom" and (node.findtext("scope") or "").strip() == "import"


def _written(node) -> list[str]:
    """The group, the artifact and the version of `node` as the pom writes them."""
    default = "org.apache.maven.plugins" if node.tag == "plugin" else ""
    return [(node.findtext(tag) or held).strip() for tag, held in (("groupId", default), ("artifactId", ""), ("version", ""))]


def _identity(written: list[str], properties: dict) -> tuple[str | None, str | None]:
    """The `groupId:artifactId` and the version the texts of `_written` name; None for one a property leaves unknown."""
    group, artifact, version = (pom_value(text, properties) for text in written)
    return (f"{group}:{artifact}" if group else artifact) if artifact and (group or not written[0]) else None, version


def _bom(written: list[str]) -> dict:
    """An imported BOM's role, with the text of the pom where that names a property (`expression`)."""
    text = ":".join(written)
    return {"role": "bom", **({"expression": text[:TEXT_LIMIT]} if "$" in text else {})}


def _project(project) -> tuple[list[str], dict]:
    """The group, the artifact and the version of a pom, its parent's where it writes none, and what its texts can name."""
    properties = {node.tag: (node.text or "").strip() for node in project.findall("properties/*")}
    written = [(project.findtext(tag) or held or "").strip() for tag, held in (
        ("groupId", project.findtext("parent/groupId")), ("artifactId", ""), ("version", project.findtext("parent/version")))]
    parent = project.find("parent")
    return written, values(properties, written, _written(parent) if parent is not None else ())


def projects(inventory) -> dict[str, dict[str, set[str | None]]]:
    """For each pom.xml, the `groupId:artifactId`, without case, of the poms of its reactor, with the versions their
    sources have; None for one that a property of another pom gives. What ties two poms is a `<module>`, of a profile
    too, or a parent that is where `relativePath` says. A pom that nothing ties, as the one a test reads, can have the
    name of a published library."""
    found, parents, tied = {}, {}, defaultdict(set)
    for rel in inventory.files:
        if PurePosixPath(rel).name != POM:
            continue
        try:
            project = xml(inventory.text(rel))[0]
            found[rel] = _identity(*_project(project))
        except (expat.ExpatError, ValueError):  # `run` says the file is unread
            continue
        for module in (*project.findall("modules/module"), *project.findall("profiles/profile/modules/module")):
            tied[rel].add(_pom_at(rel, module.text))
        if (parent := project.find("parent")) is not None:
            parents[rel] = _pom_at(rel, parent.findtext("relativePath", "../pom.xml")), _written(parent)[:2]
    for rel, (place, written) in parents.items():
        if place in found and found[place][0] == ":".join(written):  # Maven takes another one from a registry
            tied[rel].add(place)
    for rel, places in list(tied.items()):
        for place in places:
            tied[place].add(rel)
    reactors = {}
    for poms in graph_algorithms.strongly_connected_components(found, lambda rel: tied.get(rel, ())):
        own: dict[str, set[str | None]] = {}
        for coord, version in map(found.get, poms):
            if coord:
                own.setdefault(coord.casefold(), set()).add(version)
        reactors.update(dict.fromkeys(poms, own))
    return reactors


def _pom_at(rel: str, text: str | None) -> str | None:
    """The pom that `text` of the pom `rel` leads to, a folder or a file; None for an empty text."""
    place = (text or "").strip()
    if not place:
        return None
    return _join(_dirname(rel), place if place.endswith(".xml") else f"{place}/{POM}")


def _pom(project, lines, rel, toolchains, packages, gaps):
    """Only direct declarations, and of a profile the BOMs it imports. The effective POM supplies project identity, the
    profiles that are active and reactor edges."""
    _, properties = _project(project)

    def toolchain(field, node):
        if node is None:
            return
        text = (node.text or "").strip()
        version = pom_value(text, properties)
        if not version:
            gaps.append({"kind": "toolchain_undeclared", "path": rel, "cause": "unresolved POM value",
                         "detail": f"{field} is {text[:TEXT_LIMIT]}, which this POM does not resolve",
                         "remedy": "Declare the toolchain version or the referenced property in this POM."})
            return
        tool = "kotlin" if field.startswith("kotlin-maven-plugin") else "java"
        toolchains.append({"tool": tool, "version": version, "declared_in": f"{rel}#{field}", "line": lines[node]})

    seen, unresolved = {}, []

    def package(node, managed=False):
        artifact_node = node.find("artifactId")
        if artifact_node is None:
            return
        written = _written(node)
        coord, version = _identity(written, properties)
        role = {"role": "parent"} if node.tag == "parent" else _bom(written) if managed and _imports(node) else {}
        if not coord:
            if "expression" in role:
                unresolved.append(f"line {lines[artifact_node]}: {role['expression']}")
            return
        # A pom can depend on the artifact that is its parent or a BOM it imports, and import a BOM twice. Maven takes the
        # imports out before it manages the dependencies (`DefaultModelBuilder`): they give none its version.
        key = coord.casefold(), role.get("role"), version if role.get("role") == "bom" else None
        if key in seen:
            # Maven gives a dependency or a plugin with no version the one its managed section writes
            if managed and version and "version" not in seen[key]:
                seen[key]["version"] = version
            return
        seen[key] = {"ecosystem": "maven", "name": coord, "declared_in": f"{rel}#L{lines[artifact_node]}",
                     **role, **({"version": version} if version else {})}
        packages.append(seen[key])

    for key in JAVA_PROPERTIES:
        toolchain(f"properties.{key}", project.find(f"properties/{key}"))
    # `build/extensions`: artifacts Maven loads in the build, as its plugins (`Build.getExtensions`; a profile has none)
    for path in ("parent", "dependencies/dependency", MANAGED, "build/extensions/extension"):
        for node in project.findall(path):
            package(node, managed=path == MANAGED)
    for node in filter(_imports, project.findall(PROFILED)):
        package(node, managed=True)
    for path in ("build/plugins/plugin", "build/pluginManagement/plugins/plugin", "reporting/plugins/plugin"):
        for plugin in project.findall(path):
            package(plugin, managed=path == "build/pluginManagement/plugins/plugin")
            for dependency in plugin.findall("dependencies/dependency") + plugin.findall(".//annotationProcessorPaths/path"):
                package(dependency)
            name = (plugin.findtext("artifactId") or "").strip()
            if name == "maven-compiler-plugin":
                for field in COMPILER_FIELDS:
                    toolchain(f"{name}.configuration.{field}", plugin.find(f"configuration/{field}"))
            if name == "kotlin-maven-plugin":
                toolchain(f"{name}.version", plugin.find("version"))
    if unresolved:
        gaps.append({"kind": "manifest_partial", "path": rel, "cause": "unresolved POM value",
                     "detail": "The name of an imported BOM is a property this POM does not define: "
                               f"{'; '.join(unresolved)[:TEXT_LIMIT]}.",
                     "remedy": "Run the Maven model in the container or define the property in this POM."})


def imported(context, rel: str, properties: dict, models: dict) -> tuple[list[dict], bool, dict[str, str]]:
    """The BOMs that the pom `rel` imports as Maven resolved them, whether each one whose name the pom alone does not give
    is there, and the release that the pom writes for each one that is in force only at others. `properties` are what its
    texts can name in the effective pom, `models` the releases of each model that it shows a managed version of. A release
    is in force when it is there. A BOM that only imports others, as spring-cloud-dependencies does, is never there: the
    release that the pom writes is in force unless something can win over it and the effective pom not say so, a value that
    `.mvn` gives to a property it names (Maven reads a `-D` before the pom's properties,
    `AbstractStringBasedModelInterpolator.createValueSources`) or another import of the same BOM, as the one of a profile
    (`DefaultProfileInjector`)."""
    if rel not in context.inventory.headers:
        return [], False, {}
    try:
        project, lines = xml(context.inventory.text(rel))
    except expat.ExpatError:  # Maven reads entities that XML does not define: `run` says the file is unread
        return [], False, {}
    # The options of Maven and of its JVM, plain text: every form of the one that sets a property holds `name=value`.
    given = "".join("".join(context.inventory.text(file).split()) for file in context.inventory.files
                    if file.endswith((".mvn/maven.config", ".mvn/jvm.config")))
    overridden = [f"${{{name}}}" for name in properties if f"{name}=" in given]
    imports = [(path, node, _written(node)) for path in (MANAGED, PROFILED) for node in filter(_imports, project.findall(path))]
    times = Counter(_identity(written, properties)[0] for _, _, written in imports)
    found, whole, own, replaced = {}, True, _project(project)[1], {}
    for path, node, written in imports:
        coord, version = _identity(written, properties)
        fixed = path == MANAGED and times[coord] == 1 and not times[None] and not any(
            name in text for name in overridden for text in written)
        if coord and version and version in models.get(coord, [version] if fixed else ()):
            found.setdefault((coord, version), {"ecosystem": "maven", "name": coord, **_bom(written), "version": version,
                                                "declared_in": f"{rel}#L{lines[node.find('artifactId')]}"})
            continue
        if not _identity(written, own)[0]:
            whole = False
        # a mark has the release as its model writes it, and Maven resolves a range to one
        if path == MANAGED and coord in models and version and version[0] not in "[(" and not any(
                "$" in release for release in models[coord]):
            replaced[coord] = version
    return list(found.values()), whole, {coord: version for coord, version in replaced.items()
                                         if coord not in {name for name, _ in found}}


def _gradle_packages(rel: str, text: str, packages: list[dict], seen: set, accessors: dict | None = None,
                     catalog: str | None = None, left: dict | None = None) -> dict:
    def add(name: str, number: int | None, version: str | None = None, used: bool = False) -> None:
        if (name.casefold(), rel) in seen:
            return
        seen.add((name.casefold(), rel))
        where = f"{rel}#L{number}" if number else rel
        packages.append({"ecosystem": "maven", "name": name, "declared_in": catalog if used else where,
                         **({"version": version} if version and "$" not in version else {}),
                         **({"used_in": [where]} if used else {})})

    if rel.endswith(".toml"):
        data, lines, errors = command_nodes._toml(text)
        if errors:
            raise ValueError(", ".join(errors))
        return _catalog(data, lines, add)

    rows = list(gradle_syntax.packages(rel, text, accessors, left))  # all of them, for what it says in `left`
    # the first row of a name is the package's: what Gradle applies for certain comes before what a condition holds
    for name, version, line, alias in sorted(rows, key=lambda row: row[2] in left[gradle_syntax.CONDITIONAL]):
        if name := name if ":" in name else _marker(name):  # a plugin's id in a script
            add(name, line, version, alias is not None)
    return {}


def run(context: FactContext) -> FactResult | None:
    scripts, others, poms = [], [], []
    for rel in context.inventory.files:
        base = PurePosixPath(rel).name
        if base in gradle.SETTINGS + gradle.BUILDS:
            scripts.append(rel)
        elif base.endswith(SCRIPTS):  # one that another applies, or an init script
            others.append(rel)
        elif base == POM:
            poms.append(rel)
    if not scripts and not others and not poms and not any(rel.endswith(CATALOGS) for rel in context.inventory.files):
        return None
    toolchains, packages, gaps, seen = [], [], [], set()
    for rel in poms:
        folder = PurePosixPath(rel).parent.as_posix()
        wrapper(context, "maven", folder, gaps, toolchains)
        text = context.inventory.text(rel)
        try:
            project, lines = xml(text)
            if project.tag != "project":
                raise ValueError("the POM root must be a project")
        except (expat.ExpatError, ValueError) as error:
            gaps.append(_unread(rel, error))
            continue
        _pom(project, lines, rel, toolchains, packages, gaps)
    for folder in sorted({gradle._folder(rel) for rel in scripts}):
        wrapper(context, "gradle", folder, gaps, toolchains)
        if not _daemon(context, folder, toolchains, gaps) and any(
                (PurePosixPath(folder) / name).as_posix() in context.inventory.headers for name in gradle.SETTINGS):
            gaps.append({"kind": "toolchain_undeclared", "path": folder, "cause": "no daemon JVM version",
                         "detail": "The Gradle settings give no static Java version.",
                         "remedy": "Run the Gradle model in the container or declare the daemon JVM version."})
    catalogs = {}
    for rel in context.inventory.files:
        if not rel.endswith(CATALOGS):
            continue
        text = context.inventory.text(rel)
        try:
            entries = _gradle_packages(rel, text, packages, seen)
            if rel == CATALOG or rel.endswith("/" + CATALOG):
                catalogs[rel[:-len(CATALOG)].rstrip("/") or "."] = (entries, rel)
        except (ValueError, LookupError) as error:
            gaps.append(_unread(rel, error))
    held, homes = {*scripts, *others}, {gradle._folder(rel) for rel in scripts}
    for rel in (*scripts, *others):
        build = max((f for f in catalogs if inside(rel, f)), key=len, default=None)
        text, left = context.inventory.text(rel), defaultdict(set)
        try:
            _gradle_packages(rel, text, packages, seen, *catalogs.get(build, (None, None)), left=left)
            # Gradle resolves the path against the folder of the project that the script configures (`Project.uri`)
            left[gradle_syntax.APPLIED] |= {line for line, path in gradle_syntax.applied(rel, text) if not path or not any(
                posixpath.normpath(posixpath.join(home, path)) in held for home in (gradle._folder(rel), *homes))}
        except (ValueError, LookupError) as error:
            if rel in scripts or gradle_syntax.can_declare(rel, text):
                gaps.append(_unread(rel, error))
        gaps += [{"kind": "manifest_partial", "path": rel, "cause": cause, "remedy": LEFT[cause][1],
                  "detail": LEFT[cause][0].format(", ".join(map(str, sorted(lines))))} for cause, lines in left.items() if lines]
    # Kotlin's plugins (not its libraries) share a compiler version within a catalog.
    kotlin = dict.fromkeys((item["declared_in"].partition("#")[0], item["version"]) for item in packages
                           if item["name"].startswith("org.jetbrains.kotlin.") and item["name"].endswith(".gradle.plugin")
                           and item.get("version"))
    toolchains.extend({"tool": "kotlin", "declared_in": path, "version": version} for path, version in kotlin)
    facts = {"toolchains": toolchains, **({"packages": packages} if packages else {})}
    return {"facts": facts, "gaps": gaps}
