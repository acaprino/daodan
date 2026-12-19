"""Measure the effect of dropping package facts, keeping all other outputs fixed. Run on Modal only."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cases  # noqa: E402
from daodan.core import (  # noqa: E402
    app_view, container_runner, egress, premap, snapshot, stack_analyser, stack_recognition, technologies,
)
from daodan.core.snapshot_store import open_snapshot  # noqa: E402
from daodan.core.service_registry import package_key  # noqa: E402

READERS = (premap.module_graph, premap.python_build, premap.requirements, premap.npm_lock,
           premap.jvm_files, premap.project_files, premap.vcpkg)
PROJECTS = ("express", "solid-hackernews", "healthchecks", "linkding", "python-semver", "rich",
            "javapoet", "spring-petclinic", "klaxon", "ardalis-cleanarchitecture", "eartrumpet",
            "semver", "ripgrep", "fiber-go-template", "lazydocker", "sys-cpp-vcpkg-conan", "markers")
FIXTURES = cases.ROOT / "tests/fixtures/benchmarks/project-model/fixtures"
NATIVE = (premap.go, premap.cargo, premap.uv, premap.poetry, premap.uv_pip,
          premap.gradle, premap.maven, premap.dotnet)


def project(name, work):
    if name == "markers":
        folder = work / name / "project"
        folder.mkdir(parents=True)
        (folder / "requirements.txt").write_text(
            'packaging==24.1 ; sys_platform == "win32"\npackaging==24.2 ; sys_platform != "win32"\n')
        return folder, "synthetic"
    if (FIXTURES / name).is_dir():
        return FIXTURES / name, "fixture"
    source = json.loads((cases.EXAMPLES / name / "source.json").read_text())
    return cases.fetched(name, work), source["commit"]


def key(p):
    return p["ecosystem"], p["name"].casefold(), premap._file(p["declared_in"]), (premap.package_variant(p) or "", p.get("group") or "", p.get("target") or "", p.get("alias") or "")


def fork_overlap(packages, rows):
    """Compare Stack Analyzer's sited declarations by name and version, independent of file."""
    triples = {(p["ecosystem"], package_key(p["ecosystem"], p["name"]), p.get("version") or "")
               for p in packages}
    names = {t[:2] for t in triples}
    ids = [(p["ecosystem"], package_key(p["ecosystem"], p["name"]), p.get("version")) for p in rows]
    return dict(triples=len(triples), same_name=sum(t[:2] in names for t in ids),
                packaging=sorted(t[2] for t in triples if t[:2] == ("pypi", "packaging")),
                with_version=sum(bool(t[2]) for t in ids), equal_version=sum(bool(t[2]) and t in triples for t in ids))


def compare(context, record, parts, stack):
    units, baseline = record["units"], record.get("packages", [])
    signs = {(s["value"].casefold(), s["path"]) for t in stack["found"] for s in t["signs"]
             if s["sign"] == "package" and s["source"] == "stack-analyser"}

    def subset(labels):
        selected = [{"source": p["source"], "rank": p["rank"], "facts": {"packages": p["facts"]["packages"]}}
                    for p in parts if p["source"] in labels and p["facts"].get("packages")]
        rows = premap.module_graph.external_packages(context.graph, premap.join(selected).get("packages", []), units)
        index = {key(p): p for p in rows}
        if len(index) != len(rows):
            counts = Counter(key(p) for p in rows)
            duplicates = [(key(p), p.get("version"), p["declared_in"]) for p in rows if counts[key(p)] > 1]
            raise ValueError(f"several declarations at one site: {duplicates[:4]}")
        return index

    labels = {p["source"] for p in parts if p["facts"].get("packages")}
    ren = {s for s in labels if s.startswith("renovate@")}
    readers = {premap.label(s) for s in READERS} & labels
    whole = subset(labels)
    if len(whole) != len(baseline) or whole != {key(p): p for p in baseline}:
        raise ValueError("ambiguous baseline or changed join")
    available = subset(ren)
    fork = {s for s in labels if s.startswith("stack-analyser@")}
    native = labels - ren - readers - fork
    result = {}
    groups = [("readers", readers), ("renovate", ren), ("native", native), ("stack-analyser", fork)]
    for name, group in [*groups, *((s.split("@")[0], {s}) for s in sorted(readers | native))]:
        own, left = subset(group), subset(labels - group)
        lost = sorted(whole.keys() - left.keys())
        extra = sorted(left.keys() - whole.keys())
        changes = Counter()
        for k in whole.keys() & left.keys():
            fields = [f for f in whole[k].keys() | left[k].keys()
                      if f != "sources" and whole[k].get(f) != left[k].get(f)]
            if fields:
                changes.update(["any", *fields])
                if "version" in fields and "version" not in left[k]:
                    changes.update(["version_supplied"])
        result[name] = dict(count=len(own), both=len(own.keys() & available.keys()),
                            stack=sum(k[1:3] in signs for k in own) if "stack-analyser" in stack["ran"] else None,
                            lost=len(lost), added=len(extra), changes=dict(sorted(changes.items())),
                            replaced=[{"before": left[k], "after": [whole[t] for t in lost if t[:3] == k[:3]]}
                                      for k in extra[:3]],
                            new_by_ecosystem=dict(Counter(k[0] for k in lost)),
                            examples=[whole[k] for k in lost[:2]])
    fast = premap.module_graph.package_facts(context.manifest)
    return dict(total=len(baseline), stack_sites=len(signs), by_source=result, fast=len(fast),
                fork=fork_overlap(stack.get("packages", []), baseline) if "stack-analyser" in stack["ran"] else None,
                aliases=len(whole) - len({(e, package_key(e, n), f, m) for e, n, f, m in whole}),
                marker_rows=[p for p in baseline if p["name"] == "packaging"],
                conflicts=[p for p in baseline if p.get("conflicts")][:3])


def npm_output(read, record, locked):
    """Compare each npm query variant with the external static rows at the same file."""
    data = {}
    if read.called:
        _, commands, results = read.call_args.args
        for cmd, result in zip(commands, results):
            if cmd["argv"][:len(premap.npm.MODEL)] != premap.npm.MODEL:
                continue
            for asked, said in (premap.npm._json(result) or {}).items():  # a member names its root's folder
                answer = said.get("lock" if locked else "tree") if isinstance(said, dict) else None
                for node in premap.npm._local(premap.npm._nodes(answer) or []):
                    # npm answers for the entire workspace. Use npm.read's project-relative path.
                    folder = (Path(node["path"]).relative_to(result["root"]) if result.get("root") and node.get("path")
                              else Path(asked) / node.get("location", ""))
                    rel = (folder / "package.json").as_posix()
                    data.setdefault(rel, set()).update(
                        (name, spec) for _, name, spec in premap.npm_lock.dependencies(node))
    rows = [p for p in record.get("packages", []) if p["ecosystem"] == "npm"]
    return dict(files=len(data), declarations=len(rows), versioned=sum("version" in p for p in rows),
                equal=sum((p["name"], p.get("version")) in data.get(premap._file(p["declared_in"]), ()) for p in rows))


def trace(manifest, record, read):
    """Distinguish the raw Renovate report from Daodan's adaptation, then inspect the user-facing projection."""
    data = technologies.ensure(manifest, facts=record)
    rows = [r for unit in data["units"] for r in app_view._dependencies(unit)]
    out = dict(states=dict(Counter(r["state"] for r in rows)),
               packaging=[r for r in rows if r["name"] == "packaging"])
    if read.called and (answer := read.call_args.args[2][0])["returncode"] == 0:
        files = json.loads(answer["stdout"])["repositories"]["local"].get("packageFiles") or {}
        out["managers"] = {}
        for manager, manifests in files.items():
            deps = [dep for file in manifests for dep in file.get("deps", [])]
            out["managers"][manager] = dict(count=len(deps), fields=sorted({f for dep in deps for f in dep}))
            for dep in deps:
                if dep.get("depName") == "packaging":
                    out.setdefault("raw", []).append({f: dep[f] for f in ("depName", "currentValue", "marker") if f in dep})
    return out


def measure(name, work, sources, mode):
    folder, commit = project(name, work)
    manifest = cases.manifest(name, work)
    manifest.parent.mkdir(parents=True, exist_ok=True)
    snapshot.read_project(folder, manifest)
    stack = stack_recognition.ensure(manifest)
    selected = premap._chosen(sources, stack_recognition.tools(stack))
    parts, run = [], premap._run

    def capture(source, context, *args):
        answer = run(source, context, *args)
        if answer[1]:
            parts.append(answer[1])
        return answer

    static = mode in ("static", "stack")
    with egress.analysis(str(folder), allow_all_hosts=not static and mode != "integrated"), open_snapshot(manifest) as store:
        source = premap.npm if mode == "npm" else premap.renovate
        with patch.object(premap, "_run", capture), patch.object(source, "read", wraps=source.read) as read:
            runner = container_runner.runner(manifest) if not static else None
            record = premap.derive(manifest, store, sources=sources, runner=runner)
        metrics = compare(premap.Context(manifest, store), record, parts, stack)
        if mode in ("combined", "integrated"):
            metrics["trace"] = trace(manifest, record, read)
        if mode == "npm":
            metrics["query"] = npm_output(read, record, False)
            metrics["lock"] = npm_output(read, record, True)
        return dict(commit=commit, units=len(record["units"]), workspaces=record.get("workspace", []), stack=stack["ran"], stack_gaps=stack["gaps"][:2],
                    forced=[s.NAME for s in sources if s not in selected],
                    status={s["source"].split("@")[0]: s["state"] for s in record["sources"]},
                    gaps=[(g.get("source"), g["kind"], str(g.get("detail", ""))[:180])
                          for g in record["gaps"] if g.get("source") in {premap.label(s) for s in sources}][:12],
                    graphs=[dict(ecosystem=g["ecosystem"], path=g["path"], nodes=len(g["nodes"]),
                                 conditional=[n for n in g["nodes"] if n.get("marker") and n["name"] == "packaging"])
                            for g in record.get("package_graphs", ())],
                    approvals=egress.answered(str(folder)), **metrics)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("static", "stack", "live", "native", "combined", "integrated", "npm"), default="live")
    parser.add_argument("out", type=Path)
    parser.add_argument("projects", nargs="*")
    args = parser.parse_args()
    out = args.out
    sources = READERS + {"static": (), "stack": (premap.stack_packages,), "live": (premap.renovate,), "native": NATIVE,
                         "integrated": (premap.renovate, *NATIVE, premap.stack_packages),
                         "combined": (premap.renovate, *NATIVE), "npm": (premap.npm,)}[args.mode]
    data = dict(mode=args.mode, stack=stack_analyser.VERSION, sources=[premap.label(s) for s in sources], projects={})
    with tempfile.TemporaryDirectory() as work:
        for name in args.projects or PROJECTS:
            print("Starting", name, flush=True)
            try:
                row = measure(name, Path(work), sources, args.mode)
                print(name, row["total"], row["stack"], row["gaps"][:1], flush=True)
                if args.mode not in ("static", "stack"):
                    print("units", row["units"], "workspaces", row["workspaces"], "models", row["status"], "graphs", row["graphs"], "answers", row["approvals"], flush=True)
            except Exception as error:
                row = {"error": f"{type(error).__name__} {str(error)[:250]}"}
                print(name, row, flush=True)
            data["projects"][name] = row
            out.write_text(json.dumps(data, indent=2) + "\n")
    if any("error" in row for row in data["projects"].values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
