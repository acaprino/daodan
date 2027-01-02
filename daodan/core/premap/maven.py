"""Source: Maven's own reactor, `help:effective-pom`, at each top folder holding a pom.xml.

`commands` describes, for Daodan's container, `mvn help:effective-pom` with the Maven Daodan carries: Maven builds
the reactor of the pom in that folder as a plain `mvn` would, profiles activated as their `activation` says,
parents and properties resolved, and prints every project of it after inheritance and interpolation. It reaches
the registries (the help plugin, parent poms, the build's extensions) and loads the build's extensions. `read`
turns each project into a `maven-module` unit named `groupId:artifactId`, rooted at the folder of its build
directory's parent, with its pom.xml as manifest, the reactor projects it depends on as edges, and its source
folders (the build's own and the ones a plugin's configuration names, `PLUGIN_SOURCES`), and as registries the
origins of the repositories and plugin repositories it resolves from (Central from the super POM, those the pom or a
parent declares), and what maven-compiler-plugin leaves out of each source folder it compiles (`compile_excludes`,
its `excludes` and `testExcludes`, each pattern relative to that folder). Each aggregator is a `maven` workspace
with its direct effective modules as members, including those from active profiles.
The dependencies it lists that the reactor does not build are its packages, without a version:
the effective pom's is the one after inheritance and interpolation (a parent's or a BOM's `dependencyManagement`, a
property), not the text the pom writes, which `jvm_files` states. A dependency whose version another pom of the
reactor writes (a parent's `dependencyManagement`), as the help plugin's `verbose` comments locate it, is one package
at that pom and the line of its version, `used_in` each module's pom and the line of its dependency's artifactId. The
effective pom leaves out a BOM that `dependencyManagement` imports and holds what it manages, each entry with the model
that wrote it: the import is a package with `role` `bom` and the release in force, at its line in the pom, only where the
model proves it (`jvm_files.imported`), and what the BOM manages is none. A BOM that is in force only at another release
than the pom writes is a `model_partial` gap with both. A pom.xml no reactor holds states nothing: Maven does not
build it.

A module whose effective pom's `build/plugins` holds a plugin of `STARTS` (the first one; a goal that needs a parameter,
`exec:java` and `javafx:run` their `mainClass`, only with it in the plugin's configuration, or in that of its execution
`default-cli`, the one Maven gives a goal run from the command line) is a `starts` entry `{root, mode, runner, argv,
declared_in, port, needs_build}` in its folder: `mvn -pl <groupId:artifactId> <goals>` on the reactor the command read
(`-f` its folder, relative, when that is not the module's), `declared_in` the module's pom and the plugin
(`pom.xml#build.plugins.spring-boot-maven-plugin`: the effective pom says the plugin applies, not which pom writes it).
The goals compile what they run (`spring-boot:run` forks the lifecycle to `test-compile` and `javafx:run` to
`process-classes`; `exec:java` forks none, so `compile` comes before it, as the plugin's documentation runs it): no build first, and no
port. `javafx:run` runs a JavaFX application, so its start is on the `desktop` surface.
"""
from __future__ import annotations

import posixpath
from pathlib import PurePosixPath
import xml.etree.ElementTree as ET

from daodan.core.analysis_services import CommandResult, FactContext, FactResult, NativeCommand, quoted

from daodan.core.premap.origins import origin
from daodan.core.paths import outermost
from daodan.formats import register

NAME, VERSION, RANK = "maven", "3.10.0", "model"  # `indexers/jvm.py` MAVEN
CACHE_KEYS = (
    "jvm-model-display-and-wrapper-v2",
    "maven-model-description-v2",
    "maven-managed-versions-v2",
    "maven-starts-v2",
    "maven-direct-modules-v1",
    "maven-imported-boms-v3",
)
MODEL_FACETS = ("units", "workspace", "packages", "starts")
DOWNLOAD = (("https://repo.maven.apache.org/maven2/org/apache/maven/apache-maven/3.10.0/apache-maven-3.10.0-bin.zip",
             "1f6d9909266510f039f59aa0e13dcd2c66da85f043e56276e41f2918f8bddaff"),)  # what the runner carries
FILE = "pom.xml"
# With what `mvn` reads in `.mvn` by itself (maven.apache.org/configure.html). A source folder is one of the snapshot's
# only when a file in it is (`source_roots`).
PROJECT_FILES = {"maven": (FILE, ".mvn/maven.config", ".mvn/jvm.config", ".mvn/extensions.xml"),
                 "java": register.sources("java"), "kotlin": register.sources("kotlin")}
HELP = "org.apache.maven.plugins:maven-help-plugin:3.5.1:effective-pom"
# `verbose`: each element with the pom and line it comes from, as a comment (the help plugin's InputLocation).
# `disableGlobalModelCache`: Maven 3.9.0 to 3.10.1 read the pom of a build extension first, without lines, and give the
# project the BOM they imported then (`DefaultArtifactDescriptorReader`, `DefaultProjectBuilder`). Maven 3.10.2 keeps the
# two apart (`ModelCacheTag.IMPORT_WITH_LOCATIONS`), and 4 ignores the property.
SCRIPT = (f'o=$(mktemp) && mvn -B -ntp -q {HELP} -Dverbose '
          '-Dmaven.defaultProjectBuilder.disableGlobalModelCache=true -Doutput="$o" >&2 && cat "$o"')
NS = "{http://maven.apache.org/POM/4.0.0}"
# Where a plugin's configuration names the folders it compiles: kotlin-maven-plugin, build-helper-maven-plugin.
PLUGIN_SOURCES = (("sourceDirs", "sourceDir"), ("sources", "source"))
REPOSITORIES = (("repositories", "repository"), ("pluginRepositories", "pluginRepository"))
# What maven-compiler-plugin leaves out of the folder it compiles, its patterns relative to that folder.
EXCLUDES = (("excludes", "exclude", "sourceDirectory"), ("testExcludes", "testExclude", "testSourceDirectory"))
# The plugins whose goal starts a module, with the goals the command runs and the parameter of the plugin's configuration
# the goal needs (None: none); the first one a module's build holds wins. `javafx:run` before `exec:java`, which starts
# the class without JavaFX's modules.
JAVAFX = "javafx-maven-plugin"
STARTS = (("spring-boot-maven-plugin", ("spring-boot:run",), None),
          (JAVAFX, ("javafx:run",), "mainClass"),
          ("exec-maven-plugin", ("compile", "exec:java"), "mainClass"))


def _folder(rel: str) -> str:
    return PurePosixPath(rel).parent.as_posix() if "/" in rel else "."


def commands(context: FactContext) -> list[NativeCommand] | None:
    folders = sorted({_folder(rel) for rel in context.inventory.files if PurePosixPath(rel).name == FILE},
                     key=lambda f: (f.count("/"), f))
    tops = outermost(folders)
    return [{"tool": "maven", "argv": ["sh", "-c", SCRIPT], "cwd": top, "env": {"MAVEN_OPTS": "-Xmx512m"},
             "phase": "prepare"} for top in tops] or None


def _text(node, path: str) -> str | None:
    found = node.find(path)
    return found.text.strip() if found is not None and found.text else None


def _parameter(plugin, name: str) -> str | None:
    """A parameter of `plugin` for a goal the command line runs: its configuration, else its execution `default-cli`."""
    return _text(plugin, f"{NS}configuration/{NS}{name}") or next(
        (_text(one, f"{NS}configuration/{NS}{name}") for one in plugin.iterfind(f"{NS}executions/{NS}execution")
         if _text(one, f"{NS}id") == "default-cli"), None)


def model_id(project) -> str:
    """`groupId:artifactId:version`, as the help plugin's `verbose` comments name the pom an element comes from."""
    return ":".join(str(_text(project, f"{NS}{tag}")) for tag in ("groupId", "artifactId", "version"))


def _location(node, tag: str) -> tuple[str | None, int | None]:
    """The pom (its model id) and line the `verbose` comment after `node`'s child `tag` names: the help plugin's
    `<!-- g:a:v, line N -->`, plain text it writes, read by its last `, line `; (None, None) for none."""
    children = list(node)
    for child, after in zip(children, children[1:]):
        if child.tag == f"{NS}{tag}" and after.tag is ET.Comment:
            model, _, line = (after.text or "").strip().rpartition(", line ")
            return (model, int(line)) if model and line.isdigit() else (None, None)
    return None, None


def read(context: FactContext, commands: list[NativeCommand], results: list[CommandResult]) -> FactResult | None:
    from daodan.core.premap import jvm_files

    units, workspaces, packages, gaps, seen_pkgs, central, starts, answered = [], [], [], [], set(), {}, [], []
    seen_roots: set[str] = set()
    pom_folders = {_folder(p) for p in getattr(getattr(context, "inventory", None), "files", ())
                   if PurePosixPath(p).name == FILE}
    for command, result in zip(commands, results):
        root = result.get("root") or "/"
        text = result["stdout"] or ""
        if result["returncode"] != 0 or "<project" not in text:
            gaps.append({"kind": "model_failed", "path": command["cwd"],
                         "detail": f"mvn help:effective-pom: {quoted(result['stderr'] or text)[-300:]}"})
            continue
        try:
            tree = ET.fromstring(text[text.index("<"):], ET.XMLParser(target=ET.TreeBuilder(insert_comments=True)))
        except (ET.ParseError, ValueError) as error:
            gaps.append({"kind": "model_failed", "path": command["cwd"],
                         "detail": f"mvn help:effective-pom invalid XML: {error}"})
            continue
        projects = [tree] if tree.tag == f"{NS}project" else tree.findall(f"{NS}project")

        def rel(path: str | None) -> str | None:
            if not path:
                return None
            value = posixpath.relpath(posixpath.normpath(path), root)
            return None if value.startswith("..") else value

        raw_projects = []
        for project in projects:
            key = f"{_text(project, f'{NS}groupId')}:{_text(project, f'{NS}artifactId')}"
            build_dir = _text(project, f"{NS}build/{NS}directory") or ""
            raw_projects.append((project, key, rel(posixpath.dirname(build_dir)) if build_dir else None))
        direct_candidates = {cand for _, _, cand in raw_projects if cand is not None}

        def project_folder(candidate: str | None) -> str | None:
            if candidate is None or not pom_folders or candidate in pom_folders:
                return candidate
            cur = candidate
            while cur != ".":
                cur = _folder(cur)
                if cur in pom_folders and cur not in direct_candidates:
                    return cur
            return candidate

        found = {}
        for project, key, candidate in raw_projects:
            folder = project_folder(candidate)
            if folder is not None:
                found[key] = (project, folder)
        folders = {folder for _, folder in found.values()}
        built = {model_id(project) for project, _ in found.values()}  # Maven takes another release from a registry
        for key, (project, folder) in found.items():
            if folder in seen_roots:
                continue
            seen_roots.add(folder)
            manifest = posixpath.join(folder, FILE).removeprefix("./")
            # Maven has already folded active profiles into the direct <modules> of each effective POM.
            members = set()
            for module in project.iterfind(f"{NS}modules/{NS}module"):
                path = (module.text or "").strip().replace("\\", "/")
                member = posixpath.normpath(posixpath.join(folder, path))
                if posixpath.basename(member) == FILE:
                    member = _folder(member)
                if member in folders and member != folder:
                    members.add(member)
                else:
                    gaps.append({"kind": "model_partial", "path": manifest,
                                 "detail": "An effective Maven module has no distinct project in the reactor.",
                                 "remedy": "Check the module path and the effective build directory."})
            if members:
                workspaces.append({"tool": "maven", "root": folder, "members": sorted(members)})
            sources = [rel(_text(project, f"{NS}build/{NS}{tag}"))
                       for tag in ("sourceDirectory", "testSourceDirectory")]
            plugin_nodes = project.findall(f"{NS}build/{NS}plugins/{NS}plugin")
            excludes = {}
            plugins = {}
            for plugin in plugin_nodes:
                artifact_id = _text(plugin, f"{NS}artifactId")
                if artifact_id is not None:
                    plugins[artifact_id] = plugin
                sources += [rel((node.text or "").strip()) for held, tag in PLUGIN_SOURCES
                            for node in plugin.iterfind(f".//{NS}{held}/{NS}{tag}")]
                if artifact_id != "maven-compiler-plugin":
                    continue
                for held, tag, where in EXCLUDES:  # the plugin's configuration and its executions'
                    compiled = rel(_text(project, f"{NS}build/{NS}{where}"))
                    patterns = {(node.text or "").strip() for node in plugin.iterfind(f".//{NS}{held}/{NS}{tag}")}
                    if compiled and patterns - {""}:
                        excludes.setdefault(compiled, set()).update(patterns - {""})
            registries = {origin(_text(repository, f"{NS}url")) for held, tag in REPOSITORIES
                          for repository in project.findall(f"{NS}{held}/{NS}{tag}")} - {None}
            dep_nodes: dict[str, ET.Element] = {}
            for dep in project.findall(f"{NS}dependencies/{NS}dependency"):
                gid, aid = _text(dep, f"{NS}groupId"), _text(dep, f"{NS}artifactId")
                if gid and aid:
                    dep_nodes.setdefault(f"{gid}:{aid}", dep)
            inner = set()  # what Maven takes from the reactor: at the release of that project, or for a range (`ProjectSorter`)
            for coord in set(dep_nodes) & set(found):
                release = _text(dep_nodes[coord], f"{NS}version")
                if not release or release[0] in "[(" or f"{coord}:{release}" in built:
                    inner.add(coord)
            for coord in sorted(set(dep_nodes) - inner):
                node = dep_nodes[coord]
                model, line = _location(node, "version")
                coordinate, _, release = (model or "").rpartition(":")
                written = found.get(coordinate)
                # another reactor pom writes the version; a mark has that pom's own as it writes it (`ModelProblemUtils.toId`)
                if written is not None and written[0] is not project and (model in built or "$" in release):
                    where = f"{posixpath.join(written[1], FILE).removeprefix('./')}#L{line}"
                    used, at = _location(node, "artifactId")
                    fact = central.setdefault((coord.casefold(), where), {
                        "ecosystem": "maven", "name": coord, "declared_in": where, "used_in": []})
                    use = f"{manifest}#L{at}" if used == model_id(project) and at else manifest
                    if use not in fact["used_in"]:
                        fact["used_in"].append(use)
                elif (coord.casefold(), manifest) not in seen_pkgs:
                    seen_pkgs.add((coord.casefold(), manifest))
                    packages.append({"ecosystem": "maven", "name": coord, "declared_in": manifest})
            models: dict[str, set[str]] = {}
            for dep in project.iterfind(f"{NS}dependencyManagement/{NS}dependencies/{NS}dependency"):
                coordinate, _, release = (_location(dep, "version")[0] or "").rpartition(":")
                models.setdefault(coordinate, set()).add(release)
            if models:  # an import leaves at least a managed version
                properties = {node.tag.removeprefix(NS): (node.text or "").strip()
                              for node in project.iterfind(f"{NS}properties/*") if isinstance(node.tag, str)}
                parent = project.find(f"{NS}parent")
                boms, whole, replaced = jvm_files.imported(context, manifest, jvm_files.values(
                    properties, model_id(project).split(":"), model_id(parent).split(":") if parent is not None else ()), models)
                packages += [bom for bom in boms if f"{bom['name']}:{bom['version']}" not in built]
                if boms and whole:
                    answered.append(manifest)
                gaps += [{"kind": "model_partial", "path": manifest, "cause": "another release of an imported BOM",
                          "detail": f"Maven takes the versions of {coord} from release {', '.join(sorted(models[coord]))}, "
                                    f"not from {version}, which this POM writes.",
                          "remedy": "Check the options in .mvn, the active profiles and the BOMs that other BOMs import."}
                         for coord, version in replaced.items()]
            for artifact, goals, needs in STARTS:
                plugin = plugins.get(artifact)
                if plugin is None or (needs and not _parameter(plugin, needs)):
                    continue
                if artifact == JAVAFX and _text(plugin, f"{NS}groupId") != "org.openjfx":
                    continue  # JavaFX 8's plugin of the same name (`com.zenjava`), with other goals
                reactor = posixpath.normpath(command["cwd"])
                starts.append({"root": folder, "mode": "start", "runner": "mvn",
                               "argv": ["mvn", *(["-f", posixpath.relpath(reactor, folder)] if reactor != folder else []),
                                        "-pl", key, *goals],
                               "declared_in": f"{manifest}#build.plugins.{artifact}", "port": None, "needs_build": False,
                               **({"surface": "desktop"} if artifact == JAVAFX else {})})
                break
            description = _text(project, f"{NS}description")
            units.append({"name": key, "kind": "maven-module", "root": folder,
                          "display_name": _text(project, f"{NS}artifactId"),
                          **({"description": description[:200]} if description else {}),
                          "manifest": manifest,
                          **jvm_files.wrapper(context, NAME, folder, gaps),
                          "source_roots": sorted({s for s in sources if s and s in context.inventory.directories}),
                          "depends_on": sorted(inner - {key}),
                          **({"registries": sorted(registries)} if registries else {}),
                          **({"compile_excludes": {compiled: sorted(patterns) for compiled, patterns in sorted(
                              excludes.items())}} if excludes else {})})
    workspaces.sort(key=lambda workspace: workspace["root"])
    packages += [{**fact, "used_in": sorted(fact["used_in"])} for fact in central.values()]
    facts = {key: value for key, value in (("units", units), ("workspace", workspaces),
                                           ("packages", packages), ("starts", starts)) if value}
    return {"facts": facts, "gaps": gaps, **({"covers": {"manifest_partial": answered}} if answered else {})}
