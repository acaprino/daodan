"""Source: what the files of a Gradle build or a Maven project declare about the tools it asks for, never run.

The wrapper (`gradle/wrapper/gradle-wrapper.properties`, `.mvn/wrapper/maven-wrapper.properties`): the unit's
`config.wrapper` and the build tool's version in the distribution's file name. A pom: the Java release it asks
for (`maven.compiler.release`, `source` and `target` properties, `java.version`, `kotlin.compiler.jvmTarget`, the
`maven-compiler-plugin`'s `release`, `source` and `target`) and the version of the `kotlin-maven-plugin`, each a
property of the same pom or a literal, its field the path in the pom with the plugin by its artifactId (`properties.java.version`,
`maven-compiler-plugin.configuration.source`). A value naming a property the pom does not define, and a Gradle
build's Java version, which lives in build scripts only Gradle runs, are `toolchain_undeclared` gaps, unless the
build's `gradle/gradle-daemon-jvm.properties` states it: its `toolchainVersion` and `toolchainVendor`. A `libs.*`
accessor in a build script is the package `gradle/libs.versions.toml` of its build names: the catalog declares it, the
script's line uses it (`used_in`, v5).
"""
from __future__ import annotations

from pathlib import PurePosixPath
import re
import tomllib
import xml.etree.ElementTree as ET

from daodan.core.build_units import pom_version
from daodan.core import confinement

NAME, VERSION, RANK = "jvm-files", "daodan/premap/v5", "reader"
DAEMON = "gradle/gradle-daemon-jvm.properties"  # what `updateDaemonJvm` writes: the JDK a Gradle build's daemon runs on
WRAPPERS = {"gradle": ("gradle/wrapper/gradle-wrapper.properties", r"gradle-([0-9][^-/]*)-(?:bin|all)\.zip$"),
            "maven": (".mvn/wrapper/maven-wrapper.properties", r"apache-maven-([0-9][^-/]*)-bin\.zip$")}
JAVA_PROPERTIES = ("maven.compiler.release", "maven.compiler.source", "maven.compiler.target", "java.version",
                   "kotlin.compiler.jvmTarget")  # the last: the bytecode level kotlin-maven-plugin writes
COMPILER_FIELDS = ("release", "source", "target")
PLUGIN_VERSION = r"""(?:\s+version\s+['"]([^'"]+)['"])?"""  # `id("x") version "1.0"`, Groovy's `id 'x' version '1.0'`
GRADLE_PLUGIN = re.compile(r"""\bid(?:\s*\(\s*['"]([^'"]+)['"]\s*\)|\s+['"]([^'"]+)['"])""" + PLUGIN_VERSION)
KOTLIN_PLUGIN = re.compile(r"""\bkotlin\s*\(\s*['"]([^'"]+)['"]\s*\)""" + PLUGIN_VERSION)
# Gradle's string notation `group:name[:version[:classifier]][@extension]`
GRADLE_COORD = re.compile(r"""['"]([A-Za-z0-9_.-]+:[A-Za-z0-9_.-]+)(?::([^'"\s:@]+)[^'"\s]*)?['"]""")
CATALOG = "gradle/libs.versions.toml"  # the `libs` catalog Gradle reads beside the settings of a build
ACCESSOR = re.compile(r"\blibs\.([A-Za-z0-9_.]+)")


def _placeholder_name(value: str) -> str | None:
    if value.startswith("${") and value.endswith("}") and "}" not in value[2:-1] and len(value) > 3:
        return value[2:-1]
    return None


def _unescape_prop(text: str) -> str:
    out, i = [], 0
    while i < len(text):
        if text[i] == "\\" and i + 1 < len(text):
            out.append(text[i + 1])
            i += 2
        else:
            out.append(text[i])
            i += 1
    return "".join(out)


def _catalog(text: str) -> dict[str, list[tuple[str, str | None]]]:
    """A version catalog's accessors (`junit.jupiter`, `plugins.spring.boot`, `bundles.web`) -> the coordinates or
    plugin ids they stand for, each with its version: Gradle turns `-`, `_` and `.` of an alias into the accessor's
    dots; an entry's version is its `version` or the `[versions]` entry its `version.ref` names, a string (a rich
    version, `{ strictly = ... }`, is several constraints, not one)."""
    try:
        data = tomllib.loads(text)
    except tomllib.TOMLDecodeError:
        return {}
    key = lambda alias: alias.replace("-", ".").replace("_", ".")  # noqa: E731
    versions = data.get("versions") if isinstance(data.get("versions"), dict) else {}

    def version(value: dict):
        found = value.get("version")
        if isinstance(found, dict) and isinstance(found.get("ref"), str):  # `version.ref = "x"`
            found = versions.get(found["ref"])
        return found if isinstance(found, str) else None

    libraries = {}
    for alias, value in (data.get("libraries") or {}).items():
        if isinstance(value, str):  # `group:name:version`
            coord, pinned = ":".join(value.split(":")[:2]), (value.split(":")[2:3] or [None])[0]
        else:
            coord = value.get("module") or (value.get("group") and value.get("name")
                                            and f"{value['group']}:{value['name']}")
            pinned = version(value)
        if coord:
            libraries[key(alias)] = [(coord, pinned)]
    out = dict(libraries)
    for alias, value in (data.get("plugins") or {}).items():
        plugin, pinned = ((value.split(":", 1) + [None])[:2] if isinstance(value, str)
                          else (value.get("id"), version(value)))
        if plugin:
            out[f"plugins.{key(alias)}"] = [(plugin, pinned)]
    for alias, members in (data.get("bundles") or {}).items():
        out[f"bundles.{key(alias)}"] = [c for m in members if isinstance(m, str) for c in libraries.get(key(m), [])]
    return out


def _uses(accessors: dict[str, list[str]], path: str) -> list[str]:
    """What `libs.<path>` names: the longest accessor it starts with (`libs.junit.jupiter.get()`)."""
    parts = path.split(".")
    return next((accessors[".".join(parts[:n])] for n in range(len(parts), 0, -1)
                 if ".".join(parts[:n]) in accessors), [])


def _properties(text: str) -> dict:
    """A Java `.properties` file's keys and values, escapes undone."""
    out = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line[0] in "#!":
            continue
        parts = re.split(r"(?<!\\)\s*[=:]\s*", line, maxsplit=1)
        if len(parts) == 2:
            out[parts[0].strip()] = _unescape_prop(parts[1].strip())
    return out


def _line(text: str, needle: str) -> int | None:
    at = text.find(needle)
    return text.count("\n", 0, at) + 1 if at >= 0 else None


def _daemon(root, folder: str, toolchains: list) -> bool:
    """The JDK the Gradle build in `folder` says its daemon runs on, in the `gradle-daemon-jvm.properties` that
    `updateDaemonJvm` writes: `toolchainVersion`, and `toolchainVendor` (a name of Gradle's `JvmVendorSpec`) when
    the build names one, stated as a Java toolchain on the line of the version. The `toolchainUrl` lines, where
    Gradle would download it, are not read: Daodan installs through mise only. True when a version was stated."""
    rel = DAEMON if folder == "." else f"{folder}/{DAEMON}"
    path = root / rel
    confinement.reject_link_chain(path)
    if not path.is_file():
        return False
    text = path.read_text(encoding="utf-8", errors="replace")
    values = _properties(text)
    if not values.get("toolchainVersion"):
        return False
    toolchains.append({"tool": "java", "version": values["toolchainVersion"],
                       **({"vendor": values["toolchainVendor"]} if values.get("toolchainVendor") else {}),
                       "declared_in": f"{rel}#toolchainVersion", "line": _line(text, "toolchainVersion")})
    return True


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _pom(rel: str, text: str, toolchains: list, gaps: list) -> None:
    try:
        project = ET.fromstring(text)
    except ET.ParseError:
        return  # an unreadable manifest is the module graph's gap
    defined = {}
    for node in project:
        if _local(node.tag) == "properties":
            defined = {_local(child.tag): (child.text or "").strip() for child in node}
    wanted = [(f"properties.{key}", key, defined[key]) for key in JAVA_PROPERTIES if key in defined]
    for plugin in project.iter():
        if _local(plugin.tag) != "plugin":
            continue
        fields = {_local(child.tag): child for child in plugin}
        artifact = (fields["artifactId"].text or "").strip() if "artifactId" in fields else ""
        if artifact == "maven-compiler-plugin" and "configuration" in fields:
            for child in fields["configuration"]:
                if _local(child.tag) in COMPILER_FIELDS and child.text:
                    wanted.append((f"maven-compiler-plugin.configuration.{_local(child.tag)}", f"<{_local(child.tag)}>",
                                   child.text.strip()))
        if artifact == "kotlin-maven-plugin" and "version" in fields and fields["version"].text:
            value = fields["version"].text.strip()
            wanted.append(("kotlin-maven-plugin.version", "kotlin-maven-plugin", value))
    for field, needle, value in wanted:
        tool = "kotlin" if field.startswith("kotlin") else "java"
        named = _placeholder_name(value)
        if named is not None:
            if named not in defined or _placeholder_name(defined[named]) is not None:
                gaps.append({"kind": "toolchain_undeclared", "path": rel,
                             "detail": f"{field} is {value}, a property this pom does not define"})
                continue
            value = defined[named]
        toolchains.append({"tool": tool, "version": value, "declared_in": f"{rel}#{field}", "line": _line(text, needle)})


def _pom_packages(rel: str, text: str, own: set[str], packages: list[dict], seen: set) -> None:
    try:
        project = ET.fromstring(text)
    except ET.ParseError:
        return

    properties = {_local(c.tag): (c.text or "").strip() for node in project if _local(node.tag) == "properties"
                  for c in node}

    def add(group: str, artifact: str, version: str | None) -> None:
        if not artifact or "$" in artifact or "$" in group:
            return
        coord = f"{group}:{artifact}" if group else artifact
        if coord.casefold() in own or artifact.casefold() in own:
            return
        if (coord.casefold(), rel) not in seen:
            seen.add((coord.casefold(), rel))
            line = _line(text, f">{artifact}<")
            version = pom_version(version, properties)
            packages.append({"ecosystem": "maven", "name": coord, "declared_in": f"{rel}#L{line}" if line else rel,
                             **({"version": version} if version else {})})

    for node in project:
        if _local(node.tag) == "parent":
            fields = {_local(c.tag): (c.text or "").strip() for c in node}
            add(fields.get("groupId", ""), fields.get("artifactId", ""), fields.get("version"))
    for node in project.iter():
        tag = _local(node.tag)
        if tag in ("dependency", "plugin"):
            fields = {_local(c.tag): (c.text or "").strip() for c in node}
            group = fields.get("groupId", "org.apache.maven.plugins" if tag == "plugin" else "")
            add(group, fields.get("artifactId", ""), fields.get("version"))


def _gradle_packages(rel: str, text: str, packages: list[dict], seen: set, accessors: dict | None = None,
                     catalog: str | None = None) -> None:
    base = PurePosixPath(rel).name

    def add(name: str, number: int, version: str | None = None) -> None:
        """A build script's version naming a variable (`$kotlinVersion`) is the value only Gradle computes: none."""
        if (name.casefold(), rel) not in seen:
            seen.add((name.casefold(), rel))
            packages.append({"ecosystem": "maven", "name": name, "declared_in": f"{rel}#L{number}",
                             **({"version": version} if version and "$" not in version else {})})

    if base.endswith(".toml"):
        try:
            data = tomllib.loads(text)
        except tomllib.TOMLDecodeError:
            return
        pinned = {name: version for found in _catalog(text).values() for name, version in found}
        for alias, value in (data.get("libraries") or {}).items():
            if isinstance(value, str) and ":" in value:
                coord = ":".join(value.split(":")[:2])
                add(coord, _line(text, coord) or _line(text, alias) or 1, pinned.get(coord))
            elif isinstance(value, dict):
                if isinstance(value.get("module"), str) and ":" in value["module"]:
                    coord = value["module"]
                    add(coord, _line(text, coord) or _line(text, alias) or 1, pinned.get(coord))
                elif isinstance(value.get("group"), str) and isinstance(value.get("name"), str):
                    coord = f"{value['group']}:{value['name']}"
                    add(coord, _line(text, value["name"]) or _line(text, alias) or 1, pinned.get(coord))
        for alias, value in (data.get("plugins") or {}).items():
            pid = value.split(":", 1)[0] if isinstance(value, str) else (
                value.get("id") if isinstance(value, dict) else None)
            if isinstance(pid, str) and "." in pid:
                add(pid, _line(text, pid) or _line(text, alias) or 1, pinned.get(pid))
        return
    for number, line in enumerate(text.splitlines(), 1):
        code = line.split("//", 1)[0]
        for m in GRADLE_PLUGIN.finditer(code):
            pid = m.group(1) or m.group(2)
            if pid and "." in pid:
                add(pid, number, m.group(3))
        for m in KOTLIN_PLUGIN.finditer(code):
            add(f"org.jetbrains.kotlin.{m.group(1)}", number, m.group(2))
        for m in GRADLE_COORD.finditer(code):
            if not m.group(1).startswith(":") and "$" not in m.group(1):
                add(m.group(1), number, m.group(2))
        for m in ACCESSOR.finditer(code) if accessors else ():
            for coord, version in _uses(accessors, m.group(1)):
                if (coord.casefold(), rel) not in seen:  # the catalog's package, used on this line
                    seen.add((coord.casefold(), rel))
                    packages.append({"ecosystem": "maven", "name": coord, "declared_in": catalog,
                                     **({"version": version} if version else {}), "used_in": [f"{rel}#L{number}"]})


def run(context):
    graph = context.graph
    builds = {}
    own = set()
    for module in graph["modules"]:
        if module["provenance"] != "build":
            continue
        for ecosystem in module["ecosystems"]:
            if ecosystem in ("gradle", "maven"):
                builds.setdefault(module["members"][0]["path"], set()).add(ecosystem)
                own |= {a.casefold() for a in [module["name"], *module["aliases"]] if a}
    if not builds:
        return None
    units, toolchains, packages, gaps, seen_pkgs = [], [], [], [], set()
    for folder, tools in sorted(builds.items()):
        for tool in sorted(tools):
            kind = "gradle-project" if tool == "gradle" else "maven-module"
            wrapper_rel, pattern = WRAPPERS[tool]
            rel = wrapper_rel if folder == "." else f"{folder}/{wrapper_rel}"
            path = context.root / rel
            confinement.reject_link_chain(path)
            if path.is_file():
                text = path.read_text(encoding="utf-8", errors="replace")
                values = _properties(text)
                url = values.get("distributionUrl")
                units.append({"root": folder, "kind": kind, "config": {"wrapper": {
                    "file": rel, "distribution_url": url, "distribution_sha256": values.get("distributionSha256Sum")}}})
                version = re.search(pattern, url or "")
                if version:
                    toolchains.append({"tool": tool, "version": version.group(1), "declared_in": f"{rel}#distributionUrl",
                                       "line": _line(text, "distributionUrl")})
            daemon = tool == "gradle" and _daemon(context.root, folder, toolchains)
            if tool == "gradle" and not daemon and any(PurePosixPath(m).name.startswith("settings.gradle")
                                        for module in graph["modules"] if module["members"][0]["path"] == folder
                                        for m in module["manifests"]):
                gaps.append({"kind": "toolchain_undeclared", "path": folder,
                             "detail": "the Java version of a Gradle build is declared in its build scripts, which "
                                       "only Gradle runs: no source states it before the build"})
    catalogs = {(rel[:-len(CATALOG)].rstrip("/") or "."): _catalog(context.inventory.text(rel))
                for rel in context.inventory.files if rel == CATALOG or rel.endswith("/" + CATALOG)}
    for rel in context.inventory.files:
        base = PurePosixPath(rel).name
        if base == "pom.xml":
            text = context.inventory.text(rel)
            _pom(rel, text, toolchains, gaps)
            _pom_packages(rel, text, own, packages, seen_pkgs)
        elif base in ("build.gradle", "build.gradle.kts", "settings.gradle", "settings.gradle.kts") or base.endswith(".versions.toml"):
            build = max((f for f in catalogs if f == "." or rel.startswith(f + "/")), key=len, default=None)
            _gradle_packages(rel, context.inventory.text(rel), packages, seen_pkgs, catalogs.get(build),
                             CATALOG if build == "." else f"{build}/{CATALOG}")
    facts = {"units": units, "toolchains": toolchains, **({"packages": packages} if packages else {})}
    return {"facts": facts, "gaps": gaps}
