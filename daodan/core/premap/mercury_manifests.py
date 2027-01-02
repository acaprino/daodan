"""Mercury declarations on Daodan's verified snapshot. Build models remain authoritative in Kiri.

The stack scan supplies tool files and structured manifests. Without that scan, read the same literal
fields here so a fast pre-map can still prepare the correct toolchain. Never evaluate build scripts.
"""
from __future__ import annotations

import ast
import configparser
import json
from pathlib import PurePosixPath
import re
import tomllib

from daodan.core import build_units, mercury, python_manifests
from daodan.core.analysis_services import FactContext, FactResult
from daodan.core.manifest_syntax import tree
from daodan.core.paths import is_template_path
from daodan.core.premap import compose, npm_lock, shell, stack_packages
from daodan.core.premap.mercury_readers import _tool
from daodan.core.premap.module_graph import IMAGE_DIGEST, declared_image, tag_and_digest
from daodan.formats import detection

NAME, VERSION, RANK = "mercury-manifests", "daodan/premap/v5", "reader"

# Composer's platform packages (php, hhvm, ext-*, lib-*, composer, composer-plugin-api, composer-runtime-api): what the
# PHP running the project has, never downloaded, so no package; `php` is a toolchain where the file states it. Composer's
# own definition, `PlatformRepository::PLATFORM_PACKAGE_REGEX` (src/Composer/Repository/PlatformRepository.php), on a
# package name: an identifier, no grammar. `[a-z0-9](?:[_.-]?[a-z0-9]+)*` is written `[a-z0-9]+(?:[_.-][a-z0-9]+)*`: the
# same names, without the backtracking that made a long name in a project's composer.json take minutes. `re.ASCII` and
# `\Z` are PHP's `iD` flags: no Unicode case folding (`ext-ſ`), no match before a final newline.
COMPOSER_PLATFORM = re.compile(r"^(?:php(?:-64bit|-ipv6|-zts|-debug)?|hhvm|(?:ext|lib)-[a-z0-9]+(?:[_.-][a-z0-9]+)*"
                               r"|composer(?:-(?:plugin|runtime)-api)?)\Z", re.IGNORECASE | re.ASCII)
DOCKER_RUNTIMES = {"node": "node", "python": "python", "golang": "go", "rust": "rust", "ruby": "ruby",
                   "openjdk": "java", "eclipse-temurin": "java", "amazoncorretto": "java", "maven": "maven",
                   "gradle": "gradle"}

# Tags are identifiers already extracted by the corresponding parser.
TAG_VERSION = re.compile(r"\d+(?:\.\d+)*\w*", re.ASCII)
TAG_HASH = re.compile(r"[a-f0-9]{7,40}")  # a tag like a commit hash has no version


# The Dev Container images' tags: `<image version>-<language version>[-<OS>]` or `<language version>[-<OS>]`
# (devcontainers/images, src/*/README.md: e.g. `3.1.9-11-bookworm` is image 3.1.9 with Java 11, `25-trixie`).
DEV_CONTAINERS = {
    "mcr.microsoft.com/devcontainers/java": "java",
    "mcr.microsoft.com/devcontainers/python": "python",
    "mcr.microsoft.com/devcontainers/go": "go",
    "mcr.microsoft.com/devcontainers/rust": "rust",
    "mcr.microsoft.com/devcontainers/dotnet": "dotnet",
    "mcr.microsoft.com/devcontainers/javascript-node": "node",
    "mcr.microsoft.com/devcontainers/typescript-node": "node",
}
NUMBER = re.compile(r"\d+(?:\.\d+)*", re.ASCII)


def _image_version(tag: str, name: str = "") -> str:
    """The version an image tag holds, else the tag as written (`alpine`, `lts`): no version, which the
    preparation names as one it cannot install. A Dev Container image's is its language's (`DEV_CONTAINERS`)."""
    numbers = [part for part in tag.split("-") if NUMBER.fullmatch(part)]
    if name in DEV_CONTAINERS and 0 < len(numbers) <= 2:
        return numbers[-1]
    if TAG_HASH.fullmatch(tag) and not tag.isdigit():
        return tag
    version = (tag[1:] if tag.startswith(("v", "V")) else tag).split("-")[0]
    return version if TAG_VERSION.fullmatch(version) else tag


def _runtime(reference):
    """The language or build tool an image is for, whatever its tag says."""
    key = declared_image(reference)
    return DOCKER_RUNTIMES.get(key, DEV_CONTAINERS.get(key))


def image_toolchain(reference, path):
    """Only literal tags establish a runtime. A digest or registry port does not name one."""
    if not isinstance(reference, str) or "://" in reference:
        return None
    tag = reference.partition("@")[0].rsplit("/", 1)[-1].partition(":")[2]
    runtime = _runtime(reference)
    if runtime and tag and mercury.VERSION.fullmatch(tag):
        return {"tool": runtime, "declared_in": path, "version": _image_version(tag, declared_image(reference))}
    return None


# The official Features that install a language, each with the name of its tool. Their `version` option is its release
# (devcontainers/features, `src/<name>/devcontainer-feature.json`, where no field says which language a Feature installs).
# The options of any other Feature are its author's.
FEATURES = "ghcr.io/devcontainers/features/"
FEATURE_RUNTIMES = {FEATURES + name: name for name in ("dotnet", "go", "java", "node", "php", "python", "ruby", "rust")}
# Their names before they had a registry, which the CLI still takes (devcontainers/cli, `getBackwardCompatibleFeatureId`).
FEATURE_RUNTIMES |= {"golang": "go", **{name: name for name in ("dotnet", "java", "node", "python", "ruby", "rust")}}
RELEASE = re.compile(r"\d[\w.+-]*", re.ASCII)  # the value of an option, an identifier


def feature_toolchain(reference, options, path):
    """The release an official Feature installs. A string in place of the options is `version`, and the name has no case
    (devcontainers/spec, `devcontainer-features.md`). A word (`lts`, `latest`, `none`, `os-provided`) names no release."""
    tool = FEATURE_RUNTIMES.get(reference.lower().partition("@")[0].partition(":")[0])
    stated = options.get("version") if isinstance(options, dict) else options
    if tool and isinstance(stated, str):
        version = stated.strip().removeprefix("v")
        if tool == "java":  # a release and its vendor, as SDKMAN writes them (`21-oracle`)
            version = version.partition("-")[0]
        if RELEASE.fullmatch(version):
            return {"tool": tool, "declared_in": path, "version": version}
    return None


def image_toolchains(bases, copied, path):
    """The runtimes the images of a Dockerfile give. Its code runs on the images it starts from: one it only copies from
    gives a tool that none of them is for, never a second version of one."""
    based = {_runtime(reference) for reference in bases}
    used = [*bases, *(reference for reference in copied if _runtime(reference) not in based)]
    return [tool for reference in used if (tool := image_toolchain(reference, path))]


# The backends with which mise installs a command-line tool from the registry of a package manager, by the ecosystem of its
# names (mise.jdx.dev/dev-tools/backends at 2026.11.8). The others name no package of a registry: release files, plugins,
# conda's packages, which no ecosystem here has, the repository of `spm:` and the program of a module that `go:` builds.
MISE_PACKAGES = {"npm": "npm", "pypi": "pypi", "pipx": "pypi", "cargo": "crates", "gem": "rubygems", "dotnet": "nuget"}
MISE_REGISTRIES = {"registry_url", "source"}  # the options of `pypi:` and `gem:` for a registry that is not the public one


def _mise_request(eco, version):
    """What mise asks of the registry, as a manifest of the ecosystem says it: one or two numbers start the release it
    takes, three are that one, which Cargo reads in a manifest as any later compatible one."""
    if NUMBER.fullmatch(version) and version.count(".") < 2:
        return f"{version}.*"
    return f"={version}" if eco == "crates" and version[:1].isdigit() else version


EARTHFILE = "Earthfile"  # the only name of the file of Earthly, in any folder
PROJECT_FILES = {
    None: (".prototools", "conanfile.py", "conanfile.txt", EARTHFILE),
    "github.actions": ("action.yml", "action.yaml"),
    "asdf": ".tool-versions",
    "bazel": ".bazelversion",
    "bundler": "Gemfile",
    "bunsh": (".bun-version", "bun.lock", "bun.lockb"),
    "cargo": "Cargo.toml",
    "dart": ("pubspec.yaml", "pubspec.yml"),
    "deno": ("deno.json", "deno.jsonc", "deno.lock"),
    "devcontainers": (".devcontainer.json", ".devcontainer/devcontainer.json",
                      r"/(?:^|/)\.devcontainer/[^/]+/devcontainer\.json$/"),
    "docker": (r"/(?:^|/|\.)(?:[Dd]ocker|[Cc]ontainer)file$/", r"/(?:^|/)(?:[Dd]ocker|[Cc]ontainer)file[^/]*$/"),
    "docker-compose": r"/(?:^|/)(?:docker-)?compose[^/]*\.ya?ml$/",
    "dotnet": ("*.csproj", "*.fsproj", "*.sqlproj", "*.vbproj", "*.props", "*.targets", "global.json",
               "dotnet-tools.json", ".config/dotnet-tools.json"),
    "golang": "go.mod",
    "gradle": ("*.gradle", "*.gradle.kts", "*.versions.toml", "gradle.properties", "versions.lock", "versions.props",
               "gradle/wrapper/gradle-wrapper.properties", r"/(?:^|/)gradle/.+\.toml$/", r"/(?:^|/)buildSrc/.+\.kt$/"),
    "maven": ("pom.xml", "*.pom.xml", "pom.template.xml", ".mvn/extensions.xml",
              ".mvn/wrapper/maven-wrapper.properties"),
    "mise": ("mise.toml", "mise.*.toml", ".mise.toml", ".mise.*.toml", ".rtx.toml", ".rtx.*.toml", ".mise/config.toml",
             ".config/mise/conf.d/", r"/(?:^|/)\.?mise/config(?:\.[^/]+)?\.toml$/"),
    "mix": "mix.exs",
    "nodejs": ".node-version",
    "npm": "package.json",
    "nvm": ".nvmrc",
    "opentofu": "*.tofu",
    "phpcomposer": "*composer.json",
    "pip": r"/(?:^|/)[\w-]*requirements(?:[-._]\w+)?\.(?:txt|pip)$/",
    "pipenv": "Pipfile",
    "pnpm": "pnpm-workspace.yaml",
    "python": (".python-version", "pyproject.toml", "setup.cfg", "setup.py"),
    "rubyenv": ".ruby-version",
    "rust": ("rust-toolchain", "rust-toolchain.toml"),
    "sbt": ("*.sbt", "project/build.properties", r"/(?:^|/)project/[^/]*\.scala$/"),
    "swiftpm": "Package.swift",
    "terraform": ("*.tf", ".terraform-version"),
    "terragrunt": ".terragrunt-version",
    "yarn": "yarn.lock",
}


VERSIONS = {".python-version": "python", ".node-version": "node", ".nvmrc": "node", ".ruby-version": "ruby",
            ".bun-version": "bun", ".terraform-version": "terraform", ".bazelversion": "bazel",
            ".terragrunt-version": "terragrunt"}
_table = build_units._table


def stack_inputs(stack):
    return [stack.get("package_source"), stack_packages._facts(stack).get("toolchains", []), _scanned(stack)]


def _deno(doc):
    """Import maps and literal executable operands only. Never persist commands, URLs or task arguments."""
    imports = [_table(doc.get("imports")), *_table(doc.get("scopes")).values()]
    for group in imports:
        yield from _table(group).values()
    for task in _table(doc.get("tasks")).values():
        script = _table(task).get("command") if isinstance(task, dict) else task
        if not isinstance(script, str):
            continue
        for _, args in shell.commands(script) or ():
            if args[:2] in (["deno", "run"], ["deno", "install"], ["deno", "add"]):
                for arg in args[2:]:
                    if not arg.startswith("-"):
                        yield arg
                        if args[1] == "run":
                            break


def _conan(name, text):
    """Conan inspect loads a recipe. Only literal references can be read outside Kiri."""
    sections = {"requires", "tool_requires", "build_requires", "test_requires"}
    if name.endswith(".txt"):
        doc = configparser.ConfigParser(allow_no_value=True, interpolation=None, delimiters=("=",))
        doc.optionxform = str
        doc.read_string(text)
        for key in doc.sections():
            if key in sections:
                yield from doc[key]
        return
    for cls in ast.parse(text).body:
        if not isinstance(cls, ast.ClassDef) or not any(
                getattr(base, "id", getattr(base, "attr", "")) == "ConanFile" for base in cls.bases):
            continue
        for node in cls.body:
            if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id in sections for t in node.targets):
                for value in getattr(node.value, "elts", (node.value,)):
                    if isinstance(value, ast.Constant):
                        yield value.value
            if isinstance(node, ast.FunctionDef) and node.name in ("requirements", "build_requirements"):
                for call in ast.walk(node):
                    if (isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute)
                            and isinstance(call.func.value, ast.Name) and call.func.value.id == "self"
                            and call.func.attr in sections and call.args and isinstance(call.args[0], ast.Constant)):
                        yield call.args[0].value


def _names_dockerfile(name):
    """Whether the name is one of a Dockerfile, which can go on in any way: Mercury's own rule (`dockerfileNames` in
    mercury/src/managerFiles.ts)."""
    name = name.lower()
    return name.endswith((".dockerfile", ".containerfile")) or (
        name.startswith(("dockerfile", "containerfile")) and not name.endswith(".dockerignore"))


def _about_dockerfile(name):
    """Whether the extension is that of a program, a text or data, as in `Dockerfile.md`: what no parser takes there is a
    file about a Dockerfile, as for Mercury (`isAboutOne`). What Linguist calls markup can be the template of one."""
    languages = detection.linguist_name(PurePosixPath(name))
    return bool(languages) and not any(
        language == "Dockerfile" or detection.linguist_type(language) == "markup" for language in languages)


def _dockerfile(name, text, kind):
    """The text of a node of a Dockerfile and its instructions of `kind`: none for a file about one that the grammar
    refuses."""
    try:
        root, said, picked = tree("dockerfile", text + "\n")
    except ValueError:
        if _about_dockerfile(name):
            return None, ()
        raise
    return said, picked(root, (kind,))


def _scanned(stack):
    """The images Mercury's parsers read in each file, as references: those of its `FROM` and, apart, those it only copies
    from, whose declaration names the instruction. None for a Dockerfile they refuse, as BuildKit does. None without a
    scan."""
    from daodan.core import stack_recognition
    if not stack_packages.scanned(stack):
        return None
    found = {}
    for row in stack_packages.declarations(stack):
        if row["ecosystem"] == "docker":
            tag, _ = tag_and_digest(row.get("version", ""))
            found.setdefault(row["declared_in"], ([], []))["group" in row].append(row["name"] + (tag and f":{tag}"))
    for gap in stack.get("gaps", ()):
        if (gap["kind"] == "model_partial" and gap.get("source") == stack_recognition.HOST_SOURCE
                and _names_dockerfile(PurePosixPath(gap["path"]).name)):
            found[gap["path"]] = None
    return found


def _unscanned(name):
    """Whether this reader takes the images of the file also after a scan, whose parsers do not."""
    return name == EARTHFILE or compose.is_compose_file(name)


def _images(path, name, text):
    if compose.is_compose_file(name):
        services, _ = compose.file_services(path, text)
        for service in services:
            yield service.get("image")
    elif name == EARTHFILE:
        # Earthly takes a word with a `+` for a target and any other for an image (its `Converter.From`). An `ARG` stays, as
        # in a Dockerfile below: here each target has its own, and its callers give them. Earthly's parser does not serve
        # here (EarthBuild v0.8.20): its Go package is under `internal/`, and the hidden `earth debug ast`, for its
        # developers only, takes the whole program in a container, which a fast scan has not.
        root, said, picked = tree("earthfile", text + "\n")
        for instruction in picked(root, ("from_command", "pull")):
            for word in instruction.named_children:
                if word.type in ("image_spec", "string") and said(word) != "scratch" and "+" not in said(word):
                    yield said(word).strip('"')
    else:
        # BuildKit resolves ARGs and stages in Kiri. Keep only literal external FROMs on a fast scan.
        said, instructions = _dockerfile(name, text, "from_instruction")
        stages = {"scratch"}
        for instruction in instructions:
            for child in instruction.named_children:
                if child.type == "image_spec" and said(child).casefold() not in stages:
                    yield said(child)
                if child.type == "image_alias":
                    stages.add(said(child).casefold())


def _syntax_tools(lang, text):
    root, said, picked = tree(lang, text + "\n")
    if lang == "gomod":
        for node in root.named_children:
            if node.type in {"go_directive", "toolchain_directive"} and node.named_children:
                version = said(node.named_children[0]).removeprefix("go")
                if version != "default":
                    yield "go", version
    elif lang == "terraform":
        for block in picked(root, ("block",)):
            if not block.named_children or said(block.named_children[0]) != "terraform":
                continue
            for body in block.named_children:
                for attr in body.named_children:
                    if attr.type == "attribute" and said(attr.named_children[0]) == "required_version":
                        for value in picked(attr, ("string_lit",)):
                            yield "terraform", json.loads(said(value))
    elif lang == "scala":
        for expr in picked(root, ("infix_expression",)):
            left, op, right = (expr.child_by_field_name(key) for key in ("left", "operator", "right"))
            if not all((left, op, right)) or said(op) != ":=" or right.type != "string":
                continue
            key = left.child_by_field_name("right") or left
            if said(key) == "scalaVersion":
                yield "scala", json.loads(said(right))


def _constraints(context, path, name, text):
    inventory = context.inventory
    if name in VERSIONS or name == "rust-toolchain" and not text.lstrip().startswith("["):
        for line in text.splitlines():
            if value := line.partition("#")[0].strip():
                yield VERSIONS.get(name, "rust"), value
    elif name == ".tool-versions":
        # asdf's file format is whitespace-separated, with # comments and ordered fallback versions.
        for line in text.splitlines():
            fields = line.partition("#")[0].split()
            for version in fields[1:]:
                yield fields[0], version
    elif name == "package.json":
        doc = npm_lock.package_documents(context)[0][str(PurePosixPath(path).parent)]
        for field in ("engines", "volta"):
            yield from _table(doc.get(field)).items()
        manager = doc.get("packageManager")
        if isinstance(manager, str) and "@" in manager:
            key, version = manager.rsplit("@", 1)
            yield key, version
    elif name == "pyproject.toml":
        doc = python_manifests.document(inventory, path, text)
        yield "python", _table(doc.get("project")).get("requires-python")
        dep = _table(_table(_table(doc.get("tool")).get("poetry")).get("dependencies")).get("python")
        yield "python", _table(dep).get("version", dep)
    elif name == "Cargo.toml":
        doc = tomllib.loads(text)
        for owner in (doc, _table(doc.get("workspace"))):
            yield "rust", _table(owner.get("package")).get("rust-version")
    elif name == "Pipfile":
        requires = _table(tomllib.loads(text).get("requires"))
        for key in ("python_version", "python_full_version"):
            yield "python", requires.get(key)
    elif name.startswith("rust-toolchain"):
        yield "rust", _table(tomllib.loads(text).get("toolchain")).get("channel")
    elif name == ".prototools" or name.endswith(".toml"):
        doc = tomllib.loads(text)
        for key, value in (doc if name == ".prototools" else _table(doc.get("tools"))).items():
            for item in value if isinstance(value, list) else [value]:
                if not MISE_REGISTRIES & _table(item).keys():
                    yield key, _table(item).get("version", item)
    elif name in ("pubspec.yaml", "pubspec.yml"):
        env = _table(_table(build_units._yaml(text)).get("environment"))
        yield "dart", env.get("sdk")
        yield "flutter", env.get("flutter")
    elif name == "global.json":
        yield "dotnet", _table(build_units.jsonc(text).get("sdk")).get("version")
    elif name.endswith("composer.json"):
        doc = _table(json.loads(text))
        yield "php", _table(doc.get("require")).get("php")
        yield "php", _table(_table(doc.get("config")).get("platform")).get("php")


def run(context: FactContext) -> FactResult | None:
    from daodan.core import service_registry, stack_recognition
    inventory = context.inventory
    stack = getattr(context, "stack", {})
    known = {item["declared_in"] for item in stack_packages._facts(stack).get("toolchains", ())}
    scanned, unscanned = _scanned(stack), stack_recognition._left_out(context.store)
    tools, packages, gaps = {}, {}, []

    def tool(key, value):
        key = _tool(key)
        if isinstance(value, str) and mercury.TOOL.fullmatch(key) and mercury.CONSTRAINT.fullmatch(value.strip()):
            tools[key, value.strip(), path] = {"tool": key, "version": value.strip(), "declared_in": path}

    def package(eco, key, version, **fields):
        if not isinstance(key, str) or not key or (eco not in ("docker", "composer") and not mercury.NAME.fullmatch(key)):
            return
        if isinstance(version, str) and mercury.VERSION.fullmatch(version):
            fields["version"] = version
        packages[path, eco, key, fields.get("version")] = {
            "ecosystem": eco, "name": key, "declared_in": path, **fields}

    for path in inventory.files:
        name = PurePosixPath(path).name
        mise = name == ".tool-versions" or name.endswith(".toml") and (
            name.startswith(("mise.", ".mise.", ".rtx.")) or not {"mise", ".mise"}.isdisjoint(PurePosixPath(path).parts))
        try:
            if name == "dotnet-tools.json":
                doc = _table(build_units.jsonc(inventory.text(path)))
                for key, entry in _table(doc.get("tools")).items():
                    package("nuget", key, _table(entry).get("version"))
            elif name.endswith("composer.json") and name != "composer.json":
                # COMPOSER may select a non-default filename. Standard composer.json belongs to module_graph.
                doc = _table(json.loads(inventory.text(path)))
                for group in ("require", "require-dev"):
                    for key, value in _table(doc.get(group)).items():
                        if key == "php":
                            tool("php", value)
                        elif not COMPOSER_PLATFORM.match(key) and key.count("/") == 1:
                            vendor, library = key.split("/")
                            if mercury.NAME.fullmatch(vendor) and mercury.NAME.fullmatch(library):
                                package("composer", key, value, group=group)
            elif name in ("action.yml", "action.yaml"):
                from daodan.core.premap.mercury_ci import _actions
                doc = _table(build_units._yaml(inventory.text(path)))
                runs = _table(doc.get("runs"))
                if runs.get("using") == "composite":
                    for entry in _actions(path, {"jobs": {"composite": runs}}):
                        packages[path, entry["name"], entry["version"]] = entry
            elif name in ("deno.json", "deno.jsonc"):
                for ref in _deno(build_units.jsonc(inventory.text(path))):
                    if not isinstance(ref, str) or not ref.startswith(("jsr:", "npm:")):
                        continue
                    eco, _, spec = ref.partition(":")
                    parts = spec.split("/")
                    token = "/".join(parts[:2] if spec.startswith("@") else parts[:1])
                    key, sep, version = token.rpartition("@")
                    package(eco, key if key and sep else token, version if key and sep else None)
            elif name in ("conanfile.txt", "conanfile.py"):
                for ref in _conan(name, inventory.text(path)):
                    if isinstance(ref, str) and "/" in ref:
                        key, _, version = ref.partition("/")
                        package("conan", key, version.partition("@")[0].partition("#")[0])
            elif not is_template_path(path) and (_unscanned(name) or _names_dockerfile(name)):
                if scanned is None or _unscanned(name) or service_registry._is_excluded(path, unscanned):
                    images = [ref for ref in _images(path, name, inventory.text(path)) if isinstance(ref, str)], []
                    for ref in images[0]:
                        image, _, digest = ref.partition("@")
                        key = declared_image(ref)
                        if "://" in ref or not key or "$" in key:
                            continue
                        tag = image.rsplit("/", 1)[-1].partition(":")[2]
                        if not mercury.TOKEN.fullmatch(tag):
                            tag = ""
                        package("docker", key, tag, **({"digest": digest} if IMAGE_DIGEST.fullmatch(digest) else {}))
                # The scan has said whether the file is a Dockerfile, and its own declarations give the images
                # (`stack_packages`). This grammar refuses what BuildKit and Mercury's parser take (`ARG CI=`, `COPY --link`).
                elif (images := scanned.get(path, ([], []))) is None:
                    raise ValueError("no Dockerfile")
                for runtime in image_toolchains(*images, path):
                    tool(runtime["tool"], runtime["version"])
            elif name == "go.mod" or name.endswith((".tf", ".tofu", ".sbt")):
                lang = "gomod" if name == "go.mod" else "scala" if name.endswith(".sbt") else "terraform"
                for key, value in _syntax_tools(lang, inventory.text(path)):
                    tool(key, value)
            elif PurePosixPath(path).parts[-2:] == ("project", "build.properties"):
                from daodan.core.preparation.jvm import parse_properties
                values, _, _ = parse_properties(inventory.text(path))
                tool("sbt", values.get("sbt.version"))
            elif mise or path not in known and (name in VERSIONS or name in {
                    "package.json", "pyproject.toml", "Pipfile", "Cargo.toml", ".prototools",
                    "rust-toolchain", "rust-toolchain.toml", "pubspec.yaml", "pubspec.yml", "global.json"}
                    or name.endswith("composer.json")):
                for key, value in _constraints(context, path, name, "" if name == "package.json" else inventory.text(path)):
                    backend, colon, given = key.partition(":") if mise else (key, "", "")
                    if eco := MISE_PACKAGES.get(backend) if colon else None:
                        package(eco, given.partition("[")[0], _mise_request(eco, value) if isinstance(value, str) else None,
                                group="tools")
                    elif backend == "core" and colon:
                        tool(given, value)
                    elif path not in known:
                        tool(key, value)
        except (ValueError, SyntaxError, LookupError, OSError, RecursionError, configparser.Error, ImportError):
            gaps.append({"kind": "manifest_unreadable", "path": path,
                         "detail": "Mercury could not parse the declaration with the format parser.",
                         "remedy": "Check the manifest syntax and availability of its parser."})
    facts = {key: list(values.values()) for key, values in (("toolchains", tools), ("packages", packages)) if values}
    if facts or gaps:
        return {"facts": facts, "gaps": gaps}
