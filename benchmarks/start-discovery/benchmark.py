"""Measure discovery over the pinned box-context cases. Run on a remote runner."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path[:0] = [str(REPO), str(HERE.parent / "box-context")]

import cases
from daodan.core import modules as graph_module, premap, technologies
from daodan.core.file_inventory import write as write_inventory

from discovery import discover
from model import Module, relative


@dataclass(frozen=True)
class GitProject:
    root: Path
    tracked: tuple[str, ...]
    blobs: dict[str, str] | None = None

    @classmethod
    def open(cls, root: Path, revision: str | None = None) -> GitProject:
        words = ("ls-tree", "-rz", revision) if revision else ("ls-files", "--stage", "-z")
        raw = git(root, *words)
        files = {}
        for record in raw.split(b"\0"):
            header, _, name = record.partition(b"\t")
            if header.startswith((b"100644 ", b"100755 ")):
                path = name.decode("utf-8", errors="surrogateescape")
                if relative(".", path) == path:
                    files[path] = header.split()[2].decode("ascii") if revision else ""
        return cls(root, tuple(files), files if revision else None)

    def files(self) -> tuple[str, ...]:
        return self.tracked

    def read_text(self, path: str) -> str:
        if self.blobs is not None:
            return text_blob(self.root, self.blobs[path])
        # The git index selects regular files. Reject path links in the checkout
        # too, before passing any project bytes to the discovery library.
        candidate = self.root / path
        if not candidate.resolve().is_relative_to(self.root) or candidate.is_symlink():
            raise OSError("Snapshot path is a link outside the checkout")
        return candidate.read_text(encoding="utf-8-sig")


def git(root: Path, *words: str) -> bytes:
    return subprocess.check_output(["git", "-c", f"safe.directory={root.as_posix()}", "-c", "core.fsmonitor=false",
                                    "-C", str(root), *words], timeout=60)


@lru_cache(maxsize=256)
def text_blob(root: Path, oid: str) -> str:
    # Read the object as stored. Worktree changes, filters and line-ending conversion are outside this run.
    return git(root, "cat-file", "blob", oid).decode("utf-8-sig")


def module_facts(manifest: Path) -> tuple[Module, ...]:
    graph = json.loads(graph_module.graph_name(manifest).read_text(encoding="utf-8"))
    before = json.loads(premap.path(manifest).read_text(encoding="utf-8"))
    by_id = {unit["id"]: unit for unit in technologies.recorded(manifest).get("modules", ())}
    start_roots = {item["root"] for item in before.get("starts", ()) if item.get("root") is not None}
    manifests, techs, runnable = defaultdict(set), defaultdict(set), set()
    for module in graph.get("modules", ()):
        if module.get("location") == "external":
            continue
        facts = by_id.get(module["id"], {})
        for member in module.get("members", ()):
            if member.get("kind") != "directory" or not member.get("resolved"):
                continue
            root = member["path"]
            manifests[root].update(module.get("manifests", ()))
            techs[root].update(facts.get("technologies", ()))
            if root in start_roots or facts.get("frameworks"):
                runnable.add(root)
    return tuple(Module(root, tuple(sorted(manifests[root])), tuple(sorted(techs[root])), root in runnable)
                 for root in sorted(manifests))


def measure(case: str, work: Path, results: Path, *, saved=False, ablate=False) -> dict:
    print(f"{case}: checkout and module inventory", flush=True)
    manifest = cases.manifest(case, work)
    if saved:
        if not manifest.is_file():
            raise ValueError(f"{case}: no saved snapshot at {manifest}")
        source = json.loads((cases.EXAMPLES / case / "source.json").read_text(encoding="utf-8"))
        root = manifest.parents[1] / "project"
        if git(root, "rev-parse", "HEAD").decode("ascii").strip() != source["commit"]:
            raise ValueError(f"{case}: saved checkout is not at the benchmark commit")
        project = GitProject.open(root, source["commit"])
    else:
        project = GitProject.open(cases.fetched(case, work).resolve())
        if not manifest.is_file():
            manifest.parent.mkdir(parents=True, exist_ok=True)
            write_inventory(project.root, manifest)
        manifest = cases.analysed(case, work)
    facts = module_facts(manifest)
    print(f"{case}: discover", flush=True)
    began = time.perf_counter()
    first = discover(project, facts)
    seconds = time.perf_counter() - began
    second = discover(GitProject(project.root, project.tracked[::-1], project.blobs), reversed(facts))
    result = json.loads(first)
    commands = result["commands"]
    summary = {"case": case, "files": len(project.tracked), "modules": len(facts),
               "seconds": round(seconds, 4), "same_bytes": first == second,
               "by_kind": dict(sorted(Counter(row["kind"] for row in commands).items())),
               "by_source": dict(sorted(Counter(row["provenance"][0]["source"] for row in commands).items())),
               "gaps": len(result["gaps"])}
    if case == "actual":
        observed = {(row["cwd"], tuple(row["argv"])) for row in commands if row["kind"] == "start"}
        summary["actual_root"] = {name: (".", ("yarn", name)) in observed
                                  for name in ("start:server-dev", "start:desktop")}
    (results / f"{case}.json").write_bytes(first)
    if ablate:
        # The prototype implements declarations and launchers. Entry point and framework
        # defaults are contract placeholders and yield no standalone candidates.
        for source in ("declared", "launcher"):
            (results / f"{case}-without-{source}.json").write_bytes(discover(project, facts, without=source))
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--results", type=Path, default=HERE / "results")
    parser.add_argument("--saved-snapshots", action="store_true", help="reuse the pinned local corpus without refreshing")
    parser.add_argument("--ablate", action="store_true", help="run again with each implemented source disabled")
    parser.add_argument("case", nargs="*", metavar="CASE")
    options = parser.parse_args()
    selected = options.case or cases.CASES
    unknown = set(selected) - set(cases.CASES)
    if unknown:
        parser.error(f"unknown case: {', '.join(sorted(unknown))}")

    # The reused shallow clone must not inherit hooks, attributes or filter
    # programs from a runner's Git configuration.
    os.environ.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_COUNT="1",
                      GIT_CONFIG_KEY_0="core.hooksPath", GIT_CONFIG_VALUE_0=os.devnull)
    options.results.mkdir(exist_ok=True, parents=True)
    summaries = []
    for case in selected:
        try:
            row = measure(case, options.work.resolve(), options.results, saved=options.saved_snapshots, ablate=options.ablate)
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
            row = {"case": case, "error": f"{type(error).__name__}: {error}"}
        summaries.append(row)
        print(json.dumps(row, sort_keys=True), flush=True)
    (options.results / "measurement.json").write_text(json.dumps(summaries, indent=2, sort_keys=True) + "\n",
                                                     encoding="utf-8", newline="\n")
    return int(any("error" in row or not row["same_bytes"] or not all(row.get("actual_root", {}).values())
                   for row in summaries))


if __name__ == "__main__":
    raise SystemExit(main())
