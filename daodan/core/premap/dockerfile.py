"""Source: BuildKit's own reading of each Dockerfile, for a build that only its Dockerfile declares.

`commands` describes, in the execution of Daodan's container, `daodan-dockerfile`: `dockerfile_stages.go` beside
this file, built with BuildKit's Dockerfile frontend at `VERSION` (its parser, `instructions.Parse` and the shell
lexer BuildKit expands words with; the `go.mod` and `go.sum` beside it lock the modules, which Daodan downloads on
the host and carries in, `preparation.go_modules`: the build has no network), which prints each stage with its base and each instruction with its lines,
its words expanded with the Dockerfile's ARG and ENV values and its flags. A build is declared where Compose
declares it: per Compose file of a folder (the first of `COMPOSE_FILES`, as Compose picks it, and each secondary
file for the services it adds), Compose itself (`docker-compose --profile '*' config --format json
--no-env-resolution`, the static binary `compose` pins, which the helper runs, every profile's services in it and no
service's env_file read) resolves each service's `build`, its context, Dockerfile and arguments, and the helper reads
that Dockerfile with them; a service only a profile starts is no start, as in `compose`.
A `docker` command a CI step runs (`ci_builds`, `mercury_ci`: a `build-push-action` step as the `docker buildx build` it
runs) is read by Buildx's own `build` command at `BUILDX` (`--cli`: the words it is called by, its flags), in the
folder the step runs in, and its Dockerfile as BuildKit reads it with the step's arguments; one that names a stage
(`--target`) is a `tests` entry, runner `buildkit`, its `image` the build, which the dynamic step runs
(`dynamic.runner.stage_tests`): the stage's RUN instructions are the check the CI makes; one that names none is an
image start, its context the step's. A command that is no build is nothing; a build Buildx or BuildKit do not read,
a `model_failed` gap naming the step; a build with a word the shell or the CI computes (`computed`) that Buildx fails
on or places in what BuildKit reads (the target, an argument), or in a folder the CI computes, a `model_partial`
one: what it builds is not written, and the Dockerfile Buildx finds for it is not read alone either.
Any other file Linguist calls a Dockerfile (`detection.linguist_name`: `Dockerfile`, `Containerfile`,
`*.Dockerfile`, `*.containerfile`), one no Compose file and no CI step builds, is read as
`docker build -f <it> <its folder>` reads it: that folder the context, no argument but those `devcontainer.json` gives a Dockerfile beside it. Such a build is a start only
when that folder holds every source of its COPY and ADD; else it is an `image_build_unstated` gap naming the line
and the source (`docker_build.absent_sources`).
`read` states each as a `docker_builds` fact: `dockerfile`, `context`, `args`, BuildKit's `stages`, for Compose's
`declared_in` and `target`, and where an ignore file is the `dockerignore` BuildKit reads (the Dockerfile's own
before the context's) with what it leaves out of the context (`excluded`, relative to it, a folder ending in /,
by BuildKit's own matcher); a Dockerfile BuildKit does not read, or a Compose file Compose does not, is
a `model_failed` gap naming it, with Compose's error and the variables it found unset. A value of a tracked
`.env` file never reaches a fact: Compose reads the values the pre-map's container keeps beside the copy
(`container.DOTENV_VALUES`), and the helper writes, for an argument that names a variable of it, `${NAME}`, and for a
context or Dockerfile one names, the tracked path it gives (else a gap naming the variable); `dotenv` names the
file of each such variable. What a
stage's steps need and leave is the analyzers' (`docker_build.py`): the pre-map runs none of them. A resolved
Compose build with a citable service also supplies its own command node from the same invocation folder.
"""
from __future__ import annotations

import json
import posixpath
import re
import shlex
from pathlib import PurePosixPath

from daodan.core.analysis_services import CommandResult, FactContext, FactResult, NativeCommand, quoted

from daodan.core import docker_build
from daodan.core.paths import in_dev_container, is_template_path
from daodan.core.premap import command_nodes, compose, shell
from daodan.core.preparation import system_packages
from daodan.formats import detection

NAME, VERSION, RANK = "buildkit", "v0.35.1", "model"  # github.com/moby/buildkit, released 2026-11-19: the one Buildx needs
CACHE_KEYS = ("buildkit-stages-and-variables-v10", "images-and-runtimes-v3")
BUILDX = "v0.39.1"  # github.com/docker/buildx, released 2026-11-19: its `build` command reads a CI step's `docker build`
COMMAND_NODES = True
TOOL = "daodan-dockerfile"
COMMAND_MANIFESTS = compose.COMPOSE_FILES
# What Linguist calls a Dockerfile, `Dockerfile.prod` as a Compose file or a CI step names it, and the ignore file of a
# context or of one Dockerfile. `dockerfile_stages.go` finds the override beside a Compose file by itself.
# `.docker/Dockerfile` is there for its folder: the walk enters a dot folder only when a criterion names it, and what it
# finds inside is collected by its own kind (`docker-compose.yml`). The folder alone would take every file in it.
PROJECT_FILES = {
    "docker": ("Dockerfile", "Containerfile", "*.dockerfile", "*.containerfile", "Dockerfile.*", "*.dockerignore",
               ".docker/Dockerfile"),
    "docker-compose": (*compose.COMPOSE_FILES, *compose.OVERRIDE_FILES),
}
# Compose prints unstructured diagnostics on stderr. This pattern reads diagnostics only.
WARNING = re.compile(r"level=warning")  # Compose's warnings, printed after its error


def commands(context: FactContext) -> list[NativeCommand] | None:
    files = context.inventory.files
    # a secondary Compose file is read with the `-f` files its listing's nodes run with (`compose._layer`)
    secondary = {listing["path"]: node["call"][3:-2:2] for listing in (getattr(context, "stated", None) or {}).get(
        "command_files") or () for node in listing["nodes"][:1] if node["call"][2:3] == ["-f"]}
    composed = [{"tool": TOOL, "argv": ["sh", "-c", f"cd {shlex.quote(posixpath.dirname(rel) or '.')}"
                                        f" && exec {TOOL} --compose {' '.join(map(shlex.quote, files))}", rel],
                 "cwd": ".", "env": {}, "phase": "execute"}
                for rel, files in [*((rel, [posixpath.basename(rel)]) for rel in compose._primary_files(context)),
                                   *sorted(secondary.items())]]
    from daodan.core.premap import devcontainer  # not at import: it reads other sources of this step

    given = devcontainer.build_args(context) if any(map(in_dev_container, files)) else {}
    alone = [{"tool": TOOL, "argv": [TOOL, rel, json.dumps(given.get(rel, {}))], "cwd": ".", "env": {}, "phase": "execute"}
             for rel in sorted(files)
             if not is_template_path(rel) and detection.linguist_name(PurePosixPath(rel)) == ["Dockerfile"]]
    ci = [{"tool": TOOL, "argv": [TOOL, "--cli", *item["argv"]], "cwd": item["cwd"], "env": {}, "phase": "execute",
           "declared_in": item["declared_in"], **{key: item[key] for key in ("computed", "folder") if key in item}}
          for item in (getattr(context, "stated", None) or {}).get("ci_builds") or ()]
    # what Compose and the CI build first: a Dockerfile one of them builds is not read alone (`read`)
    return [*composed, *ci, *alone] or None


def _under(folder: str, rel: str) -> str:
    return posixpath.normpath(posixpath.join(folder, rel)) if folder else posixpath.normpath(rel)


def _ignored(answer: dict, folder: str) -> dict:
    """The ignore file BuildKit reads for a build, from the checkout's root, and what it leaves out of the
    context, relative to it (a folder ending in /): none without an ignore file."""
    if not answer.get("dockerignore"):
        return {}
    return {"dockerignore": _under(folder, answer["dockerignore"]), "excluded": answer.get("excluded") or []}


def _exposed_port(stages: list[dict], target: str = "") -> int | None:
    """First TCP port declared by `EXPOSE` in `target` (or final) stage and its parent stages, as BuildKit parsed it."""
    if not stages:
        return None
    idx = len(stages) - 1
    if target:
        wanted = target.lower()
        for i, st in enumerate(stages):
            if str(st.get("name") or "").lower() == wanted:
                idx = i
                break
    chain, seen = [], set()
    while idx is not None and 0 <= idx < len(stages) and idx not in seen:
        seen.add(idx)
        chain.append(stages[idx])
        idx = stages[idx].get("base_stage")
    chain.reverse()
    for st in chain:
        for cmd in st.get("commands") or ():
            if cmd.get("kind") == "EXPOSE":
                for token in cmd.get("ports") or ():  # BuildKit's expansion of the instruction's words
                    head, _, proto = str(token).strip().partition("/")
                    if proto and proto.lower() != "tcp":
                        continue
                    if head.isdigit() and 1 <= int(head) <= 65535:
                        return int(head)
    return None


def external_images(build: dict):
    """`(reference, line, unmatched)` of each image a build starts from, copies from or mounts, by BuildKit's rules
    (dockerfile2llb: `toCommand`, `detectRunMount`)."""
    yield from _base_images(build)
    yield from _copied_images(build)


def _base_images(build: dict):
    """An index, including zero, marks a stage that inherits another."""
    for stage in build.get("stages") or ():
        if stage.get("base_stage") is None and (stage.get("base") or "").lower() != "scratch":
            yield stage.get("base") or "", stage.get("line"), stage.get("unmatched") or []


def _copied_images(build: dict):
    """A `from` is the stage of that name, in any case and also further down, else an image: a number is a stage's
    position, and a variable there stops the build."""
    stages = build.get("stages") or ()
    local = {"", "scratch", *((stage.get("name") or "").lower() for stage in stages)}
    for stage in stages:
        for step in stage.get("commands") or ():
            for origin in (step, *(step.get("mounts") or ())):
                reference = origin.get("from") or ""
                if reference.lower() not in local and not reference.isdigit() and "$" not in reference:
                    yield reference, step.get("line"), []


def _apt_offers(build: dict):
    """Offer literal RUN installs at the build context. A build stage proves no host requirement."""
    for stage in build["stages"]:
        for item in stage.get("commands", ()):
            if item["kind"] != "RUN" or not item.get("cmd"):
                continue
            args = item["cmd"]
            if item.get("shell"):
                if len(args) != 1:
                    continue
                commands = (words for group in shell.direct_commands(args[0]) for _, words in group)
            else:
                commands = [args]
            site = f"{build['dockerfile']}#L{item['line']}"
            for words in commands:
                if packages := system_packages.requested(words):
                    yield system_packages.option(build["context"], ["apt-get", "install", *packages],
                                                 site, source="Dockerfile")


def read(context: FactContext, commands: list[NativeCommand], results: list[CommandResult]) -> FactResult | None:
    facts, starts, gaps, built, tests = [], [], [], set(), []
    stated = getattr(context, "stated", None) or {}
    compose_starts = {item.get("declared_in") for item in stated.get("starts") or ()}
    services = {(listing["path"], node["name"]): node for listing in stated.get("command_files") or ()
                for node in listing["nodes"]
                if node["call"][:2] == ["docker", "compose"] and node["call"][-2:] == ["up", node["name"]]}
    listings: dict[str, list[dict]] = {}
    for command, result in zip(commands, results):
        if command["argv"][0] == "sh":  # a Compose file
            rel = command["argv"][3]
            folder = posixpath.dirname(rel)
            # a secondary file gives its own services' builds (its listing's), with their command nodes; the others
            # are its primary's
            primary = posixpath.basename(rel) in compose.COMPOSE_FILES
            if result["returncode"] != 0:
                said = compose._named(quoted(result["stderr"]), {})  # a tracked .env's placeholder: its name
                errors = " ".join(line.strip() for line in said.splitlines() if line.strip() and not WARNING.search(line))
                unset = sorted(set(compose.UNSET.findall(said)))
                gaps.append({"kind": "model_failed", "path": rel,
                             "detail": f"{NAME}: docker compose config: {errors[-400:]}" + (
                                 f"; not set, so blank: {', '.join(unset)}. Check the tracked .env file or set "
                                 "defaults in Compose." if unset else "")})
                continue
            answer = json.loads(result["stdout"])
            for build in answer["builds"]:
                names = dict(build.get("dotenv") or {})  # the variables of tracked .env files it reads, by file
                build = compose._named(build, names)
                dockerfile = _under(folder, build.get("dockerfile") or "Dockerfile")
                ctx = _under(folder, build["context"])
                service = build["service"]
                if not primary and (rel, service) not in services:
                    continue
                built.add(dockerfile)
                facts.append({"dockerfile": dockerfile, "context": ctx,
                              "args": build["args"], "stages": build["stages"],
                              "declared_in": f"{rel}#services.{build['service']}.build",
                              **({"target": build["target"]} if build.get("target") else {}),
                              **_ignored(build, folder), **({"dotenv": names} if names else {})})
                if (origin := services.get((rel, service))) and origin.get("build_site"):
                    file, at = origin["build_site"]
                    argv = [*origin["call"][:-2], "build", service]
                    node = command_nodes.tool_node(rel, file, at, f"build:{service}", argv)
                    # Keep Compose's existing scope for a local or shared Dockerfile.
                    if posixpath.dirname(dockerfile) != folder and PurePosixPath(dockerfile).is_relative_to(ctx):
                        node["owner_file"] = dockerfile
                    listings.setdefault(rel, []).append(node)
                svc_decl = f"{rel}#services.{build['service']}"
                # a service only a profile starts is no start, as in `compose`: its `profiles` fact holds it
                if primary and svc_decl not in compose_starts and not build.get("profiles"):
                    start_root = ctx if (ctx and not posixpath.isabs(ctx) and ctx != ".."
                                         and not ctx.startswith("../")) else (folder or ".")
                    starts.append({"root": start_root, "mode": "image", "runner": "docker", "argv": None,
                                   "declared_in": svc_decl,
                                   "port": _exposed_port(build["stages"], build.get("target") or ""),
                                   "needs_build": False,
                                   "image": {"compose_service": build["service"], "compose_file": rel,
                                             "dockerfile": dockerfile, "context": ctx, "args": build["args"],
                                             **({"target": build["target"]} if build.get("target") else {}),
                                             **({"dotenv": names} if names else {})}})
            for error in answer.get("errors") or ():
                error = compose._named(error, {})
                dockerfile = _under(folder, error.get("dockerfile") or "Dockerfile")
                if not primary and (rel, error["service"]) not in services:
                    continue
                built.add(dockerfile)
                gaps.append({"kind": "model_failed", "path": dockerfile,
                             "detail": f"{NAME}: {rel}#services.{error['service']}.build: {quoted(error['error'])[-400:]}"})
            continue
        if command["argv"][1] == "--cli":  # a CI step's `docker` command, as Buildx reads it
            step, line = command["declared_in"], shlex.join(command["argv"][2:])
            answer = json.loads(result["stdout"]) if result["returncode"] == 0 else None
            if answer == {}:  # no build
                continue
            # Buildx fails only on a build (`cli`): one with a computed word it fails on or places in what BuildKit
            # reads (the target, an argument), or in a folder the CI computes, is not written; a computed tag changes
            # nothing BuildKit reads, and the build is read as written
            if command.get("computed") and (answer is None or command.get("folder") or any(
                    "$" in word or "`" in word for word in (answer.get("target") or "", *answer["args"],
                                                            *answer["args"].values()))):
                said = (f"runs in `{command['folder']}`, a folder the CI computes or outside the checkout"
                        if command.get("folder") else "builds with a word the shell or the CI computes")
                gaps.append({"kind": "model_partial", "path": step,
                             "detail": f"{NAME}: `{line}` {said}: what it builds is not written, and Daodan does not "
                                       "read it"})
                if answer and not command.get("folder"):  # the Dockerfile Buildx found: no build of Daodan's own
                    built.add(_under(command["cwd"], answer.get("dockerfile") or "Dockerfile"))
                continue
            if answer is None:
                gaps.append({"kind": "model_failed", "path": step,
                             "detail": f"{NAME}: `{line}`: {quoted(result['stderr'])[-400:]}"})
                continue
            dockerfile = _under(command["cwd"], answer.get("dockerfile") or "Dockerfile")
            ctx = _under(command["cwd"], answer["context"])
            target = answer.get("target") or ""
            built.add(dockerfile)
            if not any(fact["dockerfile"] == dockerfile and fact["context"] == ctx
                       and (fact.get("target") or "") == target for fact in facts):
                facts.append({"dockerfile": dockerfile, "context": ctx, "args": answer["args"],
                              "stages": answer["stages"], "declared_in": step,
                              **({"target": target} if target else {}),
                              **_ignored(answer, "" if command["cwd"] == "." else command["cwd"])})
            # the image the step builds is a start, as a Compose service's build is: the CI states its context
            if not answer.get("target") and not in_dev_container(dockerfile) and not any(
                    start["image"].get("dockerfile") == dockerfile and start["image"].get("context") == ctx
                    for start in starts):
                starts.append({"root": ctx, "mode": "image", "runner": "docker", "argv": None, "declared_in": step,
                               "port": _exposed_port(answer["stages"]), "needs_build": False,
                               "image": {"dockerfile": dockerfile, "context": ctx, "args": answer["args"]}})
            image = {"dockerfile": dockerfile, "context": ctx, "args": answer["args"], "target": answer.get("target")}
            # the stage the CI builds by name, its RUN instructions the step's check: once, where two steps build it
            if answer.get("target") and all(test["image"] != image for test in tests):
                tests.append({"root": ctx, "runner": NAME, "declared_in": step, "source": "ci", "image": image})
            continue
        rel = command["argv"][1]
        if rel in built:
            continue
        if result["returncode"] != 0:
            gaps.append({"kind": "model_failed", "path": rel,
                         "detail": f"{NAME}: {quoted(result['stderr'])[-400:]}"})
            continue
        answer = json.loads(result["stdout"])
        ctx = posixpath.dirname(rel) or "."
        args = json.loads(command["argv"][2])
        ignored = _ignored(answer, "")
        facts.append({"dockerfile": rel, "context": ctx, "args": args, "stages": answer["stages"], **ignored})
        if in_dev_container(rel):  # the developer's environment: devcontainer.json builds it, and it serves nothing
            continue
        # No Compose service and no CI step builds it: its folder as the context is Daodan's reading, so a build whose
        # COPY that folder cannot serve is no start (`benchmarks/module-runtime`, «Le immagini che nessuno costruisce»)
        excluded = ignored.get("excluded") or ()
        absent = docker_build.absent_sources(answer["stages"], *docker_build.within(context.inventory.files, ctx, excluded))
        if absent:  # the inventory holds the kinds of file somebody reads: a picture or a licence is asked of the checkout
            absent = docker_build.absent_sources(answer["stages"], *docker_build.context_files(context.root, ctx, excluded))
        if absent:
            gaps.append({"kind": "image_build_unstated", "path": rel,
                         "detail": f"no Compose service or CI step builds it, and `docker build -f {rel} {ctx}` "
                                   f"cannot: " + "; ".join(f"line {item['line']} copies {source}, which {ctx} does "
                                                           f"not hold" for item, source in absent)
                                   + ": state its build (context and arguments) in a Compose file or a CI step"})
            continue
        starts.append({"root": ctx, "mode": "image", "runner": "docker", "argv": None,
                       "declared_in": rel, "port": _exposed_port(answer["stages"]), "needs_build": False,
                       "image": {"dockerfile": rel, "context": ctx, "args": args}})
    from daodan.core.premap.mercury_manifests import image_toolchains
    from daodan.core.premap.module_graph import declared_image

    packages, images = {}, {}
    for build in facts:
        path = build["dockerfile"]
        for reference, line, unmatched in external_images(build):
            image = declared_image(reference)  # empty where BuildKit names no image (`unmatched`)
            if image:
                where = f"{path}#L{line}" if line else path
                packages.setdefault((path, image), {"ecosystem": "docker", "name": image, "declared_in": where})
            if not image or unmatched:  # a tag alone without its value (`node:${V}`) keeps the repository
                said = f": {', '.join(unmatched)} without a value" if unmatched else ""
                gaps.append({"kind": "model_partial", "path": path,
                             "detail": f"BuildKit left the base image unresolved{said}",
                             "remedy": "Supply the missing build arguments in the build configuration; a platform "
                                       "argument (TARGETARCH and the like) takes its value from the machine that builds."})
        bases, copied = images.setdefault(path, ([], []))  # by file: another build of it can give a base its value
        bases += [declared_image(reference) if unmatched else reference for reference, _, unmatched in _base_images(build)]
        copied += [reference for reference, *_ in _copied_images(build)]
    # a tag as BuildKit expands it, an ARG's default too; one without its value names no version
    runtimes = {(tool["tool"], tool["version"], path): tool
                for path, named in images.items() for tool in image_toolchains(*named, path)}
    offers, prepares = system_packages.installations([step for build in facts for step in _apt_offers(build) if step], [])
    out_facts = {**({"packages": list(packages.values())} if packages else {}),
                 **({"toolchains": list(runtimes.values())} if runtimes else {}),
                 **({"ci_steps": offers, "prepares": prepares} if prepares else {}),
                 **({"docker_builds": facts} if facts else {}), **({"starts": starts} if starts else {}),
                 **({"tests": tests} if tests else {}),
                 **({"command_files": [{"path": path, "nodes": nodes, "partial": False}
                                       for path, nodes in listings.items()]} if listings else {})}
    return {"facts": out_facts, **({"gaps": gaps} if gaps else {})}
