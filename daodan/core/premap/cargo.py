"""Source: Cargo's package model, `cargo metadata --format-version 1`, once for each workspace.

`commands` describes, for Daodan's container, `--locked` (the lockfile as it is, never rewritten; it reaches
the registries) and `--no-deps` (no resolution, offline), in each folder holding a Cargo.toml behind `GUARD`: Cargo
names the folder's workspace (`cargo locate-project --workspace`), whose root asks for the model of the whole workspace
and whose other members print that root. `RUSTUP_TOOLCHAIN` pins the toolchain, so a
`rust-toolchain` file of the project never makes rustup install another; no build script runs. `read` keeps the
`--locked` answer, else the `--no-deps` one (a `model_partial` gap: registries unknown), and gives each member the
gaps of its root's answer. Units are the
workspace members with their targets, edition, features and build script, and the path dependencies between
them as edges; registries are the sources of the packages the lockfile resolves, and the `package_origins` of the
workspace's root and members the packages that a repository, another registry or a path gives, with crates.io for every
other one of a lock. A resolved workspace
also yields Cargo's package graph, including development, build and target-specific edges. Each `bin` target of a
member is a start, `cargo run --bin <name>` in the member's folder, declared by its source file (Cargo finds a binary by
its file as often as by a `[[bin]]` table), with `cargo build` as the member's build first (`needs_build`: the start's
wait for its port is no compile). Cargo knows no program's arguments: where the project's systemd services start that
binary with a subcommand, a second start has it, declared by the service (`_service_words`). A direct winit event-loop
import in a bin with a matching Cargo dependency requests a private display. The window probe establishes whether the
program actually displayed a window.
Each workspace's tests are `cargo test` in its root, declared by its manifest, with `--workspace` where it has more
than one member: Cargo's own command for the tests of every member, the binaries' included.
"""
from __future__ import annotations

import configparser
import json
import posixpath
from pathlib import PurePosixPath
import tomllib
from urllib.parse import urlsplit

from daodan.core.analysis_services import CommandResult, FactContext, FactResult, NativeCommand, quoted
from daodan.core.languages.semantic import rust_attributes, rust_bindings
from daodan.core.manifest_syntax import tree
from daodan.core.premap import shell
from daodan.core.premap.origins import CRATES_INDEX, LOCAL, public, registries, source, stated, whole
from daodan.core.test_runners import RUST_RUNNER

NAME, VERSION, RANK = "cargo", "1.99.1", "model"  # the Rust release Daodan pins (`resolve_edges.RUST_VERSION`)
CACHE_KEYS = ("cargo-descriptions-v1", "cargo-package-graph-v1", "cargo-starts-v3", "cargo-workspace-roots-v1",
              "cargo-package-origins-v3")
ENV = {"CARGO_TERM_COLOR": "never", "RUSTUP_TOOLCHAIN": VERSION, "RUSTUP_AUTO_INSTALL": "0"}
MODES = (("--locked", "prepare"), ("--no-deps", "execute"))
# `cargo metadata` describes the whole workspace from any member: only the workspace's root (its manifest is the one
# Cargo names, compared as Cargo's own paths are, physical) asks for it, a member prints the root's folder. Each folder
# stays a command of its own: one `sh -c` loop per mode would merge every folder's stdout and stderr into one stream
# that Daodan would have to frame and split by hand.
GUARD = ('r=$(cargo locate-project --workspace --message-format plain) || exit;'
         ' [ "$r" = "$(pwd -P)/Cargo.toml" ] || { echo "${r%/*}"; exit; };'
         ' exec cargo metadata --format-version 1 "$1"')


def commands(context: FactContext) -> list[NativeCommand] | None:
    folders = sorted({PurePosixPath(rel).parent.as_posix() if "/" in rel else "." for rel in context.inventory.files
                      if PurePosixPath(rel).name == "Cargo.toml"}, key=lambda f: (f.count("/"), f))
    return [{"tool": "cargo", "argv": ["sh", "-c", GUARD, "cargo", mode], "cwd": folder,
             "env": ENV, "phase": phase} for folder in folders for mode, phase in MODES] or None


def _origin(source: str) -> str:
    """`registry+https://...`, `sparse+https://...`, `git+https://...?rev#sha` as the URL Cargo reaches, with no
    credentials. A private registry's path can hold a token: only its origin is a fact."""
    parts = urlsplit(source.split("+", 1)[-1])
    return parts._replace(netloc=parts.netloc.rpartition("@")[2], query="", fragment="").geturl()


def _package_graph(data, packages, manifest, rel):
    """Project Cargo's resolved edges into graph-local indices. Cargo IDs can contain private URLs and paths."""
    resolved = {n["id"]: n for n in data["resolve"]["nodes"]}
    members = set(data["workspace_members"])
    if not members <= resolved.keys():
        raise ValueError("missing workspace member")
    ordered = sorted(resolved, key=lambda i: (packages[i]["name"], packages[i]["version"], i))
    indices = {package_id: index for index, package_id in enumerate(ordered)}
    nodes = []
    for i in ordered:
        package = packages[i]
        edges = {(indices[dep["pkg"]], kind.get("kind") or "", kind.get("target") or "")
                 for dep in resolved[i]["deps"] for kind in (dep["dep_kinds"] or [{}])}
        node = {"name": package["name"], "version": package["version"],
                "dependencies": [{"to": to, **({"kind": kind} if kind else {}),
                                  **({"target": target} if target else {})} for to, kind, target in sorted(edges)]}
        if i in members:
            member = rel(package["manifest_path"])
            if not member.startswith("../"):
                node["manifest"] = member
        if not package.get("source") and "manifest" not in node:
            node["local"] = True
        nodes.append(node)
    return {"ecosystem": "crates", "path": manifest, "nodes": nodes}


def _display(inventory, path: str, dependency: dict | None, gaps: list) -> dict:
    """Use only unconditional top-level imports in the selected binary, never another target of its crate."""
    if not dependency or path not in inventory.headers:
        return {}
    crate = (dependency.get("rename") or dependency["name"]).replace("-", "_")
    source = inventory.text(path)
    try:
        root, text, _ = tree("rust", source)
    except ValueError:
        gaps.append({"kind": "model_partial", "path": path, "detail": "could not parse Rust window imports"})
        return {}
    event = None
    for item in root.named_children:
        if item.type == "mod_item" and text(item.child_by_field_name("name")) == crate:
            return {}
        if item.type != "use_declaration" or any(
                name in ("cfg", "cfg_attr", "test") for name, _ in rust_attributes(item, text)):
            continue
        for local, name, _, site in rust_bindings(item, text):
            if local == crate:
                return {}  # the dependency name is shadowed
            if local != "_" and name.rpartition("::")[0] == f"{crate}::event_loop" and event is None:
                event = {"chain": [path], "tech": dependency["name"], "import": name, "line": site.start_point[0] + 1}
    return {"surface": "desktop", "reaches": event} if event else {}


def _service_words(inventory) -> dict[str, tuple[str, str]]:
    """The subcommand a program starts with and the file that gives it, by the program's name: the first word after it
    in the project's systemd services that can be enabled (`[Install]`) and keep running, where they all give the same.
    A service that ends (`oneshot`), or that only a timer or another unit starts, is a job. An option, a path, a number,
    a variable, a specifier or a credential is no subcommand; any other value reads as one. The words after it stay out:
    they belong to the installed system, and one can be a secret. `systemd-analyze verify` writes the command it parsed
    only among its debug lines, whose form no page fixes: `configparser` reads the unit and `shell.argv` the two words."""
    from daodan.core import secret_mask  # its container runner imports this source

    said: dict[str, dict[str, str]] = {}
    for rel in sorted(rel for rel in inventory.headers if rel.endswith(".service")):
        unit = configparser.ConfigParser(allow_no_value=True, delimiters=("=",), interpolation=None, strict=False)
        try:
            # systemd ignores a line's indentation, and a comment even inside a command that a backslash continues
            lines = [line.strip() for line in inventory.text(rel).splitlines()]
            unit.read_string("\n".join(line for line in lines if line[:1] not in ("#", ";")).replace("\\\n", " "))
            value = unit.get("Service", "ExecStart", fallback="")
            if not value or unit.get("Service", "Type", fallback="") == "oneshot" or not unit.has_section("Install"):
                continue
            line = value.lstrip("@-:+!|")  # systemd's own prefixes
            program, word, *_ = [*shell.argv(" ".join(line.split(maxsplit=2)[:2])), ""]
        except configparser.Error:  # no section: the `.service` of another program
            continue
        except ValueError:  # not read: it can start any program of the project, with another word
            return {}
        # after `@` the next word is the name the program sees, no argument
        named = "@" not in value.removesuffix(line) and word[:1].isalpha() and word.replace("-", "_").isidentifier()
        said.setdefault(posixpath.basename(program), {}).setdefault(
            word if named and not secret_mask.credential("", word) else "", rel)
    return {program: one for program, words in said.items() if len(words) == 1 for one in words.items() if one[0]}


def read(context: FactContext, commands: list[NativeCommand], results: list[CommandResult]) -> FactResult | None:
    root = next((r["root"] for r in results if r.get("root")), "/")

    def rel(path: str) -> str:
        value = posixpath.relpath(path, root)
        return "." if value in ("", ".") else value

    by_folder: dict[str, dict] = {}
    owners: dict[str, str] = {}  # a member's folder: its workspace root's, whose answer is the member's (`GUARD`)
    for command, result in zip(commands, results):
        printed = result["stdout"] or ""
        if result["returncode"] == 0 and printed.startswith("/"):
            owners[command["cwd"]] = rel(printed.strip())
        else:
            by_folder.setdefault(command["cwd"], {})[command["argv"][-1]] = result
    gaps, units, workspaces, toolchains = [], [], [], []
    starts, builds, tests, graphs, statements = [], [], [], [], []
    service_words = _service_words(context.inventory)

    for folder, answers in sorted(by_folder.items(), key=lambda item: (len(PurePosixPath(item[0]).parts), item[0])):
        locked, plain = answers.get("--locked"), answers.get("--no-deps")
        chosen = locked if locked and locked["returncode"] == 0 else plain if plain and plain["returncode"] == 0 else None
        if chosen is None:
            gaps.append({"kind": "model_failed", "path": folder, "detail": "; ".join(
                f"cargo metadata {m}: {quoted(a['stderr'])[-300:]}" for m, a in answers.items())})
            continue
        if chosen is plain and locked is not None:
            stderr = (locked["stderr"] or "").strip()
            # Without --locked Cargo would write a lockfile of the day's registry: no answer of the project's own. Cargo
            # says so in its own words ("... because --locked was passed"): a log line, no grammar. Any other failure
            # (a registry, a credential) keeps its stderr alone.
            lockfile = "--locked was passed" in stderr
            gaps.append({"kind": "model_partial", "path": folder,
                         "detail": f"package resolution and registries unknown: cargo metadata --locked: {quoted(stderr)[-300:]}",
                         **({"cause": "no usable Cargo.lock",
                             "remedy": "Commit an up-to-date Cargo.lock for this workspace: Daodan never resolves "
                                       "crates without one."} if lockfile else {})})
        try:
            data = json.loads(chosen["stdout"])
        except ValueError as error:
            gaps.append({"kind": "model_failed", "path": folder,
                         "detail": f"cargo metadata: invalid JSON output ({error})"})
            continue
        packages = {p["id"]: p for p in data["packages"]}
        members = [packages[i] for i in data["workspace_members"] if i in packages]
        ws_root = rel(data["workspace_root"])
        ws_manifest = rel(posixpath.join(data["workspace_root"], "Cargo.toml"))
        if data.get("resolve") is not None:
            try:
                graphs.append(_package_graph(data, packages, ws_manifest, rel))
            except (KeyError, TypeError, ValueError):
                gaps.append({"kind": "model_partial", "path": folder,
                             "detail": "cargo metadata returned an incomplete resolved package graph"})
        if not members:  # a virtual manifest that lists none: no crate, test or workspace
            continue
        locks = data.get("resolve") is not None
        outside = [p for p in data["packages"] if p["id"] not in data["workspace_members"]]
        # What the lock resolves, then what a member declares. Cargo gives a path no source.
        said = [(row["name"], url if public("crates", url) else source(url) or LOCAL)
                for row in [*outside, *(dep for package in members for dep in package["dependencies"])]
                for url in [_origin(row.get("source") or "")]]
        hosts = registries(said[:len(outside)])
        if locks:
            said = whole("crates", said, CRATES_INDEX)
        member_dirs = []
        for package in members:
            manifest = rel(package["manifest_path"])
            unit_root = PurePosixPath(manifest).parent.as_posix() if "/" in manifest else "."
            member_dirs.append(unit_root)
            targets = [{"kind": t["kind"][0], "name": t["name"], "path": rel(t["src_path"])} for t in package["targets"]]
            config = {"edition": package.get("edition"), "targets": targets}
            build = [t["path"] for t in targets if t["kind"] == "custom-build"]
            if build:
                config["build_script"] = build[0]
            if package.get("features"):
                config["features"] = package["features"]
            aliases = {dep["rename"]: dep["name"] for dep in package["dependencies"] if dep.get("rename")}
            if aliases:
                config["dependency_names"] = aliases
            depends = sorted({dep["name"] for dep in package["dependencies"]
                              if dep.get("path") or dep.get("source") is None})
            unit = {"name": package["name"], "kind": "cargo-crate", "root": unit_root, "manifest": manifest,
                    "source_roots": sorted({PurePosixPath(t["path"]).parent.as_posix() for t in targets
                                            if t["kind"] != "custom-build"}),
                    "depends_on": depends, "config": config}
            if package.get("description"):
                unit["description"] = package["description"][:200]
            if locks:
                unit["registries"] = hosts.get("registries", [])
            units.append(unit)
            bins = [t for t in targets if t["kind"] == "bin"]
            winit = next((dep for dep in package["dependencies"] if dep["name"] == "winit"
                          and not (dep.get("kind") or dep.get("optional") or dep.get("target") or dep.get("path"))), None)
            for t in bins:
                start = {"root": unit_root, "mode": "run", "runner": "cargo",
                         "argv": ["cargo", "run", "--bin", t["name"]],
                         "declared_in": t["path"], "port": None, "needs_build": True,
                         **_display(context.inventory, t["path"], winit, gaps)}
                starts.append(start)
                if t["name"] in service_words and "surface" not in start:  # a window opens without the service's word
                    word, place = service_words[t["name"]]
                    starts.append({**start, "mode": "start", "argv": [*start["argv"], "--", word], "declared_in": place})
            if bins:
                builds.append({"root": unit_root, "runner": "cargo", "argv": ["cargo", "build"], "declared_in": manifest})
            declared = (tomllib.loads(context.inventory.text(manifest)).get("package", {})
                        if manifest in context.inventory.headers else {})
            for field, tool, value in (("rust-version", "rust", package.get("rust_version")),
                                       ("edition", "rust-edition", package.get("edition"))):
                written = declared.get(field)
                if value and (written is not None or field == "rust-version"):  # an edition no file writes is 2015
                    toolchain = {"tool": tool, "version": value,
                                 "declared_in": ws_manifest if isinstance(written, dict) else manifest}
                    if toolchain not in toolchains:
                        toolchains.append(toolchain)
        tests.append({"root": ws_root, "runner": RUST_RUNNER, "declared_in": ws_manifest,
                      "args": ["--workspace"] if len(members) > 1 else []})
        statements += [row for place in sorted({ws_root, *member_dirs}) for row in stated("crates", place, said)]
        if len(member_dirs) > 1 or member_dirs != [ws_root]:
            workspaces.append({"tool": "cargo", "root": ws_root, "members": member_dirs})
    # A member's folder has the gaps its own `cargo metadata` would have given: those of its root's answer.
    gaps += [{**gap, "path": member} for member, owner in owners.items() for gap in gaps if gap["path"] == owner]
    return {"facts": {"units": units, "workspace": workspaces, "toolchains": toolchains,
                      **({"package_graphs": graphs} if graphs else {}),
                      **({"package_origins": statements} if statements else {}),
                      **({"starts": sorted(starts, key=lambda e: (e["root"], e["declared_in"])), "builds": builds}
                         if starts else {}),
                      **({"tests": sorted(tests, key=lambda e: e["root"])} if tests else {})}, "gaps": gaps}
