r"""Go's and Cargo's own answers, in Daodan's Kiri, beside what the static readers declare from the same files.

By hand only, on the Windows containers workflow. Each item is one case, so a lost one runs again alone:

    gh workflow run windows-containers.yml --ref develop \
        -f 'tests=benchmarks/mercury-kiri/native/test_go_cargo.py -k hoppscotch'

A run is Daodan's pre-map with its static readers and one native source, on the commit that `examples/` or `WORKSPACES`
pins. Its `.log` holds counts, folders, public package names and the causes of the gaps: no command, code or address.
Without Kiri the last two tests replay recorded answers through the same reduction:

    python -B -m pytest -q benchmarks/mercury-kiri/native/test_go_cargo.py
"""

from __future__ import annotations

import collections
import csv
import gzip
import json
import os
import sys
import time
import tomllib
from pathlib import Path, PurePosixPath

import pytest

BENCHMARK = Path(__file__).resolve().parents[1]
REPO = BENCHMARK.parents[1]
sys.path[:0] = [str(REPO), str(REPO / "tests"), str(BENCHMARK)]
pytest.register_assert_rewrite("test_go_workspaces")

import kiri_evidence as evidence  # noqa: E402
from real_build_tools import checkout_source  # noqa: E402
from test_go_workspaces import CASES, answers, check, project  # noqa: E402
from test_codebase_map_stack_recognition import snapshot_of  # noqa: E402

from daodan.core import container_runner, egress, modules, premap, snapshot, stack_recognition, technologies  # noqa: E402
from daodan.core.analysis_services import NativeSource  # noqa: E402
from daodan.core.premap import cargo, go  # noqa: E402
from daodan.core.snapshot_store import open_snapshot  # noqa: E402

REAL = pytest.mark.skipif(
    os.environ.get("DAODAN_GO_CARGO_SMOKE") != "1", reason="set DAODAN_GO_CARGO_SMOKE=1 to run a real container"
)
# The public workspaces no case of `examples/` has, by the form of their go.work.
WORKSPACES = {
    "member-beside-the-work": ("boxlite-ai/boxlite", "6a09679dde98eeb206faccc7903e144e440f7380"),
    "member-above-the-work": ("authzed/spicedb", "1ca80db9003a93e5ba3d17be14fda1ce1ba918f5"),
    "member-outside-the-copy": ("asynkron/protoactor-go", "35f432887c64f8b934808d42f2cddb862063578c"),
    "versioned-replacements": ("e2b-dev/runtime", "a5ac7e5234cfa3a20a635e86f87ff7c5106ce321"),
    "replacements-by-outer-folders": ("gogf/gf", "946bdfe442b61b41b0c13aa5571af93c3172d2dc"),
}
# The go.work of the corpus and the projects whose local replacements the old reader named as packages.
GO_CASES = ("posting", "bubbletea-lib", "dex", "dokploy", "gorm", "lipgloss-lib", "navidrome")
CARGO_CASES = (
    "hoppscotch", "axum", "atuin", "clash-verge-rev", "geolibre", "iced-lib", "lapce", "localsend", "ratatui-lib", "yaak"
)
# The folders whose lock Cargo itself refuses: a crate inside a workspace that neither lists nor excludes it, and a lock
# without two of the dependencies its Cargo.toml asks for.
REFUSED = {
    "atuin": {"vendor/axoasset"},
    "geolibre": {"apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-dialog"},
}
# The associations and selections recorded before the migration: the comparison's file and its column.
RECORDED = {"axum": ("cargo-axum.csv", "old_35"), "hoppscotch": ("cargo-minimum.csv", "old_35")}
# The milliseconds of a command, its last line on stderr: `observed` takes the line off before a reader sees it.
TIMED = 't=$(date +%s%3N); "$@"; c=$?; echo "@@ms $(($(date +%s%3N) - t))" >&2; exit $c'
CRATES_INDEX = 'find "$CARGO_HOME/registry/index" -mindepth 1 -maxdepth 1 -type d -exec du -sk {} +'


def probe(tool, *argv, env=None, cwd=".", phase="execute"):
    return {"tool": tool, "argv": [*argv], "cwd": cwd, "env": env or {}, "phase": phase}


def only(native):
    """The sources of the pre-map with `native` alone in the container: it receives the toolchains the readers state."""
    return tuple(one for one in premap.SOURCES if one is native or not isinstance(one, NativeSource))


def observed(folder, manifest, sources, probes=(), request=None, env=None):
    """The pre-map of `sources`, with the answers and the seconds of its commands and of `probes`. `request` replaces
    the toolchains the readers state, `env` adds variables to every command."""
    run, seen = container_runner.runner(manifest), {"commands": [], "seconds": 0.0}

    def timed(commands, toolchains=(), refused=()):
        asked = [*commands, *probes]
        started = time.monotonic()
        results = run(
            [
                {**one, "argv": ["sh", "-c", TIMED, "timed", *one["argv"]], "env": {**one["env"], **(env or {})}}
                for one in asked
            ],
            toolchains=toolchains if request is None else request,
            refused=refused,
        )
        seen["seconds"] = round(time.monotonic() - started, 1)
        for one, result in zip(asked, results, strict=True):
            said, mark, spent = result["stderr"].rpartition("@@ms ")
            result["stderr"] = said if mark else spent
            seen["commands"].append({"command": one, "result": result, "ms": int(spent) if mark else None})
        wanted = {"cargo": "rust"}.get(asked[0]["tool"], asked[0]["tool"])
        seen["toolchains"] = [one for one in toolchains if one["tool"] == wanted]
        return results[: len(commands)]

    name = str(folder.resolve())
    with egress.analysis(name, allow_all_hosts=True):
        record = premap.write(manifest, sources=sources, runner=timed)
        seen["network"] = [
            {"host_hash": evidence.digest(one["host"]), "port": one["port"], "answer": one["answer"]}
            for one in egress.answered(name)
        ]
    return record, seen


def gaps(record, native):
    return [
        {**{key: one[key] for key in ("kind", "path", "cause") if one.get(key)},
         "said": evidence.clean(" ".join(one.get("detail", "").split())[:170])}
        for one in record["gaps"]
        if str(one.get("source", "")).partition("@")[0] == native.NAME
    ]


def said(seen, *argv):
    """What the probe `argv` printed."""
    return next(one["result"]["stdout"].strip() for one in seen["commands"] if one["command"]["argv"] == [*argv])


def summary(record, seen, native):
    """What every case keeps: the run, the units and the commands it gives, and what it could not read."""
    return {
        "seconds": seen["seconds"],
        "commands_seconds": round(sum(one["ms"] or 0 for one in seen["commands"]) / 1000, 1),
        "toolchains": sorted({(one["tool"], one["version"], one["declared_in"]) for one in seen["toolchains"]}),
        "network": seen["network"],
        "gaps": gaps(record, native),
        **{kind: len(record.get(kind, ())) for kind in ("units", "starts", "builds", "tests", "workspace")},
    }


def go_row(manifest, record):
    """Each go.mod's indirect requirements by the readers that declare them, and the edges between the modules."""
    with open_snapshot(manifest) as store:
        excluded = {one["path"].rstrip("/"): one.get("why") for one in store.get("excluded") or () if isinstance(one, dict)}
    rows, different = collections.defaultdict(collections.Counter), []
    for one in record.get("packages", ()):
        if one["ecosystem"] != "go":
            continue
        by = "+".join(sorted({str(source).partition("@")[0] for source in one["sources"]}))
        role = one.get("group") or "direct"
        rows[one["declared_in"]][f"{role} {by}"] += 1
        if role == "indirect" and "+" not in by:
            path = PurePosixPath(one["declared_in"])
            why = [excluded[str(up)] for up in (path, *path.parents) if str(up) in excluded]
            different.append([one["declared_in"], evidence.clean(one["name"]), by, *why[:1]])
    graph = modules.sync_with_premap(manifest, record)
    roots = {one["id"]: one["members"][0]["path"] for one in graph["modules"] if one["members"]}
    local = {unit["root"] for unit in record["units"] if unit["kind"] == "go-module"}
    edges = [(roots.get(one["source"]), roots.get(one["target"])) for one in graph["edges"] if one["kind"] == "declares"]
    return {
        "files": {path: dict(count) for path, count in sorted(rows.items())},
        "one_reader": sorted(different),
        "edges": sorted([source, target] for source, target in edges if {source, target} <= local),
        "unresolved": sum(one["kind"] == "dependency_unresolved" for one in graph["gaps"]),
    }


def cargo_row(folder, manifest, record, seen, recognized):
    """Each Cargo.lock against what Cargo resolves from it, then the associations of each crate of the project."""
    with open_snapshot(manifest) as store:
        locks = [path for path, _ in store.iter_listed() if PurePosixPath(path).name == "Cargo.lock"]
    resolved, every = {}, {}
    for one in seen["commands"]:
        graphs = {"--locked": resolved, "--all-features": every}.get(one["command"]["argv"][-1])
        if graphs is None or one["result"]["returncode"] != 0 or not one["result"]["stdout"].startswith("{"):
            continue  # another command, a refusal, or a member that prints the folder of its workspace
        data = json.loads(one["result"]["stdout"])
        used = {node["id"] for node in data["resolve"]["nodes"]}
        graphs[one["command"]["cwd"]] = {
            (crate["name"], crate["version"], crate["source"])
            for crate in data["packages"]
            if crate["source"] and crate["id"] in used
        }
    rows = {}
    for path in locks:
        root = str(PurePosixPath(path).parent)
        doc = tomllib.loads((folder / path).read_text(encoding="utf-8"))
        locked = {(one["name"], one["version"], one["source"]) for one in doc.get("package", ()) if one.get("source")}
        origins = collections.Counter("git" if one[2].startswith("git+") else "registry" for one in locked)
        row = {"format": doc.get("version", 1), "locked": len(locked), "origins": origins}
        for label, graph in (("default", resolved.get(root)), ("all_features", every.get(root))):
            row[label] = graph and {
                "resolved": len(graph),
                "lock_only": sorted(f"{name} {version}" for name, version, _ in locked - graph),
                "graph_only": sorted(f"{name} {version}" for name, version, _ in graph - locked),
            }
        rows[path] = row
    sets = evidence.facts({
        "premap": record, "stack": {}, "modules": {"modules": []},
        "technologies": technologies.ensure(manifest, facts=record, recognized=recognized),
    })
    linked = [row for row in sets["resolved_libraries"] if row[3] == "crates"]
    return {
        "locks": rows,
        "editions": collections.Counter(one["version"] for one in record["toolchains"] if one["tool"] == "rust-edition"),
        "minima": sorted({one["version"] for one in record["toolchains"] if one["tool"] == "rust"}),
        "resolved_libraries": len(linked),
        "graph_selection": sum(row[0] == "crates" for row in sets["graph_selection"]),
        "by_unit": collections.Counter(f"{row[2]} {row[6]}" for row in linked),
    }


def publish(tmp_path, case, row):
    (tmp_path / f"{case}.log").write_text(json.dumps(row, separators=(",", ":")), encoding="utf-8")


def source_of(case):
    if case in WORKSPACES:
        repo, commit = WORKSPACES[case]
        return {"repo": f"https://github.com/{repo}", "commit": commit}
    return json.loads((REPO / "examples" / case / "source.json").read_bytes())


def checked_out(tmp_path, case):
    folder, manifest = tmp_path / "project", tmp_path / "map/manifest.sqlite"
    checkout_source(folder, source_of(case))
    snapshot.read_project(folder, manifest)
    return folder, manifest, stack_recognition.ensure(manifest)


@REAL
@pytest.mark.parametrize("files, edges, registry", CASES.values(), ids=CASES)
def test_go_workspace(tmp_path, files, edges, registry):
    """The files of `tests/test_go_workspaces.py`, whose answers are written there by hand, with the real go command."""
    manifest = project(tmp_path, files)
    record, seen = observed(tmp_path / "app", manifest, (go,), (probe("go", "go", "version", env=go.ENV),))
    publish(tmp_path, "go-workspace", {"go": said(seen, "go", "version"), **summary(record, seen, go)})
    check(manifest, record, files, edges, registry)


@REAL
@pytest.mark.parametrize("case", [*WORKSPACES, *GO_CASES])
def test_go_project(tmp_path, case):
    folder, manifest, _ = checked_out(tmp_path, case)
    record, seen = observed(folder, manifest, only(go), (probe("go", "go", "version", env=go.ENV),))
    row = {
        "case": case,
        "commit": source_of(case)["commit"],
        "go": said(seen, "go", "version"),
        **summary(record, seen, go),
        **go_row(manifest, record),
    }
    publish(tmp_path, case, row)
    assert row["units"] and not row["unresolved"]
    # A reader can be alone only on a go.mod that the other does not open: a folder the snapshot leaves out.
    assert not [one for one in row["one_reader"] if len(one) == 3]


@REAL
def test_cargo_workspaces(tmp_path):
    """Two independent workspaces with crates of the same name, editions and minima of their own, and a crate outside."""

    def crate(name, *lines):
        return "\n".join(["[package]", f'name = "{name}"', 'version = "0.1.0"', *lines, ""])

    def locked(version, user):
        crates = sorted([(user, 'dependencies = ["lib"]\n'), ("lib", "")])
        return f"version = {version}\n" + "".join(
            f'\n[[package]]\nname = "{name}"\nversion = "0.1.0"\n{more}' for name, more in crates
        )

    def workspace(side, edition, minimum, lock):
        shared = ("edition.workspace = true", "rust-version.workspace = true")
        return {
            f"{side}/Cargo.toml": '[workspace]\nmembers = ["app", "lib"]\nresolver = "2"\n'
            f'[workspace.package]\nedition = "{edition}"\nrust-version = "{minimum}"\n',
            f"{side}/Cargo.lock": locked(lock, "app"),
            f"{side}/app/Cargo.toml": crate("app", *shared, "[dependencies]", 'lib = { path = "../lib" }'),
            f"{side}/app/src/main.rs": "fn main() {}\n",
            f"{side}/lib/Cargo.toml": crate("lib", *shared),
            f"{side}/lib/src/lib.rs": "",
        }

    outside = {
        "lone/Cargo.toml": crate("lone", 'edition = "2018"', "[dependencies]", 'lib = { path = "../west/lib" }'),
        "lone/Cargo.lock": locked(4, "lone"),
        "lone/src/main.rs": "fn main() {}\n",
    }
    manifest = snapshot_of(
        tmp_path, {**workspace("east", 2021, "1.70", 3), **workspace("west", 2024, "1.85", 4), **outside}
    )
    stack_recognition.ensure(manifest)
    version = probe("cargo", "cargo", "--version", env=cargo.ENV)
    record, seen = observed(tmp_path / "app", manifest, only(cargo), (version,))
    graph = modules.sync_with_premap(manifest, record)
    roots = {one["id"]: one["members"][0]["path"] for one in graph["modules"] if one["members"]}
    edges = [[roots[one["source"]], roots[one["target"]]] for one in graph["edges"] if one["kind"] == "declares"]
    row = {"cargo": said(seen, "cargo", "--version"), **summary(record, seen, cargo), "edges": sorted(edges)}
    publish(tmp_path, "cargo-workspaces", row)
    assert row["edges"] == [["east/app", "east/lib"], ["lone", "west/lib"], ["west/app", "west/lib"]]
    # The minima stay facts of their workspace and never choose the toolchain: 1.70 cannot read the 2024 edition.
    minima = {(one["version"], one["declared_in"]) for one in record["toolchains"] if one["tool"] == "rust"}
    assert minima == {("1.70", "east/Cargo.toml"), ("1.85", "west/Cargo.toml")}
    assert not row["gaps"]


@REAL
@pytest.mark.parametrize("case", CARGO_CASES)
def test_cargo_project(tmp_path, case):
    folder, manifest, recognized = checked_out(tmp_path, case)
    with open_snapshot(manifest) as store:
        locks = [PurePosixPath(path) for path, _ in store.iter_listed() if PurePosixPath(path).name == "Cargo.lock"]
    full = ("cargo", "metadata", "--format-version", "1", "--locked", "--all-features")
    every = [probe("cargo", *full, env=cargo.ENV, cwd=str(lock.parent), phase="prepare") for lock in locks]
    version = probe("cargo", "cargo", "--version", env=cargo.ENV)
    record, seen = observed(folder, manifest, only(cargo), (*every, version))
    row = {
        "case": case,
        "commit": source_of(case)["commit"],
        "cargo": said(seen, "cargo", "--version"),
        **summary(record, seen, cargo),
        **cargo_row(folder, manifest, record, seen, recognized),
    }
    publish(tmp_path, case, row)
    # Cargo refuses a lock older than its manifest and a crate that lies in a workspace without being its member. Then the
    # lock has no graph, and the map has to say so.
    refused = {gap.get("path") for gap in row["gaps"] if gap["kind"] in {"model_failed", "model_partial"}}
    for path, lock in row["locks"].items():
        if not lock["default"] and str(PurePosixPath(path).parent) in refused:
            continue
        assert lock["default"] and not lock["default"]["graph_only"], path  # Cargo selects nothing the lock lacks
        assert lock["all_features"] and not lock["all_features"]["lock_only"], path  # and every locked crate has a feature
    if case in RECORDED:
        name, column = RECORDED[case]
        with (BENCHMARK / name).open(encoding="utf-8", newline="") as file:
            old = {line["metric"]: int(line[column]) for line in csv.DictReader(file)}
        for metric in ("resolved_libraries", "graph_selection"):
            assert row[metric] == old[metric], metric
    # Any other refusal is a lost graph, as with every lock of format 4 under a Cargo before 1.78.
    unread = {str(PurePosixPath(path).parent) for path, lock in row["locks"].items() if not lock["default"]}
    assert unread == REFUSED.get(case, set())


# `.37` asked for the project's minimum, Rust 1.68. Up to 1.69 Cargo reads the whole crates.io index as a Git repository
# unless told otherwise; from 1.70 it asks for the crates it needs (https://blog.rust-lang.org/2023/06/01/Rust-1.70.0/).
RUST_168 = [{"tool": "rust", "version": "1.68", "declared_in": "rust-toolchain"}]
SEMVER = {
    "as-stated": (None, {}),
    "1.68": (RUST_168, {}),
    "1.68-sparse": (RUST_168, {"CARGO_REGISTRIES_CRATES_IO_PROTOCOL": "sparse"}),
}


@REAL
def test_semver_cold_and_warm(tmp_path):
    """The seconds of Cargo's step by the Rust it asks for, on an engine with nothing of Rust and then again."""
    folder, manifest, _ = checked_out(tmp_path, "semver")
    probes = (probe("cargo", "cargo", "--version", env=cargo.ENV), probe("cargo", "sh", "-c", CRATES_INDEX))
    rows = []
    for state in ("cold", "warm"):
        for label, (request, env) in SEMVER.items():
            record, seen = observed(folder, manifest, only(cargo), probes, request, env)
            # Cargo names the folder of an index by its host and a hash.
            sizes = (line.split() for line in said(seen, "sh", "-c", CRATES_INDEX).splitlines())
            index = {PurePosixPath(path).name.rpartition("-")[0]: int(size) for size, path in sizes}
            rows.append({
                "state": state,
                "request": label,
                "cargo": said(seen, "cargo", "--version"),
                "index_kib": index,
                **summary(record, seen, cargo),
                "metadata_seconds": [
                    [one["command"]["cwd"], one["command"]["argv"][-1], (one["ms"] or 0) / 1000]
                    for one in seen["commands"][: -len(probes)]
                ],
            })
            publish(tmp_path, "semver", rows)
    assert all(len([gap for gap in row["gaps"] if gap["kind"] == "model_partial"]) == 2 for row in rows)
    for row in rows:
        assert set(row["index_kib"]) == {"github.com" if row["request"] == "1.68" else "index.crates.io"}, row["request"]


def replayed(monkeypatch, answer):
    """`observed` over recorded answers: each command without the timing around it, then its line of milliseconds."""

    def runner(manifest):
        def run(commands, toolchains=(), refused=()):
            assert all(one["argv"][:4] == ["sh", "-c", TIMED, "timed"] for one in commands)
            results = answer([{**one, "argv": one["argv"][4:]} for one in commands])
            return [{**one, "stderr": f"{one['stderr']}@@ms 250\n"} for one in results]

        return run

    monkeypatch.setattr(container_runner, "runner", runner)


def test_the_go_rows_name_the_reader_of_each_requirement(tmp_path, monkeypatch):
    files, edges, registry = next(case for name, case in CASES.items() if name.startswith("a replacement of one member"))
    version = {"returncode": 0, "stdout": "go version go1.27.5 linux/amd64", "stderr": "", "root": "/work"}

    def answer(commands):
        return [version if one["argv"] == ["go", "version"] else answers(files, [one])[0] for one in commands]

    replayed(monkeypatch, answer)
    manifest = project(tmp_path, files)
    record, seen = observed(tmp_path / "app", manifest, (go,), (probe("go", "go", "version", env=go.ENV),))
    check(manifest, record, files, edges, registry)
    row = {**summary(record, seen, go), **go_row(manifest, record)}
    assert said(seen, "go", "version").startswith("go version go1.27")
    assert row["commands_seconds"] == round(len(seen["commands"]) / 4, 1) and not row["gaps"]
    assert row["files"] == {"app/go.mod": {"direct go": 1}, "lone/go.mod": {"direct go": 2}}
    assert row["edges"] == [["app", "codec"]] and not row["unresolved"]


def test_the_cargo_rows_compare_each_lock_with_cargo_s_graph(tmp_path, monkeypatch):
    """A recorded workspace of three members, with a lock that holds one crate more than Cargo's graph."""
    recorded = REPO / "tests/fixtures/benchmarks/project-model/results/premap-runs/sys-rust-workspace.json.gz"
    runs = {
        (one["command"]["cwd"], one["command"]["argv"][-1]): one["result"]
        for one in json.loads(gzip.decompress(recorded.read_bytes()))["runs"]
        if one["command"]["tool"] == "cargo"
    }
    crates = json.loads(runs[".", "--locked"]["stdout"])["packages"]
    unused = {"name": "unused", "version": "2.0.0", "source": "git+https://example.org/unused#0123"}
    locked = [*(one for one in crates if one["source"]), unused]
    files = {
        "Cargo.toml": '[workspace]\nmembers = ["crates/*"]\n',
        "Cargo.lock": "version = 4\n" + "".join(
            "\n[[package]]\n" + "".join(f'{key} = "{one[key]}"\n' for key in unused) for one in locked
        ),
        **{
            one["manifest_path"].removeprefix("/work/"): f'[package]\nname = "{one["name"]}"\nversion = "0.3.0"\n'
            for one in crates
            if not one["source"]
        },
    }

    def answer(commands):
        modes = {"--all-features": "--locked"}  # no optional crate: the same graph
        return [{**runs[one["cwd"], modes.get(one["argv"][-1], one["argv"][-1])]} for one in commands]

    replayed(monkeypatch, answer)
    manifest = snapshot_of(tmp_path, files)
    every = probe("cargo", "cargo", "metadata", "--locked", "--all-features", env=cargo.ENV)
    record, seen = observed(tmp_path / "app", manifest, (cargo,), (every,))
    recognized = {"found": [], "gaps": [], "ran": [], "checkers": [], "inputs_digest": ""}
    row = cargo_row(tmp_path / "app", manifest, record, seen, recognized)
    compared = {"resolved": 2, "lock_only": ["unused 2.0.0"], "graph_only": []}
    assert row["locks"] == {
        "Cargo.lock": {
            "format": 4,
            "locked": 3,
            "origins": {"registry": 2, "git": 1},
            "default": compared,
            "all_features": compared,
        }
    }
    assert row["graph_selection"] == 2 and row["resolved_libraries"] == sum(row["by_unit"].values()) == 4
