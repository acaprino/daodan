"""Source: BuildKit's own reading of each Dockerfile, for a build that only its Dockerfile declares.

`commands` describes, in the execution of Daodan's container, `daodan-dockerfile`: `dockerfile_stages.go` beside
this file, built with BuildKit's Dockerfile frontend at `VERSION` (its parser, `instructions.Parse` and the shell
lexer BuildKit expands words with; the `go.mod` and `go.sum` beside it lock the modules, which Daodan downloads on
the host and carries in, `preparation.go_modules`: the build has no network), which prints each stage with its base and each instruction with its lines,
its words expanded with the Dockerfile's ARG and ENV values and its flags. A build is declared where Compose
declares it: per Compose file of a folder (the first of `COMPOSE_FILES`, as Compose picks it), Compose itself
(`docker-compose config --format json`, the static binary `compose` pins, which the helper runs) resolves each
service's `build`, its context, Dockerfile and arguments, and the helper reads that Dockerfile with them.
Any other file Linguist calls a Dockerfile (`detection.linguist_name`: `Dockerfile`, `Containerfile`,
`*.Dockerfile`, `*.containerfile`) is read as `docker build -f <it> <its folder>` reads it: that folder the context,
no argument. Such a build is a start only when that folder holds every source of its COPY and ADD; else
it is an `image_build_unstated` gap naming the line and the source (`docker_build.absent_sources`).
A `docker` command a CI step runs (`ci_builds`, `renovate`: a `build-push-action` step as the `docker buildx build` it
runs) is read by Buildx's own `build` command at `BUILDX` (`--cli`: the words it is called by, its flags), in the
folder the step runs in, and its Dockerfile as BuildKit reads it with the step's arguments; one that names a stage
(`--target`) is a `tests` entry, runner `buildkit`, its `image` the build, which the dynamic step runs
(`dynamic.runner.stage_tests`): the stage's RUN instructions are the check the CI makes. A command that is no
build is nothing; a build Buildx or BuildKit do not read, a `model_failed` gap naming the step.
`read` states each as a `docker_builds` fact: `dockerfile`, `context`, `args`, BuildKit's `stages`, for Compose's
`declared_in` and `target`, and where an ignore file is the `dockerignore` BuildKit reads (the Dockerfile's own
before the context's) with what it leaves out of the context (`excluded`, relative to it, a folder ending in /,
by BuildKit's own matcher); a Dockerfile BuildKit does not read, or a Compose file Compose does not, is
a `model_failed` gap naming it, with Compose's error and the variables it found unset. A value of a tracked
`.env` file never reaches a fact: Compose reads the values the pre-map's container keeps beside the copy
(`container.named`), and the helper writes, for an argument that names a variable of it, `${NAME}`, and for a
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

from daodan.core import docker_build
from daodan.core.premap import command_nodes, compose
from daodan.formats import detection

NAME, VERSION, RANK = "buildkit", "v0.35.1", "model"  # github.com/moby/buildkit, released 2026-11-19: the one Buildx needs
BUILDX = "v0.39.1"  # github.com/docker/buildx, released 2026-11-19: its `build` command reads a CI step's `docker build`
COMMAND_NODES = True
TOOL = "daodan-dockerfile"
COMPOSE_FILES = ("compose.yaml", "compose.yml", "docker-compose.yaml", "docker-compose.yml")  # Compose's order
COMMAND_MANIFESTS = COMPOSE_FILES
# Compose prints unstructured diagnostics on stderr. These patterns read diagnostics only.
WARNING = re.compile(r"level=warning")  # Compose's warnings, printed after its error
UNSET = re.compile(r'The \\?"(\w+)\\?" variable is not set')  # a variable Compose interpolates blank


def commands(context):
    files = context.inventory.files
    chosen = {}
    for rel in files:
        folder, name = posixpath.dirname(rel), posixpath.basename(rel)
        if name in COMPOSE_FILES and (folder not in chosen or COMPOSE_FILES.index(name)
                                      < COMPOSE_FILES.index(posixpath.basename(chosen[folder]))):
            chosen[folder] = rel
    # a secondary Compose file is read with the `-f` files its listing's nodes run with (`compose._layer`)
    secondary = {listing["path"]: node["call"][3:-2:2] for listing in (getattr(context, "stated", None) or {}).get(
        "command_files") or () for node in listing["nodes"][:1] if node["call"][2:3] == ["-f"]}
    composed = [{"tool": TOOL, "argv": ["sh", "-c", f"cd {shlex.quote(posixpath.dirname(rel) or '.')}"
                                        f" && exec {TOOL} --compose {' '.join(map(shlex.quote, files))}", rel],
                 "cwd": ".", "env": {}, "phase": "execute"}
                for rel, files in [*((rel, [posixpath.basename(rel)]) for rel in sorted(chosen.values())),
                                   *sorted(secondary.items())]]
    alone = [{"tool": TOOL, "argv": [TOOL, rel, "{}"], "cwd": ".", "env": {}, "phase": "execute"}
             for rel in sorted(files) if detection.linguist_name(PurePosixPath(rel)) == ["Dockerfile"]]
    ci = [{"tool": TOOL, "argv": [TOOL, "--cli", *item["argv"]], "cwd": item["cwd"], "env": {}, "phase": "execute",
           "declared_in": item["declared_in"]}
          for item in (getattr(context, "stated", None) or {}).get("ci_builds") or ()]
    copies = [{**copy, "tool": TOOL} for copy in compose.env_examples(context)] if composed else []
    return [*copies, *composed, *alone, *ci] or None


def _under(folder: str, rel: str) -> str:
    return posixpath.normpath(posixpath.join(folder, rel)) if folder else posixpath.normpath(rel)


def _ignored(answer: dict, folder: str) -> dict:
    """The ignore file BuildKit reads for a build, from the checkout's root, and what it leaves out of the
    context, relative to it (a folder ending in /): none without an ignore file."""
    if not answer.get("dockerignore"):
        return {}
    return {"dockerignore": _under(folder, answer["dockerignore"]), "excluded": answer.get("excluded") or []}


def _expand_var(token: str, scope: dict[str, str]) -> str:
    """Expand `$NAME` or `${NAME}` in a pre-recorded `EXPOSE` token using earlier stage `ARG`/`ENV` values."""
    head, slash, proto = token.partition("/")
    if head.startswith("${") and head.endswith("}"):
        head = scope.get(head[2:-1], head)
    elif head.startswith("$") and len(head) > 1:
        head = scope.get(head[1:], head)
    return f"{head}{slash}{proto}" if slash else head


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
    scope: dict[str, str] = {}
    for st in chain:
        for cmd in st.get("commands") or ():
            kind = cmd.get("kind")
            if kind == "ARG":
                for pair in cmd.get("args") or ():
                    for k, v in pair.items():
                        if v is not None:
                            scope[k] = str(v)
            elif kind == "ENV":
                for pair in cmd.get("env") or ():
                    if len(pair) == 2:
                        scope[str(pair[0])] = str(pair[1])
            elif kind == "EXPOSE":
                raw_ports = cmd.get("ports")
                if raw_ports is None:
                    text = str(cmd.get("original") or "").strip()
                    parts = text.split()[1:] if text.upper().startswith("EXPOSE") else []
                    raw_ports = [_expand_var(p, scope) for p in parts]
                for token in raw_ports:
                    head, _, proto = str(token).strip().partition("/")
                    if proto and proto.lower() != "tcp":
                        continue
                    if head.isdigit() and 1 <= int(head) <= 65535:
                        return int(head)
    return None


def external_stages(build: dict):
    """BuildKit uses an index, including zero, for a stage that inherits another stage."""
    for stage in build.get("stages") or ():
        if stage.get("base_stage") is None and (stage.get("base") or "").lower() != "scratch":
            yield stage


def read(context, commands, results):
    commands, results, _ = compose.prepared(commands, results)  # the example env_files: `compose` says so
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
            # a secondary file gives the command nodes of its own services' builds; the facts are its primary's and
            # each Dockerfile's
            primary = posixpath.basename(rel) in COMPOSE_FILES
            if result["returncode"] != 0:
                said = compose._named(result["stderr"] or "", {})  # a tracked .env's placeholder: its name
                errors = " ".join(line.strip() for line in said.splitlines() if line.strip() and not WARNING.search(line))
                unset = sorted(set(UNSET.findall(said)))
                gaps.append({"kind": "model_failed", "path": rel,
                             "detail": f"{NAME}: docker compose config: {errors[-400:]}" + (
                                 f"; not set, so blank: {', '.join(unset)} (Daodan reads no .env: it may hold "
                                 f"secrets)" if unset else "")})
                continue
            answer = json.loads(result["stdout"])
            for build in answer["builds"]:
                names = dict(build.get("dotenv") or {})  # the variables of tracked .env files it reads, by file
                build = compose._named(build, names)
                dockerfile = _under(folder, build["dockerfile"])
                ctx = _under(folder, build["context"])
                service = build["service"]
                if not primary and (rel, service) not in services:
                    continue
                if primary:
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
                if primary and svc_decl not in compose_starts:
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
                dockerfile = _under(folder, error["dockerfile"])
                if not primary:
                    continue
                built.add(dockerfile)
                gaps.append({"kind": "model_failed", "path": dockerfile,
                             "detail": f"{NAME}: {rel}#services.{error['service']}.build: {error['error'][-400:]}"})
            continue
        if command["argv"][1] == "--cli":  # a CI step's `docker` command, as Buildx reads it
            step, line = command["declared_in"], shlex.join(command["argv"][2:])
            if result["returncode"] != 0:
                gaps.append({"kind": "model_failed", "path": step,
                             "detail": f"{NAME}: `{line}`: {(result['stderr'] or '').strip()[-400:]}"})
                continue
            answer = json.loads(result["stdout"])
            if not answer:  # no build
                continue
            dockerfile, ctx = _under(command["cwd"], answer["dockerfile"]), _under(command["cwd"], answer["context"])
            if not any(fact["dockerfile"] == dockerfile and fact["context"] == ctx for fact in facts):
                facts.append({"dockerfile": dockerfile, "context": ctx, "args": answer["args"],
                              "stages": answer["stages"], "declared_in": step,
                              **_ignored(answer, "" if command["cwd"] == "." else command["cwd"])})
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
                         "detail": f"{NAME}: {(result['stderr'] or '').strip()[-400:]}"})
            continue
        answer = json.loads(result["stdout"])
        ctx = posixpath.dirname(rel) or "."
        args = json.loads(command["argv"][2])
        ignored = _ignored(answer, "")
        facts.append({"dockerfile": rel, "context": ctx, "args": args, "stages": answer["stages"], **ignored})
        # No Compose service and no CI step builds it: its folder as the context is Daodan's reading, so a build whose
        # COPY that folder cannot serve is no start (`benchmarks/module-runtime`, «Le immagini che nessuno costruisce»)
        absent = docker_build.absent_sources(
            answer["stages"], *docker_build.within(context.inventory.files, ctx, ignored.get("excluded") or ()))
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
    from daodan.core.premap.module_graph import declared_image

    packages = {}
    for build in facts:
        path = build["dockerfile"]
        for stage in external_stages(build):
            base = stage.get("base") or ""
            image = declared_image(base)
            if image:
                where = f"{path}#L{stage['line']}" if stage.get("line") else path
                packages.setdefault((path, image), {"ecosystem": "docker", "name": image, "declared_in": where})
            else:
                gaps.append({"kind": "model_partial", "path": path, "detail": "BuildKit left the base image unresolved",
                             "remedy": "Supply the missing build arguments in the build configuration."})
    out_facts = {**({"packages": list(packages.values())} if packages else {}),
                 **({"docker_builds": facts} if facts else {}), **({"starts": starts} if starts else {}),
                 **({"tests": tests} if tests else {}),
                 **({"command_files": [{"path": path, "nodes": nodes, "partial": False}
                                       for path, nodes in listings.items()]} if listings else {})}
    return {"facts": out_facts, **({"gaps": gaps} if gaps else {})}
