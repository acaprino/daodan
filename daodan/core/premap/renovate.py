"""Source: Renovate's local extraction, a separate program Daodan starts and reads (AGPL-3.0: no code of it here).

`commands` describes, for Daodan's container, one `renovate --platform=local --dry-run=extract` at the
project's root with the report written to stdout and the log silenced: every manager reports the files it
understands, and looks nothing up. `read` keeps, per package file, the toolchains only: the version-file
managers, the engine fields of manifests, the `go` and `requires-python` directives, the runtime a Dockerfile,
compose file or devcontainer starts from (the version its tag holds, `_image_version`), the constraints a file
writes (Poetry's `python`, Composer's `php`, pub's `dart`; a pub SDK, `flutter: {sdk: flutter}`, is the module graph's
toolchain and no package), and the packages that are the language or its build
tool (`PACKAGE_TOOLS`: TypeScript in a manifest, Scala and sbt in an sbt build, the Kotlin Gradle plugins). A
constraint is kept only when the file writes its value (Renovate derives `npm` from a lockfile's format and repeats
a root's `packageManager` on each member), a package only with a version (a pnpm `catalog:` reference has none: the
catalog states it). A wrapper's entry for itself is not a toolchain: the Maven wrapper gives Maven's version, not
its own. Each other package a file declares is a `packages` fact, with `version` the `currentValue` the file writes
at it (`WRITTEN_ELSEWHERE`), never resolved: each analyzer's build tool resolves it. A package whose version a
shared table writes (a pnpm or Yarn catalog, Cargo's `[workspace.dependencies]`) is one fact at the table's file, with
`used_in` the files whose dependency takes it (`catalog:`, `{ workspace = true }`; `_central`, `_uses`).

The local platform reads the project's own Renovate config whatever `requireConfig` says (its `initPlatform` answers
`optional`, over `ENV`'s `ignored`: lib/modules/platform/local/index.ts, lib/modules/platform/index.ts), and resolves
the presets it extends. One on a host the run does not reach (`github>…`, with the network blocked) ends the repository
before any file is read, and Renovate still exits 0 with an empty extraction: in `--dry-run=extract` only Renovate's
error handling gives the report's repository a `status` (`processResult`, lib/workers/repository/index.ts), so a
repository with one is a `model_failed` gap with its `problems` (`_ended`), never an empty answer
(measured: `benchmarks/project-model/results/renovate-network.json`). The hosts of the URLs those problems asked for
(`asked`) are the user's requests (`egress`); once one is approved, the runner runs the extraction again behind the
proxy that opens it (`container_runner.reach`).
"""
from __future__ import annotations

import json
from pathlib import PurePosixPath
import posixpath
import re
import tomllib
from urllib.parse import urlsplit

from jsonpointer import JsonPointer, resolve_pointer

from daodan.core.analysis_services import CommandResult, FactContext, FactResult, NativeCommand, quoted

from daodan.core import build_units, python_manifests
from daodan.core.premap import npm_lock
from daodan.core.premap.module_graph import declared_image
from daodan.core.premap.mercury_ci_files import ci_file
from daodan.core.premap.mercury_readers import _safe_include, _tool

NAME, VERSION, RANK = "renovate", "44.239.1", "reader"  # it reads declared files and runs no project code
CACHE_KEYS = (
    "npm-registry-aliases-v3",
    "separate-workflow-readers-v1",
    "cargo-renamed-crates-v1",
    "package-roles-v1",
    "package-tables-v1",
    "renovate-ended-v1",
    "renovate-preset-hosts-v1",
    "deno-tasks-v1",
)
# The report goes to stdout, the log to stderr: nothing else is printed on stdout.
ENV = {"LOG_LEVEL": "fatal", "LOG_FILE": "/dev/stderr", "LOG_FILE_LEVEL": "warn", "NO_COLOR": "1",
       "RENOVATE_ONBOARDING": "false", "RENOVATE_REQUIRE_CONFIG": "ignored", "RENOVATE_BASE_DIR": "/tmp/daodan-renovate"}
VERSION_MANAGERS = {"asdf", "mise", "proto", "nvm", "nodenv", "pyenv", "rust-toolchain", "gradle-wrapper",
                    "maven-wrapper", "bazelisk", "ruby-version", "bun-version", "terraform-version"}
TOOL_DEPTYPES = {"engines", "packageManager", "volta", "golang", "toolchain", "requires-python", "required_version"}
DENO_TASKS = {"tasks", "tasks.command"}  # a `deno.json` task, a string or an object (lib/modules/manager/deno/schema.ts)
WRAPPER_SELF = {"maven-wrapper", "gradle-wrapper"}  # a wrapper manager's entry for the wrapper itself, not the tool
# A package that a build downloads to manage or inherit others, not to compile with: its `role`, by the depType Renovate's
# maven manager gives it (`import`, a BOM in `dependencyManagement`; `parent`, `parent-root`, the POM parent). One field
# keeps it a dependency, as decided, apart from the others. Gradle's `platform()` has no depType of its own in
# Renovate's answer: Gradle's model states it (`premap.gradle`, the dependency's `org.gradle.category` attribute).
ROLES = {("maven", "import"): "bom", ("maven", "parent"): "parent", ("maven", "parent-root"): "parent"}
# Composer's platform packages (php, hhvm, ext-*, lib-*, composer, composer-plugin-api, composer-runtime-api): what the
# PHP running the project has, never downloaded, so no package; `php` is a toolchain where the file states it. Composer's
# own definition, `PlatformRepository::PLATFORM_PACKAGE_REGEX` (src/Composer/Repository/PlatformRepository.php), on a
# package name: an identifier, no grammar. `[a-z0-9](?:[_.-]?[a-z0-9]+)*` is written `[a-z0-9]+(?:[_.-][a-z0-9]+)*`: the
# same names, without the backtracking that made a long name in a project's composer.json take minutes. `re.ASCII` and
# `\Z` are PHP's `iD` flags: no Unicode case folding (`ext-ſ`), no match before a final newline.
COMPOSER_PLATFORM = re.compile(r"^(?:php(?:-64bit|-ipv6|-zts|-debug)?|hhvm|(?:ext|lib)-[a-z0-9]+(?:[_.-][a-z0-9]+)*"
                               r"|composer(?:-(?:plugin|runtime)-api)?)\Z", re.IGNORECASE | re.ASCII)
# A dependency's `currentValue` the file does not write at it: a variable's (a property, a catalog's version), one
# read out of other text (a Git reference, an alias: `currentRawValue` holds it), one Renovate skips (a path, a URL)
WRITTEN_ELSEWHERE = ("sharedVariableName", "currentRawValue", "skipReason")
IMAGE_MANAGERS = {"dockerfile", "docker-compose", "devcontainer"}
DOCKER_RUNTIMES = {"node": "node", "python": "python", "golang": "go", "rust": "rust", "ruby": "ruby",
                   "openjdk": "java", "eclipse-temurin": "java", "amazoncorretto": "java", "maven": "maven",
                   "gradle": "gradle"}
PACKAGE_TOOLS = (  # (manager, package, depType or None, tool): a package that is the language or its build tool
    ("npm", "typescript", None, "typescript"), ("bun", "typescript", None, "typescript"),
    ("github-actions", "python", "uses-with", "python"),
    ("github-actions", "bun", "uses-with", "bun"),  # oven-sh/setup-bun's bun-version (known-actions/npm.ts)
    ("sbt", "scala", None, "scala"), ("sbt", "sbt/sbt", None, "sbt"),
    ("gradle", "org.jetbrains.kotlin.", "plugin", "kotlin"))  # a prefix ends with `.`: every Kotlin Gradle plugin


# The following patterns classify image tag identifiers already extracted by Renovate.
# Renovate's docker versioning (lib/modules/versioning/docker): a tag is a version, past a `v`, up to its first
# hyphen, and after it a compatibility suffix, the image's variant (`22-alpine`: Node 22 on Alpine).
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


def _package_tool(manager: str, name: str, dep: dict) -> str | None:
    if dep.get("skipReason") == "unspecified-version":
        return None
    return next((tool for m, package, dep_type, tool in PACKAGE_TOOLS if m == manager
                 and (name == package or package.endswith(".") and name.startswith(package))
                 and dep_type in (None, dep.get("depType"))), None)


def commands(context: FactContext) -> list[NativeCommand] | None:
    if all(ci_file(path) for path in context.inventory.files):
        return None
    return [{"tool": "renovate", "argv": ["renovate", "--platform=local", "--dry-run=extract", "--report-type=file",
                                          "--report-path=/dev/stdout"], "cwd": ".", "env": ENV, "phase": "execute"}]


# Remaining declarations read by the local report, excluding credential files.
PROJECT_FILES = {
    None: (".prototools", "conanfile.py", "conanfile.txt"),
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
    "renovate": ("renovate.json", "renovate.jsonc", "renovate.json5", ".renovaterc", ".renovaterc.json",
                 ".renovaterc.jsonc", ".renovaterc.json5"),
    "rubyenv": ".ruby-version",
    "rust": ("rust-toolchain", "rust-toolchain.toml"),
    "sbt": ("*.sbt", "project/build.properties", r"/(?:^|/)project/[^/]*\.scala$/"),
    "swiftpm": "Package.swift",
    "terraform": ("*.tf", ".terraform-version"),
    "yarn": "yarn.lock",
}


def _requires_python(context, path: str) -> list[dict]:
    """PEP 621's `project.requires-python` of a file Renovate's poetry manager extracts, read with `tomllib`. That
    manager supersedes pep621's extraction of the same file, which reads the field (`supersedesManagers` in
    lib/modules/manager/poetry/index.ts, lib/workers/repository/extract/supersedes.ts), and takes the Python a
    project asks from a dependency named `python` alone (lib/modules/manager/poetry/extract.ts): without a lockfile
    of pep621's own, a `[project]` table's Python reaches no report (`docs/upstream-gaps.md`)."""
    try:
        stated = resolve_pointer(python_manifests.document(context.inventory, path, context.inventory.text(path)),
                                 "/project/requires-python", None)
    except (OSError, ValueError):  # the declaration reader reports a file TOML refuses
        return []
    return [{"tool": "python", "version": stated, "declared_in": path}] if isinstance(stated, str) and stated else []


def _constraints(context, path: str, constraints: dict) -> list[dict]:
    """Keep Renovate constraints only at matching declaration fields in this file.

    An inherited value, a lockfile deduction, or a mention in prose has no declaration here.
    """
    file = PurePosixPath(path).name
    fields = {
        "pyproject.toml": (lambda text: python_manifests.document(context.inventory, path, text),
                           {"python": ("/tool/poetry/dependencies/python",
                                       "/tool/poetry/dependencies/python/version",
                                       "/project/requires-python")}),
        "Pipfile": (tomllib.loads, {"python": ("/requires/python_version", "/requires/python_full_version")}),
        "pubspec.yaml": (build_units._yaml, {"dart": ("/environment/sdk",), "flutter": ("/environment/flutter",)}),
        "composer.json": (json.loads, {"php": ("/require/php", "/config/platform/php")}),
        "global.json": (json.loads, {"dotnet-sdk": ("/sdk/version",)}),
        "Cargo.toml": (tomllib.loads, {"rust": ("/package/rust-version", "/workspace/package/rust-version")}),
    }
    if file == "package.json":
        data = npm_lock.manifests(context).get(posixpath.dirname(path) or ".")
        if data is None:
            raise ValueError("unreadable package manifest")
        declared = {name: tuple(JsonPointer.from_parts([section, name]).path for section in ("engines", "volta"))
                    for name in constraints}
    elif file in fields:
        parse, declared = fields[file]
        data = parse(context.inventory.text(path))
    else:
        raise LookupError(f"no constraint fields for {file}")
    found = []
    for key, value in constraints.items():
        written = any(resolve_pointer(data, field, None) == value for field in declared.get(key, ()))
        if file == "package.json" and resolve_pointer(data, "/packageManager", None) == f"{key}@{value}":
            written = True
        if written:
            found.append({"tool": _tool(key), "version": value, "declared_in": path})
    return found


def read(context: FactContext, commands: list[NativeCommand], results: list[CommandResult]) -> FactResult | None:
    result = results[0]
    if result["returncode"] != 0:
        return {"facts": {}, "gaps": [{
            "kind": "model_failed", "path": ".",
            "detail": f"renovate: {quoted(result['stderr'] or result['stdout'])[-400:]}"}]}
    try:
        report = json.loads(result["stdout"] or "")
    except ValueError as error:
        return {"facts": {}, "gaps": [{
            "kind": "model_failed", "path": ".",
            "detail": f"renovate: invalid JSON report ({error}): {quoted(result['stderr'] or result['stdout'])[-300:]}"}]}
    if not isinstance(report, dict):
        return {"facts": {}, "gaps": [{
            "kind": "model_failed", "path": ".",
            "detail": "renovate: report is not a JSON object"}]}
    repository = (report.get("repositories") or {}).get("local") or {}
    if _closed(report):  # ended by Renovate's error handling, nothing read
        return {"facts": {}, "gaps": [_ended(repository)]}

    gaps, toolchains, packages, seen_pkgs, central, uses = [], [], [], set(), {}, []
    aliases = {}
    graph = getattr(context, "graph", None) or {}  # pub's SDKs, as the module graph read them (`build_units`)
    sdks = {(rel, sdk) for module in graph.get("modules", ()) for rel, names in (module.get("sdks") or {}).items()
            for sdk in names}
    manager_ecosystems = {
        "maven": "maven", "gradle": "maven", "gradle-lite": "maven", "sbt": "maven",
        "nuget": "nuget", "pub": "pub", "mix": "hex", "hex": "hex", "swift": "swiftpm",
        "bundler": "rubygems", "composer": "composer", "cargo": "crates", "gomod": "go",
        "pep621": "pypi", "poetry": "pypi", "pip_requirements": "pypi", "pip_setup": "pypi",
        "pipenv": "pypi", "setup-cfg": "pypi", "npm": "npm", "bun": "npm", "deno": "npm",
        "dockerfile": "docker", "docker-compose": "docker", "github-actions": "github-actions", "conan": "conan",
    }
    for manager, files in (repository.get("packageFiles") or {}).items():
        eco = manager_ecosystems.get(manager)
        for package_file in files:
            path = package_file.get("packageFile")
            if not path:
                continue
            path = PurePosixPath(path).as_posix().removeprefix("./")
            if ci_file(path):
                continue  # Mercury owns all supported workflow files, including setup actions.
            for dep in package_file.get("deps") or []:
                name, current = dep.get("depName") or dep.get("packageName"), dep.get("currentValue")
                if name and manager == "github-actions":  # its address on GitHub is the same action as its short name
                    name = (_safe_include(name) if "://" in name else name).removeprefix("https://github.com/")
                if not name or (manager in WRAPPER_SELF and name in WRAPPER_SELF):
                    continue
                # Renovate's deno manager names a task that holds no package by its whole command, where a password can be.
                if manager == "deno" and dep.get("depType") in DENO_TASKS and dep.get("skipReason") == "unsupported":
                    continue
                raw = dep.get("currentRawValue") or current
                if eco == "npm" and isinstance(raw, str) and raw.startswith("workspace:"):
                    continue  # Local even if the package manager could not resolve the link.
                alias = manager == "npm" and npm_lock.is_alias(raw)
                if alias and posixpath.basename(path) == "package.json" and dep.get("depType") in (*npm_lock.DECLARED, None):
                    continue  # npm-files already owns these manifest sections, but not shared catalogs.
                # a constraint the file states (Poetry's `python`, global.json's `dotnet-sdk`) is a toolchain
                if eco and manager not in VERSION_MANAGERS and dep.get("depType") not in TOOL_DEPTYPES and (
                        name not in (package_file.get("extractedConstraints") or {})) and not (
                        manager == "composer" and COMPOSER_PLATFORM.match(name)) and not (
                        manager == "pub" and (path, name) in sdks):  # the SDK itself: a toolchain (`module_graph`)
                    pkg_name = declared_image(name) if eco == "docker" else name
                    written = isinstance(current, str) and current and not any(map(dep.get, WRITTEN_ELSEWHERE))
                    role = ROLES.get((manager, dep.get("depType")))
                    table, use = _central(manager, dep)
                    if use and pkg_name:  # a use of a shared table's entry: that entry's `used_in` (`_uses`)
                        uses.append((eco, table, pkg_name, path))
                    elif pkg_name and (eco, table, pkg_name.casefold(), path) not in seen_pkgs:
                        seen_pkgs.add((eco, table, pkg_name.casefold(), path))
                        # `{ package = "crate" }` renames: Cargo takes the crate, and the key names it only in this file.
                        crate = dep.get("packageName") if dep.get("datasource") == "crate" else None
                        entry = {"ecosystem": eco, "name": crate or pkg_name, "declared_in": path,
                                 **({"alias": pkg_name} if crate and crate != pkg_name else {}),
                                 **({"version": current} if written else {}), **({"role": role} if role else {})}
                        if alias:
                            aliases.setdefault((pkg_name, raw.strip()), []).append(entry)
                        else:
                            packages.append(entry)
                        if table:
                            if manager == "npm":
                                entry["catalog"] = table
                            central.setdefault((eco, table, PurePosixPath(path).parent), {})[pkg_name.casefold()] = entry

                if alias:
                    continue  # A local import name cannot establish a toolchain.
                tool = _tool(name) if manager in VERSION_MANAGERS or dep.get("depType") in TOOL_DEPTYPES else (
                    DOCKER_RUNTIMES.get(declared_image(name), DEV_CONTAINERS.get(name)) if manager in IMAGE_MANAGERS
                    else _package_tool(manager, name, dep))
                if tool:
                    if isinstance(current, str) and "${{" in current:
                        continue  # computed CI expression: `_setup_tools` already records `model_partial`
                    item = {"tool": tool, "declared_in": path}
                    if current is not None:
                        item["version"] = _image_version(current, name) if manager in IMAGE_MANAGERS else current
                    if item not in toolchains:  # the Kotlin plugins of one file share one version
                        toolchains.append(item)
            known = {(t["tool"], t["declared_in"]) for t in toolchains}
            constraints = {key: value for key, value in (package_file.get("extractedConstraints") or {}).items()
                           if not key.startswith("%") and (_tool(key), path) not in known and isinstance(value, str)}
            if manager == "poetry" and "python" not in constraints and ("python", path) not in known:
                toolchains.extend(_requires_python(context, path))
            if constraints:
                try:
                    toolchains.extend(_constraints(context, path, constraints))
                except (LookupError, ImportError, OSError, ValueError, RecursionError) as error:
                    why = (str(error) if isinstance(error, LookupError) else
                           "the YAML parser is unavailable" if isinstance(error, ImportError) else
                           "the format parser could not read the file")
                    gaps.append({"kind": "toolchain_undeclared", "path": path,
                                 "detail": f"Cannot verify {', '.join(constraints)} in {path} because {why}.",
                                 "remedy": "Check the manifest and declare the tool versions in a supported field."})
    packages += _uses(central, uses, seen_pkgs)
    if aliases:
        npm_lock.read_aliases(aliases, packages, gaps)
    facts = {"toolchains": toolchains, **({"packages": packages} if packages else {})}
    return {"facts": facts, **({"gaps": gaps} if gaps else {})}


def _closed(report) -> dict | None:
    """The report's repository when Renovate's error handling ended it before it read a file (the module's docstring),
    else None."""
    repositories = report.get("repositories") if isinstance(report, dict) else None
    repository = (repositories.get("local") if isinstance(repositories, dict) else None) or {}
    return repository if isinstance(repository, dict) and "status" in repository and not repository.get(
        "packageFiles") else None


def _problem(problem: dict) -> tuple:
    """A problem of the report: its message, the error's and the URL the error asked for (`err.options.url`)."""
    err = problem.get("err") if isinstance(problem.get("err"), dict) else {}
    options = err.get("options") if isinstance(err.get("options"), dict) else {}
    return problem.get("msg"), err.get("message"), options.get("url")


def asked(answer: dict) -> list[str]:
    """The hosts of the URLs Renovate asked for in the repository it ended (`_problem`): a preset on a host the run did
    not reach, which the runner asks the user about (`egress`), as `gradle.retry` names a build's repositories. Only
    an `https` URL at port 443 names one: the proxy opens a host there alone. None for an answer that is no such
    report (the workflows' and the lockfiles' commands)."""
    try:
        repository = _closed(json.loads(answer.get("stdout") or ""))
    except ValueError:
        return []
    found = set()
    for problem in (repository or {}).get("problems") or ():
        url = _problem(problem)[2] if isinstance(problem, dict) else None
        try:
            parts = urlsplit(url) if isinstance(url, str) else None
            if parts and parts.scheme == "https" and parts.port in (None, 443) and parts.hostname:
                found.add(parts.hostname)
        except ValueError:  # a port that is no number
            continue
    return sorted(found)


def _ended(repository: dict) -> dict:
    """The gap of a repository Renovate's error handling ended (the module's docstring): its `status` and its
    `problems`, each the message, the error's and the URL it asked for."""
    said = [": ".join(str(part) for part in _problem(problem) if part) for problem in repository.get("problems") or ()
            if isinstance(problem, dict)]
    return {"kind": "model_failed", "path": ".",
            "detail": f"renovate ended the repository ({repository['status']}) before reading its files: "
                      f"{quoted('; '.join(said)) or 'no problem said'}"[:600]}


def _central(manager: str, dep: dict) -> tuple[str | None, bool]:
    """(table, False) for an entry of a table of shared versions, as Renovate's depType names it: a pnpm or Yarn
    catalog (`pnpm.catalog.<name>`, `yarn.catalog.<name>`), Cargo's `[workspace.dependencies]`; (table, True) for a
    dependency that takes its version from such a table: the `catalog:<name>` protocol (no name: `default`), Cargo's
    `{ workspace = true }` (Renovate's `inherited-dependency`); (None, False) for any other."""
    dep_type, value = str(dep.get("depType") or ""), str(dep.get("currentValue") or "")
    if manager == "npm":
        catalog = next((dep_type.removeprefix(p) for p in ("pnpm.catalog.", "yarn.catalog.") if dep_type.startswith(p)),
                       None)
        if catalog is not None:
            return f"catalog:{catalog}", False
        if value.startswith("catalog:"):
            return f"catalog:{value.removeprefix('catalog:') or 'default'}", True
    if manager == "cargo" and dep_type == "workspace.dependencies":
        return "workspace", False
    if manager == "cargo" and dep.get("skipReason") == "inherited-dependency":
        return "workspace", True
    return None, False


def _uses(central: dict, uses: list, seen: set) -> list[dict]:
    """Each use joins the entry of its table in the nearest file at or above it that holds that table (pnpm's
    workspace file, Yarn's `.yarnrc.yml`, Cargo's workspace root: the file each tool looks for upwards); a use whose
    table names no such entry stays a package of its own file, without version."""
    kept = []
    for eco, table, name, path in uses:
        folder = PurePosixPath(path).parent
        entries = next((central[eco, table, d] for d in (folder, *folder.parents) if (eco, table, d) in central), {})
        entry = entries.get(name.casefold())
        if entry is not None:
            entry["used_in"] = sorted({*entry.get("used_in", ()), path})
        elif (eco, None, name.casefold(), path) not in seen:
            seen.add((eco, None, name.casefold(), path))
            kept.append({"ecosystem": eco, "name": name, "declared_in": path})
    return kept
