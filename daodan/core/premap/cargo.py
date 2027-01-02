"""Source: Cargo's package model, `cargo metadata --format-version 1`, once for each workspace.

`commands` describes, for Daodan's container, `--locked` (the lockfile as it is, never rewritten; it reaches
the registries) and `--no-deps` (no resolution, offline), in each folder holding a Cargo.toml behind `GUARD`: Cargo
names the folder's workspace (`cargo locate-project --workspace`), whose root asks for the model of the whole workspace
and whose other members print that root. `RUSTUP_TOOLCHAIN` pins the toolchain, so a
`rust-toolchain` file of the project never makes rustup install another; no build script runs. `read` keeps the
`--locked` answer, else the `--no-deps` one (a `model_partial` gap: registries unknown), and gives each member the
gaps of its root's answer. Units are the
workspace members with their targets, edition, features and build script, and the crates they build from a folder as
edges, also where `[patch]` or `[replace]` puts that crate in the place of a published one: the request keeps the registry
as its source, and only the resolved graph says it. Registries are the sources of the packages the lockfile resolves, and
the `package_origins` of the
workspace's root and members the packages that a repository, another registry or a path gives, with crates.io for every
other one of a lock. A resolved workspace
also yields Cargo's package graph, including development, build and target-specific edges. Each `bin` target of a
member is a start, `cargo run --bin <name>` in the member's folder, declared by its source file (Cargo finds a binary by
its file as often as by a `[[bin]]` table), with `cargo build` as the member's build first (`needs_build`: the start's
wait for its port is no compile). Cargo knows no program's arguments: where the project's systemd services start that
binary with a subcommand, a second start has it, declared by the service (`_service_words`). A binary whose entry file
names a crate that leads to one of `WINDOWS` in the resolved graph is on the `desktop` surface (`_window_crates`,
`_display`). Naming a crate is not opening a window: `reaches` says the surface is inferred (`dynamic.app.stated`), and
the window probe says whether one showed. A program with a window gets the development packages of the libraries that the
crates it is built with declare (`_system_packages`): a program in GTK does not compile without them. A window drawn by a
web view (Tauri, wry) is not read here: Tauri's own command starts it (`npm_start`).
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
from daodan.core import graph_algorithms
from daodan.core.languages import _treesitter
from daodan.core.languages.semantic import rust_attributes, rust_bindings, rust_path
from daodan.core.manifest_syntax import tree
from daodan.core.premap import desktop_entries, shell
from daodan.core.premap.origins import CRATES_INDEX, LOCAL, public, published, registries, source, stated, whole
from daodan.core.preparation import pkgconfig, system_packages
from daodan.core.test_runners import RUST_RUNNER
from daodan.formats import register

NAME, VERSION, RANK = "cargo", "1.99.1", "model"  # the Rust release Daodan pins (`resolve_edges.RUST_VERSION`)
CACHE_KEYS = ("cargo-descriptions-v1", "cargo-package-graph-v1", "cargo-starts-v4", "cargo-workspace-roots-v1",
              "cargo-package-origins-v5", "cargo-system-deps-v2", "cargo-toolchain-msrv-v1", "cargo-dependency-roots-v2")
SERVICE = ".service"  # a systemd unit (`_service_words`)
PROJECT_FILES = {"cargo": ("Cargo.toml", "Cargo.lock", ".cargo/config.toml", ".cargo/config"),
                 "rust": register.sources("rust"), None: f"*{SERVICE}"}
ENV = {"CARGO_TERM_COLOR": "never", "RUSTUP_TOOLCHAIN": VERSION, "RUSTUP_AUTO_INSTALL": "0"}
# The crates the windows of a program come from, at the bottom of its toolkit's dependencies: winit (iced, Slint, egui's
# eframe, floem, Bevy) and the bindings of GTK 4.
WINDOWS = ("winit", "gtk4-sys")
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


def _window_crates(data, packages) -> dict[str, dict[str, tuple[str, str]]]:
    """By workspace member, the crates its code can open a window with: each one's name in that code, with the start of
    the paths that say so and the crate of `WINDOWS` below it. A dependency counts when the program always has it (not
    for one platform, a test or a build) and its own dependencies lead to that crate; the member's library too, where
    the member has such a dependency. Of winit itself only `event_loop` counts: its other modules open no window."""
    def one(name: str, package: str, crate: str) -> dict:
        return {name: (f"{name}::event_loop" if package == "winit" else f"{name}::", crate)}

    if data.get("resolve") is None:  # no lock: what the manifests write, where a toolkit's own dependencies are unknown
        return {package["id"]: one((dep.get("rename") or dep["name"]).replace("-", "_"), "winit", "winit")
                for package in data["packages"] for dep in package["dependencies"] if dep["name"] == "winit" and not (
                    dep.get("kind") or dep.get("optional") or dep.get("target") or dep.get("path"))}
    nodes, users = {node["id"]: node for node in data["resolve"]["nodes"]}, {}
    for ident, node in nodes.items():
        for dep in node["deps"]:
            if any(kind["kind"] is None for kind in dep["dep_kinds"]):
                users.setdefault(dep["pkg"], []).append(ident)
    below = {ident: crate for crate in WINDOWS for ident in graph_algorithms.reachable(
        [ident for ident in nodes if packages[ident]["name"] == crate], lambda ident: users.get(ident, ()))}
    found = {}
    for member in data["workspace_members"]:
        crates = {}
        for dep in nodes[member]["deps"]:
            if dep["pkg"] in below and any(kind["kind"] is None and kind["target"] is None for kind in dep["dep_kinds"]):
                crates |= one(dep["name"], packages[dep["pkg"]]["name"], below[dep["pkg"]])
        library = next((target["name"].replace("-", "_") for target in packages[member]["targets"]
                        if {"lib", "rlib"} & set(target["kind"])), None)
        found[member] = {**crates, **(one(library, "", next(iter(crates.values()))[1]) if library and crates else {})}
    return found


def _system_packages(data, packages, member: str) -> list[str]:
    """The Ubuntu packages of the libraries that the crates `member` is built with declare for system-deps
    (`[package.metadata.system-deps]`, https://docs.rs/system-deps: a library of pkg-config, or a table with its `name`
    and the `feature` that asks for it). The gtk-rs crates do, GTK's first. A library in several packages is left out.

    shortcut: a table for one platform (`cfg(...)`) and a name that a version changes are not read, until a crate of a
    window toolkit uses one. A dependency for another platform counts too, and its libraries are installed for nothing:
    `cargo metadata --filter-platform` would tell, a second run of each workspace for the few that have one. A crate that
    asks pkg-config by itself (`alsa-sys`) declares nothing: its build script does (`preparation/native_libraries.py`)."""
    nodes = {node["id"]: node for node in (data.get("resolve") or {}).get("nodes", ())}
    known, found = pkgconfig.table(), set()
    for ident in graph_algorithms.reachable([member], lambda ident: [
            dep["pkg"] for dep in nodes.get(ident, {}).get("deps", ())
            if any(kind["kind"] != "dev" for kind in dep["dep_kinds"])]):
        metadata = packages.get(ident, {}).get("metadata")  # any value: Cargo checks neither it nor its tables
        declared = metadata.get("system-deps") if isinstance(metadata, dict) else None
        for name, one in declared.items() if isinstance(declared, dict) else ():
            one = one if isinstance(one, dict) else {}
            if name.startswith("cfg(") or one.get("optional") or (
                    one.get("feature", "") not in ("", *nodes.get(ident, {}).get("features", ()))):
                continue
            owners = known.get(str(one.get("name", name)), ())
            found.update(owners if len(owners) == 1 else ())
    return sorted(found)


def _display(inventory, path: str, crates: dict[str, tuple[str, str]], gaps: list) -> dict:
    """The surface of the binary whose entry file is `path`: `desktop` where that file names one of `crates` outside
    conditional code, with the first path that does. Another target of its package says nothing of it."""
    if not crates or path not in inventory.headers:
        return {}
    source = inventory.text(path)
    try:
        root, text, _ = tree("rust", source)
    except ValueError:
        gaps.append({"kind": "model_partial", "path": path, "detail": "could not parse Rust window imports"})
        return {}

    def conditional(node) -> bool:
        return any(name in ("cfg", "cfg_attr", "test") for name, _ in rust_attributes(node, text))

    named, shadowed = [], set()
    for item in root.named_children:
        if item.type == "mod_item":
            shadowed.add(text(item.child_by_field_name("name")))
        if conditional(item):
            continue
        if item.type == "use_declaration":
            for local, name, _, site in rust_bindings(item, text):
                shadowed |= {local} - {name.partition("::")[0]}
                named += [(name, site)] if local != "_" else []
            continue
        named += [(rust_path(node, text), node) for node in _treesitter.descendants(
            item, descend=lambda node: node.type != "scoped_identifier" and not conditional(node))
            if node.type == "scoped_identifier"]
    for name, site in named:
        crate = name.partition("::")[0]
        if crate in crates and crate not in shadowed and name.startswith(crates[crate][0]):
            return {"surface": "desktop", "reaches": {"chain": [path], "tech": crates[crate][1], "import": name,
                                                      "line": site.start_point[0] + 1}}
    return {}


def _service_words(inventory) -> dict[str, tuple[str, str]]:
    """The subcommand a program starts with and the file that gives it, by the program's name: the first word after it
    in the project's systemd services that can be enabled (`[Install]`) and keep running, where they all give the same.
    A service that ends (`oneshot`), or that only a timer or another unit starts, is a job. An option, a path, a number,
    a variable, a specifier or a credential is no subcommand; any other value reads as one. The words after it stay out:
    they belong to the installed system, and one can be a secret. `systemd-analyze verify` writes the command it parsed
    only among its debug lines, whose form no page fixes: `configparser` reads the unit and `shell.argv` the two words."""
    from daodan.core import secret_mask  # its container runner imports this source

    said: dict[str, dict[str, str]] = {}
    for rel in sorted(rel for rel in inventory.headers if rel.endswith(SERVICE)):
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
    starts, builds, tests, graphs, statements, system = [], [], [], [], [], {}
    service_words, opened = _service_words(context.inventory), desktop_entries.programs(context.inventory)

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
        windows = {}
        try:
            if data.get("resolve") is not None:
                graphs.append(_package_graph(data, packages, ws_manifest, rel))
            windows = _window_crates(data, packages)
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
        resolved = said[:len(outside)]
        hosts = registries(resolved)
        said = published(said, resolved if locks else said)  # without a lock, what the members ask for speaks alone
        if locks:
            said = whole("crates", said, CRATES_INDEX)
        member_dirs = []
        taken = {node["id"]: [packages[dep["pkg"]] for dep in node["deps"] if dep["pkg"] in packages]  # what each crate builds
                 for node in (data.get("resolve") or {}).get("nodes", ())}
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
            local = {}  # crate -> the folders Cargo takes it from: another workspace can hold a crate of that name
            for dep in package["dependencies"]:
                if dep.get("path") or dep.get("source") is None:
                    local.setdefault(dep["name"], set()).add(rel(dep["path"]) if dep.get("path") else None)
            for crate in taken.get(package["id"], ()):
                if not crate.get("source"):
                    local.setdefault(crate["name"], set()).add(rel(posixpath.dirname(crate["manifest_path"])))
            roots = {name: folder for name, (folder, *more) in local.items() if folder and not more}
            unit = {"name": package["name"], "kind": "cargo-crate", "root": unit_root, "manifest": manifest,
                    "source_roots": sorted({PurePosixPath(t["path"]).parent.as_posix() for t in targets
                                            if t["kind"] != "custom-build"}),
                    "depends_on": sorted(local), **({"dependency_roots": roots} if roots else {}), "config": config}
            if package.get("description"):
                unit["description"] = package["description"][:200]
            if locks:
                unit["registries"] = hosts.get("registries", [])
            units.append(unit)
            bins = [t for t in targets if t["kind"] == "bin"]
            for t in bins:
                start = {"root": unit_root, "mode": "run", "runner": "cargo",
                         "argv": ["cargo", "run", "--bin", t["name"]],
                         "declared_in": t["path"], "port": None, "needs_build": True,
                         **_display(context.inventory, t["path"], windows.get(package["id"], {}), gaps)}
                starts.append(start)
                if t["name"] in service_words and "surface" not in start:  # a window opens without the service's word
                    word, place = service_words[t["name"]]
                    starts.append({**start, "mode": "start", "argv": [*start["argv"], "--", word], "declared_in": place})
            # The workspace's tests build it too. An entry of the menu gives a window later (`desktop_entries.attach`).
            if (any(t["name"] in opened for t in bins) or any(
                    start.get("surface") == "desktop" for start in starts if start["root"] == unit_root)) and (
                    names := _system_packages(data, packages, package["id"])):
                for facet, items in system_packages.lacked(unit_root, names, manifest, "Cargo",
                                                           {"tests": [{"root": ws_root}]}).items():
                    system.setdefault(facet, []).extend(items)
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
                      **({"tests": sorted(tests, key=lambda e: e["root"])} if tests else {}), **system}, "gaps": gaps}
