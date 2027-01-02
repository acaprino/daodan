"""Resolve Cargo's archived container output, without running the project or fetching crates."""
import gzip
import json
import posixpath
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]

from daodan.core.premap import cargo  # noqa: E402


def workspace_answers():
    path = ROOT / "tests/fixtures/benchmarks/project-model/results/premap-runs/sys-rust-workspace.json.gz"
    runs = json.loads(gzip.decompress(path.read_bytes()))["runs"]
    return [r for r in runs if r["command"]["tool"] == "cargo"]


def read(runs):
    context = SimpleNamespace(inventory=SimpleNamespace(files=(), headers={}))
    return cargo.read(context, [r["command"] for r in runs], [r["result"] for r in runs])


CRATES = "registry+https://github.com/rust-lang/crates.io-index"


def workspace(crates, members, tables="", lock=True):
    """The files of a Cargo workspace at the root, and the runner that answers as Cargo 1.100 does for it. `crates`: `name version` -> its
    folder, None for one of crates.io, and its requests: `name requirement` -> the folder that the request names, or None, and the
    crate Cargo takes. `tables`: the rest of the root's manifest. Without a `lock` Cargo refuses `--locked` and resolves nothing, as in
    the folder of a crate that is no member."""
    files, rows, packages = {}, [], []
    for crate, (folder, requests) in crates.items():
        name, version = crate.split()
        home = posixpath.normpath(f"/work/{folder}") if folder else f"/registry/{name}-{version}"
        asked = [(*request.split(), path) for request, (path, _) in requests.items()]
        if folder:
            files[posixpath.normpath(f"{folder}/src/lib.rs")] = ""
            files[posixpath.normpath(f"{folder}/Cargo.toml")] = (
                f'[package]\nname = "{name}"\nversion = "{version}"\n[dependencies]\n' + "".join(
                    f'{dep} = {{ version = "{need}"' + (f', path = "{posixpath.relpath(path, folder)}"' if path else "") + " }\n"
                    for dep, need, path in asked))
        rows.append(f'\n[[package]]\nname = "{name}"\nversion = "{version}"\n' + ("" if folder else f'source = "{CRATES}"\n')
                    + f"dependencies = {json.dumps([taken for _, taken in requests.values()])}\n")
        packages.append({
            "id": crate, "name": name, "version": version, "source": None if folder else CRATES, "manifest_path": f"{home}/Cargo.toml",
            "targets": [{"kind": ["lib"], "name": name, "src_path": f"{home}/src/lib.rs"}],
            "dependencies": [{"name": dep, "req": f"^{need}", "rename": None, "optional": False,
                              **({"source": None, "path": f"/work/{path}"} if path else {"source": CRATES})} for dep, need, path in asked]})
    files["Cargo.toml"] = files.get("Cargo.toml", "") + "[workspace]\nmembers = {}\n{}".format(
        json.dumps([folder for crate in members for folder in crates[crate][:1] if folder != "."]), tables)
    nodes = [{"id": crate, "deps": [{"name": taken.split()[0], "pkg": taken, "dep_kinds": [{"kind": None, "target": None}]}
                                    for _, taken in requests.values()]} for crate, (_, requests) in crates.items() if lock]
    if lock:
        files["Cargo.lock"] = "version = 4\n" + "".join(rows)

    def answer(folder, mode):
        alone = [one["id"] for one in packages if crates[one["id"]][0] == folder != "."]
        if alone and alone[0] in members:
            return "/work\n"
        resolved = mode == "--locked"
        if resolved and (alone or not lock):
            return ""
        return json.dumps({"workspace_root": posixpath.normpath(f"/work/{folder}"), "workspace_members": alone or members,
                           "packages": [one for one in packages if resolved or one["id"] in (alone or members)],
                           "resolve": {"nodes": nodes} if resolved else None})

    def run(commands, **_):
        said = [answer(one["cwd"], one["argv"][-1]) for one in commands]
        return [{"returncode": 0 if text else 101, "stdout": text, "stderr": "" if text else "error: because --locked was passed", "root": "/work"}
                for text in said]
    return files, run


# `[patch]` builds the folder's crate for `app`, while `other` still takes a release of crates.io with its name.
PATCHED = {"app 0.1.0": ("app", {"widget 1.5": (None, "widget 1.5.0"), "other 1": (None, "other 1.0.0")}),
           "widget 1.5.0": ("vendor/widget", {}), "other 1.0.0": (None, {"widget 0.9": (None, "widget 0.9.9")}), "widget 0.9.9": (None, {})}
PATCH = 'exclude = ["vendor"]\n[patch.crates-io]\nwidget = { path = "vendor/widget" }\n'
# Without a lock: `app` asks crates.io for the crate that `tool` takes from the workspace.
UNLOCKED = {"app 0.1.0": ("app", {"widget 1.9": (None, None)}), "tool 0.1.0": ("tool", {"widget 1.5": ("widget", None)}),
            "widget 1.5.0": ("widget", {})}


def at_the_root(crates):
    """The same crates with `app` in the folder of the workspace."""
    return {crate: ("." if folder == "app" else folder, requests) for crate, (folder, requests) in crates.items()}


def test_a_crate_that_patch_takes_from_a_folder_is_an_edge(tmp_path):
    """Cargo keeps the registry as the source of the request. Only its graph says that it builds the folder's crate."""
    from test_codebase_map_stack_recognition import snapshot_of

    from daodan.core import modules, premap

    files, run = workspace(PATCHED, ["app 0.1.0"], PATCH)
    manifest = snapshot_of(tmp_path, files)
    graph = modules.sync_with_premap(manifest, premap.write(manifest, sources=(cargo,), runner=run))
    folder = {module["id"]: module["members"][0]["path"] for module in graph["modules"] if module["members"]}
    assert [(folder[e["source"]], folder[e["target"]]) for e in graph["edges"] if e["kind"] == "declares"] == [("app", "vendor/widget")]
    assert not [gap for gap in graph["gaps"] if gap["kind"] == "dependency_unresolved"]


def test_without_a_lock_the_folder_one_member_names_says_nothing_of_the_crate_another_asks_of_crates_io():
    files, run = workspace(UNLOCKED, ["app 0.1.0", "tool 0.1.0", "widget 1.5.0"], lock=False)
    context = SimpleNamespace(inventory=SimpleNamespace(files=sorted(files), headers={}))
    commands = cargo.commands(context)
    said = cargo.read(context, commands, run(commands))["facts"]["package_origins"]
    assert {origin for row in said for origin in row["origins"].values()} == {"https://github.com/rust-lang/crates.io-index"}


def test_workspace_graph_preserves_which_member_introduces_each_dependency():
    result = read(workspace_answers())
    graph, = result["facts"]["package_graphs"]
    assert (graph["ecosystem"], graph["path"]) == ("crates", "Cargo.toml")
    nodes = graph["nodes"]
    members = {node["manifest"]: node for node in nodes if "manifest" in node}
    assert sorted(members) == [f"crates/{member}/Cargo.toml" for member in ("cli", "core", "macros")]
    assert [(node["name"], node["version"]) for node in nodes if "manifest" not in node] == [
        ("cfg-if", "1.0.0"), ("itoa", "1.0.19")]
    assert {name: [nodes[e["to"]]["name"] for e in node["dependencies"]] for name, node in members.items()} == {
        "crates/cli/Cargo.toml": ["ledger-core"],
        "crates/core/Cargo.toml": ["cfg-if", "itoa", "ledger-macros"],
        "crates/macros/Cargo.toml": [],
    }
    assert "file:///" not in json.dumps(graph)


def test_the_members_of_a_workspace_cost_one_cargo_metadata_for_each_mode():
    """`cargo.GUARD` in the container: the workspace's root asks Cargo for the model, each of its three members prints
    the root's folder, and the crate the workspace excludes, a workspace of its own, asks for its own. Each crate is
    stated once, from its workspace's answer."""
    runs = workspace_answers()
    assert all(r["command"]["argv"][:3] == ["sh", "-c", cargo.GUARD] for r in runs)
    printed = {r["command"]["cwd"] for r in runs if r["result"]["stdout"] == "/work\n"}
    asked = {r["command"]["cwd"] for r in runs if r["result"]["stdout"].startswith("{")}
    assert (printed, asked) == ({"crates/cli", "crates/core", "crates/macros"}, {".", "crates/experimental"})
    facts = read(runs)["facts"]
    assert sorted(u["root"] for u in facts["units"]) == [
        "crates/cli", "crates/core", "crates/experimental", "crates/macros"]
    assert [(w["root"], w["members"]) for w in facts["workspace"]] == [
        (".", ["crates/cli", "crates/core", "crates/macros"])]


def test_crates_of_the_same_name_in_two_workspaces_keep_their_own_edge(tmp_path):
    """Two independent workspaces hold the same crates, as two examples of a library do. Cargo gives the folder of each
    path dependency, so the edge stays inside its workspace."""
    from test_codebase_map_stack_recognition import snapshot_of

    from daodan.core import modules

    runs = [json.loads(json.dumps(run).replace("/work", f"/work/{side}")) for side in ("east", "west")
            for run in workspace_answers() if run["command"]["cwd"] != "crates/experimental"]
    for side, run in zip(("east", "west"), (runs[:len(runs) // 2], runs[len(runs) // 2:])):
        for one in run:
            one["command"]["cwd"] = f"{side}/{one['command']['cwd']}".removesuffix("/.")
            one["result"]["root"] = "/work"
    facts = read(runs)["facts"]
    manifest = snapshot_of(tmp_path, {path: text for unit in facts["units"] for path, text in (
        (unit["manifest"], f'[package]\nname = "{unit["name"]}"\nversion = "0.1.0"\n'), (f"{unit['root']}/src/lib.rs", ""))})
    graph = modules.sync_with_premap(manifest, facts)
    folder = {module["id"]: module["members"][0]["path"] for module in graph["modules"] if module["members"]}
    assert {(folder[e["source"]], folder[e["target"]]) for e in graph["edges"] if e["kind"] == "declares"} == {
        (f"{side}/crates/{user}", f"{side}/crates/{used}") for side in ("east", "west")
        for user, used in (("cli", "core"), ("core", "macros"))}
    assert not [gap for gap in graph["gaps"] if gap["kind"] == "dependency_unresolved"]


def test_each_member_has_the_gaps_of_its_root_s_answer():
    """Where Cargo refused `--locked` in the workspace's root, each member's folder has the gap its own `cargo metadata`
    gave before, beside the excluded crate's own (no lockfile of its own)."""
    runs = workspace_answers()
    locked = next(r for r in runs if r["command"]["cwd"] == "." and r["command"]["argv"][-1] == "--locked")
    locked["result"].update(returncode=101, stdout="",
                            stderr="error: cannot create the lock file /work/Cargo.lock because --locked was passed")
    result = read(runs)
    assert sorted((g["kind"], g["path"], g.get("cause")) for g in result["gaps"]) == [
        ("model_partial", folder, "no usable Cargo.lock")
        for folder in (".", "crates/cli", "crates/core", "crates/experimental", "crates/macros")]
    assert "package_graphs" not in result["facts"]


def test_a_crate_from_another_registry_or_a_repository_is_named_with_its_origin():
    runs = workspace_answers()
    given = {"cfg-if": "git+https://user:token@git.example.org/cfg-if?rev=1#0123", "itoa": "registry+file:///vendored"}
    for run in runs:
        if run["command"]["cwd"] == "." and run["result"]["stdout"].startswith("{"):
            data = json.loads(run["result"]["stdout"])
            for package in data["packages"]:
                package["source"] = given.get(package["name"], package["source"])
            run["result"]["stdout"] = json.dumps(data)
    index = "https://github.com/rust-lang/crates.io-index"
    members = {"==": index, "ledger-core": "file:", "ledger-macros": "file:"}  # every other crate is crates.io's
    for answers, others, registries in ((runs, {"cfg-if": "https://git.example.org", "itoa": "file:"}, ["https://git.example.org"]),
                                        (workspace_answers(), {}, [index])):
        facts = read(answers)["facts"]
        said = {row["path"]: row["origins"] for row in facts["package_origins"]}
        assert said["."] == said["crates/core"] == {**members, **others}  # a virtual workspace has no unit
        assert {row["ecosystem"] for row in facts["package_origins"]} == {"crates"}
        [core] = [unit for unit in facts["units"] if unit["root"] == "crates/core"]
        assert core["registries"] == registries
        assert "token" not in json.dumps(facts)


def test_a_crate_of_the_workspace_says_nothing_of_the_published_one_with_its_name():
    """Cargo tells packages of one name apart by their source. Here the lockfile holds `ledger-macros` twice, the member that
    `ledger-core` takes from its folder and a release of crates.io, and only the release is a package of the inventory."""
    runs = workspace_answers()
    for run in runs:
        if run["command"]["cwd"] == "." and run["result"]["stdout"].startswith("{"):
            data = json.loads(run["result"]["stdout"])
            for package in data["packages"]:
                if package["name"] == "itoa":
                    package["name"] = "ledger-macros"
            run["result"]["stdout"] = json.dumps(data)
    said = {row["path"]: row["origins"] for row in read(runs)["facts"]["package_origins"]}
    assert said["."] == said["crates/core"] == {
        "==": "https://github.com/rust-lang/crates.io-index", "ledger-core": "file:"}


def test_a_changed_cargo_graph_invalidates_rust_without_invalidating_python(tmp_path, monkeypatch):
    from daodan.core import engine_pass, premap
    from daodan.core.indexers import python, rust

    record = premap.join([{"source": premap.label(cargo), "rank": cargo.RANK, **read(workspace_answers())}])
    monkeypatch.setattr(premap, "load_record", lambda manifest: record)
    entries = {}
    for language, module in (("rust", rust), ("python", python)):
        spec = engine_pass.ENGINE_LANGUAGES[language]
        options, _, resolutions = engine_pass._model_options(spec, module, record)
        entries[language] = {"options_digest": engine_pass._key(options | resolutions)}
    manifest = tmp_path / "manifest.sqlite"
    assert engine_pass.configured_languages(manifest, entries) == entries
    [graph] = record["package_graphs"]
    next(node for node in graph["nodes"] if node["name"] == "itoa")["version"] = "1.0.20"
    assert set(engine_pass.configured_languages(manifest, entries)) == {"python"}
    record.pop("package_graphs")
    assert set(engine_pass.configured_languages(manifest, entries)) == {"python"}


def test_edges_keep_build_development_targets_and_distinct_package_identities():
    run = next(r for r in workspace_answers() if r["command"]["cwd"] == "." and "--locked" in r["command"]["argv"])
    data = json.loads(run["result"]["stdout"])
    core = next(n for n in data["resolve"]["nodes"] if n["id"] in data["workspace_members"] and len(n["deps"]) == 3)
    release = next(p for p in data["packages"] if p["name"] == "itoa")
    local_id = "path+file:///local/path/unpublished#itoa"
    data["packages"].append({**release, "id": local_id, "source": None})
    data["resolve"]["nodes"].append({"id": local_id, "deps": []})
    core["deps"].append({"name": "renamed", "pkg": local_id, "dep_kinds": [
        {"kind": "dev", "target": None}, {"kind": "build", "target": "cfg(unix)"}]})
    run["result"]["stdout"] = json.dumps(data)
    graph, = read([run])["facts"]["package_graphs"]
    nodes = graph["nodes"]
    local, = (i for i, n in enumerate(nodes) if n.get("local"))
    owner = next(n for n in nodes if n.get("manifest") == "crates/core/Cargo.toml")
    assert sum(n["name"] == "itoa" and n["version"] == release["version"] for n in nodes) == 2
    assert [e for e in owner["dependencies"] if e["to"] == local] == [
        {"to": local, "kind": "build", "target": "cfg(unix)"}, {"to": local, "kind": "dev"}]
    assert local_id not in json.dumps(graph)


def test_direct_targets_keep_their_release_without_leaking_to_another_member():
    from collections import Counter

    from daodan.core import app_view, technologies
    from daodan.security.inventory import inventory

    run = next(r for r in workspace_answers() if r["command"]["cwd"] == "." and "--locked" in r["command"]["argv"])
    data = json.loads(run["result"]["stdout"])
    core = next(n for n in data["resolve"]["nodes"] if n["id"] in data["workspace_members"] and len(n["deps"]) == 3)
    release = next(p for p in data["packages"] if p["name"] == "itoa")
    edge = next(d for d in core["deps"] if d["pkg"] == release["id"])
    edge["dep_kinds"] = [{"kind": None, "target": None}, {"kind": "build", "target": "cfg(unix)"},
                         {"kind": "dev", "target": "cfg(unix)"}, {"kind": None, "target": "cfg(windows)"}]
    run["result"]["stdout"] = json.dumps(data)
    graph, = read([run])["facts"]["package_graphs"]

    def selections(path):
        member = next(i for i, node in enumerate(graph["nodes"]) if node.get("manifest") == path)
        return [r for r in technologies._resolved_libraries(graph, member) if r["name"] == "itoa"]

    path = "crates/core/Cargo.toml"
    variants = [{}, {"target": "cfg(unix)"}, {"target": "cfg(windows)"}]
    module = {"id": "core", "libraries": [
        {"ecosystem": "crates", "name": "itoa", "version": "^1", "path": path, **variant} for variant in variants],
        "resolved_libraries": selections(path)}
    assert [(r.get("target"), r["resolved_version"]) for r in app_view._dependencies(module)] == [
        (v.get("target"), release["version"]) for v in variants]
    assert [(version, site["kind"], site.get("target")) for _, _, version, site in inventory(
        {"modules": [module]}, {}, None, Counter())] == [
            (release["version"], kind, v.get("target")) for kind in ("resolved", "declared") for v in variants]
    transitive, = selections("crates/cli/Cargo.toml")
    assert not transitive["direct"] and "target" not in transitive


def test_dangling_edges_leave_a_gap_without_discarding_the_workspace_model():
    run = next(r for r in workspace_answers() if r["command"]["cwd"] == "." and "--locked" in r["command"]["argv"])
    data = json.loads(run["result"]["stdout"])
    data["resolve"]["nodes"][0]["deps"].append({"pkg": "absent", "dep_kinds": [{"kind": None, "target": None}]})
    run["result"]["stdout"] = json.dumps(data)
    result = read([run])
    assert "package_graphs" not in result["facts"]
    assert result["facts"]["units"]
    assert [g["kind"] for g in result["gaps"]] == ["model_partial"]


def test_a_workspace_s_tests_are_cargo_test_in_its_root_with_workspace_for_several_members():
    """Cargo's own answers for a three-member workspace and a crate it excludes: one `cargo test --workspace` from the
    workspace root, whatever folder answered; a package alone has `cargo test` in its folder, declared by its manifest."""
    result = read(workspace_answers())
    assert result["facts"]["tests"] == [
        {"root": ".", "runner": "cargo test", "declared_in": "Cargo.toml", "args": ["--workspace"]},
        # a crate outside the workspace (its `exclude`) is a workspace of its own
        {"root": "crates/experimental", "runner": "cargo test", "declared_in": "crates/experimental/Cargo.toml",
         "args": []}]
    alone = {"packages": [{"id": "tool 0.1.0", "name": "tool", "manifest_path": "/work/tool/Cargo.toml",
                           "targets": [{"kind": ["bin"], "name": "tool", "src_path": "/work/tool/src/main.rs"}],
                           "dependencies": []}],
             "workspace_members": ["tool 0.1.0"], "workspace_root": "/work/tool", "resolve": None}
    answer = {"returncode": 0, "stdout": json.dumps(alone), "stderr": "", "root": "/work"}
    command = {"tool": "cargo", "argv": ["sh", "-c", cargo.GUARD, "cargo", "--no-deps"], "cwd": "tool"}
    facts = cargo.read(SimpleNamespace(inventory=SimpleNamespace(files=(), headers={})), [command], [answer])["facts"]
    assert facts["tests"] == [{"root": "tool", "runner": "cargo test", "declared_in": "tool/Cargo.toml", "args": []}]


def test_a_crate_without_a_lockfile_keeps_the_declared_model_and_says_how_to_resolve_it():
    """Cargo refuses `--locked` where no lockfile exists; the `--no-deps` model stays, with the cause and remedy."""
    plain = next(r for r in workspace_answers() if r["command"]["cwd"] == "." and "--no-deps" in r["command"]["argv"])
    locked = {"command": {**plain["command"], "argv": [*plain["command"]["argv"][:-1], "--locked"]},
              "result": {**plain["result"], "returncode": 101, "stdout": "",
                         "stderr": "error: cannot create the lock file /work/Cargo.lock because --locked was passed"}}
    result = read([locked, plain])
    gap, = result["gaps"]
    assert gap["kind"] == "model_partial" and gap["cause"] == "no usable Cargo.lock"
    assert "Cargo.lock" in gap["remedy"] and result["facts"]["units"]
    offline = {**locked, "result": {**locked["result"], "stderr": "error: failed to get `serde` as a dependency"}}
    gap, = read([offline, plain])["gaps"]
    assert gap["kind"] == "model_partial" and "cause" not in gap and "serde" in gap["detail"]
