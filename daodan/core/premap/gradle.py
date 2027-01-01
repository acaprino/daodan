"""Source: Gradle's own model of a build, read by an init script while Gradle configures it.

`commands` describes, for Daodan's container, `gradle help` with the init script `gradle_model.gradle` in each folder
holding a settings script (Gradle stops at the nearest one: each is a build's root, which a build above it may include
or not) and in each top folder holding only a build script, with the Gradle Daodan carries. The init script
applies to every build Gradle loads (the root build, included builds, buildSrc) and prints, once a build's settings
are evaluated, its root folder and the tree of projects its settings made (each project's path, folder and build
file); once its projects are configured, per project with a build file, the projects it depends on, the external
dependencies whose `org.gradle.category` attribute is `platform` or `enforced-platform` (`platform()`,
`enforcedPlatform()`: a BOM the build imports for its versions) and only the
Java and Kotlin targets the build sets, never a default or a convention (that would be Gradle's own JVM, or a
toolchain lookup): the Java toolchain's `languageVersion`, `sourceCompatibility` and `targetCompatibility` of the
`java` extension or of a Java compile task, a compile task's `options.release`, Kotlin's `compilerOptions.jvmTarget`
of the extension or of a compile task; with the Android plugin, the SDK platform it compiles against (`compileSdk`)
and the build tools it runs (`buildToolsVersion`, the plugin's own default when the build sets none), which the
build needs installed. Configuring runs the project's settings and build scripts; the command
reaches the registries (plugins, a toolchain resolver).

`read` turns each project into a `gradle-project` unit named by its path (`:app:shared`; in an included build, its
identity path, `:tooling:core`), rooted at its folder, with its build file as manifest (none for a project without
one, which Gradle still makes) and the projects of its build it depends on as edges (by name, or by root when two
builds of the repository each have a project of that name); each build is a `gradle`
workspace with its projects' folders as members; each target is a `java` toolchain declared in the project's build
file with the field (Gradle's model says which project a value applies to, not which script set it), the Android
values the toolchains `android-sdk` and `android-build-tools` (`ANDROID`), one the model gives none of (an add-on's
target) a `toolchain_undeclared` gap naming its package. Each platform is a `maven` package of the project's build
file with `role` `bom`, as a Maven BOM import is (`jvm_files._pom`): the static reader states the line and version, Gradle's
model that it is a platform. A project's registries are the origins of the
repositories it and its buildscript resolve from and of those its build's settings declare (plugin management,
dependency resolution management). A build whose
settings did not evaluate is a `model_failed` gap; one that failed while configuring keeps its projects and is
`model_partial`: their edges, targets and starts are unknown. A build that configured in a command it appears in (the
command exited 0 and printed a project record for each of its build files) answers for its Java version (`covers`
`toolchain_undeclared` at its root): what `jvm_files` could not read there is closed by the targets stated, or by none
set. The command turns configure on demand off, so Gradle configures every project of the root build; an included
build whose projects print no record in a command was not configured there. The answer of a folder whose build an
earlier command configured in a run that exited 0 (an included build with its own settings, buildSrc), or that holds
a project of a build an earlier command printed (a subproject with settings of its own, whose folder that build
answers for once configured), is that command's: the init script lists those folders and SCRIPT runs no Gradle there.
So is a folder with a settings file among the resources of a project an earlier command configured (a TestKit
fixture: data that project's build copies, not a build it loads): it has no unit, nor has a folder with a Gradle file
below it (the fixture's own projects), and Gradle's model answers for that (`covers` `model_unit_missing` at each) and
for its Java version. A folder with settings that no earlier command lists (a sample no build includes) is a build of
its own, configured in its folder. A build an earlier command printed whose own command stops before its settings is
`model_partial` there, not `model_failed`.

A project the model says applies Spring Boot's plugin, `application` or Compose Multiplatform's with a desktop
application (`STARTS`, the first it applies) is a `starts` entry `{root, mode, runner, argv, declared_in, port,
needs_build}` in its folder: `gradle <path>:bootRun` or `gradle <path>:run`, the task the plugin adds, by the project's
path in its own build (Gradle finds that build's settings from the project's folder up), `declared_in` the build file
and the plugin (`build.gradle.kts#plugins.application`: the model says the plugin applies, not which script applies it).
The task compiles what it runs, so no build comes first; no port (Spring Boot's `server.port` is the app's configuration, which
Gradle's model does not hold). Compose's `run` opens a window, so its start is on the `desktop` surface. So is
`application`'s in a project that applies JavaFX's plugin or Compose's too, whose library the program runs with: the
model does not say that the main class shows a window, so `reaches` says the surface is inferred
(`dynamic.app.stated`).
"""
from __future__ import annotations

import json
import posixpath
from collections import Counter
import re
from pathlib import Path, PurePosixPath

from daodan.core.analysis_services import CommandResult, FactContext, FactResult, NativeCommand, quoted

from daodan.core import preparation
from daodan.core.premap.origins import origin
from daodan.core.paths import inside, outermost

NAME, VERSION, RANK = "gradle", "9.9.1", "model"  # the Gradle of `indexers/jvm.py` GRADLE
CACHE_KEYS = (
    "jvm-model-display-and-wrapper-v2",
    "gradle-platforms-v1",
    "gradle-starts-v3",
    "gradle-covers-v1",
    "gradle-android-remedy-v1",
    "gradle-build-owners-v1",
    "gradle-build-roots-v1",
    "gradle-answered-folders-v1",
    "gradle-resource-covers-v1",
)
DOWNLOAD = (("https://services.gradle.org/distributions/gradle-9.9.1-bin.zip",
             "d8a18a7a841dd5df825d35a685fad6f2d7f12ac0c280e57b67c27b4a520ba228"),)  # what the runner carries
SETTINGS = ("settings.gradle", "settings.gradle.kts")
BUILDS = ("build.gradle", "build.gradle.kts")
# Any script, `SETTINGS` and `BUILDS` among them, and what Gradle reads by itself while it configures a build.
PROJECT_FILES = {"gradle": ("*.gradle", "*.gradle.kts", "gradle.properties", "gradle/libs.versions.toml",
                            "gradle/verification-metadata.xml", "gradle.lockfile", "buildscript-gradle.lockfile",
                            "settings-gradle.lockfile")}
SEPARATOR = "\x1e"  # starts each record the init script prints
# Gradle's words for a dependency of the build (a plugin) that needs a newer JVM than the one Gradle runs on.
ASKS = re.compile(r"requires at least JVM runtime version (\d+)\. This build uses a Java (\d+) JVM")
# The Android plugin's facts: the toolchain each states and the SDK package it names (`preparation.ANDROID`).
ANDROID = {"android.compileSdk": ("android-sdk", "platforms;android-"),
           "android.buildToolsVersion": ("android-build-tools", "build-tools;")}
INIT = Path(__file__).with_name("gradle_model.gradle").read_text(encoding="utf-8")
# Configure on demand off, Gradle's own switch over a build's `org.gradle.configureondemand`: every project is
# configured, so a build whose command exits 0 has stated each project's edges, targets and starts. A folder an earlier
# command answers for (the init script's lists) does not run Gradle again: exit 0, no output.
SCRIPT = ('grep -qsxF "$PWD" /tmp/gradle-answered.txt && exit 0; rm -f /tmp/gradle-configured.txt;'
          ' i=$(mktemp) && printf %s "$1" > "$i" && gradle --no-daemon --console=plain -q --no-configure-on-demand'
          ' --init-script "$i" help; r=$?;'
          ' [ $r -eq 0 ] && cat /tmp/gradle-configured.txt >> /tmp/gradle-answered.txt 2>/dev/null; exit $r')
# The plugins that give a project the task that starts it, with the task; the first one applied wins. The init script
# asks the model for these ids (`applies`).
COMPOSE, JAVAFX = "org.jetbrains.compose", "org.openjfx.javafxplugin"
TOOLKITS = {JAVAFX: "javafx", COMPOSE: "compose-multiplatform"}  # what `application`'s program can make its windows with
STARTS = (("org.springframework.boot", "bootRun"), ("application", "run"), (COMPOSE, "run"))


def _folder(rel: str) -> str:
    return PurePosixPath(rel).parent.as_posix() if "/" in rel else "."


def commands(context: FactContext) -> list[NativeCommand] | None:
    marks = [rel for rel in context.inventory.files if PurePosixPath(rel).name in SETTINGS + BUILDS]
    folders = sorted({_folder(rel) for rel in marks}, key=lambda f: (f.count("/"), f))
    roots = {_folder(rel) for rel in marks if PurePosixPath(rel).name in SETTINGS}
    # a settings folder whose build an earlier command configured or printed runs no Gradle in the container (SCRIPT)
    outer = set(outermost(folders))
    tops = [f for f in folders if f in roots or f in outer]
    return [{"tool": "gradle", "argv": ["sh", "-c", SCRIPT, "gradle", INIT], "cwd": top,
             "env": {"GRADLE_OPTS": "-Xmx512m", "LC_ALL": "C.UTF-8"}, "phase": "prepare"}
            for top in tops] or None


def retry(answer: dict) -> list[str]:
    """The hosts of the repositories a failed answer's builds declare in their settings (a plugin of
    `pluginManagement`), the hosts a preventive request names (`egress`); the runner no longer opens them by itself."""
    from urllib.parse import urlsplit
    found = set()
    for line in (answer.get("stdout") or "").split("\n"):
        try:
            record = json.loads(line[1:]) if line.startswith(SEPARATOR) else {}
        except ValueError:
            continue
        if record.get("kind") == "build":
            found |= {urlsplit(url).hostname for url in record.get("repositories") or ()}
    return sorted(found - {None})


def asked_jdk(said: str, stated=()) -> tuple[dict, dict | None] | None:
    """The JDK a build Gradle could not run on a JVM older than one of its dependencies needs (`ASKS` in `said`):
    the newest the project states at or above that version, else the version Gradle names, with a
    `jdk_from_build_error` gap; None when Gradle asked for nothing."""
    found = ASKS.search(said or "")
    return preparation.jdk_named(int(found.group(1)), found.group(), stated, "Gradle") if found else None


def _name(build: str | None, path: str) -> str:
    """A project's identity path: in an included build, prefixed by the build's name."""
    return path if build is None else f":{build}{'' if path == ':' else path}"


def read(context: FactContext, commands: list[NativeCommand], results: list[CommandResult]) -> FactResult | None:
    from daodan.core.premap import jvm_files

    units, workspaces, toolchains, packages, gaps, seen, version, registries = {}, [], [], [], [], set(), None, {}
    headers = getattr(getattr(context, "inventory", None), "headers", {})
    starts, uses, answered, subprojects, resources = [], {}, set(), {}, set()
    for command, result in zip(commands, results):
        if command["cwd"] in resources:  # a build among a configured project's resources: data of that project
            answered.add(command["cwd"])
            continue
        if command["cwd"] in subprojects:  # a project of a build an earlier command printed: that build's answer
            if subprojects[command["cwd"]] in answered:
                answered.add(command["cwd"])
            continue
        if command["cwd"] in answered:  # an included build an earlier command configured: that answer is its own
            continue
        root = result.get("root") or "/"
        # Two builds of one repository both have `:app`, and two nested builds can share a name (every buildSrc is
        # `buildSrc`): a unit is held by its build's root and its path there, which a project's record reaches by its
        # build file.
        owners = {}

        def rel(path: str) -> str | None:
            value = posixpath.relpath(posixpath.normpath(path), root)
            return None if value.startswith("..") else value

        try:
            records = [json.loads(line[1:]) for line in (result["stdout"] or "").split("\n")
                       if line.startswith(SEPARATOR)]
        except ValueError as error:
            gaps.append({"kind": "model_failed", "path": command["cwd"],
                         "detail": f"gradle model output unreadable: {error}"})
            continue
        builds, scripted = [r for r in records if r["kind"] == "build"], []
        detail = quoted(result["stderr"])[-400:]
        if not builds and command["cwd"] not in seen:  # one an earlier command printed is that command's build
            gaps.append({"kind": "model_failed", "path": command["cwd"], "detail": f"gradle settings: {detail}"})
            continue
        if result["returncode"] != 0:
            gaps.append({"kind": "model_partial", "path": command["cwd"],
                         "detail": f"gradle configure failed: the edges and Java targets are unknown: {detail}"})
        for build in builds:
            version = version or build["gradle"]
            build_root = rel(build["root"])
            subprojects.update({rel(project["dir"]): build_root for project in build["projects"]
                                if project["path"] != ":"})
            if build_root is not None:
                owners.update({project["buildFile"]: (build_root, project["path"]) for project in build["projects"]})
                scripted.append((build_root, [project["buildFile"] for project in build["projects"]
                                              if project["buildFileExists"]]))
            if build_root is None or build_root in seen:
                continue
            seen.add(build_root)
            members = []
            for project in build["projects"]:
                folder = rel(project["dir"])
                if folder is None:
                    continue
                members.append(folder)
                name = _name(build["name"] if build["nested"] else None, project["path"])
                key = (build_root, project["path"])
                units[key] = {"name": name, "kind": "gradle-project", "root": folder,
                              "manifest": rel(project["buildFile"]) if project["buildFileExists"] else None}
                if project["path"] == ":":
                    units[key]["display_name"] = build["name"]
                    units[key].update(jvm_files.wrapper(context, NAME, build_root, gaps))
                registries[key] = {origin(url) for url in build.get("repositories") or ()}
            settings = next((path for name in SETTINGS if (path := (PurePosixPath(build_root) / name).as_posix())
                             in headers), None)
            workspaces.append({"tool": "gradle", "root": build_root, "members": members,
                               **({"manifest": settings} if settings else {})})
        # A build Gradle configured answers for its Java targets: stated below, or none set. Configure on demand is off,
        # but Gradle configures an included build only where the root build needs it: one whose projects printed no
        # record was not configured. A build is matched by its build files, as its units are, and checked in every
        # command it appears in, its own command too.
        configured = {r["buildFile"] for r in records if r["kind"] == "project"}
        answered |= {build_root for build_root, files in scripted
                     if result["returncode"] == 0 and all(file in configured for file in files)}
        for project in (r for r in records if r["kind"] == "project"):
            resources |= {rel(folder) for folder in project.get("resourceBuilds") or ()} - {None}
            key = owners.get(project["buildFile"])
            unit, build_file = units.get(key), rel(project["buildFile"])
            if unit is not None and result["returncode"] == 0:
                # named as its unit is: a build read in its own command prints its projects as a root build's
                targets = [(key[0], path) for path in project["uses"]]
                uses[key] = [(to, units[to]["name"] if to in units else _name(project["build"], to[1]))
                             for to in targets]
            if unit is not None:
                registries[key] |= {origin(url) for url in project.get("repositories") or ()}
            applies = project.get("applies", ())
            plugin, task = next(((plugin, task) for plugin, task in STARTS if plugin in applies), (None, None))
            if plugin and unit is not None and build_file and result["returncode"] == 0:
                path = project["path"]
                start = {"root": unit["root"], "mode": "start", "runner": "gradle",
                         "argv": ["gradle", f"{'' if path == ':' else path}:{task}"],
                         "declared_in": f"{build_file}#plugins.{plugin}", "port": None, "needs_build": False}
                if plugin == COMPOSE:
                    start["surface"] = "desktop"
                elif plugin == "application" and (toolkit := next((one for one in TOOLKITS if one in applies), None)):
                    start |= {"surface": "desktop",
                              "reaches": {"chain": [build_file], "tech": TOOLKITS[toolkit], "import": toolkit}}
                if start not in starts:  # a build an earlier command configured in part prints it again
                    starts.append(start)
            for name in project.get("platforms") or () if build_file and result["returncode"] == 0 else ():
                item = {"ecosystem": "maven", "name": name, "declared_in": build_file, "role": "bom"}
                if item not in packages:
                    packages.append(item)
            for field, value in project["facts"].items():
                where = f"{build_file}#{field}"
                if not build_file or result["returncode"] != 0:
                    continue
                if value == "" and field in ANDROID:  # the Android plugin applies and its model gives no value
                    gaps.append({"kind": "toolchain_undeclared", "path": build_file, "detail": f"{where}: Gradle's"
                                 f" model of the Android plugin gives none: no {ANDROID[field][1]}* SDK package is"
                                 " installed for this project",
                                 "remedy": "Set this value in the build file to an API level or build-tools version "
                                           "the SDK manager installs: the plugin's model names no SDK package for it."})
                    continue
                item = {"tool": ANDROID.get(field, ("java",))[0], "version": str(value), "declared_in": where}
                if item not in toolchains:
                    toolchains.append(item)
    for key, found in registries.items():
        if found - {None}:
            units[key]["registries"] = sorted(found - {None})
    # A project it depends on is one of its own build, said by its name, or by its root when a project of another
    # build has that name too (`module_graph._read` refers to a unit the same way).
    named = Counter(unit["name"] for unit in units.values())
    for key, used in uses.items():
        units[key]["depends_on"] = [units[to]["root"] if to in units and named[name] > 1 else name
                                    for to, name in used]
    facts = {key: value for key, value in (("units", list(units.values())), ("workspace", workspaces),
                                           ("toolchains", toolchains), ("packages", packages),
                                           ("starts", starts)) if value}
    # a fixture's own projects (a build file below its settings) are that data too: no Gradle file there is a unit's
    files = getattr(getattr(context, "inventory", None), "files", ())
    data = {_folder(rel) for rel in files if PurePosixPath(rel).name in SETTINGS + BUILDS
            and any(inside(_folder(rel), folder) for folder in resources)}
    covers = {kind: sorted(folders) for kind, folders in (("toolchain_undeclared", answered),
                                                         ("model_unit_missing", data)) if folders}
    return {"facts": facts, "gaps": gaps, **({"covers": covers} if covers else {}),
            **({"version": version} if version else {})}
