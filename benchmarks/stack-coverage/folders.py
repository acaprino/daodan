"""One real inventory scan per pinned case, compared with the same result minus directory evidence and with the scanner
alone on the checkout: what Daodan's copy loses, with the reason. It also counts what the lockfiles give."""
from __future__ import annotations

import collections
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "benchmarks/step4-baseline"), str(ROOT / "tests")]

import baseline  # noqa: E402
from daodan.core import container, file_inventory, service_registry, stack_analyser, stack_recognition  # noqa: E402
from daodan.core.snapshot_store import open_snapshot  # noqa: E402
from daodan.core.source_files import is_inventory_path  # noqa: E402
from real_build_tools import checkout_source  # noqa: E402
from test_codebase_map_stack_recognition import sites  # noqa: E402


def references(case: Path) -> set[str]:
    """Same independent identities as step4-baseline's project comparison."""
    graph = baseline.read(case / "graph.json")
    expected = baseline.read(case / "expected.json")
    named = {item["registry"] for item in graph["externals"] if item.get("registry")}
    for unit in graph["modules"]:
        named.update(baseline._tech_ids(unit["technologies"], unit["languages"])[0])
        named.update(baseline._built_with(unit))
    for field in ("frameworks", "services"):
        named.update(baseline._tech_ids(item["name"] for item in expected.get(field) or ())[0])
    return named


def compare(record: dict, named: set[str]) -> dict:
    """Count each technology once, even when several workspaces report the same directory."""
    matches = {}
    for entry in record["found"]:
        signs = entry["signs"]
        if not any(sign["sign"] == "folder" for sign in signs):
            continue
        previous = [s for s in signs if s["sign"] != "folder"]
        before = "declared" if any(s["strength"] == "declared" for s in previous) else "mentioned" if previous else "absent"
        matches[entry["id"]] = [before, entry["id"] in named]
    return matches


def locked(record: dict, staged: dict) -> dict:
    """By name of lockfile: the files, their releases, those with a group and the entries that are no release. Then the
    files that were not read whole, and those that gave nothing: without packages, or in a format their reader ignores."""
    names = {}
    for lock in record.get("lockfiles", ()):
        releases = lock.get("packages", ())
        counts = 1, len(releases), sum(len(release) > 2 for release in releases), lock.get("ignored", 0)
        name = Path(lock["path"]).name
        names[name] = [*map(sum, zip(names.get(name, (0,) * 4), counts))]
    return {"names": names, "unread": [[gap["path"], gap["reason"]] for gap in record["gaps"]
                                       if gap["kind"] == "lockfile_unreadable"],
            "empty": [lock["path"] for lock in staged.get("lockfiles", ())
                      if not (lock["packages"] or lock.get("ignored") or lock.get("reason"))]}


def handoff(project: Path, manifest: Path, staged: dict) -> dict:
    """The signs and declarations of the scanner alone, and those it does not give on Daodan's copy, by reason.
    `not_entered` counts them by the first folder that starts with a dot, else by path: a folder without a collected
    file, a committed `dist/`, a link or a binary.
    `uncollected` names the files of a kind the register lacks: the loss this comparison is for."""
    alone = sites(stack_analyser.run(project, skip_dirs=(".git",)))
    with open_snapshot(manifest) as store:
        held, left_out = {rel for rel, _ in store.iter_inventory()}, stack_recognition._left_out(store)
    lost, not_entered, uncollected = collections.Counter(), collections.Counter(), set()
    for rel, _ in alone - sites(staged):
        if service_registry._is_excluded(rel, left_out):
            lost["left out on purpose"] += 1
        elif rel in held:
            lost["the file is there, the sign differs"] += 1
        elif (project / rel).is_file() and not is_inventory_path(Path(rel)):
            uncollected.add(rel)
        else:
            not_entered[next((part for part in rel.split("/") if part.startswith(".")), rel)] += 1
    return {"alone": len(alone), "lost": dict(lost), "not_entered": dict(not_entered), "uncollected": sorted(uncollected)}


def measure(case: Path) -> dict:
    source = baseline.read(case / "source.json")
    with tempfile.TemporaryDirectory() as work:
        project = Path(work) / "project"
        manifest = Path(work) / "manifest.sqlite"
        checkout_source(project, source)
        file_inventory.write(project, manifest)
        staged, scan = {}, stack_analyser.run
        with mock.patch.object(stack_analyser, "run", lambda *a, **k: staged.update(scan(*a, **k)) or staged):
            started = time.monotonic()
            record = stack_recognition.run(manifest)
            seconds = round(time.monotonic() - started, 1)
        if not record["ran"]:
            return {"blocked": [gap["kind"] for gap in record["gaps"]]}
        return {"commit": source["commit"], "seconds": seconds, "matches": compare(record, references(case)),
                "lockfiles": locked(record, staged), "handoff": handoff(project, manifest, staged)}


def main(cases: str, part: str, count: str) -> int:
    folder = {"sign": "folder", "strength": "mentioned"}
    declared = {"sign": "file", "strength": "declared"}
    mention = {"sign": "host", "strength": "mentioned"}
    assert compare({"found": [
        {"id": "a", "signs": [folder, folder]}, {"id": "b", "signs": [folder, declared]},
        {"id": "c", "signs": [mention, folder]}, {"id": "d", "signs": [declared]},
    ]}, {"a"}) == {"a": ["absent", True], "b": ["declared", False], "c": ["mentioned", False]}
    assert locked({"lockfiles": [
        {"path": "a/yarn.lock", "packages": [["vue", "3.5.0"], ["vitest", "3.2.4", "dev"]], "ignored": 2},
        {"path": "yarn.lock", "packages": [["vue", "3.5.0"]]}, {"path": "Gemfile.lock", "ignored": 1},
    ], "gaps": [{"kind": "lockfile_unreadable", "path": "uv.lock", "reason": "invalid"}, {"kind": "checker_failed"}]},
        {"lockfiles": [{"path": "yarn.lock", "packages": [["vue", "3.5.0"]]}, {"path": "Package.resolved", "packages": []},
                       {"path": "Gemfile.lock", "packages": [], "ignored": 1},
                       {"path": "uv.lock", "packages": [], "reason": "invalid"}]}) == {
        "names": {"yarn.lock": [2, 3, 1, 2], "Gemfile.lock": [1, 0, 0, 1]}, "unread": [["uv.lock", "invalid"]],
        "empty": ["Package.resolved"]}
    names = baseline.selected(None if cases == "all" else cases, f"{int(part) + 1}/{count}")
    failed = []
    for name in names:
        try:
            row = measure(ROOT / "examples" / name)
        except (OSError, ValueError, container.Gap, subprocess.SubprocessError) as error:
            row = {"blocked": [type(error).__name__]}
        if "blocked" in row or row["handoff"]["uncollected"]:
            failed.append(name)
        print("FOLDER_RESULT", json.dumps({"case": name, **row}), flush=True)
    if failed:
        print("Retry with folders=" + ",".join(failed))
    return int(bool(failed))


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:]))
